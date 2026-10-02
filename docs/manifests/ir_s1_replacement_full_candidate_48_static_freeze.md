# IR-S1 Replacement Full Candidate 48 — Unexecuted Static Freeze

**Freeze date:** `2026-10-02`
**Preparation timestamp:** `2026-10-02T15:17:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `be6ad13575cfeb4ae580d9347aeb855bd4fffed6`
**Preparation-parent tree:** `bc8f07736a40c2311f2ee6ae6b0c3c8c037edb20`
**User authorization:** `continue`
**Context-bound scope:** record Candidate 47's rejection; correct its stale project-memory freshness date; rotate the governed lifecycle; preserve the implementation, corrected security-function fingerprint, and all three failure aggregates; repin final identities and fingerprints; and freeze Candidate 48
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 47 was rejected

Fresh independent GPT-5.6 Sol / Ultra exact-byte static review returned
`REJECT / ZERO_P1 / ZERO_P2 / ONE_P3` for exact Candidate 47 commit
`be6ad13575cfeb4ae580d9347aeb855bd4fffed6` and exact 1,175-byte
ordered-manifest SHA-256
`C73D461E5694A62780E7338185EC70557B929618EC50DA6DAACB463467706FFC`.

`docs/PROJECT_MEMORY.md` still said `Last updated: October 1, 2026` while
recording Candidate 46 and Candidate 47 events from October 2. Candidate 32
established the same stale continuity-heading defect as P3. Candidate 47's
freeze required any P1, P2, or P3 to reject the exact bytes, so the one P3 was
dispositive.

Candidate 47's atomic staged publication, strict final retention, shared-writer
removal, corrected security-function fingerprint, path-capacity bound, and all
other reviewed static invariants reconciled. Candidate 47 is rejected,
unexecuted, not accepted, and prohibited from execution. Exact evidence is in
[`ir_s1_replacement_full_candidate_47_rejection.md`](ir_s1_replacement_full_candidate_47_rejection.md).

## Bounded correction

Candidate 48 changes no coordinator, broker, adversarial, check, or security
implementation bytes. It corrects only the stale project-memory freshness
date, records Candidate 47's rejection, rotates the complete governed lifecycle
to Candidate 48, and repins the resulting identities and source fingerprints.

Candidate 47's exact technical correction therefore remains exact. Every
ordinary governed create-once record is written and durably flushed under an
exclusive same-directory `.pending` name. The writer is closed before a
no-replace `MOVEFILE_WRITE_THROUGH` move publishes the complete object under
the final name. Only after successful publication is the strict final read
identity acquired and retained. The `SharedWriterExpected` capability and all
23 explicit uses remain absent, the maximum staged path remains 236 characters
under the 240-character hard ceiling, and the actual security-function digest
remains pinned.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 211,730 | `E3DC9796F0414D2F9F5A6C8B6F65E18BA1364548277042EA06A6A9FA896742F4` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `FFE5B840A3FE4DF7AC2A953A8F8C42827E4DFF5831318F3B9ED12CC8918318F3` |
| `src/mrie/doctor.py` | 55,593 | `7F150D93C160AC4BC0B2A40C600A462FA772AFEABE8CCE80B58E9C7425F85CFB` |
| `tests/test_cli.py` | 12,896 | `B7C817F7B3EA47E71B970756C4E9E653A94892C880DC91BD03884B7C9D58D8CD` |
| `tests/test_doctor.py` | 52,976 | `EA445FDD3E0C4277B11A999938EF8CAA56B00E82B1151355EE8AE941F349960C` |
| `tests/test_ir_s1_synthetic_gate.py` | 362,065 | `207370A3F7B83CEFA404870BA55B2B708D9329C97EB11D494F506F8A0D87DD4E` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`C35049D5D495E8EA3BAE7E6BC644194176CA196882E4884663E79310AB47F776`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 48 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 48 lifecycle:** \`<GOVERNED_CANDIDATE_48_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 187,875 bytes at
SHA-256
`2038B2E3C878191DF28D48F7354D738626DCD771E4A2AF63F7635D3BE3EAE5D3`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly
187,921 bytes at SHA-256
`825AB16ED23C071B005FB46E44441F45FE4AFAE630CA1DA71C56AA999F91B66F`.

The helper requires the exact current-candidate control, active-checkpoint,
authorization, and offline-freeze lines; Candidate 47's, Candidate 46's,
Candidate 45's, and Candidate 44's fixed rejections; Candidate 43's fixed
execution outcome; Candidate 42's fixed rejection and freeze-preparation date;
and Candidate 41's fixed execution outcome. It rejects the obsolete dynamic
labels `Latest reviewed candidate`, `Latest static-review outcome`, `Latest
execution outcome`, and `Status date`. Its case-insensitive
ASCII-space/U+00A0 inventory permits only the exact five Candidate 48
current-state lines for the selected lifecycle state.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`A52D24F38F6B40E83E5DE3868DAC9D6B55CACE9B3A09406CF459FC80F9D47E80`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_47_rejection_anchor`, `candidate_46_rejection_anchor`,
`candidate_45_rejection_anchor`, `candidate_44_rejection_anchor`,
`candidate_43_outcome_anchor`, `candidate_42_rejection_anchor`,
`candidate_42_freeze_date_anchor`, `candidate_41_outcome_anchor`,
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It is 12,196 bytes at SHA-256
`597AE0227A4668DBAD1805CF6C267569B9B0A795132D88C3492E6DCE89CAD8E4`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,035 UTF-8
bytes at SHA-256
`22AF37DC908B4D03198449F99647B6754DC5C183B0C2C58BB5CCC1FB82871066`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 21,216
UTF-8 bytes at SHA-256
`51DF11DC1DF96DDFB556DC1CBD69A878B5FB98EB4E9FD837177D8F2C8B5FEFB8`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_48_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_48_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_48_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_48_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_48_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_48_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_48_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_48_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved static fingerprints and failure evidence

The adversarial module AST is 577,615 bytes at SHA-256
`1D276E07FEB897BA26565E1B3088CB3BBBE75613270BB657346BEDCAB6B26645`.
The preserved-evidence fixture literal remains 9,600 UTF-8 bytes at SHA-256
`98F18456F57A2089363E61FD6FED3F140503C4DA5F5E23B9683FB72748177520`.
The remaining-function mirror is 94,432 UTF-8 bytes at SHA-256
`0D9A7867077C0A064B0EF643278A0F27716E121104C068944BF6A830483D325D`.
The final security source is pinned by the candidate table above, and its
extracted `Test-IrS1EntryContracts` source is 27,746 UTF-8 bytes at SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.
The two embedded `MrieIrS1RetainedPath` source copies remain byte-identical at
14,041 UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 48 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The disjoint 147-root preserved set remains:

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
- static verification that the five unchanged implementation/gate files retain
  Candidate 47's exact identities and that only the four lifecycle/regression
  surfaces changed;
- static verification of staged exclusive create, write/flush/close ordering,
  no-replace write-through move, strict final retention, complete shared-
  writer removal, and 236-character staging capacity;
- static 68-selector, 15/53 split, 38/76 command-inventory, 90% branch and
  statement coverage-floor, and no-omit reconciliation inherited unchanged
  from the exact frozen gate surfaces;
- preservation of all three previously reconciled failure-evidence aggregates;
  and
- Git whitespace and runtime-residue checks before the final evidence commit.

No embedded C# compiler, pytest test, project script, security or quality gate,
doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 48 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 48 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent GPT-5.6 Sol / Ultra read-only
exact-byte static review of the final commit, parent, tree, all nine ordinary
Git blobs and worktree bytes, the ordered-manifest digest, complete normalized
phase template, exact semantic and source fingerprints, all seven lifecycle
substitutions, negative whole-document mutations, all three preserved
aggregates, atomic staged publication and strict final retention, selector and
command inventories, coverage policy, timeline, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would be
required for one exact bounded offline execution.
