# IR-S1 Replacement Full Candidate 76 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-15`
**Governance recording timestamp:** `2026-10-15T10:48:03-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 76 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `5e24f980495b6783ff1bc2aac9dfc300ef5bf463`
**Accepted candidate parent:** `e105d23e61d26fa8d5368a47ea82a88d95b99955`
**Accepted candidate tree:** `86e2336558277003a91d74dd3511caef68c16b78`
**Acceptance commit:** `55a0a64edbd89121b30d7da37c4f4360e902ffa0`
**Acceptance-commit tree:** `ca53a74fd62431efc49b2c3ece2a7a0fc5da39f3`
**Acceptance record:** 9,840 bytes / SHA-256 `36790A1E594526E881483CA8F4306513FA5D8354E7392D9F965CA933F17E7B73`
**Accepted static-freeze record:** 19,254 bytes / SHA-256 `9503FD566F687F008143F82492669621B9AA2603850E920F2FF1067DB0870E6C`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `D649CDADD2FC6223EAA2E66F87E067B0A1F8ED0C5136B63EC6AA9202DC0129BB`
**Accepted normalized phase template:** 255,013 bytes / SHA-256 `0CCF1EB2EA633DECBCDD64EF892B69A8F780B6A6785C933D30053D32C7CF3AC0`
**Accepted phase document:** 255,105 bytes / SHA-256 `A75FF3899E41CC60EEB845A13AA27B0C2B094AC51F7E2EDCA8A57FA29B2DA3A2`
**Authorized phase document:** 255,127 bytes / SHA-256 `76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Acceptance-record review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 76's exact static approval, acceptance, clean acceptance
commit, and independent acceptance-record reconciliation, the assistant
presented exactly one Tier 2 action: record and perform one exact bounded
offline execution. The exact command, accepted candidate and acceptance
commit, frozen manifest, four-file authorization-recording scope, clean
preflight, one-attempt consumption semantics, material effects, and exclusions
were stated. The user then stated exactly:

> continue

Under Operating Model Rule 8, that immediate context separately authorizes
only one bounded offline execution of the exact Candidate 76 bytes identified
above. It does not authorize a working-tree variant, a prior candidate, a
substitute implementation, a retry, or any Tier 1 contact.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
clean `HEAD` on `main`, and every preflight below must pass, before execution
starts. No test, project script, gate, Doctor command, entry path, harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle, or
compiler may run while this authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 495,071 | `500EAB46AA286E2383CEA09DB1652906E0126978239CB2965010B10349FE7F19` |
| `scripts/check.ps1` | 25,403 | `C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC` |
| `scripts/security_check.ps1` | 600,756 | `A21C124821E14D6A16AFB3F1015DAC327809A4CD2E25CFE89A67B9EC21CBC993` |
| `src/mrie/doctor.py` | 106,854 | `00BD60E7F080199F9A11C104CF3418C7AE10766C7437CAFA45E050E3D76BB756` |
| `tests/test_cli.py` | 12,896 | `3122422D9C8356E07ED3F4546FD1AE6DABFF04441E5F7850838FAF0A9DA861CB` |
| `tests/test_doctor.py` | 62,206 | `B05E1D701A85F93E1BA623C3F8E469907A9B82D89F0F8E923B78F90858920F29` |
| `tests/test_ir_s1_synthetic_gate.py` | 748,486 | `F93FB853AB1DF295B4D5762FB6A9A6FF804578CF2DCCC9B279EE0BFF2520ADFC` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline to exactly 1,176 UTF-8 bytes at SHA-256
`D649CDADD2FC6223EAA2E66F87E067B0A1F8ED0C5136B63EC6AA9202DC0129BB`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

Every earlier rejected candidate remains prohibited from execution, and every
earlier failed candidate remains retired and must not be rerun. This
authorization does not reopen, transfer, retry, diagnose, substitute, or alter
any earlier disposition.

Candidate 76 may read and retain only these nineteen exact disjoint aggregates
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
| Candidate 65 | 48 | 1,345 | 4,826,860 | 297,613 | `CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D` |
| Candidate 66 | 48 | 1,358 | 4,885,180 | 300,643 | `5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB` |
| Candidate 67 | 48 | 1,361 | 4,909,771 | 301,341 | `6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755` |
| Candidate 68 | 48 | 1,360 | 4,908,070 | 301,105 | `71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8` |
| Candidate 69 | 48 | 1,361 | 4,909,751 | 301,341 | `F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC` |
| Candidate 70 | 48 | 1,361 | 4,909,780 | 301,341 | `B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8` |
| Candidate 74 | 48 | 1,361 | 4,908,608 | 301,341 | `8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443` |
| **Total** | **874** | **19,002** | **67,955,401** | — | — |

Candidate 74's aggregate contains 40 valid narrow terminals, eight expected
containment failures, and zero incomplete roots; 36 terminal roots contain
output manifests and four intentional parent-loss roots do not. Candidate 76
may not delete, rewrite, move, merge, reinterpret, or accept variance in any
aggregate. None is promoted to complete synthetic proof.

## One exact permitted command

The only permitted runtime command is this exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, standalone security check, Doctor command, direct candidate entry,
contract harness, or alternate invocation may be added or substituted. The
command may use only the deterministic project-local fake firewall, policy,
service, and profile backend and the harmless synthetic-child lifecycle frozen
in Candidate 76.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is clean `HEAD`
   on `main`, with no staged, unstaged, or untracked change;
3. there is no Git remote, submodule, or second worktree;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 255,127-byte phase
   document at SHA-256
   `76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0`
   and normalizes to the 255,013-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 76 state roots, and reparse entries are absent;
7. `reports/ir-s1-boundary` contains all nineteen exact preserved aggregates
   as exactly 874 admitted roots, 19,002 files, and 67,955,401 bytes, with no
   variance;
8. `requirements.lock` remains exactly 133,394 bytes at SHA-256
   `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
   and the project-local `.venv` remains unchanged at 13,809 files,
   406,412,876 bytes, inventory SHA-256
   `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`,
   and zero reparse entries;
9. the documented pre-existing root `.coverage` artifact remains 1,277,952
   bytes at SHA-256
   `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`;
10. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, environment component,
or documented residue may be repaired, edited, substituted, removed, or
repinned under this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. It
creates and consumes no Tier 1 authority.

Candidate 76 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 76 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 76 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 76 runtime evidence. Only in that narrow
case may the identical command be launched through an approved non-elevated
runner after the same preflight passes again. Elevation and UAC remain
prohibited.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 69-selector focused gate with exactly 69 passes and no
  skip, xfail, xpass, or deselection;
- passed post-focused security, full offline pytest and unchanged 90-percent
  statement and branch coverage floors, Ruff, format, strict mypy, module and
  console Doctor and warehouse checks, and final security;
- produced project-local Candidate 76 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  nineteen preserved aggregates remained exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both
  consumed flags false; and
- proved bounded child termination, fake-backend disposition, cleanup, and
  complete evidence-inventory integrity without network or host mutation.

The attempt stops on any nonzero exit, thrown gate failure, incomplete output,
unexpected candidate or Git mutation, authority or backend mismatch, missing
`PASS_SYNTHETIC`, surviving governed child, cleanup uncertainty, unexpected
evidence, preserved-evidence variance, or invalid inventory. No rerun may
reconstruct missing output or evidence.

## Explicit exclusions

This authorization grants no Tier 1, live, external, or real-host-security
authority. It does not authorize network or source contact; DNS, socket, HTTP,
or connectivity probing; Yahoo or another provider; purchases, accounts,
credentials, or a second vintage; live raw/private access; `M:` or any
outside-root path; dependency or environment changes; elevation or UAC; real
NetSecurity, firewall, filter, BFE, service, profile, or policy-store access;
real-gate or IR-R1 launcher activation; any separate host-wide process or
outside-root incident-path query; ACL, owner, SACL, registry, scheduled-task,
startup, persistent process-security, or other host mutation; disk, partition,
volume, drive-letter, VHDX, or mount action; raw-evidence deletion, rewrite,
marker removal, migration, cutover, or quarantine; Candidate 77; IR-R1
authority or freeze artifacts; Checkpoint 3C; `IR-A1`; Phases 6–11; brokerage
connectivity; recommendations; orders; or trades.

The frozen project-local synthetic-child lifecycle is permitted only within
the exact command. If an excluded or unclear action would be required, the
attempt must stop. No offline result authorizes a real firewall boundary, live
retrieval, outside-root follow-up, or other Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
dispatch and start evidence without overstating dispatch as observed child
start, exit code, elapsed time, all emitted evidence identities, candidate and
Git post-state, dependency and environment state, cleanup evidence, and every
deviation or uncertainty in a distinct execution-outcome record.

If the exact command exits nonzero or otherwise fails, Candidate 76 becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.
Record and commit that terminal outcome without retrying or beginning a
success review.

If the exact command exits zero with complete evidence, Candidate 76 becomes
`EXECUTION_SUCCEEDED / RUNTIME_PROOF_PENDING_FRESH_INDEPENDENT_REVIEW /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NOT_EXECUTABLE / NO_TIER_1_AUTHORITY`.
Record and commit that terminal outcome, then obtain fresh independent
read-only exact-byte review before any runtime acceptance decision. Success
does not close IR-S1 and creates no later-step or Tier 1 authority.
