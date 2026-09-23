# IR-S1 Replacement Full Candidate 19 — Exact Static Freeze

**Freeze date:** `2026-09-22`
**Freeze preparation timestamp:** `2026-09-22T21:44:58-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 19 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize Candidate 19’s narrow offline regression correction, repinning, and exact refreeze`
**Preparation type:** bounded Tier 2/3 offline regression correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5E39815F1A513BFB482C2A7D5DE3E4C76713581CAC01704A9398E9D0613999D8` |
| `scripts/check.ps1` | 20,081 | `FC7412E103334C037D3B8A826AA70BABDCB703EAEB09A0AD309CE6CCF8E99EFF` |
| `scripts/security_check.ps1` | 231,675 | `EF706FF53FB70174793170140C7CF2A94179F4CDDD7AC349D95164711E56CFD1` |
| `src/mrie/doctor.py` | 37,777 | `33FD5823693749076204D9C7D52FF3D4248A57C28258B0612302719DBFCCDC27` |
| `tests/test_cli.py` | 12,444 | `63110386179BB867A3A7C4C0C20246E34F8DC8781E29FA0E5D92810FB9E51182` |
| `tests/test_doctor.py` | 38,549 | `EF0E19FD57C384B21AB518767AE0B76CF7A625A32BB77CD680AABA2B1737E428` |
| `tests/test_ir_s1_synthetic_gate.py` | 59,359 | `9020B322751E9BEA2AF94D9F9ECD0DC26F18B78AD79E2EC3D05179651BB3B8DC` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`0281E5FF858FA330016EC9D9E3501D1BE0DC04A15A937EB95B6B8000746B828F`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 18 rejection preserved

Candidate 18 remains `REJECTED / ZERO_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`4041C83B0625F550F25B162F073804386B67FA772D1C1156BE2D18ADE037BBCA`.
Its exact rejection remains governed by
[`ir_s1_replacement_full_candidate_18_rejection.md`](ir_s1_replacement_full_candidate_18_rejection.md).
Candidate 18 was not edited, substituted, accepted, executed, or represented as
synthetic proof. Candidates 9, 10, 14, and 16 remain separately retired after
failed exact attempts and must not be rerun. Candidates 11 through 13, Candidate
15, Candidate 17, and Candidate 18 remain rejected and must never be executed.

## Candidate 19 narrow regression correction

1. The replacement regression extracts and SHA-256-pins the complete 25,035-byte
   `Test-IrS1EntryContracts` production function at
   `BA3B39F9F15B57D3587A453F35ED9F62B74784AB05B620576665481903E3A91B`.
   Removal or alteration of any validator branch therefore invalidates the test.
2. The same regression requires exactly one mandatory
   `Test-IrS1EntryContracts` invocation and binds its order after canonical known
   answers and before clean-state validation. It also pins the complete security
   script at SHA-256
   `EF706FF53FB70174793170140C7CF2A94179F4CDDD7AC349D95164711E56CFD1`,
   so a differently written rejecting predicate anywhere in that script cannot
   coexist with a passing focused regression.
3. A test-only isolated behavior harness is derived from the exact pinned
   production function. Its sole transformation disables the three-file frozen-
   identity precheck so temporary exact and mutated entry copies can reach the
   entry-contract semantics; every other production predicate remains exact.
4. The harness specification requires both exact frozen entry scripts to pass and
   defines fourteen parse-valid negative entry mutations covering parameter
   count/order, attribute count, type count, false remaining-arguments value,
   nonempty default, alias, second catch-all surface, case-variant `$args`, guard
   position, guard condition, else clause, body count, and throw-statement type.
   Each case binds the expected production rejection class.
5. A differently worded blanket `ValueFromRemainingArguments` rejection is
   injected into the derived function and required to reject the exact entries;
   the full-function fingerprint separately requires that mutation and removal of
   the mandatory invocation to fail the structural contract.
6. The focused selector inventory remains exactly 66 unique selectors: 13
   synthetic-gate selectors and 53 adversarial selectors. Candidate labels and
   selector names advance to Candidate 19 without adding a lifecycle scenario or
   weakening any existing assertion.
7. Renaming the adversarial exact-registry test changed only that file's identity.
   Its unchanged 199,535-byte size and new SHA-256 are repinned consistently in
   the security gate and synthetic static consumer. The coordinator and broker
   bytes and their exact 37/76 command allowlists remain unchanged.
8. Doctor, CLI, and governance status preserve Candidate 18's rejection and every
   earlier rejection or failed-attempt boundary while requiring Candidate 19's
   pending-review, unexecuted, not-accepted, and not-executable status.

No production entry-contract predicate, canonical serializer, known answer,
coverage threshold, omission rule, record contract, schema, scenario, production
capacity maximum, containment rule, cleanup rule, no-network boundary,
no-host-policy boundary, or authority boundary was weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- Windows PowerShell 5.1 parsed the exact coordinator plus all fourteen specified
  negative mutation fixtures with zero syntax errors;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files, providing Python syntax parsing without starting pytest;
- the complete production validator is exactly 25,035 bytes at the pinned SHA-256,
  and its mandatory invocation occurs exactly once;
- the coordinator inventory reconciles to 37 commands and the broker inventory to
  76 commands, with zero unresolved command ASTs;
- the focused inventory contains exactly 66 unique, resolvable selectors: 13
  synthetic and 53 adversarial selectors;
- both exact static consumers contain the same three frozen core identities, and
  their byte counts and SHA-256 values match the candidate files;
- `git diff --check` passed; and
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` were absent.

The project interpreter could not start for an optional isolated Python AST probe
because its external base interpreter was unavailable in this review environment.
No environment inspection or repair followed. Ruff parsed all five Python files
successfully, so this tooling limitation is recorded but is not a candidate
finding.

No pytest test, PowerShell project script, security or quality gate, doctor
command, entry path, contract behavior harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle was executed. Candidate 19 therefore has
no runtime result and no `PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 19 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any
Candidate 19 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
