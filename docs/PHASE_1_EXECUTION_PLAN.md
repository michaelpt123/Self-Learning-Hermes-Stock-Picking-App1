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

**Status:** Complete and accepted on August 25, 2026 at implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32`.

- DuckDB migration system;
- foundational point-in-time schema;
- transaction handling; and
- migration and rollback tests.

## Checkpoint 1D — Reproduction and Phase Acceptance

**Status:** Implementation and clean reproduction complete as of August 25, 2026; awaiting independent review and explicit Phase 1 acceptance.

- clean-environment reproduction;
- complete security and secret checks;
- consolidated Phase 1 verification;
- documentation; and
- Phase 1 acceptance decision.

## Current gate

**Checkpoints 1A, 1B, and 1C are complete and accepted, and only Checkpoint 1D is active and authorized. Checkpoint 1D implementation and clean reproduction are complete and awaiting independent review and explicit Phase 1 acceptance.** Checkpoint 1D permits only clean-environment reproduction, security and secret checks, consolidated Phase 1 verification, documentation, and preparation for a later Phase 1 acceptance decision. It does not itself accept Phase 1 or authorize dependency-contract changes, migration 2, Phase 2, market data, source selection, adapters, external APIs, Parquet datasets, features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trading functionality.
