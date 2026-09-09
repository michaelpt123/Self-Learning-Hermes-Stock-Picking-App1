# MRIE IR-R1 Post-Incident Offline Correction Acceptance Record

**Acceptance date:** September 9, 2026

**Accepted correction commit:** `221408989975315fcefbd1dd322815fe2e97340b`

**Accepted correction tree:** `f2cc07ee27ebae5aec4f8cda7d38cb046a1f6ff5`

**Incident-preservation parent:** `cd06d1c23a50a028bd972ebeac54ccb331379429`

**Independent-approval evidence commit:** `ea0e01be7db71970ea00cd06d985798bedd4eaf1`

**Independent review:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

**Status:** `CORRECTION_ACCEPTED / OFFLINE_BASELINE_ONLY`

## Acceptance decision

On September 9, 2026, the user explicitly accepted correction commit `221408989975315fcefbd1dd322815fe2e97340b` and authorized only offline preparation and independent review of a completely new IR-R1 freeze.

The acceptance closes the discovered no-ledger live-safety defect for the accepted offline implementation baseline. It does not rewrite the historical IR-I1 acceptance record, excuse or convert the September 9 unauthorized test contact, accept either rejected replacement candidate, or admit any new research evidence.

## Accepted correction

The accepted correction:

- makes direct `YFinanceLiveClient.fetch()` unconditionally refuse before ticker construction;
- requires the exact immutable attempt ledger and durable adapter and egress reservations before the sole native transport call;
- records transport disposition through the captured exact ledger and fails closed on ledger rebinding; and
- completes the launcher's one-use 967-entry runtime-closure hardening.

Exact-commit verification and the fresh independent review are preserved in [`ir_r1_post_incident_offline_correction_outcome.md`](ir_r1_post_incident_offline_correction_outcome.md). The residual boundary remains explicit: the correction governs the approved call graph and runtime closure; it is not an operating-system firewall against arbitrary native calls by unreviewed in-process code.

## Authority created by this acceptance

This acceptance authorizes only project-local, offline work needed to:

1. prepare completely new non-authorizing freeze bytes from the accepted correction and current governance state;
2. verify those proposed bytes without transport or source contact;
3. commit the exact proposed freeze and its offline evidence; and
4. submit that exact committed candidate to a fresh independent reviewer and record the review outcome.

The new proposal may not inherit the identity, review, authorization, or execution authority of the retired `d96a427758a5f847d2b1ca1810d2e7779116d98b` scope, rejected commit `15639de53ca75ddd7b623fe72fb66e7754901f7b`, or invalidated uncommitted draft at SHA-256 `EAC7354BDB4785149AB716CB189121D25BDD401BB034FF0C00B051DFA06C8D4C`.

## Authority not created

This record is not a review gate, user-authorization JSON, runtime-authority JSON, source permit, or live-execution authority. It authorizes no HTTP egress, Yahoo or other source contact, transport-method probe, live retrieval, second vintage, live raw/private namespace access, `M:` access, dependency change, host/storage/security action, deletion, migration, IR-A1, Checkpoint 3C, Phase 6+, scheduling, brokerage connectivity, recommendation, order, or trade.

Even if the completely new freeze is independently approved, IR-R1 remains `UNAUTHORIZED_FOR_EGRESS / NOT_ARMED / NOT_EXECUTED / AUTHORITY_NOT_CONSUMED` until the user gives a later fresh authorization that names the exact approved implementation commit and execution-scope SHA-256.
