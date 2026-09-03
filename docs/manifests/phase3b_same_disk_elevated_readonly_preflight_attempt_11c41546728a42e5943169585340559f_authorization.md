# Phase 3B Same-Disk Elevated Read-Only Preflight Replacement Authorization

**Authorization date:** September 2, 2026

**Recorded at:** `2026-09-02T22:06:05.0797570-04:00`

**State:** `AUTHORIZED / UNCONSUMED / PREPARATION ONLY`

**Attempt identifier:** `11c41546728a42e5943169585340559f`

**Current authoritative MRIE root:**
`C:\Projects\Market Rotation Intelligence Engine`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted; no
implementation checkpoint is active

## Exact user authorization

> I explicitly authorize one fresh replacement attempt for the elevated
> read-only same-disk preflight of exact Disk 0 and C:. You may prepare and
> independently review new project-local authorization, freeze, and outcome
> records; assign a new attempt identifier; revalidate the frozen launcher and
> payload; and launch the preflight once through UAC.
>
> The elevated payload may inspect only supported shrink size,
> BitLocker/device encryption, Windows Recovery, BCD, dirty-bit, non-repair
> filesystem health, VSS metadata, and exact storage identity/layout metadata.
>
> No shrinking, repair, optimization, partition or volume creation,
> formatting, drive-letter assignment, ACL, owner, or configuration changes,
> historical raw/marker/private access, network access, VHDX operations, or
> other mutation is authorized. UAC cancellation, launch failure, timeout, or
> incomplete evidence consumes this attempt and does not authorize an
> automatic retry.

## Exact supplemental user authorization

**Supplemental authorization date:** September 3, 2026

**Recorded at:** `2026-09-03T09:43:42-04:00`

> For fresh attempt `11c41546728a42e5943169585340559f`, I additionally
> authorize the existing byte-identical payload to inspect read-only Disk 0
> physical-disk health and storage-reliability metadata, including temperature,
> wear, error counters, power-on hours, and cycle counts. This grants no mutation
> authority and does not alter any other restriction or the one-attempt,
> no-retry rule.

This supplemental statement resolves the physical-disk health and reliability
scope explicitly. It supplements rather than replaces the controlling
authorization above.

## Relationship to the consumed attempt

Prior attempt `ed5d5af6ced54450af7e69b529959504` remains permanently closed
with disposition `NOT_EXECUTED / UAC_CANCELLED / NO_QUERY /
AUTHORITY_CONSUMED` at outcome commit
`393e0f9ce9dbd52677ec98c042901851b923871f`. This authorization neither
revives that attempt nor permits its launcher binding to be invoked.

This is separate authority for only attempt
`11c41546728a42e5943169585340559f`. It supplies no authority to retry this
new attempt after its pre-UAC execution freeze consumes it.

## Authorized project-local preparation

Before any UAC prompt or host query, the ordinary non-elevated workflow may:

1. create this attempt-specific authorization and later freeze and outcome
   records;
2. rebind the existing launcher only to this authorization filename, its
   exact length and SHA-256, and this attempt identifier;
3. keep the payload template byte-identical at 117,914 bytes with SHA-256
   `48FEC9F1FC5547EB1F5EF3222F419A400139F2A111177501914F4B3A57A06951`;
4. parse both sources under PowerShell 7 and Windows PowerShell 5.1, inspect
   their syntax trees, scan for prohibited mutation commands, run pure
   synthetic parser checks, and verify payload expansion without creating a
   preflight pipe, executing the launcher or payload, requesting elevation, or
   making a host query;
5. independently review the exact final bytes and project-local governance
   records; and
6. commit an implementation freeze and then a separate execution freeze.

No validation step may execute the launcher or payload, request elevation,
enumerate a host namespace, or query Disk 0, `C:`, recovery, BCD, encryption,
health, VSS, historical evidence, private artifacts, or the network.

## Exact authorized elevated inspection

One UAC-approved elevated payload may inspect only exact Disk 0, its exact
partitions, and `C:` for:

1. disk and physical-disk identity/layout, offline, read-only, clustered,
   pooling, health, and operational metadata; partition, volume, filesystem,
   and alias metadata; and physical-disk storage-reliability fields including
   temperature, temperature maximum, wear, corrected, total, and uncorrected
   read/write error counters, power-on hours, start/stop cycles, and load/unload
   cycles;
2. the Windows-reported minimum and maximum supported `C:` partition size and
   resulting maximum shrink amount;
3. BitLocker or device-encryption conversion, protection, encryption-method,
   percentage, and lock-state metadata without reading recovery secrets;
4. Windows Recovery Environment status and binding;
5. only the bounded Boot Configuration Data needed to reconcile the current
   Windows, recovery, and recovery-ramdisk SDI bindings;
6. the NTFS dirty-bit and non-repair health status;
7. Volume Shadow Copy storage and snapshot metadata for `C:`; and
8. exact identity and layout facts needed to detect drift from the frozen
   non-elevated baseline.

The payload may use only read/query commands and APIs. It may not request an
exclusive filesystem lock, schedule a repair, or invoke any mutating mode.

## Mandatory execution controls

The payload logic must remain byte-identical. The rebound launcher must:

- verify the exact payload and authorization length and SHA-256 before use;
- obtain two random current-user-only named pipes and an independent random
  256-bit HMAC key;
- expand each frozen placeholder exactly once and deliver the payload through
  the one-way memory-only pipe;
- launch exact Windows PowerShell 5.1 through the operating-system System32
  path with `-NoProfile`, a minimal frozen environment, and no project-local
  script path supplied to the elevated child;
- authenticate ordered `CHILD_STARTED`, `QUERY_STARTING`, and `RESULT` frames
  and reconcile the exact child identifier, attempt identifier, hashes, frame
  sequence, child exit, and result schema;
- reject missing, extra, malformed, unauthenticated, drifting, timed-out, or
  incomplete evidence; and
- write no persistent elevated evidence or other elevated output file.

The child must verify the exact environment allowlist before importing only
literal trusted Windows module manifests. Every query command must resolve
beneath the Windows directory and use a module-qualified command or exact
System32 native path.

The child must authenticate and flush `CHILD_STARTED` before any query and
`QUERY_STARTING` immediately before the first authorized query, which must be
`Storage\Get-Disk -Number 0`. It must reconcile the frozen Disk 0, physical
disk, four-partition, `C:` partition, and `C:` volume identities before
collecting the remaining facts. Identity drift must block further collection.

BCD access is limited to the boot-manager object, the current Windows object,
one valid recovery-loader identifier referenced by those bounded results, and
that loader's exact standard ramdisk-options object. The payload may never
enumerate the BCD store.

The elevated payload and each native read-only query process must remain in
the frozen kill-on-close job and deadline model. The 300-second payload
deadline, 360-second loader deadline, 30-second native-query deadline,
65,536-byte per-native-query capture limit, and 262,144-byte aggregate
native-output budget remain mandatory. A containment, resume, termination,
wait, output-budget, or descendant-accounting failure is terminal.

Accepted terminal evidence statuses are only `EVIDENCE_COMPLETE`,
`NOT_READY`, `DATA_INSUFFICIENT`, and `DRIFT_BLOCKED`. `EVIDENCE_COMPLETE`
means only that the authorized metadata is sufficiently complete to inform a
later separately reviewed decision. It is not approval to shrink, mutate the
host, or amend the governing architecture.

## Explicit exclusions

This authorization does not permit:

- shrinking, resizing, extending, moving, creating, deleting, initializing,
  partitioning, formatting, labeling, mounting, unmounting, or assigning a
  drive letter;
- filesystem repair, optimization, consolidation, spot-fix, offline-fix,
  exclusive-lock request, or scheduling a boot-time operation;
- reading a BitLocker recovery password, recovery key, key file, certificate
  private key, credential, or other secret;
- changing an ACL, owner, SACL, inheritance flag, attribute, path, registry
  value, BCD entry, Windows Recovery setting, encryption state, pagefile,
  hibernation, crash-dump setting, shadow copy, account, role, service, task,
  driver, or any other host object;
- directory-child enumeration or outside-root file-content access;
- historical raw evidence, consumed marker, private artifact, another project,
  or network enumeration or access;
- VHDX operations, package installation, acquisition, historical replication,
  migration, cutover, Stage B, replacement-candidate work, Checkpoint 3B
  acceptance, or a later checkpoint; or
- any elevation or elevated action other than this one frozen read-only
  payload process and its bounded native read-only query children.

Incidental Windows UAC, process-creation, security-audit, telemetry, cache,
prefetch, pipe, job-object, or deadline-termination records are not evaluated
as storage mutations and must be disclosed in the outcome.

## Freeze, consumption, and completion gate

The exact final payload, launcher, and this authorization must be committed
only after fresh static, synthetic, expansion, and independent exact-byte
review. Any later edit invalidates that review and requires complete
revalidation before an implementation freeze.

A separate attempt-specific execution-freeze record must bind the
implementation-freeze commit, exact paths, lengths, SHA-256 values, and this
attempt identifier. It must be committed with state
`ARMED / AUTHORITY_CONSUMED` before UAC is presented. That transition consumes
this authorization even if the trusted wrapper fails, UAC is cancelled,
process creation fails, the payload times out, evidence is incomplete, or any
other failure occurs. No automatic or manual retry is authorized.

The trusted invocation must read the final launcher bytes exactly once, verify
one fixed length and one SHA-256 over those bytes, strictly decode those same
verified bytes as UTF-8, invoke that script block from memory exactly once,
and make no second attempt under any outcome.

The parent launcher's raw output is the only candidate result. It must be
preserved in a new attempt-specific outcome record, evaluated against this
authorization, independently reviewed, and committed through the ordinary
non-elevated project workflow.
