# MRIE Vendor Inquiry Status

**Authorization date:** August 28, 2026
**Scope:** Inquiry delivery only
**Status:** Authorized; ready-to-send files prepared; not sent

## Authorized recipients

| Provider | Official public contact | Question set | Delivery status |
| --- | --- | --- | --- |
| Alpha Vantage | `premium@alphavantage.co` | Core EOD licensing, coverage, retention, correction, and account-classification questions | `READY_NOT_SENT` |
| EODHD | `sales@eodhistoricaldata.com` | Free/low-cost EOD licensing, history, retention, correction, and account-classification questions | `READY_NOT_SENT` |
| Massive / ETF Global | `sales@massive.com` | Historical constituents, later Estimated Flow, methodology, retention, correction, coverage, and pricing questions | `READY_NOT_SENT` |

The addresses were verified from the providers' official public websites on August 28, 2026. Alpha Vantage publishes `premium@alphavantage.co` in its terms for licensing-related contact; EODHD publishes its sales and support addresses; Massive publishes `sales@massive.com` for use-case and data-requirement inquiries.

## Delivery status

No message has been transmitted. MRIE has no authorized sender email address or authenticated outbound mail session, and none may be invented or discovered from files outside the project. Ready-to-send `.eml` files are stored under `reports/vendor_inquiries` as ignored operational output so the user can review and send them from the preferred email account.

Once an inquiry is sent, record a new dated entry containing the recipient, subject, sender selected by the user, sent timestamp, message SHA-256 or preserved exact body, and delivery result. Do not rewrite this status entry.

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
