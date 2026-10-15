# IR-S1 Replacement Full Candidate 74 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-14`
**Launch timing:** `AFTER_FINAL_PREFLIGHT_2026-10-14T19:04:07.9525157-04:00 / BEFORE_FIRST_RUNNING_CELL_RETURN / EXACT_INSTANT_NOT_RETAINED`
**Earliest Candidate 74 root creation:** `2026-10-14T19:18:18.3734427-04:00`
**Latest Candidate 74 root write:** `2026-10-14T19:30:39.0023526-04:00`
**Post-stop read-only audit:** `2026-10-14T19:31:40.8207094-04:00`
**Governance recording timestamp:** `2026-10-14T19:43:02.5904088-04:00`
**Final host-process audit:** `NOT_PERFORMED / PERSISTED_SCENARIO_ATTESTATIONS_ONLY / HOST_WIDE_COUNT_DATA_INSUFFICIENT`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `4bab2a709733964373ac6a1818cdfceee1fa6980`
**Accepted candidate parent:** `8edb3ef87006b8acc789c163814b3b576df04b57`
**Accepted candidate tree:** `148aa51127ce354193cc6ad3988cdae3764709cf`
**Acceptance commit:** `c05e672f5784f85335ffa7df55696423d0968122`
**Acceptance-commit tree:** `3518d9f6cace2f2fbd128b7b892076257fe5ff05`
**Authorization commit:** `7c7dc19481372e15d40dfa0d4c68bf6c3cbe7e95`
**Authorization parent:** `c05e672f5784f85335ffa7df55696423d0968122`
**Authorization tree:** `4b0ad21207441715e4af07f60e511d8cb4ed0655`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `1667EA4B552A7072705530A75D27AA5C1FB8F1005A94835CB45E9A5C40516F0E`
**Acceptance record:** 9,373 bytes / SHA-256 `A501E11C448BBC0F16446ADDBA9EB8A6DC4CD6DA47551A1982CDAEBC60E2FB88`
**Authorization record:** 14,407 bytes / SHA-256 `B6526B5C2E7639E627E352430E39EDC5B32AF526CA6B21F38B289EEF72ABF42F`
**Static-freeze record:** 18,969 bytes / SHA-256 `E750E1E9D319A31FFCD3214E3622E9000F761413B00AE8B14F77E1A37A38E250`
**Accepted normalized phase template:** 247,590 bytes / SHA-256 `FAD1F9DB27B00D310573F647AC645343D83F7332152273C12E7D29C100DBD6C8`
**Authorized phase document:** 247,704 bytes / SHA-256 `CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7`
**Terminal phase document:** 247,686 bytes / SHA-256 `0A0578352C658EF01FF595C1904AA1E1D3F5AC2CA3BF564A6F20EC5BECA91234`
**Command exit code:** `1`
**Runner-observed wall time:** `1,571.4 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 67_PASSED / 1_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,244.30 seconds`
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
command, direct entry invocation, or retry was added. The exact dispatch instant
was not retained. The timing statement above records only the last completed
preflight reconciliation and the first runner return showing that the command
was active; it is not represented as an independently observed child-process
launch timestamp. Windows PowerShell and project code started, so Candidate
74's one-attempt execution allowance was exercised and closed. Candidate 74
must not be rerun, worked around, substituted, or invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `7c7dc19481372e15d40dfa0d4c68bf6c3cbe7e95` at `HEAD`, with exact parent
  `c05e672f5784f85335ffa7df55696423d0968122` and tree
  `4b0ad21207441715e4af07f60e511d8cb4ed0655`;
- branch `main`, no remote, one registered worktree, no `.gitmodules`, and zero
  gitlinks or submodules;
- all nine accepted ordinary `100644` Git blob and worktree identities and the
  exact 1,176-byte ordered manifest;
- the separately authorized lifecycle line, exact 247,704-byte phase document,
  exact 247,590-byte normalized phase template, and sole lifecycle;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 74 state roots, and reparse entries;
- all eighteen preserved aggregates as the only 826 boundary roots, totaling
  17,641 files and 63,046,793 evidence bytes, with every aggregate's exact
  compact manifest independently reconstructed from filesystem bytes;
- `requirements.lock` at exactly 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
  the dedicated project-local `.venv` with 13,809 files totaling 406,412,876
  bytes and zero reparse entries; and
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
| `tests/test_ir_s1_boundary_adversarial.py` | 486,716 | `ED523AD0505AD0AB12C8A9E7307AB05CF47BCAE874166258641B6E5BFDF63A0B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 589,553 | `7A81D119086E206FE3778262F00A46385CBAC849DA5383A3B0228DD3575F7BF7` |
| `src/mrie/doctor.py` | 103,041 | `47425874DAEF959384728C192769D79116062765D529612B0E2B73534727E1CC` |
| `tests/test_cli.py` | 12,896 | `E5613089242A823FEB912DE695C05DDF57F2D047AE13CA2E5DA961E9C2903A48` |
| `tests/test_doctor.py` | 61,448 | `F4AE484D94F2964901BA1921254DBF098CE2201860B6AA45D6FF3316A3076DE5` |
| `tests/test_ir_s1_synthetic_gate.py` | 736,192 | `E40E4B69DAEC73BB08A608AD8F0A49D4B3A9681BE3081B392E6182C61D3F925D` |

All nine identities and the accepted compact manifest remained exact after the
mandatory stop.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 538; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The 68 frozen focused selectors returned:

```text
67 passed / 1 failed in 1244.30 seconds (0:20:44)
scripts/check.ps1:161
```

The mandatory exit-1 stop reported:

```text
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
```

The failed selector was:

`tests/test_ir_s1_synthetic_gate.py::test_ir_s1_python_harness_has_exact_non_skippable_inventory`

The equality assertion at `tests/test_ir_s1_synthetic_gate.py:14456` compared
the actual top-level synthetic-gate function tuple with the frozen
`expected_synthetic_functions` tuple. The actual tuple contains
`test_candidate_74_governance_corrections_are_durable` at zero-based index 13,
but the expected tuple omits that function. The source therefore has 16
top-level synthetic tests while the frozen selector contract names only 15;
the 53 adversarial selectors remain unchanged, so the frozen complete focused
inventory remains 68 instead of 69. The self-inventory selector detected the
contradiction and failed closed.

The post-focused security check, full offline pytest and branch-enabled
90-percent coverage gate, Ruff, format, strict mypy, module and console
Doctor/warehouse checks, downstream repeated coordinator/broker success
rehearsal, and final security check never started. Each is
`NOT_STARTED / DATA_INSUFFICIENT` and must not be reported as passed.

The retained runner result included the failure summary and traceback needed
for this reconciliation. No rerun was used. This record does not claim an
independent raw terminal transcript beyond the output returned by the runner.

## Candidate 74 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,361 files
totaling 4,908,608 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,341 UTF-8 bytes at SHA-256
`8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443`.

Additional independently reconstructed compact identities are:

| Audit artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Sorted 48-root list | 4,800 | `6D98C457CDAE97EDB198C799F1E997A79B08BBF7CD510C283970FBB0755E79A2` |
| 40-terminal root list | 3,945 | `325A5ED15B5BAC3585CE45A9BA0EBA5D514106DFD103597D37FD3BFE6CF5B839` |
| Eight-failure root list | 856 | `76457967F793265CEDE905E1A6D065447241314A88A21B6444B4209E96E62F8C` |
| 36-output-manifest root list | 3,540 | `96245EA61F79C4BFF6B7B18C3EC2E8FEA2F1EE4FCE3C6516EF634362565DC727` |

Each root-list identity is the compact UTF-8 JSON serialization of the
ordinal-sorted directory-name strings, with no insignificant whitespace or
trailing newline.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `7EFDCEB491B58C927F7551987C025587C86A839DF821728D97771194FBF809A3` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `F3AD541177BD2DF380B4B129F59E2FA17AAC30F4638A495E0BD2FE02DB812519` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `A2AE24C540BFE88F72A79353901BA963B492FC9B59F89137D3478A486F13D7B0` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `37E18170C6E818812BC5C3F673DCAF6B7B6F26211B114FFC78181A21B17174B6` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `41D58DDE6798D6A2A38ED290FC1BA51CA0CC4889179E5F426FB94D047CE4BD5F` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `EB775BF1D45B67E0C69734793118C65A3C2F2EE60CA8A5DC37B1744B96AA7819` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `7784216FE7D0D15B3F3D61F76777E4D82D334A615F229FE88816CC95BC83C959` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `FC0F977A9A7FFA507ACE643DB4C718F4A437180D370AD9905411198D9B413849` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. All 40
have valid evidence inventories covering 1,075 items whose recorded sizes and
hashes match their files. Thirty-six terminal roots contain valid rehearsal-
output manifests. The four parent-loss fixtures intentionally omit the
coordinator-owned output manifest, and all eight expected-failure roots also
omit it. There are zero incomplete Candidate 74 roots and zero roots containing
both final-record types. A narrow terminal proves only that scenario's
contained disposition; 40 such terminals do not make the candidate successful.

All 40 terminals bind `REHEARSE_TOOL`, `PROJECT_LOCAL_FAKE`, and
`SYNTHETIC_ORCHESTRATION_ONLY`. They report no network attempt, connectivity
probe, firewall access, host mutation, protected/source-path access, or
elevation; host and source authority are `NOT_GRANTED`, with consumption false.

All 48 process-temporary and all 48 synthetic-destination cleanup records
report zero active processes and no process-temporary or synthetic-destination
residue. All 41 broker-cleanup records reconcile to zero active processes. The
40 terminal records report `job_terminated=true` and zero active processes
before cleanup. These are persisted scenario-local attestations, not a separate
live host-process audit.

Fake-policy cleanup dispositions comprise 30 exact removals, two no-instance
cases, and nine conservative-residual-retained fixtures. Those nine governed
fixtures retain 17 project-local synthetic fake instances as evidence; they do
not establish real-host residue or mutation and are not described as removed.
Safe non-following traversal found zero nested Candidate 74 directories,
reparse entries, top-level loose boundary files, or `.pending` paths.

## Reconciled finding

### P2 — A new top-level durability test was omitted from the frozen exact inventory

Candidate 74 added
`test_candidate_74_governance_corrections_are_durable` as a sixteenth top-level
test in `tests/test_ir_s1_synthetic_gate.py`, but
`expected_synthetic_functions` remained at fifteen names and the frozen
`scripts/check.ps1` selector list remained at 15 synthetic plus 53 adversarial
selectors. The selected inventory test compares the complete discovered tuple
with the frozen expected tuple and therefore failed safely when it found the
omitted test at actual index 13.

This is one confirmed static focused-inventory/oracle P2, not an observed
production-path P1. The stale expected tuple, absent selector, frozen count of
68, and corresponding freeze claim are manifestations of the same defect, not
separate findings. No P3 finding is established. The 40 expected terminals and
eight expected containment failures are positive narrow evidence, but they do
not override the failed mandatory focused gate. Every downstream gate stage
remains `DATA_INSUFFICIENT`.

## Preserved evidence totals

All eighteen earlier aggregates remain exact and unchanged at 826 roots,
17,641 files, and 63,046,793 evidence bytes. Candidate 74 is the nineteenth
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
| **Total** | **874** | **19,002** | **67,955,401** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61, 63,
71, 72, and 73 were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and cleanup reconciliation

At the first post-stop read-only audit, before the terminal governance edit,
all nine accepted Candidate 74 files remained byte-for-byte exact, the accepted
compact manifest reconstructed exactly, and Git was clean on branch `main` at
authorization commit `7c7dc19481372e15d40dfa0d4c68bf6c3cbe7e95`, parent
`c05e672f5784f85335ffa7df55696423d0968122`, and tree
`4b0ad21207441715e4af07f60e511d8cb4ed0655`. The authorized phase document
remained 247,704 bytes at SHA-256
`CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7`
and normalized exactly to the frozen template. All eighteen prior aggregates
independently rehashed exactly. The sole lifecycle substitution now produces
the frozen 247,686-byte terminal phase document at SHA-256
`0A0578352C658EF01FF595C1904AA1E1D3F5AC2CA3BF564A6F20EC5BECA91234`.

Every Candidate 74 root has exactly one final failure or terminal record. The
persisted cleanup records provide scenario-local evidence of zero active
governed-job processes and no synthetic-destination or process-temporary
residue. No separate live host-process query was run; the final host-wide
process count is therefore `DATA_INSUFFICIENT` rather than inferred from
filesystem evidence.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 74 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, and no `.mrie-coverage-check.json`. The boundary
contains exactly 874 ordinary state-root directories and no top-level file.
Governed in-root fake-policy evidence remains only where a terminal or failure
contract requires it; it is not loose residue.

The focused pytest run created or updated exactly five ignored cache or
bytecode files outside the boundary:

| Artifact | Bytes | SHA-256 | Disposition |
| --- | ---: | --- | --- |
| `.pytest_cache/v/cache/lastfailed` | 3,122 | `AA6392F3E6E0FB7472B8C09BA077B116EA940722F0F506D22170AFE7D2F07713` | 25 entries, including the new failed selector |
| `.pytest_cache/v/cache/nodeids` | 291,078 | `340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36` | content unchanged; timestamp refreshed |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 109,472 | `0A745F4934AA9DE6F4466BB883FA4E25C4F4DDB5517EA523FE679973D8C468F0` | created during the attempt window |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,348,966 | `D7FA254D11DB4B88DFDDF55689A09702937FD9EDF60E97019D507BC8F211FC16` | created during the attempt window |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,219,838 | `0B76BFF51A8F132F1AA48899B910FD4B7A47F8BD7A66E1CB1BAC9EEFC3C20CF5` | created during the attempt window |

These bytecode files are ordinary ignored test-run residue, not candidate
evidence. The full coverage stage never started. The pre-existing root
`.coverage` remains 1,277,952 bytes at SHA-256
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

The exact command necessarily used the authorized Windows PowerShell binary at
`C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`, preserved as
495,616 bytes at SHA-256
`60C9B29843624DD8AF6B6A7B26147753BE6AEEF65098B9A503CC50850AFE410F`.
No prohibited outside-root source or data contact is evidenced, but no
independent host-wide forensic verification occurred. Project governance and
terminal evidence support `NO_TIER_1_AUTHORITY_CREATED /
NO_TIER_1_AUTHORITY_CONSUMED`; this is not represented as host-forensic proof.

No project source, candidate, dependency, lock, raw, private, warehouse, or
prior-evidence byte was intentionally modified by the execution. Within the
project, only ordinary synthetic evidence, pytest cache, and ignored bytecode
were created or updated before this governance record.

## Terminal disposition and correction boundary

Candidate 74 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security and dependency success, 40 narrow terminals, and eight
expected containment failures do not satisfy the mandatory complete gate.
Candidate 74 has no runtime approval and no executable authority. No retry,
workaround, alternate command, direct entry, selector-only run, diagnostic
invocation, or reconstruction of missing downstream evidence is authorized.

Any correction is a distinct future Candidate 75 or later bounded offline
action. If the durability test remains a top-level test, the correction must
place it in the exact synthetic function tuple and frozen selector list,
advance the focused inventory to 16 synthetic plus 53 adversarial selectors
for a total of 69, admit and independently verify Candidate 74's exact
nineteenth aggregate in every established preservation representation, update
the exact totals, and repin every induced identity and claim while preserving
all unrelated production and test invariants. The distinct candidate must
receive a new exact freeze and fresh independent exact-byte review, followed
by new explicit acceptance and a separately committed one-attempt execution
decision before any runtime action. This outcome record does not authorize
that correction or any execution.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred according
to the governed project-local records. No Tier 1 authority was created or
consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases 6–11 remain unauthorized.
