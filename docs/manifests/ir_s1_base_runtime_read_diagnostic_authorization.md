# IR-S1 Configured Base-Runtime Read Diagnostic — Authorization

**Decision date:** `2026-10-16`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Tier:** `TIER_1 / READ_ONLY_OUTSIDE_ROOT_QUERY`
**Authorization state:** `SEPARATELY_AUTHORIZED / UNQUERIED / AUTHORITY_NOT_CONSUMED`
**Controlling commit:** `8a57b1d71ffbb2663479ab373d7cff81730c4d24`
**Controlling parent:** `53156e2930ba9081f8f68738a925cd6c5e28e2d1`
**Controlling tree:** `55910c507d925e0d7124e5f347d5e55d0cf901ef`
**Candidate 78 outcome:** 18,869 bytes / SHA-256 `0303912E1A776374A626A73534A6D0FDB086E0A99D70498297A606955BC80F29`
**Project-local virtual-environment configuration:** 345 bytes / SHA-256 `26521AC98055E689282DBABF1C682DBD6972F479470EE2B976C7815191A5CAC2`
**Exact external target:** `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`
**Permitted contact:** `ONE_METADATA_QUERY / CONDITIONAL_ONE_CONTENT_READ / NO_EXECUTION`
**Runtime effect:** `NONE_AUTHORIZED`

## Rule 8 decision

After Candidate 78's failed attempt was recorded and committed, root-confined
static analysis established that the project-local virtual environment contains
only launchers and delegates to a configured base CPython runtime outside the
MRIE root. The controlling Candidate 78 disposition remains
`ROOT_CAUSE_NOT_VERIFIED`: retained evidence establishes launcher exit 103 and
the unavailable-path message, but it does not establish why the delegated
runtime was unavailable.

The assistant then presented exactly one bounded action:

- Tier 1, read-only configured base-runtime availability diagnosis;
- bound to the controlling commit, tree, Candidate 78 outcome, and exact
  project-local `pyvenv.cfg` identity above;
- authorization recording, clean committed preflight, one exact outside-root
  file query, outcome recording, two documentation commits, and mandatory stop;
- exact target
  `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`;
- metadata only plus a conditional content read for SHA-256;
- authority consumption at first outside-root metadata or content query; and
- explicit exclusion of execution, repair, dependency or environment changes,
  broader enumeration, Candidate 79, and every other external or irreversible
  action.

The user replied exactly `continue`. Under Operating Model Rule 8, that reply
authorizes only this exact action. It does not authorize a query of any sibling,
parent, DLL, registry key, environment variable, process, service, alternate
interpreter, or other outside-root object. It does not authorize execution of
the target.

## Evidence basis and bounded purpose

The exact project-local `.venv\pyvenv.cfg` is:

```text
home = C:\Users\Michael\AppData\Local\Programs\Python\Python312
include-system-site-packages = false
version = 3.12.10
executable = C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe
command = C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe -m venv C:\Projects\Market Rotation Intelligence Engine\.venv
```

It contains no quote before the configured executable path. The project-local
`.venv` contains `Scripts\python.exe` and `Scripts\pythonw.exe` launchers
but no project-local base interpreter or `python312.dll`. The accepted runtime
trust boundary explicitly classifies the installed base CPython runtime to
which the virtual environment delegates as a trusted host assumption.

Candidate 78's exact diagnostic retained child exit 103 and nested child stderr
reporting:

```text
No Python at '"C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe'
```

Removing the launcher's displayed leading double quote yields the exact
`pyvenv.cfg` executable value. These facts make availability of the exact
configured target the narrow next question. They do not establish whether the
target is absent, inaccessible, replaced by a non-regular object, or readable,
and they do not reclassify Candidate 78's root cause.

## Authorization-recording scope

Before external contact, exactly these four project-local documentation paths
may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. this new authorization record; and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must be verified with root-confined static text, byte-hash, Git, and
whitespace checks and committed once. The committed authorization state must be
clean before the external query.

## Exact query algorithm

After the clean authorization commit and root-confined identity preflight:

1. retain a timestamp immediately before the first outside-root operation;
2. issue one non-enumerating `lstat`-equivalent metadata query against only
   `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`;
3. capture success or the exact error class/code/message;
4. if and only if metadata establishes a direct regular file and not a symbolic
   link, open that same exact file read-only once, read its bytes, and compute
   its byte length and SHA-256;
5. capture a terminal timestamp; and
6. perform no further outside-root operation.

The terminal classifications are:

- `TARGET_ABSENT` for an exact not-found result;
- `METADATA_QUERY_FAILED` for another metadata-query failure;
- `TARGET_NOT_DIRECT_REGULAR_FILE` when metadata succeeds but the target is
  not a direct regular file;
- `CONTENT_READ_FAILED` when a direct regular file cannot be read completely;
  or
- `TARGET_DIRECT_REGULAR_FILE_READ` with exact bytes and SHA-256.

No classification authorizes execution or repair. The query must not enumerate
the target's parent, resolve or inspect siblings, follow a link, inspect
`python312.dll`, invoke Python, or inspect any other external state.

## Consumption and retry boundary

Tier 1 authority is consumed at the first metadata or content query on the
exact outside-root target. Once contact occurs, every terminal result closes
this diagnostic. There is no automatic retry, alternate API, workaround, or
expanded query after contact.

A tooling failure that is conclusively observed before any outside-root query
does not consume authority. In that one circumstance only, the identical query
may be dispatched again after the clean committed preflight is reconfirmed.
Ambiguity about whether contact occurred is terminal and must be recorded as
`CONTACT_AMBIGUOUS / AUTHORITY_TREATED_AS_CONSUMED`.

## Outcome-recording scope

After the terminal query result, no further external contact is permitted.
Exactly these four project-local documentation paths may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. new
   `docs/manifests/ir_s1_base_runtime_read_diagnostic_outcome.md`; and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must record the exact authorization commit and tree, timestamps, contact
and consumption state, metadata result, any exact error, and any permitted
content identity. One outcome documentation commit must then be created,
verified clean, and followed by a mandatory stop.

## Material effect

This action can establish only whether the exact configured base-runtime target
is absent, query-failed, non-regular, unreadable, or an exact readable file at
the diagnostic timestamp. Candidate 78 remains permanently retired. Candidate
79 is not created. No runtime, dependency, environment, source, candidate, or
evidence aggregate is changed.

## Explicit exclusions

This authorization excludes:

- executing the target or any Python launcher;
- rerunning, invoking, working around, repairing, or diagnosing Candidate 78
  by execution;
- parent-directory or sibling enumeration;
- querying a DLL, registry key, environment variable, process, service,
  firewall, policy store, scheduler, alternate interpreter, or any other
  outside-root object;
- changing `.venv`, dependencies, packages, configuration, source, tests,
  data, reports, logs, models, or evidence aggregates;
- tests, Doctor, `scripts/check.ps1`, a coordinator, a broker, or a rehearsal;
- network or source contact, protected-data access, `M:`, elevation,
  host-security mutation, deletion, migration, or another irreversible action;
- Candidate 79 preparation, acceptance, review, or execution;
- IR-R1, IR-A1, Checkpoint 3C, Phases 6–11, brokerage connectivity, an order,
  or a trade; and
- any action after the outcome commit in the same turn.

No later repair, rebinding, environment recreation, dependency installation,
candidate preparation, or execution is authorized. Each requires a separate
exact proposal and a new user decision.
