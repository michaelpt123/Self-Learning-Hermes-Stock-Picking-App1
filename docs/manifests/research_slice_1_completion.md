# MRIE Research Slice 1 Completion Candidate

**Checkpoint:** Research Slice 1 — evidence verification, Checkpoint 3D-minimal silver normalization, Phase 4 price/volume-only deterministic baseline, and Phase 5 Markdown transition report ([`ADR 0011`](../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) Decision 6)
**Authorization date:** September 6, 2026 (ADR 0011, commit `ef48039`)
**Completion-candidate date:** September 6, 2026 (America/New_York)
**Implementation commits on `main`:** `954bea7` (stage 1), `7d92c9b` (Phase 4 pre-registration), `e4a1f98` (stage 2), `d5bf664` (original stage 3), `2d1b580` (original stage 4), `d7d6212` (first independent-review corrections), `97a7337` (record-level provenance correction); record commits `5c2918e`, `313712e`, `d8d7b86`, `2a138e7`, `5f9b1ba`
**Status:** `COMPLETE / ACCEPTED / CLOSED` — the original candidate was rejected for three P2 and two P3 findings; the first corrected candidate was rejected for one P2 record-level provenance omission. All six findings are corrected under the unchanged frozen policy. A fresh independent review of the second corrected bundle found no P1, P2, or P3 issue and returned `APPROVE`; the user explicitly accepted it on September 6, 2026. Nothing in this record is a `VERIFIED` research claim.

## Authorized scope and what was delivered

| Stage | Authorized (ADR 0011 6a–6d; `CURRENT_PHASE.md` items 1–4) | Delivered | Commit |
| --- | --- | --- | --- |
| 1 | `mrie evidence verify` re-hashing all 62 raw files, recomputing the aggregate, comparing to `E7D60135…` and `4CD1702F…`, reporting `nlink != 1` as `WARN`; doctor `raw.inventory` | `src/mrie/sources/verification.py`; CLI `evidence verify [--json]`; 36th doctor check; result on the authorized root `PASS` (62 files, 918,622 bytes, aggregate `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`, all link counts one) | `954bea7` |
| pre-registration | Phase 4 parameters frozen as `mrie.phase4_baseline.v1` before any research data is examined | `docs/PHASE_4_SPECIFICATION.md`; `config/research/phase4_baseline.v1.yaml` SHA-256 `6EC2D636F8F7829F31711D21E6A6A2A0B9D03F3C84813046D2410C16483665C8`; the build refuses byte drift | `7d92c9b` |
| 2 | public offline `parse_yahoo_chart_v8`; silver `mrie.observation.v1` Parquet with quality, run, and parallel silver snapshot manifests bound to `parent_snapshot_id`; conservative availability rule; deterministic identities; `mrie.silver.yfinance.v1`; labels carried; doctor amended; checkpoint string renamed; no Migration 2, no 3C, no network | `src/mrie/silver/*`; CLI `silver build`/`silver verify`; silver snapshot `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` (45,729 records; partition SHA-256 `C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222`; manifest SHA-256 `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`; quality `WARN`; built once from clean `e4a1f98`) | `e4a1f98` |
| 3 | return, relative strength versus `SPY`, volume participation per lookback with explicit metadata; per-session ranks; leadership states with hysteresis and persistence; episodes and handoffs per Blueprint §11–14; breadth and flow fixed `DATA_INSUFFICIENT` with tested abstention; CLI `mrie gold build` | `src/mrie/gold/*`; CLI `gold build`/`gold verify`; second corrected gold run `gold-exp-phase4-baseline-v1-20260907t005504z` (400 sessions, 280 evaluable, 21 episodes, 30 handoffs; manifest SHA-256 `8A00294AF9F0131E8A13CA726D52CA7D4902E95B9A4767D851508F929BF6C7AD`; every one of 86,051 records carries the exact admission, claim, and availability metadata; built once from clean corrective implementation `97a7337`) | `97a7337` |
| 4 | `reports/<run_id>/rotation_report.md` with the mandatory header, separated Demand Proxy tables, leadership table, transition ledger with durations and `SPY`-relative performance, explicit `DATA_INSUFFICIENT` breadth and flow sections, run manifest, and SHA-256; CLI `mrie report rotation --gold-run <id>`; on demand, never scheduled | `src/mrie/report/rotation.py`; CLI `report rotation`; second corrected report run `report-rotation-20260907t005617z` (`rotation_report.md` 18,032 bytes, SHA-256 `495F37D6028EBE30FCAFD58C60D4A5B1599312CEF552F034550BA00A58DA132B`; `manifest.json` SHA-256 `CDBA64755468FAD6478C219AAB23D5F90D617A32F0A7D1CD02D52CC8BCD1DF9`; as-of session `2026-08-28`; built once from clean `97a7337`) | `97a7337` |

Also completed under ADR 0011 Decisions 7 and 8 before stage 1: the gate repair on `main`, the archive of the storage tooling, and the one Tier 1 evidence backup to `M:` (`docs/manifests/backup_m_evidence_copy_outcome.md`, authority consumed).

## Evidence chain

| Layer | Identity | Content identity | Bound to |
| --- | --- | --- | --- |
| Raw snapshot (admitted, ADR 0011 Decision 2) | `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` | manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`; 62 files / 918,622 bytes / aggregate `E7D60135…` | acquisition run `c3b-20260828-20260831t023624z-8bcd4e003943`, code `8bcd4e00…` |
| Silver snapshot | `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` | partition `C04C4FF6…` (2,425,116 bytes, 45,729 records); manifest `0BB08F58…` | `parent_snapshot_id` = raw id; `parent_snapshot_manifest_sha256` = `4CD1702F…`; code `e4a1f98` |
| Gold run | `gold-exp-phase4-baseline-v1-20260907t005504z` | measures `F1247E0F…`, ranks `B9EF812E…`, states `1EB3CC65…`, episodes `93944E93…`, handoffs `BA402FAD…`; manifest `8A00294A…` | silver id + manifest hash; policy `mrie.phase4_baseline.v1` SHA-256 `6EC2D636…`; code `97a7337`; 86,051/86,051 records passed exact metadata audit |
| Report run | `report-rotation-20260907t005617z` | report `495F37D6…` (18,032 bytes); manifest `CDBA6475…` | second corrected gold id + manifest hash, silver, raw, policy, code `97a7337` |

Every derived record carries the seven admission labels (`UNSEALED_HISTORICAL_EVIDENCE`, `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `REVISION_UNKNOWN`, `LICENSING_UNKNOWN`, `CAPITAL_GAINS_DATA_INSUFFICIENT`, `PUBLICATION_NOT_PROVEN_LINEARIZABLE`), `availability_basis REVISED_HISTORY_SIMULATION`, and claim label `INFERRED`. The silver, gold, and report directories are Git-ignored; each is regenerable from the frozen inputs (silver and gold byte-identically apart from run-time fields in manifests; the report body byte-identically).

## Gate history

| Stage | Commit | Tests | Skips | Statement | Branch | Combined | Tracked files |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `954bea7` | 743 | 8 | 94.68% | 90.40% | 93.67% | 241 |
| 2 | `e4a1f98` | 763 | 8 | 94.84% | 90.57% | 93.86% | 250 |
| 3 | `d5bf664` | 775 | 8 | 94.99% | 90.47% | 93.97% | 259 |
| 4 | `2d1b580` | 779 | 8 | 94.93% | 90.37% | 93.91% | 262 |
| independent-review correction | `d7d6212` | 782 | 8 | 94.94% | 90.40% | 93.92% | 263 |
| record-level provenance correction | `97a7337` | 782 | 8 | 94.98% | 90.45% | 93.96% | 264 |

Every gate ran `scripts/check.ps1` under PowerShell 7 (Ruff check and format, strict mypy over `src` and `tests`, pytest with the 90% statement and branch thresholds, module and console `mrie doctor` 35 `PASS` / 0 `WARN` / 0 `FAIL` / 1 `INFO`, `scripts/security_check.ps1` with a clear Git-history signature scan). The eight skips are the documented Windows symbolic-link privilege cases (`WinError 1314`) and the installed exact `exchange-calendars`. No threshold was loosened and no `omit` entry exists.

## Acceptance criteria as changed by ADR 0011 (review brief)

ADR 0011 replaced the sealed-storage and one-shot-authority criteria with the following. The reviewer is asked to verify each against the bundle and the commands below, not against prior checkpoints' criteria.

1. **Evidence invariant.** Raw evidence is admitted by content hash; `mrie evidence verify` and doctor `raw.inventory` re-hash it and report `nlink != 1` as `WARN` (not raise); the fail-closed governed reads are unchanged and are what silver normalization uses.
2. **No prohibited action.** No network or source request; no `M:` access beyond the consumed backup; no raw-evidence, marker, or warehouse mutation; no Migration 2; no Checkpoint 3C; no read of `data/private` by research code. Verify by inspecting the implementation range `954bea7..97a7337` and the timeline through the second corrected closure.
3. **Pre-registration before computation.** Commit `7d92c9b` (policy) precedes `e4a1f98`, `d5bf664`, `2d1b580`, `d7d6212`, and `97a7337`; the YAML SHA-256 in `src/mrie/gold/policy.py` equals the file; `tests/test_gold.py::test_real_policy_loads_and_matches_its_registered_identity` and `test_policy_refuses_drift_and_changed_binding_values` pass; the gold manifest records the same policy hash.
4. **Silver contract.** Records are `mrie.observation.v1` with six always-present measures per session, sparse adjustment inputs, no capital-gains measure, `event_time` at the official XNYS close, `availability_time := retrieval_time`, deterministic identities, all labels, `transformation_version mrie.silver.yfinance.v1`; the silver manifest binds `parent_snapshot_id` and the parent manifest hash; publication is create-once with the snapshot manifest last.
5. **Baseline determinism and temporal integrity.** `tests/test_gold.py` proves two runs yield identical artifact hashes and that perturbing every bar after session T leaves every measure, rank, and state at or before T unchanged; the state machine tests cover entry, reset, hysteresis, exit, re-entry, gap reset, co-leadership, and handoffs. Corrective tests additionally require ranking abstention when a sector or `SPY` has unusable required-window volume, clear abandoned first-observed metadata across an emerging-state gap, reconcile episode duration/coverage/state sequences through gaps and exit confirmation, count handoff overlap only when both states are `LEADING` or `CO_LEADING`, and assert the exact admission-label set, `INFERRED` claim, and revised-history availability basis on every persisted record type including a non-empty handoff.
6. **Abstention.** Breadth, Observed Flow, and Estimated Flow are `DATA_INSUFFICIENT` and never zero or neutral; warm-up is `NOT_EVALUATED`; regime and narrative are `NOT_EVALUATED`.
7. **Report obligations.** The mandatory header fields, the five Phase 2 sections, the research-lead fields of Phase 2 §4.1, the transition ledger, the explicit limitations, and the "not a trade recommendation" statement are present; the body is deterministic for the gold run; the manifest records the report SHA-256.
8. **Claim ceiling.** No `VERIFIED` point-in-time claim anywhere; every derived record and the report carry `INFERRED` at most, the admission labels, and the revised-history basis.
9. **Gates.** Each stage's full gate passed as tabled above; doctor admits `.parquet` files only when a silver or gold manifest lists them and their bytes re-hash equal.

## Reproduction commands (run from the authorized root, no network)

```powershell
.\.venv\Scripts\python.exe -m mrie evidence verify
.\.venv\Scripts\python.exe -m mrie silver verify --snapshot silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943
.\.venv\Scripts\python.exe -m mrie gold verify --run gold-exp-phase4-baseline-v1-20260907t005504z
.\.venv\Scripts\python.exe -m mrie report rotation --gold-run gold-exp-phase4-baseline-v1-20260907t005504z   # new run directory; its rotation_report.md must hash to 495F37D6…
.\scripts\check.ps1   # PowerShell 7 only; run from a shell that does not force terminal color
```

Rebuilding silver or gold into a new directory reproduces the same partition or artifact hashes apart from run-time fields in the manifests (`mrie silver build` and `mrie gold build` refuse an existing directory; a rebuild needs a new directory name only through a new run time).

## Known limitations carried forward

- Single revised-history vintage: `availability_time` equals the single retrieval instant `2026-08-31T02:39:26Z`; every state is a revised-history simulation; revision sensitivity is untested; ADR 0008 control 9 cannot be exercised until a second governed vintage exists.
- Provider licensing remains `UNKNOWN` under ADR 0008; outputs are project-local research and are never redistributed.
- The raw snapshot is `UNSEALED_HISTORICAL_EVIDENCE` and `PUBLICATION_NOT_PROVEN_LINEARIZABLE`; the residual same-SID hard-link window is accepted `BELIEVED` / `NOT_VERIFIED` (ADR 0011 Decision 1).
- Breadth and flow evidence are absent by design; price and volume are Demand Proxies and do not measure dollar flow.
- Capital gains are preserved only in the raw payloads (`CAPITAL_GAINS_DATA_INSUFFICIENT`).
- The frozen policy was not changed after any result existed (commit order and the policy hash prove it). The initial report was generated before review; the corrected report was generated only after the review findings were fixed and the implementation was committed cleanly.

## Not authorized by this record

A second vintage or incremental retrieval; Checkpoint 3C; Migration 2 or DuckDB loading of silver; the Rotation Score (Phase 6) or later phases; scheduling or delivery; any `M:` action; any network access; any change to policy v1 (a change creates v2 and a new experiment); re-entry of the parked storage track.

## Review bundle

The original bundle `research_slice_1_final_review_bundle_684958e.zip` (SHA-256 `9076B4BF…`) and first corrected bundle `research_slice_1_corrected_final_review_bundle_2a138e7.zip` (SHA-256 `17E4A98E…`) were independently rejected as recorded in [`research_slice_1_review_corrections.md`](research_slice_1_review_corrections.md). Second corrected bundle `research_slice_1_second_corrected_final_review_bundle_5f9b1ba.zip` (under the Git-ignored `reports/review/`) was produced with `git archive --format=zip HEAD` from closure commit `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`: 314 entries representing 264 tracked files plus 50 directories, 1,413,282 bytes, SHA-256 `6DC366222399835965C382E6122B61891D183076A47AE03FDDA7BECCAC8C9000`. Its 264 file-entry paths reconcile exactly to the commit's tracked tree. Silver, gold, and report outputs remain Git-ignored and are verified through the identities above and the exact commands.

## Acceptance

Fresh independent review of the second corrected candidate returned `APPROVE` with no P1, P2, or P3 findings. The user explicitly accepted the independently approved candidate on September 6, 2026. Research Slice 1 is complete, accepted, and closed; exact acceptance evidence is in [`research_slice_1_acceptance.md`](research_slice_1_acceptance.md). The next decisions, named in `docs/PROJECT_MEMORY.md`, are the incremental-refresh design checkpoint (the only path to a second vintage and to promoting conclusions), Checkpoint 3C, and whether the parked storage track is re-entered or closed.
