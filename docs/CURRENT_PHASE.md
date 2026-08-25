# MRIE Current Operational Authorization

**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Currently authorized checkpoint:** Checkpoint 1C — Warehouse Migration Foundation
**Status date:** August 25, 2026
**Implementation status:** Checkpoint 1C implemented and locally verified; awaiting independent review and explicit acceptance

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

The user explicitly authorized Checkpoint 1C on August 25, 2026. Checkpoint 1C authorizes only the project-local DuckDB warehouse at `data\warehouse\mrie.duckdb`, versioned database migrations, the foundational point-in-time schema, transaction handling, and migration and rollback tests.

Checkpoint 1C implementation is complete under that authorization. Completion does not constitute acceptance and does not advance the operational gate. The generated DuckDB file remains ignored and untracked; migration code, schema definitions, tests, ADR 0003, and the verification manifest are the reviewable artifacts.

Checkpoint 1D is not authorized. The following capabilities remain unauthorized: market-data acquisition, vendor or source selection, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trade execution.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Advancing to another checkpoint requires explicit user authorization and an update to this file plus an append-only timeline entry.
