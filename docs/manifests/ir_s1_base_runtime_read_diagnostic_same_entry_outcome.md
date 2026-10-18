# IR-S1 Base-Runtime Same-Entry Read Diagnostic — Outcome

**Outcome date:** `2026-10-18`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Tier:** `TIER_1 / READ_ONLY_OUTSIDE_ROOT_QUERY`
**Terminal classification:** `METADATA_QUERY_FAILED`
**Metadata error:** `System.UnauthorizedAccessException / HRESULT -2147024891 / ACCESS_DENIED`
**Content read:** `NOT_ATTEMPTED`
**Authority state:** `TIER_1_AUTHORITY_CONSUMED_AND_CLOSED`
**Retry state:** `PROHIBITED`
**Target execution:** `NOT_ATTEMPTED / NOT_AUTHORIZED`
**Runtime effect:** `NONE`
**Repair effect:** `NONE`

## Authorization anchor

The exact query was dispatched only after the authorization was committed,
the checkout was clean, and three fresh independent read-only exact-byte
review tracks each returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

| Item | Exact identity |
| --- | --- |
| Authorization commit | `22f59eda2988cce5130fd8bc2288742b8b6da1a7` |
| Authorization parent | `a0b1395546490b40f2d8d43b9d2088d6acba3866` |
| Authorization tree | `3d507bb29a2f49bb325f59edc03d298da30b6b20` |
| Authorization record | 11,884 bytes / SHA-256 `4E427C618AF855F122FBB3B4DF250B734E20FEE8ECC3B45BFA8DB8FC4830B7BE` |
| Authorized phase | 268,525 bytes / SHA-256 `EF3CF9416D4C9B78C80905DF065B07A9D168FD77530B469A2A48D00AB96FE850` |
| Authorization-updated memory | 381,214 bytes / SHA-256 `6FB8B825EED2C2956FA37D844A342005B4F9DC657E0D2E945583F4C9E8AC8C9E` |
| Authorization timeline | 804,985 bytes / SHA-256 `E2B567EAF6FAC81D3510F0064144C13E4E4698BF83FCACE65A0E75058A1D7C0E` |
| Immutable diagnostic tool | 10,054 bytes / SHA-256 `6E167A780E307ABB9ED03F013EFEA8E369BA49B32AFB795B42886825649A9DFC` / blob `b25b971646e18f352e8b1a4e734be3736e28ed40` |
| Rule 2 rehearsal evidence | 40,064 bytes / SHA-256 `4ED30120381BADFB72447DDFD208746474E0062EB9773CD9542517EBDFA9AFAA` |

The authorization commit changed exactly four documentation paths. Every
worktree byte equaled its committed blob and tracked Git status was empty
immediately before dispatch. The exact nine frozen Candidate 78 files also
matched their static-freeze identities.

## Exact command and dispatch

The sole authorized command was dispatched exactly once from
`C:\Projects\Market Rotation Intelligence Engine` without elevation:

```text
powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\Projects\Market Rotation Intelligence Engine\scripts\invoke_base_runtime_read_diagnostic.ps1" -Mode AUTHORIZED_QUERY -TargetPath "C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe" -InputRoot "C:\Users\Michael\AppData\Local\Programs\Python\Python312"
```

The Node-backed child-process dispatch returned PID `13308`, exit code `0`,
no signal, and no spawn error. Exit code zero means the diagnostic tool
successfully emitted its governed terminal JSON; it does not mean the metadata
query succeeded.

## Exact timing

| Event | America/New_York | UTC |
| --- | --- | --- |
| Root-confined clean preflight | `2026-10-18 09:16:10.726 GMT-4` | `2026-10-18T13:16:10.726Z` |
| Outer dispatch immediately before spawn | `2026-10-18 09:16:34.445 GMT-4` | `2026-10-18T13:16:34.445Z` |
| Tool before guard | `2026-10-18 09:16:34.6890896 GMT-4` | `2026-10-18T13:16:34.6890896+00:00` |
| Tool immediately before metadata query | `2026-10-18 09:16:34.7445499 GMT-4` | `2026-10-18T13:16:34.7445499+00:00` |
| Tool terminal result | `2026-10-18 09:16:34.7636796 GMT-4` | `2026-10-18T13:16:34.7636796+00:00` |
| Outer dispatch returned | `2026-10-18 09:16:35.242 GMT-4` | `2026-10-18T13:16:35.242Z` |
| Root-confined postflight | `2026-10-18 09:16:54.031 GMT-4` | `2026-10-18T13:16:54.031Z` |

The outer synchronous dispatch interval was 797 milliseconds. These timestamps
bound the attempted call and captured result; they do not establish why the
operating system or sandbox denied access.

## Exact terminal result

The compact stdout JSON reported:

| Field | Exact result |
| --- | --- |
| Schema | `mrie.base_runtime_read_diagnostic.v1` |
| Mode | `AUTHORIZED_QUERY` |
| Guard accepted | `true` |
| Metadata query attempted | `true` |
| Content read attempted | `false` |
| Classification | `METADATA_QUERY_FAILED` |
| Outer exception | `System.Management.Automation.MethodInvocationException` |
| Outer HRESULT | `-2146233087` |
| Inner exception | `System.UnauthorizedAccessException` |
| Inner HRESULT | `-2147024891` |
| Inner message | `Access to the path 'C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe' is denied.` |
| Tool authority field | `CALLER_GOVERNED_TIER_1_DISPOSITION_REQUIRED` |

The exact outer message was:

```text
Exception calling "GetAttributes" with "1" argument(s): "Access to the path 'C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe' is denied."
```

The tool captured the complete outer and inner message and exception text as
UTF-8 Base64 inside its raw stdout JSON.

## Exact raw streams

Standard output was exactly 3,588 bytes at SHA-256
`3536D92DA0AA4A674462FF6CF0A8199F4AD41C3F2B2A5CB3A030FA7BC682C928`.
Its complete raw Base64 is:

```text
eyJzY2hlbWEiOiJtcmllLmJhc2VfcnVudGltZV9yZWFkX2RpYWdub3N0aWMudjEiLCJtb2RlIjoiQVVUSE9SSVpFRF9RVUVSWSIsInRhcmdldFBhdGgiOiJDOlxcVXNlcnNcXE1pY2hhZWxcXEFwcERhdGFcXExvY2FsXFxQcm9ncmFtc1xcUHl0aG9uXFxQeXRob24zMTJcXHB5dGhvbi5leGUiLCJpbnB1dFJvb3QiOiJDOlxcVXNlcnNcXE1pY2hhZWxcXEFwcERhdGFcXExvY2FsXFxQcm9ncmFtc1xcUHl0aG9uXFxQeXRob24zMTIiLCJndWFyZEFjY2VwdGVkIjp0cnVlLCJtZXRhZGF0YVF1ZXJ5QXR0ZW1wdGVkIjp0cnVlLCJjb250ZW50UmVhZEF0dGVtcHRlZCI6ZmFsc2UsImJlZm9yZUd1YXJkVXRjIjoiMjAyNi0xMC0xOFQxMzoxNjozNC42ODkwODk2KzAwOjAwIiwiYXV0aG9yaXplZElucHV0Um9vdCI6IkM6XFxVc2Vyc1xcTWljaGFlbFxcQXBwRGF0YVxcTG9jYWxcXFByb2dyYW1zXFxQeXRob25cXFB5dGhvbjMxMiIsImF1dGhvcml6ZWRUYXJnZXRQYXRoIjoiQzpcXFVzZXJzXFxNaWNoYWVsXFxBcHBEYXRhXFxMb2NhbFxcUHJvZ3JhbXNcXFB5dGhvblxcUHl0aG9uMzEyXFxweXRob24uZXhlIiwiYmVmb3JlTWV0YWRhdGFVdGMiOiIyMDI2LTEwLTE4VDEzOjE2OjM0Ljc0NDU0OTkrMDA6MDAiLCJjbGFzc2lmaWNhdGlvbiI6Ik1FVEFEQVRBX1FVRVJZX0ZBSUxFRCIsImVycm9yIjp7ImV4Y2VwdGlvblR5cGUiOiJTeXN0ZW0uTWFuYWdlbWVudC5BdXRvbWF0aW9uLk1ldGhvZEludm9jYXRpb25FeGNlcHRpb24iLCJoUmVzdWx0IjotMjE0NjIzMzA4NywibWVzc2FnZSI6IkV4Y2VwdGlvbiBjYWxsaW5nIFwiR2V0QXR0cmlidXRlc1wiIHdpdGggXCIxXCIgYXJndW1lbnQocyk6IFwiQWNjZXNzIHRvIHRoZSBwYXRoIFx1MDAyN0M6XFxVc2Vyc1xcTWljaGFlbFxcQXBwRGF0YVxcTG9jYWxcXFByb2dyYW1zXFxQeXRob25cXFB5dGhvbjMxMlxccHl0aG9uLmV4ZVx1MDAyNyBpcyBkZW5pZWQuXCIiLCJtZXNzYWdlVXRmOEJhc2U2NCI6IlJYaGpaWEIwYVc5dUlHTmhiR3hwYm1jZ0lrZGxkRUYwZEhKcFluVjBaWE1pSUhkcGRHZ2dJakVpSUdGeVozVnRaVzUwS0hNcE9pQWlRV05qWlhOeklIUnZJSFJvWlNCd1lYUm9JQ2RET2x4VmMyVnljMXhOYVdOb1lXVnNYRUZ3Y0VSaGRHRmNURzlqWVd4Y1VISnZaM0poYlhOY1VIbDBhRzl1WEZCNWRHaHZiak14TWx4d2VYUm9iMjR1WlhobEp5QnBjeUJrWlc1cFpXUXVJZz09IiwiZXhjZXB0aW9uVGV4dFV0ZjhCYXNlNjQiOiJVM2x6ZEdWdExrMWhibUZuWlcxbGJuUXVRWFYwYjIxaGRHbHZiaTVOWlhSb2IyUkpiblp2WTJGMGFXOXVSWGhqWlhCMGFXOXVPaUJGZUdObGNIUnBiMjRnWTJGc2JHbHVaeUFpUjJWMFFYUjBjbWxpZFhSbGN5SWdkMmwwYUNBaU1TSWdZWEpuZFcxbGJuUW9jeWs2SUNKQlkyTmxjM01nZEc4Z2RHaGxJSEJoZEdnZ0owTTZYRlZ6WlhKelhFMXBZMmhoWld4Y1FYQndSR0YwWVZ4TWIyTmhiRnhRY205bmNtRnRjMXhRZVhSb2IyNWNVSGwwYUc5dU16RXlYSEI1ZEdodmJpNWxlR1VuSUdseklHUmxibWxsWkM0aUlDMHRMVDRnVTNsemRHVnRMbFZ1WVhWMGFHOXlhWHBsWkVGalkyVnpjMFY0WTJWd2RHbHZiam9nUVdOalpYTnpJSFJ2SUhSb1pTQndZWFJvSUNkRE9seFZjMlZ5YzF4TmFXTm9ZV1ZzWEVGd2NFUmhkR0ZjVEc5allXeGNVSEp2WjNKaGJYTmNVSGwwYUc5dVhGQjVkR2h2YmpNeE1seHdlWFJvYjI0dVpYaGxKeUJwY3lCa1pXNXBaV1F1RFFvZ0lDQmhkQ0JUZVhOMFpXMHVTVTh1WDE5RmNuSnZjaTVYYVc1SlQwVnljbTl5S0VsdWRETXlJR1Z5Y205eVEyOWtaU3dnVTNSeWFXNW5JRzFoZVdKbFJuVnNiRkJoZEdncERRb2dJQ0JoZENCVGVYTjBaVzB1U1U4dVJtbHNaUzVIWlhSQmRIUnlhV0oxZEdWektGTjBjbWx1WnlCd1lYUm9LUTBLSUNBZ1lYUWdRMkZzYkZOcGRHVXVWR0Z5WjJWMEtFTnNiM04xY21VZ0xDQkRZV3hzVTJsMFpTQXNJRlI1Y0dVZ0xDQlBZbXBsWTNRZ0tRMEtJQ0FnTFMwdElFVnVaQ0J2WmlCcGJtNWxjaUJsZUdObGNIUnBiMjRnYzNSaFkyc2dkSEpoWTJVZ0xTMHREUW9nSUNCaGRDQlRlWE4wWlcwdVRXRnVZV2RsYldWdWRDNUJkWFJ2YldGMGFXOXVMa1Y0WTJWd2RHbHZia2hoYm1Sc2FXNW5UM0J6TGtOb1pXTnJRV04wYVc5dVVISmxabVZ5Wlc1alpTaEdkVzVqZEdsdmJrTnZiblJsZUhRZ1puVnVZME52Ym5SbGVIUXNJRVY0WTJWd2RHbHZiaUJsZUdObGNIUnBiMjRwRFFvZ0lDQmhkQ0JUZVhOMFpXMHVUV0Z1WVdkbGJXVnVkQzVCZFhSdmJXRjBhVzl1TGtsdWRHVnljSEpsZEdWeUxrRmpkR2x2YmtOaGJHeEpibk4wY25WamRHbHZibUF5TGxKMWJpaEpiblJsY25CeVpYUmxaRVp5WVcxbElHWnlZVzFsS1EwS0lDQWdZWFFnVTNsemRHVnRMazFoYm1GblpXMWxiblF1UVhWMGIyMWhkR2x2Ymk1SmJuUmxjbkJ5WlhSbGNpNUZiblJsY2xSeWVVTmhkR05vUm1sdVlXeHNlVWx1YzNSeWRXTjBhVzl1TGxKMWJpaEpiblJsY25CeVpYUmxaRVp5WVcxbElHWnlZVzFsS1EwS0lDQWdZWFFnVTNsemRHVnRMazFoYm1GblpXMWxiblF1UVhWMGIyMWhkR2x2Ymk1SmJuUmxjbkJ5WlhSbGNpNUZiblJsY2xSeWVVTmhkR05vUm1sdVlXeHNlVWx1YzNSeWRXTjBhVzl1TGxKMWJpaEpiblJsY25CeVpYUmxaRVp5WVcxbElHWnlZVzFsS1E9PSIsImhhc0lubmVyRXhjZXB0aW9uIjp0cnVlLCJpbm5lckV4Y2VwdGlvblR5cGUiOiJTeXN0ZW0uVW5hdXRob3JpemVkQWNjZXNzRXhjZXB0aW9uIiwiaW5uZXJIUmVzdWx0IjotMjE0NzAyNDg5MSwiaW5uZXJNZXNzYWdlIjoiQWNjZXNzIHRvIHRoZSBwYXRoIFx1MDAyN0M6XFxVc2Vyc1xcTWljaGFlbFxcQXBwRGF0YVxcTG9jYWxcXFByb2dyYW1zXFxQeXRob25cXFB5dGhvbjMxMlxccHl0aG9uLmV4ZVx1MDAyNyBpcyBkZW5pZWQuIiwiaW5uZXJNZXNzYWdlVXRmOEJhc2U2NCI6IlFXTmpaWE56SUhSdklIUm9aU0J3WVhSb0lDZERPbHhWYzJWeWMxeE5hV05vWVdWc1hFRndjRVJoZEdGY1RHOWpZV3hjVUhKdlozSmhiWE5jVUhsMGFHOXVYRkI1ZEdodmJqTXhNbHh3ZVhSb2IyNHVaWGhsSnlCcGN5QmtaVzVwWldRdSIsImlubmVyRXhjZXB0aW9uVGV4dFV0ZjhCYXNlNjQiOiJVM2x6ZEdWdExsVnVZWFYwYUc5eWFYcGxaRUZqWTJWemMwVjRZMlZ3ZEdsdmJqb2dRV05qWlhOeklIUnZJSFJvWlNCd1lYUm9JQ2RET2x4VmMyVnljMXhOYVdOb1lXVnNYRUZ3Y0VSaGRHRmNURzlqWVd4Y1VISnZaM0poYlhOY1VIbDBhRzl1WEZCNWRHaHZiak14TWx4d2VYUm9iMjR1WlhobEp5QnBjeUJrWlc1cFpXUXVEUW9nSUNCaGRDQlRlWE4wWlcwdVNVOHVYMTlGY25KdmNpNVhhVzVKVDBWeWNtOXlLRWx1ZERNeUlHVnljbTl5UTI5a1pTd2dVM1J5YVc1bklHMWhlV0psUm5Wc2JGQmhkR2dwRFFvZ0lDQmhkQ0JUZVhOMFpXMHVTVTh1Um1sc1pTNUhaWFJCZEhSeWFXSjFkR1Z6S0ZOMGNtbHVaeUJ3WVhSb0tRMEtJQ0FnWVhRZ1EyRnNiRk5wZEdVdVZHRnlaMlYwS0VOc2IzTjFjbVVnTENCRFlXeHNVMmwwWlNBc0lGUjVjR1VnTENCUFltcGxZM1FnS1E9PSJ9LCJ0ZXJtaW5hbFV0YyI6IjIwMjYtMTAtMThUMTM6MTY6MzQuNzYzNjc5NiswMDowMCIsImF1dGhvcml0eURpc3Bvc2l0aW9uIjoiQ0FMTEVSX0dPVkVSTkVEX1RJRVJfMV9ESVNQT1NJVElPTl9SRVFVSVJFRCJ9
```

Standard error was exactly zero bytes at SHA-256
`E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`
and Base64 ``.

## Operation counts

| Operation | Count | Result |
| --- | ---: | --- |
| Exact-target `System.IO.File.GetAttributes` | 1 | `System.UnauthorizedAccessException / METADATA_QUERY_FAILED` |
| Exact-target `System.IO.File.ReadAllBytes` | 0 | `CONDITION_NOT_MET / NOT_ATTEMPTED` |
| Directory enumeration | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |
| Link resolution or traversal | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |
| Target execution | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |
| Other outside-root query | 0 | `NOT_AUTHORIZED / NOT_ATTEMPTED` |

The guard accepted the exact command. The metadata-attempt flag was set before
the one `File.GetAttributes` call. That call threw before returning attributes,
so no file type, reparse, directory, device, size, timestamp, or other metadata
was obtained. The conditional direct-regular-file predicate was not
established, and `File.ReadAllBytes` was not attempted.

## Evidence interpretation

This result establishes only that the exact rehearsed .NET metadata call did
not return attributes through this process at the recorded time and instead
returned `System.UnauthorizedAccessException`. It does not establish whether
the target exists, is absent, is a direct regular file, is a reparse point, is
readable through another mechanism, or can execute. It does not establish
whether access was denied by filesystem permissions, managed sandbox policy,
another host policy, or another cause.

No target byte length, content digest, file type, runtime identity, runtime
availability, or Python behavior was obtained. The result is not target
execution, environment diagnosis, repair evidence, Candidate 78 runtime proof,
a Candidate 79 correction, or successful Phase 3 proof.

## Consumption and closure

The first and only `System.IO.File.GetAttributes` call contacted the exact
outside-root target. The Tier 1 authority was therefore consumed at
`2026-10-18T13:16:34.7445499+00:00`. Under the authorization record, every
post-contact result is terminal. `METADATA_QUERY_FAILED` with
`System.UnauthorizedAccessException` closes the diagnostic.

There is no retry, elevation, alternate API, alternate path, target execution,
parent or sibling inspection, content read, repair, workaround, or expanded
query under this authority. No further outside-root contact occurred after the
terminal result.

## Root-confined postflight

After the terminal result, root-confined static checks established:

- HEAD remained authorization commit
  `22f59eda2988cce5130fd8bc2288742b8b6da1a7` with tree
  `3d507bb29a2f49bb325f59edc03d298da30b6b20`;
- tracked Git status remained empty before outcome recording;
- the immutable diagnostic tool remained 10,054 bytes at SHA-256
  `6E167A780E307ABB9ED03F013EFEA8E369BA49B32AFB795B42886825649A9DFC`
  and blob `b25b971646e18f352e8b1a4e734be3736e28ed40`;
- the authorization record remained 11,884 bytes at SHA-256
  `4E427C618AF855F122FBB3B4DF250B734E20FEE8ECC3B45BFA8DB8FC4830B7BE`;
- every one of the nine frozen Candidate 78 files remained exact; and
- no outcome record or other tracked file existed or changed before this
  authorized outcome-recording edit.

No test, Doctor, gate, candidate behavior, network/source access, protected
data, `M:`, environment or dependency change, elevation, host-security
operation, target execution, or other Tier 1 action occurred.

## Outcome-recording scope

After terminal contact, exactly these four project-local documentation paths
may change:

1. `docs/CURRENT_PHASE.md`;
2. `docs/PROJECT_MEMORY.md`;
3. this new outcome record; and
4. append-only `docs/timeline/PROJECT_TIMELINE.md`.

They must be statically verified, committed once, verified clean, and followed
by the mandatory stop.

## Terminal lifecycle

The base-runtime same-entry diagnostic is:

`METADATA_QUERY_FAILED / UNAUTHORIZED_ACCESS / NO_METADATA_RETURNED /
NO_CONTENT_READ / TIER_1_AUTHORITY_CONSUMED_AND_CLOSED /
NO_RUNTIME_EXECUTION / NO_REPAIR / NO_RETRY`.

The prior Node `lstat` diagnostic remains separately terminal, consumed,
closed, and non-repeatable. Candidate 78 remains:

`EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION /
MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED /
NO_TIER_1_AUTHORITY`.

No Candidate 79 exists or is authorized. Phase 3 remains incomplete because no
complete successful ordinary synthetic runtime proof exists.

## Explicit exclusions after outcome

This outcome creates no authority to:

- retry or vary either metadata query;
- request elevation or bypass the observed access boundary;
- execute the configured target or any Python launcher;
- enumerate the target directory, follow a link, or inspect another external
  object;
- repair, recreate, rebind, or mutate `.venv`;
- install, update, or remove Python or any dependency;
- change project code, tests, candidate behavior, data, or aggregates;
- run tests, Doctor, `scripts/check.ps1`, a coordinator, a broker, or another
  diagnostic;
- use network/source access, protected data, `M:`, host-security operations,
  storage work, migration, deletion, or another irreversible action;
- prepare, review, accept, authorize, or execute Candidate 79; or
- begin IR-R1, IR-A1, Checkpoint 3C, Phases 6–11, brokerage connectivity, an
  order, or a trade.

Any later diagnostic, permission change, environment repair, candidate
preparation, or execution requires a separately presented exact action and a
new user decision. This action stops after the outcome commit and clean
verification.
