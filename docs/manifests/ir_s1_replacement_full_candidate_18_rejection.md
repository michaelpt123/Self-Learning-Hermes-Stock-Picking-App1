# IR-S1 Replacement Full Candidate 18 — Independent Rejection

**Review date:** `2026-09-22`
**Independent-review completion:** `2026-09-22T21:17:39-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `3109b1f993db7494a54935227331010e7d89e828`
**Reviewed parent:** `e0ee215952b30d24e721d67998b50ee11cd40a83`
**Reviewed tree:** `02a6a12f441680fdc557a765a55ba61f54c718cb`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `64F925C86016EE7451325F4E68E6C52C4817851A9E2EE915C08FCA10E5F7F816` |
| `scripts/check.ps1` | 20,090 | `D3EA6B6265A74EFBDCCCE0BFAD794DC84BE0F516BB16A2C1B2F93424630F599E` |
| `scripts/security_check.ps1` | 231,675 | `EEC898DAF512162EC53CE817AC5BE3597C4EBDE778BD8E4DA5EFBE8E1C5F4129` |
| `src/mrie/doctor.py` | 37,713 | `9F8F697AFD48FDA0808626D8D944A58ED08FE1161A320F33F38A0A5E82B3BC48` |
| `tests/test_cli.py` | 12,444 | `E78BFF8FFE25A0E945C2A190EA033CB96E2F18DB23694A8B1B5AD06EF7F0074D` |
| `tests/test_doctor.py` | 38,484 | `F650C5E8B61E8E138E1FA9DC104766FC4F42383EB3123260DD3CFFA6A9EDF0F5` |
| `tests/test_ir_s1_synthetic_gate.py` | 50,367 | `9DCEB7772D24C34EACF89D2C190481BA400D834162E0085D08C9D54B0787E378` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`4041C83B0625F550F25B162F073804386B67FA772D1C1156BE2D18ADE037BBCA`.
The reviewed commit, parent, tree, worktree bytes, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 18
must not be edited, substituted, accepted, or executed.

## P2 — the focused regression does not bind the complete security contract

Candidate 17's required correction boundary explicitly required a regression that
binds the security check itself to the corrected entry contract so focused static
assertions cannot coexist with a rejecting mandatory pre-gate. Candidate 18's new
test at `tests/test_ir_s1_synthetic_gate.py:538–556` checks only that two exact stale
source strings are absent and eleven selected replacement fragments are present.
It neither evaluates the complete validator semantics nor requires the validator
to remain on the mandatory path.

Read-only counterfactual evaluation of the exact test predicate showed that it
continues to pass after independently removing any of the following protections:

- the exact parameter count and order checks at
  `scripts/security_check.ps1:345–358`;
- attribute and type counts, the exact named `$true` argument, or the structural
  empty-default checks at `scripts/security_check.ps1:359–399`;
- alias and alternate catch-all rejection at
  `scripts/security_check.ps1:401–435`;
- the branch that rejects detected automatic `$args` references at
  `scripts/security_check.ps1:437–449`;
- guard clause, else, body-count, and `ThrowStatementAst` checks at
  `scripts/security_check.ps1:451–477`; or
- the actual `Test-IrS1EntryContracts` invocation at
  `scripts/security_check.ps1:3895`.

The same predicate also continues to pass if a differently written but
semantically equivalent blanket rejection of `ValueFromRemainingArguments` is
added. Root independently reproduced the core gap against the exact frozen test:
its predicate remained true with the contract invocation removed, with alias
rejection removed, and with an alternate stale rejecting predicate inserted.

Focused assertions can therefore still coexist with a rejecting mandatory
pre-gate, precisely the condition Candidate 17 correction requirement 3 required
the regression to prevent. This is a P2 rather than a P1 because the exact
Candidate 18 security implementation itself is statically reachable, internally
consistent, invoked on the mandatory path, and accepts both exact frozen entry
scripts. The finding concerns incomplete future regression protection, not a
demonstrated failure of the exact Candidate 18 command.

## Required correction boundary

Any Candidate 19 proposal requires new explicit user direction and must remain an
offline correction. At minimum it must:

1. replace the source-fragment-only regression with a structural or behavioral
   regression that exercises the complete `Test-IrS1EntryContracts` semantics for
   both exact entry scripts;
2. prove the validator remains invoked on the mandatory IR-S1 security path;
3. include negative mutations that fail for parameter count/order drift,
   attribute/type/default drift, a false or malformed remaining-arguments value,
   aliases, any second catch-all surface, case-insensitive `$args` references,
   guard position/shape/body drift, and differently worded stale rejecting
   predicates;
4. preserve Candidate 18's exact reviewed implementation semantics, unchanged
   37/76 command allowlists, capacity arithmetic, containment, cleanup,
   no-network, and no-host-policy boundaries;
5. update every affected byte-count and SHA-256 pin, advance labels, and form a
   distinct exact freeze; and
6. receive fresh independent exact-byte static review and later new explicit user
   acceptance before any execution.

This rejection does not authorize Candidate 19 correction or any execution.

## Reconciled positive evidence

The following positive static evidence does not offset the P2:

- the commit, parent, tree, nine Git blobs, worktree bytes, file modes, and ordered
  manifest identity reconciled exactly;
- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- both exact entries satisfy the complete security validator: ordered parameters,
  final `UnexpectedArguments`, sole
  `[Parameter(ValueFromRemainingArguments = $true)]`, `[object[]]`, `@()`, no
  aliases, no second catch-all surface, no `$args`, and the exact third-statement
  rejection guard;
- strict-mode predicate evaluation produced no false rejection or null/member
  hazard for either exact entry AST;
- the coordinator inventory reconciles to 37 allowed and 37 actual commands and
  the broker inventory to 76 allowed and 76 actual commands, with zero unresolved
  command ASTs and zero differences;
- the mandatory order remains initial security and clean-state validation, `pip
  check`, the 66-selector focused proof, second security and clean-state
  validation, and the later complete checks;
- the focused inventory contains exactly 66 unique selectors: 13 synthetic and 53
  adversarial, with no skip or expected-failure marker;
- both core-pin consumers agree with all three exact core identities;
- canonical record, capacity, containment, cleanup, no-network, and no-host-policy
  contracts remain unchanged and reconciled;
- Candidate 17's exact rejection and every earlier rejection or failed-attempt
  history remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent at review close.

## Independent review reconciliation

- PowerShell, security-contract, and command-inventory track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- regression fidelity and exact-entry track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`;
- identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- root exact-byte, mandatory-path, and counterfactual regression audit:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`.

The regression track and root independently established the same incomplete
regression guarantee. It is counted once. The two scoped approvals and all
positive static evidence cannot offset the P2 against an explicit correction
requirement.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. No runtime result,
`PASS_SYNTHETIC` result, or synthetic evidence exists. One independent track's
attempt to start the project interpreter for an isolated Python AST probe was
blocked because its external base interpreter was unavailable in that review
environment; no environment inspection or repair followed, and this tooling
limitation is not counted against the candidate.

Candidate 18 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, and 16 remain separately retired and must not be rerun.
Candidates 11 through 13, Candidate 15, and Candidate 17 remain rejected and must
never be executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
