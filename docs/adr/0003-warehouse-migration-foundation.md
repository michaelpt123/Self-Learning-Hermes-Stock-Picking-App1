# ADR 0003 — Warehouse Migration Foundation

**Status:** Implemented under Checkpoint 1C authorization; awaiting independent review and acceptance

**Date:** August 25, 2026

## Context

Architecture Blueprint v1.1 assigns MRIE a project-local DuckDB warehouse at `data\warehouse\mrie.duckdb`, versioned schema migrations, point-in-time lineage, and reproducible run metadata. Checkpoint 1C authorizes only that foundation. It does not authorize data acquisition, source selection, Parquet creation, analytical features, models, dashboards, or trading functionality.

The warehouse must preserve MRIE's hard project boundary, fail closed on inconsistent migration state, and keep Observed Flow, Estimated Flow, and Demand Proxy distinguishable. Schema changes must be atomic and reversible in tests.

## Decision

### Database boundary

- The only authorized database path is the configured and governed `data\warehouse\mrie.duckdb` beneath the permanent MRIE root.
- The generated database and any WAL are ignored and remain untracked. Source code and migration definitions—not a database binary—are the reproducible repository artifacts.
- DuckDB opens with external access, automatic extension installation, and automatic extension loading disabled. The session timezone is UTC.
- Before opening, MRIE rejects path escapes, missing ancestors, reparse ancestors, non-regular files, and hardlinked database files. It preserves ancestor and file identities across open, verifies DuckDB's reported database path, and revalidates identities before close.
- Doctor opens the warehouse read-only and never creates, migrates, repairs, attaches, or populates it.

### Migration catalog and transactions

- Governed migrations are immutable, ordered, contiguous Python definitions in `mrie.warehouse.MIGRATIONS`.
- Migration history is stored in `mrie_meta.schema_migrations` with version, unique name, SHA-256 of exact forward SQL, UTC application time, and execution duration.
- Recorded history must be a checksum-valid prefix of the governed catalog. Unknown, reordered, renamed, or edited applied migrations fail closed.
- Metadata bootstrap and every forward or reverse migration run in explicit transactions. Failed work is rolled back and normalized to the narrow MRIE warehouse exception hierarchy.
- The application exposes idempotent `mrie warehouse migrate` and read-only `mrie warehouse status [--json]`. Reverse migration remains an internal recovery and test API; no destructive rollback CLI is exposed.

### Foundational schema

Migration 1 is named `foundational_point_in_time_schema`.

`mrie_meta` contains only migration state. DuckDB 1.5 does not support foreign keys across schemas, so the mutually referential lineage and observation tables are colocated in `mrie_core` to retain enforced relationships:

- `run_manifests` binds code identity, configuration fingerprint, dependency-lock SHA-256, schema version, command identity, cutoff, lifecycle status, and validation summary.
- `source_manifests` binds source identity/version, retrieval and coverage times, content SHA-256, record count, schema version, licensing notes, and producing run.
- `instrument_versions` preserves canonical identifier history, validity, availability, revision, source manifest, and creating run.
- `observations` preserves instrument version, field, value and unit, event/availability/retrieval/effective/processing times, revision/vintage, source manifest, transformation version, run, quality flags, and optional immutable-partition lineage.

Foreign keys enforce run, source, instrument, and observation lineage. Checks enforce timestamp chronology, one-and-only-one numeric or text value, checksum shape, and the exact evidence categories `OBSERVED_FLOW`, `ESTIMATED_FLOW`, and `DEMAND_PROXY`.

No market observations, instruments, sources, or research runs are inserted during Checkpoint 1C.

## Consequences

- A fresh environment can create the same schema from versioned code without committing a mutable database binary.
- Applied migration SQL cannot be edited silently; a later schema change requires a new migration.
- Transaction and rollback behavior is directly testable with isolated temporary databases.
- Future immutable Parquet lineage has explicit nullable fields but no Parquet file or data layer is created before authorization.
- Backup, recovery, clean-environment reproduction, and Phase 1 acceptance remain Checkpoint 1D work and require separate authorization.

## Alternatives rejected

- **Commit the DuckDB binary:** rejected because it is mutable, environment-generated state and would not replace versioned migrations.
- **Read SQL migrations from external or ungoverned files at runtime:** rejected to avoid adding another mutable content-read boundary.
- **Place lineage tables in separate schemas without foreign keys:** rejected because preserving enforced provenance is more important than cosmetic schema separation under DuckDB's current cross-schema limitation.
- **Expose rollback as an operator CLI:** rejected because Checkpoint 1C needs tested reversibility, not an easy destructive production command.
- **Create Parquet datasets or ingestion tables:** rejected as outside the authorized checkpoint.
