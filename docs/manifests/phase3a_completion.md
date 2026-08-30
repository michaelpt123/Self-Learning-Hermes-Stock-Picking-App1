# MRIE Checkpoint 3A Completion Candidate

**Checkpoint:** Phase 3, Checkpoint 3A — Approved-source Adapter Foundation
**Authorization date:** August 29, 2026
**Completion-candidate date:** August 29, 2026
**Correction-candidate date:** August 30, 2026
**Accepted starting point:** governance and authorization commit `63bb868`
**Corrective implementation:** `8246a5dadf3203cb641a3596b97ce6de003a8358`
**Status:** Corrected implementation complete; awaiting independent re-review and explicit user acceptance

## Authorized scope

Checkpoint 3A was limited to a Yahoo/yfinance source boundary that can be exercised entirely with synthetic fixtures, plus the specifically authorized dependency actions. It permitted a versioned field mapping, governed non-secret configuration, typed source contracts, bounded retry and pagination, safe request-identity handling, source-manifest construction, immutable project-local publication, synthetic failure-mode tests, the direct yfinance dependency and resolver-required transitives, exact lock regeneration, and installation into MRIE's dedicated virtual environment.

It did not authorize a Yahoo request, provider connection, market-data download, account, credential, initial backfill, acquired-data snapshot, import from another project, Migration 2, Checkpoint 3B, breadth, ETF flow, macro acquisition, feature calculation, rotation analysis, scoring, modeling, reports, alerts, dashboards, schedules, brokerage connectivity, or execution.

## Completion artifacts

- `config/sources/yfinance.v1.yaml` — machine-readable `mrie.yfinance.v1` provider-to-contract mapping;
- `docs/sources/YFINANCE_SOURCE_MAPPING_V1.md` — human-readable field semantics, revised-history rule, exclusions, and known limitations;
- `config/base.yaml` and `src/mrie/settings.py` — governed provider identity, allowlist, 9:00 p.m. New York candidate cutoff, request and response limits, retry policy, project-local raw path, `network_enabled: false`, and no credential name;
- `src/mrie/sources/` — typed request, page, record, manifest, mapping, retry, pagination, request-identity, adapter, and immutable-store boundaries;
- `src/mrie/paths.py` — create-once governed byte publication with no overwrite, descriptor-location validation, identity revalidation, typed close-failure handling, and linked-output rejection;
- `requirements.lock`, `pyproject.toml`, and `docs/manifests/phase3a_dependency_lock.md` — yfinance 1.7.0 and its exact hash-pinned dependency tree; and
- synthetic adapter, schema-drift, partial-response, redirect, size, date-window, retry, unauthorized, timeout, pagination, correction, immutable-write, collision, race, link, and secret-safety tests.

## Source and mapping decision

- Provider role: provisional core end-of-day price, volume, cash-distribution, and split source under ADR 0008.
- Client: `yfinance==1.7.0`.
- Mapping: `mrie.yfinance.v1` to `mrie.contracts.v1`.
- Request semantics: daily interval, `auto_adjust=False`, actions enabled, pre/post-market disabled, repair disabled, and missing rows retained.
- Initial history basis: `LATEST_REVISED_HISTORY`.
- Capital-gains values are preserved in the source-aligned representation but remain `DATA_INSUFFICIENT` for the accepted canonical v1 mapping.
- All price and volume evidence remains `DEMAND_PROXY`; this source does not establish breadth, Estimated Flow, Observed Flow, institutional flow, or literal dollar migration.

## Safety and failure behavior

- Runtime configuration makes live mode unrepresentable in Checkpoint 3A by fixing `network_enabled` to `false` and `credential_env_var` to null.
- The runtime source package does not import or invoke yfinance, requests, curl-cffi, urllib3, or websockets. Installed yfinance version verification uses unique project-local metadata through the governed safe-read boundary.
- Only injected `SYNTHETIC_TEST` clients can cross the adapter boundary; a live-mode client is rejected before its fetch method runs.
- Original and final request URLs must use HTTPS, approved Yahoo hosts, approved path prefixes, no user information, and no non-default port. Query and fragment content never enters a manifest.
- Responses must be complete JSON, within the configured byte limit, match the requested symbol and end-exclusive date range, and conform exactly to the versioned source-aligned schema.
- Retries are bounded to three attempts and apply only to throttling and timeout categories. Authentication failures are not retried. Pagination rejects cursor mismatch, repetition, partial pages, and configured-bound overruns.
- Immutable content uses SHA-256-generated paths only, never provider-controlled filenames. Existing different content, publication races, post-write mismatch, linked output paths, and out-of-root paths fail closed.
- A source manifest can be marked `COMPLETE` only with an explicit record count. Synthetic manifests are labeled `SYNTHETIC_ONLY` and are bound to the exact content hash.

## Dependency record

- Direct requirement: `yfinance>=1.7,<1.8`.
- Exact installed client: `yfinance==1.7.0`.
- Lockfile SHA-256: `3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2`.
- The accepted Phase 1 packages retained their exact versions; only yfinance and 16 resolver-required transitives were added.
- Exact hash installation, binary-wheel-only policy, isolated package resolution, no shared cache, and `pip check` all passed.

## Corrective review history

The initial final-review bundle was rejected for a governed safe-read ancestor-swap race, overly broad real-link test skips, and a descriptor-close exception leak. The corrective implementation also closed exact in-root namespace redirection, interrupted immutable-publication residue, source-result and manifest invariant gaps, URL canonicalization gaps, doctor import-path races, and security-scanner blind spots discovered during the correction audit. The complete corrective record is [`phase3a_review_corrections.md`](phase3a_review_corrections.md).

## Original candidate verification — historical

The August 29 completion candidate's recorded verification remains part of the historical evidence even though the candidate was later rejected:

- 214 tests collected: 209 passed and five skipped only for Windows privilege error 1314;
- statement coverage: 94.79%;
- branch coverage: 91.16%;
- doctor: 31 `PASS`, 1 `INFO`, 0 `FAIL`; and
- dependency, Ruff, formatting, strict-mypy, warehouse, security, and secret checks passed under the then-current implementation.

Those results did not cure the later independent-review findings and must not be read as approval.

## Correction candidate verification

The complete corrected project-local gate passed on August 30, 2026:

- 291 tests collected: 285 passed and six skipped only for Windows privilege error 1314;
- statement coverage: 94.46%;
- branch coverage: 90.16%;
- Ruff lint and formatting: passed;
- strict mypy across `src` and `tests`: passed;
- dependency integrity: passed;
- module and console commands: passed;
- DuckDB Migration 1 remained current and unchanged;
- doctor: 33 `PASS`, 1 `INFO`, 0 `FAIL` during the expected dirty correction worktree;
- security, tracked-history secret, Git topology, lock-hash, runtime-import, and warehouse checks: passed; and
- no Yahoo request, provider connection, market-data download, acquired-data file, Parquet file, credential, database migration, or external-project dependency was introduced.

## Exit assessment

Checkpoint 3A's corrected implementation exit is met as a candidate. The adapter is fully testable without network access, cannot accept a live client under the current configuration, cannot publish a partial response as complete, removes unsafe URL material from manifests, uses root-bound dependency metadata, and uses fail-closed project-local governed read and immutable-write boundaries.

## Acceptance boundary

This is a completion record, not an acceptance record. Checkpoint 3A remains unaccepted until it receives independent review and the user's explicit acceptance.

Accepting Checkpoint 3A does not authorize Checkpoint 3B. A Yahoo request, initial acquisition for the 19 ETFs, download, acquired-data snapshot, or any other live source action requires a separate explicit authorization that states the controlled Checkpoint 3B acquisition scope.
