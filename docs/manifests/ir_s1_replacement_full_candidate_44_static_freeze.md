# IR-S1 Replacement Full Candidate 44 — Unexecuted Static Freeze

**Freeze date:** `2026-09-30`
**Preparation timestamp:** `2026-09-30T21:29:24-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `e5e5b9189db842bd1aab1f6cf0f2d5287da990d9`
**Preparation-parent tree:** `5cae010e26f82834de6e05a8dc862e25489c5c72`
**User authorization:** `continue`
**Context-bound scope:** diagnose and correct Candidate 43's cross-process retained state-evidence handle conflict and invalid UTF-8 source-order regression; bind matching static regressions; preserve all three failure aggregates; repin affected identities; and freeze Candidate 44
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 43 failed

Candidate 43's one exact execution passed initial security and `pip check`, then
the 68-selector focused gate returned 19 passed and 49 failed. One failure was
an invalid static assertion: it required the runtime known-answer invocation to
textually precede a dormant statement inside an earlier function definition,
even though the actual known-answer invocation already precedes the entry-
contract call that can execute that statement.

The other 48 failures stopped before fake-broker readiness. Each process kept
its create-once state-evidence file open with read/write access and `ShareRead`,
but the other process's first retained read handle also requested only
`ShareRead`. Windows share compatibility is symmetric: the new handle had to
permit the existing handle's write access. The broker therefore could not open
the coordinator's retained `request.json`; the reciprocal coordinator read of
broker-created state would have had the same defect.

Candidate 43 is execution-failed, retired, prohibited from rerun, and its one
attempt is exercised and closed. Exact evidence is in
[`ir_s1_replacement_full_candidate_43_execution_outcome.md`](ir_s1_replacement_full_candidate_43_execution_outcome.md).

## Bounded correction

Both duplicated retained-path implementations now derive one explicit
`sharedWriterExpected` capability only for ordinary files strictly below the
project-local `reports\ir-s1-boundary` root. That capability is frozen into the
registry entry and retained identity, participates in capability-mismatch
checking, permits `ShareWrite` on the initial and second read opens, and does
not grant write access. Directories, governing scripts, and every file outside
the boundary retain their prior stricter sharing rule. Publisher-created files
continue to retain their existing write-capable identity through the exchange.

The strict-UTF8 regression now checks the actual runtime order:
initialization, serializer definitions, canonical known-answer invocation, and
then entry-contract evaluation. It no longer compares a runtime invocation to
the textual location of a dormant function-body statement.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,078 | `C4A9C4DE39149BFE4C8FB6A4B4370B2E72AC1BDDD1933474589E79DCF2862C62` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,629 | `9AF1A8CBED4428CCC036268F644A0D4A9B223B4A57A3A4AEC4CFC15AD8434EFA` |
| `tests/test_ir_s1_boundary_adversarial.py` | 206,105 | `39A4134591526C1DA008296DD4AB741248C49F5350D7C1B913671DC409921D17` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `371D7C0D4E2D734F7CFCB58E522227D9C288D52A0123F4517595DD965D27DCEA` |
| `src/mrie/doctor.py` | 49,112 | `1AD28265FAE0053F8DEC5614A249AF39F6CC89BD3426421510851444EBA93FF2` |
| `tests/test_cli.py` | 12,896 | `803E29A01408EE607688031CBA1C9F1C9A29CE38E7702A01AE23388537140268` |
| `tests/test_doctor.py` | 52,080 | `FF242D43938B055B2C94781A28ED535B9DCF1133BFDC132043D78C39A7D1B365` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,496 | `A7623C7CA0292A214D3B29E58083BE41EB2189D05453863B03FF825965725C6C` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`854A55528BDB823FD7C67D88E28BA9C79B9C28170D88A69E189B24637F2A6707`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 44 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 44 lifecycle:** \`<GOVERNED_CANDIDATE_44_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 178,044 bytes at
SHA-256
`EF383DEA3C4C099E3D22D9CA3C9FF8D150943BB4EC1CC510970B15CBC10DFF4D`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 178,090 bytes at
SHA-256
`1B251B9D806CDC251AA9B180BE1C5DC297338B9C42705561B6ACF0237A7076A6`.

The helper requires the exact current-candidate control, active-checkpoint,
authorization, offline-freeze, and Candidate 43 outcome lines, plus the fixed
Candidate 42 rejection, Candidate 42 freeze-preparation date, and Candidate 41
outcome lines. It rejects the obsolete dynamic labels `Latest reviewed
candidate`, `Latest static-review outcome`, `Latest execution outcome`, and
`Status date`. Its case-insensitive ASCII-space/U+00A0 inventory permits only
the exact five Candidate 44 current-state lines for the selected lifecycle
state.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`C7BA578697647C45DB3E5E5C4D80CA43FFD6A37B968151D81B4C381149219A83`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_43_outcome_anchor`, `candidate_42_rejection_anchor`,
`candidate_42_freeze_date_anchor`, `candidate_41_outcome_anchor`,
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It is 6,654 bytes at SHA-256
`F5F999B064B1327E9BFB89730B23260F8A6771C3C3ED44CDB3F12A61B2DB8A87`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,670 UTF-8
bytes at SHA-256
`8C92C74DCB9B9D6B448FD6484128974B5CA888E654F2A3D245042F659F0E3497`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 18,917
UTF-8 bytes at SHA-256
`BBE588D4FCC3502D142BDA68EF36A6279DFB2E3F7724DAA09E71073F881F7DFC`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_44_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_44_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_44_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_44_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_44_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_44_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_44_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_44_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 44 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. Read-only reconstruction classified a disjoint 147-root set with no
additional boundary roots:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |

None is `PASS_SYNTHETIC` evidence. Candidate 43's aggregate remains failure
evidence only.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle, semantic-contract, three-function, twelve-chunk, pending-
  document, and normalized-template fingerprints;
- static verification of the boundary-scoped share capability and unchanged
  stricter rule outside the boundary;
- static 68-selector, 15/53 split, 38/76 command-inventory, 90% branch/statement
  coverage-floor, and no-omit reconciliation;
- read-only reconstruction of all three preserved failure-evidence aggregates;
  and
- Git whitespace and runtime-residue checks before the final evidence commit.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. Preparation produced no Candidate 44 runtime result or
`PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 44 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent read-only exact-byte static
review of the final commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, the ordered-manifest digest, complete normalized phase
template, exact semantic and source fingerprints, all seven lifecycle
substitutions, negative whole-document mutations, all three preserved
aggregates, boundary-scoped sharing correction, unchanged stricter governing-
file handling, selector and command inventories, coverage policy, timeline,
residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would be
required for one exact bounded offline execution.
