# MRIE Project Memory and New-Task Handoff

**Last updated:** September 14, 2026
**Purpose:** Current project-local continuity record for a new agent task
**Canonical authority:** `AGENTS.md`, `docs/OPERATING_MODEL.md` (how authority is granted), `docs/CURRENT_PHASE.md` (what is granted), accepted manifests, and the append-only timeline take precedence if this summary ever conflicts with them

## Read this first

MRIE is the Market Rotation Intelligence Engine, an independent market-research and investment-intelligence project. Its only authorized root is:

`C:\Projects\Market Rotation Intelligence Engine`

Do not read, inspect, copy, import, execute, or depend on another local project. Do not use Scout, AIP, the user's other stock applications, or any shared database/environment. User-supplied artifacts may be used only when explicitly supplied for the current task.

MRIE is research and decision support. It must not connect to a brokerage, generate orders, execute trades, or operate autonomously.

## Current state

- **Recorded IR-R1 incident and retired identities.** At approximately `2026-09-09 09:56 EDT`, an uncommitted test directly invoked native-curl `YFinanceLiveClient.fetch()` for `SPY` over requested dates `2026-09-01` through `2026-09-02` while relying on a Python socket audit hook that does not reliably block native curl. A Yahoo response returned; disposition remains `CONTACTED / UNGOVERNED_TEST_PROBE / NO_APPLICABLE_AUTHORITY`. Response content was not intentionally inspected or persisted, and the direct path had no ledger, raw destination, authority record, or governed IR-R1 output. No retry occurred or is permitted. All earlier authorization and candidate identities remain retired, rejected, or invalidated and do not transfer. See [`manifests/ir_r1_ungoverned_test_contact_incident_20260909.md`](manifests/ir_r1_ungoverned_test_contact_incident_20260909.md).
- **Offline containment correction accepted; new post-incident freeze rejected; IR-S1 active offline.** Commit `221408989975315fcefbd1dd322815fe2e97340b` makes direct unledgered `fetch()` unconditionally refuse, requires the exact attempt ledger and durable adapter/egress reservations before native transport, and completes the one-use 967-entry runtime-closure hardening. Exact-commit checks passed, fresh independent review returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, and the user explicitly accepted the correction on September 9, 2026. The later exact freeze candidate `8f4e892584f47f569c99388f04dbe5b2c94eb230` was independently rejected `ONE_P1 / ONE_P2 / ZERO_P3`: mandatory full-gate and same-entry rehearsal evidence was absent, and this memory contained stale approval claims. The canonical freeze is withdrawn, the approval-only review JSON remains absent, and no active IR-R1 candidate or live authority exists. The user's September 9 instruction activates only `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`, now narrowed to `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` by the approved design below. See [`manifests/ir_r1_postincident_freeze_independent_review_outcome.md`](manifests/ir_r1_postincident_freeze_independent_review_outcome.md) and [`CURRENT_PHASE.md`](CURRENT_PHASE.md).
- **IR-S1 design selected and independently approved; first implementation rejected.** ADR 0012 found the original elevation-free, non-persistent real-host boundary infeasible through the approved dependency-free Windows surfaces and selects a future host-wide Windows Defender Firewall deny plus Job Object lifecycle. Exact reviewed bytes were ADR 0012 `38,398 / 042C21EB…`, runtime trust boundary `21,202 / 4BC7E72A…`, and first-candidate rejection `3,204 / EB0DAA19…`; fresh review at `2026-09-09 17:42 EDT` returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. The first 19,031-byte broker draft at SHA-256 `F910EF38…` remains rejected `EIGHT_P1 / FIVE_P2 / TWO_P3`, was removed, and must not be restored. IR-S1 remains active only for a replacement offline implementation, deterministic fake-backend `REHEARSE_TOOL`, dedicated complete gate, and fresh exact-byte review. No approved or executable broker is active; no real firewall, service, profile, or host state was inspected or changed; no elevation, network/source contact, or Tier 1 authority occurred. See [`adr/0012-ir-r1-offline-windows-egress-boundary.md`](adr/0012-ir-r1-offline-windows-egress-boundary.md), [`sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md`](sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md), [`manifests/ir_s1_first_broker_candidate_rejection.md`](manifests/ir_s1_first_broker_candidate_rejection.md), and [`manifests/ir_s1_safe_rehearsal_boundary_design_independent_review.md`](manifests/ir_s1_safe_rehearsal_boundary_design_independent_review.md).
- **IR-S1 Replacement Full Candidate 1 rejected before execution; correction remains offline.** The distinct nine-file `IR-S1 Replacement Full Candidate 1 — Unexecuted Static Candidate` received fresh independent exact-byte `REJECT / TWO_P1 / ONE_P2 / ZERO_P3` at `2026-09-14T07:59:16-04:00`. P1 findings require frozen monotonic-cadence ordinary while-child revalidation and a production-shaped fake mutation ledger/disposition chain. P2 requires exhaustive rejection of every artifact not permitted by the frozen record-contract manifest. The candidate was not executed or accepted; no script, test, gate, doctor, environment repair, host-policy action, elevation, network/source contact, `M:` access, or Tier 1 authority creation or consumption occurred. Correction may proceed only within `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_1_rejection.md`](manifests/ir_s1_replacement_full_candidate_1_rejection.md).
- **IR-S1 Replacement Full Candidate 2 rejected before execution; Candidate 3 remains offline-only.** Fresh independent read-only exact-byte static review on September 14, 2026 returned `REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3` for the distinct nine-file Candidate 2. The five P1s are: non-atomic fake mutation/disposition handling with no post-mutation/pre-disposition uncertainty proof; contradictory coordinator/security versus broker/test expectations for `mutate_then_throw` and four `continuous_*` drift scenarios; an incomplete ADR-required production-shaped fake policy model; a 50 ms monitor that can mask cadence skips/overruns without an explicit overrun scenario; and failure to bind all governing coordinator, broker, runtime, executable, and configuration identities into the canonical authorization payload/hash before readiness. Candidate 1's unexpected-evidence P2 appears closed. Candidate 2 was not executed or accepted and must never be executed; no environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 3 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_2_rejection.md`](manifests/ir_s1_replacement_full_candidate_2_rejection.md).
- **IR-S1 Replacement Full Candidate 3 rejected before execution; Candidate 4 remains offline-only.** Fresh independent read-only exact-byte static review at `2026-09-14T11:43:59-04:00` returned `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3` for the distinct nine-file Candidate 3. The broker's timeout deadline defaulted to zero and became nonzero only for `command_timeout`, so ordinary commands lacked ADR 0012's independent maximum monotonic deadline; the loop also admitted and advanced a due 50 ms cadence sample before checking an already-expired deadline, allowing post-deadline evidence and delayed termination. All seven prior defects and full downstream reconciliation otherwise passed. `Add-Type` / `csc` is a documented execution-review trust-base limitation, not a counted finding. Candidate 3 was not executed or accepted and must never be executed; no project execution, `.venv`, environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 4 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_3_rejection.md`](manifests/ir_s1_replacement_full_candidate_3_rejection.md).
- **IR-S1 Replacement Full Candidate 4 rejected before execution; Candidate 5 remains offline-only.** Fresh independent read-only exact-byte static review at `2026-09-14T13:20:01-04:00` returned `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3` for the distinct nine-file Candidate 4. One P1 is the missing fresh deadline check after completion-handoff Job Object and policy observations and before continuation or terminal acceptance, which can mask expiry of the old deadline. The other is an impossible evidence-capacity bound: a valid 10-second ordinary hang at a 50 ms one-artifact cadence yields roughly 200 sample artifacts plus fixed evidence, while inventory rejects the 97th total artifact. All nine identities, 41 contracts, 22 roles, 33 scenarios, 39 adversarial cases, 46 focused cases, and Candidate 4 status/version otherwise reconciled. `Add-Type` / `csc` is a documented execution-review trust-base limitation, not a counted finding. Candidate 4 was not executed or accepted and must never be executed; no project execution, `.venv`, environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 5 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_4_rejection.md`](manifests/ir_s1_replacement_full_candidate_4_rejection.md).
- **IR-S1 Replacement Full Candidate 5 rejected before execution; Candidate 6 remains offline-only.** Fresh independent read-only exact-byte static review at `2026-09-14T15:11:00-04:00` returned `REJECT / EIGHT_P1 / ONE_P2 / ZERO_P3` for the distinct nine-file Candidate 5. The eight P1s are: capacity preflight dereferences uninitialized `$stateRoot`; deadline expiry calls nonexistent Job Object `Terminate`; deadline permits can become stale and are insufficiently bound; the two-command/400-sample retained-handle envelope exceeds the 128-handle cap while the fast-schedule fixture does not prove it; the monitor-overrun fixture contradicts its required child-exit disposition; inventory is durably sealed before publication state changes, leaving a fallible uninventoried-evidence gap; the mandatory focused gate still asserts Candidate 4; and the mandatory completion-handoff scenario exceeds the coordinator's derived path bound. The P2 is inconsistent sequence/timestamp state when a deadline crosses a full-batch flush. Candidate 5 was not executed or accepted and must never be executed; no project execution, `.venv`, environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 6 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_5_rejection.md`](manifests/ir_s1_replacement_full_candidate_5_rejection.md).
- **IR-S1 Replacement Full Candidate 6 rejected before execution; Candidate 7 remains offline-only.** Fresh independent read-only exact-byte static review at `2026-09-14T17:08:50-04:00` returned `REJECT / SEVEN_P1 / ZERO_P2 / ZERO_P3` for the distinct nine-file Candidate 6. The seven P1s are: the broker inventories two coordinator bootstrap records without retaining their identities in the registry; deadline-permit validation lacks a final adjacent monotonic-clock read and next-command protection; the permit omits the exact command descriptor and child process identity; terminal eligibility precedes outcome-specific containment/reconciliation and a binding-rejection path bypasses terminal deadline enforcement; capacity constants are one file and one aggregate entry below the actual maximum; monitor and capacity convergence loops are unbounded; and expiry queries Job Object state before termination. The canonical 41-contract tuple independently reconciled to `E8BEB56806BA2EC8F854D35FF5A2F4FFBD132AD5D15DB72F35EBFE934DE9ED90`. Candidate 6 was not executed or accepted and must never be executed; no project execution, `.venv`, environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 7 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_6_rejection.md`](manifests/ir_s1_replacement_full_candidate_6_rejection.md).
- **IR-S1 Replacement Full Candidate 7 rejected before execution; Candidate 8 remains offline-only.** Fresh independent read-only exact-byte static review completed on `2026-09-14` and returned `REJECT / NINE_P1 / ZERO_P2 / ONE_P3` for the distinct nine-file Candidate 7. The nine P1s are: a false canonical contract digest pin; terminal writer/reader schema asymmetry; two timeout scenarios missing from the frozen registry and semantic consumers; an unreachable `inventory_seal_failure` proof; non-canonical insertion-order serialization instead of recursive code-point sorting; a capacity classification contradiction; a missing two-lease fast-capacity expectation; an invalid determinism comparison over run-bound terminal fields; and a post-termination observation-failure record that falsely hardcodes a successful first zero count. The P3 is three stale Candidate 5 or terminal/overrun schema-v5 labels. The actual 41-contract compact ASCII JSON is 5,076 bytes and independently hashes to `67BB3FF36DB92F193EB2A7107393A874163408B5CF739A88AEAE74222E8EB057`. Candidate 7 was not executed or accepted and must never be executed; no project execution, `.venv`, environment, network, elevation, host-policy, live raw/private, `M:`, or Tier 1 action occurred or was consumed. Replacement Candidate 8 may proceed only inside `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`. See [`manifests/ir_s1_replacement_full_candidate_7_rejection.md`](manifests/ir_s1_replacement_full_candidate_7_rejection.md).
- **Candidate 7 supplemental review adds three P1 findings; original rejection remains unchanged.** A later read-only exact-byte review of the same nine Candidate 7 identities is recorded as `SUPPLEMENTAL REVIEW / THREE_ADDITIONAL_P1 / ORIGINAL REJECT UNCHANGED`. The supplement identifies an obsolete timeout-transition expectation in the mandatory synthetic gate, incompatible `terminalCompetingOutcome` writer/validator semantics, and a `next_deadline_transition_pause` coordinator/broker deadlock. It also refines the future `inventory_seal_failure` injection boundary without counting a fourth finding. The original `REJECT / NINE_P1 / ZERO_P2 / ONE_P3` verdict and rejection manifest remain historically unchanged. Candidate 8 remains offline-only; no execution or authority consumption occurred. See [`manifests/ir_s1_replacement_full_candidate_7_supplemental_review.md`](manifests/ir_s1_replacement_full_candidate_7_supplemental_review.md).
- Phase 0 — Governance Foundation: complete and accepted.
- Phase 1 — Reproducible Engineering Foundation: complete and accepted.
- Phase 2 — Data Requirements and Source Evaluation: complete, accepted, and closed.
- Phase 3 — Minimal Market-Data Pipeline: Checkpoint 3A is complete, accepted, and closed at second corrective implementation `b0a387e4d73de62280d21da4a9eb7fe4b359de87` with final-evidence commit `64cb63b97ab66b082fae749dae3e8c3238ca75d2`. Checkpoint 3B is closed as **"candidate rejected, evidence admitted"** under [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) (September 6, 2026): implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` and corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` were rejected on independent review (a `COMPLETE`-snapshot publication race, then a Windows hard-link alias race plus a consumed-sequence P1 and three P3s; all but the hard-link finding were corrected offline at `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`). The one governed Yahoo/yfinance backfill is consumed. Its `COMPLETE` snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` (manifest SHA-256 `4CD1702F…`; 62 files, 918,622 bytes, aggregate SHA-256 `E7D60135…`; 19 instruments × 400 XNYS sessions through cutoff `2026-08-28`) is admitted as research input labeled `UNSEALED_HISTORICAL_EVIDENCE`, `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `REVISION_UNKNOWN`, `LICENSING_UNKNOWN`, `CAPITAL_GAINS_DATA_INSUFFICIENT`, and `PUBLICATION_NOT_PROVEN_LINEARIZABLE`.
- Evidence invariant (ADR 0011 Decision 1): content-addressed byte identity with create-once writes and read-time SHA-256 verification; `nlink == 1` is retained as a point-in-time fail-closed validation and diagnostic at its existing code points; the residual same-SID hard-link alias window is accepted `BELIEVED` / `NOT_VERIFIED`.
- Closed implementation checkpoint: **`IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof` is complete, accepted, and closed.** Primary implementation `a79adae8618f008d8533449cad41ed9a0b19f795`, first exact candidate `86611fb667b1d78501e47a8643db445bf4ce0564`, and first evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c` remain rejected after fresh exact-byte review returned `REJECT / FOUR_P1 / ONE_P2 / ZERO_P3`. Corrective commits culminated in accepted implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`; reviewed evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90` and its exact corrected bundle received fresh `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; approval evidence commit `c8e74869232d35710d45ce37f4669c7f6fe22695` preserved that verdict; and the user explicitly accepted the exact candidate on September 8, 2026. Exact rejection, correction, completion, approval, and acceptance evidence are in [`manifests/incremental_refresh_offline_implementation_review_corrections.md`](manifests/incremental_refresh_offline_implementation_review_corrections.md), [`manifests/incremental_refresh_offline_implementation_completion.md`](manifests/incremental_refresh_offline_implementation_completion.md), [`manifests/incremental_refresh_offline_implementation_independent_review.md`](manifests/incremental_refresh_offline_implementation_independent_review.md), and [`manifests/incremental_refresh_offline_implementation_acceptance.md`](manifests/incremental_refresh_offline_implementation_acceptance.md). IR-S1 is now the sole active implementation checkpoint and is offline-only. Research Slice 1 remains complete, accepted, immutable, and closed; breadth and flow sub-scores remain `DATA_INSUFFICIENT`; live revision sensitivity remains untested; no `VERIFIED` point-in-time claim is possible from the single received vintage.
- Superseded pre-incident IR-R1 history: the user authorized exact implementation `d96a427758a5f847d2b1ca1810d2e7779116d98b` and scope SHA-256 `24F787B59A780990650E57B800B1356188183B7445E3E8CB1B4B2D79832617F9`; authority records were committed at `60a674d46f756ce4556737a8aeb99db7ee44ece4`. Two launcher invocations stopped before execution and before Yahoo contact: first on 52 ignored source-tree bytecode shadows, then on DuckDB 1.5.5 native child modules `_duckdb._sqltypes` and `_duckdb._func`. No attempt-ledger namespace existed, authority remained unconsumed, and fresh review rejected the launcher with `ONE_P1 / ONE_P2 / ZERO_P3`. [`manifests/ir_r1_precontact_failure_outcome.md`](manifests/ir_r1_precontact_failure_outcome.md) records the outcome; archived records are under [`manifests/archive/ir_r1_precontact_d96a427/`](manifests/archive/ir_r1_precontact_d96a427/). First replacement candidate `15639de53ca75ddd7b623fe72fb66e7754901f7b`, freeze SHA-256 `7A08C488FE494329E9D3F9DA16F31EFF92A4837801CF55C69E01ECCFA4A0B949`, and scope SHA-256 `F2FB9E744F062DAE3A409C6A6EA4587A473326DAF325DF1EAD4D41D6B5CD02B4` were rejected offline. The second correction that followed is invalidated by the controlling incident override above; no active candidate exists.
- Incremental-refresh design checkpoint `IR-D1`: exact v1.1 commit `efdcb60ab72d8f168ad2872159416bf8ba3768b6` was independently rejected for two P1 and two P2 findings. Corrected v1.2 at `d76fc6dc7e13a8895d7df99bafdec29b7b1d6610` resolved all four but was independently rejected for one P2 logical-versus-transport cardinality ambiguity. Corrected v1.3 at `18c8763e08b3687b809a1f7bf85238e74a4e8bfd` resolved cardinality but was independently rejected for one P2 authority-consumption boundary. Corrected v1.4 at `5d2252f4e6bfe5b84bece5adacf66037b34b914a` received independent `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` and is **complete / accepted / closed**; exact acceptance is [`manifests/incremental_refresh_design_acceptance.md`](manifests/incremental_refresh_design_acceptance.md). It preserves every analytical/publication correction, keeps 19/3/57 adapter counting, and adds a distinct maximum-57 actual-HTTP ledger and authority boundary at actual egress. The user's below-1% mean absolute changed-record tolerance remains, with structural-change override. The user's conditional continuation authority activated offline `IR-I1`.
- Operating model ([`OPERATING_MODEL.md`](OPERATING_MODEL.md)): Tier 1 irreversible/external actions need explicit per-action authority consumed only at first external or irreversible contact, with mandatory fixture rehearsal; Tier 2 project-local reversible work and Tier 3 offline code/tests/docs run only within the active checkpoint's narrower scope and prohibitions, with retry where that checkpoint permits it. Tooling failure or UAC cancellation before contact never consumes authority.
- Storage/relocation track: **parked**. ADR 0010 is narrowed to an optional future sealed layer. The Samsung 990 PRO (`eui.0025384561419547`) is provisioned as GPT/MSR + one NTFS 4 KiB `MRIE_SECURE` volume at `M:` with a protected root and the non-authoritative candidate `M:\Market Rotation Intelligence Engine`; the R4 readiness audit last returned `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP` on a 56-byte `.dropbox.device` file (not re-queried); the one-shot remediation attempt `942560f44ffa4187ba8d5feff5fef278` closed `CONTROLLER_RESULT_ABSENT / MRIE_CONTROLLER_START_NOT_ATTESTED` before touching `M:`. No rerun, Stage B, R5–R11, migration, or cutover is authorized; re-entry only by a new ADR after the first Phase 5 report and a second governed vintage. `C:\Projects\Market Rotation Intelligence Engine` remains sole authority.
- Backup: `COMPLETED` on September 6, 2026 as `evidence-backup-20260906T133112Z-0a49b40` on `M:\Market Rotation Intelligence Engine\backups\` (Tier 1, under `docs/manifests/backup_m_evidence_copy_authorization.md`; outcome in `docs/manifests/backup_m_evidence_copy_outcome.md`): the 62 raw files (aggregate `E7D60135…`), `mrie.duckdb`, the review bundles, and a Git bundle of `0a49b40` were copied once, hash-verified, and recovery-cloned. `M:` is the designated backup medium and remains a non-authoritative candidate root; the authority is consumed and a further backup needs a new record. The tool is `scripts/backup_evidence.ps1` (Rehearse mode never touches `M:`).
- Quality gate: green on exact clean corrected IR-I1 implementation `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` as of September 8, 2026. `scripts/check.ps1 -IrI1OfflineVerification` passed in 3,643 seconds: 1,779 collected, 2 deliberate `live_raw` deselections, 1,777 selected, 1,767 passed, 10 documented skips, and 6 warnings; statements `13,896 / 14,577 = 95.3282568429718%`, branches `4,377 / 4,802 = 91.149521032903%`, combined `18,273 / 19,379 = 94.2927911656948%`; 220 files formatted/Ruff-clean; strict mypy clean across 87 source files; both doctors 32 `PASS` / 0 `WARN` / 0 `FAIL` / 4 `INFO`; security passed across 301 tracked files with Git history clear. Thresholds remain unchanged and no coverage omission was added. The exact post-gate no-contact rehearsal reproduced the prior deterministic output: captured Windows-CRLF JSON stdout 1,395 bytes, SHA-256 `D336E4CC57D8DBA53BE3BB989EDB0BD6A02FA06E195B2977134CCF0A68AC1728`; 19 `NO_CONTACT`, zero possible/actual contact, inventory `PASS`, and authority unconsumed. The exact synthetic target was removed and the rehearsal base returned to zero children. The first rejected candidate's earlier gate remains preserved in the completion record. Run the gate from PowerShell 7 and always invoke `.\.venv\Scripts\python.exe` explicitly.
- Independent review and acceptance: exact 1,834,611-byte bundle SHA-256 `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E` is bound to evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90`; all 353 entries and 6,983,575 uncompressed bytes reconciled, and the fresh reviewer returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` after 62 focused tests passed with four known third-party warnings in 277.70 seconds. The user explicitly accepted that exact candidate, closing IR-I1. No current IR-R1 independent-review JSON, user authorization, or runtime authority exists. Checkpoint 3C, network/source access, live raw/private-data access, any `M:` access, `IR-A1`, and Phases 6–11 remain unauthorized, and no Tier 1 authority was consumed.
- Yahoo/yfinance is selected as the provisional core EOD price and volume source under ADR 0008. The user explicitly accepted unresolved licensing uncertainty and revised-history limitations.
- The three accepted vendor licensing inquiries were user-confirmed sent on August 28, 2026. Alpha Vantage's first reply and clarification were supplied on August 29; Alpha Vantage fails the accepted source gate under standard terms. EODHD and Massive / ETF Global replies remain pending.
- The active vendor-related follow-up authorization is limited to preserving and evaluating replies against the accepted licensing and data-quality gates.
- A separate manual portfolio-context authorization permits a private, Git-ignored record of positions and thesis information explicitly supplied by the user; it does not alter the frozen universe or authorize live tracking.

## Accepted evidence commits

| Milestone | Accepted commit |
| --- | --- |
| Phase 0 baseline | `173bcf1ebc88ef0a1b98daf8e3eb995a104720f4` |
| Checkpoint 1A | `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d` |
| Checkpoint 1B implementation | `467bfe841ff67b7959ae60129134b17d08640144` |
| Checkpoint 1C implementation | `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` |
| Phase 1 final evidence | `e2b98022d6a3d083846296266077d2834d59bb4a` |
| Checkpoint 2A | `dbd00a5d38b24bd0e598d151b9969565a8925be5` |
| Checkpoint 2B | `6b4e6596af154c5453805e9b748c366d4c9589df` |
| Checkpoint 2C | `6f4d24efa073452b024574e6b6c6b9342d7a18af` |
| Checkpoint 2D | `4819c78e0edbaaa4e80943e48f8856270d908cfc` |
| Phase 2 acceptance and inquiry authorization | `1ca096bcc122e3a122134a0ba339455bf5c011c6` |
| Checkpoint 3A accepted implementation | `b0a387e4d73de62280d21da4a9eb7fe4b359de87` |
| Checkpoint 3A accepted final evidence | `64cb63b97ab66b082fae749dae3e8c3238ca75d2` |
| Research Slice 1 accepted implementation | `97a733771125a90accb367a82becc93e5404ba80` |
| Research Slice 1 reviewed closure | `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18` |
| IR-D1 v1.4 accepted design | `5d2252f4e6bfe5b84bece5adacf66037b34b914a` |
| IR-I1 accepted implementation | `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` |
| IR-I1 reviewed evidence | `8d55d3aa42328651773b673a203574f4aafb9b90` |
| IR-I1 independent-approval evidence | `c8e74869232d35710d45ce37f4669c7f6fe22695` |

## Phase 3 review history

- Initial Checkpoint 3A completion candidate `3c1c37974d8c285ed158b724c4ea8d187ba9cf5e` was independently rejected on August 30, 2026 and is not approval evidence.
- Corrective implementation `8246a5dadf3203cb641a3596b97ce6de003a8358` was independently rejected on August 30, 2026 and is not approval evidence.
- Second corrective implementation `b0a387e4d73de62280d21da4a9eb7fe4b359de87`, supported by final-evidence commit `64cb63b97ab66b082fae749dae3e8c3238ca75d2`, was independently approved with no remaining P1, P2, or P3 findings and explicitly accepted by the user on August 30, 2026.

## What has been built

### Governance and engineering foundation

- independent project root, Git repository, Python 3.12 virtual environment, exact dependency lock, package skeleton, tests, lint, formatting, and strict typing;
- project-contained settings, dotenv isolation, fail-closed path containment, structured logging, and a read-only doctor;
- safe governed reads hardened against links, junctions, reparse points, hardlinks, ancestor replacement, identity swaps, interpolation, and descriptor-close failures;
- project-local DuckDB warehouse with Migration 1, checksum-governed migration history, transaction handling, foundational point-in-time instruments/observations, and enforced lineage;
- clean-environment reproduction and security/secret verification; and
- no Git remote and no dependency on another project.

### Phase 2 planning foundation

- end-of-day cadence selected;
- future daily end-of-day report plus weekly summary selected;
- initial baseline selected as clearly labeled Demand Proxies using price, relative strength, volume, and breadth;
- research suggestions must be explainable leads, not buy/sell/hold, sizing, entry, target, stop, or execution instructions;
- actual ETF-flow evidence is deferred until an acceptable source is approved;
- flexible, value-conscious source budget, with quality and reproducibility protected;
- `mrie.contracts.v1` and `mrie.quality.v1` accepted;
- source-neutral schemas for price, volume, adjustments, breadth, assets/flow, macro, instruments, manifests, snapshots, revisions, and point-in-time eligibility; and
- provider evaluation, free-source assessment, conditional source plan, vendor questions, and Phase 3 specification completed and accepted.

## Frozen initial universe

Sector ETFs:

`XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`

Benchmark and cross-asset context:

`SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, `UUP`

The core universe is exactly 19 instruments. Additions require a governed versioned decision.

## Permanent evidence rules

- Price, relative strength, volume, breadth, options behavior, and cross-asset behavior are `DEMAND_PROXY` evidence.
- Calculations from AUM, NAV, or shares outstanding are `ESTIMATED_FLOW`.
- Only directly reported creations, redemptions, subscriptions, or withdrawals may be `OBSERVED_FLOW`.
- ETF flow is not “institutional flow” unless the source directly identifies the investor class.
- MRIE must not claim that the same dollars literally left one sector and entered another without evidence.
- Missing evidence is `DATA_INSUFFICIENT`, not zero or no activity.
- Every result must be explainable, source-traceable, timestamped, revision-aware, and reproducible.

## Accepted source plan and later yfinance exception

The accepted Phase 2 plan originally selected no provider and required affirmative licensing, retention, and correction evidence before access. On August 29, 2026, the user explicitly accepted those unresolved risks for Yahoo/yfinance through ADR 0008 and selected it as the provisional core EOD source. This narrow later exception does not rewrite the accepted Phase 2 history or relax the separate breadth, flow, quality, lineage, security, or isolation gates.

1. Resolve written automation, non-display use, permanent raw retention, backups, derived-output, cancellation, coverage, correction, and account-classification rights before access.
2. Compare Alpha Vantage with lower-cost EODHD under identical gates for core EOD data.
3. Require at least 400 valid U.S. sessions for the frozen 19-ETF core. This supports a roughly six-month study plus 200-session and 52-week warm-up.
4. Use ETF Global Constituents through Massive only if its point-in-time coverage and rights pass; purchase is deferred until its separately authorized Phase 3 breadth-input checkpoint.
5. Defer ETF Global Fund Flows until after the Demand Proxy baseline; classify it as `ESTIMATED_FLOW` under the published methodology unless direct contrary evidence is supplied.
6. Use FRED/ALFRED later for approved macro series with vintage and series-specific rights.
7. TradingView Plus remains a human visual companion. No TradingView data, export, scrape, webhook, alert, or credential may feed MRIE under current terms.

ADR 0008 requires an initial Yahoo/yfinance backfill to be labeled `LATEST_REVISED_HISTORY`; exact MRIE-received versions must be stored immutably; overlap changes must be appended, never overwritten; and correction sensitivity must be measured before historical conclusions are promoted. The user's belief that relatively small data changes will not affect conclusions is `BELIEVED`, not `VERIFIED`. Yahoo/yfinance supplies only provisional core price, volume, distribution, and split inputs—not point-in-time breadth, Estimated Flow, Observed Flow, or institutional-flow evidence.

## Free-source conclusion

- EODHD free is the closest price-only candidate: 20 documented calls/day and one year of EOD history, but one year is below the 400-session requirement and permanent-retention rights are unresolved.
- Alpha Vantage free supports only 100 daily observations through ordinary compact output, so it is insufficient for initial history.
- ETF issuer pages and SEC Form N-PORT are useful corroboration but not a unified daily point-in-time historical constituent feed.
- FRED/ALFRED is a strong no-cost later macro source, not an ETF price/breadth/flow replacement.
- A free webpage does not become an approved machine source without automation, storage, retention, and derived-use rights.

## Vendor inquiries

The user authorized inquiry delivery only. Exact questions are in `docs/sources/VENDOR_LICENSING_QUESTIONS.md`.

Official public recipients verified on August 28, 2026:

- Alpha Vantage: `premium@alphavantage.co` — the `.co` domain is correct; Alpha Vantage's official platform is `alphavantage.co`.
- EODHD: `sales@eodhistoricaldata.com`.
- Massive / ETF Global: `sales@massive.com`.

Delivery status is `USER_CONFIRMED_SENT_AWAITING_REPLY`. Michael confirmed sending the three prepared inquiries from `michaelpt123@gmail.com` on August 28, 2026, in the listed order:

- Alpha Vantage at `2:18 p.m. EDT`;
- EODHD at `2:19 p.m. EDT`; and
- Massive / ETF Global at `2:21 p.m. EDT`.

The preserved ignored files are:

- `reports/vendor_inquiries/alpha_vantage_licensing_inquiry.eml`
- `reports/vendor_inquiries/eodhd_licensing_inquiry.eml`
- `reports/vendor_inquiries/massive_etf_global_licensing_inquiry.eml`

Transmission is recorded from Michael's direct confirmation; destination receipt is not independently verified. The exact subjects, timestamps, prepared-body hashes, and evidence limitation are recorded in `docs/sources/VENDOR_INQUIRY_STATUS.md` and the append-only timeline. When a reply arrives, preserve the exact reply and transport metadata supplied by the user, record its availability time, and evaluate it against the accepted gates without taking any access action.

Alpha Vantage's user-supplied first reply is preserved in `docs/sources/ALPHA_VANTAGE_REPLY_2026-08-29.md`, and its later clarification is preserved in `docs/sources/ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md`. The clarification controls the licensing evaluation. It states that the standard terms do not specifically authorize automated API use, grant perpetual raw or backup storage, or expressly grant post-termination derived-research use; no signed addendum was provided. It reconfirms silent replacement without revision history, leaves critical timing and volume semantics unresolved, and says stable identifiers are unavailable. Alpha Vantage is `SOURCE_GATE_FAILED_STANDARD_TERMS` and must not be selected or accessed on current evidence. Favorable coverage, price, adjustment-methodology, and notification answers do not cure the mandatory failures.

## Private manual portfolio context

On August 28, 2026, the user explicitly asked MRIE to know and track positions from one personal account for added insight. The governing policy is `docs/portfolio/README.md`; exact quantities, cost bases, and user-displayed prices are stored only in the ignored project-local append-only file `data/private/portfolio/position_snapshots.jsonl`.

- The record is `USER_REPORTED_PORTFOLIO_CONTEXT`, not canonical market data or verified brokerage data.
- It may be updated only from explicit user reports. Do not infer that an intended transaction executed.
- It may support exact arithmetic summaries and qualitative discussion of company thesis versus sector or regime context.
- It does not change the frozen 19-instrument research universe or create a Capital Engine, Company Engine, score, model, report, alert, or recommendation input.
- No brokerage name, account number, login, credential, or external portfolio connection is required or authorized.
- The initial private snapshot contains five active positions. One position includes a user-reported active-thesis note and an intended-sale note with no execution confirmed.

## Phase 3 plan

- 3A: **complete, accepted, and closed** — accepted implementation `b0a387e4d73de62280d21da4a9eb7fe4b359de87` remains a synthetic-only adapter foundation.
- 3B: **closed as "candidate rejected, evidence admitted"** (ADR 0011). The implementation candidates stay rejected as code; the one-shot backfill is consumed; the `COMPLETE` snapshot is admitted as labeled research input. The historical acquisition, correction, rejection, and offline-reliability records remain the evidence behind it. The storage/relocation work that followed the rejection (VHDX prototype, sealed-evidence model, namespace audit, relocation design, dedicated-SSD provisioning, R4, residue remediation) is parked; its records are historical.
- 3C: unauthorized — separately approved point-in-time historical constituents and constituent price inputs for breadth. Breadth remains `DATA_INSUFFICIENT` in every Research Slice 1 output.
- 3D-minimal: **complete, accepted, and closed within Research Slice 1** — silver Parquet `mrie.observation.v1` records with silver run, quality, and snapshot manifests bound to the raw snapshot; no Migration 2; clean gate; completion and acceptance records. The full Checkpoint 3D as specified (clean-environment reproduction bundle, Phase 3 acceptance candidate) is satisfied by the accepted Research Slice 1 closure.
- Research Slice 1 is **complete, accepted, and closed**. It extended past Phase 3 into the Phase 4 price/volume-only baseline and the Phase 5 Markdown report as one sequenced checkpoint with independent review and explicit user acceptance.

For Yahoo/yfinance only, ADR 0008 replaces the written-rights prerequisite with the user's explicit risk acceptance; ADR 0011 reads that acceptance ("continued private research use") to cover project-local normalization and derived research that is never redistributed, with `LICENSING_UNKNOWN` carried on every derived row and report. Additional Yahoo access, a rerun, incremental or automatic recurring retrieval, and another provider remain separately approval-gated; a second vintage requires its own design checkpoint (revision-identity and precedence rules; ADR 0008 controls 4 and 9) before any request.

Phase 3 does not schedule work or acquire ETF flow or macro data. Rotation calculation and the first report are produced only inside Research Slice 1's Phase 4 and Phase 5 stages, on demand.

## Longer-term roadmap

- Phase 4: deterministic rotation baseline.
- Phase 5: six-month rotation reconstruction and first reproducible research report.
- Phase 6: explainable Rotation Score v1.
- Phase 7: walk-forward probability baselines for 5/10/20/60 trading days.
- Phase 8: governed narrative-feature experiments.
- Phase 9: Company and Management Engines; optional point-in-time SEC Form 4 experiment only if separately authorized.
- Phase 10: advanced models only if they add stable out-of-sample value.
- Phase 11: individually approved dashboard, monitoring, and scheduled daily/weekly delivery.

No phase authorizes brokerage connectivity or trade execution.

## Political, insider, and government boundaries

- Congressional, political-family, president/candidate, personality-centered, and other person-specific political trading are excluded.
- Lobbying is excluded from production unless a later pre-registered experiment passes the governing incremental-value standard.
- SEC Forms 3, 4, and 5 may be tested only as a later optional Company Engine input, with particular attention to discretionary Form 4 open-market purchases and point-in-time availability.
- The user-supplied Form 4 Conviction Watch chat was preserved only as an unverified conceptual Phase 9 experiment reference; MRIE did not adopt its ticker calls or recommendations.
- Federal contract awards may be considered only as a later optional Company Engine input.

## Latest accepted verification state

At the accepted second corrected Checkpoint 3A implementation:

- 430 tests collected: 424 passed;
- six tests skipped only for Windows privilege error 1314;
- statement coverage 94.72%;
- branch coverage 90.62%;
- doctor 33 `PASS`, 1 `INFO`, 0 `FAIL`;
- security and secret checks passed;
- no Git remote; and
- no Yahoo request, market data, Parquet dataset, API credential, provider connection, Migration 2, or unauthorized runtime capability.

Checkpoint 3B's historical acquisition implementation is `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`; its exact completion evidence is in `docs/manifests/phase3b_completion.md`. The original gate collected 681 tests: 674 passed and seven documented skips; statement coverage was 94.68%, branch coverage 90.14%, combined coverage 93.60%, doctor reported 34 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO`, and dependency, Ruff, formatting, strict-mypy, command, Migration 1, security, and secret checks passed. Run `c3b-20260828-20260831t023624z-8bcd4e003943` published complete snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` for ordered universe `mrie.core19.v1` (SHA-256 `9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B`), calendar `mrie.calendar.xnys.exchange_calendars.4.13.2.v1`, exact window `2025-01-27` through `2026-08-28`, and lock SHA-256 `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`. The snapshot contains 7,600 records, is `COMPLETE` with quality `WARN`, and has snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`. The complete local 62-file artifact inventory totals 918,622 bytes and has aggregate SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`. Independent review confirmed those retained artifacts but rejected the implementation/evidence candidate for the single P1 publication race; no P2 or P3 findings were reported. The candidate was left unaccepted at that date; see ADR 0011 for the September 6, 2026 disposition.

Checkpoint 3B corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` attempted to close the original P1 by retaining exact raw and prerequisite-manifest identities through COMPLETE native commit, matching outer and inner guarded inventories, and preserving typed close, rollback, retry, and duplicate-publication behavior. Its clean offline gate collected 700 tests: 693 passed and seven documented skips; statement coverage was 94.64%, branch coverage 90.03%, combined coverage 93.54%, doctor reported 34 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO`, and dependency, Ruff, formatting, strict-mypy, command, Migration 1, security, and secret checks passed. A read-only post-correction reconciliation confirmed the same 62 files, 918,622 bytes, aggregate SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`, and 319-byte marker SHA-256 `A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5`. The correction performed no acquisition. Fresh review nevertheless rejected it for the exact findings in `docs/manifests/phase3b_fresh_review_rejection.md`.

Those figures are historical. Under ADR 0011 (September 6, 2026) Checkpoint 3B is closed as "candidate rejected, evidence admitted." The full `scripts/check.ps1` / `scripts/security_check.ps1` gate was run on `main` on September 6, 2026 after the authorized housekeeping and passed: 719 passed, 7 documented skips, statement coverage 94.57%, branch coverage 90.23%, combined 93.54%, Ruff and format clean, strict mypy clean over 40 source files, doctor 34 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`, and security and secret checks passed with 234 tracked files and a clear history-signature scan.

## Key documents

- `AGENTS.md` — permanent project and safety rules.
- `docs/CURRENT_PHASE.md` — current authorization gate.
- `docs/manifests/phase2_acceptance.md` — accepted Phase 2 record.
- `docs/sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md` — accepted conditional source plan.
- `docs/sources/PHASE_2D_FREE_SOURCE_ASSESSMENT.md` — free-source analysis.
- `docs/sources/VENDOR_LICENSING_QUESTIONS.md` — exact inquiry bodies.
- `docs/sources/VENDOR_INQUIRY_STATUS.md` — recipient and delivery status.
- `docs/sources/ALPHA_VANTAGE_REPLY_2026-08-29.md` — preserved first reply and accepted-gate evaluation.
- `docs/sources/ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md` — controlling current Alpha clarification and failed-gate disposition.
- `docs/adr/0008-yfinance-provisional-core-eod-risk-exception.md` — later provisional-source decision, accepted risks, controls, and non-authorization boundary.
- `docs/adr/0009-vhdx-sealed-evidence-prototype.md` — synthetic-only VHDX host-prototype assumptions, exact mutation scope, and exclusions.
- `docs/PHASE_3_SPECIFICATION.md` — accepted Phase 3 specification.
- `docs/manifests/phase3a_completion.md` — Checkpoint 3A completion candidate and verification evidence.
- `docs/manifests/phase3a_review_corrections.md` — initial rejection disposition and first, later-rejected correction evidence.
- `docs/manifests/phase3a_second_review_corrections.md` — latest rejection disposition, second corrections, adversarial evidence, and scope boundary.
- `docs/manifests/phase3a_acceptance.md` — accepted implementation, independent-review artifact, verification inheritance, and post-acceptance boundary.
- `docs/manifests/phase3a_dependency_lock.md` — exact dependency decision and lock record.
- `docs/manifests/phase3b_dependency_lock.md` — supporting calendar-dependency and lock-change evidence for the Checkpoint 3B completion candidate.
- `docs/manifests/phase3b_completion.md` — exact implementation, gate, one-shot acquisition, local artifact reconciliation, limitation, and acceptance-boundary evidence.
- `docs/manifests/phase3b_review_corrections.md` — rejected-candidate disposition, P1 repair, adversarial regressions, clean correction gate, preserved acquisition evidence, and corrected-candidate boundary.
- `docs/manifests/phase3b_fresh_review_rejection.md` — reviewed replacement-bundle identity, two-P1/three-P3 rejection, read-only hard-link feasibility result, and current governance boundary.
- `docs/manifests/phase3b_external_review_reconciliation.md` — later external-review reconciliation, confirmed retry/failure defect, rebutted Ruff allegation, and exact September 1 offline authorization.
- `docs/manifests/phase3b_offline_reliability_corrections.md` — exact corrected boundaries, final tested identity, boundary-safe clean gate, no-raw exclusions, and continuing rejection disposition.
- `docs/manifests/phase3b_sealed_storage_synthetic_implementation_authorization.md` — exact synthetic implementation, VHDX, activation, crash/recovery, cleanup, and exclusion boundary.
- `docs/manifests/phase3b_sealed_storage_synthetic_implementation_outcome.md` — fail-closed implementation result, executable namespace-rename blocker, focused gate evidence, exclusions, and future authority prerequisites.
- `docs/manifests/phase3b_protected_namespace_readiness_audit_authorization.md` — exact Stage A authorization, corrected frozen identities, query scope, and exclusions.
- `docs/manifests/phase3b_protected_namespace_readiness_audit_preflight_failure.md` — preserved zero-observation pre-host failure, root cause, and bounded token-preflight correction.
- `docs/manifests/phase3b_protected_namespace_readiness_audit_outcome.md` — consumed Stage A `NOT_READY` result, exact broad-principal blocker, evidence identities, and continuing prohibitions.
- `docs/manifests/phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md` — exact two-barrier R1A/R1/R2 scope for the installed SSD, proposed absent destination, fail-closed rules, and continuing R3 prohibition.
- `docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_execution_freeze.md` — exact implementation/hash/interpreter/invocation freeze and pre-consumed one-attempt boundary for R1A.
- `docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_outcome.md` — closed pre-storage failure, ordered-dictionary validation defect, exact token evidence, and continuing no-retry/R2/R3 boundaries.
- `docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_correction.md` — corrected implementation identity, exact regression and token-only verification, independent no-finding reviews, and replacement-not-authorized boundary.
- `docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_authorization.md` — fresh exact corrected R1A replacement authority, conditional post-R1B R2 authority, and continuing R3/mutation exclusions.
- `docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_execution_freeze.md` — exact source/authorization/interpreter/invocation freeze and pre-consumed one-shot boundary for the replacement.
- `docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_outcome.md` — closed replacement result, missing PnP location path, null identity barriers, unchanged-host evidence, and continuing R2/R3/no-retry boundary.
- `docs/manifests/phase3b_new_internal_ssd_provisioning_and_security_completion_authorization.md` — later controlling completion authority for repeated practical target checks, guarded provisioning/security, and post-provision verification of only the new internal Samsung SSD.
- `docs/manifests/phase3b_new_internal_ssd_practical_readiness_outcome.md` — exact Samsung identity, repeated provider reconciliation, collision checks, target-safety matrix, and `READY_TO_PROVISION_NEW` disposition.
- `docs/manifests/phase3b_new_internal_ssd_provisioning_replacement_outcome.md` — first elevated provisioning result, exact GPT/MSR partial state, immutable result identity, and guarded continuation requirement.
- `docs/manifests/phase3b_new_internal_ssd_provisioning_continuation_outcome.md` — second elevated result, completed data-volume and volume-root security state, provider-specific candidate-directory stop, and exact immutable evidence.
- `docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_execution_freeze.md` — reviewed exact filesystem-only completion hash, live Plan evidence, three-operation mutation boundary, and fresh-authorization requirement.
- `docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_authorization.md` — exact user-authorized hash, final Plan reconciliation, one-shot non-elevated scope, and no-retry rule.
- `docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_outcome.md` — completed three-operation ledger, exact destination/ACL/marker evidence, immutable runtime-result hash, verification, and continuing non-authoritative boundary.
- `docs/manifests/phase3b_r4_post_provision_readiness_audit_authorization.md` — exact current-token read-only R4 candidate, evidence scope, stop conditions, dispositions, and explicit R5/mutation/content exclusions.
- `docs/manifests/phase3b_r4_post_provision_readiness_audit_outcome.md` — R4 early stop on the unapproved 56-byte volume-root entry; all later gates unevaluated.
- `docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_authorization.md`, `..._execution_freeze.md`, and `..._outcome.md` — the one-shot remediation scope, its armed freeze at commit `7515dad…`, and its stop before controller attestation.
- `docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md` — the September 6, 2026 decision: content-hash evidence invariant, historical snapshot admission, storage track parked, tiered authority, Research Slice 1, backup.
- `docs/adr/0012-ir-r1-offline-windows-egress-boundary.md` — the exact independently approved IR-S1 Windows boundary design, preauthorization fake-backend rehearsal, future Tier 1 lifecycle, evidence contract, and non-authorization boundary.
- `docs/sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md` — the exact reviewed runtime trust boundary plus the approved IR-S1 design and offline-test limitations.
- `docs/manifests/ir_s1_first_broker_candidate_rejection.md` — the removed first broker draft's `EIGHT_P1 / FIVE_P2 / TWO_P3` rejection and required replacement architecture.
- `docs/manifests/ir_s1_replacement_full_candidate_1_rejection.md` — the distinct first nine-file replacement candidate's exact identities, `TWO_P1 / ONE_P2 / ZERO_P3` rejection, and unexecuted/no-authority-consumption boundary.
- `docs/manifests/ir_s1_replacement_full_candidate_2_rejection.md` — the distinct second nine-file replacement candidate's exact identities, `FIVE_P1 / ZERO_P2 / ZERO_P3` rejection, closed prior unexpected-evidence P2, never-execute disposition, and unexecuted/no-authority-consumption boundary.
- `docs/manifests/ir_s1_replacement_full_candidate_3_rejection.md` — the distinct third nine-file replacement candidate's exact identities, `ONE_P1 / ZERO_P2 / ZERO_P3` rejection, universal-deadline defect, reconciled prior findings, documented trust-base limitation, never-execute disposition, and unexecuted/no-authority-consumption boundary.
- `docs/manifests/ir_s1_replacement_full_candidate_4_rejection.md` — the distinct fourth nine-file replacement candidate's exact identities, `TWO_P1 / ZERO_P2 / ZERO_P3` rejection, completion-handoff deadline and evidence-capacity defects, reconciled contract/scenario evidence, documented trust-base limitation, never-execute disposition, and unexecuted/no-authority-consumption boundary.
- `docs/manifests/ir_s1_safe_rehearsal_boundary_design_independent_review.md` — exact three-artifact design review and `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` verdict.
- `docs/OPERATING_MODEL.md` — tier definitions and the consumption, rehearsal, diagnostics, record, review, instruction-size, and reply rules.
- `docs/manifests/research_slice_1_completion.md`, `research_slice_1_review_corrections.md`, and `research_slice_1_acceptance.md` — accepted stage evidence, two rejection/correction cycles, approved bundle identity, independent review, user acceptance, and post-acceptance boundary.
- `docs/history/` — verbatim prior `AGENTS.md` section 13 and the superseded September 5 handoff.
- `docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md` — completed documentation-only whole-project relocation design, dedicated-volume recommendation, root-transition model, migration classes, and separately authorized future gates.
- `docs/manifests/phase3b_vhdx_prototype_outcome.md` — exact synthetic prototype identity, partial result counts, cleanup state, and unproved host requirements.
- `docs/PHASE3B_FILESYSTEM_IMMUTABILITY_FEASIBILITY.md` — design-only Windows storage comparison, threat model, sealed-volume lifecycle, conditional fixed-VHDX recommendation, and separately approval-gated next steps.
- `docs/adr/0010-fixed-vhdx-ntfs-sealed-evidence-production-model.md` — sealed-evidence architecture selection, state model, and threat boundary; narrowed by ADR 0011 to an optional future layer.
- `docs/sources/YFINANCE_SOURCE_MAPPING_V1.md` — versioned provider-field mapping and limitations.
- `docs/contracts/README.md` — accepted contract registry.
- `docs/portfolio/README.md` — manual private portfolio-context policy.
- `docs/timeline/PROJECT_TIMELINE.md` — append-only history.
- `reports/MRIE_PROJECT_TIMELINE_2026-08-28.html` — historical visual snapshot through August 28; the Markdown timeline is newer.

## What the next task should do

1. Read `AGENTS.md`, `docs/PROJECT_MEMORY.md`, `docs/CURRENT_PHASE.md`, `docs/OPERATING_MODEL.md`, accepted IR-D1 v1.4, `docs/manifests/incremental_refresh_offline_implementation_completion.md`, ADR 0012, the runtime trust boundary, and all IR-S1 review and rejection records before acting. Read history only when a task needs it.
2. Confirm the state: Phases 0–2 and Checkpoint 3A accepted; Checkpoint 3B closed as "candidate rejected, evidence admitted"; Research Slice 1, IR-D1, and IR-I1 complete, accepted, immutable, and closed; accepted post-incident correction `221408989975315fcefbd1dd322815fe2e97340b` is the offline baseline; latest IR-R1 freeze candidate `8f4e892584f47f569c99388f04dbe5b2c94eb230` is independently rejected `ONE_P1 / ONE_P2 / ZERO_P3`; no active IR-R1 candidate, review approval JSON, user authority, or runtime authority exists. IR-S1 is active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY`; ADR 0012's exact design is independently approved; the first broker draft remains rejected and removed; Replacement Full Candidate 1 is rejected `TWO_P1 / ONE_P2 / ZERO_P3`; Replacement Full Candidate 2 is rejected `FIVE_P1 / ZERO_P2 / ZERO_P3`; Replacement Full Candidate 3 is rejected `ONE_P1 / ZERO_P2 / ZERO_P3`; Replacement Full Candidate 4 is rejected `TWO_P1 / ZERO_P2 / ZERO_P3`, unexecuted, not accepted, and must never be executed; correction is offline only; no accepted broker or real-host proof exists. The storage track is parked, and `C:\Projects\Market Rotation Intelligence Engine` remains the sole authority.
3. Preserve the first rejection and all five correction mappings in `docs/manifests/incremental_refresh_offline_implementation_review_corrections.md`; do not describe first-candidate positive evidence, corrected gate success, or partial independent reviews as final approval.
4. Preserve the accepted Research Slice 1 identities in `docs/manifests/research_slice_1_acceptance.md`. Do not rebuild, replace, or promote the single-vintage outputs. Policy `mrie.phase4_baseline.v1` remains byte-frozen at SHA-256 `6EC2D636…`; never loosen the 90% coverage thresholds or add `omit` entries.
5. Carry the ADR 0011 admission labels on every derived record and report. Make no `VERIFIED` point-in-time claim; live revision sensitivity remains untested and synthetic proof does not establish provider behavior.
6. Treat every former IR-R1 freeze/review identity, including candidate `8f4e892584f47f569c99388f04dbe5b2c94eb230`, and the rejected first broker draft `F910EF38BBB5F1CEB32E817A9F5ADDA49C233DDE16E64F02A59DD9773A4828AA` as retired or rejected. IR-S1 authorizes only the project-local offline replacement coordinator/broker, non-elevated fake-backend `REHEARSE_TOOL`, ephemeral synthetic-child Job Object lifecycle, focused synthetic tests, dedicated complete gate, and exact review evidence within [`CURRENT_PHASE.md`](CURRENT_PHASE.md). No real firewall/filter/BFE/service/profile/policy-store query or mutation, elevation, real gate or launcher activation inside a host boundary, live user/runtime authority, IR-R1 execution, `M:` access, network use, live raw/private inspection, other host-security change, consumed-acquisition rerun, or marker removal is authorized without a new controlling decision. Always invoke the project interpreter explicitly as `.\.venv\Scripts\python.exe`; a bare `python` on this machine resolves to another project's environment.
7. Preserve evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90`, corrected bundle SHA-256 `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E`, and [`manifests/incremental_refresh_offline_implementation_independent_review.md`](manifests/incremental_refresh_offline_implementation_independent_review.md). Do not alter or replace the reviewed bundle.
8. Preserve [`manifests/incremental_refresh_offline_implementation_acceptance.md`](manifests/incremental_refresh_offline_implementation_acceptance.md) and keep IR-I1 closed. Its acceptance cannot activate IR-R1.
9. Continue only Replacement Full Candidate 5 as offline IR-S1 implementation: resolve both P1 findings preserved in `manifests/ir_s1_replacement_full_candidate_4_rejection.md`; recheck the frozen deadline after every completion Job Object or retained-policy observation and immediately before every continuation or terminal decision; add a forced completion-handoff crossing proof; and derive and enforce worst-case evidence capacity for the full 10-second/50 ms lifecycle, all fixed artifacts, and encoded inventory bytes through sufficiently bounded storage or immutable batching/hash chaining. Prove fastest-schedule and overrun boundaries without relabeling the ordinary hang as a short fixture. Retain all earlier rejection history and Candidate 4's otherwise positive contract/scenario reconciliation. Form a new exact candidate and obtain fresh independent static exact-byte review before any synthetic execution. Candidate 4 must never be executed. Only a newly frozen, zero-finding static Candidate 5 may enter the permitted deterministic fake-backend `REHEARSE_TOOL` and dedicated complete-gate sequence; its resulting evidence still requires fresh independent exact-byte review. Environment repair remains unauthorized. Only a zero-finding reviewed offline result may support a later exact Tier 1 host-boundary authorization request. Do not inspect or activate the real boundary. A later real-firewall proof, post-proof bundle, fresh review, and explicit acceptance are still required to close IR-S1; closure would still not authorize an IR-R1 freeze or HTTP egress.
10. Preserve any EODHD or Massive / ETF Global reply the user supplies under `docs/sources/` in the Alpha Vantage record format; they gate source replacement and Checkpoint 3C, not IR-I1. Alpha Vantage remains `SOURCE_GATE_FAILED_STANDARD_TERMS`.

## User-facing response preference

- Include an America/New_York date/time stamp in every user-facing commentary and final reply.
- State the recommended model and reasoning effort for the current or next action, calibrated to its tier under `docs/OPERATING_MODEL.md`: standard effort for Tier 2/3 status, documentation, and governance recording; high effort for Tier 2/3 implementation and design; the highest available model capability and effort for any Tier 1 execution or final exact-byte review.

IR-I1 is complete, accepted, and closed. IR-S1 is active only for offline Replacement Full Candidate 5 implementation, fake-backend `REHEARSE_TOOL` after a zero-finding static review, the dedicated complete gate, and fresh exact-byte review under approved ADR 0012. The first broker draft, Replacement Full Candidates 1 through 4, and the latest IR-R1 non-authorizing freeze are rejected and withdrawn; Candidates 2 through 4 must never be executed; no active broker, IR-R1 approval, user authorization, or runtime authority exists. Do not inspect or activate a real operating-system boundary, restore or execute a rejected command, rerun the consumed acquisition, touch `M:`, use the network, read live raw/private data, rebuild accepted Research Slice 1 outputs, retrieve a second vintage, create live authority, or begin `IR-A1`, Checkpoint 3C, or Phases 6–11 without the separately required decisions recorded in `docs/CURRENT_PHASE.md` and the timeline.
