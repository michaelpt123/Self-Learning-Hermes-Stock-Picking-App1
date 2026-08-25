# MRIE Phase 1C Acceptance Record

**Acceptance date:** August 25, 2026
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`
**Canonical phase:** Phase 1 — Reproducible Engineering Foundation
**Accepted checkpoint:** Checkpoint 1C — Warehouse Migration Foundation
**Accepted implementation commit:** `bb0c150f002ddf84e1d2fc7d64465fb357d75d32`
**Approved review-bundle SHA-256:** `103BA5B4B2AEEEC61BA8B28A8E462C96D13F99052D600225310E2FA5BB83B75D`
**Migration 1 forward-SQL SHA-256:** `8A71AF074F3040E06EB35522BE392A2CB771DA5B0BA93C4561FF3C34C904945E`
**Dependency-lock SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`

## Acceptance decision

The user directed formal acceptance after an independent review approved Checkpoint 1C with zero blocking findings. The review independently reproduced the bundle, dependency-lock, and forward-SQL checksums and confirmed the migration catalog contains exactly migration 1, `foundational_point_in_time_schema`.

The independent reviewer reconstructed the project under Linux with the pinned dependencies. Of 153 tests, 133 passed, 10 skipped, and 10 failed solely because they require the permanent Windows root, Windows Git environment, or Windows drive/UNC semantics. The reviewer confirmed that none of those failures represented a logic defect. All five real symbolic-link tests skipped on the governed Windows machine for privilege error 1314 executed and passed on Linux.

The reviewer also independently verified:

- DuckDB external-access lockdown blocks external reads, external attachments, extension installation/loading, and Parquet export;
- external access cannot be re-enabled during the session;
- the session timezone is UTC;
- migration idempotency, rollback/reapply, failure atomicity, and checksum-drift rejection;
- hardlink, symbolic-link, and root-escape rejection;
- read-only status does not create a missing database;
- the schema's taxonomy, value-exclusivity, chronology, checksum, uniqueness, status-domain, and foreign-key constraints fire individually;
- the CLI and 32-check doctor remain within their documented surfaces and doctor remains read-only;
- no unauthorized source, network, scheduler, brokerage, Parquet-writing, analytical, modeling, dashboard, alert, or trading capability exists; and
- documentation, the append-only timeline, and the current gate are aligned with Checkpoint 1C scope.

## Non-blocking review notes

The reviewer reported five non-blocking observations:

1. A taxonomy test combines a category violation with a chronology violation and could be made more precise in a separately authorized test change.
2. Creation of a missing DuckDB file retains an inherent pre-open race because DuckDB exposes no handle-based or no-follow open; the implemented pre/post identity and catalog-path checks are the strongest available mitigation.
3. The direct `python-dotenv` import relies on the dependency being transitively declared by `pydantic-settings`, although the accepted lock pins it exactly. Changing that dependency contract is not authorized here.
4. A snapshot zip cannot attest Git commit identity, clean-worktree state, remote state, or timeline history by itself; a future review package could add a Git bundle or baseline-to-HEAD patch.
5. Text observations require a non-null unit, and JSON-shaped values are stored in `VARCHAR`; any future change requires a new migration and separate authorization.

These notes do not condition or reopen Checkpoint 1C acceptance. They are not implementation authorization. In particular, no runtime, test-precision, dependency, packaging, or migration-2 change is made by this acceptance record.

## Project-local verification supporting acceptance

At the accepted implementation commit:

- `scripts\check.ps1` passed;
- 148 tests passed;
- five real symbolic-link tests skipped only for Windows privilege error 1314;
- statement coverage was 94.53%;
- branch coverage was 91.39%;
- Ruff check and format verification passed;
- strict mypy passed;
- module and console CLI checks passed;
- warehouse migration status was current at version 1 of 1;
- doctor produced 32 checks with 31 `PASS`, 1 `INFO`, and 0 `FAIL`;
- `pyproject.toml` and `requirements.lock` remained unchanged;
- the generated DuckDB remained ignored and untracked;
- no WAL or columnar-data artifact existed; and
- the `main` worktree was clean with no Git remote.

## Operational gate after acceptance

Checkpoints 1A, 1B, and 1C are complete and accepted. No implementation checkpoint is currently authorized. Checkpoint 1D remains unauthorized and must not begin without separate explicit user approval.

Acceptance does not authorize clean-environment reproduction work, dependency changes, database migration 2, data acquisition, source or vendor selection, source adapters, external APIs, Parquet datasets, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, or trade execution.
