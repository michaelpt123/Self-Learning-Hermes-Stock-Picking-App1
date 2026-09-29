# IR-S1 Replacement Full Candidate 41 — Bounded Offline Execution Outcome

**Attempt date:** `2026-09-29`
**Outcome recording timestamp:** `2026-09-29T08:29:49-04:00`
**Observed command-start minute:** `2026-09-29T08:23-04:00`; the runner did not expose a start second
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `9e3ef8e5fc0f341447a713d9d22bdec982616eb0`
**Acceptance commit:** `9e2b2063eebef070a54eca4fd6ca2e6253c632ad`
**Authorization commit:** `a4cb0584ef29a65d49335b0360b4dc05d847ae41`
**Authorization commit tree:** `b622a073b19cab9af2a4d1d5681c7fa5a5e13c28`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F`
**Command exit code:** `1`
**Runner-reported elapsed time:** `126.5 seconds`
**Initial doctor result:** `31 PASS / 0 WARN / 1 FAIL / 4 INFO`
**Focused-gate result:** `NOT_STARTED`
**Observed severity:** `AT_LEAST_ONE_P1 / ZERO_OBSERVED_P2 / ZERO_OBSERVED_P3 / REMAINDER_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

The one authorized command ran once from the clean authorization commit and
authorized project root:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, alternate command, direct entry invocation, or retry was added.

## Mandatory preflight

The read-only preflight passed before Windows PowerShell started. It verified:

- exact project root and authorization commit at `HEAD`;
- completely clean Git;
- all nine accepted file identities and Git-blob/worktree equality;
- the exact 1,175-byte ordered manifest and its accepted SHA-256;
- the separately authorized Candidate 41 lifecycle line and exact 172,166-byte
  normalized phase template at SHA-256
  `8EDBFCDA7D39B6F788012F22451CA8F17B47E46E99E395E176C5164B4D8CB9EC`;
- absence of `.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue;
- presence of the project-local interpreter; and
- both exact preserved failure-evidence aggregates as the only 98 boundary
  roots, with no top-level files or topology variance.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Gate progression and mandatory stop

The command entered the initial `scripts/security_check.ps1 -RequireClean
-IrS1OfflineVerification` stage. The security script invoked the offline
doctor. The doctor returned `overall_status: FAIL` with 31 `PASS`, zero `WARN`,
one `FAIL`, and four `INFO` checks.

The only failed identifier was `phase.current`. Every other returned check
passed or was informational. `scripts/security_check.ps1:5014` then threw
`Doctor failed during security verification`, and the exact command exited 1
after 126.5 seconds.

The stop occurred before `pip check`, the exact 68-selector focused gate,
post-focused security, full offline pytest and coverage, Ruff lint, Ruff
format, strict mypy, later module and console doctor/warehouse checks, final
security, coordinator, broker, synthetic child, rehearsal lifecycle, or
synthetic evidence validation. None of those later stages started or may be
reported as passed.

The runner returned the complete available doctor JSON and terminal Windows
PowerShell traceback without a truncation warning. No second run is authorized
or needed to reconstruct output.

## Observed P1 mandatory-entry blocker

Read-only static extraction of the exact reviewed `src/mrie/doctor.py` after
the stop reproduced every Candidate 41 lifecycle/template predicate:

- the active-checkpoint substring was present;
- the separately authorized lifecycle anchor was selected exactly once;
- lifecycle normalization produced exactly 172,166 bytes at SHA-256
  `8EDBFCDA7D39B6F788012F22451CA8F17B47E46E99E395E176C5164B4D8CB9EC`;
- all seven required semantic anchors occurred exactly once;
- both obsolete dynamic labels were absent;
- the active Candidate 41 token occurred exactly once; and
- the actual five Candidate 41 lines exactly matched the expected five-line
  inventory.

The failure came from the separate `CURRENT_CANDIDATE_PHASE_ANCHORS` tuple.
Four required exact contiguous strings are absent from the frozen canonical
phase document:

1. `Candidate 36 is retired and must not be rerun.`
2. `Candidate 37 is rejected, unexecuted, not accepted, and must never be executed.`
3. `Candidate 38 is rejected, unexecuted, not accepted, and must never be executed.`
4. `Candidate 39 is rejected, unexecuted, not accepted, and must never be executed.`

Candidate 36's equivalent historical sentence is split by a newline, while
Candidates 37–39 use different controlling historical wording. The doctor
requires exact raw substrings rather than reconciling those actual canonical
forms. Because `phase.current` combines the lifecycle/template result with
`all(anchor in current_phase_text for anchor in
CURRENT_CANDIDATE_PHASE_ANCHORS)`, every Candidate 41 lifecycle state fails the
mandatory initial doctor despite the new Candidate 41 helper succeeding.

This is at least one P1 mandatory-entry blocker. The attempt ended too early to
establish whether any additional runtime blocker exists; the remainder is
`DATA_INSUFFICIENT`. No P2 or P3 finding is observed by this execution.

## Terminal lifecycle recording limitation

Candidate 41's frozen helper models only pending review,
approved-and-accepted-but-not-authorized, and separately-authorized-before-
execution states. It has no terminal success or failure state. Accurate
canonical governance therefore requires the sole lifecycle line to record this
failed, closed attempt even though the Candidate 41 helper cannot accept that
terminal line. This is recorded as a correction requirement in the same
mandatory-entry governance class; this execution outcome does not assign a
second counted finding without a fresh review.

## Exact preserved failure evidence

The command stopped before creating a Candidate 41 rehearsal root. The
combined boundary remains exactly the same 98 preserved roots and two disjoint
failure aggregates that existed at preflight.

Candidate 33 v1 remains exact:

- 49 roots and 294 files totaling 596,618 bytes;
- exact 64,877-byte ordered compact content manifest; and
- SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.

Candidate 34 v2 remains exact:

- 49 roots and 294 files totaling 622,248 bytes;
- exact 64,877-byte ordered compact content manifest; and
- SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`.

Both aggregates were reconstructed after the failed command. Neither was
deleted, rewritten, moved, merged, reinterpreted, or promoted to successful
evidence. No Candidate 41 `PASS_SYNTHETIC` evidence exists.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 41 file byte counts and SHA-256 identities still
reconstruct the exact 1,175-byte ordered manifest at SHA-256
`98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F`.
Git remained clean at authorization commit
`a4cb0584ef29a65d49335b0360b4dc05d847ae41` immediately after the attempt.
`.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent.

The longstanding ignored `.coverage` file remains 1,277,952 bytes with its
September 8, 2026 write time. This attempt did not reach pytest or coverage and
did not alter it. No Candidate 41 rehearsal root, broker start, terminal
record, or evidence inventory was created.

Because the command stopped inside the synchronous initial doctor/security
stage before the focused gate or any synthetic child path, no Candidate 41
coordinator, broker, pytest, or synthetic child was started. No separate
diagnostic candidate invocation or process query was performed.

## Authority and safety disposition

The command reached only project-local initial security and offline doctor
checks. No network/source, live raw/private, `M:`, dependency/environment
change, elevation/UAC, real firewall/filter/BFE/service/profile/policy-store,
IR-R1, Checkpoint 3C, `IR-A1`, Phase 6–11, brokerage, order, or trade authority
was created or consumed. No such action is evidenced by the attempt.

The Candidate 41-specific one-attempt authority is exercised and closed.

## Final disposition and next boundary

Candidate 41 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. It may not be retried, worked
around, invoked diagnostically, or used as runtime proof.

Any future correction must be a distinct Candidate 42 with separately
authorized bounded offline diagnosis/correction, regression coverage over the
complete `phase.current` predicate and terminal lifecycle recording, exact
freeze, fresh independent exact-byte static review, explicit acceptance, and a
new separate execution decision. This outcome does not authorize Candidate 42
or any other work.
