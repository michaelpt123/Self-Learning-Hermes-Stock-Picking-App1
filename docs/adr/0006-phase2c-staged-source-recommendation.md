# ADR 0006 — Staged Source Recommendation

**Status:** Accepted at Checkpoint 2C

**Date:** August 28, 2026

## Context

MRIE needs daily end-of-day price, volume, corporate actions, point-in-time constituents for breadth, later ETF-flow evidence, and later macro vintages. Checkpoint 2B established that Observed Flow, Estimated Flow, and Demand Proxy must remain separate and that immutable raw provenance and availability time are mandatory.

No reviewed retail provider supplies every requirement under clearly compatible standard terms. Several technically capable feeds require deletion after subscription termination or prohibit non-display analysis and derived works. ETF fund-flow products commonly calculate flow from shares outstanding and NAV rather than reporting transaction-level investor flows.

## Decision

MRIE recommends a split-source sequence for later user decision:

- validate Alpha Vantage premium as the preferred core EOD candidate;
- validate ETF Global Constituents through Massive as the preferred point-in-time breadth candidate;
- defer ETF Global Fund Flows until after the Demand Proxy baseline and classify it as Estimated Flow;
- use FRED/ALFRED later for approved macro series with vintage and source-rights controls; and
- retain TradingView Plus only as a human visual companion.

All commercial candidates remain conditional on written confirmation of automated private non-display use, permanent immutable raw retention, backups, derived analytics and private reports, post-cancellation rights, coverage, correction behavior, and account classification.

Checkpoint 2C does not select a source. Checkpoint 2D is the authorized consolidated source-plan and Phase 3 specification gate; source approval remains a later explicit user decision.

## Consequences

- Phase 3 can remain small and avoid paying for flow data before the price pipeline is accepted.
- Point-in-time breadth does not silently use today's holdings for historical dates.
- ETF Global's published fund-flow values remain Estimated Flow and cannot be described as institutional flow.
- Published retail terms that require raw deletion or prohibit non-display analytics fail MRIE's reproducibility gate.
- The likely staged planning cost is approximately $149/month for core EOD plus historical constituents, and approximately $248/month after the separate flow add-on, subject to current pricing and written license terms.
- Observed ETF flow remains `DATA_INSUFFICIENT` unless a later source provides direct creation/redemption evidence.

## Alternatives rejected

- **One all-in-one retail feed:** rejected because no reviewed provider met price, breadth, flow, point-in-time, and retention requirements together.
- **TradingView as machine data:** rejected because published terms prohibit non-display machine processing.
- **Tiingo standard plans:** rejected because raw data must be deleted after cancellation or downgrade.
- **Massive core individual plans:** rejected because published default market-data terms prohibit non-display use and derived works without separate permission.
- **Free sources only:** rejected as the final plan because they do not provide defensible six-month point-in-time breadth or governed ETF flow.
- **Institutional Lipper immediately:** rejected as premature and potentially disproportionate before a narrower ETF Global validation.
