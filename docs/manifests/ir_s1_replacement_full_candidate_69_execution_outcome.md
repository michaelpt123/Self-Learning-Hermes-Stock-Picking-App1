# IR-S1 Replacement Full Candidate 69 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-12`
**Launch timestamp:** `2026-10-12T18:04:56.0156957-04:00`
**Latest Candidate 69 evidence write:** `2026-10-12T18:28:23.8510693-04:00`
**Post-stop read-only audit:** `2026-10-12T18:33:30.9696315-04:00`
**Governance recording timestamp:** `2026-10-12T18:38:08.9665491-04:00`
**Final host-process audit:** `NOT_PERFORMED / PERSISTED_SCENARIO_ATTESTATIONS_ONLY / HOST_WIDE_COUNT_DATA_INSUFFICIENT`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `e5c7c4544838e359bc11c3ce4c992b69f86df9d5`
**Accepted candidate parent:** `711d7bc3f7dcc7015c91bd5a3418ed91940ecc3e`
**Accepted candidate tree:** `1ed910eb3e3524843f47e9ccc57c580d8d4c25e7`
**Acceptance commit:** `f216462f11bbde61d4b31a3a031ce1704e91558f`
**Authorization commit:** `caa32223e19a66f49438ae6008f0990b7f9f4ccb`
**Authorization parent:** `f216462f11bbde61d4b31a3a031ce1704e91558f`
**Authorization tree:** `39ec52efe85cef4fcc2c1e102b78aa6d664e4b77`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `E8D4DF23B9FF5B11D5D3B5506E33F3562D1DD855E7E7761E31928B11441FDB7D`
**Acceptance record:** 10,071 bytes / SHA-256 `1090A96A9B864A26CA7B93C5F35EBD496AD5D62B1A3C95928A2C515666520212`
**Authorization record:** 14,472 bytes / SHA-256 `1C346C5C39C6D4D51AE5619BFFA7A83A0EB5D7A47ACC350D9470D8A0D5E1030D`
**Accepted normalized phase template:** 237,672 bytes / SHA-256 `B4E4A44447F267E6146140323BC4E03343F506F3DA717823122D07496FD5E8DE`
**Authorized phase document:** 237,786 bytes / SHA-256 `B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B`
**Terminal phase document:** 237,768 bytes / SHA-256 `B909DF1A87AEC081A5BB61D6931E5D2829765555D7E4DD2015DF602A5802D85A`
**Command exit code:** `1`
**Runner-reported elapsed time:** `1,403.7 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 67_PASSED / 1_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,301.47 seconds`
**Reconciled findings:** `ZERO_CONFIRMED_P1 / ONE_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

After the complete mandatory preflight passed, the following exact command ran
once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, alternate
command, direct entry invocation, or retry was added. Windows PowerShell and
project code started, so Candidate 69's one-attempt authority was consumed.
Candidate 69 must not be rerun, worked around, substituted, or invoked
diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `caa32223e19a66f49438ae6008f0990b7f9f4ccb` at `HEAD`, with exact parent
  `f216462f11bbde61d4b31a3a031ce1704e91558f` and tree
  `39ec52efe85cef4fcc2c1e102b78aa6d664e4b77`;
- all nine accepted ordinary `100644` Git blob and worktree identities and the
  exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 237,786-byte phase document,
  exact 237,672-byte normalized phase template, and sole lifecycle;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 69 state roots, and reparse entries;
- all sixteen preserved aggregates as the only 730 boundary roots, totaling
  14,919 files and 53,227,262 evidence bytes, with every aggregate's exact
  compact manifest independently reconstructed from filesystem bytes;
- `requirements.lock` at exactly 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
  the dedicated project-local `.venv` with 13,809 files totaling 406,412,876
  bytes, all 65 locked external distributions, the editable project-local MRIE
  binding, CPython 3.12.10, launchers, and zero reparse entries; and
- the pre-existing root `.coverage` at exactly 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

Three independent read-only preflight tracks and root reconciliation agreed.
No repair, substitution, cleanup, deletion, dependency change, or excluded
action was needed or performed before launch.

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

All nine identities and the accepted compact manifest remained exact after the
mandatory stop.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 523; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

All 68 frozen focused selectors completed and returned:

```text
67 passed / 1 failed in 1301.47 seconds (0:21:41)
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred with:

```text
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
```

The failed selector was:

`tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`

Its exact terminal assertion at
`tests/test_ir_s1_synthetic_gate.py:14569` was:

```python
assert security.count('"mrie.ir_s1_boundary_tool_failure.v3"') == 9
```

The frozen `scripts/security_check.ps1` contains ten exact occurrences, so the
selector returned `10 != 9`. `scripts/check.ps1` observed pytest exit 1 and
threw at line 161. Response-file cleanup and environment restoration still
ran. The post-focused security check, full offline pytest and branch-enabled
90-percent coverage gate, Ruff, format, strict mypy, module and console
Doctor/warehouse checks, the downstream full-gate repetition of the
coordinator/broker success rehearsal, and final security check never started.
Each is `NOT_STARTED / DATA_INSUFFICIENT` and
must not be reported as passed.

The runner reported 471 output lines and identified its displayed result as
truncated from an original 7,723-token rendering. No complete raw terminal
transcript exists or is claimed. The exact exit, stop point, retained traceback,
durable state roots, final records, ordinary pytest cache, and post-stop
filesystem audits support the bounded reconciliation below. Candidate 69 was
not rerun to reconstruct omitted display.

## Candidate 69 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,361 files
totaling 4,909,751 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,341 UTF-8 bytes at SHA-256
`F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC`.
The compact sorted array of the 48 root names is exactly 4,800 bytes at
SHA-256 `0CEDF5D21BA96C96D0CB29A2A42273B11207BB4921047A7066A0C9451E38E017`.
The same manifest method independently reproduced all sixteen earlier
aggregate identities exactly after the run.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `D76A23A95C7AE2F7A5579233C8023EEAD0CDB92270682DD37499540C3E02BBC8` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `9822DE724B62C83EA874167D9BCE4AE6E6B75FA983EB495C247E0E12D2433774` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `5C2F01D2E4B54AD26652D71B84282E0DC8D31E8317CF8FB8D426D32E6387C2B2` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `E16AD7FFD5FE5E75B307797247D4A1A4929E8D78A36C608D95112A9D01BD6605` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `48D0F09E82EBD6823C0A73046B4BE74069E94C310AC2140F9ABBCCD1CCFEC919` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `CBF22EE8A5662061B788AAB7C10B7E0C3995E4479E6C49931F354921C75A2974` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `FAA00F24462048C0A50371238105A6A76F6FF668B0410FE389CF54F40EDDCA4B` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `89A0CA7BAE3057478FAE85E1B500F719BB3D1D81FB0C13D1482934AE98434D7D` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
six terminal roots contain rehearsal-output manifests. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest, and all
eight expected-failure roots also omit an output manifest. There are zero
incomplete Candidate 69 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
40 such terminals do not make the candidate successful.

All 48 process-cleanup records report zero active processes and no
process-temp residue. All 48 synthetic-cleanup records report zero active
processes, no synthetic destination, and closed preinventory writes. The 40
terminal records report `job_terminated=true` and zero active processes before
cleanup. All 41 broker-cleanup records report a final active-process count of
zero; the intentional observation-failure fixture records its bounded failed
observation while still recording a final zero count. These are persisted
scenario-local attestations, not a separate live host-process audit.

Fake-policy cleanup dispositions comprise 30 exact removals, two no-instance
cases, and nine conservative-residual-retained fixtures. Those nine governed
fake-instance dispositions are preserved evidence and are not described as
removed. Safe non-following traversal found zero nested directories, reparse
entries, top-level loose boundary files, or `.pending` paths in the Candidate
69 aggregate.

## Reconciled finding

### P2 — Candidate 68 preservation increased the exact source count, but the test oracle remained at nine

Candidate 68's source commit contained exactly nine quoted
`mrie.ir_s1_boundary_tool_failure.v3` occurrences, and its paired static oracle
expected nine. Candidate 69 was required to admit Candidate 68's immutable
aggregate into both preservation sources. The new Candidate 68 verifier at
`scripts/security_check.ps1:7225` therefore correctly adds the tenth quoted
failure-schema check.

All ten Candidate 69 source occurrences have distinct governed roles: three
broker schema-integrity checks; five Candidate 64–68 preserved failure-schema
checks; one required record-contract entry; and one generic preserved-failure
validator. Removing the new source check would weaken the governed preservation
contract. The copied assertion at
`tests/test_ir_s1_synthetic_gate.py:14569` incorrectly remained `== 9` instead
of advancing to `== 10`.

This is one confirmed safe-failing static test/oracle P2, not evidence of a
production P1. No P3 finding is established. The 40 expected terminals and
eight expected containment failures are positive narrow evidence, but they do
not override the failed mandatory focused gate. Every downstream gate stage
remains `DATA_INSUFFICIENT`.

## Preserved evidence totals

All sixteen earlier aggregates remain exact and unchanged at 730 roots,
14,919 files, and 53,227,262 evidence bytes. Candidate 69 is the seventeenth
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
| **Total** | **778** | **16,280** | **58,137,013** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and cleanup reconciliation

At the first post-stop read-only audit, before the terminal governance edit,
all nine accepted Candidate 69 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, and Git was clean on branch
`main` at authorization commit
`caa32223e19a66f49438ae6008f0990b7f9f4ccb`, parent
`f216462f11bbde61d4b31a3a031ce1704e91558f`, and tree
`39ec52efe85cef4fcc2c1e102b78aa6d664e4b77`. The authorized phase document
remained 237,786 bytes at SHA-256
`B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B`
and normalized exactly to the frozen template. All sixteen prior aggregates
independently rehashed exactly. The sole lifecycle substitution now produces
the frozen 237,768-byte terminal phase document at SHA-256
`B909DF1A87AEC081A5BB61D6931E5D2829765555D7E4DD2015DF602A5802D85A`.

Every Candidate 69 root has exactly one final failure or terminal record. The
48 cleanup and process-temp attestations provide scenario-local evidence of
zero active processes and no synthetic destination or process-temp residue.
No separate live host-process query was run; the final host-wide process count
is therefore `DATA_INSUFFICIENT` rather than inferred from filesystem evidence.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 69 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 778 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where a terminal or failure contract requires it; it is not loose
residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 3,127 bytes at SHA-256
`F6F2788CCB66D4C9FB9DB57F405CBED6A1C090EE3CCEF8E546F466BC4BB1B3A5`.
`.pytest_cache/v/cache/nodeids` is 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`.
The three updated bytecode files are:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 98,927 | `5C05DAF878F941588D5D1655CD3BB14E2F667B6C581C5038F27A48E1D813DE10` |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,309,535 | `8E126E396193ED08F1D5C5277178466D25A7C435C19CED4F40CB88E7A4F9B7FA` |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,169,790 | `B810B09E792F5AB1B53522C0ABC39D626B6AAB3260901F896C53C36B155C253B` |

These are expected test-run residue, not candidate evidence. The full coverage
stage never started. The pre-existing root `.coverage` remains 1,277,952 bytes
at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
The dependency lock remains exact, and no dependency or environment change was
requested or performed.

No write under `data` was detected: the latest in-root data-file timestamp
remains `2026-09-08T21:10:19-04:00`, before this attempt. The warehouse was not
freshly byte-hashed after the run, so no stronger post-run warehouse identity
claim is made.

No project source, candidate, dependency, lock, governance, raw, private,
warehouse, or prior-evidence byte was intentionally modified by the execution.
Only ordinary synthetic evidence, pytest cache, and bytecode were created or
updated before this governance record.

## Terminal disposition and correction boundary

Candidate 69 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security and dependency success, 40 narrow terminals, and eight
expected containment failures do not satisfy the mandatory complete gate.
Candidate 69 has no runtime approval and no executable authority. No retry,
workaround, alternate command, direct entry, selector-only run, diagnostic
invocation, or reconstruction of missing terminal output is authorized.

Any correction is a distinct future Candidate 70 or later bounded offline
action. It must preserve all seventeen aggregate identities; correct the
frozen exact-count oracle from nine to ten without removing or weakening the
new Candidate 68 preservation check; preserve every unrelated production and
test invariant; receive a new exact candidate freeze and fresh independent
exact-byte review; and require new explicit acceptance plus a separately
committed one-attempt execution decision before any runtime action.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases
6–11 remain unauthorized.
