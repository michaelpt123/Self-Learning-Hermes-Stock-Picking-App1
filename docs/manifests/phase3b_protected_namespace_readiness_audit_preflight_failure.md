# Phase 3B Protected-Namespace Readiness Audit — Preserved Pre-Host Failure

**Status:** `DATA_INSUFFICIENT / PRE-HOST / HOST-METADATA ATTEMPT UNCONSUMED`
**Audit ID:** `namespace-readiness-20260902t162935z-beed6386`
**Implementation:** `a08a9559fbde1c70fded9ad441b15a875fcade17`
**Authorization commit:** `e73d299e8db412eb30ca3c6166efb990bde9a37b`
**Execution-freeze commit:** `771b78ffb5af77d36326babb8a8e53b5bd6a069f`
**Result SHA-256:** `7F794DD014075973A3F970662F22F73DC2E6CC506818EDA79B7CB3AE963B06DC`
**Result body SHA-256:** `891CE50F33E36A0EB0FE4729FAF807CB7AE93577EB6C0E86C3192434E121779E`

## Outcome

The exact frozen command ran once on September 2, 2026. Source, test, proposal, authorization, and execution-freeze identities passed before native construction. The command returned one canonical stdout envelope with disposition `DATA_INSUFFICIENT`, reason `TOKEN_INFORMATION_SIZE_FAILED`, and Windows error 24 (`ERROR_BAD_LENGTH`). It completed from `2026-09-02T16:38:38.490381Z` through `2026-09-02T16:38:38.491383Z`.

The failure occurred during current-token preflight. `controller` is null and `observations` is an empty array. No `CreateFileW`, `NtCreateFile`, `GetDriveTypeW`, directory-security query, or other host-path operation occurred. Therefore none of `C:\`, `C:\Projects`, or the MRIE root was inspected by this invocation, and the one authorized host-metadata attempt remained unconsumed. Run mode performed no filesystem output; its exact stdout envelope was subsequently preserved through the separately authorized project-local governance-output path.

The canonical result is `reports/prototypes/phase3b-protected-namespace-readiness/namespace-readiness-20260902t162935z-beed6386/result.json`, 2,858 bytes. Its complete file SHA-256 and canonical body SHA-256 are recorded above and validate. It binds source SHA-256 `BEED6386F295F3D39B93425B37BFE9DDA2BCB455F6512C67EF8AF348990AD5C8`, focused-test SHA-256 `F5A3EECC3308D784FAA6184CFF15395298C80B6AA8212F26A5AD4863BFA6424A`, proposal SHA-256 `3B5DD481AF9FF1BD99F011ABC1FEAD16C0C2EEA58ED026549BEAE41C93C637AA`, authorization SHA-256 `39377BD779FDE56A44903A2675A847CE70D1C71133BBDD53B701F1CA35FEC027`, and execution-freeze SHA-256 `49897512C85069D170CC0491CBC34BC92F042ADE358F5CD5A6745F40FE77E186`.

## Root cause and bounded correction

A no-filesystem current-token diagnostic reproduced these first-call results:

| Token information class | Required bytes | Windows error |
| --- | ---: | ---: |
| `TokenUser` | 44 | 122 |
| `TokenGroups` | 436 | 122 |
| `TokenElevation` | 4 | 24 |
| `TokenIntegrityLevel` | 28 | 122 |

`TokenElevation` is fixed-size. Corrective implementation `164a4831a306ef874873baa806bf471a10f39182` queries it once into a non-null DWORD buffer, requires API success and an exact four-byte returned length, and retains the strict two-call `ERROR_INSUFFICIENT_BUFFER` contract for the variable-length classes. The corrected source and focused-test SHA-256 values are `6275A3735A6E36540E07AE2D9D3B60122B72836007C1E1425D708C1BC5510EE2` and `76CC247E678EEFB7D09F4B1797679522C5503E91FBFCD0D5EC5813086899FD19`. Fifty-one focused tests, Ruff, mypy, a current-token-only preflight, and two independent reviews passed without a host-path query.

This correction changes no path scope, handle right, output behavior, disposition rule, account, ACL, VHDX operation, dependency, or network boundary. It accessed no historical raw evidence or marker. Stage B and every excluded action remain unauthorized.
