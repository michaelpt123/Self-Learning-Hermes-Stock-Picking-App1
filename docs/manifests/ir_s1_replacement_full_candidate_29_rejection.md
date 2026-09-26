# IR-S1 Replacement Full Candidate 29 — Independent Rejection

**Review date:** `2026-09-25`
**Independent-review completion:** `2026-09-25T17:50:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `c3d429f91bc437916b012314e474a4957435c2fe`
**Reviewed parent:** `5d8c9312b84b01abe703738b4f89d4f118ddfb87`
**Reviewed tree:** `1ad69eb7a9d1dc93358aec8995683fbc809abf8f`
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
| `src/mrie/doctor.py` | 39,387 | `02F23361E127ABAB2C867EDD92A0803269F919FA40169757CA839BC5B24E3923` |
| `tests/test_cli.py` | 12,444 | `B88D846E4B3C45ED834E78ABCCCAA3A5B26B89D88AF0F74155261C6C2F47F8E8` |
| `tests/test_doctor.py` | 43,191 | `E1E3776CAFE49EAB297BF945F2E85EFF6F7D4A645EE8D875155A29964E708854` |
| `tests/test_ir_s1_synthetic_gate.py` | 232,841 | `775311F070A517BCD5E966E6CD93D88ECEF0B6834298FC9677D621D7AB9AE900` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and root reconstructed exactly
1,175 UTF-8 bytes at SHA-256
`CD6510FA1A6D44535E35BC8E343905593B9B28533DAEF13EC61182EDD3BF65DC`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Candidate 29
must not be edited, substituted, accepted, tested, or executed.

## P2 — parameter validation semantics remain repinnably bypassable

Candidate 29 independently binds parameter names, static types, attribute class
names, defaults, and the exact normalized coordinator `ParamBlock` byte count and
SHA-256. It does not independently bind the values inside `ValidateSet` and
`ValidatePattern`, or the named arguments inside each `Parameter` attribute.

The independent parameter-semantics track and root reproduced a direct mutation
of the Mode validation from `REHEARSE_TOOL` to `NEVER`. The mutated ParamBlock is
1,956 bytes at SHA-256
`BA997811C49D0959B99B219EF5CDE625DB8C88785C5496435F0F4587AECAB167`.
The unmodified Candidate 29 parser reports `INEXACT` only because the separately
repinnable ParamBlock byte count and digest changed. After changing only those
two expected pin values to the mutated identity, the same parser reports
`EXACT` even though the entry contract no longer accepts the authorized mode.

Equivalent validation-value, pattern, and parameter-flag drift therefore lacks
a digest-independent semantic regression. This is P2 rather than P1 because the
exact frozen Candidate 29 ParamBlock and production entry behavior are correct.

## P2 — cleanup closure does not bind the complete module-level namespace

Candidate 29 binds the exact current adversarial-module AST and independently
binds the 31-function proof closure, session fixture, 32 protected definitions,
66 dependency edges, and Attribute/Subscript write surfaces. The structural
predicate nevertheless permits additional ordinary module-level assignments and
undecorated functions outside that protected closure. It also permits unprotected
global/builtin shadows and pytest collection hooks after a legitimate outer AST
digest repin.

The cleanup track and root reproduced two representative bypasses while the
digest-independent structural predicate returned true:

- a selective module-level `sorted` shadow that returns an empty sequence for
  recorded integer process identifiers, silently skipping the child/process
  exit loop in `_assert_recorded_processes_exited`; and
- module-level pytest collection-hook substitution, including an indirect
  `pytest_generate_tests` code swap, that can prevent the governed parent-death
  cases from running while leaving the protected proof closure unchanged.

The exact outer module AST digest rejects these altered bytes today. After an
otherwise legitimate digest repin, however, the structural proof would admit
the new module namespace and the cleanup assurance could be bypassed. These are
one P2 defect class, not separate findings, because both arise from the same
incomplete module-level binding surface. The exact frozen production cleanup is
currently correct.

## Required Candidate 30 correction boundary

The user's subsequent continuation authorizes only a bounded Tier 3 offline
correction of these two P2 findings. At minimum Candidate 30 must:

1. preserve all five production/security candidate files byte-identically;
2. bind every parameter's exact ordered attributes, named `Parameter` argument,
   type-constraint spelling, validation class, and ordered validation values
   independently of the ParamBlock byte/hash pin;
3. add pin-neutralized, parser-valid negative cases for Mode, Scenario, pattern,
   parameter-flag, delimiter-collision, and remaining-arguments drift;
4. bind the exact ordered complete module-level assignment/function namespace,
   require distinct simple assignment targets, reject Global, Nonlocal, and
   named-expression binding surfaces, and transparently bind every remaining
   top-level function body outside the existing proof closure and fixture;
5. add direct structural counterfactuals for builtin shadowing, direct and
   aliased collection hooks, nested global rebinding, named-expression
   rebinding, and in-place module-namespace mutation;
6. preserve the exact production cleanup, doctor-result block, deterministic
   doctor harness, no-egress surface, selector and command inventories, coverage
   floors, omission policy, and authority boundaries;
7. update every affected identity and fingerprint and create a distinct exact
   freeze using static/parse-only verification; and
8. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution-authorization decision.

The continuation creates no test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, or Tier 1
authority.

## Reconciled positive static evidence

The following positive evidence does not offset either P2:

- all exact Git, worktree, byte, mode, tree, and manifest identities reconciled;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- all seventeen frozen surfaces reconciled to their documented byte counts and
  SHA-256 values;
- all 34 runtime and 25 cleanup named counterfactuals parsed and returned their
  documented rejection states under the frozen Candidate 29 contracts;
- the focused inventory remained exactly 68 unique selectors: 15 synthetic plus
  53 adversarial, with no selected skip, xfail, import-skip, or deselection;
- coordinator and broker command inventories remained exactly 37 and 76 allowed
  commands, with no unresolved command AST;
- both 90% coverage floors, branch coverage, and the no-omit policy remained
  unchanged;
- the coordinator, broker, adversarial test, check script, and security script
  retained their frozen identities; and
- Git whitespace validation passed, the reviewed checkout was clean, and both
  runtime-residue paths were absent.

## Independent review reconciliation

- exact identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- parameter and entry-surface semantic track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`;
- cleanup, security, no-egress, pins, selectors, and regression-fidelity track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`; and
- root exact-byte, semantic, control-flow, and counterfactual reconciliation:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`.

Each defect is counted once. Scoped approval and positive evidence cannot offset
a mandatory P2 under Candidate 29's frozen all-findings-reject rule.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate entry path, contract
behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result, `PASS_SYNTHETIC` result, or synthetic
evidence exists. Static parsing, in-memory text/hash/AST/counterfactual analysis,
locked Ruff checks, selector reconciliation, and read-only Git inspection did
not invoke candidate behavior.

Candidate 29 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, 21, 24, and 25 remain separately retired and must not
be rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20,
22, 23, and 26 through 29 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, live raw/private or `M:`
access, dependency/environment change, elevation/UAC, real firewall/filter/BFE/
service/profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase
6–11 action, offline execution authority, or Tier 1 authority creation or
consumption occurred.
