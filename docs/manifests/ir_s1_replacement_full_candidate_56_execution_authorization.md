# IR-S1 Replacement Full Candidate 56 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-04`
**Governance recording timestamp:** `2026-10-04T09:08:24-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 56 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `3736188bb6869b42445bb221a8065bfb5a41ac08`
**Accepted candidate parent:** `f805e2c1055840ed4c031b4d1c607e725f91e164`
**Accepted candidate tree:** `be200a6a1f2b58398d17f8fb799eb223e3103472`
**Acceptance commit:** `0a7b1729d45a61a3c0bc3ecb4c064d919b9b6fe7`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `5D251FBBF0703BADD484B685D0808E305BB0560ED0E845DA6E5B3ACACE781467`
**Accepted normalized phase template:** 206,457 bytes / SHA-256 `7987679335621B3BE6CDC5DB382DB7F4E576DA001B1B86FD356D08AFF691C818`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 56's exact static approval and acceptance, the exact candidate
commit, acceptance commit, ordered-manifest identity, sole command, one-attempt
semantics, and exclusions were stated. The user then stated exactly:

> ok please continue. ok, listen. I am heading out for the day. If you have to
> change the initial "rules" we had you're going to have to. I have 14% left of
> credits and I want to come home today with 0% remaining so I can reset the
> usage and have you continue working. Please just keep moving forward and
> don't stop until I run out of credits. The only reason for you to stop is if
> something irreversible or very difficult to reverse is going to occur

In that immediate exact context, this separately authorizes one bounded
offline execution of only the exact Candidate 56 bytes identified by the
candidate commit, acceptance commit, and ordered-manifest digest above. It
does not authorize a working-tree variant, a prior candidate, a substitute
implementation, or any Tier 1 contact.

The direction to continue governs later reversible project-local offline Phase
3 work after Candidate 56 reaches a terminal result. It does not change the
permanent project boundaries or create standing live, external, destructive,
host-security, protected-data, `M:`, network, later-checkpoint, or brokerage
authority. Any irreversible or difficult-to-reverse action remains a mandatory
stop requiring a new exact decision.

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
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,345 | `02916016E2F3443EE2915EEE174BC7C055820A51B3D8146DB8B4B4141193E302` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,667 | `A59BEA06FA4E1DC9043B96EEFF7C87BF6B2AD7836E73A242C1017926589619C3` |
| `tests/test_ir_s1_boundary_adversarial.py` | 221,710 | `71C4775C3B5636FE04DAAE3D544C10ED55C543CE813855B901DCACF47FD94434` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 281,226 | `E5ED88355CE12040F7927B48307388CCA9737A0EECB9070F0C5D4B2B6235B8F4` |
| `src/mrie/doctor.py` | 69,337 | `61094C5BC3A214C245BC87E483B390515A01358B7E9382551ACDD0802B7D0E9C` |
| `tests/test_cli.py` | 12,896 | `5DF181DA68AC23DB2E12BB2265CE09176842590F09B68ECA59713E098C0F0648` |
| `tests/test_doctor.py` | 55,895 | `BA01D62C7FF1415877295018838E116233ACF38F27EBF2BCD3E432FF09DFC020` |
| `tests/test_ir_s1_synthetic_gate.py` | 411,470 | `6D167E96B1DB398DCB8E6A250C5D6EC570A135DD3EC0353EDC1BE7006BB9D275` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace to exactly 1,175 UTF-8 bytes at SHA-256
`5D251FBBF0703BADD484B685D0808E305BB0560ED0E845DA6E5B3ACACE781467`.
Any candidate-byte change invalidates this authority and requires a new
freeze, fresh independent exact-byte review, new acceptance, and new
authorization.

## Earlier-candidate and preserved-evidence boundary

All rejected candidates remain prohibited from execution. Candidates 9, 10,
14, 16, 21, 24, 25, 33, 34, 36, 41, 43, 48, 49, 53, and 55 remain retired
after distinct failed attempts and must not be rerun. This authorization does
not reopen, transfer, retry, diagnose, substitute, or alter any earlier
disposition.

Candidate 56 may read and retain only these six exact disjoint aggregates
under `reports/ir-s1-boundary`:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 / serializer-and-regression failure | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |

The combined admitted set is exactly 246 roots, 2,401 files, and 7,255,521
evidence bytes. Candidate 56 may not delete, rewrite, move, merge, reinterpret,
or accept variance in any aggregate.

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
Candidate 56.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is `HEAD`;
3. Git is completely clean, with no staged, unstaged, or untracked change;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line normalizes to the frozen 206,457-byte
   phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
   residue are absent;
7. `reports/ir-s1-boundary` contains all six exact preserved aggregates as
   exactly 246 admitted roots, with no variance;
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

Candidate 56 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 56 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 56 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 56 runtime evidence. Only in that narrow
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
- produced project-local Candidate 56 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  six preserved aggregates remained exact;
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
and nine-file identity reconciliation, ordered-manifest identity, all six
preserved-evidence identities, runtime residues, and authority disposition.
Record the outcome in governance and Git without rerunning Candidate 56.

If the exact offline sequence succeeds, its post-execution identities and
evidence require fresh independent exact-byte review at GPT-5.6 Sol / Ultra.
Success alone does not authorize a real firewall boundary, live retrieval,
Tier 1 action, IR-R1, Checkpoint 3C, `IR-A1`, or a later phase.
