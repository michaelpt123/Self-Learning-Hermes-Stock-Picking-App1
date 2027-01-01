# MRIE Phase 3 Fresh One-Run Silver Reproduction Authority — Rule 236

Status: `PREPARED / PENDING_FRESH_INDEPENDENT_REVIEW /
PENDING_ROOT_FINAL_READBACK / PENDING_DIRECT_USER_ACCEPTANCE / NOT_EFFECTIVE`

## 1. Purpose and controlling relationship

Rule 234 remains the accepted Phase 3 completion authority. Rule 235 was
directly accepted, but its exact action is permanently closed because a
successful platform PowerShell shell dispatch occurred before its mandatory
precontact consumption record. Root later published and read back that record,
consuming Rule 235, but its embedded ordering claim is false and cannot support
the probe, controller, Rule 2 credit, or any retry.

The exact outcome is preserved at
`docs/manifests/phase3_rule235_preconsumption_ordering_failure.md`, 4,547 bytes /
SHA-256 `34D6D3A512CD936D8A9941B030C0369E634CA09666E693E4ED4B338F48FC64E4`.
The contaminated Rule 235 record remains immutable at 311 bytes / SHA-256
`C7DFDE369DF2ED1F81B3954C1F0C9F84342B829C6629706FAE4E93970A5F3EFB`.
Neither object is an input to Rule 236.

Rule 236 is a fresh, disjoint, nonprecedential replacement attempt. It changes
no substantive Phase 3 completion criterion, accepts no implementation result,
does not accept Phase 3, and grants no Phase 4 authority. The user's
`ok please continue` authorizes preparation and review of this not-yet-frozen
candidate only. One new direct acceptance of the final exact snapshot remains
mandatory.

## 2. Exact fresh binding

- Rule: `236`
- ActionId: `03e86000499258a0bf69812d57aab946`
- attempt: `1`
- reproduction ID: `rule236-silver-03e86000499258a0`
- public mode: `AUTHORIZED_REHEARSAL_THEN_REPRODUCTION`
- identifier seed SHA-256:
  `03E86000499258A0BF69812D57AAB946D5AAD52B24F3F7BA2788927F45E29B97`
- successor: `scripts/phase3d_silver_reproduction_successor.py`, 129,384
  bytes / SHA-256
  `D1D897C3DF8F74D521BE13BFA44B3C2A53C88C7BAEFC0E764A23D924C83B1445`
- fixed-path probe: `scripts/phase3d_rule235_runtime_probe.ps1`, 29,017
  bytes / SHA-256
  `405D356A5CD9CAA2C11EB3F89F850A0100202979738EEDFFBF61F0A34D8641A4`
- focused test: `tests/test_phase3d_silver_reproduction_successor.py`,
  70,008 bytes / SHA-256
  `56B1FB023D1F53DDBDCC5385E0C804E062DA664D771B6D64CCFD21EEF20A386B`
- source manifest:
  `docs/manifests/phase3d_reproduction_source_manifest.v1.json`, 9,108
  bytes / SHA-256
  `EE9B0E4335109D3C96840E5AF5F602F1B80EC6BF6386F8276A1EBEA09794781E`
- source closure: 54 exact files / 3,153,268 bytes / canonical files-list
  SHA-256 `2293FEE66ABAAFCA1648A4DEA53C8EF9E4983094BE0BC7BDAD69E583C04F0AE4`
- dependency lock: `requirements.lock`, 133,394 bytes / SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`
- configuration: `config/base.yaml`, 1,345 bytes / SHA-256
  `AA20362D09DBB230008C10F8DD6C1BDD079093D03EB3CE41001A0B13095B227B`
- Phase 3 specification: `docs/PHASE_3_SPECIFICATION.md`, 18,560 bytes /
  SHA-256 `2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112`

The ActionId is the first 32 lowercase hexadecimal characters of SHA-256 over
the exact UTF-8 string
`MRIE|RULE236|replacement-for-2089fc297bb0c5cbce969827c9265a1c|preconsumption-shell-ordering-failure|2026-11-25`.
The reproduction suffix is the first 16 ActionId characters. This derivation is
traceability only and grants no authority.

## 3. Incorporated Rule 235 technical contract

Rule 236 incorporates the exact technical contract in
`docs/PHASE_3_RULE235_ONE_RUN_REPRODUCTION_AUTHORITY.md`, 14,881 bytes /
SHA-256 `7FC0D8192CD56E17CA19220A44A3D526591E10E42F5D31F8CB568C7EC6BACECC`,
except only for the explicit replacements in this document:

1. Rule number, ActionId, reproduction ID, and every action-derived path are
   replaced by the Rule 236 values.
2. Rule 235's acceptance, consumption, failure, expiry, retry, and status do not
   transfer.
3. Rule 236 uses the corrected preconsumption ordering in sections 5 and 6.
4. The final Rule 236 snapshot requires its own review, readback, presentation,
   and direct acceptance under section 11.

Everything else remains exact and mandatory, including the four ordered runtime
candidates and their 170-byte / SHA-256
`5A3535309FA59022F63582A10B2691870C0D00F10CD7BA4006B3E315D178D533`
representation; the accepted raw snapshot and accepted silver identities; the
45,729-record comparison target; the stable observation-row, silver-manifest,
quality-manifest, and run-manifest equivalence rules; accepted quality/run
physical-hash retention and cross-binding; the synthetic-rehearsal gate; the
7,200-second deadline; the 8,388,608-byte capture bound; the hash-locked public
PyPI intake; subprocess topology; terminal semantics; failure retention; and
hard exclusions.

The fresh action-derived paths are:

- consumption:
  `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.consumed.json`
- probe result:
  `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.runtime-probe.json`
- resolved plan:
  `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.plan.json`
- terminal:
  `reports/phase3d-reproduction-authorities/03e86000499258a0bf69812d57aab946.terminal.json`
- scratch:
  `build/phase3d-reproduction-successor/03e86000499258a0bf69812d57aab946`
- rehearsal output:
  `build/phase3d-reproduction-successor/03e86000499258a0bf69812d57aab946/rehearsal-project/data/silver/reproductions/rule236-silver-03e86000499258a0`
- live create-once output:
  `data/silver/reproductions/rule236-silver-03e86000499258a0`

The Rule 235 ActionId, reproduction ID, consumption record, report namespace,
scratch namespace, and intended output namespace are prohibited inputs and may
not be reused, repaired, deleted, or treated as fallback.

## 4. Frozen legacy-probe compatibility

The fixed probe is functionally action-generic: it accepts one 32-lowercase-hex
ActionId and the bound consumption SHA-256 and derives its consumption and
result paths from that ActionId. Rule 236 deliberately reuses its exact reviewed
bytes without modification.

The filename `phase3d_rule235_runtime_probe.ps1`, its Rule-235 header comment,
its diagnostic reference to the Rule 235 window, and result schema
`mrie.phase3d.rule235_runtime_probe.result.v1` are frozen legacy compatibility
identifiers only. This exact Rule 236 authority supersedes the probe comment's
old eligibility wording solely for ActionId
`03e86000499258a0bf69812d57aab946`. Those strings transfer no Rule 235
authority, evidence, ActionId, namespace, retry, or acceptance.

## 5. Corrected preconsumption ordering

All static verification, absence checks for eligible nonprotected paths, source-
closure reconciliation, candidate publication, independent review, reviewer
quiescence, and root final readback must finish **before** Rule 236 is presented
for direct acceptance. The protected raw snapshot, accepted silver snapshot,
and live output path must not be contacted merely to prove absence or identity.

After direct acceptance, the first tool/filesystem operation must be the single
root-controlled Add-File publication dispatch for the exact Rule 236 consumption
record. The timestamp may be sampled in memory inside that same dispatch
immediately before publication. Before that publication there may be no subagent
spawn, message, review, wait, shell, `shell_command`, PowerShell, Node REPL,
Python, Git, executable or process dispatch, file read, hash, stat, directory
query, candidate-path operation, network contact, protected-data contact, or
other tool call.

The publication transport remains a reduced-assurance Codex application
assumption. The destination must be proved absent before presentation; the
postacceptance patch must contain one Add File target and no other edit. Any
collision, ambiguous response, partial material, or publication uncertainty
closes Rule 236 without probe or retry. Material is retained.

After successful publication, root must read back and validate the exact
consumption bytes. Only then may root reverify the frozen project-local static
identities and source closure. That postconsumption revalidation may use only
project-local non-shell byte reads and must finish before the probe. Drift
closes the consumed action without outside-runtime candidate contact.

No delegated agent may perform any Rule 236 execution operation. Reviewers must
be terminal and quiescent before presentation and remain unused until after the
fresh consumption record has been published and root-read.

## 6. Exact consumption record and one-gate effect

After direct acceptance, root publishes create-once and reads back exactly:

```text
{"action_id":"03e86000499258a0bf69812d57aab946","automatic_retry":false,"consumed_at_utc":"<actual accepted-action UTC timestamp>","consumption_point":"BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT","mode":"AUTHORIZED_REHEARSAL_THEN_REPRODUCTION","schema":"mrie.phase3d.silver_reproduction_successor.launch_consumption.v1"}\n
```

The timestamp is the sole mechanically completed value. The file is UTF-8
without BOM, contains no CR, and ends in exactly one LF. Publication, flush,
close, reopen, exact byte-count/SHA-256 readback, and path binding consume Rule
236 before any shell or runtime-candidate operation.

One direct acceptance of the final exact Rule 236 snapshot both activates this
exception and authorizes its exact one-shot run through terminal readback. This
is a narrow one-action override of Operating Model Rule 8's normal separation
between candidate acceptance and execution. It prevents a postacceptance pause
from being inserted ahead of the mandatory first consumption operation. It does
not authorize another action or retry. An independently required application
or platform approval for either exact dispatch may still be requested after
consumption.

## 7. Exact postconsumption sequence

After the consumption publication and root readback:

1. Reverify the complete frozen Rule 236 snapshot, every static identity in
   section 2, the 54-file source closure, the preserved Rule 235 failure objects,
   and the absence of the Rule 236 probe/plan/terminal/scratch paths using only
   project-local non-shell reads. Do not contact protected raw/silver or the live
   output path.
2. Make exactly one platform dispatch of
   `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` with the separated
   argument vector `-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass
   -File`, the exact probe path, `-ActionId
   03e86000499258a0bf69812d57aab946`, and `-ConsumptionSha256` followed by the
   exact new consumption-record SHA-256.
3. Root-read only the exact new probe result. Any absence, refusal, nonzero
   result other than the accepted no-candidate terminal, invalid bytes, or
   uncertainty closes consumed without retry.
4. If and only if status is `RUNTIME_CANDIDATE_SELECTED`, publish and root-read
   the exact canonical successor plan within a window no longer than 12 hours.
   The plan uses schema
   `mrie.phase3d.silver_reproduction_successor.plan.v2`, authority
   `DIRECT_USER_MEANINGFUL_PHASE3_ONE_SHOT_AUTHORITY`, the exact Rule 236 IDs and
   paths, deadline 7,200, capture limit 8,388,608, filesystem assurance
   `USER_ACCEPTED_REDUCED_ASSURANCE_ONE_RUN`, the unchanged network and hard-
   exclusion objects, and the probe-returned runtime path/bytes/SHA-256. Plan
   `accepted_at_utc` equals the new consumption timestamp; expiry is later,
   no more than 12 hours after acceptance, and leaves at least 7,200 seconds at
   controller validation.
5. Retain the probe-result byte count/SHA-256 and prove exact equality among its
   selected runtime, the plan runtime, and the launch executable.
6. Make at most one platform controller dispatch using the exact selected
   absolute `python.exe`, `-I`, `-S`, the exact successor path,
   `--action-id 03e86000499258a0bf69812d57aab946`, and
   `--authority-plan-sha256` followed by the exact plan SHA-256.
7. The successor alone may manage the incorporated `venv`, locked-install,
   wheel-build, project-install, pip-check, and worker topology. All action,
   controller, and pip transport retries remain disabled. The synthetic
   rehearsal must pass before protected raw/silver contact.
8. Root-read the exact terminal and all successor evidence. A durable
   `PASS_CANDIDATE_PENDING_ROOT_READBACK` is not success until independent result
   reconciliation confirms the complete incorporated equivalence,
   immutability, cross-binding, command, and terminal contracts.

## 8. Failure, retention, and retry

There is one consumption publication attempt, one probe dispatch, and at most
one controller dispatch. Rule 236 permits no automatic or manual retry,
alternate runtime, changed candidate order, discovery, fallback index,
overwrite, repair, deletion cleanup, second controller, changed reproduction
ID, or reuse of its ActionId.

Platform denial, candidate absence, probe refusal, plan failure, launch failure,
timeout, package/network failure, capture failure, missing terminal, drift, or
any uncertainty closes Rule 236 consumed. Every partial, refusal, capture,
probe, plan, output, and terminal object is retained create-once. A later
attempt would require another exact governance decision and cannot be inferred
from Rule 234, Rule 235, or Rule 236.

## 9. Narrow exception and hard exclusions

Rule 236 admits only the incorporated Rule 235 outside-root and orchestration
surface for the fresh binding: the exact fixed PowerShell probe host and four
literal runtime candidates; one selected-runtime controller; the frozen
successor subprocess topology and unavoidable runtime closure; and hash-locked
public intake through `https://pypi.org/simple` with intended hosts `pypi.org`
and `files.pythonhosted.org`. It is the sole Rule 1/Rule 2 and Rule 234 package-
download exception for this ActionId.

All Rule 235 assurance disclosures remain unchanged. The platform wrapper,
host/runtime/network closures, DNS, TLS, proxy, redirect, and egress extent
remain unauthenticated and not independently contained.

Rule 236 never permits canonical `.venv` contact; canonical `data/gold` or gold-
artifact contact; accepted analytical-report contact; private accounts,
credentials, secrets, provider accounts/builds, live market data, brokerage,
orders, trades, other projects, destructive recovery, Git mutation, the literal
excluded shortcut, or Phase 4. The manifest-bound `src/mrie/gold/*` files are
source code, not gold artifacts. Existing raw and accepted silver remain read-
only and inaccessible until rehearsal `PASS`.

## 10. Phase 3 closure and expiry

After a successful terminal, Rule 234 autonomously performs deterministic
checks, exact result reconciliation, one fresh independent completion review,
compact in-root closure documentation, and root-controlled final readback. Only
after every unchanged substantive Phase 3 criterion passes may Phase 3 be
recorded `ACCEPTED / COMPLETE / CLOSED` under Rule 234.

Rule 236 expires at terminal readback. Rule 234 expires at Phase 3 final
readback. Codex then stops before any Phase 4 preparation or action. No Rule 236
authority, evidence, plan, runtime, dependency environment, or acceptance
transfers to Phase 4.

## 11. Candidate scope, review, and direct-acceptance gate

Preparation changes exactly six paths:

1. creates this canonical authority;
2. creates
   `docs/manifests/phase3_rule235_preconsumption_ordering_failure.md`;
3. adds one short permanent pointer to `AGENTS.md`;
4. adds one short Rule 1/Rule 2 exception to `docs/OPERATING_MODEL.md`;
5. appends one compact current-state block to `docs/CURRENT_PHASE.md`; and
6. appends one material milestone to
   `docs/timeline/PROJECT_TIMELINE.md`.

The two new files were absent before preparation. The four tracked preimages
are:

| Path | Preimage bytes | Preimage SHA-256 |
|---|---:|---|
| `AGENTS.md` | 748,741 | `135DE36C4C1A39C26F5D01B3688170901EC31B14BF14F1D90F9A5EB4DF2972C0` |
| `docs/OPERATING_MODEL.md` | 732,878 | `C77AE7FFA8033B40218BA157AD0696B5459FE52374A771F1C39226B3675DE0D1` |
| `docs/CURRENT_PHASE.md` | 2,080,009 | `46A8953325BBA8EC3CBD92D768AA61E99FA67209E7288FF5BF88B59DAACB1205` |
| `docs/timeline/PROJECT_TIMELINE.md` | 2,734,634 | `F3BA342BE7C133176C06587D3CA908700405FB79B58E0BFF320199BB3354C45D` |

The AGENTS, Operating Model, and Current Phase additions use unique Rule 236
start/end markers. Removing exactly each complete marker-bounded addition must
reconstruct its exact preimage. The timeline must retain its complete
2,734,634-byte preimage as an exact prefix, with the Rule 236 start marker at the
old EOF boundary. Every changed file must be strict UTF-8 without BOM, LF-only,
with exactly one final LF. Branch, HEAD, HEAD tree, index checksum/tree, and no-
Git-mutation predicates must remain exact; no fresh dirty-leaf count is claimed.

The final six-path snapshot and all incorporated identities require one fresh
independent review under Rule 234, terminal reviewer quiescence, and root final
readback. Any material correction receives another review; a mechanical review-
response correction may be root-verified under Rule 234.

Only after exact final identities are presented as the sole decision may the
user directly accept Rule 236. No magic phrase is required. Until then:

`RULE236_FRESH_ONE_RUN_REPRODUCTION_CANDIDATE /
RULE235_CLOSED_FAILED_AUTHORITY_CONSUMED /
FRESH_DISJOINT_ACTION_AND_REPRODUCTION_IDS /
FIRST_POSTACCEPTANCE_OPERATION_IS_CONSUMPTION_PUBLICATION /
ONE_GATE_ACCEPTANCE_AND_EXECUTION /
PENDING_FRESH_INDEPENDENT_REVIEW / PENDING_ROOT_FINAL_READBACK /
PENDING_DIRECT_USER_ACCEPTANCE / NOT_EFFECTIVE / NO_RULE236_AUTHORITY_CONSUMED`
