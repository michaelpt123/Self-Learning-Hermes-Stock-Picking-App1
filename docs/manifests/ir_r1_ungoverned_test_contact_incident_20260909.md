# IR-R1 Ungoverned Test-Contact Incident — September 9, 2026

**Record type:** Tier 1 incident outcome

**Disposition:** `UNAUTHORIZED_SOURCE_CONTACT / CONTACTED / ONE_UNGOVERNED_TEST_PROBE / NO_APPLICABLE_AUTHORITY / NO_ATTEMPT_LEDGER / NO_RUNTIME_AUTHORITY / NO_MRIE_RAW_PUBLICATION / RESPONSE_NOT_RETAINED / NOT_A_VINTAGE / NOT_ADMITTED_AS_RESEARCH_EVIDENCE / NO_RETRY`

**Occurrence time:** approximately `2026-09-09 09:56 EDT`; an exact transport timestamp was not persisted

**Recorded:** September 9, 2026

## What happened

During offline verification of an uncommitted IR-R1 launcher correction, the test
`test_real_native_pseudo_values_pass_isolated_transport_import_guard` was
temporarily extended to call `YFinanceLiveClient.fetch()` for `SPY` with a
requested start date of `2026-09-01` and end date of `2026-09-02`. The test
installed a Python `sys.addaudithook` callback that raised on Python `socket*`
events and incorrectly treated that hook as a no-network barrier.

After the host restart, the normal Windows sandbox could not launch project
processes (`CreateProcessAsUserW` access denied), so the project-local test ran
through an approved unsandboxed shell. That shell supplied no operating-system
network barrier; the test's Python audit hook was therefore the only assumed
containment and was insufficient.

The live adapter is implemented through `curl_cffi`, whose native curl transport
does not rely on Python's socket API and is not reliably stopped by a Python
socket audit hook. The call returned a `PendingYFinanceHistory` object instead
of the expected local refusal. The project source sets `response_returned =
True` only after the native session request returns and captures the response
before a pending result can be returned. The event is therefore conservatively
and accurately classified `CONTACTED`, not `CONTACT_POSSIBLE`.

This was an unauthorized external contact. The active authority covered only
offline freeze preparation, verification, and independent review. The retired
authorization for implementation `d96a427758a5f847d2b1ca1810d2e7779116d98b`
and execution scope
`24F787B59A780990650E57B800B1356188183B7445E3E8CB1B4B2D79832617F9`
did not apply to this uncommitted test code. No replacement user-authorization
or runtime-authority record existed.

## Bounded effects

- One direct, unledgered client-fetch invocation was made for `SPY`. At least
  one Yahoo response returned. The requested end date was end-exclusive. Exact
  native transfer count, HTTP status, and
  response-body identity were not persisted and are not claimed.
- The response was held only in the isolated child process. Its content was not
  intentionally inspected, printed, analyzed, or persisted, and the process
  exited after the failed assertion.
- The client was constructed with `attempt_ledger=None`, so no adapter-attempt
  reservation, egress reservation, disposition, summary, or other attempt
  ledger was created.
- The direct client test had no raw destination or inventory publisher. It did
  not write a Yahoo payload, source manifest, raw snapshot, inventory, user
  authorization, runtime authority, or governed-run outcome.
- No `data/private` or `M:` access, storage or security mutation, dependency
  change, migration, brokerage action, recommendation, order, or trade occurred.
- The test child is closed. No retry or further source contact is permitted by
  this record.

The statements about absent MRIE publication follow from the invoked direct
client code path, which had neither an attempt ledger nor a storage destination;
they do not rely on reading protected or historical raw content after the
incident.

## Authority and checkpoint effect

The retired exact authorization remains `UNCONSUMED_AND_RETIRED` on its own
terms because neither of its governed launcher attempts contacted Yahoo and
this different, unbound test invocation cannot consume or inherit it. The
incident itself had no valid authority to consume. It must not be relabeled as
an authorized IR-R1 retrieval.

The incident also demonstrates a live-safety P1 in the accepted IR-I1
implementation. IR-D1 requires every enabled HTTP path to reserve and account
for egress through the governed hook and requires fixture proof that no enabled
network path can bypass that hook or either ceiling. The accepted
`YFinanceLiveClient.fetch()` path instead allowed native transport whenever the
client was constructed without an attempt ledger. Historical IR-I1 acceptance
is preserved rather than rewritten, but the implementation is
`POST_ACCEPTANCE_DEFECT_DISCOVERED / NOT_ELIGIBLE_FOR_LIVE_PROMOTION` until the
path is corrected offline and the correction receives fresh independent review.

The 18,070-byte uncommitted draft freeze then present at
`docs/manifests/ir_r1_live_retrieval_freeze.json` had SHA-256
`EAC7354BDB4785149AB716CB189121D25BDD401BB034FF0C00B051DFA06C8D4C`.
It was non-authorizing, had not received independent approval, did not bind the
subsequent launcher bytes, and is invalidated by this incident. It and the
current correction are not an IR-R1 completion or replacement candidate. After
its byte identity was recorded above, the canonical draft path was withdrawn so
it cannot be mistaken for an active freeze.

IR-R1 is paused at `INCIDENT_CONTAINMENT / OFFLINE_REASSESSMENT_ONLY`. No live
retrieval, source contact, freeze review, user/runtime authority creation,
second-vintage publication, or IR-A1 work may proceed until the incident is
preserved, the unsafe test assumption is corrected, an independent offline
review is completed, and the user makes a fresh post-incident decision.

## Corrective actions

1. The temporary fetch invocation was removed immediately; the retained test
   constructs and closes the client without calling a transport method.
2. No fetch or network test will be repeated during containment.
3. Python socket audit hooks are explicitly documented as observation or
   defense-in-depth only; they are not a network-isolation boundary for native
   curl or other native transports.
4. Any future no-contact proof must use a transport that is synthetic by
   construction or a separately reviewed operating-system-level egress barrier.
   A real native transport method must never be invoked under an offline-only
   checkpoint.
5. Any future live attempt must begin from a new exact implementation and scope,
   fresh independent review, and fresh explicit user authority. No earlier
   authorization transfers.

## Claim boundary

`VERIFIED`: the temporary test source was removed; the child process exited;
the direct code path had no ledger or persistence destination; and the return
path demonstrates that a response returned.

`NOT_VERIFIED`: exact HTTP status, response bytes, exact native transfer count,
and exact transport timestamp. These are deliberately not reconstructed by a
second contact or by inspecting external host/network history.

## Subsequent offline containment correction

Commit `221408989975315fcefbd1dd322815fe2e97340b` closes the unledgered
native-transport path and completes the related runtime-closure hardening.
Fresh exact-commit independent review returned
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. The correction remains not accepted
and creates no live candidate or authority. Its exact verification and residual
boundary are recorded in
[`ir_r1_post_incident_offline_correction_outcome.md`](ir_r1_post_incident_offline_correction_outcome.md).
