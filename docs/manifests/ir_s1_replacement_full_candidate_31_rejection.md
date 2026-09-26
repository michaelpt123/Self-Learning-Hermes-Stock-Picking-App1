# IR-S1 Replacement Full Candidate 31 — Independent Review Rejection

**Review date:** `2026-09-26`
**Independent-review completion:** `2026-09-26T01:18:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `ffacf94902b4c38d81bffdf094e36fc1bbb5ff1c`
**Reviewed parent:** `6449eb21f506cbef20aec8f6763433c0ecabca1f`
**Reviewed tree:** `73fa03747960b8e7cf64b3e455f02fd07b37b826`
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
| `src/mrie/doctor.py` | 39,841 | `BD732F88A550DB072611B1B35BE8D842B87D6E436C75D02114F78E46720BEBD1` |
| `tests/test_cli.py` | 12,444 | `00CD63216BF76E6392B597BAE507A12A1B12ECA5A3309A26711C6B9EE8DC3DFF` |
| `tests/test_doctor.py` | 44,385 | `95FFF3E2F31A8248D28FCAB7F2474C82EA07CA79A236FD043C4CB749B7F2758F` |
| `tests/test_ir_s1_synthetic_gate.py` | 345,531 | `FA6AF13DD2E1265875DCF7172737AE2050665558816D2E0A27A0803824C1E80A` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`CAF09915F13CF7D06E47D621B1F3EDF21D60403BAA45F03A7D1F9D820F9D4F65`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 31 must not be edited,
substituted, accepted, tested, or executed.

## P2 — broker attribute identity remains repinnably unbound

Candidate 31 rejects every `TypeDefinitionAst` and verifies exact resolved
built-in attribute identities only in the coordinator-specific runtime AST
proof. The broker also uses short `CmdletBinding`, `Parameter`, `ValidateSet`,
and `ValidateNotNullOrEmpty` attribute names, but the shared
`Test-IrS1EntryContracts` security predicate neither rejects broker type
definitions nor verifies those resolved attribute identities.

The independent review reproduced a parser-valid broker counterexample by
appending:

```powershell
class ValidateSet : System.Attribute {
    ValidateSet([string] $value) {}
}
```

The mutation parses with zero errors, leaves the three broker parameter names,
the exact 285-byte normalized ParamBlock SHA-256
`93DAD67F22C69CF21E2726109400E50BEFC3EAE27D0D6F1EFE6825DCC5F79FDF`,
and the 76-command inventory unchanged, but changes the short `ValidateSet`
reflection result from the intended built-in type to unresolved `null`.

The exact frozen broker contains no shadow and its full-file and manifest pins
reject changed bytes today. This is P2, not P1. After an otherwise legitimate
broker repin, however, the digest-independent security predicates would admit
the semantic shadow. Candidate 31 therefore does not fully extend Candidate
30's attribute-identity correction across both protected PowerShell entry paths.

## Reconciled positive static evidence

The following evidence does not offset the mandatory P2:

- the exact commit, parent, tree, nine file identities, 1,175-byte manifest, all
  eighteen declared fingerprints, and clean worktree reconciled;
- the coordinator rejects its nine pin-neutralized semantic counterfactuals,
  and no coordinator source-level type, namespace, assembly, alias, or
  accelerator bypass was found;
- the complete 143-name, 55-function cleanup closure and all 31 cleanup
  counterfactuals reconciled;
- the 68-selector, 37/76-command, 90% coverage, no-omit, no-egress, append-only
  timeline, governance, and residue boundaries reconciled; and
- Python AST parsing, Windows PowerShell parser-only inspection, locked Ruff
  lint/format checks, and Git whitespace checks passed.

## Candidate 32 correction boundary

The user's subsequent explicit instruction authorizes recording this rejection
and only a narrowly bounded Tier 3 Candidate 32 offline correction extending
the same type-definition and resolved-built-in attribute protection and
regression coverage to the broker.

Candidate 32 must preserve the exact coordinator, broker, adversarial test,
runtime guard, ParamBlocks, and cleanup behavior; harden the shared static entry
contract for both PowerShell entry paths; cover `CmdletBinding`, `Parameter`,
`ValidateSet`, `ValidatePattern`, and broker-only `ValidateNotNullOrEmpty`;
include parser-valid broker shadow regressions; repin only affected static proof
and governance surfaces; and receive a new exact freeze and fresh independent
review.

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

Candidate 31 remains unexecuted, not accepted, and prohibited from execution.
