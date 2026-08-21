# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Currently authorized checkpoint:** Checkpoint 1B — Configuration, Containment, Logging, and Doctor
**Authorization date:** August 21, 2026

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Only Checkpoint 1B is currently authorized. Checkpoints 1C and 1D are not authorized.

The following capabilities are not authorized: DuckDB database creation, migrations, schema creation, market-data acquisition, source selection, source adapters, APIs, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trade execution.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Advancing to another checkpoint requires explicit user authorization and an update to this file plus an append-only timeline entry.
