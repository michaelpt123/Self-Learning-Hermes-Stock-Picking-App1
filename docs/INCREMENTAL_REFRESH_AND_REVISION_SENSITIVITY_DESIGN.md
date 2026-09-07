# MRIE Incremental Refresh and Revision-Sensitivity Design v1.1

**Design checkpoint:** `IR-D1`
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline
**Status:** Design completion candidate; not independently reviewed or accepted
**Date:** September 6, 2026
**Live authority:** None
**User numeric-materiality rule:** Mean absolute revision below 1% of the prior value is not concerning, subject to the structural safeguards below

## 1. Purpose

MRIE has one governed Yahoo/yfinance vintage for the frozen 19-instrument universe. That vintage supports a reproducible revised-history reconstruction, but it cannot show whether Yahoo later changed overlapping history. This design defines the smallest safe path to a second governed vintage and the comparison required by ADR 0008 controls 4 and 9.

The design deliberately separates three future actions:

1. offline implementation and synthetic proof;
2. one separately reviewed and authorized live retrieval; and
3. project-local normalization and revision-sensitivity analysis after a complete second vintage exists.

This document authorizes none of those future actions.

## 2. Governing constraints

- The universe remains exactly `mrie.core19.v1`.
- Yahoo/yfinance remains provisional, with `LICENSING_UNKNOWN` and the risk acceptance in ADR 0008.
- Every received payload is immutable, content-addressed, create-once, and verified by byte count and SHA-256 before use.
- The accepted first raw snapshot and every accepted Research Slice 1 artifact remain unchanged and reproducible.
- A later retrieval is explicit and operator-initiated. No scheduler, recurring job, account, credential, or new provider is introduced.
- Price and volume remain `DEMAND_PROXY`; the retrieval supplies neither Observed Flow nor Estimated Flow.
- The second vintage cannot produce a `VERIFIED` historical point-in-time claim. Yahoo does not expose the publication time, correction time, or authoritative revision order of historical values.
- `C:\Projects\Market Rotation Intelligence Engine` remains the sole authoritative root. The parked `M:` storage track is outside this design.

## 3. Checkpoint identities and sequence

`IR-D1` is this design-only checkpoint. It is not a new architecture phase and does not reopen the rejected Checkpoint 3B implementation candidates.

A later user decision may authorize these separately:

| Identity | Future scope | Tier | Entry gate |
| --- | --- | --- | --- |
| `IR-I1` | Offline implementation, synthetic fixtures, CLI dry paths, and tests | Tier 3, plus only explicitly named project-local Tier 2 reads | Accepted `IR-D1`; no network |
| `IR-R1` | One frozen live second-vintage retrieval | Tier 1 | Clean committed `IR-I1`, complete gate, fixture rehearsal, fresh independent review, exact user authority |
| `IR-A1` | Build the second silver snapshot, paired gold runs, and revision-sensitivity report | Tier 2 | `IR-R1` publishes one complete, verified raw snapshot; separate active checkpoint |

An `IR-R1` authorization is consumed at the first network request. It may cover the frozen 19-request sequence as one action, but a partial or failed contacted run cannot be retried without a new explicit authorization. Failure before network contact does not consume authority under the operating model.

## 4. Second-vintage retrieval boundary

The future `IR-R1` freeze must bind all of the following before network contact:

- the exact implementation commit and clean worktree;
- exact command and configuration fingerprints;
- `yfinance==1.7.0` and the existing source mapping identity;
- the ordered 19-symbol universe;
- the first session `2025-01-27`;
- an exact new cutoff and XNYS session count;
- one full-overlap request window from `2025-01-27` through the new cutoff for every instrument;
- the permitted Yahoo host/path, request count, response-size bounds, timeouts, and retry policy;
- new run, request, source-manifest, quality-manifest, and snapshot identities; and
- the exact prior parent snapshot identity and manifest hash.

The cutoff must be the latest completed XNYS session no later than the prior trading day when the run begins. Same-session data is excluded because Yahoo publication finality remains unverified. The freeze records the exact cutoff rather than calculating it after authority is granted.

The future raw snapshot must contain all 19 instruments over the same historical start plus every expected completed session through the new cutoff. This is an incremental **vintage** in MRIE storage, but a full-overlap source request. Full overlap is necessary to measure silent historical drift across the original 400-session study window.

No partial result can publish `COMPLETE`. A missing instrument, missing expected session, failed quality gate, hash mismatch, ambiguous response, or identity mismatch yields an explicit failed/invalid run and no second-vintage analysis.

## 5. Immutable storage and lineage

- Every network response receives a new retrieval/request manifest even when its bytes exactly match an earlier response.
- Exact repeated bytes may reference an already present content-addressed object only after its byte count and SHA-256 reconcile; no existing object is rewritten.
- Changed bytes create a new content object and new source-manifest identity.
- The second snapshot has a new `snapshot_id` and sets `parent_snapshot_id` to `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`.
- The parent binding also records the first snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`.
- Publication is append-only and publish-last. The first snapshot, its one-shot marker, silver snapshot, gold runs, reports, and review evidence are never edited, deleted, or relabeled.
- The second snapshot carries its own decision-eligibility time equal to or later than its retrieval completion time and remains `LATEST_REVISED_HISTORY / AVAILABILITY_INFERRED`.

## 6. Revision identity and comparison key

The canonical comparison key is:

`(instrument_version_id, session_date, field_name, price_basis, unit, currency)`

For each key in the union of the two complete silver vintages, the comparison emits exactly one status:

- `UNCHANGED`: both vintages contain semantically identical canonical values;
- `ADDED_IN_LATER_VINTAGE`: present only in the second vintage, including genuinely new sessions;
- `CHANGED_IN_LATER_VINTAGE`: both contain the key but the canonical value differs;
- `OMITTED_IN_LATER_VINTAGE`: present in the first vintage but absent from the second; or
- `NOT_COMPARABLE`: required semantics, quality, or lineage prevent a valid comparison.

Numeric equality uses the canonical decimal representation before conversion to analytical floating-point values. Sparse distributions and split events distinguish absence from a reported zero. Raw capital-gains evidence remains outside the v1 canonical observation set and is reported separately as `DATA_INSUFFICIENT`, never merged into cash distributions.

Each changed or omitted record retains both observation identities, both revision identities, both source manifests, both immutable partition hashes, both retrieval times, the exact old and new canonical values where present, and the comparison-run identity.

## 7. Precedence rule

Yahoo does not supply a trustworthy correction timestamp, revision identifier, or proof that retrieval order is authoritative revision order. Therefore:

- MRIE does not apply “latest retrieved wins” to create a merged canonical history.
- Neither vintage silently supersedes the other.
- `superseded_record_id` remains unset unless later source evidence establishes an authoritative relationship.
- Research is snapshot-scoped: a run uses one complete named vintage, never an unrecorded mixture.
- The first-vintage report remains reproducible and decision-eligible only from its recorded retrieval time.
- A second-vintage reconstruction is a separate revised-history simulation decision-eligible only from the second retrieval time.
- As-of selection between the two snapshots is permitted only by their MRIE availability times for analyses explicitly asking, “What complete vintage had MRIE received by this date?” It is not represented as the value Yahoo historically published on the event date.

This is a versioned received-vintage rule, not a claim about provider revision precedence.

## 8. Revision-sensitivity analysis

`IR-A1` must use the same accepted silver transformation semantics and the byte-unchanged `mrie.phase4_baseline.v1` policy on each complete vintage. Both sides are recomputed with the same code/configuration identity so data-vintage effects are not confounded with code changes.

The comparison report must include:

1. overlapping and new session counts by instrument;
2. unchanged, added, changed, omitted, and not-comparable counts by field, instrument, and session;
3. exact and percentage change distributions for prices, adjusted close, volume, distributions, and splits;
4. changes in sector rank ordering for every jointly evaluable session;
5. changes in leadership state, entry date, exit date, duration, and as-of leader set;
6. changes in threshold crossings and persistence decisions;
7. added, removed, or changed episodes and handoffs;
8. exact changes in reported absolute and SPY-relative returns; and
9. every Research Slice 1 report statement whose underlying value or classification changes.

No numeric difference is silently rounded away for classification. The report may display rounded values, but it must retain exact machine-readable differences.

The user's September 6, 2026 numeric-materiality rule is implemented as follows:

- for every changed, comparable numeric overlap record whose prior value is nonzero, compute `absolute_revision_ratio = abs(later_value - prior_value) / abs(prior_value)` from the canonical decimal values;
- compute the unweighted mean across changed comparable records, without diluting it with unchanged records;
- also report the same mean and the maximum by canonical field and instrument so the aggregate cannot hide a concentrated change;
- exclude added, omitted, not-comparable, and prior-zero records from the percentage denominator and report them as separate counts with their exact absolute differences where defined; and
- annotate the paired result `USER_NUMERIC_TOLERANCE_MET` when the aggregate mean is strictly below `0.01`.

This threshold is a triage rule, not an evidence-deletion rule. Every difference remains preserved for later review. A mean at or above 1% receives `USER_NUMERIC_REVIEW_REQUIRED`.

Structural materiality overrides the numeric tolerance: any change in sector rank, threshold result, leadership state, episode, handoff, entry/exit date, as-of leader set, or report classification produces `REVISION_SENSITIVE` even when the numeric mean is below 1%. A prior-zero percentage, omission, or not-comparable record cannot be declared immaterial by the 1% rule; it remains separately visible and may require review if it affects a governed output.

## 9. Result states and claim ceiling

The paired analysis ends in one of these states:

- `NO_OBSERVED_REVISION`: no overlapping canonical value changed or disappeared;
- `REVISION_OBSERVED_OUTPUT_STABLE`: input changes exist, but no governed structural output changed; it also records either `USER_NUMERIC_TOLERANCE_MET` or `USER_NUMERIC_REVIEW_REQUIRED`;
- `REVISION_SENSITIVE`: at least one governed structural output changed;
- `DATA_INSUFFICIENT`: the second snapshot or comparison is incomplete, invalid, or not comparable.

`NO_OBSERVED_REVISION` means only that two received vintages matched over the overlap. It does not prove that no provider revision occurred between retrievals.

A complete comparison replaces `REVISION_UNKNOWN` only with a precise measured-two-vintage result. It does not remove `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `LICENSING_UNKNOWN`, `UNSEALED_HISTORICAL_EVIDENCE`, or `PUBLICATION_NOT_PROVEN_LINEARIZABLE`. The research claim ceiling remains `INFERRED`; `VERIFIED` point-in-time history remains unreachable from these Yahoo vintages.

Promotion means only that the user may accept a conclusion as empirically stable across the two observed vintages. It does not convert the conclusion into investment advice or a verified historical fact.

## 10. Required offline proof before live authority

`IR-I1` must provide synthetic and property tests for:

- exact-repeat retrievals with distinct retrieval manifests;
- one-field price, adjusted-close, volume, distribution, and split changes;
- changed-record mean absolute revision below, exactly at, and above 1%, including proof that unchanged records do not dilute the mean;
- prior-zero, added, omitted, and not-comparable records excluded from the percentage denominator and retained separately;
- a sub-1% numeric mean that still becomes `REVISION_SENSITIVE` when a rank, threshold, leadership, episode, handoff, or report classification changes;
- disappearing and newly appearing sparse events;
- newly added sessions separated from revisions to overlap sessions;
- missing instruments, sessions, and fields;
- ambiguous duplicates and conflicts that quarantine rather than use row order;
- deterministic identities independent of input ordering;
- parent-snapshot mismatch, hash mismatch, and incomplete publication;
- atomic publish-last behavior and rollback evidence;
- snapshot-scoped silver and gold reproduction;
- rank, threshold, leader, episode, handoff, and return sensitivity;
- exact abstention when either side is incomplete; and
- future-data isolation and decision-time eligibility.

The complete `scripts/check.ps1` gate must pass with the existing statement and branch thresholds. A fixture rehearsal must exercise the same CLI entry point and publication path intended for `IR-R1` while using no network and no live raw destination.

## 11. Review and future authorization gates

Before any `IR-R1` request, a fresh independent reviewer must approve:

- the accepted `IR-D1` design;
- the exact `IR-I1` implementation commit;
- all new schemas and precedence rules;
- the full gate and fixture-rehearsal evidence;
- the frozen cutoff, session count, request count, host/path, byte limits, and command; and
- proof that the first snapshot and accepted Research Slice 1 artifacts cannot be overwritten.

The user must then explicitly authorize the exact frozen `IR-R1` action. Successful retrieval does not automatically authorize `IR-A1`; the analysis checkpoint remains a separate decision.

## 12. Explicit non-authorization

`IR-D1` does not authorize code implementation, raw-evidence access, a Yahoo/yfinance or other network request, a second vintage, a fixture that touches the live raw namespace, installation or dependency change, Checkpoint 3C, Migration 2, Phase 6 or later work, scheduling, report delivery, `M:` access, storage-track re-entry, host or security changes, deletion, migration, brokerage connectivity, recommendations, orders, or trading.
