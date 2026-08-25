# MRIE Phase 1 Execution Plan

The canonical project phase remains **Phase 1 — Reproducible Engineering Foundation**. Phase 1 is divided internally into approval checkpoints so that architecture approval does not imply operational authorization.

Current operational authorization is defined in [`CURRENT_PHASE.md`](CURRENT_PHASE.md).

## Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton

**Status:** Complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

- Git repository;
- Python 3.12 `.venv`;
- `pyproject.toml`;
- exact dependency lock;
- minimal `mrie` package;
- first unit and CLI tests; and
- local quality-check scripts.

## Checkpoint 1B — Configuration, Containment, Logging, and Doctor

**Status:** Complete and accepted on August 25, 2026 at implementation commit `467bfe841ff67b7959ae60129134b17d08640144`.

- configuration;
- project-root discovery;
- path containment;
- symlink and junction escape prevention;
- structured logging; and
- `mrie doctor`.

## Checkpoint 1C — Warehouse Migration Foundation

- DuckDB migration system;
- foundational point-in-time schema;
- transaction handling; and
- migration and rollback tests.

## Checkpoint 1D — Reproduction and Phase Acceptance

- clean-environment reproduction;
- complete security and secret checks;
- consolidated Phase 1 verification;
- documentation; and
- Phase 1 acceptance decision.

## Current gate

**Checkpoints 1A and 1B are complete and accepted. No implementation checkpoint is currently active or authorized.** Checkpoints 1C and 1D must not begin without separate explicit user approval. In particular, acceptance of Checkpoint 1B does not authorize a DuckDB database, migrations, schemas, market data, source selection, adapters, APIs, features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trading functionality.
