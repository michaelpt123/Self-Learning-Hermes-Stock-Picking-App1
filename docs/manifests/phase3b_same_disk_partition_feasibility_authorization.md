# Phase 3B Same-Disk Partition Feasibility Authorization

**Authorization date:** September 2, 2026

**User context declaration:** "This entire computer is dedicated to this project. So, a partition or anything else does not bother me at all."

**User authorization:** "I authorize a design-only and non-mutating same-disk partition feasibility pass for Disk 0 and C:. It may inspect storage, shrink-capability, recovery, encryption, and security metadata read-only. No shrinking, partition creation, formatting, drive-letter assignment, ACL changes, elevation, historical evidence access, network access, or other host mutation is authorized."

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no implementation checkpoint is active

## Context classification

The statement that the entire computer is dedicated to MRIE is
`USER_DECLARED`. It changes the accepted operational tradeoff around sharing a
physical failure domain with Windows. It does not independently prove device
identity, exclusive use, backup sufficiency, recoverability, namespace
containment, safe shrink capacity, or authorization to mutate the system disk.

## Authorized action

One bounded, design-only, non-mutating feasibility pass may inspect, using the
current non-elevated token:

1. exact Disk 0, partition, `C:` volume, filesystem, capacity, free-space,
   health, device, and storage-management metadata;
2. the operating system's reported supported-size range and shrink-capability
   metadata for the existing `C:` partition;
3. EFI, Microsoft Reserved, Windows Recovery, boot/system, pagefile,
   hibernation, crash-dump, Volume Shadow Copy, and recovery-configuration
   metadata relevant to a future shrink;
4. BitLocker or Windows device-encryption status that is readable without
   elevation;
5. root-object, owner, DACL, reparse, alias, and current-token security metadata
   needed to evaluate whether a new partition would supply a separate protected
   NTFS namespace; and
6. collision metadata for a provisional future volume label `MRIE_SECURE`,
   drive-letter alias `M:`, and project path
   `M:\Market Rotation Intelligence Engine`, without creating or reserving any
   of them.

Unavailable, privilege-gated, ambiguous, internally inconsistent, or drifting
metadata must remain `DATA_INSUFFICIENT` or `NOT_READY`. The pass may evaluate
and document a possible architecture amendment, safe planning range, required
preconditions, and future gates. It may not implement or accept that amendment.

## Explicit exclusions

This authorization does not permit:

- shrinking, resizing, extending, moving, creating, deleting, initializing,
  partitioning, formatting, labeling, mounting, unmounting, or assigning a
  drive letter;
- running filesystem repair, optimization, consolidation, or an operation that
  requests an exclusive lock;
- changing an ACL, owner, SACL, inheritance flag, attribute, path, registry
  value, boot configuration, recovery configuration, BitLocker or device-
  encryption state, pagefile, hibernation, crash-dump setting, shadow copy,
  account, role, service, task, driver, or any other host object;
- elevation or an elevation request;
- enumerating directory children or opening outside-root file content;
- accessing, enumerating, hashing, copying, or changing historical raw
  evidence, the consumed acquisition marker, private MRIE artifacts, or another
  project;
- VHDX operations, network access, package installation, data acquisition,
  migration, cutover, Stage B, a replacement candidate, or Checkpoint 3B
  acceptance; or
- treating Disk 0, a future extent, `M:`, or any proposed root as authorized or
  operational MRIE storage.

## Completion boundary

The pass must preserve its exact observed facts, unavailable facts, assumptions,
threat-model effect, feasibility disposition, required safeguards, and
unchanged-host assertion in tracked project-local documentation. Its result can
support a later design amendment only. Any further inspection or any mutation
requires a fresh explicit authorization.
