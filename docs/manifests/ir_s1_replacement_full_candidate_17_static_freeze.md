# IR-S1 Replacement Full Candidate 17 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T17:22:50-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 17 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize Candidate 17’s offline correction, expanded entry-path regressions, repinning, and exact freeze.`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `CDC973F95CF89E5715B67346BADC5BD6B6AB01BF5B95F962D989371D5F55717F` |
| `scripts/check.ps1` | 19,975 | `0C8EDB99D344A1DA7CA1F72957E8140DD57A40077A9779729B605A69BDD51858` |
| `scripts/security_check.ps1` | 226,112 | `A17B4D4A8363D837D06BEEC46B0952912E18D564E2D47A9653016D8E22090737` |
| `src/mrie/doctor.py` | 37,648 | `65A7F970488803EC51C34C1F897261469D9F5EBA865528BD6C24888B52C3680D` |
| `tests/test_cli.py` | 12,444 | `6251ED2D52230CA819B45DD3CE1D582540837D793F4AD9EE60637C688EEDA0DB` |
| `tests/test_doctor.py` | 38,419 | `A85692501A7AD4BD63274B6B40825B6A33A8AD338FAF8B44B82F4DB938138137` |
| `tests/test_ir_s1_synthetic_gate.py` | 49,151 | `91420F79FC57BE99342397C1BEA8DA333644E82592A979B843C50C88AE025809` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`B25C2467A9F430FD2D93DD45C4F9F536C3EC19163925E9C0EADC95121ECC54E4`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 16 history preserved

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
Candidate 16 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 17 correction

1. Both exact PowerShell entry scripts replace strict-mode reads of the automatic
   `$args` variable with an explicit final
   `[Parameter(ValueFromRemainingArguments = $true)]` parameter typed as
   `[object[]]$UnexpectedArguments` and initialized to `@()`. Zero extra arguments
   therefore have a defined empty value before any state construction.
2. Both entry scripts reject a nonempty captured array with the existing exact
   `Unexpected positional arguments are prohibited.` message. Windows PowerShell
   can now bind extra positional input to the explicit final parameter, allowing
   the project-controlled rejection to run instead of failing earlier with
   `PositionalParameterNotFound`.
3. The exact security entry contracts add only `UnexpectedArguments` to each
   allowed parameter inventory. The command allowlists remain unchanged, and the
   adversarial source contract requires the exact final parameter attribute, type,
   empty default, nonempty guard, and complete absence of `$args` from both entry
   scripts.
4. The execution-faithful focused assertions now require the zero-extra coordinator
   capacity fixture to pass the entry guard and reach its deterministic pre-state
   fail-closed result without `VariableIsUndefined` or
   `PositionalParameterNotFound`. The zero-extra broker outside-boundary case must
   likewise reach its deterministic request-path rejection. Both extra-argument
   invocations must return the exact custom message without either host error.
5. The capacity fixture now has explicit
   `$capacityFixtureSamplesPerCommand = 200`,
   `$capacityFixtureTotalSamples = 400`, and
   `$capacityFixtureTotalBatches = 40` constants in both production copies. Each is
   equality-bound to the unchanged production maximum and to independently derived
   fixture arithmetic before acquisition or construction. The emitted canonical
   capacity contract retains the same values and schema.
6. The stale coordinator capacity test expectation is corrected from the absent
   `IR-S1 offline verification failed closed` text to the production
   `IR-S1 coordinator failed closed.` message.
7. Candidate labels and exact selectors advance to Candidate 17 without changing
   the 65-selector inventory. The three changed core identities are repinned in
   both exact static consumers, and every downstream nine-file identity is newly
   frozen.
8. Doctor, CLI, and governance status preserve Candidates 9, 10, 14, and 16's
   retired boundaries and Candidates 11 through 13 and 15's rejections while
   requiring Candidate 17's pending-review, unexecuted, not-accepted, and not-
   executable boundary.

No known answer, serializer, coverage threshold, omission rule, record contract,
schema, scenario, production capacity maximum, containment rule, authority
boundary, or prohibited-action check was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell 5.1 AST parsing returned zero errors for all four PowerShell
  candidate files;
- the two entry ASTs exposed only their exact required parameters plus the final
  `UnexpectedArguments` parameter, with the frozen remaining-argument attribute,
  object-array type, empty-array default, and pre-state rejection guard;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the coordinator inventory reconciled to 37 allowed and 37 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the broker inventory reconciled to 76 allowed and 76 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- both production copies retained the exact fixture constants, emitted them in the
  canonical capacity contract, and bound them to unchanged production maxima and
  derived fixture arithmetic;
- the focused inventory contained exactly 65 unique selectors: 12 synthetic and
  53 adversarial selectors, with no skip or expected-failure markers;
- Candidate 17 labels and governance anchors were complete, while Candidate 16's
  failed exact attempt and all earlier outcomes remained preserved;
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
entry path, coordinator, broker, fake backend, synthetic child, or rehearsal
lifecycle was executed. Candidate 17 therefore has no runtime result and no
`PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 17 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
17 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
