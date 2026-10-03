# IR-S1 Replacement Full Candidate 54 — Unexecuted Static Freeze

**Freeze date:** `2026-10-03`
**Preparation timestamp:** `2026-10-03T17:48:21-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `a42aa5ee4188ee2f124592bc5dabbd6a5f898636`
**Preparation-parent tree:** `9ec4128d65997fddb40f2b759fc424602aa440e8`
**User authorization:** continue project-local offline Tier 2/3 work until Phase 3 is complete, while retaining exact per-action boundaries for execution, external, and Tier 1 actions
**Context-bound scope:** record Candidate 53's failed one-attempt outcome; correct the shared exact-field validator for dictionary-backed values; add exact fail-closed static regressions; admit Candidate 53's immutable 49-root failure aggregate without changing the four prior aggregates; rotate and repin the governed lifecycle and every affected exact identity; and freeze Candidate 54 without executing it
**Scope:** bounded Tier 3 static correction and evidence admission only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 53 execution outcome

Candidate 53's sole exact bounded offline command ran once from authorization
commit `c27a9671aa84167c13a567a78821f3c4ee32ce5d` and exited 1 after
525.7 seconds. Initial security and the dependency check passed. The exact
68-selector focused gate then returned 22 passed and 46 failed in 405.37
seconds, and the mandatory gate stopped at `scripts/check.ps1` line 161.
Later security, full pytest/coverage, doctor, and entry stages did not run.

The attempt produced a distinct 49-root / 585-file / 1,675,458-byte failure
aggregate. Its recursively ordered 127,850-byte compact manifest has SHA-256
`66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB`.
All 47 roots that reached the broker contain `broker-started.json`; none
contains mutation intent, readiness, or terminal publication. The one exact
attempt is exercised and closed. Candidate 53 is
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`.

Exact outcome evidence is in
[`ir_s1_replacement_full_candidate_53_execution_outcome.md`](ir_s1_replacement_full_candidate_53_execution_outcome.md).

## Bounded Candidate 54 correction

Candidate 53 exposed one common deterministic startup P1. The broker's
`Assert-ExactProperties` helper read `PSObject.Properties.Name` for every
value. That is correct for JSON-derived `PSCustomObject` records but returns
adapted CLR properties rather than governed keys for in-memory
`OrderedDictionary` values. The first valid fake backend was therefore
rejected immediately after `broker-started.json`, before mutation intent or
readiness. Nested fake rules and the other dictionary-backed policy objects
used the same helper and would have faced the same defect.

Candidate 54 changes only the central discriminator and its static bindings:

1. `System.Collections.IDictionary` values now expose their sorted stringified
   `.Keys` to the exact-set comparison.
2. Non-dictionary JSON objects retain the existing sorted
   `PSObject.Properties.Name` path.
3. The null guard, expected-name sort, `Compare-Object`, and rejection of
   missing or extra fields remain unchanged.
4. A complete exact-source helper binds both value paths and the strict
   comparison. Counterfactual regressions reject the former one-line
   projection, `.Values` in place of `.Keys`, and removal of the JSON-object
   fallback.

The analogous coordinator helper remains unchanged because its current call
sites receive JSON-derived objects. Deeper broker behavior remains
`DATA_INSUFFICIENT`: Candidate 53 failed before those paths were exercised.

## Candidate 53 failure-evidence admission

The new aggregate is selected by the exact frozen `CURRENT_PHASE` governing
identity recorded inside each `candidate-identities.json`: 197,522 bytes at
SHA-256
`1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C`.
Selection does not trust the candidate-identity manifest digest because the
mandatory identity-manifest-mismatch selector intentionally records an
all-zero digest in its candidate-identities evidence.

Every selected root must have `mrie.ir_s1_boundary_tool_failure.v1` /
`FAIL_SYNTHETIC` failure evidence and no terminal record. Recursive traversal
rejects reparse points before descent, sorts state names and root-relative
paths ordinally, and normalizes manifest separators to `/`. Only exact root
`ir-s1-test-parent-death-before-barrier-021dac176ddf11c511b95cd884142d3feedf956d6c2dc5831be432f1edfc3487`
may contain directories: empty `process-temp` and `synthetic-destination`
containing ordinary `fixture.bin`. All other Candidate 53 roots must contain
no directories. The adversarial session fixture applies the same identity,
outcome, recursive ordinary-file, reparse, topology, and aggregate checks
before any disposable-root deletion.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,542 | `9F3228A0739E3D77455AE7C29A12E2B337ECD8897E5A7984149D3C9D8C8E1AE9` |
| `tests/test_ir_s1_boundary_adversarial.py` | 217,997 | `F085A1F361BA166996CF19B3744F6687D98C6240FB18C291D34DED2515A52F3B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 255,104 | `653BFFEC9FD98A4DFA6A6168FADD4728105CB64DC2BA070774F735F6E0463792` |
| `src/mrie/doctor.py` | 64,742 | `64FE2DD2DAC524EF22F153F537C28384449D6A1446B51C708937533F25A4DF7D` |
| `tests/test_cli.py` | 12,896 | `DEE5C9BF9A457C4B2E328ED5B8D663A681EAAAB8086112836B4F701A77A81AC3` |
| `tests/test_doctor.py` | 54,302 | `1F116F0006D529F6944789A25EF22107644B2ACE7D9A6BAAB6FBB3CEA4E00836` |
| `tests/test_ir_s1_synthetic_gate.py` | 377,727 | `30B99264402519C1A2D2248E0ADE3CC6DD86390A167F8ADB60E382D22F38E7A5` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`A8CB0EE2393426D01D037CC76DCC422CD10EFCDD56946A80A1439B7BBFE654B1`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 54 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

``**Candidate 54 lifecycle:** `<GOVERNED_CANDIDATE_54_LIFECYCLE_PLACEHOLDER>`.``

It then requires the entire resulting document to be exactly 199,919 bytes at
SHA-256
`4A5A674824AB401DC912B2839A18BF027F922C5B2C246B29F9869B1C5CE15979`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 199,965 bytes at
SHA-256
`7CA2FDC0AA321E8CF4D59142CB4993138E88CD6CDCA343FE10A570D6A2671254`.

All seven substitutions normalize to the same bytes and digest. Each has
exactly five Candidate 54 semantic lines. The helper requires the exact
current-candidate control, active-checkpoint, authorization, and offline-
freeze lines; Candidate 53's fixed failed outcome; Candidate 52's, Candidate
51's, and Candidate 50's fixed rejections; Candidate 49's and Candidate 48's
fixed failed outcomes; Candidates 47, 46, 45, and 44's fixed rejections;
Candidate 43's fixed outcome; Candidate 42's fixed rejection and
freeze-preparation date; and Candidate 41's fixed outcome. It rejects
`Latest reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`8A2FE374D3518F48874DD4FA2890AE2CBD9343B63C1C6C4563B7437FF474B1F0`.

The compact ordered semantic-contract JSON object has keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_53_outcome_anchor`,
`candidate_52_rejection_anchor`, `candidate_51_rejection_anchor`,
`candidate_50_rejection_anchor`, `candidate_49_outcome_anchor`,
`candidate_48_outcome_anchor`, `candidate_47_rejection_anchor`,
`candidate_46_rejection_anchor`, `candidate_45_rejection_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 20,105
bytes at SHA-256
`C4F8ACE683922BA9B0228FB6F430C3464776075CEB99137F4F1CD56A69AB0FE1`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,456 UTF-8
bytes at SHA-256
`A979D58D24539BC77C03093727C73C09C05549CDD05A610247541374C16C8C43`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 26,188 UTF-8
bytes at SHA-256
`B5495BDBA592BCA484FB4E6EAF0D1C7487A17961C13E1A090168D28A95E3D267`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_54_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_54_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_54_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_54_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_54_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_54_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_54_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_54_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

The newline-inclusive PowerShell AST extent for
`Get-IrS1PreservedFailureStates` is 17,299 UTF-8 bytes at SHA-256
`C310E517582692923AB5E11BA9184664E03D97C8E9D47D47594CE06C900338F4`.
The exact `_candidate27_security_contract_surface_is_exact()` AST source is
2,387 UTF-8 bytes at SHA-256
`279F391B0C20A20D07CCDBF7804AEEF2EB75106234464D10EF73B7E19BA8A669`.
The exact `_broker_exact_property_contract_is_exact()` AST source is 1,241
UTF-8 bytes at SHA-256
`16C70CDC6D017EAA3C62F3A84934D7329DB78438E5DBADC6727B473EF8CB330F`.
The selected complete security/current-checkpoint regression source is 11,951
UTF-8 bytes at SHA-256
`7272BFBF54C8677D0AD164C4EEE139EA39AD1F7EE343122C91B9FCD05CDCBBC0`.

## Preserved static fingerprints and failure evidence

The adversarial module AST is 594,371 bytes at SHA-256
`65C9034C34C74CE58BE6852DDF6656A3073E2D2A3C5D5137103C39538D692166`.
The preserved-evidence fixture literal is 16,442 UTF-8 bytes at SHA-256
`AA7263D0CD859C549B8F7033B2FC6F783FB4DFF3A6A4E572B0035767F507BB99`.
The remaining-function mirror remains 95,121 UTF-8 bytes at SHA-256
`D08C110CD3DFD8DDBAD09278E9AF27CF76058FE5D5F930D8D07CCB734296011B`.
The newline-inclusive `Test-IrS1EntryContracts` source remains 27,746 UTF-8
bytes at SHA-256
`94185CF650AE5907694D79D70EBBD5CC688CDBA95C49FE24F2A92DC34D430359`.
The two embedded `MrieIrS1RetainedPath` copies remain byte-identical at 14,041
UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 54 does not delete, rewrite, move, merge, or reinterpret any prior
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
root described above. The five aggregates contain 1,674 files and 4,568,812
evidence bytes. None is `PASS_SYNTHETIC` evidence.

## Preserved atomic publication and other invariants

Candidate 46's atomic-publication correction remains exact. Governed
create-once records are written and durably flushed under exclusive
same-directory `.pending` names; writers close before no-replace
`MOVEFILE_WRITE_THROUGH` moves publish final names; only strict final read
identities are retained. `SharedWriterExpected` and all 23 former uses remain
absent. The maximum staged path remains 236 characters under the 240-character
ceiling, and final evidence remains bounded at 228 characters and 65,536
bytes.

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
  54 semantic lines, and every lifecycle/source fingerprint above;
- static binding of both exact-field value paths, dictionary `.Keys`, the
  JSON-object fallback, expected-name sorting, and missing/extra rejection;
- recursive reconstruction of Candidate 53's exact aggregate, directory
  topology, failure outcome, and absent terminal state;
- preservation of exclusive staged creation, write/flush/close ordering,
  no-replace write-through move, strict final retention, and complete
  shared-writer removal;
- static preservation of the selector and command inventories, coverage
  floors, and no-omit policy;
- reconciliation of all five exact failure aggregates; and
- Git whitespace, append-only timeline, runtime-residue, and checkout-scope
  checks before the final evidence commit.

No embedded C# compiler, pytest test, project script, security or quality
gate, doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 54 runtime result or `PASS_SYNTHETIC` evidence. The pre-existing
ignored `.coverage` and `data/synthetic/.coverage-paired` artifacts remain;
Candidate 54 created no new `.pending`, focused-response, coverage, or
`PASS_SYNTHETIC` residue.

## Why Candidate 53 failed

Candidate 53 reached broker startup in 47 roots but rejected the first valid
fake backend because its shared exact-field helper treated an ordered
dictionary as an object's CLR metadata surface rather than a governed key
map. The failure occurred before mutation intent or readiness, masking every
deeper broker scenario. Candidate 54 fixes that common startup blocker but
does not claim the unexercised paths are correct.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 54 preserves Candidate 46's same-directory staged atomic-publication
correction and strict final retention.

## Review and remaining work

This exact Candidate 54 freeze is prepared solely as static review evidence.
It is not an approval, acceptance, or execution authorization. The next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the final evidence commit, all nine ordinary Git blobs, compact manifest,
normalized lifecycle template and seven substitutions, source fingerprints,
dictionary-key correction, five preserved aggregates, atomic publication,
Git whitespace, append-only history, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. A clean
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` would permit only a later explicit
user acceptance decision. It would not authorize a test, gate, doctor, entry
path, compiler, coordinator, broker, rehearsal, network/source access,
protected data, `M:`, dependency/environment change, elevation, real
host-security action, later checkpoint, or Tier 1 action.
