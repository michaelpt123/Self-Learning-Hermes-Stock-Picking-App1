# MRIE Checkpoint 3A Second Review Corrections

**Checkpoint:** Phase 3, Checkpoint 3A — Approved-source Adapter Foundation
**Rejected first corrective implementation:** `8246a5dadf3203cb641a3596b97ce6de003a8358`
**Rejected first-correction bundle commit:** `e128b115ecc59d20a1a73b877b3f3c3986a5cf34`
**Second-correction authorization:** `6ecf8fa39b28822aa4dd2393803c7b0c5f8a24c4`
**Second corrective implementation:** `b0a387e4d73de62280d21da4a9eb7fe4b359de87`
**Correction date:** August 30, 2026
**Status:** New completion candidate awaiting fresh independent review and explicit user acceptance

## Review disposition and scope

Independent review rejected the first corrected candidate for one P1, six P2 findings, and two P3 findings. The user then authorized a second pass limited to resolving every finding, adding adversarial regressions, updating completion evidence, and producing a new final-review bundle.

This pass did not authorize or perform Yahoo access, a Yahoo request, provider connection, credential use, market-data acquisition, an initial backfill, Checkpoint 3B, Migration 2, or later-phase work. It created no acquired dataset, feature, score, model, report, dashboard, alert, schedule, brokerage connection, or execution capability.

## Reported findings and corrections

### P1 — Security-verifier source inventory provenance

The MRIE runtime-source inventory is now produced by the same complete governed traversal whose handles remain retained. The verifier exactly reconciles that guarded inventory with Git's tracked runtime inventory before constructing the exact source finder. Missing, inserted, duplicate, case-ambiguous, malformed, or inventory-divergent entries fail closed. Adversarial tests cover insertion under a retained directory and guarded-versus-tracked disagreement.

### P2 — Synthetic-only, source, and mapping invariants

Settings, mapping, requests, provider pages, adapter results, and publication inputs are reconstructed through their exact validated schemas rather than trusted as pre-existing model instances. Synthetic mode is revalidated before each fetch; absent, hostile, or forged modes fail before client invocation. The mapping must contain the exact governed fields, versions, dispositions, and client identity. Forged out-of-universe requests, empty same-version mappings, model-copy bypasses, mutable result/page state, and incompatible content fail closed.

### P2 — Immutable-publication residue and races

Ownership is recorded immediately when the native Windows create handle is returned, before delete-on-close arming. Pre-arm, write, flush, validation, close, cancellation, and cleanup failures preserve a typed primary outcome while retaining cleanup evidence. Publication remains on one guarded native handle from exclusive create through write, flush, bound identity/size/location validation, delete-disposition clear, and close; the former raw-handle-to-CRT handoff is gone. Residue cleanup never unlinks by pathname: it reopens the exact residue without following reparses, validates volume/file identity, path, type, size/link state, arms deletion on that bound exclusive handle, and closes it. Replacement races therefore fail closed without deleting an attacker's replacement.

### P2 — Installed metadata and standalone-doctor provenance

Installed yfinance verification holds a complete project-local `site-packages` inventory through uniqueness, exact distribution identity, governed metadata reading, and exact builtin-string version validation. Only the unique `yfinance==1.7.0` identity is accepted. After initial executable and project-local import-path component inspection, standalone doctor retains one complete recursive `.venv` inventory across reparse assessment and installed-version metadata verification; exit-time mutation invalidates both related PASS results. Deterministic guard-lifetime and real junction block-or-detect regressions cover the corrected lifetime.

### P2 — Fixed-import standard-library escape

The isolated security finder no longer exempts every name listed by `sys.stdlib_module_names`. Only built-in, frozen, or actually resolvable modules found on trusted system search paths are exempt. An absent Windows standard-library name supplied from unapproved `site-packages` is rejected.

### P2 — Retry-After and typed retry boundaries

A provider `Retry-After` above the governed delay cap is rejected as a typed source failure before jitter or sleep instead of being silently clipped. Retry policy, attempt counts, pagination bounds, delay metadata, and jitter results require exact builtin numeric types; mutable or hostile exception metadata and subclasses are normalized without invoking attacker-controlled descriptors or leaking notes, causes, contexts, arguments, or sentinel text.

### P2 — Exact source-schema tokens

JSON numeric fields require numeric tokens rather than numeric strings; booleans require exact JSON booleans; dates require exact governed date strings; duplicate keys, nonstandard numbers, deep recursion, extreme exponents, malformed content, and missing required fields fail as secret-safe typed schema errors. `Capital Gains` remains required but explicitly nullable. Hostile `bytes` subclasses are rejected before any overridden decoder can run.

### P3 — Exact URL identity

Provider URLs reject leading, trailing, or interior whitespace; backslashes; raw or decoded Unicode category-`C` characters; encoded separators; dot segments; user information; non-default ports; and host/path/symbol disagreement. Every public helper argument must use its exact builtin type before any method or iterator can execute, preventing hostile string-subclass leakage.

### P3 — Doctor documentation count and dependency invariant

README now records the actual 34 doctor checks. Configuration, source mapping, source documentation, dependency manifests, installed metadata, and `pyproject.toml` now agree on the exact direct requirement `yfinance==1.7.0`; the hash-pinned lock itself remained byte-unchanged.

### Retained original P1/P2/P3 corrections

The earlier governed safe-read ancestor-swap, WinError-1314-only link-skip, and typed descriptor-close corrections remain covered. Additional adversarial tests preserve primary-versus-close-versus-cleanup exception priority, cancellation, directory and file identity retention, immutable replacement races, manifest/result invariants, URL safety, doctor behavior, and security-verifier import isolation.

## Verification evidence

The complete project-local gate passed on the clean second corrective implementation commit:

- 430 tests collected: 424 passed and six skipped only for Windows privilege error 1314;
- statement coverage: 94.72%;
- branch coverage: 90.62%;
- Ruff lint and formatting: passed;
- strict mypy across `src` and `tests`: passed;
- dependency integrity and `pip check`: passed;
- module and console command paths: passed;
- DuckDB Migration 1 remained checksum-valid, current, and unchanged;
- doctor: 33 `PASS`, 1 `INFO`, 0 `FAIL` with a clean implementation worktree;
- security, tracked-history secret, exact runtime-import inventory, Git topology, lock-hash, and warehouse checks: passed;
- dependency lock: 61 exact-pinned distributions, installed at matching versions, SHA-256 `3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2`; and
- no Yahoo request, provider connection, credential, market-data download, acquired-data snapshot, Parquet dataset, Migration 2, or later-phase capability was introduced.

Independent focused audits of the frozen implementation found no remaining P1, P2, or P3 in governed reads/publication, source/retry/schema/URL boundaries, standalone doctor, or security-verifier import isolation. Those implementation audits do not accept the checkpoint; the final evidence commit and archive still require independent bundle review.

## Review and acceptance boundary

This record documents a completion candidate, not acceptance. Checkpoint 3A remains unaccepted. The new final-review bundle must receive fresh independent review, and the user must then explicitly accept Checkpoint 3A before it closes.

Acceptance of Checkpoint 3A would not authorize Checkpoint 3B. Yahoo access, a Yahoo request, market-data acquisition, an initial backfill, and every later implementation checkpoint remain separately authorization-gated.
