# IR-S1 Replacement Full Candidate 70 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-13`
**Runner-dispatch timestamp:** `2026-10-14T00:38:16.736Z` / `2026-10-13T20:38:16.736-04:00`
**Latest Candidate 70 evidence write:** `2026-10-13T21:02:23.4332065-04:00`
**Post-stop read-only audit:** `2026-10-13T21:14:03.8746169-04:00`
**Governance recording timestamp:** `2026-10-13T21:17:30.2916018-04:00`
**Final host-process audit:** `NOT_PERFORMED / PERSISTED_SCENARIO_ATTESTATIONS_ONLY / HOST_WIDE_COUNT_DATA_INSUFFICIENT`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `44ce617541b44f236fc9afb5348170d961de4aa0`
**Accepted candidate parent:** `449f089e213af48c6309306d589bababd81cbb69`
**Accepted candidate tree:** `465519322fef5ee4bc382d475492ad11889bb19e`
**Acceptance commit:** `9c16e538ca1eeb5df63f646a49a5d65dff477d16`
**Acceptance tree:** `c7c0ff5fcd833dd5309aead0f9d4c9f27c13dda7`
**Authorization commit:** `f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc`
**Authorization parent:** `9c16e538ca1eeb5df63f646a49a5d65dff477d16`
**Authorization tree:** `33ebeace85437961316126c188c112f77a974039`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `B7498C646B1D63150C081CC55C4BB846964EDFB5FC3C392EDEF60D25024C9308`
**Static freeze:** 21,636 bytes / SHA-256 `6DDF80D60ACD1EE0B71E3791E3230CC396BE2CC6924745AA579C17F457444FD9`
**Acceptance record:** 13,466 bytes / SHA-256 `AE60FEC0C34A510153CFB18861A57F809749E9AB194EB274977BF12EE9DD293E`
**Authorization record:** 14,880 bytes / SHA-256 `B92CC63B6471AA553F422B9902D2ED47A0EC58EE9C16D0DC53D0E2477B0AA347`
**Accepted normalized phase template:** 240,649 bytes / SHA-256 `940E5A534B91A197E1D5B6E2F450700819B689469D290FCAA29A7707DF02E0E5`
**Authorized phase document:** 240,763 bytes / SHA-256 `B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850`
**Terminal phase document:** 240,745 bytes / SHA-256 `B37F87CD44E113CEDF8188CD087DA76079A115326B6C0A5253EF0D554E893AF9`
**Command exit code:** `1`
**Tool-observed wall time:** approximately `1,514.5 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `PASSED / 68_PASSED / 68_SELECTED`
**Focused-gate duration:** `1,254.43 seconds`
**Post-focused security:** `FAILED / TEST_IR_S1_CLEAN_STATE / ADD_HASH_TABLE_TO_NON_HASH_TABLE`
**Reconciled findings:** `ONE_CONFIRMED_P1 / ZERO_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

After the complete mandatory preflight passed, the following exact command ran
once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, alternate
command, direct entry invocation, or retry was added. The recorded dispatch
timestamp is the runner-dispatch timestamp; it is not represented as an
independently observed child-process launch timestamp. Windows PowerShell and
project code started, so Candidate 70's one-attempt authority was consumed.
Candidate 70 must not be rerun, worked around, substituted, or invoked
diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc` at `HEAD`, with exact parent
  `9c16e538ca1eeb5df63f646a49a5d65dff477d16` and tree
  `33ebeace85437961316126c188c112f77a974039`;
- all nine accepted ordinary `100644` Git blob and worktree identities and the
  exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 240,763-byte phase
  document, exact 240,649-byte normalized phase template, and sole lifecycle;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 70 state roots, and reparse entries;
- all seventeen preserved aggregates as the only 778 boundary roots, totaling
  16,280 files and 58,137,013 evidence bytes, with every aggregate's exact
  compact manifest independently reconstructed from filesystem bytes;
- `requirements.lock` at exactly 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
  the dedicated project-local `.venv` with 13,809 files totaling 406,412,876
  bytes, all 65 locked external distributions, the editable project-local
  MRIE binding, CPython 3.12.10, launchers, and zero reparse entries; and
- the pre-existing root `.coverage` at exactly 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

Independent read-only preflight tracks and root reconciliation agreed. No
repair, substitution, cleanup, deletion, dependency change, or excluded action
was needed or performed before launch.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 479,066 | `5DAE888D6D79FC00A49C328AA1514474B38276064F06A909A3790F83F3902020` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 578,310 | `AB4B29273DAADC61A5ED6B6C05902B15CFE9D5773B8ABFD69C9F7E2D2BDD27CC` |
| `src/mrie/doctor.py` | 95,655 | `97CC33A4BB1A5E7C3554A0DF17BA03ADDA7C1349E4F18BEB39E7E3E795C31E0D` |
| `tests/test_cli.py` | 12,896 | `E3B1C7450CCD3660341B6B39674443D43C72833765D501C4698AF5C7E30969C7` |
| `tests/test_doctor.py` | 60,426 | `11EB8F23406C97037FBE00956A0FB1A089EC1483C773DA631115062103A9DC5E` |
| `tests/test_ir_s1_synthetic_gate.py` | 722,025 | `AD65E5D34F98B0C88A716F9F2C6F362D70BC6DE3405A12882BDB7CD02BAF8770` |

All nine identities and the accepted compact manifest remained exact after the
mandatory stop.

## Successful initial and focused stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 528; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

All 68 frozen focused selectors completed successfully:

```text
68 passed in 1254.43s (0:20:54)
```

These results do not imply post-focused security, full-gate, or runtime
approval.

## Mandatory post-focused security failure and stop

The mandatory post-focused security pass stopped with exit code 1 while
`Test-IrS1CleanState` evaluated the newly created Candidate 70 state roots:

```text
Test-IrS1CleanState : A hash table can only be added to another hash table.
FullyQualifiedErrorId : AddHashTableToNonHashTable,Test-IrS1CleanState
```

The reported `scripts/security_check.ps1:10893` location is the function call
site. The defect is inside `Test-IrS1CleanState` at lines 8356–8366. The local
accumulator is initialized as `$matches = @()`. PowerShell variable names are
case-insensitive, and a successful `-cmatch` writes the automatic `$Matches`
variable as a hashtable. The later `$matches += $contract` therefore attempts
to add a non-hashtable object to that hashtable and throws. Later reads at
lines 8370 and 8378 also refer to the colliding accumulator name.

The initial security pass did not expose the defect because the 778 existing
roots were all governed preserved roots. The focused gate then created 48
fresh Candidate 70 roots, making the post-focused clean-state path exercise
the colliding accumulator deterministically. Git history attribution places
the inherited defect in commit `c6b9a6a`; Candidate 70 did not introduce the
line, but its frozen mandatory gate contains the defect.

The full offline pytest and branch-enabled 90-percent coverage gate, Ruff,
format check, strict mypy, module and console Doctor/warehouse checks,
downstream repeated coordinator/broker success rehearsal, and final security
check never started. Each is `NOT_STARTED / DATA_INSUFFICIENT` and must not be
reported as passed. Candidate 70 was not rerun to extend or reconstruct the
failed attempt.

## Candidate 70 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,361 files
totaling 4,909,780 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,341 UTF-8 bytes at SHA-256
`B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8`.
The compact sorted array of the 48 root names is exactly 4,800 bytes at
SHA-256 `353B1B5B7BF673789E5E16B771EFFE2C147EB47044D4B70EA607FB4B90E7E7C1`.
The same manifest method independently reproduced all seventeen earlier
aggregate identities exactly after the run.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `445453D6D19E6B0401B00DDA1C008546C8DB12062E76E5C2B7E2E5202C3A42DB` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `0A88745D3CD33271280C6B3EB893C27D1AE14BF4E3DBC2A82DF922D6203CA216` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `479983974B2C866CA271FADDF740B9D96BDF9F3869661ED4D497BBBB16291E94` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `1C102560D9C796954466DFB3EBBB709DB504C1F69CF46C2886D8E7FA6AE3F079` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `57A54C20EB1BE7B7D66D0D8C47AE78B9B466DD08DE761CF963A1B2B96EDA8824` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `5FC0F54CCF36AC63E4653ECC0869231091A5725070AC1F0AA53B6C29CD425F37` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `5C6A848EAC408A9EA09C5C15D78CAE618600B29089011394227A8EB2555C9E88` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `5C214CE35F41767409AF901932F04E159010B80341C64619E7DBECA0DAF70F7C` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
six terminal roots contain rehearsal-output manifests with exact terminal
bindings. The four parent-loss fixtures intentionally omit the coordinator-
owned output manifest, and all eight expected-failure roots also correctly
omit an output manifest. There are zero incomplete Candidate 70 roots and zero
roots containing both final-record types. A narrow terminal proves only that
scenario's contained disposition; 40 such terminals do not make the candidate
successful.

All 48 process-cleanup records report zero active processes and no process-
temporary residue. All 48 synthetic-cleanup records report zero active
processes, no synthetic destination, and closed preinventory writes. All 41
broker-cleanup records report zero active/final processes. The 40 terminal
records report `job_terminated=true`, zero active processes, and false
forbidden-access flags. These are persisted scenario-local attestations, not a
separate live host-process audit.

Fake-policy cleanup dispositions comprise 30 exact removals, two no-instance
cases, and nine conservative-residual-retained fixtures. Those nine governed
fake-instance dispositions are preserved evidence and are not described as
loose residue. Safe non-following traversal found zero nested directories,
reparse entries, top-level loose boundary files, or `.pending` paths in the
Candidate 70 aggregate.

## Reconciled finding

### P1 — The mandatory clean-state validator collides with PowerShell's automatic `$Matches` variable

The post-focused security pass is mandatory. Its clean-state validator must
aggregate matching root contracts before accepting the boundary. Because
PowerShell variables are case-insensitive, the local `$matches` array and the
automatic `$Matches` hashtable are the same variable. Every successful
`-cmatch` overwrites the intended array, and the next `+= $contract` throws
instead of completing mandatory validation.

This is one confirmed production mandatory-gate P1, not a safe-failing test
oracle. It prevents the frozen complete gate from progressing after a
successful focused rehearsal and leaves all downstream stages unproved. No P2
or P3 finding is established. The smallest substantive gate correction is to
give the accumulator a nonautomatic name such as `$contractMatches` and update
all five occurrences across four source lines—8356, 8366, 8370, and twice on
8378—without changing semantics. A distinct candidate must additionally admit
Candidate 70's eighteenth aggregate and repin every affected identity. Those
changes are not made by this outcome record and cannot modify or revive
Candidate 70.

## Preserved evidence totals

All seventeen earlier aggregates remain exact and unchanged at 778 roots,
16,280 files, and 58,137,013 evidence bytes. Candidate 70 is the eighteenth
distinct aggregate:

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

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and cleanup reconciliation

At the post-stop read-only audit, before the terminal governance edit, all nine
accepted Candidate 70 files remained byte-for-byte exact, the accepted compact
manifest reconstructed exactly, and Git was clean on branch `main` at
authorization commit `f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc`, parent
`9c16e538ca1eeb5df63f646a49a5d65dff477d16`, and tree
`33ebeace85437961316126c188c112f77a974039`. The authorized phase document
remained 240,763 bytes at SHA-256
`B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850`
and normalized exactly to the frozen template. All seventeen prior aggregates
independently rehashed exactly. The sole lifecycle substitution now produces
the frozen 240,745-byte terminal phase document at SHA-256
`B37F87CD44E113CEDF8188CD087DA76079A115326B6C0A5253EF0D554E893AF9`.

Every Candidate 70 root has exactly one final failure or terminal record. The
persisted cleanup records provide scenario-local evidence of zero active
processes and no synthetic destination or process-temporary residue. No
separate live host-process query was run; the final host-wide process count is
therefore `DATA_INSUFFICIENT` rather than inferred from filesystem evidence.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 70 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 826 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where a terminal or failure contract requires it; it is not loose
residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. These are expected test-run residue, not candidate evidence:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `.pytest_cache/v/cache/lastfailed` | 3,014 | `D5E2AAE30C02D079EC62A42330790A0EE6DA2B7E67400BBE3B0BB4ADEA27CF44` |
| `.pytest_cache/v/cache/nodeids` | 291,078 | `340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36` |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 102,028 | `0588C27197732699403B95D04A4D8648678268F5026F7370EA9E4BB26F62F6FB` |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,329,546 | `E8D815FF693C32CE1FBF2A44F7DC05F64AF688224B762807DFAF886CD73A82C4` |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,189,446 | `8E977F46191C0F7B239E53772E97FB2FDDFAC49AF7CB4BAD70AD7810384F8948` |

The full coverage stage never started. The pre-existing root `.coverage`
remains 1,277,952 bytes at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
The dependency lock remains exact, and the project-local `.venv` remains
13,809 files / 406,412,876 bytes with zero reparse entries. No dependency or
environment change was requested or performed.

No write under `data` was detected. The latest in-root data-file timestamp
remains `2026-09-08T21:10:19.6722115-04:00`, before this attempt, at
`data/synthetic/incremental-rehearsal/ir-r1-freeze-proof/data/manifests/raw-inventory/activations/000002.json`.
The warehouse was not freshly byte-hashed after the run, so no stronger post-
run warehouse identity claim is made.

No outside-root Windows identity was accessed after the attempt, and the
unknown path from the earlier acceptance-audit incident was not discovered,
queried, verified, cleaned, or contacted. The outside-root Windows-runtime
identity and incident-path deletion status remain `DATA_INSUFFICIENT`. All 21
embedded project-root identities matched live project files; two apparent
mismatches were intentional fixtures. No project source, candidate,
dependency, lock, raw, private, warehouse, or prior-evidence byte was
intentionally modified by the execution. Only ordinary synthetic evidence,
pytest cache, and bytecode were created or updated before this governance
record.

## Terminal disposition and correction boundary

Candidate 70 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security, dependency success, all 68 focused selectors, 40 narrow
terminals, and eight expected containment failures do not satisfy the
mandatory complete gate. Candidate 70 has no runtime approval and no
executable authority. No retry, workaround, alternate command, direct entry,
selector-only run, diagnostic invocation, or reconstruction of missing
downstream evidence is authorized.

Any correction is a distinct future Candidate 71 or later bounded offline
action. It must admit and independently verify Candidate 70's exact eighteenth
aggregate in every established preservation representation, update the exact
aggregate totals, and repin every affected identity; rename all five colliding
accumulator occurrences across source lines 8356, 8366, 8370, and 8378 without
changing the governed contract; preserve every unrelated production and test
invariant; receive a new exact candidate freeze and fresh independent exact-
byte review; and require new explicit acceptance plus a separately committed
one-attempt execution decision before any runtime action. This outcome record
does not authorize that correction or any execution.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases
6–11 remain unauthorized.
