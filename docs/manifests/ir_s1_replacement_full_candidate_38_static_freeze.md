# IR-S1 Replacement Full Candidate 38 — Unexecuted Static Freeze

**Freeze date:** `2026-09-28`
**Preparation timestamp:** `2026-09-28T12:04:54-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `17c6c006e1a5353f43b2432cee1f92f221bb4b1d`
**User authorization:** `explicitly authorize recording this rejection and a narrowly bounded Candidate 38 offline correction for all three findings.`
**Scope:** bounded Tier 3 correction of Candidate 37's two lifecycle P1 findings and one inherited governance-chronology P3, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 37 rejection incorporated

Fresh independent review rejected Candidate 37 `TWO_P1 / ZERO_P2 / ONE_P3`.
The mandatory focused and full regression surfaces still required the temporary
pending-review lifecycle state and therefore could not survive the required
authorization transition. The lifecycle helper accepted a known marker as a
substring without requiring an exact standalone line and did not reconcile the
separate current-candidate and active-checkpoint headers. Candidate 36's
incorporated outcome also claimed a recording time later than its first
containing Git commit. Candidate 37 is unexecuted, not accepted, rejected, and
must never be executed. Exact review evidence is in
[`ir_s1_replacement_full_candidate_37_rejection.md`](ir_s1_replacement_full_candidate_37_rejection.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 43,586 | `C79C5E298DEE571F642966AD6076A242D786F59ACBFB699158FDACE0DE9106A1` |
| `tests/test_cli.py` | 12,896 | `A95783F69B296FC2FDE74F4496AD57C5D4284F3445B587F0370988CD23C6C41A` |
| `tests/test_doctor.py` | 51,800 | `6968B705CFB038623C859FAA2A8FF5E8FAC2702A644364EC2DE587D24A7DA092` |
| `tests/test_ir_s1_synthetic_gate.py` | 356,180 | `C12988A4A57E80F2BDD1659E892734FF97DEB146A029EAE8280B3A2CD606DF9F` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`0F37A27B92B5FBB6511D64D487AE4A6498FA0BF6E32269751ED814A931ADCB0D`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## One authoritative lifecycle state

Candidate 38 keeps immutable historical retirement/rejection anchors and adds
Candidate 37's terminal rejected disposition. It retains the same three
permitted lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`, which remains unexecuted and has no
   execution authority; and
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`, which remains unexecuted and
   binds only one later exact bounded offline action after a separate user
   decision and governance commit.

The current-candidate header is now one exact, state-neutral control anchor.
The active-checkpoint header contains exactly one stable
`CANDIDATE_38_GOVERNED_LIFECYCLE` token and no duplicate pending, accepted,
authorized, executable, or no-authorized-candidate claim. Only the exact
`**Candidate 38 lifecycle:**` line carries current state.

`_current_candidate_lifecycle_state()` splits the document into lines, requires
the exact control anchor once, requires exactly one active-checkpoint line and
one active token, rejects the two stale contradictory-header forms found in
review, requires exactly one lifecycle-prefixed line, and returns a state only
when that complete line equals one of the three frozen anchors. Known marker
text with leading or trailing material, a missing/duplicate/unknown marker, or
contradictory control header returns no state and makes `phase.current` fail
closed.

## Lifecycle-aware mandatory regressions

The committed-phase doctor regression and mandatory synthetic selector now
require the detected current state to be one member of the frozen three-state
set instead of hard-coding pending. CLI human and JSON regressions require
exactly one of those state reports. The synthetic-root transition regression
still substitutes and admits each state independently.

New static regression definitions require:

- a known marker with trailing contradictory text to fail;
- appended pending/not-executable text or a second contradictory
  current-candidate control header to fail; and
- a stale `No execution-authorized candidate exists.` claim in the active
  checkpoint header to fail.

The future acceptance and authorization governance commits can therefore
change only the sole lifecycle line while every mandatory regression continues
to verify and report the committed state.

## Exact correction fingerprints

Using the same convention as Candidate 37, the ordered lifecycle-anchor mapping
is compact UTF-8 JSON with state names as keys and exact lines as values. It is
589 bytes at SHA-256
`823ED6B6FC0AA444050771E273C834F51F4692CAE0CED48D3855ECAA36ED32AC`.

The compact ordered UTF-8 JSON object with keys `control_anchor` and
`active_token` is 284 bytes at SHA-256
`2B69E5724A22DA803354252F8A0F25D3238E278DAEBA9BE570D3B7C8269E4A04`.

The exact `_current_candidate_lifecycle_state()` source is 1,154 UTF-8 bytes at
SHA-256
`4D033B6D0D356AF54A5C2893273DF0CE31485EB4BB269A7DC5270FB1C2E7D2C0`.

The nine named CLI/doctor/synthetic lifecycle regression function chunks,
extracted by Python AST in this declared file/name order and joined by one LF,
are 18,642 UTF-8 bytes at SHA-256
`4D224C80E761EEC8D2E563DE855D9790FB5EAF7716BE7D7A0590E4C5B60D2890`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_38_governance_anchors`;
4. `tests/test_doctor.py::test_doctor_candidate_38_anchors_match_committed_current_phase`;
5. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_38_lifecycle_state`;
6. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_38_lifecycle_states`;
7. `tests/test_doctor.py::test_doctor_rejects_candidate_38_lifecycle_marker_with_trailing_text`;
8. `tests/test_doctor.py::test_doctor_rejects_candidate_38_contradictory_control_headers`; and
9. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Candidate 36 chronology amendment

The Candidate 36 outcome now labels its original `07:47:00` claim as
superseded and records the first-containing commit's authoritative
`2026-09-28T07:43:13-04:00` author/committer timestamp. The amendment preserves
the original mistaken value transparently and changes no execution fact,
finding, evidence identity, authority disposition, or retired/never-rerun
boundary.

## Preserved failure evidence

Candidate 38 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction continues to classify them
as a disjoint 98-root set:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static fingerprints and inventory

The coordinator, broker, gate, security script, and adversarial module are
byte-identical to Candidate 37. Their established code-surface fingerprints and
Candidate 36 implementation contracts remain exact. The focused inventory
remains 68 unique selectors: 15 synthetic plus 53 adversarial. Coordinator and
broker command inventories remain 38 and 76. Coverage floors remain 90% and no
omission entries exist.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle-anchor, control-anchor, helper-source, and nine-function
  regression fingerprints;
- unchanged selector and coordinator/broker command-inventory reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates; and
- Git whitespace, governance, and runtime-residue checks.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No Candidate 38 runtime result or `PASS_SYNTHETIC`
evidence exists.

## Review and execution boundary

Candidate 38 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, exact lifecycle/control lines and exclusivity logic,
regression definitions, Candidate 36 chronology amendment, both preserved
aggregates, unchanged static fingerprints, selector and command inventories,
governance, and unchanged security, no-egress, coverage, omission, and
authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user
acceptance of the exact reviewed commit and manifest may change the sole
lifecycle marker to the accepted-but-not-authorized state. Acceptance alone
cannot authorize execution. A later separate exact user decision and governance
commit would be required to change it to the one-execution-authorized state.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
