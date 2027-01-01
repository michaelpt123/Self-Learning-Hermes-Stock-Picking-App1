# MRIE A+ Paper Setup Protocol v1

**Status:** FROZEN PROSPECTIVE PAPER STUDY  
**First target decision:** November 30, 2026 XNYS session  
**Product boundary:** Research and decision support only. This protocol creates
no recommendation, brokerage instruction, order, or cash authority.

## Purpose and separation

This cohort tests MRIE's strictest transparent long-sector setup before any
real-cash review. **A+** means only that every predeclared condition below is
met. It does not mean perfect, certain, safe, or guaranteed.

The existing next-session policy remains unchanged. A+ v1 is a separate
prospective cohort that reads its already-defined votes and statuses. It does
not retune, replace, or retrospectively relabel that policy. Every consecutive
XNYS target decision from the first target is retained, including abstentions,
overlap exclusions, early closes, operational misses, and unresolved records.

## Pre-open eligibility and deterministic selection

A primary A+ setup is eligible only when all of the following were known and
recorded before the target-session open:

1. The target is a normal, non-early-close XNYS session.
2. The sector has exactly six positive votes out of the six existing
   next-session factors: rank, 5-session relative strength, momentum
   acceleration, trend, volume confirmation, and 5-session Rotation Score
   change.
3. Its existing status is either `EXPLORATORY_LEAN` or
   `WORKING_HYPOTHESIS`. Inclusion of both statuses is intentional because
   this separate cohort is validating the strict 6/6 setup itself.
4. The scenario is `BULLISH`; the cohort is long-only.
5. The source and issuance satisfy the existing freshness, calendar, timing,
   completeness, and create-once requirements.
6. No primary A+ campaign is already open.

If more than one sector qualifies, select exactly one by lowest numeric rank,
then ticker in ascending ordinal order. No discretionary substitution is
permitted. A qualifying signal that arrives while a primary campaign is open
is recorded as `OVERLAP_ABSTENTION`; it is not silently omitted or counted as
another trial.

## Paper entry, exit, and outcome

- **Entry:** target-session adjusted open.
- **Exit:** adjusted close of the fifth consecutive XNYS session, counting the
  entry session as session one.
- **Cost assumption:** subtract 10 basis points from the sector's gross
  open-to-exit return as a fixed round-trip research cost.
- **Benchmark:** SPY open-to-exit return over the identical sessions.
- **WIN:** the sector's net return after cost is greater than zero **and** its
  gross return is greater than SPY's return.
- **LOSS:** every finite resolved primary result that is not a WIN, including a
  zero or mixed absolute/relative result.
- **Missing data:** no imputation or alternate date. Retain the campaign as an
  unresolved operational record until an eligible immutable resolution exists.

The campaign has no discretionary target, stop, early exit, extension, or
averaging rule. Maximum favorable excursion is calculated from entry through
exit using adjusted highs. Whether it reached 3% is **descriptive only**: it
does not change the exit, WIN/LOSS result, or cash-review gate.

## Cash-review gate

The cohort may become `REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY` only when every
condition below is satisfied at the predeclared review:

1. At least 126 consecutive XNYS target decisions have been retained.
2. At least 50 non-overlapping primary A+ setups have been resolved.
3. Observed WIN rate is at least 65%; at 50 trials this requires at least
   33 WINs.
4. The two-sided 95% Wilson interval for the WIN rate, using `z = 1.96`, has a
   lower bound greater than 50%.
5. Mean and median net return are both greater than zero.
6. Profit factor—sum of positive net returns divided by the absolute sum of
   negative net returns—is at least 1.25.
7. The worst resolved campaign return is at least -5%.
8. Maximum peak-to-trough drawdown of the sequential compounded paper equity
   curve is no greater than 10%.
9. Operational coverage is at least 95%, measured as target decisions with a
   valid timely decision record divided by all consecutive target decisions.
10. No eligible primary campaign is unresolved at review.
11. The eligibility, selection, entry, exit, cost, outcome, and review rules
    have not been tuned during the cohort.

Failure or insufficiency on any item leaves the state
`PAPER_ONLY_NOT_REVIEW_ELIGIBLE`. Passing every item means only that a manual
research review may begin. It does not authorize or recommend deploying cash,
choosing an account, sizing a position, connecting a broker, or executing a
transaction.

## Shadow-factor registry

The following externally reported ideas may be researched only as separately
versioned **shadow factors**. They do not alter A+ v1 eligibility, selection,
outcomes, or review thresholds. Each later cohort must freeze its exact formula,
data source, availability lag, expected direction, primary horizon, missing-data
rule, and multiplicity treatment before its first target open.

| Shadow candidate | Research purpose | Source |
| --- | --- | --- |
| Intraday momentum | Test whether timestamped intraday persistence adds information beyond the daily signal. | [DOI 10.1093/rfs/hhag036](https://doi.org/10.1093/rfs/hhag036) |
| Overnight reversal and extended-hours context | Test a precisely timed overnight/reversal hypothesis only after suitable extended-hours data are available; the SEC source establishes trading-risk context, not efficacy. | [SEC: Extended-Hours Trading](https://www.sec.gov/resources-for-investors/investor-alerts-bulletins/extended-hours-trading) |
| Market breadth | Test whether breadth expansion or deterioration confirms sector rotation. | [DOI 10.1016/j.econmod.2020.04.006](https://doi.org/10.1016/j.econmod.2020.04.006) |
| ETF flows | Test actual, appropriately timestamped flow data separately from MRIE's price/volume demand proxies. | [DOI 10.1111/fima.12396](https://doi.org/10.1111/fima.12396) |
| High-yield credit spread | Test whether credit-risk conditions improve regime filtering. | [FRED BAMLH0A0HYM2](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) |
| Implied-volatility regime | Test whether VIX level or change improves abstention or regime classification. | [Cboe VIX historical data](https://www.cboe.com/tradable_products/vix/vix_historical_data/) |

Historical exploration of a shadow factor is development evidence only. A
factor that appears promising must begin a later frozen prospective cohort; it
cannot be promoted into A+ v1 after observing this cohort's outcomes.
