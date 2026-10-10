# IR-S1 Replacement Full Candidate 65 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-10`
**Governance recording timestamp:** `2026-10-10T16:40:14.300-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 65 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `52c761a5ab67256c1a3a9882ced3e49cd155f059`
**Accepted candidate parent:** `7cd399d1afcbc917b1763f195b82dcde492c5af8`
**Accepted candidate tree:** `962629c4a7ec547b4ad3bbea5513ec00bd343378`
**Acceptance commit:** `b462adaf9c01bc528a1e953bf4a99547d354d3ea`
**Acceptance record:** 10,120 bytes / SHA-256 `76FCFBAFA5ACF002E947E902AECF1EE36B58528797BA9E32C7AEB1F12C798F83`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `412824F5D3BC0B57F2583DBA713B5E1E4B823E00C3CEDB4C5B1E55F045E7BD5E`
**Accepted normalized phase template:** 229,978 bytes / SHA-256 `979EF1F35C49D5DCBAFC9B034B18207501C790615494B2DDC687E8252F30039E`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 65's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, material effects, and exclusions were stated. The user then stated
exactly:

> continue

Under Operating Model Rule 8, that immediate exact context separately
authorizes one bounded offline execution of only the exact Candidate 65 bytes
identified by the candidate commit, acceptance commit, and ordered-manifest
digest above. It does not authorize a working-tree variant, a prior candidate,
a substitute implementation, a retry, or any Tier 1 contact.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry are
committed together. That documentation-only authorization commit must be clean
`HEAD`, and every preflight below must pass, before execution starts. No test,
project script, gate, Doctor, entry path, harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or compiler may run while this
authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,100 | `A8F3856FAFF358BE4BE6D863CD94C128D47536F6B7476260732F5D0CB65D2341` |
| `tests/test_ir_s1_boundary_adversarial.py` | 431,650 | `2D45CC96CE46F9FA492ED0B91818D9E3A425933649911B39D98DF13EC59696CA` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 518,141 | `9B64D09A838DFD757F68F74FB952384DC3A36DD50563AE191CBE42072D35E5FD` |
| `src/mrie/doctor.py` | 87,343 | `9A496967064B380FF06E372C6D84761206FABD32665DAB34CC3E3FD052BCEBA1` |
| `tests/test_cli.py` | 12,896 | `FF8A526525A6BC164F8593F093224B72A6EBFF0184718823D4A29B91870C9127` |
| `tests/test_doctor.py` | 59,019 | `9819E12A647430EA7777470056BFA6E8A7E80A1BB5803B0CB5F989C6D713F331` |
| `tests/test_ir_s1_synthetic_gate.py` | 664,790 | `F7BA267C87D6F960CBA1FE896B93364BBC5DE8975250DEB1CF32A199BB026D9B` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`412824F5D3BC0B57F2583DBA713B5E1E4B823E00C3CEDB4C5B1E55F045E7BD5E`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, 57, 59, 60, 62,
and 64 remain retired after distinct failed attempts and must not be rerun.
Candidate 63 remains rejected, unexecuted, not accepted, and prohibited from
execution. This authorization does not reopen, transfer, retry, diagnose,
substitute, or alter any earlier disposition.

Candidate 65 may read and retain only these twelve exact disjoint aggregates
under `reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| Candidate 56 | 49 | 909 | 3,528,563 | 200,080 | `7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F` |
| Candidate 57 | 49 | 1,165 | 4,200,161 | 257,582 | `D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312` |
| Candidate 59 | 49 | 1,185 | 4,242,876 | 262,030 | `6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D` |
| Candidate 60 | 49 | 1,233 | 4,436,611 | 273,022 | `21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D` |
| Candidate 62 | 48 | 1,318 | 5,353,375 | 293,138 | `1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA` |
| Candidate 64 | 48 | 1,284 | 4,680,274 | 284,549 | `F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F` |
| **Total** | **538** | **9,495** | **33,697,381** | — | — |

Candidate 62's aggregate contains 29 valid narrow `PASS_SYNTHETIC` terminals,
19 durable `FAIL_SYNTHETIC` records, and zero incomplete roots. Candidate 64's
aggregate contains 30 valid narrow terminals, 18 durable failure records, and
zero incomplete roots. Candidate 65 may not delete, rewrite, move, merge,
reinterpret, or accept variance in any aggregate. None is promoted to complete
synthetic proof.

## One exact permitted command

The only permitted runtime command is this exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, standalone security check, Doctor command, direct candidate entry,
contract harness, or alternate invocation may be added or substituted. The
command may use only the deterministic project-local fake firewall/policy/
service/profile backend and harmless synthetic-child lifecycle frozen in
Candidate 65.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 230,092-byte phase
   document at SHA-256
   `67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A`
   and normalizes to the 229,978-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 65 state roots, and reparse entries are absent;
7. `reports/ir-s1-boundary` contains all twelve exact preserved aggregates as
   exactly 538 admitted roots, with no variance;
8. `requirements.lock` remains exactly 133,394 bytes at SHA-256
   `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
   and the project-local environment remains unchanged; and
9. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, or environment
component may be repaired, edited, substituted, removed, or repinned under
this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. It
creates and consumes no Tier 1 authority.

Candidate 65 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 65 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 65 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 65 runtime evidence. Only in that narrow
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
  console Doctor/warehouse checks, and final security;
- produced project-local Candidate 65 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  twelve preserved aggregates remained exact;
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
connectivity probing; Yahoo or another provider; purchases, accounts,
credentials, or a second vintage; live raw/private access; `M:` or any
outside-root path; dependency or environment changes; elevation or UAC; real
NetSecurity, firewall, filter, BFE, service, profile, or policy-store access;
real-gate or IR-R1 launcher activation; ACL, owner, SACL, process, service,
registry, scheduled-task, startup, persistent process-security, or other host
mutation; disk, partition, volume, drive-letter, VHDX, or mount action; raw-
evidence deletion, rewrite, marker removal, migration, cutover, or quarantine;
IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later;
brokerage connectivity; recommendations; orders; or trades.

If an excluded or unclear action would be required, the attempt must stop. No
offline result authorizes a real firewall boundary, live retrieval, or other
Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git and
nine-file identity reconciliation, ordered-manifest identity, all twelve
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 65.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
