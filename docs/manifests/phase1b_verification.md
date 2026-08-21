# MRIE Phase 1B Verification Manifest

**Date:** August 21, 2026
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`
**Checkpoint:** Phase 1 — Checkpoint 1B — Configuration, Containment, Logging, and Doctor
**Accepted Checkpoint 1A commit:** `64eec6bf3894ca86237b2e0cdcc41f6eaf337e5d`
**Checkpoint 1B commit:** Created after this manifest is frozen; the commit cannot contain its own hash. Git `HEAD` and the completion report are authoritative.
**Lockfile SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`
**Settings fingerprint:** `78E8ACB6860DAA317A650FEB197B27E613BD9EF74BC8C3CF3F0701AD51FD2402`

This manifest contains no secrets.

## Environment and dependency contract

- Python: CPython 3.12.10, 64-bit
- Platform: Windows-11-10.0.26200-SP0
- Interpreter: `C:\Projects\Market Rotation Intelligence Engine\.venv\Scripts\python.exe`
- Package version: `0.1.0a0`
- `pyproject.toml`: unchanged from the accepted Checkpoint 1A baseline
- `requirements.lock`: unchanged from the accepted Checkpoint 1A baseline
- Package installation: unchanged; no package was installed, removed, upgraded, or resolved

## Configuration and logging contract

- Configuration sources, highest precedence first: explicit/CLI values; `MRIE_` process environment; root `.env`; root `config/base.yaml`; code defaults.
- Only the project-root `.env` is eligible; no upward or external search is performed.
- Every configured runtime path passed the fail-closed containment and reparse inspection layer.
- Secret-free settings fingerprint: SHA-256 over the stable, recursively redacted JSON representation.
- Console format: human-readable, Rich-compatible, with obvious bearer values redacted.
- File format: rotating UTF-8 JSON Lines with UTC ISO-8601 timestamps, required structured fields, optional `run_id`, and recursive redaction.
- File logging default: disabled; the local log directory is created only when explicitly enabled.

## Doctor verification

Doctor produced 26 stable checks: `root.exact`, `root.markers`, `root.reparse`, `python.executable`, `python.version`, `git.root`, `git.branch`, `git.remote`, `git.gitlink`, `git.worktree`, `git.status`, `file.pyproject`, `file.lock`, `lock.sha256`, `config.valid`, `config.paths`, `config.reparse`, `ignore.env`, `ignore.venv`, `ignore.data`, `data.absent`, `directories.required`, `secrets.examples`, `phase.current`, `git.remote_confirmed`, and `config.runtime_paths`.

- Human module command: passed
- JSON module command: passed and parsed
- Human console command: passed
- JSON console command: passed and parsed
- Doctor counts during development verification: 25 `PASS`, 0 `WARN`, 0 `FAIL`, 1 `INFO`
- Informational result: the working tree contained the intended Checkpoint 1B development changes
- Reported checkpoint: Checkpoint 1B
- Reported tool version: `0.1.0a0`
- Exit behavior: success and injected-failure paths passed
- Read-only behavior: tracked-file hashes were unchanged by doctor

## Quality verification

| Command or check | Outcome |
| --- | --- |
| `.venv\Scripts\python.exe -m pip check` | Passed; no broken requirements |
| `.venv\Scripts\python.exe -m pytest --cov=mrie --cov-report=term-missing --cov-fail-under=90` | Passed; 58 passed, 1 optional symlink test skipped |
| Combined statement and branch coverage | 93.87% |
| `.venv\Scripts\ruff.exe check .` | Passed |
| `.venv\Scripts\ruff.exe format --check .` | Passed |
| `.venv\Scripts\python.exe -m mypy src tests` | Passed in strict mode; no issues in 17 source files |
| Module help and version | Passed |
| Console help and version | Passed |
| Module doctor human and JSON | Passed |
| Console doctor human and JSON | Passed |
| `scripts\check.ps1` | Passed |

## Boundary verification

- Git root: exact authorized MRIE root
- Branch: `main`
- Remotes: none
- Gitlinks and submodules: none
- Worktrees: one, at the authorized root
- Database and market-data artifacts: no DuckDB, WAL, Parquet, Arrow, or Feather artifact exists outside `.venv`
- Network: not used during Checkpoint 1B implementation or verification
- External projects: none accessed; only the user-supplied Checkpoint 1B attachment was read under the explicit attachment exception
- Runtime external paths: none
- Unauthorized capabilities: no database, migration, schema, data source, adapter, API, feature, rotation calculation, score, model, dashboard, alert, scheduled task, brokerage connection, or trading capability was created

## Assumptions and concerns

- Windows comparison is intentionally case-insensitive and drive-aware.
- The non-skipped simulated reparse test exercises fail-closed detection without administrative privileges. The optional real-symlink test was skipped because this Windows account could not create a symlink; the production root and governed paths passed live reparse inspection.
- A commit cannot record its own final hash in a file it contains. The final Checkpoint 1B commit hash is therefore reported from Git after commit instead of embedded here.
- Checkpoints 1C and 1D remain unauthorized.
