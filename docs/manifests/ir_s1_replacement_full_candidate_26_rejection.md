# IR-S1 Replacement Full Candidate 26 — Independent Rejection

**Review date:** `2026-09-25`
**Independent-review completion:** `2026-09-25T05:46:43-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `47942af21024b4934dd98de4d719cff0ec8a8206`
**Reviewed parent:** `106a78487a2e007e393fc0a5c7ec1fff5a9274b2`
**Reviewed tree:** `73874b3a574360568d1418e2000c3d86ec3a788d`
**Review type:** three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,737 | `CD8AFADC641238F606964B954A5CD5BAF1B6F06C0420D34B50A09A881F221091` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `C014FA4E4C2A0596FFE04E9D06A04224B7F832FC65E758FC8F7FC421E43D661D` |
| `src/mrie/doctor.py` | 38,656 | `11590865FC5CD935FC7F5369E1EC5316851419349AC19BB5A7DAD74817C53B9B` |
| `tests/test_cli.py` | 12,444 | `28AFDA57D12BB14E14261DAF658E0195AA0469D9BC71790E7A5D5288DB0188B3` |
| `tests/test_doctor.py` | 41,400 | `1F70E0A541CAF4ADBABE3D76988C3682C9E3C82012703E4009C66809702E9185` |
| `tests/test_ir_s1_synthetic_gate.py` | 93,116 | `846F382E47795AF6C0865282220867905BC9BCEE7B4BADF21A1D062C9C5172A1` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and root reconstructed exactly
1,174 UTF-8 bytes at SHA-256
`A037C6C86326430FE050F591A6BCBE62E7C40A00B0CDEA4ADA827E1DCD0C6A86`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Candidate 26
must not be edited, substituted, accepted, tested, or executed.

## P2 — runtime-path regression does not bind the corrected guard semantics

The exact production guard at
`scripts/invoke_ir_r1_offline_verification.ps1:176–190` currently compares both
normalized runtime paths to the normalized expected Windows PowerShell path by
negated `OrdinalIgnoreCase` equality joined with `-or`. The later retained-path
and governing-file identity checks at lines 2,046–2,072 remain exact. The current
implementation is therefore statically correct; this finding concerns its
mandatory regression protection.

The regression at `tests/test_ir_s1_synthetic_gate.py:702–712` extracts the guard
body and checks only for two `[string]::Equals(` occurrences, two
`[System.StringComparison]::OrdinalIgnoreCase` occurrences, and absence of
`-cne`. It does not bind either operand, both negations, or the Boolean structure.

Root and two independent tracks reproduced direct parser-valid counterfactuals.
Comparing `$expectedWindowsPowerShell` to itself twice satisfies every current
predicate while disabling the guard. Changing `-or` to `-and`, removing a
negation, or otherwise redirecting an operand also lies outside the asserted
semantics. Exact whole-file pins detect an unrepinned edit but do not preserve
the required guard meaning across a future legitimate repin.

This is P2 rather than P1 because the exact frozen production guard is currently
correct and reachable. The defect is incomplete regression protection for the
Candidate 25 startup-path correction.

## P2 — parent-death cleanup and its regression are not failure-complete

The cleanup at `tests/test_ir_s1_boundary_adversarial.py:4246–4255` improves the
ordinary early-failure path, but its nesting is not fully failure-complete. If
`process.kill()` raises, `process.wait(timeout=5)` is skipped. If
`process.stdout.close()` raises, `process.stderr.close()` is skipped. The exact
bytes therefore do not guarantee every attempted wait and both pipe closes on
all cleanup-failure branches.

The static regression at `tests/test_ir_s1_synthetic_gate.py:1526–1539` checks
only that `wait`, `stdout.close`, and `stderr.close` source substrings are present
in that textual order. Root and two independent tracks reproduced a direct
counterfactual that adds `.closed` to both close guards. It passes every current
assertion while skipping both open pipes on the early-failure path. Removing or
misnesting the inner `try/finally`, or making the calls conditional or
unreachable, is likewise outside the predicate.

The exact cleanup weakness and the regression gap are one consolidated P2. The
same class of incomplete test and diagnostic cleanup was P2 in Candidate 25's
outcome; it is not a production Tier 1 or real-host-boundary violation.

## Doctor correction receives no finding

The 3,258-byte production doctor-result block remains byte-identical to Candidate
25 at SHA-256
`278004A70F6129AB57AC07D3DE9A3D2B03F10DCB9F334CD52B82BB77FDB9E89C`.
The Candidate 26 harness catches the production throw and binds exact stdout,
exact stderr, bounded unique failing-check identifiers, deterministic throw text,
and no continuation. Its nonzero-code assertion is sufficient because no
production contract consumes the harness's particular numeric exit code. No P1,
P2, or P3 finding is assigned to this correction.

## Required correction boundary

Any Candidate 27 proposal requires new explicit user direction and must remain a
bounded offline correction. At minimum it must:

1. replace the runtime-guard fragment counts with a structural or behavioral
   regression that binds both exact normalized operands, both negations,
   `OrdinalIgnoreCase`, the required `-or`, and the exact rejecting throw;
2. include negative counterfactuals for self-comparison, swapped or duplicated
   operands, missing negation, `-and`, unconditional acceptance/rejection, and
   moved or unreachable comparisons;
3. make parent-death cleanup attempt `wait()` even if `kill()` raises and attempt
   `stderr.close()` even if `stdout.close()` raises, without swallowing the
   controlling failure;
4. structurally or behaviorally bind the exact cleanup nesting and add negative
   counterfactuals for missing, conditional, already-closed-only, reordered,
   unreachable, or misnested wait and close operations;
5. preserve the exact approved doctor-result block and Candidate 26 doctor
   harness semantics, all security/no-egress/coverage/omission/authority
   boundaries, and Candidate 25's immutable failed-attempt evidence limits;
6. update every affected identity and fingerprint, advance the candidate/status
   labels, and create a distinct exact freeze; and
7. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution-authorization decision.

This rejection does not authorize Candidate 27 correction or any execution.

## Reconciled positive static evidence

The following positive evidence does not offset either P2:

- all exact Git, worktree, byte, mode, and manifest identities reconciled;
- the Candidate 25 freeze, review, acceptance, authorization, failed-runtime
  output, truncation boundary, `INFERRED` path cause, `DATA_INSUFFICIENT`
  remainder, closed attempt, and never-rerun status remain byte-preserved;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- the six frozen surfaces independently reconciled to 25,035 / `44873AD4…`,
  1,882 / `E6A9E593…`, 3,478 / `F997C5A6…`, 3,258 / `278004A7…`, 611 /
  `D67C1393…`, and 3,046 / `F309DDE4…`;
- the focused inventory remains exactly 68 unique selectors: 15 synthetic plus
  53 adversarial, with no selected skip, xfail, import-skip, or deselection
  surface;
- coordinator and broker command inventories reconcile exactly to 37 and 76
  allowed commands, with no unresolved command AST;
- `scripts/check.ps1` and `pyproject.toml` retain the 90% statement and branch
  floors with no omission change;
- no forbidden network, live-data, `M:`, elevation, or real host-policy surface
  was added; and
- Git whitespace validation passed and the reviewed checkout was clean.

## Independent review reconciliation

- exact identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- defect-closure and counterfactual-regression track:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`;
- security, no-egress, pins, selectors, and regression-fidelity track:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`; and
- root exact-byte, semantic, and counterfactual reconciliation:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`.

The two rejecting tracks and root independently established the same two defects.
Each defect is counted once. Scoped approval and positive evidence cannot offset
a mandatory P2 under Candidate 26's frozen all-findings-reject rule.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate entry path, contract behavior
harness, coordinator, broker, fake backend, synthetic child, or rehearsal
lifecycle ran. No runtime result, `PASS_SYNTHETIC` result, or synthetic evidence
exists. Static parsing, in-memory text/hash/AST/counterfactual analysis, locked
Ruff checks, selector reconciliation, and read-only Git inspection did not invoke
candidate behavior.

Candidate 26 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, 21, 24, and 25 remain separately retired and must not
be rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20,
22, 23, and 26 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, live raw/private or `M:`
access, dependency/environment change, elevation/UAC, real firewall/filter/BFE/
service/profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase
6–11 action, offline execution authority, or Tier 1 authority creation or
consumption occurred.
