# IR-S1 Replacement Full Candidate 33 — Bounded Offline Execution Outcome

**Attempt date:** `2026-09-26`
**Outcome recording timestamp:** `2026-09-26T16:55:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `b52bb02406d579e74da2c7594d5bea9a1ab0d282`
**Acceptance commit:** `3d8f972b68e3ae35067858b707b152e5324b7a26`
**Authorization commit:** `f1c2e90f464233c9f8d116b96ea37de0052d606e`
**Authorization commit tree:** `86708fb588d6311ba00436c6c4b38498739bc1b9`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `FD8653C7B783B0C1670E7C43F5C72CF8B9AD225A7259173C81304768BAD0B16A`
**Command exit code:** `1`
**Runner-reported elapsed time:** `373.2 seconds`
**Focused-gate result:** `19 passed / 49 failed / 68 selected`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

The one authorized command ran once from the clean authorization commit and
authorized project root:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, alternate command, direct entry invocation, or retry was added. An initial
read-only preflight stopped before execution when the recorder supplied an
incorrect expansion of the new short authorization-commit ID. No Windows
PowerShell or project code started during that stopped preflight, so the attempt
remained unused. A corrected preflight then passed at
`2026-09-26T16:44:46.340-04:00` with exact root, `HEAD`, parent, clean Git, all
nine identities, the ordered manifest, absent runtime residue, present project
interpreter, unchanged tracked dependency files, and no Tier 1 authority. The
exact command then started once.

## Gate progression and mandatory stop

The command produced the following confirmed progression:

1. the initial security and secret check passed;
2. it reported 413 tracked files and clear Git-history signatures;
3. `pip check` reported no broken requirements;
4. the exact 68-selector focused synthetic/adversarial pre-gate ran;
5. the focused gate completed `19 passed / 49 failed` in `247.66 seconds`; and
6. `scripts/check.ps1:161` threw the required fail-closed error, producing
   command exit code 1.

The stop occurred before the post-focused security check, full offline pytest
and coverage gate, Ruff lint, Ruff format check, strict mypy, later module and
console doctor/warehouse checks, final security check, or accepted synthetic
evidence validation. None of those later stages may be reported as passed.

The tool runner reported 1,484 output lines but the displayed transcript contains
an inserted `…10662 tokens truncated…` boundary. The omitted bytes are not
available and are not reconstructed. The available beginning, failure summary,
and ending traceback/stop output are preserved by the execution transcript; no
second run may be used to recover the missing display segment.

## Observed mandatory-gate failures

The failure summary contains 49 exact failed selectors:

- one synthetic security regression,
  `test_ir_s1_security_transports_quoted_multiline_python_via_stdin`, received a
  Windows PowerShell CLIXML error stream rather than the frozen exact raw stderr
  sequence when exercising the nonzero doctor-result block; and
- 48 adversarial entry-path selectors failed because every coordinator invocation
  exited 1 with `IR-S1 coordinator failure cleanup remained conservative` and
  `IR-S1 coordinator failed closed`, or because the expected bounded evidence
  was consequently absent.

The adversarial failures include the success and scenario matrix, invariant-
specific bounded failures, inventory-seal failure, all four parent-death cases,
determinism, replay, and broker-path tests. The frozen pre-gate therefore cannot
pass and Candidate 33 has no runtime approval.

This outcome establishes at least two P1-class gate blockers: the mandatory
doctor-stderr transport regression and the universal coordinator startup
failure that prevents even the success scenario from reaching the broker.
Complete root-cause and severity enumeration was not authorized or performed;
additional causes remain `DATA_INSUFFICIENT`.

## Exact project-local failure evidence

The attempt created `reports/ir-s1-boundary` and left material failure evidence
that must be preserved. Read-only reconciliation found:

- 49 top-level rehearsal roots;
- 98 directories in total;
- 294 files totaling 596,618 bytes;
- exactly six files in each rehearsal root:
  `state-root-reservation.json`, `terminal-slot-claim.json`,
  `stop-slot-claim.json`, `record-contracts.json`, `stop-request.json`, and
  `process-temp-cleanup.json`;
- exactly one empty `synthetic-destination` directory in each root;
- all 49 `stop-request.json` records state `COORDINATOR_FAIL_CLOSED`;
- all 49 cleanup records state zero active processes before cleanup,
  `process_temp_remaining: false`, and writer
  `COORDINATOR_AFTER_FAILURE`; and
- no `authorization.json`, `candidate-identities.json`, `request.json`,
  `broker-started.json`, `failure.json`, `terminal.json`,
  `evidence-inventory.json`, `rehearsal-output-manifest.json`, or
  `PASS_SYNTHETIC` evidence exists.

The 294 files, ordered by ordinal forward-slash relative path and serialized as
compact JSON objects with keys `path`, `bytes`, and `sha256`, reconstruct to
64,877 UTF-8 bytes at SHA-256
`767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.
Their filesystem write-time range is
`2026-09-26T20:48:38.1248104Z` through
`2026-09-26T20:51:10.1438548Z`. This content-address binds the preserved
project-local residue; it does not promote the incomplete roots to successful
synthetic evidence.

The durable sequence proves a common failure after state-root and record-
contract publication but before successful authorization publication and broker
startup. The exact thrown exception was suppressed by the coordinator's
fail-closed catch and is absent from the preserved records; the narrower causal
statement remains `DATA_INSUFFICIENT` and must not be reconstructed from
speculation.

## Post-attempt identity and process reconciliation

All nine accepted Candidate 33 file byte counts and SHA-256 identities still
match the accepted commit and exact ordered manifest. Git remained clean at the
authorization commit. `.mrie-coverage-check.json` and
`.mrie-ir-s1-focused-*` residue are absent. The mutable pytest cache records the
49 failed Candidate 33 selectors alongside older unrelated entries and is not
promoted to immutable evidence.

A narrow point-in-time read-only process query found no surviving coordinator,
broker, synthetic-sleep, or exact `ir-s1-test-*` command-line indicator. The 49
cleanup records independently report zero active processes. This supports the
bounded no-survivor conclusion for the recorded attempt; exhaustive historical
process proof remains `DATA_INSUFFICIENT`.

The material `reports/ir-s1-boundary` failure evidence was not deleted or
rewritten. It is not successful runtime evidence and must not be presented as
`PASS_SYNTHETIC`.

## Authority and safety disposition

The command reached only the project-local offline security/dependency checks,
focused tests, and fake rehearsal entry paths. The broker did not start in any
of the 49 preserved roots. No offline success, runtime approval, real-host proof,
IR-R1 eligibility, or IR-S1 closure exists.

No network/source, live raw/private, `M:`, dependency/environment change,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store, IR-R1,
Checkpoint 3C, `IR-A1`, Phase 6–11, brokerage, order, or trade authority was
created or consumed. No such action is evidenced by the attempt. The Candidate
33-specific one-attempt authority is exercised and closed.

## Final disposition and next boundary

Candidate 33 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. It may not be retried, worked
around, invoked diagnostically, or used as runtime proof.

Any future correction must be a distinct Candidate 34 with separately
authorized bounded offline diagnosis/correction, regression coverage, exact
freeze, fresh independent exact-byte static review, explicit acceptance, and a
new separate execution decision. This outcome does not itself authorize that
work.
