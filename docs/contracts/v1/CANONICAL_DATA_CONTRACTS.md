# MRIE Canonical Data Contracts v1

**Checkpoint:** Phase 2, Checkpoint 2B — Canonical Data Contracts and Quality Rules
**Contract version:** `mrie.contracts.v1`
**Status:** Completion candidate; source-neutral specification only
**Decision basis:** Accepted Checkpoint 2A requirements at commit `dbd00a5d38b24bd0e598d151b9969565a8925be5`

## 1. Purpose and boundary

This specification defines the minimum canonical meaning of MRIE instruments, end-of-day observations, timestamps, price and distribution records, volume, breadth, assets and flow, macroeconomic context, cross-asset context, manifests, and immutable snapshots.

It is deliberately provider-neutral. It does not:

- select, endorse, evaluate, connect, or purchase a data source;
- call an API or download a dataset;
- create a source adapter, Parquet partition, warehouse row, database migration, feature, score, report, or alert;
- authorize a dependency change or credential; or
- authorize Checkpoint 2C, Phase 3, or any later phase.

The machine-readable schemas in [`schemas`](schemas) describe future validation boundaries. They are documentation artifacts and are not wired into runtime code during Checkpoint 2B.

## 2. Governing principles

1. Canonical meaning is independent of provider field names.
2. Every time-sensitive record preserves event, availability, retrieval, revision or vintage, and processing semantics.
3. Raw source content is immutable; corrections are new versions with lineage.
4. Observed Flow, Estimated Flow, and Demand Proxy remain separate in storage, transformation, scoring, and presentation.
5. Price, relative strength, volume, breadth, options behavior, and cross-asset behavior are Demand Proxies, not direct dollar flow.
6. ETF flow is not automatically institutional flow. Investor class may be named only when directly supported by source evidence.
7. No missing value, timestamp, adjustment, universe membership, or revision is silently inferred, imputed, overwritten, or discarded.
8. All stored times are UTC instants; local exchange time and session date remain explicit attributes.
9. Point-in-time research filters on availability time and instrument validity, not event date alone.
10. Every derived value identifies its inputs, formula version, contract version, transformation version, and run.

## 3. Canonical record envelope

Every future normalized observation must contain the following logical fields even when a physical layer represents them differently.

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `schema_version` | string | yes | Exact canonical schema identity, beginning with `mrie.observation.v1`. |
| `observation_id` | string | yes | Stable identifier for this exact source/version observation. |
| `instrument_version_id` | string | yes | Point-in-time instrument identity valid for the event. |
| `field_name` | string | yes | Canonical field from the v1 field catalog. |
| `numeric_value` or `text_value` | number or string | exactly one | Canonical value after source-neutral normalization. |
| `unit` | string | yes | Canonical unit; units never live only in a field description. |
| `currency` | string or null | conditional | ISO 4217 currency where the value is monetary. |
| `evidence_category` | enum | yes | `OBSERVED_FLOW`, `ESTIMATED_FLOW`, or `DEMAND_PROXY`. |
| `analytical_role` | enum | yes | `MEASURE`, `ESTIMATION_INPUT`, `ADJUSTMENT_INPUT`, `REFERENCE_CONTEXT`, or `QUALITY_CONTEXT`. |
| `session_date` | date or null | conditional | Exchange-local session date for market-session observations. |
| `reference_period_start` | timestamp or null | conditional | Start of the economic or aggregation period. |
| `reference_period_end` | timestamp or null | conditional | End of the economic or aggregation period. |
| `event_time` | timestamp | yes | When the represented event or period endpoint economically occurred. |
| `availability_time` | timestamp | yes | Earliest defensible time the exact version could have been known to MRIE. |
| `retrieval_time` | timestamp | yes | When MRIE obtained the source record. |
| `effective_time` | timestamp or null | conditional | When a rule, membership, policy, or value became effective if distinct. |
| `processing_time` | timestamp | yes | When MRIE validated or transformed the record. |
| `revision_id` | string | yes | Stable identity of the published version or MRIE version wrapper. |
| `vintage` | string or null | conditional | Provider or publication vintage where revisions are meaningful. |
| `source_record_id` | string | yes | Stable source-side record identifier or deterministic content identity. |
| `source_manifest_id` | string | yes | Manifest for the exact retrieved content. |
| `transformation_version` | string | yes | Versioned normalization or derivation identity. |
| `run_id` | string | yes | Producing MRIE run identity. |
| `quality_flags` | array of strings | yes | Explicit validation and eligibility findings; empty only after rules run. |
| `contract_version` | string | yes | `mrie.contracts.v1`. |
| `immutable_partition_path` | string or null | later layer | Project-relative immutable partition location when created in Phase 3. |
| `immutable_partition_sha256` | string or null | later layer | SHA-256 of the immutable partition bytes. |

Chronology and cross-field rules are defined in [`DATA_QUALITY_RULES.md`](DATA_QUALITY_RULES.md). JSON Schema can validate shapes but cannot replace those semantic checks.

## 4. Time semantics

| Time field | Canonical rule | Prohibited substitution |
| --- | --- | --- |
| `event_time` | Exact event time or canonical period endpoint. For an end-of-day bar, the official exchange session close converted to UTC. | Retrieval time, file modification time, or midnight UTC used merely for convenience. |
| `availability_time` | Earliest documented time that exact record version was publicly or contractually available to MRIE. | Event time, retrieval time, or a later corrected release time substituted without disclosure. |
| `retrieval_time` | UTC instant when MRIE completed retrieval of the exact source payload. | Provider publication time. |
| `effective_time` | Time a rule, classification, membership, contract, or value became operative where distinct. | Publication time when the effective date differs. |
| `processing_time` | UTC instant at which validation or transformation completed. | Retrieval time if processing occurred later. |
| `revision_id` | Identity of the exact published version. If a provider lacks one, MRIE later creates a deterministic version identity from governed fields and content. | Overwriting the earlier version. |
| `vintage` | Provider/publication vintage, release label, or canonical release identifier. | Latest-vintage value backfilled into an earlier decision timestamp. |

Required chronology is:

```text
event_time <= availability_time <= retrieval_time <= processing_time <= created_at
```

`effective_time` may be before or after publication depending on the economic fact. It must never replace availability time in an as-of query. A record is decision-eligible only when `availability_time <= decision_time`, the instrument version is valid, and its quality state permits use.

If a source does not expose availability time, the provider mapping must use a documented conservative availability rule approved in a later phase. The record carries `AVAILABILITY_INFERRED`, cannot support a `VERIFIED` point-in-time claim, and is excluded if the conservative rule cannot prevent leakage.

## 5. Instrument and universe contract

### 5.1 Instrument identity

An instrument version is a time-bounded identity, not merely a ticker string. It contains:

- stable `instrument_id` across symbol changes where economic identity persists;
- unique `instrument_version_id` for the exact validity/revision interval;
- canonical symbol and source symbol mapping;
- instrument name, asset class, instrument kind, exchange MIC, currency, timezone, and calendar ID;
- `valid_from` inclusive and `valid_to` exclusive;
- availability time and revision identity for the classification itself;
- source manifest and creating run lineage; and
- optional sector, benchmark, and cross-asset role metadata.

Ticker reuse, mergers, fund reorganizations, delistings, and classification changes create new versions. Historical queries join the version valid and available at the simulated decision time.

### 5.2 Initial frozen universe

| Instrument kind | Symbols | Required role |
| --- | --- | --- |
| Sector ETF | `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC` | Eleven-sector comparison universe. |
| Broad benchmark | `SPY` | Relative-strength and broad-market benchmark. |
| Cross-asset context | `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, `UUP` | Growth, small-cap, gold-miner, gold, duration, credit, and dollar context. |

The initial universe contains exactly 19 instruments. A future addition, deletion, or individual-company watchlist requires a governed versioned decision. Universe membership is point-in-time metadata and may not be reconstructed from a current-only list.

## 6. Canonical field contracts

### 6.1 End-of-day price fields

| Field | Value and unit | Evidence category | Analytical role | Required rule |
| --- | --- | --- | --- | --- |
| `price.open` | positive decimal, currency/share | `DEMAND_PROXY` | `MEASURE` | First eligible regular-session trade under the source convention. |
| `price.high` | positive decimal, currency/share | `DEMAND_PROXY` | `MEASURE` | Regular-session high; must be at least open, low, and close. |
| `price.low` | positive decimal, currency/share | `DEMAND_PROXY` | `MEASURE` | Regular-session low; must be no greater than open, high, and close. |
| `price.close` | positive decimal, currency/share | `DEMAND_PROXY` | `MEASURE` | Official or contractually defined regular-session close, with convention named. |
| `price.adjusted_close` | positive decimal, currency/share | `DEMAND_PROXY` | `MEASURE` | Adjustment basis and version required; never mixed with raw OHLC silently. |
| `return.price` | decimal return, unit `ratio` | `DEMAND_PROXY` | `MEASURE` | Derived only from consistently adjusted endpoints known by the decision time. |
| `return.total` | decimal return, unit `ratio` | `DEMAND_PROXY` | `MEASURE` | Includes governed distributions and corporate actions under a named methodology. |

All price fields require `session_date`, calendar ID, price basis, source convention, and event time equal to the canonical session close. Pre-market, after-hours, indicative, and consolidated-session variants are different fields and are outside the initial contract.

### 6.2 Distribution and corporate-action fields

| Field | Value and unit | Evidence category | Analytical role | Required rule |
| --- | --- | --- | --- | --- |
| `distribution.cash_per_share` | nonnegative decimal, currency/share | `DEMAND_PROXY` | `ADJUSTMENT_INPUT` | Preserve declaration, ex, record, and payment dates when available. |
| `corporate_action.split_factor` | positive decimal, ratio | `DEMAND_PROXY` | `ADJUSTMENT_INPUT` | Canonical new-shares/old-shares factor with effective and availability times. |
| `corporate_action.return_of_capital` | nonnegative decimal, currency/share | `DEMAND_PROXY` | `ADJUSTMENT_INPUT` | Kept distinct from ordinary distributions. |

These records are adjustment inputs, not evidence that demand strengthened or weakened. The evidence category limits their downstream claim class under the foundational warehouse taxonomy; `analytical_role` prevents direct presentation as a demand signal.

### 6.3 Volume fields

| Field | Value and unit | Evidence category | Analytical role | Required rule |
| --- | --- | --- | --- | --- |
| `volume.shares` | nonnegative integer, shares | `DEMAND_PROXY` | `MEASURE` | Regular-session consolidated volume under a documented source convention. |
| `volume.notional` | nonnegative decimal, currency | `DEMAND_PROXY` | `MEASURE` | Provider-reported or derived; derived formula and price convention required. |
| `volume.turnover_ratio` | nonnegative decimal, ratio | `DEMAND_PROXY` | `MEASURE` | Denominator identity and availability required. |

Volume may suggest participation or demand but cannot be labeled capital flow or institutional activity without direct evidence.

### 6.4 Breadth fields

Breadth observations require a versioned constituent universe, point-in-time membership, eligibility count, aggregation method, and common session date.

| Field | Value and unit | Evidence category | Analytical role |
| --- | --- | --- | --- |
| `breadth.eligible_count` | nonnegative integer, count | `DEMAND_PROXY` | `QUALITY_CONTEXT` |
| `breadth.advancers` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.decliners` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.unchanged` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.above_ma_50` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.above_ma_200` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.new_high_52w` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |
| `breadth.new_low_52w` | nonnegative integer, count | `DEMAND_PROXY` | `MEASURE` |

Counts must not exceed `breadth.eligible_count`. Missing or stale constituents are disclosed, not silently treated as unchanged or excluded. Breadth remains optional until an acceptable constituent source and point-in-time membership method are approved.

### 6.5 Asset and flow fields

| Field | Value and unit | Evidence category | Analytical role | Claim boundary |
| --- | --- | --- | --- | --- |
| `fund.net_creations_shares` | signed decimal, shares | `OBSERVED_FLOW` only if directly reported | `MEASURE` | Direct creations minus redemptions under documented source semantics. |
| `fund.net_creations_value` | signed decimal, currency | `OBSERVED_FLOW` only if directly reported | `MEASURE` | Directly reported value; no inferred investor class. |
| `fund.net_subscriptions_value` | signed decimal, currency | `OBSERVED_FLOW` only if directly reported | `MEASURE` | Direct subscriptions minus withdrawals. |
| `fund.net_assets` | nonnegative decimal, currency | `ESTIMATED_FLOW` | `ESTIMATION_INPUT` | Asset stock used in an estimate; not itself a flow. |
| `fund.shares_outstanding` | nonnegative decimal, shares | `ESTIMATED_FLOW` | `ESTIMATION_INPUT` | May support an estimate only under documented fund mechanics; direct creations use a separate observed field. |
| `fund.nav_per_share` | positive decimal, currency/share | `ESTIMATED_FLOW` | `ESTIMATION_INPUT` | Valuation input, not flow. |
| `fund.estimated_net_flow` | signed decimal, currency | `ESTIMATED_FLOW` | `MEASURE` | Formula, inputs, lags, distributions, and uncertainty required. |

The default estimated-flow formula candidate is documented, not approved for implementation:

```text
estimated_net_flow_t = net_assets_t - net_assets_(t-1) * (1 + total_return_t)
```

Any implemented formula must separately handle distributions, corporate actions, fund reorganizations, currency, stale asset values, and source timing. It must expose its assumptions and cannot be promoted merely because it produces plausible numbers.

### 6.6 Macro and rates fields

Macro observations use `macro.series_value` plus versioned series metadata rather than embedding a provider code in the field name. Required metadata includes canonical series ID, concept, unit, frequency, seasonal-adjustment state, reference period, release or availability time, vintage, revision status, and source manifest.

Initial concepts eligible for later source evaluation are:

- policy rates and Treasury yields by governed tenor;
- yield-curve spreads derived from eligible point-in-time tenor inputs;
- inflation index levels and rates with release vintages;
- U.S. dollar, oil, commodity, gold, credit-spread, and volatility context where not represented through the frozen ETF universe; and
- other macro context only after a versioned requirements decision.

Macro and rates context is `DEMAND_PROXY` with `REFERENCE_CONTEXT` unless a later architecture decision establishes another governed use. Later revisions never replace the value available at an earlier decision time.

### 6.7 Cross-asset fields

The eight cross-asset instruments use the same price, return, volume, distribution, calendar, adjustment, and quality contracts as sector ETFs. Their role is contextual confirmation or disagreement. Cross-asset price behavior cannot be presented as direct sector fund flow.

## 7. Calendars, time zones, and cutoffs

- The canonical storage timezone is UTC.
- Each market instrument identifies an IANA timezone and versioned exchange calendar ID.
- The initial market-session convention is the regular U.S. trading session, including official holidays, unscheduled closures, and early closes.
- `session_date` is the exchange-local trading date, not the UTC date inferred from the timestamp.
- An end-of-day bar's `event_time` is the official session close converted to UTC.
- A daily decision time is later than the maximum required availability time, retrieval completion, validation completion, and configured safety lag.
- No fixed clock time is approved until Checkpoint 2C establishes source publication behavior and a later implementation checkpoint defines an operational cutoff.
- A weekly summary includes the exchange-calendar sessions completed in that week. Holidays do not create synthetic missing sessions.
- Late or corrected observations retain their actual availability and processing times and follow the revision policy; they do not retroactively enter an earlier as-of result.

## 8. Adjustments and point-in-time total return

MRIE must preserve raw source prices and separately version adjustment inputs and derived adjusted series. A record declares one `price_basis`:

- `RAW`;
- `SPLIT_ADJUSTED`; or
- `TOTAL_RETURN_ADJUSTED`.

Adjustment factors require source, methodology, availability time, effective time, revision, and transformation version. A provider's latest fully back-adjusted history may be useful for revised-history analysis but cannot automatically support a point-in-time backtest. Point-in-time research must reconstruct what was eligible at each decision time or explicitly carry a non-point-in-time limitation and avoid `VERIFIED` claims.

OHLC values from different price bases may not be combined. Price returns and total returns are separate fields. Distributions and split factors are never silently embedded without the declared basis.

## 9. Layer and serialization contract

| Layer | Contract |
| --- | --- |
| Raw / bronze | Exact approved source payload or lossless source-aligned record; immutable bytes; retrieval metadata; content SHA-256; licensing notes; no silent correction. |
| Silver / normalized | Canonical v1 records; source-to-canonical mapping version; units and identifiers normalized; quality flags retained; rejected records quarantined with reasons. |
| Gold / feature | Later authorized timestamp-safe features and states; exact input snapshot, formula, lookback, lag, missing policy, evidence class, and transformation version. |
| DuckDB | Query and lineage layer tied to immutable partitions and migration version; never an unversioned source of truth. |

Future Parquet data uses deterministic column order, canonical types, UTC timestamps, stable partition keys, and atomic manifest publication. Checkpoint 2B defines these rules but creates no data or partition.

## 10. Identity, uniqueness, and idempotency

- A source record identity is provider-native when stable; otherwise it is a documented deterministic content identity.
- A normalized observation is unique on source manifest, source record/version, instrument version, canonical field, event time, and revision identity.
- Exact repeat retrievals may reference the same content hash but remain distinct retrieval manifests when retrieval events differ.
- Exact duplicates are recorded in quality counts and may be deterministically coalesced only in the normalized layer.
- Conflicting duplicates are never resolved by row order or latest retrieval alone; they are quarantined or resolved by a versioned precedence rule.
- Reprocessing identical immutable inputs with identical code, configuration, contract, and transformation versions must produce byte-stable canonical values and equivalent manifests where timestamps are deliberately excluded from deterministic identity.

## 11. Output eligibility

An observation is eligible for a simulated decision only when:

1. its instrument version is valid for the event and available by the decision time;
2. its own availability time is no later than the decision time;
3. its exact revision was available by the decision time;
4. its source and snapshot manifests are complete and hash-valid;
5. required chronology, unit, range, uniqueness, and lineage rules pass;
6. it is not quarantined, rejected, superseded for that as-of time, or stale under its source contract; and
7. its evidence category and analytical role permit the intended claim.

If required evidence is unavailable, the output becomes `DATA_INSUFFICIENT` for that claim. MRIE may still present an independently valid Demand Proxy section but cannot relabel it as capital flow.

## 12. Mapping to the accepted warehouse foundation

Migration 1 already contains the generic `run_manifests`, `source_manifests`, `instrument_versions`, and `observations` lineage tables and the permanent evidence-category constraint. The v1 contracts add specification-level fields and semantics that are not all physical columns in Migration 1, including analytical role, session date, reference periods, source record identity, calendar, price basis, currency, supersession links, snapshot identity, and structured quality manifests.

Checkpoint 2B does not alter Migration 1 or create Migration 2. A future separately authorized implementation must produce an explicit field-to-column mapping and a new versioned migration where the accepted physical schema is insufficient. Until then, these documents and schemas are requirements, not executable storage behavior.
