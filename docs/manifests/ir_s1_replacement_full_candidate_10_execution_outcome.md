# IR-S1 Replacement Full Candidate 10 — Execution Outcome

**Attempt date:** `2026-09-21`
**Attempt start:** approximately `2026-09-21T16:56-04:00`
**Outcome recording timestamp:** `2026-09-21T17:01:13-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `5647d55865c27d8ad3ca10c5c8061ede821e353e`
**Review-evidence commit:** `0a4ec0872e07395835cddac1b4c2f09001e00b26`
**Acceptance commit:** `a31e896ed3258773f4bde8f4813f590bdc923b58`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`
**Attempt result:** `EXIT_1 / FIRST_SECURITY_CHECK / PRE_ENTRY_CONTRACT / PRE_REHEARSAL`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact accepted command

After the acceptance record was committed and the exact nine identities, clean
worktree, and absent residue were revalidated, the following accepted command was
run once:

`powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`

No alternate command, workaround, or retry was used.

## Exact failure

The command exited 1 after 89.2 seconds with:

```text
IR-S1 canonical JSON known-answer identity is invalid.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:742 char:13
+         ) { throw "IR-S1 canonical JSON known-answer identity is inva ...
+             ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : OperationStopped: (IR-S1 canonical...ity is invalid.:String) [], RuntimeException
    + FullyQualifiedErrorId : IR-S1 canonical JSON known-answer identity is invalid.
```

Candidate 10's strict UTF-8 initialization allowed the first security check to pass
the former Candidate 9 undefined-variable failure and enter canonical known-answer
evaluation. The loop's first known-answer vector then failed its combined length,
hex, or SHA-256 identity assertion at `scripts/security_check.ps1:738–742`.

The generic assertion does not identify which of those three comparisons differed
or expose the observed bytes. Static source inspection alone did not establish that
subcondition. No diagnostic execution, extracted-function execution, candidate
edit, or retry was authorized or performed.

## Stop point and non-evidence boundary

The failure occurred during `Assert-IrS1CanonicalJsonKnownAnswers`, called at
`scripts/security_check.ps1:3699`, before:

- `Test-IrS1EntryContracts`;
- `Test-IrS1CleanState`;
- `pip check`;
- the 62 focused tests;
- full pytest or coverage;
- either doctor invocation;
- Ruff, Ruff format, or mypy;
- coordinator or broker entry;
- fake-backend creation or mutation;
- synthetic-child or Job Object lifecycle; or
- any success, repeat, adversarial, cleanup, or evidence-capture rehearsal.

Candidate 10 therefore has no runtime approval, no `PASS_SYNTHETIC` result, and no
synthetic evidence. Its earlier static approval and explicit acceptance remain
historical facts only and must not be represented as runtime proof.

## Post-failure reconciliation

Immediately after the failure:

- HEAD remained acceptance commit
  `a31e896ed3258773f4bde8f4813f590bdc923b58`;
- Git was clean;
- all nine Candidate 10 byte counts and SHA-256 identities were unchanged;
- the ordered compact manifest remained 1,174 bytes at SHA-256
  `7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`;
- `reports/ir-s1-boundary` was absent; and
- `.mrie-coverage-check.json` was absent.

No network/source access, DNS/socket/HTTP activity, live raw/private access, `M:`
access, environment or dependency change, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1 action, later-phase
action, or Tier 1 authority creation or consumption occurred.

## Controlling disposition

Candidate 10 is retired from execution and must not be rerun. Candidate 9 remains
separately retired and also must not be rerun. Neither candidate has synthetic
runtime proof.

Any Candidate 11 proposal requires a new explicit user direction and must remain an
offline correction. At minimum it must identify the exact failing known-answer
subcondition without weakening the known answers, correct the root cause, add a
regression that would have failed Candidate 10, update every affected exact pin,
form a distinct exact freeze, receive fresh independent exact-byte static review,
and receive new explicit user acceptance before any execution. No such correction
or execution is authorized by this outcome record.
