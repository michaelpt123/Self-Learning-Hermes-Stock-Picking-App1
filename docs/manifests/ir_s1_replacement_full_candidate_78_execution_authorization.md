# IR-S1 Replacement Full Candidate 78 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-16`
**Governance recording timestamp:** `2026-10-16T17:53:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 78 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `84bf33b003d2f45998102ed5e01fc5340fc14cf1`
**Accepted candidate parent:** `8984245b6e47c431634faf5881617ea97487c4db`
**Accepted candidate tree:** `19de12032e317292638b80b7342031c2948260c0`
**Acceptance commit:** `0248f1daad628e6ce6d7b08e4d52a2ce975f43c8`
**Acceptance-commit tree:** `cb5fea2dde9852ddcbce7300835df806f336cd49`
**Acceptance record:** 12,230 bytes / SHA-256 `1FFE79020D8230D2CE3D3BB9F5220AD33E901B5BEB22DB052303DEE411480EF0`
**Accepted static-freeze record:** 15,682 bytes / SHA-256 `68C98F7B1345102CC7B097556A629109C895FC407838253E1066304B93758505`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`
**Accepted normalized phase template:** 262,170 bytes / SHA-256 `F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153`
**Accepted phase document:** 262,262 bytes / SHA-256 `4B16ABC389F618720C615EDA18B90E7C9A9D73203D7809730BBB87DC496BB5E2`
**Authorized phase document:** 262,284 bytes / SHA-256 `91544D66BCDBF90A9948E170E753523E8F5F9BD90CA8DC63074B61E42D30261D`
**Pre-authorization project memory:** 364,528 bytes / SHA-256 `A8F519FC4708461E9B1D07389E92C92EE6CD9E2B483C82796A5565AF98A097F4`
**Pre-authorization timeline prefix:** 765,966 bytes / SHA-256 `61102D1E2E1D083C87EF2F4E3DCFA47917F081A35C1218D6DF1CF79771AB466C`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Acceptance-record reconciliation:** `ROOT_STATIC_VERIFICATION_ONLY / NO_SEPARATE_INDEPENDENT_VERDICT`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 78's exact static approval, acceptance, clean acceptance
commit, and root static acceptance-record reconciliation, the assistant's
preceding reply intentionally stopped without presenting execution. The next
user reply `continue` was therefore correctly treated as non-authorizing. The
assistant then presented exactly one bounded Tier 2/3 action: record the
authorization, perform one exact offline execution, preserve its terminal
outcome, commit both governance transitions, and report how much closer the
project is to Phase 3 completion. The exact command, candidate and acceptance
identities, authorization and outcome scopes, clean preflight, one-attempt
semantics, terminal states, material effects, and exclusions were stated.

The user then stated exactly:

> continue and let me know how much closer we are to completing phase 3

Under Operating Model Rule 8, the operative `continue` in that unambiguous
context separately authorizes only one bounded offline execution of the exact
Candidate 78 bytes identified above and the required project-local governance
records around that attempt. The additional reporting request does not expand
runtime scope. This decision authorizes no working-tree variant, prior
candidate, substitute implementation, repair, retry after actual start, or
Tier 1 contact.

The authorized command may begin only after this record, the corresponding
current-phase and project-memory updates, and the append-only timeline entry
are committed together. That documentation-only authorization commit must be
clean `HEAD` on `main`, and every preflight below must pass, before execution
starts. No test, project script, gate, Doctor command, entry path, harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle, or
compiler may run while this authorization is being recorded.

## Exact authorized identities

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

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, no insignificant whitespace,
and no trailing newline to exactly 1,176 UTF-8 bytes at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

The exact invocation helper remains 8,651 bytes at SHA-256
`345E7FE37BAE47046C0B4F006074747A3A653F4A33B94FCF6F5036E0F0597FA8`.
The exact selected-test source including its terminal LF remains 15,569 bytes
at SHA-256
`CAD86E5F93893268B80D78B01D47747A3FCB2B595361690D4CEF2FA91D5B759F`.

## Earlier-candidate and preserved-evidence boundary

Every earlier rejected candidate remains prohibited from execution, and every
earlier failed candidate remains retired and must not be rerun. Candidate 77
remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`; its exact terminal cause remains unverified. Candidate
76 remains permanently retired under its immutable failed-execution outcome.
This authorization does not reopen, transfer, retry, diagnose, substitute, or
alter either disposition.

Candidate 78 may read and retain only these twenty exact disjoint aggregates
under `reports/ir-s1-boundary`:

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

Candidate 76's aggregate contains 40 valid narrow terminals, eight expected
containment failures, and zero incomplete roots; 36 terminal roots contain
output manifests and four intentional parent-loss roots do not. Candidate 78
may not delete, rewrite, move, merge, reinterpret, or accept variance in any
aggregate. None is promoted to complete synthetic proof.

## Known launcher limitation

The accepted focused-selector attempt exited 103 before pytest started, with
empty stdout and exact 85-byte stderr at SHA-256
`84863B699C566106F462243CCEC54677D908FF1173B142BF759A0F3C3A63844B`.
That observation is a verification limitation, not Candidate 78 runtime proof.
The exact command below may therefore fail during initial security. This
authorization permits no environment repair, alternate interpreter,
dependency change, preparatory test, or substitute invocation. Candidate 78's
diagnostic hardening must preserve the actual terminal evidence if that path
fails.

## One exact permitted command

The only permitted runtime command is this exact invocation from
`C:\Projects\Market Rotation Intelligence Engine`:

```powershell
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\scripts\check.ps1 -IrS1OfflineVerification
```

No argument, switch, environment override, redirection, pipeline, preparatory
test, standalone security check, Doctor command, direct candidate entry,
contract harness, or alternate invocation may be added or substituted. The
command may use only the deterministic project-local fake firewall, policy,
service, and profile backend and harmless synthetic-child lifecycle frozen in
Candidate 78. A non-elevated project-local Node child-process dispatcher may
launch and observe this exact child command without changing its arguments or
environment because the ordinary PowerShell sandbox runner is known to fail
before child creation with `CreateProcessAsUserW error 5`.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is clean `HEAD`
   on `main`, with no staged, unstaged, or untracked change;
3. there is no Git remote, submodule, or second worktree;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 262,284-byte phase
   document at SHA-256
   `91544D66BCDBF90A9948E170E753523E8F5F9BD90CA8DC63074B61E42D30261D`
   and normalizes to the 262,170-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 78 state roots, and reparse entries are absent;
7. `reports/ir-s1-boundary` contains all twenty exact preserved aggregates as
   exactly 922 admitted roots, 20,363 files, and 72,865,298 bytes, with no
   variance;
8. `requirements.lock` remains exactly 133,394 bytes at SHA-256
   `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
   and the project-local `.venv` remains unchanged at 13,809 files,
   406,412,876 bytes, inventory SHA-256
   `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`,
   and zero reparse entries;
9. the documented pre-existing root `.coverage` artifact remains 1,277,952
   bytes at SHA-256
   `45F18B1725F3B1E351AD9929C53ADE0B591AC787CF25051772DAB9D22E4198C1`;
10. no excluded or unclear action is required to proceed.

Any failed or ambiguous preflight condition stops before execution. No
candidate file, preserved failure artifact, dependency, environment component,
or documented residue may be repaired, edited, substituted, removed, or
repinned under this authority.

## One-attempt and consumption semantics

This is a bounded Tier 2/3 offline authorization, not a Tier 1 action. It
creates and consumes no Tier 1 authority.

Candidate 78 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 78 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, environment
repair, or diagnostic execution of Candidate 78 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 78 runtime evidence. Only in that narrow
case may the identical command be launched through the approved non-elevated
Node dispatcher after the same preflight passes again. Elevation and UAC remain
prohibited.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 69-selector focused gate with exactly 69 passes and no
  skip, xfail, xpass, or deselection;
- passed post-focused security, full offline pytest and unchanged 90-percent
  statement and branch coverage floors, Ruff, format, strict mypy, module and
  console Doctor and warehouse checks, and final security;
- produced project-local Candidate 78 evidence under `reports/ir-s1-boundary`
  with `PASS_SYNTHETIC`, `REHEARSE_TOOL`, and `PROJECT_LOCAL_FAKE` while all
  twenty preserved aggregates remained exact;
- recorded host-boundary and source authority as `NOT_GRANTED` with both
  consumed flags false; and
- proved bounded child termination, fake-backend disposition, cleanup, and
  complete evidence-inventory integrity without network or host mutation.

The attempt stops on any nonzero exit, thrown gate failure, incomplete output,
unexpected candidate or Git mutation, authority or backend mismatch, missing
`PASS_SYNTHETIC`, surviving governed child, cleanup uncertainty, unexpected
evidence, preserved-evidence variance, or invalid inventory. No rerun may
reconstruct missing output or evidence.

## Explicit exclusions

This authorization grants no Tier 1, live, external, or real-host-security
authority. It does not authorize network or source contact; DNS, socket, HTTP,
or connectivity probing; Yahoo or another provider; purchases, accounts,
credentials, or a second vintage; live `data/raw` or `data/private` access;
`M:` or any outside-root path; dependency or environment changes; elevation or
UAC; real NetSecurity, firewall, filter, BFE, service, profile, or policy-store
access; real-gate or IR-R1 launcher activation; any separate host-wide process
or outside-root incident-path query; ACL, owner, SACL, registry, scheduled-task,
startup, persistent process-security, or other host mutation; disk, partition,
volume, drive-letter, VHDX, or mount action; raw-evidence deletion, rewrite,
marker removal, migration, cutover, or quarantine; a successor candidate;
IR-R1 authority or freeze artifacts; Checkpoint 3C; `IR-A1`; Phases 6–11;
brokerage connectivity; recommendations; orders; or trades.

The frozen project-local synthetic-child lifecycle is permitted only within
the exact command. If an excluded or unclear action would be required, the
attempt must stop. No offline result authorizes a real firewall boundary, live
retrieval, outside-root follow-up, or other Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
dispatch and observed child-start evidence, exit code, elapsed time, complete
stdout and stderr identities, all emitted evidence identities, candidate and
Git post-state, dependency and environment state, cleanup evidence, and every
deviation or uncertainty in
`docs/manifests/ir_s1_replacement_full_candidate_78_execution_outcome.md`.

If the exact command exits nonzero or otherwise fails after actual start,
Candidate 78 becomes `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. The frozen terminal
phase is exactly 262,266 bytes at SHA-256
`159C75AB288B6D8CFB976CCD25080ED88EADE51391AB65AC6BA98C261FC5E36C`.
Record and commit that terminal outcome without retrying or beginning a
success review.

If the exact command exits zero with complete evidence, Candidate 78 becomes
`EXECUTION_SUCCEEDED / RUNTIME_PROOF_PENDING_FRESH_INDEPENDENT_REVIEW /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NOT_EXECUTABLE /
NO_TIER_1_AUTHORITY`. The frozen post-success phase is exactly 262,267 bytes at
SHA-256
`728EE28FC35172A73A5C537800CCE8224EC5FC6F95ADFE512F8E13E5747BE3FD`.
Record and commit that terminal outcome, then stop before fresh independent
read-only exact-byte review or runtime acceptance. Success does not close
IR-S1 and creates no later-step or Tier 1 authority.

The outcome-recording scope is exactly four governance paths:

1. update `docs/CURRENT_PHASE.md` only through the sole lifecycle line;
2. update `docs/PROJECT_MEMORY.md`;
3. create
   `docs/manifests/ir_s1_replacement_full_candidate_78_execution_outcome.md`;
4. append only to `docs/timeline/PROJECT_TIMELINE.md`.

No candidate file may change while the terminal result is recorded. The
outcome commit must be clean before this action stops.
