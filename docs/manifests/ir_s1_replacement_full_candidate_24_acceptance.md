# IR-S1 Replacement Full Candidate 24 — User Acceptance Without Execution Authority

**User decision date:** `2026-09-24`
**Governance recording timestamp:** `2026-09-24T11:38:40-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 24 — Unexecuted Static Candidate`
**Accepted candidate commit:** `eb9615edb4106ca6cf130dd4b2f0d44051a2acd0`
**Review-evidence commit:** `e9fdc9d4e0d861c8bb50da9b8e5cf8f735d72ad0`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## User decision

After receiving the exact Candidate 24 commit, manifest identity, reconciled
three-track Ultra review result, and the root's explicit statement that recording
acceptance would still not authorize execution, the user replied:

> I explicitly authorize recording this approval and accept the exact commit and manifest.

This message explicitly accepts only the exact reviewed Candidate 24 identities.
It authorizes their governance recording as independently approved and explicitly
accepted. Because the acceptance was given in direct response to the stated
no-execution boundary, it grants no offline execution authority and does not make
Candidate 24 executable.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte static review, and new explicit acceptance.

## Exact accepted identities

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

The exact identities and ordered digest were revalidated against the clean
review-evidence commit immediately before this record was created. The
review-evidence commit changes only governance documentation relative to the
accepted candidate commit; all nine accepted bytes remain identical.

## Controlling no-execution boundary

Candidate 24 remains `UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE /
STATIC_ONLY`. This acceptance does not authorize the frozen offline verification
command, a test, project script, security or quality gate, doctor command,
candidate entry path, contract behavior harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or evidence capture.

Any future Candidate 24 execution requires a separate explicit user decision
that identifies the accepted candidate commit, the review-evidence commit, the
exact 1,174-byte ordered-manifest SHA-256, and the bounded command and scope.
That future authority must be recorded before any execution begins. This record
cannot be construed as that authority.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, host-security, or offline
execution authority. It does not authorize network or source contact; DNS,
socket, HTTP, or connectivity probing; Yahoo or any other provider access; a
second vintage; live raw/private access; reading `data/raw/yahoo` or
`data/private`; any access to `M:`; dependency or environment changes; elevation
or UAC; real NetSecurity, firewall, filter, BFE, service, profile, or policy-store
access; real-gate or IR-R1 launcher activation; ACL, owner, registry,
scheduled-task, persistent process-security, or other host mutation; IR-R1
authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later; brokerage
connectivity; recommendations; orders; or trades.

Candidate 24 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No authority was consumed.
