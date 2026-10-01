# IR-S1 Replacement Full Candidate 45 — Unexecuted Static Freeze

**Freeze date:** `2026-10-01`
**Preparation timestamp:** `2026-10-01T07:03:35-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8`
**Preparation-parent tree:** `54c0e9124608eda11fae4f14838fc3457c438863`
**User authorization:** `continue`
**Context-bound scope:** record Candidate 44's rejection; correct its five P1 findings and stale project-memory P2; bind matching static regressions; preserve all three failure aggregates; repin final identities; and freeze Candidate 45
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 44 was rejected

Fresh independent GPT-5.6 Sol / Ultra exact-byte static review returned
`REJECT / FIVE_P1 / ONE_P2 / ZERO_P3` for exact Candidate 44 commit
`ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8` and exact 1,175-byte
ordered-manifest SHA-256
`854A55528BDB823FD7C67D88E28BA9C79B9C28170D88A69E189B24637F2A6707`.

The five P1 findings were stale mandatory frozen-core byte counts; incomplete
create-once registry capability shapes; undefined `expectSharedWriter`
references in both embedded C# helpers; failure to admit Candidate 43's exact
49-root aggregate in mandatory clean-state security; and path-derived,
boundary-wide `ShareWrite` that weakened the retained nonpublisher fake-
backend TOCTOU boundary. The P2 was a contradictory stale next-task handoff in
`PROJECT_MEMORY.md`.

Candidate 44 is rejected, unexecuted, not accepted, and prohibited from
execution. Exact evidence is in
[`ir_s1_replacement_full_candidate_44_rejection.md`](ir_s1_replacement_full_candidate_44_rejection.md).

## Bounded correction

Candidate 45 replaces path-derived sharing with one explicit
`SharedWriterExpected` caller capability. Omission on a new acquisition means
strict sharing; omission on registry reuse preserves the frozen capability;
an explicitly supplied reuse value must match. The capability is rejected for
directories and deletable identities and is enabled only for identified
reciprocal reads of a live opposite-process create-once publisher. Conditional
cleanup reads use it only while the opposite publisher remains responsible;
locally published or post-loss cleanup reads remain strict.

Every registry insertion shape now carries `SharedWriterExpected`; create-once
publisher entries explicitly store `false`. Both embedded C# helpers declare
and receive `expectSharedWriter` separately from the broader `shareWrite`
handle flag, retain it through second-open revalidation, and reject
inconsistent directory, deletable, or non-share-write combinations.

The fake-backend replacement helper, retained original, and replacement
residual acquisitions remain strict. Static regressions bind all required
peer-publisher sites, both conditional cleanup paths, all three strict fake-
backend acquisitions, the private C# signature, both call paths, registry
shapes, and final exact source counts.

Mandatory clean-state security now independently recognizes Candidate 43 by
its exact no-directory ten-file common and eleven-file stale topologies rather
than colliding with Candidate 34's shared stop-request schema. It requires 48
common roots, one stale root, 491 files, 1,640,880 evidence bytes, a 107,813-
byte manifest, and the exact recorded SHA-256. The combined preserved set is
exactly 147 roots.

The final coordinator, broker, and adversarial bytes are repinned in both
mandatory security and the synthetic static mirror. The adversarial module
AST is 579,408 bytes at SHA-256
`807AAE238B11EB3984B37E2D606DFB470AC9815CE853474872C139C0D64D6067`;
the expanded preserved-evidence fixture literal is 9,600 UTF-8 bytes; and the
remaining-function mirror is 95,961 UTF-8 bytes. The final security source is
pinned by the candidate table below, and its extracted
`Test-IrS1EntryContracts` source has SHA-256
`E5C081838FF88AD5B2358C8322DBF263861EC5D2B2200D19A3E25F81D9E8C23A`.

The contradictory project-memory handoff is replaced by Candidate 44's exact
rejection and Candidate 45's exact pending-review state.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 214,076 | `35D0826C439A47798521D227102B3A485737CD076678F0CDD0C4722C49AE6BCC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 365,385 | `59452CD9A437AA52EA0F53C08542DFE36C4ED28D2D7C2910B782BF3A7ABA66CA` |
| `tests/test_ir_s1_boundary_adversarial.py` | 213,216 | `AE88215C619C86FD403692A7703AB1546B626B69BA8EC897A0EB1C429C6668AC` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `70A79C27E7B3C19CB7FE3A33124C950945C56B4BBC8D36584EF22D4881EBAA98` |
| `src/mrie/doctor.py` | 51,472 | `797FCE15046B284834A969D0ED172995CEECFDFFA5CDE47B00BF8B91CFEFDF73` |
| `tests/test_cli.py` | 12,896 | `94DFB93C8B29A1E8BB3A54ABE5CDA87EDE842DE19C0190A0D4F069DFE6D76B21` |
| `tests/test_doctor.py` | 52,304 | `4D261DBBA457F85EE024D180A86F592332CA28AB8D21F40C821D34EF61EF433C` |
| `tests/test_ir_s1_synthetic_gate.py` | 362,934 | `655A22535178618C957BDB8E326DBC1CBD194BD6E0E90607C7811D1E187BD508` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`DB6424AE449ADCE317466EA1FA6D484C9F2D270993FE966D01520D4187F6A0F8`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 45 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 45 lifecycle:** \`<GOVERNED_CANDIDATE_45_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 180,940 bytes at
SHA-256
`0FCE34809A4C0DC94380CDECD5F82E38ED81D1E8A6874B30E7B0F88CE4EE9D27`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 180,986 bytes at
SHA-256
`02ECE1068B9EB018E5EA9F8FF00EFEA0EAB013431AADF4C3E13ABCA752DDA8C9`.

The helper requires the exact current-candidate control, active-checkpoint,
authorization, and offline-freeze lines; Candidate 44's fixed rejection;
Candidate 43's fixed execution outcome; Candidate 42's fixed rejection and
freeze-preparation date; and Candidate 41's fixed execution outcome. It
rejects the obsolete dynamic labels `Latest reviewed candidate`, `Latest
static-review outcome`, `Latest execution outcome`, and `Status date`. Its
case-insensitive ASCII-space/U+00A0 inventory permits only the exact five
Candidate 45 current-state lines for the selected lifecycle state.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`6C3E8C0FEF099B38DF70E364C04B91E4EAAD1F80838FBAC32F1E933CA7C76FC0`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 8,722
bytes at SHA-256
`996863ED07B078A21A079FF738EA56F23A033942A0001921F3407010C5CF8B15`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,773 UTF-8
bytes at SHA-256
`466F17DD8B86B557EFBA420BDDB341E45B79EC676159B750938EDE21007D4D74`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 20,142
UTF-8 bytes at SHA-256
`118EDA2698FC9B2C224E1141C531AFB09722E637235FDCBA15D050220907D112`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_45_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_45_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_45_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_45_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_45_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_45_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_45_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_45_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 45 does not delete, rewrite, move, merge, or reinterpret any prior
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
  document, normalized-template, security-function, adversarial-AST, and
  embedded-fixture fingerprints;
- static verification of the explicit live-publisher capability, exact
  required call sites, complete registry shapes, separate embedded-C#
  parameter threading, and strict fake-backend paths;
- static 68-selector, 15/53 split, 38/76 command-inventory, 90% branch and
  statement coverage-floor, and no-omit reconciliation;
- read-only reconstruction of all three preserved failure-evidence aggregates;
  and
- Git whitespace and runtime-residue checks before the final evidence commit.

No `.mrie-coverage-check.json`, `coverage.json`, or additional boundary root
exists. The ignored `.coverage` file last written September 8 and
`.pytest_cache` directory last written August 21 predate Candidate 45 and were
not modified by this work.

No embedded C# compiler, pytest test, project script, security or quality
gate, doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 45 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 45 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent GPT-5.6 Sol / Ultra read-only
exact-byte static review of the final commit, parent, tree, all nine ordinary
Git blobs and worktree bytes, the ordered-manifest digest, complete normalized
phase template, exact semantic and source fingerprints, all seven lifecycle
substitutions, negative whole-document mutations, all three preserved
aggregates, explicit peer-publisher sharing correction, strict nonpublisher
paths, selector and command inventories, coverage policy, timeline, residue,
and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would be
required for one exact bounded offline execution.
