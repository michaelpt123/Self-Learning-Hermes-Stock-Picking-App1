# IR-S1 Replacement Full Candidate 78 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-16`
**Runner dispatch timestamp:** `2026-10-16T18:03:59.839-04:00` / `2026-10-16T22:03:59.839Z`
**Observed child-start timestamp:** `2026-10-16T18:03:59.967-04:00` / `2026-10-16T22:03:59.967Z`
**Runner terminal timestamp:** `2026-10-16T18:05:35.615-04:00` / `2026-10-16T22:05:35.615Z`
**Runner-observed wall time after child start:** `95.648 seconds`
**Post-attempt static audit timestamp:** `2026-10-16T18:06:50.305-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `84bf33b003d2f45998102ed5e01fc5340fc14cf1`
**Accepted candidate parent:** `8984245b6e47c431634faf5881617ea97487c4db`
**Accepted candidate tree:** `19de12032e317292638b80b7342031c2948260c0`
**Acceptance commit:** `0248f1daad628e6ce6d7b08e4d52a2ce975f43c8`
**Acceptance-commit tree:** `cb5fea2dde9852ddcbce7300835df806f336cd49`
**Authorization commit:** `53156e2930ba9081f8f68738a925cd6c5e28e2d1`
**Authorization parent:** `0248f1daad628e6ce6d7b08e4d52a2ce975f43c8`
**Authorization tree:** `04c57f3a632532093db15eb02d32563a9440fcdf`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`
**Static-freeze record:** 15,682 bytes / SHA-256 `68C98F7B1345102CC7B097556A629109C895FC407838253E1066304B93758505`
**Acceptance record:** 12,230 bytes / SHA-256 `1FFE79020D8230D2CE3D3BB9F5220AD33E901B5BEB22DB052303DEE411480EF0`
**Authorization record:** 18,359 bytes / SHA-256 `7442A466FC8E56E7B3EE11550FF4C0DBA4EE3766A83809C1F3299B48BDE89FE8`
**Normalized phase template:** 262,170 bytes / SHA-256 `F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153`
**Accepted phase document:** 262,262 bytes / SHA-256 `4B16ABC389F618720C615EDA18B90E7C9A9D73203D7809730BBB87DC496BB5E2`
**Authorized phase document:** 262,284 bytes / SHA-256 `91544D66BCDBF90A9948E170E753523E8F5F9BD90CA8DC63074B61E42D30261D`
**Terminal phase document:** 262,266 bytes / SHA-256 `159C75AB288B6D8CFB976CCD25080ED88EADE51391AB65AC6BA98C261FC5E36C`
**Pre-outcome project memory:** 365,519 bytes / SHA-256 `0DC615CE4E4907D9283D65664218B233E9563D1323324CCEB2560FC7FA54B9D1`
**Pre-outcome timeline prefix:** 770,166 bytes / SHA-256 `459F117E1D2923E343993721526FA282B93CC33CBF20619A7DB27C484E25BADF`
**PowerShell process:** `SPAWNED / START_TIMESTAMP_RETAINED / PROJECT_CODE_STARTED / PID_24168`
**Command exit:** `1 / NO_SIGNAL`
**Standard output:** 0 bytes / SHA-256 `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`
**Standard error:** 2,032 bytes / SHA-256 `890E9CD7E49F058A586559E880D254EEBB4F2E778266E32D6F8DA9326ED3AC31`
**Observed stop:** `PRE_REHEARSAL_SECURITY / PYTHON_TRANSPORT / STDIN_WRITE / CHILD_EXIT_103 / PIPE_ENDED`
**Finding disposition:** `RUNTIME_FAILURE_OBSERVED / ROOT_CAUSE_NOT_VERIFIED / NO_CONFIRMED_P1_P2_P3_ASSIGNMENT / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command and observed start

After the complete mandatory preflight passed, the following exact command was
dispatched once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

The approved non-elevated project-local Node child-process dispatcher launched
`powershell.exe` directly with exactly the displayed argument vector and
working directory. It added no command-line argument, switch, environment
override, shell expression, pipeline, redirection, preparatory command,
alternate entry path, or retry. The runner retained the timestamp immediately
before process creation, observed the child `spawn` event 128 milliseconds
later, retained PID 24168, captured both output streams as bytes, and observed
the terminal `close` event with exit code 1 and no signal.

The emitted PowerShell error identifies project file
`scripts/security_check.ps1:279`. Windows PowerShell and project code therefore
started. Candidate 78's single executable-once allowance was exercised and
closed by this terminal result. It must not be rerun, worked around,
substituted, repaired, or invoked through a diagnostic or alternate command.

## Mandatory preflight

Root and an independent read-only reconciliation both returned `PASS` before
dispatch. The final root-confined static preflight verified:

- resolved working directory exactly
  `C:\Projects\Market Rotation Intelligence Engine`;
- clean authorization commit
  `53156e2930ba9081f8f68738a925cd6c5e28e2d1` at `HEAD` on `main`, exact parent
  `0248f1daad628e6ce6d7b08e4d52a2ce975f43c8`, tree
  `04c57f3a632532093db15eb02d32563a9440fcdf`, exactly one parent, and exactly
  the four authorization-recording paths;
- no Git remote, submodule, `.gitmodules`, or second worktree;
- all nine accepted candidate files as exact direct regular worktree files and
  accepted committed blobs, plus the exact ordered compact manifest;
- the exact 262,284-byte authorized phase and exact normalization to the
  262,170-byte template;
- no `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
  boundary residue, Candidate 78 state root, or governed-scope reparse entry;
- every one of the twenty preserved aggregates independently matching its
  frozen compact manifest as the only 922 top-level boundary roots, totaling
  20,363 files and 72,865,298 evidence bytes;
- `requirements.lock` at 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- project-local `.venv` at 13,809 files / 406,412,876 bytes, inventory SHA-256
  `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`,
  and zero reparse, special-file, hardlink, or case-fold anomalies; and
- pre-existing root `.coverage` at 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

No failed, ambiguous, excluded, or repair-requiring preflight condition was
present. No test, Doctor command, PowerShell command, project script, candidate
behavior, or compiler ran as part of preflight.

## Exact frozen candidate identities

All nine candidate files matched this accepted table immediately before the
attempt and again in the post-attempt static audit:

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

The compact JSON representation remains exactly 1,176 UTF-8 bytes at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.

## Observed pre-rehearsal security failure

The PowerShell process terminated with exit code 1 and no signal 95.648 seconds
after the observed child-start event. Standard output was empty. Standard error
was exactly 2,032 bytes. Its exact JSON string representation, preserving every
captured CRLF, formatter wrap, and trailing space, is:

```json
"Security Python invocation transport failed: {\"schema\":\"mrie.security_python_transport_failure.v1\",\"stage\":\"STDIN_WRITE\r\n\",\"confirmed_stdin_bytes\":0,\"invocation_bytes\":1616486,\"child_reaped\":true,\"child_exit_code\":103,\"child_kill_attempted\"\r\n:false,\"child_kill_succeeded\":false,\"stdout_drain\":\"COMPLETE\",\"stderr_drain\":\"COMPLETE\",\"standard_output_text_utf8_base\r\n64\":\"\",\"standard_error_text_utf8_base64\":\"Tm8gUHl0aG9uIGF0ICciQzpcVXNlcnNcTWljaGFlbFxBcHBEYXRhXExvY2FsXFByb2dyYW1zXFB5d\r\nGhvblxQeXRob24zMTJccHl0aG9uLmV4ZScNCg==\",\"exception_type\":\"System.IO.IOException\",\"exception_hresult\":-2147024787,\"exce\r\nption_message_utf8_base64\":\"VGhlIHBpcGUgaGFzIGJlZW4gZW5kZWQuDQo=\",\"stdin_close_exception_type\":null,\"child_wait_excepti\r\non_type\":null,\"child_kill_exception_type\":null,\"child_reap_exception_type\":null}\r\nAt C:\\Projects\\Market Rotation Intelligence Engine\\scripts\\security_check.ps1:279 char:9\r\n+         throw \"Security Python invocation transport failed: $transpor ...\r\n+         ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\r\n    + CategoryInfo          : OperationStopped: (Security Python...ion_type\":null}:String) [], RuntimeException\r\n    + FullyQualifiedErrorId : Security Python invocation transport failed: {\"schema\":\"mrie.security_python_transport_f \r\n   ailure.v1\",\"stage\":\"STDIN_WRITE\",\"confirmed_stdin_bytes\":0,\"invocation_bytes\":1616486,\"child_reaped\":true,\"child_e  \r\n  xit_code\":103,\"child_kill_attempted\":false,\"child_kill_succeeded\":false,\"stdout_drain\":\"COMPLETE\",\"stderr_drain\":\"   \r\n COMPLETE\",\"standard_output_text_utf8_base64\":\"\",\"standard_error_text_utf8_base64\":\"Tm8gUHl0aG9uIGF0ICciQzpcVXNlcnN    \r\ncTWljaGFlbFxBcHBEYXRhXExvY2FsXFByb2dyYW1zXFB5dGhvblxQeXRob24zMTJccHl0aG9uLmV4ZScNCg==\",\"exception_type\":\"System.IO    \r\n.IOException\",\"exception_hresult\":-2147024787,\"exception_message_utf8_base64\":\"VGhlIHBpcGUgaGFzIGJlZW4gZW5kZWQuDQo    \r\n=\",\"stdin_close_exception_type\":null,\"child_wait_exception_type\":null,\"child_kill_exception_type\":null,\"child_reap    \r\n_exception_type\":null}\r\n \r\n"
```

The transport evidence reports schema
`mrie.security_python_transport_failure.v1`, stage `STDIN_WRITE`, zero
confirmed standard-input bytes from a 1,616,486-byte invocation, a reaped child
with exit code 103, no kill attempt, and complete stdout and stderr drainage.
Its nested child stderr Base64 decodes exactly to:

```text
No Python at '"C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe'
```

including its terminal CRLF. The exception type is `System.IO.IOException`,
HRESULT `-2147024787`; the encoded exception message decodes to `The pipe has
been ended.` plus CRLF. The PowerShell error was thrown at
`scripts/security_check.ps1:279`.

These facts establish the terminal symptom, the failed mandatory stage, and
successful drainage and reaping of the security child. They do not establish
why the child reported the quoted Python path as unavailable. The retained
output does not distinguish a candidate defect from an interpreter, host, or
transient transport cause. This record therefore assigns no P1, P2, or P3
root-cause severity. Candidate 78 nevertheless failed its exact mandatory
command and cannot be runtime-approved.

## Downstream stage disposition

The first required pre-rehearsal security pass did not complete successfully.
Because the failure was terminating under the gate's fail-closed policy, every
later ordered stage was not reached:

- dependency `pip check`: `NOT_REACHED`;
- 69-selector focused gate: `NOT_REACHED / ZERO_RESULT_RETAINED`;
- mandatory post-focused security: `NOT_REACHED`;
- full offline pytest and coverage gates: `NOT_REACHED`;
- Ruff, formatter, strict mypy, module and console Doctor, warehouse checks,
  and final security: `NOT_REACHED`; and
- complete Candidate 78 synthetic rehearsal and evidence publication:
  `NOT_REACHED`.

No Candidate 78 test passed or failed. There is no Candidate 78
`PASS_SYNTHETIC`, state-root aggregate, complete ordinary synthetic proof,
runtime approval, coverage result, Doctor result, or downstream-quality
result. The downstream evaluation disposition is `DATA_INSUFFICIENT`.

## Post-attempt static reconciliation

No project code was rerun after the terminal result. Root-confined static
filesystem, byte-hash, Git, and whitespace checks established only these
bounded post-attempt facts:

- `HEAD` remained authorization commit
  `53156e2930ba9081f8f68738a925cd6c5e28e2d1` with tree
  `04c57f3a632532093db15eb02d32563a9440fcdf`, and Git was clean before this
  outcome-recording edit;
- all nine accepted candidate files remained byte-for-byte exact, and no file
  under `scripts`, `src`, or `tests` had a modification time at or after
  dispatch;
- `reports/ir-s1-boundary` remained exactly 922 direct top-level state-root
  directories, 20,363 regular files, and 72,865,298 bytes; every historical
  path, byte count, content hash, and modification time matched the preflight;
  there was no Candidate 78 state root, new or removed root, changed evidence,
  `.pending`, loose top-level file, reparse, special-file, hardlink, or
  case-fold anomaly;
- the preflight had independently reconstructed every one of the twenty exact
  aggregate manifests, and the zero-change comparison preserves those exact
  identities;
- root `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
  residue remained absent;
- the pre-existing `.coverage` artifact remained exactly 1,277,952 bytes at
  SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`;
- `requirements.lock` remained exactly 133,394 bytes at SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
  and
- the project-local `.venv` was fully re-enumerated and rehashed after the
  attempt and remained exactly 13,809 files / 406,412,876 bytes at inventory
  SHA-256
  `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`,
  with the same paths and per-file identities and no anomaly.

The outer PowerShell process closed, and the structured diagnostic reports the
security child was reaped with both streams fully drained. No separate
host-wide process, network, firewall, service, registry, protected-data, or
external-state query was authorized or performed. Host-wide state outside the
exact process evidence is `DATA_INSUFFICIENT`. No `data/raw` or `data/private`
inspection was performed, and this record makes no forensic claim about
uninspected protected data or external host state.

## Preserved aggregate identities

The twenty immutable historical aggregates remain:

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
| Candidate 67 | 48 | 1,361 | 4,909,771 | 301,341 | `6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755` |
| Candidate 68 | 48 | 1,360 | 4,908,070 | 301,105 | `71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8` |
| Candidate 69 | 48 | 1,361 | 4,909,751 | 301,341 | `F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC` |
| Candidate 70 | 48 | 1,361 | 4,909,780 | 301,341 | `B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8` |
| Candidate 74 | 48 | 1,361 | 4,908,608 | 301,341 | `8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443` |
| Candidate 76 | 48 | 1,361 | 4,909,897 | 301,341 | `6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B` |
| **Total** | **922** | **20,363** | **72,865,298** | — | — |

Candidate 78 produced no state root and adds no twenty-first aggregate. No
historical aggregate is promoted to complete successful ordinary proof.
Candidates 76 and 77 remain permanently retired with their exact outcomes
unchanged.

## Governance and Tier 1 boundary

The attempt had only the separately recorded Tier 2/3 offline authority. No
Tier 1 authority existed or was consumed. The attempt did not authorize or
perform network or source contact, live `data/raw` or `data/private` access,
`M:` or outside-root access, dependency or environment change, elevation,
real firewall or host-security access, irreversible action, storage work,
Candidate 79, IR-R1, Checkpoint 3C, IR-A1, Phases 6–11, brokerage
connectivity, a recommendation, an order, or a trade.

The raw terminal evidence shows that the security child ended and was reaped;
it does not authorize a repair or diagnostic execution. The failed result may
not be retried, reconstructed, replaced, reclassified as a pass, or used as
runtime approval. Candidate 78 is permanently `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Any successor requires a distinct candidate, correction, freeze, fresh
independent exact-byte review, explicit acceptance, separately presented exact
execution action, and new Rule 8 user decision. This outcome does not authorize
that work, and no successor work begins in this action.
