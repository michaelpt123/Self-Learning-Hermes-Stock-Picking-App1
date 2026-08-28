# MRIE Phase 2 Checkpoint 2A Research Requirements and Evidence Contract

**Decision date:** August 25, 2026
**Completion-candidate date:** August 28, 2026
**Version:** 0.2 — Checkpoint 2A completion candidate
**Status:** Accepted August 28, 2026 at completion-candidate commit `dbd00a5d38b24bd0e598d151b9969565a8925be5`

## 1. User objective

The primary requested output is an explainable end-of-day view of:

1. which sectors show credible evidence that capital is leaving;
2. which sectors show credible evidence that capital is entering;
3. when a weakening-to-strengthening sector transition appears to be developing;
4. which governed instruments MRIE is monitoring; and
5. eventually, which individual-company tickers inside emerging sectors merit research attention.

The user wants future delivery through a daily end-of-day report plus a weekly summary. The user also wants MRIE to provide suggestions. In this contract, a suggestion means an explainable research lead supported by governed evidence, counterevidence, confidence, and limitations. It is not a recommendation or instruction to buy, sell, hold, size, enter, exit, or place a stop.

The system must help the user investigate earlier without encouraging the user to chase a security solely because it has already risen. A monitored ticker, ranked sector, high score, or suggestion is a research lead, not a recommendation to buy or sell.

## 2. Cadence and cutoff

- Initial analytical cadence: end of day.
- Initial market session: regular U.S. trading session.
- Desired future report delivery: one report after each completed U.S. market session plus one weekly summary after the final completed session of the week.
- The daily report must identify its market date, data cutoff, decision-eligible timestamp, data-health status, and any incomplete evidence before presenting research leads.
- The weekly summary must explain changes across the completed week, including strengthening and weakening sectors, persistence or reversals, evidence disagreements, and material data-quality limitations.
- Every later contract must define exchange calendar, timezone, close timestamp, availability lag, late correction policy, and the earliest eligible decision timestamp.
- Intraday acquisition, signals, alerts, and calculations are outside the initial scope.
- This delivery decision is a future product requirement. It does not authorize report generation, email delivery, alerts, scheduling, or any Phase 11 operational capability.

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

### 4.1 Initial Demand Proxy approach

The initial transparent baseline will use clearly labeled price trend, relative strength versus `SPY`, volume behavior, and breadth when governed breadth data is available. These components may support statements such as “strengthening demand evidence,” “weakening demand evidence,” or “research lead.” They may not support statements that institutional dollars entered or left a sector.

A future Demand Proxy suggestion must include:

- the sector, ETF, and as-of timestamp;
- the supporting components and lookbacks;
- important confirming and conflicting evidence;
- data-quality status and missing components;
- confidence and governing claim label;
- the reason the item merits research attention now;
- conditions that would weaken or invalidate the research thesis; and
- an explicit statement that the suggestion is not a trade recommendation.

### 4.2 Later ETF-flow evidence

Actual ETF-flow or assets-under-management evidence may be added only after Checkpoint 2C identifies an acceptable source, the user explicitly approves the source plan, Phase 3 acquisition is separately authorized, and the data passes the canonical contracts and quality gates. The later implementation must classify the measure as `OBSERVED_FLOW` or `ESTIMATED_FLOW` according to what the source actually provides.

ETF fund-flow evidence must not automatically be described as “institutional money.” MRIE may use that description only when the underlying source directly identifies the relevant investor class and the claim is traceable to that evidence.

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

### 7.1 Planning budget decision

The user has not imposed a fixed numeric ceiling. The planning policy is value-conscious and flexible: a source may be considered if its price is reasonable relative to a material improvement in quality, reproducibility, coverage, or delivery speed. Cost alone does not justify lower data integrity, and premium cost alone does not prove higher quality.

Checkpoint 2C must present at least three decision tiers where the market supports them:

1. a no-cost or lowest-cost defensible baseline;
2. a recommended value tier with the strongest quality-to-cost case; and
3. any premium tier only when its incremental benefit is specific and material.

For each tier, the evaluation must show quoted or published cost, licensing constraints, history, point-in-time limitations, expected quality, operational burden, unresolved risks, and the capability gained over the lower tier. No purchase, trial, account, credential, or connection may occur without separate explicit approval.

## 8. TradingView Plus disposition

TradingView Plus may be used by the user as a human-facing charting, watchlist, hypothesis, and visual cross-checking companion. Screenshots, indicator names, and settings may be supplied for conceptual discussion.

TradingView will not become an MRIE machine-data source at this checkpoint. No credentials, exported chart data, alerts, Pine execution, or webhooks will be connected to MRIE. As reviewed on August 25, 2026, TradingView's published terms describe its market data as display-only and restrict non-display machine processing absent separate permission: <https://www.tradingview.com/policies/>.

## 9. Decisions

### 9.1 Resolved in Checkpoint 2A

- Analytical cadence is end of day.
- Desired future delivery is a daily end-of-day report plus a weekly summary.
- The initial analytical approach uses clearly labeled price, relative-strength, volume, and breadth Demand Proxies.
- Early suggestions are explainable research leads, not investment recommendations.
- Actual ETF-flow evidence follows only after an acceptable source is approved and later phases are authorized.
- Source planning is value-conscious and flexible rather than governed by a fixed numeric cap; the user will review cost against specific quality and speed benefits before approving a source.

### 9.2 Decisions remaining for later checkpoints

- whether to retain Phase 9 timing for individual-company candidates or separately propose a limited earlier constituent watchlist;
- the exact future report delivery time, channel, holiday behavior, and late-data correction behavior;
- the source tier, provider, licensing terms, and actual expenditure approved after Checkpoint 2C evaluation; and
- whether any direct ETF-flow gap is acceptable for the first operational research release.

## 10. Requested-output mapping

| Requested output | Governing evidence class | First roadmap delivery point | Contract interpretation |
| --- | --- | --- | --- |
| Daily end-of-day view | Explicit mixture of available classes; never blended without labels | Phase 4 content; Phase 11 automated delivery | Each section retains its evidence class, cutoff, confidence, and data health. |
| Weekly summary | Explicit mixture of available classes; never blended without labels | Phase 4 content; Phase 11 automated delivery | Summarizes persistence, reversals, disagreements, and changes over completed sessions. |
| Sectors with credible capital outflow | `OBSERVED_FLOW` or `ESTIMATED_FLOW` only | Phase 4 after governed flow data exists | Demand Proxies must appear separately and cannot be relabeled as outflow. |
| Sectors with credible capital inflow | `OBSERVED_FLOW` or `ESTIMATED_FLOW` only | Phase 4 after governed flow data exists | Demand Proxies must appear separately and cannot be relabeled as inflow. |
| Weakening or strengthening sectors before flow data is available | `DEMAND_PROXY` | Phase 4 | Initial components are price trend, relative strength, volume, and governed breadth. |
| Possible weakening-to-strengthening transitions | Class retained for every component | Phase 4 baseline; Phase 5 historical transition ledger | Reports timing overlap and confidence without claiming the same dollars moved. |
| Visibility into monitored instruments | Descriptive universe metadata, not a flow claim | Phase 2 contract; Phase 3 governed data | Initial universe is the 11 sector ETFs and eight cross-asset instruments in Section 3. |
| Sector-level suggestions | Normally `DEMAND_PROXY` initially; later may include separate flow evidence | Phase 4 | Research leads require explanation, counterevidence, confidence, limitations, and invalidation conditions. |
| Individual-company suggestions within emerging sectors | Company-level evidence kept separate from sector evidence | Phase 9 unless separately changed | Candidates are research priorities, not automatic recommendations. |
| Actual ETF-flow evidence | `OBSERVED_FLOW` or `ESTIMATED_FLOW`, source-dependent | Phase 2C evaluation; Phase 3 acquisition; Phase 4 analysis | Requires approved licensing, provenance, point-in-time integrity, and quality validation. |

## 11. Checkpoint 2A exit assessment

The Checkpoint 2A completion candidate satisfies its documentation deliverables:

- the end-of-day analytical cadence is frozen;
- daily end-of-day and weekly-summary delivery requirements are recorded without authorizing operations;
- requested sector outflow, inflow, Demand Proxy, transition, monitored-instrument, and suggestion outputs are defined;
- every requested output is mapped to an evidence class and first governing roadmap phase;
- the 19-instrument initial universe is frozen;
- the Demand Proxy-first and later ETF-flow sequence is explicit;
- the Form 4 and TradingView boundaries remain explicit;
- the value-conscious source-budget policy is defined without selecting or purchasing a source; and
- remaining business decisions are identified for later checkpoints.

The user explicitly accepted this Checkpoint 2A baseline on August 28, 2026 and separately authorized Checkpoint 2B. That acceptance did not authorize Checkpoint 2C, source evaluation, a provider, expenditure, connection, credential, trial, download, data acquisition, or any later phase.
