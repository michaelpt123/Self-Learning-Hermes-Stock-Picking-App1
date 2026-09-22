# IR-S1 Replacement Full Candidate 16 — Execution Outcome

**Attempt date:** `2026-09-22`
**Attempt start:** approximately `2026-09-22T16:06-04:00`
**Observed duration:** approximately `209 seconds`
**Outcome recording timestamp:** `2026-09-22T16:15:57-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `71c8dc4c2eb82a169cfa4b2c8f3acf5bed5809eb`
**Review-evidence commit:** `b5cfe3d092c68f9c9cc03fe00348dfdc8b608377`
**Acceptance commit:** `ab333eedcc660725debe0204a156ff4dd1196030`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`
**Attempt result:** `EXIT_1 / PRE_SECURITY_PASS / PIP_CHECK_PASS / FOCUSED_PRE_GATE_51_FAILED_14_PASSED / PRE_POST_SECURITY / PRE_COMPLETE_GATE`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact accepted command

After the acceptance record was committed and the exact nine identities, clean
worktree, and absent governed residue were revalidated, the following accepted
command was run once:

`powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`

No alternate command, workaround, retry, or second Candidate 16 execution was
used.

## Exact observed result

The command exited 1 after approximately 209 seconds. The initial IR-S1 security
and secret check passed, reporting 369 tracked files and clear Git-history
signatures. `pip check` then passed with `No broken requirements found.`

The command next ran the exact 65-selector focused pre-gate. Pytest returned:

```text
51 failed, 14 passed in 87.25s (0:01:27)
IR-S1 synthetic rehearsal or adversarial pre-gate failed.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:171 char:13
```

The repeated entry-path failure was:

```text
The variable '$args' cannot be retrieved because it has not been set.
FullyQualifiedErrorId : VariableIsUndefined,invoke_ir_r1_offline_verification.ps1
```

Both frozen PowerShell entry scripts enable strict mode and then read
`$args.Count`: the coordinator at
`scripts/invoke_ir_r1_offline_verification.ps1:66` and the broker at
`scripts/ir_r1_no_egress_broker.ps1:15`. Under the exact no-extra-argument entry
used by the focused tests, the coordinator's read failed before state construction
or a rehearsal lifecycle could begin. The coordinator failures propagated across
the scenario, invariant, capacity, parent-death, determinism, replay, and request-
path cases that require the exact entry path.

The focused suite also exposed two frozen contract failures:

1. `test_command_deadline_policy_has_no_optional_or_scenario_only_path` requires
   the literal `$capacityFixtureSamplesPerCommand = 200` in the combined
   coordinator/broker source. Candidate 16 instead uses
   `$capacityMaximumSamplesPerCommand = 200` and maps that value into the fixture
   record, so the exact source assertion failed.
2. `test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state`
   expected the scripts' custom `Unexpected positional arguments are prohibited.`
   message. Windows PowerShell rejected the extra positional argument during
   parameter binding before the script body could reach the `$args` guard, and
   returned `PositionalParameterNotFound` instead.

These are execution findings. Candidate 16's prior static approval and explicit
acceptance remain historical facts but do not provide runtime approval.

## Stop point and non-evidence boundary

The failure at `scripts/check.ps1:171` was after the initial security pass and
`pip check`, during the focused pre-gate, and before:

- the required exact `65 passed` focused-gate result;
- the post-focused security and clean-state pass at `check.ps1:180`;
- full pytest or creation of `.mrie-coverage-check.json`;
- the 90% statement and branch coverage gates;
- Ruff lint, Ruff format, or mypy;
- module or console version/help/warehouse/doctor completion; or
- any accepted evidence-capture result or `PASS_SYNTHETIC` result.

No coordinator invocation passed the strict-mode entry guard, so no successful
coordinator/broker rehearsal lifecycle, fake-policy lifecycle, synthetic-child
lifecycle, deterministic repeat, adversarial terminal proof, or accepted cleanup
and evidence-capture sequence exists for Candidate 16.

## Post-failure reconciliation

Immediately after the failed command and bounded reconciliation:

- HEAD remained acceptance commit
  `ab333eedcc660725debe0204a156ff4dd1196030`;
- Git remained clean;
- all nine Candidate 16 byte counts and SHA-256 identities were unchanged;
- the ordered compact manifest remained 1,174 bytes at SHA-256
  `2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`;
- `.mrie-coverage-check.json` was absent;
- the run-created `reports/ir-s1-boundary` directory contained zero files and zero
  child directories; and
- that verified-empty project-local synthetic residue directory was removed,
  restoring the governed residue path to absent.

The pre-existing ignored `.coverage` file retained its September 8, 2026 creation
and last-write timestamps and was not modified by this attempt.

No network/source access, DNS/socket/HTTP activity, live raw/private access, `M:`
access, dependency or persistent environment change, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1 action, later-phase
action, or Tier 1 authority creation or consumption occurred.

## Controlling disposition

Candidate 16 is retired from execution and must not be rerun. Candidates 9, 10,
and 14 remain separately retired and also must not be rerun. Candidates 11 through
13 and Candidate 15 remain rejected and must never be executed. No Candidate 9
through Candidate 16 has synthetic runtime proof.

Any Candidate 17 proposal requires new explicit user direction and must remain an
offline correction. At minimum it must correct zero-extra-argument handling under
strict mode in both PowerShell entry scripts; make the extra-positional-argument
contract reachable and deterministic before state construction; reconcile the
capacity-fixture source contract with production; add execution-faithful
regressions for both entry paths and both argument cases; preserve every security,
containment, cleanup, and no-network contract; repin every changed byte; form a new
exact freeze; receive fresh independent exact-byte static review; and receive new
explicit user acceptance before any execution. No Candidate 17 correction or
execution is authorized by this outcome record.
