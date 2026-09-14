# IR-S1 Replacement Full Candidate 2 — Independent Rejection

**Review date:** `2026-09-14`
**Governance recording timestamp:** `2026-09-14T09:15:53-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 2 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 98,658 | `509CF98BE6929E99C8C292DCCBE242122D400C6C0CA1DD94B72851AB46C4488A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 136,200 | `1F255D28DC48B6F54018566297664B2E0F68EE1C866FF3378E03B94FB888EDFC` |
| `tests/test_ir_s1_boundary_adversarial.py` | 93,301 | `EFB6AFC6ACB456909582CFB5E0D81A63FAF474A309DE1389434FAA17A5D5917C` |
| `scripts/check.ps1` | 16,819 | `8BE6913A99C53C649F0DDB72B7989E325AEB48749DE074885529C91E5958DD88` |
| `scripts/security_check.ps1` | 59,754 | `8D2B5E53E06CC84D9BAC4BC440DAD449CD21FB61DA8BF3AB6FDEA424BA34B4DA` |
| `src/mrie/doctor.py` | 36,280 | `6F4A0DC129FAAB688A90DA84E6B09A553FD6EE9027B8B4530C1CA7B4EE9509D2` |
| `tests/test_cli.py` | 12,017 | `9C4D8B096F3B8BF87940AF92A9A3EF09C7BC5077A4C8D4AE312EB637AA74CB29` |
| `tests/test_doctor.py` | 36,958 | `2E9CC8A76EDA84C3BDF1C7E69C28E72F1714A35D93224835256DED1B547A15BE` |
| `tests/test_ir_s1_synthetic_gate.py` | 18,339 | `E26F0B5D77A95D726CEC3497317A74098D010C59FD59980FFBCA7CB411CC7771` |

Before this record was written, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The verdict applies only to these exact identities.

This is the second full nine-file replacement candidate. It does not merge, replace,
or relabel the earlier rejected artifacts. Replacement Full Candidate 1 remains
`REJECT / TWO_P1 / ONE_P2 / ZERO_P3` under
[`ir_s1_replacement_full_candidate_1_rejection.md`](ir_s1_replacement_full_candidate_1_rejection.md),
and the earlier broker-only draft remains `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3`
under [`ir_s1_first_broker_candidate_rejection.md`](ir_s1_first_broker_candidate_rejection.md).

## P1 — fake mutation and disposition were not atomic

The fake mutation/disposition sequence did not make each mutation atomic with its
applicable disposition. In particular, `mutate_then_throw` did not exercise the
post-mutation, pre-disposition uncertainty window. The candidate therefore did not
prove fail-closed recovery and cleanup when a mutation may have occurred without a
durably corresponding disposition.

Correction must make the mutation/disposition boundary production-shaped and prove
the post-mutation, pre-disposition uncertainty case, including fail-closed cleanup
and exact reconciliation.

## P1 — mandatory scenario matrices contradicted one another

The coordinator and security-check cleanup matrices contradicted the broker and
tests for `mutate_then_throw` and four `continuous_*` drift cases. As written, those
five mandatory scenarios could not all satisfy the dedicated gate.

Correction must establish one canonical scenario contract shared by the
coordinator, broker, security gate, and tests, and must prove every mandatory
scenario against that same contract.

## P1 — fake policy model was not production-shaped completely

The fake policy model omitted parts of the ADR-required production shape, including
associated security filters, the `ActiveStore` and policy-source projection, and
complete service, profile, and effective-policy fields.

Correction must model and bind the complete required policy, filter, store/source,
service, profile, and effective-policy state and prove fail-closed reconciliation
for each governed field.

## P1 — monitor cadence could mask skips and overruns

The 50 ms monitor accepted lateness or catch-up spanning four cadences. That behavior
could mask skipped observations or monitor overrun, and the candidate included no
explicit overrun scenario.

Correction must define and enforce a fail-closed cadence/overrun contract that cannot
convert skipped observations or delayed catch-up into successful continuous proof,
and must include an explicit overrun scenario.

## P1 — authorization did not bind all governing executable identities

The canonical authorization payload and its hash did not bind the exact coordinator,
broker, runtime, and other governing executable/configuration identities before
readiness. The candidate therefore could not establish that the authorized bytes
were the exact bytes governing later readiness and lifecycle decisions.

Correction must bind every governing executable, runtime, and configuration identity
in the canonical authorization payload/hash before readiness and must revalidate
those bindings at each required boundary.

## Prior P2 disposition

Candidate 1's unexpected-evidence-artifact P2 appears closed in these reviewed bytes.
The fresh Candidate 2 review reported `ZERO_P2`; that closure does not offset or
downgrade any of the five P1 findings and does not convert Candidate 2 into an
executable or accepted candidate.

## Execution and authority boundary

The reviewer performed a read-only static review. The nine-file candidate was not
executed; no script, test, dedicated gate, doctor command, or synthetic evidence ran.
No environment repair or dependency change occurred.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed.

Candidate 2 is rejected, not accepted, and must never be executed. It may not support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 3 may proceed only as project-local offline implementation inside the
active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint. It requires a
new exact freeze and fresh independent exact-byte static review before any synthetic
execution. This rejection cannot be converted into approval.
