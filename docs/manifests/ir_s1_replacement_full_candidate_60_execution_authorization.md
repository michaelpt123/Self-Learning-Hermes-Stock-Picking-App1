# IR-S1 Replacement Full Candidate 60 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-05`
**Governance recording timestamp:** `2026-10-05T12:02:17.240-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 60 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `066c817329185e71a88130891d12111928c2f92c`
**Accepted candidate parent:** `da4fc64fcc474f7ba3dd49cdfc1423805a083c6b`
**Accepted candidate tree:** `1243d1be1e3a03969e2e7b19a6633ff0395bffff`
**Acceptance commit:** `8df67ef7861e33ff43ee6bd9d7a8302921e9252e`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `87B26D1092E1BBD319EA66CAD913A69113FC2CE6B4E14BB56D9D0108124A669F`
**Accepted normalized phase template:** 217,560 bytes / SHA-256 `F12012CDA3B9795B3F3ACFF735E6CD22A6F4B892E5F173DB6A141635AE22CD82`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 60's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, and exclusions were stated. The user then stated exactly:

> CONTINUE

In that immediate exact context, this separately authorizes one bounded
offline execution of only the exact Candidate 60 bytes identified by the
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
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,886 | `C8E723F443AE422C1EBB5E57F76D99383A7D8F10AC9E89D83D319DF664B4949F` |
| `scripts/ir_r1_no_egress_broker.ps1` | 373,878 | `F63D1A60723F9D4D24994E1A94C1FB9B6A77C2A9A57CAC62039B2A3E5BA4E857` |
| `tests/test_ir_s1_boundary_adversarial.py` | 275,070 | `63C87C6ABBA81488E48D1207752D2D17F6E28BE615B377C85FC6D933815C8E71` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 348,674 | `FB38B68F8D78E763E5FA35B717EE866355FA6705BF5CD62ECB3785E54603EBF2` |
| `src/mrie/doctor.py` | 75,984 | `8C00CA7A89EBA3B3F4EAA4B5EF034BC7A54924630810D1D5CE908B4DEF9E149A` |
| `tests/test_cli.py` | 12,896 | `C6A28EB9F636F8D6717EB81D7BD4A1301DA2985B3908DF38B4DD88C6FC2CF806` |
| `tests/test_doctor.py` | 57,408 | `B46CC4E9C21005FFB24C3554FA295BA1EE2A24759EDFBD83F6E0FA48A15062FA` |
| `tests/test_ir_s1_synthetic_gate.py` | 484,157 | `AD6D8D5DD117D257550AD92289243DE288E413E3E399DE08AD8884470DE6EF35` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`87B26D1092E1BBD319EA66CAD913A69113FC2CE6B4E14BB56D9D0108124A669F`.
Any candidate-byte change invalidates this authority and requires a new
freeze, fresh independent exact-byte review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, 57, and 59 remain
retired after distinct failed attempts and must not be rerun. Candidate 58
remains rejected, unexecuted, not accepted, and prohibited from execution.
This authorization does not reopen, transfer, retry, diagnose, substitute, or
alter any earlier disposition.

Candidate 60 may read and retain only these nine exact disjoint aggregates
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
| Candidate 59 / focused-gate failure | 49 | 1,185 | 4,242,876 | 262,030 | `6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D` |
| **Total** | **393** | **5,660** | **19,227,121** | — | — |

Candidate 60 may not delete, rewrite, move, merge, reinterpret, or accept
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
Candidate 60.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line normalizes to the frozen 217,560-byte
   phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all nine exact preserved aggregates as
   exactly 393 admitted roots, with no variance;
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

Candidate 60 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 60 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 60 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 60 runtime evidence. Only in that narrow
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
- produced project-local Candidate 60 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  nine preserved aggregates remained exact;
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
and nine-file identity reconciliation, ordered-manifest identity, all nine
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 60.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
