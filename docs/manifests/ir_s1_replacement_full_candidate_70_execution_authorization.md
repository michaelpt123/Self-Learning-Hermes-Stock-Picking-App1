# IR-S1 Replacement Full Candidate 70 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-13`
**Governance recording timestamp:** `2026-10-13T20:18:06.485-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 70 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `44ce617541b44f236fc9afb5348170d961de4aa0`
**Accepted candidate parent:** `449f089e213af48c6309306d589bababd81cbb69`
**Accepted candidate tree:** `465519322fef5ee4bc382d475492ad11889bb19e`
**Acceptance commit:** `9c16e538ca1eeb5df63f646a49a5d65dff477d16`
**Acceptance-commit tree:** `c7c0ff5fcd833dd5309aead0f9d4c9f27c13dda7`
**Acceptance record:** 13,466 bytes / SHA-256 `AE60FEC0C34A510153CFB18861A57F809749E9AB194EB274977BF12EE9DD293E`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `B7498C646B1D63150C081CC55C4BB846964EDFB5FC3C392EDEF60D25024C9308`
**Accepted normalized phase template:** 240,649 bytes / SHA-256 `940E5A534B91A197E1D5B6E2F450700819B689469D290FCAA29A7707DF02E0E5`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Acceptance-record review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` after correction of one pre-commit P3 date finding
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`
**Prior audit incident:** `RECORDED / UNAUTHORIZED_TIER_1_CONTACT / OFFENDING_TRACK_EXCLUDED / NO_OUTSIDE_ROOT_FOLLOW_UP`

## User decision and exact binding

After Candidate 70's exact static approval, revised acceptance, incident
reconciliation, and clean acceptance commit, the assistant presented exactly
one Tier 2 action: record and perform one exact bounded offline execution. The
exact command, candidate commit, acceptance commit, ordered-manifest identity,
four-file authorization-recording scope, authorized phase identity, clean
preflight, one-attempt consumption semantics, material effects, incident-path
exclusion, and all other exclusions were stated. The user then stated exactly:

> continue straight thru. You have my explicit authorization to just keep going. We don't need to keep wasting time by you sitting there waiting for me to simply say continue

Under Operating Model Rule 8, the operative context-bound `continue`
separately authorizes one bounded offline execution of only the exact Candidate
70 bytes identified by the candidate commit, acceptance commit, acceptance
record, and ordered-manifest digest above. It does not authorize a working-
tree variant, a prior candidate, a substitute implementation, a retry, the
unknown incident path, or any Tier 1 contact. The broader continuation wording
does not create standing, reusable, retroactive, or later-step authority.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
clean `HEAD`, and every preflight below must pass, before execution starts. No
test, project script, gate, Doctor command, entry path, harness, coordinator,
broker, fake backend, synthetic child, rehearsal lifecycle, or compiler may
run while this authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 479,066 | `5DAE888D6D79FC00A49C328AA1514474B38276064F06A909A3790F83F3902020` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 578,310 | `AB4B29273DAADC61A5ED6B6C05902B15CFE9D5773B8ABFD69C9F7E2D2BDD27CC` |
| `src/mrie/doctor.py` | 95,655 | `97CC33A4BB1A5E7C3554A0DF17BA03ADDA7C1349E4F18BEB39E7E3E795C31E0D` |
| `tests/test_cli.py` | 12,896 | `E3B1C7450CCD3660341B6B39674443D43C72833765D501C4698AF5C7E30969C7` |
| `tests/test_doctor.py` | 60,426 | `11EB8F23406C97037FBE00956A0FB1A089EC1483C773DA631115062103A9DC5E` |
| `tests/test_ir_s1_synthetic_gate.py` | 722,025 | `AD65E5D34F98B0C88A716F9F2C6F362D70BC6DE3405A12882BDB7CD02BAF8770` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline to exactly 1,175 UTF-8 bytes at SHA-256
`B7498C646B1D63150C081CC55C4BB846964EDFB5FC3C392EDEF60D25024C9308`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, 57, 59, 60, 62,
64, 65, 66, 67, 68, and 69 remain retired after distinct failed attempts and
must not be rerun. Candidate 63 remains rejected, unexecuted, not accepted,
and prohibited from execution. This authorization does not reopen, transfer,
retry, diagnose, substitute, or alter any earlier disposition.

Candidate 70 may read and retain only these seventeen exact disjoint
aggregates under `reports/ir-s1-boundary`:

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
| Candidate 65 | 48 | 1,345 | 4,826,860 | 297,613 | `CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D` |
| Candidate 66 | 48 | 1,358 | 4,885,180 | 300,643 | `5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB` |
| Candidate 67 | 48 | 1,361 | 4,909,771 | 301,341 | `6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755` |
| Candidate 68 | 48 | 1,360 | 4,908,070 | 301,105 | `71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8` |
| Candidate 69 | 48 | 1,361 | 4,909,751 | 301,341 | `F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC` |
| **Total** | **778** | **16,280** | **58,137,013** | — | — |

Candidate 69's aggregate contains 40 valid narrow terminals, eight expected
containment failures, and zero incomplete roots; 36 terminal roots contain
output manifests and four intentional parent-loss roots do not. All 48
scenario-local cleanup attestations report zero active processes. No separate
final live host-process query ran, so its host-wide count remains
`DATA_INSUFFICIENT`. Candidate 70 may not delete, rewrite, move, merge,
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
Candidate 70.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 240,763-byte phase
   document at SHA-256
   `B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850`
   and normalizes to the 240,649-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 70 state roots, and reparse entries are absent;
7. `reports/ir-s1-boundary` contains all seventeen exact preserved aggregates
   as exactly 778 admitted roots, with no variance;
8. `requirements.lock` remains exactly 133,394 bytes at SHA-256
   `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
   the project-local environment remains unchanged, and the documented
   pre-existing root `.coverage` artifact remains 1,277,952 bytes at SHA-256
   `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`;
9. the acceptance-record audit incident remains record-only: no attempt is
   made to discover, query, verify, clean, or otherwise contact its unknown
   outside-root path; and
10. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, environment component,
or documented residue may be repaired, edited, substituted, removed, or
repinned under this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. It
creates and consumes no Tier 1 authority.

Candidate 70 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 70 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 70 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 70 runtime evidence. Only in that narrow
case may the identical command be launched through an approved non-elevated
runner after the same preflight passes again. Elevation and UAC remain
prohibited.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 68-selector focused gate with exactly 68 passes and no
  skip, xfail, or deselection;
- passed post-focused security, full offline pytest and unchanged 90-percent
  statement/branch coverage floors, Ruff, format, strict mypy, module and
  console Doctor/warehouse checks, and final security;
- produced project-local Candidate 70 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  seventeen preserved aggregates remained exact;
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
outside-root path, including the unknown incident path; dependency or
environment changes; elevation or UAC; real NetSecurity, firewall, filter,
BFE, service, profile, or policy-store access; real-gate or IR-R1 launcher
activation; ACL, owner, SACL, process, service, registry, scheduled-task,
startup, persistent process-security, or other host mutation; disk, partition,
volume, drive-letter, VHDX, or mount action; raw-evidence deletion, rewrite,
marker removal, migration, cutover, or quarantine; IR-R1 authority/freeze
artifacts; Checkpoint 3C; `IR-A1`; Phases 6–11; brokerage connectivity;
recommendations; orders; or trades.

If an excluded or unclear action would be required, the attempt must stop. No
offline result authorizes a real firewall boundary, live retrieval, incident-
path follow-up, or other Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git
and nine-file identity reconciliation, ordered-manifest identity, all
seventeen preserved-evidence identities, runtime residues, incident-path non-
contact, and authority disposition. Record the outcome in governance and Git
without rerunning Candidate 70.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
