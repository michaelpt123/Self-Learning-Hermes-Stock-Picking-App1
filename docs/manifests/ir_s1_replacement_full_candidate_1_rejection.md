# IR-S1 Replacement Full Candidate 1 — Independent Rejection

**Review timestamp:** `2026-09-14T07:59:16-04:00`  
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`  
**Candidate label:** `IR-S1 Replacement Full Candidate 1 — Unexecuted Static Candidate`  
**Review type:** fresh, independent, read-only, exact-byte static review  
**Verdict:** `REJECT / TWO_P1 / ONE_P2 / ZERO_P3`  
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_IN_PROGRESS`  
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`  
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 98,016 | `1BD90A7D4E553FBA86FC81A446CD15B1BD6A36C695F186EE8DD940C6D16D61F0` |
| `scripts/ir_r1_no_egress_broker.ps1` | 95,388 | `54FA704CE9B303B8F7F8D04E05C10A01435969B71EF1C5B90A8720B03D397BD9` |
| `scripts/check.ps1` | 16,168 | `BA03AF3D43D11C28229E5FEEFAE51D6538A94E6DF8B24DE6969BF9C0C2B8F515` |
| `scripts/security_check.ps1` | 59,304 | `ABE85FD06B709382D48F54C7B4B015F81CC4C359DCD2704874A4F35BFE07CCF4` |
| `src/mrie/doctor.py` | 36,280 | `6F4A0DC129FAAB688A90DA84E6B09A553FD6EE9027B8B4530C1CA7B4EE9509D2` |
| `tests/test_ir_s1_boundary_adversarial.py` | 73,053 | `898FBC86BE70EAEC4A66C853566C94348A25CD7C67232A1B0FC1CFE90827673D` |
| `tests/test_ir_s1_synthetic_gate.py` | 16,603 | `9D9B4379B761D3E1593038ED3A0A344B0E8972DE60EE1A886D91C6DB59523356` |
| `tests/test_doctor.py` | 36,958 | `2E9CC8A76EDA84C3BDF1C7E69C28E72F1714A35D93224835256DED1B547A15BE` |
| `tests/test_cli.py` | 12,017 | `9C4D8B096F3B8BF87940AF92A9A3EF09C7BC5077A4C8D4AE312EB637AA74CB29` |

The verdict applies only to these nine exact identities. They formed the first full
replacement candidate after the separately documented 19,031-byte first broker
draft. This record does not merge, replace, or relabel that earlier broker-only
rejection. The earlier draft remains `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3` under
[`ir_s1_first_broker_candidate_rejection.md`](ir_s1_first_broker_candidate_rejection.md).

## P1 — ordinary while-child policy revalidation was not continuously frozen

The candidate did not freeze monotonic-cadence continuous while-child revalidation
of the fake rule, filter, service, and profile fingerprints in ordinary monitoring.
It therefore did not prove that ordinary monitoring fails closed on rule/filter
drift or service/profile mismatch independently from injection-immediate
classification.

Correction must add the frozen monotonic cadence, continuous ordinary-monitoring
revalidation, fail-closed mismatch handling, and positive and negative proof that is
independent of the injected-fault classification path.

## P1 — fake mutation ledger and dispositions were not production-shaped

The fake mutation ledger and disposition records did not bind the complete required
production-shaped facts: authorization identities, strict sequence, exact intended
IPv4 and IPv6 rule operations, exact synthetic instance identifiers, complete rule
and filter fingerprints, and dispositions written before or with every exact
transition. Cleanup was not fully reconciled from those dispositions.

Correction must bind every listed field and transition, write the applicable
disposition before or atomically with the exact transition, and derive cleanup
reconciliation from the recorded dispositions.

## P2 — unexpected evidence artifacts were not rejected exhaustively

The candidate did not reconcile every evidence artifact's exact filename, schema,
writer, size, and permitted transition against the frozen record-contract manifest.
An arbitrary otherwise safe-named JSON artifact could therefore enter a
`PASS_SYNTHETIC` evidence set.

Correction must reject every unexpected artifact and add exact positive and negative
coverage for filename, schema, writer, size, and transition reconciliation.

## Execution and authority boundary

The reviewer performed a read-only static review. The nine-file candidate was not
executed, no script or test ran, the dedicated gate and doctor command did not run,
and no synthetic evidence was created. No environment repair or dependency change
occurred.

No real firewall, filter, BFE, service, profile, or policy-store access occurred. No
Job Object was activated around the real gate or IR-R1 launcher. No elevation, UAC,
network or source contact, live raw/private access, `M:` access, host-security
mutation, IR-R1 authority artifact, second vintage, or Tier 1 authority was created
or consumed.

The candidate is not accepted and may not support execution, Tier 1 authorization,
IR-R1 freeze preparation, or any live action. Project-local correction may continue
only inside the active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`
checkpoint. A corrected candidate requires a new exact freeze and fresh independent
review; this rejection cannot be converted into approval.
