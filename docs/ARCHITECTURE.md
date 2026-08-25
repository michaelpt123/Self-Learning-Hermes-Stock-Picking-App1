# MRIE Conceptual Architecture

## Status

This document is a concise conceptual overview. The canonical governing specification is [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md), which supersedes every provisional MRIE architecture draft and Architecture Blueprint v1.0, including its prior phase numbering. Current operational authorization is maintained in [`CURRENT_PHASE.md`](CURRENT_PHASE.md). Phase 1 — Reproducible Engineering Foundation and Checkpoints 1A, 1B, 1C, and 1D are complete and accepted. Phase 2 — Data Requirements and Source Evaluation is authorized for documentation and source-neutral contract work; no provider connection or data acquisition is authorized.

## Architectural principles

- **Project-local by construction:** all code, environments, storage, configuration, secrets handling, logs, artifacts, and tasks reside under the MRIE root.
- **Point-in-time by construction:** data carries event, publication or availability, and retrieval timing where relevant.
- **Layered provenance:** raw observations remain distinguishable from curated values, engineered features, model estimates, and reports.
- **Explainable components:** each score and conclusion can be decomposed into source observations and transformations.
- **Replaceable providers:** analytical concepts depend on internal schemas, not directly on a particular data vendor.
- **Deterministic first:** transparent rules establish baselines before machine learning is considered.
- **No execution path:** research outputs terminate in reports or decision-support interfaces, never brokerage orders.

## Target data flow

```text
Approved external sources
          |
          v
Source adapters and acquisition manifests
          |
          v
Immutable raw observations + provenance
          |
          v
Validated point-in-time canonical datasets
          |
          v
Timestamp-safe features and labels
          |
          +--------------------+
          |                    |
          v                    v
Deterministic research     Walk-forward model research
          |                    |
          +----------+---------+
                     v
       Explainable analytical engines
          | Capital | Company | Management
                     |
                     v
        Scores, evidence, diagnostics
                     |
                     v
          Reports / decision support
```

Every arrow is a validation and lineage boundary. No later layer may silently alter an earlier one.

## Flow-evidence taxonomy

- **Observed Flow:** Directly reported creations, redemptions, subscriptions, withdrawals, obligations, or other directly sourced capital-flow observations.
- **Estimated Flow:** A documented estimate of capital movement, such as change in assets adjusted for market performance.
- **Demand Proxy:** Price, relative strength, volume, breadth, options activity, or other market behavior that may suggest demand but does not directly measure dollar flow.

These categories remain separate in storage, calculations, reports, and dashboards. Price movement is not “institutional flow” without direct supporting data. A sector handoff describes contemporaneous outflow, inflow, timing overlap, scope, and confidence; it does not claim that the same dollars moved between sectors without evidence.

## Future logical layers

### 1. Acquisition and provenance

Future source adapters will retrieve approved datasets. Each acquisition should create a manifest containing the provider, request or source identity, retrieval time, coverage, checksum, schema version, licensing notes, run identifier, and status. Network access and provider selection require a separately approved phase.

### 2. Raw / bronze data

Raw payloads and bronze records will use immutable, partitioned Parquet layers where applicable and will be retained in provider-native form when permitted. A replacement or correction must create a new version with lineage rather than silently overwrite history.

### 3. Silver / normalized data

Provider-specific fields should map to versioned internal schemas. Likely domains include prices and distributions; flows or assets; volume; breadth; options or other derivatives activity; institutional positioning; macroeconomic releases; rates and the yield curve; inflation; the U.S. dollar and other relevant foreign-exchange measures; oil, commodities, gold, and gold miners; credit and volatility; fundamentals and estimates; events; and text documents.

Canonical records should use explicit instrument identifiers, units, calendars, time zones, source identifiers, event timestamps, availability timestamps, retrieval timestamps, revision identifiers, input snapshot or manifest identifiers, transformation versions, run identifiers, and quality flags.

### 4. Gold / feature and label layer

Features should be computed with as-of semantics. Rolling windows must end no later than the decision timestamp. Labels for 5-, 10-, 20-, and 60-trading-day relative outperformance must begin after that timestamp and remain unavailable to feature computation.

Feature definitions should state economic rationale, formula, lookback, lag, missing-data policy, expected range, source fields, and version. Labels should state benchmark, horizon, entry and exit convention, return convention, and handling of non-trading days. Materialized features, labels, predictions, and evaluations should retain their input snapshot or manifest identifier, transformation or model version, and run identifier.

### 5. Analytical engines

#### Capital Engine

Evaluates sector leadership and capital migration using transparent measures such as price trend, relative strength versus SPY, volume, breadth, flows where reliably available, and cross-asset or regime confirmation.

Price, Observed Flow, Estimated Flow, breadth, participation, regime, and narrative evidence remain separately attributable. Options activity is a Demand Proxy unless a direct capital-flow observation supports a stronger label. The final scoring formula and leadership thresholds remain deferred.

#### Company Engine

May evaluate candidates within emerging sectors using point-in-time fundamentals, estimates, valuation, volume, and other validated company-level features. Optional later inputs may include separately tested SEC-reported corporate insider transactions—Forms 3, 4, and 5, with particular attention to discretionary Form 4 open-market purchases—and official federal contract-award data governed by the Blueprint. Neither belongs to the initial Capital Engine.

#### Management Engine

May evaluate management execution using structured, documented evidence and carefully governed text-derived variables.

Each engine must produce its own evidence, diagnostics, uncertainty, and version. Any combined layer must retain rather than erase disagreement.

### 6. Research and evaluation

The initial research implementation should use deterministic indicators, explicit leadership definitions, and event-style transition analysis. Later statistical or machine-learning experiments must use chronological walk-forward splits and compare against naive and deterministic baselines.

Evaluation should distinguish research-time, validation-time, and final holdout decisions; track experiment configuration; and report stability across time and regimes. Feature generation and preprocessing must be fit independently within each eligible training window.

### 7. Outputs

Outputs may include transition tables, sector scorecards, evidence packets, diagnostics, charts, research reports, and eventually a decision-support dashboard. Every output should identify its data cutoff, generation time, input snapshot or manifest, run identifier, code and configuration version, transformation or methodology version, and limitations.

There is no architectural component for brokerage integration or trade execution.

## Temporal model

At minimum, time-sensitive records should distinguish:

- **event time:** when the measured economic or market event occurred;
- **availability time:** when the information could first have been known to MRIE;
- **retrieval time:** when MRIE obtained the record; and
- **revision/version:** which published value or document version was used.

Backtests query information by availability time, not merely by event date. If a source does not provide sufficient point-in-time history, it must be flagged and excluded from claims that require it or used only in a clearly labeled non-point-in-time analysis.

## Proposed directory responsibilities

| Directory | Future responsibility |
| --- | --- |
| `config/` | Project-local, non-secret configuration templates and validated runtime settings |
| `data/` | Project-local raw, canonical, feature, and metadata storage with explicit internal separation |
| `docs/` | Charter, architecture, methods, decisions, data dictionaries, and operating documentation |
| `logs/` | Project-local runtime and audit logs with secret redaction |
| `models/` | Versioned model artifacts and model documentation |
| `reports/` | Generated research outputs and diagnostics |
| `scripts/` | Explicit project-local operator entry points and maintenance utilities |
| `src/` | Importable MRIE application and research code |
| `tasks/` | Future project-local task definitions; no tasks are currently authorized |
| `tests/` | Unit, integration, data-quality, leakage, reproducibility, and acceptance tests |

Directory presence does not authorize its population or the corresponding capability.

## Approved Phase 1 technology architecture

The following decisions are approved for Phase 1 implementation, but each may be implemented only when permitted by [`CURRENT_PHASE.md`](CURRENT_PHASE.md):

- Python 3.12 and the dedicated `C:\Projects\Market Rotation Intelligence Engine\.venv`;
- `pyproject.toml` and an exact pinned dependency lockfile;
- DuckDB, with intended warehouse path `data\warehouse\mrie.duckdb`;
- immutable partitioned Parquet raw/bronze, silver/normalized, and gold/feature layers;
- pandas and NumPy initially, with PyArrow for Parquet interoperability;
- Pydantic Settings, `MRIE_`-prefixed environment variables, and PyYAML;
- Typer and Rich for the command-line interface;
- pytest, pytest-cov, selected Hypothesis property tests, Ruff, and mypy; and
- structured logging and versioned database migrations.

Checkpoints 1A, 1B, 1C, and 1D are complete and accepted. Checkpoint 1C implements only the ignored project-local DuckDB warehouse, a checksum-governed migration catalog, foundational point-in-time lineage tables, explicit transaction handling, read-only migration diagnostics, and rollback tests. Migration 1 creates `mrie_meta.schema_migrations` plus `mrie_core.run_manifests`, `source_manifests`, `instrument_versions`, and `observations`; it inserts no research data. Checkpoint 1D implements reproduction, security verification, and consolidated Phase 1 acceptance evidence. Migration 2, Parquet creation, source adapters, external APIs, and market functionality remain unauthorized.

Checkpoint 1D implements clean reconstruction of the exact canonical `.venv`, an integrated read-only security and Git-history secret audit, and consolidated Phase 1 verification. Reproduction uses the unchanged hash lock, pip isolated mode, an explicit approved package index, no shared cache, and a recoverable same-root environment swap. The evidence passed independent review and Phase 1 was explicitly accepted; that acceptance does not authorize Phase 2.

## Permanent data-policy boundary

Congressional trading, person-specific political trading, any “Trump trade” or equivalent personality-centered module, political-family transaction tracking, and political-trade feeds are excluded. Lobbying is excluded from production scoring and initial models unless a future pre-registered experiment establishes stable incremental out-of-sample value under the Blueprint. Government policy events may be modeled only as administration-neutral economic context.

## Security and operations boundaries

- Future credentials must never be committed, embedded in source, or written to reports and logs.
- Code must validate that resolved project paths do not escape the MRIE root.
- External access must be explicit, allowlisted where practical, and attributable in logs or manifests.
- Scheduled tasks, if later approved, must use MRIE-local definitions, scripts, environment, working directory, configuration, storage, and logs. Any external operating-system scheduler registration must be separately approved, point only to MRIE-local resources, and create no dependency on another project.
- Failures should stop affected pipelines clearly; partial or stale outputs must not be presented as current without a visible warning.
- Backups and retention policies must remain project-specific and must not introduce shared dependencies.

## Decisions intentionally deferred

The following remain deferred: data vendors and licensing; exact source subscriptions; production orchestration; dashboard framework implementation; deployment model; final scoring formula; final leadership thresholds; transaction and rebalance assumptions; machine-learning packages beyond approved future candidates; and LLM provider and extraction-model selection. Checkpoint 1A selects pip-tools as the Phase 1 locking mechanism in ADR 0001.
