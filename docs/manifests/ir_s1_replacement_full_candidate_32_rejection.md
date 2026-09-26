# IR-S1 Replacement Full Candidate 32 — Independent Review Rejection

**Review date:** `2026-09-26`
**Independent-review completion:** `2026-09-26T11:42:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `50b37fab6fe0120569bfff2f86f5b41344797de2`
**Reviewed parent:** `ffacf94902b4c38d81bffdf094e36fc1bbb5ff1c`
**Reviewed tree:** `9ec0f82ba130011c53a551503612b746e2c0b7fa`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review plus root audit and reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ONE_P3`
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
| `scripts/security_check.ps1` | 237,186 | `0213F121FE9B25665AD30E5D0F0D11DEEE55B24C8BA39A00400B24B0E7EE82C2` |
| `src/mrie/doctor.py` | 40,068 | `CCE850C6A0333FB9872F9CB973CB94A03BA5B3F4AC3153B249D61D97A59640F0` |
| `tests/test_cli.py` | 12,444 | `081CBD7FA885FB43F8590E594CE1C56B645AF9DD6DC37E73A4A42436515B36AD` |
| `tests/test_doctor.py` | 44,982 | `1D7575F4C8EE04BBFDC4EC4A689E4A2AB2FD593478854FB6BBDCB5DC0E731A2B` |
| `tests/test_ir_s1_synthetic_gate.py` | 347,048 | `D0DB628A996F79AE59A57FD6701EFB5ACD4B92542CFA2F8F44DABADF12270FD4` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`3523DBBF74A122ED27B8CF2E618A7295F3FC994967EB14FD741303F4D8E66399`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 32 must not be edited,
substituted, accepted, tested, or executed.

## P1 — stale doctor diagnostic makes the mandatory full gate fail

`src/mrie/doctor.py` requires the Candidate 32 frozen governance anchor, but its
`phase.current` failure explanation still describes Candidate 31 as the pending
offline candidate and only Candidates 26 through 30 as rejected. The mandatory
test in `tests/test_doctor.py` deliberately removes the governance anchors and
requires that failure explanation to identify Candidate 32. The exact assertion
therefore cannot pass against the frozen production diagnostic.

The full quality path in `scripts/check.ps1` includes that test suite. Candidate
32 consequently cannot complete its mandatory gate or produce acceptable
synthetic proof even though the protected PowerShell correction itself is
statically sound. This is a direct P1 gate blocker.

## P3 — project-memory freshness date is stale

`docs/PROJECT_MEMORY.md` records Candidate 32's September 26 state but its
heading still says `Last updated: September 25, 2026`. The mismatch does not
change candidate behavior or authority, but it makes the maintained handoff
metadata internally stale and requires correction.

## Reconciled positive static evidence

The following evidence does not offset the mandatory P1 or the P3:

- all nine file identities, the exact 1,175-byte manifest, nineteen declared
  fingerprints, and the clean committed worktree reconciled;
- the shared coordinator/broker predicate rejects PowerShell type definitions
  and binds exact resolved built-in attribute identities, including all four
  broker shadow regressions;
- all 78 named counterfactuals, the complete cleanup closure, the 68-selector
  15/53 split, 37/76-command inventories, 90% coverage floors, no-omit policy,
  no-egress boundaries, and authority boundaries reconciled; and
- Python AST parsing, Windows PowerShell parser-only inspection, locked Ruff
  lint/format checks, Git whitespace checks, and residue checks passed.

## Candidate 33 correction boundary

The user's subsequent exact instruction — "explicitly authorize recording this
rejection and a narrowly bounded Candidate 33 offline correction for the stale
doctor diagnostic and project-memory date." — authorizes recording this
rejection and only the bounded Tier 3 correction of the two findings above.

Candidate 33 may update the doctor candidate status, rejection/freeze anchors,
failure explanation, matching static assertions, governance status, project-
memory date, timeline, and exact freeze identities. It must preserve the
coordinator, broker, adversarial module, check and security scripts, shared
entry-contract protection, runtime guard, ParamBlocks, cleanup closure, all 78
counterfactuals, selector and command inventories, coverage/omit policy, and
security/no-egress behavior.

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

Candidate 32 remains unexecuted, not accepted, and prohibited from execution.
