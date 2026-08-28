# ADR 0005 — Source-Neutral Canonical Data Contracts and Quality Rules

**Status:** Proposed in the Checkpoint 2B completion candidate

**Date:** August 28, 2026

## Context

Checkpoint 2A established end-of-day analysis, future daily and weekly reporting requirements, the 19-instrument initial universe, a Demand Proxy-first sequence, later governed ETF-flow evidence, and the requirement that research suggestions remain explainable leads rather than trade instructions.

Checkpoint 2B must define data meaning and acceptance rules before MRIE evaluates or connects a provider. The accepted Migration 1 schema supplies generic lineage and point-in-time fields, but it deliberately does not define provider mappings, detailed market fields, calendar rules, correction behavior, snapshot manifests, or dedicated quality-manifest storage.

## Decision

### Versioned source-neutral registry

MRIE establishes `docs/contracts/v1` as the versioned Checkpoint 2B contract registry. The registry contains human-readable semantics plus machine-readable JSON Schema specifications. These artifacts are requirements only; they are not runtime validators and do not create Migration 2.

Every future dataset or research output identifies its contract and quality-rule versions. Provider mappings may map into canonical fields but cannot redefine their meaning.

### Common point-in-time envelope

Every future normalized observation preserves stable identities, unit and currency, event, availability, retrieval, effective, processing, revision or vintage, source manifest, transformation, run, quality, and immutable-partition lineage. Stored instants are UTC while exchange-local session date, timezone, and calendar remain explicit.

Decision eligibility is governed by availability time, instrument validity, exact revision eligibility, complete lineage, and quality state. Event time alone is never sufficient.

### Evidence class and analytical role

The permanent evidence categories remain `OBSERVED_FLOW`, `ESTIMATED_FLOW`, and `DEMAND_PROXY`. A separate `analytical_role` distinguishes measures from estimation inputs, adjustment inputs, reference context, and quality context.

This prevents an adjustment input such as a distribution, or an estimation input such as assets under management, from being presented as if it were independently a demand or flow measure. Direct creations, redemptions, subscriptions, and withdrawals use observed-flow fields only when directly reported. Price, relative strength, volume, breadth, macro, and cross-asset behavior remain Demand Proxies. ETF flow cannot be labeled institutional without direct investor-class evidence.

### Quality and correction model

Records receive `ACCEPT`, `ACCEPT_WITH_WARNING`, `QUARANTINE`, or `REJECT` dispositions. Dataset and output states are `PASS`, `WARN`, `DATA_INSUFFICIENT`, or `FAIL`. Missing required evidence produces abstention rather than zero, neutral, carry-forward, or silent deletion.

Raw bytes are immutable. Revisions and corrections append versions with their actual availability and lineage. Exact duplicates may be coalesced deterministically in the normalized layer; conflicting duplicates quarantine unless a versioned precedence rule resolves them. Snapshots and manifests publish atomically and are invalidated by missing files or hash mismatches.

### Physical implementation boundary

Migration 1 remains unchanged. Contract fields absent from the foundational warehouse are specification gaps for a future explicitly authorized migration and source-adapter design. Checkpoint 2B creates no database, data, Parquet partition, adapter, feature, score, or report.

## Consequences

- Provider evaluation can compare candidates against stable requirements instead of allowing a vendor schema to dictate MRIE semantics.
- Later ingestion can fail closed on timestamp, revision, lineage, adjustment, duplicate, and licensing defects.
- Demand Proxy research can proceed before direct flow exists without being mislabeled as capital or institutional flow.
- Point-in-time backtests can preserve the version actually available at each simulated decision.
- Future implementation must explicitly map the accepted contracts to physical storage and add a migration only under separate authorization.

## Alternatives rejected

- **Choose a provider first and adopt its schema:** rejected because it would make vendor fields and limitations govern MRIE's research meaning.
- **Treat all ETF market behavior as flow:** rejected because price, volume, and breadth are Demand Proxies, not direct dollar movement.
- **Use only the three evidence categories without analytical role:** rejected because adjustment and estimation inputs could be mistaken for reportable measures.
- **Overwrite corrected history:** rejected because it would destroy point-in-time reproducibility and create revision leakage.
- **Use latest available adjusted history in every backtest:** rejected because later corporate-action revisions could enter earlier simulated decisions.
- **Implement Migration 2 during Checkpoint 2B:** rejected as outside the authorized documentation-only scope.
