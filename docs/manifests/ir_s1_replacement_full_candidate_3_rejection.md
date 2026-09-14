# IR-S1 Replacement Full Candidate 3 — Independent Rejection

**Review timestamp:** `2026-09-14T11:43:59-04:00`
**Governance recording timestamp:** `2026-09-14T11:46:46-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 3 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 106,127 | `BCB74B89B7177F63EDE9ACCE5684100ECD7023BF137C583C747844B3D1D89C7D` |
| `scripts/ir_r1_no_egress_broker.ps1` | 191,356 | `D3C940DC59DBEE2AA22914446514FC4F61C75832C88C7671ECF8223DD135180F` |
| `tests/test_ir_s1_boundary_adversarial.py` | 113,476 | `54A5939C7B63CD32CCF1B315C480C1AAE71BAEEA673640C455ED2955B68D7F9B` |
| `scripts/check.ps1` | 17,196 | `ED0239D5B89D3D1584E2275D2D74A3AA0780BB8D02F1ADE3D521F0B877518AFD` |
| `scripts/security_check.ps1` | 88,552 | `69A3B444DC0374C17867D32AA8A6311D836FA1CBBC0000CB2905DAC13DCB1BB5` |
| `src/mrie/doctor.py` | 37,007 | `B70C28BD86001982A87D55614E444C7A2DBAD23CC0C6BD1A634F4EBD308C31E9` |
| `tests/test_cli.py` | 12,229 | `E06EE0FE38D4B031BC768CBE6354E9D7D16A45B2280216731C07F82ED1EC8850` |
| `tests/test_doctor.py` | 37,951 | `D055E4B35F883C94165EF4161EDF39D842F9FE55F101137AB2BFDFA9B824AF84` |
| `tests/test_ir_s1_synthetic_gate.py` | 24,952 | `9194BF4D318C76CDEB28BA586F63A0FAC1B1E9C9E5F9BDE0C83AE5AEC504C21B` |

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The verdict applies only to these exact identities.

This is the third full nine-file replacement candidate. It does not merge, replace,
or relabel the earlier rejected artifacts. Replacement Full Candidate 2 remains
`REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3` under
[`ir_s1_replacement_full_candidate_2_rejection.md`](ir_s1_replacement_full_candidate_2_rejection.md),
Replacement Full Candidate 1 remains `REJECT / TWO_P1 / ONE_P2 / ZERO_P3`
under [`ir_s1_replacement_full_candidate_1_rejection.md`](ir_s1_replacement_full_candidate_1_rejection.md),
and the earlier broker-only draft remains `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3`
under [`ir_s1_first_broker_candidate_rejection.md`](ir_s1_first_broker_candidate_rejection.md).

## P1 — ordinary commands lacked an independent maximum deadline

The broker's `TimeoutDeadline` defaults to zero at
`scripts/ir_r1_no_egress_broker.ps1:2526` and becomes nonzero only for the
`command_timeout` scenario at lines 3913–3916. Ordinary commands therefore lacked
ADR 0012's required independent maximum monotonic deadline.

The monitoring loop also admitted and advanced a due 50 ms cadence sample beginning
at broker line 2610 before checking an already-expired command deadline at line
2653. That ordering permits evidence to be admitted after the maximum boundary and
can delay required termination and cleanup.

ADR 0012 lines 266–267 require command deadlines and monitoring cadence to use a
monotonic clock. Lines 476–477 additionally require the broker's maximum monotonic
deadline to stop the job and enter cleanup even when a command hangs. Candidate 3
did not satisfy that universal maximum or the required check ordering.

Replacement Candidate 4 must freeze a universal independent monotonic maximum for
every command and check it before accepting terminal outcomes, admitting or advancing
cadence evidence, or making any continuation decision. It must add exact adversarial
proof for a deadline crossed at those decision boundaries and for a hung ordinary
command, with prompt termination and cleanup.

## Reconciled prior findings and downstream evidence

All seven prior defects and the full downstream reconciliation otherwise passed in
the fresh Candidate 3 review. That positive evidence does not offset or downgrade
the sole P1 and cannot convert Candidate 3 into an executable or accepted candidate.

The review also records `Add-Type` / `csc` as an execution-review trust-base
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

Candidate 3 is rejected, not accepted, and must never be executed. It may not support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 4 may proceed only as project-local offline implementation inside the
active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint. It requires a
new exact freeze and fresh independent exact-byte static review before any synthetic
execution. This rejection cannot be converted into approval.
