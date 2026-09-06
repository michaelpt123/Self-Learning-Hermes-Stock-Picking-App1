# ADR 0010 — Fixed-VHDX/NTFS Sealed-Evidence Production Model

**Status:** Accepted architecture selection, narrowed by ADR 0011 (September 6, 2026) to an optional future sealed-evidence layer that is not a prerequisite for any checkpoint; bounded synthetic implementation gate concluded fail-closed with Mode Run blocked before elevation or mutation; storage track parked; historical activation and replication are not authorized

**Date:** September 1, 2026

## Context

Fresh review of the rejected Checkpoint 3B correction established that ordinary
same-volume hard-link creation cannot be continuously excluded by MRIE's tested
user-mode file-handle protocol. The design-only feasibility pass identified a
generation-scoped fixed VHDX containing NTFS as the preferred project-local
filesystem-enforced direction.

ADR 0009 then authorized one disposable synthetic-only host prototype. Its final
run was `vhdx-synthetic-20260901t145747z-c544137c`, using harness commit
`2365eda2528b53655a7151d6c5bd1aa51545c6cb`. The exact result JSON has SHA-256
`566F5CCD05CD04337EAE116DED2BA5664A4322EE40D09866385A08FB1634D5E6` and
disposition `PARTIAL / HOST_PROOF_INCOMPLETE`: 31 `PASS`, zero `FAIL`, nine
`BLOCKED`, ten `NOT_EXECUTED`, and three `INFO` checks. Cleanup succeeded with
no live residue; passive synthetic artifacts were intentionally preserved.

The prototype supports selected storage-enforcement assumptions but does not
prove the complete production authority, activation, storage-chain, crash, or
recovery model. The user nevertheless authorized the separate recommended step
of selecting the production architecture while keeping implementation and
historical evidence access prohibited.

## Decision

MRIE selects a **generation-scoped fixed VHDX containing one NTFS evidence
volume** as the required production architecture for any future
filesystem-enforced sealed evidence layer.

The selected model has these mandatory properties:

1. Files inside the sealed NTFS volume are the authoritative evidence objects.
   Every authoritative inner regular file must continuously have exactly one
   link from final read-only validation through protected activation.
2. The outer fixed VHDX is a content-addressed protected container. Its whole
   bytes, length, filesystem identity, custody state, and SHA-256 are governed.
   Its host-volume link count is diagnostic only and is not the inner-file
   uniqueness invariant.
3. Building occurs in a private, non-authoritative generation. The image is
   flushed, cleanly quiesced, detached, transferred to protected custody, and
   never made authoritative while writable.
4. Verification and publication use a read-only backing-store open and a
   read-only/no-drive-letter Virtual Disk attachment. The exact image, storage
   dependency, disk, partition, volume, filesystem, mount, inner inventory,
   streams, identities, link counts, sizes, and hashes must reconcile.
5. Exactly one verified project-local mounted-folder path may be recognized by a
   dedicated sealed-volume resolver. This is a narrow exception for that exact
   registered Windows volume mount point; generic MRIE path handling continues
   to reject reparses, junctions, symlinks, UNC paths, and arbitrary mounts.
6. Builder, Sealer, Custodian/publication-coordinator, and Reader authority must
   be independently defined and authenticated. A Reader cannot write, mount,
   remount, detach, activate, replace, or delete authoritative storage.
7. The protected create-once activation attestation is the linearization event
   `L`. It binds the image digest and identity, generation manifest, full inner
   evidence graph, storage/volume identities, read-only verification, code and
   configuration identities, and activation ID. No database row, reader-writable
   marker, or pathname alone is publication authority.
8. Every activated generation is append-only and is never reopened read-write.
   A correction creates a new generation with explicit lineage.

## Threat model

The production claim may cover crashes, concurrent MRIE processes, and ordinary
unprivileged processes under the Reader boundary. It does not claim protection
against a deliberately hostile local Administrator, `SYSTEM`, kernel or storage
driver, trusted Sealer/Custodian, physical access, or offline disk editing.

If any excluded actor must become adversarial, this project-local VHDX/NTFS
model is insufficient; true external WORM or a separately governed kernel-level
control would require a new decision.

## Operator-visible state model

Lifecycle, crash, runtime residue, artifact retention, and eligibility are
orthogonal axes. Implementations must record them separately; one value may not
silently imply another.

### Lifecycle

`ABSENT`, `BUILDING`, `QUIESCED`, `SEALED_UNPUBLISHED`,
`VERIFIED_READ_ONLY`, `PUBLISHING`, `ACTIVE`, or `QUARANTINED`.

### Crash state

`NONE`, `PRE_L_ABORT`, `LINEARIZATION_UNKNOWN`,
`POST_L_REVALIDATION_REQUIRED`, `RECOVERED_ACTIVE`, or `RECOVERY_CONFLICT`.

### Runtime residue flags

Zero or more of `ATTACHED_IMAGE`, `MOUNT_PATH`, `LIVE_CHILD`, and
`IDENTITY_UNVERIFIED`; absence is `NONE`.

### Artifact retention

`REMOVED`, `PASSIVE_PRESERVED`, or `QUARANTINED`.

### Eligibility

`INELIGIBLE`, `REVALIDATION_REQUIRED`, `ACTIVE_VERIFIED`, or
`DATA_INSUFFICIENT`.

`PASSIVE_PRESERVED` is not live runtime residue. Conversely, any attached image,
mount path, live child, or unverified identity fails closed. The system must not
automatically repair, delete, mount, reuse, detach, activate, or promote an
ambiguous generation. Every such action requires explicit identity-bound
operator disposition under a future authorized runbook.

## Crash and recovery requirements

- A crash before `L` produces `PRE_L_ABORT` or `LINEARIZATION_UNKNOWN`, never an
  inferred active generation.
- A crash at or after `L` requires complete protected-attestation and sealed-image
  revalidation before eligibility can become `ACTIVE_VERIFIED`.
- Any conflict, missing object, writable path, identity drift, hash mismatch,
  unexpected storage dependency, mount ambiguity, or unverifiable residue moves
  the generation to `QUARANTINED` or `DATA_INSUFFICIENT`.
- Startup is non-mutating. It does not auto-mount, auto-detach, auto-delete,
  auto-repair, auto-promote, or fall back to the historical writable raw paths.
- Repeated recovery of the same exact identities must be idempotent. Conflicting
  identities require operator-visible `RECOVERY_CONFLICT`.

## Historical evidence semantics

If separately authorized later, a byte-exact copy of the existing historical
Checkpoint 3B graph must be labeled both `SEALED_REPLICA` and
`MIGRATED_FROM_REJECTED_UNSEALED_SNAPSHOT`. It remains provenance-bound to
historical acquisition implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`.
Sealing would be a new custody event, not a new acquisition and not retroactive
proof that the original publication was linearizable.

## Evidence gaps that remain blocking

Before production implementation can be considered proven, separate authorized
work must execute and review at least:

- distinct authenticated Builder, Sealer, Custodian, and Reader principals;
- protection of direct volume/device raw-read paths from the Reader;
- exclusion of writable handles, mapped sections, differencing parents, VHD Set,
  and unexpected storage dependencies;
- complete mount-path, mount-swap, raw-device, ACL/owner, and activation attacks;
- crash injection around every lifecycle transition and `L`;
- orphan, process-crash, and reboot recovery; and
- identity-bound cleanup or quarantine without automatic recursive deletion.

## Explicit non-authorization

This ADR originally selected architecture only. The subsequent user decision
recorded below narrowly authorizes production-shaped source/contracts and
disposable synthetic images, ACLs, mounts, activation, crash injection, and
cleanup tests. It does not authorize identities, services, tasks, dependencies,
machine-wide changes, historical raw or marker access, a historical activation
or replica, migration, another acquisition, Checkpoint 3C or 3D, a replacement
Checkpoint 3B candidate, or Checkpoint 3B acceptance.

The hard-link P1 remains open until a separately authorized implementation and
complete host evidence pass fresh independent review. `docs/CURRENT_PHASE.md`
continues to control operational authorization.

*September 6, 2026 note:* ADR 0011 disposed of that P1 for the authorized root by
governance decision rather than by implementation; see "Narrowing by ADR 0011"
below.

## Consequences and future gates

Any future implementation must follow this model or obtain a new ADR. The next
possible gates remain separate: new authority for the protected namespace and
role model identified by the synthetic implementation outcome; completion of
every blocking host/recovery proof; fresh independent review; historical
sealed-replica authorization and reconciliation; replacement-candidate review;
and explicit user acceptance.

## Subsequent synthetic implementation authorization

On September 1, 2026, the user explicitly authorized the first future gate:
bounded synthetic-only implementation of this ADR and non-reboot host/recovery
tests. The exact operational scope and exclusions are in
[`../manifests/phase3b_sealed_storage_synthetic_implementation_authorization.md`](../manifests/phase3b_sealed_storage_synthetic_implementation_authorization.md).

The authorization permits project-local production-shaped code and disposable
synthetic VHDX/NTFS operations only. It does not activate or access historical
evidence, complete host proof, close the hard-link P1, create a replacement
candidate, or accept Checkpoint 3B.

## Subsequent synthetic implementation outcome

The authorized implementation gate concluded
`FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION`. Production-shaped contracts and focused
synthetic tests passed, but a Windows adversarial regression proved that a
retained directory handle did not prevent same-account namespace rename through
a Reader-controlled parent. Atomic protected child creation does not revoke the
parent's rename or delete-child authority, and DiskPart plus the VHD/mount stack
re-resolve pathnames outside retained handles. A post-operation identity check
could therefore detect redirection only after privileged I/O had escaped the
intended subtree.

The `-Mode Run` regression exercised the entry point but reached only the
controller authority preflight. Both host entry paths reject before elevation
or mutation. Host
containment and recovery remain `NOT_PROVEN`; the hard-link P1 remains open. A
future synthetic host run requires separate authority for a protected
Custodian-owned ancestor chain, control of every relevant ancestor ACL and
surviving Reader handle, distinct authenticated roles where required, and proof
that each privileged pathname consumer remains beneath that namespace. Exact
evidence and exclusions are recorded in
[`../manifests/phase3b_sealed_storage_synthetic_implementation_outcome.md`](../manifests/phase3b_sealed_storage_synthetic_implementation_outcome.md).

## Narrowing by ADR 0011

On September 6, 2026, [`0011-content-hash-evidence-invariant-and-tiered-authority.md`](0011-content-hash-evidence-invariant-and-tiered-authority.md)
narrowed this ADR. The generation-scoped fixed-VHDX/inner-NTFS model remains the
selected design **if** a filesystem-enforced sealed-evidence layer is ever built,
but it is no longer a required production model and is not a prerequisite for
Checkpoint 3B disposition, Checkpoint 3D, Phase 4, or Phase 5. Mandatory property 1
(continuous unique link) applies only inside a sealed generation; for the
authorized root the operative invariant is content-addressed byte identity with
point-in-time link-count validation. The `M:` candidate volume remains
`NONAUTHORITATIVE`; Stage B roles, host proof, R5–R11, and the residue-remediation
rerun are parked with re-entry only by a new ADR after the first Phase 5 report
exists and a second governed source vintage is authorized. The historical
snapshot was admitted as labeled research input; no `SEALED_REPLICA` was created.
The `src/mrie/sealed_evidence` package — the recorded implementation surface of
the synthetic gate, never wired into any runtime path — is preserved together
with its five tests under `archive/phase3b_storage_tooling/`, moved on
September 6, 2026 after the first full gate run measured it below the coverage
gate.
