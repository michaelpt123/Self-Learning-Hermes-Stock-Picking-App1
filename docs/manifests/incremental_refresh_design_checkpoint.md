# MRIE Incremental Refresh Design Checkpoint Record

**Identity:** `IR-D1`
**Date:** September 6, 2026
**Status:** `DESIGN_COMPLETE / COMPLETION_CANDIDATE / NOT_ACCEPTED`
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline
**Live authority:** None

## Authorization interpretation

After Research Slice 1 was accepted and closed, the assistant recommended GPT-5.6 Sol with High effort for choosing and designing the next checkpoint. The user responded, “ok, let's do that.” This record construes that instruction narrowly as authority for project-local read-only orientation and documentation-only design of the next checkpoint.

It does not infer authority for offline code implementation, reading raw or private data, network access, a second vintage, incremental retrieval, Checkpoint 3C, Phase 6, or the parked storage track.

## Decision

The selected next direction is an incremental-refresh and revision-sensitivity path because it is the only route to measuring ADR 0008 control 9 against a second received vintage. Checkpoint 3C remains blocked on separately approved point-in-time breadth inputs. Storage-track re-entry remains parked until a second governed vintage is authorized.

The design is [`../INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md`](../INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md). It defines:

- full-overlap retrieval for the frozen 19 instruments under a later exact Tier 1 authorization;
- append-only raw and snapshot lineage;
- deterministic revision comparison identities;
- snapshot-scoped analysis with no “latest retrieved wins” merge;
- paired same-code/same-policy sensitivity analysis;
- explicit result states and an unchanged `INFERRED` claim ceiling; and
- separate `IR-I1`, `IR-R1`, and `IR-A1` gates.

## Completion state

The documentation-only design pass is complete. No independent review has occurred, and the user has not accepted the design completion candidate or authorized `IR-I1`.

No network/source request, raw/private data access, `M:` contact, code implementation, dependency change, host/security action, derived-data build, migration, later checkpoint, brokerage action, recommendation, order, or trade occurred.
