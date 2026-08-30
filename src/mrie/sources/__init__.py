"""Governed, source-neutral adapter foundation for MRIE."""

from mrie.sources.adapter import HistoryPageClient, YFinanceAdapter
from mrie.sources.mapping import YFinanceMapping, load_yfinance_mapping
from mrie.sources.models import HistoryRequest, SourceManifest, SourceRecord

__all__ = [
    "HistoryPageClient",
    "HistoryRequest",
    "SourceManifest",
    "SourceRecord",
    "YFinanceAdapter",
    "YFinanceMapping",
    "load_yfinance_mapping",
]
