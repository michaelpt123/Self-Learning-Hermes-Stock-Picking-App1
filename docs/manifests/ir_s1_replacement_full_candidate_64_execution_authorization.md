# IR-S1 Replacement Full Candidate 64 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-10`
**Governance recording timestamp:** `2026-10-10T11:00:57.877-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 64 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `1d822329429b8df3382d1376955b32b8a3d42e6a`
**Accepted candidate parent:** `ab962efbe6f206299cc062f0decc8bb02ff805ab`
**Accepted candidate tree:** `42d685203c8eae34b97c51991ad65d1ac3ba8ad1`
**Acceptance commit:** `77d3a90a9105f22c0dcbccb07715705414c1171a`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`
**Accepted normalized phase template:** 225,740 bytes / SHA-256 `9C426B1C320D1A319901EEF1FEFC78972BD86D2718E6EBD837D93294F48C01EE`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 64's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, material effects, and exclusions were stated. The user then stated
exactly:

> continue

Under Operating Model Rule 8, that immediate exact context separately
authorizes one bounded offline execution of only the exact Candidate 64 bytes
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
| `scripts/invoke_ir_r1_offline_verification.ps1` | 242,614 | `5F1A2C6BE24A7BC22A6B264C41FA72F5B2A1D61B15C0EF8A2C11DAA39CBEB594` |
| `scripts/ir_r1_no_egress_broker.ps1` | 432,463 | `747B00AA9EFABEAC14D699B36B0298A418F738947629FFA67EC950666B0BEF65` |
| `tests/test_ir_s1_boundary_adversarial.py` | 408,251 | `63593590F5276A88A924D55DA20F86A849F25B4C2AB392B5C4F863EE870834DB` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 498,293 | `F8977774C9820B9313AB49A189DBCB0B0DAAD62BDFC173953F8A404222710E49` |
| `src/mrie/doctor.py` | 82,614 | `F273721EDB8282D11C94DA8A16A7C39B67E7FC21353BDF76D4D50D23D222878B` |
| `tests/test_cli.py` | 12,896 | `77523D752D9969143B314BA62E5D08CE96EC5ED174C0D2D85D81ABE0713C17E6` |
| `tests/test_doctor.py` | 58,718 | `D3746533020C8DCB0853D71CC156AB2A3A3ABF7A3E7C8A13BAF8C71043CC76D4` |
| `tests/test_ir_s1_synthetic_gate.py` | 642,912 | `A57F6B1883760508C0F7887C85E1ED2376B30C029F6663D913FF8B06F7F67668` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, 57, 59, 60, and
62 remain retired after distinct failed attempts and must not be rerun.
Candidate 63 remains rejected, unexecuted, not accepted, and prohibited from
execution. This authorization does not reopen, transfer, retry, diagnose,
substitute, or alter any earlier disposition.

Candidate 64 may read and retain only these eleven exact disjoint aggregates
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
| **Total** | **490** | **8,211** | **29,017,107** | — | — |

Candidate 62's aggregate contains 29 valid narrow `PASS_SYNTHETIC` terminals,
19 durable `FAIL_SYNTHETIC` records, and zero incomplete roots. Candidate 64 may
not delete, rewrite, move, merge, reinterpret, or accept variance in any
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
command may use only the deterministic project-local fake firewall/policy/
service/profile backend and harmless synthetic-child lifecycle frozen in
Candidate 64.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 225,854-byte phase
   document at SHA-256
   `133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2`
   and normalizes to the 225,740-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 64 state roots, and reparse entries are absent;
7. `reports/ir-s1-boundary` contains all eleven exact preserved aggregates as
   exactly 490 admitted roots, with no variance;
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

Candidate 64 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 64 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 64 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 64 runtime evidence. Only in that narrow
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
- produced project-local Candidate 64 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  eleven preserved aggregates remained exact;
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
raw/private access; `M:` or any outside-root path; dependency or environment
changes; elevation or UAC; real NetSecurity, firewall, filter, BFE, service,
profile, or policy-store access; real-gate or IR-R1 launcher activation; ACL,
owner, registry, scheduled-task, startup, persistent process-security, or other
host mutation; migration or cutover; IR-R1 authority/freeze artifacts;
Checkpoint 3C; `IR-A1`; Phase 6 or later; brokerage connectivity;
recommendations; orders; or trades.

If an excluded or unclear action would be required, the attempt must stop. No
offline result authorizes a real firewall boundary, live retrieval, or other
Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git and
nine-file identity reconciliation, ordered-manifest identity, all eleven
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 64.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
