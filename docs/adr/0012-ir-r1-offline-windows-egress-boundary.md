# ADR 0012 — IR-R1 Offline Windows Egress Boundary

**Status:** Design selected for IR-S1; documentation-only candidate; no boundary
activated; no host-boundary or source/network Tier 1 authority created or
consumed

**Implementation status:** `FIRST_CANDIDATE_REJECTED / NO_ACTIVE_BROKER`

**Date:** September 9, 2026

## Context

The September 9 incident proved that a Python audit hook is not an egress
barrier for `curl_cffi`, libcurl, or other native code. The later IR-R1 freeze
was rejected because the complete quality/security gate and the same-entry
disposable-fixture rehearsal had not run inside an operating-system-enforced
no-egress boundary.

IR-S1 must resolve that proof gap without contacting Yahoo or any other source.
The accepted offline baseline is commit
`221408989975315fcefbd1dd322815fe2e97340b`. Rejected candidate
`8f4e892584f47f569c99388f04dbe5b2c94eb230` and all of its freeze, review,
authorization, command, and runtime identities remain retired and may not be
reused.

Windows Defender Firewall changes and elevation are Tier 1 host/security
actions under the operating model. The currently active IR-S1 grant does not
authorize them. This ADR therefore selects a design and the exact properties a
future implementation and authorization must bind; it does not execute or
inspect the proposed host boundary.

IR-S1's original elevation-free, non-persistent, per-process target is not
feasible for arbitrary native child processes through the approved
dependency-free Windows management surfaces. A Job Object controls process
lifecycle but does not enforce network policy, and the selected Windows
firewall management surface requires elevation, applies the necessary rule
host-wide, and stores it persistently until explicit removal. This is a design
finding, not checkpoint completion. Activating the selected replacement remains
blocked pending a new exact Tier 1 host-boundary decision.

The first broker draft, `scripts/ir_r1_no_egress_broker.ps1` at SHA-256
`F910EF38BBB5F1CEB32E817A9F5ADDA49C233DDE16E64F02A59DD9773A4828AA`,
received `REJECT / EIGHT_P1 / FIVE_P2 / TWO_P3` and was removed from the
active script surface. It was never authorized or executed. The controlling
outcome is
[`../manifests/ir_s1_first_broker_candidate_rejection.md`](../manifests/ir_s1_first_broker_candidate_rejection.md).
That draft must not be restored, authorized, or treated as evidence that this
boundary works. The requirements below incorporate the rejection findings and
define a replacement architecture only.

## Decision

For a future, separately reviewed and explicitly authorized IR-S1 host proof,
MRIE selects a temporary **host-wide Windows Defender Firewall outbound deny**
around the non-elevated test process tree.

The boundary will use exactly two uniquely named explicit block rules, one for
IPv4 remote address `0.0.0.0/0` and one for IPv6 remote address `::/0`. Each
rule must be enabled and effective for:

- outbound direction and block action;
- Domain, Private, and Public profiles;
- every program and Windows service;
- every interface type;
- every local address, local port, remote port, and protocol; and
- the exact local persistent policy store selected by the frozen
  implementation, with matching effective entries in `ActiveStore`.

There is no program, service, account, destination, DNS, proxy, loopback, or
management exception. MRIE will not alter profile default actions or unrelated
rules. The intended lifetime is temporary, but the selected Windows firewall
rules are persistent until explicitly removed. That behavior is deliberate:
if the controller, broker, or machine fails, loss of connectivity is safer than
silent restoration of egress while a test child might remain alive.

The firewall boundary is host-wide because Windows Defender Firewall does not
provide the required exact Job Object/PID-scoped rule through the selected
built-in management surface. A program-path rule would leave descendant,
renamed-binary, service-mediated, and native-transport paths unresolved.

## Roles and privilege separation

The implementation must have two narrow roles:

1. **Non-elevated coordinator.** It validates the clean exact candidate,
   reserves create-once project-local evidence, creates the exact named Job
   Object with kill-on-close and no-breakaway limits, retains its controlling
   handle, launches only the frozen gate and rehearsal commands, captures their
   bounded output, validates and hashes the exact rehearsal stdout, performs the
   exact post-capture synthetic-destination cleanup, and never changes firewall
   policy.
2. **Minimal elevated broker.** It validates the exact authorization request and
   its own/controller identities, performs only the named firewall queries,
   creates the two exact rules, verifies readiness, monitors the rule lease,
   opens the coordinator-created Job Object with query and terminate rights
   only, removes only the two rules during normal cleanup after proving that job
   empty, verifies their absence, and writes bounded evidence. It must not
   create, configure, assign a child to, or launch a process in the job, and it
   must not run the gate, launcher, Python, Git, tests, or any provider code
   with elevation.

Coordinator/broker signaling must use local kernel objects or create-once
project-local files, not sockets. The broker accepts a single exact request and
must reject unknown fields, path drift, hash drift, rule-name collisions,
unexpected pre-existing evidence, or a second activation.

## Canonical one-use state and path identity

The state root is not a caller argument, and its identity must not require a
self-referential document hash. Authorization construction uses exactly two
stages:

1. **Canonical payload.** Validate an
   `mrie.ir_s1_host_boundary_authorization_payload.v1` object with no unknown
   fields. It must contain the safe `authorization_id` and every operative
   authorization field, but it must not contain
   `authorization_payload_sha256`, `state_root_relative_path`, an envelope
   digest, or any other field derived from its own bytes. Serialize that object
   as UTF-8 without BOM or terminal newline, recursively sort object keys by
   code point, preserve array order, use `,` and `:` with no insignificant
   whitespace, allow only JSON integers for numeric fields, and use the fixed
   schema's JSON string escaping. SHA-256 those exact canonical payload bytes.
2. **Derived envelope.** Create an
   `mrie.ir_s1_host_boundary_authorization.v1` envelope that embeds the exact
   validated payload, records its `authorization_payload_sha256`, and records
   the only valid derived state path:
   `reports/ir-s1-boundary/<authorization_id>-<authorization-payload-sha256-lowercase>/`.
   The envelope binds those derived values but is not included in the payload
   digest. The broker must independently repeat stage 1 from the embedded
   payload, derive the path, and require exact agreement before use.

`authorization_id` must match the schema's lower-case ASCII safe-name grammar
and may not contain a separator, dot segment, drive, colon, whitespace, or
Unicode confusable. Both stages and the exact safe-name grammar must be frozen
in the reviewed implementation and authorization schema. Any derived field in
stage 1, unknown field, noncanonical serialization, digest mismatch, or path
mismatch fails closed.

The envelope must bind the derived relative path and the fixed name, schema,
writer, maximum size, and state transition for every request, broker-ready,
revalidation, start-lease, stop, command, mutation-intent, rule-disposition,
terminal, synthetic-cleanup, and firewall-cleanup record. Before elevation, the
coordinator must reject a pre-existing state root or slot and reserve all
terminal and stop identities with create-once semantics. The broker must reject
any caller-selected state, evidence, stop, or cleanup path.

Every path component from the authorized root through the state root, plus each
authorization, coordinator, broker, gate, launcher, interpreter, configuration,
and evidence file, must be opened and validated with retained Windows handles.
Validation must reject reparse points and non-regular or unexpected object
types; bind volume and file ID, link count, size, and relevant timestamps; hash
the bytes read from the retained handle; compare a second path-open identity;
and revalidate the retained identities before use, state transition, child
resume, and cleanup. Lexical path containment alone is insufficient. Any
ancestor swap, file-ID mismatch, reparse traversal, link-count change, replace,
or unverifiable handle state fails closed.

## Job Object process lifecycle

The process tree must be contained with built-in Windows Job Object APIs and no
new dependency. The non-elevated coordinator, and only the coordinator, creates
the authorization-bound named job and sets its limits. A project-local
PowerShell/.NET P/Invoke implementation may use `CreateJobObjectW`,
`SetInformationJobObject`, `CreateProcessW`, `AssignProcessToJobObject`,
`QueryInformationJobObject`, `ResumeThread`, and `TerminateJobObject`. The
broker may use only the open/query/terminate subset for the already-created
exact job.

The required behavior is:

- set `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` and prove both ordinary and silent
  breakaway flags absent;
- create each command root with `CreateProcessW` and `CREATE_SUSPENDED`, assign
  it to the job before its first instruction, and verify that exact PID/process
  identity in the job before requesting permission to resume;
- issue a fresh, one-use start lease bound to the authorization ID and canonical
  payload SHA-256, job
  identity, command ordinal, exact suspended child identity, current rule and
  service/profile fingerprints, revalidation sequence, and monotonic expiry;
- call `ResumeThread` only after that sequence-bound lease validates and consume
  the lease once; a stale, skipped, duplicated, or replayed sequence is fatal;
- verify through job accounting that all descendants remain in the job;
- give the broker only query/terminate access to the exact named job so either
  side can stop the tree, without giving it assignment or limit-changing
  access;
- require zero active processes between the gate and rehearsal and before
  firewall cleanup; and
- terminate and reconcile the job on timeout, broker/coordinator loss, rule
  drift, command failure, or cleanup entry.

If this can not be implemented and adversarially proved with built-in APIs, the
checkpoint is blocked. PID enumeration, `taskkill /T`, best-effort child
tracking, or a new package is not an acceptable fallback.

## Fail-closed readiness contract

No gate or rehearsal child may be created until the elevated broker emits a
fresh, one-use `BARRIER_READY` attestation. Readiness requires all of the
following to agree:

1. the exact authorization, clean commit, scope digest, coordinator, broker,
   interpreter/runtime, gate, launcher, configuration, command, canonical state
   root, Job Object, rule/filter, evidence-slot, cleanup, and recovery
   identities, all bound by the authorization ID and canonical payload
   SHA-256;
2. a non-elevated coordinator and an elevated broker on the authorized host;
3. the Base Filtering Engine and Windows Defender Firewall services matching
   their complete frozen identity/state fingerprints and running, with the
   complete frozen Domain, Private, and Public profile fingerprints matching
   and all three profiles enabled;
4. no collision for either exact rule identity before creation;
5. both exact rule instances and every associated application, service,
   address, port/protocol, interface-type, security, profile, direction,
   action, enabled-state, policy-store-source, enforcement, and
   effective-policy filter matching the frozen rule matrix and canonical
   fingerprints;
6. an exact Job Object with kill-on-close, breakaway disabled, broker
   query/terminate access, and zero active processes;
7. reserved create-once request, readiness, command, and cleanup evidence
   locations under the authorized project root; and
8. `external_connectivity_probe_performed = false` and
   `network_contact_attempted = false`.

Readiness is established only from local policy and process-lifecycle state.
The broker must not use DNS resolution, ping, sockets, HTTP, a remote endpoint,
or any other external connectivity probe. Consequently, the proof may claim
`FIREWALL_CONFIGURATION_VERIFIED`; it may not claim that packet denial was
empirically verified against an external destination.

The broker must revalidate the exact effective rules before each child starts,
while a child is running at the frozen monitoring interval, after each child
exits, and immediately before cleanup. The coordinator must treat a missing,
stale, malformed, drifted, or replayed readiness lease as fatal. Any uncertain
state is `BARRIER_NOT_READY`, never a warning.

## Firewall mutation ledger and continuously verified lease

After the authorized read-only firewall/BFE/profile preflight succeeds and
immediately before the first mutating `New-NetFirewallRule` call, the broker
must durably create and flush a write-ahead record with
`host_boundary_authority_state = CONSUMED_OR_POSSIBLE`. It binds the exact
authorization ID, canonical payload SHA-256, revalidation sequence, intended
IPv4 and IPv6 calls, and
`source_authority_consumed = false`. Only after that create-once record is
verified may the first mutating call occur. The write-ahead record is
conservative evidence and does not itself consume authority; host-boundary
authority is consumed when control invokes the first
`New-NetFirewallRule`. Each mutating call receives a later create-once
disposition containing the returned exact rule-instance identity and complete
rule/filter fingerprint, or a bounded failure state. If the process stops after
the write-ahead record without evidence proving whether the call was invoked,
or a call throws after a possible mutation, the write-ahead state controls:
host-boundary authority is `CONSUMED_OR_POSSIBLE`, cleanup is mandatory, and
retry is prohibited. A missing disposition may never be interpreted as no
mutation.

The broker must construct a canonical fingerprint for each exact rule instance,
all associated address, application, service, port/protocol, interface-type,
and security filters, its effective `ActiveStore` projection and policy source,
the Base Filtering Engine and Windows Defender Firewall service identities and
states, and all three complete firewall profile states. The authorization binds
the fingerprint field set and values. The broker re-queries and compares the
whole set on a frozen monotonic interval, at every lease sequence transition,
after suspended-child assignment and immediately before resume, after child
exit, before job termination, and before rule removal. Wall-clock time is
diagnostic only; lease expiry, command deadlines, and monitoring cadence use a
monotonic clock.

Any missing object, extra matching-name instance, filter or policy drift,
service/profile drift, query ambiguity, skipped sequence, monitor overrun, or
unverifiable state revokes the lease and requires the broker to terminate the
exact Job Object. It must prove zero active processes before entering the sole
firewall-cleanup state. Monitoring narrows accidental-drift exposure but does
not establish an atomic defense against a hostile privileged policy editor,
which remains outside the threat model.

## Mandatory offline boundary-tool rehearsal before Tier 1

`OPERATING_MODEL.md` Rule 2 applies to the boundary tool itself. Before MRIE may
prepare or ask the user for any Tier 1 host-boundary authorization, the exact
review-candidate coordinator and broker entry paths must complete an executed
end-to-end disposable rehearsal with captured output.

The replacement must expose one explicit `REHEARSE_TOOL` mode. In that mode:

- the exact coordinator entry path invokes the exact broker entry path, but both
  remain non-elevated;
- the broker selects only a project-local deterministic fake
  firewall/policy/service/profile backend and refuses every NetSecurity, service,
  firewall, elevation, socket, DNS, HTTP, or other host/network operation;
- harmless deterministic synthetic child commands stand in for the later gate
  and IR-R1 launcher commands;
- the production orchestration still executes: canonical authorization-payload
  validation and state-root derivation, retained-handle/path checks, named
  kill-on-close/no-breakaway Job Object creation, suspended child creation,
  assignment and membership verification, sequence-bound start leases,
  monotonic revalidation, bounded evidence, zero-active-process reconciliation,
  exact-instance fake-rule cleanup, and deterministic synthetic-destination
  cleanup;
- the fake backend uses production-shaped rule, filter, BFE, firewall-service,
  profile, effective-policy, instance-identity, and write-ahead-disposition
  objects, without querying or changing the real host; and
- every output and disposable evidence path is deterministic, project-local,
  create-once, hash-bound, and removed or explicitly preserved according to the
  reviewed fixture contract.

The executed rehearsal set must include the successful full lifecycle and
adversarial cases for mutate-then-throw after the write-ahead
`CONSUMED_OR_POSSIBLE` record, rule/filter or service/profile drift during a
lease, command timeout, and coordinator/parent death. Each case must prove the
expected job termination, zero active processes, fixed terminal state, exact
fake-instance cleanup or conservative residual classification, no replay, no
elevation, no real firewall/service/profile access, no network attempt, and no
source-authority consumption. Static parsing, mocks that bypass either entry
path, a validate-only early exit, or calling internal functions directly does
not satisfy Rule 2.

`REHEARSE_TOOL` has a separate truthful terminal schema,
`mrie.ir_s1_boundary_tool_rehearsal.v1`. A successful run terminates as
`PASS_SYNTHETIC`, never `PASS_CLEAN`, and must record at least these exact
facts:

- `mode = REHEARSE_TOOL`;
- `proof_class = SYNTHETIC_ORCHESTRATION_ONLY`;
- `policy_backend = PROJECT_LOCAL_FAKE`;
- `host_boundary_authority_state = NOT_GRANTED` and
  `host_boundary_authority_consumed = false`;
- `source_authority_state = NOT_GRANTED` and
  `source_authority_consumed = false`;
- `elevation_performed = false`, `firewall_access_performed = false`, and
  `host_mutation_performed = false`; and
- `external_connectivity_probe_performed = false` and
  `network_contact_attempted = false`.

The schema, exact key set and types, deterministic values, evidence inventory,
byte count, and SHA-256 must be frozen by the offline candidate and checked by
the complete gate. Any production firewall backend, granted/consumed host
authority, host query or mutation, elevation, or `PASS_CLEAN` result makes a
`REHEARSE_TOOL` run invalid rather than stronger evidence.

After those end-to-end `REHEARSE_TOOL` runs, the dedicated complete IR-S1
quality/security gate must pass on the exact clean candidate with unchanged
coverage thresholds and no new omission. A fresh independent reviewer must then
reconcile the exact bytes, commands, captured rehearsal evidence, deterministic
repeat, adversarial outcomes, gate result, and absence of host/network effects,
and return `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

Only that approved evidence permits preparation of a separate exact Tier 1
host-boundary authorization request. It does not create or consume such
authority. `REHEARSE_TOOL` is also distinct from the later real-firewall
same-entry rehearsal: after separate Tier 1 host-boundary authorization and
activation, the latter runs the exact IR-R1 launcher/publication entry path in
its synthetic `REHEARSE` mode inside the verified real firewall boundary. The
offline tool rehearsal cannot substitute for that later proof, and neither
rehearsal authorizes source contact.

## Required execution order after separate Tier 1 authorization

One future authorized activation covers one continuous barrier interval. The
order is fixed:

1. complete offline preflight and create the Job Object;
2. elevate only the broker;
3. durably publish `CONSUMED_OR_POSSIBLE`, create both deny rules, capture their
   exact instance identities, and verify their complete fingerprints;
4. emit one-use `BARRIER_READY`;
5. create the complete-gate root process suspended, assign it to the named job,
   verify its exact membership, obtain the next sequence-bound start lease, and
   only then resume the exact independently reviewed IR-S1 gate invocation;
6. continuously revalidate the complete firewall/service/profile fingerprints
   while the gate runs, then require gate exit `0`, unchanged coverage
   thresholds, no new omission, clean
   candidate identity, zero active job processes, and a fresh rule attestation;
7. create the newly frozen `REHEARSE` process suspended, assign and verify it in
   the same job, obtain the next sequence-bound start lease, and only then
   resume it through the same launcher entry and publication path intended for
   a later IR-R1 run, using only the disposable synthetic destination and the
   project interpreter explicitly;
8. continuously revalidate while it runs, then require the exact 32-field
   output contract below, including 19 `NO_CONTACT`, zero `CONTACTED`, zero
   `CONTACT_POSSIBLE`, `authority_consumed = false`,
   `authority_state = AUTHORITY_NOT_CONSUMED`, inventory `PASS`, deterministic
   captured rehearsal bytes, and zero active job processes;
9. after validation and hashing of the captured stdout, have the non-elevated
   coordinator remove only the exact disposable synthetic destination and prove
   the target absent and the governed rehearsal base contains zero children;
10. revoke further leases, terminate/reconcile the exact job, independently
   query and prove zero active processes, remove only the exact verified rule
   instances, verify cleanup, and emit the terminal record.

The rehearsal command's cutoff, run ID, synthetic destination, arguments, and
all hashes must be newly frozen in the future authorization. This ADR does not
restore any rejected command or identifier. If the gate fails, the rehearsal
does not run. Neither command may run if only one address-family rule is ready.

The current `scripts/check.ps1 -IrI1OfflineVerification` mode is IR-I1-specific
and is not eligible merely because it was the prior accepted gate command. The
replacement must add and independently review a dedicated IR-S1 mode
(provisionally `scripts/check.ps1 -IrS1OfflineVerification`) or freeze a
reviewed exact equivalent that validates the active IR-S1 phase, exercises the
coordinator/broker replacement and adversarial tests, retains the existing
quality/security checks and coverage thresholds, and excludes live/raw/private
access. The future exact authorization must bind the selected gate file bytes,
arguments, environment, working directory, and expected results. This ADR does
not assert that the provisional command exists or passes.

## Exact 32-field rehearsal-output contract

The same-entry rehearsal stdout is the accepted 32-field JSON contract from
[`../manifests/incremental_refresh_offline_implementation_completion.md`](../manifests/incremental_refresh_offline_implementation_completion.md).
Its only permitted keys, in deterministic emitted order, are:

1. `adapter_attempt_count`
2. `added_session_count_per_symbol`
3. `authority_consumed`
4. `authority_state`
5. `child_snapshot_id`
6. `child_snapshot_sha256`
7. `contact_possible_count`
8. `contacted_count`
9. `cutoff`
10. `destination`
11. `egress_reservation_count`
12. `exact_repeat_payload_count`
13. `first_session`
14. `instrument_count`
15. `inventory_status`
16. `max_adapter_attempts_per_symbol`
17. `max_adapter_attempts_total`
18. `max_http_egresses_total`
19. `mode`
20. `no_contact_count`
21. `parent_session_count_per_symbol`
22. `parent_snapshot_id`
23. `parent_snapshot_sha256`
24. `plan_sha256`
25. `raw_byte_total`
26. `raw_file_count`
27. `raw_union_inventory_id`
28. `request_manifest_count`
29. `run_id`
30. `session_count_per_symbol`
31. `source_manifest_count`
32. `total_record_count`

The replacement must freeze every field's JSON type and expected value or
authorization-derived value, plus the exact expected UTF-8 byte count and
SHA-256. It must reject an added, missing, duplicated, reordered, mistyped,
noncanonical, or unexpected-valued field. Within this launcher contract, source
authority is represented only by `"authority_consumed": false` and
`"authority_state": "AUTHORITY_NOT_CONSUMED"`; the coordinator must not rename
those fields or inject `source_authority_consumed` into launcher stdout.

`no_live_namespace` is not one of the 32 fields and must not be inferred from
stdout. It is separate coordinator cleanup evidence.

## Cleanup and recovery

Normal cleanup is part of the same exact Tier 1 action and runs on success and
every handled failure. The elevated broker is the sole firewall-cleanup owner;
there is no duplicate emergency cleanup path:

1. revoke permission to launch another child;
2. terminate the exact Job Object and prove its active-process count is zero;
3. reopen each rule by its recorded exact instance identity, reconcile the
   complete rule and associated-filter fingerprint, and remove only that exact
   verified instance;
4. verify their absence from both the selected persistent store and
   `ActiveStore`; and
5. retain create-once terminal evidence.

An unknown, replaced, missing, duplicated, or drifted rule must not be
broadened, repaired, disabled, or deleted by name, group, or wildcard. Cleanup
uncertainty ends as
`CLEANUP_REQUIRED / EGRESS_BLOCK_MAY_REMAIN`; it must not be reported as a
successful restoration. The broker's maximum monotonic deadline must stop the
job and enter cleanup even if a command hangs.

If the coordinator dies, the broker terminates the job before removing rules.
If the broker dies, the coordinator terminates/closes the job and the rules
remain fail-closed. If both processes or the host fail, Job Object handles close
and the test tree must not survive; the persistent rules may remain after
reboot. The activation authority cannot be reused for residual cleanup. A later
recovery invocation requires a separately implemented, reviewed, exact,
one-use Tier 1 recovery authorization. It must bind the original activation
authorization envelope, payload SHA-256, and derived state root; the
write-ahead and rule-disposition evidence; the exact residual instance
identities and full fingerprints; the recovery tool and command identities;
its own independently derived canonical state root; and its exact query/removal
scope. It may remove only an exact residual instance whose identity and complete
fingerprint reconcile. Missing, additional, replaced, or drifted identities
produce `RECOVERY_CONFLICT` and require operator disposition; recovery never
scans and deletes an entire display group or resets firewall policy.

No scheduled task, service, startup entry, RunOnce key, profile-default change,
or other persistent cleanup helper may be created.

## Evidence contract

The controller and broker must emit canonical UTF-8, no-BOM, create-once JSON
records under a versioned schema, proposed as
`mrie.ir_s1_windows_egress_boundary.v1`. Every record is SHA-256 bound and uses
finite event, state, and reason-code allowlists. Evidence must contain at least:

| Group | Required fields |
| --- | --- |
| Identity | schema version, action/run ID, sequence, UTC time, writer, exact host binding, coordinator and broker PID/start identity |
| Authority | host-boundary authorization path/hash/status and exact scope SHA-256; `host_boundary_authority_consumed`, its first-rule-creation event/time, and cleanup entitlement; separately, the required absence of IR-R1 source authority and `source_authority_consumed = false` |
| Candidate | Git commit and clean state; path, byte count, and SHA-256 for coordinator, broker, gate, launcher, interpreter, lock, configuration, and trust-boundary document |
| Firewall | exact rule names/group, family, store, enabled/profile/direction/action/program/service/protocol/address/port/interface filters, effective-policy reconciliation, firewall dependencies/profile state |
| Job | job identity, limit flags, breakaway flags, duplicated broker access, active-process count, root/descendant process evidence, termination result |
| Readiness | state, one-use lease/nonce, monotonic expiry, revalidation ordinal, fixed failure reason, and explicit no-probe/no-contact fields |
| Commands | frozen ordinal, command identity hash, start/end/exit state, bounded stdout/stderr identities, candidate state before/after |
| Rehearsal | all required 19/0/0/source-authority-unconsumed/inventory/no-live-namespace counts and deterministic output byte count/hash |
| Cleanup | trigger, job reconciliation, exact per-rule removal, persistent/effective absence checks, residuals, final disposition |

General environment dumps, credentials, cookies, headers, URLs with query data,
response bytes, or unbounded exception text are prohibited. Only the immutable
adapter-attempt and egress ledgers can establish source contact or IR-R1
source/network-authority consumption; firewall diagnostics cannot. Conversely,
creation of the first deny rule establishes consumption of the distinct
host-boundary Tier 1 authority even though source authority remains absent and
unconsumed.

The real-firewall host-proof schema, and only that schema, uses terminal states
`PASS_CLEAN`, `FAIL_CLEAN`, `CLEANUP_REQUIRED`, or `RECOVERY_CONFLICT`.
`PASS_CLEAN` is reserved for the later authorized real-firewall proof and
requires `policy_backend = WINDOWS_DEFENDER_FIREWALL`, both command proofs,
`host_boundary_authority_consumed = true`,
`source_authority_consumed = false`, exact rule-instance removal, and verified
absence of all boundary residue. `REHEARSE_TOOL` must instead use the separate
`PASS_SYNTHETIC` schema and ungranted/unconsumed authority states above.

## Threat model and claim boundary

The selected boundary is intended to stop new IPv4 and IPv6 egress by Python,
native curl/libcurl, PowerShell, Git, spawned test tools, and other ordinary
user-mode processes during the verified interval. The Job Object limits process
escape and gives the broker a kernel-backed stop mechanism; it is not itself a
network control.

The design trusts the Windows kernel, Windows Filtering Platform, Base Filtering
Engine, Windows Defender Firewall service and policy engine, NetSecurity/native
management APIs, the exact reviewed broker/coordinator bytes, and the absence of
a hostile Administrator, `SYSTEM`, kernel driver, hypervisor, or concurrent
firewall-policy editor. It also requires the frozen commands not to invoke WSL,
Hyper-V guests, containers, remote execution, a pre-existing local proxy, or
another execution fabric. Such paths are prohibited, not silently treated as
covered.

The design does not claim protection against a hostile privileged actor,
kernel/WFP compromise, out-of-band network hardware, non-IP exfiltration, a
pre-existing external flow deliberately used as a proxy, or abrupt failure that
prevents terminal diagnostics. It does not prove that Windows denied a real
packet because no external probe is permitted. Any broader claim needs a new
threat model and authorization.

## Post-proof review and acceptance gate

A real-firewall `PASS_CLEAN` result is runtime evidence only. It is neither
independent approval nor user acceptance, and it cannot close IR-S1 directly.
After any real-firewall boundary proof and verified cleanup, MRIE must create a
new clean exact evidence candidate and exact review bundle that contain and
hash-bind the complete proof: the reviewed implementation and authorization
identities, canonical authorization payload/envelope and state root, all
write-ahead and rule dispositions, complete firewall/BFE/service/profile
fingerprints and revalidations, Job Object and lease evidence, exact gate
result, exact 32-field rehearsal bytes, separate synthetic-destination cleanup
proof, exact-instance firewall cleanup, authority states, no-probe/no-contact
facts, residual inventory, and terminal disposition.

A fresh independent reviewer must reconcile that post-proof candidate and
bundle byte-for-byte and return exactly
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. Only after that approval may the user
be asked to accept or reject the exact post-proof candidate. Only explicit user
acceptance of that exact independently approved candidate may close IR-S1.
There is no proof-to-acceptance or proof-to-closure transition. A missing,
incomplete, or rejected post-proof bundle leaves IR-S1 open and cannot be cured
by the pre-activation review.

IR-S1 acceptance would still create no IR-R1 source/network authority and would
not authorize a new IR-R1 freeze or live retrieval; those remain separate later
decisions.

## Exact future Tier 1 authorization fields

This section is ineligible for preparation or user request until the exact
`REHEARSE_TOOL` evidence, complete IR-S1 gate, and fresh independent exact-byte
approval required above exist and reconcile.

Before any firewall inspection, UAC prompt, broker execution, or rule mutation,
a future authorization record must exist and freeze at least:

- schema version, action ID, issue/expiry times, one activation, and maximum
  monotonic barrier duration;
- exact authorized host and user identity, required non-elevated/elevated token
  properties, Windows build, PowerShell, firewall service, and policy-store
  expectations;
- exact clean implementation commit and scope SHA-256;
- path, byte count, SHA-256, and signer/publisher facts where applicable for
  coordinator, broker, gate, launcher, interpreter, dependency lock,
  configuration, and governing documents;
- the two exact rule names, unique display group, IPv4/IPv6 filter matrix,
  stores, collision policy, and the exact allowed create/query/remove calls;
- Job Object name/nonce, required limits and access, frozen child commands,
  command order, timeouts, output bounds, and synthetic paths;
- explicit permission for one UAC elevation of only the broker and no elevated
  test child;
- the exact create-once evidence paths, schemas, size bounds, and expected
  pre-run absence;
- `NO_EXTERNAL_CONNECTIVITY_PROBE`, `NO_NETWORK_OR_SOURCE_CONTACT`,
  `NO_LIVE_RAW_OR_PRIVATE_ACCESS`, `NO_M_DRIVE_ACCESS`, and every continuing
  phase prohibition;
- normal cleanup as part of the same action, with exact rule removal and
  absence verification; and
- the authority-consumption point and no-retry rule.

Authorized read-only firewall, filter, BFE, service, profile, and policy-store
queries do not consume the host-boundary action; neither do offline preflight or
UAC cancellation. The durable `CONSUMED_OR_POSSIBLE` record is written only
after those queries succeed and immediately before the first mutating call.
Host-boundary authority is consumed when the broker invokes creation of either
firewall rule. From that point there is no automatic retry; a partial creation
may only enter the already-authorized exact cleanup path. This consumption is
not Yahoo/source contact and does not create or consume IR-R1 source/network
authority. No command process may start until both rules are effective and all
readiness gates pass.

The exact implementation candidate and authorization must receive fresh
independent exact-byte review before activation. After activation, the separate
post-proof candidate/review/acceptance gate above controls; the pre-activation
review cannot satisfy it. Even accepted IR-S1 proof never authorizes HTTP egress
or preparation of a new IR-R1 freeze without the later separate decision.

## Alternatives considered

- **Python audit hooks, mocks, or patched transports:** rejected as an
  operating-system boundary; native code can bypass them.
- **Program-specific firewall rules:** rejected because they do not cover the
  complete descendant/service/native execution surface.
- **Changing each profile's default outbound action:** rejected because it
  rewrites broader host policy and creates a larger restoration risk than two
  exact block rules.
- **Disabling adapters, routes, DNS, or using airplane mode:** rejected because
  coverage across interfaces and native transports is incomplete or difficult
  to prove and restoration is broader.
- **Containers, Hyper-V, Windows Sandbox, AppContainer, or a third-party
  sandbox:** deferred because they add a distinct execution environment,
  dependencies, host features, or unproved equivalence to the exact entry path.
- **External denial probe:** rejected for IR-S1 because any DNS/socket/HTTP
  attempt would contradict the offline-only checkpoint.

## Consequences

The future host-proof window will interrupt outbound networking for the whole
machine, potentially for the duration of the full gate. The operator must be
warned before the separately authorized activation. A crash can intentionally
leave the machine offline until exact recovery is authorized and completed.

In return, the same-entry gate and rehearsal can execute without trusting a
Python-only barrier, including when native transport code is present. The proof
remains configuration- and lifecycle-based, preserves the contact-evidence
taxonomy, and does not promote synthetic behavior to live-provider evidence.

## Explicit non-authorization and current result

This ADR and its repository change are design/documentation only. They do not
authorize or perform firewall inspection, rule creation/removal, elevation,
service or profile queries, Job Object activation around the gate, network or
source access, live raw/private access, `M:` access, dependency changes, an
IR-R1 freeze, review JSON, runtime/user authority, IR-A1, Checkpoint 3C, or a
later phase.

No boundary was activated, no external connectivity probe was made, no host
state was inspected or changed, and neither host-boundary nor IR-R1
source/network Tier 1 authority was created or consumed. The selected host-wide,
elevated, persistent-store rule lifecycle is outside current IR-S1 authority and
is not a completed IR-S1 proof.
