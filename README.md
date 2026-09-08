# Market Rotation Intelligence Engine

Market Rotation Intelligence Engine (MRIE) is an independent market-research and investment-intelligence project. Its central question is:

> Where is investment capital beginning to move before sector leadership becomes obvious?

MRIE is intended to identify sector rotation, capital migration, emerging and weakening leadership, market regimes, cross-asset confirmation, and eventually individual research candidates within emerging sectors. It is a decision-support system—not a brokerage integration, trade-execution service, autonomous trading system, or promise of investment performance.

## Current status

MRIE **Phase 1 — Reproducible Engineering Foundation** and **Phase 2 — Data Requirements and Source Evaluation** are complete, accepted, and closed. **Phase 3 — Minimal Market-Data Pipeline, Checkpoint 3A** is complete, accepted, and closed. **Checkpoint 3B — Core 19-instrument controlled acquisition** is closed as "candidate rejected, evidence admitted" under [`ADR 0011`](docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) (September 6, 2026): both implementation candidates (`8bcd4e0039438d6a717da3b40373d56d88b7fb8a` and corrective `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`) were rejected on independent review, the one-shot Yahoo/yfinance backfill completed for all 19 instruments and exactly 400 sessions and is consumed, and the resulting `COMPLETE` snapshot is admitted as labeled research input (`UNSEALED_HISTORICAL_EVIDENCE / LATEST_REVISED_HISTORY`, quality `WARN`). **Research Slice 1** is complete, independently approved, explicitly accepted, and closed. Documentation-only design checkpoint [`IR-D1` v1.4](docs/INCREMENTAL_REFRESH_AND_REVISION_SENSITIVITY_DESIGN.md) was independently approved with no P1, P2, or P3 findings and is accepted and closed at exact candidate `5d2252f4…`. It retains the user's below-1% mean absolute changed-record tolerance with structural override, isolates the original 400-session window, preserves frozen-policy truth, defines implementable lineage/publication/comparison boundaries, and separates durable 19/3/57 adapter counting from a maximum-57 actual-HTTP ledger that consumes authority only at actual egress. **`IR-I1 — Incremental Refresh Offline Implementation and Synthetic Proof` is active.** Its first candidate and evidence commit remain rejected. Corrected implementation candidate `a8cf9e82e641f5ce770dc77b1bbb0b81765b5ed8` and evidence commit `8d55d3aa42328651773b673a203574f4aafb9b90` received fresh independent `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; IR-I1 is not accepted and awaits the user's explicit acceptance. IR-I1 remains limited to project-local offline records while that decision is pending. The storage/relocation track remains parked; `C:\Projects\Market Rotation Intelligence Engine` remains sole authority. Checkpoint 3C, live incremental retrieval/`IR-R1`, network or source access, live raw/private data, `M:`, `IR-A1`, and Phases 6–11 remain unauthorized. [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md) controls the exact boundary.

Architecture Blueprint v1.1 remains the approved governing architecture, as amended by ADR 0010 and ADR 0011. The Phase 0 governance baseline is frozen in `docs/manifests/phase0_governance_v1.1.sha256` and the initial Git commit.

Checkpoint 1B provides validated project-local configuration, fail-closed path containment, optional structured logging, and a read-only engineering doctor. Checkpoint 1C provides the local DuckDB warehouse, migrations, foundational point-in-time schema, and transaction tests. Checkpoint 1D cleanly reproduced the canonical environment and passed independent review of the consolidated quality, security, secret, doctor, and warehouse gates. Accepted Checkpoint 3A provides the network-disabled, synthetic-testable Yahoo/yfinance adapter foundation. Historical Checkpoint 3B implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` provides the minimum explicit one-shot live boundary, frozen-universe and XNYS-calendar identities, raw chart-v8 validation, and acquisition-level manifests; its raw snapshot is private, immutable, content-addressed, and re-verifiable by hash. Under ADR 0011 the raw-evidence integrity invariant for the authorized root is content-addressed byte identity with read-time SHA-256 verification; link count is a point-in-time check and diagnostic. Accepted Research Slice 1 provides the first canonical silver snapshot, deterministic price/volume rotation baseline, and Markdown report. No predictive model, dashboard, scheduler, alert, brokerage connection, or trading capability exists.

Phase 2 accepted the end-of-day research requirements, evidence semantics, source-neutral contracts, quality rules, conditional source plan, free-source assessment, vendor licensing questions, and Phase 3 specification. A later explicit governance decision selected Yahoo/yfinance as a provisional core EOD source while accepting unresolved licensing and revised-history limitations under [`ADR 0008`](docs/adr/0008-yfinance-provisional-core-eod-risk-exception.md); ADR 0011 reads that acceptance to cover project-local derived research that is never redistributed. No decision permits an account, credential, source access, a second vintage, historical copying to `M:`, scheduling, or later-phase work. The current continuity summary is [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md), the accepted Checkpoint 3A record is [`docs/manifests/phase3a_acceptance.md`](docs/manifests/phase3a_acceptance.md), the historical Checkpoint 3B completion record is [`docs/manifests/phase3b_completion.md`](docs/manifests/phase3b_completion.md), the rejection records are [`docs/manifests/phase3b_review_corrections.md`](docs/manifests/phase3b_review_corrections.md) and [`docs/manifests/phase3b_fresh_review_rejection.md`](docs/manifests/phase3b_fresh_review_rejection.md), the parked storage track is summarized in [`docs/adr/0010-fixed-vhdx-ntfs-sealed-evidence-production-model.md`](docs/adr/0010-fixed-vhdx-ntfs-sealed-evidence-production-model.md) and the `docs/manifests/phase3b_*` records, and the governing gate is [`docs/CURRENT_PHASE.md`](docs/CURRENT_PHASE.md).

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
python -m mrie source acquire-core --help
python -m mrie evidence verify
python -m mrie evidence verify --json
python -m mrie silver build --snapshot <raw-snapshot-id>
python -m mrie silver verify --snapshot <raw-snapshot-id> [--json]
python -m mrie gold build --silver <silver-snapshot-id>
python -m mrie gold verify --run <gold-run-id> [--json]
python -m mrie report rotation --gold-run <gold-run-id>
mrie --help
mrie version
mrie doctor
mrie doctor --json
mrie warehouse migrate
mrie warehouse status
mrie warehouse status --json
mrie source acquire-core --help
mrie evidence verify
mrie evidence verify --json
mrie silver build --snapshot <raw-snapshot-id>
mrie silver verify --snapshot <raw-snapshot-id> [--json]
mrie gold build --silver <silver-snapshot-id>
mrie gold verify --run <gold-run-id> [--json]
mrie report rotation --gold-run <gold-run-id>
```

The version command reports `0.1.0a0`. Doctor performs 36 fixed read-only checks covering the authorized root, governed-file safe reads, Python environment, Git topology, dependency lock, configuration containment, reparse-safe project scanning, ignore rules, current checkpoint, governed warehouse identity, checksum-valid migration status, absence of unmanifested columnar or WAL artifacts (a `.parquet` file is permitted only when a silver snapshot manifest under `data/silver/<snapshot>/manifests/snapshot.json` lists it and its bytes re-hash to the recorded identity), and reconciliation of the admitted raw-evidence inventory by re-hashing (`raw.inventory`, informational when no raw evidence is present). `mrie evidence verify` runs the same reconciliation on demand and reports link counts other than one as warnings. `mrie silver build --snapshot <id>` normalizes the admitted raw snapshot once into `mrie.observation.v1` Parquet under `data/silver/silver-<id>/` with quality, run, and silver snapshot manifests bound to the parent raw snapshot; `mrie silver verify` re-hashes the partitions against that manifest. `mrie gold build --silver <id>` computes the pre-registered Phase 4 price/volume-only baseline (`mrie.phase4_baseline.v1`, frozen in `config/research/phase4_baseline.v1.yaml` and refused if its bytes drift) from a verified silver snapshot once into `data/gold/<run>/` (measures, ranks, and states as Parquet; episodes and handoffs as JSON; run and gold manifests), and `mrie gold verify --run <id>` re-hashes those artifacts; a `.parquet` file under `data/gold` is likewise permitted only when its gold manifest lists it. `mrie report rotation --gold-run <id>` renders the Phase 5 Markdown transition report (mandatory header, `DATA_INSUFFICIENT` flow and breadth sections, strengthening and weakening Demand Proxy tables, research leads, leadership table, transition ledger, handoffs, cross-asset context, methodology, limitations) once under `reports/<run>/` with a manifest recording the report's SHA-256; the body is deterministic for a given gold run and is produced on demand, never scheduled. Doctor reports `No active implementation checkpoint — Research Slice 1 complete, accepted, and closed`. At the accepted Research Slice 1 gate it reported 35 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for Git status. Doctor never repairs state, follows a link or junction during recursive inspection, creates or migrates the database, queries research data, or uses the network. A dirty working tree is reported as information during development; any `FAIL` produces exit code 1.

## Checkpoint 3B one-shot runbook — consumed historical invocation

> **Do not run the acquisition command again or remove its marker.** The exact invocation below succeeded once from clean implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`. The authorized operator attempt is consumed, and no additional Yahoo access or incremental retrieval is authorized.

The authorized run is fixed to:

- cutoff session `2026-08-28`, after the conservative `21:00:00 America/New_York` retrieval gate;
- the exact 400-session inclusive XNYS window `2025-01-27` through `2026-08-28`, whose final official close is `2026-08-28T20:00:00Z`;
- calendar identity `mrie.calendar.xnys.exchange_calendars.4.13.2.v1` using exactly `exchange-calendars==4.13.2`;
- ordered universe identity `mrie.core19.v1`: `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`, `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, `UUP`;
- canonical ordered-universe SHA-256 `9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B`; and
- HTTPS only to pinned yfinance 1.7.0's exact chart host `query2.finance.yahoo.com` beneath `/v8/finance/chart/{SYMBOL}`. Redirects, credentials, user information, alternate hosts, ports, paths, and provider-controlled output names are rejected.

The exact historical PowerShell invocation was:

```powershell
.\.venv\Scripts\python.exe -m mrie source acquire-core --cutoff 2026-08-28 --confirm-yahoo-risk
```

The logical command identity recorded in the run manifest is `mrie source acquire-core --cutoff 2026-08-28 --confirm-yahoo-risk`. The flag acknowledges ADR 0008's unresolved Yahoo licensing and revision risks; it is not a credential or a general network enablement. Committed configuration remains `network_enabled: false`; only this invocation constructs an in-memory permit after validating exact settings.

Before that invocation, the runtime and documented implementation gate confirmed all of the following:

1. branch `main`, no Git remote, a clean committed worktree, and an exact 40-character code identity;
2. dependency-lock SHA-256 `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`, exact installed dependencies, and passing dependency/security checks;
3. accepted warehouse Migration 1 remains current at version 1 of 1;
4. `scripts/check.ps1` and `scripts/security_check.ps1` passed with the exact results recorded in [`docs/manifests/phase3b_completion.md`](docs/manifests/phase3b_completion.md); and
5. the one-shot attempt marker does not already exist.

The command created `data/raw/yahoo/checkpoint3b-initial-backfill-attempt.json` before its first request and never overwrites it. The successful run is `c3b-20260828-20260831t023624z-8bcd4e003943`, and the complete snapshot is `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`. The marker permanently consumes the authorized attempt. An operator must not rerun the command, delete the marker, begin an incremental retrieval, or make another Yahoo request without new explicit authorization.

Exact received chart-v8 JSON was published immutably beneath `data/raw/yahoo/responses/sha256/`. Canonical acquisition-level request, source, run, quality, and snapshot JSON manifests were published beneath their corresponding identity-addressed `data/raw/yahoo/manifests/{requests,sources,runs,quality,snapshots}/` directories. `data/cache/yfinance` is an ignored client cache, not evidence. The complete snapshot was published last after all 19 instruments contained the same exact 400 sessions and every raw/source-aligned cross-check passed.

The initial history basis is `LATEST_REVISED_HISTORY`, while price, adjusted price, volume, distributions, and splits remain `DEMAND_PROXY` evidence. The complete acquisition-level snapshot correctly carries overall quality state `WARN`, not `PASS`, because availability is inferred, provider revisions are unknown, licensing remains `UNKNOWN` under ADR 0008, and canonical capital-gains use is `DATA_INSUFFICIENT`. Raw capital-gains values remain preserved and distinguishable; `DATA_INSUFFICIENT` applies to the unsupported downstream claim, not to the existence of the raw bytes. The run created no canonical silver/Parquet dataset, feature, score, report, scheduler, or research conclusion.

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
- [`docs/OPERATING_MODEL.md`](docs/OPERATING_MODEL.md) — tiered operational authority: what needs explicit per-action authority, what runs under the active checkpoint, and when authority is consumed
- [`docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md`](docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) — the September 6, 2026 research-restart decision
- [`docs/PHASE_1_EXECUTION_PLAN.md`](docs/PHASE_1_EXECUTION_PLAN.md) — internal Phase 1 checkpoint plan
- [`docs/PHASE_2_EXECUTION_PLAN.md`](docs/PHASE_2_EXECUTION_PLAN.md) — authorized Phase 2 checkpoints and boundaries
- [`docs/PHASE_2_REQUIREMENTS.md`](docs/PHASE_2_REQUIREMENTS.md) — end-of-day research and output requirements
- [`docs/PHASE_4_SPECIFICATION.md`](docs/PHASE_4_SPECIFICATION.md) — pre-registered Phase 4 price/volume-only baseline policy `mrie.phase4_baseline.v1` (frozen values in `config/research/phase4_baseline.v1.yaml`)
- [`docs/PROJECT_COMPLETION_PLAN.md`](docs/PROJECT_COMPLETION_PLAN.md) — planning estimates and remaining decision gates
- [`docs/references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md`](docs/references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md) — governed provenance record for the user-supplied Form 4 chat
- [`docs/experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md`](docs/experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md) — deferred, unauthorized Phase 9 experiment specification
- [`docs/timeline/PROJECT_TIMELINE.md`](docs/timeline/PROJECT_TIMELINE.md) — append-only record of verified project decisions

## Project structure

```text
Market Rotation Intelligence Engine/
├── AGENTS.md
├── archive/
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
