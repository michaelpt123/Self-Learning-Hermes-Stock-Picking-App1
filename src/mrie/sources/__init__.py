"""Governed, source-neutral adapter foundation for MRIE."""

from mrie.sources.adapter import HistoryPageClient, YFinanceAdapter
from mrie.sources.mapping import YFinanceMapping, load_yfinance_mapping
from mrie.sources.models import HistoryRequest, SourceManifest, SourceRecord
from mrie.sources.universe import (
    CORE_UNIVERSE_SHA256,
    CORE_UNIVERSE_SYMBOLS,
    CORE_UNIVERSE_VERSION_ID,
    validate_ordered_core_universe,
)

__all__ = [
    "CORE_UNIVERSE_SHA256",
    "CORE_UNIVERSE_SYMBOLS",
    "CORE_UNIVERSE_VERSION_ID",
    "HistoryPageClient",
    "HistoryRequest",
    "SourceManifest",
    "SourceRecord",
    "YFinanceAdapter",
    "YFinanceMapping",
    "load_yfinance_mapping",
    "validate_ordered_core_universe",
]
