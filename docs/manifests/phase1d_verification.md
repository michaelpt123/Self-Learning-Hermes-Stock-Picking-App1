# MRIE Phase 1D Verification Manifest

**Date:** August 25, 2026

**Checkpoint:** Phase 1 — Checkpoint 1D — Reproduction and Phase Acceptance

**Status:** Implementation candidate; clean-environment reproduction pending from a clean committed tree

**Accepted starting point:** `7102d7ca422dd516e01f83029dba8d5e65afa22a`

## Authorization and boundary

The user explicitly authorized Checkpoint 1D on August 25, 2026 after Checkpoints 1A, 1B, and 1C were accepted. Work is limited to clean-environment reproduction, complete security and secret checks, consolidated Phase 1 verification, documentation, and preparation for a later Phase 1 acceptance decision.

This authorization is not Phase 1 acceptance and does not authorize dependency-contract changes, migration 2, Phase 2, market-data acquisition, vendor or source selection, adapters, external APIs, Parquet datasets, market features, rotation calculations, scores, models, dashboards, alerts, scheduling, brokerage connections, or trading.

## Governed reproduction contract

- Canonical environment: `.venv`
- Recoverable temporary predecessor: `.venv.phase1d-previous`
- Python: 3.12
- Dependency-lock SHA-256: `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`
- Package source: pip isolated mode with explicit `https://pypi.org/simple`
- Package integrity: `--require-hashes` and `--only-binary=:all:`
- Shared cache: disabled with `--no-cache-dir`
- Local package: editable from the authorized MRIE root with dependencies and build isolation disabled

The reproduction script requires a clean committed `main` worktree and explicit confirmation. It preserves the accepted environment until the replacement passes. Failure removes only the exact incomplete canonical directory and restores the predecessor; success removes only the exact predecessor after the new environment passes.

## Security and consolidated verification

The Checkpoint 1D candidate adds:

- full tracked-file and Git-history secret-signature scanning without printing matched content;
- forbidden tracked-artifact, ignore-policy, topology, lock-hash, runtime-import, warehouse, and doctor checks;
- direct DuckDB attacks covering external CSV reads, external database attachment, extension installation/loading, Parquet export, and runtime re-enablement of external access; and
- integration of security verification into `scripts\check.ps1`.

Pre-reproduction verification passed with 149 tests, five Windows privilege-only skips, 94.53% statement coverage, 91.39% branch coverage, Ruff, formatting, strict mypy, CLI, warehouse 1/1, doctor 31 `PASS`/1 `INFO`/0 `FAIL`, and a clear security/history scan.

## Pending evidence

The following will be recorded after the implementation candidate is committed and reproduced from a clean tree:

- candidate commit identity;
- clean bootstrap result;
- clean-environment full test and coverage result;
- post-reproduction security result;
- final Python and locked-package evidence;
- absence of a reproduction backup, cache, WAL, or unauthorized data artifact; and
- final review-bundle identity.

## Acceptance state

This manifest is an implementation and verification record, not a Phase 1 acceptance record. Phase 1 remains unaccepted until independent review and a separate explicit user acceptance decision. Phase 2 remains unauthorized.
