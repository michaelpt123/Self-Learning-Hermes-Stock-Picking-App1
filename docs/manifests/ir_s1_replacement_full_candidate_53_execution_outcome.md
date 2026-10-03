# IR-S1 Replacement Full Candidate 53 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-03`
**Observed attempt start:** `2026-10-03 16:35 EDT`
**Outcome recording timestamp:** `2026-10-03T16:58:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `00f8faf286bb4a82e313e63e1d575d161c5188f9`
**Acceptance commit:** `67c66ac93e55bcb08b891a3de6945d6ec63724ea`
**Authorization commit:** `c27a9671aa84167c13a567a78821f3c4ee32ce5d`
**Authorization commit tree:** `3dc5d5d03a599a01859c0694763b62f4134f4985`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `5B273F8F4B9D1DE7488D9B0751F3CEA2AA46F0F67314DFFC9F202EE454AE5876`
**Command exit code:** `1`
**Runner-reported elapsed time:** `525.7 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 22_PASSED / 46_FAILED / 68_SELECTED`
**Observed severity:** `AT_LEAST_ONE_P1 / REMAINDER_DATA_INSUFFICIENT`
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
1 after 525.7 seconds. Candidate 53's one attempt is exercised and closed.

## Mandatory preflight

The complete read-only preflight verified:

- exact project root and authorization commit
  `c27a9671aa84167c13a567a78821f3c4ee32ce5d` at `HEAD`;
- completely clean Git;
- all nine accepted file identities and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line and exact 197,408-byte normalized
  phase template at SHA-256
  `0EEE8E1EADAD0411D4A5ECC30FA332F31E04E8E29574C23D9DF88CB28528D582`;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and
  `.pending` residue;
- exact `requirements.lock` at SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- the project-local Python 3.12.10 interpreter and `pyvenv.cfg`; and
- all four exact preserved failure aggregates as the only 148 boundary roots,
  totaling 1,089 files and 2,893,354 evidence bytes.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 467; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
46 failed, 22 passed in 405.37s (0:06:45)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The runner produced 1,563 terminal lines but returned only 673 lines through
the bounded output channel. The exact aggregate result above is preserved;
the complete per-selector terminal trace is not. Candidate 53 may not be
rerun to recover omitted output.

## Candidate 53 failure evidence

The attempt added exactly 49 state roots with 585 files totaling 1,675,458
bytes. The ordered compact content manifest enumerates every ordinary file,
including the one nested fixture, by ordinal state-root name and ordinal
root-relative path, with compact objects keyed `path`, `bytes`, and `sha256`.
It is exactly 127,850 UTF-8 bytes at SHA-256
`66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB`.

The topology is exact:

- all 49 roots contain `authorization.json`, `candidate-identities.json`,
  `failure.json`, `record-contracts.json`, `request.json`,
  `state-root-reservation.json`, `stop-slot-claim.json`, and
  `terminal-slot-claim.json`;
- 48 roots contain `process-temp-cleanup.json`, `stop-request.json`, and
  `synthetic-cleanup.json`;
- 47 roots contain `broker-started.json`;
- the stale-state root alone contains `unexpected-state.json`; and
- the parent-death-before-barrier root alone retains
  `synthetic-destination/fixture.bin` and lacks the three coordinator cleanup
  records.

All 49 `failure.json` records are `FAIL_SYNTHETIC`. Forty-three record
`BOUNDED_BROKER_FAILURE`. The six remaining records contain one each of
`JOB_RECONCILIATION_NONCONVERGENCE`, `UNEXPECTED_EVIDENCE_ARTIFACT`,
`MUTABLE_BACKEND_IDENTITY_MISMATCH`, `CONSUMED_RECORD_MISMATCH`,
`GOVERNING_IDENTITY_MISMATCH`, and `AUTHORIZATION_FILE_MISMATCH`.

No new root contains `terminal.json`, `PASS_SYNTHETIC`, or a successful
rehearsal-output manifest. No `.pending` name remains. The 48 cleanup records
that exist report bounded coordinator/broker failure cleanup; the exceptional
parent-death-before-barrier root is preserved exactly as failed output rather
than repaired or deleted.

The 49-root aggregate is immutable failure evidence, not successful synthetic
proof.

## Previously preserved failure evidence

All four earlier aggregates remain exact and unchanged:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |

Those four disjoint aggregates remain 148 roots, 1,089 files, and 2,893,354
evidence bytes. Adding Candidate 53's distinct aggregate brings the boundary
to exactly 197 roots, 1,674 files, and 4,568,812 evidence bytes. None is
successful synthetic proof.

## Confirmed common startup defect

Read-only artifact and exact-source reconciliation establishes one common P1
startup defect:

1. Every one of the 47 roots that reached the broker contains
   `broker-started.json`, but none contains `mutation-intent.json`,
   `barrier-ready.json`, or `terminal.json`.
2. After publishing `broker-started.json`, the normal broker path immediately
   calls `New-FakeBackend` twice.
3. `New-FakeBackend` constructs an `[ordered]` dictionary and immediately
   passes it to `Assert-FakePolicyBackend`.
4. `Assert-FakePolicyBackend` calls `Assert-ExactProperties`, whose current
   implementation obtains names from `$Value.PSObject.Properties.Name`.
5. For `OrderedDictionary` / `IDictionary` input, that surface describes
   adapted object properties rather than the dictionary's governed keys. The
   exact-field comparison therefore rejects the valid in-memory backend before
   the first mutation-intent or readiness publication.

`New-FakeRule` and nested fake-policy values are also ordered dictionaries, so
changing only the top-level constructor would leave the same defect. The
smallest coherent correction is a central `IDictionary.Keys` branch that
preserves the existing `PSCustomObject` path, null guard, exact expected-name
sort, and missing/extra-field rejection.

This defect explains the common pre-readiness collapse and the downstream
parent-death marker timeouts. It is necessary to correct but is not evidence
that no later defect remains: Candidate 53 prevented the substantive broker
scenarios from running, so their deeper behavior remains `DATA_INSUFFICIENT`.

## Post-attempt identity and residue reconciliation

All nine accepted Candidate 53 files remain byte-for-byte exact and reconstruct
the accepted manifest. A direct read-only comparison of all 467 worktree files
against the Git index found zero tracked differences, and `HEAD` remained
authorization commit `c27a9671aa84167c13a567a78821f3c4ee32ce5d` before this
outcome was recorded. The authorized `CURRENT_PHASE.md` remained 197,522
bytes at SHA-256
`1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C`;
replacing only its lifecycle line still yielded the exact 197,408-byte
normalized template and frozen digest.

`.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending` residue
are absent, and no Candidate 53 root contains `PASS_SYNTHETIC`.

After the terminal result, repeated harmless read-only shell launches were
refused before command execution by the Windows sandbox with
`CreateProcessAsUserW failed: 5 (Access is denied.)`. No privilege escalation,
alternate candidate invocation, or diagnostic execution was attempted. A
separate read-only filesystem channel completed the exact byte, Git-index,
root, file, and manifest reconciliation above. The cause of the shell-launch
refusal is not established and is not represented as successful or failed
Candidate 53 proof.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 53 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's broader instruction to continue project-local Phase 3 work,
a bounded Candidate 54 Tier 3 correction may preserve Candidate 53's exact
49-root aggregate and all four earlier aggregates, add the central dictionary-
key correction and matching static fail-closed regressions, rotate and repin
the governed lifecycle and affected exact identities, perform only static and
parse verification, and freeze a new candidate for fresh independent exact-
byte review.

That continuation creates no Candidate 54 acceptance or execution authority.
Candidate 54 may not run any test, gate, doctor, entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real
host-security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier
1 actions remain unauthorized.
