# Alpha Vantage Clarification Reply — August 29, 2026

**Record type:** User-supplied vendor-reply transcript and governed evaluation
**Provider:** Alpha Vantage
**Displayed sender:** `Alpha Vantage Customer Success <customer_success@alphavantage.co>`
**Displayed sent time:** Saturday, August 29, 2026, 1:31 p.m.
**Displayed recipient:** `Michael Inforzato <michaelpt123@gmail.com>`
**Subject:** `Re: Written data-use and retention confirmation for private individual EOD research`
**Email-client time zone:** Not displayed in the supplied text
**Original transport headers, controlling agreement, or signed addendum:** Not supplied
**Evaluation status:** `SOURCE_GATE_FAILED_STANDARD_TERMS`

## Provenance limitation

Michael supplied the displayed sender, recipient, sent time, subject, and reply text directly in the MRIE Codex task. The content below preserves the wording he supplied, with presentation-only whitespace and Markdown normalization. MRIE did not access an email account or inspect original transport headers. The displayed message is strong evidence of the provider's stated position, but the sender's authority to modify Alpha Vantage's controlling terms remains `NOT_VERIFIED`.

## User-supplied clarification reply

> Before I can complete my private source review, could an authorized licensing or legal representative please confirm the following point by point?
>
> **Which premium plan and endpoint cover this use, and what is the current monthly price?**
>
> **Alpha Vantage:** 75 API requests per minute + 15-minute delayed US market data + end of day options data: $49.99/mo; same plan paid annually $499/yr (2 months free); 150 API requests per minute + realtime US market data + end of day options data: $99.99/mo; same plan paid annually $999/yr (2 months free)
>
> **Which controlling agreement sections—or signed written addendum—confirm automated private API use, permanent raw-data and backup retention, and permanent private use of derived research after cancellation?**
>
> **Alpha Vantage:** Automated private API use: No specific provision authorizes automated API use; the license permits personal, non-commercial access subject to the Terms. Permanent retention of raw data and backups: No provision grants perpetual storage, archival, or backup rights. Permanent private use of derived research after cancellation: No provision expressly grants post-termination usage rights. The Terms state that access is deactivated upon termination, while user-owned intellectual property remains the user’s property; they do not clearly address continued use of derived research. Signed written addendum: No addendum was provided here. The Terms state that modifications are effective only if written and signed by authorized representatives.
>
> **What is the normal publication time for completed U.S. end-of-day data, and when are late corrections normally complete?**
>
> **Alpha Vantage:** I’m not certain that the provided Alpha Vantage materials specify a normal publication time for completed U.S. end-of-day data or a standard deadline for late corrections. Historical options data typically updates after markets fully consolidate, around 9:00 PM ET.
>
> **Does any plan provide correction notices, timestamps, revision identifiers, change logs, or access to the originally received values? If not, please confirm that no such correction history is available.**
>
> **Alpha Vantage:** NO, as stated in the previous email, everything is silently replaced.
>
> **What exactly does daily volume represent, and are raw OHLC values limited to the regular trading session?**
>
> **Alpha Vantage:** Daily volume represents the total trading volume associated with the daily OHLC bar. The available documentation does not define whether it includes or excludes pre-market and post-market activity for the standard daily endpoint. The `extended_hours` parameter is documented for intraday data, where it can include the 4:00 a.m.–8:00 p.m. ET session or restrict results to 9:30 a.m.–4:00 p.m. ET.
>
> **What adjustment methodology is used for adjusted close, dividends, return of capital, splits, and fund reorganizations?**
>
> **Alpha Vantage:** We use the industry-standard CRSP methodology for split and cash-dividend adjustments. Adjusted endpoints provide raw and adjusted values, with adjusted close reflecting relevant corporate actions; dividends and splits are also available through dedicated endpoints.
>
> **Are stable instrument identifiers available for the 19 ETFs?**
>
> **Alpha Vantage:** NO
>
> **Will customers be notified of material schema, methodology, entitlement, or license changes?**
>
> **Alpha Vantage:** Yes, via the account email

## Accepted-gate evaluation

| Accepted requirement | Clarification | Disposition |
| --- | --- | --- |
| Automated private non-display retrieval and analysis | No specific provision authorizes automated use; personal non-commercial access is subject to the Terms | `FAIL` because controlling permission was not established |
| Permanent immutable raw retention and local backups | No provision grants perpetual storage, archival, or backup rights | `FAIL` |
| Permanent private derived-output retention and use after termination | No provision expressly grants post-termination use; no addendum was provided | `FAIL` |
| Transparent correction/revision behavior | Everything is silently replaced; no correction history exists | `FAIL` |
| Exact universe and history coverage | The earlier reply affirmed at least 400 sessions for all 19 ETFs | `AFFIRMATIVE`, subject to later technical validation if access were ever approved |
| Known plan and fee | $49.99 monthly/$499 annual 75-request tier and $99.99 monthly/$999 annual 150-request tier were stated; the exact daily endpoint was not named | `PARTIAL` |
| EOD publication and correction cutoff | Not specified; the 9:00 p.m. statement concerns historical options, not the required U.S. daily price endpoint | `FAIL` for source mapping |
| Daily volume and session definition | Total volume for the daily bar was stated, but regular versus extended-session inclusion remains undefined | `FAIL` for source mapping |
| Adjustment methodology | CRSP methodology for splits and cash dividends; raw and adjusted values plus dedicated dividend/split endpoints | `PARTIAL`; return of capital and fund reorganizations were not specifically resolved |
| Stable instrument identifiers | None | `FAIL` for the accepted requested field set unless MRIE later approves its own governed identity mapping |
| Material-change notice | Yes, through account email | `PASS_IF_ACCESS_EXISTS` |
| No incompatible deletion or post-cancellation uncertainty | Perpetual storage and post-termination derived use are not granted | `FAIL` |

## Relationship to the first reply

The first reply's plain-language `Yes` answers about post-cancellation raw and derived retention are not sufficient for source approval and are superseded for the licensing evaluation by this more specific clarification. The clarification expressly says the controlling terms do not grant perpetual raw storage or clearly grant post-termination derived use, and no signed addendum was provided.

## Governed conclusion

Alpha Vantage fails MRIE's accepted source rubric under the described standard terms. It must not be selected, purchased, connected, or used for MRIE data acquisition on this evidence. Reconsideration would require, at minimum, a written agreement signed by authorized representatives that affirmatively grants automated private non-display use, permanent immutable raw and backup retention, and permanent private derived-output use after termination. The transparent-correction, daily-publication/correction-window, session-volume, stable-identifier, and remaining adjustment-semantics gaps would also have to be resolved under the accepted requirements or through a separately approved governance change.

No source selection, account, trial, purchase, credential, connection, API call, download, or Phase 3 implementation is authorized by this reply.
