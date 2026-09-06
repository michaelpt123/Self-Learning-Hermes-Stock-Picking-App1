# Backup authorization — `EVIDENCE_BACKUP_COPY` to the `MRIE_SECURE` volume at `M:`

- **Tier:** 1 — a write outside the authorized root and the first read/write contact with `M:` since R4
- **Authorization date:** September 6, 2026
- **Authority:** the user's explicit instruction, given in answer to the backup-destination question, to put the backup on the `MRIE_SECURE` drive (`M:`). It amends ADR 0011 Decision 7 (which had excluded `M:`) and is recorded as an amendment in [`../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md`](../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md), in [`../CURRENT_PHASE.md`](../CURRENT_PHASE.md), and in [`../PROJECT_MEMORY.md`](../PROJECT_MEMORY.md).
- **Role change recorded:** `M:` becomes the designated backup medium while remaining a `NONAUTHORITATIVE` candidate root. `C:\Projects\Market Rotation Intelligence Engine` remains sole authority.
- **Status:** `EXECUTED / COMPLETED / AUTHORITY_CONSUMED` — the confirmation review of `0a49b40` returned `APPROVE_RUN`; the one Run completed on September 6, 2026 as `evidence-backup-20260906T133112Z-0a49b40` (see [`backup_m_evidence_copy_outcome.md`](backup_m_evidence_copy_outcome.md)). History: first in-root rehearsal `rehearsal-20260906T131439Z` at tool commit `d4e3b6f` passed (result JSON SHA-256 `95439824AF422546AF9B68DB7544A0E2A1076BCDB96CF368429E41BCD6B5596F`). Independent review of tool commit `aba4930` returned `FIX_THEN_RUN` (no P1; three P2: result-file refusal, Run-mode `-IncludePrivate`, record/tool identity-list mismatch; seven P3), and every finding was applied in the commit that carries this line. Final in-root rehearsal at the final tool bytes (`scripts/backup_evidence.ps1` SHA-256 `689D46B14F15960FF62D75297E40926CCD42032D572482CF36C61A875E3198C1`, 22,329 bytes): run `rehearsal-20260906T132718Z` under Windows PowerShell `5.1.26100.9168` (Desktop) with `git version 2.55.0.windows.5` — 62 raw files / 918,622 bytes reconciled to `E7D60135…` under `path-sorted-upper`, 75 files / 5,123,692 bytes copied and hash-verified, Git bundle 1,539,005 bytes SHA-256 `0364A581BC8CCAE05DFBA566E59985062D96E6879809107F4CD541C775F6D263` verified and recovery-cloned to `HEAD`, result JSON SHA-256 `B2840E19353A0E44D1A6062CC383AE8DF5C0E29073893F07375BABCCF62F4F6F`. A confirmation review of the final bytes precedes the one Run; no `M:` contact has occurred

## Exact destination

`M:\Market Rotation Intelligence Engine\backups\<run-id>\`, where `<run-id>` is `evidence-backup-<UTC timestamp>-<HEAD short SHA>`. The run directory is created once and never reused; the tool refuses to run if it already exists. Nothing is written at the volume root.

## Identity that must reconcile before any write

Required (each is a hard stop before any write if it does not reconcile):

- Volume `M`: file system `NTFS`, label `MRIE_SECURE`, health `Healthy`, and volume unique ID containing `{73d9852e-d279-4337-8375-6da66d762103}` (read through `Get-Volume`).
- Partition GUID `{73d9852e-d279-4337-8375-6da66d762103}` for the partition mounted at `M` (read through `Get-Partition`).
- GPT disk GUID `{95efed31-6b17-4f6c-b270-d16290a97db1}` for the disk hosting that partition (read through `Get-Disk`).
- The candidate directory `M:\Market Rotation Intelligence Engine` exists, is a directory, and is not a reparse point.
- The candidate marker `M:\Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json` exists, is 1,133 bytes, and has SHA-256 `A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18`.

Informational (recorded, not required): the disk `UniqueId` as reported by `Get-Disk`, expected to carry the Samsung EUI fragment `0025384561419547`.

Also required before any `M:` contact: the exact authorized root, a clean committed worktree, a non-elevated token (the tool refuses an Administrator token), no `-IncludePrivate`, and no caller-supplied run id (Run mode generates `evidence-backup-<UTC timestamp>-<HEAD short SHA>` itself).

Any mismatch, ambiguity, or unavailable fact stops before the first write. Stopping there does not consume this authority; the tool may be corrected and rerun.

## Permitted on `M:` under this record

- Reads: volume metadata for `M` (`Get-Volume`), partition and disk metadata for the disk hosting `M` (`Get-Partition`, `Get-Disk`); existence, type, size, and SHA-256 of the candidate marker; existence checks of the `backups` directory and the run directory; and re-reading files the tool itself wrote inside the run directory (copy hash verification, `git bundle verify`, the recovery clone's read of the bundle).
- Writes: creating `backups` beneath the candidate directory if absent; creating the run directory; writing the copied files, the Git bundle (including Git's own atomic temporary-file rename inside the run directory), and `BACKUP_REPLICA.json` inside it.

## Not permitted on `M:` under this record

Enumerating the volume root; reading, hashing, moving, or deleting `.dropbox.device` or any other volume-root entry; reading anything under the candidate directory other than the marker and the tool's own run directory; deleting, overwriting, or renaming anything pre-existing; changing any ACL, owner, attribute, or the marker; elevation; migration or cutover; making the candidate authoritative.

## Scope of the copy

| Source (relative to the authorized root) | Notes |
| --- | --- |
| `data\raw\yahoo\**` | 62 files, 918,622 bytes; aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B` (rule: SHA-256 over UTF-8 lines `FILE_SHA256  BYTE_COUNT  PROJECT_RELATIVE_POSIX_PATH\n` for every file including the one-shot marker, lines in ordinal path order, upper-case hex — the reading under which the recorded value reconciled in the September 6, 2026 rehearsal; the tool records the reconciled rule as `path-sorted-upper`) |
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
- **Consumption:** this authority is consumed at the first write on `M:` — creation of `backups` beneath the candidate directory if absent, otherwise creation of the run directory; the tool marks `write_started` immediately before that write. Failure before that point does not consume it.
- **Outcome:** `backup_m_evidence_copy_outcome.md` in this directory plus the tool's result JSON under `reports\`.

## Labels and limits

The copy is `EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE`. It is not a `SEALED_REPLICA`, does not advance the hard-link finding or the parked relocation track, is excluded from runtime fallback and publication, and remains provenance-bound to acquisition run `c3b-20260828-20260831t023624z-8bcd4e003943` (implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, corrected offline at `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`). ADR 0008 line 21 records the user's acceptance of licensing uncertainty for backups. This record authorizes nothing beyond the copy described here.
