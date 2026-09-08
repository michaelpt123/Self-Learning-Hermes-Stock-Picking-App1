# MRIE Approval-Gated Roadmap

## How to use this roadmap

This roadmap describes a sequence, not current authorization. Each phase begins only after explicit user approval, has its own acceptance criteria, and ends with a documented handoff. A later phase must not be pulled forward implicitly.

Architecture Blueprint v1.1 supersedes Architecture Blueprint v1.0, including its prior phase numbering. The sequence below is canonical. Current operational authorization is maintained only in [`CURRENT_PHASE.md`](CURRENT_PHASE.md). As of September 8, 2026, Phases 1 and 2 and Checkpoint 3A are complete and accepted. Checkpoint 3B's implementation candidates were rejected twice on independent review; its one-shot backfill completed and is consumed, and under [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) the resulting `COMPLETE` snapshot is admitted as labeled research input (`UNSEALED_HISTORICAL_EVIDENCE / LATEST_REVISED_HISTORY`). Research Slice 1 — Checkpoint 3D-minimal silver normalization, the Phase 4 price/volume-only deterministic baseline, and the Phase 5 Markdown report — is complete, independently approved, explicitly accepted, and closed. Design checkpoint `IR-D1` v1.4 is complete, independently approved, explicitly accepted, and closed. IR-I1's first exact clean completion candidate `86611fb667b1d78501e47a8643db445bf4ce0564` and evidence commit `8a0232cc45a0dc9a2e8a4d046970c204f5b7a67c` remain independently rejected for four P1 and one P2 issue. Corrected implementation candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` passed the complete offline gate and sealed rehearsal and is not accepted while it awaits exact evidence preservation, a new bundle, and fresh independent review. IR-I1 remains active only for that bounded offline work and any review-directed offline correction; the storage/relocation track is parked; live `IR-R1`, `IR-A1`, Checkpoint 3C, and Phases 6–11 remain unauthorized.

## Phase 0 — Governance Foundation

**Goal:** Establish MRIE's permanent identity, isolation boundary, research governance, conceptual architecture, and project skeleton.

**Deliverables:**

- root `AGENTS.md`;
- root `README.md`;
- project charter, concise architecture overview, canonical Architecture Blueprint v1.1, roadmap, and append-only project timeline;
- empty top-level directories for future project-local resources; and
- explicit confirmation that no external project dependency was created.

**Gate:** Completed and accepted before the Phase 1 baseline commit. Historical Phase 0 decisions remain governed by Blueprint v1.1 and the append-only timeline.

## Phase 1 — Reproducible Engineering Foundation

**Goal:** Establish the smallest independent development and verification environment.

**Current status:** Checkpoints 1A, 1B, 1C, and 1D are complete and accepted. Phase 1 is complete, accepted, and closed. Later authorization is summarized at the top of this roadmap and governed by [`CURRENT_PHASE.md`](CURRENT_PHASE.md); this historical Phase 1 section does not restate or limit it.

**Candidate work, subject to approval:**

- initialize MRIE's own Git repository if explicitly authorized;
- implement the approved Python 3.12 runtime and dedicated `C:\Projects\Market Rotation Intelligence Engine\.venv`;
- add `pyproject.toml` and an exact pinned dependency lockfile;
- establish DuckDB at the intended `data\warehouse\mrie.duckdb` path and versioned database migrations;
- establish immutable partitioned Parquet raw/bronze, silver/normalized, and gold/feature layers;
- add the approved pandas, NumPy, PyArrow, Pydantic Settings, PyYAML, Typer, Rich, pytest, pytest-cov, selected Hypothesis, Ruff, and mypy foundation;
- require `MRIE_`-prefixed environment variables and structured logging;
- define a minimal package layout and dependency policy;
- add secret-safe configuration templates and ignore rules;
- configure testing, linting, typing, and basic continuous checks; and
- add project-boundary and path-containment tests.

**Exit criteria:** A clean setup can be reproduced using only MRIE-local files and approved package sources, with tests proving the project does not resolve local dependencies outside its root.

## Phase 2 — Data Requirements and Source Evaluation

**Goal:** Define data contracts before downloading data or selecting providers.

**Current status:** Checkpoints 2A, 2B, 2C, and 2D are complete and accepted. Phase 2 is complete, accepted, and closed. Vendor-reply preservation and evaluation remain separately authorized. The accepted Phase 2 record itself selected no source and authorized no access, but later ADR 0008 and Checkpoint 3A/3B decisions govern Yahoo/yfinance's provisional core role. See [`PHASE_2_EXECUTION_PLAN.md`](PHASE_2_EXECUTION_PLAN.md), [`manifests/phase2_acceptance.md`](manifests/phase2_acceptance.md), [`sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md`](sources/PHASE_2D_CONSOLIDATED_SOURCE_PLAN.md), [`sources/VENDOR_INQUIRY_STATUS.md`](sources/VENDOR_INQUIRY_STATUS.md), [`adr/0008-yfinance-provisional-core-eod-risk-exception.md`](adr/0008-yfinance-provisional-core-eod-risk-exception.md), and [`CURRENT_PHASE.md`](CURRENT_PHASE.md).

**Candidate work, subject to approval:**

- create field-level requirements for prices, distributions, volume, flows or assets, breadth, options or derivatives activity, institutional positioning, macro releases, rates and the yield curve, inflation, the dollar, oil and commodities, gold and gold miners, credit, volatility, fundamentals, estimates, events, and text;
- define event-time, availability-time, retrieval-time, revision, instrument, calendar, and adjustment semantics;
- assess provider coverage, historical depth, point-in-time quality, licensing, cost, and reproducibility;
- specify canonical schemas, quality checks, retention, and provenance manifests; and
- identify which desired measures are direct observations versus defensible proxies.
- codify the separation of Observed Flow, Estimated Flow, and Demand Proxy in every source and schema contract; and
- exclude political-trading feeds and lobbying sources from the production source plan.

**Exit criteria:** Approved source plan and versioned data contracts with no data acquisition yet unless separately authorized.

## Phase 3 — Minimal Market-Data Pipeline

**Goal:** Acquire and validate the smallest approved dataset needed for transparent baseline research.

**Current authorization:** Checkpoint 3A is complete, accepted, and closed. Checkpoint 3B's implementation candidates are rejected; its single governed Yahoo/yfinance initial backfill of `mrie.core19.v1` is consumed, and its `COMPLETE` snapshot is admitted as labeled research input by ADR 0011 ("candidate rejected, evidence admitted"). Research Slice 1 completed, was independently approved, explicitly accepted, and closed after producing the canonical silver snapshot, Phase 4 price/volume-only baseline, and Phase 5 report. Accepted design checkpoint `IR-D1` activated offline `IR-I1`. IR-I1's first exact candidate `86611fb667b1d78501e47a8643db445bf4ce0564` remains independently rejected for four P1 and one P2 issue. Corrected implementation candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` passed its complete offline gate and sealed rehearsal and now awaits exact evidence preservation, a new bundle, and fresh independent review; it is not accepted. IR-I1 remains active only for bounded project-local offline evidence, review, and any review-directed correction. No live rerun or incremental retrieval, additional Yahoo access, Checkpoint 3C, `IR-A1`, Migration 2, or later-phase work is authorized. [`CURRENT_PHASE.md`](CURRENT_PHASE.md) controls the exact boundary.

**Candidate work, subject to approval:**

- implement one or more approved source adapters;
- preserve immutable raw payloads and acquisition manifests;
- normalize the initial sector and cross-asset universe;
- handle calendars, time zones, distributions, corporate actions, missing records, and quality flags; and
- create reproducible snapshots suitable for as-of queries.

**Exit criteria:** A documented, tested, point-in-time-aware dataset with lineage from source through canonical records.

## Phase 4 — Deterministic Rotation Baseline

**Goal:** Define sector leadership transparently before introducing machine learning.

**Candidate work, subject to approval:**

- implement price trend, relative strength versus SPY, volume, breadth, and reliably sourced flow measures;
- preserve Observed Flow, Estimated Flow, and Demand Proxy as distinct evidence categories;
- define explicit lookbacks, lags, thresholds, and tie-breaking rules;
- add cross-asset and market-regime context without allowing it to obscure the underlying evidence;
- produce component-level diagnostics and baseline scorecards; and
- test timestamp alignment, lagging, missing-data behavior, and leakage defenses.

**Exit criteria:** Every leadership signal is reproducible, decomposable, and supported by unit and temporal-integrity tests.

## Phase 5 — Six-Month Rotation Reconstruction

**Goal:** Produce the first complete historical leadership and transition study.

**Candidate work, subject to approval:**

- identify entry and exit dates and leadership duration;
- measure price and relative performance, volume, breadth, and available capital-flow evidence;
- map prior and subsequent leaders;
- analyze behavior before, during, and after transitions;
- document ambiguous or overlapping transitions and sensitivity to definitions; and
- publish a traceable report with data cutoff and methodology version.

**Exit criteria:** A reviewed transition ledger and research report that can be regenerated from frozen inputs and configuration.

## Phase 6 — Rotation Score v1

**Goal:** Combine validated deterministic components into an explainable 0–100 sector Rotation Score.

**Candidate work, subject to approval:**

- normalize components without using future data;
- define economically motivated weights and contribution limits;
- expose each component's contribution and confidence;
- perform threshold and sensitivity analysis; and
- compare score behavior with simpler individual indicators.

**Exit criteria:** A versioned scoring specification with complete attribution, stable calculation tests, and documented limitations.

## Phase 7 — Walk-Forward Probability Baselines

**Goal:** Estimate and evaluate sector relative-outperformance probabilities without compromising temporal integrity.

**Candidate work, subject to approval:**

- formalize 5-, 10-, 20-, and 60-trading-day labels;
- define chronological training, validation, and holdout windows;
- establish naive, deterministic, and logistic-regression baselines;
- assess calibration, discrimination, stability, turnover, and regime sensitivity; and
- include realistic timing and cost assumptions where relevant to research interpretation.

**Exit criteria:** Reproducible walk-forward results that beat clearly stated baselines for defensible reasons, or a documented conclusion that they do not.

## Phase 8 — Governed Narrative Features

**Goal:** Test whether financial text adds stable, point-in-time information.

**Candidate work, subject to approval:**

- approve document sources and timestamp rules;
- define structured extraction schemas and abstention behavior;
- retain document, prompt, model, schema, and extraction provenance;
- validate extraction accuracy with human-reviewed samples;
- evaluate narrative features only through chronological out-of-sample tests; and
- require human review before any language-derived information is treated as a consequential research conclusion.

**Exit criteria:** Traceable, validated text-derived variables with quantified incremental value and known failure modes, plus a documented human-review gate for consequential conclusions.

## Phase 9 — Company and Management Engines

**Goal:** Independently evaluate companies and management teams within emerging sectors.

**Candidate work, subject to approval:**

- define point-in-time universes and company identifiers;
- add governed fundamentals, estimates, valuation, execution, and narrative features;
- optionally research SEC-reported corporate insider transactions using point-in-time Forms 3, 4, and 5, with particular attention to discretionary Form 4 open-market purchases and explicit transaction-type distinctions;
- if separately authorized, evaluate the deferred [`SEC Insider Conviction`](experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md) candidate through pre-registered walk-forward testing before any insider feature or score is promoted;
- optionally research official federal contract awards while distinguishing obligations from ceilings, awards from modifications or extensions, entity relationships, materiality, and public-availability time;
- build separate evidence and score outputs for Company and Management engines; and
- design a transparent agreement layer that preserves dissent among engines.

**Exit criteria:** Each engine demonstrates independent validity and full evidence traceability before any combined research ranking is presented.

**Policy gate:** Political trading, Congressional trading, political-family tracking, any “Trump trade” or equivalent personality-centered module, and political-trade feeds remain excluded. Lobbying remains excluded unless a separate pre-registered experiment first meets the governing incremental-value standard; it is not authorized by Phase 9.

## Phase 10 — Advanced Model Research

**Goal:** Evaluate additional modeling complexity only where established baselines justify it.

**Candidate work, subject to approval:**

- test gradient boosting, XGBoost or an equivalent, regime classification, and transition-probability models;
- enforce nested or otherwise uncontaminated chronological selection and evaluation;
- compare added complexity with deterministic and simpler statistical baselines; and
- document model stability, calibration, explanations, failure modes, and retirement criteria.

**Exit criteria:** Added complexity demonstrates stable out-of-sample value and retains explainability, reproducibility, and strict temporal integrity. Approval of this phase does not authorize deployment, a dashboard, scheduling, or other operationalization.

## Phase 11 — Operational Research Product

**Goal:** Make individually approved research workflows reliable for routine decision support.

**Candidate work, each requiring explicit approval:**

- add monitoring for data quality, drift, calibration, and stale outputs;
- build an explainable dashboard;
- generate scheduled reports;
- create any required MRIE-specific operating-system scheduler registration that points only to MRIE-local resources; and
- document operating, backup, recovery, incident-response, and model-retirement procedures.

Approval of one candidate capability in this phase does not authorize the others.

**Exit criteria:** Each approved capability is independently tested, auditable, recoverable, and entirely within MRIE's security and independence boundaries. No task may connect to a brokerage or execute a trade.

## Standing non-goals

No roadmap phase includes brokerage connectivity, automatic order generation, trade execution, or autonomous trading. No phase permits dependence on another local project. No phase authorizes person-specific political-trading systems. Lobbying remains outside production unless the separately governed experimental gate is passed through a future versioned decision.
