# IR-S1 Base-Runtime Same-Entry Read Diagnostic — Authorization

**User decision date:** `2026-10-18`
**Governance recording timestamp:** `2026-10-18T08:29:19-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Tier:** `TIER_1 / READ_ONLY_OUTSIDE_ROOT_QUERY`
**Authorization state:** `SEPARATELY_AUTHORIZED / UNQUERIED / AUTHORITY_NOT_CONSUMED`
**Controlling clean commit:** `a0b1395546490b40f2d8d43b9d2088d6acba3866`
**Controlling parent:** `4ef81f92e5a1670854fb984881137a555e392861`
**Controlling tree:** `f8cbd64257fbd04994f4cd12397912417f98d7f8`
**Tool preparation commit:** `4ef81f92e5a1670854fb984881137a555e392861`
**Exact tool:** 10,054 bytes / SHA-256 `6E167A780E307ABB9ED03F013EFEA8E369BA49B32AFB795B42886825649A9DFC` / Git blob `b25b971646e18f352e8b1a4e734be3736e28ed40`
**Exact rehearsal evidence:** 40,064 bytes / SHA-256 `4ED30120381BADFB72447DDFD208746474E0062EB9773CD9542517EBDFA9AFAA`
**Exact external input root:** `C:\Users\Michael\AppData\Local\Programs\Python\Python312`
**Exact external target:** `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`
**Permitted contact:** `ONE_FILE_GETATTRIBUTES / CONDITIONAL_ONE_FILE_READALLBYTES / NO_EXECUTION`
**Runtime effect:** `NONE_AUTHORIZED`

## Rule 8 decision

The exact immutable Windows PowerShell `-File` entry point completed its
three-case project-local rehearsal and three fresh independent exact-byte
reviews returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. Operating Model
Rule 2 is therefore satisfied only for the exact tool identity above. The
completed rehearsal created no live authority and left `AUTHORIZED_QUERY`
dormant.

The assistant then presented exactly one bounded next action:

- Tier 1, one exact read-only outside-root diagnostic using the immutable
  rehearsed entry point;
- exact target
  `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`
  and exact input root
  `C:\Users\Michael\AppData\Local\Programs\Python\Python312`;
- one `System.IO.File.GetAttributes` call and, only if that result establishes
  a direct regular non-reparse, non-directory, non-device file, one
  `System.IO.File.ReadAllBytes` call followed by in-memory SHA-256;
- authorization recording and commit, fresh independent exact-byte review,
  one dispatch, terminal evidence capture, outcome recording and commit, clean
  verification, and mandatory stop;
- authority consumption at the first outside-root `File.GetAttributes` call,
  with every post-contact result terminal and no retry; and
- no elevation, enumeration, target execution, repair, alternate API or path,
  environment or dependency change, network/source access, protected-data
  access, `M:` access, Candidate 78 rerun, Candidate 79 activity, Doctor,
  tests, project gates, or other irreversible or Tier 1 action.

The user then replied exactly:

> continue

Under Operating Model Rule 8, that reply authorizes only the exact lifecycle
recorded here. It is not standing, reusable, retroactive, retry, workaround,
substitution, repair, successor-candidate, or later-step authority.

## Satisfied prerequisite and immutable entry point

The exact committed entry point is:

`C:\Projects\Market Rotation Intelligence Engine\scripts\invoke_base_runtime_read_diagnostic.ps1`

It is ASCII/LF-only, 10,054 bytes, has SHA-256
`6E167A780E307ABB9ED03F013EFEA8E369BA49B32AFB795B42886825649A9DFC`,
and is Git blob `b25b971646e18f352e8b1a4e734be3736e28ed40`. Any tool-byte change invalidates
the completed Rule 2 prerequisite and this authorization target. No tool edit
is permitted.

Windows PowerShell 5.1.26100.9711 Desktop executed this same `-File` entry
three times against direct in-root disposable fixtures. The regular-file,
absent-file, and directory cases each exited 0 with empty stderr and returned
the expected terminal classifications. Their stdout identities are:

| Case | Bytes | SHA-256 | Classification |
| --- | ---: | --- | --- |
| Regular file | 1,082 | `31979723B3EE381A0E46504B6B7114858F0E8C67313B75FFCA48FB535F7F3A64` | `TARGET_DIRECT_REGULAR_FILE_READ` |
| Absent file | 4,070 | `0A3F8889B2239DB0A3C881E09D20D1C468C4C1CDFE587B9C578099D552508F0E` | `TARGET_ABSENT` |
| Directory | 920 | `34540A2AE606E88CADEE0B542CCF69EB02D76D1CF849F3BBDB15D7FBDB0F07C4` | `TARGET_NOT_DIRECT_REGULAR_FILE` |

The exact 40,064-byte captured rehearsal evidence has SHA-256
`4ED30120381BADFB72447DDFD208746474E0062EB9773CD9542517EBDFA9AFAA`.
Three fresh independent reviews each returned
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. The Rule 2 outcome was committed as
`a0b1395546490b40f2d8d43b9d2088d6acba3866`, with sole parent
`4ef81f92e5a1670854fb984881137a555e392861` and tree
`f8cbd64257fbd04994f4cd12397912417f98d7f8`.

## Authorization-recording scope

Before any outside-root contact, exactly these four project-local
documentation paths may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. this new authorization record; and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must be statically verified and committed once. The committed checkout
must be clean, the exact tool must equal its committed blob, and a fresh
independent read-only exact-byte review must return
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` before dispatch.

## Exact authorized command

The sole authorized command is:

```text
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\Projects\Market Rotation Intelligence Engine\scripts\invoke_base_runtime_read_diagnostic.ps1" -Mode AUTHORIZED_QUERY -TargetPath "C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe" -InputRoot "C:\Users\Michael\AppData\Local\Programs\Python\Python312"
```

The command must be dispatched once without elevation from the project root
using the same project-local Node-backed child-process path that successfully
dispatched the rehearsal. No ordinary sandbox-runner escalation, UAC, Windows
administrator elevation, shell substitution, alternate interpreter, or
alternate executable is authorized.

## Exact query algorithm

The exact immutable tool must:

1. validate the case-sensitive mode and require ordinal case-insensitive
   Windows-path equality with the hard-bound input-root and target literals
   before external contact;
2. require the target to be the direct child of the exact input root;
3. retain timestamps immediately before the metadata operation and at the
   terminal result;
4. call `System.IO.File.GetAttributes` exactly once against only the exact
   target;
5. if and only if returned attributes establish a non-reparse,
   non-directory, non-device object, call `System.IO.File.ReadAllBytes`
   exactly once against that same target and compute SHA-256 in memory; and
6. emit one compact JSON object to stdout with guards, attempt flags,
   classification, metadata or structured exception evidence, permitted
   content identity if obtained, timestamps, and caller-governed authority
   disposition.

The tool performs no directory enumeration, link resolution, target execution,
process launch, network operation, registry operation, environment mutation,
write, delete, setup, repair, or retry.

The terminal classifications are:

- `INPUT_GUARD_REJECTED` when validation stops before outside-root contact;
- `TARGET_ABSENT` for an exact not-found metadata result;
- `METADATA_QUERY_FAILED` for another metadata-query exception;
- `TARGET_REPARSE_POINT` when metadata reports a reparse point;
- `TARGET_NOT_DIRECT_REGULAR_FILE` for a directory or device;
- `CONTENT_READ_FAILED` when the conditional read fails;
- `CONTENT_HASH_FAILED` when hashing fails after a successful permitted read;
  or
- `TARGET_DIRECT_REGULAR_FILE_READ` with exact content bytes and SHA-256.

No classification authorizes execution, repair, inference beyond returned
evidence, or a later query.

## Dispatch and evidence contract

The dispatch wrapper may only start the exact command, retain the outer
dispatch and termination timestamps, and capture its exit code, signal or
spawn error, stdout, and stderr. It must preserve exact stdout and stderr byte
counts, SHA-256 values, and Base64, plus the parsed JSON when valid. It may not
inspect the target itself or invoke another external operation.

The authorization commit and tree, clean preflight, exact tool and blob
identity, exact command, dispatch metadata, raw streams, parsed terminal
result, operation counts, consumption state, and interpretation limits must be
preserved in the outcome record and append-only timeline. No extra tracked
evidence path is authorized.

## Consumption and retry boundary

The Tier 1 authority is consumed at the first attempted
`System.IO.File.GetAttributes` call against the exact outside-root target. Any
success or exception after that call is terminal and closes this action. A
conditional content read, when reached, is part of the same already-consumed
action and does not create another grant.

A conclusively proven process-start failure or `INPUT_GUARD_REJECTED` result
before outside-root contact does not consume authority. It must still be
recorded; this authorization provides no automatic redispatch. Any ambiguity
about whether the metadata call began is terminal and must be classified
`CONTACT_AMBIGUOUS / AUTHORITY_TREATED_AS_CONSUMED`. There is no retry,
alternate API, path, tool, entry point, or escalation after contact.

## Outcome-recording scope

After the sole terminal dispatch, no further outside-root contact is
permitted. Exactly these four project-local documentation paths may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. new
   `docs/manifests/ir_s1_base_runtime_read_diagnostic_same_entry_outcome.md`;
   and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must be statically verified, committed once, and verified clean. The
action then stops.

## Material effect

This action can establish only what the exact rehearsed .NET file APIs return
for the exact configured base-runtime target at the recorded time. If the
target is returned as a direct regular file and the conditional read succeeds,
the action can establish its exact byte length and SHA-256. An absent,
query-failed, reparse, non-regular, unreadable, or hash-failed result remains a
terminal bounded diagnostic outcome.

This action does not execute or approve the target, diagnose or repair the
Python environment, revive Candidate 78, create Candidate 79, produce runtime
proof, or complete Phase 3.

## Explicit exclusions

This authorization excludes:

- any second dispatch, retry, workaround, alternate API, alternate path,
  alternate interpreter, or alternate target;
- parent-directory or sibling enumeration, link traversal, DLL inspection,
  target execution, or any other outside-root read or query;
- ordinary sandbox-runner escalation, UAC, Windows administrator elevation,
  ACL, owner, SACL, service, process, registry, startup, scheduler, firewall,
  filter, BFE, profile, policy-store, or host-security action;
- `.venv` recreation, rebinding, repair, mutation, or dependency/package
  installation, removal, or update;
- Candidate 78 execution, diagnosis by execution, repair, or rerun;
- Candidate 79 preparation, freeze, review, acceptance, authorization, or
  execution;
- tests, Doctor, `scripts/check.ps1`, candidate behavior, a coordinator, a
  broker, another project script, compiler, or embedded compilation;
- network/source contact, DNS, socket, HTTP, Yahoo or another provider,
  protected-data access, `data/raw`, `data/private`, `M:`, storage work,
  migration, deletion, or another irreversible action;
- IR-R1, IR-A1, Checkpoint 3C, Phases 6–11, brokerage connectivity, a
  recommendation, an order, or a trade; and
- any work after the clean outcome commit in the same turn.

Every excluded or later action requires its own exact proposal and a new user
decision.
