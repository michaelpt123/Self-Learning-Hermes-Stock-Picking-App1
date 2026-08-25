# MRIE Phase 1D Verification Manifest

**Date:** August 25, 2026

**Checkpoint:** Phase 1 — Checkpoint 1D — Reproduction and Phase Acceptance

**Status:** Clean-environment reproduction verified; awaiting independent review and explicit Phase 1 acceptance

**Accepted starting point:** `7102d7ca422dd516e01f83029dba8d5e65afa22a`

**Reproduced implementation candidate:** `b88e21bab142f1483c02e5ba1c5b73255639cc14`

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

Pre-reproduction verification passed with 150 tests, five Windows privilege-only skips, 94.53% statement coverage, 91.39% branch coverage, Ruff, formatting, strict mypy, CLI, warehouse 1/1, doctor 31 `PASS`/1 `INFO`/0 `FAIL`, and a clear security/history scan.

## Clean-environment reproduction evidence

The implementation candidate was committed with a clean `main` worktree and reproduced through `scripts\reproduce_phase1.ps1`. The accepted predecessor environment was retained until the replacement passed the full gate, then removed. Post-reproduction verification established:

- the canonical `.venv` was newly bootstrapped with Python 3.12.10 from the exact accepted lock using isolated pip, the explicit official PyPI index, hash enforcement, binary wheels only, and no shared cache;
- the clean-environment full gate passed with 150 tests, five skips restricted to Windows privilege error 1314, 94.53% statement coverage, 91.39% branch coverage, Ruff, formatting, strict mypy, CLI, warehouse, doctor, and security checks;
- `pip check` reported no broken requirements, and the installed MRIE package version was `0.1.0a0`;
- the dependency-lock SHA-256 remained `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`;
- the post-reproduction security audit reported 68 tracked files and a clear full-history signature scan;
- doctor reported 31 `PASS`, 1 `INFO`, 0 `WARN`, and 0 `FAIL`;
- the project-local warehouse remained checksum-current at migration 1 of 1;
- `.venv.phase1d-previous` was absent after success; and
- no DuckDB WAL, Parquet, Arrow, Feather, package-cache, or other unauthorized project data artifact was present.

The final tracked-tree review archive is generated only after the evidence commit. Its commit identity, entry count, size, and SHA-256 belong in the external review handoff rather than self-referentially inside this archived manifest.

## Acceptance state

This manifest is an implementation and verification record, not a Phase 1 acceptance record. Phase 1 remains unaccepted until independent review and a separate explicit user acceptance decision. Phase 2 remains unauthorized.
