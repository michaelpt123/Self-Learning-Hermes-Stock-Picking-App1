# Phase 3B R4 Post-Provision Protected-Root Readiness Audit Outcome

**Execution date:** September 5, 2026

**Audit ID:** `88f4334fcbde4cc1b8b1e3f84d3ba73e`

**Authorization:**
[`phase3b_r4_post_provision_readiness_audit_authorization.md`](phase3b_r4_post_provision_readiness_audit_authorization.md)

**Disposition:**
`NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP`

## Decisive finding

The declared R3-bound permanent volume-GUID path
`\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\` returned a 56-byte
file named `.dropbox.device` in addition to the non-authoritative MRIE candidate
directory and normal Windows volume metadata. This early-stop observation did
not independently re-prove the path's native volume or root identity.

The file was not opened and its content, origin, and purpose were not inspected.
Its presence is nevertheless a positive dedicated-use violation: it is not
approved MRIE content or recognized Windows filesystem metadata. The R4
authorization expressly makes any unapproved volume-root residue blocking.
That observed condition is dispositive even though later R4 checks were not
performed.

## Exact read-only observation

The observation ran from
`2026-09-05T15:24:50.9660771Z` through
`2026-09-05T15:24:51.0624871Z` with:

- current user SID
  `S-1-5-21-4231702041-3234388728-2310396672-1004`;
- `administrator_effective=false`; token elevation type and integrity level
  were not separately measured;
- one exact, non-recursive `Get-ChildItem -LiteralPath` of the permanent volume
  GUID spelling declared by R3;
- immediate-child names and metadata only;
- no marker or other child content read;
- no recursive child traversal; every returned child reported that it was not a
  reparse point;
- no network use, UAC request, privilege enablement, or intentional mutation.

The last bullet is an operator-recorded execution fact constrained by the
literal command below: no UAC request, privilege operation, content-reading
cmdlet, network operation, or mutating cmdlet appears in it. Incidental
operating-system logging, telemetry, cache, prefetch, auditing, or access-time
effects were not evaluated.

### Literal inline invocation

The exact command submitted to the ordinary host context is preserved here for
scope review. It was issued inline and was not a pre-frozen source file.

```powershell
$started = [DateTime]::UtcNow.ToString('o'); $identity = [Security.Principal.WindowsIdentity]::GetCurrent(); $principal = [Security.Principal.WindowsPrincipal]::new($identity); $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator); if ($isAdmin) { throw 'R4 refuses an elevated administrator token.' }; $root = '\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\'; $entries = @(Get-ChildItem -LiteralPath $root -Force -ErrorAction Stop | Sort-Object Name | ForEach-Object { [ordered]@{ name = [string]$_.Name; kind = $(if ($_.PSIsContainer) { 'DIRECTORY' } else { 'FILE' }); attributes = [int]$_.Attributes; length_bytes = $(if ($_.PSIsContainer) { $null } else { [UInt64]$_.Length }); reparse_point = [bool](($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) } }); [ordered]@{ schema = 'mrie.phase3b.r4.early-stop-observation.v1'; audit_id = '88f4334fcbde4cc1b8b1e3f84d3ba73e'; started_at_utc = $started; completed_at_utc = [DateTime]::UtcNow.ToString('o'); token = [ordered]@{ user_sid = [string]$identity.User.Value; administrator_effective = $isAdmin }; scope = [ordered]@{ exact_volume_root = $root; immediate_children_only = $true; child_content_read = $false; recursive = $false; marker_read = $false; mutation = $false; network = $false; uac = $false }; entries = $entries } | ConvertTo-Json -Depth 6 -Compress
```

| Name | Kind | Attributes | Length | Reparse point | Classification |
| --- | --- | ---: | ---: | --- | --- |
| `.dropbox.device` | file | `38` | 56 bytes | no | unapproved application residue — blocking |
| `Market Rotation Intelligence Engine` | directory | `16` | n/a | no | expected candidate-root name; native identity not re-proved |
| `System Volume Information` | directory | `22` | n/a | no | recognized Windows volume metadata |

## R4 gate disposition

| Gate | Result | Reason |
| --- | --- | --- |
| `ROOT-VOLUME-01` | `BLOCKING` | The declared R3-bound volume-GUID namespace contains unapproved non-MRIE residue; fresh native volume/root identity was not otherwise re-proved. |
| `ROOT-ALIAS-01` | `NOT_EVALUATED_DUE_TO_DISPOSITIVE_ROOT_RESIDUE` | Early stop after the decisive dedicated-use violation. |
| `ROOT-ACL-01-R4` | `NOT_EVALUATED_DUE_TO_DISPOSITIVE_ROOT_RESIDUE` | Early stop; no fresh ACL, SACL, mandatory-label, or AccessCheck claim is made. |
| `ROOT-IDENTITY-01` | `NOT_EVALUATED_DUE_TO_DISPOSITIVE_ROOT_RESIDUE` | Early stop; no fresh candidate-root or marker handle identity claim is made. |
| `ROOT-STATE-01` | `NOT_EVALUATED_DUE_TO_DISPOSITIVE_ROOT_RESIDUE` | Early stop; no process, handle, token, mapping, or Restart Manager closure claim is made. |
| `ROOT-NONAUTH-01` | `NOT_EVALUATED_DUE_TO_DISPOSITIVE_ROOT_RESIDUE` | The marker was not read; the prior R3 non-authoritative result remains historical evidence only. |

`NOT_READY` controls over the unevaluated facts because a directly observed
policy violation cannot be cured by additional read-only evidence. This record
does not claim that any unevaluated gate passed or failed.

## Preserved machine-readable evidence

- path:
  `reports/phase3b_r4_post_provision_readiness_early_stop_observation.json`;
- exact length: `875` bytes;
- SHA-256:
  `07A4261296700AA4FB9C949D84AEBF8B62B771BB1EFA855F65328289181023D7`;
- schema: `mrie.phase3b.r4.early-stop-observation.v1`; and
- JSON parse: passed.

The output is project-local governance evidence. Nothing was written to the
candidate volume.

## Scope closure and next decision

R4 stops and closes at this `NOT_READY` result. The candidate remains
non-authoritative, and `C:\Projects\Market Rotation Intelligence Engine`
remains the sole authorized and authoritative root.

No `.dropbox.device` content access or deletion, Dropbox inspection or
configuration change, ACL/security change, further candidate inspection, R4
rerun, R5 trusted-runtime construction, migration, cutover, Stage B, later
checkpoint, or replacement-candidate work is authorized by this outcome.

The smallest safe next decision is whether to authorize a narrowly reviewed
remediation that prevents non-MRIE software from writing at the dedicated
volume root, removes only the exact unapproved entry, verifies its absence, and
then separately reruns R4 from the beginning. Treating the entry as an accepted
exception would require a deliberate architecture/governance amendment and is
not implied.
