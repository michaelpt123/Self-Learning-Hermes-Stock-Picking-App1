# Yahoo/yfinance Source Mapping v1

**Mapping version:** `mrie.yfinance.v1`
**Contract version:** `mrie.contracts.v1`
**Client compatibility:** exactly `yfinance==1.7.0`
**Checkpoint:** Phase 3, Checkpoint 3A
**Access state:** Synthetic fixtures only; live Yahoo access is not authorized

The machine-readable mapping is [`config/sources/yfinance.v1.yaml`](../../config/sources/yfinance.v1.yaml). The adapter is deliberately configured with `auto_adjust=false`, `actions=true`, `prepost=false`, `repair=false`, and `keepna=true` so raw OHLC, adjusted close, volume, cash distributions, and split events remain distinguishable and provider repairs are not silently introduced.

| yfinance field | MRIE destination | Governing treatment |
| --- | --- | --- |
| `Date` | `session_date` metadata | Exchange-local session date; not inferred from retrieval time. |
| `Open` | `price.open` | Raw price basis, `DEMAND_PROXY`. |
| `High` | `price.high` | Raw price basis, `DEMAND_PROXY`. |
| `Low` | `price.low` | Raw price basis, `DEMAND_PROXY`. |
| `Close` | `price.close` | Raw close under unresolved Yahoo session semantics, `DEMAND_PROXY`. |
| `Adj Close` | `price.adjusted_close` | `LATEST_REVISED_HISTORY`; not a verified point-in-time vintage. |
| `Volume` | `volume.shares` | Nonnegative integer, `DEMAND_PROXY`; regular-versus-extended-session scope remains unresolved. |
| `Dividends` | `distribution.cash_per_share` | Adjustment input only when nonzero. |
| `Stock Splits` | `corporate_action.split_factor` | Adjustment input only when nonzero. |
| `Capital Gains` | No v1 canonical field | Preserve in source-aligned raw content and mark downstream use `DATA_INSUFFICIENT`; never merge silently into ordinary distributions. |

Unknown, missing, duplicated, non-finite, negative, out-of-order, or OHLC-inconsistent fields fail closed. A schema change requires a new mapping version. Query strings, fragments, credentials, tokens, cookies, and account identifiers cannot appear in request identities, manifests, paths, or logs.

Checkpoint 3A constructs only synthetic source manifests with `source_type=SYNTHETIC_TEST` and `licensing_status=SYNTHETIC_ONLY`. A later authorized Checkpoint 3B must explicitly define the live-source manifest disposition under ADR 0008, retain exact source-aligned bytes, and label the initial backfill `LATEST_REVISED_HISTORY`.
