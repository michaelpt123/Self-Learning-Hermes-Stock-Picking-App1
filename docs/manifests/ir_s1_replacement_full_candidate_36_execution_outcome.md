# IR-S1 Replacement Full Candidate 36 — Bounded Offline Execution Outcome

**Attempt date:** `2026-09-28`
**Originally claimed outcome recording timestamp (superseded):** `2026-09-28T07:47:00-04:00`
**Authoritative first-recorded Git timestamp:** `2026-09-28T07:43:13-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `f887cd02ee78cdc5483de515d36010fd3661629d`
**Acceptance commit:** `afc1d405c0061ae4795024a58bd736ae24fd9e8b`
**Authorization commit:** `6022ee9ff2c50080098862b8b5240d81d857afcd`
**Authorization commit tree:** `813f55cd17b2fd6cad014b56b1016b322ccac996`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `376A449074469864495B8DB5A385DA25C8AFF329147BD8EE9A378986FA0A8C48`
**Command exit code:** `1`
**Runner-reported elapsed time:** `120.5 seconds`
**Focused-gate result:** `NOT_STARTED`
**Observed severity:** `AT_LEAST_ONE_P1 / ZERO_OBSERVED_P2 / ZERO_OBSERVED_P3 / REMAINDER_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Chronology amendment

The original outcome header claimed `2026-09-28T07:47:00-04:00`, but the first
Git commit containing this record,
`8197a468e0cdf1e38f29693b2138c4d0e8fcf48a`, has both author and committer
timestamp `2026-09-28T07:43:13-04:00`. The later claimed time is therefore not a
valid recording timestamp and is preserved above only as superseded historical
text. The exact first-containing Git timestamp controls. This amendment changes
no command, output, finding, failure-evidence identity, authority disposition,
or retired/never-rerun boundary.

## Exact authorized command

The one authorized command ran once from the clean authorization commit and
authorized project root:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, alternate command, direct entry invocation, or retry was added.

An initial read-only preflight stopped before execution because the recorder
added a stricter `.coverage*` absence check that the exact authorization did not
require. It found the longstanding ignored `.coverage` file last written on
September 8, 2026. No Windows PowerShell or project code started during that
stopped preflight, so the attempt remained unused. Nothing was deleted, changed,
or repaired. The corrected preflight enforced the authorization's actual
`.mrie-coverage-check.json` residue condition and passed with exact root,
authorization `HEAD`, clean Git, all nine accepted identities, the 1,175-byte
ordered manifest, both exact preserved failure-evidence aggregates, unchanged
tracked dependency files, the project interpreter, and no Tier 1 authority.
The exact command then started once.

## Gate progression and mandatory stop

The command entered the initial `scripts/security_check.ps1 -RequireClean
-IrS1OfflineVerification` stage at `scripts/check.ps1:279-283`. The security
script invoked the offline doctor. The doctor returned `overall_status: FAIL`
with 31 `PASS`, zero `WARN`, one `FAIL`, and four `INFO` checks.

The only failed doctor identifier was `phase.current`. Its explanation stated
that `docs/CURRENT_PHASE.md` did not preserve the required Candidate 36
offline/unexecuted/pending-review/not-accepted/not-executable governance
anchors. `scripts/security_check.ps1:5014` then threw `Doctor failed during
security verification`, and the exact command exited 1 after 120.5 seconds.

The stop occurred before `pip check`, the exact 68-selector focused gate,
post-focused security, full offline pytest and coverage, Ruff lint, Ruff format,
strict mypy, later module and console doctor/warehouse checks, final security,
or synthetic evidence validation. None of those later stages started or may be
reported as passed.

The tool runner returned the complete available doctor JSON and terminal
PowerShell traceback without a truncation warning. No second run is authorized
or needed to reconstruct output.

## Observed P1 blocker

Candidate 36's frozen doctor contract still requires the exact pre-review
anchor:

> Candidate 36 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.

The corresponding `CURRENT_CANDIDATE_STATUS` also hard-codes
`PENDING_FRESH_INDEPENDENT_REVIEW / NOT_ACCEPTED / NOT_EXECUTABLE`.

The governed workflow necessarily superseded those statements before execution:
Candidate 36 first received fresh exact-byte approval, then explicit acceptance,
then a separate one-attempt execution authorization committed as `HEAD`. The
doctor therefore rejects the exact governance transition that its own execution
precondition requires. Static source inspection after the stop confirms the
stale anchor in `src/mrie/doctor.py` and matching assertions in
`tests/test_cli.py` and `tests/test_doctor.py`.

This is a P1 mandatory-entry blocker because every correctly recorded Candidate
36 execution reaches initial security with the accepted/authorized governance
state and must fail before the focused gate. The attempt ended too early to
establish whether any additional runtime blocker exists; the remainder is
`DATA_INSUFFICIENT`. No P2 or P3 finding is observed by this execution.

## Exact preserved failure evidence

The command stopped before creating a Candidate 36 rehearsal root. The combined
boundary remains exactly the same 98 preserved roots and two disjoint failure
aggregates that existed at preflight.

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

Both aggregates were independently reconstructed after the failed command.
Neither was deleted, rewritten, moved, merged, reinterpreted, or promoted to
successful evidence. No Candidate 36 `PASS_SYNTHETIC` evidence exists.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 36 file byte counts and SHA-256 identities still
reconstruct the exact 1,175-byte ordered manifest at SHA-256
`376A449074469864495B8DB5A385DA25C8AFF329147BD8EE9A378986FA0A8C48`.
Git remained clean at authorization commit
`6022ee9ff2c50080098862b8b5240d81d857afcd` immediately after the attempt.
`.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent.

The longstanding ignored `.coverage` file remains 1,277,952 bytes with its
September 8, 2026 write time; this attempt did not reach pytest or coverage and
did not alter it. No Candidate 36 rehearsal root, broker start, terminal record,
or evidence inventory was created.

Because the command stopped inside the synchronous initial doctor/security
stage before the focused gate or any synthetic child path, no Candidate 36
coordinator, broker, pytest, or synthetic child was started. No separate
diagnostic candidate invocation or process query was performed.

## Authority and safety disposition

The command reached only project-local initial security and offline doctor
checks. No network/source, live raw/private, `M:`, dependency/environment
change, elevation/UAC, real firewall/filter/BFE/service/profile/policy-store,
IR-R1, Checkpoint 3C, `IR-A1`, Phase 6–11, brokerage, order, or trade authority
was created or consumed. No such action is evidenced by the attempt.

The Candidate 36-specific one-attempt authority is exercised and closed.

## Final disposition and next boundary

Candidate 36 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. It may not be retried, worked
around, invoked diagnostically, or used as runtime proof.

Any future correction must be a distinct Candidate 37 with separately
authorized bounded offline diagnosis/correction, regression coverage that
proves the doctor accepts the required post-review acceptance and authorization
state without weakening historical disposition anchors, exact freeze, fresh
independent exact-byte static review, explicit acceptance, and a new separate
execution decision. This outcome does not authorize Candidate 37 or any other
work.
