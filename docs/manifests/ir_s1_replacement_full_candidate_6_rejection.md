# IR-S1 Replacement Full Candidate 6 — Independent Rejection

**Review timestamp:** `2026-09-14T17:08:50-04:00`
**Governance recording timestamp:** `2026-09-14T17:12:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 6 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / SEVEN_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 151,204 | `A124E75B0D111E29295E4B2B7BBD468B4EF03A41949E9469E2A0FE3C840AAA6B` |
| `scripts/ir_r1_no_egress_broker.ps1` | 302,964 | `9555172EDDE713DCB5AFA002F218B975E3FE2ECC92885C9622B9B6C778912FBF` |
| `tests/test_ir_s1_boundary_adversarial.py` | 163,365 | `D7CA56EB23A22E8C961C2C0E3279DCD533E279C15BE94024E89934D9D542DAC6` |
| `scripts/check.ps1` | 18,637 | `D38B2D8AA78E7A1B2156A8563623665C10A412BC0DB10A210F370D7C85816373` |
| `scripts/security_check.ps1` | 177,478 | `6969E11AF71D810209F510CB284F353CB9B706B19249660BE619F3DF923E5C26` |
| `src/mrie/doctor.py` | 37,023 | `0D61045C3250CCFC10A746042838B0F67ACE56AAC1AB4BD529973117A7D049C0` |
| `tests/test_cli.py` | 12,416 | `0E2745181E6B5349E46C79544090944AF1EF3E911FEB270F5F3ED81C2CB90E09` |
| `tests/test_doctor.py` | 37,951 | `8ECEAEFA5959709AE6B464CD1E5D97F8578E124CCF633C006A880C77BAB87878` |
| `tests/test_ir_s1_synthetic_gate.py` | 30,765 | `981895B4E166ACD7F1C47BC6C077C33F128DEB62274F656A296BA3456F1E0ADB` |

**Canonical 41-contract tuple SHA-256:**
`E8BEB56806BA2EC8F854D35FF5A2F4FFBD132AD5D15DB72F35EBFE934DE9ED90`

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The 41-contract tuple was independently re-encoded in its
canonical compact JSON form and re-hashed; it also matched exactly. The verdict
applies only to these exact identities and tuple.

This is the sixth full nine-file replacement candidate. It does not merge, replace,
or relabel any earlier rejected artifact. Replacement Full Candidates 1 through 5
remain rejected under their separate immutable governance records.

## P1 — two inventoried bootstrap identities are not retained

The coordinator creates `state-root-reservation.json` at
`scripts/invoke_ir_r1_offline_verification.ps1:1836`–`1840`. The broker lists that
record and the conditional unexpected-state record at
`scripts/ir_r1_no_egress_broker.ps1:1826`–`1844`, but validates only their
provenance. The inventory later requires every member to exist in the retained
identity registry at broker lines `4993`–`5004`. A valid lifecycle can therefore
fail at inventory publication.

Replacement Candidate 7 must have the broker retain both bootstrap identities in
the governing registry before they can become inventory members, preserving their
exact provenance, create-once, and no-substitution properties.

## P1 — deadline-permit validation is not adjacent to the protected transition

The permit consumer reads the monotonic clock at
`scripts/ir_r1_no_egress_broker.ps1:3199`, then performs retained identity I/O and
hash validation from lines `3217`–`3219` through `3250` without one final clock read
before the protected transition at lines `3257`–`3280`. For a next-command
transition, permit consumption continues through line `5440`, but the next command's
deadline is not issued until line `5446`. A pause in either gap can cross expiry or
leave the transition outside any active command deadline.

Replacement Candidate 7 must perform a final adjacent monotonic-clock read after all
permit validation and immediately before the protected transition. It must issue the
next command deadline inside the same protected transition so no next-command state
exists without its deadline.

## P1 — permits omit the exact command descriptor and child identity

The permit context at `scripts/ir_r1_no_egress_broker.ps1:3066`–`3081`, permit
fields at lines `3156`–`3168`, and validation at lines `3227`–`3250` bind the
ordinal, deadline, and policy state, but not the exact executable, arguments,
working context, or child identity. The focused test at
`tests/test_ir_s1_boundary_adversarial.py:3784`–`3796` freezes the same deficient
11-field shape.

Replacement Candidate 7 must define one canonical command-descriptor hash and bind
the exact executable, arguments, working context, child PID, and child start identity
through the deadline, context, permit, and consumer. It must add mutation and replay
cases that prove substitution is rejected.

## P1 — terminal eligibility precedes containment and reconciliation

The broker decides terminal eligibility at
`scripts/ir_r1_no_egress_broker.ps1:6065`–`6089` before scenario-specific handling
and reconciliation at lines `6222`–`6224`. Drift paths at lines `5858`–`5860` and
`5941`–`5951`, and active cleanup at lines `5964`–`5982`, can fail after that
decision. The `BINDING_REJECTED` branch at line `6050` also bypasses terminal
deadline enforcement.

Replacement Candidate 7 must complete outcome-specific containment and
reconciliation before terminal eligibility is decided, and require a fresh terminal
permit for every non-timeout outcome, including binding mismatch. Terminal evidence
must never be published from a stale pre-reconciliation decision.

## P1 — evidence-capacity constants understate the actual maximum

Coordinator constants at
`scripts/invoke_ir_r1_offline_verification.ps1:99`–`101` declare per-command and
aggregate maxima of 55 and 189. The actual path reaches 55 files before output and
projects one additional file at lines `3062`–`3067`; output is then written at lines
`3097`–`3099`, producing 56 per command and 190 in aggregate. The focused assertion
at `tests/test_ir_s1_boundary_adversarial.py:2788`–`2794` therefore fails.

Replacement Candidate 7 must use coherent proven maxima of 56 per command and 190
aggregate, or prove and implement a safe earlier identity release. Every capacity
constant, derivation, preflight, boundary test, hash, and status pin must agree.

## P1 — convergence loops have no monotonic bound

The monitor reconciliation loop at
`scripts/ir_r1_no_egress_broker.ps1:2955`–`2957` and capacity reconciliation loop at
lines `3720`–`3722` can repeat without a monotonic deadline or iteration bound. A
backend or reconciliation defect can therefore prevent the fail-closed lifecycle
from terminating.

Replacement Candidate 7 must impose a bounded monotonic reconciliation policy on
both loops and fail closed when convergence is not reached. It must include a
deterministic nonconvergence injection that proves the bound and terminal handling.

## P1 — deadline expiry observes Job state before termination

The expiry path claims the terminate-first invariant at
`scripts/ir_r1_no_egress_broker.ps1:3005`–`3006`, but invokes `Active` at line
`3007` before `Terminate` at line `3008`. If that observation throws, the child can
remain active and the required first safety action never occurs.

Replacement Candidate 7 must invoke the audited Job termination primitive first,
then perform only bounded reconciliation and post-termination observation. It must
inject an observation failure to prove that no fallible pre-termination query can
strand the child.

## Review method, reconciliation, and limitations

The reviewer performed a full read-only exact-byte static review and independently
re-hashed all nine identities at opening and closing. No source or governance file
was edited by the reviewer. No project code, test, script, gate, doctor, `.venv`, or
synthetic lifecycle was executed. Static tests in the noted paths are marker-only and
do not establish runtime behavior. Static review cannot provide runtime proof. No P2
or P3 finding was reported.

The existing `Add-Type` / `csc` execution-review trust-base limitation remains
documented and was not counted as an additional finding.

## Execution and authority boundary

Candidate 6 is rejected, not accepted, and must never be executed. It cannot support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 7 may proceed only as project-local offline design and implementation
inside the active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint.
It requires a new exact freeze and fresh independent exact-byte static review before
any synthetic execution.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed. Live retrieval, egress, environment repair,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized. This rejection cannot
be converted into approval.
