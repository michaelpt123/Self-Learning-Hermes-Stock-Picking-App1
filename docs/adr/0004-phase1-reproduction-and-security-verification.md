# ADR 0004 — Phase 1 Reproduction and Security Verification

**Status:** Implemented and clean-reproduction verified; awaiting independent review and explicit Phase 1 acceptance

**Date:** August 25, 2026

## Context

Phase 1 exit requires proof that the independent MRIE foundation can be recreated from MRIE-local files and approved package sources. Re-running tests in the existing `.venv` cannot establish that. Checkpoint 1D also requires complete security and secret checks plus a consolidated Phase 1 verification record, without changing the accepted dependency contract or beginning Phase 2.

The canonical doctor intentionally requires Python to execute from `C:\Projects\Market Rotation Intelligence Engine\.venv`. A second temporary environment cannot exercise that exact operational boundary, so reproduction must safely replace the canonical environment while retaining a recovery path until the rebuilt environment passes.

## Decision

### Clean canonical environment reproduction

- `scripts\reproduce_phase1.ps1` requires the exact MRIE root, `main`, a clean committed worktree, an existing real canonical `.venv`, no pre-existing reproduction backup, and explicit high-impact confirmation.
- The accepted `.venv` is renamed to the ignored direct child `.venv.phase1d-previous`; it is never copied outside MRIE or shared with another project.
- `scripts\bootstrap.ps1` creates a new canonical `.venv` with Python 3.12, verifies the accepted lock SHA-256 before installation, and installs with `--require-hashes`, binary wheels only, no cache, pip isolated mode, and the explicit official `https://pypi.org/simple` index.
- The MRIE package is installed editable from the local authorized root with dependency resolution and build isolation disabled.
- The rebuilt canonical environment must pass the full quality gate and the security audit. Only then is the prior environment deleted.
- On failure, the incomplete new environment is removed and the prior environment is restored. Every recursive deletion is limited to an exact validated direct-child directory with the expected name and rejects linked directory roots.

### Security and secret verification

`scripts\security_check.ps1` is read-only. It verifies:

- clean worktree when requested, `main`, no remote, no submodule, and exactly one worktree;
- absence of unexpected reproduction backup state;
- tracked-file inventory excludes local dotenv files, databases, WAL, columnar artifacts, private-key containers, and backups;
- `.env` and the DuckDB file are ignored;
- the dependency-lock SHA-256 matches the accepted contract;
- tracked files and the full Git patch history contain no recognized private-key, AWS, GitHub, provider-key, or Slack-token signature;
- runtime source declares no unauthorized external-network or brokerage import;
- the warehouse remains current at migration 1; and
- doctor reports zero failures.

The main `scripts\check.ps1` gate invokes this security audit after tests, coverage, Ruff, mypy, CLI, warehouse, and doctor verification.

### Acceptance boundary

Checkpoint 1D implementation and successful reproduction provide evidence for review. They do not themselves accept Phase 1. The user retains the Phase 1 acceptance decision, and Phase 2 requires separate explicit authorization even after Phase 1 acceptance.

## Consequences

- Reproduction tests the exact environment path and operational assumptions used in normal MRIE execution.
- Package bytes remain governed by the accepted lock hashes, while isolated pip mode, an explicit index, and no shared cache prevent host configuration or another project's cache from becoming inputs.
- The procedure deliberately performs a recoverable environment replacement and therefore requires a clean commit and explicit confirmation.
- Security scanning reports only the signature category and file identity, never matched content.
- The dependency lock, migration schema, database contents, and market-functionality boundary remain unchanged.

## Alternatives rejected

- **Test only the existing `.venv`:** does not prove clean reproduction.
- **Use a second environment outside MRIE:** violates the hard isolation boundary.
- **Use a nested alternate environment for the final gate:** cannot satisfy the doctor's exact canonical-environment check.
- **Use the host pip cache or configuration:** introduces ungoverned shared inputs.
- **Delete the accepted environment before a recovery path exists:** creates avoidable operational risk.
- **Treat successful reproduction as automatic Phase 1 acceptance:** violates the approval gate.
