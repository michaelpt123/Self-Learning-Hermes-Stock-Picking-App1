# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Currently authorized checkpoint:** None
**Status date:** August 25, 2026
**Implementation status:** Checkpoints 1A, 1B, and 1C are complete and accepted; no implementation checkpoint is authorized

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

Checkpoint 1C — Warehouse Migration Foundation is complete and accepted at implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` following independent approval of the full tracked review bundle with SHA-256 `103BA5B4B2AEEEC61BA8B28A8E462C96D13F99052D600225310E2FA5BB83B75D`. The generated DuckDB remains ignored and untracked.

No implementation checkpoint is currently authorized. Checkpoint 1D is not authorized. The following capabilities remain unauthorized: clean-environment reproduction work, dependency changes, migration 2, market-data acquisition, vendor or source selection, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trade execution.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Advancing to another checkpoint requires explicit user authorization and an update to this file plus an append-only timeline entry.
