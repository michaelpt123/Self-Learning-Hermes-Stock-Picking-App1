# IR-S1 Replacement Full Candidate 34 — Bounded Offline Execution Outcome

**Attempt date:** `2026-09-27`
**Outcome recording timestamp:** `2026-09-27T09:47:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `23235686c229a2c9468b71d6bfe6f8ca54200cff`
**Acceptance commit:** `1cf7a94e6d45f0d2db7e3b50beb863becb2bf964`
**Authorization commit:** `b1f20bdd77b6ef7cb59f9c0f5c2482198bc7585e`
**Authorization commit tree:** `efdc86b973fad31c52a453c391c8868802db276c`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `A74D7825D0A7456EE551B32127100692BDD4553759ABF1B8A550662596504D01`
**Command exit code:** `1`
**Runner-reported elapsed time:** `321.9 seconds`
**Focused-gate result:** `17 passed / 51 failed / 68 selected`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command

The one authorized command ran once from the clean authorization commit and
authorized project root:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, alternate command, direct entry invocation, or retry was added. An initial
read-only preflight stopped before execution because the recorder incorrectly
assumed the lockfile was named `uv.lock`; that path does not exist in MRIE. No
Windows PowerShell or project code started during that stopped preflight, so the
attempt remained unused. The corrected preflight used the actual
`requirements.lock` and passed at `2026-09-27T09:35:19-04:00` with exact root,
authorization `HEAD`, clean Git, all nine accepted identities, the 1,175-byte
ordered manifest, absent coverage residue, Candidate 33's exact preserved
49-root aggregate, unchanged tracked dependency files, the project interpreter,
and no Tier 1 authority. The exact command then started once.

## Gate progression and mandatory stop

The command produced the following confirmed progression:

1. the initial security and secret check passed;
2. it reported 417 tracked files and clear Git-history signatures;
3. `pip check` reported no broken requirements;
4. the exact 68-selector focused synthetic/adversarial pre-gate ran;
5. the focused gate completed `17 passed / 51 failed` in `195.01 seconds`; and
6. `scripts/check.ps1:161` threw the required fail-closed error, producing
   command exit code 1.

The stop occurred before the post-focused security check, full offline pytest
and coverage gate, Ruff lint, Ruff format check, strict mypy, later module and
console doctor/warehouse checks, final security check, or accepted synthetic
evidence validation. None of those later stages may be reported as passed.

The tool runner reported 1,540 output lines and displayed 717 lines with
`Warning: truncated output (original token count: 10029)`. The omitted bytes are
not available and are not reconstructed. The available beginning, failure
summary, ending traceback, and mandatory stop are preserved by the execution
transcript; no second run may be used to recover the missing display segment.

## Observed mandatory-gate failures

The failure summary contains 51 failed selectors. Three are distinct synthetic
security/contract regressions:

- `test_ir_s1_security_transports_quoted_multiline_python_via_stdin` still
  received Windows PowerShell CLIXML instead of the frozen exact raw UTF-8
  doctor stderr sequence;
- `test_ir_s1_mode_is_propagated_through_security_gate` found
  `_runtime_path_guard_contract_is_exact(coordinator_source)` false; the
  available output does not expose which internal exact-contract predicate
  returned inexact; and
- `test_ir_s1_security_initializes_strict_utf8_before_canonical_use` expected
  one `$utf8.GetBytes` occurrence but the accepted security script contains
  three after the Candidate 34 preserved-evidence additions.

The other 48 failed selectors are adversarial entry-path cases. Every
coordinator invocation exited 1 with `IR-S1 coordinator failure cleanup remained
conservative` and `IR-S1 coordinator failed closed`, or the expected downstream
evidence was absent. The failures cover the success/scenario matrix,
invariant-specific bounded cases, inventory-seal failure, all four parent-death
cases, determinism, replay, and broker-path tests.

This outcome establishes at least four P1-class mandatory-gate blockers: the
still-failing CLIXML transport, the runtime-path exact-contract regression, the
stale strict-UTF8 occurrence-count regression, and the universal coordinator
failure described below. No separate P2 or P3 is established by the available
runtime evidence. Additional causes remain `DATA_INSUFFICIENT` because the
runner transcript is truncated and Candidate 34 may not be rerun or invoked
diagnostically.

## Durable coordinator diagnostic

Candidate 34's durable diagnostics succeeded in preserving the common
coordinator cause that Candidate 33 lost. All 49 new `stop-request.json` v2
records contain the identical diagnostic:

- stage: `RETAIN_SYNTHETIC_DESTINATION`;
- exception type: `System.Management.Automation.MethodInvocationException`;
- signed HRESULT: `-2146233087`;
- message prefix: `Exception calling "Revalidate" with "0" argument(s): "The process cannot access the file because it is being used by another process"`;
- truncation: `false`; and
- complete-message SHA-256:
  `7B0960156F9A2A2CDCD1C17F3602E09DF9C7E0491D162C3429428807D73DD77F`.

The failure is after the initial synthetic-destination retained handle is
created and during its immediate `Revalidate()` second-open identity check. The
Candidate 34 addition of `FILE_READ_ATTRIBUTES` did not resolve that sharing
violation. The exact necessary correction is not established by this execution
and must not be guessed under the closed authority.

## Exact project-local failure evidence

Candidate 33's original preserved evidence remains exact and unchanged:

- 49 roots, 98 directories, and 294 files totaling 596,618 bytes;
- exact 64,877-byte ordered compact content manifest; and
- SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`.

Candidate 34 added a distinct v2 failure aggregate:

- 49 top-level rehearsal roots;
- 98 directories in the Candidate 34 aggregate;
- 294 files totaling 622,248 bytes;
- exactly six files in each rehearsal root:
  `state-root-reservation.json`, `terminal-slot-claim.json`,
  `stop-slot-claim.json`, `record-contracts.json`, `stop-request.json`, and
  `process-temp-cleanup.json`;
- exactly one empty `synthetic-destination` directory in each root;
- all 49 stop requests state `COORDINATOR_FAIL_CLOSED` and carry the identical
  diagnostic above;
- all 49 cleanup records state zero active processes before cleanup,
  `process_temp_remaining: false`, and writer
  `COORDINATOR_AFTER_FAILURE`; and
- no `authorization.json`, `candidate-identities.json`, `request.json`,
  `broker-started.json`, `failure.json`, `terminal.json`,
  `evidence-inventory.json`, or `rehearsal-output-manifest.json` exists.

The Candidate 34 294 files, ordered by ordinal forward-slash relative path and
serialized as compact JSON objects with keys `path`, `bytes`, and `sha256`,
reconstruct to 64,877 UTF-8 bytes at SHA-256
`D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`.
Their filesystem write-time range is `2026-09-27T13:38:33.0286174Z` through
`2026-09-27T13:41:04.0069029Z`.

The combined boundary now contains 98 roots, 196 directories, and 588 files
totaling 1,218,866 bytes. Neither aggregate is `PASS_SYNTHETIC` evidence. Both
must remain preserved until a separately authorized correction explicitly
governs them.

## Post-attempt identity and process reconciliation

All nine accepted Candidate 34 file byte counts and SHA-256 identities still
match candidate commit `23235686c229a2c9468b71d6bfe6f8ca54200cff` and the
exact ordered manifest. Git remained clean at authorization commit
`b1f20bdd77b6ef7cb59f9c0f5c2482198bc7585e`.
`.mrie-coverage-check.json` and `.mrie-ir-s1-focused-*` residue are absent.
The mutable pytest cache contains current and older failed selectors and is not
promoted to immutable evidence.

A narrow point-in-time read-only process query found no surviving project-path
or `ir-s1` PowerShell, Python, or pytest process. The 49 Candidate 34 cleanup
records independently report zero active processes. This supports the bounded
no-survivor conclusion for the recorded attempt; exhaustive historical process
proof remains `DATA_INSUFFICIENT`.

The material Candidate 33 and Candidate 34 failure evidence was not deleted,
rewritten, moved, or promoted to successful runtime evidence.

## Authority and safety disposition

The command reached only the project-local offline security/dependency checks,
focused tests, and fake rehearsal entry paths. The broker did not start in any
of the 49 Candidate 34 roots. No offline success, runtime approval, real-host
proof, IR-R1 eligibility, or IR-S1 closure exists.

No network/source, live raw/private, `M:`, dependency/environment change,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store, IR-R1,
Checkpoint 3C, `IR-A1`, Phase 6–11, brokerage, order, or trade authority was
created or consumed. No such action is evidenced by the attempt. The Candidate
34-specific one-attempt authority is exercised and closed.

## Final disposition and next boundary

Candidate 34 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. It may not be retried, worked
around, invoked diagnostically, or used as runtime proof.

Any future correction must be a distinct Candidate 35 with separately
authorized bounded offline diagnosis/correction, regression coverage, exact
freeze, fresh independent exact-byte static review, explicit acceptance, and a
new separate execution decision. This outcome does not authorize Candidate 35
or any other work.
