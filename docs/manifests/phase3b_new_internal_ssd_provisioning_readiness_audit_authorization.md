# Phase 3B New Internal SSD Provisioning-Readiness Audit Authorization

**Authorization date:** September 4, 2026

**User authorization:** "ok lets do the reviewed provisioning-readiness audit followed by separately authorized initialization and security configuration"

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no implementation checkpoint is active

## Authorization construction

The quoted instruction authorizes the non-mutating R1/R2 provisioning-readiness
work in this record. The words "followed by separately authorized" expressly
withhold R3 initialization, provisioning, formatting, drive-letter assignment,
root creation, and security configuration until a later exact user decision.

The user previously reported that the retail SSD was newly purchased and that
the only physical action taken was installing it in the tower. That statement is
preserved as `USER_DECLARED_NEW_DEVICE`; it is not a substitute for observed
identity, layout, role, or data-presence evidence.

## R1A bootstrap identity-binding exception

The preliminary authorized compatibility observation identified exactly one
prospective device with this fail-closed selector:

- current volatile alias: Disk 1 (never authoritative identity);
- friendly name: `Samsung SSD 990 PRO 1TB`;
- firmware: `8B2QJXD7`;
- bus: NVMe;
- nominal capacity: 1 TB / approximately 931.51 GiB;
- partition style: RAW;
- observed partition count: zero;
- observed Windows roles: neither boot nor system; and
- basic Windows status: healthy / OK.

Because the preliminary record did not preserve the exact serial, hardware
unique ID, physical path, and PnP/native identity, R1 uses two barriers rather
than treating Disk 1 or the model as identity. One current-token,
non-elevated, metadata-only identity-binding invocation may query only disk,
physical-disk, Win32 disk-drive, and present PnP disk-device identity/state
fields needed to bind those identifiers. It must require exactly one device
matching every available selector above, capture the exact byte capacity and
all observable stable identities, and repeat the identity read before returning.
Zero matches, multiple matches, selector drift, identity drift, unavailable
stable identity, or any unexpected partition/role/state returns fail-closed
`DATA_INSUFFICIENT` and does not open R2.

This bootstrap may not inspect a filesystem root, enumerate children, read disk
sectors or file content, or infer safety from the volatile disk number. Its sole
purpose is to resolve the otherwise circular requirement to name immutable
hardware identifiers before the substantive R2 audit. The resulting exact
identity must be added to `AGENTS.md` and `docs/CURRENT_PHASE.md` and independently
reviewed before R2 executes.

For this single identity-only read, this record narrowly supersedes the design's
literal ordering phrase "exact declaration before any outside-root inspection";
it does not relax that rule for layout, readiness, root, security, or content
inspection. R1A authority is consumed when the first storage-identity provider
query begins. No retry or substitute candidate is authorized by this record.

## Proposed create-new destination parameters

The exact backing device will be the R1A-bound physical SSD. The proposed but
absent objects and parameters are:

- use the entire dedicated physical SSD as the backing target;
- initialize it as GPT;
- create one aligned Microsoft Basic Data partition using the available usable
  extent;
- format that partition as NTFS with the Windows-default 4 KiB allocation unit;
- volume label `MRIE_SECURE`;
- provisional drive-letter alias `M:`; and
- candidate project path `M:\Market Rotation Intelligence Engine`.

The future partition GUID, volume GUID, NTFS serial, and protected security
descriptor do not exist and cannot be predeclared. If separately authorized R3
creates them, their returned identities must be captured and become authoritative
instead of the `M:` alias. The exact security principals and descriptor remain a
separate R3 decision and are not selected here.

## R1 non-authoritative candidate exception

After successful R1A binding, exactly that hardware-identified SSD is the only
permitted `NON_AUTHORITATIVE / CREATE_NEW` candidate for R2. It is not an MRIE
root and may not hold code, data, evidence, configuration, runtime files, or
credentials. `C:\Projects\Market Rotation Intelligence Engine` remains the sole
authorized and authoritative MRIE root.

This exception lasts only through preservation and independent review of one R2
outcome. R2 authority is consumed when its first storage query begins. Failure
or ambiguity closes the pass without a retry or fallback candidate.

## Authorized R2 action

After R1 exact identity is frozen and reviewed, one bounded, current-token,
non-elevated, read-only audit may:

1. bind and barrier-revalidate the exact serial, hardware unique ID, physical
   path, PnP/native identity, object ID, and all observable device aliases;
2. record bus/media type, exact byte size, firmware, health, operational,
   offline/read-only, cluster, and available reliability state;
3. reconcile the complete partition and unallocated-extent map, every associated
   volume/filesystem/mount/drive/device alias, and any virtual backing chain;
4. record the observable data-presence fact without reading sectors or content;
5. prove that the candidate is not an OS, boot, system, EFI, recovery, pagefile,
   hibernation, or crash-dump target;
6. adjudicate candidate-relevant BitLocker, Storage Spaces/pool, dynamic-disk,
   virtual-disk, cluster, storage-job, and other in-use/management state; and
7. prove absence of collisions for the proposed GPT/partition/volume objects,
   label `MRIE_SECURE`, alias `M:`, and exact project path.

Every required safety fact must be positive and internally consistent. A failed
required query, identity ambiguity or drift, an unexpected partition/volume/data
object, an unsafe role or management relationship, an unhealthy state, or a
name/alias/path collision yields `DATA_INSUFFICIENT` or `NOT_READY`. Only an
exact, stable, physically separate internal/local-fixed NVMe SSD whose observed
state is raw, zero-partition, zero-volume, fully available, collision-free, and
free of every prohibited role/relationship may yield
`READY_TO_PROVISION_NEW`.

## Evidence and unchanged-host boundary

Project-local tracked implementation, tests, static mutation scanning,
authorization, review, and outcome documentation may be created or updated.
Host evidence must be returned in memory/stdout and reduced into the tracked
outcome without writing evidence to another host location. Incidental operating
system logging, telemetry, cache, prefetch, or audit effects are not evaluated.

The audit must assert that it issued no initialization, clear, partition,
format, mount, drive-letter, label, filesystem, BitLocker, pool, dynamic-disk,
ACL, owner, identity, account, registry, service, task, driver, repair,
optimization, or other host-mutation command.

## Explicit exclusions

This authorization does not permit:

- UAC, elevation, or an elevated child;
- initialization, cleaning, partitioning, formatting, mounting, drive-letter or
  label assignment, filesystem creation, BitLocker action, ACL/owner/security
  change, account/role creation, or any other host mutation;
- raw-sector reads, child enumeration, or opening/reading file content outside
  the current authoritative root;
- access to historical raw evidence, the consumed marker, private MRIE
  artifacts, credentials, secrets, or another project;
- network access, downloads, package installation, acquisition, VHDX work,
  migration, cutover, Stage B, a replacement candidate, Checkpoint 3B
  acceptance, or a later checkpoint; or
- making the candidate authoritative or operational.

R3 provisioning/security configuration, R4 post-provision audit, roles,
protected runtime construction, synthetic reproof, reboot/power-loss proof,
migration, and cutover remain separately authorization-gated.
