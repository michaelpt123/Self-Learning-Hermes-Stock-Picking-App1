# IR-S1 Replacement Full Candidate 25 — Exact Static Freeze

**Freeze date:** `2026-09-24`
**Freeze preparation timestamp:** `2026-09-24T17:08:22-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 25 — Unexecuted Static Candidate`
**User direction:** bounded Candidate 25 offline correction for Candidate 24's one P1 and one P2, followed by exact static freeze
**Preparation type:** bounded Tier 2/3 offline doctor-anchor and failure-diagnostic correction, regression expansion, repinning, and static/parse-only freeze preparation
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 24 failure preserved

Candidate 24 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`.
Its exact candidate, review, acceptance, execution authorization, failed output,
`ONE_P1_MANDATORY_GATE_BLOCKER / ONE_P2_LOST_DIAGNOSTIC_EVIDENCE`
classification, closed candidate-specific authority, and no-Tier-1 disposition
remain unchanged in
`ir_s1_replacement_full_candidate_24_execution_outcome.md`. Candidate 24 was not
changed, substituted, rerun, or used for diagnostic execution.

Candidates 9, 10, 14, 16, and 21 remain separately retired and must not be
rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20, 22,
and 23 remain rejected and must never be executed.

## Narrow Candidate 25 correction

Candidate 25 closes only Candidate 24's two recorded defects:

1. `src/mrie/doctor.py` now requires the exact canonical Candidate 22 sentence,
   preserves Candidate 24's immutable historical freeze anchor and retired
   never-rerun anchor, and requires the exact Candidate 25 frozen pending-review
   anchor. The CLI and doctor fixtures and exact status assertions advance to
   Candidate 25.
2. On a nonzero doctor result, `scripts/security_check.ps1` now replays complete
   captured doctor standard output and standard error before the mandatory stop.
   It attempts to parse only a bounded, validated set of failing-check
   identifiers for a concise diagnostic and otherwise emits an explicit
   unavailable-or-invalid diagnostic without weakening the nonzero stop.
3. Static regression definitions bind the exact doctor-result block, complete
   UTF-8 stdout/stderr replay, the validated identifier summary, the fallback,
   and no continuation. Counterfactual definitions remove stdout replay, remove
   stderr replay, remove identifier collection, or bypass the nonzero guard.
   These regression definitions were not executed during freeze preparation.
4. All affected exact whole-file identities, governance anchors, and status pins
   are advanced to Candidate 25. The protected coordinator, broker,
   adversarial-test, and complete-check-script bytes remain unchanged.

No security, no-egress, coverage, omission, response-file, focused-pytest,
lifecycle, authority, or cleanup boundary was removed or weakened.

## Exact static fingerprints and inventory

Static extraction using the frozen production markers independently reconciled:

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `C0B2F9E4A583F74CEC31C0840EA5174036EA87A4172E141539847B1C29E19B43` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| Candidate 25 doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |

The first three fingerprints are unchanged from Candidate 24. The focused
inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected.

## Static verification performed

Freeze preparation performed only non-executing checks:

- independent byte and SHA-256 calculation reconciled all nine candidate files;
- the canonical ordered compact manifest independently reconstructed to exactly
  1,174 bytes at the digest above;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- the exact four function/block surfaces independently reconstructed to the byte
  counts and digests above;
- the focused inventory reconciled to 68 unique selectors, exactly 15 synthetic
  and 53 adversarial;
- every exact doctor anchor, Candidate 25 status pin, protected-file identity,
  and Candidate 24 failed/retired/no-rerun boundary reconciled; and
- Git whitespace validation passed.

No pytest test, project script, security or quality gate, doctor command, entry
path, contract behavior harness, coordinator, broker, fake backend, synthetic
child, or rehearsal lifecycle ran during Candidate 25 preparation. No runtime
result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 25 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must
independently verify the exact commit, parent, tree, nine ordinary Git blobs and
worktree files, ordered-manifest digest, Candidate 24 failure preservation,
canonical doctor anchors, doctor-result block and counterfactual definitions,
complete diagnostic replay, bounded failing-identifier parsing, unchanged
function fingerprints, 68-selector inventory, all propagated pins, and
unchanged security, no-egress, coverage, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 25 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
