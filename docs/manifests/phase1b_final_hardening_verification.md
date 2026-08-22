# MRIE Phase 1B Final Hardening Verification Manifest

**Date:** August 22, 2026
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`
**Checkpoint:** Phase 1 — Checkpoint 1B final hardening only
**Starting commit:** `dc8e43509cf8d292661ac8a91148a255f055f256`
**Package version:** `0.1.0a0`
**Lockfile SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`

This manifest contains no secrets.

## Defects and final policy

Independent review reproduced two residual defects using isolated synthetic temporary fixtures only. First, python-dotenv interpolation allowed `MRIE_ENVIRONMENT=${OUTSIDE_NAME}` to obtain a value from the unprefixed host variable `OUTSIDE_NAME`. Second, several doctor inputs could be opened with ordinary reads before complete governed link and reparse inspection.

The selected dotenv policy is deterministic and fail closed:

- python-dotenv is always called with `interpolate=False`;
- any `${` interpolation syntax in the root `.env` is rejected with `SettingsError`;
- only the documented `MRIE_` assignment keys are permitted;
- non-MRIE keys, unsupported MRIE keys, and assignments without values are rejected;
- direct documented `MRIE_` process-environment overrides retain their precedence; and
- dotenv values and file contents are excluded from errors and logs.

## Central governed safe-read design

`mrie.paths.safe_read_text` and `mrie.paths.safe_read_bytes` are the only Checkpoint 1B runtime and doctor content-read boundary. Before returning content they:

1. reject UNC input and parent traversal;
2. apply drive-aware, case-insensitive, component-aware lexical containment;
3. inspect the root, every existing component, and the final file without following;
4. reject symlinks, junctions, mount/reparse points, external resolution, hardlinks, non-regular files, missing required files, inaccessible files, and ambiguous inspection state;
5. open by descriptor and compare device, file identity, type, and link count before reading;
6. recheck path identity after opening; and
7. recheck descriptor/path identity and size, modification time, and change time after reading before returning bytes.

Text uses strict UTF-8 decoding. Failures use the narrow `GovernedFileError`. The boundary is read-only and adds no dependency.

Governed inputs covered are `AGENTS.md`, `pyproject.toml`, `docs/ARCHITECTURE_BLUEPRINT.md`, `requirements.lock`, `docs/manifests/phase1a_environment.md`, `docs/CURRENT_PHASE.md`, `config/base.yaml`, `.env.example`, and the optional root `.env`. Settings uses the boundary for `config/base.yaml` and `.env`. Doctor uses it for the lock hash, manifest-hash parsing, example-secret scan, configuration-path scan, current-phase parsing, and its complete governed-input inventory.

## Test evidence

Focused tests cover ordinary text and byte reads; optional and required missing files; parent traversal; absolute external, sibling-prefix, other-drive, and UNC paths; simulated file reparses; an optional real file symlink; a real Windows junction; non-regular and hardlinked files; inaccessible opens; before- and after-read identity mismatches; invalid UTF-8; dotenv precedence, disabled interpolation, indirect host-variable isolation, key policy, no-value assignments, and no content leakage; and doctor failure behavior for the lockfile, Phase 1A manifest, `.env.example`, base YAML, and current-phase file.

Doctor-specific tests prove that an unsafe lockfile is rejected before SHA-256, an unsafe manifest is rejected before regular-expression parsing, unsafe example/configuration files are rejected before scanning, external synthetic sentinels do not enter JSON, failures produce a nonzero exit, and the normal doctor remains read-only.

Both real Windows junction tests passed. One covers recursive scan non-traversal; the other covers governed `config/base.yaml` through a junction-backed directory. The targets and contents existed only under pytest temporary directories.

Four optional real symbolic-link tests skipped because Windows returned `WinError 1314: A required privilege is not held by the client`: the governed-file link, governed marker link, directory-symlink escape, and root `.env` link. Non-skipped simulated reparses and both real directory junctions passed.

## Doctor inventory

Doctor produces 29 stable checks:

`root.exact`, `root.markers`, `files.governed_safe`, `root.reparse`, `python.executable`, `python.version`, `git.root`, `git.branch`, `git.remote`, `git.gitlink`, `git.worktree`, `git.status`, `file.pyproject`, `file.lock`, `lock.sha256`, `config.valid`, `config.paths`, `config.reparse`, `ignore.env`, `ignore.venv`, `ignore.data`, `root.runtime_reparse`, `root.scan`, `data.absent`, `directories.required`, `secrets.examples`, `phase.current`, `git.remote_confirmed`, and `config.runtime_paths`.

Normal development-tree result: 28 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for Git working-tree status. Overall status: `PASS`. The report identifies Checkpoint 1B and version `0.1.0a0`.

## Final quality verification

| Command or check | Outcome |
| --- | --- |
| `scripts\check.ps1` | Passed, including separate 90% statement and branch gates |
| `.venv\Scripts\python.exe -m pip check` | Passed; no broken requirements |
| pytest with statement and branch coverage | Passed; 110 passed, 4 privilege-limited symbolic-link tests skipped |
| Statement coverage | 94.46% (716 of 758 statements) |
| Branch coverage | 90.76% (167 of 184 branches) |
| Combined coverage | 93.74% (883 of 942 statements and branches) |
| `.venv\Scripts\ruff.exe check .` | Passed |
| `.venv\Scripts\ruff.exe format --check .` | Passed; 34 files already formatted |
| `.venv\Scripts\python.exe -m mypy src tests` | Passed in strict mode; no issues in 18 source files |
| Module help, version, doctor human, and doctor JSON | Passed; JSON parsed and contained `files.governed_safe` |
| Console help, version, doctor human, and doctor JSON | Passed; JSON parsed and contained `files.governed_safe` |

## Boundary confirmations

- `pyproject.toml` and `requirements.lock` are unchanged.
- No dependency was installed, removed, upgraded, or resolved.
- No network was used.
- No DuckDB, WAL, Parquet, Arrow, Feather, database, or market-data artifact was created.
- No external project or real external-project data was accessed; only the explicitly supplied final-hardening attachment was read under the attachment exception.
- No database, migration, schema, data registry, vendor, adapter, API, feature, rotation calculation, score, model, dashboard, alert, scheduled task, brokerage connection, or trading capability was created.
- Checkpoint 1C remains unauthorized.

## Assumptions and unresolved concerns

- Windows comparisons remain intentionally case-insensitive and drive-aware.
- Python's device and file-index metadata is used for the practical before/after identity check; content is returned only when the opened handle and lexical path retain the inspected identity.
- Real file- and directory-symbolic-link creation cannot be exercised by this account because Windows returned `WinError 1314`; non-skipped simulated reparse tests and real junction tests cover the required rejection paths. This is the only known verification limitation.
