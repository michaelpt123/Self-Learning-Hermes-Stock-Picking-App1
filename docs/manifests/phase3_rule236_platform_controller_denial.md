# MRIE Rule 236 Platform Controller Denial Outcome

**Disposition:** `CLOSED / AUTHORITY_CONSUMED / PROBE_SELECTED_RUNTIME /
PLAN_PUBLISHED / CONTROLLER_PLATFORM_DENIED / CONTROLLER_NOT_STARTED /
NO_REHEARSAL / NO_PROTECTED_DATA_CONTACT / NO_NETWORK_CONTACT /
NO_RETRY_OR_REUSE`

## Bound action

- Rule: `236`
- ActionId: `03e86000499258a0bf69812d57aab946`
- reproduction ID: `rule236-silver-03e86000499258a0`
- canonical authority:
  `docs/PHASE_3_RULE236_ONE_RUN_REPRODUCTION_AUTHORITY.md`, 17,677 bytes /
  SHA-256
  `03BB31DFA902A1334984373ADAECA2ACA03AC5D423F2B9F25888F07DF33034D1`
- direct acceptance: the user replied `yes` to the sole exact Rule 236 decision
- accepted and consumed at: `2026-11-25T18:50:25.933Z`

## Retained exact material

1. Consumption record:
   `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.consumed.json`,
   311 bytes / SHA-256
   `92A7A245D97C6E52F7998E1928EBA9D1D13F4E3F014ADD474D4DC90E09381BEF`.
2. Runtime-probe result:
   `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.runtime-probe.json`,
   3,014 bytes / SHA-256
   `1A151D42EA82DB70CF5126851E67346CBCFC81FD42AFBFAACFD0A2151E04983B`.
3. Resolved controller plan:
   `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.plan.json`,
   3,329 bytes / SHA-256
   `367BECB7C4AA78E009D7855D74ED59E5E3A4A499378D8A19A53864D30BA58AA8`.

The fixed probe ran once and selected the first ordered runtime:
`C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`,
104,952 bytes / SHA-256
`4D6F5F81A4BCA11191C4C7C6B43632694D0A4CE74E068619D8FDC161D469859A`.
It did not launch the runtime. Candidates two through four were not probed after
selection. The plan bound that exact path, byte count, and SHA-256, the exact
consumption identity, the 7,200-second deadline, and the accepted 12-hour
window.

## Platform denial

Root requested the sole accepted controller dispatch using the selected
absolute runtime with `-I -S`, the frozen successor, the exact ActionId, and the
exact plan SHA-256. The Codex application rejected the action before command
execution. Its stated reason was that the requested direct Python launch would
be wrapped in an unapproved `pwsh -Command` process while enabling later
protected-data access and public PyPI intake, so the available transport
exceeded the frozen launch contract.

The platform indicated that explicit approval might ordinarily permit a later
attempt after disclosure. Rule 236 section 8 is stricter: any platform denial
after consumption closes the action, and no automatic or manual retry,
workaround, alternate transport, second controller, fallback, repair, or reuse
is permitted. No approval or retry was requested.

At the root-controlled readback on `2026-11-25T18:55:28.433Z`:

- all three retained objects above matched their exact identities;
- the Rule 236 terminal was absent;
- the Rule 236 scratch root was absent;
- the controller process had not started according to the platform rejection,
  corroborated by the absent scratch root;
- synthetic rehearsal had not started;
- protected raw, accepted silver, and the live output path had not been
  contacted by the controller;
- public PyPI had not been contacted; and
- no canonical `.venv`, canonical `data/gold`, gold artifact, accepted
  analytical report, private account, credential, brokerage resource, other
  project, excluded shortcut, or Phase 4 resource was contacted by the
  controller.

The retained objects must not be deleted, overwritten, repaired, or supplied
to another action. Rule 236 is permanently `CLOSED / FAILED /
AUTHORITY_CONSUMED / NO_RETRY_OR_REUSE`. Phase 3 remains incomplete. This
outcome grants no replacement action and no Phase 4 authority.
