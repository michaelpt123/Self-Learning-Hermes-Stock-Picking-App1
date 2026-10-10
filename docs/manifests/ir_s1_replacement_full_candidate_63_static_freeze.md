# IR-S1 Replacement Full Candidate 63 — Unexecuted Static Freeze

**Freeze date:** `2026-10-09`
**Preparation timestamp:** `2026-10-09T23:33:20-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `f5ecf2b236bdb40d23cc18b6ca584ad15cb2c9d9`
**Preparation-parent tree:** `dabd8198e67caaf79058ac07bb1fc007236651f5`
**User authorization:** continue reversible project-local Phase 3 work until completion unless an irreversible or difficult-to-reverse action is required
**Context-bound scope:** preserve Candidate 62's failed execution evidence; correct only its five P1 and four P2 classes; rotate and repin the governed lifecycle and every affected identity; preserve all eleven exact aggregates and every unrelated runtime invariant; and freeze Candidate 63 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 62 failed

Candidate 62's one exact bounded offline command passed initial security and
the dependency check, then stopped in the mandatory 68-selector focused gate
with 41 passed and 27 failed. The attempt exited 1 after 983.4 seconds and is
permanently retired. Its failures reconcile without double-counting to
`FIVE_P1 / FOUR_P2 / ZERO_P3`:

1. a completed child could lose precedence to cadence-overrun classification;
2. output-only contained paths retained a stale `NONE` output binding;
3. four transition fixtures expired before their intended boundary;
4. the 400-sample / 40-batch capacity proof exceeded the ten-second command
   ceiling;
5. create-once recovery could replace the primary
   `UNEXPECTED_EVIDENCE_ARTIFACT` diagnosis;
6. the deadline-cadence oracle rejected a valid uncommitted tail;
7. the runtime-path predicate was stale;
8. the atomic-publication predicate was opaque and stale; and
9. mutation-marker discovery could raise an out-of-range exception.

Candidate 62 produced a distinct exact 48-root / 1,318-file / 5,353,375-byte
aggregate whose 293,138-byte recursive compact manifest has SHA-256
`1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA`.
Exactly 29 roots have narrow `PASS_SYNTHETIC` terminals, 19 have durable
`FAIL_SYNTHETIC` records, and zero are incomplete. Exact evidence is in
[`ir_s1_replacement_full_candidate_62_execution_outcome.md`](ir_s1_replacement_full_candidate_62_execution_outcome.md).

## Bounded Candidate 63 correction

Candidate 63 gives an already observed inactive-child `CHILD_EXITED` signal
precedence over cadence-overrun classification while preserving command-
deadline precedence. Command output and command completion are retained,
validated, hashed, provenanced, and bound independently; the mandatory
post-coordinator-closure pass admits a valid output-only record before any
terminal permit is constructed.

The four transition fixtures use a governed 9,000-millisecond budget. The
four-member authorized-short registry retains three ordinary
2,500-millisecond members and one separately selected 6,000-millisecond
batch-flush member, all under the unchanged 10,000-millisecond universal
ceiling. Capacity is reduced to 20 samples per command, 40 total samples, two
batches per command, and four total batches, with exact sample 41 and batch 5
rejection evidence.

Create-once recovery no longer overwrites the primary unexpected-evidence
diagnosis. Failure schema v3 carries the separate
`create_once_publication_disposition`, so a committed-but-unaccepted record
remains explicit without losing the invariant-specific root cause. The
deadline-cadence oracle accepts the governed
`PREDEADLINE_UNCOMMITTED_DIAGNOSTIC` tail as well as the durable-batch form.

The runtime-path predicate is decomposed into seven uniquely named exact
assertions. The atomic-publication predicates are decomposed into 83 broker
and 66 coordinator clauses with unique names and positive failed-clause
diagnostics. Mutation-marker discovery is bounds-safe. Matching negative
mutations bind removal, reordering, relaxation, or drift of each correction.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 242,614 | `980EA233D87E977F2AB015340E677FD247CB29FAC51B081462476FE917DEA33E` |
| `scripts/ir_r1_no_egress_broker.ps1` | 432,463 | `BDACD93FB1FCCA6B1FEBFF722FB61C1E3DA401E2189FE882CC0A43CD2C4D35A4` |
| `tests/test_ir_s1_boundary_adversarial.py` | 408,251 | `17014D1BE158F53B19FB42FED9F4525EBB002C20AEAE2DDDCE84CBB977D49D0B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 498,293 | `1DCC75D84633E30522358A93D9111230B7A07CF57845FB1503901DE803F4CD49` |
| `src/mrie/doctor.py` | 82,002 | `033294B112E59E389B7E7501EA6745A45EC89A7072879E792867505778E0407E` |
| `tests/test_cli.py` | 12,896 | `1ACB498D217E6E2F90A7C1F1A741E348321BA9ACD225617DB9AC837A9E787111` |
| `tests/test_doctor.py` | 58,419 | `0388804C1579AAA9D4EA50AE07C2BE3FB03CADAF3314EE7C7EEED70066C0F2EC` |
| `tests/test_ir_s1_synthetic_gate.py` | 642,645 | `2DB515074CB103E2EFD35B32D878010E6C968312E4F99EF7ED617765098BF745` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`FCE5E0E7127B4943608F2109349A2008B2DB5514B3D6C1F901D12263CA849EF0`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 63 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 63 lifecycle:** `<GOVERNED_CANDIDATE_63_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 225,312 bytes
at SHA-256
`0CFCC96EFED46E930121F03BCBEBF7105F2C0D633B48022F7E50C7160886666A`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 225,358 bytes at
SHA-256
`0F01040F50930F904C141BBA6F32D0D53FD4A4CB4AF6D540842B4FAA01D5CF47`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 63 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 225,358 | `0F01040F50930F904C141BBA6F32D0D53FD4A4CB4AF6D540842B4FAA01D5CF47` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 225,382 | `45A2BB450F5B09AB0E755C95284D362173A8EDDEC23658DC0E1E9186110E63AB` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 225,426 | `D84FA4349971536E3A56EBFEF7268DC2F2A8EECF9131907438E0CFCF00EE2FD5` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 225,409 | `351FEEC75D265D460A1347D26C2718C7B266451A2A2CB407C339A60B0E2560FF` |
| `EXECUTION_FAILED_RETIRED` | 225,408 | `1373D39E9F6D131B35322AB7E2D0E6234E8C383AB47C0CB4E651A92177693C31` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 225,436 | `C5ECAF10808AD2E7BB441D2E66CD3C5D0A6F945474A4084D6074A6024B8D11E1` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 225,446 | `1EAD4BF52939C87D6A8AFB2F323BF6C57D6A2E1341FC8CC7F9D3261E61519E62` |

The helper requires Candidate 62's fixed outcome and every ordered historical
anchor through Candidate 41. It rejects the obsolete `Latest reviewed
candidate`, `Latest static-review outcome`, `Latest execution outcome`, and
`Status date` labels. `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle, semantic, and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names
as keys and exact lines as values. It is 1,514 bytes at SHA-256
`CE4A7DC024359F4EF2E7FD5648C6EB5CDD5105070B22182F176BADDC92C54795`.

The compact ordered semantic-contract JSON contains the four current-state
anchors and token under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_62_outcome_anchor` followed by every ordered fixed anchor through
`candidate_41_outcome_anchor`; then `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is
35,131 bytes at SHA-256
`16628FF5853944624DFB0CBA7401BD0D957DA4C5F629D2C9DF38A035C8DC9E2B`.

Additional exact source and registry fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 185,336 | `BBB33924E1728A265BD8B554FDD06DF94D5CD1BC553D946AE4FE0A8BC631387D` |
| coordinator runtime-path reviewed prefix | 8,389 | `1232CC39E1FE65F3C4D5587AC5628EE5B2ADC9C3B79E30BA80BE9FC917B3D699` |
| deadline-policy regression source | 158,706 | `1C7B11E002CCDF3572F8A419C070FF25F10723F2BA9417011ED954DABF85D85F` |
| compact 41-record contract | 5,076 | `91275DF3B176324338F9D4CD6EA668C2474C411D3C6B8C4A87CB93315DA65770` |
| expanded record-contract manifest | 10,847 | `D87C470A265123E58DFAB2A14EAF4CFB0EC077B42D240C2018A6B6BDEDBC48BB` |
| timeout-scenario registry | 276 | `28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052` |
| authorized-short fixture registry | 118 | `3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB` |
| transition-fixture registry | 135 | `268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55` |
| sorted 87-field terminal registry | 2,554 | `F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D` |

Failure schema v3 and terminal schema v8 remain exact. The known superseded
record-contract digests are rejected. The exact production command
inventories are 37 coordinator and 81 broker commands, with no forbidden or
unresolved command admitted by the static inventories.

## Preserved failure evidence

Candidate 63 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The boundary retains eleven exact disjoint identities:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| Candidate 56 | 49 | 909 | 3,528,563 | 200,080 | `7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F` |
| Candidate 57 | 49 | 1,165 | 4,200,161 | 257,582 | `D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312` |
| Candidate 59 | 49 | 1,185 | 4,242,876 | 262,030 | `6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D` |
| Candidate 60 | 49 | 1,233 | 4,436,611 | 273,022 | `21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D` |
| Candidate 62 | 48 | 1,318 | 5,353,375 | 293,138 | `1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA` |
| **Total** | **490** | **8,211** | **29,017,107** | — | — |

Candidate 62 remains in the governed direct-file enumeration branch. Its 19
failure, 29 terminal, and zero incomplete roots are required before any
ordinary candidate path. None of the eleven aggregates is a complete
successful ordinary rehearsal proof.

## Preserved runtime, publication, and gate invariants

Candidate 63 preserves Candidate 46's atomic-publication correction. Every
create-once publisher writes and flushes exclusively to a unique same-
directory `.pending` name, closes the writer, validates the staged identity,
publishes with a no-replace `MOVEFILE_WRITE_THROUGH` atomic move, and retains
only a strict final read identity. The final name is never visible while
bytes are partial, unflushed, or writer-open. `MOVEFILE_REPLACE_EXISTING`,
`SharedWriterExpected`, `sharedWriterExpected`, and all 23 former explicit
shared-writer uses remain absent.

Failure before publication cannot expose the final name; collision at the
final name fails closed; failure after a successful move leaves complete
flushed bytes; and retained reads reject identity drift. The maximum final,
staged, and hard path limits remain 228, 236, and 240 characters.

The focused inventory remains exactly 68 unique non-skippable selectors: 15
synthetic and 53 adversarial. The static negative-mutation inventories remain
38 entry, 47 coordinator, and 109 broker cases, each unique and fail closed.
Statement and branch coverage floors remain 90%, and the coverage
configuration has no `omit` entry. Preparation did not run the coverage gate
or make a runtime coverage claim.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- exact normalized phase-template reconstruction and all seven complete
  lifecycle substitutions;
- static lifecycle, semantic, source, registry, selector, command, mutation,
  aggregate, capacity, and atomic-publication reconciliation;
- Windows PowerShell parser-only verification with zero errors for all four
  PowerShell candidate files;
- Git whitespace review; and
- targeted root-confined residue review.

No Python interpreter, Python AST parser, Ruff process, pytest test, project
script, security or quality gate, Doctor command, entry path, behavior
harness, coordinator, broker, fake backend, child, rehearsal lifecycle, or
embedded C# compiler ran. Preparation produced no Candidate 63 runtime result
or `PASS_SYNTHETIC` evidence. The final evidence commit identity, ordinary Git
blob/worktree reconciliation, append-only timeline status, and clean checkout
remain mandatory inputs to the fresh exact-commit review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted scheduler interleaving could therefore
observe an empty, prefix-only, or pre-flush object and falsely fail mandatory
entry. Candidate 63 preserves Candidate 46's same-directory `.pending`
write/flush/close followed by a no-replace `MOVEFILE_WRITE_THROUGH` atomic
move and strict final retention, with complete removal of the shared-writer
exception.

## Review and remaining work

This exact Candidate 63 freeze is static review evidence only. It is not an
approval, acceptance, or execution authorization. The immediate next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the final evidence commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, ordered compact manifest, normalized lifecycle template and
all seven substitutions, Candidate 62's failure corrections, every declared
fingerprint, atomic publication, strict final retention, all eleven exact
aggregates, selector and command inventories, coverage/no-omit policy, Git
whitespace, append-only history, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. A clean `APPROVE /
ZERO_P1 / ZERO_P2 / ZERO_P3` would permit only a later explicit user-
acceptance decision. Acceptance would still not authorize execution. A later
separate exact user decision and committed authorization record would be
required for one exact bounded offline execution. IR-S1 closure would still
require a separately authorized real-host firewall proof and its own reviewed
and accepted evidence. This freeze creates none of those authorities and
creates no network/source, live raw/private, `M:`, dependency/environment,
elevation, real host-security, later-checkpoint, or Tier 1 authority.
