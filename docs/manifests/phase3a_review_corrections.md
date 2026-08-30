# MRIE Checkpoint 3A Review Corrections

**Checkpoint:** Phase 3, Checkpoint 3A — Approved-source Adapter Foundation
**Initial completion candidate:** `3c1c37974d8c285ed158b724c4ea8d187ba9cf5e`
**Corrective implementation commit:** `8246a5dadf3203cb641a3596b97ce6de003a8358`
**Correction date:** August 30, 2026
**Status:** Historical first correction; independently rejected August 30, 2026

## Review disposition

The initial Checkpoint 3A final-review bundle was rejected. The blocking findings concerned the governed safe-read ancestor-swap boundary, overly broad symbolic-link test skips, and descriptor-close exception normalization. Corrective work remained within the already authorized Checkpoint 3A implementation and test scope.

This record does not accept Checkpoint 3A and does not authorize Checkpoint 3B, a Yahoo request, market-data acquisition, an initial backfill, or any later implementation.

## Corrected boundaries

- Governed reads retain the originally inspected identity, require the opened Windows handle to remain at the exact lexical governed path, reject in-root and out-of-root junction redirection before content is read, revalidate identity and content metadata through the read, and preserve typed close-failure behavior.
- Governed directory creation and immutable publication hold validated Windows directory-component handles against replacement, reject linked or relocated components, use exclusive create-new files with delete-on-close failure cleanup, surface unverifiable residue, and preserve generated lexical SHA-256 namespaces.
- Real-link tests skip only for the documented Windows privilege limitation, WinError 1314; every other creation failure is re-raised or fails the test.
- Adapter results are fully revalidated from the exact provider payload before manifest construction and again before publication. Duplicate JSON keys, nonstandard numbers, partial or paginated completion states, symbol/date/hash disagreement, and unsafe request identities fail closed.
- Yahoo chart request identities are bound to the exact decoded symbol path. Encoded separators, dot segments, backslashes, control characters, extra path segments, query material, fragments, user information, non-default ports, and unapproved hosts fail closed.
- Source manifests require complete unpaginated evidence, exact request/result agreement, record and coverage consistency, safe identities, and the version-locked mapping disposition.
- Installed yfinance metadata used by doctor and manifest construction is read through the governed boundary from the project-local virtual environment. Linked, hardlinked, missing, ambiguous, malformed, or incompatible metadata fails closed without exposing content.
- Doctor scans hold the inspected directory chain, reject nested virtual-environment reparses before consulting package metadata, and report unsafe project-local import paths as failures.
- The security verifier captures its MRIE and virtual-environment inventories from the same traversals that retain validated handles. Exact finders bind every approved MRIE and dependency module, package, namespace, and extension to its validated origin; Python sources bypass bytecode; unknown non-standard-library roots and absent submodules fail closed. This prevents inserted same-stem packages, inserted dependency modules, and metadata-discovered entry points from escaping the inspected inventory.
- Network-import scanning retains governed tracked-file reads, isolated Python startup, expanded static and dynamic import detection, and secret-safe diagnostics.

## Verification evidence

The complete project-local gate passed on August 30, 2026:

- 291 tests collected: 285 passed and six skipped only for WinError 1314;
- statement coverage: 94.46%;
- branch coverage: 90.16%;
- Ruff lint and formatting: passed;
- strict mypy across `src` and `tests`: passed;
- dependency integrity and `pip check`: passed;
- module and console command checks: passed;
- DuckDB Migration 1 remained current and unchanged;
- doctor: 33 `PASS`, 1 `INFO`, 0 `FAIL` in the expected dirty correction worktree;
- security, tracked-history secret, Git topology, dependency-lock, runtime-import, and warehouse checks: passed; and
- the dependency lock remained byte-unchanged at SHA-256 `3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2`.

No Yahoo request, provider connection, credential, market-data download, acquired-data snapshot, Parquet dataset, Migration 2, market feature, rotation calculation, score, model, report, dashboard, alert, schedule, brokerage connection, or trade capability was created.

## Later disposition

The first corrected candidate was independently rejected after review found remaining security-verifier inventory/import-isolation, source-boundary, immutable-publication, metadata/doctor, retry, schema, URL, and documentation defects. Its passing verification remains historical evidence only and is not approval evidence. The user authorized a second bounded correction; its implementation and evidence are recorded in [`phase3a_second_review_corrections.md`](phase3a_second_review_corrections.md).

Only fresh independent approval of the second corrected candidate followed by the user's explicit acceptance can close Checkpoint 3A. Checkpoint 3B and all live source activity remain separately authorization-gated.
