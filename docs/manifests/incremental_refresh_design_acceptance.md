# IR-D1 v1.4 Acceptance and IR-I1 Activation

**Design checkpoint:** `IR-D1`
**Accepted version:** v1.4
**Accepted candidate commit:** `5d2252f4e6bfe5b84bece5adacf66037b34b914a`
**Accepted design bytes:** 25,081
**Accepted design SHA-256:** `9F6A130CFBC84DED15678A03A8896C1BFF87B0B394E655DA1EC696FD773244D7`
**Independent review:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Acceptance date:** September 6, 2026
**Disposition:** `COMPLETE / ACCEPTED / CLOSED`
**Activated checkpoint:** `IR-I1 / OFFLINE_IMPLEMENTATION_ACTIVE`

## Independent approval

A fresh independent reviewer verified the exact clean candidate commit, byte count, and SHA-256 and reconciled IR-D1 v1.4 against `docs/OPERATING_MODEL.md`, the existing project-controlled Yahoo HTTP egress hook, and every finding from rejected v1.1, v1.2, and v1.3. The review returned `APPROVE` with no P1, P2, or P3 findings.

The reviewer confirmed that the design:

- isolates historical revisions to the original 400-session common window and keeps new sessions in a separate extension stream;
- preserves snapshot-scoped precedence because Yahoo supplies no trustworthy correction ordering;
- defines exact-decimal comparison evidence, nullable side-specific lineage, deterministic identities, and the user's strict-below-1% changed-record rule with structural override;
- preserves the original baseline policy while defining a separate comparison contract;
- requires child-aware publication and versioned raw-inventory reconciliation;
- freezes exactly 19 logical requests, at most three adapter attempts per symbol, at most 57 adapter attempts total, and at most 57 actual HTTP egresses;
- counts outer adapter attempts without consuming Tier 1 authority and consumes authority only when the project-controlled hook invokes the underlying HTTP transport; and
- requires durable no-contact, contacted, and conservative contact-possible evidence while refusing uncounted egress.

## User acceptance and activation

Before the review, the user explicitly authorized the fresh independent review and stated that, if it passed, the assistant had authority to continue into the next step or phase and complete the project-local work needed to keep building MRIE. The exact design passed. This conditional authorization is therefore satisfied and records acceptance of IR-D1 v1.4 and activation of `IR-I1`.

`IR-I1` authorizes project-local, offline implementation, synthetic fixtures, dry/rehearsal paths, documentation, and tests for the accepted design. It may modify source, tests, configuration, and governance records under the authorized MRIE root and may run project-local quality, security, and synthetic test gates. It may read the accepted project-local policy, manifests, code, and synthetic fixtures needed for implementation.

## Continuing boundary

`IR-I1` authorizes no Yahoo or other network request, no live second vintage, no access to `data/raw/yahoo` or `data/private`, no use of the live raw destination by a fixture, no `M:` access, no dependency installation or change, no Checkpoint 3C, no `IR-A1`, no Phase 6 or later feature, no scheduling, no host/storage/security mutation, no migration or cutover, no brokerage connection, and no recommendation, order, or trade.

The future live `IR-R1` action remains a separate Tier 1 decision. It requires a clean committed `IR-I1` candidate, the complete gate, a fixture rehearsal, fresh independent review, an exact cutoff and command freeze, and fresh explicit user authorization before any actual egress.
