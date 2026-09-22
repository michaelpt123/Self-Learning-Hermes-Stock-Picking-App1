# IR-S1 Replacement Full Candidate 14 — Execution Outcome

**Attempt date:** `2026-09-22`
**Attempt start:** approximately `2026-09-22T09:06-04:00`
**Observed duration:** approximately `94 seconds`
**Outcome recording timestamp:** `2026-09-22T09:11:07-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `24d722b9e0d5450ff0b1640f9bcbf3a584afc21c`
**Review-evidence commit:** `7671bf2126185b4d11b5222f83cb07c149833fbc`
**Acceptance commit:** `e529d5c870fe2cb51e9fa6b5cf2e32f6e1c3357d`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`
**Attempt result:** `EXIT_1 / FIRST_SECURITY_CHECK / POST_ENTRY_CONTRACT / POST_CLEAN_STATE / PRE_PIP / PRE_REHEARSAL`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact accepted command

After the acceptance record was committed and the exact nine identities, clean
worktree, and absent residue were revalidated, the following accepted command was
run once:

`powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`

No alternate command, workaround, or retry was used.

## Exact failure

The command exited 1 after approximately 94 seconds with:

```text
  File "<string>", line 12
    raise ValueError(duplicate
                    ^
SyntaxError: '(' was never closed
Tracked-file containment, lock, or secret verification failed.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:4284 char:9
+         throw "Tracked-file containment, lock, or secret verification ...
+         ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : OperationStopped: (Tracked-file co...ication failed.:String) [], RuntimeException
    + FullyQualifiedErrorId : Tracked-file containment, lock, or secret verification failed.
```

The failure occurred in the first security pass when
`scripts/security_check.ps1:4282` sent `$pythonEnvelopeBootstrap` directly as the
argument following Python's `-c`. The source stored at lines 4215–4274 contains the
intended line:

```python
raise ValueError("duplicate invocation envelope member")
```

The Python parser instead received a non-source-equivalent line beginning
`raise ValueError(duplicate`. The embedded double-quoted string was not transported
losslessly through the frozen Windows PowerShell external-command argument path,
making the multi-line bootstrap syntactically invalid before it could decode or run
the tracked-content scanner envelope.

The same `$pythonEnvelopeBootstrap` transport is frozen at four security-check
invocations: lines 4282, 4479, 4502, and 4514. The first invocation failed, so the
other three were not reached. Candidate 14's correction addressed the separate
PowerShell-parser file-path transport in the mandatory synthetic test; it did not
change or prove this embedded-Python `-c` program transport.

## Stop point and non-evidence boundary

Reaching line 4282 means the first security pass had already completed the earlier
IR-S1 canonical JSON known-answer evaluation, exact entry-contract validation, and
IR-S1 clean-state validation. It then failed in tracked-file containment, lock, and
secret verification before completing that first security pass and before:

- `pip check`;
- the 64 focused tests;
- the post-focused security and clean-state pass;
- full pytest or coverage;
- the remaining security Python invocations;
- either doctor result in the complete gate;
- Ruff, Ruff format, or mypy;
- coordinator or broker entry;
- fake-backend creation or mutation;
- synthetic-child or Job Object lifecycle; or
- any success, repeat, adversarial, cleanup, or evidence-capture rehearsal.

Candidate 14 therefore has no runtime approval, no `PASS_SYNTHETIC` result, and no
synthetic evidence. Its static approval and explicit acceptance remain historical
facts only and must not be represented as runtime proof.

## Post-failure reconciliation

Immediately after the failure:

- HEAD remained acceptance commit
  `e529d5c870fe2cb51e9fa6b5cf2e32f6e1c3357d`;
- Git was clean;
- all nine Candidate 14 byte counts and SHA-256 identities were unchanged;
- the ordered compact manifest remained 1,174 bytes at SHA-256
  `317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`;
- `reports/ir-s1-boundary` was absent; and
- `.mrie-coverage-check.json` was absent.

No network/source access, DNS/socket/HTTP activity, live raw/private access, `M:`
access, environment or dependency change, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1 action, later-phase
action, or Tier 1 authority creation or consumption occurred.

## Controlling disposition

Candidate 14 is retired from execution and must not be rerun. Candidate 9 and
Candidate 10 remain separately retired and also must not be rerun. Candidates 11
through 13 remain rejected and must never be executed. None has synthetic runtime
proof.

Any Candidate 15 proposal requires a new explicit user direction and must remain an
offline correction. At minimum it must transport the embedded Python bootstrap
through a Windows-PowerShell-safe, lossless mechanism; add a regression that proves
quoted and multiline program transport at every frozen invocation; preserve all
security, containment, and no-network contracts; update every affected exact pin;
form a distinct exact freeze; receive fresh independent exact-byte static review;
and receive new explicit user acceptance before any execution. No Candidate 15
correction or execution is authorized by this outcome record.
