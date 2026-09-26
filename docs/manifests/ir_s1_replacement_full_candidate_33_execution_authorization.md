# IR-S1 Replacement Full Candidate 33 — Bounded Offline Execution Authorization

**User decision date:** `2026-09-26`
**Governance recording timestamp:** `2026-09-26T16:36:30-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 33 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `b52bb02406d579e74da2c7594d5bea9a1ab0d282`
**Acceptance commit:** `3d8f972b68e3ae35067858b707b152e5324b7a26`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `FD8653C7B783B0C1670E7C43F5C72CF8B9AD225A7259173C81304768BAD0B16A`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 33's exact static approval and acceptance had been recorded with
execution expressly withheld, the user stated exactly:

> I authorize Candidate 33’s exact bounded offline IR-S1 execution.

This separate decision authorizes one bounded offline execution of only the exact
Candidate 33 bytes identified by the candidate commit, acceptance commit, and
ordered-manifest digest above. It does not authorize a working-tree variant, a
prior candidate, or a substitute implementation.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry are
committed together. That documentation-only authorization commit must be `HEAD`,
and the preflight below must pass, before execution starts. No test, project
script, gate, doctor, entry path, harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle may run while this authorization is being
recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,841 | `715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 237,186 | `0213F121FE9B25665AD30E5D0F0D11DEEE55B24C8BA39A00400B24B0E7EE82C2` |
| `src/mrie/doctor.py` | 40,295 | `DA06154B5391E7DC8504D5CD4BDA68E4C555CE52C0B30D713A15F72518B5D321` |
| `tests/test_cli.py` | 12,444 | `943CFA767FBA7DEB6F7192A604F67768B2A6987ACBF6CD9ECA8D10CCF54D3005` |
| `tests/test_doctor.py` | 45,579 | `54DA814E69ECC8EC4D580A470E7522FC6A48D1F23F3BF646675C1D86D5C03A05` |
| `tests/test_ir_s1_synthetic_gate.py` | 347,496 | `EAAE7A1596BDA2F40A02AF0D08FFE54CD13AE247C10CAEAB09C96B0B53113CF7` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order, using keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It must reconstruct to exactly 1,175 bytes at SHA-256
`FD8653C7B783B0C1670E7C43F5C72CF8B9AD225A7259173C81304768BAD0B16A`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new authorization.

## Earlier-candidate boundary preserved

Candidates 9, 10, 14, 16, 21, 24, and 25 remain retired after their distinct
failed attempts and must not be rerun. Candidates 11–13, 15, 17–20, 22, 23, and
26–32 remain rejected and must never execute. This Candidate 33 authorization
does not reopen, transfer, retry, diagnose, substitute, or otherwise alter any
earlier candidate disposition.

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
frozen in Candidate 33.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. `.mrie-coverage-check.json` is absent;
6. `reports/ir-s1-boundary` is absent;
7. the accepted dependency lock and project-local environment are unchanged; and
8. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No candidate
file may be repaired, edited, substituted, or repinned under this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. Under
`docs/OPERATING_MODEL.md`, it creates and consumes no Tier 1 authority.

Candidate 33 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 33 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 33 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or
any project code starts, is not Candidate 33 runtime evidence. In that narrow
case only, the identical command may be launched through an approved
non-elevated runner after the same preflight passes again. Elevation and UAC
remain prohibited. Once PowerShell or project code starts, this pre-start
exception no longer applies.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact command:

- passed the frozen 68-selector focused gate with exactly 68 passes and no skip,
  xfail, or deselection;
- passed the post-focused security check, full offline pytest and unchanged 90%
  statement and branch coverage floors, Ruff, format, strict mypy, module and
  console doctor/warehouse checks, and final security check;
- produced project-local synthetic evidence under `reports/ir-s1-boundary` whose
  terminal records state `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and
  `PROJECT_LOCAL_FAKE`;
- recorded host-boundary and source authority as `NOT_GRANTED` with both consumed
  flags false;
- recorded no elevation, real firewall access, host mutation,
  external-connectivity probe, network contact, or protected-source access; and
- proved bounded child termination, fake-backend disposition, cleanup, and
  complete evidence-inventory integrity.

The attempt must stop on any nonzero exit, thrown gate failure, incomplete
output, unexpected candidate or Git mutation, authority or backend mismatch,
missing `PASS_SYNTHETIC`, surviving child, cleanup uncertainty, unexpected
evidence, or invalid evidence inventory. It must also stop immediately if
proceeding would require any excluded or unclear action. No rerun may be used to
reconstruct missing output or evidence.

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
nine-file identity reconciliation, ordered-manifest identity, runtime residues,
and authority disposition. Record the outcome in governance and Git without
rerunning Candidate 33.

If the exact offline sequence succeeds, its post-execution identities and
evidence require a fresh independent exact-byte review at the highest available
model capability and effort. Success alone does not authorize a real firewall
boundary, live retrieval, Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a
later phase.
