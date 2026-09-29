# IR-S1 Replacement Full Candidate 42 — Unexecuted Static Freeze

**Freeze date:** `2026-09-29`
**Preparation timestamp:** `2026-09-29T09:22:16-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `3a349331574a164434132e19466df8e4242f8235`
**Preparation-parent tree:** `2619d5e45bed439698324f21c61b8973c1b20b1a`
**User authorization:** `please continue. Also, let me know after each candidate what we have left left to do and why the previous candidate didn't work`
**Context-bound scope:** remove Candidate 41's redundant stale historical-anchor gate; bind the complete `phase.current` predicate to the sole whole-document lifecycle helper; add all required terminal lifecycle states and focused regressions; record Candidate 41's exact execution failure; repin affected identities; and freeze Candidate 42
**Scope:** bounded Tier 3 static correction of Candidate 41's mandatory-entry failure class and terminal-recording limitation, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 41 failed

Candidate 41's one exact authorized command exited 1 after 126.5 seconds in
initial security. The offline doctor returned 31 pass, one fail, and four info
checks; only `phase.current` failed. The whole-document lifecycle helper,
normalized-template digest, semantic anchors, forbidden-label checks, active
token, and exact Candidate 41 line inventory all passed. A separate
`CURRENT_CANDIDATE_PHASE_ANCHORS` tuple nevertheless required four exact
historical sentences absent from the canonical phase document:

1. Candidate 36's retired sentence, whose canonical wording was split across
   a newline; and
2. one exact rejected sentence for each of Candidates 37, 38, and 39.

That redundant stale tuple made the mandatory entry path fail despite the
complete governed document satisfying its intended current-state helper. The
focused gate, `pip check`, coordinator, broker, and rehearsal never started.
Candidate 41's helper also lacked terminal success/failure review states, so
it could not accurately represent the consumed attempt without another
candidate. The execution outcome classified the observed blocker as
`AT_LEAST_ONE_P1 / ZERO_OBSERVED_P2 / ZERO_OBSERVED_P3 / REMAINDER_DATA_INSUFFICIENT`.
Candidate 41 is retired and must not be rerun. Exact evidence is in
[`ir_s1_replacement_full_candidate_41_execution_outcome.md`](ir_s1_replacement_full_candidate_41_execution_outcome.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 46,320 | `57E83538923FEE596AEC60DB59F4E161A37A2D6C4503EFEAD8DB5EDD7701A4C8` |
| `tests/test_cli.py` | 12,896 | `DAE21F31D519F8B05933CB37163F99BD82A6F55DFB9C2CDF78DD845E983A2E43` |
| `tests/test_doctor.py` | 51,055 | `C9DFFF927F10A40E08634495A188F2F3A7CEEBC70194E5DB17EFFD52B7913BEF` |
| `tests/test_ir_s1_synthetic_gate.py` | 354,205 | `81307A1D699F6B97A3F1E8797228E6601D3FEE23E4FFDA94B6F6F00FB525D07D` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`F617E89C21AEC1105BB1F4B835847825E97E42D13A62AB5D392AAA4D4268A354`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Sole whole-document lifecycle authority

Candidate 42 recognizes exactly seven complete lifecycle states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`;
4. `EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW`;
5. `EXECUTION_FAILED_RETIRED`;
6. `EXECUTION_SUCCEEDED_REVIEW_REJECTED`; and
7. `EXECUTION_SUCCEEDED_REVIEW_ACCEPTED`.

`_current_candidate_lifecycle_state()` recognizes a state only when exactly
one complete lifecycle anchor occurs once. It replaces that exact anchor with
the fixed UTF-8 placeholder:

`**Candidate 42 lifecycle:** \`<GOVERNED_CANDIDATE_42_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 174,123 bytes at
SHA-256
`49946B18AFA9F333230B3C61F911C3FF47F8170F79400FBD095CCE9E207CAB9D`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 174,169 bytes at
SHA-256
`58BF0CC7E5B7BDFED2473DDB556BB4CDCAE0F8DABE2A22A51AA573B05F6F236F`.

The helper additionally requires exactly one control line, active-checkpoint
line, bounded-correction authorization line, offline-freeze line, and fixed
Candidate 41 execution-outcome line. It rejects the obsolete dynamic labels
`Latest reviewed candidate`, `Latest static-review outcome`, and `Latest
execution outcome`. Its case-insensitive ASCII-space/U+00A0 inventory permits
only the exact five Candidate 42 current-state lines for the selected lifecycle
state.

The former `CURRENT_CANDIDATE_PHASE_ANCHORS` gate is removed. In
`collect_checks()`, `phase.current` is now exactly the result of the sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Historical candidate facts remain frozen by the full-document digest rather
than by a second, divergent sentence inventory.

The seven states distinguish pending review, accepted but unauthorized,
one-execution authorized, successful execution pending review, failed and
retired, successful execution rejected on review, and successful execution
approved and accepted. Every terminal state closes the one attempt and is not
executable; failure or review rejection also requires retirement and prohibits
rerun.

## Exact correction fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`C03647C9EF5FCA3B5EFBCFEF0B0DCAD37D5A6F01E2CEF85DBF7DD6981A365635`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 4,308
bytes at SHA-256
`DC237A032D1AEA48C5AC856A633CE469621151324126F4829706735DE52FA56B`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,495 UTF-8
bytes at SHA-256
`FCDBE90A251AC145FE33701AAFEDDFD082A8127F1906BF0B4E3E319A1B34C944`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 17,463
UTF-8 bytes at SHA-256
`5648B2A7D0DD8A8129D14273F96383AE7BB2099BC996E37B8DE1A13472CDC077`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_42_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_42_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_42_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_42_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_42_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_42_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_42_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_42_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 42 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction classified a disjoint
98-root set with no additional boundary roots:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static surfaces and inventory

The coordinator, broker, adversarial module, check script, and security script
are byte-identical to Candidate 41. Their established code-surface
fingerprints and Candidate 36 implementation contracts remain exact. The
focused inventory remains 68 unique selectors: 15 synthetic plus 53
adversarial. Coordinator and broker command inventories remain 38 and 76.
Coverage remains branch-enabled, every statement/branch floor remains 90%, and
no omission entry exists.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle, semantic-contract, three-function, twelve-chunk regression,
  pending-document, and normalized-template fingerprints;
- isolated extraction of the two pure lifecycle helpers from Python AST,
  followed by counterfactual reconstruction of all seven states and eight
  negative whole-document mutations;
- static 68-selector, 15/53 split, 38/76 command-inventory, 90% branch/statement
  coverage-floor, and no-omit reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates with
  no additional boundary root; and
- Git whitespace, governance, unchanged-file, timeline append-only, and
  runtime-residue checks before the final evidence commit.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. Preparation produced no Candidate 42 runtime result
or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 42 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent read-only exact-byte static
review of the final commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, the ordered-manifest digest, complete normalized phase
template, exact semantic and source fingerprints, seven lifecycle
substitutions, eight negative mutations, both preserved aggregates, unchanged
security and no-egress surfaces, selector and command inventories, coverage
policy, timeline, residue, and clean checkout.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by explicit user acceptance
of the exact reviewed commit and manifest may move the sole lifecycle marker
to the accepted-but-not-authorized state. Acceptance alone cannot authorize
execution. A later separate exact user decision and governance commit would
be required for one exact bounded offline execution.

If that one execution later succeeds, its runtime evidence still requires a
fresh independent exact-byte post-execution review and explicit acceptance.
Even accepted offline proof does not close IR-S1: closure still requires a
separately reviewed and separately authorized Tier 1 real-firewall proof,
followed by a new exact post-proof bundle, fresh independent zero-finding
review, and explicit user acceptance. IR-R1 live retrieval remains a separate
future decision.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency
or environment change, elevation/UAC, real firewall/filter/BFE/service/
profile/policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11
action, or Tier 1 authority creation or consumption is authorized or occurred.
