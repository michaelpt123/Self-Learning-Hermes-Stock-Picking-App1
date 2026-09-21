# IR-S1 Replacement Full Candidate 10 — Independent Static Review

**Review date:** `2026-09-21`
**Latest independent-review completion:** `2026-09-21T15:25:00-04:00`
**Root closing verification:** `2026-09-21T15:27:08-04:00`
**Governance recording timestamp:** `2026-09-21T15:33:39-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `5647d55865c27d8ad3ca10c5c8061ede821e353e`
**Reviewed parent:** `493d3c28a7442825b448ccb55e501553b7231863`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and closing re-hash
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / STATIC_ONLY`
**Execution status:** `NO_GATE_BODY / NO TEST / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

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

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every reviewer and the root independently reconstructed
exactly 1,174 bytes at SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.
Opening and closing checks resolved the exact reviewed commit and parent above with
a clean worktree. The verdict applies only to these bytes. Any candidate-byte change
invalidates this approval and requires a new freeze and fresh review.

## Candidate 10 correction verified

The reviews independently verified:

1. `scripts/security_check.ps1` enables strict mode at line 10, creates exactly one
   strict UTF-8 encoder at line 11, reaches the sole `$utf8.GetBytes` canonical-byte
   use at line 675, and invokes canonical known-answer evaluation at line 3699.
2. `tests/test_ir_s1_synthetic_gate.py` lines 299–315 require the exact ordering
   `strict mode < UTF-8 initialization < canonical-byte use < known-answer call`
   and lock the relevant occurrence counts.
3. The security gate and synthetic contract test carry the exact current
   coordinator, broker, and adversarial-test byte-count/SHA-256 pins. No retired
   Candidate 9 core identity or selector remains on an active surface.
4. The focused gate has exactly 62 unique selectors: nine synthetic selectors and
   53 adversarial selectors. All 32 scenario IDs, eight bounded-failure IDs, and
   four parent-death IDs reconcile with their parametrized registries.
5. The added `broker_source` read occurs before every retained-child-liveness source
   assertion. Locked Ruff 0.16.4 confirms the five Python files are lint-clean and
   formatted. Token and structure review confirms the large adversarial-test diff is
   mechanical formatting plus the intended Candidate 9-to-10 test rename; the
   synthetic tuple rewrite preserves selector order.
6. The four PowerShell candidate scripts parse with zero Windows PowerShell AST
   errors. The canonical serializers remain source-equivalent, `git diff --check`
   passes, coverage thresholds and omission rules are unchanged, and coordinator
   and broker behavior changed only in diagnostic Candidate 10 labels.

## Candidate 9 history preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its independent-review, acceptance,
and execution-outcome records have the same Git blob identities as the reviewed
parent. Its 1,174-byte ordered manifest remains SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
The `$utf8` failure, absence of rehearsal execution and synthetic evidence, and
no-rerun disposition remain explicit. Candidate 10 does not relabel or replace that
history.

## Review-process anomaly

The default Codex Windows sandbox launcher could not start its shell. Read-only
inspection therefore used the non-admin host runner without Windows elevation or
UAC and without accessing anything outside the authorized project root.

During root static review, one malformed inline-parser wrapper passed the four file
paths after a Windows PowerShell `-Command` program instead of embedding them in the
parser program. Windows PowerShell consequently resolved `scripts/check.ps1` as a
command target with the remaining paths as extra positional arguments. Parameter
binding rejected the command before script initialization or body execution with:

`A positional parameter cannot be found that accepts argument 'scripts/security_check.ps1'.`

The root immediately confirmed the exact reviewed HEAD, a clean worktree, and the
absence of `reports/ir-s1-boundary` and `.mrie-coverage-check.json`. A corrected
encoded parser program then parsed all four scripts through the parser API without
invoking them. No security or quality check, test, doctor, coordinator, broker,
fake backend, synthetic child, or rehearsal lifecycle ran. The rejection produced
no runtime result or `PASS_SYNTHETIC` evidence and does not change the candidate
P1/P2/P3 verdict. It must not be represented as Candidate 10 execution evidence.

## Independent review results

All three independent tracks returned the same verdict:

- exact-contract, identity, pin, focused-inventory, and Candidate 9 preservation
  review: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- lifecycle, security, fail-closed ordering, and formatting-semantics review:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- governance, Python, freeze-record, and non-authorization review:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

The root independently repeated exact identities, ordered-manifest construction,
pin reconciliation, focused-inventory counts, strict UTF-8 ordering, Windows
PowerShell parsing, locked Ruff lint/format checks, whitespace validation, Candidate
9 history comparison, clean-state inspection, and closing re-hash. Root verdict:
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Limitations and execution boundary

This is static approval only. Candidate 10 has no test, complete-gate, doctor,
coordinator, broker, fake-backend, synthetic-child, deterministic-repeat, or
adversarial runtime result. It has no `PASS_SYNTHETIC` evidence and proves nothing
about a real Windows firewall or other host boundary.

Candidate 10 remains unexecuted, not accepted, and not executable. A new explicit
user acceptance of the exact 1,174-byte bundle and its SHA-256 above is required
before the bounded Tier 2/3 offline synthetic command may run. This review does not
authorize a retry of Candidate 9, environment repair, dependency change, network or
source access, live raw/private access, `M:` access, elevation/UAC, real
firewall/filter/BFE/service/profile/policy-store access, IR-R1, Checkpoint 3C,
`IR-A1`, Phase 6+, or any Tier 1 action.
