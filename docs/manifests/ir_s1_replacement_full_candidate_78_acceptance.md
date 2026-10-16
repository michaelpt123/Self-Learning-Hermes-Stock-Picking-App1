# IR-S1 Replacement Full Candidate 78 — User Acceptance Without Execution Authority

**User decision date:** `2026-10-16`
**Governance recording timestamp:** `2026-10-16T17:19:39-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 78 — Unexecuted Static Freeze`
**Accepted candidate commit:** `84bf33b003d2f45998102ed5e01fc5340fc14cf1`
**Accepted candidate parent:** `8984245b6e47c431634faf5881617ea97487c4db`
**Accepted candidate tree:** `19de12032e317292638b80b7342031c2948260c0`
**Accepted ordered manifest:** 1,176 bytes / SHA-256 `C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`
**Accepted static-freeze record:** 15,682 bytes / SHA-256 `68C98F7B1345102CC7B097556A629109C895FC407838253E1066304B93758505`
**Accepted normalized phase template:** 262,170 bytes / SHA-256 `F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153`
**Pre-acceptance pending phase:** 262,238 bytes / SHA-256 `1FF7B54071C4718E468A5E2764D3CAA2C4BD726DE81AA866673ECEFA99BC77CE`
**Accepted phase:** 262,262 bytes / SHA-256 `4B16ABC389F618720C615EDA18B90E7C9A9D73203D7809730BBB87DC496BB5E2`
**Fresh review completed:** `2026-10-16`, before the user decision below
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Fresh independent exact-byte review

Three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte review tracks
plus root reconciliation returned:

`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

The transport track independently reviewed the 8,651-byte
`Invoke-PythonInvocationEnvelope` helper at SHA-256
`345E7FE37BAE47046C0B4F006074747A3A653F4A33B94FCF6F5036E0F0597FA8`
and the 15,569-byte selected-test source including its terminal LF at SHA-256
`CAD86E5F93893268B80D78B01D47747A3FCB2B595361690D4CEF2FA91D5B759F`.
It confirmed deterministic 65,536-byte confirmed writes; distinct write,
flush, and close failures; best-effort stdin closure; transport-failure-only
bounded wait, kill, reap, and stream drainage; retained secondary exceptions;
Base64-safe output and exception evidence; and the unchanged ordinary
`ExitCode / StandardOutput / StandardError` return contract. The existing
selected regression alone contains the production-scale and deliberate early-
reader-close cases; no top-level test was added or renamed.

The lifecycle track independently reconstructed the exact 262,170-byte
normalized phase template at SHA-256
`F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153`,
all seven complete-document lifecycle substitutions, the exact 1,558-byte
seven-key lifecycle map at SHA-256
`0772DB8F71A2E9CA9BCBC04E612472654D593F82A17B99624BE055FE295E4925`,
and the exact ordered 48-key / 63,295-byte semantic map at SHA-256
`A51A9A5CCA6A3F27803AF0C3D4B973BD9F9C60566F675AB183E23FB471230B14`.
Every state preserves exactly five Candidate 78 semantic lines, one Candidate
77 authorization-history anchor, one Candidate 77 execution-outcome anchor,
all predecessor anchors exactly once, one active token, and no forbidden
dynamic label.

The governance track independently verified clean `main` at exact commit
`84bf33b003d2f45998102ed5e01fc5340fc14cf1`, sole parent
`8984245b6e47c431634faf5881617ea97487c4db`, and tree
`19de12032e317292638b80b7342031c2948260c0`; the exact nine-path evidence-
commit scope; ordinary `100644` blobs equal to worktree bytes; clean Git
whitespace; the exact static-freeze record; the pre-acceptance project-memory
identity; and the append-only timeline prefix. The first four candidate files
remain byte-identical to Candidate 77.

Root reconciliation independently reproduced the exact nine-file compact
manifest as 1,176 UTF-8 bytes at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`,
all seven phase substitutions, both compact maps, every candidate worktree-to-
blob equality, and the clean checkout. The complete pre-acceptance
`docs/PROJECT_MEMORY.md` was exactly 362,086 bytes at SHA-256
`62530DE1EB315B346DC06FD4AF7B59487C2BC3238649B4D24F269CE9DAA2EF32`.
The complete pre-acceptance timeline prefix was exactly 761,523 bytes at
SHA-256
`0C59CF093B5F00FECFC28B8F3D7F5530A302F1E9BBA179E9D9A5A96379F94C26`.

No Candidate 78 behavior ran during review. No test, gate, Doctor, project
script, entry path, coordinator, broker, fake backend, synthetic child,
rehearsal lifecycle, compiler, network/source access, protected-data access,
`M:` access, dependency or environment change, elevation, real host-security
surface, host-process or outside-root query, irreversible action, or Tier 1
action ran.

## Verification limitation preserved

The one authorized focused-selector attempt remains
`ATTEMPTED / PROJECT_VENV_LAUNCHER_EXIT_103 / PYTEST_NOT_STARTED /
SELECTOR_NOT_EXECUTED / DATA_INSUFFICIENT_FOR_RUNTIME_BEHAVIOR`. The launcher
exited 103 after 26 milliseconds with empty stdout and exact 85-byte stderr at
SHA-256
`84863B699C566106F462243CCEC54677D908FF1173B142BF759A0F3C3A63844B`.
The ordinary sandbox runner separately failed before command start with
`CreateProcessAsUserW error 5`. No alternate interpreter, environment repair,
dependency change, retry, or outside-root inspection occurred. No test passed
or failed, and acceptance creates no Candidate 78 runtime proof.

Candidate 77's immutable result remains
`RUNTIME_FAILURE_OBSERVED / ROOT_CAUSE_NOT_VERIFIED /
NO_CONFIRMED_P1_P2_P3_ASSIGNMENT / DOWNSTREAM_DATA_INSUFFICIENT`. Candidate 78
acceptance does not reinterpret that result or establish why Candidate 77's
child ended.

## User decision

The assistant first explained that the user's earlier `continue` could not
retroactively authorize acceptance because the immediately preceding message
had reported the review verdict without presenting an acceptance action. The
assistant then presented exactly one bounded action: reversible Tier 3
recording and committing of Candidate 78 acceptance without execution
authority. It named the exact accepted commit, parent, tree, ordered-manifest
identity, four-file governance scope, sole lifecycle-line effect, material
effect, and all test, Doctor, project-script, candidate-behavior, network,
protected-data, outside-root, dependency, elevation, host-security,
irreversible, and Tier 1 exclusions. It explicitly required work to stop after
one documentation commit before any separate execution decision.

The user then stated exactly:

> continue

Under Rule 8 of `docs/OPERATING_MODEL.md`, that unambiguous context-bound
continuation explicitly accepts only exact Candidate 78 commit
`84bf33b003d2f45998102ed5e01fc5340fc14cf1` and the exact 1,176-byte ordered
manifest at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.
It authorizes only these four governance-recording paths:

1. update `docs/CURRENT_PHASE.md`;
2. update `docs/PROJECT_MEMORY.md`;
3. create
   `docs/manifests/ir_s1_replacement_full_candidate_78_acceptance.md`; and
4. append only to `docs/timeline/PROJECT_TIMELINE.md`.

It does not authorize Candidate 78 execution. A separate exact execution
action must be presented, a new user decision must authorize it, and a
distinct execution-authorization record must be committed before any exact
offline command may start.

This reply is context-bound to the one acceptance action immediately
presented. It creates no standing, reusable, retroactive, retry, workaround,
substitution, successor-candidate, or later-step authority. Candidate
acceptance and execution remain separate.

The accepted candidate bytes may not be edited or substituted. Any candidate-
byte change invalidates this acceptance target and requires a new freeze,
fresh independent exact-byte static review, and new explicit acceptance.

## Exact accepted identities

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

The exact identities and ordered digest were revalidated against the clean
accepted candidate commit during the completed independent review. This
governance record modifies none of the nine accepted candidate files. The sole
governed lifecycle substitution in `docs/CURRENT_PHASE.md` normalizes exactly
to the accepted phase template. The accepted canonical phase document is
exactly 262,262 bytes at SHA-256
`4B16ABC389F618720C615EDA18B90E7C9A9D73203D7809730BBB87DC496BB5E2`.

## Controlling no-execution boundary

At this acceptance milestone Candidate 78 remains `UNEXECUTED /
EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY /
NO_TIER_1_AUTHORITY`. A distinct execution authorization must be recorded and
committed before any command may start. Acceptance alone does not run or prove
Candidate 78 and creates no runtime approval or successful synthetic proof.

Candidate 77 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN /
ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its immutable
16,844-byte outcome record remains at SHA-256
`DF6EEF226D507F5E0781A74C8F95286797E8F90364B53054927B12306C7836CC`,
and its terminal cause remains unverified. Candidate 76 remains independently
retired under its immutable 25,053-byte outcome record at SHA-256
`C5A2BA3DDB4B30579DCF3C40851D8242733F731C37D9580EF23C66EA82593A30`.
Candidate 78 acceptance does not revive or reuse either predecessor's
authority.

All twenty aggregates remain immutable, disjoint historical evidence only at
922 roots / 20,363 files / 72,865,298 bytes. Acceptance does not delete,
rewrite, move, merge, reinterpret, or convert them into Candidate 78 runtime
proof, authority, or IR-S1 closure.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, or real-host-security
authority. It does not authorize any test, gate, Doctor, project script, entry
path, harness, coordinator, broker, child, Candidate 78 behavior, predecessor
diagnostic invocation, compiler, or embedded compilation. It does not
authorize network/source contact; DNS, socket, HTTP, or connectivity probing;
Yahoo or another provider; purchases, accounts, credentials, or a second
vintage; live `data/raw` or `data/private` access; any `M:` read, write, or
query; any outside-root access; external evidence copying; dependency or
environment changes; elevation or UAC; real NetSecurity, firewall, filter,
BFE, service, profile, or policy-store access; ACL, owner, SACL, process,
service, registry, startup, scheduled-task, persistent process-security, or
other host mutation; disk, partition, volume, drive-letter, VHDX, or mount
action; raw-evidence deletion, rewrite, marker removal, migration, cutover, or
quarantine; a successor candidate; IR-R1 authority or freeze artifacts;
Checkpoint 3C; `IR-A1`; Phases 6–11; brokerage connectivity;
recommendations; orders; or trades.

Candidate 78 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or checkpoint closure. No Tier 1 authority was
created or consumed.
