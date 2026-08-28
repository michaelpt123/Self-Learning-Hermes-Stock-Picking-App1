# MRIE Current Operational Authorization

**Canonical phase:** Phase 2 — Data Requirements and Source Evaluation
**Currently authorized checkpoint:** Checkpoint 2B — Canonical Data Contracts and Quality Rules; completion candidate awaiting acceptance
**Status date:** August 28, 2026
**Implementation status:** Phase 1 and Checkpoint 2A are complete and accepted; Checkpoint 2B documentation is complete and awaiting explicit user acceptance; no subsequent checkpoint is active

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

The user explicitly authorized Checkpoint 2B — Canonical Data Contracts and Quality Rules on August 28, 2026. Checkpoint 2B is limited to source-neutral instrument, price, distribution, volume, breadth, asset/flow, macro, and cross-asset contracts; point-in-time timestamp semantics; calendar and cutoff rules; missing, duplicate, stale, conflicting, and correction policies; provenance and quality-manifest specifications; and validation and acceptance-test definitions.

The Checkpoint 2B completion candidate is recorded in [`contracts/v1/CANONICAL_DATA_CONTRACTS.md`](contracts/v1/CANONICAL_DATA_CONTRACTS.md), [`contracts/v1/DATA_QUALITY_RULES.md`](contracts/v1/DATA_QUALITY_RULES.md), the machine-readable specifications under [`contracts/v1/schemas`](contracts/v1/schemas), ADR 0005, and [`manifests/phase2b_completion.md`](manifests/phase2b_completion.md). Checkpoint 2B remains unaccepted until explicit user acceptance.

Phase 2 may later define source-neutral data contracts and compare publicly documented provider coverage, licensing, cost, history, and reproducibility. Checkpoint 2C source evaluation remains deferred until the user is ready. The user has not authorized any data-source purchase, connection, add-on, credential, trial, download, or implementation.

No provider or source is selected. Dependency changes, migration 2, market-data acquisition, source adapters, external APIs, immutable Parquet dataset creation, market features, rotation calculations, scores, models, dashboards, alerts, scheduled tasks, brokerage connections, and trade execution remain unauthorized. Phases 3–11 remain unauthorized.

This file governs current operational authorization. [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) continues to govern architecture. [`timeline/PROJECT_TIMELINE.md`](timeline/PROJECT_TIMELINE.md) remains the append-only historical record.

Phase 2 is governed by [`PHASE_2_EXECUTION_PLAN.md`](PHASE_2_EXECUTION_PLAN.md) and the accepted Checkpoint 2A baseline in [`PHASE_2_REQUIREMENTS.md`](PHASE_2_REQUIREMENTS.md). The next decision gate is explicit Checkpoint 2B acceptance. Checkpoint 2C remains deferred until the user is ready and is not authorized by Checkpoint 2B. Beginning Checkpoint 2C, Phase 3, or any later phase requires a separate explicit user decision and an update to this file plus an append-only timeline entry.
