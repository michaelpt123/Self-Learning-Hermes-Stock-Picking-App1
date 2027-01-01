"""Static safety and scope checks for the manual TradingView Pine companion."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINE_PATH = ROOT / "tradingview" / "mrie_overnight_rotation_radar.pine"
SETUP_PATH = ROOT / "docs" / "TRADINGVIEW_PINE_SETUP.md"


def _pine_source() -> str:
    return PINE_PATH.read_text(encoding="utf-8")


def _reference_outcome(
    *,
    base_ready: bool = True,
    corporate_action: bool = False,
    direction: int = 1,
    evaluation_ready: bool = True,
    retention: float = 0.75,
    directional_move: float = 0.25,
    directional_rs: float = 0.20,
    volume_ratio: float = 1.75,
    move_floor: float = 0.10,
) -> str:
    """Small executable statement of the frozen 60-minute classification policy."""
    if not base_ready:
        return "DATA_INCOMPLETE"
    if corporate_action:
        return "CORPORATE_ACTION"
    if direction == 0:
        return "NO_DISLOCATION"
    if not evaluation_ready:
        return "DATA_INCOMPLETE"
    if (
        retention >= 0.50
        and directional_move >= move_floor
        and directional_rs >= 0.10
        and volume_ratio >= 1.50
    ):
        return "UP_CONTINUATION" if direction > 0 else "DOWN_CONTINUATION"
    if retention <= 0.0 and directional_move <= -move_floor and directional_rs <= -0.10:
        return "UP_REVERSED" if direction > 0 else "DOWN_REVERSED"
    return "MIXED_UNRESOLVED"


def test_pine_companion_is_v6_indicator_not_strategy() -> None:
    source = _pine_source()

    assert source.startswith("//@version=6\n")
    assert re.search(r"\bindicator\s*\(", source)
    shorttitle = re.search(r'shorttitle\s*=\s*"([^"]+)"', source)
    assert shorttitle is not None
    assert len(shorttitle.group(1)) <= 10
    assert not re.search(r"\bstrategy\s*\(", source)
    assert "strategy." not in source
    assert not re.search(r"\b(?:buy|sell|order|entry|exit)\s*\(", source, re.IGNORECASE)


def test_pine_companion_covers_the_mrie_sector_universe_and_spy() -> None:
    source = _pine_source()

    for ticker in ("XLK", "XLF", "XLI", "XLE", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"):
        assert f'"{ticker}"' in source
    assert 'input.symbol("AMEX:SPY"' in source


def test_pine_companion_accepts_but_labels_tradingview_cboe_substitution() -> None:
    source = _pine_source()

    assert 'standardChartTicker == "AMEX:" + syminfo.ticker' in source
    assert 'standardChartTicker == "BATS:" + syminfo.ticker' in source
    assert "supportedSectorListing = primarySectorListing or cboeIndicativeListing" in source
    assert 'studyDataStatus + " | CBOE INDICATIVE"' in source
    assert '"CBOE INDICATIVE - NOT A FORECAST"' in source


def test_pine_companion_fails_closed_and_uses_confirmed_non_lookahead_data() -> None:
    source = _pine_source()

    assert "chart.is_standard" in source
    assert "timeframe.isintraday" in source
    assert "session.isfirstbar_regular" in source
    assert "session.ispremarket" in source
    assert "session.ispostmarket" in source
    assert "barstate.isconfirmed" in source
    assert "gaps = barmerge.gaps_on" in source
    assert "lookahead = barmerge.lookahead_off" in source
    assert source.count("lookahead = barmerge.lookahead_on") == 2
    assert re.search(
        r'request\.security\(regularTicker, "1D",\s*'
        r"\[close\[1\], ta\.atr\(atrLength\)\[1\]\].{0,160}"
        r"lookahead = barmerge\.lookahead_on",
        source,
        re.DOTALL,
    )
    assert re.search(
        r'request\.security\(benchmarkRegularTicker, "1D", close\[1\],.{0,160}'
        r"lookahead = barmerge\.lookahead_on",
        source,
        re.DOTALL,
    )
    for prohibited in ("varip", "timenow", "request.security_lower_tf"):
        assert prohibited not in source
    assert "terminalOutcome != OUTCOME_DATA_INCOMPLETE" in source


def test_reference_classifier_covers_decisive_and_exclusion_cases() -> None:
    assert _reference_outcome() == "UP_CONTINUATION"
    assert _reference_outcome(direction=-1) == "DOWN_CONTINUATION"
    assert (
        _reference_outcome(retention=-0.10, directional_move=-0.20, directional_rs=-0.15)
        == "UP_REVERSED"
    )
    assert (
        _reference_outcome(
            direction=-1,
            retention=-0.10,
            directional_move=-0.20,
            directional_rs=-0.15,
        )
        == "DOWN_REVERSED"
    )
    assert _reference_outcome(volume_ratio=1.20) == "MIXED_UNRESOLVED"
    assert _reference_outcome(evaluation_ready=False) == "DATA_INCOMPLETE"
    assert _reference_outcome(base_ready=False) == "DATA_INCOMPLETE"
    assert _reference_outcome(corporate_action=True) == "CORPORATE_ACTION"
    assert _reference_outcome(direction=0) == "NO_DISLOCATION"


def test_pine_companion_requires_minimum_off_hours_phase_coverage() -> None:
    source = _pine_source()

    assert "cyclePhaseCoverageComplete" in source
    assert "minimumPhaseCoverage" in source
    assert "cyclePostmarketBars >= minimumPhaseBars" in source
    assert "cyclePremarketBars >= minimumPhaseBars" in source
    assert "cycleOvernightBars >= minimumPhaseBars" in source
    assert "cyclePairedLast" in source
    assert "cycleBenchmarkPairedLast" in source


def test_pine_companion_separates_current_preliminary_and_prior_frozen_states() -> None:
    source = _pine_source()

    assert 'cycleActive ? "NOT LOCKED"' in source
    assert '"CURRENT OFF-HOURS - PRELIMINARY"' in source
    assert '"CURRENT BUILDING; PRIOR: "' in source
    assert 'string priorSectionPrefix = cycleActive ? "Prior " : ""' in source
    assert '"N/A / N/A / N/A / N/A"' in source


def test_pine_companion_excludes_invalid_volume_baselines() -> None:
    source = _pine_source()

    assert "not lockedMultiDayCycle and not lockedCorporateAction" in source
    assert source.count("bool sample15Valid = not lockedCorporateAction") == 1
    assert source.count("bool sample30Valid = not lockedCorporateAction") == 1
    assert source.count("bool sample60Valid = not lockedCorporateAction") == 1


def test_pine_companion_freezes_volume_readiness_before_current_sample() -> None:
    source = _pine_source()

    assert "evaluationVolumeHistoryCount := array.size(rthVolume60History)" in source
    assert (
        "evaluationVolumeModelReady := evaluationVolumeHistoryCount >= requiredVolumeSamples"
        in source
    )
    assert (
        "volumeRatio60 := sample60Valid and\n                 evaluationVolumeModelReady" in source
    )
    assert "nextVolumeHistoryCount := array.size(rthVolume60History)" in source
    assert '"60M DATA INCOMPLETE - OBSERVATION ONLY"' in source
    assert '" | next: " + str.tostring(nextVolumeHistoryCount)' in source


def test_pine_alerts_are_human_readable_and_not_machine_payloads() -> None:
    source = _pine_source()

    assert source.count("alertcondition(") == 2
    assert not re.search(r"(?<!condition)\balert\s*\(", source)
    for prohibited in ("webhook", "payload", '"schema"', "api_key", "secret", "credential"):
        assert prohibited not in source.lower()
    assert "Research only; no trade instruction." in source


def test_pine_exposes_one_shot_watchlist_alert_trigger() -> None:
    source = _pine_source()

    assert (
        "float watchlistEarlyRotationTrigger = "
        "overnightDislocationLockedEvent ? 1.0 : 0.0" in source
    )
    assert re.search(
        r'plot\(watchlistEarlyRotationTrigger, "MRIE watchlist dislocation pulse",\s*'
        r"display = display\.data_window, editable = false\)",
        source,
    )


def test_pine_companion_preserves_claim_boundary() -> None:
    source = _pine_source().lower()

    assert "demand/flow proxies" in source
    assert "do not identify institutional activity or actual fund flow" in source
    assert "does not place orders" in source


def test_setup_document_preserves_manual_tradingview_boundary() -> None:
    setup = SETUP_PATH.read_text(encoding="utf-8").lower()

    assert "human visual companion" in setup
    assert "do not enter a webhook url" in setup
    assert "do not route tradingview alerts or alert payloads into mrie" in setup
    assert "research classifications, not buy, sell" in setup
    assert "unadjusted tradable prices" in setup
    assert "1, 3, 5, and 15 minutes" in setup
    assert "not a complete corporate-action calendar" in setup
