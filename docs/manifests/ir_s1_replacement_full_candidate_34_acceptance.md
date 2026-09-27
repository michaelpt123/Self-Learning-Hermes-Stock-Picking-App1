# IR-S1 Replacement Full Candidate 34 — User Acceptance Without Execution Authority

**User decision date:** `2026-09-26`
**Governance recording timestamp:** `2026-09-26T22:12:29-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 34 — Unexecuted Static Candidate`
**Accepted candidate commit:** `23235686c229a2c9468b71d6bfe6f8ca54200cff`
**Accepted candidate parent:** `8f206af1a52956a34bed4846e8ddf15306210c9e`
**Accepted candidate tree:** `2faedda4cf66cf269e22334c4df0a9c9efc685a6`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `A74D7825D0A7456EE551B32127100692BDD4553759ABF1B8A550662596504D01`
**Fresh review completed:** `2026-09-26T22:01:23-04:00`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Fresh independent exact-byte review

A fresh independent GPT-5.6 Sol / Ultra read-only review used three independent
tracks plus root reconciliation. It verified the exact commit, sole parent,
tree, nine ordinary `100644` Git blobs, worktree identity, and ordered manifest
identified above. It also reconciled all nineteen declared static fingerprints,
78 unique counterfactual names, 68 unique focused selectors with the 15/53
synthetic/adversarial split, 38/76 coordinator/broker command inventories,
coverage and omission policy, governance anchors, Candidate 33 preserved failure
evidence, and the security, no-egress, and no-authority boundaries.

The review returned:

`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

The review confirmed raw UTF-8 stderr transport without CLIXML contamination,
`FILE_READ_ATTRIBUTES` on both retained directory-handle implementations,
construction of the bounded redacted coordinator exception diagnostic before
cleanup, exact broker-side validation of `stop-request.json` v2, and fail-closed
admission of only Candidate 33's exact preserved 49-root evidence aggregate.

Only permitted static/read-only checks ran. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle,
network/source access, protected-data access, or host-security surface ran. The
worktree remained clean and no new runtime residue existed.

## User decision

Immediately after receiving the exact approval verdict, commit identity,
manifest identity, and the stated next step to record the approval and accept
the exact commit and manifest, the user stated exactly:

> continue

In that direct context, this message authorizes governance recording of the
approval and accepts only exact Candidate 34 commit
`23235686c229a2c9468b71d6bfe6f8ca54200cff` and the exact 1,175-byte ordered
manifest identified above. It grants no offline execution authority and does
not make Candidate 34 executable.

The accepted bytes may not be edited or substituted. Any candidate-byte change
invalidates this acceptance target and requires a new freeze, fresh independent
exact-byte static review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 210,795 | `2BADCF70467C0BD0F96C9C100E3CAD8C796DCE06FA63AF5BDB11EB66F1AF3166` |
| `scripts/ir_r1_no_egress_broker.ps1` | 361,346 | `0A399A60F2AABF79B697ABDEF04E43AFF7AFA81C6737D434673719050872BA1F` |
| `tests/test_ir_s1_boundary_adversarial.py` | 203,011 | `B6C0E5779481C637D613DBE561F187D49BFD28024F161995E6286F7387CF9C17` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 242,106 | `0D52080635DEE69C246108689F9761B0C327ACDB16078DCD163B7948495986ED` |
| `src/mrie/doctor.py` | 40,412 | `EF2A1DFC39EB5D6CCBCF526D235319C1D5C0B15F21C79F980C05142D3B15387D` |
| `tests/test_cli.py` | 12,444 | `F73D743EB2A386674A76757B9CC9B1F4877984575B6889406EA1A9A2F48A9B3D` |
| `tests/test_doctor.py` | 45,809 | `D723E447C55FD0835AAF05130E1F3221B9B4085B11DC2B4BB946327CE7425D5C` |
| `tests/test_ir_s1_synthetic_gate.py` | 351,860 | `BFDE6F95FA3C25D16B9F21A1B93789079DD7C9DE44160F5721DFAFC816A9D74B` |

The exact identities and ordered digest were revalidated against the clean
accepted candidate commit before this record was created. This governance
record does not modify any of the nine accepted candidate files.

## Controlling no-execution boundary

Candidate 34 remains `UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE /
STATIC_ONLY`. This acceptance does not authorize the frozen offline verification
command, a test, project script, security or quality gate, doctor command,
candidate entry path, contract behavior harness, coordinator, broker, fake
backend, synthetic child, rehearsal lifecycle, or evidence capture.

Any future Candidate 34 execution requires a separate explicit user decision
that identifies the accepted candidate commit, exact 1,175-byte ordered-manifest
SHA-256, bounded command, and scope. That future authority must be recorded
before any execution begins. This record cannot be construed as that authority.

Candidate 33 remains `EXECUTION_FAILED / NOT_RUNTIME_APPROVED /
RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`; Candidate 34 acceptance does not
revive or reuse Candidate 33's closed one-attempt authority.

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

Candidate 34 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No authority was consumed.
