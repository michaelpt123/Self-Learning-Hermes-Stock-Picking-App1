# IR-S1 Replacement Full Candidate 25 — Offline Execution Outcome

**Attempt date:** `2026-09-24`
**Observed launch:** approximately `2026-09-24T21:47-04:00`
**Observed failure:** approximately `2026-09-24T21:51-04:00`
**Tool wall duration:** `233.6 seconds`
**Outcome recording timestamp:** `2026-09-24T22:11:49-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `9054ea119d0ed65e57b09e509eb67cbfe8f9eae9`
**Review-evidence commit:** `eab23224fb662dccc4e430a2b18e2261c4b880ab`
**Acceptance-recording commit:** `3a97749ee0557960522af0254f6c36aaae625fbd`
**Execution-authorization commit:** `b4d70edc21094c53e126b6a4f35faae47d37f6db`
**Accepted ordered manifest:** 1,174 bytes / SHA-256 `C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`
**Attempt result:** `EXIT_1 / INITIAL_SECURITY_PASSED / PIP_CHECK_PASSED / FOCUSED_GATE_FAILED / 18_PASSED / 50_FAILED / LATER_GATES_NOT_RUN / TOOL_OUTPUT_TRUNCATED`
**Candidate status:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Correction classification:** `AT_LEAST_TWO_P1 / ONE_P2 / ZERO_P3 / ADDITIONAL_CAUSES_DATA_INSUFFICIENT`
**Attempt authority:** `CANDIDATE_SPECIFIC_ONE_ATTEMPT_AUTHORITY_EXERCISED_AND_CLOSED`
**Tier 1 authority:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command and closed attempt

After execution-authorization commit
`b4d70edc21094c53e126b6a4f35faae47d37f6db` was confirmed as clean `HEAD`, the
exact Candidate 25 identities and ordered manifest were revalidated, and the
required no-residue preflight passed, the following sole authorized command was
launched once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

Windows PowerShell and project code started. Candidate 25's candidate-specific
one-attempt authority was therefore exercised and closed. No alternate command,
workaround, retry, second Candidate 25 execution, or diagnostic execution was
used. The pre-process-start runner exception does not apply.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5D47E0FCE79F53B678C46EBE02B14EAACCF588FE917740E2B900E0FC9806080E` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `BFDC07C519EB8A226A5A336EE93FE94A2B6C1C1A9B48B02CCE83E776D34984A9` |
| `src/mrie/doctor.py` | 38,414 | `AF455775C61C248C06283C80F0F08A2BF5D1AD576F49752AFD987A292E9CA748` |
| `tests/test_cli.py` | 12,444 | `598DFB0AD1B25E85F6FB0DC5918B14C869A6FB3246EC6A0768709A3B690C2C40` |
| `tests/test_doctor.py` | 40,817 | `03068DC223C8B8CC8A152EF3E0805D6707E03E409BB858E0927A0639D350F7B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 91,180 | `B9CC9E0030D35DD84C76DB42317DBDF3A4B13A2D49F64CF284432C7E035D7D7F` |

Post-run reconciliation retained these exact tracked identities and the exact
1,174-byte ordered-manifest SHA-256
`C71FED6601AAE7369D9D4D23290B48B21EE1D62287E8FEAAEFCC18BBC1580EE9`.
The failed attempt does not alter Candidate 25's historical static approval or
acceptance; it prevents those static facts from becoming runtime approval.

## Preserved output and truncation boundary

The tool did not return a complete byte-for-byte transcript. The outer runner
reported exactly:

```text
Warning: truncated output (original token count: 10029)
Total output lines: 623
```

The underlying tool result separately reported `Total output lines: 1744`, and
the visible omission marker was exactly `…5029 tokens truncated…`. These values
describe two presentation layers and must not be combined into a reconstructed
transcript.

The visible head began exactly:

```text
MRIE security and secret checks passed.
Tracked files: 395; Git history signatures: clear.
No broken requirements found.
```

The first visible failure was
`tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_transports_quoted_multiline_python_via_stdin`.
The omitted middle contained pytest detail that is unavailable. The visible tail
included exactly:

```text
50 failed, 18 passed in 112.06s (0:01:52)
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
```

The visible tail also contained an `ExceptionGroup` with two unclosed
`BufferedReader` `ResourceWarning` entries, identified as names `19` and `18`,
and a Windows PowerShell error locating the final throw at `scripts/check.ps1:161`.
The exact omitted bytes, the complete first assertion message, every intervening
traceback, and the complete stream ordering are `DATA_INSUFFICIENT`. They are not
inferred or reconstructed.

Tool-result metadata was:

```text
Script failed
Exit code: 1
Wall time: 233.6 seconds
```

## Last stage reached and stages not reached

The initial security pass completed and emitted its success marker. It reported
395 tracked files and clear Git-history signatures. `pip check` then completed
with `No broken requirements found.` The exact 68-selector focused pytest gate
started and returned `18 passed / 50 failed`; `scripts/check.ps1:161` then
enforced the mandatory nonzero stop.

The stop occurred before:

- the post-focused security pass;
- full offline pytest and statement or branch coverage measurement;
- Ruff lint or format checking;
- strict mypy;
- later module or console doctor and warehouse checks;
- the final security pass;
- accepted synthetic evidence validation; or
- any `PASS_SYNTHETIC` result.

Focused selectors did invoke bounded test harnesses before the mandatory stop.
The failed run produced no accepted terminal rehearsal record, runtime approval,
or synthetic boundary proof.

## Pytest-cache and residue reconciliation

The mutable pytest cache was inspected read-only after the failed attempt:

- `.pytest_cache/v/cache/lastfailed` was 9,614 bytes with observed last-write
  time `2026-09-25T01:51:30.8007302Z`;
- `.pytest_cache/v/cache/nodeids` was 291,078 bytes with observed last-write
  time `2026-09-25T01:51:30.7997567Z`; and
- intersecting the cache's last-failed names with the frozen 68-selector list
  yielded exactly 50 names, while the other 18 frozen selectors were absent
  from that last-failed set, matching the visible summary.

The cache is mutable and contains historical entries outside the focused list.
It is corroborating run-state evidence, not a complete captured transcript and
not proof of the missing assertion bytes.

The attempt-created ordinary directory `reports/ir-s1-boundary` had observed
creation time `2026-09-24T21:50:04.0678167-04:00` and contained zero children.
Post-run cleanup removed that empty directory non-recursively and confirmed it
absent. `.mrie-coverage-check.json` was absent. No Candidate 25 JSON evidence,
terminal record, output manifest, process identifier, or other rehearsal artifact
persisted. That verified empty-directory cleanup occurred before this
documentation patch; the patch performs no further residue deletion.

Git was clean at execution-authorization commit
`b4d70edc21094c53e126b6a4f35faae47d37f6db` before this mandatory documentation
change. The nine accepted files and ordered manifest remained exact.

## Scoped process reconciliation

Post-run narrowly targeted process queries found zero surviving MRIE coordinator,
broker, pytest, or exact 250-, 2,000-, or 30,000-millisecond synthetic-sleep child
indicators. A project-path / `mrie-s1` command-line query observed only Codex
worker processes and the audit shell itself.

No rehearsal evidence persisted process identifiers. The observation is therefore
a point-in-time scoped reconciliation, not exhaustive host-wide proof; exact
process-by-process reconciliation beyond it is `DATA_INSUFFICIENT`. The two
unclosed `BufferedReader` warnings are Python stream-object cleanup warnings and
do not by themselves prove a surviving operating-system process.

## Conservative failure analysis

The frozen selector list and mutable last-failed cache identify one failed
synthetic-gate selector and 49 failed adversarial runtime selectors. The 49 are:
32 scenario cases, eight bounded broker-failure cases, one capacity case, one
inventory-seal case, four parent-death cases, one determinism case, one replay
case, and one broker-path/reparse case. They are not counted as 49 independent
implementation defects.

### P1 — nonzero-doctor diagnostic contract did not pass

The visible traceback reached the exact nonzero-doctor diagnostic section of
`test_ir_s1_security_transports_quoted_multiline_python_via_stdin`, but truncation
removed the complete failed assertion and actual compared bytes. Static inspection
places the failure within the exact return-code, stdout, stderr, diagnostic, or
mandatory-stop assertions before the later counterfactual mutations.

The ordinary initial-security success path does not prove this nonzero-doctor
counterfactual. Failure of this mandatory selector is one P1 gate blocker. Its
precise stream mismatch and whether it lies in the production block, harness
expectation, or both remain `DATA_INSUFFICIENT`.

### P1 — common valid-entry startup path did not pass

All 49 focused adversarial runtime selectors failed while the report tree remained
empty. The 18-pass complement includes the static entry-surface checks and the
invalid-mode/scenario/extra-argument rejection test. This pattern supports one
shared valid-entry startup blocker rather than 49 separately established defects.

Static inspection identifies the strongest causal mechanism in
`scripts/invoke_ir_r1_offline_verification.ps1`: before the fail-closed `try`
block, it compares the normalized `$PSHOME\powershell.exe` path with the path
formed from `$env:SystemRoot` using case-sensitive `-cne`. Equivalent Windows
paths with casing differences can therefore be rejected before state creation
and before the standard fail-closed wrapper. This mechanism matches the observed
fanout and empty evidence tree, but the decisive runtime stderr is in the missing
output. The path-guard cause is consequently labeled `INFERRED`, not `VERIFIED`.

The shared valid-entry failure is a second P1 mandatory-gate blocker. Other
masked runtime defects cannot be counted or excluded from the truncated evidence
and remain `DATA_INSUFFICIENT`.

### P2 — parent-death test pipe cleanup is incomplete on early failure

The four parent-death cases create a subprocess with captured stdout and stderr.
If marker waiting fails before `communicate()`, their `finally` block kills and
waits for the process but does not close or drain both captured pipes. This exact
static path is consistent with the two visible unclosed `BufferedReader` warnings.
It is classified as one P2 diagnostic and test-cleanup defect, not a Tier 1 or
real-host-boundary violation.

The conservative correction classification is therefore
`AT_LEAST_TWO_P1 / ONE_P2 / ZERO_P3`. The word `AT_LEAST` is required because the
runner did not preserve the complete pytest output and Candidate 25 may not be
rerun to recover it.

This diagnosis used only existing source, tests, and generated project-local
pytest artifacts. No test, project script, doctor, gate, candidate entry, harness,
coordinator, broker, or other Candidate 25 behavior was executed during diagnosis
or outcome recording.

## Safety and Tier 1 reconciliation

No available evidence indicates network/source contact, DNS/socket/HTTP activity,
live raw/private access, `M:` access, dependency or persistent-environment change,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access,
IR-R1 action, later-phase action, or another Tier 1 action. The initial security
pass succeeded, and the frozen static rehearsal-only/no-forbidden-operation
selector is in the 18-pass complement. No Tier 1 authority was created or
consumed.

Because the complete output was truncated and no process identifiers persisted,
this record does not claim exhaustive host-wide negative proof. It records the
scoped observations above and labels the remainder `DATA_INSUFFICIENT`. Nothing in
the available evidence establishes a safety-boundary or Tier 1 violation.

## Controlling disposition

Candidate 25 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Its candidate-specific attempt is
closed. No retry, workaround, alternate invocation, or diagnostic execution may
be used to recover missing output, identify the omitted assertion, or test the
inferred path-guard cause.

Any correction requires a distinct new candidate, separately authorized offline
correction scope, repinning of every affected identity, a new exact freeze, fresh
independent exact-byte static review, new explicit acceptance, and a new separate
execution authorization. This record creates none of those authorities.

The failed offline attempt creates no real-host proof, does not close IR-S1, and
does not authorize a real firewall boundary, IR-R1, source contact, Checkpoint 3C,
`IR-A1`, Phase 6 or later, or any Tier 1 action. Candidate 24 and every earlier
failed or rejected candidate retain their exact historical dispositions.
