"""Focused tests for the frozen, ordered core-universe identity."""

from __future__ import annotations

import hashlib
import json

import pytest

from mrie.sources.universe import (
    CORE_UNIVERSE,
    CORE_UNIVERSE_SCHEMA_VERSION,
    CORE_UNIVERSE_SHA256,
    CORE_UNIVERSE_SYMBOLS,
    CORE_UNIVERSE_VERSION_ID,
    core_universe_bytes,
    validate_ordered_core_universe,
)


def test_core_universe_has_exact_governed_order_and_identity() -> None:
    assert CORE_UNIVERSE_SYMBOLS == (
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
    assert len(CORE_UNIVERSE_SYMBOLS) == len(CORE_UNIVERSE) == 19
    assert CORE_UNIVERSE_VERSION_ID == "mrie.core19.v1"

    payload = core_universe_bytes()
    decoded = json.loads(payload)
    assert decoded == {
        "schema_version": CORE_UNIVERSE_SCHEMA_VERSION,
        "universe_version_id": CORE_UNIVERSE_VERSION_ID,
        "symbols": list(CORE_UNIVERSE_SYMBOLS),
    }
    assert hashlib.sha256(payload).hexdigest().upper() == CORE_UNIVERSE_SHA256


def test_validate_ordered_core_universe_rejects_every_shape_change() -> None:
    assert validate_ordered_core_universe(CORE_UNIVERSE_SYMBOLS) is CORE_UNIVERSE_SYMBOLS

    with pytest.raises(TypeError, match="exact tuple"):
        validate_ordered_core_universe(list(CORE_UNIVERSE_SYMBOLS))
    with pytest.raises(TypeError, match="exact string"):
        validate_ordered_core_universe((*CORE_UNIVERSE_SYMBOLS[:-1], 1))
    with pytest.raises(ValueError, match="does not match"):
        validate_ordered_core_universe(tuple(reversed(CORE_UNIVERSE_SYMBOLS)))
    with pytest.raises(ValueError, match="does not match"):
        validate_ordered_core_universe(CORE_UNIVERSE_SYMBOLS[:-1])
    with pytest.raises(ValueError, match="does not match"):
        validate_ordered_core_universe((*CORE_UNIVERSE_SYMBOLS, "AAPL"))
