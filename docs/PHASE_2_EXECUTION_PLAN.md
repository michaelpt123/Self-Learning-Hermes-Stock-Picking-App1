# MRIE Phase 2 Execution Plan

**Phase:** Phase 2 — Data Requirements and Source Evaluation
**Authorization date:** August 25, 2026
**Status:** Authorized; Checkpoints 2A, 2B, and 2C are accepted and the Checkpoint 2D completion candidate awaits explicit user acceptance
**Accepted starting point:** Phase 1 acceptance commit `e0347ba901d958e48b9c8533e9344f12e0367a69`

Phase 2 is documentation and decision work. It does not authorize purchasing or connecting a provider, downloading market data, adding a dependency, creating an adapter, creating a new database migration, producing market signals, or beginning Phase 3.

## Checkpoint 2A — End-of-Day Research Requirements and Evidence Contract

**Status:** Complete and accepted on August 28, 2026 at completion-candidate commit `dbd00a5d38b24bd0e598d151b9969565a8925be5`.

- freeze the end-of-day cadence decision;
- define the sector outflow, inflow, transition, and monitored-instrument outputs;
- distinguish Observed Flow, Estimated Flow, and Demand Proxy claims;
- define the initial ETF universe and the later individual-company candidate requirement;
- document the Form 4 and TradingView boundaries; and
- identify unresolved business decisions without selecting a provider.

**Exit:** Reviewed requirements baseline with every requested output mapped to an evidence class and roadmap phase.

## Checkpoint 2B — Canonical Data Contracts and Quality Rules

**Status:** Complete and accepted on August 28, 2026 at completion-candidate commit `6b4e6596af154c5453805e9b748c366d4c9589df`.

- define instrument, price, distribution, volume, breadth, asset/flow, macro, and cross-asset field contracts;
- define event, availability, retrieval, processing, revision, and vintage timestamps;
- define calendars, time zones, end-of-day cutoffs, adjustments, and distributions;
- define missing, duplicate, stale, conflicting, and corrected observation policies;
- define provenance, immutable snapshot, and quality-manifest schemas; and
- specify validation and point-in-time acceptance tests.

**Exit:** Versioned canonical contracts that are source-neutral and sufficient to evaluate providers.

## Checkpoint 2C — Source and Licensing Evaluation

**Status:** Complete and accepted on August 28, 2026 at completion-candidate commit `6f4d24efa073452b024574e6b6c6b9342d7a18af`.

- compare documented provider coverage, history, point-in-time quality, licensing, cost, and reproducibility;
- identify free, low-cost, and paid alternatives without creating an account or commitment;
- determine whether direct ETF flow or assets-under-management history is available on acceptable terms;
- identify data gaps that must remain `DATA_INSUFFICIENT` or use a separately labeled Demand Proxy; and
- document why TradingView is a human visual companion rather than an MRIE machine-data source under its current published terms.

Evaluation is read-only and documentation-only. No provider connection, credential, subscription, API call, download, or add-on is authorized.

**Exit:** Source evaluation matrix and a recommended source plan for user review.

## Checkpoint 2D — Consolidated Source Plan and Phase 3 Specification

**Status:** Documentation complete on August 28, 2026; awaiting explicit user acceptance and Phase 2 acceptance.

Checkpoint 2D remains documentation and decision-preparation work. The user expressly prohibited purchases, account creation, trials, source connections, credentials, API calls, add-ons, and data downloads without separate approval.

- select no source without explicit user agreement;
- freeze the approved initial source plan and licensing constraints;
- map each source field to the canonical contract and evidence taxonomy;
- define the smallest Phase 3 acquisition scope and acceptance tests;
- produce an independent-review bundle; and
- obtain explicit Phase 2 acceptance before requesting Phase 3 authorization.

**Exit:** Approved source plan and versioned data contracts. Phase 3 remains separately approval-gated.

## Phase 2 permanent boundaries

- End-of-day data is the initial cadence.
- Phase 2 does not acquire data or produce investment conclusions.
- Sector flow claims must name their evidence class and cannot imply that the same dollars moved between sectors without evidence.
- Individual-company ticker candidates are a desired later output governed by the Company Engine; they are not recommendations or current Phase 2 functionality.
- No TradingView credentials, exports, alerts, or webhooks become MRIE runtime inputs.
- No brokerage connection, order generation, or trade execution is permitted.
