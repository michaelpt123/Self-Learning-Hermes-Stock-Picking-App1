# ADR 0008 — yfinance Provisional Core EOD Risk Exception

**Status:** Accepted by explicit user governance decision

**Date:** August 29, 2026

## Context

The accepted Phase 2 source plan required affirmative automated-use, retention, post-cancellation-use, and revision-history evidence before a provider could be selected. The available Yahoo/yfinance evidence does not satisfy that standard: the licensing basis for automated retrieval and permanent local retention remains uncertain, and previously published adjusted history can be silently revised without provider-supplied vintages or correction identifiers.

The user explicitly decided on August 29, 2026 to accept both limitations through a governance change. The user believes that the relatively small number and size of historical changes are unlikely to alter conclusions drawn from the much larger dataset. That materiality judgment is recorded as `BELIEVED`, not `VERIFIED`, until MRIE measures correction sensitivity.

User-supplied legacy documentation and a user-supplied legacy data-folder inventory demonstrated technical feasibility, long history, coverage of the frozen 19-instrument universe, and actual adjusted-history drift. They were reviewed for conceptual evidence only. No legacy code, data, configuration, environment, credential, scheduled task, or storage location may be copied, imported, executed, or used as an MRIE dependency.

## Decision

MRIE selects Yahoo data accessed through the unofficial `yfinance` client as its **provisional core end-of-day price and volume source** for the frozen 19-instrument universe, subject to this narrow risk exception.

The user explicitly accepts:

- unresolved licensing uncertainty for automated private retrieval, local raw retention, backups, and continued private research use;
- latest-revised historical adjusted data that lacks provider-supplied point-in-time vintages, correction timestamps, revision identifiers, and original received values; and
- the possibility that a future provider, terms change, or legal review may require access to stop or the source to be replaced.

This decision waives the applicable source-qualification gates in ADR 0007 only for provisional Yahoo/yfinance core EOD price, volume, distributions, and split inputs. It does not rewrite the accepted Phase 2 record or weaken any other MRIE boundary.

This governance decision is a record of the user's informed project-risk acceptance. It is not a legal opinion, a representation that Yahoo has granted the disputed rights, or a guarantee that the use is permitted.

## Required controls

Any later authorized implementation must satisfy all of the following:

1. Limit acquisition to the frozen 19-instrument core unless a later versioned decision changes the universe.
2. Independently implement the MRIE adapter inside the authorized project root. Do not reuse the other project's files or data.
3. Preserve each exact received payload or lossless source extract immutably inside MRIE before normalization; record retrieval time, request identity, provider/client version, content hash, run identifier, and adjustment settings.
4. Never silently overwrite an earlier MRIE snapshot. Overlap differences must create an appended revision record that preserves both received versions.
5. Request and store unadjusted OHLCV, adjusted values, dividends, and splits as distinguishable fields when the interface supplies them. Do not relabel adjusted OHLC as raw OHLC. Unavailable or ambiguous semantics must be `DATA_INSUFFICIENT`.
6. Label the initial historical backfill and analyses derived from it as `LATEST_REVISED_HISTORY`. Do not present the backfill as a true point-in-time historical reconstruction of what Yahoo showed on each past date.
7. Use conservative end-of-day availability rules until publication timing is verified. Same-session results must not assume data was final before the governed cutoff.
8. Keep price, relative strength, and volume evidence classified as `DEMAND_PROXY`; this source does not provide Observed Flow or identify institutional investor activity.
9. Before promoting historical conclusions, test whether observed revisions change sector rank ordering, leader entry or exit dates, transition classifications, threshold crossings, and reported returns. Report both the frequency and analytical effect of changes.
10. Preserve `mrie.contracts.v1`, `mrie.quality.v1`, lineage, isolation, no-look-ahead, security, and explainability requirements. This exception does not waive them.
11. Make the provider replaceable behind the source-neutral contract and stop automated access if the user withdraws this exception or a later authoritative restriction makes continued use unacceptable.

## Scope and non-authorization

This decision selects a provisional source and records accepted risks. It does **not** authorize:

- installing or locking `yfinance` or any other dependency;
- accessing Yahoo, making network or API requests, or downloading market data;
- copying or importing the user-supplied legacy dataset;
- creating raw, bronze, silver, gold, or warehouse market datasets;
- Migration 2, an adapter, credentials, accounts, trials, purchases, or subscriptions;
- Phase 3 or any Phase 3 checkpoint;
- breadth, ETF-flow, macro, feature, score, model, report, alert, dashboard, scheduling, brokerage, or trade-execution work.

Each implementation and access action remains separately approval-gated by `docs/CURRENT_PHASE.md`.

## Consequences

- The original Phase 2 source gates remain the preferred standard; ADR 0008 is a named-source exception, not a general precedent for weak licensing or revision evidence.
- Yahoo/yfinance can satisfy only the provisional core EOD input role. It does not satisfy the separate point-in-time breadth, Estimated Flow, Observed Flow, or institutional-flow requirements.
- The initial backfill can support revised-history analysis but cannot prove that each historical signal used only the values available on that historical day.
- MRIE-created snapshots make future MRIE runs reproducible from their retrieval dates forward, even though they cannot reconstruct provider vintages that were never received.
- EODHD and Massive / ETF Global replies may still be preserved and evaluated. A later source can supplement or replace the provisional source through another versioned decision.
- Phase 3 remains unauthorized until the user explicitly authorizes an exact checkpoint and any necessary dependency or access action.

## Supersession and relationship to accepted records

ADR 0008 does not alter the historical truth of ADR 0007 or the accepted Phase 2 manifests. It supersedes ADR 0007's disqualification rule only for the provisional Yahoo/yfinance core EOD role and only under the controls above. All other ADR 0007 gates and staged-source boundaries remain in force.
