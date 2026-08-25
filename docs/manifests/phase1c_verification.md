# MRIE Phase 1C Verification Manifest

**Date:** August 25, 2026

**Checkpoint:** Phase 1 — Checkpoint 1C — Warehouse Migration Foundation

**Status:** Implementation complete and locally verified; awaiting independent review and explicit acceptance

**Accepted starting point:** `6b9abc8e9b93344c33853a6cd9eb2e5f986c4e1e`

## Authorization and boundary

The user explicitly authorized Checkpoint 1C on August 25, 2026. Work remained limited to the project-local DuckDB warehouse, versioned migrations, foundational point-in-time schema, transaction handling, migration/rollback tests, read-only diagnostics, and the documentation required to make those changes reproducible and reviewable.

Checkpoint 1D remains unauthorized. No market-data acquisition, vendor or source selection, source adapter, external API, Parquet dataset, market feature, rotation calculation, score, model, dashboard, alert, scheduled task, brokerage connection, or trade-execution capability was created.

## Stable identities

- Intended database path: `data\warehouse\mrie.duckdb`
- Governed migration version: `1`
- Migration name: `foundational_point_in_time_schema`
- Forward-SQL SHA-256: `8A71AF074F3040E06EB35522BE392A2CB771DA5B0BA93C4561FF3C34C904945E`
- Accepted dependency-lock SHA-256: `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`
- Package version: `0.1.0a0`
- Python: `3.12.10`
- DuckDB: `1.5.5`

The DuckDB file is generated, ignored, and untracked. The versioned migration catalog and checksum are the reproducible schema identity; the mutable database binary is not a repository artifact and will not be placed in the review bundle.

## Implemented foundation

- `mrie.warehouse` provides path-governed DuckDB open, external-access lockdown, migration catalog validation, checksum-valid history, explicit transactions, idempotent forward migration, latest-version rollback for tests/recovery, and read-only status.
- Migration 1 creates `mrie_meta.schema_migrations` and the mutually linked `mrie_core` tables `run_manifests`, `source_manifests`, `instrument_versions`, and `observations`.
- Point-in-time fields include event, availability, retrieval, effective, processing, revision, vintage, validity, source, transformation, run, quality, and optional immutable-partition lineage.
- Foreign keys enforce lineage. Check constraints enforce chronology, checksum shape, value exclusivity, and the exact `OBSERVED_FLOW`, `ESTIMATED_FLOW`, and `DEMAND_PROXY` taxonomy.
- `mrie warehouse migrate` applies pending changes atomically and idempotently. `mrie warehouse status [--json]` is read-only. No rollback CLI is exposed.
- Doctor now performs 32 read-only checks and validates the exact database configuration, safe warehouse identity, current checksum-valid migration history, and absence of any unauthorized DuckDB, WAL, Parquet, Arrow, or Feather artifact.

## Containment and failure behavior

- Database resolution remains inside the permanent MRIE root and rejects parent traversal, UNC paths, reparse ancestors, non-regular entries, and hardlinks.
- Ancestor and file identities are preserved across open and revalidated before close. DuckDB's own catalog-reported path must equal the intended path.
- External DuckDB access and automatic extension installation/loading are disabled, and sessions use UTC.
- Migration metadata bootstrap and every forward or reverse migration are transactional.
- Failed migration work is rolled back without a migration-history row or partial schema object.
- Unknown catalog versions, reordered/renamed history, and checksum drift fail closed through the typed MRIE warehouse exception boundary.
- Read-only status does not create a missing database. Doctor does not create, migrate, repair, attach, or populate the warehouse.

## Verification

Final verification is recorded from `scripts\check.ps1`, which performs dependency integrity, the full pytest and coverage gates, Ruff check and format verification, strict mypy, module and console entry-point checks, warehouse status version checks, and human/JSON doctor checks.

- Pytest: 148 passed, five skipped only for Windows privilege error 1314
- Statement coverage: 94.53%; required minimum 90%
- Branch coverage: 91.39%; required minimum 90%
- Ruff: check and format verification passed for all 40 governed files
- Mypy strict mode: passed for `src` and `tests`
- Warehouse status: migration `1/1`, current, no pending migration
- Doctor: 31 `PASS`, 0 `WARN`, 0 `FAIL`, 1 `INFO`; overall `PASS`
- Dependency lock: unchanged from the accepted Phase 1A/1B contract
- Git remote: none
- Generated data scope: exactly the ignored governed DuckDB file; no WAL or columnar-data artifact

Focused tests cover successful migration, schema inventory, idempotency, rollback/reapply, failed-migration atomicity, transaction rollback/commit, checksum drift, invalid catalogs, lineage and taxonomy constraints, missing-database read-only behavior, root escape, hardlink and symlink rejection, ancestor-identity replacement, close-failure normalization, CLI behavior, doctor behavior, and repository scope.

Real symbolic-link tests skip only when Windows returns privilege error 1314. Any other creation failure is re-raised and fails the suite.

## Review and acceptance state

This manifest records implementation verification, not acceptance. The implementation commit cannot contain its own final hash; Git `HEAD` and the completion report are authoritative after commit. Checkpoint 1C remains the sole authorized checkpoint until the user explicitly accepts it or changes the gate. Beginning Checkpoint 1D requires separate explicit authorization.
