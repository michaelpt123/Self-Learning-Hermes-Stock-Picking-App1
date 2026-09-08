# MRIE IR-I1 First Completion Review Rejection and Corrective Scope

**Checkpoint:** `IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof`
**Reviewed implementation candidate:** `86611fb667b1d78501e47a8643db445bf4ce0564`
**Reviewed evidence commit:** `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c`
**Reviewed bundle:** `reports/review/ir_i1_offline_implementation_completion_review_bundle_8a0232c.zip`
**Bundle bytes:** 1,800,184
**Bundle SHA-256:** `9ACA25A048543D209FEFAC10894A00F75E941169361BDF927FABA5E5B1466C27`
**Bundle inventory:** 352 entries = 300 files + 52 directories; all 300 file paths exactly reconciled to the reviewed commit tree
**Independent review date:** September 7, 2026 (America/New_York)
**Verdict:** `REJECT / FOUR_P1 / ONE_P2 / ZERO_P3`
**Status:** `REJECTED / NOT_ACCEPTED / IR-I1_CORRECTION_ACTIVE`
**Live authority:** `NONE`
**IR-R1 state:** `UNAUTHORIZED / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`

## Independent-review findings

### P1 — Valid implementation commits are unconditionally rejected

At reviewed `scripts/ir_r1_run.py` lines 1,132–1,135, `_validate_predependency_implementation_surface` tests every `_MUTABLE_GOVERNANCE_PATHS` member against the reviewed implementation tree. That set includes `AGENTS.md`, `docs/CURRENT_PHASE.md`, `docs/PROJECT_MEMORY.md`, and `docs/timeline/PROJECT_TIMELINE.md`, which necessarily exist in every valid MRIE implementation commit. The future IR-R1 launcher therefore refuses every legitimate reviewed implementation before dependency attestation.

The check must require only the future runtime authority, independent-review, and user-authorization records to postdate the reviewed implementation. Canonical mutable governance documents must remain excluded from the immutable implementation-surface comparison, not prohibited from the implementation commit. A production-shaped real-Git regression must exercise the valid path.

### P1 — Pre-import Git evidence inherits unsafe environment authority

At reviewed `scripts/ir_r1_run.py` lines 1,231–1,263, `_git` copies the complete inherited process environment. Variables such as `GIT_DIR`, `GIT_WORK_TREE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, replacement-ref controls, and injected `GIT_CONFIG_*` entries can redirect predependency Git reads outside the authorized root or alter the object namespace trusted to authenticate executable source.

The correction must use an exact allowlist of host essentials; explicitly bind the project-local Git directory and worktree; disable system/global configuration, optional locks, prompts, replacement objects, external hooks/configuration, and ambiguous pathspec behavior; and add adversarial inherited-environment tests proving outside-root redirection is not observed.

### P1 — Predependency governance reads can traverse ancestor reparses

At reviewed `scripts/ir_r1_run.py` lines 1,304–1,328 and its uses around lines 1,866–1,878 and 2,457–2,464, `_read_unique_regular` verifies lexical containment and the leaf file but does not reject a reparse point in an ancestor such as `docs` or `docs/manifests`. A governance read can therefore traverse a junction outside the authorized project before refusal.

The correction must validate every path component before content access and retain identity/containment across the read. Windows-capability-aware real junction/symlink tests and deterministic mocked-reparse tests must prove that no outside bytes are read.

### P1 — Work-in-progress raw artifacts block mandatory recovery

A fresh future live run activates the baseline-only union in `src/mrie/sources/incremental_run.py` around lines 4,032–4,045, then publishes its plan, ledgers, responses, and child artifacts. Re-entry around lines 3,998–4,028 calls `_load_live_parent_evidence(..., allow_child_evidence=True)` before recovery-state dispatch. That loader verifies the baseline-only active union against the entire raw tree around lines 3,251–3,274, so every legitimate in-progress artifact is rejected as an unmanifested extra before the ledger can be inspected around lines 4,053–4,062. Child-union activation occurs only after final child publication.

The correction must authenticate the immutable parent/active anchor and the exact run-specific plan/ledger/work-in-progress namespace before allowing only governed recoverable artifacts. It must never tolerate unrelated residue or weaken child publish-last activation. Real-loader regressions must inject interruption after plan publication, after sealed summary publication, and after child publication but before union activation. Plan-only precontact re-entry may proceed through the exactly bound offline-injected client because no contact or authority consumption has occurred; sealed-summary and post-child re-entry must complete without constructing a client or creating a new egress. Every regression must remain offline and make no network contact.

### P2 — Exact hash-before-start bootstrap is asserted, not attested

The reviewed launcher reconstructs the authorized PowerShell command from live arguments but does not independently verify `sys.orig_argv`, the exact `-c` stage-zero text, or the in-memory stdin launcher payload/hash that reached the interpreter. An alternate wrapper can reproduce the expected argument and marker values while bypassing the intended hash-before-process-start procedure. This requires deliberate alternate invocation and remains outside an actively malicious same-account threat model, so the reviewer classified it P2 rather than P1.

The correction must add the smallest source-only bootstrap attestation that binds the exact isolation flags, exact stage-zero program, full original argument vector, and launcher stdin byte count/hash before any Git, dependency, governance, or source-runtime exposure. It must document the residual parent-process limitation honestly and add production-shaped refusal tests for direct-file, altered-`-c`, altered-original-argv, and altered-in-memory-payload entry.

## Positive evidence retained

- The ZIP byte count, SHA-256, entry counts, every file path, and every Git blob reconciled exactly to evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c`.
- All 25 proof-matrix requirements and all 84 unique named tests were accounted for. An independent bounded offline rerun produced 116 passed, 9 documented skips, 1,588 deselected, 4 warnings, and 0 failures in 418.64 seconds with the pytest cache disabled.
- Fixed-window revision comparison, extension isolation, sparse/null handling, exact-ratio arithmetic, paired policy, structural overrides, and publication behavior outside the unreachable recovery entry reconciled to accepted IR-D1 v1.4.
- The worktree remained clean throughout review.
- The reviewer changed no file and made no network, live-run, full-gate, raw/private-data, or `M:` access.

These positive results do not reduce any finding severity and do not approve the candidate.

## Corrective gate

IR-I1 remains active under its accepted offline authority solely for project-local correction, synthetic/production-shaped offline tests, documentation, and fresh review. A corrected candidate must:

1. resolve all four P1 findings and the P2 finding without weakening any existing fail-closed boundary;
2. add direct regressions that would fail on exact candidate `86611fb667b1d78501e47a8643db445bf4ce0564`;
3. pass focused tests and the complete clean `scripts/check.ps1 -IrI1OfflineVerification` gate at unchanged coverage thresholds with no new omission;
4. pass the exact sealed no-contact rehearsal on the corrected clean implementation;
5. update the completion evidence without erasing this rejection;
6. produce a new exact reconciled bundle; and
7. receive a different fresh independent review with no unresolved P1, P2, or P3 finding before it may be offered to the user for acceptance.

No correction or review may create live authority, contact Yahoo or another source, access `data/raw/yahoo`, `data/private`, or `M:`, install/change a dependency, retrieve a vintage, run IR-A1, begin Checkpoint 3C or Phase 6+, mutate host/storage/security state, or perform a brokerage action, recommendation, order, or trade. Review approval alone cannot accept or close IR-I1 and cannot authorize IR-R1.

## Corrective implementation outcome

The first candidate and its evidence commit remain rejected and are not approval evidence. The five independently reported findings were corrected in the following project-local offline implementation commits:

| First-review finding | Corrective implementation evidence |
| --- | --- |
| Valid implementation commits were unconditionally rejected. | `03615fb96f43eddc569332381daa0858eff5af8a` limits the post-implementation absence rule to the three future runtime records while keeping canonical mutable governance outside the immutable surface comparison. |
| Pre-import Git evidence inherited unsafe environment authority. | `03615fb96f43eddc569332381daa0858eff5af8a` uses a host-essential environment allowlist, exact project worktree/Git-dir bindings, disabled replacement/configuration/prompt surfaces, and adversarial redirection regressions. |
| Predependency governance reads could traverse ancestor reparses. | `03615fb96f43eddc569332381daa0858eff5af8a` validates the complete ancestor chain before content access and rechecks retained identities afterward, with mocked and capability-aware Windows tests. |
| Work-in-progress raw artifacts blocked mandatory recovery. | `4ae59a439ed6b35f0350f2009bb8d2965f79c4a6` authenticates the parent/active anchor and exact run-specific recoverable namespace before recovery dispatch; plan-only, sealed-summary, post-child, rollback, and unrelated-residue regressions exercise the real loader offline. |
| Exact hash-before-start bootstrap was asserted rather than attested. | `e2990ae5d0bbdd26deff91a19e6d0e096e2f187b` adds the exact `-I -S -B -P -c` stdin bootstrap attestation, original/active argument and environment binding, real `__main__` execution, source-runtime permit binding, and recomputation before permit, client construction, and every egress. |

The first complete-gate attempt after `e2990ae5d0bbdd26deff91a19e6d0e096e2f187b` failed in pytest with exactly three synthetic authority-fixture construction failures because long temporary roots exceeded the retained 4,096-character command bound. It produced 1,764 passed tests, 10 skips, 2 deliberate `live_raw` deselections, and 3 failures. This failed attempt is not completion evidence. Commit `d4361d830c6c287a981c8452b5491b3d303048d2` then shortened only one-to-one PowerShell local variable names in both mirrored command generators, reducing the production command from 3,907 to 3,616 characters and a representative long temporary-root command from 4,181 to 3,890 while preserving the runtime `max_length=4_096` control and all security operations.

The next complete-gate attempt at `d4361d830c6c287a981c8452b5491b3d303048d2` passed all 1,767 runnable tests with 10 skips, 2 deliberate deselections, and 6 warnings, but strict mypy then returned 10 test-runtime typing errors. That gate also failed and is not completion evidence. Commit `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` corrected only those explicit test accesses to private module and CPython runtime attributes.

On exact clean corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`, `scripts/check.ps1 -IrI1OfflineVerification` completed with exit `0` in 3,643 seconds: 1,779 collected, 2 deliberate `live_raw` deselections, 1,777 selected, 1,767 passed, 10 documented skips, and 6 warnings. Statement coverage was `13,896 / 14,577 = 95.3282568429718%`; branch coverage was `4,377 / 4,802 = 91.149521032903%`; combined coverage was `18,273 / 19,379 = 94.2927911656948%`. Ruff and formatting passed across 220 files, strict mypy passed across 87 source files, both doctor invocations returned 32 `PASS` / 0 `WARN` / 0 `FAIL` / 4 `INFO`, and security/secret/history checks passed across 301 tracked files.

The exact sealed no-contact rehearsal then reproduced the first candidate's deterministic captured stdout byte-for-byte: 1,395 Windows UTF-8 bytes, SHA-256 `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`. It reported 19 `NO_CONTACT`, 0 `CONTACTED`, 0 `CONTACT_POSSIBLE`, inventory `PASS`, and `AUTHORITY_NOT_CONSUMED`; the exact synthetic target was deleted after capture and the rehearsal base returned to zero children.

All five reported findings have direct production-shaped regressions and corrected implementation evidence. At this stage, corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` was `COMPLETION_CANDIDATE / NOT_ACCEPTED / AWAITING_FRESH_INDEPENDENT_REVIEW`. This completion-candidate evidence did not itself constitute independent approval or user acceptance, create IR-R1 authority, or change any prohibition above.

## Fresh corrected-bundle review outcome

Evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90` preserved the corrected implementation chain, both failed intermediate gates, final passing complete gate, exact sealed no-contact rehearsal, first rejection, and this correction record. It produced exact bundle `reports/review/ir_i1_corrected_offline_implementation_completion_review_bundle_8d55d3a.zip`, 1,834,611 bytes, SHA-256 `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E`, with 353 entries: 301 files and 52 directories.

A different fresh independent reviewer verified the ZIP commit comment, CRC and path safety, all 301 file paths and Git blobs, all 52 directories, all 6,983,575 uncompressed file bytes, and framed aggregate SHA-256 `575058F2FF5C070C292BEE0C6EBD729C8C3364A8F7DC7CD6AC9A43FE415D6522`. It found no extra, omitted, non-blob, mode-anomalous, duplicate, unsafe, or byte-mismatched entry. It independently reproduced both rehearsal encodings and hashes, confirmed the accepted IR-D1 v1.4 identity and absence of all seven future JSON review-gate/authority artifacts, and found the evidence wording consistent with `NOT_ACCEPTED / AWAITING_EXPLICIT_USER_ACCEPTANCE`.

The reviewer traced every original finding through its final implementation and production-shaped tests, then audited adjacent interrupted recovery, publish-last activation, rollback, full-union verification, foreign-residue refusal, adapter/actual-egress dual ledgers, reserve-before-transport behavior, ceilings, conservative sealing, authority consumption, and last-pre-egress attestation. It ran a bounded cache-disabled focused selection covering all five findings and these adjacent boundaries: 62 passed, 4 already documented third-party warnings, 0 failures in 277.70 seconds. The tracked worktree remained clean at `8d55d3aa42328651773b673a203574f4aafb9b90`.

Formal verdict: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. No unresolved issue blocks offering exact corrected candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` for explicit user acceptance. [`incremental_refresh_offline_implementation_independent_review.md`](incremental_refresh_offline_implementation_independent_review.md) is the complete review record.

This fresh review did not itself accept or close IR-I1 and did not authorize IR-R1. At that review stage, the disposition was `INDEPENDENTLY_APPROVED / NOT_ACCEPTED / AWAITING_EXPLICIT_USER_ACCEPTANCE`; all prohibitions above remained in force.

## Subsequent acceptance

On September 8, 2026, the user explicitly accepted corrected candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` and authorized recording IR-I1 as complete, accepted, and closed. [`incremental_refresh_offline_implementation_acceptance.md`](incremental_refresh_offline_implementation_acceptance.md) records the exact closure. The first rejected candidate and this correction history remain immutable; IR-R1 remains unauthorized.
