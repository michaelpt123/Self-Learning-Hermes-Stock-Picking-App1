# IR-S1 Replacement Full Candidate 62 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-09`
**Governance recording timestamp:** `2026-10-09T20:07:49.169-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 62 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `c2de958e3f70a97dcf4722534a19daf82c9928b7`
**Accepted candidate parent:** `1035c06c51992e3884112e780cc269459291c87c`
**Accepted candidate tree:** `8d85ac6b69f657293aeda485a97ae8a94c2651af`
**Acceptance commit:** `92bdf926a96d47312af005fa75f6a843c6360cf8`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `FC2E3A3DF818AF6FF026025DFF14B6CBF959A30E901919FA706A9F905727870A`
**Accepted normalized phase template:** 223,412 bytes / SHA-256 `94877233EADCEE6E3777CE9F532F7416F3D70FA1A0B5E64FE46D92BA5EFF83BC`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 62's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, and exclusions were stated. The user then stated exactly:

> continue

In that immediate exact context, and consistently with the established
Candidate 60 authorization convention, this separately authorizes one bounded
offline execution of only the exact Candidate 62 bytes identified by the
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
| `scripts/invoke_ir_r1_offline_verification.ps1` | 240,891 | `7B5D4C24DF849CE4CC9AC740F36C8D35D6E4B44A9F7D88F9A4C18EE52C1303DF` |
| `scripts/ir_r1_no_egress_broker.ps1` | 426,633 | `F3775F4F81652F8155A81E09142FD802426E9B266DED91968E8E9E3F46DF729D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 372,254 | `781136569FD4BF4D300D9CAE774BE23BDE12EB26DCC6A5557C23C4D82DE685A8` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 451,012 | `5F08D3299B8E50F222FDE06B3E4882F08CD00A48BDB4A802A1ED25258AE4A765` |
| `src/mrie/doctor.py` | 79,824 | `B588709264F01B940177DC9F169E209CC84859F08FD6329CE392339CA4A0699F` |
| `tests/test_cli.py` | 12,896 | `8B179BE56132189FE5CF105FF2D9E030237023C3DF33C8775F6EBB56E1C8645C` |
| `tests/test_doctor.py` | 58,118 | `3737AFBB4C32DC7E1A0B3B73A354D17BCAB81C13ED2F7654C0E81509316828EA` |
| `tests/test_ir_s1_synthetic_gate.py` | 610,257 | `1AC1CCCD58279DB7D0AAD8BD2C074E4C85DEDB3B38197895D10C4E69DCAA95E6` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`FC2E3A3DF818AF6FF026025DFF14B6CBF959A30E901919FA706A9F905727870A`.
Any candidate-byte change invalidates this authority and requires a new
freeze, fresh independent exact-byte review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, 55, 56, 57, 59, and 60
remain retired after distinct failed attempts and must not be rerun. Candidate
61 remains rejected, unexecuted, not accepted, and prohibited from execution.
This authorization does not reopen, transfer, retry, diagnose, substitute, or
alter any earlier disposition.

Candidate 62 may read and retain only these ten exact disjoint aggregates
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
| Candidate 60 / focused-gate failure | 49 | 1,233 | 4,436,611 | 273,022 | `21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D` |
| **Total** | **442** | **6,893** | **23,663,732** | — | — |

Candidate 62 may not delete, rewrite, move, merge, reinterpret, or accept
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
Candidate 62.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line normalizes to the frozen 223,412-byte
   phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all ten exact preserved aggregates as
   exactly 442 admitted roots, with no variance;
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

Candidate 62 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 62 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 62 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 62 runtime evidence. Only in that narrow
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
- produced project-local Candidate 62 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  ten preserved aggregates remained exact;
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
and nine-file identity reconciliation, ordered-manifest identity, all ten
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 62.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
