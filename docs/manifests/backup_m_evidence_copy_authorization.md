# Backup authorization — `EVIDENCE_BACKUP_COPY` to the `MRIE_SECURE` volume at `M:`

- **Tier:** 1 — a write outside the authorized root and the first read/write contact with `M:` since R4
- **Authorization date:** September 6, 2026
- **Authority:** the user's explicit instruction, given in answer to the backup-destination question, to put the backup on the `MRIE_SECURE` drive (`M:`). It amends ADR 0011 Decision 7 (which had excluded `M:`) and is recorded as an amendment in [`../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md`](../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md), in [`../CURRENT_PHASE.md`](../CURRENT_PHASE.md), and in [`../PROJECT_MEMORY.md`](../PROJECT_MEMORY.md).
- **Role change recorded:** `M:` becomes the designated backup medium while remaining a `NONAUTHORITATIVE` candidate root. `C:\Projects\Market Rotation Intelligence Engine` remains sole authority.
- **Status:** `AUTHORIZED / NOT_YET_EXECUTED` — execution requires the rehearsal and review below

## Exact destination

`M:\Market Rotation Intelligence Engine\backups\<run-id>\`, where `<run-id>` is `evidence-backup-<UTC timestamp>-<HEAD short SHA>`. The run directory is created once and never reused; the tool refuses to run if it already exists. Nothing is written at the volume root.

## Identity that must reconcile before any write

- Drive letter `M`, file system NTFS, label `MRIE_SECURE`, volume unique ID `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\` (the Basic Data partition GUID recorded at provisioning), on the Samsung 990 PRO with unique ID `eui.0025384561419547`.
- The candidate directory `M:\Market Rotation Intelligence Engine` exists and is a directory.
- The candidate marker `M:\Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json` exists, is 1,133 bytes, and has SHA-256 `A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18`.

Any mismatch, ambiguity, or unavailable fact stops before the first write. Stopping there does not consume this authority; the tool may be corrected and rerun.

## Permitted on `M:` under this record

- Reads: volume and partition metadata for `M` only; existence, type, size, and SHA-256 of the candidate marker; existence checks of the `backups` directory and the run directory.
- Writes: creating `backups` beneath the candidate directory if absent; creating the run directory; writing the copied files, the Git bundle, and `BACKUP_REPLICA.json` inside it.

## Not permitted on `M:` under this record

Enumerating the volume root; reading, hashing, moving, or deleting `.dropbox.device` or any other volume-root entry; reading anything under the candidate directory other than the marker; deleting, overwriting, or renaming anything; changing any ACL, owner, attribute, or the marker; elevation; migration or cutover; making the candidate authoritative.

## Scope of the copy

| Source (relative to the authorized root) | Notes |
| --- | --- |
| `data\raw\yahoo\**` | 62 files, 918,622 bytes; aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B` (rule: SHA-256 over sorted UTF-8 lines `FILE_SHA256  BYTE_COUNT  PROJECT_RELATIVE_POSIX_PATH\n` for every file, including the one-shot marker) |
| `data\warehouse\mrie.duckdb` | Migration 1 warehouse; copied as an opaque file, never opened |
| `reports\review\*.zip` | local review bundles of tracked files |
| Git bundle of all refs at the current `HEAD` | `git bundle create` from the clean committed tree |

Excluded: `data\private`, `.env*`, `.venv`, `logs`, caches, and everything else.

## Verification required in the same run

1. Per-file SHA-256 equality between every source file and its copy.
2. The aggregate inventory digest recomputed over the copied raw tree equals `E7D60135…`, with the file count and byte total matching.
3. `git bundle verify` succeeds and the bundle clones into a disposable in-root scratch directory under `reports\` whose `HEAD` equals the bundled `HEAD`; the scratch clone is then removed (Blueprint §28 recovery test).
4. `BACKUP_REPLICA.json` records labels, scope, source `HEAD`, per-file and aggregate hashes, timestamps, and the reconciled destination identity.

## Process requirements (OPERATING_MODEL.md, Tier 1)

- **Rehearsal:** the same entry point must first complete `-Mode Rehearse` against a disposable in-root destination under `reports\backup_rehearsal\`, exercising the copy, hashing, bundle, and recovery-test paths with no `M:` contact. The rehearsal output is preserved.
- **Review:** one independent review of the tool and its tests before execution.
- **Consumption:** this authority is consumed at the first write on `M:` (creation of the run directory). Failure before that point does not consume it.
- **Outcome:** `backup_m_evidence_copy_outcome.md` in this directory plus the tool's result JSON under `reports\`.

## Labels and limits

The copy is `EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE`. It is not a `SEALED_REPLICA`, does not advance the hard-link finding or the parked relocation track, is excluded from runtime fallback and publication, and remains provenance-bound to acquisition run `c3b-20260828-20260831t023624z-8bcd4e003943` (implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, corrected offline at `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`). ADR 0008 line 21 records the user's acceptance of licensing uncertainty for backups. This record authorizes nothing beyond the copy described here.
