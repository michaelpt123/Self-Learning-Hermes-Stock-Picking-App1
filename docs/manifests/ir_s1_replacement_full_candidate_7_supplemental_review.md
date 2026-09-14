# IR-S1 Replacement Full Candidate 7 — Supplemental Independent Review

**Review completion date:** `2026-09-14`
**Governance recording timestamp:** `2026-09-14T19:30:40-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 7 — Unexecuted Static Candidate`
**Review type:** supplemental, read-only, exact-byte static review
**Supplemental disposition:** `SUPPLEMENTAL REVIEW / THREE_ADDITIONAL_P1 / ORIGINAL REJECT UNCHANGED`
**Original verdict:** `REJECT / NINE_P1 / ZERO_P2 / ONE_P3` — historically unchanged
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact candidate identity binding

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

Before this governance edit, all nine live files were independently re-hashed and
their byte lengths were checked against the original Candidate 7 rejection record;
all matched exactly. The supplemental findings apply only to these exact identities.

The original rejection record,
[`ir_s1_replacement_full_candidate_7_rejection.md`](ir_s1_replacement_full_candidate_7_rejection.md),
was 11,491 bytes at SHA-256
`03B7DF9B02143E3C47DCD8346D1519D7835567ECBE04D5812B85E50CB5DFC1DB`
before this supplemental record was created. It is not edited, superseded, or
recounted by this addendum.

## Additional P1 — mandatory gate requires an obsolete timeout transition

`tests/test_ir_s1_synthetic_gate.py:460`–`463` requires the record-contract tuple
entry `CREATE_ONCE_AFTER_DEADLINE_FIRST_ZERO_PROCESS_RECONCILIATION`. The
coordinator at `scripts/invoke_ir_r1_offline_verification.ps1:502`, broker at
`scripts/ir_r1_no_egress_broker.ps1:429`, and actual tuple mirror at
`tests/test_ir_s1_boundary_adversarial.py:335`–`338` instead use
`CREATE_ONCE_AFTER_TERMINATE_FIRST_BOUNDED_RECONCILIATION`. The mandatory subset
assertion therefore fails against the candidate's actual governed tuple.

Replacement Candidate 8 must establish exact parity for this transition across the
source tuple, every mirror, and the mandatory gate, then regenerate and independently
verify all affected digests and pins.

## Additional P1 — terminal competing-outcome semantics are inconsistent

The broker assigns `terminalCompetingOutcome` from `terminalReason` at
`scripts/ir_r1_no_egress_broker.ps1:6856` and emits it at line `5722`. Ordinary
success therefore emits `COMPLETE`, while governed scenarios emit their exact
terminal reasons. The Python validator at
`tests/test_ir_s1_boundary_adversarial.py:3217` permits only `NONE` or `TIMEOUT`, so
valid broker output cannot satisfy the frozen consumer contract.

Replacement Candidate 8 must define and enforce exact competing-outcome semantics:
a fresh valid permit observes `NONE`; timeout precedence observes `TIMEOUT`; an
outcome with no permit context observes `NONE`; and every consumer must correlate
the value with the same permit, deadline, terminal reason, and transition chain.

## Additional P1 — next-deadline transition pause can deadlock

After `child-ready-0002.json`, the coordinator at
`scripts/invoke_ir_r1_offline_verification.ps1:2246`–`2249` waits only for lease 2,
terminal, or failure evidence. The broker times out the predecessor permit before it
can create deadline 2 or lease 2, then waits for the coordinator's synthetic cleanup
before publishing terminal evidence. Because the coordinator does not admit the
predecessor `command-timeout-observed-0001.json` state, both sides can wait forever.

Replacement Candidate 8 must allow and semantically validate
`command-timeout-observed-0001.json` as the finite alternate at this exact boundary,
use it to break the cleanup wait, require `child-ready-0002.json` to exist, and prove
that `command-deadline-0002.json`, prestart 2, lease 2, lease-consumed 2, child-running
2, output 2, and complete 2 are all absent.

## Inventory-seal correction refinement — not an additional finding

The original rejection's `inventory_seal_failure` correction direction is refined
without adding a fourth supplemental finding. Replacement Candidate 8 must remove
the coordinator's early self-throw, the broker's pre-seal sleep, and any generic
writer injection. The governed injection must occur only after retained readback,
hash verification, namespace verification, and the `INVENTORY_SEALED` transition,
but before terminal publication. This preserves the intended proof that no new
uninventoried evidence can be created after durable sealing.

## Review method and unchanged authority boundary

This was a supplemental read-only exact-byte static review. No project code, test,
script, gate, doctor, `.venv`, or synthetic lifecycle was executed, and no candidate
file was edited. Static review cannot supply runtime proof.

The original Candidate 7 verdict remains exactly
`REJECT / NINE_P1 / ZERO_P2 / ONE_P3`; this supplement does not rewrite its issued
count or alter its rejection manifest. Candidate 7 remains rejected, unaccepted,
unexecuted, and never executable. Replacement Candidate 8 may proceed only through
project-local offline design and implementation within
`OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed. Live retrieval, egress, environment repair,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized.
