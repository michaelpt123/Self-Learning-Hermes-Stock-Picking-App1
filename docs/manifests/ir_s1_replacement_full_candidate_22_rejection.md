# IR-S1 Replacement Full Candidate 22 — Independent Rejection

**Review date:** `2026-09-24`
**Independent-review completion:** `2026-09-24T06:11:55-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `6ab05d36d3633c03a86d5bc24c7a62a882757e86`
**Reviewed parent:** `ccca2f7e07935ecda0e9d2ceaed1ed3f80ac6ec1`
**Reviewed tree:** `0e417434a4afa47c9abb14318fcdfccab3d17776`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / THREE_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `564927F3F03AD0CE5E6A43757DA4202BE9D369A5C449DC321722445AB01389D3` |
| `scripts/check.ps1` | 25,103 | `297FF916ED217CAD2F7C8F7EF75F455187DA99DC8BF3D338B4F8C62E2C31DD71` |
| `scripts/security_check.ps1` | 231,675 | `B6FD8A8444E412360BEE28FB2E7C75B436CEF6EC7D47F193A18E8A785D24FCDD` |
| `src/mrie/doctor.py` | 37,977 | `FBDAA62BF9F03C747FBDB984956C2B5573E5A28DC89AB59FB3FCAAA456B5CAA8` |
| `tests/test_cli.py` | 12,444 | `A007D42FD0A33EF1BE00612F235E115F4BC06D47C3B7238B37908D36D2FA3A34` |
| `tests/test_doctor.py` | 38,753 | `4F659876D2D257956AD16788B2D4A13F209F788EA4E8D848E2B018FE168CECFA` |
| `tests/test_ir_s1_synthetic_gate.py` | 75,229 | `04822D28E08300C338E5120B614126787EAF7B2CB5B1F06C47952CFE2E10D1B2` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`47FC5BA31D4AB6A812E4FE246004E222CC67F1881DF0B106C4A6A9B1386EAA25`.
The reviewed commit, parent, tree, worktree bytes, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 22
must not be edited, substituted, accepted, or executed.

## P1 — stale normalized entry-contract fingerprint guarantees mandatory failure

Candidate 22 updated the frozen adversarial-test identity in
`scripts/security_check.ps1:145`. That edit changed the normalized exact
`Test-IrS1EntryContracts` function surface while leaving its 25,035-byte length
unchanged. Fresh extraction of the exact function from the reviewed bytes yields
SHA-256
`2E64E35A54B8AB701B974DD2315FE4E3407AA03348B82FCDA0EC39BEAC7B1C48`.

The mandatory exact-surface predicate in
`tests/test_ir_s1_synthetic_gate.py:252–254` still requires Candidate 21's digest
`DF51C1A1E16F715E8EBC3234FD3157ADE3F5E7D1A8C35E9B3E5C5FD9313BC6D1`.
It therefore returns false for the exact Candidate 22 security script, and the
mandatory assertion at line 979 fails. The selector is included in the focused
inventory selected by `scripts/check.ps1`. This is a deterministic pre-gate
failure in the exact frozen candidate, not merely a future regression gap.

## P1 — the native-stream regression requires LF where Windows preserves CRLF

The new mandatory regression at
`tests/test_ir_s1_synthetic_gate.py:665–733` writes newline-bearing text through
a redirected Windows Python text stream. The probe source uses `\n`, but Windows
text-mode stdout and stderr encode those newlines as CRLF. The exact production
helper's asynchronous `ReadToEndAsync()` calls preserve those CRLF bytes as CRLF
strings, and the harness Base64-encodes those exact strings at lines 694–697.

The assertions at lines 709–712 nevertheless require LF-only decoded values.
There is no newline normalization on this regression path. The main gate's later
summary-only normalization does not affect the extracted helper or this harness.
The exact mandatory regression therefore fails on the governed Windows host.
This is consistent with the already documented exact-host behavior in which
redirected Windows Python output preserved CRLF.

## P1 — the isolated focused child is not bound to UTF-8

The capture helper configures strict UTF-8 decoders at `scripts/check.ps1:42`
and lines 52–53, but the focused child launch at lines 265–268 is only
`-I -m pytest "@response-file"`; it does not include `-X utf8`. Isolated mode
implies the environment-ignoring behavior that makes the line-177
`PYTHONUTF8=1` assignment ineffective for that child.

The exact host evidence already preserved with Candidate 15 established the
relevant redirected isolated-Python state as `locale=cp1252`, `stdout=cp1252`,
`stderr=cp1252`, and `utf8_mode=0`. Candidate 22 can consequently produce native
pytest diagnostic bytes in the active Windows code page while the parent
strictly decodes both streams as UTF-8. A non-ASCII diagnostic can make either
asynchronous read task fail, losing the complete diagnostic and exact exit-code
result that Candidate 22 is specifically required to preserve. The new probe is
ASCII-only and cannot expose the mismatch. The established project-local safe
form uses explicit isolated-child UTF-8 mode, such as `-I -S -B -X utf8 -`.

## P2 — the regression does not bind the complete focused-gate failure path

The mandatory Candidate 22 regression extracts and executes only
`Invoke-IrS1CapturedProcess`. Its outer static checks at
`tests/test_ir_s1_synthetic_gate.py:726–733` prove the presence of selected text,
not the exact response-file writer, final executable/argument tuple, production
call result, complete replay, unique exit assignment, nonzero guard, or the rule
that a failed focused gate cannot continue. The separate ordering regression at
lines 1713–1727 locates the helper invocation but does not close those behavior
bindings.

A direct maintenance counterfactual demonstrates the gap: inserting
`$irS1FocusedExitCode = 0` immediately after the current assignment at
`scripts/check.ps1:278` preserves every Candidate 22 helper result and every
current regression assertion, yet permits a failed focused process to reach the
summary checks and potentially continue. Removing or neutralizing the nonzero
guard at lines 300–302 is likewise outside the behavior proven by the regression.

This is P2 rather than another P1 because the exact frozen outer path currently
assigns the captured exit code once and stops on nonzero. The defect is that the
new mandatory regression does not prove and preserve the full production
failure contract that Candidate 21's outcome required Candidate 22 to close.

## Required correction boundary

Any Candidate 23 proposal requires new explicit user direction and must remain a
narrow offline correction. At minimum it must:

1. update the normalized validator fingerprint only after every Candidate 23
   name, byte-count, and digest propagation change is complete, then independently
   recompute and bind the final exact function identity;
2. define and prove the intended Windows newline contract by either requiring
   preserved CRLF, making the probe write binary LF deliberately, or applying an
   explicit documented normalization at the correct boundary;
3. add explicit `-X utf8` to the isolated focused child and exercise non-ASCII
   stdout and stderr through the exact production capture path;
4. behaviorally bind the exact response-file writer, final executable and
   argument transport, production helper call, complete stdout/stderr replay,
   unique exit-code retention, nonzero stop, and ordering, including negative
   counterfactuals that attempt to overwrite the result or bypass the guard;
5. preserve every established security, no-egress, entry-contract, lifecycle,
   inventory, coverage, and prior-history contract without weakening or removing
   a selector;
6. update every affected byte-count and SHA-256 pin and form a distinct exact
   Candidate 23 freeze; and
7. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution.

This rejection does not authorize Candidate 23 correction or any execution.

## Reconciled positive evidence

The following positive static evidence does not offset the three P1 findings or
the P2 finding:

- the commit, parent, tree, nine Git blobs, worktree bytes, file modes, and ordered
  manifest identity reconciled exactly;
- the coordinator and broker production bytes remain unchanged from Candidate 21;
- the exact current `ProcessStartInfo` helper is compatible with Windows
  PowerShell 5.1, starts both asynchronous reads before waiting, closes standard
  input, retains separate streams and the integer exit code, and disposes the
  process;
- the exact current response-file transport uses a unique contained project-root
  path, create-once creation, UTF-8 without BOM, one argument per line, one quoted
  `@file` launch argument, ownership-aware cleanup, and rejection of NUL, CR, and
  LF within individual arguments;
- the focused inventory contains exactly 68 unique selectors: 15 synthetic and
  53 adversarial;
- the exact current outer path replays both captured streams, assigns the exit
  code once, and stops on nonzero before the complete gate;
- Candidate 21's failed-attempt record and every earlier rejection or failed
  attempt remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and
  `.mrie-ir-s1-focused-*.args` residue were absent at review close.

## Independent review reconciliation

- exact identity, governance, and history track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- Windows transport, newline, encoding, and failure-contract track:
  `REJECT / TWO_P1 / ONE_P2 / ZERO_P3`;
- security surface and exact-contract track:
  `REJECT / ONE_P1 / TWO_P2 / ZERO_P3`; and
- root exact-byte, counterfactual, and severity reconciliation:
  `REJECT / THREE_P1 / ONE_P2 / ZERO_P3`.

The stale fingerprint was independently reproduced across tracks and is counted
once. The root reconciles the isolated-child encoding mismatch as P1 under the
same exact-host precedent that governed Candidate 15, and consolidates the two
descriptions of the incomplete outer-path regression into one P2. Scoped
positive conclusions cannot offset a mandatory finding.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, contract behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result, `PASS_SYNTHETIC` result, or synthetic evidence exists. Static
PowerShell parser inspection and in-memory text, byte, hash, Python AST,
command-inventory, encoding, and counterfactual analysis did not invoke a
candidate entry path.

Candidate 22 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, and 21 remain separately retired and must not be
rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20 and
22 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
