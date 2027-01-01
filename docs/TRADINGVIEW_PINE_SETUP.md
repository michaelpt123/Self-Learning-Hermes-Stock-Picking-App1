# MRIE TradingView Pine companion

## What this adds

`tradingview/mrie_overnight_rotation_radar.pine` is a manual TradingView visual
companion for the MRIE sector-rotation MVP. It studies whether an off-hours move
in one of the 11 sector ETFs survives the next regular-session open and first
hour while also outperforming or underperforming SPY.

It is an indicator, not a trading strategy. It creates no order, position,
portfolio instruction, or brokerage connection. Its price and volume readings
are demand/flow proxies; they do not prove ETF fund flows or identify the
investor behind a trade.

## Install it in TradingView

1. Open a standard candlestick chart in TradingView.
2. Open **Pine Editor** and create a new indicator.
3. Copy the complete contents of
   `tradingview/mrie_overnight_rotation_radar.pine` into the editor.
4. Save it, choose **Add to chart**, and use a 5-minute chart for the clearest
   default view. The supported intervals are 1, 3, 5, and 15 minutes so each
   15-, 30-, and 60-minute checkpoint lands on an exact bar close.
5. In the chart's session setting, choose **Extended trading hours** or **24h**.
   The script fails closed on regular-hours-only data.
6. Turn off dividend-adjusted chart prices. The indicator intentionally uses
   unadjusted tradable prices so the chart and measured levels should use the
   same basis.
7. Apply it separately to the official TradingView listings:
   `AMEX:XLK`, `AMEX:XLF`, `AMEX:XLI`, `AMEX:XLE`, `AMEX:XLV`, `AMEX:XLY`,
   `AMEX:XLP`, `AMEX:XLU`, `AMEX:XLB`, `AMEX:XLRE`, and `AMEX:XLC`.

The default benchmark is `AMEX:SPY`. Keep the benchmark fully qualified unless
there is a specific reason to use a different listing.

Without a primary NYSE Arca subscription, TradingView can internally serve an
`AMEX:` sector selection through its free Cboe feed and expose it to Pine as
`BATS:XLK`, `BATS:XLF`, and so on. The indicator accepts that substitution for
research continuity but labels the panel **CBOE INDICATIVE**. This is not the
same data coverage as the primary listing: short-interval price updates and
volume can differ, particularly outside regular hours. Use one feed consistently
when comparing observations; do not mix primary-feed and indicative-feed results
as though they were the same sample.

## What the script measures

At the close of the first confirmed chart bar in the next regular session, the
script locks:

- the last, high, low, and total volume observed after the previous regular
  close and before the new regular open;
- separate after-hours, overnight (when 24h data exists), and premarket moves;
- the total off-hours return and normalized relative return versus the selected
  benchmark;
- the actual opening gap and the fraction of the off-hours move retained at the
  open; and
- an off-hours volume ratio versus the median of prior comparable cycles.

It then records 15-, 30-, and 60-minute regular-session observations. The
60-minute result is the frozen primary outcome. The current session never
enters its own volume baseline.

A sector-specific dislocation requires both:

- an absolute off-hours move at least as large as the greater of 0.50% and 35%
  of the prior confirmed 20-session ATR; and
- relative movement versus SPY in the same direction of at least 0.10%.

A 60-minute **continuation is observed** only when all four evidence checks
pass:

- at least half of the off-hours move remains;
- the regular-session move continues by the greater of 0.10% and 10% of prior
  ATR;
- the directional move beats the benchmark by at least 0.10%; and
- cumulative regular-session volume is at least 1.50 times the median volume
  through the same window in prior valid sessions.

By default, the first 10 valid sessions build each volume baseline. A session
cannot use itself as prior evidence, so the first volume-eligible evaluation is
the following session. The panel freezes the number of prior samples available
to each 60-minute outcome; a separately labeled `next` count may increase after
that observation is stored. Changing a threshold or its history setting creates
a separate exploratory variant; do not combine its observations with results
from the default settings as though the policy were unchanged.

## Reading the states

- **UP/DOWN EXTENDING:** the move is larger than it was at the open and exceeds
  the noise floor.
- **UP/DOWN HOLDING:** at least half of the locked off-hours move remains.
- **UP/DOWN FADING:** some of the move remains, but less than half.
- **PRIOR CLOSE CROSSED:** the off-hours move has been fully rejected.
- **UP/DOWN CONTINUATION OBSERVED:** all four frozen 60-minute evidence checks
  passed. This is a retrospective research observation, not a forecast.
- **UP/DOWN MOVE REVERSED:** price and SPY-relative behavior rejected the
  original direction by the frozen evaluation point.
- **MIXED / UNRESOLVED:** evidence conflicts.
- **NO SETUP:** no sufficiently large, sector-specific dislocation exists.
- **DATA INCOMPLETE:** session, benchmark, price, volume, or coverage checks did
  not support a result.
- **FLAGGED: REPORTED CORPORATE ACTION:** TradingView reported a split or
  distribution that could distort the apparent move.

These are research classifications, not buy, sell, entry, exit, target, or stop
instructions.

## Optional human alerts

The script exposes two selectable TradingView alerts:

1. **MRIE off-hours dislocation locked** at the close of the first regular bar.
2. **MRIE 60-minute outcome ready** when the primary observation freezes.

For a single sector chart, set either alert to **Once Per Bar Close**.

For one watchlist alert covering all 11 sector ETFs, use a watchlist containing
only those sector symbols (SPY remains the indicator's internal benchmark), then
select the indicator plot **MRIE watchlist dislocation pulse** with the
operator **Crossing Up** and a value of `0.5`. Use the 5-minute interval and the
24-hour session. The plot stays at zero except for the one confirmed first
regular-session bar where the same locked-dislocation event pulses to one.
**Crossing Up** is required; the generic **Crossing** operator would also fire
when the pulse resets from one to zero on the following bar.

The pulse does not encode direction or a recommendation. When it fires, open the
sector chart and review the panel for the locked direction and supporting
evidence.

TradingView stores an alert as a server-side snapshot, so delete and recreate it
after changing the script, its settings, the symbol or watchlist, timeframe, or
session mode.

These alerts are for a person to review in TradingView, its app, or ordinary
notification channels. Under MRIE's current terms:

- do not enter a webhook URL;
- do not place credentials or secrets in an alert;
- do not export, scrape, or automatically ingest TradingView data; and
- do not route TradingView alerts or alert payloads into MRIE.

TradingView therefore remains a human visual companion rather than an MRIE data
source.

## Important data limitations

- Use a standard time-based chart. Heikin-Ashi, Renko, range, Kagi, line-break,
  and point-and-figure charts use synthetic or non-time-based prices and are
  rejected.
- **Extended** coverage includes premarket and postmarket bars but may not
  include the 20:00-04:00 overnight venue. The panel labels this **EXTENDED
  ONLY**. A **24H** label is shown only when TradingView reports that session.
- Pine cannot create bars the selected TradingView feed does not supply. A paid
  TradingView plan also does not by itself guarantee official real-time NYSE,
  Nasdaq, or NYSE Arca data. Verify the exchange-data status shown in your
  account and chart.
- A TradingView plan and a primary exchange-data subscription are separate.
  **CBOE INDICATIVE** is suitable for layout testing and exploratory research,
  but primary NYSE Arca data is preferred before relying on five-minute
  extended-hours price and volume observations for decisions.
- Sparse off-hours trading, large within-phase data gaps, halts, stale benchmark
  bars, missing volume, or an unsupported 24h session suppress the signal rather
  than creating a fallback. Each required phase must contain at least 30 minutes
  of chart bars, and a gap within one phase may not exceed the greater of 30
  minutes or three chart bars.
- Weekend and holiday cycles may still provide price context, but their
  off-hours volume is labeled multi-day and excluded from the ordinary
  off-hours volume baseline.
- Alerts run only on realtime bars. Historical chart markers are retrospective
  research, not proof that an alert was available or received at that time.
- The code uses confirmed chart bars and prior confirmed daily values, but a
  data provider can later correct its historical source data outside Pine's
  control.
- Corporate-action detection is a protective flag based on events TradingView
  reports to Pine; it is not a complete corporate-action calendar. Before relying
  on it, inspect known XLK, XLV, and SPY ex-distribution dates and confirm the
  flag appears by the first regular-session bar. Treat any unflagged event risk
  as a reason to exclude that session manually.
- All live values, including the opening lock, update only after a chart bar
  closes. On a 15-minute chart, the opening lock therefore appears around 9:45
  Eastern rather than at 9:30.

The Pine source is kept outside MRIE's canonical market-data and forecasting
pipeline. It must be pasted into TradingView manually; MRIE does not authenticate
to TradingView or retrieve any TradingView data.
