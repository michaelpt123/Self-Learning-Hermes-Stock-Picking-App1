# Alpha Vantage Licensing Reply — August 29, 2026

**Record type:** User-supplied vendor-reply transcript and governed evaluation
**Provider:** Alpha Vantage
**Displayed sender:** `Alpha Vantage Customer Success <customer_success@alphavantage.co>`
**User supplied to MRIE:** August 29, 2026
**Exact email receipt time:** Not supplied
**Original transport headers or signed addendum:** Not supplied
**Evaluation status at first reply:** `PARTIAL_RESPONSE_GATE_NOT_PASSED`
**Subsequent status:** Superseded for the licensing decision by [`ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md`](ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md), which establishes `SOURCE_GATE_FAILED_STANDARD_TERMS`

## Provenance limitation

Michael supplied the reply text directly in the MRIE Codex task. The content below preserves the wording he supplied, with presentation-only Markdown normalization. MRIE did not access an email account or inspect original message headers. Receipt from the displayed sender is user-reported; the sender's licensing authority and the controlling agreement are `NOT_VERIFIED`.

## User-supplied reply

> May I retrieve the data automatically through the API and store the raw responses and local backups for private research? **Yes**
>
> May I retain the raw data and my derived research results after the subscription ends? **Yes, but the data will become outdated since it will no longer received split/dividend-based adjustment going forward**
>
> Does the applicable premium endpoint provide at least 400 trading sessions of daily raw OHLCV, adjusted close, dividends, and splits for the 19 ETFs listed in my original email? **Yes, our daily data goes back 25+ years**
>
> If historical values are corrected, is a correction timestamp or revision history available, or are prior values silently replaced? **Silently replaced.**
>
> Are there any additional exchange, professional-user, non-display, storage, or post-cancellation fees for this private individual use? **No**

## Gate evaluation

| Accepted requirement | Evidence in reply | Disposition |
| --- | --- | --- |
| Automated private API retrieval and local raw/back-up storage | Explicit `Yes` | `AFFIRMATIVE_BUT_LICENSE_AUTHORITY_NOT_VERIFIED` |
| Permanent raw and private derived-output retention after cancellation | Explicit `Yes`, with a warning that adjustment history becomes outdated | `AFFIRMATIVE_BUT_LICENSE_AUTHORITY_NOT_VERIFIED`; preserved snapshots must be labeled as the last-received vintage and not current adjusted history |
| Exact 19-ETF universe and at least 400 sessions of raw OHLCV, adjusted close, dividends, and splits | Explicit `Yes`; stated daily history is 25+ years | `AFFIRMATIVE_BUT_PLAN_AND_ENDPOINT_NOT_NAMED` |
| Transparent correction and revision behavior | Provider says prior values are silently replaced; no correction timestamp or revision history was offered | `FAIL` under the accepted rubric |
| Known account classification and total fee | Provider says no additional listed fees | `PARTIAL`; the applicable premium plan, endpoint, displayed subscription price, and controlling terms were not identified |
| Controlling agreement or signed written permission | No agreement, section, addendum, or licensing/legal authority was identified | `FAIL` under the accepted rubric |

## Unanswered accepted questions

The supplied response does not identify:

- the applicable premium plan, endpoint, or current subscription price;
- stable instrument-identifier coverage;
- normal EOD publication time or the late-correction window;
- the exact meaning of daily volume or whether raw OHLC is regular-session-only;
- the adjusted-close methodology and treatment of dividends, return of capital, splits, and reorganizations;
- material schema, methodology, entitlement, or license-change notification; or
- the controlling agreement and section for each permission.

## Governed conclusion

The reply materially improves Alpha Vantage's candidacy but does not pass the accepted vendor rubric. The transparent-correction requirement fails, licensing authority is not established, and several source-mapping facts remain unresolved. Alpha Vantage remains a conditional candidate only. No source selection, account, trial, purchase, credential, connection, API call, download, or Phase 3 implementation is authorized by this reply.

This was the conclusion after the first reply only. Alpha Vantage's later clarification expressly states that the standard terms do not grant perpetual raw storage or clearly grant post-termination derived use and that no signed addendum was supplied. The later record therefore controls the current source evaluation.

If Alpha Vantage were later approved through a separately governed decision, MRIE would have to preserve every received payload immutably, compare content hashes across retrievals, append detected changes as new MRIE revisions, and label the initial historical backfill as latest-revised history rather than point-in-time historical vintages. Those controls mitigate forward drift but cannot reconstruct revisions that occurred before MRIE's first snapshot.
