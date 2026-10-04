# IR-S1 Replacement Full Candidate 57 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-04`
**Exact attempt start:** `2026-10-04T17:39:15.662-04:00`
**Post-stop audit:** `2026-10-04T17:53:45.989-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `f8fa9b582cb056d98ea6f2e1f9e906107214cdfd`
**Accepted candidate parent:** `b11f4dff5d86acb594b7cabe5f3aff7ac72fb6af`
**Accepted candidate tree:** `1ecb5f284595ec06493873b900cb11790bf8b05c`
**Acceptance commit:** `02a943f8f19682837b5d20f542b572ae9135f723`
**Authorization commit:** `b7b651ea2004ae6388e3f56f92e87a974cefe73c`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `25F366AE0554E294DF4F98E5A96FACA1265726C2FB8327556BBA57461111576C`
**Accepted normalized phase template:** 209,452 bytes / SHA-256 `3203FD6D9299199356DA2D1F1DCFE4FD870AACE46E314DB3F4E55E459A6FFD54`
**Command exit code:** `1`
**Runner-reported elapsed time:** `816.6 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 27_PASSED / 41_FAILED / 68_SELECTED`
**Observed severity:** `TWO_P1 / ZERO_P2 / ZERO_P3 / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 57's one-attempt authority was consumed at
that point. Candidate 57 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- the exact project root and clean authorization commit
  `b7b651ea2004ae6388e3f56f92e87a974cefe73c` at `HEAD`;
- all nine accepted Git blob and worktree identities and the exact 1,175-byte
  ordered manifest;
- the separately authorized lifecycle line and exact 209,452-byte normalized
  phase template at SHA-256
  `3203FD6D9299199356DA2D1F1DCFE4FD870AACE46E314DB3F4E55E459A6FFD54`;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, and reparse entries;
- all seven preserved failure aggregates as the only 295 boundary roots,
  totaling 3,310 files and 10,784,084 evidence bytes;
- the 133,394-byte dependency lock at SHA-256
  `7E726F0402521FC335D61D40CF50A40E9C087FDD59FA2C2A3A18590447D6581E`;
  and
- the 274,424-byte project-local Python runtime at SHA-256
  `0B4711DCE706CD5CE468AE8EC75EF00C9A7C957E86A219AD5C5E2420346D7C14`.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 481; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
27 passed, 41 failed in 686.80s (0:11:26)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console Doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

## Candidate 57 failure evidence

The attempt added exactly 49 flat ordinary state roots with 1,165 files
totaling 4,200,161 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with compact objects keyed `path`, `bytes`, and `sha256`.
It is exactly 257,582 UTF-8 bytes at SHA-256
`D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312`.

Exactly 45 roots contain failure records. Their terminal-detail split is:

| Failure detail | Roots |
| --- | ---: |
| `BOUNDED_BROKER_FAILURE` | 39 |
| `AUTHORIZATION_FILE_MISMATCH` | 1 |
| `CONSUMED_RECORD_MISMATCH` | 1 |
| `GOVERNING_IDENTITY_MISMATCH` | 1 |
| `JOB_RECONCILIATION_NONCONVERGENCE` | 1 |
| `MUTABLE_BACKEND_IDENTITY_MISMATCH` | 1 |
| `UNEXPECTED_EVIDENCE_ARTIFACT` | 1 |

The four remaining roots contain narrow `PASS_SYNTHETIC` terminals:

| Scenario | Terminal reason |
| --- | --- |
| `mutate_then_throw` | `MUTATE_THEN_THROW_CONTAINED` |
| `parent_death_after_barrier` | `COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED` |
| `parent_death_before_barrier` | `COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED` |
| `stale_state` | `STALE_STATE_REJECTED` |

Those four narrow terminals are not a complete ordinary success proof. No
ordinary success scenario completed a rehearsal-output manifest.

## Two reconciled P1 classes

### P1 — ordinary runtime proof failed and discarded the decisive diagnostic

The nominal `success` root reached child readiness, child running, a command
deadline, lease consumption, mutation intent, and both final-rule-success
records. It produced neither `command-output-0001.json` nor
`command-complete-0001.json`. The child-running record was published at
`2026-10-04T21:43:27.106Z`; the coordinator stop request followed about 117
milliseconds later, before the governed 250-millisecond synthetic sleep could
complete normally.

The stop request records stage `ORCHESTRATE_REHEARSAL`, exception type
`System.Management.Automation.RuntimeException`, message prefix
`The deterministic synthetic child failed.`, and exact message SHA-256
`CC14B271F9D21B9FA659E1CB10F4D816BEBC80B5120B782D821D4B88F222E649`.
Frozen source inspection establishes that the coordinator tests the nonzero
exit code and throws before it reads the bounded captured stdout and stderr.
The broker catch path then persists only the generic outer
`BOUNDED_BROKER_FAILURE` detail and writes only `IR-S1 broker failed closed.`
to stderr. Consequently the one-shot evidence omits the child exit code and
bounded inner diagnostic required to distinguish a broker-initiated
termination from a lower-level child-launch failure.

This is one P1 class: Candidate 57 failed the ordinary runtime proof and its
own failure record is insufficient to diagnose the shared inner cause without
a prohibited rerun. Candidate 58 must preserve bounded exit-code and captured-
stream diagnostics before making the nonzero-exit decision, and must preserve
a bounded structured broker exception diagnostic before generic fail-closed
termination. The lower-level cause remains `DATA_INSUFFICIENT`; this record
does not speculate beyond the preserved bytes.

### P1 — nonunique mandatory security-test mutation

`test_ir_s1_candidate23_security_contract_is_behaviorally_bound` calls the
strict `_replace_once` helper with the bare fragment:

```text
-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)
```

That fragment occurs in multiple retained-inventory/tree contexts, so the
helper correctly rejects the ambiguous mutation before the intended negative
assertion runs. Candidate 58 must replace one full unique contextual block and
bind `source.count(unique_fragment) == 1` before mutation.

The 41 failed nodes reconcile to these two blocking classes. No P2 or P3
finding remains after severity reconciliation. Downstream behavior remains
`DATA_INSUFFICIENT` until a distinct corrected candidate is frozen, reviewed,
accepted, separately authorized, and run.

## Preserved evidence totals

All seven earlier aggregates remain exact and unchanged at 295 roots, 3,310
files, and 10,784,084 evidence bytes. Adding Candidate 57's distinct aggregate
brings the boundary to exactly 344 roots, 4,475 files, and 14,984,245 evidence
bytes. None of the eight aggregates is a complete successful ordinary
rehearsal proof.

## Post-attempt identity, residue, and authority reconciliation

All nine accepted Candidate 57 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, Git remained clean at the
authorization commit, and the normalized phase template remained exact after
substituting the terminal lifecycle line.

There are zero `reports/**/*.pending` paths, zero root
`.mrie-ir-s1-focused-*.args` files, no `.mrie-coverage-check.json`, no loose
boundary top-level file, and no Candidate 57 reparse entry. No network or
source contact, live raw/private access, `M:` access, dependency or environment
change, elevation, real firewall or host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed.

## Candidate 45 historical failure context

Candidate 45 failed because its create-once publishers exposed final pathnames
before the bytes were completely written, durably flushed, and closed, while
peer readers explicitly permitted the live writer. A valid scheduler
interleaving could therefore expose zero-length, prefix-only, or pre-flush
bytes. Candidate 57 retained Candidate 46's correction: write and flush only
to a same-directory `.pending` name, close the writer, publish with a
no-replace `MOVEFILE_WRITE_THROUGH` atomic move, then retain only the strict
final read identity. Candidate 57's failure is unrelated to that preserved
atomic-publication correction.

## Terminal disposition and correction boundary

Candidate 57 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's broader instruction to continue reversible project-local
Phase 3 work, a bounded Candidate 58 Tier 3 correction may preserve all eight
exact aggregates, correct the two P1 classes above, rotate and repin the
governed lifecycle and affected exact identities, perform only static and
parse checks, and freeze a new candidate for fresh independent exact-byte
review.

That continuation creates no Candidate 58 acceptance or execution authority.
Candidate 58 may not run any test, gate, Doctor, project entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real host-
security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier 1
actions remain unauthorized.
