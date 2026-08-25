# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Currently authorized checkpoint:** None
**Status date:** August 25, 2026
**Implementation status:** Checkpoints 1A, 1B, 1C, and 1D are complete and accepted; Phase 1 is complete, accepted, and closed

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

Checkpoint 1C — Warehouse Migration Foundation is complete and accepted at implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` following independent approval of the full tracked review bundle with SHA-256 `103BA5B4B2AEEEC61BA8B28A8E462C96D13F99052D600225310E2FA5BB83B75D`. The generated DuckDB remains ignored and untracked.

Checkpoint 1D — Reproduction and Phase Acceptance is complete and accepted. Implementation candidate `b88e21bab142f1483c02e5ba1c5b73255639cc14` passed clean canonical-environment reproduction, and final evidence commit `e2b98022d6a3d083846296266077d2834d59bb4a` was independently approved with zero blocking findings through the 68-file review bundle with SHA-256 `E94DBE0AE09D4B6F30E4622F72D0322FFE10E384FE941B0D07F18F8FEDE6E23E`.

The user explicitly accepted Phase 1 on August 25, 2026 after receiving the independent approval and acceptance recommendation. Phase 1 — Reproducible Engineering Foundation is complete, accepted, and closed. The acceptance evidence and non-blocking review notes are recorded in [`manifests/phase1_acceptance.md`](manifests/phase1_acceptance.md).

No implementation checkpoint is currently authorized. Phase 2 — Data Requirements and Source Evaluation remains unauthorized. Dependency-contract changes, migration 2, market-data acquisition, vendor or source selection, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, and trade execution remain unauthorized.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Beginning Phase 2 or any new implementation work requires separate explicit user authorization and an update to this file plus an append-only timeline entry.
