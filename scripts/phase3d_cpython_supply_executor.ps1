$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

# This file is an inert helper library.  The accepted public bootstrap entry point
# dot-sources it by exact identity and invokes only Invoke-MrieCpythonTrustAnchorSupply.
# It deliberately contains no top-level dispatch and starts no process.

$script:MrieSupplyProjectRoot = "C:\Projects\Market Rotation Intelligence Engine"
$script:MrieSupplyPlanSchema = "mrie.phase3d_cpython_supply_plan.v1"
$script:MrieSupplySourceSchema = "mrie.phase3d_cpython_source_adapter.v1"
$script:MrieSupplyTerminalSchema = "mrie.phase3d_cpython_supply_terminal.v1"
$script:MrieSupplyInventorySchema = "mrie.phase3d_cpython_inventory.v1"
$script:MrieSupplyPeClosureSchema = "mrie.phase3d_cpython_pe_closure.v1"
$script:MrieSupplyFixtureRelativePath = "tests\fixtures\phase3d_cpython_supply_bootstrap_fixture.b64"
$script:MrieSupplyBootstrapRelativeRoot = "build\phase3d-cpython-trust-anchor-bootstrap"
$script:MrieSupplyMaximumArchiveBytes = [int64]268435456
$script:MrieSupplyMaximumRegularFiles = [int64]8400
$script:MrieSupplyMaximumDirectories = [int64]2100
$script:MrieSupplyMaximumDependencyRegularFiles = [int64]20000
$script:MrieSupplyMaximumDependencyDirectories = [int64]10000
$script:MrieSupplyMaximumExpandedBytes = [int64]2147483648
$script:MrieSupplyMaximumPathCharacters = 240
$script:MrieSupplyMaximumCompressionRatio = [int64]2000
$script:MrieSupplyMaximumEvidenceBytes = 67108864
$script:MrieSupplyMaximumOuterEvidenceBytes = 4194304
$script:MrieSupplyMaximumPeFiles = 2048
$script:MrieSupplyMaximumImports = 16384
$script:MrieSupplyReadBufferBytes = 1048576
$script:MrieSupplyCrc32Table = $null
$script:MrieSupplyActiveStopwatch = $null
$script:MrieSupplyWorkDeadlineElapsedMilliseconds = [int64]0
$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds = [int64]0
$script:MrieSupplyMutationAdmissionFloorMilliseconds = [int64]0

function Throw-MrieSupplyFault {
    param([Parameter(Mandatory = $true)][string]$Code)
    throw [System.InvalidOperationException]::new("MRIE_CPYTHON_SUPPLY_FAULT:" + $Code)
}

function Get-MrieSupplyFaultCode {
    param([Parameter(Mandatory = $true)]$ErrorRecord)
    $message = [string]$ErrorRecord.Exception.Message
    $prefix = "MRIE_CPYTHON_SUPPLY_FAULT:"
    if ($message.StartsWith($prefix, [System.StringComparison]::Ordinal)) {
        return $message.Substring($prefix.Length)
    }
    return "UNCLASSIFIED_FAILURE"
}

function Assert-MrieSupplyDeadline {
    param(
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    if (
        $DeadlineUtcTicks -le 0 -or
        $null -eq $script:MrieSupplyActiveStopwatch -or
        -not $script:MrieSupplyActiveStopwatch.IsRunning -or
        [int64]$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds -ge $DeadlineUtcTicks
    ) {
        Throw-MrieSupplyFault -Code ("DEADLINE_EXPIRED_" + $Stage)
    }
}

function Initialize-MrieSupplyMonotonicDeadlineContext {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context)
    foreach ($key in @('work_deadline_seconds','recovery_finalization_deadline_seconds','mutation_admission_floor_seconds')) {
        if (-not $Context.Contains($key)) { Throw-MrieSupplyFault -Code "MONOTONIC_DEADLINE_CONTEXT_INCOMPLETE" }
        Assert-MrieExactInteger -Value $Context[$key]
    }
    if (
        [int64]$Context.work_deadline_seconds -ne 3300 -or
        [int64]$Context.recovery_finalization_deadline_seconds -ne 3600 -or
        [int64]$Context.mutation_admission_floor_seconds -ne 300 -or
        $Context.stopwatch -isnot [Diagnostics.Stopwatch] -or
        -not $Context.stopwatch.IsRunning
    ) { Throw-MrieSupplyFault -Code "MONOTONIC_DEADLINE_CONTEXT_INVALID" }
    $script:MrieSupplyActiveStopwatch = $Context.stopwatch
    $script:MrieSupplyWorkDeadlineElapsedMilliseconds = [int64]$Context.work_deadline_seconds * 1000
    $script:MrieSupplyRecoveryDeadlineElapsedMilliseconds = [int64]$Context.recovery_finalization_deadline_seconds * 1000
    $script:MrieSupplyMutationAdmissionFloorMilliseconds = [int64]$Context.mutation_admission_floor_seconds * 1000
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $script:MrieSupplyWorkDeadlineElapsedMilliseconds -Stage "CONTEXT_INITIALIZATION"
}

function Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds {
    if ($script:MrieSupplyRecoveryDeadlineElapsedMilliseconds -le 0) {
        Throw-MrieSupplyFault -Code "RECOVERY_DEADLINE_NOT_INITIALIZED"
    }
    return [int64]$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds
}

function Get-MrieSupplySha256 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hash = $algorithm.ComputeHash($Bytes)
        return ([System.BitConverter]::ToString($hash)).Replace("-", "")
    }
    finally {
        $algorithm.Dispose()
    }
}

function Get-MrieSupplyFileSha256 {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $stream = [System.IO.File]::Open(
        $LiteralPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        if ($stream.Length -lt 0 -or $stream.Length -gt $MaximumBytes) {
            Throw-MrieSupplyFault -Code "FILE_SIZE_OUT_OF_BOUNDS"
        }
        $buffer = [byte[]]::new($script:MrieSupplyReadBufferBytes)
        while ($true) {
            Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "FILE_HASH"
            $read = $stream.Read($buffer, 0, $buffer.Length)
            if ($read -eq 0) { break }
            $null = $algorithm.TransformBlock($buffer, 0, $read, $null, 0)
        }
        $null = $algorithm.TransformFinalBlock([byte[]]::new(0), 0, 0)
        return ([System.BitConverter]::ToString($algorithm.Hash)).Replace("-", "")
    }
    finally {
        $algorithm.Dispose()
        $stream.Dispose()
    }
}

function Read-MrieSupplyBoundedFileBytes {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage ($Stage + "_BEFORE")
    Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $LiteralPath
    $before = [IO.FileInfo]::new($LiteralPath)
    if (
        -not $before.Exists -or $before.Length -lt 0 -or $before.Length -gt $MaximumBytes -or
        $before.Length -gt [int]::MaxValue
    ) { Throw-MrieSupplyFault -Code ("BOUNDED_READ_SIZE_REFUSED_" + $Stage) }
    $bytes = [byte[]]::new([int]$before.Length)
    $stream = [IO.File]::Open($LiteralPath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
        $offset = 0
        while ($offset -lt $bytes.Length) {
            Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage $Stage
            $read = $stream.Read($bytes, $offset, $bytes.Length - $offset)
            Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage $Stage
            if ($read -le 0) { Throw-MrieSupplyFault -Code ("BOUNDED_READ_TRUNCATED_" + $Stage) }
            $offset += $read
        }
        if ($stream.ReadByte() -ne -1) { Throw-MrieSupplyFault -Code ("BOUNDED_READ_GREW_" + $Stage) }
    }
    finally { $stream.Dispose() }
    $after = [IO.FileInfo]::new($LiteralPath)
    if ($after.Length -ne $before.Length -or $after.LastWriteTimeUtc.Ticks -ne $before.LastWriteTimeUtc.Ticks) {
        Throw-MrieSupplyFault -Code ("BOUNDED_READ_IDENTITY_DRIFT_" + $Stage)
    }
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage ($Stage + "_AFTER")
    return ,$bytes
}

function Test-MrieSupplyIntegerType {
    param($Value)
    return (
        $Value -is [byte] -or $Value -is [sbyte] -or
        $Value -is [int16] -or $Value -is [uint16] -or
        $Value -is [int32] -or $Value -is [uint32] -or
        $Value -is [int64]
    )
}

function Test-MrieSupplyExactInteger {
    param($Value)
    if (-not (Test-MrieSupplyIntegerType -Value $Value)) { return $false }
    [int64]$integer = [int64]$Value
    return $integer -ge -9007199254740991 -and $integer -le 9007199254740991
}

function Assert-MrieSupplyExactKeys {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Record,
        [Parameter(Mandatory = $true)][string[]]$Expected,
        [Parameter(Mandatory = $true)][string]$Code
    )
    if ($Record.Count -ne $Expected.Count) { Throw-MrieSupplyFault -Code $Code }
    foreach ($key in $Expected) {
        if (-not $Record.Contains($key)) { Throw-MrieSupplyFault -Code $Code }
    }
    foreach ($key in $Record.Keys) {
        if ($key -isnot [string] -or [string]$key -cnotin $Expected) {
            Throw-MrieSupplyFault -Code $Code
        }
    }
}

function Assert-MrieSupplyExactStringSequence {
    param($Actual, [string[]]$Expected, [string]$Code)
    if ($Actual -isnot [System.Collections.IEnumerable] -or $Actual -is [string]) { Throw-MrieSupplyFault -Code $Code }
    $actualArray = @($Actual)
    if ($actualArray.Count -ne $Expected.Count) { Throw-MrieSupplyFault -Code $Code }
    for ($index = 0; $index -lt $Expected.Count; $index += 1) {
        if ($actualArray[$index] -isnot [string] -or [string]$actualArray[$index] -cne $Expected[$index]) { Throw-MrieSupplyFault -Code $Code }
    }
}

function Assert-MrieSupplyExactBoolean {
    param($Value, [Parameter(Mandatory = $true)][string]$Code)
    if ($Value -isnot [bool]) { Throw-MrieSupplyFault -Code $Code }
}

function ConvertTo-MrieSupplyJsonString {
    param([Parameter(Mandatory = $true)][string]$Value)
    $builder = [System.Text.StringBuilder]::new()
    $null = $builder.Append('"')
    foreach ($character in $Value.ToCharArray()) {
        $code = [int][char]$character
        switch ($code) {
            8 { $null = $builder.Append('\b'); continue }
            9 { $null = $builder.Append('\t'); continue }
            10 { $null = $builder.Append('\n'); continue }
            12 { $null = $builder.Append('\f'); continue }
            13 { $null = $builder.Append('\r'); continue }
            34 { $null = $builder.Append('\"'); continue }
            92 { $null = $builder.Append('\\'); continue }
        }
        if ($code -lt 32 -or $code -gt 126) {
            $null = $builder.Append('\u')
            $null = $builder.Append($code.ToString("x4", [Globalization.CultureInfo]::InvariantCulture))
        }
        else {
            $null = $builder.Append($character)
        }
    }
    $null = $builder.Append('"')
    return $builder.ToString()
}

function Add-MrieSupplyCanonicalJsonValue {
    param(
        [Parameter(Mandatory = $true)][System.Text.StringBuilder]$Builder,
        [Parameter(Mandatory = $false)]$Value,
        [Parameter(Mandatory = $true)][int]$Depth
    )
    if ($Depth -gt 32) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_DEPTH_LIMIT" }
    if ($null -eq $Value) { $null = $Builder.Append("null"); return }
    if ($Value -is [bool]) {
        $null = $Builder.Append($(if ([bool]$Value) { "true" } else { "false" }))
        return
    }
    if (Test-MrieSupplyExactInteger -Value $Value) {
        $null = $Builder.Append(([int64]$Value).ToString([Globalization.CultureInfo]::InvariantCulture))
        return
    }
    if ($Value -is [string]) {
        $null = $Builder.Append((ConvertTo-MrieSupplyJsonString -Value ([string]$Value)))
        return
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $keyList = [Collections.Generic.List[string]]::new()
        foreach ($candidateKey in $Value.Keys) {
            if ($candidateKey -isnot [string]) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_KEY_TYPE_REFUSED" }
            $keyList.Add([string]$candidateKey)
        }
        [string[]]$keys = $keyList.ToArray()
        [Array]::Sort($keys, [StringComparer]::Ordinal)
        $null = $Builder.Append('{')
        $first = $true
        foreach ($key in $keys) {
            if (-not $first) { $null = $Builder.Append(',') }
            $first = $false
            $null = $Builder.Append((ConvertTo-MrieSupplyJsonString -Value $key))
            $null = $Builder.Append(':')
            Add-MrieSupplyCanonicalJsonValue -Builder $Builder -Value $Value[$key] -Depth ($Depth + 1)
        }
        $null = $Builder.Append('}')
        return
    }
    if ($Value -is [System.Collections.IEnumerable] -and $Value -isnot [byte[]]) {
        $null = $Builder.Append('[')
        $first = $true
        foreach ($item in $Value) {
            if (-not $first) { $null = $Builder.Append(',') }
            $first = $false
            Add-MrieSupplyCanonicalJsonValue -Builder $Builder -Value $item -Depth ($Depth + 1)
        }
        $null = $Builder.Append(']')
        return
    }
    Throw-MrieSupplyFault -Code "CANONICAL_JSON_TYPE_REFUSED"
}

function ConvertTo-MrieSupplyCanonicalJsonBytes {
    param(
        [Parameter(Mandatory = $true)]$Value,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    $builder = [System.Text.StringBuilder]::new()
    Add-MrieSupplyCanonicalJsonValue -Builder $builder -Value $Value -Depth 0
    $null = $builder.Append("`n")
    $bytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes($builder.ToString())
    if ($bytes.Length -gt $MaximumBytes) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_SIZE_LIMIT" }
    return ,$bytes
}

function Assert-MrieSupplySha256Text {
    param([Parameter(Mandatory = $true)]$Value, [Parameter(Mandatory = $true)][string]$Code)
    if ($Value -isnot [string] -or [string]$Value -cnotmatch '^[0-9A-F]{64}$') {
        Throw-MrieSupplyFault -Code $Code
    }
}

function Assert-MrieSupplyActionId {
    param([Parameter(Mandatory = $true)]$Value)
    if (
        $Value -isnot [string] -or
        # Forty characters is the public maximum.  It leaves a proved path
        # budget for the deepest fixed action artifact under the 240-character
        # absolute-path ceiling; archive member destinations are separately
        # preflighted in full before extraction creates any path.
        [string]$Value -cnotmatch '^[A-Z0-9][A-Z0-9_-]{7,39}$'
    ) { Throw-MrieSupplyFault -Code "ACTION_ID_INVALID" }
}

function Get-MrieSupplyFullPath {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    if (
        $LiteralPath.Length -eq 0 -or $LiteralPath.IndexOf([char]0) -ge 0 -or
        $LiteralPath.Length -gt $script:MrieSupplyMaximumPathCharacters -or
        -not [IO.Path]::IsPathRooted($LiteralPath) -or
        $LiteralPath -cnotmatch '^[A-Za-z]:\\' -or
        $LiteralPath.Substring(2).IndexOf(':') -ge 0 -or
        $LiteralPath.StartsWith('\\', [StringComparison]::Ordinal) -or
        $LiteralPath.IndexOf('*') -ge 0 -or $LiteralPath.IndexOf('?') -ge 0
    ) { Throw-MrieSupplyFault -Code "PATH_TEXT_REFUSED" }
    try { return [System.IO.Path]::GetFullPath($LiteralPath) }
    catch { Throw-MrieSupplyFault -Code "PATH_CANONICALIZATION_FAILED" }
}

function Test-MrieSupplyDescendant {
    param(
        [Parameter(Mandatory = $true)][string]$Root,
        [Parameter(Mandatory = $true)][string]$Candidate
    )
    $rootFull = (Get-MrieSupplyFullPath -LiteralPath $Root).TrimEnd('\') + '\'
    $candidateFull = Get-MrieSupplyFullPath -LiteralPath $Candidate
    return $candidateFull.StartsWith($rootFull, [StringComparison]::OrdinalIgnoreCase)
}

function Assert-MrieSupplyNoReparseChain {
    param(
        [Parameter(Mandatory = $true)][string]$Root,
        [Parameter(Mandatory = $true)][string]$Candidate,
        [Parameter(Mandatory = $true)][bool]$LeafMayBeAbsent
    )
    $rootFull = Get-MrieSupplyFullPath -LiteralPath $Root
    $candidateFull = Get-MrieSupplyFullPath -LiteralPath $Candidate
    if (-not [IO.Directory]::Exists($rootFull)) { Throw-MrieSupplyFault -Code "PATH_ROOT_DIRECTORY_ABSENT" }
    $rootAttributes = [IO.File]::GetAttributes($rootFull)
    if (
        ($rootAttributes -band [IO.FileAttributes]::Directory) -eq 0 -or
        ($rootAttributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
    ) { Throw-MrieSupplyFault -Code "PATH_ROOT_NOT_DIRECT_NON_REPARSE_DIRECTORY" }
    if (
        -not [string]::Equals($candidateFull, $rootFull, [StringComparison]::OrdinalIgnoreCase) -and
        -not (Test-MrieSupplyDescendant -Root $rootFull -Candidate $candidateFull)
    ) { Throw-MrieSupplyFault -Code "PATH_OUTSIDE_PROJECT_ROOT" }
    $relative = $candidateFull.Substring($rootFull.Length).TrimStart('\')
    $current = $rootFull
    $parts = @()
    if ($relative.Length -gt 0) { $parts = @($relative.Split('\')) }
    for ($index = 0; $index -lt $parts.Count; $index += 1) {
        $current = [IO.Path]::Combine($current, $parts[$index])
        $exists = [IO.Directory]::Exists($current) -or [IO.File]::Exists($current)
        if (-not $exists) {
            if ($LeafMayBeAbsent) { break }
            Throw-MrieSupplyFault -Code "PATH_COMPONENT_ABSENT"
        }
        $attributes = [IO.File]::GetAttributes($current)
        if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            Throw-MrieSupplyFault -Code "REPARSE_PATH_REFUSED"
        }
    }
}

function Assert-MrieSupplyDirectRegularSingleLink {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    if (-not [IO.File]::Exists($LiteralPath)) { Throw-MrieSupplyFault -Code "DIRECT_REGULAR_FILE_ABSENT" }
    $attributes = [IO.File]::GetAttributes($LiteralPath)
    $refusedAttributes = [IO.FileAttributes]::Directory -bor
        [IO.FileAttributes]::ReparsePoint -bor
        [IO.FileAttributes]::SparseFile -bor
        [IO.FileAttributes]::Device
    if (($attributes -band $refusedAttributes) -ne 0) {
        Throw-MrieSupplyFault -Code "DIRECT_REGULAR_FILE_ATTRIBUTE_REFUSED"
    }
    # Windows PowerShell's FileSystem provider exposes LinkType without a
    # native bridge.  Rule 94 requires refusal when this assurance is absent,
    # and refusal for HardLink or any other non-empty link classification.
    $item = Get-Item -LiteralPath $LiteralPath -Force -ErrorAction Stop
    $linkTypeProperty = $item.PSObject.Properties['LinkType']
    if ($null -eq $linkTypeProperty) { Throw-MrieSupplyFault -Code "SINGLE_LINK_ASSURANCE_UNAVAILABLE" }
    if (-not [string]::IsNullOrEmpty([string]$linkTypeProperty.Value)) {
        Throw-MrieSupplyFault -Code "NON_SINGLE_LINK_FILE_REFUSED"
    }
}

function Get-MrieSupplyDirectoryIdentitySha256 {
    param([Parameter(Mandatory = $true)][string]$NormalizedRelativePath)
    $bytes = [Text.UTF8Encoding]::new($false, $true).GetBytes("DIRECTORY_PATH_V1`n" + $NormalizedRelativePath + "`n")
    return Get-MrieSupplySha256 -Bytes $bytes
}

function New-MrieSupplyDirectory {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$LiteralPath
    )
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate ([IO.Path]::GetDirectoryName($LiteralPath)) -LeafMayBeAbsent $false
    if ([IO.Directory]::Exists($LiteralPath) -or [IO.File]::Exists($LiteralPath)) {
        Throw-MrieSupplyFault -Code "CREATE_ONCE_DIRECTORY_COLLISION"
    }
    $null = [IO.Directory]::CreateDirectory($LiteralPath)
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $LiteralPath -LeafMayBeAbsent $false
}

function Write-MrieSupplyCreateOnceFile {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    if ($Bytes.Length -gt $MaximumBytes) { Throw-MrieSupplyFault -Code "CREATE_ONCE_FILE_SIZE_LIMIT" }
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate ([IO.Path]::GetDirectoryName($LiteralPath)) -LeafMayBeAbsent $false
    $stream = [IO.File]::Open($LiteralPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    try {
        $stream.Write($Bytes, 0, $Bytes.Length)
        $stream.Flush($true)
    }
    finally { $stream.Dispose() }
    $readbackInfo = [IO.FileInfo]::new($LiteralPath)
    if (-not $readbackInfo.Exists -or $readbackInfo.Length -ne $Bytes.Length -or $readbackInfo.Length -gt $MaximumBytes) {
        Throw-MrieSupplyFault -Code "CREATE_ONCE_FILE_READBACK_PRE_SIZE_MISMATCH"
    }
    $readback = Read-MrieSupplyBoundedFileBytes -LiteralPath $LiteralPath -MaximumBytes $MaximumBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage "CREATE_ONCE_FILE_FINAL_READBACK"
    if ($readback.Length -ne $Bytes.Length -or (Get-MrieSupplySha256 -Bytes $readback) -cne (Get-MrieSupplySha256 -Bytes $Bytes)) {
        Throw-MrieSupplyFault -Code "CREATE_ONCE_FILE_READBACK_MISMATCH"
    }
}

function Get-MrieSupplyFileRecord {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [Parameter(Mandatory = $true)][string]$LinkAssurance
    )
    if (-not [IO.File]::Exists($LiteralPath)) { Throw-MrieSupplyFault -Code "MEASURED_FILE_ABSENT" }
    Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $LiteralPath
    $attributes = [IO.File]::GetAttributes($LiteralPath)
    if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { Throw-MrieSupplyFault -Code "MEASURED_FILE_REPARSE" }
    $info = [IO.FileInfo]::new($LiteralPath)
    if ($info.Length -gt $MaximumBytes) { Throw-MrieSupplyFault -Code "MEASURED_FILE_SIZE_LIMIT" }
    return [ordered]@{
        byte_count = [int64]$info.Length
        direct_file_id = "NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING"
        last_write_utc_ticks = [int64]$info.LastWriteTimeUtc.Ticks
        link_count_assurance = "DIRECT_REGULAR_SINGLE_LINK_PROVIDER_PROVED__" + $LinkAssurance
        path = [string]$info.FullName
        reparse = $false
        sha256 = Get-MrieSupplyFileSha256 -LiteralPath $info.FullName -MaximumBytes $MaximumBytes -DeadlineUtcTicks $DeadlineUtcTicks
    }
}

function Get-MrieSupplyReducedAssurance {
    return [ordered]@{
        bootstrap_host_identity = "UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION"
        bootstrap_host_startup_closure = "UNATTESTED_TRUSTED_HOST_ASSUMPTION"
        bootstrap_launch_transport = "UNATTESTED"
        child_process_absence = "NOT_INDEPENDENTLY_PROVED"
        child_process_creation = "PROHIBITED"
        clean_environment_proof = $false
        execution_policy_scope = "PROCESS_ONLY"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        filesystem_containment = "NOT_PROVIDED"
        hermeticity = $false
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        network_egress_protection = $false
        os_loader_closure = "UNATTESTED_TRUSTED_HOST_ASSUMPTION"
        outer_bootstrap_process_containment = "NOT_PROVIDED"
        outside_root_loader_contact_extent = "NOT_INDEPENDENTLY_PROVED"
        persistent_execution_policy_mutation = $false
        process_tree_proof = "NOT_INDEPENDENTLY_PROVIDED"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        script_trust_basis = "EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY"
        synchronous_operation_preemption = $false
    }
}

function Get-MrieSupplyUInt16 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes, [Parameter(Mandatory = $true)][int]$Offset)
    if ($Offset -lt 0 -or $Offset + 2 -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "ZIP_TRUNCATED_UINT16" }
    return [BitConverter]::ToUInt16($Bytes, $Offset)
}

function Get-MrieSupplyUInt32 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes, [Parameter(Mandatory = $true)][int]$Offset)
    if ($Offset -lt 0 -or $Offset + 4 -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "ZIP_TRUNCATED_UINT32" }
    return [BitConverter]::ToUInt32($Bytes, $Offset)
}

function Get-MrieSupplyByteSlice {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][int]$Offset,
        [Parameter(Mandatory = $true)][int]$Count
    )
    if ($Offset -lt 0 -or $Count -lt 0 -or $Offset + $Count -gt $Bytes.Length) {
        Throw-MrieSupplyFault -Code "BYTE_SLICE_OUT_OF_RANGE"
    }
    $result = [byte[]]::new($Count)
    if ($Count -gt 0) { [Array]::Copy($Bytes, $Offset, $result, 0, $Count) }
    return ,$result
}

function Assert-MrieSupplyZipExtraFields {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    if ($Bytes.Length -eq 0) { return }
    $offset = 0
    while ($offset -lt $Bytes.Length) {
        if ($offset + 4 -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "ZIP_EXTRA_FIELD_TRUNCATED" }
        $identifier = Get-MrieSupplyUInt16 -Bytes $Bytes -Offset $offset
        $size = Get-MrieSupplyUInt16 -Bytes $Bytes -Offset ($offset + 2)
        $offset += 4
        if ($offset + $size -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "ZIP_EXTRA_FIELD_SIZE_INVALID" }
        if ($identifier -eq 1) { Throw-MrieSupplyFault -Code "ZIP64_EXTRA_FIELD_REFUSED" }
        if ($identifier -eq 0x9901) { Throw-MrieSupplyFault -Code "ZIP_ENCRYPTION_EXTRA_FIELD_REFUSED" }
        Throw-MrieSupplyFault -Code "ZIP_UNKNOWN_OR_UNREVIEWED_EXTRA_FIELD_REFUSED"
    }
    if ($offset -ne $Bytes.Length) { Throw-MrieSupplyFault -Code "ZIP_EXTRA_FIELD_RECONCILIATION_FAILED" }
}

function ConvertFrom-MrieSupplyZipName {
    param([Parameter(Mandatory = $true)][byte[]]$NameBytes)
    if ($NameBytes.Length -eq 0 -or $NameBytes.Length -gt $script:MrieSupplyMaximumPathCharacters) {
        Throw-MrieSupplyFault -Code "ZIP_MEMBER_NAME_LENGTH_REFUSED"
    }
    foreach ($value in $NameBytes) {
        if ($value -lt 32 -or $value -gt 126) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_NAME_NON_ASCII_REFUSED" }
    }
    $name = [Text.Encoding]::ASCII.GetString($NameBytes)
    if (
        $name.IndexOf('\') -ge 0 -or $name.IndexOf(':') -ge 0 -or
        $name.IndexOfAny([char[]]@('<','>','"','|','*','?')) -ge 0 -or
        $name.StartsWith('/', [StringComparison]::Ordinal) -or
        $name.IndexOf([char]0) -ge 0 -or
        $name -cne $name.Normalize([Text.NormalizationForm]::FormC)
    ) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_NAME_CANONICALIZATION_REFUSED" }
    $isDirectory = $name.EndsWith('/', [StringComparison]::Ordinal)
    $body = $(if ($isDirectory) { $name.Substring(0, $name.Length - 1) } else { $name })
    if ($body.Length -eq 0) { Throw-MrieSupplyFault -Code "ZIP_ROOT_ENTRY_REFUSED" }
    $segments = @($body.Split('/'))
    foreach ($segment in $segments) {
        if (
            $segment.Length -eq 0 -or $segment -ceq '.' -or $segment -ceq '..' -or
            $segment.EndsWith('.', [StringComparison]::Ordinal) -or
            $segment.EndsWith(' ', [StringComparison]::Ordinal)
        ) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_SEGMENT_REFUSED" }
        $stem = $segment.Split('.')[0].ToUpperInvariant()
        if (
            $stem -cin @(
                'CON','PRN','AUX','NUL','CLOCK$','CONIN$','CONOUT$',
                'COM1','COM2','COM3','COM4','COM5','COM6','COM7','COM8','COM9',
                'LPT1','LPT2','LPT3','LPT4','LPT5','LPT6','LPT7','LPT8','LPT9'
            )
        ) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_DEVICE_NAME_REFUSED" }
    }
    return [ordered]@{ is_directory = [bool]$isDirectory; normalized_path = $name }
}

function Assert-MrieSupplyZipNamespaceTopology {
    param([Parameter(Mandatory = $true)][object[]]$Entries)
    $kindByLogicalPath = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($entry in $Entries) {
        $logicalPath = ([string]$entry.normalized_path).TrimEnd('/')
        $kind = $(if ([bool]$entry.is_directory) { 'DIRECTORY' } else { 'FILE' })
        if ($kindByLogicalPath.ContainsKey($logicalPath)) {
            Throw-MrieSupplyFault -Code "ZIP_FILE_DIRECTORY_LOGICAL_PATH_COLLISION_REFUSED"
        }
        $kindByLogicalPath.Add($logicalPath, $kind)
    }
    foreach ($entry in $Entries) {
        $logicalPath = ([string]$entry.normalized_path).TrimEnd('/')
        $segments = @($logicalPath.Split('/'))
        $ancestor = ''
        for ($index = 0; $index -lt $segments.Count - 1; $index += 1) {
            $ancestor = $(if ($ancestor.Length -eq 0) { $segments[$index] } else { $ancestor + '/' + $segments[$index] })
            if ($kindByLogicalPath.ContainsKey($ancestor) -and $kindByLogicalPath[$ancestor] -ceq 'FILE') {
                Throw-MrieSupplyFault -Code "ZIP_FILE_USED_AS_ANCESTOR_REFUSED"
            }
        }
    }
}

function Assert-MrieSupplyDosTimestamp {
    param([Parameter(Mandatory = $true)][uint16]$DosDate, [Parameter(Mandatory = $true)][uint16]$DosTime)
    $second = [int]($DosTime -band 0x1F) * 2
    $minute = [int](($DosTime -shr 5) -band 0x3F)
    $hour = [int](($DosTime -shr 11) -band 0x1F)
    $day = [int]($DosDate -band 0x1F)
    $month = [int](($DosDate -shr 5) -band 0x0F)
    $year = 1980 + [int](($DosDate -shr 9) -band 0x7F)
    if ($second -gt 58 -or $minute -gt 59 -or $hour -gt 23 -or $day -lt 1 -or $month -lt 1 -or $month -gt 12) {
        Throw-MrieSupplyFault -Code "ZIP_DOS_TIMESTAMP_FIELD_REFUSED"
    }
    try { $null = [DateTime]::new($year, $month, $day, $hour, $minute, $second, [DateTimeKind]::Unspecified) }
    catch { Throw-MrieSupplyFault -Code "ZIP_DOS_TIMESTAMP_CALENDAR_REFUSED" }
}

function Test-MrieSupplyForbiddenRuntimeMember {
    param([Parameter(Mandatory = $true)][string]$RelativePath, [Parameter(Mandatory = $true)][bool]$Nested)
    $lower = $RelativePath.ToLowerInvariant().TrimEnd('/')
    $leaf = [IO.Path]::GetFileName($lower.Replace('/', '\'))
    if (-not $Nested -and $lower -ceq 'python312._pth') { return $false }
    if (
        $lower.EndsWith('.pth', [StringComparison]::Ordinal) -or
        $lower.EndsWith('._pth', [StringComparison]::Ordinal) -or
        $leaf -ceq 'sitecustomize.py' -or $leaf -ceq 'usercustomize.py'
    ) {
        return $true
    }
    $segments = @($lower.Split('/'))
    foreach ($segment in $segments) {
        if ($segment -cin @('site-packages','ensurepip','pip','setuptools','wheel')) { return $true }
        if (
            $segment -cmatch '^(?:pip|ensurepip|setuptools|wheel)(?:$|[0-9._-])' -or
            $segment -cmatch '^(?:easy_install|pkg_resources|_distutils_hack)(?:$|[0-9._-])' -or
            # distlib and virtualenv are intentionally classified as package
            # installer/resolver/loader components; generic stdlib venv,
            # activate, and pyvenv names remain permitted near-misses.
            $segment -cmatch '^(?:distlib|virtualenv)(?:$|[0-9._-])'
        ) { return $true }
    }
    return $false
}

function Read-MrieSupplyZip32Catalog {
    param(
        [Parameter(Mandatory = $true)][byte[]]$ArchiveBytes,
        [Parameter(Mandatory = $true)][bool]$RequireRuntimeLayout,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_CATALOG_START"
    if ($ArchiveBytes.Length -lt 22 -or $ArchiveBytes.Length -gt $script:MrieSupplyMaximumArchiveBytes) {
        Throw-MrieSupplyFault -Code "ZIP_ARCHIVE_SIZE_REFUSED"
    }
    $eocdOffset = $ArchiveBytes.Length - 22
    if ((Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset $eocdOffset) -ne [uint32]0x06054B50) {
        Throw-MrieSupplyFault -Code "ZIP_EOCD_NOT_EXACT_FINAL_RECORD"
    }
    $disk = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($eocdOffset + 4)
    $centralDisk = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($eocdOffset + 6)
    $diskEntries = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($eocdOffset + 8)
    $totalEntries = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($eocdOffset + 10)
    $centralSize = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($eocdOffset + 12)
    $centralOffset = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($eocdOffset + 16)
    $commentLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($eocdOffset + 20)
    if (
        $disk -ne 0 -or $centralDisk -ne 0 -or $diskEntries -ne $totalEntries -or
        $commentLength -ne 0 -or $totalEntries -eq 0 -or
        $totalEntries -eq 0xFFFF -or $centralSize -eq [uint32]0xFFFFFFFF -or
        $centralOffset -eq [uint32]0xFFFFFFFF
    ) { Throw-MrieSupplyFault -Code "ZIP_EOCD_FIELDS_REFUSED" }
    if ([int64]$centralOffset + [int64]$centralSize -ne $eocdOffset) {
        Throw-MrieSupplyFault -Code "ZIP_CENTRAL_DIRECTORY_BOUNDARY_MISMATCH"
    }
    $entries = [Collections.Generic.List[object]]::new()
    $caseNames = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $ordinalNames = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $cursor = [int]$centralOffset
    [int64]$fileCount = 0
    [int64]$directoryCount = 0
    [int64]$expandedBytes = 0
    for ($index = 0; $index -lt $totalEntries; $index += 1) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_CENTRAL_DIRECTORY"
        if ($cursor + 46 -gt $eocdOffset -or (Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset $cursor) -ne [uint32]0x02014B50) {
            Throw-MrieSupplyFault -Code "ZIP_CENTRAL_HEADER_INVALID"
        }
        $versionMade = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 4)
        $versionNeeded = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 6)
        $flags = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 8)
        $method = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 10)
        $dosTime = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 12)
        $dosDate = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 14)
        $crc32 = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($cursor + 16)
        $compressedSize = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($cursor + 20)
        $uncompressedSize = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($cursor + 24)
        $nameLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 28)
        $extraLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 30)
        $entryCommentLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 32)
        $diskStart = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 34)
        $internalAttributes = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($cursor + 36)
        $externalAttributes = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($cursor + 38)
        $localOffset = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($cursor + 42)
        Assert-MrieSupplyDosTimestamp -DosDate $dosDate -DosTime $dosTime
        $variableLength = [int]$nameLength + [int]$extraLength + [int]$entryCommentLength
        if ($cursor + 46 + $variableLength -gt $eocdOffset) { Throw-MrieSupplyFault -Code "ZIP_CENTRAL_VARIABLE_FIELDS_TRUNCATED" }
        if (
            $versionNeeded -gt 20 -or ($flags -band 0xF7FF) -ne 0 -or
            $method -ne 0 -or $entryCommentLength -ne 0 -or $diskStart -ne 0 -or
            $compressedSize -eq [uint32]0xFFFFFFFF -or $uncompressedSize -eq [uint32]0xFFFFFFFF -or
            $localOffset -eq [uint32]0xFFFFFFFF
        ) { Throw-MrieSupplyFault -Code "ZIP_CENTRAL_FEATURE_REFUSED" }
        $nameBytes = Get-MrieSupplyByteSlice -Bytes $ArchiveBytes -Offset ($cursor + 46) -Count $nameLength
        $extraBytes = Get-MrieSupplyByteSlice -Bytes $ArchiveBytes -Offset ($cursor + 46 + $nameLength) -Count $extraLength
        Assert-MrieSupplyZipExtraFields -Bytes $extraBytes
        $nameRecord = ConvertFrom-MrieSupplyZipName -NameBytes $nameBytes
        $name = [string]$nameRecord.normalized_path
        if (-not $caseNames.Add($name) -or -not $ordinalNames.Add($name)) {
            Throw-MrieSupplyFault -Code "ZIP_MEMBER_DUPLICATE_OR_CASE_COLLISION"
        }
        $unixMode = ([uint32]$externalAttributes -shr 16) -band 0xF000
        $windowsAttributes = [uint32]$externalAttributes -band [uint32]0xFFFF
        if ($unixMode -notin @([uint32]0, [uint32]0x4000, [uint32]0x8000)) { Throw-MrieSupplyFault -Code "ZIP_SPECIAL_LINK_SOCKET_FIFO_DEVICE_MEMBER_REFUSED" }
        [uint32]$disallowedWindowsAttributes = [uint32]([IO.FileAttributes]::ReparsePoint -bor [IO.FileAttributes]::SparseFile -bor [IO.FileAttributes]::Device)
        if (($windowsAttributes -band $disallowedWindowsAttributes) -ne 0) { Throw-MrieSupplyFault -Code "ZIP_REPARSE_SPARSE_DEVICE_SPECIAL_ATTRIBUTE_REFUSED" }
        if ([bool]$nameRecord.is_directory) {
            if ($unixMode -eq [uint32]0x8000) { Throw-MrieSupplyFault -Code "ZIP_DIRECTORY_METADATA_TYPE_MISMATCH" }
            if ($compressedSize -ne 0 -or $uncompressedSize -ne 0 -or $method -ne 0 -or $crc32 -ne 0) {
                Throw-MrieSupplyFault -Code "ZIP_DIRECTORY_PAYLOAD_REFUSED"
            }
            $directoryCount += 1
        }
        else {
            if ($unixMode -eq [uint32]0x4000 -or ($windowsAttributes -band [uint32]0x10) -ne 0) { Throw-MrieSupplyFault -Code "ZIP_FILE_METADATA_TYPE_MISMATCH" }
            $fileCount += 1
            $expandedBytes += [int64]$uncompressedSize
            if (
                $uncompressedSize -gt 0 -and $compressedSize -eq 0 -or
                $compressedSize -gt 0 -and [int64]$uncompressedSize -gt ([int64]$compressedSize * $script:MrieSupplyMaximumCompressionRatio)
            ) { Throw-MrieSupplyFault -Code "ZIP_COMPRESSION_RATIO_REFUSED" }
        }
        if (
            $fileCount -gt $script:MrieSupplyMaximumRegularFiles -or
            $directoryCount -gt $script:MrieSupplyMaximumDirectories -or
            $expandedBytes -gt $script:MrieSupplyMaximumExpandedBytes
        ) { Throw-MrieSupplyFault -Code "ZIP_AGGREGATE_LIMIT_REFUSED" }
        $entries.Add([ordered]@{
            compressed_size = [int64]$compressedSize
            compression_method = [int]$method
            crc32 = ([uint32]$crc32).ToString("X8", [Globalization.CultureInfo]::InvariantCulture)
            data_offset = [int64]-1
            dos_date = [int]$dosDate
            dos_time = [int]$dosTime
            external_attributes = ([uint32]$externalAttributes).ToString("X8", [Globalization.CultureInfo]::InvariantCulture)
            flags = [int]$flags
            internal_attributes = [int]$internalAttributes
            is_directory = [bool]$nameRecord.is_directory
            local_header_offset = [int64]$localOffset
            normalized_path = $name
            uncompressed_size = [int64]$uncompressedSize
            uncompressed_sha256 = $null
            version_made_by = [int]$versionMade
            version_needed = [int]$versionNeeded
            central_extra_sha256 = Get-MrieSupplySha256 -Bytes $extraBytes
            name_bytes_sha256 = Get-MrieSupplySha256 -Bytes $nameBytes
        })
        $cursor += 46 + $variableLength
    }
    if ($cursor -ne $eocdOffset) { Throw-MrieSupplyFault -Code "ZIP_CENTRAL_DIRECTORY_SIZE_MISMATCH" }

    $byOffset = [Collections.Generic.Dictionary[int64,object]]::new()
    $offsetKeys = [Collections.Generic.List[int64]]::new()
    foreach ($candidateEntry in $entries) {
        [int64]$candidateOffset = [int64]$candidateEntry.local_header_offset
        if ($byOffset.ContainsKey($candidateOffset)) { Throw-MrieSupplyFault -Code "ZIP_DUPLICATE_LOCAL_HEADER_OFFSET" }
        $byOffset.Add($candidateOffset, $candidateEntry)
        $offsetKeys.Add($candidateOffset)
    }
    [int64[]]$sortedOffsets = $offsetKeys.ToArray()
    [Array]::Sort($sortedOffsets)
    $orderedByOffset = [Collections.Generic.List[object]]::new()
    foreach ($sortedOffset in $sortedOffsets) { $orderedByOffset.Add($byOffset[[int64]$sortedOffset]) }
    [int64]$localCursor = 0
    foreach ($entry in $orderedByOffset) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_LOCAL_HEADERS"
        if ([int64]$entry.local_header_offset -ne $localCursor) { Throw-MrieSupplyFault -Code "ZIP_LOCAL_LAYOUT_GAP_OR_OVERLAP" }
        $offset = [int]$entry.local_header_offset
        if ($offset + 30 -gt $centralOffset -or (Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset $offset) -ne [uint32]0x04034B50) {
            Throw-MrieSupplyFault -Code "ZIP_LOCAL_HEADER_INVALID"
        }
        $localVersion = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 4)
        $localFlags = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 6)
        $localMethod = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 8)
        $localDosTime = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 10)
        $localDosDate = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 12)
        Assert-MrieSupplyDosTimestamp -DosDate $localDosDate -DosTime $localDosTime
        $localCrc = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($offset + 14)
        $localCompressed = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($offset + 18)
        $localUncompressed = Get-MrieSupplyUInt32 -Bytes $ArchiveBytes -Offset ($offset + 22)
        $localNameLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 26)
        $localExtraLength = Get-MrieSupplyUInt16 -Bytes $ArchiveBytes -Offset ($offset + 28)
        $localName = Get-MrieSupplyByteSlice -Bytes $ArchiveBytes -Offset ($offset + 30) -Count $localNameLength
        $localExtra = Get-MrieSupplyByteSlice -Bytes $ArchiveBytes -Offset ($offset + 30 + $localNameLength) -Count $localExtraLength
        Assert-MrieSupplyZipExtraFields -Bytes $localExtra
        if (
            $localVersion -ne $entry.version_needed -or $localFlags -ne $entry.flags -or
            $localMethod -ne $entry.compression_method -or
            $localDosTime -ne $entry.dos_time -or $localDosDate -ne $entry.dos_date -or
            ([uint32]$localCrc).ToString("X8") -cne $entry.crc32 -or
            [int64]$localCompressed -ne $entry.compressed_size -or
            [int64]$localUncompressed -ne $entry.uncompressed_size -or
            (Get-MrieSupplySha256 -Bytes $localName) -cne $entry.name_bytes_sha256 -or
            (Get-MrieSupplySha256 -Bytes $localExtra) -cne $entry.central_extra_sha256
        ) { Throw-MrieSupplyFault -Code "ZIP_LOCAL_CENTRAL_MISMATCH" }
        $dataOffset = [int64]$offset + 30 + $localNameLength + $localExtraLength
        $dataEnd = $dataOffset + [int64]$entry.compressed_size
        if ($dataEnd -gt $centralOffset) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_DATA_OUT_OF_RANGE" }
        $entry.data_offset = $dataOffset
        $localCursor = $dataEnd
    }
    if ($localCursor -ne $centralOffset) { Throw-MrieSupplyFault -Code "ZIP_LOCAL_REGION_NOT_EXACT" }
    Assert-MrieSupplyZipNamespaceTopology -Entries @($entries.ToArray())

    if ($RequireRuntimeLayout) {
        $required = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        $null = $required.Add('python.exe')
        $null = $required.Add('python312.dll')
        $null = $required.Add('python312.zip')
        $null = $required.Add('python312._pth')
        foreach ($entry in $entries) {
            if (-not $entry.is_directory) {
                if (Test-MrieSupplyForbiddenRuntimeMember -RelativePath $entry.normalized_path -Nested $false) {
                    Throw-MrieSupplyFault -Code "ZIP_FORBIDDEN_RUNTIME_MEMBER"
                }
                $null = $required.Remove([string]$entry.normalized_path)
            }
        }
        if ($required.Count -ne 0) { Throw-MrieSupplyFault -Code "ZIP_REQUIRED_RUNTIME_MEMBER_MISSING" }
    }
    else {
        foreach ($entry in $entries) {
            if (-not $entry.is_directory -and (Test-MrieSupplyForbiddenRuntimeMember -RelativePath $entry.normalized_path -Nested $true)) {
                Throw-MrieSupplyFault -Code "NESTED_ZIP_FORBIDDEN_STARTUP_MEMBER"
            }
        }
    }

    $allDirectories = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $explicitDirectories = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($entry in $entries) {
        $memberPath = ([string]$entry.normalized_path).TrimEnd('/')
        if ([bool]$entry.is_directory) { $null = $explicitDirectories.Add($memberPath + '/'); $null = $allDirectories.Add($memberPath + '/') }
        $segments = @($memberPath.Split('/'))
        $prefix = ''
        for ($segmentIndex = 0; $segmentIndex -lt $segments.Count - 1; $segmentIndex += 1) {
            $prefix = $(if ($prefix.Length -eq 0) { $segments[$segmentIndex] } else { $prefix + '/' + $segments[$segmentIndex] })
            $null = $allDirectories.Add($prefix + '/')
        }
    }
    if ($allDirectories.Count -gt $script:MrieSupplyMaximumDirectories) { Throw-MrieSupplyFault -Code "ZIP_IMPLICIT_PARENT_DIRECTORY_LIMIT_REFUSED" }
    $implicitDirectories = [Collections.Generic.List[string]]::new()
    foreach ($directoryPath in $allDirectories) {
        if (-not $explicitDirectories.Contains($directoryPath)) { $implicitDirectories.Add($directoryPath) }
    }
    [string[]]$implicitDirectoryArray = $implicitDirectories.ToArray()
    [Array]::Sort($implicitDirectoryArray, [StringComparer]::Ordinal)
    if ($RequireRuntimeLayout -and $implicitDirectoryArray.Count -ne 0) {
        Throw-MrieSupplyFault -Code "OUTER_RUNTIME_IMPLICIT_PARENT_SYNTHESIS_REFUSED"
    }
    foreach ($entry in $entries) {
        if ([bool]$entry.is_directory) {
            $entry.uncompressed_sha256 = Get-MrieSupplyDirectoryIdentitySha256 -NormalizedRelativePath ([string]$entry.normalized_path)
        }
    }

    return [ordered]@{
        archive_byte_count = [int64]$ArchiveBytes.Length
        archive_sha256 = Get-MrieSupplySha256 -Bytes $ArchiveBytes
        central_directory_offset = [int64]$centralOffset
        central_directory_size = [int64]$centralSize
        directory_count = [int64]$allDirectories.Count
        entries = @($entries.ToArray())
        expanded_byte_count = [int64]$expandedBytes
        file_count = [int64]$fileCount
        implicit_directories = $implicitDirectoryArray
        package_form = "ORDINARY_SINGLE_VOLUME_UNENCRYPTED_CLASSIC_ZIP32"
    }
}

function Get-MrieSupplyCrc32Table {
    if ($null -ne $script:MrieSupplyCrc32Table) { return ,$script:MrieSupplyCrc32Table }
    $table = [uint32[]]::new(256)
    for ($index = 0; $index -lt 256; $index += 1) {
        [uint32]$value = $index
        for ($bit = 0; $bit -lt 8; $bit += 1) {
            if (($value -band 1) -ne 0) { $value = [uint32](0xEDB88320L -bxor ($value -shr 1)) }
            else { $value = [uint32]($value -shr 1) }
        }
        $table[$index] = $value
    }
    $script:MrieSupplyCrc32Table = $table
    return ,$table
}

function Update-MrieSupplyCrc32 {
    param(
        [Parameter(Mandatory = $true)][uint32]$State,
        [Parameter(Mandatory = $true)][byte[]]$Buffer,
        [Parameter(Mandatory = $true)][int]$Count
    )
    $table = Get-MrieSupplyCrc32Table
    [uint32]$value = $State
    for ($index = 0; $index -lt $Count; $index += 1) {
        $tableIndex = [int](($value -bxor [uint32]$Buffer[$index]) -band 0xFF)
        $value = [uint32]($table[$tableIndex] -bxor ($value -shr 8))
    }
    return $value
}

function Measure-MrieSupplyZipCatalogPayloads {
    param(
        [Parameter(Mandatory = $true)][byte[]]$ArchiveBytes,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    foreach ($entry in $Catalog.entries) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_MEMBER_MEASUREMENT"
        if ([bool]$entry.is_directory) {
            $entry.uncompressed_sha256 = Get-MrieSupplyDirectoryIdentitySha256 -NormalizedRelativePath ([string]$entry.normalized_path)
            continue
        }
        $input = [IO.MemoryStream]::new($ArchiveBytes, [int]$entry.data_offset, [int]$entry.compressed_size, $false, $true)
        $payload = $input
        $sha = [Security.Cryptography.SHA256]::Create()
        [uint32]$crc = [uint32]0xFFFFFFFF
        [int64]$measured = 0
        try {
            $buffer = [byte[]]::new($script:MrieSupplyReadBufferBytes)
            while ($true) {
                Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_MEMBER_MEASUREMENT_STREAM"
                $read = $payload.Read($buffer, 0, $buffer.Length)
                Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_MEMBER_MEASUREMENT_STREAM"
                if ($read -eq 0) { break }
                $measured += $read
                if ($measured -gt [int64]$entry.uncompressed_size) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_MEASUREMENT_SIZE_OVERFLOW" }
                $crc = Update-MrieSupplyCrc32 -State $crc -Buffer $buffer -Count $read
                $null = $sha.TransformBlock($buffer, 0, $read, $null, 0)
            }
            $null = $sha.TransformFinalBlock([byte[]]::new(0), 0, 0)
            $entry.uncompressed_sha256 = ([BitConverter]::ToString($sha.Hash)).Replace("-", "")
        }
        finally {
            if ($payload -ne $input) { $payload.Dispose() }
            $input.Dispose()
            $sha.Dispose()
        }
        $crc = [uint32]($crc -bxor [uint32]0xFFFFFFFF)
        if (
            $measured -ne [int64]$entry.uncompressed_size -or
            $crc.ToString("X8", [Globalization.CultureInfo]::InvariantCulture) -cne [string]$entry.crc32
        ) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_MEASUREMENT_CRC_OR_SIZE_MISMATCH" }
    }
}

function New-MrieSupplyChildDirectories {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$Root,
        [Parameter(Mandatory = $true)][string]$RelativePath
    )
    $parentRelative = [IO.Path]::GetDirectoryName($RelativePath.Replace('/', '\'))
    if ([string]::IsNullOrEmpty($parentRelative)) { return }
    $current = $Root
    foreach ($segment in $parentRelative.Split('\')) {
        $current = [IO.Path]::Combine($current, $segment)
        if (-not [IO.Directory]::Exists($current)) { New-MrieSupplyDirectory -ProjectRoot $ProjectRoot -LiteralPath $current }
        else { Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $current -LeafMayBeAbsent $false }
    }
}

function Assert-MrieSupplyExtractionDestinationsPreflight {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog,
        [Parameter(Mandatory = $true)][string]$DestinationRoot,
        [Parameter(Mandatory = $true)][bool]$OmitPythonPth
    )
    $destinationRootFull = Get-MrieSupplyFullPath -LiteralPath $DestinationRoot
    foreach ($entry in $Catalog.entries) {
        $relative = [string]$entry.normalized_path
        if ($OmitPythonPth -and $relative -ceq 'python312._pth') { continue }
        $candidate = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($destinationRootFull, $relative.Replace('/', '\')))
        if (-not (Test-MrieSupplyDescendant -Root $destinationRootFull -Candidate $candidate)) {
            Throw-MrieSupplyFault -Code "EXTRACTION_PATH_ESCAPED_ROOT"
        }
        $parent = $(if ([bool]$entry.is_directory) { $candidate.TrimEnd('\') } else { [IO.Path]::GetDirectoryName($candidate) })
        while (-not [string]::Equals($parent, $destinationRootFull, [StringComparison]::OrdinalIgnoreCase)) {
            $null = Get-MrieSupplyFullPath -LiteralPath $parent
            $parent = [IO.Path]::GetDirectoryName($parent)
            if ([string]::IsNullOrEmpty($parent)) { Throw-MrieSupplyFault -Code "EXTRACTION_PARENT_PATH_BUDGET_REFUSED" }
        }
    }
}

function Expand-MrieSupplyZipCatalog {
    param(
        [Parameter(Mandatory = $true)][byte[]]$ArchiveBytes,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog,
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$DestinationRoot,
        [Parameter(Mandatory = $true)][bool]$OmitPythonPth,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    # Every final absolute member and parent path is validated before the first
    # extraction write, so an over-budget late member cannot leave a partial tree.
    Assert-MrieSupplyExtractionDestinationsPreflight -Catalog $Catalog -DestinationRoot $DestinationRoot -OmitPythonPth $OmitPythonPth
    New-MrieSupplyDirectory -ProjectRoot $ProjectRoot -LiteralPath $DestinationRoot
    foreach ($entry in $Catalog.entries) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_EXTRACTION"
        $relative = [string]$entry.normalized_path
        if ($OmitPythonPth -and $relative -ceq 'python312._pth') { continue }
        $destination = [IO.Path]::GetFullPath([IO.Path]::Combine($DestinationRoot, $relative.Replace('/', '\')))
        if (-not (Test-MrieSupplyDescendant -Root $DestinationRoot -Candidate $destination)) {
            Throw-MrieSupplyFault -Code "EXTRACTION_PATH_ESCAPED_ROOT"
        }
        if ($entry.is_directory) {
            $directoryPath = $destination.TrimEnd('\')
            if (-not [IO.Directory]::Exists($directoryPath)) { New-MrieSupplyDirectory -ProjectRoot $ProjectRoot -LiteralPath $directoryPath }
            continue
        }
        New-MrieSupplyChildDirectories -ProjectRoot $ProjectRoot -Root $DestinationRoot -RelativePath $relative
        if ([IO.File]::Exists($destination) -or [IO.Directory]::Exists($destination)) {
            Throw-MrieSupplyFault -Code "EXTRACTION_CREATE_ONCE_COLLISION"
        }
        $input = [IO.MemoryStream]::new($ArchiveBytes, [int]$entry.data_offset, [int]$entry.compressed_size, $false, $true)
        $payload = $input
        $output = [IO.File]::Open($destination, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        $sha = [Security.Cryptography.SHA256]::Create()
        [uint32]$crc = [uint32]0xFFFFFFFF
        [int64]$written = 0
        $contentSha256 = $null
        try {
            $buffer = [byte[]]::new($script:MrieSupplyReadBufferBytes)
            while ($true) {
                Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ZIP_MEMBER_STREAM"
                $read = $payload.Read($buffer, 0, $buffer.Length)
                if ($read -eq 0) { break }
                $written += $read
                if ($written -gt [int64]$entry.uncompressed_size) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_EXPANDED_SIZE_OVERFLOW" }
                $crc = Update-MrieSupplyCrc32 -State $crc -Buffer $buffer -Count $read
                $null = $sha.TransformBlock($buffer, 0, $read, $null, 0)
                $output.Write($buffer, 0, $read)
            }
            $null = $sha.TransformFinalBlock([byte[]]::new(0), 0, 0)
            $contentSha256 = ([BitConverter]::ToString($sha.Hash)).Replace("-", "")
            $output.Flush($true)
        }
        finally {
            $output.Dispose()
            if ($payload -ne $input) { $payload.Dispose() }
            $input.Dispose()
            $sha.Dispose()
        }
        $crc = [uint32]($crc -bxor [uint32]0xFFFFFFFF)
        if (
            $written -ne [int64]$entry.uncompressed_size -or
            $crc.ToString("X8", [Globalization.CultureInfo]::InvariantCulture) -cne [string]$entry.crc32
        ) { Throw-MrieSupplyFault -Code "ZIP_MEMBER_CRC_OR_SIZE_MISMATCH" }
        $entry.uncompressed_sha256 = $contentSha256
        Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $destination -LeafMayBeAbsent $false
    }
}

function Get-MrieSupplyBoundedTreeEntries {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$TreeRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [int64]$MaximumRegularFiles = $script:MrieSupplyMaximumRegularFiles,
        [int64]$MaximumDirectories = $script:MrieSupplyMaximumDirectories,
        [string[]]$ExcludedTopLevelNames = @()
    )
    if (
        $MaximumRegularFiles -lt 1 -or $MaximumRegularFiles -gt $script:MrieSupplyMaximumDependencyRegularFiles -or
        $MaximumDirectories -lt 1 -or $MaximumDirectories -gt $script:MrieSupplyMaximumDependencyDirectories
    ) { Throw-MrieSupplyFault -Code "TREE_CALLER_LIMIT_REFUSED" }
    $excluded = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($excludedName in $ExcludedTopLevelNames) {
        if ($excludedName -cnotmatch '^[A-Za-z0-9._-]{1,64}$' -or -not $excluded.Add($excludedName)) {
            Throw-MrieSupplyFault -Code "TREE_EXCLUSION_INVALID"
        }
    }
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $TreeRoot -LeafMayBeAbsent $false
    $rootFull = (Get-MrieSupplyFullPath -LiteralPath $TreeRoot).TrimEnd('\')
    $pending = [Collections.Generic.Stack[string]]::new()
    $pending.Push($rootFull)
    $byRelativePath = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    $relativePaths = [Collections.Generic.List[string]]::new()
    [int64]$fileCount = 0
    [int64]$directoryCount = 0
    [int64]$aggregateBytes = 0
    while ($pending.Count -gt 0) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "TREE_ENUMERATION"
        $directory = $pending.Pop()
        foreach ($path in [IO.Directory]::EnumerateFileSystemEntries($directory)) {
            Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "TREE_ENUMERATION"
            $fullPath = Get-MrieSupplyFullPath -LiteralPath $path
            if (-not (Test-MrieSupplyDescendant -Root $rootFull -Candidate $fullPath)) {
                Throw-MrieSupplyFault -Code "TREE_ENTRY_ESCAPED_ROOT"
            }
            $relative = $fullPath.Substring($rootFull.Length).TrimStart('\').Replace('\', '/')
            if ($relative.Length -eq 0 -or $relative.Length -gt $script:MrieSupplyMaximumPathCharacters) {
                Throw-MrieSupplyFault -Code "TREE_RELATIVE_PATH_LIMIT_REFUSED"
            }
            $topLevelName = $relative.Split('/')[0]
            if ($excluded.Contains($topLevelName)) { continue }
            $attributes = [IO.File]::GetAttributes($fullPath)
            if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                Throw-MrieSupplyFault -Code "TREE_REPARSE_ENTRY_REFUSED"
            }
            $refusedAttributes = [IO.FileAttributes]::SparseFile -bor [IO.FileAttributes]::Device -bor
                [IO.FileAttributes]::Compressed -bor [IO.FileAttributes]::Encrypted
            if (($attributes -band $refusedAttributes) -ne 0) {
                Throw-MrieSupplyFault -Code "TREE_COMPRESSED_ENCRYPTED_SPARSE_DEVICE_OR_SPECIAL_ENTRY_REFUSED"
            }
            $isDirectory = (($attributes -band [IO.FileAttributes]::Directory) -ne 0)
            [int64]$byteCount = 0
            if ($isDirectory) {
                $directoryCount += 1
                if ($directoryCount -gt $MaximumDirectories) {
                    Throw-MrieSupplyFault -Code "TREE_DIRECTORY_LIMIT_REFUSED"
                }
                $pending.Push($fullPath)
            }
            else {
                Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $fullPath
                $streams = @(Get-Item -LiteralPath $fullPath -Stream * -Force -ErrorAction Stop)
                if (
                    $streams.Count -ne 1 -or
                    [string]$streams[0].Stream -cne ':$DATA' -or
                    [int64]$streams[0].Length -ne [int64]([IO.FileInfo]::new($fullPath).Length)
                ) { Throw-MrieSupplyFault -Code "TREE_NONDEFAULT_ALTERNATE_DATA_STREAM_REFUSED" }
                $fileCount += 1
                $info = [IO.FileInfo]::new($fullPath)
                $byteCount = [int64]$info.Length
                $aggregateBytes += $byteCount
                if (
                    $fileCount -gt $MaximumRegularFiles -or
                    $aggregateBytes -gt $script:MrieSupplyMaximumExpandedBytes
                ) { Throw-MrieSupplyFault -Code "TREE_FILE_OR_BYTE_LIMIT_REFUSED" }
            }
            $recordPath = $(if ($isDirectory) { $relative + '/' } else { $relative })
            if ($byRelativePath.ContainsKey($recordPath)) { Throw-MrieSupplyFault -Code "TREE_DUPLICATE_PATH_REFUSED" }
            $record = [ordered]@{
                byte_count = $byteCount
                full_path = $fullPath
                is_directory = $isDirectory
                path = $recordPath
            }
            $byRelativePath.Add($recordPath, $record)
            $relativePaths.Add($recordPath)
        }
    }
    [string[]]$sortedPaths = $relativePaths.ToArray()
    [Array]::Sort($sortedPaths, [StringComparer]::Ordinal)
    $orderedEntries = [Collections.Generic.List[object]]::new()
    foreach ($sortedPath in $sortedPaths) { $orderedEntries.Add($byRelativePath[$sortedPath]) }
    return [ordered]@{
        aggregate_byte_count = $aggregateBytes
        directory_count = $directoryCount
        entries = @($orderedEntries.ToArray())
        file_count = $fileCount
    }
}

function Get-MrieSupplyTreeInventory {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$InventoryRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [int64]$MaximumRegularFiles = $script:MrieSupplyMaximumRegularFiles,
        [int64]$MaximumDirectories = $script:MrieSupplyMaximumDirectories,
        [string[]]$ExcludedTopLevelNames = @()
    )
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $InventoryRoot -LeafMayBeAbsent $false
    $walk = Get-MrieSupplyBoundedTreeEntries -ProjectRoot $ProjectRoot -TreeRoot $InventoryRoot -DeadlineUtcTicks $DeadlineUtcTicks -MaximumRegularFiles $MaximumRegularFiles -MaximumDirectories $MaximumDirectories -ExcludedTopLevelNames $ExcludedTopLevelNames
    $entries = [Collections.Generic.List[object]]::new()
    foreach ($walkEntry in $walk.entries) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "TREE_INVENTORY"
        $path = [string]$walkEntry.full_path
        if ([bool]$walkEntry.is_directory) {
            $entries.Add([ordered]@{
                byte_count = [int64]0
                link_count_assurance = "NOT_APPLICABLE_DIRECTORY"
                path = [string]$walkEntry.path
                reparse = $false
                sha256 = Get-MrieSupplyDirectoryIdentitySha256 -NormalizedRelativePath ([string]$walkEntry.path)
                sha256_basis = "SHA256_UTF8_DIRECTORY_PATH_V1"
                type = "DIRECTORY"
            })
        }
        else {
            $entries.Add([ordered]@{
                byte_count = [int64]$walkEntry.byte_count
                link_count_assurance = "DIRECT_REGULAR_SINGLE_LINK_PROVIDER_PROVED"
                path = [string]$walkEntry.path
                reparse = $false
                sha256 = Get-MrieSupplyFileSha256 -LiteralPath $path -MaximumBytes $script:MrieSupplyMaximumExpandedBytes -DeadlineUtcTicks $DeadlineUtcTicks
                sha256_basis = "SHA256_FILE_BYTES"
                type = "FILE"
            })
        }
    }
    $record = [ordered]@{
        aggregate_byte_count = [int64]$walk.aggregate_byte_count
        directory_count = [int64]$walk.directory_count
        entries = @($entries.ToArray())
        excluded_top_level_names = @($ExcludedTopLevelNames)
        file_count = [int64]$walk.file_count
        root = $InventoryRoot
        root_direct_file_id = "NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING"
        schema_version = $script:MrieSupplyInventorySchema
    }
    $canonical = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $record -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    return [ordered]@{
        byte_count = [int64]$canonical.Length
        payload = $canonical
        record = $record
        sha256 = Get-MrieSupplySha256 -Bytes $canonical
    }
}

function Get-MrieSupplyPeUInt16 {
    param([byte[]]$Bytes, [int]$Offset)
    if ($Offset -lt 0 -or $Offset + 2 -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "PE_TRUNCATED_UINT16" }
    return [BitConverter]::ToUInt16($Bytes, $Offset)
}

function Get-MrieSupplyPeUInt32 {
    param([byte[]]$Bytes, [int]$Offset)
    if ($Offset -lt 0 -or $Offset + 4 -gt $Bytes.Length) { Throw-MrieSupplyFault -Code "PE_TRUNCATED_UINT32" }
    return [BitConverter]::ToUInt32($Bytes, $Offset)
}

function Convert-MrieSupplyRvaToOffset {
    param(
        [Parameter(Mandatory = $true)][uint32]$Rva,
        [Parameter(Mandatory = $true)][object[]]$Sections,
        [Parameter(Mandatory = $true)][int]$FileLength
    )
    foreach ($section in $Sections) {
        [int64]$start = [int64]$section.virtual_address
        [int64]$span = [Math]::Max([int64]$section.virtual_size, [int64]$section.raw_size)
        if ([int64]$Rva -ge $start -and [int64]$Rva -lt $start + $span) {
            [int64]$delta = [int64]$Rva - $start
            if ($delta -ge [int64]$section.raw_size) { Throw-MrieSupplyFault -Code "PE_RVA_OUTSIDE_RAW_SECTION" }
            [int64]$offset = [int64]$section.raw_offset + $delta
            if ($offset -lt 0 -or $offset -ge $FileLength) { Throw-MrieSupplyFault -Code "PE_RVA_OUTSIDE_FILE" }
            return [int]$offset
        }
    }
    Throw-MrieSupplyFault -Code "PE_RVA_UNMAPPED"
}

function Read-MrieSupplyAsciiZ {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][int]$Offset,
        [Parameter(Mandatory = $true)][int]$MaximumLength
    )
    if ($Offset -lt 0 -or $Offset -ge $Bytes.Length) { Throw-MrieSupplyFault -Code "PE_STRING_OFFSET_INVALID" }
    $length = 0
    while ($Offset + $length -lt $Bytes.Length -and $length -le $MaximumLength) {
        $value = $Bytes[$Offset + $length]
        if ($value -eq 0) { break }
        if ($value -lt 32 -or $value -gt 126) { Throw-MrieSupplyFault -Code "PE_STRING_NON_ASCII" }
        $length += 1
    }
    if ($length -gt $MaximumLength -or $Offset + $length -ge $Bytes.Length -or $Bytes[$Offset + $length] -ne 0) {
        Throw-MrieSupplyFault -Code "PE_STRING_NOT_TERMINATED"
    }
    return [Text.Encoding]::ASCII.GetString($Bytes, $Offset, $length)
}

function Get-MrieSupplyVersionResourceDataEntries {
    param([Parameter(Mandatory = $true)][byte[]]$ResourceBytes)
    $rootNamed = Get-MrieSupplyUInt16 -Bytes $ResourceBytes -Offset 12
    $rootIds = Get-MrieSupplyUInt16 -Bytes $ResourceBytes -Offset 14
    [int64]$rootCount = [int64]$rootNamed + [int64]$rootIds
    if (16 + (8 * $rootCount) -gt $ResourceBytes.Length) { Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_ROOT_BOUNDARY_REFUSED" }
    $versionRoots = [Collections.Generic.List[int64]]::new()
    for ([int64]$index = 0; $index -lt $rootCount; $index += 1) {
        [int]$entryOffset = [int](16 + (8 * $index))
        [uint32]$nameValue = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset $entryOffset
        [uint32]$dataValue = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ($entryOffset + 4)
        if (($nameValue -band [uint32]0x80000000) -eq 0 -and ($nameValue -band [uint32]0x7FFFFFFF) -eq 16) {
            if (($dataValue -band [uint32]0x80000000) -eq 0) { Throw-MrieSupplyFault -Code "PE_RT_VERSION_ROOT_NOT_DIRECTORY" }
            $versionRoots.Add([int64]($dataValue -band [uint32]0x7FFFFFFF))
        }
    }
    if ($versionRoots.Count -ne 1) { Throw-MrieSupplyFault -Code "PE_RT_VERSION_ROOT_COUNT_REFUSED" }
    $pending = [Collections.Generic.Stack[object]]::new()
    $pending.Push([ordered]@{ depth = [int64]1; offset = [int64]$versionRoots[0] })
    $visited = [Collections.Generic.HashSet[int64]]::new()
    $leaves = [Collections.Generic.List[object]]::new()
    [int64]$entryCount = 0
    while ($pending.Count -gt 0) {
        $node = $pending.Pop()
        [int64]$offset = [int64]$node.offset
        [int64]$depth = [int64]$node.depth
        if ($depth -gt 3 -or -not $visited.Add($offset) -or $offset -lt 0 -or $offset + 16 -gt $ResourceBytes.Length) {
            Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_DIRECTORY_BOUNDARY_OR_CYCLE_REFUSED"
        }
        $namedCount = Get-MrieSupplyUInt16 -Bytes $ResourceBytes -Offset ([int]($offset + 12))
        $idCount = Get-MrieSupplyUInt16 -Bytes $ResourceBytes -Offset ([int]($offset + 14))
        [int64]$count = [int64]$namedCount + [int64]$idCount
        if ($offset + 16 + (8 * $count) -gt $ResourceBytes.Length) { Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_ENTRY_BOUNDARY_REFUSED" }
        for ([int64]$index = 0; $index -lt $count; $index += 1) {
            $entryCount += 1
            if ($entryCount -gt 16384) { Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_ENTRY_LIMIT" }
            [int]$entryOffset = [int]($offset + 16 + (8 * $index))
            [uint32]$dataValue = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ($entryOffset + 4)
            if (($dataValue -band [uint32]0x80000000) -ne 0) {
                $pending.Push([ordered]@{ depth = $depth + 1; offset = [int64]($dataValue -band [uint32]0x7FFFFFFF) })
                continue
            }
            if ($depth -lt 2) { Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_LEAF_TOO_SHALLOW" }
            [int64]$dataEntryOffset = [int64]$dataValue
            if ($dataEntryOffset -lt 0 -or $dataEntryOffset + 16 -gt $ResourceBytes.Length) {
                Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_DATA_ENTRY_BOUNDARY_REFUSED"
            }
            [uint32]$dataRva = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ([int]$dataEntryOffset)
            [uint32]$dataSize = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ([int]($dataEntryOffset + 4))
            [uint32]$codePage = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ([int]($dataEntryOffset + 8))
            [uint32]$reserved = Get-MrieSupplyUInt32 -Bytes $ResourceBytes -Offset ([int]($dataEntryOffset + 12))
            if ($dataRva -eq 0 -or $dataSize -lt 52 -or $dataSize -gt 1048576 -or $reserved -ne 0) {
                Throw-MrieSupplyFault -Code "PE_VERSION_RESOURCE_DATA_ENTRY_FIELDS_REFUSED"
            }
            $leaves.Add([ordered]@{ code_page = [int64]$codePage; data_rva = [int64]$dataRva; data_size = [int64]$dataSize })
        }
    }
    if ($leaves.Count -lt 1 -or $leaves.Count -gt 128) { Throw-MrieSupplyFault -Code "PE_RT_VERSION_DATA_LEAF_COUNT_REFUSED" }
    return @($leaves.ToArray())
}

function Get-MrieSupplyVersionInfoChildSummary {
    param(
        [Parameter(Mandatory = $true)][byte[]]$VersionBytes,
        [Parameter(Mandatory = $true)][int]$ChildrenOffset,
        [Parameter(Mandatory = $true)][int]$DeclaredLength
    )
    $keys = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $records = [Collections.Generic.List[object]]::new()
    [int]$cursor = $ChildrenOffset
    while ($cursor -lt $DeclaredLength) {
        if ($cursor + 6 -gt $DeclaredLength) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_HEADER_TRUNCATED" }
        [int]$childLength = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset $cursor
        [int]$childValueLength = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset ($cursor + 2)
        [int]$childType = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset ($cursor + 4)
        if ($childLength -lt 8 -or $cursor + $childLength -gt $DeclaredLength -or $childValueLength -ne 0 -or $childType -ne 1) {
            Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_HEADER_FIELDS_REFUSED"
        }
        $keyBuilder = [Text.StringBuilder]::new()
        [int]$keyCursor = $cursor + 6
        $terminated = $false
        while ($keyCursor + 2 -le $cursor + $childLength -and $keyBuilder.Length -le 64) {
            $codeUnit = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset $keyCursor
            $keyCursor += 2
            if ($codeUnit -eq 0) { $terminated = $true; break }
            if ($codeUnit -lt 0x20 -or $codeUnit -gt 0x7E) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_KEY_ENCODING_REFUSED" }
            $null = $keyBuilder.Append([char]$codeUnit)
        }
        $key = $keyBuilder.ToString()
        if (-not $terminated -or $key -cnotin @('StringFileInfo','VarFileInfo') -or -not $keys.Add($key)) {
            Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_KEY_OR_DUPLICATE_REFUSED"
        }
        [int]$payloadOffset = ($keyCursor + 3) -band -4
        if ($payloadOffset -gt $cursor + $childLength) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_KEY_BOUNDARY_REFUSED" }
        for ($padding = $keyCursor; $padding -lt $payloadOffset; $padding += 1) {
            if ($VersionBytes[$padding] -ne 0) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_KEY_PADDING_REFUSED" }
        }
        $childBytes = Get-MrieSupplyByteSlice -Bytes $VersionBytes -Offset $cursor -Count $childLength
        $records.Add([ordered]@{
            byte_count = [int64]$childLength
            key = $key
            payload_byte_count = [int64](($cursor + $childLength) - $payloadOffset)
            sha256 = Get-MrieSupplySha256 -Bytes $childBytes
        })
        [int]$next = ($cursor + $childLength + 3) -band -4
        if ($next -gt $DeclaredLength) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_ALIGNMENT_BOUNDARY_REFUSED" }
        for ($padding = $cursor + $childLength; $padding -lt $next; $padding += 1) {
            if ($VersionBytes[$padding] -ne 0) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_ALIGNMENT_PADDING_REFUSED" }
        }
        $cursor = $next
        if ($records.Count -gt 2) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_COUNT_REFUSED" }
    }
    if ($cursor -ne $DeclaredLength) { Throw-MrieSupplyFault -Code "PE_VERSION_CHILD_COVERAGE_REFUSED" }
    return [ordered]@{
        child_count = [int64]$records.Count
        children = @($records.ToArray())
    }
}

function Get-MrieSupplyFixedVersionIdentity {
    param(
        [Parameter(Mandatory = $true)][byte[]]$VersionBytes,
        [Parameter(Mandatory = $true)][bool]$RequireCpythonVersion,
        [Parameter(Mandatory = $true)][string]$ExpectedCpythonFileType
    )
    if ($VersionBytes.Length -lt 92 -or $VersionBytes.Length -gt 1048576) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_LENGTH_REFUSED" }
    $declaredLength = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset 0
    $valueLength = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset 2
    $valueType = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset 4
    if ($declaredLength -ne $VersionBytes.Length -or $valueLength -ne 52 -or $valueType -ne 0) {
        Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_HEADER_REFUSED"
    }
    $keyOffset = 6
    $keyBuilder = [Text.StringBuilder]::new()
    $cursor = $keyOffset
    $terminated = $false
    while ($cursor + 2 -le $VersionBytes.Length -and $keyBuilder.Length -le 32) {
        $codeUnit = Get-MrieSupplyUInt16 -Bytes $VersionBytes -Offset $cursor
        $cursor += 2
        if ($codeUnit -eq 0) { $terminated = $true; break }
        if ($codeUnit -lt 0x20 -or $codeUnit -gt 0x7E) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_KEY_ENCODING_REFUSED" }
        $null = $keyBuilder.Append([char]$codeUnit)
    }
    if (-not $terminated -or $keyBuilder.ToString() -cne 'VS_VERSION_INFO') {
        Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_KEY_REFUSED"
    }
    $fixedInfoOffset = [int](($cursor + 3) -band -4)
    for ($padding = $cursor; $padding -lt $fixedInfoOffset; $padding += 1) {
        if ($VersionBytes[$padding] -ne 0) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_PADDING_REFUSED" }
    }
    if ($fixedInfoOffset + 52 -gt $declaredLength) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_VALUE_BOUNDARY_REFUSED" }
    if ((Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset $fixedInfoOffset) -ne [uint32]0xFEEF04BD) {
        Throw-MrieSupplyFault -Code "PE_VS_FIXEDFILEINFO_EXACT_OFFSET_SIGNATURE_REQUIRED"
    }
    $fileVersionMs = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 8)
    $fileVersionLs = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 12)
    $productVersionMs = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 16)
    $productVersionLs = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 20)
    # The root value is the sole VS_FIXEDFILEINFO.  Child blocks, when present,
    # begin only after that exact aligned 52-byte value; their bytes are bound
    # without signature scanning or treating a coincidental child byte pattern
    # as another fixed value.
    $childrenOffset = [int](($fixedInfoOffset + 52 + 3) -band -4)
    if ($childrenOffset -gt $declaredLength) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_CHILD_BOUNDARY_REFUSED" }
    for ($padding = $fixedInfoOffset + 52; $padding -lt $childrenOffset; $padding += 1) {
        if ($VersionBytes[$padding] -ne 0) { Throw-MrieSupplyFault -Code "PE_VS_VERSION_INFO_CHILD_PADDING_REFUSED" }
    }
    $childrenBytes = Get-MrieSupplyByteSlice -Bytes $VersionBytes -Offset $childrenOffset -Count ($declaredLength - $childrenOffset)
    $childSummary = Get-MrieSupplyVersionInfoChildSummary -VersionBytes $VersionBytes -ChildrenOffset $childrenOffset -DeclaredLength $declaredLength
    [uint32]$structureVersion = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 4)
    [uint32]$fileFlagsMask = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 24)
    [uint32]$fileFlags = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 28)
    [uint32]$fileOs = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 32)
    [uint32]$fileType = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 36)
    [uint32]$fileSubtype = Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 40)
    $identity = [ordered]@{
        child_block_byte_count = [int64]$childrenBytes.Length
        child_block_sha256 = Get-MrieSupplySha256 -Bytes $childrenBytes
        child_summary = $childSummary
        file_date_high = ('{0:X8}' -f (Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 44)))
        file_date_low = ('{0:X8}' -f (Get-MrieSupplyUInt32 -Bytes $VersionBytes -Offset ($fixedInfoOffset + 48)))
        file_flags = ('{0:X8}' -f $fileFlags)
        file_flags_mask = ('{0:X8}' -f $fileFlagsMask)
        file_os = ('{0:X8}' -f $fileOs)
        file_subtype = ('{0:X8}' -f $fileSubtype)
        file_type = ('{0:X8}' -f $fileType)
        file_version = ('{0}.{1}.{2}.{3}' -f (($fileVersionMs -shr 16) -band 0xFFFF), ($fileVersionMs -band 0xFFFF), (($fileVersionLs -shr 16) -band 0xFFFF), ($fileVersionLs -band 0xFFFF))
        fixed_info_offset = [int64]$fixedInfoOffset
        product_version = ('{0}.{1}.{2}.{3}' -f (($productVersionMs -shr 16) -band 0xFFFF), ($productVersionMs -band 0xFFFF), (($productVersionLs -shr 16) -band 0xFFFF), ($productVersionLs -band 0xFFFF))
        signature = 'FEEF04BD'
        sole_root_fixed_file_info_count = [int64]1
        structure_version = ('{0:X8}' -f $structureVersion)
        version_info_key = 'VS_VERSION_INFO'
    }
    if ($RequireCpythonVersion) {
        [uint32]$expectedType = $(if ($ExpectedCpythonFileType -ceq 'APPLICATION') { 1 } elseif ($ExpectedCpythonFileType -ceq 'DLL') { 2 } else { Throw-MrieSupplyFault -Code "PE_CPYTHON_EXPECTED_FILE_TYPE_INVALID" })
        if (
            $identity.file_version -cne '3.12.10150.1013' -or
            $identity.product_version -cne '3.12.10150.1013'
        ) { Throw-MrieSupplyFault -Code "PE_CPYTHON_RUNTIME_FIXED_VERSION_NOT_3_12_10150_1013" }
        if (
            $structureVersion -ne [uint32]0x00010000 -or
            $fileFlagsMask -ne [uint32]0x0000003F -or
            $fileFlags -ne 0 -or
            $fileOs -ne [uint32]0x00040004 -or
            $fileType -ne $expectedType -or
            $fileSubtype -ne 0
        ) { Throw-MrieSupplyFault -Code "PE_CPYTHON_FINAL_RELEASE_FIXED_FILE_INFO_INVALID" }
        $identity.Add('cpython_human_version', '3.12.10')
        $identity.Add('cpython_release_level', 'PY_RELEASE_LEVEL_FINAL_0xF')
        $identity.Add('cpython_version_field3_convention', 'MICRO_10_X_1000_PLUS_FINAL_0XF_X_10_PLUS_SERIAL_0_EQUALS_10150')
        $identity.Add('python_api_version', [int64]1013)
    }
    return $identity
}

function Read-MrieSupplyPeMetadata {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][string]$RelativePath,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PE_READ"
    $peInfo = [IO.FileInfo]::new($LiteralPath)
    if (-not $peInfo.Exists -or $peInfo.Length -lt 512 -or $peInfo.Length -gt 134217728) {
        Throw-MrieSupplyFault -Code "PE_PRE_SIZE_BEFORE_READ_REFUSED"
    }
    $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $LiteralPath -MaximumBytes 134217728 -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PE_FILE_READ"
    if ($bytes.Length -ne $peInfo.Length) { Throw-MrieSupplyFault -Code "PE_SIZE_DRIFT_DURING_READ" }
    if ($bytes[0] -ne 0x4D -or $bytes[1] -ne 0x5A) { Throw-MrieSupplyFault -Code "PE_DOS_SIGNATURE_INVALID" }
    $peOffset = [int](Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset 0x3C)
    if ($peOffset -lt 64 -or $peOffset + 264 -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_HEADER_OFFSET_INVALID" }
    if ((Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset $peOffset) -ne [uint32]0x00004550) {
        Throw-MrieSupplyFault -Code "PE_SIGNATURE_INVALID"
    }
    $machine = Get-MrieSupplyPeUInt16 -Bytes $bytes -Offset ($peOffset + 4)
    $sectionCount = Get-MrieSupplyPeUInt16 -Bytes $bytes -Offset ($peOffset + 6)
    $optionalSize = Get-MrieSupplyPeUInt16 -Bytes $bytes -Offset ($peOffset + 20)
    $optionalOffset = $peOffset + 24
    if ($machine -ne 0x8664 -or $sectionCount -lt 1 -or $sectionCount -gt 96 -or $optionalSize -lt 240) {
        Throw-MrieSupplyFault -Code "PE_AMD64_HEADER_REFUSED"
    }
    if ((Get-MrieSupplyPeUInt16 -Bytes $bytes -Offset $optionalOffset) -ne 0x20B) {
        Throw-MrieSupplyFault -Code "PE32_PLUS_REQUIRED"
    }
    $numberOfDirectories = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 108)
    if ($numberOfDirectories -lt 16) { Throw-MrieSupplyFault -Code "PE_DATA_DIRECTORY_COUNT_REFUSED" }
    $sectionOffset = $optionalOffset + $optionalSize
    if ($sectionOffset + (40 * $sectionCount) -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_SECTION_TABLE_TRUNCATED" }
    $sections = [Collections.Generic.List[object]]::new()
    for ($index = 0; $index -lt $sectionCount; $index += 1) {
        $offset = $sectionOffset + (40 * $index)
        $nameLength = 0
        while ($nameLength -lt 8 -and $bytes[$offset + $nameLength] -ne 0) { $nameLength += 1 }
        $name = [Text.Encoding]::ASCII.GetString($bytes, $offset, $nameLength)
        $virtualSize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($offset + 8)
        $virtualAddress = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($offset + 12)
        $rawSize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($offset + 16)
        $rawOffset = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($offset + 20)
        if ([int64]$rawOffset + [int64]$rawSize -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_SECTION_OUTSIDE_FILE" }
        $sections.Add([ordered]@{
            name = $name
            raw_offset = [int64]$rawOffset
            raw_size = [int64]$rawSize
            virtual_address = [int64]$virtualAddress
            virtual_size = [int64]$virtualSize
        })
    }
    $sectionArray = @($sections.ToArray())
    [int64]$sizeOfHeaders = [int64](Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 60))
    if (
        $sizeOfHeaders -lt ($sectionOffset + (40 * $sectionCount)) -or
        $sizeOfHeaders -gt $bytes.Length
    ) { Throw-MrieSupplyFault -Code "PE_SIZE_OF_HEADERS_BOUNDARY_REFUSED" }
    for ($leftIndex = 0; $leftIndex -lt $sectionArray.Count; $leftIndex += 1) {
        $left = $sectionArray[$leftIndex]
        [int64]$leftRawStart = [int64]$left.raw_offset
        [int64]$leftRawEnd = $leftRawStart + [int64]$left.raw_size
        [int64]$leftVirtualStart = [int64]$left.virtual_address
        [int64]$leftVirtualSpan = [Math]::Max([int64]$left.virtual_size, [int64]$left.raw_size)
        [int64]$leftVirtualEnd = $leftVirtualStart + $leftVirtualSpan
        if (
            $leftRawEnd -lt $leftRawStart -or $leftRawEnd -gt $bytes.Length -or
            ([int64]$left.raw_size -gt 0 -and $leftRawStart -lt $sizeOfHeaders) -or
            $leftVirtualEnd -lt $leftVirtualStart -or $leftVirtualEnd -gt 0x100000000
        ) { Throw-MrieSupplyFault -Code "PE_SECTION_ARITHMETIC_OR_HEADER_BOUNDARY_REFUSED" }
        for ($rightIndex = $leftIndex + 1; $rightIndex -lt $sectionArray.Count; $rightIndex += 1) {
            $right = $sectionArray[$rightIndex]
            [int64]$rightRawStart = [int64]$right.raw_offset
            [int64]$rightRawEnd = $rightRawStart + [int64]$right.raw_size
            [int64]$rightVirtualStart = [int64]$right.virtual_address
            [int64]$rightVirtualSpan = [Math]::Max([int64]$right.virtual_size, [int64]$right.raw_size)
            [int64]$rightVirtualEnd = $rightVirtualStart + $rightVirtualSpan
            if (
                ([int64]$left.raw_size -gt 0 -and [int64]$right.raw_size -gt 0 -and $leftRawStart -lt $rightRawEnd -and $rightRawStart -lt $leftRawEnd) -or
                ($leftVirtualSpan -gt 0 -and $rightVirtualSpan -gt 0 -and $leftVirtualStart -lt $rightVirtualEnd -and $rightVirtualStart -lt $leftVirtualEnd)
            ) { Throw-MrieSupplyFault -Code "PE_SECTION_RAW_OR_VIRTUAL_OVERLAP_REFUSED" }
        }
    }
    $imports = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $exportForwarders = [Collections.Generic.List[string]]::new()
    $exportRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112)
    $exportSize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 116)
    if (($exportRva -eq 0) -ne ($exportSize -eq 0)) { Throw-MrieSupplyFault -Code 'PE_EXPORT_DIRECTORY_PARTIAL' }
    if ($exportRva -ne 0) {
        if ($exportSize -lt 40 -or $exportSize -gt 16777216) { Throw-MrieSupplyFault -Code 'PE_EXPORT_DIRECTORY_SIZE_REFUSED' }
        [int64]$exportLastRva64 = [int64]$exportRva + [int64]$exportSize - 1
        if ($exportLastRva64 -gt [uint32]::MaxValue) { Throw-MrieSupplyFault -Code 'PE_EXPORT_DIRECTORY_RVA_OVERFLOW' }
        $exportOffset = Convert-MrieSupplyRvaToOffset -Rva $exportRva -Sections $sectionArray -FileLength $bytes.Length
        $exportLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$exportLastRva64) -Sections $sectionArray -FileLength $bytes.Length
        if ($exportLastOffset -ne $exportOffset + [int]$exportSize - 1) { Throw-MrieSupplyFault -Code 'PE_EXPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE' }
        $numberOfFunctions = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($exportOffset + 20)
        $addressOfFunctionsRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($exportOffset + 28)
        if ($numberOfFunctions -gt 65536 -or (($numberOfFunctions -eq 0) -ne ($addressOfFunctionsRva -eq 0))) {
            Throw-MrieSupplyFault -Code 'PE_EXPORT_FUNCTION_TABLE_LIMIT_OR_PARTIAL'
        }
        if ($numberOfFunctions -gt 0) {
            [int64]$functionTableBytes = [int64]$numberOfFunctions * 4
            [int64]$functionTableLastRva64 = [int64]$addressOfFunctionsRva + $functionTableBytes - 1
            if ($functionTableLastRva64 -gt [uint32]::MaxValue) { Throw-MrieSupplyFault -Code 'PE_EXPORT_FUNCTION_TABLE_RVA_OVERFLOW' }
            $functionTableOffset = Convert-MrieSupplyRvaToOffset -Rva $addressOfFunctionsRva -Sections $sectionArray -FileLength $bytes.Length
            $functionTableLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$functionTableLastRva64) -Sections $sectionArray -FileLength $bytes.Length
            if ($functionTableLastOffset -ne $functionTableOffset + $functionTableBytes - 1) { Throw-MrieSupplyFault -Code 'PE_EXPORT_FUNCTION_TABLE_NOT_CONTIGUOUS_RAW_RANGE' }
            for ($functionIndex = 0; $functionIndex -lt $numberOfFunctions; $functionIndex += 1) {
                $functionRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ([int]($functionTableOffset + (4 * $functionIndex)))
                if ($functionRva -eq 0 -or $functionRva -lt $exportRva -or [int64]$functionRva -ge ([int64]$exportRva + [int64]$exportSize)) { continue }
                $forwarderOffset = Convert-MrieSupplyRvaToOffset -Rva $functionRva -Sections $sectionArray -FileLength $bytes.Length
                [int64]$forwarderBoundaryBytes = ([int64]$exportRva + [int64]$exportSize) - [int64]$functionRva
                if ($forwarderBoundaryBytes -lt 2) { Throw-MrieSupplyFault -Code 'PE_EXPORT_FORWARDER_BOUNDARY_REFUSED' }
                $forwarderMaximumLength = [int][Math]::Min([int64]512, $forwarderBoundaryBytes - 1)
                $forwarder = Read-MrieSupplyAsciiZ -Bytes $bytes -Offset $forwarderOffset -MaximumLength $forwarderMaximumLength
                $separator = $forwarder.IndexOf('.')
                if ($separator -le 0 -or $separator -eq $forwarder.Length - 1) { Throw-MrieSupplyFault -Code 'PE_EXPORT_FORWARDER_SYNTAX_REFUSED' }
                $forwarderModule = $forwarder.Substring(0, $separator).ToLowerInvariant()
                if ($forwarderModule -cnotmatch '^[a-z0-9_-]+(?:\.dll)?$') { Throw-MrieSupplyFault -Code 'PE_EXPORT_FORWARDER_MODULE_NOT_LEAF' }
                if (-not $forwarderModule.EndsWith('.dll', [StringComparison]::Ordinal)) { $forwarderModule += '.dll' }
                $null = $imports.Add($forwarderModule)
                $exportForwarders.Add($forwarder)
            }
        }
    }
    $importRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + 8)
    $importSize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + 12)
    if (($importRva -eq 0) -ne ($importSize -eq 0)) { Throw-MrieSupplyFault -Code "PE_IMPORT_DIRECTORY_PARTIAL" }
    if ($importRva -ne 0) {
        $importOffset = Convert-MrieSupplyRvaToOffset -Rva $importRva -Sections $sectionArray -FileLength $bytes.Length
        [int64]$importLastRva64 = [int64]$importRva + [int64]$importSize - 1
        if ($importLastRva64 -gt [uint32]::MaxValue) { Throw-MrieSupplyFault -Code 'PE_IMPORT_DIRECTORY_RVA_OVERFLOW' }
        $importLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$importLastRva64) -Sections $sectionArray -FileLength $bytes.Length
        if ($importLastOffset -ne $importOffset + [int]$importSize - 1) { Throw-MrieSupplyFault -Code 'PE_IMPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE' }
        [int64]$importEnd = [int64]$importOffset + [int64]$importSize
        if ($importSize -lt 20 -or $importEnd -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_IMPORT_DIRECTORY_BOUNDARY_REFUSED" }
        $descriptorCount = 0
        while ($true) {
            if ($importOffset + 20 -gt $importEnd) { Throw-MrieSupplyFault -Code "PE_IMPORT_DIRECTORY_BOUNDARY_REFUSED" }
            $originalThunk = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset $importOffset
            $time = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($importOffset + 4)
            $forwarder = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($importOffset + 8)
            $nameRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($importOffset + 12)
            $firstThunk = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($importOffset + 16)
            if ($originalThunk -eq 0 -and $time -eq 0 -and $forwarder -eq 0 -and $nameRva -eq 0 -and $firstThunk -eq 0) { break }
            $descriptorCount += 1
            if ($descriptorCount -gt $script:MrieSupplyMaximumImports -or $nameRva -eq 0) { Throw-MrieSupplyFault -Code "PE_IMPORT_DESCRIPTOR_LIMIT" }
            $nameOffset = Convert-MrieSupplyRvaToOffset -Rva $nameRva -Sections $sectionArray -FileLength $bytes.Length
            $importName = (Read-MrieSupplyAsciiZ -Bytes $bytes -Offset $nameOffset -MaximumLength 260).ToLowerInvariant()
            if ($importName.IndexOf('/') -ge 0 -or $importName.IndexOf('\') -ge 0 -or $importName.IndexOf(':') -ge 0) {
                Throw-MrieSupplyFault -Code "PE_IMPORT_NAME_NOT_LEAF"
            }
            $null = $imports.Add($importName)
            $importOffset += 20
        }
    }
    $delayRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + (13 * 8))
    $delaySize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + (13 * 8) + 4)
    if (($delayRva -eq 0) -ne ($delaySize -eq 0)) { Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_DIRECTORY_PARTIAL" }
    if ($delayRva -ne 0) {
        $delayOffset = Convert-MrieSupplyRvaToOffset -Rva $delayRva -Sections $sectionArray -FileLength $bytes.Length
        [int64]$delayLastRva64 = [int64]$delayRva + [int64]$delaySize - 1
        if ($delayLastRva64 -gt [uint32]::MaxValue) { Throw-MrieSupplyFault -Code 'PE_DELAY_IMPORT_DIRECTORY_RVA_OVERFLOW' }
        $delayLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$delayLastRva64) -Sections $sectionArray -FileLength $bytes.Length
        if ($delayLastOffset -ne $delayOffset + [int]$delaySize - 1) { Throw-MrieSupplyFault -Code 'PE_DELAY_IMPORT_DIRECTORY_NOT_CONTIGUOUS_RAW_RANGE' }
        [int64]$delayEnd = [int64]$delayOffset + [int64]$delaySize
        if ($delaySize -lt 32 -or $delayEnd -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_DIRECTORY_BOUNDARY_REFUSED" }
        $descriptorCount = 0
        while ($true) {
            if ($delayOffset + 32 -gt $delayEnd) { Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_DIRECTORY_BOUNDARY_REFUSED" }
            $attributes = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset $delayOffset
            $nameRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($delayOffset + 4)
            $allZero = $true
            for ($field = 0; $field -lt 8; $field += 1) {
                if ((Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($delayOffset + (4 * $field))) -ne 0) { $allZero = $false; break }
            }
            if ($allZero) { break }
            if ($attributes -ne 1 -or $nameRva -eq 0) { Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_ADDRESS_MODE_REFUSED" }
            $descriptorCount += 1
            if ($descriptorCount -gt $script:MrieSupplyMaximumImports) { Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_LIMIT" }
            $nameOffset = Convert-MrieSupplyRvaToOffset -Rva $nameRva -Sections $sectionArray -FileLength $bytes.Length
            $importName = (Read-MrieSupplyAsciiZ -Bytes $bytes -Offset $nameOffset -MaximumLength 260).ToLowerInvariant()
            if ($importName.IndexOf('/') -ge 0 -or $importName.IndexOf('\') -ge 0 -or $importName.IndexOf(':') -ge 0) {
                Throw-MrieSupplyFault -Code "PE_DELAY_IMPORT_NAME_NOT_LEAF"
            }
            $null = $imports.Add($importName)
            $delayOffset += 32
        }
    }
    $resourceRva = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + (2 * 8))
    $resourceSize = Get-MrieSupplyPeUInt32 -Bytes $bytes -Offset ($optionalOffset + 112 + (2 * 8) + 4)
    $leafLower = [IO.Path]::GetFileName($RelativePath).ToLowerInvariant()
    $requireCpythonVersion = $leafLower -cmatch '^python(?:w|3|312)?\.(?:exe|dll)$'
    $resourceDirectorySha256 = $null
    $versionIdentity = [ordered]@{ present = $false; referenced_data_entries = @() }
    if (($resourceRva -eq 0) -ne ($resourceSize -eq 0)) { Throw-MrieSupplyFault -Code "PE_RESOURCE_DIRECTORY_PARTIAL" }
    if ($resourceRva -eq 0) { Throw-MrieSupplyFault -Code "PE_RT_VERSION_RESOURCE_REQUIRED_FOR_EVERY_DISCOVERED_PE" }
    else {
        if ($resourceSize -gt 16777216) { Throw-MrieSupplyFault -Code "PE_RESOURCE_DIRECTORY_SIZE_REFUSED" }
        $resourceOffset = Convert-MrieSupplyRvaToOffset -Rva $resourceRva -Sections $sectionArray -FileLength $bytes.Length
        if ([int64]$resourceOffset + [int64]$resourceSize -gt $bytes.Length) { Throw-MrieSupplyFault -Code "PE_RESOURCE_OUTSIDE_FILE" }
        $resourceLastRva64 = [int64]$resourceRva + [int64]$resourceSize - 1
        if ($resourceLastRva64 -gt [uint32]::MaxValue) { Throw-MrieSupplyFault -Code "PE_RESOURCE_RVA_OVERFLOW" }
        $resourceLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$resourceLastRva64) -Sections $sectionArray -FileLength $bytes.Length
        if ($resourceLastOffset -ne $resourceOffset + [int]$resourceSize - 1) { Throw-MrieSupplyFault -Code "PE_RESOURCE_NOT_CONTIGUOUS_RAW_RANGE" }
        $resourceBytes = Get-MrieSupplyByteSlice -Bytes $bytes -Offset $resourceOffset -Count ([int]$resourceSize)
        $resourceDirectorySha256 = Get-MrieSupplySha256 -Bytes $resourceBytes
        $versionLeaves = Get-MrieSupplyVersionResourceDataEntries -ResourceBytes $resourceBytes
        $versionRecords = [Collections.Generic.List[object]]::new()
        foreach ($versionLeaf in $versionLeaves) {
            [int64]$dataRva64 = [int64]$versionLeaf.data_rva
            [int64]$dataSize64 = [int64]$versionLeaf.data_size
            [int64]$dataLastRva64 = $dataRva64 + $dataSize64 - 1
            if (
                $dataRva64 -lt [int64]$resourceRva -or
                $dataLastRva64 -ge ([int64]$resourceRva + [int64]$resourceSize) -or
                $dataLastRva64 -gt [uint32]::MaxValue
            ) { Throw-MrieSupplyFault -Code "PE_VERSION_DATA_OUTSIDE_EXACT_RESOURCE_RANGE" }
            $dataOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$dataRva64) -Sections $sectionArray -FileLength $bytes.Length
            $dataLastOffset = Convert-MrieSupplyRvaToOffset -Rva ([uint32]$dataLastRva64) -Sections $sectionArray -FileLength $bytes.Length
            if ($dataLastOffset -ne $dataOffset + [int]$dataSize64 - 1) { Throw-MrieSupplyFault -Code "PE_VERSION_DATA_NOT_CONTIGUOUS_RAW_RANGE" }
            $versionBytes = Get-MrieSupplyByteSlice -Bytes $bytes -Offset $dataOffset -Count ([int]$dataSize64)
            $expectedCpythonFileType = $(if ($requireCpythonVersion -and $leafLower.EndsWith('.exe', [StringComparison]::Ordinal)) { 'APPLICATION' } elseif ($requireCpythonVersion) { 'DLL' } else { 'NOT_APPLICABLE' })
            $fixedIdentity = Get-MrieSupplyFixedVersionIdentity -VersionBytes $versionBytes -RequireCpythonVersion $requireCpythonVersion -ExpectedCpythonFileType $expectedCpythonFileType
            $versionRecords.Add([ordered]@{
                code_page = [int64]$versionLeaf.code_page
                data_rva = $dataRva64
                data_sha256 = Get-MrieSupplySha256 -Bytes $versionBytes
                data_size = $dataSize64
                fixed_file_info = $fixedIdentity
            })
        }
        $versionIdentity = [ordered]@{
            cpython_exact_version_required = [bool]$requireCpythonVersion
            present = $true
            referenced_data_entries = @($versionRecords.ToArray())
        }
    }
    $importArray = @($imports)
    [Array]::Sort($importArray, [StringComparer]::Ordinal)
    return [ordered]@{
        architecture = "AMD64"
        byte_count = [int64]$bytes.Length
        delay_import_directory_rva = [int64]$delayRva
        delay_import_directory_size = [int64]$delaySize
        export_forwarders = @($exportForwarders.ToArray())
        export_directory_rva = [int64]$exportRva
        export_directory_size = [int64]$exportSize
        imports = $importArray
        machine = "8664"
        optional_header = "PE32+"
        path = $RelativePath
        resource_directory_rva = [int64]$resourceRva
        resource_directory_sha256 = $resourceDirectorySha256
        resource_directory_size = [int64]$resourceSize
        sha256 = Get-MrieSupplySha256 -Bytes $bytes
        version_resource_identity = $versionIdentity
    }
}

function Get-MrieSupplySystemDllSet {
    $set = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($name in @(
        'advapi32.dll','bcrypt.dll','bcryptprimitives.dll','cabinet.dll','combase.dll','crypt32.dll',
        'dbghelp.dll','dnsapi.dll','gdi32.dll','gdi32full.dll','imm32.dll','iphlpapi.dll','kernel32.dll',
        'kernelbase.dll','msvcrt.dll','ncrypt.dll','ntdll.dll','ole32.dll','oleaut32.dll','powrprof.dll',
        'rpcrt4.dll','secur32.dll','shell32.dll','shlwapi.dll','ucrtbase.dll','user32.dll','userenv.dll',
        'version.dll','winhttp.dll','winmm.dll','ws2_32.dll','wtsapi32.dll'
    )) { $null = $set.Add($name) }
    return $set
}

function Test-MrieSupplyApiSetContractName {
    param([Parameter(Mandatory = $true)][string]$Leaf)
    $normalized = $Leaf.ToLowerInvariant()
    return [Text.RegularExpressions.Regex]::IsMatch(
        $normalized,
        '\A(?:api|ext)-ms-win-[a-z0-9]+(?:-[a-z0-9]+)*-l[0-9]+-[0-9]+-[0-9]+\.dll\z',
        [Text.RegularExpressions.RegexOptions]::CultureInvariant
    )
}

function Get-MrieSupplyPeClosure {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$ActivatedRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $walk = Get-MrieSupplyBoundedTreeEntries -ProjectRoot $ProjectRoot -TreeRoot $ActivatedRoot -DeadlineUtcTicks $DeadlineUtcTicks
    $pePaths = [Collections.Generic.List[string]]::new()
    foreach ($walkEntry in $walk.entries) {
        if ([bool]$walkEntry.is_directory) { continue }
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PE_MAGIC_DISCOVERY"
        $path = [string]$walkEntry.full_path
        $extension = [IO.Path]::GetExtension([string]$walkEntry.full_path).ToLowerInvariant()
        $stream = [IO.File]::Open($path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
        try {
            $first = $stream.ReadByte()
            $second = $stream.ReadByte()
        }
        finally { $stream.Dispose() }
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PE_MAGIC_DISCOVERY"
        $hasMzMagic = ($first -eq 0x4D -and $second -eq 0x5A)
        if ($extension -cin @('.exe','.dll','.pyd') -and -not $hasMzMagic) {
            Throw-MrieSupplyFault -Code "PE_SUFFIX_WITHOUT_MZ_MAGIC_REFUSED"
        }
        if ($hasMzMagic) { $pePaths.Add($path) }
    }
    if ($pePaths.Count -lt 2 -or $pePaths.Count -gt $script:MrieSupplyMaximumPeFiles) { Throw-MrieSupplyFault -Code "PE_FILE_COUNT_REFUSED" }
    $paths = $pePaths.ToArray()
    [Array]::Sort($paths, [StringComparer]::Ordinal)
    $byLeaf = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
    $records = [Collections.Generic.List[object]]::new()
    foreach ($path in $paths) {
        Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $path -LeafMayBeAbsent $false
        $relative = $path.Substring($ActivatedRoot.Length).TrimStart('\').Replace('\', '/')
        $record = Read-MrieSupplyPeMetadata -LiteralPath $path -RelativePath $relative -DeadlineUtcTicks $DeadlineUtcTicks
        $leaf = [IO.Path]::GetFileName($path)
        if ($byLeaf.ContainsKey($leaf)) { Throw-MrieSupplyFault -Code "PE_BASENAME_COLLISION" }
        $byLeaf.Add($leaf, $record)
        $records.Add($record)
    }
    if (-not $byLeaf.ContainsKey('python.exe') -or -not $byLeaf.ContainsKey('python312.dll')) {
        Throw-MrieSupplyFault -Code "PE_REQUIRED_RUNTIME_LEAF_MISSING"
    }
    $system = Get-MrieSupplySystemDllSet
    foreach ($localLeaf in $byLeaf.Keys) {
        if (
            $system.Contains($localLeaf) -or
            (Test-MrieSupplyApiSetContractName -Leaf $localLeaf)
        ) { Throw-MrieSupplyFault -Code ("PE_LOCAL_SYSTEM_NAMESPACE_COLLISION_REFUSED_" + $localLeaf.ToUpperInvariant().Replace('.', '_')) }
    }
    $edges = [Collections.Generic.List[object]]::new()
    [int64]$edgeCount = 0
    foreach ($record in $records) {
        foreach ($import in $record.imports) {
            $edgeCount += 1
            if ($edgeCount -gt $script:MrieSupplyMaximumImports) { Throw-MrieSupplyFault -Code "PE_IMPORT_EDGE_LIMIT" }
            $classification = "NON_SYSTEM_PROJECT_LOCAL"
            $resolved = $null
            if (
                $system.Contains($import) -or
                (Test-MrieSupplyApiSetContractName -Leaf $import)
            ) { $classification = "WINDOWS_SYSTEM_ASSUMPTION" }
            elseif ($byLeaf.ContainsKey($import)) { $resolved = [string]$byLeaf[$import].path }
            else { Throw-MrieSupplyFault -Code ("PE_NON_SYSTEM_IMPORT_UNRESOLVED_" + $import.ToUpperInvariant().Replace('.', '_')) }
            $edges.Add([ordered]@{
                classification = $classification
                imported_leaf = [string]$import
                importer = [string]$record.path
                resolved_project_path = $resolved
            })
        }
    }
    $closure = [ordered]@{
        edge_count = [int64]$edgeCount
        edges = @($edges.ToArray())
        pe_file_count = [int64]$records.Count
        pe_files = @($records.ToArray())
        schema_version = $script:MrieSupplyPeClosureSchema
        system_import_policy = "EXACT_ALLOWLIST_PLUS_STRICT_WINDOWS_API_SET_CONTRACT_GRAMMAR"
    }
    $payload = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $closure -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    return [ordered]@{
        byte_count = [int64]$payload.Length
        payload = $payload
        record = $closure
        sha256 = Get-MrieSupplySha256 -Bytes $payload
    }
}

function Test-MrieSupplyNestedStandardLibrary {
    param(
        [Parameter(Mandatory = $true)][string]$ActivatedRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $path = [IO.Path]::Combine($ActivatedRoot, 'python312.zip')
    if (-not [IO.File]::Exists($path)) { Throw-MrieSupplyFault -Code "NESTED_STANDARD_LIBRARY_ZIP_MISSING" }
    $info = [IO.FileInfo]::new($path)
    if ($info.Length -lt 22 -or $info.Length -gt 268435456) { Throw-MrieSupplyFault -Code "NESTED_STANDARD_LIBRARY_ZIP_SIZE_REFUSED" }
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "NESTED_STANDARD_LIBRARY_READ"
    $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $path -MaximumBytes 268435456 -DeadlineUtcTicks $DeadlineUtcTicks -Stage "NESTED_STANDARD_LIBRARY_READ"
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "NESTED_STANDARD_LIBRARY_READ"
    $catalog = Read-MrieSupplyZip32Catalog -ArchiveBytes $bytes -RequireRuntimeLayout $false -DeadlineUtcTicks $DeadlineUtcTicks
    Measure-MrieSupplyZipCatalogPayloads -ArchiveBytes $bytes -Catalog $catalog -DeadlineUtcTicks $DeadlineUtcTicks
    $record = [ordered]@{
        archive_byte_count = [int64]$catalog.archive_byte_count
        archive_sha256 = [string]$catalog.archive_sha256
        directory_count = [int64]$catalog.directory_count
        entries = $catalog.entries
        expanded_byte_count = [int64]$catalog.expanded_byte_count
        file_count = [int64]$catalog.file_count
        nested_path = "python312.zip"
        package_form = [string]$catalog.package_form
    }
    $payload = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $record -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    return [ordered]@{ byte_count = [int64]$payload.Length; payload = $payload; record = $record; sha256 = Get-MrieSupplySha256 -Bytes $payload }
}

function Copy-MrieSupplyTreeCreateOnce {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$SourceRoot,
        [Parameter(Mandatory = $true)][string]$DestinationRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $walk = Get-MrieSupplyBoundedTreeEntries -ProjectRoot $ProjectRoot -TreeRoot $SourceRoot -DeadlineUtcTicks $DeadlineUtcTicks
    $destinationRootFull = Get-MrieSupplyFullPath -LiteralPath $DestinationRoot
    foreach ($preflightEntry in $walk.entries) {
        $preflightRelative = ([string]$preflightEntry.path).TrimEnd('/').Replace('/', '\')
        $preflightDestination = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($destinationRootFull, $preflightRelative))
        if (-not (Test-MrieSupplyDescendant -Root $destinationRootFull -Candidate $preflightDestination)) {
            Throw-MrieSupplyFault -Code "DISPOSABLE_COPY_PATH_ESCAPED_ROOT"
        }
    }
    New-MrieSupplyDirectory -ProjectRoot $ProjectRoot -LiteralPath $destinationRootFull
    foreach ($walkEntry in $walk.entries) {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "DISPOSABLE_COPY"
        $sourcePath = [string]$walkEntry.full_path
        Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $sourcePath -LeafMayBeAbsent $false
        $relative = ([string]$walkEntry.path).TrimEnd('/').Replace('/', '\')
        $destination = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($destinationRootFull, $relative))
        if ([bool]$walkEntry.is_directory) {
            if (-not [IO.Directory]::Exists($destination)) { New-MrieSupplyDirectory -ProjectRoot $ProjectRoot -LiteralPath $destination }
        }
        else {
            New-MrieSupplyChildDirectories -ProjectRoot $ProjectRoot -Root $DestinationRoot -RelativePath $relative.Replace('\', '/')
            $input = [IO.File]::Open($sourcePath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
            $output = [IO.File]::Open($destination, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
            try {
                $buffer = [byte[]]::new($script:MrieSupplyReadBufferBytes)
                while ($true) {
                    $read = $input.Read($buffer, 0, $buffer.Length)
                    if ($read -eq 0) { break }
                    $output.Write($buffer, 0, $read)
                    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "DISPOSABLE_COPY_STREAM"
                }
                $output.Flush($true)
            }
            finally { $output.Dispose(); $input.Dispose() }
        }
    }
}

function Get-MrieSupplyInventoryContentBinding {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$InventoryRecord)
    $record = [ordered]@{
        aggregate_byte_count = [int64]$InventoryRecord.aggregate_byte_count
        directory_count = [int64]$InventoryRecord.directory_count
        entries = $InventoryRecord.entries
        file_count = [int64]$InventoryRecord.file_count
        schema_version = "mrie.phase3d_cpython_inventory_content_binding.v1"
    }
    $payload = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $record -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    return [ordered]@{ byte_count = [int64]$payload.Length; payload = $payload; sha256 = Get-MrieSupplySha256 -Bytes $payload }
}

function Assert-MrieSupplySolePthOmission {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Staged,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Activated
    )
    $stagedMap = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    foreach ($entry in $Staged.entries) { $stagedMap.Add([string]$entry.path, $entry) }
    $activatedMap = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    foreach ($entry in $Activated.entries) { $activatedMap.Add([string]$entry.path, $entry) }
    if (-not $stagedMap.ContainsKey('python312._pth') -or $activatedMap.ContainsKey('python312._pth')) {
        Throw-MrieSupplyFault -Code "PYTHON312_PTH_OMISSION_NOT_EXACT"
    }
    foreach ($pair in $stagedMap.GetEnumerator()) {
        if ($pair.Key -ceq 'python312._pth') { continue }
        if (-not $activatedMap.ContainsKey($pair.Key)) { Throw-MrieSupplyFault -Code "ACTIVATED_MEMBER_UNEXPECTEDLY_OMITTED" }
        $left = $pair.Value
        $right = $activatedMap[$pair.Key]
        if (
            $left.type -cne $right.type -or [int64]$left.byte_count -ne [int64]$right.byte_count -or
            [string]$left.sha256 -cne [string]$right.sha256
        ) { Throw-MrieSupplyFault -Code "ACTIVATED_MEMBER_TRANSFORMED" }
    }
    foreach ($pair in $activatedMap.GetEnumerator()) {
        if (-not $stagedMap.ContainsKey($pair.Key)) { Throw-MrieSupplyFault -Code "ACTIVATED_MEMBER_SYNTHESIZED" }
    }
    if ([int64]$Activated.file_count -ne ([int64]$Staged.file_count - 1)) {
        Throw-MrieSupplyFault -Code "ACTIVATED_FILE_COUNT_NOT_SOLE_OMISSION"
    }
}

function Add-MrieSupplyAssuranceFields {
    param([Parameter(Mandatory = $true)][System.Collections.Specialized.OrderedDictionary]$Record)
    $assurance = Get-MrieSupplyReducedAssurance
    foreach ($key in $assurance.Keys) {
        if ($Record.Contains($key)) { Throw-MrieSupplyFault -Code "ASSURANCE_FIELD_COLLISION" }
        $Record.Add([string]$key, $assurance[$key])
    }
}

function Assert-MrieSupplyProvenanceEvidence {
    param(
        [Parameter(Mandatory = $true)][string]$Mode,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Adapter,
        [Parameter(Mandatory = $true)][string]$ProjectRoot
    )
    if ($Mode -ceq 'SYNTHETIC_REHEARSAL') {
        if (
            $Adapter.provenance_evidence_kind -cne 'SYNTHETIC_FIXTURE_BINDING' -or
            $Adapter.provenance_evidence_path -cne '' -or
            [int64]$Adapter.provenance_evidence_byte_count -ne 0
        ) { Throw-MrieSupplyFault -Code "SYNTHETIC_PROVENANCE_EVIDENCE_INVALID" }
        $binding = [ordered]@{
            archive_byte_count = [int64]$Adapter.expected_archive_byte_count
            archive_sha256 = [string]$Adapter.expected_archive_sha256
            authority_kind = 'SYNTHETIC_FIXTURE_BINDING'
            decision = 'NOT_AUTHENTICATED'
            schema_version = 'mrie.phase3d_cpython_provenance_evidence.v1'
            source_object_id = [string]$Adapter.source_object_id
        }
        $bytes = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $binding -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
        if ((Get-MrieSupplySha256 -Bytes $bytes) -cne [string]$Adapter.provenance_evidence_sha256) {
            Throw-MrieSupplyFault -Code "SYNTHETIC_PROVENANCE_BINDING_HASH_MISMATCH"
        }
        return $binding
    }
    $evidencePath = [string]$Adapter.provenance_evidence_path
    if (-not [IO.Path]::IsPathRooted($evidencePath)) { Throw-MrieSupplyFault -Code "PROVENANCE_EVIDENCE_PATH_NOT_ABSOLUTE" }
    $canonicalEvidencePath = Get-MrieSupplyFullPath -LiteralPath $evidencePath
    if ($evidencePath -cne $canonicalEvidencePath) { Throw-MrieSupplyFault -Code "PROVENANCE_EVIDENCE_PATH_NOT_EXACT_CANONICAL_FORM" }
    $evidencePath = $canonicalEvidencePath
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $evidencePath -LeafMayBeAbsent $false
    $info = [IO.FileInfo]::new($evidencePath)
    if (
        -not $info.Exists -or $info.Length -ne [int64]$Adapter.provenance_evidence_byte_count -or
        $info.Length -le 0 -or $info.Length -gt $script:MrieSupplyMaximumEvidenceBytes
    ) { Throw-MrieSupplyFault -Code "PROVENANCE_EVIDENCE_SIZE_MISMATCH" }
    $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $evidencePath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $script:MrieSupplyWorkDeadlineElapsedMilliseconds -Stage "PROVENANCE_EVIDENCE_READ"
    if ((Get-MrieSupplySha256 -Bytes $bytes) -cne [string]$Adapter.provenance_evidence_sha256) {
        Throw-MrieSupplyFault -Code "PROVENANCE_EVIDENCE_HASH_MISMATCH"
    }
    $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    Assert-MrieSupplyExactKeys -Record $record -Expected @(
        'archive_byte_count','archive_sha256','authority_kind','decision','schema_version','source_object_id',
        'upstream_authenticity_status'
    ) -Code "PROVENANCE_EVIDENCE_KEYS_INVALID"
    if (
        $record.schema_version -cne 'mrie.phase3d_cpython_provenance_evidence.v1' -or
        [int64]$record.archive_byte_count -ne [int64]$Adapter.expected_archive_byte_count -or
        $record.archive_sha256 -cne $Adapter.expected_archive_sha256 -or
        $record.source_object_id -cne $Adapter.source_object_id -or
        $record.upstream_authenticity_status -isnot [string] -or
        $record.upstream_authenticity_status -cne 'NOT_ESTABLISHED_AND_EXPLICITLY_ACKNOWLEDGED'
    ) { Throw-MrieSupplyFault -Code "PROVENANCE_EVIDENCE_SOURCE_BINDING_CONFLICT" }
    if ($Adapter.provenance_disposition -ceq 'UPSTREAM_AUTHENTICATED') {
        Throw-MrieSupplyFault -Code 'UPSTREAM_AUTHENTICATION_MECHANISM_NOT_FROZEN_REFUSED'
    }
    elseif ($Adapter.provenance_disposition -ceq 'USER_SUPPLIED_EXACT_BYTES_EXPLICITLY_TRUSTED') {
        if ($record.authority_kind -cne 'EXACT_USER_RULE8_TRUST_DECISION' -or $record.decision -cne 'EXPLICITLY_TRUSTED') {
            Throw-MrieSupplyFault -Code "EXACT_USER_TRUST_DECISION_NOT_PROVED"
        }
    }
    else { Throw-MrieSupplyFault -Code "PROVENANCE_DISPOSITION_REFUSED" }
    return $record
}

function Copy-MrieSupplyBoundSource {
    param(
        [Parameter(Mandatory = $true)][string]$SourcePath,
        [Parameter(Mandatory = $true)][string]$DestinationPath,
        [Parameter(Mandatory = $true)][int64]$ExpectedBytes,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $attributes = [IO.File]::GetAttributes($SourcePath)
    if (
        ($attributes -band [IO.FileAttributes]::Directory) -ne 0 -or
        ($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($attributes -band [IO.FileAttributes]::Device) -ne 0
    ) { Throw-MrieSupplyFault -Code "SOURCE_LEAF_NOT_DIRECT_REGULAR_NON_REPARSE_FILE" }
    $before = [IO.FileInfo]::new($SourcePath)
    if (-not $before.Exists -or $before.Length -ne $ExpectedBytes) { Throw-MrieSupplyFault -Code "SOURCE_LEAF_IDENTITY_MISMATCH_BEFORE_OPEN" }
    $beforeTicks = [int64]$before.LastWriteTimeUtc.Ticks
    $input = [IO.File]::Open($SourcePath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    $output = [IO.File]::Open($DestinationPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    $sha = [Security.Cryptography.SHA256]::Create()
    [int64]$copied = 0
    $observedSha256 = $null
    try {
        $buffer = [byte[]]::new($script:MrieSupplyReadBufferBytes)
        while ($true) {
            Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "SOURCE_INTAKE"
            $read = $input.Read($buffer, 0, $buffer.Length)
            if ($read -eq 0) { break }
            $copied += $read
            if ($copied -gt $ExpectedBytes -or $copied -gt $script:MrieSupplyMaximumArchiveBytes) {
                Throw-MrieSupplyFault -Code "SOURCE_INTAKE_SIZE_OVERFLOW"
            }
            $null = $sha.TransformBlock($buffer, 0, $read, $null, 0)
            $output.Write($buffer, 0, $read)
        }
        $null = $sha.TransformFinalBlock([byte[]]::new(0), 0, 0)
        $observedSha256 = ([BitConverter]::ToString($sha.Hash)).Replace("-", "")
        $output.Flush($true)
    }
    finally { $sha.Dispose(); $output.Dispose(); $input.Dispose() }
    $after = [IO.FileInfo]::new($SourcePath)
    if (
        $copied -ne $ExpectedBytes -or $observedSha256 -cne $ExpectedSha256 -or
        -not $after.Exists -or $after.Length -ne $ExpectedBytes -or
        [int64]$after.LastWriteTimeUtc.Ticks -ne $beforeTicks
    ) { Throw-MrieSupplyFault -Code "SOURCE_LEAF_DRIFT_OR_HASH_MISMATCH" }
    return [ordered]@{
        byte_count = [int64]$copied
        last_write_utc_ticks_before = $beforeTicks
        last_write_utc_ticks_after = [int64]$after.LastWriteTimeUtc.Ticks
        sha256 = $observedSha256
        source_identity_assurance = "PATH_LENGTH_MTIME_HASH_DRIFT_DETECTION_ONLY"
    }
}

function Invoke-MrieSupplySourceAdapter {
    param(
        [Parameter(Mandatory = $true)][string]$Mode,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Adapter,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$IntakePath,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieSupplyExactKeys -Record $Adapter -Expected @(
        'adapter_kind','expected_archive_byte_count','expected_archive_sha256','external_contact',
        'provenance_disposition','provenance_evidence_byte_count','provenance_evidence_kind',
        'provenance_evidence_path','provenance_evidence_sha256','schema_version',
        'source_container_byte_count','source_container_sha256','source_object_id','source_path'
    ) -Code "SOURCE_ADAPTER_KEYS_INVALID"
    if ($Adapter.schema_version -cne $script:MrieSupplySourceSchema) { Throw-MrieSupplyFault -Code "SOURCE_ADAPTER_SCHEMA_INVALID" }
    if ($Adapter.source_object_id -isnot [string] -or [string]$Adapter.source_object_id -cnotmatch '^[A-Z0-9][A-Z0-9._-]{0,127}$') {
        Throw-MrieSupplyFault -Code "SOURCE_OBJECT_ID_INVALID"
    }
    foreach ($integerKey in @('expected_archive_byte_count','provenance_evidence_byte_count','source_container_byte_count')) {
        if (-not (Test-MrieSupplyExactInteger -Value $Adapter[$integerKey])) { Throw-MrieSupplyFault -Code "SOURCE_ADAPTER_INTEGER_INVALID" }
    }
    $expectedBytes = [int64]$Adapter.expected_archive_byte_count
    if ($expectedBytes -le 0 -or $expectedBytes -gt $script:MrieSupplyMaximumArchiveBytes) { Throw-MrieSupplyFault -Code "SOURCE_ARCHIVE_SIZE_INVALID" }
    Assert-MrieSupplySha256Text -Value $Adapter.expected_archive_sha256 -Code "SOURCE_ARCHIVE_SHA256_INVALID"
    Assert-MrieSupplySha256Text -Value $Adapter.source_container_sha256 -Code "SOURCE_CONTAINER_SHA256_INVALID"
    Assert-MrieSupplySha256Text -Value $Adapter.provenance_evidence_sha256 -Code "SOURCE_PROVENANCE_SHA256_INVALID"
    if ($Adapter.provenance_evidence_kind -isnot [string] -or $Adapter.provenance_evidence_path -isnot [string]) {
        Throw-MrieSupplyFault -Code "SOURCE_PROVENANCE_EVIDENCE_TYPE_INVALID"
    }
    if ($Adapter.external_contact -isnot [bool]) { Throw-MrieSupplyFault -Code "SOURCE_EXTERNAL_CONTACT_TYPE_INVALID" }
    if ($Adapter.source_path -isnot [string]) { Throw-MrieSupplyFault -Code "SOURCE_PATH_TYPE_INVALID" }
    $sourceText = [string]$Adapter.source_path
    if (-not [IO.Path]::IsPathRooted($sourceText) -or $sourceText.StartsWith('\\', [StringComparison]::Ordinal)) {
        Throw-MrieSupplyFault -Code "SOURCE_PATH_NOT_EXACT_ABSOLUTE_LOCAL_PATH"
    }
    $sourcePath = Get-MrieSupplyFullPath -LiteralPath $sourceText
    if ($sourceText -cne $sourcePath) { Throw-MrieSupplyFault -Code "SOURCE_PATH_NOT_EXACT_CANONICAL_FORM" }
    $null = Assert-MrieSupplyProvenanceEvidence -Mode $Mode -Adapter $Adapter -ProjectRoot $ProjectRoot
    if ($Mode -ceq 'SYNTHETIC_REHEARSAL') {
        $expectedFixture = [IO.Path]::Combine($ProjectRoot, $script:MrieSupplyFixtureRelativePath)
        if (
            $Adapter.adapter_kind -cne 'SYNTHETIC_FIXTURE_B64_V1' -or
            -not [string]::Equals($sourcePath, $expectedFixture, [StringComparison]::OrdinalIgnoreCase) -or
            [bool]$Adapter.external_contact -or
            $Adapter.provenance_disposition -cne 'SYNTHETIC_FIXTURE_NOT_UPSTREAM_AUTHENTICATED'
        ) { Throw-MrieSupplyFault -Code "SYNTHETIC_SOURCE_ADAPTER_INVALID" }
        Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $sourcePath -LeafMayBeAbsent $false
        $fixtureBefore = [IO.FileInfo]::new($sourcePath)
        if (-not $fixtureBefore.Exists -or $fixtureBefore.Length -lt 2 -or $fixtureBefore.Length -gt 4194304) {
            Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_CONTAINER_SIZE_REFUSED_BEFORE_READ"
        }
        $fixtureTicks = [int64]$fixtureBefore.LastWriteTimeUtc.Ticks
        $container = Read-MrieSupplyBoundedFileBytes -LiteralPath $sourcePath -MaximumBytes $script:MrieSupplyMaximumArchiveBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "SYNTHETIC_SOURCE_CONTAINER_READ"
        $fixtureAfter = [IO.FileInfo]::new($sourcePath)
        if (
            $container.Length -ne [int64]$Adapter.source_container_byte_count -or
            (Get-MrieSupplySha256 -Bytes $container) -cne [string]$Adapter.source_container_sha256 -or
            $container.Length -gt 4194304 -or -not $fixtureAfter.Exists -or
            $fixtureAfter.Length -ne $fixtureBefore.Length -or [int64]$fixtureAfter.LastWriteTimeUtc.Ticks -ne $fixtureTicks
        ) { Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_CONTAINER_IDENTITY_MISMATCH" }
        $text = [Text.UTF8Encoding]::new($false, $true).GetString($container)
        if (-not $text.EndsWith("`n", [StringComparison]::Ordinal) -or $text.IndexOf("`r", [StringComparison]::Ordinal) -ge 0) {
            Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_TEXT_NOT_CANONICAL"
        }
        $base64 = $text.Substring(0, $text.Length - 1)
        if ($base64 -cnotmatch '^[A-Za-z0-9+/]+={0,2}$' -or ($base64.Length % 4) -ne 0) {
            Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_BASE64_INVALID"
        }
        try { $archive = [Convert]::FromBase64String($base64) }
        catch { Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_BASE64_DECODE_FAILED" }
        if ($archive.Length -ne $expectedBytes -or (Get-MrieSupplySha256 -Bytes $archive) -cne [string]$Adapter.expected_archive_sha256) {
            Throw-MrieSupplyFault -Code "SYNTHETIC_FIXTURE_ARCHIVE_IDENTITY_MISMATCH"
        }
        Write-MrieSupplyCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $IntakePath -Bytes $archive -MaximumBytes $script:MrieSupplyMaximumArchiveBytes
        return [ordered]@{
            adapter_kind = [string]$Adapter.adapter_kind
            external_contact = $false
            external_contact_consumption = "NOT_APPLICABLE"
            source_container_byte_count = [int64]$container.Length
            source_container_sha256 = Get-MrieSupplySha256 -Bytes $container
            source_object_id = [string]$Adapter.source_object_id
            source_path = $sourcePath
        }
    }
    if ($Mode -cne 'PREACTIVATION_SUPPLY' -or $Adapter.adapter_kind -cne 'BOUND_FILE_LEAF_V1') {
        Throw-MrieSupplyFault -Code "PREACTIVATION_SOURCE_ADAPTER_INVALID"
    }
    if ($Adapter.provenance_disposition -cnotin @('UPSTREAM_AUTHENTICATED','USER_SUPPLIED_EXACT_BYTES_EXPLICITLY_TRUSTED')) {
        Throw-MrieSupplyFault -Code "PREACTIVATION_PROVENANCE_DISPOSITION_INVALID"
    }
    $insideProject = Test-MrieSupplyDescendant -Root $ProjectRoot -Candidate $sourcePath
    if ([bool]$Adapter.external_contact -eq $insideProject) { Throw-MrieSupplyFault -Code "SOURCE_CONTACT_CLASS_MISMATCH" }
    if ($insideProject) {
        $allowedIngress = [IO.Path]::Combine($ProjectRoot, 'build\phase3d-cpython-trust-anchor-bootstrap-ingress')
        if (-not (Test-MrieSupplyDescendant -Root $allowedIngress -Candidate $sourcePath)) {
            Throw-MrieSupplyFault -Code "PROJECT_LOCAL_SOURCE_OUTSIDE_INGRESS_ROOT"
        }
        Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $sourcePath -LeafMayBeAbsent $false
    }
    if ([int64]$Adapter.source_container_byte_count -ne $expectedBytes -or [string]$Adapter.source_container_sha256 -cne [string]$Adapter.expected_archive_sha256) {
        Throw-MrieSupplyFault -Code "BOUND_FILE_CONTAINER_ARCHIVE_IDENTITY_MISMATCH"
    }
    # For an external leaf, every adapter/key/provenance/path-class validation
    # above completes before authority is consumed.  All copy arguments are
    # frozen before the durable intent record, and the very next operation is
    # the copy helper whose first statement is the first external metadata read.
    $copySourcePath = $sourcePath
    $copyDestinationPath = $IntakePath
    [int64]$copyExpectedBytes = $expectedBytes
    $copyExpectedSha256 = [string]$Adapter.expected_archive_sha256
    [int64]$copyDeadlineUtcTicks = $DeadlineUtcTicks
    if ([bool]$Adapter.external_contact) {
        if (
            -not $Context.Contains('action_id') -or -not $Context.Contains('attempt_count') -or
            -not $Context.Contains('evidence_root')
        ) { Throw-MrieSupplyFault -Code 'EXTERNAL_SOURCE_CONTACT_CONTEXT_INCOMPLETE' }
        Assert-MrieSupplyActionId -Value ([string]$Context.action_id)
        Assert-MrieExactInteger -Value $Context.attempt_count
        $contactEvidenceRoot = Get-MrieSupplyFullPath -LiteralPath ([string]$Context.evidence_root)
        Assert-MrieExactProjectDescendant -ProjectRoot $ProjectRoot -LiteralPath $contactEvidenceRoot
        $contactIntentPath = [IO.Path]::Combine($contactEvidenceRoot, 'source-contact-intent.json')
        $contactIntent = [ordered]@{
            action_id = [string]$Context.action_id
            attempt_count = [int64]$Context.attempt_count
            authority_consumption = 'CONSUMED_OR_UNPROVABLE__NO_RETRY_AT_FIRST_EXTERNAL_METADATA_OR_OPEN'
            expected_source_byte_count = $copyExpectedBytes
            expected_source_path = $copySourcePath
            expected_source_sha256 = $copyExpectedSha256
            source_object = [string]$Adapter.source_object_id
            source_route = [string]$Adapter.adapter_kind
        }
        $null = Write-MrieSupplyEvidenceRecord -ProjectRoot $ProjectRoot -LiteralPath $contactIntentPath -Record $contactIntent
    }
    $copy = Copy-MrieSupplyBoundSource -SourcePath $copySourcePath -DestinationPath $copyDestinationPath -ExpectedBytes $copyExpectedBytes -ExpectedSha256 $copyExpectedSha256 -DeadlineUtcTicks $copyDeadlineUtcTicks
    return [ordered]@{
        adapter_kind = [string]$Adapter.adapter_kind
        external_contact = [bool]$Adapter.external_contact
        external_contact_consumption = $(if ([bool]$Adapter.external_contact) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY_AT_FIRST_METADATA_OR_OPEN' } else { 'NOT_APPLICABLE' })
        source_container_byte_count = [int64]$copy.byte_count
        source_container_sha256 = [string]$copy.sha256
        source_object_id = [string]$Adapter.source_object_id
        source_path = $sourcePath
    }
}

# Canonical JSON contract: UTF-8 without BOM, sorted Ordinal keys, no duplicate key,
# allow_nan=false, and one final LF.  A JSON number such as 92.0, a float, double,
# decimal, NaN, Infinity, or exponent form is refused as NONCANONICAL_NUMBER_LEXEME.
function Assert-MrieExactInteger {
    param([Parameter(Mandatory = $true)]$Value)
    if (-not (Test-MrieSupplyIntegerType -Value $Value)) {
        Throw-MrieSupplyFault -Code "EXACT_INTEGER_REQUIRED"
    }
    if (-not (Test-MrieSupplyExactInteger -Value $Value)) { Throw-MrieSupplyFault -Code 'CANONICAL_JSON_SAFE_INTEGER_RANGE_REFUSED' }
}

function Get-MrieCanonicalPath {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    return Get-MrieSupplyFullPath -LiteralPath $LiteralPath
}

function Assert-MrieExactProjectDescendant {
    param([Parameter(Mandatory = $true)][string]$ProjectRoot, [Parameter(Mandatory = $true)][string]$LiteralPath)
    if (-not (Test-MrieSupplyDescendant -Root $ProjectRoot -Candidate $LiteralPath)) {
        Throw-MrieSupplyFault -Code "PROJECT_DESCENDANT_REQUIRED"
    }
}

function Assert-MrieNonReparsePath {
    param([Parameter(Mandatory = $true)][string]$ProjectRoot, [Parameter(Mandatory = $true)][string]$LiteralPath)
    Assert-MrieSupplyNoReparseChain -Root $ProjectRoot -Candidate $LiteralPath -LeafMayBeAbsent $false
}

function Read-MrieCanonicalJsonString {
    param([string]$Text, [ref]$Offset)
    if ($Offset.Value -ge $Text.Length -or $Text[$Offset.Value] -cne '"') {
        Throw-MrieSupplyFault -Code "CANONICAL_JSON_STRING_EXPECTED"
    }
    $Offset.Value += 1
    $builder = [Text.StringBuilder]::new()
    while ($Offset.Value -lt $Text.Length) {
        $character = $Text[$Offset.Value]
        $Offset.Value += 1
        if ($character -ceq '"') { return $builder.ToString() }
        if ([int][char]$character -lt 32) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_CONTROL_CHARACTER" }
        if ($character -cne '\') {
            $null = $builder.Append($character)
            continue
        }
        if ($Offset.Value -ge $Text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_ESCAPE_TRUNCATED" }
        $escape = $Text[$Offset.Value]
        $Offset.Value += 1
        switch -CaseSensitive ($escape) {
            '"' { $null = $builder.Append('"'); continue }
            '\' { $null = $builder.Append('\'); continue }
            'b' { $null = $builder.Append([char]8); continue }
            'f' { $null = $builder.Append([char]12); continue }
            'n' { $null = $builder.Append([char]10); continue }
            'r' { $null = $builder.Append([char]13); continue }
            't' { $null = $builder.Append([char]9); continue }
            'u' {
                if ($Offset.Value + 4 -gt $Text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_UNICODE_ESCAPE_TRUNCATED" }
                $hex = $Text.Substring($Offset.Value, 4)
                if ($hex -cnotmatch '^[0-9a-f]{4}$') { Throw-MrieSupplyFault -Code "CANONICAL_JSON_UNICODE_ESCAPE_NONCANONICAL" }
                $null = $builder.Append([char][Convert]::ToInt32($hex, 16))
                $Offset.Value += 4
                continue
            }
            default { Throw-MrieSupplyFault -Code "CANONICAL_JSON_ESCAPE_REFUSED" }
        }
    }
    Throw-MrieSupplyFault -Code "CANONICAL_JSON_STRING_UNTERMINATED"
}

function Read-MrieCanonicalJsonValue {
    param([string]$Text, [ref]$Offset, [int]$Depth)
    if ($Depth -gt 32 -or $Offset.Value -ge $Text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_DEPTH_OR_TRUNCATION" }
    $character = $Text[$Offset.Value]
    if ($character -ceq '"') { return Read-MrieCanonicalJsonString -Text $Text -Offset $Offset }
    if ($character -ceq '{') {
        $Offset.Value += 1
        $record = [ordered]@{}
        $previousKey = $null
        if ($Offset.Value -lt $Text.Length -and $Text[$Offset.Value] -ceq '}') { $Offset.Value += 1; return $record }
        while ($true) {
            $key = Read-MrieCanonicalJsonString -Text $Text -Offset $Offset
            if ($null -ne $previousKey -and [StringComparer]::Ordinal.Compare($previousKey, $key) -ge 0) {
                Throw-MrieSupplyFault -Code "CANONICAL_JSON_UNSORTED_OR_DUPLICATE_KEY"
            }
            if ($record.Contains($key)) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_DUPLICATE_KEY" }
            $previousKey = $key
            if ($Offset.Value -ge $Text.Length -or $Text[$Offset.Value] -cne ':') { Throw-MrieSupplyFault -Code "CANONICAL_JSON_COLON_EXPECTED" }
            $Offset.Value += 1
            $record.Add($key, (Read-MrieCanonicalJsonValue -Text $Text -Offset $Offset -Depth ($Depth + 1)))
            if ($Offset.Value -ge $Text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_OBJECT_TRUNCATED" }
            if ($Text[$Offset.Value] -ceq '}') { $Offset.Value += 1; return $record }
            if ($Text[$Offset.Value] -cne ',') { Throw-MrieSupplyFault -Code "CANONICAL_JSON_OBJECT_SEPARATOR_EXPECTED" }
            $Offset.Value += 1
        }
    }
    if ($character -ceq '[') {
        $Offset.Value += 1
        $items = [Collections.Generic.List[object]]::new()
        if ($Offset.Value -lt $Text.Length -and $Text[$Offset.Value] -ceq ']') { $Offset.Value += 1; return ,$items.ToArray() }
        while ($true) {
            $items.Add((Read-MrieCanonicalJsonValue -Text $Text -Offset $Offset -Depth ($Depth + 1)))
            if ($Offset.Value -ge $Text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_ARRAY_TRUNCATED" }
            if ($Text[$Offset.Value] -ceq ']') { $Offset.Value += 1; return ,$items.ToArray() }
            if ($Text[$Offset.Value] -cne ',') { Throw-MrieSupplyFault -Code "CANONICAL_JSON_ARRAY_SEPARATOR_EXPECTED" }
            $Offset.Value += 1
        }
    }
    foreach ($literal in @('false','null','true')) {
        if ($Text.Substring($Offset.Value).StartsWith($literal, [StringComparison]::Ordinal)) {
            $Offset.Value += $literal.Length
            if ($literal -ceq 'false') { return $false }
            if ($literal -ceq 'true') { return $true }
            return $null
        }
    }
    $start = $Offset.Value
    while ($Offset.Value -lt $Text.Length -and ',]}'.IndexOf($Text[$Offset.Value]) -lt 0) { $Offset.Value += 1 }
    $lexeme = $Text.Substring($start, $Offset.Value - $start)
    if ($lexeme -cnotmatch '^-?(?:0|[1-9][0-9]*)$') { Throw-MrieSupplyFault -Code "NONCANONICAL_NUMBER_LEXEME" }
    [int64]$integer = 0
    if (-not [int64]::TryParse($lexeme, [Globalization.NumberStyles]::AllowLeadingSign, [Globalization.CultureInfo]::InvariantCulture, [ref]$integer)) {
        Throw-MrieSupplyFault -Code "CANONICAL_JSON_INTEGER_RANGE_REFUSED"
    }
    if ($integer -lt -9007199254740991 -or $integer -gt 9007199254740991) {
        Throw-MrieSupplyFault -Code 'CANONICAL_JSON_SAFE_INTEGER_RANGE_REFUSED'
    }
    return $integer
}

function ConvertFrom-MrieCanonicalJson {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes, [Parameter(Mandatory = $true)][int]$MaximumBytes)
    if ($Bytes.Length -lt 3 -or $Bytes.Length -gt $MaximumBytes -or $Bytes[$Bytes.Length - 1] -ne 10) {
        Throw-MrieSupplyFault -Code "CANONICAL_JSON_SIZE_OR_FINAL_LF_INVALID"
    }
    for ($index = 0; $index -lt $Bytes.Length - 1; $index += 1) {
        if ($Bytes[$index] -eq 10 -or $Bytes[$index] -eq 13) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_EMBEDDED_LINE_BREAK" }
    }
    try { $text = [Text.UTF8Encoding]::new($false, $true).GetString($Bytes, 0, $Bytes.Length - 1) }
    catch { Throw-MrieSupplyFault -Code "CANONICAL_JSON_UTF8_INVALID" }
    $offset = 0
    $value = Read-MrieCanonicalJsonValue -Text $text -Offset ([ref]$offset) -Depth 0
    if ($offset -ne $text.Length) { Throw-MrieSupplyFault -Code "CANONICAL_JSON_TRAILING_OR_CONCATENATED_DATA" }
    $roundTrip = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $value -MaximumBytes $MaximumBytes
    if ($roundTrip.Length -ne $Bytes.Length -or (Get-MrieSupplySha256 -Bytes $roundTrip) -cne (Get-MrieSupplySha256 -Bytes $Bytes)) {
        Throw-MrieSupplyFault -Code "CANONICAL_JSON_ROUNDTRIP_MISMATCH"
    }
    return $value
}

function Get-MrieSupplyContextClockIdentityForTerminal {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][ValidateSet('entry_clock_marker','entry_clock_acceptance')][string]$Key
    )
    if (-not $Context.Contains($Key) -or $Context[$Key] -isnot [Collections.IDictionary]) { return $null }
    return $Context[$Key]
}

function Assert-MrieSupplyClockIdentityEqual {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Actual,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Expected,
        [Parameter(Mandatory = $true)][string]$Code
    )
    $actualBytes = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $Actual -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes
    $expectedBytes = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $Expected -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes
    if (
        $actualBytes.Length -ne $expectedBytes.Length -or
        (Get-MrieSupplySha256 -Bytes $actualBytes) -cne (Get-MrieSupplySha256 -Bytes $expectedBytes)
    ) { Throw-MrieSupplyFault -Code $Code }
}

function Assert-MrieSupplyEntryClockEvidenceBinding {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    foreach ($key in @(
        'project_root','evidence_root','action_id','attempt_count','mode','plan_sha256',
        'entrypoint_sha256','transport_source_sha256','entry_clock_marker','entry_clock_acceptance'
    )) {
        if (-not $Context.Contains($key)) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_CONTEXT_INCOMPLETE' }
    }
    if (
        $Context.entry_clock_marker -isnot [Collections.IDictionary] -or
        $Context.entry_clock_acceptance -isnot [Collections.IDictionary]
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_CONTEXT_IDENTITY_STRUCTURE_INVALID' }
    $markerIdentity = $Context.entry_clock_marker
    $acceptanceIdentity = $Context.entry_clock_acceptance
    Assert-MrieSupplyExactKeys -Record $markerIdentity -Expected @('bytes','path','sha256','status') -Code 'ENTRY_CLOCK_MARKER_IDENTITY_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $acceptanceIdentity -Expected @(
        'bytes','path','pending_path','sha256','staging_admission_elapsed_milliseconds','status'
    ) -Code 'ENTRY_CLOCK_ACCEPTANCE_IDENTITY_KEYS_INVALID'
    foreach ($value in @(
        $markerIdentity.bytes,$acceptanceIdentity.bytes,$acceptanceIdentity.staging_admission_elapsed_milliseconds,
        $Context.attempt_count
    )) { Assert-MrieExactInteger -Value $value }
    if (
        [int64]$markerIdentity.bytes -le 0 -or [int64]$markerIdentity.bytes -gt $script:MrieSupplyMaximumOuterEvidenceBytes -or
        [int64]$acceptanceIdentity.bytes -le 0 -or [int64]$acceptanceIdentity.bytes -gt $script:MrieSupplyMaximumOuterEvidenceBytes -or
        [int64]$acceptanceIdentity.staging_admission_elapsed_milliseconds -lt 0 -or
        [int64]$acceptanceIdentity.staging_admission_elapsed_milliseconds -gt 30000 -or
        $markerIdentity.status -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED' -or
        $acceptanceIdentity.status -cne 'ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED'
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_CONTEXT_IDENTITY_SEMANTICS_INVALID' }
    Assert-MrieSupplySha256Text -Value $markerIdentity.sha256 -Code 'ENTRY_CLOCK_MARKER_IDENTITY_HASH_INVALID'
    Assert-MrieSupplySha256Text -Value $acceptanceIdentity.sha256 -Code 'ENTRY_CLOCK_ACCEPTANCE_IDENTITY_HASH_INVALID'

    $projectRoot = Get-MrieSupplyFullPath -LiteralPath ([string]$Context.project_root)
    $evidenceRoot = Get-MrieSupplyFullPath -LiteralPath ([string]$Context.evidence_root)
    $markerPath = Get-MrieSupplyFullPath -LiteralPath ([string]$markerIdentity.path)
    $acceptancePath = Get-MrieSupplyFullPath -LiteralPath ([string]$acceptanceIdentity.path)
    $acceptancePendingPath = Get-MrieSupplyFullPath -LiteralPath ([string]$acceptanceIdentity.pending_path)
    if (
        [string]$Context.project_root -cne $projectRoot -or [string]$Context.evidence_root -cne $evidenceRoot -or
        [string]$markerIdentity.path -cne $markerPath -or [string]$acceptanceIdentity.path -cne $acceptancePath -or
        [string]$acceptanceIdentity.pending_path -cne $acceptancePendingPath -or
        $markerPath -cne [IO.Path]::Combine($evidenceRoot, 'entry-clock-started.json') -or
        $acceptancePath -cne [IO.Path]::Combine($evidenceRoot, 'entry-clock-accepted.json') -or
        $acceptancePendingPath -cne ($acceptancePath + '.pending')
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_CONTEXT_EXACT_PATH_BINDING_INVALID' }
    foreach ($path in @($markerPath,$acceptancePath)) {
        Assert-MrieExactProjectDescendant -ProjectRoot $projectRoot -LiteralPath $path
        Assert-MrieNonReparsePath -ProjectRoot $projectRoot -LiteralPath $path
    }
    if ([IO.File]::Exists($acceptancePendingPath) -or [IO.Directory]::Exists($acceptancePendingPath)) {
        Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_ACCEPTANCE_PENDING_PATH_REMAINS'
    }

    $markerBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $markerPath -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ENTRY_CLOCK_MARKER_READBACK'
    $acceptanceBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $acceptancePath -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ENTRY_CLOCK_ACCEPTANCE_READBACK'
    if (
        $markerBytes.Length -ne [int64]$markerIdentity.bytes -or
        (Get-MrieSupplySha256 -Bytes $markerBytes) -cne [string]$markerIdentity.sha256 -or
        $acceptanceBytes.Length -ne [int64]$acceptanceIdentity.bytes -or
        (Get-MrieSupplySha256 -Bytes $acceptanceBytes) -cne [string]$acceptanceIdentity.sha256
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_EVIDENCE_IDENTITY_DRIFT' }
    if ([IO.File]::Exists($acceptancePendingPath) -or [IO.Directory]::Exists($acceptancePendingPath)) {
        Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_ACCEPTANCE_PENDING_PATH_REAPPEARED'
    }

    $markerRecord = ConvertFrom-MrieCanonicalJson -Bytes $markerBytes -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes
    $acceptanceRecord = ConvertFrom-MrieCanonicalJson -Bytes $acceptanceBytes -MaximumBytes $script:MrieSupplyMaximumOuterEvidenceBytes
    if ($markerRecord -isnot [Collections.IDictionary] -or $acceptanceRecord -isnot [Collections.IDictionary]) {
        Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_EVIDENCE_RECORD_STRUCTURE_INVALID'
    }
    Assert-MrieSupplyExactKeys -Record $markerRecord -Expected @(
        'action_id','attempt_count','entrypoint_sha256','mode','plan_sha256','schema_version','status',
        'stopwatch_elapsed_milliseconds','stopwatch_semantics'
    ) -Code 'ENTRY_CLOCK_MARKER_RECORD_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $acceptanceRecord -Expected @(
        'ack_commit_is_final_linearization','ack_deadline_seconds','action_id','attempt_count','commit_semantics',
        'entry_clock_marker_byte_count','entry_clock_marker_path','entry_clock_marker_sha256','entrypoint_sha256',
        'mode','plan_sha256','schema_version','staging_admission_elapsed_milliseconds','status',
        'stopwatch_semantics','transport_source_sha256'
    ) -Code 'ENTRY_CLOCK_ACCEPTANCE_RECORD_KEYS_INVALID'
    foreach ($value in @($markerRecord.attempt_count,$markerRecord.stopwatch_elapsed_milliseconds)) { Assert-MrieExactInteger -Value $value }
    foreach ($value in @(
        $acceptanceRecord.ack_deadline_seconds,$acceptanceRecord.attempt_count,
        $acceptanceRecord.entry_clock_marker_byte_count,$acceptanceRecord.staging_admission_elapsed_milliseconds
    )) { Assert-MrieExactInteger -Value $value }
    Assert-MrieSupplyExactBoolean -Value $acceptanceRecord.ack_commit_is_final_linearization -Code 'ENTRY_CLOCK_ACCEPTANCE_BOOLEAN_INVALID'
    if (
        $markerRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-clock-start.v1' -or
        $markerRecord.status -cne 'ENTRY_CLOCK_STARTED' -or
        $markerRecord.stopwatch_semantics -cne 'STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION' -or
        $markerRecord.action_id -cne [string]$Context.action_id -or
        [int64]$markerRecord.attempt_count -ne [int64]$Context.attempt_count -or
        $markerRecord.mode -cne [string]$Context.mode -or
        $markerRecord.plan_sha256 -cne [string]$Context.plan_sha256 -or
        $markerRecord.entrypoint_sha256 -cne [string]$Context.entrypoint_sha256 -or
        [int64]$markerRecord.stopwatch_elapsed_milliseconds -lt 0 -or
        [int64]$markerRecord.stopwatch_elapsed_milliseconds -gt 30000
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_MARKER_RECORD_BINDING_INVALID' }
    if (
        $acceptanceRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1' -or
        $acceptanceRecord.status -cne 'ENTRY_CLOCK_ACCEPTED' -or
        $acceptanceRecord.stopwatch_semantics -cne 'TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN' -or
        $acceptanceRecord.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
        $acceptanceRecord.ack_commit_is_final_linearization -ne $true -or
        [int64]$acceptanceRecord.ack_deadline_seconds -ne 30 -or
        $acceptanceRecord.action_id -cne [string]$Context.action_id -or
        [int64]$acceptanceRecord.attempt_count -ne [int64]$Context.attempt_count -or
        $acceptanceRecord.mode -cne [string]$Context.mode -or
        $acceptanceRecord.plan_sha256 -cne [string]$Context.plan_sha256 -or
        $acceptanceRecord.entrypoint_sha256 -cne [string]$Context.entrypoint_sha256 -or
        $acceptanceRecord.transport_source_sha256 -cne [string]$Context.transport_source_sha256 -or
        [int64]$acceptanceRecord.entry_clock_marker_byte_count -ne [int64]$markerIdentity.bytes -or
        $acceptanceRecord.entry_clock_marker_path -cne [string]$markerIdentity.path -or
        $acceptanceRecord.entry_clock_marker_sha256 -cne [string]$markerIdentity.sha256 -or
        [int64]$acceptanceRecord.staging_admission_elapsed_milliseconds -ne [int64]$acceptanceIdentity.staging_admission_elapsed_milliseconds
    ) { Throw-MrieSupplyFault -Code 'ENTRY_CLOCK_ACCEPTANCE_RECORD_BINDING_INVALID' }
    return [ordered]@{
        acceptance_identity = $acceptanceIdentity
        acceptance_record = $acceptanceRecord
        marker_identity = $markerIdentity
        marker_record = $markerRecord
    }
}

function Assert-MrieSupplyTransportClockAndCommitBinding {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$TransportRecord,
        [Parameter(Mandatory = $true)][string]$TransportTerminalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$ClockEvidence
    )
    if (
        $TransportRecord.entry_clock_handshake -isnot [Collections.IDictionary] -or
        $TransportRecord.transport_terminal_commit -isnot [Collections.IDictionary] -or
        $TransportRecord.entry_clock_handshake.marker -isnot [Collections.IDictionary] -or
        $TransportRecord.entry_clock_handshake.acceptance -isnot [Collections.IDictionary]
    ) { Throw-MrieSupplyFault -Code 'TRANSPORT_CLOCK_OR_COMMIT_STRUCTURE_INVALID' }
    $handshake = $TransportRecord.entry_clock_handshake
    $marker = $handshake.marker
    $acceptance = $handshake.acceptance
    $commit = $TransportRecord.transport_terminal_commit
    Assert-MrieSupplyExactKeys -Record $handshake -Expected @(
        'acceptance','entry_consumption_exact','marker','status'
    ) -Code 'TRANSPORT_CLOCK_HANDSHAKE_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $marker -Expected @(
        'bytes','path','sha256','status','stopwatchElapsedMilliseconds'
    ) -Code 'TRANSPORT_CLOCK_MARKER_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $acceptance -Expected @(
        'bytes','path','sha256','stagingAdmissionElapsedMilliseconds','status'
    ) -Code 'TRANSPORT_CLOCK_ACCEPTANCE_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $commit -Expected @(
        'commit_semantics','final_path','pending_path','synchronous_operation_preemption',
        'terminal_commit_is_final_linearization'
    ) -Code 'TRANSPORT_TERMINAL_COMMIT_KEYS_INVALID'
    foreach ($value in @(
        $marker.bytes,$marker.stopwatchElapsedMilliseconds,$acceptance.bytes,
        $acceptance.stagingAdmissionElapsedMilliseconds
    )) { Assert-MrieExactInteger -Value $value }
    Assert-MrieSupplyExactBoolean -Value $handshake.entry_consumption_exact -Code 'TRANSPORT_CLOCK_HANDSHAKE_BOOLEAN_INVALID'
    Assert-MrieSupplyExactBoolean -Value $commit.synchronous_operation_preemption -Code 'TRANSPORT_TERMINAL_COMMIT_BOOLEAN_INVALID'
    Assert-MrieSupplyExactBoolean -Value $commit.terminal_commit_is_final_linearization -Code 'TRANSPORT_TERMINAL_COMMIT_BOOLEAN_INVALID'
    if (
        $handshake.status -cne 'EXACT_TWO_WAY_CLOCK_HANDSHAKE_COMMITTED' -or
        $handshake.entry_consumption_exact -ne $true -or
        $marker.status -cne 'ENTRY_CLOCK_STARTED_AND_OBSERVED_WITHIN_BOUND' -or
        [int64]$marker.bytes -ne [int64]$ClockEvidence.marker_identity.bytes -or
        $marker.path -cne [string]$ClockEvidence.marker_identity.path -or
        $marker.sha256 -cne [string]$ClockEvidence.marker_identity.sha256 -or
        [int64]$marker.stopwatchElapsedMilliseconds -lt 0 -or [int64]$marker.stopwatchElapsedMilliseconds -gt 30000 -or
        [int64]$marker.stopwatchElapsedMilliseconds -ne [int64]$ClockEvidence.marker_record.stopwatch_elapsed_milliseconds -or
        $acceptance.status -cne 'ENTRY_CLOCK_ACCEPTED_AND_ATOMICALLY_PUBLISHED' -or
        [int64]$acceptance.bytes -ne [int64]$ClockEvidence.acceptance_identity.bytes -or
        $acceptance.path -cne [string]$ClockEvidence.acceptance_identity.path -or
        $acceptance.sha256 -cne [string]$ClockEvidence.acceptance_identity.sha256 -or
        [int64]$acceptance.stagingAdmissionElapsedMilliseconds -ne [int64]$ClockEvidence.acceptance_identity.staging_admission_elapsed_milliseconds
    ) { Throw-MrieSupplyFault -Code 'TRANSPORT_CLOCK_HANDSHAKE_BINDING_INVALID' }
    $terminalPath = Get-MrieSupplyFullPath -LiteralPath $TransportTerminalPath
    $pendingPath = Get-MrieSupplyFullPath -LiteralPath ([string]$commit.pending_path)
    if (
        $TransportTerminalPath -cne $terminalPath -or
        $commit.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
        $commit.final_path -cne $terminalPath -or
        $pendingPath -cne ($terminalPath + '.pending') -or
        [string]$commit.pending_path -cne $pendingPath -or
        $commit.synchronous_operation_preemption -ne $false -or
        $commit.terminal_commit_is_final_linearization -ne $true -or
        [IO.File]::Exists($pendingPath) -or [IO.Directory]::Exists($pendingPath)
    ) { Throw-MrieSupplyFault -Code 'TRANSPORT_TERMINAL_COMMIT_BINDING_INVALID' }
}

function Write-MrieSupplyEvidenceRecord {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Record
    )
    $bytes = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $Record -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    Write-MrieSupplyCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $LiteralPath -Bytes $bytes -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    return [ordered]@{ byte_count = [int64]$bytes.Length; path = $LiteralPath; sha256 = Get-MrieSupplySha256 -Bytes $bytes }
}

function Write-MrieCpythonSupplyTerminal {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Record,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [ValidateSet('NONE','BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION','AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK')]
        [string]$SyntheticFailureStage = 'NONE'
    )
    # canonical -> create-once -> durable flush -> final readback -> sha256.
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SUPPLY_TERMINAL_CONSTRUCTION'
    if ($SyntheticFailureStage -ceq 'BEFORE_TERMINAL_CONSTRUCTION') {
        Throw-MrieSupplyFault -Code 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_BEFORE_TERMINAL_CONSTRUCTION'
    }
    $canonical = ConvertTo-MrieSupplyCanonicalJsonBytes -Value $Record -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    if ($SyntheticFailureStage -ceq 'BEFORE_TERMINAL_PUBLICATION') {
        Throw-MrieSupplyFault -Code 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_BEFORE_TERMINAL_PUBLICATION'
    }
    Write-MrieSupplyCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $TerminalPath -Bytes $canonical -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    if ($SyntheticFailureStage -ceq 'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK') {
        Throw-MrieSupplyFault -Code 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK'
    }
    $terminalReadbackInfo = [IO.FileInfo]::new($TerminalPath)
    if (-not $terminalReadbackInfo.Exists -or $terminalReadbackInfo.Length -ne $canonical.Length -or $terminalReadbackInfo.Length -gt $script:MrieSupplyMaximumEvidenceBytes) {
        Throw-MrieSupplyFault -Code "SUPPLY_TERMINAL_READBACK_PRE_SIZE_MISMATCH"
    }
    $readback = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "SUPPLY_TERMINAL_FINAL_READBACK"
    $terminalSha256 = Get-MrieSupplySha256 -Bytes $readback
    if ($readback.Length -ne $canonical.Length -or $terminalSha256 -cne (Get-MrieSupplySha256 -Bytes $canonical)) {
        Throw-MrieSupplyFault -Code "SUPPLY_TERMINAL_FINAL_READBACK_MISSING_MISMATCH_OR_UNCERTAIN"
    }
    if ($SyntheticFailureStage -ceq 'AFTER_TERMINAL_FINAL_READBACK') {
        Throw-MrieSupplyFault -Code 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_TERMINAL_FINAL_READBACK'
    }
    return [ordered]@{
        terminal_byte_count = [int64]$readback.Length
        terminal_path = $TerminalPath
        terminal_sha256 = $terminalSha256
    }
}

function Get-MrieSupplyCommittedTerminalResult {
    param(
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context
    )
    if (-not [IO.File]::Exists($TerminalPath)) { return $null }
    try {
        $info = [IO.FileInfo]::new($TerminalPath)
        if ($info.Length -le 0 -or $info.Length -gt $script:MrieSupplyMaximumEvidenceBytes) { return $null }
        $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage "SUPPLY_COMMITTED_TERMINAL_READBACK"
        if ($bytes.Length -ne $info.Length) { return $null }
        $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
        $expectedStatus = ([string]$Context.mode) + '_CANDIDATE'
        if (
            $record -isnot [Collections.IDictionary] -or
            $record.schema_version -cne $script:MrieSupplyTerminalSchema -or
            $record.status -cne $expectedStatus -or
            $record.mode -cne $Context.mode -or
            $record.action_id -cne $Context.action_id -or
            [int64]$record.attempt_count -ne [int64]$Context.attempt_count
        ) { return $null }
        return [ordered]@{
            activated_candidate_base_container = [string]$record.activated_candidate_base_container
            activated_candidate_content_sha256 = [string]$record.activated_candidate_content_sha256
            postcommit_reconciliation = 'EXISTING_TERMINAL_FINAL_READBACK_COMMIT_WINS'
            status = $expectedStatus
            terminal_byte_count = [int64]$bytes.Length
            terminal_path = $TerminalPath
            terminal_sha256 = Get-MrieSupplySha256 -Bytes $bytes
        }
    }
    catch { return $null }
}

function Publish-MrieSupplyFailureTerminalPreservingPrimary {
    param([string]$ProjectRoot, [string]$TerminalPath, [System.Collections.IDictionary]$Record)
    try {
        if (-not [IO.File]::Exists($TerminalPath)) {
            $null = Write-MrieCpythonSupplyTerminal -ProjectRoot $ProjectRoot -TerminalPath $TerminalPath -Record $Record -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds)
        }
        return $null
    }
    catch {
        # Secondary terminalization failure is deliberately not thrown; the
        # interrupt, cancellation, or original primary exception retains precedence.
        return [string]$_.Exception.Message
    }
}

function Resolve-MrieSupplyStaleTerminalPreservingPrimary {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][string]$TerminalPath
    )
    if (-not [IO.File]::Exists($TerminalPath)) { return $null }
    $destination = [IO.Path]::Combine([string]$Context.quarantine_root, 'stale-uncommitted-supply-terminal.json')
    $record = [ordered]@{
        disposition = 'UNRESOLVED_STALE_TERMINAL__NO_PASS'
        original_path = $TerminalPath
        quarantine_path = $destination
        secondary_error = $null
    }
    try {
        Assert-MrieSupplyNoReparseChain -Root ([string]$Context.project_root) -Candidate $TerminalPath -LeafMayBeAbsent $false
        $before = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage 'SUPPLY_STALE_TERMINAL_BEFORE_QUARANTINE_READ'
        $record.Add('byte_count', [int64]$before.Length)
        $record.Add('sha256', (Get-MrieSupplySha256 -Bytes $before))
        if ([IO.File]::Exists($destination) -or [IO.Directory]::Exists($destination)) { Throw-MrieSupplyFault -Code 'SUPPLY_STALE_TERMINAL_QUARANTINE_COLLISION' }
        [IO.File]::Move($TerminalPath, $destination)
        $after = Read-MrieSupplyBoundedFileBytes -LiteralPath $destination -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage 'SUPPLY_STALE_TERMINAL_AFTER_QUARANTINE_READ'
        if ($after.Length -ne $before.Length -or (Get-MrieSupplySha256 -Bytes $after) -cne [string]$record.sha256) {
            Throw-MrieSupplyFault -Code 'SUPPLY_STALE_TERMINAL_QUARANTINE_READBACK_DRIFT'
        }
        $record.disposition = 'QUARANTINED_UNCOMMITTED_SUPPLY_TERMINAL__NOT_A_PASS'
    }
    catch {
        $record.secondary_error = [string]$_.Exception.Message
        if ([IO.File]::Exists($TerminalPath) -and -not [IO.File]::Exists($destination)) {
            $record.disposition = 'FAIL_CLOSED_TERMINAL_PATH_OCCUPIED_BY_RETAINED_STALE_EVIDENCE__NOT_A_PASS'
        }
        elseif (-not [IO.File]::Exists($TerminalPath) -and [IO.File]::Exists($destination)) {
            $record.disposition = 'QUARANTINED_AFTER_INTERRUPTED_MOVE__FINAL_READBACK_UNCERTAIN__NOT_A_PASS'
        }
        else { $record.disposition = 'STALE_TERMINAL_MOVE_AMBIGUOUS__NO_PASS' }
    }
    $identity = $null
    try {
        $identity = Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'supply-stale-terminal-disposition.json')) -Record $record
    }
    catch { $record.secondary_error = $(if ($null -eq $record.secondary_error) { [string]$_.Exception.Message } else { [string]$record.secondary_error + ' | ' + [string]$_.Exception.Message }) }
    return [ordered]@{ evidence_identity = $identity; record = $record }
}

function Open-MrieCpythonSourceAdapter {
    param(
        [Parameter(Mandatory = $true)][string]$Mode,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Adapter,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    # The source_route and source_object are exact, create-once, non-reparse
    # bindings; there is no ambient source selection.
    $intakePath = [IO.Path]::Combine([string]$Context.temp_root, 'source-archive.zip')
    $result = Invoke-MrieSupplySourceAdapter -Mode $Mode -Adapter $Adapter -Context $Context -ProjectRoot ([string]$Context.project_root) -IntakePath $intakePath -DeadlineUtcTicks $DeadlineUtcTicks
    $result.Add('intake_path', $intakePath)
    $result.Add('source_route', [string]$Adapter.adapter_kind)
    $result.Add('source_object', [string]$Adapter.source_object_id)
    $result.Add('source_byte_count', [int64]$Adapter.expected_archive_byte_count)
    $result.Add('source_sha256', [string]$Adapter.expected_archive_sha256)
    return $result
}

function Resolve-MrieCpythonPackageFormAndProvenance {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Adapter
    )
    if ($Catalog.package_form -cne 'ORDINARY_SINGLE_VOLUME_UNENCRYPTED_CLASSIC_ZIP32') { Throw-MrieSupplyFault -Code "PACKAGE_FORM_CONFLICT_REFUSAL" }
    $provenance = [string]$Adapter.provenance_disposition
    if ($provenance -cin @('UNKNOWN','PENDING_EXACT_FREEZE')) { Throw-MrieSupplyFault -Code "PROVENANCE_CONFLICT_REFUSAL" }
    return [ordered]@{
        archive_byte_count = [int64]$Catalog.archive_byte_count
        archive_sha256 = [string]$Catalog.archive_sha256
        package_form = [string]$Catalog.package_form
        provenance = $provenance
        provenance_evidence_byte_count = [int64]$Adapter.provenance_evidence_byte_count
        provenance_evidence_kind = [string]$Adapter.provenance_evidence_kind
        provenance_evidence_path = [string]$Adapter.provenance_evidence_path
        provenance_evidence_sha256 = [string]$Adapter.provenance_evidence_sha256
    }
}

function Expand-MrieCpythonArchiveBounded {
    param(
        [Parameter(Mandatory = $true)][byte[]]$ArchiveBytes,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $projectRoot = [string]$Context.project_root
    $stagingRoot = [string]$Context.staging_root
    $archiveStagedRoot = [IO.Path]::Combine($stagingRoot, 'archive-staged')
    $activatedParent = [IO.Path]::Combine($stagingRoot, 'activated-candidate')
    $baseContainer = [IO.Path]::Combine($activatedParent, '_base')
    $activatedRoot = [IO.Path]::Combine($baseContainer, 'cpython-3.12.10-amd64')
    # Both extraction trees are fully path-budgeted before staging_root or any
    # other extraction path is created.
    Assert-MrieSupplyExtractionDestinationsPreflight -Catalog $Catalog -DestinationRoot $archiveStagedRoot -OmitPythonPth $false
    Assert-MrieSupplyExtractionDestinationsPreflight -Catalog $Catalog -DestinationRoot $activatedRoot -OmitPythonPth $true
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $stagingRoot
    Expand-MrieSupplyZipCatalog -ArchiveBytes $ArchiveBytes -Catalog $Catalog -ProjectRoot $projectRoot -DestinationRoot $archiveStagedRoot -OmitPythonPth $false -DeadlineUtcTicks $DeadlineUtcTicks
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $activatedParent
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $baseContainer
    # python312._pth is the SOLE_PERMITTED_ARCHIVE_TO_ACTIVATED_OMISSION;
    # no other omission, rewrite, rename, substitution, package manager,
    # installer, resolver, build-isolation, sitecustomize, usercustomize, or .pth is permitted.
    Expand-MrieSupplyZipCatalog -ArchiveBytes $ArchiveBytes -Catalog $Catalog -ProjectRoot $projectRoot -DestinationRoot $activatedRoot -OmitPythonPth $true -DeadlineUtcTicks $DeadlineUtcTicks
    return [ordered]@{
        activated_base_container = $baseContainer
        activated_root = $activatedRoot
        archive_staged_root = $archiveStagedRoot
    }
}

function Get-MrieCpythonArchiveInventory {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Catalog)
    $members = [Collections.Generic.List[object]]::new()
    foreach ($entry in $Catalog.entries) {
        $members.Add([ordered]@{
            byte_count = [int64]$entry.uncompressed_size
            central_extra_sha256 = [string]$entry.central_extra_sha256
            compressed_byte_count = [int64]$entry.compressed_size
            compression_method = [int64]$entry.compression_method
            crc32 = [string]$entry.crc32
            data_offset = [int64]$entry.data_offset
            dos_date = [int64]$entry.dos_date
            dos_time = [int64]$entry.dos_time
            external_attributes = [string]$entry.external_attributes
            flags = [int64]$entry.flags
            internal_attributes = [int64]$entry.internal_attributes
            local_header_offset = [int64]$entry.local_header_offset
            name_bytes_sha256 = [string]$entry.name_bytes_sha256
            normalized_relative_path = [string]$entry.normalized_path
            sha256 = $entry.uncompressed_sha256
            sha256_basis = $(if ([bool]$entry.is_directory) { 'SHA256_UTF8_DIRECTORY_PATH_V1' } else { 'SHA256_UNCOMPRESSED_MEMBER_BYTES' })
            type = $(if ([bool]$entry.is_directory) { 'DIRECTORY' } else { 'FILE' })
            version_made_by = [int64]$entry.version_made_by
            version_needed = [int64]$entry.version_needed
        })
    }
    foreach ($implicitDirectory in $Catalog.implicit_directories) {
        $members.Add([ordered]@{
            byte_count = [int64]0
            central_extra_sha256 = $null
            compressed_byte_count = [int64]0
            compression_method = $null
            crc32 = $null
            data_offset = $null
            dos_date = $null
            dos_time = $null
            external_attributes = $null
            flags = $null
            internal_attributes = $null
            is_implicit_parent = $true
            local_header_offset = $null
            name_bytes_sha256 = $null
            normalized_relative_path = [string]$implicitDirectory
            sha256 = Get-MrieSupplyDirectoryIdentitySha256 -NormalizedRelativePath ([string]$implicitDirectory)
            sha256_basis = 'SHA256_UTF8_DIRECTORY_PATH_V1'
            type = 'DIRECTORY'
            version_made_by = $null
            version_needed = $null
        })
    }
    $memberByPath = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    $memberPaths = [Collections.Generic.List[string]]::new()
    foreach ($member in $members) {
        $memberPath = [string]$member.normalized_relative_path
        if ($memberByPath.ContainsKey($memberPath)) { Throw-MrieSupplyFault -Code "ARCHIVE_INVENTORY_PATH_COLLISION" }
        $memberByPath.Add($memberPath, $member)
        $memberPaths.Add($memberPath)
    }
    [string[]]$sortedMemberPaths = $memberPaths.ToArray()
    [Array]::Sort($sortedMemberPaths, [StringComparer]::Ordinal)
    $orderedMembers = [Collections.Generic.List[object]]::new()
    foreach ($memberPath in $sortedMemberPaths) { $orderedMembers.Add($memberByPath[$memberPath]) }
    return [ordered]@{
        archive_member_inventory = @($orderedMembers.ToArray())
        canonical_root_identity = [string]$Catalog.archive_sha256
        directory_count = [int64]$Catalog.directory_count
        file_count = [int64]$Catalog.file_count
        schema_version = 'mrie.phase3d_cpython_archive_inventory.v1'
        total_bytes = [int64]$Catalog.expanded_byte_count
    }
}

function Get-MrieCpythonStagedInventory {
    param([string]$ProjectRoot, [string]$InventoryRoot, [int64]$DeadlineUtcTicks, [string]$Kind)
    $inventory = Get-MrieSupplyTreeInventory -ProjectRoot $ProjectRoot -InventoryRoot $InventoryRoot -DeadlineUtcTicks $DeadlineUtcTicks
    return [ordered]@{
        binding = $inventory
        canonical_root_identity = [string]$inventory.sha256
        inventory_kind = $Kind
        link_count = 'DIRECT_REGULAR_SINGLE_LINK_PROVIDER_LINKTYPE_EMPTY_PROVED'
        staged_inventory = $inventory.record
        total_bytes = [int64]$inventory.record.aggregate_byte_count
    }
}

function Get-MrieCpythonPeClosureInventory {
    param([string]$ProjectRoot, [string]$ActivatedRoot, [int64]$DeadlineUtcTicks)
    # Complete bounded AMD64 PE32+ import closure and version resources are
    # reconciled; every non-system dependency must resolve within the accepted base.
    return Get-MrieSupplyPeClosure -ProjectRoot $ProjectRoot -ActivatedRoot $ActivatedRoot -DeadlineUtcTicks $DeadlineUtcTicks
}

function Get-MrieSupplyDeadlineFromContext {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context)
    if ($script:MrieSupplyActiveStopwatch -ne $Context.stopwatch) {
        Throw-MrieSupplyFault -Code "MONOTONIC_STOPWATCH_BINDING_MISMATCH"
    }
    Assert-MrieSupplyDeadline -DeadlineUtcTicks $script:MrieSupplyWorkDeadlineElapsedMilliseconds -Stage "WORK_BUDGET"
    return [int64]$script:MrieSupplyWorkDeadlineElapsedMilliseconds
}

function Get-MrieSupplyAcceptedActionNamespace {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$ModeSlug,
        [Parameter(Mandatory = $true)][string]$ActionId,
        [Parameter(Mandatory = $true)][int64]$AttemptCount
    )
    Assert-MrieSupplyActionId -Value $ActionId
    if ($ModeSlug -cnotin @('synthetic-rehearsal','preactivation-supply')) { Throw-MrieSupplyFault -Code "ACCEPTED_NAMESPACE_MODE_REFUSED" }
    if ($AttemptCount -lt 1 -or $AttemptCount -gt 999999) { Throw-MrieSupplyFault -Code "ACCEPTED_NAMESPACE_ATTEMPT_REFUSED" }
    $attemptName = 'attempt-{0:D6}' -f $AttemptCount
    $namespaceRoot = [IO.Path]::Combine($ProjectRoot, 'reports', 'phase3d-cpython-supply-bootstrap')
    $actionRoot = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($namespaceRoot, 'actions', $ModeSlug, $ActionId, $attemptName))
    $evidenceRoot = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($actionRoot, 'evidence'))
    $acceptancePath = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($namespaceRoot, 'acceptances', $ModeSlug, $ActionId, $attemptName, 'acceptance.json'))
    return [ordered]@{
        acceptance_path = $acceptancePath
        action_root = $actionRoot
        bootstrap_terminal_path = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'bootstrap-terminal.json'))
        candidate_base_container = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($actionRoot, 'staging', 'activated-candidate', '_base'))
        inner_terminal_path = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'supply-terminal.json'))
        synthetic_failure_suite_path = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'synthetic-full-failure-suite.json'))
        transport_terminal_path = Get-MrieSupplyFullPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'transport-terminal.json'))
    }
}

function Assert-MrieSupplyAcceptedRehearsalBinding {
    param([string]$Mode, $Binding, [System.Collections.IDictionary]$Context, [int64]$DeadlineUtcTicks)
    $ProjectRoot = [string]$Context.project_root
    if ($Mode -ceq 'SYNTHETIC_REHEARSAL') {
        if ($null -ne $Binding) { Throw-MrieSupplyFault -Code "SYNTHETIC_MODE_MUST_NOT_CARRY_REHEARSAL_ACCEPTANCE" }
        return $null
    }
    if ($Binding -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code "PREACTIVATION_ACCEPTED_REHEARSAL_REQUIRED" }
    Assert-MrieSupplyExactKeys -Record $Binding -Expected @(
        'acceptance_evidence_path','acceptance_evidence_sha256','accepted_status','action_id',
        'activation_executor_sha256','attempt_count','bootstrap_terminal_path','bootstrap_terminal_sha256',
        'entrypoint_sha256',
        'plan_sha256','supply_executor_sha256','supply_terminal_path','supply_terminal_sha256',
        'synthetic_failure_suite_path','synthetic_failure_suite_sha256','transport_source_sha256',
        'transport_terminal_path','transport_terminal_sha256'
    ) -Code "ACCEPTED_REHEARSAL_BINDING_KEYS_INVALID"
    if ($Binding.accepted_status -cne 'ACCEPTED_SYNTHETIC_REHEARSAL') { Throw-MrieSupplyFault -Code "SYNTHETIC_REHEARSAL_NOT_ACCEPTED" }
    Assert-MrieSupplyActionId -Value $Binding.action_id
    Assert-MrieExactInteger -Value $Binding.attempt_count
    foreach ($key in @(
        'acceptance_evidence_sha256','activation_executor_sha256','bootstrap_terminal_sha256','entrypoint_sha256','plan_sha256',
        'supply_executor_sha256','supply_terminal_sha256','synthetic_failure_suite_sha256',
        'transport_source_sha256','transport_terminal_sha256'
    )) { Assert-MrieSupplySha256Text -Value $Binding[$key] -Code "ACCEPTED_REHEARSAL_HASH_INVALID" }
    if (
        $Binding.supply_executor_sha256 -cne $Context.supply_executor_sha256 -or
        $Binding.activation_executor_sha256 -cne $Context.activation_executor_sha256 -or
        $Binding.entrypoint_sha256 -cne $Context.entrypoint_sha256 -or
        $Binding.transport_source_sha256 -cne $Context.transport_source_sha256
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_CURRENT_CODE_IDENTITY_MISMATCH" }
    $namespace = Get-MrieSupplyAcceptedActionNamespace -ProjectRoot $ProjectRoot -ModeSlug 'synthetic-rehearsal' -ActionId ([string]$Binding.action_id) -AttemptCount ([int64]$Binding.attempt_count)
    $terminalPath = Get-MrieCanonicalPath -LiteralPath ([string]$Binding.supply_terminal_path)
    $bootstrapPath = Get-MrieCanonicalPath -LiteralPath ([string]$Binding.bootstrap_terminal_path)
    $transportPath = Get-MrieCanonicalPath -LiteralPath ([string]$Binding.transport_terminal_path)
    $acceptancePath = Get-MrieCanonicalPath -LiteralPath ([string]$Binding.acceptance_evidence_path)
    $failureSuitePath = Get-MrieCanonicalPath -LiteralPath ([string]$Binding.synthetic_failure_suite_path)
    if (
        $terminalPath -cne [string]$namespace.inner_terminal_path -or
        $bootstrapPath -cne [string]$namespace.bootstrap_terminal_path -or
        $transportPath -cne [string]$namespace.transport_terminal_path -or
        $acceptancePath -cne [string]$namespace.acceptance_path -or
        $failureSuitePath -cne [string]$namespace.synthetic_failure_suite_path
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_EXACT_NAMESPACE_MISMATCH" }
    foreach ($path in @($terminalPath,$bootstrapPath,$transportPath,$acceptancePath,$failureSuitePath)) { Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $path }
    $terminal = Get-MrieSupplyFileRecord -LiteralPath $terminalPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_INNER_TERMINAL_DIRECT_FILE'
    $bootstrap = Get-MrieSupplyFileRecord -LiteralPath $bootstrapPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_DIRECT_FILE'
    $transport = Get-MrieSupplyFileRecord -LiteralPath $transportPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_DIRECT_FILE'
    $acceptance = Get-MrieSupplyFileRecord -LiteralPath $acceptancePath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_DECISION_DIRECT_FILE'
    $failureSuite = Get-MrieSupplyFileRecord -LiteralPath $failureSuitePath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_DIRECT_FILE'
    if (
        $terminal.sha256 -cne $Binding.supply_terminal_sha256 -or
        $bootstrap.sha256 -cne $Binding.bootstrap_terminal_sha256 -or
        $transport.sha256 -cne $Binding.transport_terminal_sha256 -or
        $acceptance.sha256 -cne $Binding.acceptance_evidence_sha256 -or
        $failureSuite.sha256 -cne $Binding.synthetic_failure_suite_sha256
    ) {
        Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_FILE_IDENTITY_DRIFT"
    }
    $terminalRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $terminalPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_REHEARSAL_TERMINAL_READ") -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    $bootstrapRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $bootstrapPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_READ") -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    $transportRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $transportPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_READ") -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    $acceptanceRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $acceptancePath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_REHEARSAL_DECISION_READ") -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    $failureSuiteRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $failureSuitePath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_READ") -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    foreach ($record in @($terminalRecord,$bootstrapRecord,$transportRecord,$acceptanceRecord,$failureSuiteRecord)) {
        if ($record -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_RECORD_STRUCTURE_INVALID' }
    }
    if (
        $terminalRecord.synthetic_failure_suite_identity -isnot [Collections.IDictionary] -or
        $terminalRecord.disposable_activation_proof -isnot [Collections.IDictionary] -or
        $terminalRecord.entry_clock_marker -isnot [Collections.IDictionary] -or
        $terminalRecord.entry_clock_acceptance -isnot [Collections.IDictionary] -or
        $bootstrapRecord.entry_clock_marker -isnot [Collections.IDictionary] -or
        $bootstrapRecord.entry_clock_acceptance -isnot [Collections.IDictionary] -or
        $bootstrapRecord.executor_result -isnot [Collections.IDictionary] -or
        $failureSuiteRecord.code_identities -isnot [Collections.IDictionary] -or
        $failureSuiteRecord.supply_stage_failure_matrix_identity -isnot [Collections.IDictionary] -or
        $failureSuiteRecord.disposable_activation_failure_matrix_identity -isnot [Collections.IDictionary]
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_NESTED_RECORD_STRUCTURE_INVALID' }
    $acceptedClockContext = [ordered]@{
        action_id = [string]$Binding.action_id
        attempt_count = [int64]$Binding.attempt_count
        entry_clock_acceptance = $terminalRecord.entry_clock_acceptance
        entry_clock_marker = $terminalRecord.entry_clock_marker
        entrypoint_sha256 = [string]$Binding.entrypoint_sha256
        evidence_root = [IO.Path]::GetDirectoryName($terminalPath)
        mode = 'SYNTHETIC_REHEARSAL'
        plan_sha256 = [string]$Binding.plan_sha256
        project_root = $ProjectRoot
        transport_source_sha256 = [string]$Binding.transport_source_sha256
    }
    $acceptedClockEvidence = Assert-MrieSupplyEntryClockEvidenceBinding -Context $acceptedClockContext -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieSupplyClockIdentityEqual -Actual $bootstrapRecord.entry_clock_marker -Expected $acceptedClockEvidence.marker_identity -Code 'ACCEPTED_REHEARSAL_BOOTSTRAP_CLOCK_MARKER_MISMATCH'
    Assert-MrieSupplyClockIdentityEqual -Actual $bootstrapRecord.entry_clock_acceptance -Expected $acceptedClockEvidence.acceptance_identity -Code 'ACCEPTED_REHEARSAL_BOOTSTRAP_CLOCK_ACCEPTANCE_MISMATCH'
    if (
        $terminalRecord.schema_version -cne $script:MrieSupplyTerminalSchema -or
        $terminalRecord.mode -cne 'SYNTHETIC_REHEARSAL' -or
        $terminalRecord.status -cne 'SYNTHETIC_REHEARSAL_CANDIDATE' -or
        $terminalRecord.action_id -cne $Binding.action_id -or
        [int64]$terminalRecord.attempt_count -ne [int64]$Binding.attempt_count -or
        $terminalRecord.synthetic_failure_suite_identity.path -cne $failureSuitePath -or
        $terminalRecord.synthetic_failure_suite_identity.sha256 -cne $Binding.synthetic_failure_suite_sha256
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_TERMINAL_BINDING_MISMATCH" }
    if (
        $failureSuiteRecord.schema_version -cne 'mrie.phase3d_cpython_synthetic_failure_suite.v1' -or
        $failureSuiteRecord.status -cne 'SYNTHETIC_FULL_FAILURE_SUITE_CANDIDATE' -or
        $failureSuiteRecord.matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1' -or
        $failureSuiteRecord.action_id -cne $Binding.action_id -or
        [int64]$failureSuiteRecord.attempt_count -ne [int64]$Binding.attempt_count
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_SEMANTIC_MISMATCH" }
    Assert-MrieSupplyExactKeys -Record $failureSuiteRecord -Expected @(
        'action_id','activation_terminal_failure_seams','attempt_count','code_identities',
        'disposable_activation_failure_matrix_identity','matrix_profile','schema_version','status',
        'supply_late_failure_seams','supply_stage_failure_matrix_identity','supply_terminal_failure_seams',
        'terminal_claim_boundary'
    ) -Code 'ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_KEYS_INVALID'
    Assert-MrieSupplyExactKeys -Record $failureSuiteRecord.code_identities -Expected @(
        'activation_executor_sha256','entrypoint_sha256','supply_executor_sha256','transport_source_sha256'
    ) -Code 'ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_CODE_KEYS_INVALID'
    if (
        $failureSuiteRecord.code_identities.activation_executor_sha256 -cne $Binding.activation_executor_sha256 -or
        $failureSuiteRecord.code_identities.entrypoint_sha256 -cne $Binding.entrypoint_sha256 -or
        $failureSuiteRecord.code_identities.supply_executor_sha256 -cne $Binding.supply_executor_sha256 -or
        $failureSuiteRecord.code_identities.transport_source_sha256 -cne $Binding.transport_source_sha256 -or
        $failureSuiteRecord.terminal_claim_boundary -cne 'NO_PASS_OR_ACCEPTANCE__DURABLE_CANDIDATE_RECORD_ONLY'
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SYNTHETIC_FAILURE_SUITE_CODE_BINDING_MISMATCH' }
    Assert-MrieSupplyExactStringSequence -Actual $failureSuiteRecord.activation_terminal_failure_seams -Expected @(
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
    ) -Code 'ACCEPTED_REHEARSAL_ACTIVATION_TERMINAL_FAILURE_SEAMS_INCOMPLETE'
    Assert-MrieSupplyExactStringSequence -Actual $failureSuiteRecord.supply_late_failure_seams -Expected @(
        'AFTER_DISPOSABLE_PROOF_HANDOFF'
    ) -Code 'ACCEPTED_REHEARSAL_SUPPLY_LATE_FAILURE_SEAMS_INCOMPLETE'
    Assert-MrieSupplyExactStringSequence -Actual $failureSuiteRecord.supply_terminal_failure_seams -Expected @(
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
    ) -Code 'ACCEPTED_REHEARSAL_SUPPLY_TERMINAL_FAILURE_SEAMS_INCOMPLETE'
    $supplyMatrixPath = Get-MrieCanonicalPath -LiteralPath ([string]$failureSuiteRecord.supply_stage_failure_matrix_identity.path)
    $activationMatrixPath = Get-MrieCanonicalPath -LiteralPath ([string]$failureSuiteRecord.disposable_activation_failure_matrix_identity.path)
    if (
        $supplyMatrixPath -cne [IO.Path]::Combine([IO.Path]::GetDirectoryName($terminalPath), 'synthetic-supply-stage-failure-matrix.json') -or
        $activationMatrixPath -cne [string]$terminalRecord.disposable_activation_proof.failure_matrix_path -or
        $failureSuiteRecord.disposable_activation_failure_matrix_identity.sha256 -cne $terminalRecord.disposable_activation_proof.failure_matrix_sha256
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_FAILURE_MATRIX_PATH_BINDING_MISMATCH' }
    foreach ($path in @($supplyMatrixPath,$activationMatrixPath)) { Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $path }
    $supplyMatrixIdentity = Get-MrieSupplyFileRecord -LiteralPath $supplyMatrixPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_MATRIX_DIRECT_FILE'
    $activationMatrixIdentity = Get-MrieSupplyFileRecord -LiteralPath $activationMatrixPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_MATRIX_DIRECT_FILE'
    if (
        $supplyMatrixIdentity.sha256 -cne $failureSuiteRecord.supply_stage_failure_matrix_identity.sha256 -or
        $activationMatrixIdentity.sha256 -cne $failureSuiteRecord.disposable_activation_failure_matrix_identity.sha256
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_FAILURE_MATRIX_IDENTITY_DRIFT' }
    $supplyMatrixBound = [ordered]@{
        identity = $supplyMatrixIdentity
        record = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $supplyMatrixPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_MATRIX_READ') -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    }
    $activationMatrixBound = [ordered]@{
        identity = $activationMatrixIdentity
        record = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $activationMatrixPath -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_MATRIX_READ') -MaximumBytes $script:MrieSupplyMaximumEvidenceBytes
    }
    if (
        $supplyMatrixBound.record -isnot [Collections.IDictionary] -or
        $activationMatrixBound.record -isnot [Collections.IDictionary] -or
        $supplyMatrixBound.record.scenarios -isnot [Collections.IList] -or
        $activationMatrixBound.record.scenarios -isnot [Collections.IList] -or
        $activationMatrixBound.record.shared_canonical_path_scenarios -isnot [Collections.IList]
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_FAILURE_MATRIX_STRUCTURE_INVALID' }
    Assert-MrieSupplyExactKeys -Record $supplyMatrixBound.record -Expected @(
        'action_id','attempt_count','matrix_profile','scenario_count','scenarios','schema_version','status'
    ) -Code 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_MATRIX_KEYS_INVALID'
    Assert-MrieExactInteger -Value $supplyMatrixBound.record.attempt_count
    Assert-MrieExactInteger -Value $supplyMatrixBound.record.scenario_count
    if (
        $supplyMatrixBound.record.schema_version -cne 'mrie.phase3d_cpython_supply_stage_failure_matrix.v1' -or
        $supplyMatrixBound.record.status -cne 'SUPPLY_STAGE_FAILURE_MATRIX_CANDIDATE' -or
        $supplyMatrixBound.record.matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1' -or
        $supplyMatrixBound.record.action_id -cne $Binding.action_id -or
        [int64]$supplyMatrixBound.record.attempt_count -ne [int64]$Binding.attempt_count -or
        [int64]$supplyMatrixBound.record.scenario_count -ne 8
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_MATRIX_SEMANTIC_MISMATCH' }
    $supplyScenarioNames = [Collections.Generic.List[string]]::new()
    foreach ($scenario in @($supplyMatrixBound.record.scenarios)) {
        if ($scenario -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_SCENARIO_STRUCTURE_INVALID' }
        $supplyScenarioNames.Add([string]$scenario.scenario)
    }
    Assert-MrieSupplyExactStringSequence -Actual $supplyScenarioNames.ToArray() -Expected @(
        'SOURCE_INTAKE_INTERRUPTION','ARCHIVE_CATALOG_INTERRUPTION','STAGED_EXTRACTION_INTERRUPTION',
        'DISPOSABLE_PROOF_HANDOFF_INTERRUPTION','SUPPLY_TERMINAL_BEFORE_CONSTRUCTION',
        'SUPPLY_TERMINAL_BEFORE_PUBLICATION','SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK',
        'SUPPLY_TERMINAL_AFTER_FINAL_READBACK'
    ) -Code 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_SCENARIOS_INCOMPLETE'
    $expectedSupplyScenarioFaults = @{
        SOURCE_INTAKE_INTERRUPTION = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_SOURCE_INTAKE'
        ARCHIVE_CATALOG_INTERRUPTION = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_ARCHIVE_CATALOG'
        STAGED_EXTRACTION_INTERRUPTION = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_STAGED_EXTRACTION'
        DISPOSABLE_PROOF_HANDOFF_INTERRUPTION = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_DISPOSABLE_PROOF_HANDOFF'
        SUPPLY_TERMINAL_BEFORE_CONSTRUCTION = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_BEFORE_TERMINAL_CONSTRUCTION'
        SUPPLY_TERMINAL_BEFORE_PUBLICATION = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_BEFORE_TERMINAL_PUBLICATION'
        SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK'
        SUPPLY_TERMINAL_AFTER_FINAL_READBACK = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_TERMINAL_FINAL_READBACK'
    }
    foreach ($scenario in @($supplyMatrixBound.record.scenarios)) {
        if (
            $scenario.status -cne 'FAILURE_SEAM_REACHED_AND_RETAINED' -or
            $scenario.controlled_fault -cne $expectedSupplyScenarioFaults[[string]$scenario.scenario]
        ) {
            Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SUPPLY_FAILURE_SCENARIO_RESULT_INVALID'
        }
        if ([string]$scenario.scenario -cin @('SUPPLY_TERMINAL_BEFORE_CONSTRUCTION','SUPPLY_TERMINAL_BEFORE_PUBLICATION')) {
            Assert-MrieSupplyExactBoolean -Value $scenario.durable_candidate_reconciled -Code 'ACCEPTED_REHEARSAL_SUPPLY_PREPUBLICATION_BOOLEAN_INVALID'
            if ($scenario.durable_candidate_reconciled -ne $false -or $scenario.terminal_file_disposition -cne 'TERMINAL_ABSENT_BEFORE_PUBLICATION') {
                Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SUPPLY_PREPUBLICATION_SCENARIO_RESULT_INVALID'
            }
        }
        elseif ([string]$scenario.scenario -cin @('SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK','SUPPLY_TERMINAL_AFTER_FINAL_READBACK')) {
            Assert-MrieSupplyExactBoolean -Value $scenario.durable_candidate_reconciled -Code 'ACCEPTED_REHEARSAL_SUPPLY_POSTPUBLICATION_BOOLEAN_INVALID'
            if ($scenario.durable_candidate_reconciled -ne $true -or $scenario.terminal_file_disposition -cne 'DURABLE_CANDIDATE_COMMIT_RECONCILED') {
                Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SUPPLY_POSTPUBLICATION_SCENARIO_RESULT_INVALID'
            }
        }
    }
    Assert-MrieSupplyExactKeys -Record $activationMatrixBound.record -Expected @(
        'action_id','attempt_count','candidate_content_sha256','matrix_profile','scenario_count','scenarios',
        'schema_version','shared_canonical_path_function','shared_canonical_path_scenario_count',
        'shared_canonical_path_scenarios','status'
    ) -Code 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_MATRIX_KEYS_INVALID'
    Assert-MrieExactInteger -Value $activationMatrixBound.record.attempt_count
    Assert-MrieExactInteger -Value $activationMatrixBound.record.scenario_count
    Assert-MrieExactInteger -Value $activationMatrixBound.record.shared_canonical_path_scenario_count
    if (
        $activationMatrixBound.record.schema_version -cne 'mrie.phase3d_cpython_disposable_activation_matrix.v1' -or
        $activationMatrixBound.record.status -cne 'DISPOSABLE_ACTIVATION_FAILURE_MATRIX_CANDIDATE' -or
        $activationMatrixBound.record.matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1' -or
        $activationMatrixBound.record.action_id -cne $Binding.action_id -or
        [int64]$activationMatrixBound.record.attempt_count -ne [int64]$Binding.attempt_count -or
        $activationMatrixBound.record.candidate_content_sha256 -cne $terminalRecord.activated_candidate_content_sha256 -or
        [int64]$activationMatrixBound.record.scenario_count -ne 12 -or
        [int64]$activationMatrixBound.record.shared_canonical_path_scenario_count -ne 8 -or
        $activationMatrixBound.record.shared_canonical_path_function -cne 'Invoke-MriePhase3dCpythonCanonicalActivation'
    ) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_MATRIX_SEMANTIC_MISMATCH' }
    $miniScenarioNames = [Collections.Generic.List[string]]::new()
    foreach ($scenario in @($activationMatrixBound.record.scenarios)) {
        if ($scenario -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_SCENARIO_STRUCTURE_INVALID' }
        $miniScenarioNames.Add([string]$scenario.scenario)
        if ($scenario.status -cne 'DISPOSABLE_SCENARIO_RECOVERY_PROVED') {
            Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_SCENARIO_RESULT_INVALID'
        }
    }
    Assert-MrieSupplyExactStringSequence -Actual $miniScenarioNames.ToArray() -Expected @(
        'SUCCESS','AFTER_DELTA1','AFTER_DELTA2','BEFORE_CONFIG_RESTORE',
        'AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE','AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK',
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK',
        'REPEATED_RECOVERY_INTERRUPTION','THREE_HOP_RECOVERY_CARRY_FORWARD'
    ) -Code 'ACCEPTED_REHEARSAL_ACTIVATION_FAILURE_SCENARIOS_INCOMPLETE'
    $sharedScenarioNames = [Collections.Generic.List[string]]::new()
    foreach ($scenario in @($activationMatrixBound.record.shared_canonical_path_scenarios)) {
        if ($scenario -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SHARED_CANONICAL_PATH_SCENARIO_STRUCTURE_INVALID' }
        $sharedScenarioNames.Add([string]$scenario.scenario)
    }
    Assert-MrieSupplyExactStringSequence -Actual $sharedScenarioNames.ToArray() -Expected @(
        'SUCCESS','AFTER_INTENT_JOURNAL','AFTER_DELTA1','AFTER_DELTA2',
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
    ) -Code 'ACCEPTED_REHEARSAL_SHARED_CANONICAL_PATH_SCENARIOS_INCOMPLETE'
    foreach ($scenario in @($activationMatrixBound.record.shared_canonical_path_scenarios)) {
        if ($scenario.status -cne 'SHARED_CANONICAL_PATH_SCENARIO_PROVED' -or $scenario.shared_function -cne 'Invoke-MriePhase3dCpythonCanonicalActivation') {
            Throw-MrieSupplyFault -Code 'ACCEPTED_REHEARSAL_SHARED_CANONICAL_PATH_SCENARIO_RESULT_INVALID'
        }
    }
    if (
        $bootstrapRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1' -or
        $bootstrapRecord.status -cne 'SYNTHETIC_REHEARSAL_CANDIDATE' -or
        $bootstrapRecord.mode -cne 'SYNTHETIC_REHEARSAL' -or
        $bootstrapRecord.action_id -cne $Binding.action_id -or
        [int64]$bootstrapRecord.attempt_count -ne [int64]$Binding.attempt_count -or
        $bootstrapRecord.plan_sha256 -cne $Binding.plan_sha256 -or
        $bootstrapRecord.supply_executor_sha256 -cne $Binding.supply_executor_sha256 -or
        $bootstrapRecord.activation_executor_sha256 -cne $Binding.activation_executor_sha256 -or
        $bootstrapRecord.executor_result.terminal_path -cne $terminalPath -or
        $bootstrapRecord.executor_result.terminal_sha256 -cne $Binding.supply_terminal_sha256
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_BOOTSTRAP_TERMINAL_BINDING_MISMATCH" }
    if (
        $transportRecord.host -isnot [Collections.IDictionary] -or
        $transportRecord.capture -isnot [Collections.IDictionary] -or
        $transportRecord.deadline -isnot [Collections.IDictionary] -or
        $transportRecord.entry_clock_handshake -isnot [Collections.IDictionary] -or
        $transportRecord.script_terminal_identity -isnot [Collections.IDictionary] -or
        $transportRecord.host_in_flight_marker_retired -isnot [Collections.IDictionary] -or
        $transportRecord.disclosures -isnot [Collections.IDictionary] -or
        $transportRecord.transport_terminal_commit -isnot [Collections.IDictionary]
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_STRUCTURE_INVALID" }
    Assert-MrieExactInteger -Value $transportRecord.host.exit_code
    Assert-MrieSupplyExactKeys -Record $transportRecord.deadline -Expected @(
        'action_deadline_expired','action_deadline_seconds','entry_clock_acceptance_deadline_seconds',
        'entry_clock_marker_deadline_seconds','hard_termination_expired','host_hard_termination_seconds',
        'mutation_admission_floor_seconds','prespawn_deadline_seconds','recovery_finalization_deadline_seconds',
        'terminal_prepublication_admission_elapsed_milliseconds','termination_observation_seconds',
        'transport_finalization_reserve_seconds','work_deadline_seconds'
    ) -Code 'ACCEPTED_REHEARSAL_TRANSPORT_DEADLINE_KEYS_INVALID'
    foreach ($deadlineKey in @(
        'action_deadline_seconds','work_deadline_seconds','recovery_finalization_deadline_seconds',
        'mutation_admission_floor_seconds','host_hard_termination_seconds','termination_observation_seconds',
        'transport_finalization_reserve_seconds','entry_clock_marker_deadline_seconds',
        'entry_clock_acceptance_deadline_seconds','prespawn_deadline_seconds',
        'terminal_prepublication_admission_elapsed_milliseconds'
    )) { Assert-MrieExactInteger -Value $transportRecord.deadline[$deadlineKey] }
    Assert-MrieExactInteger -Value $transportRecord.host_in_flight_marker_retired.bytes
    foreach ($booleanValue in @(
        $transportRecord.host.observed_termination,$transportRecord.capture.stdout_overflow,
        $transportRecord.capture.stderr_overflow,$transportRecord.capture.stdout_persisted_byte_count_exact,
        $transportRecord.capture.stderr_persisted_byte_count_exact,$transportRecord.deadline.action_deadline_expired,
        $transportRecord.deadline.hard_termination_expired,
        $transportRecord.disclosures.same_account_concurrent_mutation_protection,
        $transportRecord.disclosures.synchronous_operation_preemption,$transportRecord.activation_chain_exact
    )) { Assert-MrieSupplyExactBoolean -Value $booleanValue -Code 'ACCEPTED_REHEARSAL_TRANSPORT_BOOLEAN_INVALID' }
    if (
        $transportRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-transport.v1' -or
        $transportRecord.status -cne 'SYNTHETIC_REHEARSAL_CANDIDATE' -or
        $transportRecord.mode -cne 'SYNTHETIC_REHEARSAL' -or
        $transportRecord.action_id -cne $Binding.action_id -or
        [int64]$transportRecord.attempt_count -ne [int64]$Binding.attempt_count -or
        $transportRecord.plan_sha256_before -cne $Binding.plan_sha256 -or
        $transportRecord.plan_sha256_after -cne $Binding.plan_sha256 -or
        $transportRecord.entrypoint_sha256_before -cne $Binding.entrypoint_sha256 -or
        $transportRecord.entrypoint_sha256_after -cne $Binding.entrypoint_sha256 -or
        $transportRecord.script_terminal_identity.sha256 -cne $Binding.bootstrap_terminal_sha256 -or
        $transportRecord.transport_source_sha256_before -cne $Binding.transport_source_sha256 -or
        $transportRecord.transport_source_sha256_after -cne $Binding.transport_source_sha256 -or
        [int64]$transportRecord.host.exit_code -ne 0 -or
        $transportRecord.host.absolute_path -cne 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -or
        $transportRecord.host.observed_termination -ne $true -or
        $null -ne $transportRecord.host.signal -or
        $null -ne $transportRecord.host.spawn_error -or
        $transportRecord.capture.stdout_overflow -ne $false -or
        $transportRecord.capture.stderr_overflow -ne $false -or
        $transportRecord.capture.stdout_persisted_byte_count_exact -ne $true -or
        $transportRecord.capture.stderr_persisted_byte_count_exact -ne $true -or
        $transportRecord.deadline.action_deadline_expired -ne $false -or
        $transportRecord.deadline.hard_termination_expired -ne $false -or
        [int64]$transportRecord.deadline.action_deadline_seconds -ne 4500 -or
        [int64]$transportRecord.deadline.entry_clock_marker_deadline_seconds -ne 30 -or
        [int64]$transportRecord.deadline.entry_clock_acceptance_deadline_seconds -ne 30 -or
        [int64]$transportRecord.deadline.prespawn_deadline_seconds -ne 300 -or
        [int64]$transportRecord.deadline.work_deadline_seconds -ne 3300 -or
        [int64]$transportRecord.deadline.recovery_finalization_deadline_seconds -ne 3600 -or
        [int64]$transportRecord.deadline.mutation_admission_floor_seconds -ne 300 -or
        [int64]$transportRecord.deadline.host_hard_termination_seconds -ne 3900 -or
        [int64]$transportRecord.deadline.termination_observation_seconds -ne 30 -or
        [int64]$transportRecord.deadline.transport_finalization_reserve_seconds -ne 270 -or
        [int64]$transportRecord.deadline.terminal_prepublication_admission_elapsed_milliseconds -lt 0 -or
        [int64]$transportRecord.deadline.terminal_prepublication_admission_elapsed_milliseconds -ge 4500000 -or
        $transportRecord.host_in_flight_marker_retired.status -cne 'HOST_TERMINATION_OBSERVED_AND_MARKER_RETIRED' -or
        $transportRecord.host_in_flight_marker_retired.path -cne [IO.Path]::Combine([IO.Path]::GetDirectoryName($terminalPath), 'host-in-flight-retired.json') -or
        [string]::IsNullOrEmpty([string]$transportRecord.host_in_flight_marker_retired.sha256) -or
        [int64]$transportRecord.host_in_flight_marker_retired.bytes -le 0 -or
        $transportRecord.disclosures.bootstrap_host_identity -cne 'UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION' -or
        $transportRecord.disclosures.bootstrap_launch_transport -cne 'UNATTESTED' -or
        $transportRecord.disclosures.child_process_creation -cne 'PROHIBITED' -or
        $transportRecord.disclosures.identity_assurance -cne 'NOT_SEALED__DRIFT_DETECTION_ONLY' -or
        $transportRecord.disclosures.same_account_concurrent_mutation_protection -ne $false -or
        $transportRecord.disclosures.synchronous_operation_preemption -ne $false -or
        $transportRecord.activation_chain_exact -ne $true
    ) { Throw-MrieSupplyFault -Code "ACCEPTED_REHEARSAL_TRANSPORT_TERMINAL_BINDING_MISMATCH" }
    Assert-MrieSupplyTransportClockAndCommitBinding -TransportRecord $transportRecord -TransportTerminalPath $transportPath -ClockEvidence $acceptedClockEvidence
    Assert-MrieSupplySha256Text -Value ([string]$transportRecord.host_in_flight_marker_retired.sha256) -Code 'ACCEPTED_REHEARSAL_RETIRED_HOST_MARKER_HASH_INVALID'
    Assert-MrieSupplyExactKeys -Record $acceptanceRecord -Expected @(
        'accepted_status','action_id','activation_executor_sha256','attempt_count','bootstrap_terminal_sha256',
        'entrypoint_sha256','mode','plan_sha256','schema_version','supply_executor_sha256','supply_terminal_sha256',
        'synthetic_failure_suite_sha256','transport_source_sha256','transport_terminal_sha256'
    ) -Code "REHEARSAL_ACCEPTANCE_EVIDENCE_KEYS_INVALID"
    if (
        $acceptanceRecord.schema_version -cne 'mrie.phase3d_cpython_rehearsal_acceptance.v1' -or
        $acceptanceRecord.accepted_status -cne 'ACCEPTED_SYNTHETIC_REHEARSAL' -or
        $acceptanceRecord.mode -cne 'SYNTHETIC_REHEARSAL' -or
        $acceptanceRecord.action_id -cne $Binding.action_id -or
        [int64]$acceptanceRecord.attempt_count -ne [int64]$Binding.attempt_count -or
        $acceptanceRecord.supply_terminal_sha256 -cne $Binding.supply_terminal_sha256 -or
        $acceptanceRecord.bootstrap_terminal_sha256 -cne $Binding.bootstrap_terminal_sha256 -or
        $acceptanceRecord.transport_terminal_sha256 -cne $Binding.transport_terminal_sha256 -or
        $acceptanceRecord.plan_sha256 -cne $Binding.plan_sha256 -or
        $acceptanceRecord.supply_executor_sha256 -cne $Binding.supply_executor_sha256 -or
        $acceptanceRecord.activation_executor_sha256 -cne $Binding.activation_executor_sha256 -or
        $acceptanceRecord.entrypoint_sha256 -cne $Binding.entrypoint_sha256 -or
        $acceptanceRecord.transport_source_sha256 -cne $Binding.transport_source_sha256 -or
        $acceptanceRecord.synthetic_failure_suite_sha256 -cne $Binding.synthetic_failure_suite_sha256
    ) { Throw-MrieSupplyFault -Code "REHEARSAL_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH" }
    return [ordered]@{
        acceptance_identity = $acceptance
        activation_executor_sha256 = [string]$Binding.activation_executor_sha256
        bootstrap_terminal_identity = $bootstrap
        entrypoint_sha256 = [string]$Binding.entrypoint_sha256
        plan_sha256 = [string]$Binding.plan_sha256
        supply_executor_sha256 = [string]$Binding.supply_executor_sha256
        supply_terminal_identity = $terminal
        synthetic_failure_suite_identity = $failureSuite
        transport_source_sha256 = [string]$Binding.transport_source_sha256
        transport_terminal_identity = $transport
    }
}

function Assert-MrieSupplyDisposableProofHandoff {
    param(
        [Parameter(Mandatory = $true)]$Proof,
        [ValidateSet('NONE','AFTER_DISPOSABLE_PROOF_HANDOFF')]
        [string]$SyntheticFailureStage = 'NONE'
    )
    if (
        $Proof -isnot [Collections.IDictionary] -or
        $Proof.status -cne 'DISPOSABLE_ACTIVATION_PROOF_CANDIDATE' -or
        $Proof.matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1'
    ) { Throw-MrieSupplyFault -Code 'DISPOSABLE_ACTIVATION_PROOF_REFUSED' }
    Assert-MrieSupplySha256Text -Value ([string]$Proof.failure_matrix_sha256) -Code 'DISPOSABLE_ACTIVATION_PROOF_MATRIX_HASH_INVALID'
    Assert-MrieSupplySha256Text -Value ([string]$Proof.terminal_sha256) -Code 'DISPOSABLE_ACTIVATION_PROOF_TERMINAL_HASH_INVALID'
    if ($SyntheticFailureStage -ceq 'AFTER_DISPOSABLE_PROOF_HANDOFF') {
        Throw-MrieSupplyFault -Code 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_DISPOSABLE_PROOF_HANDOFF'
    }
    return $Proof
}

function Invoke-MrieSupplySyntheticStageFailureMatrix {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Adapter,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Proof,
        [Parameter(Mandatory = $true)][string]$CandidateBaseContainer,
        [Parameter(Mandatory = $true)][string]$CandidateContentSha256,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $projectRoot = [string]$Context.project_root
    Assert-MrieSupplySha256Text -Value $CandidateContentSha256 -Code 'SYNTHETIC_SUPPLY_MATRIX_CANDIDATE_HASH_INVALID'
    $CandidateBaseContainer = Get-MrieSupplyFullPath -LiteralPath $CandidateBaseContainer
    Assert-MrieExactProjectDescendant -ProjectRoot $projectRoot -LiteralPath $CandidateBaseContainer
    $matrixRoot = [IO.Path]::Combine([string]$Context.temp_root, 'synthetic-stage-failure-matrix')
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $matrixRoot
    $results = [Collections.Generic.List[object]]::new()

    $sourceRoot = [IO.Path]::Combine($matrixRoot, 'source-intake')
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $sourceRoot
    $sourceContext = [ordered]@{ project_root = $projectRoot; temp_root = $sourceRoot }
    try {
        $matrixSource = Open-MrieCpythonSourceAdapter -Mode 'SYNTHETIC_REHEARSAL' -Adapter $Adapter -Context $sourceContext -DeadlineUtcTicks $DeadlineUtcTicks
        Invoke-MrieSyntheticFailureInjection -Mode 'SYNTHETIC_REHEARSAL' -RequestedStage 'AFTER_SOURCE_INTAKE' -CurrentStage 'AFTER_SOURCE_INTAKE'
    }
    catch {
        if ((Get-MrieSupplyFaultCode -ErrorRecord $_) -cne 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_SOURCE_INTAKE') { throw }
        $results.Add([ordered]@{
            archive_byte_count = [int64]$matrixSource.source_byte_count
            archive_sha256 = [string]$matrixSource.source_sha256
            controlled_fault = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_SOURCE_INTAKE'
            scenario = 'SOURCE_INTAKE_INTERRUPTION'
            status = 'FAILURE_SEAM_REACHED_AND_RETAINED'
        })
    }
    $matrixArchiveBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath ([string]$matrixSource.intake_path) -MaximumBytes $script:MrieSupplyMaximumArchiveBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SYNTHETIC_MATRIX_INTAKE_READ'
    if (
        $matrixArchiveBytes.Length -ne [int64]$matrixSource.source_byte_count -or
        (Get-MrieSupplySha256 -Bytes $matrixArchiveBytes) -cne [string]$matrixSource.source_sha256
    ) { Throw-MrieSupplyFault -Code 'SYNTHETIC_MATRIX_INTAKE_IDENTITY_DRIFT' }

    try {
        $matrixCatalog = Read-MrieSupplyZip32Catalog -ArchiveBytes $matrixArchiveBytes -RequireRuntimeLayout $true -DeadlineUtcTicks $DeadlineUtcTicks
        Invoke-MrieSyntheticFailureInjection -Mode 'SYNTHETIC_REHEARSAL' -RequestedStage 'AFTER_ARCHIVE_CATALOG' -CurrentStage 'AFTER_ARCHIVE_CATALOG'
    }
    catch {
        if ((Get-MrieSupplyFaultCode -ErrorRecord $_) -cne 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_ARCHIVE_CATALOG') { throw }
        $results.Add([ordered]@{
            archive_sha256 = [string]$matrixCatalog.archive_sha256
            controlled_fault = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_ARCHIVE_CATALOG'
            member_count = [int64]$matrixCatalog.entries.Count
            scenario = 'ARCHIVE_CATALOG_INTERRUPTION'
            status = 'FAILURE_SEAM_REACHED_AND_RETAINED'
        })
    }

    $extractRoot = [IO.Path]::Combine($matrixRoot, 'staged-extraction')
    $extractContext = [ordered]@{ project_root = $projectRoot; staging_root = $extractRoot }
    try {
        $matrixExpanded = Expand-MrieCpythonArchiveBounded -ArchiveBytes $matrixArchiveBytes -Catalog $matrixCatalog -Context $extractContext -DeadlineUtcTicks $DeadlineUtcTicks
        Invoke-MrieSyntheticFailureInjection -Mode 'SYNTHETIC_REHEARSAL' -RequestedStage 'AFTER_STAGED_EXTRACTION' -CurrentStage 'AFTER_STAGED_EXTRACTION'
    }
    catch {
        if ((Get-MrieSupplyFaultCode -ErrorRecord $_) -cne 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_STAGED_EXTRACTION') { throw }
        $matrixExpandedInventory = Get-MrieSupplyTreeInventory -ProjectRoot $projectRoot -InventoryRoot ([string]$matrixExpanded.activated_base_container) -DeadlineUtcTicks $DeadlineUtcTicks
        $matrixExpandedBinding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $matrixExpandedInventory.record
        $results.Add([ordered]@{
            activated_candidate_content_sha256 = [string]$matrixExpandedBinding.sha256
            controlled_fault = 'CONTROLLED_SYNTHETIC_FAILURE_INJECTION_AFTER_STAGED_EXTRACTION'
            scenario = 'STAGED_EXTRACTION_INTERRUPTION'
            status = 'FAILURE_SEAM_REACHED_AND_RETAINED'
        })
    }

    try {
        $null = Assert-MrieSupplyDisposableProofHandoff -Proof $Proof -SyntheticFailureStage 'AFTER_DISPOSABLE_PROOF_HANDOFF'
        Throw-MrieSupplyFault -Code 'SYNTHETIC_DISPOSABLE_PROOF_HANDOFF_SEAM_DID_NOT_FIRE'
    }
    catch {
        if ((Get-MrieSupplyFaultCode -ErrorRecord $_) -cne 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_DISPOSABLE_PROOF_HANDOFF') { throw }
        $results.Add([ordered]@{
            controlled_fault = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_AFTER_DISPOSABLE_PROOF_HANDOFF'
            scenario = 'DISPOSABLE_PROOF_HANDOFF_INTERRUPTION'
            status = 'FAILURE_SEAM_REACHED_AND_RETAINED'
        })
    }

    $terminalMatrixRoot = [IO.Path]::Combine($matrixRoot, 'shared-supply-terminal')
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $terminalMatrixRoot
    $terminalScenarios = @(
        [ordered]@{ scenario = 'SUPPLY_TERMINAL_BEFORE_CONSTRUCTION'; stage = 'BEFORE_TERMINAL_CONSTRUCTION' },
        [ordered]@{ scenario = 'SUPPLY_TERMINAL_BEFORE_PUBLICATION'; stage = 'BEFORE_TERMINAL_PUBLICATION' },
        [ordered]@{ scenario = 'SUPPLY_TERMINAL_AFTER_PUBLICATION_BEFORE_FINAL_READBACK'; stage = 'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK' },
        [ordered]@{ scenario = 'SUPPLY_TERMINAL_AFTER_FINAL_READBACK'; stage = 'AFTER_TERMINAL_FINAL_READBACK' }
    )
    [int64]$terminalScenarioIndex = 0
    foreach ($terminalScenario in $terminalScenarios) {
        $terminalScenarioIndex += 1
        $scenarioRoot = [IO.Path]::Combine($terminalMatrixRoot, ('scenario-{0:D2}-{1}' -f $terminalScenarioIndex, ([string]$terminalScenario.scenario).ToLowerInvariant().Replace('_','-')))
        New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $scenarioRoot
        $scenarioTerminalPath = [IO.Path]::Combine($scenarioRoot, 'supply-terminal.json')
        $scenarioTerminalRecord = [ordered]@{
            acceptance_status = 'NOT_ACCEPTED'
            action_id = [string]$Context.action_id
            activated_candidate_base_container = $CandidateBaseContainer
            activated_candidate_content_sha256 = $CandidateContentSha256
            attempt_count = [int64]$Context.attempt_count
            candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            mode = 'SYNTHETIC_REHEARSAL'
            schema_version = $script:MrieSupplyTerminalSchema
            status = 'SYNTHETIC_REHEARSAL_CANDIDATE'
            synthetic_matrix_scenario = [string]$terminalScenario.scenario
        }
        Add-MrieSupplyAssuranceFields -Record $scenarioTerminalRecord
        try {
            $null = Write-MrieCpythonSupplyTerminal -ProjectRoot $projectRoot -TerminalPath $scenarioTerminalPath -Record $scenarioTerminalRecord -DeadlineUtcTicks $DeadlineUtcTicks -SyntheticFailureStage ([string]$terminalScenario.stage)
            Throw-MrieSupplyFault -Code 'SYNTHETIC_SUPPLY_TERMINAL_SEAM_DID_NOT_FIRE'
        }
        catch {
            $expectedFault = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_' + [string]$terminalScenario.stage
            if ((Get-MrieSupplyFaultCode -ErrorRecord $_) -cne $expectedFault) { throw }
        }
        $expectsDurableCandidate = ([string]$terminalScenario.stage).StartsWith('AFTER_', [StringComparison]::Ordinal)
        $committedCandidate = Get-MrieSupplyCommittedTerminalResult -TerminalPath $scenarioTerminalPath -Context $Context
        if ($expectsDurableCandidate) {
            if (
                $null -eq $committedCandidate -or
                $committedCandidate.status -cne 'SYNTHETIC_REHEARSAL_CANDIDATE' -or
                $committedCandidate.activated_candidate_content_sha256 -cne $CandidateContentSha256
            ) { Throw-MrieSupplyFault -Code 'SYNTHETIC_SUPPLY_TERMINAL_DURABLE_CANDIDATE_RECONCILIATION_FAILED' }
        }
        elseif ([IO.File]::Exists($scenarioTerminalPath) -or $null -ne $committedCandidate) {
            Throw-MrieSupplyFault -Code 'SYNTHETIC_SUPPLY_TERMINAL_PREPUBLICATION_FILE_UNEXPECTED'
        }
        $results.Add([ordered]@{
            controlled_fault = 'CONTROLLED_SYNTHETIC_SUPPLY_FAILURE_' + [string]$terminalScenario.stage
            durable_candidate_reconciled = [bool]$expectsDurableCandidate
            scenario = [string]$terminalScenario.scenario
            status = 'FAILURE_SEAM_REACHED_AND_RETAINED'
            terminal_file_disposition = $(if ($expectsDurableCandidate) { 'DURABLE_CANDIDATE_COMMIT_RECONCILED' } else { 'TERMINAL_ABSENT_BEFORE_PUBLICATION' })
        })
    }
    $manifest = [ordered]@{
        action_id = [string]$Context.action_id
        attempt_count = [int64]$Context.attempt_count
        matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
        scenario_count = [int64]$results.Count
        scenarios = @($results.ToArray())
        schema_version = 'mrie.phase3d_cpython_supply_stage_failure_matrix.v1'
        status = 'SUPPLY_STAGE_FAILURE_MATRIX_CANDIDATE'
    }
    return Write-MrieSupplyEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'synthetic-supply-stage-failure-matrix.json')) -Record $manifest
}

function Invoke-MrieCpythonSharedSupplyPipeline {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$OpenedSource,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$EntryClockEvidence,
        $AcceptedRehearsal,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $terminalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'supply-terminal.json')
    $terminalCommitted = $false
    $mode = [string]$Context.mode
    try {
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "SHARED_PIPELINE_START"
        $syntheticSupplyMatrix = $null
        $intakePath = [string]$OpenedSource.intake_path
        $intakeInfo = [IO.FileInfo]::new($intakePath)
        if (-not $intakeInfo.Exists -or $intakeInfo.Length -le 0 -or $intakeInfo.Length -gt $script:MrieSupplyMaximumArchiveBytes) {
            Throw-MrieSupplyFault -Code "INTAKE_ARCHIVE_SIZE_REFUSED"
        }
        $archiveBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $intakePath -MaximumBytes $script:MrieSupplyMaximumArchiveBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "INTAKE_ARCHIVE_READ"
        if (
            $archiveBytes.Length -ne [int64]$Plan.source_adapter.expected_archive_byte_count -or
            (Get-MrieSupplySha256 -Bytes $archiveBytes) -cne [string]$Plan.source_adapter.expected_archive_sha256
        ) { Throw-MrieSupplyFault -Code "INTAKE_ARCHIVE_IDENTITY_DRIFT" }

        $catalog = Read-MrieSupplyZip32Catalog -ArchiveBytes $archiveBytes -RequireRuntimeLayout $true -DeadlineUtcTicks $DeadlineUtcTicks
        $packageAndProvenance = Resolve-MrieCpythonPackageFormAndProvenance -Catalog $catalog -Adapter $Plan.source_adapter
        $expanded = Expand-MrieCpythonArchiveBounded -ArchiveBytes $archiveBytes -Catalog $catalog -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
        $staged = Get-MrieCpythonStagedInventory -ProjectRoot ([string]$Context.project_root) -InventoryRoot ([string]$expanded.archive_staged_root) -DeadlineUtcTicks $DeadlineUtcTicks -Kind 'staged_inventory'
        $activated = Get-MrieCpythonStagedInventory -ProjectRoot ([string]$Context.project_root) -InventoryRoot ([string]$expanded.activated_root) -DeadlineUtcTicks $DeadlineUtcTicks -Kind 'activated_inventory'
        Assert-MrieSupplySolePthOmission -Staged $staged.binding.record -Activated $activated.binding.record
        $archiveInventory = Get-MrieCpythonArchiveInventory -Catalog $catalog
        $peClosure = Get-MrieCpythonPeClosureInventory -ProjectRoot ([string]$Context.project_root) -ActivatedRoot ([string]$expanded.activated_root) -DeadlineUtcTicks $DeadlineUtcTicks
        $nestedLibrary = Test-MrieSupplyNestedStandardLibrary -ActivatedRoot ([string]$expanded.activated_root) -DeadlineUtcTicks $DeadlineUtcTicks
        $activatedContainerInventory = Get-MrieSupplyTreeInventory -ProjectRoot ([string]$Context.project_root) -InventoryRoot ([string]$expanded.activated_base_container) -DeadlineUtcTicks $DeadlineUtcTicks
        $activatedBinding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $activatedContainerInventory.record

        $evidence = [ordered]@{}
        $evidence.Add('archive_inventory', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'archive-inventory.json')) -Record $archiveInventory))
        $evidence.Add('staged_inventory', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'staged-inventory.json')) -Record $staged.binding.record))
        $evidence.Add('activated_inventory', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'activated-inventory.json')) -Record $activated.binding.record))
        $evidence.Add('pe_import_closure', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'pe-import-closure.json')) -Record $peClosure.record))
        $evidence.Add('nested_standard_library', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'nested-standard-library-inventory.json')) -Record $nestedLibrary.record))
        $evidence.Add('package_and_provenance', (Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'package-and-provenance.json')) -Record $packageAndProvenance))

        New-MrieSupplyDirectory -ProjectRoot ([string]$Context.project_root) -LiteralPath ([string]$Context.disposable_root)
        $disposableCandidate = [IO.Path]::Combine([string]$Context.disposable_root, 'candidate')
        New-MrieSupplyDirectory -ProjectRoot ([string]$Context.project_root) -LiteralPath $disposableCandidate
        $disposableBase = [IO.Path]::Combine($disposableCandidate, '_base')
        Copy-MrieSupplyTreeCreateOnce -ProjectRoot ([string]$Context.project_root) -SourceRoot ([string]$expanded.activated_base_container) -DestinationRoot $disposableBase -DeadlineUtcTicks $DeadlineUtcTicks
        $copiedInventory = Get-MrieSupplyTreeInventory -ProjectRoot ([string]$Context.project_root) -InventoryRoot $disposableBase -DeadlineUtcTicks $DeadlineUtcTicks
        $copiedBinding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $copiedInventory.record
        if ($copiedBinding.sha256 -cne $activatedBinding.sha256) { Throw-MrieSupplyFault -Code "DISPOSABLE_COPY_CONTENT_BINDING_MISMATCH" }

        $proofPlan = [ordered]@{
            action_id = [string]$Context.action_id
            activation_executor_sha256 = [string]$Context.activation_executor_sha256
            attempt_count = [int64]$Context.attempt_count
            candidate_base_container = $disposableBase
            disposable_root = [string]$Context.disposable_root
            entry_clock_acceptance = $EntryClockEvidence.acceptance_identity
            entry_clock_evidence_root = [string]$Context.evidence_root
            entry_clock_marker = $EntryClockEvidence.marker_identity
            entry_clock_mode = [string]$Context.mode
            entry_clock_plan_sha256 = [string]$Context.plan_sha256
            entrypoint_sha256 = [string]$Context.entrypoint_sha256
            expected_candidate_content_sha256 = [string]$activatedBinding.sha256
            mutation_admission_floor_seconds = [int64]$Context.mutation_admission_floor_seconds
            recovery_deadline_elapsed_milliseconds = Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds
            recovery_finalization_deadline_seconds = [int64]$Context.recovery_finalization_deadline_seconds
            project_root = [string]$Context.project_root
            schema_version = 'mrie.phase3d_cpython_disposable_activation_proof_plan.v1'
            supply_executor_sha256 = [string]$Context.supply_executor_sha256
            synthetic_matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
            transport_source_sha256 = [string]$Context.transport_source_sha256
            work_deadline_elapsed_milliseconds = [int64]$DeadlineUtcTicks
        }
        $proof = Invoke-MriePhase3dCpythonDisposableActivationProof -Plan $proofPlan
        $proof = Assert-MrieSupplyDisposableProofHandoff -Proof $proof
        if ($mode -ceq 'SYNTHETIC_REHEARSAL') {
            $syntheticSupplyMatrix = Invoke-MrieSupplySyntheticStageFailureMatrix -Context $Context -Adapter $Plan.source_adapter -Proof $proof -CandidateBaseContainer ([string]$expanded.activated_base_container) -CandidateContentSha256 ([string]$activatedBinding.sha256) -DeadlineUtcTicks $DeadlineUtcTicks
        }
        $syntheticFailureSuite = $null
        if ($mode -ceq 'SYNTHETIC_REHEARSAL') {
            if (
                $syntheticSupplyMatrix -isnot [Collections.IDictionary] -or
                $proof.matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1'
            ) { Throw-MrieSupplyFault -Code "SYNTHETIC_FAILURE_MATRIX_BINDING_INVALID" }
            $syntheticFailureSuiteRecord = [ordered]@{
                action_id = [string]$Context.action_id
                activation_terminal_failure_seams = @(
                    'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
                    'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
                )
                attempt_count = [int64]$Context.attempt_count
                code_identities = [ordered]@{
                    activation_executor_sha256 = [string]$Context.activation_executor_sha256
                    entrypoint_sha256 = [string]$Context.entrypoint_sha256
                    supply_executor_sha256 = [string]$Context.supply_executor_sha256
                    transport_source_sha256 = [string]$Context.transport_source_sha256
                }
                disposable_activation_failure_matrix_identity = [ordered]@{
                    path = [string]$proof.failure_matrix_path
                    sha256 = [string]$proof.failure_matrix_sha256
                }
                matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
                schema_version = 'mrie.phase3d_cpython_synthetic_failure_suite.v1'
                status = 'SYNTHETIC_FULL_FAILURE_SUITE_CANDIDATE'
                supply_late_failure_seams = @('AFTER_DISPOSABLE_PROOF_HANDOFF')
                supply_stage_failure_matrix_identity = $syntheticSupplyMatrix
                supply_terminal_failure_seams = @(
                    'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
                    'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
                )
                terminal_claim_boundary = 'NO_PASS_OR_ACCEPTANCE__DURABLE_CANDIDATE_RECORD_ONLY'
            }
            $syntheticFailureSuite = Write-MrieSupplyEvidenceRecord -ProjectRoot ([string]$Context.project_root) -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'synthetic-full-failure-suite.json')) -Record $syntheticFailureSuiteRecord
        }

        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SUCCESS_TERMINAL_BEFORE_CONSTRUCTION'
        $terminalRecord = [ordered]@{
            acceptance_status = 'NOT_ACCEPTED'
            accepted_rehearsal = $AcceptedRehearsal
            action_id = [string]$Context.action_id
            activated_candidate_base_container = [string]$expanded.activated_base_container
            activated_candidate_content_sha256 = [string]$activatedBinding.sha256
            archive_byte_count = [int64]$catalog.archive_byte_count
            archive_sha256 = [string]$catalog.archive_sha256
            attempt_count = [int64]$Context.attempt_count
            candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
            candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            disposable_activation_proof = $proof
            entry_clock_acceptance = $EntryClockEvidence.acceptance_identity
            entry_clock_marker = $EntryClockEvidence.marker_identity
            evidence = $evidence
            external_source_authority = $(if ([bool]$OpenedSource.external_contact) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY' } else { 'NOT_APPLICABLE' })
            mode = $mode
            package_and_provenance = $packageAndProvenance
            schema_version = $script:MrieSupplyTerminalSchema
            status = $mode + '_CANDIDATE'
            synthetic_failure_suite_identity = $syntheticFailureSuite
        }
        Add-MrieSupplyAssuranceFields -Record $terminalRecord
        # terminal publication and final readback precede any cleanup decision.
        $terminal = Write-MrieCpythonSupplyTerminal -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $terminalRecord -DeadlineUtcTicks $DeadlineUtcTicks
        Assert-MrieSupplyDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SUCCESS_TERMINAL_AFTER_FINAL_READBACK'
        $terminalCommitted = $true
        return [ordered]@{
            activated_candidate_base_container = [string]$expanded.activated_base_container
            activated_candidate_content_sha256 = [string]$activatedBinding.sha256
            status = $mode + '_CANDIDATE'
            terminal_byte_count = [int64]$terminal.terminal_byte_count
            terminal_path = [string]$terminal.terminal_path
            terminal_sha256 = [string]$terminal.terminal_sha256
        }
    }
    catch [System.Management.Automation.PipelineStoppedException] {
        $primary = $_
        $committed = Get-MrieSupplyCommittedTerminalResult -TerminalPath $terminalPath -Context $Context
        if ($null -ne $committed) { return $committed }
        $staleTerminalDisposition = $(if (-not $terminalCommitted) {
            Resolve-MrieSupplyStaleTerminalPreservingPrimary -Context $Context -TerminalPath $terminalPath
        } else { $null })
        if (-not $terminalCommitted -and -not [IO.File]::Exists($terminalPath)) {
            $failure = [ordered]@{
                action_id = [string]$Context.action_id
                attempt_count = [int64]$Context.attempt_count
                entry_clock_acceptance = $EntryClockEvidence.acceptance_identity
                entry_clock_marker = $EntryClockEvidence.marker_identity
                failure_code = 'PIPELINE_INTERRUPTED'
                failure_retention = 'RETAINED_IN_PLACE'
                external_source_authority = $(if ([IO.File]::Exists([IO.Path]::Combine([string]$Context.evidence_root, 'source-contact-intent.json'))) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY' } else { 'NOT_CONSUMED' })
                interrupt_primary_original_precedence = $true
                mode = $mode
                schema_version = $script:MrieSupplyTerminalSchema
                stale_terminal_disposition = $staleTerminalDisposition
                status = 'FAIL_CLOSED'
            }
            Add-MrieSupplyAssuranceFields -Record $failure
            $null = Publish-MrieSupplyFailureTerminalPreservingPrimary -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $failure
        }
        throw $primary
    }
    catch [System.OperationCanceledException] {
        $primary = $_
        $committed = Get-MrieSupplyCommittedTerminalResult -TerminalPath $terminalPath -Context $Context
        if ($null -ne $committed) { return $committed }
        $staleTerminalDisposition = $(if (-not $terminalCommitted) {
            Resolve-MrieSupplyStaleTerminalPreservingPrimary -Context $Context -TerminalPath $terminalPath
        } else { $null })
        if (-not $terminalCommitted -and -not [IO.File]::Exists($terminalPath)) {
            $failure = [ordered]@{
                action_id = [string]$Context.action_id
                attempt_count = [int64]$Context.attempt_count
                entry_clock_acceptance = $EntryClockEvidence.acceptance_identity
                entry_clock_marker = $EntryClockEvidence.marker_identity
                failure_code = 'OPERATION_CANCELLED'
                failure_retention = 'RETAINED_IN_PLACE'
                external_source_authority = $(if ([IO.File]::Exists([IO.Path]::Combine([string]$Context.evidence_root, 'source-contact-intent.json'))) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY' } else { 'NOT_CONSUMED' })
                interrupt_primary_original_precedence = $true
                mode = $mode
                schema_version = $script:MrieSupplyTerminalSchema
                stale_terminal_disposition = $staleTerminalDisposition
                status = 'FAIL_CLOSED'
            }
            Add-MrieSupplyAssuranceFields -Record $failure
            $null = Publish-MrieSupplyFailureTerminalPreservingPrimary -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $failure
        }
        throw $primary
    }
    catch {
        $primary = $_
        $committed = Get-MrieSupplyCommittedTerminalResult -TerminalPath $terminalPath -Context $Context
        if ($null -ne $committed) { return $committed }
        $staleTerminalDisposition = $(if (-not $terminalCommitted) {
            Resolve-MrieSupplyStaleTerminalPreservingPrimary -Context $Context -TerminalPath $terminalPath
        } else { $null })
        if (-not $terminalCommitted -and -not [IO.File]::Exists($terminalPath)) {
            $failure = [ordered]@{
                action_id = [string]$Context.action_id
                attempt_count = [int64]$Context.attempt_count
                entry_clock_acceptance = $EntryClockEvidence.acceptance_identity
                entry_clock_marker = $EntryClockEvidence.marker_identity
                failure_code = Get-MrieSupplyFaultCode -ErrorRecord $primary
                failure_retention = 'RETAINED_IN_PLACE'
                external_source_authority = $(if ([IO.File]::Exists([IO.Path]::Combine([string]$Context.evidence_root, 'source-contact-intent.json'))) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY' } else { 'NOT_CONSUMED' })
                mode = $mode
                schema_version = $script:MrieSupplyTerminalSchema
                stale_terminal_disposition = $staleTerminalDisposition
                status = 'FAIL_CLOSED'
                uncertain_unknown_state_disposition = 'PRESERVE_AND_QUARANTINE_IF_RECOVERY_REQUIRES'
            }
            Add-MrieSupplyAssuranceFields -Record $failure
            $null = Publish-MrieSupplyFailureTerminalPreservingPrimary -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $failure
        }
        throw $primary
    }
    finally {
        # cleanup is bounded by the same deadline and limit; evidence retention is
        # deliberate, so no ambiguous artifact is removed automatically.
        if (-not $terminalCommitted) {
            $null = [int64]$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds -lt (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds)
        }
    }
}

function Invoke-MrieSyntheticFailureInjection {
    param([string]$Mode, [string]$RequestedStage, [string]$CurrentStage)
    $matrix = @('NONE','AFTER_SOURCE_INTAKE','AFTER_ARCHIVE_CATALOG','AFTER_STAGED_EXTRACTION')
    if ($RequestedStage -cnotin $matrix) { Throw-MrieSupplyFault -Code "SYNTHETIC_FAILURE_INJECTION_STAGE_INVALID" }
    if ($Mode -cne 'SYNTHETIC_REHEARSAL' -and $RequestedStage -cne 'NONE') {
        Throw-MrieSupplyFault -Code "FAILURE_INJECTION_PROHIBITED_OUTSIDE_SYNTHETIC_REHEARSAL"
    }
    if ($Mode -ceq 'SYNTHETIC_REHEARSAL' -and $RequestedStage -ceq $CurrentStage) {
        Throw-MrieSupplyFault -Code ("CONTROLLED_SYNTHETIC_FAILURE_INJECTION_" + $CurrentStage)
    }
}

function Invoke-MriePhase3dCpythonSupply {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context)
    if ($Context.mode -cnotin @('SYNTHETIC_REHEARSAL','PREACTIVATION_SUPPLY')) {
        Throw-MrieSupplyFault -Code "SUPPLY_MODE_REFUSED"
    }
    if (
        $Context.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-context.v1' -or
        $Context.project_root -cne $script:MrieSupplyProjectRoot -or
        $Context.child_process_creation -cne 'PROHIBITED'
    ) { Throw-MrieSupplyFault -Code "SUPPLY_CONTEXT_BINDING_INVALID" }
    Assert-MrieSupplyActionId -Value $Context.action_id
    Assert-MrieExactInteger -Value $Context.attempt_count
    if ([int64]$Context.attempt_count -le 0) { Throw-MrieSupplyFault -Code "SUPPLY_ATTEMPT_INVALID" }
    foreach ($pathKey in @('action_root','capture_root','evidence_root','temp_root','staging_root','disposable_root','rollback_root','quarantine_root')) {
        Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath ([string]$Context[$pathKey])
    }
    $plan = ConvertFrom-MrieCanonicalJson -Bytes ([byte[]]$Context.plan_bytes) -MaximumBytes 1048576
    if ($plan -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code "SUPPLY_PLAN_NOT_OBJECT" }
    Assert-MrieSupplyExactKeys -Record $plan -Expected @('accepted_rehearsal','action_id','attempt_count','mode','schema_version','source_adapter','synthetic_matrix_profile') -Code "SUPPLY_PLAN_KEYS_INVALID"
    if (
        $plan.schema_version -cne $script:MrieSupplyPlanSchema -or
        $plan.action_id -cne $Context.action_id -or $plan.mode -cne $Context.mode
    ) { Throw-MrieSupplyFault -Code "SUPPLY_PLAN_CONTEXT_MISMATCH" }
    Assert-MrieExactInteger -Value $plan.attempt_count
    if ([int64]$plan.attempt_count -ne [int64]$Context.attempt_count) { Throw-MrieSupplyFault -Code "SUPPLY_PLAN_ATTEMPT_MISMATCH" }
    if ($plan.source_adapter -isnot [Collections.IDictionary]) { Throw-MrieSupplyFault -Code "SUPPLY_SOURCE_ADAPTER_NOT_OBJECT" }
    if ($plan.synthetic_matrix_profile -isnot [string]) { Throw-MrieSupplyFault -Code "SYNTHETIC_MATRIX_PROFILE_TYPE_INVALID" }
    if (
        ($Context.mode -ceq 'SYNTHETIC_REHEARSAL' -and $plan.synthetic_matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1') -or
        ($Context.mode -ceq 'PREACTIVATION_SUPPLY' -and $plan.synthetic_matrix_profile -cne 'NONE')
    ) { Throw-MrieSupplyFault -Code "SYNTHETIC_MATRIX_PROFILE_MODE_BINDING_INVALID" }
    $deadlineUtcTicks = Get-MrieSupplyDeadlineFromContext -Context $Context
    $entryClockEvidence = Assert-MrieSupplyEntryClockEvidenceBinding -Context $Context -DeadlineUtcTicks $deadlineUtcTicks
    $acceptedRehearsal = Assert-MrieSupplyAcceptedRehearsalBinding -Mode ([string]$Context.mode) -Binding $plan.accepted_rehearsal -Context $Context -DeadlineUtcTicks $deadlineUtcTicks
    # ActionId and Attempt are bound before the source seam.
    $openedSource = Open-MrieCpythonSourceAdapter -Mode ([string]$Context.mode) -Adapter $plan.source_adapter -Context $Context -DeadlineUtcTicks $deadlineUtcTicks
    return Invoke-MrieCpythonSharedSupplyPipeline -Context $Context -Plan $plan -OpenedSource $openedSource -EntryClockEvidence $entryClockEvidence -AcceptedRehearsal $acceptedRehearsal -DeadlineUtcTicks $deadlineUtcTicks
}

function Invoke-MrieCpythonTrustAnchorSupply {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context)
    try {
        Initialize-MrieSupplyMonotonicDeadlineContext -Context $Context
        $result = Invoke-MriePhase3dCpythonSupply -Context $Context
        if ($result -isnot [Collections.IDictionary] -or $result.status -cne (([string]$Context.mode) + '_CANDIDATE')) {
            Throw-MrieSupplyFault -Code "SUPPLY_PUBLIC_RESULT_INVALID"
        }
        return $result
    }
    catch {
        $primary = $_
        try {
            $terminalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'supply-terminal.json')
            $committed = Get-MrieSupplyCommittedTerminalResult -TerminalPath $terminalPath -Context $Context
            if ($null -ne $committed) { return $committed }
            $contactIntentPath = [IO.Path]::Combine([string]$Context.evidence_root, 'source-contact-intent.json')
            if (-not [IO.File]::Exists($terminalPath)) {
                $failure = [ordered]@{
                    action_id = [string]$Context.action_id
                    attempt_count = [int64]$Context.attempt_count
                    entry_clock_acceptance = Get-MrieSupplyContextClockIdentityForTerminal -Context $Context -Key 'entry_clock_acceptance'
                    entry_clock_marker = Get-MrieSupplyContextClockIdentityForTerminal -Context $Context -Key 'entry_clock_marker'
                    external_source_authority = $(if ([IO.File]::Exists($contactIntentPath)) { 'CONSUMED_OR_UNPROVABLE__NO_RETRY' } else { 'NOT_CONSUMED' })
                    failure_code = Get-MrieSupplyFaultCode -ErrorRecord $primary
                    failure_retention = 'RETAINED_IN_PLACE'
                    mode = [string]$Context.mode
                    schema_version = $script:MrieSupplyTerminalSchema
                    status = 'FAIL_CLOSED'
                }
                Add-MrieSupplyAssuranceFields -Record $failure
                $null = Publish-MrieSupplyFailureTerminalPreservingPrimary -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $failure
            }
        }
        catch { }
        throw $primary
    }
}
