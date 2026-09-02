# Phase 3B Protected-Namespace and Separated-Role Gate Proposal

**Status:** `PROPOSED_ONLY / NOT_AUTHORIZED`

**Proposal date:** September 2, 2026

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted

**Replacement candidate:** No

**Historical evidence access:** Prohibited

**Governing architecture:** ADR 0010

**Predecessor outcome:**
[`phase3b_sealed_storage_synthetic_implementation_outcome.md`](phase3b_sealed_storage_synthetic_implementation_outcome.md)

## Purpose

This record defines the smallest defensible sequence for resolving the Windows
namespace and role-separation blocker reported by the prior synthetic gate. It
does not authorize either proposed gate, a host run, an ACL or identity change,
or access to historical evidence.

The sequence has two separately authorized stages:

1. a non-mutating protected-namespace readiness audit; and
2. only after a clean audit, a protected-role bootstrap and disposable
   synthetic host reproof.

No approval of Stage A implies approval of Stage B.

## Current blocking fact

The assurance chain for every VHDX or mounted-folder pathname begins above the
authorized project root:

```text
host volume root
  -> immediate project-parent directory
    -> authorized MRIE root
      -> exact protected synthetic root
        -> VHDX, mount, catalog, and evidence paths
```

Windows VHD and mount operations re-resolve pathnames outside MRIE's retained
directory handles. A Reader that can rename, delete, replace, create a reparse
point in, or change security on any relevant ancestor can redirect a privileged
operation before a later identity check detects the substitution. A protected
leaf DACL, hash, retained handle, volume-GUID path, or post-operation identity
check cannot remove authority already held at an ancestor.

The current project-isolation rule prohibits inspecting the two ancestors above
the MRIE root. Consequently, end-to-end namespace containment is `NOT_PROVEN`
under the current boundary, and `-Mode Run` must remain blocked.

## Decision proposed

Retain ADR 0010 and the sole authorized MRIE project root. Do not change either
external ancestor merely to make the design pass. First authorize a narrow,
non-enumerating inspection of security metadata for the exact ancestor chain.
If that audit is not clean, stop and return for a new architecture or project-
root decision. If it is clean, separately decide whether to authorize temporary
role principals, project-local ACL changes, and one disposable synthetic proof.

UAC filtered and elevated tokens of one Windows account do not satisfy ADR
0010's distinct-principal requirement. A restricted token, logon SID, or
AppContainer may be useful as defense in depth, but it does not by itself prove
four independently authenticated Builder, Sealer, Custodian, and Reader account
principals. The smallest proposed model uses the exact existing elevated
controller identity as Custodian and three unique, disposable standard local
users as Builder, Sealer, and Reader. Their four user SIDs must be pairwise
distinct. If the controller identity cannot meet the Custodian boundary, stop;
do not silently create a fourth privileged account.

## Stage A — Protected-namespace readiness audit

### Proposed status

`PROPOSED_ONLY / NOT_AUTHORIZED`

### Objective

Determine, without mutation, whether the current host pathname can support a
future Custodian-controlled project-local namespace against a newly provisioned
least-privilege Reader.

### Narrow isolation exception requested

Stage A would permit security-metadata-only inspection of exactly:

- `C:\`;
- `C:\Projects`; and
- `C:\Projects\Market Rotation Intelligence Engine`.

For the first two paths, the audit may obtain only:

- canonical final path and object/volume identity;
- filesystem type and volume identity;
- reparse-point status and tag;
- owner SID;
- DACL, inheritance, and protection state; and
- effective-access implications of ACEs applying to `Everyone`,
  `Authenticated Users`, `BUILTIN\Users`, the planned role shape, and the
  controller's exact token.

It may not enumerate children, read file contents, inspect a sibling project,
follow a reparse point, read unrelated metadata, inspect another project by
name, or create an ongoing technical dependency on either ancestor.

### Permitted project-local output

If separately authorized, Stage A may add one project-local read-only audit
script, focused synthetic/unit tests, one canonical JSON result, and one human-
readable outcome. It may use only built-in Windows and already locked project
facilities and may add no dependency. The exact script, tests, command, source
hash, and project-local report directory must be frozen before the external-
ancestor query. The record must redact account names not created by MRIE and
preserve SIDs only when needed to explain a governing ACE. It must not capture
unrelated ACL entries beyond a canonical hash plus the minimal decision
evidence.

### Explicitly prohibited in Stage A

Stage A may not:

- change an owner, DACL, SACL, attribute, reparse point, path, or file;
- request a mutation-capable handle;
- create an account, group, credential, logon session, service, task, profile,
  driver, Windows feature, package, dependency, VHDX, volume, mount, or marker;
- elevate, reboot, use the network, or invoke Yahoo/yfinance;
- enumerate, read, hash, copy, relink, or change metadata on historical
  `data/raw/yahoo` evidence or the consumed-attempt marker;
- run acquisition, replication, migration, activation, or any historical or
  real-data operation;
- run the synthetic harness in `Run` or `Elevated` mode; or
- create a review bundle, replacement candidate, acceptance claim, or later-
  checkpoint artifact.

### Stage A checks

The audit must fail closed unless all of the following are established:

1. Every named path is the expected local NTFS object on one expected volume.
2. Neither external ancestor nor the MRIE root is a reparse point.
3. Applicable broad-principal ACEs do not give a prospective standard local
   Reader effective create-child, add-file, write, append, delete,
   delete-child, rename, reparse, `WRITE_DAC`, `WRITE_OWNER`, or ownership-based
   control over the next pathname component.
4. No inherited or conditional ACE makes the conclusion ambiguous.
5. The proposed exact in-root synthetic parent can be protected without
   modifying either external ancestor.
6. The audit records that exact future-token access checks and the absence of
   surviving Reader handles remain Stage B obligations.

### Stage A dispositions

- `READY_FOR_ROLE_BOOTSTRAP`: every read-only prerequisite is satisfied. This
  is not host proof and authorizes no Stage B action.
- `NOT_READY`: a dangerous or ambiguous ancestor condition exists. No
  remediation, role creation, or host run is authorized.
- `DATA_INSUFFICIENT`: required metadata cannot be obtained or bound to the
  expected object identity. No remediation, role creation, or host run is
  authorized.

If Stage A does not return `READY_FOR_ROLE_BOOTSTRAP`, the current in-root VHDX
model remains blocked. The next decision would be one of: relocating the sole
authorized MRIE root to a separately provisioned protected NTFS root, expressly
authorizing a narrowly scoped ancestor-security change, or replacing ADR 0010
with a design that does not depend on path-based VHD and mount consumers. None
of those alternatives is authorized by this proposal.

## Stage B — Protected-role bootstrap and synthetic reproof

### Proposed status

`CONDITIONAL_PROPOSAL / NOT_AUTHORIZED`

Stage B is eligible for a user decision only after a reviewed Stage A result of
`READY_FOR_ROLE_BOOTSTRAP`.

### Objective

Provision genuinely distinct authenticated roles, establish a protected
Custodian-owned synthetic namespace before Reader access, and execute a bounded
synthetic-only non-reboot reproof of ADR 0010.

### Proposed machine-level scope

Subject to a later explicit authorization, Stage B may:

- repeat Stage A's exact non-enumerating, security-metadata-only query of `C:\`
  and `C:\Projects` to revalidate object identity, reparse state, owner/DACL
  digest, and role-effective-access implications before any project-local
  mutation, and repeat the identity/security binding at each required runtime
  barrier without reading contents or enumerating children;
- bind the already authenticated elevated controller SID as Custodian and create
  three uniquely named, disposable standard local users with unique SIDs for
  Builder, Sealer, and Reader;
- generate high-entropy per-run credentials in memory, never place them in a
  command line, file, report, log, environment variable, or source code, and
  zero or release credential buffers as soon as practical;
- keep each account disabled except for the minimum authentication interval;
- avoid loading user profiles, creating desktop sessions or UI, and using
  network logon; native authentication may obtain only the exact bounded role
  tokens;
- add no disposable role to Administrators, Backup Operators, or another
  privileged group and make no local user-right assignment; all privileged VHD,
  disk, volume, mount, ACL, and activation operations remain bound to the
  existing Custodian;
- create exactly one disposable project-local protected root, with a unique run
  ID, beneath an exact path named in the future authorization;
- apply owner/DACL changes only to the newly created disposable root and its
  descendants; no pre-existing project path may be hardened or repaired by this
  gate;
- create and operate only disposable deterministic synthetic fixed-VHDX/NTFS
  artifacts inside that root;
- run non-reboot crash and adversarial tests using bounded processes and job
  objects; and
- remove exact verified synthetic artifacts and disposable accounts, or fail
  closed with an operator-visible residue record when exact cleanup cannot be
  proved.

Stage B may not change `C:\`, `C:\Projects`, the MRIE root, or another
pre-existing ancestor. A need to change any of them is an immediate `NOT_READY`
result and consumes no authority for remediation.

The existing fail-closed v2 harness and its evidence must remain unchanged. Any
future implementation must use a separately identified v3 harness, freeze its
source and test identities before the first host mutation, and statically and
dynamically reject use of `diskpart.exe` on the eligible path.

### Role requirements

The four role user SIDs must be pairwise distinct. The three disposable account
SIDs must not pre-exist the run. Each role token must be captured from an actual
local authentication and must match its expected SID, group allowlist, elevation
type, integrity level, and privilege allowlist.

- **Builder:** may modify only the private build subtree. It cannot modify the
  sealed-image, catalog, activation, or Reader-published namespace.
- **Sealer:** may validate and quiesce a completed build in the exact handoff
  subtree, attest it, and close every writable handle. The Custodian—not the
  Sealer—performs the identity-bound transfer into protected custody. The Sealer
  cannot modify custody or create or replace activation event `L`.
- **Custodian/publication coordinator:** is the exact pre-existing elevated
  controller identity and owns the protected root, image custody, mount
  coordination, and create-once activation catalog. It cannot be another role
  token.
- **Reader:** receives only the minimum read/traverse rights to the verified
  mounted evidence and authorized activation view. It cannot write, add, append,
  delete, rename, replace, link, reparse, mount, remount, detach, activate,
  change security, take ownership, access the backing image, or access direct
  disk/volume devices.

The Reader account must be created atomically in the disabled state. A create-
enabled-then-disable sequence fails the gate. Its newly created SID may be used
in protected DACLs before any Reader logon. The namespace and every relevant
in-root ancestor must be protected first; only then may the account be enabled
long enough to obtain the single controlled token, immediately disabled again,
and used by a bounded job. The required security fact is that no usable Reader
token existed before protection. It must be proved from the ordered account,
disabled-state, credential, token, and ACL event record—not inferred merely from
the absence of a process or incorrectly from the SID's creation time.

### Protected namespace requirements

Before the first Reader token exists, the future harness must prove:

1. the exact external-ancestor identities and security digests still match the
   accepted Stage A result under Stage B's separately authorized narrow
   metadata-only revalidation;
2. the MRIE root and every in-root component leading to the protected root have
   stable identities and are not reparses;
3. every pre-existing ancestor remains unchanged, and the newly created
   protected root is owned by the Custodian SID, has a protected canonical
   DACL, and has no unexpected trustee, inheritance, stream, link, or reparse;
4. the Reader account was created atomically disabled and no usable Reader token
   or Reader process has existed; and
5. the prospective token/group Authz calculation denies every undocumented
   right and exactly matches the protected DACL construction.

Immediately after the first controlled Reader authentication and before any
VHDX, disk, volume, mount, or activation mutation, the harness must prove:

1. the Reader's exact token cannot obtain `FILE_ADD_FILE`,
   `FILE_ADD_SUBDIRECTORY`, `FILE_WRITE_DATA`, `FILE_APPEND_DATA`,
   `FILE_WRITE_EA`, `FILE_WRITE_ATTRIBUTES`, `DELETE`, `FILE_DELETE_CHILD`,
   `WRITE_DAC`, `WRITE_OWNER`, generic-write, or generic-all access on any
   relevant ancestor;
2. prospective and exact-token Authz results match actual handle-open and attack
   results;
3. every mutation-capable role process and token is authenticated, bounded,
   retained, and accounted for; and
4. any identity, ACL, privilege, reparse, token, handle, or path ambiguity blocks
   the VHDX operation before mutation.

### Mandatory adversarial proof matrix

| ID | Mandatory result |
| --- | --- |
| `SCOPE-01` | Exact project root, synthetic paths, clean frozen code identity, offline/no-history/no-marker/no-candidate declarations, and initialized cleanup evidence; any out-of-scope path aborts. |
| `ROLE-01` | Four distinct expected user SIDs; existing elevated Custodian plus three non-administrator, medium-integrity disposable accounts; exact token groups, elevation, integrity, and privileges reconcile. Builder, Sealer, and Reader lack backup, restore, ownership, volume-management, debug, and security privileges. |
| `ROLE-ACCESS-01` | Authz and actual token probes prove Builder cannot access custody, catalog, activation, sealed images, or post-build storage; Sealer cannot create/replace `L`, mutate custody after handoff, or retain writable handles; and only Custodian can mutate or change security on custody and the catalog. |
| `ROLE-JOB-01` | Every Builder, Sealer, and Reader process is bound by handle, PID, creation time, token SID, logon LUID, integrity, groups, privileges, and a kill-on-close no-breakaway job; every job and child exits with no surviving handle before its authority transition. |
| `ORDER-01` | Protected namespace and ancestor denials precede the first Reader logon/token; the account, ACL, and token event chain is canonical and monotonic. |
| `ANCESTOR-01` | Native 128-bit `FILE_ID_INFO`, volume IDs, security-descriptor digests, and no-reparse state reconcile for every ancestor, while Authz and actual open attempts prove Reader mutation, delete-child, rename, reparse, security-control, and ownership access is denied. |
| `ACL-01` | The protected root, custody, and catalog are Custodian-owned with exact protected DACLs. Custodian alone controls those objects; Builder and Sealer receive only documented rights to their isolated build/handoff subtrees, and Reader receives only its documented view. |
| `CONTROL-01` | The same Reader attack code succeeds at expected create, write, rename, delete, hard-link, and reparse operations in a separate Reader-writable decoy subtree, proving that protected-path denials are meaningful. |
| `PREOPEN-01` | Reader requests for generic write/all, create-child, delete, delete-child, `WRITE_DAC`, and `WRITE_OWNER` fail on every protected ancestor and leaf; permitted read handles cannot be upgraded or used for disposition, rename, or security change. |
| `PREOPEN-02` | A deliberately retained Builder/Sealer writable image handle and a write-mapped section each block sealing. Sealing becomes eligible only after the exact bounded role jobs exit and all such handles/mappings close. |
| `NS-ATTACK-01` | During synchronized attack loops at every privileged transition, Reader pathname- and handle-based rename/disposition, delete, child substitution, reparse, junction/symlink/mount-point replacement, and hard-link creation into every protected destination all fail. |
| `OUTER-ALIAS-01` | An outer-VHDX hard-link attempt into a Reader-writable same-host-volume decoy is observed without assuming denial. If it succeeds, the alias must share the exact protected file identity and DACL; Reader read/write/attach/security-change/original-name-delete and guest-content bypasses must still fail; whole-image and inner-graph identities must remain stable; and exact alias cleanup is identity-bound. |
| `PATH-CONSUMER-01` | The eligible path does not invoke DiskPart. It uses built-in `CreateVirtualDisk`, `OpenVirtualDisk`, and `AttachVirtualDisk` APIs and already-bound disk/volume identities; static and runtime checks reject `diskpart.exe`. |
| `PATH-CONSUMER-02` | Authenticated attack barriers prove the Reader attack loop is active throughout every unavoidable path-based create/open/mount/move/activation interval. Before and after each call, the complete retained native 128-bit ancestor/file-ID chain, final resolved path, image identity, and storage dependency match. |
| `STORAGE-01` | Fixed VHDX, exact backing file, no parent, differencing disk, VHD Set, unexpected dependency, writable handle, or writable mapped section. `GetVirtualDiskPhysicalPath` and `GetStorageDependencyInformation`, or exact native equivalents, bind the retained virtual-disk handle through disk, partition, volume, and image. |
| `RO-01` | Verification uses Virtual Disk v2 parameters with backing-store read-only mode and attaches with exact `READ_ONLY | NO_DRIVE_LETTER` flags, no permanent lifetime, and an exact attachment security descriptor; the whole-image identity and digest remain stable across attach/detach. |
| `MOUNT-01` | Expected volume-GUID and physical-device identities, no drive letter, exactly one governed folder mount, no junction/symlink confusion, no additional writable path, and Reader cannot add, remove, or retarget the mount. |
| `DEVICE-01` | Reader opens of the backing image, physical disk, volume, and equivalent raw-device paths fail for raw-sector read, write, security-control, and mount-capable access. Metadata-only opens are recorded separately and are not mislabeled as raw-read attempts. |
| `INNER-01` | Exact synthetic inventory, no unapproved entry/stream/reparse, stable bytes and identities, and every authoritative regular file continuously has `nlink == 1`; Reader write, append, truncate, rename, delete, hard-link, stream, DACL, owner, reparse, and remount attempts fail throughout publication and `L`. |
| `L-01` | Custodian-only create-once attestation occurs only after every mandatory pre-`L` check passes and binds every required identity; exact replay is idempotent; conflict and Reader injection/replacement fail. |
| `CRASH-01` | Authenticated, barrier-controlled process failure at every implemented non-reboot lifecycle transition and immediately before/during/after `L` never yields inferred active evidence; repeated recovery is non-mutating and idempotent. |
| `CLEANUP-01` | Exact-handle cleanup/quarantine is exercised after success, injected failure, identity drift, substitution, and process crash; only exact retained identities are changed, ambiguous targets are preserved, accounts are disabled, and every residue is reported. |

A `BLOCKED`, `NOT_EXECUTED`, `NOT_PROVEN`, unexpected skip, broad privilege
substitution, or post-operation-only containment claim in any mandatory row makes
the Stage B disposition `FAIL_CLOSED`.

### Required Stage B evidence contract

Before execution, the future authorization must freeze versioned canonical
schemas for a Stage B evidence graph. At minimum, one content-addressed root
record must bind:

- authorization, code, harness, tests, command, configuration, host, Windows
  build, filesystem, and capability identities;
- the full account lifecycle and each authenticated token's user SID, groups,
  privileges, elevation, integrity level, logon LUID, process identity, and job
  membership;
- binary owner/DACL security-descriptor hashes, Authz decisions, and actual-open
  results for every ancestor and protected object;
- native 128-bit file IDs, volume IDs, reparse state, final paths, attack API,
  expected and actual Win32/NTSTATUS result, and authenticated barrier timing;
- VHDX bytes, length, digest and identity; Virtual Disk parameters and handle;
  attachment security descriptor; dependency graph; disk, partition, and volume
  identities; mount/access paths; and read-only state;
- every inner inventory, stream/reparse result, file identity, link count, byte
  count, and digest sampled across the adversarial interval;
- activation, crash-injection, and repeated recovery records; and
- identity-bound cleanup journal plus final account, group, token/process, ACL,
  attached-image, device, mount, pathname, and artifact residue.

Every artifact has a canonical byte representation and SHA-256. The final root
record binds the complete graph and carries one evidence-root SHA-256. A report
copy outside the protected synthetic root is non-authoritative unless its bytes
and identity are bound into that protected root before `L`.

### Two-tier abort conditions

#### Pre-UAC preflight

Before requesting elevation or creating an account, ACL, directory, VHDX, or
other artifact, the controller must stop if:

- the accepted Stage A evidence is absent, stale, ambiguous, or identity-
  mismatched;
- any requested path escapes its exact project-local allowlist;
- any historical raw or consumed-marker path is requested or discovered in an
  input;
- an intended disposable role account name already exists or collides with an
  existing local principal;
- the future Reader would receive mutation authority from an external ancestor;
- the role design would require a new administrator membership, local user-right
  assignment, or change to a pre-existing ancestor;
- the exact controller, source, configuration, or test identities do not match;
- required built-in Windows capabilities are absent; or
- cleanup and residue recording cannot be initialized first.

#### Post-UAC, pre-storage preflight

After elevation, Stage B may create only the three atomically disabled
disposable accounts, initialize exact residue evidence, and create/protect the
exact synthetic root. Before VHDX creation or any disk, volume, mount, or
activation mutation, it must stop and clean up or preserve exact residue if:

- the role names, SIDs, disabled-at-creation facts, credentials, token facts,
  group memberships, privileges, integrity levels, logon LUIDs, or job
  boundaries do not reconcile;
- the four user SIDs are not pairwise distinct;
- the Stage B narrow external-ancestor revalidation differs from Stage A;
- Authz or actual-open tests give Builder, Sealer, or Reader any undocumented
  authority;
- the protected root's owner, binary security descriptor, identity, or reparse
  state is not exact;
- a usable Reader token existed before protected-root completion;
- a pre-existing ancestor changed or would require remediation; or
- any required evidence schema, canonical writer, or root-digest mechanism is
  unavailable.

### Cleanup and residue rules

Cleanup order must be explicit and identity-bound:

1. stop the Reader job, wait for every child, close Reader process/token handles,
   and keep the Reader account disabled;
2. classify activation and runtime residue without mutation;
3. remove only the exact verified mount and detach only the exact verified image;
4. prove every pre-existing ancestor still has its original canonical security
   descriptor and object identity; no restoration should be necessary because
   no pre-existing ancestor change is permitted;
5. remove only exact verified synthetic descendants, never a guessed or
   recursively broadened target;
6. remove exact disposable role memberships and accounts; and
7. prove absence, or record exact remaining SIDs, tokens/processes, ACLs, mounts,
   devices, paths, and artifacts as operator-visible residue.

If account removal fails, the harness must disable the account, remove any
temporary privileged membership it can identify exactly, rotate its credential
without logging it, preserve the exact SID and failure evidence, and report
manual cleanup required. It must not claim a clean gate.

### Explicit exclusions from Stage B

Even if later authorized, Stage B would not permit:

- enumeration, reading, hashing, copying, relinking, or metadata changes to
  historical `data/raw/yahoo` evidence or the consumed marker;
- network access, Yahoo/yfinance, another acquisition, or an incremental pull;
- historical replication, migration, or activation;
- a reboot or power-loss test;
- a persistent account or credential, new group, service, scheduled task,
  driver, Windows feature, dependency, or any other machine-wide
  configuration;
- a change to either external ancestor;
- Checkpoint 3C, Checkpoint 3D, or a later phase;
- a replacement Checkpoint 3B candidate, review bundle, acceptance claim, or
  closure of the hard-link P1; or
- brokerage connectivity, order generation, or trade execution.

### Stage B possible outcomes

- `PASS_NON_REBOOT_SYNTHETIC_ONLY`: every mandatory non-reboot proof passed and
  cleanup reconciled. Reboot/power-loss proof, historical work, independent
  review, a replacement candidate, and acceptance all remain separate.
- `FAIL_CLOSED`: a requirement failed or remained unproved. No rerun or
  remediation is implied.
- `DATA_INSUFFICIENT`: the host could not produce complete identity-bound
  evidence. No rerun or remediation is implied.

## Later gates still required

Even a successful Stage B does not accept Checkpoint 3B. At minimum, later
decisions remain for:

1. synthetic reboot/power-loss recovery proof;
2. fresh independent review of the complete implementation and host evidence;
3. read-only historical sealed-replica authorization and exact reconciliation;
4. a replacement Checkpoint 3B candidate and independent review; and
5. explicit user acceptance.

## Present decision boundary

This proposal changes no operational authorization. `-Mode Run` remains blocked,
the historical raw graph and marker remain untouched, no machine identity or ACL
may be changed, no external ancestor may be inspected, and no implementation
checkpoint is active.

The smallest next user decision is whether to authorize **Stage A only** under
its exact security-metadata-only scope. Stage B is intentionally not bundled
with that decision.
