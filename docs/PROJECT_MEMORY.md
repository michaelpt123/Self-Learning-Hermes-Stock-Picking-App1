# MRIE Project Memory and New-Task Handoff

**Last updated:** August 28, 2026
**Purpose:** Current project-local continuity record for a new Codex task
**Canonical authority:** `AGENTS.md`, `docs/CURRENT_PHASE.md`, accepted manifests, and the append-only timeline take precedence if this summary ever conflicts with them

## Read this first

MRIE is the Market Rotation Intelligence Engine, an independent market-research and investment-intelligence project. Its only authorized root is:

`C:\Projects\Market Rotation Intelligence Engine`

Do not read, inspect, copy, import, execute, or depend on another local project. Do not use Scout, AIP, the user's other stock applications, or any shared database/environment. User-supplied artifacts may be used only when explicitly supplied for the current task.

MRIE is research and decision support. It must not connect to a brokerage, generate orders, execute trades, or operate autonomously.

## Current state

- Phase 0 — Governance Foundation: complete and accepted.
- Phase 1 — Reproducible Engineering Foundation: complete and accepted.
- Phase 2 — Data Requirements and Source Evaluation: complete, accepted, and closed.
- Phase 3 — Minimal Market-Data Pipeline: specified but **not authorized**.
- Phases 4–11: unauthorized.
- No implementation checkpoint is active.
- The only active authorization is delivery of the accepted vendor licensing questions to Alpha Vantage, EODHD, and Massive/ETF Global through official inquiry channels.
- Vendor inquiry authorization does not permit an account, trial, purchase, payment detail, credential, connection, API call, add-on, download, changed terms, source selection, or Phase 3 implementation.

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

## Accepted conditional source plan

No provider has been selected.

1. Resolve written automation, non-display use, permanent raw retention, backups, derived-output, cancellation, coverage, correction, and account-classification rights before access.
2. Compare Alpha Vantage with lower-cost EODHD under identical gates for core EOD data.
3. Require at least 400 valid U.S. sessions for the frozen 19-ETF core. This supports a roughly six-month study plus 200-session and 52-week warm-up.
4. Use ETF Global Constituents through Massive only if its point-in-time coverage and rights pass; purchase is deferred until its separately authorized Phase 3 breadth-input checkpoint.
5. Defer ETF Global Fund Flows until after the Demand Proxy baseline; classify it as `ESTIMATED_FLOW` under the published methodology unless direct contrary evidence is supplied.
6. Use FRED/ALFRED later for approved macro series with vintage and series-specific rights.
7. TradingView Plus remains a human visual companion. No TradingView data, export, scrape, webhook, alert, or credential may feed MRIE under current terms.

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

Delivery status is `READY_NOT_SENT`. No authorized sender email or authenticated outbound mail session was available. Ready-to-send ignored files are:

- `reports/vendor_inquiries/alpha_vantage_licensing_inquiry.eml`
- `reports/vendor_inquiries/eodhd_licensing_inquiry.eml`
- `reports/vendor_inquiries/massive_etf_global_licensing_inquiry.eml`

Do not mark an inquiry sent without actual transmission evidence. When sent, append a dated timeline/status record with recipient, sender approved by the user, subject, sent timestamp, exact-body hash, and outcome.

## Phase 3 plan — not authorized

- 3A: approved-source adapter foundation using synthetic fixtures unless live access is separately authorized.
- 3B: controlled acquisition for exactly 19 ETFs and at least 400 valid sessions.
- 3C: separately approved point-in-time historical constituents and constituent price inputs for breadth.
- 3D: canonical normalization, quality manifests, immutable snapshots, clean reproduction, and review.

Phase 3 may begin only after written provider rights are preserved, the user explicitly selects a named source and access terms, any account/trial/purchase/credential/download is separately approved, and the exact Phase 3 checkpoint is authorized in `docs/CURRENT_PHASE.md`.

Phase 3 does not calculate rotation, produce suggestions, generate reports, schedule work, or acquire ETF flow or macro data.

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

## Latest verification state

At Phase 2 acceptance:

- 150 tests passed;
- five tests skipped only for Windows privilege error 1314;
- statement coverage 94.53%;
- branch coverage 91.39%;
- doctor 31 `PASS`, 1 `INFO`, 0 `FAIL`;
- security and secret checks passed;
- `main` worktree clean;
- no Git remote; and
- no market data, Parquet dataset, API credential, provider connection, or unauthorized runtime capability.

## Key documents

- `AGENTS.md` — permanent project and safety rules.
- `docs/CURRENT_PHASE.md` — current authorization gate.
- `docs/manifests/phase2_acceptance.md` — accepted Phase 2 record.
- `docs/sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md` — accepted conditional source plan.
- `docs/sources/PHASE_2D_FREE_SOURCE_ASSESSMENT.md` — free-source analysis.
- `docs/sources/VENDOR_LICENSING_QUESTIONS.md` — exact inquiry bodies.
- `docs/sources/VENDOR_INQUIRY_STATUS.md` — recipient and delivery status.
- `docs/PHASE_3_SPECIFICATION.md` — accepted specification; implementation unauthorized.
- `docs/contracts/README.md` — accepted contract registry.
- `docs/timeline/PROJECT_TIMELINE.md` — append-only history.
- `reports/MRIE_PROJECT_TIMELINE_2026-08-28.html` — current visual timeline.

## What the next task should do

1. Read `AGENTS.md`, `docs/PROJECT_MEMORY.md`, and `docs/CURRENT_PHASE.md` before acting.
2. Confirm Phase 2 is accepted and only vendor inquiries are authorized.
3. Help the user send the three prepared inquiries from an explicitly chosen email account/session, or wait for the user to send them.
4. Preserve replies project-locally and evaluate each response against the accepted pass/fail rubric.
5. Present a source recommendation with exact rights, coverage, cost, and unresolved gaps.
6. Request separate explicit approval for a named source/access action and then for the exact Phase 3 checkpoint.

Do not begin Phase 3 merely because its specification is accepted.
