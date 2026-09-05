# Phase 3B R4 Root-Residue Remediation and Fresh Reaudit Authorization

**Authorization date:** September 5, 2026

**User instruction:** "I authorize a narrowly scoped remediation of
`M:\.dropbox.device`, including identifying and preventing its source without
reading the file's contents, deleting only that exact file, verifying its
absence, and then performing one fresh read-only R4 audit. No other deletion,
content access, migration, or cutover."

**Controlling interpretation:** This is one staged, fail-closed remediation of
the exact R4 blocker followed conditionally by one fresh R4 audit. It does not
authorize R5, migration, cutover, a checkpoint candidate, or broad Dropbox or
host administration.

## Frozen target and prior evidence

The only deletion target is the entry presently named
`M:\.dropbox.device`, observed as a 56-byte non-directory, non-reparse entry at
the R3-bound volume-GUID spelling
`\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\.dropbox.device`.

The backing target remains the exact Samsung unique ID
`eui.0025384561419547`, disk GUID
`{95efed31-6b17-4f6c-b270-d16290a97db1}`, Basic Data partition GUID
`{73d9852e-d279-4337-8375-6da66d762103}`, permanent volume ID
`\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\`, and frozen
Custodian SID `S-1-5-21-4231702041-3234388728-2310396672-1004`.

The prior R4 outcome is
[`phase3b_r4_post_provision_readiness_audit_outcome.md`](phase3b_r4_post_provision_readiness_audit_outcome.md).
It freezes the observed name/size only; it does not supply a deletion identity.

## Stage R4R-A — Read-only attribution and design

Before any host mutation, this authorization permits:

1. project-local remediation/audit implementation, synthetic tests, static
   checks, independent review, execution freeze, and evidence records;
2. current-token, non-elevated, read-only revalidation of only the exact
   Samsung disk/partition/volume, `M:` aliases, volume root, protected candidate
   root, and the target entry's metadata;
3. no-follow metadata handles and observations for the target entry, including
   native volume/file identity, final path, type, attributes, size, link count,
   timestamps, owner/DACL, and reparse tag, without requesting or reading file
   data, named streams, extended attributes, or content hashes;
4. metadata-only observation of running process and service identities selected
   only by the frozen case-insensitive basename set `Dropbox.exe`,
   `DropboxUpdate.exe`, `DropboxInstaller.exe`, `DropboxService.exe`, and
   `DbxSvc.exe`, or the exact service-name set `dbxsvc`, `DropboxUpdate`, and
   `DropboxUpdater`; including exact matched name, identifier, hashed
   executable-path metadata, account/SID, state, and candidate-referencing
   handle evidence if safely available; for every matched running process,
   require exact effective-token elevation state/type, integrity level, enabled
   versus deny-only Administrators membership, relevant privilege state, and
   logon-session identity, and reconcile any running matched service to that
   executing process token; an inaccessible or unreconciled token is
   `DATA_INSUFFICIENT`; substring/wildcard matches, command lines, environments,
   credentials, unrelated processes, executable bytes, user files, Dropbox
   databases, and Dropbox configuration content may not be collected;
5. exact owner/DACL and effective-access analysis needed to prove which observed
   principal can create a top-level file at the candidate volume root; and
6. source classification as `VERIFIED`, `INFERRED`, or `DATA_INSUFFICIENT`.
   The filename alone cannot establish the creating process.

Only metadata needed to select a prevention boundary may be observed. No
network use or vendor documentation retrieval is authorized.

The required live NTFS non-propagation proof is bounded implementation testing,
not target-host remediation. One exact attempt-specific scratch tree may be
created only beneath the project-local ignored directory
`C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_r4_root_residue_fixture\`.
Its full new path must be frozen before creation and absent beforehand. The
fixture may create only its own new parent/child directories plus one exact
newly created zero-byte regular file at
`C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_r4_root_residue_fixture\barrier_target.bin`.
That file exists only to prove the retained target-handle share and deletion
semantics and must be created with no-replace/`CreateNew` behavior. The fixture
may apply only its frozen synthetic ACLs and remove only objects the same
fixture just created after capturing evidence; cleanup must rebind every
created native identity and
remove exact leaves in non-recursive order, never use recursive deletion, and
leave the fixture intact on any unexpected entry, identity drift, or nonempty
directory; it may not open or alter a pre-existing child. It
must include a positive tree and an independent negative control proving the
harness detects real child-inheritance propagation. This exact
create/configure/cleanup exception authorizes no other host security mutation
or deletion and may never target `M:`.

## Stage R4R-B — Conditional exact remediation

One non-elevated remediation may execute only after its exact implementation,
target-binding sequence, security descriptor, mutation ledger, rollback/stop
behavior, and postchecks pass synthetic/static tests and independent review.
It may:

1. apply one exact reviewed security descriptor to the exact candidate volume
   root object only, with no inheritable ACE and no child propagation or child
   DACL rewrite; use only a handle-bound DACL setter independently proved to be
   non-propagating—never a named-path tree/recursive API; `SetSecurityInfo` may
   be selected only if an exact disposable NTFS fixture first proves the live
   `SE_FILE_OBJECT` operation, using a root handle opened with only the reviewed
   metadata/`READ_CONTROL`/`WRITE_DAC` access and
   `DACL_SECURITY_INFORMATION | PROTECTED_DACL_SECURITY_INFORMATION`, does not
   rewrite either child described below;
   leave owner, primary group, and SACL untouched; preserve `SYSTEM` and
   `BUILTIN\Administrators` as the named practical co-controllers; and install
   exactly three explicit root-only Allow ACEs, all with ACE flags zero:
   `SYSTEM` `FILE_ALL_ACCESS` (`0x001F01FF`),
   `BUILTIN\Administrators` `FILE_ALL_ACCESS` (`0x001F01FF`), and the frozen
   Custodian `FILE_GENERIC_READ | FILE_GENERIC_EXECUTE` (`0x001200A9`); this
   removes the ordinary current-Custodian token's `FILE_ADD_FILE` and
   `FILE_ADD_SUBDIRECTORY` ability at the volume root but is not claimed to
   revoke `DELETE` already granted by a protected child's own DACL or to prevent
   deletion/rename of every existing top-level child; no `OWNER RIGHTS` ACE is
   introduced, so the same-SID owner can still deliberately rewrite the DACL
   and the prevention claim is limited to ordinary non-ACL-aware software under
   the recorded same-SID trust model; freeze exact before/after root raw DACL
   bytes, normalized SDDL, and the exact observable owner+primary-group+DACL+
   control representation and hash—without claiming an unavailable SACL was
   read or hashed; the required disposable positive fixture must begin with the
   current root's inheritable OI/CI ACL shape, contain both a protected explicit
   child and an unprotected genuinely inheriting child, freeze exact
   desired-access/share flags, apply the exact proposed handle-bound operation,
   and prove each child's native identity, raw DACL bytes, and control bytes are
   unchanged; its independent negative-control tree must use a known
   propagating operation and prove the same harness detects the resulting
   inherited-child DACL/control change, so a vacuous fixture cannot pass;
   separately prove the live candidate root's
   native identity, owner, primary group, DACL bytes, control flags, and
   metadata-open access are identical before and after; rely only on the
   DACL-only security-information mask—not full-descriptor equality—for the
   claim that SACL was untouched; any API or descriptor capable of propagation
   stops before mutation, and no live trial, fallback, second application, or
   rollback security mutation is permitted;
2. retain a no-follow, identity-bound handle to the exact 56-byte target before
   the first prevention mutation, fail closed on identity/path/type/size/link-
   count/reparse/security drift, and delete only that bound entry;
3. freeze the desired access and share flags for every root, candidate, and
   target handle; prove with the same exact NTFS fixture that the retained
   restrictive-share root handle rejects second handles to that exact directory
   requesting `FILE_ADD_FILE` or `FILE_ADD_SUBDIRECTORY`, and that the retained
   target handle rejects second target write/delete handles, all with the
   expected sharing violation; make no sharing-violation claim for
   `FILE_DELETE_CHILD`; instead, govern it through the exact post-DACL
   owner+DACL/current-token effective-access check and both selected-process
   dangerous-handle scans, which must treat any retained handle granting
   `FILE_DELETE_CHILD` on a protected directory identity as mutation-capable;
   do not
   claim that directory-handle sharing itself blocks a path-based child-create
   operation without a surviving parent handle—the exact post-DACL
   owner+DACL/current-token access check and before/after bounded root snapshots
   govern that case; perform a final native-identity barrier and exact
   process/service/token/scoped-handle scan immediately before the root-DACL
   mutation; retain the proven barrier handles through the DACL operation;
   repeat and reconcile the exact process/service/token/scoped-handle scan after
   the DACL changes and immediately before deletion; and prove at both scans
   that every safely observable process handle directly referencing the exact
   volume-root or candidate identities is closed or lacks top-level create
   authority; any matching, changed, restarted, PID-reused, unknown,
   uninspectable, or unreconciled source-process handle is a pre-DACL
   `DATA_INSUFFICIENT`/`USER_CHOICE_REQUIRED` stop or, after the DACL change, a
   safe `PARTIAL_MUTATION` stop before deletion, because an already-granted
   handle can survive the DACL change; absence from process-name or Restart
   Manager results alone is never proof of zero mutation-capable handles; and
4. verify the target name is absent, the candidate root and marker name still
   exist, the allowed volume-root entry set contains no unapproved residue, the
   reviewed volume-root DACL is exact, the current ordinary token cannot create
   top-level entries, and the candidate-root DACL remains exact.

No process or service stop, restart, suspend, termination, configuration, or
startup action is authorized. If durable narrow prevention and zero surviving
scoped mutation-capable source handles cannot be proved by the exact
non-propagating volume-root descriptor without a global application
change, elevation, another deletion, reading configuration/content, or changing
another security object, the remediation must stop before mutation and report
`DATA_INSUFFICIENT` or `USER_CHOICE_REQUIRED`.

## Stage R4R-C — One conditional fresh R4 audit

Only after Stage R4R-B reports a complete exact deletion and prevention
postcheck may one fresh current-token, non-elevated, non-mutating R4 audit run
from the beginning. It inherits the evidence scope and dispositions in
[`phase3b_r4_post_provision_readiness_audit_authorization.md`](phase3b_r4_post_provision_readiness_audit_authorization.md),
except that its reviewed volume-root ACL expectation must match the exact
stronger prevention descriptor approved and installed under this record.

The fresh R4 audit may read content only from the exact 1,133-byte
`NONAUTHORITATIVE_CANDIDATE.json` marker. It may not read the deleted entry,
other candidate content, current-project data, historical raw/marker evidence,
private portfolio data, secrets, or any unrelated host/application file.

Allowed final R4 dispositions remain `READY_FOR_R5_DECISION`, `NOT_READY`, and
`DATA_INSUFFICIENT`. `READY_FOR_R5_DECISION` authorizes no R5 action.

## Fail-closed conditions

Stop before mutation on any target identity, native binding, alias, size, type,
link-count, reparse, token, ACL, partition, or volume drift; multiple/absent
target matches; another unapproved root entry; an elevated/high-integrity
execution token; an unreviewed co-controller; a source principal not governed
by the reviewed prevention; inability to preserve candidate-root access; or any
need for a broader action.

After the first mutation, stop without expanding scope on any failed postcheck.
Do not delete, rename, overwrite, quarantine, or inspect another object to make
the run pass.

The remediation and its conditional fresh R4 are one frozen,
authority-consuming attempt. The execution-freeze record must bind the exact
script/helper/test and authorization hashes and sizes, unique attempt ID, exact
64-bit Windows PowerShell 5.1 one-read/hash-verified in-memory invocation,
result framing, and conditional audit handoff. It is committed as
`ARMED / AUTHORITY_CONSUMED` before the first fixture
create/configure/cleanup operation or live target/source query, whichever
occurs first. Cancellation, fixture failure, a precheck stop, an implementation
defect, partial mutation, evidence failure, or R4 result never restores replay
authority; the fresh R4
cannot be invoked separately from this frozen attempt.

The freeze must also bind one exact attempt-specific result path of the form
`C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_r4_root_residue_remediation_<attempt_id>_runtime_result.json`.
That path must be absent before the attempt and atomically reserved with
`CreateNew` before the first fixture operation or live query. The result may be
written exactly once, must be durably flushed, and may never be overwritten or
deleted by this task. After the integrated run completes or stops, its exact
byte size and SHA-256 must be validated against the bytes written; the frozen
launcher must independently revalidate and preserve that size and hash after
process exit. This authorizes reading only those exact newly created
attempt-specific runtime-result bytes, and only for framing, size, SHA-256,
and outcome-preservation validation; it authorizes no other current-project
content read.

## Explicit exclusions

This authorization permits no:

- UAC, elevation, privilege enablement, process/service stop, restart, suspend,
  or termination, disk/partition/format/label/drive-letter
  change, BitLocker/Storage Spaces/VHDX operation, registry edit, service or
  scheduled-task configuration, software uninstall/install/update, global
  Dropbox configuration change, account/group/credential creation, or reboot;
- content read of `.dropbox.device`, its streams, Dropbox configuration or
  databases, unrelated executables/files, current project data, historical raw
  or historical marker data, private data, secrets, or credentials, except for
  the exact candidate marker during the conditional fresh R4 audit and the
  exact newly created attempt-specific runtime-result bytes solely for the
  framing, size, SHA-256, and outcome-preservation validation required above;
- deletion or rename of any host/destination object except the single
  identity-bound `M:\.dropbox.device` target; the only additional cleanup is
  removal of the exact newly created project-local synthetic fixture
  directories and zero-byte `barrier_target.bin` by the same frozen fixture
  after their evidence is captured; the attempt-specific runtime-result file
  may not be deleted or replaced;
- network, Yahoo/yfinance/provider access, acquisition, R5 runtime construction,
  migration, source quarantine, cutover, Stage B, later checkpoint,
  replacement-candidate work, or Checkpoint 3B acceptance.

`C:\Projects\Market Rotation Intelligence Engine` remains the sole authorized
and authoritative MRIE root throughout this task. The candidate remains
non-authoritative.
