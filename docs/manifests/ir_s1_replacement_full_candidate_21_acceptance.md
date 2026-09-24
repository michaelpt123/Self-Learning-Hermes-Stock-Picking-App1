# IR-S1 Replacement Full Candidate 21 — User Acceptance and Offline Execution Authorization

**User decision date:** `2026-09-23`
**Governance recording timestamp:** `2026-09-23T21:42:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 21 — Unexecuted Static Candidate`
**Accepted candidate commit:** `773a033a874152882619bdb71d5aaca66bb11db9`
**Review-evidence commit:** `42c354a47fa1099b1c518aaed79652719e0c90af`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_ACCEPTED / AUTHORIZED_FOR_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED`
**Authority status:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`

## User decision

After receiving the exact Candidate 21 commit, review verdict, ordered-manifest
identity, and requirement for explicit acceptance before execution, the user
replied:

> I explicitly accept Candidate 21 commit
> 773a033a874152882619bdb71d5aaca66bb11db9 and manifest SHA-256
> 1D05DF…290A, after which acceptance can be recorded before any bounded execution

The full accepted commit exactly identifies the reviewed nine-file bundle. The
user's abbreviated digest `1D05DF…290A` uniquely matches the immediately preceding
reviewed 1,174-byte ordered-manifest SHA-256
`1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`.
This record binds the acceptance only to that full digest and exact commit.

This message explicitly accepts the exact reviewed Candidate 21 identities and
allows only the bounded offline execution after this governance record is
completed and committed. It does not accept any working-tree variant, Candidate
20 byte, or substitute implementation.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `A92E99B9030726F7B55ECA5045D09EA244DC5910396DEFF6DFC94C52CD339050` |
| `scripts/check.ps1` | 20,181 | `674F9C374BB7E856CDB90740782DD433C57F1E6A315F5EC4A4F92E44179E81E0` |
| `scripts/security_check.ps1` | 231,675 | `00833C8B01B150A52FF0F43C53825F8B433FD5CC1F9FC861F2680CF1CF499DD5` |
| `src/mrie/doctor.py` | 37,904 | `94058735DC34F93B0F9412C81B84C5AD5808DF955232E1C994CA8DB699720F3B` |
| `tests/test_cli.py` | 12,444 | `AAA0E2995010B4FEDACD97E6D82CE4DC4A43116965C5BD782565D6342CFC9243` |
| `tests/test_doctor.py` | 38,679 | `8170127CC65E797D57958D27692627A57C434BD57187B5CB2E544E27C3381C21` |
| `tests/test_ir_s1_synthetic_gate.py` | 70,975 | `0126115136CD9F452770890058CF67750D56E5226F8A37C2E88DCE6F5B11F11F` |

The exact identities and ordered digest were revalidated against the clean
review-evidence commit immediately before this record was created. The review-
evidence commit changes only governance documentation relative to the accepted
candidate commit; all nine accepted bytes remain identical.

## Authorized bounded next step

This decision authorizes only the active checkpoint's Tier 2/3 offline sequence:

1. run the exact accepted command
   `powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification`;
2. use only the deterministic project-local fake firewall/policy/service/profile
   backend and harmless synthetic child commands frozen in Candidate 21;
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
or environment changes; elevation or UAC; real NetSecurity, firewall, filter,
BFE, service, profile, or policy-store access; real-gate or IR-R1 launcher
activation; ACL, owner, registry, scheduled-task, persistent process-security, or
other host mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`;
Phase 6 or later; brokerage connectivity; recommendations; orders; or trades.

Candidates 9, 10, 14, and 16 remain separately `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidates 11
through 13, Candidate 15, and Candidates 17 through 20 remain rejected,
unexecuted, not accepted, and never executable. Candidate 21 acceptance does not
revive or relabel any prior candidate.

If the bounded offline execution requires any excluded or unclear action, it must
stop. Its result will require fresh independent exact-byte review before it can
support any later decision and cannot itself authorize a real firewall boundary,
live retrieval, or any other Tier 1 action.
