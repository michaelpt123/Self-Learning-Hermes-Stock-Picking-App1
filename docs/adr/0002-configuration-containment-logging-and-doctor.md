# ADR 0002: Configuration, Containment, Logging, and Doctor

**Status:** Accepted; Checkpoint 1B formally accepted August 25, 2026
**Original decision date:** August 21, 2026

**Amendment record:** Hardened August 21 and August 22, 2026; corrected after independent review on August 24, 2026; independently approved and formally accepted on August 25, 2026.

## Context

MRIE needs a deterministic runtime foundation that preserves its permanent local boundary before any database, data acquisition, or research functionality is allowed. Configuration, paths, logs, and diagnostics must therefore fail closed and remain independently testable.

## Decision

### Configuration

- `config/base.yaml` is the committed, non-secret base configuration.
- Pydantic Settings validates the composed configuration.
- Only `MRIE_`-prefixed environment variables may override governed fields.
- An optional `.env` may be loaded only from the project root; upward search and external `.env` files are prohibited. The entry and every existing component are inspected without following before existence or content is checked. A symbolic link, hardlink, junction, reparse point, non-regular file, external resolution, or unverifiable entry fails closed as a settings error.
- Dotenv interpolation is explicitly disabled. Any `${...}` syntax is rejected rather than expanded, and only the documented MRIE-prefixed assignment keys are accepted. Non-MRIE and unsupported keys fail closed without echoing file values.
- Precedence is explicit or CLI values, then `MRIE_` process environment values, then the root `.env`, then `config/base.yaml`, then code defaults.
- Credentials and secrets are not configuration fields. Diagnostic output and settings representations are recursively redacted.

### Project root and paths

- The production root is exactly `C:\Projects\Market Rotation Intelligence Engine`.
- Production discovery requires `AGENTS.md`, `pyproject.toml`, and `docs/ARCHITECTURE_BLUEPRINT.md`. Each marker must be a real, regular, safely inspected in-root file; a missing, linked, reparse-backed, external, non-regular, inaccessible, or ambiguous marker fails closed without reading a target.
- Runtime paths may not escape the root. Existing components are inspected without following a suspected reparse point.
- Comparisons are Windows case-insensitive and drive-aware.
- Relative paths are preferred. Absolute paths are accepted only inside the root.
- Parent-directory traversal, another drive, UNC paths, resolved escapes, symlinks, junctions, and other reparse points are rejected.
- Governed text and byte reads use one centralized boundary. It preserves the identity established during component inspection, compares that snapshot with the pre-open path and opened descriptor, and on Windows obtains the normalized final path directly from the opened handle before content is read. This handle-bound containment check rejects an ancestor directory moved outside MRIE and replaced by a junction even when the file identity remains unchanged. File identity and mutation are checked again after reading. UTF-8 text decoding is strict. Required missing files, inaccessible files, ambiguous metadata, identity changes, external handle paths, and descriptor-close failures fail with `GovernedFileError` and no content is returned to the caller.
- Generic bounded validation remains separate so tests can use isolated temporary roots without weakening the production-root rule.

### Logging

- MRIE uses the Python standard-library logging framework.
- Human-readable Rich-compatible console output is optional.
- Optional project-local file logs use rotating JSON Lines with aware UTC ISO-8601 timestamps.
- Structured records contain `timestamp`, `level`, `logger`, `event`, and `message`, with `run_id` when available.
- Nested keys resembling secret, token, password, API key, credential, private key, or authorization fields and obvious bearer values are redacted recursively.
- `.env` contents must never be logged. Logging configuration failures are explicit, not silent.
- Generated logs remain ignored by Git.

### Doctor

- `mrie doctor` is a read-only engineering diagnostic with human and JSON output.
- Doctor does not repair, install, migrate, delete, download, create a database, or populate data.
- A failed check produces a nonzero exit. Results use `PASS`, `WARN`, `FAIL`, and `INFO` statuses.
- Doctor inspects only explicit project-local paths and Git state in the MRIE root; it does not inspect parent or sibling directories.
- Doctor's recursive scan uses non-following metadata inspection before descent, excludes `.git`, `.venv`, and known generated caches, reports runtime reparse entries through `root.runtime_reparse`, and reports permission or inspection failures through `root.scan` rather than claiming an empty scan.
- Configuration-text path checks use drive-aware, case-insensitive path-component containment; a sibling path that merely shares the root's text prefix is external.
- Doctor validates every governed input through `files.governed_safe`. Lock bytes, the Phase 1A manifest, `.env.example`, `config/base.yaml`, and `CURRENT_PHASE.md` are never hashed, parsed, or scanned through ordinary file reads; an unsafe input produces `FAIL` and a nonzero exit.

## Alternatives considered and rejected

- **Implicit Pydantic upward `.env` discovery:** rejected because it could cross the project boundary.
- **Unrestricted absolute paths:** rejected because they could introduce runtime dependencies on other projects or drives.
- **Following links before validation:** rejected because the target might already be outside the governed root.
- **Dotenv interpolation:** rejected because it would allow an unprefixed host variable to influence MRIE indirectly.
- **Per-caller file validation:** rejected because duplicated inspection could drift and permit one doctor reader to bypass the governed boundary.
- **Third-party structured-logging framework:** rejected because the standard library is sufficient at this checkpoint.
- **A self-healing doctor command:** rejected because diagnostics must not silently mutate the engineering foundation.
- **Database-backed configuration or health checks:** rejected because database creation belongs to a later, unauthorized checkpoint.

## Consequences

Invalid identity, linked or unsafe markers, external paths, reparse components, unsafe configuration sources, scan failures, and malformed settings stop execution clearly. File logging creates only its configured local log directory and only when explicitly enabled. The doctor can be used in local verification without changing project state.
