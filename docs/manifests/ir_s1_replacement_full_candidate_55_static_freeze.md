# IR-S1 Replacement Full Candidate 55 — Unexecuted Static Freeze

**Freeze date:** `2026-10-03`
**Preparation timestamp:** `2026-10-03T20:21:06-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `8629e3c15f1eeaa32d47ee409ffc1268866990ce`
**Preparation-parent tree:** `afc27361ff1b5fe8a3c8f6e2aadb264188a04e99`
**User authorization:** continue project-local offline work until Phase 3 is complete, while retaining every exact per-action boundary imposed by the governing documents
**Context-bound scope:** record Candidate 54's exact rejection; correct its retained-inventory pre-read P1 and incomplete-diagnostic P3; bind every boundary evidence content read, hash, and length to the retained pre-read inventory; recursively reconcile the complete boundary namespace at entry and exit; add exact fail-closed static regressions; preserve all five immutable failure aggregates and all other reviewed invariants; rotate and repin the governed lifecycle and every affected exact identity; and freeze Candidate 55 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 54 review outcome

Candidate 54 received `REJECT / ONE_P1 / ZERO_P2 / ONE_P3` from a fresh
independent GPT-5.6 Sol / Ultra read-only exact-byte static review of commit
`8629e3c15f1eeaa32d47ee409ffc1268866990ce`, parent
`a42aa5ee4188ee2f124592bc5dabbd6a5f898636`, tree
`afc27361ff1b5fe8a3c8f6e2aadb264188a04e99`, and exact 1,175-byte
ordered-manifest SHA-256
`A8CB0EE2393426D01D037CC76DCC422CD10EFCDD56946A80A1439B7BBFE654B1`.

The P1 was a preserved-evidence pre-read race. Production retained one
boundary-tree inventory, but it could later follow a newly inserted reparse-
point `candidate-identities.json` or selected `failure.json` before binding
that path to the retained inventory or performing recursive reparse rejection.
That allowed a project-boundary read before fail-closed topology validation.

The P3 was diagnostic only: the `phase.current` predicate required Candidate
53's fixed execution-outcome anchor, but its failure explanation omitted that
anchor. Candidate 54 remains unexecuted, not accepted, and prohibited from
execution. Exact review evidence is in
[`ir_s1_replacement_full_candidate_54_rejection.md`](ir_s1_replacement_full_candidate_54_rejection.md).

## Bounded Candidate 55 correction

Candidate 55 preserves the retained boundary inventory as the authority for
every later boundary access and adds a complete entry/exit namespace
reconciliation:

1. `Assert-IrS1GuardedBoundaryEntry` requires an exact retained-inventory
   member, the expected retained kind, a currently ordinary non-reparse entry,
   and the retained path identity before the path may be consumed.
2. `Test-IrS1GuardedBoundaryFilePresent`,
   `Read-IrS1GuardedBoundaryText`, `Read-IrS1GuardedBoundaryBytes`, the guarded
   length and SHA helpers, and guarded retained-list helpers all route through
   that common check. The byte reader preserves the byte array with unary
   comma return semantics.
3. Top-level candidate-state and nonpreserved evidence selection is derived
   exclusively from the retained inventory. Preserved topology discoveries
   are bound to that inventory before use.
4. `Assert-IrS1GuardedBoundaryTreeSnapshot` recursively enumerates the whole
   boundary. It checks retained dictionary membership before querying type or
   attributes and before descent, rejects duplicate discoveries, and requires
   exact ordinal-ignore-case equality of the complete sorted kind-plus-full-
   path set to the retained snapshot.
5. The complete tree snapshot runs before state discovery and again as the
   final boundary operation in `Test-IrS1CleanState`. Under the documented
   non-concurrent-writer trust model, the final successful snapshot is the
   namespace linearization point for the clean-state result.
6. `Assert-IrS1GuardedBoundaryStateSnapshot` first delegates to complete-tree
   reconciliation and then enforces the stricter direct-files/no-child-
   directories shape required for nonpreserved states.
7. Candidate 53's preserved recursive paths are guarded before descent and
   before any content, hash, or length use.
8. The `phase.current` failure explanation now explicitly names both Candidate
   54's rejection anchor and Candidate 53's execution-outcome anchor.

Exact static regressions bind the guarded helper sources and reject missing
retained membership, read-before-guard ordering, removed Candidate 53 guards,
removed recursive guards, fresh-enumeration substitutions, byte-array
unrolling, inverted presence semantics, case/wildcard/sort/return drift,
file-only traversal, and removal of either state or whole-root exit checks.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,542 | `9F3228A0739E3D77455AE7C29A12E2B337ECD8897E5A7984149D3C9D8C8E1AE9` |
| `tests/test_ir_s1_boundary_adversarial.py` | 217,997 | `F085A1F361BA166996CF19B3744F6687D98C6240FB18C291D34DED2515A52F3B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 275,095 | `93FC8E00D30171BB6C49648A8988D0E413F9E5481C2CCB45E7F9062B05F9EC45` |
| `src/mrie/doctor.py` | 66,910 | `492C007BD037E75F87B2ABB817A05CD76030D434D27D5D4E4B5BE4BE87904E03` |
| `tests/test_cli.py` | 12,896 | `6C6DCA45B5D7985905DAA22677D3FB02ADB871CD39CC59D9B87DB67EA1CC819C` |
| `tests/test_doctor.py` | 55,503 | `E59791D75122662767402FAC25EF9342F2997C0BBE51F5780AB14F5B43BCE52D` |
| `tests/test_ir_s1_synthetic_gate.py` | 404,126 | `E308F391CBF22DC55DCFE8EA1C2424AEA94EAB0508D28B584055EA71AAD8DDBE` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`B9C2821E27B6E313EF3A0AED284968C71D7869AFC8569AFE468F293222EAA359`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 55 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

``**Candidate 55 lifecycle:** `<GOVERNED_CANDIDATE_55_LIFECYCLE_PLACEHOLDER>`.``

It then requires the entire resulting document to be exactly 202,967 bytes at
SHA-256
`A1C525129C9E8CD2B7546012E979B8EADE18B64BB8124EA1874143ECE4E201B6`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 203,013 bytes at
SHA-256
`95005AA20EA3A72FBBE35ACD758B6A6B246687C96DF7953B9EEF73EFC976AC1F`.

All seven substitutions normalize to the same bytes and digest. Each has
exactly five Candidate 55 semantic lines. The helper requires the exact
current-candidate control, active-checkpoint, authorization, and offline-
freeze lines; Candidate 54's fixed rejection; Candidate 53's fixed failed
outcome; Candidate 52's, Candidate 51's, and Candidate 50's fixed rejections;
Candidate 49's and Candidate 48's fixed failed outcomes; Candidates 47, 46,
45, and 44's fixed rejections; Candidate 43's fixed outcome; Candidate 42's
fixed rejection and freeze-preparation date; and Candidate 41's fixed outcome.
It rejects `Latest reviewed candidate`, `Latest static-review outcome`,
`Latest execution outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`21096DD33A532C7EDA2436ED2834EF7A241755AA491126D66A4C78560A1F7A67`.

The compact ordered semantic-contract JSON object has keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_54_rejection_anchor`,
`candidate_53_outcome_anchor`, `candidate_52_rejection_anchor`,
`candidate_51_rejection_anchor`, `candidate_50_rejection_anchor`,
`candidate_49_outcome_anchor`, `candidate_48_outcome_anchor`,
`candidate_47_rejection_anchor`, `candidate_46_rejection_anchor`,
`candidate_45_rejection_anchor`, `candidate_44_rejection_anchor`,
`candidate_43_outcome_anchor`, `candidate_42_rejection_anchor`,
`candidate_42_freeze_date_anchor`, `candidate_41_outcome_anchor`,
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It is 21,970 bytes at SHA-256
`0598EBA3BB907C51B7D6C9B66ECFBD1316342A4DB94BE919EA66853F185DCA10`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,576 UTF-8
bytes at SHA-256
`90D8BCBECE64950FEADE31517C9FCC71930B9B96546F2CDD2E931428EE666B1A`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 27,004 UTF-8
bytes at SHA-256
`F6EA9E525B834724CEFC30EE4857CDC0D2EC5675D588CB2DC7A6E518333CDF2E`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_55_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_55_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_55_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_55_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_55_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_55_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_55_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_55_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

The newline-inclusive PowerShell AST extent for
`Get-IrS1PreservedFailureStates` is 18,916 UTF-8 bytes at SHA-256
`E2064EBD7B55FF1C5CCC09E97B256271B3982144BC7D15F8E24120A7D1902714`.
The exact `_candidate27_security_contract_surface_is_exact()` AST source is
2,548 UTF-8 bytes at SHA-256
`612AB4A587F7BBD4A34AB3E8587C6BF5BC961F44AD4F14561DDC37A67AA7F27D`.
The exact `_broker_exact_property_contract_is_exact()` AST source remains
1,241 UTF-8 bytes at SHA-256
`16C70CDC6D017EAA3C62F3A84934D7329DB78438E5DBADC6727B473EF8CB330F`.
The selected complete security/current-checkpoint regression source is 12,428
UTF-8 bytes at SHA-256
`212F17AEE16A7DFD035DA7DDAA3028D0349934772CD8C6241A76FEBA4C575F76`.

The nine exact guarded-boundary helper fingerprints are:

| Helper ordinal | SHA-256 |
| ---: | --- |
| 1 | `5E21898DDFDA1E407F3A058AFB9B6E398C627947FADA975E5C84EDB0E5758F8D` |
| 2 | `16626374A1E90FADBD6C6B6F5DCA063AA1237AC11259C919D707F9E673A0EEC8` |
| 3 | `FCB8A699967D57F5325AD02FB0335037A2C5A7C713683F5E20B17562CD075608` |
| 4 | `C94F40AE0F1E325647FD5097E47457FD59ADE23D04C0CAA0AC7044090E31FB56` |
| 5 | `0415B20B5546F98E4459C248435480D4E895F6AB6A5363AB626F3C71A7FB8207` |
| 6 | `4EF48E271F117A1804815E86E350764AD46312473A310937B5B6A9C7672D53A4` |
| 7 | `59005A9DE18F7166111F4BF69075702EA22392FE7EDFEE2ACC8310E0E1E1C29E` |
| 8 — complete tree snapshot | `54CDFB03D0B277FBE1EB7700A2D457BDB866B5257080E117FCC790EC34FAF730` |
| 9 — state snapshot | `9EAA867BECB40CFE48776B8954B4B8DE1EC9799E016E1AE3846CF49F1E5851B1` |

## Preserved static fingerprints and failure evidence

The adversarial module AST remains 594,371 bytes at SHA-256
`65C9034C34C74CE58BE6852DDF6656A3073E2D2A3C5D5137103C39538D692166`.
The preserved-evidence fixture literal remains 16,442 UTF-8 bytes at SHA-256
`AA7263D0CD859C549B8F7033B2FC6F783FB4DFF3A6A4E572B0035767F507BB99`.
The remaining-function mirror remains 95,121 UTF-8 bytes at SHA-256
`D08C110CD3DFD8DDBAD09278E9AF27CF76058FE5D5F930D8D07CCB734296011B`.
The newline-inclusive `Test-IrS1EntryContracts` source remains 27,746 UTF-8
bytes at SHA-256
`94185CF650AE5907694D79D70EBBD5CC688CDBA95C49FE24F2A92DC34D430359`.
The two embedded `MrieIrS1RetainedPath` copies remain byte-identical at 14,041
UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 55 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The 197 boundary roots retain five exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |

Candidate 43 topology remains 48 common roots and one stale root. Candidate 53
topology remains 48 flat roots and the one exact parent-death-before-barrier
root containing empty `process-temp` and ordinary
`synthetic-destination/fixture.bin`. The five aggregates contain 1,674 files
and 4,568,812 evidence bytes. None is `PASS_SYNTHETIC` evidence.

## Preserved atomic publication and other invariants

Candidate 46's atomic-publication correction remains exact. Governed create-
once records are written and durably flushed under exclusive same-directory
`.pending` names; writers close before no-replace `MOVEFILE_WRITE_THROUGH`
moves publish final names; only strict final read identities are retained.
`SharedWriterExpected` and all 23 former uses remain absent. The maximum
staged path remains 236 characters under the 240-character ceiling, and final
evidence remains bounded at 228 characters and 65,536 bytes.

The 68-selector 15/53 split, 38/76 PowerShell command inventories, 90% branch
and statement coverage floors, and no-omit policy remain unchanged.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification with zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks for all five Python candidate files;
- exact reconciliation of all seven lifecycle substitutions, five Candidate
  55 semantic lines, and every lifecycle/source fingerprint above;
- exact source and negative-mutation binding of every guarded boundary helper,
  pre-read ordering, retained-inventory selection, recursive membership-before-
  descent, complete set equality, and both entry/exit snapshots;
- recursive reconstruction of Candidate 53's exact aggregate, directory
  topology, failure outcome, and absent terminal state;
- preservation of exclusive staged creation, write/flush/close ordering,
  no-replace write-through move, strict final retention, and complete shared-
  writer removal;
- static preservation of selector and command inventories, coverage floors,
  and no-omit policy;
- reconciliation of all five exact failure aggregates; and
- Git whitespace, append-only timeline, runtime-residue, and checkout-scope
  checks before the final evidence commit.

No embedded C# compiler, pytest test, project script, security or quality gate,
doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 55 runtime result or `PASS_SYNTHETIC` evidence. The pre-existing
ignored `.coverage` and `data/synthetic/.coverage-paired` artifacts remain;
Candidate 55 created no new `.pending`, focused-response, coverage, or
`PASS_SYNTHETIC` residue.

## Why Candidate 54 failed

Candidate 54's retained inventory was not actually enforced before every
later content read. A newly inserted reparse-point evidence name could be read
before recursive topology rejection, creating a project-boundary escape. Its
doctor diagnostic also omitted Candidate 53's mandatory outcome anchor from
the explanation despite correctly enforcing it. Candidate 55 closes both
findings statically; runtime behavior remains unproved.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 55 preserves Candidate 46's same-directory staged atomic-
publication correction and strict final retention.

## Review and remaining work

This exact Candidate 55 freeze is prepared solely as static review evidence.
It is not an approval, acceptance, or execution authorization. The next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the final evidence commit, all nine ordinary Git blobs, compact manifest,
normalized lifecycle template and seven substitutions, source fingerprints,
guarded pre-read ordering, recursive whole-boundary reconciliation and
linearization, all five preserved aggregates, atomic publication, Git
whitespace, append-only history, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. A clean
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` would permit only a later exact
acceptance decision under the controlling governance. It would not itself
authorize a test, gate, doctor, entry path, compiler, coordinator, broker,
rehearsal, network/source access, protected data, `M:`, dependency/environment
change, elevation, real host-security action, later checkpoint, or Tier 1
action.
