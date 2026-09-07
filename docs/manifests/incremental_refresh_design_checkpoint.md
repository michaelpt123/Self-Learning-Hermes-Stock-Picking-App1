# MRIE Incremental Refresh Design Checkpoint Record

**Identity:** `IR-D1`
**Date:** September 6, 2026
**Status:** `COMPLETE / ACCEPTED / CLOSED`
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline
**Live authority:** None

## Authorization interpretation

After Research Slice 1 was accepted and closed, the assistant recommended GPT-5.6 Sol with High effort for choosing and designing the next checkpoint. The user responded, “ok, let's do that.” This record construes that instruction narrowly as authority for project-local read-only orientation and documentation-only design of the next checkpoint.

It does not infer authority for offline code implementation, reading raw or private data, network access, a second vintage, incremental retrieval, Checkpoint 3C, Phase 6, or the parked storage track.

## Decision

The selected next direction is an incremental-refresh and revision-sensitivity path because it is the only route to measuring ADR 0008 control 9 against a second received vintage. Checkpoint 3C remains blocked on separately approved point-in-time breadth inputs. Storage-track re-entry remains parked until a second governed vintage is authorized.

The design is [`../INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md`](../INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md), now version 1.4 after incorporating the user's September 6 numeric-materiality decision and correcting three independent reviews. It defines:

- full-overlap retrieval for the frozen 19 instruments under a later exact Tier 1 authorization;
- exactly 19 logical symbol requests, no more than three adapter attempts per symbol or 57 total, no more than 57 actual HTTP egresses, durable dual-ledger counting, authority consumption only at the actual-egress hook, and refusal of uncounted egress;
- append-only raw and snapshot lineage;
- deterministic revision comparison identities;
- snapshot-scoped analysis with no “latest retrieved wins” merge;
- paired same-code/same-policy sensitivity analysis;
- a mean absolute changed-record revision threshold strictly below 1%, with structural-output changes overriding that tolerance and every difference retained;
- explicit result states and an unchanged `INFERRED` claim ceiling; and
- separate `IR-I1`, `IR-R1`, and `IR-A1` gates.

## First independent review

Fresh review of exact v1.1 commit `efdcb60ab72d8f168ad2872159416bf8ba3768b6` returned `REJECT / TWO_P1 / TWO_P2 / ZERO_P3`. The frozen policy could not accept the later snapshot, new sessions were not isolated from revision sensitivity, omitted records required nonexistent later identities, and the all-excluded numeric denominator had no outcome. Exact findings and v1.2 corrections are in [`incremental_refresh_design_review_corrections.md`](incremental_refresh_design_review_corrections.md).

## Second independent review

Fresh review of exact v1.2 commit `d76fc6dc7e13a8895d7df99bafdec29b7b1d6610` returned `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`. Every earlier substantive finding was resolved, but “19 requests” remained ambiguous because the governed retry layer can make up to three transport attempts per symbol. Version 1.3 freezes the logical, per-symbol, total-transport, and lower-level-egress boundaries and requires durable pre-contact and actual-count evidence.

## Third independent review

Fresh review of exact v1.3 commit `18c8763e08b3687b809a1f7bf85238e74a4e8bfd` returned `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`. Every substantive comparison and publication boundary passed, but v1.3 consumed Tier 1 authority at the outer client invocation even though several local operations can still fail before the existing HTTP egress hook. Version 1.4 keeps the conservative outer attempt count while moving authority consumption and a separate durable reservation to the actual underlying HTTP call.

## Completion state

The documentation-only v1.4 correction was independently approved with no P1, P2, or P3 findings. The user's conditional continuation authority was satisfied. [`incremental_refresh_design_acceptance.md`](incremental_refresh_design_acceptance.md) records exact acceptance and activation of offline `IR-I1`.

Acceptance itself performed no network/source request, raw/private data access, `M:` contact, code implementation, dependency change, host/security action, derived-data build, migration, later checkpoint, brokerage action, recommendation, order, or trade. The activated `IR-I1` remains bounded by its acceptance record.
