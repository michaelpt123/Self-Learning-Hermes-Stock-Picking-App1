# IR-S1 Replacement Full Candidate 77 — Bounded Offline Execution Authorization

**User decision date:** `2026-10-16`
**Governance recording timestamp:** `2026-10-16T07:43:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Authorized candidate:** `IR-S1 Replacement Full Candidate 77 — Exact Accepted Static Candidate`
**Accepted candidate commit:** `c2780397c1b787cba8149881418bddcd9d23f748`
**Accepted candidate parent:** `c93043c12a2e254d3c68bf3f7511fbc897eaf262`
**Accepted candidate tree:** `41337fc60083073b29d8b47b92da8a97c5babb39`
**Acceptance commit:** `d217c25bace35135a40a83325610d36e58db1b09`
**Acceptance-commit tree:** `2536814422ab47d45a1234bf6b947d35914afde6`
**Acceptance record:** 11,076 bytes / SHA-256 `DF0DEB53983FF709871715F08B47969DD0BCF623DDC17D5AF5D71313E55BCF92`
**Accepted static-freeze record:** 21,693 bytes / SHA-256 `B2965ED07CA4169B09C72011F4466B8D24307D4F732EC70699E498533D69C575`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `7075D4C18E372A12502F4EAEA9671193D602669BABA23F6D09362923ABB60B56`
**Accepted normalized phase template:** 258,754 bytes / SHA-256 `0F70B0486908A2922F900EF21FE621BF049D1B3126EABDBE4CAC51D414A0CE16`
**Accepted phase document:** 258,846 bytes / SHA-256 `914B1A4B296B34DB9EB2EA2CD1AFC6F7A5303B705EEB214714C3AA694A081EF6`
**Authorized phase document:** 258,868 bytes / SHA-256 `C6C1EE16F9B3AEE6D19AE37F632E28BE10DEA7AD583FA11FD26C2465D67598B1`
**Pre-authorization project memory:** 347,694 bytes / SHA-256 `C5B5624C9AAE98AFDE29561BE3EA3762A61E0CC9EA45B045B748AC4387DEE951`
**Pre-authorization timeline prefix:** 747,796 bytes / SHA-256 `0472CE13029069ADB10A1E90A6584E90121FF6F58D7CDD15CE5CA4F0D180488C`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Acceptance-record review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_AUTHORIZED_FOR_ONE_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED / EXECUTABLE_ONCE / TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`
**Authority consumption:** `NO_TIER_1_AUTHORITY_CREATED / NO_TIER_1_AUTHORITY_CONSUMED`

## User decision and exact binding

After Candidate 77's exact static approval, acceptance, clean acceptance
commit, and independent acceptance-record reconciliation, the assistant
presented exactly one bounded Tier 2/3 action: record the authorization,
perform one exact offline execution, and preserve its terminal outcome. The
exact command, accepted candidate and acceptance commit, frozen manifest,
four-file authorization-recording scope, clean preflight, one-attempt
consumption semantics, terminal-result recording, material effects, and
exclusions were stated. Because the immediately earlier `continue` followed no
presented action, the assistant correctly treated it as non-authorizing and
then presented the exact action above. The user then stated exactly:

> continue

Under Operating Model Rule 8, that immediate context separately authorizes
only one bounded offline execution of the exact Candidate 77 bytes identified
above and the required project-local governance records around that attempt.
It does not authorize a working-tree variant, a prior candidate, a substitute
implementation, a retry, or any Tier 1 contact.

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
| `scripts/security_check.ps1` | 612,063 | `79633464AFB92284C42DB26DB0CBB68D1CE7CEDE6B36136AC63408426DE6865D` |
| `src/mrie/doctor.py` | 108,870 | `114E348A58E3F397B746EA1982177B28EAE03892AC1006ED55FC89A9E2657893` |
| `tests/test_cli.py` | 12,896 | `2E446BBA936072D75EEEF51A71D77CD55BAEBC6B9FE76B5E0A7F07F801C94D56` |
| `tests/test_doctor.py` | 62,507 | `7D7A85CFDC4B729A797E6227EEBEAB9B026998B443317B665AAE7D589822C14C` |
| `tests/test_ir_s1_synthetic_gate.py` | 762,455 | `85995D38DD3F12E144AACB5580E3735E2A336DC4111AB76CD13B7BF70E2B4F3F` |

The compact JSON manifest must reconstruct in this displayed order with keys
`path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline to exactly 1,176 UTF-8 bytes at SHA-256
`7075D4C18E372A12502F4EAEA9671193D602669BABA23F6D09362923ABB60B56`.
Any candidate-byte change invalidates this authority and requires a new freeze,
fresh independent exact-byte review, new acceptance, and new authorization.

## Earlier-candidate and preserved-evidence boundary

Every earlier rejected candidate remains prohibited from execution, and every
earlier failed candidate remains retired and must not be rerun. This
authorization does not reopen, transfer, retry, diagnose, substitute, or alter
any earlier disposition. Candidate 76 remains permanently
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`.

Candidate 77 may read and retain only these twenty exact disjoint aggregates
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
output manifests and four intentional parent-loss roots do not. Candidate 77
may not delete, rewrite, move, merge, reinterpret, or accept variance in any
aggregate. None is promoted to complete synthetic proof.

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
service, and profile backend and the harmless synthetic-child lifecycle frozen
in Candidate 77.

## Mandatory preflight and stop-before-start conditions

Immediately before the command starts, all of the following must be true:

1. the resolved working directory is exactly the authorized project root;
2. the documentation-only commit containing this authorization is clean `HEAD`
   on `main`, with no staged, unstaged, or untracked change;
3. there is no Git remote, submodule, or second worktree;
4. all nine file identities and the ordered-manifest identity above reconcile;
5. the exact authorized lifecycle line produces the frozen 258,868-byte phase
   document at SHA-256
   `C6C1EE16F9B3AEE6D19AE37F632E28BE10DEA7AD583FA11FD26C2465D67598B1`
   and normalizes to the 258,754-byte phase template and exact digest above;
6. `.mrie-coverage-check.json`, `.mrie-ir-s1-focused-*`, `.pending`, loose
   boundary residue, Candidate 77 state roots, and reparse entries are absent;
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

Candidate 77 receives one exact runtime attempt. Once Windows PowerShell or
project code begins the accepted command, every terminal result closes that
attempt. A failure must be preserved accurately; Candidate 77 then becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN`. No retry, workaround, alternate command, or diagnostic
execution of Candidate 77 is permitted.

A tool runner's failure to create the PowerShell process before PowerShell or
project code starts is not Candidate 77 runtime evidence. Only in that narrow
case may the identical command be launched through an approved non-elevated
runner after the same preflight passes again. Elevation and UAC remain
prohibited.

## Required success evidence and runtime stops

A successful attempt must exit zero and preserve evidence that the exact
command:

- passed the frozen 69-selector focused gate with exactly 69 passes and no
  skip, xfail, xpass, or deselection;
- passed post-focused security, full offline pytest and unchanged 90-percent
  statement and branch coverage floors, Ruff, format, strict mypy, module and
  console Doctor and warehouse checks, and final security;
- produced project-local Candidate 77 evidence under `reports/ir-s1-boundary`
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
marker removal, migration, cutover, or quarantine; Candidate 78; IR-R1
authority or freeze artifacts; Checkpoint 3C; `IR-A1`; Phases 6–11; brokerage
connectivity; recommendations; orders; or trades.

The frozen project-local synthetic-child lifecycle is permitted only within
the exact command. If an excluded or unclear action would be required, the
attempt must stop. No offline result authorizes a real firewall boundary, live
retrieval, outside-root follow-up, or other Tier 1 action.

## Post-execution record and review boundary

After the attempt, preserve the exact command, authorization-commit identity,
dispatch and start evidence without overstating dispatch as observed child
start, exit code, elapsed time, all emitted evidence identities, candidate and
Git post-state, dependency and environment state, cleanup evidence, and every
deviation or uncertainty in
`docs/manifests/ir_s1_replacement_full_candidate_77_execution_outcome.md`.

If the exact command exits nonzero or otherwise fails, Candidate 77 becomes
`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`. The frozen terminal phase is exactly 258,850 bytes at
SHA-256
`DFD181FFE781237534D8DB9A1DC725E00DDC2344DF0A7BEA9FB3D2BBEA7A01F1`.
Record and commit that terminal outcome without retrying or beginning a
success review.

If the exact command exits zero with complete evidence, Candidate 77 becomes
`EXECUTION_SUCCEEDED / RUNTIME_PROOF_PENDING_FRESH_INDEPENDENT_REVIEW /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NOT_EXECUTABLE /
NO_TIER_1_AUTHORITY`. The frozen post-success phase is exactly 258,851 bytes at
SHA-256
`1077C28A97846B58C274711EF2989264E62337A6C7EA797376311FE136CBD3D8`.
Record and commit that terminal outcome, then stop before fresh independent
read-only exact-byte review or any runtime acceptance decision. Success does
not close IR-S1 and creates no later-step or Tier 1 authority.
