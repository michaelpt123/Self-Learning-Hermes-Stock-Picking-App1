# MRIE Phase 1B Review Corrections Verification Manifest

**Date:** August 24, 2026
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`
**Checkpoint:** Phase 1 — Checkpoint 1B corrections only
**Starting commit:** `396b3c73f218207205692bb16c698c29e8bc41d1`
**Package version:** `0.1.0a0`
**Lockfile SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`

This manifest preserves the rejected final-hardening commit and records the separate corrective work. It contains no secrets.

## Review findings remediated

Independent review rejected the prior patch with three findings:

1. **High — ancestor-swap race:** component inspection completed before a new `lstat` established the comparison baseline, allowing an inspected parent directory to be moved outside MRIE and replaced with a junction whose file retained the same identity.
2. **Medium — overbroad real-link skips:** four tests converted every symbolic-link creation `OSError` into a skip rather than limiting skips to the documented Windows privilege denial.
3. **Low — descriptor-close exception escape:** `os.close` failures could escape as raw `OSError` or mask a primary governed-read failure.

## Corrected governed-read design

- Regular-file inspection now returns both the safe resolved path and the exact file metadata established during inspection.
- The safe reader compares that inspection snapshot with the lexical path immediately before opening and then compares it with the opened descriptor.
- On Windows, `GetFinalPathNameByHandleW` obtains the normalized final DOS or UNC path from the already-open descriptor. The path must remain component-contained by the governed root before `os.read` is called.
- Because the check is bound to the open handle, moving the inspected directory outside MRIE and replacing its former location with a junction is rejected even when the moved file retains the same device, file index, type, and link count.
- Descriptor and lexical-path identity and content metadata are still checked after reading and before bytes are returned.
- A descriptor-close failure after an otherwise successful read becomes `GovernedFileError`. A close failure during an existing failure does not mask the primary exception.
- No dependency was added.

## Corrected test policy and regression coverage

- `skip_windows_symlink_privilege_error` skips only when Windows reports `WinError 1314`; every other `OSError` is re-raised and fails the test.
- A non-skipped test proves an unexpected symbolic-link creation error is not converted into a skip.
- A real Windows junction regression moves an already inspected directory outside the synthetic project root, creates a junction at its prior location, retains the governed file's identity, and verifies the opened-handle containment check rejects it before any content read.
- Windows extended DOS, UNC, and ordinary handle-path normalization are covered.
- An oversized or ambiguous handle-path result fails closed.
- Descriptor-close failure normalization and primary-error preservation are covered.

The four optional real symbolic-link tests skipped only because Windows returned `WinError 1314: A required privilege is not held by the client`. Real Windows junction tests, including the new post-inspection ancestor replacement, passed without administrator access.

## Final quality verification

| Command or check | Outcome |
| --- | --- |
| `scripts\check.ps1` | Passed, including separate 90% statement and branch gates |
| `.venv\Scripts\python.exe -m pip check` | Passed; no broken requirements |
| pytest with statement and branch coverage | Passed; 118 passed, 4 privilege-limited symbolic-link tests skipped |
| Statement coverage | 94.73% (755 of 797 statements) |
| Branch coverage | 90.31% (177 of 196 branches) |
| Combined coverage | 93.86% (932 of 993 statements and branches) |
| `.venv\Scripts\ruff.exe check .` | Passed |
| `.venv\Scripts\ruff.exe format --check .` | Passed |
| `.venv\Scripts\python.exe -m mypy src tests` | Passed in strict mode |
| Module and console help, version, doctor human, and doctor JSON | Passed |

Doctor retains 29 stable checks and the normal result remains 28 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for Git working-tree status. Overall status is `PASS`; the report identifies Checkpoint 1B and version `0.1.0a0` and includes `files.governed_safe`.

## Boundary and scope confirmations

- `pyproject.toml` and `requirements.lock` are unchanged.
- No dependency was installed, removed, upgraded, or resolved.
- No network was used.
- No external project or real external-project data was accessed. The junction target and sentinel content existed only in a pytest temporary directory.
- No DuckDB, WAL, Parquet, Arrow, Feather, database, or market-data artifact was created.
- No database, migration, schema, data registry, vendor, adapter, API, feature, rotation calculation, score, model, dashboard, alert, scheduled task, brokerage connection, or trading capability was created.
- Checkpoint 1C remains unauthorized.

## Assumptions and unresolved concerns

- The production root and runtime remain Windows-specific as governed. Windows handle-path containment uses only the Python standard library and the operating-system `GetFinalPathNameByHandleW` API.
- Non-Windows isolated tests retain component, reparse, resolution, pre-open identity, descriptor identity, and post-read mutation checks; the Windows handle-path branch is exercised on the governed production platform.
- No unresolved finding from the August 24 rejection remains known after the corrective verification.
