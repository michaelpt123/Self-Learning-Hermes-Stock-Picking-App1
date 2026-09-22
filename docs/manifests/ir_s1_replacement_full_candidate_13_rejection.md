# IR-S1 Replacement Full Candidate 13 — Independent Rejection

**Review date:** `2026-09-22`
**Governance recording date:** `2026-09-22`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed candidate commit:** `25095dc669cbea074c159cb7ba153204593f140b`
**Candidate parent:** `9c282dd056eb7a170ca161b61a0afe40522778e9`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_PROJECT_SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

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

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. It is exactly 1,174 bytes at SHA-256
`F80E4FF3D59732756FBF31EAEEC2325A1F5EB992AEBA4672579BFEB52938DC1D`.
The verdict applies only to these exact bytes.

## P1 — the mandatory inventory regression cannot transport a path with spaces

`tests/test_ir_s1_synthetic_gate.py` invokes Windows PowerShell with `-Command`,
the parser program, and the project file path as a trailing process argument. The
parser program reads `$args[0]`. Under the exact Windows PowerShell invocation,
the trailing space-containing path is parsed as additional command text rather
than becoming `$args[0]`: the review's harmless argument-shape probe returned
`$args.Count == 0`, then failed while trying to execute the path text.

The mandatory `test_ir_s1_mode_is_propagated_through_security_gate` calls this
helper for both exact PowerShell entry paths and requires return code zero before
comparing the 37/76 command inventories. The frozen 63-selector focused inventory
includes that test. Candidate 13 therefore cannot complete its mandatory focused
proof, regardless of the correctness of its raw AST inventory logic. This is a
blocking P1.

## Reconciled positive evidence and limitations

This positive evidence does not offset or downgrade the finding:

- all nine reviewed identities and the ordered manifest reconciled exactly;
- the coordinator has 37 distinct named command ASTs and the broker has 76, with
  zero unresolved command ASTs and exact equality to their security allowlists;
- the broker capacity dispatch is static and preserves the sample, batch, and
  retained-handle cap-plus-one predicates;
- all three canonical serializers remain whitespace-normalized equivalents;
- all four canonical known answers and frozen registry identities reconcile;
- both exact core-pin consumers agree with the three live core identities;
- the focused inventory contains exactly 63 unique existing selectors;
- statement and branch coverage thresholds remain 90%, with no omission added;
- Python and PowerShell parsing passed; and
- the worktree was clean and `reports/ir-s1-boundary` plus
  `.mrie-coverage-check.json` were absent at review close.

The review was static and read-only. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate function, coordinator, broker,
fake backend, synthetic child, or rehearsal lifecycle ran. No `PASS_SYNTHETIC`
result or runtime evidence exists. The harmless generic Windows PowerShell
argument-shape probe did not invoke a project script.

## Disposition and authority boundary

Candidate 13 is rejected, unexecuted, not accepted, and must never be executed.
Candidates 9 and 10 remain separately retired and must not be rerun. Candidates
11 and 12 remain rejected and must never be executed.

Replacement Candidate 14 must transport the parse path through a mechanism safe
for Windows PowerShell and paths containing spaces, add a dedicated
argument-transport regression, preserve all existing exact-entry and lifecycle
contracts, update every affected byte-count/SHA-256 pin and candidate label, form
a distinct exact freeze, receive fresh independent exact-byte review, and receive
new explicit user acceptance before execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
