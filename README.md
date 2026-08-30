# Market Rotation Intelligence Engine

Market Rotation Intelligence Engine (MRIE) is an independent market-research and investment-intelligence project. Its central question is:

> Where is investment capital beginning to move before sector leadership becomes obvious?

MRIE is intended to identify sector rotation, capital migration, emerging and weakening leadership, market regimes, cross-asset confirmation, and eventually individual research candidates within emerging sectors. It is a decision-support system—not a brokerage integration, trade-execution service, autonomous trading system, or promise of investment performance.

## Current status

MRIE **Phase 1 — Reproducible Engineering Foundation** and **Phase 2 — Data Requirements and Source Evaluation** are complete, accepted, and closed. **Phase 3 — Minimal Market-Data Pipeline, Checkpoint 3A** is implemented as a completion candidate awaiting independent review and explicit acceptance, as recorded in [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md). No implementation checkpoint is active; Checkpoints 3B–3D remain unauthorized.

Architecture Blueprint v1.1 remains the approved governing architecture. The Phase 0 governance baseline is frozen in `docs/manifests/phase0_governance_v1.1.sha256` and the initial Git commit.

Checkpoint 1B provides validated project-local configuration, fail-closed path containment, optional structured logging, and a read-only engineering doctor. Checkpoint 1C provides the local DuckDB warehouse, migrations, foundational point-in-time schema, and transaction tests. Checkpoint 1D cleanly reproduced the canonical environment and passed independent review of the consolidated quality, security, secret, doctor, and warehouse gates. Checkpoint 3A adds only a network-disabled, synthetic-testable Yahoo/yfinance adapter foundation. No live or acquired data source, external API access, market dataset, market feature, rotation score, model, dashboard, scheduler, alert, brokerage connection, or trading capability exists.

Phase 2 accepted the end-of-day research requirements, evidence semantics, source-neutral contracts, quality rules, conditional source plan, free-source assessment, vendor licensing questions, and Phase 3 specification. A later explicit governance decision selected Yahoo/yfinance as a provisional core EOD source while accepting unresolved licensing and revised-history limitations under [`ADR 0008`](docs/adr/0008-yfinance-provisional-core-eod-risk-exception.md). The Checkpoint 3A candidate provides the versioned mapping, governed source limits, typed synthetic-only boundaries, bounded retries, secret-safe request identities, immutable publication, and exact yfinance dependency lock; it does not permit a Yahoo request, market-data download, initial backfill, credential, or Checkpoint 3B. The current continuity summary is [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md), the completion record is [`docs/manifests/phase3a_completion.md`](docs/manifests/phase3a_completion.md), and the governing gate is [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md).

## Engineering setup and checks

From PowerShell, create or reproduce the local environment using the locked dependency set:

```powershell
.\scripts\bootstrap.ps1
```

Activate the dedicated environment when an interactive shell is needed:

```powershell
.\.venv\Scripts\Activate.ps1
```

The locked installation contract is `requirements.lock`. Dependencies are installed with cryptographic hash verification; the MRIE package is then installed editable with dependency resolution disabled.

Run the complete local quality gate:

```powershell
.\scripts\check.ps1
```

Run the standalone read-only security and secret audit when needed:

```powershell
.\scripts\security_check.ps1
```

Checkpoint 1D clean reproduction is a high-impact, recoverable replacement of the canonical `.venv`. It requires a clean committed worktree and explicit PowerShell confirmation:

```powershell
.\scripts\reproduce_phase1.ps1
```

The reproduction procedure preserves the prior environment as an ignored direct-child backup until the newly created canonical environment passes the complete quality and security gates. It restores the prior environment on failure.

Implemented commands are limited to:

```powershell
python -m mrie --help
python -m mrie version
python -m mrie doctor
python -m mrie doctor --json
python -m mrie warehouse migrate
python -m mrie warehouse status
python -m mrie warehouse status --json
mrie --help
mrie version
mrie doctor
mrie doctor --json
mrie warehouse migrate
mrie warehouse status
mrie warehouse status --json
```

The version command reports `0.1.0a0`. Doctor performs 34 read-only checks of the authorized root, governed-file safe reads, Python environment, Git topology, dependency lock, configuration containment, reparse-safe project scanning, ignore rules, current checkpoint, governed warehouse identity, checksum-valid migration status, and absence of unauthorized columnar or WAL artifacts. It never repairs state, follows a link or junction during recursive inspection, creates or migrates the database, queries research data, or uses the network. A dirty working tree is reported as information during development; any `FAIL` produces exit code 1.

## Warehouse migration foundation

Checkpoint 1C establishes the ignored project-local DuckDB file at `data\warehouse\mrie.duckdb`. Apply pending migrations explicitly and idempotently with `mrie warehouse migrate`; inspect them without mutation with `mrie warehouse status --json`. Migration 1 creates only the foundational schemas and no market data.

The migration catalog records an exact forward-SQL SHA-256 and fails closed if applied history is unknown, reordered, renamed, or edited. Each migration and rollback is transactional. DuckDB external access and automatic extension installation/loading are disabled, and the open boundary revalidates ancestors, file identity, and DuckDB's reported database path.

The `mrie_core` foundation contains run manifests, source manifests, point-in-time instrument versions, and observations. It records event, availability, retrieval, effective, processing, revision, vintage, source, transformation, run, quality, and future immutable-partition lineage fields. Foreign keys preserve provenance, timestamp checks enforce chronology, and observations must be labeled exactly as `OBSERVED_FLOW`, `ESTIMATED_FLOW`, or `DEMAND_PROXY`.

## Configuration and logging

Committed non-secret defaults live in `config/base.yaml`. Optional local overrides may be placed only in a unique, regular, non-reparse root `.env`; symlinked, hardlinked, junction-backed, inaccessible, ambiguous, and external `.env` paths fail closed before any content is read. Dotenv interpolation is explicitly disabled, any `${...}` syntax is rejected, and the file may contain only the documented `MRIE_` settings; non-MRIE and unsupported keys fail closed. MRIE never searches upward or outside the project. Precedence is:

```text
explicit/CLI > MRIE_ process environment > root .env > config/base.yaml > code defaults
```

Safe variable names are documented in `.env.example`. Credentials are not accepted settings. Governed runtime and doctor inputs are read only through one project-local boundary that preserves the identity established during component inspection, verifies descriptor identity, binds the opened Windows handle to its normalized final path inside MRIE, and rechecks identity and mutation before returning content. Governed root markers must be real, regular in-root files. All configured paths must remain inside `C:\Projects\Market Rotation Intelligence Engine`, and parent traversal, sibling-prefix paths, external drives, UNC paths, symlinks, hardlinks, junctions, ancestor replacement, and other reparse escapes fail closed.

Console logging is human-readable. Optional file logging is disabled by default and, when explicitly enabled, writes rotating, recursively redacted JSON Lines only beneath the configured project-local `logs` directory.

## Initial coverage

The initial S&P 500 sector ETF universe is `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, and `XLC`.

The initial cross-asset universe is `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

## Long-term research direction

The first analytical milestone will be an explainable reconstruction of roughly six months of sector leadership and transitions. Longer term, MRIE may produce a traceable Rotation Score from 0–100 and separately estimated probabilities of relative outperformance over 5, 10, 20, and 60 trading days.

Development begins with deterministic indicators and simple statistical baselines. Any later machine learning must use point-in-time features, strict chronological walk-forward evaluation, and controls against look-ahead bias, survivorship bias, target leakage, and revision leakage.

## Permanent data-policy boundaries

Congressional and person-specific political trading—including any “Trump trade” or similar personality-centered module—is excluded. Lobbying is excluded from production unless a separately pre-registered future experiment demonstrates stable incremental out-of-sample value. SEC-reported corporate insider transactions, with particular attention to discretionary Form 4 open-market purchases, and official federal contract awards may be considered only as separately tested, optional later Company Engine inputs. Government policy may be studied only as administration-neutral economic context.

MRIE permanently distinguishes **Observed Flow**, **Estimated Flow**, and **Demand Proxy**. Price, relative strength, volume, breadth, and options activity are demand proxies unless direct supporting flow data exists; price movement is not “institutional flow.”

## Documentation

- [`AGENTS.md`](AGENTS.md) — permanent project identity, isolation, integrity, modeling, and workflow rules
- [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md) — current new-task handoff, accepted history, active authorization, pending inquiries, and next steps
- [`docs/PROJECT_CHARTER.md`](docs/PROJECT_CHARTER.md) — mission, scope, principles, and success criteria
- [`docs/ARCHITECTURE_BLUEPRINT.md`](docs/ARCHITECTURE_BLUEPRINT.md) — approved governing Architecture Blueprint v1.1
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — concise conceptual overview and data boundaries
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — phased, approval-gated development plan
- [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md) — current operational phase and checkpoint authorization
- [`docs/PHASE_1_EXECUTION_PLAN.md`](docs/PHASE_1_EXECUTION_PLAN.md) — internal Phase 1 checkpoint plan
- [`docs/PHASE_2_EXECUTION_PLAN.md`](docs/PHASE_2_EXECUTION_PLAN.md) — authorized Phase 2 checkpoints and boundaries
- [`docs/PHASE_2_REQUIREMENTS.md`](docs/PHASE_2_REQUIREMENTS.md) — end-of-day research and output requirements
- [`docs/PROJECT_COMPLETION_PLAN.md`](docs/PROJECT_COMPLETION_PLAN.md) — planning estimates and remaining decision gates
- [`docs/references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md`](docs/references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md) — governed provenance record for the user-supplied Form 4 chat
- [`docs/experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md`](docs/experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md) — deferred, unauthorized Phase 9 experiment specification
- [`docs/timeline/PROJECT_TIMELINE.md`](docs/timeline/PROJECT_TIMELINE.md) — append-only record of verified project decisions

## Project structure

```text
Market Rotation Intelligence Engine/
├── AGENTS.md
├── README.md
├── config/
├── data/
├── docs/
│   └── timeline/
├── logs/
├── models/
├── reports/
├── scripts/
├── src/
├── tasks/
└── tests/
```

All project resources must remain independent and contained within `C:\Projects\Market Rotation Intelligence Engine`. No dependency on another local project is permitted.
