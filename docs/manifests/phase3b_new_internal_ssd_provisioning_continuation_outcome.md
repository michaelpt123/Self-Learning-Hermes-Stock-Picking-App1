# Phase 3B New Internal SSD Provisioning Continuation Outcome

**Execution date:** September 5, 2026

**Attempt ID:** `fc897a12891e4a48a6abbd3565409cb5`

**Authorization:**
[`phase3b_new_internal_ssd_provisioning_continuation_authorization.md`](phase3b_new_internal_ssd_provisioning_continuation_authorization.md)

**Execution freeze:**
[`phase3b_new_internal_ssd_provisioning_continuation_execution_freeze.md`](phase3b_new_internal_ssd_provisioning_continuation_execution_freeze.md)

**Disposition:**
`PARTIAL_MUTATION_REQUIRES_REVIEW / STORAGE_AND_VOLUME_ROOT_SECURITY_COMPLETE / CANDIDATE_FILESYSTEM_COMPLETION_REQUIRED`

## Frozen invocation

- continuation SHA-256:
  `9D1F282C5353CC59921E767365C4D79859B7EF9A5D07FE636C23C5A3D7AD3D82`;
- exact length: `45,162` bytes;
- armed commit: `c50782939b378f23d03cff82fdf5d5d901c3e0f4`;
- elevated process ID: `4320`;
- start: `2026-09-05T14:10:52.5204404Z`; and
- completion: `2026-09-05T14:11:01.9583202Z`.

UAC succeeded. The exact prior-result, Samsung disk, GPT/MSR, excluded-device,
health, pool/job, and collision barriers all passed.

## Completed mutations

The exact runtime ledger records the following as attempted and completed:

1. `CREATE_DATA_PARTITION`;
2. `FORMAT_NTFS_4096_MRIE_SECURE`;
3. `PROTECT_VOLUME_ROOT_ACL`; and
4. `ASSIGN_M`.

It recorded `CREATE_CANDIDATE_ROOT` as attempted but not completed. The
persistent 9,495-byte continuation result has SHA-256
`CB0A0DB42E9FBB68FC29E10E59DB54A86B6C8E2E97CD8AA55D9C61183FF731DF`.
The prior 7,279-byte result remains byte-identical at SHA-256
`82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6`.

## Stop reason

At `CREATE_CANDIDATE_ROOT`, Windows PowerShell's `New-Item` FileSystem
provider rejected direct creation through the otherwise valid canonical
volume-GUID child path with:

`Path cannot be the empty string or all whitespace. Parameter name: path2`

Read operations and `Set-Acl` on the canonical volume-GUID path had already
succeeded. This is a provider-specific folder-creation incompatibility, not a
disk, partition, filesystem, or ACL failure.

## Read-only post-stop state

At `2026-09-05T14:12:05.2816269Z`, the exact Samsung reconciled as:

- disk GUID `{95efed31-6b17-4f6c-b270-d16290a97db1}`;
- GPT, healthy/online, non-boot, and non-system;
- exactly two partitions, full disk allocated, largest free extent zero;
- unchanged MSR partition GUID
  `{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}`; and
- maximum-size Basic Data partition GUID
  `{73d9852e-d279-4337-8375-6da66d762103}`, offset `16777216`, size
  `1000187363328` bytes, and drive letter `M`.

The exact volume reconciled as:

- unique ID and canonical path
  `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\`;
- NTFS, 4,096-byte allocation units, label `MRIE_SECURE`;
- volume size `1000187359232` bytes;
- free space `1000045838336` bytes;
- healthy with operational state `OK`; and
- exactly one `M:` alias resolving to that same unique ID.

The volume-root DACL is protected and contains exactly three non-inherited
FullControl Allow rules: current Custodian SID
`S-1-5-21-4231702041-3234388728-2310396672-1004`, `SYSTEM`, and
`BUILTIN\Administrators`. The current user is owner. SDDL is:

`O:S-1-5-21-4231702041-3234388728-2310396672-1004G:NSD:PAI(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;S-1-5-21-4231702041-3234388728-2310396672-1004)`

The candidate root and marker are absent through both canonical and `M:`
paths, confirming that the failed `New-Item` call created neither object.

The root contains Windows' `System Volume Information` and a
`.dropbox.device` file created by software running as the current user. Neither
collides with the candidate name. The latter is consistent with the explicitly
accepted practical-security limitation: this stage does not protect against
same-user processes.

The Timetec SATA Windows disk remained Disk 0 with its four boot/system
partitions. The PNY USB remained Disk 2 with its existing MBR partition. No
mutation targeted either device.

## Minimal completion boundary

The continuation authority is consumed. A separately frozen completion may be
prepared to perform only these remaining filesystem operations:

1. revalidate the exact disk, both partition GUIDs, exact volume and `M:`
   binding, root ACL, both prior-result hashes, and absent candidate names;
2. create the candidate directory using its verified `M:` alias because the
   Windows PowerShell provider rejected direct volume-GUID creation;
3. immediately rebind and verify the directory through the canonical path and
   reject any reparse point;
4. apply and verify the exact protected candidate-root ACL;
5. create the non-authoritative marker with no-replace semantics; and
6. perform complete read-only verification.

That completion must contain no disk initialization, partitioning, formatting,
labeling, drive-letter, volume-root ACL, pool, BitLocker, migration, or cutover
mutation. It requires fresh exact user authority before execution.
