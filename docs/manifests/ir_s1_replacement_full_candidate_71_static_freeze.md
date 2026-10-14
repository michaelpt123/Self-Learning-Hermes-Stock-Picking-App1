# IR-S1 Replacement Full Candidate 71 — Unexecuted Static Freeze

**Freeze date:** `2026-10-14`
**Preparation timestamp:** `2026-10-14T07:23:40-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `e84cfb48b41785d53146e95f1692cd28e99a613a`
**Preparation-parent tree:** `c5397bb0f5ba72f8bd7f5d71cbd54838ba8cc64f`
**User authorization:** after Candidate 70's exact failed execution outcome was
recorded and the next reversible Tier 3 action was limited to a distinct
Candidate 71 aggregate admission, five-token accumulator rename, exact freeze,
static/parser-only verification, fresh independent review, governance
recording, and one project-local commit, the user stated exactly: `continue
straight thru. You have my explicit authorization to just keep going. We don't
need to keep wasting time by you sitting there waiting for me to simply say
continue`
**Context-bound scope:** the bounded Tier 3 Candidate 71 correction and static
freeze recorded by the Candidate 71 authorization line in
`docs/CURRENT_PHASE.md`
**Scope:** project-local production correction, exact evidence preservation,
static/parser-only verification, governance recording, fresh exact-byte
review, and one evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 70 failed

Candidate 70 was independently approved, explicitly accepted, and separately
authorized before its sole exact command ran from authorization commit
`f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc`. The accepted candidate commit was
`44ce617541b44f236fc9afb5348170d961de4aa0`, its parent was
`449f089e213af48c6309306d589bababd81cbb69`, its tree was
`465519322fef5ee4bc382d475492ad11889bb19e`, and its exact 1,175-byte
ordered-manifest SHA-256 was
`B7498C646B1D63150C081CC55C4BB846964EDFB5FC3C392EDEF60D25024C9308`.

Initial security and the dependency check passed. The exact 68-selector
focused gate returned `68 passed` in 1,254.43 seconds. Mandatory post-focused
security then failed in `Test-IrS1CleanState`, and the process exited 1 after
approximately 1,514.5 seconds. The outcome reconciles to
`ONE_CONFIRMED_P1 / ZERO_P2 / ZERO_P3_OBSERVED /
DOWNSTREAM_DATA_INSUFFICIENT`.

The confirmed P1 is a production mandatory-gate defect. PowerShell variable
names are case-insensitive, so the intended lowercase `$matches` array was the
same variable as automatic `$Matches`. A successful `-cmatch` replaced the
array with a hashtable, and `$matches += $contract` then threw
`AddHashTableToNonHashTable`. Every downstream complete-gate stage is
`NOT_STARTED / DATA_INSUFFICIENT`.

Candidate 70 is permanently `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. It must not be rerun,
worked around, substituted, or invoked diagnostically.

## Bounded Candidate 71 correction

Candidate 71 makes exactly one production semantic correction and the static
consistency changes required to preserve Candidate 70's exact outcome:

1. exactly five colliding lowercase `$matches` accumulator tokens across four
   lines in `Test-IrS1CleanState` are renamed to `$contractMatches`;
2. the surrounding `-cmatch`, exact-one, and schema-comparison semantics are
   unchanged, and the two legitimate automatic `$Matches[1]` reads remain
   unchanged;
3. Candidate 70's immutable 48-root aggregate is admitted and independently
   verified in the production security validator, the autouse preservation
   fixture, and its embedded AST-equal mirror;
4. all combined totals advance to the exact eighteen-aggregate values; and
5. the three whole-source schema-count oracles advance to the source-derived
   12 quoted failure schema v3 roles, 11 quoted broker diagnostic schema v2
   roles, and nine quoted rehearsal terminal schema v8 roles without removing,
   weakening, consolidating, or omitting any governed role.

The structural regression binds the complete accumulator block and requires
exactly five `$contractMatches` tokens. Five independent mutations back to the
colliding name are rejected while the legitimate automatic variable and the
unrelated broker-local variable remain permitted.

The exact expected embedded preservation fixture is 109,154 bytes at SHA-256
`5BB706915FBFF5087DC9C6A955739D273E3F4890791D2D4DFEE6DCBF3EB00FF8`.
The exact extracted undecorated adversarial fixture source is 109,107 bytes at
SHA-256
`800CF9AF5351E6DD52BE3F2F835DE1EAC8F4BC18D595A8924EB112DA2EF6D263`.
Their parsed function ASTs are equal.

No broker, coordinator, entry-path, publication, record schema, timing,
selector, command-inventory, coverage, or unrelated production runtime
semantic is changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 487,421 | `6DC65D00E2B624C650B47630856A80CD3F9B5E4EB71A997F31805C0B204F7B07` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 589,553 | `EA8869A9C8482A36EF35F437F21AED98F8AC091257E0A957310EFF11D5C56B33` |
| `src/mrie/doctor.py` | 99,062 | `D2E7A510943367E20AE9DB34A5BEF39A09F0F0F22FD25222A4D7A52FA659F6D8` |
| `tests/test_cli.py` | 12,896 | `AE30B5254EFF5EA2E7706D5CE11D0EE831B7F44F5EDC521FB9A8F8BDA80E3055` |
| `tests/test_doctor.py` | 60,672 | `E913B9F6CA00E1D9E2276C9ADB83EB6C3C29C73EDDFA0750814DB6161DAB5D12` |
| `tests/test_ir_s1_synthetic_gate.py` | 734,346 | `D4A2FF540FB25E2DB6B0F776FF1EDD91DAB16BFD6312F37B721666A72367FF97` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace or trailing newline. It is exactly 1,175
UTF-8 bytes at SHA-256
`8602A44105D927FCF9C6FC2DB65D2FC8DC41B6007D06922C97367C8FC6698463`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 71 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 71 lifecycle:** `<GOVERNED_CANDIDATE_71_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 243,683 bytes
at SHA-256
`99995870CB0A0C237F48F7CC9E9E8BC5C4CAC0ED336AE5097E209D09782291A1`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 243,751 bytes at
SHA-256
`D50277B18387F0E5641572B3D4CE16FAE23758ED8620B19BB5286B0DEF547A67`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 71 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 243,751 | `D50277B18387F0E5641572B3D4CE16FAE23758ED8620B19BB5286B0DEF547A67` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 243,775 | `DBBF4EE1DE1F111AA572EF1A47AEB3E867819A0E49F30749777361CBD31BCD8E` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 243,797 | `0133E013D6D995865AA3E60C03EC27E79DA106194C1E0AB98F420D9F52C50169` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 243,780 | `C274558F4F37178076CB3C00BB455BD8BFB85E91352087F50E72E96D792FBC0B` |
| `EXECUTION_FAILED_RETIRED` | 243,779 | `F522FEC86895D0A8C6EC712A281D0C4E0B6958056157D9F7A47BD0B4C8743077` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 243,807 | `BA03E0CD145FF7F5A6C0CA6082919AE142331DDC015DBA997CED2844CE041322` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 243,817 | `4C31E03E2EEE682A0048AACB356B68E849B8EF1639E0E0DC85CD541E35281405` |

The helper requires Candidate 70's fixed failed outcome and every earlier
ordered historical anchor through Candidate 41. It rejects the obsolete
`Latest reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels. `phase.current` remains exactly the result
of this sole whole-document lifecycle helper. Every terminal state closes the
one attempt and is not executable; failure or review rejection also requires
retirement and prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is 1,558 compact UTF-8 JSON bytes at
SHA-256 `267335375EB566FEF4873A567EFB7F5133561506D5C7B5B32437BE16A4CFB962`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_70_outcome_anchor`, every earlier ordered fixed outcome/rejection
anchor through Candidate 41, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It has 40
keys and is 50,300 UTF-8 bytes at SHA-256
`FCE28E2D3BF2A76173EE945E039A389500A4C91ED137BE8A8FFBD89984B9BAC7`.

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 196,575 | `511998E1DE07AEE81EF9A3C653DF77110D6B4699A67FD7EB68789F81CBC4409C` |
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

Failure schema v3, diagnostic schema v2, and terminal schema v8 remain exact.
Every superseded record-contract digest and disposition remains rejected. The
production command inventories remain exactly 37 coordinator and 81 broker
commands, with no forbidden or unresolved command admitted.

## Candidate 70 exact outcome identities

Candidate 70's acceptance commit is
`9c16e538ca1eeb5df63f646a49a5d65dff477d16`; its authorization commit,
parent, and tree are respectively
`f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc`,
`9c16e538ca1eeb5df63f646a49a5d65dff477d16`, and
`33ebeace85437961316126c188c112f77a974039`.

Its normalized phase template was 240,649 bytes at SHA-256
`940E5A534B91A197E1D5B6E2F450700819B689469D290FCAA29A7707DF02E0E5`;
its authorized phase document was 240,763 bytes at SHA-256
`B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850`;
and its terminal phase document was 240,745 bytes at SHA-256
`B37F87CD44E113CEDF8188CD087DA76079A115326B6C0A5253EF0D554E893AF9`.

The immutable outcome record was committed at
`e84cfb48b41785d53146e95f1692cd28e99a613a`; it is exactly 22,556 bytes at
SHA-256 `0FF353DB06FEDC0E5C69717EAA4566E6651323C0CA805957B9FD35CAFFAA4682`.

Candidate 70's 48 sorted state-root names form an exact 4,800-byte compact
array at SHA-256
`353B1B5B7BF673789E5E16B771EFFE2C147EB47044D4B70EA607FB4B90E7E7C1`.
Its 1,361-file recursive compact manifest is 301,341 bytes at SHA-256
`B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8`.

Exactly 40 roots contain valid narrow terminals, eight contain expected
containment failures, zero are incomplete, 36 have output manifests, and four
intentional parent-loss roots do not. Candidate 71 creates no new aggregate.
All 48 persisted scenario-local cleanup attestations report zero active
processes. No separate final live host-process query ran, so the host-wide
process count remains `DATA_INSUFFICIENT`.

The recorded acceptance-audit incident remains an unauthorized historical
fact. Its unknown outside-root path, Windows-runtime identity, and deletion
state remain `DATA_INSUFFICIENT`. Candidate 71 preparation did not discover,
query, verify, clean, retry, or otherwise contact that path.

## Preserved failure evidence

Candidate 71 retains eighteen exact disjoint historical aggregates:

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
| Candidate 68 | 48 | 1,360 | 4,908,070 | 301,105 | `71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8` |
| Candidate 69 | 48 | 1,361 | 4,909,751 | 301,341 | `F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC` |
| Candidate 70 | 48 | 1,361 | 4,909,780 | 301,341 | `B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8` |
| **Total** | **826** | **17,641** | **63,046,793** | — | — |

Every aggregate was independently reconstructed from current project-local
ordinary-file bytes during Candidate 71 preparation and matched its frozen
root count, file count, byte count, manifest byte count, and manifest digest.
None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates. No aggregate grants
Candidate 71 acceptance or execution authority.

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
and 48 coordinator members; behavioral inventories remain 38 entry,
47 coordinator-atomic, and 111 broker-timing members.

## Static verification performed

Preparation used only exact project-local byte reads, SHA-256 hashing, static
text and marker reconciliation, isolated standard-library Python AST parsing,
in-memory canonical JSON reconstruction, read-only Git inspection, and the
Windows PowerShell parser.

Final static verification established:

- all four PowerShell files parsed with zero errors;
- all five Python files parsed to AST successfully without importing MRIE;
- all nine candidate files are ordinary UTF-8 files without BOM, LF-only,
  and final-newline terminated;
- Git whitespace is clean;
- exact equality of all candidate-file, ordered-manifest, normalized phase,
  lifecycle-substitution, semantic, source, registry, selector, command,
  coverage, publication, path, capacity, and aggregate identities stated
  above;
- Candidate 70's exact aggregate is admitted by candidate number, authorized
  phase identity, aggregate identity, outcomes, totals, routing, and negative
  branch-removal assertions in all three established preservation surfaces;
- all eighteen retained aggregates independently rehash exactly to 826 roots,
  17,641 files, and 63,046,793 evidence bytes;
- exact source-derived schema counts 12 / 11 / 9 with every governed role
  retained;
- exact 109,154-byte expected preservation fixture, exact 109,107-byte actual
  undecorated fixture, and AST equality with the full structural predicate
  retained;
- exact five-token `$contractMatches` correction, five independent regression
  mutations, and preservation of legitimate automatic `$Matches[1]` uses;
- every required fixed phase anchor exactly once, active token exactly once,
  no forbidden dynamic label, exactly one pending lifecycle line, six absent
  alternative lifecycle lines, and exactly five Candidate 71 semantic lines;
  and
- append-only governance scope with no project execution.

A fresh read-only audit also invoked the locked project-local Ruff 0.16.4
binary with `check --no-cache` and `format --check` against the five Python
candidate files. It made no write and ran no test, gate, Doctor, project
script, or MRIE import. It found two pre-existing `SIM300` assertions in
`tests/test_ir_s1_boundary_adversarial.py` and confirmed that
`src/mrie/doctor.py`, `tests/test_doctor.py`,
`tests/test_ir_s1_boundary_adversarial.py`, and
`tests/test_ir_s1_synthetic_gate.py` already failed the formatter at the
preparation parent. Those are known complete-gate blockers. Candidate 71 must
not be approved while either class remains; resolving them would be a
materially expanded correction outside this freeze's exact authorization.

No project Python module, test, gate, Doctor command, project script, entry
path, contract harness, coordinator, broker, fake backend, child, Candidate 71
behavior, Candidate 70 behavior, or embedded C# compiler ran during
preparation. No network, source, live raw/private, dependency, `M:`, elevation,
real host-security, host-process, outside-root incident-path, later-checkpoint,
irreversible, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers permitted
the live writer. A trusted interleaving could therefore observe an empty,
prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 71 preserves Candidate 46's staged atomic-publication correction;
Candidate 70's failure was the distinct mandatory clean-state accumulator
collision described above.

## Review and authority boundary

Candidate 71 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. Three fresh independent review tracks plus
root reconciliation must verify the final commit, parent, tree, all nine
ordinary Git blobs and worktree bytes, compact manifest, whole-document phase
template and all seven substitutions, lifecycle/semantic/source/registry
fingerprints, the bounded five-token production correction and structural
regression, Candidate 70's exact historical outcome and eighteenth-aggregate
admission, all eighteen aggregates, atomic publication, strict retention,
shared-writer removal, path bounds, selector and command inventories, full
branch-enabled 90-percent coverage without omissions, Git whitespace,
append-only timeline, residue, and a clean checkout.

This freeze grants no acceptance and no execution authority. After an
independent approval, the exact Candidate 71 commit and exact ordered-manifest
SHA-256 must be presented for a fresh explicit user acceptance. Acceptance
alone does not authorize execution. After a bounded acceptance record is
verified and committed, a separate exact one-attempt offline execution
decision is required.

Tests, Doctor, project scripts, gates, entry paths, harnesses, coordinator,
broker, child, candidate behavior, embedded compilation, network/source
access, live raw/private data, dependencies, `M:`, elevation, real
host-security, host-process or outside-root incident-path queries, later
checkpoints, irreversible actions, and Tier 1 actions remain prohibited unless
separately authorized.
