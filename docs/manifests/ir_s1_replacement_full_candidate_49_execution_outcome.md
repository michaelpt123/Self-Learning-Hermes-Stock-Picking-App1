# IR-S1 Replacement Full Candidate 49 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-03`
**Observed attempt start:** `2026-10-03T09:14:05.897-04:00`
**Outcome recording timestamp:** `2026-10-03T09:28:33-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `e359c71f933add5d9fa8010d6df55f292afbae24`
**Acceptance commit:** `c9ec7c1a5fe32b78ee710b8f5d82efe501f37738`
**Authorization commit:** `f0e9735bc3d9715dff4def01777210517e4330cb`
**Authorization commit tree:** `6701cdbcd3ed2201cfde727b7e717d7d1d472016`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `A0CCD870F999C7C4CD5FB998AFD65B814F169F875EAF4D7789091273A45038A9`
**Command exit code:** `1`
**Runner-reported elapsed time:** `347.7 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 20_PASSED / 48_FAILED / 68_SELECTED`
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
1 after 347.7 seconds. Candidate 49's one attempt is exercised and closed.

## Mandatory preflight

The complete read-only preflight verified:

- the exact project root and authorization commit
  `f0e9735bc3d9715dff4def01777210517e4330cb` at `HEAD`;
- completely clean Git;
- all nine accepted file identities and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line and exact 189,723-byte normalized
  phase template at SHA-256
  `87B4A45DD3333C090F10D83297011A60563F4374120B1142EC5FDE988D6E159D`;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and
  `.pending` residue;
- exact `requirements.lock` at 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- the project-local interpreter at 274,424 bytes and SHA-256
  `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`;
  and
- all three exact preserved failure aggregates as the only 147 boundary roots.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 457; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
48 failed, 20 passed in 236.07s (0:03:56)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The failed selectors are exactly the 48 current
`tests/test_ir_s1_boundary_adversarial.py` entries recorded in pytest's
project-local `lastfailed` cache. Their ordinal LF-joined identity list is
5,791 UTF-8 bytes at SHA-256
`1FCBC1F05AE1F203352A5B1913BF115BF6C2343B198455F752CBD7002E17A598`.
The cache also contains 24 unrelated historical entries and is not itself a
Candidate 49 success artifact.

The failures include all 32 `test_exact_entry_paths_contain_every_rehearsal_scenario`
cases, all eight `test_invariant_specific_broker_failures_are_bounded` cases,
all four parent-death cases, inventory-seal failure, semantic determinism,
create-once replay, and broker derived/reparse-path coverage. The recurring
observable result was `IR-S1 coordinator failed closed`; one parent-death path
also timed out waiting for `child-running-0001.json`.

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

This is at least one P1 mandatory-gate blocker. The common deeper runtime cause
is not established by the available terminal output or preserved records and
remains `DATA_INSUFFICIENT`; Candidate 49 may not be rerun diagnostically.

## Candidate 49 failure evidence

The attempt added exactly one state root:

`ir-s1-test-mutable-backend-replacement-000000000-64cd15dbcc88bc323f8ed56a7bad39ea913ced551193250bafa1828e46ceeb00`

Its exact aggregate identity is:

- 1 root and 10 files totaling 33,608 bytes;
- exact 2,357-byte ordered compact content manifest; and
- SHA-256
  `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0`.

Its `stop-request.json` records:

- `reason = COORDINATOR_FAIL_CLOSED`;
- `failure_diagnostic.stage = ORCHESTRATE_REHEARSAL`;
- `failure_diagnostic.exception_type = System.Management.Automation.RuntimeException`;
- exception prefix `The fake broker did not establish a valid readiness or
  contained terminal state.`; and
- authorization-payload SHA-256
  `64CD15DBCC88BC323F8ED56A7BAD39EA913CED551193250BAFA1828E46CEEB00`.

The root contains no `PASS_SYNTHETIC` claim and no terminal result. Its
`process-temp-cleanup.json` and `synthetic-cleanup.json` record zero active
processes before cleanup, no remaining process temp, no remaining synthetic
destination, and coordinator-owned failure cleanup. This is immutable failure
evidence, not successful synthetic proof.

## Previously preserved failure evidence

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

Candidate 43 remains exact and unchanged:

- 49 roots and 491 files totaling 1,640,880 bytes;
- exact 107,813-byte ordered compact content manifest; and
- SHA-256
  `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA`.

The three earlier aggregates remain disjoint at exactly 147 roots and 1,079
files. Candidate 49's new failure root is separate, bringing the boundary to
148 roots and 1,089 files. None is successful synthetic proof.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 49 files remain exact and reconstruct the accepted
1,175-byte ordered manifest at SHA-256
`A0CCD870F999C7C4CD5FB998AFD65B814F169F875EAF4D7789091273A45038A9`.
Git remained clean at authorization commit
`f0e9735bc3d9715dff4def01777210517e4330cb` immediately after the attempt.
The separately authorized `CURRENT_PHASE.md` remained 189,837 bytes at SHA-256
`8759345F9147942CFF4F80C201A8EE3D2E58138743590D8420AB75F475562B78`.

`.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending` residue
are absent. The longstanding ignored `.coverage` file remains 1,277,952 bytes
at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`
with its September 8 EDT write time; the stopped focused stage did not reach
coverage execution.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 49 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Any next candidate must be newly frozen. A bounded Candidate 50 action may
preserve Candidate 49's exact new failure root and all three prior aggregates,
perform read-only source/evidence diagnosis of the focused-gate failures,
correct only established causes with matching static regressions, rotate the
complete governed lifecycle, repin affected identities and fingerprints, and
perform only static/parse verification before a new freeze. Candidate 50 would
then require fresh independent exact-byte review, explicit acceptance, and a
new separate execution decision. This outcome does not itself authorize that
correction, any diagnostic execution, or any later execution.
