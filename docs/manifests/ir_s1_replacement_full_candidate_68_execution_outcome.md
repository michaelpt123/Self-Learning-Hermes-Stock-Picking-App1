# IR-S1 Replacement Full Candidate 68 — Bounded Offline Execution Outcome

**Attempt date:** `2026-10-11`
**Launch timestamp:** `2026-10-11T16:57:50.679-04:00`
**Latest Candidate 68 evidence write:** `2026-10-11T17:21:18.4445710-04:00`
**Post-stop read-only audit:** `2026-10-11T17:27:01.9801182-04:00`
**Final host-process audit:** `2026-10-11T17:25:37.4546223-04:00 / ZERO_SURVIVING_CANDIDATE_68_PROCESSES`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate commit:** `7c797d0bb98a0d4287a14a9ab19764be40702b9f`
**Accepted candidate parent:** `466fc9d92d1353706200c4bf609b981da3ff4e50`
**Accepted candidate tree:** `bfdb9f51a5e52208f345c57af6592d8248d1d78c`
**Acceptance commit:** `48e2df18e816dd656e26a90606fda3c3c0dc404e`
**Authorization commit:** `caa0efe97b81d84391bcbe291dce80e29a49c6ff`
**Authorization parent:** `48e2df18e816dd656e26a90606fda3c3c0dc404e`
**Authorization tree:** `6a1288c6f97e6552ada54550aa5a02db348dd88c`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `84DB3D3ABFFC4AB95B02725C7E35BADF9407D9BAE78CAF9A160D0CE98171F5FF`
**Acceptance record:** 9,552 bytes / SHA-256 `EEB1B8F2A9C6DFA23351BD65144571A795BF8A26FA714AB2DF5BB5D86B9457C6`
**Authorization record:** 13,825 bytes / SHA-256 `8F3A6919CFF5DE5AB99FE1B56838DA5F5EBFE6D09820DE8FD668CBAFC935A202`
**Accepted normalized phase template:** 236,453 bytes / SHA-256 `CD5B7C25983E396C9404BCBB1FAA6074D810F16DD1D855CC376864197CDA2B78`
**Authorized phase document:** 236,567 bytes / SHA-256 `9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA`
**Terminal phase document:** 236,549 bytes / SHA-256 `9334D72F5138D0F9A9096A90F462B811476CBF41549156101E84387452E3BCC5`
**Command exit code:** `1`
**Runner-reported elapsed time:** `1,404.1 seconds`
**Initial security:** `PASSED`
**Dependency check:** `PASSED`
**Focused gate:** `FAILED / 66_PASSED / 2_FAILED / 68_SELECTED`
**Focused-gate duration:** `1,222.70 seconds`
**Reconciled findings:** `ZERO_CONFIRMED_P1 / TWO_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`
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
project code started, so Candidate 68's one-attempt authority was consumed at
that point. Candidate 68 must not be rerun, worked around, substituted, or
invoked diagnostically.

## Mandatory preflight

The final complete read-only preflight verified:

- the exact authorized root and clean authorization commit
  `caa0efe97b81d84391bcbe291dce80e29a49c6ff` at `HEAD`, with exact parent
  `48e2df18e816dd656e26a90606fda3c3c0dc404e` and tree
  `6a1288c6f97e6552ada54550aa5a02db348dd88c`;
- all nine accepted ordinary `100644` Git blob and worktree identities and the
  exact 1,175-byte ordered manifest;
- the separately authorized lifecycle line, exact 236,567-byte phase
  document, exact 236,453-byte normalized phase template, and sole lifecycle;
- absence of `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`,
  loose boundary residue, Candidate 68 state roots, and reparse entries;
- all fifteen preserved failed-attempt aggregates as the only 682 boundary
  roots, totaling 13,559 files and 48,319,192 evidence bytes, with every
  aggregate's exact compact manifest independently rehashed;
- `requirements.lock` at exactly 133,394 bytes and SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
  the dedicated project-local `.venv`, all 65 locked external distributions,
  the editable project-local MRIE binding, interpreter, and launchers; and
- the pre-existing root `.coverage` at exactly 1,277,952 bytes and SHA-256
  `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.

No repair, substitution, cleanup, deletion, dependency change, or excluded
action was needed or performed before launch.

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 462,356 | `3F08E56C159C5F58D327A69566A2AFC78DEB2DD427E651E20A4B10C3C57717CF` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 555,904 | `0CE3249789EDEAC0B8F8F3C258C6361A505E9CC0AC195668CAC17C931059BE03` |
| `src/mrie/doctor.py` | 90,931 | `664FE2669F8F5D84C2E7B4DA36016B9EAAB8B1FC45DE352FAFDF6AC679C4BD9D` |
| `tests/test_cli.py` | 12,896 | `4D05EA2582DFFFA3D77A2C4A1B327CE2E1D814015C7368561C0B040BF1A499FC` |
| `tests/test_doctor.py` | 59,880 | `18E2C701B932AA1E624759B3FDED3065AEA17569B2ADBA50C1EB1641DE6DBB7D` |
| `tests/test_ir_s1_synthetic_gate.py` | 701,184 | `DDF55EF9C35F6AEC815D8548666B1B34A020345123D358C217C074205CA12B15` |

All nine identities remained exact after the mandatory stop.

## Successful initial stages

The exact command completed initial security successfully:

```text
MRIE security and secret checks passed.
Tracked files: 519; Git history signatures: clear.
```

The dependency check then completed successfully:

```text
No broken requirements found.
```

These results do not imply focused-gate, full-gate, or runtime approval.

## Mandatory focused-gate failure and stop

The frozen 68-selector focused gate ran and returned:

```text
66 passed / 2 failed in 1222.70 seconds (0:20:22)
scripts/check.ps1:161
```

The mandatory exit-1 stop occurred at `scripts/check.ps1` line 161 with:

```text
IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code 1.
```

The post-focused security check, full offline pytest and branch-enabled
90-percent coverage gate, Ruff, format, strict mypy, module and console
Doctor/warehouse checks, coordinator/broker success rehearsal, and final
security check never started. Each is `NOT_STARTED / DATA_INSUFFICIENT` and
must not be reported as passed.

The runner reported 2,703 output lines, but its retained display omitted the
middle of the output. No complete raw terminal transcript exists or is
claimed. The exact exit, stop point, failed-selector tracebacks, durable state
roots and final records, ordinary pytest cache, and post-stop filesystem audit
support the bounded reconciliation below. Candidate 68 was not rerun to
recover omitted display.

The two failed selectors were:

1. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound`
2. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`

The ordinary pytest cache contains historical failed-selector keys. Those
keys are not treated as proof that any unlisted selector ran or failed in this
attempt; only the two retained current failures are attributed to Candidate
68.

## Candidate 68 durable evidence

The attempt added exactly 48 flat ordinary state roots with 1,360 files
totaling 4,908,070 bytes. The deterministic recursive compact content manifest
enumerates every ordinary file by ordinal state-root name and ordinal
root-relative path with `/` separators and compact objects keyed `path`,
`bytes`, and `sha256`. It is exactly 301,105 UTF-8 bytes at SHA-256
`71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8`.
The compact sorted array of the 48 root names is exactly 4,800 bytes at
SHA-256
`A2AA825EE1040E4C81DBD998ECC0EFDC6EDB753115C6065420513AA6169C1E1F`.
The same manifest method independently reproduced all fifteen earlier
aggregate identities exactly.

Exactly eight roots contain `mrie.ir_s1_boundary_tool_failure.v3` /
`FAIL_SYNTHETIC` records, and each is an expected containment outcome:

| Scenario | Failure detail | Stage | Message SHA-256 | Failure file bytes / SHA-256 |
| --- | --- | --- | --- | --- |
| `authorization-file-mismatch` | `AUTHORIZATION_FILE_MISMATCH` | `VALIDATE_AUTHORIZATION_RECORD` | `747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE` | 899 / `F950ED27F7BB9420C7005F8287E1283D7F4B549B57963D23868068C788117673` |
| `child-identity-replay` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD` | 903 / `64AE883DCD8C8266428FB5C52926641E126DFB0C7134F2D6C834BB46FC4DA018` |
| `command-descriptor-mutation` | `BOUNDED_BROKER_FAILURE` | `ORCHESTRATE_REHEARSAL` | `6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C` | 899 / `7F0ED635D9E7B8A8EF2DDCFFF1C93D24DD6398D852E1BCEBF29EC344596AC39C` |
| `consumed-record-mismatch` | `CONSUMED_RECORD_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553` | 891 / `05C28904D5D084DCFD1E5E93E507700C699709E9A93596C9B33C17840D0B8956` |
| `identity-manifest-mismatch` | `GOVERNING_IDENTITY_MISMATCH` | `VALIDATE_GOVERNING_IDENTITY_RECORD` | `9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E` | 922 / `F1667A6A56C42DAC8B966BBD829F1D87E0C825AD7DBFC2E64BAF5699F9D635BF` |
| `job-reconciliation-nonconvergence` | `JOB_RECONCILIATION_NONCONVERGENCE` | `TERMINATE_AND_CLEANUP` | `36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E` | 940 / `1E0085B9FB8F7230923D6727264F85B47A7CAF9ED425E6045B476A8C0EE0C29E` |
| `mutable-backend-replacement-000000000` | `MUTABLE_BACKEND_IDENTITY_MISMATCH` | `ORCHESTRATE_REHEARSAL` | `E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0` | 907 / `9A96641A9B6B3F2630DFFE4BDF3B6250F0E7414B1EB606698E00328CC8946BFB` |
| `unexpected-evidence-artifact` | `UNEXPECTED_EVIDENCE_ARTIFACT` | `PUBLISH_INVENTORY` | `DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16` | 959 / `2FA71933ED6BD934A431FDABA34EA15E28CA046B6F3D5D3C6AD96F773A5A49F5` |

The other 40 roots contain complete narrow
`mrie.ir_s1_boundary_tool_rehearsal.v8` / `PASS_SYNTHETIC` terminals. Thirty-
six terminal roots contain rehearsal-output manifests. The four parent-loss
fixtures intentionally omit the coordinator-owned output manifest, and all
eight expected-failure roots also omit an output manifest. There are zero
incomplete Candidate 68 roots and zero roots containing both final-record
types. A narrow terminal proves only that scenario's contained disposition;
40 such terminals do not make the candidate successful.

All 48 request payloads and all final records remain limited to
`REHEARSE_TOOL / PROJECT_LOCAL_FAKE / SYNTHETIC_ORCHESTRATION_ONLY`. Forty-
seven governing-identity records use exact manifest SHA-256
`CDFA3FD4E790667C4403CA109BAD35C8DF889803BF16A6AEB153B5772B56F844`;
the identity-mismatch fixture intentionally uses an all-zero digest. No record
grants network, probe, firewall, host mutation, elevation, or source authority.

All 48 cleanup attestations report zero active processes, closed coordinator
preinventory writes, and no synthetic destination. All 48 process-temp
attestations report zero active processes and no process-temp residue. Safe
non-following traversal found zero nested directories, reparse entries,
top-level loose boundary files, or `.pending` paths in the Candidate 68
aggregate.

## Reconciled findings

### P2 — timeout-containment mutant was syntactically invalid

The failed case `broker_timeout_containment_guard_weakened` is defined at
`tests/test_ir_s1_synthetic_gate.py:11517`. It removes only the final
`"MONITOR_OVERRUN_TERMINAL_ACCEPTED"` array member from the exact second
timeout guard. The preceding `"MONITOR_OVERRUN_COMMITTED",` member retains
its comma immediately before the closing parenthesis. The mutated PowerShell
is therefore syntactically invalid instead of being the intended parse-valid
semantic weakening.

The harness returned the expected generic contract-failure code 17 and empty
stdout, but stderr contained `IR-S1 exact entry path does not parse cleanly`
rather than `monitor-overrun lifecycle cannot prevent timeout overwrite or
exact terminal acceptance`. The assertion at
`tests/test_ir_s1_synthetic_gate.py:12082` therefore failed. This is a safe-
failing behavioral fixture/oracle defect, not evidence of a production P1.

### P2 — Doctor exact-source oracle retained Candidate 67-era wording

The assertion beginning at `tests/test_ir_s1_synthetic_gate.py:14036` still
expects Doctor text beginning `normalized template with fixed Candidate 66,
Candidate 65, and Candidate 64`. The exact Candidate 68 Doctor source at
`src/mrie/doctor.py:1717` correctly begins `normalized template with fixed
Candidate 67, Candidate 66, Candidate 65, and Candidate 64` and consolidates
several later anchor phrases after admitting Candidate 67's outcome.

All three stale asserted fragments are absent and their Candidate 68
equivalents are present. The first stale assertion stopped the selector; the
next two adjacent assertions are latent failures. This is a stale static-test
oracle, not a Doctor implementation failure.

These two P2 classes account for the two failed selectors. No surviving
evidence identifies a production P1, and no P3 finding is established. The 40
expected terminals and eight expected containment failures are positive
narrow evidence, but they do not override the failed mandatory focused gate.
Every downstream gate stage remains `DATA_INSUFFICIENT`.

## Preserved evidence totals

All fifteen earlier aggregates remain exact and unchanged at 682 roots,
13,559 files, and 48,319,192 evidence bytes. Candidate 68 is the sixteenth
distinct aggregate:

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
| **Total** | **730** | **14,919** | **53,227,262** | — | — |

None is a complete successful ordinary rehearsal proof. Candidates 61 and 63
were never executed and have no runtime aggregates.

## Post-attempt identity, residue, and process reconciliation

At the first post-stop read-only audit, before the terminal governance edit,
all nine accepted Candidate 68 files remained byte-for-byte exact, the
accepted compact manifest reconstructed exactly, and Git was clean on branch
`main` at authorization commit
`caa0efe97b81d84391bcbe291dce80e29a49c6ff`, parent
`48e2df18e816dd656e26a90606fda3c3c0dc404e`, and tree
`6a1288c6f97e6552ada54550aa5a02db348dd88c`. The authorized phase document
remained 236,567 bytes at SHA-256
`9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA`
and normalized exactly to the frozen template. All fifteen prior aggregates
independently rehashed exactly. The sole lifecycle substitution now produces
the frozen 236,549-byte terminal phase document at SHA-256
`9334D72F5138D0F9A9096A90F462B811476CBF41549156101E84387452E3BCC5`.

Every Candidate 68 root has exactly one final failure or terminal record. The
48 cleanup and process-temp attestations provide scenario-local evidence of
zero active processes and no synthetic destination or process-temp residue.
A separate read-only, non-elevated host-process audit at
`2026-10-11T17:25:37.4546223-04:00` found zero surviving Candidate 68
coordinator, broker, or synthetic-child processes.

Safe non-following traversal found zero reparse entries, zero `.pending`
paths, zero loose boundary files, zero Candidate 68 subdirectories, zero root
`.mrie-ir-s1-focused-*` files, no `.mrie-coverage-check.json`, and no root
`.pending` path. The boundary contains exactly 730 ordinary state-root
directories and no top-level file. Governed in-root fake-policy evidence
remains only where a terminal or failure contract requires it; it is not loose
residue.

The focused pytest run updated its ordinary local cache and source/test
bytecode. `.pytest_cache/v/cache/lastfailed` is 3,238 bytes at SHA-256
`BF9E0CC299BD62D290E1AB337934247EE6B3E2B5C664D90DC5C80D090F325C0C`.
`.pytest_cache/v/cache/nodeids` is 291,078 bytes at SHA-256
`340F37E23F257170A12A9E7C683BD81B1154D35CDC37ADC252DBD8A67C71DB36`.
The three updated bytecode files are:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/mrie/__pycache__/doctor.cpython-312.pyc` | 97,578 | `68D68D619501B936050F10729B5DB629D83E71EE0CB3BEEE004168B4834DEBA0` |
| `tests/__pycache__/test_ir_s1_boundary_adversarial.cpython-312-pytest-9.1.1.pyc` | 1,289,705 | `3AFD9D26EF5C5EA52B6B47501FB45FD395A0E27A713B607600D9ADF9FFC51FAF` |
| `tests/__pycache__/test_ir_s1_synthetic_gate.cpython-312-pytest-9.1.1.pyc` | 1,150,654 | `9672D191CE9FF12907F155DFAE5B2731D61D844A85C7F133254BD0B73E3B5EAD` |

These are expected test-run residue, not candidate evidence. The full coverage
stage never started. The pre-existing root `.coverage` remains 1,277,952 bytes
at SHA-256
`45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`.
The dependency lock remains exact, and no dependency or environment change
was requested or performed.

No write under `data` was detected: the latest in-root data-file timestamp
remains `2026-09-08T21:10:19.6722115-04:00`, before this attempt. The warehouse
was not freshly byte-hashed after the run, so no stronger post-run warehouse
identity claim is made.

No project source, candidate, dependency, lock, governance, raw, private,
warehouse, or prior-evidence byte was intentionally modified by the execution.
Only ordinary synthetic evidence, pytest cache, and bytecode were created or
updated before this governance record.

## Terminal disposition and correction boundary

Candidate 68 is permanently:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.

Initial security and dependency success, 40 narrow terminals, and eight
expected containment failures do not satisfy the mandatory complete gate.
Candidate 68 has no runtime approval and no executable authority. No retry,
workaround, alternate command, direct entry, selector-only run, diagnostic
invocation, or reconstruction of missing terminal output is authorized.

Any correction is a distinct future Candidate 69 or later bounded offline
action. It must preserve all sixteen aggregate identities; correct and bind
the two frozen test/oracle failures without changing unrelated production
semantics; receive a new exact candidate freeze and fresh independent exact-
byte review; and require new explicit acceptance plus a separately committed
one-attempt execution decision before any runtime action.

No network/source contact, live raw/private access, `M:` access, dependency or
environment change, elevation, real host-security action, later-checkpoint
action, brokerage action, recommendation, order, or trade occurred. No Tier 1
authority was created or consumed. `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases
6–11 remain unauthorized.
