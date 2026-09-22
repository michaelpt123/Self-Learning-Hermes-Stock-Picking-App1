# IR-S1 Replacement Full Candidate 16 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T13:25:30-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 16 — Unexecuted Static Candidate`
**User direction:** `I authorize Candidate 16’s offline correction, expanded regression, repinning, and exact freeze.`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO HELPER_TRANSPORT_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 15 history preserved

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
Candidate 15 remains `REJECTED / TWO_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`04A03FD23F49E71567307593780C50D5C353FFCDF1F28C20C24C29A47E601F67`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 16 correction

1. `Invoke-PythonInvocationEnvelope` retains strict UTF-8 without BOM, encodes the
   complete bootstrap-plus-envelope program to bytes before process start, and
   writes those bytes through `StandardInput.BaseStream.Write()` followed by an
   explicit flush and close. It no longer assigns the unsupported Windows
   PowerShell 5.1/.NET Framework `ProcessStartInfo.StandardInputEncoding` property.
2. The isolated child command is fixed at `-I -S -B -X utf8 -`. This binds Python's
   redirected standard output and standard error to UTF-8 even when isolated mode
   ignores `PYTHON*` environment variables and the host locale is not UTF-8.
3. Parent-side standard output and standard error retain strict UTF-8 decoders and
   concurrent draining. The helper continues to return an explicit `ExitCode`,
   `StandardOutput`, and `StandardError` without relying on native-pipeline capture
   or `$LASTEXITCODE`.
4. The mandatory transport regression extracts the exact production helper and
   bootstrap and runs both cases under `$ErrorActionPreference = "Stop"` and
   `Set-StrictMode -Version Latest`. Its success case transports quote-heavy,
   multiline, non-ASCII source, requires exit zero and empty child standard error,
   and verifies Unicode JSON output. Its failure case emits non-ASCII child
   standard error, requires empty child standard output, and verifies exact exit
   code 23 propagation.
5. The unchanged exact four caller/result-variable bindings remain frozen for the
   tracked scanner, network scanner, warehouse status, and doctor invocations.
6. Candidate labels and exact selectors advance to Candidate 16 without changing
   the 65-selector inventory. The adversarial-test identity is repinned in both
   exact static consumers, and every downstream nine-file identity is newly
   frozen.
7. Doctor, CLI, and governance status preserve Candidates 9, 10, and 14's retired
   boundaries and Candidates 11 through 13 and 15's rejections while requiring
   Candidate 16's pending-review, unexecuted, not-accepted, and not-executable
   boundary.

No known answer, serializer, coverage threshold, omission rule, record contract,
schema, scenario, capacity limit, containment rule, authority boundary, or
prohibited-action check was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell 5.1 AST parsing returned zero errors for all four PowerShell
  candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- read-only Windows PowerShell 5.1 type-surface reflection confirmed that
  `ProcessStartInfo.StandardInputEncoding` is absent while the redirected input
  stream exposes the base-stream write and flush surfaces used by Candidate 16;
- the coordinator inventory reconciled to 37 allowed and 37 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the broker inventory reconciled to 76 allowed and 76 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- the focused inventory contained exactly 65 unique selectors: 12 synthetic and
  53 adversarial selectors, with no skip or expected-failure markers;
- Candidate 16 labels and governance anchors were complete, while Candidate 15's
  rejection and all earlier outcomes remained preserved;
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
helper transport, coordinator, broker, fake backend, synthetic child, or rehearsal
lifecycle was executed. Candidate 16 therefore has no runtime result and no
`PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 16 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
16 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
