# IR-S1 Replacement Full Candidate 28 — Unexecuted Static Freeze

**Freeze date:** `2026-09-25`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `7010ba1751513e5e0fefc9bb28072bd0819d5067`
**User authorization:** `I explicitly authorize a bounded Candidate 28 offline correction.`
**Scope:** bounded Tier 3 correction of Candidate 27's two regression-fidelity P2 findings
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
| `src/mrie/doctor.py` | 39,156 | `FF337BF84D5850EB65CCA8B0E820084AF3472329C3116A79D0AC6F5EF1FD451A` |
| `tests/test_cli.py` | 12,444 | `330ADB34A0C7F08EE76284B5889583107E3119FB7759442709357C9486F5E9AA` |
| `tests/test_doctor.py` | 42,594 | `A71CA9864C92467E3DA5031404B852CAC8C76C2B45FA636BB9E9918AD1E3B341` |
| `tests/test_ir_s1_synthetic_gate.py` | 111,575 | `C4CE7E6D5A92FFB8CFB3F9EC9D91FC70E661A954CCF8C2769DB6D86A6FE6DE87` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`E8FDEC060C15BE7AF1565DC4130ABB868A99E1E382F19EF369219E6CD735DA1D`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 27 rejection preserved

Candidate 27 remains `REJECTED / ZERO_P1 / TWO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at exact 1,175-byte ordered-manifest
SHA-256 `E368E6B91DCEEECA7196DA003BF90E9D9432D35D5D86B7566B5C5750D7C6C351`.
Its exact freeze, three-track review, both P2 findings, positive evidence,
limitations, and never-execute disposition remain immutable in
`ir_s1_replacement_full_candidate_27_static_freeze.md` and
`ir_s1_replacement_full_candidate_27_rejection.md`.

Candidate 27 was not edited, substituted, tested, accepted, or executed. The
Candidate 28 correction changes no production coordinator, broker, check,
security, or adversarial-test byte. Candidate 25 was not rerun; its truncation
boundary, historical `INFERRED` path cause, and `DATA_INSUFFICIENT` remainder
remain unchanged.

## P2 closure — runtime-guard entry reachability and top-level position

The production coordinator and its correct ordinal-ignore-case runtime guard
remain byte-identical. Candidate 28 replaces the internal-anchor-only regression
with a combined exact-source and Windows PowerShell AST contract. It requires:

- the normalized LF UTF-8 source prefix from script entry through the separator
  immediately before `Assert-NoReparseChain` to remain exactly 7,142 bytes at
  SHA-256 `D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E`;
- one direct root `EndBlock` retained-reuse assignment at statement index 72;
- the immediately adjacent top-level root check, expected-runtime assignment,
  exact runtime guard, and three executable-presence checks;
- `Assert-NoReparseChain` as the immediately following top-level statement;
- no script-scope pre-anchor return, exit, break, or continue; and
- no script-scope swallowing trap anywhere in the coordinator.

The source contract still requires both normalized runtime operands, both
negations, both `OrdinalIgnoreCase` comparisons, the required `-or`, the exact
rejecting throw, and all three executable-presence checks.

The existing focused selector now requires all 17 runtime counterfactuals to
parse successfully and return `INEXACT`: self-comparison, duplicated operand,
swapped operand, missing negation, `-and`, unconditional acceptance,
unconditional rejection, moved/nested comparison, unreachable comparison,
pre-anchor return, pre-anchor `exit 0`, pre-anchor environment exit,
pre-anchor subexpression return, pre-anchor swallowing trap, surrounding false
block, surrounding true block, and surrounding swallowing handler.

## P2 closure — cleanup reachability and failure propagation

The exact current parent-death cleanup remains byte-identical and
failure-complete. Candidate 28 strengthens only its static AST regression. The
target must have exactly one synchronous definition and exactly four top-level
statements:

1. the exact `rehearsal_id` assignment;
2. the exact `state_root` assignment;
3. the exact `process = subprocess.Popen(...)` assignment; and
4. the cleanup-bearing outer `try` as the immediate final statement.

The function may contain no `return`. The outer try must have empty `handlers`
and `orelse`, every nested try must likewise have no handler or else path, and
the outer `finalbody` must remain the exact nested-finally cleanup that attempts
wait after kill failure, both pipe closes after wait failure, and stderr close
after stdout-close failure.

The existing focused selector now requires all 12 cleanup counterfactuals to
parse successfully and be rejected: return before the try, return inside the
try, swallowing outer handler, outer else path, missing wait, conditional wait,
already-closed-only pipe guards, reversed pipe order, unreachable wait,
misnested wait, misnested pipe closes, and missing stderr close.

## Preserved correction and security boundaries

The production doctor-result block and Candidate 26 deterministic nonzero-doctor
harness semantics are preserved. Doctor status advances only to Candidate 28 and
retains Candidate 27's frozen and rejected governance anchors. The coordinator,
broker, complete check script, security script, adversarial test, captured-
process function, focused-gate function, production runtime guard, parent-death
cleanup, 68-selector inventory, no-egress surface, 90% coverage floors, omission
policy, and authority boundary are not weakened.

The exact unchanged coordinator, broker, and adversarial identities remain
pinned in both the security contract and synthetic frozen map. No security-file
or production-entry repin was required.

## Exact static fingerprints and inventory

The established contiguous-source convention includes the separator newlines
immediately before the next named surface. The parser-program row hashes the
decoded Python string value; the startup-prefix row hashes normalized LF UTF-8
text. All digests use SHA-256 over UTF-8 bytes.

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| normalized coordinator startup prefix | 7,142 | `D0ED392D10CDB92E8D9728227B94BD2BD84CB566B2F4594724381E92C799824E` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard PowerShell parser program value | 3,184 | `E57ED9F95D50511DDB91ABAD401B7C7C6AF798490410FF897B81AA6EBBF72605` |
| runtime-guard contract function slice | 3,048 | `1A0D15D4A757026135BD01820A82259E9355CDDA024BCB4600DE9807B88A79C8` |
| parent-death cleanup predicate | 2,405 | `ED20D96AE130C08C12C27762B61DCA1016967CA02CB1CE9F8708BC57795C7DAB` |
| runtime-guard focused regression | 11,923 | `94C22977EFC0E94CADCAB7E38DC1AA8505E064F117F5157DA398E0B5FC2A6C72` |
| exact-contract focused regression | 10,372 | `46A80EED2DE8234B7EBB2A130D176CFC266414F3E4F2E08042D968A98F2F87DE` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- parser-only validation of the exact runtime source and all eight new runtime
  reachability counterfactuals;
- Python AST-only validation of all four new cleanup counterfactuals;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and fingerprint reconciliation;
- 68-selector, 37/76 command, coverage-floor, and omission-policy reconciliation;
- Git whitespace and runtime-residue checks; and
- preservation of Candidates 25 through 27 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 28 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, both P2 closures, all 29 named counterfactuals,
Candidate 27 rejection preservation, Candidate 25 failure preservation, static
fingerprints, 68-selector inventory, propagated pins, and unchanged security,
no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 28 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
