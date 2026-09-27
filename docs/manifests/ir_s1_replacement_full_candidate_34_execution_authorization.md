# IR-S1 Replacement Full Candidate 34 — Bounded Offline Execution Authorization

**User decision date:** `2026-09-27`
**Governance recording timestamp:** `2026-09-27T09:27:17-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 34 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `23235686c229a2c9468b71d6bfe6f8ca54200cff`
**Acceptance commit:** `1cf7a94e6d45f0d2db7e3b50beb863becb2bf964`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `A74D7825D0A7456EE551B32127100692BDD4553759ABF1B8A550662596504D01`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 34's exact static approval and acceptance had been recorded with
execution expressly withheld, the user stated exactly:

> separately authorize Candidate 34’s exact bounded offline IR-S1 execution.

This separate decision authorizes one bounded offline execution of only the exact
Candidate 34 bytes identified by the candidate commit, acceptance commit, and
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
| `scripts/invoke_ir_r1_offline_verification.ps1` | 210,795 | `2BADCF70467C0BD0F96C9C100E3CAD8C796DCE06FA63AF5BDB11EB66F1AF3166` |
| `scripts/ir_r1_no_egress_broker.ps1` | 361,346 | `0A399A60F2AABF79B697ABDEF04E43AFF7AFA81C6737D434673719050872BA1F` |
| `tests/test_ir_s1_boundary_adversarial.py` | 203,011 | `B6C0E5779481C637D613DBE561F187D49BFD28024F161995E6286F7387CF9C17` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 242,106 | `0D52080635DEE69C246108689F9761B0C327ACDB16078DCD163B7948495986ED` |
| `src/mrie/doctor.py` | 40,412 | `EF2A1DFC39EB5D6CCBCF526D235319C1D5C0B15F21C79F980C05142D3B15387D` |
| `tests/test_cli.py` | 12,444 | `F73D743EB2A386674A76757B9CC9B1F4877984575B6889406EA1A9A2F48A9B3D` |
| `tests/test_doctor.py` | 45,809 | `D723E447C55FD0835AAF05130E1F3221B9B4085B11DC2B4BB946327CE7425D5C` |
| `tests/test_ir_s1_synthetic_gate.py` | 351,860 | `BFDE6F95FA3C25D16B9F21A1B93789079DD7C9DE44160F5721DFAFC816A9D74B` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order, using keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It must reconstruct to exactly 1,175 bytes at SHA-256
`A74D7825D0A7456EE551B32127100692BDD4553759ABF1B8A550662596504D01`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

Candidates 9, 10, 14, 16, 21, 24, 25, and 33 remain retired after their
distinct failed attempts and must not be rerun. Candidates 11–13, 15, 17–20,
22, 23, and 26–32 remain rejected and must never execute. This Candidate 34
authorization does not reopen, transfer, retry, diagnose, substitute, or
otherwise alter any earlier candidate disposition.

Candidate 33's 49 incomplete rehearsal roots are immutable failure evidence, not
`PASS_SYNTHETIC` evidence. Candidate 34 may read and retain only that exact
49-root / 98-directory / 294-file / 596,618-byte aggregate under
`reports/ir-s1-boundary`, whose exact 64,877-byte ordered compact content
manifest has SHA-256
`767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.
It may not delete, rewrite, move, reinterpret, or accept any variance in that
preserved aggregate.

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
frozen in Candidate 34.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. `.mrie-coverage-check.json` is absent;
6. `reports/ir-s1-boundary` contains Candidate 33's exact preserved aggregate
   identified above, with no additional root or byte variance;
7. the accepted dependency lock and project-local environment are unchanged; and
8. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No candidate
file, preserved failure artifact, dependency, or environment component may be
repaired, edited, substituted, removed, or repinned under this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. Under
`docs/OPERATING_MODEL.md`, it creates and consumes no Tier 1 authority.

Candidate 34 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 34 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 34 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or
any project code starts, is not Candidate 34 runtime evidence. In that narrow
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
  Candidate 34 terminal records state `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and
  `PROJECT_LOCAL_FAKE`, while leaving Candidate 33's preserved roots exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both consumed
  flags false;
- recorded no elevation, real firewall access, host mutation,
  external-connectivity probe, network contact, or protected-source access; and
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
nine-file identity reconciliation, ordered-manifest identity, preserved-evidence
identity, runtime residues, and authority disposition. Record the outcome in
governance and Git without rerunning Candidate 34.

If the exact offline sequence succeeds, its post-execution identities and
evidence require a fresh independent exact-byte review at the highest available
model capability and effort. Success alone does not authorize a real firewall
boundary, live retrieval, Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a
later phase.
