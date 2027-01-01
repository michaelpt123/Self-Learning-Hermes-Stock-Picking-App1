# After-Hours and Institutional-Activity Research

**Status:** RESEARCH-ONLY

**Reviewed:** November 26, 2026

## Bottom line

After-hours and overnight behavior is worth testing, but an after-hours price
increase is not automatically evidence that institutions are accumulating or
that the next regular session will continue higher. Thin liquidity, wider
spreads, news, attention-driven buying, opening auctions, and dealer inventory
can all create temporary moves. MRIE must test continuation and reversal rather
than assume either one.

The current MVP now contains adjusted regular-session daily OHLC and volume. It
can measure the opening gap, full-session high/low range, close location, and a
next-open-to-close proxy. It still cannot perform the after-hours test because
it has no extended-hours timestamp, quote, spread, or volume; no ordered
intraday path or opening-auction imbalance; no news-release timestamp; and no
investor identity.

## What the research supports

1. **After-hours prices are structurally less reliable.** The SEC identifies
   lower liquidity, wider spreads, higher volatility, uncertain prices, and
   competition with professional traders as material extended-hours risks.
   Source: [SEC, After-Hours Trading: Understanding the
   Risks](https://www.sec.gov/files/investor/pubs/afterhours.htm).
2. **Attention can produce an opening-price reversal.** Berkman, Koch, Tuttle,
   and Zhang find positive overnight returns followed by intraday reversals,
   concentrated in high-attention stocks and associated with retail buying near
   the open. This supports the user's observation as a testable pattern, not a
   universal rule. Source: [Paying Attention: Overnight Returns and the Hidden
   Cost of Buying at the
   Open](https://doi.org/10.1017/S0022109012000270).
3. **Overnight effects can decay.** New York Fed researchers report that the
   previously documented 2:00-3:00 a.m. equity-futures drift was approximately
   flat during 2021-2025 and that the closing-imbalance relationship weakened.
   A historical anomaly therefore cannot be assumed to persist. Source: [The
   Disappearing Overnight
   Drift](https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/).
4. **Sector rotation is observable in suitable order-flow data.** Chordia and
   Shivakumar's sector-order-flow research finds portfolio reallocation across
   sectors and stronger predictive content in large trades. Their institutional
   interpretation depends on signed trade-level order flow and trade size,
   which MRIE's current EOD ETF data do not contain. Source: [What Does Equity
   Sector Orderflow Tell Us About the
   Economy?](https://doi.org/10.1093/rfs/hhr067).
5. **Institutional orders can be spread over time.** Large desired trades are
   commonly divided into smaller executions, which makes gradual pressure
   plausible. It does not make investor identity or motive observable from an
   ETF's daily price and volume alone. Source: [How Efficiency Shapes Market
   Impact](https://conference.nber.org/confer/2010/MMf10/Farmer_Gerig_Lillo_Waelbroeck.pdf).
6. **Public position filings are too delayed for this signal.** Form 13F is
   quarterly and generally due within 45 days after quarter end. It can support
   slow ownership context, not next-day attribution or proof of profit-taking.
   Source: [SEC Form 13F
   FAQ](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f).

## MRIE claim boundary

MRIE may use phrases such as **buying-pressure proxy**, **selling-pressure
proxy**, **distribution-like behavior**, or **inferred reallocation** when the
underlying measurements support them. It must not label a move **institutional
accumulation**, **institutional distribution**, or **institutional
profit-taking** without a suitable direct dataset and a validated attribution
method.

## Required staged test

1. **Completed for the MVP:** add regular-session adjusted daily OHLC. This
   permits close-`T` signals, next-open gaps, next-open-to-close research
   proxies, full-session range, and close location. A daily bar does not prove a
   fill or the order of its high and low.
2. Add extended-hours data as a separate, quarantined analytical source with
   exchange timestamps, bid/ask or midpoint, spread, price, volume, timezone,
   market calendar, corporate-action treatment, and coverage diagnostics.
3. Measure after-hours return and relative volume, premarket return, opening
   gap, gap retention, first 15/30/60-minute continuation or reversal, and
   regular-session close.
4. Add news and earnings timing so an informative earnings response is not
   confused with a thin-liquidity attention move.
5. Compare the sector ETF with its constituent breadth. A credible sector move
   should normally have broader confirmation than one or two attention-heavy
   stocks.
6. Freeze thresholds before evaluation, execute retrospective chronological
   folds honestly, then accumulate a create-once prospective cohort. Include
   spreads and slippage before any tradability claim, and report base rates,
   precision, recall, false alarms, and stability by regime.

Until those steps are complete, after-hours behavior remains a promising
candidate feature rather than an MRIE signal.
