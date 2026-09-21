# IR-S1 Replacement Full Candidate 12 — Exact Static Freeze

**Freeze date:** `2026-09-21`
**Freeze preparation timestamp:** `2026-09-21T19:38:59-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 12 — Unexecuted Static Candidate`
**User direction:** `ok, I explicitly authorize Candidate 12’s offline three-copy serializer correction, expanded regression, repinning, and exact freeze`
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,151 | `B71E03129885A66CE2C91F81036D50A8326B5AE62361FF3D515A198E60C39110` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `0D9354BFFAC95B642B3DB0A06B1C4AB8961AE3A065382EEFC6C76D298B925CC2` |
| `scripts/check.ps1` | 19,760 | `BB8E9F84054D347EF7C067EB1FDCADEAC88929B0822B98818B178B4FC965C20B` |
| `scripts/security_check.ps1` | 222,280 | `55D844864DCD017801AC3AA68309D48FD5B37C23DFC83F563E0640DE63D488F6` |
| `src/mrie/doctor.py` | 37,305 | `15F7E3D36315934B1A673B36E1E56BA53E126DD3946B0EE015A44E2EF46718B8` |
| `tests/test_cli.py` | 12,444 | `FDE6647B23D712C07AEA58DBE6ADCF090C97419CB3C3209D5BEAD431DE586F87` |
| `tests/test_doctor.py` | 38,080 | `A17E25A35E0BAB0AE22F59DF293F034AF8B3B342AE0034377D7ED221B2F6606F` |
| `tests/test_ir_s1_synthetic_gate.py` | 41,915 | `0A95023B37528F4FFF1D305BF05AD711BC90BC07475B6337C0A694501E7F6E6B` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase
digests and no insignificant whitespace. It is exactly 1,174 bytes and has
SHA-256
`E3AA4D80C086963C4ADAE1607FEB4D90D17C4A69EA12180BEDE8A9757E7CF9E6`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 through Candidate 11 history preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
Candidate 10 remains separately `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.
Candidate 11 remains `REJECTED / ONE_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`95D4F9299A746BC3AD335A1828FD198F1216F97D8B92C978336466502BF29E88`.
None was rerun, relabeled as passed, or treated as synthetic proof.

## Candidate 12 correction

1. The coordinator and broker string serializers replace the defective
   `switch ($unit)` escape handling with the same seven mutually exclusive
   `if` branches already reviewed in the security serializer. Each matched
   escape now continues the enclosing character loop.
2. The source regression now extracts all three string serializer copies,
   rejects a switch in each copy, requires exactly one branch for each governed
   escape unit, requires eight enclosing-loop `continue` statements, and
   requires the three whitespace-normalized blocks to be identical.
3. Candidate labels and exact selectors advance to Candidate 12. The focused
   inventory remains exactly 63 unique selectors and includes the expanded
   three-copy regression.
4. The coordinator, broker, and adversarial-test identities are repinned in both
   exact static consumers. Every downstream nine-file identity is newly frozen.
5. Doctor and CLI status preserve Candidate 9 and Candidate 10's retired
   boundaries and Candidate 11's rejection while requiring Candidate 12's
   pending-review, unexecuted, not-accepted, and not-executable boundary.

No known answer, coverage threshold, omission rule, record contract, schema,
scenario, containment rule, authority boundary, or prohibited-action check was
weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell AST parsing returned zero errors for all four PowerShell
  candidate files;
- locked project-local Ruff lint and format checks passed for all five Python
  candidate files;
- the three canonical serializer blocks were equal after whitespace
  normalization;
- all three string serializer copies had no escape switch, exactly one branch for
  each governed escape unit, and eight enclosing-loop `continue` statements;
- the three frozen core pins matched their exact byte counts and SHA-256 values in
  both static consumers;
- the focused inventory contained exactly 63 unique selectors and included each
  renamed or expanded regression exactly once;
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` were absent; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor
command, coordinator, broker, fake backend, synthetic child, or rehearsal
lifecycle was executed. Candidate 12 therefore has no runtime result and no
`PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 12 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`,
a new explicit user acceptance of this exact bundle is required before any
Candidate 12 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
