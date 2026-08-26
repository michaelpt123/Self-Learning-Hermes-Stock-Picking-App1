# Deferred Research Candidate — SEC Insider Conviction

**Status:** Concept specification only; implementation and data acquisition unauthorized
**Eligible roadmap location:** Optional Phase 9 Company Engine experiment
**Origin:** User-supplied Form 4 Conviction Watch shared chat
**Authoritative-source baseline:** SEC Forms 3, 4, and 5 instructions and EDGAR Ownership XML specifications

## 1. Research question

Do point-in-time SEC-reported discretionary insider transactions add stable incremental out-of-sample information about future company relative performance after controlling for sector evidence, price behavior, fundamentals, valuation, and market regime?

The experiment must answer this question before an insider feature or score can enter a production Company or Management Engine.

## 2. Candidate hypotheses

The shared chat suggests hypotheses to test, not conclusions:

1. Larger discretionary purchases may contain more information than small purchases.
2. Purchase value relative to the reporting owner's prior holdings may matter more than raw dollar value.
3. CEO, founder, chair, director, officer, and 10% owner roles may behave differently.
4. Repeated purchases within 30, 90, or 180 days may matter more than a single purchase.
5. Purchases by multiple distinct insiders in a short window may contain different information from one buyer's activity.
6. A second purchase after the stock has appreciated may differ from averaging down.
7. Price distance from the insider's point-in-time purchase basis may affect later outcomes.
8. Insider evidence may be more useful when fundamentals, valuation, price confirmation, and emerging sector leadership independently agree.
9. Aggregate insider behavior within a sector may or may not add incremental confirmation to sector rotation; this must not be assumed.

## 3. Authoritative transaction semantics

The SEC's investor guide describes common transaction codes including `P` for a purchase on an exchange or from another person, `S` for a sale, `A` for a grant or award, `F` for payment of exercise price or tax liability with securities, `M` for exercise or conversion, `G` for a gift, and `J` for another transaction explained by footnote. A `P` code is a necessary candidate filter for the initial discretionary-purchase study, but it is not sufficient: transaction context and footnotes still require structured classification.

Official references:

- SEC investor guide to Forms 3, 4, and 5: <https://www.sec.gov/files/forms-3-4-5.pdf>
- SEC EDGAR technical specifications, including Ownership XML: <https://www.sec.gov/submit-filings/technical-specifications>
- SEC Rule 10b5-1 modernization summary: <https://www.sec.gov/newsroom/modernizing-rule-10b5-1-insider-trading-plans>

## 4. Candidate raw fields

### Filing and availability

- accession number and amendment lineage;
- form type and filing version;
- issuer CIK, reporting-owner CIK, and stable internal identifiers;
- SEC acceptance timestamp as the primary availability boundary;
- filing date, transaction date, retrieval timestamp, and processing timestamp;
- authoritative filing URL, raw-document checksum, schema version, and source-manifest identifier; and
- late-reporting and amendment indicators.

### Reporting owner and roles

- reporting-owner name as filed;
- filing-reported officer, director, 10% owner, and other relationship flags;
- officer title as filed, with deterministic candidate extraction of roles such as CEO or chair;
- founder status only from a separately approved, point-in-time, reproducible source;
- beneficial-ownership percentage when available from a separately governed point-in-time source; and
- direct or indirect ownership plus the nature of indirect ownership.

### Transaction

- derivative or non-derivative table;
- security title and stable security identifier;
- transaction code, acquisition/disposition indicator, equity-swap indicator, and timeliness indicator;
- transaction shares, price per share, computed transaction value, and shares owned afterward;
- Rule 10b5-1 checkbox and plan adoption date when reported;
- footnote identifiers and source text retained distinctly from derived classifications; and
- explicit missing or not-applicable state for every field.

## 5. Candidate derived features

- signed discretionary purchase value;
- ownership change in shares and percentage, with a documented denominator and missing policy;
- first, second, and subsequent qualifying purchases over 30/90/180 days;
- number of distinct qualifying buyers over the same windows;
- point-in-time volume-weighted purchase basis;
- price distance from individual and aggregate insider basis;
- pre-purchase and between-purchase return;
- distance below prior high using only prices available at the decision timestamp;
- discretionary purchase/sale balance kept separate from grants and administrative activity;
- role flags and role combinations, without subjective “informed insider” labels;
- purchase size relative to issuer market capitalization and other approved scaling variables; and
- sector-level count and value aggregates only after company-level validity is established.

Compensation or net-worth scaling is excluded unless a lawful, point-in-time, reproducible source is separately approved. It must not be inferred subjectively.

## 6. Exclusions and classifications

The initial qualifying-purchase study must not treat these as equivalent to discretionary purchases:

- grants and awards;
- option exercises or derivative conversions;
- gifts;
- tax-withholding and exercise-price transactions;
- routine compensation and automatic transactions;
- indirect administrative transfers;
- financing, placement, restructuring, or recapitalization transactions without separate context;
- transactions whose footnotes or ownership path cannot be classified confidently; and
- amended, duplicated, late, or conflicting filings until their point-in-time treatment is explicit.

Ambiguous transactions must abstain or carry `DATA_INSUFFICIENT`; they must not be silently promoted to qualifying purchases.

## 7. Outcomes and evaluation

Evaluate future issuer total return and relative return against both SPY and the point-in-time sector benchmark over separate 5-, 10-, 20-, and 60-trading-day horizons. Targets begin strictly after the decision-eligible timestamp.

The study must:

- pre-register universe, eligibility, filing cutoff, entry convention, horizons, and metrics;
- use point-in-time issuer and sector membership;
- include naive, sector-only, price/fundamental, and no-insider baselines;
- use chronological walk-forward evaluation;
- learn thresholds and weights using training data only;
- control multiple comparisons and report sample sizes;
- report calibration, stability by period and regime, turnover, missingness, and failure modes;
- test incremental value beyond the Capital Engine and Company Engine baselines; and
- preserve every component rather than reducing evidence immediately to one score.

## 8. Score boundary

The shared chat's improvised 0–100 conviction scores and additive thresholds are not MRIE specifications. MRIE must first test raw variables and prespecified interactions. An Insider Conviction Score may be proposed only if the experiment demonstrates stable incremental out-of-sample value, reproducible behavior, complete attribution, and defensible calibration.

## 9. Historical examples

RSG and KURA motivated the repeat-purchase and purchase-after-appreciation hypotheses. Other tickers discussed in the chat illustrate cluster, founder, CEO, director, 10% owner, valuation, and transaction-context questions.

Every example is `NOT_VERIFIED` in MRIE. Before any case study is used, the filing, acceptance time, transaction details, contemporaneous market data, sector membership, and subsequent returns must be reconstructed from governed point-in-time sources. The conversation's rankings, entry zones, price targets, stops, and claimed reactions are not imported as evidence.

## 10. Engine boundary

- Primary eligible use: optional Company Engine input after validation.
- Possible secondary use: objective management-alignment evidence after separate testing.
- Capital Engine use: prohibited unless a later experiment demonstrates incremental sector-level value beyond price, Observed Flow, Estimated Flow, volume, breadth, macro variables, and fundamentals.
- Automatic recommendation or execution use: permanently prohibited.

## 11. Authorization boundary

This specification preserves a research idea only. It does not authorize SEC access, Form 4 ingestion, source selection, an adapter, a migration, a dataset, a screen, a score, a watchlist, an alert, a scheduled task, a report, or a recommendation. Phase 9 and the specific experiment require separate explicit authorization.
