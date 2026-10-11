# IR-S1 Replacement Full Candidate 67 — Unexecuted Static Freeze

**Freeze date:** `2026-10-11`
**Preparation timestamp:** `2026-10-11T08:47:15-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `5cf6dfbd1f875bf5f2e53670810a91a4661120c6`
**Preparation-parent tree:** `65f8cd47e3d195d3ece339dbfe6bcdf322f8b43c`
**User authorization:** after Candidate 66's exact failed execution outcome and one
bounded Tier 3 Candidate 67 correction, freeze, static verification, fresh
review, and commit action were stated against that clean parent, the user
stated exactly: `continue`
**Context-bound scope:** the bounded Tier 3 Candidate 67 correction and static
freeze recorded by the Candidate 67 authorization line in
`docs/CURRENT_PHASE.md`
**Scope:** project-local static correction, exact evidence preservation,
parser-only verification, governance recording, fresh exact-byte review, and
one evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 66 failed

Candidate 66 was independently approved, explicitly accepted, and separately
authorized before its sole exact command ran from clean authorization commit
`a32a88c4382701ef346bc3f59c0146ef0c65a00f`. The accepted candidate commit was
`c69020a8aacbf7dd341b9962765c85841ab417d2`, its exact ordered-manifest
SHA-256 was
`D6832B8A083D22218A9BFBC7CD95B2EA133EA993E12B21BF5BE316F53D8B29CD`,
and its one-attempt authority is now exercised and closed.

The exact command passed initial security and dependency checks, then the
68-selector focused gate returned `65 passed / 3 failed` in 1,176.83 seconds.
The process exited 1 after 1,257.7 seconds and every downstream stage was
skipped. The three failures reconcile exactly to one P1 and two P2 classes:

1. first-command `continuous_filter_drift` reached monitor-overrun publication
   with both valid gate counters still at the zero no-gate-yet sentinel, but
   post-publication validation hard-coded both counters to one;
2. the committed-failure behavioral mutation inserted an assignment before a
   PowerShell `param(...)` block, changing the command inventory from 81 to 82
   before the intended later predicate could be reached; and
3. the parent-death structural oracle required one exact module surface to
   contain 158 entries and then required its length and unique count to equal
   157.

The failed attempt created Candidate 66's distinct exact 48-root / 1,358-file
/ 4,885,180-byte aggregate. Its 300,643-byte recursive compact manifest has
SHA-256
`5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB`;
the compact ordered array of 48 root names is 4,800 bytes at SHA-256
`8BC2DB61C8F3D5289ECA1E234E5BCF9659C7769CA9EF72AA40558B8C3250587E`.
Exactly 39 roots have valid narrow terminals, nine have durable failure
records, zero are incomplete, 35 have output manifests, and four intentional
parent-loss roots do not. Eight failure roots are expected bounded-containment
evidence. Candidate 66 is permanently retired and must not be rerun, worked
around, substituted, or invoked diagnostically. Exact evidence is in
[`ir_s1_replacement_full_candidate_66_execution_outcome.md`](ir_s1_replacement_full_candidate_66_execution_outcome.md).

## Bounded Candidate 67 correction

Candidate 67 addresses only those three reconciled findings and the static
consistency needed to bind them:

1. monitor-overrun validation now accepts an active command context's gate
   sequence only when it is the zero no-gate-yet sentinel or exactly the
   current global gate; it separately rejects a negative global value and
   global overflow, then retains the exact global-plus-one successor and the
   existing atomic global/context commit;
2. the downstream full-batch `monitor_overrun` fixture restriction is
   unchanged, so an incidental non-fixture overrun still fails closed after
   coherent durable containment rather than being promoted to success;
3. the committed-failure behavioral mutation uses the unique post-`param(...)`
   wrapper anchor, preserves the exact 81-command inventory, and is
   redundantly required to fail only `wrapper.committed_failure_count`;
4. the parent-death structural oracle now requires both an exact 158-entry
   surface and an exact 158-entry unique cardinality; and
5. production security, the direct adversarial module, the embedded
   behavioral source, occurrence-count and ordering checks, and redundant
   bounded P1 counterfactuals bind the corrected state machine without changing
   any selector, command inventory, schema, evidence record, timing ceiling, or
   publication primitive.

Candidate 66's immutable outcome is integrated as the fourteenth preserved
aggregate in both executable-boundary static sources. The integration binds
the exact authorized phase identity, 48 state roots, 1,358 files, 4,885,180
bytes, 300,643-byte manifest and digest, 39/9/0 terminal/failure/incomplete
split, 35/4 output-present/output-absent split, eight expected containment
failures, and all combined totals. It does not delete, rewrite, merge, or
reinterpret any aggregate.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 454,001 | `49593D65CE0EA34B74516BB72C980852D64D0ACB9CA05D40BA69B3F5E59750B6` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 543,843 | `4E361E4B375BF3D4B26443A43809DCE3F678E9581CD54C404A6447766649D752` |
| `src/mrie/doctor.py` | 89,097 | `CA5B3F3654CF9D86537E1DCA758ADD89D8441F7F3FF03ED11D73E7559B63B0A5` |
| `tests/test_cli.py` | 12,896 | `A4769BB64132529808C31F8A2909F604612E6E4B42DFFEED6E8EA7BFA3ADB5E2` |
| `tests/test_doctor.py` | 59,634 | `7CDA2712406DCCE62695BCE344FF1290848331B36A4DA15C301CB6693A79D0C8` |
| `tests/test_ir_s1_synthetic_gate.py` | 690,725 | `7ABEA7DCC0CB273E3C74535DCC2500226A7A74EDB7A8521C67361DDE73BD66F9` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`726BF9C064BCE1E50B03C83152B98D173989828837573B0968AEF2EC5F39EDDE`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 67 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 67 lifecycle:** `<GOVERNED_CANDIDATE_67_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 234,844 bytes
at SHA-256
`C6CAD956F865F6C4D04F03A965B6B1C54883DA5B5939FC5511B8CF00A8826108`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 234,890 bytes at
SHA-256
`7F3B9CFF922E170A2454808167252D8BA15D68359DC2D0245D3B2AC1C61C6E49`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 67 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 234,890 | `7F3B9CFF922E170A2454808167252D8BA15D68359DC2D0245D3B2AC1C61C6E49` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 234,914 | `C676E79EABE68C11ED333D6020F7394363E9636655D27F8BCAF34C818F805660` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 234,958 | `89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 234,941 | `3DF85450EAEFDFEA7229AF5C4DA9AAFB8CB7842D03BF6C7225DCCC4BBA94A589` |
| `EXECUTION_FAILED_RETIRED` | 234,940 | `56755D6B134F27030934F49E2A69E0DBAC7D8E88FCD8B69C1D04DBF25B640D23` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 234,968 | `AD50426023D1C9C55A8658F9BD74E9E32B185EB4A87B28E9CCE677603D288F31` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 234,978 | `4A8BB4BA8635556BD68DA2B99F66B6C7688955656306C3DA7BB5F5920DF0BF7A` |

The helper requires Candidate 66's, Candidate 65's, and Candidate 64's fixed
failed outcomes, Candidate 63's fixed rejection, and every ordered historical
anchor through Candidate 41. It rejects the obsolete `Latest reviewed
candidate`, `Latest static-review outcome`, `Latest execution outcome`, and
`Status date` labels. `phase.current` remains exactly the result of this sole
whole-document lifecycle helper. Every terminal state closes the one attempt
and is not executable; failure or review rejection also requires retirement
and prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names
as keys and exact lines as values. It is 1,514 bytes at SHA-256
`64040EC007392CC50896804780EE5C0DE68DC53B8F10AE1A66C8021C0513804D`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_66_outcome_anchor`, `candidate_65_outcome_anchor`,
`candidate_64_outcome_anchor`, `candidate_63_rejection_anchor`,
`candidate_62_outcome_anchor`, and every ordered fixed anchor through
`candidate_41_outcome_anchor`; then `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It has 36
keys and is 41,333 bytes at SHA-256
`B320CF82255F459C54277905978E11F1586B5FA3810A12CC91EA844CBA9DFB3E`.

Additional exact source and registry fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 195,717 | `65935EEB5C098F827F16FF46E5B057588C9A8725A936F7E49336FEC3E3EF1FE4` |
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

The exact governed embedded PowerShell-AST corpus remains five chunks totaling
63,439 UTF-8 bytes with 31/31 predicates exact. The exact remaining source
corpus remains eight chunks totaling 162,148 UTF-8 bytes with 24/24 predicates
exact. Failure schema v3 and terminal schema v8 remain exact. Every earlier
superseded record-contract digest and disposition is rejected. The production
command inventories remain exactly 37 coordinator and 81 broker commands,
with no forbidden or unresolved command admitted by the static inventories.

## Preserved failure evidence

Candidate 67 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The boundary retains fourteen exact disjoint identities:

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
| **Total** | **634** | **12,198** | **43,409,421** | — | — |

Candidate 62 remains 29 valid narrow terminals, 19 durable failure records,
and zero incomplete roots. Candidate 64 remains 30 valid narrow terminals, 18
durable failure records, and zero incomplete roots. Candidate 65 remains 36
valid narrow terminals, 12 durable failure records, and zero incomplete roots.
Candidate 66 remains 39 valid narrow terminals, nine durable failure records,
and zero incomplete roots; 35 terminal roots contain output manifests and four
intentional parent-loss roots do not. All fourteen aggregates are historical
evidence only; none grants Candidate 67 runtime approval.

## Preserved publication, path, and gate invariants

Candidate 46's corrected create-once publication path remains unchanged:

1. derive a unique same-directory `.pending` name within the governed leaf;
2. create and write only the staged name with exclusive sharing;
3. flush the staged bytes durably and close the writer;
4. validate the complete staged identity;
5. publish with a no-replace `MOVEFILE_WRITE_THROUGH` atomic move; and
6. retain only the strict final read identity after successful publication.

`MOVEFILE_REPLACE_EXISTING` remains absent. `SharedWriterExpected` and all 23
former explicit shared-writer uses remain absent. The maximum final path is
228 characters, the maximum staged path is 236, and the hard ceiling is 240.
Candidate 45's partial-publication interleaving is therefore still closed.

The focused selector inventory remains 68 unique selectors: 15 synthetic and
53 adversarial, including 32 scenario selectors, eight bounded-failure
selectors, four parent-death selectors, and nine other adversarial selectors.
The exact command inventories remain 37 coordinator and 81 broker commands.
Branch coverage remains enabled; statement and branch floors remain 90%; no
coverage omission is admitted. The preserved atomic clause inventories remain
83 broker and 66 coordinator clauses. The direct static mutation inventories
are 60 broker and 48 coordinator members; the behavioral inventories are 38
entry, 47 coordinator-atomic, and 111 broker-timing members.

## Static verification performed

Preparation used only exact local byte reads, SHA-256 hashing, static text and
marker reconciliation, isolated standard-library Python AST parsing, in-memory
canonical JSON reconstruction, read-only Git inspection, and the Windows
PowerShell parser. The four PowerShell files each parsed with zero errors. The
five Python files parsed to AST successfully. All nine candidate files are
UTF-8 without BOM, LF-only, and ordinary source files. Git whitespace is
clean.

Static reconciliation established all of the following without behavior:

- exact equality of candidate file, manifest, phase-template, lifecycle,
  semantic, source, AST-corpus, registry, selector, command, coverage,
  publication, path, capacity, and aggregate identities stated above;
- the sentinel-aware monitor-overrun gate guard ordered before the exact
  global-plus-one successor, transition binding, and atomic global/context
  commits, with the two stale hard-coded-one checks absent;
- two direct P1 counterfactuals and two behavioral P1 counterfactuals rejected
  by the redundant static mirrors;
- the committed-failure mutation placed after the unique wrapper parameter
  block, preserving 81 commands and reaching only the intended failed
  predicate;
- the exact 158-entry parent-death surface and exact 158-entry unique count;
- every required fixed phase anchor exactly once, the active token exactly
  once, no forbidden dynamic label, exactly one pending lifecycle line, six
  absent alternative lifecycle lines, and exactly five Candidate 67 semantic
  lines; and
- the intended append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend,
child, Candidate 67 behavior, or embedded C# compiler ran during preparation.
No network, source, live raw/private, dependency, `M:`, elevation, real host-
security, later-checkpoint, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 67 preserves Candidate 46's staged atomic-publication correction;
Candidate 66's failures were unrelated to that publication race.

## Review and authority boundary

Candidate 67 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. The reviewer must reconcile the final
commit, parent, tree, all nine ordinary Git blobs and worktree bytes, compact
manifest, whole-document phase template and all seven substitutions,
lifecycle/semantic/source fingerprints, every bounded Candidate 67
correction, Candidate 66's exact terminal evidence, atomic publication, strict
retention, shared-writer removal, static inventories, all fourteen aggregates,
Git whitespace, append-only timeline, residue, and a clean checkout.

This freeze grants no acceptance and no execution authority. Tests, Doctor,
project scripts, gates, entry paths, harnesses, coordinator, broker, child,
candidate behavior, embedded compilation, network/source access, live raw or
private data, dependencies, `M:`, elevation, real host-security, later
checkpoints, and Tier 1 actions remain prohibited pending later exact review
and an explicit post-review user decision.
