# MRIE Data Contract Registry

This directory contains source-neutral, versioned data-contract specifications created under Phase 2. A contract describes what MRIE may later accept and how it must be interpreted; it does not select a provider, connect a source, acquire data, create a database migration, or authorize implementation.

## Active contract version

- [`v1/CANONICAL_DATA_CONTRACTS.md`](v1/CANONICAL_DATA_CONTRACTS.md) — canonical instruments, observations, fields, time semantics, calendars, cutoffs, adjustments, and layer mapping;
- [`v1/DATA_QUALITY_RULES.md`](v1/DATA_QUALITY_RULES.md) — validation, missing-data, duplicate, stale, conflict, correction, quarantine, provenance, and acceptance rules; and
- [`v1/schemas`](v1/schemas) — machine-readable JSON Schema specifications for future validation implementations.

Version `v1` is the Checkpoint 2B completion candidate. It remains a specification until the checkpoint is explicitly accepted and later implementation work is separately authorized.

## Versioning policy

- Contract versions are immutable after acceptance. A material semantic change creates a new version directory.
- Corrections to an accepted version are documented through a successor version and migration plan; accepted history is not silently rewritten.
- A dataset, snapshot, feature, or report must identify the exact contract version it uses.
- Provider-specific mappings belong in later source-adapter specifications and must not redefine canonical meaning.
- A contract version never authorizes a source, license, expenditure, credential, download, migration, or runtime capability.
