# IR-S1 Replacement Full Candidate 46 — Unexecuted Static Freeze

**Freeze date:** `2026-10-01`
**Preparation timestamp:** `2026-10-01T19:31:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `746ec10fc228cd2216af31db9aa4fe7de2fdf3df`
**Preparation-parent tree:** `4c11e696346f099ac3e73c689241e8e82c12bcf4`
**User authorization:** `cpntinue`
**Context-bound scope:** record Candidate 45's rejection; correct its one P1 finding; bind matching static regressions; preserve all three failure aggregates; repin final identities; and freeze Candidate 46
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 45 was rejected

Fresh independent GPT-5.6 Sol / Ultra exact-byte static review returned
`REJECT / ONE_P1 / ZERO_P2 / ZERO_P3` for exact Candidate 45 commit
`746ec10fc228cd2216af31db9aa4fe7de2fdf3df` and exact 1,175-byte
ordered-manifest SHA-256
`DB6424AE449ADCE317466EA1FA6D484C9F2D270993FE966D01520D4187F6A0F8`.

Both embedded `CreateWriteFlush` implementations made the governed final
pathname visible before its bytes were completely written, durably flushed,
and closed. Waiters used final-path existence as publication, while the
explicit Candidate 45 peer capability allowed the reader to coexist with the
live writer. A trusted scheduler interleaving could therefore expose an empty,
prefix-only, or pre-flush record and falsely fail the mandatory entry. There
was no retry or commit marker.

Candidate 45 is rejected, unexecuted, not accepted, and prohibited from
execution. Exact evidence is in
[`ir_s1_replacement_full_candidate_45_rejection.md`](ir_s1_replacement_full_candidate_45_rejection.md).

## Bounded correction

Candidate 46 publishes every ordinary governed create-once record through a
same-directory private staging pathname formed by appending `.pending` to the
normalized final pathname. The staging handle is created exclusively with
`CREATE_NEW`; all canonical bytes are written; `FlushFileBuffers` succeeds;
the staging object is validated as a regular, single-link object at that exact
staging pathname; and the writer handle is closed before publication.

Publication then uses `MoveFileEx` with only `MOVEFILE_WRITE_THROUGH`. The
absence of `MOVEFILE_REPLACE_EXISTING` preserves create-once collision
failure. Because staging and final names share one directory and volume, the
rename makes the complete flushed object visible atomically under the final
name. Only after that move succeeds does the publisher acquire and retain the
ordinary strict final read identity.

The Candidate 45 `SharedWriterExpected` PowerShell capability, registry
property, C# fields and parameters, `ShareWrite` peer exception, and all 23
explicit call-site uses are removed. Directories retain only their required
directory-compatible sharing; ordinary record files are strict. The maximum
228-character final evidence path plus the eight-character `.pending` suffix
is statically bound to 236 characters under the existing 240-character hard
ceiling.

Static regressions bind staging-name derivation, exclusive `CREATE_NEW`,
flush-before-close-before-move ordering, no-replace write-through publication,
strict final retention, complete removal of shared-writer state and call
sites, unchanged strict fake-backend paths, and the new staging path-capacity
bound in both embedded copies and both static mirrors.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 211,730 | `E3DC9796F0414D2F9F5A6C8B6F65E18BA1364548277042EA06A6A9FA896742F4` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `FFE5B840A3FE4DF7AC2A953A8F8C42827E4DFF5831318F3B9ED12CC8918318F3` |
| `src/mrie/doctor.py` | 52,281 | `2184F1E5D391D63F7B285B70D045FFE9CA8E7CAC031EB0F2C43042369A214FE0` |
| `tests/test_cli.py` | 12,896 | `077EC9AEFD43FB076AF9B1681ACD416219F3013B62038CBA1A3B5AC9FBD110B7` |
| `tests/test_doctor.py` | 52,528 | `6F6F2C8CD8D2B49C67556709C9A60698AEDE46155AC2F4EA3CC04A4B4C6A4BDF` |
| `tests/test_ir_s1_synthetic_gate.py` | 361,625 | `F08CA5E98EBD701692B989F934EF882F9336521D8DA892675F1741284E5999EC` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`A1BD5DBC48E5208DCAD50E1A6D81F3B93F0660D0D2A669447ED1673B030A61D5`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 46 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 46 lifecycle:** \`<GOVERNED_CANDIDATE_46_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 182,967 bytes at
SHA-256
`A1343744E17E6C8BBD8BAFA26CC5CDA0DEA82035F787E737D04C45D75E444C3E`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 183,013 bytes at
SHA-256
`37E30E92173E0D8BED9D6FC00D61D36A128EEE3252777B01323325CDE7A2FE1C`.

The helper requires the exact current-candidate control, active-checkpoint,
authorization, and offline-freeze lines; Candidate 45's and Candidate 44's
fixed rejections; Candidate 43's fixed execution outcome; Candidate 42's fixed
rejection and freeze-preparation date; and Candidate 41's fixed execution
outcome. It rejects the obsolete dynamic labels `Latest reviewed candidate`,
`Latest static-review outcome`, `Latest execution outcome`, and `Status date`.
Its case-insensitive ASCII-space/U+00A0 inventory permits only the exact five
Candidate 46 current-state lines for the selected lifecycle state.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`5F404A75DFD40BBF5574C38F475B58F225CD517D05EB294494E872265048490A`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_45_rejection_anchor`, `candidate_44_rejection_anchor`,
`candidate_43_outcome_anchor`, `candidate_42_rejection_anchor`,
`candidate_42_freeze_date_anchor`, `candidate_41_outcome_anchor`,
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It is 9,400 bytes at SHA-256
`421332DD89B2578A8455F7E294758AE6816F0BA9CEAA8F99120A49A657C2AE71`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,820 UTF-8
bytes at SHA-256
`14C3042EA831A9FF8CEFA22F4615599C92C3551FD9110D6C36748BBBE774EDCD`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 20,500
UTF-8 bytes at SHA-256
`2519CD86B81D3E57BF05D0C70C5F0BD7940F7EF10AC6657CD360B7B2D26B8944`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_46_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_46_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_46_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_46_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_46_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_46_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_46_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_46_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved static fingerprints and failure evidence

The adversarial module AST is 577,615 bytes at SHA-256
`1D276E07FEB897BA26565E1B3088CB3BBBE75613270BB657346BEDCAB6B26645`.
The preserved-evidence fixture literal remains 9,600 UTF-8 bytes at SHA-256
`98F18456F57A2089363E61FD6FED3F140503C4DA5F5E23B9683FB72748177520`.
The remaining-function mirror is 94,432 UTF-8 bytes at SHA-256
`0D9A7867077C0A064B0EF643278A0F27716E121104C068944BF6A830483D325D`.
The final security source is pinned by the candidate table above, and its
extracted `Test-IrS1EntryContracts` source remains 27,746 bytes at SHA-256
`E5C081838FF88AD5B2358C8322DBF263861EC5D2B2200D19A3E25F81D9E8C23A`.

Candidate 46 does not delete, rewrite, move, merge, or reinterpret any prior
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
Candidate 46 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 46 freeze is prepared solely as static review evidence.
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
