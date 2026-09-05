# Phase 3B New Internal SSD Provisioning Execution Freeze

**Freeze date:** September 4, 2026

**Controlling authorization:**
[`phase3b_new_internal_ssd_provisioning_and_security_completion_authorization.md`](phase3b_new_internal_ssd_provisioning_and_security_completion_authorization.md)

**Readiness evidence:**
[`phase3b_new_internal_ssd_practical_readiness_outcome.md`](phase3b_new_internal_ssd_practical_readiness_outcome.md)

**State:** `ARMED_FOR_EXACT_GUARDED_RUN`

## Frozen implementation

- implementation commit:
  `b89b994da97eb2549ca13ba84543f739315f52a0`;
- script: `scripts/phase3b_new_internal_ssd_provision_and_secure.ps1`;
- exact script length: `39,753` bytes;
- exact script SHA-256:
  `7EA566F330F679B735C4F6F3D2D5EDFB77F6082DA95B3D51D983D12CFCACCABF`;
- execution engine: 64-bit Windows PowerShell 5.1; and
- mode: `Run` only.

The elevated loader must read the script bytes once, require the exact length
and SHA-256 above, decode strict UTF-8, create the script block from only those
verified in-memory bytes, and invoke it with `-Mode Run`. A path-only or
disk-number-only invocation is not the frozen run.

## Exact target and exclusions

The only mutable target is the internal Samsung 990 PRO 1 TB NVMe whose stable
identity includes serial `0025_3845_6141_9547.`, unique ID
`eui.0025384561419547`, firmware `8B2QJXD7`, and exact size
`1000204886016` bytes. Its current `Disk 1` number is non-authoritative.

The Timetec SATA Windows boot/system disk, including Disk 0 and `C:`, and the
PNY USB device, including current Disk 2 and `E:`, are forbidden mutation
targets. `D:` optical media is also ineligible.

## Guarded shape

Immediately before the first mutation, the elevated script must repeat the
stable multi-provider identity, role, RAW/zero-partition, health, pool, job,
label, and alias collision checks. It stops before mutation on any drift,
ambiguity, unavailable required observation, or collision.

If every barrier passes, the script may only:

1. initialize the exact unique disk ID as GPT;
2. create one maximum-size Microsoft Basic Data partition using the exact disk
   ID;
3. rebind that partition by its newly created GPT partition GUID;
4. format only that bound partition as NTFS/4 KiB with label `MRIE_SECURE`;
5. rebind the new volume by unique ID and object ID;
6. protect the canonical volume-GUID root ACL;
7. assign `M:` only to the rebound exact partition and prove that the alias
   resolves to the exact new volume;
8. collision-fail while creating the non-reparse, non-authoritative candidate
   root and marker through the canonical volume path; and
9. verify disk, partition, volume, alias, filesystem, marker, owner, and exact
   protected ACL state.

Every mutator is recorded as attempted before invocation. Therefore a command
that commits and then throws cannot be misreported as a pre-mutation stop.

## Verification before freeze

- Windows PowerShell parsing: PASS;
- focused provisioning safety tests: PASS, `12 passed`;
- Ruff check: PASS;
- Ruff formatting check: PASS;
- final exact-script Plan rehearsal: `READY_TO_PROVISION_NEW`;
- rehearsal target: the exact serial and unique ID above, RAW, zero partitions;
- rehearsal collision result: `M:` absent; and
- rehearsal mutation result: `mutation_attempted=false`.

Earlier focused review identified volatile disk-number mutations, an unbound
`M:` security path, adopt-existing directory behavior, suppressed provider
errors, late mutation journaling, and fragile failure-evidence publication.
The frozen implementation corrects each issue. The final source review and
focused gates found no remaining known P1 or P2 blocker.

## Result and recovery evidence

The primary persistent result path is:

`C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_provisioning_runtime_result.json`

The launcher removes only a stale instance of that exact generated report
before starting. The script writes its final or failure state there before
stdout. If the process exits without that result, subsequent action is limited
to read-only reconciliation of the exact Samsung identity and its new layout
before any correction.

`PROVISIONED_AND_VERIFIED` is the only successful terminal result. Once any
mutator is attempted, every failure is
`PARTIAL_MUTATION_REQUIRES_REVIEW`; blind rerun is prohibited.

## Unchanged boundaries

This run creates only a protected non-authoritative candidate. It does not
access or migrate existing project content, historical raw evidence, consumed
markers, private data, or credentials; it does not use the network or alter
the Windows/USB/optical disks; and it does not perform cutover, activate a
replacement Checkpoint 3B candidate, accept Checkpoint 3B, or begin a later
checkpoint.
