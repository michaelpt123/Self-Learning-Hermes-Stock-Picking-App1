# MRIE Vendor Inquiry Status

**Authorization date:** August 28, 2026
**Scope:** Inquiry delivery only
**Status:** Authorized; ready-to-send files prepared; not sent
**Current status:** All three inquiries were user-confirmed sent on August 28, 2026; Alpha Vantage's clarification fails the accepted source gate under standard terms; EODHD and Massive / ETF Global replies remain pending

## Authorized recipients

The delivery-status column below preserves the initial preparation state. The current state is recorded in the dated transmission entry that follows.

| Provider | Official public contact | Question set | Delivery status |
| --- | --- | --- | --- |
| Alpha Vantage | `premium@alphavantage.co` | Core EOD licensing, coverage, retention, correction, and account-classification questions | `READY_NOT_SENT` |
| EODHD | `sales@eodhistoricaldata.com` | Free/low-cost EOD licensing, history, retention, correction, and account-classification questions | `READY_NOT_SENT` |
| Massive / ETF Global | `sales@massive.com` | Historical constituents, later Estimated Flow, methodology, retention, correction, coverage, and pricing questions | `READY_NOT_SENT` |

The addresses were verified from the providers' official public websites on August 28, 2026. Alpha Vantage publishes `premium@alphavantage.co` in its terms for licensing-related contact; EODHD publishes its sales and support addresses; Massive publishes `sales@massive.com` for use-case and data-requirement inquiries.

## Delivery status

The following is the preserved pre-transmission status entry. It is retained for audit history and is superseded operationally by the dated transmission record below.

No message has been transmitted. MRIE has no authorized sender email address or authenticated outbound mail session, and none may be invented or discovered from files outside the project. Ready-to-send `.eml` files are stored under `reports/vendor_inquiries` as ignored operational output so the user can review and send them from the preferred email account.

Once an inquiry is sent, record a new dated entry containing the recipient, subject, sender selected by the user, sent timestamp, message SHA-256 or preserved exact body, and delivery result. Do not rewrite this status entry.

## August 28, 2026 — User-confirmed transmission record

Michael directly confirmed in the MRIE Codex task that he sent the three prepared inquiries from `michaelpt123@gmail.com` in the listed order. The timestamps below are Eastern Daylight Time (`UTC-04:00`) and preserve the minute-level precision he reported.

| Provider | Recipient | Subject | Sent timestamp | Prepared-body SHA-256 | Current outcome |
| --- | --- | --- | --- | --- | --- |
| Alpha Vantage | `premium@alphavantage.co` | `Written data-use and retention confirmation for private individual EOD research` | `2026-08-28T14:18-04:00` | `251D1B1A76D0BEF4EE601CD4AF9626038519EFD06CC8FC524256B75220CD8AEC` | `USER_CONFIRMED_SENT_AWAITING_REPLY` |
| EODHD | `sales@eodhistoricaldata.com` | `Written data-use, history, and retention confirmation for private individual EOD research` | `2026-08-28T14:19-04:00` | `E679473D4F47AF677FFFD4AC6245E826DACE57D97FC824B6726C618598841A69` | `USER_CONFIRMED_SENT_AWAITING_REPLY` |
| Massive / ETF Global | `sales@massive.com` | `Written ETF Global coverage, methodology, and retention confirmation for private research` | `2026-08-28T14:21-04:00` | `8C2EB7374DE356C2BD144BC34CCA48585DF98BB2F6142BD3C46D48F783923E55` | `USER_CONFIRMED_SENT_AWAITING_REPLY` |

Each SHA-256 value covers the raw UTF-8 message-body bytes after the MIME header separator in the corresponding preserved `.eml` file, including its final line ending. These are hashes of the project-prepared bodies used as the sent-content reference. Gmail transport headers and transport-generated MIME were not imported. Transmission evidence is Michael's direct confirmation; receipt by the destination systems is not independently verified, and no vendor reply has yet been recorded.

## August 29, 2026 — Alpha Vantage reply and evaluation

Michael supplied a reply displayed as coming from `Alpha Vantage Customer Success <customer_success@alphavantage.co>`. The exact reply text, provenance limitation, criterion-by-criterion evaluation, and unresolved questions are preserved in [`ALPHA_VANTAGE_REPLY_2026-08-29.md`](ALPHA_VANTAGE_REPLY_2026-08-29.md).

Alpha Vantage affirmatively answered that private automated API retrieval and local raw/back-up storage are allowed; raw data and derived research may be retained after cancellation; all 19 requested ETFs have at least 400 sessions of daily raw OHLCV, adjusted close, dividends, and splits; and no additional listed fees apply. It stated separately that its daily data generally goes back 25+ years. It also stated that historical corrections are silently replaced and that no correction timestamp or revision history is available.

The response is classified `PARTIAL_RESPONSE_GATE_NOT_PASSED`. Silent replacement fails the accepted transparent-correction requirement. The reply also did not identify a controlling agreement, license section, signed addendum, responder licensing authority, applicable plan/endpoint/price, publication and correction window, volume/session semantics, adjustment methodology, stable identifiers, or change-notification policy. Alpha Vantage remains a conditional candidate; it is not selected or approved for access.

Current provider outcomes:

| Provider | Outcome |
| --- | --- |
| Alpha Vantage | `PARTIAL_RESPONSE_GATE_NOT_PASSED` |
| EODHD | `USER_CONFIRMED_SENT_AWAITING_REPLY` |
| Massive / ETF Global | `USER_CONFIRMED_SENT_AWAITING_REPLY` |

## August 29, 2026 — Alpha Vantage clarification and final current disposition

Michael supplied a second Alpha Vantage response displayed as sent at 1:31 p.m. on August 29, 2026. The exact supplied content, message metadata, provenance limitation, and criterion-by-criterion evaluation are preserved in [`ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md`](ALPHA_VANTAGE_CLARIFICATION_REPLY_2026-08-29.md).

The clarification states that no controlling provision specifically authorizes automated API use, no provision grants perpetual raw-data storage or backups, no provision expressly grants post-termination derived-research use, and no signed addendum was provided. It reconfirms silent historical replacement with no correction history. It also leaves the EOD publication/correction window and regular-versus-extended daily-volume semantics undefined and says stable instrument identifiers are unavailable.

These clarifications supersede the earlier informal `Yes` answers for licensing evaluation. Alpha Vantage's current outcome is `SOURCE_GATE_FAILED_STANDARD_TERMS`. It must not be selected or accessed unless a later signed agreement and source-quality evidence satisfy the accepted gates or the user separately approves a governed requirements change after comparing the other vendor responses.

Current provider outcomes after the clarification:

| Provider | Outcome |
| --- | --- |
| Alpha Vantage | `SOURCE_GATE_FAILED_STANDARD_TERMS` |
| EODHD | `USER_CONFIRMED_SENT_AWAITING_REPLY` |
| Massive / ETF Global | `USER_CONFIRMED_SENT_AWAITING_REPLY` |

## Boundaries

Inquiry authorization does not permit:

- account or API-key creation;
- trial enrollment;
- purchase or payment details;
- source or add-on activation;
- API calls or data downloads;
- acceptance of changed terms;
- source selection; or
- Phase 3 implementation.

Provider replies may be preserved project-locally for licensing evaluation. Any next action requires a separate user decision.
