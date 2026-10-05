# IR-S1 Replacement Full Candidate 60 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-05`
**Final preflight timestamp:** `2026-10-05T12:39:59.8263608-04:00`
**Agent-recorded launch minute:** `2026-10-05T12:40-04:00` (seconds were not separately captured; no finer precision is claimed)
**Post-stop audit:** `2026-10-05T12:55:59.1764466-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `066c817329185e71a88130891d12111928c2f92c`
**Accepted candidate parent:** `da4fc64fcc474f7ba3dd49cdfc1423805a083c6b`
**Accepted candidate tree:** `1243d1be1e3a03969e2e7b19a6633ff0395bffff`
**Acceptance commit:** `8df67ef7861e33ff43ee6bd9d7a8302921e9252e`
**Authorization commit:** `7f42b7dd4af7735864dadc22c960c188294f656b`
**Authorization tree:** `3f8997110aed485ff25ca8155c12c45172dd43ed`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `87B26D1092E1BBD319EA66CAD913A69113FC2CE6B4E14BB56D9D0108124A669F`
**Accepted normalized phase template:** 217,560 bytes / SHA-256 `F12012CDA3B9795B3F3ACFF735E6CD22A6F4B892E5F173DB6A141635AE22CD82`
**Authorized phase document:** 217,674 bytes / SHA-256 `6EF4B26F8F984BD1D9C9917CB81EFB1AA3FDA0B9758F247D405FA3DC18CE7AC6`
**Command exit code:** `1`
**Runner-reported elapsed time:** `782.5 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 34_PASSED / 34_FAILED / 68_SELECTED`
**Focused-gate duration:** `646.42 seconds`
**Observed severity:** `FOUR_P1 / ZERO_P2 / ZERO_P3 / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 60's one-attempt authority was consumed at
that point. Candidate 60 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- the exact project root and clean authorization commit
  `7f42b7dd4af7735864dadc22c960c188294f656b` at `HEAD`;
- the authorization parent and tree, all nine accepted ordinary Git blob and
  worktree identities, and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 217,674-byte phase
  document, exact 217,560-byte normalized phase template, all seven lifecycle
  substitutions, and the frozen lifecycle, semantic, and source fingerprints;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 60 state roots, and reparse entries;
- all nine preserved failed-attempt aggregates as the only 393 boundary roots,
  totaling 5,660 files and 19,227,121 evidence bytes, with every aggregate's
  exact compact manifest independently rehashed;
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
Tracked files: 491; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
34 failed, 34 passed in 646.42s (0:10:46)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The existing read-only pytest cache reconciles the exact 34 failed IR-S1
nodes: 26 exact-entry scenario nodes, three invariant-specific bounded-failure
nodes, one inventory-seal node, one determinism node, one replay node, one
reparse node, and one static behavioral-binding node. The four P1 classes
below reconcile all 34 without double-counting cascaded symptoms.

## Candidate 60 failure evidence

The attempt added exactly 49 flat ordinary state roots with 1,233 files
totaling 4,436,611 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 273,022 UTF-8 bytes at SHA-256
`21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D`.
The same manifest method independently reproduced all nine earlier aggregate
identities exactly.

Exactly 32 roots contain `mrie.ir_s1_boundary_tool_failure.v2` /
`FAIL_SYNTHETIC` failure records. Their exact diagnostic split is:

| Roots | Failure detail | Stage | Exception | Message SHA-256 |
| ---: | --- | --- | --- | --- |
| 26 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `System.Management.Automation.RuntimeException` | `8AB6BDDC9E4C78252856B56484E7A0714521C22F092CEA76B83D3E8B79FDAAC6` |
| 1 | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `System.InvalidOperationException` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` |
| 1 | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.RuntimeException` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` |
| 1 | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.RuntimeException` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` |
| 1 | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `System.InvalidOperationException` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` |
| 1 | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.RuntimeException` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` |
| 1 | `UNEXPECTED_EVIDENCE_ARTIFACT` | `COMMAND_COMPLETION_HANDOFF` | `System.Management.Automation.RuntimeException` | `8AB6BDDC9E4C78252856B56484E7A0714521C22F092CEA76B83D3E8B79FDAAC6` |

Fifteen roots contain valid narrow `mrie.ir_s1_boundary_tool_rehearsal.v6` /
`PASS_SYNTHETIC` terminals:

| Scenario | Terminal reason |
| --- | --- |
| `command_timeout` | `COMMAND_TIMEOUT_CONTAINED` |
| `filter_drift` | `FILTER_DRIFT_CONTAINED` |
| `final_boundary_expiry` | `FINAL_BOUNDARY_EXPIRY_REJECTED` |
| `fingerprint_mismatch` | `FINGERPRINT_MISMATCH_REJECTED` |
| `mutate_then_throw` | `MUTATE_THEN_THROW_CONTAINED` |
| `parent_death` | `COORDINATOR_LOSS_CONTAINED` |
| `parent_death_after_barrier` | `COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED` |
| `parent_death_after_lease` | `COORDINATOR_LOSS_AFTER_LEASE_CONTAINED` |
| `parent_death_before_barrier` | `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED` |
| `profile_drift` | `PROFILE_DRIFT_CONTAINED` |
| `rule_drift` | `RULE_DRIFT_CONTAINED` |
| `service_drift` | `SERVICE_DRIFT_CONTAINED` |
| `skipped_revalidation` | `SKIPPED_REVALIDATION_REJECTED` |
| `stale_lease` | `STALE_LEASE_REJECTED` |
| `stale_state` | `STALE_STATE_REJECTED` |

Every terminal records `job_terminated = true`. Two remaining roots,
`fast_schedule_capacity_boundary` and `job_reconciliation_nonconvergence`,
contain neither `failure.json` nor `terminal.json`. Their retained evidence
and stop records make the two causes below exact; neither is a partially
published final record.

## Four reconciled P1 classes

### P1 — the frozen first monitoring cadence was not feasible

Twenty-eight roots published `monitor-overrun-observed-0001.json`, and every
one records `last_admitted_cadence_sequence = 0`. The first scheduled
observation was reached 307.976–352.256 milliseconds after its scheduled
instant against the frozen 50-millisecond interval. The fail-closed overrun
path correctly terminated the contained child with exit 409, but the
subsequent minimum-sample check ran before `MONITOR_OVERRUN` disposition.
Twenty-seven roots then failed with `Continuous monitoring did not obtain the
frozen minimum sample count.`; `command_timeout` was the sole overrun root to
reach its governed terminal.

This single class accounts for 31 failed nodes, including cascaded stage
mismatches in `child_identity_replay` and `unexpected_evidence_artifact`.
Candidate 61 must make the genuine monitoring cadence feasible and
deterministic while retaining both fail-closed overrun behavior and the frozen
minimum-sample proof. Merely exempting `MONITOR_OVERRUN` from the minimum
sample check would allow incidental zero-sample overruns to masquerade as the
forced adversarial outcome and is not a valid correction.

### P1 — the behavioral-binding harness translated copied source to CRLF

The full initial security check passed the exact Candidate 60 worktree. Direct
static evaluation also found the required descriptor clone exactly once, the
pre-resume exact-one Job Object binding exactly three times, and no forbidden
`$commandDescriptor.PSObject.Properties` spelling. The isolated behavioral
harness nevertheless failed with `IR-S1 coordinator does not preserve the
exact suspended-child descriptor or sole-member binding.`

The harness reads source with Python newline normalization, writes copied
coordinator and broker source with `Path.write_text(..., encoding="utf-8")`
and no `newline` argument, but writes the harness itself with `newline="\n"`.
On Windows the copied source becomes CRLF while the embedded PowerShell
`$descriptorCloneText` here-string remains LF. Its exact escaped match is
therefore zero only inside the harness. Candidate 61 must preserve LF when
writing both copied source files and bind that transport property in the
existing AST/transport regression.

### P1 — the coordinator called an undefined predecessor-hash helper

`fast_schedule_capacity_boundary` completed command 1's 200 samples and 20
batches, then issued command 2's deadline and lease. At coordinator line 2785,
the two-command predecessor check called `Get-FileSha256`, which is defined in
the broker but not in the coordinator. The exact stop request preserves a
`CommandNotFoundException` at `ORCHESTRATE_REHEARSAL`, with message SHA-256
`B655B82C7393075E0F8268F8A86CAC5B01764746B18128E2DDF66B9E61C2FCD3`.
The root consequently has neither terminal nor failure.

Candidate 61 must hash the five retained predecessor identities using the
coordinator's existing exact retained byte-read plus `Get-Sha256Hex` path, or
introduce and fully bind an equivalent helper without weakening retained
identity verification.

### P1 — equal reconciliation and coordinator wait bounds lost the failure record

In `job_reconciliation_nonconvergence`, the first-cadence overrun entered
termination-first reconciliation before publishing overrun evidence. The
fault fixture held the active count at one for the exact 5,000-millisecond
reconciliation bound after the child had been terminated with exit 409. The
coordinator observed exit 409, published command output, emitted a stop request
whose message SHA-256 is
`CC14B271E8C810EB65BD00F1CD53E95889E7204520C957096BF5D95C1E9AA3D5`,
and waited exactly the same 5,000 milliseconds for the broker.

The broker could not complete its full bounded wait, throw, catch cleanup, and
durable failure publication inside an equal outer wait. Coordinator teardown
therefore preempted it at the five-second boundary. The root has no overrun
record, command-complete record, broker/fake cleanup, failure, or terminal,
while coordinator process and synthetic cleanup were published. This equal-
timeout composition remains unsafe even when the cadence defect is corrected.
Candidate 61 must give the broker a strictly sufficient bounded publication
window or otherwise durably publish the nonconvergence failure before
coordinator teardown.

These four classes reconcile all 34 focused-gate failures. No P2 or P3 finding
remains after severity reconciliation. Downstream behavior remains
`DATA_INSUFFICIENT` until a distinct corrected candidate is frozen, reviewed,
accepted, separately authorized, and run.

## Preserved evidence totals

All nine earlier aggregates remain exact and unchanged at 393 roots, 5,660
files, and 19,227,121 evidence bytes. Candidate 60 is the tenth distinct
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

The boundary therefore contains exactly 442 preserved roots, 6,893 files, and
23,663,732 evidence bytes. None is a complete successful ordinary rehearsal
proof.

## Post-attempt identity, residue, and process reconciliation

All nine accepted Candidate 60 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, Git remained clean at the
authorization commit, and the normalized phase template remained exact after
substituting the terminal lifecycle line.

Every one of the 1,233 Candidate 60 evidence files parses as JSON. Safe
non-following traversal found zero reparse entries, zero `.pending` paths,
zero zero-length files, zero nested Candidate 60 directories, zero loose
boundary files, zero root `.mrie-ir-s1-focused-*` files, and no
`.mrie-coverage-check.json`. A scoped process command-line snapshot found no
process referencing the authorized project root. No Candidate 60 process
survives.

Candidate 60's same-directory atomic-publication correction was not implicated:
writers retained `.pending` staging, durable flush, staged-identity validation,
close-before-publication, no-replace `MOVEFILE_WRITE_THROUGH`, and strict final
read identity. Every failure or terminal record that was reached is complete.
The two missing lifecycle records result from the undefined helper and the
broker/coordinator timeout race, not partial final-name visibility.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Candidate 45 historical failure context

Candidate 45 failed because its create-once publishers exposed final pathnames
before their bytes were completely written, durably flushed, and closed,
while peer readers explicitly permitted the live writer. A valid scheduler
interleaving could therefore expose zero-length, prefix-only, or pre-flush
bytes. Candidate 60 retained Candidate 46's correction: write and flush only
to a same-directory `.pending` name, close the writer, publish with a
no-replace `MOVEFILE_WRITE_THROUGH` atomic move, then retain only the strict
final read identity. Candidate 60's four failures are unrelated to that
preserved correction.

## Terminal disposition and correction boundary

Candidate 60 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's controlling instruction to continue reversible project-local
Phase 3 work until completion unless an irreversible or difficult-to-reverse
action is required, a bounded Candidate 61 Tier 3 correction may preserve all
ten exact aggregates, correct only the four P1 classes above, rotate and repin
the governed lifecycle and affected exact identities, perform only static and
parse checks, and freeze a new candidate for fresh independent exact-byte
review.

That continuation creates no Candidate 61 acceptance or execution authority.
Candidate 61 may not run any test, gate, Doctor, project entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real host-
security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier 1
actions remain unauthorized.
