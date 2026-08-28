# MRIE Free-Source Assessment

**Assessment date:** August 28, 2026
**Checkpoint:** Phase 2, Checkpoint 2D
**Status:** Documentation only; no account, connection, API call, or download performed

## Short answer

Free sites contain useful pieces of the information MRIE needs, but no reviewed no-cost source provides the same governed package as the proposed paid combination: sufficient adjusted EOD history, permanent reproducibility rights, daily point-in-time ETF constituents, and historical ETF-flow inputs.

The best free sources are still valuable:

- EODHD's free API is a technically plausible core-price test source for the 19 ETFs because it documents 20 calls per day and one year of EOD history.
- Alpha Vantage's free API can collect the 19 ETFs forward within its documented 25-call daily limit, but its ordinary daily endpoint exposes only the latest 100 points unless a premium key unlocks full history.
- ETF issuer sites publish current or recent holdings, NAV, assets, and shares outstanding for many funds.
- SEC Form N-PORT data provides official fund holdings disclosures without a commercial data fee.
- FRED/ALFRED provides no-cost macroeconomic data and revision vintages, subject to series-specific rights and an API key for programmatic access.

None is authorized for MRIE use yet. “Free to view” does not by itself grant automated extraction, permanent storage, private derived analytics, or post-termination retention.

## Why one year is not the complete MRIE history requirement

The first research study reconstructs approximately six months. The approved deterministic baseline also anticipates 200-session moving-average and 52-week context. A six-month result needs the lookback history before the first studied date, not merely six months ending today.

The Phase 3 specification therefore requires at least **400 valid U.S. trading sessions** for the 19 ETFs:

- about 252 sessions for a 52-week warm-up;
- about 126 sessions for the six-month reconstruction window; and
- a small safety margin for holidays, missing records, and cutoff alignment.

A one-year or 100-observation free history can support adapter and quality evaluation, but it cannot support the full planned analysis without shortening indicators or silently starting them with insufficient history. MRIE will not make that quality tradeoff.

## Free-source matrix

| Free source | What it can contribute | Account/key | Critical limitation | MRIE disposition |
| --- | --- | --- | --- | --- |
| [EODHD free API](https://eodhd.com/financial-apis/quick-start-with-our-financial-data-apis) | One year of EOD OHLC, adjusted close, and volume for a symbol; 20 documented calls/day means the 19-ETF universe can fit in one daily pass. | Free account and API key required. | One year is shorter than the 400-session governed history target. Published material does not conclusively grant permanent raw retention, backups, derived reports, or post-account retention. | **Useful no-cost validation candidate only**, after separate account approval and satisfactory written licensing. Not a full-quality replacement. |
| [Alpha Vantage free API](https://www.alphavantage.co/documentation/) | Raw daily OHLCV for the 19 ETFs and forward collection within the published 25-call daily limit. | Free API key required. | `outputsize=compact` is limited to 100 daily observations; full history and the daily-adjusted endpoint are premium. Permanent raw-retention rights are not explicit. | **Useful forward/adapter validation candidate only.** Insufficient initial history. |
| [State Street SPDR fund pages](https://www.ssga.com/us/en/individual/fund-finder?type=etfs) | Current daily holdings, fund NAV/AUM, and product information for the 11 sector SPDR ETFs, SPY, and GLD. | Generally viewable without an account; some professional delivery uses restricted access. | No established public daily historical archive with immutable processed timestamps and no approved automation/retention license. | **Manual spot-check and issuer corroboration only.** Not the historical breadth source of record. |
| [iShares fund pages](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf) | Current/recent holdings, NAV, net assets, shares outstanding, distributions, and downloadable holdings for IWM, TLT, and HYG. | Generally viewable without an account. | Limited displayed as-of choices are not a complete daily point-in-time archive; automation and permanent-retention rights require confirmation. | **Manual spot-check and possible future corroboration only.** |
| [VanEck GDX page](https://www.vaneck.com/us/en/investments/gold-miners-etf-gdx/overview) | Current daily GDX holdings and fund information. | Generally viewable without an account. | Current holdings do not reconstruct the historical sector-ETF breadth universe; automation and retention remain unresolved. | **Manual spot-check only.** |
| [SEC Form N-PORT data sets](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) | Official structured fund reports, including portfolio holdings as filed, publication and accession provenance, and amendments. | No commercial account; SEC fair-access rules apply. | Current public data sets are quarterly publications of disclosed filings, not daily holdings. Public availability is delayed and the source does not supply EOD price bars. The bulk files are very large. | **Strong future audit/reference source**, not a daily breadth or flow substitute. No download authorized. |
| [FRED/ALFRED](https://fred.stlouisfed.org/docs/api/fred/overview.html) | Macro series, release/revision history, and vintage dates. | API key requires registration; browser downloads may not. | Rights differ by series; third-party series can carry restrictions. FRED is macro context, not ETF price, breadth, or flow. | **Best no-cost later macro candidate**, series by series and after separate approval. |
| Issuer NAV/shares snapshots | Forward snapshots could support a separately defined estimated-flow calculation. | Varies by issuer. | Multi-issuer, fragile, potentially inconsistent, no established six-month backfill, and no common processed/correction timestamp. It still would be `ESTIMATED_FLOW`, not institutional or Observed Flow. | **Possible future experiment**, not the initial source plan. |

## Free display sites that do not pass the source gate

Yahoo Finance, Stooq, ETF.com, VettaFi, ETF Database, Investing.com, Finviz, Koyfin free pages, and similar sites may help a person look at prices, holdings, or published flow summaries. MRIE cannot treat a convenient display page or an undocumented endpoint as an approved machine source without an explicit automation, storage, derived-use, and retention license plus adequate point-in-time semantics.

These sites may be used for human visual corroboration only if their terms allow it. They are not approved as canonical MRIE inputs.

## Quality-preserving no-cost strategy

There is a valid way to minimize cost without pretending the free sources are equivalent:

1. Obtain written licensing answers from EODHD, Alpha Vantage, and Massive/ETF Global without starting an account or trial.
2. If a free account is later separately approved, use it only for a controlled coverage and adapter evaluation; do not publish research from it.
3. Choose the lowest-cost core EOD source that passes retention, coverage, correction, and quality gates. EODHD remains the low-cost conditional candidate; Alpha Vantage remains the preferred conditional candidate from Checkpoint 2C.
4. Buy historical constituents only when the Phase 3 breadth-input checkpoint is authorized.
5. Buy the ETF-flow add-on only after the Demand Proxy baseline works and the user separately approves it.
6. Use official no-cost macro sources later where series-specific rights pass.

This approach can avoid premature spending. It does not shorten the history, omit breadth while claiming it exists, or relabel price behavior as fund flow.

## Conclusion

**Yes, free sites have much of the visible information in pieces. No, they do not currently provide the same complete, licensed, point-in-time, reproducible dataset MRIE needs.** The best immediate cost-control measure is to seek written rights answers before any account or payment, keep the paid components staged, and use free sources only where they pass the same quality and licensing gates.
