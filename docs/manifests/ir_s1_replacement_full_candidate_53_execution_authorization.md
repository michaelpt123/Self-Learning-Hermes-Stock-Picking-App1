# IR-S1 Replacement Full Candidate 53 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-03`
**Governance recording timestamp:** `2026-10-03T16:20:09-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 53 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `00f8faf286bb4a82e313e63e1d575d161c5188f9`
**Acceptance commit:** `67c66ac93e55bcb08b891a3de6945d6ec63724ea`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `5B273F8F4B9D1DE7488D9B0751F3CEA2AA46F0F67314DFFC9F202EE454AE5876`
**Accepted normalized phase template:** 197,408 bytes / SHA-256 `0EEE8E1EADAD0411D4A5ECC30FA332F31E04E8E29574C23D9DF88CB28528D582`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 53's exact static approval and acceptance had been recorded
with execution expressly withheld, the exact command, candidate commit,
acceptance commit, ordered-manifest identity, scope, one-attempt semantics, and
exclusions were stated. The user then stated exactly:

> continue and you have full authority to continue until phase 3 is completed

In the immediate exact context, this decision separately authorizes one
bounded offline execution of only the exact Candidate 53 bytes identified by
the candidate commit, acceptance commit, and ordered-manifest digest above. It
does not authorize a working-tree variant, a prior candidate, or a substitute
implementation.

The user's broader continuation direction governs later project-local offline
Phase 3 work after Candidate 53 reaches a terminal result. It does not override
the one-attempt boundary or create standing Tier 1, live, external,
destructive, host-security, protected-data, `M:`, network, later-checkpoint,
or brokerage authority. An action that project governance requires to be
separately identified remains bounded to an exact recorded action.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
`HEAD`, and the preflight below must pass, before execution starts. No test,
project script, gate, doctor, entry path, harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle may run while this
authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,326 | `D926D31595E1E962DD1D4053C4092BF9442CFC1E2922BA060DF272E9A15D29FE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 214,065 | `4EF903B758436C5C770D569E4EB0E9CB0D1D210FB33A4C9FB4256652ECC4C8C9` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 248,416 | `C86EE30DE668AE01BEBAF3E3E2395A49F0594E3E3E1335CB2590C47CA53AAFAE` |
| `src/mrie/doctor.py` | 63,057 | `2BD6C5F0E832C247367884565FDE85F2E63374BFB8141A27425F281BA51F2917` |
| `tests/test_cli.py` | 12,896 | `767C3E5C1A79D1515F054B7E7616AC45DE4B66766188645A67175CE2010F6A0D` |
| `tests/test_doctor.py` | 54,084 | `D09E54834051A3AE612BE199DEA0362D69AB9CB3A596BF6B1CA42EE2D8C56139` |
| `tests/test_ir_s1_synthetic_gate.py` | 368,430 | `762553DA03DF72F7D7CBBE02BBEE91CAB0C25C1BAC1DF61CEB535631722A1D4B` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order, using keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It must reconstruct to exactly 1,175 bytes
at SHA-256
`5B273F8F4B9D1DE7488D9B0751F3CEA2AA46F0F67314DFFC9F202EE454AE5876`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

Candidates 9, 10, 14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, and 49 remain
retired after their distinct failed attempts and must not be rerun. Candidates
11–13, 15, 17–20, 22, 23, 26–32, 35, 37–40, 42, 44–47, and 50–52 remain
rejected and must never execute. This Candidate 53 authorization does not
reopen, transfer, retry, diagnose, substitute, or otherwise alter any earlier
candidate disposition.

Candidate 33's, Candidate 34's, Candidate 43's, and Candidate 49's incomplete
rehearsal roots are immutable failure evidence, not `PASS_SYNTHETIC` evidence.
Candidate 53 may read and retain only these exact disjoint aggregates under
`reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |

The combined admitted set is exactly 148 roots, 1,089 files, and 2,893,354
evidence bytes. Candidate 53 may not delete, rewrite, move, merge, reinterpret,
or accept any variance in any aggregate.

## One exact permitted command

The only permitted runtime command is the following exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, standalone security check, doctor command, direct candidate entry,
contract harness, or alternate invocation may be added or substituted. The
command may use only the deterministic project-local fake
firewall/policy/service/profile backend and harmless synthetic-child lifecycle
frozen in Candidate 53.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact Candidate 53 authorized lifecycle line normalizes to the frozen
   197,408-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all four exact preserved aggregates
   identified above as exactly 148 admitted roots, with no variance;
8. the accepted dependency lock and project-local environment are unchanged;
   and
9. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, or environment
component may be repaired, edited, substituted, removed, or repinned under
this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. Under
`docs/OPERATING_MODEL.md`, it creates and consumes no Tier 1 authority.

Candidate 53 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 53 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 53 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or
any project code starts, is not Candidate 53 runtime evidence. In that narrow
case only, the identical command may be launched through an approved non-
elevated runner after the same preflight passes again. Elevation and UAC remain
prohibited. Once PowerShell or project code starts, this pre-start exception no
longer applies.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 68-selector focused gate with exactly 68 passes and no
  skip, xfail, or deselection;
- passed the post-focused security check, full offline pytest and unchanged
  90% statement and branch coverage floors, Ruff, format, strict mypy, module
  and console doctor/warehouse checks, and final security check;
- produced project-local synthetic evidence under `reports/ir-s1-boundary`
  whose Candidate 53 terminal records state `PASS_SYNTHETIC`, `REHEARSE_TOOL`,
  and `PROJECT_LOCAL_FAKE`, while leaving all four preserved failure aggregates
  exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both
  consumed flags false;
- recorded no elevation, real firewall access, host mutation, external-
  connectivity probe, network contact, or protected-source access; and
- proved bounded child termination, fake-backend disposition, cleanup, and
  complete evidence-inventory integrity.

The attempt must stop on any nonzero exit, thrown gate failure, incomplete
output, unexpected candidate or Git mutation, authority or backend mismatch,
missing `PASS_SYNTHETIC`, surviving child, cleanup uncertainty, unexpected
evidence, preserved-evidence variance, or invalid evidence inventory. It must
also stop immediately if proceeding would require any excluded or unclear
action. No rerun may be used to reconstruct missing output or evidence.

## Explicit exclusions

This authorization grants no Tier 1, live, external, or real-host-security
authority. It does not authorize network or source contact; DNS, socket, HTTP,
or connectivity probing; Yahoo or any other provider access; a second vintage;
live raw/private access; reading `data/raw/yahoo` or `data/private`; any access
to `M:`; dependency or environment changes; elevation or UAC; real NetSecurity,
firewall, filter, BFE, service, profile, or policy-store access; real-gate or
IR-R1 launcher activation; ACL, owner, registry, scheduled-task, persistent
process-security, or other host mutation; IR-R1 authority/freeze artifacts;
Checkpoint 3C; `IR-A1`; Phase 6 or later; brokerage connectivity;
recommendations; orders; or trades.

If any excluded or unclear action would be required, the attempt must stop. No
offline result can authorize a real firewall boundary, live retrieval, or any
other Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git and
nine-file identity reconciliation, ordered-manifest identity, all four
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 53.

If the exact offline sequence succeeds, its post-execution identities and
evidence require a fresh independent exact-byte review at the highest available
model capability and effort. Success alone does not authorize a real firewall
boundary, live retrieval, Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a
later phase.
