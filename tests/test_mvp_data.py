"""Tests for the MVP's small public end-of-day data adapter."""

from __future__ import annotations

from datetime import UTC, datetime

import pandas as pd
import pytest
import yfinance as yf  # type: ignore[import-untyped]

from mrie.mvp import data as data_module
from mrie.mvp.config import ALL_SYMBOLS, SOURCE_NAME
from mrie.mvp.data import (
    DERIVED_BAR_COLUMNS,
    NORMALIZED_COLUMNS,
    IncompleteMarketDataError,
    MarketDataDownloadError,
    MarketDataValidationError,
    download_public_eod,
    normalize_download,
    validate_market_frame,
)


def yahoo_frame(
    *,
    sessions: int = 320,
    symbols: tuple[str, ...] = ALL_SYMBOLS,
    end: str | None = None,
    include_ohlc: bool = True,
) -> pd.DataFrame:
    dates = (
        pd.bdate_range(end=end, periods=sessions)
        if end is not None
        else pd.bdate_range("2025-01-02", periods=sessions)
    )
    fields = (
        ("Open", "High", "Low", "Close", "Adj Close", "Volume")
        if include_ohlc
        else ("Adj Close", "Volume")
    )
    columns = pd.MultiIndex.from_product([fields, symbols], names=("Price", "Ticker"))
    raw = pd.DataFrame(index=dates, columns=columns, dtype=float)
    for symbol_index, symbol in enumerate(symbols):
        adjusted_close = [
            100.0 + symbol_index + session_index * 0.1 for session_index in range(sessions)
        ]
        raw[("Adj Close", symbol)] = adjusted_close
        raw[("Volume", symbol)] = [
            1_000_000.0 + symbol_index * 1_000 + session_index for session_index in range(sessions)
        ]
        if include_ohlc:
            unadjusted_close = [value * 2.0 for value in adjusted_close]
            raw[("Open", symbol)] = [value - 2.0 for value in unadjusted_close]
            raw[("High", symbol)] = [value + 4.0 for value in unadjusted_close]
            raw[("Low", symbol)] = [value - 4.0 for value in unadjusted_close]
            raw[("Close", symbol)] = unadjusted_close
    return raw


@pytest.fixture
def market_frame() -> pd.DataFrame:
    return normalize_download(yahoo_frame())


def test_normalize_download_accepts_both_yahoo_multiindex_orientations() -> None:
    raw = yahoo_frame(sessions=3, symbols=("XLK", "SPY"))
    field_first = normalize_download(raw, symbols=("XLK", "SPY"))
    symbol_first_raw = raw.swaplevel(0, 1, axis=1).sort_index(axis=1)
    symbol_first = normalize_download(symbol_first_raw, symbols=("XLK", "SPY"))

    pd.testing.assert_frame_equal(field_first, symbol_first)
    assert tuple(field_first.columns) == NORMALIZED_COLUMNS
    assert field_first["symbol"].tolist() == ["XLK", "SPY", "XLK", "SPY", "XLK", "SPY"]
    assert field_first["date"].dt.tz is None
    assert field_first.loc[0, "adjusted_close"] == pytest.approx(100.0)
    assert field_first.loc[0, "adjusted_open"] == pytest.approx(99.0)
    assert field_first.loc[0, "adjusted_high"] == pytest.approx(102.0)
    assert field_first.loc[0, "adjusted_low"] == pytest.approx(98.0)
    assert field_first.loc[1, "volume"] == pytest.approx(1_001_000.0)
    assert pd.isna(field_first.loc[0, "opening_gap"])
    assert field_first.loc[2, "opening_gap"] == pytest.approx(99.1 / 100.0 - 1.0)
    # Both return-like primitives are decimal ratios, not percentage points.
    assert field_first.loc[0, "intraday_range"] == pytest.approx(4.0 / 99.0)
    assert field_first.loc[0, "close_location"] == pytest.approx(0.5)


def test_normalize_download_accepts_flat_single_symbol_and_rejects_bad_shapes() -> None:
    flat = pd.DataFrame(
        {"Adj Close": [100.0, 101.0], "Volume": [10.0, 11.0]},
        index=pd.bdate_range("2026-01-02", periods=2),
    )
    normalized = normalize_download(flat, symbols=("SPY",))
    assert normalized["symbol"].tolist() == ["SPY", "SPY"]
    assert (
        normalized.loc[:, list((*data_module.ADJUSTED_OHLC_COLUMNS, *DERIVED_BAR_COLUMNS))]
        .isna()
        .all(axis=None)
    )

    with pytest.raises(data_module.MarketDataNormalizationError, match="one-symbol"):
        normalize_download(flat, symbols=("SPY", "XLK"))
    with pytest.raises(IncompleteMarketDataError, match="returned no daily bars"):
        normalize_download(pd.DataFrame())
    with pytest.raises(data_module.MarketDataNormalizationError, match="adjusted close"):
        normalize_download(
            pd.DataFrame(
                [[1.0]],
                index=pd.bdate_range("2026-01-02", periods=1),
                columns=pd.MultiIndex.from_tuples([("Close", "SPY")]),
            )
        )

    partial_ohlc = flat.assign(Open=[99.0, 100.0])
    with pytest.raises(data_module.MarketDataNormalizationError, match="all regular-session"):
        normalize_download(partial_ohlc, symbols=("SPY",))


def test_normalize_download_uses_chronological_same_symbol_prior_close() -> None:
    raw = yahoo_frame(sessions=3, symbols=("XLK", "SPY")).iloc[::-1]

    normalized = normalize_download(raw, symbols=("XLK", "SPY"))

    for symbol in ("XLK", "SPY"):
        rows = normalized[normalized["symbol"] == symbol].reset_index(drop=True)
        assert rows["date"].is_monotonic_increasing
        assert pd.isna(rows.loc[0, "opening_gap"])
        assert rows.loc[1, "opening_gap"] == pytest.approx(
            rows.loc[1, "adjusted_open"] / rows.loc[0, "adjusted_close"] - 1.0
        )


def test_normalize_download_marks_zero_range_close_location_undefined() -> None:
    raw = pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [100.0, 102.0],
            "Low": [100.0, 100.0],
            "Close": [100.0, 101.0],
            "Adj Close": [50.0, 50.5],
            "Volume": [10.0, 11.0],
        },
        index=pd.bdate_range("2026-01-02", periods=2),
    )

    normalized = normalize_download(raw, symbols=("SPY",))

    assert normalized.loc[0, "intraday_range"] == pytest.approx(0.0)
    assert pd.isna(normalized.loc[0, "close_location"])
    assert normalized.loc[1, "close_location"] == pytest.approx(0.5)


def test_validate_market_frame_enforces_completeness_and_numeric_quality(
    market_frame: pd.DataFrame,
) -> None:
    validate_market_frame(market_frame)

    with pytest.raises(IncompleteMarketDataError, match="exact 19-symbol"):
        validate_market_frame(market_frame[market_frame["symbol"] != "UUP"])

    duplicate = pd.concat([market_frame, market_frame.iloc[[0]]], ignore_index=True)
    with pytest.raises(MarketDataValidationError, match="duplicate"):
        validate_market_frame(duplicate)

    nonpositive = market_frame.copy()
    nonpositive.loc[0, "adjusted_close"] = 0.0
    with pytest.raises(MarketDataValidationError, match="positive"):
        validate_market_frame(nonpositive)

    negative_volume = market_frame.copy()
    negative_volume.loc[0, "volume"] = -1.0
    with pytest.raises(MarketDataValidationError, match="nonnegative"):
        validate_market_frame(negative_volume)

    short = market_frame.groupby("symbol", sort=False).head(299)
    with pytest.raises(IncompleteMarketDataError, match="at least 300"):
        validate_market_frame(short)

    latest = market_frame["date"].max()
    stale = market_frame[
        (market_frame["symbol"] != "UUP")
        | (market_frame["date"] <= latest - pd.Timedelta(10, unit="D"))
    ]
    with pytest.raises(IncompleteMarketDataError, match="stale"):
        validate_market_frame(stale)


def test_validate_market_frame_accepts_legacy_schema_and_rejects_bad_extended_bars(
    market_frame: pd.DataFrame,
) -> None:
    legacy = market_frame.loc[:, list(data_module.REQUIRED_COLUMNS)]
    validate_market_frame(legacy)

    incomplete_schema = market_frame.drop(columns="close_location")
    with pytest.raises(MarketDataValidationError, match="missing columns"):
        validate_market_frame(incomplete_schema)

    impossible = market_frame.copy()
    impossible.loc[0, "adjusted_high"] = impossible.loc[0, "adjusted_close"] - 1.0
    with pytest.raises(MarketDataValidationError, match="impossible"):
        validate_market_frame(impossible)

    rounding_noise = market_frame.copy()
    close = float(rounding_noise.loc[0, "adjusted_close"])
    low = float(rounding_noise.loc[0, "adjusted_low"])
    open_value = float(rounding_noise.loc[0, "adjusted_open"])
    rounding_noise.loc[0, "adjusted_high"] = close - 1e-13
    high_low = float(rounding_noise.loc[0, "adjusted_high"]) - low
    rounding_noise.loc[0, "intraday_range"] = high_low / open_value
    rounding_noise.loc[0, "close_location"] = (close - low) / high_low
    validate_market_frame(rounding_noise)

    wrong_gap = market_frame.copy()
    second_xlk = wrong_gap.index[wrong_gap["symbol"] == "XLK"][1]
    wrong_gap.loc[second_xlk, "opening_gap"] = 0.99
    with pytest.raises(MarketDataValidationError, match="opening_gap"):
        validate_market_frame(wrong_gap)

    partial_row = market_frame.copy()
    partial_row.loc[0, "adjusted_open"] = float("nan")
    with pytest.raises(MarketDataValidationError, match="supplied together"):
        validate_market_frame(partial_row)


def test_download_public_eod_retries_transient_failure_and_records_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[dict[str, object]] = []
    responses: list[object] = [
        TimeoutError("temporary timeout"),
        yahoo_frame(end="2026-11-24"),
    ]

    def fake_download(**kwargs: object) -> pd.DataFrame:
        calls.append(kwargs)
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        assert isinstance(response, pd.DataFrame)
        return response

    sleeps: list[float] = []
    monkeypatch.setattr(yf, "download", fake_download)
    monkeypatch.setattr(data_module.time, "sleep", sleeps.append)
    monkeypatch.setattr(
        data_module,
        "_utc_now",
        lambda: datetime(2026, 11, 25, 19, 30, tzinfo=UTC),
    )

    frame, metadata = download_public_eod(years=3, attempts=3, timeout=20)

    assert len(calls) == 2 and sleeps == [0.25]
    assert calls[0] == {
        "tickers": list(ALL_SYMBOLS),
        "start": "2023-10-26",
        "end": "2026-11-26",
        "interval": "1d",
        "auto_adjust": False,
        "actions": False,
        "progress": False,
        "threads": True,
        "timeout": 20,
    }
    assert len(frame) == 320 * len(ALL_SYMBOLS)
    assert metadata["source"] == SOURCE_NAME
    assert metadata["retrieved_at_utc"] == "2026-11-25T19:30:00+00:00"
    assert metadata["requested_years"] == 3
    assert metadata["last_session"] == frame["date"].max().date().isoformat()
    assert metadata["last_completed_session"] == "2026-11-24"
    assert metadata["completed_session_lag"] == 0
    assert metadata["in_progress_bar_excluded"] is False
    assert metadata["row_count"] == len(frame)
    assert metadata["symbol_count"] == 19
    assert any("not actual ETF fund flows" in item for item in metadata["limitations"])


def test_download_public_eod_excludes_current_in_progress_xnys_bar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(yf, "download", lambda **_kwargs: yahoo_frame(end="2026-11-25"))
    monkeypatch.setattr(
        data_module,
        "_utc_now",
        # 14:30 New York: the November 25 session is still in progress.
        lambda: datetime(2026, 11, 25, 19, 30, tzinfo=UTC),
    )

    frame, metadata = download_public_eod(attempts=1)

    assert frame["date"].max().date().isoformat() == "2026-11-24"
    assert metadata["last_completed_session"] == "2026-11-24"
    assert metadata["last_session"] == "2026-11-24"
    assert metadata["in_progress_bar_excluded"] is True


def test_download_public_eod_does_not_retry_nontransient_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0

    def fail_download(**_kwargs: object) -> pd.DataFrame:
        nonlocal calls
        calls += 1
        raise RuntimeError("permanent provider contract error")

    monkeypatch.setattr(yf, "download", fail_download)
    with pytest.raises(MarketDataDownloadError, match="contract error"):
        download_public_eod(attempts=3)
    assert calls == 1


def test_download_public_eod_rejects_a_wholly_stale_feed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(yf, "download", lambda **_kwargs: yahoo_frame(end="2024-11-25"))
    monkeypatch.setattr(
        data_module,
        "_utc_now",
        lambda: datetime(2026, 11, 25, 19, 30, tzinfo=UTC),
    )

    with pytest.raises(MarketDataDownloadError, match="feed is stale"):
        download_public_eod(attempts=1)


def test_download_public_eod_exhausts_bounded_incomplete_response_retries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(yf, "download", lambda **_kwargs: pd.DataFrame())
    monkeypatch.setattr(data_module.time, "sleep", lambda _seconds: None)
    with pytest.raises(MarketDataDownloadError, match="after 2 attempt"):
        download_public_eod(attempts=2)

    for kwargs in (
        {"years": 1},
        {"attempts": 0},
        {"attempts": 6},
        {"timeout": 0},
        {"timeout": 121},
    ):
        with pytest.raises(ValueError):
            download_public_eod(**kwargs)


def test_proxy_denial_surfaces_instead_of_retrying_empty_bars(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import logging

    logger = logging.getLogger("yfinance")
    calls = 0

    def denied(**_kwargs: object) -> pd.DataFrame:
        nonlocal calls
        calls += 1
        logger.error("Failed to get ticker 'SPY': CONNECT tunnel failed, response 403")
        return pd.DataFrame()

    monkeypatch.setattr(yf, "download", denied)
    previous = list(logger.filters)
    with pytest.raises(data_module.MarketDataAccessError, match=r"query2\.finance\.yahoo\.com"):
        download_public_eod(attempts=3)
    assert calls == 1
    assert logger.filters == previous
