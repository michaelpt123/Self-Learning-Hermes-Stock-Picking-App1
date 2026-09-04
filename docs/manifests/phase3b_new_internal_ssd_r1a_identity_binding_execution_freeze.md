# Phase 3B New Internal SSD R1A Identity-Binding Execution Freeze

**Freeze date:** September 4, 2026

**Attempt ID:** `899834234d66425eaa7d56ee2c024e88`

**State before invocation:** `ARMED / AUTHORITY_CONSUMED`

**Permitted result:** `READY_FOR_R1B_FREEZE` or fail-closed
`DATA_INSUFFICIENT`; neither result authorizes R2 or R3

## Frozen authority

This record consumes the single R1A identity-binding attempt authorized by
[`phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md`](phase3b_new_internal_ssd_provisioning_readiness_audit_authorization.md)
before the frozen invocation begins. This stricter pre-consumption supersedes
that record's first-query consumption trigger for this attempt. Cancellation,
launcher failure, token-gate failure, script-hash failure, provider failure,
incomplete output, or any other outcome cannot restore retry authority.

The invocation may perform only the exact current-token, non-elevated,
identity-only R1A query. It may not execute substantive R2 inspection or any R3
mutation. The current project root remains sole authority.

## Frozen implementation

- implementation commit: `693b57ce44d2cfdc6bc19aeb33dc15cdb49911a4`;
- binder path:
  `scripts/phase3b_new_internal_ssd_identity_binding.ps1`;
- binder bytes: `24,700`;
- binder SHA-256:
  `9277949BF6021615C9E9F81A5EC5E0DAAF6008624A831C88A9B38D790A9C20CE`;
- authorization bytes: `8,145`;
- authorization SHA-256:
  `19F04F1A6CB0D25DB156AFA37FE355EB1B1B04E13BEE4E3EC9283A4B8734FD7B`;
- focused-test path:
  `tests/test_phase3b_new_internal_ssd_audit_scripts.py`;
- focused-test bytes: `12,916`;
- focused-test SHA-256:
  `11C650D1FE912BF75236B9D70A208169566C79F5FE62C17338B8F42E2C8A582E`;
- interpreter:
  `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`;
- interpreter-reported version: `5.1.26100.9168`; and
- binder encoding: strict UTF-8 decoded from the single hash-verified byte read.

The volatile candidate locator is exact Disk 1 only for this R1A bootstrap. The
binder must independently enforce the complete frozen preliminary selector and
return twice-reconciled provider-qualified identity. It cannot promote the
volatile locator into durable identity.

## Frozen verification

The focused gate completed before this freeze:

- pytest: `10 passed`;
- Ruff check: passed;
- Ruff format check: passed;
- PowerShell 5.1 parse: no errors;
- unresolved/dynamic command AST nodes: zero;
- external command surface: only literal trusted-system
  `C:\Windows\System32\whoami.exe /groups /fo csv /nh` before storage query;
- storage command surface: only module-qualified `Get-Disk`,
  `Get-PhysicalDisk`, `Get-CimInstance`, `Get-PnpDevice`, and
  `Get-PnpDeviceProperty`; and
- static mutation, elevation-launch, network, raw-sector, and content surface:
  absent.

Initial reviews found scalar-array, token-enforcement, null-cast,
provider-bridge, barrier, broad-query, dynamic-command, and method-allowlist
defects. All were corrected. Fresh exact-commit review of
`693b57ce44d2cfdc6bc19aeb33dc15cdb49911a4` and the exact binder hash above
reported no P1, P2, or P3 findings. A separate correction re-review confirmed
that the mandatory-integrity and declaring-expression/method findings were
resolved with no new P1, P2, or P3 finding.

## Exact verified-memory invocation

The payload file may be read once. The frozen byte count and SHA-256 must match
before strict decode and in-memory invocation. The Windows PowerShell child may
not load the payload by path a second time.

```powershell
$payloadPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_new_internal_ssd_identity_binding.ps1'
$expectedLength = 24700
$expectedHash = '9277949BF6021615C9E9F81A5EC5E0DAAF6008624A831C88A9B38D790A9C20CE'
$payloadBytes = [System.IO.File]::ReadAllBytes($payloadPath)
if ($payloadBytes.Length -ne $expectedLength) { throw 'R1A payload length mismatch.' }
$sha = [System.Security.Cryptography.SHA256]::Create()
try { $actualHash = ([BitConverter]::ToString($sha.ComputeHash($payloadBytes))).Replace('-', '') }
finally { $sha.Dispose() }
if ($actualHash -cne $expectedHash) { throw 'R1A payload SHA-256 mismatch.' }
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$payloadText = $utf8.GetString($payloadBytes)
$payloadBytes = $null
$payloadScript = [ScriptBlock]::Create($payloadText)
& $payloadScript
```

The exact command text above must be passed to:

```text
C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe -NoLogo -NoProfile -NonInteractive -Command <exact-command-text>
```

No elevation, retry, alternate script, parameter, fallback target, persistent
child output, or mutated environment is allowed.

## Result boundary

On `READY_FOR_R1B_FREEZE`, preserve the exact identity evidence in a tracked
R1A outcome, add the exact candidate identity to `AGENTS.md` and
`docs/CURRENT_PHASE.md`, and obtain a fresh independent R1B review before R2.
On every other result, preserve the failure and stop. In either case R1A is
closed and no disk, partition, volume, namespace, security, configuration, or
content mutation is authorized.
