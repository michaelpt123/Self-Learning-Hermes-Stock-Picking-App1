# IR-S1 Replacement Full Candidate 68 — Unexecuted Static Freeze

**Freeze date:** `2026-10-11`
**Preparation timestamp:** `2026-10-11T15:18:59-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `466fc9d92d1353706200c4bf609b981da3ff4e50`
**Preparation-parent tree:** `07a20af0bb2acd839cd93833923b17e4900bb5ee`
**User authorization:** after Candidate 67's exact failed execution outcome was
recorded and the next reversible Tier 3 action was limited to a distinct
Candidate 68 correction, freeze, static verification, fresh review, and one
project-local evidence commit, the user stated exactly: `continue as we did
before. You have explicit auth to keep going until you are attempting to make
an irreversible change or have a question`
**Context-bound scope:** the bounded Tier 3 Candidate 68 correction and static
freeze recorded by the Candidate 68 authorization line in
`docs/CURRENT_PHASE.md`
**Scope:** project-local static-oracle correction, exact evidence preservation,
parser-only verification, governance recording, fresh exact-byte review, and
one evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 67 failed

Candidate 67 was independently approved, explicitly accepted, and separately
authorized before its sole exact command ran from authorization commit
`4db71367c912ae4f051f9f96ad519df147f8f942`. The accepted candidate commit was
`dea0c2c3888a1807a93171c03b10ab03a4ad631d`, its parent was
`5cf6dfbd1f875bf5f2e53670810a91a4661120c6`, its tree was
`2c06cdeb915e6adc8f0a1f9f6c3ba88764d27470`, and its exact 1,175-byte
ordered-manifest SHA-256 was
`726BF9C064BCE1E50B03C83152B98D173989828837573B0968AEF2EC5F39EDDE`.

Initial security and the dependency check passed. The exact 68-selector focused
gate returned `65 passed / 3 failed` in 1,220.09 seconds, and the process
exited 1 after 1,399.5 seconds. The outcome reconciles to
`ZERO_CONFIRMED_P1 / THREE_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`:

1. the behavioral-binding selector reached its generic strict stderr assertion,
   but the retained display omitted the exact mutant case and actual stderr;
2. the parent-death structural helper returned false after the exact 158/158
   surface correction, but the retained display did not identify its deeper
   false predicate; and
3. the gate-preservation selector retained stale schema-occurrence counts.

The exact historical behavioral mutant and stderr and the exact historical
inner parent-death predicate remain `DATA_INSUFFICIENT`. Candidate 68 does not
retroactively replace those limits with a stronger historical claim. The final
host-wide Candidate 67 process count also remains `UNKNOWN`; all 48
scenario-local cleanup attestations report zero active processes.

Candidate 67 is permanently
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`. It must not be rerun, worked around, substituted, or
invoked diagnostically.

## Bounded Candidate 68 correction

Candidate 68 changes only the three frozen P2 test/oracle classes and the
static consistency needed to bind them:

1. behavioral cases 48, 55, and 56 are bound to the exact earlier diagnostic
   predicate that their mutation reaches:
   `broker create-once committed-failure flag inventory is not exact` for case
   48, and `broker monitor-overrun gate-sequence contract is not exact` for
   cases 55 and 56;
2. the strict `expected_error in completed.stderr` requirement remains intact,
   the behavioral inventory remains exactly 111 cases, and assertion payloads
   now retain the case name, expected diagnostic, return code, stdout, and
   actual stderr if a future distinct candidate fails;
3. the parent-death raw expected fixture guard is exactly 84,089 UTF-8 bytes
   and its parsed AST is equal to the exact 84,042-byte actual adversarial
   helper, while the complete structural predicate remains in force; and
4. the preserved-source occurrence counts are advanced to exactly nine
   `mrie.ir_s1_boundary_tool_failure.v3`, eight
   `mrie.ir_s1_broker_failure_diagnostic.v2`, and six
   `mrie.ir_s1_boundary_tool_rehearsal.v8` occurrences.

Candidate 67's immutable outcome is integrated as the fifteenth preserved
aggregate in both executable-boundary static sources. The integration binds
the exact authorized phase identity, 48 state roots, 1,361 files, 4,909,771
bytes, 301,341-byte recursive manifest and digest, 40/8/0
terminal/failure/incomplete split, 36/4 terminal output-present/output-absent
split, eight expected containment failures, four intentional parent-loss
terminal roots without output, and all combined totals. It does not delete,
rewrite, merge, reinterpret, or complete any aggregate.

No coordinator, broker, entry-path, publication, schema, timing, selector,
command-inventory, coverage, or production runtime semantic is changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 462,356 | `3F08E56C159C5F58D327A69566A2AFC78DEB2DD427E651E20A4B10C3C57717CF` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 555,904 | `0CE3249789EDEAC0B8F8F3C258C6361A505E9CC0AC195668CAC17C931059BE03` |
| `src/mrie/doctor.py` | 90,931 | `664FE2669F8F5D84C2E7B4DA36016B9EAAB8B1FC45DE352FAFDF6AC679C4BD9D` |
| `tests/test_cli.py` | 12,896 | `4D05EA2582DFFFA3D77A2C4A1B327CE2E1D814015C7368561C0B040BF1A499FC` |
| `tests/test_doctor.py` | 59,880 | `18E2C701B932AA1E624759B3FDED3065AEA17569B2ADBA50C1EB1641DE6DBB7D` |
| `tests/test_ir_s1_synthetic_gate.py` | 701,184 | `DDF55EF9C35F6AEC815D8548666B1B34A020345123D358C217C074205CA12B15` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace or trailing newline. It is exactly 1,175 UTF-8
bytes at SHA-256
`84DB3D3ABFFC4AB95B02725C7E35BADF9407D9BAE78CAF9A160D0CE98171F5FF`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 68 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 68 lifecycle:** `<GOVERNED_CANDIDATE_68_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 236,453 bytes
at SHA-256
`CD5B7C25983E396C9404BCBB1FAA6074D810F16DD1D855CC376864197CDA2B78`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 236,521 bytes at
SHA-256
`A2C9C8E01A1C20F9231C3982898DD396A78FE078D754DF7474250F5DA6B3EA41`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 68 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 236,521 | `A2C9C8E01A1C20F9231C3982898DD396A78FE078D754DF7474250F5DA6B3EA41` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 236,545 | `CEFD43CABC01EE4209DBFD5A2A1D9ACF111407F3CA532DC0E38450ACEE5CA285` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 236,567 | `9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 236,550 | `2A11C2714E966CE2F147C785083EBCAD21BBDA806C91FDCE03A3ECBDDDF0A818` |
| `EXECUTION_FAILED_RETIRED` | 236,549 | `9334D72F5138D0F9A9096A90F462B811476CBF41549156101E84387452E3BCC5` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 236,577 | `88541D3F26A85617C51BDBA94021AB7576FF68CD1A12B7A6F82DD9DD640284EC` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 236,587 | `3A31B847B02401A58F532A4A9ADF1E1EEC21D873A5B7EF67196335CBF689CDB4` |

The helper requires Candidate 67's fixed failed outcome and every earlier
ordered historical anchor through Candidate 41. It rejects the obsolete
`Latest reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels. `phase.current` remains exactly the result
of this sole whole-document lifecycle helper. Every terminal state closes the
one attempt and is not executable; failure or review rejection also requires
retirement and prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is 1,558 compact UTF-8 JSON bytes at
SHA-256 `C90895BD96688F556239D692D6FBD59F96F6D7E7A1678DABFABE7697D4D5F65C`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_67_outcome_anchor`, every earlier ordered fixed outcome/rejection
anchor through Candidate 41, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It has 37
keys and is 42,974 UTF-8 bytes at SHA-256
`6AFB7F14A984CB3E7FC57B20BB79A8145147FC66F9E5C79793166A0420A4F147`.

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 196,575 | `47D95592F4A9793B0B3AA73B8D20446E9DA1FD99076C61670676BDF83C935279` |
| coordinator runtime-path reviewed prefix | 8,464 | `2BAB307F037F426D1B416822FB401A6EB4F4F9AB5467671045E5DE98E22E6B19` |
| deadline-policy regression source | 177,836 | `60B02AB502D7F0EDDB40FA1ACCD24E6FA9ABA7BC7F15A2E81D92753EC7622971` |
| ordinal-index helper source | 430 | `1401F1AA7AF8646E5C36E8B86103FB57B862858BE9E0F4FFB64FDBDE2DB2EB72` |
| governed five-chunk AST source corpus | 63,439 | `476662A0307208360BBDDC53F80C60FFB3F2524345DE57563D6DF528A235B8A7` |
| remaining eight-chunk AST source corpus | 162,148 | `1AD4E7924562FB0EA5F112E074753FC69869189477E03B92EC9746663DEE8C3D` |
| captured-process helper source | 1,882 | `E6A9E593CC17325B9E27A26353B62D111C513EB1A35B4DF8FAEC1867A05E94B9` |
| focused-gate helper source | 3,478 | `F997C5A674B3E52253658F00CFF22EBF05D060F53A56A70B67611FD0FE0E46D6` |
| Doctor result block | 3,278 | `86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815` |
| compact 41-record contract | 5,086 | `0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A` |
| expanded record-contract manifest | 10,857 | `A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800` |
| timeout-scenario registry | 276 | `28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052` |
| authorized-short fixture registry | 118 | `3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB` |
| transition-fixture registry | 135 | `268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55` |
| sorted 32-field command-timeout registry | 885 | `71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B` |
| sorted 18-field job-reconciliation registry | 514 | `7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498` |
| sorted 87-field terminal registry | 2,554 | `F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D` |

Failure schema v3 and terminal schema v8 remain exact. Every superseded
record-contract digest and disposition remains rejected. The production
command inventories remain exactly 37 coordinator and 81 broker commands,
with no forbidden or unresolved command admitted.

## Candidate 67 exact outcome identities

Candidate 67's acceptance commit is
`a4ed2954025435781257b0425597d49604e48e1e`; its authorization commit, parent,
and tree are respectively
`4db71367c912ae4f051f9f96ad519df147f8f942`,
`a4ed2954025435781257b0425597d49604e48e1e`, and
`13fa9f8beb442340472e9c430ff8869cfbf75564`.

Its normalized phase template was 234,844 bytes at SHA-256
`C6CAD956F865F6C4D04F03A965B6B1C54883DA5B5939FC5511B8CF00A8826108`;
its authorized phase document was 234,958 bytes at SHA-256
`89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402`;
and its terminal phase document was 234,940 bytes at SHA-256
`56755D6B134F27030934F49E2A69E0DBAC7D8E88FCD8B69C1D04DBF25B640D23`.

Its 48 sorted state-root names form an exact 4,800-byte compact array at
SHA-256 `FB8E590169DFC207D8D056AD24580A688CC87A3531F98181C0EC2CB664C7DEA1`.
Its 1,361-file recursive compact manifest is 301,341 bytes at SHA-256
`6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755`.
Forty-seven governing-identity records use manifest SHA-256
`F20CFAABDC1E47BC7535290CBFF5A650A49708354BE1A2FFE4F6C9B549AC67CD`;
the identity-mismatch fixture intentionally uses an all-zero digest.

The eight expected containment roots and four intentional parent-loss roots
without output are preserved exactly by the Candidate 67 execution-outcome
record and both Candidate 68 executable-boundary static sources. Candidate 68
does not create a new aggregate.

## Preserved failure evidence

Candidate 68 retains fifteen exact disjoint historical aggregates:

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
| Candidate 64 | 48 | 1,284 | 4,680,274 | 284,549 | `F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F` |
| Candidate 65 | 48 | 1,345 | 4,826,860 | 297,613 | `CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D` |
| Candidate 66 | 48 | 1,358 | 4,885,180 | 300,643 | `5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB` |
| Candidate 67 | 48 | 1,361 | 4,909,771 | 301,341 | `6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755` |
| **Total** | **682** | **13,559** | **48,319,192** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates. No aggregate grants
Candidate 68 acceptance or execution authority.

## Preserved publication, path, and gate invariants

Candidate 46's create-once publication path remains unchanged:

1. derive a unique same-directory `.pending` name within the governed leaf;
2. create and write only the staged name with exclusive sharing;
3. flush the staged bytes durably and close the writer;
4. validate the complete staged identity;
5. publish with a no-replace `MOVEFILE_WRITE_THROUGH` atomic move; and
6. retain only the strict final read identity after successful publication.

`MOVEFILE_REPLACE_EXISTING` remains absent. `SharedWriterExpected` and all 23
former explicit shared-writer uses remain absent. The maximum final path is
228 characters, maximum staged path is 236, and hard ceiling is 240.

The focused selector inventory remains 68 unique selectors: 15 synthetic and
53 adversarial, including 32 scenario selectors, eight bounded-failure
selectors, four parent-death selectors, and nine other adversarial selectors.
The exact command inventories remain 37 coordinator and 81 broker commands.
Branch coverage remains enabled; statement and branch floors remain 90%; no
coverage omission is admitted. Atomic clause inventories remain 83 broker and
66 coordinator clauses. Direct static mutation inventories remain 60 broker
and 48 coordinator members; behavioral inventories remain 38 entry, 47
coordinator-atomic, and 111 broker-timing members.

## Static verification performed

Preparation used only exact local byte reads, SHA-256 hashing, static text and
marker reconciliation, isolated standard-library Python AST parsing, in-memory
canonical JSON reconstruction, read-only Git inspection, and the Windows
PowerShell parser.

Final static verification established:

- all four PowerShell files parsed with zero errors;
- all five Python files parsed to AST successfully;
- all nine candidate files are ordinary UTF-8 files without BOM, LF-only,
  and final-newline terminated;
- Git whitespace is clean;
- exact equality of all candidate-file, ordered-manifest, normalized phase,
  lifecycle-substitution, semantic, source, registry, selector, command,
  coverage, publication, path, capacity, and aggregate identities stated
  above;
- exact case-aware early diagnostic binding for behavioral cases 48, 55, and
  56 without weakening the strict return-code, empty-stdout, or
  expected-stderr requirements;
- exact 84,089-byte expected parent-death fixture, exact 84,042-byte actual
  helper, and AST equality with the full structural predicate retained;
- exact 9/8/6 schema occurrence counts;
- every required fixed phase anchor exactly once, active token exactly once,
  no forbidden dynamic label, exactly one pending lifecycle line, six absent
  alternative lifecycle lines, and exactly five Candidate 68 semantic lines;
  and
- append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend, child,
Candidate 68 behavior, Candidate 67 diagnostic behavior, or embedded C#
compiler ran during preparation. No network, source, live raw/private,
dependency, `M:`, elevation, real host-security, later-checkpoint,
irreversible, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers permitted
the live writer. A trusted interleaving could therefore observe an empty,
prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 68 preserves Candidate 46's staged atomic-publication correction;
Candidate 67's failures were static test/oracle failures unrelated to that
publication race.

## Review and authority boundary

Candidate 68 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. Three fresh independent review tracks plus
root reconciliation must verify the final commit, parent, tree, all nine
ordinary Git blobs and worktree bytes, compact manifest, whole-document phase
template and all seven substitutions, lifecycle/semantic/source/registry
fingerprints, all three bounded Candidate 68 corrections, Candidate 67's exact
historical outcome and `DATA_INSUFFICIENT` limits, all fifteen aggregates,
atomic publication, strict retention, shared-writer removal, path bounds,
selector and command inventories, full branch-enabled 90-percent coverage
without omissions, Git whitespace, append-only timeline, residue, and a clean
checkout.

This freeze grants no acceptance and no execution authority. After an
independent approval, the exact Candidate 68 commit and exact ordered-manifest
SHA-256 must be presented for a fresh explicit user acceptance. Acceptance
alone does not authorize execution. After a bounded acceptance record is
verified and committed, a separate exact one-attempt offline execution
decision is required.

Tests, Doctor, project scripts, gates, entry paths, harnesses, coordinator,
broker, child, candidate behavior, embedded compilation, network/source
access, live raw/private data, dependencies, `M:`, elevation, real
host-security, later checkpoints, irreversible actions, and Tier 1 actions
remain prohibited unless separately authorized.
