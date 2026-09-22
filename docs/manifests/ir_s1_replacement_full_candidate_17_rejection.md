# IR-S1 Replacement Full Candidate 17 — Independent Rejection

**Review date:** `2026-09-22`
**Independent-review completion:** `2026-09-22T18:17:25-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `dccb525a10bc64ffa80319f7f4271aec490d6662`
**Reviewed parent:** `7f2b8f02884e9254788d4b3711085afa3f29a4a7`
**Reviewed tree:** `d75b43680418546c5ea52653f011ca89f4fb595e`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `CDC973F95CF89E5715B67346BADC5BD6B6AB01BF5B95F962D989371D5F55717F` |
| `scripts/check.ps1` | 19,975 | `0C8EDB99D344A1DA7CA1F72957E8140DD57A40077A9779729B605A69BDD51858` |
| `scripts/security_check.ps1` | 226,112 | `A17B4D4A8363D837D06BEEC46B0952912E18D564E2D47A9653016D8E22090737` |
| `src/mrie/doctor.py` | 37,648 | `65A7F970488803EC51C34C1F897261469D9F5EBA865528BD6C24888B52C3680D` |
| `tests/test_cli.py` | 12,444 | `6251ED2D52230CA819B45DD3CE1D582540837D793F4AD9EE60637C688EEDA0DB` |
| `tests/test_doctor.py` | 38,419 | `A85692501A7AD4BD63274B6B40825B6A33A8AD338FAF8B44B82F4DB938138137` |
| `tests/test_ir_s1_synthetic_gate.py` | 49,151 | `91420F79FC57BE99342397C1BEA8DA333644E82592A979B843C50C88AE025809` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`B25C2467A9F430FD2D93DD45C4F9F536C3EC19163925E9C0EADC95121ECC54E4`.
The reviewed commit, parent, tree, worktree bytes, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 17
must not be edited, substituted, accepted, or executed.

## P1 — mandatory security pre-gate rejects Candidate 17's entry contract

Candidate 17 replaces the strict-mode-unsafe automatic `$args` reads with an
explicit final remaining-arguments parameter in both exact entry scripts:

- `scripts/invoke_ir_r1_offline_verification.ps1:62–70` declares
  `[Parameter(ValueFromRemainingArguments = $true)]`, types
  `$UnexpectedArguments` as `[object[]]`, initializes it to `@()`, and rejects a
  nonempty array before state construction; and
- `scripts/ir_r1_no_egress_broker.ps1:11–19` declares and guards the same exact
  surface.

The mandatory security contract was not updated to accept that correction.
`scripts/security_check.ps1:377–379` still requires each entry text to contain the
removed literal `if ($args.Count -ne 0)`. Lines 380–382 then independently reject
any occurrence of `ValueFromRemainingArguments` as a prohibited catch-all input
surface. Read-only evaluation of the exact predicates against both committed entry
files returned:

- `OLD_GUARD_ACCEPTED=False`; and
- `NEW_SURFACE_FORBIDDEN=True`.

The first stale condition therefore throws immediately for each exact entry file;
even if that condition alone were removed, the second stale condition would still
reject the newly required parameter attribute.

This is on the mandatory execution path. `scripts/check.ps1:120–124` invokes
`scripts/security_check.ps1 -RequireClean -IrS1OfflineVerification` before
`pip check` or the 65-selector focused suite. The security script invokes
`Test-IrS1EntryContracts` at lines 3769–3777. Candidate 17 is therefore statically
guaranteed to stop in its initial security pass before any focused regression or
rehearsal lifecycle.

The regression gap is supporting evidence for this P1 and is not counted as a
separate finding. `tests/test_ir_s1_synthetic_gate.py:376–377` asserts only the
updated parameter-list strings, while
`tests/test_ir_s1_boundary_adversarial.py:4371–4375` checks only the two entry
scripts. Neither freezes replacement of the contradictory security predicates,
so those static assertions can pass while the mandatory gate cannot reach them.

## Required correction boundary

Any Candidate 18 proposal requires new explicit user direction and must remain an
offline correction. At minimum it must:

1. replace both stale security predicates with an exact AST-backed contract for
   the final `UnexpectedArguments` parameter, including its position,
   `ValueFromRemainingArguments = $true` attribute, `[object[]]` type, `@()`
   default, and pre-state nonempty rejection;
2. require complete absence of `$args` while continuing to reject aliases and any
   catch-all surface other than the one exact reviewed parameter;
3. add a regression that binds the security check itself to the corrected entry
   contract so the focused static assertions cannot coexist with a rejecting
   mandatory pre-gate;
4. preserve the unchanged 37/76 command allowlists, capacity arithmetic,
   containment, cleanup, no-network, and no-host-policy boundaries;
5. update every affected byte-count and SHA-256 pin, advance labels, and form a
   distinct exact freeze; and
6. receive fresh independent exact-byte static review and later new explicit user
   acceptance before any execution.

This rejection does not authorize Candidate 18 correction or any execution.

## Reconciled positive evidence

The following positive static evidence does not offset or downgrade the P1:

- the commit, parent, tree, nine Git blobs, worktree bytes, file modes, and ordered
  manifest identity reconciled exactly;
- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- both entry ASTs expose the intended final object-array parameter, empty default,
  true remaining-argument flag, and no `$args` reference;
- the coordinator inventory reconciles to 37 allowed and 37 actual commands and
  the broker inventory to 76 allowed and 76 actual commands, with zero unresolved
  command ASTs and zero differences;
- the capacity constants and arithmetic reconcile to 200 samples per command, 400
  total samples, 40 total batches, 74 fixture inventory members, 77 final records,
  4,128,474 final-phase bytes, and 190 aggregate fixture handles;
- Python AST parsing, locked Ruff lint, and locked Ruff format checks pass for all
  five Python candidate files;
- the focused inventory contains exactly 65 unique selectors: 12 synthetic and 53
  adversarial, with no skip or expected-failure marker;
- both core-pin consumers agree with all three exact core identities;
- the zero-extra and extra-argument test definitions use the exact Windows
  PowerShell `-File` entry paths and otherwise bind the Candidate 16 failures;
- Candidate 16's failed and retired disposition and every earlier rejection or
  failed-attempt history remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent at review close.

## Independent review reconciliation

- PowerShell, entry-contract, and capacity track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- regression fidelity and exact-entry track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, with no separate finding; and
- root exact-byte and gate-order audit:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`.

The two rejecting tracks and root independently found the same stale mandatory
security contract. It is counted once. The scoped governance approval and all
positive static evidence cannot offset a P1 on the exact governed command path.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. No runtime result,
`PASS_SYNTHETIC` result, or synthetic evidence exists.

Candidate 17 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, and 16 remain separately retired and must not be rerun.
Candidates 11 through 13 and Candidate 15 remain rejected and must never be
executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
