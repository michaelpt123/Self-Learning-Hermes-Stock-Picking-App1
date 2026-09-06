# Market Rotation Intelligence Engine

## Architecture Blueprint — Version 1.1

**Date:** August 20, 2026  
**Status:** Approved governing architecture; implementation remains approval-gated.
**Amendment:** ADR 0010, accepted September 1, 2026, selects the fixed-VHDX/inner-NTFS sealed-evidence production model without authorizing implementation.

Architecture Blueprint v1.1 supersedes all provisional MRIE architecture drafts and Architecture Blueprint v1.0, including its prior phase numbering. This document governs architecture and research controls; it does not claim that every described technical capability has been implemented. Current operational authorization is maintained in [`CURRENT_PHASE.md`](CURRENT_PHASE.md).

## 1. Project mission

Market Rotation Intelligence Engine (MRIE) is an independent, explainable market-research and investment-intelligence system. Its primary research question is:

> Where is investment capital beginning to move before sector leadership becomes obvious?

MRIE is designed to study sector rotation, capital migration, emerging and weakening leadership, market regimes, cross-asset confirmation, and, in later approval-gated phases, company and management evidence within emerging sectors.

The initial sector universe is `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, and `XLC`. The initial cross-asset universe is `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

## 2. Independent local root and prohibited dependencies

The permanent authorized root is:

`C:\Projects\Market Rotation Intelligence Engine`

MRIE is independent of Scout, Acquisition Intelligence Platform (AIP), core AIP files, `us stock data app`, `database`, real-estate software, and every other local project or repository.

MRIE must not share or reuse another project's code, database, environment, configuration, model, data cache, scheduled task, log, secret, repository, or runtime dependency. It must not use Git submodules, symlinks, junctions, path-based imports, or shared storage that creates a cross-project dependency.

A user-provided attachment may be read only when explicitly supplied for the current task. This does not authorize browsing the attachment's source project or copying its implementation. Legacy systems may inform conceptual learning only. Any useful concept must be independently designed and implemented inside MRIE.

Every future MRIE repository, virtual environment, source module, database, data layer, configuration, secret mechanism, log, report, model, test, document, and task definition must be independently managed for MRIE.

## 3. Research and decision-support boundary

MRIE produces evidence, scores, probabilities, classifications, diagnostics, and research reports. It does not connect to a brokerage, create orders, execute trades, mirror a person's trades, or operate as an autonomous trading system.

A model score is a research lead, not an automatic recommendation. Outputs must expose evidence, uncertainty, data cutoff, and limitations. Human judgment remains responsible for any investment decision outside MRIE.

## 4. Political, lobbying, corporate-insider, federal-contract, and government-policy data policy

### 4.1 Permanent political-trading exclusion

The following are excluded unless the user changes the project charter through a future versioned governance decision:

- Congressional stock-trading disclosures;
- Congressional trade leaderboards, mirroring, or scoring;
- personal trading by presidents, vice presidents, cabinet officials, members of Congress, political candidates, political families, or other political figures;
- person-specific political trading strategies;
- any “Trump trade” module or equivalent module centered on another political individual;
- political-family transaction tracking; and
- third-party political-trade feeds as model or scoring inputs.

These data and strategies must not enter features, scores, models, rankings, reports intended for decision support, or engine outputs.

### 4.2 Lobbying disclosures

Lobbying disclosures are excluded from production scoring, the Capital Engine, the initial Rotation Score, and initial machine-learning models.

Lobbying data may be reconsidered only through a separate, pre-registered future experiment. Its hypothesis, features, sources, point-in-time rules, baselines, metrics, evaluation windows, and invalidation criteria must be frozen before evaluation. It must demonstrate stable incremental out-of-sample value beyond price, Observed Flow, Estimated Flow, volume, breadth, macroeconomic variables, and fundamentals. Until the experiment passes and a later versioned governance decision authorizes use, lobbying remains excluded.

### 4.3 SEC-reported corporate insider transactions

SEC-reported corporate insider transactions include governed analysis of Forms 3, 4, and 5, with particular attention to discretionary Form 4 open-market purchases.

These corporate filings:

- are not political-trading data;
- are not part of the initial Capital Engine;
- may be considered only as an optional later Company Engine input;
- must use the point-in-time public availability of the SEC filing; and
- must be separately tested before entering a score.

Any feature must distinguish discretionary purchases from grants, awards, option exercises, gifts, tax-withholding sales, indirect holdings, predetermined plans, and administrative transactions. The existence or size of a filing alone is not evidence of discretionary conviction.

### 4.4 Official federal contract awards

Official federal contract-award data may be considered later only as an optional Company Engine input. It is not a core Capital Engine input and must not be labeled direct evidence of sector investment-fund flow.

Any future contract-award module must distinguish:

- obligated amount from maximum contract ceiling;
- original award from later modification;
- new award from recompete or extension;
- public parent from subsidiary, joint venture, or unrelated similarly named entity;
- material award from immaterial award relative to company revenue and backlog; and
- publicly available date from contract effective date.

A contract obligation may be a directly sourced observation of government spending, but it is not, by that fact, an Observed Flow into a security or sector fund.

### 4.5 Government policy events

MRIE may analyze economically relevant government actions in an administration-neutral form, including tariffs, sanctions, export controls, defense and infrastructure appropriations, energy policy, healthcare reimbursement changes, tax policy, regulation, government spending, and procurement priorities.

A feature must describe the economic event, its availability time, and affected sectors or industries. It must not be reduced to a personality-based political score.

## 5. Flow-evidence taxonomy

MRIE uses three permanent and non-interchangeable categories:

- **Observed Flow:** Directly reported creations, redemptions, subscriptions, withdrawals, obligations, or other directly sourced capital-flow observations.
- **Estimated Flow:** A documented calculation intended to estimate capital movement, such as change in assets adjusted for market performance.
- **Demand Proxy:** Price, relative strength, volume, breadth, options activity, or other market behavior that may suggest demand but does not directly measure dollar flow.

These categories must remain separate in storage schemas, calculations, engine contributions, reports, APIs, and dashboards. Every observation or feature must retain its evidence category and provenance.

Price movement must never be labeled “institutional flow” without direct supporting data. Options activity is a Demand Proxy unless a directly sourced capital-flow observation supports another classification. Estimated Flow must disclose its formula, assumptions, inputs, and uncertainty.

MRIE must not claim that dollars leaving one sector are literally the same dollars entering another unless evidence supports that claim. Normal transition reporting describes contemporaneous outflow, inflow, timing overlap, measurement scope, and confidence.

## 6. Point-in-time truth model

Historical research must use only information available at the simulated decision timestamp. At minimum, time-sensitive records distinguish:

- **event time:** when the economic, market, filing, document, or policy event occurred;
- **availability time:** when the information could first have been known to MRIE;
- **retrieval time:** when MRIE obtained the record;
- **effective time:** when a rule, contract, policy, or value took effect where different from publication;
- **revision or vintage:** which published version was used; and
- **processing time:** when MRIE validated or transformed the record.

Backtests query by availability time, not merely by event date. Later revisions must not replace historically available values in point-in-time tests. Raw data is immutable; corrections create new versions with lineage.

The system must govern trading calendars, time zones, market cutoffs, price adjustments, distributions, corporate actions, identifier changes, release vintages, point-in-time universe membership, late records, duplicates, stale values, conflicts, and missing data. Silent imputation, deletion, backfill, or timestamp substitution is prohibited.

Scalers, encoders, feature selection, thresholds, and models are fit only on the eligible training window. Rolling features end no later than the decision time. Targets start strictly after it.

## 7. Selected technology architecture

The following decisions are approved for Phase 1 implementation, subject to the active checkpoint recorded in [`CURRENT_PHASE.md`](CURRENT_PHASE.md):

| Area | Approved decision |
| --- | --- |
| Runtime | Python 3.12 |
| Environment | Dedicated `C:\Projects\Market Rotation Intelligence Engine\.venv` |
| Project metadata | `pyproject.toml` |
| Reproducibility | Exact pinned dependency lockfile |
| Analytical warehouse | DuckDB |
| Intended warehouse path | `data\warehouse\mrie.duckdb` |
| Durable analytical layers | Immutable partitioned Parquet |
| Layer model | Raw/bronze, silver/normalized, gold/feature |
| Initial tabular computation | pandas and NumPy |
| Parquet interoperability | PyArrow |
| Settings | Pydantic Settings |
| Environment variables | `MRIE_` prefix |
| Human-authored configuration | PyYAML |
| Command-line interface | Typer |
| Terminal presentation | Rich |
| Core testing | pytest and pytest-cov |
| Selected property tests | Hypothesis |
| Linting and formatting | Ruff |
| Static typing | mypy |
| Runtime diagnostics | Structured logging |
| Schema evolution | Versioned database migrations |

The following remain deferred: data vendors and licensing; exact source subscriptions; production orchestration; dashboard framework implementation; deployment model; final scoring formula; final leadership thresholds; transaction and rebalance assumptions; machine-learning packages beyond approved future candidates; and LLM provider and extraction-model selection.

Documentation of a choice is not implementation authorization. On August 20, 2026, Phase 0 allowed no Git repository, `.venv`, package, DuckDB file, Parquet dataset, migration, source module, or data acquisition. That sentence reflected the authorization state on that date. Current authorization is maintained in `CURRENT_PHASE.md`; Architecture Blueprint v1.1 continues to govern the architecture.

## 8. Raw, silver, gold, and warehouse layers

### 8.1 Raw / bronze

The raw/bronze layer preserves approved source payloads or lossless source-aligned records, acquisition manifests, checksums, source identity, retrieval time, and licensing metadata. Data is immutable and partitioned in Parquet where appropriate. Corrections create new versions; they do not silently overwrite prior observations.

Under ADR 0011 (September 6, 2026), the operative raw-evidence integrity
invariant for the authorized root is content-addressed byte identity: SHA-256
content addressing, create-once writes, retained-handle identity and size checks,
and read-time hash verification of every payload and manifest before use. Link
count is retained as a point-in-time fail-closed check and diagnostic, not as a
continuously enforced publication invariant; the residual same-account
hard-link alias window is an accepted, labeled limitation (`BELIEVED`, not
`VERIFIED`).

An optional filesystem-enforced sealed-evidence layer remains available as a
future design under ADR 0010: an append-only, generation-scoped fixed VHDX
containing NTFS, uniquely linked inner files as the authoritative objects, a
content-addressed outer container, read-only/no-drive-letter verification, exact
storage and volume binding, separated Builder/Sealer/Custodian/Reader authority,
and a protected create-once activation attestation, with one exact registered
mounted-folder path handled only by a dedicated resolver. That layer is not a
prerequisite for any checkpoint and may be re-entered only by a later explicit
decision after the first Phase 5 report exists and a second governed source
vintage is authorized. Neither ADR authorizes implementation, activation, or
historical replication by itself.

### 8.2 Silver / normalized

The silver layer maps provider-specific content into validated, versioned MRIE schemas. Records use explicit instrument and entity identifiers, units, calendars, time zones, event and availability times, revision identifiers, source manifest IDs, transformation versions, run IDs, and quality flags.

Observed Flow, Estimated Flow, and Demand Proxy remain distinguishable at this layer. Resolution from subsidiary to public parent and from source symbol to point-in-time instrument identity must be explicit and auditable.

### 8.3 Gold / feature

The gold layer holds timestamp-safe features, labels, state histories, episodes, handoffs, regime features, and approved model-ready tables. Every feature definition identifies its rationale, formula, source fields, evidence category, lookback, lag, missing-data rule, expected range, availability rule, and version.

Gold outputs retain the input snapshot or manifest, code and configuration identity, transformation version, target-policy version, and run ID.

### 8.4 DuckDB warehouse

DuckDB provides the project-local analytical warehouse and query layer at the intended path `data\warehouse\mrie.duckdb`. Versioned migrations govern schema changes. DuckDB must not erase Parquet lineage or become an unversioned source of truth. Warehouse views and materializations must identify the underlying immutable partitions and migration version.

## 9. Capital Engine structure

The Capital Engine answers “Where is money moving?” using transparent, separately attributable evidence. Its conceptual pipeline is:

1. validate source freshness, coverage, and point-in-time eligibility;
2. compute versioned component features;
3. assign each item to Observed Flow, Estimated Flow, or Demand Proxy;
4. calculate separately stored sub-scores and confidence measures;
5. apply a versioned Market Regime context without hiding raw evidence;
6. evaluate leadership state with persistence and hysteresis;
7. create leadership episodes and handoff records; and
8. publish evidence packets, diagnostics, and research claim labels.

The initial Capital Engine is deterministic. Its final formula, weights, normalization, thresholds, and rebalance assumptions remain deferred and require later approval.

## 10. Sub-score separation

The Capital Engine keeps these analytical dimensions distinct:

- **Price sub-score:** trend, momentum, and relative strength; always a Demand Proxy.
- **Flow sub-score:** retains Observed Flow and Estimated Flow as separate components and never silently substitutes one for the other.
- **Breadth sub-score:** participation across eligible constituents using point-in-time membership; a Demand Proxy.
- **Participation sub-score:** volume, liquidity, options activity, and related market behavior; a Demand Proxy unless direct flow evidence exists.
- **Regime sub-score or context:** rates, yield curve, inflation, dollar, commodities, gold, credit, volatility, and broad market conditions.
- **Narrative sub-score:** only validated, timestamped structured features from approved text sources; not part of the initial implementation and never a free-form price forecast.

Each sub-score has its own version, coverage, uncertainty, and contribution. Reports must show them separately even if a later approved Rotation Score combines them.

## 11. Rotation leadership states

The architecture supports a versioned state vocabulary:

- `NOT_EVALUATED` — insufficient eligibility or freshness to evaluate;
- `NEUTRAL` — no approved leadership condition is met;
- `EMERGING` — evidence is strengthening but the approved leadership condition is not yet sustained;
- `LEADING` — the approved leadership condition is satisfied with required persistence;
- `CO_LEADING` — two or more sectors satisfy the co-leadership policy;
- `WEAKENING` — leadership evidence has deteriorated but the exit condition is not yet sustained; and
- `EXITED` — a previously leading episode has ended under the approved exit rule.

These state semantics are approved; exact thresholds, weights, and required durations remain deferred. `NOT_EVALUATED` and `DATA_INSUFFICIENT` must not be converted to `NEUTRAL`.

## 12. Hysteresis and persistence

Leadership must not oscillate merely because a score crosses a single boundary for one observation. A future state policy must use:

- distinct entry and exit conditions or an equivalent hysteresis mechanism;
- minimum persistence or confirmation rules;
- explicit handling of gaps, stale data, and market holidays;
- no retrospective rewriting of state using future confirmation; and
- a versioned record of provisional versus confirmed timestamps if confirmation requires later observations.

Exact thresholds and durations are not set by this Blueprint. They must be pre-registered, evaluated chronologically, and frozen for an approved research run.

## 13. Co-leadership

The system must permit co-leadership when evidence does not support a unique leader. It must not force an arbitrary winner through hidden tie-breaking.

A future co-leadership policy must define eligibility, score or evidence proximity, persistence, maximum scope if any, and exit behavior. Reports must identify every co-leader and preserve uncertainty. Co-leadership may overlap with regime transitions and must be represented in episode and handoff records.

## 14. Leadership episodes and handoff records

A leadership episode is a versioned interval during which a sector holds `LEADING` or `CO_LEADING` status under one frozen state policy. An episode record should include:

- episode ID, sector, policy version, state, start and end decision timestamps;
- first-observed and confirmed timestamps where different;
- trading-day duration;
- price and SPY-relative performance;
- separately reported Observed Flow, Estimated Flow, and Demand Proxy evidence;
- breadth, participation, regime, and narrative context;
- data coverage, confidence, claim label, and termination reason; and
- run and provenance identifiers.

A handoff record relates one or more weakening or exited episodes to one or more emerging or leading episodes. It records timing overlap, scope, lag, contemporaneous evidence, and confidence. It must not state that identical dollars moved from predecessor to successor without direct evidence.

## 15. Market Regime Engine

The Market Regime Engine provides separately versioned context using approved point-in-time inputs such as rates and yield-curve changes, inflation, dollar strength, oil and commodities, gold and gold miners, credit spreads, volatility, broad equity behavior, and liquidity conditions.

Regime context must not relabel a Demand Proxy as flow or conceal contradictory Capital Engine evidence. Initial regime logic should be deterministic and interpretable. Later regime-classification models require a separate experiment, walk-forward evaluation, and approval.

## 16. Machine-learning progression

MRIE introduces machine learning gradually:

1. deterministic indicators and explicit state rules;
2. naive and simple statistical baselines;
3. logistic-regression probability baselines;
4. only after demonstrated need, gradient boosting or XGBoost-equivalent models;
5. separately governed regime classification and transition-probability models.

Every added level must demonstrate stable incremental out-of-sample value over simpler baselines and retain traceability, calibration, documented failure modes, and reproducibility. A complex model is not promoted merely because it fits historical data better.

## 17. Chronological walk-forward testing

All performance claims use chronological walk-forward testing. Random train/test splits are prohibited for time-series performance claims.

Each fold defines training, validation, decision, and evaluation intervals. Preprocessing, feature selection, threshold selection, calibration, and hyperparameter tuning use only eligible training and validation data. Final holdout periods remain untouched until the experiment is frozen.

The 5-, 10-, 20-, and 60-trading-day relative-outperformance horizons are evaluated separately. Results report calibration, discrimination, stability, turnover, coverage, regime behavior, and comparison with naive and deterministic baselines. Failure to improve a baseline is a valid research result.

## 18. Purge, embargo, effective sample size, clustered inference, and block bootstrap

Overlapping labels and repeated observations create dependence that naive sample counts and standard errors can understate. Each experiment must address:

- **Purge:** remove training observations whose feature or label windows overlap a validation or test decision boundary.
- **Embargo:** impose a documented buffer after an evaluation interval before subsequent training observations become eligible when contamination could persist.
- **Effective sample size:** report an adjusted information count or comparable dependence-aware diagnostic rather than relying only on raw rows.
- **Clustered inference:** cluster uncertainty estimates at defensible units such as date, episode, sector, or regime when errors may be correlated.
- **Block bootstrap:** resample contiguous, appropriately sized time blocks when bootstrap inference is used; independent row resampling is not acceptable for dependent time series.

The purge width, embargo width, cluster definition, and block length must be justified, pre-registered, and included in the run manifest. These controls do not cure a leaky feature; leakage invalidates the experiment.

## 19. Shared target-policy requirement

All models and baselines compared within a research claim must use the same versioned target policy. The policy defines benchmark, return convention, horizons, entry and exit timestamps, calendar rules, data availability cutoff, sector universe, distributions, corporate actions, missing targets, overlapping labels, and any transaction or rebalance assumptions.

Targets must not be altered model by model to improve reported performance. A target-policy change creates a new experiment version and requires fresh pre-registration and evaluation.

## 20. Language models as structured feature extractors

Language models are not free-form price forecasters. Their role is to extract structured, timestamped, historically testable features from approved documents such as earnings calls, company guidance, Federal Reserve commentary, economic reports, analyst commentary, and financial news.

Each extraction retains document identity, publication and availability timestamps, source provenance, prompt, model and version, schema version, run metadata, validated structured output, uncertainty, and abstention status. Documents unavailable at the simulated decision time are excluded.

Source text, extracted facts, and downstream numeric features remain distinct. Extraction quality requires human-reviewed validation samples, chronological incremental-value testing, and human review before a language-derived observation becomes a consequential research conclusion. The LLM provider and extraction model remain deferred.

## 21. Separate Capital, Company, and Management engines

MRIE may eventually contain three independently evaluable engines:

1. **Capital Engine:** where capital evidence and demand are strengthening or weakening across sectors.
2. **Company Engine:** which companies within emerging sectors have improving point-in-time fundamentals, estimates, valuation, volume confirmation, and optional separately validated SEC corporate filing or federal contract-award evidence.
3. **Management Engine:** which management teams demonstrate execution through structured, traceable, point-in-time evidence.

Each engine produces independent evidence, version, confidence, claim labels, and diagnostics. A later agreement layer must preserve disagreements and missing evidence. Agreement may identify a stronger research candidate but is not an execution instruction.

## 22. Research claim labels

Every material research claim must carry one of these labels:

- **`VERIFIED`:** Direct source evidence and required validation checks support the stated fact within the identified scope and cutoff. This is not a guarantee of future outcomes.
- **`BELIEVED`:** Multiple governed evidence sources support the conclusion, but material uncertainty or interpretation remains.
- **`INFERRED`:** A documented calculation, proxy, or model implies the conclusion; the underlying fact is not directly observed.
- **`NOT_VERIFIED`:** The claim has not passed the evidence or validation standard and must not be presented as established.
- **`DATA_INSUFFICIENT`:** Available, eligible data cannot support a responsible conclusion.

Labels must be based on documented evidence rules, not writing tone. A `DATA_INSUFFICIENT` result must not be silently converted into a neutral or zero score.

## 23. Experiment IDs, pre-registration, freeze rules, and invalidation

Every consequential experiment receives a unique experiment ID and version before final evaluation. Pre-registration records:

- research question and hypothesis;
- eligible universe and dates;
- source snapshots and availability rules;
- features, labels, target policy, baselines, and model family;
- train, validation, purge, embargo, and holdout design;
- metrics, subgroup and regime analyses, and success criteria;
- statistical inference plan; and
- invalidation and stopping conditions.

Once the final evaluation begins, the experiment is frozen. Changes to data, features, labels, preprocessing, targets, thresholds, models, evaluation windows, metrics, or exclusions require a new experiment version. Exploratory work may continue under a new ID but may not overwrite the frozen plan.

An experiment is invalidated by material leakage, future information, untracked data revision, broken provenance, post-hoc holdout tuning, target-policy mismatch, corrupted or stale inputs, unapproved source use, or failure of a pre-registered critical test. Invalid runs remain auditable and are labeled invalid; they are not deleted or presented as valid evidence.

## 24. Run manifests and atomic provenance

Every material data build, feature build, backtest, model fit, prediction, state reconstruction, or report requires a run manifest. The manifest binds an atomic provenance set:

- run and experiment IDs;
- start, completion, and data-cutoff timestamps;
- code identity;
- configuration identity and frozen values;
- dependency lock identity;
- source acquisition manifest and immutable data snapshot IDs;
- schema and database migration versions;
- feature, target-policy, state-policy, scoring, and model versions;
- model artifact identity and deterministic seeds where applicable;
- environment and command identity;
- validation outcomes, freshness status, warnings, and claim eligibility; and
- output identities and checksums.

The manifest and outputs must become visible atomically or be marked incomplete. A partial run, missing manifest, or mismatched code/config/data/model identity cannot support a verified research claim.

At the authorized root, atomic visibility of a snapshot is achieved by
create-once publication of the snapshot manifest after every referenced payload
and prerequisite manifest has been re-verified by content hash; a reader-writable
database row, marker, or pathname is never publication authority. Under ADR 0011
the residual same-account hard-link alias window between final validation and
commit is an accepted, labeled limitation.

If an optional sealed evidence generation under ADR 0010 is ever implemented,
atomic visibility occurs only at protected activation event `L`. The activation
attestation binds the whole-image identity, generation manifest, exact inner
evidence graph, storage/volume identities, read-only verification result,
code/configuration identity, and activation ID. The host-image guard,
virtual-disk handle, mounted-volume identity, and inner evidence guards remain
live through `L`. A crash before `L` never implies an active generation; a
generation observed at or after `L` requires complete revalidation before
consequential use.

## 25. Testing strategy

MRIE's future test framework includes:

- unit tests for formulas, state transitions, calendars, and identifiers;
- schema, range, uniqueness, completeness, and chronology tests;
- temporal and leakage tests for feature, label, revision, and universe availability;
- property tests for selected invariants such as partition independence, idempotence, and no future timestamps;
- integration tests across bronze, silver, gold, warehouse, engine, and report boundaries;
- migration tests and backward-compatibility checks;
- reproducibility tests using frozen manifests and seeds;
- negative policy tests that reject forbidden political data, category conflation, and escaped project paths;
- stale-data, partial-write, restart, and recovery tests; and
- acceptance tests tied to phase exit criteria.

Tests must verify that Observed Flow, Estimated Flow, and Demand Proxy cannot be silently conflated and that `DATA_INSUFFICIENT` cannot be treated as positive or neutral evidence.

## 26. Operational reliability and stale-data failure

Every future pipeline must expose freshness, coverage, last successful stage, and data cutoff. Stale, partial, missing, conflicting, or schema-invalid inputs must produce a visible failure or `DATA_INSUFFICIENT`; the system must not silently publish an old result as current.

Writes to datasets, manifests, model artifacts, state histories, and reports must use atomic or recoverable publication patterns. Reruns with the same frozen inputs and configuration should be idempotent. Retries must not duplicate observations or episodes.

Sealed evidence operations must expose independent operator-visible state axes:
lifecycle (`ABSENT`, `BUILDING`, `QUIESCED`, `SEALED_UNPUBLISHED`,
`VERIFIED_READ_ONLY`, `PUBLISHING`, `ACTIVE`, `QUARANTINED`); crash state
(`NONE`, `PRE_L_ABORT`, `LINEARIZATION_UNKNOWN`,
`POST_L_REVALIDATION_REQUIRED`, `RECOVERED_ACTIVE`, `RECOVERY_CONFLICT`);
runtime residue (`NONE` or explicit `ATTACHED_IMAGE`, `MOUNT_PATH`, `LIVE_CHILD`,
`IDENTITY_UNVERIFIED` flags); retention (`REMOVED`, `PASSIVE_PRESERVED`,
`QUARANTINED`); and eligibility (`INELIGIBLE`, `REVALIDATION_REQUIRED`,
`ACTIVE_VERIFIED`, `DATA_INSUFFICIENT`). Passive preserved artifacts are not
live residue. Any live or identity-unverified residue fails closed and forbids
automatic repair, deletion, mounting, reuse, or promotion. Startup and recovery
are non-mutating until a separately authorized, identity-bound operator action.

Operational monitoring, orchestration, dashboards, alerts, and scheduled work belong to later approval-gated phases. No such capability is implemented or authorized by this Blueprint.

## 27. Security and secrets

Future secrets must be project-specific, least-privileged, excluded from version control, and loaded through the approved settings boundary using `MRIE_`-prefixed environment variables. Secrets must not appear in source, configuration committed to the repository, command output, logs, manifests, reports, tests, or model artifacts.

All resolved filesystem paths must be checked against the authorized root. External hosts and source access must be explicitly approved and attributable. Logs use structured fields and redact sensitive values. Another project's credentials or configuration must never be reused.

## 28. Backups and recovery

Backup and recovery remain future, approval-gated operational capabilities. Their design must cover immutable Parquet partitions, DuckDB warehouse state, migrations, configuration, manifests, reports, and model artifacts without creating shared dependencies on another project.

Backups must record scope, provenance, encryption and access policy where applicable, retention, and compatibility. Recovery must restore to an isolated MRIE location, validate checksums and migrations, reconcile DuckDB with immutable data manifests, and prove that a known research run can be reproduced. Recovery testing must occur before backups are treated as reliable.

## 29. Approval-gated roadmap

The canonical project phases are:

1. **Phase 0 — Governance Foundation**
2. **Phase 1 — Reproducible Engineering Foundation**
3. **Phase 2 — Data Requirements and Source Evaluation**
4. **Phase 3 — Minimal Market-Data Pipeline**
5. **Phase 4 — Deterministic Rotation Baseline**
6. **Phase 5 — Six-Month Rotation Reconstruction**
7. **Phase 6 — Rotation Score v1**
8. **Phase 7 — Walk-Forward Probability Baselines**
9. **Phase 8 — Governed Narrative Features**
10. **Phase 9 — Company and Management Engines**
11. **Phase 10 — Advanced Model Research**
12. **Phase 11 — Operational Research Product**

Architecture Blueprint v1.1 supersedes Architecture Blueprint v1.0, including its prior phase numbering.

On August 20, 2026, Phase 0 was the only authorized phase and Blueprint v1.1 alignment was its final task. Current operational authorization is maintained in [`CURRENT_PHASE.md`](CURRENT_PHASE.md). Approval of a phase or checkpoint does not automatically authorize later phases or other checkpoints.

## 30. Governing principle

> MRIE must be able to explain not only what it believes, but exactly what data, code, assumptions, and historical information were available when that belief was formed.
