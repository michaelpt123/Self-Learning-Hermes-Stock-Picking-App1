# IR-S1 Replacement Full Candidate 11 — Exact Static Freeze

**Freeze date:** `2026-09-21`
**Freeze preparation timestamp:** `2026-09-21T17:35:19-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 11 — Unexecuted Static Candidate`
**User direction:** `great I fuly authorize the next steps`
**Authorized interpretation:** Candidate 11 offline diagnosis, correction, regression,
exact-pin reconciliation, and freeze preparation only
**Preparation type:** bounded Tier 2/3 offline correction plus static/parse verification only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,164 | `CB9AAE1208B24868E591208C4C6A1B8B6B2246CDBD1D35594B31BCAE37C7B0C9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,059 | `4744086A1F824267B96526DB9FF5903C21CBE5BDA2A95DA5BA02AA5D4F2D1414` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `2D97BCD4515E38ED57F67389DEF742D375AFB3D3D7B6245738DB6C25EA414FB4` |
| `scripts/check.ps1` | 19,740 | `AECA2542461C5B8D43890D54D45681E4D001BB5A141F2E6D3B0C73E925AE4F37` |
| `scripts/security_check.ps1` | 222,280 | `02C520EDEAA232AA65A362E08209D29C386FDBA78DC8FB8793271FC691446D70` |
| `src/mrie/doctor.py` | 37,219 | `79077895D6CBA71B83DC068A9A3C90CE74E28AE8F868166640EE72D53BD8712F` |
| `tests/test_cli.py` | 12,444 | `F683691862919530F481986023E7161AC84A89A1417061D186D5CC7500535EDC` |
| `tests/test_doctor.py` | 38,015 | `DDB19BC0FB7DE93146B4836087FC126113FE70B4C3918446084C7963A34E4524` |
| `tests/test_ir_s1_synthetic_gate.py` | 41,430 | `F3991E707297C618A8A72660B90A7936A909C7988D43F4E290DA002D890FF7E3` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`95D4F9299A746BC3AD335A1828FD198F1216F97D8B92C978336466502BF29E88`.

The freeze applies only to these exact bytes. Any change invalidates the freeze and
requires a new identity table, ordered manifest digest, and fresh independent
exact-byte static review.

## Candidate 9 and Candidate 10 failures preserved

Candidate 9 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.
Candidate 10 remains separately `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN` at ordered-manifest SHA-256
`7071E7ABFA86EBD84F271C845CD69AAE2DBD142EF1CC256AA62BFCCC43F83237`.
Neither candidate was rerun, relabeled as passed, or treated as synthetic proof.

## Exact Candidate 10 failure diagnosis

Candidate 10's generic assertion did not expose the failing vector. Candidate 11
preparation used source analysis and separately authored language-semantics checks;
it did not load or execute an extracted Candidate 10 function.

The first fixed vector is internally consistent at 71 bytes and SHA-256
`ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7`.
The first failing vector is the second, Unicode-key vector. Candidate 10 created it
with `[ordered]`, whose comparer collapses decomposed `e` plus `U+0301` and
precomposed `U+00E9`. It therefore produced 84 bytes and SHA-256
`3F233FA2A7F5995CD1509C23CE26F687BB1765243AB1AC45891FD2BA25C90E1B`,
not the frozen 103 bytes and SHA-256
`AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253`.
Length, hex, and SHA-256 all differed.

Source analysis also identified the next latent failure: `continue` inside the
string-escape `switch` continues the switch, not the enclosing character loop, so
a matched escape is followed by a second append from the fall-through path.

## Candidate 11 corrections

1. The Unicode known-answer vector now uses a generic dictionary with
   `StringComparer.Ordinal`, preserving decomposed and precomposed keys as distinct
   Unicode scalar sequences without changing the known answer.
2. The string serializer now uses explicit mutually exclusive `if` branches whose
   `continue` statements apply to the enclosing character loop. No escape vector,
   expected length, expected hex, or expected SHA-256 was weakened or replaced.
3. A focused source regression requires the ordinal dictionary, both distinct-key
   assignments, absence of the defective ordered-vector construction, absence of
   the escape switch, and exactly one branch for each governed escape unit. This
   regression fails Candidate 10's exact bytes.
4. Candidate labels and exact selectors advance to Candidate 11. The focused gate
   inventory contains 63 unique selectors and includes the new regression.
5. The changed adversarial-test byte identity is pinned exactly in both the
   security gate and the synthetic contract test. The unchanged coordinator and
   broker pins remain exact.
6. Doctor and CLI status now require Candidate 9 and Candidate 10's retired
   boundaries plus Candidate 11's pending-review, unexecuted, not-accepted, and
   not-executable boundary.

No coverage threshold, omission rule, known answer, record contract, schema,
scenario, containment rule, authority boundary, or prohibited-action check was
weakened.

## Static and parse-only verification

The following non-lifecycle checks passed while preparing this freeze:

- Python AST parsing succeeded for all five Python candidate files;
- Windows PowerShell 5.1 AST parsing returned zero errors for the changed check and
  security scripts;
- locked project-local Ruff reported `All checks passed!` for all five Python
  candidate files;
- locked project-local Ruff format check reported all five files already formatted
  after the two quote-only formatting adjustments were applied;
- the source regression invariants reconciled the ordinal dictionary and eight
  enclosing-loop `continue` statements with no escape `switch`;
- the three frozen core identity pins matched their exact live byte counts and
  SHA-256 values in both static consumers;
- the focused inventory contained exactly 63 unique selectors and included the new
  regression; and
- `git diff --check` passed.

No pytest test, PowerShell project script, security or quality gate, doctor command,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle was
executed. Candidate 11 therefore has no runtime result and no `PASS_SYNTHETIC`
evidence.

## Review and execution boundary

Candidate 11 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a
new explicit user acceptance of this exact bundle is required before any Candidate
11 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live raw/private
access, `M:` access, dependency/environment change, IR-R1 action, Checkpoint 3C,
`IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption occurred.
