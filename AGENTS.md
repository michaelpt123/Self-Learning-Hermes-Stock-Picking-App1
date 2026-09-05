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

Operational authorization is maintained in [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md). **Phase 1 — Reproducible Engineering Foundation** and **Phase 2 — Data Requirements and Source Evaluation** are complete, accepted, and closed. Phase 2 Checkpoints 2A, 2B, 2C, and 2D are complete and accepted; the accepted Checkpoint 2D completion-candidate commit is `4819c78e0edbaaa4e80943e48f8856270d908cfc`. **The initial Phase 3, Checkpoint 3A candidate and corrective implementation `8246a5dadf3203cb641a3596b97ce6de003a8358` were independently rejected. Checkpoint 3A is complete, accepted, and closed. The accepted second corrective implementation is `b0a387e4d73de62280d21da4a9eb7fe4b359de87`, supported by final evidence commit `64cb63b97ab66b082fae749dae3e8c3238ca75d2`. The final-review bundle was independently approved with no remaining P1, P2, or P3 findings, and the user explicitly accepted the corrected candidate on August 30, 2026. On August 30, 2026, the user then authorized Checkpoint 3B's governed one-time Yahoo/yfinance initial backfill. Checkpoint 3B implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` passed its clean gate, and the one authorized command completed successfully for the frozen 19 instruments and exactly 400 sessions. That attempt is consumed. Implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` and evidence commit `5f5d60c679547fb1f6b4874344ff25caaac5210d` were independently rejected on August 31, 2026 for one P1 COMPLETE-snapshot publication race. Corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` and evidence commit `e43167770224b08466c8d32fe522bb4bd4be071e` were then independently rejected for two P1 and three P3 findings. The one disposable synthetic fixed-VHDX/NTFS host prototype authorized by ADR 0009 completed at harness commit `2365eda2528b53655a7151d6c5bd1aa51545c6cb` with disposition `PARTIAL / HOST_PROOF_INCOMPLETE`; that authorization is consumed and the hard-link P1 remains open. The user-authorized bounded offline reliability/governance pass completed at final tested identity `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`, correcting the confirmed retry/failure-evidence defect and the named future-live `ws_connect`, crumb, critical-read, Git-preflight, and terminal-record boundaries. Its boundary-safe clean gate passed with 710 tests, seven documented skips, nine deliberate no-raw deselections, and statement/branch/combined coverage of 94.47%/90.04%/93.42%. ADR 0010 selects the generation-scoped fixed-VHDX/inner-NTFS production architecture, protected activation event `L`, separated authority, and operator-visible recovery states. The pass accessed no historical raw evidence or marker and created no replacement candidate. The subsequent bounded synthetic-only ADR 0010 implementation gate concluded `FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION`: production-shaped source and focused synthetic tests passed, but executable Windows evidence proved that a retained directory handle does not prevent same-account namespace rename through a Reader-controlled ancestor. The `-Mode Run` regression reached only the controller authority preflight; both host entry paths block before elevation or mutation. Host containment and recovery remain `NOT_PROVEN`, the hard-link P1 remains open, and a future run requires separate authority for a protected Custodian-owned ancestor chain, parent ACL and surviving-handle control, distinct roles where required, and end-to-end pathname-containment proof. Historical raw and marker access, network use, acquisition, historical or real activation, historical replication, migrations, new identities/services/tasks/drivers/features/dependencies, reboot, later checkpoints, and a replacement candidate remain unauthorized. Checkpoint 3B is rejected and unaccepted, no replacement candidate exists, and no implementation checkpoint is active.** Checkpoints 3C–3D remain unauthorized. Vendor-inquiry follow-up using the accepted questions for Alpha Vantage, EODHD, and Massive/ETF Global is separately authorized and limited to preserving and evaluating replies. A manual, private, project-local portfolio-context record based only on holdings and thesis information explicitly supplied by the user is also separately authorized as a non-implementation activity. ADR 0008 records the user's separate governance decision selecting Yahoo/yfinance as a provisional core EOD source while accepting unresolved licensing and revised-history risks.

The separately authorized Stage A protected-namespace readiness audit is complete and closed at corrected implementation `164a4831a306ef874873baa806bf471a10f39182` with disposition `NOT_READY / BROAD_PRINCIPAL_DANGEROUS_ALLOW`; its host-metadata attempt is consumed. The subsequent user-authorized design-only protected-root relocation pass is complete. [`docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md`](docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md) concludes `CONDITIONALLY_FEASIBLE`, and the user accepted its whole-project MRIE-dedicated local fixed-NTFS volume target class at R0 on September 2, 2026. The bounded discovery authorized in [`docs/manifests/phase3b_candidate_volume_discovery_authorization.md`](docs/manifests/phase3b_candidate_volume_discovery_authorization.md) is complete: no eligible volume was visible to the authorized non-elevated inspection. Disk 0 is the live fully allocated Windows system disk; Disk 1 / `E:` is removable FAT32 media with used space; and `D:` is optical. The selected path is a new physically separate internal SSD dedicated in full to MRIE, preferably 1 TB, with the exact device absent and therefore `DATA_INSUFFICIENT / CANDIDATE_DEVICE_ABSENT` for R1/R2. Exact evidence is in [`docs/manifests/phase3b_candidate_volume_discovery_outcome.md`](docs/manifests/phase3b_candidate_volume_discovery_outcome.md). The authorized project root remains `C:\Projects\Market Rotation Intelligence Engine`. Further host inspection, child enumeration, outside-root content access, historical raw/marker or private-artifact access, elevation, host mutation, provisioning, post-provision readiness, roles, synthetic reproof, reboot proof, migration inventory, pre-cutover independent review/freeze, source-root quarantine, full-root cutover, retained-source disposition, later checkpoints, and replacement-candidate work remain unauthorized.

The user subsequently declared that the entire computer is dedicated to MRIE and explicitly authorized one design-only, non-mutating same-disk partition feasibility pass for exact Disk 0 and `C:` under [`docs/manifests/phase3b_same_disk_partition_feasibility_authorization.md`](docs/manifests/phase3b_same_disk_partition_feasibility_authorization.md). That pass is complete with disposition `CONDITIONALLY_FEASIBLE_STEADY_STATE / DATA_INSUFFICIENT_FOR_SHRINK_READINESS / ELEVATED_READ_ONLY_PREFLIGHT_REQUIRED`. A new partition can plausibly supply the separate NTFS namespace and cross-volume hard-link boundary, but the non-elevated token could not read the supported shrink range, encryption, recovery, dirty-bit, or shadow-storage facts. Exact evidence is in [`docs/manifests/phase3b_same_disk_partition_feasibility_outcome.md`](docs/manifests/phase3b_same_disk_partition_feasibility_outcome.md). The pass issued no intentional or in-scope mutation command; incidental operating-system logging, telemetry, cache, prefetch, or audit effects were not evaluated. Its authority is consumed. The current root remains sole authority; the separate-SSD direction remains governing pending a later reviewed amendment. Further inspection, elevation, shrinking, partition/volume creation, formatting, drive-letter or ACL/owner change, historical/private access, network use, migration, cutover, Stage B, later checkpoints, and replacement-candidate work remain unauthorized.

The user then explicitly authorized one elevated read-only preflight for exact Disk 0 and `C:` under [`docs/manifests/phase3b_same_disk_elevated_readonly_preflight_authorization.md`](docs/manifests/phase3b_same_disk_elevated_readonly_preflight_authorization.md). The precise read-only authorization controlled over the user's preceding broad willingness to permit disk changes. Reviewed implementation `7f5f30553758c216951da65721a7b85155215486` and execution-freeze commit `b425c06d04a0df722adfc60f44db92cbebc86abc` armed and consumed the one attempt before UAC. Windows reported that elevated process creation was cancelled; no child started, no authenticated query-start frame existed, and no Disk 0 or `C:` metadata query ran. Exact disposition is in [`docs/manifests/phase3b_same_disk_elevated_readonly_preflight_outcome.md`](docs/manifests/phase3b_same_disk_elevated_readonly_preflight_outcome.md): `NOT_EXECUTED / UAC_CANCELLED / NO_QUERY / AUTHORITY_CONSUMED`. The attempt is closed and no retry or further host inspection is authorized. No disk, filesystem, ACL, configuration, historical/private, network, VHDX, migration, cutover, Stage B, later-checkpoint, or other mutation is authorized. Restore-point sufficiency is `BELIEVED`, not `VERIFIED`, and cannot replace a later backup/recovery gate.

On September 2, 2026, the user separately authorized fresh replacement attempt `11c41546728a42e5943169585340559f` for the same exact Disk 0 and `C:` elevated read-only preflight, and on September 3 expressly supplemented it with read-only Disk 0 physical-disk health and storage-reliability metadata. The combined authority is [`docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_authorization.md`](docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_authorization.md). The byte-identical payload and minimally rebound launcher are frozen at commit `d4d74fdd7987b36803025cdccaf734d312064fe7` after three independent no-finding reviews. [`docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_execution_freeze.md`](docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_execution_freeze.md) arms and consumes only this fresh attempt before UAC. Only its exact hash-verified, one-read, in-memory launcher invocation may proceed once; no outcome restores retry authority. The prior cancelled attempt remains closed. No mutation, other elevation or host inspection, historical/private/marker access, network use, VHDX operation, migration, cutover, Stage B, later checkpoint, or replacement-candidate work is authorized.

That exact replacement invocation then returned `NOT_EXECUTED / UAC_CANCELLED / NO_QUERY / AUTHORITY_CONSUMED`: Windows cancelled elevated process creation, no child started, no authenticated frame existed, and no Disk 0 or `C:` query ran. Exact evidence is in the 5,129-byte [`docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_outcome.md`](docs/manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_outcome.md), SHA-256 `E727B62FB013C7521672D84B537133C1D66C3ACED40DA91D152156B95B01D644`. This later outcome supersedes the preceding proceed state operationally. The replacement is closed; no retry, further host inspection, or mutation is authorized.

On September 4, 2026, after physically installing the separately purchased Samsung 990 PRO 1 TB NVMe SSD, the user explicitly authorized a reviewed provisioning-readiness audit and expressly reserved initialization and security configuration for a separate later authorization. Exact scope is [`docs/manifests/phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md`](docs/manifests/phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md). The preliminary compatibility observation supplies a fail-closed R1A selector—current volatile Disk 1, friendly name `Samsung SSD 990 PRO 1TB`, firmware `8B2QJXD7`, NVMe, nominal 1 TB, RAW, zero partitions, neither boot nor system, basic health OK—but Disk 1/model/capacity are not authoritative identity. One non-elevated identity-only read may bind and barrier-revalidate the exact serial, hardware unique ID, physical path, PnP/native identity, object ID, and exact byte size. This identity-only bootstrap narrowly supersedes R1's literal pre-inspection ordering only to resolve exact hardware identity; its authority is consumed at the first storage-identity query and grants no retry. Only after those identifiers are added here and to `docs/CURRENT_PHASE.md` and independently reviewed may one bounded non-mutating R2 audit inspect that exact `NONAUTHORITATIVE / CREATE_NEW` candidate; R2 authority is likewise consumed at its first storage query. Zero/multiple matches, drift, ambiguity, or unavailable identity closes the pass fail-closed. The proposed absent destination is a whole-device GPT layout with one aligned Microsoft Basic Data partition, NTFS/4 KiB, label `MRIE_SECURE`, provisional alias `M:`, and candidate path `M:\Market Rotation Intelligence Engine`. The current `C:\Projects\Market Rotation Intelligence Engine` root remains sole authority. R3 initialization/partition/format/letter/root/security changes, elevation, historical/private access, network use, migration, Stage B, later checkpoints, and every other mutation remain unauthorized.

R1A attempt `899834234d66425eaa7d56ee2c024e88` is frozen at implementation commit `693b57ce44d2cfdc6bc19aeb33dc15cdb49911a4`, binder SHA-256 `9277949BF6021615C9E9F81A5EC5E0DAAF6008624A831C88A9B38D790A9C20CE`, with 10 focused tests passing and fresh exact-commit review reporting no P1, P2, or P3 findings. [`docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_execution_freeze.md`](docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_execution_freeze.md) sets the attempt to `ARMED / AUTHORITY_CONSUMED` before the one exact verified-memory, Windows PowerShell 5.1 invocation. Cancellation, preflight failure, incomplete evidence, or any other result cannot restore retry authority. No R2 or R3 action is implied.

That exact invocation then returned `NOT_EXECUTED / TOKEN_GATE_IMPLEMENTATION_DEFECT / NO_STORAGE_QUERY / AUTHORITY_CONSUMED`. The token observation positively showed a non-Administrator, non-SYSTEM, Medium-integrity (`S-1-16-8192`) effective token, but the binder's required-property validator did not recognize keys in the ordered dictionary that held that evidence and returned `TOKEN_ADMIN_STATE_MISSING`. It stopped with `query_started=false` before every storage-provider query; no SSD identity was acquired and both identity barriers are null. Exact evidence is in [`docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_outcome.md`](docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_outcome.md). The execution freeze controls over the script's internal pre-query `authority_consumed=false`; attempt `899834234d66425eaa7d56ee2c024e88` remains consumed and permanently closed. An offline correction and synthetic regression may be prepared, but no corrected/replacement query, R2 audit, R3 initialization/security action, or other host inspection/mutation is authorized without fresh exact authority.

The ordered-dictionary defect is corrected and independently reviewed offline at commit `89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`; the 24,992-byte binder SHA-256 is `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`. The validator now handles `IDictionary` keys before adapted properties while preserving null rejection and strict Boolean typing. Eleven focused tests, Ruff, formatting, diff checks, and a DefineOnly current-token validation passed; two fresh reviews found no P1, P2, or P3 issue. Exact evidence is [`docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_correction.md`](docs/manifests/phase3b_new_internal_ssd_r1a_identity_binding_correction.md). This correction grants no execution authority. A fresh exact user authorization, new attempt ID, pre-consumed execution freeze, and final review are required before one corrected replacement identity query. R2 and R3 remain blocked/unauthorized.

The user then supplied that fresh exact authority for R1A replacement attempt `1049e1bfbf8748229d1fa376ee45c8fb` and, only after a successful result plus canonical exact-identity freeze and independent review, one already-scoped non-elevated read-only R2 audit. Exact scope is [`docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_authorization.md`](docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_authorization.md). The replacement is bound exclusively to corrected implementation `89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`, the exact 24,992-byte binder SHA-256 `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`, the existing fail-closed preliminary selector, current-token non-elevated execution, a new exact execution freeze, and no retry. It does not revive closed attempt `899834234d66425eaa7d56ee2c024e88`. Initialization, partitioning, formatting, drive-letter assignment, root creation, security/ACL/owner/account changes, elevation, content/raw-sector/historical/private access, network use, migration, Stage B, R3, and every other mutation remain unauthorized.

Replacement attempt `1049e1bfbf8748229d1fa376ee45c8fb` is now frozen `ARMED / AUTHORITY_CONSUMED` before invocation by [`docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_execution_freeze.md`](docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_execution_freeze.md). It binds authorization commit `03eb716721e54b81653c2edb054f84faacb205ca`, corrected implementation `89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`, exact binder hash `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`, Windows PowerShell `5.1.26100.9168`, the one-read verified-memory invocation, 11 passing tests, and two fresh no-finding reviews. No cancellation or result restores retry authority. Only `READY_FOR_R1B_FREEZE` can permit canonical identity preservation/review; it cannot permit R2 execution in the same invocation or any R3 action.

That exact replacement invocation then returned `DATA_INSUFFICIENT / PNP_LOCATION_PATH_MISSING / IDENTITY_UNBOUND / AUTHORITY_CONSUMED`. The non-elevated token gate passed and the authorized R1A identity metadata query began, but Windows returned no PnP location path, so the binder stopped before its first identity barrier. Both barriers are null, no exact SSD identity is bound, and no substantive R2 query or mutation occurred. Exact evidence is in [`docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_outcome.md`](docs/manifests/phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_outcome.md). The attempt is permanently closed. Because R1A did not succeed, the conditional R2 authority did not become operative. No retry, alternate identity query, R2, R3, initialization, partitioning, formatting, drive-letter or security change, elevation, content access, network use, or migration is authorized.

The user then expressly replaced that stop state for the installed-SSD task with completion authority recorded in [`docs/manifests/phase3b_new_internal_ssd_provisioning_and_security_completion_authorization.md`](docs/manifests/phase3b_new_internal_ssd_provisioning_and_security_completion_authorization.md). It authorizes efficient repeated read-only identity/readiness checks with PnP location treated as optional corroboration, followed by one guarded elevated provisioning workflow and post-provision verification for only the unique internal Samsung 990 PRO 1 TB NVMe target. The allowed end state is GPT, one maximum-size NTFS/4 KiB partition, label `MRIE_SECURE`, alias `M:`, and protected non-authoritative candidate root `M:\Market Rotation Intelligence Engine`, with the current user as practical Custodian plus `SYSTEM` and `BUILTIN\Administrators`. Disk 0/`C:`, removable/USB and optical devices are forbidden targets. The current root remains authoritative; current-project or historical/private content access, migration, cutover, network use, later checkpoints, and Checkpoint 3B acceptance remain outside this task.

The practical read-only readiness audit then returned `READY_TO_PROVISION_NEW`. The exact target is Samsung serial `0025_3845_6141_9547.`, unique ID `eui.0025384561419547`, exact size `1000204886016` bytes, NVMe, firmware `8B2QJXD7`, and provider-qualified path/PnP/physical identity recorded in [`docs/manifests/phase3b_new_internal_ssd_practical_readiness_outcome.md`](docs/manifests/phase3b_new_internal_ssd_practical_readiness_outcome.md). Three observations reconciled. It is Disk 1 only as a volatile alias, RAW, zero-partition, healthy/online, non-boot/non-system, unassociated with a volume, configured/non-primordial pool, virtual disk, job, or prohibited role. Disk 0 is the distinct SATA Windows system disk and Disk 2 the distinct PNY USB device; both are forbidden. `M:`, `MRIE_SECURE`, and the proposed root are absent. PnP location is blank but optional; the independent stable identities and Get-Disk physical location reconcile. Provisioning may proceed only after the exact elevated pre-mutation guard passes.

The later exact replacement run passed UAC and all pre-mutation gates, completed only `INITIALIZE_GPT`, and stopped safely when Windows automatically created its standard Microsoft Reserved partition. The Samsung became exact GPT disk GUID `{95efed31-6b17-4f6c-b270-d16290a97db1}` with one no-letter/no-volume MSR partition, GUID `{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}`, offset `17408`, size `16759808`. Exact disposition is in [`docs/manifests/phase3b_new_internal_ssd_provisioning_replacement_outcome.md`](docs/manifests/phase3b_new_internal_ssd_provisioning_replacement_outcome.md). The first immutable runtime result is 7,279 bytes at SHA-256 `82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6`.

The user then authorized one elevated invocation of the exact 45,162-byte continuation SHA-256 `9D1F282C5353CC59921E767365C4D79859B7EF9A5D07FE636C23C5A3D7AD3D82`. Attempt `fc897a12891e4a48a6abbd3565409cb5` passed UAC and all barriers and completed the maximum-size Basic Data partition, NTFS/4 KiB format, `MRIE_SECURE`, protected volume-root ACL, and exact `M:` assignment. It stopped only when Windows PowerShell rejected `New-Item` creation through the canonical volume-GUID child path. Exact disposition is in [`docs/manifests/phase3b_new_internal_ssd_provisioning_continuation_outcome.md`](docs/manifests/phase3b_new_internal_ssd_provisioning_continuation_outcome.md): `PARTIAL_MUTATION_REQUIRES_REVIEW / STORAGE_AND_VOLUME_ROOT_SECURITY_COMPLETE / CANDIDATE_FILESYSTEM_COMPLETION_REQUIRED`. The second immutable result is 9,495 bytes at SHA-256 `CB0A0DB42E9FBB68FC29E10E59DB54A86B6C8E2E97CD8AA55D9C61183FF731DF`. The exact candidate directory and marker remain absent; Disk 0 and USB Disk 2 remain unchanged forbidden targets.

A separate non-elevated filesystem-only finish was frozen at implementation `3eb88b4d7ac32cbc178fae8d0ca5675f61257f08`, 47,792 bytes, SHA-256 `6729FC3E9C2A4E910F38B848A39FA9BFCECAE74EC728881BEA26150274CD9838`. It has no storage-level mutator and could only create the candidate directory through the multiply bound `M:` namespace, verify it through the permanent volume identity, protect that directory's exact three-ACE ACL, create the no-replace non-authoritative marker, and verify the complete result. Its corrected live Plan returned `READY_TO_FINISH_CANDIDATE_ROOT`; 25 combined focused tests and final independent review passed with no P1/P2 finding. The user explicitly authorized one exact invocation in [`docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_authorization.md`](docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_authorization.md). Attempt `052edb2935aa4ee690a8c28cc1c42bfa` completed all three operations non-elevated and passed its in-run and subsequent read-only verification. Exact disposition is [`docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_outcome.md`](docs/manifests/phase3b_new_internal_ssd_candidate_root_finish_outcome.md): `COMPLETED / CANDIDATE_ROOT_FINISHED_AND_VERIFIED / NONAUTHORITATIVE`. Its 13,908-byte runtime result SHA-256 is `008C1A73C2A8043477DDDA7620300DC8999D1C87EB7E422EAA5106BBF36E77DA`; its 1,133-byte marker SHA-256 is `A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18`. The candidate exists at `M:\Market Rotation Intelligence Engine` with its protected ACL, but the `C:` root remains sole authority. The attempt is closed. No elevation, further storage/security mutation, project-content access, migration, cutover, Stage B, later checkpoint, or replacement-candidate work is authorized.

The user then instructed Codex to continue with the immediately recommended read-only post-provision step. [`docs/manifests/phase3b_r4_post_provision_readiness_audit_authorization.md`](docs/manifests/phase3b_r4_post_provision_readiness_audit_authorization.md) therefore activates only R4. Project-local R4 audit implementation, tests, review, and repeated corrected current-token non-elevated read-only observations may cover the exact Samsung/candidate native identities, aliases, filesystem properties, immediate-child names/metadata, exact candidate marker content, owner/DACL and readable SACL/mandatory-label state, conservative access implications, the named practical co-controllers, and narrowly scoped referencing process/handle/mapping state. R4 may not enable privileges, elevate, remediate or mutate anything, read other candidate/current/historical/private content, create roles or a trusted runtime, use the network, migrate, cut over, run Stage B, begin R5 or a later checkpoint, or create/accept a replacement candidate. Any `NOT_READY`, `DATA_INSUFFICIENT`, ambiguity, missing required fact, or need for mutation stops.

R4 then stopped at its first dispositive dedicated-use check. One preserved current-token, effective-Administrator-refused, non-recursive observation of the declared R3-bound permanent volume-GUID path returned the expected candidate-directory name and `System Volume Information` plus one unapproved 56-byte `.dropbox.device` file. It did not separately measure token elevation type/integrity or re-prove native volume/root identity. No child content or marker was read and no intentional mutation command was issued. [`docs/manifests/phase3b_r4_post_provision_readiness_audit_outcome.md`](docs/manifests/phase3b_r4_post_provision_readiness_audit_outcome.md) records `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP`; all later R4 gates are explicitly unevaluated rather than implied to pass. R4 is closed. No file inspection/deletion, Dropbox inspection/configuration, remediation, further candidate inspection, R4 rerun, R5, migration, cutover, Stage B, later checkpoint, or replacement-candidate work is authorized. The `C:` root remains sole authority.

The user then explicitly authorized the narrow remediation and conditional fresh R4 sequence in [`docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_authorization.md`](docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_authorization.md). It permits project-local reviewed implementation; one frozen, project-local, newly created disposable NTFS fixture with its own exact ACL/create/cleanup scope and an independent propagation-detection negative control, never on `M:`; non-elevated metadata-only binding of the exact Samsung/volume/root/56-byte entry; process/service identity metadata only through frozen exact Dropbox/dbx selectors and without command lines, configuration, databases, executable bytes, or user content; exact effective-token evidence for every matched running source process; one independently reviewed, single-application, DACL-only descriptor on the exact volume-root handle only after the fixture proves the selected handle-bound operation and restrictive share modes do not rewrite child ACLs and do reject conflicting root/target operations; root-only FullControl for `SYSTEM`/Administrators and root-only `0x001200A9` read/list/traverse for the Custodian; deletion only of the retained identity-bound `M:\.dropbox.device`; post-remediation verification; and then one conditional fresh read-only R4 audit in the same frozen authority-consuming attempt. The attempt must be committed `ARMED / AUTHORITY_CONSUMED` before the first fixture operation or live target/source query, and any fixture failure consumes it. The owner/group/SACL and child DACLs may not be changed; exact candidate owner/group/DACL/control bytes and native identity must reconcile before/after. Observable owner+group+DACL+control evidence may be hashed, but no unavailable SACL read/hash is claimed. It does not claim the parent descriptor revokes deletion granted by a protected child's own DACL or prevents a same-SID owner from deliberately rewriting the ACL. Exact process/service/token/scoped-handle scans must reconcile immediately before and after the DACL change and before deletion; changed, matching, unknown, or uninspectable mutation-capable state stops before the DACL or in a safe partial state before deletion because an already-granted handle can survive the DACL change. No process or service action is authorized, and no file content may be read except the exact candidate marker during fresh R4. UAC/elevation, global application/service/startup/registry change, other host deletion/content access, network use, R5, migration, cutover, Stage B, later checkpoint, and replacement-candidate work remain unauthorized. The `C:` root remains sole authority.

The accepted Phase 2 record defines end-of-day analysis, future daily end-of-day plus weekly-summary delivery, a Demand Proxy-first baseline, explainable research leads, later ETF-flow evidence after source approval, source-neutral contracts, a 400-session core requirement, separate breadth and Estimated Flow gates, and Phase 3 Checkpoints 3A–3D. ADR 0008 narrowly supersedes ADR 0007's licensing and transparent-correction disqualification for Yahoo/yfinance's provisional core EOD role. The accepted Checkpoint 3A foundation provides the Yahoo/yfinance source mapping, governed network-disabled configuration, typed synthetic-only client/parser/retry/pagination/manifest/immutable-write foundation, the exact `yfinance==1.7.0` dependency and resolver-required transitives, an exact hash-pinned lock, project-local dependency installation, and adversarial synthetic tests. Both prior candidates and their rejections remain preserved in the correction records; acceptance is recorded in [`docs/manifests/phase3a_acceptance.md`](docs/manifests/phase3a_acceptance.md). Checkpoint 3B used its minimum live-boundary change for one explicit, governed Yahoo/yfinance initial backfill: exactly the frozen 19 instruments; exactly 400 valid sessions through cutoff `2026-08-28`; lossless source-aligned immutable raw payloads; request, source, run, quality, and snapshot evidence; and fail-closed all-instrument completeness. The acquired history is labeled `LATEST_REVISED_HISTORY`, every MRIE-received version must remain immutable, and later overlap changes must append rather than overwrite. The one-shot attempt is consumed, and no account, credential, Yahoo login, additional Yahoo access, rerun, alternate provider, scheduler, automatic recurring retrieval, import from another project, Migration 2, normalized silver publication, breadth input, ETF flow, macro data, market feature, rotation calculation, score, model, report, dashboard, alert, brokerage connection, or trade execution is authorized. Checkpoints 3C–3D and Phases 4–11 require separate explicit user authorization.

## 14. New-task continuity

At the start of a new MRIE task, read [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md) after this file and before acting. It is the maintained operational handoff summary. Canonical governance, accepted manifests, `docs/CURRENT_PHASE.md`, and the append-only timeline take precedence if a discrepancy exists.

## 15. User-facing response preference

- Include an America/New_York date/time stamp in every user-facing commentary and final reply.
- State the recommended model and reasoning effort for the current or next action. Calibrate cost to risk: use a lower-cost model/effort for simple status or governance recording, and recommend GPT-5.6 Sol with high or ultra effort for security-critical host, storage, privilege, destructive-target, migration, or final-review work.
