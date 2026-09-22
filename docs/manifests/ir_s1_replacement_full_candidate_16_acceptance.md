# IR-S1 Replacement Full Candidate 16 — User Acceptance and Offline Execution Authorization

**User decision date:** `2026-09-22`
**Governance recording timestamp:** `2026-09-22T14:43:18-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 16 — Unexecuted Static Candidate`
**Accepted candidate commit:** `71c8dc4c2eb82a169cfa4b2c8f3acf5bed5809eb`
**Review-evidence commit:** `b5cfe3d092c68f9c9cc03fe00348dfdc8b608377`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_ACCEPTED / AUTHORIZED_FOR_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED`
**Authority status:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`

## User decision

After receiving the exact Candidate 16 review verdict, ordered-manifest identity,
and requirement for explicit acceptance before execution, the user replied:

> I explicitly accept the exact Candidate 16 bundle above so acceptance can be
> recorded before bounded offline execution.

This message explicitly accepts the exact reviewed Candidate 16 identities and
allows only the bounded offline execution after this governance record is completed
and committed. It does not accept any working-tree variant, Candidate 15 byte, or
substitute implementation.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `6DEF222B4DD2CF3F9158D6183D7B85B84397B297C9FF2EF71EA0C4D08512C9C7` |
| `scripts/check.ps1` | 19,975 | `BFAC85BAFD67593AB9590DBBCA378A2C5F4BE284FA2FEC060B26BEE63A970226` |
| `scripts/security_check.ps1` | 226,066 | `C8CC9E8AA2488703BA9FD76289C406BDE9A3EA29D0839966CE7F99B4887829C6` |
| `src/mrie/doctor.py` | 37,563 | `31D2E29569FC5389C653E0FBFC810440B3D85C9E1D2977604EBA6FD2ADE6F709` |
| `tests/test_cli.py` | 12,444 | `A63D77502C04B7967AE629A725F8720113DD237810B8167584E9E3DE1550BA18` |
| `tests/test_doctor.py` | 38,334 | `2E03643B3EF53C4DC3300A857CF70CA3E3694F91E2E771E80907670E04A5E3B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 48,971 | `15748498B1D644E583BC23E3C4392FF49C1AA53EDF274600594566B9AA649FC0` |

The exact identities and ordered digest were revalidated against the clean
review-evidence commit immediately before this record was created. The review-
evidence commit changes only governance documentation relative to the accepted
candidate commit; all nine accepted bytes remain identical.

## Authorized bounded next step

This decision authorizes only the active checkpoint's Tier 2/3 offline sequence:

1. run the exact accepted command
   `powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`;
2. use only the deterministic project-local fake firewall/policy/service/profile
   backend and harmless synthetic child commands frozen in Candidate 16;
3. run the governed `REHEARSE_TOOL` success, deterministic-repeat, adversarial,
   focused-test, doctor, and complete-gate sequence reached by that exact command;
4. write only the disposable project-local synthetic evidence already allowed by
   `docs/CURRENT_PHASE.md`;
5. require `PASS_SYNTHETIC`, `PROJECT_LOCAL_FAKE`, and both authority domains as
   `NOT_GRANTED / NOT_CONSUMED`; and
6. stop after evidence capture and form a new exact post-execution review bundle.

Execution may begin only after this acceptance record is committed and the exact
nine identities and clean worktree are reconfirmed. No part of the execution
sequence was run while recording acceptance.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, or host-security authority. It
does not authorize network or source contact; DNS, socket, HTTP, or connectivity
probing; Yahoo or any other provider access; a second vintage; live raw/private
access; reading `data/raw/yahoo` or `data/private`; any access to `M:`; dependency
or environment changes; elevation or UAC; real NetSecurity, firewall, filter, BFE,
service, profile, or policy-store access; real-gate or IR-R1 launcher activation;
ACL, owner, registry, scheduled-task, persistent process-security, or other host
mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or
later; brokerage connectivity; recommendations; orders; or trades.

Candidate 9, Candidate 10, and Candidate 14 remain separately `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidates 11
through 13 and Candidate 15 remain rejected, unexecuted, not accepted, and never
executable. Candidate 16 acceptance does not revive or relabel any prior candidate.

If the bounded offline execution requires any excluded or unclear action, it must
stop. Its result will require fresh independent exact-byte review before it can
support any later decision and cannot itself authorize a real firewall boundary,
live retrieval, or any other Tier 1 action.
