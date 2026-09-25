# IR-S1 Replacement Full Candidate 26 — Exact Static Freeze

**Freeze date:** `2026-09-24`
**Freeze preparation timestamp:** `2026-09-24T22:41:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 26 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize a bounded Candidate 26 offline correction.`
**Preparation type:** bounded Tier 3 startup-path, deterministic doctor-harness, captured-pipe cleanup, regression, repinning, and static/parse-only freeze preparation
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,737 | `CD8AFADC641238F606964B954A5CD5BAF1B6F06C0420D34B50A09A881F221091` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `C014FA4E4C2A0596FFE04E9D06A04224B7F832FC65E758FC8F7FC421E43D661D` |
| `src/mrie/doctor.py` | 38,656 | `11590865FC5CD935FC7F5369E1EC5316851419349AC19BB5A7DAD74817C53B9B` |
| `tests/test_cli.py` | 12,444 | `28AFDA57D12BB14E14261DAF658E0195AA0469D9BC71790E7A5D5288DB0188B3` |
| `tests/test_doctor.py` | 41,400 | `1F70E0A541CAF4ADBABE3D76988C3682C9E3C82012703E4009C66809702E9185` |
| `tests/test_ir_s1_synthetic_gate.py` | 93,116 | `846F382E47795AF6C0865282220867905BC9BCEE7B4BADF21A1D062C9C5172A1` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`A037C6C86326430FE050F591A6BCBE62E7C40A00B0CDEA4ADA827E1DCD0C6A86`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Candidate 25 failure preserved

Candidate 25 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at exact 1,174-byte ordered-manifest
SHA-256 `C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`.
Its exact candidate, review, acceptance, authorization, failed runtime output,
tool-truncation boundary, `AT_LEAST_TWO_P1 / ONE_P2 / ZERO_P3 /
ADDITIONAL_CAUSES_DATA_INSUFFICIENT` classification, closed attempt authority,
and no-Tier-1 disposition remain unchanged in
`ir_s1_replacement_full_candidate_25_execution_outcome.md`.

Candidate 25 was not rerun, worked around, diagnostically executed, mutated, or
substituted. Its missing output was not reconstructed. The recorded Windows path
mechanism remains historically `INFERRED`, and every additional masked cause
remains `DATA_INSUFFICIENT`; Candidate 26's source correction does not relabel
those historical evidence limits.

Candidates 9, 10, 14, 16, 21, 24, and 25 remain separately retired and must not
be rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20,
22, and 23 remain rejected and must never be executed.

## Narrow Candidate 26 correction

Candidate 26 addresses only the three defects conservatively recorded after the
Candidate 25 attempt:

1. `scripts/invoke_ir_r1_offline_verification.ps1` now compares the normalized
   `$PSHOME` broker/synthetic-child Windows PowerShell paths with the normalized
   `$env:SystemRoot` path by `[System.StringComparison]::OrdinalIgnoreCase`.
   Windows path casing can no longer reject an equivalent runtime path before
   lifecycle state creation. The later retained-path and governing-file identity
   checks remain unchanged and exact.
2. The mandatory nonzero-doctor regression harness in
   `tests/test_ir_s1_synthetic_gate.py` now catches the production block's throw,
   emits a deterministic UTF-8 `HARNESS-THROW` record, and exits with a fixed
   nonzero code. The assertion now binds exact doctor stdout, exact doctor stderr,
   exact bounded failing-check diagnostics, exact throw text, and no continuation
   without depending on host-formatted PowerShell error-record ordering. The
   production doctor-result block remains byte-identical to Candidate 25 and
   continues to replay complete captured stdout and stderr before its mandatory
   stop.
3. `tests/test_ir_s1_boundary_adversarial.py` now waits for the killed
   parent-death coordinator and then closes both captured pipes in an inner
   `finally`, including failure before `communicate()`. Static regression binding
   requires the wait-before-stdout-close-before-stderr-close sequence.
4. `src/mrie/doctor.py`, its CLI/doctor fixtures, and the synthetic governance
   assertions preserve Candidate 25's frozen and retired anchors and advance the
   current static status to Candidate 26. The coordinator and adversarial
   identities are repinned in both the security contract and synthetic frozen
   identity map; the resulting security file identity and entry-contract
   fingerprint are repinned in the synthetic regression.

The broker, complete check script, production doctor-result block, captured
process function, focused gate function, 68-selector inventory, no-egress
surface, coverage thresholds, omission policy, and authority boundary are not
weakened.

## Exact static fingerprints and inventory

Static extraction using the frozen production markers independently reconciled:

| Function or block surface | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| normalized `Test-IrS1EntryContracts` | 25,035 | `44873AD4AADD45ED764BAF962F2A68F5655C84ED99BCC1AF1BB28E44996DD5ED` |
| `Invoke-IrS1CapturedProcess` | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| `Invoke-IrS1FocusedPytestGate` | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| production doctor-result block | 3,258 | `278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C` |
| normalized runtime-path guard | 611 | `D67C1393C5C2735E1CAD7364D302479DC0D59696BBC373FD70786391E25EDF77` |
| parent-death test function | 3,046 | `F309DDE42855B5FC22A37ECA13947BD30D439997671740B219E2A59F5A97C66E` |

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected.

## Static verification performed

Freeze preparation performed only non-executing checks:

- byte and SHA-256 calculation reconciled all nine candidate files;
- the canonical ordered compact manifest independently reconstructed to exactly
  1,174 bytes at the digest above;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- the exact six function/block surfaces independently reconstructed to the byte
  counts and digests above;
- the focused inventory reconciled to 68 unique selectors, exactly 15 synthetic
  and 53 adversarial;
- Candidate 25's failed/retired/no-rerun identity, output limits, and evidence
  labels remain preserved; and
- Git whitespace validation passed.

No pytest test, project script, security or quality gate, doctor command, entry
path, contract behavior harness, coordinator, broker, fake backend, synthetic
child, or rehearsal lifecycle ran during Candidate 26 preparation. No runtime
result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 26 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must
independently verify the exact commit, parent, tree, nine ordinary Git blobs and
worktree files, ordered-manifest digest, Candidate 25 failure preservation, all
three defect closures, doctor-result and test-harness semantics, path and pipe
cleanup regressions, function/block fingerprints, 68-selector inventory, all
propagated pins, and unchanged security, no-egress, coverage, omission, and
authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 26 eligible for a
later separate execution-authorization decision. Static review or acceptance
alone cannot authorize execution.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
