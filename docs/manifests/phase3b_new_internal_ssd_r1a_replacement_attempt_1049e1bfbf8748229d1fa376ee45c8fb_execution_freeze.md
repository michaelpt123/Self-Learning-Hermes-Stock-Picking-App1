# Phase 3B New Internal SSD R1A Replacement Execution Freeze

**Freeze date:** September 4, 2026

**Attempt ID:** `1049e1bfbf8748229d1fa376ee45c8fb`

**State before invocation:** `ARMED / AUTHORITY_CONSUMED`

**Permitted result:** `READY_FOR_R1B_FREEZE` or fail-closed
`DATA_INSUFFICIENT`; neither result authorizes R2 or R3

## Frozen authority

This record consumes the single replacement attempt authorized by
[`phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_authorization.md`](phase3b_new_internal_ssd_r1a_replacement_attempt_1049e1bfbf8748229d1fa376ee45c8fb_authorization.md)
before invocation. Cancellation, loader/preflight/token failure, hash mismatch,
provider failure, incomplete output, or any other result cannot restore retry
authority. Closed prior attempt `899834234d66425eaa7d56ee2c024e88`
remains unchanged.

The invocation is R1A identity-only and current-token/non-elevated. It cannot
perform substantive R2 inspection or any R3 mutation. The current project root
remains sole authority.

## Frozen identities

- authorization commit: `03eb716721e54b81653c2edb054f84faacb205ca`;
- authorization bytes: `5,457`;
- authorization SHA-256:
  `03B0AE368F6CD11EDC6CB771D27626FFDCFC84D55B2A0D7D48AE0D5687B45010`;
- corrected implementation commit:
  `89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`;
- binder Git blob: `d6b264ef515a6233ba47e4c94dcd45f2211776d6`;
- binder path: `scripts/phase3b_new_internal_ssd_identity_binding.ps1`;
- binder bytes: `24,992`;
- binder SHA-256:
  `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`;
- focused-test Git blob: `ff8d7b269f1483104b0ac88febd2543ffe1fd8da`;
- focused-test path:
  `tests/test_phase3b_new_internal_ssd_audit_scripts.py`;
- focused-test bytes: `13,581`;
- focused-test SHA-256:
  `A5D7B53BCB93BE50574A197B997C3D0BEF56E1ACA4FB3737455A2F40C5928788`;
- interpreter:
  `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`;
- interpreter-reported version: `5.1.26100.9168`; and
- binder encoding: strict UTF-8 decoded from one hash-verified byte read.

## Frozen verification and review

- focused pytest: `11 passed`;
- Ruff check: passed;
- Ruff format check: passed;
- PowerShell 5.1 parse: no errors;
- unresolved/dynamic command AST nodes: zero;
- command and declaring-expression/method surfaces: exact allowlists passed;
- mutation, elevation-launch, network, raw-sector, filesystem enumeration,
  content, and persistent-output surfaces: absent;
- corrected-token DefineOnly verification previously passed on the current
  Medium-integrity token without a storage query;
- independent fresh governance review: no P1, P2, or P3 findings; and
- independent fresh exact corrected-binder review: no P1, P2, or P3 findings.

The binder reviewer independently reproduced the exact commit, Git blobs, byte
counts, SHA-256 values, PowerShell parse, command surface, method surface,
selector, provider bridges, and barrier logic. No script or storage query was
executed by that review.

## Exact verified-memory invocation

The child must receive exactly the following command text. It reads the binder
once, verifies exact length and SHA-256, strictly decodes those same bytes, and
invokes the resulting in-memory script block. It must not reload the binder by
path.

```powershell
$payloadPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_new_internal_ssd_identity_binding.ps1'
$expectedLength = 24992
$expectedHash = 'D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7'
$payloadBytes = [System.IO.File]::ReadAllBytes($payloadPath)
if ($payloadBytes.Length -ne $expectedLength) { throw 'R1A replacement payload length mismatch.' }
$sha = [System.Security.Cryptography.SHA256]::Create()
try { $actualHash = ([BitConverter]::ToString($sha.ComputeHash($payloadBytes))).Replace('-', '') }
finally { $sha.Dispose() }
if ($actualHash -cne $expectedHash) { throw 'R1A replacement payload SHA-256 mismatch.' }
$utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$payloadText = $utf8.GetString($payloadBytes)
$payloadBytes = $null
$payloadScript = [ScriptBlock]::Create($payloadText)
& $payloadScript
```

The exact command text above must be passed without parameters or environment
changes to:

```text
C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe -NoLogo -NoProfile -NonInteractive -Command <exact-command-text>
```

No elevation, retry, alternate script, selector, parameter, interpreter,
fallback target, persistent child output, or mutated environment is allowed.

## Result boundary

On `READY_FOR_R1B_FREEZE`, preserve the returned exact identity in a tracked
attempt outcome, add that exact identity to `AGENTS.md` and
`docs/CURRENT_PHASE.md`, and obtain fresh independent R1B review before R2. On
every other result, preserve the failure and stop. In every case this attempt
is permanently closed after the invocation. No disk, partition, volume,
namespace, security, configuration, or content mutation is authorized.
