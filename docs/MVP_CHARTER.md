# MRIE Market Rotation MVP Charter

**Status:** ACTIVE

**Authorized by:** the user's direct reset instruction on November 25, 2026

**Purpose:** show where sector leadership is, where it is strengthening or
weakening, how leadership changed over the prior six months, and what evidence
supports each conclusion. The normal research objective is a short-term sector
rotation opportunity measured over days or weeks, not a replacement for the
user's long-term investment portfolio.

**Active product priority:** the primary product surface is one best-available,
prospectively scored daily **FROM -> INTO** research hypothesis for the next
XNYS session. The frozen action gate remains separate and may still say
`NO SETUP` / no cash. Weekly research is retained as a deferred background
study and is never pooled with daily evidence.

## Product questions

The MVP answers eight practical questions:

1. Which S&P 500 sectors lead the market now?
2. Which sectors are gaining momentum and may become leaders next?
3. Which leaders are weakening or losing leadership?
4. When did leadership change during the prior six months, and how long did each
   episode last?
5. Historically, what happened over the next 3, 5, 10, 20, and 60 sessions
   after comparable signals?
6. Is there a sufficiently supported positive absolute-return and
   SPY-relative setup now, or is the honest conclusion **NO SETUP**?
7. What single best-available, prospectively scored daily **FROM -> INTO**
   research hypothesis does the evidence support for the next XNYS session,
   and, separately, does the frozen action gate identify a valid setup or say
   `NO SETUP` / no cash?
8. As a deferred background study, before each eligible week, what single
   weakening **FROM** sector and single strengthening **INTO** sector does the
   frozen evidence rule select, and does that pair satisfy its predeclared
   SPY-relative score after the week closes without being pooled with daily
   evidence?

## Short-term research orientation

- The typical research horizon is 3–20 trading sessions.
- A research candidate may remain an **extended-momentum exception** beyond 20
  sessions only when the same transparent evidence continues to support it.
  Such an exception is labeled separately and is not the normal MVP outcome.
  The 60-session evaluation remains useful context rather than a default
  holding promise.
- Expected return is adaptive evidence from comparable historical observations,
  not a fixed 3%–4% target or a promised return. The product reports sample
  size, distribution, uncertainty, and downside evidence alongside upside.
- MRIE never has to force a candidate. **NO SETUP** is a first-class daily
  conclusion when the evidence is weak, conflicting, negative in absolute
  terms, or insufficiently tested.

## Universe and data

- Benchmark: SPY.
- Ranked sectors: XLK, XLF, XLI, XLE, XLV, XLY, XLP, XLU, XLB, XLRE, XLC.
- Context only: QQQ, IWM, GDX, GLD, TLT, HYG, UUP.
- Source class: public unauthenticated end-of-day adjusted OHLC price and
  volume. The regular-session opening gap, intraday range, and close location
  are context fields, not Rotation Score inputs.
- History: enough sessions for indicator warm-up, at least six months of
  transition reconstruction, and chronological outcome evaluation.
- Every dashboard records source, retrieval time, last market session, freshness,
  and missing-data status.
- The current source does not contain point-in-time after-hours or premarket
  trades, an intraday path within each daily OHLC bar, or investor identity.
  After-hours continuation/reversal and institutional-profit-taking ideas are
  research hypotheses only until an acceptable source and its availability
  timing are separately validated.

## Transparent baseline

For each sector and each session, compute only from information available on or
before that session:

- 5-, 20-, and 60-session total return;
- 5-, 20-, and 60-session relative strength versus SPY;
- momentum acceleration;
- trend position;
- volume participation/confirmation;
- drawdown from the trailing high;
- cross-sector percentile ranks;
- an explainable 0–100 Rotation Score with published component weights;
- leadership state, episode duration, and transitions; and
- forward 3/5/10/20/60-session outcome evaluation kept separate from signal
  construction. The current validated baseline supplies 5/10/20/60-session
  outcomes; the 3-session outcome belongs to the short-horizon extension.

The first model is deterministic. No machine learning is needed for the MVP.

## Required product surface

A one-command refresh creates a portable local HTML dashboard and a machine-
readable snapshot. The dashboard shows:

- current leaders, rising sectors, weakening sectors, and possible next leaders;
- the complete 11-sector ranking and score components;
- relative-strength and rank history;
- leadership episodes and handoffs over the prior six months;
- historical forward outcomes and sample sizes;
- score-derived alerts compared with independently defined forward-realized
  rotation events, including precision, recall, false alarms, and lead time;
- one best-available, prospectively scored daily **FROM -> INTO** research
  hypothesis for the exact next XNYS session, including early-close status,
  cutoff-known evidence, and later immutable resolution, with the frozen action
  gate shown separately as setup / `NO SETUP` and cash / no cash;
- a separate live A+ paper-test scorecard showing each strict setup, fixed
  paper entry and exit, pending/resolved counts, wins and losses, uncertainty-
  adjusted performance, operational coverage, and every cash-review safeguard;
- a deferred background weekly rotation study with one immutable FROM/INTO
  hypothesis, cutoff-known rationale, fixed five-session window, three-leg
  outcome score, companion trade-capture observation, and complete
  abstention/miss ledger, kept separate from daily evidence;
- a user-friendly **Hypothesis vs what happened** section that places each
  retained daily, weekly, and A+ paper call beside its exact frozen-window
  outcome, while leaving pending horizons unscored and abstentions outside the
  win/loss denominator;
- cross-asset context;
- a plain-language methodology and limitations panel; and
- a bottom-of-report **Today's conclusion** that states the market condition,
  sectors with strengthening or weakening demand proxies, the best supported
  short-term setup or **NO SETUP**, the expected research horizon, the evidence
  and uncertainty, the primary invalidation risk, and what would provide the
  next confirmation.

If a refresh fails, it publishes a separate immutable HTML, Markdown, and JSON
failure report stating what failed, the likely cause, what was or was not
published, the safest suggested fix, and the identity of the last trusted
dashboard. A failure report never replaces the last trusted market dashboard,
never counts as a forecast result, and never recommends imputing missing bars or
combining symbols from different provider vintages.

## Claim and safety boundaries

- Price and volume can indicate demand pressure; they do not prove actual ETF
  creations, redemptions, or dollar fund flows. Label them **Demand/flow
  proxies**.
- Latest-revised public history is suitable for an exploratory MVP but is not a
  fully point-in-time institutional dataset. State that limitation.
- No feature may use future observations. Forward returns are evaluation labels,
  never score inputs.
- A score-derived alert and a forward-realized rotation event are different
  objects. The event label is defined independently from the Rotation Score and
  may be used only for later evaluation.
- Historical outcomes support adaptive probability and range statements; they
  do not justify a fixed-return promise, guaranteed target, or automatic action.
- End-of-day price or volume, an opening gap, or an after-hours move does not
  identify the investor behind a trade. MRIE must not label an observation as
  institutional profit-taking without direct, suitable evidence.
- MRIE provides research evidence, not personalized investment advice.
- No brokerage connection, order generation, trade execution, or autonomous
  trading is permitted.

## MVP completion definition

The reset is complete when an ordinary command can fetch current data, validate
it, calculate the indicators and transitions, produce the dashboard, and pass
focused tests for formulas, score bounds, missing data, deterministic output,
and no-look-ahead behavior.

The validated baseline may remain complete while the short-horizon extension is
active. The retained history has already informed development, so no slice of it
is represented as untouched. Chronological folds and the final retained window
are retrospective research only. Genuine out-of-sample evidence begins with the
create-once prospective paper ledger on target session November 27, 2026. Policy
v1 is not tuned through the initial review after 63 consecutive target sessions
or the final review after 126; every headline, explicit abstention, and
operational miss remains visible in the declared denominators.

The primary daily FROM-to-INTO research surface has its own independent,
append-only prospective ledger. It begins with its first future eligible
issuance after the daily protocol is frozen; it is never backfilled and does not
rewrite or borrow credit from the legacy frozen v1 ledger. Every eligible daily
issuance, resolution, tie, refusal, and operational miss remains visible. A 65%
win rate is an evaluation target, not adaptive tuning, action-gate promotion,
cash authority, or permission to pool daily and weekly evidence.

The stricter A+ setup cohort is a second, separately identified prospective
ledger, not a substitute for the consecutive-session ledger. It uses one frozen
long-only sector-ETF policy, non-overlapping five-session primary campaigns, and
create-once decision and resolution records. Cash review remains ineligible
until at least 126 consecutive target decisions and 50 resolved primary
campaigns satisfy every frozen performance, uncertainty, drawdown, coverage,
complete-ledger, current-target, and no-tuning safeguard. A passing result is
review eligibility only and never cash authority, a trade instruction, or a
brokerage action.

The weekly rotation study is retained as a deferred background prospective
shadow ledger. It does not modify, pool with, or borrow evidence credit from the
daily FROM-to-INTO ledger, legacy frozen daily v1, or A+ v1. When active, one
FROM/INTO pair is frozen before each eligible week, scored only from the first
adjusted open through the fifth adjusted close, and held unchanged for at least
26 scheduled decisions before rule review. No weekly result authorizes cash.
