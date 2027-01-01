# MRIE Weekly Rotation Game Protocol v1

**Status:** FROZEN PROSPECTIVE SHADOW STUDY  
**First target week:** November 30 through December 4, 2026  
**Product boundary:** Research and decision support only. This game creates no
recommendation, order, brokerage instruction, position size, or cash authority.

## Purpose

The weekly rotation game turns MRIE's central idea into a scoreable forecast:
before a target week begins, identify one sector whose relative demand appears
to be weakening (**FROM**) and one sector whose relative demand appears to be
strengthening (**INTO**), state why, and preserve the call before observing the
week's prices.

The study measures adjusted-price and volume demand proxies. It does not prove
that the same dollars, a particular institution, or any identifiable investor
moved between the two sectors.

This is a separate shadow cohort. It cannot alter or receive evidence credit
from the daily prospective ledger or the A+ paper cohort, and its results do not
count toward the A+ 65% review gate.

## Weekly clock and immutable ledger

1. The information cutoff is the official close of the final completed XNYS
   session before the target week.
2. One create-once decision is retained for every scheduled target week.
3. The operational publication deadline is 10:00 PM America/New_York on the
   calendar day immediately before the target week's first XNYS open. The
   decision must always be published strictly before that open.
4. A late or missing decision is `OPERATIONAL_MISS`; it is never backfilled.
5. A target week must contain exactly five normal XNYS sessions. A holiday week
   or a week containing an early close is retained as `CALENDAR_ABSTENTION` so
   unlike windows are not silently pooled.
6. A valid evidence set that produces no eligible pair is retained as
   `EVIDENCE_ABSTENTION`.
7. Once published, the pair, evidence, window, and scoring rules cannot be
   revised. A material change starts a new prospective version.

### Publication integrity

- Only a live downloaded public-EOD refresh may issue, resolve, or record an
  operational miss. A caller-supplied frame is display/test input only and can
  never mutate the weekly ledger.
- Holiday deadlines are calculated from the first actual XNYS session, not
  assumed to fall on Sunday.
- A weekly create-once record is published only after both completion markers
  and the latest-dashboard write prove its exact source run completed. A
  caller-frame display successor then reads the retained ledger without a
  second market-source contact or second weekly decision.
- Resolution publication requires the exact retained issuance so the pair,
  target window, policy, and issuance ID are cross-validated before the
  create-once write.

## Allowed evidence

The decision may use only cutoff-known, hash-bound MRIE evidence for SPY and the
11 sector ETFs:

- current rank, Rotation Score, and leadership state;
- 5-, 20-, and 60-session returns and relative strength versus SPY;
- momentum acceleration, trend, signed volume confirmation, and drawdown;
- five-session Rotation Score change; and
- already-published daily and A+ records whose own cutoff is no later than the
  weekly cutoff.

Historical outcomes may be displayed as descriptive calibration context but
cannot change the v1 selection rule. Post-cutoff prices, news, after-hours or
intraday claims, inferred investor identity, actual-flow claims, and later
provider revisions are prohibited from the primary issuance.

## Frozen v1 pair selection

The evidence votes use the existing daily definitions: rank is positive for a
top-three sector, negative for a bottom-three sector, and neutral otherwise;
the other five votes use the sign of 5-session relative strength, momentum
acceleration, trend, signed volume confirmation, and 5-session score change.

### FROM pool

A sector is eligible as FROM only when it:

- ranks in the bottom three;
- has negative 5-session relative strength versus SPY;
- has negative trend; and
- has negative signed volume confirmation.

Choose the eligible sector with the lowest Rotation Score, then worst numeric
rank, then lowest 20-session relative strength, then ticker ascending.

### INTO pool

A sector is eligible as INTO only when it:

- ranks in the top five;
- has positive 5-session Rotation Score change;
- receives at least five positive votes out of the existing six factors; and
- is not the selected FROM sector.

Choose the eligible sector with the most positive votes, then best numeric
rank, then largest 5-session score increase, then ticker ascending.

If either pool is empty, the weekly decision is an `EVIDENCE_ABSTENTION`. The
complete candidate table and tie-break trail are retained with every decision.

## Frozen target and scoring

The target window runs from the first target session's adjusted open through
the fifth target session's adjusted close. Missing data are never imputed and
no alternate dates are substituted.

Let `R_into`, `R_from`, and `R_spy` be the gross percentage returns over that
identical window. Award one point for each strict condition:

1. `R_into > R_spy` — the proposed destination beats the market;
2. `R_from < R_spy` — the proposed source trails the market; and
3. `R_into > R_from` — the proposed destination beats the proposed source.

The weekly rotation result is:

- **3/3:** `CONFIRMED_ROTATION`
- **2/3:** `PARTIAL_MIXED`
- **0-1/3:** `DISCONFIRMED`

Equality fails the relevant condition. End-of-week rank and score changes are
descriptive only and cannot alter the primary result.

For practical context, the record also calculates a separate trade-capture
observation using 10 basis points of round-trip research friction. It is a
`TRADE_CAPTURE_WIN` only when the INTO sector's net return is positive and its
gross return beats SPY. This companion measure does not change the rotation
score and does not duplicate or modify the A+ ledger.

There is no intraday stop, discretionary early exit, extension, averaging, or
midweek pair change. Midweek observations may be appended as progress notes,
but they cannot change the final scoring inputs.

## Review and claim boundary

Track full-confirmation rate, partial and disconfirmed counts, mean and median
INTO-minus-FROM spread, both SPY-relative legs, unresolved weeks, abstentions,
operational misses, and coverage. Freeze v1 for at least 26 consecutive
scheduled weekly decisions before considering a rule change.

No weekly result or aggregate threshold authorizes cash. A promising result may
justify a separately frozen later study; it cannot retrospectively change this
cohort, the daily ledger, or A+ v1.
