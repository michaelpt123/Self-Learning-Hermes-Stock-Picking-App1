# IR-S1 Replacement Full Candidate 47 — Unexecuted Static Freeze

**Freeze date:** `2026-10-02`
**Preparation timestamp:** `2026-10-02T09:34:27-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `1f7ba56299f2b98013f632457d9660785d4777cc`
**Preparation-parent tree:** `837d20283e14f7368f11619b86e0a979b797651d`
**User authorization:** `continue`
**Context-bound scope:** record Candidate 46's rejection; correct its stale mandatory security-function fingerprint and duplicate continuity number; rotate the governed lifecycle; preserve the implementation and all three failure aggregates; repin final identities and fingerprints; and freeze Candidate 47
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 46 was rejected

Fresh independent GPT-5.6 Sol / Ultra exact-byte static review returned
`REJECT / ONE_P1 / ZERO_P2 / ONE_P3` for exact Candidate 46 commit
`1f7ba56299f2b98013f632457d9660785d4777cc` and exact 1,175-byte
ordered-manifest SHA-256
`A1BD5DBC48E5208DCAD50E1A6D81F3B93F0660D0D2A669447ED1673B030A61D5`.

The exact extracted `Test-IrS1EntryContracts` source is 27,746 UTF-8 bytes at
SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`,
but Candidate 46's freeze and mandatory static helper pinned Candidate 45's
obsolete digest
`E5C081838FF88AD5B2358C8322DBF263861EC5D2B2200D19A3E25F81D9E8C23A`.
The focused gate selects a mandatory test that asserts that helper, so the
mandatory static gate could not pass. `PROJECT_MEMORY.md` also assigned item
number `30.` twice.

Candidate 46 is rejected, unexecuted, not accepted, and prohibited from
execution. Exact evidence is in
[`ir_s1_replacement_full_candidate_46_rejection.md`](ir_s1_replacement_full_candidate_46_rejection.md).

## Bounded correction

Candidate 47 changes no coordinator, broker, adversarial, check, or security
implementation bytes. It replaces only the stale expected security-function
SHA-256 with the actual exact digest, records Candidate 46's rejection,
corrects the duplicate continuity number, rotates the complete governed
lifecycle to Candidate 47, and repins the resulting identities and source
fingerprints.

Candidate 46's atomic-publication correction therefore remains exact. Every
ordinary governed create-once record is written and durably flushed under an
exclusive same-directory `.pending` name. The writer is closed before a
no-replace `MOVEFILE_WRITE_THROUGH` move publishes the complete object under
the final name. Only after successful publication is the strict final read
identity acquired and retained. The `SharedWriterExpected` capability and all
23 explicit uses remain absent, and the maximum staged path remains 236
characters under the 240-character hard ceiling.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 211,730 | `E3DC9796F0414D2F9F5A6C8B6F65E18BA1364548277042EA06A6A9FA896742F4` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `FFE5B840A3FE4DF7AC2A953A8F8C42827E4DFF5831318F3B9ED12CC8918318F3` |
| `src/mrie/doctor.py` | 54,186 | `46B1FF3ED3470AD8D6373F9D2C4C28E73738920A4C709E1816C03C8848201F42` |
| `tests/test_cli.py` | 12,896 | `2F553A5D30D2FBBB188A3721133B94D7BE02B59F656924F599982CF7BC527AE4` |
| `tests/test_doctor.py` | 52,752 | `C8E4E4159990A49EBB5429843DC37A0515913EAD869ED55A51E3DA2B92033CA1` |
| `tests/test_ir_s1_synthetic_gate.py` | 361,845 | `BDFF8B011123EEEF3A5352C42DE7EBC0FF0B2619871A91EEDE436EB7670F49FF` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`C73D461E5694A62780E7338185EC70557B929618EC50DA6DAACB463467706FFC`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 47 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 47 lifecycle:** \`<GOVERNED_CANDIDATE_47_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 185,551 bytes at
SHA-256
`A6E9FDF2EC6A8B86257B0CD78BBEE52B798418171A8EC55EC291F1A44D2E7DC2`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 185,597 bytes at
SHA-256
`32E46BE721E1557E99C0837D4728E9ECDCCFCB6357C6A95BF59C1535025A4275`.

The helper requires the exact current-candidate control, active-checkpoint,
authorization, and offline-freeze lines; Candidate 46's, Candidate 45's, and
Candidate 44's fixed rejections; Candidate 43's fixed execution outcome;
Candidate 42's fixed rejection and freeze-preparation date; and Candidate
41's fixed execution outcome. It rejects the obsolete dynamic labels `Latest
reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date`. Its case-insensitive ASCII-space/U+00A0 inventory
permits only the exact five Candidate 47 current-state lines for the selected
lifecycle state.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`F86F6CA9703B6DA18D55E0DF70D49E1462FF7A29557A8D267D2AD4F7E5EA4257`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_46_rejection_anchor`, `candidate_45_rejection_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 10,983
bytes at SHA-256
`DB502D3DA4AE3B06638C50216BBB4B0F6759C885F3C90471E57B96C6C110DCEF`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,974 UTF-8
bytes at SHA-256
`4174D967BE93BD4018A9777336D3243DFD6F319DC66ED2291BFB2CC27634E99A`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 20,858
UTF-8 bytes at SHA-256
`4692D6FE4BE5050353E65CB8296A3157F2115E3302BCEFA0FA3F326C0D52EBBF`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_47_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_47_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_47_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_47_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_47_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_47_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_47_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_47_non_lifecycle_template_mutations`; and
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

Candidate 47 does not delete, rewrite, move, merge, or reinterpret any prior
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
  Candidate 46's exact identities and that only the four lifecycle/regression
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

No embedded C# compiler, pytest test, project script, security or quality
gate, doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 47 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 47 freeze is prepared solely as static review evidence.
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
