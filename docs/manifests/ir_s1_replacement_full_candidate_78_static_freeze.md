# IR-S1 Replacement Full Candidate 78 — Unexecuted Static Freeze

**Freeze date:** `2026-10-16`
**Preparation timestamp:** `2026-10-16T14:32:52-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `8984245b6e47c431634faf5881617ea97487c4db`
**Preparation-parent parent:** `09f434167a95b7c832dba77374408b23972921d3`
**Preparation-parent tree:** `05ca90824daccae96d3996b7644d59f7550267d4`
**User authorization:** after the assistant presented one exact reversible Tier 2/3 Candidate 78 transport-diagnostic correction, focused-selector verification, freeze, one evidence commit, and fresh-review action, the user stated exactly: `continue`
**Context-bound scope:** preserve Candidate 77's immutable outcome; harden only `Invoke-PythonInvocationEnvelope`; extend only its existing selected transport regression with production-scale and early-child-close coverage without adding or renaming a top-level test; invoke only that selector plus root-confined static Git, hash, and whitespace verification; rotate and repin the governed lifecycle; freeze Candidate 78; create one evidence commit; obtain three fresh independent read-only exact-byte reviews plus root reconciliation; and stop at the verdict
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`; only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Focused-selector status:** `ATTEMPTED / PROJECT_VENV_LAUNCHER_EXIT_103 / PYTEST_NOT_STARTED / SELECTOR_NOT_EXECUTED / DATA_INSUFFICIENT_FOR_RUNTIME_BEHAVIOR`
**Execution status:** `NO_FULL_GATE / NO_DOCTOR / NO_PROJECT_SCRIPT / NO_ENTRY_PATH / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_CANDIDATE_EXECUTION / NO_SYNTHETIC_RUNTIME_PROOF`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Candidate 77 immutable outcome

Candidate 77's sole exact command ran once from clean authorization commit
`09f434167a95b7c832dba77374408b23972921d3`. It exited 1 during the first
pre-rehearsal security invocation envelope after the parent-side stdin write
raised `IOException / The pipe has been ended`. The retained attempt did not
preserve the child exit code or stderr, so the controlling result remains
`RUNTIME_FAILURE_OBSERVED / ROOT_CAUSE_NOT_VERIFIED /
NO_CONFIRMED_P1_P2_P3_ASSIGNMENT / DOWNSTREAM_DATA_INSUFFICIENT`.

Candidate 77 is permanently `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its immutable
16,844-byte outcome record has SHA-256
`DF6EEF226D507F5E0781A74C8F95286797E8F90364B53054927B12306C7836CC`
and is committed at `8984245b6e47c431634faf5881617ea97487c4db`.

Exact evidence is in
[`ir_s1_replacement_full_candidate_77_execution_outcome.md`](ir_s1_replacement_full_candidate_77_execution_outcome.md).

## Bounded Candidate 78 correction

Candidate 78 preserves Candidate 77's functional cleanup-order correction and
changes only the invocation transport's confirmed diagnostic-loss path, its
existing selected regression, and the exact preservation ripple:

1. stdin is encoded once and transferred in deterministic 65,536-byte chunks;
2. only fully returned writes advance `confirmed_stdin_bytes`, so a failed
   partial chunk is never overstated;
3. write, flush, and close failures remain distinguishable, and stdin closure
   is always attempted best-effort;
4. only a transport failure activates bounded child wait, best-effort kill,
   second bounded reap, and bounded asynchronous stdout/stderr drainage;
5. the primary transport exception remains authoritative while secondary
   close, wait, kill, and reap exception types are retained separately;
6. schema `mrie.security_python_transport_failure.v1` records the confirmed
   and total byte counts, child reap/exit/kill state, drain state, exception
   identity, and Base64-safe UTF-8 stdout, stderr, and message evidence;
7. ordinary success and ordinary nonzero-child behavior retain the exact
   `{ ExitCode, StandardOutput, StandardError }` return contract and have no
   new timeout;
8. the existing
   `test_ir_s1_security_transports_quoted_multiline_python_via_stdin` selector
   preserves its small success, Unicode, and nonzero-exit cases, adds a
   production-scale payload larger than Candidate 77's approximately 1.616 MB
   invocation, and adds deliberate early-reader closure with structured
   failure assertions; and
9. the enlarged inline helper is executed from the selector's existing
   file-backed Windows PowerShell harness, avoiding the Windows encoded-command
   length limit without adding or renaming a top-level test.

The synchronous chunked write does not claim to bound elapsed time if a living
child stops reading while keeping its stdin handle open. Candidate 78 addresses
the observed early-close diagnostic loss; it does not claim a broader
asynchronous-write cancellation proof.

No coordinator, broker, entry-path, publication-path, record-schema, timing,
evidence-aggregate, coverage, or candidate-behavior change is included.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 503,426 | `3A0D1134753152438FF21CCEAC2EE9D1C7A4815CEC29D0571055E0B70DBF7378` |
| `scripts/check.ps1` | 25,403 | `C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC` |
| `scripts/security_check.ps1` | 618,260 | `1873AE2A93968DF9FA62EDD3D502134144433B4FDEBC8FA805108DBD52C16EA5` |
| `src/mrie/doctor.py` | 112,663 | `E4D5BCFDA590DCA12DD5F7281ECC4303AFCA4C2173FCC26E5FC636E0F6899F0B` |
| `tests/test_cli.py` | 12,896 | `D7DFFD02E8FE449BE4B81F6E78663FD956E620D6E23D905CA03B031FCB9AABF7` |
| `tests/test_doctor.py` | 63,305 | `383456B9388CCB035AF9C3CF9C9D094672C4B862892E806C156C73F1D66D04F8` |
| `tests/test_ir_s1_synthetic_gate.py` | 767,934 | `1B2C53CBEBDBB4F966B0CA6D0E9F8E4BFA4EA0E0980119A78CDAC0BEC66A7575` |

The ordered compact JSON manifest is the array of those nine entries in the
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, no
insignificant whitespace, and no trailing newline. It is exactly 1,176 UTF-8
bytes at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.

The first four artifacts remain byte-identical to Candidate 77. Any
candidate-byte change invalidates this freeze and requires a new identity
table, compact-manifest digest, and fresh independent exact-byte review.

## Whole-document lifecycle authority

Candidate 78 recognizes exactly seven complete lifecycle states. The
production helper replaces only the sole exact lifecycle line with:

```text
**Candidate 78 lifecycle:** `<GOVERNED_CANDIDATE_78_LIFECYCLE_PLACEHOLDER>`.
```

The normalized complete `docs/CURRENT_PHASE.md` template is exactly 262,170
bytes at SHA-256
`F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153`.
All seven substitutions preserve exactly five Candidate 78 semantic lines and
have these identities:

| State | Bytes | SHA-256 |
| --- | ---: | --- |
| `PENDING_FRESH_INDEPENDENT_REVIEW` | 262,238 | `1FF7B54071C4718E468A5E2764D3CAA2C4BD726DE81AA866673ECEFA99BC77CE` |
| `INDEPENDENTLY_APPROVED_AND_ACCEPTED` | 262,262 | `4B16ABC389F618720C615EDA18B90E7C9A9D73203D7809730BBB87DC496BB5E2` |
| `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION` | 262,284 | `91544D66BCDBF90A9948E170E753523E8F5F9BD90CA8DC63074B61E42D30261D` |
| `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW` | 262,267 | `728EE28FC35172A73A5C537800CCE8224EC5FC6F95ADFE512F8E13E5747BE3FD` |
| `EXECUTION_FAILED_RETIRED` | 262,266 | `159C75AB288B6D8CFB976CCD25080ED88EADE51391AB65AC6BA98C261FC5E36C` |
| `EXECUTION_SUCCEEDED_REVIEW_REJECTED` | 262,294 | `D4EC05AD7B5266885DA066D6F659FB85659FF00CB00C9792C7183F342191511E` |
| `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED` | 262,304 | `B5C4D1B10F46EF4F1D13730B01A5600FDBFA807002D23254449811E8B38771B9` |

The ordered lifecycle-anchor mapping is 1,558 compact UTF-8 JSON bytes at
SHA-256 `0772DB8F71A2E9CA9BCBC04E612472654D593F82A17B99624BE055FE295E4925`.

The compact ordered semantic-contract JSON contains 48 keys: the five current
fields; Candidate 77's fixed authorization-history and execution-outcome
anchors; every ordered fixed outcome or rejection through Candidate 41;
`forbidden_dynamic_labels`; `lifecycle_placeholder`; `template_bytes`; and
`template_sha256`. It is 63,295 UTF-8 bytes at SHA-256
`A51A9A5CCA6A3F27803AF0C3D4B973BD9F9C60566F675AB183E23FB471230B14`.
Its order mechanically preserves the production required-non-lifecycle tuple,
with `active_token` inserted immediately after `active_anchor`, followed by the
four trailing lifecycle-template fields. Its leading keys are therefore
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `candidate_77_authorization_history_anchor`,
`offline_freeze_anchor`, and `candidate_77_outcome_anchor`.

The exact Candidate 77 authorization-history line is excluded only from the
five-line Candidate 78 semantic-name count because that immutable historical
line names Candidate 78 as a then-forbidden successor. It is still required
exactly once and is bound by both the whole-document template and the 48-key
semantic contract.

## Exact transport fingerprints

| Surface | Bytes | SHA-256 |
| --- | ---: | --- |
| regex-extracted `Invoke-PythonInvocationEnvelope` source | 8,651 | `345E7FE37BAE47046C0B4F006074747A3A653F4A33B94FCF6F5036E0F0597FA8` |
| AST-style exact selected transport-test source including final LF | 15,569 | `CAD86E5F93893268B80D78B01D47747A3FCB2B595361690D4CEF2FA91D5B759F` |

Candidate 77's corresponding baselines were 2,454 bytes at SHA-256
`81B5F2A85E24714D626EEA3E010F64F1CF39DD3896C1F3B83E8593CFBAD91B98`
and 11,443 bytes at SHA-256
`0BAAFB537BBC2FAB93E87ED7E2EEA98690DBE4E219FCC6FC0DA963833C5821C3`.
The exact Doctor result block remains 3,278 bytes at SHA-256
`86CA7E580F3CBCEA25A178631CA3175BB127D8D7C96748BC1EB4C6231C6AD815`.

## Preserved evidence and runtime invariants

All twenty exact disjoint historical aggregates remain 922 roots / 20,363
files / 72,865,298 evidence bytes. Candidate 76's exact twentieth aggregate
remains 48 roots / 1,361 files / 4,909,897 bytes with a 301,341-byte manifest
at SHA-256
`6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B`.
Candidate 77 produced no aggregate, and Candidate 78 is unexecuted and adds no
aggregate. None of the twenty aggregates is a complete successful ordinary
rehearsal proof.

The exact focused inventory remains 16 synthetic plus 53 adversarial selectors,
69 total. Command inventories remain 37 coordinator and 81 broker commands.
Source-derived schema counts remain 13 / 12 / 10. Candidate 46's same-directory
staged durable no-replace publication, strict final retention, and 228 / 236 /
240 path bounds remain unchanged. Branch coverage remains enabled with statement
and branch floors of 90 percent and no omission.

## Historical-handoff reconciliation

The exact Candidate 74, Candidate 75, Candidate 76, and Candidate 77 freeze-time
handoff sentences are absent from the live phase and current freeze anchor,
preserved in their immutable freeze records, and each retained exactly once in
`docs/PROJECT_MEMORY.md` as explicitly qualified historical contract text. The
exact Candidate 78 durable handoff occurs in the live phase, current freeze
anchor, this freeze, and project memory.

## Verification performed and limitation

Preparation used only project-root-local byte reads, SHA-256 hashing, static
text and marker reconciliation, read-only Git inspection, Git whitespace
verification, the one explicitly authorized selector attempt, and read-only
pre-freeze review. No network, dependency, environment, protected-data,
outside-root, `M:`, elevated, host-security, coordinator, broker, or rehearsal
action occurred.

The exact selector command was attempted through the project-local launcher:

```text
C:\Projects\Market Rotation Intelligence Engine\.venv\Scripts\python.exe -I -m pytest -p no:cacheprovider --noconftest tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_transports_quoted_multiline_python_via_stdin -q
```

The launcher exited 103 after 26 milliseconds, before pytest started, with
empty stdout and exact 85-byte stderr at SHA-256
`84863B699C566106F462243CCEC54677D908FF1173B142BF759A0F3C3A63844B`:

```text
No Python at '"C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe'
```

An ordinary sandbox-runner attempt separately failed before command start with
`CreateProcessAsUserW error 5`. No escalation, alternate interpreter,
dependency/environment repair, or outside-root inspection was attempted. These
facts are runner and verification limitations, not Candidate 78 runtime proof
and not a revision of Candidate 77's `ROOT_CAUSE_NOT_VERIFIED` disposition.

A fresh read-only pre-freeze audit returned
`APPROVE PREFREEZE / ZERO_P1 / ZERO_P2`. Static reconciliation established the
exact phase and candidate identities above, unchanged first four candidate
files, one current pending lifecycle line, exactly five Candidate 78 semantic
lines, one fixed Candidate 77 authorization-history anchor, one fixed Candidate
77 outcome anchor, the exact 69-selector and 37/81 command inventories, clean
Git whitespace, and the exact authorized changed-path scope.

Because pytest never started, no test passed or failed. No Doctor, full gate,
project script, PowerShell parser, Python AST/parser, Ruff, mypy, coordinator,
broker, child rehearsal, candidate execution, or synthetic runtime behavior was
run or claimed.

## Review and authority boundary

Candidate 78 is frozen in the evidence commit carrying this handoff and is pending three fresh independent read-only exact-byte review tracks plus root reconciliation. No additional Candidate 78 evidence commit is a remaining action. Even unanimous approval creates no acceptance or execution authority.

Review must verify the final commit, parent, tree, all nine ordinary Git blobs
against worktree bytes, the exact 1,176-byte ordered compact-manifest SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`,
the phase template and seven substitutions, lifecycle and semantic maps,
transport fingerprints, Candidate 77's immutable outcome, all twenty aggregate
totals, 69-selector inventory, historical-handoff truth table, unchanged
runtime invariants, append-only timeline, whitespace, residue, and a clean
checkout. It must preserve the focused-selector launch limitation exactly and
must not reinterpret it as behavioral success or failure.

After fresh independent approval, the exact Candidate 78 commit and exact
ordered-manifest SHA-256 must be presented for a new explicit acceptance-only
decision. Acceptance alone would not authorize execution. A later exact
one-attempt offline execution would require a separately presented action, a
new user decision, and its own committed authorization record.

No Candidate 78 acceptance or execution, successor candidate, test retry,
environment repair, full gate, Doctor, project script, coordinator, broker,
rehearsal, network/source access, protected-data access, `M:` access,
outside-root access, dependency change, elevation, host-security operation,
irreversible action, later checkpoint, or Tier 1 action is authorized here.
