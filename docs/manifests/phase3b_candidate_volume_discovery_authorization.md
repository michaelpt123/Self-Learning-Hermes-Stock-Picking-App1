# Phase 3B Candidate-Volume Discovery Authorization

**Authorization date:** September 2, 2026

**User authorization:** "please inspect the drives and choose what you think is best. You're on Sol Ultra now so just continue after you choose the best path"

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no implementation checkpoint is active

## Authorized action

One bounded, non-mutating host discovery-and-selection pass is authorized to:

1. inspect metadata for local disks, partitions, and volumes visible to the current non-elevated session;
2. inspect volume-root object and security metadata without enumerating children;
3. reconcile observable disk/volume identities, layout, aliases, filesystem, capacity, health, fixed/local status, OS/boot/system/recovery/pagefile/hibernation/crash-dump relevance, BitLocker status, Storage Spaces or other observable storage-management state, and data-presence indicators that do not require content access;
4. choose the strongest viable existing candidate or conclude that a create-new path is required;
5. record one exact selected candidate as a non-authoritative staging exception; and
6. continue with the design's R2 non-mutating target-safety and destination-readiness evaluation for that candidate when the discovery evidence is sufficient.

The discovery may use system storage-management interfaces and security-descriptor APIs. Failure, ambiguity, unavailable metadata, or a need for elevation must be reported as `DATA_INSUFFICIENT` or `NOT_READY`; it must not be bypassed.

## Explicit exclusions

This authorization does not permit:

- enumerating any drive or directory children;
- opening or reading file content outside the current authorized MRIE root;
- accessing, hashing, copying, or changing historical raw evidence, the consumed acquisition marker, private MRIE artifacts, or another project;
- elevation or a request for elevation;
- changing a disk, partition, volume, mount, drive letter, filesystem, label, BitLocker state, ACL, owner, attribute, account, role, service, task, driver, registry value, or any other host object;
- creating, deleting, shrinking, extending, formatting, mounting, unmounting, attaching, detaching, provisioning, or cleaning up a disk, volume, directory, VHDX, or other object;
- network access, package installation, data acquisition, migration, cutover, historical replication, Stage B, a replacement candidate, or Checkpoint 3B acceptance; or
- making the selected candidate authoritative or operational.

## Authority and completion boundary

The current MRIE root remains the sole authorized and authoritative root. A selected candidate is metadata-only planning state and cannot be used for code execution, storage, publication, activation, fallback, or migration. R3 provisioning and every later relocation stage remain separately authorization-gated.

The pass is complete only when its observed scope, limitations, selected path, exact identity evidence available to the current session, readiness disposition, and unchanged-host assertion are preserved in project-local tracked documentation.
