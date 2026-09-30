# IR-S1 Replacement Full Candidate 43 — Bounded Offline Execution Outcome

**Attempt date:** `2026-09-30`
**Outcome recording timestamp:** `2026-09-30T18:30:46-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `04b46c5df056edf50095b460c57d514ba20c12cd`
**Acceptance commit:** `9f67b99126adcf63a0e1af860a4f796ee3d2ee04`
**Authorization commit:** `94c946c5c48bc4d74831c8f660ec1df8b69c684d`
**Authorization commit tree:** `3281f46d274ff020c600f5c80d5d5095bcb0f0d4`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `FBD311E81B023FA0EFED96ED19FE139759B562C289B768ABE7A6B0FC13D90BF9`
**Command exit code:** `1`
**Runner-reported elapsed time:** `437.6 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `19 passed / 49 failed / 68 selected` in `305.71 seconds`
**Observed severity:** `AT_LEAST_ONE_P1 / ZERO_OBSERVED_P2 / ZERO_OBSERVED_P3 / REMAINDER_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

After the mandatory preflight passed, the following exact command ran once
from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, alternate
command, direct entry invocation, or retry was added. The exact command exited
1 after 437.6 seconds. Candidate 43's one attempt is exercised and closed.

## Mandatory preflight

The first read-only preflight stopped before Windows PowerShell or project code
started because the recorder's aggregate byte-sum expression returned an empty
value. Both reconstructed preserved-manifest hashes already matched, and no
file, environment component, or project behavior changed. This was a pre-start
recorder defect, so Candidate 43's runtime attempt remained unused.

The corrected read-only preflight then passed and verified:

- the exact project root and authorization commit at `HEAD`;
- completely clean Git;
- all nine accepted file identities and Git-blob/worktree equality;
- the exact 1,175-byte ordered manifest and its accepted SHA-256;
- the separately authorized lifecycle line and exact 176,120-byte normalized
  phase template at SHA-256
  `4124CE70AC963824ECF3F5F5D253D6ECEA7B765F599C41933A5EDA862AB157A2`;
- absence of `.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue;
- exact `requirements.lock` at 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- the project-local interpreter at 274,424 bytes and SHA-256
  `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`;
  and
- both exact preserved 49-root failure aggregates as the only 98 boundary
  roots before execution.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Gate progression and mandatory stop

The exact command produced the following confirmed progression:

1. initial security and secret checks passed;
2. the security stage reported 441 tracked files and clear Git-history
   signatures;
3. `pip check` reported no broken requirements;
4. the exact 68-selector focused synthetic/adversarial pre-gate ran; and
5. the focused gate completed `19 passed / 49 failed` in 305.71 seconds.

`scripts/check.ps1:161` then threw the required fail-closed error, and the exact
command exited 1. The stop occurred before post-focused security, full offline
pytest and coverage, Ruff lint, Ruff format, strict mypy, later module and
console doctor/warehouse checks, final security, or accepted rehearsal-evidence
validation. None of those later stages may be reported as passed.

The runner reported 1,248 output lines but returned a truncated display. The
available beginning, failure details, summary, ending traceback, exit code, and
duration are preserved by the execution transcript. The omitted display
segment is unavailable and must not be reconstructed through a rerun.

## Observed mandatory-gate failures

One focused selector failed before invoking a rehearsal:

- `test_ir_s1_security_initializes_strict_utf8_before_canonical_use` found that
  its required source ordering was false. The assertion required the known-
  answer evaluation to precede the first preserved-manifest byte-use match, but
  the reported positions were `206802 < 62603`, which is false.

The other 48 failed pytest selectors exercised exact coordinator entry paths or
their adversarial contracts. Every affected coordinator invocation returned
exit code 1 and stderr `IR-S1 coordinator failed closed.` The resulting 49
Candidate 43 state roots all recorded one exact diagnostic shape:

- schema: `mrie.ir_s1_coordinator_failure_diagnostic.v1`;
- stage: `ORCHESTRATE_REHEARSAL`;
- exception type: `System.Management.Automation.RuntimeException`;
- signed HRESULT: `-2146233087`;
- message prefix: `The fake broker did not establish a valid readiness or contained terminal state.`;
- complete-message SHA-256:
  `DD8E5497F2F33F5FF7474D3C076324B457D8C87753AE1F70C2FBE38A63E56C4C`;
  and
- truncation: `false`.

The available output and evidence establish a shared fake-broker readiness
failure but do not establish its deeper cause. That remainder is
`DATA_INSUFFICIENT`; Candidate 43 may not be rerun diagnostically.

## Exact Candidate 43 failure evidence

The focused gate created one distinct Candidate 43 failure aggregate under
`reports/ir-s1-boundary`:

- 49 roots;
- 491 top-level JSON files totaling 1,640,880 bytes;
- exact 107,813-byte ordered compact content manifest; and
- manifest SHA-256
  `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA`.

The manifest orders roots and file names ordinally and serializes compact JSON
objects with keys `path`, `bytes`, and `sha256`. Forty-eight roots contain the
same ten file names:

- `authorization.json`;
- `candidate-identities.json`;
- `process-temp-cleanup.json`;
- `record-contracts.json`;
- `request.json`;
- `state-root-reservation.json`;
- `stop-request.json`;
- `stop-slot-claim.json`;
- `synthetic-cleanup.json`; and
- `terminal-slot-claim.json`.

The `stale_state` root contains those ten files plus
`unexpected-state.json`. All 49 roots have no remaining child directory. All
49 `process-temp-cleanup.json` records state zero active processes before
cleanup, `process_temp_remaining: false`, and writer
`COORDINATOR_AFTER_FAILURE`. All 49 `synthetic-cleanup.json` records state zero
active processes before cleanup, `synthetic_destination_remaining: false`,
`coordinator_preinventory_writes_closed: true`, and the same cleanup writer.

No Candidate 43 `broker-started.json`, `failure.json`, `terminal.json`,
`evidence-inventory.json`, `rehearsal-output-manifest.json`, or
`PASS_SYNTHETIC` evidence exists. Read-only process reconciliation found no
surviving Candidate 43 PowerShell or Python process.

## Preserved earlier failure evidence

Candidate 33 v1 remains exact and unchanged:

- 49 roots and 294 files totaling 596,618 bytes;
- exact 64,877-byte ordered compact content manifest; and
- SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.

Candidate 34 v2 remains exact and unchanged:

- 49 roots and 294 files totaling 622,248 bytes;
- exact 64,877-byte ordered compact content manifest; and
- SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`.

The combined boundary after Candidate 43 contains 147 roots and 1,079 files.
The three aggregates remain disjoint. None is successful synthetic proof.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 43 files remain exact and reconstruct the accepted
1,175-byte ordered manifest at SHA-256
`FBD311E81B023FA0EFED96ED19FE139759B562C289B768ABE7A6B0FC13D90BF9`.
Git remained clean at authorization commit
`94c946c5c48bc4d74831c8f660ec1df8b69c684d` immediately after the attempt.
`.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent. The
longstanding ignored `.coverage` file remains 1,277,952 bytes and was not
reached by this stopped focused gate.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 43 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Any next candidate must be a newly frozen exact implementation. Before a new
freeze, bounded static diagnosis must determine the exact cause of the shared
fake-broker readiness failure and correct the strict-UTF-8 ordering regression
without modifying or deleting any of the three preserved failure aggregates.
The corrected candidate then requires static verification, a new exact
manifest, fresh independent exact-byte review, explicit acceptance, and a new
separate execution decision. This outcome does not authorize that correction
or any later execution.
