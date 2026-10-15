# IR-S1 Replacement Full Candidate 76 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-15`
**Launch timing:** `AFTER_FINAL_COMPLETE_PREFLIGHT / BEFORE_FIRST_RUNNING_CELL_RETURN / EXACT_INSTANT_NOT_RETAINED`
**Earliest Candidate 76 root creation:** `2026-10-15T11:15:04.3413542-04:00`
**Latest Candidate 76 evidence write:** `2026-10-15T11:28:02.6745389-04:00`
**Post-stop read-only audit:** `2026-10-15T11:34:34.7811164-04:00`
**Governance recording timestamp:** `2026-10-15T11:35:17.8814523-04:00`
**Final host-process audit:** `NOT_PERFORMED / PERSISTED_SCENARIO_ATTESTATIONS_ONLY / HOST_WIDE_COUNT_DATA_INSUFFICIENT`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `5e24f980495b6783ff1bc2aac9dfc300ef5bf463`
**Accepted candidate parent:** `e105d23e61d26fa8d5368a47ea82a88d95b99955`
**Accepted candidate tree:** `86e2336558277003a91d74dd3511caef68c16b78`
**Acceptance commit:** `55a0a64edbd89121b30d7da37c4f4360e902ffa0`
**Acceptance-commit tree:** `ca53a74fd62431efc49b2c3ece2a7a0fc5da39f3`
**Authorization commit:** `41bb41f0a185562c06f27ada9d2f894e80ff36c3`
**Authorization parent:** `55a0a64edbd89121b30d7da37c4f4360e902ffa0`
**Authorization tree:** `bc562054844c2c74edbdda02c372bd7363cf7ba3`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `D649CDADD2FC6223EAA2E66F87E067B0A1F8ED0C5136B63EC6AA9202DC0129BB`
**Static-freeze record:** 19,254 bytes / SHA-256 `9503FD566F687F008143F82492669621B9AA2603850E920F2FF1067DB0870E6C`
**Acceptance record:** 9,840 bytes / SHA-256 `36790A1E594526E881483CA8F4306513FA5D8354E7392D9F965CA933F17E7B73`
**Authorization record:** 15,147 bytes / SHA-256 `EC3A0AF96522D68C0E19670F61927E997FD54DE8229D1FA71F4F45E209D25E89`
**Accepted normalized phase template:** 255,013 bytes / SHA-256 `0CCF1EB2EA633DECBCDD64EF892B69A8F780B6A6785C933D30053D32C7CF3AC0`
**Accepted phase document:** 255,105 bytes / SHA-256 `A75FF3899E41CC60EEB845A13AA27B0C2B094AC51F7E2EDCA8A57FA29B2DA3A2`
**Authorized phase document:** 255,127 bytes / SHA-256 `76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0`
**Terminal phase document:** 255,109 bytes / SHA-256 `68CE16EE857DC8FA6BB17BFFE15D6265ECB380FDFF03309F4235718A40A6C934`
**Command exit code:** `1`
**Runner-observed wall time:** `1,758.7 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `PASSED / 69_PASSED / 69_SELECTED`
**Focused-gate duration:** `1,298.80 seconds`
**Post-focused security:** `FAILED / TEST_IR_S1_CLEAN_STATE / VARIABLE_IS_UNDEFINED`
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
command, direct entry invocation, or retry was added. The exact dispatch and
child-process start instants were not retained. The timing statement above
records only that launch followed the final complete preflight and preceded the
runner's first active-cell result; it is not represented as an independently
observed child-process start timestamp. Windows PowerShell and project code
indisputably started, initial checks completed, and 69 focused selectors ran,
so Candidate 76's one-attempt authority was exercised and closed. Candidate 76
must not be rerun, worked around, substituted, or invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `41bb41f0a185562c06f27ada9d2f894e80ff36c3` at `HEAD`, with exact parent
  `55a0a64edbd89121b30d7da37c4f4360e902ffa0` and tree
  `bc562054844c2c74edbdda02c372bd7363cf7ba3`;
- branch `main`, no remote, one registered worktree, no `.gitmodules`, and zero
  gitlinks or submodules;
- all nine accepted ordinary `100644` Git blob and worktree identities and the
  exact 1,176-byte ordered manifest;
- the separately authorized lifecycle line, exact 255,127-byte phase document,
  exact 255,013-byte normalized phase template, and sole lifecycle;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 76 state roots, and reparse entries;
- all nineteen preserved aggregates as the only 874 boundary roots, totaling
  19,002 files and 67,955,401 evidence bytes, with every aggregate's exact
  compact manifest independently reconstructed from filesystem bytes;
- `requirements.lock` at exactly 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
  the project-local `.venv` at 13,809 files / 406,412,876 bytes with zero
  reparse entries, and its frozen inventory identity; and
- the pre-existing root `.coverage` at exactly 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

Independent read-only preflight tracks agreed. No repair, substitution,
cleanup, deletion, dependency change, or excluded action was needed or
performed before launch.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 495,071 | `500EAB46AA286E2383CEA09DB1652906E0126978239CB2965010B10349FE7F19` |
| `scripts/check.ps1` | 25,403 | `C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC` |
| `scripts/security_check.ps1` | 600,756 | `A21C124821E14D6A16AFB3F1015DAC327809A4CD2E25CFE89A67B9EC21CBC993` |
| `src/mrie/doctor.py` | 106,854 | `00BD60E7F080199F9A11C104CF3418C7AE10766C7437CAFA45E050E3D76BB756` |
| `tests/test_cli.py` | 12,896 | `3122422D9C8356E07ED3F4546FD1AE6DABFF04441E5F7850838FAF0A9DA861CB` |
| `tests/test_doctor.py` | 62,206 | `B05E1D701A85F93E1BA623C3F8E469907A9B82D89F0F8E923B78F90858920F29` |
| `tests/test_ir_s1_synthetic_gate.py` | 748,486 | `F93FB853AB1DF295B4D5762FB6A9A6FF804578CF2DCCC9B279EE0BFF2520ADFC` |

All nine identities and the accepted compact manifest remained exact after the
mandatory stop.

## Successful initial and focused stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 544; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

All 69 frozen focused selectors completed successfully:

```text
69 passed in 1298.80s (0:21:38)
```

These narrow results do not imply post-focused security, the complete offline
gate, or runtime approval.

## Mandatory post-focused security failure and stop

The mandatory post-focused security pass stopped with exit code 1 while
`Test-IrS1CleanState` evaluated the newly created Candidate 76 state roots:

```text
Test-IrS1CleanState : The variable '$brokerCleanupReady' cannot be retrieved because it has not been set.
At C:\Projects\Market Rotation Intelligence Engine\scripts\security_check.ps1:11293 char:9
FullyQualifiedErrorId : VariableIsUndefined,Test-IrS1CleanState
```

The reported line 11293 is the outer function call. `Set-StrictMode -Version
Latest` is active in the exact security script. Inside `Test-IrS1CleanState`,
line 10185 compares a terminal's `job_reconciliation_receipt_sha256` with
`$brokerCleanupReady.job_reconciliation_receipt_sha256`; however,
`$brokerCleanupReadyPath` is not constructed until line 10722 and
`$brokerCleanupReady` is not read and assigned until lines 10726–10729. The
first new terminal root therefore deterministically references an unset
variable before the corresponding cleanup-ready record is loaded.

Initial security did not expose the defect because its clean-state pass skipped
the nineteen already admitted preserved aggregates. The focused tests then
created fresh Candidate 76 roots, so the mandatory post-focused security pass
entered this path. The selected Python scenario tests load the cleanup-ready
record before comparing it, while the static selector asserts the cleanup
schema fragment but not this PowerShell definition-before-use ordering. The
focused gate could therefore pass before the production security validator
failed closed.

Git history attributes the premature comparison to earlier commit `c6b9a6a`;
Candidate 76 did not introduce this latent ordering defect. It nevertheless is
part of Candidate 76's exact accepted bytes and blocks its mandatory gate.

The full offline pytest and branch-enabled 90-percent coverage gate, Ruff,
format check, strict mypy, module and console Doctor/warehouse checks,
downstream repeated coordinator/broker success rehearsal, and final security
check never started. Each is `NOT_STARTED / DATA_INSUFFICIENT`. Candidate 76
was not rerun to extend, diagnose, or reconstruct the failed attempt.

## Candidate 76 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,361 files
totaling 4,909,897 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,341 UTF-8 bytes at SHA-256
`6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B`.
The manifest method independently reproduced Candidate 74's frozen aggregate
identity exactly before it was applied to Candidate 76.

Additional independently reconstructed compact identities are:

| Audit artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Sorted 48-root list | 4,800 | `DE78D99B050DEE7DC3B779AA7EDACD702759F4317B7C92756277110979C89C6E` |
| 40-terminal root list | 3,945 | `D069A7328A251018D3B7D4031199B4D3DE8655FAE76DD06122F4733C83D35AAB` |
| Eight-failure root list | 856 | `0911958540CA25B5E9E9ED42CFF4E442FF363F85A27FF1CB299A2CAB0471082C` |
| 36-output-manifest root list | 3,540 | `9C309F06F3D532559018FF75E9CF9379CD96E613F17EC87BB9EAD7C77B8FC8EC` |

Each root-list identity is the compact UTF-8 JSON serialization of the
ordinal-sorted directory-name strings, with no insignificant whitespace or
trailing newline.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `6D2882FD3D2CFDB9C23D9B33F4476439C560C45613F43AF16CEDAB21FDC88A06` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `8EF87ED580546FF4E155F1DFFB6F4EB9450C6926DEDDFF893B1936DF4B14A8EF` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `CB24D5088B0AD00D0A76E406E6C7B89C49F7C508A1189798463FB18D9A366E99` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `F587FD3B29B79D0D91C60E8C1F291D9CA08DCC4A3C6D68399DAAE66AA1000BDE` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `BFA2960B785E28DEB34508ED02CD18AF57F27000276B2AA0275EFF307D11F7CE` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `9F8728E53B1F109CDE9DE89E220D77B1B0C287E06926457DA1F79F0CACD1E6D4` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `206EA7F9E15D923D7B99CD57E3B6A67680B992FECB41317AACE5B8E140DB57F9` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `939C5B2E15418AF98AF03C716B0CECC4D4F34586DB19F66B2F1AB0B6DB90BCFC` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. All 40
bind `REHEARSE_TOOL`, `PROJECT_LOCAL_FAKE`, and
`SYNTHETIC_ORCHESTRATION_ONLY`; report host and source authority as
`NOT_GRANTED` with both consumption flags false; and report no network,
connectivity probe, firewall access, host mutation, protected/source-path
access, or elevation. Their 1,075 inventory items all match the recorded sizes
and hashes. Thirty-six terminal roots contain valid rehearsal-output manifests.
The four intentional parent-loss fixtures and all eight expected-failure roots
omit that coordinator-owned output manifest. There are zero incomplete roots
and zero roots with both final-record types. Forty narrow terminal results do
not make the complete candidate successful.

All 48 process-temporary and all 48 synthetic-destination cleanup records
report zero active processes and no corresponding residue. All 41 broker-
cleanup records report zero active scenario-local processes. Fake-policy
cleanup dispositions comprise 30 exact removals, two no-instance cases, and
nine conservative-residual-retained fixtures. Those nine governed fixtures
retain 17 project-local synthetic fake instances as evidence; they are not
real-host residue and are not described as removed. These are durable
scenario-local attestations, not a separate live host-process audit.

Safe non-following traversal found zero nested Candidate 76 directories,
reparse entries, top-level loose boundary files, or `.pending` paths.

## Reconciled finding

### P1 — Mandatory clean-state validation dereferences cleanup evidence before loading it

The post-focused security pass is mandatory. Its clean-state validator must
load and validate each new terminal root's cleanup-ready record before
correlating that record with the terminal job-reconciliation receipt. The exact
script instead dereferences `$brokerCleanupReady` 541 lines before assigning
it. Strict mode converts this deterministic definition-before-use error into
the observed `VariableIsUndefined` stop.

This is one confirmed production mandatory-gate P1, not a safe-failing test
oracle. It prevents the frozen complete gate from progressing after a
successful focused rehearsal and leaves every downstream stage unproved. No P2
or P3 finding is established. A distinct future correction must order the
cleanup-ready load before its first comparison, add a structural regression
that proves definition before use, admit Candidate 76's twentieth aggregate,
and repin every affected identity without changing unrelated behavior. Those
changes are not made by this outcome record and cannot modify or revive
Candidate 76.

## Preserved evidence totals

All nineteen earlier aggregates remain exact and unchanged at 874 roots,
19,002 files, and 67,955,401 evidence bytes. Candidate 76 is the twentieth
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
| Candidate 74 | 48 | 1,361 | 4,908,608 | 301,341 | `8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443` |
| Candidate 76 | 48 | 1,361 | 4,909,897 | 301,341 | `6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B` |
| **Total** | **922** | **20,363** | **72,865,298** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61, 63,
71, 72, 73, and 75 were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and cleanup reconciliation

At the first post-stop read-only audit, before the terminal governance edit,
all nine accepted Candidate 76 files remained byte-for-byte exact, the accepted
compact manifest reconstructed exactly, and Git was clean on branch `main` at
authorization commit `41bb41f0a185562c06f27ada9d2f894e80ff36c3`, parent
`55a0a64edbd89121b30d7da37c4f4360e902ffa0`, and tree
`bc562054844c2c74edbdda02c372bd7363cf7ba3`. The authorized phase document
remained 255,127 bytes at SHA-256
`76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0`
and normalized exactly to the frozen template. All nineteen earlier aggregates
independently reconciled exactly. The sole lifecycle substitution now produces
the frozen 255,109-byte terminal phase document at SHA-256
`68CE16EE857DC8FA6BB17BFFE15D6265ECB380FDFF03309F4235718A40A6C934`.

Every Candidate 76 root has exactly one final failure or terminal record. The
persisted cleanup records provide scenario-local evidence of zero active
processes and no synthetic destination or process-temporary residue. No
separate live host-process query was run; the final host-wide process count is
therefore `DATA_INSUFFICIENT` rather than inferred from filesystem evidence.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 76 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, and no `.mrie-coverage-check.json`. The boundary
contains exactly 922 ordinary state-root directories and no top-level file.
Governed in-root fake-policy evidence remains only where a terminal or failure
contract requires it; it is not loose residue.

The post-stop audit found exactly five ignored cache or bytecode files outside
the boundary whose write timestamps fell inside the runner interval. No pre-run
identity baseline was frozen for these files, and the outer focused pytest
invocation disabled pytest's cache provider. The two cache-file timestamps are
therefore not attributed to Candidate 76:

| Artifact | Bytes | SHA-256 | Disposition |
| --- | ---: | --- | --- |
| `.pytest_cache/v/cache/lastfailed` | 3,014 | `D5E2AAE30C02D079EC62A42330790A0EE6DA2B7E67400BBE3B0BB4ADEA27CF44` | 24 unrelated historical node IDs retained; timestamp-writer attribution `DATA_INSUFFICIENT` |
| `.pytest_cache/v/cache/nodeids` | 291,173 | `CC24AA06DB1437E72EB369332215F856EFC5B1A91300CBF2F9E73142EA8DFA85` | timestamp-writer attribution `DATA_INSUFFICIENT` |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 113,262 | `DE2EE2AD8AA2B5FA5B00E00D8E5F818B011C102AD74D6DD6DEE3D56C5D9F68B8` | ordinary ignored bytecode consistent with project-local imports |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,368,945 | `0108D057869B187E2A72EDD7DF23403343B0F56EFDED13E337B6D21CF847D3EB` | ordinary ignored bytecode consistent with project-local imports |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,247,334 | `EE89122F638ABE6A7C39898B354BCF0E53BFF9F87AB4C849A78E63B18F69D432` | ordinary ignored bytecode consistent with project-local imports |

These retained files are not Candidate 76 evidence. Exact writer attribution is
not required for the outcome and is not claimed beyond the statements above.
The full coverage stage never started. The pre-existing root `.coverage`
remains 1,277,952 bytes at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
The dependency lock remains 133,394 bytes at SHA-256
`7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`.
The project-local `.venv` remains 13,809 files / 406,412,876 bytes with zero
reparse entries and no file written during the attempt window. No dependency
or environment change was requested or performed.

No write under `data` was detected. The latest in-root data-file timestamp
remains `2026-09-08T21:10:19.6722115-04:00`, before this attempt, at
`data/synthetic/incremental-rehearsal/ir-r1-freeze-proof/data/manifests/raw-inventory/activations/000002.json`.
The warehouse was not freshly byte-hashed after the run, so no stronger post-
run warehouse identity claim is made.

No outside-root audit, network or source contact, live raw/private access,
`M:` access, dependency or environment change, elevation, or real host-
security action was performed. Project-local governance and terminal evidence
support `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`; this is
not represented as host-forensic proof.

No project source, candidate, dependency, lock, raw, private, warehouse, or
prior-evidence byte was intentionally modified by the execution. Within the
project, only ordinary synthetic evidence, pytest cache, and ignored bytecode
were created or updated before this governance record.

## Terminal disposition and correction boundary

Candidate 76 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security, dependency success, all 69 focused selectors, 40 narrow
terminals, and eight expected containment failures do not satisfy the mandatory
complete gate. Candidate 76 has no runtime approval and no executable
authority. No retry, workaround, alternate command, direct entry, selector-
only run, diagnostic invocation, or reconstruction of missing downstream
evidence is authorized.

Any correction is a distinct future Candidate 77 or later bounded offline
action. It must admit and independently verify Candidate 76's exact twentieth
aggregate in every established preservation representation, update the exact
totals, correct the cleanup-ready definition-before-use ordering, add an exact
regression for that ordering, and repin every affected identity while
preserving all unrelated runtime invariants. The distinct candidate must
receive a new exact freeze and fresh independent exact-byte review, followed
by explicit acceptance and a separately committed one-attempt execution
decision before any runtime action. This outcome record does not authorize
that correction or any execution.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases
6–11 remain unauthorized.
