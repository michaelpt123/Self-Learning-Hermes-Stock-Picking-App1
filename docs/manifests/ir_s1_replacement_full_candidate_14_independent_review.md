# IR-S1 Replacement Full Candidate 14 — Independent Static Review

**Review date:** `2026-09-22`
**Latest independent-review completion:** `2026-09-22T08:44:00-04:00`
**Root closing verification:** `2026-09-22T08:52:48-04:00`
**Governance recording timestamp:** `2026-09-22T08:44:02-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `24d722b9e0d5450ff0b1640f9bcbf3a584afc21c`
**Reviewed parent:** `25095dc669cbea074c159cb7ba153204593f140b`
**Reviewed tree:** `8c637054586f62028437323de0274a9dca03aed1`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and closing re-hash
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `43E34D878637449FF6D18C970A4BBA772BF344DFB2B833337CCF70B7F6E48B4F` |
| `scripts/check.ps1` | 19,867 | `C16F0BA92109DAC52BA988CB11319B4BB977CA31579C26CB7E61C1174F63DC59` |
| `scripts/security_check.ps1` | 222,278 | `59B1F583ADD548C91308B5414737D487052AA534A99ECFB404AB18E644533A18` |
| `src/mrie/doctor.py` | 37,437 | `487CBEEBFD69043F06E0E27E37EBA9F0AB06FDF9A23FA12A0C64B43F83C2F37C` |
| `tests/test_cli.py` | 12,444 | `D1D1B9662B4667AC7B2E27ECE7F7337158F40E83826EFB31F78563D112B4D76F` |
| `tests/test_doctor.py` | 38,210 | `E7BAB962361F590402FBAD738856B9627BE3DC00C5AEA5C9316E75F9AB042F33` |
| `tests/test_ir_s1_synthetic_gate.py` | 42,609 | `76D6753F2792BAD8713536F7D1036321798BDD5943409CA68B1DC14ED3137838` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every review track and the root independently reconciled
exactly 1,174 bytes at SHA-256
`317179CAF05BC1CC12ECBA21D032D621AA0D860FBC8AD8674681F2A25B67B652`.
The worktree was clean at opening. The verdict applies only to the exact reviewed
commit and bytes above. Any candidate-byte change invalidates this approval and
requires a new freeze and fresh independent review.

## Candidate 14 correction verified

The independent reviews and root audit verified:

1. `tests/test_ir_s1_synthetic_gate.py` lines 31–57 read the complete parse path
   from standard input with `[Console]::In.ReadToEnd()`, reject null or whitespace-
   only input, pass the resulting string directly to `Parser::ParseFile`, reject
   parse errors and unresolved command ASTs, and emit only unique named commands.
2. The helper at lines 126–146 ends the Windows PowerShell argument vector with the
   parser program and supplies only `input=str(path)`. It preserves the exact
   project-root working directory, minimal `SystemRoot`/`WINDIR` environment,
   captured output, a nonzero-exit assertion, UTF-8 text mode, and a ten-second
   timeout. It no longer appends a parse path after `-Command` or reads `$args[0]`.
3. The dedicated undecorated regression at lines 183–190 proves that the actual
   coordinator path contains a space, requires the standard-input transport,
   forbids `$args`, invokes the helper, and freezes 37 unique commands including
   `Set-StrictMode`. The adjacent mandatory regression sends both exact entry paths
   through the same helper and requires exact equality with the 37/76 allowlists.
4. Independent Windows PowerShell parser-only probes of the exact program returned
   exit zero, empty stderr, 37/37 and 76/76 unique inventories, and zero allowlist
   differences. Prepending strict mode produced the same inventories. Empty and
   whitespace-only standard input failed with the expected unavailable-path error.
5. The focused inventory contains exactly 64 unique selectors in exact source order:
   11 synthetic functions plus 53 adversarial nodes, including all 32 rehearsal
   scenarios, eight bounded-failure IDs, and four parent-death IDs. The new transport
   regression and both Candidate 14 renamed selectors appear exactly once.
6. `scripts/check.ps1` still orders the first security/clean check, `pip check`, the
   focused proof, the second security/clean check, and full pytest fail-closed. It
   rejects skip, xfail, xpass, and deselection output and requires an exact
   `64 passed` summary. The focused test sources contain no skip or xfail path.
7. Both static core-pin consumers match the exact current coordinator, broker, and
   adversarial-test identities. The security entry-contract code independently
   parses the two exact PowerShell entry files, rejects unresolved commands, and
   requires exact allowlist equality.
8. All five Python candidate files and all four PowerShell candidate files parse.
   `git diff --check` passes. Coordinator and broker are byte-identical to Candidate
   13; the remaining bundle changes are limited to the standard-input correction,
   its mandatory selector/count, exact repinning, Candidate 14 labels, and governance
   status updates. No collateral contract weakening or defect was found.

## Prior-candidate history preserved

Candidate 9 and Candidate 10 remain separately `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`. Candidate 11
remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3`; Candidate 12 remains `REJECTED /
ONE_P1 / ZERO_P2 / ONE_P3`; and Candidate 13 remains `REJECTED / ONE_P1 /
ZERO_P2 / ZERO_P3`. Candidates 11 through 13 are unexecuted, not accepted, and must
never be executed.

Candidate 13's exact nine committed blobs independently reproduce its 1,174-byte
ordered manifest at SHA-256
`F80E4FF3D59732756FBF31EAEEC2325A1F5EB992AEBA4672579BFEB52938DC1D`.
Its rejection record and original static freeze remain unchanged. Candidate 14 does
not relabel any prior failure as a pass or synthetic proof.

## Review-process note

The default Codex Windows sandbox launcher could not start its shell and returned
`CreateProcessAsUserW failed: 5 (Access is denied.)` before either attempted command
ran. Read-only repository inspection then used the alternate same-user host runner,
without UAC or administrator elevation; all repository reads remained inside the
authorized project root. The parser-only subprocesses invoked the Windows PowerShell
parser API; they did not execute either target script.

## Independent review results

All three independent tracks returned the same verdict:

- exact identities, pins, selector inventory, governance consistency, and Candidate
  13 history: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- Windows PowerShell transport semantics, parser security, allowlists, and exact
  entry-contract reachability: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- mandatory regression, focused lifecycle inventory, fail-closed gate ordering, and
  collateral review: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

The root independently repeated the exact identities, Git blob reconciliation,
ordered-manifest construction, both core-pin consumers, 64-selector source
inventory, five Python parses, four Windows PowerShell parses, exact standard-input
37/76 command inventories and allowlist equality, whitespace validation, diff
review, Candidate 13 history comparison, and clean-state inspection. Root verdict:
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Limitations and execution boundary

This is static approval only. No pytest test, project script, complete gate, doctor,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result or `PASS_SYNTHETIC` evidence exists. The transport proof covers
the exact authorized ASCII project root containing spaces; it does not claim support
for an arbitrary non-ASCII root and does not prove a real Windows firewall boundary.

Candidate 14 remains unexecuted, not accepted, and not executable. A fresh explicit
user acceptance of the exact 1,174-byte ordered bundle and SHA-256 above is required
before the separately governed bounded Tier 2/3 offline command may execute. This
review does not authorize a retry of Candidate 9 or Candidate 10, execution of
Candidates 11 through 13, environment or dependency change, network/source access,
live raw/private access, `M:` access, elevation/UAC, real firewall/filter/BFE/
service/profile/policy-store access, IR-R1, Checkpoint 3C, `IR-A1`, Phase 6+, or any
Tier 1 action.
