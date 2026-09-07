# Changelog

All notable MRIE engineering-foundation changes are recorded here. Research results and generated outputs do not belong in this file.

## 0.1.0a0 — August 21, 2026

### Added

- Accepted and frozen the Phase 0 governance baseline.
- Initialized the independent MRIE Git repository on `main` without a remote.
- Added the Phase 1A Python 3.12 environment and exact hash-locked dependency workflow.
- Added the minimal typed `mrie` package, version CLI, focused tests, and local quality scripts.
- Added dynamic current-phase governance, the Phase 1 execution plan, and ADR 0001.
- Accepted and froze the Checkpoint 1A engineering baseline at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.
- Advanced operational authorization only to Checkpoint 1B.
- Added Pydantic-validated project-local configuration with explicit source precedence.
- Added fail-closed root discovery, path containment, and reparse-point protection.
- Added optional human console and rotating redacted JSONL logging.
- Added the 26-check read-only `mrie doctor` command in human and JSON modes.
- Added ADR 0002, focused containment/configuration/logging/doctor tests, and expanded local checks.

### Hardened

- Rejected a root `.env` before reading when it is a symlink, junction, reparse point, external resolution, or unverifiable entry.
- Required governed root markers to be real, regular, safely inspected in-root files.
- Replaced recursive artifact discovery with a fail-closed scanner that never descends into links, junctions, reparse entries, Git metadata, the virtual environment, or generated caches.
- Added `root.runtime_reparse` and `root.scan` doctor checks, increasing the current inventory from 26 to 28.
- Replaced configuration-path string-prefix matching with drive-aware, case-insensitive component containment.
- Disabled dotenv interpolation and rejected interpolation expressions, non-MRIE assignments, and unsupported MRIE assignments in the root `.env`.
- Centralized governed text and byte reads behind containment, component, reparse, unique-file, open-identity, and read-time mutation checks.
- Applied governed safe reads to settings, lock hashing, manifest parsing, example-secret scanning, configuration-path scanning, and current-phase parsing.
- Added the stable `files.governed_safe` doctor check, increasing the current inventory from 28 to 29.
- Bound governed reads to the pre-open inspection identity and the opened Windows handle's normalized final path, closing the ancestor-junction replacement race identified during final review.
- Normalized descriptor-close failures without masking an earlier governed-read failure.
- Restricted real symbolic-link test skips to Windows privilege error 1314; every other creation error now fails the test.

### Accepted — August 25, 2026

- Formally accepted Checkpoint 1B after independent approval of corrective implementation commit `467bfe841ff67b7959ae60129134b17d08640144`.
- Closed the Checkpoint 1B operational gate without authorizing Checkpoint 1C or 1D.

### Checkpoint 1C — August 25, 2026

- Advanced operational authorization only to Checkpoint 1C — Warehouse Migration Foundation.
- Added the ignored project-local DuckDB warehouse and checksum-governed, transactional migration catalog.
- Added migration 1 with run/source manifests, point-in-time instrument versions and observations, enforced provenance, timestamp chronology, and the Observed Flow/Estimated Flow/Demand Proxy taxonomy.
- Added idempotent warehouse migration and read-only status CLI commands.
- Extended doctor to 32 checks, including the exact configured database path, safe warehouse identity, migration checksum status, and absence of unauthorized data or WAL artifacts.
- Added migration, rollback, failure atomicity, checksum drift, lineage constraint, containment, ancestor-identity, and close-failure tests.
- Preserved the accepted dependency lock and all Checkpoint 1C scope exclusions; Checkpoint 1D remains unauthorized.

### Checkpoint 1C accepted — August 25, 2026

- Formally accepted Checkpoint 1C after independent approval of implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` with zero blocking findings.
- Preserved five review observations as non-blocking and unauthorized maintenance notes.
- Closed the Checkpoint 1C operational gate without authorizing Checkpoint 1D or any new implementation work.

### Checkpoint 1D authorization — August 25, 2026

- Advanced operational authorization only to Checkpoint 1D — Reproduction and Phase Acceptance.
- Limited Checkpoint 1D to clean-environment reproduction, security and secret checks, consolidated Phase 1 verification, and documentation for a later acceptance decision.
- Kept Phase 1 acceptance, Phase 2, dependency-contract changes, migration 2, and every market or trading capability unauthorized.

### Checkpoint 1D implementation verification — August 25, 2026

- Added fail-closed, recoverable canonical-environment reproduction with exact-root and clean-commit preconditions.
- Hardened locked bootstrap to use isolated pip, the explicit official PyPI index, hash verification, binary wheels only, and no shared cache.
- Added tracked-tree and full-history secret scanning, repository-topology and artifact controls, runtime-import checks, and adversarial DuckDB external-access tests.
- Cleanly reproduced the committed implementation candidate `b88e21bab142f1483c02e5ba1c5b73255639cc14` under Python 3.12.10.
- Passed 150 tests with five Windows privilege-only skips, 94.53% statement coverage, 91.39% branch coverage, doctor 31 `PASS`/1 `INFO`/0 `FAIL`, warehouse migration 1 of 1 current, and a clear security/history scan.
- Preserved the dependency lock, migration schema, warehouse contents, and Checkpoint 1D scope boundaries.
- Kept Phase 1 acceptance and Phase 2 authorization pending separate explicit decisions.

### Phase 1 accepted — August 25, 2026

- Independently approved Checkpoint 1D with zero blocking findings through the verified 68-file final-review bundle with SHA-256 `E94DBE0AE09D4B6F30E4622F72D0322FFE10E384FE941B0D07F18F8FEDE6E23E`.
- Recorded the user's explicit acceptance of Phase 1 — Reproducible Engineering Foundation, including Checkpoint 1D.
- Preserved four Checkpoint 1D review observations as non-blocking, unauthorized maintenance notes.
- Closed Phase 1 with Checkpoints 1A, 1B, 1C, and 1D complete and accepted.
- Left no implementation checkpoint active and kept Phase 2 and all new implementation work unauthorized.

### Phase 2 authorization and requirements baseline — August 25, 2026

- Recorded the user's explicit authorization to begin Phase 2 — Data Requirements and Source Evaluation.
- Selected end-of-day data as the initial cadence and captured the requested sector outflow, inflow, transition, and monitored-ticker outputs.
- Preserved the distinction between Observed Flow, Estimated Flow, and Demand Proxy in all future movement claims.
- Recorded individual-company candidates as a desired later Company Engine output and confirmed that Form 4 analysis is not implemented in MRIE.
- Deferred every provider purchase, selection, connection, credential, add-on, download, adapter, and dataset.
- Added the Phase 2 checkpoint plan, initial requirements baseline, and estimated project completion plan.
- Kept Phases 3–11 and every market-data, analytical, modeling, operational, brokerage, and trading capability unauthorized.

### Form 4 conceptual reference import — August 25, 2026

- Retrieved the exact user-supplied public Form 4 Conviction Watch shared chat and preserved a project-local normalized user/assistant transcript with provenance.
- Classified every historical ticker claim, ranking, score, target, stop, and price reaction in the chat as `NOT_VERIFIED` rather than MRIE evidence.
- Preserved the objective insider-transaction variables, exclusions, repeat-purchase, cluster-buying, purchase-after-appreciation, and incremental-value hypotheses as a deferred Phase 9 experiment specification.
- Replaced improvised conviction-score weights with a requirement for raw-variable testing, authoritative SEC semantics, and point-in-time walk-forward evaluation.
- Confirmed that the chat's claimed daily watch is not an MRIE task and created no Form 4 ingestion, adapter, dataset, score, alert, report, recommendation, or automation.

## Phase 0 — August 20, 2026

### Added

- Established the independent MRIE governance foundation and Architecture Blueprint v1.1.

## August 29, 2026 — Checkpoint 3A completion candidate

- Added the versioned `mrie.yfinance.v1` source mapping and documented `LATEST_REVISED_HISTORY` semantics, preserved raw/adjusted distinctions, distributions, splits, and the unresolved capital-gains mapping.
- Added governed source identity, host/path allowlists, candidate cutoff, request/response bounds, retry policy, project-local raw path, and configuration-enforced network disablement with no credential.
- Added typed synthetic-only request, client, provider-page, parser, retry, pagination, source-manifest, request-identity, and immutable-publication boundaries.
- Added create-once governed writes with descriptor-location validation, no overwrite, close-failure normalization, link/junction rejection, post-write identity verification, and content-addressed SHA-256 paths.
- Added `yfinance==1.7.0` and only its resolver-required transitive dependencies under an exact hash-pinned lock while retaining prior accepted package versions.
- Passed 209 tests with five WinError-1314-only skips, 94.79% statement coverage, 91.16% branch coverage, Ruff, formatting, strict mypy, doctor, warehouse, dependency, security, and secret checks.
- Made no Yahoo request, downloaded no market data, created no acquired-data snapshot, changed no migration, and introduced no feature, score, model, report, dashboard, schedule, brokerage, or execution capability.
- Left Checkpoint 3A awaiting independent review and explicit acceptance; Checkpoints 3B–3D remain unauthorized.

## August 30, 2026 — Checkpoint 3A review rejection and correction candidate

- Recorded the independent rejection of initial candidate `3c1c37974d8c285ed158b724c4ea8d187ba9cf5e` for the governed safe-read ancestor-swap race, overly broad link-test skips, and descriptor-close exception leakage.
- Added corrective implementation `8246a5dadf3203cb641a3596b97ce6de003a8358`, retaining the original scope while hardening governed read identities, directory-chain binding, immutable publication cleanup and races, source and manifest invariants, exact Yahoo URL identities, doctor metadata reads, and security scanning.
- Bound isolated security execution to retained, validated MRIE and virtual-environment inventories; exact source, package, namespace, and extension origins are enforced, bytecode is bypassed for Python sources, and inserted or metadata-discovered unapproved modules fail closed.
- Passed the corrected full gate with 291 tests collected, 285 passed, six WinError-1314-only skips, 94.46% statement coverage, 90.16% branch coverage, doctor 33 `PASS`/1 `INFO`/0 `FAIL`, and passing dependency, formatting, lint, strict-mypy, warehouse, security, and secret checks.
- Preserved the dependency lock unchanged and introduced no Yahoo request, market-data download, acquired dataset, Migration 2, market feature, report, schedule, brokerage connection, or trading capability.
- Left the corrected candidate awaiting fresh independent review and explicit user acceptance; Checkpoints 3B–3D remain unauthorized.

## August 30, 2026 — Checkpoint 3A second correction candidate

- Recorded the independent rejection of the first corrective bundle for its remaining security-inventory/import-isolation, immutable-publication, metadata/doctor, typed source-boundary, retry, strict-schema, URL, and documentation findings.
- Completed second corrective implementation `b0a387e4d73de62280d21da4a9eb7fe4b359de87`, binding the security verifier to its retained source inventory, enforcing exact builtin and model reconstruction boundaries, preserving create-once publication ownership and identity-bound cleanup, and retaining standalone-doctor `.venv` provenance through metadata verification.
- Made configuration, mapping, installed metadata, and documentation agree on exact `yfinance==1.7.0` while preserving the 61-distribution lock byte-for-byte at SHA-256 `3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2`.
- Added adversarial regressions for insertion and replacement races, delete-on-close arming and cleanup, native-handle close/cancellation priority, forged models and mappings, hostile type subclasses and retry metadata, strict JSON tokens, Unicode URL controls, unavailable-standard-library import names, metadata provenance, and doctor inventory lifetime.
- Passed the final implementation gate with 430 tests collected, 424 passed, six WinError-1314-only skips, 94.72% statement coverage, 90.62% branch coverage, doctor 33 `PASS`/1 `INFO`/0 `FAIL`, and passing dependency, formatting, lint, strict-mypy, command, warehouse, security, and secret checks.
- Performed no Yahoo request or market-data acquisition and introduced no Checkpoint 3B or later-phase capability. The new candidate remains unaccepted pending fresh independent bundle review and explicit user acceptance; no implementation checkpoint is active.

## August 30, 2026 — Checkpoint 3A accepted

- Recorded fresh independent approval of second corrective implementation `b0a387e4d73de62280d21da4a9eb7fe4b359de87`, supported by final-evidence commit `64cb63b97ab66b082fae749dae3e8c3238ca75d2`, with no remaining P1, P2, or P3 findings.
- Recorded the approved 153-entry, 439,618-byte final-review bundle at SHA-256 `A4803A011FC736782B974392FF37686138F2C05F54B1AF6E1FFE21C98A75736E` and the user's explicit acceptance on August 30, 2026.
- Marked Checkpoint 3A complete, accepted, and closed. No implementation checkpoint is active; Yahoo access, market-data acquisition, an initial backfill, Migration 2, and Checkpoints 3B–3D remain unauthorized.

## August 30, 2026 — Checkpoint 3B authorization and offline hardening

- Recorded the user's later authorization of Checkpoint 3B for the minimum live boundary and one governed initial Yahoo/yfinance backfill only; the historical Checkpoint 3A acceptance boundary remains unchanged.
- Added the in-progress ordered universe `mrie.core19.v1`, exact XNYS calendar identity, strict raw chart-v8 cross-check, one-shot attempt marker, and acquisition-level request, source, run, quality, and raw snapshot evidence boundaries.
- Fixed the prospective run at exactly 400 XNYS sessions from `2025-01-27` through cutoff `2026-08-28`, with the exact ordered-universe SHA-256 and a documented but currently unavailable risk-confirmed command.
- Added exact `exchange-calendars==4.13.2` and its three new resolver-required transitives, producing the 65-distribution implementation lock at SHA-256 `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E` while retaining all previously accepted versions.
- Reconciled current README, phase, roadmap, charter, source-mapping, completion-plan, memory, dependency, and timeline documentation: Checkpoint 3B is active but offline preflight is incomplete; incremental retrieval is unauthorized; acquisition-level raw evidence remains distinct from Checkpoint 3D canonical normalization; and ADR 0008 records unresolved rights rather than verified legal permission.
- Clarified that price, adjusted price, volume, distributions, and splits remain `DEMAND_PROXY`, `LATEST_REVISED_HISTORY` is a history-basis label, source licensing is `UNKNOWN`, and only the unsupported downstream capital-gains claim is `DATA_INSUFFICIENT`.
- Recorded no final Checkpoint 3B counts or commit identity because the complete implementation gate has not yet passed. No Yahoo request or market-data backfill occurred.

## August 30, 2026 — Checkpoint 3B completion candidate

- Completed and committed the governed Checkpoint 3B implementation at `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, including the exact core-19/XNYS identities, query2-only live boundary, strict raw chart-v8 validation, one-shot marker, and acquisition-level request, source, run, quality, and snapshot evidence.
- Closed final audited Git-preflight, endpoint-identity, governed-read, immutable-publication, typed-close, rollback, duplicate-snapshot, source-contract, doctor, and security-import-isolation findings with adversarial regressions and no remaining P1, P2, or P3 in the audited slices.
- Passed the clean implementation gate with 681 tests collected, 674 passed, seven documented skips, 94.68% statement coverage, 90.14% branch coverage, 93.60% combined coverage, Ruff, formatting, strict mypy, dependency, command, Migration 1, doctor, security, and secret checks.
- Invoked the authorized command exactly once. Run `c3b-20260828-20260831t023624z-8bcd4e003943` published complete snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` for all 19 instruments and exactly 400 sessions each, totaling 7,600 records with quality state `WARN` and snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`.
- Reconciled 62 unique regular project-local acquisition artifacts totaling 918,622 bytes to aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`; the licensing-unknown raw responses and manifests remain private, ignored, and outside the tracked review archive.
- Preserved `LATEST_REVISED_HISTORY`, `DEMAND_PROXY`, inferred-availability, unknown-revision, unknown-licensing, and unmapped-capital-gains limitations without creating silver/Parquet data, Migration 2, a feature, score, model, report, scheduler, breadth input, or later-phase capability.
- Marked the one authorized operator attempt consumed and Checkpoint 3B an unaccepted completion candidate awaiting independent review and explicit user acceptance. No rerun, incremental retrieval, additional Yahoo access, Checkpoint 3C or 3D, or later-phase work is authorized.

## August 31, 2026 — Checkpoint 3B P1 corrected completion candidate

- Preserved the independent rejection of implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` and evidence commit `5f5d60c679547fb1f6b4874344ff25caaac5210d` for one P1 COMPLETE-snapshot publication race, with no reported P2 or P3 findings.
- Completed corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`, retaining exact raw-payload and prerequisite-manifest identities through native COMPLETE commit, reconciling outer and inner inventories, and preserving close-failure, rollback, retry, and duplicate-publication behavior.
- Added deterministic regressions for raw and manifest mutation, same-content replacement, insertion, missing-then-restored evidence, inner-validation ordering, native-close state acknowledgement, typed release reports, unexpected post-commit failures, rollback, retry, and duplicate COMPLETE rejection.
- Passed the clean offline gate with 700 tests collected, 693 passed, seven documented skips, 94.64% statement coverage, 90.03% branch coverage, 93.54% combined coverage, Ruff, formatting, strict mypy, dependency, command, Migration 1, doctor, security, and secret checks.
- Reconciled the ignored acquisition evidence read-only after correction: the same 62 files, 918,622 bytes, aggregate SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`, and 319-byte one-shot marker SHA-256 `A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5`.
- Performed no network access or acquisition rerun. The historical run and snapshot remain bound to implementation `8bcd4e`; the corrected candidate awaits fresh independent review and explicit user acceptance, with no implementation checkpoint active and no Checkpoint 3C/3D or later work authorized.

## August 31, 2026 — Checkpoint 3B fresh-review rejection and bounded follow-up

- Preserved the fresh independent rejection of corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` and evidence commit `e43167770224b08466c8d32fe522bb4bd4be071e` for two P1 and three P3 findings.
- Recorded the exact reviewed replacement bundle at SHA-256 `4C3105C560D308A03CE4E09D48709F9854011787F2A70A6B993A3E568DAD4939`, 563,578 bytes, and 171 entries; the old ZIP was not used.
- Added the bounded input-freezing repair so caller-owned request, source, received-payload, and selected-partition sequences are materialized once and only immutable value copies are used across publication. Added typed structural validation before any path hashing.
- Repaired the created-handle close mock to accept and forward `closed_callback`, and added deterministic one-pass collection, malformed-path, and manifest/raw outer-versus-inner path-map and filesystem-identity regressions.
- Focused network-free verification passed: 172 tests passed with one documented Windows symbolic-link privilege skip; Ruff lint, Ruff format, and strict mypy for the changed source passed.
- Preserved the remaining hard-link P1 as unresolved. Disposable Windows probes showed that normal new-destination hard links bypass the tested share modes and Read-Handle/Filter oplocks, so the unique-link-through-commit invariant needs a separate filesystem/governance decision. No replacement candidate or review bundle was produced.
- Performed no network access, acquisition rerun, marker removal, ignored raw write, raw-metadata change, Checkpoint 3C/3D work, or later-phase work. Checkpoint 3B remains rejected and unaccepted.

## August 31, 2026 — Immutable-evidence design feasibility

- Recorded the user's design-only authorization and a `CONDITIONALLY_FEASIBLE_PENDING_HOST_PROOF` result for a project-local filesystem-enforced evidence layer.
- Compared same-volume controls, fixed VHDX/NTFS, ISO/UDF, WIM, archives, VSS, minifilters, and WORM storage against the remaining hard-link invariant.
- Identified a generation-scoped fixed VHDX as the preferred candidate, with read-only Windows block-layer attachment, content-addressed host custody, separated sealing/custody-publication/read-only-reader authority, protected atomic activation, exact storage-chain and volume binding, and a narrowly scoped mount-point resolver.
- Defined the required inner-file invariants, threat model, lifecycle, crash recovery, historical `SEALED_REPLICA` semantics, host prerequisites, synthetic-only prototype tests, no-go criteria, and six separate approval gates.
- Created no image, mount, ACL, account, service, dependency, code, schema, prototype, raw copy, network access, acquisition rerun, or acceptance candidate. The remaining P1 and Checkpoint 3B rejection are unchanged.

## August 31, 2026 — Synthetic VHDX host-prototype authorization

- Recorded the user's authorization for one disposable, project-local, synthetic-only fixed-VHDX/NTFS host feasibility run with no historical raw access.
- Added ADR 0009 with provisional prototype-only assumptions for inner-file authority, outer-container digest identity, the ordinary-unprivileged threat model, and one exact mounted-folder exception.
- Limited host mutations to the exact disposable subtree, existing identities and tokens, built-in Windows facilities, transient attach/mount/ACL probes, child-process tests, and verified cleanup.
- Kept network and Yahoo/yfinance access, rerun, accounts, services, tasks, drivers, Windows features, dependencies, reboot, production implementation, historical replica, migration, and replacement Checkpoint 3B candidate unauthorized.

## September 1, 2026 — VHDX prototype outcome and offline reliability authorization

- Recorded final synthetic VHDX run `vhdx-synthetic-20260901t145747z-c544137c` at harness commit `2365eda2528b53655a7151d6c5bd1aa51545c6cb`, result SHA-256 `566F5CCD05CD04337EAE116DED2BA5664A4322EE40D09866385A08FB1634D5E6`, and disposition `PARTIAL / HOST_PROOF_INCOMPLETE`.
- Closed ADR 0009's one-run authorization as consumed, with 31 `PASS`, zero `FAIL`, nine `BLOCKED`, ten `NOT_EXECUTED`, three `INFO`, and verified absence of live runtime residue.
- Reconciled the later external review against the canonical `e431677` rejection, confirmed the retry/failure-evidence P2, and rebutted the non-reproducible Ruff count allegation with exact locked-tool results.
- Recorded the user's authorization for a bounded offline reliability and governance pass covering stable retry evidence, independent FAILED-run publication, inherited WebSocket and crumb egress closure, critical governed-read retention, recovery-state definitions, and production immutable-evidence architecture selection.
- Preserved the hard-link P1, Checkpoint 3B rejection, historical raw/marker no-access boundary, consumed source attempt, and exclusions on network use, storage implementation, historical copying, migration, later checkpoints, and a replacement candidate.

## September 1, 2026 — Sealed-evidence production architecture selected

- Added ADR 0010 selecting the generation-scoped fixed-VHDX/inner-NTFS production model, uniquely linked authoritative inner evidence, content-addressed outer-container custody, read-only/no-drive-letter verification, separated authority, and protected activation event `L`.
- Added independent lifecycle, crash, runtime-residue, artifact-retention, and eligibility state axes plus fail-closed, non-mutating recovery rules.
- Added a tracked synthetic prototype outcome manifest with exact result identity, 31 `PASS`, zero `FAIL`, nine `BLOCKED`, ten `NOT_EXECUTED`, three `INFO`, successful cleanup, and no live residue.
- Amended the governing Blueprint's raw layer, atomic provenance, and operational reliability sections; recorded ADR 0009 as consumed; and preserved the original rejection as non-superseded.
- Authorized no production storage code, image, mount, identity, service, task, activation, historical raw or marker access, sealed replica, migration, source request, later checkpoint, replacement candidate, or acceptance claim. The hard-link P1 remains open.

## September 1, 2026 — Bounded offline reliability pass completed

- Corrected stable per-attempt retry evidence and independent terminal source/run failure publication while preserving the original failure as causal evidence.
- Blocked inherited WebSocket egress, rejected every non-`None` crumb, retained a Windows write/delete-denying guard for complete governed reads, and retained the full `.git` inventory across runtime preflight.
- Added synthetic identity, close-precedence, parameter-shape, and retry-integrity regressions; final tested identity is `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`.
- Passed the boundary-safe clean gate with 710 tests, seven documented skips, nine deliberate live-root no-raw deselections, and statement/branch/combined coverage of 94.47%/90.04%/93.42%; dependency, Ruff, strict-mypy, Migration 1, Git/lock, secret, and runtime-import checks passed.
- Added `docs/manifests/phase3b_offline_reliability_corrections.md` with the exact commit chain, gate evidence, deselection rationale, and scope attestation.
- Accessed no historical raw evidence or marker, made no network request or acquisition, and created no production sealed storage or historical replica. The hard-link P1 and host-proof gaps remain open; Checkpoint 3B remains rejected and unaccepted; no replacement candidate exists.

## September 1, 2026 — Synthetic ADR 0010 implementation authorized

- Recorded the user's explicit authorization for project-local production-shaped sealed-generation contracts and code plus bounded disposable synthetic fixed-VHDX/NTFS, activation, ACL, mount, crash, recovery, quarantine, and cleanup tests without reboot.
- Limited all generated host artifacts to exact run-ID subtrees beneath `data/quarantine/sealed-storage-synthetic/` or `reports/prototypes/phase3b-sealed-storage/`.
- Required exact five-axis operator state, create-once synthetic activation event `L`, append-only lineage, non-mutating startup, idempotent recovery, and identity-bound fail-closed cleanup.
- Preserved prohibitions on historical raw or marker access, network use, acquisition, historical or real activation, historical replication, migration, new accounts/services/tasks/drivers/features/dependencies, reboot, later checkpoints, replacement-candidate work, and acceptance claims.
- Checkpoint 3B remains rejected and unaccepted; the hard-link P1 and incomplete host proof remain open; no implementation checkpoint is active.

## September 1–2, 2026 — Synthetic gate fail-closed; protected-namespace audit; relocation design

- The synthetic ADR 0010 implementation gate concluded `FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION`: a retained directory handle did not prevent same-account ancestor rename; host containment and recovery remained `NOT_PROVEN`. Added `src/mrie/sealed_evidence` (production-shaped contracts, activation, recovery, resolver, cleanup) and its synthetic tests.
- Stage A protected-namespace readiness audit closed `NOT_READY / BROAD_PRINCIPAL_DANGEROUS_ALLOW` after one preflight tooling failure and one consumed host-metadata attempt.
- Added the design-only protected-root relocation design (`CONDITIONALLY_FEASIBLE`), R0 target-class acceptance, candidate-volume discovery (`CANDIDATE_DEVICE_ABSENT`), and the same-disk partition feasibility pass (`CONDITIONALLY_FEASIBLE_STEADY_STATE / DATA_INSUFFICIENT_FOR_SHRINK_READINESS`).

## September 2–3, 2026 — Elevated read-only preflights cancelled

- Two frozen elevated read-only same-disk preflight attempts (`ed5d5af6…`, `11c41546…`) were cancelled during elevated process creation; both closed `NOT_EXECUTED / UAC_CANCELLED / NO_QUERY / AUTHORITY_CONSUMED` with no query and no mutation.

## September 4–5, 2026 — Dedicated SSD provisioned; R4 not ready; remediation stopped

- After the user installed a Samsung 990 PRO 1 TB NVMe SSD, two R1A identity-binding attempts closed on a binder defect and a missing PnP location path; the user's completion authority then permitted repeated practical readiness checks (`READY_TO_PROVISION_NEW`) and guarded elevated provisioning.
- Provisioning completed across three attempts: GPT initialization (safe stop on Windows' automatic MSR partition), data partition / NTFS 4 KiB / `MRIE_SECURE` / protected volume-root ACL / `M:` (stop on a provider child-creation quirk), and the non-elevated candidate-root finish `COMPLETED / CANDIDATE_ROOT_FINISHED_AND_VERIFIED / NONAUTHORITATIVE`.
- R4 post-provision readiness audit stopped `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP` on an unapproved 56-byte `M:\.dropbox.device` file. The reviewed one-shot residue remediation and fresh-R4 attempt `942560f4…` (controller, native helpers, launcher, bootstrap, and three compiled DLLs added under `scripts/`) stopped before controller attestation: `CONTROLLER_RESULT_ABSENT / MRIE_CONTROLLER_START_NOT_ATTESTED / AUTHORITY_CONSUMED`. Nothing on `M:` was queried or changed.

## September 6, 2026 — ADR 0011 research restart

- Added `docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md` and `docs/OPERATING_MODEL.md`: content-addressed byte identity with read-time hash verification is the raw-evidence invariant for the authorized root; `nlink == 1` becomes point-in-time detection; the historical `COMPLETE` snapshot is admitted as labeled research input; Checkpoint 3B closed as "candidate rejected, evidence admitted"; ADR 0010 narrowed to an optional future layer; storage track parked; three-tier operational authority replaces per-attempt one-shot consumption for local reversible work.
- Authorized Research Slice 1 (evidence verification, Checkpoint 3D-minimal silver, Phase 4 price/volume-only baseline with pre-registered parameters, Phase 5 Markdown report, one review at closure) and a hash-verified backup with recovery test to a user-named external disk.
- Collapsed `AGENTS.md` section 13 to a current-state block (narrative preserved under `docs/history/`), rewrote the `CURRENT_PHASE.md` header, updated `PROJECT_MEMORY.md`, corrected stale status lines across the tier-2 documents, preserved the September 5 handoff under `docs/history/`, and generalized the reply-format model rule. Documentation only; no code, host, `M:`, network, or data change.

## September 6, 2026 — Gate repaired; storage tooling archived; `M:` backup authorized

- Fast-forwarded `main` to the ADR 0011 commit and made it the working branch; removed the stale linked Git worktree outside the root with the user's explicit authorization.
- Archived the Phase 3B storage tooling, prototypes, static tests, host-harness test, and fixtures under `archive/phase3b_storage_tooling/` with `git mv`; untracked the three compiled DLLs (kept on disk, hashes reconciled to the freeze manifest); excluded `archive` from Ruff.
- Archived `src/mrie/sealed_evidence` together with its five package tests after the first full gate run measured the parked package at 76–91% per module (combined 89.39%); thresholds unchanged, no `omit`.
- Corrected the two share-mode comments in `src/mrie/paths.py` (lines 697 and 905).
- First passing full gate since September 1: 719 passed, 7 documented skips; statement 94.57%, branch 90.23%; Ruff, format, strict mypy, doctor 34 `PASS` / 0 `FAIL`, and security/secret checks passed.
- Recorded the user's confirmation that the exposed brokerage credential was rotated (`USER_DECLARED`), and the user's direction that the evidence backup go to `M:` (ADR 0011 Decision 7 amendment) with its Tier 1 authorization record `docs/manifests/backup_m_evidence_copy_authorization.md`; no `M:` contact has occurred.

## September 6, 2026 — Tier 1 evidence backup completed on `M:`

- Added `scripts/backup_evidence.ps1` (Rehearse/Run copy-once backup with volume, partition, disk, and marker identity gating, per-file and aggregate SHA-256 verification, Git bundle with recovery clone, replica manifest, and result JSON) and `tests/test_backup_evidence.py` (9 executed and static tests under Windows PowerShell 5.1).
- Rehearsed twice in-root, reviewed independently (`FIX_THEN_RUN`, all findings applied), confirmed (`APPROVE_RUN`), then executed once: `evidence-backup-20260906T133112Z-0a49b40` on `M:\Market Rotation Intelligence Engine\backups\` — 75 files / 5,123,692 bytes hash-verified, 62-file raw aggregate `E7D60135…` reconciled on source and destination, Git bundle of `0a49b40` verified and recovery-cloned. Outcome in `docs/manifests/backup_m_evidence_copy_outcome.md`; the authorization is consumed.

## September 6, 2026 — Research Slice 1 stage 1: evidence verification

- Added `src/mrie/sources/verification.py`: a read-only diagnostic that walks `data/raw/yahoo` with `os.scandir(follow_symlinks=False)`, refuses reparse entries and non-regular files as findings, streams SHA-256 over every regular file, records each file's link count from the open handle, and recomputes the recorded aggregate under rule `path-sorted-upper` (`SHA256  BYTES  PROJECT_RELATIVE_POSIX_PATH` lines terminated by LF, in ordinal path order, upper-case hex). It compares file count, byte total, aggregate, the snapshot manifest's presence under `manifests/snapshots`, and the one-shot marker's name and hash against the ADR 0011 admission record, and reports `PASS`, `WARN` (any link count other than one), `FAIL`, or `ABSENT`. It does not call the fail-closed governed read or inventory routines.
- Added `mrie evidence verify [--json]` (exit 0 on `PASS`/`WARN`, 1 on `FAIL`/`ABSENT`, 2 on a settings error) and the doctor check `raw.inventory` (`INFO` when no raw evidence is present, `WARN`/`FAIL` mapped from the verifier, `FAIL` on any exception; falls back to `data/raw/yahoo` when configuration does not validate). Doctor now performs 36 fixed checks.
- Added `tests/test_evidence_verification.py` (16 tests: recorded-identity constants, known-answer aggregate, synthetic reconcile, content drift, extra and missing files, wrong snapshot manifest and marker, hard-link alias `WARN`, file-symlink and directory-junction refusal, absent tree, raw-path escape, CLI JSON/human/absent/error paths, doctor mapping on synthetic and real roots, and an on-this-machine reconciliation of the admitted 62-file inventory).
- Gate: 743 passed, 8 documented skips (the eighth is the new file-symlink case, skipped for the usual `WinError 1314` privilege), statement coverage 94.68%, branch coverage 90.40%, combined 93.67%; Ruff check and format clean; strict mypy clean; doctor 35 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`; `scripts/security_check.ps1` passed with 241 tracked files.

## September 6, 2026 — Phase 4 policy pre-registered

- Added `docs/PHASE_4_SPECIFICATION.md` and `config/research/phase4_baseline.v1.yaml` (SHA-256 `6EC2D636F8F7829F31711D21E6A6A2A0B9D03F3C84813046D2410C16483665C8`): policy `mrie.phase4_baseline.v1`, experiment `exp-phase4-baseline-v1`, frozen before any adjusted-close or volume value of the admitted snapshot was inspected. Fixes the ranked set (11 sector ETFs, `SPY` benchmark, 7 unranked context instruments), log-return and relative-strength formulas at lookbacks 20/60/120, cross-sectional z-scores and the equal-weighted composite, volume participation (20-session mean ÷ 120-session median, confirmation at 1.0), zero feature lag with a 21:00 America/New_York decision time, the revised-history simulation basis (`INFERRED` claim ceiling), entry rank ≤ 3 / exit rank ≥ 6 with 5-session persistence, the 0.25-standard-deviation co-leadership band, gap and missing-data rules, episode and handoff records (10-session handoff window), required tests, invalidation conditions, and the report classification rules. Documentation and configuration only; no code, data, `M:`, or network change.

## September 6, 2026 — Research Slice 1 stage 2: Checkpoint 3D-minimal silver normalization

- Refactored `src/mrie/sources/yahoo_chart.py` so the strict chart-v8 validators share extraction helpers with a new public offline parser `parse_yahoo_chart_v8(payload, request) -> ParsedHistory`; the parser re-runs the validator on its own output, so it can never accept bytes the validator would reject.
- Added the `mrie.silver` package: `reader.py` loads a complete raw snapshot through the fail-closed governed reads (snapshot, quality, source, and request manifests re-parsed and required byte-canonical; every payload re-hashed against its partition and source manifest, parsed, and checked for record count, identical session windows, a complete XNYS calendar window, and calendar-close event times); `normalize.py` emits `mrie.observation.v1` long records (six always-present measures per session — `price.open/high/low/close` at `price_basis RAW`, `price.adjusted_close` at `TOTAL_RETURN_ADJUSTED`, `volume.shares` — plus sparse `distribution.cash_per_share` and `corporate_action.split_factor` adjustment inputs; capital gains are not emitted and remain `CAPITAL_GAINS_DATA_INSUFFICIENT`; `event_time` is the official XNYS close; `availability_time := retrieval_time`; deterministic observation, revision, and source-record identities from the partition hash and governed fields; every ADR 0011 admission label on every record; `transformation_version mrie.silver.yfinance.v1`) to Parquet; `quality.py` and `manifests.py` provide the silver quality manifest and the parallel `mrie.silver_snapshot_manifest.v1` type bound to `parent_snapshot_id` and the parent manifest hash; `publish.py` writes `observations.parquet`, `manifests/quality.json`, `manifests/run.json`, and `manifests/snapshot.json` (last) create-once under `data/silver/<silver snapshot id>/` and refuses an existing directory.
- Added `mrie silver build --snapshot <raw id>` and `mrie silver verify --snapshot <id> [--json]`. Amended doctor `data.scope` so a `.parquet` file is permitted only when a silver snapshot manifest lists it and its bytes re-hash to the recorded identity; renamed the doctor checkpoint to `Research Slice 1 — Checkpoint 3D-minimal Silver Normalization` and the `phase.current` substring to `Research Slice 1` (with `scripts/check.ps1`). No Migration 2, no Checkpoint 3C, no network.
- Added `tests/test_silver.py` (synthetic raw snapshots published through the real immutable stores with genuine chart-v8 payloads; build, verify, doctor authorization, manifest model, reader tamper and misalignment, publication guards, Git code identity, and CLI paths) and parser tests in `tests/test_yahoo_chart.py`.
- Built the first silver snapshot from the admitted raw evidence at committed code `e4a1f98`: `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, run `silver-c3b-20260828-20260831t023624z-8bcd4e003943-20260906t180230z`, 45,729 records (2,425,116 bytes, partition SHA-256 `C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222`, manifest SHA-256 `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`), quality `WARN`; `mrie silver verify` `PASS`; doctor `data.scope` `PASS` with the partition present.
- Gate: 763 passed, 8 documented skips, statement coverage 94.84%, branch coverage 90.57%, combined 93.86%; Ruff check and format clean; strict mypy clean; doctor 35 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`; `scripts/security_check.ps1` passed with 250 tracked files.

## September 6, 2026 — Research Slice 1 stage 3: Phase 4 price/volume-only baseline

- Added the `mrie.gold` package: `policy.py` loads the frozen `config/research/phase4_baseline.v1.yaml`, refuses any byte drift from the pre-registered SHA-256 `6EC2D636…`, and re-validates the ADR 0011 binding values; `inputs.py` verifies the silver snapshot by hash, binds it to the policy's raw snapshot identity and admission labels, and pivots `price.adjusted_close` and `volume.shares` into session-aligned series for all 19 instruments; `measures.py` implements the pure versioned formulas (log return, relative strength versus `SPY`, cross-sectional z-scores with sample standard deviation and zero-dispersion rule, equal-weighted composite, volume participation, universe-order tie-break); `states.py` implements the Blueprint 11–14 state machine (entry rank ≤ 3 sustained 5 sessions, ranks 4–5 hysteresis, exit rank ≥ 6 sustained 5 sessions, one-session `EXITED`, gap reset without episode termination, `CO_LEADING` overlay within 0.25 standard deviations, episodes with first-observed and confirmed sessions, `OPEN_AT_CUTOFF`, handoffs within a 10-session window); `compute.py` derives measures, ranks, states, episodes, and handoffs strictly from values at or before each session; `manifests.py` and `publish.py` publish `measures.parquet`, `ranks.parquet`, `states.parquet`, `episodes.json`, `handoffs.json`, a run manifest, and a `mrie.gold_run_manifest.v1` manifest create-once under `data/gold/<run>/`.
- Added `mrie gold build --silver <id>` and `mrie gold verify --run <id> [--json]` (lazy imports). Doctor `data.scope` now also admits `.parquet` files listed by a gold run manifest whose bytes re-hash to the recorded identity.
- Added `tests/test_gold.py`: the real policy loads and matches its registered identity; drift and changed binding values are refused; measure known-answers; state-machine entry, reset, hysteresis, exit, re-entry, gap, co-leadership, and handoff scenarios; temporal integrity (perturbing every bar after session T leaves every measure, rank, and state at or before T unchanged); determinism (two runs produce identical artifact hashes); abstention (breadth and flow `DATA_INSUFFICIENT`, warm-up `NOT_EVALUATED`); input, manifest, verification, doctor, and CLI paths.
- First gold run from the committed code `d5bf664` on the silver snapshot `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`: `gold-exp-phase4-baseline-v1-20260906t182842z` — 400 sessions, 280 evaluable, 21 episodes, 30 handoffs; manifest SHA-256 `13D489CB79227DE14F3E2D8F2094E1AA0BBF34F59B2DB4A3668C922662FB7279`; `mrie gold verify` `PASS`. Result values were not inspected; the policy remains frozen.
- Gate: 775 passed, 8 documented skips, statement coverage 94.99%, branch coverage 90.47%, combined 93.97%; Ruff check and format clean; strict mypy clean; doctor 35 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`; `scripts/security_check.ps1` passed with 259 tracked files.

## September 6, 2026 — Research Slice 1 stage 4: Phase 5 Markdown transition report

- Added `src/mrie/report/rotation.py` and `mrie report rotation --gold-run <id>`: verifies the gold run by hash, requires its policy identity to equal the frozen policy, and renders a deterministic Markdown body (mandatory header with market date, data cutoff `2026-08-28`, decision-eligible `2026-08-31T02:39:26Z`, data health `WARN`, `LATEST_REVISED_HISTORY`, licensing `UNKNOWN`, revision sensitivity untested, claim ceiling `INFERRED`, admission labels, policy, gold, silver, raw, and code identities, and the explicit "not a trade recommendation" statement; sections 1–2 capital-outflow and capital-inflow evidence fixed `DATA_INSUFFICIENT`; sections 3–4 weakening and strengthening Demand Proxy tables under the pre-registered classification rules with a Phase 2 §4.1 research-lead block per strengthening sector; section 5 recent handoffs; the full leadership table; the transition ledger with durations and `SPY`-relative log returns; cross-asset context; breadth, flow, regime, and narrative abstentions; methodology; limitations) once under `reports/<run>/` beside a manifest that records the report's SHA-256 and every upstream identity. Generation time is kept in the manifest so the body is byte-identical for a given gold run. Produced on demand, never scheduled.
- Added `tests/test_report.py` (mandatory sections and statements, determinism across runs, manifest binding, refusal of unverified or foreign-policy gold runs, CLI paths).
- First report from committed code `2d1b580` on gold run `gold-exp-phase4-baseline-v1-20260906t182842z`: `report-rotation-20260906t184138z` — `reports/report-rotation-20260906t184138z/rotation_report.md`, 17,691 bytes, SHA-256 `108C8BD1D2148FECC21F5E3C6700D26B3BA0E3C7CFF70DEF1B22DABE14403B9A`; manifest SHA-256 `E1F7188998470E10407A80908597B9CDD648E290E30F4B60508BDBBC854AEA24`; as-of session 2026-08-28.
- Gate: 779 passed, 8 documented skips, statement coverage 94.93%, branch coverage 90.37%, combined 93.91%; Ruff check and format clean; strict mypy clean; doctor 35 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`; `scripts/security_check.ps1` passed with 262 tracked files.

## September 6, 2026 — Research Slice 1 completion candidate

- Added `docs/manifests/research_slice_1_completion.md`: scope-versus-delivery table for stages 1–4 and the pre-registration, the raw → silver → gold → report evidence chain with every identity and hash, the gate history, the acceptance criteria as changed by ADR 0011 (review brief), reproduction commands, carried limitations, non-authorizations, and the acceptance rule. Status `COMPLETION_CANDIDATE`; the review bundle identity is recorded in the timeline closure entry once produced.

## September 6, 2026 — Research Slice 1 independent-review corrections

- Recorded rejection of the original completion candidate for three P2 analytical defects and two P3 report defects in `docs/manifests/research_slice_1_review_corrections.md`.
- Required valid volume participation for all ranked sectors and `SPY` before ranking; cleared abandoned emerging-state provenance across a non-evaluable gap.
- Reconciled episode duration, coverage, and state sequences through gaps and exit confirmation; restricted handoff overlap to sessions where both sectors are `LEADING` or `CO_LEADING`.
- Fixed the inclusive 20-session recent-handoff boundary and clarified that the report's displayed run length is an entry/exit persistence counter.
- Added regression tests for every finding. Corrective implementation `d7d6212` passed 782 tests with eight documented skips, 94.94% statement coverage, 90.40% branch coverage, and all project health/security checks.
- Rebuilt only derived evidence from the unchanged verified silver snapshot: corrected gold run `gold-exp-phase4-baseline-v1-20260906t200430z` and corrected report `report-rotation-20260906t200451z`. The corrected candidate awaits a replacement bundle, fresh independent review, and explicit user acceptance.

## September 6, 2026 — Research Slice 1 second independent-review correction

- A fresh independent Codex review confirmed all five earlier corrections and every frozen bundle/upstream identity, found no P1 or P3 issue, and rejected the first corrected candidate for one P2: most persisted gold rows omitted the record-level admission labels and/or claim/availability fields required by ADR 0011.
- Corrective implementation `97a7337` makes those fields non-nullable in all Parquet record schemas, emits them on every gold record type, and tests every persisted table plus a non-empty handoff.
- Full gate: 782 passed, 8 documented skips, statement 94.98%, branch 90.45%, combined 93.96%; all formatting, typing, doctor, security, secret, and history checks passed.
- Rebuilt only create-once derived evidence from the unchanged silver snapshot: gold run `gold-exp-phase4-baseline-v1-20260907t005504z` (manifest `8A00294A…`) and report `report-rotation-20260907t005617z` (SHA-256 `495F37D6…`). All 86,051 gold records passed an exact metadata audit. A replacement bundle, fresh review, and explicit user acceptance remain.
- Froze `research_slice_1_second_corrected_final_review_bundle_5f9b1ba.zip` from closure commit `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`: 314 entries, 1,413,282 bytes, SHA-256 `6DC366222399835965C382E6122B61891D183076A47AE03FDDA7BECCAC8C9000`; fresh independent review and explicit user acceptance remain.
- A different fresh Codex reviewer independently reconciled every bundle byte, all gold/silver records and identities, all six corrections, determinism, temporal integrity, calculations, abstention, and report obligations and returned `APPROVE` with no P1/P2/P3 findings. Explicit user acceptance remains the only closure gate.

## September 6, 2026 — Research Slice 1 accepted and closed

- The user explicitly accepted the independently approved Research Slice 1 completion candidate and authorized recording completion.
- Added `docs/manifests/research_slice_1_acceptance.md` and updated the controlling status, memory, roadmap, completion plan, README, doctor display, and timeline to `COMPLETE / ACCEPTED / CLOSED` with no active implementation checkpoint.
- Acceptance grants no second vintage, incremental retrieval, network or source access, Checkpoint 3C, Migration 2, Phase 6+, scheduling, `M:` access, storage re-entry, brokerage connectivity, recommendation, order, or trading authority.

## September 6, 2026 — Incremental-refresh design checkpoint completed as candidate

- Selected the incremental-refresh and revision-sensitivity path as design checkpoint `IR-D1`, the prerequisite to any second governed Yahoo vintage.
- Defined complete-vintage append-only lineage, deterministic revision comparison, snapshot-scoped precedence without “latest retrieved wins,” paired same-policy sensitivity analysis, and an unchanged `INFERRED` claim ceiling.
- Separated future offline implementation (`IR-I1`), one exact Tier 1 live retrieval (`IR-R1`), and project-local paired analysis (`IR-A1`). The design candidate awaits independent review and explicit acceptance; none of those stages is authorized.
- Amended the design to v1.1 after the user declared mean absolute changed-record revisions below 1% not concerning. The metric excludes unchanged records from dilution, preserves prior-zero/added/omitted cases separately, reports concentration, and cannot override a changed rank, threshold, leadership state, episode, handoff, or report classification. The user authorized fresh review and conditional continuation into offline `IR-I1` if approved.
- Fresh review rejected exact v1.1 commit `efdcb60a` for two P1 and two P2 findings: the frozen policy could not accept a later snapshot, new sessions were confounded with revisions, omitted-side lineage required nonexistent identities, and the all-excluded percentage denominator had no state.
- Corrected v1.2 introduces a truthfully named comparison contract, freezes revision sensitivity to the original 400 sessions, separates extension data, defines nullable side lineage and a not-evaluable numeric state, and adds child-publication, versioned-inventory, and exact-decimal requirements. It awaits fresh review; `IR-I1` remains inactive.

## September 6, 2026 — IR-D1 v1.2 independent review and v1.3 correction

- Fresh independent review of exact v1.2 commit `d76fc6d` confirmed every prior P1/P2 correction and found one remaining P2: 19 logical symbol requests were not distinguished from the retry layer's possible 57 governed transport attempts.
- Corrected v1.3 freezes exactly 19 logical requests, no more than three governed attempts per symbol or 57 total, durable pre-contact attempt accounting, actual-count reconciliation, and refusal of uncounted library egress.
- v1.3 awaits independent correction verification. `IR-I1` remains inactive; no raw/private data, network/source, second-vintage, `M:`, host/security, dependency, or later-phase action occurred.

## September 6, 2026 — IR-D1 v1.3 independent review and v1.4 correction

- Fresh independent review of exact v1.3 commit `18c8763e` approved every analytical, lineage, publication, and cardinality boundary but found one P2: consuming Tier 1 authority at the outer source-client invocation could falsely burn authority on a local pre-egress failure.
- Corrected v1.4 keeps the durable outer adapter-attempt count but consumes authority only when the existing project-controlled HTTP hook invokes its underlying transport. It adds a separate durable egress reservation, maximum-57 actual-HTTP ceiling, and `CONTACTED` / `NO_CONTACT` / conservative `CONTACT_POSSIBLE` evidence.
- v1.4 awaits independent correction verification. `IR-I1` remains inactive; no raw/private data, network/source, second-vintage, `M:`, host/security, dependency, or later-phase action occurred.

## September 6, 2026 — IR-D1 v1.4 accepted; IR-I1 activated

- Fresh independent correction verification approved exact clean v1.4 commit `5d2252f4e6bfe5b84bece5adacf66037b34b914a`, 25,081 bytes, SHA-256 `9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7`, with zero P1, P2, or P3 findings.
- The user's preauthorized continuation condition was satisfied. IR-D1 is complete, accepted, and closed; `IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof` is active.
- IR-I1 permits project-local offline source, synthetic fixture, rehearsal, documentation, and test work only. Live retrieval, network/source access, live raw/private data, `M:`, dependencies, `IR-A1`, Checkpoint 3C, and Phase 6+ remain unauthorized.
