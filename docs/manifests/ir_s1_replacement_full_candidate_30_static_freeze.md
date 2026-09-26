# IR-S1 Replacement Full Candidate 30 — Unexecuted Static Freeze

**Freeze date:** `2026-09-25`
**Preparation timestamp:** `2026-09-25T20:52:23-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `c3d429f91bc437916b012314e474a4957435c2fe`
**User authorization:** after the bounded Candidate 30 convergence correction was proposed, the user directed `please continue`; the assistant explicitly constrained that continuation to the bounded Candidate 30 Tier 3 offline correction, and the user again directed `please continue`
**Scope:** bounded Tier 3 correction of Candidate 29's two regression-fidelity P2 findings
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,841 | `715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `B19CCA643CC13DB00F4FF3D1FBC1C0A5D414DC3DEB1E06D99C48F522CAD34321` |
| `src/mrie/doctor.py` | 39,614 | `863618E5B52F5102F7554608DF422AFFB129BEA3AF0FB31095D01FA1CEF875D5` |
| `tests/test_cli.py` | 12,444 | `52C65490CA6273D1B80CC8A9CC5DEE32579B2F9CE41174561360D0C03B9E35AE` |
| `tests/test_doctor.py` | 43,788 | `B0A9C77B7B5B38C0C26F1167B9A0024911F09FEDD64C6824E102F88906C35EED` |
| `tests/test_ir_s1_synthetic_gate.py` | 343,082 | `54DBB54B1462C2CC629715475C11F147EA549630527E890F0520F6FBAC96F10F` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`CA51F36689E9A222C81815992248A8CB7FEE50D2FF4FAAB9D7A8C3D4E29D73E5`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 29 rejection preserved

Candidate 29 is `REJECTED / ZERO_P1 / TWO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`. Its reviewed commit
is `c3d429f91bc437916b012314e474a4957435c2fe`, parent
`5d8c9312b84b01abe703738b4f89d4f118ddfb87`, tree
`1ad69eb7a9d1dc93358aec8995683fbc809abf8f`, and exact 1,175-byte ordered-
manifest SHA-256 is
`CD6510FA1A6D44535E35BC8E343905593B9B28533DAEF13EC61182EDD3BF65DC`.
Its rejection evidence is recorded in
`ir_s1_replacement_full_candidate_29_rejection.md`.

Candidate 29's exact freeze, three-track review, two P2 findings, positive
evidence, limitations, and never-execute disposition remain immutable. Candidate
29 was not edited, substituted, tested, accepted, or executed. Candidate 30
changes no production coordinator, broker, check, security, adversarial-test,
runtime-guard, ParamBlock, or parent-death-cleanup byte. Candidate 25 was not
rerun; its truncation boundary, historical `INFERRED` path cause, and
`DATA_INSUFFICIENT` remainder remain unchanged.

## P2 closure — exact parameter semantics independent of the ParamBlock pin

Candidate 30 retains the exact 1,964-byte normalized coordinator ParamBlock at
SHA-256 `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5`
as an additional exact-source freeze, but no longer relies on that repinnable
digest to protect parameter behavior. The PowerShell AST predicate now binds:

- the exact four parameters, their order, and type spellings `string`, `string`,
  `string`, and `object[]`;
- exact attribute counts `3`, `3`, `3`, and `2`, with exact attribute order;
- no positional `Parameter` arguments and exactly one non-omitted named
  argument whose value is the literal variable expression `$true`;
- `Mandatory = $true` for Mode, Scenario, and RehearsalId, and
  `ValueFromRemainingArguments = $true` for UnexpectedArguments;
- the exact Mode `ValidateSet` value `REHEARSE_TOOL`;
- all 46 exact ordered Scenario `ValidateSet` values through count-plus-index
  comparison, without a delimiter-join ambiguity; and
- the exact RehearsalId `ValidatePattern` value.

Six parser-valid counterfactuals remove only the ParamBlock byte/hash rejection
block before invoking the AST predicate. Mode value drift, Scenario value drift,
pattern drift, first-parameter flag drift, a merged-NUL Scenario argument, and
remaining-arguments flag drift each independently return `INEXACT`. Four
additional malformed-attribute probes also fail closed. The exact parser program
returns `EXACT` for the unchanged coordinator.

## P2 closure — complete module namespace and every top-level function body

The exact production parent-death cleanup remains byte-identical and
failure-complete. Candidate 30 strengthens only the digest-independent static
Python proof. It now binds the exact ordered complete module-level assignment/
function surface as 143 distinct names in four runs: 86 assignments, 26
functions, two assignments, and 29 functions. Every top-level assignment must
have exactly one simple `Name(Store)` target, and every `Global`, `Nonlocal`, or
`NamedExpr` anywhere in the module is rejected.

All 55 top-level function bodies are independently and transparently exact-AST
bound:

- the existing 31-function parent-death proof closure remains a 58,326-byte
  canonical-source corpus with all 66 exact dependency edges reachable from the
  target;
- the remaining 23 helpers and tests are a distinct 89,458-byte transparent
  canonical-source corpus; and
- the session-autouse fixture remains separately bound by its exact 4,146-byte
  transparent source.

The three groups are disjoint and their union must equal the complete 55-name
top-level function inventory. Existing exact import, decorator, default,
provider, protected-definition, Attribute/Subscript write, signature, case-table,
launch, outer-try, failure-propagation, and nested-finally constraints remain in
force.

The cleanup regression now contains exactly 31 parser-valid counterfactuals. The
25 Candidate 29 cases remain, and six new cases cover a selective `sorted`
shadow, direct collection-hook code swap, aliased collection hook, nested global
shadow, named-expression shadow, and in-place module-namespace update that uses
no new module assignment or function. Every case is rejected by both the outer
digest predicate and the digest-independent structural predicate.

## Preserved correction and security boundaries

The production doctor-result block and deterministic nonzero-doctor harness
semantics are preserved. Doctor status advances only to Candidate 30, retains
Candidate 29's frozen anchor, records Candidate 29's rejection, and adds
Candidate 30's frozen/pending-review anchor. The coordinator, broker, complete
check script, security script, adversarial test, captured-process function,
focused-gate function, production runtime guard, ParamBlock, parent-death
cleanup, 68-selector inventory, no-egress surface, 90% coverage floors,
omission policy, and authority boundary are not weakened.

The exact unchanged coordinator, broker, adversarial, check, and security
identities remain pinned. No security-file or production-entry repin was
required.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; the startup-prefix row hashes normalized LF UTF-8
text. Each canonical-function row hashes its decoded chunks joined by one LF;
the fixture row hashes its decoded source value; and the edge row hashes the
ordered pair inventory as compact JSON with no insignificant whitespace. All
digests use SHA-256 over UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,142 | `D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 22,644 | `426C7BED9D93D55AA393505512AEE719AB6A67AD3518846DD4677ACD6FCF5DFB` |
| runtime-guard contract function slice | 3,108 | `EEBE74F64A997E9DF6721B70366C4E3DA46B5CB867E6C03767A8E453C2D93F5E` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 549,265 | `97BFA825B2A3698DBFB08A0C803B0B7D7F431D34370C6EFB2601139904A94752` |
| transparent 31-function governed corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent 23-function remaining corpus | 89,458 | `476F9C7DB197F46D89F950F0FF250516804B2CDBF370C59793AA2A84840A2246` |
| transparent session-autouse fixture source | 4,146 | `F412A5FFED361A9FE1521AA02244F0D0DA2D7B1029338F3DB1018CC56D9953ED` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 192,735 | `6458586EAE6E18077D19AB5BDC1C43B1179D4A551FD0E856A79424189AD3E77A` |
| runtime-guard focused regression | 18,767 | `E90B769D6A4B75C32A0F436079C0BF4D97E75A562EE450A6DEA9803BE1B90047` |
| exact-contract focused regression | 24,289 | `C71832FCFCE7E2617A4BEADF9E7FEE3C8F25A71AE8B501BA2509440A74392F6F` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76. The
coverage floors remain 90% and no omission entries exist. The direct Windows
PowerShell parser command is 22,941 UTF-16 code units including the terminator,
9,826 below the 32,767-unit process command-line limit; coordinator source is
supplied through standard input and not appended to the command line.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- parser-only evaluation of the exact runtime source, all 34 existing runtime
  counterfactuals through the combined contract, and all six new semantic cases
  with the ParamBlock digest rejection neutralized;
- Python AST-only evaluation of the exact cleanup source, both transparent
  function corpora, exact fixture, 31-function/66-edge closure, complete 55-body
  inventory, 143 distinct module bindings, exact write surfaces, and all 31
  cleanup counterfactuals through both structural and outer predicates;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and fingerprint reconciliation;
- 68-selector, 15/53 split, 37/76 command, coverage-floor, and omission-policy
  reconciliation;
- Git whitespace, timeline-prefix, governance, and runtime-residue checks; and
- preservation of Candidates 25 through 29 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 30 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, both P2 closures, all 40 runtime and 31 cleanup named
counterfactuals, complete adversarial-module AST pin, exact 143-binding surface,
transparent 31-function and 23-function corpora, exact fixture, protected
bindings, dependency and write-surface inventories, Candidate 29 rejection
preservation, Candidate 25 failure preservation, static fingerprints,
68-selector inventory, propagated pins, and unchanged security, no-egress,
coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 30 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
