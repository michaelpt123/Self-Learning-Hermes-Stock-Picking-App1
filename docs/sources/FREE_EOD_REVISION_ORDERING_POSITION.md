# Free EOD Revision-Ordering Position

**Date:** September 6, 2026
**Status:** `NO_QUALIFYING_REVIEWED_FREE_REPLACEMENT / YAHOO_REMAINS_PROVISIONAL`
**Scope:** Frozen 19-instrument ETF end-of-day price, volume, distribution, and split history
**Evidence basis:** Accepted project-local Phase 2 source records; no new network access

## Decision

MRIE has not identified a reviewed no-cost source that simultaneously provides:

- the frozen 19-ETF universe;
- at least 400 complete U.S. trading sessions;
- raw and adjusted price history plus volume, distributions, and splits;
- trustworthy provider-supplied revision ordering, correction timestamps, or historical vintages; and
- the retention and private-analysis rights required for reproducibility.

Yahoo/yfinance therefore remains MRIE's provisional core end-of-day source under ADR 0008. This is a practical source choice, not a claim that Yahoo supplies authoritative historical revision order.

## Why the reviewed free alternatives do not replace it

- Alpha Vantage's reviewed free ordinary daily service is a compact recent series and does not document a historical correction-vintage feed.
- EODHD's reviewed free plan supplies only the past year, which is shorter than MRIE's 400-session requirement, and its point-in-time correction history is not documented.
- FRED/ALFRED supplies trustworthy vintage dates for many macroeconomic series, but it is not a source for the required ETF OHLCV and corporate-action history.
- The accepted Phase 2 evaluation concluded that no reviewed retail EOD source supplied a complete correction-vintage feed and that no reviewed no-cost combination met the full history, correction, and rights contract.

The governing evidence is in [`PHASE_2C_SOURCE_EVALUATION.md`](PHASE_2C_SOURCE_EVALUATION.md), [`PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md`](PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md), and [`../adr/0008-yfinance-provisional-core-eod-risk-exception.md`](../adr/0008-yfinance-provisional-core-eod-risk-exception.md).

## Materiality and revisit rule

The user's September 6 decision is preserved in accepted IR-D1 v1.4: the unweighted mean absolute revision ratio is calculated only across changed, comparable, nonzero-prior records. A result strictly below 1% receives `USER_NUMERIC_TOLERANCE_MET`, but every difference remains recorded and any changed rank, threshold, leadership state, episode, handoff, entry/exit date, leader set, or report classification overrides the numeric tolerance as `REVISION_SENSITIVE`.

MRIE will not block the build merely because Yahoo lacks provider-authenticated revision order. Instead, it will preserve each MRIE-received vintage, compare them without “latest retrieved wins,” measure both numerical and research-output sensitivity, and carry the claim ceiling `INFERRED`.

One narrow sparse-event ambiguity is also preserved rather than hidden. Yahoo may explicitly report a zero cash distribution while the accepted sparse silver contract emits no silver observation for that zero. IR-I1 retains the raw-reported zero in exact companion evidence. Inside the common comparison window it is `NOT_COMPARABLE / RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION`; inside the extension window it is a `NEW_SESSION_OBSERVATION`. It is excluded from the 1% denominator, does not by itself create a revision-sensitive conclusion, and remains available for review. MRIE will revisit this representation if such evidence is observed in a governed vintage or changes a governed research output.

Reconsidering another provider is deferred until one of these occurs:

1. the measured two-vintage comparison is materially revision-sensitive;
2. a free or affordable provider supplies documented, trustworthy revision ordering and passes MRIE's coverage, quality, rights, and retention gates; or
3. the completed product shows that provider uncertainty materially limits its intended research use.

This record authorizes no account, credential, provider connection, network request, data retrieval, purchase, subscription, or source replacement.
