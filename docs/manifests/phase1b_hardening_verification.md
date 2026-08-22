# MRIE Phase 1B Hardening Verification Manifest

**Date:** August 21, 2026
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`
**Checkpoint:** Phase 1 — Checkpoint 1B hardening only
**Accepted Checkpoint 1B commit:** `9a3d99fd257d23f3be6ae156be56cb66af838fa1`
**Package version:** `0.1.0a0`
**Lockfile SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`
**Settings fingerprint:** `78E8ACB6860DAA317A650FEB197B27E613BD9EF74BC8C3CF3F0701AD51FD2402`

This manifest contains no secrets.

## Defect and remediation

Independent review identified that the exact lexical root `.env` path could be a symbolic link to an external file. The prior loader called link-following `is_file()` and `dotenv_values(path)` after only a lexical equality check. The defect was reproduced by the review only in isolated synthetic temporary directories; no external project or user-data file was accessed.

The hardening patch:

- inspects every existing `.env` component and the file entry with non-following `lstat` before checking existence or reading;
- accepts an absent `.env` and a real in-root regular `.env` only;
- converts links, junctions, reparse points, non-regular files, external resolution, and inaccessible or ambiguous entries into `SettingsError` before dotenv parsing;
- validates `AGENTS.md`, `pyproject.toml`, and `docs/ARCHITECTURE_BLUEPRINT.md` as real, regular, safely resolved in-root files without reading a linked target;
- replaces recursive artifact discovery with an explicit non-following scanner that reports reparse entries and inspection errors and never descends into `.git`, `.venv`, generated caches, links, junctions, or other reparse directories;
- makes data absence fail closed when a scan error or runtime reparse entry prevents complete inspection; and
- replaces raw root-string-prefix matching with drive-aware, case-insensitive path-component containment so sibling-prefix, other-drive, and UNC paths fail.

## Affected functions

- `mrie.paths.inspect_existing_components`
- `mrie.paths.inspect_regular_file`
- `mrie.paths.validate_project_root`
- `mrie.paths.find_project_root`
- `mrie.settings.load_settings`
- `mrie.doctor.scan_project_tree`
- `mrie.doctor.collect_checks`
- `mrie.doctor._configuration_has_external_path`

## Test evidence

Focused tests cover normal and absent root `.env` behavior; explicit external `.env` refusal; simulated and real file-link behavior; proof that dotenv parsing is not called for a simulated reparse; inaccessible `.env`; normal, missing, non-regular, linked, reparse-backed, externally resolved, and inaccessible markers; normal and failed recursive scans; simulated reparse non-traversal; artifact detection; component-aware path-text containment; doctor failure propagation; and read-only behavior.

The Windows-only real-junction test created a directory junction and its target exclusively within a pytest temporary directory by using `cmd.exe /c mklink /J`. It passed: Python 3.12 identified the junction as a reparse entry, containment rejected it, the scanner did not descend into it, and the synthetic artifact behind the junction was not inspected.

Three optional real file- or directory-symbolic-link tests were skipped because this Windows account lacks symbolic-link privilege (`WinError 1314: A required privilege is not held by the client`). The required non-skipped simulated `.env`, marker, and directory-reparse tests passed, and the real directory-junction test passed.

## Doctor inventory

Doctor produced 28 stable checks:

`root.exact`, `root.markers`, `root.reparse`, `python.executable`, `python.version`, `git.root`, `git.branch`, `git.remote`, `git.gitlink`, `git.worktree`, `git.status`, `file.pyproject`, `file.lock`, `lock.sha256`, `config.valid`, `config.paths`, `config.reparse`, `ignore.env`, `ignore.venv`, `ignore.data`, `root.runtime_reparse`, `root.scan`, `data.absent`, `directories.required`, `secrets.examples`, `phase.current`, `git.remote_confirmed`, and `config.runtime_paths`.

Normal development-tree result: 27 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for Git working-tree status. Overall status: `PASS`. The report identified Checkpoint 1B and tool version `0.1.0a0`.

## Quality verification

| Command or check | Outcome |
| --- | --- |
| `.venv\Scripts\python.exe -m pip check` | Passed; no broken requirements |
| pytest with statement and branch coverage | Passed; 80 passed, 3 privilege-limited file/directory-symlink tests skipped |
| Statement coverage | 94.13% (593 of 630 statements) |
| Branch coverage | 90.28% (130 of 144 branches) |
| Combined coverage | 93.41% |
| `.venv\Scripts\ruff.exe check .` | Passed |
| `.venv\Scripts\ruff.exe format --check .` | Passed |
| `.venv\Scripts\python.exe -m mypy src tests` | Passed in strict mode; no issues in 17 source files |
| Module help and version | Passed |
| Console help and version | Passed |
| Module doctor human and JSON | Passed; JSON parsed and included both new scan checks |
| Console doctor human and JSON | Passed; JSON parsed and included the runtime-reparse check |
| `scripts\check.ps1` | Passed |

## Boundary confirmations

- `pyproject.toml` and `requirements.lock` are unchanged.
- No package was installed, removed, upgraded, or resolved.
- No network was used.
- No DuckDB, WAL, Parquet, Arrow, Feather, or market-data artifact was created in MRIE.
- No database, migration, schema, data registry, vendor, adapter, API, feature, rotation calculation, score, model, dashboard, alert, scheduled task, brokerage connection, or trading capability was created.
- No external project or external-project data was accessed; only the user-supplied hardening attachment was read under the explicit attachment exception.
- Checkpoint 1C remains unauthorized.

## Assumptions and unresolved concerns

- Windows comparisons remain intentionally case-insensitive and drive-aware.
- Synthetic temporary paths model external boundaries without containing real external-project data.
- Real file-symbolic-link creation cannot be exercised by this account because Windows returned `WinError 1314`; non-skipped simulated reparse tests and the real junction test cover the required detection paths. This is the only known verification limitation and does not block the patch.
