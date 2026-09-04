# Phase 3B New Internal SSD R1A Replacement Authorization

**Authorization date:** September 4, 2026

**Attempt ID:** `1049e1bfbf8748229d1fa376ee45c8fb`

**User authorization:** "I authorize one fresh, non-elevated, identity-only R1A replacement attempt using corrected commit 89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c. If it succeeds, I also authorize the already-scoped read-only R2 provisioning-readiness audit after the exact SSD identity is recorded and independently reviewed. I do not authorize initialization, partitioning, formatting, drive-letter assignment, security changes, elevation, content access, network access, or migration."

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no implementation checkpoint is active

## Fresh authority and prior-attempt isolation

This is fresh authority only for attempt
`1049e1bfbf8748229d1fa376ee45c8fb`. It does not revive, retry, replay,
supersede, or alter closed attempt `899834234d66425eaa7d56ee2c024e88`,
whose no-storage-query outcome remains permanent.

The R1A replacement must use corrected implementation commit
`89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`, whose exact current binder is:

- path: `scripts/phase3b_new_internal_ssd_identity_binding.ps1`;
- bytes: `24,992`; and
- SHA-256:
  `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`.

No alternate implementation, source change, parameter, selector, target,
interpreter, privilege level, or invocation is authorized. A new execution
freeze must bind the exact script bytes, Windows PowerShell 5.1 interpreter,
verified-memory invocation, clean repository state, and final independent
review before the attempt runs. The execution freeze must consume this one
attempt before invocation. No result restores retry authority.

## Exact R1A scope

One current-token, non-elevated, identity-only invocation may:

1. enforce a non-Administrator, non-SYSTEM effective token with exactly one
   accepted mandatory-integrity SID;
2. query only current Disk 1 through the frozen preliminary selector:
   `Samsung SSD 990 PRO 1TB`, firmware `8B2QJXD7`, NVMe, nominal 1 TB, RAW,
   zero partitions, neither boot nor system, and basic health OK;
3. bind and twice reconcile exact provider-qualified serial, disk and physical
   unique IDs and formats, storage path, Win32 physical-device alias, PnP
   device-instance/location identities, physical object ID, exact bytes,
   model, firmware, bus/media type, and provider aliases; and
4. return only `READY_FOR_R1B_FREEZE` or fail-closed `DATA_INSUFFICIENT` evidence
   through stdout/in-memory capture.

Disk number, model, firmware, and capacity remain selectors/corroboration, not
durable identity. Zero/multiple objects, missing/null/wrong-typed fields,
provider disagreement, selector drift, identity drift, token uncertainty, or a
query failure blocks. The attempt may not inspect partitions, volumes, pools,
system roles beyond the preliminary disk fields, filesystems, mounts, aliases,
BitLocker, reliability, raw sectors, or content; those substantive readiness
facts belong only to R2 after R1B.

## Conditional R1B and R2 authority

Only a successful `READY_FOR_R1B_FREEZE` result permits project-local tracked
R1B governance work. The exact returned provider-qualified hardware identity
must be preserved in an outcome, added to `AGENTS.md` and
`docs/CURRENT_PHASE.md` as the sole `NONAUTHORITATIVE / CREATE_NEW` candidate,
and independently reviewed before any R2 query.

After that barrier, the user's quoted instruction also authorizes one
non-elevated, read-only R2 provisioning-readiness audit under the scope already
defined in
[`phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md`](phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md).
R2 must receive its own reviewed implementation, exact execution freeze,
pre-consumed one-attempt record, and fail-closed outcome. R2 may inspect only
the exact R1B-bound SSD and required global metadata needed to adjudicate
`TARGET-SAFETY-01`; it may not mutate any host object.

The proposed destination remains absent planning state: whole-device GPT, one
aligned Microsoft Basic Data partition, NTFS with 4 KiB allocation units, label
`MRIE_SECURE`, provisional alias `M:`, and path
`M:\Market Rotation Intelligence Engine`.

## Explicit exclusions

Neither R1A nor conditional R2 authority permits:

- UAC, elevation, an elevated child, or SYSTEM execution;
- initialization, clearing, online/offline or read-only changes, partitioning,
  formatting, mounting, labeling, drive-letter or access-path assignment;
- filesystem, BitLocker, Storage Spaces, dynamic-disk, firmware, driver,
  registry, service, task, account, role, ACL, owner, or security changes;
- child enumeration, filesystem-content access, raw-sector reads, write probes,
  historical raw/marker/private access, credentials, or secrets;
- network access, download, package installation, data acquisition, VHDX work,
  migration, cutover, Stage B, replacement-candidate work, Checkpoint 3B
  acceptance, or a later checkpoint; or
- making the candidate authoritative, operational, executable, or usable for
  MRIE storage.

R3 initialization/security configuration and every later relocation stage
remain separately authorization-gated. A successful R2 result is evidence only
and cannot authorize a mutation.
