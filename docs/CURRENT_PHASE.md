# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Currently authorized checkpoint:** Checkpoint 1D — Reproduction and Phase Acceptance
**Status date:** August 25, 2026
**Implementation status:** Checkpoints 1A, 1B, and 1C are complete and accepted; Checkpoint 1D implementation and clean reproduction are complete and awaiting independent review and explicit Phase 1 acceptance

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

Checkpoint 1C — Warehouse Migration Foundation is complete and accepted at implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` following independent approval of the full tracked review bundle with SHA-256 `103BA5B4B2AEEEC61BA8B28A8E462C96D13F99052D600225310E2FA5BB83B75D`. The generated DuckDB remains ignored and untracked.

The user explicitly authorized Checkpoint 1D on August 25, 2026. Checkpoint 1D authorizes only clean-environment reproduction, complete security and secret checks, consolidated Phase 1 verification, aligned documentation, and preparation of the evidence needed for a later Phase 1 acceptance decision.

Checkpoint 1D implementation candidate `b88e21bab142f1483c02e5ba1c5b73255639cc14` passed clean canonical-environment reproduction on August 25, 2026. The reproduced gate passed 150 tests with five Windows privilege-only skips, 94.53% statement coverage, 91.39% branch coverage, doctor 31 `PASS`/1 `INFO`/0 `FAIL`, warehouse migration 1 of 1 current, and a clear tracked-tree and full-history security scan. Checkpoint 1D now awaits independent review and a separate explicit Phase 1 acceptance decision.

Checkpoint 1D authorization is not Phase 1 acceptance and does not authorize Phase 2. Dependency-contract changes, migration 2, market-data acquisition, vendor or source selection, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, and trade execution remain unauthorized.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Advancing to another checkpoint requires explicit user authorization and an update to this file plus an append-only timeline entry.
