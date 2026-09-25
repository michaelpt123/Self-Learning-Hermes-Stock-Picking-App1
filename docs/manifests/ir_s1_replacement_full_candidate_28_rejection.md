# IR-S1 Replacement Full Candidate 28 — Independent Rejection

**Review date:** `2026-09-25`
**Independent-review completion:** `2026-09-25T10:56:35-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `38d84c39ace332002ee376619f77dfb9664a026e`
**Reviewed parent:** `7010ba1751513e5e0fefc9bb28072bd0819d5067`
**Reviewed tree:** `ed59556a47d34edef7546f915a87e1526162cef6`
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
| `tests/test_ir_s1_boundary_adversarial.py` | 199,841 | `715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 234,527 | `B19CCA643CC13DB00F4FF3D1FBC1C0A5D414DC3DEB1E06D99C48F522CAD34321` |
| `src/mrie/doctor.py` | 39,156 | `FF337BF84D5850EB65CCA8B0E820084AF3472329C3116A79D0AC6F5EF1FD451A` |
| `tests/test_cli.py` | 12,444 | `330ADB34A0C7F08EE76284B5889583107E3119FB7759442709357C9486F5E9AA` |
| `tests/test_doctor.py` | 42,594 | `A71CA9864C92467E3DA5031404B852CAC8C76C2B45FA636BB9E9918AD1E3B341` |
| `tests/test_ir_s1_synthetic_gate.py` | 111,575 | `C4CE7E6D5A92FFB8CFB3F9EC9D91FC70E661A954CCF8C2769DB6D86A6FE6DE87` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and root reconstructed exactly
1,175 UTF-8 bytes at SHA-256
`E8FDEC060C15BE7AF1565DC4130ABB868A99E1E382F19EF369219E6CD735DA1D`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Candidate 28
must not be edited, substituted, accepted, tested, or executed.

## P2 — pre-anchor runtime grammar remains repinnably bypassable

The exact production coordinator and its runtime-path guard are currently
correct and reachable. The guard compares both normalized runtime operands with
the expected Windows PowerShell path using negated `OrdinalIgnoreCase` equality,
the required `-or`, the exact rejecting throw, and all three executable-presence
checks. The Candidate 28 source-prefix pin and direct-root anchor checks also
match the exact frozen bytes.

The parser program in `tests/test_ir_s1_synthetic_gate.py`, however, treats only
script-scope `return`, `exit`, `break`, `continue`, and swallowing traps as
pre-anchor bypasses. It does not constrain the remaining pre-anchor statements
to a fall-through grammar and does not reject equivalent termination or
nontermination surfaces.

Root and the independent runtime-regression track reproduced three direct,
same-slot replacements of root statement 71 while the retained-reuse anchor
remained the direct root statement at index 72. Each mutation parsed without
errors and the Candidate 28 AST predicate returned `EXACT`:

- `throw "guard unreachable"`, with a 7,142-byte normalized startup prefix at
  SHA-256 `68072C345B6C565993BFB95C1B0B6E5CF4F5E6B71A25A52F767A88A7E578CD86`;
- `while ($true) { }`, at SHA-256
  `C93D8E55FA92D1ABFF767C9A7091D691940533241FF5105678D838919FBF53CD`; and
- `[Environment]::Exit(0)`, at SHA-256
  `F4FF73A10140633DD999EB1C98ACABAB2147D65DB9E665A0F5B8BB8801780E99`.

The separate exact startup-prefix digest rejects these altered bytes today, but
a future legitimate repin would admit the unreachable guard because the AST
contract itself reports `EXACT`. Candidate 28's named environment-exit mutation
was rejected only because it inserted a root statement and shifted the anchor;
it did not prove recognition of the method invocation. This is P2 rather than
P1 because the exact frozen production entry path is presently correct and
reachable.

## P2 — cleanup contract does not bind decorators or callable signature

The exact current parent-death test body remains failure-complete. Candidate 28
correctly binds its launch prefix, immediate outer try, absence of returns and
swallowing paths, and exact nested cleanup `finalbody`.

The predicate `_parent_death_cleanup_contract_is_exact`, however, starts at the
`FunctionDef` body and ignores `decorator_list`, callable arguments, and return
annotation. Python's function source segment used by the frozen fingerprint also
starts at `def` and excludes decorator lines.

The independent cleanup track and root reproduced a parser-valid, locked-Ruff-
clean mutation that inserted a typed no-op decorator immediately below the
existing `@pytest.mark.parametrize(...)` decorator. The decorator returned a
same-signature wrapper without invoking the target function. The module binding
and all four parametrized selectors remained available, but every case could
return without launching the child, entering the outer try, or attempting
cleanup. Despite that bypass:

- `_parent_death_cleanup_contract_is_exact` returned true;
- the exact parent-death function fingerprint remained 3,151 UTF-8 bytes at
  SHA-256 `A52AEF5EE35B6B5A7DA91D309711CE00BB0AA9BBF3B5D752B869C9F28C7CD1BC`;
- selector and skip surfaces remained unchanged; and
- the mutation remained statically parser- and Ruff-valid.

An exact file pin rejects the altered file today, but a future legitimate repin
would admit a silent no-op parent-death regression. This is P2 rather than P1
because Candidate 28's exact frozen function has only the intended parametrize
decorator and the intended three-argument callable signature.

## Required Candidate 29 correction boundary

The user's later explicit Candidate 29 direction authorizes only a bounded
offline correction of these two P2 findings. At minimum Candidate 29 must:

1. preserve the production coordinator and exact runtime guard bytes;
2. make the runtime AST contract certify an explicitly restricted, fall-through
   pre-anchor grammar and reject root or descendant termination, nontermination,
   method-invocation, dynamic-scriptblock, and equivalent bypass surfaces;
3. add same-slot and assignment-wrapped parser-valid counterfactuals and assert
   the AST predicate itself returns `INEXACT`, independently of the prefix hash;
4. bind the parent-death test's exact sole parametrize decorator, exact typed
   three-argument signature, and return annotation in addition to its body;
5. add a parser-valid typed no-op decorator counterfactual that preserves the
   body fingerprint and selector surface but is rejected by the corrected
   predicate;
6. preserve the exact production cleanup, doctor-result block, deterministic
   doctor harness, security/no-egress, coverage, omission, selector,
   command-inventory, and authority boundaries;
7. update every affected identity and fingerprint and create a distinct exact
   freeze using static/parse-only verification; and
8. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution-authorization decision.

The authorization creates no test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, or Tier 1
authority.

## Reconciled positive static evidence

The following positive evidence does not offset either P2:

- all exact Git, worktree, byte, mode, and manifest identities reconciled;
- Candidate 25's failed-attempt evidence and Candidates 26 and 27's rejection
  records remain byte-preserved with their authority limits unchanged;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- all twelve frozen surfaces reconciled to their documented byte counts and
  SHA-256 values;
- all 29 named Candidate 28 counterfactuals parsed and were rejected by the
  combined Candidate 28 contract;
- the focused inventory remains exactly 68 unique selectors: 15 synthetic plus
  53 adversarial, with no selected skip, xfail, import-skip, or deselection;
- coordinator and broker command inventories reconcile exactly to 37 and 76
  allowed commands, with no unresolved command AST;
- both 90% coverage floors, branch coverage, and the no-omit policy remain
  unchanged;
- the coordinator, broker, complete check script, security script, and
  adversarial test retain their frozen identities; and
- Git whitespace validation passed, the reviewed checkout was clean, and both
  runtime-residue paths were absent.

## Independent review reconciliation

- exact identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- runtime-guard reachability and counterfactual-fidelity track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`;
- cleanup, security, no-egress, pins, selectors, and regression-fidelity track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`; and
- root exact-byte, semantic, control-flow, and counterfactual reconciliation:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`.

Each defect is counted once. Scoped approval and positive evidence cannot offset
a mandatory P2 under Candidate 28's frozen all-findings-reject rule.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate entry path, contract
behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result, `PASS_SYNTHETIC` result, or synthetic
evidence exists. Static parsing, in-memory text/hash/AST/counterfactual analysis,
locked Ruff checks, selector reconciliation, and read-only Git inspection did
not invoke candidate behavior.

Candidate 28 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, 21, 24, and 25 remain separately retired and must not
be rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20,
22, 23, 26, 27, and 28 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, live raw/private or `M:`
access, dependency/environment change, elevation/UAC, real firewall/filter/BFE/
service/profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase
6–11 action, offline execution authority, or Tier 1 authority creation or
consumption occurred.
