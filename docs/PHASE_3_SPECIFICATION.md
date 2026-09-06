# MRIE Phase 3 Specification — Minimal Market-Data Pipeline

**Specification version:** `mrie.phase3_spec.v1-candidate`
**Prepared:** August 28, 2026
**Governing contracts:** `mrie.contracts.v1` and `mrie.quality.v1`
**Status:** Accepted planning baseline. Current operational overlay (September 6, 2026): Checkpoint 3A is complete, accepted, and closed; Checkpoint 3B's implementation candidates were rejected on independent review, its one governed initial backfill is consumed, and its `COMPLETE` snapshot is admitted as labeled research input under [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md). Checkpoint 3D-minimal (silver Parquet with manifests, no Migration 2) was completed within Research Slice 1 on September 6, 2026 (silver snapshot `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`); Checkpoint 3C remains unauthorized.

The later user-accepted [`ADR 0008`](adr/0008-yfinance-provisional-core-eod-risk-exception.md) replaces the written-rights entry gate below only for Yahoo/yfinance's provisional core EOD role. [`CURRENT_PHASE.md`](CURRENT_PHASE.md) is the controlling operational authorization and narrows this planning specification wherever they differ. Checkpoint 3B consumed its one initial-backfill authorization; the controlled incremental retrieval contemplated by the original plan remains deferred and unauthorized.

## 1. Objective

Phase 3 will acquire and validate the smallest approved point-in-time-aware market dataset needed for the transparent Demand Proxy baseline. It will establish lineage from an approved source response through immutable raw storage, canonical records, quality decisions, and reproducible snapshots.

Phase 3 will not calculate rotation features, rank sectors, identify leaders, issue suggestions, create a dashboard, deliver a report, schedule a task, connect to a brokerage, or execute a trade.

## 2. Entry gates

At adoption, Phase 3 could not begin until all gates below were satisfied. The later Checkpoint 3A and 3B decisions satisfy or narrowly override them only as explicitly recorded in `CURRENT_PHASE.md` and ADR 0008:

1. Checkpoint 2D and Phase 2 are explicitly accepted.
2. A named source is explicitly approved by the user.
3. The controlling terms or written provider response affirm automated private non-display use, immutable raw retention, backups, derived private research, post-cancellation reproducibility, exact scope, and account classification. **Yahoo/yfinance exception:** ADR 0008 explicitly accepts that these rights remain unresolved; this is not a legal determination and does not apply to another provider or source role.
4. Any account, trial, purchase, credential, connection, or download is separately and specifically authorized.
5. The current operational gate names the exact Phase 3 checkpoint.
6. The worktree is clean, the checkpoint's exact dependency lock and accepted Migration 1 are verified, and no external project dependency exists. For the Checkpoint 3B live invocation, this gate applies to the final committed implementation, not the expected dirty worktree during offline development.

## 3. Proposed checkpoints

### Checkpoint 3A — Approved-source adapter foundation

**Scope:** Implement the named provider boundary against synthetic fixtures only unless source access is also explicitly authorized.

Deliverables:

- versioned source mapping from provider fields to `mrie.contracts.v1`;
- governed configuration for provider identity, cutoff, limits, retry policy, and project-local paths;
- secret-safe credential name and logging redaction; no committed credential;
- typed client and parser interfaces;
- deterministic pagination and retry behavior with bounded backoff;
- synthetic success, partial, malformed, throttled, unauthorized, timeout, correction, and schema-drift tests;
- source-manifest construction and immutable-write design; and
- dependency decision, exact lock update, and security review only if a new HTTP library is separately approved.

**Exit:** The adapter can be tested without network access and cannot write outside MRIE, leak a credential, or publish a partial response as complete.

### Checkpoint 3B — Core 19-instrument controlled acquisition

**Planning scope:** One separately authorized initial backfill and, only after another explicit authorization, controlled incremental retrieval for the frozen 19 instruments. **Current Checkpoint 3B scope is the initial backfill only; incremental retrieval is deferred and unauthorized.**

Deliverables:

- exactly 400 valid XNYS sessions from `2025-01-27` through the declared cutoff `2026-08-28`, resolved by `mrie.calendar.xnys.exchange_calendars.4.13.2.v1`;
- raw OHLC, adjusted close, volume, cash distributions, and splits;
- exact source responses or lossless source-aligned payloads in immutable raw/bronze partitions;
- acquisition-level request, source, run, quality, and raw snapshot manifests with SHA-256 hashes;
- explicit provider publication/correction rule and conservative availability time;
- no scheduler: every retrieval is an explicit user-invoked command; and
- no feature, score, or research output.

**Exit:** All 19 instruments meet coverage and contract checks or the acquisition fails/abstains explicitly without publishing a `COMPLETE` snapshot. The successful one-shot invocation met this exit as a completion candidate by publishing all 19 instruments with the exact 400-session window after its clean committed implementation gate.

### Checkpoint 3C — Point-in-time breadth inputs

**Scope:** Separately approved historical constituent and constituent-price acquisition for the 11 sector ETFs.

Deliverables:

- membership/holding versions over the study and warm-up window;
- stable constituent identity, effective time, availability/processed time, weight, completeness state, and correction lineage;
- EOD inputs for the point-in-time union of eligible constituents;
- explicit handling of cash, derivatives, duplicate classes, ticker changes, missing identifiers, and late or partial holdings;
- immutable raw and normalized partitions and manifests; and
- no breadth feature calculation.

**Exit:** The dataset can answer which constituents were both effective and available at a simulated decision time. A current-only holding may not appear in historical membership.

Checkpoint 3C may be deferred. If deferred, breadth remains `DATA_INSUFFICIENT`; Phase 4 cannot silently substitute today's membership.

### Checkpoint 3D — Canonical normalization, quality, and reproduction

**Scope:** Complete canonical normalization, Phase 3 reproduction, and acceptance evidence. Checkpoint 3D does not own or delay the acquisition-level raw manifests and immutable raw snapshot required by Checkpoint 3B.

Deliverables:

- canonical silver Parquet records with deterministic types, column order, partition keys, and UTC timestamps;
- canonical normalized-layer quality, source, run, and snapshot manifests bound to exact partition hashes, building on rather than replacing Checkpoint 3B's acquisition-level raw evidence;
- DuckDB query/lineage integration through a separately approved Migration 2 only if the physical design requires it;
- idempotent rerun, as-of, correction, quarantine, and atomic-publication tests;
- clean-environment reproduction from the accepted dependency lock;
- independent-review bundle; and
- Phase 3 completion and acceptance candidates.

**Exit:** A clean reproduction yields equivalent canonical content, coverage, quality decisions, and hashes from the same immutable inputs and configuration.

## 4. Data coverage

### Core universe

Exactly:

`XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`, `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

The core acceptance window contains at least 400 valid sessions. No symbol is silently substituted. A renamed, reorganized, or unavailable fund uses point-in-time instrument versions or fails explicitly.

### Breadth universe

The point-in-time union of constituents for the 11 sector ETFs over the approved history window. The actual instrument count must be measured from provider metadata and reported before a user approves acquisition volume or cost.

## 5. Storage and publication

### Raw/bronze

- project-local under `data/raw` or the final governed equivalent;
- exact raw bytes where the license permits, otherwise a lossless approved source-aligned representation;
- immutable content-addressed identity and SHA-256;
- no overwrite, silent correction, or unmanifested file;
- source name, terms/license version, retrieval times, safe request identity, coverage, byte count, and status; and
- credentials, tokens, cookies, authorization headers, and account identifiers excluded from payloads, paths, manifests, and logs.

### Silver/normalized

- project-local Parquet under `data/normalized` or the approved equivalent;
- records conform to `mrie.observation.v1`, the instrument-version contract, and quality rules;
- deterministic canonical types and UTC timestamps;
- source-to-canonical mapping version and raw lineage on every record;
- rejected records quarantined with reason, never silently dropped; and
- corrections appended as new revisions.

### Warehouse

DuckDB remains a query and lineage layer, not the sole source of truth. A new table, column, index, or constraint requires Migration 2 and explicit authorization. Phase 3 does not assume Migration 2 is automatically approved.

### Atomic snapshot publication

A snapshot becomes `COMPLETE` only after all referenced partitions exist, hashes match, coverage and quality checks finish, and the manifest is atomically published. Interrupted or partial runs remain visible as failed/partial and cannot support later research.

## 6. Availability and cutoff

- `event_time` is the official regular-session close converted to UTC.
- `session_date` is the exchange-local U.S. trading date.
- `availability_time` uses an exact provider publication timestamp only when documented and defensible.
- If the provider supplies only a general window, the source mapping adopts a conservative post-window cutoff plus safety lag and flags `AVAILABILITY_INFERRED`.
- The general conservative candidate decision time is **9:00 p.m. America/New_York** on a completed U.S. session. For the one authorized Checkpoint 3B attempt, the declared cutoff is frozen at session `2026-08-28`; retrieval may occur only after `2026-08-28T21:00:00-04:00`. Exact provider publication timing remains unverified, so the initial data is eligible only from its actual MRIE retrieval time.
- Actual retrieval and processing times remain separate.
- A late correction is eligible only after its actual or conservatively inferred availability time.

## 7. Network, retries, and rate limits

- Only pinned yfinance 1.7.0's HTTPS chart host `query2.finance.yahoo.com`, beneath `/v8/finance/chart/{SYMBOL}`, is callable for Checkpoint 3B.
- TLS verification is mandatory.
- Requests have explicit connect/read timeouts, bounded attempts, exponential backoff, and jitter under deterministic test control.
- Rate-limit responses respect provider headers and never trigger unbounded retry.
- Authentication failures fail closed and are never retried indefinitely.
- Pagination is deterministic and records the exact cursor/page set.
- A partial multi-page result cannot be marked complete.
- Response size and content type are bounded and validated before parsing.
- No provider response may cause a write outside the governed project paths.

### Current Checkpoint 3B one-shot invocation

The ordered universe is `mrie.core19.v1`, SHA-256 `9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B`, in this exact request order: `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`, `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, `UUP`.

The deterministic historical PowerShell command was:

```powershell
.\.venv\Scripts\python.exe -m mrie source acquire-core --cutoff 2026-08-28 --confirm-yahoo-risk
```

It is **no longer available for execution**. The complete project-local check and security gates passed on clean committed `main` at `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, with no Git remote, exact dependency lock `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`, and accepted Migration 1. The command was invoked exactly once and published run `c3b-20260828-20260831t023624z-8bcd4e003943` and complete snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`. [`manifests/phase3b_completion.md`](manifests/phase3b_completion.md) records the exact Checkpoint 3B evidence.

The command retained committed `network_enabled: false` and created only an in-memory permit after `--confirm-yahoo-risk`, exact-settings validation, and preflight. The create-once attempt marker was published, permanently consuming the authorization. No operator rerun, marker deletion, additional Yahoo request, scheduler, or incremental command is authorized. The root [`README.md`](../README.md) preserves the consumed historical runbook.

## 8. Required acceptance tests

### Source and secret safety

- unapproved host or endpoint fails closed;
- absent, blank, malformed, or placeholder credential fails without leakage;
- request URLs, exception messages, structured logs, manifests, and test output redact secrets;
- `.env`, marker, config, and output paths retain the accepted safe-read and containment guarantees;
- redirect to an unapproved host is rejected; and
- raw payload filenames cannot be provider-controlled path traversal.

### Coverage and calendar

- exactly 19 core identities resolve;
- at least 400 eligible sessions per instrument are present;
- expected holidays, early closes, and session-to-UTC boundaries are correct;
- no non-session becomes a synthetic bar;
- first/last session, missing sessions, and cutoff are reported; and
- benchmark gaps block dependent later comparisons.

### Price, volume, and corporate actions

- prices are finite and positive;
- high/low/open/close relationships hold;
- volume is a nonnegative whole number under the approved convention;
- raw and adjusted bases never mix silently;
- splits and distributions retain effective and availability semantics;
- unresolved corporate actions quarantine affected adjusted returns; and
- provider correction drift creates a new immutable revision.

### Point-in-time and leakage

- `event_time <= availability_time <= retrieval_time <= processing_time`;
- a record unavailable at a simulated decision time cannot enter the as-of set;
- a later corrected record cannot overwrite the earlier eligible version;
- current constituents cannot appear before their effective and availability times;
- ticker changes and membership changes resolve by version or abstain; and
- latest-revised history is labeled revised-history unless original vintages are preserved.

### Completeness, duplicates, and conflicts

- exact duplicates coalesce deterministically with duplicate counts;
- conflicting duplicates quarantine unless a versioned precedence rule resolves them;
- source outage, legitimate holiday, zero volume, stale record, missing record, and partial response remain distinguishable;
- missing records do not become zero or carry-forward values; and
- source and quality manifests reconcile expected, observed, rejected, and published counts.

### Immutable storage and reproducibility

- content and partition hashes are verified before use;
- overwrite of immutable raw content fails;
- missing, extra, or hash-mismatched partition invalidates the snapshot;
- interrupted publication never produces `COMPLETE`;
- same immutable input, code, configuration, contract, quality rules, and dependency lock produce equivalent normalized content and counts; and
- clean reproduction uses only MRIE-local files and approved package sources.

### Taxonomy and scope

- acquired price, volume, adjustment, and constituent data remain `DEMAND_PROXY` inputs;
- no record is labeled Observed Flow or institutional flow;
- no breadth, relative-strength, rotation, score, suggestion, prediction, or trade output is produced in Phase 3;
- no scheduler, email, alert, dashboard, brokerage, order, or trade capability exists; and
- no file or runtime dependency outside the MRIE root is introduced.

## 9. Acceptance evidence

Each checkpoint handoff must report:

- exact code commit and configuration version;
- source and license identity without credentials;
- requested and delivered coverage;
- raw bytes, record counts, partition counts, and hashes;
- quality-rule totals and every exception;
- tests, lint, formatting, strict typing, doctor, warehouse, and security results;
- skipped tests with the exact documented environmental reason;
- worktree state and absence of an unauthorized Git remote;
- files changed and generated artifacts; and
- remaining `DATA_INSUFFICIENT` areas.

## 10. Planning schedule

The original schedule assumed written licensing, named-source approval, access approval, and checkpoint authorization. ADR 0008 replaced only the written-licensing prerequisite for Yahoo/yfinance's provisional core role. It did not change the estimates into authorization or waive the clean-gate, security, scope, and evidence requirements that the completed Checkpoint 3B candidate had to meet.

| Work package | Estimated duration | Earliest relative completion |
| --- | ---: | ---: |
| Written licensing resolution and source decision | 3–10 business days after questions are sent | Gate, not implementation |
| Checkpoint 3A — adapter foundation | 3–5 business days | Week 1 |
| Checkpoint 3B — core controlled acquisition | 3–5 business days | Week 2 |
| Checkpoint 3C — breadth inputs | 5–10 business days | Weeks 3–4 |
| Checkpoint 3D — normalization and reproduction | 4–7 business days | Weeks 4–5 |

Estimated Phase 3 duration is **3–5 weeks after source and access approval**, assuming coverage and schema behave as documented. A provider licensing delay or a failed quality sample pauses the schedule without weakening acceptance criteria.

## 11. Explicit exclusions

Phase 3 does not include ETF flow, macro acquisition, options, news, text, fundamentals, Form 4 data, company rankings, management analysis, deterministic rotation calculations, machine learning, recommendations, reports, dashboards, alerts, scheduling, brokerage connections, or execution.

Those capabilities remain governed by later phases and separate user decisions.
