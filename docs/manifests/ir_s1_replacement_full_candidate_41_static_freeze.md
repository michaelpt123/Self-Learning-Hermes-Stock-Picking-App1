# IR-S1 Replacement Full Candidate 41 — Unexecuted Static Freeze

**Freeze date:** `2026-09-28`
**Preparation timestamp:** `2026-09-28T18:33:54-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `c3149a636dd2b6655eb6eba52b628e7c323bce6c`
**User authorization:** `ok let's continue`
**Context-bound scope:** record Candidate 40's exact review rejection; replace its two stale dynamic `Latest` labels with fixed Candidate-40-relative historical facts; add complete-document accepted/authorized semantic assertions; repin affected identities; and freeze the next candidate
**Scope:** bounded Tier 3 correction of Candidate 40's one lifecycle-governance P1 finding, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 40 rejection incorporated

Fresh independent exact-byte review rejected Candidate 40 `ONE_P1 / ZERO_P2 /
ZERO_P3`. Its lifecycle-normalized whole-document digest froze the dynamic
`Latest reviewed candidate` and `Latest static-review outcome` labels. Either
the accepted or separately-authorized lifecycle-only transition continued to
pass while those two canonical facts necessarily became stale. The doctor and
initial-security boundary could therefore accept an internally inconsistent
authority document.

Candidate 40 is unexecuted, not accepted, rejected, and must never be
executed. Exact review evidence is in
[`ir_s1_replacement_full_candidate_40_rejection.md`](ir_s1_replacement_full_candidate_40_rejection.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 51,598 | `EF2A7A16C647B562E9051741DB03B20CA6DAC01EB86DCEA83331C32F98409E84` |
| `tests/test_cli.py` | 12,896 | `3F1220D3071FAF758E7CDCDE92EA25A6823AA51E2DC0BC2D19A2ABB1E53D450D` |
| `tests/test_doctor.py` | 54,139 | `FC91029FFC1D4AF7AE4628D4469606205533368AE842E748E0262D1B9E557A33` |
| `tests/test_ir_s1_synthetic_gate.py` | 359,409 | `66F09F49A10D6069908F209BE5175BBF20A4EB8252D79F051D97F8FEE1A8FE13` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`98A146C56B5CB6070FA93C67C86A204DED0A9B1E2DEE9960B7E756DF39CED14F`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Fixed historical facts and sole lifecycle authority

Candidate 41 retains exactly three permitted lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`, which remains unexecuted and has no
   execution authority; and
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`, which remains unexecuted and
   binds only one later exact bounded offline action after a separate user
   decision and governance commit.

`_current_candidate_lifecycle_state()` recognizes a state only when exactly one
of the three complete lifecycle anchors occurs once. It replaces that exact
anchor with the fixed 76-byte UTF-8 placeholder:

`**Candidate 41 lifecycle:** \`<GOVERNED_CANDIDATE_41_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting UTF-8 document to be exactly 172,166
bytes at SHA-256
`8EDBFCDA7D39B6F788012F22451CA8F17B47E46E99E395E176C5164B4D8CB9EC`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 172,212 bytes at
SHA-256
`7339587D8588D395DAB2A63C1983BC3C43B5A5F7364023FA4D89AB1AF6DA1BFF`.

The former `Latest reviewed candidate` and `Latest static-review outcome`
labels are absent. Their facts are now fixed as Candidate-40-relative history:

- Candidate 40's accepted-review baseline records Candidate 36 as the most
  recent approved and accepted candidate when Candidate 40 was prepared; and
- Candidate 40's predecessor-review fact records Candidate 39's rejection
  before Candidate 40 was prepared.

Candidate 40's own rejection is a separate fixed historical fact. Candidate
41's current state appears only in the sole lifecycle line.

## Complete-document semantic assertions

After the normalized-template identity passes, production code also requires:

- exactly one control anchor, active-checkpoint anchor, bounded-correction
  authorization anchor, offline-freeze anchor, Candidate 40 accepted-baseline
  anchor, Candidate 40 predecessor-review anchor, and Candidate 40 rejection
  anchor;
- absence of both obsolete dynamic review labels; and
- an exact line inventory for every case-insensitive ASCII-space or U+00A0
  occurrence of `Candidate 41`: control, active checkpoint, the one selected
  lifecycle line, offline freeze, and authorization—nothing else.

The mandatory focused synthetic-gate selector statically reconstructs all
three lifecycle transitions. It requires both accepted and separately
authorized complete documents to pass the exact helper, retain the fixed
historical anchors, omit both obsolete dynamic labels, and carry only the
state-appropriate lifecycle tokens. Accepted state requires
`EXECUTION_NOT_AUTHORIZED` and excludes `SEPARATELY_AUTHORIZED`; authorized
state requires `SEPARATELY_AUTHORIZED` and `EXECUTABLE_ONCE`.

This is an explicit semantic check of the complete frozen document, not a
claim that a digest alone proves the template was conceptually correct.

## Exact correction fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 589 bytes at SHA-256
`768D9B1DF2901C8721AAB79D919A5CD55407508E95B73B85B80404045D5C5331`.

The compact ordered UTF-8 JSON object with keys `control_anchor`,
`active_anchor`, `active_token`, `authorization_record_anchor`,
`offline_freeze_anchor`, `candidate_40_accepted_baseline_anchor`,
`candidate_40_predecessor_review_anchor`, `candidate_40_rejection_anchor`,
`forbidden_dynamic_labels`, `lifecycle_placeholder`, `template_bytes`, and
`template_sha256` is 6,020 bytes at SHA-256
`B023B9CB53384DAF3D2D0C7D339E0DD4725966CA9468C88717709E4DD123ECBE`.

The exact `_current_candidate_semantics_are_consistent()` and
`_current_candidate_lifecycle_state()` sources, extracted by Python AST in
that order and joined by one LF, are 2,310 UTF-8 bytes at SHA-256
`F0991578C96C885D6E7E22FF5AB557E939CAF54DA289FED41E58DB6194778404`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 27,659
UTF-8 bytes at SHA-256
`C0F06EA7A2F6DD2F2913DBD7D2DC84A433052BD2F6E28ECC5B0C7E7AE13E280E`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_41_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_41_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_41_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_41_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_41_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_41_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_41_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_41_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 41 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction classifies them as a
disjoint 98-root set:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static fingerprints and inventory

The coordinator, broker, check script, security script, and adversarial module
are byte-identical to Candidate 40. Their established code-surface
fingerprints and Candidate 36 implementation contracts remain exact. The
focused inventory remains 68 unique selectors: 15 synthetic plus 53
adversarial. Coordinator and broker command inventories remain 38 and 76.
Coverage remains branch-enabled, both floors remain 90%, and no omission
entries exist.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle, semantic-contract, dual-helper, twelve-chunk regression,
  pending-document, and normalized-template fingerprints;
- isolated extraction of both production helpers from Python AST followed by
  static counterfactual reconstruction of all three lifecycle states,
  accepted/authorized semantic assertions, and 22 negative mutations;
- 68-selector and 38/76 command-inventory reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates; and
- Git whitespace, governance, unchanged-file, timeline append-only, and
  runtime-residue checks before the final evidence commit.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. Preparation produced no Candidate 41 runtime result
or `PASS_SYNTHETIC` evidence.

## Review and execution boundary

This exact Candidate 41 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

Review must verify the exact commit, parent, tree, nine ordinary Git blobs and
worktree files, ordered-manifest digest, complete normalized phase-template
identity, fixed Candidate-40-relative history, complete-document accepted and
authorized semantic assertions, exact three-state substitution behavior, 22
negative mutations, both preserved aggregates, unchanged static fingerprints,
selector and command inventories, governance, and unchanged security,
no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user
acceptance of the exact reviewed commit and manifest may change the sole
lifecycle marker to the accepted-but-not-authorized state. Acceptance alone
cannot authorize execution. A later separate exact user decision and
governance commit would be required to change it to the one-execution-
authorized state.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency
or environment change, elevation/UAC, real firewall/filter/BFE/service/
profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11
action, or Tier 1 authority creation or consumption is authorized or occurred.
