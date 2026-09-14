# IR-S1 Replacement Full Candidate 5 — Independent Rejection

**Review timestamp:** `2026-09-14T15:11:00-04:00`
**Governance recording timestamp:** `2026-09-14T15:14:48-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 5 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / EIGHT_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 132,130 | `AE2D67ECCD84F6D73ABFFE6117DB663C9680CB45A0424F1C6BC47C30ADAF9C77` |
| `scripts/ir_r1_no_egress_broker.ps1` | 267,787 | `FCAA700EE58913F271F8008F3CFAEA632160CF5100872A8BAB23C0F735A9D6BB` |
| `tests/test_ir_s1_boundary_adversarial.py` | 146,367 | `91245AF4A2BE9D24700BA9185057C59F2855DAFA47DD84398BBE0535EE4426F2` |
| `scripts/check.ps1` | 17,978 | `A9566308751F47A4096BDDD3675E96ACC663484CFB990474024067EF1F7DBE48` |
| `scripts/security_check.ps1` | 161,407 | `D614571623943A2BA671A818C0A3A964A78AFE60314B57B04992F0B2402B9A10` |
| `src/mrie/doctor.py` | 37,019 | `D1F6C8ED126DD4A5188A98BBDD882BF73FCF88E731CD7BAEE4DBD42CA732D4FB` |
| `tests/test_cli.py` | 12,416 | `7D51B30FCDBE34769EF31634F47795B336F7B680018C35E623A13BE13F73F26B` |
| `tests/test_doctor.py` | 37,951 | `3C5AF4A031BF5FB20A22CF7407679931F2245C042DB6F0D70EF37BF6E9BE8D36` |
| `tests/test_ir_s1_synthetic_gate.py` | 29,618 | `7B1B4A6B28A89E183597618C07A14CCFF710B69F99A7D1CDB7A7F1204F0FCF43` |

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The verdict applies only to these exact identities.

This is the fifth full nine-file replacement candidate. It does not merge, replace,
or relabel any earlier rejected artifact. Replacement Full Candidates 1 through 4
remain rejected under their separate immutable governance records.

## P1 — capacity preflight dereferences an uninitialized state root

The broker's evidence-capacity preflight at
`scripts/ir_r1_no_egress_broker.ps1:253`–`279` dereferences `$stateRoot`. The
preflight is called at lines `1387`–`1388`, but `$stateRoot` is not assigned until
line `1427`. Under StrictMode, every ordinary invocation therefore fails before the
intended lifecycle can proceed.

Replacement Candidate 6 must compute or pass the exact candidate state root before
capacity preflight while preserving the required pre-mutation and readiness
ordering, and must validate that explicit value. It must never rely on an
uninitialized ambient variable.

## P1 — deadline expiry calls a nonexistent Job Object method

Deadline-expiry paths at `scripts/ir_r1_no_egress_broker.ps1:2817` and `2851` call
`[MrieIrS1BrokerJob]::Terminate(...)`, but the class exposes only `Open`, `Active`,
and `Stop` at lines `1059`–`1084`. Both expiry paths therefore fail at the point
that must terminate the contained process first.

Replacement Candidate 6 must route deadline-first termination through one actually
defined and audited Job termination primitive. It may use the existing `Stop` only
if that method's semantics are exact, or define and test the intended `Terminate`
signature. Both expiry sites must be exercised.

## P1 — deadline permits may be stale and are insufficiently bound

The resolver mints a permit at `scripts/ir_r1_no_egress_broker.ps1:2865`–`2877`.
The consumer at lines `2880`–`2905` does not independently reread the monotonic
clock and accepts arbitrary nonempty stage and transition values. A scheduler pause
can therefore cross the deadline before a batch, continuation, completion, or
terminal action.

Replacement Candidate 6 must independently reread the monotonic clock at
consumption; enforce exact enumerated stage, transition, command identity, command
hash, and sequence bindings; terminate first if expired; and keep consumption
immediately adjacent to the governed action.

## P1 — retained-handle capacity cannot support the governed maximum

A valid two-command maximum contains approximately 109 identities before inventory.
Reopening 74 inventory members at `scripts/ir_r1_no_egress_broker.ps1:4452`–`4465`
exceeds the 128-handle cap on the twentieth reopen. The
`fast_schedule_capacity_boundary` fixture at
`scripts/invoke_ir_r1_offline_verification.ps1:1840`–`1842` instead uses a 250 ms
child and yields only approximately five samples per command; it does not prove the
required roughly 200-plus-200 sample envelope or the cap-plus-one rejection.

Replacement Candidate 6 must redesign the retained registry and inventory so the
inventory reuses already retained handles and formally proves peak handles do not
exceed the cap, or coherently change the cap with a complete handle proof. The
timing approximation must be replaced by a deterministic forced 200-plus-200
sample boundary and a cap-plus-one proof.

## P1 — monitor-overrun fixture contradicts its terminal expectation

The fixture combines ten 50 ms samples and a forced 325 ms delay while a 2,000 ms
child remains active. The broker therefore records `NONE` at
`scripts/ir_r1_no_egress_broker.ps1:3405`–`3417`, while the adversarial assertion at
`tests/test_ir_s1_boundary_adversarial.py:1845` and the security assertion at
`scripts/security_check.ps1:2183` require `CHILD_EXITED`.

Replacement Candidate 6 must deterministically force or handshake child exit before
terminal observation, or make the governed evidence expectation match the actually
guaranteed state without weakening the overrun and no-catch-up proof.

## P1 — durable inventory sealing precedes its publication-state transition

The broker durably writes the inventory at
`scripts/ir_r1_no_egress_broker.ps1:4527`–`4538`, but does not change
`publicationStage` to `INVENTORY_SEALED` until line `4548`. Fallible identity
acquisition, read, size, and hash work at lines `4539`–`4547` occurs in between. A
failure there enters the pre-inventory catch and can create uninventoried failure
evidence after the inventory has already been sealed.

Replacement Candidate 6 must transition publication state as part of, or exactly at,
the durable seal boundary before any fallible post-seal work. Every catch must infer
the durable seal state so that no later file can be created.

## P1 — the mandatory focused gate retains a stale Candidate 4 assertion

`tests/test_ir_s1_synthetic_gate.py:675`–`678` still asserts Candidate 4, while
`src/mrie/doctor.py:58`–`60` and `tests/test_cli.py:215`–`219` identify Candidate 5.
That stale test is mandatory through `scripts/check.ps1:20`–`26`, so the required
focused gate cannot pass for this candidate.

Replacement Candidate 6 must update the mandatory assertion and every exact status,
version, and identity pin consistently to Candidate 6.

## P1 — a mandatory scenario exceeds the coordinator's path bound

The completion-handoff rehearsal identity at
`tests/test_ir_s1_boundary_adversarial.py:2944`–`2947` is 47 characters. Its state
root is 183 characters and its batch path is 223, exceeding the coordinator's hard
derived bound of 221 at `scripts/invoke_ir_r1_offline_verification.ps1:336`–`343`.
The mandatory Candidate 5 scenario is therefore rejected by its own path-capacity
preflight.

Replacement Candidate 6 must derive the bound from the actual longest governed
identity and path—at least 223 characters and still no more than the 240-character
hard ceiling—and update all sentinels, contracts, hashes, and pins. Alternatively,
it may coherently shorten the governed identity everywhere. It must not exempt the
scenario.

## P2 — deadline crossing during a full-batch flush yields inconsistent evidence

At `scripts/ir_r1_no_egress_broker.ps1:3161`–`3207`, the broker advances sequence
10 before the batch write, but it does not update timestamps until lines
`3216`–`3217`. If the deadline crosses during that flush, the timeout diagnostic at
lines `2972`–`2984` records sequence 10 with sample 9 timestamps. That contradicts
the invariant asserted at `tests/test_ir_s1_boundary_adversarial.py:1923`–`1928`
and `scripts/security_check.ps1:1494`–`1512`.

Replacement Candidate 6 must make sequence and timestamp observation state advance
atomically before the fallible flush, or snapshot a self-consistent prior state.
The timeout diagnostic and every validator must enforce the same invariant.

## Review method, reconciliation, and limitations

The reviewer performed a full read-only exact-byte static review, independently
re-hashing all nine identities at opening and closing. No project code, test, script,
gate, doctor, `.venv`, or synthetic lifecycle was executed. Static review cannot
provide runtime proof. The existing `Add-Type` / `csc` execution-review trust-base
limitation remains documented and was not counted as an additional finding.

## Execution and authority boundary

Candidate 5 is rejected, not accepted, and must never be executed. It cannot support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 6 may proceed only as project-local offline design and implementation
inside the active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint.
It requires a new exact freeze and fresh independent exact-byte static review before
any synthetic execution.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed. Live retrieval, egress, environment repair,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized. This rejection cannot
be converted into approval.
