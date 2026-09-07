# MRIE Research Slice 1 Independent-Review Corrections

**Review date:** September 6, 2026 (America/New_York)
**Reviewed candidate:** `929fdf38236f6d2ef12e04af0f0c175d28473aa4`
**Reviewed bundle:** `research_slice_1_final_review_bundle_684958e.zip`, SHA-256 `9076B4BF4280D4AC9771C812518FBDCDDDCC86A01CC52DA4F825FB59D932313E`
**Review verdict:** `REJECTED / THREE_P2 / TWO_P3`
**First corrective implementation:** `d7d6212eda297ac43c8275100d83b53bfaf6049c`
**Second corrective implementation:** `97a733771125a90accb367a82becc93e5404ba80`
**Current status:** second corrected bundle independently approved with no P1/P2/P3 findings and explicitly accepted by the user on September 6, 2026; Research Slice 1 complete and closed

## Independent reconciliation

The reviewed commit, bundle, report, and worktree identities reconciled. The raw-evidence verifier, silver verifier, and gold verifier each returned `PASS`. The original full gate independently reproduced 779 passed tests, eight documented skips, 94.93% statement coverage, 90.37% branch coverage, clean Ruff and strict-mypy checks, doctor 35 `PASS` / one `INFO`, and a clear security/history scan. Those green controls did not cover the analytical edge cases below.

## Review findings

### P2 — required-volume failure did not prevent ranking

`compute_baseline()` decided whether a session was rankable from relative-strength availability only. Under the frozen `PHASE_4_SPECIFICATION.md` §6 rule, an unusable required-window volume series for any ranked sector or `SPY` must make the complete sector ranking and state evaluation abstain at that session. The independent probe replaced `XLK` volume with zero: `volume.participation` became `DATA_INSUFFICIENT`, but the old implementation still assigned rank 1 and `EMERGING`. The retained real snapshot had no unusable volume at an evaluable session, so this defect did not change the first report.

### P2 — an emerging-state gap retained abandoned provenance

When a `NOT_EVALUATED` gap reset an `EMERGING` tracker to `NEUTRAL`, the old state machine cleared the persistence count but not `run_start` or `first_observed_index`. An independent `EMERGING → gap → non-entry NEUTRAL` probe therefore emitted the abandoned first-observed date on the neutral record. The retained snapshot had no ranking gap, so this defect did not change the first report.

### P2 — episode state coverage, duration, performance, and overlap used inconsistent windows

On exit confirmation, the old state machine included the `EXITED` session in `end_index`, duration, and episode performance but omitted that session from the episode's per-session state sequence and coverage. Seventeen of the 21 retained episodes therefore had `duration_sessions = coverage_sessions + 1`. Handoff overlap was also computed from the full confirmation-through-end index interval, counting `WEAKENING` and `EXITED` sessions despite the frozen specification defining overlap as sessions when both sectors were `LEADING` or `CO_LEADING`. This affected the retained results: the corrected implementation changed the overlap count in 21 of 30 handoffs while preserving all 21 episode identities and all 30 handoff relationships.

### P3 — the recent-handoff window was one session too wide

The report's inclusive "last 20 sessions" cutoff was `last_index - 20`, which spans 21 indexed sessions. No retained handoff fell on the extra boundary, so the first report's recent-handoff section was unchanged.

### P3 — `Run` was ambiguous in the report

The report displayed the persistence counter as `Run`; established leaders correctly have a zero counter when no entry or exit streak is accumulating, but the label made zero look like a zero-duration leadership run. The corrected report names the field `Persistence run length` and explains zero in every research-lead block.

## Corrections and regression evidence

Implementation `d7d6212eda297ac43c8275100d83b53bfaf6049c`:

- requires valid `volume.participation` for every ranked sector and `SPY` before a session can be ranked;
- clears abandoned first-observed metadata when a gap resets an emerging tracker;
- records every open-episode session, including `NOT_EVALUATED` gaps and the terminal `EXITED` session, so `duration_sessions == coverage_sessions == len(states)`;
- computes overlap only from the intersection of predecessor and successor dates reported as `LEADING` or `CO_LEADING`;
- fixes the exact inclusive 20-session cutoff; and
- clarifies the persistence-counter label and meaning without changing the frozen policy.

Regression tests cover unusable required volume for a sector and for `SPY`, the `EMERGING → gap → NEUTRAL` provenance reset, episode coverage at a gap and at exit confirmation, exit/confirmation with zero actual leading-state overlap, the inclusive report window, and the clarified report wording.

The full corrected gate passed before publication: 782 passed, eight documented skips, statement coverage 94.94%, branch coverage 90.40%, combined coverage 93.92%; Ruff, formatting, strict mypy, doctor, security, secret, and Git-history checks all passed. No threshold or omit rule changed.

## Corrected derived evidence

- Silver input unchanged and re-used: `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, manifest SHA-256 `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`.
- Corrected gold run: `gold-exp-phase4-baseline-v1-20260906t200430z`, manifest SHA-256 `A003FDEAA1C312ED9C45A1427A58264DFD7AE18C25EB84D81E31D1727F262165`, 400 sessions, 280 evaluable, 21 episodes, 30 handoffs; `mrie gold verify` returned `PASS`.
- Corrected episode artifact: SHA-256 `93944E937BB7D6579847559B168094D14B8B31DD9AA5D25CCD3355220CBE095F`.
- Corrected handoff artifact: SHA-256 `013D7DE4A47895B173E3741BC9A8F0E51E568DC61A1D625CFD938428F07F3EC5`.
- Measures, ranks, and per-session state artifacts are byte-identical to the rejected run because the retained input had no volume failure or ranking gap and the exit/coverage repair changes episode and handoff records only.
- Corrected report: `reports/report-rotation-20260906t200451z/rotation_report.md`, 18,032 bytes, SHA-256 `72EDEA83F87CD1DAA45822F6A50D867E3EEB47F5563A9C0F56FDD7E28AA2F501`; manifest SHA-256 `D13998209892002F3F42EE7A031F569497BF3F2CE58032EAC4E55D0B8C52F265`.

The as-of leaders remain Health Care (`XLV`), Financials (`XLF`), Energy (`XLE`), and Technology (`XLK`). This stability is a comparison fact, not acceptance evidence and not a `VERIFIED` point-in-time claim.

## Boundary statement

The correction was entirely Tier 2/3 under the active Research Slice 1 checkpoint. It used the existing project-local silver snapshot and wrote new create-once gold/report directories. It made no network or source request; did not access `M:` or `data/private`; did not read or mutate raw evidence, the one-shot marker, or the warehouse; and did not change policy `mrie.phase4_baseline.v1`, authorize a second vintage, Checkpoint 3C, Migration 2, Phase 6, scheduling, brokerage connectivity, or trading.

The rejected candidate and its ignored derived artifacts remain preserved. Corrected bundle `research_slice_1_corrected_final_review_bundle_2a138e7.zip` was produced from closure commit `2a138e70b035e55e2dfd84c32be77c410d5c774e`: 314 entries, 1,409,813 bytes, SHA-256 `17E4A98EA9AC4D5A771BE92FB94C52922B818BFF9BB681FC77CDA0C4F3780FE3`. Its 264 file-entry paths reconcile exactly to the commit's tracked tree. The correction author cannot independently approve the replacement; fresh independent review and explicit user acceptance are still required.

## Fresh review of the first corrected bundle

The user authorized a fresh independent Codex review of `research_slice_1_corrected_final_review_bundle_2a138e7.zip`. The review reconciled its SHA-256, size, 314 entries, Git archive comment, paths, and every archived file byte to closure commit `2a138e70b035e55e2dfd84c32be77c410d5c774e`; reconciled the corrected report and upstream bindings; passed the evidence, silver, and gold verifiers; passed 19 focused gold/report tests, Ruff, formatting, strict mypy, doctor, and the security/history scan; and independently confirmed all five original findings were corrected. It found no P1 or P3 issue.

The review rejected that candidate for one new P2: most persisted gold records did not carry the per-record provenance and claim fields required by ADR 0011, `PHASE_4_SPECIFICATION.md`, and this candidate's acceptance criteria. All 77,200 measure rows lacked `admission_labels` and `claim_label`; all 4,400 rank rows lacked `admission_labels`, `claim_label`, and `availability_basis`; all 4,400 state rows lacked `admission_labels`; and all 30 handoff rows lacked `admission_labels` and `availability_basis`. The 21 episode rows were complete. Run-level fields in `gold.json` did not satisfy the explicit every-derived-record requirement. Two full-gate review invocations exceeded that review shell's 124- and 304-second limits without reporting a test failure; this timeout did not alter the P2 evidence or approve the candidate.

## Second correction and replacement derived evidence

Implementation `97a733771125a90accb367a82becc93e5404ba80` adds the exact frozen seven-label set, `claim_label: INFERRED`, and `availability_basis: REVISED_HISTORY_SIMULATION` to every measure, rank, state, episode, and handoff record. The measures, ranks, and states Parquet schemas make the new fields non-nullable; JSON handoff construction carries the same fields; episode construction was already correct. Regression assertions inspect every persisted record type and a non-empty handoff fixture.

The full gate passed before publication: 782 passed, eight documented skips, statement coverage 94.98%, branch coverage 90.45%, combined coverage 93.96%; Ruff, formatting, strict mypy, doctor 35 `PASS` / one `INFO`, security, secret, and Git-history checks all passed. No threshold, omit rule, or policy value changed.

- Silver input unchanged: `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, manifest SHA-256 `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`.
- Second corrected gold run: `gold-exp-phase4-baseline-v1-20260907t005504z`, manifest SHA-256 `8A00294AF9F0131E8A13CA726D52CA7D4902E95B9A4767D851508F929BF6C7AD`, 400 sessions, 280 evaluable, 21 episodes, 30 handoffs; `mrie gold verify` returned `PASS`.
- Artifact SHA-256 values: measures `F1247E0FADDE7DE55002D6514477D5818796285F7749861F4A811ECB4B6A7630`; ranks `B9EF812EF2B72C77F7CE8D370F866AEFDF7E20A547C9F9B9CD5DADE34C559F46`; states `1EB3CC65CE66F83708262A4B88698E9DBECA77E8BB907D986033D708CE139E90`; episodes `93944E937BB7D6579847559B168094D14B8B31DD9AA5D25CCD3355220CBE095F`; handoffs `BA402FAD108040425A09F053A6A945859AFCAC75A44FA5AC42F83F322DF5E71F`.
- A row-by-row persisted-artifact audit found zero incorrect or missing admission-label, claim-label, or availability-basis values across 77,200 measures, 4,400 ranks, 4,400 states, 21 episodes, and 30 handoffs: 86,051 total gold records.
- Second corrected report: `reports/report-rotation-20260907t005617z/rotation_report.md`, 18,032 bytes, SHA-256 `495F37D6028EBE30FCAFD58C60D4A5B1599312CEF552F034550BA00A58DA132B`; manifest SHA-256 `CDBA64755468FAD6478C219AAB23D5F90D617A32F0A7D1CD02D52CC8BCD1DF9`.

The first two rejected candidates and all ignored derived artifacts remain preserved. This second correction read the unchanged silver snapshot and wrote only new create-once gold/report directories. It made no network or source request; did not access `M:` or `data/private`; did not read or mutate raw evidence, the marker, warehouse, or silver; and did not change the frozen policy or authorize later work. Bundle `research_slice_1_second_corrected_final_review_bundle_5f9b1ba.zip` was produced from closure commit `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`: 314 entries, 1,413,282 bytes, SHA-256 `6DC366222399835965C382E6122B61891D183076A47AE03FDDA7BECCAC8C9000`; its 264 file-entry paths reconcile exactly to the tracked tree.

## Fresh review of the second corrected bundle

A different fresh Codex reviewer returned `APPROVE` with no P1, P2, or P3 findings. It reconciled the bundle hash, size, 314 entries, Git archive comment, and every archived file byte to closure commit `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`; confirmed that current HEAD differed only by bundle-identity/status records; reconciled the code, policy, silver, gold, report, and manifest identities; and independently audited all 86,051 gold records and all 45,729 silver records.

The reviewer found zero admission-label, claim-label, or availability-basis mismatches; confirmed those fields are non-nullable in all three Parquet schemas; independently reproduced all six historical corrections; recomputed every episode return and mean-participation statistic; reconciled all 30 handoff relationships, overlaps, lags, and reference windows; verified deterministic in-memory recomputation and future-bar temporal isolation; confirmed abstention behavior and all report obligations; and passed focused pure regressions, Ruff, formatting, and strict mypy. The complete `scripts/check.ps1` gate was not rerun because it intentionally writes a temporary coverage file and filesystem fixtures, conflicting with that review's exact read-only boundary; the recorded 782-test gate was supplemented by the decisive direct audits.

The reviewer changed no file and made no network, `M:`, private-data, raw-content, warehouse, derived-artifact, policy, or later-phase contact. The user subsequently explicitly accepted the independently approved candidate on September 6, 2026. [`research_slice_1_acceptance.md`](research_slice_1_acceptance.md) records the resulting complete, accepted, and closed disposition.
