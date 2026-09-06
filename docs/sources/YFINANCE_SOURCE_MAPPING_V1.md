# Yahoo/yfinance Source Mapping v1

**Mapping version:** `mrie.yfinance.v1`

**Contract version:** `mrie.contracts.v1`

**Client compatibility:** exactly `yfinance==1.7.0`

**Checkpoint status:** Checkpoint 3A's synthetic foundation is accepted and closed; Checkpoint 3B is closed as "candidate rejected, evidence admitted" under ADR 0011 (September 6, 2026) — its one governed initial backfill's `COMPLETE` snapshot is admitted as labeled research input and is to be normalized under Research Slice 1

**Access state:** The authorized one-shot command succeeded and is consumed; no rerun, incremental retrieval, or additional Yahoo access is authorized

The machine-readable mapping is [`config/sources/yfinance.v1.yaml`](../../config/sources/yfinance.v1.yaml). The adapter fixes `interval=1d`, `auto_adjust=false`, `actions=true`, `prepost=false`, `repair=false`, `keepna=true`, and `rounding=false` so raw OHLC, adjusted close, volume, cash distributions, split events, and distinguishable capital-gains evidence are not silently mixed or repaired.

## Current Checkpoint 3B boundary

- Provider/client identity: Yahoo Finance via exact `yfinance==1.7.0`.
- Raw schema identity: `yahoo.finance.chart.v8.raw_json`.
- HTTPS allowlist: pinned yfinance 1.7.0's exact chart host `query2.finance.yahoo.com` beneath `/v8/finance/chart/{SYMBOL}` only.
- Ordered universe: `mrie.core19.v1`, SHA-256 `9E0F16DF488EC7122927D73BE21F1176BC1869FA04067B9BF27B842CF2278C0B`.
- Calendar: `mrie.calendar.xnys.exchange_calendars.4.13.2.v1` from exact `exchange-calendars==4.13.2`.
- Declared run window: exactly 400 XNYS sessions from `2025-01-27` through cutoff `2026-08-28`.
- History basis: `LATEST_REVISED_HISTORY`; this is a provenance qualifier, not an evidence category or quality state.

The consumed historical command is documented in the root [`README.md`](../../README.md). It succeeded once from clean implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, producing the complete 19-by-400 acquisition-level raw snapshot recorded in [`phase3b_completion.md`](../manifests/phase3b_completion.md). It must not be run again. Incremental or recurring retrieval remains unauthorized.

## Source-aligned field treatment

| yfinance field | MRIE destination | Governing treatment |
| --- | --- | --- |
| `Date` | `session_date` metadata | Exchange-local XNYS session date; not inferred from retrieval time. |
| `Open` | `price.open` | Raw price basis; `DEMAND_PROXY`. |
| `High` | `price.high` | Raw price basis; `DEMAND_PROXY`. |
| `Low` | `price.low` | Raw price basis; `DEMAND_PROXY`. |
| `Close` | `price.close` | Raw close under unresolved Yahoo session semantics; `DEMAND_PROXY`. |
| `Adj Close` | `price.adjusted_close` | `DEMAND_PROXY` with history basis `LATEST_REVISED_HISTORY`; not a verified point-in-time vintage. |
| `Volume` | `volume.shares` | Nonnegative integer; `DEMAND_PROXY`; regular-versus-extended-session scope remains unresolved. |
| `Dividends` | `distribution.cash_per_share` | Distinguishable adjustment input; `DEMAND_PROXY`; zero means no event in the received row, not proof of no future revision. |
| `Stock Splits` | `corporate_action.split_factor` | Distinguishable adjustment input; `DEMAND_PROXY`; zero means no event in the received row. |
| `Capital Gains` | No v1 canonical field | Preserve distinguishable raw evidence. Any downstream canonical capital-gains claim is `DATA_INSUFFICIENT`; never merge the value silently into ordinary distributions. |

`DEMAND_PROXY` classifies the accepted canonical evidence. `LATEST_REVISED_HISTORY` identifies the historical-vintage limitation. `DATA_INSUFFICIENT` is a claim-level abstention state. These labels are independent and must not substitute for one another.

## Raw Yahoo chart-v8 cross-check

The Checkpoint 3B boundary retains the exact received chart-v8 response bytes before publication. Strict offline validation then requires:

- strict UTF-8 JSON with duplicate-key and nonfinite-token rejection;
- exactly one `chart.result`, no provider error, and exact requested symbol;
- currency `USD`, instrument type `ETF`, timezone `America/New_York`, and daily granularity `1d`;
- sorted, unique daily timestamps inside the half-open request window;
- one aligned, non-null `quote` object and one aligned, non-null `adjclose` object;
- finite positive OHLC and adjusted close, integral nonnegative volume, and valid OHLC relationships;
- exact session-date and numeric OHLCV/adjusted-close agreement with the separately serialized yfinance source-aligned history; and
- raw dividend, split, and capital-gains events that do not omit or contradict the source-aligned action values.

Unknown fields at governed schema boundaries, missing required fields, duplicate or out-of-order sessions, null required values, unsafe numeric values, partial coverage, and action contradictions fail closed. The provider content is never placed in an exception or log message. A material provider-schema change requires a new mapping version.

## Live acquisition manifests and quality labels

Checkpoint 3A synthetic manifests remain historical `source_type=SYNTHETIC_TEST` and `licensing_status=SYNTHETIC_ONLY` evidence. A Checkpoint 3B response instead uses:

- `source_name=Yahoo Finance via yfinance`;
- `source_type=VENDOR`;
- `licensing_status=UNKNOWN`, never `APPROVED`, because ADR 0008 records accepted uncertainty rather than verified rights;
- `source_schema_version=yahoo.finance.chart.v8.raw_json`;
- `schema_mapping_version=mrie.yfinance.v1`; and
- retention notes `PROJECT_LOCAL_RESEARCH_ONLY` and `PROVIDER_RIGHTS_UNRESOLVED`.

Every request manifest carries `history_basis=LATEST_REVISED_HISTORY`, the exact symbol/window/options, the safe query-free request identity, and bounded request settings. The run manifest binds code identity, configuration fingerprint, dependency-lock SHA-256, Migration 1, logical command identity, source manifests, and lifecycle state. The quality thresholds fingerprint binds the exact universe, calendar, 400-session minimum, and history basis. The raw snapshot binds those manifests and exact content-addressed response partitions and is published last only after complete reconciliation.

The request identity is the exact query-free `query2` chart URL. Both the captured transport receipt and the source-aligned page must equal that identity; a `query1` response, redirect, alternate host, or host substitution is rejected before the response can enter the completed evidence graph.

A complete acquisition-level raw snapshot has final quality state `WARN`: `AVAILABILITY_INFERRED`, `REVISION_UNKNOWN`, and `LICENSING_UNKNOWN` apply to the received history, while `CAPITAL_GAINS_DATA_INSUFFICIENT` records the unsupported downstream canonical use. Revision-history and capital-gains mapping rule results remain `DATA_INSUFFICIENT`; that does not turn raw values into zero or make a complete 19-by-400 raw snapshot incomplete. No canonical silver/Parquet observation is created in Checkpoint 3B.

## One-shot and non-authorization boundary

Committed configuration remains network-disabled. The explicit, risk-confirmed one-shot command created its in-memory live permit and published its create-once attempt marker; the successful invocation consumed the authorization. An operator rerun, marker deletion, additional Yahoo request, incremental retrieval, scheduler, alternate provider, expanded universe, canonical normalization, feature, score, report, or later checkpoint requires a new explicit authorization.
