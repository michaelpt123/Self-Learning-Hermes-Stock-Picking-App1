# IR-S1 Replacement Full Candidate 25 — Independent Static Review

**Review date:** `2026-09-24`
**Independent-review completion:** `2026-09-24T20:35:38-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `9054ea119d0ed65e57b09e509eb67cbfe8f9eae9`
**Reviewed parent:** `a49b1c40e782b4c0a4e1837abeaa0c9181490168`
**Reviewed tree:** `cf8f6b6fdd213c38560e1f5bd10c6eef9b62e87f`
**Review type:** three fresh independent Ultra read-only exact-byte static review tracks
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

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
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. All three independent tracks reconstructed exactly
1,174 bytes at SHA-256
`C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`.
The reviewed commit, parent, tree, nine ordinary Git blobs, worktree files, byte
counts, modes, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Any
candidate-byte change invalidates the approval and requires a new freeze and
fresh independent exact-byte static review.

## Three fresh Ultra review tracks

### Track 1 — exact identity, history, and governance reconciliation

The first track independently reconciled the reviewed commit, parent, tree,
nine-file identity table, compact ordered-manifest construction, ordinary file
modes, clean reviewed worktree, Candidate 24 failed/retired/no-rerun disposition,
Candidate 25 freeze, and all canonical doctor anchors. It found no substitution,
history rewrite, stale current-status claim, acceptance claim, or execution
claim.

### Track 2 — Candidate 24 defect closure and regression binding

The second track independently reviewed Candidate 24's
`ONE_P1_MANDATORY_GATE_BLOCKER / ONE_P2_LOST_DIAGNOSTIC_EVIDENCE` and the exact
Candidate 25 corrections. The doctor requires the canonical Candidate 22
sentence and preserves both Candidate 24 anchors plus Candidate 25's immutable
freeze anchor. The exact 3,258-byte doctor-result block preserves nonzero doctor
stdout and stderr before stopping, validates a bounded unique failing-check
identifier inventory, and emits an explicit fallback when diagnostics are
invalid. Static counterfactual definitions bind stdout replay, stderr replay,
identifier collection, the nonzero guard, and no continuation.

### Track 3 — security, no-egress, and downstream consistency

The third track independently reviewed the unchanged coordinator, broker,
adversarial-test, and complete-check-script bytes; the four exact
function/block fingerprints; 68-selector inventory; propagated Candidate 25
pins; coverage and omission constraints; security and no-egress boundaries; and
downstream governance statements. It found no new host-policy, network,
elevation, live-data, dependency, execution-authority, or Tier 1 surface.

All three tracks returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Static limitations and acceptance boundary

This is exact-byte static approval only. Review did not run a pytest test,
project PowerShell script, security or quality gate, doctor command, candidate
entry path, contract behavior harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle. It produced no runtime result,
`PASS_SYNTHETIC` evidence, or runtime approval.

At this review milestone Candidate 25 is independently approved but remains
unexecuted, not accepted, not executable, static only, and pending explicit user
acceptance. Review grants no offline execution authority and creates or consumes
no Tier 1 authority. A later user acceptance may bind only the exact reviewed
commit and manifest and still cannot authorize execution.

This review does not authorize network/source access, DNS/socket/HTTP activity,
live raw/private access, `M:` access, dependency/environment changes,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access, an
IR-R1 action, Checkpoint 3C, `IR-A1`, Phase 6+ work, brokerage connectivity,
recommendations, orders, trades, or any Tier 1 action.
