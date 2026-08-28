# MRIE Phase 2D Consolidated Source Plan

**Plan version:** `mrie.source_plan.v1-candidate`
**Prepared:** August 28, 2026
**Contract baseline:** `mrie.contracts.v1` and `mrie.quality.v1`
**Status:** Accepted at Checkpoint 2D and Phase 2; conditional plan only; no source selected

## Decision summary

MRIE should use a staged split-source plan and pay only when a component is needed and its license passes. The sequence is:

1. **Resolve rights before access.** Obtain written answers from EODHD, Alpha Vantage, and Massive/ETF Global using [`VENDOR_LICENSING_QUESTIONS.md`](VENDOR_LICENSING_QUESTIONS.md). No account, trial, or purchase is needed to review a written response.
2. **Select one core EOD source.** Alpha Vantage premium remains the preferred conditional technical candidate from accepted Checkpoint 2C. EODHD remains the lower-cost conditional alternative and should be selected instead only if its written rights, correction behavior, exact 19-symbol coverage, and quality are equal or better.
3. **Acquire at least 400 sessions.** The first governed dataset needs approximately six months of study history plus 200-session and 52-week warm-up. A free one-year or 100-point feed is not a quality-equivalent replacement.
4. **Add daily point-in-time constituents only for the breadth-input checkpoint.** ETF Global Constituents through Massive remains the preferred conditional source, subject to exact sector-ETF coverage and retention rights.
5. **Defer ETF Global Fund Flows.** It is not needed for Phase 3. If later approved, store it only as `ESTIMATED_FLOW` and keep it separate from Demand Proxies.
6. **Add FRED/ALFRED later.** Use approved macro series with series-specific rights and vintages when macro context is authorized.
7. **Keep TradingView visual-only.** No TradingView data, exports, credentials, alerts, scraping, or webhooks enter MRIE under the current license boundary.

The plan intentionally does not name an approved provider. The next lawful step is a written-rights decision, not payment.

## Cost-control decision tree

| Gate | If passed | If failed |
| --- | --- | --- |
| EODHD confirms permanent raw retention, private non-display analytics, post-cancellation reproducibility, 400+ sessions, corporate actions, and all 19 ETFs | Compare a small separately authorized quality sample and total price with Alpha Vantage; choose the better governed value. | Do not create an account or use EODHD. |
| Alpha Vantage confirms the same rights and coverage | Retain it as the default core EOD choice; entry premium planning estimate was $49.99/month at Checkpoint 2C. | Do not purchase; evaluate another provider under the same questionnaire. |
| ETF Global Constituents confirms 11-sector coverage, effective/processed semantics, correction history, and retention | Approve it only when the Phase 3 breadth-input checkpoint is ready; planning estimate $99/month. | Breadth remains `DATA_INSUFFICIENT`; do not reconstruct history from current holdings. |
| ETF Global Fund Flows confirms methodology and rights | Consider it only after the Demand Proxy baseline; planning estimate $99/month and classification `ESTIMATED_FLOW`. | Flow remains `DATA_INSUFFICIENT`; no “institutional flow” claim. |

Cancellation after a one-time backfill is not a cost strategy unless the controlling license expressly permits keeping the exact raw data and reproducibility inputs after cancellation.

## Free-source conclusion

The detailed assessment is in [`PHASE_2D_FREE_SOURCE_ASSESSMENT.md`](PHASE_2D_FREE_SOURCE_ASSESSMENT.md). The governing conclusion is:

- free EOD APIs can support adapter evaluation or forward collection;
- issuer pages and SEC filings can corroborate current or delayed holdings;
- FRED/ALFRED can supply later macro vintages;
- no reviewed no-cost combination supplies the full 400-session price history, daily point-in-time constituents, unified correction semantics, and approved retention rights without manual gaps or unresolved license risk.

MRIE will use a free source only if it passes the same contract, quality, and license gates as a paid source.

## Prospective field mapping

The mappings below are specifications, not implemented adapters.

### Core EOD provider mapping

| Prospective source concept | Canonical target | Evidence | Required mapping rule |
| --- | --- | --- | --- |
| Symbol plus exchange/reference identity | Instrument version | Reference metadata | Resolve the frozen 19-instrument universe to a stable provider identity; ticker alone is insufficient. |
| Daily date | `session_date`; derive `event_time` from the governed U.S. trading calendar close | `DEMAND_PROXY` | Validate it is an eligible U.S. session; never treat retrieval midnight as event time. |
| Open | `price.open` | `DEMAND_PROXY` | Positive raw regular-session currency/share. |
| High | `price.high` | `DEMAND_PROXY` | Positive and not below open, low, or close. |
| Low | `price.low` | `DEMAND_PROXY` | Positive and not above open, high, or close. |
| Close | `price.close` | `DEMAND_PROXY` | Raw official or provider-defined regular-session close with convention retained. |
| Adjusted close | `price.adjusted_close` | `DEMAND_PROXY` | Provider adjustment basis and version required; no mixing with raw OHLC. |
| Volume | `volume.shares` | `DEMAND_PROXY` | Nonnegative regular-session consolidated volume under the confirmed source definition. |
| Cash dividend/distribution | `distribution.cash_per_share` | `DEMAND_PROXY`, adjustment input | Preserve ex, declaration, record, payment, effective, and availability dates when supplied. |
| Split coefficient | `corporate_action.split_factor` | `DEMAND_PROXY`, adjustment input | Convert to canonical new-shares/old-shares factor; retain source representation. |
| Provider publish/correction metadata | `availability_time`, `revision_id`, `vintage` | Quality/provenance | Use provider timestamp when defensible; otherwise apply an approved conservative rule and flag `AVAILABILITY_INFERRED`. |
| Request completion | `retrieval_time` and source manifest | Provenance | Record UTC completion, safe request identity, payload hash, byte count, status, and license version. |

### ETF Global Constituents mapping

| Prospective source concept | Canonical target | Evidence | Required mapping rule |
| --- | --- | --- | --- |
| Fund identity | Parent ETF instrument version | Reference metadata | Must resolve to one of the 11 sector ETFs for the initial breadth set. |
| Constituent ticker and identifiers | Constituent instrument version | Reference metadata | Stable identifier mapping and validity interval required; unresolved identity quarantines the row. |
| Effective date | Membership/holding `effective_time` | `DEMAND_PROXY` input | The holding may affect breadth only on or after effective time and only once available. |
| Processed date/time | `availability_time` candidate | Quality/provenance | Provider must define precision and whether it is first-received or latest-processed. Conservative lag otherwise. |
| Weight, shares held, market value | Source-aligned membership attributes | `DEMAND_PROXY` input | Preserve units and source values; do not transform them into flow. |
| Complete/partial state | Source and quality manifest | Quality | Missing, late, or partial holdings must be explicit and may force breadth abstention. |

Constituent price observations use the same core EOD mapping. Breadth fields are derived in Phase 4, not acquired or calculated in Phase 3.

### ETF Global Fund Flows mapping — later only

| Prospective source concept | Canonical target | Evidence | Required mapping rule |
| --- | --- | --- | --- |
| NAV | `fund.nav_per_share` | `ESTIMATED_FLOW` input | Preserve effective and processed times and currency. |
| Shares outstanding | `fund.shares_outstanding` | `ESTIMATED_FLOW` input | Nonnegative; preserve source and timing. |
| Fund flow | `fund.estimated_net_flow` | `ESTIMATED_FLOW` | Store formula/methodology version and inputs. Never map to an Observed Flow field. |
| Effective/processed dates | `effective_time` and `availability_time` | Provenance | Late reports cannot enter earlier as-of research. |

### FRED/ALFRED mapping — later only

| Prospective source concept | Canonical target | Evidence | Required mapping rule |
| --- | --- | --- | --- |
| Series observation | `macro.series_value` | `DEMAND_PROXY`, reference context | Preserve canonical concept, unit, frequency, seasonal adjustment, and original source. |
| Reference period | `reference_period_start` / `reference_period_end` | Reference metadata | Use published economic period, not retrieval date. |
| Real-time/vintage date | `availability_time`, `vintage`, `revision_id` | Provenance | Historical queries use the vintage available at the decision time. |
| Series rights | Source manifest license metadata | Governance | Approve series by series; third-party restrictions remain in force. |

## Initial Phase 3 data boundary

The smallest complete Phase 3 dataset has two approval-gated modules:

### Module A — Core 19-instrument EOD

- exactly the frozen 19 ETFs;
- at least 400 valid U.S. trading sessions through a declared cutoff;
- raw OHLC, adjusted close, volume, distributions, and splits;
- immutable raw payloads, source manifests, canonical records, quality manifests, and reproducible snapshots; and
- no derived rotation feature, score, suggestion, report, or schedule.

### Module B — Breadth inputs

- point-in-time membership for the 11 sector ETFs over the same study and warm-up window;
- constituent identities, effective and availability/processed semantics, weights, completeness, and corrections;
- EOD price inputs for the point-in-time union of eligible constituents with enough warm-up for the approved breadth definitions; and
- no breadth calculation until Phase 4.

Module B may not begin until its source and expected instrument volume are explicitly approved. If it is deferred, Module A can still be accepted, but the later Phase 4 breadth component must remain `DATA_INSUFFICIENT` until Module B passes.

## Excluded from the initial source plan

- ETF flow acquisition;
- options activity;
- individual-company fundamentals, Form 4 data, management evidence, or federal contracts;
- text/news acquisition;
- political trading and lobbying;
- intraday or real-time data;
- TradingView machine data;
- a dashboard, report delivery, email, alert, or schedule;
- brokerage, order, or trading capability; and
- any source or local project outside the MRIE root.

## Required approvals after this completion candidate

The user should be presented with four distinct decisions; none is implied by accepting this document:

1. **Accept Checkpoint 2D and Phase 2.** This accepts the plan and specification only.
2. **Authorize vendor inquiry only.** This permits sending the prepared questions but still forbids accounts, trials, purchases, connections, credentials, and downloads.
3. **Approve a named source and access terms.** Only after written responses are available; state whether an account, trial, or purchase is approved and set the maximum spend.
4. **Authorize a named Phase 3 checkpoint.** State whether it is synthetic adapter work, controlled core acquisition, breadth inputs, or final reproduction.

## Source-plan acceptance criteria

This plan is ready for acceptance when the reviewer confirms:

- it does not select or connect a source;
- every prospective field maps to `mrie.contracts.v1` without changing canonical meaning;
- free sources are neither overstated nor dismissed;
- the 400-session history rationale supports the approved six-month study and long lookbacks;
- breadth and Estimated Flow remain separate approval and evidence modules;
- the vendor questions cover automation, retention, derived outputs, cancellation, coverage, correction, and classification; and
- Phase 3 remains separately authorization-gated.
