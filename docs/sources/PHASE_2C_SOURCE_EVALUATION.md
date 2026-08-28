# MRIE Phase 2C Source and Licensing Evaluation

**Evaluation date:** August 28, 2026  
**Checkpoint:** Phase 2, Checkpoint 2C  
**Contract baseline:** `mrie.contracts.v1` and `mrie.quality.v1`  
**Status:** Accepted at completion-candidate commit `6f4d24efa073452b024574e6b6c6b9342d7a18af`; no source selected or authorized

## Executive recommendation

MRIE should use a split-source plan. No reviewed retail source satisfies price, point-in-time breadth, ETF flow, macro vintages, licensing clarity, and permanent reproducibility by itself.

The recommended sequence for Checkpoint 2D review is:

1. **Core end-of-day candidate — Alpha Vantage premium:** validate all 19 initial instruments, raw and adjusted daily price/volume, distributions, splits, exact EOD availability, corrections, and the right to retain immutable raw responses for private individual research. It is the preferred technical candidate, but it is not yet approved because the published terms do not explicitly answer MRIE's permanent raw-retention question.
2. **Point-in-time breadth candidate — ETF Global Constituents through Massive:** evaluate the $99/month individual add-on for historical daily constituents. Its documented `effective_date` and `processed_date`, daily updates, and history from April 3, 2017 match MRIE's breadth and availability-time requirements unusually well. Purchase remains conditional on written license confirmation and coverage of the 11 sector ETFs.
3. **ETF-flow candidate — ETF Global Fund Flows through Massive:** evaluate the separate $99/month individual add-on only after the Demand Proxy baseline. MRIE must classify this product as `ESTIMATED_FLOW`, not `OBSERVED_FLOW` or institutional flow, unless the provider supplies contrary source-level evidence.
4. **Macroeconomic vintages — FRED/ALFRED:** use only approved series and preserve series-specific rights and attribution. ALFRED vintage dates are suitable for later point-in-time macro features. This source is not needed to start the minimal Phase 3 market-data pipeline.
5. **TradingView Plus — visual companion only:** continue using it for human chart review. Its published terms prohibit non-display machine processing, so it must not feed MRIE.

The staged expected cost is approximately **$149/month for the preferred Demand Proxy foundation** if the Alpha Vantage entry premium plan is confirmed at its currently displayed $49.99/month and ETF Global Constituents is approved at $99/month. Adding ETF Global Fund Flows later would bring the combined data cost to approximately **$248/month**. Prices are planning estimates only; taxes, annual discounts, exchange entitlements, business classification, and contract terms may change.

No payment should be approved until the provider answers the licensing and coverage questions in this document. Checkpoint 2D, not 2C, is the source-selection gate.

## What MRIE actually needs first

| Requirement | Initial need | Evidence class | Required source capability |
| --- | --- | --- | --- |
| Sector and cross-asset price behavior | Phase 3 | `DEMAND_PROXY` | Daily raw OHLCV, adjusted close or corporate actions, at least six months, stable identifiers |
| Relative strength versus SPY | Phase 4 | `DEMAND_PROXY` | Reproducible total-return inputs and cutoff consistency |
| Sector ETF volume | Phase 3 | `DEMAND_PROXY` | Daily consolidated or clearly defined volume |
| Sector breadth | Phase 4 | `DEMAND_PROXY` | Point-in-time ETF constituents plus constituent EOD data, with availability dates |
| ETF capital movement | Later Phase 4 | `ESTIMATED_FLOW` initially | Historical shares outstanding, NAV, effective date, processed date, documented calculation |
| Direct creations/redemptions | Optional later | `OBSERVED_FLOW` only if direct | Source-reported creation/redemption quantities with source provenance and availability time |
| Macro and regime context | Later Phase 4 | `DEMAND_PROXY` | Release timestamps and historical vintages |

Price, relative strength, volume, and breadth are never institutional flow. A vendor's use of the word “flow” does not override MRIE's evidence taxonomy.

## Evaluation criteria

Every candidate was assessed against the accepted contracts using these gates:

- coverage of `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`, `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`;
- at least six months of daily end-of-day history;
- raw and adjusted price semantics, distributions, splits, volume definition, stable identity, and trading calendar;
- event, effective, availability, retrieval, correction, and revision semantics;
- historical point-in-time constituents for breadth;
- explicit flow methodology and the ability to separate Observed Flow from Estimated Flow;
- documented API access, deterministic pagination, rate limits, and full-history retrieval;
- permission for automated internal research, local immutable raw storage, derived analytics, private reports, backups, and retention after cancellation;
- cost, contract length, account classification, and reproducibility; and
- no brokerage dependency, trade execution, political-trading data, or cross-project dependency.

## Source evaluation matrix

### Core end-of-day market data

| Candidate | Published offering | Contract fit | Licensing and retention | Decision |
| --- | --- | --- | --- | --- |
| **Alpha Vantage** | Official documentation describes 20+ years of raw daily OHLCV, a premium daily-adjusted endpoint with split and dividend events, 4,600+ ETFs, downloadable JSON/CSV, and a free limit of 25 requests/day. The public premium checkout offers higher-volume tiers; the entry tier is currently displayed at $49.99/month. | Good initial match for the 19 ETFs and later constituent prices. Corporate-action endpoints and both raw and adjusted series reduce transformation ambiguity. No historical correction-vintage feed or explicit source availability timestamp is documented. | Published terms expressly include private individual investment analysis, research, testing, and monitoring. They do not clearly grant permanent retention of provider responses or spell out derived-report rights after termination. Written confirmation is required. | **Preferred conditional candidate.** Validate coverage, retention, derived outputs, correction policy, and EOD cutoff before approval. |
| **EODHD** | The $19.99/month EOD Historical Data — All World plan advertises 30+ years, 100,000 calls/day, OHLCV, adjusted data, splits, and dividends. The free plan has 20 calls/day and only the past year. | Technically adequate for the 19-instrument price/volume baseline and inexpensive. Documentation notes that some bulk date requests silently return the prior trading day, so response dates must be validated. Point-in-time correction history is not documented. | Public pricing labels self-serve plans “personal use,” but the reviewed public material did not clearly resolve permanent raw retention, backups, derived reports, or post-cancellation rights. | **Low-cost fallback, conditional.** Use only after written licensing answers and a quality sample against the 19 instruments. |
| **Tiingo** | The $30/month Power plan advertises 30+ years, 10,000 requests/hour, 100,000/day, raw and adjusted EOD prices, distributions and splits. Tiingo says most US EOD prices arrive around 5:30 p.m. Eastern and corrections may continue through 8 p.m. | Strong data semantics and a useful correction window. Corporate-action endpoints and stable identifiers are attractive. | August 2026 terms prohibit persistent storage on the free Starter plan. Paid plans permit storage only while active and require deletion of Tiingo data after cancellation or downgrade; only non-reconstructable derived outputs may be retained. This conflicts with MRIE's immutable raw and reproducibility requirements. | **Not acceptable under standard terms.** Reconsider only with a separate written perpetual-retention license. |
| **Massive core stocks** | Individual plans list $0 for two years/5 calls per minute, $29/month for five years/unlimited calls, $79/month for ten years, and $199/month for 20+ years. EOD, reference data, and corporate actions are included. | Technical coverage is more than sufficient for the 19 ETFs. Massive provides adjusted and unadjusted split views but says stock history is not dividend-adjusted. | Published individual market-data terms say data is personal/non-business, generally display-only, and prohibit non-display use and derived works absent separate permission. That conflicts with MRIE analytics. | **Not acceptable as the core feed under published individual terms.** A separate written license would be required. |
| **Norgate Data** | Windows-local EOD database with Python support, corrected editions, historical index membership, delisted securities at higher tiers, and specialized breadth content. | Strong backtesting quality, but the proprietary updater/database and supported-integration model do not fit MRIE's direct immutable raw API architecture cleanly. Historical ETF-sector constituents are not established by the public material. | Subscription access ends on lapse; the EULA requires deleting content after termination while permitting retained derived data. | **Not recommended for MRIE's initial architecture.** Useful benchmark conceptually, not as the source of record. |
| **Financial Datasets** | $20 for 1,000 requests or $200/month for 100,000 requests; API and OpenAPI access with broad financial datasets. Terms permit internal and commercial analytics. | More expensive than needed for 19 ETF EOD bars; reviewed documentation did not establish point-in-time ETF breadth or ETF-flow coverage. | Standard terms require stopping use and deleting data when access ends. | **Not recommended for the initial market layer.** Retention conflict and no demonstrated breadth/flow advantage. |

### ETF breadth and flow

| Candidate | Published offering | Point-in-time strength | Evidence classification | Decision |
| --- | --- | --- | --- | --- |
| **ETF Global Constituents through Massive** | Separate $99/month individual add-on; daily updates; history from April 3, 2017; ticker, identifiers, weight, shares held, market value, effective date, and processed date. | Excellent on paper. Separating the date the holding was valid from the date received is directly compatible with MRIE as-of rules and reveals delayed issuer reporting. | Constituent observations support `DEMAND_PROXY` breadth calculations after joining point-in-time constituent prices. | **Preferred conditional breadth candidate.** Confirm all 11 sector ETFs, missing-history policy, corrections, raw retention, internal non-display analytics, backups, and private report rights in writing. |
| **ETF Global Fund Flows through Massive** | Separate $99/month individual add-on; daily updates; history from April 3, 2017; fund flow, NAV, shares outstanding, effective date, and processed date. | Effective/processed timestamps are unusually valuable and support honest lagging when an issuer reports late. | **`ESTIMATED_FLOW`.** In the provider's published SPY sample, the January 30 value equals the change in shares outstanding multiplied by January 29 NAV: `(1,042,582,116 - 1,047,232,116) × 601.877341 = -2,798,729,635.65`. The January 31 value follows the same prior-NAV formula. This is an inference from the published sample and indicates an estimate derived from issuer shares and NAV, not a record of individual investor or institution transactions. | **Preferred conditional Estimated Flow candidate.** Never call it Observed Flow or institutional flow. Confirm methodology, full universe, correction history, and licensing before approval. |
| **LSEG Lipper Global Fund Flows** | Institutional fund dataset with daily, weekly, and monthly estimated net flows. LSEG advertises U.S. flow history from 1992 and API/feed delivery; price is by quote. | Long history and institutional support, but likely excessive for the initial 19-instrument scope. | Explicitly estimated net flow, not Observed Flow. | **Premium fallback only** if ETF Global fails quality, coverage, or licensing review. Obtain a quote only with separate user authorization. |

### Macro and human visual review

| Candidate | Published offering | Decision |
| --- | --- | --- |
| **FRED/ALFRED** | Official API provides FRED and archival ALFRED series. The vintage-dates endpoint identifies dates when observations were released or revised. Access is no-cost for personal use with an API key, but third-party-owned series retain their own restrictions and attribution is required. | **Approved recommendation for later source planning, not yet selected or connected.** Use government/public-domain series only where practical, record source-level rights, and preserve vintage dates. |
| **TradingView Plus** | Human charts and alerts under the user's existing subscription. Published terms license market data for display and expressly prohibit non-display machine-driven processing and derived automated use. | **Visual companion only.** No exports, scraping, webhooks, credentials, or TradingView market data may enter MRIE without a separate written license. |

## Costed plans

### No-cost planning baseline — insufficient for the project goal

- Alpha Vantage free: 25 calls/day and only the compact recent daily series for the ordinary endpoint.
- FRED/ALFRED: no-cost macro/vintage access, subject to series rights.
- Existing TradingView Plus: visual confirmation only.

This can validate a handful of forward EOD observations but cannot defensibly backfill the six-month study with full adjustments, calculate point-in-time sector breadth, or provide ETF flow. It is not the recommended Phase 3 plan.

### Lowest-cost technical baseline — approximately $20/month, conditional

- EODHD EOD Historical Data — All World: $19.99/month.
- Official macro sources later: no incremental provider fee.
- Breadth: `DATA_INSUFFICIENT` until a constituent source is approved.
- ETF flow: `DATA_INSUFFICIENT` until a flow source is approved.

This preserves the Demand Proxy-first sequence but sacrifices breadth initially and leaves licensing clarity unresolved.

### Recommended staged baseline — approximately $149/month, conditional

- Alpha Vantage entry premium plan: planning estimate $49.99/month.
- ETF Global Constituents: $99/month.
- FRED/ALFRED later: no incremental provider fee.
- ETF flow remains `DATA_INSUFFICIENT` until the separate flow add-on is approved.

This is the best documented fit for daily EOD price, relative strength, volume, and point-in-time breadth without buying unused intraday capability. It depends on acceptable written licensing answers.

### Recommended later flow extension — approximately $248/month total, conditional

- Add ETF Global Fund Flows: $99/month.
- Store and report it only as `ESTIMATED_FLOW` with effective and processed dates.
- Continue showing Demand Proxy and Estimated Flow evidence separately.

The flow add-on should be bought only after the core pipeline and breadth baseline pass acceptance. Paying earlier would not make Phase 3 faster because flow calculations and reports are not yet authorized.

### Premium institutional alternative — price by quote

- LSEG Lipper Global Fund Flows or an equivalent institutional feed.

This is not recommended now. Its long history and institutional licensing may be valuable later, but a quote and contract review are justified only if the ETF Global product fails the defined checks.

## Mandatory written questions before purchase

The user or a later separately authorized procurement step should obtain written answers from Alpha Vantage and Massive/ETF Global:

1. May one individual use the API for automated, private, non-display investment research and scheduled internal reports?
2. May MRIE permanently retain exact raw API responses, normalized records, hashes, and backups after a subscription ends, solely for audit and reproducibility?
3. May MRIE retain and use derived returns, ranks, breadth measures, classifications, scores, charts, and private reports after cancellation?
4. Are all 19 initial ETFs covered for the full required history, including distributions, splits, raw OHLCV, and stable identifiers?
5. For ETF Global Constituents, are all 11 sector ETFs covered daily back to at least February 2026, and are corrections appendable or silently restated?
6. For ETF Global Fund Flows, is `fund_flow` calculated as change in shares outstanding multiplied by prior NAV, and what issuer or primary source supplies each input?
7. Are `processed_date` values immutable first-received dates, or can they change when history is corrected? Is a correction/revision timestamp or version available?
8. May MRIE retain snapshots of records as originally received so later revisions can be reproduced?
9. Do personal-use terms apply to the user's circumstances, and are any exchange, professional, business, or redistribution fees required?
10. Can the provider notify MRIE of material schema, methodology, entitlement, or licensing changes?

A vague answer, sales assurance without license language, or requirement to delete raw history is a failed gate.

## Known gaps and required labels

- **Observed ETF flow:** no reviewed affordable source established direct transaction-level creation/redemption observations with adequate licensing. Status: `DATA_INSUFFICIENT`.
- **Institutional flow:** ETF creation/redemption estimates do not identify the end investor. Status: `DATA_INSUFFICIENT`; the phrase must not appear as a factual MRIE output.
- **Historical price correction vintages:** no reviewed retail EOD source supplied a complete correction-vintage feed. Backfilled research must be labeled revised-history analysis; forward MRIE snapshots will preserve what was available to MRIE at each retrieval.
- **Publication timestamps:** most price providers publish a general EOD window rather than a per-record source availability timestamp. Phase 3 must use a conservative post-close cutoff and actual retrieval time.
- **Constituent coverage:** ETF Global's public documentation states global ETF coverage but does not publish a downloadable no-account list proving every MRIE ticker. Coverage must be verified before purchase or during a separately authorized trial.
- **Licensing:** the preferred plan is conditional. No provider passes the raw-retention gate until written terms do.

## Primary sources reviewed

- Alpha Vantage: [API documentation](https://www.alphavantage.co/documentation/), [support and free limits](https://www.alphavantage.co/support/), [premium plans](https://www.alphavantage.co/premium/), and [terms](https://www.alphavantage.co/terms_of_service/).
- EODHD: [pricing and coverage](https://eodhd.com/), [EOD API](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes), and [bulk EOD/corporate actions](https://eodhd.com/financial-apis/bulk-api-eod-splits-dividends).
- Tiingo: [pricing](https://www.tiingo.com/about/pricing), [EOD documentation](https://www.tiingo.com/documentation/end-of-day), and [August 2026 terms](https://api.tiingo.com/tos/).
- Massive: [stocks pricing](https://massive.com/pricing?product=stocks), [market-data terms](https://massive.com/legal/market-data-terms-of-service), [stocks API](https://massive.com/docs/rest/stocks), [ETF constituents](https://massive.com/docs/rest/partners/etf-global/constituents), and [ETF fund flows](https://massive.com/docs/rest/partners/etf-global/fundflows).
- Norgate Data: [overview](https://norgatedata.com/), [data content](https://norgatedata.com/data-content-tables.php), [Python/access methods](https://norgatedata.com/accessibility.php), and [license](https://norgatedata.com/subscribe/eula.php).
- Financial Datasets: [pricing](https://www.financialdatasets.ai/pricing), [terms](https://www.financialdatasets.ai/terms-of-use), and [provenance](https://docs.financialdatasets.ai/data-provenance).
- LSEG: [funds data catalogue](https://www.lseg.com/en/data-catalogue/funds) and [Lipper fund performance and estimated flows](https://www.lseg.com/en/data-analytics/asset-management-solutions/lipper-fund-performance).
- Federal Reserve Bank of St. Louis: [FRED/ALFRED API overview](https://fred.stlouisfed.org/docs/api/fred/overview.html), [vintage dates](https://fred.stlouisfed.org/docs/api/fred/series_vintagedates.html), and [terms](https://fred.stlouisfed.org/docs/api/terms_of_use.html).
- TradingView: [Terms of Use, including display-only and non-display restrictions](https://www.tradingview.com/policies/).

## Checkpoint 2C exit assessment

The source matrix, cost tiers, evidence classifications, gaps, and recommended staged plan are complete. No account, trial, key, source selection, purchase, connection, API call, download, provider-specific adapter, dependency, migration, database content, dataset, feature, score, report, alert, scheduled task, brokerage connection, or trading functionality was created.

Checkpoint 2C should be accepted only as a source-evaluation and recommendation record. Acceptance would not select or purchase a source. Checkpoint 2D would convert the preferred conditional candidates into a final source plan after the user decides whether to seek the mandatory written confirmations.
