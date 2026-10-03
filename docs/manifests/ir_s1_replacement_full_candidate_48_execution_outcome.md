# IR-S1 Replacement Full Candidate 48 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-03`
**Observed attempt start:** `2026-10-03T07:21-04:00`
**Outcome recording timestamp:** `2026-10-03T07:25:32-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `5e8741021c898a41efc233886e9904fcf97d58b4`
**Acceptance commit:** `9e91e735c56434457330ca19acd28efcd09c92bc`
**Authorization commit:** `5f88f5428e23d517cb823d029fd36ca2d54c58f2`
**Authorization commit tree:** `9178e56ab856b01321a81b2831d76bc947f60def`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `C35049D5D495E8EA3BAE7E6BC644194176CA196882E4884663E79310AB47F776`
**Command exit code:** `1`
**Runner-reported elapsed time:** `96.1 seconds`
**Initial security:** `FAILED`
**Dependency check:** `NOT_STARTED`
**Focused gate:** `NOT_STARTED`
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
1 after 96.1 seconds. Candidate 48's one attempt is exercised and closed.

## Mandatory preflight

The first read-only preserved-aggregate preflight wrapper failed to parse before
Windows PowerShell project code started. It read no evidence, changed nothing,
and did not consume Candidate 48's runtime attempt. The corrected read-only
wrapper then passed.

The complete preflight verified:

- the exact project root and authorization commit at `HEAD`;
- completely clean Git;
- all nine accepted file identities and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line and exact 187,875-byte normalized
  phase template at SHA-256
  `2038B2E3C878191DF28D48F7354D738626DCD771E4A2AF63F7635D3BE3EAE5D3`;
- absence of `.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue;
- exact `requirements.lock` at 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- the project-local interpreter at 274,424 bytes and SHA-256
  `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`;
  and
- all three exact preserved failure aggregates as the only 147 boundary roots.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Initial-security failure and mandatory stop

The exact command entered the initial `security_check.ps1 -RequireClean
-IrS1OfflineVerification` stage and stopped at
`Get-IrS1PreservedFailureStates`, invoked from line 1551. The available output
is:

```text
Get-IrS1PreservedFailureStates : Method invocation failed because [System.String] does not contain a method named 'ToArray'.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:1551 char:31
+     $preservedFailureStates = Get-IrS1PreservedFailureStates `
+                               ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : InvalidOperation: (:) [Get-IrS1PreservedFailureStates], RuntimeException
    + FullyQualifiedErrorId : MethodNotFound,Get-IrS1PreservedFailureStates
```

The exact command exited 1. It stopped before `pip check`, the frozen
68-selector focused gate, post-focused security, full offline pytest and
coverage, Ruff, format, strict mypy, doctor/warehouse checks, coordinator,
broker, synthetic child, rehearsal, or final security. None of those later
stages may be reported as passed.

## Static cause reconciliation

In `scripts/security_check.ps1`, lines 1472–1477 assign the result of an `if`
expression to `$preservedStateNames`. Each branch emits a
`List[string]` into PowerShell's success-output stream. PowerShell enumerates
that list during expression output, so the assignment receives emitted strings
rather than the original list object. Line 1485 then calls:

```powershell
$orderedStateNames = [string[]]$preservedStateNames.ToArray()
```

Member enumeration reaches a `System.String`, which has no `ToArray()` method,
and initial security fails closed. The exact evidence roots themselves are not
defective: an independent read-only reconstruction immediately before and
after the attempt reconciled all three recorded aggregate identities.

This is at least one P1 mandatory-entry blocker. Because the stop preceded all
later gates and candidate behavior, their runtime status remains
`DATA_INSUFFICIENT`. Candidate 48 may not be rerun diagnostically.

## Preserved failure evidence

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

The combined boundary remains exactly 147 roots and 1,079 files. The three
aggregates remain disjoint. None is successful synthetic proof. Candidate 48
created no new state root or runtime evidence.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 48 files remain exact and reconstruct the accepted
1,175-byte ordered manifest at SHA-256
`C35049D5D495E8EA3BAE7E6BC644194176CA196882E4884663E79310AB47F776`.
Git remained clean at authorization commit
`5f88f5428e23d517cb823d029fd36ca2d54c58f2` immediately after the attempt.
`.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent. The
longstanding ignored `.coverage` file remains 1,277,952 bytes; the stopped
initial-security stage did not reach coverage execution.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 48 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Any next candidate must be newly frozen. A bounded Candidate 49 correction may
preserve the selected `List[string]` object across the branch assignment,
retain exact ordinal sorting and manifest construction, add a matching static
regression, preserve all three exact aggregates, rotate the complete governed
lifecycle, repin affected identities and fingerprints, and perform only
static/parse verification before a new freeze. Candidate 49 would then require
fresh independent exact-byte review, explicit acceptance, and a new separate
execution decision. This outcome does not itself authorize that correction or
any later execution.
