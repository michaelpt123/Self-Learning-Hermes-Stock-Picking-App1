# IR-S1 Replacement Full Candidate 55 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-03`
**Observed attempt window:** approximately `2026-10-03 21:13–21:24 EDT`
**Outcome recording timestamp:** `2026-10-03T21:34:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `b869b6c4e2318cb31b9a05544a7cb3047f5144f1`
**Acceptance commit:** `c91c9f083a1c1eff18c49d09fd5b6bdd8a67558f`
**Authorization commit:** `9970cc7a0039a7712f9e1562269f1bf2c0890fde`
**Authorization commit tree:** `004f030fec91f249105aa2a23879e90ff1418e72`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `B9C2821E27B6E313EF3A0AED284968C71D7869AFC8569AFE468F293222EAA359`
**Command exit code:** `1`
**Runner-reported elapsed time:** `607.8 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 21_PASSED / 47_FAILED / 68_SELECTED`
**Observed severity:** `THREE_P1 / ZERO_P2 / ZERO_P3 / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 55's one-attempt authority was consumed at
that point. The command exited 1 after 607.8 seconds. Candidate 55 must not be
rerun, worked around, substituted, or invoked diagnostically.

## Mandatory preflight

The complete read-only preflight verified:

- exact project root and authorization commit
  `9970cc7a0039a7712f9e1562269f1bf2c0890fde` at `HEAD`;
- completely clean Git;
- all nine accepted file identities and the exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line and exact 202,967-byte normalized
  phase template at SHA-256
  `A1C525129C9E8CD2B7546012E979B8EADE18B64BB8124EA1874143ECE4E201B6`;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and
  `.pending` residue; and
- all five exact preserved failure aggregates as the only 197 boundary roots,
  totaling 1,674 files and 4,568,812 evidence bytes.

No repair, substitution, deletion, environment change, or excluded action was
needed or performed.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 473; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
47 failed, 21 passed in 494.35s (0:08:14)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
At C:\Projects\Market Rotation Intelligence Engine\scripts\check.ps1:161 char:9
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161. The
post-focused security check, full offline pytest and coverage, Ruff, format,
strict mypy, module and console doctor/warehouse checks, coordinator/broker
success rehearsal, and final security check never started. None may be
reported as passed.

## Candidate 55 failure evidence

The attempt added exactly 49 flat, ordinary state roots with 727 JSON files
totaling 2,686,709 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with compact objects keyed `path`, `bytes`, and `sha256`.
It is exactly 159,457 UTF-8 bytes at SHA-256
`63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736`.

The topology is exact:

- 44 roots contain the common 15-file pre-readiness shape:
  `authorization.json`, `broker-started.json`, `candidate-identities.json`,
  `failure.json`, `fake-policy-backend.json`, `mutation-intent.json`,
  `process-temp-cleanup.json`, `record-contracts.json`, `request.json`,
  `rule-disposition-ipv4.json`, `state-root-reservation.json`,
  `stop-request.json`, `stop-slot-claim.json`, `synthetic-cleanup.json`, and
  `terminal-slot-claim.json`;
- two roots contain 11 files;
- one root contains 14 files and a valid `terminal.json`;
- one root contains 16 files, including `policy-tamper-observed.json`; and
- one root contains 15 files and a valid `terminal.json` plus
  `unexpected-state.json`.

Exactly 47 roots contain `failure.json`, all with result `FAIL_SYNTHETIC`:

| Failure reason | Roots |
| --- | ---: |
| `BOUNDED_BROKER_FAILURE` | 41 |
| `AUTHORIZATION_FILE_MISMATCH` | 1 |
| `CONSUMED_RECORD_MISMATCH` | 1 |
| `GOVERNING_IDENTITY_MISMATCH` | 1 |
| `JOB_RECONCILIATION_NONCONVERGENCE` | 1 |
| `MUTABLE_BACKEND_IDENTITY_MISMATCH` | 1 |
| `UNEXPECTED_EVIDENCE_ARTIFACT` | 1 |

The two remaining roots contain syntactically and semantically valid
`PASS_SYNTHETIC` terminal records for
`COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED` and `STALE_STATE_REJECTED`.
Their mandatory tests nevertheless failed because the test-side digest
construction was noncanonical, as documented below. They are not general
success-rehearsal proof. No ordinary success scenario reached a terminal or
rehearsal-output manifest.

## Three reconciled P1 defects

All 47 focused-test failures reconcile to three mandatory-gate defects. No
observed failure remains unexplained.

### P1 — nonunique static regression mutation

`test_ir_s1_candidate23_security_contract_is_behaviorally_bound` called its
strict `_replace_once` helper on this fragment:

```text
-not $GuardedBoundaryEntries.ContainsKey($fullPath)
```

The fragment occurs twice in `scripts/security_check.ps1`, in the distinct
`Assert-IrS1GuardedBoundaryEntry` and
`Test-IrS1GuardedBoundaryFilePresent` paths. The helper correctly rejected a
replacement count of two instead of silently mutating an ambiguous target.
The correction must preserve `_replace_once` and bind each negative mutation
to a unique helper-specific conditional or block.

### P1 — canonical serializer collapsed a required empty array to null

The 44 affected runtime test nodes produced 45 roots that all stopped after
the same safe sequence:

1. the broker published `broker-started.json`;
2. it published mutation intent and the IPv4
   `PENDING_OR_UNKNOWN` disposition;
3. it replaced `fake-policy-backend.json` with the exact intended bytes; and
4. it failed before IPv4 final-success, barrier-ready, or terminal
   publication.

The representative backend's actual full SHA-256 equals its intended
`expected_after_backend_sha256`. The mutation itself therefore reached the
documented fake backend; the failure occurred during strict readback.

The exact retained backend contains `"bfe":{"dependencies":null,...}` even
though `New-FakeBackend` constructs the BFE service with `dependencies = @()`.
The observed collapse occurs when each serializer captures a dictionary child
through the output-producing expression `$entry = if (...) { ... }`: Windows
PowerShell enumerates the selected empty array into no output, so `$entry`
becomes null. The same three mirrored serializer regions also omit
`AllowEmptyCollection` from both their canonical-serializer and byte-wrapper
`$Value` parameters, independently preventing a direct empty collection from
crossing either mandatory entry surface. On strict readback,
`Assert-FakePolicyBackend` compares the BFE dependency count with the required
empty-array service specification and violates the strict dependency contract
at lines 2891–2894. A direct read-only Windows PowerShell check confirms
that the same evidence parses `process_id` as `System.Int32`, so the modern-
shell `System.Int64` observation is not the Candidate 55 failure cause.

The bounded correction must preserve `[]`, not loosen the service contract to
accept null. The security, coordinator, and broker canonical serializer
regions are governed as three byte-identical mirrors, so it must replace the
three output-producing nested-value assignments with explicit branch-local
assignments; add `AllowEmptyCollection` to the `$Value` parameter of all three
serializers and all three byte-wrapper entry surfaces—six parameter sites;
and add exact top-level and nested empty-array known-answer/round-trip
regressions.

### P1 — noncanonical test-side schema-inventory digest

The parent-death-before-barrier and stale-state scenarios bypassed the common
fake-mutation path and reached valid terminal records. Production computes the
evidence-schema inventory digest with the governed canonical serializer,
which sorts object properties. The Python assertion reconstructed the same
semantic object but hashed insertion-order `json.dumps(...)` bytes.

For the parent-death-before-barrier root, the test recomputed
`806F013F25FB0DA8196DCD67CBA51656393A383E095C86E872869944857824B5`,
while canonical production and the terminal both recorded
`D885565FB470B68D0309C9711658A8389D0D575C9D34A50A2150A58FC2C23BBA`.
The stale-state root has the same defect class. The correction must use the
existing `_canonical_bytes(schema_inventory)` helper in both the adversarial
source and its embedded synthetic-fixture mirror.

The two expected prebroker-failure tests passed. Behavior downstream of these
three corrections remains `DATA_INSUFFICIENT` until a distinct future exact
candidate is frozen, independently reviewed, explicitly accepted, separately
authorized, and run once.

## Preserved evidence totals

All five earlier aggregates remain exact and unchanged at 197 roots, 1,674
files, and 4,568,812 evidence bytes. Adding Candidate 55's distinct aggregate
brings the boundary to exactly 246 roots, 2,401 files, and 7,255,521 evidence
bytes. The six disjoint aggregates are:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |
| Candidate 43 | 49 | 491 | 1,640,880 | 107,813 | `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA` |
| Candidate 49 | 1 | 10 | 33,608 | 2,357 | `D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0` |
| Candidate 53 | 49 | 585 | 1,675,458 | 127,850 | `66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB` |
| Candidate 55 | 49 | 727 | 2,686,709 | 159,457 | `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736` |

None is a complete successful general rehearsal proof.

## Post-attempt identity, residue, and process reconciliation

All nine accepted Candidate 55 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, Git remained clean at the
authorization commit before this outcome was recorded, and the normalized
phase template remained exact after substituting the terminal lifecycle line.

There are zero `reports/**/*.pending` paths, zero root
`.mrie-ir-s1-focused-*.args` files, no `.mrie-coverage-check.json`, no
boundary top-level file, no Candidate 55 non-JSON file, and no reparse entry in
any Candidate 55 root. Two older documented coverage artifacts retain their
September 7/9 identities and were not touched by this run.

The evidence references 92 unique process IDs. No Candidate 55 coordinator,
broker, or child survives. One numeric PID has since been reused by
`ShellExperienceHost`, but that process started more than five minutes after
the Candidate 55 broker evidence carrying the number; this is demonstrable
PID reuse, not a surviving project process. A read-only live scan found no
PowerShell or Python command line tied to the project root and no running
project-root Python executable.

No network or source contact, live raw/private access, `M:` access, dependency
or environment change, elevation, real firewall or host-security action,
later-checkpoint action, brokerage action, recommendation, order, or trade
occurred. No Tier 1 authority was created or consumed.

## Terminal disposition and correction boundary

Candidate 55 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its one-attempt authority is
exercised and closed.

Under the user's broader instruction to continue project-local Phase 3 work,
a bounded Candidate 56 Tier 3 correction may preserve all six exact
aggregates, correct the three P1 defects above, rotate and repin the governed
lifecycle and affected exact identities, perform only static/parse checks,
and freeze a new candidate for fresh independent exact-byte review.

That continuation creates no Candidate 56 acceptance or execution authority.
Candidate 56 may not run any test, gate, doctor, entry path, harness,
coordinator, broker, child, rehearsal, or embedded C# compiler. Any later
execution still requires the exact reviewed candidate, explicit acceptance,
and a separately recorded one-attempt decision. Network/source access, live
raw/private data, `M:`, dependency/environment changes, elevation, real
host-security actions, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, and all Tier
1 actions remain unauthorized.
