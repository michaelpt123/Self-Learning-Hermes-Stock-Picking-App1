# MRIE Vendor Licensing and Coverage Questions

**Prepared:** August 28, 2026
**Checkpoint:** Phase 2, Checkpoint 2D
**Status:** Accepted and authorized for inquiry-only delivery; ready-to-send files prepared; not sent

## Instructions

These questions are intended for a written provider response from an authorized licensing or legal representative. A sales statement that is not incorporated into the applicable agreement is insufficient. MRIE should retain the response, responder identity, date, referenced product, applicable terms version, and any attached license inside the project before source approval.

No message has been sent. Sending a question, creating an account, starting a trial, supplying a credential, or purchasing a product requires a separate user decision.

## Core EOD request — Alpha Vantage

**Subject:** Written data-use and retention confirmation for private individual EOD research

Hello,

I am evaluating Alpha Vantage for a private, non-commercial, individual investment-research system called the Market Rotation Intelligence Engine (MRIE). The system would use an API programmatically, store data locally, and create private research reports. It will not redistribute raw data, sell data, serve external users, connect to a brokerage, or execute trades.

Before I create an account or purchase a plan, please confirm in writing:

1. Which plan permits automated non-display retrieval and analysis of daily data for the following 19 U.S.-listed ETFs: XLK, XLF, XLI, XLE, XLV, XLY, XLP, XLU, XLB, XLRE, XLC, SPY, QQQ, IWM, GDX, GLD, TLT, HYG, and UUP?
2. Does that plan include at least 400 trading sessions of raw daily OHLCV, adjusted close, cash distributions, split factors, and stable instrument identifiers for all 19 symbols?
3. May I permanently retain exact raw API responses, content hashes, normalized records, and encrypted/local backup copies solely for private audit and reproducibility, including after cancellation?
4. May I permanently retain and privately use derived returns, relative-strength measures, volume measures, breadth measures, classifications, scores, charts, and reports after cancellation?
5. Are there any exchange, professional-user, business-use, non-display, derived-data, storage, or post-cancellation fees beyond the displayed subscription price for this use?
6. What is the normal daily publication time for completed U.S. EOD records, in Eastern Time, and when are late corrections normally complete?
7. Can historical data be silently restated? If so, is a revision identifier, correction timestamp, change log, or original-as-received version available?
8. What exactly does daily `volume` represent, and are raw OHLC fields restricted to the regular session?
9. What adjustment basis is used for `adjusted close`, and how are dividends, return of capital, splits, and fund reorganizations represented?
10. Will you notify customers of material schema, methodology, entitlement, or license changes?

Please identify the controlling agreement and section for each use permission. A simple “yes” is helpful, but the applicable license language is required for final approval.

Thank you.

## Low-cost/free EOD request — EODHD

**Subject:** Written data-use, history, and retention confirmation for private individual EOD research

Hello,

I am evaluating EODHD for a private, non-commercial, individual investment-research system called the Market Rotation Intelligence Engine (MRIE). It would programmatically retrieve EOD data, store immutable local source snapshots, and create private derived reports. It will not redistribute raw data, sell data, serve external users, connect to a brokerage, or execute trades.

Before I create a free account, start any trial, or purchase a plan, please confirm in writing:

1. Does the free plan allow automated private non-display analysis, or is it limited to interactive evaluation?
2. Does the free plan provide raw OHLC, adjusted close, regular-session volume, dividends, and split events for all 19 ETFs listed below for the prior year?
3. Which paid plan provides at least 400 trading sessions for all 19 ETFs, and what is its current monthly price?
4. May I permanently retain exact raw responses, hashes, normalized records, and local backups for private audit and reproducibility after a free account closes or a paid subscription ends?
5. May I permanently retain and privately use non-reconstructable and reconstructable derived returns, ranks, charts, classifications, and reports after access ends?
6. Are the displayed “personal use” terms compatible with a private research system that uses scheduled internal API retrieval but has no external users or commercial distribution?
7. Are any exchange, professional-user, non-display, derived-data, storage, or post-cancellation fees required?
8. What is the normal EOD publication time and correction window? Can historical observations be silently restated, and is revision history available?
9. What does volume represent, what sessions are included, and what adjustment methodology is used for adjusted close?
10. Do bulk or date-specific endpoints ever return a different trading date from the requested date, and what response field must be used to detect that condition?
11. Will you notify customers of material schema, methodology, entitlement, or license changes?

Initial universe: XLK, XLF, XLI, XLE, XLV, XLY, XLP, XLU, XLB, XLRE, XLC, SPY, QQQ, IWM, GDX, GLD, TLT, HYG, and UUP.

Please identify the controlling agreement and section for each use permission.

Thank you.

## Breadth and later Estimated Flow request — Massive / ETF Global

**Subject:** Written ETF Global coverage, methodology, and retention confirmation for private research

Hello,

I am evaluating the ETF Global Constituents and, later, ETF Global Fund Flows products delivered through Massive for a private, non-commercial, individual investment-research system called MRIE. The system would store immutable local source snapshots and create private research. It will not redistribute raw data, serve external users, connect to a brokerage, or execute trades.

Before I create an account, start a trial, or purchase either add-on, please confirm in writing:

1. Do the individual add-on terms permit automated private non-display analysis and creation of derived breadth and flow measures?
2. May I permanently retain exact raw responses, hashes, normalized records, and local backups for audit and reproducibility after cancellation?
3. May I permanently retain and privately use derived breadth, estimated-flow, charts, classifications, scores, and reports after cancellation?
4. Does ETF Global Constituents include daily point-in-time history for XLK, XLF, XLI, XLE, XLV, XLY, XLP, XLU, XLB, XLRE, and XLC from at least February 2025 through the present?
5. For each constituent record, are ticker, stable security identifiers, weight, shares held, market value, `effective_date`, and `processed_date` available? How are cash, derivatives, duplicate share classes, and unpriced holdings represented?
6. Is `processed_date` the immutable first-received timestamp, the most recent processing timestamp, or something else? What time zone and time-of-day precision apply?
7. Are corrections appended with a new version and timestamp, or can past records be silently restated? Can the originally received version be retrieved?
8. Is every daily constituent set complete, or are some funds reported with delay? How are partial sets, missing funds, and late issuer files identified?
9. For ETF Global Fund Flows, is `fund_flow` calculated as change in shares outstanding multiplied by prior-day NAV? Please provide the exact formula, lag, distribution/corporate-action treatment, currency treatment, and source of NAV and shares outstanding.
10. Does the fund-flow product contain any directly reported creations/redemptions, or are all values calculated estimates? Does it identify any investor class? MRIE will otherwise classify it as Estimated Flow and not institutional flow.
11. Are the Constituents and Fund Flows add-ons each currently $99/month for an individual? Is a separate base subscription, exchange entitlement, professional classification, or other fee required?
12. Will you notify customers of material schema, methodology, entitlement, coverage, or license changes?

Please identify the controlling agreement and section for each use permission.

Thank you.

## Pass/fail rubric

The response passes only if all required uses are affirmatively permitted in controlling terms or a signed written addendum:

- automated private non-display retrieval and analysis;
- exact universe and history coverage;
- permanent immutable raw retention and local backups;
- permanent private derived-output retention and use;
- transparent correction/revision behavior;
- no incompatible deletion requirement;
- known account classification and total fee; and
- no redistribution or external-display right is assumed.

Ambiguous wording, silence, “usually,” a help-desk assurance without license authority, or a requirement to delete reproducibility inputs fails the gate.
