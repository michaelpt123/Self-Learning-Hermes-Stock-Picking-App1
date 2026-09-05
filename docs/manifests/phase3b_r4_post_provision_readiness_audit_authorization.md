# Phase 3B R4 Post-Provision Protected-Root Readiness Audit Authorization

**Authorization date:** September 5, 2026

**User instruction:** "ok, let's continue with the next step"

**Controlling interpretation:** The immediately preceding recommended next step
was a read-only post-provision readiness audit. This authorization therefore
activates only **R4 — Post-provision protected-root readiness audit** from
`docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md`. It does not authorize R5,
migration, cutover, or any mutation.

## Exact candidate

R4 is bound only to:

- Samsung serial `0025_3845_6141_9547.`;
- Samsung unique ID `eui.0025384561419547`;
- disk GUID `{95efed31-6b17-4f6c-b270-d16290a97db1}`;
- MSR GUID `{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}`;
- Basic Data partition GUID
  `{73d9852e-d279-4337-8375-6da66d762103}`;
- permanent volume ID
  `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\`;
- volume label `MRIE_SECURE`, NTFS, 4,096-byte allocation units, and `M:`;
- non-authoritative candidate root
  `M:\Market Rotation Intelligence Engine`; and
- current Custodian SID
  `S-1-5-21-4231702041-3234388728-2310396672-1004`.

The expected R3 evidence is
[`phase3b_new_internal_ssd_candidate_root_finish_outcome.md`](phase3b_new_internal_ssd_candidate_root_finish_outcome.md).
That evidence freezes expected identities but cannot substitute for R4's fresh
observations.

## Authorized read-only work

This authorization permits:

1. project-local R4 audit design, implementation, synthetic/static tests,
   review, governance records, and result preservation;
2. current-token, non-elevated, non-mutating observations limited to the exact
   candidate's disk, partitions, volume, filesystem, native volume/root
   identities, capacity, health, and storage-management state;
3. reconciliation of the volume-GUID, `M:`, Windows volume/partition/logical-
   disk, PowerShell FileSystem PSDrive, device, mount, `SUBST`, and SMB alias
   views without adopting an alias as security identity;
4. native no-follow opens for the exact volume root, candidate root, and
   candidate marker; final-path, volume serial, 128-bit file identity,
   attributes, reparse tag, link count, compression/EFS state, owner, primary
   group, DACL, inheritance, and—only if the current token can read them without
   enabling a privilege—SACL/mandatory-label observations;
5. content read of only the exact 1,133-byte
   `NONAUTHORITATIVE_CANDIDATE.json` marker and its SHA-256; no other outside-
   root file content may be opened;
6. immediate-child name and metadata-only enumeration of the dedicated volume
   root and candidate root to identify expected NTFS metadata, the marker, and
   any unexpected residue; child contents must not be read;
7. current controller-token identity, groups, privileges, elevation, integrity,
   OWNER+DACL effective-access implications, conservative broad-principal
   dangerous-ALLOW analysis, and explicit treatment of the already user-
   authorized practical co-controllers `SYSTEM` and
   `BUILTIN\Administrators`;
8. narrowly scoped, read-only process, handle, mapping, and Restart Manager
   observations that directly reference the exact candidate identities, without
   collecting unrelated process command lines, environment data, file content,
   or credentials; and
9. repeated corrected read-only diagnostics only as needed to produce one
   internally consistent final R4 result. A tooling defect before or during a
   read does not authorize any mutation or scope expansion.

The audit may preserve its machine-readable stdout bytes in the current
authorized project as governance evidence. The destination remains
non-authoritative and must not receive audit code or output.

## Required checks and dispositions

R4 must distinguish observed facts from unproved requirements. It must cover:

- `ROOT-VOLUME-01`: exact dedicated local fixed NTFS volume/root identity,
  properties, capacity, no unapproved backing dependency, and immediate-root
  residue;
- `ROOT-ALIAS-01`: complete observed alias reconciliation with no `SUBST`,
  session redirect, old-tree mount, junction, symlink, or ambiguous alias;
- `ROOT-ACL-01-R4`: exact owner, DACL, readable SACL/mandatory-label facts,
  inheritance, ACE semantics, broad-principal grants, current-token access,
  co-controller status, and explicit limits on future-role proof;
- `ROOT-IDENTITY-01`: stable native volume and 128-bit root/marker identities,
  canonical final paths, no reparse point, and marker link count one;
- `ROOT-STATE-01`: bounded observable process, handle, token, and mapping state
  referencing the candidate; and
- `ROOT-NONAUTH-01`: marker state remains non-authoritative with no migration,
  cutover, activation, or root-authority transition.

Allowed dispositions are:

- `READY_FOR_R5_DECISION` — R4's exact prerequisites pass, while R5 remains
  separately authorization-gated;
- `NOT_READY` — an observed condition violates the protected-root design; or
- `DATA_INSUFFICIENT` — a required fact cannot be proved non-elevated or within
  this scope.

Any identity/alias drift, reparse or unexpected backing dependency, unsafe
filesystem property, unapproved root residue, inherited or unexpected
security authority, dangerous broad-principal grant, unadjudicated
co-controller, unproved required actual-access fact, surviving scoped
mutation-capable reference, missing evidence, unexpected skip, or need to
change a shared ancestor blocks readiness. R4 must report the condition; it may
not remediate it.

## Explicit exclusions

R4 authorizes no:

- UAC, elevation, privilege enablement, owner/DACL/SACL/attribute change, file
  or directory creation, write, rename, delete, cleanup, or other mutation;
- disk, partition, format, label, drive-letter, BitLocker, Storage Spaces,
  mount, device, VHDX, service, task, account, group, credential, token, role,
  job, process, registry, or configuration mutation;
- current-project source/data content read beyond the canonical governance and
  audit files needed for this task;
- historical raw, historical marker, private portfolio, secret, credential, or
  other protected-content access;
- network, Yahoo/yfinance, provider, package installation, or acquisition
  action;
- R5 trusted-runtime construction, dependency/environment creation, R6
  synthetic role/ADR 0010 reproof, R7 reboot/power-loss proof, R8 migration
  inventory, R9 review/freeze, R10 copy/quarantine/cutover, R11 retained-source
  disposition, Stage B, later checkpoint, replacement candidate, or acceptance
  claim.

The current authoritative root remains
`C:\Projects\Market Rotation Intelligence Engine` throughout R4.
