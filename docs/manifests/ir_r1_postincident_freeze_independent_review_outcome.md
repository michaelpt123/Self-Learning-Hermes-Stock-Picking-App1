# MRIE IR-R1 Post-Incident Freeze Independent Review Outcome

**Review date:** September 9, 2026

**Reviewed candidate commit:** `8f4e892584f47f569c99388f04dbe5b2c94eb230`

**Candidate parent:** `ca40f766c38f3fe867f0c618d8d81cd1a872400a`

**Freeze bytes / SHA-256:** `20,309` / `A7EB762779C6625525C2D1CBDFA209D902D6E3F106D0BE31A673CD67263C1784`

**Execution-scope SHA-256:** `837C6A07698D39CB85D9AFAEAD85A9223AAE23A84E031729671B5448BFF0E1FD`

**Independent decision:** `REJECT / ONE_P1 / ONE_P2 / ZERO_P3`

**Operational status:** `REJECTED / NOT_AUTHORIZED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED`

## P1 — mandatory end-to-end safety evidence is absent

The candidate's own preparation record truthfully states that the exact same-entry fixture rehearsal was `NOT_EXECUTED` after the execution safety layer rejected starting the full launcher without an operating-system egress barrier. The complete gate was also not run because it includes the same launcher subprocess surface.

Both items are mandatory preconditions under [`../OPERATING_MODEL.md`](../OPERATING_MODEL.md) and accepted IR-D1 v1.4. The accepted design requires the complete gate and the end-to-end same-entry disposable-fixture rehearsal before an IR-R1 freeze can receive the approval needed to request Tier-1 authority. It also requires the independent reviewer to approve that evidence. The four static freeze tests and two no-transport regressions do not substitute for the missing proof.

This is a blocking live-safety P1, not a conditional approval item. The prior native-curl incident demonstrates why a Python-level or asserted no-network boundary is insufficient for a full-launcher safety claim.

## P2 — maintained handoff memory was stale and contradictory

The reviewed candidate's [`../PROJECT_MEMORY.md`](../PROJECT_MEMORY.md) incorrectly stated that an IR-R1 independent-review JSON existed, described the retired `d96a427758a5f847d2b1ca1810d2e7779116d98b` freeze as the current independently approved proposal, and concluded that the exact non-authorizing freeze was approved. The canonical [`../CURRENT_PHASE.md`](../CURRENT_PHASE.md) correctly said review was still pending, so the stale memory did not create a runtime authority bypass. It was nevertheless a material continuity and governance defect.

The outcome commit corrects those maintained-memory statements. It does not alter the reviewed candidate or convert the verdict.

## Positive exact-byte reconciliation

The reviewer independently established:

- exact candidate `8f4e892584f47f569c99388f04dbe5b2c94eb230` with sole parent `ca40f766c38f3fe867f0c618d8d81cd1a872400a` and a clean worktree;
- canonical 20,309-byte freeze SHA-256 `A7EB762779C6625525C2D1CBDFA209D902D6E3F106D0BE31A673CD67263C1784`;
- canonical 7,545-byte execution scope SHA-256 `837C6A07698D39CB85D9AFAEAD85A9223AAE23A84E031729671B5448BFF0E1FD`;
- all 16 embedded file byte counts and hashes, including CURRENT_PHASE `E8709A90E3EF44050459BCEFC1D7EB7962ACF914FCF4711B7FFFBE0A4E046D70`, launcher `F67E62445CC6642B4BB6D75F30832FC26D560D3E71F29CA77AECB35A6C8AA355`, and controller `D0180FBB6A7821661F0A6F03795C07EEFBFF21657C84791832912F8CD739022F`;
- accepted correction `221408989975315fcefbd1dd322815fe2e97340b` is an ancestor and no production, configuration, or lock file changed after it;
- the exact non-mutable implementation surface is 327 files and 7,216,646 bytes at SHA-256 `2C89B1D953EBF0A9DDBCB983A65FEE4136C6B504D28670A4339CEB9A3E8312EC`;
- the runtime closure statically binds 967 entries and SHA-256 `D39B2B260BAD10750C52860F088182401E8910FA1E8856DC1FD30E25A4F9343E`;
- all authority/review inheritance is false, predecessor identities are explicit, and the `postincident-01` namespaces are distinct; and
- the canonical review, user-authorization, runtime-authority, proposed attempt-ledger, and diagnostic namespaces were absent.

Static code inspection found the accepted correction's direct `fetch()` refusal, exact ledger-identity checks, durable adapter and egress reservations before the sole `super().request`, captured-ledger disposition, and runtime-permit revalidation intact. No new production-code finding was raised.

## Evidence and authority boundary

The independent reviewer executed no code or tests, edited no files, used no network, read no raw/private data, and did not access `M:`. The review created no source contact or research evidence.

The canonical `docs/manifests/ir_r1_independent_review.json` remains absent. Its schema can represent only `APPROVE` with `complete_gate=PASS`, `fixture_rehearsal=PASS`, and zero findings, so creating it for this rejection would be false and invalid.

The rejected canonical freeze was withdrawn from the working tree after review. Its exact bytes remain preserved immutably in candidate commit `8f4e892584f47f569c99388f04dbe5b2c94eb230`. It must not be restored, authorized, or executed.

No retry, replacement freeze, operating-system security change, network/source contact, live retrieval, authority record, attempt ledger, raw/private or `M:` access, dependency change, migration, later checkpoint, brokerage action, recommendation, order, or trade is authorized by this outcome. A further attempt requires a new user decision addressing the mandatory safe-rehearsal boundary.
