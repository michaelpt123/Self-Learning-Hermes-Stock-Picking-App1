# IR-S1 Replacement Full Candidate 66 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-10`
**Final preflight timestamp:** `2026-10-10T20:30:22.9103710-04:00`
**Agent-recorded launch minute:** `2026-10-10T20:30-04:00` (seconds were not separately captured; no finer precision is claimed)
**Post-stop audit:** `2026-10-10T20:51:57.1548658-04:00`
**Final process reconciliation:** `2026-10-10T20:54:47.5175132-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `c69020a8aacbf7dd341b9962765c85841ab417d2`
**Accepted candidate parent:** `6070d442e28868a4a2b01f1b6b89c65f44e290c6`
**Accepted candidate tree:** `343eb1dd411c75c364c8bfbc9315239b8ce15292`
**Acceptance commit:** `a56678718edb96a203498278df0a62e9d4c640c0`
**Authorization commit:** `a32a88c4382701ef346bc3f59c0146ef0c65a00f`
**Authorization parent:** `a56678718edb96a203498278df0a62e9d4c640c0`
**Authorization tree:** `f1699171f04a2488fd7825b85c801aa114e51bee`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `D6832B8A083D22218A9BFBC7CD95B2EA133EA993E12B21BF5BE316F53D8B29CD`
**Acceptance record:** 9,339 bytes / SHA-256 `E81325FED3AD92DA7C7CA6AFF73DA6B39FA57B0AA0F81FC6AF2A9BE6B2948EF5`
**Authorization record:** 13,026 bytes / SHA-256 `E964DE15155112D5E6863607998251763389D04ACE9D7D678DEE133D6B4FEC74`
**Accepted normalized phase template:** 231,517 bytes / SHA-256 `CA2792A16A2EDA5DD345E02C14375D71919CB11CC6AD7445748256C56542D010`
**Authorized phase document:** 231,631 bytes / SHA-256 `F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87`
**Terminal phase document:** 231,613 bytes / SHA-256 `FE5E988000A7200235B696EB117FDA190DCF87931C9528768A5D7FE3C583CAE0`
**Command exit code:** `1`
**Runner-reported elapsed time:** `1,257.7 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 65_PASSED / 3_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,176.83 seconds`
**Reconciled findings:** `ONE_CONFIRMED_P1 / TWO_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 66's one-attempt authority was consumed at
that point. Candidate 66 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact project root and clean authorization commit
  `a32a88c4382701ef346bc3f59c0146ef0c65a00f` at `HEAD`, with exact parent
  `a56678718edb96a203498278df0a62e9d4c640c0` and tree
  `f1699171f04a2488fd7825b85c801aa114e51bee`;
- all nine accepted ordinary Git blob and worktree identities, and the exact
  1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 231,631-byte phase
  document, exact 231,517-byte normalized phase template, all seven lifecycle
  substitutions, and the frozen lifecycle, semantic, source, and registry
  fingerprints;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 66 state roots, and reparse entries;
- all thirteen preserved failed-attempt aggregates as the only 586 boundary
  roots, totaling 10,840 files and 38,524,241 evidence bytes, with every
  aggregate's exact compact manifest independently rehashed;
- Candidate 62's exact 29 terminal / 19 failure / zero incomplete split,
  Candidate 64's exact 30 / 18 / zero split, and Candidate 65's exact 36 / 12 /
  zero split;
- the 133,394-byte dependency lock at SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
  and
- the project-local ordinary `.venv`: 15,185 ordinary entries; 13,809 files
  totaling 406,412,876 bytes; canonical file-inventory SHA-256
  `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`;
  CPython 3.12.10; all 65 exact locked external distributions; the expected
  editable MRIE 0.1.0a0 binding; and the 274,424-byte Python launcher at
  SHA-256
  `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`.

No repair, substitution, cleanup, deletion, dependency change, or excluded
action was needed or performed before launch.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,723 | `528B15AD78F1463DEC8932EBDCACDE7DFFF3F9C021071C0ED6435C18517A4D06` |
| `tests/test_ir_s1_boundary_adversarial.py` | 443,685 | `2048AA371CCDE954B6BA1A5B97056BFC15B871356413509307FF592CB65C9562` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 531,619 | `D35AD2B77910E175CD1AD8D059E84C917ECCC8A4880AA7215BCC741563380669` |
| `src/mrie/doctor.py` | 86,706 | `E9F80BDBB9E4954A4596D1497D205E576B53D3AAC6C7F581194E47027856E50F` |
| `tests/test_cli.py` | 12,896 | `E754B19A7712AD826F91A1630041BB7384991C53D7E770E3A70E358389AC1AAC` |
| `tests/test_doctor.py` | 59,354 | `6ADF60948F36548D280E6848C5FC9DC6530F6AC1B6761F8C4C493533F801FAFE` |
| `tests/test_ir_s1_synthetic_gate.py` | 679,084 | `ADD0D235CFA0703336C4EE230596A75BA2FC5768D9029E60E7CF258ADEDF67DC` |

All nine identities remained exact after the mandatory stop.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 511; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
65 passed / 3 failed in 1176.83 seconds (0:19:36)
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The runner display was truncated after identifying 2,695 total output lines;
only 826 display lines plus the exact terminal summary were retained in the
orchestration result. No complete raw terminal transcript is claimed. The
known exit, stop point, retained failed-selector context, durable state roots
and final records, ordinary pytest cache, and post-stop filesystem state
support the reconciliation below. Candidate 66 was not rerun to recover
missing display.

The three failed selectors were:

1. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound`
2. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen`
3. `tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_filter_drift]`

The ordinary pytest cache contains older historical failed-selector keys.
Those keys are not treated as proof that the older selectors ran or failed in
this attempt; only the three retained current failures are attributed to
Candidate 66.

## Candidate 66 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,358 files
totaling 4,885,180 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 300,643 UTF-8 bytes at SHA-256
`5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB`.
The compact ordered array of the 48 root names is 4,800 bytes at SHA-256
`8BC2DB61C8F3D5289ECA1E234E5BCF9659C7769CA9EF72AA40558B8C3250587E`.
The same manifest method independently reproduced all thirteen earlier
aggregate identities exactly.

Exactly nine roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records:

| Scenario | Failure detail | Stage | Message SHA-256 | Disposition |
| --- | --- | --- | --- | --- |
| `continuous_filter_drift` | `BOUNDED_BROKER_FAILURE` | `CONTINUOUS_CHILD_MONITORING` | `4C10642AED5DDFBD93D2C8E7FD552ECE6BC6B79352D435C819BB03696BFEFDCF` | Unexpected P1 evidence |
| `authorization_file_mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | Expected containment |
| `identity_manifest_mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | Expected containment |
| `consumed_record_mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | Expected containment |
| `mutable_backend_replacement` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | Expected containment |
| `unexpected_evidence_artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | Expected containment |
| `command_descriptor_mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | Expected containment |
| `child_identity_replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | Expected containment |
| `job_reconciliation_nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | Expected containment |

The other 39 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
five terminal roots contain rehearsal-output manifests. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest. There are
zero incomplete Candidate 66 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
39 such terminals do not make the candidate successful.

All 48 request payloads and all 39 terminal records remain limited to
`REHEARSE_TOOL / PROJECT_LOCAL_FAKE / SYNTHETIC_ORCHESTRATION_ONLY`. The
terminal host and source authority states are `NOT_GRANTED`, authority-
consumed fields are false, and network, probe, firewall, host-mutation,
protected-path, and elevation fields are false. Eight drift or mutation
scenarios conservatively recorded
fake instances remaining at terminal time; the corresponding exact cleanup
attestations subsequently report complete removal. This is governed
pre-cleanup state, not residue.

## Reconciled findings

### P1 — monitor-overrun validation hard-codes a nonexistent prior gate

The first-command `continuous_filter_drift` path initializes both the global
deadline gate and the active command context's `GateSequence` to zero. The
drift record uses `ORDINARY_MONITORING_DEFERRED`, performs no classification,
and admits no cadence sample. The last admitted cadence sequence is two, but
the root contains no `continuous-revalidation-batch-*` file. No committed
batch therefore increments either gate before the monitor-overrun publication.

After the overrun evidence is durably published, the broker nevertheless
requires both gate values to equal one. Both values necessarily remain zero,
so the exact guard throws `Committed monitor-overrun publication binding is
invalid.` This is a production state-machine defect, not a timing flake.

The durable record shows:

- command issuance at monotonic tick `6222418000953` and a ten-second deadline
  at `6222518000953`;
- the monitor scheduled at `6222434345454`, missed-interval deadline
  `6222439345454`, and observation at `6222439534348`—only 188,894 ticks, or
  18.8894 milliseconds, after that cadence deadline and well before the
  command deadline;
- safe child termination with exit code 409 and zero active processes;
- command-output admission at `6222440212633` with `deadline_expired=false`;
- exact `monitor-overrun-observed-0001.json` SHA-256
  `E777A0763D9ACC8E6CB374FEB97D4C638EF74DCB0BEB73C3F2C495AD1F7FFEF4`;
  and
- exact `failure.json` SHA-256
  `B8534F3110A21986F42B1574F5E238588B1F08A7F81E4B115C5116729BB8F7C4`.

The scenario failed closed and cleanup completed, but its required governed
terminal could not be published. This P1 accounts for the runtime selector.

### P2 — malformed mutation adds `param` to the command inventory

The behavioral-binding selector's tuple item
`broker_committed_failure_flag_inventory_corrupted` inserts
`$script:createOnceCommittedFailure = $true` immediately after the function
opening and therefore before the function's PowerShell `param` block. In that
mutant, `param` is parsed as a command rather than a parameter declaration.
The exact command inventory changes from 81 to 82 unique commands by adding
`param`, with no removal.

The earlier security inventory guard therefore correctly returns exit 17 with
empty stdout and stderr `IR-S1 exact entry path command inventory differs from
the reviewed allowlist.` The loop then incorrectly expects the later message
`monitor-overrun reconciliation and publication budgets are not exact`. The
test fails at its message assertion. This is a malformed static mutation
fixture, not a production-behavior defect.

### P2 — parent-death structural oracle requires both 158 and 157 bindings

The frozen parent-death predicate constructs an exact expected module-binding
surface containing 158 unique entries: 102 assignments and 56 functions. It
first requires the actual surface to equal that exact 158-entry list, then
immediately requires the derived name count and unique count to equal 157.
Those conditions cannot both be true. The predicate therefore returns false
for the accepted exact 443,685-byte adversarial file even though its SHA-256
remains
`2048AA371CCDE954B6BA1A5B97056BFC15B871356413509307FF592CB65C9562`.
This is a stale self-contradictory structural oracle, not a production-runtime
defect.

The one P1 and two P2 classes account for all three failed selectors. No P3
finding is established. Downstream behavior is `DATA_INSUFFICIENT` because
every later gate stage was skipped.

## Preserved evidence totals

All thirteen earlier aggregates remain exact and unchanged at 586 roots,
10,840 files, and 38,524,241 evidence bytes. Candidate 66 is the fourteenth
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
| **Total** | **634** | **12,198** | **43,409,421** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and process reconciliation

At the post-stop audit, all nine accepted Candidate 66 files remained
byte-for-byte exact, the accepted compact manifest reconstructed exactly, and
Git was clean on branch `main` at authorization commit
`a32a88c4382701ef346bc3f59c0146ef0c65a00f`. The authorized phase document
remained 231,631 bytes at SHA-256
`F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87`
and normalized exactly to the frozen template. All thirteen prior aggregates
independently rehashed exactly.

Every Candidate 66 root has exactly one final failure or terminal record. All
48 synthetic-cleanup attestations report zero active processes, closed
coordinator preinventory writes, and no synthetic destination remaining. All
48 process-temp attestations report zero active processes and no process-temp
residue. A separate read-only process audit at
`2026-10-10T20:54:47.5175132-04:00` found zero surviving Candidate 66
PowerShell, Python, pytest, broker, or project-test processes.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 66 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 634 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where the terminal or failure contract requires it; it is not
loose residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 3,358 bytes at SHA-256
`A134841872EE6B594A3F17D8D25DBDDF58A9F9146D3807654D6F3FD68FE8EF48`;
it contains older historical keys plus the exact three current failures.
`.pytest_cache/v/cache/nodeids` remains 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`.
The five source/test `__pycache__` directories contain 86 files, with the
latest write at `2026-10-11T00:31:53.9611836Z`. These are expected test-run
residue, not candidate evidence.

The full coverage stage never started. The pre-existing root `.coverage`
remains 1,277,952 bytes at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
The warehouse remains 1,060,864 bytes at SHA-256
`9928271AD0BD52C117FD0B8A7F59393D63869A20EC6BC1407043E7F75C9843E3`.

Candidate 66 retained Candidate 46's same-directory `.pending` write, durable
flush and close, staged-identity validation, no-replace
`MOVEFILE_WRITE_THROUGH` atomic publication, and strict final read identity.
Every final record is complete. Candidate 66's findings are distinct from
Candidate 45's historical partial-final-name visibility defect.

No network, DNS, socket, HTTP, provider, or source contact; live raw/private
access; `M:` access; dependency or environment change; elevation or UAC; real
firewall, NetSecurity, BFE, service, profile, or policy-store action; later-
checkpoint action; brokerage connectivity; recommendation; order; or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 66 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed. The truncated runner display does not reopen authority.
No retry, workaround, alternate command, direct entry, standalone security
check, Doctor command, test selector, contract harness, coordinator, broker,
or diagnostic Candidate 66 invocation is authorized.

A future Candidate 67 may address only the one confirmed production finding
and two confirmed static-test/oracle findings while preserving all fourteen
aggregate identities and every unaffected publication, retention, lifecycle,
security, path, coverage, and authority invariant. That is a separate bounded
offline correction action; it was not performed under Candidate 66's
execution authority.

Any future replacement requires a distinct exact freeze, fresh independent
exact-byte static review, explicit acceptance, and a separately recorded
one-attempt execution decision before any runtime action. No Tier 1 authority
exists.
