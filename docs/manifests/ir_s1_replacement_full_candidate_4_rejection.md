# IR-S1 Replacement Full Candidate 4 — Independent Rejection

**Review timestamp:** `2026-09-14T13:20:01-04:00`
**Governance recording timestamp:** `2026-09-14T13:22:20-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 4 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 121,270 | `BC936AB35B9F81DA7F6B5C18D8F5027AC6611D0BF60D159FE30A7D5203DB52D7` |
| `scripts/ir_r1_no_egress_broker.ps1` | 241,262 | `1FF5FA80CE9DF9D675321CF256277A668A13080A4D3703B83856F22047E808C2` |
| `tests/test_ir_s1_boundary_adversarial.py` | 132,480 | `1E011DADADCB6F2F0CF1E04DFC587CAFFED32ED39202582E2F811515B927E891` |
| `scripts/check.ps1` | 17,573 | `E51FC70BF81A442D5B6AADAC31A0DC3A7EEB6DD003BD3563C98D9FF780C3031F` |
| `scripts/security_check.ps1` | 134,915 | `7E96364AE4EFBE6B47CBB2B7C02A5E234AC05F632179C028AD436D582C46884D` |
| `src/mrie/doctor.py` | 37,007 | `BF9F98A0420E7BEF107E892B29A6648A9A15D1BA13CAE26FE9014DD51C833C77` |
| `tests/test_cli.py` | 12,404 | `9506C18549D989A97861031A47DE2F2B80568D80F3FF34EE43E472ED1FBEB4BC` |
| `tests/test_doctor.py` | 37,951 | `A4FDF87075E95028A124A2FFE282916CC562AE7DB722C76CA6D2B1C070E08DD6` |
| `tests/test_ir_s1_synthetic_gate.py` | 28,937 | `9CB7CB42B7FFC9891D6C129E250C0C8315579D85DE39CFFF8E8083A065C9791B` |

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The verdict applies only to these exact identities.

This is the fourth full nine-file replacement candidate. It does not merge, replace,
or relabel the earlier rejected artifacts. Replacement Full Candidate 3 remains
`REJECT / ONE_P1 / ZERO_P2 / ZERO_P3` under
[`ir_s1_replacement_full_candidate_3_rejection.md`](ir_s1_replacement_full_candidate_3_rejection.md),
Replacement Full Candidate 2 remains `REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3`
under [`ir_s1_replacement_full_candidate_2_rejection.md`](ir_s1_replacement_full_candidate_2_rejection.md),
Replacement Full Candidate 1 remains `REJECT / TWO_P1 / ONE_P2 / ZERO_P3`
under [`ir_s1_replacement_full_candidate_1_rejection.md`](ir_s1_replacement_full_candidate_1_rejection.md),
and the earlier broker-only draft remains `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3`
under [`ir_s1_first_broker_candidate_rejection.md`](ir_s1_first_broker_candidate_rejection.md).

## P1 — completion handoff could mask an expired command deadline

The completion wait can return a pre-deadline `PATH` around broker lines 4883–4901.
The broker then observes the Job Object and re-hashes retained policy state around
lines 4912–4919 without a fresh deadline check. It can subsequently continue to a
second command with a new deadline or enter scenario-specific terminal acceptance
beginning around line 4924 and ultimately publish the inventory and terminal at
lines 5166–5168. If the old deadline expires during those observations, that expiry
can be masked and post-deadline continuation or terminal acceptance can occur.

Related post-monitor terminal branches share the same missing-deadline-recheck root
cause and are counted in this one P1. The tests checked required text and ordinary
terminal fields but did not force a completion-handoff deadline crossing. This does
not satisfy Candidate 3's recorded requirement at
`docs/manifests/ir_s1_replacement_full_candidate_3_rejection.md:57`–`61` to check
the universal maximum before accepting terminal outcomes or continuation decisions
and to prove the crossing boundary adversarially.

Replacement Candidate 5 must recheck the command deadline after every completion
Job Object or retained-policy observation and immediately before every continuation
or terminal decision. It must force and prove the completion-handoff crossing path,
including prompt timeout containment and cleanup without admitting post-deadline
evidence.

## P1 — valid hung-command evidence exceeded the fixed inventory capacity

The coordinator gives `hung_ordinary_command` a 30-second child around lines
1635–1655. The broker freezes a 10-second maximum at line 25 and a 50 ms continuous
cadence at line 1491, with `Write-ContinuousRevalidationSample` beginning at line
2592 and emitting one artifact per admitted sample. A valid full maximum-duration
lifecycle therefore produces approximately 200 cadence artifacts plus more than 20
fixed lifecycle artifacts.

`Write-EvidenceInventory` begins around line 3915 and rejects the 97th total
artifact through its 96-item limit at lines 3938–3940. The otherwise valid
`hung_ordinary_command` path therefore cannot reach the inventory/terminal path at
lines 5166–5168. Accepting the explicit overrun case around line 4848 does not make
the ordinary 10-second hang fit that capacity, while the focused scenario test
around lines 2715 and 2845 requires a terminal timeout outcome.

Replacement Candidate 5 must derive and enforce a worst-case evidence-capacity
bound for the complete 10-second/50 ms lifecycle, every fixed artifact, and encoded
inventory bytes. It may use sufficiently bounded storage or an immutable batching
and hash-chain design, but it must prove both the fastest valid sampling schedule and
the overrun boundary. It must not relabel the ordinary hung-command case as a short
fixture or otherwise reduce away the production-shaped maximum.

## Reconciled contracts and downstream evidence

The reviewer otherwise reconciled all nine identities, 41 record contracts, 22
writer/transition roles, 33 scenarios, 39 adversarial cases, 46 focused cases, and
Candidate 4's status/version bindings. No P2 or P3 finding was reported. That
positive evidence does not offset or downgrade either P1 and cannot convert
Candidate 4 into an executable or accepted candidate.

The review also retains `Add-Type` / `csc` as an execution-review trust-base
limitation. It is documented for later review and was not counted as a P1, P2, or P3
finding in this verdict.

## Execution and authority boundary

The reviewer performed a read-only static review. The nine-file candidate was not
executed; no project script, test, dedicated gate, doctor command, `.venv` action, or
synthetic evidence ran. No environment repair or dependency change occurred.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed.

Candidate 4 is rejected, not accepted, and must never be executed. It may not support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 5 may proceed only as project-local offline implementation inside the
active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint. It requires a
new exact freeze and fresh independent exact-byte static review before any synthetic
execution. This rejection cannot be converted into approval.
