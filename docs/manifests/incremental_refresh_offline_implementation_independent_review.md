# IR-I1 Corrected Offline Implementation — Fresh Independent Review

**Review completed:** September 8, 2026 at 04:50 EDT (America/New_York)

**Decision:** `APPROVE`

**Severity counts:** `P1=0 / P2=0 / P3=0`

**Corrected implementation candidate:** `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`

**Evidence commit:** `8d55d3aa42328651773b673a203574f4aafb9b90`

**Disposition:** `INDEPENDENTLY_APPROVED / NOT_ACCEPTED / AWAITING_EXPLICIT_USER_ACCEPTANCE`

## Review object

The fresh reviewer examined the immutable Git archive:

`reports/review/ir_i1_corrected_offline_implementation_completion_review_bundle_8d55d3a.zip`

| Bundle evidence | Independently verified result |
| --- | --- |
| Archive bytes | `1,834,611` |
| Archive SHA-256 | `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E` |
| ZIP commit comment | `8d55d3aa42328651773b673a203574f4aafb9b90` |
| Entries | 353 total: 301 files and 52 directories |
| Uncompressed file bytes | `6,983,575` |
| Framed aggregate file-content SHA-256 | `575058F2FF5C070C292BEE0C6EBD729C8C3364A8F7DC7CD6AC9A43FE415D6522` |
| Git reconciliation | 301/301 file paths and bytes and 52/52 directories matched; no extra, omitted, non-blob, mode-anomalous, duplicate, unsafe, or CRC-failing entry |
| Reviewed worktree | Clean at evidence commit before and after review |

The first candidate `86611fb667b1d78501e47a8643db445bf4ce0564`, first evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c`, first bundle SHA-256 `9ACA25A048543D209FEFAC10894A00F75E941169361BDF927FABA5E5B1466C27`, and verdict `REJECT / FOUR_P1 / ONE_P2 / ZERO_P3` remain preserved and rejected. They were not substituted, relabeled, or used as approval evidence.

## Independent findings review

The reviewer examined archived governance, accepted IR-D1 v1.4, implementation, launchers, tests, completion evidence, corrections, and timeline. It independently concluded that all five original findings are closed:

1. canonical mutable governance files no longer cause unconditional rejection of a valid reviewed implementation;
2. pre-import Git evidence uses a scrubbed, fixed local namespace and rejects redirection and external configuration authority;
3. every governed ancestor is validated before content access and rechecked afterward, with fail-closed reparse handling;
4. authenticated work-in-progress namespaces can enter required interrupted-run recovery while foreign residue remains refused; and
5. the original argument vector, stdin bootstrap, runtime source, active process, and last-pre-egress state are directly attested rather than reconstructed by assertion.

The reviewer also traced publish-last activation, full-union verification, rollback and completed re-entry, plan-only and partially published recovery states, reserve-before-transport accounting, separate adapter and actual-egress ledgers, per-symbol and total ceilings, conservative `CONTACT_POSSIBLE` sealing, no-client terminal recovery, and authority-consumption derivation. It confirmed that the mirrored launcher command is 3,616 UTF-16 code units and retains the 4,096-unit limit. No adjacent regression or weakened fail-closed boundary was found.

The recorded sealed rehearsal was mechanically reproduced as 1,362 LF-normalized UTF-8 bytes at SHA-256 `8523BBDCF497308D9D7F1BDC2FABD8FCD4420D69DB1C81A9E4ABE8F78ABB35AF`, and as 1,395 Windows-CRLF UTF-8 bytes with 33 separators at SHA-256 `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`. All seven future JSON review-gate and authority artifacts listed in the completion record remained absent.

## Focused independent regression run

The reviewer ran the following exact offline, cache-disabled selection against files byte-identical to the archive:

```powershell
$tests = @(
    'tests/test_ir_r1_launcher.py::test_predependency_surface_allows_canonical_docs_to_predate_runtime_records',
    'tests/test_ir_r1_launcher.py::test_git_ignores_inherited_redirection_and_uses_exact_local_namespace',
    'tests/test_ir_r1_launcher.py::test_git_ignores_repository_replacement_refs_and_refuses_alternate_store',
    'tests/test_ir_r1_launcher.py::test_git_refuses_repository_local_external_config_include',
    'tests/test_ir_r1_launcher.py::test_read_unique_regular_refuses_mocked_ancestor_reparse_before_content',
    'tests/test_ir_r1_launcher.py::test_read_unique_regular_rechecks_ancestor_identity_after_content_read',
    'tests/test_ir_r1_launcher.py::test_read_unique_regular_refuses_real_junction_ancestor_before_content',
    'tests/test_ir_r1_launcher.py::test_launcher_and_runtime_authority_construct_the_same_exact_command',
    'tests/test_ir_r1_launcher.py::test_process_start_info_round_trip_attests_exact_scrubbed_child',
    'tests/test_ir_r1_launcher.py::test_direct_file_process_refuses_before_governed_behavior',
    'tests/test_ir_r1_launcher.py::test_bootstrap_command_or_runtime_drift_refuses_before_governed_behavior',
    'tests/test_ir_r1_launcher.py::test_stage_zero_rejects_changed_stdin_before_payload_behavior',
    'tests/test_incremental_run.py::test_runtime_client_rejects_process_drift_at_last_pre_egress_gate',
    'tests/test_incremental_run.py::test_source_runtime_environment_rejects_each_attestation_boundary',
    'tests/test_incremental_run.py::test_current_phase_drift_is_rechecked_at_last_pre_egress_runtime_gate',
    'tests/test_incremental_run.py::test_real_loader_recovers_after_plan_publication_without_unintended_network',
    'tests/test_incremental_run.py::test_real_loader_recovers_sealed_summary_without_client_or_new_egress',
    'tests/test_incremental_run.py::test_real_loader_recovers_terminal_manifest_prefix_without_client_or_new_egress',
    'tests/test_incremental_run.py::test_real_loader_recovers_child_before_inventory_activation_without_client'
)
& .\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -o 'addopts=' -q @tests
```

Result: `62 passed, 4 warnings in 277.70 seconds (0:04:37)`; wrapper wall time was 290.5 seconds. The four warnings were the already documented third-party `exchange_calendars` NumPy-timedelta deprecations. There was no failure, protected-data access, or live/source contact.

## Verdict and continuing boundary

The formal verdict is `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, with no unresolved issue blocking presentation of corrected candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` for explicit user acceptance.

This review did not itself accept or close IR-I1. It did not create `docs/manifests/ir_i1_independent_review.json`, an IR-R1 execution freeze, runtime authority, or user-authorization record. It authorized no network/source contact, second vintage, `data/raw/yahoo`, `data/private`, live destination, `M:`, dependency change, host/storage/security action, IR-A1, Checkpoint 3C, Phase 6+, brokerage action, recommendation, order, trade, or Tier 1 action. IR-R1 remained `UNAUTHORIZED / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`.

## Subsequent user acceptance

After this review, the user explicitly accepted corrected candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` on September 8, 2026 and authorized recording IR-I1 as complete, accepted, and closed. Exact acceptance is recorded separately in [`incremental_refresh_offline_implementation_acceptance.md`](incremental_refresh_offline_implementation_acceptance.md). That acceptance did not authorize IR-R1 or any other prohibited action above.
