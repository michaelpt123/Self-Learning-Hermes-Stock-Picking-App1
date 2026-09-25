# IR-S1 Replacement Full Candidate 27 — Independent Rejection

**Review date:** `2026-09-25`
**Independent-review completion:** `2026-09-25T08:02:55-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `ff96ebbf301a912f02b2c50cabae66a6902af11b`
**Reviewed parent:** `64e9632885fdabe9652dcad3929fa6d4436d0978`
**Reviewed tree:** `38ab1276297672a852bcc4f533b6a49ed938463d`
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
| `src/mrie/doctor.py` | 38,906 | `E1ABD1F6A91B6EC6C8DBB94C4757016429EC6EBF7210EDCD8DBAEBE9759222CB` |
| `tests/test_cli.py` | 12,444 | `832C3457E37D6D54C2234FA1491C2C0F7929519FDD91F474EBD4E5199BE0BE6E` |
| `tests/test_doctor.py` | 41,997 | `9ACEC7C18B2BBFD4FD83EF4C3C7635D2B990FEEC02C7EDCA24A7CA8879AF0B0F` |
| `tests/test_ir_s1_synthetic_gate.py` | 101,754 | `04370365FC86E249D9FB3D8F5CCF61BC1DEB202A6B42DF3A4DEF98D10583CC52` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and root reconstructed exactly
1,175 UTF-8 bytes at SHA-256
`E368E6B91DCEEECA7196DA003BF90E9D9432D35D5D86B7566B5C5750D7C6C351`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Candidate 27
must not be edited, substituted, accepted, tested, or executed.

## P2 — runtime-path exact-source contract does not bind entry reachability

The exact production guard at
`scripts/invoke_ir_r1_offline_verification.ps1:176–199` is currently correct. It
compares both normalized runtime paths with the normalized expected Windows
PowerShell path through negated `OrdinalIgnoreCase` equality joined by `-or`,
throws the exact rejection, and performs all three executable-presence checks.
All nine named Candidate 27 counterfactuals are parser-valid and rejected.

The predicate at `tests/test_ir_s1_synthetic_gate.py:263–302`, however, extracts
only the bytes after `$script:retainedIdentityReuses = 0` and before
`function Assert-NoReparseChain`. It proves the exact text inside that slice but
does not prove that the slice's start anchor or its guard is reachable and
top-level from script entry.

Root and the independent runtime-guard track reproduced two direct parser-valid
counterfactuals. A top-level `return` immediately before the start anchor leaves
the predicate true and the 37-command inventory unchanged while making the
guard, throw, and presence checks unreachable. Opening `if ($false) {`
immediately before the anchor and closing it at end of file likewise leaves the
predicate true while placing the exact guard under a false statement block. The
existing `moved_below_top_level` and `unreachable` mutations alter only text
inside the extracted slice and do not cover either pre-anchor control-flow case.

Exact file pins reject an unrepinned change, but they do not preserve this
reachability property after a future legitimate repin. This is P2 rather than P1
because the exact frozen production guard is presently correct and reachable.

## P2 — cleanup AST contract does not bind reachability or failure propagation

The exact current cleanup at
`tests/test_ir_s1_boundary_adversarial.py:4246–4259` is failure-complete for
cleanup attempts. Its nested `finally` blocks attempt `wait()` after a
poll/kill failure, pipe cleanup after a wait failure, and `stderr.close()` after
a `stdout.close()` failure. The current outer try has no swallowing handler. All
eight named cleanup counterfactuals are parser-valid and rejected.

The predicate at `tests/test_ir_s1_synthetic_gate.py:305–340` finds one
top-level `ast.Try` anywhere in the test function and compares only that node's
`finalbody`. It does not bind the try's position or reachability from function
entry, and it does not require empty `handlers` or `orelse` fields.

Root and the independent cleanup/security track reproduced two parser-valid,
lint-clean counterfactuals that the predicate accepts. A bare `return` inserted
after the process is spawned at lines 4,193–4,200 but before the protected try
at line 4,201 makes every parametrized test return successfully without reaching
cleanup. Adding `except BaseException: pass` to the outer try leaves the compared
`finalbody` identical while swallowing the controlling test failure. Both
mutations preserve the predicate's sole-top-level-try and exact-finalbody checks.

These counterexamples are one consolidated P2 because they expose the same
incomplete outer-try control-flow contract. The exact current cleanup remains
correct; the mandatory regression does not preserve its reachability and
failure-propagation properties across a legitimate repin.

## Required correction boundary

Any Candidate 28 proposal requires new explicit user direction and must remain a
bounded offline correction. At minimum it must:

1. bind the runtime guard's structural position and reachability from script
   entry, not only the text after an internal anchor;
2. reject pre-anchor return/exit, surrounding false or conditional blocks,
   swallowing traps or handlers, and equivalent control-flow bypasses while
   preserving the exact operands, negations, comparison mode, `-or`, throw, and
   executable-presence checks;
3. bind the cleanup outer try's position immediately after process creation,
   require that it is reached with no intervening early return, and require
   empty `handlers` and `orelse` in addition to the exact nested finalbody;
4. add negative counterfactuals for post-spawn/pre-try return and a swallowing
   outer handler, alongside the existing eight cleanup counterfactual classes;
5. preserve the exact current production runtime guard, cleanup implementation,
   doctor-result block, deterministic doctor harness, security/no-egress,
   coverage, omission, selector, command-inventory, and authority boundaries;
6. update every affected identity and fingerprint, advance the candidate/status
   labels, and create a distinct exact freeze; and
7. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution-authorization decision.

This rejection does not authorize Candidate 28 correction or any execution.

## Reconciled positive static evidence

The following positive evidence does not offset either P2:

- all exact Git, worktree, byte, mode, and manifest identities reconciled;
- Candidate 25's failed-attempt evidence and Candidate 26's freeze and rejection
  remain byte-preserved with their authority and evidence limits unchanged;
- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell parser-only inspection returned zero errors for all four
  PowerShell candidate files;
- locked Ruff lint and format checks passed for all five Python candidate files;
- all ten frozen surfaces independently reconciled to their documented byte
  counts and SHA-256 values;
- the focused inventory remains exactly 68 unique selectors: 15 synthetic plus
  53 adversarial, with no selected skip, xfail, import-skip, or deselection
  surface added;
- coordinator and broker command inventories reconcile exactly to 37 and 76
  allowed commands, with no unresolved command AST;
- `scripts/check.ps1` retains both 90% coverage floors and branch coverage,
  while `scripts/check.ps1` and `pyproject.toml` add no omission policy;
- the coordinator, broker, and complete check script are byte-identical to
  Candidate 26; no forbidden network, live-data, `M:`, elevation, or real
  host-policy surface was added;
- all 22 doctor governance anchors reconcile, the timeline was append-only, and
  no acceptance or execution record exists; and
- Git whitespace validation passed, the reviewed checkout was clean, and both
  runtime-residue paths were absent.

## Independent review reconciliation

- exact identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- runtime-guard closure and counterfactual-regression track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`;
- cleanup, security, no-egress, pins, selectors, and regression-fidelity track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`; and
- root exact-byte, semantic, control-flow, and counterfactual reconciliation:
  `REJECT / ZERO_P1 / TWO_P2 / ZERO_P3`.

The two rejecting tracks and root independently established the corresponding
defects. Each defect is counted once. Scoped approval and positive evidence
cannot offset a mandatory P2 under Candidate 27's frozen all-findings-reject
rule.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate entry path, contract
behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No runtime result, `PASS_SYNTHETIC` result, or synthetic
evidence exists. Static parsing, in-memory text/hash/AST/counterfactual analysis,
locked Ruff checks, selector reconciliation, and read-only Git inspection did
not invoke candidate behavior.

Candidate 27 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, 21, 24, and 25 remain separately retired and must not
be rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20,
22, 23, 26, and 27 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, live raw/private or `M:`
access, dependency/environment change, elevation/UAC, real firewall/filter/BFE/
service/profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase
6–11 action, offline execution authority, or Tier 1 authority creation or
consumption occurred.
