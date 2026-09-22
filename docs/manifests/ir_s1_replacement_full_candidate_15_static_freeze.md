# IR-S1 Replacement Full Candidate 15 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T10:04:33-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 15 — Unexecuted Static Candidate`
**User direction:** `authorized. please continue`, in direct response to the proposed Candidate 15 offline embedded-Python transport correction, expanded regression, repinning, and exact freeze
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `9FE204EA5CD5670768B36B28F4925A8A639F5D0BA6ED3FE1299EABFC9F24552B` |
| `scripts/check.ps1` | 19,975 | `3F183B3824A99A994DC6D214426050B7A66311A7B1A4A1F79E517F5E742EC488` |
| `scripts/security_check.ps1` | 225,912 | `88C898482492DB5179CB238D44114CC9E30F875B94D9EB7E0BC76696EBE1CD00` |
| `src/mrie/doctor.py` | 37,496 | `6787F2620CFA616FA326A4816F61513B7405EE32B8D20925C94283C1913FBEB3` |
| `tests/test_cli.py` | 12,444 | `8A83714C2B8C77C2025D8F97315C8B9041EF7A4E4534A618589C0BE98B6C4246` |
| `tests/test_doctor.py` | 38,269 | `F34A20345E73FDE9D8F74EB6B2F730B436B4CC55AFE26BEC6E1A9425F750D573` |
| `tests/test_ir_s1_synthetic_gate.py` | 46,882 | `0698979D81D5CF8703083F8C7713F8CDA56DC64E952EB7D71369C7094EFFB325` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`04A03FD23F49E71567307593780C50D5C353FFCDF1F28C20C24C29A47E601F67`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 14 history preserved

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
Candidate 14 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 15 correction

1. Every one of the four embedded-Python security invocations now calls the same
   `Invoke-PythonInvocationEnvelope` helper and binds its exact envelope variable:
   tracked scanner, network scanner, warehouse status, and doctor.
2. The helper prepends the Base64 envelope assignment to the unchanged multi-line
   bootstrap, then writes that complete program through an explicitly UTF-8,
   redirected `System.Diagnostics.Process` standard-input stream to project Python
   using the fixed arguments `-I -S -B -`.
3. Standard output and standard error are drained concurrently with
   `ReadToEndAsync()` before the process result is consumed. The helper returns an
   explicit `ExitCode`, `StandardOutput`, and `StandardError`; no caller relies on
   Windows PowerShell native-pipeline output capture or `$LASTEXITCODE` propagation.
4. The dedicated regression extracts the exact helper and exact bootstrap, freezes
   all four caller/result-variable pairs, forbids the former `-c` and native-pipe
   paths, and transports quote-heavy multiline fixed text through Windows
   PowerShell to the project interpreter.
5. All Windows PowerShell regression subprocesses receive a fixed minimal child
   environment with `SystemDrive` present and module-analysis caching directed to
   the null device, preventing the literal `%SystemDrive%` cache residue discovered
   during preparation.
6. Candidate labels and exact selectors advance to Candidate 15. The focused
   inventory advances to exactly 65 unique selectors.
7. The adversarial-test identity is repinned in both exact static consumers. Every
   downstream nine-file identity is newly frozen.
8. Doctor and CLI status preserve Candidates 9, 10, and 14's retired boundaries
   and Candidates 11 through 13's rejections while requiring Candidate 15's
   pending-review, unexecuted, not-accepted, and not-executable boundary.

No known answer, serializer, coverage threshold, omission rule, record contract,
schema, scenario, capacity limit, containment rule, authority boundary, or
prohibited-action check was weakened.

## Preparation diagnostics

The first draft used a Windows PowerShell native stdin pipeline. Fixed-text probes
showed that the direct pipeline transported quoted multiline source, but wrapper
capture could lose native output and exit status; one direct captured diagnostic
also remained waiting and was terminated. That draft was rejected during
preparation and is not part of this freeze. The explicit redirected-process design
above replaced it and passed the exact extracted-helper/bootstrap probe.

Two probe wrappers also stopped before the candidate helper ran: one encoded a
literal `\n` instead of a newline, and another collided with an outer PowerShell
here-string terminator. These were probe-launcher defects only. The generated
project-root `%SystemDrive%` module-cache directory from the first probe was
inspected, confirmed to contain only generated Windows PowerShell cache files, and
removed before the freeze. No MRIE evidence was removed or changed.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell AST parsing returned zero errors for all four PowerShell
  candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the exact extracted redirected-process helper and exact embedded bootstrap
  transported quote-heavy multiline fixed text through Windows PowerShell and the
  project interpreter, returned the expected JSON, and exited zero;
- the coordinator inventory reconciled to 37 allowed and 37 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the broker inventory reconciled to 76 allowed and 76 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- the focused inventory contained exactly 65 unique selectors and included the new
  transport regression and each renamed Candidate 15 regression exactly once;
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the temporary
  `%SystemDrive%` probe residue were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle was
executed. Candidate 15 therefore has no runtime result and no `PASS_SYNTHETIC`
evidence.

## Review and execution boundary

Candidate 15 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
15 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
