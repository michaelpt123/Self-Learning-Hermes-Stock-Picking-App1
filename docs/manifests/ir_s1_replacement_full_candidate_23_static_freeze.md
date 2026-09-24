# IR-S1 Replacement Full Candidate 23 — Exact Static Freeze

**Freeze date:** `2026-09-24`
**Freeze preparation timestamp:** `2026-09-24T07:19:19-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 23 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize the bounded Candidate 23 offline correction and exact-freeze preparation`
**Preparation type:** bounded Tier 2/3 offline correction of Candidate 22's three P1 and one P2 findings, regression expansion, repinning, and static/parse-only freeze preparation
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5D47E0FCE79F53B678C46EBE02B14EAACCF588FE917740E2B900E0FC9806080E` |
| `scripts/check.ps1` | 25,269 | `DB45131AA39C74B6BD32E2513F98D34B994F8E18E14EC0C0870756B5CC49F5D2` |
| `scripts/security_check.ps1` | 231,675 | `E6BF6ED3BFBD7978ACDE13F8E1DE13763631B5D7A0804B3128DF45D0B95E40F0` |
| `src/mrie/doctor.py` | 38,044 | `381CCCBC3F118D77B335EE16D27BB7B22227A0C6EA08667EAF958D79794CAC1F` |
| `tests/test_cli.py` | 12,444 | `5DD99F59F42EA630EDDEFF0AA6835A487F7E81498C7FE536CBCD2E087BB7CC70` |
| `tests/test_doctor.py` | 38,818 | `2EAE0BA5C6CA573016787729FDFF74AEE156FAA31E4068FE8F622CB0E574C2B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 82,418 | `8060B99E42BEC8E3CB90A5C244ECBAB0BEA0FF911CCAFEB56A5DFDEA6F8B3581` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`E5A7F0B722D57ECE86DDEBA8F250074ED151FA62ABFB3AAF5568699E1306C0FD`.

The freeze applies only to these exact bytes. Any change invalidates the freeze
and requires a new identity table, ordered-manifest digest, and fresh independent
exact-byte static review.

## Candidate 22 rejection preserved

Candidate 22 remains `REJECTED / THREE_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`47FC5BA31D4AB6A812E4FE246004E222CC67F1881DF0B106C4A6A9B1386EAA25`.
Its stale validator fingerprint, CRLF/LF mismatch, isolated-child encoding
mismatch, and incomplete full failure-path regression remain preserved in
`ir_s1_replacement_full_candidate_22_rejection.md`. Candidate 22 was not changed,
tested, substituted, or executed.

Candidate 21 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Every earlier rejection or failed
exact attempt remains unchanged.

## Narrow Candidate 23 correction

Candidate 23 changes only the offline focused-pytest diagnostic transport and its
exact regressions/contracts, final fingerprint and file pins, and current
candidate status:

1. The isolated focused child is now launched as `-I -X utf8 -m pytest`, so the
   child's stdout and stderr encoding matches the parent's strict UTF-8 decoders
   without relying on an ignored environment variable.
2. The exact production capture helper is bound to a documented Windows text-mode
   contract: non-ASCII UTF-8 stdout and stderr are preserved, Windows CRLF is
   retained rather than silently normalized on the diagnostic transport path,
   and exit code 23 remains exact.
3. `Invoke-IrS1FocusedPytestGate` now owns the complete production failure path:
   response-file argument validation, unique contained path construction,
   create-once UTF-8-without-BOM writing, exact final executable and argument
   transport, separate asynchronous stream capture, ownership-aware cleanup,
   complete stdout/stderr replay, one exit-code assignment, nonzero stop, and the
   existing pass-summary, no-skip, no-xfail, and no-deselection checks.
4. The mandatory regression extracts and executes both exact production
   functions through a Windows PowerShell script-file harness. It drives
   non-ASCII stdout and stderr through the exact response-file launch, requires
   exit code 1 to be retained in the terminal error, proves cleanup, and proves
   the continuation marker cannot be reached.
5. Two negative behavioral counterfactuals insert an exit-code overwrite or
   remove the nonzero guard. Both are rejected by the final exact function
   fingerprint and fail the required exact terminal contract when executed by the
   regression harness.
6. The final 25,035-byte normalized `Test-IrS1EntryContracts` surface is SHA-256
   `C0B2F9E4A583F74CEC31C0840EA5174036EA87A4172E141539847B1C29E19B43`;
   the final complete security script is SHA-256
   `E6BF6ED3BFBD7978ACDE13F8E1DE13763631B5D7A0804B3128DF45D0B95E40F0`.
7. The focused inventory remains exactly 68 unique selectors: 15 synthetic plus
   53 adversarial. No prior lifecycle selector, coverage threshold, omission
   rule, security boundary, or no-egress contract was removed or weakened.

The coordinator and broker production bytes remain unchanged. Candidate 21's
final-launch capture, post-build mutation rejection, UTF-16-unit calculation,
non-BMP counterfactual, 37/76 command inventories, and all security and no-egress
boundaries remain intact.

## Static verification performed

Freeze preparation performed only non-executing checks:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- the exact final check-script, capture-helper, focused-gate, security-script,
  entry-contract, and three unchanged/renamed core identities were reconciled;
- all Candidate 23 names, doctor anchors, 68-selector inventory, and nine-file
  identities were reconciled; and
- the ordered compact manifest reconstructed to exactly 1,174 bytes at the
  digest above.

No pytest test, project script, gate, doctor command, entry path, contract
behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran during Candidate 23 preparation. No runtime result or
`PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 23 is frozen only for fresh independent exact-byte static review. It is
not accepted and must not be executed. Review must independently verify the nine
Git blobs and worktree files, ordered-manifest digest, Candidate 21 and Candidate
22 history preservation, explicit isolated-child UTF-8 mode, the preserved-CRLF
and non-ASCII contract, complete production-function extraction and behavior
binding, response-file creation and cleanup, exact final launch, separate stream
replay, unique exit retention, nonzero stop and no-continuation ordering, both
negative counterfactuals, final entry-contract fingerprint, 68-selector inventory,
all propagated pins, and unchanged exclusions.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 23 eligible for one
bounded offline attempt.

No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
