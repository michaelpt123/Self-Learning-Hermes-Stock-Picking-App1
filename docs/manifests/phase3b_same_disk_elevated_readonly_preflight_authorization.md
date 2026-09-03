# Phase 3B Same-Disk Elevated Read-Only Preflight Authorization

**Authorization date:** September 2, 2026

**User statement:** "I am ok with you being able to change the disk and do whatever you'd like. As I said, this is strictly for this build so if something were to ever happen, we have restore points that would correct anything that was unintentional."

**Controlling user authorization:** "I authorize one elevated read-only same-disk preflight for exact Disk 0 and C:. It may inspect supported shrink size, BitLocker/device encryption, Windows Recovery, BCD, dirty-bit, filesystem health, and VSS metadata. No shrinking, repair, optimization, partition or volume creation, formatting, drive-letter assignment, ACL or configuration change, historical evidence access, network access, or other mutation is authorized."

**Current authoritative MRIE root:** `C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no implementation checkpoint is active

## Authorization interpretation

The precise read-only authorization controls this pass. The preceding broad
statement does not authorize a disk or host mutation now. One UAC consent may
be requested solely to run the frozen read-only payload under the user's
elevated Windows token. The payload may load only the exact trusted Windows
PowerShell modules and native query tools needed for the authorized inspection.

The belief that restore points would correct any unintended result is recorded
as `BELIEVED`, not `VERIFIED`. Windows restore points are not accepted as proof
of recovery from partition-table damage, complete physical-disk failure, or
loss of every MRIE data class. Any future mutation requires a separately
authorized, independently verified backup-and-recovery gate.

## Exact authorized inspection

One elevated read-only payload may inspect only exact Disk 0, its partitions,
and `C:` for:

1. current disk, physical-media, partition, volume, filesystem, alias, health,
   and storage-reliability metadata;
2. the Windows-reported minimum and maximum supported `C:` partition size and
   resulting maximum shrink amount;
3. BitLocker or device-encryption conversion, protection, encryption-method,
   percentage, and lock-state metadata without reading recovery secrets;
4. Windows Recovery Environment status and binding;
5. Boot Configuration Data needed to reconcile the current Windows, recovery,
   and recovery-ramdisk SDI bindings;
6. the NTFS dirty-bit and non-repair health status;
7. Volume Shadow Copy storage and snapshot metadata for `C:`; and
8. the exact identity/layout barrier needed to detect drift from the prior
   non-elevated observation.

The payload may use only read/query commands and APIs. Two ephemeral, random,
current-user-only named pipes may exist for the one payload process. The first
is a one-way, memory-only launcher-to-child channel carrying the already-frozen
expanded payload bytes; the child loader must verify their exact length and
SHA-256, substitute the command-line-bound HMAC key exactly once, then verify
the exact post-substitution length and SHA-256 before execution. It must not
resolve a project-local script path.
The second is the child-to-launcher result channel. Every result frame must be
authenticated with an independently random 256-bit HMAC key that is not
transmitted over either pipe. The parent must verify the frame sequence, HMAC,
exact child process identifier, schema, payload and authorization hashes, child
exit, and payload length before accepting evidence.

This transport does not claim resistance to malicious code already executing
as the same Windows user and able to inspect that user's process command lines.
The dedicated host is assumed not to be actively compromised during this
bounded metadata collection. That assumption is sufficient only for this
preflight; it is not proof of the future Custodian/Reader separation.

The launcher must temporarily replace its entire process environment with a
minimal frozen allowlist while creating the elevated child, then restore its
original environment. The parent supplies exactly seven names: `SystemRoot`,
`WINDIR`, `SystemDrive`, `USERPROFILE`, `COMSPEC`, `PATH`, and `PSModulePath`.
Windows PowerShell 5.1 deterministically adds `PathEXT=.CPL` and
`PSExecutionPolicyPreference=Bypass`, and may transform `PSModulePath` from the
trusted Windows module root to the exact machine-module-root-plus-Windows-
module-root form. The child must therefore observe and verify exactly nine
names, with only those two exact `PSModulePath` forms accepted. The allowlist
includes the exact expected `C:\Users\Michael` `USERPROFILE` value required by
the Windows PowerShell runtime, but `-NoProfile` remains mandatory and no
profile content may be read.
This removes inherited command/module search
paths and recognized CLR, AppDomain-manager, profiling, startup-hook, and
development-path activation variables before managed Windows PowerShell starts.
It must use the operating system's System32 path rather than inherited
SystemRoot and launch exact Windows PowerShell through .NET ProcessStartInfo.
The child must reject every additional environment-variable name before
loading query modules, disable unrestricted module autoload, import literal manifests only
from the trusted Windows module root, verify every query command resolves
beneath the Windows directory, and use module-qualified commands or exact
System32 native paths. This bounds inherited environment-based loading; it does
not claim to defeat pre-existing same-user or system compromise.

The elevated child may not write an evidence file or other persistent output.
It may create one unnamed, non-persistent Windows job object containing only
the elevated payload process and the native read-only query processes that it
launches. The job must use `KILL_ON_JOB_CLOSE`; its handle may live only for the
payload-process lifetime, and operating-system process teardown must close it.
This permits fail-closed termination of any still-running member or descendant
when the payload exits for any reason. The payload may also use a process-local
300-second self-termination deadline. Its in-memory loader may retain a
360-second process-local deadline across payload handoff so no pre-containment
gap is unbounded. The payload may terminate an exact native query process that
exceeds its 30-second deadline, its 65,536-byte combined stdout/stderr capture
limit, or the payload's 262,144-byte aggregate native-output budget. Native
output must be drained concurrently into fixed-size raw-byte buffers; retained
output is counted before append and cannot exceed either budget. These
transient lifetime controls are part of bounded execution; they do not
authorize a persistent host or storage change.
Rejected and timed-out captures must preserve their retained-before-rejection
byte counts, termination disposition, and command-versus-run limit scope
without treating partial text as evidence. The final result must report the
aggregate native-output bytes charged against the run budget.
Each native query process must be created suspended with no breakaway flag and
with an explicit inherited-handle list limited to its anonymous standard-I/O
pipe ends. It may resume only after membership in the exact kill-on-close job
has been verified or established and reverified. A containment, resume,
termination, wait, or descendant-accounting failure is terminal; it cannot be
accepted as ordinary evidence. Synthetic Windows PowerShell 5.1 testing of this
creation path may use only a harmless System32 command that prints a fixed
marker and does not inspect storage or other host metadata.
Project-local source, authorization, attempt, outcome, and review records may
be created through the ordinary non-elevated workflow.

## Explicit exclusions

This authorization does not permit:

- shrinking, resizing, extending, moving, creating, deleting, initializing,
  partitioning, formatting, labeling, mounting, unmounting, or assigning a
  drive letter;
- filesystem repair, optimization, consolidation, spot-fix, offline-fix,
  exclusive-lock request, or scheduling a boot-time operation;
- reading a BitLocker recovery password, recovery key, key file, certificate
  private key, or other secret;
- changing an ACL, owner, SACL, inheritance flag, attribute, path, registry
  value, BCD entry, Windows Recovery setting, BitLocker/device-encryption state,
  pagefile, hibernation, crash-dump setting, shadow copy, account, role, service,
  task, driver, or any other host object;
- directory-child enumeration or outside-root file-content access;
- historical raw evidence, consumed-marker, private-artifact, or other-project
  enumeration or access;
- VHDX operations, network access, package installation, acquisition,
  architecture acceptance, migration, cutover, Stage B, replacement-candidate
  work, or Checkpoint 3B acceptance; or
- any elevation or elevated action other than the single frozen read-only
  payload.

Incidental Windows UAC, process-creation, security-audit, telemetry, cache, or
prefetch effects, plus termination records if a deadline fires, are not
evaluated as storage mutations and must be disclosed in the outcome.

## Execution and completion gate

Before UAC execution, the exact payload and non-elevated named-pipe launcher
must be committed, syntax checked under both relevant PowerShell runtimes,
statically checked for mutation commands, and independently reviewed. The
launcher must contain literal payload and authorization identities, hash the
bytes it uses, reject drift, and pass the expanded bytes through the frozen
hash-verifying in-memory loader without letting the elevated child resolve a
project-local script path. A second committed execution-freeze record must
contain the first commit identity, exact launcher/payload/authorization hashes
and lengths, and one frozen attempt identifier. The trusted invocation must
hash the launcher bytes once and execute those verified bytes from memory.

Before UAC is presented, that execution-freeze record must be committed with
state "ARMED / AUTHORITY_CONSUMED". This deliberately consumes the one
authorization even if UAC is cancelled, process creation fails, the payload
times out, or evidence is incomplete; no automatic retry is allowed. This
conservative rule removes ambiguity at the first-query boundary.

The child must authenticate and flush CHILD_STARTED, QUERY_STARTING, and RESULT
frames in that order. It must compare the exact prior Disk 0, physical disk,
four-partition, C: partition, and C: volume identities before collecting the
remaining facts. It may query only the boot-manager object, current Windows
object, the one valid recovery-loader identifier referenced by those
authorized results, and the exact standard ramdisk-options object referenced
by that recovery loader; it may never enumerate the BCD store. The ramdisk
options must bind `boot.sdi` to exact Disk 0 partition 4. Missing, denied,
inconsistent, nonzero, drifting, timed-out, or malformed critical facts must
produce DATA_INSUFFICIENT, DRIFT_BLOCKED, or terminal failure, never a
sufficient status. Even
EVIDENCE_COMPLETE describes evidence completeness only; it is not approval to
shrink. The outcome may recommend a same-disk architecture amendment or return
NOT_READY; it cannot authorize or perform a mutation.
