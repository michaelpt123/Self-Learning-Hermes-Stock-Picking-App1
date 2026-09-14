# IR-S1 Replacement Full Candidate 7 — Independent Rejection

**Review completion date:** `2026-09-14` (the reviewer supplied no exact completion time)
**Governance recording timestamp:** `2026-09-14T18:54:18-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 7 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / NINE_P1 / ZERO_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 162,388 | `623EA41BF9943C8DCB43EB927E0D4FEF791806D980151E7751EA85C69E308B07` |
| `scripts/ir_r1_no_egress_broker.ps1` | 335,318 | `6EE8F02C8C13B2E34B5C5366B7282E3C85C866704A9F97964931CDAB27560A8C` |
| `tests/test_ir_s1_boundary_adversarial.py` | 174,791 | `D323A926D4485A625284D37CE479F80F1ACDC63C318DB4F3179E0DFFC17A666C` |
| `scripts/check.ps1` | 19,306 | `97319CF60822BECC241EAF29D492AEBFC10E51567381664F05636596C6EFF7CF` |
| `scripts/security_check.ps1` | 191,934 | `47C64429B3947F961C64B7BDB00637CD0DCB4CAA99361667B536D84AB8804CEA` |
| `src/mrie/doctor.py` | 37,023 | `2C7166D113DCCB849A1423486018BEE51EEB6DF400046465834497001DCA4856` |
| `tests/test_cli.py` | 12,416 | `F92013C72AA26C220A72D42B9AB832EF838C0CC3519683A92ECF9BF7752DE83B` |
| `tests/test_doctor.py` | 37,951 | `5E6AA039F07214AA18E43D98D0D6939CC61983FD89A0B8BB5BE47570ECC628B5` |
| `tests/test_ir_s1_synthetic_gate.py` | 32,085 | `88DBEA3FD183216BD9FA09A8C3715F20E333C10477A80B30E968018CA0074921` |

**Actual canonical 41-contract digest:**
`67BB3FF36DB92F193EB2A7107393A874163408B5CF739A88AEAE74222E8EB057`

**Canonical encoding length:** `5,076` compact ASCII JSON bytes

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The 41-contract tuple was independently extracted,
encoded as compact ASCII JSON, and re-hashed. Its actual digest and byte length
matched the reviewer-corrected values above, not the candidate's false
`C4CABAE358D434267F760FE413CF2F872153208193E9E40AB330BFD8B09D7554`
pin. The verdict applies only to these exact identities.

This is the seventh full nine-file replacement candidate. It does not merge,
replace, or relabel any earlier rejected artifact. Replacement Full Candidates 1
through 6 remain rejected under their separate immutable governance records.

## P1 — the mandatory synthetic gate pins a false contract digest

`tests/test_ir_s1_synthetic_gate.py:435`–`445` expects
`C4CABAE358D434267F760FE413CF2F872153208193E9E40AB330BFD8B09D7554`.
The actual canonical compact ASCII JSON representation of the 41 contracts is 5,076
bytes and hashes to
`67BB3FF36DB92F193EB2A7107393A874163408B5CF739A88AEAE74222E8EB057`.
The mandatory focused gate therefore cannot pass on these frozen bytes.

Replacement Candidate 8 must reconcile the source contract tuple, independently
recompute the canonical digest and encoding length, and repin every exact consumer
to the one verified value.

## P1 — the terminal reader omits nine fields emitted by the writer

The broker's terminal writer at
`scripts/ir_r1_no_egress_broker.ps1:5649`–`5737` emits 87 fields. The coordinator's
reader at `scripts/invoke_ir_r1_offline_verification.ps1:790`–`801` and
`2913`–`2992` permits only 78. It omits bootstrap count and digest, reconciliation
receipt hash, terminal competing outcome, permit-consumed state, permit disposition,
final ticks, gate sequence, and transition hash.

Replacement Candidate 8 must make writer and reader schemas exactly symmetrical and
add semantic coordinator validation for all 87 fields, including value, provenance,
hash-chain, transition, and terminal consistency—not merely presence.

## P1 — two timeout scenarios are absent from the frozen registry and consumers

The broker recognizes `next_deadline_transition_pause` and
`posttermination_observation_failure` at
`scripts/ir_r1_no_egress_broker.ps1:6620`–`6633`. The coordinator's timeout registry
at `scripts/invoke_ir_r1_offline_verification.ps1:2733`–`2741` omits both, so its
non-timeout path rejects their governed evidence. The adversarial harness at
`tests/test_ir_s1_boundary_adversarial.py:2139`–`2191` also falls through to the
batch-flush branch instead of validating the intended scenario semantics.

Replacement Candidate 8 must define one frozen timeout-scenario registry used by
the coordinator, broker, security gate, adversarial harness, and every semantic
consumer, and must give both scenarios their own exact validation branches.

## P1 — the inventory-seal-failure proof is unreachable

For `inventory_seal_failure`, the coordinator closes its handles and then throws at
`scripts/invoke_ir_r1_offline_verification.ps1:2824`–`2841`; its proof at lines
`2844`–`2891` is unreachable. Meanwhile the broker sleeps at
`scripts/ir_r1_no_egress_broker.ps1:5395`–`5408` and then writes inventory and
terminal evidence at lines `6902`–`6905`. The outer catch at coordinator lines
`3304`–`3468` exits nonzero, contradicting the test expectation at
`tests/test_ir_s1_boundary_adversarial.py:3569`–`3575`.

Replacement Candidate 8 must inject the failure in the broker immediately after the
durable inventory seal and before terminal publication. The coordinator must remain
on a normal proof path that validates the exact failure disposition and removes only
the exact governed namespace.

## P1 — canonical serializers use insertion order instead of recursive code-point order

ADR 0012 requires recursive code-point key sorting. Instead, the coordinator at
`scripts/invoke_ir_r1_offline_verification.ps1:214`–`218`, broker at
`scripts/ir_r1_no_egress_broker.ps1:151`–`155`, security gate at
`scripts/security_check.ps1:482`–`493`, and Python harness at
`tests/test_ir_s1_boundary_adversarial.py:1226`–`1231` serialize mappings in
insertion order. The coordinator payload itself places mode before job timeout at
lines `1880`–`1881`, while the broker expects the reverse order at lines
`1778`–`1779`.

Replacement Candidate 8 must use one recursive Unicode code-point canonical
serializer contract in every implementation and validator, then prove it with
independent known-answer vectors whose nested mappings and insertion orders are
deliberately shuffled. All affected hashes must be regenerated and reconciled.

## P1 — capacity evidence uses a contradictory classification

The broker writes capacity samples at
`scripts/ir_r1_no_egress_broker.ps1:4110`–`4138` with classification
`SYNTHETIC_CAPACITY_MATCH`. The validator at lines `1988`–`1991` requires every
`MATCH` classification to equal `ORDINARY_MONITORING_MATCH`. The governed capacity
path therefore rejects its own evidence.

Replacement Candidate 8 must define and use one governed classification value, or
a finite scenario-dependent classification mapping shared by the writer and every
validator. No open-ended or implicit exception is permitted.

## P1 — the fast-capacity two-command path is omitted from lease validation

The fast-capacity scenario executes two commands at
`scripts/ir_r1_no_egress_broker.ps1:5952`–`5964` and therefore creates two leases.
The coordinator helper at
`scripts/invoke_ir_r1_offline_verification.ps1:2767`–`2771` expects two leases only
for `success` and `replayed_lease`, so the valid fast-capacity evidence is rejected.

Replacement Candidate 8 must include fast capacity in the finite two-command
scenario set and bind each lease to its exact ordinal, predecessor, command
descriptor, deadline, permit chain, and child identity.

## P1 — the determinism test compares run-bound fields as invariants

The determinism test at `tests/test_ir_s1_boundary_adversarial.py:3778`–`3807` runs
with different authorization identifiers, removes only inventory SHA and token, and
then compares the entire terminal object. The broker terminal includes authorization,
envelope, and payload identities at `scripts/ir_r1_no_egress_broker.ps1:5650`–`5652`
and a run-bound reconciliation hash at line `5692`; these correctly differ between
runs, so the test cannot pass as written.

Replacement Candidate 8 must compare an explicit invariant projection and separately
assert that all run-bound fields differ where required and remain internally valid,
traceable, and cryptographically bound.

## P1 — post-termination failure evidence fabricates a successful first observation

In the post-termination failure scenario at
`scripts/ir_r1_no_egress_broker.ps1:4969`–`5018`, the first `Active` observation
throws. The timeout record at lines `5074`–`5094` nevertheless hardcodes that first
observation as an active-process count of zero. It therefore records an observation
that never succeeded and masks the injected failure.

Replacement Candidate 8 must model the first attempt explicitly as failed with no
process count, then record a separately identified later successful zero-process
observation. Schemas, broker output, coordinator validation, security checks, and
adversarial tests must all enforce this distinction.

## P3 — three stale candidate and schema labels remain

`tests/test_doctor.py:127` labels the active candidate as Candidate 5 while expecting
Candidate 7 behavior. `scripts/security_check.ps1:2248` still names terminal schema
v5 rather than v6, and line `2737` names monitor-overrun schema v5 rather than v6.

Replacement Candidate 8 must update these labels and every exact status/schema pin
consistently. These stale labels are counted as one P3 finding.

## Review method, reconciliation, and limitations

The reviewer performed a full read-only exact-byte static review and independently
re-hashed all nine identities at opening and closing; the hashes were unchanged. No
source or governance file was edited by the reviewer. No project code, test, script,
gate, doctor, `.venv`, or synthetic lifecycle was executed. Static inspection cannot
provide runtime proof. No P2 finding was reported.

The existing `Add-Type` / `csc` execution-review trust-base limitation remains
documented and was not counted as an additional finding.

## Execution and authority boundary

Candidate 7 is rejected, not accepted, and must never be executed. It cannot support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 8 may proceed only as project-local offline design and implementation
inside the active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint.
It requires a new exact freeze and fresh independent exact-byte static review before
any synthetic execution.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed. Live retrieval, egress, environment repair,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized. This rejection cannot
be converted into approval.
