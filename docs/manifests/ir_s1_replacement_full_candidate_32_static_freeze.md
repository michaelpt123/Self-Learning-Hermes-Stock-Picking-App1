# IR-S1 Replacement Full Candidate 32 — Unexecuted Static Freeze

**Freeze date:** `2026-09-26`
**Preparation timestamp:** `2026-09-26T10:05:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `ffacf94902b4c38d81bffdf094e36fc1bbb5ff1c`
**User authorization:** `I explicitly authorize recording this rejection and a narrowly bounded Candidate 32 offline correction extending the same type-definition/resolved-built-in protection and regression coverage to the broker`
**Scope:** bounded Tier 3 correction of Candidate 31's one broker regression-fidelity P2 finding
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
| `scripts/security_check.ps1` | 237,186 | `0213F121FE9B25665AD30E5D0F0D11DEEE55B24C8BA39A00400B24B0E7EE82C2` |
| `src/mrie/doctor.py` | 40,068 | `CCE850C6A0333FB9872F9CB973CB94A03BA5B3F4AC3153B249D61D97A59640F0` |
| `tests/test_cli.py` | 12,444 | `081CBD7FA885FB43F8590E594CE1C56B645AF9DD6DC37E73A4A42436515B36AD` |
| `tests/test_doctor.py` | 44,982 | `1D7575F4C8EE04BBFDC4EC4A689E4A2AB2FD593478854FB6BBDCB5DC0E731A2B` |
| `tests/test_ir_s1_synthetic_gate.py` | 347,048 | `D0DB628A996F79AE59A57FD6701EFB5ACD4B92542CFA2F8F44DABADF12270FD4` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`3523DBBF74A122ED27B8CF2E618A7295F3FC994967EB14FD741303F4D8E66399`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 31 rejection preserved

Candidate 31 is `REJECTED / ZERO_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`. Its reviewed commit
is `ffacf94902b4c38d81bffdf094e36fc1bbb5ff1c`, parent
`6449eb21f506cbef20aec8f6763433c0ecabca1f`, tree
`73fa03747960b8e7cf64b3e455f02fd07b37b826`, and exact 1,175-byte ordered-
manifest SHA-256 is
`CAF09915F13CF7D06E47D621B1F3EDF21D60403BAA45F03A7D1F9D820F9D4F65`.
Its rejection evidence is recorded in
`ir_s1_replacement_full_candidate_31_rejection.md`.

Candidate 31's exact freeze, fresh review, one P2 finding, positive static
evidence, limitations, and never-execute disposition remain immutable.
Candidate 32 changes no coordinator, broker, adversarial-test, check-script,
runtime-guard, ParamBlock, or parent-death-cleanup byte. Candidate 25 was not
rerun; its truncation boundary, historical `INFERRED` path cause, and
`DATA_INSUFFICIENT` remainder remain unchanged.

## P2 closure — shared entry-contract built-in identities

Candidate 32 hardens the shared `Test-IrS1EntryContracts` predicate that parses
both the coordinator and broker. For each entry path it now:

1. rejects every recursive `TypeDefinitionAst`;
2. requires the one exact `[CmdletBinding()]` attribute and object identity with
   `System.Management.Automation.CmdletBindingAttribute`; and
3. requires every parameter `AttributeAst` to use an allowed exact short name
   whose `GetReflectionType()` object is reference-identical to the intended
   built-in `ParameterAttribute`, `ValidateSetAttribute`,
   `ValidatePatternAttribute`, or `ValidateNotNullOrEmptyAttribute`.

The existing prohibited `Alias` surface is first bound to the exact built-in
`AliasAttribute` and then rejected by the dedicated alias prohibition, preserving
its established diagnostic while preventing a shadow from bypassing it.

The correction covers the coordinator and the broker, including the broker-only
`ValidateNotNullOrEmpty` surface. The security predicate remains before the
clean-state proof in the exact IR-S1 security path.

The shared entry-contract behavioral regression adds four parser-valid broker
short-name shadows: `CmdletBinding`, `Parameter`, `ValidateSet`, and
`ValidateNotNullOrEmpty`. Each mutation preserves the exact broker source except
for its appended class declaration and is required to fail with the new
type-definition diagnostic after only the frozen full-file loop is neutralized.

## Preserved cleanup and security closure

Candidate 31's coordinator attribute-identity correction and Candidate 30's
complete cleanup correction are preserved byte-identically. The adversarial
module remains bound to exactly 143 distinct module-level names and all 55
top-level function bodies through the transparent 31-function corpus,
transparent 23-function corpus, and exact session fixture. The exact imports,
decorators, defaults, dependency edges, write surfaces, provider restrictions,
Global/Nonlocal/NamedExpr bans, and 31 cleanup counterfactuals remain unchanged.

The production doctor-result block, deterministic nonzero-doctor harness,
coordinator, broker, check script, adversarial test, captured-process function,
focused-gate function, production runtime guard, ParamBlocks, parent-death
cleanup, 68-selector inventory, no-egress surface, 90% coverage floors,
omission policy, and authority boundary are not weakened.

Candidate 32 preserves the 43 coordinator runtime counterfactuals and 31 cleanup
counterfactuals and adds four broker entry-contract shadows, for 78 named static
counterfactuals in total.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; startup-prefix text is normalized to LF UTF-8.
Canonical-function chunks are joined by one LF. All digests use SHA-256 over
UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 27,694 | `3D070E63BD037AE9667A527636FD1061A0A416DDEAABF8816456138A248450FE` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,142 | `D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 24,148 | `F6C27743DCD9A46DD4EA3FB95D3D7DC9556669FAECB6A1822049A3C2C1322C74` |
| runtime-guard contract function slice | 3,108 | `EEBE74F64A997E9DF6721B70366C4E3DA46B5CB867E6C03767A8E453C2D93F5E` |
| normalized coordinator `ParamBlock` extent | 1,964 | `9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5` |
| complete adversarial-module `ast.dump` surface | 549,265 | `97BFA825B2A3698DBFB08A0C803B0B7D7F431D34370C6EFB2601139904A94752` |
| transparent 31-function governed corpus | 58,326 | `D4C0945A816C1409C387ABB221387893B2A822C798F6516180EAFDF33C742D8B` |
| transparent 23-function remaining corpus | 89,458 | `476F9C7DB197F46D89F950F0FF250516804B2CDBF370C59793AA2A84840A2246` |
| transparent session-autouse fixture source | 4,146 | `F412A5FFED361A9FE1521AA02244F0D0DA2D7B1029338F3DB1018CC56D9953ED` |
| compact ordered 66-edge dependency inventory | 3,951 | `743DA4CBCA05930B63296A409AE37855917932811413149C3721405328F9177B` |
| parent-death cleanup predicate | 192,735 | `6458586EAE6E18077D19AB5BDC1C43B1179D4A551FD0E856A79424189AD3E77A` |
| runtime-guard focused regression | 19,264 | `7F47A08298675F9F9489BAB06009B45070983C25D213F938F91405DFE0A9FE94` |
| exact-contract focused regression | 24,289 | `C71832FCFCE7E2617A4BEADF9E7FEE3C8F25A71AE8B501BA2509440A74392F6F` |
| shared entry-contract behavioral regression | 8,634 | `2EF9BA384DCD325202FB56ED8342662750B788DAEA9A53F1FC92E0FC662CE7EE` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76. The
coverage floors remain 90% and no omission entries exist. The direct Windows
PowerShell parser command remains below the 32,767-unit process command-line
limit; coordinator source is supplied through standard input.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- parser-only reconciliation of the exact broker built-in attribute identities
  and all four broker type-shadow cases;
- preservation of the exact coordinator and its nine pin-neutralized semantic
  cases;
- Python AST-only reconciliation of the preserved complete cleanup closure;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and fingerprint reconciliation;
- 68-selector, 15/53 split, 37/76 command, coverage-floor, and omission-policy
  reconciliation;
- Git whitespace, timeline-prefix, governance, and runtime-residue checks; and
- preservation of Candidates 25 through 31 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 32 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, shared coordinator/broker type-definition and
resolved-built-in identity correction, all four broker shadows, preserved 43
coordinator runtime and 31 cleanup counterfactuals, Candidate 31 rejection,
all static fingerprints and inventories, propagated pins, and unchanged
security, no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 32 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
