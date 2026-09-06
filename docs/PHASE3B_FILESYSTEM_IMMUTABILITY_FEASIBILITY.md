# Phase 3B Filesystem-Enforced Immutable Evidence Feasibility

**Status:** `PARKED BY ADR 0011 (September 6, 2026)` — historical result `ARCHITECTURE_SELECTED_HOST_PROOF_INCOMPLETE`

**Decision state:** ADR 0010 is narrowed by [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) to an optional future sealed layer; for the authorized root the operative invariant is content-addressed byte identity with read-time hash verification, and the hard-link finding is disposed of by governance decision. Implementation, activation, and historical replication remain unauthorized; the storage track may be re-entered only by a new ADR after the first Phase 5 report exists and a second governed source vintage is authorized

**Study date:** August 31, 2026

**Trigger:** The user explicitly authorized a design-only feasibility pass after the fresh Checkpoint 3B review found that a normal Windows hard link could change an evidence file's link count between final validation and native `COMPLETE` commit.

**Subsequent authorization:** The user later authorized one disposable synthetic-only host prototype with no historical raw access. ADR 0009 records the provisional prototype assumptions and exact exclusions. This does not change the conditional feasibility result or authorize production implementation or a historical replica.

**Subsequent prototype outcome:** Final run
`vhdx-synthetic-20260901t145747z-c544137c` completed
`PARTIAL / HOST_PROOF_INCOMPLETE` with 31 `PASS`, zero `FAIL`, nine `BLOCKED`,
ten `NOT_EXECUTED`, and three `INFO`. Cleanup succeeded with no live residue.
The exact tracked outcome is
[`manifests/phase3b_vhdx_prototype_outcome.md`](manifests/phase3b_vhdx_prototype_outcome.md).

**Subsequent architecture decision:** On September 1, 2026, the user authorized
the recommended production-model selection. ADR 0010 accepts the
generation-scoped fixed-VHDX/inner-NTFS direction as architecture only. The
partial prototype does not complete host proof, close the P1, or authorize
implementation or historical replication.

## Executive conclusion

A viable project-local architecture is now selected, but it cannot close the
remaining hard-link P1 until its Windows enforcement claims receive complete
host proof and a separately authorized implementation passes fresh independent
review. The partial ADR 0009 prototype did not complete that proof. The current
ignored raw files remain authoritative evidence objects on their writable host
NTFS volume, so the P1 remains open for the historical snapshot.

The selected design is one **generation-scoped fixed VHDX containing an NTFS
evidence volume**, built privately, sealed, and attached through the Windows
Virtual Disk API with the backing store and virtual disk both opened read-only.
Automatic drive-letter assignment is disabled; the volume-GUID root and one
exact governed mounted-folder path beneath the MRIE root are the only permitted
filesystem paths. The physical-device path is custodian-only identity evidence,
not a reader path. Every evidence file inside the volume must have one link, and
the volume must contain no unapproved entry, alternate data stream, or reparse
point. Windows documents that a read-only VHD attachment rejects writes, while
NTFS hard links cannot cross volumes. Together those properties should preserve
each inner evidence file's validated link count through publication, subject to
the remaining host proof.

This is conditional on four explicit governance choices:

1. The authoritative evidence objects become the files inside the sealed volume, not the original writable-volume paths.
2. The `nlink == 1` invariant applies strictly to every inner evidence file, but not recursively to the outer VHDX container file. The container is protected by a whole-image digest, protected host ACLs, and retained read-only handles.
3. Ordinary unprivileged processes are in scope; local Administrator, `SYSTEM`, kernel, privileged Sealer or Custodian/publication-coordinator compromise, physical media access, and offline disk editing are out of scope.
4. Narrow privileged sealing and custody/publication helpers, a separate read-only reader identity, and one exact verified volume-mount-point exception are allowed.

If any of those choices is unacceptable, the design is a no-go without true WORM media or a signed kernel minifilter. Neither is presently authorized or a proportionate project-local solution. Even if the choices are accepted, failure of the host prototype makes this design a no-go.

This feasibility result does **not** close the P1, activate an implementation checkpoint, authorize a prototype, migrate evidence, or create an approval-ready Checkpoint 3B candidate.

## Scope and actions not taken

This pass was limited to architecture, threat-model, Windows-primitive, lifecycle, failure-mode, and governance analysis. It did not:

- create, attach, format, or mount a VHDX, ISO, WIM, disk, partition, or volume;
- install or enable a Windows feature, service, driver, task, account, package, or dependency;
- change a filesystem ACL, owner, attribute, reparse point, mount point, link, or volume state;
- read from Yahoo or any other network source;
- rerun acquisition, remove the one-shot marker, or start Checkpoint 3C or 3D;
- modify the existing ignored raw bytes or metadata; or
- treat the historical snapshot as accepted.

## Why the current namespace is insufficient

The existing publication protocol can retain file handles that exclude ordinary write, replacement, rename, and delete operations. It cannot continuously exclude a new hard-link directory entry elsewhere on the same writable volume. Microsoft documents both that hard links are additional directory entries on the same volume and that the native `FILE_LINK_INFORMATION` operation requires no specific access right on the source file.

The prior disposable Windows probes confirmed the consequence for MRIE: normal new-destination hard links succeeded across every tested share mode and across the tested Read-Handle and Filter oplocks. Rechecking link count immediately before or after native commit only moves the race. ACLs on the evidence files, the read-only file attribute, hashes, share modes, and oplocks do not make the surrounding same-volume directory namespace immutable.

The enforcement boundary must therefore move below the individual file handle: the complete evidence namespace must reside on a dedicated volume whose block device is attached read-only.

## Required invariants

Let `E` be the exact evidence graph, `S` the seal event, and `L` the atomic protected-activation linearization event.

1. **Graph closure:** Every caller collection is materialized and structurally validated once before `E` is captured. No caller-owned collection is consulted afterward.
2. **Byte identity:** Every member of `E` retains the same default-stream bytes, length, and SHA-256 from `S` through retirement.
3. **Inner unique-link identity:** Every regular evidence file inside the sealed volume has `nlink == 1` continuously from final read-only validation through and after `L`.
4. **Namespace closure:** The sealed volume contains exactly the canonical inventory. It contains no unapproved file, directory, alternate data stream, reparse point, or duplicate file identity.
5. **Path identity:** Each canonical relative path continues to resolve, by bound handle, to the inventoried inner file object on the expected volume.
6. **Single authoritative storage chain:** The attached fixed VHDX has no parent/differencing ancestor, VHD Set, unexpected backing dependency, or writable mapped section. The attached storage-dependency chain contains exactly the expected image. Unattached external children are irrelevant derived views and cannot be globally enumerated.
7. **Volume enforcement:** Publication is possible only while Windows reports the exact virtual disk, partition, and volume as read-only and bound to the expected project-local image.
8. **Atomic visibility:** No generation becomes `ACTIVE` until the already sealed evidence graph passes full validation and an activation attestation is atomically created in a custodian-controlled create-once catalog; read-only attachment and host-container guards remain live through `L`.
9. **Authoritative metadata custody:** The activation attestation, sealed-image namespace, and any authoritative catalog are exclusively writable by the trusted custody/publication identity. A reader-writable database or marker is never publication authority.
10. **Crash consistency:** A crash before `L` leaves no valid active generation. A crash after `L` leaves a content-addressed sealed image plus protected activation attestation that must both be fully revalidated before reuse.
11. **Append-only generations:** An activated image is never remounted read-write. New or corrected evidence always creates a new generation.
12. **Historical truth:** A sealed copy of the existing Phase 3B evidence, if separately authorized, is a `SEALED_REPLICA` of a rejected unsealed snapshot. It is not a rerun and cannot retroactively prove that the historical publication was linearizable.

## Threat model

### Protected against

- process crashes and exception paths;
- concurrent MRIE threads and processes;
- ordinary unprivileged processes under the reader identity;
- a reader that can write elsewhere on the host volume;
- attempts to write, append, truncate, rename, delete, hard-link, add an alternate stream, or change an ACL inside the attached guest volume; and
- later at-rest default-stream byte changes detectable through whole-image and inner-inventory verification. Host names, links, owner, DACL, attributes, alternate streams, handles, mappings, and access paths require separate custody-metadata and identity revalidation.

### Not protected against

- local Administrator or `SYSTEM` deliberately taking ownership, detaching, or remounting storage;
- kernel compromise, a malicious storage driver, or privileged security/backup software;
- compromise of the privileged sealer/custodian identity;
- physical or offline access to the host disk; or
- hardware failure and bit rot beyond detection and later recovery from a separately governed backup.

Windows ACLs cannot make an administrator cryptographically incapable of changing local storage. If an administrator, the sealer, or offline disk access must be adversarial, project-local NTFS/VHDX is insufficient and the requirement becomes true WORM storage.

An authenticated signature over the generation and activation attestations is optional only if every authoritative image namespace, activation object, and catalog is exclusively writable by the trusted custody/publication identity. A signature becomes mandatory if the reader or another potentially hostile writer can create or replace any authoritative object; that would also require separately governed key custody.

## Storage-option comparison

| Option | Hard-link and write enforcement | Operational fit | Disposition |
| --- | --- | --- | --- |
| Same-volume files with ACLs, attributes, share modes, or oplocks | Cannot continuously preserve `nlink == 1`; the writable same-volume namespace remains available | Smallest change, but does not solve the P1 | Reject |
| Fixed VHDX with inner NTFS, attached read-only | Guest writes and new directory entries fail; host-volume hard links cannot target guest files | Preserves NTFS link and file-ID capabilities inside a new guest volume; canonical relative paths remain identical while file IDs and enclosing/absolute paths change; built-in Virtual Disk support; elevation required | **Recommend conditionally** |
| UDF ISO mounted read-only | ISO is always mounted read-only; no writable guest namespace | Strong archival behavior, but non-admin mount support is host/version dependent, image authoring differs, and UDF metadata/path semantics change; project-folder mount still needs elevation | Viable fallback |
| WIM mounted read-only | WIMGAPI/DISM supports read-only mount and can verify files against captured WIM data; an external container digest remains necessary | Admin and mount-driver state; designed for Windows image servicing; stale mount cleanup is heavier | Feasible, not preferred |
| Hash-addressed ZIP/TAR without a mounted filesystem | Detects changes but does not provide the required filesystem enforcement | Easy to build; application-level parser becomes the security boundary | Reject as the enforcement layer |
| VSS snapshot | Read-only point-in-time capture, not durable independent evidence media | Volume-wide, diff-area dependent, and operationally fragile for long-lived evidence | Reject as durable layer |
| Custom filesystem minifilter | Could reject hard-link metadata operations directly | Signed kernel driver, privileged installation, servicing, and system-wide security surface | Disproportionate and unauthorized |
| True WORM media | Strongest immutability, including stronger administrator resistance depending on medium | Not available as a simple project-local Windows filesystem primitive | Only if the threat model expands |

The recommended VHDX choice is not based on hashes alone. It combines separate-volume hard-link boundaries, read-only block-layer attachment, protected host custody, exact content authentication, and fail-closed publication.

## Recommended evidence-generation architecture

### Proposed project-local layout

The names below are design placeholders. No directory or image has been created.

```text
data/evidence/
  staging/<generation-id>.building.vhdx
  images/sha256/<first-two-hex>/<capsule-sha256>.vhdx
  mounts/<generation-id>/
```

- `staging` is a private writable namespace available only to the builder/sealer.
- `images` is a protected content-addressed namespace. Reader identities receive read access only. The parent denies file/directory creation and `FILE_DELETE_CHILD`; sealed files deny write, append, extended-attribute, attribute, delete, `WRITE_DAC`, and `WRITE_OWNER` rights.
- `mounts` contains ephemeral empty mount directories. Only an exact registered child may become the one governed volume mount point.
- The outer VHDX path remains beneath the authorized MRIE root and must not be compressed, EFS-encrypted, remote, or reached through a reparse point.

### Inner generation manifest

Each image contains a canonical `mrie.evidence_generation.v1` manifest that binds:

- generation ID and seal-protocol version;
- ordered relative path, logical kind, byte count, and SHA-256 for every evidence member;
- a canonical inventory-root digest;
- request, source, run, quality, and historical snapshot IDs and manifest hashes;
- historical acquisition implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` where applicable;
- the sealing implementation, configuration, lock, and evidence identities;
- VHD format, virtual-disk ID, partition ID, NTFS volume serial, and filesystem parameters;
- inherited `LATEST_REVISED_HISTORY`, `WARN`, licensing, availability, revision, and capital-gains limitations; and
- replica provenance when source files were copied from an earlier unsealed generation.

The payload inventory excludes the generation-manifest file itself to avoid a self-hash cycle. The generation-manifest SHA-256, inventory-root SHA-256, and whole-VHDX SHA-256 are separate identities with separate meanings. The final image filename uses the whole-VHDX SHA-256. The inner manifest records `SEALED_READY`, not externally asserted `COMPLETE` or `ACTIVE` state.

After full read-only verification, a separate canonical `mrie.evidence_activation.v1` attestation binds the whole-image digest, generation-manifest digest, inventory-root digest, exact volume and storage-chain identities, verification result, and publication identity. It is written create-once into a custodian-controlled append-only catalog while all guards remain live. That protected atomic creation is the publication linearization event. A DuckDB row or other reader-writable index may mirror it only as rebuildable cache.

The activation attestation is created with its final protected owner and security descriptor before first visibility. Its host link count, like the VHDX host link count, is diagnostic and excluded from evidence identity; generic `nlink == 1` safe-read logic must not govern it. An external alias shares the same protected file object and may create denial-of-service noise, but cannot become an alternate writable authority under the stated threat model.

No filename, timestamp, volume label, or generated identifier may rely on an implicit current time when a canonical value is available. Byte-for-byte deterministic VHDX production is desirable but not required; the actual sealed image digest is always authoritative.

### Roles

- **Builder:** Can write only a private staging image. It cannot publish or modify sealed images.
- **Sealer:** Finishes the private image, flushes and detaches it, computes its identities, and transfers ownership. The Sealer is trusted; preventing it from silently changing pre-transfer staging content is a process, review, and provenance property rather than an OS-enforced limitation.
- **Custodian/publication coordinator:** A separate trusted privileged identity owns the sealed namespace, verifies there is no prior writable handle or mapped section, establishes protected custody, attaches only read-only, verifies the exact storage chain and mount, and atomically creates the activation attestation.
- **Reader:** Runs unprivileged and receives only opaque read handles from an already active, reverified sealed volume. It has no publication or catalog-create capability.

The future implementation must choose and document concrete Windows identities. Combining Sealer and Custodian is permitted only as an explicitly trusted-role simplification; it weakens separation of duties and must not be described as OS-enforced repair prevention. The design does not authorize creating an account, service, task, or persistent helper.

## Lifecycle and linearization

```text
ABSENT
  -> BUILDING
  -> QUIESCED
  -> SEALED_UNPUBLISHED
  -> VERIFIED_READ_ONLY
  -> PUBLISHING
  -> ACTIVE

Any failed transition -> QUARANTINED
```

### 1. `BUILDING`

- Create a new fixed VHDX in the private staging namespace.
- Format its single data volume as NTFS.
- Copy the already frozen evidence graph through governed read-only source handles.
- Write the internal generation manifest last.
- Reject alternate streams, reparses, duplicate case-folded paths, duplicate file IDs, link counts other than one, and every unlisted entry.
- A building image is never eligible for `COMPLETE` publication.

### 2. `QUIESCED`

- Flush every file, the guest filesystem, and the virtual disk.
- Cleanly dismount and detach the writable staging image.
- A dirty or unexpectedly attached image fails closed.

### 3. `SEALED_UNPUBLISHED`

- The Custodian moves the detached building image into a private, non-authoritative custodian-only namespace before it is considered sealed.
- Transfer ownership and apply a protected owner/DACL boundary while the image is still private. The Builder and Reader cannot write, append, change attributes or extended attributes, delete, replace, change permissions, or take ownership.
- Reject any pre-existing writable handle or writable mapped section. The exact cross-process proof mechanism is a mandatory prototype question.
- Establish a handle protocol that excludes host writes while allowing only the protected in-namespace rename required for content addressing; hash the entire image through that identity-bound handle.
- Rename within the protected namespace to the whole-image content address, then reopen the final identity with write/delete exclusion and rehash it through the retained final guard. The digest after protected custody and final naming is authoritative.
- A host hard-link alias to the VHDX does not create an alias to any guest file and does not bypass the shared file object's DACL or retained guard. The outer link count remains observable and may support denial-of-service diagnostics, but it is deliberately excluded from evidence identity and trust; checking it as an invariant would recreate the original race.
- Verify that the attached fixed VHDX has no parent/differencing ancestor, VHD Set, or unexpected dependency and that its authoritative attached chain contains exactly that image. Do not claim that unattached external children can be enumerated.

### 4. `VERIFIED_READ_ONLY`

- On Windows 8/Server 2012 or later, open with `OPEN_VIRTUAL_DISK_VERSION_2.ReadOnly = TRUE` and `VIRTUAL_DISK_ACCESS_ATTACH_RO | VIRTUAL_DISK_ACCESS_GET_INFO`, adding `VIRTUAL_DISK_ACCESS_DETACH` when explicit detach is used. Attach with `ATTACH_VIRTUAL_DISK_FLAG_READ_ONLY | ATTACH_VIRTUAL_DISK_FLAG_NO_DRIVE_LETTER`.
- Omit `PERMANENT_LIFETIME`; attachment lifetime remains bound to the privileged virtual-disk handle.
- Establish the exact project-local folder mount point.
- Bind the image path and file identity to the virtual-disk handle, exact single-image storage dependency, physical device path, disk ID, partition ID, volume GUID/serial, NTFS identity, and exact mount path.
- Confirm through independent storage queries that the disk/volume is read-only.
- Recompute and compare the inner manifest, full inventory, every file digest, every file identity, and every link count.
- Treat the physical-device path as custodian-only binding evidence. Recognize the volume-GUID root and enumerate drive-letter/mounted-folder paths; permit exactly the registered mounted folder and reject every drive letter, additional mounted folder, writable path, entry, stream, reparse point, ID mismatch, or unverifiable condition.

### 5. `PUBLISHING`

- A new versioned sealed-evidence activation/snapshot contract is required. Existing `SnapshotManifest.v1` and its `data/raw/...` validator cannot represent a VHDX, generation manifest, volume identity, or sealed image and cannot be reused unchanged.
- The activation attestation binds the whole-image digest and size, image-relative path, generation-manifest digest, inventory-root digest, storage-chain and volume identities, read-only verification result, exact inner evidence graph, and a new sealed-publication ID.
- The historical run and rejected snapshot IDs remain origin provenance only. Their create-once identities are not overwritten or reused.
- The host-container guard, virtual-disk handle, volume-root handle, and all inner evidence guards remain live until native commit succeeds or rolls back.
- A reviewed create-once native-close primitive may be reused, but the existing publication protocol as a whole cannot be claimed reusable. Atomic creation of the protected activation attestation is the linearization event `L` and the transition from `PUBLISHING` to `ACTIVE`.
- A crash before `L` leaves a verified orphan, never an active generation.

### 6. `ACTIVE`

- Only after `L` may the sealed generation be represented as `ACTIVE` or as satisfying the future sealed contract's `COMPLETE` state.
- The image may detach afterward, but every later use must verify host custody, whole-image digest, read-only attachment, volume identity, and full inner inventory again. There is no fallback to the original unsealed raw paths.
- An active image is never reopened read-write. Retirement is a catalog state only; automatic deletion is prohibited.

The exact ordering and share compatibility between the retained host-image handle and Virtual Disk attachment must be proven on this Windows host before implementation. If a protocol cannot both exclude host writes and sustain the read-only attachment through `L`, the prototype fails and this design remains unimplementable.

## Mount-point and path-policy integration

Windows mounted folders are reparse points, while MRIE currently rejects every reparse component. The general `src/mrie/paths.py` policy must remain unchanged. A future implementation requires a separate opaque sealed-volume resolver with all of these conditions:

1. Only the exact configured `data/evidence/mounts/<generation-id>` entry may be a mount point.
2. The entry must resolve through Windows volume APIs to one local `\\?\Volume{GUID}\` target, not a UNC path, drive-letter alias, arbitrary junction, or symlink.
3. `GetVirtualDiskPhysicalPath` and `GetStorageDependencyInformation`, or equivalent authoritative storage APIs, must bind that volume to the exact project-local VHDX and retained virtual-disk handle.
4. The disk, partition, volume, image, and internal-manifest identities must match the sealed generation.
5. The mount-point parent chain and image path contain no other reparse point.
6. Descendants are opened from bound volume/directory handles; reusable path strings are not trusted after validation.
7. Doctor may recognize only a currently registered, fully verified sealed-volume mount. Every other runtime reparse remains a failure, and the ordinary project scan does not traverse the mount.

Sealed locators use the new opaque sealed-evidence contract. They never pass through ordinary `PathSettings`, `ProjectRelativeRawPath`, `SnapshotManifest.v1`, or generic governed-path APIs. The existing `data/raw/yahoo` configuration and historical acquisition command remain unchanged and disabled; there is no implicit sealed-store fallback or remapping.

This is a narrow governance exception, not a relaxation of MRIE containment.

## Crash and recovery behavior

- `BUILDING` or dirty images are preserved as non-evidence and quarantined; they are never auto-promoted or auto-deleted.
- A sealed image without a protected activation attestation is an orphaned candidate. Recovery may only perform the complete read-only verification again before retrying publication.
- A leftover attachment can be reused only after exact image, disk, partition, volume, mount, read-only, ACL, digest, and inventory revalidation. Otherwise it is detached or quarantined explicitly.
- Closing the non-permanent virtual-disk handle should release the attachment after a process crash; actual host behavior must be proven by crash injection and reboot tests.
- An activation attestation whose image is missing, writable, hash-mismatched, identity-mismatched, storage-chain-mismatched, or unverifiable fails closed as `DATA_INSUFFICIENT` for consequential use.
- Duplicate whole-image digest plus equivalent inner identities is idempotent. Any conflicting identity is quarantined.
- Startup remains non-mutating and does not auto-mount, auto-repair, auto-delete, or fall back to `data/raw/yahoo`.

## Existing Checkpoint 3B evidence

The current ignored evidence remains the historical source and must stay untouched. A future one-time replication would require a separate explicit authorization and must:

1. open the original 62-file graph only through governed read-only handles;
2. copy bytes into a new staging image without issuing any source write or metadata-mutation request. Because a read may affect last-access metadata on some configurations, record observable source metadata before and after, require the synthetic prototype to characterize that host behavior, and fail closed for a separate decision on any drift;
3. reconcile each copied path, size, and SHA-256 plus the known total of 918,622 bytes and aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`;
4. preserve the 319-byte consumed marker with SHA-256 `A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5` as evidence, without removing or rewriting it;
5. label the new generation `SEALED_REPLICA` and `MIGRATED_FROM_REJECTED_UNSEALED_SNAPSHOT`;
6. retain the historical run and acquisition identity `8bcd4e`; and
7. state explicitly that sealing is a new custody event, not a new acquisition and not retroactive proof that the old publication race never existed.

After separately reviewed activation, the sealed replica—not the old writable-volume paths—would become the evidence graph referenced by any replacement `COMPLETE` candidate. The originals would remain preserved pending a separately authorized retention decision.

## Windows and project prerequisites

- Windows 8/Server 2012 or later with `VirtDisk.dll`, `OPEN_VIRTUAL_DISK_VERSION_2`, and the Storage APIs; the actual MRIE host version and capabilities must be recorded.
- An uncompressed, non-EFS, local host path beneath the MRIE root.
- A host filesystem that supports a folder mount point and a guest NTFS volume.
- A privileged operation with `SE_MANAGE_VOLUME_PRIVILEGE`; assigning a folder mount point also requires the documented administrative/Backup Operators boundary.
- A separately governed Builder, Sealer, Custodian/publication-coordinator, and Reader permission model.
- A protected, non-writable sealed-image parent directory.
- A project-local implementation with no shared environment, storage, service, cache, or dependency on another project.
- No reliance on the optional Hyper-V PowerShell module. A future implementation may use built-in Storage/DiskPart facilities or a narrow `VirtDisk.dll` wrapper, but that choice must be pinned and independently reviewed.
- No automatic service or scheduler unless separately authorized. Explicit narrow elevated sealing and custody/publication helpers are the smallest likely operational model.

## Required disposable prototype

The next technical step, if separately authorized, is a **synthetic-only disposable feasibility checkpoint**. It must not read the historical raw evidence. Approval requires every Windows test to execute on a capable host; broad privilege-based skips cannot support the decision.

The prototype must prove:

- creation, flush, clean detach, protected host custody, and read-only reattachment of a small synthetic fixed VHDX;
- the exact host-handle/Virtual-Disk share protocol and unchanged whole-image digest across read-only attach/detach;
- rejection of every pre-existing writable handle, writable mapped section, parent/differencing ancestor, VHD Set, or unexpected dependency in the authoritative attached chain;
- write, append, truncate, rename, delete, inner hard-link, alternate-stream, DACL, and ownership attempts by the reader all fail;
- every inner evidence file remains `nlink == 1` before, during, and after a competing-process publication interval;
- a host hard link to the VHDX cannot alter guest content or bypass the DACL/retained handle;
- volume GUID, physical disk, storage dependency, image file identity, and mount point bind exactly and resist mount swaps;
- validation of the custodian-only physical-device identity, the expected volume-GUID root, and exactly one registered mounted folder, with no drive letter, additional mounted folder, or writable filesystem path;
- the narrowly permitted mount point cannot be confused with a junction or symlink;
- crash injection at every lifecycle transition never exposes an invalid `COMPLETE` state;
- dirty images, post-seal writable handles or mappings, writable/persistent remounts, unexpected mounts, ACL/owner drift, activation/catalog injection, image-byte changes, storage-chain drift, inventory drift, and identity mismatch all fail closed;
- orphan and reboot recovery are idempotent and non-destructive; and
- all artifacts are disposable synthetic data beneath the MRIE root.

The prototype must fail the design if any enforcement claim cannot be demonstrated.

## Approval gates

No later gate is implied by approval of an earlier one.

1. **Governance decision:** Accept the inner-evidence invariant scope, threat model, separated publication authority, privileged identity boundary, read-only VHDX direction, protected activation catalog, and exact mount-point exception. Record the accepted choice in a future ADR and architecture amendment.
2. **Synthetic feasibility authorization:** Build and destroy only disposable synthetic images and execute the required host-level tests. No historical raw access.
3. **Synthetic implementation authorization:** Add contracts, Windows integration, recovery logic, doctor/security integration, and synthetic/adversarial tests. No historical raw access and no acquisition.
4. **Historical sealed-replica authorization:** Copy the existing graph read-only into a new protected image and reconcile it exactly. No network, rerun, marker change, or source mutation.
5. **Fresh independent review:** Review the implementation, threat model, executed Windows tests, sealed replica, governance records, and replacement candidate.
6. **Explicit user acceptance:** Only this can accept a replacement Checkpoint 3B candidate.

Migration 2, Checkpoint 3C, Checkpoint 3D, later phases, additional source access, backup, scheduling, and deletion remain outside every gate above.

## Decision criteria

### Go to a synthetic prototype only if

- inner files, rather than the outer container, are accepted as the objects governed by strict link uniqueness;
- Administrator, `SYSTEM`, kernel, physical, Sealer, and Custodian/publication-coordinator compromise are accepted as out of scope;
- narrow privileged sealing and custody/publication helpers plus a separate read-only Reader are acceptable;
- the exact mount-point exception is acceptable; and
- the original ignored raw evidence continues to remain untouched.

### Do not proceed if

- the original same-volume raw paths must remain the directly published objects;
- strict `nlink == 1` must include the outer VHDX on its writable host volume;
- local administrators or the sealer must be unable to alter storage;
- a separate privilege/ACL boundary cannot be provisioned;
- authoritative activation or catalog metadata cannot be protected from the Reader and other untrusted writers;
- any post-seal writable handle, mapped section, parent/differencing ancestor, VHD Set, or unexpected dependency in the authoritative attached chain cannot be excluded;
- protected owner/DACL state cannot be verified or a writable/persistent remount path remains;
- a writable or identity-unbound mount is acceptable; or
- the design would rely only on rechecks, ACLs, attributes, share modes, oplocks, hashes, TxF, or an unprotected external mutable marker.

## Official references

- [Microsoft: Hard Links and Junctions](https://learn.microsoft.com/en-us/windows/win32/fileio/hard-links-and-junctions) — hard links are confined to one volume.
- [Microsoft: `FILE_LINK_INFORMATION`](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_link_information) — native hard-link operation and source-access semantics.
- [Microsoft: `attach vdisk`](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/attach-vdisk) — read-only VHD attachment makes write operations fail and supports an attachment security descriptor.
- [Microsoft: `ATTACH_VIRTUAL_DISK_FLAG`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/ne-virtdisk-attach_virtual_disk_flag) — read-only, no-drive-letter, and lifetime flags.
- [Microsoft: `OPEN_VIRTUAL_DISK_PARAMETERS`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/ns-virtdisk-open_virtual_disk_parameters) — backing-store read-only mode.
- [Microsoft: `AttachVirtualDisk`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/nf-virtdisk-attachvirtualdisk) — privilege, compression/EFS, and access-mode requirements. MRIE's local-only image rule is a stricter project-isolation requirement.
- [Microsoft: `GetVirtualDiskPhysicalPath`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/nf-virtdisk-getvirtualdiskphysicalpath) and [`GetStorageDependencyInformation`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/nf-virtdisk-getstoragedependencyinformation) — binding attached storage to its device and image dependency.
- [Microsoft: `DetachVirtualDisk`](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/nf-virtdisk-detachvirtualdisk) — explicit detach and non-permanent handle-lifetime behavior.
- [Microsoft: Mount a drive in a folder](https://learn.microsoft.com/en-us/windows-server/storage/disk-management/assign-a-mount-point-folder-path-to-a-drive), [Mounted Folders](https://learn.microsoft.com/en-us/windows/win32/fileio/volume-mount-points), and [`GetVolumePathNamesForVolumeNameW`](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getvolumepathnamesforvolumenamew) — filesystem, administrative, and access-path enumeration requirements for a project-folder mount.
- [Microsoft: `Mount-DiskImage`](https://learn.microsoft.com/en-us/powershell/module/storage/mount-diskimage) — VHD/ISO behavior, including ISO's always-read-only mount and VHD administrative requirement.
- [Microsoft: Oscdimg options](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/oscdimg-command-line-options) — ISO/UDF image-authoring alternative.
- [Microsoft: `WIMMountImageHandle`](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/wim/dd851947%28v%3Dmsdn.10%29) — read-only WIM mounting and verification alternative.
- [Microsoft: TxF deprecation](https://learn.microsoft.com/en-us/windows/win32/fileio/deprecation-of-txf) — reason not to introduce TxF as an immutability dependency.

## Design-pass verification

- A final read-only reconciliation found the same 62 files and 918,622 bytes under `data/raw/yahoo`.
- The canonical inventory SHA-256 remained `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`.
- The consumed marker remained 319 bytes with SHA-256 `A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5`.
- Local Markdown-link validation and `git diff --check` passed for the documentation change.
- No VHD, VHDX, ISO, WIM, mount, ACL, identity, service, task, dependency, schema, code, or raw replica was created.

## Current disposition

ADR 0010 now selects the fixed-VHDX/NTFS design as MRIE's required future
production architecture for a filesystem-enforced sealed evidence layer. The
host proof remains incomplete because the ADR 0009 prototype was partial and
left blocking authority, raw-device, storage-chain, crash, reboot, activation,
and cleanup tests unproved. No production storage code, contract, image,
activation, historical replica, or migration is authorized. The remaining
hard-link P1 is still open, and Checkpoint 3B remains rejected and unaccepted.

*September 6, 2026 note:* ADR 0011 subsequently parked this track. The hard-link
finding is disposed of for the authorized root by governance decision (byte
identity plus read-time hash verification, with the residual alias window
accepted as a labeled `BELIEVED` / `NOT_VERIFIED` limitation), and Checkpoint 3B
is closed as "candidate rejected, evidence admitted." The analysis above remains
valid for any future sealed layer.
