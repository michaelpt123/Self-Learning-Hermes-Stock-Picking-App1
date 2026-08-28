# MRIE Data Quality Rules v1

**Checkpoint:** Phase 2, Checkpoint 2B — Canonical Data Contracts and Quality Rules
**Rule-set version:** `mrie.quality.v1`
**Status:** Completion candidate; source-neutral specification only
**Companion contract:** [`CANONICAL_DATA_CONTRACTS.md`](CANONICAL_DATA_CONTRACTS.md)

## 1. Purpose and boundary

These rules define how future MRIE data must be validated, retained, quarantined, corrected, and declared eligible or ineligible for research. They specify future behavior without acquiring data, selecting a provider, creating a migration, or implementing a source adapter.

Quality validation never upgrades an evidence class. A valid price observation remains a Demand Proxy. A complete estimated-flow dataset remains Estimated Flow. Validation also cannot prove that an ETF flow came from institutions unless the source directly identifies the investor class.

## 2. Quality states and dispositions

### 2.1 Record disposition

| Disposition | Meaning | Research eligibility |
| --- | --- | --- |
| `ACCEPT` | All required record-level rules pass. | Eligible subject to dataset, snapshot, as-of, and claim gates. |
| `ACCEPT_WITH_WARNING` | A non-blocking limitation is explicit and permitted by the field/source contract. | Eligible only for claims that do not depend on the warned attribute; confidence cannot ignore the warning. |
| `QUARANTINE` | Record is preserved but has a conflict, ambiguity, missing critical semantic, or failed rule that prevents safe normalized use. | Ineligible until a governed correction or precedence decision creates a new eligible version. |
| `REJECT` | Record is malformed, unsafe, outside the contract, or lacks minimum lineage. | Ineligible; raw evidence and rejection reason remain preserved where licensing permits. |

### 2.2 Dataset and output state

| State | Meaning |
| --- | --- |
| `PASS` | Required rules and completeness thresholds pass for the declared scope. |
| `WARN` | Output is usable only with explicit limitations; no required anti-leakage or lineage rule failed. |
| `DATA_INSUFFICIENT` | Evidence required for the intended claim is missing, stale, incomparable, or too incomplete. The system abstains from that claim. |
| `FAIL` | Integrity, chronology, lineage, schema, hash, or atomic-publication rules failed. The dataset or run cannot support research. |

`DATA_INSUFFICIENT` is not silently converted to zero, neutral, unchanged, or no-flow. `WARN` cannot be used to bypass an anti-leakage or provenance failure.

## 3. Canonical quality flags

Flags are stable codes with structured details in the future quality manifest. Free-text messages may accompany them but cannot replace the code.

| Category | Codes | Default disposition |
| --- | --- | --- |
| Schema | `SCHEMA_VERSION_UNKNOWN`, `SCHEMA_DRIFT`, `FIELD_UNKNOWN`, `TYPE_INVALID`, `ENCODING_INVALID` | `REJECT` |
| Lineage | `SOURCE_MANIFEST_MISSING`, `RUN_MANIFEST_MISSING`, `SNAPSHOT_MANIFEST_MISSING`, `HASH_MISMATCH`, `PARTITION_MISMATCH`, `RUN_INCOMPLETE` | `REJECT` or `QUARANTINE` |
| Time | `TIME_ORDER_INVALID`, `FUTURE_DATED`, `EVENT_TIME_INFERRED`, `AVAILABILITY_INFERRED`, `AVAILABILITY_UNKNOWN`, `LATE_ARRIVAL`, `EFFECTIVE_TIME_AMBIGUOUS` | Blocking except documented inference or late arrival |
| Identity | `INSTRUMENT_UNKNOWN`, `INSTRUMENT_VERSION_AMBIGUOUS`, `OUTSIDE_VALIDITY_INTERVAL`, `UNIVERSE_MEMBERSHIP_UNKNOWN`, `SYMBOL_REUSE_AMBIGUOUS` | `QUARANTINE` |
| Duplicate | `DUPLICATE_EXACT`, `DUPLICATE_CONFLICT`, `SOURCE_RECORD_ID_REUSED` | Exact may coalesce; conflict quarantines |
| Missing | `MISSING_REQUIRED`, `MISSING_OPTIONAL`, `PARTIAL_SESSION`, `PARTIAL_UNIVERSE`, `PARTIAL_SOURCE_RESPONSE` | Required blocks affected claim; optional warns |
| Staleness | `STALE_SOURCE`, `STALE_OBSERVATION`, `STALE_REFERENCE_INPUT`, `CALENDAR_BEHIND` | Blocks affected claim |
| Value | `NONFINITE_VALUE`, `OUT_OF_RANGE`, `NEGATIVE_NOT_ALLOWED`, `ZERO_NOT_ALLOWED`, `UNIT_MISMATCH`, `CURRENCY_MISMATCH`, `PRECISION_LOSS` | Usually `QUARANTINE` or `REJECT` |
| Market structure | `OHLC_INCONSISTENT`, `VOLUME_INCONSISTENT`, `SESSION_MISMATCH`, `CORPORATE_ACTION_UNRESOLVED`, `DISTRIBUTION_UNRESOLVED`, `ADJUSTMENT_BASIS_AMBIGUOUS` | Blocks affected return or signal |
| Breadth | `ELIGIBLE_COUNT_MISMATCH`, `BREADTH_COUNT_EXCEEDS_UNIVERSE`, `CONSTITUENT_STALE`, `MEMBERSHIP_ASOF_FAILURE` | Blocks breadth component |
| Flow | `FLOW_DEFINITION_AMBIGUOUS`, `FLOW_PERIOD_MISMATCH`, `AUM_TIMESTAMP_MISMATCH`, `RETURN_INPUT_MISMATCH`, `FLOW_FORMULA_UNKNOWN`, `INVESTOR_CLASS_UNSUPPORTED` | Blocks flow claim or investor-class label |
| Revision | `REVISION_UNKNOWN`, `REVISION_GAP`, `SUPERSEDED`, `CORRECTION_APPLIED`, `VINTAGE_MISMATCH` | Context-dependent; earlier as-of version remains queryable |
| License | `LICENSE_UNKNOWN`, `RETENTION_RESTRICTED`, `DERIVATION_RESTRICTED`, `DISPLAY_ONLY` | Blocks prohibited use |

Future additions require a new rule-set version or a backward-compatible minor catalog decision recorded before use.

## 4. Universal record rules

Every normalized record must pass:

1. recognized schema, contract, and transformation versions;
2. stable source, run, instrument, observation, and revision identities;
3. exactly one canonical value representation;
4. finite numeric value where numeric;
5. canonical unit and currency compatibility;
6. required timestamp presence and chronology;
7. instrument validity and availability for the event;
8. source-manifest and content-hash lineage;
9. evidence-category and analytical-role compatibility with the field catalog;
10. deterministic uniqueness rules; and
11. licensing eligibility for retention, normalization, derivation, and intended presentation.

A record failing minimum schema, lineage, hash, or chronology cannot be repaired through imputation.

## 5. Domain validation rules

### 5.1 Price and return

- OHLC values are finite and strictly positive for the initial ETF universe.
- `price.high >= max(price.open, price.low, price.close)`.
- `price.low <= min(price.open, price.high, price.close)`.
- OHLC fields share instrument version, session, currency, source convention, and price basis.
- A return uses endpoints with compatible adjustment bases and eligible availability times.
- A total return requires resolved distributions and corporate actions under the named methodology.
- A large move is not automatically an error. It is cross-checked against corporate actions and an independently governed tolerance before quarantine.
- Latest-history back-adjustment cannot silently alter a point-in-time result.

### 5.2 Volume

- Share and notional volume are finite and nonnegative.
- Share volume is integral under the source convention or carries a documented fractional-share convention.
- Derived notional volume names its price basis and formula.
- A zero-volume regular session is retained but flagged unless the instrument was not eligible to trade.
- Volume from pre-market or after-hours sessions is not merged into the regular-session value.

### 5.3 Distributions and corporate actions

- Cash distributions and return-of-capital values are finite and nonnegative.
- Split factors are finite and strictly positive.
- Declaration, ex, record, payment, effective, and availability dates remain distinct.
- Unresolved or conflicting actions quarantine affected adjusted returns from the effective session forward until resolved.
- A correction creates a new version; it does not modify the raw earlier record.

### 5.4 Breadth

- Counts are nonnegative integers.
- Advancers, decliners, and unchanged counts do not exceed the eligible constituent count and should sum to it under the declared unchanged/missing convention.
- Moving-average and new-high/new-low counts do not exceed the eligible count.
- Every constituent is evaluated using point-in-time membership, compatible session data, and the same cutoff.
- Missing constituents are counted and disclosed. They are never treated as unchanged or dropped without changing the eligible denominator explicitly.
- An unknown or current-only historical membership list blocks a point-in-time breadth claim.

### 5.5 Assets and flow

- Net assets and NAV are finite and strictly positive; shares outstanding are finite and nonnegative.
- Signed flow fields may be positive, zero, or negative.
- Flow period start and end, publication cadence, currency, and scope are explicit.
- Direct creations, redemptions, subscriptions, or withdrawals are `OBSERVED_FLOW` only when the source directly reports them.
- Asset, NAV, shares-outstanding, return, and distribution inputs used in an estimate align to the same governed period or carry a blocking mismatch flag.
- An estimated-flow record names the formula version, inputs, lags, adjustment method, and uncertainty or known limitations.
- A provider label such as “fund flow” is not accepted without a field-definition review.
- An institutional label is blocked by `INVESTOR_CLASS_UNSUPPORTED` unless the source directly establishes investor class.

### 5.6 Macro and rates

- Canonical series identity, concept, unit, frequency, seasonal adjustment, reference period, release time, vintage, and revision status are required.
- Values are finite and validated against a series-specific contract. A generic one-size-fits-all economic range is prohibited.
- Revisions append new vintages; the earlier published value remains available for as-of research.
- Derived spreads use component values jointly eligible at the decision time and record the exact tenor and formula.
- Missing releases are not forward-filled across an expected publication without an explicit stale flag and claim limitation.

### 5.7 Cross-asset observations

Cross-asset ETFs follow the same price, return, volume, distribution, calendar, and adjustment rules as sector ETFs. Their observations remain contextual Demand Proxies and cannot satisfy a sector-flow requirement.

## 6. Missing-data policy

### 6.1 General rules

- Required missing data is never imputed silently.
- Optional missing data is explicit in the quality manifest and output explanation.
- Zero is a valid value only when the field definition permits it and the source actually reported or a governed formula produced it.
- Carry-forward is prohibited by default. A future field-specific exception must define maximum age, economic rationale, quality flag, and claim limitation.
- Cross-sectional normalization cannot fill a missing sector with a median, zero, or prior rank without a separately approved methodology.

### 6.2 Initial daily-output minimums

| Intended output | Minimum eligible inputs | Missing-data outcome |
| --- | --- | --- |
| Complete 11-sector price ranking | Eligible comparable close for all 11 sector ETFs | Any missing sector makes the full ranking `DATA_INSUFFICIENT`; a partial table may be shown only as incomplete. |
| Relative strength versus `SPY` | Eligible sector close and eligible `SPY` close on compatible sessions and bases | Affected sector relative-strength component is unavailable. |
| Volume component | Eligible current and required lookback volume under one convention | Affected component is unavailable; volume is not assumed neutral. |
| Breadth component | Approved point-in-time constituent universe and sufficient eligible constituent records | Component omitted with `DATA_INSUFFICIENT`; other Demand Proxies remain separate. |
| Observed or Estimated Flow section | Comparable, eligible flow coverage for the declared sectors and period | Flow section is partial or `DATA_INSUFFICIENT`; Demand Proxies are not relabeled as flow. |
| Sector research suggestion | Eligible price and `SPY` comparison plus every component required by the later suggestion methodology | System abstains or lowers scope under an approved missing-component rule; it cannot invent supporting evidence. |

The weekly summary expects every exchange-calendar session completed during the declared week. A missing session is distinguished from a market holiday. An incomplete week can be described but cannot be labeled complete.

## 7. Duplicate and conflict policy

### 7.1 Exact duplicates

An exact duplicate has the same source content identity, source record identity, instrument version, field, event time, revision, value, unit, and semantic metadata.

- Raw copies remain immutable and traceable to retrieval manifests.
- Normalization may coalesce them deterministically into one canonical observation.
- The quality manifest records duplicate input and coalesced-output counts.
- Retrieval order never determines the surviving canonical identity.

### 7.2 Conflicting duplicates

A conflict exists when records share a supposed identity or canonical uniqueness key but disagree on value, unit, timestamp, instrument, or revision semantics.

- All conflicting raw records are preserved.
- The normalized records are quarantined unless an accepted provider-specific precedence or revision rule resolves them.
- “Latest retrieved wins” is prohibited unless the source contract proves retrieval order represents revision order.
- The resolution records all candidates, selected record, rule version, reason, and run.

Cross-provider disagreement is not automatically a duplicate. It remains separate source evidence and follows a later approved reconciliation rule; the system may report the conflict rather than manufacture consensus.

## 8. Stale, late, and partial data

- Each future source mapping defines expected publication cadence and a conservative stale boundary.
- An expected end-of-day observation is stale when its latest eligible session precedes the latest completed expected session or publication exceeds its allowed lag.
- A late record retains its true availability and retrieval times. It may enter later decisions but cannot enter an earlier backtest decision.
- A partial source response is never interpreted as a complete zero-activity response.
- Source outage, market closure, instrument halt, and legitimate no-event result are distinct conditions.
- A stale benchmark blocks comparisons that depend on it even when the sector record is current.

No fixed source-specific timeout is set during Checkpoint 2B because no provider has been evaluated. Checkpoint 2C must establish whether a source exposes reliable publication behavior; Phase 3 must implement the accepted thresholds.

## 9. Revision and correction policy

1. Raw bytes are immutable.
2. A revision or correction creates a new source manifest and observation revision.
3. The new record identifies the superseded record where the source or canonical wrapper can establish the relationship.
4. Revision reason, source notice, availability time, retrieval time, and processing time are retained.
5. As-of queries choose the latest eligible revision available by the decision time, not the latest revision known today.
6. Historical output generated before a correction remains reproducible from its frozen snapshot and is not silently rewritten.
7. A corrected research report is a new version that names the affected earlier output and explains the impact.
8. When a source silently changes history, content-hash drift triggers investigation and a new version; it is not merged invisibly.

## 10. Provenance manifests

### 10.1 Source manifest

Every retrieval produces a source manifest with:

- source identity and version;
- retrieval start and completion time;
- coverage and publication information when known;
- content SHA-256 and byte count;
- record count where meaningful;
- schema and mapping versions;
- licensing and retention notes without credentials;
- request or document identity safe for logs;
- producing run; and
- status `COMPLETE`, `PARTIAL`, `FAILED`, or `INVALID`.

`PARTIAL`, `FAILED`, or `INVALID` source manifests cannot masquerade as complete input.

### 10.2 Run manifest

A run manifest binds code identity, configuration fingerprint, dependency lock, warehouse schema version, contract version, quality-rule version, command identity, cutoff, lifecycle state, input manifests, output snapshot, validation summary, and deterministic seed where relevant.

Only `COMPLETE` runs with passed atomic publication and quality gates may support research output. A failed or interrupted run remains visible and cannot publish a complete snapshot.

### 10.3 Snapshot manifest

A snapshot manifest identifies:

- snapshot and parent snapshot identities;
- contract, quality-rule, schema, code, configuration, and run identities;
- data cutoff and decision-eligible time;
- included sources and immutable partitions;
- partition hashes, record counts, coverage, and min/max event and availability times;
- point-in-time universe version;
- aggregate quality state; and
- atomic publication status.

The manifest and every referenced partition become visible atomically. A missing file, extra unmanifested file, hash mismatch, partial write, or incomplete manifest invalidates the snapshot.

### 10.4 Quality manifest

The quality manifest records rule-set and contract versions, evaluation time, scope, expected and observed counts, disposition counts, flag counts, rule-level results, affected instruments/fields/sessions, thresholds fingerprint, approved exceptions, and final dataset state. It must be sufficient to explain why an output was eligible, warned, abstained, or failed.

## 11. Acceptance-test specification

Future implementation must include automated tests for at least the following cases.

| Test family | Required proof |
| --- | --- |
| Schema and field catalog | Unknown versions, fields, types, units, and incompatible analytical roles fail closed. |
| Timestamp chronology | Invalid event/availability/retrieval/processing order is rejected; valid late arrivals preserve their actual eligibility. |
| As-of eligibility | A record published or revised after the simulated decision time cannot enter the historical result. |
| Revision leakage | Latest revised history cannot replace the vintage available at an earlier decision. |
| Instrument identity | Symbol changes, validity intervals, ticker reuse, and unavailable classification versions resolve point-in-time or abstain. |
| Trading calendar | Holidays, early closes, unscheduled closures, and UTC/local-date boundaries produce the correct session identity. |
| Price and OHLC | Nonfinite, nonpositive, inconsistent OHLC, and mixed-basis records quarantine. |
| Adjustments | Splits and distributions are versioned; unresolved actions block affected adjusted returns. |
| Volume | Negative, incompatible-session, and inconsistent-convention volume fails; missing volume is not neutralized. |
| Breadth | Counts cannot exceed eligible point-in-time constituents; missing constituents change completeness explicitly. |
| Flow taxonomy | Price/volume/breadth cannot be labeled flow; estimated inputs and formulas cannot become Observed Flow. |
| Investor-class claim | ETF flow without direct investor-class evidence cannot be labeled institutional. |
| Missing data | Required gaps produce `DATA_INSUFFICIENT`, not zero, carry-forward, or silent row deletion. |
| Duplicate handling | Exact duplicates coalesce deterministically with counts; conflicts quarantine unless a versioned precedence rule resolves them. |
| Stale and partial data | Stale benchmark, source outage, partial response, market holiday, and legitimate zero activity remain distinguishable. |
| Manifest and hash | Missing lineage, hash mismatch, partition mismatch, or incomplete run invalidates the dataset. |
| Atomic publication | Partial outputs cannot be observed as a complete snapshot. |
| Determinism | Identical immutable inputs, code, configuration, and versions reproduce equivalent canonical content and counts. |
| Output explanation | Each suggestion retains evidence class, supporting and conflicting evidence, quality state, confidence, limitations, and abstention reason where applicable. |

Property-based tests are appropriate for chronology, range, uniqueness, missingness, duplicate ordering, and revision sequences. All research validation uses synthetic fixtures until data acquisition is separately authorized.

## 12. Claim and report gates

Before a future daily or weekly output is published:

1. the run and snapshot are complete and hash-valid;
2. the data cutoff and decision-eligible timestamp are explicit;
3. all required inputs for each claim pass their field and as-of rules;
4. incomplete evidence produces abstention for the affected claim;
5. Observed Flow, Estimated Flow, and Demand Proxy sections remain separate;
6. suggestions name supporting and conflicting evidence, confidence, limitations, and invalidation conditions;
7. no ETF flow is labeled institutional without direct investor-class evidence; and
8. automated delivery occurs only if separately authorized in Phase 11.

A valid Demand Proxy report may coexist with a `DATA_INSUFFICIENT` flow section. The absence of flow data cannot be described as no flow.

## 13. Exceptions and change control

- There are no silent waivers.
- A temporary exception identifies rule, scope, owner, rationale, start, expiry, and effect on claims.
- An exception cannot waive hard isolation, licensing, hash, lineage, chronology, future-data, or investor-class claim rules.
- Repeated exceptions require a contract or source-mapping change rather than permanent ad hoc suppression.
- Material changes create `mrie.quality.v2` or another governed successor and include backward-compatibility and migration analysis.

## 14. Foundational-schema boundary

Migration 1 stores quality flags and validation summaries as strings and does not contain dedicated snapshot or quality-manifest tables. These v1 rules specify the future structured content without altering the accepted warehouse. Any physical implementation, new table, column, or migration requires separate later authorization.
