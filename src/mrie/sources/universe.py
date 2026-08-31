"""Versioned, deterministic identity for MRIE's frozen core universe."""

from __future__ import annotations

import hashlib
import json
from typing import Final

CORE_UNIVERSE_SCHEMA_VERSION: Final = "mrie.core_universe.v1"
CORE_UNIVERSE_VERSION_ID: Final = "mrie.core19.v1"
CORE_UNIVERSE_SYMBOLS: Final[tuple[str, ...]] = (
    "XLK",
    "XLF",
    "XLI",
    "XLE",
    "XLV",
    "XLY",
    "XLP",
    "XLU",
    "XLB",
    "XLRE",
    "XLC",
    "SPY",
    "QQQ",
    "IWM",
    "GDX",
    "GLD",
    "TLT",
    "HYG",
    "UUP",
)
CORE_UNIVERSE: Final[frozenset[str]] = frozenset(CORE_UNIVERSE_SYMBOLS)

if len(CORE_UNIVERSE_SYMBOLS) != 19 or len(CORE_UNIVERSE) != 19:
    raise RuntimeError("The governed MRIE core universe must contain exactly 19 unique symbols.")


def core_universe_bytes() -> bytes:
    """Return the canonical byte identity used to bind manifests to the universe."""
    document = {
        "schema_version": CORE_UNIVERSE_SCHEMA_VERSION,
        "universe_version_id": CORE_UNIVERSE_VERSION_ID,
        "symbols": list(CORE_UNIVERSE_SYMBOLS),
    }
    return json.dumps(
        document,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


CORE_UNIVERSE_SHA256: Final = hashlib.sha256(core_universe_bytes()).hexdigest().upper()


def validate_ordered_core_universe(symbols: object) -> tuple[str, ...]:
    """Require the exact governed symbols in their deterministic request order."""
    if type(symbols) is not tuple:
        raise TypeError("The ordered core universe must be an exact tuple.")
    if any(type(symbol) is not str for symbol in symbols):
        raise TypeError("Every ordered core-universe symbol must be an exact string.")
    if symbols != CORE_UNIVERSE_SYMBOLS:
        raise ValueError("The ordered core universe does not match mrie.core19.v1.")
    return CORE_UNIVERSE_SYMBOLS
