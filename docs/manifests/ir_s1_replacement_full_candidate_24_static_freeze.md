# IR-S1 Replacement Full Candidate 24 — Exact Static Freeze

**Freeze date:** `2026-09-24`
**Freeze preparation timestamp:** `2026-09-24T10:02:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 24 — Unexecuted Static Candidate`
**User direction:** bounded Candidate 24 offline correction for Candidate 23's two P1 findings, followed by independent review
**Preparation type:** bounded Tier 2/3 offline mandatory-test and success-summary correction, regression expansion, repinning, and static/parse-only freeze preparation
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`.

The freeze applies only to these exact bytes. Any change invalidates the freeze
and requires a new identity table, ordered-manifest digest, and fresh independent
exact-byte static review.

## Candidate 23 rejection preserved

Candidate 23 remains `REJECTED / TWO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`E5A7F0B722D57ECE86DDEBA8F250074ED151FA62ABFB3AAF5568699E1306C0FD`.
Its impossible contiguous cache-provider source assertion and long-duration
pytest-summary rejection remain preserved in
`ir_s1_replacement_full_candidate_23_rejection.md`. Candidate 23 was not
changed, tested, substituted, or executed.

Candidate 21 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidate 22 and every earlier
rejected or failed exact candidate remain unchanged.

## Narrow Candidate 24 correction

Candidate 24 changes only the offline focused-pytest gate's two rejected
contracts, their exact regressions, propagated pins, and current candidate
status:

1. The mandatory static assertion now binds the exact adjacent response-file
   argument lines `"-p",` and `"no:cacheprovider",` instead of requiring the
   nonexistent contiguous source substring `-p no:cacheprovider`.
2. The anchored exact-pass expression retains the frozen pass count and
   seconds-duration form while allowing locked pytest 9.1.1's optional valid
   parenthesized `H:MM:SS` suffix.
3. The focused-gate behavioral regression now defines both a short valid summary
   and a valid 60-second summary with `(0:01:00)`, requiring both to reach the
   success marker with no response-file residue. These are frozen regression
   definitions only; the harness was not executed during preparation.
4. The exact check script, focused-gate function, doctor status, CLI status, and
   governance anchors are repinned and advanced to Candidate 24.
5. The focused inventory remains exactly 68 unique selectors: 15 synthetic plus
   53 adversarial. No selector, lifecycle scenario, coverage threshold, omission
   rule, security boundary, or no-egress contract was removed or weakened.

The coordinator, broker, adversarial-test, and security-script bytes remain
unchanged. Candidate 23's explicit child UTF-8 mode, preserved-CRLF/non-ASCII
capture contract, complete response-file failure-path binding, exit-overwrite and
guard-bypass counterfactuals, final 25,035-byte entry contract, 37/76 command
inventories, and all security and no-egress boundaries remain intact.

## Exact function fingerprints

Static extraction using the frozen production markers independently reconciled:

| Function surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `C0B2F9E4A583F74CEC31C0840EA5174036EA87A4172E141539847B1C29E19B43` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |

The entry-contract and capture-helper identities are unchanged from Candidate 23.
The focused-gate identity changes only for the optional locked-pytest duration
suffix. The complete check script is 25,307 bytes at SHA-256
`16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2`.

## Static verification performed

Freeze preparation performed only non-executing checks:

- independent byte and SHA-256 calculation reconciled all nine candidate files;
- the canonical ordered compact manifest independently reconstructed to exactly
  1,174 bytes at the digest above;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- the exact three function surfaces independently reconstructed to the byte
  counts and digests above;
- the focused inventory reconciled to 68 unique selectors, exactly 15 synthetic
  and 53 adversarial; and
- all Candidate 24 names, doctor anchors, core pins, and unchanged exclusions
  reconciled statically.

No pytest test, project script, security or quality gate, doctor command, entry
path, contract behavior harness, coordinator, broker, fake backend, synthetic
child, or rehearsal lifecycle ran during Candidate 24 preparation. No runtime
result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 24 is frozen only for fresh independent exact-byte static review. It
is not accepted and must not be executed. Review must independently verify the
nine Git blobs and worktree files, ordered-manifest digest, Candidate 21 through
23 history preservation, exact response-file argument assertion, both locked-
pytest summary forms, complete production-function extraction and fingerprints,
the unexecuted regression definitions, 68-selector inventory, all propagated
pins, and unchanged security, no-egress, coverage, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 24 eligible for one
bounded offline attempt.

No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
