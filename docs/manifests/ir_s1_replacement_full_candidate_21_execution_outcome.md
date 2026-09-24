# IR-S1 Replacement Full Candidate 21 — Execution Outcome

**Attempt date:** `2026-09-23`
**Attempt start:** approximately `2026-09-23T21:54-04:00`
**Observed duration:** approximately `224.5 seconds`
**Outcome recording timestamp:** `2026-09-23T22:02:02-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `773a033a874152882619bdb71d5aaca66bb11db9`
**Review-evidence commit:** `42c354a47fa1099b1c518aaed79652719e0c90af`
**Acceptance commit:** `5537e47142c34051b8613c55ce0d22f115295ea6`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`
**Attempt result:** `EXIT_1 / PRE_SECURITY_PASS / PIP_CHECK_PASS / FOCUSED_PRE_GATE_NATIVE_STDERR_TERMINATION / PRE_POST_SECURITY / PRE_COMPLETE_GATE`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact accepted command

After acceptance commit `5537e47142c34051b8613c55ce0d22f115295ea6`
was confirmed as HEAD, Git was confirmed clean, all nine accepted identities and
the 1,174-byte ordered-manifest digest were revalidated, and both governed
residue paths were confirmed absent, the following accepted command was run
once:

`powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`

No alternate command, retry, or second Candidate 21 execution was used.

## Exact observed result

The command exited 1 after approximately 224.5 seconds. The initial IR-S1
security and secret check passed and reported:

```text
MRIE security and secret checks passed.
Tracked files: 381; Git history signatures: clear.
```

The dependency-integrity check also passed:

```text
No broken requirements found.
```

The command then entered the exact 67-selector focused pytest pre-gate at
`scripts/check.ps1:156`. Pytest emitted native standard-error output whose first
preserved traceback line was:

```text
  + Exception Group Traceback (most recent call last):
```

Because `scripts/check.ps1` globally sets `$ErrorActionPreference = "Stop"`,
Windows PowerShell promoted that native standard-error record to a terminating
`NativeCommandError` at the invocation site before the surrounding array capture
completed. The wrapper therefore did not reach its assignments of
`$irS1FocusedExitCode`, its output replay, or its exact pass-count and
skip/deselection checks.

The retained error surface is insufficient to identify the underlying pytest
test or tests, pass/fail counts, or full exception-group members. This record
does not infer those unavailable facts. Candidate 21's prior static approval and
explicit acceptance remain historical facts but do not provide runtime approval.

## Stop point and non-evidence boundary

The failure was after the initial security/clean-state pass and `pip check`,
during the first focused pytest pre-gate, and before the wrapper could establish:

- the required exact `67 passed` focused-gate result;
- a complete focused pytest failure summary;
- the post-focused security and clean-state pass;
- full pytest or creation of `.mrie-coverage-check.json`;
- the 90% statement and branch coverage gates;
- Ruff lint, Ruff format, or mypy;
- module or console version/help/warehouse/doctor completion;
- final security checks; or
- accepted evidence capture or a `PASS_SYNTHETIC` result.

The elapsed time shows that the focused pytest process began work, but the lost
summary prevents a reliable claim about which synthetic cases or rehearsal
lifecycles completed. No governed report evidence may be inferred from temporary
test activity.

## Post-failure reconciliation

Immediately after the failed command and bounded reconciliation:

- HEAD remained acceptance commit
  `5537e47142c34051b8613c55ce0d22f115295ea6`;
- Git remained clean;
- all nine Candidate 21 byte counts and SHA-256 identities remained unchanged
  and byte-identical to candidate commit
  `773a033a874152882619bdb71d5aaca66bb11db9`;
- the ordered compact manifest remained exactly 1,174 bytes at SHA-256
  `1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`;
- `.mrie-coverage-check.json` was absent;
- the run-created `reports/ir-s1-boundary` directory contained zero files and
  zero child directories; and
- that verified-empty project-local directory was removed, restoring both
  governed residue paths to absent.

The pre-existing ignored `.coverage`, `.pytest_cache`, `.mypy_cache`, and
`.ruff_cache` entries predate the attempt and were not treated as Candidate 21
evidence.

No network/source access, DNS/socket/HTTP activity, live raw/private access,
`M:` access, dependency or persistent environment change, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1 action,
Checkpoint 3C, IR-A1, Phase 6–11 action, or Tier 1 authority creation or
consumption occurred.

## Controlling disposition

Candidate 21 is retired from execution and must not be rerun. Its accepted
attempt did not produce runtime approval or synthetic proof. Every prior failed
or rejected candidate retains its existing disposition.

Any successor must be a distinct offline candidate. At minimum it must prevent
native child standard-error from escaping as a terminating Windows PowerShell
error before the gate records the child's complete standard output, complete
standard error, and exit code; preserve `$ErrorActionPreference = "Stop"` for
the surrounding gate; add a regression whose harmless local child writes a
multi-line exception-group-shaped diagnostic to standard error and exits
nonzero; prove that the wrapper captures the complete diagnostic and exact exit
code without continuing past the failed focused gate; preserve every existing
security and no-egress contract; repin every affected identity; form a new exact
freeze; receive fresh independent exact-byte static review; and receive new
explicit acceptance before execution.

The unavailable underlying pytest summary may not be reconstructed by rerunning
Candidate 21. A successor's accepted run must surface it safely if the underlying
focused failure remains.
