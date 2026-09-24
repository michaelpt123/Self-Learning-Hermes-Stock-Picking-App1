# IR-S1 Replacement Full Candidate 22 — Exact Static Freeze

**Freeze date:** `2026-09-23`
**Freeze preparation timestamp:** `2026-09-23T22:13:21-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 22 — Unexecuted Static Candidate`
**User direction:** `I authorize you to continue until you need me to change the effort level.`
**Preparation type:** bounded Tier 2/3 offline native-output correction, regression expansion, repinning, and static/parse-only freeze preparation
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`47FC5BA31D4AB6A812E4FE246004E222CC67F1881DF0B106C4A6A9B1386EAA25`.

The freeze applies only to these exact bytes. Any change invalidates the freeze
and requires a new identity table, ordered-manifest digest, and fresh independent
exact-byte static review.

## Candidate 21 failure preserved

Candidate 21 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`.
Its one exact accepted attempt passed initial security and `pip check`, then
exited 1 during the first focused pytest stage when native stderr was promoted
to a terminating Windows PowerShell error before complete pytest diagnostics
were captured. No Candidate 21 byte was changed and Candidate 21 was not rerun.

## Narrow Candidate 22 correction

Candidate 22 changes only the offline gate's focused-pytest diagnostic transport,
its exact regression/contracts, propagated pins, and current candidate status:

1. `scripts/check.ps1` retains global `$ErrorActionPreference = "Stop"` but no
   longer invokes the focused pytest process directly through PowerShell's native
   stderr adapter.
2. The exact 68-selector focused argument vector is written create-once as
   UTF-8 without BOM to a unique project-root response file after rejection of
   NUL, CR, or LF in every argument. Pytest's locked `@response-file` parser
   receives that file through one quoted argument, avoiding command-line growth
   and preserving each selector as one argument.
3. `Invoke-IrS1CapturedProcess` uses `System.Diagnostics.ProcessStartInfo` with
   shell execution disabled, no window, closed stdin, separately redirected
   UTF-8 stdout and stderr, asynchronous full-stream reads, a waited exit, and an
   exact integer exit code. Native stderr therefore cannot become a PowerShell
   `NativeCommandError`.
4. The response file is removed in `finally` only after this invocation created
   it. The gate prints both complete streams, normalizes their combined text only
   for the existing summary contracts, stops on nonzero exit, and retains the
   no-skip/no-xfail/no-deselection and exact-pass-count checks.
5. The new mandatory regression extracts the exact production capture function,
   invokes it through a Windows PowerShell script-file harness with a harmless
   local Python child, and requires exact preservation of two stdout lines, an
   exception-group-shaped two-line stderr stream, and exit code 23. Static
   bindings require the production helper invocation, response-file `CreateNew`,
   cleanup, separate streams, and removal of the former direct pytest launch.
6. The focused inventory is exactly 68 unique selectors: 15 synthetic plus 53
   adversarial. No prior selector, lifecycle scenario, coverage threshold, or
   omission rule was removed or weakened.

The coordinator and broker production bytes are unchanged. Candidate 21's final-
launch capture, post-build mutation rejection, UTF-16-unit calculation, non-BMP
counterfactual, 25,035-byte entry-contract validator, 37/76 command inventories,
and all security and no-egress boundaries remain intact.

## Static verification performed

Freeze preparation performed only non-executing checks:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- all exact core pins, Candidate 22 names, doctor anchors, 68-selector inventory,
  and nine-file identities were reconciled; and
- the ordered compact manifest reconstructed to exactly 1,174 bytes at the
  digest above.

No pytest test, project script, gate, doctor command, entry path, contract
harness, captured-process regression, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle ran during Candidate 22 preparation. No
runtime result or `PASS_SYNTHETIC` evidence exists.

## Review and execution boundary

Candidate 22 is frozen only for fresh independent exact-byte static review. It
is not accepted and must not be executed. Review must independently verify the
nine Git blobs and worktree files, the ordered-manifest digest, Candidate 21
failure preservation, response-file construction and cleanup, exact production-
function regression binding, separate stream capture, exit-code handling,
68-selector inventory, all propagated pins, and unchanged exclusions.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user acceptance
of the exact reviewed commit and manifest can make Candidate 22 eligible for one
bounded offline attempt.

No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
