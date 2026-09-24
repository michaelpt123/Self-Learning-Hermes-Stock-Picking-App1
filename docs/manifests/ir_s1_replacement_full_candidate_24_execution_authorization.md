# IR-S1 Replacement Full Candidate 24 — Bounded Offline Execution Authorization

**User decision date:** `2026-09-24`
**Governance recording timestamp:** `2026-09-24T16:09:45-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 24 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `eb9615edb4106ca6cf130dd4b2f0d44051a2acd0`
**Review-evidence commit:** `e9fdc9d4e0d861c8bb50da9b8e5cf8f735d72ad0`
**Acceptance commit:** `8a7eb71cd3bca527d8ccc1820d0697755a8a2078`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 24's exact static approval and acceptance had been recorded with
execution expressly withheld, the user stated exactly:

> I separately authorize the exact bounded offline IR-S1 execution.

This separate decision authorizes one bounded offline execution of only the exact
Candidate 24 bytes identified by the candidate commit, review-evidence commit,
acceptance commit, and ordered-manifest digest above. It does not authorize a
working-tree variant, a prior candidate, or a substitute implementation.

The authorized command may begin only after this record, the corresponding current-
phase and project-memory updates, and the append-only timeline entry are committed
together. That documentation-only authorization commit must be `HEAD`, and the
preflight below must pass, before execution starts. No test, project script, gate,
doctor, entry path, harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle may run while this authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5D47E0FCE79F53B678C46EBE02B14EAACCF588FE917740E2B900E0FC9806080E` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 231,675 | `E6BF6ED3BFBD7978ACDE13F8E1DE13763631B5D7A0804B3128DF45D0B95E40F0` |
| `src/mrie/doctor.py` | 38,145 | `9575934C91AED7734BD08A3BCF0BC868BBBC74A203541250A4FACE3FAFC2DD0B` |
| `tests/test_cli.py` | 12,444 | `A07DD45B9C39B8FC4540F46F01E47200ECE30133C1C20AA60BC5BBDD22067064` |
| `tests/test_doctor.py` | 38,883 | `21340AE7B957CEA881CBD28A54CD7AC841BFCFCEE6C6132DC71E1A285377897E` |
| `tests/test_ir_s1_synthetic_gate.py` | 84,826 | `C3FE39A829DAA3B3CB81EC996ABB8D149E576DDB811B79FF23F8B40848FECD9D` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order, using keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It must reconstruct to exactly 1,174 bytes at SHA-256
`6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new authorization.

## One exact permitted command

The only permitted runtime command is the following exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory test,
standalone security check, doctor command, direct candidate entry, contract harness,
or alternate invocation may be added or substituted. The command may use only the
deterministic project-local fake firewall/policy/service/profile backend and the
harmless synthetic-child lifecycle frozen in Candidate 24.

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

Candidate 24 receives one exact runtime attempt. Once Windows PowerShell or project
code begins the accepted command, every terminal result closes that attempt. A
failure must be preserved accurately; Candidate 24 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 24 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or any
project code starts, is not Candidate 24 runtime evidence. In that narrow case only,
the identical command may be launched through an approved non-elevated runner after
the same preflight passes again. Elevation and UAC remain prohibited. Once
PowerShell or project code starts, this pre-start exception no longer applies.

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
- recorded no elevation, real firewall access, host mutation, external-connectivity
  probe, network contact, or protected-source access; and
- proved bounded child termination, fake-backend disposition, cleanup, and complete
  evidence-inventory integrity.

The attempt must stop on any nonzero exit, thrown gate failure, incomplete output,
unexpected candidate or Git mutation, authority or backend mismatch, missing
`PASS_SYNTHETIC`, surviving child, cleanup uncertainty, unexpected evidence, or
invalid evidence inventory. It must also stop immediately if proceeding would
require any excluded or unclear action. No rerun may be used to reconstruct missing
output or evidence.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
start time, duration, exit code, complete available output, stop point, Git and
nine-file identity reconciliation, ordered-manifest identity, synthetic evidence or
residue state, and prohibited-action reconciliation in
`docs/manifests/ir_s1_replacement_full_candidate_24_execution_outcome.md`. Update
`docs/CURRENT_PHASE.md`, `docs/PROJECT_MEMORY.md`, and the append-only timeline in
the same outcome-recording change.

A successful result remains synthetic runtime evidence only. It requires an exact
post-execution evidence bundle and fresh independent highest-capability exact-byte
review before it can support any later decision. It does not close IR-S1 and does
not authorize a real firewall proof, IR-R1, source contact, or any Tier 1 action.

## Explicit exclusions

This decision grants no live, external, real-host-security, or Tier 1 authority.
It does not authorize network or source contact; DNS, socket, HTTP, or connectivity
probing; Yahoo or another provider; a second vintage; reading `data/raw/yahoo` or
`data/private`; any `M:` access; dependency or environment changes; elevation or
UAC; real NetSecurity, firewall, filter, BFE, service, profile, or policy-store
access; real-gate or IR-R1 launcher activation; ACL, owner, registry, scheduled-
task, persistent process-security, or other host mutation; raw-evidence deletion or
rewrite; an IR-R1 authority or freeze artifact; Checkpoint 3C; `IR-A1`; Phase 6 or
later; brokerage connectivity; recommendations; orders; or trades.
