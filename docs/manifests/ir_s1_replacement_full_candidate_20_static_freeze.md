# IR-S1 Replacement Full Candidate 20 — Exact Static Freeze

**Freeze date:** `2026-09-23`
**Freeze preparation timestamp:** `2026-09-23T11:28:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 20 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize a Candidate 20 offline correction using Windows-safe harness transport, a transport-bound regression, repinning, and a new exact freeze.`
**Preparation type:** bounded Tier 2/3 offline transport correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `51A692C198FB7470FD96FF6525248B9E599F3D4A3EFB6A87CE085B36F5391AC3` |
| `scripts/check.ps1` | 20,181 | `1F19857C82E062779A21AB0A7DEB069B56DA35AD91F660C35897DB581C0A960D` |
| `scripts/security_check.ps1` | 231,675 | `D6355473781C0AFE089A3DD3928D90A384F3910F2FB1E918272136756413502B` |
| `src/mrie/doctor.py` | 37,844 | `9A452A4C4B9C390DB8D9DF642D73F7F448A4EFDB74A3FF33E94DD9526A92B101` |
| `tests/test_cli.py` | 12,444 | `E78531F3F5909184814BC166AFEDEB1E8C9EA09F0447883E6223198553B2A3A4` |
| `tests/test_doctor.py` | 38,614 | `CFDE75CE97288D5DD89B5BD1AB13378F35A2DB5D3BEE5ACE0E79C0CA2A20CDA6` |
| `tests/test_ir_s1_synthetic_gate.py` | 65,374 | `24E0E32C99EDFBDB33EF527B8485DBB14B352B385323E58C9EF7BD42B94D158C` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`62AAA98143AF339D50655AC6E68328BD60265C1836F0B5A0F52CC2A8CAF451C6`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 19 rejection preserved

Candidate 19 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`0281E5FF858FA330016EC9D9E3501D1BE0DC04A15A937EB95B6B8000746B828F`.
Its exact oversized-`-EncodedCommand` rejection remains governed by
[`ir_s1_replacement_full_candidate_19_rejection.md`](ir_s1_replacement_full_candidate_19_rejection.md).
Candidate 19 was not edited, substituted, accepted, executed, or represented as
synthetic proof. Candidates 9, 10, 14, and 16 remain separately retired after
failed exact attempts and must not be rerun. Candidates 11 through 13, Candidate
15, Candidate 17, Candidate 18, and Candidate 19 remain rejected and must never
be executed.

## Candidate 20 Windows-safe harness transport correction

1. The test-only generated behavior harness is written to a disposable
   `entry-contract-harness.ps1` file with `utf-8-sig` encoding and LF newlines.
   The BOM makes non-ASCII source deterministic under Windows PowerShell 5.1.
2. The harness is launched with `powershell.exe -NoLogo -NoProfile
   -NonInteractive -ExecutionPolicy Bypass -File <path>`. Its production-sized
   validator text is no longer included in any process argument.
3. The launch helper models the exact Windows command line with
   `subprocess.list2cmdline`, includes the terminating NUL in its length, and
   fails before process creation if the result exceeds Windows' 32,767-character
   maximum.
4. The mandatory transport regression proves the former UTF-16LE/Base64 program
   exceeds 32,767 characters, proves the actual command ends with `-File` and the
   disposable path, excludes `-EncodedCommand` and the behavior validator from
   every argument, and proves the modeled actual command remains within the
   Windows limit.
5. The same regression AST-binds `_run_entry_contract_harness` to the exact
   program builder, BOM-safe file write, and file runner. It separately binds the
   file runner to the command builder and `subprocess.run(command)`, preventing a
   passing source assertion from coexisting with the rejected transport on the
   actual harness path.
6. The complete normalized 25,035-byte production validator is repinned at
   SHA-256
   `BB36892836A22B004B37A849FE8CCC3DE5410689C9CA4E24B0DECC9DE742692D`.
   Its sole behavior-copy transformation still disables only the three-file
   frozen-identity precheck; all semantic predicates and the fourteen negative
   mutation classes remain bound.
7. The focused selector inventory is exactly 67 unique selectors: 14 synthetic
   and 53 adversarial. The new transport regression is mandatory; no lifecycle
   scenario, coverage threshold, or omission rule was removed or weakened.
8. Candidate labels, doctor/CLI assertions, the renamed adversarial registry pin,
   the complete security-script pin, and every affected exact byte identity are
   advanced and reconciled. The coordinator and broker remain byte-identical to
   Candidate 19 with unchanged 37/76 command allowlists and production semantics.

No production entry-contract predicate, canonical serializer, known answer,
record contract, schema, scenario, production capacity maximum, containment rule,
cleanup rule, no-network boundary, no-host-policy boundary, or authority boundary
was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files, providing Python syntax parsing without starting pytest;
- static extraction reconciled the complete normalized validator at 25,035 bytes
  and SHA-256
  `BB36892836A22B004B37A849FE8CCC3DE5410689C9CA4E24B0DECC9DE742692D`,
  with exactly one mandatory invocation;
- the old behavior-function-only UTF-16LE/Base64 argument is 66,704 characters,
  while a representative path-with-spaces `-File` command is 219 characters
  including the terminating NUL;
- the focused inventory contains exactly 67 unique selectors, every referenced
  base test function resolves, and the source records 14 synthetic plus 53
  adversarial selectors;
- both exact static consumers contain the same three frozen core identities, and
  their byte counts and SHA-256 values match the candidate files;
- the nine-file ordered compact manifest reconstructs to exactly 1,174 bytes and
  the digest recorded above;
- `git diff --check` passed; and
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` were absent.

No pytest test, PowerShell project script, security or quality gate, doctor
command, entry path, contract behavior harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle was executed. Candidate 20 therefore has
no runtime result and no `PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 20 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any
Candidate 20 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
