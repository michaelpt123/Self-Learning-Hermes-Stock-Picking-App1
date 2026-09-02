# Phase 3B Candidate-Volume Discovery Outcome

**Observed at:** `2026-09-02T15:05:01.1876064-04:00`

**Authorization commit:** `f3c9f4e4a86dfec98002b6b8b6dd54f5d7e6e8f0`

**Disposition:** `NO_ELIGIBLE_VOLUME_VISIBLE_IN_AUTHORIZED_SCOPE / NEW_DEDICATED_INTERNAL_SSD_SELECTED / R1_R2_BLOCKED_PENDING_DEVICE`

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Historical raw evidence and consumed marker:** Not enumerated, opened, read, hashed, copied, or changed

## Executive decision

No currently attached drive or volume meets the accepted MRIE target class. The
selected path is a new, physically separate internal SSD dedicated in full to
MRIE. A 1 TB device is preferred for operational margin; 512 GB is the minimum
planning floor. Capacity sufficiency remains `NOT_VERIFIED` until a later
authorized inventory can account for every migration class.

After the device is installed, a fresh authorization must bind and audit its
exact physical identity before any initialization or other mutation. The
provisional layout intent is a GPT disk with an MRIE-dedicated local fixed NTFS
volume, volume label `MRIE_SECURE`, operational drive-letter alias `M:`, and
project path `M:\Market Rotation Intelligence Engine`. The volume GUID, native
identity, disk serial/unique ID, partition GUID, and protected security
descriptor—not `M:` alone—will be authoritative evidence. Every proposed name,
letter, identity, and layout fact must be revalidated as absent or collision-
free at the future gate.

No existing disk, volume, path, or alias is selected for provisioning. This
record does not authorize the proposed layout, initialize a disk, or reserve
`M:`.

## Observed storage inventory

The inspection used the current non-elevated token
`WINDOWS-QOMNG6Q\Michael`; it was neither `SYSTEM` nor an active Administrator
token.

### Disk 0 — rejected system disk

- Physical identity: Timetec `30TT253X2-1T`, serial `TY251022A1E0255`, disk
  unique ID `ATA     Timetec 30TT253X2-1T                    TY251022A1E0255     `,
  GPT GUID `{a31421ff-ecff-41e7-9f24-5e9afc3d6c8e}`.
- Device path:
  `\\?\scsi#disk&ven_ata&prod_timetec_30tt253x#4&21bfdf6f&0&000000#{53f56307-b6bf-11d0-94f2-00a0c91efb8b}`.
- Local SATA SSD, healthy and online, size `1,024,209,543,168` bytes.
- It is both the boot and system disk. Its largest unallocated extent is zero.
- Partition map: 523,239,424-byte EFI System partition; 134,217,728-byte
  Microsoft Reserved partition; 1,013,310,291,968-byte `C:` basic-data
  partition; and 10,240,393,216-byte Windows Recovery partition.
- `C:` is NTFS volume
  `\\?\Volume{8faea5a8-a531-4c8a-9f4f-e8424f13e6e0}\`, labeled `Windows`,
  with `744,124,940,288` bytes free inside the existing boot partition.
- `C:` contains the active pagefile; crash-dump configuration targets
  `C:\windows\MEMORY.DMP`; and Windows reports hibernation as available. Free
  filesystem space is not safe unallocated backing space.
- BitLocker status was not readable through the current non-elevated CIM
  interface and is `DATA_INSUFFICIENT`. The disk is already blocked by its
  boot/system/recovery/pagefile/hibernation/crash-dump roles and lack of an
  unallocated extent.
- Decision: reject. Do not shrink, repartition, or use `C:` as the protected
  root or VHDX backing target.

### Disk 1 / E: — rejected removable device

- Physical identity: PNY `USB 3.2.1 FD`, serial `017E19C250C0`, physical-disk
  unique ID `{2b1d4d21-906f-ba21-cb90-aa5228772a02}`.
- USB removable media, healthy and online, MBR, size `62,026,416,128` bytes.
- Its `E:` FAT32 partition consumes `61,994,041,344` bytes. Volume
  `\\?\Volume{44557f0e-9372-11f1-9951-7486e23921fe}\` contains
  `926,023,680` bytes of used space based only on capacity metadata.
- Windows classifies the volume as removable, not fixed. The volume is not
  NTFS; its root reports owner `Everyone`, unprotected access rules, and no
  usable NTFS access SDDL.
- Decision: reject. Do not inspect its contents, reformat it, or use it for
  MRIE.

### Other visible storage

- `D:` is an empty optical-drive device and is ineligible.
- The only other fixed volumes are the EFI System and Windows Recovery volumes
  on Disk 0; both are hidden/system-relevant and ineligible.
- Storage Spaces reports only the primordial pool and no virtual disks.
- No other attached local fixed disk or eligible NTFS volume was visible.

## R2 disposition

An exact R1 candidate declaration and R2 target-safety audit cannot complete
because the selected new physical device does not yet exist. The correct
fail-closed result is `DATA_INSUFFICIENT / CANDIDATE_DEVICE_ABSENT`, not
selection of a weaker existing target.

Once a separate internal SSD is physically installed, the next pass must:

1. bind its exact serial, hardware unique ID, device path, bus/media type,
   capacity, health, partition style, complete extent map, and every alias;
2. prove it is not an OS, boot, system, recovery, pagefile, hibernation,
   crash-dump, Storage Spaces, dynamic-disk, BitLocker-dependent, or otherwise
   managed/in-use target;
3. prove that the proposed partition, volume GUID, `MRIE_SECURE` label, `M:`
   alias, and project root do not already exist or collide;
4. establish whether the whole device is empty and safe for the exact proposed
   action without enumerating file content; and
5. return `READY_TO_PROVISION_NEW` before any separately authorized R3 action.

If an internal SSD cannot be installed, the fallback is a physically separate
external SSD only if Windows reports it as local fixed media and every R2 gate
passes. The currently attached PNY removable drive is not that fallback.

## Boundary verification

The pass enumerated no drive or directory children and opened no outside-root
file content. It made no disk, partition, volume, mount, drive-letter,
filesystem, label, BitLocker, registry, ACL, owner, account, service, task,
driver, VHDX, path, or attribute change. It used no network and performed no
acquisition, migration, cutover, Stage B action, or replacement-candidate work.
The current MRIE root remains the sole authorized and authoritative root.
