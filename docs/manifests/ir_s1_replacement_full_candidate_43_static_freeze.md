# IR-S1 Replacement Full Candidate 43 — Unexecuted Static Freeze

**Freeze date:** `2026-09-29`
**Preparation timestamp:** `2026-09-29T15:24:55-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `9ca589f8c36e71c6903e88ee19c71147d7e254dc`
**Preparation-parent tree:** `75a808db6394c4149b45ed2fe89ac6a143889e5c`
**User authorization:** `please continue`
**Context-bound scope:** record Candidate 42's rejection; replace its dynamic status date with a fixed Candidate-42-relative freeze-preparation fact; add later-date lifecycle regressions; repin affected identities; and freeze Candidate 43
**Scope:** bounded Tier 3 static correction of Candidate 42's stale-date mandatory-entry false-pass and false-failure class, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Freeze-time lifecycle marker:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`; this is a historical preparation snapshot, and only the sole lifecycle line in `docs/CURRENT_PHASE.md` governs current state
**Execution status:** `NO_TEST / NO_GATE / NO_DOCTOR / NO_ENTRY_PATH_EXECUTION / NO_CONTRACT_HARNESS_EXECUTION / NO_COORDINATOR_OR_BROKER_REHEARSAL / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Why Candidate 42 failed

Candidate 42's exact normalized whole-document template included the dynamic
line `Status date: September 29, 2026` while permitting only the sole lifecycle
line to change. A later accepted transition with that stale date passed the
production lifecycle helper as `INDEPENDENTLY_APPROVED_AND_ACCEPTED`, but
truthfully advancing the date to September 30 made the helper return `None`.
The corrected-date normalized document was 174,123 bytes at SHA-256
`3051EC3DA153823EA6961CADA2F4E04ACFFEA997405F1EF864377C9C7CA73AB0`.

This let mandatory initial security pass an internally stale canonical
authority document and fail the truthful one. Fresh independent review
therefore returned `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`. Candidate 42 was
never executed or accepted and must never execute. Exact evidence is in
[`ir_s1_replacement_full_candidate_42_rejection.md`](ir_s1_replacement_full_candidate_42_rejection.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 47,798 | `3CF892BA2F972F99268CF6B39EF7B1931DED71AEDBCA651BE9467C637A81B900` |
| `tests/test_cli.py` | 12,896 | `A637E9A47443CFF7C18AD68DC2E770EBE52F8426F3BC0AA26F0DCC2104D54F8B` |
| `tests/test_doctor.py` | 51,862 | `F8D77000A39CFACEDD2C8C8C1A464B0F76FE5D85CFFAFEB3B6AE91B6FC183B40` |
| `tests/test_ir_s1_synthetic_gate.py` | 354,923 | `69085166DFC6587C979787004D5AA178BC837DE84C6AFA2943A3BF67B02E29AC` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`FBD311E81B023FA0EFED96ED19FE139759B562C289B768ABE7A6B0FC13D90BF9`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Fixed-history whole-document lifecycle authority

Candidate 43 recognizes exactly seven complete lifecycle states:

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

`**Candidate 43 lifecycle:** \`<GOVERNED_CANDIDATE_43_LIFECYCLE_PLACEHOLDER>\`.`

It then requires the entire resulting document to be exactly 176,120 bytes at
SHA-256
`4124CE70AC963824ECF3F5F5D253D6ECEA7B765F599C41933A5EDA862AB157A2`.
The pending freeze-time `docs/CURRENT_PHASE.md` is exactly 176,166 bytes at
SHA-256
`B26A799B3E1FA4065AD31B15D6683BFB5EDE7DB558E2A7DD621BF136393CB095`.

The helper additionally requires exactly one control line, active-checkpoint
line, bounded-correction authorization line, offline-freeze line, fixed
Candidate 42 rejection line, fixed Candidate 42 freeze-preparation-date line,
and fixed Candidate 41 execution-outcome line. It rejects the obsolete dynamic
labels `Latest reviewed candidate`, `Latest static-review outcome`, `Latest
execution outcome`, and `Status date`. Its case-insensitive
ASCII-space/U+00A0 inventory permits only the exact five Candidate 43
current-state lines for the selected lifecycle state.

The fixed line `Candidate 42 freeze-preparation date: September 29, 2026`
expressly states that it is a historical fact and does not claim the date of
any later lifecycle transition. It therefore remains truthful in every
Candidate 43 state. A revived `Status date: September 30, 2026` is rejected in
every state by both the forbidden-label check and the whole-document digest.

In `collect_checks()`, `phase.current` remains exactly the result of this sole
whole-document lifecycle helper: `candidate_lifecycle_state is not None`.
Every terminal state closes the one attempt and is not executable; failure or
review rejection also requires retirement and prohibits rerun.

## Exact correction fingerprints

The ordered lifecycle-anchor mapping is compact UTF-8 JSON with state names as
keys and exact lines as values. It is 1,514 bytes at SHA-256
`BE61B100FB8ABDBA59CC30F9F28BA5F67C387777C66BEF698B1D58D97585D149`.

The compact ordered UTF-8 semantic-contract JSON object has keys
`control_anchor`, `active_anchor`, `active_token`,
`authorization_record_anchor`, `offline_freeze_anchor`,
`candidate_42_rejection_anchor`, `candidate_42_freeze_date_anchor`,
`candidate_41_outcome_anchor`, `forbidden_dynamic_labels`,
`lifecycle_placeholder`, `template_bytes`, and `template_sha256`. It is 5,504
bytes at SHA-256
`A4E9C308FB04E4D0E342D3F4B5AE7111455D0FD279444BE3C0C72A4A0A798520`.

The exact `_current_candidate_semantics_are_consistent()`,
`_current_candidate_lifecycle_state()`, and `collect_checks()` sources,
extracted by Python AST in that order and joined by one LF, are 17,625 UTF-8
bytes at SHA-256
`1AF96394526030CF072CE4BB0722AB789DA3B9DAEA91DF2B89973BB78A3D0C1D`.

The twelve named CLI/doctor/synthetic lifecycle source chunks, extracted by
Python AST in this declared file/name order and joined by one LF, are 18,740
UTF-8 bytes at SHA-256
`A0B733752D23B0D271EF49D4CC385CBF238C598A960CB7E78185CE4CBECE0E95`:

1. `tests/test_cli.py::test_cli_doctor_human_output`;
2. `tests/test_cli.py::test_cli_doctor_json_output`;
3. `tests/test_doctor.py::_create_synthetic_doctor_root`;
4. `tests/test_doctor.py::_replace_candidate_43_lifecycle_state`;
5. `tests/test_doctor.py::test_doctor_rejects_phase_without_candidate_43_governance_anchors`;
6. `tests/test_doctor.py::test_doctor_candidate_43_template_matches_committed_current_phase`;
7. `tests/test_doctor.py::test_doctor_accepts_each_governed_candidate_43_lifecycle_state`;
8. `tests/test_doctor.py::test_doctor_candidate_43_complete_document_transition_semantics`;
9. `tests/test_doctor.py::test_doctor_rejects_ambiguous_candidate_43_lifecycle_states`;
10. `tests/test_doctor.py::test_doctor_rejects_candidate_43_lifecycle_marker_with_trailing_text`;
11. `tests/test_doctor.py::test_doctor_rejects_candidate_43_non_lifecycle_template_mutations`; and
12. `tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks`.

## Preserved failure evidence

Candidate 43 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction classified a disjoint
98-root set with no additional boundary roots:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static surfaces and inventory

The coordinator, broker, adversarial module, check script, and security script
are byte-identical to Candidate 42. Their established code-surface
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
  followed by counterfactual reconstruction of all seven states and nine
  negative whole-document mutations, including later-date revival;
- static 68-selector, 15/53 split, 38/76 command-inventory, 90% branch/statement
  coverage-floor, and no-omit reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates with
  no additional boundary root; and
- Git whitespace, governance, unchanged-file, timeline append-only, and
  runtime-residue checks before the final evidence commit.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. Preparation produced no Candidate 43 runtime result
or `PASS_SYNTHETIC` evidence.

## Review, acceptance, and remaining work

This exact Candidate 43 freeze is prepared solely as static review evidence.
It does not determine future lifecycle state; consult only the sole lifecycle
line in `docs/CURRENT_PHASE.md`. No acceptance or execution authority is
created by this freeze.

The immediate next step is fresh independent read-only exact-byte static
review of the final commit, parent, tree, all nine ordinary Git blobs and
worktree bytes, the ordered-manifest digest, complete normalized phase
template, exact semantic and source fingerprints, seven lifecycle
substitutions, nine negative mutations, both preserved aggregates, unchanged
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
