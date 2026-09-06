"""Pure, versioned Demand Proxy measures for the Phase 4 baseline.

Every function reads only values at or before the decision session ``T`` (feature lag
zero) and reports ``DATA_INSUFFICIENT`` instead of imputing anything.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import median
from typing import Final

DATA_INSUFFICIENT: Final[str] = "DATA_INSUFFICIENT"
OK: Final[str] = "OK"


@dataclass(frozen=True, slots=True)
class MeasureValue:
    """One measure outcome with its status."""

    value: float | None
    status: str


def _valid(value: float | None) -> bool:
    return value is not None and math.isfinite(value) and value > 0


def log_return(prices: Sequence[float | None], index: int, lookback: int) -> MeasureValue:
    """``ln(P[T]) - ln(P[T - L])`` using only the two endpoints at or before ``T``."""
    if lookback < 1 or index < lookback or index >= len(prices):
        return MeasureValue(None, DATA_INSUFFICIENT)
    current = prices[index]
    previous = prices[index - lookback]
    if not _valid(current) or not _valid(previous):
        return MeasureValue(None, DATA_INSUFFICIENT)
    assert current is not None and previous is not None
    return MeasureValue(math.log(current) - math.log(previous), OK)


def relative_strength(
    sector_prices: Sequence[float | None],
    benchmark_prices: Sequence[float | None],
    index: int,
    lookback: int,
) -> MeasureValue:
    """Change in ``ln(sector / benchmark)`` over the lookback (sector minus benchmark log return)."""
    sector = log_return(sector_prices, index, lookback)
    benchmark = log_return(benchmark_prices, index, lookback)
    if sector.value is None or benchmark.value is None:
        return MeasureValue(None, DATA_INSUFFICIENT)
    return MeasureValue(sector.value - benchmark.value, OK)


def volume_participation(
    volumes: Sequence[float | None],
    index: int,
    *,
    numerator_sessions: int,
    denominator_sessions: int,
) -> MeasureValue:
    """Mean volume over the last ``numerator_sessions`` divided by the trailing median."""
    if index + 1 < denominator_sessions or index + 1 < numerator_sessions or index >= len(volumes):
        return MeasureValue(None, DATA_INSUFFICIENT)
    recent = volumes[index + 1 - numerator_sessions : index + 1]
    trailing = volumes[index + 1 - denominator_sessions : index + 1]
    if any(
        value is None or not math.isfinite(value) or value < 0 for value in (*recent, *trailing)
    ):
        return MeasureValue(None, DATA_INSUFFICIENT)
    recent_values = [float(value) for value in recent if value is not None]
    trailing_values = [float(value) for value in trailing if value is not None]
    trailing_median = float(median(trailing_values))
    if trailing_median <= 0:
        return MeasureValue(None, DATA_INSUFFICIENT)
    return MeasureValue(sum(recent_values) / len(recent_values) / trailing_median, OK)


def sample_standard_deviation(values: Sequence[float]) -> float:
    """Sample standard deviation with ``n - 1`` degrees of freedom; zero for fewer than two."""
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return math.sqrt(variance)


def cross_sectional_z(values: Sequence[float]) -> tuple[float, ...]:
    """Z-scores across a population; zero dispersion maps every member to zero."""
    if not values:
        return ()
    mean = sum(values) / len(values)
    deviation = sample_standard_deviation(values)
    if deviation == 0.0:
        return tuple(0.0 for _ in values)
    return tuple((value - mean) / deviation for value in values)


def composite(z_scores: Sequence[float], weights: Sequence[int]) -> float:
    """Weighted mean of per-lookback z-scores (equal weights under policy v1)."""
    if len(z_scores) != len(weights) or not weights:
        raise ValueError("composite requires one weight per z-score")
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("composite weights must be positive")
    return sum(z * weight for z, weight in zip(z_scores, weights, strict=True)) / total_weight


def rank_descending(
    scores: Sequence[tuple[str, float]],
    universe_order: Sequence[str],
) -> dict[str, int]:
    """Rank 1 is the highest score; ties break by universe order, never arbitrarily."""
    position = {symbol: index for index, symbol in enumerate(universe_order)}
    ordered = sorted(scores, key=lambda item: (-item[1], position[item[0]]))
    return {symbol: rank for rank, (symbol, _score) in enumerate(ordered, start=1)}
