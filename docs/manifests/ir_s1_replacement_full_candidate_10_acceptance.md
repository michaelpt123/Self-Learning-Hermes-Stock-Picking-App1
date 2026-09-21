# IR-S1 Replacement Full Candidate 10 — User Acceptance and Offline Execution Authorization

**User decision date:** `2026-09-21`
**Governance recording timestamp:** `2026-09-21T16:54:24-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 10 — Unexecuted Static Candidate`
**Accepted candidate commit:** `5647d55865c27d8ad3ca10c5c8061ede821e353e`
**Review-evidence commit:** `0a4ec0872e07395835cddac1b4c2f09001e00b26`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_ACCEPTED / AUTHORIZED_FOR_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED`
**Authority status:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`

## User decision

After receiving the exact Candidate 10 review verdict, ordered-manifest identity,
and requirement for explicit acceptance before execution, the user replied:

> ok, this exact Candidate 10 bundle is explicitly accepted

The user then supplied the separate execution direction:

> you can continue with the direct execution after you complete

This decision explicitly accepts only the exact reviewed Candidate 10 identities
and ordered bundle digest recorded below. It does not accept an earlier Candidate
10 working tree, any Candidate 9 byte, or any substitute implementation.

Together, the messages accept the candidate and direct the bounded offline execution
after this governance record is completed and committed. The accepted bytes may not
be edited or substituted. Any candidate-byte change invalidates this acceptance
target and requires a new freeze, fresh review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,164 | `CB9AAE1208B24868E591208C4C6A1B8B6B2246CDBD1D35594B31BCAE37C7B0C9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,059 | `4744086A1F824267B96526DB9FF5903C21CBE5BDA2A95DA5BA02AA5D4F2D1414` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `E9C3E1FBE9138193D46338DD17392A92F6690A7EB96EAD13B8A363DA0F054035` |
| `scripts/check.ps1` | 19,623 | `F462E2F36841149267D5D0F936DB24B9D7DB996FC711E234B9595BE2EB69AB8E` |
| `scripts/security_check.ps1` | 222,071 | `7F8FB855EAD8F7EB720F835CF36A762D9696BEF853896EBB0D84BEA0AA33928B` |
| `src/mrie/doctor.py` | 37,146 | `C54066556B6C8E23CFC86A8BD852F380B695500E0C6215D328986B146C97E8CF` |
| `tests/test_cli.py` | 12,444 | `43AF53515B36521737B107D155725C67A0C6FB6341CA33C90FF7D615D4608859` |
| `tests/test_doctor.py` | 37,956 | `A07CBF160DB2BB01785856D9B2DD877F0EFA21793530B9486C527C6340197F9C` |
| `tests/test_ir_s1_synthetic_gate.py` | 40,209 | `6101CB61B17F7CACD113671FFEF3CEA740CD77977BB1BC65B42607893A36FE0F` |

The identities and ordered digest were revalidated against a clean worktree at
review-evidence commit `0a4ec0872e07395835cddac1b4c2f09001e00b26`
immediately before this record was created.

## Authorized bounded next step

This decision authorizes only the active checkpoint's Tier 2/3 offline sequence:

1. run the exact accepted command
   `powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`;
2. use only the deterministic project-local fake firewall/policy/service/profile
   backend and harmless synthetic child commands already frozen in Candidate 10;
3. run the governed `REHEARSE_TOOL` success, deterministic-repeat, adversarial,
   focused-test, doctor, and complete-gate sequence reached by that exact command;
4. write only the disposable project-local synthetic evidence already allowed by
   `docs/CURRENT_PHASE.md`;
5. require `PASS_SYNTHETIC`, `PROJECT_LOCAL_FAKE`, and both authority domains as
   `NOT_GRANTED / NOT_CONSUMED`; and
6. stop after evidence capture and form a new exact post-execution review bundle.

Execution may begin only after this acceptance record is committed. No part of the
sequence was run while recording acceptance.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, or host-security authority. It
does not authorize network or source contact; DNS, socket, HTTP, or connectivity
probing; Yahoo or any other provider access; a second vintage; live raw/private
access; reading `data/raw/yahoo` or `data/private`; any access to `M:`; dependency or
environment changes; elevation or UAC; real NetSecurity, firewall, filter, BFE,
service, profile, or policy-store access; real-gate or IR-R1 launcher activation;
ACL, owner, registry, scheduled-task, persistent process-security, or other host
mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or
later; brokerage connectivity; recommendations; orders; or trades.

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidate 10 acceptance does not revive
Candidate 9 or convert its failed attempt into evidence.

If a later exact offline execution requires any excluded or unclear action, it must
stop. Its result will require fresh independent exact-byte review before it can
support any later decision and cannot itself authorize a real firewall boundary,
live retrieval, or any other Tier 1 action.
