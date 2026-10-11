# IR-S1 Replacement Full Candidate 67 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-11`
**Launch timestamp:** `2026-10-11T10:23:47.334-04:00`
**Latest Candidate 67 evidence write:** `2026-10-11T10:47:09.7963862-04:00`
**Post-stop read-only audit:** `2026-10-11T10:56:12.725-04:00`
**Final host-process audit:** `NOT_OBTAINED / SANDBOX_RUNNER_FAILED_BEFORE_POWERSHELL_START`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `dea0c2c3888a1807a93171c03b10ab03a4ad631d`
**Accepted candidate parent:** `5cf6dfbd1f875bf5f2e53670810a91a4661120c6`
**Accepted candidate tree:** `2c06cdeb915e6adc8f0a1f9f6c3ba88764d27470`
**Acceptance commit:** `a4ed2954025435781257b0425597d49604e48e1e`
**Authorization commit:** `4db71367c912ae4f051f9f96ad519df147f8f942`
**Authorization parent:** `a4ed2954025435781257b0425597d49604e48e1e`
**Authorization tree:** `13fa9f8beb442340472e9c430ff8869cfbf75564`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `726BF9C064BCE1E50B03C83152B98D173989828837573B0968AEF2EC5F39EDDE`
**Acceptance record:** 10,377 bytes / SHA-256 `4B76F83CF910A7A1727FB288936DC5F5663A452D653A128198D5C042A1FE84B9`
**Authorization record:** 13,280 bytes / SHA-256 `53B425D0D59649C3340F5EDB16EB30F97E96ED666664409029A5299D37762397`
**Accepted normalized phase template:** 234,844 bytes / SHA-256 `C6CAD956F865F6C4D04F03A965B6B1C54883DA5B5939FC5511B8CF00A8826108`
**Authorized phase document:** 234,958 bytes / SHA-256 `89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402`
**Terminal phase document:** 234,940 bytes / SHA-256 `56755D6B134F27030934F49E2A69E0DBAC7D8E88FCD8B69C1D04DBF25B640D23`
**Command exit code:** `1`
**Runner-reported elapsed time:** `1,399.5 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 65_PASSED / 3_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,220.09 seconds`
**Reconciled findings:** `ZERO_CONFIRMED_P1 / THREE_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

After the mandatory preflight passed, the following exact command ran once
from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, alternate
command, direct entry invocation, or retry was added. Windows PowerShell and
project code started, so Candidate 67's one-attempt authority was consumed at
that point. Candidate 67 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `4db71367c912ae4f051f9f96ad519df147f8f942` at `HEAD`, with exact parent
  `a4ed2954025435781257b0425597d49604e48e1e` and tree
  `13fa9f8beb442340472e9c430ff8869cfbf75564`;
- all nine accepted ordinary Git blob and worktree identities and the exact
  1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 234,958-byte phase
  document, exact 234,844-byte normalized phase template, all seven lifecycle
  substitutions, and the frozen lifecycle, semantic, source, and registry
  fingerprints;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 67 state roots, and reparse entries;
- all fourteen preserved failed-attempt aggregates as the only 634 boundary
  roots, totaling 12,198 files and 43,409,421 evidence bytes, with every
  aggregate's exact compact manifest independently rehashed;
- the dependency lock and dedicated project-local `.venv`, including the
  exact locked external distributions, editable MRIE binding, interpreter,
  and launcher identities; and
- the continuing offline-only authority boundary, with no network, live
  source, raw/private, `M:`, elevation, real host-security, or Tier 1 access.

No repair, substitution, cleanup, deletion, dependency change, or excluded
action was needed or performed before launch.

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

All nine identities remained exact after the mandatory stop.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 515; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
65 passed / 3 failed in 1220.09 seconds (0:20:20)
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161 with:

```text
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
```

The post-focused security check, full offline pytest and branch-enabled
90-percent coverage gate, Ruff, format, strict mypy, module and console
Doctor/warehouse checks, coordinator/broker success rehearsal, and final
security check never started. Each is `NOT_STARTED / DATA_INSUFFICIENT` and
must not be reported as passed.

The runner reported 3,126 output lines, but its retained display omitted the
middle of the output. No complete raw terminal transcript exists or is
claimed. The exact exit, stop point, failed-selector list, durable state roots
and final records, ordinary pytest cache, and post-stop filesystem inspection
support the bounded reconciliation below. Candidate 67 was not rerun to
recover omitted display.

The three failed selectors were:

1. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound`
2. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen`
3. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`

The ordinary pytest cache contains historical failed-selector keys. Those
keys are not treated as proof that any unlisted selector ran or failed in this
attempt; only the three retained current failures are attributed to Candidate
67.

## Candidate 67 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,361 files
totaling 4,909,771 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,341 UTF-8 bytes at SHA-256
`6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755`.
The compact sorted array of the 48 root names is exactly 4,800 bytes at
SHA-256
`FB8E590169DFC207D8D056AD24580A688CC87A3531F98181C0EC2CB664C7DEA1`.
The same manifest method independently reproduced all fourteen earlier
aggregate identities exactly.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `C818DF0A452D4B448F458DC9E22D23F9A8428D6473092BB123C25968195F8AAA` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `18D47F0FBD17765706CDCD0D750496B2A62AE91BB75BBF29FF22726FD154D378` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `126DFB46732568C11F9B99CC9D318F5D6611620E090F849D04E656429125A229` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `5E333E226468CE7B29B5D928E11E2649A810DD975AD07428112CD5376D268A89` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `E3CBCE9AD907E4BB20D1929184B830D18EC45404373E2D98A1049A151EBA6574` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `32478A1D763F9BC5D8B6AC61BA55903984E2CAAF824EFB2A91066D226332C4B3` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `27F4B74AC0AE3B08A8A29991DE5FE29A0C0736761AAF62DDC349254CB52CE4E4` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `56D04475AB84F9CD1A70317F84C0DE58D50AAB80945A87BBA8F96187249F148E` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
six terminal roots contain rehearsal-output manifests. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest, and all
eight expected-failure roots also omit an output manifest. There are zero
incomplete Candidate 67 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
40 such terminals do not make the candidate successful.

All 48 request payloads and all final records remain limited to
`REHEARSE_TOOL / PROJECT_LOCAL_FAKE / SYNTHETIC_ORCHESTRATION_ONLY`. Forty-
seven governing-identity records use exact manifest SHA-256
`F20CFAABDC1E47BC7535290CBFF5A650A49708354BE1A2FFE4F6C9B549AC67CD`;
the identity-mismatch fixture intentionally uses an all-zero digest. No record
grants network, probe, firewall, host mutation, elevation, or source authority.

All 48 cleanup attestations report zero active processes, closed coordinator
preinventory writes, and no synthetic destination. All 48 process-temp
attestations report zero active processes and no process-temp residue. Safe
non-following traversal found zero nested directories, reparse entries,
top-level loose boundary files, or `.pending` paths in the Candidate 67
aggregate.

## Reconciled findings

### P2 — behavioral-binding oracle failed, with exact mutant case unavailable

The retained selector identity and frozen source bound the most defensible
failure site to the generic assertion at
`tests/test_ir_s1_synthetic_gate.py:11902`:

```python
assert expected_error in completed.stderr
```

The expected diagnostic is `monitor-overrun reconciliation and publication
budgets are not exact`. Candidate 67's relevant mutation cases remain at the
reviewed source sites around lines 11163, 11232, and 11248. Their frozen tuple
contains exactly 111 cases, and the intended anchor is unique. Because the
retained runner display omitted the case-specific stderr and no complete raw
transcript exists, the exact mutant case and actual stderr are
`DATA_INSUFFICIENT`. The failed selector nevertheless establishes a frozen
behavioral-oracle/harness defect, not a confirmed production P1. Candidate 67
was not rerun or invoked diagnostically to narrow it further.

### P2 — parent-death structural helper returned false after exact 158/158 fix

The exact-contract selector's most defensible failing site is
`tests/test_ir_s1_synthetic_gate.py:12452`, where
`_parent_death_cleanup_structure_is_exact(...)` was expected to return true
but returned false. Static reconciliation confirms that the Candidate 67
expected surface contains exactly 158 entries, the actual surface contains
exactly 158 entries, all 158 are unique, and the order matches exactly. The
Candidate 66 self-contradictory 158-versus-157 count is therefore corrected.

The helper collapses several deeper predicates into one boolean result, and
the retained output does not identify which deeper predicate remained false.
That exact inner cause is `DATA_INSUFFICIENT`. The observable failure is a
frozen structural-oracle P2; it does not establish a production-runtime
defect.

### P2 — gate-preservation occurrence counts were not advanced with Candidate 66 evidence

The gate-preservation selector has a directly confirmed stale count at
`tests/test_ir_s1_synthetic_gate.py:14152`: it expects seven occurrences of
`mrie.ir_s1_boundary_tool_failure.v3`, while the exact Candidate 67 source has
eight. Static inspection also identifies two adjacent stale expectations that
the first assertion can prevent pytest from reaching:

- `mrie.ir_s1_broker_failure_diagnostic.v2`: expected 6, actual 7; and
- `mrie.ir_s1_boundary_tool_rehearsal.v8`: expected 4, actual 5.

Candidate 67 correctly added one preserved-evidence occurrence for each schema
while integrating Candidate 66's aggregate, but this oracle retained the old
counts. This is a confirmed static-test P2.

These three P2 classes account for the three failed selectors. No surviving
evidence identifies a production P1, and no P3 finding is established. The 40
expected terminals and eight expected containment failures are positive
narrow evidence that Candidate 66's production P1 correction reached governed
final records, but they do not override the failed mandatory focused gate.
Every downstream gate stage remains `DATA_INSUFFICIENT`.

## Preserved evidence totals

All fourteen earlier aggregates remain exact and unchanged at 634 roots,
12,198 files, and 43,409,421 evidence bytes. Candidate 67 is the fifteenth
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
| **Total** | **682** | **13,559** | **48,319,192** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and process reconciliation

At the post-stop read-only audit, all nine accepted Candidate 67 files remained
byte-for-byte exact, the accepted compact manifest reconstructed exactly, and
Git was clean on branch `main` at authorization commit
`4db71367c912ae4f051f9f96ad519df147f8f942`, parent
`a4ed2954025435781257b0425597d49604e48e1e`, and tree
`13fa9f8beb442340472e9c430ff8869cfbf75564`. The authorized phase document
remained 234,958 bytes at SHA-256
`89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402`
and normalized exactly to the frozen template. All fourteen prior aggregates
independently rehashed exactly.

Every Candidate 67 root has exactly one final failure or terminal record. The
48 cleanup and process-temp attestations provide scenario-local evidence of
zero active processes and no synthetic destination or process-temp residue.
A separate final host-wide process audit was attempted but could not start:
the default sandbox runner returned `CreateProcessAsUserW failed: 5 (Access is
denied.)` before PowerShell launched. No elevation was requested and no
alternate process-inspection mechanism was used. The final host-wide surviving
Candidate 67 process count is therefore `UNKNOWN`; the scenario-local cleanup
attestations must not be overstated as a host-wide observation.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 67 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 682 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where a terminal or failure contract requires it; it is not loose
residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 3,336 bytes at SHA-256
`A8720374C19959B3785BCA7AC5D14147A33FE6208678638BA2BC02EE4B7B8614`.
`.pytest_cache/v/cache/nodeids` is 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`.
The three updated bytecode files are:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 95,855 | `8B86D07B19710C8018A2B0838B5C4BDA0E15D0C344A9BFF6200A63F51BD9A5A7` |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,269,693 | `EE76866041ED7A674325329CD5C5E9152026CF5B33B3B3BE0F7D5BBAE5B6DB47` |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,131,084 | `B327D99F86AD757706ED0961E449FEA6C8158661DF2E337DA7D098A9E5156BC1` |

These are expected test-run residue, not candidate evidence. The full coverage
stage never started. The pre-existing root `.coverage` remains 1,277,952 bytes
at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
No write under `data` was detected during the post-stop filesystem review; the
warehouse was not freshly byte-hashed after the run, so no stronger post-run
warehouse identity claim is made.

No project source, candidate, dependency, lock, environment, governance, raw,
private, warehouse, or prior-evidence byte was intentionally modified by the
execution. Only ordinary synthetic evidence, pytest cache, and bytecode were
created or updated before this governance record.

## Terminal disposition and correction boundary

Candidate 67 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security and dependency success, 40 narrow terminals, and eight
expected containment failures do not satisfy the mandatory complete gate.
Candidate 67 has no runtime approval and no executable authority. No retry,
workaround, alternate command, direct entry, selector-only run, diagnostic
invocation, or reconstruction of missing terminal output is authorized.

Any correction is a distinct future Candidate 68 or later bounded offline
action. It must preserve all fifteen aggregate identities; correct and bind
the three frozen test/oracle failures without changing unrelated production
semantics; receive a new exact candidate freeze and fresh independent exact-
byte review; and require new explicit acceptance plus a separately committed
one-attempt execution decision before any runtime action.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases
6–11 remain unauthorized.
