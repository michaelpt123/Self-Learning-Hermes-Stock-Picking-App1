# IR-S1 Replacement Full Candidate 23 — Independent Rejection

**Review date:** `2026-09-24`
**Independent-review completion:** `2026-09-24T09:12:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `074b34d26f7d4827e3992b3238233c7bca1f3b92`
**Reviewed parent:** `8f405581d083bfd792804b5ee86ebbab35ded12d`
**Reviewed tree:** `fe526cdde838ec81c02fb540fa5edf396ca1c994`
**Review type:** fresh independent read-only exact-byte static review plus root audit and reconciliation
**Verdict:** `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5D47E0FCE79F53B678C46EBE02B14EAACCF588FE917740E2B900E0FC9806080E` |
| `scripts/check.ps1` | 25,269 | `DB45131AA39C74B6BD32E2513F98D34B994F8E18E14EC0C0870756B5CC49F5D2` |
| `scripts/security_check.ps1` | 231,675 | `E6BF6ED3BFBD7978ACDE13F8E1DE13763631B5D7A0804B3128DF45D0B95E40F0` |
| `src/mrie/doctor.py` | 38,044 | `381CCCBC3F118D77B335EE16D27BB7B22227A0C6EA08667EAF958D79794CAC1F` |
| `tests/test_cli.py` | 12,444 | `5DD99F59F42EA630EDDEFF0AA6835A487F7E81498C7FE536CBCD2E087BB7CC70` |
| `tests/test_doctor.py` | 38,818 | `2EAE0BA5C6CA573016787729FDFF74AEE156FAA31E4068FE8F622CB0E574C2B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 82,418 | `8060B99E42BEC8E3CB90A5C244ECBAB0BEA0FF911CCAFEB56A5DFDEA6F8B3581` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Independent review and root reconciliation reproduced
exactly 1,174 bytes at SHA-256
`E5A7F0B722D57ECE86DDEBA8F250074ED151FA62ABFB3AAF5568699E1306C0FD`.
The reviewed commit, parent, tree, worktree bytes, and nine Git blobs reconciled
exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 23
must not be edited, substituted, accepted, or executed.

## P1 — mandatory cache-provider assertion cannot match the production source

The selected mandatory focused test at
`tests/test_ir_s1_synthetic_gate.py:1895` requires the contiguous source
substring `-p no:cacheprovider`. The exact production gate instead stores `-p`
and `no:cacheprovider` as two separate response-file arguments at
`scripts/check.ps1:318-319`. The exact production source therefore contains zero
contiguous occurrences of the asserted text.

The mandatory test deterministically fails even though the current production
argument vector expresses the intended two pytest arguments. Because this test
is part of the frozen 68-selector focused pre-gate, Candidate 23 cannot pass its
mandatory gate.

## P1 — success-summary parser rejects a valid long-duration pytest summary

The anchored success-summary expression at `scripts/check.ps1:170` accepts only
the form `68 passed in <seconds>s`. Locked pytest 9.1.1 adds a parenthesized
`H:MM:SS` suffix when a run lasts at least 60 seconds. Exact-host evidence from
Candidate 16's same focused-suite family preserved the form
`51 failed, 14 passed in 87.25s (0:01:27)`.

Candidate 23's focused suite is already large enough that a valid all-passing run
can cross that duration boundary. The current anchored expression would reject
that valid `68 passed` result and stop the gate. This is a current deterministic
compatibility defect in the mandatory success path, not merely a future
regression concern.

## Required Candidate 24 correction boundary

The user explicitly authorized a bounded Candidate 24 offline correction after
receiving the reconciled Candidate 23 review. Candidate 24 remains limited to the
two P1 findings above. At minimum it must:

1. bind the mandatory cache-provider regression to the exact two response-file
   arguments without requiring a nonexistent contiguous source substring;
2. accept both locked pytest 9.1.1 valid success-summary forms while retaining
   the exact 68-pass, no-skip, no-xfail, no-deselection, and nonzero-stop rules;
3. add or strengthen only the focused regressions needed to prove those two
   corrections, including the at-least-60-second parenthesized-duration form;
4. preserve Candidate 23's explicit child UTF-8 mode, CRLF/non-ASCII capture
   contract, complete failure-path binding, negative counterfactuals, all prior
   lifecycle selectors, coverage and omission rules, security and no-egress
   boundaries, and Candidate 21 and 22 history;
5. update every affected byte count and SHA-256 pin and form a distinct exact
   Candidate 24 freeze; and
6. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution.

This authorization is `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. It
does not authorize tests, gates, doctor, candidate entry paths, a rehearsal, or
any execution while preparing the static freeze.

## Reconciled positive evidence

The following positive static evidence does not offset the two P1 findings:

- the commit, parent, tree, nine Git blobs, worktree bytes, modes, byte counts,
  SHA-256 identities, and ordered-manifest identity reconciled exactly;
- Candidate 23 retains explicit `-X utf8`, preserved Windows CRLF and non-ASCII
  stream contracts, separate-stream replay, unique exit retention, nonzero stop,
  cleanup, no-continuation ordering, and both negative counterfactuals;
- the focused inventory remains exactly 68 unique selectors: 15 synthetic plus
  53 adversarial;
- the coordinator and broker production bytes remain unchanged;
- independent security review found no additional P1, P2, or P3 finding;
- Candidate 22's rejection, Candidate 21's failed attempt, and all earlier
  rejected or retired identities remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and
  `.mrie-ir-s1-focused-*.args` residue were absent at review close.

## Independent review reconciliation

- focused mandatory-test and production-path review:
  `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3`;
- security, no-egress, and exact-contract review:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- root exact-byte and severity reconciliation:
  `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3`.

Positive scoped conclusions cannot offset a mandatory finding.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, contract behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result, `PASS_SYNTHETIC` result, or synthetic evidence exists. Static
text, byte, hash, source-contract, locked-version, and exact-host-evidence
analysis did not invoke a candidate entry path.

Candidate 23 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, 16, and 21 remain separately retired and must not be
rerun. Candidates 11 through 13, Candidate 15, and Candidates 17 through 20, 22,
and 23 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
