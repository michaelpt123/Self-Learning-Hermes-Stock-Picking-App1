# IR-S1 Replacement Full Candidate 9 — Offline Gate Execution Outcome

**Execution date:** `2026-09-21`
**Outcome recording timestamp:** `2026-09-21T09:08:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `c6b9a6ad61bd9e9e5226635b7b085e14d280da8e`
**Acceptance/governance commit:** `9770205b6e25acd48ac5f55f5b07361d2e0529cc`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`
**Attempted command:** `powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`
**Outcome:** `FAILED_PRE_REHEARSAL_SECURITY_CHECK / NO_SYNTHETIC_LIFECYCLE_EXECUTED / CORRECTION_REQUIRED`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority status:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Attempt sequence

The first invocation used the default sandbox runner. Windows refused to create the
runner child process with `CreateProcessAsUserW failed: 5 (Access is denied.)`. That
failure occurred before PowerShell or any project code started and is not Candidate
9 runtime evidence.

The same exact accepted command was then launched once through the approved
non-elevated host runner. It ran for approximately 93 seconds and exited with code
1 during the first security check. The complete returned error was:

```text
ConvertTo-CanonicalBytes : The variable '$utf8' cannot be retrieved because it has not been set.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:735 char:18
+         $bytes = ConvertTo-CanonicalBytes -Value $knownAnswer.Value
+                  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : InvalidOperation: (utf8:String) [ConvertTo-CanonicalBytes], RuntimeException
    + FullyQualifiedErrorId : VariableIsUndefined,ConvertTo-CanonicalBytes
```

No retry of the accepted Candidate 9 bytes occurred.

## Root cause and execution boundary reached

`scripts/check.ps1 -IrS1OfflineVerification` first calls
`scripts/security_check.ps1 -RequireClean -IrS1OfflineVerification`. The security
script loaded its in-memory path-guard type and acquired read guards over the
project root, virtual environment, source, scripts, and tests. It then called
`Assert-IrS1CanonicalJsonKnownAnswers` before `Test-IrS1EntryContracts`, the
IR-S1 clean-state check, `pip check`, any focused pytest lifecycle, any full pytest
run, doctor, Ruff, mypy, or final security check.

`ConvertTo-CanonicalBytes` at security-script lines 671–674 calls
`$utf8.GetBytes(...)`. Candidate 9 contains no assignment that initializes `$utf8`;
the only `$utf8` reference in the entire security script is that call. Strict mode
therefore raised `VariableIsUndefined` when the first canonical known-answer vector
reached line 735.

This is a real accepted-candidate execution defect. The prior static
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` record remains historically accurate as a
static-review outcome, but it does not provide runtime approval and cannot override
this failure.

## Reconciled residue and unchanged identities

After the stop:

- Git status was clean;
- `reports/ir-s1-boundary` was absent and contained no rehearsal state root;
- `.mrie-coverage-check.json` was absent;
- no coordinator or broker rehearsal lifecycle ran;
- no `PASS_SYNTHETIC` result or synthetic evidence bundle was produced; and
- all nine Candidate 9 byte counts and SHA-256 identities still matched the accepted
  1,174-byte ordered bundle digest.

No network/source access, DNS/socket/HTTP action, real firewall/filter/BFE/service/
profile/policy-store access or mutation, elevation or UAC, live raw/private access,
`M:` access, dependency/environment change, IR-R1 artifact, or Tier 1 action
occurred. No authority was consumed.

## Required correction path

Candidate 9 must not be rerun. A distinct Candidate 10 may proceed only as
project-local offline correction under the active checkpoint. At minimum it must:

1. initialize the strict UTF-8 encoder in `scripts/security_check.ps1` before any
   canonical-byte helper can use it;
2. add a regression that proves initialization occurs before the canonical
   known-answer path under strict mode;
3. update every exact security-script byte-count and SHA-256 pin affected by the
   correction without weakening any existing contract;
4. run only non-lifecycle static/parse checks needed to form a new exact freeze;
5. obtain fresh independent exact-byte static review of that new freeze; and
6. obtain a new explicit user acceptance before any Candidate 10 synthetic execution.

No correction may relabel Candidate 9 as passed or treat this stopped attempt as
synthetic proof.
