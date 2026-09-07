# IR-D1 Independent Review and v1.2 Corrections

**Rejected candidate:** IR-D1 v1.1
**Rejected commit:** `efdcb60ab72d8f168ad2872159416bf8ba3768b6`
**Rejected design bytes:** 15,065
**Rejected design SHA-256:** `D8EC9AF741F8F600494F9D27AAB74D93F26A94BC9B867F820F876ED9A44EB1FF`
**Review date:** September 6, 2026
**Verdict:** `REJECT / TWO_P1 / TWO_P2 / ZERO_P3`
**Corrected candidate:** IR-D1 v1.2, awaiting fresh independent review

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

The rejected v1.1 remains preserved in Git. No code implementation, raw/private data access, network request, second vintage, `M:` contact, or other external action occurred. Conditional `IR-I1` authority did not trigger from the rejection. The corrected v1.2 requires a fresh independent approval before acceptance and offline implementation.
