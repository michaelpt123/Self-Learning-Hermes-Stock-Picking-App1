# IR-S1 Candidate 79 Dispatcher Independent-Review Rejection

**Review date:** October 18, 2026 (America/New_York)
**Disposition:** `REJECT / FOUR_P1 / THREE_P2 / ZERO_P3`
**Candidate type:** dispatcher-only static freeze; inherited payload unchanged and
unexecuted

## Reviewed identity

- commit: `14939ea286e6a20c3ca021a647b7991551c0ebc3`;
- parent: `9d03981d7c8c10eeb59685b7eff6351031044f10`;
- tree: `9801fce0d17c5883311012a540a4935cf3254ca5`;
- branch: `main`;
- exact five-path commit scope:
  - modified `docs/CURRENT_PHASE.md`;
  - modified `docs/PROJECT_MEMORY.md`;
  - added
    `docs/manifests/ir_s1_candidate_79_execution_dispatcher_static_freeze.md`;
  - appended only to `docs/timeline/PROJECT_TIMELINE.md`; and
  - added `scripts/invoke_ir_s1_candidate_execution_dispatcher.ps1`.

The dispatcher is exactly 31,042 bytes at SHA-256
`0AB4D95B8CCBC70D319E72F4404061EE4AF2FD1070005FE17239511A26F94565`
and Git blob `5306f079bf613caad7f56e33a1fe72c5b547b52e`. The unchanged
nine-file Candidate 78 payload manifest is exactly 1,176 bytes at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.
The 342-byte dispatcher/payload composite hashes to
`E4BC7E991F8187B5DFF1C383D48FB558A9FD994B6DF61940F25B68AB0373DDAD`.

## P1 findings

1. **Directory-chain rejection is not fail-closed.** The dispatcher records
   `DIRECT_DIRECTORY_CHAIN_REJECTED`, but rehearsal can still read the fixture
   and the common epilogue can still inspect and create evidence. A rejected or
   raced junction/reparse chain can therefore cause an outside-root read or
   write after the guard reports rejection.
2. **Exact identities are vulnerable to check/use drift.** Git state and the
   nine candidate files are checked and their handles closed before the
   pathname-based child launch. The gate or payload bytes can change between
   approval and child open while evidence retains the earlier identity.
3. **Create-once evidence is not an atomic one-shot execution reservation.**
   Evidence-path absence is checked before launch, but `FileMode.CreateNew`
   occurs only after the child returns. Concurrent invocations can both launch;
   a crash can leave no reservation; and a late collision can omit one
   execution record after both executions already occurred.
4. **Termination covers only the direct child.** Timeout or output-limit
   handling calls `Process.Kill()` only on the direct child. Descendants can
   survive, continue acting, or retain redirected handles, so the dispatcher
   does not contain the complete candidate process tree.

## P2 findings

1. Security-critical Git identity checks resolve `git` through inherited
   command/PATH lookup without binding or recording the executable identity.
2. The stated resource/deadline bounds cover the child capture interval but not
   the complete dispatch, including Git calls, file reads, path checks, JSON
   construction, and evidence publication.
3. `AUTHORIZED_EXECUTION` leaves payload mutation, network contact, elevation,
   and host-security mutation fields at `false` even though it does not observe
   or instrument the child's effects. Those negative claims are unsupported.

## Rehearsal evidence that remains valid

The rejection does not allege that the completed fixture rehearsal crossed a
boundary. The actual directory chain was direct and non-reparse. The exact
390-byte fixture at SHA-256
`2D17692B191E0B778E4568F0A14979E4F8214AE4317C4442C62380A7A399BF24`
ran once. Its child deliberately exited 23 after 264 milliseconds with exact
156-byte stdout SHA-256
`CD0192D27586391E65486795692772F638FC03182D7D1EB1E73DD714D3C46B54`
and exact 43-byte stderr SHA-256
`2A7D1EF140A85FB6DDCA8308C1ECB0BCE6E42251EF0461B7BB0294B7AC0C0940`.
The exact 3,167-byte evidence has SHA-256
`459EAA99F74D06AC4498071D0B8DA083DA0F4DB48F8F0B4E5C0FF38826FD709D`.
There was no timeout, cap event, kill, capture error, Candidate payload
execution or mutation, outside-root candidate target, network contact,
elevation, host-security mutation, or Tier 1 activity.

The append-only timeline prefix through Candidate 79 remains exactly 824,161
bytes at SHA-256
`F3A68CCADB4AE1554BD013E2517684C1E3855C0BCA42B8A24730847E3A53FC97`.

## Terminal disposition

Candidate 79 is permanently:

`REJECTED / FOUR_P1 / THREE_P2 / ZERO_P3 /
SAME_ENTRY_REHEARSAL_VALID / CANDIDATE_PAYLOAD_UNEXECUTED / NOT_ACCEPTED /
NOT_EXECUTABLE / RETIRED / NO_TIER_1_AUTHORITY`

It must not be accepted, executed, repaired in place, retried, or used as an
authorization surface. The governance-only Phase 3 closure candidate proposes
that no Candidate 80 be created; that disposition remains subject to fresh
independent review and a later exact user acceptance decision.
