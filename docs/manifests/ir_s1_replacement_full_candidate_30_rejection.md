# IR-S1 Replacement Full Candidate 30 — Independent Review Rejection

**Review date:** `2026-09-25`
**Independent-review completion:** `2026-09-25T21:39:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `6449eb21f506cbef20aec8f6763433c0ecabca1f`
**Reviewed parent:** `c3d429f91bc437916b012314e474a4957435c2fe`
**Reviewed tree:** `ab4b778ee82128f1637ff578ad2d1e6e669ca890`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review plus root audit and reconciliation
**Verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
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
| `src/mrie/doctor.py` | 39,614 | `863618E5B52F5102F7554608DF422AFFB129BEA3AF0FB31095D01FA1CEF875D5` |
| `tests/test_cli.py` | 12,444 | `52C65490CA6273D1B80CC8A9CC5DEE32579B2F9CE41174561360D0C03B9E35AE` |
| `tests/test_doctor.py` | 43,788 | `B0A9C77B7B5B38C0C26F1167B9A0024911F09FEDD64C6824E102F88906C35EED` |
| `tests/test_ir_s1_synthetic_gate.py` | 343,082 | `54DBB54B1462C2CC629715475C11F147EA549630527E890F0520F6FBAC96F10F` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`CA51F36689E9A222C81815992248A8CB7FEE50D2FF4FAAB9D7A8C3D4E29D73E5`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 30 must not be edited,
substituted, accepted, tested, or executed.

## P2 — ParamBlock attribute identity remains repinnably unbound

Candidate 30 binds the short PowerShell attribute spellings, ordered arguments,
and exact validation values, but it does not bind each attribute to its intended
resolved `System.Management.Automation` type. A parser-valid type declaration
after the exact ParamBlock can therefore shadow a short attribute name without
changing any ParamBlock byte.

The independent reviewer and root reproduced this minimal counterexample by
appending the following declaration to the exact coordinator:

```powershell
class ValidatePattern : System.Attribute {
    ValidatePattern([string] $value) {}
}
```

The mutated coordinator is 207,463 UTF-8 bytes at SHA-256
`E20514DDB38F74FEFC1DA081ACDE01D91A37884B8C5FF2E4C4A5099165242DB5`.
Windows PowerShell 5.1 parses it with zero errors. Candidate 30's exact runtime-
guard AST predicate returns `EXACT` with exit code zero and no stderr, while
`[ValidatePattern]` reflection changes from the intended
`System.Management.Automation.ValidatePatternAttribute` to unresolved `null`.
The normalized ParamBlock remains exactly 1,964 bytes at SHA-256
`9C4CCFECF2B6232209A1532E7B2827279E253DA6C87919FBB4B0AF736CD248B5`.
Equivalent parser-accepted shadows exist for `Parameter` and `CmdletBinding`.

The exact frozen coordinator contains no such declaration, and its full-file,
security, and ordered-manifest pins reject altered bytes today. This is P2, not
P1. After an otherwise legitimate repin, however, the claimed digest-independent
semantic proof would admit an attribute-identity change. Candidate 30 therefore
does not completely close Candidate 29's parameter-semantics defect.

## Reconciled positive static evidence

The following evidence does not offset the mandatory P2:

- the Candidate 29 cleanup defect is closed: the exact 143-name ordered module
  surface, all 55 top-level function bodies, transparent 31-function and
  23-function corpora, exact fixture, imports, decorators, defaults, dependency
  edges, and write surfaces reconcile;
- every one of the 31 cleanup counterfactuals is rejected by both the structural
  and outer predicates, including hook, alias, builtin/global shadow, code-swap,
  named-expression, and namespace-update cases;
- all six Candidate 30 ParamBlock value/flag counterfactuals return `INEXACT`
  after only the ParamBlock byte/hash rejection block is neutralized;
- all documented static fingerprints, 68 unique focused selectors, 37/76
  command inventories, 90% coverage floors, and no-omit policy reconcile;
- Python AST parsing, Windows PowerShell parser-only inspection, and locked Ruff
  lint and format checks passed; and
- Git whitespace checks passed, the checkout was clean, and both runtime-residue
  paths were absent.

## Candidate 31 correction boundary

The user's subsequent explicit instruction authorizes only a bounded Tier 3
Candidate 31 offline correction of this one P2. Candidate 31 must preserve all
five production/security candidate files and Candidate 30's complete cleanup
closure byte-identically; reject relevant `TypeDefinitionAst` surfaces and/or
bind `CmdletBinding`, `Parameter`, `ValidateSet`, and `ValidatePattern` to their
exact resolved built-in attribute identities; add parser-valid negative cases
for each demonstrated shadow; repin only changed static proof and governance
surfaces; and receive a new exact freeze and fresh independent review.

This continuation creates no test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, or Tier 1
authority.

## Review method and limitations

The review was strictly static and read-only. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption occurred.

Candidate 30 remains unexecuted, not accepted, and prohibited from execution.
