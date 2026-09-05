# Phase 3B New Internal SSD Provisioning Continuation Execution Freeze

**Freeze date:** September 5, 2026

**Prior outcome:**
[`phase3b_new_internal_ssd_provisioning_replacement_outcome.md`](phase3b_new_internal_ssd_provisioning_replacement_outcome.md)

**State:** `ARMED / AUTHORITY_CONSUMED`

## Frozen continuation

- candidate commit: `f0fd3811b027571d858ac858951e27ed2dbb898a`;
- script: `scripts/phase3b_new_internal_ssd_provision_and_secure.ps1`;
- exact length: `45,162` bytes;
- exact SHA-256:
  `9D1F282C5353CC59921E767365C4D79859B7EF9A5D07FE636C23C5A3D7AD3D82`;
- execution engine: 64-bit Windows PowerShell 5.1; and
- execution mode, if separately authorized: `Run`.

The continuation contains no `Initialize-Disk` command. Its first possible
storage mutation is `New-Partition -DiskId` against the exact Samsung unique
ID after all recovery-state barriers pass.

## Required recovery state

The continuation fails closed unless all of the following reconcile:

- Samsung serial `0025_3845_6141_9547.`;
- Samsung unique ID `eui.0025384561419547`;
- disk GUID `{95efed31-6b17-4f6c-b270-d16290a97db1}`;
- GPT, healthy, online, non-boot, and non-system;
- exactly one partition and `17,522,688` allocated bytes;
- Microsoft Reserved partition GUID
  `{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}`;
- reserved GPT type `{e3c9e316-0b5c-4db8-817d-f92df00215ae}`;
- reserved-partition offset `17,408` and size `16,759,808` bytes;
- no drive letter, mount path, filesystem, or volume on that partition;
- no `M:` or `MRIE_SECURE` collision;
- excluded Windows and USB disk identities remain distinct;
- no configured/non-primordial pool membership or storage job; and
- the prior `7,279`-byte runtime result remains byte-identical at SHA-256
  `82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6`
  and records only `INITIALIZE_GPT` as attempted and completed.

The no-drive-letter checks explicitly accept Windows Storage's NUL-character
representation while rejecting every real drive-letter value.

## Remaining guarded sequence

If separately authorized and every barrier passes, the continuation may only:

1. create one maximum-size Microsoft Basic Data partition on the exact disk
   unique ID;
2. rebind the returned partition by its new GPT partition GUID;
3. format only that bound partition NTFS/4 KiB as `MRIE_SECURE`;
4. bind the formatted volume by unique ID and object ID;
5. protect the canonical volume-GUID root ACL;
6. assign `M:` through the exact partition object and prove its exact volume
   binding;
7. collision-fail while creating and protecting the non-reparse candidate
   root;
8. create the non-authoritative marker with no-replace semantics; and
9. verify the exact disk, both partitions, volume, M: alias, filesystem,
   marker, owner, and ACL state.

The original runtime result is read-only evidence. Any continuation result is
written separately to:

`reports/phase3b_new_internal_ssd_provisioning_continuation_runtime_result.json`

## Verification

- Windows PowerShell parse: PASS;
- focused safety tests: PASS, `13 passed`;
- Ruff check and formatting check: PASS;
- exact-state Plan rehearsal: `READY_TO_CONTINUE_AFTER_INITIALIZE`;
- Plan mutation ledger: empty and `mutation_attempted=false`;
- volume-GUID-path project-local read compatibility: PASS; and
- focused independent correction review: no P1 or P2 findings.

## Authorization boundary

The prior replacement authority was consumed by the partial run. The user then
explicitly authorized one elevated invocation of the exact continuation hash
above in
[`phase3b_new_internal_ssd_provisioning_continuation_authorization.md`](phase3b_new_internal_ssd_provisioning_continuation_authorization.md).
Attempt `fc897a12891e4a48a6abbd3565409cb5` is pre-consumed before UAC. No
cancellation, stop, or result implicitly authorizes another invocation.

The continuation does not access or migrate current project content,
historical raw evidence, consumed markers, private data, or credentials; it
does not use the network or alter the Windows/USB/optical disks; and it does not
perform cutover, create or accept a Checkpoint 3B replacement candidate, or
begin a later checkpoint.
