# MRIE Rule 235 Preconsumption Ordering Failure Outcome

**Disposition:** `CLOSED / AUTHORITY_CONSUMED / ORDERING_PREDICATE_FAILED /
NO_PROBE / NO_CONTROLLER / NO_RETRY_OR_REUSE`

## Bound action

- Rule: `235`
- ActionId: `2089fc297bb0c5cbce969827c9265a1c`
- reproduction ID: `rule235-silver-2089fc297bb0c5cb`
- canonical authority: `docs/PHASE_3_RULE235_ONE_RUN_REPRODUCTION_AUTHORITY.md`
  at 14,881 bytes / SHA-256
  `7FC0D8192CD56E17CA19220A44A3D526591E10E42F5D31F8CB568C7EC6BACECC`
- accepted scope: one precontact consumption publication, one fixed-path runtime
  probe, at most one selected-runtime controller, and the exact successor-managed
  subprocess topology

The user directly accepted the sole presented Rule 235 decision in the prior
MRIE task. That acceptance applied only to the exact action above.

## Failure chronology

Before the Rule 235 consumption record existed, a delegated static-audit task
made two PowerShell shell-tool calls. The first failed before process creation
with `CreateProcessAsUserW` error 5. The second used an application-level
escalation and completed successfully. Its shell host identity was not emitted
by the successful result and remains
`UNATTESTED_DEFAULT_POWERSHELL_WRAPPER`; the preceding failed dispatch reported
the prospective wrapper path as
`C:\Users\Michael\AppData\Local\Microsoft\WindowsApps\pwsh.exe`.

The successful shell ran only `Get-Item` and `Get-FileHash` against these twelve
named in-root files:

1. `AGENTS.md`
2. `docs/PROJECT_MEMORY.md`
3. `docs/CURRENT_PHASE.md`
4. `docs/OPERATING_MODEL.md`
5. `docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md`
6. `docs/PHASE_3_RULE235_ONE_RUN_REPRODUCTION_AUTHORITY.md`
7. `docs/manifests/phase3_closure_candidate_rejection.md`
8. `docs/manifests/phase3d_reproduction_source_manifest.v1.json`
9. `docs/timeline/PROJECT_TIMELINE.md`
10. `scripts/phase3d_silver_reproduction_successor.py`
11. `scripts/phase3d_rule235_runtime_probe.ps1`
12. `tests/test_phase3d_silver_reproduction_successor.py`

It returned exit code 0 and a length/SHA-256 table. It made no filesystem write,
runtime-candidate query, protected-data read, network contact, probe dispatch,
or controller dispatch. Nevertheless, it was a successful platform shell
dispatch before consumption. Rule 235 section 6 required the consumption record
to be published and root-read **before any shell**. That ordering predicate is
therefore historically false and cannot be repaired.

Before the delegated task disclosed that successful shell, root published and
root-read:

`reports/phase3d-reproduction-authorities/2089fc297bb0c5cbce969827c9265a1c.consumed.json`

The record is 311 bytes / SHA-256
`C7DFDE369DF2ED1F81B3954C1F0C9F84342B829C6629706FAE4E93970A5F3EFB`.
It carries `consumed_at_utc=2026-11-25T11:48:40.446Z` and the literal
`consumption_point=BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT`. Publication
and readback consumed the exact Rule 235 authority, but the embedded consumption-
point value is invalid as ordering evidence because the successful shell preceded
publication.

At the final root-controlled failure-state readback on
`2026-11-25T11:50:36.694Z`:

- the 311-byte consumption record still matched its exact SHA-256;
- the Rule 235 runtime-probe result was absent;
- the Rule 235 resolved plan was absent;
- the Rule 235 terminal was absent; and
- the Rule 235 action scratch root was absent.

No Rule 235 runtime candidate, protected raw input, accepted silver input, live
reproduction destination, PyPI endpoint, canonical `.venv`, canonical
`data/gold`, gold artifact, analytical report content, private account,
credential, brokerage resource, other project, excluded shortcut, or Phase 4
resource was contacted by the Rule 235 probe or controller because neither was
dispatched.

## Controlling consequence

The consumption record is immutable retained failure material. It must not be
deleted, overwritten, repaired, relabeled as valid ordering evidence, supplied
to another action, or used for Rule 2 credit. Rule 235 is permanently
`CLOSED / FAILED / AUTHORITY_CONSUMED / NO_RETRY_OR_REUSE`. Its ActionId,
reproduction ID, report namespace, scratch namespace, and intended output
namespace cannot transfer to a successor.

Phase 3 remains incomplete. This outcome grants no replacement probe,
controller, package intake, protected-data access, Phase 3 acceptance, or Phase
4 authority. Any replacement requires a fresh exact authority, fresh disjoint
identifiers and paths, fresh review and root readback, and one new direct user
acceptance.
