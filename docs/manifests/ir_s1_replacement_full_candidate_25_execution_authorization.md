# IR-S1 Replacement Full Candidate 25 — Bounded Offline Execution Authorization

**User decision date:** `2026-09-24`
**Governance recording timestamp:** `2026-09-24T21:27:09-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 25 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `9054ea119d0ed65e57b09e509eb67cbfe8f9eae9`
**Review-evidence commit:** `eab23224fb662dccc4e430a2b18e2261c4b880ab`
**Acceptance commit:** `3a97749ee0557960522af0254f6c36aaae625fbd`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 25's exact static approval and acceptance had been recorded with
execution expressly withheld, the user stated exactly:

> I separately authorize Candidate 25’s exact bounded offline IR-S1 execution.

This separate decision authorizes one bounded offline execution of only the exact
Candidate 25 bytes identified by the candidate commit, review-evidence commit,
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
| `scripts/security_check.ps1` | 234,527 | `BFDC07C519EB8A226A5A336EE93FE94A2B6C1C1A9B48B02CCE83E776D34984A9` |
| `src/mrie/doctor.py` | 38,414 | `AF455775C61C248C06283C80F0F08A2BF5D1AD576F49752AFD987A292E9CA748` |
| `tests/test_cli.py` | 12,444 | `598DFB0AD1B25E85F6FB0DC5918B14C869A6FB3246EC6A0768709A3B690C2C40` |
| `tests/test_doctor.py` | 40,817 | `03068DC223C8B8CC8A152EF3E0805D6707E03E409BB858E0927A0639D350F7B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 91,180 | `B9CC9E0030D35DD84C76DB42317DBDF3A4B13A2D49F64CF284432C7E035D7D7F` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order, using keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It must reconstruct to exactly 1,174 bytes at SHA-256
`C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new authorization.

## Candidate 24 boundary preserved

Candidate 24 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at exact 1,174-byte ordered-manifest
SHA-256 `6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`.
Its candidate-specific one-attempt authority is exercised and closed. This
Candidate 25 authorization does not reopen, transfer, retry, diagnose, substitute,
or otherwise alter Candidate 24's failed execution or never-rerun disposition.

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
harmless synthetic-child lifecycle frozen in Candidate 25.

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

Candidate 25 receives one exact runtime attempt. Once Windows PowerShell or project
code begins the accepted command, every terminal result closes that attempt. A
failure must be preserved accurately; Candidate 25 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 25 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or any
project code starts, is not Candidate 25 runtime evidence. In that narrow case only,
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
`docs/manifests/ir_s1_replacement_full_candidate_25_execution_outcome.md`. Update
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
