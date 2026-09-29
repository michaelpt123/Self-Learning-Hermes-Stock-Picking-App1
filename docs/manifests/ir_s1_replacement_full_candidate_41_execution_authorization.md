# IR-S1 Replacement Full Candidate 41 — Bounded Offline Execution Authorization

**User decision date:** `2026-09-29`
**Governance recording timestamp:** `2026-09-29T08:19:36-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 41 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `9e3ef8e5fc0f341447a713d9d22bdec982616eb0`
**Acceptance commit:** `9e2b2063eebef070a54eca4fd6ca2e6253c632ad`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F`
**Accepted normalized phase template:** 172,166 bytes / SHA-256 `8EDBFCDA7D39B6F788012F22451CA8F17B47E46E99E395E176C5164B4D8CB9EC`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 41's exact static approval and acceptance had been recorded
with execution expressly withheld, the user stated exactly:

> moving forward, me telling you to continue is my approval. I separately authorize one exact bounded offline Candidate 41 execution of powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification against accepted commit 9e3ef8e5fc0f341447a713d9d22bdec982616eb0 and manifest SHA-256 98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F.

This decision authorizes one bounded offline execution of only the exact
Candidate 41 bytes identified by the candidate commit, acceptance commit, and
ordered-manifest digest above. It does not authorize a working-tree variant, a
prior candidate, or a substitute implementation.

The user's prospective `continue` convention can apply only when the exact next
bounded action and its controlling identities have already been stated in the
immediately preceding context. It does not create standing Tier 1, live,
external, destructive, host-security, or brokerage authority and cannot
override a project-local requirement for a separately identified exact action.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry are
committed together. That documentation-only authorization commit must be
`HEAD`, and the preflight below must pass, before execution starts. No test,
project script, gate, doctor, entry path, harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle may run while this
authorization is being recorded.

## Exact authorized identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 51,598 | `EF2A7A16C647B562E9051741DB03B20CA6DAC01EB86DCEA83331C32F98409E84` |
| `tests/test_cli.py` | 12,896 | `3F1220D3071FAF758E7CDCDE92EA25A6823AA51E2DC0BC2D19A2ABB1E53D450D` |
| `tests/test_doctor.py` | 54,139 | `FC91029FFC1D4AF7AE4628D4469606205533368AE842E748E0262D1B9E557A33` |
| `tests/test_ir_s1_synthetic_gate.py` | 359,409 | `66F09F49A10D6069908F209BE5175BBF20A4EB8252D79F051D97F8FEE1A8FE13` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order, using keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It must reconstruct to exactly 1,175 bytes at
SHA-256
`98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte static review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

Candidates 9, 10, 14, 16, 21, 24, 25, 33, 34, and 36 remain retired after
their distinct failed attempts and must not be rerun. Candidates 11–13, 15,
17–20, 22, 23, 26–32, 35, and 37–40 remain rejected and must never execute.
This Candidate 41 authorization does not reopen, transfer, retry, diagnose,
substitute, or otherwise alter any earlier candidate disposition.

Candidate 33's and Candidate 34's incomplete rehearsal roots are immutable
failure evidence, not `PASS_SYNTHETIC` evidence. Candidate 41 may read and
retain only both exact disjoint aggregates under `reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

The combined admitted set is exactly 98 roots. Candidate 41 may not delete,
rewrite, move, merge, reinterpret, or accept any variance in either aggregate.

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
frozen in Candidate 41.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact Candidate 41 authorized lifecycle line normalizes to the frozen
   172,166-byte phase template and exact digest above;
6. `.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent;
7. `reports/ir-s1-boundary` contains both exact preserved aggregates identified
   above as exactly 98 admitted roots, with no variance;
8. the accepted dependency lock and project-local environment are unchanged;
   and
9. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, or environment
component may be repaired, edited, substituted, removed, or repinned under
this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. Under
`docs/OPERATING_MODEL.md`, it creates and consumes no Tier 1 authority.

Candidate 41 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 41 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 41 is permitted.

A tool runner's failure to create the PowerShell process, before PowerShell or
any project code starts, is not Candidate 41 runtime evidence. In that narrow
case only, the identical command may be launched through an approved non-
elevated runner after the same preflight passes again. Elevation and UAC remain
prohibited. Once PowerShell or project code starts, this pre-start exception no
longer applies.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 68-selector focused gate with exactly 68 passes and no
  skip, xfail, or deselection;
- passed the post-focused security check, full offline pytest and unchanged
  90% statement and branch coverage floors, Ruff, format, strict mypy, module
  and console doctor/warehouse checks, and final security check;
- produced project-local synthetic evidence under `reports/ir-s1-boundary`
  whose Candidate 41 terminal records state `PASS_SYNTHETIC`, `REHEARSE_TOOL`,
  and `PROJECT_LOCAL_FAKE`, while leaving both preserved failure aggregates
  exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both
  consumed flags false;
- recorded no elevation, real firewall access, host mutation, external-
  connectivity probe, network contact, or protected-source access; and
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
nine-file identity reconciliation, ordered-manifest identity, both preserved-
evidence identities, runtime residues, and authority disposition. Record the
outcome in governance and Git without rerunning Candidate 41.

If the exact offline sequence succeeds, its post-execution identities and
evidence require a fresh independent exact-byte review at the highest available
model capability and effort. Success alone does not authorize a real firewall
boundary, live retrieval, Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a
later phase.
