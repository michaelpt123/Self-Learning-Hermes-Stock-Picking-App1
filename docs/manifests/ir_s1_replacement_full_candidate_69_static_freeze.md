# IR-S1 Replacement Full Candidate 69 — Unexecuted Static Freeze

**Freeze date:** `2026-10-11`
**Preparation timestamp:** `2026-10-11T19:31:39-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `711d7bc3f7dcc7015c91bd5a3418ed91940ecc3e`
**Preparation-parent tree:** `30ed9d69fca72bbd0e5afcbcb8469f50c0f3c5f8`
**User authorization:** after Candidate 68's exact failed execution outcome was
recorded and the next reversible Tier 3 action was limited to a distinct
Candidate 69 correction, freeze, static verification, fresh review, and one
project-local evidence commit, the user stated exactly: `continue unless you
need me to switch effort levels`
**Context-bound scope:** the bounded Tier 3 Candidate 69 correction and static
freeze recorded by the Candidate 69 authorization line in
`docs/CURRENT_PHASE.md`
**Scope:** project-local test/oracle correction, exact evidence preservation,
parser-only verification, governance recording, fresh exact-byte review, and
one evidence commit only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 68 failed

Candidate 68 was independently approved, explicitly accepted, and separately
authorized before its sole exact command ran from authorization commit
`caa0efe97b81d84391bcbe291dce80e29a49c6ff`. The accepted candidate commit was
`7c797d0bb98a0d4287a14a9ab19764be40702b9f`, its parent was
`466fc9d92d1353706200c4bf609b981da3ff4e50`, its tree was
`bfdb9f51a5e52208f345c57af6592d8248d1d78c`, and its exact 1,175-byte
ordered-manifest SHA-256 was
`84DB3D3ABFFC4AB95B02725C7E35BADF9407D9BAE78CAF9A160D0CE98171F5FF`.

Initial security and the dependency check passed. The exact 68-selector focused
gate returned `66 passed / 2 failed` in 1,222.70 seconds, and the process exited
1 after 1,404.1 seconds. The outcome reconciles to
`ZERO_CONFIRMED_P1 / TWO_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`:

1. `broker_timeout_containment_guard_weakened` removed the terminal state but
   retained the preceding comma, producing parser-invalid PowerShell rather
   than the intended parse-valid semantic weakening; and
2. the checkpoint-preservation selector retained three Candidate 67-era exact
   Doctor-source fragments after Candidate 68 correctly admitted Candidate
   67's outcome.

Both failures are test/oracle defects. Neither establishes a production P1.
Candidate 68 is permanently
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`. It must not be rerun, worked around, substituted, or
invoked diagnostically.

## Bounded Candidate 69 correction

Candidate 69 changes only the two frozen Candidate 68 P2 test/oracle classes
and the static consistency needed to preserve Candidate 68's exact outcome:

1. the second timeout-containment mutant removes
   `MONITOR_OVERRUN_TERMINAL_ACCEPTED` together with the preceding comma, so
   the weakened source remains parse-valid and reaches the intended semantic
   diagnostic;
2. all three stale Doctor-source fragments now match the final Candidate 69
   phase-failure wording; and
3. Candidate 68's immutable 48-root aggregate is added to both executable-
   boundary static preservation sources, all combined totals advance to the
   exact sixteen-aggregate values, and the induced embedded preservation-
   fixture length is repinned to its exact 92,444 UTF-8 bytes. Its AST remains
   exactly equal to the current 92,397-byte adversarial fixture source.

The exact expected preservation fixture is 92,444 bytes at SHA-256
`1BFAEAEB68382CDB53204C8DE2A95123F323C3C5135AF0B7B4A068D44E78DA3C`.
The exact extracted adversarial fixture source is 92,397 bytes at SHA-256
`D674957E3FD3F1D81886F9408C3AE015C3492515301DAE9CD880AD9293A3A5DC`.
Their parsed function ASTs are equal.

No coordinator, broker, entry-path, publication, schema, timing, selector,
command-inventory, coverage, or production runtime semantic is changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 470,711 | `244FBDEB86CF7B49B777B1274A16770DC792767BA7B9696B2F0E28842E0CAA3B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 567,107 | `A3CC7A798A0333F1A07BBBF3A85651191DB438C4C1063DF1A2967A8A8707499C` |
| `src/mrie/doctor.py` | 92,305 | `60A1BD72CC26B66504EE085A088F25DF613983114765D2EC1A0FBFCD3D1136FF` |
| `tests/test_cli.py` | 12,896 | `7D8F9B4BC07106CBF2DA30B39FCDFEA044A6A76CD0BE6D2A7F5BC1D97FC9C97C` |
| `tests/test_doctor.py` | 60,180 | `47300ABA3BB9A288F0DEEB93D87CEAD54D75B09224DE4D8B47412254517B19D7` |
| `tests/test_ir_s1_synthetic_gate.py` | 711,661 | `083B82FB99B4D0374C029E7B46FF82EEEAF3BE291A75BB04C0613E99F6AD117F` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace or trailing newline. It is exactly 1,175 UTF-8
bytes at SHA-256
`E8D4DF23B9FF5B11D5D3B5506E33F3562D1DD855E7E7761E31928B11441FDB7D`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 69 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 69 lifecycle:** `<GOVERNED_CANDIDATE_69_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 237,672 bytes
at SHA-256
`B4E4A44447F267E6146140323BC4E03343F506F3DA717823122D07496FD5E8DE`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 237,740 bytes at
SHA-256
`468AA2935BCDBAA1484C3385A3235529FADC0BF6EF759EA80256819C0837F6E9`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 69 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 237,740 | `468AA2935BCDBAA1484C3385A3235529FADC0BF6EF759EA80256819C0837F6E9` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 237,764 | `7893BB39793E7DCCFEF83964ECD75D178D41ADDF53ACC0B559917F7BC13D8FB8` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 237,786 | `B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 237,769 | `AEDFDEC10499911C72F2CB49AF4C3544ECFC7D58C61793A3F3555D8E1849C7F7` |
| `EXECUTION_FAILED_RETIRED` | 237,768 | `B909DF1A87AEC081A5BB61D6931E5D2829765555D7E4DD2015DF602A5802D85A` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 237,796 | `CD33198A508AB5AFC97C3791B8347824BB4BE496AD7E0A3F6D6BD844537412A7` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 237,806 | `A82E8B8F28D27A8F94EC9EB473129CE8569DC34CC3D8CFD493C047E9B607CDCC` |

The helper requires Candidate 68's fixed failed outcome and every earlier
ordered historical anchor through Candidate 41. It rejects the obsolete
`Latest reviewed candidate`, `Latest static-review outcome`, `Latest execution
outcome`, and `Status date` labels. `phase.current` remains exactly the result
of this sole whole-document lifecycle helper. Every terminal state closes the
one attempt and is not executable; failure or review rejection also requires
retirement and prohibits rerun.

## Exact lifecycle, semantic, source, and registry fingerprints

The ordered lifecycle-anchor mapping is 1,558 compact UTF-8 JSON bytes at
SHA-256 `44C005DB299F0F3918465571324E9E68D01A4131FBACFC2CB2DBBB4751263C24`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_68_outcome_anchor`, every earlier ordered fixed outcome/rejection
anchor through Candidate 41, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It has 38
keys and is 44,225 UTF-8 bytes at SHA-256
`3C657CB242616422A87698A3B38362A6CD09598304CFF6F4F4DEABC3CF6E941F`.

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 196,575 | `A37D86456D32858217C3E65B7CEAD17092CB728EFED621483D81852172325F92` |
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

## Candidate 68 exact outcome identities

Candidate 68's acceptance commit is
`48e2df18e816dd656e26a90606fda3c3c0dc404e`; its authorization commit, parent,
and tree are respectively
`caa0efe97b81d84391bcbe291dce80e29a49c6ff`,
`48e2df18e816dd656e26a90606fda3c3c0dc404e`, and
`6a1288c6f97e6552ada54550aa5a02db348dd88c`.

Its normalized phase template was 236,453 bytes at SHA-256
`CD5B7C25983E396C9404BCBB1FAA6074D810F16DD1D855CC376864197CDA2B78`;
its authorized phase document was 236,567 bytes at SHA-256
`9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA`;
and its terminal phase document was 236,549 bytes at SHA-256
`9334D72F5138D0F9A9096A90F462B811476CBF41549156101E84387452E3BCC5`.

Its 48 sorted state-root names form an exact 4,800-byte compact array at
SHA-256 `A2AA825EE1040E4C81DBD998ECC0EFDC6EDB753115C6065420513AA6169C1E1F`.
Its 1,360-file recursive compact manifest is 301,105 bytes at SHA-256
`71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8`.
Forty-seven governing-identity records use manifest SHA-256
`CDFA3FD4E790667C4403CA109BAD35C8DF889803BF16A6AEB153B5772B56F844`;
the identity-mismatch fixture intentionally uses an all-zero digest.

Exactly 40 roots contain valid narrow terminals, eight contain expected
containment failures, zero are incomplete, 36 have output manifests, and four
intentional parent-loss roots do not. Candidate 69 creates no new aggregate.

## Preserved failure evidence

Candidate 69 retains sixteen exact disjoint historical aggregates:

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
| **Total** | **730** | **14,919** | **53,227,262** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates. No aggregate grants
Candidate 69 acceptance or execution authority.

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
- the timeout-containment replacement removes the terminal state and its
  preceding comma together while preserving the intended diagnostic;
- all three Doctor exact-source fragments match the final Candidate 69
  phase-failure wording;
- exact 92,444-byte expected preservation fixture, exact 92,397-byte actual
  fixture, and AST equality with the full structural predicate retained;
- every required fixed phase anchor exactly once, active token exactly once,
  no forbidden dynamic label, exactly one pending lifecycle line, six absent
  alternative lifecycle lines, and exactly five Candidate 69 semantic lines;
  and
- append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend, child,
Candidate 69 behavior, Candidate 68 behavior, or embedded C# compiler ran
during preparation. No network, source, live raw/private, dependency, `M:`,
elevation, real host-security, later-checkpoint, irreversible, or Tier 1 action
occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers permitted
the live writer. A trusted interleaving could therefore observe an empty,
prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 69 preserves Candidate 46's staged atomic-publication correction;
Candidate 68's failures were static test/oracle failures unrelated to that
publication race.

## Review and authority boundary

Candidate 69 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. Three fresh independent review tracks plus
root reconciliation must verify the final commit, parent, tree, all nine
ordinary Git blobs and worktree bytes, compact manifest, whole-document phase
template and all seven substitutions, lifecycle/semantic/source/registry
fingerprints, both bounded Candidate 69 P2 corrections and induced fixture
repin, Candidate 68's exact historical outcome, all sixteen aggregates,
atomic publication, strict retention, shared-writer removal, path bounds,
selector and command inventories, full branch-enabled 90-percent coverage
without omissions, Git whitespace, append-only timeline, residue, and a clean
checkout.

This freeze grants no acceptance and no execution authority. After an
independent approval, the exact Candidate 69 commit and exact ordered-manifest
SHA-256 must be presented for a fresh explicit user acceptance. Acceptance
alone does not authorize execution. After a bounded acceptance record is
verified and committed, a separate exact one-attempt offline execution
decision is required.

Tests, Doctor, project scripts, gates, entry paths, harnesses, coordinator,
broker, child, candidate behavior, embedded compilation, network/source
access, live raw/private data, dependencies, `M:`, elevation, real
host-security, later checkpoints, irreversible actions, and Tier 1 actions
remain prohibited unless separately authorized.
