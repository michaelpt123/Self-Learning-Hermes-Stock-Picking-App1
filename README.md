# Market Rotation Intelligence Engine

Market Rotation Intelligence Engine (MRIE) is an independent market-research and investment-intelligence project. Its central question is:

> Where is investment capital beginning to move before sector leadership becomes obvious?

MRIE is intended to identify sector rotation, capital migration, emerging and weakening leadership, market regimes, cross-asset confirmation, and eventually individual research candidates within emerging sectors. It is a decision-support system—not a brokerage integration, trade-execution service, autonomous trading system, or promise of investment performance.

## Current status

MRIE is at **Phase 0 governance foundation and Blueprint v1.1 alignment**. Architecture Blueprint v1.1 is the approved governing architecture and supersedes all provisional MRIE architecture drafts and Blueprint v1.0, including its prior phase numbering.

Git, `.venv`, packages, DuckDB, and data acquisition have not yet been authorized for implementation or created. No market model, API connection, dashboard, scheduler, source module, task, alert, or other market functionality has been created.

Phase 0 remains the only authorized phase. Phase 1 has not begun and requires explicit user approval.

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
- [`docs/PROJECT_CHARTER.md`](docs/PROJECT_CHARTER.md) — mission, scope, principles, and success criteria
- [`docs/ARCHITECTURE_BLUEPRINT.md`](docs/ARCHITECTURE_BLUEPRINT.md) — approved governing Architecture Blueprint v1.1
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — concise conceptual overview and data boundaries
- [`docs/ROADMAP.md`](docs/ROADMAP.md) — phased, approval-gated development plan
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
