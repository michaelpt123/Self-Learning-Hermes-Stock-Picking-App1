# IR-S1 Replacement Full Candidate 13 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T06:53:17-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 13 — Unexecuted Static Candidate`
**User direction:** `yes let's continue with the next step`, referring to the proposed Candidate 13 offline entry-contract correction, regression, documentation correction, repinning, and exact freeze
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `F7674C90FC28FCF011DE299AF775FD778FEB315589BC03BDC0D5238C3F3D02DD` |
| `scripts/check.ps1` | 19,760 | `C62AAE8B1687D6C950E25799793AF07082D3248C1BA36E86499F52573B825609` |
| `scripts/security_check.ps1` | 222,278 | `983F8CEDDA5D47891380C9616CB4FCCEB6BF325F1D02CA5D96177D1AF09FE108` |
| `src/mrie/doctor.py` | 37,373 | `8C3846D7E53C5A5A830597C0CC87E490301A34305025B2F32410374381316F62` |
| `tests/test_cli.py` | 12,444 | `6F857043D813D04F2353B359614CE0C6F8E671C7176A2D124A372A4BEE03D75B` |
| `tests/test_doctor.py` | 38,145 | `70876A350FCC3D18AFFB52D51BBC7B9BC33EDDA8DF848F4FD8155CAF4AA83F71` |
| `tests/test_ir_s1_synthetic_gate.py` | 41,972 | `F479EF8F589941A942F79B25E127B2C29158295703B52678A95B8353FC2C81F4` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`F80E4FF3D59732756FBF31EAEEC2325A1F5EB992AEBA4672579BFEB52938DC1D`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 12 history preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
Candidate 10 remains separately `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.
Candidate 11 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`95D4F9299A746BC3AD335A1828FD198F1216F97D8B92C978336466502BF29E88`.
Candidate 12 remains `REJECTED / ONE_P1 / ZERO_P2 / ONE_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`E3AA4D80C086963C4ADAE1607FEB4D90D17C4A69EA12180BEDE8A9757E7CF9E6`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 13 correction

1. The coordinator allowlist removes unused `ConvertTo-Json` and adds the actual
   `Get-FileSha256` and `Where-Object` commands. It now contains exactly the 37
   distinct parsed coordinator command names.
2. The broker allowlist removes unused `ConvertTo-Json`. It now contains exactly
   the 76 distinct parsed broker command names.
3. The broker's dynamic `& $attempt.Action` capacity dispatch is replaced by three
   explicit static calls. The parsed broker contains zero unresolved command ASTs
   while preserving the same sample, batch, and retained-handle cap-plus-one
   predicates and rejection flags.
4. The command-inventory regression collects raw `CommandAst` objects, rejects any
   null `GetCommandName()` result before projecting names through the PowerShell
   pipeline, and freezes the reconciled 37/76 inventory cardinalities.
5. Candidate labels and exact selectors advance to Candidate 13. The focused
   inventory remains exactly 63 unique selectors.
6. The broker and adversarial-test identities are repinned in both exact static
   consumers. Every downstream nine-file identity is newly frozen.
7. Doctor and CLI status preserve Candidate 9 and Candidate 10's retired
   boundaries and Candidates 11 and 12's rejections while requiring Candidate
   13's pending-review, unexecuted, not-accepted, and not-executable boundary.
8. The stale Candidate 12 authority heading in `docs/PROJECT_MEMORY.md` is made
   explicitly historical without weakening Candidate 12's rejection or Candidate
   13's no-execution boundary.

No known answer, serializer, coverage threshold, omission rule, record contract,
schema, scenario, capacity limit, containment rule, authority boundary, or
prohibited-action check was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell AST parsing returned zero errors for all four PowerShell
  candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the coordinator inventory reconciled to 37 allowed and 37 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the broker inventory reconciled to 76 allowed and 76 actual distinct named
  commands, with zero unresolved command ASTs and zero differences;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- the focused inventory contained exactly 63 unique selectors and included each
  renamed or expanded regression exactly once;
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle was
executed. Candidate 13 therefore has no runtime result and no `PASS_SYNTHETIC`
evidence.

## Review and execution boundary

Candidate 13 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
13 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
