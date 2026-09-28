# IR-S1 Replacement Full Candidate 36 — User Acceptance Without Execution Authority

**User decision date:** `2026-09-28`
**Governance recording timestamp:** `2026-09-28T07:07:40-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 36 — Unexecuted Static Freeze`
**Accepted candidate commit:** `f887cd02ee78cdc5483de515d36010fd3661629d`
**Accepted candidate parent:** `4b3d386c190f92a5172a4eeb5df1c8b12dd1b61d`
**Accepted candidate tree:** `b2401ab7ebba6f25a9041ba1d0346e059f0868b6`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `376A449074469864495B8DB5A385DA25C8AFF329147BD8EE9A378986FA0A8C48`
**Fresh review completed:** `2026-09-28T06:44:02-04:00`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Fresh independent exact-byte review

A fresh independent GPT-5.6 Sol / Ultra read-only review used three independent
tracks plus root reconciliation. It verified the exact commit, sole parent,
tree, nine ordinary `100644` Git blobs, worktree identity, and ordered manifest
identified above. It also reconciled all nineteen declared static fingerprints,
the 54-function transparent AST corpus and exact session fixture, 66 dependency
edges, 68 unique focused selectors with the 15/53 synthetic/adversarial split,
38/76 coordinator/broker command inventories, coverage and omission policy,
governance anchors, both preserved failure-evidence aggregates, and the
security, no-egress, and no-authority boundaries.

The review returned:

`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

The review confirmed that both 13,813-byte retained-path class copies are
byte-identical at SHA-256
`E2EA82CE0741531841A363F8865C1CD35C0F743425C83208DAFF0770F50D9C70`.
The corrected implementation retains whether the first handle has write access
and adds write sharing only to the second identity open against such a retained
create/write handle, while preserving restrictive ordinary-file opens,
directory sharing, delete-sharing policy, identity checks, and error disposal.
It also confirmed the corrected exact fingerprints, maintained handoff
numbering, and unchanged Candidate 33 v1 and Candidate 34 v2 failure-evidence
aggregates.

Only permitted static/read-only checks ran. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle,
network/source access, protected-data access, or host-security surface ran. The
worktree remained clean and no new runtime residue existed.

## User decision

Immediately after receiving the exact approval verdict, commit identity,
manifest identity, and the stated next step to record the approval and accept
the exact commit and manifest, the user stated exactly:

> explicitly authorize recording this approval and accept the exact commit and manifest above.

In that direct context, this message authorizes governance recording of the
approval and accepts only exact Candidate 36 commit
`f887cd02ee78cdc5483de515d36010fd3661629d` and the exact 1,175-byte ordered
manifest identified above. It grants no offline execution authority and does
not make Candidate 36 executable.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte static review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 40,904 | `7DE8C8C92C047EE9FDE31280AEDFA4922BDF798E78C3AEA0977067BDF92A45CB` |
| `tests/test_cli.py` | 12,444 | `34681E931A2DD5E977AC1EDFB2B162C09D9DFC3D72C7D241E7F201F10734D2E2` |
| `tests/test_doctor.py` | 46,989 | `F0BA29C91E1FBD639890F8398E741BC4E46ED9D0803E8376E459D21774C131C2` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,487 | `310D136A11639F063C4A1D9C4A89990B29F6D69C03B1815948EC88B9EEB4C4DD` |

The exact identities and ordered digest were revalidated against the clean
accepted candidate commit before this record was created. This governance
record does not modify any of the nine accepted candidate files.

## Controlling no-execution boundary

Candidate 36 remains `UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE /
STATIC_ONLY`. This acceptance does not authorize the frozen offline verification
command, a test, project script, security or quality gate, doctor command,
candidate entry path, contract behavior harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or evidence capture.

Any future Candidate 36 execution requires a separate explicit user decision
that identifies the accepted candidate commit, exact 1,175-byte ordered-manifest
SHA-256, bounded command, and scope. That future authority must be recorded
before any execution begins. This record cannot be construed as that authority.

Candidate 35 remains `REJECTED / ONE_P1 / ONE_P2 / ONE_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED`. Candidates 33 and 34 remain
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. Candidate 36 acceptance does not revive or reuse any prior
candidate authority.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, host-security, or offline
execution authority. It does not authorize network or source contact; DNS,
socket, HTTP, or connectivity probing; Yahoo or any other provider access; a
second vintage; live raw/private access; reading `data/raw/yahoo` or
`data/private`; any access to `M:`; dependency or environment changes;
elevation or UAC; real NetSecurity, firewall, filter, BFE, service, profile, or
policy-store access; real-gate or IR-R1 launcher activation; ACL, owner,
registry, scheduled-task, persistent process-security, or other host mutation;
IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later;
brokerage connectivity; recommendations; orders; or trades.

Candidate 36 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No authority was consumed.
