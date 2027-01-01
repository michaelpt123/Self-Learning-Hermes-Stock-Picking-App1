# Market Rotation MVP Methodology

This document explains exactly what the MVP measures and what it does not
claim. The formulas are intentionally simple enough to inspect and challenge.

## Data and timing

The MVP uses public daily adjusted open, high, low, close, and volume for SPY,
the 11 S&P 500 sector ETFs, and seven context ETFs. The OHLC fields are adjusted
by the same factor as adjusted close. A signal dated `T` uses only observations
dated `T` or earlier. Adjusted prices are latest-revised history, so the MVP is
an exploratory research baseline rather than a fully point-in-time institutional
backtest.

A signal calculated at the close of session `T` is not available before session
`T+1`. Close-to-close research outcomes include the overnight interval and are
not represented as fully capturable after the signal. Adjusted open-to-close on
`T+1` is reported separately as a regular-session implementation proxy. A daily
bar still cannot establish a fill price, an intraday target/stop sequence, or
after-hours execution; those claims require timestamped intraday or
extended-hours data and a separately validated availability contract.

The current source also provides no investor identity. Volume, gaps, and price
reversals cannot establish that a large institution bought, sold, or took
profits. The hypotheses that after-hours movement leads the next regular session
or that institutional profit-taking explains an opening reversal remain
research-only and are not current score components or backtest claims.

## Short-term research objective

The normal research horizon is 3–20 sessions. The current baseline retains its
5/10/20/60-session evidence, and the short-horizon extension adds a 3-session
view. Sixty-session evidence is context. A rare move that remains supported
beyond 20 sessions is labeled **EXTENDED MOMENTUM** and is evaluated separately
from the ordinary short-term population.

MRIE does not impose a standard return target. It reports the realized
distribution, sample size, uncertainty, positive-return frequency, SPY-relative
outperformance frequency, and downside observations for comparable historical
conditions. If those data do not support a positive short-term setup, the
correct output is **NO SETUP**.

## Sector features

For each sector and session:

- **Return, L sessions:** `100 × (P[T] / P[T-L] - 1)` for `L = 5, 20, 60`.
- **Relative strength, L sessions:** the percentage change in the sector/SPY
  price ratio over `L = 5, 20, 60` sessions.
- **Momentum acceleration:** current 5-session relative strength minus the
  5-session relative strength observed five sessions earlier.
- **Trend:** the mean percentage distance of adjusted price from its trailing
  20- and 60-session simple moving averages.
- **Volume ratio:** trailing 5-session mean volume divided by trailing
  60-session median volume.
- **Volume confirmation:** `sign(20-session return) × (volume ratio - 1)`.
  Elevated volume therefore confirms the direction of the medium-term move.
- **Drawdown resilience:** percentage distance from the trailing 60-session
  high. A value closer to zero ranks above a deeper drawdown.

Volume confirmation is a **Demand/flow proxy**. It does not measure ETF share
creations, redemptions, or dollar fund flows.

## Rotation Score

Each session, each component is ranked across the 11 sectors and mapped to a
deterministic percentile from 0 (lowest) to 100 (highest). Equal component
values share their averaged percentile; final-score ties are ordered by ticker
symbol. The Rotation Score is the following weighted mean:

| Component | Weight |
| --- | ---: |
| 5-session relative strength | 15% |
| 20-session relative strength | 25% |
| 60-session relative strength | 20% |
| Momentum acceleration | 15% |
| Trend | 10% |
| Volume confirmation | 10% |
| Drawdown resilience | 5% |

The weights sum to 100%, so the final score remains between 0 and 100. A high
score means a sector ranks well across multiple price/volume demand proxies; it
does not guarantee future outperformance.

A session is scored only when all seven components are available for all 11
sectors. A partial cross-section is marked `NOT_EVALUATED` rather than allowing
the remaining sectors to appear artificially strongest or weakest.

## Leadership states

- **EMERGING:** a nonleader is building the three-session entry streak at rank 3
  or better.
- **LEADING:** rank 3 or better is sustained for three sessions.
- **WEAKENING:** a current leader has begun an exit streak at rank 6 or worse.
- **EXITED:** rank 6 or worse is sustained for three sessions, closing the
  leadership episode.
- **NEUTRAL:** no current entry, leadership, or exit condition.
- **NOT_EVALUATED:** insufficient history or missing data.

Persistence and the gap between entry and exit thresholds reduce one-day
whipsaws. Episode returns and relative returns are descriptive summaries, not
inputs to the score. If evaluability is interrupted, an active episode closes at
the last usable session with `DATA_INTERRUPTION`; it is never silently carried
across the gap.

A handoff links a closed predecessor to the nearest different-sector
confirmation within 10 trading sessions. A successor confirmed before the
predecessor exit is eligible only if it remained active through that exit;
otherwise it cannot be called the next leader.

## Forward outcome evaluation

For each historical sector-session score, the current baseline evaluator
calculates the later sector return relative to SPY over 5, 10, 20, and 60
sessions. The short-horizon extension also calculates 3-session absolute sector
return and absolute and SPY-relative outcomes at every evaluation horizon. It
aggregates observations into four score bands: Leader (80–100), Strong (65–79),
Middle (40–64), and Weak (below 40).

Forward observations are labels used only after a historical signal. They never
feed the signal or score. Daily samples overlap, so sample counts are not claims
of statistical independence; the dashboard reports them as descriptive evidence.

## Next-session paper hypotheses

At each completed XNYS close, policy v1 assigns six transparent votes to each
sector: current rank, 5-session relative strength, momentum acceleration, trend,
signed volume confirmation, and the 5-session change in Rotation Score. A
top-three rank votes positive, a bottom-three rank votes negative, and a middle
rank is neutral. Each other factor votes by its sign. Four or more net positive
votes is **BULLISH**, four or more net negative votes is **BEARISH**, and every
other total is **MIXED_OR_FLAT**.

A directional sector is promoted from an exploratory lean only when its own
retrospective cohort has at least 30 observations, a descriptive hit rate above
50%, and lift above 1.05 times that sector's unconditional baseline. When
adjusted OHLC history exists, this gate uses the next-session open-to-close
proxy; otherwise it falls back to the non-capturable close-to-close forecast
label. These thresholds are a screening rule, not an estimated probability.

The outcome label is **BULLISH** only when both the sector's next-session return
and its return relative to SPY are positive, **BEARISH** only when both are
negative, and **MIXED_OR_FLAT** otherwise. The sign boundary is effectively zero
and does not account for spreads, slippage, taxes, or materiality. Therefore the
output is a paper hypothesis, not evidence of a tradable edge.

The calendar names the exact next XNYS session. A missing session is censored;
the system never silently treats `T+2` as `T+1`. Early-close targets remain in a
separate review bucket and cannot be promoted by ordinary full-session history;
without an early-close-specific validated cohort the headline explicitly
abstains.

## Independent forward-realized rotation events

Score-derived alerts must not define the outcome they are judged against. The
primary realized-event label therefore uses prices and a fixed 10-session
forward window, not the Rotation Score, its component percentiles, or a
leadership state:

1. At candidate event session `E`, form the **prior leader set** from the three
   sectors with the highest trailing 20-session sector/SPY relative return using
   observations available through `E`.
2. Form the **forward leader set** from the three sectors with the highest
   realized sector/SPY return from the close of `E` through the close of
   `E+10`.
3. A sector is a realized destination only when it enters the forward leader set
   from outside the prior leader set and has both a positive absolute return and
   a positive SPY-relative return over that forward window. Prior leaders that
   leave the forward set are source candidates; the evidence need not force a
   source when none is supported.
4. Qualification must persist for three consecutive candidate dates.
   Consecutive qualifying dates for the same destination are then collapsed
   into one realized event episode beginning on the earliest qualifying
   session. This removes repeated same-sector rolling-window labels, but it does
   not make different sectors or nearby episodes statistically independent.

The 3-, 5-, and 20-session versions are secondary horizon labels using the same
construction; 10 sessions is the primary matching label. Sixty sessions remains
longer context. Because these labels deliberately use future prices, they are
available only to the evaluator after the complete horizon has elapsed and can
never be an input to a contemporaneous alert.

## Score-alert matching and diagnostic metrics

A score-derived alert freezes the dashboard's historical **Rising** rule: the
sector is not already a leader and is either **EMERGING** or has both a positive
five-session score change and positive momentum acceleration. The five strongest
daily candidates are retained. Continuing alert dates and dates separated by
the frozen five-session cooldown are collapsed into one alert episode. For
evaluation, process events chronologically and match each realized 10-session
event to the earliest unmatched same-sector alert strictly one through ten
sessions before event onset. Each alert and each event may be used at most once.

- **Precision:** matched eligible alerts divided by all eligible alerts.
- **Recall:** matched eligible events divided by all eligible events.
- **False-alarm rate:** unmatched eligible alerts divided by all eligible
  alerts.
- **Miss rate:** unmatched eligible events divided by all eligible events.
- **Lead time:** event-onset session minus alert session for matched pairs,
  reported as a distribution rather than only an average.

Precision is compared with the fraction of otherwise eligible sector-days that
have any same-sector event in the same one-through-ten-session window. The
report publishes this sector-day window base rate and the alert precision lift
over that base. A precision percentage without this comparator is not evidence
of useful prediction.

An alert is censored, rather than called a false alarm, when the data end or a
quality interruption prevents observation of its complete ten-session match
window and the event's complete forward horizon. An event is excluded from
recall when its full preceding match window cannot be observed. Missing or
unevaluable cross-sections never become negative examples. Matching is
one-to-one, and neither overlapping sector-days nor secondary horizon labels are
reported as independent event counts.

Six fixed one-session-lead diagnostics separately inspect positive 5-session
relative strength, positive 20-session relative strength, positive momentum
acceleration, positive trend, positive volume confirmation, and positive
five-session score change. Each reports raw denominators, event coverage,
precision, base event rate, lift, and false alarms. These are correlated
candidate indicators—not six statistically independent causes—and none may be
described as appearing "virtually every time" unless both its coverage and
precision remain strong across retrospective chronological periods and the
separately accumulated prospective cohort.

## Retrospective chronology and prospective evaluation

The retained historical sample has already been inspected during development.
It therefore contains no epistemically untouched holdout. The implementation
still executes expanding chronological research folds with one-session purges:
each fold calibrates on its earlier training block and evaluates the immediately
following block without refitting. A final retained window is reported as
`TERMINAL_WINDOW_EXPOSED_NOT_UNTOUCHED`, never as independent validation.

Genuine unseen evidence begins prospectively. Before each target opens, one
create-once issuance records policy and code hashes, source snapshot identity,
the information cutoff, exact target calendar, all sector hypotheses and
abstentions, and one daily headline or explicit abstention. Outcome fields are
prohibited from the issuance; later resolution is a separate append-only record.
The first target is November 27, 2026. Policy v1 is frozen without tuning through
the initial checkpoint after 63 consecutive target sessions and the final
checkpoint after 126. Every session counts once, including abstentions and
operational misses; early
closes are retained and reviewed separately. Each outcome will bind the first
eligible zero-lag source snapshot retrieved after the target close. Later
provider revisions may be disclosed only as separate append-only corrections;
they do not silently rewrite the original prospective score.

The cohort is the consecutive XNYS target-session sequence beginning November
27, 2026—not a convenient subset. A data outage or failure to issue before the
open is an operational miss in the coverage denominator and may not be silently
skipped. Directional accuracy is calculated only on resolved directional
headlines; abstentions and operational misses remain visible in coverage and do
not count as either correct or incorrect directional calls.

### Operational completeness and scheduled refresh

The daily prospective cohort has a separate create-once operational-status
ledger. `MISSED_ISSUANCE` records that no timely pre-open issuance exists for a
scheduled target. `MISSED_PRIMARY_SOURCE_VINTAGE` records that an issuance
exists but the first eligible zero-lag post-close source vintage needed for its
primary resolution was missed. Both statuses are terminal, unscored, never
backfilled, and excluded from directional accuracy while remaining visible in
operational coverage.

An operational status may be published only after a completed downloaded
source run establishes the relevant calendar and source evidence. Reports and
the dashboard show statuses only from retained create-once records; they never
infer or synthesize a status from an absent file.

Every daily, A+, and weekly source binding is replay-validated before it is
used. The retained snapshot and report completion markers must be byte-identical
and `COMPLETE`; their run ID, source timestamp, latest completed session,
market-file SHA-256, and source record must agree exactly. Completed-session lag
must be an actual integer equal to zero—booleans, numeric strings, and equivalent
floating-point values are rejected—and the source cutoff may not extend beyond
the record's declared information boundary.

The daily issuance is rebuilt from the exact retained `analysis.json`
next-session hypothesis. A+ decisions are rebuilt chronologically from that
retained daily issuance. Weekly decisions are rebuilt from the exact retained
rankings and complete candidate table. Resolutions are independently rebuilt
from the hash-bound retained `market.csv`; duplicate, orphaned, cross-bound,
noncanonical, or content-altered records are refused. Newly written market CSVs
use 17-significant-digit round-trip formatting so retained binary floating-point
prices can be reproduced rather than silently rounded. The one historical
lower-precision abstention remains readable only through its explicit
compatibility path and cannot support a fabricated directional outcome.

Initial scorecards and completion markers are retained-only views. Planned
records are excluded until both snapshot and report completion markers and the
latest dashboard have been durably published. Only then are dependency-ordered
create-once records written, with an exact root readback after each write; a
caller-frame display successor reads the now-retained ledgers without a second
download or a second decision. If a later publication fails, earlier successful
records remain retained for inspection. The same invocation performs no
automatic retry, overwrite, deletion, or cleanup of that partial evidence.

The approved weekday 6:15 PM `America/New_York` app heartbeat invokes
`scripts/mvp_scheduled_refresh.py` once per scheduled wake. The project-local
launcher refuses overlapping runs, enforces a 15-minute bound, retains local
start and terminal logs, and uses only the MVP's public unauthenticated market
data path. It is research automation only and cannot connect to a brokerage,
place an order, or execute a trade.

## Live A+ paper cohort

The A+ cohort is a separate prospective paper test for rare, fully aligned
sector setups. “A+” is a deterministic label, not a guarantee. On a regular
XNYS target session, a candidate must be a bullish `WORKING_HYPOTHESIS` or
`EXPLORATORY_LEAN` and must have all six frozen positive votes: rank, five-day
relative strength, momentum acceleration, trend, volume confirmation, and
five-day score change. If more than one sector qualifies, the lowest numeric
rank wins, then symbol ascending. At most one primary candidate is issued.

The paper entry is the target session's adjusted open. The paper exit is the
adjusted close of the fifth XNYS session, counting entry day as day one. Primary
campaigns do not overlap, 10 basis points of round-trip research friction are
deducted, and a win requires both a positive net sector return and a positive
gross sector return relative to SPY over the identical window. A 3% maximum
favorable excursion is descriptive only; it is not an assumed intraday exit.

The review gate is deliberately stricter than a raw 65% hit rate. It requires
126 consecutive retained target decisions, at least 50 resolved primary
campaigns, observed wins of at least 65%, a 95% Wilson lower confidence bound
above 50%, positive mean and median net returns, profit factor of at least 1.25,
worst trade no worse than -5%, compounded drawdown no greater than 10%, at least
95% operational coverage, no unresolved primary campaign, and no policy tuning.
The scorecard also requires zero unrecorded target dates through an explicit
current-refresh target boundary and requires that exact current target to have a
retained decision. This prevents either an interior gap or a missing trailing
decision from being hidden by a later consecutive streak. Passing produces only
`REVIEW_ELIGIBLE_NOT_CASH_AUTHORITY`.

A+ coverage, campaign state, wins, losses, and promotion checks are calculated
only from the canonical retained issuance and resolution directories. An
in-memory decision planned by the active refresh cannot improve coverage or
appear in the scorecard that certifies that refresh's initial completion.

Regular-session relative momentum, overnight/open retention, sector breadth,
ETF-flow surprise, and credit/volatility/rates regime vetoes are registered as
shadow factors. They are measured separately and cannot select, filter, score,
or resolve a v1 primary campaign. Promotion would require a separately frozen
prospective policy; favorable retrospective anecdotes are insufficient.

## Weekly FROM/INTO rotation game

The weekly game is a separate prospective shadow cohort governed by
`docs/MVP_WEEKLY_ROTATION_GAME_PROTOCOL.md`. Before the first target-session
open, it binds the final completed prior XNYS session, retains the complete
candidate table, and deterministically selects one weakening FROM sector and
one strengthening INTO sector—or records a calendar/evidence abstention. A
missed 10:00 PM America/New_York publication deadline is an operational miss
and is never backfilled.

Only a downloaded public-EOD refresh can mutate this ledger. Deadlines use the
first actual XNYS session, including Monday-holiday weeks. Each create-once
weekly record is written only after its exact source run is complete; a
non-issuing caller-frame successor then updates the friendly dashboard without
another source contact. Every resolution is cross-validated against its exact
issuance before publication.

Weekly coverage and outcomes likewise come only from canonical retained
issuances, operational misses, and resolutions. Candidate evidence is rebuilt
from the bound analysis rankings, and price outcomes are rebuilt from the bound
market CSV. A current-week progress calculation is descriptive only: it cannot
create or alter the immutable end-of-week resolution.

The unchanged target window is the first session's adjusted open through the
fifth session's adjusted close. The primary result awards one strict point when
INTO beats SPY, one when FROM trails SPY, and one when INTO beats FROM. Three
points confirms the proposed rotation, two is partial/mixed, and zero or one is
disconfirmed; equality fails. A separate 10-basis-point trade-capture
observation cannot change that rotation result. Price and volume remain
demand/flow proxies, not actual fund flows or identified institutional capital.

Version 1 remains frozen for at least 26 scheduled weekly decisions. This
cohort cannot change the daily policy, A+ campaign, deployment gate, cash stage,
or any trading decision.

## Interpretation boundary

Use the dashboard to organize research: identify current leadership, watch
strengthening challengers, recognize weakening incumbents, and compare today’s
signals with historical outcomes. It is not personalized investment advice and
does not place or recommend trades.

The dashboard ends with **Today's conclusion** in plain English. It summarizes
the market condition, strengthening and weakening demand/flow proxies, the best
supported short-term setup or **NO SETUP**, the expected research horizon,
historical evidence and uncertainty, the main invalidation risk, and the next
observable confirmation. A relative leader that still has a negative absolute
setup cannot be presented as a positive long opportunity.
