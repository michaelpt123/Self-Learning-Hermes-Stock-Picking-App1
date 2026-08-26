# MRIE Phase 2 Initial Research Requirements

**Decision date:** August 25, 2026
**Version:** 0.1 — Checkpoint 2A baseline
**Status:** Initial requirements recorded; detailed contracts pending

## 1. User objective

The primary requested output is an explainable end-of-day view of:

1. which sectors show credible evidence that capital is leaving;
2. which sectors show credible evidence that capital is entering;
3. when a weakening-to-strengthening sector transition appears to be developing;
4. which governed instruments MRIE is monitoring; and
5. eventually, which individual-company tickers inside emerging sectors merit research attention.

The system must help the user investigate earlier without encouraging the user to chase a security solely because it has already risen. A monitored ticker or high score is a research lead, not a recommendation to buy or sell.

## 2. Cadence and cutoff

- Initial analytical cadence: end of day.
- Initial market session: regular U.S. trading session.
- Every later contract must define exchange calendar, timezone, close timestamp, availability lag, late correction policy, and the earliest eligible decision timestamp.
- Intraday acquisition, signals, alerts, and calculations are outside the initial scope.
- Report delivery cadence remains a later operating decision; end-of-day data does not itself authorize an automated daily report.

## 3. Initial monitored ETF universe

### Sector instruments

| Symbol | Sector |
| --- | --- |
| `XLK` | Technology |
| `XLF` | Financials |
| `XLI` | Industrials |
| `XLE` | Energy |
| `XLV` | Health Care |
| `XLY` | Consumer Discretionary |
| `XLP` | Consumer Staples |
| `XLU` | Utilities |
| `XLB` | Materials |
| `XLRE` | Real Estate |
| `XLC` | Communication Services |

### Cross-asset context

| Symbol | Intended context |
| --- | --- |
| `SPY` | Broad-market benchmark |
| `QQQ` | Growth and technology concentration |
| `IWM` | U.S. small-cap participation |
| `GDX` | Gold-miner equity behavior |
| `GLD` | Gold behavior |
| `TLT` | Long-duration U.S. Treasury behavior |
| `HYG` | High-yield credit behavior |
| `UUP` | U.S. dollar behavior |

These 19 instruments are the only initial monitored market universe. Phase 2 may define contracts for them but may not acquire their data.

## 4. Sector movement output contract

Every future sector-movement output must include:

- sector and ETF symbol;
- as-of market date and decision-eligible timestamp;
- evidence class: `OBSERVED_FLOW`, `ESTIMATED_FLOW`, or `DEMAND_PROXY`;
- source observation identifiers and units;
- lookback and lag;
- current value, comparable prior value, and direction;
- missing, stale, or conflicting-data status;
- confidence and governing claim label;
- component-level explanation; and
- methodology and transformation version.

The desired presentation contains separate ranked sections for:

1. credible capital-outflow evidence;
2. credible capital-inflow evidence;
3. weakening Demand Proxies;
4. strengthening Demand Proxies; and
5. possible contemporaneous transitions.

MRIE must not state that money is flowing into or out of a sector when the evidence consists only of price, relative strength, volume, breadth, or options behavior. Those are Demand Proxies. A transition may describe contemporaneous outflow and inflow evidence, timing overlap, scope, and confidence, but must not claim that the same dollars moved from one sector to another without direct evidence.

## 5. Individual-company ticker requirement

The user wants a concise list of individual-company tickers being followed within sectors showing emerging strength. Under the approved roadmap:

- company-level selection belongs to Phase 9 — Company and Management Engines;
- Phase 2 will define the future field, identifier, membership, provenance, and output requirements;
- any future candidate must show why it is followed and which sector evidence supports its inclusion;
- a candidate list must distinguish monitoring, research priority, and any later score;
- no candidate is an automatic buy recommendation; and
- a limited earlier constituent-watchlist capability would require a separate roadmap and authorization decision.

Until that later capability is authorized, MRIE follows only the 19 ETF and cross-asset symbols listed above.

## 6. SEC Form 4 boundary

MRIE has not implemented Form 4 analysis and did not generate the earlier Form 4-related idea described by the user. On August 25, 2026, the user explicitly supplied the public Form 4 Conviction Watch shared chat for conceptual MRIE review. MRIE preserved the chat's provenance and reusable methodology in [`references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md`](references/FORM4_CONVICTION_WATCH_SHARED_CHAT.md) and created a deferred experiment specification in [`experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md`](experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md).

SEC-reported corporate insider transactions remain an optional later Phase 9 Company Engine experiment. Any future use must be point-in-time and distinguish discretionary open-market purchases from grants, awards, option exercises, gifts, tax-withholding sales, predetermined plans, indirect holdings, and administrative transactions. Form 4 evidence alone cannot create an automatic buy recommendation.

The shared chat's ticker rankings, scores, entry zones, targets, stops, price reactions, and claimed daily watch are not MRIE evidence or functionality. They remain `NOT_VERIFIED` historical reference claims unless independently reconstructed later from governed point-in-time sources.

## 7. Data-source boundary

No source, vendor, subscription, API, add-on, credential, or dataset is selected or authorized at this checkpoint.

Phase 2 may create source-neutral contracts and later compare publicly documented source options. It may not:

- purchase or activate a subscription;
- connect an external API;
- accept or store credentials;
- download market data;
- create a source adapter;
- add a dependency;
- create a new migration or dataset; or
- begin Phase 3.

Phase 3 cannot begin until Phase 2 identifies at least one acceptable governed source and the user separately authorizes Phase 3.

## 8. TradingView Plus disposition

TradingView Plus may be used by the user as a human-facing charting, watchlist, hypothesis, and visual cross-checking companion. Screenshots, indicator names, and settings may be supplied for conceptual discussion.

TradingView will not become an MRIE machine-data source at this checkpoint. No credentials, exported chart data, alerts, Pine execution, or webhooks will be connected to MRIE. As reviewed on August 25, 2026, TradingView's published terms describe its market data as display-only and restrict non-display machine processing absent separate permission: <https://www.tradingview.com/policies/>.

## 9. Decisions still needed later

- desired report delivery cadence: daily, weekly, or both;
- acceptable future monthly source budget;
- whether direct fund-flow history is essential for the first report or may follow the initial Demand Proxy baseline;
- whether to retain the Phase 9 timing for individual-company candidates or separately propose a limited earlier constituent watchlist; and
- provider selection and licensing approval before Phase 3.
