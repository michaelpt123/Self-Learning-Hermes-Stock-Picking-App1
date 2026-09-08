# MRIE IR-I1 Offline Implementation Completion Candidate

**Checkpoint:** `IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof`
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline
**Accepted design:** IR-D1 v1.4
**Accepted design commit:** `5d2252f4e6bfe5b84bece5adacf66037b34b914a`
**Accepted design bytes:** 25,081
**Accepted design SHA-256:** `9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7`
**Primary implementation commit:** `a79adae8618f008d8533449cad41ed9a0b19f795`
**Exact completion-candidate commit:** `86611fb667b1d78501e47a8643db445bf4ce0564`
**Completion-candidate date:** September 7, 2026 (America/New_York)
**Status:** `REJECTED / NOT_ACCEPTED / SUPERSEDED_AS_CANDIDATE_BY_CORRECTION_IN_PROGRESS`
**Live authority:** `NONE`
**IR-R1 state:** `UNAUTHORIZED / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`

## Authorization and disposition

Accepted IR-D1 v1.4 activated only project-local, offline implementation, synthetic fixtures, dry/rehearsal paths, documentation, and tests. Primary implementation `a79adae8618f008d8533449cad41ed9a0b19f795` implements that scope. Exact clean candidate `86611fb667b1d78501e47a8643db445bf4ce0564` additionally moves the temporary coverage JSON away from coverage.py's reserved `.coverage.*` namespace, tests the corrected name, and removes the prior nonfatal reserved-artifact warning.

This record preserves the first completion-candidate evidence. Fresh independent review rejected its exact bundle with four P1 and one P2 finding; [`incremental_refresh_offline_implementation_review_corrections.md`](incremental_refresh_offline_implementation_review_corrections.md) controls that rejection and corrective scope. The corrected implementation, gate, and rehearsal are recorded below; [`incremental_refresh_offline_implementation_independent_review.md`](incremental_refresh_offline_implementation_independent_review.md) controls the corrected bundle's later fresh approval. Neither record is user acceptance, checkpoint closure, an IR-R1 execution freeze, or authority to contact Yahoo or any other source.

## Offline implementation delivered

1. A deterministic full-overlap incremental plan for frozen universe `mrie.core19.v1`, with exactly 19 logical symbol requests, no more than three adapter attempts per symbol, no more than 57 adapter attempts in total, and no more than 57 actual HTTP egresses.
2. Separate durable adapter-attempt and actual-egress ledgers, reservation-before-contact, explicit `NO_CONTACT` / `CONTACTED` / `CONTACT_POSSIBLE` dispositions, conservative crash recovery, and authority consumption only at the project-controlled underlying HTTP hook.
3. A source-only future IR-R1 launcher with exact command, Git, current-phase, implementation, launcher, Python, dependency-runtime, source-runtime, path, time, byte, and authority bindings. Its live path is fail-closed and cannot run without separately committed future records.
4. Append-only child-vintage publication beside immutable ancestors, child-aware snapshot manifests, versioned raw-vintage and union inventories, active-generation chaining, publish-last behavior, rollback, recovery, and full-tree reconciliation.
5. Exact-decimal raw-to-silver reconciliation; deterministic revision-value, comparison-record, extension-record, result, and manifest identities; explicit added, omitted, prior-zero, noncomparable, and ambiguous states; and no retrieval-order merge.
6. Same-code/same-policy paired baseline comparison under `mrie.phase4_revision_comparison.v1`, isolated common-window revision analysis, separate extension sessions, structural-output comparison, and exact abstention when either side is incomplete.
7. Offline CLI, doctor, repository-contract, security, secret, source-runtime, and synthetic end-to-end verification. No dependency was added or changed.

## Schema inventory

The completion candidate adds or activates the following versioned offline contracts. Their presence is not live authority.

| Area | Schemas |
| --- | --- |
| Incremental plan | `mrie.incremental_acquisition_plan.v1` |
| Offline rehearsal | `mrie.incremental_rehearsal.v1`, `mrie.ir_i1.synthetic_rehearsal.v1`, `mrie.ir_i1_synthetic_revision_launcher.v1` |
| Adapter and egress ledgers | `mrie.incremental_adapter_attempt.v1`, `mrie.incremental_adapter_outcome.v1`, `mrie.incremental_attempt_ledger.v1`, `mrie.incremental_attempt_summary.v1`, `mrie.incremental_egress_reservation.v1`, `mrie.incremental_egress_disposition.v1` |
| Child snapshot and inventory | `mrie.snapshot_manifest.v2`, `mrie.raw_vintage_inventory.v1`, `mrie.raw_union_inventory.v1`, `mrie.active_raw_inventory.v2`, `mrie.raw_inventory_activation.v3` |
| Revision values and comparison | `mrie.revision_value.v1`, `mrie.revision_value_bundle.v1`, `mrie.revision_comparison.v1`, `mrie.revision_extension.v1`, `mrie.revision_comparison_result.v1`, `mrie.revision_comparison_manifest.v1` |
| Paired policy and runtime | `mrie.phase4_revision_comparison.v1`, `mrie.phase4_paired_baseline.v1`, `mrie.revision_run.v1`, `mrie.revision_runtime_configuration.v1`, `mrie.revision_runtime_implementation.v4`, `mrie.revision_source_only_runtime.v1` |
| Future IR-R1 boundary | `mrie.ir_r1_runtime_authority.v3`, `mrie.ir_r1_independent_review.v1`, `mrie.ir_r1_user_authorization.v1`, `mrie.ir_r1_dependency_runtime.v1`, `mrie.ir_r1_python_runtime.v1`, `mrie.ir_r1_source_only_runtime.v1`, `mrie.ir_r1.incremental_vintage.v1`, `mrie.ir_r1.quality.v1` |
| Future IR-A1 boundary | `mrie.ir_a1_command.v1`, `mrie.ir_a1_execution_scope.v1`, `mrie.ir_a1_runtime_authority.v1`, `mrie.ir_a1_user_authorization.v1`, `mrie.ir_i1_independent_review.v1`, `mrie.ir_i1_synthetic_revision_runtime.v1` |

## Accepted-design proof matrix

Every named test below passed in the exact full gate described later. The matrix records representative direct regressions; it does not reduce the force of the complete 1,711-test selected suite.

| # | Accepted-design requirement | Passing evidence |
| ---: | --- | --- |
| 1 | Exact-repeat retrievals retain distinct retrieval manifests. | `test_child_snapshot_publishes_after_exact_parent_ledger_and_ancestor_reconciliation` uses content-address repeats while publishing child request/source lineage; `test_direct_rehearsal_extends_frozen_parent_and_publishes_loadable_child` validates the complete graph. |
| 2 | Single-field price, adjusted-close, volume, distribution, and split changes are retained. | `test_every_governed_revision_field_emits_an_exact_changed_record`, `test_reconciles_verified_raw_decimals_to_every_silver_float`, and `test_sparse_events_are_reported_only_when_present_and_never_zero_filled`. |
| 3 | Changed-record means below, exactly at, and above 1% are classified without dilution. | `test_changed_record_threshold_is_strict_below_one_percent`, `test_unchanged_records_never_dilute_changed_record_mean`, and `test_exact_unweighted_mean_and_subgroup_maxima`. |
| 4 | Prior-zero, added, omitted, and noncomparable records are excluded from the percentage denominator. | `test_prior_zero_is_excluded_and_empty_denominator_is_not_evaluable`, `test_added_and_omitted_values_preserve_nullable_side_lineage`, and `test_ineligible_exact_pair_retains_difference_but_is_excluded_from_ratio`. |
| 5 | An all-excluded denominator yields `USER_NUMERIC_TOLERANCE_NOT_EVALUABLE`. | `test_prior_zero_is_excluded_and_empty_denominator_is_not_evaluable` and `test_empty_common_window_abstains_instead_of_claiming_no_revision`. |
| 6 | A structural change overrides a sub-1% numeric result. | `test_sub_one_percent_structural_change_overrides_numeric_tolerance` and `test_bound_comparison_cannot_omit_a_sub_tolerance_rank_change`. |
| 7 | Disappearing and newly appearing sparse events are retained. | `test_sparse_events_are_reported_only_when_present_and_never_zero_filled`, `test_explicit_zero_distribution_is_preserved_but_absence_is_not_filled`, and `test_episode_and_handoff_evidence_refuses_missing_keys_and_preserves_add_remove`. |
| 8 | Extension sessions never enter revision sensitivity. | `test_extension_sessions_are_isolated_from_revision_state_and_denominator`, `test_extension_session_is_truncated_and_cannot_change_structural_result`, and `test_raw_only_zero_extension_is_retained_and_round_trips_without_effect`. |
| 9 | Missing instruments, sessions, and fields fail closed or abstain. | `test_missing_core_instrument_or_field_abstains`, `test_incomplete_session_window_abstains_by_raising`, `test_missing_critical_coverage_on_both_sides_never_looks_stable`, and `test_row_comparison_requires_a_complete_pair_for_every_deterministic_key`. |
| 10 | Ambiguous duplicates and conflicts are quarantined independently of row order. | `test_duplicate_keys_are_quarantined_without_row_order_selection`, `test_duplicate_later_and_ineligible_sides_accumulate_sorted_reasons`, and `test_publication_rejects_ambiguous_conflicting_and_changed_artifacts`. |
| 11 | Record and structural identities are independent of input order. | `test_result_and_record_identities_are_independent_of_input_order` and `test_structural_identities_are_independent_of_row_order`. |
| 12 | Wrong parents, hashes, and incomplete publication graphs are rejected. | `test_rejects_foreign_raw_parent_or_parent_hash`, `test_child_snapshot_refuses_caller_only_initial_baseline_inventory`, `test_child_snapshot_requires_complete_ledger_and_resumes_only_exact_identity`, and `test_child_publication_rejects_nonpassing_final_inventory`. |
| 13 | A child publishes beside a pre-existing vintage without weakening original publish-last behavior. | `test_child_snapshot_publishes_after_exact_parent_ledger_and_ancestor_reconciliation`, `test_child_snapshot_publishes_third_vintage_through_exact_child_parent_chain`, and `test_publish_last_holds_each_prerequisite_through_complete_commit`. |
| 14 | The versioned inventory accepts manifested children and rejects extras. | `test_versioned_inventory_accepts_manifested_child_and_rejects_extra_or_tamper`, `test_child_inventory_rejects_artifact_outside_exact_raw_root`, and `test_foreign_raw_file_after_child_publish_blocks_inventory_activation`. |
| 15 | Publication is atomic/publish-last and has rollback evidence. | `test_publish_last_rolls_back_complete_after_guard_exit_failure`, `test_publish_last_pre_close_failure_rolls_back_and_allows_retry`, `test_child_publish_last_rolls_back_invalid_stage_or_commit`, and `test_child_publish_last_detects_final_inventory_race_and_rolls_back`. |
| 16 | Exact-decimal raw/silver reconciliation refuses float-only evidence and identity mismatch. | `test_reconciles_verified_raw_decimals_to_every_silver_float`, `test_rejects_analytical_float_that_no_longer_matches_exact_raw`, and `test_rejects_silver_identity_that_no_longer_matches_exact_raw`. |
| 17 | Paired comparison uses the same code and comparison policy `mrie.phase4_revision_comparison.v1`. | `test_two_received_vintages_recompute_independently_over_exact_common_window`, `test_analytical_binding_copies_every_governed_policy_section_canonically`, and `test_contract_is_deterministic_and_binds_frozen_policy_without_lineage_in_projection`. |
| 18 | The original baseline rejects later lineage, cutoff, or session count. | `test_contract_model_rejects_wrong_window_same_vintage_hash_and_identity`, `test_lineage_hash_availability_and_policy_drift_fail_closed`, and `test_bound_comparison_requires_exact_core19_window_and_all_mandatory_fields`. |
| 19 | Rank, threshold, leader, episode, handoff, and return sensitivity is preserved. | `test_rank_threshold_state_leader_and_report_classification_are_structural`, `test_episode_entry_exit_duration_and_handoff_changes_are_preserved`, `test_episode_returns_are_exactly_reported_but_not_structural_overrides`, and `test_as_of_reported_returns_retain_machine_exact_changes`. |
| 20 | Either incomplete side produces exact abstention. | `test_incomplete_session_window_abstains_by_raising`, `test_missing_core_instrument_or_field_abstains`, `test_missing_common_window_output_and_nonfinite_output_fail_closed`, and `test_missing_compared_output_fields_never_collapse_to_unchanged`. |
| 21 | Future data is isolated and decision eligibility is exact. | `test_future_session_change_cannot_rewrite_an_earlier_computation`, `test_decision_eligibility_reconciles_to_manifested_availability`, and `test_extension_session_is_truncated_and_cannot_change_structural_result`. |
| 22 | The 19 logical-request and 3-per-symbol/57-total adapter ceilings are exact. | `test_plan_is_exact_ordered_and_deterministically_hashed`, `test_rehearsal_executes_nineteen_requests_and_synthetic_publication`, `test_exact_fifty_seven_attempts_are_supported_without_raising_ceiling`, `test_fourth_symbol_attempt_fails_before_an_event_can_be_created`, and `test_fifty_eighth_attempt_fails_before_an_event_can_be_created`. |
| 23 | Local pre-egress failure does not consume authority; consumption occurs only at the HTTP hook. | `test_local_pre_egress_failure_does_not_consume_authority`, `test_local_pre_egress_retries_count_outer_attempts_but_not_contacts`, `test_ledger_bound_session_reserves_before_transport_and_records_contact`, and `test_ledger_bound_session_fails_before_transport_when_reservation_fails`. |
| 24 | Egress reservations are durable, limited to 57, and end in exact contact dispositions. | `test_reservation_persistence_failure_occurs_before_caller_can_contact`, `test_fifty_eighth_attempt_fails_before_an_event_can_be_created`, `test_unknown_egress_is_closed_contact_possible_and_incomplete`, `test_ledger_bound_session_records_contact_possible_when_transport_raises`, and `test_ledger_bound_session_records_contact_possible_when_transport_is_cancelled`. |
| 25 | Internal retry and uncounted redirect, crumb, cookie, websocket, or other egress are rejected. | `test_session_blocks_provider_second_period_attempt_before_egress_until_rebound`, `test_non_none_crumb_is_blocked_without_consuming_period_request`, `test_governed_session_blocks_inherited_websocket_transport`, `test_governed_session_blocks_unapproved_egress_before_transport`, and `test_session_rejects_valid_period_request_with_each_forbidden_surface`. |

## Precedence and publication rules proved

- Histories remain snapshot-scoped; there is no “latest retrieved wins” canonical merge.
- Governed equality and differences use exact-decimal evidence, not reconstructed float equality.
- Only the original 400-session common window enters revision sensitivity; new sessions are a separate extension stream.
- A structural research-output change overrides the user's strictly-below-1% numeric triage result.
- Original raw ancestors and accepted Research Slice 1 artifacts remain immutable.
- Each child is created beside its ancestors through child-aware publish-last behavior and versioned full-union inventory reconciliation.
- Yahoo supplies no trustworthy correction timestamp or revision ordering, so retrieval sequence is never treated as correction precedence.

## Exact full-gate evidence

Command, from the exact authorized root:

```powershell
.\scripts\check.ps1 -IrI1OfflineVerification
```

| Evidence | Result |
| --- | --- |
| Exit / duration | `0` / `3102.9 seconds` |
| Clean HEAD before and after | `86611fb667b1d78501e47a8643db445bf4ce0564` |
| Worktree | clean |
| Pytest collection | 1,713 collected; 2 deliberate `live_raw` deselections; 1,711 selected |
| Pytest result | 1,702 passed; 9 documented skips; 6 warnings |
| Statement coverage | `13,640 / 14,330 = 95.18492673%` |
| Branch coverage | `4,291 / 4,698 = 91.33673904%` |
| Combined coverage | `17,931 / 19,028 = 94.23481186%` |
| Formatting / Ruff | 218 files already formatted; clean |
| Strict mypy | 87 source files; clean |
| Doctor, module invocation | 32 `PASS`; 0 `WARN`; 0 `FAIL`; 4 `INFO`; overall `PASS` |
| Doctor, installed CLI | 32 `PASS`; 0 `WARN`; 0 `FAIL`; 4 `INFO`; overall `PASS` |
| Security | passed; 299 tracked files; Git-history signatures clear |
| Reserved-name coverage warning | absent |
| Coverage policy | thresholds unchanged; no `omit` entry introduced |

The nine skips were:

1. `test_doctor_rejects_nested_project_venv_reparse` — Windows symbolic-link privilege unavailable (WinError 1314).
2. `test_reparse_entry_is_refused` — file-symlink creation privilege unavailable (WinError 1314).
3. `test_real_governed_file_symlink_is_rejected_when_supported` — file-symlink creation privilege unavailable (WinError 1314).
4. `test_real_linked_marker_fails_when_supported` — file-symlink creation privilege unavailable (WinError 1314).
5. `test_real_symlink_escape_is_rejected_when_supported` — directory-symlink creation privilege unavailable (WinError 1314).
6. `test_runtime_identity_rejects_reparse_python_source` — runtime-source-symlink creation privilege unavailable (WinError 1314).
7. `test_real_root_env_link_to_external_file_is_rejected_when_supported` — file-symlink creation privilege unavailable (WinError 1314).
8. `test_missing_exact_calendar_dependency_fails_typed` — skipped because the exact `exchange_calendars` dependency is installed; the installed-calendar test ran.
9. `test_warehouse_rejects_symbolic_link_database` — file-symlink creation privilege unavailable (WinError 1314).

The six warnings were four third-party NumPy-timedelta deprecations from `exchange_calendars` (one at `exchange_calendar.py:65` and three at `pandas_utils.py:60`), one deliberate Pydantic serializer warning from the invalid-constructed-mode regression, and one yfinance `raise_errors` deprecation warning. The gate was not warning-free; none of these warnings was the corrected coverage-artifact collision.

## Exact post-gate rehearsal evidence

Exact command, run once after the full gate on clean candidate `86611fb667b1d78501e47a8643db445bf4ce0564`:

```powershell
.\.venv\Scripts\python.exe -I -S -B -P scripts\ir_r1_run.py --mode REHEARSE --cutoff 2026-09-04 --run-id ir-i1-final-proof-20260904 --destination ir-i1-final-proof --json
```

- Exit: `0`.
- Captured Windows JSON stdout, after trimming only terminal CR/LF and retaining its 33 internal CRLF separators: 1,395 UTF-8 bytes.
- Captured Windows JSON stdout SHA-256: `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`.
- Plan SHA-256: `A657CE06263370F546D535B9F982948CED5048518036C70D66B507F5DB782B4F`.
- Parent: `snapshot-parent-ir-i1-final-proof-20260904`, SHA-256 `60F9D4BDE17944874DD437D54E70C7BE8F5FCA7C5A515DA1296AE47C8002BE93`.
- Child: `snapshot-ir-i1-final-proof-20260904`, SHA-256 `863534BB08A9341BF0E84F90D563AB27A6EF79082A3F2833EDD4E93C9788FC78`.
- Raw union: `raw-union-ir-i1-final-proof-20260904`.
- 19 instruments; 400 parent sessions; 405 child sessions; 5 extension sessions; 7,695 child records.
- 198 raw-namespace files totaling 980,064 bytes; 19 request manifests and 19 source manifests.
- 19 `NO_CONTACT`; 0 `CONTACTED`; 0 `CONTACT_POSSIBLE`; `authority_consumed = false`; state `AUTHORITY_NOT_CONSUMED`.
- Inventory: `PASS`.
- The exact synthetic target was removed after capture; the synthetic rehearsal base returned to zero children.
- HEAD and worktree were unchanged and clean before and after.
- The summary was stdout-only; no retained rehearsal-evidence path exists.

Complete JSON object, LF-normalized by the Markdown repository:

```json
{
  "adapter_attempt_count": 19,
  "added_session_count_per_symbol": 5,
  "authority_consumed": false,
  "authority_state": "AUTHORITY_NOT_CONSUMED",
  "child_snapshot_id": "snapshot-ir-i1-final-proof-20260904",
  "child_snapshot_sha256": "863534BB08A9341BF0E84F90D563AB27A6EF79082A3F2833EDD4E93C9788FC78",
  "contact_possible_count": 0,
  "contacted_count": 0,
  "cutoff": "2026-09-04",
  "destination": "data/synthetic/incremental-rehearsal/ir-i1-final-proof",
  "egress_reservation_count": 19,
  "exact_repeat_payload_count": 0,
  "first_session": "2025-01-27",
  "instrument_count": 19,
  "inventory_status": "PASS",
  "max_adapter_attempts_per_symbol": 3,
  "max_adapter_attempts_total": 57,
  "max_http_egresses_total": 57,
  "mode": "REHEARSE",
  "no_contact_count": 19,
  "parent_session_count_per_symbol": 400,
  "parent_snapshot_id": "snapshot-parent-ir-i1-final-proof-20260904",
  "parent_snapshot_sha256": "60F9D4BDE17944874DD437D54E70C7BE8F5FCA7C5A515DA1296AE47C8002BE93",
  "plan_sha256": "A657CE06263370F546D535B9F982948CED5048518036C70D66B507F5DB782B4F",
  "raw_byte_total": 980064,
  "raw_file_count": 198,
  "raw_union_inventory_id": "raw-union-ir-i1-final-proof-20260904",
  "request_manifest_count": 19,
  "run_id": "ir-i1-final-proof-20260904",
  "session_count_per_symbol": 405,
  "source_manifest_count": 19,
  "total_record_count": 7695
}
```

The literal LF-normalized JSON code block above, after trimming terminal CR/LF, is 1,362 UTF-8 bytes with SHA-256 `8523BBDCF497308D9D7F1BDC2FABD8FCD4420D69DB1C81A9E4ABE8F78ABB35AF`. Replacing its 33 internal LF separators with Windows CRLF reconstructs the 1,395-byte captured stdout and SHA-256 `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`. No JSON token or value changes between the two representations.

## No live authority or external action

The following future review-gate and authority artifacts were checked by exact path and are absent:

- `docs/manifests/ir_i1_independent_review.json`
- `docs/manifests/ir_i1_synthetic_revision_launcher.json`
- `docs/manifests/ir_r1_runtime_authority.json`
- `docs/manifests/ir_r1_independent_review.json`
- `docs/manifests/ir_r1_user_authorization.json`
- `docs/manifests/ir_a1_runtime_authority.json`
- `docs/manifests/ir_a1_user_authorization.json`

No network/source request, Yahoo access, live second vintage, `data/raw/yahoo` access, `data/private` access, live raw destination, `M:` access, dependency installation/change, host/storage/security action, migration, scheduling, Checkpoint 3C, IR-A1 execution, Phase 6+ work, brokerage action, recommendation, order, or trade occurred. No Tier 1 authority was created or consumed.

## Known limitations and claim boundary

- Admission labels remain `LICENSING_UNKNOWN`, `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `UNSEALED_HISTORICAL_EVIDENCE`, and `PUBLICATION_NOT_PROVEN_LINEARIZABLE`.
- Yahoo provides no trustworthy correction timestamp or revision ordering. Snapshot-scoped comparison can show what changed between two received vintages, not which value is the authoritative correction.
- The research claim ceiling remains `INFERRED`. Synthetic proof does not validate live provider behavior.
- The user's strictly-below-1% mean absolute changed-record threshold is a triage aid only; it cannot suppress a structural research-output change.
- A future `NO_OBSERVED_REVISION` result would mean only that the compared received vintages matched on the governed common window.
- Demand Proxy remains distinct from Observed Flow and Estimated Flow. No price/volume signal is relabeled as direct capital flow.
- The runtime inventory is a drift-detection boundary, not a sealed or atomic security boundary.
- The original raw snapshot and accepted Research Slice 1 artifacts remain immutable.
- `C:\Projects\Market Rotation Intelligence Engine` remains the sole authoritative root; the storage/relocation track remains parked.

## Corrected completion candidate after first-review rejection

Rejected candidate `86611fb667b1d78501e47a8643db445bf4ce0564` and evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c` remain rejected and are not approval evidence. The corrected implementation chain is:

1. `03615fb96f43eddc569332381daa0858eff5af8a` — corrected valid-implementation acceptance, pre-import Git environment containment, and ancestor-reparse-safe governance reads.
2. `4ae59a439ed6b35f0350f2009bb8d2965f79c4a6` — corrected authenticated interrupted-run recovery without weakening publish-last or full-union reconciliation.
3. `e2990ae5d0bbdd26deff91a19e6d0e096e2f187b` — added exact stage-zero bootstrap/runtime attestation and last-pre-egress process-drift validation.
4. `d4361d830c6c287a981c8452b5491b3d303048d2` — preserved the 4,096-character runtime bound through semantically neutral mirrored PowerShell local-variable compaction.
5. `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` — corrected the remaining strict-mypy test-runtime typing errors without changing production behavior.

Two complete-gate attempts are retained as failed evidence. The attempt after `e2990ae5d0bbdd26deff91a19e6d0e096e2f187b` stopped with exactly three synthetic authority-fixture construction failures after 1,764 passes; the attempt after `d4361d830c6c287a981c8452b5491b3d303048d2` passed pytest but stopped on 10 strict-mypy test-runtime errors. Neither failed attempt is completion evidence.

The final complete gate ran from the exact authorized root on clean corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`:

```powershell
.\scripts\check.ps1 -IrI1OfflineVerification
```

| Corrected-candidate evidence | Result |
| --- | --- |
| Exit / duration | `0` / `3,643 seconds` |
| Clean HEAD before and after | `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` |
| Worktree | clean |
| Pytest collection | 1,779 collected; 2 deliberate `live_raw` deselections; 1,777 selected |
| Pytest result | 1,767 passed; 10 documented skips; 6 warnings |
| Statement coverage | `13,896 / 14,577 = 95.3282568429718%` |
| Branch coverage | `4,377 / 4,802 = 91.149521032903%` |
| Combined coverage | `18,273 / 19,379 = 94.2927911656948%` |
| Formatting / Ruff | 220 files already formatted; clean |
| Strict mypy | 87 source files; clean |
| Doctor, module invocation | 32 `PASS`; 0 `WARN`; 0 `FAIL`; 4 `INFO`; overall `PASS` |
| Doctor, installed CLI | 32 `PASS`; 0 `WARN`; 0 `FAIL`; 4 `INFO`; overall `PASS` |
| Security | passed; 301 tracked files; Git-history signatures clear |
| Reserved-name coverage warning | absent |
| Coverage policy | thresholds unchanged; no `omit` entry introduced |

The corrected run retained the first candidate's nine documented skips and added one capability-aware launcher regression skip: `test_read_unique_regular_refuses_real_symlink_ancestor_before_content_when_supported`, because Windows directory-symlink creation was unavailable under the non-elevated test token (WinError 1314). The same six warnings remained: four third-party NumPy-timedelta deprecations from `exchange_calendars`, one deliberate Pydantic serializer warning from the invalid-constructed-mode regression, and one yfinance `raise_errors` deprecation warning.

After the passing gate, the exact documented `REHEARSE` command was run once against corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`. It returned exit `0` and reproduced the complete JSON object above exactly: 1,362 LF-normalized UTF-8 bytes at SHA-256 `8523BBDCF497308D9D7F1BDC2FABD8FCD4420D69DB1C81A9E4ABE8F78ABB35AF`, or 1,395 captured Windows-CRLF UTF-8 bytes at SHA-256 `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`. Its semantics remained 19 `NO_CONTACT`, 0 `CONTACTED`, 0 `CONTACT_POSSIBLE`, inventory `PASS`, and `AUTHORITY_NOT_CONSUMED`. Only the exact disposable synthetic target was removed after capture; the rehearsal base returned to zero children and the worktree remained clean.

Corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` reached `COMPLETION_CANDIDATE / NOT_ACCEPTED / AWAITING_FRESH_INDEPENDENT_REVIEW` at this evidence stage. No network/source request, second vintage, live raw/private-data or `M:` access, dependency change, host/storage/security action, Checkpoint 3C, IR-A1, Phase 6+, brokerage action, recommendation, order, trade, or Tier 1 authority occurred. IR-R1 remained `UNAUTHORIZED / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`.

## Fresh corrected-bundle independent review

Evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90` preserves the corrected implementation chain and this completion evidence. Its exact Git archive is `reports/review/ir_i1_corrected_offline_implementation_completion_review_bundle_8d55d3a.zip`: 1,834,611 bytes, SHA-256 `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E`, with a matching full-commit ZIP comment and 353 entries comprising 301 files and 52 directories.

A different fresh independent reviewer reconciled all 301 file paths and Git blobs, all 52 directories, all 6,983,575 uncompressed file bytes, CRCs, modes, rehearsal encodings, accepted-design identity, evidence claims, and absence of the seven future JSON authority/review artifacts. It reviewed all five original findings and adjacent recovery, publication, command-bound, process-attestation, and authority-accounting behavior. Its bounded cache-disabled regression selection passed 62 tests with no failure and four previously documented third-party warnings in 277.70 seconds. Formal verdict: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

Exact independent evidence is in [`incremental_refresh_offline_implementation_independent_review.md`](incremental_refresh_offline_implementation_independent_review.md). Corrected implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` is now `INDEPENDENTLY_APPROVED / NOT_ACCEPTED / AWAITING_EXPLICIT_USER_ACCEPTANCE`. The first candidate and first bundle remain rejected.

## Mandatory acceptance gate

This gate required explicit user acceptance or rejection of the exact independently approved candidate. Review approval alone could not accept or close IR-I1 or authorize IR-R1. The governed future JSON review-gate and authority artifacts remained absent.

## User acceptance and closure

On September 8, 2026, the user explicitly accepted corrected IR-I1 candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` and authorized recording IR-I1 as complete, accepted, and closed. [`incremental_refresh_offline_implementation_acceptance.md`](incremental_refresh_offline_implementation_acceptance.md) is the controlling acceptance record.

IR-I1 is `COMPLETE / ACCEPTED / CLOSED`; no implementation checkpoint is active. The first candidate remains rejected, and IR-R1 remains `UNAUTHORIZED / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`. Acceptance created no live, network, raw/private-data, `M:`, dependency, host/storage/security, IR-A1, Checkpoint 3C, Phase 6+, brokerage, recommendation, order, trade, or Tier 1 authority.

Any future IR-R1 proposal must separately freeze the exact cutoff and expected session count, command, host/root/destination, byte/time bounds, 19/3/57/57 ceilings, implementation/runtime/launcher/current-phase identities, independent-review record, and user-authorization record. The user must then give fresh explicit authorization before the first possible HTTP egress.
