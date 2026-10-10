# IR-S1 Replacement Full Candidate 66 — Unexecuted Static Freeze

**Freeze date:** `2026-10-10`
**Preparation timestamp:** `2026-10-10T18:26:28-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `6070d442e28868a4a2b01f1b6b89c65f44e290c6`
**Preparation-parent tree:** `cf70dd0383e9fcda7b40c76d01c5c2c505178104`
**User authorization:** after one exact Tier 3 Candidate 66 bounded correction,
freeze, static verification, fresh review, and commit action was stated against
that clean parent, the user stated exactly: `continue`
**Context-bound scope:** the bounded Tier 3 Candidate 66 correction and static
freeze recorded by the Candidate 66 authorization line in `docs/CURRENT_PHASE.md`
**Scope:** project-local static correction, exact evidence preservation,
parser-only verification, governance recording, fresh exact-byte review, and
one evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 65 failed

Candidate 65 was independently approved and explicitly accepted before its
one separately authorized command ran from clean authorization commit
`0c9ca6cc728ca4b045f03d0404f4666d4c7c81ec`. The accepted candidate commit was
`52c761a5ab67256c1a3a9882ced3e49cd155f059`, its exact ordered-manifest
SHA-256 was
`412824F5D3BC0B57F2583DBA713B5E1E4B823E00C3CEDB4C5B1E55F045E7BD5E`,
and its one-attempt authority is now exercised and closed.

The sole exact command passed initial security and dependency checks, then the
68-selector focused gate returned `61 passed / 7 failed` in 1,051.07 seconds.
The process exited 1 after 1,218.2 seconds and every downstream stage was
skipped. The seven failures reconcile exactly to two P1 and two P2 classes:

1. four timeout-family scenarios reached the command-completion handoff before
   any batch-staging path initialized `$script:pendingBatchAdmission`, so
   strict-mode access collapsed into a generic bounded broker failure;
2. `child_identity_replay` attempted to open an already-exited replayed child
   before the intended retained-identity rejection and inherited the prior
   command's `COMMAND_COMPLETION_HANDOFF` stage;
3. the behavioral mutation retained the obsolete standalone
   `elseif ($activeProcesses -eq 0)` target after Candidate 65 introduced
   completed-child precedence; and
4. the exact AST Store inventory omitted the intended
   `command_sample_counts[command_ordinal]` write.

The failed attempt created Candidate 65's distinct exact 48-root / 1,345-file
/ 4,826,860-byte aggregate. Its 297,613-byte recursive compact manifest has
SHA-256
`CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D`.
Exactly 36 roots have valid narrow terminals, 12 have durable failure records,
zero are incomplete, 32 have output manifests, and four intentional
parent-loss roots do not. Seven failure roots are expected bounded-containment
evidence. Candidate 65 is permanently retired and must not be rerun, worked
around, substituted, or invoked diagnostically. Exact evidence is in
[`ir_s1_replacement_full_candidate_65_execution_outcome.md`](ir_s1_replacement_full_candidate_65_execution_outcome.md).

## Bounded Candidate 66 correction

Candidate 66 addresses only those four reconciled findings and the static
consistency needed to bind them:

1. `$script:pendingBatchAdmission` is initialized to `$null` in the global
   broker state before any timeout handoff can read it. The production source
   has exactly four governed null assignments, preserving the existing clear
   points without adding a per-command reset that could hide residual state;
2. the first statement inside each command iteration resets
   `$script:brokerStage` to `ORCHESTRATE_REHEARSAL`, before readiness waiting or
   child binding;
3. `Get-RetainedCommandBinding` rejects an exact retained process ID, creation
   FILETIME, and image-path tuple before `OpenBoundChild`. The existing
   post-open creation-time/image/job/cardinality comparison remains as the
   substitution-race barrier, and both rejection paths use one canonical
   stale/replayed/substituted message literal through two variable throws;
4. the behavioral counterfactual now mutates the complete current branch
   `elseif ($commandCompleteObserved -or $activeProcesses -eq 0)` and rejects
   the obsolete standalone form; and
5. the exact subscript Store inventory now includes
   `command_sample_counts[command_ordinal]` after the existing command-batch
   count write.

Production security, the direct adversarial module, the embedded adversarial
source, ordering and occurrence-count checks, and four bounded negative
mutations bind the correction. The mutations remove pending-state
initialization, corrupt the per-command stage reset, weaken creation-time
matching, or move native process open before replay rejection; each must fail
the static contract predicate. No selector, schema, evidence record, timing
policy, hard evidence ceiling, command inventory, publication primitive, or
historical evidence byte was changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,723 | `528B15AD78F1463DEC8932EBDCACDE7DFFF3F9C021071C0ED6435C18517A4D06` |
| `tests/test_ir_s1_boundary_adversarial.py` | 443,685 | `2048AA371CCDE954B6BA1A5B97056BFC15B871356413509307FF592CB65C9562` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 531,619 | `D35AD2B77910E175CD1AD8D059E84C917ECCC8A4880AA7215BCC741563380669` |
| `src/mrie/doctor.py` | 86,706 | `E9F80BDBB9E4954A4596D1497D205E576B53D3AAC6C7F581194E47027856E50F` |
| `tests/test_cli.py` | 12,896 | `E754B19A7712AD826F91A1630041BB7384991C53D7E770E3A70E358389AC1AAC` |
| `tests/test_doctor.py` | 59,354 | `6ADF60948F36548D280E6848C5FC9DC6530F6AC1B6761F8C4C493533F801FAFE` |
| `tests/test_ir_s1_synthetic_gate.py` | 679,084 | `ADD0D235CFA0703336C4EE230596A75BA2FC5768D9029E60E7CF258ADEDF67DC` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`D6832B8A083D22218A9BFBC7CD95B2EA133EA993E12B21BF5BE316F53D8B29CD`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 66 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 66 lifecycle:** `<GOVERNED_CANDIDATE_66_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 231,517 bytes
at SHA-256
`CA2792A16A2EDA5DD345E02C14375D71919CB11CC6AD7445748256C56542D010`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 231,563 bytes at
SHA-256
`2B3969ECABD3797D1F382061F363A3CB96283684E9391163051260A84D78E5D5`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 66 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 231,563 | `2B3969ECABD3797D1F382061F363A3CB96283684E9391163051260A84D78E5D5` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 231,587 | `A71C0A789D737A2C890D289A626D67435221A3F24FD6C2930C1FEE418F7F0BD4` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 231,631 | `F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 231,614 | `97669ACE3757E451A14C0C34EBAE709FE0B8433269320E918A7BBB34D440DFF4` |
| `EXECUTION_FAILED_RETIRED` | 231,613 | `FE5E988000A7200235B696EB117FDA190DCF87931C9528768A5D7FE3C583CAE0` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 231,641 | `2532732B3BD8A85756CB6B0D542E029B9E8901F0FC9A91755092DD5C8D09479B` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 231,651 | `76D9E780F5E5B97F0362499FB3876F6701B014A5BBE9CC1BBD35A215D00A41A1` |

The helper requires Candidate 65's and Candidate 64's fixed failed outcomes,
Candidate 63's fixed rejection, Candidate 62's fixed outcome, and every
ordered historical anchor through Candidate 41. It rejects the obsolete
`Latest reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels. `phase.current` remains exactly the result
of this sole whole-document lifecycle helper. Every terminal state closes the
one attempt and is not executable; failure or review rejection also requires
retirement and prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names
as keys and exact lines as values. It is 1,514 bytes at SHA-256
`C305E8EB9A1D1A074DB6AFCB50C940CDF1BB5875A61239F7C602780206B2C941`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_65_outcome_anchor`, `candidate_64_outcome_anchor`,
`candidate_63_rejection_anchor`, `candidate_62_outcome_anchor`, and every
ordered fixed anchor through `candidate_41_outcome_anchor`; then
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It has 35 keys and is 39,185 bytes at SHA-256
`56BF13062CF3E313F3C3743FE3FF7E80408801C7B8E75B38E1B3C0D0856292A1`.

Additional exact source and registry fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 194,696 | `5C03972E69967A00F82451DB519AEA6F6542B1C6F24CADE0CC799CD0656659B6` |
| coordinator runtime-path reviewed prefix | 8,464 | `2BAB307F037F426D1B416822FB401A6EB4F4F9AB5467671045E5DE98E22E6B19` |
| deadline-policy regression source | 175,875 | `A1862D80A7DD7182C2B36502D801FDE5277108BBB8C2F39BF40517F4DAFD7918` |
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

The exact governed embedded PowerShell-AST corpus is five chunks totaling
63,439 UTF-8 bytes with 31/31 predicates exact. The exact remaining source
corpus is eight chunks totaling 162,148 UTF-8 bytes with 24/24 predicates
exact. Failure schema v3 and terminal schema v8 remain exact. Every earlier
superseded record-contract digest and disposition is rejected. The exact
production command inventories remain 37 coordinator and 81 broker commands,
with no forbidden or unresolved command admitted by the static inventories.

## Preserved failure evidence

Candidate 66 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The boundary retains thirteen exact disjoint identities:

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
| **Total** | **586** | **10,840** | **38,524,241** | — | — |

Candidate 62 remains 29 valid narrow terminals, 19 durable failure records,
and zero incomplete roots. Candidate 64 remains 30 valid narrow terminals, 18
durable failure records, and zero incomplete roots. Candidate 65 remains 36
valid narrow terminals, 12 durable failure records, and zero incomplete roots;
32 terminal roots contain output manifests and four intentional parent-loss
roots do not. All thirteen aggregates are historical evidence only; none
grants Candidate 66 runtime approval.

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
files are UTF-8 without BOM, LF-only, and ordinary source files. Git
whitespace is clean.

Static reconciliation established all of the following without behavior:

- exact equality of candidate file, manifest, phase-template, lifecycle,
  semantic, source, AST-corpus, registry, selector, command, coverage,
  publication, path, capacity, and aggregate identities stated above;
- exactly one global pending-admission initialization context, four governed
  pending null assignments, two orchestration-stage assignments, one exact
  per-command reset, one pre-open replay guard, one post-open race check, one
  canonical message literal, and two throws through its variable;
- four bounded negative mutations rejected by each redundant static mirror;
- the six-item AST subscript Store order and current completed-child branch
  mutation target, with their stale forms absent;
- every required fixed phase anchor exactly once, the active token exactly
  once, no forbidden dynamic label, exactly one pending lifecycle line, six
  absent alternative lifecycle lines, and exactly five Candidate 66 semantic
  lines; and
- the intended append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend,
child, Candidate 66 behavior, or embedded C# compiler ran during preparation.
No network, source, live raw/private, dependency, `M:`, elevation, real host-
security, later-checkpoint, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 66 preserves Candidate 46's staged atomic-publication correction;
Candidate 65's failures were unrelated to that publication race.

## Review and authority boundary

Candidate 66 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. The reviewer must reconcile the final
commit, parent, tree, all nine ordinary Git blobs and worktree bytes, compact
manifest, whole-document phase template and all seven substitutions,
lifecycle/semantic/source fingerprints, every bounded Candidate 66
correction, atomic publication, strict retention, shared-writer removal,
static inventories, all thirteen aggregates, Git whitespace, append-only
timeline, residue, and a clean checkout.

This freeze grants no acceptance and no execution authority. Tests, Doctor,
project scripts, gates, entry paths, harnesses, coordinator, broker, child,
candidate behavior, embedded compilation, network/source access, live raw or
private data, dependencies, `M:`, elevation, real host-security, later
checkpoints, and Tier 1 actions remain prohibited pending later exact review
and an explicit post-review user decision.
