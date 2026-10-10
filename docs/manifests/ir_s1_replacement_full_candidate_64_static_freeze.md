# IR-S1 Replacement Full Candidate 64 — Unexecuted Static Freeze

**Freeze date:** `2026-10-10`
**Preparation timestamp:** `2026-10-10T07:47:19-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `ab962efbe6f206299cc062f0decc8bb02ff805ab`
**Preparation-parent tree:** `8376c2a108639418547d5d66d1104fc92dd853a1`
**User authorization:** continue reversible project-local Phase 3 work until completion unless an irreversible or difficult-to-reverse action is required
**Context-bound scope:** record Candidate 63's exact rejection; correct only its canonical expanded-manifest digest and four-space runtime-path oracle defects; rotate and repin the governed lifecycle and every affected identity; preserve all eleven exact aggregates and every unrelated runtime invariant; and freeze Candidate 64 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 63 failed

Candidate 63 received a fresh independent GPT-5.6 Sol / Ultra read-only
exact-byte static review using three independent tracks plus root
reconciliation. The exact reviewed commit was
`ab962efbe6f206299cc062f0decc8bb02ff805ab`, its parent was
`f5ecf2b236bdb40d23cc18b6ca584ad15cb2c9d9`, its tree was
`8376c2a108639418547d5d66d1104fc92dd853a1`, and its exact 1,175-byte
ordered-manifest SHA-256 was
`FCE5E0E7127B4943608F2109349A2008B2DB5514B3D6C1F901D12263CA849EF0`.
The reconciled verdict was `REJECT / ONE_P1 / ONE_P2 / ZERO_P3`.

The P1 was a false expanded record-contract identity. Candidate 63 pinned the
10,847-byte insertion-order digest
`D87C470A265123E58DFAB2A14EAF4CFB0EC077B42D240C2018A6B6BDEDBC48BB`
around production serializers that canonically sort object keys. The exact
canonical bytes instead hash to
`2814BCDD2ADACD519EE0A1BC002D329CC697AFF51A116EF2AB4CF885A1ECE5C6`.
Both production preflights and the mandatory exact-contract regression would
therefore fail deterministically.

The P2 was four unintended spaces inside the raw expected literal used by the
decomposed runtime-path oracle. The expected value was 1,391 bytes while the
exact production slice was 1,387 bytes, so `guard.extracted_text` was false
even though the reviewed production prefix itself remained exact.

Candidate 63 is rejected, unexecuted, not accepted, and prohibited from
execution. Exact evidence is in
[`ir_s1_replacement_full_candidate_63_rejection.md`](ir_s1_replacement_full_candidate_63_rejection.md).

## Bounded Candidate 64 correction

Candidate 64 changes only the two reconciled Candidate 63 defect classes:

1. all ten stale expanded-manifest pins—one coordinator, one broker, two
   security, two adversarial, and four synthetic-gate occurrences—now use the
   exact canonical sorted-key digest
   `2814BCDD2ADACD519EE0A1BC002D329CC697AFF51A116EF2AB4CF885A1ECE5C6`;
2. the sole raw-literal closing delimiter in
   `_runtime_path_guard_contract_results()` is moved left by exactly four
   columns, removing only the unintended literal spaces.

The corrected runtime expected value and coordinator slice are byte-identical
at 1,387 bytes and SHA-256
`D64B6075D9FA6F7A50713B5562474CD32058301E3BCB8C96D20970E8FA67A71E`.
The 8,389-byte reviewed production prefix remains unchanged. No serializer,
record field, runtime guard, deadline, scenario, publication step, path bound,
or candidate behavior was otherwise changed.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 242,614 | `5F1A2C6BE24A7BC22A6B264C41FA72F5B2A1D61B15C0EF8A2C11DAA39CBEB594` |
| `scripts/ir_r1_no_egress_broker.ps1` | 432,463 | `747B00AA9EFABEAC14D699B36B0298A418F738947629FFA67EC950666B0BEF65` |
| `tests/test_ir_s1_boundary_adversarial.py` | 408,251 | `63593590F5276A88A924D55DA20F86A849F25B4C2AB392B5C4F863EE870834DB` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 498,293 | `F8977774C9820B9313AB49A189DBCB0B0DAAD62BDFC173953F8A404222710E49` |
| `src/mrie/doctor.py` | 82,614 | `F273721EDB8282D11C94DA8A16A7C39B67E7FC21353BDF76D4D50D23D222878B` |
| `tests/test_cli.py` | 12,896 | `77523D752D9969143B314BA62E5D08CE96EC5ED174C0D2D85D81ABE0713C17E6` |
| `tests/test_doctor.py` | 58,718 | `D3746533020C8DCB0853D71CC156AB2A3A3ABF7A3E7C8A13BAF8C71043CC76D4` |
| `tests/test_ir_s1_synthetic_gate.py` | 642,912 | `A57F6B1883760508C0F7887C85E1ED2376B30C029F6663D913FF8B06F7F67668` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 64 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 64 lifecycle:** `<GOVERNED_CANDIDATE_64_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire normalized document to be exactly 225,740 bytes
at SHA-256
`9C426B1C320D1A319901EEF1FEFC78972BD86D2718E6EBD837D93294F48C01EE`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 225,786 bytes at
SHA-256
`083DAF127DA4E196C5384766B9E3F8074B443BE5A4706A99FD66F7AF6FB394D0`.

All seven substitutions normalize byte-identically, contain one lifecycle
line, preserve exactly five Candidate 64 semantic lines, and have these exact
full-document identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 225,786 | `083DAF127DA4E196C5384766B9E3F8074B443BE5A4706A99FD66F7AF6FB394D0` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 225,810 | `EEFDF57A31914F581E4144A3664EA2DE522094319574196D1561E97C58071352` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 225,854 | `133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 225,837 | `38EDF25E2E620AD0FDD9297F796A416A4154A4451EB433E21102B897B4124078` |
| `EXECUTION_FAILED_RETIRED` | 225,836 | `152DC586413D25EA360BBDBACAEA3D141C7A3794011566546272785D0483DD38` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 225,864 | `67A001BC09795AF058AA39A2084F839B9BD30CDB4124AD970ED1764815637328` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 225,874 | `A6E6F0DF5E74851B5885B01C3F4C6C200935CD3BD4361333155965D5CD1622C0` |

The helper requires Candidate 63's fixed rejection, Candidate 62's fixed
outcome, and every ordered historical anchor through Candidate 41. It rejects
the obsolete `Latest reviewed candidate`, `Latest static-review outcome`,
`Latest execution outcome`, and `Status date` labels. `phase.current` remains
exactly the result of this sole whole-document lifecycle helper. Every terminal
state closes the one attempt and is not executable; failure or review rejection
also requires retirement and prohibits rerun.

## Exact lifecycle, semantic, and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names
as keys and exact lines as values. It is 1,514 bytes at SHA-256
`9B3CB87CA334166493DB677904E8AAD8D33D4696485C602703C49CF52C518EC5`.

The compact ordered semantic-contract JSON contains the five current-state
fields under keys `control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, and `offline_freeze_anchor`; then
`candidate_63_rejection_anchor`, `candidate_62_outcome_anchor`, and every
ordered fixed anchor through `candidate_41_outcome_anchor`; then
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256`. It has 33 keys and is 35,593 bytes at SHA-256
`B158923082062147AC01672E42F7B1A9C7183479103BC39531A0D0FA49FE0445`.

Additional exact source and registry fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| helper-extracted `Test-IrS1EntryContracts` source | 185,336 | `324C948325937C6D08360A709F3C2BCB4094DCC8606B420B4422B2AE705D4562` |
| coordinator runtime-path reviewed prefix | 8,389 | `1232CC39E1FE65F3C4D5587AC5628EE5B2ADC9C3B79E30BA80BE9FC917B3D699` |
| deadline-policy regression source | 158,706 | `58A8D0ACEB54F8001762721264E18163EEA7B0CA9C3229B3ADAE10FD77DA0554` |
| compact 41-record contract | 5,076 | `91275DF3B176324338F9D4CD6EA668C2474C411D3C6B8C4A87CB93315DA65770` |
| expanded record-contract manifest | 10,847 | `2814BCDD2ADACD519EE0A1BC002D329CC697AFF51A116EF2AB4CF885A1ECE5C6` |
| timeout-scenario registry | 276 | `28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052` |
| authorized-short fixture registry | 118 | `3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB` |
| transition-fixture registry | 135 | `268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55` |
| sorted 32-field command-timeout registry | 885 | `71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B` |
| sorted 18-field job-reconciliation registry | 514 | `7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498` |
| sorted 87-field terminal registry | 2,554 | `F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D` |

Failure schema v3 and terminal schema v8 remain exact. The insertion-order
expanded digest and every earlier superseded record-contract digest are
rejected. The exact production command inventories remain 37 coordinator and
81 broker commands, with no forbidden or unresolved command admitted by the
static inventories.

## Preserved failure evidence

Candidate 64 does not delete, rewrite, move, merge, or reinterpret any prior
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

Candidate 62 remains 29 valid narrow `PASS_SYNTHETIC` terminals, 19 durable
`FAIL_SYNTHETIC` records, and zero incomplete roots. All eleven aggregates
remain historical evidence only; none grants Candidate 64 runtime approval.

## Preserved publication and gate invariants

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
marker reconciliation, in-memory canonical JSON reconstruction, read-only Git
inspection, and the Windows PowerShell parser. The four PowerShell files each
parsed with zero errors. All nine candidate files remain UTF-8 without BOM,
LF-only, and ordinary source files. Git whitespace is clean.

Static reconciliation established all of the following without behavior:

- exactly ten active canonical expanded-manifest pins and zero stale
  insertion-order pins across the nine candidate files;
- exact equality of the 1,387-byte runtime expected and production slices;
- exact core, helper, deadline, lifecycle, semantic, template, substitution,
  registry, selector, command, coverage, publication, path, and aggregate
  identities stated above;
- every required fixed phase anchor exactly once, the active token exactly
  once, no forbidden dynamic label, exactly one pending lifecycle line, six
  absent alternative lifecycle lines, and exactly five Candidate 64 semantic
  lines; and
- the intended append-only governance scope with no project execution.

No project Python module, Ruff process, test, gate, Doctor command, project
script, entry path, contract harness, coordinator, broker, fake backend, child,
Candidate 64 behavior, or embedded C# compiler ran during preparation. No
network, source, live raw/private, dependency, `M:`, elevation, real host-
security, later-checkpoint, or Tier 1 action occurred.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 64 preserves Candidate 46's staged atomic-publication correction;
Candidate 63's two rejected static-contract defects were unrelated to that
publication race.

## Review and authority boundary

Candidate 64 is frozen only for fresh independent GPT-5.6 Sol / Ultra
read-only exact-byte static review. The reviewer must reconcile the final
commit, parent, tree, all nine ordinary Git blobs and worktree bytes, compact
manifest, whole-document phase template and all seven substitutions,
lifecycle/semantic/source fingerprints, both bounded corrections, atomic
publication, strict retention, shared-writer removal, static inventories,
all eleven aggregates, Git whitespace, append-only timeline, residue, and a
clean checkout.

This freeze grants no acceptance and no execution authority. Tests, Doctor,
project scripts, gates, entry paths, harnesses, coordinator, broker, child,
candidate behavior, embedded compilation, network/source access, live raw or
private data, dependencies, `M:`, elevation, real host-security, later
checkpoints, and Tier 1 actions remain prohibited pending later exact review
and an explicit post-review user decision.
