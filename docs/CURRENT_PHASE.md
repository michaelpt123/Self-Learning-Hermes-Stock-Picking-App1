# MRIE Current Operational Authorization

**Canonical phase:** Phase 2 — Data Requirements and Source Evaluation; complete and accepted
**Currently authorized checkpoint:** None; vendor licensing inquiries only are authorized as a non-implementation follow-up
**Status date:** August 28, 2026
**Implementation status:** Phases 1 and 2 are complete, accepted, and closed; no implementation checkpoint is active; Phase 3 remains unauthorized

## Authorization boundary

Checkpoint 1A — Repository, Python Environment, Dependency Lock, and Package Skeleton is complete and accepted at commit `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`.

Checkpoint 1B — Configuration, Containment, Logging, and Doctor is complete and accepted at implementation commit `467bfe841ff67b7959ae60129134b17d08640144` following independent approval of the correction bundle with SHA-256 `57774D2102DA99A86646A2C412C747C3D8E8FE6252E3684DA8B74E1789218F95`.

Checkpoint 1C — Warehouse Migration Foundation is complete and accepted at implementation commit `bb0c150f002ddf84e1d2fc7d64465fb357d75d32` following independent approval of the full tracked review bundle with SHA-256 `103BA5B4B2AEEEC61BA8B28A8E462C96D13F99052D600225310E2FA5BB83B75D`. The generated DuckDB remains ignored and untracked.

Checkpoint 1D — Reproduction and Phase Acceptance is complete and accepted. Implementation candidate `b88e21bab142f1483c02e5ba1c5b73255639cc14` passed clean canonical-environment reproduction, and final evidence commit `e2b98022d6a3d083846296266077d2834d59bb4a` was independently approved with zero blocking findings through the 68-file review bundle with SHA-256 `E94DBE0AE09D4B6F30E4622F72D0322FFE10E384FE941B0D07F18F8FEDE6E23E`.

The user explicitly accepted Phase 1 on August 25, 2026 after receiving the independent approval and acceptance recommendation. Phase 1 — Reproducible Engineering Foundation is complete, accepted, and closed. The acceptance evidence and non-blocking review notes are recorded in [`manifests/phase1_acceptance.md`](manifests/phase1_acceptance.md).

The user explicitly authorized Phase 2 on August 25, 2026 and selected end-of-day data as the initial cadence. The primary requested outputs are explainable evidence of sectors experiencing capital outflow or inflow, possible transitions between weakening and strengthening sectors, visibility into the monitored ticker universe, and later individual-company research candidates within emerging sectors.

On August 28, 2026, the user selected future daily end-of-day delivery plus a weekly summary, selected a Demand Proxy-first baseline using clearly labeled price, relative strength, volume, and breadth, requested explainable suggestions, and directed MRIE to add actual ETF-flow evidence only after an acceptable source is approved. Suggestions are governed research leads, not buy, sell, hold, sizing, entry, exit, target, or stop instructions. The user adopted a flexible, value-conscious planning budget rather than a fixed numeric cap; no expenditure or provider commitment was authorized.

The user later supplied a public Form 4 Conviction Watch chat for conceptual review. Phase 2 authorizes preserving its provenance, objective candidate variables, exclusions, and test hypotheses as a deferred Phase 9 experiment specification. This reference import does not authorize Form 4 acquisition, implementation, automation, scoring, alerts, reports, recommendations, or any change to the initial monitored universe.

Checkpoint 2A — End-of-Day Research Requirements and Evidence Contract is complete and accepted. The accepted completion candidate is commit `dbd00a5d38b24bd0e598d151b9969565a8925be5`; its completion and acceptance records are [`manifests/phase2a_completion.md`](manifests/phase2a_completion.md) and [`manifests/phase2a_acceptance.md`](manifests/phase2a_acceptance.md).

The user explicitly authorized Checkpoint 2B — Canonical Data Contracts and Quality Rules on August 28, 2026. Checkpoint 2B was limited to source-neutral instrument, price, distribution, volume, breadth, asset/flow, macro, and cross-asset contracts; point-in-time timestamp semantics; calendar and cutoff rules; missing, duplicate, stale, conflicting, and correction policies; provenance and quality-manifest specifications; and validation and acceptance-test definitions.

The user explicitly accepted Checkpoint 2B on August 28, 2026. The accepted completion candidate is commit `6b4e6596af154c5453805e9b748c366d4c9589df`; its completion and acceptance records are [`manifests/phase2b_completion.md`](manifests/phase2b_completion.md) and [`manifests/phase2b_acceptance.md`](manifests/phase2b_acceptance.md). Version `mrie.contracts.v1` and quality rules `mrie.quality.v1` are accepted and immutable.

The user explicitly authorized Checkpoint 2C — Source and Licensing Evaluation on August 28, 2026. It may compare publicly documented provider coverage, historical depth, point-in-time quality, licensing, cost, and reproducibility; identify free, low-cost, and premium alternatives; determine whether direct ETF flow or assets-under-management history is available on acceptable terms; identify evidence gaps; and document TradingView's human-visual-companion boundary. Evaluation is read-only and documentation-only.

The user explicitly accepted Checkpoint 2C — Source and Licensing Evaluation on August 28, 2026. The accepted completion candidate is commit `6f4d24efa073452b024574e6b6c6b9342d7a18af`; its completion and acceptance records are [`manifests/phase2c_completion.md`](manifests/phase2c_completion.md) and [`manifests/phase2c_acceptance.md`](manifests/phase2c_acceptance.md). The accepted evaluation recommends conditional validation of Alpha Vantage premium for core EOD data, ETF Global Constituents through Massive for point-in-time breadth, ETF Global Fund Flows through Massive as a later Estimated Flow source, and FRED/ALFRED for later macro vintages. The recommendation is not a source selection.

The user separately authorized Checkpoint 2D — Consolidated Source Plan and Phase 3 Specification on August 28, 2026. It may consolidate the source plan, assess free-source alternatives, prepare vendor licensing questions, map prospective fields to the accepted contracts, and define the smallest Phase 3 scope and acceptance tests. It remains documentation and decision-preparation work only.

The Checkpoint 2D completion candidate is recorded in [`sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md`](sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md), [`sources/PHASE_2D_FREE_SOURCE_ASSESSMENT.md`](sources/PHASE_2D_FREE_SOURCE_ASSESSMENT.md), [`sources/VENDOR_LICENSING_QUESTIONS.md`](sources/VENDOR_LICENSING_QUESTIONS.md), [`PHASE_3_SPECIFICATION.md`](PHASE_3_SPECIFICATION.md), ADR 0007, and [`manifests/phase2d_completion.md`](manifests/phase2d_completion.md). It is a conditional plan and does not select a source.

The user explicitly accepted Checkpoint 2D and Phase 2 on August 28, 2026. The accepted Checkpoint 2D completion candidate is commit `4819c78e0edbaaa4e80943e48f8856270d908cfc`. Checkpoints 2A, 2B, 2C, and 2D are complete and accepted; Phase 2 is complete, accepted, and closed. Acceptance records are [`manifests/phase2d_acceptance.md`](manifests/phase2d_acceptance.md) and [`manifests/phase2_acceptance.md`](manifests/phase2_acceptance.md).

The user separately authorized vendor licensing inquiries only using the accepted questions for Alpha Vantage, EODHD, and Massive/ETF Global. Official public addresses and delivery state are recorded in [`sources/VENDOR_INQUIRY_STATUS.md`](sources/VENDOR_INQUIRY_STATUS.md). Inquiry authorization permits transmitting the exact questions and preserving replies; it is not source or access approval.

No provider or source is selected. No purchase, account, trial, credential, connection, API call, add-on, download, or changed terms are authorized. Dependency changes, Migration 2, market-data acquisition, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, and trade execution remain unauthorized. Phase 3 and Phases 4–11 remain unauthorized.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Phase 2 is governed by [`PHASE_2_EXECUTION_PLAN.md`](PHASE_2_EXECUTION_PLAN.md), the accepted Checkpoint 2A baseline in [`PHASE_2_REQUIREMENTS.md`](PHASE_2_REQUIREMENTS.md), the accepted Checkpoint 2B registry in [`contracts/README.md`](contracts/README.md), the accepted Checkpoint 2C evaluation in [`sources/PHASE_2C_SOURCE_EVALUATION.md`](sources/PHASE_2C_SOURCE_EVALUATION.md), and the accepted conditional plan in [`sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md`](sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md). The next decision gate follows written provider replies. Selecting a source, creating an account, starting a trial, purchasing or connecting a source, supplying credentials, downloading data, accepting changed terms, beginning Phase 3, or beginning any later phase requires a separate explicit user decision and an update to this file plus an append-only timeline entry.
