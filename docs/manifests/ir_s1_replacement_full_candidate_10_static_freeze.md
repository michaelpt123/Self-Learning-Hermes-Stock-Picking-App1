# IR-S1 Replacement Full Candidate 10 — Exact Static Freeze

**Freeze date:** `2026-09-21`
**Freeze preparation timestamp:** `2026-09-21T14:51:27-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 10 — Unexecuted Static Candidate`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 failure preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its exact 1,174-byte ordered manifest
SHA-256 remains
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
Its static approval and user acceptance remain historical facts; its pre-rehearsal
strict-mode failure remains the controlling runtime result. No Candidate 9 byte was
rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 10 corrections

1. `scripts/security_check.ps1` now creates one strict UTF-8 encoder immediately
   after `Set-StrictMode -Version Latest`, before the first canonical-byte helper
   use and before canonical known-answer evaluation.
2. `tests/test_ir_s1_synthetic_gate.py` adds a focused regression that proves the
   strict-mode, encoder-initialization, canonical-byte-use, and known-answer-call
   ordering and requires the relevant definitions and references to be unique.
3. The focused gate inventory contains 62 unique selectors and includes the new
   regression. Candidate 10 names replace the stale Candidate 9 implementation
   labels and selector names throughout the nine-file bundle.
4. All exact coordinator, broker, and adversarial-test byte-count/SHA-256 pins in
   the security gate and synthetic contract test match the frozen Candidate 10
   identities above.
5. Static verification exposed a pre-existing undefined `broker_source` in the
   static contract test and project-pinned Ruff 0.16.4 formatting drift in the two
   IR-S1 test files. The missing read was added and the two files were mechanically
   formatted with the exact locked Ruff version. The tuple construction was made
   Ruff-clean without changing the frozen selector order.

No coverage threshold, omission rule, record contract, schema, scenario,
containment rule, authority boundary, or prohibited-action check was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Windows PowerShell AST parsing returned zero errors for `scripts/check.ps1`,
  `scripts/security_check.ps1`, the coordinator, and the broker;
- locked project-local Ruff `0.16.4` reported `All checks passed!` for the five
  Python candidate files;
- locked project-local Ruff format check reported all five Python candidate files
  already formatted;
- the strict UTF-8 ordering check passed with exactly one initialization, one
  `$utf8.GetBytes` reference, and two canonical-known-answer references;
- the three frozen core identity pins matched their exact live byte counts and
  SHA-256 values in both static consumers;
- the focused inventory contained exactly 62 unique selectors and included the
  new strict UTF-8 regression; and
- `git diff --check` passed.

An attempted parse-only Python AST invocation stopped before reading project code
because the project `.venv` shim's recorded base Python executable was unavailable.
No environment repair or dependency change was authorized or attempted. Ruff's
standalone parser successfully parsed and checked all five Python candidate files.

No pytest test, PowerShell project script, security or quality gate, doctor command,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle was
executed. Therefore Candidate 10 has no runtime result and no `PASS_SYNTHETIC`
evidence.

## Review and execution boundary

Candidate 10 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not an approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
10 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live raw/private
access, `M:` access, dependency/environment change, IR-R1 action, Checkpoint 3C,
`IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption occurred.
