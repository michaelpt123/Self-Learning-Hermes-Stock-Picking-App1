# MRIE Checkpoint 2B Completion Candidate

**Checkpoint:** Phase 2, Checkpoint 2B — Canonical Data Contracts and Quality Rules
**Authorization date:** August 28, 2026
**Completion-candidate date:** August 28, 2026
**Accepted starting point:** Checkpoint 2A acceptance and Checkpoint 2B authorization commit `c242ef9e470b24aa26693244f46baf306949d3cd`
**Contract version:** `mrie.contracts.v1`
**Quality-rule version:** `mrie.quality.v1`
**Status:** Documentation complete; awaiting explicit user acceptance

## Authorized scope

Checkpoint 2B was limited to source-neutral instrument, price, distribution, volume, breadth, asset/flow, macro, and cross-asset field contracts; point-in-time timestamp semantics; calendars, time zones, cutoffs, adjustments, and distributions; missing, duplicate, stale, conflicting, and correction policies; provenance, immutable-snapshot, and quality-manifest specifications; and validation and acceptance-test definitions.

It did not authorize source or licensing evaluation, a provider, expenditure, account, trial, credential, connection, API call, download, dependency change, Migration 2, data acquisition, source adapter, Parquet creation, market feature, rotation calculation, score, model, dashboard, report generation, alert, scheduled task, brokerage connection, or trade execution.

## Completion artifacts

- [`../contracts/README.md`](../contracts/README.md) — contract registry and versioning policy;
- [`../contracts/v1/CANONICAL_DATA_CONTRACTS.md`](../contracts/v1/CANONICAL_DATA_CONTRACTS.md) — canonical fields, point-in-time envelope, instruments, calendars, adjustments, layer mapping, and output eligibility;
- [`../contracts/v1/DATA_QUALITY_RULES.md`](../contracts/v1/DATA_QUALITY_RULES.md) — validation, missing, duplicate, stale, conflict, correction, provenance, quality state, and acceptance-test rules;
- [`../contracts/v1/schemas/canonical_observation.schema.json`](../contracts/v1/schemas/canonical_observation.schema.json);
- [`../contracts/v1/schemas/instrument_version.schema.json`](../contracts/v1/schemas/instrument_version.schema.json);
- [`../contracts/v1/schemas/source_manifest.schema.json`](../contracts/v1/schemas/source_manifest.schema.json);
- [`../contracts/v1/schemas/run_manifest.schema.json`](../contracts/v1/schemas/run_manifest.schema.json);
- [`../contracts/v1/schemas/snapshot_manifest.schema.json`](../contracts/v1/schemas/snapshot_manifest.schema.json);
- [`../contracts/v1/schemas/quality_manifest.schema.json`](../contracts/v1/schemas/quality_manifest.schema.json);
- [`../contracts/v1/schemas/field_catalog.v1.json`](../contracts/v1/schemas/field_catalog.v1.json) — 29 unique canonical fields; and
- [`../adr/0005-phase2b-canonical-data-contracts.md`](../adr/0005-phase2b-canonical-data-contracts.md) — material design decision.

## Key safeguards

- Availability time, exact revision eligibility, and instrument validity govern as-of research.
- Price, relative strength, volume, breadth, macro, and cross-asset behavior remain Demand Proxies.
- Reported creations, redemptions, subscriptions, or withdrawals qualify as Observed Flow only when directly sourced.
- Assets, NAV, shares outstanding, and derived flow use Estimated Flow fields and explicit analytical roles.
- ETF flow is not called institutional flow without direct investor-class evidence.
- Missing required evidence causes `DATA_INSUFFICIENT`, not zero, neutral, carry-forward, or silent deletion.
- Raw records are immutable; corrections append versions with actual availability and lineage.
- Exact duplicates coalesce deterministically; conflicts quarantine unless a versioned rule resolves them.
- Complete snapshots require atomic manifest publication and matching hashes.

## Verification

- All seven JSON contract files parsed successfully.
- Six JSON Schema files identify Draft 2020-12 and reject unspecified top-level properties.
- The field catalog contains 29 unique fields spanning price, return, distribution, corporate action, volume, breadth, flow, flow input, and macro domains.
- Every catalog field uses exactly one governing evidence category from `OBSERVED_FLOW`, `ESTIMATED_FLOW`, or `DEMAND_PROXY`.
- `git diff --check` passed before the completion record.
- The full project suite passed 150 tests; five real symbolic-link tests skipped only for documented Windows privilege error 1314.

## Exit assessment

The completion candidate meets the Checkpoint 2B exit requirement: the canonical contracts are versioned, source-neutral, sufficient to evaluate providers, and paired with explicit quality and point-in-time acceptance rules. The accepted Migration 1 remains unchanged, and physical implementation gaps are identified for a later separately authorized migration and source-adapter design.

## Acceptance boundary

This document is a completion record, not an acceptance record. Checkpoint 2B remains unaccepted until the user explicitly accepts it. Checkpoint 2C remains deferred and unauthorized unless the user separately chooses to begin its read-only source and licensing evaluation. Phases 3–11 remain unauthorized.
