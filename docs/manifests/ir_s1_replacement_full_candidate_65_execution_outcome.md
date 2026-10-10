# IR-S1 Replacement Full Candidate 65 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-10`
**Final preflight timestamp:** `2026-10-10T16:55:36.1345580-04:00`
**Agent-recorded launch minute:** `2026-10-10T16:56-04:00` (seconds were not separately captured; no finer precision is claimed)
**Post-stop audit:** `2026-10-10T17:16:43.9463665-04:00`
**Final evidence and process reconciliation:** `2026-10-10T17:23:01.5013998-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `52c761a5ab67256c1a3a9882ced3e49cd155f059`
**Accepted candidate parent:** `7cd399d1afcbc917b1763f195b82dcde492c5af8`
**Accepted candidate tree:** `962629c4a7ec547b4ad3bbea5513ec00bd343378`
**Acceptance commit:** `b462adaf9c01bc528a1e953bf4a99547d354d3ea`
**Authorization commit:** `0c9ca6cc728ca4b045f03d0404f4666d4c7c81ec`
**Authorization parent:** `b462adaf9c01bc528a1e953bf4a99547d354d3ea`
**Authorization tree:** `f165ae4878862ddb83147ffb89941c79640975ce`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `412824F5D3BC0B57F2583DBA713B5E1E4B823E00C3CEDB4C5B1E55F045E7BD5E`
**Acceptance record:** 10,120 bytes / SHA-256 `76FCFBAFA5ACF002E947E902AECF1EE36B58528797BA9E32C7AEB1F12C798F83`
**Authorization record:** 12,691 bytes / SHA-256 `D0A267DC1D76B8CBF976A9C46B758CB2E499C078EFEA97602CF0211C9294A4E3`
**Accepted normalized phase template:** 229,978 bytes / SHA-256 `979EF1F35C49D5DCBAFC9B034B18207501C790615494B2DDC687E8252F30039E`
**Authorized phase document:** 230,092 bytes / SHA-256 `67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A`
**Terminal phase document:** 230,074 bytes / SHA-256 `46B880681EF6E7F8D627A87C9453B9D114CD888936190FC741472014906247CF`
**Command exit code:** `1`
**Runner-reported elapsed time:** `1,218.2 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 61_PASSED / 7_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,051.07 seconds`
**Reconciled findings:** `TWO_CONFIRMED_P1 / TWO_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 65's one-attempt authority was consumed at
that point. Candidate 65 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact project root and clean authorization commit
  `0c9ca6cc728ca4b045f03d0404f4666d4c7c81ec` at `HEAD`;
- its sole parent and tree, all nine accepted ordinary Git blob and worktree
  identities, and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 230,092-byte phase
  document, exact 229,978-byte normalized phase template, all seven lifecycle
  substitutions, and the frozen lifecycle, semantic, source, and registry
  fingerprints;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 65 state roots, and reparse entries;
- all twelve preserved failed-attempt aggregates as the only 538 boundary
  roots, totaling 9,495 files and 33,697,381 evidence bytes, with every
  aggregate's exact compact manifest independently rehashed;
- Candidate 62's exact 29 terminal / 19 failure / zero incomplete split and
  Candidate 64's exact 30 terminal / 18 failure / zero incomplete split;
- the 133,394-byte dependency lock at SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
  and
- the project-local ordinary `.venv`, its 15,185 ordinary entries, CPython
  3.12.10, all 65 locked external distributions, the expected editable MRIE
  0.1.0a0 project-local binding, and required launchers.

Two earlier versions of the custom read-only preflight checker reported false
negatives when comparing newline-normalized `pyvenv.cfg` and distribution
`METADATA` content. Candidate 65 did not start during either report. The
checker comparison was corrected without changing the environment or any
candidate byte; the complete preflight above then passed. No repair,
substitution, deletion, dependency change, or excluded action was needed or
performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 507; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
61 passed / 7 failed in 1051.07 seconds (0:17:31)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The orchestration display was truncated after identifying 2,794 total output
lines; no complete raw terminal transcript is claimed. The known exit,
summary, stop point, exact short-test-summary selectors, durable state roots
and final records, ordinary pytest cache, and post-stop filesystem state
support the reconciliation below. Candidate 65 was not rerun to recover
missing display.

The seven failed selectors were:

1. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound`
2. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen`
3. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[command_timeout]`
4. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[hung_ordinary_command]`
5. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_cadence_collision]`
6. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[posttermination_observation_failure]`
7. `tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[child_identity_replay]`

The pytest cache contains older unrelated failed selectors as historical cache
state. It is not treated as proof that those older selectors ran or failed in
this attempt; only the seven selectors in the current run's retained short
summary are attributed to Candidate 65.

## Candidate 65 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,345 files
totaling 4,826,860 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 297,613 UTF-8 bytes at SHA-256
`CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D`.
The same manifest method independently reproduced all twelve earlier
aggregate identities exactly.

Exactly 12 roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records. Their exact diagnostic split is:

| Roots | Failure detail | Stage | Message SHA-256 |
| ---: | --- | --- | --- |
| 4 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `7B40585923BF6AAF002CDE1F3D2F38B533399A0EAA4724CAA17EBA1D4559FCCF` |
| 1 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `9116C9E605C3E1536117DED1D05908961E7219B43997342F3C4867D3AB3FCC62` |
| 1 | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` |
| 1 | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` |
| 1 | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` |
| 1 | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` |
| 1 | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` |
| 1 | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` |
| 1 | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` |

The authorization-file mismatch, governing-identity mismatch,
consumed-record mismatch, mutable-backend replacement, command-descriptor
mutation, job-reconciliation nonconvergence, and unexpected-evidence records
are expected bounded-failure evidence; their selectors passed. The four
shared uninitialized-state records and the distinct child-identity replay
record support the two runtime findings below.

The other 36 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
two terminal roots contain a rehearsal-output manifest. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest. There are
zero incomplete Candidate 65 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
36 such terminals do not make the candidate successful.

## Reconciled findings

### P1 — timeout handoff reads an uninitialized pending-admission variable

Four durable roots—`command_timeout`, `hung_ordinary_command`,
`deadline_cadence_collision`, and `posttermination_observation_failure`—share
the exact `COMMAND_COMPLETION_HANDOFF` diagnostic:
`The variable '$script:pendingBatchAdmission' cannot be retrieved because it
has not been set.`

The broker reads `$script:pendingBatchAdmission` under strict mode on every
timeout handoff, but its global state-initialization block never initializes
the variable. Its first possible assignment occurs only after a continuous
batch has been written. Any timeout returned before that batch-staging path
therefore collapses into the generic bounded broker failure instead of
publishing its governed timeout evidence and terminal. This one production
defect accounts for four failed selectors.

### P1 — child-identity replay does not reach its governed rejection

The `child_identity_replay` fixture reuses the first command's already-exited
child tuple for command two. `OpenBoundChild` constructs a retained-child
object whose constructor immediately revalidates process identity; because
that replayed process has exited before an initial image identity was retained,
the low-level check throws `The initial child image identity is unavailable
after exit.` before the intended canonical rejection `The retained child
process identity is stale, replayed, or substituted.` can run.

The command loop also leaves the broker stage at `COMMAND_COMPLETION_HANDOFF`
after command one and does not reset it to `ORCHESTRATE_REHEARSAL` before
binding command two. The escaped low-level message and stale stage are two
symptoms of one governed identity-replay proof failure, not separate findings.
This production defect accounts for the child-replay selector. The affected
path still failed closed.

### P2 — the behavioral mutation retained the pre-Candidate-65 branch text

The behavioral-binding selector tries to mutate the obsolete exact branch
`elseif ($activeProcesses -eq 0)`. Candidate 65 intentionally changed the
production branch and both governed mirrors to
`elseif ($commandCompleteObserved -or $activeProcesses -eq 0)` so durable
completion evidence receives completed-child precedence. The mutation helper
therefore finds zero occurrences before mutant evaluation. This is a stale
test-oracle defect, not a production-behavior defect, and accounts for one
failed selector.

### P2 — the exact-contract AST write inventory omitted the new sample count

The exact-contract selector's redundant whole-module AST Store inventory
expects five subscript writes but omits Candidate 65's intended sixth write,
`command_sample_counts[command_ordinal]`. That write updates and bounds the
per-command sample progression in `_assert_continuous_revalidation`. The
exact-byte wrapper already accepts the current 431,650-byte adversarial file
at SHA-256
`2D45CC96CE46F9FA492ED0B91818D9E3A425933649911B39D98DF13EC59696CA`,
making the later five-item AST allowlist internally inconsistent. This is a
stale structural-oracle defect and accounts for one failed selector.

The two P1 and two P2 classes account for all seven failed selectors without
double-counting cascaded symptoms. No P3 finding is established. Downstream
behavior is `DATA_INSUFFICIENT` because every later gate stage was skipped.

## Preserved evidence totals

All twelve earlier aggregates remain exact and unchanged at 538 roots, 9,495
files, and 33,697,381 evidence bytes. Candidate 65 is the thirteenth distinct
aggregate:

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

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and process reconciliation

At the post-stop audit, all nine accepted Candidate 65 files remained
byte-for-byte exact, the accepted compact manifest reconstructed exactly, and
Git was clean on branch `main` at authorization commit
`0c9ca6cc728ca4b045f03d0404f4666d4c7c81ec`. The authorized phase document
remained 230,092 bytes at SHA-256
`67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A`
and normalized exactly to the frozen template. All twelve prior aggregates
independently rehashed exactly.

Every Candidate 65 root has exactly one final failure or terminal record. All
48 synthetic-cleanup attestations report zero active processes, closed
coordinator preinventory writes, and no synthetic destination remaining. All
48 process-temp attestations report zero active processes and no process-temp
residue. A separate read-only process audit at
`2026-10-10T17:23:01.5013998-04:00` found zero surviving Candidate 65
PowerShell, Python, pytest, broker, or project-test processes.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 65 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 586 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where the terminal/failure contract requires it; it is not loose
residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 3,897 bytes at SHA-256
`F8FE4CB0D9778F35A462366362344E24BE901B9C40730BF6B11E9F47196FEFC7`;
`.pytest_cache/v/cache/nodeids` is 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`;
and the five source/test `__pycache__` directories contain 86 files, with the
latest write at `2026-10-10T16:58:46.7934963-04:00`. These are expected
test-run residue, not candidate evidence.

The full coverage stage never started. The pre-existing root `.coverage`
remains 1,277,952 bytes at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`
with its September 8 timestamp. The warehouse remains 1,060,864 bytes at
SHA-256 `9928271AD0BD52C117FD0B8A7F59393D63869A20EC6BC1407043E7F75C9843E3`
with its August 25 timestamp.

Candidate 65 retained Candidate 46's same-directory `.pending` write, durable
flush and close, staged-identity validation, no-replace
`MOVEFILE_WRITE_THROUGH` atomic publication, and strict final read identity.
Every final record is complete. Candidate 65's findings are distinct from
Candidate 45's historical partial-final-name visibility defect.

No network, DNS, socket, HTTP, provider, or source contact; live raw/private
access; `M:` access; dependency or environment change; elevation or UAC; real
firewall, NetSecurity, BFE, service, profile, or policy-store action; later-
checkpoint action; brokerage connectivity; recommendation; order; or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 65 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed. The truncated runner display does not reopen authority.
No retry, workaround, alternate command, direct entry, standalone security
check, Doctor command, test selector, contract harness, coordinator, broker,
or diagnostic Candidate 65 invocation is authorized.

A future Candidate 66 may address only the two confirmed production findings
and two confirmed static-oracle findings while preserving all thirteen
aggregate identities and every unaffected publication, retention, lifecycle,
security, path, coverage, and authority invariant. That is a separate bounded
offline correction action; it was not performed under Candidate 65's
execution authority.

Any future replacement must receive a new exact freeze, fresh independent
GPT-5.6 Sol / Ultra exact-byte review, explicit acceptance, and a separately
recorded one-attempt decision before any execution. Network/source access,
live raw/private data, `M:`, dependency/environment changes, elevation, real
host-security actions, IR-R1, Checkpoint 3C, `IR-A1`, Phases 6–11, and all
Tier 1 actions remain unauthorized.
