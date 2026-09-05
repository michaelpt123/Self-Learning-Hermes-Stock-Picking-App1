# Phase 3B R4 Root-Residue Remediation and Reaudit Execution Freeze

**Freeze date:** September 5, 2026

**Authorization:**
[`phase3b_r4_root_residue_remediation_and_reaudit_authorization.md`](phase3b_r4_root_residue_remediation_and_reaudit_authorization.md)

**Authorization-record commits:** `c674122`, `c1c5c9d`, and `d529df5`

**Reviewed implementation commit:**
`7515dad9fca1dbdbbeb02bfb9f6b58a0bd37f120`

**Attempt ID:** `942560f44ffa4187ba8d5feff5fef278`

**Runtime-result path:**
`reports/phase3b_r4_root_residue_remediation_942560f44ffa4187ba8d5feff5fef278_runtime_result.json`

**State:** `ARMED / AUTHORITY_CONSUMED`

## Authority-consumption boundary

The user expressly authorized the local Git commits required to preserve the
reviewed one-shot tooling, this execution freeze, and its later outcome. The
user also confirmed that none of these records is a Checkpoint 3B replacement
candidate.

Attempt `942560f44ffa4187ba8d5feff5fef278` is irreversibly consumed by this
committed freeze before the first project-local fixture operation or live
target/source query, whichever occurs first. Only the exact frozen invocation
described below may proceed once. Cancellation, launcher failure, fixture
failure, precheck stop, partial mutation, evidence failure, fresh-R4 result, or
any other outcome cannot restore authority or authorize a retry.

As of this freeze, no live `M:` or host-storage query, Dropbox/dbx
process/service query, disposable fixture operation, target deletion, DACL
change, or fresh R4 execution had occurred. The exact runtime-result path and
the exact fixture root were absent.

## Frozen execution chain

The one permitted invocation uses 64-bit Windows PowerShell 5.1, current-token
non-elevated execution, and this exact chain:

1. the exact Stage-1 command reconstructs and verifies Stage 2 in memory;
2. Stage 2 reconstructs the bootstrap assembly in memory and no-follow binds
   the project root, `scripts` directory, and launcher before a one-read exact
   launcher load;
3. the launcher reconstructs its native assembly in memory, no-follow binds
   the controller and result path, and performs a one-read exact controller
   load; and
4. the controller executes under a sanitized seven-variable child environment,
   preloads its exact R4 dependencies, atomically reserves the result before
   fixture/live work, and runs the single fail-closed sequence.

The outer executable is exactly:
`C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`.
Its argument array is exactly `-NoLogo`, `-NoProfile`, `-NonInteractive`,
`-ExecutionPolicy`, `Bypass`, `-Command`, and the frozen Stage-1 command.

### Outer invocation identities

- `scripts/phase3b_r4_root_residue_remediation_outer_invocation.json`:
  `18,733` bytes, SHA-256
  `A3D4A2D743140CE4E80C4209B0CD4C562F5C314A4CCD36C9B150BD2A5FA956A7`;
- `scripts/phase3b_r4_root_residue_remediation_outer_stage2.ps1`:
  `29,655` bytes, SHA-256
  `A35A6F88B146AD94ECF60767371A7C68B73B338A6340F9530EBB4617C911112E`;
- compressed Stage-2 payload: `11,879` bytes, SHA-256
  `AD794616709ADC5B6439EDB229B64F7D87B6635B7CE597888274B49D4E3CED14`;
- exact Stage-1 UTF-8 command: `16,435` bytes, SHA-256
  `383A56AF60C329CF5A3E65A745C19924878834702AD3C4ECD2B43922DBDC1F0F`;
- exact Windows command line: `16,571` characters (`16,572` including NUL),
  `33,142` UTF-16LE bytes, SHA-256
  `91C61B2430D79C30473E691FB3888F6FA52B46861831D818264DB19A78D957A5`;
- `scripts/phase3b_r4_root_residue_remediation.bootstrap_native.cs`:
  `26,258` bytes, SHA-256
  `9CEA9BE67338D029BAD3FFBF7D898E56DFD7018199A939102D169806E89509C7`;
- `scripts/phase3b_r4_root_residue_remediation.bootstrap_native.dll`:
  `17,408` bytes, SHA-256
  `81AE717C7A95D0ABACDB925CA0604211F3559FA44C036BBA5160F3037D0C7520`,
  full name `phase3b_r4_root_residue_remediation.bootstrap_native,
  Version=0.0.0.0, Culture=neutral, PublicKeyToken=null`, MVID
  `F8D3AB6D-E0E1-4ED4-84B5-43BDDAAA3E40`; and
- `scripts/phase3b_r4_root_residue_remediation_launcher.ps1`:
  `125,406` bytes, SHA-256
  `0F272AF6BD84CA370877059940597AAAB58A38B1A53DC07AFF6D53653E6B8FAC`.

### Controller identities

- `scripts/phase3b_r4_root_residue_remediation.ps1`: `168,509` bytes,
  SHA-256
  `180661C09EFFED390872C4C79FC3DC014363D3C29A40E285A2373FBFA10C85DE`;
- `scripts/phase3b_r4_root_residue_remediation.native.cs`: `104,164`
  bytes, SHA-256
  `82E68BBB7559D066E6A29414A36AE0BF81D006BD7BAA5C9CBA237EE89D1137E0`;
  and
- `scripts/phase3b_r4_root_residue_remediation.native.dll`: `51,200`
  bytes, SHA-256
  `50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862`,
  full name `phase3b_r4_root_residue_remediation.native,
  Version=0.0.0.0, Culture=neutral, PublicKeyToken=null`, MVID
  `11694045-B72E-4554-B735-9314595F343A`.

### Conditional fresh-R4 identities

- `scripts/phase3b_r4_post_remediation_readiness_audit.ps1`: `144,460`
  bytes, SHA-256
  `DE187D9DE76C064AC938EF768D1FF00E1E3DB824E700FC8AB1B15E05BE7F6C04`;
- `scripts/phase3b_r4_storage_observation.ps1`: `26,236` bytes,
  SHA-256
  `0F84CC7DA0BF610B861FD44E96ACC62725872411837DF0205FD00E16FE6014FF`;
- `scripts/phase3b_r4_post_remediation_readiness_audit.cs`: `66,142`
  bytes, SHA-256
  `73C6DAEA73DED2F2DA71B6E943BDAAFADCA663DD077E53993F571A10294E17E0`;
  and
- `scripts/phase3b_r4_post_remediation_readiness_audit.native.dll`:
  `43,520` bytes, SHA-256
  `5B6058BA903BE220445C68B39C4063D30D982AE66A836A4162D34201A211AEFE`,
  full name `phase3b_r4_post_remediation_readiness_audit.native,
  Version=1.0.0.0, Culture=neutral, PublicKeyToken=null`, MVID
  `071298B9-6F7D-482B-85A7-01C09EF74C64`.

## Reviewed behavior

The frozen controller must fail closed unless the authorization manifest's
exact identities, token state, volume/alias/root/candidate/target properties,
result-path reservation, fixture proofs, source-attribution facts, selected
process/service/effective-token facts, scoped dangerous-handle scans, DACL and
effective-access conditions, and before/after reconciliations all pass.

If they pass, the only permitted live mutations are:

1. one handle-bound DACL-only application to the exact candidate volume-root
   object, preserving owner, group, SACL, candidate child DACL/control, and all
   other child DACLs; and
2. deletion of only the retained identity-bound exact 56-byte
   `M:\.dropbox.device` regular file.

Fresh R4 may run only after the remediation and its complete postchecks pass.
It remains read-only and authorizes no R5 action.

## Verification and independent review

- combined focused suite: PASS, `91 passed`;
- Ruff formatting/lint checks: PASS;
- PowerShell parsing: PASS;
- controller `Validate` and `SelfTest`: PASS;
- exact DLL full-name/MVID checks: PASS;
- exact invocation reconstruction and non-mutating launcher validation: PASS;
- fixture/result absence and cleanup checks: PASS; and
- three independent final reviews of the frozen controller/R4 and
  launcher/bootstrap boundaries: no P1, P2, or P3 findings.

## Exclusions

This freeze does not authorize UAC or elevation; disk initialization,
partitioning, formatting, drive-letter changes, or any other storage mutation;
process/service termination, restart, reconfiguration, or startup/registry
change; blocker, Dropbox configuration/database/executable, unrelated,
historical, raw, private, or current-project content access; any other deletion
or ACL/owner/security change; network access; migration; cutover; Stage B; R5;
a later checkpoint; Checkpoint 3B acceptance; or creation of a replacement
candidate. `C:\Projects\Market Rotation Intelligence Engine` remains the sole
authoritative project root.
