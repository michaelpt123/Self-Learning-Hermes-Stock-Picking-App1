# IR-S1 Replacement Full Candidate 59 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-05`
**Governance recording timestamp:** `2026-10-05T07:11:38-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 59 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `108ee14a06977d1414fb3d1e769593c17b6c741a`
**Accepted candidate parent:** `e03b047c8a92f34464975fde48899a072403b87d`
**Accepted candidate tree:** `4b9a3367eb3858f08688b4d7fd940ffde1c04b8d`
**Acceptance commit:** `aed39dbad6147accdef2b8c51d394120a7acf3ce`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `EB5F7862C0A677EB6C72F3DF20C3404A5B1C0DEE7813090C64B09BEF4C2997EC`
**Accepted normalized phase template:** 215,690 bytes / SHA-256 `3028F0776EFCEC5389B1D41EC8F57B85CEAF863EFDF666C4F9E5AA8A905FC4D3`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 59's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, and exclusions were stated. The user then stated exactly:

> continue

In that immediate exact context, this separately authorizes one bounded
offline execution of only the exact Candidate 59 bytes identified by the
candidate commit, acceptance commit, and ordered-manifest digest above. It
does not authorize a working-tree variant, a prior candidate, a substitute
implementation, or any Tier 1 contact.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
clean `HEAD`, and every preflight below must pass, before execution starts. No
test, project script, gate, Doctor, entry path, harness, coordinator, broker,
fake backend, synthetic child, rehearsal lifecycle, or compiler may run while
this authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,866 | `E8BD9A74A166A507B51D490B5749AF6DAA0FF2E06F306BFC12649B540011A0C1` |
| `scripts/ir_r1_no_egress_broker.ps1` | 372,476 | `5B966056E9002A4B0DF2620326A49BA9FE4240F63A3073654FB7C5F745421718` |
| `tests/test_ir_s1_boundary_adversarial.py` | 269,749 | `BB06289E6B655B2F1118DE23C2D465EDAEDDFFB383336376D72BD2F76E00E593` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 334,673 | `EB49FE72B77FD6BDA98A6F100285B1D98D7EE9B7D206F79FFF58C3CE61C15B61` |
| `src/mrie/doctor.py` | 73,814 | `A3356DB5BA2D12D083C0A550ADC4A6816AA6BB19A9CBBE6567E3BC94E0DFB1A4` |
| `tests/test_cli.py` | 12,896 | `795448C46D0F3F83A46C66D23C798B4617E4760A9E4B2E5AB63CB59FED4F4DFC` |
| `tests/test_doctor.py` | 57,031 | `87201EDC17C30789023BC4F2D25469F6BDF22114815D2427AAC554AF4046E75E` |
| `tests/test_ir_s1_synthetic_gate.py` | 469,417 | `4B87239634429F44CA7E5CE73B3E33167E00D6B45FEE9DFB56856B1EF27DB480` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`EB5F7862C0A677EB6C72F3DF20C3404A5B1C0DEE7813090C64B09BEF4C2997EC`.
Any candidate-byte change invalidates this authority and requires a new
freeze, fresh independent exact-byte review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, and 57 remain
retired after distinct failed attempts and must not be rerun. Candidate 58
remains rejected, unexecuted, not accepted, and prohibited from execution.
This authorization does not reopen, transfer, retry, diagnose, substitute, or
alter any earlier disposition.

Candidate 59 may read and retain only these eight exact disjoint aggregates
under `reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 / focused-gate failure | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| Candidate 56 / focused-gate failure | 49 | 909 | 3,528,563 | 200,080 | `7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F` |
| Candidate 57 / focused-gate failure | 49 | 1,165 | 4,200,161 | 257,582 | `D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312` |
| **Total** | **344** | **4,475** | **14,984,245** | — | — |

Candidate 59 may not delete, rewrite, move, merge, reinterpret, or accept
variance in any aggregate. None is promoted to complete synthetic proof.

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
Candidate 59.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line normalizes to the frozen 215,690-byte
   phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all eight exact preserved aggregates as
   exactly 344 admitted roots, with no variance;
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

Candidate 59 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 59 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 59 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 59 runtime evidence. Only in that narrow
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
- produced project-local Candidate 59 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  eight preserved aggregates remained exact;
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
owner, registry, scheduled-task, startup, persistent process-security, or
other host mutation; migration or cutover; IR-R1 authority/freeze artifacts;
Checkpoint 3C; `IR-A1`; Phase 6 or later; brokerage connectivity;
recommendations; orders; or trades.

If an excluded or unclear action would be required, the attempt must stop. No
offline result authorizes a real firewall boundary, live retrieval, or other
Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git
and nine-file identity reconciliation, ordered-manifest identity, all eight
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 59.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
