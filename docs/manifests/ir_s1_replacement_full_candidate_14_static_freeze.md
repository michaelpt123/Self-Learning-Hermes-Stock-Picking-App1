# IR-S1 Replacement Full Candidate 14 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T07:43:28-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 14 — Unexecuted Static Candidate`
**User direction:** `I authorize a Candidate 14 offline correction that transports the parse path through a Windows-PowerShell-safe mechanism, adds an argument-transport regression, preserves Candidate 13’s rejection, repins, and freezes anew.`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 13 history preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
Candidate 10 remains separately `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.
Candidate 11 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`95D4F9299A746BC3AD335A1828FD198F1216F97D8B92C978336466502BF29E88`.
Candidate 12 remains `REJECTED / ONE_P1 / ZERO_P2 / ONE_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`E3AA4D80C086963C4ADAE1607FEB4D90D17C4A69EA12180BEDE8A9757E7CF9E6`.
Candidate 13 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`F80E4FF3D59732756FBF31EAEEC2325A1F5EB992AEBA4672579BFEB52938DC1D`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 14 correction

1. The exact PowerShell inventory parser reads the complete parse path from
   standard input with `[Console]::In.ReadToEnd()` and rejects an absent or
   whitespace-only path. The subprocess no longer appends a path after
   `-Command` and no longer depends on `$args[0]`.
2. A dedicated focused regression requires the Windows-PowerShell-safe standard-
   input mechanism, forbids `$args` transport, invokes it with MRIE's actual
   space-containing coordinator path, and freezes the resulting 37-command unique
   inventory.
3. The pre-existing exact-entry regression still invokes the same helper for both
   the coordinator and broker, requires 37/76 distinct named commands, rejects
   unresolved raw command ASTs, and requires exact equality to both security
   allowlists.
4. Candidate labels and exact selectors advance to Candidate 14. The focused
   inventory advances to exactly 64 unique selectors.
5. The adversarial-test identity is repinned in both exact static consumers. Every
   downstream nine-file identity is newly frozen.
6. Doctor and CLI status preserve Candidate 9 and Candidate 10's retired
   boundaries and Candidates 11 through 13's rejections while requiring Candidate
   14's pending-review, unexecuted, not-accepted, and not-executable boundary.

No known answer, serializer, coverage threshold, omission rule, record contract,
schema, scenario, capacity limit, containment rule, authority boundary, or
prohibited-action check was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell AST parsing returned zero errors for all four PowerShell
  candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the exact standard-input parser transport succeeded against MRIE's
  space-containing coordinator and broker paths without invoking either script;
- the coordinator inventory reconciled to 37 allowed and 37 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the broker inventory reconciled to 76 allowed and 76 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- the focused inventory contained exactly 64 unique selectors and included the new
  transport regression and each renamed regression exactly once;
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle was
executed. Candidate 14 therefore has no runtime result and no `PASS_SYNTHETIC`
evidence.

## Review and execution boundary

Candidate 14 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
14 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
