# MRIE Incremental Refresh and Revision-Sensitivity Design v1.4

**Design checkpoint:** `IR-D1`
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline
**Status:** Corrected design completion candidate after rejected v1.1, v1.2, and v1.3; not accepted
**Date:** September 6, 2026
**Live authority:** None
**User numeric-materiality rule:** Mean absolute revision below 1% of the prior value is not concerning, subject to the structural safeguards below
**Rejected predecessors:** v1.1 at `efdcb60ab72d8f168ad2872159416bf8ba3768b6`, reviewed as two P1 and two P2 findings; v1.2 at `d76fc6dc7e13a8895d7df99bafdec29b7b1d6610`, reviewed as zero P1, one P2, and zero P3 findings; v1.3 at `18c8763e08b3687b809a1f7bf85238e74a4e8bfd`, reviewed as zero P1, one P2, and zero P3 findings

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

An `IR-R1` authorization covers exactly 19 logical symbol requests in the frozen universe order. Each logical request may make at most three governed adapter attempts, and the whole run may make at most 57 governed adapter attempts. An adapter attempt is counted when the retry executor is about to invoke the network-capable source-client operation, whether that operation returns a response, times out, raises, or produces no response. This outer count does **not** consume Tier 1 authority because client validation, locking, clock, cache, or ticker setup may still fail locally before egress.

`IR-I1` must implement a durable, append-only adapter-attempt ledger. Before each source-client invocation, it must reserve and persist the symbol, logical-request ordinal, per-symbol adapter-attempt ordinal, total adapter-attempt ordinal, endpoint identity, and attempt-start time. It must fail before invoking the client whenever the next per-symbol ordinal would exceed three or the next total ordinal would exceed 57. The completed evidence must reconcile the 19 logical requests, every adapter attempt, and whether each one reached the HTTP egress hook. A local pre-egress failure remains counted as an adapter attempt but does not consume Tier 1 authority.

Actual network authority is consumed only at the project-controlled HTTP egress hook, immediately when control crosses into the underlying transport call after every local validation and rate-limit step. Directly before that crossing, the hook must durably create an append-only egress reservation containing the adapter-attempt identity, symbol, endpoint identity, actual-HTTP ordinal, and reservation time. If the reservation cannot be persisted or the next actual-HTTP ordinal would exceed the frozen ceiling of 57, it must fail before the underlying transport is invoked and authority remains unconsumed. Each reservation receives a separate create-once disposition of `CONTACTED`, `NO_CONTACT`, or `CONTACT_POSSIBLE`; an interruption after reservation whose contact state cannot be proven is conservatively `CONTACT_POSSIBLE / AUTHORITY_CONSUMED`. A partial or failed contacted or contact-possible run cannot be retried without new explicit authority. A run that proves every adapter attempt stopped before the egress hook does not consume authority under the operating model.

Library-internal retry is disabled. Redirects, cookie or crumb bootstrap, or any other behavior capable of issuing an additional lower-level HTTP request must be disabled or pass through that same instrumented project-controlled egress hook and count against the frozen actual-HTTP ceiling. `IR-I1` must prove in fixture rehearsal that no enabled network path can bypass the hook or either ceiling. The future `IR-R1` freeze must record the adapter-attempt and actual-HTTP ceilings; neither may be calculated or raised after authority is granted.

## 4. Second-vintage retrieval boundary

The future `IR-R1` freeze must bind all of the following before network contact:

- the exact implementation commit and clean worktree;
- exact command and configuration fingerprints;
- `yfinance==1.7.0` and the existing source mapping identity;
- the ordered 19-symbol universe;
- the first session `2025-01-27`;
- an exact new cutoff and XNYS session count;
- one full-overlap request window from `2025-01-27` through the new cutoff for every instrument;
- the permitted Yahoo host/path, exactly 19 logical symbol requests, at most three governed adapter attempts per symbol, at most 57 governed adapter attempts total, and actual adapter-attempt evidence;
- at most 57 actual HTTP egresses, durable egress reservation and disposition evidence, the exact authority-consumption hook, response-size bounds, timeouts, and retry policy;
- new run, request, source-manifest, quality-manifest, and snapshot identities; and
- the exact prior parent snapshot identity and manifest hash.

The cutoff must be the latest completed XNYS session no later than the prior trading day when the run begins. Same-session data is excluded because Yahoo publication finality remains unverified. The freeze records the exact cutoff rather than calculating it after authority is granted.

The future raw snapshot must contain all 19 instruments over the same historical start plus every expected completed session through the new cutoff. This is an incremental **vintage** in MRIE storage, but a full-overlap source request. Full overlap is necessary to measure silent historical drift across the original 400-session study window.

Two time windows are permanently distinct:

- **Revision-comparison window:** exactly the original 400 XNYS sessions from `2025-01-27` through `2026-08-28`. Only differences inside this common window can contribute to revision-sensitivity states or the user's 1% metric.
- **Incremental-extension window:** sessions strictly after `2026-08-28` through the second cutoff. These are new observations, not revisions. They receive a separate extension summary and can never trigger `REVISION_SENSITIVE`.

Every structural comparison, including ranks, thresholds, leader sets, episodes, handoffs, entry/exit dates, durations, returns, and report statements, is recomputed with both vintages truncated to the exact revision-comparison window. A later-cutoff report is a separate incremental research output and is not compared with the accepted Research Slice 1 report as revision evidence.

No partial result can publish `COMPLETE`. A missing instrument, missing expected session, failed quality gate, hash mismatch, ambiguous response, or identity mismatch yields an explicit failed/invalid run and no second-vintage analysis.

## 5. Immutable storage and lineage

- Every network response receives a new retrieval/request manifest even when its bytes exactly match an earlier response.
- Exact repeated bytes may reference an already present content-addressed object only after its byte count and SHA-256 reconcile; no existing object is rewritten.
- Changed bytes create a new content object and new source-manifest identity.
- The second snapshot has a new `snapshot_id` and sets `parent_snapshot_id` to `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`.
- The parent binding also records the first snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`.
- Publication is append-only and publish-last. The first snapshot, its one-shot marker, silver snapshot, gold runs, reports, and review evidence are never edited, deleted, or relabeled.
- The second snapshot carries its own decision-eligibility time equal to or later than its retrieval completion time and remains `LATEST_REVISED_HISTORY / AVAILABILITY_INFERRED`.

The current `ImmutableManifestStore.publish_snapshot_last` path is initial-run-only: it rejects non-null parents and reasons about a namespace containing one run. `IR-I1` must add a separately named child-vintage publication path or safely generalize that validator while preserving every original-backfill test and behavior. It must validate only the proposed child's graph plus explicitly permitted pre-existing immutable ancestors, refuse foreign or unmanifested additions, and prove that no prior path is opened for replacement.

The current raw-inventory doctor check is bound to the original 62-file inventory. `IR-I1` must replace the whole-tree singleton assumption with versioned inventory reconciliation: the original 62-file aggregate remains an immutable named baseline, while each later complete snapshot and the union of all admitted content and manifests are independently enumerated and hash-verified. A legitimate child vintage must not make doctor fail, and an unmanifested extra file must still fail closed.

## 6. Revision identity and comparison key

The canonical comparison key is:

`(instrument_version_id, session_date, field_name, price_basis, unit, currency)`

For each key in the union of the two complete silver vintages inside the revision-comparison window, the comparison emits exactly one status:

- `UNCHANGED`: both vintages contain semantically identical canonical values;
- `ADDED_IN_LATER_VINTAGE`: present only in the second vintage within the common window;
- `CHANGED_IN_LATER_VINTAGE`: both contain the key but the canonical value differs;
- `OMITTED_IN_LATER_VINTAGE`: present in the first vintage but absent from the second; or
- `NOT_COMPARABLE`: required semantics, quality, or lineage prevent a valid comparison.

Numeric equality uses the canonical decimal representation before conversion to analytical floating-point values. Sparse distributions and split events distinguish absence from a reported zero. Raw capital-gains evidence remains outside the v1 canonical observation set and is reported separately as `DATA_INSUFFICIENT`, never merged into cash distributions.

Current silver stores analytical `float64`, which cannot prove exact source-decimal identity. `IR-I1` therefore defines a create-once `mrie.revision_value.v1` companion record derived from the verified raw payload and reconciled to its silver observation. It retains the canonical decimal text, presence semantics, comparison key, raw partition hash, silver observation/revision identity when present, source manifest, snapshot, and retrieval time. The companion is comparison evidence, not a replacement canonical observation, and it must hash-bind both raw and silver parents. Exact equality and the 1% metric use this companion; gold calculations continue to use the governed analytical values.

Comparison lineage is explicitly side-specific and nullable:

- `UNCHANGED` and `CHANGED_IN_LATER_VINTAGE` require both prior and later observation, revision, source-manifest, partition, value, and retrieval fields;
- `ADDED_IN_LATER_VINTAGE` requires the later side and records null prior observation/revision/value fields while still binding the prior snapshot and comparison window;
- `OMITTED_IN_LATER_VINTAGE` requires the prior side and records null later observation/revision/value fields while still binding the later snapshot, its complete manifest, and the comparison run; and
- `NOT_COMPARABLE` requires every side that actually exists plus a reason code. It must never invent an identity or value for an absent side.

Sessions in the incremental-extension window use separate `NEW_SESSION_OBSERVATION` records. They are excluded from the revision comparison, numeric denominator, and structural sensitivity state.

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

The frozen `mrie.phase4_baseline.v1` file binds the first raw snapshot identity/hash and exactly 400 sessions, so it cannot truthfully execute against a later snapshot. It remains byte-unchanged and continues to govern the accepted Research Slice 1 run.

`IR-I1` must instead define `mrie.phase4_revision_comparison.v1`, a comparison execution contract, not a new Rotation Score or Phase 6 policy. Its canonical manifest must bind:

- the SHA-256 of the unchanged `mrie.phase4_baseline.v1` file;
- an exact copy of every analytical formula, lookback, lag, threshold, tie-break, persistence, hysteresis, missing-data, and abstention parameter from that policy;
- the prior and later raw and silver snapshot identities and manifest hashes;
- the exact common 400-session comparison window; and
- one implementation, configuration, and dependency-lock identity used for both sides.

The comparison contract parameterizes only input lineage; it must reject any analytical-parameter difference from the frozen baseline. Its outputs use `mrie.revision_comparison_manifest.v1` and must not claim to be ordinary runs under `mrie.phase4_baseline.v1`. Both sides are recomputed by the same engine and exact analytical parameter set after truncation to the common window, preventing code, parameter, and calendar differences from being mistaken for data-vintage effects.

The comparison report must include:

1. overlapping revision-window and separate extension-window session counts by instrument;
2. unchanged, added, changed, omitted, and not-comparable counts by field, instrument, and session;
3. exact and percentage change distributions for prices, adjusted close, volume, distributions, and splits;
4. changes in sector rank ordering for every jointly evaluable common-window session;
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

This threshold is a triage rule, not an evidence-deletion rule. Every difference remains preserved for later review. A mean at or above 1% receives `USER_NUMERIC_REVIEW_REQUIRED`. When observed common-window changes exist but every changed record is excluded from the percentage denominator, the annotation is `USER_NUMERIC_TOLERANCE_NOT_EVALUABLE`; that state is conservatively review-gated and is never treated as below 1%.

Structural materiality overrides the numeric tolerance: any change in sector rank, threshold result, leadership state, episode, handoff, entry/exit date, as-of leader set, or report classification produces `REVISION_SENSITIVE` even when the numeric mean is below 1%. A prior-zero percentage, omission, or not-comparable record cannot be declared immaterial by the 1% rule; it remains separately visible and may require review if it affects a governed output.

## 9. Result states and claim ceiling

The paired analysis ends in one of these states:

- `NO_OBSERVED_REVISION`: no common-window canonical value changed, appeared, or disappeared;
- `REVISION_OBSERVED_OUTPUT_STABLE`: input changes exist, but no governed structural output changed;
- `REVISION_SENSITIVE`: at least one governed structural output changed;
- `DATA_INSUFFICIENT`: the second snapshot or comparison is incomplete, invalid, or not comparable.

The numeric annotation is `NOT_APPLICABLE` for `NO_OBSERVED_REVISION`; otherwise it is exactly one of `USER_NUMERIC_TOLERANCE_MET`, `USER_NUMERIC_REVIEW_REQUIRED`, or `USER_NUMERIC_TOLERANCE_NOT_EVALUABLE`.

A `NOT_COMPARABLE` key in either frozen-policy input (`price.adjusted_close` or `volume.shares`) makes the overall structural result `DATA_INSUFFICIENT`. A `NOT_COMPARABLE` key in another canonical field makes that field's comparison `DATA_INSUFFICIENT` and forces an explicit partial-input warning, but does not erase a complete price/volume structural result. No stability statement may cover a field whose comparison is incomplete.

`NO_OBSERVED_REVISION` means only that two received vintages matched over the overlap. It does not prove that no provider revision occurred between retrievals.

A complete comparison replaces `REVISION_UNKNOWN` only with a precise measured-two-vintage result. It does not remove `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `LICENSING_UNKNOWN`, `UNSEALED_HISTORICAL_EVIDENCE`, or `PUBLICATION_NOT_PROVEN_LINEARIZABLE`. The research claim ceiling remains `INFERRED`; `VERIFIED` point-in-time history remains unreachable from these Yahoo vintages.

Promotion means only that the user may accept a conclusion as empirically stable across the two observed vintages. It does not convert the conclusion into investment advice or a verified historical fact.

## 10. Required offline proof before live authority

`IR-I1` must provide synthetic and property tests for:

- exact-repeat retrievals with distinct retrieval manifests;
- one-field price, adjusted-close, volume, distribution, and split changes;
- changed-record mean absolute revision below, exactly at, and above 1%, including proof that unchanged records do not dilute the mean;
- prior-zero, added, omitted, and not-comparable records excluded from the percentage denominator and retained separately;
- an all-excluded denominator producing `USER_NUMERIC_TOLERANCE_NOT_EVALUABLE`, never tolerance-met;
- a sub-1% numeric mean that still becomes `REVISION_SENSITIVE` when a rank, threshold, leadership, episode, handoff, or report classification changes;
- disappearing and newly appearing sparse events;
- newly added sessions emitted only as extension records and unable to change revision-sensitivity state;
- missing instruments, sessions, and fields;
- ambiguous duplicates and conflicts that quarantine rather than use row order;
- deterministic identities independent of input ordering;
- parent-snapshot mismatch, hash mismatch, and incomplete publication;
- child publication in a pre-existing multi-vintage namespace without weakening the original publish-last path;
- versioned raw-inventory reconciliation that accepts manifested child evidence and rejects unmanifested extras;
- atomic publish-last behavior and rollback evidence;
- exact-decimal companion reconciliation to raw and silver, including refusal on float-only or identity mismatch;
- paired common-window reproduction under `mrie.phase4_revision_comparison.v1`, plus proof that its analytical parameters cannot drift from the frozen baseline;
- rejection of a later snapshot, later cutoff, or extended session count by the original `mrie.phase4_baseline.v1` path rather than bypassing its lineage;
- rank, threshold, leader, episode, handoff, and return sensitivity;
- exact abstention when either side is incomplete; and
- future-data isolation and decision-time eligibility.
- exactly 19 logical symbol requests, per-symbol adapter-attempt ceiling three, total adapter-attempt ceiling 57, durable outer-attempt counting, and actual-count reconciliation;
- local pre-egress adapter failures recorded without consuming authority, plus consumption exactly at the first underlying HTTP transport invocation;
- a durable egress reservation before each possible HTTP contact, actual-HTTP ceiling 57, fail-before-contact enforcement, contacted/no-contact/contact-possible disposition, and conservative interruption handling; and
- refusal of any enabled library-internal retry or uncounted redirect, crumb, cookie, or other HTTP egress path.

The complete `scripts/check.ps1` gate must pass with the existing statement and branch thresholds. A fixture rehearsal must exercise the same CLI entry point and publication path intended for `IR-R1` while using no network and no live raw destination.

## 11. Review and future authorization gates

Before any `IR-R1` request, a fresh independent reviewer must approve:

- the accepted `IR-D1` design;
- the exact `IR-I1` implementation commit;
- all new schemas and precedence rules;
- the full gate and fixture-rehearsal evidence;
- the frozen cutoff, session count, exactly 19 logical requests, per-symbol and total adapter-attempt ceilings, actual-HTTP ceiling, dual-ledger evidence schema, exact egress/consumption hook, host/path, byte limits, and command; and
- proof that the first snapshot and accepted Research Slice 1 artifacts cannot be overwritten.

The user must then explicitly authorize the exact frozen `IR-R1` action. Successful retrieval does not automatically authorize `IR-A1`; the analysis checkpoint remains a separate decision.

## 12. Explicit non-authorization

`IR-D1` does not authorize code implementation, raw-evidence access, a Yahoo/yfinance or other network request, a second vintage, a fixture that touches the live raw namespace, installation or dependency change, Checkpoint 3C, Migration 2, Phase 6 or later work, scheduling, report delivery, `M:` access, storage-track re-entry, host or security changes, deletion, migration, brokerage connectivity, recommendations, orders, or trading.
