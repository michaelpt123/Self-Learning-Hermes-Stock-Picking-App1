# IR-S1 Replacement Full Candidate 27 — Exact Static Freeze

**Freeze date:** `2026-09-25`
**Freeze preparation timestamp:** `2026-09-25T06:45:32-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 27 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize a bounded Candidate 27 offline correction for both P2 defects`
**Preparation type:** bounded Tier 3 runtime-guard regression, parent-death cleanup, AST/source counterfactual regression, repinning, and static/parse-only freeze preparation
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
| `src/mrie/doctor.py` | 38,906 | `E1ABD1F6A91B6EC6C8DBB94C4757016429EC6EBF7210EDCD8DBAEBE9759222CB` |
| `tests/test_cli.py` | 12,444 | `832C3457E37D6D54C2234FA1491C2C0F7929519FDD91F474EBD4E5199BE0BE6E` |
| `tests/test_doctor.py` | 41,997 | `9ACEC7C18B2BBFD4FD83EF4C3C7635D2B990FEEC02C7EDCA24A7CA8879AF0B0F` |
| `tests/test_ir_s1_synthetic_gate.py` | 101,754 | `04370365FC86E249D9FB3D8F5CCF61BC1DEB202A6B42DF3A4DEF98D10583CC52` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`E368E6B91DCEEECA7196DA003BF90E9D9432D35D5D86B7566B5C5750D7C6C351`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 26 rejection preserved

Candidate 26 remains `REJECTED / ZERO_P1 / TWO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at exact 1,174-byte ordered-manifest
SHA-256 `A037C6C86326430FE050F591A6BCBE62E7C40A00B0CDEA4ADA827E1DCD0C6A86`.
Its exact freeze, three-track review, both P2 findings, positive evidence,
limitations, and never-execute disposition remain immutable in
`ir_s1_replacement_full_candidate_26_static_freeze.md` and
`ir_s1_replacement_full_candidate_26_rejection.md`.

Candidate 26 was not edited, substituted, tested, accepted, or executed. Its
production runtime-path guard and deterministic doctor harness remain unchanged.
Candidate 25 was not rerun; its truncation boundary, historical `INFERRED` path
cause, and `DATA_INSUFFICIENT` remainder remain unchanged.

## P2 closure — exact runtime-path guard regression

The production coordinator bytes remain unchanged. Candidate 27 replaces the
fragment-count regression with an exact anchored startup contract. The predicate
extracts the only source region between the retained-identity initialization and
`Assert-NoReparseChain` and requires the complete top-level sequence: root check,
both normalized runtime operands, both negations, both `OrdinalIgnoreCase`
comparisons, the required `-or`, the exact rejecting throw, and all three
immediately following executable-presence checks.

The existing focused selector now proves rejection of nine counterfactuals:
self-comparison, duplicated operand, swapped operands, missing negation, `-and`,
unconditional acceptance, unconditional rejection, nested/moved comparison, and
unreachable comparison. A future legitimate repin cannot preserve the source
identity while silently changing the guard semantics.

## P2 closure — failure-complete parent-death cleanup and AST regression

The parent-death test now uses independently nested `finally` blocks. It attempts
`wait(timeout=5)` even if `kill()` raises and attempts `stderr.close()` even if
`stdout.close()` raises. It contains no exception-swallowing handler; all cleanup
attempts remain on the controlling failure path.

The regression now compares the target function's exact outer-finally Python AST
with the required nested structure. It rejects eight counterfactual classes:
missing wait, conditional wait, already-closed-only pipe guards, reversed pipe
order, unreachable wait, misnested wait, misnested pipe closes, and missing
stderr close. Source-order substring presence is no longer sufficient.

## Preserved correction and security boundaries

The production doctor-result block and Candidate 26 deterministic nonzero-doctor
harness semantics are preserved. The coordinator, broker, complete check script,
captured-process function, focused-gate function, runtime guard, 68-selector
inventory, no-egress surface, 90% coverage floors, omission policy, and authority
boundary are not weakened. The adversarial identity is repinned in both the
security contract and synthetic frozen map; the resulting security-file identity
and entry-contract fingerprint are repinned in the synthetic regression.

## Exact static fingerprints and inventory

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `6CF94DA402571F1A53D1EC1C93E708F693BB7657DD75AC2ED94E17F8E964E638` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| parent-death test function | 3,151 | `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC` |
| runtime-guard exact-contract predicate | 1,597 | `983F976F633DAA1CDB8F8048A01D9D7E951DD0670F0438728404E2E0B61AEC49` |
| parent-death AST-contract predicate | 1,246 | `52F217596E407EC6B7CB55C8EE6E51F385D7955A79FD9D28EA9DACF9CE30B206` |
| runtime-guard focused regression | 9,657 | `33287D89104B2F30DCD1DF8147D6008B47E36C0EC2207CAABECB2378ED33F338` |
| exact-contract focused regression | 9,098 | `73E5746EFBA3053233BB4178704E83C85719A7DCF9DC886FD1B95FEE0D6039F6` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 37 and 76.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact code-surface and counterfactual-predicate reconciliation;
- 68-selector, 37/76 command, coverage-floor, and omission-policy reconciliation;
- Git whitespace and runtime-residue checks; and
- preservation of Candidates 25 and 26 evidence and authority boundaries.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 27 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, both P2 closures and all negative counterfactuals,
Candidate 26 rejection preservation, Candidate 25 failure preservation, static
fingerprints, 68-selector inventory, propagated pins, and unchanged security,
no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 27 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
