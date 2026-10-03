# IR-S1 Replacement Full Candidate 49 — Unexecuted Static Freeze

**Freeze date:** `2026-10-03`
**Preparation timestamp:** `2026-10-03T07:47:50-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `85fee5154c4baad37eb574f7ad71126c18022ca7`
**Preparation-parent tree:** `02e9e60f8fcf1abe2a5c3b2411b9c2d168d4bb5c`
**User authorization:** `continue`
**Context-bound scope:** preserve Candidate 48's failed outcome and all 147 exact failure-evidence roots; correct the preserved-state generic-list identity; add a matching static regression; rotate and repin the governed lifecycle and all affected exact identities; and freeze Candidate 49 without executing it
**Scope:** bounded Tier 3 static correction only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 48 failed

Candidate 48's one exact bounded offline command ran once from authorization
commit `5f88f5428e23d517cb823d029fd36ca2d54c58f2` and exited 1 after
96.1 seconds during initial security. In
`Get-IrS1PreservedFailureStates`, the result of an `if` expression was assigned
to `$preservedStateNames`. PowerShell enumerated the selected
`List[string]` through its success-output stream, so the receiving variable
held emitted strings rather than the list object. The subsequent `.ToArray()`
call therefore targeted `System.String` and failed closed.

`pip check`, the 68-selector focused gate, coordinator, broker, synthetic
child, and rehearsal never started. No Candidate 48 runtime root or successful
runtime proof was created. Candidate 48 is `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Exact evidence is in
[`ir_s1_replacement_full_candidate_48_execution_outcome.md`](ir_s1_replacement_full_candidate_48_execution_outcome.md).

## Bounded correction

Candidate 49 gives `$preservedStateNames` the explicit static type
`System.Collections.Generic.List[string]`, initializes it to `$null`, and
selects the Candidate 43 or schema-specific list by ordinary statements. It
fails closed if selection produces `$null`, retains the existing count checks,
copies the list with `.ToArray()`, and sorts only that copied array. This keeps
the list object out of PowerShell expression-output enumeration.

The matching static regression requires the exact corrected block, rejects the
former `$preservedStateNames = if` pattern, binds the complete security file
identity, and requires selection to occur before `.ToArray()`. No coordinator,
broker, adversarial, check, doctor behavior, embedded C#, or atomic-publication
implementation was changed.

Candidate 48's staged-publication correction remains exact: ordinary governed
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
| `tests/test_ir_s1_boundary_adversarial.py` | 211,730 | `E3DC9796F0414D2F9F5A6C8B6F65E18BA1364548277042EA06A6A9FA896742F4` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,267 | `053E9F130681103B3DDF7DA8CAD228F6F52C36B88664C74355C37279DC0E7C11` |
| `src/mrie/doctor.py` | 56,572 | `032C907BC809B87DAB209142478983B56252B706C68594E7A7C08B30A000A1D6` |
| `tests/test_cli.py` | 12,896 | `307DED5B1C79F1BAA15BEF701E4E5178BB5594B64FC68B0C97C3F795DC362225` |
| `tests/test_doctor.py` | 53,194 | `A75CBFCA3CAE33E2E1BCC6280720FDF0BDEAAEA31A759FACF895C891BC7F64DC` |
| `tests/test_ir_s1_synthetic_gate.py` | 363,889 | `883E20A09E7F294BCFF04D04F4D94C85B06C6778171743051BB2B656D542ED44` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`A0CCD870F999C7C4CD5FB998AFD65B814F169F875EAF4D7789091273A45038A9`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 49 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

`**Candidate 49 lifecycle:** \`<GOVERNED_CANDIDATE_49_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 189,723 bytes at
SHA-256
`87B4A45DD3333C090F10D83297011A60563F4374120B1142EC5FDE988D6E159D`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 189,769 bytes at
SHA-256
`07D17C8E7BC4DB9B33056FF6F688FDEA8F0EBA678E351BA8C8637962DD295F7D`.

All seven substitutions normalize to the same bytes and digest. Each has
exactly five Candidate 49 semantic lines. The helper requires the exact
current-candidate control, active-checkpoint, authorization, and offline-
freeze lines; Candidate 48's fixed failed outcome; Candidates 47, 46, 45, and
44's fixed rejections; Candidate 43's fixed outcome; Candidate 42's fixed
rejection and freeze-preparation date; and Candidate 41's fixed outcome. It
rejects `Latest reviewed candidate`, `Latest static-review outcome`, `Latest
execution outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`4B9B01D8C62DF4AE1AC6CF7D1A7971CD9D94B5781CF8FD7B0721973AF7748E50`.

The compact ordered semantic-contract JSON object includes the control,
active, authorization, freeze, Candidate 48 outcome, fixed historical anchors,
forbidden labels, lifecycle placeholder, and normalized-template identity. It
is 13,000 bytes at SHA-256
`572D7D1E3D01CC0A62C9C19C5C03CB191E91FC82F25441421181D1FDB75C800A`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,120 UTF-8
bytes at SHA-256
`A814C92A7EE84649EEE4C3C8BEE32D706F56CBD68485BDB776872939A758BDD8`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 22,505 UTF-8
bytes at SHA-256
`7117E068E810F970B253F9453318368636561282D284F642140F9DC269DEF3A5`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_49_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_49_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_49_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_49_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_49_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_49_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_49_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_49_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

The newline-inclusive PowerShell AST extent for
`Get-IrS1PreservedFailureStates` is 9,490 UTF-8 bytes at SHA-256
`8A9CBFE180E242E3C670B3257FD2F9104F694355A2FA17D719DA196F5ED0BBFE`.
The exact `_candidate27_security_contract_surface_is_exact()` AST source is
1,671 UTF-8 bytes at SHA-256
`D49A2AF049AAD5E83093D785985D246F6266D3B659F869753A6833D13EA1653D`.
The selected complete security/current-checkpoint regression source is 9,165
UTF-8 bytes at SHA-256
`92515BF71EB08BD970571186AF8291379DFD91D4E2FE4914F04BEB7A1B287A8C`.

## Preserved static fingerprints and failure evidence

The adversarial module AST remains 577,615 bytes at SHA-256
`1D276E07FEB897BA26565E1B3088CB3BBBE75613270BB657346BEDCAB6B26645`.
The preserved-evidence fixture literal remains 9,600 UTF-8 bytes at SHA-256
`98F18456F57A2089363E61FD6FED3F140503C4DA5F5E23B9683FB72748177520`.
The remaining-function mirror remains 94,432 UTF-8 bytes at SHA-256
`0D9A7867077C0A064B0EF643278A0F27716E121104C068944BF6A830483D325D`.
The newline-inclusive `Test-IrS1EntryContracts` source remains 27,746 UTF-8
bytes at SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.
The two embedded `MrieIrS1RetainedPath` copies remain byte-identical at 14,041
UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 49 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. Independent read-only reconstruction reconciled the only 147
boundary roots and their exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |

Candidate 43 topology remains 48 common roots and one stale root. The three
aggregates contain 1,079 files. None is `PASS_SYNTHETIC` evidence.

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
- static verification that only the intended security helper, its regression,
  and lifecycle/governance surfaces changed among the nine candidate files;
- static preservation of staged exclusive create, write/flush/close ordering,
  no-replace write-through move, strict final retention, complete shared-
  writer removal, and the 236-character staging capacity;
- static preservation of the 68-selector 15/53 split, 38/76 command
  inventories, 90% branch and statement coverage floors, and no-omit policy;
- independent read-only reconstruction of all three failure aggregates; and
- Git whitespace and runtime-residue checks before the final evidence commit.

No embedded C# compiler, pytest test, project script, security or quality gate,
doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 49 runtime result or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 49 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent GPT-5.6 Sol / Ultra read-only
exact-byte static review of the final commit, parent, tree, all nine ordinary
Git blobs and worktree bytes, the ordered-manifest digest, complete normalized
phase template, exact semantic and source fingerprints, all seven lifecycle
substitutions, corrected generic-list identity, matching static regression,
all three preserved aggregates, atomic staged publication, strict final
retention, shared-writer removal, selector and command inventories, coverage
policy, timeline append-only status, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would be
required for one exact bounded offline execution.
