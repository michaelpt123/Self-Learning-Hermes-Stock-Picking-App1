# IR-S1 Configured Base-Runtime Read Diagnostic — Outcome

**Outcome date:** `2026-10-16`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Tier:** `TIER_1 / READ_ONLY_OUTSIDE_ROOT_QUERY`
**Terminal classification:** `METADATA_QUERY_FAILED`
**Metadata error:** `Error / EPERM / operation not permitted`
**Content read:** `NOT_ATTEMPTED`
**Authority state:** `TIER_1_AUTHORITY_CONSUMED_AND_CLOSED`
**Retry state:** `PROHIBITED`
**Runtime effect:** `NONE`
**Repair effect:** `NONE`

## Authorization anchor

The query was issued only after the exact authorization recording was
committed and the committed root-confined preflight passed.

| Item | Exact identity |
| --- | --- |
| Authorization commit | `8a282284cdfd09a8ecf6c837f8efc6ee8359b33b` |
| Authorization parent | `8a57b1d71ffbb2663479ab373d7cff81730c4d24` |
| Authorization tree | `e14d44cc0778e3acd89bc6a20f33f1f19e8c2bc6` |
| Authorization record | 8,557 bytes / SHA-256 `170F35BB701EE283EDA6CC54F3A1D8871DB39E96AC1BE46AC7C58475AC8E3707` |
| Authorized phase | 262,842 bytes / SHA-256 `DC248798C48D21DA6328DC6BDD89029DE7FBD21FF1B72008F55FC2AABF48C9DF` |
| Authorization-updated memory | 373,618 bytes / SHA-256 `E4C4B6EEB37809182968778972C979CC49E629F54E272EE22699E43040B3DDA9` |
| Authorization timeline | 778,758 bytes / SHA-256 `2C7C52A4DEC99FDF50F145522B8F532D175BFDBD5BA2296FBEF5F4B38F742994` |
| Candidate 78 outcome | 18,869 bytes / SHA-256 `0303912E1A776374A626A73534A6D0FDB086E0A99D70498297A606955BC80F29` |
| Project-local `pyvenv.cfg` | 345 bytes / SHA-256 `26521AC98055E689282DBABF1C682DBD6972F479470EE2B976C7815191A5CAC2` |

The authorization commit changes exactly four documentation paths:
`docs/CURRENT_PHASE.md`, `docs/PROJECT_MEMORY.md`,
`docs/manifests/ir_s1_base_runtime_read_diagnostic_authorization.md`, and
append-only `docs/timeline/PROJECT_TIMELINE.md`. Its committed checkout was
clean on `main` before the query.

The preflight also reconciled all nine frozen Candidate 78 files against the
exact 1,176-byte ordered compact manifest at SHA-256
`C869CBF5636786FA15688A48E284A680DE21651021A60EA1C4607E4AF6BF26F6`.
No candidate, source, test, environment, dependency, aggregate, data, or
protected-data artifact changed.

## Exact authorized target and operation

The sole authorized outside-root target was:

```text
C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe
```

The sole attempted outside-root operation was one non-enumerating Node
`fs.lstat` metadata query against that exact literal path. No parent or sibling
directory was enumerated, no link was followed, no DLL or alternate runtime
was queried, and no executable was invoked.

The conditional content read was permitted only if metadata established that
the target was a direct regular file and not a symbolic link. Because the
metadata query failed, that condition was not met and no content read was
attempted.

## Exact timing

| Event | America/New_York | UTC |
| --- | --- | --- |
| Immediately before metadata query | `2026-10-16 21:46:51.960 GMT-4` | `2026-10-17T01:46:51.960Z` |
| Terminal result captured | `2026-10-16 21:46:51.961 GMT-4` | `2026-10-17T01:46:51.961Z` |

The elapsed wall-clock interval between those recorded timestamps is one
millisecond. The timestamps bound the API attempt; they do not establish when
or why the operating system or sandbox policy produced the failure.

## Exact terminal result

The captured result was:

```json
{
  "classification": "METADATA_QUERY_FAILED",
  "target": "C:\\Users\\Michael\\AppData\\Local\\Programs\\Python\\Python312\\python.exe",
  "metadataQueryAttempted": true,
  "contentReadAttempted": false,
  "error": {
    "name": "Error",
    "code": "EPERM",
    "message": "EPERM: operation not permitted, lstat 'C:\\Users\\Michael\\AppData\\Local\\Programs\\Python\\Python312\\python.exe'"
  },
  "beforeMetadataUtc": "2026-10-17T01:46:51.960Z",
  "terminalUtc": "2026-10-17T01:46:51.961Z",
  "authority": "TIER_1_AUTHORITY_CONSUMED_AND_CLOSED",
  "retry": "PROHIBITED"
}
```

Outside-root operation counts for this action are therefore:

| Operation | Count | Result |
| --- | ---: | --- |
| Exact-target metadata query | 1 | `EPERM / METADATA_QUERY_FAILED` |
| Exact-target content read | 0 | `NOT_ATTEMPTED` |
| Directory enumeration | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |
| Target execution | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |
| Other outside-root query | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |

## Evidence interpretation

This result establishes only that the exact metadata query did not return
metadata through the authorized API at the recorded time. It does not
establish whether the target exists, is absent, is a regular file, is a link,
is readable through another mechanism, or can execute. It does not establish
whether `EPERM` arose from filesystem permissions, sandbox enforcement,
another policy boundary, or another cause.

No byte length, digest, file type, timestamps, executable identity, or runtime
availability fact was obtained for the external target. Candidate 78's
controlling disposition therefore remains `RUNTIME_FAILURE_OBSERVED /
ROOT_CAUSE_NOT_VERIFIED / NO_CONFIRMED_P1_P2_P3_ASSIGNMENT /
DOWNSTREAM_DATA_INSUFFICIENT`.

The result is not runtime proof, a Candidate 79 correction, an environment
diagnosis, or permission to infer that the configured runtime is missing.

## Consumption and closure

The first and only metadata query contacted the exact outside-root target, so
the one-time Tier 1 authority was consumed at
`2026-10-17T01:46:51.960Z`. Under the authorization record, every terminal
result after contact closes the diagnostic. `EPERM` is terminal.

There is no retry, escalation, alternate API, direct execution, parent
inspection, sibling inspection, existence probe, content read, repair, or
workaround under this authority. No further outside-root contact occurred
after the terminal result.

## Outcome-recording scope

After terminal contact, exactly these four project-local documentation paths
may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. this new outcome record; and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must be verified with root-confined static text, byte-hash, Git, and
whitespace checks, committed once, verified clean, and followed by a mandatory
stop.

## Terminal lifecycle

The configured base-runtime diagnostic is:

`METADATA_QUERY_FAILED / EPERM / NO_METADATA_RETURNED / NO_CONTENT_READ /
TIER_1_AUTHORITY_CONSUMED_AND_CLOSED / NO_RUNTIME_EXECUTION / NO_REPAIR /
NO_RETRY`.

Candidate 78 remains:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`.

No Candidate 79 exists or is authorized.

## Explicit exclusions after outcome

This outcome creates no authority to:

- retry or vary the metadata query;
- request elevation or bypass the observed policy boundary;
- execute the configured target or any Python launcher;
- enumerate the target directory or inspect another external object;
- repair, recreate, rebind, or mutate `.venv`;
- install, update, or remove Python or any dependency;
- change project code, tests, candidate behavior, data, or aggregates;
- run tests, Doctor, `scripts/check.ps1`, a coordinator, a broker, or a
  rehearsal;
- use network/source access, protected data, `M:`, host-security operations,
  migration, deletion, or another irreversible action;
- prepare, review, accept, authorize, or execute Candidate 79; or
- begin IR-R1, IR-A1, Checkpoint 3C, Phases 6–11, brokerage connectivity, an
  order, or a trade.

Any later diagnostic, permission change, environment repair, candidate
preparation, or execution requires a separately presented exact action and a
new user decision. This action stops after the outcome commit and clean
verification.
