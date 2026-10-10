# IR-S1 Replacement Full Candidate 65 — Unexecuted Static Freeze

**Freeze date:** `2026-10-10`
**Preparation timestamp:** `2026-10-10T14:06:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `7cd399d1afcbc917b1763f195b82dcde492c5af8`
**Preparation-parent tree:** `61ee28efdb3d2a3230f1c81f5e37a615a434b7cf`
**User authorization:** after Candidate 64's exact failed outcome and the bounded
Candidate 65 correction were stated, the user stated exactly: `continue`
**Context-bound scope:** the bounded Tier 3 Candidate 65 correction and static
freeze recorded by the Candidate 65 authorization line in `docs/CURRENT_PHASE.md`
**Scope:** project-local static correction, exact evidence preservation,
parser-only verification, governance recording, and evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 64 failed

Candidate 64 was independently approved and explicitly accepted before its
one separately authorized command ran from clean authorization commit
`b807d5068f930472e1d3be931867ca37b8879c43`. The accepted candidate commit was
`1d822329429b8df3382d1376955b32b8a3d42e6a`, its exact ordered-manifest
SHA-256 was
`0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`,
and its one-attempt authority is now exercised and closed.

The sole exact command passed initial security and dependency checks, then the
68-selector focused gate returned `54 passed / 14 failed` in 789.46 seconds.
The process exited 1 after 951.8 seconds and every downstream stage was
skipped. The 14 failures reconcile to:

1. a P1 runtime defect that allowed cadence-overrun classification to preempt
   already durable atomic `command-complete-NNNN.json` evidence for a child
   that had exited;
2. a P1 runtime defect in which the two-command capacity fixture observed a
   non-empty Job Object at a stale between-command global-zero checkpoint;
3. a P2 delayed-permit oracle that retained the older
   `PERMIT_CONSUMPTION` stage name;
4. a P2 auxiliary runtime-AST predicate that returned only `ast.exact` false;
5. a P2 isolated security harness that omitted the called
   `Get-IrS1OrdinalIndexAfter` helper; and
6. one mandatory exact-contract selector whose inner assertion was absent
   from the truncated runner display and therefore remained
   `DATA_INSUFFICIENT` in the immutable outcome.

The failed attempt created Candidate 64's distinct exact 48-root / 1,284-file
/ 4,680,274-byte aggregate. Its 284,549-byte recursive compact manifest has
SHA-256
`F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F`.
Exactly 30 roots have valid narrow terminals, 18 have durable failure records,
zero are incomplete, 26 have output manifests, and four intentional
parent-loss roots do not. Seven failure roots are expected bounded-containment
evidence. Candidate 64 is permanently retired and must not be rerun, worked
around, substituted, or invoked diagnostically. Exact evidence is in
[`ir_s1_replacement_full_candidate_64_execution_outcome.md`](ir_s1_replacement_full_candidate_64_execution_outcome.md).

## Bounded Candidate 65 correction

Candidate 65 addresses only the reconciled Candidate 64 failures, the exact
contract blocker exposed by the corrected static oracle, and static
consistency defects found and closed before this freeze:

1. an atomic final `command-complete-NNNN.json` observation now has
   completed-child precedence over cadence overrun, while downstream strict
   evidence validation remains mandatory;
2. the stale global Job Object zero sample after terminate-first capacity
   convergence is removed without weakening contained-process convergence or
   cleanup checks;
3. the delayed-permit oracle now requires the production
   `FINAL_ADJACENT_CONSUMPTION` stage;
4. the auxiliary PowerShell-AST traversal is deterministic by start offset and
   then end offset, and exact source comparisons normalize CRLF to LF;
5. the isolated security harness now closes over
   `Get-IrS1OrdinalIndexAfter`;
6. the exact-contract selector's stale remaining-corpus byte oracle is
   replaced with the current exact corpus;
7. the continuous-batch disposition is generalized from ten-sample wording
   to
   `CREATE_ONCE_FOR_GOVERNED_PREDEADLINE_SAMPLE_BATCH_IN_GLOBAL_HASH_CHAIN`,
   with its compact and expanded registries repinned;
8. continuous evidence now requires nondecreasing command ordinals, exact
   per-command sample progression, and a scenario-derived maximum of one
   batch per command outside the exact two-batch 19+1 capacity fixture;
9. ordinary monitoring uses an exact 20-sample batch target; the deterministic
   capacity fixture uses 19+1 samples for each of two commands; and the two
   short adversarial fixtures retain their exact ten-sample boundaries;
10. the per-sample proof cap is 1,900 bytes, yielding a 40,068-byte full
    ordinary-batch sentinel and a 44,311-byte maximum ordinary timeout-tail
    sentinel beneath the unchanged 43,018-byte batch and 45,065-byte timeout-
    tail hard ceilings; and
11. every post-write or final-adjacent batch flush that crosses the deadline
    clears the pending batch, preserves the last admitted durable sequence and
    hash, emits a zero-tail `FLUSH_CROSSED_DEADLINE_NOT_ADMITTED` timeout, and
    stops before cadence or durable-chain advancement. The outer timeout path
    fails closed if any pending admission survives.

Candidate 64's durable evidence shows that synchronous durable batch
publication—not ordinary monitoring itself—crossed the next cadence boundary
for the hung-command case. The 20-sample ordinary boundary exactly matches the
unchanged 500-millisecond cadence and ten-second deadline, prevents any full-
batch flush before the final predeadline sample, and makes the post-write
deadline decision explicit. The capacity fixture still proves two batches per
command and four batches total.

Review-time static reconciliation also corrected a stale security capacity
predicate so the security surface requires the ordinary ceiling, fixture
ceiling, combined maximum, exact one/two/global derived batch bounds, and the
same scenario-specific limits as the coordinator, broker, and tests. No
unrelated runtime behavior, selector inventory, command inventory, timing
policy, hard evidence ceiling, atomic-publication primitive, or historical
evidence was changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,100 | `A8F3856FAFF358BE4BE6D863CD94C128D47536F6B7476260732F5D0CB65D2341` |
| `tests/test_ir_s1_boundary_adversarial.py` | 431,650 | `2D45CC96CE46F9FA492ED0B91818D9E3A425933649911B39D98DF13EC59696CA` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 518,141 | `9B64D09A838DFD757F68F74FB952384DC3A36DD50563AE191CBE42072D35E5FD` |
| `src/mrie/doctor.py` | 87,343 | `9A496967064B380FF06E372C6D84761206FABD32665DAB34CC3E3FD052BCEBA1` |
| `tests/test_cli.py` | 12,896 | `FF8A526525A6BC164F8593F093224B72A6EBFF0184718823D4A29B91870C9127` |
| `tests/test_doctor.py` | 59,019 | `9819E12A647430EA7777470056BFA6E8A7E80A1BB5803B0CB5F989C6D713F331` |
| `tests/test_ir_s1_synthetic_gate.py` | 664,790 | `F7BA267C87D6F960CBA1FE896B93364BBC5DE8975250DEB1CF32A199BB026D9B` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`412824F5D3BC0B57F2583DBA713B5E1E4B823E00C3CEDB4C5B1E55F045E7BD5E`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 65 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 65 lifecycle:** `<GOVERNED_CANDIDATE_65_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 229,978 bytes
at SHA-256
`979EF1F35C49D5DCBAFC9B034B18207501C790615494B2DDC687E8252F30039E`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 230,024 bytes at
SHA-256
`8A8B6AB287766DC47850246874A93D626AEFE0EB35500FC7ABB5FDFCF12AE411`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 65 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 230,024 | `8A8B6AB287766DC47850246874A93D626AEFE0EB35500FC7ABB5FDFCF12AE411` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 230,048 | `96C18B71DAA75AF4565062E967A141874F2C193CFE22DCD6B9137E22B452A8DE` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 230,092 | `67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 230,075 | `DEF5058AF7CC5B4182FA45F5BB65BCD8A2B554451563549B95AE57FA1BB72871` |
| `EXECUTION_FAILED_RETIRED` | 230,074 | `46B880681EF6E7F8D627A87C9453B9D114CD888936190FC741472014906247CF` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 230,102 | `8A6D007C61D22C6C285F95F6C3C2EBECC1FDC7F889524C9490C2B0AC2494E61E` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 230,112 | `5D294730CC1A23FE8CC9F789A4473B0CCF7CB6EA8CAE5630BAA23C91DCB7A0BE` |

The helper requires Candidate 64's fixed failed outcome, Candidate 63's fixed
rejection, Candidate 62's fixed outcome, and every ordered historical anchor
through Candidate 41. It rejects the obsolete `Latest reviewed candidate`,
`Latest static-review outcome`, `Latest execution outcome`, and `Status date`
labels. `phase.current` remains exactly the result of this sole whole-document
lifecycle helper. Every terminal state closes the one attempt and is not
executable; failure or review rejection also requires retirement and
prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names
as keys and exact lines as values. It is 1,514 bytes at SHA-256
`BA1BFFBBBE06D3E13D186C00F9D93991CC5FBDDE296EAAEC9556310A3BDA5878`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_64_outcome_anchor`, `candidate_63_rejection_anchor`,
`candidate_62_outcome_anchor`, and every ordered fixed anchor through
`candidate_41_outcome_anchor`; then `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It has 34
keys and is 39,865 bytes at SHA-256
`F35FFEBA35F6A3F0B74DEC2FF8B3D05932EA56463855E72C3E4D3E8018C6BBD1`.

Additional exact source and registry fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 192,071 | `022878E250687AB1046F73B350A689D9A6EBDE783126DCAF89D6D47A607C7B02` |
| coordinator runtime-path reviewed prefix | 8,464 | `2BAB307F037F426D1B416822FB401A6EB4F4F9AB5467671045E5DE98E22E6B19` |
| deadline-policy regression source | 171,881 | `E126B24F725117A570E92FC9AAC9D1BA91745107616A45CE4471B655D354CC33` |
| ordinal-index helper source | 430 | `1401F1AA7AF8646E5C36E8B86103FB57B862858BE9E0F4FFB64FDBDE2DB2EB72` |
| governed five-chunk AST source corpus | 63,439 | `476662A0307208360BBDDC53F80C60FFB3F2524345DE57563D6DF528A235B8A7` |
| remaining eight-chunk AST source corpus | 158,154 | `4D768D229223F9C7BD3439BA0C17AF0617897FFC6133F33F1FA9F1FA0B3C0024` |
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

The exact governed embedded PowerShell-AST corpus is five chunks totaling
63,439 UTF-8 bytes with 31/31 predicates exact. The exact remaining source
corpus is eight chunks totaling 158,154 UTF-8 bytes with 24/24 predicates
exact. Ten fresh parser processes independently returned `EXACT` for the
deterministic auxiliary AST guard.

Failure schema v3 and terminal schema v8 remain exact. Every earlier
superseded record-contract digest and disposition is rejected. The exact
production command inventories remain 37 coordinator and 81 broker commands,
with no forbidden or unresolved command admitted by the static inventories.

## Preserved failure evidence

Candidate 65 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The boundary retains twelve exact disjoint identities:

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
| **Total** | **538** | **9,495** | **33,697,381** | — | — |

Candidate 62 remains 29 valid narrow terminals, 19 durable failure records,
and zero incomplete roots. Candidate 64 remains 30 valid narrow terminals, 18
durable failure records, and zero incomplete roots. All twelve aggregates are
historical evidence only; none grants Candidate 65 runtime approval.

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
83 broker and 66 coordinator clauses, and the bounded mutation inventories
remain 38, 47, and 109 members on their respective governed surfaces.

## Static verification performed

Preparation used only exact local byte reads, SHA-256 hashing, static text and
marker reconciliation, isolated standard-library Python AST parsing,
in-memory canonical JSON reconstruction, read-only Git inspection, and the
Windows PowerShell parser. The four PowerShell files each parsed with zero
errors. The five Python files parsed to AST successfully. All nine candidate
files remain UTF-8 without BOM, LF-only, and ordinary source files. Git
whitespace is clean.

Static reconciliation established all of the following without behavior:

- exact equality of candidate file, manifest, phase-template, lifecycle,
  semantic, source, AST-corpus, registry, selector, command, coverage,
  publication, path, capacity, and aggregate identities stated above;
- exact 19+1 capacity-fixture samples and ordinals `[1,1,2,2]`, one batch per
  command outside that fixture, and rejection of decreasing ordinal evidence;
- the final-adjacent zero-tail non-admission path, preserved durable sequence
  and hash, and outer residual-pending fail-closed check, including bounded
  negative mutations;
- every required fixed phase anchor exactly once, the active token exactly
  once, no forbidden dynamic label, exactly one pending lifecycle line, six
  absent alternative lifecycle lines, and exactly five Candidate 65 semantic
  lines; and
- the intended append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend,
child, Candidate 65 behavior, or embedded C# compiler ran during preparation.
No network, source, live raw/private, dependency, `M:`, elevation, real host-
security, later-checkpoint, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 65 preserves Candidate 46's staged atomic-publication correction;
Candidate 64's failures were unrelated to that publication race.

## Review and authority boundary

Candidate 65 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. The reviewer must reconcile the final
commit, parent, tree, all nine ordinary Git blobs and worktree bytes, compact
manifest, whole-document phase template and all seven substitutions,
lifecycle/semantic/source fingerprints, every bounded Candidate 65
correction, the review-time security-capacity correction, atomic publication,
strict retention, shared-writer removal, static inventories, all twelve
aggregates, Git whitespace, append-only timeline, residue, and a clean
checkout.

This freeze grants no acceptance and no execution authority. Tests, Doctor,
project scripts, gates, entry paths, harnesses, coordinator, broker, child,
candidate behavior, embedded compilation, network/source access, live raw or
private data, dependencies, `M:`, elevation, real host-security, later
checkpoints, and Tier 1 actions remain prohibited pending later exact review
and an explicit post-review user decision.
