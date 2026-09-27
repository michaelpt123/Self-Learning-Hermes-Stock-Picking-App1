# IR-S1 Replacement Full Candidate 34 — Unexecuted Static Freeze

**Freeze date:** `2026-09-26`
**Preparation timestamp:** `2026-09-26T20:44:15-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `8f206af1a52956a34bed4846e8ddf15306210c9e`
**User authorization:** `I explicitly authorize a bounded Candidate 34 offline diagnosis and correction for the CLIXML stderr mismatch and universal pre-authorization coordinator failure, including durable exception diagnostics.`
**Scope:** bounded Tier 3 correction of Candidate 33's two observed mandatory-gate blockers, with durable coordinator exception diagnostics
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 210,795 | `2BADCF70467C0BD0F96C9C100E3CAD8C796DCE06FA63AF5BDB11EB66F1AF3166` |
| `scripts/ir_r1_no_egress_broker.ps1` | 361,346 | `0A399A60F2AABF79B697ABDEF04E43AFF7AFA81C6737D434673719050872BA1F` |
| `tests/test_ir_s1_boundary_adversarial.py` | 203,011 | `B6C0E5779481C637D613DBE561F187D49BFD28024F161995E6286F7387CF9C17` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 242,106 | `0D52080635DEE69C246108689F9761B0C327ACDB16078DCD163B7948495986ED` |
| `src/mrie/doctor.py` | 40,412 | `EF2A1DFC39EB5D6CCBCF526D235319C1D5C0B15F21C79F980C05142D3B15387D` |
| `tests/test_cli.py` | 12,444 | `F73D743EB2A386674A76757B9CC9B1F4877984575B6889406EA1A9A2F48A9B3D` |
| `tests/test_doctor.py` | 45,809 | `D723E447C55FD0835AAF05130E1F3221B9B4085B11DC2B4BB946327CE7425D5C` |
| `tests/test_ir_s1_synthetic_gate.py` | 351,860 | `BFDE6F95FA3C25D16B9F21A1B93789079DD7C9DE44160F5721DFAFC816A9D74B` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`A74D7825D0A7456EE551B32127100692BDD4553759ABF1B8A550662596504D01`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 33 failure and evidence preserved

Candidate 33 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its exact candidate, acceptance,
authorization, one execution, `19 passed / 49 failed` focused-gate result,
CLIXML mismatch, 48 universal pre-broker coordinator failures, and exact
596,618-byte incomplete-evidence aggregate remain immutable under
`ir_s1_replacement_full_candidate_33_execution_outcome.md`.

Candidate 34 does not delete, rewrite, move, or reinterpret those 49 roots. It
does not claim that Candidate 33 produced `PASS_SYNTHETIC`, and it does not
reuse Candidate 33's closed one-attempt authority.

Static reconciliation during freeze preparation found that the initial
`-RequireClean` security pass would otherwise reject those exact preserved
incomplete roots before either authorized Candidate 34 correction could be
exercised. Candidate 34 therefore admits only the exact recorded Candidate 33
aggregate: 49 roots, 294 files, 596,618 bytes, and an exact 64,877-byte ordered
compact content manifest at SHA-256
`767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.
Each admitted root must have the exact six-file plus empty
`synthetic-destination` topology under the existing retained non-reparse read
locks. An absent boundary, zero matching roots, or any added, removed, renamed,
or changed legacy-shaped root fails closed; every nonlegacy root remains
subject to the unchanged generic completed-root validation. The adversarial
session fixture independently requires and binds that aggregate, leaves it
untouched, cleans only prior normal Candidate 34 roots, and scopes two no-state
assertions to the exact current derived state root.

## Coordinator correction — deletable retained-directory metadata access

The preserved 49-root shape bounds the common failure after
`record-contracts.json` and creation of an empty `synthetic-destination`, but
before `process-temp`, `fixture.bin`, `authorization.json`, or broker startup.
At that exact transition, both retained-path implementations opened a deletable
directory with `DELETE` access alone and immediately called
`GetFinalPathNameByHandle` to validate the final path. Candidate 34 adds the
specific `FILE_READ_ATTRIBUTES` access bit to every directory retained-handle
open while preserving `DELETE` only when `allowDelete` is true. File access,
share modes, no-reparse validation, identity comparison, deletion capability,
and exact-path checks remain unchanged.

This diagnosis is `BELIEVED / NOT_RUNTIME_VERIFIED`: it is the unique new access
transition at the evidence-bounded failure site and is corrected in both
duplicated implementations, but Candidate 34 has not been executed.

The existing capacity/identity regression now freezes the new access constant,
the directory access expression, stop-request v2, the diagnostic constructor,
its early-stage marker, and broker-side diagnostic validation without adding a
selector.

## CLIXML correction — raw UTF-8 standard error

The security script now routes captured Python stderr and doctor diagnostics
through `Console.OpenStandardError()` and an explicit UTF-8 byte write followed
by flush. The extracted doctor-result regression includes the exact production
helper and uses the same raw writer for the harness exception line. Its frozen
expected stderr remains the original doctor stderr, the bounded failing-check
identifier diagnostic, and the harness failure line as exact raw UTF-8 bytes;
CLIXML is not admitted as an alternate result.

The production doctor-result block is now exactly 3,278 UTF-8 bytes at SHA-256
`86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815`.

## Durable coordinator exception diagnostics

`stop-request.json` is versioned from
`mrie.ir_s1_stop_request.v1` to `mrie.ir_s1_stop_request.v2`. Its create-once
coordinator-owned record now includes an exact `failure_diagnostic` object with:

- schema `mrie.ir_s1_coordinator_failure_diagnostic.v1`;
- one of fourteen fixed lifecycle stages;
- bounded exception type and signed HRESULT;
- a control-character-sanitized, project/state-root-redacted message prefix of
  at most 1,024 characters;
- an explicit truncation flag; and
- SHA-256 over the complete original UTF-8 exception message.

The broker validates the exact outer and nested property sets, schema, stage
allowlist, types, lengths, and digest format before accepting a stop request.
The diagnostic is captured before failure cleanup and published in the
create-once stop request before broker reconciliation and bounded cleanup, so a
later conservative cleanup failure does not erase the original coordinator
cause. The record remains
bounded by the existing 65,536-byte governed-record limit and is not an
inventory, network, privilege, or host-security expansion.

The compact 41-tuple record-contract registry remains exactly 5,076 bytes and
now hashes to
`585B1EA947E2E499D97AF3EE3D0C0BF445BDC04E34E93389E96A1CCA50E3927E`.
The expanded v3 record-contract manifest remains exactly 10,848 bytes and now
hashes to
`815F0F06D002544F4888D24A9DA1679B961A126F6B363A1EE8512338C9A2E0F9`.

## Doctor and governance correction

The doctor current-candidate status and matching CLI/doctor assertions now name
Candidate 34 as offline, unexecuted, pending fresh independent review, not
accepted, and not executable. Exact anchors preserve Candidate 33 as not
runtime approved, retired, and prohibited from rerun while identifying Candidate
34 as the sole frozen pending-review candidate.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; startup-prefix text is normalized to LF UTF-8.
Canonical-function chunks are joined by one LF. All digests use SHA-256 over
UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 27,746 | `B227F0EFCA34D46510E1333C939A84FC7B2D42D1925C2DBC34F92242E6DF3B76` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,278 | `86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,174 | `3D8E011CC91411FE1E91A3129F3209DDFAB9B20BA8EA407A5EB6D6609F479380` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 24,148 | `F6C27743DCD9A46DD4EA3FB95D3D7DC9556669FAECB6A1822049A3C2C1322C74` |
| runtime-guard contract function slice | 3,108 | `D1EBABB2B04834E3308738505B03DA299F9F9A1E6A4FA4E8C3B3124C2C8F4AC4` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 558,142 | `637ECC5D5DF1634BE2D921683120EFA77B4111D7BC866149B5BB8CCDC75DC479` |
| transparent 31-function governed corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent 23-function remaining corpus | 90,387 | `BE43FD02E6A6FA52638CA7032DCD68ED3B5615CB248E666F11EB46F1833C180E` |
| transparent session-autouse fixture source | 6,121 | `3D974F098400704A16CEE30DC3A151A026AA3828C48081C61215893959C49B7E` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 195,639 | `B80EA4232E266C8DD9A1A1D8724837257F5150A3462E36E9CD91D5F7D0A72F0A` |
| runtime-guard focused regression | 19,264 | `6511C99386749F9530B850AD8D794449D7973760554A598C100E0279414691B3` |
| exact-contract focused regression | 24,289 | `8261097EFD90E137B16B25E91E8EF50020A71928312BFE129DF4CDEAEDC58A48` |
| shared entry-contract behavioral regression | 8,634 | `2EF9BA384DCD325202FB56ED8342662750B788DAEA9A53F1FC92E0FC662CE7EE` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories are 38 and 76. The
coverage floors remain 90% and no omission entries exist.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and fingerprint reconciliation;
- all 78 named counterfactuals and the 68-selector, 15/53 split, 38/76 command,
  coverage-floor, and omission-policy inventories;
- Git whitespace, timeline-prefix, governance, and runtime-residue checks; and
- preservation of Candidate 33 failure evidence and every prior authority
  boundary.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No Candidate 34 runtime result or `PASS_SYNTHETIC`
evidence exists.

## Review and execution boundary

Candidate 34 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, access correction in both retained-path copies, raw
UTF-8 stderr transport and exact doctor regression, durable stop-request v2
diagnostic construction/validation, exact preserved-evidence admission,
corrected doctor/governance state, all nineteen static fingerprints, 78
counterfactuals, inventories, and unchanged security, no-egress, coverage,
omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 34 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
