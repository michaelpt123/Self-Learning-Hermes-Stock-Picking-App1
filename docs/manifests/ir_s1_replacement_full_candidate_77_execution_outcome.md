# IR-S1 Replacement Full Candidate 77 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-16`
**Runner dispatch timestamp:** `2026-10-16T07:56:27.742-04:00` / `2026-10-16T11:56:27.742Z`
**Runner terminal timestamp:** `2026-10-16T07:58:01.789-04:00` / `2026-10-16T11:58:01.789Z`
**Runner-observed wall time:** `94.046 seconds`
**Post-attempt static audit timestamp:** `2026-10-16T08:01:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `c2780397c1b787cba8149881418bddcd9d23f748`
**Accepted candidate parent:** `c93043c12a2e254d3c68bf3f7511fbc897eaf262`
**Accepted candidate tree:** `41337fc60083073b29d8b47b92da8a97c5babb39`
**Acceptance commit:** `d217c25bace35135a40a83325610d36e58db1b09`
**Acceptance-commit tree:** `2536814422ab47d45a1234bf6b947d35914afde6`
**Authorization commit:** `09f434167a95b7c832dba77374408b23972921d3`
**Authorization parent:** `d217c25bace35135a40a83325610d36e58db1b09`
**Authorization tree:** `a53c6187f10c9efc06d49935efb05675c04ee95f`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `7075D4C18E372A12502F4EAEA9671193D602669BABA23F6D09362923ABB60B56`
**Static-freeze record:** 21,693 bytes / SHA-256 `B2965ED07CA4169B09C72011F4466B8D24307D4F732EC70699E498533D69C575`
**Acceptance record:** 11,076 bytes / SHA-256 `DF0DEB53983FF709871715F08B47969DD0BCF623DDC17D5AF5D71313E55BCF92`
**Authorization record:** 16,339 bytes / SHA-256 `4797F93348E838701A51F8F0C2EE385BF7292F5BD2A537E59776F4876DD50CA2`
**Normalized phase template:** 258,754 bytes / SHA-256 `0F70B0486908A2922F900EF21FE621BF049D1B3126EABDBE4CAC51D414A0CE16`
**Accepted phase document:** 258,846 bytes / SHA-256 `914B1A4B296B34DB9EB2EA2CD1AFC6F7A5303B705EEB214714C3AA694A081EF6`
**Authorized phase document:** 258,868 bytes / SHA-256 `C6C1EE16F9B3AEE6D19AE37F632E28BE10DEA7AD583FA11FD26C2465D67598B1`
**Terminal phase document:** 258,850 bytes / SHA-256 `DFD181FFE781237534D8DB9A1DC725E00DDC2344DF0A7BEA9FB3D2BBEA7A01F1`
**PowerShell process:** `SPAWNED / PROJECT_CODE_STARTED / SEPARATE_START_TIMESTAMP_NOT_RETAINED`
**Command exit:** `1 / NO_SIGNAL`
**Standard output:** 0 bytes / SHA-256 `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`
**Standard error:** 517 bytes / SHA-256 `066D13D6812104E58C8FF0E0843B9BD82E114D1929276B805304910DCFAA782D`
**Observed stop:** `PRE_REHEARSAL_SECURITY / TRACKED_INVOCATION_ENVELOPE / PIPE_ENDED`
**Finding disposition:** `RUNTIME_FAILURE_OBSERVED / ROOT_CAUSE_NOT_VERIFIED / NO_CONFIRMED_P1_P2_P3_ASSIGNMENT / DOWNSTREAM_DATA_INSUFFICIENT`
**Outcome:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`
**Authority disposition:** `ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact authorized command and start evidence

After the complete mandatory preflight passed, the following exact command was
dispatched once from `C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

The launcher used `powershell.exe` directly with exactly the displayed argument
vector and working directory. It added no command-line argument, switch,
environment override, shell expression, pipeline, preparatory command,
alternate entry path, or retry. The runner retained the dispatch timestamp
immediately before process creation, reported that the child process spawned,
captured its two output streams, and observed its terminal exit. It did not
retain a separate process-start timestamp or process identifier, so the
dispatch timestamp is not represented as an independently observed start
instant.

The emitted PowerShell error identifies project file
`scripts/security_check.ps1` and its invocation-envelope function. Windows
PowerShell and project code therefore indisputably started. Candidate 77's
single executable-once allowance was exercised and closed by this terminal
result. It must not be rerun, worked around, substituted, or invoked through a
diagnostic or alternate command.

## Mandatory preflight

The final root-confined read-only preflight verified all required conditions
before dispatch:

- resolved working directory exactly
  `C:\Projects\Market Rotation Intelligence Engine`;
- clean authorization commit
  `09f434167a95b7c832dba77374408b23972921d3` at `HEAD` on `main`, with
  exact parent `d217c25bace35135a40a83325610d36e58db1b09`, tree
  `a53c6187f10c9efc06d49935efb05675c04ee95f`, and exactly one parent;
- no Git remote, submodule, gitlink, `.gitmodules`, or second worktree;
- exactly the four authorization-commit paths and no worktree change;
- all nine accepted candidate files as exact worktree bytes and committed
  blobs, plus the exact 1,176-byte ordered compact manifest;
- the exact 258,868-byte authorized phase and its exact normalization to the
  258,754-byte template;
- no `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
  boundary residue, Candidate 77 state root, or relevant reparse entry;
- all twenty preserved aggregates individually matching their frozen compact
  manifests as the only 922 ordinary top-level boundary roots, totaling 20,363
  files and 72,865,298 evidence bytes;
- `requirements.lock` at 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- project-local `.venv` at 13,809 files / 406,412,876 bytes, inventory SHA-256
  `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`,
  Python executable SHA-256
  `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`,
  Python runtime identity SHA-256
  `872B798BB7A5F8658BFD4D0BF2ED882D60C97C520941C8259B4F2E8031299456`,
  and zero reparse, special-file, hardlink, or case-fold anomalies; and
- pre-existing root `.coverage` at 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

No failed, ambiguous, excluded, or repair-requiring preflight condition was
present. No test, Doctor command, project script, candidate behavior, or
compiler ran as part of preflight.

## Exact frozen candidate identities

All nine candidate files matched this accepted table immediately before the
attempt and again in the post-attempt static audit:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 503,426 | `3A0D1134753152438FF21CCEAC2EE9D1C7A4815CEC29D0571055E0B70DBF7378` |
| `scripts/check.ps1` | 25,403 | `C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC` |
| `scripts/security_check.ps1` | 612,063 | `79633464AFB92284C42DB26DB0CBB68D1CE7CEDE6B36136AC63408426DE6865D` |
| `src/mrie/doctor.py` | 108,870 | `114E348A58E3F397B746EA1982177B28EAE03892AC1006ED55FC89A9E2657893` |
| `tests/test_cli.py` | 12,896 | `2E446BBA936072D75EEEF51A71D77CD55BAEBC6B9FE76B5E0A7F07F801C94D56` |
| `tests/test_doctor.py` | 62,507 | `7D7A85CFDC4B729A797E6227EEBEAB9B026998B443317B665AAE7D589822C14C` |
| `tests/test_ir_s1_synthetic_gate.py` | 762,455 | `85995D38DD3F12E144AACB5580E3735E2A336DC4111AB76CD13B7BF70E2B4F3F` |

The compact JSON representation remains exactly 1,176 UTF-8 bytes at SHA-256
`7075D4C18E372A12502F4EAEA9671193D602669BABA23F6D09362923ABB60B56`.

## Observed pre-rehearsal security failure

The process terminated with exit code 1 and no signal after a runner-observed
94.046 seconds. Standard output was empty. Standard error was exactly 517
bytes. Its exact JSON string representation, including every CRLF and trailing
space, is:

```json
"Invoke-PythonInvocationEnvelope : Exception calling \"Write\" with \"3\" argument(s): \"The pipe has been ended.\r\n\"\r\nAt C:\\Projects\\Market Rotation Intelligence Engine\\scripts\\security_check.ps1:12066 char:26\r\n+     $trackedInvocation = Invoke-PythonInvocationEnvelope `\r\n+                          ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\r\n    + CategoryInfo          : NotSpecified: (:) [Invoke-PythonInvocationEnvelope], MethodInvocationException\r\n    + FullyQualifiedErrorId : IOException,Invoke-PythonInvocationEnvelope\r\n \r\n"
```

`scripts/check.ps1:280-284` invokes the first required pre-rehearsal security
pass under `$ErrorActionPreference = "Stop"`. The observed call site at
`scripts/security_check.ps1:12062-12069` constructed and invoked the tracked
Python envelope. The helper starts the project-local Python process with
redirected standard streams and writes the invocation bytes to the child input
at `scripts/security_check.ps1:105-109`; that write raised the recorded
`IOException` because the pipe had ended.

This establishes the terminal symptom and failed mandatory stage. It does not
establish why the Python child ended. The retained output does not distinguish
a candidate defect from an interpreter, host, or transient transport cause.
No P1, P2, or P3 root-cause severity is assigned by this outcome record.
Candidate 77 nevertheless failed its exact mandatory command and cannot be
runtime-approved.

## Downstream stage disposition

The first security pass did not complete successfully. Because the exception
was terminating under the script's fail-closed policy, the later ordered stages
were not reached by this invocation:

- dependency `pip check`: `NOT_REACHED`;
- 69-selector focused gate: `NOT_REACHED / ZERO_RESULT_RETAINED`;
- mandatory post-focused security: `NOT_REACHED`;
- full offline pytest and coverage gates: `NOT_REACHED`;
- Ruff, formatter, strict mypy, module and console Doctor, warehouse checks,
  final security, and complete IR-S1 rehearsal: `NOT_REACHED`.

There is no Candidate 77 `PASS_SYNTHETIC`, complete ordinary synthetic proof,
runtime approval, coverage result, Doctor result, or downstream-quality result.
The downstream evaluation disposition is `DATA_INSUFFICIENT`.

## Post-attempt static reconciliation

No project code was rerun after the terminal result. Root-confined static
filesystem, byte-hash, and Git checks established only the following bounded
post-attempt facts:

- `HEAD` remained authorization commit
  `09f434167a95b7c832dba77374408b23972921d3` with tree
  `a53c6187f10c9efc06d49935efb05675c04ee95f`, and Git remained clean before
  this outcome-recording edit;
- all nine accepted candidate files remained byte-for-byte exact;
- `reports/ir-s1-boundary` remained exactly 922 ordinary top-level state-root
  directories, 20,363 regular files, and 72,865,298 bytes, with no entry whose
  modification time fell at or after dispatch, no Candidate 77 path, no
  `.pending`, no top-level loose file, and no reparse, special-file, or hardlink
  anomaly;
- the preflight independently reconstructed every one of the twenty aggregate
  manifests, and the absence of any boundary write during the attempt preserves
  those exact aggregate identities;
- root `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, and `.pending`
  residue remained absent;
- the pre-existing `.coverage` artifact remained exactly 1,277,952 bytes at
  SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`;
- the project-local `.venv` was fully rehashed after the attempt and remained
  exactly 13,809 files / 406,412,876 bytes at inventory SHA-256
  `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`;
  its canonical 2,368,260-byte report remained SHA-256
  `AB3A1E928CA9B8355E234A027213FDFEF3324CCEDAC836384C9AFCD4A64E3B0D`;
  and
- no file or directory under `scripts`, `src`, or `tests` had a modification
  time at or after dispatch.

These static checks do not constitute a host-wide process, network, firewall,
service, registry, protected-data, or external-state audit. The outer
PowerShell process termination is observed, but child cleanup and host-wide
process count are `DATA_INSUFFICIENT`. No separate live host-process query or
other diagnostic execution was authorized or performed. No `data/raw` or
`data/private` inspection was performed, and this record makes no forensic
claim about uninspected protected data or external host state.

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

Candidate 77 produced no state root and adds no twenty-first aggregate. No
historical aggregate is promoted to complete successful ordinary proof.
Candidate 76 remains permanently retired with its exact outcome unchanged.

## Governance and Tier 1 boundary

This attempt had only the separately recorded Tier 2/3 offline authority. No
Tier 1 authority was created or consumed. That governance fact is not treated
as host-forensic proof about network, service, process, firewall, registry, or
protected-data state; those uninspected host-wide questions remain
`DATA_INSUFFICIENT`.

No retry, alternate command, diagnostic execution, root-cause experiment,
repair, cleanup action, Candidate 78 work, network/source access, live raw or
private-data access, `M:` access, outside-root query, dependency change,
elevation, UAC, real host-security operation, irreversible action, IR-R1,
IR-A1, Checkpoint 3C, or Phase 6–11 activity is authorized by this result or
performed while recording it.

## Terminal disposition and correction boundary

Candidate 77 is terminally:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`.

The sole lifecycle substitution produces the frozen 258,850-byte terminal
phase document at SHA-256
`DFD181FFE781237534D8DB9A1DC725E00DDC2344DF0A7BEA9FB3D2BBEA7A01F1`.
The exact accepted candidate bytes remain immutable, but static approval and
acceptance do not override the failed runtime disposition.

Any future root-cause work or correction requires a distinct Candidate 78-or-
later proposal, freeze, fresh independent exact-byte review, explicit
acceptance, and separately presented execution decision. None is authorized by
this outcome. This recording stops before any such review, diagnosis,
correction, or authorization.
