# IR-S1 Replacement Full Candidate 59 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-05`
**Exact attempt start:** `2026-10-05T07:36:05.352-04:00`
**Post-stop audit:** `2026-10-05T07:52:11.285-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `108ee14a06977d1414fb3d1e769593c17b6c741a`
**Accepted candidate parent:** `e03b047c8a92f34464975fde48899a072403b87d`
**Accepted candidate tree:** `4b9a3367eb3858f08688b4d7fd940ffde1c04b8d`
**Acceptance commit:** `aed39dbad6147accdef2b8c51d394120a7acf3ce`
**Authorization commit:** `788d8b72129cf41b7f854b762b522d050855aacb`
**Authorization tree:** `73654b1ef6ac758ebb53b013aba70202d35b8073`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `EB5F7862C0A677EB6C72F3DF20C3404A5B1C0DEE7813090C64B09BEF4C2997EC`
**Accepted normalized phase template:** 215,690 bytes / SHA-256 `3028F0776EFCEC5389B1D41EC8F57B85CEAF863EFDF666C4F9E5AA8A905FC4D3`
**Authorized phase document:** 215,804 bytes / SHA-256 `E1ACC4D0F06AB5B37FADFF9719A096B1BE381B632D83FB1CE14ACA6205AE321F`
**Command exit code:** `1`
**Runner-reported elapsed time:** `788.3 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 26_PASSED / 42_FAILED / 68_SELECTED`
**Observed severity:** `FIVE_P1 / ZERO_P2 / ZERO_P3 / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 59's one-attempt authority was consumed at
that point. Candidate 59 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- the exact project root and clean authorization commit
  `788d8b72129cf41b7f854b762b522d050855aacb` at `HEAD`;
- all nine accepted ordinary Git blob and worktree identities and the exact
  1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 215,804-byte phase document,
  and exact 215,690-byte normalized phase template;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, and reparse entries;
- all eight preserved failed-attempt aggregates as the only 344 boundary
  roots, totaling 4,475 files and 14,984,245 evidence bytes;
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
Tracked files: 487; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
42 failed, 26 passed in 661.22s (0:11:01)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

The existing read-only pytest cache reconciles the exact 42 failed IR-S1 nodes:
30 exact-entry scenario nodes, four invariant-specific bounded-failure nodes,
two parent-death nodes, one inventory-seal node, one determinism node, one
replay node, one reparse node, and the two mandatory static selectors described
below.

## Candidate 59 failure evidence

The attempt added exactly 49 flat ordinary state roots with 1,185 files
totaling 4,242,876 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 262,030 UTF-8 bytes at SHA-256
`6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D`.
The manifest method independently reproduced Candidate 57's recorded exact
257,582-byte manifest and digest.

Exactly 45 roots contain `mrie.ir_s1_boundary_tool_failure.v2` /
`FAIL_SYNTHETIC` failure records. Their exact diagnostic split is:

| Roots | Failure detail | Stage | Exception | Message SHA-256 |
| ---: | --- | --- | --- | --- |
| 27 | `BOUNDED_BROKER_FAILURE` | `CONTINUOUS_CHILD_MONITORING` | `System.Management.Automation.RuntimeException` | `122796D564DFB42AF39893BC0104E8531FB349F6BA153412AB3495C829021E17` |
| 10 | `BOUNDED_BROKER_FAILURE` | `TERMINATE_AND_CLEANUP` | `System.Management.Automation.MethodInvocationException` | `2AC6C636F35FBE69672E51C2C82237B45D987A40AEE9E0DC9232EB1F37A5D8E1` |
| 1 | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `System.InvalidOperationException` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` |
| 1 | `BOUNDED_BROKER_FAILURE` | `COMMAND_COMPLETION_HANDOFF` | `System.Management.Automation.MethodInvocationException` | `2AC6C636F35FBE69672E51C2C82237B45D987A40AEE9E0DC9232EB1F37A5D8E1` |
| 1 | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.ParameterBindingValidationException` | `71D8EAD76D7746670D5F5EE0476F850317D5F6657000794545B85C723BFE062C` |
| 1 | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.RuntimeException` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` |
| 1 | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `System.InvalidOperationException` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` |
| 1 | `JOB_RECONCILIATION_NONCONVERGENCE` | `CONTINUOUS_CHILD_MONITORING` | `System.Management.Automation.RuntimeException` | `122796D564DFB42AF39893BC0104E8531FB349F6BA153412AB3495C829021E17` |
| 1 | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `System.Management.Automation.RuntimeException` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` |
| 1 | `UNEXPECTED_EVIDENCE_ARTIFACT` | `CONTINUOUS_CHILD_MONITORING` | `System.Management.Automation.RuntimeException` | `122796D564DFB42AF39893BC0104E8531FB349F6BA153412AB3495C829021E17` |

The four remaining roots contain valid narrow
`mrie.ir_s1_boundary_tool_rehearsal.v6` / `PASS_SYNTHETIC` terminals:

| Scenario | Terminal reason |
| --- | --- |
| `mutate_then_throw` | `MUTATE_THEN_THROW_CONTAINED` |
| `parent_death_after_barrier` | `COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED` |
| `parent_death_before_barrier` | `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED` |
| `stale_state` | `STALE_STATE_REJECTED` |

All four terminate and reconcile the Job Object to zero and preserve the
no-network, no-host-mutation, no-protected-access, no-elevation, and
not-granted/unconsumed authority assertions. Only `mutate_then_throw` and
`stale_state` produced narrow rehearsal-output manifests. No ordinary success
scenario completed a rehearsal-output manifest.

## Five reconciled P1 classes

### P1 — post-resume process-tree cardinality was incorrectly frozen at one

`Invoke-ContinuousChildMonitoring` correctly classifies a Job Object active
count of zero as child exit, but then rejects every other count except exactly
one. Exact-one is valid while the primary synthetic child is suspended and is
already enforced by both coordinator and broker before resume. After resume,
however, the non-breakaway Job Object governs the complete child process tree;
the preserved diagnostic proves the post-resume count was positive and not
one. Twenty-nine roots failed with message `Continuous monitoring observed an
invalid active-process count.` rather than reaching their governed outcomes.

Candidate 60 must preserve the exact-one pre-resume check and fatal query
errors, classify zero as exit, and admit any positive post-resume count as an
active contained process tree. This is P1 because it blocks the nominal
ordinary proof and most mandatory scenarios.

### P1 — retained process-image revalidation was not exit-aware

`MrieIrS1BoundChild.RevalidateIdentity()` always calls
`QueryFullProcessImageName`, including after a retained process handle has
become signaled. Windows retains the handle and creation identity after exit,
but that image query can fail with Win32 error 31, `A device attached to the
system is not functioning`. Eleven roots preserve that exact failure at
`TERMINATE_AND_CLEANUP` or `COMMAND_COMPLETION_HANDOFF`, masking their governed
outcome and preventing terminal publication.

Candidate 60 must always revalidate the retained handle and creation FILETIME;
query and compare the image while the handle is active; and, after a signaled
exit or a race in which the image query loses to exit, retain the already
captured image identity while rejecting wait failures or any creation-identity
change. `RevalidateActiveIdentity()` must continue to require the active wait
state. This is a distinct P1 because it blocks valid completion and cleanup
paths.

### P1 — descriptor-mutation fixture copied null property values

The coordinator's `command_descriptor_mutation` fixture copied an ordered
dictionary through `PSObject.Properties`. Its published descriptor retained
the expected keys but set every field except the deliberately changed
`arguments` array to null. The broker therefore stopped on a mandatory
parameter's null-value binding before it could produce the governed command-
descriptor mismatch. Candidate 60 must clone through the dictionary's exact
keys and indexed values, mutate only `arguments`, and leave the original
descriptor digest unchanged so the intended mismatch is rejected with the
frozen bounded message.

### P1 — strict-UTF8 source inventory was stale

Mandatory selector
`test_ir_s1_security_initializes_strict_utf8_before_canonical_use` required
exactly three raw `$utf8.GetBytes` occurrences in `scripts/security_check.ps1`.
Candidate 59 contains six legitimate occurrences: three executable uses and
three bounded broker-diagnostic source-contract or verifier occurrences
retained from Candidate 58. The stale count failed before the ordering checks.
Candidate 60 must bind all six exact contexts rather than merely changing an
unexplained raw count.

### P1 — retained-inventory counterfactual admitted multiline fresh enumeration

The mandatory Candidate 55 behavioral-binding test replaces the retained
`$allEvidencePaths` validation loop with a fresh
`Directory.EnumerateFiles(` call whose `$stateDirectory` argument begins on
the next line. `_candidate55_boundary_pre_read_inventory_is_exact()` rejected
only the contiguous spelling `EnumerateFiles($stateDirectory`, so it returned
true for the unsafe multiline mutation and the required negative assertion
failed. Production used the retained inventory correctly. Candidate 60 must
make all fresh boundary/state enumeration prohibitions whitespace-tolerant and
retain a unique positive binding to the governed retained-inventory loop.

These five classes reconcile all 42 focused-gate failures. No P2 or P3 finding
remains after severity reconciliation. Downstream behavior remains
`DATA_INSUFFICIENT` until a distinct corrected candidate is frozen, reviewed,
accepted, separately authorized, and run.

## Preserved evidence totals

All eight earlier aggregates remain exact and unchanged at 344 roots, 4,475
files, and 14,984,245 evidence bytes. Candidate 59 is the ninth distinct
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

The boundary therefore contains exactly 393 preserved roots, 5,660 files, and
19,227,121 evidence bytes. None is a complete successful ordinary rehearsal
proof.

## Post-attempt identity, residue, and process reconciliation

All nine accepted Candidate 59 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, Git remained clean at the
authorization commit, and the normalized phase template remained exact after
substituting the terminal lifecycle line.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero nested Candidate 59 directories, zero loose boundary files, zero
root `.mrie-ir-s1-focused-*` files, and no `.mrie-coverage-check.json`.

The 49 roots contain 137 unique numeric process identifiers across retained
broker, coordinator, and child records. A final liveness snapshot at
`2026-10-05T08:04:00.0847538-04:00` found zero live numeric matches. Earlier
numeric matches were explicitly rejected as PID reuse by their differing
creation timestamps. No Candidate 59 process identity survives.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Candidate 45 historical failure context

Candidate 45 failed because its create-once publishers exposed final pathnames
before their bytes were completely written, durably flushed, and closed,
while peer readers explicitly permitted the live writer. A valid scheduler
interleaving could therefore expose zero-length, prefix-only, or pre-flush
bytes. Candidate 59 retained Candidate 46's correction: write and flush only
to a same-directory `.pending` name, close the writer, publish with a
no-replace `MOVEFILE_WRITE_THROUGH` atomic move, then retain only the strict
final read identity. Candidate 59's failure is unrelated to that preserved
atomic-publication correction.

## Terminal disposition and correction boundary

Candidate 59 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's controlling instruction to continue reversible project-local
Phase 3 work until completion unless an irreversible or difficult-to-reverse
action is required, a bounded Candidate 60 Tier 3 correction may preserve all
nine exact aggregates, correct only the five P1 classes above, rotate and repin
the governed lifecycle and affected exact identities, perform only static and
parse checks, and freeze a new candidate for fresh independent exact-byte
review.

That continuation creates no Candidate 60 acceptance or execution authority.
Candidate 60 may not run any test, gate, Doctor, project entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real host-
security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier 1
actions remain unauthorized.
