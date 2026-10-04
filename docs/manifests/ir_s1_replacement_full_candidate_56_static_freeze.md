# IR-S1 Replacement Full Candidate 56 — Unexecuted Static Freeze

**Freeze date:** `2026-10-03`
**Preparation timestamp:** `2026-10-03T22:39:50-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `f805e2c1055840ed4c031b4d1c607e725f91e164`
**Preparation-parent tree:** `8eef970638587b229fe674df680237f3ada8828c`
**User authorization:** continue project-local offline work until Phase 3 is complete, while retaining every exact per-action boundary imposed by the governing documents
**Context-bound scope:** record Candidate 55's exact failed execution; correct its three reconciled P1 defect classes; admit its exact failed-attempt aggregate; preserve the five prior aggregates and every previously reviewed invariant; rotate and repin the governed lifecycle and every affected exact identity; and freeze Candidate 56 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 55 execution outcome

Candidate 55's one exact command ran once from clean authorization commit
`9970cc7a0039a7712f9e1562269f1bf2c0890fde` and exited 1 after 607.8
seconds. Initial security and `pip check` passed. The exact 68-selector focused
gate returned 21 passed and 47 failed in 494.35 seconds, and the mandatory
gate stopped at `scripts/check.ps1:161`. No later gate stage ran.

The attempt created a distinct 49-root / 727-file / 2,686,709-byte aggregate.
Its exact 159,457-byte recursive compact manifest has SHA-256
`63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736`.
Forty-seven roots contain `FAIL_SYNTHETIC`. Exactly two narrowly contained
scenarios reached valid `PASS_SYNTHETIC` terminals but then failed their
test-side noncanonical digest assertion:

- `ir-s1-test-parent-death-before-barrier-5bafaa44212dd5b3cc6a3258b3fbfb0008cb48ec66d4a2bb5c7c048035ae8dc2` — `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED`;
- `ir-s1-test-stale-state-1cb7d9599b5681d7613fa20f49d9ceef4ad47a24ecb62a711e53998dc785c399` — `STALE_STATE_REJECTED`.

No ordinary success scenario reached terminal proof. Candidate 55 is
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`; its one-attempt authority is exercised and closed. Exact
evidence is in
[`ir_s1_replacement_full_candidate_55_execution_outcome.md`](ir_s1_replacement_full_candidate_55_execution_outcome.md).

## Bounded Candidate 56 correction

Candidate 56 corrects the three reconciled Candidate 55 P1 defect classes:

1. Each of the three logical canonical-serializer copies now uses explicit
   branch-local assignment when capturing a nested dictionary or object value.
   This prevents Windows PowerShell's output pipeline from enumerating an empty
   array into no output and converting the nested value to null. Both `$Value`
   entry surfaces in each copy also carry `[AllowEmptyCollection()]`, for six
   exact parameter sites total. Strict BFE validation still rejects null
   dependencies. Direct `[]` and nested `{"empty":[]}` known-answer vectors
   bind exact bytes, hex, and SHA-256:
   `5B5D` / `4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945`
   and `7B22656D707479223A5B5D7D` /
   `EDA9ECA4C570ABFBEF83A18BF980B82A2FC695C64FF34854FC129E7B06F128C0`.
2. Both Python schema-inventory assertions now hash the governed canonical
   bytes rather than insertion-order JSON.
3. The ambiguous static `_replace_once` mutations are replaced with unique,
   helper-specific blocks, so every negative mutation changes exactly the
   intended source surface.

Candidate 56 also admits Candidate 55's exact aggregate and disposition while
preserving every older aggregate independently. It does not promote either
narrow Candidate 55 terminal into complete runtime proof.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,345 | `02916016E2F3443EE2915EEE174BC7C055820A51B3D8146DB8B4B4141193E302` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,667 | `A59BEA06FA4E1DC9043B96EEFF7C87BF6B2AD7836E73A242C1017926589619C3` |
| `tests/test_ir_s1_boundary_adversarial.py` | 221,710 | `71C4775C3B5636FE04DAAE3D544C10ED55C543CE813855B901DCACF47FD94434` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 281,226 | `E5ED88355CE12040F7927B48307388CCA9737A0EECB9070F0C5D4B2B6235B8F4` |
| `src/mrie/doctor.py` | 69,337 | `61094C5BC3A214C245BC87E483B390515A01358B7E9382551ACDD0802B7D0E9C` |
| `tests/test_cli.py` | 12,896 | `5DF181DA68AC23DB2E12BB2265CE09176842590F09B68ECA59713E098C0F0648` |
| `tests/test_doctor.py` | 55,895 | `BA01D62C7FF1415877295018838E116233ACF38F27EBF2BCD3E432FF09DFC020` |
| `tests/test_ir_s1_synthetic_gate.py` | 411,470 | `6D167E96B1DB398DCB8E6A250C5D6EC570A135DD3EC0353EDC1BE7006BB9D275` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`5D251FBBF0703BADD484B685D0808E305BB0560ED0E845DA6E5B3ACACE781467`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 56 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

``**Candidate 56 lifecycle:** `<GOVERNED_CANDIDATE_56_LIFECYCLE_PLACEHOLDER>`.``

It then requires the entire resulting document to be exactly 206,457 bytes at
SHA-256
`7987679335621B3BE6CDC5DB382DB7F4E576DA001B1B86FD356D08AFF691C818`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 206,503 bytes at
SHA-256
`2D2F08B4AF352977DB4468EE876B0C04446B7E8649C221BD0A66919F7785A45B`.

All seven substitutions normalize byte-identically and each has exactly five
Candidate 56 semantic lines. The helper requires the exact current-candidate
control, active-checkpoint, authorization, and offline-freeze lines; Candidate
55's fixed failed outcome; Candidate 54's fixed rejection; Candidate 53's
fixed failed outcome; Candidate 52's, Candidate 51's, and Candidate 50's fixed
rejections; Candidate 49's and Candidate 48's fixed failed outcomes;
Candidates 47, 46, 45, and 44's fixed rejections; Candidate 43's fixed
outcome; Candidate 42's fixed rejection and freeze-preparation date; and
Candidate 41's fixed outcome. It rejects `Latest reviewed candidate`, `Latest
static-review outcome`, `Latest execution outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`EE1D24636E81982A9CC13070DC0D744BE50AF8BE2C7D4D72672F2B5E43F2D2C5`.

The compact ordered semantic-contract JSON object has keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_55_outcome_anchor`,
`candidate_54_rejection_anchor`, `candidate_53_outcome_anchor`,
`candidate_52_rejection_anchor`, `candidate_51_rejection_anchor`,
`candidate_50_rejection_anchor`, `candidate_49_outcome_anchor`,
`candidate_48_outcome_anchor`, `candidate_47_rejection_anchor`,
`candidate_46_rejection_anchor`, `candidate_45_rejection_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 24,104
bytes at SHA-256
`EE0FF45611028C2C339CEC932BD73A44028FC0D5F7ED3530B80C2038E59E057D`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,669 UTF-8
bytes at SHA-256
`CDC267596AB20F24DD2293A7ADE51682A27D6D82A6835F65BE42D561C4F5B846`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 28,991 UTF-8
bytes at SHA-256
`4EC209C011375B036B7E63D77D33E99D18D523ADDACB331A3C99007EC25CEB4D`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_56_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_56_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_56_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_56_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_56_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_56_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_56_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_56_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

Additional exact source fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| PowerShell `Get-IrS1PreservedFailureStates` function extent | 24,449 | `C6C188D81B6979BB86AACF253EEDB19FC6F94D5FC5565075DAD45A40953B1B20` |
| PowerShell `Test-IrS1EntryContracts` function extent | 27,746 | `9E93C95BBA3F437CF02C26D9D2BA3789148F050586214E4D186DB7C88E72B7C8` |
| `_candidate27_security_contract_surface_is_exact()` AST source | 2,676 | `A6F9AF3B5A781977C8729444FA23464B550B7BD08466C8FA5FE580CE9853C5BE` |
| `_broker_exact_property_contract_is_exact()` AST source | 1,241 | `16C70CDC6D017EAA3C62F3A84934D7329DB78438E5DBADC6727B473EF8CB330F` |
| complete security/current-checkpoint regression AST source | 14,155 | `72D9A92B04868166E2B062A34624034D1495DE56658CB1447232C5681EA22AE9` |
| three-copy serializer parity regression AST source | 2,306 | `0741A4D74359155B956A2442F8F0D64AC0920B726111ADA6E21BE9A1F2E0CCED` |

The nine exact guarded-boundary helper fingerprints remain:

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

The adversarial module AST is 603,449 bytes at SHA-256
`D011D679D4E772F1949C42605C8BD0D6F6AB2B3EA8BF34D2EC978BC83483D3C9`.
The embedded governed source is 58,273 UTF-8 bytes at SHA-256
`13053201F3B7E272DFFA5F0296A2599B0815A62A009186F2F62B3A226A818D28`.
The embedded remaining source is 95,316 UTF-8 bytes at SHA-256
`F16EFC9A70C31847276ADF119A09B25154228D3695CBDB4CAF42C5E160EB9D7E`.
The embedded preserved-evidence fixture is 19,934 UTF-8 bytes at SHA-256
`70052BD2243595CEFA84DBF0A249DD9B679A529A837D8436EA077D8ED9EEDD33`.
The two embedded `MrieIrS1RetainedPath` copies remain byte-identical at 14,041
UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 56 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The 246 boundary roots retain six exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 / focused-gate failure | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| **Total** | **246** | **2,401** | **7,255,521** | — | — |

Candidate 43 topology remains 48 common roots and one stale root. Candidate 53
topology remains 48 flat roots and the exact parent-death-before-barrier root
with empty `process-temp` and ordinary `synthetic-destination/fixture.bin`.
Candidate 55 remains 47 failures plus the two narrow terminals named above.
None of the six aggregates is complete `PASS_SYNTHETIC` evidence.

## Preserved atomic publication and other invariants

Candidate 46's atomic-publication correction remains exact. Governed
create-once records are written and durably flushed under exclusive
same-directory `.pending` names; writers validate and close the staging handle
before no-replace `MOVEFILE_WRITE_THROUGH` moves publish final names; only
strict final read identities are retained. `SharedWriterExpected` and all 23
former uses remain absent. `MOVEFILE_REPLACE_EXISTING` remains absent. The
maximum final evidence path remains 228 characters, the maximum staged path
remains 236 characters, and both remain under the 240-character hard ceiling.
The 65,536-byte record bound remains unchanged.

The focused selector inventory remains exactly 68 unique selectors split 15
synthetic and 53 adversarial. The PowerShell command inventories remain 38
for the coordinator and 76 for the broker. Statement and branch coverage
floors remain 90%, and the coverage configuration has no `omit` entry.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification with zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks for all five Python candidate files;
- exact reconciliation of all seven lifecycle substitutions, five Candidate
  56 semantic lines, and every lifecycle/source fingerprint above;
- static reconciliation of the six required `$Value` annotations, three
  explicit nested-value branch assignments, two known-answer vectors, two
  canonical Python digest sites, and unique mutation targets;
- preservation of exclusive staged creation, write/flush/validate/close
  ordering, no-replace write-through move, strict final retention, and
  complete shared-writer removal;
- static reconciliation of selector and command inventories, coverage floors,
  and no-omit policy;
- recursive project-local reconciliation of 246 synthetic boundary roots,
  2,401 files, 7,255,521 bytes, no `.pending` entry, no reparse point, and no
  loose top-level boundary file; the sole non-JSON file remains Candidate 53's
  governed four-byte `synthetic-destination/fixture.bin`;
- preservation of all six exact failed-attempt aggregates; and
- Git whitespace and append-only timeline checks before the final evidence
  commit.

No embedded C# compiler, pytest test, project script, security or quality
gate, doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 56 runtime result or `PASS_SYNTHETIC` evidence. The pre-existing
ignored `.coverage` and `data/synthetic/.coverage-paired` artifacts remain;
Candidate 56 created no runtime residue.

## Why Candidate 55 failed

Candidate 55 reached the focused gate but had three P1 defect classes. One
negative regression used a two-occurrence mutation target. Its canonical
serializer lost the required empty BFE dependency array through two related
PowerShell mechanisms: nested dictionary capture used an output-producing
conditional assignment that enumerated the empty array into no output, and
both serializer entry surfaces omitted `AllowEmptyCollection`. Finally, two
Python schema-inventory assertions bypassed the canonical serializer. Those
defects explain all 47 failures and the assertion failures after the two
narrow valid terminals. Candidate 56 closes them statically; runtime behavior
remains unproved.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 56 preserves Candidate 46's same-directory staged atomic-publication
correction and strict final retention.

## Review and remaining work

This exact Candidate 56 freeze is prepared solely as static review evidence.
It is not an approval, acceptance, or execution authorization. The next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the final evidence commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, ordered compact manifest, normalized lifecycle template and
all seven substitutions, semantic and source fingerprints, serializer and
atomic-publication ordering, strict final retention, shared-writer removal,
all six preserved aggregates and Candidate 55's exact disposition, selector
and command inventories, coverage/no-omit policy, Git whitespace, append-only
history, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. A clean `APPROVE /
ZERO_P1 / ZERO_P2 / ZERO_P3` would permit only a later exact acceptance
decision under the controlling governance. It would not itself authorize a
test, gate, doctor, entry path, compiler, coordinator, broker, rehearsal,
network/source access, protected data, `M:`, dependency/environment change,
elevation, real host-security action, later checkpoint, or Tier 1 action.
