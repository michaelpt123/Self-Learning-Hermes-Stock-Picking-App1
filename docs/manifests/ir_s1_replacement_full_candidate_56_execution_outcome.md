# IR-S1 Replacement Full Candidate 56 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-04`
**Observed attempt window:** approximately `2026-10-04 09:38–09:50 EDT`
**Outcome recording timestamp:** `2026-10-04T10:08:38-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `3736188bb6869b42445bb221a8065bfb5a41ac08`
**Acceptance commit:** `0a7b1729d45a61a3c0bc3ecb4c064d919b9b6fe7`
**Authorization commit:** `b44424fa88e14e58270c7ce2bb4bd1efc248afd4`
**Authorization-label correction and execution commit:** `33f4357bde35b0b4c929da6c4839a9e0602e8720`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `5D251FBBF0703BADD484B685D0808E305BB0560ED0E845DA6E5B3ACACE781467`
**Command exit code:** `1`
**Runner-reported elapsed time:** `692 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 22_PASSED / 46_FAILED / 68_SELECTED`
**Observed severity:** `FOUR_P1 / ZERO_P2 / ZERO_P3 / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

After the corrected mandatory preflight passed, the following exact command
ran once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, alternate
command, direct entry invocation, or retry was added. Windows PowerShell and
project code started, so Candidate 56's one-attempt authority was consumed at
that point. The command exited 1 after the runner reported 692 seconds.
Candidate 56 must not be rerun, worked around, substituted, or invoked
diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- exact project root and clean correction commit
  `33f4357bde35b0b4c929da6c4839a9e0602e8720` at `HEAD`;
- all nine accepted Git blob and worktree identities and the exact 1,175-byte
  ordered manifest;
- the separately authorized lifecycle line and exact 206,457-byte normalized
  phase template at SHA-256
  `7987679335621B3BE6CDC5DB382DB7F4E576DA001B1B86FD356D08AFF691C818`;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  and loose boundary residue; and
- all six exact preserved failure aggregates as the only 246 boundary roots,
  totaling 2,401 files and 7,255,521 evidence bytes.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 477; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
46 failed, 22 passed in 576.61s (0:09:36)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

## Candidate 56 failure evidence

The attempt added exactly 49 flat ordinary state roots with 909 JSON files
totaling 3,528,563 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with compact objects keyed `path`, `bytes`, and `sha256`.
It is exactly 200,080 UTF-8 bytes at SHA-256
`7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F`.
The roots are keyed by the 206,571-byte execution-time authorized
`CURRENT_PHASE.md` identity at SHA-256
`D55521FB2D71D43B206A5487FB1982BD65169713E555FE0F2F98ABE6237C3A36`.

The exact file-count topology is `2×11, 1×14, 1×15, 1×18, 40×19, 4×20`.
The maximum evidence path is 213 characters. No root contains a nested
directory, non-JSON file, or reparse entry.

Exactly 45 roots contain `failure.json`, all with result `FAIL_SYNTHETIC`:

| Failure reason | Roots |
| --- | ---: |
| `UNEXPECTED_EVIDENCE_ARTIFACT` | 39 |
| `AUTHORIZATION_FILE_MISMATCH` | 1 |
| `BOUNDED_BROKER_FAILURE` | 1 |
| `CONSUMED_RECORD_MISMATCH` | 1 |
| `GOVERNING_IDENTITY_MISMATCH` | 1 |
| `JOB_RECONCILIATION_NONCONVERGENCE` | 1 |
| `MUTABLE_BACKEND_IDENTITY_MISMATCH` | 1 |

The four remaining roots contain valid narrow `PASS_SYNTHETIC` terminal
records for `mutate_then_throw`, `parent_death_before_barrier`,
`parent_death_after_barrier`, and `stale_state`. Their mandatory tests failed
for the post-terminal field-count and stale expectation defects documented
below. They are not general success-rehearsal proof. The ordinary general
success path published both fake-rule final-success records, barrier-ready,
and child-ready, then stopped without a command deadline or start lease; its
diagnostic stage is `ORCHESTRATE_REHEARSAL` and its exact explanation is
`A fresh start lease was not issued.` No ordinary success scenario completed
a rehearsal-output manifest.

## Four reconciled P1 defects

All 46 focused-test failures reconcile exactly to four mandatory-gate defect
classes. The four classes are disjoint, and no observed failure remains
unexplained.

### P1 — nonunique structural mutation target

The mandatory static negative-mutation test used a strict `_replace_once`
target beginning with this bare loop opener:

```text
foreach ($jsonPath in @($allEvidencePaths | Where-Object {
```

That opener occurs twice in `scripts/security_check.ps1`, so the exact-one
helper correctly rejected the ambiguous mutation. This accounts for one
failed node. The correction must bind the mutation to the unique intended
loop and its neighboring `Read-IrS1GuardedBoundaryBytes` body while retaining
the exact-one assertion.

### P1 — malformed numbered filename-template substitution

After `.NET Regex.Escape`, `child-ready-{ordinal4}.json` becomes
`child-ready-\{ordinal4}\.json`: the opening brace is escaped, while the
closing brace is not. Broker and mirrored security code instead attempted to
replace `\{ordinal4\}` and `\{batch4\}`, so the placeholder survived and
valid numbered evidence names did not match their contracts. The defect
exists in both broker construction paths and in mirrored security paths.

This accounts for 41 failed nodes: 30 ordinary scenarios other than the two
post-terminal cases, five bounded-failure scenarios, inventory sealing, the
two later parent-death scenarios, deterministic repeat, replay, and reparse.
The correction must use the exact escaped placeholder spellings
`\{ordinal4}` and `\{batch4}`—with no backslash before the closing brace—or
substitute safe sentinels before escaping, and must add positive and negative
ordinal/batch known answers for every construction copy.

### P1 — Windows PowerShell PSCustomObject property cardinality

Four production/security checks compare `$object.PSObject.Properties.Count`
with exact schema sizes 32 and 87. In Windows PowerShell 5.1 this member-access
expression yields an enumerated sequence of scalar `1` values rather than the
collection cardinality, so both exact comparisons fail. Wrapping the
properties in `@(...)` yields the required scalar count.

This accounts for the two post-terminal failures in `mutate_then_throw` and
`stale_state`. Both roots contain valid inventory and terminal records, but
the failing post-seal check prevents the expected rehearsal-output manifest
and stop request. The correction must use
`@($object.PSObject.Properties).Count` at all four sites and bind exact 32- and
87-property Windows PowerShell semantics with direct regressions.

### P1 — stale parent-death termination expectations

The broker invokes terminate-first bounded reconciliation on every terminal
path, including parent death before the barrier and after the barrier. Its
valid terminal records therefore truthfully carry `job_terminated=true` even
when zero active children remain. Two test copies instead expected true only
for parent death after lease or the generic parent-death case.

This accounts for the two remaining failed nodes,
`parent_death_before_barrier` and `parent_death_after_barrier`. The correction
must require `job_terminated is True` for all four parent-death scenarios while
retaining their distinct barrier, lease, and consumed-record assertions. This
is P1 because the stale mandatory assertion blocks the exact focused gate.

The failed-node partition is therefore exactly `1 + 41 + 2 + 2 = 46`.
Behavior downstream of these corrections remains `DATA_INSUFFICIENT` until a
distinct future candidate is frozen, independently reviewed, explicitly
accepted, separately authorized, and run once.

## Preserved evidence totals

All six earlier aggregates remain exact and unchanged at 246 roots, 2,401
files, and 7,255,521 evidence bytes. Adding Candidate 56's distinct aggregate
brings the boundary to exactly 295 roots, 3,310 files, and 10,784,084 evidence
bytes. The seven disjoint aggregates are:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |
| Candidate 56 | 49 | 909 | 3,528,563 | 200,080 | `7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F` |

None is a complete successful general rehearsal proof.

## Post-attempt identity, residue, and process reconciliation

All nine accepted Candidate 56 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, Git remained clean at the
execution commit before this outcome was recorded, and the normalized phase
template remained exact after substituting the terminal lifecycle line.

There are zero `reports/**/*.pending` paths, zero root
`.mrie-ir-s1-focused-*.args` files, no `.mrie-coverage-check.json`, no loose
boundary top-level file, and no Candidate 56 non-JSON file, nested directory,
or reparse entry. Two older documented coverage artifacts retain their
September identities and were not touched by this run.

No Candidate 56 coordinator, broker, project-root virtual-environment Python,
or Candidate 56 child survives. No network or source contact, live raw/private
access, `M:` access, dependency or environment change, elevation, real
firewall or host-security action, later-checkpoint action, brokerage action,
recommendation, order, or trade occurred. No Tier 1 authority was created or
consumed.

## Candidate 45 historical failure context

Candidate 45 failed because its create-once publishers exposed final pathnames
before the bytes were completely written, durably flushed, and closed, while
peer readers explicitly permitted the live writer. A valid scheduler
interleaving could therefore expose zero-length, prefix-only, or pre-flush
bytes. Candidate 56 retained Candidate 46's correction: write and flush only
to a same-directory `.pending` name, close the writer, publish with a
no-replace `MOVEFILE_WRITE_THROUGH` atomic move, then retain only the strict
final read identity. Candidate 56's failure is unrelated to that preserved
atomic-publication correction.

## Terminal disposition and correction boundary

Candidate 56 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's broader instruction to continue reversible project-local
Phase 3 work, a bounded Candidate 57 Tier 3 correction may preserve all seven
exact aggregates, correct the four P1 defects above, rotate and repin the
governed lifecycle and affected exact identities, perform only static and
parse checks, and freeze a new candidate for fresh independent exact-byte
review.

That continuation creates no Candidate 57 acceptance or execution authority.
Candidate 57 may not run any test, gate, doctor, entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real
host-security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier
1 actions remain unauthorized.
