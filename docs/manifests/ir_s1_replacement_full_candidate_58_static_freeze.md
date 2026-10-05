# IR-S1 Replacement Full Candidate 58 — Unexecuted Static Freeze

**Freeze date:** `2026-10-04`
**Preparation timestamp:** `2026-10-04T19:55:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `0d53f685689b3157f0518f521e9f4d4f238ba821`
**Preparation-parent tree:** `d40812c1542256879286ff5298034509e7a9858d`
**User authorization:** continue reversible project-local Phase 3 work while retaining every exact per-action boundary imposed by the governing documents
**Context-bound scope:** preserve Candidate 57's exact failed execution and aggregate; correct its two reconciled P1 classes; preserve all earlier aggregates and reviewed invariants; rotate and repin the governed lifecycle and every affected exact identity; and freeze Candidate 58 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 57 execution outcome

Candidate 57's one exact command ran once from authorization commit
`b7b651ea2004ae6388e3f56f92e87a974cefe73c` and exited 1 after 816.6
seconds. Initial security and the dependency check passed. The exact
68-selector focused gate returned 27 passed and 41 failed in 686.80 seconds,
and the mandatory gate stopped at `scripts/check.ps1:161`. No later gate stage
ran.

The attempt created a distinct 49-root / 1,165-file / 4,200,161-byte
aggregate. Its exact 257,582-byte recursive compact manifest has SHA-256
`D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312`.
Forty-five roots contain failure records. Exactly four narrowly contained
scenarios reached valid `PASS_SYNTHETIC` terminals:

- `mutate_then_throw` — `MUTATE_THEN_THROW_CONTAINED`;
- `parent_death_before_barrier` — `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED`;
- `parent_death_after_barrier` — `COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED`;
- `stale_state` — `STALE_STATE_REJECTED`.

No ordinary success scenario completed a rehearsal-output manifest. Candidate
57 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`; its one-attempt authority is exercised and closed. Exact
evidence is in
[`ir_s1_replacement_full_candidate_57_execution_outcome.md`](ir_s1_replacement_full_candidate_57_execution_outcome.md).

## Bounded Candidate 58 correction

Candidate 58 corrects the two reconciled Candidate 57 P1 classes and the
static mirror defect found during pre-freeze audit:

1. The coordinator reads the bounded child's exit code and captured stdout
   and stderr exactly once after wait, derives bounded byte counts and hashes,
   and publishes `command-output-{ordinal4}.json` under schema
   `mrie.ir_s1_bounded_command_output.v3` before rejecting a nonzero ordinary
   exit or unexpected output. Those failures do not publish
   `command-complete-{ordinal4}.json`.
2. After disposing the child and reconciling the Job Object to zero, the
   coordinator samples a fresh decision-admission tick. It immediately exits
   the command loop on prior or current deadline expiry. A second fresh tick
   gates command-complete publication and also exits immediately on expiry,
   so no next ordinal is admitted from an expired predecessor.
3. Every bounded broker failure record now uses outer schema
   `mrie.ir_s1_boundary_tool_failure.v2` and carries one nested
   `mrie.ir_s1_broker_failure_diagnostic.v2`. The diagnostic binds the
   original exception type, HResult, full normalized-message SHA-256,
   scalar-repair flag, bounded redacted prefix, truncation flag, and one of
   eight finite failure stages before cleanup can replace the cause.
4. The two early authorization/identity failures and the generic broker catch
   are the only three `failure.json` writers. All three publish the same
   canonical bounded diagnostic to stderr before controlled exit when the
   pre-seal contract permits it. The generic catch captures the original
   exception and stage before terminate-first containment, and post-seal or
   inventory-seal failure cannot leak a new stderr record.
5. Security and both Python mirrors bind the complete diagnostic, ordering,
   writer inventory, stage set, scalar repair, replay-cause message, output
   preservation, deadline breaks, and negative mutations. The formerly
   duplicated mutation target is now a unique complete block.
6. The final pre-freeze audit found that `_entry_allowlist()` still assumed
   `Path` was immediately followed by `Parameters`. It now binds the exact
   intervening `ExpectedCommandCount` per path: 38 for the coordinator and 79
   for the broker. Static reconstruction admits both exact inventories and
   rejects count mutation.
7. Candidate 57's exact aggregate and failed disposition are admitted while
   all seven older aggregates remain independently preserved. None of the
   four narrow Candidate 57 terminals is promoted into complete runtime proof.

The compact 41-record contract remains exactly 5,076 bytes at SHA-256
`F0C43196C0564A5D439588492D19BA77AEEC90A92449A6536AAD158571365E6F`.
The expanded record-contract manifest remains exactly 10,848 bytes at
SHA-256
`7304DF532B9346375706AD2EA6737FAF367FF5C350DFCAFA87887DE67B42ABDC`.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,866 | `E8BD9A74A166A507B51D490B5749AF6DAA0FF2E06F306BFC12649B540011A0C1` |
| `scripts/ir_r1_no_egress_broker.ps1` | 372,476 | `5B966056E9002A4B0DF2620326A49BA9FE4240F63A3073654FB7C5F745421718` |
| `tests/test_ir_s1_boundary_adversarial.py` | 269,749 | `BB06289E6B655B2F1118DE23C2D465EDAEDDFFB383336376D72BD2F76E00E593` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 334,673 | `EB49FE72B77FD6BDA98A6F100285B1D98D7EE9B7D206F79FFF58C3CE61C15B61` |
| `src/mrie/doctor.py` | 73,089 | `CE5BE45F74E2FF9F8FE302B9C94D6DF045E4582EE4CF9AA980E3DEB4F14932AF` |
| `tests/test_cli.py` | 12,896 | `EDEB48D8A5DDF85E1208546055C68528E2EA39A50FFA83E1522FF478B8B69BFA` |
| `tests/test_doctor.py` | 56,651 | `AEB3DB37CD3D28EEC056E992F9A392B00FE8905394626883F3A69CCD71965813` |
| `tests/test_ir_s1_synthetic_gate.py` | 468,555 | `959C4DED1CFB7CBB9AB5FAC593D3C6D80B9C1E7712B34A5C2674BF2CF172FD90` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`59CA1A6A6291FDD41D3CB535FD38DDD75BE8C5E2684CAF37099DBB5BADE65AA8`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 58 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```
**Candidate 58 lifecycle:** `<GOVERNED_CANDIDATE_58_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire resulting document to be exactly 213,073 bytes at
SHA-256
`2EE537E332A7739B34990802B91641750ECAD6955BE38661B653B5245422C3A8`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 213,119 bytes at
SHA-256
`B3B0C67B0914CBF1611D6B75DCDFF19C5A610E5DF4F926BF764E0C298980D51F`.

All seven substitutions normalize byte-identically and each has exactly five
Candidate 58 semantic lines. The helper requires the exact current-candidate
control, active-checkpoint, authorization, and offline-freeze lines; Candidate
57's, Candidate 56's, and Candidate 55's fixed failed outcomes; Candidate
54's fixed rejection; Candidate 53's fixed failed outcome; Candidate 52's,
Candidate 51's, and Candidate 50's fixed rejections; Candidate 49's and
Candidate 48's fixed failed outcomes; Candidates 47, 46, 45, and 44's fixed
rejections; Candidate 43's fixed outcome; Candidate 42's fixed rejection and
freeze-preparation date; and Candidate 41's fixed outcome. It rejects `Latest
reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`D6FDD79BBD8BD958D45D1F8CAB541D3F9194719F980746EB806DC501A254751D`.

The compact ordered semantic-contract JSON object has keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_57_outcome_anchor`,
`candidate_56_outcome_anchor`, `candidate_55_outcome_anchor`,
`candidate_54_rejection_anchor`, `candidate_53_outcome_anchor`,
`candidate_52_rejection_anchor`, `candidate_51_rejection_anchor`,
`candidate_50_rejection_anchor`, `candidate_49_outcome_anchor`,
`candidate_48_outcome_anchor`, `candidate_47_rejection_anchor`,
`candidate_46_rejection_anchor`, `candidate_45_rejection_anchor`,
`candidate_44_rejection_anchor`, `candidate_43_outcome_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 27,373
bytes at SHA-256
`B999DE7FCB679550BD1080C8CAD985EA7CC242713E9749BC764B5511248B0AE8`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 18,838 UTF-8
bytes at SHA-256
`39EB5771967AEA0CAF65740F3AD99470C61A0C97D7303B4847FF9E6FC18172BB`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 33,646 UTF-8
bytes at SHA-256
`D4815D034588DBF240FFB53AD08103E4EA2AFC2F3D5845AF621D99BE64656048`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_58_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_58_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_58_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_58_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_58_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_58_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_58_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_58_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

Additional exact source fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| PowerShell `Get-IrS1PreservedFailureStates` source plus its following LF | 38,194 | `484F2F3115072380E97B194F3950897B1057B9B214CA688702416FD04C149CE5` |
| PowerShell `Test-IrS1EntryContracts` source plus its following LF | 60,437 | `9D994189A3ACFAFCA985FC4C84415F6244703162C854C64A4DD520E675960530` |
| `_entry_allowlist()` AST source | 846 | `BC673EDFAD9D449B8A5C4AFA7F188B6173F4C0EE6B5FE1C51C2B89D8E36019D5` |
| command-inventory regression AST source | 19,408 | `6D4F6D51414E20B17D0A8C8520FCFB827928EAE71CDAD5165F5634F2B6B6E3FA` |
| `_candidate27_security_contract_surface_is_exact()` AST source | 2,804 | `8D28E851B80C9DFC81DEEA4B2610E96920CF638F32CAECEA2DD64C568335A6F3` |
| `_broker_exact_property_contract_is_exact()` AST source | 1,241 | `16C70CDC6D017EAA3C62F3A84934D7329DB78438E5DBADC6727B473EF8CB330F` |
| complete security/current-checkpoint regression AST source | 18,308 | `114FED08A04E82DD64B8F47A41EF562313325DEE145CF6CA80C668B19526605D` |
| three-copy serializer parity regression AST source | 2,306 | `0741A4D74359155B956A2442F8F0D64AC0920B726111ADA6E21BE9A1F2E0CCED` |
| exact-contract and Candidate 58 known-answer regression AST source | 28,471 | `4D229DFF6D10518BEA99DDBF44491EC8E029B72064501A73BBE4862A887D968E` |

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

The adversarial module AST is 711,565 bytes at SHA-256
`F5F75C48F2C7AE7E95239C360967F26ED73737B057CC7C7C1B05C6E838835E1E`.
The embedded governed source is 58,219 UTF-8 bytes at SHA-256
`C498CD678A6D6EEFD0A24587E103DE791CE9C6147A886C709FE8DEA8CD499264`.
The embedded remaining source is 133,260 UTF-8 bytes at SHA-256
`A6CF798C735F28570692446C611EA2415815E886F6970867A91A08277E25C428`.
The embedded preserved-evidence fixture is 30,176 UTF-8 bytes at SHA-256
`EE7384B057BAD377DC00805258DEC9CB6EE7B6358BCA54F060AC64810071AD44`.
The two embedded `MrieIrS1RetainedPath` source copies remain byte-identical at
14,041 UTF-8 bytes and SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

Candidate 58 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The 344 boundary roots retain eight exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 / pre-readiness failure | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 / pre-readiness failure | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 / broker-startup failure | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 / focused-gate failure | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| Candidate 56 / focused-gate failure | 49 | 909 | 3,528,563 | 200,080 | `7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F` |
| Candidate 57 / focused-gate failure | 49 | 1,165 | 4,200,161 | 257,582 | `D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312` |
| **Total** | **344** | **4,475** | **14,984,245** | — | — |

Candidate 43 topology remains 48 common roots and one stale root. Candidate 53
topology remains 48 flat roots and the exact parent-death-before-barrier root
with empty `process-temp` and ordinary
`synthetic-destination/fixture.bin`. Candidate 55 remains 47 failures plus two
narrow terminals. Candidates 56 and 57 each remain 45 failures plus four
exact narrow terminals. None of the eight aggregates is complete
`PASS_SYNTHETIC` evidence.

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
synthetic and 53 adversarial. The PowerShell command inventories are exactly
38 for the coordinator and 79 for the broker. Statement and branch coverage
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
  58 semantic lines, and every lifecycle/source fingerprint above;
- exact static reconstruction of both per-path command inventories and
  rejection of count mutation;
- static reconciliation of all three failure writers, nested diagnostic
  fields and stages, canonical stderr, generic-catch cause capture,
  terminate-first ordering, post-seal suppression, bounded output publication,
  fresh deadline samples, immediate deadline breaks, and nonpublication of
  command-complete on rejected child output;
- preservation of exclusive staged creation, write/flush/validate/close
  ordering, no-replace write-through move, strict final retention, and
  complete shared-writer removal;
- static reconciliation of selector and command inventories, coverage floors,
  and no-omit policy;
- recursive project-local rehash of 344 synthetic boundary roots, 4,475
  files, 14,984,245 bytes, no `.pending` entry, no reparse point, and no loose
  top-level boundary file; the sole non-JSON file remains Candidate 53's
  governed four-byte `synthetic-destination/fixture.bin`;
- preservation of all eight exact failed-attempt aggregates; and
- Git whitespace and append-only timeline checks before the final evidence
  commit.

No embedded C# compiler, pytest test, project script, security or quality
gate, doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. Preparation produced no
Candidate 58 runtime result or `PASS_SYNTHETIC` evidence. The pre-existing
ignored `.coverage` and `data/synthetic/.coverage-paired` artifacts remain;
Candidate 58 created no runtime residue.

## Why Candidate 57 failed

Candidate 57 reached the focused gate but failed 41 nodes across two P1
classes. First, an ordinary post-lease runtime/broker failure occurred, but
the coordinator rejected the child before preserving its exit code and
captured streams, while the broker's generic catch replaced the decisive
inner exception with later containment/publication state. The bounded shared
cause was therefore discarded and the remainder was `DATA_INSUFFICIENT`.
Second, one mandatory security regression used a strict mutation target that
appeared twice instead of once. Candidate 58 closes both classes statically;
runtime behavior remains unproved.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer reads explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 58 preserves Candidate 46's same-directory `.pending`
write/flush/close followed by a no-replace `MOVEFILE_WRITE_THROUGH` atomic move
and strict final retention.

## Review and remaining work

This exact Candidate 58 freeze is prepared solely as static review evidence.
It is not an approval, acceptance, or execution authorization. The next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the final evidence commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, ordered compact manifest, normalized lifecycle template and
all seven substitutions, semantic and source fingerprints, bounded diagnostic
and command-output preservation contracts, deadline admission ordering,
atomic-publication ordering, strict final retention, shared-writer removal,
all eight preserved aggregates and Candidate 57's exact disposition, selector
and command inventories, coverage/no-omit policy, Git whitespace, append-only
history, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. A clean `APPROVE /
ZERO_P1 / ZERO_P2 / ZERO_P3` would permit only a later exact acceptance
decision under the controlling governance. It would not itself authorize a
test, gate, doctor, entry path, compiler, coordinator, broker, rehearsal,
network/source access, protected data, `M:`, dependency/environment change,
elevation, real host-security action, later checkpoint, or Tier 1 action.
