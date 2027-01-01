# MRIE MVP Daily FROM-to-INTO Hypothesis Protocol

## 1. Status and purpose

- **Policy ID:** `mrie.mvp.daily_from_into.v1`
- **Track:** Daily FROM-to-INTO research hypothesis
- **Horizon:** Next valid XNYS trading session
- **Status before first issuance:** Prospective protocol candidate
- **Status after first issuance:** Frozen v1 prospective protocol

This protocol defines one lean, deterministic daily research hypothesis about
which S&P 500 sector ETF is most likely to gain leadership (`INTO`) relative to
the sector ETF most likely to lose leadership (`FROM`) during the next trading
session.

The purpose of the track is to create an honest sequence of forecasts that can
be compared with what happened. It is not an order, trade instruction, or claim
that institutional fund flows have been directly observed. Price, relative
strength, and volume remain demand and flow proxies.

## 2. Separation from other MRIE tracks

This daily track is independent of both:

1. the frozen `mrie.next_day_policy.v1` action-quality gate and its existing
   prospective ledger; and
2. any weekly or multi-session hypothesis study.

The daily hypothesis must not change the frozen v1 gate, its thresholds, its
records, its denominator, or its `WORKING_HYPOTHESIS` / `NO_CLEAR_SETUP`
decision. A daily hypothesis may be issued when that gate says
`NO_CLEAR_SETUP`, but it must then be labeled best-available, low-confidence,
and non-actionable as appropriate.

Daily and weekly results must never be pooled. A weekly study requires its own
policy ID, cohort, issuance contract, resolution horizon, and scorecard.

## 3. Prospective start and no backfill

The first record may target only the first future XNYS session for which the
implementation and this protocol were already frozen before that session
opened.

No daily hypothesis may be reconstructed for an earlier session. Historical
examples, rehearsals, and backtests must be labeled retrospective and must not
enter the prospective daily ledger.

Once the first prospective issuance exists, a material policy change requires
a new policy version and a new prospective cohort. Existing v1 records remain
unchanged.

## 4. Complete sector universe

The candidate universe is exactly the 11 S&P 500 sector ETFs, in this fixed
tie-break order:

1. `XLK` - Technology
2. `XLF` - Financials
3. `XLI` - Industrials
4. `XLE` - Energy
5. `XLV` - Health Care
6. `XLY` - Consumer Discretionary
7. `XLP` - Consumer Staples
8. `XLU` - Utilities
9. `XLB` - Materials
10. `XLRE` - Real Estate
11. `XLC` - Communication Services

`SPY` is the benchmark used by the existing MVP sector metrics. It is required
input but is not an `INTO` or `FROM` candidate.

An issuance requires a complete, same-vintage, validated input row for every
sector and for `SPY`. The policy does not select from a reduced universe.

## 5. Eligible input and knowledge boundary

The source session is the latest completed XNYS session available from the
validated public end-of-day dataset. Inputs may contain only information whose
timestamp is at or before that source session's close.

The daily selector uses the six already-computed, cutoff-known factors in the
MVP next-session evidence row. `INTO` is selected by this exact order:

1. total signal votes, descending;
2. rank, ascending;
3. 5-session score change, descending;
4. 5-session relative strength versus `SPY`, descending; and
5. the fixed sector order in Section 4, ascending.

`FROM` uses the inverse first four priorities—signal votes ascending, rank
descending, score change ascending, and relative strength ascending—then the
same fixed sector order. The selected `INTO` is excluded from `FROM` selection.
The selector may not use a manual override, news learned after the cutoff, the
target-session open or premarket, a later prospective result, or the current
hit rate.

The exact six-factor evidence definitions and implementation identities are
part of this policy. Changing a factor, vote, priority, or tie-break is a
material policy change.

## 6. Issuance timing

The hypothesis is generated only after the source session has closed and its
complete end-of-day inputs have passed validation. Its target is the next valid
XNYS session determined from the exchange calendar, not merely the next
weekday.

The issuance must be durably published before the target session opens. A run
after the target open must not backdate a hypothesis for that session. It must
record a late or missed issuance and wait for a later eligible target.

There may be at most one successful v1 issuance for a target session. Repeated
launcher attempts must resolve to the same issuance or an explicit duplicate
no-op; they must not create competing forecasts.

## 7. Required issuance record

Each create-once issuance must include at least:

- policy ID and cohort ID;
- hypothesis ID;
- source session and target session;
- issuance time in UTC and America/New_York;
- knowledge cutoff;
- complete universe and fixed ordering;
- selected `FROM` and `INTO` sectors;
- complete six-factor evidence rows and selector inputs used for selection;
- a plain-language rationale;
- confidence and `actionable=false` research status;
- input snapshot identity and policy/configuration identity; and
- explicit confirmation that the target session had not opened.

The original issuance text and structured values are immutable. A later report
may display them, but it must not rewrite them after the outcome is known.

## 8. Resolution and primary score

Resolution occurs only after the target session has closed and its complete
daily data have passed validation.

For each selected sector, calculate the target-session open-to-close return in
percentage points:

```text
return_pp = 100 * (adjusted_close / adjusted_open - 1)
```

The adjustment basis must be internally consistent between open and close. The
primary pair spread is:

```text
pair_spread_pp = INTO_return_pp - FROM_return_pp
```

The primary outcome uses a fixed **0.01 percentage-point tie epsilon**:

- `WIN` when `pair_spread_pp > 0.01`;
- `LOSS` when `pair_spread_pp < -0.01`; and
- `TIE` when `-0.01 <= pair_spread_pp <= 0.01`.

The primary score tests the predicted relative rotation. `FROM` is a comparison
leg, not a short-sale recommendation.

## 9. Cost diagnostic

The report must also show a long-only `INTO` cost diagnostic using a fixed
**10 basis-point round-trip cost**:

```text
INTO_net_diagnostic_pp = INTO_return_pp - 0.10
```

The 10 basis points are subtracted from `INTO` only. They are not subtracted
from `FROM`, and they do not change the primary `WIN` / `LOSS` / `TIE` pair
score. This diagnostic is not a claim that an actual trade was placed or that
every account would incur the same cost.

## 10. Missing-data refusal

The policy fails closed when required data are absent, non-finite, stale,
mixed-vintage, duplicated, nonpositive where a positive price is required, or
otherwise invalid.

It must not:

- reduce the 11-sector universe;
- fill or interpolate a missing price;
- substitute a live or extended-hours quote for a validated daily bar;
- combine different provider vintages across symbols;
- carry forward a prior close as the target close;
- choose a different sector because the intended sector is missing; or
- score a partial target session.

An issuance-time refusal is recorded as `DATA_UNAVAILABLE` or another explicit
unscored terminal status. A resolution-time refusal remains unresolved or is
recorded as `UNSCORABLE_DATA`, according to the frozen ledger schema. Neither
status is a win, loss, or tie.

## 11. Append-only ledger

Issuance and resolution are separate, create-once records. A resolution must
reference exactly one immutable issuance and may not overwrite it.

Retries must be idempotent. A hypothesis may be resolved at most once. If an
error is discovered later, the original bytes remain preserved and a linked
correction or superseding record is appended. Historical records must not be
silently recalculated from revised provider data.

The daily ledger must remain physically and statistically separate from the
frozen v1 prospective ledger and any future weekly ledger.

## 12. Evaluation target and tuning prohibition

The research objective is to determine whether this fixed policy can achieve a
**65% win rate** on prospectively issued, resolved, non-tie hypotheses.

```text
win_rate = wins / (wins + losses)
```

Ties, pending records, late issuances, data refusals, and unscorable outcomes
must be reported separately and may not be removed to improve the denominator.
Every scorecard must show the observation count and should show uncertainty;
65% on a small sample is not sufficient evidence of repeatable performance.

The 65% objective is an evaluation target, not permission to tune adaptively.
Weights, inputs, ordering, thresholds, tie handling, horizon, cost diagnostic,
or outcome definitions may not be changed in response to interim results while
retaining the v1 label. A changed policy begins a new prospective cohort.

## 13. Research-only boundary

Every issuance and resolution must state:

> Research hypothesis only. Not investment advice, not a trade instruction,
> and not authority to deploy cash or place an order.

No result, including a 65% or higher observed hit rate, automatically promotes
this track into an action gate. Promotion would require a separate review and
an explicitly versioned decision policy. MRIE remains a research and
decision-support system and must not connect to a brokerage or execute trades.

## 14. Material version changes

The following require a new policy version and prospective cohort:

- a change to the universe or fixed order;
- a change to any selection input, definition, priority, or tie-break;
- a change to the data provider, adjustment basis, or knowledge cutoff;
- a change to the target calendar or horizon;
- a change to the entry, exit, tie epsilon, cost diagnostic, or scoring rule;
- a change to missing-data treatment;
- a manual or adaptive override; or
- any bug fix that can change selection or outcome semantics.

Pure presentation changes may retain the same policy version only when they do
not change stored values, selection, scoring, eligibility, or interpretation.

## 15. User-facing daily comparison

After resolution, the daily report should present:

1. **What MRIE hypothesized:** the original immutable `FROM` and `INTO`, reason,
   confidence, and target session.
2. **What happened:** both open-to-close returns, the pair spread, and the
   `WIN`, `LOSS`, or `TIE` result.
3. **Cost diagnostic:** the `INTO` return after the fixed 10 basis-point
   diagnostic.
4. **What it means:** a concise explanation of confirming and contradicting
   evidence, without rewriting the original hypothesis.
5. **Boundary:** research-only, with the frozen v1 action-gate status shown
   separately.

## 16. Derived outcome diagnosis

After a valid resolution exists, the report may derive a read-only explanatory
diagnostic from the exact issuance and resolution. The diagnostic is not a
ledger record and may not change selection, scoring, the original rationale,
or the observed outcome.

The daily diagnosis must distinguish:

- the mechanical reason for the `WIN`, `LOSS`, or `TIE`;
- frozen pre-session selector evidence from target-session observations;
- candidate pre-session predictor variables from causal explanations;
- a possible future walk-forward test from an active policy change; and
- an unavailable field from a zero or adverse observation.

Candidate variables are association hypotheses only. Calling them
“independent variables” does not prove statistical independence, causation, or
predictive value. One resolved day is never validation. Any new input or rule
that can change selection requires a new policy version and prospective cohort.
The v1 resolution retains price returns but not target-session volume, so v1
must not invent a volume-based explanation after the fact.

## 17. Autonomous daily-close operation

The local executor runs at **10:30 PM America/New_York each weekday**. This is
the operational daily-close window: it evaluates the latest completed regular
session after the public end-of-day provider's observed settlement delay, not
at the literal 4:00 PM bell when a complete validated cross-section has not
been reliable. Each wake performs one bounded launcher invocation only.

A separate same-task delivery watchdog runs at **10:50 PM
America/New_York**. It never runs or retries the pipeline. It reports a missed
schedule, an incomplete run, a retained failure, or the exact successful daily
comparison and next-session issuance. The project JSONL log and immutable
artifacts remain authoritative when chat delivery is delayed.

Market holidays and provider delays do not authorize a fabricated issuance,
partial cross-section, alternate source, or same-night blind retry. The local
computer must be online, awake, and connected for both scheduled layers.
