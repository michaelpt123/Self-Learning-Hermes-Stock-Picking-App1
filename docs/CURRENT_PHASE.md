# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Current operational gate:** Checkpoint 1B complete and accepted; no implementation checkpoint is currently authorized
**Status date:** August 25, 2026

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

No implementation checkpoint is currently authorized. Checkpoints 1C and 1D are not authorized and must not begin without separate explicit user approval.

The following capabilities are not authorized: DuckDB database creation, migrations, schema creation, market-data acquisition, source selection, source adapters, APIs, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trade execution.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Advancing to another checkpoint requires explicit user authorization and an update to this file plus an append-only timeline entry.
