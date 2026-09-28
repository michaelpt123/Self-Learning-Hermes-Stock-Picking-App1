# IR-S1 Replacement Full Candidate 36 — Unexecuted Static Freeze

**Freeze date:** `2026-09-27`
**Preparation timestamp:** `2026-09-27T20:34:05-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `4b3d386c190f92a5172a4eeb5df1c8b12dd1b61d`
**User authorization:** `explicitly authorize recording this rejection and a bounded Candidate 36 offline correction for all three findings.`
**Scope:** bounded Tier 3 correction of Candidate 35's one P1, one P2, and one P3 finding, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 35 rejection incorporated

Fresh independent exact-byte static review rejected exact Candidate 35 commit
`4b3d386c190f92a5172a4eeb5df1c8b12dd1b61d`, parent
`41931110e6588e8fd8355f42e035fac616dd3fcc`, tree
`48d1e7de14814c9794691092ab36b1f0e591e81e`, and exact 1,175-byte ordered-
manifest SHA-256
`D0BF405A5D9176CB5EBB68246738AC66A9BF1ED5C7A6F30B1A001793FA9F83F6`
with `REJECT / ONE_P1 / ONE_P2 / ONE_P3`. Exact findings and positive evidence
are preserved in
[`ir_s1_replacement_full_candidate_35_rejection.md`](ir_s1_replacement_full_candidate_35_rejection.md).
Candidate 35 remains unexecuted, not accepted, and prohibited from execution.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 40,904 | `7DE8C8C92C047EE9FDE31280AEDFA4922BDF798E78C3AEA0977067BDF92A45CB` |
| `tests/test_cli.py` | 12,444 | `34681E931A2DD5E977AC1EDFB2B162C09D9DFC3D72C7D241E7F201F10734D2E2` |
| `tests/test_doctor.py` | 46,989 | `F0BA29C91E1FBD639890F8398E741BC4E46ED9D0803E8376E459D21774C131C2` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,487 | `310D136A11639F063C4A1D9C4A89990B29F6D69C03B1815948EC88B9EEB4C4DD` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`376A449074469864495B8DB5A385DA25C8AFF329147BD8EE9A378986FA0A8C48`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## P1 correction — symmetric second-open write sharing

Both duplicated `MrieIrS1RetainedPath` implementations now retain one explicit
boolean recording whether the first handle keeps write access. Only
`CreateWriteFlush()` constructs an identity with that field true. Ordinary
`Open()` identities set it false.

`OpenWithCapabilities()` now separates `shareWrite` from requested access and
from `shareDelete`. An ordinary file open remains read-sharing only; an ordinary
directory open preserves directory write sharing; and delete sharing remains
conditioned exactly as before. During `Revalidate()`, the second handle shares
write only for a directory or when the retained first handle has write access.
It still requests only metadata/read access and no delete access. This satisfies
both sides of the Windows symmetric share-mode rule without broadening an
ordinary file open.

The coordinator and broker class surfaces are byte-identical: 13,813 UTF-8
bytes at SHA-256
`E2EA82CE0741531841A363F8865C1CD35C0F743425C83208DAFF0770F50D9C70`.
Matching static assertions in the adversarial module and its exact transparent
copy bind the write-access field, constructor assignments, create/write true
state, ordinary-open share choice, second-open share choice, and removal of the
old directory-only write-share expression.

This correction is `BELIEVED / NOT_RUNTIME_VERIFIED`. Candidate 36 has not
executed and does not claim `PASS_SYNTHETIC` evidence.

## P2 correction — truthful exact fingerprints

Candidate 35 falsely declared its 196,418-byte parent-death cleanup predicate at
SHA-256
`820DA8D75CFC03F676EFD814DD74A27500CB1A9BE72DC5EA41D763F797CA84E7`.
Exact reconstruction of those frozen Candidate 35 bytes under the stated
contiguous-source convention instead hashes to
`53B286586BD26FAB9515128A4436D658B9CD63166AE83EE8F195E24B2BD5CF48`.

Candidate 36 recomputes every affected surface from the actual bytes. Its
expanded write-sharing regression makes the corrected parent-death predicate
197,336 bytes at SHA-256
`9993AE7CA1077B2CFF292AE3E7562829A21DF701838682A673666A815560DE55`.
The changed adversarial module AST and transparent remaining corpus are also
repinned below. Every unchanged surface independently reconciles to its prior
exact identity.

## P3 correction — maintained handoff numbering

`docs/PROJECT_MEMORY.md` now uses item 19 for Candidate 35's rejected freeze,
item 20 for Candidate 36's freeze, and item 21 for future vendor replies. No
handoff content or authority scope was dropped.

## Preserved failure evidence

Candidate 36 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. The security clean-state guard and adversarial fixture
continue to classify and independently reconstruct them:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

The combined admitted set remains exactly 98 roots. Every other root remains
subject to generic completed-root validation.

## Doctor and governance state

The doctor current-candidate status and matching CLI/doctor assertions now name
Candidate 36 as offline, unexecuted, pending fresh independent review, not
accepted, and not executable. Exact anchors preserve Candidate 35's historical
freeze and add its rejected/never-execute disposition plus Candidate 36's
pending-review freeze.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; startup-prefix text is normalized to LF UTF-8.
Canonical-function chunks are joined by one LF. All digests use SHA-256 over
UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 27,746 | `CCF108675F933D1FA7F0D67521E0342EDD975DCEB7DEBB408CC70474B02E9F1B` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,278 | `86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,174 | `3D8E011CC91411FE1E91A3129F3209DDFAB9B20BA8EA407A5EB6D6609F479380` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 24,166 | `0F3312FDCF5F15D911EE39722CDEC2EA45F99EDD3796BC88B4997A671D856DA7` |
| runtime-guard contract function slice | 3,108 | `D1EBABB2B04834E3308738505B03DA299F9F9A1E6A4FA4E8C3B3124C2C8F4AC4` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 563,133 | `8C29DBABFA3F872A8E8F99FED65E7E23001C7D2D1A58FE61A17B9DFC04EED1C0` |
| transparent 31-function governed corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent 23-function remaining corpus | 91,612 | `663B14138B1925AD4E0011822FA9AED0B842FCB5A0C845831D32E01876CA34A7` |
| transparent session-autouse fixture source | 7,113 | `41F371E26F4A76D16680EEFC30F4F0981C66ADE4152946F93F0092EF3FE1D73F` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 197,336 | `9993AE7CA1077B2CFF292AE3E7562829A21DF701838682A673666A815560DE55` |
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
- exact byte identity of both 13,813-byte retained-path class copies;
- exact source/AST/hash predicates, code-surface fingerprints, and inventories;
- read-only reconstruction of both preserved failure-evidence aggregates;
- Git whitespace, governance, and runtime-residue checks; and
- preservation of every prior candidate and authority boundary.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No Candidate 36 runtime result or `PASS_SYNTHETIC`
evidence exists.

## Review and execution boundary

Candidate 36 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, both byte-identical retained-path class copies, exact
write-sharing state and call paths, corrected fingerprints, handoff numbering,
both preserved aggregates, doctor/governance state, all nineteen static
fingerprints, counterfactuals, inventories, and unchanged security, no-egress,
coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user
acceptance of the exact reviewed commit and manifest can make Candidate 36
eligible for a later separate execution-authorization decision. Static review
or acceptance alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
