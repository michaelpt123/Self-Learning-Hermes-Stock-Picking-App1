# IR-S1 Replacement Full Candidate 60 — Unexecuted Static Freeze

**Freeze date:** `2026-10-05`
**Preparation timestamp:** `2026-10-05T09:49:56-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `da4fc64fcc474f7ba3dd49cdfc1423805a083c6b`
**Preparation-parent tree:** `aad99e1579152f38d37998f5e88dc08925b04e90`
**User authorization:** continue reversible project-local Phase 3 work until completion unless an irreversible or difficult-to-reverse action is required
**Context-bound scope:** preserve Candidate 59's failed outcome and ninth exact evidence aggregate; correct only its five reconciled P1 classes; rotate and repin the governed lifecycle and every affected exact identity; and freeze Candidate 60 without executing it
**Scope:** bounded Tier 3 static correction and evidence preservation only
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE / NO_EMBEDDED_CSHARP_COMPILATION`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 59 failed

Candidate 59's exact separately authorized command ran once from authorization
commit `788d8b72129cf41b7f854b762b522d050855aacb` and exited 1 after
788.3 seconds. Initial security and the dependency check passed. The exact
68-selector focused gate returned 26 passed and 42 failed in 661.22 seconds,
and the command stopped before every later stage.

The attempt produced a distinct 49-root / 1,185-file / 4,242,876-byte
aggregate. Its exact 262,030-byte recursive compact manifest has SHA-256
`6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D`.
Exactly 45 roots contain bounded failure records; four narrow roots contain
valid `PASS_SYNTHETIC` terminals. No ordinary success scenario completed a
rehearsal-output manifest.

The failures reconcile exactly to five P1 classes:

1. Post-resume continuous monitoring incorrectly required the Job Object's
   active process-tree count to equal one. Exact-one is required while the
   primary child is suspended, but after resume any positive contained count
   is valid; zero means exit.
2. Retained child identity revalidation always queried the process image after
   exit. Windows preserved the handle and creation identity, but the image
   query could fail with Win32 error 31 and mask valid completion or cleanup.
3. The `command_descriptor_mutation` fixture cloned an ordered dictionary
   through `PSObject.Properties`, producing null copied values and failing
   before the governed descriptor mismatch.
4. The mandatory strict-UTF8 source inventory froze three occurrences while
   six legitimate `$utf8.GetBytes` contexts existed.
5. The retained-inventory negative counterfactual admitted a parser-valid
   multiline fresh enumeration because its detector required one contiguous
   spelling.

Candidate 59 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one attempt is exercised and
closed. Exact evidence is in
[`ir_s1_replacement_full_candidate_59_execution_outcome.md`](ir_s1_replacement_full_candidate_59_execution_outcome.md).

## Bounded Candidate 60 correction

Candidate 60 makes only the following runtime changes:

- `Invoke-ContinuousChildMonitoring` retains fatal Job Object query handling,
  treats zero as child exit, and admits every positive post-resume count as an
  active contained process tree. Both coordinator and broker exact-one checks
  before resume remain intact.
- `MrieIrS1BoundChild.RevalidateIdentity()` always revalidates the retained
  handle and creation FILETIME, compares the image while active, and retains
  an already captured image identity after a signaled exit or an image-query
  race lost to exit. Wait failures, invalid wait states, incomplete initial
  identity, and creation/image changes still fail closed.
  `RevalidateActiveIdentity()` still requires `WAIT_TIMEOUT` after identity
  revalidation.
- The descriptor-mutation fixture clones through the ordered dictionary's
  exact keys and indexed values, mutates only `arguments`, and preserves the
  original descriptor digest so the intended mismatch remains governed.
- Cleanup refusal records the actual positive active-process count instead of
  hardcoding one. The adversarial fixture requires an integer greater than
  zero, exact authorization binding, exact schema/reason, and
  `cleanup_entered == false`.

Candidate 60 also adds exact static regressions for all six strict-UTF8
contexts and their source order; case-, method-, whitespace-, and
multiline-tolerant rejection of fresh boundary/state enumeration; the exact
retained-loop positive binding; exit-aware identity ordering and failure
modes; the positive process-tree rule; the ordered descriptor clone; cleanup
refusal semantics; and Candidate 59's exact aggregate admission. A
parser-valid counterfactual with whitespace after PowerShell's static-member
operator and a multiline argument is rejected.

Everything else remains preserved: bounded diagnostics, finite failure
stages, canonical stderr, terminate-first containment, fresh deadline
admission, command and selector inventories, coverage/no-omit policy,
path-capacity limits, atomic staged publication, strict final retention,
complete shared-writer removal, and all nine exact failed-attempt aggregates.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,886 | `C8E723F443AE422C1EBB5E57F76D99383A7D8F10AC9E89D83D319DF664B4949F` |
| `scripts/ir_r1_no_egress_broker.ps1` | 373,878 | `F63D1A60723F9D4D24994E1A94C1FB9B6A77C2A9A57CAC62039B2A3E5BA4E857` |
| `tests/test_ir_s1_boundary_adversarial.py` | 275,070 | `63C87C6ABBA81488E48D1207752D2D17F6E28BE615B377C85FC6D933815C8E71` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 348,674 | `FB38B68F8D78E763E5FA35B717EE866355FA6705BF5CD62ECB3785E54603EBF2` |
| `src/mrie/doctor.py` | 75,984 | `8C00CA7A89EBA3B3F4EAA4B5EF034BC7A54924630810D1D5CE908B4DEF9E149A` |
| `tests/test_cli.py` | 12,896 | `C6A28EB9F636F8D6717EB81D7BD4A1301DA2985B3908DF38B4DD88C6FC2CF806` |
| `tests/test_doctor.py` | 57,408 | `B46CC4E9C21005FFB24C3554FA295BA1EE2A24759EDFBD83F6E0FA48A15062FA` |
| `tests/test_ir_s1_synthetic_gate.py` | 484,157 | `AD6D8D5DD117D257550AD92289243DE288E413E3E399DE08AD8884470DE6EF35` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests,
and no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`87B26D1092E1BBD319EA66CAD913A69113FC2CE6B4E14BB56D9D0108124A669F`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Whole-document lifecycle authority

Candidate 60 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

The production helper replaces only the sole exact lifecycle line with:

```
**Candidate 60 lifecycle:** `<GOVERNED_CANDIDATE_60_LIFECYCLE_PLACEHOLDER>`.
```

It then requires the entire resulting document to be exactly 217,560 bytes at
SHA-256
`F12012CDA3B9795B3F3ACFF735E6CD22A6F4B892E5F173DB6A141635AE22CD82`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 217,606 bytes at
SHA-256
`AA51DBCE194747FEA04F28A70E1FF84EFD85D12119092E9867A9E6A34333723F`.

All seven substitutions normalize byte-identically and each has exactly five
Candidate 60 semantic lines: control, active checkpoint, lifecycle,
offline-freeze, and correction-authorization. The fixed Candidate 59 outcome
line contains no forward Candidate 60 reference. The helper also requires
every fixed historical rejection/outcome anchor through Candidate 41 and
rejects the obsolete dynamic review, execution, and status-date labels.

## Exact lifecycle and source fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`74C3BD6B0E6499E3B7D5DD08F74983C98C7367E712EAB9E1DB60A653769B8743`.

The compact ordered UTF-8 semantic-contract JSON object adds
`candidate_59_outcome_anchor` immediately before
`candidate_58_rejection_anchor` and otherwise preserves the prior ordered
keys through `forbidden_dynamic_labels`, `lifecycle_placeholder`,
`template_bytes`, and `template_sha256`. It is 29,857 bytes at SHA-256
`DF198B85F734083819B43C5B32F567837FFF5DBD264458EC2D31B6BC9F2771D2`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 19,016 UTF-8
bytes at SHA-256
`D04C99CF5A02F8DD813E38F7BFDA5DBD463C9B47B1F0716BF9FB2133157B0809`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in declared file/name order and joined by one LF, are 36,085 UTF-8
bytes at SHA-256
`E5D57BDAE221090760289D8471D5738D8D171EDF2067C73CD6A4907292D4EB16`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_60_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_60_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_60_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_60_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_60_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_60_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_60_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_60_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

Additional exact source fingerprints are:

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| PowerShell `Get-IrS1PreservedFailureStates` source including its following LF | 44,856 | `074D388CA71386B048AA426FCCB69F9943CF56B5FCFEBC84825B45649A459F7A` |
| PowerShell `Test-IrS1EntryContracts` source including its following LF | 65,976 | `8B9AF3813A579D06F30C1FC4FC458F5449B0B4B6B1DE6FC28B7D887223B8D8F5` |
| Exact helper-extracted `Test-IrS1EntryContracts` source, excluding the next marker's leading LF | 65,975 | `C470312A08D856B1467F2C82B9E0999BB6348EF574E14F69E5BCE90E09EC7D12` |
| `_entry_allowlist()` AST source | 846 | `BC673EDFAD9D449B8A5C4AFA7F188B6173F4C0EE6B5FE1C51C2B89D8E36019D5` |
| command-inventory regression AST source | 19,408 | `6D4F6D51414E20B17D0A8C8520FCFB827928EAE71CDAD5165F5634F2B6B6E3FA` |
| `_candidate55_boundary_pre_read_inventory_is_exact()` AST source | 17,512 | `85C2D5F1672A26F4A72B170C8A915DF2CF42577B76E2093FA26B242460416B37` |
| `_candidate27_security_contract_surface_is_exact()` AST source | 3,060 | `2FB5FEE4901B2C7B1FB49026DCE7F26110ADE7502A9053335F37A705B850BB1C` |
| strict-UTF8 regression AST source | 2,068 | `004A12B2744CBE729B491ABFF9EAB44890093CAE812A7C6592359571636229B8` |
| behavioral-binding regression AST source | 20,860 | `DB3AE700AD21E5E9F215165E771319116CE74CED6C2885549D73AB151EDB1A99` |
| `_broker_exact_property_contract_is_exact()` AST source | 1,241 | `16C70CDC6D017EAA3C62F3A84934D7329DB78438E5DBADC6727B473EF8CB330F` |
| complete security/current-checkpoint regression AST source | 20,231 | `D2C56E7F46BB6F4E14BB2971F0D27DE2C5BBB53F9E41625E2597C4C9691C0268` |
| three-copy serializer parity regression AST source | 2,306 | `0741A4D74359155B956A2442F8F0D64AC0920B726111ADA6E21BE9A1F2E0CCED` |
| exact-contract and known-answer regression AST source | 28,471 | `4D229DFF6D10518BEA99DDBF44491EC8E029B72064501A73BBE4862A887D968E` |
| Python harness inventory AST source | 23,640 | `51D043905363805028102DE11B96C12DDF2497A50ADC9EDC3E766C25DF156D0C` |
| parent cleanup wrapper AST source | 517 | `7B4303F5A36DE64B78DFDDCDAE197EA49C1FF20A6B720DCBF448490766D7E53A` |
| parent cleanup structure AST source | 267,396 | `1F6F8287F33178E61EAC2233620B4A40D3660000B22B124FFA7FE5E44C8364EA` |

The corresponding AST-dump identities for the changed synthetic surfaces are:

| Surface | AST bytes | AST SHA-256 |
| --- | ---: | --- |
| complete synthetic module | 782,113 | `CE2EADE204B1608659ABFA74EF9EF0A6EA3E640F8C7649C35C41721C4E0DEC3A` |
| Candidate 55 inventory helper | 33,235 | `42AAFFC95AC248C20F520F56843D3962BF6C6F2B8EE37D064F2C61824C5DC117` |
| Candidate 27 security helper | 6,156 | `D361F9D4E03367AADE6751F6FFD147AA07F8BB2663AC8AE485BBBFD6E5650DB0` |
| strict-UTF8 regression | 5,517 | `757EB78A0141D22BCC348E277DEF72CFC625A5DFF0ADA3D1EA96C5ECD56F0623` |
| behavioral-binding regression | 33,098 | `481C6CCB30AEF153FEB68AB2FA0A589AACBD5447875C7B1A67CAB0A896A4926A` |
| Python harness inventory | 46,765 | `7FFBF5E57420E523094397E2F4D80E21C4D3EE203451FE0AC09279D9A8896EE9` |
| security/current-checkpoint regression | 48,682 | `541C7903AD30D3E2DB876164F15C7147E6FEF2ED7D7770B63468AC7D95744A80` |
| parent cleanup wrapper | 1,799 | `587D3D625A590AB49F630D746D0E5EF834BE9AFF62A18E2274E75B7E6570A6F6` |
| parent cleanup structure | 344,327 | `7C9C59C3767FDA2F4DAE788E9CB9EE0B3D88AF5500B069B9D9E330C7C7857B7C` |

The compact 41-record contract remains exactly 5,076 bytes at SHA-256
`F0C43196C0564A5D439588492D19BA77AEEC90A92449A6536AAD158571365E6F`.
The expanded record-contract manifest remains exactly 10,848 bytes at
SHA-256
`7304DF532B9346375706AD2EA6737FAF367FF5C350DFCAFA87887DE67B42ABDC`.

The nine guarded-boundary helper fingerprints remain, in ordinal order:

1. `5E21898DDFDA1E407F3A058AFB9B6E398C627947FADA975E5C84EDB0E5758F8D`;
2. `16626374A1E90FADBD6C6B6F5DCA063AA1237AC11259C919D707F9E673A0EEC8`;
3. `FCB8A699967D57F5325AD02FB0335037A2C5A7C713683F5E20B17562CD075608`;
4. `C94F40AE0F1E325647FD5097E47457FD59ADE23D04C0CAA0AC7044090E31FB56`;
5. `0415B20B5546F98E4459C248435480D4E895F6AB6A5363AB626F3C71A7FB8207`;
6. `4EF48E271F117A1804815E86E350764AD46312473A310937B5B6A9C7672D53A4`;
7. `59005A9DE18F7166111F4BF69075702EA22392FE7EDFEE2ACC8310E0E1E1C29E`;
8. `54CDFB03D0B277FBE1EB7700A2D457BDB866B5257080E117FCC790EC34FAF730`; and
9. `9EAA867BECB40CFE48776B8954B4B8DE1EC9799E016E1AE3846CF49F1E5851B1`.

The adversarial module AST is 724,008 bytes at SHA-256
`953E31A1DF913F951D7956E3637EDE8697A4B99BBE574AAE14377CF028BD93F3`.
The actual preserved-evidence fixture AST is 91,523 bytes at SHA-256
`DFB56D57B5BD4E9CB3AF23BA830C8D425989496CE1232D921683A747237A6DE9`.
The actual main scenario AST is 41,467 bytes at SHA-256
`3ECB205123580D06F14AC20B90FFEE7A913F420BA40E43878E70DED495D1A4B7`.
The embedded governed source remains 58,219 UTF-8 bytes at SHA-256
`C498CD678A6D6EEFD0A24587E103DE791CE9C6147A886C709FE8DEA8CD499264`;
the embedded remaining source is 133,795 bytes at SHA-256
`966FA46F0662868524F3880DE600AADA24E2E015E498C3D2F54D2DADEA48B5C1`;
and the embedded preserved-evidence fixture is 34,830 bytes at SHA-256
`C584F1E56101F79EF7C9E4E5372C8847A4D313FFF394E3079D2727FCF6B27C2B`.
All embedded AST comparisons are exact. The two embedded
`MrieIrS1RetainedPath` source copies remain byte-identical at 14,041 bytes and
SHA-256
`D35D820E65026004ABD1AF09DA2B7FDF99F95890DA742CDCE8FF335D6AD36105`.

## Preserved failure evidence and runtime invariants

Candidate 60 does not delete, rewrite, move, merge, or reinterpret any prior
aggregate. The boundary retains nine exact disjoint identities:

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
| **Total** | **393** | **5,660** | **19,227,121** | — | — |

Candidate 59 is selected only by its exact authorized phase-document identity,
requires flat ordinary topology, and requires either one v2 failure record or
one of four exact v6 terminals. Its four exact terminal roots and reasons are:

- `mutate-then-throw-eeb5…` / `MUTATE_THEN_THROW_CONTAINED`;
- `parent-death-before-barrier-8ac8…` /
  `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED`;
- `parent-death-after-barrier-9f88…` /
  `COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED`; and
- `stale-state-d48e…` / `STALE_STATE_REJECTED`.

The security source requires exactly nine aggregate contracts, 393 preserved
roots, 5,660 files, and 19,227,121 evidence bytes. It verifies Candidate 59's
45 failures and four exact terminals before any ordinary candidate path.

The exact production command inventories remain 38 coordinator and 79 broker
commands. The exact focused inventory remains 68 non-skippable nodes. The
coverage/no-omit policy, serializer parity, canonical known answers, record
contracts, evidence capacities, 228-character evidence path ceiling,
236-character maximum staged path, and 240-character hard ceiling remain
bound.

## Atomic publication and strict retention

Candidate 60 preserves the Candidate 46-and-later publication correction.
Every create-once writer writes and flushes exclusively to a unique
same-directory `.pending` name, closes the writer, publishes with a
no-replace `MOVEFILE_WRITE_THROUGH` atomic move, and retains only a strict
final read identity. The final name is never visible while bytes are partial,
unflushed, or writer-open. `SharedWriterExpected` and all 23 former explicit
uses remain absent.

Failure before publication cannot expose the final name; a pre-existing final
name makes the no-replace move fail closed; failure after publication leaves
the complete final bytes; and strict retained reads reject identity drift.
The maximum staged path remains 236 characters under the 240-character hard
ceiling.

## Static verification performed

The following read-only/static work was performed against the exact frozen
bytes:

- Git whitespace validation;
- Python AST parsing of every modified Python file;
- Windows PowerShell parser-API validation of every modified PowerShell file;
- Ruff static lint and formatting checks for every modified Python file;
- exact ordinary-file byte counts and SHA-256 digests;
- reconstruction of the ordered compact nine-file manifest;
- exact lifecycle normalization for all seven substitutions and the complete
  five-line Candidate 60 semantic inventory;
- exact lifecycle, semantic-contract, source, and AST fingerprints;
- exact embedded/live adversarial AST equality;
- exact nine-helper, record-contract, selector, command-inventory,
  coverage/no-omit, path-capacity, atomic-publication, and shared-writer
  inventories;
- exact Candidate 59 aggregate classification and all-nine aggregate totals;
  and
- an independent read-only correction audit that returned
  `ZERO_P1 / ZERO_P2 / ZERO_P3` for the five bounded changes.

No test, project script, gate, Doctor, entry path, contract harness,
coordinator, broker, child, rehearsal, candidate, or embedded C# compiler was
run. No network/source, live raw/private data, `M:`, dependency/environment,
elevation, real host-security, later-checkpoint, Tier 1, brokerage,
recommendation, order, or trade action occurred.

## Why Candidate 45 failed

Candidate 45 exposed create-once final names before their bytes were fully
written, durably flushed, and closed, while peer readers explicitly permitted
the live writer. A valid scheduler interleaving could therefore expose a
zero-length file, a prefix, or bytes not yet durably flushed. Candidate 60
preserves the later correction: publish only after a same-directory staged
write is flushed and closed, use a no-replace write-through atomic move, then
retain only the strict final read identity.

Candidate 59's five failures and Candidate 60's corrections are unrelated to
that preserved atomic-publication invariant.

## Review and remaining work

Candidate 60 is unexecuted, not accepted, and not executable. The next action
is a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
of the exact candidate commit, parent, tree, nine ordinary Git blobs against
worktree bytes, 1,175-byte compact manifest, complete normalized phase
template and all seven substitutions, lifecycle/semantic/source fingerprints,
five bounded corrections, atomic-publication ordering and failure modes,
strict final retention, shared-writer removal, frozen identities, command and
selector inventories, coverage/no-omit policy, all nine preserved evidence
aggregates, Git whitespace, append-only timeline status, residue, and clean
checkout.

Review must return exactly `APPROVE` or `REJECT` with P1/P2/P3 counts.
Approval alone creates no acceptance or execution authority. Any later
execution requires explicit acceptance of the exact reviewed commit and a
separate one-attempt authorization record and decision. Candidate 59 must not
be rerun or invoked diagnostically. Candidate 60 must not be executed during
review. Network/source access, live raw/private data, `M:`, dependency or
environment change, elevation, real host-security action, Tier 1,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized.
