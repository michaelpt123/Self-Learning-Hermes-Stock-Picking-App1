# IR-D1 Independent Reviews and v1.4 Corrections

**Rejected candidate:** IR-D1 v1.1
**Rejected commit:** `efdcb60ab72d8f168ad2872159416bf8ba3768b6`
**Rejected design bytes:** 15,065
**Rejected design SHA-256:** `D8EC9AF741F8F600494F9D27AAB74D93F26A94BC9B867F820F876ED9A44EB1FF`
**Review date:** September 6, 2026
**Verdict:** `REJECT / TWO_P1 / TWO_P2 / ZERO_P3`
**Second rejected candidate:** IR-D1 v1.2
**Second rejected commit:** `d76fc6dc7e13a8895d7df99bafdec29b7b1d6610`
**Second rejected design bytes:** 21,189
**Second rejected design SHA-256:** `55935452872CE9E9B2C68D222D0B5AF9630C78C141747054891BE06954B47B1C`
**Second verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
**Third rejected candidate:** IR-D1 v1.3
**Third rejected commit:** `18c8763e08b3687b809a1f7bf85238e74a4e8bfd`
**Third rejected design bytes:** 23,735
**Third rejected design SHA-256:** `32C9B92B6555C6C039D5F8200CDB5893E22C98D93A700240B49DDAF3CFC96795`
**Third verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
**Accepted candidate:** IR-D1 v1.4
**Accepted commit:** `5d2252f4e6bfe5b84bece5adacf66037b34b914a`
**Accepted design bytes:** 25,081
**Accepted design SHA-256:** `9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7`
**Correction-verification verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

## Independent findings

### P1 — Frozen policy could not execute against the second vintage

IR-D1 v1.1 required both vintages to run under byte-unchanged `mrie.phase4_baseline.v1`. That policy binds the first raw snapshot ID/hash and exactly 400 sessions ending `2026-08-28`; current gold loading correctly refuses a different parent, hash, session count, or calendar. The design therefore could not produce its specified second paired run without changing the frozen policy, bypassing lineage, or mislabeling the result.

### P1 — New sessions were confounded with historical revisions

The second snapshot intentionally extends beyond the first cutoff, but v1.1 did not constrain structural comparisons to the common historical window. Ordinary new-session evolution could therefore change open episodes, leader sets, handoffs, durations, and report classifications and be falsely labeled revision sensitivity.

### P2 — Omitted-side lineage required nonexistent identities

An omitted later-vintage key has no later observation or revision identity, yet v1.1 required both identities on every omitted comparison record.

### P2 — Empty percentage denominator had no outcome

Prior-zero, omitted, added, and not-comparable records were excluded from the 1% denominator, but v1.1 required every stable changed result to carry either tolerance-met or review-required. An observed-change set containing only excluded records had no valid state.

## v1.2 corrections

IR-D1 v1.2:

1. creates a distinct `mrie.phase4_revision_comparison.v1` execution contract that hash-binds and exactly copies all analytical parameters from the frozen baseline while parameterizing only the two input lineages and the common window;
2. freezes revision sensitivity to the original 400 sessions and reports post-cutoff sessions in a separate extension stream that cannot trigger `REVISION_SENSITIVE`;
3. defines side-specific nullable comparison lineage and prohibits invented identities for absent records;
4. adds `USER_NUMERIC_TOLERANCE_NOT_EVALUABLE` for an empty denominator and maps `NOT_COMPARABLE` fields to explicit overall or field-level abstention;
5. requires an exact-decimal companion bound to raw and silver because existing silver `float64` alone cannot prove source-decimal equality;
6. requires a child-aware append-only publisher because the current publish-last path is initial-run-only; and
7. replaces the doctor's original-singleton raw inventory assumption with versioned per-vintage and union reconciliation while preserving the original 62-file baseline.

## v1.2 independent finding

The second independent reviewer confirmed that v1.2 adequately resolved every original P1 and P2, including the comparison contract, common-window isolation, nullable missing-side lineage, zero denominator, child publication, versioned inventory, and exact-decimal evidence. It found one remaining P2: the phrase “19-request sequence” described logical symbol work but did not freeze the possible three transport attempts per symbol. The design therefore did not state the maximum 57 transport contacts, require actual-count evidence, or require fail-before-contact enforcement at both ceilings.

## v1.3 correction

IR-D1 v1.3 separately freezes exactly 19 logical symbol requests, no more than three governed transport attempts for any symbol, and no more than 57 governed transport attempts for the run. It defines the pre-contact counting boundary, requires a durable append-only attempt ledger and actual-count reconciliation, and fails before transport when either ceiling would be exceeded. Library-internal retries are disabled; any enabled redirect, crumb, cookie, or other lower-level HTTP egress must pass through an instrumented counter and separately frozen ceiling. Fixture rehearsal must prove that no enabled path bypasses the counters.

## v1.3 independent finding

The third independent reviewer confirmed all earlier corrections and found one remaining P2: v1.3 consumed Tier 1 authority when the retry executor invoked the network-capable client, but that client can still fail in several local validation, locking, clock, cache, or ticker-construction steps before its project-controlled HTTP egress hook. It also required the actual-HTTP ledger itself—not only the outer adapter ledger—to reserve durably, enforce its ceiling before contact, and distinguish contacted from no-contact.

## v1.4 correction

IR-D1 v1.4 preserves the conservative outer adapter count but explicitly states that it does not consume authority. It adds a separate durable egress reservation immediately before the underlying HTTP transport call, freezes the actual-HTTP ceiling at 57, consumes Tier 1 authority only when control crosses that hook, records `CONTACTED`, `NO_CONTACT`, or conservative `CONTACT_POSSIBLE`, and leaves authority unconsumed when every adapter attempt is proven to have stopped before egress. Both ledgers fail before their respective ceilings, and every enabled egress path must pass through the single counted hook.

## v1.4 correction verification

A fresh independent reviewer verified exact clean commit `5d2252f4e6bfe5b84bece5adacf66037b34b914a`, the 25,081-byte design, and SHA-256 `9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7`. It reconciled the operating-model contact boundary, the existing actual HTTP hook, both ledgers, all three ceilings, interruption semantics, and every prior analytical/publication correction and returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

The rejected v1.1, v1.2, and v1.3 remain preserved in Git. No code implementation, raw/private data access, network request, second vintage, `M:` contact, or other external action occurred before approval. The user's conditional continuation authority then accepted v1.4 and activated offline `IR-I1` as recorded in [`incremental_refresh_design_acceptance.md`](incremental_refresh_design_acceptance.md).
