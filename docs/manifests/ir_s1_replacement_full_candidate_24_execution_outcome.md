# IR-S1 Replacement Full Candidate 24 — Offline Execution Outcome

**Attempt date:** `2026-09-24`
**Observed launch:** approximately `2026-09-24T16:19-04:00`
**Observed failure:** approximately `2026-09-24T16:22-04:00`
**Tool wall duration:** `122.9 seconds`
**Outcome recording timestamp:** `2026-09-24T16:32:36-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `eb9615edb4106ca6cf130dd4b2f0d44051a2acd0`
**Review-evidence commit:** `e9fdc9d4e0d861c8bb50da9b8e5cf8f735d72ad0`
**Acceptance commit:** `8a7eb71cd3bca527d8ccc1820d0697755a8a2078`
**Execution-authorization commit:** `c908660341c5e01df7e915dd1d6b32774f1d9661`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`
**Attempt result:** `EXIT_1 / INITIAL_SECURITY_PASS / DOCTOR_NONZERO / PRE_SECURITY_SUCCESS_MARKER / PRE_PIP / PRE_FOCUSED_REHEARSAL`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Correction classification:** `ONE_P1_MANDATORY_GATE_BLOCKER / ONE_P2_LOST_DIAGNOSTIC_EVIDENCE`
**Attempt authority:** `CANDIDATE_SPECIFIC_ONE_ATTEMPT_AUTHORITY_EXERCISED_AND_CLOSED`
**Tier 1 authority:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command and one attempt

After authorization commit `c908660341c5e01df7e915dd1d6b32774f1d9661`
was confirmed as clean `HEAD`, the exact Candidate 24 identities and ordered
manifest were revalidated, and both governed residue paths were confirmed absent,
the following sole authorized command was launched once from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

Windows PowerShell and project code started, so Candidate 24's candidate-specific
one-attempt authority was exercised and closed. No alternate command, workaround,
retry, second Candidate 24 execution, or diagnostic execution was used.

## Complete captured output

The complete captured output was exactly:

```text
Doctor failed during security verification.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:4739 char:9
+         throw "Doctor failed during security verification."
+         ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : OperationStopped: (Doctor failed d...y verification.:String) [], RuntimeException
    + FullyQualifiedErrorId : Doctor failed during security verification.
```

Tool-result metadata was exactly:

```text
Script failed
Exit code: 1
Wall time: 122.9 seconds
```

No other standard output or standard error was captured. Missing output is not
inferred or reconstructed.

## Last stage reached and stages not reached

The attempt stopped inside the initial security pass. The warehouse-status check
and current Migration 1 result immediately preceding the doctor check passed. The
doctor then returned nonzero, and `scripts/security_check.ps1:4739` threw
`Doctor failed during security verification.` The initial security-pass success
marker was never emitted.

The stop occurred before:

- `pip check`;
- any of the exact 68-selector focused gate — zero focused selectors ran;
- the post-focused security pass;
- full pytest or coverage;
- Ruff lint or format checking;
- strict mypy;
- later module or console doctor checks in the complete gate;
- coordinator or broker entry;
- fake-backend construction or mutation;
- synthetic-child or Job Object lifecycle;
- deterministic repeat, adversarial lifecycle, cleanup proof, or accepted
  evidence capture; or
- any `PASS_SYNTHETIC` result.

Candidate 24 therefore has no runtime approval and no synthetic rehearsal proof.
Its exact prior static approval and explicit acceptance remain historical facts
only and cannot override this runtime failure.

## Post-run reconciliation

Immediately after the command failed and before this outcome record was created:

- Git was clean at execution-authorization commit
  `c908660341c5e01df7e915dd1d6b32774f1d9661`;
- all nine Candidate 24 files retained their exact accepted modes, byte counts,
  and SHA-256 identities;
- the ordered compact manifest remained exactly 1,174 bytes at SHA-256
  `6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`;
- `reports/ir-s1-boundary` was absent;
- `.mrie-coverage-check.json` was absent;
- zero focused-pytest response files existed; and
- no Candidate 24 or governed residue was observed.

No network/source access, DNS/socket/HTTP activity, live raw/private access,
`M:` access, dependency or persistent-environment change, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1 action, later-phase
action, or Tier 1 action occurred. No Tier 1 authority was created or consumed.

## Bounded static diagnosis and evidence caveat

Post-run read-only source comparison identifies one deterministic mandatory-gate
blocker. `src/mrie/doctor.py` requires the exact phase anchor:

```text
Candidate 22 is rejected and must never be executed.
```

The canonical current-phase text instead contains:

```text
Candidate 22 is rejected, unexecuted, not accepted, and must never be executed.
```

That exact-string mismatch deterministically makes the doctor's `phase.current`
check fail and is classified as `ONE_P1_MANDATORY_GATE_BLOCKER` because the
mandatory initial security pass cannot complete.

Additional doctor failures cannot be excluded. On a nonzero doctor result,
`scripts/security_check.ps1` forwards the captured doctor standard error but
discards the captured doctor standard output before parsing or emitting it. The
complete doctor result and any other failing check are therefore unavailable from
the accepted attempt. That lost diagnostic evidence is classified as
`ONE_P2_LOST_DIAGNOSTIC_EVIDENCE`. Candidate 24 must not be rerun to recover it.

This diagnosis is bounded to static comparison of the already accepted project
files and the exact captured output. No doctor, security check, test, candidate
entry, harness, or other project code was executed during diagnosis or outcome
recording.

## Controlling disposition

Candidate 24 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its candidate-specific attempt is
closed. No retry, workaround, alternate invocation, or diagnostic execution may
be used to obtain missing output or evidence.

Any correction requires a distinct new candidate that resolves both the P1 and P2,
repins every affected identity, forms a new exact freeze, receives fresh
independent exact-byte static review, receives new explicit acceptance, and
receives new separate execution authorization. This record does not create or
authorize Candidate 25, any correction, or any execution.

The failed offline attempt creates no real-host proof, does not close IR-S1, and
does not authorize a real firewall boundary, IR-R1, source contact, Checkpoint 3C,
`IR-A1`, Phase 6 or later, or any Tier 1 action.
