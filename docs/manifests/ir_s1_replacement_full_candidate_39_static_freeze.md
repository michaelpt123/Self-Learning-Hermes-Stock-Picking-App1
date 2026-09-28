# IR-S1 Replacement Full Candidate 39 — Unexecuted Static Freeze

**Freeze date:** `2026-09-28`
**Preparation timestamp:** `2026-09-28T13:38:37-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `cf49590a1e94694fdec07948730a177ad970845f`
**User authorization:** `explicitly authorize recording this rejection and a narrowly bounded Candidate 39 offline correction that makes all non-lifecycle statements state-neutral, enforces an exact active-checkpoint contract, and tests transitions against the complete canonical phase document.`
**Scope:** bounded Tier 3 correction of Candidate 38's two lifecycle-governance P1 findings, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 38 rejection incorporated

Fresh independent review rejected Candidate 38 `TWO_P1 / ZERO_P2 /
ZERO_P3`. Its promised lifecycle-only transition left other present-tense
pending/not-accepted/not-executable/unauthorized statements in the complete
canonical phase document, while the doctor returned accepted or authorized.
Its active-checkpoint guard also accepted alternate contradictory wording and
differently worded duplicate active-checkpoint lines because it used a
substring/token test plus a two-phrase blacklist rather than an exact contract.
The reduced transition fixture omitted the real contradictory lines. Candidate
38 is unexecuted, not accepted, rejected, and must never be executed. Exact
review evidence is in
[`ir_s1_replacement_full_candidate_38_rejection.md`](ir_s1_replacement_full_candidate_38_rejection.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 45,246 | `4919EFA1017ADD8EE47506ADF650BB6F6EBFBD430B40158277CBC70647419B6A` |
| `tests/test_cli.py` | 12,896 | `5AEF0997E5B2FC4DF70688F77969A66561EDEA2086E1D10E0C9DE4EE6E44C2CE` |
| `tests/test_doctor.py` | 49,705 | `4F408C5FC5E561A2D5DF63F26D873D32C9DC68D50C62A77FB64DA7716704B74E` |
| `tests/test_ir_s1_synthetic_gate.py` | 356,515 | `77DD59520F001360C0A5B4C9F2659505E1A7AC2CCE145FDA7B44D59C87458377` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`E0D187B39E083541575BCD60AE4442573611E482829D8BCB9A19BFE2BA123D72`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Exact state-neutral governance contract

Candidate 39 retains the same three permitted lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`, which remains unexecuted and has no
   execution authority; and
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`, which remains unexecuted and
   binds only one later exact bounded offline action after a separate user
   decision and governance commit.

Every non-lifecycle Candidate 39 statement in the canonical phase document is
state-neutral. `_current_candidate_lifecycle_state()` requires, in document
order:

1. one exact whole-line current-candidate control anchor;
2. one exact whole-line active-checkpoint anchor containing the sole
   `CANDIDATE_39_GOVERNED_LIFECYCLE` token;
3. one complete lifecycle line equal to exactly one of the three frozen
   anchors; and
4. one exact whole-line historical Candidate 39 correction-authorization
   record.

The helper also requires that those four lines are the complete Candidate 39
line inventory and that the active token occurs exactly once in the entire
document. Missing, duplicate, extended, embedded, reordered, differently
worded, or additional Candidate 39 lines fail closed. The active-checkpoint
line is no longer validated by a substring plus a phrase blacklist.

## Complete-canonical-document transition regressions

The synthetic doctor root now copies the complete byte-identical canonical
`docs/CURRENT_PHASE.md` instead of constructing a reduced approximation. The
transition helper locates the sole current lifecycle line, changes only that
line to each frozen target, and asserts every non-lifecycle line remains
identical. Pending, accepted-but-not-authorized, and separately-authorized
states are each required to pass against that complete document.

Negative definitions require failure for a lifecycle suffix, a current-control
suffix or duplicate, alternate contradictory active-checkpoint wording, a
differently worded duplicate active-checkpoint line, or contradictory Candidate
39 body prose. The committed-phase and mandatory synthetic selectors require
the exact control, active, historical-authorization, active-token, and lifecycle
contracts. CLI regressions continue to require exactly one reported lifecycle
state.

Future acceptance and authorization governance commits can therefore change
only the sole lifecycle line while every other Candidate 39 line remains the
same exact state-neutral contract.

## Exact correction fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 589 bytes at SHA-256
`C4A6DAF7EF00D4F6543477295B6DC6A907AE06BDCAB1D27D02C86134FF7B8DD1`.

The compact ordered UTF-8 JSON object with keys `control_anchor`,
`active_anchor`, `active_token`, and `authorization_record_anchor` is 1,241
bytes at SHA-256
`678CB10CB484E9132D254422A147C2A3E1B1570561A0F115E9C1810F5317C002`.

The exact `_current_candidate_lifecycle_state()` source is 1,519 UTF-8 bytes at
SHA-256
`DD530022D755ABF6E9AE392F8D0B2D402BB3462E8E5224B8D62E5346D9384718`.

The eleven named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 21,792
UTF-8 bytes at SHA-256
`5F72EDCC54F4BCE123D61C72C96305F4B675A0FBC27F086BE541E74118417093`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_39_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_39_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_39_anchors_match_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_39_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_39_lifecycle_states`;
9. `tests/test_doctor.py::test_doctor_rejects_candidate_39_lifecycle_marker_with_trailing_text`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_39_contradictory_control_headers`; and
11. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 39 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction continues to classify them
as a disjoint 98-root set:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static fingerprints and inventory

The coordinator, broker, gate, security script, and adversarial module are
byte-identical to Candidate 38. Their established code-surface fingerprints and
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
- exact lifecycle, control, helper-source, and eleven-chunk regression
  fingerprints;
- isolated static counterfactual reconstruction of all three exact lifecycle
  states and the negative alternate/duplicate contradiction cases against the
  complete canonical phase document;
- unchanged selector and coordinator/broker command-inventory reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates; and
- Git whitespace, governance, and runtime-residue checks.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. Preparation produced no Candidate 39 runtime result or
`PASS_SYNTHETIC` evidence.

## Review and execution boundary

This exact Candidate 39 freeze was prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

Review must verify the exact commit, parent, tree, nine ordinary Git blobs and
worktree files, ordered-manifest digest, exact full-line governance contracts,
complete canonical transition definitions, both preserved aggregates,
unchanged static fingerprints, selector and command inventories, governance,
and unchanged security, no-egress, coverage, omission, and authority
boundaries.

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
