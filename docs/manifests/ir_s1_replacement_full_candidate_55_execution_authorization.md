# IR-S1 Replacement Full Candidate 55 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-03`
**Governance recording timestamp:** `2026-10-03T21:09:42-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 55 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `b869b6c4e2318cb31b9a05544a7cb3047f5144f1`
**Acceptance commit:** `c91c9f083a1c1eff18c49d09fd5b6bdd8a67558f`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `B9C2821E27B6E313EF3A0AED284968C71D7869AFC8569AFE468F293222EAA359`
**Accepted normalized phase template:** 202,967 bytes / SHA-256 `A1C525129C9E8CD2B7546012E979B8EADE18B64BB8124EA1874143ECE4E201B6`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 55's exact static approval and acceptance boundary, the exact
candidate commit, ordered-manifest identity, required acceptance, separate
bounded offline execution, one-attempt semantics, and remaining Tier 1 gates
were stated. The user then stated exactly:

> ok, I am going to bed. Please complete as much as you can. You have my
> explicit authorization to do what you need to do to complete phase 3

In that immediate exact context, this decision separately authorizes one
bounded offline execution of only the exact Candidate 55 bytes identified by
the candidate commit, acceptance commit, and ordered-manifest digest above. It
does not authorize a working-tree variant, a prior candidate, a substitute
implementation, or any Tier 1 contact.

The user's broader continuation direction governs later project-local offline
Phase 3 correction and review work after Candidate 55 reaches a terminal
result. It does not override the one-attempt boundary or create standing Tier
1, live, external, destructive, host-security, protected-data, `M:`, network,
later-checkpoint, or brokerage authority.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
`HEAD`, and every preflight below must pass, before execution starts. No test,
project script, gate, doctor, entry path, harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or compiler may run while this
authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,542 | `9F3228A0739E3D77455AE7C29A12E2B337ECD8897E5A7984149D3C9D8C8E1AE9` |
| `tests/test_ir_s1_boundary_adversarial.py` | 217,997 | `F085A1F361BA166996CF19B3744F6687D98C6240FB18C291D34DED2515A52F3B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 275,095 | `93FC8E00D30171BB6C49648A8988D0E413F9E5481C2CCB45E7F9062B05F9EC45` |
| `src/mrie/doctor.py` | 66,910 | `492C007BD037E75F87B2ABB817A05CD76030D434D27D5D4E4B5BE4BE87904E03` |
| `tests/test_cli.py` | 12,896 | `6C6DCA45B5D7985905DAA22677D3FB02ADB871CD39CC59D9B87DB67EA1CC819C` |
| `tests/test_doctor.py` | 55,503 | `E59791D75122662767402FAC25EF9342F2997C0BBE51F5780AB14F5B43BCE52D` |
| `tests/test_ir_s1_synthetic_gate.py` | 404,126 | `E308F391CBF22DC55DCFE8EA1C2424AEA94EAB0508D28B584055EA71AAD8DDBE` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`B9C2821E27B6E313EF3A0AED284968C71D7869AFC8569AFE468F293222EAA359`.
Any candidate-byte change invalidates this authority and requires a new
freeze, fresh independent exact-byte review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

Candidates 9, 10, 14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, and 53
remain retired after distinct failed attempts and must not be rerun. Candidates
11–13, 15, 17–20, 22, 23, 26–32, 35, 37–40, 42, 44–47, 50–52, and 54 remain
rejected and must never execute. This authorization does not reopen, transfer,
retry, diagnose, substitute, or alter any earlier disposition.

Candidate 55 may read and retain only these five exact disjoint aggregates
under `reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |

The combined admitted set is exactly 197 roots, 1,674 files, and 4,568,812
evidence bytes. Candidate 55 may not delete, rewrite, move, merge, reinterpret,
or accept variance in any aggregate.

## One exact permitted command

The only permitted runtime command is this exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, standalone security check, doctor command, direct candidate entry,
contract harness, or alternate invocation may be added or substituted. The
command may use only the deterministic project-local fake firewall/policy/
service/profile backend and harmless synthetic-child lifecycle frozen in
Candidate 55.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line normalizes to the frozen 202,967-byte
   phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all five exact preserved aggregates as
   exactly 197 admitted roots, with no variance;
8. the accepted dependency lock and project-local environment are unchanged;
   and
9. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, or environment
component may be repaired, edited, substituted, removed, or repinned under
this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. It
creates and consumes no Tier 1 authority.

Candidate 55 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 55 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 55 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 55 runtime evidence. Only in that narrow
case may the identical command be launched through an approved non-elevated
runner after the same preflight passes again. Elevation and UAC remain
prohibited.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 68-selector focused gate with exactly 68 passes and no
  skip, xfail, or deselection;
- passed post-focused security, full offline pytest and unchanged 90%
  statement/branch coverage floors, Ruff, format, strict mypy, module and
  console doctor/warehouse checks, and final security;
- produced project-local Candidate 55 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  five preserved aggregates remained exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both
  consumed flags false; and
- proved bounded child termination, fake-backend disposition, cleanup, and
  complete evidence-inventory integrity without network or host mutation.

The attempt stops on any nonzero exit, thrown gate failure, incomplete output,
unexpected candidate/Git mutation, authority/backend mismatch, missing
`PASS_SYNTHETIC`, surviving child, cleanup uncertainty, unexpected evidence,
preserved-evidence variance, or invalid inventory. No rerun may reconstruct
missing output or evidence.

## Explicit exclusions

This authorization grants no Tier 1, live, external, or real-host-security
authority. It does not authorize network/source contact; DNS, socket, HTTP, or
connectivity probing; Yahoo or another provider; a second vintage; live
raw/private access; `M:`; dependency or environment changes; elevation or UAC;
real NetSecurity, firewall, filter, BFE, service, profile, or policy-store
access; real-gate or IR-R1 launcher activation; ACL, owner, registry,
scheduled-task, persistent process-security, or other host mutation; IR-R1
authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later;
brokerage connectivity; recommendations; orders; or trades.

If an excluded or unclear action would be required, the attempt must stop. No
offline result authorizes a real firewall boundary, live retrieval, or other
Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git and
nine-file identity reconciliation, ordered-manifest identity, all five
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 55.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
