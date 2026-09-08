# Market Rotation Intelligence Engine (MRIE) — Agent Instructions

## 1. Project identity

- **Project name:** Market Rotation Intelligence Engine
- **Abbreviation:** MRIE
- **Authorized project root:** `C:\Projects\Market Rotation Intelligence Engine`
- **Purpose:** Build an independent, explainable market-research and investment-intelligence system for detecting sector rotation, capital migration, emerging and weakening leadership, market regimes, cross-asset confirmation, and research candidates within emerging sectors.
- **Product boundary:** MRIE is a research and decision-support platform. It must not connect to a brokerage, execute trades, or contain autonomous trading functionality.
- **Governing architecture:** [`docs/ARCHITECTURE_BLUEPRINT.md`](docs/ARCHITECTURE_BLUEPRINT.md), Architecture Blueprint v1.1, is the approved governing architecture. It supersedes every provisional MRIE architecture draft and Architecture Blueprint v1.0, including v1.0's prior phase numbering.
- **Current operational authorization:** [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md) governs the active phase and checkpoint without changing the canonical architecture.

## 2. Hard isolation boundary

MRIE is a completely independent project. It is not part of Scout, Acquisition Intelligence Platform (AIP), core AIP files, `us stock data app`, `database`, any real-estate project, or any other Codex project or repository.

All MRIE work must remain under the authorized project root. Agents working on MRIE must not read, inspect, search, edit, copy, import, execute, or reference by filesystem path any file outside that root. A user-provided attachment may be read only when the user explicitly supplies it for the current task. That exception permits reading the supplied attachment; it does not make any other external file or project available. Do not inspect sibling project folders or the parent `C:\Projects` directory.

Do not create or use:

- shared databases, data directories, or caches;
- shared Python virtual environments or package installations;
- Git submodules, symlinks, or junctions to other projects;
- path-based dependencies on other projects;
- shared configuration, secrets, logs, reports, models, or scheduled tasks;
- imports from another local project; or
- copied code or data from another local project.

Code from another local project may not be copied into MRIE. Another project's database, configuration, environment, model, data cache, scheduled task, log, or secret may not be imported or reused. Another project's files may not become MRIE runtime dependencies. Legacy systems may be studied conceptually only when the user supplies an approved artifact for that purpose; useful concepts must be independently reimplemented inside MRIE.

If information from another project appears useful but has not been explicitly supplied for conceptual review, stop and tell the user. Do not access it. MRIE must never acquire a technical dependency on another project.

Every future MRIE resource—including its repository, virtual environment, source code, database, data storage, configuration, secrets handling, logs, reports, models, tests, documentation, and scheduled tasks—must be project-local and independently managed.

## 3. Mission and research scope

The primary research question is:

> Where is investment capital beginning to move before sector leadership becomes obvious?

The initial sector universe is:

| Symbol | Sector |
| --- | --- |
| XLK | Technology |
| XLF | Financials |
| XLI | Industrials |
| XLE | Energy |
| XLV | Health Care |
| XLY | Consumer Discretionary |
| XLP | Consumer Staples |
| XLU | Utilities |
| XLB | Materials |
| XLRE | Real Estate |
| XLC | Communication Services |

The initial cross-asset universe is `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

Long-term research may include sector fund flows, prices, relative strength, volume, breadth, options activity, institutional positioning, rates and the yield curve, inflation, the dollar, commodities, gold and miners, credit spreads, volatility, earnings revisions, fundamentals, SEC-reported corporate insider transactions as narrowly governed below, management execution, financial news, narrative change, and market regime.

## 4. Permanent political and government data policy

### Excluded political-trading data

The following are excluded from MRIE unless the user changes the project charter through a future versioned governance decision:

- Congressional stock-trading disclosures;
- Congressional trade leaderboards, mirroring, or scoring;
- personal trading by presidents, vice presidents, cabinet officials, members of Congress, political candidates, political families, or other political figures;
- person-specific political trading strategies;
- any “Trump trade” module or an equivalent module centered on another political individual;
- political-family transaction tracking; and
- third-party political-trade feeds as model or scoring inputs.

### Lobbying disclosures

Lobbying disclosures are excluded from production scoring, the Capital Engine, the initial Rotation Score, and initial machine-learning models. Lobbying data may be reconsidered only through a separate, pre-registered future experiment. The experiment must demonstrate stable incremental out-of-sample value beyond price, Observed Flow, Estimated Flow, volume, breadth, macroeconomic variables, and fundamentals. Lobbying remains excluded until such an experiment passes.

### SEC-reported corporate insider transactions

“SEC-reported corporate insider transactions” means governed analysis of Forms 3, 4, and 5, with particular attention to discretionary Form 4 open-market purchases. These transactions are not political-trading data, are not part of the initial Capital Engine, and may be considered only as an optional later Company Engine input.

Any such analysis must:

- distinguish discretionary purchases from grants, awards, option exercises, gifts, tax-withholding sales, indirect holdings, predetermined plans, and administrative transactions;
- use point-in-time SEC filing availability; and
- be separately tested before entering a score.

### Federal contract awards

Official federal contract-award data may be considered later only as an optional Company Engine input. It is not a core Capital Engine input and is not direct evidence of sector fund flow. Any future module must distinguish obligated amount from maximum contract ceiling; original award from later modification; new award from recompete or extension; public parent from subsidiary, joint venture, or unrelated similarly named entity; material from immaterial award relative to company revenue and backlog; and publicly available date from contract effective date.

### Government policy events

MRIE may analyze economically relevant government actions—such as tariffs, sanctions, export controls, defense and infrastructure appropriations, energy policy, healthcare reimbursement changes, tax policy, regulation, government spending, and procurement priorities—in an administration-neutral form. A feature must describe the economic event and affected sectors or industries; it must not become a personality-based political score.

## 5. Flow-evidence taxonomy

- **Observed Flow:** Directly reported creations, redemptions, subscriptions, withdrawals, obligations, or other directly sourced capital-flow observations.
- **Estimated Flow:** A documented calculation intended to estimate capital movement, such as change in assets adjusted for market performance.
- **Demand Proxy:** Price, relative strength, volume, breadth, options activity, or other market behavior that may suggest demand but does not directly measure dollar flow.

Observed Flow, Estimated Flow, and Demand Proxy must remain separate in storage, calculations, reports, and dashboards. Price movement must never be labeled “institutional flow” without direct supporting data. MRIE must not claim that dollars leaving one sector are literally the same dollars entering another unless evidence supports that claim. Normal transition reporting should describe contemporaneous outflow, inflow, timing overlap, scope, and confidence.

## 6. Explainability and traceability

- Every signal, feature, score, probability, classification, and report must be traceable to its source observations and transformation code.
- Preserve enough metadata to reproduce a result: source, instrument, field definition, units, event time, availability time, retrieval time, transformation version, and run identifier.
- Clearly separate observed facts, derived measures, model estimates, and analyst interpretations.
- Document assumptions, thresholds, missing-data policy, universe definitions, and known limitations.
- A high score is a research lead, not an automatic recommendation to buy or sell a security.
- Apply the research claim labels defined in Architecture Blueprint v1.1: `VERIFIED`, `BELIEVED`, `INFERRED`, `NOT_VERIFIED`, and `DATA_INSUFFICIENT`.

## 7. Point-in-time data integrity

Historical research must reflect only information available at the simulated decision timestamp.

Required rules:

1. Track both the time an event economically occurred and the time the information became available to the system.
2. Use release vintages for revised macroeconomic, fundamental, estimate, and classification data where revisions can affect history.
3. Never backfill a historical feature with a later revision unless the experiment is explicitly labeled as revised-data analysis and is not presented as a point-in-time backtest.
4. Preserve raw source data immutably. Corrections belong in versioned derived layers, not silent raw-data rewrites.
5. Record price-adjustment conventions, corporate actions, distributions, ticker changes, trading calendars, time zones, and cutoff times.
6. Define how late, missing, duplicated, stale, and conflicting observations are handled. Do not silently impute or discard them.
7. Use point-in-time universe membership where membership can change. Avoid survivorship bias.
8. Fit scalers, encoders, thresholds, feature selection, and models using training data only.
9. Compute rolling features using observations at or before the feature timestamp; targets must begin strictly after it.
10. Keep source data, curated data, features, labels, predictions, and evaluation outputs logically separated and versioned.
11. Validate schema, uniqueness, ranges, chronology, completeness, and cross-field consistency at ingestion and transformation boundaries.
12. Make datasets and research runs reproducible from versioned code, configuration, data snapshots or manifests, and deterministic seeds where applicable.

## 8. Machine-learning governance

- Begin with transparent deterministic indicators and baseline statistical models. Do not start with complex machine learning.
- Establish simple, auditable baselines before evaluating logistic regression, gradient boosting, XGBoost or an equivalent, market-regime classification, or transition-probability models.
- Use strict chronological walk-forward testing. Random train/test splits are not acceptable for time-series performance claims.
- Prevent look-ahead bias, target leakage, survivorship bias, and revision leakage by design and by automated tests.
- Predefine targets, horizons, rebalance timing, transaction assumptions, and evaluation metrics before judging a model.
- Evaluate the future relative-outperformance horizons of 5, 10, 20, and 60 trading days separately.
- Compare every model with naive and deterministic baselines. Report stability by time period and regime, not only aggregate performance.
- Treat thresholds and hyperparameters as learned choices that must be selected without access to final holdout periods.
- Favor calibrated probabilities, feature attribution, monotonic or otherwise defensible behavior where appropriate, and documented failure modes.
- Version features, labels, datasets, configurations, artifacts, and evaluation reports. A model must not be promoted without reproducible evidence.
- Do not equate backtest performance with live performance or investment suitability.

## 9. Language-model role

Language models must not be used simply to guess future security prices. Their intended role is to extract structured, timestamped, testable variables from financial text such as earnings calls, company guidance, Federal Reserve commentary, economic reports, analyst commentary, and financial news.

Potential narrative variables include AI capital spending, consumer strength or weakness, credit deterioration, interest-rate expectations, defense spending, energy supply, housing activity, healthcare utilization, industrial demand, and liquidity conditions.

For every language-model-derived feature:

- retain source-document identity and provenance;
- retain publication and system-availability timestamps;
- retain the extraction prompt, model/version identifier, schema version, and run metadata;
- require structured output validation and explicit handling of uncertainty or abstention;
- prevent documents published after the simulated decision time from entering historical features;
- test historical usefulness out of sample; and
- keep source text, extracted facts, and downstream numerical features distinguishable.

Human review is required before language-derived information is treated as a consequential research conclusion.

## 10. Long-term analytical architecture

MRIE may eventually contain three independently evaluable analytical engines:

1. **Capital Engine:** Where is money moving?
2. **Company Engine:** Which companies within emerging sectors show improving fundamentals, attractive valuations, volume confirmation, management execution, and—only if separately validated—SEC-reported corporate insider transactions or official federal contract-award evidence?
3. **Management Engine:** Which companies have exceptional executives who are executing successfully?

Combined conclusions must preserve the component scores, evidence, and disagreements. Agreement among engines may identify stronger research candidates but is never an execution instruction.

## 11. Approved Phase 1 technology decisions

Architecture Blueprint v1.1 approves the following choices for Phase 1 implementation, subject to the checkpoint authorization in `docs/CURRENT_PHASE.md`: Python 3.12; the dedicated `C:\Projects\Market Rotation Intelligence Engine\.venv`; `pyproject.toml`; an exact pinned dependency lockfile; DuckDB at `data\warehouse\mrie.duckdb`; immutable partitioned Parquet raw/bronze, silver/normalized, and gold/feature layers; pandas and NumPy initially; PyArrow; Pydantic Settings with `MRIE_`-prefixed environment variables; PyYAML; Typer; Rich; pytest; pytest-cov; selected Hypothesis property tests; Ruff; mypy; structured logging; and versioned database migrations.

Only the subset named in the currently authorized checkpoint may be implemented. Architecture approval alone never authorizes a later checkpoint.

## 12. Engineering workflow

1. Work in explicit, user-approved phases. Do not begin a later phase merely because its design is documented.
2. Before changing files, confirm the current working directory resolves to the authorized root and inspect only relevant project-local files.
3. Make the smallest coherent change that satisfies the approved phase. Avoid speculative dependencies and premature infrastructure.
4. Keep configuration separate from code. Future secrets must use a project-local, ignored mechanism; never commit credentials or print them in logs.
5. Use project-relative paths in code and configuration. Reject resolved paths that escape the project root.
6. Keep network calls, data ingestion, model training, report generation, and scheduling explicit and separately testable.
7. Write tests alongside implementation, including boundary, timestamp, leakage, schema, and reproducibility tests where relevant.
8. Use typed interfaces and documented schemas for important data boundaries. Fail clearly on invalid inputs.
9. Record material design decisions and update documentation when behavior or scope changes.
10. Prefer deterministic, idempotent workflows. A rerun with the same inputs and configuration should yield the same result where practical.
11. Keep generated data, logs, reports, and model artifacts out of source modules and in their designated project-local directories.
12. Do not initialize Git, create a virtual environment, install packages, connect APIs, download market data, create a database, create scheduled tasks, or build a dashboard unless the user explicitly approves the corresponding phase.
13. Before handoff, run proportionate project-local verification and report files changed, tests run, assumptions, and unresolved concerns.

## 13. Current phase gate

The approved phase sequence is Phase 0 through Phase 11 as defined in Architecture Blueprint v1.1 and `docs/ROADMAP.md`. Architecture Blueprint v1.1 supersedes Architecture Blueprint v1.0, including its prior phase numbering.

Operational authorization is maintained only in [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md). The tiered operating model — which actions need explicit per-action authority, which run under the active checkpoint, and when authority is consumed — is defined in [`docs/OPERATING_MODEL.md`](docs/OPERATING_MODEL.md) under [`ADR 0011`](docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md). Do not infer authority from this file, from history, or from earlier broad statements; consult `docs/CURRENT_PHASE.md`.

State at a glance (September 8, 2026): Phases 0, 1, and 2 and Checkpoint 3A are complete, accepted, and closed. Checkpoint 3B is closed as "candidate rejected, evidence admitted": both implementation candidates were rejected on independent review, the one governed Yahoo/yfinance backfill is consumed, and its `COMPLETE` 19-instrument, 400-session snapshot is admitted by ADR 0011 as labeled research input (`UNSEALED_HISTORICAL_EVIDENCE / LATEST_REVISED_HISTORY`). Research Slice 1 — evidence verification, Checkpoint 3D-minimal silver normalization, the Phase 4 price/volume-only baseline, and the Phase 5 Markdown report — is complete, independently approved, explicitly accepted, immutable, and closed. Design checkpoint `IR-D1` v1.4 at `5d2252f4e6bfe5b84bece5adacf66037b34b914a` is independently approved, accepted, and closed. `IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof` first candidate `86611fb667b1d78501e47a8643db445bf4ce0564` and evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c` remain `REJECTED / NOT_ACCEPTED` after fresh review returned four P1 and one P2 issue. Corrected implementation candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8`, evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90`, and exact bundle SHA-256 `68CD252A13CBFE5B3E9A1AB8703395B5A4016F17687A8E035322B9C1D4E5128E` received fresh independent `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; the user explicitly accepted the exact corrected candidate on September 8, 2026. IR-I1 is `COMPLETE / ACCEPTED / CLOSED`. `IR-R1 — Governed Incremental Refresh Live Retrieval` is active only for offline exact-freeze preparation, verification, and fresh independent review. The storage/relocation track is parked; `C:\Projects\Market Rotation Intelligence Engine` remains sole authority. The live IR-R1 action remains `UNAUTHORIZED_FOR_EGRESS / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`; any network/source access, `data/raw/yahoo`, `data/private`, live raw destinations, `M:`, dependency changes, Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized pending a separate exact post-review user decision.

The detailed Phase 3 history that formerly occupied this section (August 30 through September 5, 2026) is preserved verbatim in [`docs/history/AGENTS_section13_as_of_2026-09-05.md`](docs/history/AGENTS_section13_as_of_2026-09-05.md) and in the append-only [`docs/timeline/PROJECT_TIMELINE.md`](docs/timeline/PROJECT_TIMELINE.md). Status narrative is not appended to this file.

## 14. New-task continuity

At the start of a new MRIE task, read [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md) after this file and before acting. It is the maintained operational handoff summary. Canonical governance, accepted manifests, `docs/OPERATING_MODEL.md` (how authority is granted), `docs/CURRENT_PHASE.md` (what is granted), and the append-only timeline take precedence if a discrepancy exists.

## 15. User-facing response preference

- Include an America/New_York date/time stamp in every user-facing commentary and final reply.
- State the recommended model and reasoning effort for the current or next action, calibrated to the tier of that action under `docs/OPERATING_MODEL.md`: standard effort for Tier 2/3 status, documentation, and governance recording; high effort for Tier 2/3 implementation and design; the highest available model capability and effort for any Tier 1 execution (host, storage, privilege, destructive-target, migration) or final exact-byte review.
