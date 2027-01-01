"""Public end-of-day market-data intake for the market-rotation MVP.

The MVP deliberately keeps this adapter small: Yahoo Finance supplies latest-
revised daily regular-session bars and volume, and this module turns that
response into one stable long-form table. Price and volume are demand/flow
proxies; they are not measurements of ETF subscriptions, redemptions, or dollar
fund flows.
"""

from __future__ import annotations

import logging
import time
from datetime import UTC, date, datetime, timedelta
from typing import Final
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from mrie.mvp.config import ALL_SYMBOLS, SOURCE_NAME
from mrie.sources.calendar import xnys_sessions

REQUIRED_COLUMNS: Final[tuple[str, ...]] = (
    "date",
    "symbol",
    "adjusted_close",
    "volume",
)
ADJUSTED_OHLC_COLUMNS: Final[tuple[str, ...]] = (
    "adjusted_open",
    "adjusted_high",
    "adjusted_low",
)
DERIVED_BAR_COLUMNS: Final[tuple[str, ...]] = (
    "opening_gap",
    "intraday_range",
    "close_location",
)
NORMALIZED_COLUMNS: Final[tuple[str, ...]] = (
    "date",
    "symbol",
    *ADJUSTED_OHLC_COLUMNS,
    "adjusted_close",
    "volume",
    *DERIVED_BAR_COLUMNS,
)
MINIMUM_OBSERVATIONS: Final = 300
MAX_LATEST_DATE_LAG_DAYS: Final = 7
MAX_COMPLETED_SESSION_LAG: Final = 1
MAX_ATTEMPTS: Final = 5
MAX_TIMEOUT_SECONDS: Final = 120
BAR_GEOMETRY_RTOL: Final = 1e-12
BAR_GEOMETRY_ATOL: Final = 1e-12
NEW_YORK: Final = ZoneInfo("America/New_York")


class MarketDataError(ValueError):
    """Base class for an unusable public-market-data response."""


class MarketDataNormalizationError(MarketDataError):
    """The provider response does not have the expected daily-bar structure."""


class MarketDataValidationError(MarketDataError):
    """The normalized data violates an MVP data-quality requirement."""


class IncompleteMarketDataError(MarketDataValidationError):
    """The provider returned a plausibly transient partial response."""


class MarketDataDownloadError(MarketDataError):
    """The provider request failed before a valid frame was available."""


class MarketDataAccessError(MarketDataDownloadError):
    """The network proxy refused a public data request."""


class _ProxyDenial(logging.Filter):
    """yfinance logs individual connection errors and returns an empty frame."""

    denied = False

    def filter(self, record: logging.LogRecord) -> bool:
        if "CONNECT tunnel failed, response 403" in record.getMessage():
            self.denied = True
        return True


def _normalized_label(value: object) -> str:
    return " ".join(str(value).strip().lower().replace("_", " ").split())


def _find_multi_column(
    columns: pd.MultiIndex,
    *,
    symbol: str,
    field: str,
) -> tuple[object, ...]:
    symbol_upper = symbol.upper()
    field_normalized = _normalized_label(field)
    matches = [
        tuple(column)
        for column in columns.to_list()
        if symbol_upper in {str(part).strip().upper() for part in column}
        and field_normalized in {_normalized_label(part) for part in column}
    ]
    if len(matches) != 1:
        raise IncompleteMarketDataError(
            f"Expected one {field!r} column for {symbol}; found {len(matches)}."
        )
    return matches[0]


def _find_flat_column(columns: pd.Index, field: str) -> object:
    field_normalized = _normalized_label(field)
    matches = [column for column in columns if _normalized_label(column) == field_normalized]
    if len(matches) != 1:
        raise MarketDataNormalizationError(
            f"Expected one {field!r} column in a single-symbol response; found {len(matches)}."
        )
    return matches[0]


def _normalized_dates(index: pd.Index) -> pd.DatetimeIndex:
    try:
        dates = pd.to_datetime(index, errors="coerce", utc=True)
    except (TypeError, ValueError) as exc:
        raise MarketDataNormalizationError("The provider index is not date-like.") from exc
    if dates.isna().any():
        raise MarketDataNormalizationError("The provider index contains an invalid date.")
    return dates.tz_convert(None).normalize()


def _adjusted_bar_frame(
    *,
    dates: pd.DatetimeIndex,
    symbol: str,
    adjusted_close: pd.Series,
    volume: pd.Series,
    raw_open: pd.Series | None = None,
    raw_high: pd.Series | None = None,
    raw_low: pd.Series | None = None,
    raw_close: pd.Series | None = None,
) -> pd.DataFrame:
    """Build one symbol's adjusted bars without inventing missing OHLC values.

    Yahoo's daily adjustment factor is ``Adj Close / Close``.  Applying that
    same session factor to open, high, and low preserves the regular-session
    bar geometry while putting all four prices on the adjusted-close scale.
    A legacy adjusted-close/volume response is represented by NaN for every
    adjusted OHLC and derived field.
    """
    close_values = pd.to_numeric(adjusted_close, errors="coerce").to_numpy(dtype=float)
    volume_values = pd.to_numeric(volume, errors="coerce").to_numpy(dtype=float)
    frame = pd.DataFrame(
        {
            "date": dates,
            "symbol": symbol,
            "adjusted_open": np.nan,
            "adjusted_high": np.nan,
            "adjusted_low": np.nan,
            "adjusted_close": close_values,
            "volume": volume_values,
            "opening_gap": np.nan,
            "intraday_range": np.nan,
            "close_location": np.nan,
        }
    )
    raw_parts = (raw_open, raw_high, raw_low, raw_close)
    if all(part is None for part in raw_parts):
        return frame
    if any(part is None for part in raw_parts):
        raise MarketDataNormalizationError(
            "Regular-session open, high, low, and close fields must be supplied together."
        )

    assert raw_open is not None
    assert raw_high is not None
    assert raw_low is not None
    assert raw_close is not None
    unadjusted_close = pd.to_numeric(raw_close, errors="coerce").to_numpy(dtype=float)
    adjustment = np.full(len(frame), np.nan, dtype=float)
    np.divide(
        close_values,
        unadjusted_close,
        out=adjustment,
        where=np.isfinite(unadjusted_close) & (unadjusted_close != 0),
    )
    for name, values in (
        ("adjusted_open", raw_open),
        ("adjusted_high", raw_high),
        ("adjusted_low", raw_low),
    ):
        numeric = pd.to_numeric(values, errors="coerce").to_numpy(dtype=float)
        frame[name] = numeric * adjustment
    return frame


def _derive_regular_session_primitives(frame: pd.DataFrame) -> pd.DataFrame:
    """Derive strictly contemporaneous or prior-session daily-bar features.

    ``opening_gap`` and ``intraday_range`` are decimal ratios, not percentage
    points.  Opening gap uses only the same symbol's chronologically prior
    adjusted close, so the first observation for each symbol is NaN.
    ``close_location`` is NaN when the high-low range is zero because location
    inside a zero-width interval is undefined.
    """
    result = frame.copy()
    has_ohlc = result.loc[:, list(ADJUSTED_OHLC_COLUMNS)].notna().any(axis=None)
    if not has_ohlc:
        return result

    prior_close = result.groupby("symbol", sort=False)["adjusted_close"].shift(1)
    result["opening_gap"] = result["adjusted_open"] / prior_close - 1.0
    high_low = result["adjusted_high"] - result["adjusted_low"]
    result["intraday_range"] = high_low / result["adjusted_open"]
    result["close_location"] = np.where(
        high_low > 0,
        (result["adjusted_close"] - result["adjusted_low"]) / high_low,
        np.nan,
    )
    return result


def normalize_download(
    raw: pd.DataFrame,
    symbols: tuple[str, ...] = ALL_SYMBOLS,
) -> pd.DataFrame:
    """Normalize a yfinance daily download to MRIE's stable long-form schema.

    Both yfinance MultiIndex orientations (field/symbol and symbol/field) are
    accepted.  A flat response is accepted only for a one-symbol request.
    Regular-session open/high/low/close values are adjusted onto the same scale
    as adjusted close.  Legacy responses containing only adjusted close and
    volume remain accepted; their OHLC-derived fields are explicitly NaN.
    """
    if not isinstance(raw, pd.DataFrame):
        raise MarketDataNormalizationError("The provider response is not a pandas DataFrame.")
    if not symbols or len(symbols) != len(set(symbols)):
        raise MarketDataNormalizationError("The requested symbols must be nonempty and unique.")
    if raw.empty:
        raise IncompleteMarketDataError("The provider returned no daily bars.")

    dates = _normalized_dates(raw.index)
    frames: list[pd.DataFrame] = []
    if isinstance(raw.columns, pd.MultiIndex):
        normalized_columns = {
            _normalized_label(part) for column in raw.columns.to_list() for part in column
        }
        if "adj close" not in normalized_columns or "volume" not in normalized_columns:
            raise MarketDataNormalizationError(
                "The provider response does not contain adjusted close and volume fields."
            )
        available_ohlc = {
            field for field in ("open", "high", "low", "close") if field in normalized_columns
        }
        if available_ohlc and len(available_ohlc) != 4:
            raise MarketDataNormalizationError(
                "The provider response must contain all regular-session OHLC fields or none."
            )
        has_ohlc = len(available_ohlc) == 4
        for symbol in symbols:
            price_column = _find_multi_column(raw.columns, symbol=symbol, field="Adj Close")
            volume_column = _find_multi_column(raw.columns, symbol=symbol, field="Volume")
            ohlc_columns = (
                {
                    field: _find_multi_column(raw.columns, symbol=symbol, field=field)
                    for field in ("Open", "High", "Low", "Close")
                }
                if has_ohlc
                else {}
            )
            frames.append(
                _adjusted_bar_frame(
                    dates=dates,
                    symbol=symbol,
                    adjusted_close=raw.loc[:, price_column],
                    volume=raw.loc[:, volume_column],
                    raw_open=raw.loc[:, ohlc_columns["Open"]] if has_ohlc else None,
                    raw_high=raw.loc[:, ohlc_columns["High"]] if has_ohlc else None,
                    raw_low=raw.loc[:, ohlc_columns["Low"]] if has_ohlc else None,
                    raw_close=raw.loc[:, ohlc_columns["Close"]] if has_ohlc else None,
                )
            )
    else:
        if len(symbols) != 1:
            raise MarketDataNormalizationError(
                "A flat provider response is valid only for a one-symbol request."
            )
        normalized_columns = {_normalized_label(column) for column in raw.columns}
        available_ohlc = {
            field for field in ("open", "high", "low", "close") if field in normalized_columns
        }
        if available_ohlc and len(available_ohlc) != 4:
            raise MarketDataNormalizationError(
                "The provider response must contain all regular-session OHLC fields or none."
            )
        has_ohlc = len(available_ohlc) == 4
        frames.append(
            _adjusted_bar_frame(
                dates=dates,
                symbol=symbols[0],
                adjusted_close=raw.loc[:, _find_flat_column(raw.columns, "Adj Close")],
                volume=raw.loc[:, _find_flat_column(raw.columns, "Volume")],
                raw_open=raw.loc[:, _find_flat_column(raw.columns, "Open")] if has_ohlc else None,
                raw_high=raw.loc[:, _find_flat_column(raw.columns, "High")] if has_ohlc else None,
                raw_low=raw.loc[:, _find_flat_column(raw.columns, "Low")] if has_ohlc else None,
                raw_close=raw.loc[:, _find_flat_column(raw.columns, "Close")] if has_ohlc else None,
            )
        )

    result = pd.concat(frames, ignore_index=True)
    order = {symbol: index for index, symbol in enumerate(symbols)}
    result["_symbol_order"] = result["symbol"].map(order)
    result = result.sort_values(["date", "_symbol_order"], kind="mergesort")
    result = result.drop(columns="_symbol_order").reset_index(drop=True)
    result = _derive_regular_session_primitives(result)
    return result.loc[:, list(NORMALIZED_COLUMNS)]


def _validate_extended_bars(
    frame: pd.DataFrame,
    *,
    dates: pd.Series,
    symbols: pd.Series,
    prices: pd.Series,
) -> None:
    extension_columns = (*ADJUSTED_OHLC_COLUMNS, *DERIVED_BAR_COLUMNS)
    original = frame.loc[:, list(extension_columns)]
    extended = original.apply(pd.to_numeric, errors="coerce")
    if (original.notna() & extended.isna()).any(axis=None):
        raise MarketDataValidationError("Extended OHLC values must be numeric when present.")
    finite_values = extended.to_numpy(dtype=float)
    if not np.isfinite(finite_values[~np.isnan(finite_values)]).all():
        raise MarketDataValidationError("Extended OHLC values must be finite when present.")

    ohlc = extended.loc[:, list(ADJUSTED_OHLC_COLUMNS)]
    has_ohlc = ohlc.notna().any(axis=1)
    complete_ohlc = ohlc.notna().all(axis=1)
    if (has_ohlc & ~complete_ohlc).any():
        raise MarketDataValidationError(
            "Adjusted open, high, and low must be supplied together for each row."
        )
    legacy_rows = ~has_ohlc
    if extended.loc[legacy_rows, list(DERIVED_BAR_COLUMNS)].notna().any(axis=None):
        raise MarketDataValidationError(
            "Legacy rows without adjusted OHLC must keep all derived fields NaN."
        )
    if not has_ohlc.any():
        return

    populated_ohlc = ohlc.loc[has_ohlc]
    if (populated_ohlc <= 0).any(axis=None):
        raise MarketDataValidationError("Adjusted OHLC values must all be positive.")
    matching_close = prices.loc[has_ohlc]
    high = populated_ohlc["adjusted_high"]
    low = populated_ohlc["adjusted_low"]
    open_values = populated_ohlc["adjusted_open"]

    def below(left: pd.Series, right: pd.Series) -> pd.Series:
        tolerance = BAR_GEOMETRY_ATOL + BAR_GEOMETRY_RTOL * right.abs()
        return left < right - tolerance

    def above(left: pd.Series, right: pd.Series) -> pd.Series:
        tolerance = BAR_GEOMETRY_ATOL + BAR_GEOMETRY_RTOL * right.abs()
        return left > right + tolerance

    impossible = (
        below(high, open_values)
        | below(high, matching_close)
        | below(high, low)
        | above(low, open_values)
        | above(low, matching_close)
    )
    if impossible.any():
        raise MarketDataValidationError(
            "Adjusted OHLC values contain impossible regular-session bar geometry."
        )

    ordered = pd.DataFrame(
        {
            "_position": np.arange(len(frame)),
            "date": dates.to_numpy(),
            "symbol": symbols.to_numpy(),
            "adjusted_open": extended["adjusted_open"].to_numpy(),
            "adjusted_high": extended["adjusted_high"].to_numpy(),
            "adjusted_low": extended["adjusted_low"].to_numpy(),
            "adjusted_close": prices.to_numpy(),
        }
    ).sort_values(["symbol", "date", "_position"], kind="mergesort")
    prior_close = ordered.groupby("symbol", sort=False)["adjusted_close"].shift(1)
    expected_gap = ordered["adjusted_open"] / prior_close - 1.0
    high_low = ordered["adjusted_high"] - ordered["adjusted_low"]
    expected_range = high_low / ordered["adjusted_open"]
    expected_location = pd.Series(
        np.where(
            high_low > 0,
            (ordered["adjusted_close"] - ordered["adjusted_low"]) / high_low,
            np.nan,
        ),
        index=ordered.index,
    )
    expected = pd.DataFrame(
        {
            "_position": ordered["_position"],
            "opening_gap": expected_gap,
            "intraday_range": expected_range,
            "close_location": expected_location,
        }
    ).sort_values("_position", kind="mergesort")

    for column in DERIVED_BAR_COLUMNS:
        actual_values = extended[column].to_numpy(dtype=float)
        expected_values = expected[column].to_numpy(dtype=float)
        if not np.isclose(
            actual_values,
            expected_values,
            rtol=1e-10,
            atol=1e-12,
            equal_nan=True,
        ).all():
            raise MarketDataValidationError(
                f"{column} does not match the deterministic adjusted-OHLC definition."
            )


def validate_market_frame(frame: pd.DataFrame) -> None:
    """Require complete, recent, internally consistent bars for the MVP universe.

    Retained close/volume-only ``market.csv`` inputs remain valid.  If any new
    OHLC or derived column is supplied, the complete extension schema is
    required.  A wholly NaN extension is the explicit legacy representation;
    populated OHLC rows must be complete and geometrically possible.
    """
    if not isinstance(frame, pd.DataFrame):
        raise MarketDataValidationError("Market data must be a pandas DataFrame.")
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing_columns:
        raise MarketDataValidationError(
            "Market data is missing required columns: " + ", ".join(missing_columns)
        )
    if frame.empty:
        raise IncompleteMarketDataError("Market data contains no rows.")

    extension_columns = (*ADJUSTED_OHLC_COLUMNS, *DERIVED_BAR_COLUMNS)
    present_extensions = [column for column in extension_columns if column in frame.columns]
    if present_extensions and len(present_extensions) != len(extension_columns):
        missing_extensions = [column for column in extension_columns if column not in frame.columns]
        raise MarketDataValidationError(
            "Extended market data is missing columns: " + ", ".join(missing_extensions)
        )

    dates = pd.to_datetime(frame["date"], errors="coerce")
    if dates.isna().any():
        raise MarketDataValidationError("Market data contains an invalid date.")
    symbols = frame["symbol"].astype(str)
    present = set(symbols)
    expected = set(ALL_SYMBOLS)
    if present != expected:
        missing = sorted(expected - present)
        unexpected = sorted(present - expected)
        details = []
        if missing:
            details.append("missing=" + ",".join(missing))
        if unexpected:
            details.append("unexpected=" + ",".join(unexpected))
        raise IncompleteMarketDataError(
            "Market data does not contain the exact 19-symbol universe ("
            + "; ".join(details)
            + ")."
        )
    if pd.DataFrame({"date": dates, "symbol": symbols}).duplicated().any():
        raise MarketDataValidationError("Market data contains duplicate date/symbol rows.")

    prices = pd.to_numeric(frame["adjusted_close"], errors="coerce")
    volumes = pd.to_numeric(frame["volume"], errors="coerce")
    if prices.isna().all():
        raise IncompleteMarketDataError("The provider returned no adjusted-close observations.")
    if prices.isna().any() or not np.isfinite(prices.to_numpy(dtype=float)).all():
        raise MarketDataValidationError("Adjusted-close values must all be finite.")
    if (prices <= 0).any():
        raise MarketDataValidationError("Adjusted-close values must all be positive.")
    if volumes.isna().any() or not np.isfinite(volumes.to_numpy(dtype=float)).all():
        raise MarketDataValidationError("Volume values must all be finite.")
    if (volumes < 0).any():
        raise MarketDataValidationError("Volume values must all be nonnegative.")

    if len(present_extensions) == len(extension_columns):
        _validate_extended_bars(frame, dates=dates, symbols=symbols, prices=prices)

    counts = frame.assign(_symbol=symbols).groupby("_symbol", sort=False).size()
    short = counts[counts < MINIMUM_OBSERVATIONS]
    if not short.empty:
        detail = ", ".join(f"{symbol}={int(count)}" for symbol, count in short.items())
        raise IncompleteMarketDataError(
            f"Every symbol needs at least {MINIMUM_OBSERVATIONS} observations; {detail}."
        )

    dated = pd.DataFrame({"date": dates, "symbol": symbols})
    overall_latest = dated["date"].max()
    latest_by_symbol = dated.groupby("symbol", sort=False)["date"].max()
    stale = latest_by_symbol[
        (overall_latest - latest_by_symbol) > pd.Timedelta(MAX_LATEST_DATE_LAG_DAYS, unit="D")
    ]
    if not stale.empty:
        detail = ", ".join(
            f"{symbol}={value.date().isoformat()}" for symbol, value in stale.items()
        )
        raise IncompleteMarketDataError(
            f"Some symbols are stale relative to {overall_latest.date().isoformat()}: {detail}."
        )


def _is_transient_exception(exc: Exception) -> bool:
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True
    text = f"{type(exc).__name__}: {exc}".lower()
    signals = (
        "timeout",
        "timed out",
        "temporar",
        "connection",
        "rate limit",
        "ratelimit",
        "too many requests",
        "curl",
        "http 429",
        "http 502",
        "http 503",
        "http 504",
    )
    return any(signal in text for signal in signals)


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _latest_completed_xnys_session(retrieved_at: datetime) -> date:
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise MarketDataDownloadError("The retrieval timestamp must be timezone-aware.")
    as_utc = retrieved_at.astimezone(UTC)
    local_date = as_utc.astimezone(NEW_YORK).date()
    sessions = xnys_sessions(local_date - timedelta(days=14), local_date)
    completed = [session for session in sessions if session.close_time <= as_utc]
    if not completed:
        raise MarketDataDownloadError("No completed XNYS session could be resolved.")
    return completed[-1].session_date


def _exclude_in_progress_bars(
    frame: pd.DataFrame,
    retrieved_at: datetime,
) -> tuple[pd.DataFrame, date, bool]:
    last_completed = _latest_completed_xnys_session(retrieved_at)
    dates = pd.to_datetime(frame["date"], errors="raise")
    keep = dates.dt.date <= last_completed
    excluded = bool((~keep).any())
    filtered = frame.loc[keep].reset_index(drop=True)
    return filtered, last_completed, excluded


def _completed_session_lag(latest: date, last_completed: date) -> int:
    """Count completed XNYS sessions missing after the provider's latest bar."""
    if latest > last_completed:
        raise IncompleteMarketDataError(
            "The provider's latest bar is later than the resolved completed session."
        )
    sessions = xnys_sessions(latest - timedelta(days=7), last_completed)
    return sum(session.session_date > latest for session in sessions)


def download_public_eod(
    years: int = 3,
    attempts: int = 3,
    timeout: int = 20,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Download and validate public daily bars with bounded transient retries."""
    if type(years) is not int or years < 2 or years > 10:
        raise ValueError("years must be an integer from 2 through 10")
    if type(attempts) is not int or attempts < 1 or attempts > MAX_ATTEMPTS:
        raise ValueError(f"attempts must be an integer from 1 through {MAX_ATTEMPTS}")
    if type(timeout) is not int or timeout < 1 or timeout > MAX_TIMEOUT_SECONDS:
        raise ValueError(f"timeout must be an integer from 1 through {MAX_TIMEOUT_SECONDS} seconds")

    import yfinance as yf  # type: ignore[import-untyped]

    last_transient: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            request_time = _utc_now().astimezone(UTC)
            local_date = request_time.astimezone(NEW_YORK).date()
            start_date = (pd.Timestamp(local_date) - pd.DateOffset(years=years, days=30)).date()
            logger = logging.getLogger("yfinance")
            proxy = _ProxyDenial()
            logger.addFilter(proxy)
            try:
                raw = yf.download(
                    tickers=list(ALL_SYMBOLS),
                    start=start_date.isoformat(),
                    end=(local_date + timedelta(days=1)).isoformat(),
                    interval="1d",
                    auto_adjust=False,
                    actions=False,
                    progress=False,
                    threads=True,
                    timeout=timeout,
                )
                frame = normalize_download(raw)
            except Exception as exc:
                if proxy.denied or "CONNECT tunnel failed, response 403" in str(exc):
                    raise MarketDataAccessError(
                        "The network proxy denied Yahoo Finance access (HTTP 403). "
                        "Allow fc.yahoo.com, query1.finance.yahoo.com and query2.finance.yahoo.com."
                    ) from exc
                raise
            finally:
                logger.removeFilter(proxy)
            retrieved_at = _utc_now().astimezone(UTC)
            frame, last_completed, excluded_in_progress = _exclude_in_progress_bars(
                frame, retrieved_at
            )
            validate_market_frame(frame)
            latest_date = pd.to_datetime(frame["date"]).max().date()
            completed_session_lag = _completed_session_lag(latest_date, last_completed)
            if completed_session_lag > MAX_COMPLETED_SESSION_LAG:
                raise IncompleteMarketDataError(
                    "The complete provider feed is stale by "
                    f"{completed_session_lag} completed XNYS sessions; maximum is "
                    f"{MAX_COMPLETED_SESSION_LAG}."
                )
        except MarketDataAccessError:
            raise
        except IncompleteMarketDataError as exc:
            last_transient = exc
        except Exception as exc:
            if not _is_transient_exception(exc):
                if isinstance(exc, MarketDataError):
                    raise
                raise MarketDataDownloadError(
                    f"Public end-of-day download failed: {type(exc).__name__}: {exc}"
                ) from exc
            last_transient = exc
        else:
            last_session = pd.to_datetime(frame["date"]).max().date().isoformat()
            metadata: dict[str, object] = {
                "source": SOURCE_NAME,
                "retrieved_at_utc": retrieved_at.isoformat(),
                "requested_years": years,
                "last_session": last_session,
                "last_completed_session": last_completed.isoformat(),
                "completed_session_lag": completed_session_lag,
                "in_progress_bar_excluded": excluded_in_progress,
                "row_count": len(frame),
                "symbol_count": int(frame["symbol"].nunique()),
                "limitations": [
                    "Latest-revised adjusted-price history; not point-in-time vintage data.",
                    "Price and volume are demand/flow proxies, not actual ETF fund flows.",
                    "The public provider may revise, delay, or omit observations.",
                ],
            }
            return frame, metadata

        if attempt < attempts:
            time.sleep(0.25 * (2 ** (attempt - 1)))

    assert last_transient is not None
    raise MarketDataDownloadError(
        f"Public end-of-day download remained incomplete after {attempts} attempt(s): "
        f"{last_transient}"
    ) from last_transient
