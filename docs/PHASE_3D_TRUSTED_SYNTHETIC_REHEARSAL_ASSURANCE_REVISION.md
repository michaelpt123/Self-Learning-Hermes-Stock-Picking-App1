# Phase 3D Trusted Synthetic Rehearsal Assurance Revision — Design Only

## Status

This document is the Rule 78 design candidate. Its lifecycle is:

`TRUSTED_SYNTHETIC_REHEARSAL_ASSURANCE_REVISION_CANDIDATE / PENDING_FRESH_INDEPENDENT_REVIEW / DOCUMENTATION_ONLY / REDUCED_ASSURANCE_PROFILE_PROPOSED / EXACT_CONTAINMENT_RETAINED_FOR_DATA_BEARING_RUNS / FILESYSTEM_CONTAINMENT_NOT_PROVIDED / FILESYSTEM_ACCESS_EVIDENCE_INCOMPLETE / ATOMIC_FILESYSTEM_CAPACITY_ENFORCEMENT_FALSE / NETWORK_EGRESS_PROTECTION_FALSE / RULE77_ACCEPTANCE_RECORD_ACCEPTED / RULE76_INTEGRATION_ACCEPTED / RULE74_PLAN_ACCEPTED / RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / RULE71_ENTRYPOINT_NOT_EXECUTABLE / IMPLEMENTATION_UNAUTHORIZED / EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY`

This document proposes a narrowly split assurance model. It does not change an
implementation byte, make the Rule 71 entry point executable, authorize a
runtime artifact, authorize provisioning or execution, satisfy Operating Model
Rule 2, or complete any Phase 3 evidence gate. The existing provider refusals
remain controlling until a separately authorized, reviewed successor
implementation changes them.

## Decision and non-decision

Rule 78 chooses only the third future fork named by accepted Rule 74: revise the
accepted Rule 72 containment claim for a trusted, synthetic, project-local
provisioning and rehearsal profile. The revision is deliberately asymmetric:

- future trusted synthetic runtime probing, transactional runtime activation,
  and `REHEARSAL` may be proposed under the reduced profile defined here;
- every access to accepted or protected raw, silver, gold, report, private, or
  portfolio data remains outside that profile;
- `AUTHORIZED_REPRODUCTION`, canonical silver reproduction, live mode, and any
  data-bearing run continue to require the complete accepted Rule 74 provider
  contract or a separately reviewed architecture that proves equivalent
  guarantees; and
- evidence from the reduced profile can never be promoted, relabeled, or used
  as proof of filesystem containment, hermeticity, clean-environment
  reproduction, accepted-data immutability, or Phase 3D completion.

This design does not select a filesystem provider, hypervisor, runtime archive,
PowerShell 7 executable, Git runtime closure, or implementation path. It does
not conclude that the host is safe for a protected-data run. It replaces no
historical byte and grants no authority by itself.

## Precedence and controlling identities

`AGENTS.md` and `docs/OPERATING_MODEL.md` retain permanent precedence. Accepted
Rule 72, Rule 74, and Rule 76 bytes remain immutable historical evidence. If
this document is read beyond the exact reduced profile below, the stronger
accepted contract controls and the action stops.

The controlling source baseline is:

- branch `main`;
- commit `f67f24d4e8f5feb11f6972d428e8ed30fbf9d349`;
- parent `0101e8acf4b6bd748655938e34c323680e998fd5`; and
- tree `8168820e6295a2561d8ad18110b685b365b891c0`.

Rule 78 begins from the externally accepted Rule 77 governance snapshot:

- `docs/CURRENT_PHASE.md`: 314,182 bytes, SHA-256
  `3A7A6D99E62BC077904F64905C0B64073B72E10E85074E2E9578D34114FA6AB2`;
- `docs/PROJECT_MEMORY.md`: 439,081 bytes, SHA-256
  `E0064E26EE345B2C48D6BB054EA7F0D1A2D3AAD7402AF9070F3A4F6EB3AECD5A`;
  and
- append-only `docs/timeline/PROJECT_TIMELINE.md`: 936,528 bytes, SHA-256
  `00494D0472499CBC18D7A7E6E00A52009074DA0FB08DD3AE028F7F5DDC87BA93`.

The accepted Rule 74 design remains 34,628 bytes at SHA-256
`3C8E1E006A56174437418346D7ADEB8EA073EE3BE937EB84ACAC5D7053930AC2`.
The accepted Rule 76 successor entry contract remains 125,408 bytes at
SHA-256
`6472B647B7B30FDD0BC1848095B6E731CEF7446219BBEF69FF37C9E63EE466A5`.
The accepted Rule 76 coordinator and wrapper remain, respectively:

- 338,315 bytes / SHA-256
  `134824C7D1D2377ECC0853E8CE161E71F52781E2E51F9AA4FF26A1788F04187E`;
  and
- 46,634 bytes / SHA-256
  `94C8A39842D28E1F52336C56B2C80D2A451DA9A007E27827E9B7A1BC3FCC6125`.

Those accepted implementation bytes still hard-refuse governed execution
before Git and private-worker plan access. Rule 78 does not modify or bypass
that refusal.

## Exact Rule 78 scope

Rule 78 permits only:

1. creation of this document;
2. updates to `docs/CURRENT_PHASE.md`;
3. updates to `docs/PROJECT_MEMORY.md`;
4. an append strictly after the accepted 936,528-byte timeline prefix;
5. project-local static checks of the resulting documentation candidate,
   limited to the project-local Ruff executable, read-only configured-Git
   repository status/diff/identity checks, byte/hash/encoding checks, and
   Windows PowerShell 5.1 parser-only checks of the two unchanged PowerShell
   files; and
6. fresh independent review of the exact four-document freeze.

This action narrowly supersedes the existing 17-path dirty ceiling only to add
this one new document. The total dirty scope is capped at exactly 18 paths. A
fifth Rule 78 path or a nineteenth total dirty path stops the action.

Rule 78 authorizes no source, script, test, configuration, lockfile,
dependency, `.venv`, README, accepted-entry-contract, or accepted-design
change; no runtime/archive/attachment intake, inspection, hashing, copying, or
extraction; no provider, driver, controller, native binary, compilation,
signing, service, registry, ACL, host-feature, VM, VHDX, mount, or hypervisor
action; no Python or project PowerShell runtime execution; no Git invocation
beyond the read-only repository static checks above; no Doctor, gate,
coordinator, wrapper, worker, archive, provisioning, activation, recovery,
rehearsal, reproduction, or other project-runtime execution; no protected-data
or accepted-artifact access; no network, `M:`, outside-root, elevation,
host-security, migration, irreversible, staging, commit, live, or Tier 1
action; and no Rule 71 acceptance, Phase 3 acceptance, or Phase 3 closure.

## Closed assurance profiles

The future design has exactly two profiles. A third profile, implicit fallback,
or automatic promotion is prohibited.

### `TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1`

This is the reduced profile proposed by Rule 78. It may apply only after a
separate implementation freeze and separate execution decision, and only to:

- deterministic synthetic fixtures that contain no accepted, protected,
  private, portfolio, or copied production data;
- a project-local fake runtime input used to prove parser, inventory,
  transaction, rollback, and terminal behavior;
- a later exact project-local CPython candidate input whose intake and identity
  have been separately authorized and frozen;
- reversible and transactional project-local runtime probing, staging,
  activation, rollback, and recovery against no accepted data; and
- the exact public `REHEARSAL` mode executed end to end against disposable
  synthetic data.

The word `TRUSTED` means only that the exact reviewed program bytes are assumed
to behave as reviewed and that same-account concurrent mutation is assumed
absent. It does not mean sandboxed, sealed, adversary-resistant, or incapable
of unobserved host effects. The word `PROJECT_LOCAL` describes the named inputs
and intended outputs; without an operating-system filesystem mediator it is
not proof that native code could not reach another path.

### `EXACT_DATA_BEARING_CONTAINMENT_V1`

This is the stronger retained profile. It applies to every canonical
reproduction, `AUTHORIZED_REPRODUCTION`, protected or accepted artifact read,
private or portfolio data access, and every claim of complete filesystem
control. It continues to require the complete accepted Rule 74 provider
contract, including creation-time process binding, descendant inheritance,
kernel-object path mediation, mutation coverage, atomic pre-operation quota
debit, loss-detecting allowed/denied access evidence, fail-closed loss
behavior, and teardown only after a proved-empty tree and evidence
reconciliation.

Rule 78 does not weaken, implement, or satisfy this profile. The profile remains
`FILESYSTEM_CONTAINMENT_PROVIDER_UNSELECTED / IMPLEMENTATION_BLOCKED /
EXECUTION_UNAUTHORIZED`.

### Mode and evidence matrix

| Activity | Required profile | Current disposition | Permitted success claim |
| --- | --- | --- | --- |
| Rule 78 documentation and static review | none; documentation only | authorized by the exact Rule 78 decision | candidate reviewed or rejected only |
| Future fake-input runtime transaction proof | `TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1` | separately gated and currently unauthorized | `PASS_SYNTHETIC_NONSECURITY` only |
| Future project-local runtime candidate proof or activation | `TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1` | runtime input absent; separately gated | `PASS_SYNTHETIC_NONSECURITY` only |
| Future exact public `REHEARSAL` with synthetic fixture | `TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1` | implementation and execution unauthorized | `PASS_SYNTHETIC_NONSECURITY` only |
| Accepted/protected-data access or canonical silver reproduction | `EXACT_DATA_BEARING_CONTAINMENT_V1` | provider absent and execution unauthorized | no success claim available |
| `AUTHORIZED_REPRODUCTION` | `EXACT_DATA_BEARING_CONTAINMENT_V1` plus separate live authority | dormant and not executable | no success claim available |

## Mandatory reduced-profile disclosures

Every plan, evidence manifest, terminal-ready generation, final terminal,
Doctor status, gate result, report, and user-facing result for the reduced
profile must bind these exact dispositions:

- `assurance_profile=TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1`;
- `identity_assurance=NOT_SEALED__DRIFT_DETECTION_ONLY`;
- `same_account_concurrent_mutation_assumption=ABSENT_DURING_GOVERNED_RUN`;
- `same_account_concurrent_mutation_protection=false`;
- `filesystem_containment=NOT_PROVIDED`;
- `filesystem_access_evidence=INCOMPLETE__APPLICATION_DECLARED_ONLY`;
- `atomic_filesystem_capacity_enforcement=false`;
- `outside_root_filesystem_effects=NOT_VERIFIED`;
- `network_egress_protection=false`;
- `native_egress=NOT_VERIFIED`;
- `clean_environment_proof=false`;
- `hermeticity=false`;
- `accepted_data_access=PROHIBITED`; and
- `process_tree_containment=WINDOWS_JOB_OBJECT_ENFORCED` only when exact
  runtime evidence proves atomic Job assignment, membership, limits, and
  proved-empty termination for that run.

If the Job evidence is incomplete, the exact field is
`process_tree_containment=UNPROVABLE` and the terminal cannot be a pass. No
field may be omitted, shortened, inferred from a profile name, or replaced with
a stronger synonym.

The only successful final result under this profile is
`PASS_SYNTHETIC_NONSECURITY`. An unqualified `PASS`, `PASS_SYNTHETIC`,
`CONTAINED`, `HERMETIC`, `CLEAN_ENVIRONMENT`, or equivalent stronger label is a
schema and governance failure. A successful reduced-profile result must remain
distinguishable through every later summary and aggregation layer.

## Retained controls and exact limitations

The reduced profile preserves controls that remain truthful without a kernel
filesystem mediator:

1. exact reviewed wrapper, coordinator, worker, runtime, dependency, source,
   plan, fixture, and configuration identities;
2. absolute entry-point and interpreter bindings with no PATH fallback;
3. direct, non-reparse checks for every named project-local path at each
   specified check/use boundary;
4. bounded, closed command, argument, environment, working-directory, handle,
   capture, deadline, cancellation, and cleanup contracts;
5. atomic Windows Job Object process-tree admission, ownership, limits,
   termination, and proved-empty reconciliation;
6. one-use claims, launch secrets, exact worker-plan hashes, retained runtime
   handles, and activation-time identity readback;
7. application-level create-once publication, transaction intent, activation,
   rollback, recovery, quarantine, manifest-chain, terminal-ready, and final
   terminal rules;
8. bounded application-owned scratch inventories and named before/after drift
   checks;
9. rejection of application-observed symlinks, junctions, reparse points,
   hard-link ambiguity, alternate streams, device paths, UNC paths, and path
   escapes; and
10. deterministic synthetic success and injected-failure scenarios through the
    exact public entry point.

Those controls may prove what the governed application observed and did through
its reviewed paths. They do not prove that every native filesystem operation was
intercepted, that an unrelated same-account process did not mutate a namespace,
that no unlisted path was touched, or that no native component attempted
network access.

Application-level file, directory, and byte ceilings remain mandatory for
boundedness, but they are not atomic operating-system enforcement. The runtime
must report both the configured ceilings and the observed final inventory while
retaining `atomic_filesystem_capacity_enforcement=false`. Final inventory,
before/after hashes, Python audit events, hooks, watchers, or absence of known
residue can never be used to upgrade the filesystem or egress claim.

## Synthetic and data-separation contract

A reduced-profile plan must use a synthetic fixture whose complete byte
identity and generation recipe are frozen before execution. It must not be
sampled, copied, transformed, or derived from accepted raw, silver, gold,
report, private, portfolio, or other protected content. Instrument names may
use the already public project universe, but observations, timestamps, values,
and source payloads must be deterministic synthetic constants.

The plan, arguments, environment, source projection, runtime paths, and worker
configuration must contain no protected-data path. The application must refuse
if any resolved named input or output equals, descends from, aliases, or has a
retained handle to an accepted or protected directory. The reduced-profile run
must not open those directories merely to claim they were unchanged. Because
filesystem access evidence is incomplete, the truthful result is that the
reviewed application declared and observed no protected-data access; complete
negative access proof remains unavailable.

Reduced-profile evidence may be retained only in the separately frozen
project-local synthetic evidence tree. It cannot be copied into an accepted
data manifest, used as a canonical reproduction manifest, or compared in a way
that reads protected content. A later protected-data action starts from a new
profile, new authorization, new plan, and new evidence chain.

## Runtime provisioning and activation boundary

The reduced profile must cover the whole future synthetic path, not merely the
last worker process. A successor implementation may therefore propose the
following project-local stages together:

1. deterministic fake-input parsing and inventory;
2. candidate-runtime archive parsing only after a separate exact intake
   decision establishes the input bytes inside the authorized root;
3. bounded extraction into the accepted attempt staging tree;
4. runtime and standard-library inventory, PE metadata, version, and launch
   probes against no accepted data;
5. reversible whole-container activation of the project-local `.venv\_base`;
6. failure-injected rollback and recovery to the exact predecessor state; and
7. the same public-wrapper synthetic rehearsal using the activated runtime.

Rule 78 does not authorize any of those stages. A future implementation must
retain Rule 72's transaction, reservation, generation-chain, publication,
recovery, and quarantine model except where an exact successor explicitly
changes a field to carry the reduced-profile disclosures. The absence of
filesystem containment means recovery can prove only the governed transaction
and named project-local objects; it cannot claim global negative effects.

No runtime input presently exists. Its acquisition route, provenance,
signature or upstream authentication, license, archive identity, extracted
inventory, and resulting runtime identity remain unset. Network acquisition,
outside-root inspection, or an attachment intake requires a separate exact
decision at the tier determined by its effect. Rule 78 grants none of them.

## Public-entry and worker binding

Any future reduced-profile execution must use the exact public
`scripts/reproduce_phase3_silver.ps1` entry point in `REHEARSAL` mode. Direct
coordinator, worker, provisioner, Python, or private-plan invocation cannot
satisfy Operating Model Rule 2 or produce an accepted reduced-profile pass.

A future successor implementation must:

- bind the reduced profile internally to `REHEARSAL`; the caller cannot select
  it for `AUTHORIZED_REPRODUCTION` or a private worker invocation;
- retain an unambiguous hard refusal for every data-bearing mode while the
  exact provider is absent;
- require the private worker to consume an exact parent-issued claim that
  binds the profile, transaction, ordinal, plan bytes, worker bytes, runtime,
  Job, environment, handles, paths, deadlines, and evidence reservations;
- prevent a standalone private worker from using the reduced profile;
- preserve the exact direct canonical-repository archive vector or replace it
  only through another separately authorized successor-contract decision;
- bind project-standard PowerShell 7 by absolute path, exact version, byte
  count, SHA-256, and provenance before any Python resolution or state change;
- bind the project-local CPython base and dependency site without host fallback;
  and
- emit only the terminal and disclosure vocabulary frozen here.

The accepted Rule 76 coordinator and wrapper do none of this successor work;
they continue to refuse. PowerShell 7 remains unavailable, the project-local
CPython base remains absent, and exact external-Git runtime closure and
authority remain unresolved. Rule 78 does not downgrade or silently assume
those independent blockers.

## Network and native-code boundary

The future reduced profile remains operationally offline by reviewed intent:
the exact code and command inventory may contain no transport invocation,
provider client, remote URL, package index, credential helper, remote Git
operation, telemetry sender, update mechanism, or other intended network
action. Python audit guards remain useful fail-closed application checks for the
events they receive.

There is nevertheless no operating-system egress boundary in this profile.
Native code may not emit a Python audit event, and absence of an observed
transport call is not proof of kernel-level denial. Every successful terminal
therefore retains `network_egress_protection=false` and
`native_egress=NOT_VERIFIED`. Any future requirement for proved network denial
needs a separately reviewed boundary and, if host-affecting, exact Tier 1
authority after the applicable Rule 2 prerequisite.

## Required evidence for a future reduced-profile proof

A future separately authorized execution cannot produce
`PASS_SYNTHETIC_NONSECURITY` unless its exact evidence set proves at least:

1. the exact public wrapper invocation, mode, command line, environment,
   working directory, and PowerShell 7 identity;
2. wrapper, coordinator, worker, runtime, dependency, source, Git command,
   plan, fixture, and configuration identities;
3. the complete synthetic-fixture recipe, bytes, manifest, record counts, and
   expected quality decisions;
4. absence of every protected-data path from application-declared inputs,
   outputs, arguments, environment, plans, and retained handles;
5. Job creation, atomic child assignment, limits, membership, descendant
   accounting, cancellation, termination, and final proved-empty state;
6. bounded stdout and stderr, start and end timestamps, monotonic deadlines,
   cancellation grace, and terminal construction;
7. transaction genesis, reservations, phase transitions, publication intent,
   activation classification, rollback/recovery decisions, and quarantine;
8. application-owned scratch and evidence inventories at admission, terminal,
   and cleanup, including configured and observed file, directory, and byte
   totals;
9. named before/after identities for every application-governed persistent
   object, while explicitly avoiding a claim about unobserved paths;
10. successful deterministic equivalence of the two synthetic silver builds;
11. one injected functional-failure run that preserves the primary failure,
    converges the process tree, performs only safe cleanup, publishes a
    non-PASS terminal, and leaves no stale pass; and
12. irrevocable terminal publication and final readback whose exact schema
    carries every mandatory reduced-assurance disclosure.

The evidence must also state that outside-root filesystem effects and native
egress were not verified. Missing evidence is `UNPROVABLE`, never inferred from
an exit code, final inventory, or lack of known residue.

## Operating Model Rule 2 effect

This design and any static or unit test do not satisfy Rule 2. Only a future
executed end-to-end run of the exact public wrapper against the disposable
synthetic fixture, with captured output and a durable
`PASS_SYNTHETIC_NONSECURITY` terminal, may satisfy the rehearsal prerequisite
for that same entry point.

Even after such a run, Rule 2 satisfaction would mean only that a later exact
Tier 1 proposal may be presented. It would not grant the Tier 1 action, prove
filesystem or egress containment, activate `AUTHORIZED_REPRODUCTION`, permit
protected-data access, or complete Phase 3D. The later proposal would still
need its exact target, prerequisites, effects, consumption semantics,
independent review, and a new user decision.

If the future Tier 1 tool uses a different entry point, that tool needs its own
same-entry disposable rehearsal. Rule 78 cannot be used to bootstrap an
unrehearsed provider installer, VM provisioner, host-feature changer, or
outside-root acquisition tool.

## Required future implementation contract

Acceptance of this design would authorize no implementation. A later Rule 8
action must enumerate every exact source, script, test, documentation, and
governance path it would change. At minimum, a credible successor would need to
reconcile the public wrapper, coordinator, worker plan and terminal schemas,
Doctor, project gate, focused tests, and entry contract together. It must bind
the profile fields and counterfactuals structurally, not through substring-only
tests.

The implementation proof must include negative cases showing that:

- reduced assurance cannot be selected for `AUTHORIZED_REPRODUCTION`;
- a protected-data path, handle, argument, environment value, or plan field is
  rejected before process creation;
- an unclaimed private-worker invocation is rejected;
- an unqualified or stronger pass label is rejected;
- any missing mandatory disclosure is rejected;
- any incomplete Job or tree-empty evidence prevents pass;
- one-unit-over application budgets fail before the application performs its
  governed write, without mislabeling that check as atomic OS enforcement;
- observed path, identity, runtime, source, environment, terminal, or cleanup
  drift prevents pass; and
- reduced-profile evidence cannot be consumed by a data-bearing plan.

Exact implementation bytes, tests, runtime inputs, execution commands, and
evidence locations are intentionally unset. Their absence is a hard refusal,
not permission to choose them later.

## Stop conditions

The Rule 78 candidate stops without reinterpretation if any step would require:

- a fifth Rule 78 path or a nineteenth total dirty path;
- modification of an accepted Rule 74, Rule 76, or other implementation byte;
- runtime, archive, attachment, provider, hypervisor, or host artifact intake
  or hashing;
- Python or project PowerShell runtime execution, Git invocation beyond the
  permitted read-only static checks, or Doctor, gate, coordinator, wrapper,
  worker, provisioning, rehearsal, or reproduction execution;
- protected-data, accepted-artifact, private, portfolio, `M:`, outside-root,
  network, elevation, host-security, migration, irreversible, or Tier 1 access;
- staging, commit, Rule 71 acceptance, Phase 3 acceptance, or closure;
- treating VM-only isolation as Rule 74 equivalence;
- claiming complete negative filesystem or network evidence from application
  checks; or
- weakening the data-bearing profile, accepted-artifact immutability, or any
  permanent project boundary.

## Decision gates

The Rule 78 sequence is strictly bounded:

1. freeze exactly this four-document documentation candidate;
2. run project-local documentation/static checks without project-runtime or
   protected-data execution;
3. obtain fresh independent governance/precedence,
   security/claim-boundary, and evidence/schema reviews;
4. report the exact four document identities and review verdicts externally;
5. require a separate user decision to accept those exact bytes; and
6. keep every implementation, runtime intake, provisioning, execution,
   protected-data, Tier 1, live-reproduction, and Phase 3 decision separate.

No candidate document may contain its own final size or SHA-256, a review
verdict issued after its freeze, or its later acceptance. A later
acceptance-record or substantive successor must preserve the reviewed Rule 78
design byte-for-byte as historical evidence.

Until the exact design is independently approved and accepted, the accepted
Rule 72 and Rule 74 requirements continue to control without revision. Even
after acceptance, current execution remains:

`RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / RULE71_ENTRYPOINT_NOT_EXECUTABLE / IMPLEMENTATION_UNAUTHORIZED / EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY`
