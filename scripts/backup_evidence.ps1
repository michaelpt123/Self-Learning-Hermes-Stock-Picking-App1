#Requires -Version 5.1
<#
.SYNOPSIS
Create one hash-verified, recovery-tested EVIDENCE_BACKUP_COPY of the MRIE raw
evidence, warehouse, review bundles, and Git history.

.DESCRIPTION
Authority: docs/manifests/backup_m_evidence_copy_authorization.md (Tier 1).

-Mode Rehearse copies into a disposable directory beneath <ProjectRoot>\reports\backup_rehearsal
and never contacts M:. -Mode Run copies once into
M:\Market Rotation Intelligence Engine\backups\<run-id>\ after the volume and
candidate-marker identity checks pass. The run directory is created once and
never reused, overwritten, or deleted by this tool. Nothing is read at the M:
volume root.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Rehearse', 'Run')]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [string]$Destination,

    [string]$ProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine',

    [string]$RunId = '',

    [string]$ExpectedRawAggregate = 'E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B',

    [int]$ExpectedRawFileCount = 62,

    [long]$ExpectedRawBytes = 918622,

    [switch]$IncludePrivate
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$AuthorizedRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$AuthorizedRunDestination = 'M:\Market Rotation Intelligence Engine'
$ExpectedVolumeLabel = 'MRIE_SECURE'
$ExpectedVolumeGuid = '{73d9852e-d279-4337-8375-6da66d762103}'
$ExpectedDiskUniqueIdFragment = '0025384561419547'
$ExpectedDiskGuid = '{95efed31-6b17-4f6c-b270-d16290a97db1}'
$ExpectedMarkerName = 'NONAUTHORITATIVE_CANDIDATE.json'
$ExpectedMarkerBytes = 1133
$ExpectedMarkerSha256 = 'A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18'
$GovernedMarkers = @('AGENTS.md', 'pyproject.toml', 'docs\ARCHITECTURE_BLUEPRINT.md')

function Write-Log([string]$Message) {
    Write-Host ("[backup] {0}" -f $Message)
}

function Get-Sha256Hex([string]$Path) {
    # Direct .NET hashing: no dependency on module auto-loading (Get-FileHash) in the calling host.
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    try {
        $sha = [System.Security.Cryptography.SHA256]::Create()
        try { $hash = $sha.ComputeHash($stream) } finally { $sha.Dispose() }
    } finally {
        $stream.Dispose()
    }
    return (($hash | ForEach-Object { $_.ToString('X2') }) -join '')
}

function Assert-NoReparse([System.IO.FileSystemInfo]$Item) {
    if (($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw "Reparse point encountered and refused: $($Item.FullName)"
    }
}

function Get-RelativePosixPath([string]$Base, [string]$FullPath) {
    $baseTrimmed = $Base.TrimEnd('\') + '\'
    if (-not $FullPath.StartsWith($baseTrimmed, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Path escapes its base: $FullPath"
    }
    return $FullPath.Substring($baseTrimmed.Length).Replace('\', '/')
}

function Sort-Ordinal([string[]]$Values) {
    $copy = [string[]]$Values.Clone()
    [array]::Sort($copy, [System.StringComparer]::Ordinal)
    return $copy
}

function Get-TreeInventory([string]$Base, [string]$TreeRelative) {
    # Returns entries (ordinal path order) of every regular file beneath $Base\$TreeRelative.
    $treePath = Join-Path $Base $TreeRelative
    $treeItem = Get-Item -LiteralPath $treePath
    Assert-NoReparse $treeItem
    $byPath = @{}
    foreach ($file in (Get-ChildItem -LiteralPath $treePath -Recurse -File -Force)) {
        Assert-NoReparse $file
        $relative = Get-RelativePosixPath $Base $file.FullName
        $byPath[$relative] = [pscustomobject]@{
            relative = $relative
            bytes    = [long]$file.Length
            sha256   = Get-Sha256Hex $file.FullName
            full     = $file.FullName
        }
    }
    $ordered = @()
    foreach ($key in (Sort-Ordinal @($byPath.Keys))) { $ordered += $byPath[$key] }
    return ,$ordered
}

function Get-Sha256OfText([string]$Text) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try { $hash = $sha.ComputeHash($bytes) } finally { $sha.Dispose() }
    return (($hash | ForEach-Object { $_.ToString('X2') }) -join '')
}

function Get-AggregateDigest($Entries, [string]$Rule) {
    # Documented rule: SHA-256 over sorted UTF-8 lines "FILE_SHA256  BYTE_COUNT  PROJECT_RELATIVE_POSIX_PATH\n".
    # Rule variants pin the two ambiguities of that sentence: sort key (whole line vs path) and hex case.
    $lower = $Rule.EndsWith('-lower')
    $lines = @($Entries | ForEach-Object {
        $hex = if ($lower) { $_.sha256.ToLowerInvariant() } else { $_.sha256 }
        "{0}  {1}  {2}`n" -f $hex, $_.bytes, $_.relative
    })
    if ($Rule.StartsWith('line-sorted')) {
        $lines = Sort-Ordinal $lines
    }
    return (Get-Sha256OfText ($lines -join ''))
}

# The recorded aggregate E7D60135... reconciles under 'path-sorted-upper' (verified September 6, 2026).
$AggregateRules = @('path-sorted-upper', 'line-sorted-upper', 'path-sorted-lower', 'line-sorted-lower')

function Resolve-AggregateRule($Entries, [string]$Expected) {
    # Returns the rule variant whose digest equals $Expected, or the default when no expectation is given.
    if ([string]::IsNullOrWhiteSpace($Expected)) { return $AggregateRules[0] }
    foreach ($rule in $AggregateRules) {
        if ((Get-AggregateDigest $Entries $rule) -eq $Expected.ToUpperInvariant()) { return $rule }
    }
    return $null
}

function Invoke-Git([string]$Root, [string[]]$GitArgs) {
    $ErrorActionPreference = 'Continue'
    $output = & git -C $Root @GitArgs 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw ("git {0} failed: {1}" -f ($GitArgs -join ' '), ($output -join ' '))
    }
    return $output
}

function Copy-FileVerified([string]$SourceFull, [string]$TargetFull, [string]$ExpectedSha256) {
    $targetDir = Split-Path -Parent $TargetFull
    if (-not (Test-Path -LiteralPath $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir | Out-Null
    }
    if (Test-Path -LiteralPath $TargetFull) {
        throw "Refusing to overwrite an existing destination file: $TargetFull"
    }
    Copy-Item -LiteralPath $SourceFull -Destination $TargetFull
    $actual = Get-Sha256Hex $TargetFull
    if ($actual -ne $ExpectedSha256) {
        throw "Copy hash mismatch for $TargetFull (expected $ExpectedSha256, got $actual)"
    }
}

$startedAt = [DateTime]::UtcNow
$result = [ordered]@{
    schema_version   = 'mrie.evidence_backup_result.v1'
    mode             = $Mode
    status           = 'NOT_STARTED'
    labels           = @('EVIDENCE_BACKUP_COPY', 'NONAUTHORITATIVE', 'NOT_SEALED_REPLICA')
    authority        = 'docs/manifests/backup_m_evidence_copy_authorization.md'
    started_at_utc   = $startedAt.ToString('o')
    project_root     = $null
    host             = $null
    head             = $null
    worktree_clean   = $null
    run_id           = $null
    destination_root = $null
    run_directory    = $null
    destination_identity = $null
    write_started    = $false
    raw_inventory    = $null
    copied_files     = 0
    copied_bytes     = 0
    bundle           = $null
    recovery_test    = $null
    error            = $null
    finished_at_utc  = $null
}

$resultPath = $null
try {
    # ---- 1. Project root and Git identity --------------------------------------------------
    $root = (Resolve-Path -LiteralPath $ProjectRoot).Path.TrimEnd('\')
    foreach ($marker in $GovernedMarkers) {
        if (-not (Test-Path -LiteralPath (Join-Path $root $marker) -PathType Leaf)) {
            throw "Project root is missing governed marker $marker"
        }
    }
    $result.project_root = $root
    $head = ((Invoke-Git $root @('rev-parse', 'HEAD')) -join '').Trim()
    if ($head -notmatch '^[0-9a-f]{40}$') { throw "Unexpected HEAD identity: $head" }
    $status = @(Invoke-Git $root @('status', '--porcelain'))
    $clean = ($status.Count -eq 0)
    $result.head = $head
    $result.worktree_clean = $clean
    $runIdSupplied = -not [string]::IsNullOrWhiteSpace($RunId)
    if (-not $runIdSupplied) {
        $RunId = 'evidence-backup-{0}-{1}' -f $startedAt.ToString('yyyyMMddTHHmmssZ'), $head.Substring(0, 7)
    }
    if ($RunId -notmatch '^[A-Za-z0-9._-]{1,120}$') { throw "Invalid run id: $RunId" }
    $result.run_id = $RunId
    $reportsDir = Join-Path $root 'reports'
    $candidateResult = Join-Path $reportsDir ("backup_{0}_result.json" -f $RunId)
    if (Test-Path -LiteralPath $candidateResult) {
        throw "Result file already exists and will not be overwritten: $candidateResult"
    }
    $resultPath = $candidateResult
    $result.host = [ordered]@{
        ps_version = $PSVersionTable.PSVersion.ToString()
        ps_edition = [string]$PSVersionTable.PSEdition
        git        = ((Invoke-Git $root @('--version')) -join '').Trim()
    }
    if ($Mode -eq 'Run' -and $IncludePrivate) {
        throw 'Run mode excludes data\private under the authorization record.'
    }
    if ($Mode -eq 'Run' -and $runIdSupplied) {
        throw 'Run mode generates its own run id; do not supply -RunId.'
    }
    if ($Mode -eq 'Run' -and $root -ne $AuthorizedRoot) {
        throw "Run mode requires the exact authorized root $AuthorizedRoot"
    }
    if ($Mode -eq 'Run' -and -not $clean) {
        throw 'Run mode requires a clean committed worktree so the bundle matches the tree.'
    }

    # ---- 2. Source inventory (read-only) ----------------------------------------------------
    Write-Log 'Inventorying data/raw/yahoo'
    $rawEntries = Get-TreeInventory $root 'data\raw\yahoo'
    $rawBytes = [long](($rawEntries | Measure-Object -Property bytes -Sum).Sum)
    if ($ExpectedRawFileCount -gt 0 -and $rawEntries.Count -ne $ExpectedRawFileCount) {
        throw "Raw inventory has $($rawEntries.Count) files; expected $ExpectedRawFileCount"
    }
    if ($ExpectedRawBytes -gt 0 -and $rawBytes -ne $ExpectedRawBytes) {
        throw "Raw inventory totals $rawBytes bytes; expected $ExpectedRawBytes"
    }
    $aggregateRule = Resolve-AggregateRule $rawEntries $ExpectedRawAggregate
    if ($null -eq $aggregateRule) {
        $variants = ($AggregateRules | ForEach-Object { "{0}={1}" -f $_, (Get-AggregateDigest $rawEntries $_) }) -join '; '
        throw "Raw aggregate digest does not match expected $ExpectedRawAggregate under any rule variant ($variants)"
    }
    $rawAggregate = Get-AggregateDigest $rawEntries $aggregateRule
    $result.raw_inventory = [ordered]@{
        file_count = $rawEntries.Count
        byte_total = $rawBytes
        aggregate_rule = $aggregateRule
        aggregate_sha256 = $rawAggregate
        expected_aggregate_sha256 = $ExpectedRawAggregate
    }
    Write-Log ("Raw inventory reconciled: {0} files, {1} bytes, aggregate {2} ({3})" -f $rawEntries.Count, $rawBytes, $rawAggregate, $aggregateRule)

    $extraSources = @()
    $warehouse = Join-Path $root 'data\warehouse\mrie.duckdb'
    if (Test-Path -LiteralPath $warehouse -PathType Leaf) {
        $item = Get-Item -LiteralPath $warehouse
        Assert-NoReparse $item
        $extraSources += [pscustomobject]@{ relative = 'data/warehouse/mrie.duckdb'; bytes = [long]$item.Length; sha256 = Get-Sha256Hex $item.FullName; full = $item.FullName }
    }
    $reviewDir = Join-Path $root 'reports\review'
    if (Test-Path -LiteralPath $reviewDir -PathType Container) {
        foreach ($zip in (Get-ChildItem -LiteralPath $reviewDir -File -Filter '*.zip')) {
            Assert-NoReparse $zip
            $extraSources += [pscustomobject]@{ relative = ('reports/review/' + $zip.Name); bytes = [long]$zip.Length; sha256 = Get-Sha256Hex $zip.FullName; full = $zip.FullName }
        }
    }
    if ($IncludePrivate) {
        $privateDir = Join-Path $root 'data\private'
        if (Test-Path -LiteralPath $privateDir -PathType Container) {
            $extraSources += Get-TreeInventory $root 'data\private'
        }
    }

    # ---- 3. Destination identity (Run) or containment (Rehearse) --------------------------
    $destinationRoot = $Destination.TrimEnd('\')
    if ($Mode -eq 'Run') {
        if ($destinationRoot -ne $AuthorizedRunDestination) {
            throw "Run mode destination must be exactly $AuthorizedRunDestination"
        }
        $principal = New-Object System.Security.Principal.WindowsPrincipal([System.Security.Principal.WindowsIdentity]::GetCurrent())
        if ($principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
            throw 'Run mode refuses an elevated token.'
        }
        Import-Module Storage -ErrorAction Stop
        $volume = Get-Volume -DriveLetter 'M'
        $identity = [ordered]@{
            drive_letter = 'M'
            file_system = [string]$volume.FileSystem
            label = [string]$volume.FileSystemLabel
            unique_id = [string]$volume.UniqueId
            health = [string]$volume.HealthStatus
            disk_unique_id = $null
        }
        if ($identity.file_system -ne 'NTFS') { throw "M: file system is '$($identity.file_system)', expected NTFS" }
        if ($identity.label -ne $ExpectedVolumeLabel) { throw "M: label is '$($identity.label)', expected $ExpectedVolumeLabel" }
        if ($identity.health -ne 'Healthy') { throw "M: health is '$($identity.health)', expected Healthy" }
        if ($identity.unique_id.ToLowerInvariant() -notlike ('*' + $ExpectedVolumeGuid.ToLowerInvariant() + '*')) {
            throw "M: volume unique id '$($identity.unique_id)' does not carry $ExpectedVolumeGuid"
        }
        try {
            $partition = Get-Partition -DriveLetter 'M'
            $disk = Get-Disk -Number $partition.DiskNumber
            $identity.disk_number = [int]$partition.DiskNumber
            $identity.disk_guid = [string]$disk.Guid
            $identity.disk_unique_id = [string]$disk.UniqueId
            $identity.partition_guid = [string]$partition.Guid
        } catch {
            throw "Disk identity could not be read: $($_.Exception.Message)"
        }
        if ($identity.disk_guid.ToLowerInvariant() -ne $ExpectedDiskGuid.ToLowerInvariant()) {
            throw "Disk GPT guid '$($identity.disk_guid)' does not match $ExpectedDiskGuid"
        }
        if ($identity.partition_guid.ToLowerInvariant() -ne $ExpectedVolumeGuid.ToLowerInvariant()) {
            throw "Partition guid '$($identity.partition_guid)' does not match $ExpectedVolumeGuid"
        }
        if ($identity.disk_unique_id -notlike ('*' + $ExpectedDiskUniqueIdFragment + '*')) {
            Write-Log "Note: disk UniqueId '$($identity.disk_unique_id)' does not carry the EUI fragment; GPT disk and partition GUIDs reconciled instead"
        }
        $candidate = Get-Item -LiteralPath $destinationRoot
        if (-not $candidate.PSIsContainer) { throw 'Candidate root is not a directory.' }
        Assert-NoReparse $candidate
        $markerPath = Join-Path $destinationRoot $ExpectedMarkerName
        $marker = Get-Item -LiteralPath $markerPath
        Assert-NoReparse $marker
        if ([long]$marker.Length -ne $ExpectedMarkerBytes) { throw "Candidate marker is $($marker.Length) bytes, expected $ExpectedMarkerBytes" }
        $markerHash = Get-Sha256Hex $marker.FullName
        if ($markerHash -ne $ExpectedMarkerSha256) { throw "Candidate marker hash $markerHash does not match $ExpectedMarkerSha256" }
        $identity.marker_sha256 = $markerHash
        $result.destination_identity = $identity
        Write-Log 'M: volume, disk, candidate directory, and marker identity reconciled'
    } else {
        $rehearsalBase = (Join-Path $root 'reports\backup_rehearsal').TrimEnd('\')
        if (-not (Test-Path -LiteralPath $rehearsalBase)) { New-Item -ItemType Directory -Path $rehearsalBase | Out-Null }
        $resolvedBase = (Resolve-Path -LiteralPath $rehearsalBase).Path.TrimEnd('\')
        if (-not (Test-Path -LiteralPath $destinationRoot)) { New-Item -ItemType Directory -Path $destinationRoot | Out-Null }
        $destinationRoot = (Resolve-Path -LiteralPath $destinationRoot).Path.TrimEnd('\')
        if (-not $destinationRoot.StartsWith($resolvedBase + '\', [System.StringComparison]::OrdinalIgnoreCase) -and $destinationRoot -ne $resolvedBase) {
            throw "Rehearse mode destination must lie beneath $resolvedBase"
        }
        $result.destination_identity = [ordered]@{ rehearsal_base = $resolvedBase }
    }
    $result.destination_root = $destinationRoot

    # ---- 4. Copy-once run directory (consumption point in Run mode) -----------------------
    $backupsDir = Join-Path $destinationRoot 'backups'
    $runDir = Join-Path $backupsDir $RunId
    if (Test-Path -LiteralPath $runDir) { throw "Run directory already exists and will not be reused: $runDir" }
    # Consumption point: the first write on the destination follows this line.
    $result.write_started = $true
    $result.run_directory = $runDir
    if (-not (Test-Path -LiteralPath $backupsDir)) { New-Item -ItemType Directory -Path $backupsDir | Out-Null }
    New-Item -ItemType Directory -Path $runDir | Out-Null
    Write-Log "Run directory created: $runDir"

    # ---- 5. Copy and verify ---------------------------------------------------------------
    $allSources = @($rawEntries) + @($extraSources)
    $copied = 0; $copiedBytes = [long]0
    foreach ($entry in $allSources) {
        $target = Join-Path $runDir ($entry.relative.Replace('/', '\'))
        Copy-FileVerified $entry.full $target $entry.sha256
        $copied += 1; $copiedBytes += $entry.bytes
    }
    $result.copied_files = $copied
    $result.copied_bytes = $copiedBytes
    Write-Log ("Copied and hash-verified {0} files ({1} bytes)" -f $copied, $copiedBytes)

    $copiedRawEntries = Get-TreeInventory $runDir 'data\raw\yahoo'
    $copiedAggregate = Get-AggregateDigest $copiedRawEntries $aggregateRule
    if ($copiedAggregate -ne $rawAggregate -or $copiedRawEntries.Count -ne $rawEntries.Count) {
        throw "Copied raw tree aggregate $copiedAggregate does not match source aggregate $rawAggregate"
    }
    $result.raw_inventory.copied_aggregate_sha256 = $copiedAggregate

    # ---- 6. Git bundle and recovery test -------------------------------------------------
    $bundleDir = Join-Path $runDir 'repo'
    New-Item -ItemType Directory -Path $bundleDir | Out-Null
    $bundlePath = Join-Path $bundleDir ("mrie-{0}.bundle" -f $head.Substring(0, 7))
    Invoke-Git $root @('bundle', 'create', '--quiet', $bundlePath, '--all') | Out-Null
    Invoke-Git $root @('bundle', 'verify', '--quiet', $bundlePath) | Out-Null
    $bundleHash = Get-Sha256Hex $bundlePath
    $result.bundle = [ordered]@{ path = $bundlePath; sha256 = $bundleHash; bytes = [long](Get-Item -LiteralPath $bundlePath).Length; head = $head }
    Write-Log "Git bundle written and verified: $bundlePath"

    $scratchBase = Join-Path $root 'reports\backup_rehearsal'
    if (-not (Test-Path -LiteralPath $scratchBase)) { New-Item -ItemType Directory -Path $scratchBase | Out-Null }
    $scratch = Join-Path $scratchBase ("restore-{0}" -f $RunId)
    if (Test-Path -LiteralPath $scratch) { throw "Scratch restore directory already exists: $scratch" }
    Invoke-Git $root @('-c', 'core.longpaths=true', 'clone', '--quiet', $bundlePath, $scratch) | Out-Null
    $restoredHead = ((Invoke-Git $scratch @('rev-parse', 'HEAD')) -join '').Trim()
    if ($restoredHead -ne $head) { throw "Recovery clone HEAD $restoredHead does not match $head" }
    $restoredRaw = Get-TreeInventory $runDir 'data\raw\yahoo'
    $restoredAggregate = Get-AggregateDigest $restoredRaw $aggregateRule
    Remove-Item -LiteralPath $scratch -Recurse -Force
    $result.recovery_test = [ordered]@{
        clone_head = $restoredHead
        reread_raw_aggregate_sha256 = $restoredAggregate
        scratch_removed = (-not (Test-Path -LiteralPath $scratch))
        passed = ($restoredHead -eq $head -and $restoredAggregate -eq $rawAggregate)
    }
    if (-not $result.recovery_test.passed) { throw 'Recovery test did not pass.' }
    Write-Log 'Recovery test passed (bundle clones to HEAD; copied raw tree re-hashes to the source aggregate)'

    # ---- 7. Replica manifest --------------------------------------------------------------
    $replica = [ordered]@{
        schema_version = 'mrie.backup_replica.v1'
        labels = $result.labels
        authority = $result.authority
        mode = $Mode
        run_id = $RunId
        source_root = $root
        source_head = $head
        created_at_utc = [DateTime]::UtcNow.ToString('o')
        destination_identity = $result.destination_identity
        raw_inventory = $result.raw_inventory
        files = @($allSources | ForEach-Object { [ordered]@{ relative = $_.relative; bytes = $_.bytes; sha256 = $_.sha256 } })
        bundle = $result.bundle
        provenance = 'Acquisition run c3b-20260828-20260831t023624z-8bcd4e003943; implementation 8bcd4e0039438d6a717da3b40373d56d88b7fb8a; offline corrections b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990.'
        not_authoritative = $true
        not_sealed_replica = $true
    }
    $replicaPath = Join-Path $runDir 'BACKUP_REPLICA.json'
    if (Test-Path -LiteralPath $replicaPath) { throw "Replica manifest already exists: $replicaPath" }
    [System.IO.File]::WriteAllText($replicaPath, (($replica | ConvertTo-Json -Depth 8) + "`n"), (New-Object System.Text.UTF8Encoding($false)))
    $result.status = 'COMPLETED'
}
catch {
    if ($result.write_started) { $result.status = 'PARTIAL_WRITE_STOPPED' } else { $result.status = 'STOPPED_BEFORE_WRITE' }
    $result.error = $_.Exception.Message
    Write-Log ("FAILED: {0}" -f $_.Exception.Message)
}
finally {
    $result.finished_at_utc = [DateTime]::UtcNow.ToString('o')
    if ($resultPath) {
        $resultDir = Split-Path -Parent $resultPath
        if (-not (Test-Path -LiteralPath $resultDir)) { New-Item -ItemType Directory -Path $resultDir | Out-Null }
        [System.IO.File]::WriteAllText($resultPath, (($result | ConvertTo-Json -Depth 8) + "`n"), (New-Object System.Text.UTF8Encoding($false)))
        Write-Log "Result written: $resultPath"
    }
    Write-Output (($result | ConvertTo-Json -Depth 8))
}

if ($result.status -ne 'COMPLETED') { exit 1 }
exit 0
