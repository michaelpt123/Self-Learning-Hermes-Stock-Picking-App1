# ADR 0007 — Conditional Source Plan and Phase 3 Boundary

**Status:** Accepted at Checkpoint 2D and Phase 2

**Date:** August 28, 2026

## Context

Checkpoint 2C found no single retail source that satisfied core EOD, historical point-in-time constituents, ETF flow, licensing, immutable retention, and reproducibility. The user requested a consolidated plan, a Phase 3 specification, vendor licensing questions, and an assessment of free sites while prohibiting purchases, accounts, trials, connections, and downloads.

Free EOD plans can cover some technical needs but do not cover the full governed history. The initial study needs roughly six months plus warm-up for 200-session and 52-week measures, resulting in a 400-session core target. Current issuer pages and SEC Form N-PORT are useful corroborating sources but not daily point-in-time substitutes. ETF-flow products remain estimated unless direct creations/redemptions are sourced.

## Decision

MRIE adopts a conditional staged source-plan candidate:

- resolve written automation, retention, derived-use, cancellation, coverage, correction, and account-classification rights before source access;
- choose one core EOD source only after comparing the preferred Alpha Vantage candidate with the lower-cost EODHD alternative under identical gates;
- require at least 400 sessions for the frozen 19-instrument core;
- approval-gate point-in-time breadth inputs separately, with ETF Global Constituents through Massive as the preferred conditional candidate;
- defer ETF Global Fund Flows until after the Demand Proxy baseline and classify it only as Estimated Flow;
- use FRED/ALFRED later for approved macro series and vintages; and
- keep TradingView and other free display sites outside MRIE's machine-data boundary.

Phase 3 is divided into separately authorized checkpoints for adapter foundation, core controlled acquisition, breadth inputs, and final normalization/reproduction. Phase 3 remains unauthorized until a named source, access terms, and exact checkpoint are approved.

## Consequences

- MRIE can seek the least expensive source that passes without weakening quality or reproducibility.
- No-cost access may reduce evaluation cost but cannot shorten the 400-session requirement or replace point-in-time breadth.
- The $99 constituent add-on need not be purchased before its checkpoint is ready.
- The $99 flow add-on is not purchased during Phase 3.
- Breadth remains `DATA_INSUFFICIENT` if the constituent module is deferred.
- A provider's silent restatement or raw-deletion requirement remains disqualifying.
- Report delivery and scheduling remain later-phase work.

## Alternatives rejected

- **Free display websites as canonical inputs:** rejected because display availability does not establish automation, storage, retention, provenance, or point-in-time rights.
- **One year or 100 observations as the full dataset:** rejected because it cannot support the six-month study plus long-lookback warm-up without reducing the approved analytical quality.
- **Purchase every proposed feed before implementation:** rejected because constituents and flow should be paid for only when their checkpoint needs them.
- **Use current holdings for historical breadth:** rejected as look-ahead and membership leakage.
- **Call estimated ETF flow institutional flow:** rejected because the investor class is not identified.
- **Begin source contact or account creation in Checkpoint 2D:** rejected because the user expressly withheld authorization during 2D. After accepting Phase 2, the user separately authorized inquiry-only contact while continuing to prohibit account creation and every access action.
