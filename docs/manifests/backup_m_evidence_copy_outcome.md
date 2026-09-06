# Backup outcome — `EVIDENCE_BACKUP_COPY` to the `MRIE_SECURE` volume at `M:`

- **Disposition:** `COMPLETED / EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE / AUTHORITY_CONSUMED`
- **Authority:** [`backup_m_evidence_copy_authorization.md`](backup_m_evidence_copy_authorization.md) (Tier 1), under ADR 0011 Decision 7 as amended by the user's instruction to use `M:`
- **Executed:** September 6, 2026, 13:31:12–13:31:17 UTC, from a non-elevated Windows PowerShell `5.1.26100.9168` (Desktop) host with `git version 2.55.0.windows.5`
- **Tool:** `scripts/backup_evidence.ps1` at commit `0a49b40` — SHA-256 `689D46B14F15960FF62D75297E40926CCD42032D572482CF36C61A875E3198C1`, 22,329 bytes — the same bytes that passed the final in-root rehearsal and the confirmation review
- **Source state:** clean worktree at `HEAD` `0a49b402dcf8818cc20ecc3e2a13cbc410d54b8e` on `main`
- **Run id:** `evidence-backup-20260906T133112Z-0a49b40`
- **Destination:** `M:\Market Rotation Intelligence Engine\backups\evidence-backup-20260906T133112Z-0a49b40\` (created once; nothing pre-existing was read, changed, renamed, or deleted)

## Identity reconciled before the first write

| Fact | Observed | Required |
| --- | --- | --- |
| File system | `NTFS` | `NTFS` |
| Label | `MRIE_SECURE` | `MRIE_SECURE` |
| Health | `Healthy` | `Healthy` |
| Volume unique ID | `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\` | contains `{73d9852e-d279-4337-8375-6da66d762103}` |
| Partition GUID | `{73d9852e-d279-4337-8375-6da66d762103}` | equal |
| GPT disk GUID (disk 1) | `{95efed31-6b17-4f6c-b270-d16290a97db1}` | equal |
| Disk unique ID (informational) | `eui.0025384561419547` | carries `0025384561419547` — it did |
| Candidate directory | present, directory, not a reparse point | required |
| Candidate marker | 1,133 bytes, SHA-256 `A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18` | equal |

## Copy and verification

| Item | Result |
| --- | --- |
| `data\raw\yahoo` source inventory | 62 files, 918,622 bytes, aggregate SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B` under rule `path-sorted-upper` |
| Copied raw tree, re-hashed on the destination | 62 files, aggregate `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B` (equal) |
| Files copied and hash-verified | 75 (62 raw files, `data\warehouse\mrie.duckdb`, 12 `reports\review\*.zip`), 5,123,692 bytes; every copy re-hashed equal to its source; no overwrite |
| Git bundle | `repo\mrie-0a49b40.bundle`, 1,559,373 bytes, SHA-256 `221B1CEBFC18A1F4AAF80D41F9AC2D2CCD2F8F206BEC5409FE15D5A95BD59890`; `git bundle verify` passed |
| Recovery test (Blueprint §28) | cloned in-root under `reports\backup_rehearsal\restore-<run-id>` → `HEAD` `0a49b402dcf8818cc20ecc3e2a13cbc410d54b8e` (equal); copied raw tree re-read from `M:` → aggregate `E7D60135…` (equal); scratch clone removed |
| Replica manifest | `BACKUP_REPLICA.json` in the run directory (labels, scope, source `HEAD`, per-file and aggregate hashes, destination identity, provenance) |
| Result record | `reports\backup_evidence-backup-20260906T133112Z-0a49b40_result.json` (ignored path, preserved on disk), SHA-256 `805018318564C391AD02CD4D0537EAAE852B1FBCB5784B93EF7A510B5EAEBEC8` |

`data\private` was excluded. No network was used. The token was non-elevated.

## What happened on `M:` and what did not

Reads: volume, partition, and disk metadata by drive letter and disk number; the candidate directory's attributes; the candidate marker's size and bytes (hashed); the tool's own copied files for verification. Writes: `backups` beneath the candidate directory (created) and the run directory with its contents. The volume root was never enumerated; the `.dropbox.device` residue last observed by R4 was neither observed nor touched; no ACL, owner, attribute, or marker changed; nothing was deleted or renamed; no migration or cutover occurred. `M:` remains a `NONAUTHORITATIVE` candidate root and is now the designated backup medium; `C:\Projects\Market Rotation Intelligence Engine` remains sole authority.

## Process evidence

- In-root rehearsals: `rehearsal-20260906T131439Z` at tool commit `d4e3b6f` (result SHA-256 `95439824AF422546AF9B68DB7544A0E2A1076BCDB96CF368429E41BCD6B5596F`) and `rehearsal-20260906T132718Z` at the final tool bytes (result SHA-256 `B2840E19353A0E44D1A6062CC383AE8DF5C0E29073893F07375BABCCF62F4F6F`), both `COMPLETED` with identical inventory, copy, bundle, and recovery results. Their result JSONs are preserved under the ignored `reports\`; the disposable in-root copy trees were removed after the Run because `mrie doctor`'s `data.scope` check rejects any DuckDB file outside `data\warehouse`, and the copied `mrie.duckdb` inside each rehearsal tree tripped it.
- Independent review of tool commit `aba4930`: `FIX_THEN_RUN`, no P1, three P2 and seven P3, all applied at `0a49b40`.
- Confirmation review of `0a49b40`: `APPROVE_RUN`, with two P3 notes — a test assertion that depended on Windows PowerShell's JSON spacing (corrected in the commit that records this outcome) and the observation that `write_started` is set immediately before the first destination write, so a failure of that very first `New-Item` would report `PARTIAL_WRITE_STOPPED` with nothing written (did not occur).
- Tests: 9 passing in `tests/test_backup_evidence.py` under Windows PowerShell 5.1.

## Labels and limits

The copy is `EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE`. It is not a `SEALED_REPLICA`, is excluded from runtime fallback and publication, does not advance the hard-link finding or the parked relocation track, and remains provenance-bound to acquisition run `c3b-20260828-20260831t023624z-8bcd4e003943` (implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, corrected offline at `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`). The authorization is consumed; a further backup requires a new authorization record or a later standing refresh policy decided by the user.
