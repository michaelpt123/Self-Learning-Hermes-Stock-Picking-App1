# IR-S1 Replacement Full Candidate 31 — Unexecuted Static Freeze

**Freeze date:** `2026-09-25`
**Preparation timestamp:** `2026-09-25T22:21:12-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `6449eb21f506cbef20aec8f6763433c0ecabca1f`
**User authorization:** `explicitly authorize recording this rejection and a narrowly bounded Candidate 31 offline correction that rejects relevant PowerShell type definitions or verifies the exact resolved built-in attribute identities.`
**Scope:** bounded Tier 3 correction of Candidate 30's one regression-fidelity P2 finding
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
| `src/mrie/doctor.py` | 39,841 | `BD732F88A550DB072611B1B35BE8D842B87D6E436C75D02114F78E46720BEBD1` |
| `tests/test_cli.py` | 12,444 | `00CD63216BF76E6392B597BAE507A12A1B12ECA5A3309A26711C6B9EE8DC3DFF` |
| `tests/test_doctor.py` | 44,385 | `95FFF3E2F31A8248D28FCAB7F2474C82EA07CA79A236FD043C4CB749B7F2758F` |
| `tests/test_ir_s1_synthetic_gate.py` | 345,531 | `FA6AF13DD2E1265875DCF7172737AE2050665558816D2E0A27A0803824C1E80A` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`CAF09915F13CF7D06E47D621B1F3EDF21D60403BAA45F03A7D1F9D820F9D4F65`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 30 rejection preserved

Candidate 30 is `REJECTED / ZERO_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`. Its reviewed commit
is `6449eb21f506cbef20aec8f6763433c0ecabca1f`, parent
`c3d429f91bc437916b012314e474a4957435c2fe`, tree
`ab4b778ee82128f1637ff578ad2d1e6e669ca890`, and exact 1,175-byte ordered-
manifest SHA-256 is
`CA51F36689E9A222C81815992248A8CB7FEE50D2FF4FAAB9D7A8C3D4E29D73E5`.
Its rejection evidence is recorded in
`ir_s1_replacement_full_candidate_30_rejection.md`.

Candidate 30's exact freeze, fresh review, one P2 finding, positive static
evidence, limitations, and never-execute disposition remain immutable.
Candidate 31 changes no production coordinator, broker, check, security,
adversarial-test, runtime-guard, ParamBlock, or parent-death-cleanup byte.
Candidate 25 was not rerun; its truncation boundary, historical `INFERRED` path
cause, and `DATA_INSUFFICIENT` remainder remain unchanged.

## P2 closure — exact resolved built-in attribute identities

Candidate 31 retains Candidate 30's exact ordered ParamBlock attribute spelling,
argument, value, and byte/hash checks, and adds two independent protections:

1. every PowerShell `TypeDefinitionAst` anywhere in the coordinator is rejected;
   and
2. the parser requires `TypeName.GetReflectionType()` to be non-null and to
   equal the exact intended built-in type for `CmdletBinding`, `Parameter`,
   `ValidateSet`, and `ValidatePattern`:
   `System.Management.Automation.CmdletBindingAttribute`,
   `System.Management.Automation.ParameterAttribute`,
   `System.Management.Automation.ValidateSetAttribute`, and
   `System.Management.Automation.ValidatePatternAttribute`.

The semantic regression retains Candidate 30's six pin-neutralized value/flag
cases and adds three parser-valid short-name shadows for `ValidatePattern`,
`Parameter`, and `CmdletBinding`. The exact coordinator returns `EXACT`; all
nine cases return `INEXACT` with exit code zero and no stderr after only the
ParamBlock byte/hash rejection block is neutralized. The three class shadows
also return `INEXACT` while the exact 1,964-byte ParamBlock pin remains active.

## Preserved cleanup and security closure

Candidate 30's complete cleanup correction is preserved byte-identically. The
adversarial module remains bound to exactly 143 distinct module-level names and
all 55 top-level function bodies through the transparent 31-function corpus,
transparent 23-function corpus, and exact session fixture. The exact imports,
decorators, defaults, dependency edges, write surfaces, provider restrictions,
Global/Nonlocal/NamedExpr bans, and 31 cleanup counterfactuals remain unchanged.

The production doctor-result block, deterministic nonzero-doctor harness,
coordinator, broker, check script, security script, adversarial test, captured-
process function, focused-gate function, production runtime guard, ParamBlock,
parent-death cleanup, 68-selector inventory, no-egress surface, 90% coverage
floors, omission policy, and authority boundary are not weakened.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newline
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; startup-prefix text is normalized to LF UTF-8.
Canonical-function chunks are joined by one LF. All digests use SHA-256 over
UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638` |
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

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76. The
coverage floors remain 90% and no omission entries exist. The direct Windows
PowerShell parser command is 24,447 UTF-16 code units including the terminator,
8,320 below the 32,767-unit process command-line limit; coordinator source is
supplied through standard input.

Candidate 31 has exactly 43 runtime counterfactuals and 31 cleanup
counterfactuals, for 74 named static cases in total.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- parser-only evaluation of the exact runtime source and all nine pin-neutralized
  parameter-semantic cases, including all three type-shadow cases;
- Python AST-only reconciliation of the preserved complete cleanup closure;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and fingerprint reconciliation;
- 68-selector, 15/53 split, 37/76 command, coverage-floor, and omission-policy
  reconciliation;
- Git whitespace, timeline-prefix, governance, and runtime-residue checks; and
- preservation of Candidates 25 through 30 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 31 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, the resolved-attribute/type-definition correction, all
43 runtime and 31 cleanup counterfactuals, Candidate 30 rejection preservation,
all static fingerprints and inventories, propagated pins, and unchanged
security, no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 31 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
