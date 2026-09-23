# IR-S1 Replacement Full Candidate 18 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T20:24:04-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 18 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize Candidate 18’s narrow offline security-contract correction, regression expansion, repinning, and exact freeze`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`4041C83B0625F550F25B162F073804386B67FA772D1C1156BE2D18ADE037BBCA`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 17 rejection preserved

Candidate 17 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`B25C2467A9F430FD2D93DD45C4F9F536C3EC19163925E9C0EADC95121ECC54E4`.
Its exact rejection remains governed by
[`ir_s1_replacement_full_candidate_17_rejection.md`](ir_s1_replacement_full_candidate_17_rejection.md).
Candidate 17 was not edited, substituted, accepted, executed, or represented as
synthetic proof. Candidates 9, 10, 14, and 16 remain separately retired after
failed exact attempts and must not be rerun. Candidates 11 through 13, Candidate
15, and Candidate 17 remain rejected and must never be executed.

## Candidate 18 narrow correction

1. `Test-IrS1EntryContracts` now compares the exact parameter sequence instead of
   only a sorted parameter set, making the reviewed `UnexpectedArguments`
   parameter provably final.
2. The security contract requires exactly one final `UnexpectedArguments`
   parameter with one `[Parameter]` attribute, exactly the named
   `ValueFromRemainingArguments = $true` argument, exactly one `[object[]]` type
   constraint, and exactly the empty `@()` array-expression default.
3. The contract rejects every parameter alias, every second or displaced
   remaining-arguments attribute, and every AST reference to the automatic
   `$args` variable. The reviewed final parameter is the only catch-all input
   surface.
4. The exact rejection guard must be the third top-level executable statement,
   before root or state construction. Its sole condition is
   `$UnexpectedArguments.Count -ne 0`, and its sole body statement throws the
   exact `Unexpected positional arguments are prohibited.` message.
5. The two contradictory Candidate 17 text predicates were removed. The new
   focused regression binds `scripts/security_check.ps1` itself to the AST-backed
   contract and requires both stale predicates to remain absent.
6. The focused selector inventory expands from 65 to 66 unique selectors: 13
   synthetic-gate selectors and the unchanged 53 adversarial selectors. Candidate
   labels advance to Candidate 18 without adding a lifecycle scenario or weakening
   any existing assertion.
7. Renaming the adversarial exact-registry test changed that file's identity. Its
   byte count and SHA-256 are repinned consistently in the security gate and the
   synthetic static consumer. The coordinator and broker bytes and their exact
   37/76 command allowlists remain unchanged.
8. Doctor, CLI, and governance status preserve Candidate 17's rejection and every
   earlier rejection or failed-attempt boundary while requiring Candidate 18's
   pending-review, unexecuted, not-accepted, and not-executable status.

No canonical serializer, known answer, coverage threshold, omission rule, record
contract, schema, scenario, production capacity maximum, containment rule,
cleanup rule, no-network boundary, no-host-policy boundary, or authority boundary
was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- a Windows PowerShell 5.1 AST-only audit reconciled both exact entry parameter
  sequences, the final attribute/type/default contract, complete `$args` absence,
  the exact pre-state rejection guard, and the unchanged 37 coordinator and 76
  broker command inventories with zero unresolved command ASTs;
- Python AST parsing succeeded for all five Python candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the focused inventory contains exactly 66 unique selectors: 13 synthetic and 53
  adversarial selectors;
- the stale `$args.Count` acceptance predicate and the stale blanket
  `ValueFromRemainingArguments` rejection predicate are absent from the security
  gate;
- both exact static consumers contain the same three frozen core identities, and
  their byte counts and SHA-256 values match the candidate files;
- `git diff --check` passed; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent.

No pytest test, PowerShell project script, security or quality gate, doctor
command, entry path, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle was executed. Candidate 18 therefore has no runtime result and
no `PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 18 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any
Candidate 18 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
