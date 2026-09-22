# IR-S1 Replacement Full Candidate 14 — User Acceptance and Offline Execution Authorization

**User decision date:** `2026-09-22`
**Governance recording timestamp:** `2026-09-22T08:58:57-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 14 — Unexecuted Static Candidate`
**Accepted candidate commit:** `24d722b9e0d5450ff0b1640f9bcbf3a584afc21c`
**Review-evidence commit:** `7671bf2126185b4d11b5222f83cb07c149833fbc`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_ACCEPTED / AUTHORIZED_FOR_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED`
**Authority status:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`

## User decision

After receiving the exact Candidate 14 review verdict, ordered-manifest identity,
and requirement for explicit acceptance before execution, the user replied:

> I explicitly accept the exact Candidate 14 bundle above; then record that
> acceptance before its bounded offline execution.

This message explicitly accepts the exact reviewed Candidate 14 identities and
directs the bounded offline execution only after this governance record is completed
and committed. It does not accept any working-tree variant, Candidate 13 byte, or
substitute implementation.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `43E34D878637449FF6D18C970A4BBA772BF344DFB2B833337CCF70B7F6E48B4F` |
| `scripts/check.ps1` | 19,867 | `C16F0BA92109DAC52BA988CB11319B4BB977CA31579C26CB7E61C1174F63DC59` |
| `scripts/security_check.ps1` | 222,278 | `59B1F583ADD548C91308B5414737D487052AA534A99ECFB404AB18E644533A18` |
| `src/mrie/doctor.py` | 37,437 | `487CBEEBFD69043F06E0E27E37EBA9F0AB06FDF9A23FA12A0C64B43F83C2F37C` |
| `tests/test_cli.py` | 12,444 | `D1D1B9662B4667AC7B2E27ECE7F7337158F40E83826EFB31F78563D112B4D76F` |
| `tests/test_doctor.py` | 38,210 | `E7BAB962361F590402FBAD738856B9627BE3DC00C5AEA5C9316E75F9AB042F33` |
| `tests/test_ir_s1_synthetic_gate.py` | 42,609 | `76D6753F2792BAD8713536F7D1036321798BDD5943409CA68B1DC14ED3137838` |

The identities and ordered digest were revalidated against a clean worktree at
review-evidence commit `7671bf2126185b4d11b5222f83cb07c149833fbc`
immediately before this record was created.

## Authorized bounded next step

This decision authorizes only the active checkpoint's Tier 2/3 offline sequence:

1. run the exact accepted command
   `powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`;
2. use only the deterministic project-local fake firewall/policy/service/profile
   backend and harmless synthetic child commands frozen in Candidate 14;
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
access; reading `data/raw/yahoo` or `data/private`; any access to `M:`; dependency
or environment changes; elevation or UAC; real NetSecurity, firewall, filter, BFE,
service, profile, or policy-store access; real-gate or IR-R1 launcher activation;
ACL, owner, registry, scheduled-task, persistent process-security, or other host
mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or
later; brokerage connectivity; recommendations; orders; or trades.

Candidate 9 and Candidate 10 remain separately `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidates 11
through 13 remain rejected, unexecuted, not accepted, and never executable.
Candidate 14 acceptance does not revive or relabel any prior candidate.

If the bounded offline execution requires any excluded or unclear action, it must
stop. Its result will require fresh independent exact-byte review before it can
support any later decision and cannot itself authorize a real firewall boundary,
live retrieval, or any other Tier 1 action.
