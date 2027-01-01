"""Stable, human-readable configuration for the market-rotation MVP."""

from __future__ import annotations

from typing import Final

from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS

SCHEMA_VERSION: Final = "mrie.market_rotation_mvp.v1"
BENCHMARK: Final = "SPY"
SECTORS: Final[tuple[str, ...]] = CORE_UNIVERSE_SYMBOLS[:11]
CONTEXT_SYMBOLS: Final[tuple[str, ...]] = CORE_UNIVERSE_SYMBOLS[12:]
ALL_SYMBOLS: Final[tuple[str, ...]] = CORE_UNIVERSE_SYMBOLS

SECTOR_NAMES: Final[dict[str, str]] = {
    "XLK": "Technology",
    "XLF": "Financials",
    "XLI": "Industrials",
    "XLE": "Energy",
    "XLV": "Health Care",
    "XLY": "Consumer Discretionary",
    "XLP": "Consumer Staples",
    "XLU": "Utilities",
    "XLB": "Materials",
    "XLRE": "Real Estate",
    "XLC": "Communication Services",
}

CONTEXT_NAMES: Final[dict[str, str]] = {
    "QQQ": "Nasdaq 100",
    "IWM": "Russell 2000",
    "GDX": "Gold Miners",
    "GLD": "Gold",
    "TLT": "Long Treasuries",
    "HYG": "High-Yield Credit",
    "UUP": "U.S. Dollar",
}

LOOKBACKS: Final[tuple[int, ...]] = (5, 20, 60)
FORWARD_HORIZONS: Final[tuple[int, ...]] = (3, 5, 10, 20, 60)

# Each component is a cross-sector percentile from 0 to 100. The weighted mean
# is therefore also a directly interpretable 0-100 score.
SCORE_WEIGHTS: Final[dict[str, int]] = {
    "relative_strength_5": 15,
    "relative_strength_20": 25,
    "relative_strength_60": 20,
    "momentum_acceleration": 15,
    "trend": 10,
    "volume_confirmation": 10,
    "drawdown_resilience": 5,
}

ENTRY_RANK_MAX: Final = 3
EXIT_RANK_MIN: Final = 6
STATE_PERSISTENCE: Final = 3
HANDOFF_WINDOW: Final = 10
HISTORY_SESSIONS: Final = 126

SOURCE_NAME: Final = "Yahoo Finance public end-of-day data via yfinance"
PRICE_BASIS: Final = "Adjusted close (latest-revised history)"
CLAIM_LABEL: Final = "Demand/flow proxies — not actual ETF fund flows"

# Frozen retrospective event-detection policy.  These values define evaluation
# labels and alert matching; they do not alter the live Rotation Score.
BACKTEST_POLICY_VERSION: Final = "mrie.rotation_event_backtest.v1"
EVENT_HORIZON: Final = 10
EVENT_PRIOR_LOOKBACK: Final = 20
EVENT_TOP_K: Final = 3
EVENT_MIN_RELATIVE_RETURN: Final = 0.0
EVENT_PERSISTENCE: Final = 3
PRECURSOR_MIN_LEAD: Final = 1
PRECURSOR_MAX_LEAD: Final = 10
PRECURSOR_DAILY_LIMIT: Final = 5
ALERT_COOLDOWN: Final = 5

# Frozen before the first prospective paper hypothesis. Existing history has
# already been inspected and is retrospective development evidence only; it is
# not an untouched holdout. The first genuinely unseen target session is the
# 2026-11-27 early-close session. The rule must not be tuned while this ledger
# accumulates its predeclared 63-session initial and 126-session final samples.
NEXT_DAY_POLICY_VERSION: Final = "mrie.next_day_policy.v1"
NEXT_DAY_POLICY_FROZEN_AT_UTC: Final = "2026-11-26T15:33:05Z"
NEXT_DAY_PROSPECTIVE_FIRST_TARGET: Final = "2026-11-27"
NEXT_DAY_PROSPECTIVE_INITIAL_REVIEW: Final = 63
NEXT_DAY_PROSPECTIVE_FINAL_REVIEW: Final = 126
