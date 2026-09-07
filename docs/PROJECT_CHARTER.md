# MRIE Project Charter

## Identity

**Market Rotation Intelligence Engine (MRIE)** is an independent market-research and investment-intelligence system rooted at `C:\Projects\Market Rotation Intelligence Engine`.

It has no technical or organizational dependency on Scout, Acquisition Intelligence Platform (AIP), core AIP files, `us stock data app`, `database`, any real-estate project, or any other Codex project or repository.

Architecture Blueprint v1.1 is the approved governing architecture. It supersedes all provisional MRIE architecture drafts and Architecture Blueprint v1.0, including its prior phase numbering.

Current operational authorization is maintained separately in [`CURRENT_PHASE.md`](CURRENT_PHASE.md).

## Mission

Develop an explainable and reproducible research platform that detects where capital may be migrating before new sector leadership is broadly obvious, while preserving strict point-in-time integrity and making every conclusion traceable to evidence.

## Primary research question

> Where is investment capital beginning to move before sector leadership becomes obvious?

## Initial analytical objective

Reconstruct approximately six months of market rotation and identify:

- when each sector entered and lost leadership;
- how many trading days leadership lasted;
- evidence of capital entering and leaving;
- sector price change and performance relative to SPY;
- volume and breadth behavior;
- which sector became the next leader;
- evidence of capital leaving the prior leader and entering the next;
- price behavior before, during, and after a transition; and
- the definitions, assumptions, and confidence supporting each inferred transition.

This objective will not begin until its implementation phase is explicitly approved.

## Initial universe

### S&P 500 sector ETFs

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

### Cross-asset indicators

`SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

The universe may change only through a documented decision. Historical evaluation must use the universe information actually available at the relevant time where composition changes matter.

## Long-term outcomes

MRIE may eventually:

- calculate an explainable Rotation Score from 0–100 for each sector;
- estimate separate probabilities of relative outperformance over 5, 10, 20, and 60 trading days;
- classify market regimes and estimate leadership transitions;
- extract structured, timestamped narrative features from financial text;
- evaluate companies inside emerging sectors; and
- combine evidence from Capital, Company, and Management engines without hiding their independent conclusions.

These are research outcomes, not authorization to trade.

## Permanent political and government data policy

### Political-trading exclusion

MRIE excludes Congressional stock-trading disclosures; Congressional trade leaderboards, mirroring, or scoring; personal trading by presidents, vice presidents, cabinet officials, members of Congress, political candidates, political families, or other political figures; person-specific political trading strategies; any “Trump trade” module or equivalent personality-centered module; political-family transaction tracking; and third-party political-trade feeds as model or scoring inputs.

These exclusions are permanent unless the user changes this charter through a future versioned governance decision.

### Lobbying exclusion

Lobbying disclosures are excluded from production scoring, the Capital Engine, the initial Rotation Score, and initial machine-learning models. Lobbying may be reconsidered only through a separate, pre-registered future experiment that demonstrates stable incremental out-of-sample value beyond price, Observed Flow, Estimated Flow, volume, breadth, macroeconomic variables, and fundamentals. Lobbying remains excluded until such an experiment passes.

### SEC-reported corporate insider transactions

SEC-reported corporate insider transactions, including governed analysis of Forms 3, 4, and 5 with particular attention to discretionary Form 4 open-market purchases, are not political-trading data and are not part of the initial Capital Engine. They may be considered only as an optional later Company Engine input and must be separately tested before entering a score.

Any analysis must use point-in-time SEC filing availability and distinguish discretionary purchases from grants, awards, option exercises, gifts, tax-withholding sales, indirect holdings, predetermined plans, and administrative transactions.

### Federal contract awards

Official federal contract-award data may be considered later only as an optional Company Engine input. It is not a core Capital Engine input and is not direct evidence of sector fund flow. A future module must distinguish obligated amount from maximum contract ceiling; original award from later modification; new award from recompete or extension; public parent from subsidiary, joint venture, or unrelated similarly named entity; material from immaterial award relative to company revenue and backlog; and publicly available date from contract effective date.

### Government policy events

MRIE may analyze tariffs, sanctions, export controls, defense and infrastructure appropriations, energy policy, healthcare reimbursement changes, tax policy, regulation, government spending, and procurement priorities as administration-neutral economic context. Features must describe the event and affected sectors or industries and must not reduce policy to a personality-based political score.

## Flow-evidence taxonomy

- **Observed Flow:** Directly reported creations, redemptions, subscriptions, withdrawals, obligations, or other directly sourced capital-flow observations.
- **Estimated Flow:** A documented calculation intended to estimate capital movement, such as change in assets adjusted for market performance.
- **Demand Proxy:** Price, relative strength, volume, breadth, options activity, or other market behavior that may suggest demand but does not directly measure dollar flow.

The three categories must remain separate in storage, calculations, reports, and dashboards. Price movement must never be labeled “institutional flow” without direct supporting data. MRIE must not claim that dollars leaving one sector are literally the same dollars entering another unless evidence supports it. Transition reporting should instead describe contemporaneous outflow, inflow, timing overlap, scope, and confidence.

## In scope

- Market and cross-asset research using appropriately licensed and approved data.
- Transparent deterministic indicators and baseline statistical methods.
- Point-in-time datasets, leakage-resistant feature engineering, and chronological walk-forward evaluation.
- Explainable scores, probabilities, transition histories, diagnostics, and research reports.
- Structured feature extraction from financial text with provenance and historical availability controls.
- Independently testable Capital, Company, and Management analytical engines.

## Out of scope

- Brokerage connectivity, order creation, trade execution, or autonomous trading.
- Automatic buy or sell recommendations based solely on a model score.
- Congressional or person-specific political trading, political-family transaction tracking, and political-trade feeds or scores.
- Lobbying in production scoring or initial models.
- Any shared resource or technical dependency involving another local project.
- Untraceable signals, future-informed historical features, or performance claims based on contaminated testing.
- Complex machine learning before transparent baselines and evaluation controls are established.

## Governing principles

1. **Independence:** MRIE owns and isolates all of its code, data, environments, configuration, logs, artifacts, and operations.
2. **Point-in-time truth:** A historical decision may use only information available at that time.
3. **Explainability:** Every output must expose its inputs, transformations, assumptions, and uncertainty.
4. **Reproducibility:** Research results must be reproducible from versioned code, configuration, and identified data.
5. **Evidence before complexity:** Deterministic indicators and simple baselines precede advanced models.
6. **Out-of-sample discipline:** Time-aware walk-forward tests govern performance claims.
7. **Decision support:** Signals prompt investigation; they do not replace judgment or risk controls.
8. **Phase gates:** No new capability begins without explicit approval.

## Success criteria

An MRIE capability is successful only when it is:

- isolated within the MRIE root;
- backed by documented and reproducible inputs whose rights status is either affirmatively established or governed by an explicit versioned risk decision; unresolved rights must remain disclosed and must never be described as verified lawful or approved;
- protected by data-quality and temporal-integrity checks;
- explainable at the individual signal level;
- evaluated against clear baselines using appropriate out-of-sample periods;
- honest about uncertainty, costs, gaps, and failure modes; and
- useful as research evidence without implying automated investment action.

## Current authorization

Phases 1 and 2 and Phase 3 Checkpoint 3A are complete, accepted, and closed, as recorded in [`CURRENT_PHASE.md`](CURRENT_PHASE.md). Checkpoint 3B is closed as "candidate rejected, evidence admitted" under [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) (September 6, 2026): its implementation candidates were rejected on independent review, its one governed Yahoo/yfinance initial backfill is consumed, and the resulting `COMPLETE` snapshot is admitted as labeled research input. ADR 0008 records the user's acceptance of unresolved Yahoo licensing and revision risks; it is not a legal opinion and does not permit MRIE to claim those rights are verified. Research Slice 1 — evidence verification, Checkpoint 3D-minimal silver normalization, the Phase 4 price/volume-only baseline, and the Phase 5 Markdown report — is complete, accepted, and closed. Documentation-only design checkpoint `IR-D1` is a completion candidate awaiting review and acceptance; it authorizes no implementation or live action. Additional Yahoo access, a rerun, `IR-I1`, incremental or recurring retrieval, another provider, Migration 2, the Rotation Score, models, dashboards, alerts, scheduling, brokerage connections, trading capabilities, Checkpoint 3C, and Phases 6–11 remain unauthorized.
