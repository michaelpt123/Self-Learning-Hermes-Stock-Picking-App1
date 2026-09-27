# IR-S1 Replacement Full Candidate 35 — Unexecuted Static Freeze

**Freeze date:** `2026-09-27`
**Preparation timestamp:** `2026-09-27T15:10:13-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `41931110e6588e8fd8355f42e035fac616dd3fcc`
**User authorization:** `explicitly authorize a bounded Candidate 35 offline diagnosis and correction for these four P1 blockers while preserving both failure-evidence aggregates.`
**Scope:** bounded Tier 3 correction of Candidate 34's four recorded mandatory-gate blockers, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,198 | `C3F2CB844A151E51C5DE60F66DCF55798F92195FBF9609620B4C10AC3ABE2A22` |
| `scripts/ir_r1_no_egress_broker.ps1` | 361,749 | `E155B1FF92BB340A9A189279CCB70DD921D8887AB4DC6E33CEB399093CBEFD8A` |
| `tests/test_ir_s1_boundary_adversarial.py` | 204,661 | `FB11735E27BF5BD5925545703FE0C035289B095CFF856FC1C4B1A2B7219250C7` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `AC0279E0D6BFF48260D747578EFCFF942ABC56902CE067726FF0C97D13C8367E` |
| `src/mrie/doctor.py` | 40,654 | `6AAB6C6C279864D6FCDBC7D8A6FA40537D449079C1851398EA746DECD499F596` |
| `tests/test_cli.py` | 12,444 | `56561FBD1064A2D18857025D63F79FF52F5AA0CB0E87ABA6A7A00BA6DCA38678` |
| `tests/test_doctor.py` | 46,392 | `7699749F0EC90CA5C67703898A5016C10002365C01231FFC9653001DE600C9D7` |
| `tests/test_ir_s1_synthetic_gate.py` | 354,121 | `B7B14B98C50E96A781A13F88C3DDCFE2CCBC1A79405A8010FED3A010FC41308E` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`D0BF405A5D9176CB5EBB68246738AC66A9BF1ED5C7A6F30B1A001793FA9F83F6`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Retired Candidate 34 and preserved failure evidence

Candidate 34 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its exact candidate, acceptance,
authorization, one execution, `17 passed / 51 failed` focused-gate result, four
recorded P1 blockers, durable diagnostics, and exact v2 incomplete-evidence
aggregate remain immutable under
`ir_s1_replacement_full_candidate_34_execution_outcome.md`. Candidate 33's
separate retired disposition and v1 aggregate remain unchanged.

Candidate 35 does not delete, rewrite, move, merge, or reinterpret either
aggregate. The security clean-state guard and adversarial session fixture now
classify the otherwise identical six-file-plus-empty-directory topology by the
exact `stop-request.json` schema, require exactly 49 roots in each class, and
independently reconstruct each exact ordered compact content manifest:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

Any missing class, unexpected stop schema, altered topology, root-count drift,
file-count drift, byte-count drift, manifest-length drift, or digest drift fails
closed. The combined admitted set must contain exactly 98 roots. Every other
root remains subject to generic completed-root validation. The fixture leaves
both aggregates untouched and cleans only prior normal rehearsal roots.

## Blocker 1 — CLIXML stderr transport

The production raw UTF-8 writer remains unchanged. Candidate 34's extracted
doctor-result behavioral regression invoked Windows PowerShell with
`-EncodedCommand`; Windows PowerShell serializes writes to its error stream as
CLIXML under that transport even when the extracted production helper writes
raw bytes to standard error. Candidate 35 writes the ASCII-only extracted
harness to a disposable `.ps1` and invokes it through the existing reviewed
`-File` command builder, which matches the production security entry transport.
The expected stderr remains exact raw UTF-8 bytes; CLIXML is not admitted as an
alternate result. No harness was executed during this correction.

The production doctor-result block remains exactly 3,278 UTF-8 bytes at
SHA-256
`86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815`.

## Blocker 2 — runtime-path exact AST guard

Candidate 34 introduced the top-level `$coordinatorStage = "PREFLIGHT"`
assignment before the retained-identity registry, but its exact AST grammar
still required the preceding 72-statement/71-assignment layout. Candidate 35
binds the already-reviewed stage assignment in the ordered target inventory and
requires the exact 73-statement/72-assignment layout. The unchanged normalized
startup prefix remains exactly 7,174 bytes at SHA-256
`3D8E011CC91411FE1E91A3129F3209DDFAB9B20BA8EA407A5EB6D6609F479380`.
The permitted parser-only check returns `EXACT` for the corrected source.

## Blocker 3 — strict UTF-8 regression count

The security script intentionally has three strict `$utf8.GetBytes` call sites:
raw standard-error transport, canonical JSON bytes, and preserved-evidence
manifest bytes. Candidate 34's regression still asserted one occurrence.
Candidate 35 requires exactly the three named call sites and their ordering
after strict-mode and UTF-8 initialization, around the canonical known-answer
evaluation, and before preserved-manifest hashing. No serializer or encoding
behavior changes.

## Blocker 4 — retained-path second-open sharing violation

The Candidate 34 durable evidence proves all 49 coordinator failures occurred
at `RETAIN_SYNTHETIC_DESTINATION` during immediate `Revalidate()` and reported
the same sharing violation. The first retained synthetic-directory handle must
keep delete capability for exact cleanup and remains unchanged: it requests
`DELETE | FILE_READ_ATTRIBUTES` and shares read, write, and delete.

Candidate 35 separates the second-open identity-check capabilities in both
duplicated C# implementations. The second handle requests only
`FILE_READ_ATTRIBUTES` for a directory (or `GENERIC_READ` for a file), while it
still shares delete whenever the retained first handle is delete-capable. It
therefore does not request a second delete capability solely to compare final
path and file identity, and it remains share-compatible with the retained
delete-capable handle. No-reparse validation, final-path equality, identity
snapshot comparison, single-link checks, first-handle deletion authority, and
fail-closed behavior remain unchanged. Matching static assertions freeze the
new private capability split in both copies.

This diagnosis and correction are `BELIEVED / NOT_RUNTIME_VERIFIED`. Candidate
35 has not executed and does not claim `PASS_SYNTHETIC` evidence.

## Doctor and governance state

The doctor current-candidate status and matching CLI/doctor assertions now name
Candidate 35 as offline, unexecuted, pending fresh independent review, not
accepted, and not executable. Exact anchors preserve Candidate 34's historical
freeze, later failed execution, retired disposition, and prohibition on rerun,
and identify Candidate 35 as the sole pending-review correction candidate.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; startup-prefix text is normalized to LF UTF-8.
Canonical-function chunks are joined by one LF. All digests use SHA-256 over
UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 27,746 | `D09BCEAAF48DA7CA2D86EA36414E377FD5544740E4839A5FEE7884724FCAAA36` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,278 | `86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,174 | `3D8E011CC91411FE1E91A3129F3209DDFAB9B20BA8EA407A5EB6D6609F479380` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 24,166 | `0F3312FDCF5F15D911EE39722CDEC2EA45F99EDD3796BC88B4997A671D856DA7` |
| runtime-guard contract function slice | 3,108 | `D1EBABB2B04834E3308738505B03DA299F9F9A1E6A4FA4E8C3B3124C2C8F4AC4` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 561,481 | `57CCFF6827A7A8C69E3FF87A1D45F967951D938B4904156C35C19BD5AB85FE0F` |
| transparent 31-function governed corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent 23-function remaining corpus | 90,694 | `8E82FAE7FAE274590552DB24775688A80B4A51934B4FDECD10ACDE83E29969CB` |
| transparent session-autouse fixture source | 7,113 | `41F371E26F4A76D16680EEFC30F4F0981C66ADE4152946F93F0092EF3FE1D73F` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 196,418 | `820DA8D75CFC03F676EFD814DD74A27500CB1A9BE72DC5EA41D763F797CA84E7` |
| runtime-guard focused regression | 19,264 | `6511C99386749F9530B850AD8D794449D7973760554A598C100E0279414691B3` |
| exact-contract focused regression | 24,289 | `8261097EFD90E137B16B25E91E8EF50020A71928312BFE129DF4CDEAEDC58A48` |
| shared entry-contract behavioral regression | 11,442 | `DF53750315DB36A25BB9E46ED8DDA971A9D03269E8959820FB5BD4590CF9B363` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 38 and 76. The
coverage floors remain 90% and no omission entries exist.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- the runtime-guard parser-only result `EXACT`;
- exact source/AST/hash predicates, code-surface fingerprints, and inventories;
- read-only reconstruction of both preserved failure-evidence aggregates at
  their exact independent identities;
- Git whitespace, governance, and runtime-residue checks; and
- preservation of every prior candidate and authority boundary.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No Candidate 35 runtime result or `PASS_SYNTHETIC`
evidence exists.

## Review and execution boundary

Candidate 35 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, second-open capability split in both retained-path
copies, production-shaped raw-stderr regression transport, corrected startup
AST grammar, exact three-call UTF-8 inventory, independent admission of both
preserved aggregates, doctor/governance state, all nineteen static
fingerprints, counterfactuals, inventories, and unchanged security, no-egress,
coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 35 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
