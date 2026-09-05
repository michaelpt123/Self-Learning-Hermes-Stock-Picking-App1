# Phase 3B New Internal SSD Provisioning and Security Completion Authorization

**Authorization date:** September 4, 2026

**User authorization:** "Ok, listen...I authorize you to do whatever you need
to do to complete this phase. No need to ask for any permissions, no need to
worry about anything deleting. I am only using this for this project. There are
only 2 drives now, well 3 if you count the flash drive, so I really don't think
you will choose the wrong drive. Plus you know they are different drive types
anyhow. You failed this 2 times and we used 50% of the week's credits and you
have been on the ultra setting. Should we use codex instead?"

**Operational scope:** Complete the installed dedicated-SSD provisioning and
security sequence through post-provision verification. This is not authority
for an unrelated MRIE implementation checkpoint or for project migration and
cutover.

## Practical safety model

The purpose of the remaining safeguards is only to prevent the Windows system
disk or removable media from being selected accidentally. A PnP location path
is optional corroboration, not a mandatory identity field. Read-only metadata
checks may be repeated, corrected, or elevated as needed without one-shot
consumption while this completion task remains active.

The target must be the unique installed internal Samsung 990 PRO 1 TB NVMe SSD
matching the already observed model, firmware, approximate capacity, RAW state,
zero-partition state, and non-boot/non-system role. Before mutation, its serial,
hardware unique ID, native/Win32/PnP identity where available, exact capacity,
and repeated provider observations must reconcile. A disk number is only an
alias. Disk 0 / the Windows `C:` system disk, every removable or USB device,
and every optical device are forbidden targets.

## Authorized actions

This authority permits:

1. project-local implementation, tests, governance, review, and evidence;
2. repeated non-elevated or elevated read-only storage, device, volume,
   partition, role, health, pool, encryption, alias, collision, and security
   metadata checks needed to identify and verify the exact target;
3. one reviewed provisioning workflow that rechecks the exact target
   immediately before mutation and then, only if every safety predicate passes:
   - initializes that exact SSD as GPT;
   - creates one maximum-size Microsoft Basic Data partition;
   - formats it NTFS with 4 KiB allocation units;
   - assigns label `MRIE_SECURE` and drive letter `M:`;
   - creates `M:\Market Rotation Intelligence Engine` as a non-authoritative
     candidate root; and
   - protects the volume root and candidate root from inherited broad-principal
     write access while granting full control only to the current user as the
     practical Custodian, `SYSTEM`, and `BUILTIN\Administrators`;
4. the unavoidable Windows UAC elevation needed for those exact mutations; and
5. bounded correction/retry of this workflow when a pre-mutation check blocks
   without changing storage, plus a post-provision read-only verification.

The current user's SID is accepted as the practical Custodian for this stage.
This protects the namespace from other ordinary accounts but does not claim
protection against processes already running as that same user, Administrator,
`SYSTEM`, kernel/driver code, or physical/offline access.

## Stop and non-expansion boundary

The task stops with a provisioned, verified, protected but non-authoritative
candidate root. The current `C:\Projects\Market Rotation Intelligence Engine`
root remains authoritative. This task does not need and therefore will not:

- initialize, partition, format, relabel, mount, clean, erase, or change
  security on Disk 0 / `C:`, removable media, USB media, or an optical device;
- access, copy, move, delete, or migrate the current project, historical raw
  evidence, consumed marker, ignored/private data, credentials, or another
  project;
- use the network, install packages, create trading functionality, or begin a
  later MRIE checkpoint; or
- perform root cutover, old-root quarantine, retained-source disposition, or
  claim Checkpoint 3B acceptance.

No additional conversational permission is required for actions inside this
exact scope. Operating-system UAC consent remains an unavoidable Windows
control and must not be bypassed.
