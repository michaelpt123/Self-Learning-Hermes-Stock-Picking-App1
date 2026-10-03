# IR-S1 Replacement Full Candidate 50 — Unexecuted Static Freeze

**Freeze date:** `2026-10-03`
**Preparation timestamp:** `2026-10-03T11:47:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `8b1b91dbf88d4395edb817f1a8ff9a6979c744ee`
**Preparation-parent tree:** `fbfab2716f8572f0f1b5964284d988738d536cdd`
**User authorization:** `continue`
**Context-bound scope:** preserve Candidate 49's failed outcome and all 148 exact failure-evidence roots; distinguish Candidate 49's exact new root from Candidate 43 evidence in mandatory security and the adversarial preservation fixture; add matching static regressions; rotate and repin the governed lifecycle and all affected exact identities; and freeze Candidate 50 without executing it
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 49 failed

Candidate 49's one exact bounded offline command ran once from authorization
commit `f0e9735bc3d9715dff4def01777210517e4330cb` and exited 1 after
347.7 seconds. Initial security and `pip check` passed. The exact 68-selector
focused gate returned 20 passed and 48 failed in 236.07 seconds, then the gate
stopped. No later check ran.

The execution created one 10-file, 33,608-byte pre-readiness failure root with
a 2,357-byte compact manifest at SHA-256
`D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0`.
Its exact name is
`ir-s1-test-mutable-backend-replacement-000000000-64cd15dbcc88bc323f8ed56a7bad39ea913ced551193250bafa1828e46ceeb00`.
It records `COORDINATOR_FAIL_CLOSED` at `ORCHESTRATE_REHEARSAL`, no broker-
started, terminal, failure, or pass record, zero active processes at cleanup,
and no remaining synthetic destination.

The adversarial module's session autouse preservation fixture treated every
10-file common pre-readiness topology as Candidate 43 evidence. Once the exact
Candidate 49 root existed, the fixture folded it into Candidate 43 and failed
the exact 49-root / 491-file Candidate 43 aggregate assertions. That one setup
failure cascaded across the remaining dynamic selections and produced the 48
reported failures. It does not establish 48 independent broker defects.

Candidate 49 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Exact evidence is in
[`ir_s1_replacement_full_candidate_49_execution_outcome.md`](ir_s1_replacement_full_candidate_49_execution_outcome.md).

## Bounded correction and remaining uncertainty

Candidate 50 recognizes the exact Candidate 49 state-root name before the
Candidate 43 topology branch in both mandatory security and the adversarial
preservation fixture. It requires the common 10-file topology and
`mutable_backend_replacement` scenario, reconstructs the exact 10-file
manifest, and binds the root, file, byte, manifest-byte, and manifest-digest
identities above. Candidate 43 remains exactly 48 common roots plus one stale
root. The mandatory total becomes 148 preserved roots.

Matching static regressions bind the full fixture AST mirror, the corrected
security selection branch, the updated frozen adversarial identity, the full
security-file digest, and all four aggregate contracts. Candidate 50 does not
change coordinator, broker, entry-path, atomic-publication, or embedded C#
behavior.

The exact failure root proves a real pre-readiness broker/coordinator result,
but Candidate 49's cascade prevented the bounded gate from exposing a clean
per-scenario result set. Candidate 50 therefore makes no claim that the
underlying broker-readiness issue is fixed. A future execution could occur
only after fresh exact-byte approval, explicit user acceptance, and a separate
one-attempt authorization.

Candidate 46's staged-publication correction remains exact: ordinary governed
create-once records are written and durably flushed under exclusive same-
directory `.pending` names; writers close before no-replace
`MOVEFILE_WRITE_THROUGH` moves publish final names; and only strict final read
identities are retained. `SharedWriterExpected` and all 23 former uses remain
absent, and the maximum staged path remains 236 characters under the 240-
character ceiling.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 213,316 | `0616D89EF53A8A9871A92FB2B359B52039D95432EAFED1B845EA25EB5D09EA43` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 248,416 | `5AFE2C3D5DB0AB4BFAF964DE591CBA202F3F602EEB72EF3A8D26FCDEAE89354B` |
| `src/mrie/doctor.py` | 57,853 | `DC3B3FC5703C3E5F2C635651DA25FBAFBB423A0CDD8F74701D860231C1EB6D10` |
| `tests/test_cli.py` | 12,896 | `AAF3E6A8CF662DAAECCBB0BCC5D91B0A5CCA389B57C9BB0B23DD80EA1C226B74` |
| `tests/test_doctor.py` | 53,412 | `6EE00326F4AAACDA631EA965305E16FF5678EAF863B447F111E92934BBC5D62A` |
| `tests/test_ir_s1_synthetic_gate.py` | 366,293 | `A2251CD6EB51909D203CD16217826D945139DEC175F4B98B0AEB7DF8B3F09D0E` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`3855F95AEB5327AE54D96B07AC3E03F4350AC9F9CEC136AD175CC63DA6C676FF`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 50 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 50 lifecycle:** \`<GOVERNED_CANDIDATE_50_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 190,797 bytes at
SHA-256
`1EF4A2A3A39767700D1E8ACB9611ABFEC93E46DA384824ABB591B515264CB608`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 190,843 bytes at
SHA-256
`916FD85E268B897A12A23AE0096BB9463F3FF9D9A8808016F01B2329AD24ED0F`.

All seven substitutions normalize to the same bytes and digest. Each has
exactly five Candidate 50 semantic lines. The helper requires the exact
current-candidate control, active-checkpoint, authorization, and offline-
freeze lines; Candidate 49's and Candidate 48's fixed failed outcomes;
Candidates 47, 46, 45, and 44's fixed rejections; Candidate 43's fixed
outcome; Candidate 42's fixed rejection and freeze-preparation date; and
Candidate 41's fixed outcome. It rejects `Latest reviewed candidate`, `Latest
static-review outcome`, `Latest execution outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`A7AC025CC1AA49EF7E5BE90DAAB56D59E10A25F33FCA1A349FDAB2D2CDEF4933`.

The compact ordered semantic-contract JSON object has keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_49_outcome_anchor`,
`candidate_48_outcome_anchor`, `candidate_47_rejection_anchor`,
`candidate_46_rejection_anchor`, `candidate_45_rejection_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 14,106
bytes at SHA-256
`961951A07824AC1E075FCB7BAB1A330B74A2CA0D064A996EE916384C12774F44`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,183 UTF-8
bytes at SHA-256
`8868EE88E440A7DE883481B2EF9AF5F82750AF117694597652FD1CB7FE0C2825`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 23,482 UTF-8
bytes at SHA-256
`2722BE5A452E03098044C0CDB4F82AD22E0B5E3AB0AFD5EC90DC4CE6438A7918`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_50_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_50_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_50_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_50_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_50_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_50_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_50_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_50_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

The newline-inclusive PowerShell AST extent for
`Get-IrS1PreservedFailureStates` is 10,625 UTF-8 bytes at SHA-256
`07AD46D25D10B38128FB3CF66617D56519F96C8E2874177BD6AD7E415BBC0F4A`.
The exact `_candidate27_security_contract_surface_is_exact()` AST source is
1,799 UTF-8 bytes at SHA-256
`394B75F73F505E4AB79A04574A5FBECFC7301D6884EC34D9CBB57FA6AB23F415`.
The selected complete security/current-checkpoint regression source is 9,965
UTF-8 bytes at SHA-256
`04F55D477AAC6CF8D6A912AEC47894249F246680AD889DDCBB559B97F5A025F2`.

## Preserved static fingerprints and failure evidence

The adversarial module AST is 582,299 bytes at SHA-256
`0F79910E39C546BB0D20B5B8B5A3051B3E26D1D15354BDF37C2F7339CBC2456D`.
The preserved-evidence fixture literal is 11,034 UTF-8 bytes at SHA-256
`17DA474CDCA6E2E39ABC474FF781AEB0971F439BF965AB09C6D63DBB242157ED`.
The remaining-function mirror remains 94,432 UTF-8 bytes at SHA-256
`0D9A7867077C0A064B0EF643278A0F27716E121104C068944BF6A830483D325D`.
The newline-inclusive `Test-IrS1EntryContracts` source remains 27,746 UTF-8
bytes at SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.
The two embedded `MrieIrS1RetainedPath` copies remain byte-identical at 14,041
UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 50 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. Independent read-only reconstruction reconciled the only 148
boundary roots and their exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |

Candidate 43 topology remains 48 common roots and one stale root. The four
aggregates contain 1,089 files and 2,893,354 evidence bytes. None is
`PASS_SYNTHETIC` evidence.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle, semantic-contract, three-function, twelve-chunk, pending-
  document, normalized-template, corrected-helper, security-regression,
  security-function, adversarial-AST, and embedded-fixture fingerprints;
- exact anchor-count and forbidden-label reconciliation for the complete
  canonical phase document and all seven lifecycle substitutions;
- static verification that only the intended mandatory security helper,
  adversarial preservation fixture, their regressions, and lifecycle/
  governance surfaces changed among the nine candidate files;
- static preservation of staged exclusive create, write/flush/close ordering,
  no-replace write-through move, strict final retention, complete shared-
  writer removal, and the 236-character staging capacity;
- static preservation of the 68-selector 15/53 split, 38/76 command
  inventories, 90% branch and statement coverage floors, and no-omit policy;
- independent read-only reconstruction of all four failure aggregates; and
- Git whitespace and runtime-residue checks before the final evidence commit.

No embedded C# compiler, pytest test, project script, security or quality gate,
doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 50 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 50 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent GPT-5.6 Sol / Ultra read-only
exact-byte static review of the final commit, parent, tree, all nine ordinary
Git blobs and worktree bytes, the ordered-manifest digest, complete normalized
phase template, exact semantic and source fingerprints, all seven lifecycle
substitutions, exact Candidate 49 failure-root admission, matching static
regressions, all four preserved aggregates, atomic staged publication, strict
final retention, shared-writer removal, selector and command inventories,
coverage policy, timeline append-only status, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would be
required for one exact bounded offline execution.
