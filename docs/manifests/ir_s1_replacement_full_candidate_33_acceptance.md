# IR-S1 Replacement Full Candidate 33 — User Acceptance Without Execution Authority

**User decision date:** `2026-09-26`
**Governance recording timestamp:** `2026-09-26T13:20:30-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 33 — Unexecuted Static Candidate`
**Accepted candidate commit:** `b52bb02406d579e74da2c7594d5bea9a1ab0d282`
**Accepted candidate parent:** `50b37fab6fe0120569bfff2f86f5b41344797de2`
**Accepted candidate tree:** `119c8978fd8397c5148f7bc379ca136df02ba1e2`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `FD8653C7B783B0C1670E7C43F5C72CF8B9AD225A7259173C81304768BAD0B16A`
**Fresh review completed:** `2026-09-26T12:46:00-04:00`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Fresh independent exact-byte review

A fresh independent GPT-5.6 Sol / Ultra read-only review used three independent
tracks plus root reconciliation. It verified the exact commit, sole parent,
tree, nine ordinary `100644` Git blobs, worktree identity, and ordered manifest
identified above. It also reconciled all nineteen declared static fingerprints,
78 unique counterfactual names, 68 unique focused selectors with the 15/53
synthetic/adversarial split, 37/76 coordinator/broker command inventories,
coverage and omission policy, governance anchors, and the security, no-egress,
and no-authority boundaries.

The review returned:

`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

Only permitted static/read-only checks ran. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle,
network/source access, protected-data access, or host-security surface ran. The
worktree remained clean and no runtime residue existed.

## User decision

After receiving that exact verdict, commit identity, and manifest identity, the
user stated exactly:

> explicitly authorize recording this approval and accept the exact commit and manifest

This message authorizes governance recording of the approval and accepts only
exact Candidate 33 commit `b52bb02406d579e74da2c7594d5bea9a1ab0d282`
and the exact 1,175-byte ordered manifest identified above. It grants no offline
execution authority and does not make Candidate 33 executable.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte static review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,381 | `5D9D6866A81DA63822BCB319CDF5FF90876178882B7FA0DAC9B1B101A9C5407D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,841 | `715508B3BC2D6588850AF4BB02C4778C857A6C44B18284D506FDCF7FDDF32F79` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 237,186 | `0213F121FE9B25665AD30E5D0F0D11DEEE55B24C8BA39A00400B24B0E7EE82C2` |
| `src/mrie/doctor.py` | 40,295 | `DA06154B5391E7DC8504D5CD4BDA68E4C555CE52C0B30D713A15F72518B5D321` |
| `tests/test_cli.py` | 12,444 | `943CFA767FBA7DEB6F7192A604F67768B2A6987ACBF6CD9ECA8D10CCF54D3005` |
| `tests/test_doctor.py` | 45,579 | `54DA814E69ECC8EC4D580A470E7522FC6A48D1F23F3BF646675C1D86D5C03A05` |
| `tests/test_ir_s1_synthetic_gate.py` | 347,496 | `EAAE7A1596BDA2F40A02AF0D08FFE54CD13AE247C10CAEAB09C96B0B53113CF7` |

The exact identities and ordered digest were revalidated against the clean
accepted candidate commit before this record was created. This governance
record does not modify any of the nine accepted candidate files.

## Controlling no-execution boundary

Candidate 33 remains `UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE /
STATIC_ONLY`. This acceptance does not authorize the frozen offline verification
command, a test, project script, security or quality gate, doctor command,
candidate entry path, contract behavior harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or evidence capture.

Any future Candidate 33 execution requires a separate explicit user decision
that identifies the accepted candidate commit, exact 1,175-byte ordered-manifest
SHA-256, bounded command, and scope. That future authority must be recorded
before any execution begins. This record cannot be construed as that authority.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, host-security, or offline
execution authority. It does not authorize network or source contact; DNS,
socket, HTTP, or connectivity probing; Yahoo or any other provider access; a
second vintage; live raw/private access; reading `data/raw/yahoo` or
`data/private`; any access to `M:`; dependency or environment changes;
elevation or UAC; real NetSecurity, firewall, filter, BFE, service, profile, or
policy-store access; real-gate or IR-R1 launcher activation; ACL, owner,
registry, scheduled-task, persistent process-security, or other host mutation;
IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later;
brokerage connectivity; recommendations; orders; or trades.

Candidate 33 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No authority was consumed.
