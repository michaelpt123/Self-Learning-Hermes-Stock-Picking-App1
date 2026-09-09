# IR-R1 Post-Incident Offline Containment Correction Outcome

**Recorded:** September 9, 2026 at `11:17 EDT`

**Disposition:** `OFFLINE_CORRECTION_COMMITTED / INDEPENDENTLY_APPROVED / ZERO_P1 / ZERO_P2 / ZERO_P3 / NOT_ACCEPTED / NO_ACTIVE_LIVE_CANDIDATE / AWAITING_FRESH_USER_DECISION`

**Incident-preservation commit:** `cd06d1c23a50a028bd972ebeac54ccb331379429`

**Correction commit:** `221408989975315fcefbd1dd322815fe2e97340b`

**Correction Git tree:** `f2cc07ee27ebae5aec4f8cda7d38cb046a1f6ff5`

## Scope

This record closes only the offline technical containment work required after
the unauthorized native-curl test contact in
[`ir_r1_ungoverned_test_contact_incident_20260909.md`](ir_r1_ungoverned_test_contact_incident_20260909.md).
It does not accept a new IR-I1 implementation, create an IR-R1 freeze or
candidate, authorize source contact, or authorize live retrieval.

## Correction

Correction commit `221408989975315fcefbd1dd322815fe2e97340b` has the incident
commit as its sole parent and changes exactly seven tracked regular files:

| Path | Git blob identity |
| --- | --- |
| `docs/sources/IR_R1_RUNTIME_TRUST_BOUNDARY.md` | `44e9aa18b8533443c1e43cedaa9f8cb974e046ec` |
| `scripts/ir_r1_run.py` | `127c97e593326dd9a1426e42c2cda79577a4fc47` |
| `src/mrie/sources/incremental_run.py` | `ef9d41d0685dd97f46e765e51259cf95a694e0fa` |
| `src/mrie/sources/yfinance_live.py` | `a36230751cd1f909e3a63fa6d93da182dea9a6e3` |
| `tests/test_incremental_run.py` | `6b103d997447485309c9ca22b84c1520565893bd` |
| `tests/test_ir_r1_launcher.py` | `a3bf63c2318514af17ff363dccb34d06a1de7306` |
| `tests/test_yfinance_live.py` | `028a2b274aabeaad25428769a2f8ad084bf9702f` |

There were 7,828 insertions and 469 deletions, with no added, deleted, renamed,
or mode-changed path in this commit. No changed path is under raw, private, or
`M:` storage.

The correction:

1. makes `YFinanceLiveClient.fetch()` an unconditional pre-ticker refusal with
   return type `Never`;
2. requires an exact `ImmutableAttemptLedger` for any native-curl request;
3. requires a bound durable adapter reservation, captures the exact ledger and
   reservation together, and completes `reserve_egress()` before the sole
   underlying transport call;
4. records the post-contact disposition through that captured ledger and fails
   on ledger rebinding;
5. adds regression proof that an unledgered client/session reaches neither
   ticker construction nor `CurlSession.request`;
6. migrates synthetic transport tests to real temporary attempt ledgers and
   reservations; and
7. finalizes the separate pre-incident runtime-closure correction as a one-use
   exact 967-entry closure that is revalidated before authority, settings,
   permit issuance, and every governed fetch.

The runtime document now states explicitly that a Python socket audit hook is
not an operating-system egress barrier for native curl.

## Offline verification

- Before the final two-line formatter-only change, the complete synthetic
  `tests/test_yfinance_live.py` suite passed: 123 tests, with one existing
  yfinance deprecation warning and no failure. Its transport-capable paths were
  statically reconciled as synthetic/mocked or pre-transport refusals.
- On exact correction commit `221408989975315fcefbd1dd322815fe2e97340b`, the
  two explicitly no-contact regressions passed in 53.36 seconds:
  `test_unledgered_client_and_session_refuse_before_native_transport` and
  `test_real_native_pseudo_values_pass_isolated_transport_import_guard`. The
  first monkeypatches both transport and ticker and proves neither runs; the
  second statically rejects any `.fetch(` or `.fetch_governed(` call in its
  isolated proof and only constructs and closes the client.
- On the exact commit, Ruff checks passed on all six changed Python/test files,
  Ruff formatting reported all six files formatted, and strict mypy reported no
  issue in the three changed production/launcher files.
- The source tree contained zero generated `*.pyc` files before the correction
  commit. HEAD and the worktree were clean for exact independent review.

A second complete yfinance-suite rerun from the root agent was not performed
after the safety reviewer declined an unsandboxed transport-capable test file in
the absence of an operating-system network barrier. No workaround was attempted.
The exact-commit verification was deliberately limited to the two tests whose
source guarantees no native transport call, plus static, formatting, and type
checks.

## Independent review

A fresh independent read-only review reconciled the exact correction commit
against its sole parent, all seven paths and blob identities, the clean HEAD and
worktree, the no-ledger request call graph, ledger/reservation ordering,
disposition handling, and the runtime-closure finalization and revalidation
sequence. The reviewer found no fail-open route under the committed exact-code,
stable-runtime, no-unrestricted-concurrent-in-process-attacker threat boundary.

Verdict: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

The reviewer executed no code or test, changed no file, and accessed no network,
raw/private data, or `M:`.

## Residual boundary

The reviewed controls govern MRIE's exact approved call graph; they are not an
operating-system firewall. Arbitrary unreviewed in-process code could call a
native transport directly outside the governed wrapper. That actor is outside
the committed threat model. If process-wide egress confinement becomes a
requirement, it needs a separately designed external firewall or broker-process
boundary rather than another Python identity check.

## Governance effect and next decision

The historical IR-I1 acceptance record remains intact. The post-acceptance P1
is corrected and independently approved in a later commit, but that correction
has not been explicitly accepted as the new governed baseline. It is therefore
`CORRECTION_APPROVED / NOT_ACCEPTED / NOT_ELIGIBLE_FOR_LIVE_PROMOTION`.

IR-R1 remains `INCIDENT_CONTAINMENT / OFFLINE_REASSESSMENT_ONLY /
NO_ACTIVE_CANDIDATE`. No freeze, review-gate JSON, user-authorization JSON,
runtime-authority JSON, attempt ledger, second vintage, or admitted research
evidence was created by this correction.

The safest next decision is for the user either to keep IR-R1 paused or to
explicitly accept this exact offline correction and authorize preparation plus
independent review of a completely new non-authorizing freeze. Even that latter
decision would not authorize Yahoo contact or live execution; any future live
action would still require a separate exact post-review authorization.
