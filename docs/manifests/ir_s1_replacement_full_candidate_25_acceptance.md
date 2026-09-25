# IR-S1 Replacement Full Candidate 25 — User Acceptance Without Execution Authority

**User decision date:** `2026-09-24`
**Governance recording timestamp:** `2026-09-24T20:42:20-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 25 — Unexecuted Static Candidate`
**Accepted candidate commit:** `9054ea119d0ed65e57b09e509eb67cbfe8f9eae9`
**Review-evidence commit:** `eab23224fb662dccc4e430a2b18e2261c4b880ab`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## User decision

After receiving the exact Candidate 25 commit, ordered-manifest identity, and
three-track Ultra review verdict with the explicit no-execution boundary, the
user stated exactly:

> I explicitly authorize recording this approval and accept the exact commit and manifest.

This message accepts only exact Candidate 25 commit
`9054ea119d0ed65e57b09e509eb67cbfe8f9eae9`, review-evidence commit
`eab23224fb662dccc4e430a2b18e2261c4b880ab`, and the exact ordered manifest
identified above. It authorizes governance recording of the unanimous static
approval and explicit acceptance. It grants no offline execution authority and
does not make Candidate 25 executable.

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
| `scripts/security_check.ps1` | 234,527 | `BFDC07C519EB8A226A5A336EE93FE94A2B6C1C1A9B48B02CCE83E776D34984A9` |
| `src/mrie/doctor.py` | 38,414 | `AF455775C61C248C06283C80F0F08A2BF5D1AD576F49752AFD987A292E9CA748` |
| `tests/test_cli.py` | 12,444 | `598DFB0AD1B25E85F6FB0DC5918B14C869A6FB3246EC6A0768709A3B690C2C40` |
| `tests/test_doctor.py` | 40,817 | `03068DC223C8B8CC8A152EF3E0805D6707E03E409BB858E0927A0639D350F7B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 91,180 | `B9CC9E0030D35DD84C76DB42317DBDF3A4B13A2D49F64CF284432C7E035D7D7F` |

The exact identities and ordered digest were revalidated against the clean
review-evidence commit immediately before this record was created. The
review-evidence commit changes only governance documentation relative to the
accepted candidate commit; all nine accepted candidate bytes remain identical.

## Controlling no-execution boundary

Candidate 25 remains `UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE /
STATIC_ONLY`. This acceptance does not authorize the frozen offline verification
command, a test, project script, security or quality gate, doctor command,
candidate entry path, contract behavior harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or evidence capture.

Any future Candidate 25 execution requires a separate explicit user decision
that identifies the accepted candidate commit, review-evidence commit, exact
1,174-byte ordered-manifest SHA-256, bounded command, and scope. That future
authority must be recorded before any execution begins. This record cannot be
construed as that authority.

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

Candidate 25 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No authority was consumed.
