# Phase 3B Protected-Root Relocation Design

**Status:** `PARKED BY ADR 0011 (September 6, 2026)` — design remains `CONDITIONALLY_FEASIBLE`; the dedicated SSD was later installed, provisioned as `MRIE_SECURE` at `M:`, and given a non-authoritative candidate root, after which the R4 readiness audit returned `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP` and the one-shot residue remediation stopped before controller attestation; R5–R11 and Stage B are parked with re-entry only by a new ADR

**Design date:** September 2, 2026

**User authorization:** Design-only protected-root relocation pass

**Current authorized root:** `C:\Projects\Market Rotation Intelligence Engine`

**Exact destination:** Historical at design time: none selected. Later: Samsung 990 PRO 1 TB NVMe (unique ID `eui.0025384561419547`), volume `MRIE_SECURE` GUID `{73d9852e-d279-4337-8375-6da66d762103}`, alias `M:`, candidate root `M:\Market Rotation Intelligence Engine` (`NONAUTHORITATIVE`); the same-disk alternative was closed after two `UAC_CANCELLED` preflights

**R0 acceptance:** Target class accepted September 2, 2026

**Discovery outcome:** Complete; `DATA_INSUFFICIENT / CANDIDATE_DEVICE_ABSENT` at design time; the device was subsequently installed and provisioned (see `manifests/phase3b_new_internal_ssd_*` and `manifests/phase3b_r4_*`)

**Checkpoint status:** Checkpoint 3B closed as "candidate rejected, evidence admitted" under ADR 0011; Research Slice 1 proceeds at the `C:` root

**Governing evidence architecture:** ADR 0010 narrowed by ADR 0011 to an optional future sealed layer; the `C:` root remains sole authority

**Historical evidence and consumed marker:** Not accessed; access remains prohibited

## Executive disposition

Relocation is conditionally feasible. The recommended destination class is a
dedicated local fixed NTFS volume used only by MRIE, with a protected volume
root and the complete MRIE project beneath it. The future authoritative object
would be the exact volume identity plus the exact project-root identity. A
drive letter would be only a reconciled operational alias.

This must be a whole-project control-plane relocation, not an evidence-only
second root. Trusted code, configuration, the repository, the sealed-image
custody namespace, mount coordination, the activation catalog, and the
eventual evidence graph must all be beneath the protected root. Otherwise a
Reader that can mutate the current project tree could redirect the privileged
code or configuration even if the evidence files themselves were elsewhere.

The design does not select an exact device, volume, drive letter, volume GUID,
path, size, backing topology, account, security descriptor, or migration date.
Those facts require later, separately authorized host work and user decisions.
The current root remains the sole authorized and authoritative MRIE root.

## Controlling facts

1. Stage A is closed with disposition
   `NOT_READY / BROAD_PRINCIPAL_DANGEROUS_ALLOW`.
2. The accepted Stage A evidence records broad ordinary-principal
   create-subdirectory authority on `C:\` and broader add, delete, and metadata
   mutation implications on `C:\Projects` and the current MRIE root.
3. The existing synthetic ADR 0010 harness correctly blocks before elevation
   or mutation because a retained directory handle cannot prevent a
   Reader-controlled ancestor rename.
4. Windows VHD and mounted-folder consumers resolve pathnames outside MRIE's
   retained file handles. A protected leaf cannot compensate for mutable
   ancestors or untrusted execution dependencies.
5. ADR 0010 still requires a generation-scoped fixed VHDX containing the
   authoritative inner NTFS evidence graph. Protected-root relocation supplies
   the missing host control-plane and ancestor boundary; it does not replace
   the inner evidence architecture.
6. The hard-link P1, complete host containment, recovery proof, historical
   sealed replication, replacement-candidate review, and Checkpoint 3B
   acceptance all remain open.

## Scope of this pass

This pass defines:

- the acceptable destination class and rejected alternatives;
- the protected-root identity and authority invariants;
- the relationship between the relocated host root and ADR 0010's inner VHDX;
- the root-transition, rollback, quarantine, and continuity model;
- the migration classes and handling rules; and
- the separately authorized stages required before any real relocation.

This pass did not:

- inspect a candidate volume, drive, directory, ACL, SACL, owner, alias,
  capacity, partition, or device;
- enumerate anything outside the current authorized root;
- create, format, attach, mount, assign, resize, move, copy, rename, delete, or
  change security on a destination, storage object, mount, account, or
  security boundary;
- create an account, group, credential, token, service, task, driver, Windows
  feature, package, dependency, VHDX, volume, mount, marker, or activation;
- read, enumerate, hash, copy, relink, or change metadata on the historical raw
  graph or consumed marker;
- use the network, Yahoo/yfinance, another provider, or acquisition code; or
- begin Stage B, a migration, a later checkpoint, a replacement candidate, or
  an acceptance action.

## Destination-option decision

| Destination class | Disposition | Reason |
| --- | --- | --- |
| Dedicated local fixed NTFS volume with a protected volume root and complete MRIE child | **Recommend conditionally** | Removes the shared `C:\Projects` ancestor, permits an MRIE-only owner/DACL boundary, and gives the control plane a volume-root trust anchor. |
| New top-level directory directly beneath `C:\` | **Not currently eligible** | It removes `C:\Projects` but retains the broad create-subdirectory condition that the accepted Stage A gate treats as blocking. Reconsideration would require a new architecture amendment and executable bootstrap proof. |
| New child or folder mount beneath `C:\Projects` or the current MRIE root | **Reject** | The failed shared ancestor remains in every privileged pathname. |
| ACL changes to `C:\Projects` or `C:\` | **Reject for this direction** | `C:\Projects` is shared, sibling impact cannot be assessed within MRIE's isolation boundary, `C:\` is machine-wide, and ACL changes do not revoke surviving handles. |
| Evidence-only protected second root while code/configuration remain current | **Reject as final architecture** | Leaves the privileged execution and configuration control plane in the failed namespace and violates the one-authoritative-root objective. |
| Project-root VHDX whose backing file is under the current root | **Reject** | Moves the same redirection problem to the outer VHDX pathname. |
| Project-root VHDX backed by an independently protected path | **Conditional alternative** | Eligible only if the complete backing-file ancestor chain independently satisfies this design; it cannot bootstrap trust from the current root. |
| UNC, network, cloud, or shared-project storage | **Reject under current charter** | Breaks the local, independent, project-contained boundary and would require a new architecture decision. |

Replacing ADR 0010 with true external WORM or another non-path-based design
remains a separate future architecture decision, not part of relocation.

## Preferred target model

The exact names below are placeholders, not authorized paths:

```text
dedicated local fixed NTFS volume
  -> protected volume root
    -> <DEDICATED_MRIE_VOLUME>:\Market Rotation Intelligence Engine
       -> .git, source, configuration, scripts, tests, documentation
       -> project-local runtime and trusted execution dependencies
       -> data/evidence/staging
       -> data/evidence/images
       -> data/evidence/mounts
       -> protected activation catalog
       -> reports and authoritative host-proof evidence
```

The dedicated host volume protects the complete MRIE control plane. ADR 0010's
generation-scoped fixed VHDX remains a separate inner storage boundary beneath
that root. The inner VHDX contains the authoritative uniquely linked evidence
files and is attached read-only for verification/publication. The outer host
volume does not replace the inner VHDX, and the inner VHDX cannot compensate
for an unprotected host root.

The security identity of the future root is:

- exact volume GUID and frozen observed volume characteristics revalidated at
  every authorization and runtime barrier;
- exact native volume and filesystem identity;
- exact project-root native file identity;
- canonical final path and approved relative path;
- exact owner and canonical protected security descriptor; and
- the complete approved alias set.

A drive letter is a convenience alias only. Every privileged operation must
resolve and reconcile it to the exact frozen volume identity before use. The
privileged path must use the bound volume/object identity or canonical volume
path where the API permits it. A user-session `SUBST`, per-session device
mapping, junction, symlink, folder mount through the old tree, or compatibility
redirect is not authoritative and must fail closed.

The destination must be local fixed NTFS, dedicated to MRIE, uncompressed,
non-EFS, non-UNC, and not reached through a reparse point. If the dedicated
host volume is itself virtual, its backing file and every ancestor must already
be independently protected; the current root cannot be that backing path.

## Root and role authority invariants

Before any Reader token exists, a future implementation must establish all of
the following:

1. The exact Custodian SID is the owner of the dedicated volume root, MRIE
   root, custody namespace, sealed-image namespace, mount-coordination
   namespace, and activation catalog under an explicitly frozen trustee model.
2. Governing DACLs are canonical and protected from inheritance. Broad
   principals such as `Everyone`, `Authenticated Users`, and `BUILTIN\Users`
   have no dangerous mutation authority on the volume root, project root, or
   any trusted descendant.
3. Builder, Sealer, and Reader are not owners of a protected ancestor. They
   cannot create, add, write, append, change attributes or extended attributes,
   delete, delete-child, rename/dispose, create links or reparses, change
   security, take ownership, request generic write, or request generic all on
   an undocumented object.
4. Reader receives only exact traverse/read rights needed for the verified
   activation and evidence view. Reader receives no path or device access to
   the backing VHDX, raw disk, raw volume, custody namespace, or activation-
   creation namespace.
5. Builder can mutate only its private build subtree. Sealer can validate and
   quiesce only its handoff scope. Custodian alone performs the identity-bound
   custody transfer, read-only attachment/mount coordination, and activation
   event `L`.
6. Custodian is the sole role principal with control of the protected root,
   custody, and catalog. If Windows operation requires `SYSTEM`,
   `BUILTIN\Administrators`, or another OS trustee to share control, a later
   decision must explicitly amend the role-gate requirement, name every trusted
   co-controller and exact right, and freeze that exception. It cannot be an
   accidental broad grant or be described as Reader isolation.
7. Owner, DACL, SACL/mandatory-label state, inheritance, conditional/object ACE
   semantics, reparse state, native file identity, volume identity, final path,
   and alias bindings are observed and reconciled by a future authorized audit.
8. The future claim is bounded to the named Builder, Sealer, and Reader SIDs;
   every process, token, job, logon LUID, handle, and mapping created by the
   harness; and every observed handle or mapping that references the candidate
   volume/root identities. The candidate is provisioned offline and without a
   Reader-visible alias before those role tokens exist. Every scoped surviving
   mutation-capable reference must reconcile to zero. Applying an ACL never
   counts as revoking an already issued handle or token, and the design does
   not make an unbounded claim about every Windows process.

The role creation and launch ordering from the protected-namespace role-gate
proposal remains mandatory: disposable Builder, Sealer, and Reader accounts
must be created atomically disabled; their SIDs may be placed in exact DACLs;
the complete namespace is protected before the first usable token; and every
role runs in an authenticated, no-breakaway, kill-on-close job with complete
process, token, handle, mapping, and logon-LUID accounting.

Disabling an account does not invalidate an already issued token. Authority
transitions therefore require proof that bounded jobs, children, tokens,
handles, and mappings have ended, not merely an account-disabled flag.

## Trusted execution closure

Relocation is insufficient if an elevated worker loads mutable code,
configuration, libraries, environment state, or command resolution from the
old root or another Reader-writable location. A future synthetic proof and
migration must bind the complete trusted execution closure, including:

- the exact committed source and test identities;
- the interpreter and project-local environment identity;
- imported modules, native libraries, PowerShell modules, and helper binaries;
- configuration, lockfile, CLI arguments, environment allowlist, working
  directory, and temporary/output directories;
- Git repository/configuration identity needed by a preflight; and
- the exact host harness, evidence schema, command, and cleanup implementation.

The privileged worker must launch from the protected destination and may use
only explicit trusted OS facilities plus protected project-local dependencies.
It must not import from user-site paths, inherit an untrusted `PATH` or module
path, execute a script from the old root, or publish authoritative evidence
back into the old root. A report copy outside the protected destination is
non-authoritative unless its exact bytes are bound by the protected evidence
root.

## Protected root authority and split-brain prevention

A future cutover requires a versioned protected
`mrie.root_authority.v1` attestation inside the Custodian-controlled destination
catalog. It is not a pathname marker. It binds:

- root-transition ID `R`, destination volume GUID/native identity, destination
  root file ID, exact canonical path, and approved aliases;
- the accepted root-governance decision, code/configuration identities, and
  exact authorized privileged entrypoints;
- the retired source-root volume/root identities, retirement record, and
  quarantine security identity; and
- the transition state, creation authority, canonical bytes, and SHA-256.

Every privileged MRIE entrypoint—including storage, activation, publication,
recovery, migration, security, and elevated worker paths—must open that
attestation from its own bound project-root identity and prove that its own
final volume/root identities match. Doctor and every canonical non-privileged
runtime entrypoint must perform the same root-authority check before treating a
project tree or evidence object as current. A CLI argument, environment
variable, current directory, drive letter, copied attestation, or newest
timestamp cannot override a mismatch. An attestation copied to another root
still binds the wrong native identities and fails closed.

Before `R`, the destination may contain only a protected
`NON_AUTHORITATIVE_CANDIDATE` record and cannot claim to be active. At cutover,
the old root receives the exact reviewed retirement governance state and is
removed from every allowed entrypoint. Its bytes may remain physically
executable by the trusted Custodian until later removal, but they are
permanently non-authoritative: they cannot satisfy the protected root-attestation
check or produce an accepted activation, publication, recovery, migration, or
checkpoint result. The old root's `AGENTS.md` and current-phase view must be
replaced by or fronted with an exact reviewed retired-root instruction before
`R`; leaving its local governance self-authorizing is a split-brain failure.

The exact storage and discovery mechanism for `mrie.root_authority.v1` must be
selected and proven before implementation. It must remain project-local to the
dedicated volume, Custodian-controlled, Reader-nonwritable, and independent of
the retired ancestor chain.

## One-authoritative-root and transition model

Cross-volume relocation cannot preserve filesystem object identity and cannot
be treated as an atomic rename. Later work therefore requires two different,
time-bounded exceptions that must never be conflated:

1. a **non-authoritative candidate-root exception** beginning with R1 and
   continuing only through destination provisioning, audit, and synthetic
   proof; it contains no historical evidence and is never an operational MRIE
   root; and
2. a later **full-migration exception** beginning only after the R8 migration
   freeze is authorized and continuing through reviewed cutover and
   post-cutover reconciliation.

Neither exception changes the sole authorized root before cutover or permits a
permanent dependency between roots. The final transition uses a protected
create-once root-transition event `R`.

`R` must bind at least:

- the old and new canonical root paths, volume identities, root file IDs,
  owner/security-descriptor hashes, and approved aliases;
- the frozen authorization, migration implementation, command, configuration,
  source commit, repository graph, and evidence-root identities;
- the exact source and destination inventories and byte digests for every
  migrated authoritative class;
- every deliberately rebuilt, omitted, quarantined, or separately retained
  class and its reason;
- historical raw/marker lineage without implying a new acquisition or
  retroactive publication validity;
- destination readiness, synthetic host/recovery proof, and independent-review
  identities;
- the exact source-root quiescence, zero-surviving-handle result,
  identity-bound retirement/quarantine action, retirement record, protected
  security state, and explicit historical raw/marker pathname and effective-
  access consequences;
- the canonical `mrie.root_authority.v1` bytes and SHA-256 plus every
  privileged/canonical entrypoint identity that must enforce it; and
- the effective cutover time and new authorized-root declaration.

The transition states are:

- `CURRENT_ROOT_ACTIVE`: the present root is authoritative; no destination is
  operational.
- `DESTINATION_STAGING`: a future destination exists but is non-authoritative
  and must not run MRIE.
- `DESTINATION_PROTECTED`: destination identity and security are exact, but no
  root cutover has occurred.
- `SYNTHETIC_REPROOF_PASSED`: the destination passed all authorized synthetic
  namespace, role, VHDX, activation, crash, recovery, and cleanup gates.
- `MIGRATION_STAGED`: a complete authorized destination copy is reconciled;
  current root still controls.
- `CUTOVER_PENDING`: every independently reviewed pre-`R` condition is live
  and guarded, all old-root processes and workspaces are stopped, and the
  destination-resident trusted coordinator is the only cutover actor.
- `SOURCE_ROOT_QUARANTINED`: the old root has been identity-bound, denied to the
  scoped Reader, removed from every allowed operational entrypoint, and made
  permanently non-authoritative under the exact reviewed retirement plan;
  zero scoped mutation-capable process, token, mapping, or handle survives.
  Trusted Custodian execution remains a threat-model exclusion, but even that
  tree cannot satisfy the root-authority check. No root becomes active until
  `R` is created and revalidated.
- `NEW_ROOT_ACTIVE`: `R` exists, binds the already proved source-root
  quarantine, reconciles, and declares the new root the sole operational
  authority.
- `ROOT_TRANSITION_CONFLICT`: `R` or either root is ambiguous; all MRIE
  operation fails closed pending explicit disposition.

A failure before source-root quarantine leaves the current root authoritative.
Exact destination residue is quarantined or removed only by separately
authorized identity-bound cleanup. A failure after source-root quarantine but
before or around `R` leaves no assumed active root and enters
`ROOT_TRANSITION_CONFLICT`. It is never resolved by choosing the newest
timestamp or the path that happens to exist. Both roots remain operationally
inactive until complete revalidation and explicit disposition resolve it.

`R` may be created only after the old Codex workspace and every scoped process
using the old root have stopped, scoped surviving handles/mappings/tokens
reconcile to zero, the destination root-authority enforcement is live, and the
old root has been retired under an exact reviewed mechanism. That mechanism
must include a protected create-once retirement record, an exact retired-root
governance instruction, and removal of the old code, configuration, scripts,
imports, and runtime paths from every accepted entrypoint. Any old-root
DACL/owner change, root-level governance change, pathname consequence, or
effective-access effect on historical raw evidence and the consumed marker
requires exact explicit authority in the cutover plan. Historical raw and
marker bytes may not be rewritten.

After `R`, there is no automatic rollback to the old root. A rollback requires
separate authorization and proof that no post-cutover divergence occurred.
The old root must not be automatically deleted, reused, linked, redirected, or
silently retained as a fallback. Post-cutover work may review or strengthen its
retention state, but first retirement/quarantine is part of the cutover
precondition rather than a deferred disposition.

## Migration classes and lineage

A future migration freeze must classify every project-local object before
copying anything:

| Class | Future handling |
| --- | --- |
| Git repository and tracked project files | Reconstruct or copy under a frozen clean commit/repository identity; reconcile exact tracked bytes and history. |
| Trusted runtime/configuration state | Move only under an explicit manifest and destination security boundary; eliminate operational absolute references to the old root. |
| `.venv` and path-bound generated environments | Rebuild at the new root from the exact accepted lock and trusted package inputs; do not byte-copy path-bound launchers and claim reproducibility. Any package installation or network use requires its own authorization. |
| Caches, temporary files, coverage output, and disposable build residue | Rebuild or omit according to a frozen policy; never let omission hide an authoritative artifact. |
| Historical raw graph and consumed attempt marker | Access and byte-exact copying require a later explicit read-only authorization. Open only through governed read-only handles; record observable source metadata before and after copying, explicitly characterize possible last-access effects, and fail closed for separate disposition on any unexpected drift. Preserve bytes, hashes, acquisition lineage, consumed status, and limitations. Any ordinary relocation copy is labeled and quarantined as `RELOCATED_UNSEALED_REJECTED_SOURCE`; it is excluded from runtime fallback, publication, activation, and replacement-candidate evidence until a separately authorized sealed replica succeeds. No rerun, rewrite, or marker reset. |
| Warehouse, reports, private portfolio record, secrets, and other ignored state | Inventory and handling require exact later authority appropriate to each sensitivity and retention rule; private data must remain ignored and must not enter Git. |
| Prototype and failed-gate artifacts | Preserve, quarantine, or omit only through a recorded retention decision; never rewrite historical evidence. |

Cross-volume destination files necessarily receive new filesystem identities.
They are relocation descendants bound by byte identity and lineage, not the
same filesystem objects. Historical manifests, commits, hashes, and old path
statements remain immutable historical facts. Only current operational
configuration and governance adopt the new root at `R`.

No junction, symlink, folder mount, `SUBST`, path shim, or compatibility redirect
may point the old root to the new root. Such an alias would restore dependence
on the failed ancestor chain.

## Future authorization sequence

No stage below is authorized by this design. Approval of one stage never
implies approval of the next.

1. **R0 — Design acceptance and target-class selection.** The user accepts,
   rejects, or amends this dedicated-volume direction and identifies whether an
   existing MRIE-dedicated volume is available or a new logical volume/root
   would be created on a separately identified existing safe backing target.
2. **R1 — Candidate-root governance exception and exact declaration.** Before
   any outside-root inspection, record the candidate in `AGENTS.md` and
   `docs/CURRENT_PHASE.md` as a non-authoritative staging exception. For an
   existing volume, declare its expected exact volume/root identity and path.
   For create-new, declare the exact existing backing disk/unallocated extent
   or independently protected backing directory, the proposed volume/root
   parameters and path, and the requirement that the new object/name be absent.
   Freeze the permitted R2–R7 operations, duration, evidence output, cleanup,
   and prohibition on historical/private content. The declaration is not an
   authorized or operational MRIE root and cannot satisfy root authority.
3. **R2 — Exact target-safety and destination readiness audit.** Inspect only
   the declared existing candidate or create-new backing target under non-
   mutating authority. Bind physical-device path, frozen observed hardware/
   virtual unique IDs with barrier revalidation, bus/media type, size,
   partition style and complete partition/extent map, every volume,
   filesystem, mount/drive/device alias, observable data-presence fact, and any
   virtual backing chain. Prove it is not an OS, boot, system, recovery,
   pagefile, hibernation, or crash-dump target. Record BitLocker, Storage
   Spaces/pool, dynamic-disk, and every other in-use/management status; any
   state not expressly shown safe for the exact proposed action blocks. A
   device number or drive letter is never sufficient identity. For an existing
   candidate, absence or identity ambiguity is `DATA_INSUFFICIENT` or
   `NOT_READY`. For create-new, the backing target must exist and pass every
   safety check while the proposed new volume/root and name must be absent;
   proved absence with no collision is the positive disposition
   `READY_TO_PROVISION_NEW`, not missing evidence. “Contains data” means
   unapproved data that the proposed action could overwrite or strand; expected
   NTFS system metadata on an approved otherwise-empty existing volume is
   recorded but is not automatically disqualifying. Audit authority cannot
   create, provision, format, or protect anything.
4. **R3 — Protected destination provisioning.** Separately authorize the exact
   device/volume/path mutations, elevation, creation, formatting or assignment
   if any, owner/security descriptors, residue plan, and identity-bound cleanup.
   The user must approve the exact R2-bound backing target, R2 disposition, and
   destructive/data-loss scope; generic disk, partition, drive-letter, or size
   descriptions are not enough. Create-new provisioning requires
   `READY_TO_PROVISION_NEW`. Repartitioning or formatting a target containing
   unapproved data or any system-relevant target is outside this design.
   Immediately before the first mutation, R3 must rerun `TARGET-SAFETY-01`
   beneath retained backing-target identities and revalidate the complete
   layout, extents, aliases, use state, and proposed-name/object absence. Any
   drift or collision aborts before opening, overwriting, formatting, or reusing
   the encountered object. Creation must use an exact collision-failing,
   no-replace primitive; an existing object is never adopted as the new
   candidate.
5. **R4 — Post-provision protected-root readiness audit.** Reconcile the exact
   volume/root and backing identities, aliases, security metadata, actual
   access, and bounded handle/token/process state. A fresh result is required;
   the consumed Stage A result is historical and cannot be reused.
6. **R5 — Protected trusted-runtime construction and verification.** Copy the
   exact frozen tracked synthetic source/harness bundle into the candidate and
   construct its interpreter environment inside the protected root from the
   exact lock and separately authorized trusted package inputs. Do not copy or
   execute the old path-bound `.venv`, use user-site packages, or inherit old-
   root imports. Network/package installation is not implied. If the complete
   trusted execution closure cannot be built and hashed without an additional
   authority, return `DATA_INSUFFICIENT`.
7. **R6 — Relocated synthetic role and ADR 0010 reproof.** Execute only the R5-
   frozen candidate-mode runtime, create the bounded disposable roles, and run
   the complete non-reboot mandatory matrix. Candidate mode is synthetic and
   cannot publish or activate historical/canonical evidence. No historical raw
   or marker access.
8. **R7 — Reboot/power-loss proof and fresh independent review.** Separately
   exercise the still-open recovery boundary and review the complete candidate,
   runtime, namespace, role, and host evidence before any historical migration.
9. **R8 — Migration freeze and inventory.** Separately authorize the later
   full-migration two-root exception and read-only source inventory, including
   exact historical raw/marker and sensitive ignored-artifact handling; record
   observable historical source metadata and possible last-access behavior
   before/after governed reads; and freeze migration code, manifests, root-
   authority enforcement, old-root retirement/quarantine, rollback, and
   cleanup.
10. **R9 — Pre-cutover independent review and execution freeze.** Review the
    exact R8 inventory, migration/retirement implementation, source-metadata
    protocol, manifests, schemas, command, destination identity, protected root
    authority, authorization, rollback/conflict behavior, and old-root pathname
    and ACL consequences. Freeze exact reviewed identities before any full-root
    copy or retirement mutation.
11. **R10 — Full-root copy, source retirement, and protected cutover.** Copy
    only under retained source/destination guards; record source metadata before
    and after every governed historical copy and fail closed on unexpected
    drift; label and quarantine the copied raw graph and marker as
    `RELOCATED_UNSEALED_REJECTED_SOURCE`; reconcile every required class; stop
    the old workspace and scoped processes; prove zero scoped surviving
    mutation-capable handles/tokens/mappings; perform the exact identity-bound
    old-root retirement/quarantine; create `R` only after that quarantine and
    root-authority enforcement revalidate; update the sole authorized root; and
    reopen Codex only at the new root. This stage requires explicit authority
    for every old-root DACL, owner, governance-state, pathname, and historical
    effective-access effect.
12. **R11 — Post-cutover independent review and retained-source disposition.**
    Independently review the exact root transition, destination, root-authority
    enforcement, and already quarantined source. Any later retention hardening,
    archival move, or removal of the old root is a separate destructive decision
    and must not be automatic.

Only after those gates may separately authorized work address a historical
sealed replica, replacement Checkpoint 3B candidate, fresh candidate review,
and explicit acceptance. Checkpoints 3C and 3D remain separate.

## Minimum future gate additions

The mandatory matrix in
[`manifests/phase3b_protected_namespace_role_gate_proposal.md`](manifests/phase3b_protected_namespace_role_gate_proposal.md)
remains applicable and must be superseded by a newly frozen destination-aware
authorization. At minimum, it must add:

| ID | Required result |
| --- | --- |
| `CANDIDATE-GOV-01` | Before any outside-root access, `AGENTS.md` and current authorization bind one exact non-authoritative candidate, permitted stages, duration, content exclusions, evidence outputs, and cleanup; it cannot satisfy active-root authority. |
| `TARGET-SAFETY-01` | Before provisioning, read-only evidence binds and revalidates the exact disk/backing target, frozen observed unique IDs, physical path, complete partition/extent and alias map, unapproved-data presence, in-use state, absence of OS/boot/system/recovery/pagefile/hibernation/crash-dump roles, and explicitly adjudicated BitLocker/Storage-Spaces/dynamic-disk status; drive letter or device number alone is rejected. For create-new, the safe backing target exists while the proposed volume/root and name are proved absent without collision, yielding `READY_TO_PROVISION_NEW`. R3 repeats the complete check under retained identities at the final pre-mutation barrier and uses collision-failing no-replace creation; any drift or newly existing object aborts before open, overwrite, format, or reuse. |
| `ROOT-VOLUME-01` | Exact dedicated local fixed NTFS volume GUID, native identity, root identity, filesystem properties, capacity policy, and no unexpected, unprotected, or identity-unbound backing dependency or alias. |
| `ROOT-ACL-01` | Exact protected owner/DACL/SACL/inheritance model and actual token denial of every undocumented mutation/security right on the volume root, project root, and trusted descendants. |
| `ROOT-ALIAS-01` | Every drive-letter, volume-GUID, device, and mount alias reconciles; session-local or old-tree aliases fail closed. |
| `EXEC-CLOSURE-01` | A protected destination-local runtime is constructed and hashed from the exact lock and trusted inputs without copying/using the old `.venv`; every privileged executable, script, import, library, configuration, environment input, working/temp/output path, and helper is bound to the protected root or an explicit trusted OS identity. |
| `ROOT-ORDER-01` | Root protection and all trusted descendants exist before the first disposable-role token. Every named role SID, harness-created process/token/job/logon, and observed handle/mapping referencing the candidate identities is bounded; every scoped mutation-capable survivor reconciles to zero without claiming all Windows processes were enumerated. |
| `ROOT-AUTH-01` | Canonical `mrie.root_authority.v1` binds `R`, exact destination and retired-source identities, code/governance, approved entrypoints, and quarantine; every privileged and canonical runtime entrypoint opens it relative to its bound self-root and rejects absent, copied, replayed, conflicting, or root-mismatched authority. |
| `ROOT-REPROOF-01` | Every mandatory role, namespace, path-consumer, storage, read-only, mount, device, inner-graph, activation, crash, recovery, and cleanup result executes and passes at the destination. |
| `MIGRATION-01` | Exact source/destination inventories, byte identities, lineage, rebuild/omit decisions, sensitive-artifact handling, cross-volume identity changes, and observable historical raw/marker metadata before and after each governed copy reconcile; possible last-access effects are characterized and any unexpected drift fails closed. |
| `HISTORY-RELOCATION-01` | Every ordinary copied historical raw/marker object is labeled and quarantined `RELOCATED_UNSEALED_REJECTED_SOURCE`, remains non-authoritative, and is unreachable by runtime fallback, publication, activation, or replacement-candidate evidence pending separately authorized sealed replication. |
| `ROOT-R-01` | Create-once transition event `R` binds the complete authorized root change; conflict and replay fail closed. |
| `OLD-ROOT-01` | Before `R`, the old workspace and scoped processes stop, scoped mutation-capable handles/tokens/mappings reconcile to zero, the old `AGENTS.md`/current-phase state is retired, and exact identity-bound quarantine removes the old root from code, configuration, imports, publication, fallback, aliases, schedulers, dependencies, and root authority. Trusted Custodian execution remains possible but permanently non-authoritative; every ACL/path/effective-access consequence is explicitly authorized and bound. |

Any `BLOCKED`, `NOT_EXECUTED`, `NOT_PROVEN`, unexpected skip, identity
ambiguity, post-operation-only containment claim, or need to change a shared
ancestor makes the corresponding future gate fail closed.

## Threat model

The relocated model may protect against ordinary unprivileged Reader
processes, concurrent MRIE processes, pathname substitution, hard-link and
reparse attempts, crashes, and guest-volume mutation attempts.

It does not claim protection against a deliberately hostile Administrator,
`SYSTEM`, kernel or storage driver, physical/offline editor, trusted Custodian,
or trusted privileged Sealer. If the everyday interactive Windows SID is the
Custodian, every process running with that SID remains trusted by this model.
Protecting against malware or misuse under that same SID would require a
separate Custodian identity or stronger external/WORM architecture.

## Governance changes required at eventual cutover

Before `R`, a separately reviewed governance change must:

- accept the destination class and exact destination, likely through a new ADR
  while preserving ADR 0010;
- authorize first the narrow non-authoritative candidate-root exception for
  audit/provisioning/synthetic proof and later the distinct full-migration
  two-root exception, without creating a permanent cross-root dependency;
- amend the authorized project root in `AGENTS.md`, `docs/CURRENT_PHASE.md`,
  project memory, architecture/root records, and current operational
  configuration only at cutover;
- retain all historical documents and paths unchanged as historical facts;
- reopen tooling and the Codex workspace from the destination; and
- record old-root quarantine and the separately pending retention/removal
  decision.

The current authorized root field is intentionally unchanged by this design.

## Design-pass verification and present boundary

This design was reconciled against ADR 0010, the synthetic implementation
outcome, the protected-namespace role-gate proposal, and the consumed Stage A
outcome. It preserves separate destination, provisioning, synthetic-proof,
reboot/review, migration-freeze, pre-cutover-review, cutover, and retirement
gates.

No host security metadata or destination was inspected. No historical raw or
marker artifact was accessed. Apart from the project-local governance records
created or updated to preserve this pass, no executable source, runtime
configuration, dependency, ACL, account, VHDX, volume, mount, destination, or
host security/storage object was changed.

## R0 acceptance record

On September 2, 2026, the user explicitly accepted the dedicated local fixed-
NTFS volume direction. This completes R0's target-class decision. The user did
not state whether an existing MRIE-dedicated local drive/volume is available,
so the existing-volume versus create-new branch remains unresolved.

R0 acceptance does not select an exact device, disk, backing target, extent,
volume, GUID, drive letter, path, size, alias, or security descriptor. It does
not authorize host discovery, candidate inspection, the R1 outside-root
governance exception, R2 audit, provisioning, formatting, ACL/owner changes,
accounts, roles, VHDX operations, migration, cutover, network access, or
historical raw/marker access. The current root remains the sole authorized and
authoritative MRIE root.

The next required user declaration is one of:

- an existing local drive/volume is available and intended to become dedicated
  to MRIE, with its known drive letter or other user-known identifier; or
- no existing dedicated drive/volume is available and a create-new backing-
  target path must be designed later.

That declaration supplies planning context only. R1 still requires a separate
exact authorization and governance update before any outside-root inspection.

## Superseding bounded discovery authorization

Later on September 2, 2026, the user explicitly asked Codex to inspect the
drives, choose the best path, and continue after choosing. The narrow authority
recorded in
[`manifests/phase3b_candidate_volume_discovery_authorization.md`](manifests/phase3b_candidate_volume_discovery_authorization.md)
supersedes only R0's prohibition on host discovery and the need for the user to
supply a known identifier. It authorizes one non-mutating metadata discovery,
one exact non-authoritative candidate declaration, and R2 read-only readiness
evaluation when evidence is sufficient.

It does not authorize child enumeration, outside-root content access,
historical raw/marker or private-artifact access, elevation, provisioning,
formatting, ACL/owner changes, new identities, roles, VHDX operations,
migration, cutover, network access, Stage B, later checkpoints, or replacement-
candidate work. The current root remains the sole authority.

## Candidate-volume discovery outcome

The authorized read-only discovery completed on September 2, 2026. No eligible
volume was visible to the current non-elevated session within the authorized
scope. The only observed internal fixed disk is the fully allocated Windows
boot/system disk containing `C:`, the EFI System partition, and the Windows
Recovery partition. The other observed physical disk is a removable FAT32 USB
device with used space. The remaining observed drive letter is optical.

The selected path is a new physically separate internal SSD dedicated in full
to MRIE, preferably 1 TB. The provisional operational alias is `M:`, but no
letter or name is reserved and security will bind the future volume GUID/native
identity rather than the alias. Because the physical device does not yet exist,
R1 cannot bind an exact candidate and R2 cannot prove target safety. The
fail-closed disposition is `DATA_INSUFFICIENT / CANDIDATE_DEVICE_ABSENT`.

Exact observed evidence and rejection reasons are recorded in
[`manifests/phase3b_candidate_volume_discovery_outcome.md`](manifests/phase3b_candidate_volume_discovery_outcome.md).
The bounded discovery authority is consumed. A fresh read-only authorization is
required after the device is installed. No existing disk or volume may be
shrunk, repartitioned, reformatted, or repurposed under this decision.

## Authorized same-disk feasibility exception assessment

Later on September 2, 2026, the user declared that the entire computer is
dedicated to MRIE and accepted sharing the Windows disk as an operational
tradeoff. That declaration is `USER_DECLARED`; it is not proof of exclusive
use, recoverability, or storage safety. The user authorized one design-only,
non-mutating feasibility pass for a possible new dedicated NTFS partition on
Disk 0 created through a separately authorized future shrink of `C:`.

The exact current authority is
[`manifests/phase3b_same_disk_partition_feasibility_authorization.md`](manifests/phase3b_same_disk_partition_feasibility_authorization.md).
It permits read-only inspection of storage, shrink-capability, recovery,
encryption, and security metadata with the current token. It does not amend the
architecture, authorize elevation, or permit a shrink, partition/volume
creation, format, drive-letter assignment, ACL/owner change, VHDX operation,
migration, historical/private access, network use, or any other mutation.

The assessment must separately distinguish steady-state namespace feasibility
from destructive provisioning risk and shared physical failure risk. Until its
outcome is preserved and a later reviewed governance decision expressly
amends this design, the separate-internal-SSD direction remains governing.

## Same-disk feasibility outcome

The pass completed with disposition
`CONDITIONALLY_FEASIBLE_STEADY_STATE / DATA_INSUFFICIENT_FOR_SHRINK_READINESS / ELEVATED_READ_ONLY_PREFLIGHT_REQUIRED`.
A new Disk 0 partition would be a distinct NTFS namespace, prevent cross-volume
hard links from `C:`, and remove `C:\` and `C:\Projects` from the new volume
root's pathname-ancestor chain. The user accepts the shared physical failure
domain as `USER_DECLARED` context.

The non-elevated token could not retrieve the exact supported shrink range,
BitLocker/device-encryption state, Windows Recovery configuration, NTFS dirty
bit, VSS allocation, or usable BCD/recovery binding. Those unknowns block an
exact size, target-safety disposition, architecture amendment, or mutation.
The pass authority is consumed. Exact evidence, requirements for a narrow
same-disk amendment, and the unchanged-host assertion are in
[`manifests/phase3b_same_disk_partition_feasibility_outcome.md`](manifests/phase3b_same_disk_partition_feasibility_outcome.md).

The smallest next step is a separately authorized elevated read-only preflight.
The separate-internal-SSD direction remains governing until a later reviewed
decision explicitly adopts the same-disk exception.

## Elevated read-only preflight authorization

The user subsequently authorized the missing elevated read-only preflight for
exact Disk 0 and `C:`. The exact controlling authority is
[`manifests/phase3b_same_disk_elevated_readonly_preflight_authorization.md`](manifests/phase3b_same_disk_elevated_readonly_preflight_authorization.md).
One committed, hash-frozen payload may run after UAC consent using two
distinct ephemeral current-user-only named pipes: one one-way pipe delivers
the hash-verified payload bytes to the elevated child, and one authenticated
one-way pipe returns status and normalized evidence to the launcher. The
elevated process may not resolve or execute a project-local script path or
write a persistent evidence file.

The bounded BCD inspection may query only the boot manager, current loader,
one referenced recovery loader, and that loader's exact standard ramdisk-
options object. Complete evidence requires the boot manager to bind Disk 0
partition 1, the current loader to bind `C:`, and both the recovery WIM and its
`boot.sdi` ramdisk dependency to bind Disk 0 partition 4.

The pass authorizes no shrink, repair, optimization, partition/volume creation,
format, drive-letter assignment, ACL/configuration change, secret access,
historical/private access, network action, or other mutation. The user's belief
that restore points are sufficient is `BELIEVED`, not `VERIFIED`, and does not
replace a later backup/recovery gate.

The reviewed implementation is frozen at commit
`7f5f30553758c216951da65721a7b85155215486`. The separate
[`manifests/phase3b_same_disk_elevated_readonly_preflight_execution_freeze.md`](manifests/phase3b_same_disk_elevated_readonly_preflight_execution_freeze.md)
records attempt `ed5d5af6ced54450af7e69b529959504` as
`ARMED / AUTHORITY_CONSUMED` before UAC. At that freeze point, only the exact
verified-memory invocation was permitted to proceed; no outcome could restore
retry authority.

That one invocation returned `NOT_EXECUTED / UAC_CANCELLED / NO_QUERY /
AUTHORITY_CONSUMED`: Windows cancelled elevated process creation, no child
started, and no authenticated query-start frame existed. The exact outcome is
[`manifests/phase3b_same_disk_elevated_readonly_preflight_outcome.md`](manifests/phase3b_same_disk_elevated_readonly_preflight_outcome.md).
The previous `DATA_INSUFFICIENT_FOR_SHRINK_READINESS` conclusion remains. No
retry, additional inspection, architecture amendment, or mutation is
authorized.

The user later created separate fresh authority for replacement attempt
`11c41546728a42e5943169585340559f` and expressly added read-only Disk 0
physical-disk health and storage-reliability metadata. This does not revive the
prior attempt. The byte-identical payload and minimally rebound launcher are
frozen at commit `d4d74fdd7987b36803025cdccaf734d312064fe7`; the attempt-specific
[`manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_execution_freeze.md`](manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_execution_freeze.md)
consumes the replacement authority before UAC. Only that exact one-read,
hash-verified, in-memory invocation may proceed once. It permits no mutation,
architecture amendment, or retry under any outcome.

That replacement invocation also returned `NOT_EXECUTED / UAC_CANCELLED /
NO_QUERY / AUTHORITY_CONSUMED`: Windows cancelled elevated process creation,
no child or authenticated frame existed, and no elevated payload or Disk 0/`C:`
storage, recovery, encryption, health, VSS, or layout query ran. The
exact attempt-specific outcome is
[`manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_outcome.md`](manifests/phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_outcome.md).
The earlier `DATA_INSUFFICIENT_FOR_SHRINK_READINESS` conclusion remains. Both
attempts are closed; no retry, further inspection, architecture amendment, or
mutation is authorized.
