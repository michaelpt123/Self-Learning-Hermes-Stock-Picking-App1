# IR-S1 Replacement Full Candidate 64 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-10`
**Final preflight timestamp:** `2026-10-10T11:13:08.107-04:00`
**Agent-recorded launch minute:** `2026-10-10T11:13-04:00` (seconds were not separately captured; no finer precision is claimed)
**Post-stop audit:** `2026-10-10T11:30:06.056-04:00`
**Final evidence reconciliation:** `2026-10-10T11:36:42.871-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `1d822329429b8df3382d1376955b32b8a3d42e6a`
**Accepted candidate parent:** `ab962efbe6f206299cc062f0decc8bb02ff805ab`
**Accepted candidate tree:** `42d685203c8eae34b97c51991ad65d1ac3ba8ad1`
**Acceptance commit:** `77d3a90a9105f22c0dcbccb07715705414c1171a`
**Authorization commit:** `b807d5068f930472e1d3be931867ca37b8879c43`
**Authorization tree:** `1e9b0a52ac9bf35673bb00e3d1ebc0ee0716e98b`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`
**Accepted normalized phase template:** 225,740 bytes / SHA-256 `9C426B1C320D1A319901EEF1FEFC78972BD86D2718E6EBD837D93294F48C01EE`
**Authorized phase document:** 225,854 bytes / SHA-256 `133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2`
**Command exit code:** `1`
**Runner-reported elapsed time:** `951.8 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 54_PASSED / 14_FAILED / 68_SELECTED`
**Focused-gate duration:** `789.46 seconds`
**Reconciled findings:** `TWO_CONFIRMED_P1 / THREE_CONFIRMED_P2 / ONE_UNRESOLVED_MANDATORY_BLOCKER / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 64's one-attempt authority was consumed at
that point. Candidate 64 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- the exact project root and clean authorization commit
  `b807d5068f930472e1d3be931867ca37b8879c43` at `HEAD`;
- the authorization parent and tree, all nine accepted ordinary Git blob and
  worktree identities, and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 225,854-byte phase
  document, exact 225,740-byte normalized phase template, all seven lifecycle
  substitutions, and the frozen lifecycle, semantic, and source fingerprints;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 64 state roots, and reparse entries;
- all eleven preserved failed-attempt aggregates as the only 490 boundary
  roots, totaling 8,211 files and 29,017,107 evidence bytes, with every
  aggregate's exact compact manifest independently rehashed;
- Candidate 62's exact 29 terminal / 19 failure / zero incomplete split;
- the 133,394-byte dependency lock at SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
  and
- the project-local ordinary `.venv`, CPython 3.12.10, all 65 locked
  distributions, the expected editable MRIE binding, and required launchers.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 503; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
54 passed / 14 failed in 789.46 seconds
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The orchestration display was truncated; no complete raw terminal transcript
is claimed. The runner reported that the original output comprised 590 lines
and approximately 8,520 tokens, but only a partial display was retained. The
known exit, summary, stop point, exact short-test-summary selectors, durable
state roots and final records, ordinary pytest cache, and post-stop filesystem
state support the reconciliation below. Candidate 64 was not rerun to recover
the missing display.

The 14 failed selectors shown in the current run's short summary and retained
in the local pytest cache are:

1. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_mode_is_propagated_through_security_gate`
2. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound`
3. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen`
4. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[success]`
5. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[hung_ordinary_command]`
6. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[fast_schedule_capacity_boundary]`
7. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[delayed_permit_consumption]`
8. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[next_deadline_transition_pause]`
9. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[replayed_lease]`
10. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[duplicate_revalidation]`
11. `tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[child_identity_replay]`
12. `tests/test_ir_s1_boundary_adversarial.py::test_terminal_is_semantically_deterministic_for_equivalent_rehearsals`
13. `tests/test_ir_s1_boundary_adversarial.py::test_create_once_state_and_broker_request_replay_fail_closed`
14. `tests/test_ir_s1_boundary_adversarial.py::test_broker_rejects_non_derived_and_reparse_request_paths`

The pytest cache contains older unrelated failed selectors as historical cache
state. It is not treated as proof that those older selectors ran or failed in
this attempt; only the 14-selector intersection with the visible current-run
summary is attributed to Candidate 64.

## Candidate 64 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,284 files
totaling 4,680,274 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 284,549 UTF-8 bytes at SHA-256
`F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F`.
The same manifest method independently reproduced all eleven earlier aggregate
identities exactly.

Exactly 18 roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records. Their exact diagnostic split is:

| Roots | Failure detail | Stage | Message SHA-256 |
| ---: | --- | --- | --- |
| 10 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `0E88DAD866BE825E2144531BDAC8A9A211DEF7A47623D75E66BAB4C2BC95B2B9` |
| 1 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `47E9ACA1834EBFA3962C9F84401144BD3280812DCA2F0AC5031D94C7B5191F4F` |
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
are expected bounded-failure evidence; their selectors passed. The ten shared
monitor-overrun records and the one non-empty Job Object record support the two
runtime findings below.

The other 30 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Twenty-six
terminal roots contain a rehearsal-output manifest. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest. There are
zero incomplete Candidate 64 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
30 such terminals do not make the candidate successful.

## Reconciled findings

### P1 — completed children were misclassified as monitor overruns

Ten durable roots share the exact `COMMAND_COMPLETION_HANDOFF` diagnostic:
`A monitor overrun occurred outside its exact full-batch adversarial fixture.`
The ordinary success record proves that `command-complete-0001.json` was
already durably admitted, the child had exited, and active process count was
zero before the later overrun observation. The broker nevertheless allowed a
cadence-overrun classification to preempt the already completed child.

This one runtime defect accounts for nine failed selectors: five direct
scenario cases (`success`, `hung_ordinary_command`,
`next_deadline_transition_pause`, `replayed_lease`, and
`duplicate_revalidation`), the `child_identity_replay` bounded-failure case,
equivalent-run determinism over two roots, request replay, and reparse request
rejection. The affected paths failed closed, but ordinary success did not
complete and invariant-specific outcomes were masked.

### P1 — the capacity fixture observed a non-empty Job Object between commands

`fast_schedule_capacity_boundary` durably failed at
`COMMAND_COMPLETION_HANDOFF` with `The Job Object was not empty between
commands.` The fixture's first contained command had emitted its completion
evidence, but the immediate between-command emptiness check observed the Job
Object before convergence. This blocks the required two-command capacity
proof and accounts for one failed selector.

### P2 — the delayed-permit assertion retained an older stage name

The `delayed_permit_consumption` root reached a valid narrow terminal and
durably recorded timeout precedence stage
`AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF_FINAL_ADJACENT_CONSUMPTION` with
`CHILD_EXITED` as the competing terminal signal. The frozen adversarial and
mirrored synthetic assertions still require
`AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF_PERMIT_CONSUMPTION`, while separate
static contracts require the production's final-adjacent terminology. This
stale oracle accounts for one failed selector; it is not a runtime containment
failure.

### P2 — the auxiliary runtime-path AST predicate remained false

`test_ir_s1_mode_is_propagated_through_security_gate` reported only
`('ast.exact',)` as its failed subcontract. The other six named results for
marker singularity and order, reviewed-prefix length and digest, and exact
guard text passed. The retained output does not distinguish a semantic AST
shape mismatch from a parser-side failure, so that narrower inner cause is
`DATA_INSUFFICIENT`. The stale auxiliary predicate accounts for one failed
selector without disproving the exact reviewed prefix or extracted guard text.

### P2 — the isolated security harness omitted a called helper

The behavioral entry-contract harness exited 17 because
`Get-IrS1OrdinalIndexAfter` was not recognized. The full production security
script defines that helper, but the isolated harness embeds the target
`Test-IrS1EntryContracts` function without closing over the helper it now
calls. This is an incomplete test-harness dependency closure and accounts for
one failed selector.

### Unresolved mandatory blocker — exact frozen-contract selector

`test_ir_s1_candidate23_exact_contracts_are_frozen` is confirmed in the
current run's 14-selector failure summary, but the runner truncation removed
its inner assertion and no durable record preserves it. Post-stop static
reconciliation confirmed the 41-record 5,076-byte compact identity, canonical
10,847-byte expanded identity, all three timeout registries, both canonical
serializer comparisons, numbered-template counts, Candidate 64 file identity,
and the corrected `2814...` digest. That evidence does not establish which
remaining assertion failed. Its exact cause and P-level are therefore
`DATA_INSUFFICIENT`; it is preserved as a separate mandatory blocker rather
than merged with another class or assigned a guessed severity.

These two confirmed P1 and three confirmed P2 classes plus one unresolved
mandatory blocker account for all 14 failed selectors without double-counting
cascaded symptoms. No P3 finding is established. Downstream behavior is
`DATA_INSUFFICIENT` because every later gate stage was skipped.

## Preserved evidence totals

All eleven earlier aggregates remain exact and unchanged at 490 roots, 8,211
files, and 29,017,107 evidence bytes. Candidate 64 is the twelfth distinct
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
| **Total** | **538** | **9,495** | **33,697,381** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and process reconciliation

At the post-stop audit, all nine accepted Candidate 64 files remained
byte-for-byte exact, the accepted compact manifest reconstructed exactly, and
Git was clean on branch `main` at authorization commit
`b807d5068f930472e1d3be931867ca37b8879c43`. The authorized phase document
remained 225,854 bytes at SHA-256
`133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2`
and normalized exactly to the frozen template. All eleven prior aggregates
independently rehashed exactly.

Every Candidate 64 root has exactly one final failure or terminal record. All
48 synthetic-cleanup attestations report zero active processes, closed
coordinator preinventory writes, and no synthetic destination remaining. All
48 process-temp attestations report zero active processes and no process-temp
residue. A separate read-only process audit found zero surviving Candidate 64
PowerShell, Python, pytest, or project-referencing processes.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 64 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 538 ordinary state-root
directories and no top-level file. No top-level report file was created or
modified during the attempt. Governed in-root fake-policy evidence remains
only where the terminal/failure contract requires it; it is not loose residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 4,738 bytes at SHA-256
`BEE04C2272C4155B68D60906AE47B0C76790C0DDE2B268894635C8F9B4C66E23`;
`.pytest_cache/v/cache/nodeids` is 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`;
and the five source/test `__pycache__` directories contain 86 files, with the
latest write at `2026-10-10T11:16:07.2955955-04:00`. These are expected
test-run residue, not candidate evidence.

The full coverage stage never started. The pre-existing root `.coverage`
remains 1,277,952 bytes at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`
with its September 8 timestamp. The pre-existing paired coverage file remains
258,048 bytes at SHA-256
`C2E4E7D14B8CFE6DCAA4D773AFA58E761D24F40EE7AE901DCCE1F879E933E886`
with its September 7 timestamp. The warehouse remains 1,060,864 bytes at
SHA-256 `9928271AD0BD52C117FD0B8A7F59393D63869A20EC6BC1407043E7F75C9843E3`
with its August 25 timestamp.

Candidate 64 retained Candidate 46's same-directory `.pending` write, durable
flush and close, staged-identity validation, no-replace
`MOVEFILE_WRITE_THROUGH` atomic publication, and strict final read identity.
Every final record is complete. Candidate 64's findings are distinct from
Candidate 45's historical partial-final-name visibility defect.

No network, DNS, socket, HTTP, provider, or source contact; live raw/private
access; `M:` access; dependency or environment change; elevation or UAC; real
firewall, NetSecurity, BFE, service, profile, or policy-store action; later-
checkpoint action; brokerage connectivity; recommendation; order; or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 64 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed. The truncated runner display does not reopen authority.
No retry, workaround, alternate command, direct entry, standalone security
check, Doctor command, test selector, contract harness, coordinator, broker,
or diagnostic Candidate 64 invocation is authorized.

A future Candidate 65 may address only the two confirmed runtime findings,
three confirmed oracle/harness findings, and the separately unresolved exact-
freeze blocker while preserving all twelve aggregate identities and every
unaffected publication, retention, lifecycle, security, path, coverage, and
authority invariant. That is a separate bounded offline correction action; it
was not performed under Candidate 64's execution authority.

Any future replacement must receive a new exact freeze, fresh independent
GPT-5.6 Sol / Ultra exact-byte review, explicit acceptance, and a separately
recorded one-attempt decision before any execution. Network/source access,
live raw/private data, `M:`, dependency/environment changes, elevation, real
host-security actions, IR-R1, Checkpoint 3C, `IR-A1`, Phases 6–11, and all
Tier 1 actions remain unauthorized.
