Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Dormant Rule 103 executor. Dot-sourcing this file defines functions only.
# It deliberately contains no CLR assembly loader, reflection, native binding,
# compiler, child-process, source-tree publication, or network capability.

$script:MrieRawEnvelopeSchema = "mrie.phase3d.native_metadata_helper_project_source.v1"
$script:MrieRawResultSchema = "mrie.phase3d.native_metadata_helper_raw_verification_result.v1"
$script:MrieRawContractSchema = "mrie.phase3d.native_metadata_helper_raw_verification_contract.v1"
$script:MrieRawReadBufferBytes = 65536
$script:MrieRawMaximumJsonDepth = 16
$script:MrieRawMaximumErrorCharacters = 512
$script:MrieRawJsonNodeMaximum = 16384
$script:MrieRawMaterializedMetadataRowMaximum = 8192
$script:MrieRawMaterializedHeapRecordMaximum = 8192
$script:MrieRawMaterializedMethodMaximum = 256
$script:MrieRawIlInstructionMaximumPerMethod = 4096
$script:MrieRawIlInstructionMaximumAggregate = 8192
$script:MrieRawIlBranchTargetMaximumPerMethod = 8192
$script:MrieRawIlBranchTargetMaximumAggregate = 16384
$script:MrieRawAnalysisWorkItemMaximumPerMethod = 16385
$script:MrieRawStructureMaximumCount = 64
$script:MrieRawStructureFieldMaximumPerType = 256
$script:MrieRawStructureAggregateFieldMaximum = 2048
$script:MrieRawStructureOwnershipScanMaximum = 262144
$script:MrieRawStructureOverlapComparisonMaximumPerType = 32640
$script:MrieRawExceptionClauseMaximumPerMethod = 256
$script:MrieRawExceptionPairMaximumPerMethod = 32640
$script:MrieRawMethodBodyPairMaximum = 32640
$script:MrieRawProbeDominanceMaximumInstructions = 1024
$script:MrieRawProbeDominanceMaximumEntries = 524800
$script:MrieRawComImageFlagsIlOnly = 0x00000001 # COMIMAGE_FLAGS_ILONLY
$script:MrieRawActiveDeadlineTicks = [int64]0
$script:MrieRawJsonNodeBudget = [int64]0
$script:MrieRawJsonNodeCount = [int64]0
$script:MrieRawJsonOutputMaximumCharacters = [int64]0
$script:MrieRawRequiredRecordNames = @(
    "phase3d_cpython_native_metadata_helper.cs",
    "phase3d_cpython_native_metadata_helper.dll",
    "phase3d_cpython_native_metadata_helper_build_provenance.json"
)

function Throw-MrieRawVerifierFault {
    param(
        [Parameter(Mandatory = $true)][string]$Code,
        [string]$Detail = ""
    )
    if ($Code -cnotmatch '^[A-Z0-9_]{1,128}$') {
        $Code = "INTERNAL_INVALID_FAULT_CODE"
    }
    if ($null -eq $Detail) { $Detail = "" }
    if ($Detail.Length -gt $script:MrieRawMaximumErrorCharacters) {
        $Detail = $Detail.Substring(0, $script:MrieRawMaximumErrorCharacters)
    }
    throw [InvalidOperationException]::new(("MRIE_HELPER_RAW_VERIFIER::{0}::{1}" -f $Code, $Detail))
}

function Assert-MrieRawDeadline {
    param(
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    if (
        $MonotonicDeadlineTicks -le 0 -or
        [Diagnostics.Stopwatch]::GetTimestamp() -ge $MonotonicDeadlineTicks
    ) {
        Throw-MrieRawVerifierFault -Code ("DEADLINE_EXPIRED_" + $Stage)
    }
}

function Assert-MrieRawActiveDeadline {
    param([Parameter(Mandatory = $true)][string]$Stage)
    if ($script:MrieRawActiveDeadlineTicks -gt 0) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $script:MrieRawActiveDeadlineTicks -Stage $Stage
    }
}

function Close-MrieRawDisposable {
    param(
        [Parameter(Mandatory = $true)][IDisposable]$Disposable,
        [Parameter(Mandatory = $true)][string]$Stage,
        [int64]$MonotonicDeadlineTicks = 0,
        [switch]$UseActiveDeadline,
        [switch]$PreservePrimary
    )
    $firstFailure = $null
    try {
        if ($UseActiveDeadline) { Assert-MrieRawActiveDeadline -Stage ($Stage + "_DISPOSE_BEFORE") }
        else { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_DISPOSE_BEFORE") }
    }
    catch { $firstFailure = $_ }
    try { $Disposable.Dispose() }
    catch { if ($null -eq $firstFailure) { $firstFailure = $_ } }
    try {
        if ($UseActiveDeadline) { Assert-MrieRawActiveDeadline -Stage ($Stage + "_DISPOSE_AFTER") }
        else { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_DISPOSE_AFTER") }
    }
    catch { if ($null -eq $firstFailure) { $firstFailure = $_ } }
    if (-not $PreservePrimary -and $null -ne $firstFailure) { throw $firstFailure }
}

function Test-MrieRawDictionaryMember {
    param(
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Dictionary,
        [Parameter(Mandatory = $true)][string]$Name
    )
    if ($Dictionary -is [Collections.Specialized.OrderedDictionary]) {
        return $Dictionary.Contains($Name)
    }
    if ($Dictionary -is [Collections.Generic.IDictionary[string, object]]) {
        return $Dictionary.ContainsKey($Name)
    }
    return $Dictionary.Contains($Name)
}

function Get-MrieRawRequiredMember {
    param(
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Dictionary,
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Context
    )
    if (-not (Test-MrieRawDictionaryMember -Dictionary $Dictionary -Name $Name)) {
        Throw-MrieRawVerifierFault -Code "REQUIRED_MEMBER_MISSING" -Detail ($Context + "." + $Name)
    }
    return $Dictionary[$Name]
}

function Assert-MrieRawExactMembers {
    param(
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Dictionary,
        [Parameter(Mandatory = $true)][string[]]$Expected,
        [Parameter(Mandatory = $true)][string]$Context,
        [switch]$RequireOrder
    )
    [string[]]$actual = [string[]]::new($Dictionary.Keys.Count)
    [int]$actualIndex = 0
    foreach ($key in $Dictionary.Keys) {
        $actual[$actualIndex] = [string]$key
        $actualIndex += 1
    }
    if ($actual.Count -ne $Expected.Count) {
        Throw-MrieRawVerifierFault -Code "MEMBER_COUNT_MISMATCH" -Detail $Context
    }
    for ($index = 0; $index -lt $Expected.Count; $index += 1) {
        if ($RequireOrder -and $actual[$index] -cne $Expected[$index]) {
            Throw-MrieRawVerifierFault -Code "MEMBER_ORDER_MISMATCH" -Detail ($Context + "." + $Expected[$index])
        }
        if (-not (Test-MrieRawDictionaryMember -Dictionary $Dictionary -Name $Expected[$index])) {
            Throw-MrieRawVerifierFault -Code "MEMBER_SET_MISMATCH" -Detail ($Context + "." + $Expected[$index])
        }
    }
}

function Get-MrieRawSha256 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    Assert-MrieRawActiveDeadline -Stage "SHA256_BEFORE"
    $algorithm = $null
    $primaryError = $null
    $result = $null
    try {
        Assert-MrieRawActiveDeadline -Stage "SHA256_ALGORITHM_CREATE_BEFORE"
        $algorithm = [Security.Cryptography.SHA256]::Create()
        Assert-MrieRawActiveDeadline -Stage "SHA256_ALGORITHM_CREATE_AFTER"
        Assert-MrieRawActiveDeadline -Stage "SHA256_COMPUTE_BEFORE"
        $result = ([BitConverter]::ToString($algorithm.ComputeHash($Bytes))).Replace("-", "")
        Assert-MrieRawActiveDeadline -Stage "SHA256_COMPUTE_AFTER"
    }
    catch { $primaryError = $_ }
    finally {
        if ($null -ne $algorithm) {
            Close-MrieRawDisposable -Disposable $algorithm -Stage "SHA256_ALGORITHM" -UseActiveDeadline -PreservePrimary:($null -ne $primaryError)
        }
    }
    if ($null -ne $primaryError) { throw $primaryError }
    Assert-MrieRawActiveDeadline -Stage "SHA256_AFTER"
    return $result
}

function Get-MrieRawCollectionArray {
    param(
        [Parameter(Mandatory = $true)][object]$Collection,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    Assert-MrieRawActiveDeadline -Stage ($Stage + "_BEFORE")
    $array = $Collection.ToArray()
    Assert-MrieRawActiveDeadline -Stage ($Stage + "_AFTER")
    return ,$array
}

function Get-MrieRawBoundedStreamSha256 {
    param(
        [Parameter(Mandatory = $true)][IO.FileStream]$Stream,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_BEFORE")
    if (-not $Stream.CanRead -or -not $Stream.CanSeek) {
        Throw-MrieRawVerifierFault -Code "SOURCE_STREAM_CAPABILITY_REFUSED" -Detail $Stage
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_INITIAL_LENGTH_BEFORE")
    $initialLength = $Stream.Length
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_INITIAL_LENGTH_AFTER")
    if ($initialLength -le 0 -or $initialLength -gt $MaximumBytes -or $initialLength -gt [int]::MaxValue) {
        Throw-MrieRawVerifierFault -Code "SOURCE_STREAM_SIZE_REFUSED" -Detail $Stage
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_POSITION_READ_BEFORE")
    $originalPosition = $Stream.Position
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_POSITION_READ_AFTER")
    $algorithm = $null
    $primaryError = $null
    $result = $null
    try {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_ALGORITHM_CREATE_BEFORE")
        $algorithm = [Security.Cryptography.SHA256]::Create()
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_ALGORITHM_CREATE_AFTER")
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_REWIND_BEFORE")
        $Stream.Position = 0
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_REWIND_AFTER")
        $buffer = [byte[]]::new($script:MrieRawReadBufferBytes)
        [int64]$total = 0
        while ($true) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage $Stage
            $read = $Stream.Read($buffer, 0, $buffer.Length)
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage $Stage
            if ($read -eq 0) { break }
            $total += $read
            if ($total -gt $MaximumBytes -or $total -gt $initialLength) {
                Throw-MrieRawVerifierFault -Code "SOURCE_STREAM_GREW_DURING_HASH" -Detail $Stage
            }
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_HASH_BLOCK_BEFORE")
            $null = $algorithm.TransformBlock($buffer, 0, $read, $null, 0)
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_HASH_BLOCK_AFTER")
        }
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_LENGTH_BEFORE")
        $finalLength = $Stream.Length
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_LENGTH_AFTER")
        if ($total -ne $finalLength -or $finalLength -ne $initialLength) {
            Throw-MrieRawVerifierFault -Code "SOURCE_STREAM_LENGTH_DRIFT" -Detail $Stage
        }
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_HASH_BEFORE")
        $null = $algorithm.TransformFinalBlock([byte[]]::new(0), 0, 0)
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_HASH_AFTER")
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_HASH_TEXT_BEFORE")
        $result = ([BitConverter]::ToString($algorithm.Hash)).Replace("-", "")
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_HASH_TEXT_AFTER")
    }
    catch { $primaryError = $_ }
    finally {
        $restoreError = $null
        try { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_POSITION_RESTORE_BEFORE") }
        catch { $restoreError = $_ }
        try { $Stream.Position = $originalPosition }
        catch { if ($null -eq $restoreError) { $restoreError = $_ } }
        try { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_POSITION_RESTORE_AFTER") }
        catch { if ($null -eq $restoreError) { $restoreError = $_ } }
        if ($null -ne $algorithm) {
            Close-MrieRawDisposable -Disposable $algorithm -Stage ($Stage + "_ALGORITHM") -MonotonicDeadlineTicks $MonotonicDeadlineTicks -PreservePrimary:($null -ne $primaryError -or $null -ne $restoreError)
        }
        if ($null -eq $primaryError -and $null -ne $restoreError) { throw $restoreError }
    }
    if ($null -ne $primaryError) { throw $primaryError }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_AFTER")
    return $result
}

function Read-MrieRawRetainedStreamBytes {
    param(
        [Parameter(Mandatory = $true)][IO.FileStream]$Stream,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_BEFORE")
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_INITIAL_LENGTH_BEFORE")
    $initialLength = $Stream.Length
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_INITIAL_LENGTH_AFTER")
    if ($initialLength -le 0 -or $initialLength -gt $MaximumBytes -or $initialLength -gt [int]::MaxValue) {
        Throw-MrieRawVerifierFault -Code "BOUNDED_READ_SIZE_REFUSED" -Detail $Stage
    }
    $bytes = [byte[]]::new([int]$initialLength)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_REWIND_BEFORE")
    $Stream.Position = 0
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_REWIND_AFTER")
    $offset = 0
    while ($offset -lt $bytes.Length) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage $Stage
        $read = $Stream.Read($bytes, $offset, $bytes.Length - $offset)
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage $Stage
        if ($read -le 0) { Throw-MrieRawVerifierFault -Code "BOUNDED_READ_TRUNCATED" -Detail $Stage }
        $offset += $read
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_EXCESS_BYTE_BEFORE")
    $excessByte = $Stream.ReadByte()
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_EXCESS_BYTE_AFTER")
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_LENGTH_BEFORE")
    $finalLength = $Stream.Length
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_FINAL_LENGTH_AFTER")
    if ($excessByte -ne -1 -or $finalLength -ne $bytes.Length -or $finalLength -ne $initialLength) {
        Throw-MrieRawVerifierFault -Code "BOUNDED_READ_GREW" -Detail $Stage
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage ($Stage + "_AFTER")
    return ,$bytes
}

function Get-MrieRawFullPath {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    if ([string]::IsNullOrWhiteSpace($LiteralPath) -or -not [IO.Path]::IsPathRooted($LiteralPath)) {
        Throw-MrieRawVerifierFault -Code "ABSOLUTE_PATH_REQUIRED"
    }
    Assert-MrieRawActiveDeadline -Stage "PATH_CANONICALIZATION_BEFORE"
    try { $full = [IO.Path]::GetFullPath($LiteralPath) }
    catch { Throw-MrieRawVerifierFault -Code "PATH_CANONICALIZATION_FAILED" }
    Assert-MrieRawActiveDeadline -Stage "PATH_CANONICALIZATION_AFTER"
    if ($full -cne $LiteralPath -or $full.IndexOfAny([char[]]@('*', '?')) -ge 0) {
        Throw-MrieRawVerifierFault -Code "NONCANONICAL_OR_WILDCARD_PATH"
    }
    return $full
}

function Get-MrieRawPathPresence {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    Assert-MrieRawActiveDeadline -Stage "FILE_EXISTS_BEFORE"
    $fileExists = [IO.File]::Exists($LiteralPath)
    Assert-MrieRawActiveDeadline -Stage "FILE_EXISTS_AFTER"
    Assert-MrieRawActiveDeadline -Stage "DIRECTORY_EXISTS_BEFORE"
    $directoryExists = [IO.Directory]::Exists($LiteralPath)
    Assert-MrieRawActiveDeadline -Stage "DIRECTORY_EXISTS_AFTER"
    return [ordered]@{ directory = $directoryExists; file = $fileExists }
}

function Get-MrieRawPathAttributes {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)
    Assert-MrieRawActiveDeadline -Stage "PATH_ATTRIBUTES_BEFORE"
    $attributes = [IO.File]::GetAttributes($LiteralPath)
    Assert-MrieRawActiveDeadline -Stage "PATH_ATTRIBUTES_AFTER"
    return $attributes
}

function Assert-MrieRawInRootNonReparsePath {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [switch]$LeafMayBeAbsent
    )
    $root = Get-MrieRawFullPath -LiteralPath $ProjectRoot
    $candidate = Get-MrieRawFullPath -LiteralPath $LiteralPath
    $prefix = $root.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
    if (-not $candidate.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        Throw-MrieRawVerifierFault -Code "PATH_OUTSIDE_PROJECT_ROOT"
    }
    $rootPresence = Get-MrieRawPathPresence -LiteralPath $root
    $rootAttributes = if ([bool]$rootPresence["directory"]) { Get-MrieRawPathAttributes -LiteralPath $root } else { [IO.FileAttributes]0 }
    if (-not [bool]$rootPresence["directory"] -or [bool]$rootPresence["file"] -or (($rootAttributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)) {
        Throw-MrieRawVerifierFault -Code "PROJECT_ROOT_MISSING_OR_REPARSE"
    }
    $relative = $candidate.Substring($prefix.Length)
    if ([string]::IsNullOrEmpty($relative)) { Throw-MrieRawVerifierFault -Code "PROJECT_ROOT_LEAF_REFUSED" }
    $segments = $relative.Split([IO.Path]::DirectorySeparatorChar)
    $cursor = $root
    for ($index = 0; $index -lt $segments.Length; $index += 1) {
        if ([string]::IsNullOrEmpty($segments[$index]) -or $segments[$index] -ceq "." -or $segments[$index] -ceq "..") {
            Throw-MrieRawVerifierFault -Code "PATH_SEGMENT_REFUSED"
        }
        $cursor = [IO.Path]::Combine($cursor, $segments[$index])
        $isLeaf = ($index -eq $segments.Length - 1)
        $presence = Get-MrieRawPathPresence -LiteralPath $cursor
        if ($isLeaf -and $LeafMayBeAbsent -and -not [bool]$presence["file"] -and -not [bool]$presence["directory"]) {
            continue
        }
        if (-not [bool]$presence["file"] -and -not [bool]$presence["directory"]) {
            Throw-MrieRawVerifierFault -Code "PATH_COMPONENT_MISSING"
        }
        $attributes = Get-MrieRawPathAttributes -LiteralPath $cursor
        if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            Throw-MrieRawVerifierFault -Code "REPARSE_PATH_REFUSED"
        }
    }
    return $candidate
}

function Read-MrieRawJsonString {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][ref]$Offset
    )
    if ($Offset.Value -ge $Text.Length -or $Text[$Offset.Value] -cne '"') {
        Throw-MrieRawVerifierFault -Code "JSON_STRING_EXPECTED"
    }
    $Offset.Value += 1
    $maximumCharacters = [Math]::Max(1, ($Text.Length - $Offset.Value))
    $builder = [Text.StringBuilder]::new([Math]::Min($maximumCharacters, 65536), $maximumCharacters)
    while ($Offset.Value -lt $Text.Length) {
        if (($Offset.Value -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "JSON_STRING_PARSE" }
        $character = $Text[$Offset.Value]
        $Offset.Value += 1
        if ($character -ceq '"') { return $builder.ToString() }
        if ([int][char]$character -lt 32 -or [int][char]$character -gt 126) {
            Throw-MrieRawVerifierFault -Code "JSON_STRING_NON_ASCII_OR_CONTROL"
        }
        if ($character -cne '\') {
            $null = $builder.Append($character)
            continue
        }
        if ($Offset.Value -ge $Text.Length) { Throw-MrieRawVerifierFault -Code "JSON_ESCAPE_TRUNCATED" }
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
                if ($Offset.Value + 4 -gt $Text.Length) { Throw-MrieRawVerifierFault -Code "JSON_UNICODE_ESCAPE_TRUNCATED" }
                $hex = $Text.Substring($Offset.Value, 4)
                if ($hex -cnotmatch '^[0-9a-f]{4}$') { Throw-MrieRawVerifierFault -Code "JSON_UNICODE_ESCAPE_NONCANONICAL" }
                $value = [Convert]::ToInt32($hex, 16)
                if ($value -gt 127) { Throw-MrieRawVerifierFault -Code "JSON_UNICODE_ESCAPE_NON_ASCII" }
                $null = $builder.Append([char]$value)
                $Offset.Value += 4
                continue
            }
            default { Throw-MrieRawVerifierFault -Code "JSON_ESCAPE_REFUSED" }
        }
    }
    Throw-MrieRawVerifierFault -Code "JSON_STRING_UNTERMINATED"
}

function Read-MrieRawJsonValue {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][ref]$Offset,
        [Parameter(Mandatory = $true)][int]$Depth
    )
    Assert-MrieRawActiveDeadline -Stage "JSON_VALUE_PARSE"
    $script:MrieRawJsonNodeCount += 1
    if ($script:MrieRawJsonNodeCount -gt $script:MrieRawJsonNodeBudget) {
        Throw-MrieRawVerifierFault -Code "JSON_NODE_BUDGET_EXCEEDED"
    }
    if ($Depth -gt $script:MrieRawMaximumJsonDepth -or $Offset.Value -ge $Text.Length) {
        Throw-MrieRawVerifierFault -Code "JSON_DEPTH_OR_TRUNCATION"
    }
    $character = $Text[$Offset.Value]
    if ($character -ceq '"') { return Read-MrieRawJsonString -Text $Text -Offset $Offset }
    if ($character -ceq '{') {
        $Offset.Value += 1
        $record = [ordered]@{}
        if ($Offset.Value -lt $Text.Length -and $Text[$Offset.Value] -ceq '}') {
            $Offset.Value += 1
            return $record
        }
        while ($true) {
            $key = Read-MrieRawJsonString -Text $Text -Offset $Offset
            if ($record.Contains($key)) { Throw-MrieRawVerifierFault -Code "JSON_DUPLICATE_KEY" -Detail $key }
            if ($Offset.Value -ge $Text.Length -or $Text[$Offset.Value] -cne ':') {
                Throw-MrieRawVerifierFault -Code "JSON_COLON_EXPECTED"
            }
            $Offset.Value += 1
            $record.Add($key, (Read-MrieRawJsonValue -Text $Text -Offset $Offset -Depth ($Depth + 1)))
            if ($Offset.Value -ge $Text.Length) { Throw-MrieRawVerifierFault -Code "JSON_OBJECT_TRUNCATED" }
            if ($Text[$Offset.Value] -ceq '}') { $Offset.Value += 1; return $record }
            if ($Text[$Offset.Value] -cne ',') { Throw-MrieRawVerifierFault -Code "JSON_OBJECT_SEPARATOR_EXPECTED" }
            $Offset.Value += 1
        }
    }
    if ($character -ceq '[') {
        $Offset.Value += 1
        $items = [Collections.Generic.List[object]]::new()
        if ($Offset.Value -lt $Text.Length -and $Text[$Offset.Value] -ceq ']') {
            $Offset.Value += 1
            return ,(Get-MrieRawCollectionArray -Collection $items -Stage "JSON_ARRAY_EMPTY_INVENTORY")
        }
        while ($true) {
            $items.Add((Read-MrieRawJsonValue -Text $Text -Offset $Offset -Depth ($Depth + 1)))
            if ($Offset.Value -ge $Text.Length) { Throw-MrieRawVerifierFault -Code "JSON_ARRAY_TRUNCATED" }
            if ($Text[$Offset.Value] -ceq ']') { $Offset.Value += 1; return ,(Get-MrieRawCollectionArray -Collection $items -Stage "JSON_ARRAY_ITEM_INVENTORY") }
            if ($Text[$Offset.Value] -cne ',') { Throw-MrieRawVerifierFault -Code "JSON_ARRAY_SEPARATOR_EXPECTED" }
            $Offset.Value += 1
        }
    }
    foreach ($literal in @("false", "null", "true")) {
        if (
            ($Text.Length - $Offset.Value) -ge $literal.Length -and
            [string]::CompareOrdinal($Text, $Offset.Value, $literal, 0, $literal.Length) -eq 0
        ) {
            $Offset.Value += $literal.Length
            if ($literal -ceq "false") { return $false }
            if ($literal -ceq "true") { return $true }
            return $null
        }
    }
    $start = $Offset.Value
    while ($Offset.Value -lt $Text.Length -and ',]}'.IndexOf($Text[$Offset.Value]) -lt 0) {
        $Offset.Value += 1
    }
    Assert-MrieRawActiveDeadline -Stage "JSON_INTEGER_LEXEME_BEFORE"
    $lexeme = $Text.Substring($start, $Offset.Value - $start)
    Assert-MrieRawActiveDeadline -Stage "JSON_INTEGER_LEXEME_AFTER"
    if ($lexeme -cnotmatch '^(?:0|[1-9][0-9]*)$') {
        Throw-MrieRawVerifierFault -Code "JSON_NONCANONICAL_EXACT_INTEGER"
    }
    [int64]$integer = 0
    if (-not [int64]::TryParse(
        $lexeme,
        [Globalization.NumberStyles]::None,
        [Globalization.CultureInfo]::InvariantCulture,
        [ref]$integer
    )) {
        Throw-MrieRawVerifierFault -Code "JSON_INTEGER_RANGE_REFUSED"
    }
    if ($integer -gt 9007199254740991) { Throw-MrieRawVerifierFault -Code "JSON_SAFE_INTEGER_RANGE_REFUSED" }
    return $integer
}

function Add-MrieRawJsonString {
    param(
        [Parameter(Mandatory = $true)][Text.StringBuilder]$Builder,
        [AllowEmptyString()][string]$Value
    )
    $null = $Builder.Append('"')
    for ($valueIndex = 0; $valueIndex -lt $Value.Length; $valueIndex += 1) {
        $character = $Value[$valueIndex]
        if (($Builder.Length -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "JSON_STRING_SERIALIZE" }
        if ($Builder.Length -ge $script:MrieRawJsonOutputMaximumCharacters) {
            Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED"
        }
        $code = [int][char]$character
        if ($code -gt 127) { Throw-MrieRawVerifierFault -Code "JSON_OUTPUT_NON_ASCII_REFUSED" }
        if ($code -eq 8) { $null = $Builder.Append('\b') }
        elseif ($code -eq 9) { $null = $Builder.Append('\t') }
        elseif ($code -eq 10) { $null = $Builder.Append('\n') }
        elseif ($code -eq 12) { $null = $Builder.Append('\f') }
        elseif ($code -eq 13) { $null = $Builder.Append('\r') }
        elseif ($code -eq 34) { $null = $Builder.Append('\"') }
        elseif ($code -eq 92) { $null = $Builder.Append('\\') }
        elseif ($code -lt 32 -or $code -gt 126) { $null = $Builder.Append(('\u{0:x4}' -f $code)) }
        else { $null = $Builder.Append($character) }
    }
    $null = $Builder.Append('"')
    if ($Builder.Length -gt $script:MrieRawJsonOutputMaximumCharacters) {
        Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED"
    }
}

function Add-MrieRawJsonValue {
    param(
        [Parameter(Mandatory = $true)][Text.StringBuilder]$Builder,
        [AllowNull()][object]$Value,
        [Parameter(Mandatory = $true)][int]$Depth
    )
    Assert-MrieRawActiveDeadline -Stage "JSON_VALUE_SERIALIZE"
    if ($Depth -gt $script:MrieRawMaximumJsonDepth) { Throw-MrieRawVerifierFault -Code "JSON_OUTPUT_DEPTH_REFUSED" }
    if ($Builder.Length -gt $script:MrieRawJsonOutputMaximumCharacters) { Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED" }
    if ($null -eq $Value) { $null = $Builder.Append("null"); return }
    if ($Value -is [string]) { Add-MrieRawJsonString -Builder $Builder -Value $Value; return }
    if ($Value -is [bool]) { $null = $Builder.Append($(if ($Value) { "true" } else { "false" })); return }
    if ($Value -is [byte] -or $Value -is [int16] -or $Value -is [int32] -or $Value -is [int64] -or $Value -is [uint16] -or $Value -is [uint32]) {
        $null = $Builder.Append(([Convert]::ToString($Value, [Globalization.CultureInfo]::InvariantCulture)))
        return
    }
    if ($Value -is [Collections.IDictionary]) {
        $null = $Builder.Append('{')
        $first = $true
        foreach ($keyObject in $Value.Keys) {
            $key = [string]$keyObject
            if (-not $first) { $null = $Builder.Append(',') }
            $first = $false
            Add-MrieRawJsonString -Builder $Builder -Value $key
            $null = $Builder.Append(':')
            Add-MrieRawJsonValue -Builder $Builder -Value $Value[$keyObject] -Depth ($Depth + 1)
        }
        $null = $Builder.Append('}')
        return
    }
    if ($Value -is [Collections.IEnumerable]) {
        $null = $Builder.Append('[')
        $first = $true
        foreach ($item in $Value) {
            if (-not $first) { $null = $Builder.Append(',') }
            $first = $false
            Add-MrieRawJsonValue -Builder $Builder -Value $item -Depth ($Depth + 1)
        }
        $null = $Builder.Append(']')
        return
    }
    Throw-MrieRawVerifierFault -Code "JSON_OUTPUT_TYPE_REFUSED" -Detail $Value.GetType().FullName
}

function ConvertTo-MrieRawCanonicalJsonBytes {
    param(
        [Parameter(Mandatory = $true)][object]$Value,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_SERIALIZE_BEFORE"
    if ($MaximumBytes -le 1) { Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED" }
    $script:MrieRawJsonOutputMaximumCharacters = [int64]$MaximumBytes
    $initialCapacity = [Math]::Min($MaximumBytes, 65536)
    $builder = [Text.StringBuilder]::new($initialCapacity, $MaximumBytes)
    Add-MrieRawJsonValue -Builder $builder -Value $Value -Depth 0
    $null = $builder.Append("`n")
    if ($builder.Length -gt $MaximumBytes) { Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_UTF8_ENCODE_BEFORE"
    $bytes = [Text.UTF8Encoding]::new($false, $true).GetBytes($builder.ToString())
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_UTF8_ENCODE_AFTER"
    if ($bytes.Length -le 1 -or $bytes.Length -gt $MaximumBytes) {
        Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_OUTPUT_SIZE_REFUSED"
    }
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_SERIALIZE_AFTER"
    return ,$bytes
}

function ConvertFrom-MrieRawCanonicalJsonBytes {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_PARSE_BEFORE"
    if ($Bytes.Length -le 1 -or $Bytes.Length -gt $MaximumBytes -or $Bytes[$Bytes.Length - 1] -ne 10) {
        Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_SIZE_OR_FINAL_LF_REFUSED"
    }
    for ($index = 0; $index -lt $Bytes.Length - 1; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_BYTE_SCAN" }
        if ($Bytes[$index] -eq 10 -or $Bytes[$index] -eq 13 -or $Bytes[$index] -gt 126) {
            Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_NON_ASCII_OR_LINE_BREAK"
        }
    }
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_UTF8_DECODE_BEFORE"
    try { $text = [Text.UTF8Encoding]::new($false, $true).GetString($Bytes, 0, $Bytes.Length - 1) }
    catch { Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_UTF8_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_UTF8_DECODE_AFTER"
    $offset = 0
    $script:MrieRawJsonNodeBudget = [Math]::Min([int64]$MaximumBytes, $script:MrieRawJsonNodeMaximum)
    $script:MrieRawJsonNodeCount = [int64]0
    $value = Read-MrieRawJsonValue -Text $text -Offset ([ref]$offset) -Depth 0
    if ($offset -ne $text.Length) { Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_TRAILING_DATA" }
    $roundTrip = ConvertTo-MrieRawCanonicalJsonBytes -Value $value -MaximumBytes $MaximumBytes
    if (
        $roundTrip.Length -ne $Bytes.Length -or
        (Get-MrieRawSha256 -Bytes $roundTrip) -cne (Get-MrieRawSha256 -Bytes $Bytes)
    ) {
        Throw-MrieRawVerifierFault -Code "CANONICAL_JSON_ROUNDTRIP_MISMATCH"
    }
    Assert-MrieRawActiveDeadline -Stage "CANONICAL_JSON_PARSE_AFTER"
    return $value
}

function Read-MrieRawEnvelope {
    param(
        [Parameter(Mandatory = $true)][byte[]]$EnvelopeBytes,
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Bounds,
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks
    )
    $envelopeMaximum = [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "envelope_bytes" -Context "bounds")
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "ENVELOPE_PARSE_BEFORE"
    $envelope = ConvertFrom-MrieRawCanonicalJsonBytes -Bytes $EnvelopeBytes -MaximumBytes ([int]$envelopeMaximum)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "ENVELOPE_PARSE_AFTER"
    if ($envelope -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "ENVELOPE_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $envelope -Expected @("schema", "records") -Context "envelope" -RequireOrder
    if ([string]$envelope["schema"] -cne $script:MrieRawEnvelopeSchema) {
        Throw-MrieRawVerifierFault -Code "ENVELOPE_SCHEMA_MISMATCH"
    }
    $records = @($envelope["records"])
    if ($records.Count -ne 3) { Throw-MrieRawVerifierFault -Code "ENVELOPE_RECORD_COUNT_MISMATCH" }
    $payloads = [Collections.Generic.List[object]]::new()
    [int64]$aggregate = 0
    for ($index = 0; $index -lt 3; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "ENVELOPE_RECORD"
        $record = $records[$index]
        if ($record -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "ENVELOPE_RECORD_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $record -Expected @("name", "byte_count", "sha256", "base64") -Context ("records[{0}]" -f $index) -RequireOrder
        $name = [string]$record["name"]
        if ($name -cne $script:MrieRawRequiredRecordNames[$index]) {
            Throw-MrieRawVerifierFault -Code "ENVELOPE_RECORD_NAME_OR_ORDER_MISMATCH" -Detail $name
        }
        if ($record["byte_count"] -isnot [int64]) { Throw-MrieRawVerifierFault -Code "PAYLOAD_BYTE_COUNT_EXACT_INTEGER_REQUIRED" }
        $byteCount = [int64]$record["byte_count"]
        if ($byteCount -le 0) { Throw-MrieRawVerifierFault -Code "PAYLOAD_ZERO_LENGTH_REFUSED" -Detail $name }
        $maximum = if ($index -eq 0) {
            [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "csharp_payload_bytes" -Context "bounds")
        }
        elseif ($index -eq 1) {
            [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "dll_payload_bytes" -Context "bounds")
        }
        else {
            [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "provenance_payload_bytes" -Context "bounds")
        }
        if ($byteCount -gt $maximum -or $byteCount -gt [int]::MaxValue) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_SIZE_BOUND_EXCEEDED" -Detail $name
        }
        $sha256 = [string]$record["sha256"]
        if ($sha256 -cnotmatch '^[0-9A-F]{64}$') { Throw-MrieRawVerifierFault -Code "PAYLOAD_SHA256_FORMAT_REFUSED" -Detail $name }
        $base64 = [string]$record["base64"]
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_LEXEME_BEFORE"
        $base64LexemeAccepted = ($base64.Length -gt 0 -and ($base64.Length % 4) -eq 0 -and $base64 -cmatch '^[A-Za-z0-9+/]+={0,2}$')
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_LEXEME_AFTER"
        if (-not $base64LexemeAccepted) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_BASE64_LEXEME_REFUSED" -Detail $name
        }
        $expectedBase64Length = [int64](4 * [Math]::Ceiling($byteCount / 3.0))
        if ($base64.Length -ne $expectedBase64Length) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_BASE64_LENGTH_MISMATCH" -Detail $name
        }
        $prospectiveAggregate = $aggregate + $byteCount
        if ($prospectiveAggregate -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "aggregate_decoded_payload_bytes" -Context "bounds")) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_AGGREGATE_BOUND_EXCEEDED"
        }
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_DECODE_BEFORE"
        try { $decoded = [Convert]::FromBase64String($base64) }
        catch { Throw-MrieRawVerifierFault -Code "PAYLOAD_BASE64_DECODE_REFUSED" -Detail $name }
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_DECODE_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_REENCODE_BEFORE"
        $reencoded = [Convert]::ToBase64String($decoded)
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PAYLOAD_BASE64_REENCODE_AFTER"
        if ($decoded.Length -ne $byteCount -or $reencoded -cne $base64) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_BASE64_CANONICALITY_OR_COUNT_MISMATCH" -Detail $name
        }
        if ((Get-MrieRawSha256 -Bytes $decoded) -cne $sha256) {
            Throw-MrieRawVerifierFault -Code "PAYLOAD_SHA256_MISMATCH" -Detail $name
        }
        $aggregate = $prospectiveAggregate
        $payloads.Add([ordered]@{
            base64 = $base64
            byte_count = $byteCount
            bytes = $decoded
            name = $name
            sha256 = $sha256
        })
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "ENVELOPE_PARSE_AFTER"
    $payloadArray = Get-MrieRawCollectionArray -Collection $payloads -Stage "ENVELOPE_PAYLOAD_INVENTORY"
    return [ordered]@{ payloads = $payloadArray; schema = $script:MrieRawEnvelopeSchema }
}

function Assert-MrieRawByteRange {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][int64]$Offset,
        [Parameter(Mandatory = $true)][int64]$Count,
        [Parameter(Mandatory = $true)][string]$Context
    )
    if ($Offset -lt 0 -or $Count -lt 0 -or $Offset -gt $Bytes.LongLength -or $Count -gt ($Bytes.LongLength - $Offset)) {
        Throw-MrieRawVerifierFault -Code "BINARY_RANGE_TRUNCATED_OR_OVERFLOW" -Detail $Context
    }
}

function Get-MrieRawUInt16 {
    param([byte[]]$Bytes, [int64]$Offset, [string]$Context)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count 2 -Context $Context
    return [uint16]([uint16]$Bytes[[int]$Offset] -bor ([uint16]$Bytes[[int]($Offset + 1)] -shl 8))
}

function Get-MrieRawUInt32 {
    param([byte[]]$Bytes, [int64]$Offset, [string]$Context)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count 4 -Context $Context
    [uint32]$value = 0
    for ($index = 0; $index -lt 4; $index += 1) {
        $value = $value -bor ([uint32]$Bytes[[int]($Offset + $index)] -shl (8 * $index))
    }
    return $value
}

function Get-MrieRawUInt64 {
    param([byte[]]$Bytes, [int64]$Offset, [string]$Context)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count 8 -Context $Context
    return [BitConverter]::ToUInt64($Bytes, [int]$Offset)
}

function Get-MrieRawBytes {
    param([byte[]]$Bytes, [int64]$Offset, [int64]$Count, [string]$Context)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count $Count -Context $Context
    if ($Count -gt [int]::MaxValue) { Throw-MrieRawVerifierFault -Code "BINARY_SLICE_TOO_LARGE" -Detail $Context }
    Assert-MrieRawActiveDeadline -Stage "BINARY_SLICE_ALLOCATE_BEFORE"
    $result = [byte[]]::new([int]$Count)
    if ($Count -gt 0) { [Array]::Copy($Bytes, $Offset, $result, 0, $Count) }
    Assert-MrieRawActiveDeadline -Stage "BINARY_SLICE_COPY_AFTER"
    return ,$result
}

function Read-MrieRawAsciiZ {
    param(
        [byte[]]$Bytes,
        [int64]$Offset,
        [int]$MaximumBytes,
        [string]$Context
    )
    if ($MaximumBytes -le 0) { Throw-MrieRawVerifierFault -Code "ASCII_BOUND_INVALID" -Detail $Context }
    $builder = [Text.StringBuilder]::new()
    for ($index = 0; $index -lt $MaximumBytes; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "ASCII_Z_SCAN" }
        Assert-MrieRawByteRange -Bytes $Bytes -Offset ($Offset + $index) -Count 1 -Context $Context
        $value = $Bytes[[int]($Offset + $index)]
        if ($value -eq 0) {
            return [ordered]@{ byte_count = [int64]($index + 1); value = $builder.ToString() }
        }
        if ($value -lt 32 -or $value -gt 126) { Throw-MrieRawVerifierFault -Code "ASCII_STRING_BYTE_REFUSED" -Detail $Context }
        $null = $builder.Append([char]$value)
    }
    Throw-MrieRawVerifierFault -Code "ASCII_STRING_UNTERMINATED_OR_OVER_BOUND" -Detail $Context
}

function Test-MrieRawPowerOfTwo {
    param([uint32]$Value)
    return ($Value -ne 0 -and (($Value -band ($Value - 1)) -eq 0))
}

function Assert-MrieRawZeroRange {
    param([byte[]]$Bytes, [int64]$Offset, [int64]$Count, [string]$Context)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count $Count -Context $Context
    for ([int64]$index = 0; $index -lt $Count; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "ZERO_RANGE_SCAN" }
        if ($Bytes[[int]($Offset + $index)] -ne 0) {
            Throw-MrieRawVerifierFault -Code "NONZERO_RESERVED_OR_PADDING_BYTE" -Detail $Context
        }
    }
}

function Get-MrieRawSectionName {
    param([byte[]]$Bytes, [int64]$Offset)
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count 8 -Context "section_name"
    $builder = [Text.StringBuilder]::new()
    $terminated = $false
    for ($index = 0; $index -lt 8; $index += 1) {
        $value = $Bytes[[int]($Offset + $index)]
        if ($value -eq 0) { $terminated = $true; continue }
        if ($terminated -or $value -lt 33 -or $value -gt 126) {
            Throw-MrieRawVerifierFault -Code "SECTION_NAME_NONCANONICAL"
        }
        $null = $builder.Append([char]$value)
    }
    if ($builder.Length -eq 0) { Throw-MrieRawVerifierFault -Code "EMPTY_SECTION_NAME_REFUSED" }
    return $builder.ToString()
}

function Convert-MrieRawRvaToOffset {
    param(
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Pe,
        [Parameter(Mandatory = $true)][uint32]$Rva,
        [Parameter(Mandatory = $true)][uint32]$Size,
        [Parameter(Mandatory = $true)][string]$Context
    )
    [uint64]$end = [uint64]$Rva + [uint64]$Size
    if ($end -gt [uint32]::MaxValue + [uint64]1) { Throw-MrieRawVerifierFault -Code "RVA_RANGE_OVERFLOW" -Detail $Context }
    if ($Rva -lt [uint32]$Pe["size_of_headers"]) {
        Throw-MrieRawVerifierFault -Code "RVA_HEADER_ALIAS_REFUSED" -Detail $Context
    }
    $matches = [Collections.Generic.List[object]]::new()
    foreach ($section in @($Pe["sections"])) {
        [uint64]$startRva = [uint32]$section["virtual_address"]
        [uint64]$rawReach = [uint32]$section["raw_size"]
        [uint64]$candidateEnd = [uint64]$Rva + [uint64]$Size
        if ([uint64]$Rva -ge $startRva -and $candidateEnd -le ($startRva + $rawReach)) {
            $offset = [uint64]$section["raw_offset"] + ([uint64]$Rva - $startRva)
            if ($offset + [uint64]$Size -gt $Pe["bytes"].LongLength) {
                Throw-MrieRawVerifierFault -Code "RVA_MAP_OUTSIDE_FILE" -Detail $Context
            }
            $matches.Add([int64]$offset)
        }
    }
    if ($matches.Count -ne 1) { Throw-MrieRawVerifierFault -Code "RVA_UNMAPPED_OR_AMBIGUOUS" -Detail $Context }
    return [int64]$matches[0]
}

function Assert-MrieRawContractScalar {
    param(
        [Collections.IDictionary]$Contract,
        [string]$Name,
        [object]$Actual,
        [string]$Context
    )
    $expected = Get-MrieRawRequiredMember -Dictionary $Contract -Name $Name -Context "helper_contract"
    if ($expected -is [string]) {
        if ([string]$Actual -cne [string]$expected) { Throw-MrieRawVerifierFault -Code "HELPER_CONTRACT_SCALAR_MISMATCH" -Detail $Context }
        return
    }
    if ([uint64]$Actual -ne [uint64]$expected) { Throw-MrieRawVerifierFault -Code "HELPER_CONTRACT_SCALAR_MISMATCH" -Detail $Context }
}

function Assert-MrieRawCanonicalDosHeader {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][uint32]$PeOffset
    )
    if ($PeOffset -ne 0x80) { Throw-MrieRawVerifierFault -Code "DOS_E_LFANEW_NONCANONICAL" }
    $expected = [byte[]]@(
        0x4D,0x5A,0x90,0x00,0x03,0x00,0x00,0x00,0x04,0x00,0x00,0x00,0xFF,0xFF,0x00,0x00,
        0xB8,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x40,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
        0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
        0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x80,0x00,0x00,0x00,
        0x0E,0x1F,0xBA,0x0E,0x00,0xB4,0x09,0xCD,0x21,0xB8,0x01,0x4C,0xCD,0x21,0x54,0x68,
        0x69,0x73,0x20,0x70,0x72,0x6F,0x67,0x72,0x61,0x6D,0x20,0x63,0x61,0x6E,0x6E,0x6F,
        0x74,0x20,0x62,0x65,0x20,0x72,0x75,0x6E,0x20,0x69,0x6E,0x20,0x44,0x4F,0x53,0x20,
        0x6D,0x6F,0x64,0x65,0x2E,0x0D,0x0D,0x0A,0x24,0x00,0x00,0x00,0x00,0x00,0x00,0x00
    )
    for ($index = 0; $index -lt $expected.Length; $index += 1) {
        if ($Bytes[$index] -ne $expected[$index]) {
            Throw-MrieRawVerifierFault -Code "DOS_HEADER_OR_STUB_NONCANONICAL" -Detail ("0x{0:X}" -f $index)
        }
    }
}

function Read-MrieRawPeHeaders {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Contract,
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Bounds,
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_HEADERS_BEFORE"
    if ($Bytes.Length -lt 512 -or $Bytes[0] -ne 0x4D -or $Bytes[1] -ne 0x5A) {
        Throw-MrieRawVerifierFault -Code "DOS_MZ_HEADER_REQUIRED"
    }
    $peOffset = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset 0x3C -Context "dos.e_lfanew")
    if ($peOffset -lt 64 -or ($peOffset % 4) -ne 0) { Throw-MrieRawVerifierFault -Code "DOS_E_LFANEW_REFUSED" }
    Assert-MrieRawCanonicalDosHeader -Bytes $Bytes -PeOffset $peOffset
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $peOffset -Count 24 -Context "pe_signature_and_coff"
    if (
        $Bytes[[int]$peOffset] -ne 0x50 -or $Bytes[[int]($peOffset + 1)] -ne 0x45 -or
        $Bytes[[int]($peOffset + 2)] -ne 0 -or $Bytes[[int]($peOffset + 3)] -ne 0
    ) { Throw-MrieRawVerifierFault -Code "PE_SIGNATURE_REQUIRED" }

    $coffOffset = [int64]$peOffset + 4
    $machine = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset $coffOffset -Context "coff.machine")
    if ($machine -ne 0x014C -and $machine -ne 0x8664) { Throw-MrieRawVerifierFault -Code "PE_MACHINE_UNSUPPORTED" }
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_machine" -Actual $machine -Context "coff.machine"
    $numberOfSections = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($coffOffset + 2) -Context "coff.sections")
    $sectionBound = [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "pe_sections" -Context "bounds")
    if ($numberOfSections -le 0 -or $numberOfSections -gt $sectionBound) { Throw-MrieRawVerifierFault -Code "PE_SECTION_COUNT_REFUSED" }
    $timestamp = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($coffOffset + 4) -Context "coff.timestamp")
    if ($timestamp -ne 0) { Throw-MrieRawVerifierFault -Code "NONDETERMINISTIC_COFF_TIMESTAMP_REFUSED" }
    $symbolPointer = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($coffOffset + 8) -Context "coff.symbol_pointer")
    $symbolCount = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($coffOffset + 12) -Context "coff.symbol_count")
    if ($symbolPointer -ne 0 -or $symbolCount -ne 0) { Throw-MrieRawVerifierFault -Code "COFF_SYMBOL_TABLE_REFUSED" }
    $optionalSize = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($coffOffset + 16) -Context "coff.optional_size")
    $characteristics = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($coffOffset + 18) -Context "coff.characteristics")
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_coff_characteristics" -Actual $characteristics -Context "coff.characteristics"
    if (($characteristics -band 0x0002) -eq 0 -or ($characteristics -band 0x2000) -eq 0 -or ($characteristics -band 0x1000) -ne 0) {
        Throw-MrieRawVerifierFault -Code "COFF_IMAGE_CHARACTERISTICS_REFUSED"
    }

    $optionalOffset = $coffOffset + 20
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $optionalOffset -Count $optionalSize -Context "optional_header"
    $magic = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset $optionalOffset -Context "optional.magic")
    if (($magic -eq 0x10B -and $optionalSize -ne 224) -or ($magic -eq 0x20B -and $optionalSize -ne 240)) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_HEADER_MAGIC_OR_SIZE_REFUSED"
    }
    if ($magic -ne 0x10B -and $magic -ne 0x20B) { Throw-MrieRawVerifierFault -Code "OPTIONAL_HEADER_KIND_UNSUPPORTED" }
    if (($machine -eq 0x014C -and $magic -ne 0x10B) -or ($machine -eq 0x8664 -and $magic -ne 0x20B)) {
        Throw-MrieRawVerifierFault -Code "MACHINE_OPTIONAL_HEADER_MISMATCH"
    }
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_optional_header_magic" -Actual $magic -Context "optional.magic"
    $isPe32Plus = ($magic -eq 0x20B)
    $majorLinker = $Bytes[[int]($optionalOffset + 2)]
    $minorLinker = $Bytes[[int]($optionalOffset + 3)]
    $sizeOfCode = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 4) -Context "optional.size_code")
    $sizeOfInitializedData = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 8) -Context "optional.size_initialized_data")
    $sizeOfUninitializedData = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 12) -Context "optional.size_uninitialized_data")
    $entryPointRva = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 16) -Context "optional.entrypoint")
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_pe_entry_point_rva" -Actual $entryPointRva -Context "optional.entrypoint"
    if ($entryPointRva -eq 0) { Throw-MrieRawVerifierFault -Code "CLR_BOOTSTRAP_ENTRYPOINT_REQUIRED" }
    $baseOfCode = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 20) -Context "optional.base_of_code")
    $baseOfData = if ($isPe32Plus) { [uint32]0 } else { [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 24) -Context "optional.base_of_data") }
    $imageBase = if ($isPe32Plus) { [uint64](Get-MrieRawUInt64 -Bytes $Bytes -Offset ($optionalOffset + 24) -Context "optional.image_base") } else { [uint64](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 28) -Context "optional.image_base") }
    $sectionAlignment = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 32) -Context "optional.section_alignment")
    $fileAlignment = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 36) -Context "optional.file_alignment")
    if (
        -not (Test-MrieRawPowerOfTwo -Value $fileAlignment) -or $fileAlignment -lt 512 -or $fileAlignment -gt 65536 -or
        -not (Test-MrieRawPowerOfTwo -Value $sectionAlignment) -or $sectionAlignment -lt $fileAlignment
    ) { Throw-MrieRawVerifierFault -Code "PE_ALIGNMENT_REFUSED" }
    if ($majorLinker -ne 0 -or $minorLinker -ne 0 -or $sizeOfUninitializedData -ne 0 -or $imageBase -lt 0x10000 -or ($imageBase % 0x10000) -ne 0) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_LINKER_UNINITIALIZED_OR_IMAGEBASE_REFUSED"
    }
    $majorOs = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 40) -Context "optional.os_major")
    $minorOs = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 42) -Context "optional.os_minor")
    $majorImage = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 44) -Context "optional.image_major")
    $minorImage = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 46) -Context "optional.image_minor")
    $majorSubsystem = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 48) -Context "optional.subsystem_major")
    $minorSubsystem = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 50) -Context "optional.subsystem_minor")
    if ($majorOs -lt 4 -or $majorImage -ne 0 -or $minorImage -ne 0 -or $majorSubsystem -lt 4) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_VERSION_FIELDS_REFUSED"
    }
    $win32Version = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 52) -Context "optional.win32_version")
    if ($win32Version -ne 0) { Throw-MrieRawVerifierFault -Code "OPTIONAL_WIN32_VERSION_REFUSED" }
    $sizeOfImage = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 56) -Context "optional.size_image")
    $sizeOfHeaders = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 60) -Context "optional.size_headers")
    if (
        $sizeOfHeaders -eq 0 -or ($sizeOfHeaders % $fileAlignment) -ne 0 -or $sizeOfHeaders -gt $Bytes.Length -or
        $sizeOfImage -eq 0 -or ($sizeOfImage % $sectionAlignment) -ne 0
    ) { Throw-MrieRawVerifierFault -Code "PE_IMAGE_OR_HEADER_SIZE_REFUSED" }
    $checksum = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 64) -Context "optional.checksum")
    $subsystem = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 68) -Context "optional.subsystem")
    $dllCharacteristics = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($optionalOffset + 70) -Context "optional.dll_characteristics")
    $expectedDllCharacteristics = $(if ($isPe32Plus) { [uint16]0x8560 } else { [uint16]0x8540 })
    if ($checksum -ne 0 -or $subsystem -ne 3 -or $dllCharacteristics -ne $expectedDllCharacteristics) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_CHECKSUM_SUBSYSTEM_OR_DLL_CHARACTERISTICS_REFUSED"
    }
    if ($isPe32Plus) {
        $stackReserve = [uint64](Get-MrieRawUInt64 -Bytes $Bytes -Offset ($optionalOffset + 72) -Context "optional.stack_reserve")
        $stackCommit = [uint64](Get-MrieRawUInt64 -Bytes $Bytes -Offset ($optionalOffset + 80) -Context "optional.stack_commit")
        $heapReserve = [uint64](Get-MrieRawUInt64 -Bytes $Bytes -Offset ($optionalOffset + 88) -Context "optional.heap_reserve")
        $heapCommit = [uint64](Get-MrieRawUInt64 -Bytes $Bytes -Offset ($optionalOffset + 96) -Context "optional.heap_commit")
    }
    else {
        $stackReserve = [uint64](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 72) -Context "optional.stack_reserve")
        $stackCommit = [uint64](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 76) -Context "optional.stack_commit")
        $heapReserve = [uint64](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 80) -Context "optional.heap_reserve")
        $heapCommit = [uint64](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + 84) -Context "optional.heap_commit")
    }
    if ($stackCommit -eq 0 -or $stackReserve -lt $stackCommit -or $heapCommit -eq 0 -or $heapReserve -lt $heapCommit) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_STACK_OR_HEAP_BOUNDS_REFUSED"
    }
    $loaderFlagsOffset = if ($isPe32Plus) { 104 } else { 88 }
    $directoryCountOffset = if ($isPe32Plus) { 108 } else { 92 }
    $directoryOffset = if ($isPe32Plus) { 112 } else { 96 }
    if ((Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + $loaderFlagsOffset) -Context "optional.loader_flags") -ne 0) {
        Throw-MrieRawVerifierFault -Code "OPTIONAL_LOADER_FLAGS_REFUSED"
    }
    $directoryCount = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + $directoryCountOffset) -Context "optional.directory_count")
    if ($directoryCount -ne [uint32](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "data_directories" -Context "bounds") -or $directoryCount -ne 16) {
        Throw-MrieRawVerifierFault -Code "PE_DATA_DIRECTORY_COUNT_REFUSED"
    }
    $directoryNames = @(
        "export", "import", "resource", "exception", "security", "base_relocation", "debug", "architecture",
        "global_pointer", "tls", "load_config", "bound_import", "iat", "delay_import", "cli", "reserved"
    )
    $directories = [Collections.Generic.List[object]]::new()
    for ($index = 0; $index -lt 16; $index += 1) {
        $rva = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + $directoryOffset + (8 * $index)) -Context ("directory.{0}.rva" -f $index))
        $size = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($optionalOffset + $directoryOffset + (8 * $index) + 4) -Context ("directory.{0}.size" -f $index))
        if (($rva -eq 0) -ne ($size -eq 0)) { Throw-MrieRawVerifierFault -Code "PE_DATA_DIRECTORY_PARTIAL_ZERO" -Detail $directoryNames[$index] }
        $directories.Add([ordered]@{ index = [int64]$index; name = $directoryNames[$index]; rva = [int64]$rva; size = [int64]$size })
    }
    $expectedDirectories = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "data_directories" -Context "helper_contract")
    if ($expectedDirectories.Count -ne 16) { Throw-MrieRawVerifierFault -Code "CONTRACT_DATA_DIRECTORY_COUNT_MISMATCH" }
    for ($index = 0; $index -lt 16; $index += 1) {
        $expected = $expectedDirectories[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CONTRACT_DATA_DIRECTORY_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("index", "name", "rva", "size") -Context ("contract.data_directories[{0}]" -f $index)
        if (
            [int64]$expected["index"] -ne $index -or [string]$expected["name"] -cne $directoryNames[$index] -or
            [uint32]$expected["rva"] -ne [uint32]$directories[$index]["rva"] -or
            [uint32]$expected["size"] -ne [uint32]$directories[$index]["size"]
        ) { Throw-MrieRawVerifierFault -Code "CONTRACT_DATA_DIRECTORY_MISMATCH" -Detail $directoryNames[$index] }
    }

    $sectionTableOffset = $optionalOffset + $optionalSize
    $sectionTableSize = [int64]$numberOfSections * 40
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $sectionTableOffset -Count $sectionTableSize -Context "section_table"
    if ($sectionTableOffset + $sectionTableSize -gt $sizeOfHeaders) { Throw-MrieRawVerifierFault -Code "SECTION_TABLE_EXCEEDS_HEADERS" }
    $expectedSections = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "sections" -Context "helper_contract")
    if ($expectedSections.Count -ne $numberOfSections) { Throw-MrieRawVerifierFault -Code "CONTRACT_SECTION_COUNT_MISMATCH" }
    $sections = [Collections.Generic.List[object]]::new()
    $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index = 0; $index -lt $numberOfSections; $index += 1) {
        $offset = $sectionTableOffset + (40 * $index)
        $name = Get-MrieRawSectionName -Bytes $Bytes -Offset $offset
        if (-not $names.Add($name)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_SECTION_NAME" -Detail $name }
        $virtualSize = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 8) -Context "section.virtual_size")
        $virtualAddress = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 12) -Context "section.virtual_address")
        $rawSize = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 16) -Context "section.raw_size")
        $rawOffset = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 20) -Context "section.raw_offset")
        $relocationPointer = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 24) -Context "section.relocation_pointer")
        $linePointer = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 28) -Context "section.line_pointer")
        $relocationCount = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($offset + 32) -Context "section.relocation_count")
        $lineCount = [uint16](Get-MrieRawUInt16 -Bytes $Bytes -Offset ($offset + 34) -Context "section.line_count")
        $sectionCharacteristics = [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset ($offset + 36) -Context "section.characteristics")
        if ($relocationPointer -ne 0 -or $linePointer -ne 0 -or $relocationCount -ne 0 -or $lineCount -ne 0) {
            Throw-MrieRawVerifierFault -Code "COFF_SECTION_RELOCATION_OR_LINE_TABLE_REFUSED" -Detail $name
        }
        if (
            $virtualSize -eq 0 -or $virtualAddress -lt $sizeOfHeaders -or ($virtualAddress % $sectionAlignment) -ne 0 -or
            $rawSize -eq 0 -or ($rawSize % $fileAlignment) -ne 0 -or $rawOffset -lt $sizeOfHeaders -or
            ($rawOffset % $fileAlignment) -ne 0
        ) { Throw-MrieRawVerifierFault -Code "SECTION_ALIGNMENT_OR_SIZE_REFUSED" -Detail $name }
        Assert-MrieRawByteRange -Bytes $Bytes -Offset $rawOffset -Count $rawSize -Context ("section." + $name)
        $expected = $expectedSections[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CONTRACT_SECTION_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("characteristics", "name", "raw_offset", "raw_size", "virtual_address", "virtual_size") -Context ("contract.sections[{0}]" -f $index)
        if (
            [string]$expected["name"] -cne $name -or [uint32]$expected["characteristics"] -ne $sectionCharacteristics -or
            [uint32]$expected["raw_offset"] -ne $rawOffset -or [uint32]$expected["raw_size"] -ne $rawSize -or
            [uint32]$expected["virtual_address"] -ne $virtualAddress -or [uint32]$expected["virtual_size"] -ne $virtualSize
        ) { Throw-MrieRawVerifierFault -Code "CONTRACT_SECTION_MISMATCH" -Detail $name }
        $sections.Add([ordered]@{
            characteristics = [int64]$sectionCharacteristics
            name = $name
            raw_offset = [int64]$rawOffset
            raw_size = [int64]$rawSize
            virtual_address = [int64]$virtualAddress
            virtual_size = [int64]$virtualSize
        })
    }
    if ($sections.Count -ne 2 -or [string]$sections[0]["name"] -cne ".text" -or [string]$sections[1]["name"] -cne ".reloc") {
        Throw-MrieRawVerifierFault -Code "EXACT_TEXT_AND_RELOC_SECTION_SET_REQUIRED"
    }
    if ([uint32]$sections[0]["characteristics"] -ne 0x60000020 -or [uint32]$sections[1]["characteristics"] -ne 0x42000040) {
        Throw-MrieRawVerifierFault -Code "TEXT_OR_RELOC_SECTION_CHARACTERISTICS_MISMATCH"
    }
    [uint64]$observedCodeSize = 0
    [uint64]$observedInitializedSize = 0
    $executableSections = [Collections.Generic.List[object]]::new()
    foreach ($section in $sections) {
        $sectionFlags = [uint32]$section["characteristics"]
        if (($sectionFlags -band 0x00000020) -ne 0) { $observedCodeSize += [uint32]$section["raw_size"] }
        if (($sectionFlags -band 0x00000040) -ne 0) { $observedInitializedSize += [uint32]$section["raw_size"] }
        if (($sectionFlags -band 0x20000000) -ne 0) { $executableSections.Add($section) }
    }
    if (
        $observedCodeSize -ne $sizeOfCode -or $observedInitializedSize -ne $sizeOfInitializedData -or
        $executableSections.Count -ne 1 -or [string]$executableSections[0]["name"] -cne ".text" -or
        [uint32]$executableSections[0]["virtual_address"] -ne $baseOfCode
    ) { Throw-MrieRawVerifierFault -Code "OPTIONAL_SECTION_AGGREGATE_MISMATCH" }
    if (-not $isPe32Plus -and $baseOfData -ne [uint32]$sections[1]["virtual_address"]) { Throw-MrieRawVerifierFault -Code "PE32_BASE_OF_DATA_MISMATCH" }

    [object[]]$rawOrdered = $sections.ToArray()
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_RAW_SORT_BEFORE"
    for ($sortIndex = 1; $sortIndex -lt $rawOrdered.Count; $sortIndex += 1) {
        $candidate = $rawOrdered[$sortIndex]
        [int64]$candidateKey = $candidate["raw_offset"]
        $sortCursor = $sortIndex - 1
        while ($sortCursor -ge 0) {
            [int64]$priorKey = $rawOrdered[$sortCursor]["raw_offset"]
            if ($priorKey -eq $candidateKey) { Throw-MrieRawVerifierFault -Code "OVERLAPPING_SECTION_RAW_RANGES" }
            if ($priorKey -lt $candidateKey) { break }
            $rawOrdered[$sortCursor + 1] = $rawOrdered[$sortCursor]
            $sortCursor -= 1
        }
        $rawOrdered[$sortCursor + 1] = $candidate
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_RAW_SORT_AFTER"
    [int64]$rawCursor = $sizeOfHeaders
    foreach ($section in $rawOrdered) {
        if ([int64]$section["raw_offset"] -lt $rawCursor) { Throw-MrieRawVerifierFault -Code "OVERLAPPING_SECTION_RAW_RANGES" }
        if ([int64]$section["raw_offset"] -gt $rawCursor) {
            Assert-MrieRawZeroRange -Bytes $Bytes -Offset $rawCursor -Count ([int64]$section["raw_offset"] - $rawCursor) -Context "inter_section_file_gap"
        }
        $rawCursor = [int64]$section["raw_offset"] + [int64]$section["raw_size"]
    }
    if ($rawCursor -ne $Bytes.LongLength) { Throw-MrieRawVerifierFault -Code "PE_OVERLAY_OR_TRAILING_DATA_REFUSED" }
    Assert-MrieRawZeroRange -Bytes $Bytes -Offset ($sectionTableOffset + $sectionTableSize) -Count ($sizeOfHeaders - ($sectionTableOffset + $sectionTableSize)) -Context "header_padding"

    [object[]]$virtualOrdered = $sections.ToArray()
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_VIRTUAL_SORT_BEFORE"
    for ($sortIndex = 1; $sortIndex -lt $virtualOrdered.Count; $sortIndex += 1) {
        $candidate = $virtualOrdered[$sortIndex]
        [int64]$candidateKey = $candidate["virtual_address"]
        $sortCursor = $sortIndex - 1
        while ($sortCursor -ge 0) {
            [int64]$priorKey = $virtualOrdered[$sortCursor]["virtual_address"]
            if ($priorKey -eq $candidateKey) { Throw-MrieRawVerifierFault -Code "OVERLAPPING_SECTION_VIRTUAL_RANGES" }
            if ($priorKey -lt $candidateKey) { break }
            $virtualOrdered[$sortCursor + 1] = $virtualOrdered[$sortCursor]
            $sortCursor -= 1
        }
        $virtualOrdered[$sortCursor + 1] = $candidate
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SECTION_VIRTUAL_SORT_AFTER"
    [uint64]$virtualCursor = [uint64]$sizeOfHeaders
    foreach ($section in $virtualOrdered) {
        [uint64]$start = [int64]$section["virtual_address"]
        [uint64]$span = [Math]::Max([int64]$section["virtual_size"], [int64]$section["raw_size"])
        if ($start -lt $virtualCursor) { Throw-MrieRawVerifierFault -Code "OVERLAPPING_SECTION_VIRTUAL_RANGES" }
        $virtualCursor = $start + $span
    }
    $expectedImageSize = (($virtualCursor + $sectionAlignment - 1) / $sectionAlignment)
    $expectedImageSize = [uint64][Math]::Floor($expectedImageSize) * $sectionAlignment
    if ($virtualCursor -gt $sizeOfImage -or $expectedImageSize -ne $sizeOfImage) { Throw-MrieRawVerifierFault -Code "SECTION_RANGE_OR_SIZE_OF_IMAGE_MISMATCH" }

    $pe = [ordered]@{
        bytes = $Bytes
        characteristics = [int64]$characteristics
        coff_timestamp = [int64]$timestamp
        data_directories = Get-MrieRawCollectionArray -Collection $directories -Stage "PE_DIRECTORY_INVENTORY"
        entry_point_rva = [int64]$entryPointRva
        file_alignment = [int64]$fileAlignment
        image_base = [uint64]$imageBase
        is_pe32_plus = $isPe32Plus
        machine = [int64]$machine
        optional_magic = [int64]$magic
        pe_offset = [int64]$peOffset
        section_alignment = [int64]$sectionAlignment
        sections = Get-MrieRawCollectionArray -Collection $sections -Stage "PE_SECTION_INVENTORY"
        size_of_headers = [int64]$sizeOfHeaders
        size_of_image = [int64]$sizeOfImage
    }
    foreach ($directory in @($pe["data_directories"])) {
        if ([uint32]$directory["rva"] -ne 0) {
            if ([int64]$directory["index"] -eq 4) { Throw-MrieRawVerifierFault -Code "AUTHENTICODE_SECURITY_DIRECTORY_REFUSED" }
            $null = Convert-MrieRawRvaToOffset -Pe $pe -Rva ([uint32]$directory["rva"]) -Size ([uint32]$directory["size"]) -Context ("directory." + [string]$directory["name"])
        }
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_HEADERS_AFTER"
    return $pe
}

function Add-MrieRawAccountedRange {
    param(
        [Parameter(Mandatory = $true)][Collections.Generic.List[object]]$Ranges,
        [Parameter(Mandatory = $true)][int64]$Offset,
        [Parameter(Mandatory = $true)][int64]$Count,
        [Parameter(Mandatory = $true)][string]$Kind,
        [Parameter(Mandatory = $true)][byte[]]$Bytes
    )
    if ($Count -le 0) { Throw-MrieRawVerifierFault -Code "ACCOUNTED_RANGE_EMPTY" -Detail $Kind }
    Assert-MrieRawByteRange -Bytes $Bytes -Offset $Offset -Count $Count -Context ("accounted." + $Kind)
    $end = $Offset + $Count
    foreach ($existing in $Ranges) {
        Assert-MrieRawActiveDeadline -Stage "ACCOUNTED_RANGE_OVERLAP_SCAN"
        $existingOffset = [int64]$existing["offset"]
        $existingEnd = $existingOffset + [int64]$existing["count"]
        if ($Offset -lt $existingEnd -and $existingOffset -lt $end) {
            Throw-MrieRawVerifierFault -Code "OVERLAPPING_OR_ALIASED_ACCOUNTED_RANGE" -Detail ($Kind + "::" + [string]$existing["kind"])
        }
    }
    $Ranges.Add([ordered]@{ count = $Count; kind = $Kind; offset = $Offset })
}

function Test-MrieRawOffsetAccounted {
    param([Collections.Generic.List[object]]$Ranges, [int64]$Offset)
    foreach ($range in $Ranges) {
        if ($Offset -ge [int64]$range["offset"] -and $Offset -lt ([int64]$range["offset"] + [int64]$range["count"])) {
            return $true
        }
    }
    return $false
}

function Read-MrieRawPeImports {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Contract,
        [Collections.Generic.List[object]]$AccountedRanges,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_IMPORTS_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $directory = @($Pe["data_directories"])[1]
    if ([uint32]$directory["rva"] -eq 0 -or [uint32]$directory["size"] -ne 40) {
        Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_IMPORT_DESCRIPTOR_REQUIRED"
    }
    $offset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva ([uint32]$directory["rva"]) -Size ([uint32]$directory["size"]) -Context "import_directory"
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $offset -Count 40 -Kind "import_directory" -Bytes $bytes
    $originalFirstThunk = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset $offset -Context "import.original_first_thunk")
    $timestamp = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 4) -Context "import.timestamp")
    $forwarderChain = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 8) -Context "import.forwarder_chain")
    $nameRva = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 12) -Context "import.name_rva")
    $firstThunk = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 16) -Context "import.first_thunk")
    if ($originalFirstThunk -eq 0 -or $timestamp -ne 0 -or $forwarderChain -ne 0 -or $nameRva -eq 0 -or $firstThunk -eq 0) {
        Throw-MrieRawVerifierFault -Code "IMPORT_DESCRIPTOR_FIELDS_REFUSED"
    }
    Assert-MrieRawZeroRange -Bytes $bytes -Offset ($offset + 20) -Count 20 -Context "import_terminator"
    $nameOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $nameRva -Size 1 -Context "import.dll_name"
    $dllName = Read-MrieRawAsciiZ -Bytes $bytes -Offset $nameOffset -MaximumBytes 64 -Context "import.dll_name"
    if ([string]$dllName["value"] -cne "mscoree.dll") { Throw-MrieRawVerifierFault -Code "PE_IMPORT_DLL_REFUSED" }
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $nameOffset -Count ([int64]$dllName["byte_count"]) -Kind "import_dll_name" -Bytes $bytes
    $pointerSize = if ([bool]$Pe["is_pe32_plus"]) { 8 } else { 4 }
    $lookupOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $originalFirstThunk -Size ([uint32](2 * $pointerSize)) -Context "import.lookup_table"
    $iatOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $firstThunk -Size ([uint32](2 * $pointerSize)) -Context "import.iat"
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $lookupOffset -Count (2 * $pointerSize) -Kind "import_lookup_table" -Bytes $bytes
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $iatOffset -Count (2 * $pointerSize) -Kind "import_iat" -Bytes $bytes
    $lookupValue = if ($pointerSize -eq 8) { Get-MrieRawUInt64 -Bytes $bytes -Offset $lookupOffset -Context "import.lookup" } else { Get-MrieRawUInt32 -Bytes $bytes -Offset $lookupOffset -Context "import.lookup" }
    $lookupTerminator = if ($pointerSize -eq 8) { Get-MrieRawUInt64 -Bytes $bytes -Offset ($lookupOffset + $pointerSize) -Context "import.lookup_terminator" } else { Get-MrieRawUInt32 -Bytes $bytes -Offset ($lookupOffset + $pointerSize) -Context "import.lookup_terminator" }
    $iatValue = if ($pointerSize -eq 8) { Get-MrieRawUInt64 -Bytes $bytes -Offset $iatOffset -Context "import.iat_value" } else { Get-MrieRawUInt32 -Bytes $bytes -Offset $iatOffset -Context "import.iat_value" }
    $iatTerminator = if ($pointerSize -eq 8) { Get-MrieRawUInt64 -Bytes $bytes -Offset ($iatOffset + $pointerSize) -Context "import.iat_terminator" } else { Get-MrieRawUInt32 -Bytes $bytes -Offset ($iatOffset + $pointerSize) -Context "import.iat_terminator" }
    $ordinalMask = if ($pointerSize -eq 8) { [uint64]0x8000000000000000 } else { [uint64]0x80000000 }
    if (
        [uint64]$lookupValue -eq 0 -or ([uint64]$lookupValue -band $ordinalMask) -ne 0 -or
        [uint64]$lookupTerminator -ne 0 -or [uint64]$iatValue -ne [uint64]$lookupValue -or [uint64]$iatTerminator -ne 0 -or
        [uint64]$lookupValue -gt [uint32]::MaxValue
    ) { Throw-MrieRawVerifierFault -Code "IMPORT_THUNK_SHAPE_REFUSED" }
    $hintNameRva = [uint32]$lookupValue
    $hintNameOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $hintNameRva -Size 3 -Context "import.hint_name"
    $hint = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset $hintNameOffset -Context "import.hint")
    if ($hint -ne 0) { Throw-MrieRawVerifierFault -Code "IMPORT_HINT_NONZERO_REFUSED" }
    $functionName = Read-MrieRawAsciiZ -Bytes $bytes -Offset ($hintNameOffset + 2) -MaximumBytes 64 -Context "import.function_name"
    if ([string]$functionName["value"] -cne "_CorDllMain") { Throw-MrieRawVerifierFault -Code "CLR_BOOTSTRAP_IMPORT_REQUIRED" }
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $hintNameOffset -Count (2 + [int64]$functionName["byte_count"]) -Kind "import_hint_name" -Bytes $bytes
    $iatDirectory = @($Pe["data_directories"])[12]
    if ([uint32]$iatDirectory["rva"] -ne $firstThunk -or [uint32]$iatDirectory["size"] -ne (2 * $pointerSize)) {
        Throw-MrieRawVerifierFault -Code "IAT_DIRECTORY_MISMATCH"
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_IMPORTS_AFTER"
    return [ordered]@{
        dll = "mscoree.dll"
        function = "_CorDllMain"
        iat_rva = [int64]$firstThunk
        lookup_rva = [int64]$originalFirstThunk
    }
}

function Read-MrieRawPeRelocations {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Contract,
        [Collections.Generic.List[object]]$AccountedRanges,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_RELOCATIONS_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $directory = @($Pe["data_directories"])[5]
    if ([uint32]$directory["rva"] -eq 0 -or [uint32]$directory["size"] -lt 8) {
        Throw-MrieRawVerifierFault -Code "BASE_RELOCATION_DIRECTORY_REQUIRED"
    }
    $offset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva ([uint32]$directory["rva"]) -Size ([uint32]$directory["size"]) -Context "base_relocations"
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $offset -Count ([uint32]$directory["size"]) -Kind "base_relocations" -Bytes $bytes
    $expectedRvas = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "allowed_relocation_rvas" -Context "helper_contract")
    if ($expectedRvas.Count -gt 4096) { Throw-MrieRawVerifierFault -Code "RELOCATION_CONTRACT_COUNT_REFUSED" }
    $observed = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $expectedRvas.Count))
    $seenPages = [Collections.Generic.HashSet[uint32]]::new()
    $seenTargets = [Collections.Generic.HashSet[uint32]]::new()
    [int64]$cursor = 0
    [int64]$blockCount = 0
    [int64]$previousPage = -1
    $requiredType = if ([bool]$Pe["is_pe32_plus"]) { 10 } else { 3 }
    while ($cursor -lt [uint32]$directory["size"]) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_RELOCATIONS"
        $blockCount += 1
        if ($blockCount -gt 64) { Throw-MrieRawVerifierFault -Code "RELOCATION_BLOCK_COUNT_REFUSED" }
        if ([uint32]$directory["size"] - $cursor -lt 8) { Throw-MrieRawVerifierFault -Code "RELOCATION_BLOCK_TRUNCATED" }
        $pageRva = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + $cursor) -Context "relocation.page_rva")
        $blockSize = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + $cursor + 4) -Context "relocation.block_size")
        if (
            $pageRva -eq 0 -or ($pageRva % 4096) -ne 0 -or $pageRva -le $previousPage -or -not $seenPages.Add($pageRva) -or
            $blockSize -lt 8 -or ($blockSize % 4) -ne 0 -or $blockSize -gt ([uint32]$directory["size"] - $cursor)
        ) {
            Throw-MrieRawVerifierFault -Code "RELOCATION_BLOCK_SHAPE_REFUSED"
        }
        $previousPage = [int64]$pageRva
        $entryCount = ($blockSize - 8) / 2
        [int64]$previousWithinPage = -1
        $absolutePaddingSeen = $false
        for ($index = 0; $index -lt $entryCount; $index += 1) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_RELOCATION_ENTRY"
            $entry = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($offset + $cursor + 8 + (2 * $index)) -Context "relocation.entry")
            $type = ($entry -shr 12) -band 0xF
            $withinPage = $entry -band 0xFFF
            if ($type -eq 0) {
                if ($withinPage -ne 0 -or $absolutePaddingSeen -or $index -ne ($entryCount - 1)) { Throw-MrieRawVerifierFault -Code "RELOCATION_ABSOLUTE_PADDING_NONCANONICAL" }
                $absolutePaddingSeen = $true
                continue
            }
            if ($absolutePaddingSeen -or [int64]$withinPage -le $previousWithinPage) { Throw-MrieRawVerifierFault -Code "RELOCATION_ENTRY_ORDER_REFUSED" }
            if ($type -ne $requiredType) { Throw-MrieRawVerifierFault -Code "RELOCATION_TYPE_REFUSED" }
            $targetRva = [uint32]($pageRva + $withinPage)
            $targetSize = if ($requiredType -eq 10) { 8 } else { 4 }
            $null = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $targetRva -Size $targetSize -Context "relocation.target"
            if (-not $seenTargets.Add($targetRva)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_RELOCATION_TARGET_REFUSED" }
            if ($observed.Count -ge 4096 -or $observed.Count -ge $expectedRvas.Count) { Throw-MrieRawVerifierFault -Code "RELOCATION_TARGET_COUNT_REFUSED" }
            $observed.Add([int64]$targetRva)
            $previousWithinPage = [int64]$withinPage
        }
        $cursor += $blockSize
    }
    if ($cursor -ne [uint32]$directory["size"] -or $observed.Count -ne $expectedRvas.Count) {
        Throw-MrieRawVerifierFault -Code "RELOCATION_DIRECTORY_OR_CONTRACT_COUNT_MISMATCH"
    }
    $observedArray = @(Get-MrieRawCollectionArray -Collection $observed -Stage "RELOCATION_INVENTORY")
    [int64]$previousExpected = -1
    for ($index = 0; $index -lt $expectedRvas.Count; $index += 1) {
        if ($expectedRvas[$index] -isnot [int64]) { Throw-MrieRawVerifierFault -Code "RELOCATION_CONTRACT_EXACT_INTEGER_REQUIRED" }
        $expected = [int64]$expectedRvas[$index]
        if ($expected -le $previousExpected) { Throw-MrieRawVerifierFault -Code "RELOCATION_CONTRACT_CANONICAL_ORDER_REQUIRED" }
        if ([int64]$observedArray[$index] -ne $expected) { Throw-MrieRawVerifierFault -Code "RELOCATION_TARGET_CONTRACT_MISMATCH" }
        $previousExpected = $expected
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PE_RELOCATIONS_AFTER"
    return ,$observedArray
}

function Read-MrieRawCliHeader {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Contract,
        [Collections.Generic.List[object]]$AccountedRanges,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "CLI_HEADER_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $directories = @($Pe["data_directories"])
    foreach ($index in @(0, 2, 3, 4, 6, 7, 8, 9, 10, 11, 13, 15)) {
        if ([uint32]$directories[$index]["rva"] -ne 0 -or [uint32]$directories[$index]["size"] -ne 0) {
            Throw-MrieRawVerifierFault -Code "PROHIBITED_PE_DATA_DIRECTORY_PRESENT" -Detail ([string]$directories[$index]["name"])
        }
    }
    $cliDirectory = $directories[14]
    if ([uint32]$cliDirectory["rva"] -eq 0 -or [uint32]$cliDirectory["size"] -ne 72) {
        Throw-MrieRawVerifierFault -Code "EXACT_CLI_HEADER_REQUIRED"
    }
    $offset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva ([uint32]$cliDirectory["rva"]) -Size 72 -Context "cli_header"
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $offset -Count 72 -Kind "cli_header" -Bytes $bytes
    if ((Get-MrieRawUInt32 -Bytes $bytes -Offset $offset -Context "cli.cb") -ne 72) { Throw-MrieRawVerifierFault -Code "CLI_HEADER_SIZE_MISMATCH" }
    $major = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($offset + 4) -Context "cli.runtime_major")
    $minor = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($offset + 6) -Context "cli.runtime_minor")
    $metadataRva = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 8) -Context "cli.metadata_rva")
    $metadataSize = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 12) -Context "cli.metadata_size")
    if ($metadataRva -eq 0 -or $metadataSize -lt 32) { Throw-MrieRawVerifierFault -Code "CLI_METADATA_DIRECTORY_REFUSED" }
    $flags = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 16) -Context "cli.flags")
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_cor_flags" -Actual $flags -Context "cli.flags"
    $expectedArchitectureFlags = if ([bool]$Pe["is_pe32_plus"]) { [uint32]0x00000001 } else { [uint32]0x00000003 }
    if ($flags -ne $expectedArchitectureFlags) {
        Throw-MrieRawVerifierFault -Code "CLI_ILONLY_FLAGS_REFUSED"
    }
    $entryPointToken = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 20) -Context "cli.entrypoint_token")
    if ($entryPointToken -ne 0) { Throw-MrieRawVerifierFault -Code "MANAGED_OR_NATIVE_ENTRYPOINT_REFUSED" }
    $managedResourcesRva = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 24) -Context "cli.resources_rva")
    $managedResourcesSize = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + 28) -Context "cli.resources_size")
    if ($managedResourcesRva -ne 0 -or $managedResourcesSize -ne 0) { Throw-MrieRawVerifierFault -Code "MANAGED_RESOURCES_REFUSED" }
    foreach ($pairOffset in @(32, 40, 48, 56, 64)) {
        if (
            (Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + $pairOffset) -Context "cli.prohibited_directory_rva") -ne 0 -or
            (Get-MrieRawUInt32 -Bytes $bytes -Offset ($offset + $pairOffset + 4) -Context "cli.prohibited_directory_size") -ne 0
        ) { Throw-MrieRawVerifierFault -Code "CLI_PROHIBITED_DIRECTORY_PRESENT" -Detail ([string]$pairOffset) }
    }
    $metadataOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $metadataRva -Size $metadataSize -Context "cli_metadata"
    Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $metadataOffset -Count $metadataSize -Kind "cli_metadata" -Bytes $bytes
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "CLI_HEADER_AFTER"
    return [ordered]@{
        flags = [int64]$flags
        metadata_offset = $metadataOffset
        metadata_rva = [int64]$metadataRva
        metadata_size = [int64]$metadataSize
        runtime_major = [int64]$major
        runtime_minor = [int64]$minor
    }
}

function Read-MrieRawNativeStubRanges {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Contract,
        [Collections.Generic.List[object]]$AccountedRanges,
        [Collections.IDictionary]$Imports,
        [object[]]$Relocations
    )
    Assert-MrieRawActiveDeadline -Stage "NATIVE_STUB_RANGES_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $records = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "native_stub_ranges" -Context "helper_contract")
    if ($records.Count -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_CLR_BOOTSTRAP_STUB_REQUIRED" }
    $record = $records[0]
    if ($record -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "NATIVE_STUB_RANGE_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $record -Expected @("rva", "sha256", "size") -Context "native_stub_range"
    $rva = [uint32]$record["rva"]
    $size = [uint32]$record["size"]
    $sha256 = [string]$record["sha256"]
    if ($rva -ne [uint32]$Pe["entry_point_rva"] -or $size -ne 6 -or $sha256 -cnotmatch '^[0-9A-F]{64}$') {
        Throw-MrieRawVerifierFault -Code "HARD_CODED_CLR_BOOTSTRAP_STUB_IDENTITY_REQUIRED"
    }
    $offset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $rva -Size 6 -Context "native_stub"
    $stubBytes = Get-MrieRawBytes -Bytes $bytes -Offset $offset -Count 6 -Context "native_stub"
    try {
        if ((Get-MrieRawSha256 -Bytes $stubBytes) -cne $sha256) { Throw-MrieRawVerifierFault -Code "NATIVE_STUB_HASH_MISMATCH" }
        if ($stubBytes[0] -ne 0xFF -or $stubBytes[1] -ne 0x25) { Throw-MrieRawVerifierFault -Code "CLR_BOOTSTRAP_JUMP_OPCODE_REFUSED" }
        $iatRva = [uint32]$Imports["iat_rva"]
        if ([bool]$Pe["is_pe32_plus"]) {
            $displacement = Get-MrieRawSignedInt32 -Bytes $stubBytes -Offset 2 -Context "native_stub.rip_relative_displacement"
            [int64]$resolvedRva = [int64]$rva + 6 + [int64]$displacement
            if ($resolvedRva -ne [int64]$iatRva) { Throw-MrieRawVerifierFault -Code "PE32PLUS_CLR_BOOTSTRAP_IAT_TARGET_MISMATCH" }
            if ($Relocations.Count -ne 0) { Throw-MrieRawVerifierFault -Code "PE32PLUS_CLR_BOOTSTRAP_RELOCATION_REFUSED" }
        }
        else {
            [uint64]$expectedAbsolute = [uint64]$Pe["image_base"] + [uint64]$iatRva
            if ($expectedAbsolute -gt [uint32]::MaxValue -or (Get-MrieRawUInt32 -Bytes $stubBytes -Offset 2 -Context "native_stub.absolute_iat_address") -ne [uint32]$expectedAbsolute) {
                Throw-MrieRawVerifierFault -Code "PE32_CLR_BOOTSTRAP_IAT_TARGET_MISMATCH"
            }
            if ($Relocations.Count -ne 1 -or [uint32]$Relocations[0] -ne ($rva + 2)) {
                Throw-MrieRawVerifierFault -Code "PE32_CLR_BOOTSTRAP_RELOCATION_IDENTITY_MISMATCH"
            }
        }
        Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $offset -Count 6 -Kind "hard_coded_clr_bootstrap_jump_stub" -Bytes $bytes
        $result = [ordered]@{ rva = [int64]$rva; sha256 = $sha256; size = [int64]6 }
    }
    finally { [Array]::Clear($stubBytes, 0, $stubBytes.Length) }
    Assert-MrieRawActiveDeadline -Stage "NATIVE_STUB_RANGES_AFTER"
    return ,@($result)
}

function Read-MrieRawMetadataRoot {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Cli,
        [Collections.IDictionary]$Contract,
        [Collections.IDictionary]$Bounds,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_ROOT_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $base = [int64]$Cli["metadata_offset"]
    $size = [int64]$Cli["metadata_size"]
    Assert-MrieRawByteRange -Bytes $bytes -Offset $base -Count $size -Context "metadata_root"
    if ((Get-MrieRawUInt32 -Bytes $bytes -Offset $base -Context "metadata.signature") -ne 0x424A5342) {
        Throw-MrieRawVerifierFault -Code "METADATA_BSJB_SIGNATURE_REQUIRED"
    }
    $major = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($base + 4) -Context "metadata.major")
    $minor = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($base + 6) -Context "metadata.minor")
    if ((Get-MrieRawUInt32 -Bytes $bytes -Offset ($base + 8) -Context "metadata.reserved") -ne 0) {
        Throw-MrieRawVerifierFault -Code "METADATA_RESERVED_NONZERO"
    }
    $versionLength = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($base + 12) -Context "metadata.version_length")
    if ($versionLength -lt 4 -or $versionLength -gt 128 -or ($versionLength % 4) -ne 0) {
        Throw-MrieRawVerifierFault -Code "METADATA_VERSION_LENGTH_REFUSED"
    }
    Assert-MrieRawByteRange -Bytes $bytes -Offset ($base + 16) -Count $versionLength -Context "metadata.version"
    $versionEnd = -1
    for ($index = 0; $index -lt $versionLength; $index += 1) {
        $value = $bytes[[int]($base + 16 + $index)]
        if ($versionEnd -lt 0 -and $value -eq 0) { $versionEnd = $index; continue }
        if ($versionEnd -ge 0) {
            if ($value -ne 0) { Throw-MrieRawVerifierFault -Code "METADATA_VERSION_PADDING_NONZERO" }
        }
        elseif ($value -lt 32 -or $value -gt 126) { Throw-MrieRawVerifierFault -Code "METADATA_VERSION_NON_ASCII" }
    }
    if ($versionEnd -le 0) { Throw-MrieRawVerifierFault -Code "METADATA_VERSION_UNTERMINATED" }
    $version = [Text.Encoding]::ASCII.GetString($bytes, [int]($base + 16), $versionEnd)
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_metadata_version" -Actual $version -Context "metadata.version"
    $cursor = $base + 16 + $versionLength
    $flags = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset $cursor -Context "metadata.flags")
    $streamCount = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($cursor + 2) -Context "metadata.stream_count")
    if ($flags -ne 0 -or $streamCount -le 0 -or $streamCount -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "metadata_streams" -Context "bounds")) {
        Throw-MrieRawVerifierFault -Code "METADATA_FLAGS_OR_STREAM_COUNT_REFUSED"
    }
    $cursor += 4
    $streams = [Collections.Generic.List[object]]::new()
    $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $maximumNameBytes = [int](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "metadata_stream_name_ascii_bytes" -Context "bounds")
    for ($streamIndex = 0; $streamIndex -lt $streamCount; $streamIndex += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_STREAM_HEADER"
        $relativeOffset = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset $cursor -Context "metadata.stream.offset")
        $streamSize = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($cursor + 4) -Context "metadata.stream.size")
        if ($streamSize -le 0 -or ($relativeOffset % 4) -ne 0) { Throw-MrieRawVerifierFault -Code "METADATA_STREAM_OFFSET_OR_SIZE_REFUSED" }
        $streamName = Read-MrieRawAsciiZ -Bytes $bytes -Offset ($cursor + 8) -MaximumBytes $maximumNameBytes -Context "metadata.stream.name"
        $name = [string]$streamName["value"]
        if ($name -notin @("#~", "#Strings", "#US", "#GUID", "#Blob") -or -not $names.Add($name)) {
            Throw-MrieRawVerifierFault -Code "METADATA_STREAM_NAME_REFUSED_OR_DUPLICATE" -Detail $name
        }
        $headerSize = 8 + [int64]$streamName["byte_count"]
        $headerPadding = (4 - ($headerSize % 4)) % 4
        Assert-MrieRawZeroRange -Bytes $bytes -Offset ($cursor + $headerSize) -Count $headerPadding -Context "metadata.stream.name_padding"
        $streamAbsolute = $base + $relativeOffset
        if ($relativeOffset -ge $size -or ([uint64]$relativeOffset + $streamSize) -gt [uint64]$size) {
            Throw-MrieRawVerifierFault -Code "METADATA_STREAM_OUTSIDE_ROOT" -Detail $name
        }
        $streams.Add([ordered]@{
            name = $name
            offset = [int64]$streamAbsolute
            relative_offset = [int64]$relativeOffset
            size = [int64]$streamSize
        })
        $cursor += $headerSize + $headerPadding
    }
    $headerEnd = $cursor
    $expectedNames = @("#~", "#Strings", "#US", "#GUID", "#Blob")
    if ($streams.Count -ne $expectedNames.Count) { Throw-MrieRawVerifierFault -Code "EXACT_METADATA_STREAM_SET_REQUIRED" }
    for ($index = 0; $index -lt $expectedNames.Count; $index += 1) {
        if ([string]$streams[$index]["name"] -cne $expectedNames[$index]) { Throw-MrieRawVerifierFault -Code "METADATA_STREAM_ORDER_REFUSED" }
    }
    $expectedStreams = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "metadata_streams" -Context "helper_contract")
    if ($expectedStreams.Count -ne $streams.Count) { Throw-MrieRawVerifierFault -Code "CONTRACT_METADATA_STREAM_COUNT_MISMATCH" }
    for ($index = 0; $index -lt $streams.Count; $index += 1) {
        $expected = $expectedStreams[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CONTRACT_METADATA_STREAM_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("name", "relative_offset", "size") -Context ("contract.metadata_streams[{0}]" -f $index)
        if (
            [string]$expected["name"] -cne [string]$streams[$index]["name"] -or
            [int64]$expected["relative_offset"] -ne [int64]$streams[$index]["relative_offset"] -or
            [int64]$expected["size"] -ne [int64]$streams[$index]["size"]
        ) { Throw-MrieRawVerifierFault -Code "CONTRACT_METADATA_STREAM_MISMATCH" }
    }
    [object[]]$ordered = $streams.ToArray()
    Assert-MrieRawActiveDeadline -Stage "METADATA_STREAM_SORT_BEFORE"
    for ($sortIndex = 1; $sortIndex -lt $ordered.Count; $sortIndex += 1) {
        $candidate = $ordered[$sortIndex]
        [int64]$candidateKey = $candidate["offset"]
        $sortCursor = $sortIndex - 1
        while ($sortCursor -ge 0) {
            [int64]$priorKey = $ordered[$sortCursor]["offset"]
            if ($priorKey -eq $candidateKey) { Throw-MrieRawVerifierFault -Code "METADATA_STREAM_OVERLAP_OR_HEADER_COLLISION" }
            if ($priorKey -lt $candidateKey) { break }
            $ordered[$sortCursor + 1] = $ordered[$sortCursor]
            $sortCursor -= 1
        }
        $ordered[$sortCursor + 1] = $candidate
    }
    Assert-MrieRawActiveDeadline -Stage "METADATA_STREAM_SORT_AFTER"
    [int64]$rangeCursor = $headerEnd
    foreach ($stream in $ordered) {
        if ([int64]$stream["offset"] -lt $rangeCursor) { Throw-MrieRawVerifierFault -Code "METADATA_STREAM_OVERLAP_OR_HEADER_COLLISION" }
        if ([int64]$stream["offset"] -gt $rangeCursor) {
            Assert-MrieRawZeroRange -Bytes $bytes -Offset $rangeCursor -Count ([int64]$stream["offset"] - $rangeCursor) -Context "metadata_stream_gap"
        }
        $rangeCursor = [int64]$stream["offset"] + [int64]$stream["size"]
    }
    if ($rangeCursor -ne ($base + $size)) { Throw-MrieRawVerifierFault -Code "METADATA_TRAILING_OR_UNACCOUNTED_BYTES" }
    $streamMap = [ordered]@{}
    foreach ($stream in $streams) { $streamMap.Add([string]$stream["name"], $stream) }
    $us = $streamMap["#US"]
    if ([int64]$us["size"] -lt 2 -or [int64]$us["size"] -gt 2048 -or $bytes[[int]$us["offset"]] -ne 0) {
        Throw-MrieRawVerifierFault -Code "USER_STRING_HEAP_EXACT_BOUNDED_SCHEMA_REQUIRED"
    }
    $guid = $streamMap["#GUID"]
    if ([int64]$guid["size"] -ne 16) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_MVID_GUID_REQUIRED" }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_ROOT_AFTER"
    return [ordered]@{
        major = [int64]$major
        minor = [int64]$minor
        stream_map = $streamMap
        streams = Get-MrieRawCollectionArray -Collection $streams -Stage "METADATA_STREAM_INVENTORY"
        version = $version
    }
}

function Get-MrieRawMetadataTableNames {
    return @(
        "Module", "TypeRef", "TypeDef", "FieldPtr", "Field", "MethodPtr", "MethodDef", "ParamPtr", "Param",
        "InterfaceImpl", "MemberRef", "Constant", "CustomAttribute", "FieldMarshal", "DeclSecurity", "ClassLayout",
        "FieldLayout", "StandAloneSig", "EventMap", "EventPtr", "Event", "PropertyMap", "PropertyPtr", "Property",
        "MethodSemantics", "MethodImpl", "ModuleRef", "TypeSpec", "ImplMap", "FieldRVA", "ENCLog", "ENCMap",
        "Assembly", "AssemblyProcessor", "AssemblyOS", "AssemblyRef", "AssemblyRefProcessor", "AssemblyRefOS", "File",
        "ExportedType", "ManifestResource", "NestedClass", "GenericParam", "MethodSpec", "GenericParamConstraint"
    )
}

function Get-MrieRawMetadataTableSchemas {
    $schemas = @{}
    $schemas[0] = @("Generation:u2", "Name:string", "Mvid:guid", "EncId:guid", "EncBaseId:guid")
    $schemas[1] = @("ResolutionScope:coded:ResolutionScope", "TypeName:string", "TypeNamespace:string")
    $schemas[2] = @("Flags:u4", "TypeName:string", "TypeNamespace:string", "Extends:coded:TypeDefOrRef", "FieldList:table:4", "MethodList:table:6")
    $schemas[3] = @("Field:table:4")
    $schemas[4] = @("Flags:u2", "Name:string", "Signature:blob")
    $schemas[5] = @("Method:table:6")
    $schemas[6] = @("RVA:u4", "ImplFlags:u2", "Flags:u2", "Name:string", "Signature:blob", "ParamList:table:8")
    $schemas[7] = @("Param:table:8")
    $schemas[8] = @("Flags:u2", "Sequence:u2", "Name:string")
    $schemas[9] = @("Class:table:2", "Interface:coded:TypeDefOrRef")
    $schemas[10] = @("Class:coded:MemberRefParent", "Name:string", "Signature:blob")
    $schemas[11] = @("Type:u2", "Parent:coded:HasConstant", "Value:blob")
    $schemas[12] = @("Parent:coded:HasCustomAttribute", "Type:coded:CustomAttributeType", "Value:blob")
    $schemas[13] = @("Parent:coded:HasFieldMarshal", "NativeType:blob")
    $schemas[14] = @("Action:u2", "Parent:coded:HasDeclSecurity", "PermissionSet:blob")
    $schemas[15] = @("PackingSize:u2", "ClassSize:u4", "Parent:table:2")
    $schemas[16] = @("Offset:u4", "Field:table:4")
    $schemas[17] = @("Signature:blob")
    $schemas[18] = @("Parent:table:2", "EventList:table:20")
    $schemas[19] = @("Event:table:20")
    $schemas[20] = @("EventFlags:u2", "Name:string", "EventType:coded:TypeDefOrRef")
    $schemas[21] = @("Parent:table:2", "PropertyList:table:23")
    $schemas[22] = @("Property:table:23")
    $schemas[23] = @("Flags:u2", "Name:string", "Type:blob")
    $schemas[24] = @("Semantics:u2", "Method:table:6", "Association:coded:HasSemantics")
    $schemas[25] = @("Class:table:2", "MethodBody:coded:MethodDefOrRef", "MethodDeclaration:coded:MethodDefOrRef")
    $schemas[26] = @("Name:string")
    $schemas[27] = @("Signature:blob")
    $schemas[28] = @("MappingFlags:u2", "MemberForwarded:coded:MemberForwarded", "ImportName:string", "ImportScope:table:26")
    $schemas[29] = @("RVA:u4", "Field:table:4")
    $schemas[30] = @("Token:u4", "FuncCode:u4")
    $schemas[31] = @("Token:u4")
    $schemas[32] = @("HashAlgId:u4", "MajorVersion:u2", "MinorVersion:u2", "BuildNumber:u2", "RevisionNumber:u2", "Flags:u4", "PublicKey:blob", "Name:string", "Culture:string")
    $schemas[33] = @("Processor:u4")
    $schemas[34] = @("OSPlatformId:u4", "OSMajorVersion:u4", "OSMinorVersion:u4")
    $schemas[35] = @("MajorVersion:u2", "MinorVersion:u2", "BuildNumber:u2", "RevisionNumber:u2", "Flags:u4", "PublicKeyOrToken:blob", "Name:string", "Culture:string", "HashValue:blob")
    $schemas[36] = @("Processor:u4", "AssemblyRef:table:35")
    $schemas[37] = @("OSPlatformId:u4", "OSMajorVersion:u4", "OSMinorVersion:u4", "AssemblyRef:table:35")
    $schemas[38] = @("Flags:u4", "Name:string", "HashValue:blob")
    $schemas[39] = @("Flags:u4", "TypeDefId:u4", "TypeName:string", "TypeNamespace:string", "Implementation:coded:Implementation")
    $schemas[40] = @("Offset:u4", "Flags:u4", "Name:string", "Implementation:coded:Implementation")
    $schemas[41] = @("NestedClass:table:2", "EnclosingClass:table:2")
    $schemas[42] = @("Number:u2", "Flags:u2", "Owner:coded:TypeOrMethodDef", "Name:string")
    $schemas[43] = @("Method:coded:MethodDefOrRef", "Instantiation:blob")
    $schemas[44] = @("Owner:table:42", "Constraint:coded:TypeDefOrRef")
    return $schemas
}

function Get-MrieRawCodedIndexDefinition {
    param([string]$Name)
    switch -CaseSensitive ($Name) {
        "TypeDefOrRef" { return [ordered]@{ bits = 2; tables = @(2, 1, 27) } }
        "HasConstant" { return [ordered]@{ bits = 2; tables = @(4, 8, 23) } }
        "HasCustomAttribute" { return [ordered]@{ bits = 5; tables = @(6, 4, 1, 2, 8, 9, 10, 0, 14, 23, 20, 17, 26, 27, 32, 35, 38, 39, 40, 42, 44) } }
        "HasFieldMarshal" { return [ordered]@{ bits = 1; tables = @(4, 8) } }
        "HasDeclSecurity" { return [ordered]@{ bits = 2; tables = @(2, 6, 32) } }
        "MemberRefParent" { return [ordered]@{ bits = 3; tables = @(2, 1, 26, 6, 27) } }
        "HasSemantics" { return [ordered]@{ bits = 1; tables = @(20, 23) } }
        "MethodDefOrRef" { return [ordered]@{ bits = 1; tables = @(6, 10) } }
        "MemberForwarded" { return [ordered]@{ bits = 1; tables = @(4, 6) } }
        "Implementation" { return [ordered]@{ bits = 2; tables = @(38, 35, 39) } }
        "CustomAttributeType" { return [ordered]@{ bits = 3; tables = @(-1, -1, 6, 10, -1) } }
        "ResolutionScope" { return [ordered]@{ bits = 2; tables = @(0, 26, 35, 1) } }
        "TypeOrMethodDef" { return [ordered]@{ bits = 1; tables = @(2, 6) } }
        default { Throw-MrieRawVerifierFault -Code "UNKNOWN_CODED_INDEX_KIND" -Detail $Name }
    }
}

function Get-MrieRawMetadataIndexSize {
    param(
        [string]$Kind,
        [int]$Target,
        [Collections.IDictionary]$RowCounts,
        [int]$StringSize,
        [int]$GuidSize,
        [int]$BlobSize
    )
    switch -CaseSensitive ($Kind) {
        "u2" { return 2 }
        "u4" { return 4 }
        "string" { return $StringSize }
        "guid" { return $GuidSize }
        "blob" { return $BlobSize }
        "table" { return $(if ([int64]$RowCounts[[string]$Target] -lt 65536) { 2 } else { 4 }) }
        "coded" {
            $definition = Get-MrieRawCodedIndexDefinition -Name ([string]$Target)
            [int64]$largest = 0
            foreach ($table in @($definition["tables"])) {
                if ($table -ge 0 -and [int64]$RowCounts[[string]$table] -gt $largest) { $largest = [int64]$RowCounts[[string]$table] }
            }
            $smallMaximum = (1 -shl (16 - [int]$definition["bits"])) - 1
            return $(if ($largest -le $smallMaximum) { 2 } else { 4 })
        }
        default { Throw-MrieRawVerifierFault -Code "UNKNOWN_METADATA_COLUMN_KIND" -Detail $Kind }
    }
}

function Read-MrieRawMetadataIndexValue {
    param([byte[]]$Bytes, [int64]$Offset, [int]$Size, [string]$Context)
    if ($Size -eq 2) { return [uint32](Get-MrieRawUInt16 -Bytes $Bytes -Offset $Offset -Context $Context) }
    if ($Size -eq 4) { return [uint32](Get-MrieRawUInt32 -Bytes $Bytes -Offset $Offset -Context $Context) }
    Throw-MrieRawVerifierFault -Code "METADATA_INDEX_SIZE_REFUSED" -Detail $Context
}

function Read-MrieRawMetadataTables {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Metadata,
        [Collections.IDictionary]$Contract,
        [Collections.IDictionary]$Bounds,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_TABLES_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $stream = $Metadata["stream_map"]["#~"]
    $offset = [int64]$stream["offset"]
    $end = $offset + [int64]$stream["size"]
    if ([int64]$stream["size"] -lt 24) { Throw-MrieRawVerifierFault -Code "COMPRESSED_TABLE_STREAM_TOO_SMALL" }
    if ((Get-MrieRawUInt32 -Bytes $bytes -Offset $offset -Context "tables.reserved") -ne 0) { Throw-MrieRawVerifierFault -Code "TABLE_STREAM_RESERVED_NONZERO" }
    $major = $bytes[[int]($offset + 4)]
    $minor = $bytes[[int]($offset + 5)]
    $heapSizes = $bytes[[int]($offset + 6)]
    $reserved2 = $bytes[[int]($offset + 7)]
    if ($major -ne 2 -or $minor -ne 0 -or ($heapSizes -band 0xF8) -ne 0 -or $reserved2 -ne 1) {
        Throw-MrieRawVerifierFault -Code "TABLE_STREAM_HEADER_REFUSED"
    }
    $validMask = [uint64](Get-MrieRawUInt64 -Bytes $bytes -Offset ($offset + 8) -Context "tables.valid_mask")
    $sortedMask = [uint64](Get-MrieRawUInt64 -Bytes $bytes -Offset ($offset + 16) -Context "tables.sorted_mask")
    if (($sortedMask -bor $validMask) -ne $validMask) { Throw-MrieRawVerifierFault -Code "TABLE_SORTED_MASK_OUTSIDE_VALID" }
    Assert-MrieRawContractScalar -Contract $Contract -Name "expected_sorted_mask" -Actual $sortedMask -Context "tables.sorted_mask"
    for ($tableIndex = 45; $tableIndex -lt 64; $tableIndex += 1) {
        if (($validMask -band ([uint64]1 -shl $tableIndex)) -ne 0) { Throw-MrieRawVerifierFault -Code "UNKNOWN_METADATA_TABLE_PRESENT" -Detail ([string]$tableIndex) }
    }
    $cursor = $offset + 24
    $rowCounts = [ordered]@{}
    [int64]$aggregateRows = 0
    for ($tableIndex = 0; $tableIndex -lt 45; $tableIndex += 1) {
        [uint32]$rowCount = 0
        if (($validMask -band ([uint64]1 -shl $tableIndex)) -ne 0) {
            $rowCount = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset $cursor -Context ("tables.row_count.{0}" -f $tableIndex))
            $cursor += 4
            if ($rowCount -eq 0) { Throw-MrieRawVerifierFault -Code "VALID_TABLE_WITH_ZERO_ROWS_REFUSED" -Detail ([string]$tableIndex) }
        }
        $rowCounts.Add([string]$tableIndex, [int64]$rowCount)
        $aggregateRows += $rowCount
    }
    if ($aggregateRows -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "metadata_rows" -Context "bounds")) {
        Throw-MrieRawVerifierFault -Code "METADATA_AGGREGATE_ROW_BOUND_EXCEEDED"
    }
    if ($aggregateRows -gt $script:MrieRawMaterializedMetadataRowMaximum) {
        Throw-MrieRawVerifierFault -Code "METADATA_MATERIALIZED_ROW_BOUND_REFUSED"
    }
    if ([int64]$rowCounts["6"] -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "methods" -Context "bounds")) {
        Throw-MrieRawVerifierFault -Code "METHOD_ROW_BOUND_EXCEEDED"
    }
    if ([int64]$rowCounts["6"] -gt $script:MrieRawMaterializedMethodMaximum) {
        Throw-MrieRawVerifierFault -Code "METHOD_MATERIALIZATION_BOUND_REFUSED"
    }
    $tableNames = Get-MrieRawMetadataTableNames
    $expectedCounts = Get-MrieRawRequiredMember -Dictionary $Contract -Name "table_row_counts" -Context "helper_contract"
    if ($expectedCounts -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CONTRACT_TABLE_ROW_COUNTS_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $expectedCounts -Expected $tableNames -Context "contract.table_row_counts"
    for ($tableIndex = 0; $tableIndex -lt 45; $tableIndex += 1) {
        if ([int64]$expectedCounts[$tableNames[$tableIndex]] -ne [int64]$rowCounts[[string]$tableIndex]) {
            Throw-MrieRawVerifierFault -Code "CONTRACT_TABLE_ROW_COUNT_MISMATCH" -Detail $tableNames[$tableIndex]
        }
    }
    foreach ($prohibitedIndex in @(3, 5, 7, 9, 12, 13, 14, 18, 19, 20, 21, 22, 23, 24, 25, 27, 29, 30, 31, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 44)) {
        if ([int64]$rowCounts[[string]$prohibitedIndex] -ne 0) {
            Throw-MrieRawVerifierFault -Code "PROHIBITED_METADATA_TABLE_NONEMPTY" -Detail $tableNames[$prohibitedIndex]
        }
    }
    if ([int64]$rowCounts["0"] -ne 1 -or [int64]$rowCounts["32"] -ne 1 -or [int64]$rowCounts["2"] -lt 2 -or [int64]$rowCounts["6"] -le 0) {
        Throw-MrieRawVerifierFault -Code "REQUIRED_METADATA_TABLE_CARDINALITY_REFUSED"
    }
    [uint64]$hardRequiredSortedMask = 0
    foreach ($sortedTableIndex in @(11, 15, 16, 28)) {
        if ([int64]$rowCounts[[string]$sortedTableIndex] -gt 0) {
            $hardRequiredSortedMask = $hardRequiredSortedMask -bor ([uint64]1 -shl $sortedTableIndex)
        }
    }
    if ($sortedMask -ne $hardRequiredSortedMask) {
        Throw-MrieRawVerifierFault -Code "METADATA_SORTED_MASK_HARD_CEILING_MISMATCH"
    }

    $stringIndexSize = if (($heapSizes -band 0x01) -ne 0) { 4 } else { 2 }
    $guidIndexSize = if (($heapSizes -band 0x02) -ne 0) { 4 } else { 2 }
    $blobIndexSize = if (($heapSizes -band 0x04) -ne 0) { 4 } else { 2 }
    $schemas = Get-MrieRawMetadataTableSchemas
    $tables = [ordered]@{}
    for ($tableIndex = 0; $tableIndex -lt 45; $tableIndex += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_TABLE_ROWS"
        $rows = [Collections.Generic.List[object]]::new([int][int64]$rowCounts[[string]$tableIndex])
        $schema = @($schemas[$tableIndex])
        $rowSize = 0
        foreach ($column in $schema) {
            $parts = $column.Split(':')
            $kind = $parts[1]
            $target = if ($parts.Count -gt 2) { $parts[2] } else { 0 }
            $rowSize += Get-MrieRawMetadataIndexSize -Kind $kind -Target $target -RowCounts $rowCounts -StringSize $stringIndexSize -GuidSize $guidIndexSize -BlobSize $blobIndexSize
        }
        [int64]$tableByteCount = [int64]$rowSize * [int64]$rowCounts[[string]$tableIndex]
        if ($tableByteCount -gt ($end - $cursor)) { Throw-MrieRawVerifierFault -Code "METADATA_TABLE_DATA_TRUNCATED" -Detail $tableNames[$tableIndex] }
        for ([int64]$rid = 1; $rid -le [int64]$rowCounts[[string]$tableIndex]; $rid += 1) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_TABLE_ROW_PARSE"
            $row = [ordered]@{ _rid = $rid }
            foreach ($column in $schema) {
                $parts = $column.Split(':')
                $columnName = $parts[0]
                $kind = $parts[1]
                $target = if ($parts.Count -gt 2) { $parts[2] } else { 0 }
                $fieldSize = Get-MrieRawMetadataIndexSize -Kind $kind -Target $target -RowCounts $rowCounts -StringSize $stringIndexSize -GuidSize $guidIndexSize -BlobSize $blobIndexSize
                $value = Read-MrieRawMetadataIndexValue -Bytes $bytes -Offset $cursor -Size $fieldSize -Context ("{0}.{1}.{2}" -f $tableNames[$tableIndex], $rid, $columnName)
                $cursor += $fieldSize
                if ($kind -ceq "table") {
                    if ([uint64]$value -gt [uint64]$rowCounts[[string]$target]) { Throw-MrieRawVerifierFault -Code "TABLE_INDEX_OUT_OF_RANGE" -Detail ("{0}.{1}" -f $tableNames[$tableIndex], $columnName) }
                    $row.Add($columnName, [ordered]@{ rid = [int64]$value; table = [int64]$target })
                }
                elseif ($kind -ceq "coded") {
                    $definition = Get-MrieRawCodedIndexDefinition -Name ([string]$target)
                    $tagMask = (1 -shl [int]$definition["bits"]) - 1
                    $tag = [int]($value -band $tagMask)
                    $codedRid = [uint32]($value -shr [int]$definition["bits"])
                    if ($codedRid -eq 0) {
                        if ([uint64]$value -ne 0) { Throw-MrieRawVerifierFault -Code "CODED_INDEX_NONCANONICAL_TAGGED_NULL_REFUSED" -Detail ([string]$target) }
                        $row.Add($columnName, [ordered]@{ raw = [int64]$value; rid = 0; table = -1 })
                    }
                    else {
                        $targetTables = @($definition["tables"])
                        if ($tag -ge $targetTables.Count -or [int]$targetTables[$tag] -lt 0) {
                            Throw-MrieRawVerifierFault -Code "CODED_INDEX_TAG_REFUSED" -Detail ([string]$target)
                        }
                        $targetTable = [int]$targetTables[$tag]
                        if ($codedRid -gt [uint64]$rowCounts[[string]$targetTable]) { Throw-MrieRawVerifierFault -Code "CODED_INDEX_RID_OUT_OF_RANGE" -Detail ([string]$target) }
                        $row.Add($columnName, [ordered]@{ raw = [int64]$value; rid = [int64]$codedRid; table = [int64]$targetTable })
                    }
                }
                else { $row.Add($columnName, [int64]$value) }
            }
            $rows.Add($row)
        }
        $tables.Add([string]$tableIndex, (Get-MrieRawCollectionArray -Collection $rows -Stage ("METADATA_TABLE_" + [string]$tableIndex + "_ROW_INVENTORY")))
    }
    foreach ($ordering in @(
        [ordered]@{ table = "11"; column = "Parent"; coded = $true },
        [ordered]@{ table = "15"; column = "Parent"; coded = $false },
        [ordered]@{ table = "16"; column = "Field"; coded = $false },
        [ordered]@{ table = "28"; column = "MemberForwarded"; coded = $true }
    )) {
        [int64]$previousKey = -1
        foreach ($row in @($tables[[string]$ordering["table"]])) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_CANONICAL_ROW_ORDER"
            $value = $row[[string]$ordering["column"]]
            $key = if ([bool]$ordering["coded"]) { [int64]$value["raw"] } else { [int64]$value["rid"] }
            if ($key -le $previousKey) { Throw-MrieRawVerifierFault -Code "METADATA_SORTED_TABLE_CANONICAL_ORDER_REFUSED" -Detail ([string]$ordering["table"]) }
            $previousKey = $key
        }
    }
    if ($cursor -ne $end) { Throw-MrieRawVerifierFault -Code "METADATA_TABLE_STREAM_TRAILING_BYTES" }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_TABLES_AFTER"
    return [ordered]@{
        aggregate_rows = $aggregateRows
        blob_index_size = [int64]$blobIndexSize
        guid_index_size = [int64]$guidIndexSize
        heap_sizes = [int64]$heapSizes
        row_counts = $rowCounts
        sorted_mask = [string]("{0:X16}" -f $sortedMask)
        string_index_size = [int64]$stringIndexSize
        tables = $tables
        valid_mask = [string]("{0:X16}" -f $validMask)
    }
}

function Read-MrieRawCompressedUInt32 {
    param([byte[]]$Bytes, [int64]$Offset, [int64]$End, [string]$Context)
    if ($Offset -lt 0 -or $Offset -ge $End) { Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_TRUNCATED" -Detail $Context }
    $first = $Bytes[[int]$Offset]
    if (($first -band 0x80) -eq 0) {
        return [ordered]@{ byte_count = 1; value = [int64]$first }
    }
    if (($first -band 0xC0) -eq 0x80) {
        if ($Offset + 2 -gt $End) { Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_TRUNCATED" -Detail $Context }
        $value = (($first -band 0x3F) -shl 8) -bor $Bytes[[int]($Offset + 1)]
        if ($value -lt 0x80) { Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_NONCANONICAL" -Detail $Context }
        return [ordered]@{ byte_count = 2; value = [int64]$value }
    }
    if (($first -band 0xE0) -eq 0xC0) {
        if ($Offset + 4 -gt $End) { Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_TRUNCATED" -Detail $Context }
        [uint32]$value = ([uint32]($first -band 0x1F) -shl 24) -bor ([uint32]$Bytes[[int]($Offset + 1)] -shl 16) -bor ([uint32]$Bytes[[int]($Offset + 2)] -shl 8) -bor $Bytes[[int]($Offset + 3)]
        if ($value -lt 0x4000 -or $value -gt 0x1FFFFFFF) { Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_NONCANONICAL_OR_RANGE" -Detail $Context }
        return [ordered]@{ byte_count = 4; value = [int64]$value }
    }
    Throw-MrieRawVerifierFault -Code "COMPRESSED_INTEGER_PREFIX_REFUSED" -Detail $Context
}

function Add-MrieRawHeapRecordRange {
    param(
        [Collections.Generic.List[object]]$Ranges,
        [int64]$Offset,
        [int64]$Count,
        [int64]$HeapSize,
        [int64]$MaximumRecords,
        [string]$Kind,
        [bool[]]$Used
    )
    Assert-MrieRawActiveDeadline -Stage ("HEAP_RANGE_BEFORE_" + $Kind)
    if ($Offset -lt 0 -or $Count -le 0 -or $Offset + $Count -gt $HeapSize) {
        Throw-MrieRawVerifierFault -Code "HEAP_RECORD_RANGE_REFUSED" -Detail $Kind
    }
    if ($Ranges.Count -ge $MaximumRecords) { Throw-MrieRawVerifierFault -Code "HEAP_RECORD_COUNT_REFUSED" -Detail $Kind }
    for ($index = 0; $index -lt $Count; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage ("HEAP_RANGE_OVERLAP_" + $Kind) }
        if ($Used[[int]($Offset + $index)]) { Throw-MrieRawVerifierFault -Code "OVERLAPPING_OR_INTERIOR_HEAP_RECORD_REFUSED" -Detail $Kind }
    }
    for ($index = 0; $index -lt $Count; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage ("HEAP_RANGE_MARK_" + $Kind) }
        $Used[[int]($Offset + $index)] = $true
    }
    $Ranges.Add([ordered]@{ count = $Count; offset = $Offset })
    Assert-MrieRawActiveDeadline -Stage ("HEAP_RANGE_AFTER_" + $Kind)
}

function Get-MrieRawCanonicalProbeLiteralsInHeapOrder {
    return @(
        "alternate_short_name=", "ABSENT", "`nextended_attributes=", "`nfile_id_128=",
        "`nfinal_handle_path=", "`nobject_id=", "`nvolume_serial=", "`n"
    )
}

function Get-MrieRawCanonicalProbeLiteralSet {
    $result = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($value in @(Get-MrieRawCanonicalProbeLiteralsInHeapOrder)) { $null = $result.Add($value) }
    return ,$result
}

function Read-MrieRawMetadataHeaps {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$Metadata,
        [Collections.IDictionary]$TableData,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_HEAPS_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $stringStream = $Metadata["stream_map"]["#Strings"]
    $blobStream = $Metadata["stream_map"]["#Blob"]
    $userStringStream = $Metadata["stream_map"]["#US"]
    $guidStream = $Metadata["stream_map"]["#GUID"]
    if (
        $bytes[[int]$stringStream["offset"]] -ne 0 -or
        $bytes[[int]$blobStream["offset"]] -ne 0
    ) { Throw-MrieRawVerifierFault -Code "METADATA_HEAP_ZERO_SENTINEL_REQUIRED" }
    $stringUsed = [bool[]]::new([int]$stringStream["size"])
    $blobUsed = [bool[]]::new([int]$blobStream["size"])
    $stringUsed[0] = $true
    $blobUsed[0] = $true
    [int64]$heapRecordMaximum = [Math]::Min(
        $script:MrieRawMaterializedHeapRecordMaximum,
        [int64]$TableData["aggregate_rows"] + 8
    )
    if ($heapRecordMaximum -lt 1) { Throw-MrieRawVerifierFault -Code "HEAP_RECORD_BOUND_REFUSED" }
    $stringRanges = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $heapRecordMaximum))
    $blobRanges = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $heapRecordMaximum))
    $stringRanges.Add([ordered]@{ count = [int64]1; offset = [int64]0 })
    $blobRanges.Add([ordered]@{ count = [int64]1; offset = [int64]0 })
    $strings = [ordered]@{ "0" = "" }
    $blobs = [ordered]@{ "0" = [ordered]@{ bytes = [byte[]]::new(0); data_offset = 0; length = 0; prefix_bytes = 0 } }
    $userStrings = [ordered]@{}
    $allowedUserStrings = Get-MrieRawCanonicalProbeLiteralSet
    $expectedUserStringOrder = @(Get-MrieRawCanonicalProbeLiteralsInHeapOrder)
    $observedUserStrings = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    [int64]$userStringOrdinal = 0
    [int64]$userStringCursor = 1
    [int64]$userStringEnd = [int64]$userStringStream["size"]
    while ($userStringCursor -lt $userStringEnd) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "USER_STRING_HEAP_RECORD"
        $absolute = [int64]$userStringStream["offset"] + $userStringCursor
        $lengthRecord = Read-MrieRawCompressedUInt32 -Bytes $bytes -Offset $absolute -End ([int64]$userStringStream["offset"] + $userStringEnd) -Context "user_string_length"
        [int64]$length = [int64]$lengthRecord["value"]
        [int64]$dataOffset = $absolute + [int64]$lengthRecord["byte_count"]
        if ($length -lt 1 -or $userStringCursor + [int64]$lengthRecord["byte_count"] + $length -gt $userStringEnd -or (($length - 1) -band 1) -ne 0) {
            Throw-MrieRawVerifierFault -Code "USER_STRING_RECORD_LENGTH_REFUSED"
        }
        if ($bytes[[int]($dataOffset + $length - 1)] -ne 0) { Throw-MrieRawVerifierFault -Code "USER_STRING_SPECIAL_CHARACTER_FLAG_REFUSED" }
        $encoded = Get-MrieRawBytes -Bytes $bytes -Offset $dataOffset -Count ($length - 1) -Context "user_string_utf16le"
        try {
            $value = [Text.Encoding]::Unicode.GetString($encoded)
            $roundTrip = [Text.Encoding]::Unicode.GetBytes($value)
            try {
                if ($roundTrip.Length -ne $encoded.Length) { Throw-MrieRawVerifierFault -Code "USER_STRING_UTF16_NONCANONICAL" }
                for ($byteIndex = 0; $byteIndex -lt $encoded.Length; $byteIndex += 1) {
                    if ($encoded[$byteIndex] -ne $roundTrip[$byteIndex]) { Throw-MrieRawVerifierFault -Code "USER_STRING_UTF16_NONCANONICAL" }
                }
            }
            finally { [Array]::Clear($roundTrip, 0, $roundTrip.Length) }
        }
        finally { [Array]::Clear($encoded, 0, $encoded.Length) }
        if (
            $userStringOrdinal -ge $expectedUserStringOrder.Count -or
            $value -cne [string]$expectedUserStringOrder[[int]$userStringOrdinal] -or
            -not $allowedUserStrings.Contains($value) -or
            -not $observedUserStrings.Add($value)
        ) {
            Throw-MrieRawVerifierFault -Code "USER_STRING_LITERAL_SET_REFUSED"
        }
        $userStrings.Add([string]$userStringCursor, $value)
        $userStringOrdinal += 1
        $userStringCursor += [int64]$lengthRecord["byte_count"] + $length
    }
    if ($userStringCursor -ne $userStringEnd -or $userStringOrdinal -ne $expectedUserStringOrder.Count -or $observedUserStrings.Count -ne $allowedUserStrings.Count) {
        Throw-MrieRawVerifierFault -Code "USER_STRING_LITERAL_SET_INCOMPLETE"
    }
    $schemas = Get-MrieRawMetadataTableSchemas
    for ($tableIndex = 0; $tableIndex -lt 45; $tableIndex += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_HEAP_TABLE_SCAN"
        $schema = @($schemas[$tableIndex])
        foreach ($row in @($TableData["tables"][[string]$tableIndex])) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_HEAP_ROW_SCAN"
            foreach ($column in $schema) {
                $parts = $column.Split(':')
                $columnName = $parts[0]
                $kind = $parts[1]
                if ($kind -ceq "string") {
                    $heapIndex = [int64]$row[$columnName]
                    if ($heapIndex -lt 0 -or $heapIndex -ge [int64]$stringStream["size"]) { Throw-MrieRawVerifierFault -Code "STRING_HEAP_INDEX_OUT_OF_RANGE" }
                    $key = [string]$heapIndex
                    if (-not $strings.Contains($key)) {
                        if ($stringRanges.Count -ge $heapRecordMaximum) { Throw-MrieRawVerifierFault -Code "HEAP_RECORD_COUNT_REFUSED" -Detail "STRING" }
                        $absolute = [int64]$stringStream["offset"] + $heapIndex
                        $maximum = [int]([int64]$stringStream["size"] - $heapIndex)
                        $result = Read-MrieRawAsciiZ -Bytes $bytes -Offset $absolute -MaximumBytes $maximum -Context "metadata_string"
                        Add-MrieRawHeapRecordRange -Ranges $stringRanges -Offset $heapIndex -Count ([int64]$result["byte_count"]) -HeapSize ([int64]$stringStream["size"]) -MaximumRecords $heapRecordMaximum -Kind "STRING" -Used $stringUsed
                        $strings.Add($key, [string]$result["value"])
                    }
                }
                elseif ($kind -ceq "blob") {
                    $heapIndex = [int64]$row[$columnName]
                    if ($heapIndex -lt 0 -or $heapIndex -ge [int64]$blobStream["size"]) { Throw-MrieRawVerifierFault -Code "BLOB_HEAP_INDEX_OUT_OF_RANGE" }
                    $key = [string]$heapIndex
                    if (-not $blobs.Contains($key)) {
                        if ($blobRanges.Count -ge $heapRecordMaximum) { Throw-MrieRawVerifierFault -Code "HEAP_RECORD_COUNT_REFUSED" -Detail "BLOB" }
                        $absolute = [int64]$blobStream["offset"] + $heapIndex
                        $heapEnd = [int64]$blobStream["offset"] + [int64]$blobStream["size"]
                        $lengthRecord = Read-MrieRawCompressedUInt32 -Bytes $bytes -Offset $absolute -End $heapEnd -Context "blob_length"
                        $dataOffset = $absolute + [int64]$lengthRecord["byte_count"]
                        $length = [int64]$lengthRecord["value"]
                        if ($dataOffset + $length -gt $heapEnd) { Throw-MrieRawVerifierFault -Code "BLOB_HEAP_ENTRY_TRUNCATED" }
                        Add-MrieRawHeapRecordRange -Ranges $blobRanges -Offset $heapIndex -Count ([int64]$lengthRecord["byte_count"] + $length) -HeapSize ([int64]$blobStream["size"]) -MaximumRecords $heapRecordMaximum -Kind "BLOB" -Used $blobUsed
                        $blobBytes = Get-MrieRawBytes -Bytes $bytes -Offset $dataOffset -Count $length -Context "metadata_blob"
                        $blobs.Add($key, [ordered]@{
                            bytes = $blobBytes
                            data_offset = $dataOffset
                            length = $length
                            prefix_bytes = [int64]$lengthRecord["byte_count"]
                        })
                    }
                }
                elseif ($kind -ceq "guid") {
                    $guidIndex = [int64]$row[$columnName]
                    if ($guidIndex -lt 0 -or $guidIndex -gt 1) { Throw-MrieRawVerifierFault -Code "GUID_HEAP_INDEX_OUT_OF_RANGE" }
                }
            }
        }
    }
    for ($index = 0; $index -lt $stringUsed.Length; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "STRING_HEAP_COMPLETENESS_SCAN" }
        if (-not $stringUsed[$index] -and $bytes[[int]([int64]$stringStream["offset"] + $index)] -ne 0) {
            Throw-MrieRawVerifierFault -Code "UNREFERENCED_NONZERO_STRING_HEAP_BYTE"
        }
    }
    for ($index = 0; $index -lt $blobUsed.Length; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "BLOB_HEAP_COMPLETENESS_SCAN" }
        if (-not $blobUsed[$index] -and $bytes[[int]([int64]$blobStream["offset"] + $index)] -ne 0) {
            Throw-MrieRawVerifierFault -Code "UNREFERENCED_NONZERO_BLOB_HEAP_BYTE"
        }
    }
    $module = @($TableData["tables"]["0"])[0]
    if ([int64]$module["Mvid"] -ne 1 -or [int64]$module["EncId"] -ne 0 -or [int64]$module["EncBaseId"] -ne 0) {
        Throw-MrieRawVerifierFault -Code "MODULE_GUID_BINDING_REFUSED"
    }
    $mvidBytes = Get-MrieRawBytes -Bytes $bytes -Offset ([int64]$guidStream["offset"]) -Count 16 -Context "mvid"
    if ((Get-MrieRawSha256 -Bytes $mvidBytes) -ceq (Get-MrieRawSha256 -Bytes ([byte[]]::new(16)))) {
        Throw-MrieRawVerifierFault -Code "ZERO_MVID_REFUSED"
    }
    $mvid = [Guid]::new($mvidBytes).ToString("D").ToUpperInvariant()
    [Array]::Clear($mvidBytes, 0, $mvidBytes.Length)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_HEAPS_AFTER"
    return [ordered]@{
        blobs = $blobs
        mvid = $mvid
        strings = $strings
        user_strings = $userStrings
    }
}

function Get-MrieRawMetadataString {
    param([Collections.IDictionary]$Heaps, [int64]$Index, [string]$Context)
    $key = [string]$Index
    if (-not $Heaps["strings"].Contains($key)) { Throw-MrieRawVerifierFault -Code "UNRESOLVED_STRING_HEAP_INDEX" -Detail $Context }
    return [string]$Heaps["strings"][$key]
}

function Get-MrieRawUserString {
    param([Collections.IDictionary]$Heaps, [uint32]$Token, [string]$Context)
    if (($Token -shr 24) -ne 0x70) { Throw-MrieRawVerifierFault -Code "USER_STRING_TOKEN_PREFIX_REFUSED" -Detail $Context }
    [int64]$offset = [int64]($Token -band 0x00FFFFFF)
    if ($offset -le 0 -or -not $Heaps["user_strings"].Contains([string]$offset)) {
        Throw-MrieRawVerifierFault -Code "UNRESOLVED_USER_STRING_TOKEN" -Detail $Context
    }
    return [string]$Heaps["user_strings"][[string]$offset]
}

function Get-MrieRawMetadataBlob {
    param([Collections.IDictionary]$Heaps, [int64]$Index, [string]$Context)
    $key = [string]$Index
    if (-not $Heaps["blobs"].Contains($key)) { Throw-MrieRawVerifierFault -Code "UNRESOLVED_BLOB_HEAP_INDEX" -Detail $Context }
    return $Heaps["blobs"][$key]
}

function Assert-MrieRawHelperContract {
    param([Collections.IDictionary]$Contract)
    $members = @(
        "allowed_call_edges", "allowed_il_opcodes", "allowed_relocation_rvas", "assembly", "data_directories",
        "expected_coff_characteristics", "expected_cor_flags", "expected_machine", "expected_metadata_version",
        "expected_optional_header_magic", "expected_pe_entry_point_rva", "expected_sorted_mask", "fields",
        "managed_dependencies", "member_references", "metadata_streams", "method_definitions", "native_stub_ranges", "pinvokes", "probe",
        "required_constants", "required_structures", "schema", "sections", "table_row_counts", "type_definitions",
        "type_references"
    )
    Assert-MrieRawExactMembers -Dictionary $Contract -Expected $members -Context "helper_contract"
    if ([string]$Contract["schema"] -cne $script:MrieRawContractSchema) {
        Throw-MrieRawVerifierFault -Code "HELPER_CONTRACT_SCHEMA_MISMATCH"
    }
    if (@($Contract["pinvokes"]).Count -ne 5) { Throw-MrieRawVerifierFault -Code "EXACT_FIVE_PINVOKES_REQUIRED" }
    if (@($Contract["allowed_il_opcodes"]).Count -le 0 -or @($Contract["allowed_il_opcodes"]).Count -gt 256) {
        Throw-MrieRawVerifierFault -Code "IL_OPCODE_ALLOWLIST_BOUND_REFUSED"
    }
}

function Read-MrieRawSignatureType {
    param(
        [byte[]]$Bytes,
        [ref]$Offset,
        [int]$Depth,
        [string]$Context,
        [Collections.IDictionary]$RowCounts
    )
    if ($Depth -gt 8 -or $Offset.Value -ge $Bytes.Length) { Throw-MrieRawVerifierFault -Code "SIGNATURE_TYPE_DEPTH_OR_TRUNCATION" -Detail $Context }
    $element = $Bytes[$Offset.Value]
    $Offset.Value += 1
    $primitiveNames = @{
        0x02 = "BOOLEAN"; 0x03 = "CHAR"; 0x04 = "I1"; 0x05 = "U1"; 0x06 = "I2"; 0x07 = "U2";
        0x08 = "I4"; 0x09 = "U4"; 0x0A = "I8"; 0x0B = "U8"; 0x0C = "R4"; 0x0D = "R8";
        0x0E = "STRING"; 0x18 = "I"; 0x19 = "U"; 0x1C = "OBJECT"
    }
    if ($primitiveNames.ContainsKey([int]$element)) { return [ordered]@{ element = [string]$primitiveNames[[int]$element] } }
    if ($element -eq 0x01) { return [ordered]@{ element = "VOID" } }
    if ($element -eq 0x10) {
        $inner = Read-MrieRawSignatureType -Bytes $Bytes -Offset $Offset -Depth ($Depth + 1) -Context ($Context + ".byref") -RowCounts $RowCounts
        if ([string]$inner["element"] -ceq "VOID" -or [string]$inner["element"] -ceq "BYREF") { Throw-MrieRawVerifierFault -Code "SIGNATURE_BYREF_TARGET_REFUSED" -Detail $Context }
        return [ordered]@{ element = "BYREF"; target = $inner }
    }
    if ($element -eq 0x11 -or $element -eq 0x12) {
        $compressed = Read-MrieRawCompressedUInt32 -Bytes $Bytes -Offset $Offset.Value -End $Bytes.Length -Context ($Context + ".type_token")
        $Offset.Value += [int]$compressed["byte_count"]
        $raw = [uint32]$compressed["value"]
        $tag = $raw -band 0x3
        $rid = $raw -shr 2
        $table = switch ($tag) { 0 { 2 } 1 { 1 } default { -1 } }
        if (
            $rid -eq 0 -or $table -lt 0 -or
            -not (Test-MrieRawDictionaryMember -Dictionary $RowCounts -Name ([string]$table)) -or
            $rid -gt [uint32]$RowCounts[[string]$table]
        ) { Throw-MrieRawVerifierFault -Code "SIGNATURE_TYPE_TOKEN_REFUSED" -Detail $Context }
        return [ordered]@{ element = $(if ($element -eq 0x11) { "VALUETYPE" } else { "CLASS" }); rid = [int64]$rid; table = [int64]$table }
    }
    if ($element -eq 0x1D) {
        $inner = Read-MrieRawSignatureType -Bytes $Bytes -Offset $Offset -Depth ($Depth + 1) -Context ($Context + ".szarray") -RowCounts $RowCounts
        if ([string]$inner["element"] -ceq "VOID" -or [string]$inner["element"] -ceq "BYREF") { Throw-MrieRawVerifierFault -Code "SIGNATURE_SZARRAY_TARGET_REFUSED" -Detail $Context }
        return [ordered]@{ element = "SZARRAY"; target = $inner }
    }
    Throw-MrieRawVerifierFault -Code "SIGNATURE_ELEMENT_TYPE_UNSUPPORTED" -Detail ("{0}:0x{1:X2}" -f $Context, $element)
}

function Read-MrieRawMethodSignature {
    param([byte[]]$Bytes, [string]$Context, [Collections.IDictionary]$RowCounts)
    if ($Bytes.Length -lt 3) { Throw-MrieRawVerifierFault -Code "METHOD_SIGNATURE_TRUNCATED" -Detail $Context }
    $offset = 0
    $callingConvention = $Bytes[$offset]
    $offset += 1
    $baseConvention = $callingConvention -band 0x0F
    if (
        $baseConvention -ne 0 -or ($callingConvention -band 0x10) -ne 0 -or
        ($callingConvention -band 0x40) -ne 0 -or ($callingConvention -band 0x80) -ne 0
    ) { Throw-MrieRawVerifierFault -Code "METHOD_CALLING_CONVENTION_REFUSED" -Detail $Context }
    $parameterCountRecord = Read-MrieRawCompressedUInt32 -Bytes $Bytes -Offset $offset -End $Bytes.Length -Context ($Context + ".parameter_count")
    $offset += [int]$parameterCountRecord["byte_count"]
    $parameterCount = [int64]$parameterCountRecord["value"]
    if ($parameterCount -gt 64) { Throw-MrieRawVerifierFault -Code "METHOD_PARAMETER_COUNT_REFUSED" -Detail $Context }
    $returnType = Read-MrieRawSignatureType -Bytes $Bytes -Offset ([ref]$offset) -Depth 0 -Context ($Context + ".return") -RowCounts $RowCounts
    if ([string]$returnType["element"] -ceq "BYREF") { Throw-MrieRawVerifierFault -Code "METHOD_BYREF_RETURN_REFUSED" -Detail $Context }
    $parameters = [Collections.Generic.List[object]]::new([int]$parameterCount)
    for ($index = 0; $index -lt $parameterCount; $index += 1) {
        $parameter = Read-MrieRawSignatureType -Bytes $Bytes -Offset ([ref]$offset) -Depth 0 -Context ("{0}.parameter[{1}]" -f $Context, $index) -RowCounts $RowCounts
        if ([string]$parameter["element"] -ceq "VOID") { Throw-MrieRawVerifierFault -Code "VOID_METHOD_PARAMETER_REFUSED" -Detail $Context }
        $parameters.Add($parameter)
    }
    if ($offset -ne $Bytes.Length) { Throw-MrieRawVerifierFault -Code "METHOD_SIGNATURE_TRAILING_BYTES" -Detail $Context }
    return [ordered]@{
        has_this = (($callingConvention -band 0x20) -ne 0)
        parameter_count = $parameterCount
        parameters = Get-MrieRawCollectionArray -Collection $parameters -Stage "METHOD_SIGNATURE_PARAMETER_INVENTORY"
        return_type = $returnType
    }
}

function Read-MrieRawFieldSignature {
    param([byte[]]$Bytes, [string]$Context, [Collections.IDictionary]$RowCounts)
    if ($Bytes.Length -lt 2 -or $Bytes[0] -ne 0x06) { Throw-MrieRawVerifierFault -Code "FIELD_SIGNATURE_PREFIX_REFUSED" -Detail $Context }
    $offset = 1
    $fieldType = Read-MrieRawSignatureType -Bytes $Bytes -Offset ([ref]$offset) -Depth 0 -Context $Context -RowCounts $RowCounts
    if ($offset -ne $Bytes.Length -or [string]$fieldType["element"] -ceq "VOID" -or [string]$fieldType["element"] -ceq "BYREF") {
        Throw-MrieRawVerifierFault -Code "FIELD_SIGNATURE_SHAPE_REFUSED" -Detail $Context
    }
    return $fieldType
}

function Read-MrieRawLocalSignature {
    param([byte[]]$Bytes, [string]$Context, [Collections.IDictionary]$RowCounts)
    if ($Bytes.Length -lt 2 -or $Bytes[0] -ne 0x07) { Throw-MrieRawVerifierFault -Code "LOCAL_SIGNATURE_PREFIX_REFUSED" -Detail $Context }
    $offset = 1
    $countRecord = Read-MrieRawCompressedUInt32 -Bytes $Bytes -Offset $offset -End $Bytes.Length -Context ($Context + ".count")
    $offset += [int]$countRecord["byte_count"]
    if ([int64]$countRecord["value"] -gt 64) { Throw-MrieRawVerifierFault -Code "LOCAL_SIGNATURE_COUNT_REFUSED" -Detail $Context }
    $locals = [Collections.Generic.List[object]]::new([int][int64]$countRecord["value"])
    for ($index = 0; $index -lt [int64]$countRecord["value"]; $index += 1) {
        $local = Read-MrieRawSignatureType -Bytes $Bytes -Offset ([ref]$offset) -Depth 0 -Context ("{0}.local[{1}]" -f $Context, $index) -RowCounts $RowCounts
        if ([string]$local["element"] -ceq "VOID") { Throw-MrieRawVerifierFault -Code "VOID_LOCAL_REFUSED" -Detail $Context }
        $locals.Add($local)
    }
    if ($offset -ne $Bytes.Length) { Throw-MrieRawVerifierFault -Code "LOCAL_SIGNATURE_TRAILING_BYTES" -Detail $Context }
    return ,(Get-MrieRawCollectionArray -Collection $locals -Stage "LOCAL_SIGNATURE_INVENTORY")
}

function Get-MrieRawMetadataToken {
    param([int]$Table, [int64]$Rid)
    if ($Table -lt 0 -or $Table -gt 0xFF -or $Rid -le 0 -or $Rid -gt 0x00FFFFFF) { Throw-MrieRawVerifierFault -Code "METADATA_TOKEN_RANGE_REFUSED" }
    return [uint32](([uint32]$Table -shl 24) -bor [uint32]$Rid)
}

function Resolve-MrieRawTypeFullName {
    param(
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [int]$Table,
        [int64]$Rid
    )
    if ($Table -ne 1 -and $Table -ne 2) { Throw-MrieRawVerifierFault -Code "TYPE_NAME_RESOLUTION_TABLE_REFUSED" }
    $rows = @($TableData["tables"][[string]$Table])
    if ($Rid -le 0 -or $Rid -gt $rows.Count) { Throw-MrieRawVerifierFault -Code "TYPE_NAME_RESOLUTION_RID_REFUSED" }
    $row = $rows[[int]$Rid - 1]
    $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["TypeName"]) -Context "type.name"
    $namespace = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["TypeNamespace"]) -Context "type.namespace"
    return $(if ([string]::IsNullOrEmpty($namespace)) { $name } else { $namespace + "." + $name })
}

function Get-MrieRawTokenFromCodedValue {
    param([Collections.IDictionary]$Value)
    if ([int64]$Value["rid"] -eq 0) { return [uint32]0 }
    return Get-MrieRawMetadataToken -Table ([int]$Value["table"]) -Rid ([int64]$Value["rid"])
}

function ConvertTo-MrieRawSignatureTypeKey {
    param(
        [Collections.IDictionary]$Type,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [int]$Depth = 0
    )
    if ($Depth -gt 8) { Throw-MrieRawVerifierFault -Code "SIGNATURE_TYPE_KEY_DEPTH_REFUSED" }
    $element = [string]$Type["element"]
    if ($element -ceq "CLASS" -or $element -ceq "VALUETYPE") {
        $name = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table ([int]$Type["table"]) -Rid ([int64]$Type["rid"])
        return ($element + ":" + $name)
    }
    if ($element -ceq "SZARRAY" -or $element -ceq "BYREF") {
        return ($element + "<" + (ConvertTo-MrieRawSignatureTypeKey -Type $Type["target"] -TableData $TableData -Heaps $Heaps -Depth ($Depth + 1)) + ">")
    }
    if ($element -notin @("VOID", "BOOLEAN", "CHAR", "I1", "U1", "I2", "U2", "I4", "U4", "I8", "U8", "R4", "R8", "STRING", "I", "U", "OBJECT")) {
        Throw-MrieRawVerifierFault -Code "SIGNATURE_TYPE_KEY_ELEMENT_REFUSED" -Detail $element
    }
    return $element
}

function Get-MrieRawMethodSignatureKey {
    param(
        [string]$DeclaringType,
        [string]$Name,
        [Collections.IDictionary]$Signature,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps
    )
    $returnKey = ConvertTo-MrieRawSignatureTypeKey -Type $Signature["return_type"] -TableData $TableData -Heaps $Heaps
    $parameterKeys = [Collections.Generic.List[string]]::new([int][int64]$Signature["parameter_count"])
    foreach ($parameter in @($Signature["parameters"])) {
        $parameterKeys.Add((ConvertTo-MrieRawSignatureTypeKey -Type $parameter -TableData $TableData -Heaps $Heaps))
    }
    $dispatch = if ([bool]$Signature["has_this"]) { "I" } else { "S" }
    return ($DeclaringType + "::" + $Name + "|" + $dispatch + "|" + $returnKey + "(" + [string]::Join(",", $parameterKeys.ToArray()) + ")")
}

function Get-MrieRawManagedApiCeiling {
    $types = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in @(
        "Microsoft.Win32.SafeHandles.SafeFileHandle",
        "System.BitConverter", "System.Boolean", "System.Byte", "System.Char", "System.Exception", "System.Int32",
        "System.InvalidOperationException", "System.Object", "System.OverflowException", "System.String",
        "System.StringComparison", "System.Text.StringBuilder", "System.UInt32", "System.UInt64", "System.ValueType",
        "System.Runtime.InteropServices.Marshal", "System.Runtime.InteropServices.SafeHandle"
    )) { $null = $types.Add($name) }

    $members = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in @(
        "Microsoft.Win32.SafeHandles.SafeFileHandle::get_IsClosed|I|BOOLEAN()",
        "Microsoft.Win32.SafeHandles.SafeFileHandle::get_IsInvalid|I|BOOLEAN()",
        "System.BitConverter::ToString|S|STRING(SZARRAY<U1>,I4,I4)",
        "System.BitConverter::ToUInt64|S|U8(SZARRAY<U1>,I4)",
        "System.Exception::.ctor|I|VOID()",
        "System.InvalidOperationException::.ctor|I|VOID()",
        "System.OverflowException::.ctor|I|VOID()",
        "System.Runtime.InteropServices.Marshal::GetLastWin32Error|S|I4()",
        "System.Runtime.InteropServices.SafeHandle::get_IsClosed|I|BOOLEAN()", "System.Runtime.InteropServices.SafeHandle::get_IsInvalid|I|BOOLEAN()",
        "System.String::.ctor|I|VOID(SZARRAY<CHAR>,I4,I4)",
        "System.String::Equals|S|BOOLEAN(STRING,STRING,VALUETYPE:System.StringComparison)",
        "System.Text.StringBuilder::.ctor|I|VOID(I4)",
        "System.Text.StringBuilder::Append|I|CLASS:System.Text.StringBuilder(STRING)", "System.Text.StringBuilder::ToString|I|STRING()"
    )) { $null = $members.Add($name) }
    return [ordered]@{ members = $members; types = $types }
}

function Get-MrieRawNativePInvokeCeiling {
    return @(
        [ordered]@{
            managed_name = "GetFinalPathNameByHandleW"; mapping_flags = [int64]0x0145; module = "kernel32.dll"; native_name = "GetFinalPathNameByHandleW"
            parameter_flags = @(0, 0, 0, 0)
            signature = "NATIVE::GetFinalPathNameByHandleW|S|U4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<CHAR>,U4,U4)"
        },
        [ordered]@{
            managed_name = "GetFileInformationByHandleEx"; mapping_flags = [int64]0x0141; module = "kernel32.dll"; native_name = "GetFileInformationByHandleEx"
            parameter_flags = @(0, 0, 0, 0)
            signature = "NATIVE::GetFileInformationByHandleEx|S|BOOLEAN(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,I4,SZARRAY<U1>,U4)"
        },
        [ordered]@{
            managed_name = "DeviceIoControl"; mapping_flags = [int64]0x0141; module = "kernel32.dll"; native_name = "DeviceIoControl"
            parameter_flags = @(0, 0, 0, 0, 0, 0, 0, 0)
            signature = "NATIVE::DeviceIoControl|S|BOOLEAN(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,U4,I,U4,SZARRAY<U1>,U4,BYREF<U4>,I)"
        },
        [ordered]@{
            managed_name = "NtQueryEaFile"; mapping_flags = [int64]0x0101; module = "ntdll.dll"; native_name = "NtQueryEaFile"
            parameter_flags = @(0, 0, 0, 0, 0, 0, 0, 0, 0)
            signature = "NATIVE::NtQueryEaFile|S|I4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<U1>,SZARRAY<U1>,U4,BOOLEAN,I,U4,I,BOOLEAN)"
        },
        [ordered]@{
            managed_name = "NtQueryInformationFile"; mapping_flags = [int64]0x0101; module = "ntdll.dll"; native_name = "NtQueryInformationFile"
            parameter_flags = @(0, 0, 0, 0, 0)
            signature = "NATIVE::NtQueryInformationFile|S|I4(CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle,SZARRAY<U1>,SZARRAY<U1>,U4,I4)"
        }
    )
}

function Assert-MrieRawMetadataSemantics {
    param(
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$Contract,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_SEMANTICS_BEFORE"
    $tables = $TableData["tables"]
    $module = @($tables["0"])[0]
    if ([int64]$module["Generation"] -ne 0) { Throw-MrieRawVerifierFault -Code "MODULE_GENERATION_REFUSED" }
    $assemblyContract = Get-MrieRawRequiredMember -Dictionary $Contract -Name "assembly" -Context "helper_contract"
    if ($assemblyContract -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "ASSEMBLY_CONTRACT_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $assemblyContract -Expected @("culture", "flags", "hash_algorithm", "module_name", "mvid", "name", "public_key_sha256", "version") -Context "contract.assembly"
    $moduleName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$module["Name"]) -Context "module.name"
    if ($moduleName -cne [string]$assemblyContract["module_name"] -or [string]$Heaps["mvid"] -cne [string]$assemblyContract["mvid"]) {
        Throw-MrieRawVerifierFault -Code "MODULE_IDENTITY_CONTRACT_MISMATCH"
    }
    $assembly = @($tables["32"])[0]
    $assemblyName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$assembly["Name"]) -Context "assembly.name"
    $assemblyCulture = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$assembly["Culture"]) -Context "assembly.culture"
    $publicKey = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$assembly["PublicKey"]) -Context "assembly.public_key"
    $version = "{0}.{1}.{2}.{3}" -f $assembly["MajorVersion"], $assembly["MinorVersion"], $assembly["BuildNumber"], $assembly["RevisionNumber"]
    if (
        $assemblyName -cne [string]$assemblyContract["name"] -or $assemblyCulture -cne [string]$assemblyContract["culture"] -or
        [int64]$assembly["Flags"] -ne [int64]$assemblyContract["flags"] -or
        [int64]$assembly["HashAlgId"] -ne [int64]$assemblyContract["hash_algorithm"] -or
        $version -cne [string]$assemblyContract["version"] -or
        (Get-MrieRawSha256 -Bytes ([byte[]]$publicKey["bytes"])) -cne [string]$assemblyContract["public_key_sha256"]
    ) { Throw-MrieRawVerifierFault -Code "ASSEMBLY_IDENTITY_CONTRACT_MISMATCH" }
    if ([int64]$assembly["Flags"] -ne 0 -or [int64]$publicKey["length"] -ne 0 -or -not [string]::IsNullOrEmpty($assemblyCulture)) {
        Throw-MrieRawVerifierFault -Code "SIGNED_OR_CULTURED_ASSEMBLY_REFUSED"
    }

    $dependencyContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "managed_dependencies" -Context "helper_contract")
    $assemblyRefs = @($tables["35"])
    if ($assemblyRefs.Count -ne $dependencyContracts.Count -or $assemblyRefs.Count -le 0 -or $assemblyRefs.Count -gt 8) {
        Throw-MrieRawVerifierFault -Code "MANAGED_DEPENDENCY_COUNT_REFUSED"
    }
    $frameworkNames = @("mscorlib", "System", "System.Core", "System.Runtime", "Microsoft.Win32.Primitives", "System.Runtime.Handles")
    $assemblyRefIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index = 0; $index -lt $assemblyRefs.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "ASSEMBLY_REFERENCE_SEMANTICS"
        $row = $assemblyRefs[$index]
        $expected = $dependencyContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "DEPENDENCY_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("culture", "flags", "name", "public_key_or_token_sha256", "trust_class", "version") -Context ("contract.managed_dependencies[{0}]" -f $index)
        $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Name"]) -Context "assembly_ref.name"
        $culture = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Culture"]) -Context "assembly_ref.culture"
        $tokenBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["PublicKeyOrToken"]) -Context "assembly_ref.token"
        $hashBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["HashValue"]) -Context "assembly_ref.hash"
        $dependencyVersion = "{0}.{1}.{2}.{3}" -f $row["MajorVersion"], $row["MinorVersion"], $row["BuildNumber"], $row["RevisionNumber"]
        if (
            $name -notin $frameworkNames -or [string]$expected["trust_class"] -cne "TRUSTED_HOST_FRAMEWORK" -or
            $name -cne [string]$expected["name"] -or $culture -cne [string]$expected["culture"] -or
            [int64]$row["Flags"] -ne [int64]$expected["flags"] -or $dependencyVersion -cne [string]$expected["version"] -or
            (Get-MrieRawSha256 -Bytes ([byte[]]$tokenBlob["bytes"])) -cne [string]$expected["public_key_or_token_sha256"] -or
            [int64]$hashBlob["length"] -ne 0
        ) { Throw-MrieRawVerifierFault -Code "MANAGED_DEPENDENCY_CONTRACT_MISMATCH" -Detail $name }
        $assemblyRefIdentity = $name + "|" + $dependencyVersion + "|" + $culture + "|" + [string][int64]$row["Flags"] + "|" + (Get-MrieRawSha256 -Bytes ([byte[]]$tokenBlob["bytes"]))
        if (-not $assemblyRefIdentities.Add($assemblyRefIdentity)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_ASSEMBLY_REFERENCE_IDENTITY_REFUSED" -Detail $name }
    }

    $managedApiCeiling = Get-MrieRawManagedApiCeiling
    $hardAllowedTypes = [Collections.Generic.HashSet[string]]($managedApiCeiling["types"])
    $hardAllowedMembers = [Collections.Generic.HashSet[string]]($managedApiCeiling["members"])
    $typeNameByToken = [ordered]@{}
    $typeRefContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "type_references" -Context "helper_contract")
    $typeRefs = @($tables["1"])
    if ($typeRefs.Count -ne $typeRefContracts.Count) { Throw-MrieRawVerifierFault -Code "TYPE_REFERENCE_COUNT_MISMATCH" }
    $typeRefIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index = 0; $index -lt $typeRefs.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "TYPE_REFERENCE_SEMANTICS"
        $row = $typeRefs[$index]
        $expected = $typeRefContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "TYPE_REFERENCE_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("full_name", "resolution_scope_token", "token") -Context ("contract.type_references[{0}]" -f $index)
        $token = Get-MrieRawMetadataToken -Table 1 -Rid ($index + 1)
        $scopeToken = Get-MrieRawTokenFromCodedValue -Value $row["ResolutionScope"]
        $fullName = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 1 -Rid ($index + 1)
        if (
            [int64]$row["ResolutionScope"]["table"] -ne 35 -or
            [int64]$row["ResolutionScope"]["rid"] -le 0 -or
            [int64]$row["ResolutionScope"]["rid"] -gt $assemblyRefs.Count -or
            -not $hardAllowedTypes.Contains($fullName)
        ) { Throw-MrieRawVerifierFault -Code "MANAGED_TYPE_REFERENCE_OUTSIDE_HARD_CEILING" -Detail $fullName }
        if (
            $token -ne [uint32]$expected["token"] -or $scopeToken -ne [uint32]$expected["resolution_scope_token"] -or
            $fullName -cne [string]$expected["full_name"]
        ) { Throw-MrieRawVerifierFault -Code "TYPE_REFERENCE_CONTRACT_MISMATCH" }
        if (-not $typeRefIdentities.Add(([string]$scopeToken + "|" + $fullName))) { Throw-MrieRawVerifierFault -Code "DUPLICATE_TYPE_REFERENCE_IDENTITY_REFUSED" -Detail $fullName }
        $typeNameByToken.Add([string]$token, $fullName)
    }

    $memberRefContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "member_references" -Context "helper_contract")
    $memberRefs = @($tables["10"])
    if ($memberRefs.Count -ne $memberRefContracts.Count) { Throw-MrieRawVerifierFault -Code "MEMBER_REFERENCE_COUNT_MISMATCH" }
    $memberRefSignatures = [ordered]@{}
    $memberRefIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index = 0; $index -lt $memberRefs.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "MEMBER_REFERENCE_SEMANTICS"
        $row = $memberRefs[$index]
        $expected = $memberRefContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "MEMBER_REFERENCE_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("name", "parent_token", "signature_sha256", "token") -Context ("contract.member_references[{0}]" -f $index)
        if ([int64]$row["Class"]["table"] -ne 1 -or [int64]$row["Class"]["rid"] -le 0 -or [int64]$row["Class"]["rid"] -gt $typeRefs.Count) {
            Throw-MrieRawVerifierFault -Code "MEMBER_REFERENCE_PARENT_KIND_REFUSED"
        }
        $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Name"]) -Context "member_ref.name"
        $signatureBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["Signature"]) -Context "member_ref.signature"
        $memberSignatureBytes = [byte[]]$signatureBlob["bytes"]
        if ($memberSignatureBytes.Length -gt 0 -and $memberSignatureBytes[0] -eq 0x06) {
            Throw-MrieRawVerifierFault -Code "EXTERNAL_FIELD_MEMBER_REFERENCE_REFUSED"
        }
        $signature = Read-MrieRawMethodSignature -Bytes $memberSignatureBytes -Context ("member_ref." + $name) -RowCounts $TableData["row_counts"]
        $token = Get-MrieRawMetadataToken -Table 10 -Rid ($index + 1)
        $parentToken = Get-MrieRawTokenFromCodedValue -Value $row["Class"]
        $declaringTypeName = [string]$typeNameByToken[[string]$parentToken]
        $managedMember = Get-MrieRawMethodSignatureKey -DeclaringType $declaringTypeName -Name $name -Signature $signature -TableData $TableData -Heaps $Heaps
        if (-not $hardAllowedMembers.Contains($managedMember)) {
            Throw-MrieRawVerifierFault -Code "MANAGED_MEMBER_SIGNATURE_OUTSIDE_HARD_CEILING" -Detail $managedMember
        }
        if (
            $token -ne [uint32]$expected["token"] -or $parentToken -ne [uint32]$expected["parent_token"] -or
            $name -cne [string]$expected["name"] -or
            (Get-MrieRawSha256 -Bytes $memberSignatureBytes) -cne [string]$expected["signature_sha256"]
        ) { Throw-MrieRawVerifierFault -Code "MEMBER_REFERENCE_CONTRACT_MISMATCH" -Detail $name }
        $memberRefIdentity = [string]$parentToken + "|" + $name + "|" + (Get-MrieRawSha256 -Bytes $memberSignatureBytes)
        if (-not $memberRefIdentities.Add($memberRefIdentity)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_MEMBER_REFERENCE_IDENTITY_REFUSED" -Detail $name }
        $memberRefSignatures.Add([string]$token, $signature)
    }

    $moduleRefs = @($tables["26"])
    if ($moduleRefs.Count -ne 2) { Throw-MrieRawVerifierFault -Code "EXACT_TWO_NATIVE_MODULE_REFS_REQUIRED" }
    [string[]]$moduleRefNames = [string[]]::new($moduleRefs.Count)
    for ($index = 0; $index -lt $moduleRefs.Count; $index += 1) {
        $moduleRefNames[$index] = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$moduleRefs[$index]["Name"]) -Context "module_ref.name"
    }
    if ($moduleRefNames[0] -cne "kernel32.dll" -or $moduleRefNames[1] -cne "ntdll.dll") {
        Throw-MrieRawVerifierFault -Code "NATIVE_MODULE_REF_SET_OR_ORDER_REFUSED"
    }

    $typeDefs = @($tables["2"])
    $fieldRows = @($tables["4"])
    $methodRows = @($tables["6"])
    $typeContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "type_definitions" -Context "helper_contract")
    if ($typeDefs.Count -ne $typeContracts.Count) { Throw-MrieRawVerifierFault -Code "TYPE_DEFINITION_COUNT_MISMATCH" }
    $fieldOwners = [int[]]::new($fieldRows.Count)
    $methodOwners = [int[]]::new($methodRows.Count)
    $typeDefIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    [int64]$publicTypeCount = 0
    for ($index = 0; $index -lt $typeDefs.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "TYPE_DEFINITION_SEMANTICS"
        $row = $typeDefs[$index]
        $fieldStart = [int64]$row["FieldList"]["rid"]
        $methodStart = [int64]$row["MethodList"]["rid"]
        $fieldEnd = if ($index + 1 -lt $typeDefs.Count) { [int64]$typeDefs[$index + 1]["FieldList"]["rid"] - 1 } else { $fieldRows.Count }
        $methodEnd = if ($index + 1 -lt $typeDefs.Count) { [int64]$typeDefs[$index + 1]["MethodList"]["rid"] - 1 } else { $methodRows.Count }
        if ($fieldStart -lt 1 -or $fieldStart -gt ($fieldRows.Count + 1) -or $fieldEnd -lt ($fieldStart - 1) -or $methodStart -lt 1 -or $methodStart -gt ($methodRows.Count + 1) -or $methodEnd -lt ($methodStart - 1)) {
            Throw-MrieRawVerifierFault -Code "TYPE_MEMBER_OWNERSHIP_RANGE_REFUSED"
        }
        for ($rid = $fieldStart; $rid -le $fieldEnd; $rid += 1) { if ($fieldOwners[$rid - 1] -ne 0) { Throw-MrieRawVerifierFault -Code "FIELD_MULTI_OWNER_REFUSED" }; $fieldOwners[$rid - 1] = $index + 1 }
        for ($rid = $methodStart; $rid -le $methodEnd; $rid += 1) { if ($methodOwners[$rid - 1] -ne 0) { Throw-MrieRawVerifierFault -Code "METHOD_MULTI_OWNER_REFUSED" }; $methodOwners[$rid - 1] = $index + 1 }
        $expected = $typeContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "TYPE_DEFINITION_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("extends_token", "field_end", "field_start", "flags", "full_name", "method_end", "method_start", "token") -Context ("contract.type_definitions[{0}]" -f $index)
        $fullName = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 2 -Rid ($index + 1)
        $token = Get-MrieRawMetadataToken -Table 2 -Rid ($index + 1)
        $extendsToken = Get-MrieRawTokenFromCodedValue -Value $row["Extends"]
        if (
            $token -ne [uint32]$expected["token"] -or $fullName -cne [string]$expected["full_name"] -or
            [int64]$row["Flags"] -ne [int64]$expected["flags"] -or $extendsToken -ne [uint32]$expected["extends_token"] -or
            $fieldStart -ne [int64]$expected["field_start"] -or $fieldEnd -ne [int64]$expected["field_end"] -or
            $methodStart -ne [int64]$expected["method_start"] -or $methodEnd -ne [int64]$expected["method_end"]
        ) { Throw-MrieRawVerifierFault -Code "TYPE_DEFINITION_CONTRACT_MISMATCH" -Detail $fullName }
        if (-not $typeDefIdentities.Add($fullName)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_TYPE_DEFINITION_IDENTITY_REFUSED" -Detail $fullName }
        $typeVisibility = [int64]$row["Flags"] -band 0x00000007
        if ($fullName -ceq "MRIE.Phase3D.NativeMetadataHelper") {
            if ($typeVisibility -ne 1) { Throw-MrieRawVerifierFault -Code "PROBE_TYPE_MUST_BE_SOLE_PUBLIC_TYPE" }
            $publicTypeCount += 1
        }
        elseif ($typeVisibility -ne 0) { Throw-MrieRawVerifierFault -Code "NONPROBE_PUBLIC_OR_NESTED_TYPE_REFUSED" -Detail $fullName }
        if ($extendsToken -ne 0) {
            $extendsTable = [int]($extendsToken -shr 24)
            $extendsRid = [int64]($extendsToken -band 0x00FFFFFF)
            if ($extendsTable -notin @(1, 2) -or $extendsRid -le 0) { Throw-MrieRawVerifierFault -Code "TYPE_DEFINITION_EXTENDS_KIND_REFUSED" }
            $extendsName = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table $extendsTable -Rid $extendsRid
            if ($extendsName -ceq "System.MulticastDelegate") { Throw-MrieRawVerifierFault -Code "DELEGATE_TYPE_DEFINITION_REFUSED" -Detail $fullName }
        }
        if ($index -eq 0 -and ($fullName -cne "<Module>" -or $extendsToken -ne 0 -or [int64]$row["Flags"] -ne 0)) {
            Throw-MrieRawVerifierFault -Code "MODULE_TYPEDEF_SHAPE_REFUSED"
        }
    }
    if ($publicTypeCount -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_PUBLIC_PROBE_TYPE_REQUIRED" }
    if ($fieldOwners -contains 0 -or $methodOwners -contains 0) { Throw-MrieRawVerifierFault -Code "UNOWNED_FIELD_OR_METHOD_REFUSED" }

    $fieldContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "fields" -Context "helper_contract")
    if ($fieldRows.Count -ne $fieldContracts.Count) { Throw-MrieRawVerifierFault -Code "FIELD_DEFINITION_COUNT_MISMATCH" }
    $fieldSignatures = [ordered]@{}
    $fieldIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index = 0; $index -lt $fieldRows.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "FIELD_DEFINITION_SEMANTICS"
        $row = $fieldRows[$index]
        $expected = $fieldContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "FIELD_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("declaring_type", "flags", "name", "signature_sha256", "token") -Context ("contract.fields[{0}]" -f $index)
        $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Name"]) -Context "field.name"
        $signatureBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["Signature"]) -Context "field.signature"
        $signatureHash = Get-MrieRawSha256 -Bytes ([byte[]]$signatureBlob["bytes"])
        $signature = Read-MrieRawFieldSignature -Bytes ([byte[]]$signatureBlob["bytes"]) -Context ("field." + $name) -RowCounts $TableData["row_counts"]
        $token = Get-MrieRawMetadataToken -Table 4 -Rid ($index + 1)
        $ownerToken = Get-MrieRawMetadataToken -Table 2 -Rid $fieldOwners[$index]
        if (
            $token -ne [uint32]$expected["token"] -or $ownerToken -ne [uint32]$expected["declaring_type"] -or
            $name -cne [string]$expected["name"] -or [int64]$row["Flags"] -ne [int64]$expected["flags"] -or
            $signatureHash -cne [string]$expected["signature_sha256"]
        ) { Throw-MrieRawVerifierFault -Code "FIELD_DEFINITION_CONTRACT_MISMATCH" -Detail $name }
        if (([int64]$row["Flags"] -band 0x0007) -ne 1) { Throw-MrieRawVerifierFault -Code "NONPRIVATE_FIELD_REFUSED" -Detail $name }
        if (-not $fieldIdentities.Add(([string]$ownerToken + "|" + $name + "|" + $signatureHash))) { Throw-MrieRawVerifierFault -Code "DUPLICATE_FIELD_IDENTITY_REFUSED" -Detail $name }
        if (([int64]$row["Flags"] -band 0x0010) -ne 0 -and ([int64]$row["Flags"] -band 0x0040) -eq 0) {
            Throw-MrieRawVerifierFault -Code "MUTABLE_OR_NONLITERAL_STATIC_FIELD_REFUSED" -Detail $name
        }
        $fieldSignatures.Add([string]$token, $signature)
    }

    $methodContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "method_definitions" -Context "helper_contract")
    if ($methodRows.Count -ne $methodContracts.Count) { Throw-MrieRawVerifierFault -Code "METHOD_DEFINITION_COUNT_MISMATCH" }
    $methodSignatures = [ordered]@{}
    $methodIdentities = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    [int64]$publicMethodCount = 0
    for ($index = 0; $index -lt $methodRows.Count; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METHOD_DEFINITION_SEMANTICS"
        $row = $methodRows[$index]
        $expected = $methodContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "METHOD_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("body_sha256", "declaring_type", "flags", "impl_flags", "name", "rva", "signature_sha256", "token") -Context ("contract.method_definitions[{0}]" -f $index)
        $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Name"]) -Context "method.name"
        if ($name -ceq ".cctor" -or $name -ceq "Finalize" -or $name -ceq "BeginInvoke" -or $name -ceq "EndInvoke") {
            Throw-MrieRawVerifierFault -Code "INITIALIZER_FINALIZER_OR_DELEGATE_METHOD_REFUSED" -Detail $name
        }
        $signatureBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["Signature"]) -Context "method.signature"
        $signatureHash = Get-MrieRawSha256 -Bytes ([byte[]]$signatureBlob["bytes"])
        $signature = Read-MrieRawMethodSignature -Bytes ([byte[]]$signatureBlob["bytes"]) -Context ("method." + $name) -RowCounts $TableData["row_counts"]
        $token = Get-MrieRawMetadataToken -Table 6 -Rid ($index + 1)
        $ownerToken = Get-MrieRawMetadataToken -Table 2 -Rid $methodOwners[$index]
        if (
            $token -ne [uint32]$expected["token"] -or $ownerToken -ne [uint32]$expected["declaring_type"] -or
            $name -cne [string]$expected["name"] -or [int64]$row["Flags"] -ne [int64]$expected["flags"] -or
            [int64]$row["ImplFlags"] -ne [int64]$expected["impl_flags"] -or [int64]$row["RVA"] -ne [int64]$expected["rva"] -or
            $signatureHash -cne [string]$expected["signature_sha256"]
        ) { Throw-MrieRawVerifierFault -Code "METHOD_DEFINITION_CONTRACT_MISMATCH" -Detail $name }
        if (
            ([int64]$row["Flags"] -band 0x0448) -ne 0 -or
            ([int64]$row["Flags"] -band 0x0010) -eq 0 -or
            ([int64]$row["ImplFlags"] -band 0x1037) -ne 0
        ) {
            Throw-MrieRawVerifierFault -Code "NONSTATIC_ABSTRACT_VIRTUAL_UNMANAGED_EXPORT_RUNTIME_NATIVE_FORWARD_OR_SYNCHRONIZED_METHOD_REFUSED" -Detail $name
        }
        if (-not $methodIdentities.Add(([string]$ownerToken + "|" + $name + "|" + $signatureHash))) { Throw-MrieRawVerifierFault -Code "DUPLICATE_METHOD_IDENTITY_REFUSED" -Detail $name }
        $methodAccess = [int64]$row["Flags"] -band 0x0007
        if ($methodAccess -eq 6) { $publicMethodCount += 1 }
        elseif ($methodAccess -ne 1) { Throw-MrieRawVerifierFault -Code "METHOD_ACCESSIBILITY_OUTSIDE_PRIVATE_OR_PUBLIC_REFUSED" -Detail $name }
        $methodSignatures.Add([string]$token, $signature)
    }
    if ($publicMethodCount -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_PUBLIC_METHOD_REQUIRED" }

    $probe = Get-MrieRawRequiredMember -Dictionary $Contract -Name "probe" -Context "helper_contract"
    if ($probe -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "PROBE_CONTRACT_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $probe -Expected @("method_name", "method_token", "signature_sha256", "type_full_name", "type_token") -Context "contract.probe"
    $probeMethodRid = ([uint32]$probe["method_token"] -band 0x00FFFFFF)
    $probeTypeRid = ([uint32]$probe["type_token"] -band 0x00FFFFFF)
    if (
        ([uint32]$probe["method_token"] -shr 24) -ne 6 -or ([uint32]$probe["type_token"] -shr 24) -ne 2 -or
        $probeMethodRid -eq 0 -or $probeMethodRid -gt $methodRows.Count -or
        $probeTypeRid -eq 0 -or $probeTypeRid -gt $typeDefs.Count
    ) {
        Throw-MrieRawVerifierFault -Code "PROBE_TOKEN_KIND_REFUSED"
    }
    $probeMethod = $methodRows[[int]$probeMethodRid - 1]
    $probeTypeName = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 2 -Rid $probeTypeRid
    $probeMethodName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$probeMethod["Name"]) -Context "probe.method_name"
    $probeSignatureBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$probeMethod["Signature"]) -Context "probe.signature"
    if (
        [string]$probe["type_full_name"] -cne "MRIE.Phase3D.NativeMetadataHelper" -or
        [string]$probe["method_name"] -cne "Probe" -or
        $probeTypeName -cne [string]$probe["type_full_name"] -or $probeMethodName -cne [string]$probe["method_name"] -or
        (Get-MrieRawSha256 -Bytes ([byte[]]$probeSignatureBlob["bytes"])) -cne [string]$probe["signature_sha256"] -or
        $methodOwners[[int]$probeMethodRid - 1] -ne $probeTypeRid -or
        ([int64]$probeMethod["Flags"] -band 0x0016) -ne 0x0016 -or ([int64]$probeMethod["Flags"] -band 0x2000) -ne 0
    ) { Throw-MrieRawVerifierFault -Code "PROBE_METHOD_BINDING_REFUSED" }
    $probeSignature = $methodSignatures[[string][uint32]$probe["method_token"]]
    if (
        [int64]$probeSignature["parameter_count"] -ne 1 -or [bool]$probeSignature["has_this"] -or
        [string]$probeSignature["return_type"]["element"] -cne "STRING" -or
        [string]$probeSignature["parameters"][0]["element"] -cne "CLASS"
    ) {
        Throw-MrieRawVerifierFault -Code "PROBE_SAFEFILEHANDLE_SIGNATURE_REQUIRED"
    }
    $probeParameter = $probeSignature["parameters"][0]
    if (
        [int64]$probeParameter["table"] -ne 1 -or
        (Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 1 -Rid ([int64]$probeParameter["rid"])) -cne "Microsoft.Win32.SafeHandles.SafeFileHandle"
    ) { Throw-MrieRawVerifierFault -Code "PROBE_SAFEFILEHANDLE_TYPE_MISMATCH" }
    $sameNameCount = 0
    for ($index = 0; $index -lt $methodRows.Count; $index += 1) {
        if ($methodOwners[$index] -eq $probeTypeRid -and (Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$methodRows[$index]["Name"]) -Context "probe.overload") -ceq $probeMethodName) { $sameNameCount += 1 }
    }
    if ($sameNameCount -ne 1) { Throw-MrieRawVerifierFault -Code "PROBE_OVERLOAD_AMBIGUITY_REFUSED" }

    $pinvokeContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "pinvokes" -Context "helper_contract")
    $implMaps = @($tables["28"])
    if ($implMaps.Count -ne 5 -or $pinvokeContracts.Count -ne 5) { Throw-MrieRawVerifierFault -Code "IMPLMAP_EXACT_FIVE_REQUIRED" }
    $requiredNativeNames = @("GetFinalPathNameByHandleW", "GetFileInformationByHandleEx", "DeviceIoControl", "NtQueryEaFile", "NtQueryInformationFile")
    $hardNativeCeiling = @(Get-MrieRawNativePInvokeCeiling)
    $pinvokeMethodTokens = [Collections.Generic.HashSet[uint32]]::new()
    $pinvokeNamesByToken = [ordered]@{}
    $pinvokeParameterFlagsByMethodToken = [ordered]@{}
    for ($index = 0; $index -lt 5; $index += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PINVOKE_SEMANTICS"
        $row = $implMaps[$index]
        $expected = $pinvokeContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "PINVOKE_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("managed_name", "mapping_flags", "method_token", "module", "native_name", "signature_sha256") -Context ("contract.pinvokes[{0}]" -f $index)
        if (
            [int64]$row["MemberForwarded"]["table"] -ne 6 -or
            [int64]$row["MemberForwarded"]["rid"] -le 0 -or
            [int64]$row["MemberForwarded"]["rid"] -gt $methodRows.Count
        ) { Throw-MrieRawVerifierFault -Code "IMPLMAP_MUST_FORWARD_METHODDEF" }
        $methodRid = [int64]$row["MemberForwarded"]["rid"]
        $methodToken = Get-MrieRawMetadataToken -Table 6 -Rid $methodRid
        $method = $methodRows[[int]$methodRid - 1]
        $methodName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$method["Name"]) -Context "pinvoke.managed_name"
        $nativeName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["ImportName"]) -Context "pinvoke.native_name"
        $scopeRid = [int64]$row["ImportScope"]["rid"]
        if ($scopeRid -le 0 -or $scopeRid -gt $moduleRefs.Count) { Throw-MrieRawVerifierFault -Code "PINVOKE_MODULE_SCOPE_REFUSED" }
        $moduleName = $moduleRefNames[[int]$scopeRid - 1]
        $signatureBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$method["Signature"]) -Context "pinvoke.signature"
        $hardNative = $hardNativeCeiling[$index]
        $hardParameterFlags = @($hardNative["parameter_flags"])
        $nativeSignatureKey = Get-MrieRawMethodSignatureKey -DeclaringType "NATIVE" -Name $nativeName -Signature $methodSignatures[[string]$methodToken] -TableData $TableData -Heaps $Heaps
        if (
            $nativeName -cne $requiredNativeNames[$index] -or $nativeName -cne [string]$expected["native_name"] -or
            $methodName -cne [string]$expected["managed_name"] -or $moduleName -cne [string]$expected["module"] -or
            $methodToken -ne [uint32]$expected["method_token"] -or [int64]$row["MappingFlags"] -ne [int64]$expected["mapping_flags"] -or
            (Get-MrieRawSha256 -Bytes ([byte[]]$signatureBlob["bytes"])) -cne [string]$expected["signature_sha256"] -or
            $methodName -cne [string]$hardNative["managed_name"] -or $moduleName -cne [string]$hardNative["module"] -or
            [int64]$row["MappingFlags"] -ne [int64]$hardNative["mapping_flags"] -or $nativeSignatureKey -cne [string]$hardNative["signature"] -or
            $hardParameterFlags.Count -ne [int64]$methodSignatures[[string]$methodToken]["parameter_count"] -or
            [int64]$method["RVA"] -ne 0 -or [int64]$method["Flags"] -ne 0x2091 -or [int64]$method["ImplFlags"] -ne 0x0080
        ) { Throw-MrieRawVerifierFault -Code "IMPLMAP_PINVOKE_CONTRACT_MISMATCH" -Detail $nativeName }
        if (-not $pinvokeMethodTokens.Add($methodToken)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_IMPLMAP_METHOD_REFUSED" }
        $pinvokeNamesByToken.Add([string]$methodToken, $nativeName)
        $pinvokeParameterFlagsByMethodToken.Add([string]$methodToken, $hardParameterFlags)
    }
    if ($pinvokeMethodTokens.Count -ne 5) { Throw-MrieRawVerifierFault -Code "IMPLMAP_METHOD_BIJECTION_COUNT_REFUSED" }
    for ($index = 0; $index -lt $methodRows.Count; $index += 1) {
        $token = Get-MrieRawMetadataToken -Table 6 -Rid ($index + 1)
        $hasPInvoke = (([int64]$methodRows[$index]["Flags"] -band 0x2000) -ne 0)
        if ($hasPInvoke -ne $pinvokeMethodTokens.Contains($token)) { Throw-MrieRawVerifierFault -Code "PINVOKE_FLAG_IMPLMAP_BIJECTION_FAILED" }
    }

    Assert-MrieRawConstantsAndStructures -TableData $TableData -Heaps $Heaps -Contract $Contract -FieldOwners $fieldOwners -FieldSignatures $fieldSignatures
    Assert-MrieRawParameterOwnership -TableData $TableData -Heaps $Heaps -MethodSignatures $methodSignatures -PInvokeParameterFlagsByMethodToken $pinvokeParameterFlagsByMethodToken
    [uint32[]]$sortedPInvokeMethodTokens = @($pinvokeMethodTokens)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PINVOKE_TOKEN_SORT_BEFORE"
    [Array]::Sort($sortedPInvokeMethodTokens)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "PINVOKE_TOKEN_SORT_AFTER"
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METADATA_SEMANTICS_AFTER"
    return [ordered]@{
        assembly_name = $assemblyName
        field_owners = $fieldOwners
        field_signatures = $fieldSignatures
        method_owners = $methodOwners
        method_signatures = $methodSignatures
        member_ref_signatures = $memberRefSignatures
        module_name = $moduleName
        pinvoke_names_by_token = $pinvokeNamesByToken
        pinvoke_method_tokens = $sortedPInvokeMethodTokens
        probe_method_token = [int64][uint32]$probe["method_token"]
        probe_type_token = [int64][uint32]$probe["type_token"]
    }
}

function Assert-MrieRawParameterOwnership {
    param(
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$MethodSignatures,
        [Collections.IDictionary]$PInvokeParameterFlagsByMethodToken
    )
    Assert-MrieRawActiveDeadline -Stage "PARAMETER_OWNERSHIP_BEFORE"
    $methods = @($TableData["tables"]["6"])
    $parameters = @($TableData["tables"]["8"])
    $constants = @($TableData["tables"]["11"])
    $fieldMarshals = @($TableData["tables"]["13"])
    if ($PInvokeParameterFlagsByMethodToken.Count -ne 5) { Throw-MrieRawVerifierFault -Code "PINVOKE_PARAMETER_FLAG_CONTRACT_COUNT_REFUSED" }
    if ($fieldMarshals.Count -ne 0) { Throw-MrieRawVerifierFault -Code "FIELD_MARSHAL_TABLE_MUST_BE_EMPTY" }
    foreach ($constant in $constants) {
        if ([int64]$constant["Parent"]["table"] -eq 8) { Throw-MrieRawVerifierFault -Code "PARAMETER_CONSTANT_ROW_REFUSED" }
    }
    $owners = [int[]]::new($parameters.Count)
    for ($methodIndex = 0; $methodIndex -lt $methods.Count; $methodIndex += 1) {
        Assert-MrieRawActiveDeadline -Stage "PARAMETER_OWNERSHIP_METHOD"
        $start = [int64]$methods[$methodIndex]["ParamList"]["rid"]
        $end = if ($methodIndex + 1 -lt $methods.Count) { [int64]$methods[$methodIndex + 1]["ParamList"]["rid"] - 1 } else { $parameters.Count }
        if ($start -lt 1 -or $start -gt ($parameters.Count + 1) -or $end -lt ($start - 1)) { Throw-MrieRawVerifierFault -Code "PARAMETER_OWNERSHIP_RANGE_REFUSED" }
        $token = Get-MrieRawMetadataToken -Table 6 -Rid ($methodIndex + 1)
        $signature = $MethodSignatures[[string]$token]
        if (($end - $start + 1) -ne [int64]$signature["parameter_count"]) { Throw-MrieRawVerifierFault -Code "PARAMETER_ROW_SIGNATURE_COUNT_MISMATCH" }
        $expectedFlags = [int64[]]::new([int][int64]$signature["parameter_count"])
        if ($PInvokeParameterFlagsByMethodToken.Contains([string]$token)) {
            $pinvokeFlags = @($PInvokeParameterFlagsByMethodToken[[string]$token])
            if ($pinvokeFlags.Count -ne $expectedFlags.Count) { Throw-MrieRawVerifierFault -Code "PINVOKE_PARAMETER_FLAG_COUNT_MISMATCH" }
            for ($flagIndex = 0; $flagIndex -lt $pinvokeFlags.Count; $flagIndex += 1) { $expectedFlags[$flagIndex] = [int64]$pinvokeFlags[$flagIndex] }
        }
        $methodIsStatic = (([int64]$methods[$methodIndex]["Flags"] -band 0x0010) -ne 0)
        if ($methodIsStatic -eq [bool]$signature["has_this"]) { Throw-MrieRawVerifierFault -Code "METHOD_HASTHIS_STATIC_MISMATCH" }
        $expectedSequence = 1
        for ($rid = $start; $rid -le $end; $rid += 1) {
            if ($owners[$rid - 1] -ne 0) { Throw-MrieRawVerifierFault -Code "PARAMETER_MULTI_OWNER_REFUSED" }
            $owners[$rid - 1] = $methodIndex + 1
            $row = $parameters[$rid - 1]
            $parameterFlags = [int64]$row["Flags"]
            if ([int64]$row["Sequence"] -ne $expectedSequence) { Throw-MrieRawVerifierFault -Code "PARAMETER_SEQUENCE_REFUSED" }
            if (($parameterFlags -band 0x0010) -ne 0) { Throw-MrieRawVerifierFault -Code "OPTIONAL_PARAMETER_REFUSED" }
            if (($parameterFlags -band 0x1000) -ne 0) { Throw-MrieRawVerifierFault -Code "PARAMETER_DEFAULT_REFUSED" }
            if (($parameterFlags -band 0x2000) -ne 0) { Throw-MrieRawVerifierFault -Code "PARAMETER_FIELD_MARSHAL_REFUSED" }
            if ($parameterFlags -ne $expectedFlags[$expectedSequence - 1]) { Throw-MrieRawVerifierFault -Code "PARAMETER_FLAGS_EXACT_CONTRACT_MISMATCH" }
            $name = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$row["Name"]) -Context "parameter.name"
            if ($name.Length -gt 128) { Throw-MrieRawVerifierFault -Code "PARAMETER_NAME_BOUND_REFUSED" }
            $expectedSequence += 1
        }
    }
    if ($owners -contains 0) { Throw-MrieRawVerifierFault -Code "UNOWNED_PARAMETER_ROW_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "PARAMETER_OWNERSHIP_AFTER"
}

function Get-MrieRawFieldStorageSize {
    param(
        [Collections.IDictionary]$Signature,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$StructureSizeByToken,
        [uint32]$ContainingTypeToken,
        [int64]$PointerSize
    )
    $element = [string]$Signature["element"]
    $primitiveSizes = @{
        BOOLEAN = 1; CHAR = 2; I1 = 1; U1 = 1; I2 = 2; U2 = 2;
        I4 = 4; U4 = 4; R4 = 4; I8 = 8; U8 = 8; R8 = 8
    }
    if ($primitiveSizes.ContainsKey($element)) { return [int64]$primitiveSizes[$element] }
    if ($element -ceq "I" -or $element -ceq "U") { return $PointerSize }
    if ($element -cne "VALUETYPE") {
        Throw-MrieRawVerifierFault -Code "NATIVE_STRUCTURE_FIELD_TYPE_REFUSED" -Detail $element
    }
    $table = [int]$Signature["table"]
    $rid = [int64]$Signature["rid"]
    if ($table -eq 1) {
        $name = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 1 -Rid $rid
        if ($name -ceq "System.IntPtr" -or $name -ceq "System.UIntPtr") { return $PointerSize }
        Throw-MrieRawVerifierFault -Code "EXTERNAL_NATIVE_STRUCTURE_VALUETYPE_REFUSED" -Detail $name
    }
    if ($table -ne 2) { Throw-MrieRawVerifierFault -Code "NATIVE_STRUCTURE_VALUETYPE_TOKEN_REFUSED" }
    $token = Get-MrieRawMetadataToken -Table 2 -Rid $rid
    if (-not (Test-MrieRawDictionaryMember -Dictionary $StructureSizeByToken -Name ([string]$token))) {
        Throw-MrieRawVerifierFault -Code "NESTED_STRUCTURE_SIZE_UNPROVED"
    }
    if ($token -ge $ContainingTypeToken) {
        Throw-MrieRawVerifierFault -Code "NESTED_STRUCTURE_TOPOLOGICAL_ORDER_REFUSED"
    }
    return [int64]$StructureSizeByToken[[string]$token]
}

function Assert-MrieRawConstantsAndStructures {
    param(
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$Contract,
        [int[]]$FieldOwners,
        [Collections.IDictionary]$FieldSignatures
    )
    Assert-MrieRawActiveDeadline -Stage "CONSTANTS_AND_STRUCTURES_BEFORE"
    $fields = @($TableData["tables"]["4"])
    $constants = @($TableData["tables"]["11"])
    $constantContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "required_constants" -Context "helper_contract")
    if ($constants.Count -ne $constantContracts.Count) { Throw-MrieRawVerifierFault -Code "CONSTANT_CONTRACT_COUNT_MISMATCH" }
    $constantShapes = @{
        0x02 = @("BOOLEAN", 1); 0x03 = @("CHAR", 2); 0x04 = @("I1", 1); 0x05 = @("U1", 1);
        0x06 = @("I2", 2); 0x07 = @("U2", 2); 0x08 = @("I4", 4); 0x09 = @("U4", 4);
        0x0A = @("I8", 8); 0x0B = @("U8", 8)
    }
    $constantFields = [Collections.Generic.HashSet[uint32]]::new()
    for ($index = 0; $index -lt $constants.Count; $index += 1) {
        Assert-MrieRawActiveDeadline -Stage "CONSTANT_VALIDATION"
        $row = $constants[$index]
        $expected = $constantContracts[$index]
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CONSTANT_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("element_type", "field_token", "name", "value_hex") -Context ("contract.required_constants[{0}]" -f $index)
        if (
            [int64]$row["Parent"]["table"] -ne 4 -or [int64]$row["Parent"]["rid"] -le 0 -or
            [int64]$row["Parent"]["rid"] -gt $fields.Count -or ([int64]$row["Type"] -band 0xFF00) -ne 0
        ) { Throw-MrieRawVerifierFault -Code "CONSTANT_PARENT_OR_PADDING_REFUSED" }
        $elementType = [int]([int64]$row["Type"] -band 0xFF)
        if (-not $constantShapes.ContainsKey($elementType)) { Throw-MrieRawVerifierFault -Code "CONSTANT_ELEMENT_TYPE_REFUSED" }
        $fieldRid = [int64]$row["Parent"]["rid"]
        $fieldToken = Get-MrieRawMetadataToken -Table 4 -Rid $fieldRid
        $field = $fields[[int]$fieldRid - 1]
        $fieldName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$field["Name"]) -Context "constant.field_name"
        $valueBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$row["Value"]) -Context "constant.value"
        $valueBytes = [byte[]]$valueBlob["bytes"]
        $valueHex = ([BitConverter]::ToString($valueBytes)).Replace("-", "")
        $shape = $constantShapes[$elementType]
        $fieldSignature = $FieldSignatures[[string]$fieldToken]
        if (
            $null -eq $fieldSignature -or [string]$fieldSignature["element"] -cne [string]$shape[0] -or
            $valueBytes.Length -ne [int]$shape[1] -or
            ($elementType -eq 0x02 -and $valueBytes[0] -notin @(0, 1)) -or
            [string]$expected["value_hex"] -cnotmatch '^(?:[0-9A-F]{2})+$' -or
            $fieldToken -ne [uint32]$expected["field_token"] -or $fieldName -cne [string]$expected["name"] -or
            $elementType -ne [int64]$expected["element_type"] -or $valueHex -cne [string]$expected["value_hex"] -or
            ([int64]$field["Flags"] -band 0x0050) -ne 0x0050
        ) { Throw-MrieRawVerifierFault -Code "CONSTANT_TYPE_LENGTH_OR_CONTRACT_MISMATCH" -Detail $fieldName }
        if (-not $constantFields.Add($fieldToken)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_FIELD_CONSTANT_REFUSED" }
    }
    for ($index = 0; $index -lt $fields.Count; $index += 1) {
        $token = Get-MrieRawMetadataToken -Table 4 -Rid ($index + 1)
        $isLiteral = (([int64]$fields[$index]["Flags"] -band 0x0040) -ne 0)
        if ($isLiteral -ne $constantFields.Contains($token)) { Throw-MrieRawVerifierFault -Code "LITERAL_FIELD_CONSTANT_BIJECTION_FAILED" }
    }

    $typeRows = @($TableData["tables"]["2"])
    $classLayouts = @($TableData["tables"]["15"])
    $fieldLayouts = @($TableData["tables"]["16"])
    $structureContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "required_structures" -Context "helper_contract")
    if ($structureContracts.Count -le 0 -or $structureContracts.Count -gt $script:MrieRawStructureMaximumCount) {
        Throw-MrieRawVerifierFault -Code "STRUCTURE_COUNT_BOUND_REFUSED"
    }
    [int64]$projectedOwnershipScans = [int64]$structureContracts.Count * [int64]$fields.Count
    if ($projectedOwnershipScans -gt $script:MrieRawStructureOwnershipScanMaximum) {
        Throw-MrieRawVerifierFault -Code "STRUCTURE_OWNERSHIP_SCAN_BOUND_REFUSED"
    }
    if ($classLayouts.Count -ne $structureContracts.Count) { Throw-MrieRawVerifierFault -Code "STRUCTURE_LAYOUT_COUNT_MISMATCH" }
    $layoutByType = @{}
    foreach ($layout in $classLayouts) {
        $typeRid = [int64]$layout["Parent"]["rid"]
        if (
            [int64]$layout["Parent"]["table"] -ne 2 -or $typeRid -le 1 -or $typeRid -gt $typeRows.Count -or
            $layoutByType.ContainsKey($typeRid)
        ) { Throw-MrieRawVerifierFault -Code "CLASS_LAYOUT_PARENT_REFUSED_OR_DUPLICATE" }
        $layoutByType[$typeRid] = $layout
    }
    $fieldOffsetByToken = @{}
    foreach ($layout in $fieldLayouts) {
        $fieldRid = [int64]$layout["Field"]["rid"]
        if ([int64]$layout["Field"]["table"] -ne 4 -or $fieldRid -le 0 -or $fieldRid -gt $fields.Count) {
            Throw-MrieRawVerifierFault -Code "FIELD_LAYOUT_FIELD_REQUIRED"
        }
        $fieldToken = Get-MrieRawMetadataToken -Table 4 -Rid $fieldRid
        if ($fieldOffsetByToken.ContainsKey($fieldToken)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_FIELD_LAYOUT_REFUSED" }
        $fieldOffsetByToken[$fieldToken] = [int64]$layout["Offset"]
    }

    $structureSizeByToken = [ordered]@{}
    $claimedStructureTypes = [Collections.Generic.HashSet[uint32]]::new()
    [int64]$aggregateStructureFields = 0
    foreach ($expected in $structureContracts) {
        if ($expected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "STRUCTURE_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $expected -Expected @("class_size", "field_offsets", "packing_size", "type_token") -Context "contract.required_structures"
        [int64]$boundedStructureFieldCount = @($expected["field_offsets"]).Count
        $aggregateStructureFields += $boundedStructureFieldCount
        if (
            $boundedStructureFieldCount -le 0 -or
            $boundedStructureFieldCount -gt $script:MrieRawStructureFieldMaximumPerType -or
            $aggregateStructureFields -gt $script:MrieRawStructureAggregateFieldMaximum
        ) { Throw-MrieRawVerifierFault -Code "STRUCTURE_FIELD_COUNT_BOUND_REFUSED" }
        $typeToken = [uint32]$expected["type_token"]
        $typeRid = $typeToken -band 0x00FFFFFF
        $classSize = [int64]$expected["class_size"]
        $packingSize = [int64]$expected["packing_size"]
        if (
            ($typeToken -shr 24) -ne 2 -or $typeRid -le 1 -or $typeRid -gt $typeRows.Count -or
            $classSize -le 0 -or $classSize -gt 65536 -or $packingSize -notin @(0, 1, 2, 4, 8, 16, 32, 64, 128) -or
            -not $claimedStructureTypes.Add($typeToken)
        ) { Throw-MrieRawVerifierFault -Code "STRUCTURE_CONTRACT_IDENTITY_SIZE_OR_PACK_REFUSED" }
        $structureSizeByToken.Add([string]$typeToken, $classSize)
    }
    if ($claimedStructureTypes.Count -ne $layoutByType.Count) { Throw-MrieRawVerifierFault -Code "STRUCTURE_TYPE_LAYOUT_BIJECTION_FAILED" }

    $pointerSize = $(if ([int64]$Contract["expected_optional_header_magic"] -eq 0x20B) { [int64]8 } else { [int64]4 })
    $claimedFieldOffsets = [Collections.Generic.HashSet[uint32]]::new()
    for ($index = 0; $index -lt $structureContracts.Count; $index += 1) {
        Assert-MrieRawActiveDeadline -Stage "STRUCTURE_VALIDATION"
        $expected = $structureContracts[$index]
        $typeToken = [uint32]$expected["type_token"]
        $typeRid = [int64]($typeToken -band 0x00FFFFFF)
        if (-not $layoutByType.ContainsKey($typeRid)) { Throw-MrieRawVerifierFault -Code "STRUCTURE_CLASS_LAYOUT_MISSING" }
        $layout = $layoutByType[$typeRid]
        $classSize = [int64]$expected["class_size"]
        if ([int64]$layout["PackingSize"] -ne [int64]$expected["packing_size"] -or [int64]$layout["ClassSize"] -ne $classSize) {
            Throw-MrieRawVerifierFault -Code "STRUCTURE_CLASS_LAYOUT_CONTRACT_MISMATCH"
        }
        $typeRow = $typeRows[[int]$typeRid - 1]
        if (([int64]$typeRow["Flags"] -band 0x18) -ne 0x10) { Throw-MrieRawVerifierFault -Code "STRUCTURE_EXPLICIT_LAYOUT_REQUIRED" }
        $extendsToken = Get-MrieRawTokenFromCodedValue -Value $typeRow["Extends"]
        if (
            ($extendsToken -shr 24) -ne 1 -or ($extendsToken -band 0x00FFFFFF) -eq 0 -or
            (Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 1 -Rid ([int64]($extendsToken -band 0x00FFFFFF))) -cne "System.ValueType"
        ) { Throw-MrieRawVerifierFault -Code "STRUCTURE_MUST_EXTEND_SYSTEM_VALUETYPE" }

        $ownedInstanceFields = [Collections.Generic.HashSet[uint32]]::new()
        for ($fieldIndex = 0; $fieldIndex -lt $fields.Count; $fieldIndex += 1) {
            Assert-MrieRawActiveDeadline -Stage "STRUCTURE_FIELD_OWNERSHIP_SCAN"
            if ($FieldOwners[$fieldIndex] -eq $typeRid -and ([int64]$fields[$fieldIndex]["Flags"] -band 0x0010) -eq 0) {
                $null = $ownedInstanceFields.Add((Get-MrieRawMetadataToken -Table 4 -Rid ($fieldIndex + 1)))
            }
        }
        $expectedFields = @($expected["field_offsets"])
        if ($expectedFields.Count -ne $ownedInstanceFields.Count) { Throw-MrieRawVerifierFault -Code "STRUCTURE_INSTANCE_FIELD_COUNT_MISMATCH" }
        [int64]$projectedFieldOverlapComparisons = ([int64]$expectedFields.Count * ([int64]$expectedFields.Count - 1L)) / 2L
        if ($projectedFieldOverlapComparisons -gt $script:MrieRawStructureOverlapComparisonMaximumPerType) {
            Throw-MrieRawVerifierFault -Code "STRUCTURE_FIELD_OVERLAP_COMPARISON_BOUND_REFUSED"
        }
        $ranges = [Collections.Generic.List[object]]::new()
        $perStructureFields = [Collections.Generic.HashSet[uint32]]::new()
        foreach ($fieldExpected in $expectedFields) {
            if ($fieldExpected -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "STRUCTURE_FIELD_CONTRACT_OBJECT_REQUIRED" }
            Assert-MrieRawExactMembers -Dictionary $fieldExpected -Expected @("field_token", "offset") -Context "contract.structure.field_offsets"
            $fieldToken = [uint32]$fieldExpected["field_token"]
            $fieldRid = [int64]($fieldToken -band 0x00FFFFFF)
            $offset = [int64]$fieldExpected["offset"]
            if (
                ($fieldToken -shr 24) -ne 4 -or $fieldRid -le 0 -or $fieldRid -gt $fields.Count -or
                -not $ownedInstanceFields.Contains($fieldToken) -or -not $perStructureFields.Add($fieldToken) -or
                -not $fieldOffsetByToken.ContainsKey($fieldToken) -or $fieldOffsetByToken[$fieldToken] -ne $offset -or
                -not $claimedFieldOffsets.Add($fieldToken)
            ) { Throw-MrieRawVerifierFault -Code "STRUCTURE_FIELD_OFFSET_OWNERSHIP_OR_DUPLICATE_REFUSED" }
            $fieldSignature = [Collections.IDictionary]($FieldSignatures[[string]$fieldToken])
            $storageSize = Get-MrieRawFieldStorageSize -Signature $fieldSignature -TableData $TableData -Heaps $Heaps -StructureSizeByToken $structureSizeByToken -ContainingTypeToken $typeToken -PointerSize $pointerSize
            if ($offset -lt 0 -or $storageSize -le 0 -or $offset -gt $classSize -or $storageSize -gt ($classSize - $offset)) {
                Throw-MrieRawVerifierFault -Code "STRUCTURE_FIELD_RANGE_OUTSIDE_CLASS_SIZE"
            }
            $end = $offset + $storageSize
            foreach ($range in $ranges) {
                Assert-MrieRawActiveDeadline -Stage "STRUCTURE_FIELD_OVERLAP_SCAN"
                if ($offset -lt [int64]$range["end"] -and [int64]$range["offset"] -lt $end) {
                    Throw-MrieRawVerifierFault -Code "OVERLAPPING_STRUCTURE_FIELD_RANGES"
                }
            }
            $ranges.Add([ordered]@{ end = $end; offset = $offset; token = [int64]$fieldToken })
        }
        if ($perStructureFields.Count -ne $ownedInstanceFields.Count) { Throw-MrieRawVerifierFault -Code "STRUCTURE_INSTANCE_FIELD_BIJECTION_FAILED" }
    }
    if ($claimedFieldOffsets.Count -ne $fieldOffsetByToken.Count) { Throw-MrieRawVerifierFault -Code "UNCLAIMED_FIELD_LAYOUT_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "CONSTANTS_AND_STRUCTURES_AFTER"
}

function Add-MrieRawOpcodeDefinition {
    param([hashtable]$Map, [int]$Code, [string]$Name, [string]$Operand)
    $key = "{0:X4}" -f $Code
    if ($Map.ContainsKey($key)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_INTERNAL_OPCODE_DEFINITION" -Detail $key }
    $Map[$key] = [ordered]@{ code = $Code; name = $Name; operand = $Operand }
}

function Get-MrieRawOpcodeMap {
    $map = @{}
    $definitions = @(
        @(0x00,"nop","None"),@(0x01,"break","None"),@(0x02,"ldarg.0","None"),@(0x03,"ldarg.1","None"),@(0x04,"ldarg.2","None"),@(0x05,"ldarg.3","None"),
        @(0x06,"ldloc.0","None"),@(0x07,"ldloc.1","None"),@(0x08,"ldloc.2","None"),@(0x09,"ldloc.3","None"),@(0x0A,"stloc.0","None"),@(0x0B,"stloc.1","None"),@(0x0C,"stloc.2","None"),@(0x0D,"stloc.3","None"),
        @(0x0E,"ldarg.s","ShortVar"),@(0x0F,"ldarga.s","ShortVar"),@(0x10,"starg.s","ShortVar"),@(0x11,"ldloc.s","ShortVar"),@(0x12,"ldloca.s","ShortVar"),@(0x13,"stloc.s","ShortVar"),
        @(0x14,"ldnull","None"),@(0x15,"ldc.i4.m1","None"),@(0x16,"ldc.i4.0","None"),@(0x17,"ldc.i4.1","None"),@(0x18,"ldc.i4.2","None"),@(0x19,"ldc.i4.3","None"),@(0x1A,"ldc.i4.4","None"),@(0x1B,"ldc.i4.5","None"),@(0x1C,"ldc.i4.6","None"),@(0x1D,"ldc.i4.7","None"),@(0x1E,"ldc.i4.8","None"),
        @(0x1F,"ldc.i4.s","ShortI"),@(0x20,"ldc.i4","InlineI"),@(0x21,"ldc.i8","InlineI8"),@(0x22,"ldc.r4","ShortR"),@(0x23,"ldc.r8","InlineR"),@(0x25,"dup","None"),@(0x26,"pop","None"),@(0x27,"jmp","Method"),@(0x28,"call","Method"),@(0x29,"calli","Sig"),@(0x2A,"ret","None"),
        @(0x2B,"br.s","ShortBranch"),@(0x2C,"brfalse.s","ShortBranch"),@(0x2D,"brtrue.s","ShortBranch"),@(0x2E,"beq.s","ShortBranch"),@(0x2F,"bge.s","ShortBranch"),@(0x30,"bgt.s","ShortBranch"),@(0x31,"ble.s","ShortBranch"),@(0x32,"blt.s","ShortBranch"),@(0x33,"bne.un.s","ShortBranch"),@(0x34,"bge.un.s","ShortBranch"),@(0x35,"bgt.un.s","ShortBranch"),@(0x36,"ble.un.s","ShortBranch"),@(0x37,"blt.un.s","ShortBranch"),
        @(0x38,"br","Branch"),@(0x39,"brfalse","Branch"),@(0x3A,"brtrue","Branch"),@(0x3B,"beq","Branch"),@(0x3C,"bge","Branch"),@(0x3D,"bgt","Branch"),@(0x3E,"ble","Branch"),@(0x3F,"blt","Branch"),@(0x40,"bne.un","Branch"),@(0x41,"bge.un","Branch"),@(0x42,"bgt.un","Branch"),@(0x43,"ble.un","Branch"),@(0x44,"blt.un","Branch"),@(0x45,"switch","Switch"),
        @(0x46,"ldind.i1","None"),@(0x47,"ldind.u1","None"),@(0x48,"ldind.i2","None"),@(0x49,"ldind.u2","None"),@(0x4A,"ldind.i4","None"),@(0x4B,"ldind.u4","None"),@(0x4C,"ldind.i8","None"),@(0x4D,"ldind.i","None"),@(0x4E,"ldind.r4","None"),@(0x4F,"ldind.r8","None"),@(0x50,"ldind.ref","None"),
        @(0x51,"stind.ref","None"),@(0x52,"stind.i1","None"),@(0x53,"stind.i2","None"),@(0x54,"stind.i4","None"),@(0x55,"stind.i8","None"),@(0x56,"stind.r4","None"),@(0x57,"stind.r8","None"),
        @(0x58,"add","None"),@(0x59,"sub","None"),@(0x5A,"mul","None"),@(0x5B,"div","None"),@(0x5C,"div.un","None"),@(0x5D,"rem","None"),@(0x5E,"rem.un","None"),@(0x5F,"and","None"),@(0x60,"or","None"),@(0x61,"xor","None"),@(0x62,"shl","None"),@(0x63,"shr","None"),@(0x64,"shr.un","None"),@(0x65,"neg","None"),@(0x66,"not","None"),
        @(0x67,"conv.i1","None"),@(0x68,"conv.i2","None"),@(0x69,"conv.i4","None"),@(0x6A,"conv.i8","None"),@(0x6B,"conv.r4","None"),@(0x6C,"conv.r8","None"),@(0x6D,"conv.u4","None"),@(0x6E,"conv.u8","None"),
        @(0x6F,"callvirt","Method"),@(0x70,"cpobj","Type"),@(0x71,"ldobj","Type"),@(0x72,"ldstr","String"),@(0x73,"newobj","Method"),@(0x74,"castclass","Type"),@(0x75,"isinst","Type"),@(0x76,"conv.r.un","None"),@(0x79,"unbox","Type"),@(0x7A,"throw","None"),
        @(0x7B,"ldfld","Field"),@(0x7C,"ldflda","Field"),@(0x7D,"stfld","Field"),@(0x7E,"ldsfld","Field"),@(0x7F,"ldsflda","Field"),@(0x80,"stsfld","Field"),@(0x81,"stobj","Type"),
        @(0x82,"conv.ovf.i1.un","None"),@(0x83,"conv.ovf.i2.un","None"),@(0x84,"conv.ovf.i4.un","None"),@(0x85,"conv.ovf.i8.un","None"),@(0x86,"conv.ovf.u1.un","None"),@(0x87,"conv.ovf.u2.un","None"),@(0x88,"conv.ovf.u4.un","None"),@(0x89,"conv.ovf.u8.un","None"),@(0x8A,"conv.ovf.i.un","None"),@(0x8B,"conv.ovf.u.un","None"),
        @(0x8C,"box","Type"),@(0x8D,"newarr","Type"),@(0x8E,"ldlen","None"),@(0x8F,"ldelema","Type"),@(0x90,"ldelem.i1","None"),@(0x91,"ldelem.u1","None"),@(0x92,"ldelem.i2","None"),@(0x93,"ldelem.u2","None"),@(0x94,"ldelem.i4","None"),@(0x95,"ldelem.u4","None"),@(0x96,"ldelem.i8","None"),@(0x97,"ldelem.i","None"),@(0x98,"ldelem.r4","None"),@(0x99,"ldelem.r8","None"),@(0x9A,"ldelem.ref","None"),
        @(0x9B,"stelem.i","None"),@(0x9C,"stelem.i1","None"),@(0x9D,"stelem.i2","None"),@(0x9E,"stelem.i4","None"),@(0x9F,"stelem.i8","None"),@(0xA0,"stelem.r4","None"),@(0xA1,"stelem.r8","None"),@(0xA2,"stelem.ref","None"),@(0xA3,"ldelem","Type"),@(0xA4,"stelem","Type"),@(0xA5,"unbox.any","Type"),
        @(0xB3,"conv.ovf.i1","None"),@(0xB4,"conv.ovf.u1","None"),@(0xB5,"conv.ovf.i2","None"),@(0xB6,"conv.ovf.u2","None"),@(0xB7,"conv.ovf.i4","None"),@(0xB8,"conv.ovf.u4","None"),@(0xB9,"conv.ovf.i8","None"),@(0xBA,"conv.ovf.u8","None"),
        @(0xC2,"refanyval","Type"),@(0xC3,"ckfinite","None"),@(0xC6,"mkrefany","Type"),@(0xD0,"ldtoken","Tok"),@(0xD1,"conv.u2","None"),@(0xD2,"conv.u1","None"),@(0xD3,"conv.i","None"),@(0xD4,"conv.ovf.i","None"),@(0xD5,"conv.ovf.u","None"),@(0xD6,"add.ovf","None"),@(0xD7,"add.ovf.un","None"),@(0xD8,"mul.ovf","None"),@(0xD9,"mul.ovf.un","None"),@(0xDA,"sub.ovf","None"),@(0xDB,"sub.ovf.un","None"),@(0xDC,"endfinally","None"),@(0xDD,"leave","Branch"),@(0xDE,"leave.s","ShortBranch"),@(0xDF,"stind.i","None"),@(0xE0,"conv.u","None"),
        @(0xFE00,"arglist","None"),@(0xFE01,"ceq","None"),@(0xFE02,"cgt","None"),@(0xFE03,"cgt.un","None"),@(0xFE04,"clt","None"),@(0xFE05,"clt.un","None"),@(0xFE06,"ldftn","Method"),@(0xFE07,"ldvirtftn","Method"),@(0xFE09,"ldarg","Var"),@(0xFE0A,"ldarga","Var"),@(0xFE0B,"starg","Var"),@(0xFE0C,"ldloc","Var"),@(0xFE0D,"ldloca","Var"),@(0xFE0E,"stloc","Var"),@(0xFE0F,"localloc","None"),@(0xFE11,"endfilter","None"),@(0xFE12,"unaligned.","ShortI"),@(0xFE13,"volatile.","None"),@(0xFE14,"tail.","None"),@(0xFE15,"initobj","Type"),@(0xFE16,"constrained.","Type"),@(0xFE17,"cpblk","None"),@(0xFE18,"initblk","None"),@(0xFE1A,"rethrow","None"),@(0xFE1C,"sizeof","Type"),@(0xFE1D,"refanytype","None"),@(0xFE1E,"readonly.","None")
    )
    foreach ($definition in $definitions) { Add-MrieRawOpcodeDefinition -Map $map -Code $definition[0] -Name $definition[1] -Operand $definition[2] }
    return $map
}

function Get-MrieRawSignedInt32 {
    param([byte[]]$Bytes, [int64]$Offset, [string]$Context)
    [uint32]$unsigned = Get-MrieRawUInt32 -Bytes $Bytes -Offset $Offset -Context $Context
    if ($unsigned -ge 0x80000000) { return [int64]$unsigned - 0x100000000 }
    return [int64]$unsigned
}

function Get-MrieRawSignedByte {
    param([byte]$Value)
    if ($Value -ge 128) { return [int64]$Value - 256 }
    return [int64]$Value
}

function Assert-MrieRawIlToken {
    param(
        [uint32]$Token,
        [string]$OperandKind,
        [Collections.IDictionary]$TableData,
        [string]$Context
    )
    $table = [int]($Token -shr 24)
    $rid = [int64]($Token -band 0x00FFFFFF)
    if ($rid -le 0 -or $table -lt 0 -or $table -gt 44 -or $rid -gt [int64]$TableData["row_counts"][[string]$table]) {
        Throw-MrieRawVerifierFault -Code "IL_TOKEN_OUT_OF_RANGE" -Detail $Context
    }
    $allowedTables = switch -CaseSensitive ($OperandKind) {
        "Method" { @(6, 10) }
        "Field" { @(4) }
        "Type" { @(1, 2) }
        "Tok" { @(1, 2, 4, 6, 10) }
        "Sig" { @(17) }
        default { @() }
    }
    if ($table -notin $allowedTables) { Throw-MrieRawVerifierFault -Code "IL_TOKEN_KIND_MISMATCH" -Detail $Context }
}

function Read-MrieRawIlInstructions {
    param(
        [byte[]]$CodeBytes,
        [uint32]$CallerToken,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$Contract,
        [Collections.Generic.List[object]]$CallEdges,
        [int64]$MonotonicDeadlineTicks,
        [int64]$MaximumCallEdges,
        [int64]$MaximumInstructions,
        [int64]$MaximumBranchTargets
    )
    if ($MaximumCallEdges -lt 0 -or $MaximumCallEdges -gt 65536) { Throw-MrieRawVerifierFault -Code "IL_CALL_EDGE_BOUND_REFUSED" }
    if ($MaximumInstructions -lt 1 -or $MaximumInstructions -gt $script:MrieRawIlInstructionMaximumPerMethod) { Throw-MrieRawVerifierFault -Code "IL_INSTRUCTION_BUDGET_REFUSED" }
    if ($MaximumBranchTargets -lt 0 -or $MaximumBranchTargets -gt $script:MrieRawIlBranchTargetMaximumPerMethod) { Throw-MrieRawVerifierFault -Code "IL_BRANCH_TARGET_BUDGET_REFUSED" }
    $opcodeMap = Get-MrieRawOpcodeMap
    $allowedNames = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "allowed_il_opcodes" -Context "helper_contract")) {
        if ([string]$name -notmatch '^[a-z0-9.]+$' -or -not $allowedNames.Add([string]$name)) { Throw-MrieRawVerifierFault -Code "IL_OPCODE_ALLOWLIST_INVALID_OR_DUPLICATE" }
    }
    $structurallyProhibited = @(
        "break", "jmp", "calli", "ldftn", "ldvirtftn", "localloc", "cpblk", "initblk", "mkrefany", "refanyval", "refanytype", "arglist",
        "unaligned.", "volatile.", "tail.", "constrained.", "readonly.", "cpobj", "ldobj", "stobj", "ldtoken", "ldflda", "ldsfld", "ldsflda", "stsfld",
        "ldind.i1", "ldind.u1", "ldind.i2", "ldind.u2", "ldind.i4", "ldind.u4", "ldind.i8", "ldind.i", "ldind.r4", "ldind.r8", "ldind.ref",
        "stind.ref", "stind.i1", "stind.i2", "stind.i4", "stind.i8", "stind.r4", "stind.r8", "stind.i"
    )
    $instructions = [Collections.Generic.List[object]]::new([int][Math]::Min($CodeBytes.Length, $MaximumInstructions))
    [int64]$aggregateBranchTargets = 0
    $offset = 0
    while ($offset -lt $CodeBytes.Length) {
        if ($instructions.Count -ge $MaximumInstructions) { Throw-MrieRawVerifierFault -Code "IL_INSTRUCTION_COUNT_BOUND_REFUSED" }
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "IL_DECODE"
        $start = $offset
        $first = $CodeBytes[$offset]
        $offset += 1
        $code = [int]$first
        if ($first -eq 0xFE) {
            if ($offset -ge $CodeBytes.Length) { Throw-MrieRawVerifierFault -Code "IL_TWO_BYTE_OPCODE_TRUNCATED" }
            $code = 0xFE00 + [int]$CodeBytes[$offset]
            $offset += 1
        }
        $key = "{0:X4}" -f $code
        if (-not $opcodeMap.ContainsKey($key)) { Throw-MrieRawVerifierFault -Code "IL_UNKNOWN_OR_RESERVED_OPCODE" -Detail $key }
        $definition = $opcodeMap[$key]
        $name = [string]$definition["name"]
        if ($name -in $structurallyProhibited -or -not $allowedNames.Contains($name)) { Throw-MrieRawVerifierFault -Code "IL_OPCODE_REFUSED" -Detail $name }
        $operandKind = [string]$definition["operand"]
        $operand = $null
        $branches = [Collections.Generic.List[object]]::new()
        switch -CaseSensitive ($operandKind) {
            "None" { }
            "ShortI" { Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 1 -Context "il.short_i"; $operand = Get-MrieRawSignedByte -Value $CodeBytes[$offset]; $offset += 1 }
            "InlineI" { $operand = Get-MrieRawSignedInt32 -Bytes $CodeBytes -Offset $offset -Context "il.inline_i"; $offset += 4 }
            "InlineI8" { Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 8 -Context "il.inline_i8"; $operand = [string]("{0:X16}" -f (Get-MrieRawUInt64 -Bytes $CodeBytes -Offset $offset -Context "il.inline_i8")); $offset += 8 }
            "ShortR" { Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 4 -Context "il.short_r"; $operand = [string]("{0:X8}" -f (Get-MrieRawUInt32 -Bytes $CodeBytes -Offset $offset -Context "il.short_r")); $offset += 4 }
            "InlineR" { Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 8 -Context "il.inline_r"; $operand = [string]("{0:X16}" -f (Get-MrieRawUInt64 -Bytes $CodeBytes -Offset $offset -Context "il.inline_r")); $offset += 8 }
            "ShortVar" { Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 1 -Context "il.short_var"; $operand = [int64]$CodeBytes[$offset]; $offset += 1 }
            "Var" { $operand = [int64](Get-MrieRawUInt16 -Bytes $CodeBytes -Offset $offset -Context "il.var"); $offset += 2 }
            "ShortBranch" {
                if ($aggregateBranchTargets -ge $MaximumBranchTargets) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED" }
                Assert-MrieRawByteRange -Bytes $CodeBytes -Offset $offset -Count 1 -Context "il.short_branch"
                $delta = Get-MrieRawSignedByte -Value $CodeBytes[$offset]
                $offset += 1
                $branches.Add([int64]($offset + $delta))
                $aggregateBranchTargets += 1
                $operand = $delta
            }
            "Branch" {
                if ($aggregateBranchTargets -ge $MaximumBranchTargets) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED" }
                $delta = Get-MrieRawSignedInt32 -Bytes $CodeBytes -Offset $offset -Context "il.branch"
                $offset += 4
                $branches.Add([int64]($offset + $delta))
                $aggregateBranchTargets += 1
                $operand = $delta
            }
            "Switch" {
                $count = [uint32](Get-MrieRawUInt32 -Bytes $CodeBytes -Offset $offset -Context "il.switch_count")
                $offset += 4
                if ($count -gt 1024 -or ([uint64]$count * 4) -gt ($CodeBytes.Length - $offset)) { Throw-MrieRawVerifierFault -Code "IL_SWITCH_BOUND_OR_TRUNCATION" }
                if ([int64]$count -gt ($MaximumBranchTargets - $aggregateBranchTargets)) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED" }
                $baseOffset = $offset + (4 * [int64]$count)
                for ($switchIndex = 0; $switchIndex -lt $count; $switchIndex += 1) {
                    $delta = Get-MrieRawSignedInt32 -Bytes $CodeBytes -Offset ($offset + (4 * $switchIndex)) -Context "il.switch_delta"
                    $branches.Add([int64]($baseOffset + $delta))
                }
                $aggregateBranchTargets += $count
                $offset = [int]$baseOffset
                $operand = [int64]$count
            }
            "String" {
                $token = [uint32](Get-MrieRawUInt32 -Bytes $CodeBytes -Offset $offset -Context "il.user_string")
                $offset += 4
                $null = Get-MrieRawUserString -Heaps $Heaps -Token $token -Context $name
                $operand = [int64]$token
            }
            { $_ -in @("Method", "Field", "Type", "Tok", "Sig") } {
                $token = [uint32](Get-MrieRawUInt32 -Bytes $CodeBytes -Offset $offset -Context ("il.token." + $operandKind))
                $offset += 4
                Assert-MrieRawIlToken -Token $token -OperandKind $operandKind -TableData $TableData -Context $name
                $operand = [int64]$token
                if ($name -ceq "call" -or $name -ceq "callvirt" -or $name -ceq "newobj") {
                    if ($name -ceq "newobj") {
                        $tokenTable = [int]($token -shr 24)
                        $tokenRid = [int64]($token -band 0x00FFFFFF)
                        $memberRows = @($TableData["tables"]["10"])
                        if ($tokenTable -ne 10 -or $tokenRid -le 0 -or $tokenRid -gt $memberRows.Count) {
                            Throw-MrieRawVerifierFault -Code "NEWOBJ_MUST_TARGET_EXTERNAL_MEMBERREF_CONSTRUCTOR"
                        }
                        $constructorName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$memberRows[[int]$tokenRid - 1]["Name"]) -Context "il.newobj.constructor"
                        if ($constructorName -cne ".ctor") { Throw-MrieRawVerifierFault -Code "NEWOBJ_NONCONSTRUCTOR_REFUSED" }
                    }
                    if ($CallEdges.Count -ge $MaximumCallEdges) { Throw-MrieRawVerifierFault -Code "CALL_EDGE_BOUND_EXCEEDED_BEFORE_ENQUEUE" }
                    $CallEdges.Add([ordered]@{ callee = [int64]$token; caller = [int64]$CallerToken; opcode = $name })
                }
            }
            default { Throw-MrieRawVerifierFault -Code "IL_INTERNAL_OPERAND_KIND_UNSUPPORTED" -Detail $operandKind }
        }
        if ($offset -le $start -or $offset -gt $CodeBytes.Length) { Throw-MrieRawVerifierFault -Code "IL_INSTRUCTION_RANGE_REFUSED" }
        if ($aggregateBranchTargets -gt $MaximumBranchTargets) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED" }
        if ($instructions.Count -ge $MaximumInstructions) { Throw-MrieRawVerifierFault -Code "IL_INSTRUCTION_COUNT_BOUND_REFUSED" }
        $instructions.Add([ordered]@{
            branch_targets = Get-MrieRawCollectionArray -Collection $branches -Stage "IL_BRANCH_TARGET_INVENTORY"
            length = [int64]($offset - $start)
            name = $name
            offset = [int64]$start
            operand = $operand
        })
    }
    $boundaries = [Collections.Generic.HashSet[int64]]::new()
    foreach ($instruction in $instructions) { $null = $boundaries.Add([int64]$instruction["offset"]) }
    foreach ($instruction in $instructions) {
        foreach ($target in @($instruction["branch_targets"])) {
            if ($target -lt 0 -or $target -ge $CodeBytes.Length -or -not $boundaries.Contains([int64]$target)) { Throw-MrieRawVerifierFault -Code "IL_BRANCH_TARGET_NOT_INSTRUCTION_BOUNDARY" }
            if ([int64]$target -le [int64]$instruction["offset"]) { Throw-MrieRawVerifierFault -Code "IL_BACKWARD_OR_SELF_BRANCH_REFUSED" }
        }
    }
    $instructionArray = Get-MrieRawCollectionArray -Collection $instructions -Stage "IL_INSTRUCTION_INVENTORY"
    return [ordered]@{
        boundaries = $boundaries
        branch_target_count = [int64]$aggregateBranchTargets
        instructions = $instructionArray
    }
}

function Test-MrieRawIntervalsCompatible {
    param([int64]$StartA, [int64]$EndA, [int64]$StartB, [int64]$EndB)
    if ($EndA -le $StartB -or $EndB -le $StartA) { return $true }
    if (($StartA -le $StartB -and $EndB -le $EndA) -or ($StartB -le $StartA -and $EndA -le $EndB)) { return $true }
    return $false
}

function Assert-MrieRawCatchType {
    param(
        [uint32]$Token,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps
    )
    Assert-MrieRawActiveDeadline -Stage "CATCH_TYPE_PROOF_BEFORE"
    $exceptionRoots = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in @("System.Exception", "System.InvalidOperationException", "System.OverflowException")) { $null = $exceptionRoots.Add($name) }
    $visited = [Collections.Generic.HashSet[uint32]]::new()
    $current = $Token
    for ($depth = 0; $depth -le 32; $depth += 1) {
        Assert-MrieRawActiveDeadline -Stage "CATCH_TYPE_PROOF_CHAIN"
        if (-not $visited.Add($current)) { Throw-MrieRawVerifierFault -Code "CATCH_TYPE_INHERITANCE_CYCLE_REFUSED" }
        $table = [int]($current -shr 24)
        $rid = [int64]($current -band 0x00FFFFFF)
        if ($table -eq 1) {
            $name = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table 1 -Rid $rid
            if (-not $exceptionRoots.Contains($name)) { Throw-MrieRawVerifierFault -Code "CATCH_TYPE_NOT_PROVED_EXCEPTION_SUBCLASS" -Detail $name }
            Assert-MrieRawActiveDeadline -Stage "CATCH_TYPE_PROOF_AFTER"
            return
        }
        if ($table -ne 2) { Throw-MrieRawVerifierFault -Code "CATCH_TYPE_TOKEN_KIND_REFUSED" }
        $rows = @($TableData["tables"]["2"])
        if ($rid -le 0 -or $rid -gt $rows.Count) { Throw-MrieRawVerifierFault -Code "CATCH_TYPE_RID_REFUSED" }
        $extends = Get-MrieRawTokenFromCodedValue -Value $rows[[int]$rid - 1]["Extends"]
        if ($extends -eq 0) { Throw-MrieRawVerifierFault -Code "CATCH_TYPE_WITHOUT_EXCEPTION_BASE_REFUSED" }
        $current = $extends
    }
    Throw-MrieRawVerifierFault -Code "CATCH_TYPE_INHERITANCE_DEPTH_REFUSED"
}

function Read-MrieRawExceptionSections {
    param(
        [byte[]]$ImageBytes,
        [int64]$SectionOffset,
        [int64]$CodeOffset,
        [int64]$CodeSize,
        [Collections.Generic.HashSet[int64]]$Boundaries,
        [int64]$MaximumClauses,
        [int64]$MonotonicDeadlineTicks,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps
    )
    $clauses = [Collections.Generic.List[object]]::new([int][Math]::Min(256, $MaximumClauses))
    $cursor = $SectionOffset
    $moreSections = $true
    $sectionCount = 0
    while ($moreSections) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "EXCEPTION_SECTIONS"
        if (($cursor % 4) -ne 0) { Throw-MrieRawVerifierFault -Code "EXCEPTION_SECTION_ALIGNMENT_REFUSED" }
        Assert-MrieRawByteRange -Bytes $ImageBytes -Offset $cursor -Count 4 -Context "exception_section_header"
        $kindByte = $ImageBytes[[int]$cursor]
        $moreSections = (($kindByte -band 0x80) -ne 0)
        $isFat = (($kindByte -band 0x40) -ne 0)
        if (($kindByte -band 0x3F) -ne 0x01) { Throw-MrieRawVerifierFault -Code "UNKNOWN_METHOD_DATA_SECTION_KIND" }
        if ($isFat) {
            $dataSize = [int64]$ImageBytes[[int]($cursor + 1)] -bor ([int64]$ImageBytes[[int]($cursor + 2)] -shl 8) -bor ([int64]$ImageBytes[[int]($cursor + 3)] -shl 16)
            if ($dataSize -lt 4 -or (($dataSize - 4) % 24) -ne 0) { Throw-MrieRawVerifierFault -Code "FAT_EXCEPTION_SECTION_SIZE_REFUSED" }
            $clauseCount = ($dataSize - 4) / 24
        }
        else {
            $dataSize = [int64]$ImageBytes[[int]($cursor + 1)]
            if ($ImageBytes[[int]($cursor + 2)] -ne 0 -or $ImageBytes[[int]($cursor + 3)] -ne 0 -or $dataSize -lt 4 -or (($dataSize - 4) % 12) -ne 0) {
                Throw-MrieRawVerifierFault -Code "SMALL_EXCEPTION_SECTION_SIZE_OR_RESERVED_REFUSED"
            }
            $clauseCount = ($dataSize - 4) / 12
        }
        if (
            $clauseCount -le 0 -or
            ($clauses.Count + $clauseCount) -gt $MaximumClauses -or
            ($clauses.Count + $clauseCount) -gt $script:MrieRawExceptionClauseMaximumPerMethod
        ) { Throw-MrieRawVerifierFault -Code "EXCEPTION_CLAUSE_BOUND_REFUSED" }
        Assert-MrieRawByteRange -Bytes $ImageBytes -Offset $cursor -Count $dataSize -Context "exception_section"
        for ($index = 0; $index -lt $clauseCount; $index += 1) {
            if ($isFat) {
                $base = $cursor + 4 + (24 * $index)
                $flags = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset $base -Context "eh.flags")
                $tryOffset = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 4) -Context "eh.try_offset")
                $tryLength = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 8) -Context "eh.try_length")
                $handlerOffset = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 12) -Context "eh.handler_offset")
                $handlerLength = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 16) -Context "eh.handler_length")
                $classOrFilter = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 20) -Context "eh.class_or_filter")
            }
            else {
                $base = $cursor + 4 + (12 * $index)
                $flags = [uint32](Get-MrieRawUInt16 -Bytes $ImageBytes -Offset $base -Context "eh.flags")
                $tryOffset = [uint32](Get-MrieRawUInt16 -Bytes $ImageBytes -Offset ($base + 2) -Context "eh.try_offset")
                $tryLength = [uint32]$ImageBytes[[int]($base + 4)]
                $handlerOffset = [uint32](Get-MrieRawUInt16 -Bytes $ImageBytes -Offset ($base + 5) -Context "eh.handler_offset")
                $handlerLength = [uint32]$ImageBytes[[int]($base + 7)]
                $classOrFilter = [uint32](Get-MrieRawUInt32 -Bytes $ImageBytes -Offset ($base + 8) -Context "eh.class_or_filter")
            }
            if ($flags -notin @(0, 1, 2, 4) -or $tryLength -eq 0 -or $handlerLength -eq 0 -or ([uint64]$tryOffset + $tryLength) -gt $CodeSize -or ([uint64]$handlerOffset + $handlerLength) -gt $CodeSize) {
                Throw-MrieRawVerifierFault -Code "EXCEPTION_CLAUSE_RANGE_OR_FLAGS_REFUSED"
            }
            foreach ($boundary in @([int64]$tryOffset, [int64]$handlerOffset)) {
                if (-not $Boundaries.Contains($boundary)) { Throw-MrieRawVerifierFault -Code "EXCEPTION_START_NOT_INSTRUCTION_BOUNDARY" }
            }
            foreach ($boundary in @([int64]$tryOffset + $tryLength, [int64]$handlerOffset + $handlerLength)) {
                if ($boundary -ne $CodeSize -and -not $Boundaries.Contains($boundary)) { Throw-MrieRawVerifierFault -Code "EXCEPTION_END_NOT_INSTRUCTION_BOUNDARY" }
            }
            if ($flags -eq 0) {
                $table = [int]($classOrFilter -shr 24)
                $rid = [int64]($classOrFilter -band 0x00FFFFFF)
                if ($table -ne 1 -and $table -ne 2 -or $rid -eq 0) { Throw-MrieRawVerifierFault -Code "EXCEPTION_CATCH_TYPE_TOKEN_REFUSED" }
                Assert-MrieRawCatchType -Token $classOrFilter -TableData $TableData -Heaps $Heaps
            }
            elseif ($flags -eq 1) {
                if ($classOrFilter -ge $CodeSize -or -not $Boundaries.Contains([int64]$classOrFilter)) { Throw-MrieRawVerifierFault -Code "EXCEPTION_FILTER_OFFSET_REFUSED" }
            }
            elseif ($classOrFilter -ne 0) { Throw-MrieRawVerifierFault -Code "EXCEPTION_FINALLY_OR_FAULT_DATA_NONZERO" }
            $tryEnd = [uint64]$tryOffset + $tryLength
            $handlerEnd = [uint64]$handlerOffset + $handlerLength
            if ([uint64]$tryOffset -lt $handlerEnd -and [uint64]$handlerOffset -lt $tryEnd) {
                Throw-MrieRawVerifierFault -Code "SAME_CLAUSE_TRY_HANDLER_OVERLAP_REFUSED"
            }
            if ($flags -eq 1) {
                $filterOffset = [uint64]$classOrFilter
                if ($filterOffset -ge [uint64]$handlerOffset -or ($filterOffset -lt $tryEnd -and [uint64]$tryOffset -lt [uint64]$handlerOffset)) {
                    Throw-MrieRawVerifierFault -Code "FILTER_RANGE_OR_TRY_OVERLAP_REFUSED"
                }
            }
            $clauses.Add([ordered]@{
                class_or_filter = [int64]$classOrFilter
                flags = [int64]$flags
                handler_length = [int64]$handlerLength
                handler_offset = [int64]$handlerOffset
                try_length = [int64]$tryLength
                try_offset = [int64]$tryOffset
            })
        }
        $cursor += $dataSize
        if ($moreSections) {
            $aligned = ($cursor + 3) -band (-bnot 3)
            Assert-MrieRawZeroRange -Bytes $ImageBytes -Offset $cursor -Count ($aligned - $cursor) -Context "exception_section_padding"
            $cursor = $aligned
        }
        $sectionCount += 1
        if ($sectionCount -gt 8) { Throw-MrieRawVerifierFault -Code "METHOD_DATA_SECTION_COUNT_REFUSED" }
    }
    [int64]$projectedExceptionPairs = ([int64]$clauses.Count * ([int64]$clauses.Count - 1L)) / 2L
    if ($projectedExceptionPairs -gt $script:MrieRawExceptionPairMaximumPerMethod) {
        Throw-MrieRawVerifierFault -Code "EXCEPTION_PAIR_COMPARISON_BOUND_REFUSED"
    }
    for ($left = 0; $left -lt $clauses.Count; $left += 1) {
        for ($right = $left + 1; $right -lt $clauses.Count; $right += 1) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "EXCEPTION_PAIR_SCAN"
            $a = $clauses[$left]
            $b = $clauses[$right]
            if (-not (Test-MrieRawIntervalsCompatible -StartA ([int64]$a["try_offset"]) -EndA ([int64]$a["try_offset"] + [int64]$a["try_length"]) -StartB ([int64]$b["try_offset"]) -EndB ([int64]$b["try_offset"] + [int64]$b["try_length"]))) {
                Throw-MrieRawVerifierFault -Code "PARTIALLY_OVERLAPPING_TRY_REGIONS_REFUSED"
            }
            if (-not (Test-MrieRawIntervalsCompatible -StartA ([int64]$a["handler_offset"]) -EndA ([int64]$a["handler_offset"] + [int64]$a["handler_length"]) -StartB ([int64]$b["handler_offset"]) -EndB ([int64]$b["handler_offset"] + [int64]$b["handler_length"]))) {
                Throw-MrieRawVerifierFault -Code "PARTIALLY_OVERLAPPING_HANDLER_REGIONS_REFUSED"
            }
        }
    }
    $clauseArray = Get-MrieRawCollectionArray -Collection $clauses -Stage "EXCEPTION_CLAUSE_INVENTORY"
    return [ordered]@{ clauses = $clauseArray; end_offset = $cursor }
}

function Assert-MrieRawIlControlFlow {
    param(
        [object[]]$Instructions,
        [object[]]$Clauses,
        [int64]$CodeSize
    )
    Assert-MrieRawActiveDeadline -Stage "IL_CONTROL_FLOW_BEFORE"
    if ($Instructions.Count -le 0 -or [int64]$Instructions[0]["offset"] -ne 0) { Throw-MrieRawVerifierFault -Code "IL_EMPTY_OR_NONZERO_ENTRYPOINT" }
    [int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + ([int64]$Clauses.Count * 3) + 1
    if ($maximumEnqueues -le 0 -or $maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod) {
        Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_WORK_ITEM_BOUND_REFUSED"
    }
    $map = @{}
    foreach ($instruction in $Instructions) { $map[[string][int64]$instruction["offset"]] = $instruction }
    $roots = [Collections.Generic.Queue[int64]]::new()
    [int64]$enqueueCount = 0
    if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_ENQUEUE_BOUND_REFUSED" }
    $roots.Enqueue(0)
    $enqueueCount += 1
    foreach ($clause in $Clauses) {
        if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_ENQUEUE_BOUND_REFUSED" }
        $roots.Enqueue([int64]$clause["handler_offset"])
        $enqueueCount += 1
        if ([int64]$clause["flags"] -eq 1) {
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_ENQUEUE_BOUND_REFUSED" }
            $roots.Enqueue([int64]$clause["class_or_filter"])
            $enqueueCount += 1
        }
    }
    $visited = [Collections.Generic.HashSet[int64]]::new()
    while ($roots.Count -gt 0) {
        Assert-MrieRawActiveDeadline -Stage "IL_CONTROL_FLOW_WORKLIST"
        $current = $roots.Dequeue()
        if (-not $visited.Add($current)) { continue }
        if (-not $map.ContainsKey([string]$current)) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_TARGET_MISSING" }
        $instruction = $map[[string]$current]
        $name = [string]$instruction["name"]
        $next = [int64]$instruction["offset"] + [int64]$instruction["length"]
        $targets = @($instruction["branch_targets"])
        $terminal = ($name -in @("ret", "throw", "rethrow", "endfinally", "endfilter"))
        $unconditional = ($name -in @("br", "br.s", "leave", "leave.s"))
        foreach ($target in $targets) {
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_ENQUEUE_BOUND_REFUSED" }
            $roots.Enqueue([int64]$target)
            $enqueueCount += 1
        }
        if (-not $terminal -and -not $unconditional) {
            if ($next -ge $CodeSize) { Throw-MrieRawVerifierFault -Code "IL_FALLTHROUGH_PAST_METHOD_END" }
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_CONTROL_FLOW_ENQUEUE_BOUND_REFUSED" }
            $roots.Enqueue($next)
            $enqueueCount += 1
        }
    }
    if ($visited.Count -ne $Instructions.Count) { Throw-MrieRawVerifierFault -Code "IL_UNREACHABLE_INSTRUCTION_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "IL_CONTROL_FLOW_AFTER"
}

function Get-MrieRawIlCallSignature {
    param(
        [uint32]$Token,
        [Collections.IDictionary]$Semantics
    )
    $table = [int]($Token -shr 24)
    $signatures = if ($table -eq 6) {
        $Semantics["method_signatures"]
    }
    elseif ($table -eq 10) {
        $Semantics["member_ref_signatures"]
    }
    else {
        Throw-MrieRawVerifierFault -Code "IL_CALL_SIGNATURE_TOKEN_KIND_REFUSED"
    }
    $key = [string]$Token
    if ($signatures -isnot [Collections.IDictionary] -or -not $signatures.Contains($key)) {
        Throw-MrieRawVerifierFault -Code "IL_CALL_SIGNATURE_NOT_RESOLVED"
    }
    return $signatures[$key]
}

function Get-MrieRawIlStackEffect {
    param(
        [Collections.IDictionary]$Instruction,
        [Collections.IDictionary]$CallerSignature,
        [Collections.IDictionary]$Semantics
    )
    $name = [string]$Instruction["name"]
    [int64]$pop = 0
    [int64]$push = 0
    $terminal = $false
    $requireEmptyBefore = $false

    if ($name -in @(
            "nop", "br", "br.s", "endfinally", "rethrow"
        )) {
        $terminal = ($name -in @("endfinally", "rethrow"))
    }
    elseif ($name -in @(
            "ldarg.0", "ldarg.1", "ldarg.2", "ldarg.3", "ldarg.s", "ldarga.s", "ldarg", "ldarga",
            "ldloc.0", "ldloc.1", "ldloc.2", "ldloc.3", "ldloc.s", "ldloca.s", "ldloc", "ldloca",
            "ldnull", "ldc.i4.m1", "ldc.i4.0", "ldc.i4.1", "ldc.i4.2", "ldc.i4.3", "ldc.i4.4",
            "ldc.i4.5", "ldc.i4.6", "ldc.i4.7", "ldc.i4.8", "ldc.i4.s", "ldc.i4", "ldc.i8",
            "ldc.r4", "ldc.r8", "ldstr", "sizeof"
        )) {
        $push = 1
    }
    elseif ($name -in @(
            "starg.s", "starg", "stloc.0", "stloc.1", "stloc.2", "stloc.3", "stloc.s", "stloc", "pop", "initobj"
        )) {
        $pop = 1
    }
    elseif ($name -ceq "dup") {
        $pop = 1
        $push = 2
    }
    elseif ($name -in @("brfalse.s", "brtrue.s", "brfalse", "brtrue", "switch")) {
        $pop = 1
    }
    elseif ($name -in @(
            "beq.s", "bge.s", "bgt.s", "ble.s", "blt.s", "bne.un.s", "bge.un.s", "bgt.un.s", "ble.un.s", "blt.un.s",
            "beq", "bge", "bgt", "ble", "blt", "bne.un", "bge.un", "bgt.un", "ble.un", "blt.un"
        )) {
        $pop = 2
    }
    elseif ($name -in @(
            "add", "sub", "mul", "div", "div.un", "rem", "rem.un", "and", "or", "xor", "shl", "shr", "shr.un",
            "add.ovf", "add.ovf.un", "mul.ovf", "mul.ovf.un", "sub.ovf", "sub.ovf.un",
            "ceq", "cgt", "cgt.un", "clt", "clt.un"
        )) {
        $pop = 2
        $push = 1
    }
    elseif (
        $name -in @("neg", "not", "ckfinite", "castclass", "isinst", "unbox", "box", "unbox.any") -or
        $name -match '^conv\.'
    ) {
        $pop = 1
        $push = 1
    }
    elseif ($name -ceq "ldfld") {
        $pop = 1
        $push = 1
    }
    elseif ($name -ceq "stfld") {
        $pop = 2
    }
    elseif ($name -in @("newarr", "ldlen")) {
        $pop = 1
        $push = 1
    }
    elseif ($name -in @(
            "ldelema", "ldelem.i1", "ldelem.u1", "ldelem.i2", "ldelem.u2", "ldelem.i4", "ldelem.u4",
            "ldelem.i8", "ldelem.i", "ldelem.r4", "ldelem.r8", "ldelem.ref", "ldelem"
        )) {
        $pop = 2
        $push = 1
    }
    elseif ($name -in @(
            "stelem.i", "stelem.i1", "stelem.i2", "stelem.i4", "stelem.i8", "stelem.r4", "stelem.r8", "stelem.ref", "stelem"
        )) {
        $pop = 3
    }
    elseif ($name -in @("call", "callvirt", "newobj")) {
        $signature = Get-MrieRawIlCallSignature -Token ([uint32][int64]$Instruction["operand"]) -Semantics $Semantics
        $parameterCount = [int64]$signature["parameter_count"]
        $hasThis = [bool]$signature["has_this"]
        $returnsValue = ([string]$signature["return_type"]["element"] -cne "VOID")
        if ($name -ceq "newobj") {
            if (-not $hasThis -or $returnsValue) { Throw-MrieRawVerifierFault -Code "IL_NEWOBJ_SIGNATURE_SHAPE_REFUSED" }
            $pop = $parameterCount
            $push = 1
        }
        else {
            if ($name -ceq "callvirt" -and -not $hasThis) { Throw-MrieRawVerifierFault -Code "IL_CALLVIRT_STATIC_SIGNATURE_REFUSED" }
            $pop = $parameterCount + $(if ($hasThis) { 1 } else { 0 })
            $push = $(if ($returnsValue) { 1 } else { 0 })
        }
    }
    elseif ($name -ceq "ret") {
        $pop = $(if ([string]$CallerSignature["return_type"]["element"] -ceq "VOID") { 0 } else { 1 })
        $terminal = $true
    }
    elseif ($name -ceq "throw") {
        $pop = 1
        $terminal = $true
    }
    elseif ($name -ceq "endfilter") {
        $pop = 1
        $terminal = $true
    }
    elseif ($name -in @("leave", "leave.s")) {
        $requireEmptyBefore = $true
    }
    else {
        Throw-MrieRawVerifierFault -Code "IL_STACK_EFFECT_UNSUPPORTED" -Detail $name
    }
    return [ordered]@{
        pop = $pop
        push = $push
        require_empty_before = $requireEmptyBefore
        terminal = $terminal
    }
}

function Get-MrieRawIlRegionSignature {
    param(
        [int64]$Offset,
        [object[]]$Clauses
    )
    $parts = [Collections.Generic.List[string]]::new()
    for ($index = 0; $index -lt $Clauses.Count; $index += 1) {
        $clause = $Clauses[$index]
        $tryStart = [int64]$clause["try_offset"]
        $tryEnd = $tryStart + [int64]$clause["try_length"]
        $handlerStart = [int64]$clause["handler_offset"]
        $handlerEnd = $handlerStart + [int64]$clause["handler_length"]
        $flags = [int64]$clause["flags"]
        if ($Offset -ge $tryStart -and $Offset -lt $tryEnd) { $parts.Add("T" + $index) }
        if ($Offset -ge $handlerStart -and $Offset -lt $handlerEnd) { $parts.Add("H" + $index + ":" + $flags) }
        if ($flags -eq 1 -and $Offset -ge [int64]$clause["class_or_filter"] -and $Offset -lt $handlerStart) { $parts.Add("F" + $index) }
    }
    return [string]::Join("|", $parts.ToArray())
}

function Test-MrieRawIlRegionSubset {
    param(
        [string]$Candidate,
        [string]$Container
    )
    if ([string]::IsNullOrEmpty($Candidate)) { return $true }
    $containerParts = @($Container -split '\|')
    foreach ($part in @($Candidate -split '\|')) {
        if (-not [string]::IsNullOrEmpty($part) -and $part -notin $containerParts) { return $false }
    }
    return $true
}

function Assert-MrieRawIlStackHeights {
    param(
        [object[]]$Instructions,
        [object[]]$Clauses,
        [int64]$CodeSize,
        [int64]$MaxStack,
        [Collections.IDictionary]$MethodSignature,
        [Collections.IDictionary]$Semantics
    )
    Assert-MrieRawActiveDeadline -Stage "IL_STACK_PROOF_BEFORE"
    if ($MaxStack -lt 0 -or $MaxStack -gt 64) { Throw-MrieRawVerifierFault -Code "IL_MAXSTACK_BOUND_REFUSED" }
    [int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + ([int64]$Clauses.Count * 3) + 1
    if ($maximumEnqueues -le 0 -or $maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod) {
        Throw-MrieRawVerifierFault -Code "IL_STACK_WORK_ITEM_BOUND_REFUSED"
    }
    $instructionByOffset = @{}
    foreach ($instruction in $Instructions) { $instructionByOffset[[string][int64]$instruction["offset"]] = $instruction }
    $exceptionEntries = [Collections.Generic.HashSet[int64]]::new()
    [int64]$enqueueCount = 0
    $pending = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $maximumEnqueues))
    if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_STACK_ENQUEUE_BOUND_REFUSED" }
    $pending.Add([ordered]@{ height = 0; offset = 0 })
    $enqueueCount += 1
    foreach ($clause in $Clauses) {
        $flags = [int64]$clause["flags"]
        $handlerOffset = [int64]$clause["handler_offset"]
        if (-not $exceptionEntries.Add($handlerOffset)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_EXCEPTION_HANDLER_ENTRY_REFUSED" }
        $handlerHeight = $(if ($flags -in @(0, 1)) { 1 } else { 0 })
        if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_STACK_ENQUEUE_BOUND_REFUSED" }
        $pending.Add([ordered]@{ height = $handlerHeight; offset = $handlerOffset })
        $enqueueCount += 1
        if ($flags -eq 1) {
            $filterOffset = [int64]$clause["class_or_filter"]
            if (-not $exceptionEntries.Add($filterOffset)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_EXCEPTION_FILTER_ENTRY_REFUSED" }
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_STACK_ENQUEUE_BOUND_REFUSED" }
            $pending.Add([ordered]@{ height = 1; offset = $filterOffset })
            $enqueueCount += 1
        }
    }
    if ($exceptionEntries.Contains(0)) { Throw-MrieRawVerifierFault -Code "METHOD_AND_EXCEPTION_ENTRY_COLLISION_REFUSED" }

    $heightByOffset = @{}
    $pendingIndex = 0
    while ($pendingIndex -lt $pending.Count) {
        Assert-MrieRawActiveDeadline -Stage "IL_STACK_WORKLIST"
        $work = $pending[$pendingIndex]
        $pendingIndex += 1
        $offset = [int64]$work["offset"]
        $height = [int64]$work["height"]
        $key = [string]$offset
        if (-not $instructionByOffset.ContainsKey($key)) { Throw-MrieRawVerifierFault -Code "IL_STACK_TARGET_MISSING" }
        if ($heightByOffset.ContainsKey($key)) {
            if ([int64]$heightByOffset[$key] -ne $height) { Throw-MrieRawVerifierFault -Code "IL_STACK_HEIGHT_JOIN_MISMATCH" }
            continue
        }
        if ($height -lt 0 -or $height -gt $MaxStack) { Throw-MrieRawVerifierFault -Code "IL_STACK_HEIGHT_OUTSIDE_MAXSTACK" }
        $heightByOffset[$key] = $height
        $instruction = $instructionByOffset[$key]
        $name = [string]$instruction["name"]
        $region = Get-MrieRawIlRegionSignature -Offset $offset -Clauses $Clauses
        if ($name -ceq "rethrow" -and $region -notmatch '(^|\|)H[0-9]+:(0|1)(\||$)') {
            Throw-MrieRawVerifierFault -Code "IL_RETHROW_OUTSIDE_CATCH_OR_FILTER_HANDLER"
        }
        if ($name -ceq "ret" -and -not [string]::IsNullOrEmpty($region)) {
            Throw-MrieRawVerifierFault -Code "IL_RET_INSIDE_PROTECTED_REGION_REFUSED"
        }
        if ($name -ceq "endfilter" -and $region -notmatch '(^|\|)F[0-9]+(\||$)') {
            Throw-MrieRawVerifierFault -Code "IL_ENDFILTER_OUTSIDE_FILTER"
        }
        if ($name -ceq "endfinally" -and $region -notmatch '(^|\|)H[0-9]+:(2|4)(\||$)') {
            Throw-MrieRawVerifierFault -Code "IL_ENDFINALLY_OUTSIDE_FINALLY_OR_FAULT"
        }
        if ($name -in @("leave", "leave.s") -and $region -match '(^|\|)H[0-9]+:(2|4)(\||$)') {
            Throw-MrieRawVerifierFault -Code "IL_LEAVE_FROM_FINALLY_OR_FAULT_REFUSED"
        }
        $effect = Get-MrieRawIlStackEffect -Instruction $instruction -CallerSignature $MethodSignature -Semantics $Semantics
        if ([bool]$effect["require_empty_before"] -and $height -ne 0) { Throw-MrieRawVerifierFault -Code "IL_LEAVE_WITH_NONEMPTY_STACK" }
        if ($height -lt [int64]$effect["pop"]) { Throw-MrieRawVerifierFault -Code "IL_STACK_UNDERFLOW" -Detail $name }
        $nextHeight = $height - [int64]$effect["pop"] + [int64]$effect["push"]
        if ($nextHeight -lt 0 -or $nextHeight -gt $MaxStack) { Throw-MrieRawVerifierFault -Code "IL_STACK_EXCEEDS_DECLARED_MAXSTACK" -Detail $name }
        if ([bool]$effect["terminal"]) {
            if ($nextHeight -ne 0) { Throw-MrieRawVerifierFault -Code "IL_TERMINAL_STACK_NOT_EMPTY" -Detail $name }
            continue
        }

        $isLeave = ($name -in @("leave", "leave.s"))
        foreach ($targetValue in @($instruction["branch_targets"])) {
            $target = [int64]$targetValue
            if ($exceptionEntries.Contains($target)) { Throw-MrieRawVerifierFault -Code "IL_BRANCH_TO_EXCEPTION_ENTRY_REFUSED" }
            $targetRegion = Get-MrieRawIlRegionSignature -Offset $target -Clauses $Clauses
            if ($isLeave) {
                if (-not (Test-MrieRawIlRegionSubset -Candidate $targetRegion -Container $region)) { Throw-MrieRawVerifierFault -Code "IL_LEAVE_ENTERS_PROTECTED_REGION_REFUSED" }
            }
            elseif ($targetRegion -cne $region) { Throw-MrieRawVerifierFault -Code "IL_BRANCH_CROSSES_PROTECTED_REGION_REFUSED" }
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_STACK_ENQUEUE_BOUND_REFUSED" }
            $pending.Add([ordered]@{ height = $(if ($isLeave) { 0 } else { $nextHeight }); offset = $target })
            $enqueueCount += 1
        }
        $unconditional = ($name -in @("br", "br.s", "leave", "leave.s"))
        if (-not $unconditional) {
            $nextOffset = $offset + [int64]$instruction["length"]
            if ($nextOffset -ge $CodeSize) { Throw-MrieRawVerifierFault -Code "IL_STACK_FALLTHROUGH_PAST_METHOD_END" }
            if ($exceptionEntries.Contains($nextOffset)) { Throw-MrieRawVerifierFault -Code "IL_FALLTHROUGH_TO_EXCEPTION_ENTRY_REFUSED" }
            $nextRegion = Get-MrieRawIlRegionSignature -Offset $nextOffset -Clauses $Clauses
            if ($nextRegion -cne $region) { Throw-MrieRawVerifierFault -Code "IL_FALLTHROUGH_CROSSES_PROTECTED_REGION_REFUSED" }
            if ($enqueueCount -ge $maximumEnqueues) { Throw-MrieRawVerifierFault -Code "IL_STACK_ENQUEUE_BOUND_REFUSED" }
            $pending.Add([ordered]@{ height = $nextHeight; offset = $nextOffset })
            $enqueueCount += 1
        }
    }
    if ($heightByOffset.Count -ne $Instructions.Count) { Throw-MrieRawVerifierFault -Code "IL_STACK_ANALYSIS_DID_NOT_COVER_ALL_INSTRUCTIONS" }
    Assert-MrieRawActiveDeadline -Stage "IL_STACK_PROOF_AFTER"
}

function Assert-MrieRawIlVariableOperands {
    param(
        [object[]]$Instructions,
        [Collections.IDictionary]$MethodSignature,
        [int]$LocalCount
    )
    Assert-MrieRawActiveDeadline -Stage "IL_VARIABLE_OPERANDS_BEFORE"
    $argumentCount = [int]$MethodSignature["parameter_count"] + $(if ([bool]$MethodSignature["has_this"]) { 1 } else { 0 })
    foreach ($instruction in $Instructions) {
        Assert-MrieRawActiveDeadline -Stage "IL_VARIABLE_OPERAND"
        $name = [string]$instruction["name"]
        if ($name -match '^ldarg\.([0-3])$') {
            if ([int]$Matches[1] -ge $argumentCount) { Throw-MrieRawVerifierFault -Code "IL_ARGUMENT_INDEX_OUT_OF_RANGE" }
        }
        elseif ($name -in @("ldarg.s", "ldarga.s", "starg.s", "ldarg", "ldarga", "starg")) {
            if ([int64]$instruction["operand"] -ge $argumentCount) { Throw-MrieRawVerifierFault -Code "IL_ARGUMENT_INDEX_OUT_OF_RANGE" }
        }
        elseif ($name -match '^(?:ldloc|stloc)\.([0-3])$') {
            if ([int]$Matches[1] -ge $LocalCount) { Throw-MrieRawVerifierFault -Code "IL_LOCAL_INDEX_OUT_OF_RANGE" }
        }
        elseif ($name -in @("ldloc.s", "ldloca.s", "stloc.s", "ldloc", "ldloca", "stloc")) {
            if ([int64]$instruction["operand"] -ge $LocalCount) { Throw-MrieRawVerifierFault -Code "IL_LOCAL_INDEX_OUT_OF_RANGE" }
        }
    }
    Assert-MrieRawActiveDeadline -Stage "IL_VARIABLE_OPERANDS_AFTER"
}

function ConvertTo-MrieRawStackTypeKey {
    param(
        [Collections.IDictionary]$Type,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [int]$Depth = 0
    )
    if ($Depth -gt 8) { Throw-MrieRawVerifierFault -Code "TYPED_IL_SIGNATURE_DEPTH_REFUSED" }
    $element = [string]$Type["element"]
    if ($element -ceq "BYREF" -or $element -ceq "SZARRAY") {
        return ($element + "<" + (ConvertTo-MrieRawStackTypeKey -Type $Type["target"] -TableData $TableData -Heaps $Heaps -Depth ($Depth + 1)) + ">")
    }
    if ($element -ceq "CLASS" -or $element -ceq "VALUETYPE") {
        $name = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table ([int]$Type["table"]) -Rid ([int64]$Type["rid"])
        return ($element + ":" + $name)
    }
    if ($element -in @("BOOLEAN", "CHAR", "I1", "U1", "I2", "U2", "I4", "U4", "I8", "U8", "I", "U", "VOID", "R4", "R8", "STRING", "OBJECT")) { return $element }
    Throw-MrieRawVerifierFault -Code "TYPED_IL_SIGNATURE_ELEMENT_REFUSED" -Detail $element
}

function Get-MrieRawTypeKeyFromToken {
    param(
        [uint32]$Token,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps
    )
    $table = [int]($Token -shr 24)
    $rid = [int64]($Token -band 0x00FFFFFF)
    if ($table -notin @(1, 2) -or $rid -le 0) { Throw-MrieRawVerifierFault -Code "TYPED_IL_TYPE_TOKEN_REFUSED" }
    $name = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table $table -Rid $rid
    $primitive = @{
        "System.Boolean" = "BOOLEAN"; "System.Byte" = "U1"; "System.Char" = "CHAR"; "System.Int16" = "I2"; "System.Int32" = "I4";
        "System.SByte" = "I1"; "System.UInt16" = "U2"; "System.UInt32" = "U4"; "System.Int64" = "I8"; "System.UInt64" = "U8";
        "System.IntPtr" = "I"; "System.UIntPtr" = "U"; "System.String" = "STRING"; "System.Object" = "OBJECT"
    }
    if ($primitive.ContainsKey($name)) { return [string]$primitive[$name] }
    if ($table -eq 2) {
        $row = @($TableData["tables"]["2"])[[int]$rid - 1]
        $extendsToken = Get-MrieRawTokenFromCodedValue -Value $row["Extends"]
        if ($extendsToken -ne 0) {
            $extendsTable = [int]($extendsToken -shr 24)
            $extendsRid = [int64]($extendsToken -band 0x00FFFFFF)
            $extendsName = Resolve-MrieRawTypeFullName -TableData $TableData -Heaps $Heaps -Table $extendsTable -Rid $extendsRid
            if ($extendsName -in @("System.ValueType", "System.Enum")) { return ("VALUETYPE:" + $name) }
        }
    }
    return ("CLASS:" + $name)
}

function New-MrieRawAbstractValue {
    param(
        [string]$Type,
        [string]$Origin,
        [bool]$HasConstant = $false,
        [int64]$Constant = 0,
        [int64]$Bound = -1,
        [string]$Identity = ""
    )
    return [ordered]@{
        bound = $Bound
        constant = $Constant
        has_constant = $HasConstant
        identity = $Identity
        origin = $Origin
        type = $Type
    }
}

function Get-MrieRawAbstractValueKey {
    param([Collections.IDictionary]$Value)
    return ([string]$Value["type"] + "|" + [string]$Value["origin"] + "|" + [string][bool]$Value["has_constant"] + "|" + [string][int64]$Value["constant"] + "|" + [string][int64]$Value["bound"] + "|" + [string]$Value["identity"])
}

function Test-MrieRawSecurityAbstractValue {
    param([Collections.IDictionary]$Value)
    return ([string]$Value["origin"] -in @("NATIVE_STATUS", "NATIVE_NORMALIZED", "WIN32_LAST_ERROR", "REPEAT_COMPARISON", "SECURITY_GUARD", "BUFFER_SEGMENT"))
}

function Test-MrieRawAbstractAssignable {
    param([string]$Expected, [Collections.IDictionary]$Actual)
    $actualType = [string]$Actual["type"]
    if ($Expected -ceq $actualType) { return $true }
    $smallIntegerTypes = @("BOOLEAN", "CHAR", "I1", "U1", "I2", "U2", "I4", "U4")
    if ($Expected -in $smallIntegerTypes -and $actualType -eq "I4") {
        if (-not [bool]$Actual["has_constant"]) { return ($Expected -eq "I4") }
        [int64]$value = [int64]$Actual["constant"]
        if ($Expected -eq "BOOLEAN") { return ($value -in @(0, 1)) }
        if ($Expected -eq "CHAR" -or $Expected -eq "U2") { return ($value -ge 0 -and $value -le 65535) }
        if ($Expected -eq "U1") { return ($value -ge 0 -and $value -le 255) }
        if ($Expected -eq "I1") { return ($value -ge -128 -and $value -le 127) }
        if ($Expected -eq "I2") { return ($value -ge -32768 -and $value -le 32767) }
        if ($Expected -eq "U4") { return ($value -ge 0 -and $value -le [uint32]::MaxValue) }
        return $true
    }
    if ($actualType -ceq "NULL" -and ($Expected -ceq "STRING" -or $Expected -ceq "OBJECT" -or $Expected -like "CLASS:*" -or $Expected -like "SZARRAY<*")) { return $true }
    if ($Expected -ceq "OBJECT" -and ($actualType -ceq "STRING" -or $actualType -like "CLASS:*" -or $actualType -like "SZARRAY<*")) { return $true }
    if ($Expected -in @("I", "U") -and $actualType -ceq "I4" -and [bool]$Actual["has_constant"] -and [int64]$Actual["constant"] -eq 0) { return $true }
    if ($Expected -ceq "VALUETYPE:System.StringComparison" -and $actualType -ceq "I4" -and [bool]$Actual["has_constant"] -and [int64]$Actual["constant"] -eq 4) { return $true }
    return $false
}

function Assert-MrieRawAbstractAssignable {
    param([string]$Expected, [Collections.IDictionary]$Actual, [string]$Context)
    if (-not (Test-MrieRawAbstractAssignable -Expected $Expected -Actual $Actual)) {
        Throw-MrieRawVerifierFault -Code "TYPED_IL_ASSIGNABILITY_REFUSED" -Detail ($Context + "::" + $Expected + "<-" + [string]$Actual["type"])
    }
}

function Pop-MrieRawAbstractValue {
    param([Collections.Generic.List[object]]$Stack, [string]$Context)
    if ($Stack.Count -le 0) { Throw-MrieRawVerifierFault -Code "TYPED_IL_STACK_UNDERFLOW" -Detail $Context }
    $index = $Stack.Count - 1
    $value = $Stack[$index]
    $Stack.RemoveAt($index)
    return $value
}

function Get-MrieRawRequiredSecurityFacts {
    return @(
        "GetFinalPathNameByHandleW#1|ZERO", "GetFinalPathNameByHandleW#1|BOUND",
        "GetFinalPathNameByHandleW#2|ZERO", "GetFinalPathNameByHandleW#2|BOUND",
        "GetFileInformationByHandleEx#1|BOOL", "GetFileInformationByHandleEx#2|BOOL",
        "DeviceIoControl#1|BOOL", "DeviceIoControl#1|ERROR_FILE_NOT_FOUND",
        "NtQueryEaFile#1|SUCCESS", "NtQueryEaFile#1|NO_EAS",
        "NtQueryInformationFile#1|SUCCESS", "NtQueryInformationFile#1|NO_ALT_NAME",
        "FINAL_PATH", "FILE_ID:0", "FILE_ID:8", "FILE_ID:16"
    )
}

function Move-MrieRawNativePhaseForCall {
    param([int64]$Phase, [string]$Identity)
    switch -CaseSensitive ($Identity) {
        "GetFinalPathNameByHandleW#1" {
            if ($Phase -ne 0) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]1
        }
        "GetFileInformationByHandleEx#1" {
            if ($Phase -ne 3) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]4
        }
        "DeviceIoControl#1" {
            if ($Phase -ne 5) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]6
        }
        "NtQueryEaFile#1" {
            if ($Phase -ne 9) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]10
        }
        "NtQueryInformationFile#1" {
            if ($Phase -ne 12) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]13
        }
        "GetFinalPathNameByHandleW#2" {
            if ($Phase -ne 15) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]16
        }
        "GetFileInformationByHandleEx#2" {
            if ($Phase -ne 18) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_ORDER_REFUSED" -Detail $Identity }
            return [int64]19
        }
        default { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_PHASE_IDENTITY_REFUSED" -Detail $Identity }
    }
}

function Move-MrieRawNativePhaseForFact {
    param([int64]$Phase, [string]$Fact)
    switch -CaseSensitive ($Fact) {
        "GetFinalPathNameByHandleW#1|ZERO" {
            if ($Phase -ne 1) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]2
        }
        "GetFinalPathNameByHandleW#1|BOUND" {
            if ($Phase -ne 2) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]3
        }
        "GetFileInformationByHandleEx#1|BOOL" {
            if ($Phase -ne 4) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]5
        }
        "DeviceIoControl#1|BOOL" {
            if ($Phase -ne 6) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]7
        }
        "DeviceIoControl#1|ERROR_FILE_NOT_FOUND" {
            if ($Phase -ne 8) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]9
        }
        "NtQueryEaFile#1|SUCCESS" {
            if ($Phase -ne 10) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]11
        }
        "NtQueryEaFile#1|NO_EAS" {
            if ($Phase -ne 11) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]12
        }
        "NtQueryInformationFile#1|SUCCESS" {
            if ($Phase -ne 13) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]14
        }
        "NtQueryInformationFile#1|NO_ALT_NAME" {
            if ($Phase -ne 14) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]15
        }
        "GetFinalPathNameByHandleW#2|ZERO" {
            if ($Phase -ne 16) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]17
        }
        "GetFinalPathNameByHandleW#2|BOUND" {
            if ($Phase -ne 17) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]18
        }
        "GetFileInformationByHandleEx#2|BOOL" {
            if ($Phase -ne 19) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]20
        }
        "FINAL_PATH" {
            if ($Phase -ne 20) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]21
        }
        "FILE_ID:0" {
            if ($Phase -ne 21) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]22
        }
        "FILE_ID:8" {
            if ($Phase -ne 22) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]23
        }
        "FILE_ID:16" {
            if ($Phase -ne 23) { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_ORDER_REFUSED" -Detail $Fact }
            return [int64]24
        }
        default { Throw-MrieRawVerifierFault -Code "NATIVE_FACT_PHASE_IDENTITY_REFUSED" -Detail $Fact }
    }
}

function Move-MrieRawNativePhaseForLastErrorRead {
    param([int64]$Phase)
    if ($Phase -ne 7) { Throw-MrieRawVerifierFault -Code "NATIVE_LAST_ERROR_PHASE_ORDER_REFUSED" }
    return [int64]8
}

function Copy-MrieRawSecurityFacts {
    param([object]$Facts)
    $copy = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($fact in $Facts) { $null = $copy.Add([string]$fact) }
    return ,$copy
}

function Copy-MrieRawBuilderStates {
    param([Collections.IDictionary]$Builders)
    if ($Builders.Count -gt 1) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_CARDINALITY_REFUSED" }
    $copy = [ordered]@{}
    foreach ($builderId in $Builders.Keys) {
        $record = $Builders[$builderId]
        $parts = [Collections.Generic.List[string]]::new(13)
        foreach ($part in $record["parts"]) { $parts.Add([string]$part) }
        $appendOffsets = [Collections.Generic.List[int64]]::new(13)
        foreach ($appendOffset in $record["append_offsets"]) { $appendOffsets.Add([int64]$appendOffset) }
        $copy.Add([string]$builderId, [ordered]@{
                append_offsets = $appendOffsets
                capacity = [int64]$record["capacity"]
                parts = $parts
            })
    }
    return $copy
}

function Get-MrieRawTypedStateKey {
    param(
        [object[]]$Stack,
        [object[]]$Locals,
        [object]$SecurityFacts,
        [bool]$MustRefuse,
        [Collections.IDictionary]$Builders,
        [int64]$LastCallOffset,
        [int64]$NativePhase
    )
    $parts = [Collections.Generic.List[string]]::new($Stack.Count + $Locals.Count + 64)
    $parts.Add("S" + [string]$Stack.Count)
    foreach ($value in $Stack) { $parts.Add((Get-MrieRawAbstractValueKey -Value $value)) }
    $parts.Add("L" + [string]$Locals.Count)
    foreach ($value in $Locals) { $parts.Add((Get-MrieRawAbstractValueKey -Value $value)) }
    $parts.Add("R" + [string]$MustRefuse)
    if (-not $MustRefuse) {
        $parts.Add("C" + [string]$LastCallOffset)
        $parts.Add("N" + [string]$NativePhase)
        foreach ($fact in @(Get-MrieRawRequiredSecurityFacts)) {
            $parts.Add("F:" + $fact + "=" + [string]$SecurityFacts.Contains($fact))
        }
        foreach ($builderId in $Builders.Keys) {
            $record = $Builders[$builderId]
            $parts.Add("B:" + [string]$builderId + ":" + [string][int64]$record["capacity"])
            foreach ($part in $record["parts"]) { $parts.Add("P:" + [string]$part) }
            foreach ($appendOffset in $record["append_offsets"]) { $parts.Add("O:" + [string][int64]$appendOffset) }
        }
    }
    return [string]::Join(";", $parts.ToArray())
}

function Add-MrieRawTypedPendingState {
    param(
        [hashtable]$StateByOffset,
        [Collections.Generic.List[object]]$Pending,
        [ref]$EnqueueCount,
        [int64]$MaximumEnqueues,
        [int64]$Offset,
        [object[]]$Stack,
        [object[]]$Locals,
        [object]$SecurityFacts,
        [bool]$MustRefuse,
        [Collections.IDictionary]$Builders,
        [int64]$LastCallOffset,
        [int64]$NativePhase
    )
    Assert-MrieRawActiveDeadline -Stage "TYPED_IL_STATE_ENQUEUE"
    $key = [string]$Offset
    $existingState = $StateByOffset.ContainsKey($key)
    if (-not $existingState -and $EnqueueCount.Value -ge $MaximumEnqueues) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ENQUEUE_BOUND_REFUSED" }
    $factsCopy = Copy-MrieRawSecurityFacts -Facts $SecurityFacts
    $buildersCopy = Copy-MrieRawBuilderStates -Builders $Builders
    $stateKey = Get-MrieRawTypedStateKey -Stack $Stack -Locals $Locals -SecurityFacts $factsCopy -MustRefuse $MustRefuse -Builders $buildersCopy -LastCallOffset $LastCallOffset -NativePhase $NativePhase
    if ($existingState) {
        if ([string]$StateByOffset[$key]["state_key"] -cne $stateKey) { Throw-MrieRawVerifierFault -Code "TYPED_IL_JOIN_VALUE_OR_TYPE_MISMATCH" -Detail $key }
        return
    }
    $state = [ordered]@{
        builders = $buildersCopy
        locals = @($Locals)
        last_call_offset = $LastCallOffset
        must_refuse = $MustRefuse
        native_phase = $NativePhase
        security_facts = $factsCopy
        stack = @($Stack)
        state_key = $stateKey
    }
    $StateByOffset[$key] = $state
    $Pending.Add([ordered]@{ offset = $Offset; state = $state })
    $EnqueueCount.Value += 1
}

function Test-MrieRawExactAbstractConstant {
    param([Collections.IDictionary]$Value, [int64]$Expected)
    return ([bool]$Value["has_constant"] -and [int64]$Value["constant"] -eq $Expected)
}

function Assert-MrieRawExactAbstractConstant {
    param([Collections.IDictionary]$Value, [int64]$Expected, [string]$Context)
    if (-not (Test-MrieRawExactAbstractConstant -Value $Value -Expected $Expected)) { Throw-MrieRawVerifierFault -Code "TYPED_IL_EXACT_CONSTANT_REQUIRED" -Detail $Context }
}

function Assert-MrieRawTypedArray {
    param([Collections.IDictionary]$Value, [string]$ElementType, [int64]$Bound, [Collections.IDictionary]$NativeState, [string]$Context)
    if ([string]$Value["type"] -cne ("SZARRAY<" + $ElementType + ">") -or [int64]$Value["bound"] -ne $Bound -or [string]$Value["identity"] -notmatch '^ARRAY:') {
        Throw-MrieRawVerifierFault -Code "TYPED_IL_NATIVE_BUFFER_REFUSED" -Detail $Context
    }
    if (-not $NativeState["arrays"].Contains([string]$Value["identity"])) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARRAY_IDENTITY_NOT_REGISTERED" -Detail $Context }
}

function Get-MrieRawNativeNormalizationLabel {
    param([string]$NativeName, [int64]$Constant)
    if ($NativeName -ceq "GetFinalPathNameByHandleW") {
        if ($Constant -eq 0) { return "ZERO" }
        if ($Constant -eq 32768) { return "BOUND" }
    }
    elseif ($NativeName -ceq "NtQueryEaFile") {
        if ($Constant -eq 0) { return "SUCCESS" }
        if ($Constant -eq -1073741742) { return "NO_EAS" }
    }
    elseif ($NativeName -ceq "NtQueryInformationFile") {
        if ($Constant -eq 0) { return "SUCCESS" }
        if ($Constant -eq -1073741772) { return "NO_ALT_NAME" }
    }
    return ""
}

function Add-MrieRawOffsetEvidence {
    param([Collections.IDictionary]$Map, [string]$Key, [int64]$Offset)
    if (-not $Map.Contains($Key)) { $Map.Add($Key, [Collections.Generic.List[int64]]::new()) }
    $list = $Map[$Key]
    if ($list.Count -ge 64) { Throw-MrieRawVerifierFault -Code "TYPED_EVIDENCE_OFFSET_COUNT_REFUSED" -Detail $Key }
    if (-not $list.Contains($Offset)) { $list.Add($Offset) }
}

function Add-MrieRawNativeNormalization {
    param([Collections.IDictionary]$NativeState, [string]$Identity, [string]$Label, [int64]$InstructionOffset)
    if ([string]::IsNullOrEmpty($Identity) -or [string]::IsNullOrEmpty($Label)) { Throw-MrieRawVerifierFault -Code "NATIVE_STATUS_NORMALIZATION_UNKNOWN" }
    $key = $Identity + "|" + $Label
    $null = $NativeState["normalizations"].Add($key)
    Add-MrieRawOffsetEvidence -Map $NativeState["normalization_offsets"] -Key $key -Offset $InstructionOffset
}

function Assert-MrieRawTypedNativeCall {
    param(
        [string]$NativeName,
        [object[]]$Values,
        [Collections.IDictionary]$NativeState,
        [bool]$IsPe32Plus,
        [int64]$InstructionOffset
    )
    Assert-MrieRawActiveDeadline -Stage ("TYPED_NATIVE_CALL_" + $NativeName)
    if (-not $NativeState["counts"].Contains($NativeName)) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_CALL_NAME_REFUSED" -Detail $NativeName }
    [int64]$count = [int64]$NativeState["counts"][$NativeName] + 1
    [int64]$maximum = [int64]$NativeState["maximum_counts"][$NativeName]
    if ($count -gt $maximum) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_CALL_COUNT_REFUSED" -Detail $NativeName }
    $NativeState["counts"][$NativeName] = $count
    $identity = $NativeName + "#" + [string]$count
    Add-MrieRawOffsetEvidence -Map $NativeState["native_call_offsets"] -Key $identity -Offset $InstructionOffset
    $handle = $Values[0]
    if ([string]$handle["type"] -cne "CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle" -or [string]$handle["origin"] -cne "HANDLE_ARG0") {
        Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_HANDLE_NOT_EXACT_PROBE_ARGUMENT" -Detail $NativeName
    }
    if ($NativeName -ceq "GetFinalPathNameByHandleW") {
        if ($Values.Count -ne 4) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_ARGUMENT_COUNT_REFUSED" -Detail $NativeName }
        Assert-MrieRawTypedArray -Value $Values[1] -ElementType "CHAR" -Bound 32768 -NativeState $NativeState -Context "final_path_buffer"
        Assert-MrieRawExactAbstractConstant -Value $Values[2] -Expected 32768 -Context "final_path_buffer_length"
        Assert-MrieRawExactAbstractConstant -Value $Values[3] -Expected 0 -Context "final_path_flags"
        $arrayId = [string]$Values[1]["identity"]
        if (-not $NativeState["native_buffers"][$NativeName].Add($arrayId)) { Throw-MrieRawVerifierFault -Code "REPEATED_NATIVE_READ_MUST_USE_DISTINCT_BUFFER" -Detail $NativeName }
        $NativeState["arrays"][$arrayId]["native_writer"] = $NativeName
        $NativeState["arrays"][$arrayId]["native_writer_identity"] = $identity
        return New-MrieRawAbstractValue -Type "U4" -Origin "NATIVE_STATUS" -Identity $identity
    }
    if ($NativeName -ceq "GetFileInformationByHandleEx") {
        if ($Values.Count -ne 4) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_ARGUMENT_COUNT_REFUSED" -Detail $NativeName }
        Assert-MrieRawExactAbstractConstant -Value $Values[1] -Expected 18 -Context "file_information_class_FileIdInfo"
        Assert-MrieRawTypedArray -Value $Values[2] -ElementType "U1" -Bound 24 -NativeState $NativeState -Context "file_id_info_buffer"
        Assert-MrieRawExactAbstractConstant -Value $Values[3] -Expected 24 -Context "file_id_info_buffer_length"
        $arrayId = [string]$Values[2]["identity"]
        if (-not $NativeState["native_buffers"][$NativeName].Add($arrayId)) { Throw-MrieRawVerifierFault -Code "REPEATED_NATIVE_READ_MUST_USE_DISTINCT_BUFFER" -Detail $NativeName }
        $NativeState["arrays"][$arrayId]["native_writer"] = $NativeName
        $NativeState["arrays"][$arrayId]["native_writer_identity"] = $identity
        return New-MrieRawAbstractValue -Type "BOOLEAN" -Origin "NATIVE_STATUS" -Identity $identity
    }
    if ($NativeName -ceq "DeviceIoControl") {
        if ($Values.Count -ne 8) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_ARGUMENT_COUNT_REFUSED" -Detail $NativeName }
        Assert-MrieRawExactAbstractConstant -Value $Values[1] -Expected 589980 -Context "FSCTL_GET_OBJECT_ID"
        Assert-MrieRawExactAbstractConstant -Value $Values[2] -Expected 0 -Context "device_io_input_pointer"
        Assert-MrieRawExactAbstractConstant -Value $Values[3] -Expected 0 -Context "device_io_input_length"
        Assert-MrieRawTypedArray -Value $Values[4] -ElementType "U1" -Bound 64 -NativeState $NativeState -Context "object_id_buffer"
        Assert-MrieRawExactAbstractConstant -Value $Values[5] -Expected 64 -Context "object_id_buffer_length"
        if ([string]$Values[6]["type"] -cne "BYREF<U4>" -or [string]$Values[6]["origin"] -cne "LOCAL_ADDRESS") { Throw-MrieRawVerifierFault -Code "DEVICE_IO_BYTES_RETURNED_BYREF_REFUSED" }
        Assert-MrieRawExactAbstractConstant -Value $Values[7] -Expected 0 -Context "device_io_overlapped_pointer"
        $arrayId = [string]$Values[4]["identity"]
        $NativeState["arrays"][$arrayId]["native_writer"] = $NativeName
        $NativeState["arrays"][$arrayId]["native_writer_identity"] = $identity
        $NativeState["device_io_call_offset"] = $InstructionOffset
        return New-MrieRawAbstractValue -Type "BOOLEAN" -Origin "NATIVE_STATUS" -Identity $identity
    }
    $ioStatusBound = if ($IsPe32Plus) { 16 } else { 8 }
    if ($NativeName -ceq "NtQueryEaFile") {
        if ($Values.Count -ne 9) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_ARGUMENT_COUNT_REFUSED" -Detail $NativeName }
        Assert-MrieRawTypedArray -Value $Values[1] -ElementType "U1" -Bound $ioStatusBound -NativeState $NativeState -Context "ea_io_status_block"
        Assert-MrieRawTypedArray -Value $Values[2] -ElementType "U1" -Bound 65536 -NativeState $NativeState -Context "ea_query_buffer"
        Assert-MrieRawExactAbstractConstant -Value $Values[3] -Expected 65536 -Context "ea_query_length"
        Assert-MrieRawExactAbstractConstant -Value $Values[4] -Expected 0 -Context "ea_return_single_entry"
        Assert-MrieRawExactAbstractConstant -Value $Values[5] -Expected 0 -Context "ea_list_pointer"
        Assert-MrieRawExactAbstractConstant -Value $Values[6] -Expected 0 -Context "ea_list_length"
        Assert-MrieRawExactAbstractConstant -Value $Values[7] -Expected 0 -Context "ea_index_pointer"
        Assert-MrieRawExactAbstractConstant -Value $Values[8] -Expected 1 -Context "ea_restart_scan"
        $NativeState["arrays"][[string]$Values[2]["identity"]]["native_writer"] = $NativeName
        $NativeState["arrays"][[string]$Values[2]["identity"]]["native_writer_identity"] = $identity
        return New-MrieRawAbstractValue -Type "I4" -Origin "NATIVE_STATUS" -Identity $identity
    }
    if ($NativeName -ceq "NtQueryInformationFile") {
        if ($Values.Count -ne 5) { Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_ARGUMENT_COUNT_REFUSED" -Detail $NativeName }
        Assert-MrieRawTypedArray -Value $Values[1] -ElementType "U1" -Bound $ioStatusBound -NativeState $NativeState -Context "alternate_name_io_status_block"
        Assert-MrieRawTypedArray -Value $Values[2] -ElementType "U1" -Bound 65536 -NativeState $NativeState -Context "alternate_name_buffer"
        Assert-MrieRawExactAbstractConstant -Value $Values[3] -Expected 65536 -Context "alternate_name_length"
        Assert-MrieRawExactAbstractConstant -Value $Values[4] -Expected 21 -Context "FileAlternateNameInformation"
        $NativeState["arrays"][[string]$Values[2]["identity"]]["native_writer"] = $NativeName
        $NativeState["arrays"][[string]$Values[2]["identity"]]["native_writer_identity"] = $identity
        return New-MrieRawAbstractValue -Type "I4" -Origin "NATIVE_STATUS" -Identity $identity
    }
    Throw-MrieRawVerifierFault -Code "TYPED_NATIVE_CALL_UNPROVED" -Detail $NativeName
}

function Assert-MrieRawTypedIlMethod {
    param(
        [uint32]$CallerToken,
        [object[]]$Instructions,
        [object[]]$Clauses,
        [int64]$CodeSize,
        [Collections.IDictionary]$MethodSignature,
        [object[]]$Locals,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$Semantics,
        [Collections.IDictionary]$NativeState,
        [bool]$IsPe32Plus
    )
    Assert-MrieRawActiveDeadline -Stage "TYPED_IL_METHOD_BEFORE"
    if ($Clauses.Count -ne 0) { Throw-MrieRawVerifierFault -Code "TYPED_IL_EXCEPTION_VALUE_FLOW_NOT_PROVED" }
    if ([bool]$MethodSignature["has_this"]) { Throw-MrieRawVerifierFault -Code "TYPED_IL_INSTANCE_METHOD_REFUSED" }
    $probeToken = [uint32]$Semantics["probe_method_token"]
    if (
        $CallerToken -eq $probeToken -and
        ($Instructions.Count -le 0 -or $Instructions.Count -gt $script:MrieRawProbeDominanceMaximumInstructions)
    ) { Throw-MrieRawVerifierFault -Code "PROBE_TYPED_IL_INSTRUCTION_BOUND_REFUSED" }
    [int64]$maximumEnqueues = ([int64]$Instructions.Count * 4) + 1
    if ($maximumEnqueues -le 0 -or $maximumEnqueues -gt $script:MrieRawAnalysisWorkItemMaximumPerMethod) {
        Throw-MrieRawVerifierFault -Code "TYPED_IL_WORK_ITEM_BOUND_REFUSED"
    }
    $argumentValues = [Collections.Generic.List[object]]::new([int][int64]$MethodSignature["parameter_count"])
    for ($index = 0; $index -lt [int64]$MethodSignature["parameter_count"]; $index += 1) {
        $type = ConvertTo-MrieRawStackTypeKey -Type $MethodSignature["parameters"][$index] -TableData $TableData -Heaps $Heaps
        $origin = if ($CallerToken -eq $probeToken -and $index -eq 0 -and $type -ceq "CLASS:Microsoft.Win32.SafeHandles.SafeFileHandle") { "HANDLE_ARG0" } else { "ARGUMENT" }
        $argumentValues.Add((New-MrieRawAbstractValue -Type $type -Origin $origin -Identity ([string]$index)))
    }
    $initialLocals = [Collections.Generic.List[object]]::new($Locals.Count)
    foreach ($local in $Locals) {
        $type = ConvertTo-MrieRawStackTypeKey -Type $local -TableData $TableData -Heaps $Heaps
        $initialLocals.Add((New-MrieRawAbstractValue -Type $type -Origin "INITIALIZED_LOCAL"))
    }
    $instructionByOffset = @{}
    foreach ($instruction in $Instructions) { $instructionByOffset[[string][int64]$instruction["offset"]] = $instruction }
    [int64]$enqueueCount = 0
    $pending = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $maximumEnqueues))
    $stateByOffset = @{}
    $initialSecurityFacts = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $initialBuilders = [ordered]@{}
    Add-MrieRawTypedPendingState -StateByOffset $stateByOffset -Pending $pending -EnqueueCount ([ref]$enqueueCount) -MaximumEnqueues $maximumEnqueues -Offset 0 -Stack @() -Locals $initialLocals.ToArray() -SecurityFacts $initialSecurityFacts -MustRefuse $false -Builders $initialBuilders -LastCallOffset ([int64]-1) -NativePhase ([int64]0)
    $pendingIndex = 0
    while ($pendingIndex -lt $pending.Count) {
        Assert-MrieRawActiveDeadline -Stage "TYPED_IL_WORKLIST"
        $work = $pending[$pendingIndex]
        $pendingIndex += 1
        $offset = [int64]$work["offset"]
        $instruction = $instructionByOffset[[string]$offset]
        if ($null -eq $instruction) { Throw-MrieRawVerifierFault -Code "TYPED_IL_INSTRUCTION_MISSING" }
        $name = [string]$instruction["name"]
        $stack = [Collections.Generic.List[object]]::new()
        foreach ($value in @($work["state"]["stack"])) { $stack.Add($value) }
        $localValues = @($work["state"]["locals"])
        $securityFacts = Copy-MrieRawSecurityFacts -Facts $work["state"]["security_facts"]
        $mustRefuse = [bool]$work["state"]["must_refuse"]
        $builderStates = Copy-MrieRawBuilderStates -Builders $work["state"]["builders"]
        $lastCallOffset = [int64]$work["state"]["last_call_offset"]
        $nativePhase = [int64]$work["state"]["native_phase"]
        $terminal = $false
        $unconditional = $false
        $securityBranchFact = ""
        $securityAcceptedOnTarget = $false

        if ($name -ceq "nop") { }
        elseif ($name -match '^ldarg\.([0-3])$' -or $name -in @("ldarg", "ldarg.s")) {
            $variableIndex = if ($name -match '^ldarg\.([0-3])$') { [int]$Matches[1] } else { [int]$instruction["operand"] }
            if ($variableIndex -ge $argumentValues.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARGUMENT_INDEX_REFUSED" }
            $stack.Add($argumentValues[$variableIndex])
        }
        elseif ($name -in @("ldarga", "ldarga.s")) {
            $variableIndex = [int]$instruction["operand"]
            if ($variableIndex -ge $argumentValues.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARGUMENT_INDEX_REFUSED" }
            $stack.Add((New-MrieRawAbstractValue -Type ("BYREF<" + [string]$argumentValues[$variableIndex]["type"] + ">") -Origin "ARGUMENT_ADDRESS" -Identity ([string]$variableIndex)))
        }
        elseif ($name -in @("starg", "starg.s")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARGUMENT_MUTATION_REFUSED" }
        elseif ($name -match '^ldloc\.([0-3])$' -or $name -in @("ldloc", "ldloc.s")) {
            $variableIndex = if ($name -match '^ldloc\.([0-3])$') { [int]$Matches[1] } else { [int]$instruction["operand"] }
            if ($variableIndex -ge $localValues.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_LOCAL_INDEX_REFUSED" }
            $stack.Add($localValues[$variableIndex])
        }
        elseif ($name -match '^stloc\.([0-3])$' -or $name -in @("stloc", "stloc.s")) {
            $variableIndex = if ($name -match '^stloc\.([0-3])$') { [int]$Matches[1] } else { [int]$instruction["operand"] }
            if ($variableIndex -ge $localValues.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_LOCAL_INDEX_REFUSED" }
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            Assert-MrieRawAbstractAssignable -Expected ([string]$localValues[$variableIndex]["type"]) -Actual $value -Context $name
            $localValues = @($localValues)
            $localValues[$variableIndex] = $value
        }
        elseif ($name -in @("ldloca", "ldloca.s")) {
            $variableIndex = [int]$instruction["operand"]
            if ($variableIndex -ge $localValues.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_LOCAL_INDEX_REFUSED" }
            $stack.Add((New-MrieRawAbstractValue -Type ("BYREF<" + [string]$localValues[$variableIndex]["type"] + ">") -Origin "LOCAL_ADDRESS" -Identity ([string]$variableIndex)))
        }
        elseif ($name -ceq "ldnull") { $stack.Add((New-MrieRawAbstractValue -Type "NULL" -Origin "NULL")) }
        elseif ($name -ceq "ldstr") {
            if ($CallerToken -ne $probeToken) { Throw-MrieRawVerifierFault -Code "CANONICAL_LITERAL_OUTSIDE_PROBE_REFUSED" }
            $literal = Get-MrieRawUserString -Heaps $Heaps -Token ([uint32]$instruction["operand"]) -Context "typed_il.ldstr"
            $null = $NativeState["used_user_strings"].Add($literal)
            $stack.Add((New-MrieRawAbstractValue -Type "STRING" -Origin "CANONICAL_LITERAL" -Bound ([int64]$literal.Length) -Identity $literal))
        }
        elseif ($name -match '^ldc\.i4\.([0-8])$') { $stack.Add((New-MrieRawAbstractValue -Type "I4" -Origin "CONSTANT" -HasConstant $true -Constant ([int64]$Matches[1]))) }
        elseif ($name -ceq "ldc.i4.m1") { $stack.Add((New-MrieRawAbstractValue -Type "I4" -Origin "CONSTANT" -HasConstant $true -Constant -1)) }
        elseif ($name -in @("ldc.i4", "ldc.i4.s")) { $stack.Add((New-MrieRawAbstractValue -Type "I4" -Origin "CONSTANT" -HasConstant $true -Constant ([int64]$instruction["operand"]))) }
        elseif ($name -ceq "ldc.i8") { $stack.Add((New-MrieRawAbstractValue -Type "I8" -Origin "CONSTANT_I8_HEX" -Identity ([string]$instruction["operand"]))) }
        elseif ($name -in @("ldc.r4", "ldc.r8")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FLOAT_CONSTANT_REFUSED" }
        elseif ($name -ceq "dup") {
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $stack.Add($value); $stack.Add($value)
        }
        elseif ($name -ceq "pop") {
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if (Test-MrieRawSecurityAbstractValue -Value $value) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_DISCARDED_UNGATED" }
        }
        elseif ($name -ceq "newarr") {
            $length = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if (Test-MrieRawSecurityAbstractValue -Value $length) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_ARRAY_LENGTH_REFUSED" }
            if (-not [bool]$length["has_constant"] -or [int64]$length["constant"] -le 0 -or [int64]$length["constant"] -gt 65536) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARRAY_LENGTH_NOT_BOUNDED_CONSTANT" }
            $elementType = Get-MrieRawTypeKeyFromToken -Token ([uint32]$instruction["operand"]) -TableData $TableData -Heaps $Heaps
            $arrayId = "ARRAY:{0:X8}:{1}" -f $CallerToken, $offset
            if ($NativeState["arrays"].Contains($arrayId)) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARRAY_IDENTITY_COLLISION" }
            [int64]$newAggregate = [int64]$NativeState["aggregate_array_elements"] + [int64]$length["constant"]
            if ($newAggregate -gt 524288) { Throw-MrieRawVerifierFault -Code "TYPED_IL_AGGREGATE_ARRAY_ELEMENT_BOUND_REFUSED" }
            $NativeState["aggregate_array_elements"] = $newAggregate
            $NativeState["arrays"].Add($arrayId, [ordered]@{ bound = [int64]$length["constant"]; element_type = $elementType; native_writer = ""; native_writer_identity = "" })
            $stack.Add((New-MrieRawAbstractValue -Type ("SZARRAY<" + $elementType + ">") -Origin "ARRAY" -Bound ([int64]$length["constant"]) -Identity $arrayId))
        }
        elseif ($name -ceq "ldlen") {
            $array = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ([string]$array["type"] -notlike 'SZARRAY<*') { Throw-MrieRawVerifierFault -Code "TYPED_IL_LDLEN_NONARRAY_REFUSED" }
            $stack.Add((New-MrieRawAbstractValue -Type "I" -Origin "ARRAY_LENGTH" -HasConstant ([int64]$array["bound"] -ge 0) -Constant ([int64]$array["bound"])))
        }
        elseif ($name -match '^ldelem\.' -or $name -ceq "ldelem") {
            if ($name -in @("ldelem.r4", "ldelem.r8")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FLOAT_ARRAY_OPERATION_REFUSED" }
            $indexValue = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if (Test-MrieRawSecurityAbstractValue -Value $indexValue) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_ARRAY_INDEX_REFUSED" }
            Assert-MrieRawAbstractAssignable -Expected "I4" -Actual $indexValue -Context $name
            $array = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ([string]$array["type"] -notmatch '^SZARRAY<(.+)>$') { Throw-MrieRawVerifierFault -Code "TYPED_IL_LDELEM_NONARRAY_REFUSED" }
            $arrayElement = $Matches[1]
            $elementAccepted = switch -CaseSensitive ($name) {
                "ldelem.i1" { $arrayElement -ceq "I1" }
                "ldelem.u1" { $arrayElement -in @("U1", "BOOLEAN") }
                "ldelem.i2" { $arrayElement -ceq "I2" }
                "ldelem.u2" { $arrayElement -in @("U2", "CHAR") }
                "ldelem.i4" { $arrayElement -ceq "I4" }
                "ldelem.u4" { $arrayElement -ceq "U4" }
                "ldelem.i8" { $arrayElement -in @("I8", "U8") }
                "ldelem.i" { $arrayElement -in @("I", "U") }
                "ldelem.ref" { $arrayElement -ceq "OBJECT" -or $arrayElement -ceq "STRING" -or $arrayElement -like "CLASS:*" -or $arrayElement -like "SZARRAY<*" }
                "ldelem" { $arrayElement -ceq (Get-MrieRawTypeKeyFromToken -Token ([uint32]$instruction["operand"]) -TableData $TableData -Heaps $Heaps) }
                default { $false }
            }
            if (-not $elementAccepted) { Throw-MrieRawVerifierFault -Code "TYPED_IL_LDELEM_EXACT_ELEMENT_TYPE_REFUSED" -Detail ($name + "|" + $arrayElement) }
            $stack.Add((New-MrieRawAbstractValue -Type $arrayElement -Origin "ARRAY_ELEMENT" -Identity ([string]$array["identity"])))
        }
        elseif ($name -match '^stelem\.' -or $name -ceq "stelem") {
            Throw-MrieRawVerifierFault -Code "ALL_MANAGED_ARRAY_ELEMENT_MUTATION_REFUSED" -Detail $name
        }
        elseif ($name -in @("box", "unbox.any", "castclass", "isinst")) {
            $targetType = Get-MrieRawTypeKeyFromToken -Token ([uint32]$instruction["operand"]) -TableData $TableData -Heaps $Heaps
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if (Test-MrieRawSecurityAbstractValue -Value $value) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_TYPE_TRANSFORMATION_REFUSED" }
            if ($name -ceq "box") { Assert-MrieRawAbstractAssignable -Expected $targetType -Actual $value -Context $name; $stack.Add((New-MrieRawAbstractValue -Type "OBJECT" -Origin "BOXED")) }
            elseif ($name -ceq "unbox.any") { if ([string]$value["type"] -notin @("OBJECT", "NULL") -and [string]$value["type"] -notlike 'CLASS:*') { Throw-MrieRawVerifierFault -Code "TYPED_IL_UNBOX_SOURCE_REFUSED" }; $stack.Add((New-MrieRawAbstractValue -Type $targetType -Origin "UNBOXED")) }
            else { if ([string]$value["type"] -notin @("OBJECT", "STRING", "NULL") -and [string]$value["type"] -notlike 'CLASS:*') { Throw-MrieRawVerifierFault -Code "TYPED_IL_CAST_SOURCE_REFUSED" }; $stack.Add((New-MrieRawAbstractValue -Type $targetType -Origin "CAST_RESULT")) }
        }
        elseif ($name -in @("ldfld", "stfld")) {
            $token = [uint32]$instruction["operand"]
            $fieldSignature = $Semantics["field_signatures"][[string]$token]
            if ($null -eq $fieldSignature) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FIELD_SIGNATURE_UNRESOLVED" }
            $fieldType = ConvertTo-MrieRawStackTypeKey -Type $fieldSignature -TableData $TableData -Heaps $Heaps
            $fieldRid = [int64]($token -band 0x00FFFFFF)
            if (($token -shr 24) -ne 4 -or $fieldRid -le 0 -or $fieldRid -gt @($Semantics["field_owners"]).Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FIELD_TOKEN_REFUSED" }
            $ownerToken = Get-MrieRawMetadataToken -Table 2 -Rid ([int64]@($Semantics["field_owners"])[[int]$fieldRid - 1])
            $ownerType = Get-MrieRawTypeKeyFromToken -Token $ownerToken -TableData $TableData -Heaps $Heaps
            if ($name -ceq "stfld") {
                $fieldValue = Pop-MrieRawAbstractValue -Stack $stack -Context $name
                if (Test-MrieRawSecurityAbstractValue -Value $fieldValue) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_FIELD_STORAGE_REFUSED" }
                Assert-MrieRawAbstractAssignable -Expected $fieldType -Actual $fieldValue -Context $name
            }
            $receiver = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if (-not (Test-MrieRawAbstractAssignable -Expected $ownerType -Actual $receiver) -and [string]$receiver["type"] -cne ("BYREF<" + $ownerType + ">")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FIELD_RECEIVER_REFUSED" }
            if ($name -ceq "ldfld") { $stack.Add((New-MrieRawAbstractValue -Type $fieldType -Origin "FIELD_VALUE" -Identity ([string]$token))) }
        }
        elseif ($name -ceq "initobj") {
            $targetType = Get-MrieRawTypeKeyFromToken -Token ([uint32]$instruction["operand"]) -TableData $TableData -Heaps $Heaps
            $address = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ([string]$address["type"] -cne ("BYREF<" + $targetType + ">")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_INITOBJ_TARGET_REFUSED" }
        }
        elseif ($name -in @("call", "callvirt", "newobj")) {
            $token = [uint32]$instruction["operand"]
            $signature = Get-MrieRawIlCallSignature -Token $token -Semantics $Semantics
            $parameterValues = [object[]]::new([int][int64]$signature["parameter_count"])
            for ($parameterIndex = [int][int64]$signature["parameter_count"] - 1; $parameterIndex -ge 0; $parameterIndex -= 1) {
                $parameterValue = Pop-MrieRawAbstractValue -Stack $stack -Context $name
                $expectedType = ConvertTo-MrieRawStackTypeKey -Type $signature["parameters"][$parameterIndex] -TableData $TableData -Heaps $Heaps
                Assert-MrieRawAbstractAssignable -Expected $expectedType -Actual $parameterValue -Context ($name + ".parameter[" + [string]$parameterIndex + "]")
                $parameterValues[$parameterIndex] = $parameterValue
            }
            $tokenTable = [int]($token -shr 24)
            $memberName = ""
            $declaringType = ""
            if ($tokenTable -eq 10) {
                $memberRow = @($TableData["tables"]["10"])[[int]($token -band 0x00FFFFFF) - 1]
                $memberName = Get-MrieRawMetadataString -Heaps $Heaps -Index ([int64]$memberRow["Name"]) -Context "typed_il.member_name"
                $parentToken = Get-MrieRawTokenFromCodedValue -Value $memberRow["Class"]
                $declaringType = Get-MrieRawTypeKeyFromToken -Token $parentToken -TableData $TableData -Heaps $Heaps
            }
            foreach ($parameterValue in $parameterValues) {
                if ([string]$parameterValue["type"] -like "SZARRAY<*") {
                    $isExactPInvokeArray = ($tokenTable -eq 6 -and $Semantics["pinvoke_names_by_token"].Contains([string]$token))
                    $isExactStringArrayRead = ($name -ceq "newobj" -and $declaringType -ceq "STRING" -and $memberName -ceq ".ctor")
                    $isExactBitConverterArrayRead = ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.BitConverter" -and $memberName -in @("ToUInt64", "ToString"))
                    if (-not $isExactPInvokeArray -and -not $isExactStringArrayRead -and -not $isExactBitConverterArrayRead) {
                        Throw-MrieRawVerifierFault -Code "MANAGED_ARRAY_ARGUMENT_CONSUMER_REFUSED" -Detail ($declaringType + "::" + $memberName)
                    }
                }
            }
            for ($parameterIndex = 0; $parameterIndex -lt $parameterValues.Count; $parameterIndex += 1) {
                $parameterOrigin = [string]$parameterValues[$parameterIndex]["origin"]
                if (Test-MrieRawSecurityAbstractValue -Value $parameterValues[$parameterIndex]) {
                    $isExactFinalPathLength = (
                        $name -ceq "newobj" -and $declaringType -ceq "STRING" -and $memberName -ceq ".ctor" -and
                        $parameterValues.Count -eq 3 -and $parameterIndex -eq 2 -and $parameterOrigin -ceq "NATIVE_STATUS" -and
                        ([string]$parameterValues[$parameterIndex]["identity"]).StartsWith("GetFinalPathNameByHandleW#", [StringComparison]::Ordinal)
                    )
                    if (-not $isExactFinalPathLength) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_MANAGED_CALL_ARGUMENT_REFUSED" }
                }
            }
            $receiver = $null
            if ($name -cne "newobj" -and [bool]$signature["has_this"]) {
                $receiver = Pop-MrieRawAbstractValue -Stack $stack -Context $name
                if (-not (Test-MrieRawAbstractAssignable -Expected $declaringType -Actual $receiver) -and [string]$receiver["type"] -cne ("BYREF<" + $declaringType + ">")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_CALL_RECEIVER_REFUSED" -Detail $memberName }
                if ([string]$receiver["type"] -like "SZARRAY<*") { Throw-MrieRawVerifierFault -Code "MANAGED_ARRAY_RECEIVER_REFUSED" }
            }
            elseif ($name -ceq "callvirt" -and -not [bool]$signature["has_this"]) { Throw-MrieRawVerifierFault -Code "TYPED_IL_CALLVIRT_STATIC_REFUSED" }
            $returnType = ConvertTo-MrieRawStackTypeKey -Type $signature["return_type"] -TableData $TableData -Heaps $Heaps
            if ($tokenTable -eq 6 -and $Semantics["pinvoke_names_by_token"].Contains([string]$token)) {
                if ($CallerToken -ne $probeToken) { Throw-MrieRawVerifierFault -Code "PINVOKE_CALL_OUTSIDE_SOLE_PROBE_REFUSED" }
                if ($mustRefuse) { Throw-MrieRawVerifierFault -Code "PINVOKE_CALL_ON_SECURITY_REJECTED_PATH" }
                $nativeValue = Assert-MrieRawTypedNativeCall -NativeName ([string]$Semantics["pinvoke_names_by_token"][[string]$token]) -Values $parameterValues -NativeState $NativeState -IsPe32Plus $IsPe32Plus -InstructionOffset $offset
                $nativePhase = Move-MrieRawNativePhaseForCall -Phase $nativePhase -Identity ([string]$nativeValue["identity"])
                if ($returnType -ceq "VOID") { Throw-MrieRawVerifierFault -Code "PINVOKE_VOID_RETURN_REFUSED" }
                Assert-MrieRawAbstractAssignable -Expected $returnType -Actual $nativeValue -Context "pinvoke.return"
                $stack.Add($nativeValue)
            }
            elseif ($name -ceq "newobj") {
                if ($tokenTable -ne 10 -or $memberName -cne ".ctor") { Throw-MrieRawVerifierFault -Code "TYPED_IL_NEWOBJ_TARGET_REFUSED" }
                if ($declaringType -ceq "CLASS:System.Text.StringBuilder") {
                    if ($CallerToken -ne $probeToken) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_OUTSIDE_PROBE_REFUSED" }
                    $capacity = if ($parameterValues.Count -eq 0) { 16 } elseif ($parameterValues.Count -eq 1 -and (Test-MrieRawExactAbstractConstant -Value $parameterValues[0] -Expected ([int64]$parameterValues[0]["constant"]))) { [int64]$parameterValues[0]["constant"] } else { -1 }
                    if ($capacity -ne 32957) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_CAPACITY_REFUSED" }
                    if ($builderStates.Count -ne 0) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_CARDINALITY_REFUSED" }
                    $builderId = "BUILDER:{0:X8}:{1}" -f $CallerToken, $offset
                    if (
                        -not $NativeState["result_builder_constructor_ids"].Contains($builderId) -and
                        $NativeState["result_builder_constructor_ids"].Count -ge 1
                    ) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_GLOBAL_CARDINALITY_REFUSED" }
                    $null = $NativeState["result_builder_constructor_ids"].Add($builderId)
                    if ($builderStates.Contains($builderId)) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_IDENTITY_COLLISION" }
                    $builderStates.Add($builderId, [ordered]@{
                            append_offsets = [Collections.Generic.List[int64]]::new(13)
                            capacity = [int64]$capacity
                            parts = [Collections.Generic.List[string]]::new(13)
                        })
                    $stack.Add((New-MrieRawAbstractValue -Type $declaringType -Origin "RESULT_BUILDER" -Bound $capacity -Identity $builderId))
                }
                elseif (
                    $declaringType -ceq "STRING" -and $parameterValues.Count -in @(1, 3) -and
                    [string]$parameterValues[0]["type"] -ceq "SZARRAY<CHAR>" -and
                    ($parameterValues.Count -eq 1 -or (
                        (Test-MrieRawExactAbstractConstant -Value $parameterValues[1] -Expected 0) -and
                        [string]$parameterValues[2]["origin"] -ceq "NATIVE_STATUS" -and
                        ([string]$parameterValues[2]["identity"]).StartsWith("GetFinalPathNameByHandleW#", [StringComparison]::Ordinal)
                    ))
                ) {
                    $arrayRecord = $NativeState["arrays"][[string]$parameterValues[0]["identity"]]
                    $isHandlePath = ($null -ne $arrayRecord -and [string]$arrayRecord["native_writer"] -ceq "GetFinalPathNameByHandleW")
                    if ($isHandlePath) {
                        $writerIdentity = [string]$arrayRecord["native_writer_identity"]
                        if (
                            $parameterValues.Count -ne 3 -or [string]$parameterValues[2]["identity"] -cne $writerIdentity -or
                            -not $securityFacts.Contains($writerIdentity + "|ZERO") -or -not $securityFacts.Contains($writerIdentity + "|BOUND")
                        ) { Throw-MrieRawVerifierFault -Code "HANDLE_PATH_STRING_CONSTRUCTION_BEFORE_EXACT_LENGTH_GUARDS_REFUSED" }
                    }
                    $origin = if ($isHandlePath) { "HANDLE_PATH" } else { "STRING_FROM_ARRAY" }
                    $stack.Add((New-MrieRawAbstractValue -Type "STRING" -Origin $origin -Bound ([int64]$parameterValues[0]["bound"]) -Identity ([string]$parameterValues[0]["identity"])))
                }
                else { $stack.Add((New-MrieRawAbstractValue -Type $declaringType -Origin "NEW_OBJECT" -Identity ([string]$token))) }
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.Text.StringBuilder" -and $memberName -ceq "Append") {
                if ($null -eq $receiver -or [string]$receiver["origin"] -cne "RESULT_BUILDER" -or -not $builderStates.Contains([string]$receiver["identity"])) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_RECEIVER_REFUSED" }
                if ($CallerToken -ne $probeToken -or $parameterValues.Count -ne 1) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_SHAPE_REFUSED" }
                $builderRecord = $builderStates[[string]$receiver["identity"]]
                [int64]$appendCount = [int64]$builderRecord["parts"].Count + 1
                if ($appendCount -gt 13) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_BOUND_REFUSED" }
                $part = $parameterValues[0]
                $partKey = switch -CaseSensitive ([string]$part["origin"]) {
                    "CANONICAL_LITERAL" { "LITERAL:" + [string]$part["identity"] }
                    "FILE_ID_128_HEX" { "FILE_ID_128_HEX" }
                    "HANDLE_PATH" { "HANDLE_PATH" }
                    "VOLUME_SERIAL_HEX" { "VOLUME_SERIAL_HEX" }
                    default { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_VALUE_REFUSED" }
                }
                $builderRecord["parts"].Add($partKey)
                $builderRecord["append_offsets"].Add($offset)
                $stack.Add($receiver)
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.Text.StringBuilder" -and $memberName -ceq "ToString") {
                if ($null -eq $receiver -or [string]$receiver["origin"] -cne "RESULT_BUILDER" -or -not $builderStates.Contains([string]$receiver["identity"])) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_TOSTRING_RECEIVER_REFUSED" }
                $builderRecord = $builderStates[[string]$receiver["identity"]]
                $appendCount = [int64]$builderRecord["parts"].Count
                $expectedParts = @(
                    "LITERAL:alternate_short_name=", "LITERAL:ABSENT", "LITERAL:`nextended_attributes=", "LITERAL:ABSENT",
                    "LITERAL:`nfile_id_128=", "FILE_ID_128_HEX", "LITERAL:`nfinal_handle_path=", "HANDLE_PATH",
                    "LITERAL:`nobject_id=", "LITERAL:ABSENT", "LITERAL:`nvolume_serial=", "VOLUME_SERIAL_HEX", "LITERAL:`n"
                )
                $observedParts = @($builderRecord["parts"])
                if ($appendCount -ne 13 -or $observedParts.Count -ne $expectedParts.Count) { Throw-MrieRawVerifierFault -Code "CANONICAL_RESULT_FIELD_APPEND_COUNT_REFUSED" }
                for ($partIndex = 0; $partIndex -lt $expectedParts.Count; $partIndex += 1) {
                    if ([string]$observedParts[$partIndex] -cne [string]$expectedParts[$partIndex]) { Throw-MrieRawVerifierFault -Code "CANONICAL_RESULT_FIELD_ORDER_OR_VALUE_REFUSED" }
                }
                $stack.Add((New-MrieRawAbstractValue -Type "STRING" -Origin "CANONICAL_RESULT" -Bound 32957 -Identity ([string]$receiver["identity"])))
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.BitConverter" -and $memberName -ceq "ToUInt64") {
                $arrayRecord = $NativeState["arrays"][[string]$parameterValues[0]["identity"]]
                if ($null -eq $arrayRecord -or [string]$arrayRecord["native_writer"] -cne "GetFileInformationByHandleEx" -or -not $securityFacts.Contains(([string]$arrayRecord["native_writer_identity"] + "|BOOL")) -or -not [bool]$parameterValues[1]["has_constant"] -or [int64]$parameterValues[1]["constant"] -notin @(0, 8, 16)) { Throw-MrieRawVerifierFault -Code "FILE_ID_SEGMENT_EXTRACTION_REFUSED" }
                $stack.Add((New-MrieRawAbstractValue -Type "U8" -Origin "BUFFER_SEGMENT" -Identity ([string]$parameterValues[0]["identity"] + "@" + [string][int64]$parameterValues[1]["constant"])))
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.BitConverter" -and $memberName -ceq "ToString") {
                $arrayRecord = $NativeState["arrays"][[string]$parameterValues[0]["identity"]]
                if ($null -eq $arrayRecord -or [string]$arrayRecord["native_writer"] -cne "GetFileInformationByHandleEx" -or -not $securityFacts.Contains(([string]$arrayRecord["native_writer_identity"] + "|BOOL")) -or [int64]$arrayRecord["bound"] -ne 24 -or $parameterValues.Count -ne 3) {
                    Throw-MrieRawVerifierFault -Code "HEX_SOURCE_ARRAY_UNPROVED"
                }
                if ((Test-MrieRawExactAbstractConstant -Value $parameterValues[1] -Expected 8) -and (Test-MrieRawExactAbstractConstant -Value $parameterValues[2] -Expected 16)) {
                    $stack.Add((New-MrieRawAbstractValue -Type "STRING" -Origin "FILE_ID_128_HEX" -Bound 47 -Identity ([string]$parameterValues[0]["identity"])))
                }
                elseif ((Test-MrieRawExactAbstractConstant -Value $parameterValues[1] -Expected 0) -and (Test-MrieRawExactAbstractConstant -Value $parameterValues[2] -Expected 8)) {
                    $stack.Add((New-MrieRawAbstractValue -Type "STRING" -Origin "VOLUME_SERIAL_HEX" -Bound 23 -Identity ([string]$parameterValues[0]["identity"])))
                }
                else { Throw-MrieRawVerifierFault -Code "HEX_SOURCE_OFFSET_OR_LENGTH_REFUSED" }
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "CLASS:System.Runtime.InteropServices.Marshal" -and $memberName -ceq "GetLastWin32Error") {
                if (
                    $CallerToken -ne $probeToken -or $parameterValues.Count -ne 0 -or $mustRefuse -or
                    [int64]$NativeState["counts"]["DeviceIoControl"] -ne 1 -or
                    [int64]$NativeState["last_error_reads"] -ne 0 -or
                    [int64]$NativeState["device_io_call_offset"] -lt 0 -or
                    $lastCallOffset -ne [int64]$NativeState["device_io_call_offset"]
                ) {
                    Throw-MrieRawVerifierFault -Code "DEVICE_IO_LAST_ERROR_READ_REFUSED"
                }
                $nativePhase = Move-MrieRawNativePhaseForLastErrorRead -Phase $nativePhase
                $NativeState["last_error_reads"] = [int64]1
                $stack.Add((New-MrieRawAbstractValue -Type "I4" -Origin "WIN32_LAST_ERROR" -Identity "DeviceIoControl#1"))
            }
            elseif ($tokenTable -eq 10 -and $declaringType -ceq "STRING" -and $memberName -ceq "Equals") {
                if (
                    $parameterValues.Count -eq 3 -and
                    [string]$parameterValues[0]["origin"] -ceq "HANDLE_PATH" -and
                    [string]$parameterValues[1]["origin"] -ceq "HANDLE_PATH" -and
                    [string]$parameterValues[0]["identity"] -cne [string]$parameterValues[1]["identity"] -and
                    (Test-MrieRawExactAbstractConstant -Value $parameterValues[2] -Expected 4)
                ) {
                    $stack.Add((New-MrieRawAbstractValue -Type "BOOLEAN" -Origin "SECURITY_GUARD" -HasConstant $true -Constant 1 -Identity "FINAL_PATH"))
                }
                else { Throw-MrieRawVerifierFault -Code "FINAL_PATH_ORDINAL_COMPARISON_REFUSED" }
            }
            elseif ($returnType -cne "VOID") {
                $origin = if ($returnType -ceq "STRING") { "MANAGED_STRING_RESULT" } else { "MANAGED_CALL_RESULT" }
                $stack.Add((New-MrieRawAbstractValue -Type $returnType -Origin $origin -Identity ([string]$token)))
            }
            $lastCallOffset = $offset
        }
        elseif ($name -in @("ceq", "cgt", "cgt.un", "clt", "clt.un")) {
            $right = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $left = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $guardFact = ""
            [int64]$guardAcceptedTruth = -1
            foreach ($orientation in @(0, 1)) {
                $candidate = if ($orientation -eq 0) { $left } else { $right }
                $other = if ($orientation -eq 0) { $right } else { $left }
                if ([string]$candidate["origin"] -ceq "NATIVE_STATUS" -and [string]$other["origin"] -ceq "CONSTANT" -and [bool]$other["has_constant"]) {
                    $nativeName = ([string]$candidate["identity"]).Split('#')[0]
                    $label = Get-MrieRawNativeNormalizationLabel -NativeName $nativeName -Constant ([int64]$other["constant"])
                    if ([string]::IsNullOrEmpty($label)) { Throw-MrieRawVerifierFault -Code "NATIVE_STATUS_COMPARISON_CONSTANT_REFUSED" -Detail $nativeName }
                    if ($label -ceq "BOUND") {
                        if ($name -cne "clt.un" -or $orientation -ne 0) { Throw-MrieRawVerifierFault -Code "NATIVE_BOUND_EXACT_CLT_UN_REQUIRED" -Detail $nativeName }
                        $guardAcceptedTruth = 1
                    }
                    else {
                        if ($name -cne "ceq") { Throw-MrieRawVerifierFault -Code "NATIVE_STATUS_EXACT_EQUALITY_REQUIRED" -Detail ($nativeName + "|" + $label) }
                        $guardAcceptedTruth = if ($label -in @("ZERO", "SUCCESS")) { 0 } else { 1 }
                    }
                    $guardFact = [string]$candidate["identity"] + "|" + $label
                }
                elseif ([string]$candidate["origin"] -ceq "WIN32_LAST_ERROR" -and [string]$other["origin"] -ceq "CONSTANT" -and [bool]$other["has_constant"]) {
                    if ($name -cne "ceq" -or [int64]$other["constant"] -ne 2 -or [string]$candidate["identity"] -cne "DeviceIoControl#1") { Throw-MrieRawVerifierFault -Code "DEVICE_IO_LAST_ERROR_CONSTANT_REFUSED" }
                    $guardFact = "DeviceIoControl#1|ERROR_FILE_NOT_FOUND"
                    $guardAcceptedTruth = 1
                }
            }
            if ([string]$left["origin"] -ceq "BUFFER_SEGMENT" -or [string]$right["origin"] -ceq "BUFFER_SEGMENT") {
                if ($name -cne "ceq" -or [string]$left["origin"] -cne "BUFFER_SEGMENT" -or [string]$right["origin"] -cne "BUFFER_SEGMENT") { Throw-MrieRawVerifierFault -Code "REPEATED_FILE_ID_EXACT_EQUALITY_REQUIRED" }
                $leftParts = ([string]$left["identity"]).Split('@'); $rightParts = ([string]$right["identity"]).Split('@')
                if ($leftParts.Count -ne 2 -or $rightParts.Count -ne 2 -or $leftParts[0] -ceq $rightParts[0] -or $leftParts[1] -cne $rightParts[1] -or $leftParts[1] -notin @("0", "8", "16")) { Throw-MrieRawVerifierFault -Code "REPEATED_FILE_ID_COMPARISON_SHAPE_REFUSED" }
                $guardFact = "FILE_ID:" + $leftParts[1]
                $guardAcceptedTruth = 1
            }
            $securityOperandPresent = [string]$left["origin"] -in @("NATIVE_STATUS", "WIN32_LAST_ERROR", "BUFFER_SEGMENT", "SECURITY_GUARD") -or [string]$right["origin"] -in @("NATIVE_STATUS", "WIN32_LAST_ERROR", "BUFFER_SEGMENT", "SECURITY_GUARD")
            if ($securityOperandPresent -and [string]::IsNullOrEmpty($guardFact)) { Throw-MrieRawVerifierFault -Code "SECURITY_COMPARISON_NOT_EXACTLY_PROVED" }
            if (-not [string]::IsNullOrEmpty($guardFact)) {
                $stack.Add((New-MrieRawAbstractValue -Type "BOOLEAN" -Origin "SECURITY_GUARD" -HasConstant $true -Constant $guardAcceptedTruth -Identity $guardFact))
            }
            else {
                Assert-MrieRawAbstractAssignable -Expected ([string]$left["type"]) -Actual $right -Context $name
                $stack.Add((New-MrieRawAbstractValue -Type "BOOLEAN" -Origin "COMPARISON_RESULT"))
            }
        }
        elseif ($name -match '^(beq|bne\.un|bge|bge\.un|bgt|bgt\.un|ble|ble\.un|blt|blt\.un)(\.s)?$') {
            $right = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $left = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $comparisonIsEquality = $name -in @("beq", "beq.s")
            $comparisonIsInequality = $name -in @("bne.un", "bne.un.s")
            [int64]$acceptedComparisonTruth = -1
            foreach ($orientation in @(0, 1)) {
                $candidate = if ($orientation -eq 0) { $left } else { $right }
                $other = if ($orientation -eq 0) { $right } else { $left }
                if ([string]$candidate["origin"] -ceq "NATIVE_STATUS" -and [string]$other["origin"] -ceq "CONSTANT" -and [bool]$other["has_constant"]) {
                    $nativeName = ([string]$candidate["identity"]).Split('#')[0]
                    $label = Get-MrieRawNativeNormalizationLabel -NativeName $nativeName -Constant ([int64]$other["constant"])
                    if ([string]::IsNullOrEmpty($label) -or $label -ceq "BOUND" -or (-not $comparisonIsEquality -and -not $comparisonIsInequality)) { Throw-MrieRawVerifierFault -Code "NATIVE_STATUS_DIRECT_BRANCH_EQUALITY_REFUSED" -Detail $nativeName }
                    $securityBranchFact = [string]$candidate["identity"] + "|" + $label
                    $acceptedComparisonTruth = if ($label -in @("ZERO", "SUCCESS")) { 0 } else { 1 }
                }
                elseif ([string]$candidate["origin"] -ceq "WIN32_LAST_ERROR" -and [string]$other["origin"] -ceq "CONSTANT" -and [bool]$other["has_constant"]) {
                    if ([int64]$other["constant"] -ne 2 -or [string]$candidate["identity"] -cne "DeviceIoControl#1" -or (-not $comparisonIsEquality -and -not $comparisonIsInequality)) { Throw-MrieRawVerifierFault -Code "DEVICE_IO_LAST_ERROR_DIRECT_BRANCH_REFUSED" }
                    $securityBranchFact = "DeviceIoControl#1|ERROR_FILE_NOT_FOUND"
                    $acceptedComparisonTruth = 1
                }
            }
            if ([string]$left["origin"] -ceq "BUFFER_SEGMENT" -or [string]$right["origin"] -ceq "BUFFER_SEGMENT") {
                if ((-not $comparisonIsEquality -and -not $comparisonIsInequality) -or [string]$left["origin"] -cne "BUFFER_SEGMENT" -or [string]$right["origin"] -cne "BUFFER_SEGMENT") { Throw-MrieRawVerifierFault -Code "REPEATED_FILE_ID_DIRECT_BRANCH_EQUALITY_REFUSED" }
                $leftParts = ([string]$left["identity"]).Split('@'); $rightParts = ([string]$right["identity"]).Split('@')
                if ($leftParts.Count -ne 2 -or $rightParts.Count -ne 2 -or $leftParts[0] -ceq $rightParts[0] -or $leftParts[1] -cne $rightParts[1] -or $leftParts[1] -notin @("0", "8", "16")) { Throw-MrieRawVerifierFault -Code "REPEATED_FILE_ID_COMPARISON_SHAPE_REFUSED" }
                $securityBranchFact = "FILE_ID:" + $leftParts[1]
                $acceptedComparisonTruth = 1
            }
            $securityOperandPresent = [string]$left["origin"] -in @("NATIVE_STATUS", "WIN32_LAST_ERROR", "BUFFER_SEGMENT", "SECURITY_GUARD") -or [string]$right["origin"] -in @("NATIVE_STATUS", "WIN32_LAST_ERROR", "BUFFER_SEGMENT", "SECURITY_GUARD")
            if ($securityOperandPresent -and [string]::IsNullOrEmpty($securityBranchFact)) { Throw-MrieRawVerifierFault -Code "SECURITY_DIRECT_BRANCH_NOT_EXACTLY_PROVED" }
            if (-not [string]::IsNullOrEmpty($securityBranchFact)) {
                $targetComparisonTruth = if ($comparisonIsEquality) { 1 } else { 0 }
                $securityAcceptedOnTarget = ($targetComparisonTruth -eq $acceptedComparisonTruth)
            }
            else { Assert-MrieRawAbstractAssignable -Expected ([string]$left["type"]) -Actual $right -Context $name }
        }
        elseif ($name -in @("brtrue", "brtrue.s", "brfalse", "brfalse.s")) {
            $condition = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $targetTruth = $name -in @("brtrue", "brtrue.s")
            if ([string]$condition["origin"] -ceq "NATIVE_STATUS") {
                $nativeName = ([string]$condition["identity"]).Split('#')[0]
                $label = if ($nativeName -in @("GetFileInformationByHandleEx", "DeviceIoControl")) { "BOOL" } elseif ($nativeName -ceq "GetFinalPathNameByHandleW") { "ZERO" } elseif ($nativeName -in @("NtQueryEaFile", "NtQueryInformationFile")) { "SUCCESS" } else { "" }
                if ([string]::IsNullOrEmpty($label)) { Throw-MrieRawVerifierFault -Code "NATIVE_STATUS_BRANCH_LABEL_REFUSED" }
                $securityBranchFact = [string]$condition["identity"] + "|" + $label
                $acceptedTruth = if ($nativeName -ceq "DeviceIoControl") { $false } else { $true }
                $securityAcceptedOnTarget = ($targetTruth -eq $acceptedTruth)
            }
            elseif ([string]$condition["origin"] -ceq "SECURITY_GUARD") {
                if (-not [bool]$condition["has_constant"] -or [int64]$condition["constant"] -notin @(0, 1)) { Throw-MrieRawVerifierFault -Code "SECURITY_GUARD_ACCEPTANCE_TRUTH_REFUSED" }
                $securityBranchFact = [string]$condition["identity"]
                $securityAcceptedOnTarget = ($targetTruth -eq ([int64]$condition["constant"] -eq 1))
            }
            elseif (Test-MrieRawSecurityAbstractValue -Value $condition) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_RAW_BRANCH_REFUSED" }
            elseif ([string]$condition["type"] -notin @("BOOLEAN", "I4", "I", "OBJECT", "STRING", "NULL") -and [string]$condition["type"] -notlike 'CLASS:*' -and [string]$condition["type"] -notlike 'SZARRAY<*') { Throw-MrieRawVerifierFault -Code "TYPED_IL_BRANCH_CONDITION_REFUSED" }
        }
        elseif ($name -ceq "switch") {
            $condition = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            Assert-MrieRawAbstractAssignable -Expected "I4" -Actual $condition -Context $name
            if (Test-MrieRawSecurityAbstractValue -Value $condition) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_SWITCH_REFUSED" }
        }
        elseif ($name -in @("add", "sub", "mul", "div", "div.un", "rem", "rem.un", "and", "or", "xor", "shl", "shr", "shr.un", "add.ovf", "add.ovf.un", "sub.ovf", "sub.ovf.un", "mul.ovf", "mul.ovf.un")) {
            $right = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $left = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ((Test-MrieRawSecurityAbstractValue -Value $left) -or (Test-MrieRawSecurityAbstractValue -Value $right)) { Throw-MrieRawVerifierFault -Code "SECURITY_RESULT_ARITHMETIC_REFUSED" }
            if ([string]$left["type"] -notin @("I4", "I8", "I") -or [string]$right["type"] -notin @("I4", "I8", "I")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARITHMETIC_TYPE_REFUSED" }
            $resultType = if ($name -in @("shl", "shr", "shr.un")) { [string]$left["type"] } elseif ([string]$left["type"] -ceq [string]$right["type"]) { [string]$left["type"] } else { Throw-MrieRawVerifierFault -Code "TYPED_IL_ARITHMETIC_TYPE_MISMATCH" }
            $stack.Add((New-MrieRawAbstractValue -Type $resultType -Origin "ARITHMETIC_RESULT"))
        }
        elseif ($name -in @("neg", "not")) {
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ((Test-MrieRawSecurityAbstractValue -Value $value) -or [string]$value["type"] -notin @("I4", "I8", "I")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_UNARY_TYPE_REFUSED" }
            $stack.Add((New-MrieRawAbstractValue -Type ([string]$value["type"]) -Origin "UNARY_RESULT"))
        }
        elseif ($name -match '^conv(\.ovf)?\.(i1|i2|i4|i8|u1|u2|u4|u8|i|u)(\.un)?$') {
            $value = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            $nativeGetFinalConversion = ([string]$value["origin"] -ceq "NATIVE_STATUS" -and ([string]$value["identity"]).StartsWith("GetFinalPathNameByHandleW#", [StringComparison]::Ordinal))
            if (((Test-MrieRawSecurityAbstractValue -Value $value) -and -not $nativeGetFinalConversion) -or [string]$value["type"] -notin @("BOOLEAN", "CHAR", "I1", "U1", "I2", "U2", "I4", "U4", "I8", "U8", "I", "U")) { Throw-MrieRawVerifierFault -Code "TYPED_IL_CONVERSION_SOURCE_REFUSED" }
            $target = switch -CaseSensitive ($Matches[2]) {
                "i1" { "I1" }
                "u1" { "U1" }
                "i2" { "I2" }
                "u2" { "U2" }
                "i4" { "I4" }
                "u4" { "U4" }
                "i8" { "I8" }
                "u8" { "U8" }
                "i" { "I" }
                "u" { "U" }
            }
            if ($nativeGetFinalConversion -and $target -notin @("I4", "U4")) { Throw-MrieRawVerifierFault -Code "GET_FINAL_PATH_STATUS_NARROWING_OR_WIDTH_CHANGE_REFUSED" }
            $origin = if ($nativeGetFinalConversion) { "NATIVE_STATUS" } else { "CONVERSION_RESULT" }
            $identity = if ($nativeGetFinalConversion) { [string]$value["identity"] } else { "" }
            $stack.Add((New-MrieRawAbstractValue -Type $target -Origin $origin -HasConstant ([bool]$value["has_constant"]) -Constant ([int64]$value["constant"]) -Identity $identity))
        }
        elseif ($name -in @("br", "br.s", "leave", "leave.s")) { $unconditional = $true }
        elseif ($name -ceq "ret") {
            if ($mustRefuse) { Throw-MrieRawVerifierFault -Code "SECURITY_REJECTED_PATH_REACHED_RETURN" }
            $returnType = ConvertTo-MrieRawStackTypeKey -Type $MethodSignature["return_type"] -TableData $TableData -Heaps $Heaps
            if ($returnType -cne "VOID") {
                $returnValue = Pop-MrieRawAbstractValue -Stack $stack -Context $name
                Assert-MrieRawAbstractAssignable -Expected $returnType -Actual $returnValue -Context "method.return"
                if ($CallerToken -eq $probeToken) {
                    if ($returnType -cne "STRING" -or [string]$returnValue["origin"] -cne "CANONICAL_RESULT" -or [int64]$returnValue["bound"] -ne 32957) { Throw-MrieRawVerifierFault -Code "PROBE_CANONICAL_BOUNDED_RETURN_SCHEMA_NOT_PROVED" }
                    if ($nativePhase -ne 24) { Throw-MrieRawVerifierFault -Code "PROBE_RETURN_NATIVE_PHASE_INCOMPLETE" }
                    $requiredSecurityFacts = @(Get-MrieRawRequiredSecurityFacts)
                    if ($securityFacts.Count -ne $requiredSecurityFacts.Count) { Throw-MrieRawVerifierFault -Code "PROBE_RETURN_SECURITY_FACT_COUNT_REFUSED" }
                    foreach ($requiredFact in $requiredSecurityFacts) {
                        if (-not $securityFacts.Contains($requiredFact)) { Throw-MrieRawVerifierFault -Code "PROBE_RETURN_SECURITY_FACT_MISSING" -Detail $requiredFact }
                    }
                    $returnBuilderId = [string]$returnValue["identity"]
                    if ($builderStates.Count -ne 1 -or -not $builderStates.Contains($returnBuilderId)) { Throw-MrieRawVerifierFault -Code "PROBE_RETURN_BUILDER_STATE_MISSING" }
                    $returnBuilder = $builderStates[$returnBuilderId]
                    if ([int64]$returnBuilder["capacity"] -ne 32957 -or $returnBuilder["parts"].Count -ne 13 -or $returnBuilder["append_offsets"].Count -ne 13) { Throw-MrieRawVerifierFault -Code "PROBE_RETURN_BUILDER_PATH_STATE_REFUSED" }
                    $NativeState["canonical_returns"] = [int64]$NativeState["canonical_returns"] + 1
                    $NativeState["successful_builder_count"] = [int64]$builderStates.Count
                    $NativeState["successful_builder_id"] = $returnBuilderId
                    $NativeState["successful_security_facts"] = Copy-MrieRawSecurityFacts -Facts $securityFacts
                    $NativeState["successful_builder_append_offsets"] = [Collections.Generic.List[int64]]::new(13)
                    foreach ($appendOffset in $returnBuilder["append_offsets"]) { $NativeState["successful_builder_append_offsets"].Add([int64]$appendOffset) }
                    $NativeState["probe_return_offsets"].Add($offset)
                }
            }
            $terminal = $true
        }
        elseif ($name -ceq "throw") {
            $exception = Pop-MrieRawAbstractValue -Stack $stack -Context $name
            if ([string]$exception["type"] -notlike 'CLASS:*' -and [string]$exception["type"] -ne "OBJECT") { Throw-MrieRawVerifierFault -Code "TYPED_IL_THROW_NONREFERENCE_REFUSED" }
            $terminal = $true
        }
        else { Throw-MrieRawVerifierFault -Code "TYPED_IL_OPCODE_SEMANTICS_UNPROVED" -Detail $name }

        if (-not [string]::IsNullOrEmpty($securityBranchFact)) {
            if ($securityBranchFact -notin @(Get-MrieRawRequiredSecurityFacts)) { Throw-MrieRawVerifierFault -Code "SECURITY_BRANCH_FACT_NOT_IN_FIXED_SET" -Detail $securityBranchFact }
            if ($securityBranchFact -ceq "FINAL_PATH" -or $securityBranchFact.StartsWith("FILE_ID:", [StringComparison]::Ordinal)) {
                $null = $NativeState["repeat_comparisons"].Add($securityBranchFact)
                Add-MrieRawOffsetEvidence -Map $NativeState["repeat_comparison_offsets"] -Key $securityBranchFact -Offset $offset
            }
            else {
                $separatorIndex = $securityBranchFact.LastIndexOf('|')
                if ($separatorIndex -le 0 -or $separatorIndex -ge ($securityBranchFact.Length - 1)) { Throw-MrieRawVerifierFault -Code "SECURITY_BRANCH_FACT_FORMAT_REFUSED" }
                Add-MrieRawNativeNormalization -NativeState $NativeState -Identity $securityBranchFact.Substring(0, $separatorIndex) -Label $securityBranchFact.Substring($separatorIndex + 1) -InstructionOffset $offset
            }
        }

        if ($terminal) {
            if ($stack.Count -ne 0) { Throw-MrieRawVerifierFault -Code "TYPED_IL_TERMINAL_STACK_NOT_EMPTY" }
            continue
        }
        $nextOffset = $offset + [int64]$instruction["length"]
        $branchTargets = @($instruction["branch_targets"])
        if (-not [string]::IsNullOrEmpty($securityBranchFact) -and $branchTargets.Count -ne 1) { Throw-MrieRawVerifierFault -Code "SECURITY_BRANCH_EXACT_SINGLE_TARGET_REQUIRED" }
        foreach ($targetValue in $branchTargets) {
            $targetFacts = Copy-MrieRawSecurityFacts -Facts $securityFacts
            $targetMustRefuse = $mustRefuse
            $targetNativePhase = $nativePhase
            if (-not [string]::IsNullOrEmpty($securityBranchFact) -and -not $mustRefuse) {
                if ($securityAcceptedOnTarget) {
                    $targetNativePhase = Move-MrieRawNativePhaseForFact -Phase $targetNativePhase -Fact $securityBranchFact
                    $null = $targetFacts.Add($securityBranchFact)
                }
                else { $targetMustRefuse = $true }
            }
            Add-MrieRawTypedPendingState -StateByOffset $stateByOffset -Pending $pending -EnqueueCount ([ref]$enqueueCount) -MaximumEnqueues $maximumEnqueues -Offset ([int64]$targetValue) -Stack $stack.ToArray() -Locals $localValues -SecurityFacts $targetFacts -MustRefuse $targetMustRefuse -Builders $builderStates -LastCallOffset $lastCallOffset -NativePhase $targetNativePhase
        }
        if (-not $unconditional) {
            if ($nextOffset -ge $CodeSize) { Throw-MrieRawVerifierFault -Code "TYPED_IL_FALLTHROUGH_PAST_METHOD_END" }
            $fallthroughFacts = Copy-MrieRawSecurityFacts -Facts $securityFacts
            $fallthroughMustRefuse = $mustRefuse
            $fallthroughNativePhase = $nativePhase
            if (-not [string]::IsNullOrEmpty($securityBranchFact) -and -not $mustRefuse) {
                if (-not $securityAcceptedOnTarget) {
                    $fallthroughNativePhase = Move-MrieRawNativePhaseForFact -Phase $fallthroughNativePhase -Fact $securityBranchFact
                    $null = $fallthroughFacts.Add($securityBranchFact)
                }
                else { $fallthroughMustRefuse = $true }
            }
            Add-MrieRawTypedPendingState -StateByOffset $stateByOffset -Pending $pending -EnqueueCount ([ref]$enqueueCount) -MaximumEnqueues $maximumEnqueues -Offset $nextOffset -Stack $stack.ToArray() -Locals $localValues -SecurityFacts $fallthroughFacts -MustRefuse $fallthroughMustRefuse -Builders $builderStates -LastCallOffset $lastCallOffset -NativePhase $fallthroughNativePhase
        }
    }
    if ($stateByOffset.Count -ne $Instructions.Count) { Throw-MrieRawVerifierFault -Code "TYPED_IL_DID_NOT_COVER_ALL_INSTRUCTIONS" }
    if ($CallerToken -eq $probeToken) { Assert-MrieRawProbeDominance -Instructions $Instructions -CodeSize $CodeSize -NativeState $NativeState }
    Assert-MrieRawActiveDeadline -Stage "TYPED_IL_METHOD_AFTER"
}

function Assert-MrieRawProbeDominance {
    param([object[]]$Instructions, [int64]$CodeSize, [Collections.IDictionary]$NativeState)
    Assert-MrieRawActiveDeadline -Stage "PROBE_DOMINANCE_BEFORE"
    [int64]$instructionCount = $Instructions.Count
    if ($instructionCount -le 0 -or $instructionCount -gt $script:MrieRawProbeDominanceMaximumInstructions) {
        Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_INSTRUCTION_BOUND_REFUSED"
    }
    [int64]$projectedDominanceEntries = ($instructionCount * ($instructionCount + 1L)) / 2L
    if ($projectedDominanceEntries -gt $script:MrieRawProbeDominanceMaximumEntries) {
        Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_AGGREGATE_ENTRY_BOUND_REFUSED"
    }
    $predecessors = @{}
    foreach ($instruction in $Instructions) { $predecessors[[string][int64]$instruction["offset"]] = [Collections.Generic.List[int64]]::new() }
    foreach ($instruction in $Instructions) {
        Assert-MrieRawActiveDeadline -Stage "PROBE_DOMINANCE_CFG"
        $offset = [int64]$instruction["offset"]
        $name = [string]$instruction["name"]
        foreach ($target in @($instruction["branch_targets"])) {
            $targetKey = [string][int64]$target
            if (-not $predecessors.ContainsKey($targetKey)) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_TARGET_MISSING" }
            if (-not $predecessors[$targetKey].Contains($offset)) { $predecessors[$targetKey].Add($offset) }
        }
        $terminal = $name -in @("ret", "throw", "rethrow", "endfinally", "endfilter")
        $unconditional = $name -in @("br", "br.s", "leave", "leave.s")
        if (-not $terminal -and -not $unconditional) {
            $next = $offset + [int64]$instruction["length"]
            if ($next -ge $CodeSize -or -not $predecessors.ContainsKey([string]$next)) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_FALLTHROUGH_MISSING" }
            if (-not $predecessors[[string]$next].Contains($offset)) { $predecessors[[string]$next].Add($offset) }
        }
    }
    $dominators = @{}
    foreach ($instruction in $Instructions) {
        Assert-MrieRawActiveDeadline -Stage "PROBE_DOMINANCE_SOLVE"
        $offset = [int64]$instruction["offset"]
        $set = [Collections.Generic.HashSet[int64]]::new()
        if ($offset -eq 0) { $null = $set.Add(0) }
        else {
            $preds = $predecessors[[string]$offset]
            if ($preds.Count -le 0) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_PREDECESSOR_REQUIRED" }
            $first = $true
            foreach ($pred in $preds) {
                if (-not $dominators.ContainsKey([string]$pred)) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_FORWARD_GRAPH_REQUIRED" }
                if ($first) { $set.UnionWith($dominators[[string]$pred]); $first = $false }
                else { $set.IntersectWith($dominators[[string]$pred]) }
            }
            $null = $set.Add($offset)
        }
        $dominators[[string]$offset] = $set
    }
    $returnOffsets = @($NativeState["probe_return_offsets"])
    if ($returnOffsets.Count -ne 1) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_EXACT_SINGLE_RETURN_REQUIRED" }
    $returnOffset = [int64]$returnOffsets[0]
    $returnDominators = $dominators[[string]$returnOffset]
    foreach ($key in $NativeState["native_call_offsets"].Keys) {
        $offsets = @($NativeState["native_call_offsets"][$key])
        if ($offsets.Count -ne 1 -or -not $returnDominators.Contains([int64]$offsets[0])) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_DOES_NOT_DOMINATE_PROBE_RETURN" -Detail ([string]$key) }
    }
    foreach ($evidenceMapName in @("normalization_offsets", "repeat_comparison_offsets")) {
        $evidenceMap = $NativeState[$evidenceMapName]
        foreach ($key in $evidenceMap.Keys) {
            $dominatesReturn = $false
            foreach ($evidenceOffset in @($evidenceMap[$key])) { if ($returnDominators.Contains([int64]$evidenceOffset)) { $dominatesReturn = $true } }
            if (-not $dominatesReturn) { Throw-MrieRawVerifierFault -Code "NATIVE_EVIDENCE_DOES_NOT_DOMINATE_PROBE_RETURN" -Detail ([string]$key) }
        }
    }
    $appendOffsets = @($NativeState["successful_builder_append_offsets"])
    if ($appendOffsets.Count -ne 13) { Throw-MrieRawVerifierFault -Code "PROBE_DOMINANCE_EXACT_APPEND_COUNT_REQUIRED" }
    foreach ($appendOffset in $appendOffsets) {
        if (-not $returnDominators.Contains([int64]$appendOffset)) { Throw-MrieRawVerifierFault -Code "RESULT_BUILDER_APPEND_DOES_NOT_DOMINATE_PROBE_RETURN" -Detail ([string][int64]$appendOffset) }
    }
    Assert-MrieRawActiveDeadline -Stage "PROBE_DOMINANCE_AFTER"
}

function Assert-MrieRawTypedNativeSummary {
    param([Collections.IDictionary]$NativeState)
    Assert-MrieRawActiveDeadline -Stage "TYPED_NATIVE_SUMMARY_BEFORE"
    foreach ($name in $NativeState["maximum_counts"].Keys) {
        if ([int64]$NativeState["counts"][$name] -ne [int64]$NativeState["maximum_counts"][$name]) { Throw-MrieRawVerifierFault -Code "NATIVE_CALL_EXACT_COUNT_NOT_PROVED" -Detail ([string]$name) }
    }
    if ($NativeState["native_buffers"]["GetFinalPathNameByHandleW"].Count -ne 2 -or $NativeState["native_buffers"]["GetFileInformationByHandleEx"].Count -ne 2) {
        Throw-MrieRawVerifierFault -Code "REPEATED_NATIVE_READ_BUFFER_BIJECTION_NOT_PROVED"
    }
    $requiredSecurityFacts = @(Get-MrieRawRequiredSecurityFacts)
    $successfulSecurityFacts = $NativeState["successful_security_facts"]
    if ($successfulSecurityFacts.Count -ne $requiredSecurityFacts.Count) { Throw-MrieRawVerifierFault -Code "SUCCESSFUL_PROBE_SECURITY_FACT_COUNT_REFUSED" }
    foreach ($key in $requiredSecurityFacts) { if (-not $successfulSecurityFacts.Contains($key)) { Throw-MrieRawVerifierFault -Code "SUCCESSFUL_PROBE_SECURITY_FACT_INCOMPLETE" -Detail $key } }
    if ([int64]$NativeState["canonical_returns"] -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_CANONICAL_PROBE_RETURN_NOT_PROVED" }
    if ([int64]$NativeState["successful_builder_count"] -ne 1) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_RESULT_BUILDER_NOT_PROVED" }
    if (
        $NativeState["result_builder_constructor_ids"].Count -ne 1 -or
        -not $NativeState["result_builder_constructor_ids"].Contains([string]$NativeState["successful_builder_id"])
    ) { Throw-MrieRawVerifierFault -Code "EXACT_SINGLE_GLOBAL_RESULT_BUILDER_NOT_PROVED" }
    if ([int64]$NativeState["last_error_reads"] -ne 1) { Throw-MrieRawVerifierFault -Code "DEVICE_IO_LAST_ERROR_READ_NOT_PROVED" }
    $requiredLiterals = Get-MrieRawCanonicalProbeLiteralSet
    if ($NativeState["used_user_strings"].Count -ne $requiredLiterals.Count) { Throw-MrieRawVerifierFault -Code "CANONICAL_LITERAL_USAGE_INCOMPLETE" }
    foreach ($literal in $requiredLiterals) { if (-not $NativeState["used_user_strings"].Contains($literal)) { Throw-MrieRawVerifierFault -Code "CANONICAL_LITERAL_USAGE_INCOMPLETE" } }
    Assert-MrieRawActiveDeadline -Stage "TYPED_NATIVE_SUMMARY_AFTER"
}

function Read-MrieRawMethodBodies {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Heaps,
        [Collections.IDictionary]$Semantics,
        [Collections.IDictionary]$Contract,
        [Collections.IDictionary]$Bounds,
        [Collections.Generic.List[object]]$AccountedRanges,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METHOD_BODIES_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $methods = @($TableData["tables"]["6"])
    $standaloneRows = @($TableData["tables"]["17"])
    $methodContracts = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "method_definitions" -Context "helper_contract")
    if (
        $methods.Count -le 0 -or
        $methods.Count -gt $script:MrieRawMaterializedMethodMaximum -or
        $methodContracts.Count -ne $methods.Count
    ) { Throw-MrieRawVerifierFault -Code "METHOD_MATERIALIZATION_BOUND_OR_CONTRACT_COUNT_REFUSED" }
    [int64]$projectedMethodBodyPairs = ([int64]$methods.Count * ([int64]$methods.Count - 1L)) / 2L
    if ($projectedMethodBodyPairs -gt $script:MrieRawMethodBodyPairMaximum) {
        Throw-MrieRawVerifierFault -Code "METHOD_BODY_PAIR_COMPARISON_BOUND_REFUSED"
    }
    [int64]$maximumCallEdges = [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "call_edges" -Context "bounds")
    if ($maximumCallEdges -le 0 -or $maximumCallEdges -gt 65536) { Throw-MrieRawVerifierFault -Code "METHOD_BODY_CALL_EDGE_BOUND_REFUSED" }
    $pinvokeTokens = [Collections.Generic.HashSet[uint32]]::new()
    foreach ($token in @($Semantics["pinvoke_method_tokens"])) { $null = $pinvokeTokens.Add([uint32]$token) }
    $usedStandalone = [Collections.Generic.HashSet[int64]]::new()
    $bodyRanges = [Collections.Generic.List[object]]::new([int]$methods.Count)
    $callEdges = [Collections.Generic.List[object]]::new([int][Math]::Min(4096, $maximumCallEdges))
    $observedOpcodes = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $nativeCounts = [ordered]@{
        GetFinalPathNameByHandleW = [int64]0
        GetFileInformationByHandleEx = [int64]0
        DeviceIoControl = [int64]0
        NtQueryEaFile = [int64]0
        NtQueryInformationFile = [int64]0
    }
    $nativeMaximumCounts = [ordered]@{
        GetFinalPathNameByHandleW = [int64]2
        GetFileInformationByHandleEx = [int64]2
        DeviceIoControl = [int64]1
        NtQueryEaFile = [int64]1
        NtQueryInformationFile = [int64]1
    }
    $nativeBuffers = [ordered]@{
        GetFinalPathNameByHandleW = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        GetFileInformationByHandleEx = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    }
    $nativeState = [ordered]@{
        aggregate_array_elements = [int64]0
        arrays = [ordered]@{}
        canonical_returns = [int64]0
        counts = $nativeCounts
        device_io_call_offset = [int64]-1
        last_error_reads = [int64]0
        maximum_counts = $nativeMaximumCounts
        native_call_offsets = [ordered]@{}
        native_buffers = $nativeBuffers
        normalizations = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        normalization_offsets = [ordered]@{}
        probe_return_offsets = [Collections.Generic.List[int64]]::new()
        result_builder_constructor_ids = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        repeat_comparisons = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        repeat_comparison_offsets = [ordered]@{}
        successful_builder_append_offsets = [Collections.Generic.List[int64]]::new()
        successful_builder_count = [int64]0
        successful_builder_id = ""
        successful_security_facts = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        used_user_strings = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    }
    [int64]$aggregateIlBytes = 0
    [int64]$aggregateInstructions = 0
    [int64]$aggregateBranchTargets = 0
    [int64]$aggregateClauses = 0
    $bodySummaries = [Collections.Generic.List[object]]::new([int]$methods.Count)
    for ($methodIndex = 0; $methodIndex -lt $methods.Count; $methodIndex += 1) {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METHOD_BODY"
        $method = $methods[$methodIndex]
        $expected = $methodContracts[$methodIndex]
        $methodToken = Get-MrieRawMetadataToken -Table 6 -Rid ($methodIndex + 1)
        $rva = [uint32]$method["RVA"]
        if ($rva -eq 0) {
            if (-not $pinvokeTokens.Contains($methodToken) -or -not [string]::IsNullOrEmpty([string]$expected["body_sha256"])) {
                Throw-MrieRawVerifierFault -Code "BODYLESS_NONPINVOKE_OR_PINVOKE_BODY_HASH_REFUSED"
            }
            continue
        }
        if ($pinvokeTokens.Contains($methodToken)) { Throw-MrieRawVerifierFault -Code "PINVOKE_METHOD_BODY_REFUSED" }
        $bodyOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $rva -Size 1 -Context "method_body"
        $first = $bytes[[int]$bodyOffset]
        $moreSections = $false
        $initLocals = $false
        [int64]$headerSize = 0
        [int64]$maxStack = 0
        [int64]$codeSize = 0
        [uint32]$localSigToken = 0
        if (($first -band 0x03) -eq 0x02) {
            $headerSize = 1
            $maxStack = 8
            $codeSize = $first -shr 2
            if ($codeSize -le 0) { Throw-MrieRawVerifierFault -Code "TINY_METHOD_CODE_SIZE_REFUSED" }
        }
        elseif (($first -band 0x03) -eq 0x03) {
            Assert-MrieRawByteRange -Bytes $bytes -Offset $bodyOffset -Count 12 -Context "fat_method_header"
            $flagsAndSize = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset $bodyOffset -Context "method.flags_size")
            $headerDwords = $flagsAndSize -shr 12
            $flags = $flagsAndSize -band 0x0FFF
            if ($headerDwords -ne 3 -or ($flags -band 0x03) -ne 0x03 -or ($flags -band (-bnot 0x1B)) -ne 0) {
                Throw-MrieRawVerifierFault -Code "FAT_METHOD_HEADER_FLAGS_OR_SIZE_REFUSED"
            }
            $headerSize = 12
            $moreSections = (($flags -band 0x08) -ne 0)
            $initLocals = (($flags -band 0x10) -ne 0)
            $maxStack = [uint16](Get-MrieRawUInt16 -Bytes $bytes -Offset ($bodyOffset + 2) -Context "method.max_stack")
            $codeSize = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($bodyOffset + 4) -Context "method.code_size")
            $localSigToken = [uint32](Get-MrieRawUInt32 -Bytes $bytes -Offset ($bodyOffset + 8) -Context "method.local_sig")
            if ($codeSize -le 0 -or $maxStack -le 0 -or $maxStack -gt 64) { Throw-MrieRawVerifierFault -Code "FAT_METHOD_CODE_SIZE_OR_MAXSTACK_REFUSED" }
        }
        else { Throw-MrieRawVerifierFault -Code "METHOD_HEADER_FORMAT_REFUSED" }
        $aggregateIlBytes += $codeSize
        if ($aggregateIlBytes -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "il_bytes" -Context "bounds")) {
            Throw-MrieRawVerifierFault -Code "AGGREGATE_IL_BOUND_EXCEEDED"
        }
        $codeOffset = $bodyOffset + $headerSize
        Assert-MrieRawByteRange -Bytes $bytes -Offset $codeOffset -Count $codeSize -Context "method_il"
        [int64]$remainingInstructionBudget = $script:MrieRawIlInstructionMaximumAggregate - $aggregateInstructions
        [int64]$remainingBranchTargetBudget = $script:MrieRawIlBranchTargetMaximumAggregate - $aggregateBranchTargets
        if ($remainingInstructionBudget -lt 1) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_INSTRUCTION_BOUND_REFUSED" }
        if ($remainingBranchTargetBudget -lt 0) { Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED" }
        [int64]$methodInstructionBudget = [Math]::Min($script:MrieRawIlInstructionMaximumPerMethod, $remainingInstructionBudget)
        [int64]$methodBranchTargetBudget = [Math]::Min($script:MrieRawIlBranchTargetMaximumPerMethod, $remainingBranchTargetBudget)
        $codeBytes = Get-MrieRawBytes -Bytes $bytes -Offset $codeOffset -Count $codeSize -Context "method_il"
        $decoded = Read-MrieRawIlInstructions -CodeBytes $codeBytes -CallerToken $methodToken -TableData $TableData -Heaps $Heaps -Contract $Contract -CallEdges $callEdges -MonotonicDeadlineTicks $MonotonicDeadlineTicks -MaximumCallEdges $maximumCallEdges -MaximumInstructions $methodInstructionBudget -MaximumBranchTargets $methodBranchTargetBudget
        $aggregateInstructions += @($decoded["instructions"]).Count
        $aggregateBranchTargets += [int64]$decoded["branch_target_count"]
        if ($aggregateInstructions -gt $script:MrieRawIlInstructionMaximumAggregate) {
            Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_INSTRUCTION_BOUND_REFUSED"
        }
        if ($aggregateBranchTargets -gt $script:MrieRawIlBranchTargetMaximumAggregate) {
            Throw-MrieRawVerifierFault -Code "IL_AGGREGATE_BRANCH_TARGET_BOUND_REFUSED"
        }
        foreach ($instruction in @($decoded["instructions"])) { $null = $observedOpcodes.Add([string]$instruction["name"]) }
        $locals = @()
        if ($localSigToken -ne 0) {
            if (($localSigToken -shr 24) -ne 17 -or ($localSigToken -band 0x00FFFFFF) -eq 0 -or ($localSigToken -band 0x00FFFFFF) -gt $standaloneRows.Count -or -not $initLocals) {
                Throw-MrieRawVerifierFault -Code "LOCAL_SIGNATURE_TOKEN_OR_INITLOCALS_REFUSED"
            }
            $localRid = [int64]($localSigToken -band 0x00FFFFFF)
            $null = $usedStandalone.Add($localRid)
            $localBlob = Get-MrieRawMetadataBlob -Heaps $Heaps -Index ([int64]$standaloneRows[[int]$localRid - 1]["Signature"]) -Context "local.signature"
            $locals = @(Read-MrieRawLocalSignature -Bytes ([byte[]]$localBlob["bytes"]) -Context "method.locals" -RowCounts $TableData["row_counts"])
        }
        elseif ($initLocals) { Throw-MrieRawVerifierFault -Code "INITLOCALS_WITHOUT_LOCAL_SIGNATURE_REFUSED" }
        $methodSignature = $Semantics["method_signatures"][[string]$methodToken]
        Assert-MrieRawIlVariableOperands -Instructions @($decoded["instructions"]) -MethodSignature $methodSignature -LocalCount $locals.Count
        $clauses = @()
        $bodyEnd = $codeOffset + $codeSize
        if ($moreSections) {
            $sectionOffset = ($bodyEnd + 3) -band (-bnot 3)
            Assert-MrieRawZeroRange -Bytes $bytes -Offset $bodyEnd -Count ($sectionOffset - $bodyEnd) -Context "method_section_alignment_padding"
            $eh = Read-MrieRawExceptionSections -ImageBytes $bytes -SectionOffset $sectionOffset -CodeOffset $codeOffset -CodeSize $codeSize -Boundaries $decoded["boundaries"] -MaximumClauses ([int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "exception_clauses" -Context "bounds")) -MonotonicDeadlineTicks $MonotonicDeadlineTicks -TableData $TableData -Heaps $Heaps
            $clauses = @($eh["clauses"])
            $bodyEnd = [int64]$eh["end_offset"]
            if ($clauses.Count -ne 0) { Throw-MrieRawVerifierFault -Code "METHOD_EXCEPTION_CLAUSES_REFUSED" }
        }
        $aggregateClauses += $clauses.Count
        if ($aggregateClauses -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "exception_clauses" -Context "bounds")) { Throw-MrieRawVerifierFault -Code "AGGREGATE_EXCEPTION_CLAUSE_BOUND_EXCEEDED" }
        Assert-MrieRawIlControlFlow -Instructions @($decoded["instructions"]) -Clauses $clauses -CodeSize $codeSize
        Assert-MrieRawIlStackHeights -Instructions @($decoded["instructions"]) -Clauses $clauses -CodeSize $codeSize -MaxStack $maxStack -MethodSignature $methodSignature -Semantics $Semantics
        Assert-MrieRawTypedIlMethod -CallerToken $methodToken -Instructions @($decoded["instructions"]) -Clauses $clauses -CodeSize $codeSize -MethodSignature $methodSignature -Locals $locals -TableData $TableData -Heaps $Heaps -Semantics $Semantics -NativeState $nativeState -IsPe32Plus ([bool]$Pe["is_pe32_plus"])
        $bodyCount = $bodyEnd - $bodyOffset
        $null = Convert-MrieRawRvaToOffset -Pe $Pe -Rva $rva -Size ([uint32]$bodyCount) -Context "complete_method_body"
        $containingSections = [Collections.Generic.List[object]]::new()
        foreach ($section in @($Pe["sections"])) {
            $sectionStart = [int64]$section["raw_offset"]
            $sectionEnd = $sectionStart + [int64]$section["raw_size"]
            if ($bodyOffset -ge $sectionStart -and $bodyEnd -le $sectionEnd) { $containingSections.Add($section) }
        }
        if ($containingSections.Count -ne 1 -or [string]$containingSections[0]["name"] -cne ".text") {
            Throw-MrieRawVerifierFault -Code "METHOD_BODY_NOT_EXACTLY_CONTAINED_IN_TEXT_SECTION"
        }
        foreach ($directory in @($Pe["data_directories"])) {
            if ([uint32]$directory["rva"] -eq 0) { continue }
            $directoryOffset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva ([uint32]$directory["rva"]) -Size ([uint32]$directory["size"]) -Context ("method_body_directory_disjoint." + [string]$directory["name"])
            $directoryEnd = $directoryOffset + [int64]$directory["size"]
            if ($bodyOffset -lt $directoryEnd -and $directoryOffset -lt $bodyEnd) {
                Throw-MrieRawVerifierFault -Code "METHOD_BODY_OVERLAPS_PE_DATA_DIRECTORY" -Detail ([string]$directory["name"])
            }
        }
        foreach ($range in $bodyRanges) {
            Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METHOD_BODY_OVERLAP_SCAN"
            if ($bodyOffset -lt ([int64]$range["offset"] + [int64]$range["count"]) -and [int64]$range["offset"] -lt $bodyEnd) {
                Throw-MrieRawVerifierFault -Code "OVERLAPPING_METHOD_BODIES_REFUSED"
            }
        }
        $bodyBytes = Get-MrieRawBytes -Bytes $bytes -Offset $bodyOffset -Count $bodyCount -Context "complete_method_body"
        $bodyHash = Get-MrieRawSha256 -Bytes $bodyBytes
        if ([string]$expected["body_sha256"] -cnotmatch '^[0-9A-F]{64}$' -or $bodyHash -cne [string]$expected["body_sha256"]) {
            Throw-MrieRawVerifierFault -Code "METHOD_BODY_HASH_CONTRACT_MISMATCH"
        }
        $bodyRanges.Add([ordered]@{ count = $bodyCount; offset = $bodyOffset })
        Add-MrieRawAccountedRange -Ranges $AccountedRanges -Offset $bodyOffset -Count $bodyCount -Kind "managed_method_body" -Bytes $bytes
        $bodySummaries.Add([ordered]@{ body_sha256 = $bodyHash; code_size = $codeSize; exception_clauses = [int64]$clauses.Count; token = [int64]$methodToken })
        [Array]::Clear($bodyBytes, 0, $bodyBytes.Length)
        [Array]::Clear($codeBytes, 0, $codeBytes.Length)
    }
    if ($usedStandalone.Count -ne $standaloneRows.Count) { Throw-MrieRawVerifierFault -Code "UNUSED_OR_AMBIGUOUS_STANDALONE_SIGNATURE_REFUSED" }
    if ($callEdges.Count -gt [int64](Get-MrieRawRequiredMember -Dictionary $Bounds -Name "call_edges" -Context "bounds")) { Throw-MrieRawVerifierFault -Code "CALL_EDGE_BOUND_EXCEEDED" }
    Assert-MrieRawTypedNativeSummary -NativeState $nativeState
    [string[]]$allowedOpcodeNames = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "allowed_il_opcodes" -Context "helper_contract")
    Assert-MrieRawActiveDeadline -Stage "ALLOWED_OPCODE_SORT_BEFORE"
    [Array]::Sort($allowedOpcodeNames, [StringComparer]::Ordinal)
    Assert-MrieRawActiveDeadline -Stage "ALLOWED_OPCODE_SORT_AFTER"
    [string[]]$observedOpcodeNames = @($observedOpcodes)
    Assert-MrieRawActiveDeadline -Stage "OBSERVED_OPCODE_SORT_BEFORE"
    [Array]::Sort($observedOpcodeNames, [StringComparer]::Ordinal)
    Assert-MrieRawActiveDeadline -Stage "OBSERVED_OPCODE_SORT_AFTER"
    if ($allowedOpcodeNames.Count -ne $observedOpcodeNames.Count) { Throw-MrieRawVerifierFault -Code "IL_OPCODE_ALLOWLIST_NOT_EXACT_OBSERVED_SET" }
    for ($index = 0; $index -lt $allowedOpcodeNames.Count; $index += 1) { if ([string]$allowedOpcodeNames[$index] -cne [string]$observedOpcodeNames[$index]) { Throw-MrieRawVerifierFault -Code "IL_OPCODE_ALLOWLIST_NOT_EXACT_OBSERVED_SET" } }
    $callEdgeArray = Get-MrieRawCollectionArray -Collection $callEdges -Stage "CALL_EDGE_INVENTORY"
    Assert-MrieRawCallGraph -CallEdges $callEdgeArray -TableData $TableData -Contract $Contract -ProbeToken ([uint32]$Semantics["probe_method_token"])
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "METHOD_BODIES_AFTER"
    return [ordered]@{
        aggregate_exception_clauses = $aggregateClauses
        aggregate_il_bytes = $aggregateIlBytes
        bodies = Get-MrieRawCollectionArray -Collection $bodySummaries -Stage "METHOD_BODY_SUMMARY_INVENTORY"
        call_edge_count = [int64]$callEdges.Count
        observed_opcodes = $observedOpcodeNames
    }
}

function Assert-MrieRawCallGraph {
    param(
        [object[]]$CallEdges,
        [Collections.IDictionary]$TableData,
        [Collections.IDictionary]$Contract,
        [uint32]$ProbeToken
    )
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_PROOF_BEFORE"
    $expectedEdges = @(Get-MrieRawRequiredMember -Dictionary $Contract -Name "allowed_call_edges" -Context "helper_contract")
    if ($expectedEdges.Count -le 0 -or $expectedEdges.Count -gt 65536) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_CONTRACT_EDGE_COUNT_BOUND_REFUSED" }
    if ($CallEdges.Count -gt 65536) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_EDGE_COUNT_BOUND_REFUSED" }
    $observedKeys = [Collections.Generic.List[string]]::new([int]$CallEdges.Count)
    $observedSet = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($edge in $CallEdges) {
        Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_EDGE"
        $key = "{0:X8}>{1:X8}:{2}" -f [uint32]$edge["caller"], [uint32]$edge["callee"], [string]$edge["opcode"]
        # allowed_call_edges is the unique logical graph.  Exact method-body
        # hashes and the typed proofs independently bind call-site multiplicity.
        if ($observedSet.Add($key)) { $observedKeys.Add($key) }
    }
    $expectedKeys = [Collections.Generic.List[string]]::new([int]$expectedEdges.Count)
    $expectedSet = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($edge in $expectedEdges) {
        Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_EDGE"
        if ($edge -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "CALL_EDGE_CONTRACT_OBJECT_REQUIRED" }
        Assert-MrieRawExactMembers -Dictionary $edge -Expected @("callee", "caller", "opcode") -Context "contract.allowed_call_edges"
        if ([string]$edge["opcode"] -notin @("call", "callvirt", "newobj")) { Throw-MrieRawVerifierFault -Code "CALL_EDGE_OPCODE_REFUSED" }
        $key = "{0:X8}>{1:X8}:{2}" -f [uint32]$edge["caller"], [uint32]$edge["callee"], [string]$edge["opcode"]
        if (-not $expectedSet.Add($key)) { Throw-MrieRawVerifierFault -Code "DUPLICATE_CONTRACT_CALL_EDGE_REFUSED" -Detail $key }
        $expectedKeys.Add($key)
    }
    if ($expectedSet.Count -ne $observedSet.Count) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_LOGICAL_EDGE_COUNT_MISMATCH" }
    [string[]]$observedSorted = $observedKeys.ToArray()
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_SORT_BEFORE"
    [Array]::Sort($observedSorted, [StringComparer]::Ordinal)
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_OBSERVED_SORT_AFTER"
    [string[]]$expectedSorted = $expectedKeys.ToArray()
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_SORT_BEFORE"
    [Array]::Sort($expectedSorted, [StringComparer]::Ordinal)
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_EXPECTED_SORT_AFTER"
    for ($index = 0; $index -lt $observedSorted.Count; $index += 1) { if ($observedSorted[$index] -cne $expectedSorted[$index]) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_EDGE_CONTRACT_MISMATCH" } }
    $methodCount = @($TableData["tables"]["6"]).Count
    $adjacency = @{}
    $indegree = @{}
    for ($rid = 1; $rid -le $methodCount; $rid += 1) { $token = Get-MrieRawMetadataToken -Table 6 -Rid $rid; $adjacency[[string]$token] = [Collections.Generic.HashSet[uint32]]::new(); $indegree[[string]$token] = 0 }
    foreach ($edge in $CallEdges) {
        Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_ADJACENCY_EDGE"
        $caller = [uint32]$edge["caller"]
        $callee = [uint32]$edge["callee"]
        if (($caller -shr 24) -ne 6) { Throw-MrieRawVerifierFault -Code "CALL_EDGE_CALLER_NOT_METHODDEF" }
        if (($callee -shr 24) -eq 6) {
            if ($caller -eq $callee) { Throw-MrieRawVerifierFault -Code "RECURSIVE_SELF_CALL_REFUSED" }
            if ($adjacency[[string]$caller].Add($callee)) { $indegree[[string]$callee] = [int]$indegree[[string]$callee] + 1 }
        }
    }
    $reachable = [Collections.Generic.HashSet[uint32]]::new()
    $queue = [Collections.Generic.Queue[uint32]]::new()
    [int64]$reachabilityEnqueueMaximum = [int64]$CallEdges.Count + [int64]$methodCount + 1
    [int64]$reachabilityEnqueues = 0
    if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_REACHABILITY_ENQUEUE_BOUND_REFUSED" }
    $queue.Enqueue($ProbeToken)
    $reachabilityEnqueues += 1
    while ($queue.Count -gt 0) {
        Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_REACHABILITY"
        $token = $queue.Dequeue()
        if (-not $reachable.Add($token)) { continue }
        foreach ($target in $adjacency[[string]$token]) {
            if ($reachabilityEnqueues -ge $reachabilityEnqueueMaximum) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_REACHABILITY_ENQUEUE_BOUND_REFUSED" }
            $queue.Enqueue($target)
            $reachabilityEnqueues += 1
        }
    }
    if ($reachable.Count -ne $methodCount) { Throw-MrieRawVerifierFault -Code "UNREACHABLE_METHODDEF_REFUSED" }
    $topological = [Collections.Generic.Queue[uint32]]::new()
    [int64]$topologicalEnqueueMaximum = [int64]$methodCount
    [int64]$topologicalEnqueues = 0
    foreach ($key in $indegree.Keys) {
        if ([int]$indegree[$key] -eq 0) {
            if ($topologicalEnqueues -ge $topologicalEnqueueMaximum) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_TOPOLOGICAL_ENQUEUE_BOUND_REFUSED" }
            $topological.Enqueue([uint32]$key)
            $topologicalEnqueues += 1
        }
    }
    $processed = 0
    while ($topological.Count -gt 0) {
        Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_TOPOLOGICAL_SCAN"
        $token = $topological.Dequeue()
        $processed += 1
        foreach ($target in $adjacency[[string]$token]) {
            $indegree[[string]$target] = [int]$indegree[[string]$target] - 1
            if ([int]$indegree[[string]$target] -eq 0) {
                if ($topologicalEnqueues -ge $topologicalEnqueueMaximum) { Throw-MrieRawVerifierFault -Code "CALL_GRAPH_TOPOLOGICAL_ENQUEUE_BOUND_REFUSED" }
                $topological.Enqueue($target)
                $topologicalEnqueues += 1
            }
        }
    }
    if ($processed -ne $methodCount) { Throw-MrieRawVerifierFault -Code "RECURSIVE_CALL_GRAPH_CYCLE_REFUSED" }
    $referencedMemberRefs = [Collections.Generic.HashSet[uint32]]::new()
    foreach ($edge in $CallEdges) { if (([uint32]$edge["callee"] -shr 24) -eq 10) { $null = $referencedMemberRefs.Add([uint32]$edge["callee"]) } }
    if ($referencedMemberRefs.Count -ne @($TableData["tables"]["10"]).Count) { Throw-MrieRawVerifierFault -Code "UNUSED_MEMBER_REFERENCE_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "CALL_GRAPH_PROOF_AFTER"
}

function Assert-MrieRawReviewAidAndProvenance {
    param(
        [byte[]]$CSharpBytes,
        [byte[]]$DllBytes,
        [byte[]]$ProvenanceBytes
    )
    Assert-MrieRawActiveDeadline -Stage "REVIEW_AID_AND_PROVENANCE_BEFORE"
    if ($CSharpBytes.Length -le 1 -or $CSharpBytes[$CSharpBytes.Length - 1] -ne 10 -or ($CSharpBytes.Length -ge 3 -and $CSharpBytes[0] -eq 0xEF -and $CSharpBytes[1] -eq 0xBB -and $CSharpBytes[2] -eq 0xBF)) {
        Throw-MrieRawVerifierFault -Code "CSHARP_REVIEW_AID_ENCODING_OR_FINAL_LF_REFUSED"
    }
    for ($index = 0; $index -lt $CSharpBytes.Length; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "CSHARP_REVIEW_AID_SCAN" }
        if ($CSharpBytes[$index] -eq 0 -or $CSharpBytes[$index] -eq 13) { Throw-MrieRawVerifierFault -Code "CSHARP_REVIEW_AID_NUL_OR_CR_REFUSED" }
    }
    Assert-MrieRawActiveDeadline -Stage "CSHARP_REVIEW_AID_UTF8_BEFORE"
    try { $null = [Text.UTF8Encoding]::new($false, $true).GetString($CSharpBytes) }
    catch { Throw-MrieRawVerifierFault -Code "CSHARP_REVIEW_AID_UTF8_REFUSED" }
    Assert-MrieRawActiveDeadline -Stage "CSHARP_REVIEW_AID_UTF8_AFTER"
    Assert-MrieRawActiveDeadline -Stage "PROVENANCE_PARSE_BEFORE"
    $provenance = ConvertFrom-MrieRawCanonicalJsonBytes -Bytes $ProvenanceBytes -MaximumBytes 131072
    Assert-MrieRawActiveDeadline -Stage "PROVENANCE_PARSE_AFTER"
    if ($provenance -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "PROVENANCE_OBJECT_REQUIRED" }
    Assert-MrieRawExactMembers -Dictionary $provenance -Expected @("assurance", "binary_sha256", "compiler", "schema", "source_sha256") -Context "provenance" -RequireOrder
    if (
        [string]$provenance["schema"] -cne "mrie.phase3d.native_metadata_helper_build_provenance.v1" -or
        [string]$provenance["compiler"] -cne "NO_COMPILER__SELF_AUTHORED_BYTE_DEFINITION" -or
        [string]$provenance["assurance"] -cne "SELF_AUTHORED_UNATTESTED_BYTE_DEFINITION__NO_INDEPENDENT_COMPILER_PROVENANCE__SOURCE_BINARY_SEMANTIC_EQUIVALENCE_NOT_COMPILER_REPRODUCED" -or
        [string]$provenance["binary_sha256"] -cne (Get-MrieRawSha256 -Bytes $DllBytes) -or
        [string]$provenance["source_sha256"] -cne (Get-MrieRawSha256 -Bytes $CSharpBytes)
    ) { Throw-MrieRawVerifierFault -Code "PROVENANCE_DISCLOSURE_OR_IDENTITY_MISMATCH" }
    Assert-MrieRawActiveDeadline -Stage "REVIEW_AID_AND_PROVENANCE_AFTER"
}

function Assert-MrieRawDirectoryRangesDisjoint {
    param([Collections.IDictionary]$Pe)
    Assert-MrieRawActiveDeadline -Stage "DIRECTORY_DISJOINT_PROOF_BEFORE"
    $ranges = [Collections.Generic.List[object]]::new()
    foreach ($directory in @($Pe["data_directories"])) {
        Assert-MrieRawActiveDeadline -Stage "DIRECTORY_DISJOINT_SCAN"
        if ([uint32]$directory["rva"] -eq 0) { continue }
        $offset = Convert-MrieRawRvaToOffset -Pe $Pe -Rva ([uint32]$directory["rva"]) -Size ([uint32]$directory["size"]) -Context ("directory_disjoint." + [string]$directory["name"])
        foreach ($range in $ranges) {
            if ($offset -lt ([int64]$range["offset"] + [int64]$range["count"]) -and [int64]$range["offset"] -lt ($offset + [int64]$directory["size"])) {
                Throw-MrieRawVerifierFault -Code "OVERLAPPING_PE_DATA_DIRECTORIES" -Detail ([string]$directory["name"])
            }
        }
        $ranges.Add([ordered]@{ count = [int64]$directory["size"]; offset = $offset })
    }
    Assert-MrieRawActiveDeadline -Stage "DIRECTORY_DISJOINT_PROOF_AFTER"
}

function Assert-MrieRawNoUnaccountedImageBytes {
    param(
        [Collections.IDictionary]$Pe,
        [Collections.Generic.List[object]]$AccountedRanges
    )
    Assert-MrieRawActiveDeadline -Stage "NO_UNACCOUNTED_IMAGE_BYTES_BEFORE"
    $bytes = [byte[]]$Pe["bytes"]
    $accounted = [bool[]]::new($bytes.Length)
    for ($index = 0; $index -lt [int64]$Pe["size_of_headers"]; $index += 1) {
        if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "NO_UNACCOUNTED_HEADER_SCAN" }
        $accounted[$index] = $true
    }
    foreach ($range in $AccountedRanges) {
        Assert-MrieRawByteRange -Bytes $bytes -Offset ([int64]$range["offset"]) -Count ([int64]$range["count"]) -Context ("accounted_final." + [string]$range["kind"])
        for ($index = [int64]$range["offset"]; $index -lt ([int64]$range["offset"] + [int64]$range["count"]); $index += 1) {
            if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "NO_UNACCOUNTED_RANGE_SCAN" }
            $accounted[$index] = $true
        }
    }
    foreach ($section in @($Pe["sections"])) {
        $start = [int64]$section["raw_offset"]
        $end = $start + [int64]$section["raw_size"]
        for ($index = $start; $index -lt $end; $index += 1) {
            if (($index -band 0x0FFF) -eq 0) { Assert-MrieRawActiveDeadline -Stage "NO_UNACCOUNTED_SECTION_SCAN" }
            if (-not $accounted[$index] -and $bytes[$index] -ne 0) {
                Throw-MrieRawVerifierFault -Code "UNACCOUNTED_NONZERO_PE_BYTE" -Detail ("0x{0:X}" -f $index)
            }
        }
    }
    Assert-MrieRawActiveDeadline -Stage "NO_UNACCOUNTED_IMAGE_BYTES_AFTER"
}

function Read-MrieRawHelperImage {
    param(
        [byte[]]$CSharpBytes,
        [byte[]]$DllBytes,
        [byte[]]$ProvenanceBytes,
        [Collections.IDictionary]$Contract,
        [Collections.IDictionary]$Bounds,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawHelperContract -Contract $Contract
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RULE98_PROOF_BEFORE"
    Assert-MrieRawReviewAidAndProvenance -CSharpBytes $CSharpBytes -DllBytes $DllBytes -ProvenanceBytes $ProvenanceBytes
    $pe = Read-MrieRawPeHeaders -Bytes $DllBytes -Contract $Contract -Bounds $Bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    Assert-MrieRawDirectoryRangesDisjoint -Pe $pe
    $accounted = [Collections.Generic.List[object]]::new()
    $imports = Read-MrieRawPeImports -Pe $pe -Contract $Contract -AccountedRanges $accounted -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    $relocations = @(Read-MrieRawPeRelocations -Pe $pe -Contract $Contract -AccountedRanges $accounted -MonotonicDeadlineTicks $MonotonicDeadlineTicks)
    $cli = Read-MrieRawCliHeader -Pe $pe -Contract $Contract -AccountedRanges $accounted -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    if (([uint32]$cli["flags"] -band [uint32]$script:MrieRawComImageFlagsIlOnly) -eq 0) { Throw-MrieRawVerifierFault -Code "COMIMAGE_FLAGS_ILONLY_REQUIRED" }
    $nativeStubs = @(Read-MrieRawNativeStubRanges -Pe $pe -Contract $Contract -AccountedRanges $accounted -Imports $imports -Relocations $relocations)
    $metadata = Read-MrieRawMetadataRoot -Pe $pe -Cli $cli -Contract $Contract -Bounds $Bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    $tableData = Read-MrieRawMetadataTables -Pe $pe -Metadata $metadata -Contract $Contract -Bounds $Bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    $heaps = Read-MrieRawMetadataHeaps -Pe $pe -Metadata $metadata -TableData $tableData -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    $semantics = Assert-MrieRawMetadataSemantics -TableData $tableData -Heaps $heaps -Contract $Contract -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    $methodProof = Read-MrieRawMethodBodies -Pe $pe -TableData $tableData -Heaps $heaps -Semantics $semantics -Contract $Contract -Bounds $Bounds -AccountedRanges $accounted -MonotonicDeadlineTicks $MonotonicDeadlineTicks
    Assert-MrieRawNoUnaccountedImageBytes -Pe $pe -AccountedRanges $accounted
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RULE98_PROOF_AFTER"
    return [ordered]@{
        assembly_name = [string]$semantics["assembly_name"]
        call_edge_count = [int64]$methodProof["call_edge_count"]
        cli_flags = [int64]$cli["flags"]
        managed_dependency_count = [int64]@($Contract["managed_dependencies"]).Count
        metadata_row_count = [int64]$tableData["aggregate_rows"]
        metadata_stream_count = [int64]@($metadata["streams"]).Count
        method_count = [int64]@($tableData["tables"]["6"]).Count
        mvid = [string]$heaps["mvid"]
        native_import = ([string]$imports["dll"] + "!" + [string]$imports["function"])
        pe_machine = [int64]$pe["machine"]
        pe_section_count = [int64]@($pe["sections"]).Count
        pinvoke_count = 5
        rule98_surface = "FULL_RAW_DOS_PE_COFF_OPTIONAL16_CLI_METADATA_HEAPS_TABLES_SIGNATURES_METHOD_EH_IL_CALLGRAPH_IMPORT_RELOC_STATE_DEPENDENCY_PROOF"
    }
}

function Assert-MrieRawBounds {
    param([Collections.IDictionary]$Bounds)
    $expected = [ordered]@{
        aggregate_decoded_payload_bytes = 524288
        call_edges = 65536
        csharp_payload_bytes = 131072
        data_directories = 16
        dll_payload_bytes = 262144
        envelope_bytes = 1048576
        exception_clauses = 4096
        il_bytes = 262144
        metadata_rows = 131072
        metadata_stream_name_ascii_bytes = 32
        metadata_streams = 8
        methods = 4096
        pe_sections = 96
        provenance_payload_bytes = 131072
        result_or_terminal_bytes = 4194304
    }
    Assert-MrieRawExactMembers -Dictionary $Bounds -Expected @($expected.Keys) -Context "bounds"
    foreach ($name in $expected.Keys) {
        if ($Bounds[$name] -isnot [int64] -or [int64]$Bounds[$name] -ne [int64]$expected[$name]) {
            Throw-MrieRawVerifierFault -Code "BOUND_VALUE_MISMATCH" -Detail ([string]$name)
        }
    }
}

function New-MrieRawAssuranceDisclosures {
    return [ordered]@{
        child_process_absence = "NOT_INDEPENDENTLY_PROVED"
        clean_environment_proof = $false
        execution_policy_scope = "PROCESS_ONLY"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        filesystem_containment = "NOT_PROVIDED"
        hermeticity = $false
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        network_egress_protection = $false
        os_loader_closure = "UNATTESTED_TRUSTED_HOST_ASSUMPTION"
        outer_transport_containment = "NOT_PROVIDED"
        outside_root_loader_contact_extent = "NOT_INDEPENDENTLY_PROVED"
        persistent_execution_policy_mutation = $false
        powershell_child_process_creation = "PROHIBITED"
        powershell_host_atomic_job_containment = "NOT_PROVIDED"
        process_tree_proof = "NOT_INDEPENDENTLY_PROVIDED"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        script_trust_basis = "EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY"
        source_toolchain_host_identity = "UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION"
        source_toolchain_host_startup_closure = "UNATTESTED_TRUSTED_HOST_ASSUMPTION"
        source_toolchain_launch_transport = "UNATTESTED"
        static_verifier_evidence = "SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION"
        synchronous_operation_preemption = $false
        transport_runtime_identity = "UNAUTHENTICATED_AMBIENT_CODEX_NODE_ASSUMPTION"
        transport_source_identity = "EXACT_ACCEPTED_IN_ROOT_BYTES"
    }
}

function Write-MrieRawCreateOnceResult {
    param(
        [byte[]]$ResultBytes,
        [string]$ResultPath,
        [string]$ResultPendingPath,
        [string]$EvidenceRoot,
        [IO.FileStream]$SourceStream,
        [int64]$ExpectedSourceByteCount,
        [string]$ExpectedSourceSha256,
        [int64]$MaximumBytes,
        [int64]$MonotonicDeadlineTicks
    )
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_WRITE_BEFORE"
    if ($ResultBytes.Length -le 1 -or $ResultBytes.Length -gt $MaximumBytes) { Throw-MrieRawVerifierFault -Code "RESULT_SIZE_REFUSED" }
    $canonicalEvidenceRoot = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $EvidenceRoot
    $evidencePresence = Get-MrieRawPathPresence -LiteralPath $canonicalEvidenceRoot
    if (-not [bool]$evidencePresence["directory"] -or [bool]$evidencePresence["file"]) { Throw-MrieRawVerifierFault -Code "EVIDENCE_ROOT_DIRECTORY_REQUIRED" }
    $canonicalResult = Get-MrieRawFullPath -LiteralPath $ResultPath
    $canonicalPending = Get-MrieRawFullPath -LiteralPath $ResultPendingPath
    if (
        [string][IO.Path]::GetDirectoryName($canonicalResult) -cne $canonicalEvidenceRoot -or
        [IO.Path]::GetFileName($canonicalResult) -cne "raw-verification-result.json" -or
        [string][IO.Path]::GetDirectoryName($canonicalPending) -cne $canonicalEvidenceRoot -or
        [IO.Path]::GetFileName($canonicalPending) -cne "raw-verification-result.json.pending" -or
        $canonicalPending -cne ($canonicalResult + ".pending")
    ) { Throw-MrieRawVerifierFault -Code "RESULT_MUST_BE_EXACT_DIRECT_EVIDENCE_LEAF" }
    $null = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $canonicalResult -LeafMayBeAbsent
    $pending = $canonicalPending
    $null = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $pending -LeafMayBeAbsent
    $resultPresence = Get-MrieRawPathPresence -LiteralPath $canonicalResult
    $pendingPresence = Get-MrieRawPathPresence -LiteralPath $pending
    if ([bool]$resultPresence["file"] -or [bool]$resultPresence["directory"] -or [bool]$pendingPresence["file"] -or [bool]$pendingPresence["directory"]) {
        Throw-MrieRawVerifierFault -Code "RESULT_OR_PENDING_COLLISION"
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_OPEN_BEFORE"
    $pendingPrimaryError = $null
    $stream = [IO.File]::Open($pending, [IO.FileMode]::CreateNew, [IO.FileAccess]::ReadWrite, [IO.FileShare]::Read)
    try {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_OPEN_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_WRITE_BEFORE"
        $stream.Write($ResultBytes, 0, $ResultBytes.Length)
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_WRITE_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_FLUSH_BEFORE"
        $stream.Flush($true)
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_FLUSH_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_LENGTH_BEFORE"
        $pendingLength = $stream.Length
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_LENGTH_AFTER"
        if ($pendingLength -ne $ResultBytes.Length) { Throw-MrieRawVerifierFault -Code "RESULT_PENDING_LENGTH_MISMATCH" }
        $pendingHash = Get-MrieRawBoundedStreamSha256 -Stream $stream -MaximumBytes $MaximumBytes -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_PENDING_READBACK"
        $resultHash = Get-MrieRawSha256 -Bytes $ResultBytes
        if ($pendingHash -cne $resultHash) { Throw-MrieRawVerifierFault -Code "RESULT_PENDING_HASH_MISMATCH" }
    }
    catch { $pendingPrimaryError = $_ }
    finally {
        Close-MrieRawDisposable -Disposable $stream -Stage "RESULT_PENDING_STREAM" -MonotonicDeadlineTicks $MonotonicDeadlineTicks -PreservePrimary:($null -ne $pendingPrimaryError)
    }
    if ($null -ne $pendingPrimaryError) { throw $pendingPrimaryError }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_LENGTH_BEFORE_RESULT_COMMIT_BEFORE"
    $sourceLengthBeforeCommit = $SourceStream.Length
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_LENGTH_BEFORE_RESULT_COMMIT_AFTER"
    if ($sourceLengthBeforeCommit -ne $ExpectedSourceByteCount -or (Get-MrieRawBoundedStreamSha256 -Stream $SourceStream -MaximumBytes $ExpectedSourceByteCount -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_BEFORE_RESULT_COMMIT") -cne $ExpectedSourceSha256) {
        Throw-MrieRawVerifierFault -Code "SOURCE_DRIFT_BEFORE_RESULT_COMMIT"
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_COMMIT_BEFORE"
    [IO.File]::Move($pending, $canonicalResult)
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_COMMIT_AFTER"
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_FINAL_OPEN_BEFORE"
    $finalPrimaryError = $null
    $final = [IO.File]::Open($canonicalResult, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_FINAL_OPEN_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_FINAL_LENGTH_BEFORE"
        $finalLength = $final.Length
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_FINAL_LENGTH_AFTER"
        if ($finalLength -ne $ResultBytes.Length) { Throw-MrieRawVerifierFault -Code "RESULT_FINAL_LENGTH_MISMATCH" }
        $finalHash = Get-MrieRawBoundedStreamSha256 -Stream $final -MaximumBytes $MaximumBytes -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_FINAL_READBACK"
        if ($finalHash -cne (Get-MrieRawSha256 -Bytes $ResultBytes)) { Throw-MrieRawVerifierFault -Code "RESULT_FINAL_HASH_MISMATCH" }
    }
    catch { $finalPrimaryError = $_ }
    finally {
        Close-MrieRawDisposable -Disposable $final -Stage "RESULT_FINAL_STREAM" -MonotonicDeadlineTicks $MonotonicDeadlineTicks -PreservePrimary:($null -ne $finalPrimaryError)
    }
    if ($null -ne $finalPrimaryError) { throw $finalPrimaryError }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_LENGTH_AFTER_RESULT_COMMIT_BEFORE"
    $sourceLengthAfterCommit = $SourceStream.Length
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_LENGTH_AFTER_RESULT_COMMIT_AFTER"
    if ($sourceLengthAfterCommit -ne $ExpectedSourceByteCount -or (Get-MrieRawBoundedStreamSha256 -Stream $SourceStream -MaximumBytes $ExpectedSourceByteCount -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_AFTER_RESULT_COMMIT") -cne $ExpectedSourceSha256) {
        Throw-MrieRawVerifierFault -Code "SOURCE_DRIFT_AFTER_RESULT_COMMIT"
    }
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "RESULT_WRITE_AFTER"
    return [ordered]@{
        result_byte_count = [int64]$ResultBytes.Length
        result_path = $canonicalResult
        result_sha256 = Get-MrieRawSha256 -Bytes $ResultBytes
    }
}

function Invoke-MrieHelperRawVerification {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)][string]$SourceEnvelopePath,
        [Parameter(Mandatory = $true)][Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][string]$AttemptRoot,
        [Parameter(Mandatory = $true)][string]$WorkRoot,
        [Parameter(Mandatory = $true)][string]$EvidenceRoot,
        [Parameter(Mandatory = $true)][int64]$MonotonicDeadlineTicks
    )
    $script:MrieRawProjectRoot = "C:\Projects\Market Rotation Intelligence Engine"
    $script:MrieRawActiveDeadlineTicks = $MonotonicDeadlineTicks
    try {
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "VERIFIER_ENTRY"
    $planMembers = @(
        "schema_version", "action_id", "attempt_count", "mode", "source_envelope_path",
        "source_envelope_byte_count", "source_envelope_sha256", "result_path", "result_pending_path", "expected_outcome", "bounds", "helper_contract"
    )
    Assert-MrieRawExactMembers -Dictionary $Plan -Expected $planMembers -Context "verifier_plan_projection"
    $mode = [string]$Plan["mode"]
    if ($mode -ne "INERT_TOOLCHAIN_REHEARSAL" -and $mode -ne "RAW_STATIC_VERIFICATION") { Throw-MrieRawVerifierFault -Code "VERIFIER_MODE_REFUSED" }
    $expectedSchema = if ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL") { "mrie.phase3d.native_metadata_helper_source_inert_rehearsal_plan.v1" } else { "mrie.phase3d.native_metadata_helper_source_verification_plan.v1" }
    $expectedOutcome = if ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL") { "EXPECTED_NON_PE_REFUSAL" } else { "SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE" }
    if ([string]$Plan["schema_version"] -cne $expectedSchema -or [string]$Plan["expected_outcome"] -cne $expectedOutcome) {
        Throw-MrieRawVerifierFault -Code "VERIFIER_SCHEMA_OR_EXPECTED_OUTCOME_MISMATCH"
    }
    if ([string]$Plan["action_id"] -cnotmatch '^[0-9a-f]{32}$' -or $Plan["attempt_count"] -isnot [int64] -or [int64]$Plan["attempt_count"] -lt 1 -or [int64]$Plan["attempt_count"] -gt 999999) {
        Throw-MrieRawVerifierFault -Code "ACTION_ID_OR_ATTEMPT_REFUSED"
    }
    if ($Plan["bounds"] -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "BOUNDS_OBJECT_REQUIRED" }
    $bounds = [Collections.IDictionary]$Plan["bounds"]
    Assert-MrieRawBounds -Bounds $bounds
    $attempt = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $AttemptRoot
    $work = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $WorkRoot
    $evidence = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $EvidenceRoot
    if ($work -cne [IO.Path]::Combine($attempt, "work") -or $evidence -cne [IO.Path]::Combine($attempt, "evidence")) { Throw-MrieRawVerifierFault -Code "ACTION_SUBROOT_BINDING_MISMATCH" }
    $expectedResultPath = [IO.Path]::Combine($evidence, "raw-verification-result.json")
    $expectedResultPendingPath = [IO.Path]::Combine($evidence, "raw-verification-result.json.pending")
    if (
        [string]$Plan["result_path"] -cne $expectedResultPath -or
        [string]$Plan["result_pending_path"] -cne $expectedResultPendingPath
    ) { Throw-MrieRawVerifierFault -Code "RESULT_PATH_PLAN_BINDING_MISMATCH" }
    $null = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $expectedResultPath -LeafMayBeAbsent
    $null = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $expectedResultPendingPath -LeafMayBeAbsent
    $source = Assert-MrieRawInRootNonReparsePath -ProjectRoot $script:MrieRawProjectRoot -LiteralPath $SourceEnvelopePath
    if ($source -cne [string]$Plan["source_envelope_path"]) { Throw-MrieRawVerifierFault -Code "SOURCE_PATH_PLAN_MISMATCH" }
    $expectedSource = if ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL") {
        [IO.Path]::Combine($script:MrieRawProjectRoot, "tests", "fixtures", "phase3d_cpython_native_metadata_helper_inert_envelope.v1.json")
    }
    else {
        [IO.Path]::Combine($script:MrieRawProjectRoot, "docs", "manifests", "phase3d_cpython_native_metadata_helper_project_source.v1.json")
    }
    if ($source -cne $expectedSource) { Throw-MrieRawVerifierFault -Code "MODE_SOURCE_PATH_MISMATCH" }
    $sourcePresence = Get-MrieRawPathPresence -LiteralPath $source
    $sourceAttributes = if ([bool]$sourcePresence["file"]) { Get-MrieRawPathAttributes -LiteralPath $source } else { [IO.FileAttributes]0 }
    if (-not [bool]$sourcePresence["file"] -or [bool]$sourcePresence["directory"] -or ($sourceAttributes -band ([IO.FileAttributes]::Directory -bor [IO.FileAttributes]::ReparsePoint -bor [IO.FileAttributes]::Device -bor [IO.FileAttributes]::Offline)) -ne 0) {
        Throw-MrieRawVerifierFault -Code "SOURCE_REGULAR_NONREPARSE_FILE_REQUIRED"
    }
    if ($Plan["source_envelope_byte_count"] -isnot [int64] -or [int64]$Plan["source_envelope_byte_count"] -le 0 -or [int64]$Plan["source_envelope_byte_count"] -gt [int64]$bounds["envelope_bytes"] -or [string]$Plan["source_envelope_sha256"] -cnotmatch '^[0-9A-F]{64}$') {
        Throw-MrieRawVerifierFault -Code "SOURCE_IDENTITY_PLAN_REFUSED"
    }
    $envelopeBytes = $null
    $envelope = $null
    $sourceStream = $null
    $sourcePrimaryError = $null
    $sourceCleanupError = $null
    Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_OPEN_BEFORE"
    $sourceStream = [IO.File]::Open($source, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_OPEN_AFTER"
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_INITIAL_LENGTH_BEFORE"
        $sourceInitialLength = $sourceStream.Length
        Assert-MrieRawDeadline -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_INITIAL_LENGTH_AFTER"
        if ($sourceInitialLength -ne [int64]$Plan["source_envelope_byte_count"]) { Throw-MrieRawVerifierFault -Code "SOURCE_BYTE_COUNT_MISMATCH" }
        $initialHash = Get-MrieRawBoundedStreamSha256 -Stream $sourceStream -MaximumBytes ([int64]$bounds["envelope_bytes"]) -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_INITIAL_HASH"
        if ($initialHash -cne [string]$Plan["source_envelope_sha256"]) { Throw-MrieRawVerifierFault -Code "SOURCE_SHA256_MISMATCH" }
        $envelopeBytes = Read-MrieRawRetainedStreamBytes -Stream $sourceStream -MaximumBytes ([int64]$bounds["envelope_bytes"]) -MonotonicDeadlineTicks $MonotonicDeadlineTicks -Stage "SOURCE_ENVELOPE_READ"
        if ((Get-MrieRawSha256 -Bytes $envelopeBytes) -cne $initialHash) { Throw-MrieRawVerifierFault -Code "SOURCE_READ_HASH_MISMATCH" }
        $envelope = Read-MrieRawEnvelope -EnvelopeBytes $envelopeBytes -Bounds $bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
        $payloads = @($envelope["payloads"])
        $payloadIdentities = [Collections.Generic.List[object]]::new()
        foreach ($payload in $payloads) { $payloadIdentities.Add([ordered]@{ byte_count = [int64]$payload["byte_count"]; name = [string]$payload["name"]; sha256 = [string]$payload["sha256"] }) }
        $payloadIdentityArray = Get-MrieRawCollectionArray -Collection $payloadIdentities -Stage "PAYLOAD_IDENTITY_INVENTORY"
        $expectedRefusal = ($mode -ceq "INERT_TOOLCHAIN_REHEARSAL")
        $contractHash = "NOT_APPLICABLE_INERT_EXPECTED_NON_PE"
        if ($expectedRefusal) {
            if ($null -ne $Plan["helper_contract"] -or ([byte[]]$payloads[1]["bytes"]).Length -ge 2 -and ([byte[]]$payloads[1]["bytes"])[0] -eq 0x4D -and ([byte[]]$payloads[1]["bytes"])[1] -eq 0x5A) {
                Throw-MrieRawVerifierFault -Code "INERT_MODE_CONTRACT_OR_PE_LOOKING_FIXTURE_REFUSED"
            }
            $observedRefusal = $null
            try {
                $null = Read-MrieRawPeHeaders -Bytes ([byte[]]$payloads[1]["bytes"]) -Contract ([ordered]@{}) -Bounds $bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
            }
            catch { $observedRefusal = $_.Exception.Message }
            if ($observedRefusal -cne "MRIE_HELPER_RAW_VERIFIER::DOS_MZ_HEADER_REQUIRED::") {
                Throw-MrieRawVerifierFault -Code "INERT_RAW_PARSER_REFUSAL_NOT_OBSERVED" -Detail ([string]$observedRefusal)
            }
            $rule98Summary = [ordered]@{
                disposition = "EXPECTED_NON_PE_INPUT_REFUSED_BY_RAW_PE_PARSER"
                positive_verification = $false
                refusal_code = "DOS_MZ_HEADER_REQUIRED"
            }
        }
        else {
            if ($Plan["helper_contract"] -isnot [Collections.IDictionary]) { Throw-MrieRawVerifierFault -Code "RAW_MODE_HELPER_CONTRACT_REQUIRED" }
            $contractBytes = ConvertTo-MrieRawCanonicalJsonBytes -Value $Plan["helper_contract"] -MaximumBytes 1048576
            try { $contractHash = Get-MrieRawSha256 -Bytes $contractBytes }
            finally { [Array]::Clear($contractBytes, 0, $contractBytes.Length) }
            $rule98Summary = Read-MrieRawHelperImage -CSharpBytes ([byte[]]$payloads[0]["bytes"]) -DllBytes ([byte[]]$payloads[1]["bytes"]) -ProvenanceBytes ([byte[]]$payloads[2]["bytes"]) -Contract ([Collections.IDictionary]$Plan["helper_contract"]) -Bounds $bounds -MonotonicDeadlineTicks $MonotonicDeadlineTicks
        }
        $result = [ordered]@{
            action_id = [string]$Plan["action_id"]
            assurance_disclosures = New-MrieRawAssuranceDisclosures
            attempt_count = [int64]$Plan["attempt_count"]
            contract_sha256 = $contractHash
            expected_refusal = $expectedRefusal
            mode = $mode
            payload_identities = $payloadIdentityArray
            rule98_summary = $rule98Summary
            schema = $script:MrieRawResultSchema
            source_envelope_byte_count = [int64]$Plan["source_envelope_byte_count"]
            source_envelope_path = $source
            source_envelope_sha256 = $initialHash
            status = $expectedOutcome
        }
        $resultBytes = ConvertTo-MrieRawCanonicalJsonBytes -Value $result -MaximumBytes ([int]$bounds["result_or_terminal_bytes"])
        try {
            $published = Write-MrieRawCreateOnceResult -ResultBytes $resultBytes -ResultPath ([string]$Plan["result_path"]) -ResultPendingPath ([string]$Plan["result_pending_path"]) -EvidenceRoot $evidence -SourceStream $sourceStream -ExpectedSourceByteCount ([int64]$Plan["source_envelope_byte_count"]) -ExpectedSourceSha256 $initialHash -MaximumBytes ([int64]$bounds["result_or_terminal_bytes"]) -MonotonicDeadlineTicks $MonotonicDeadlineTicks
            return [ordered]@{
                expected_refusal = $expectedRefusal
                payload_identities = $payloadIdentityArray
                result_byte_count = [int64]$published["result_byte_count"]
                result_path = [string]$published["result_path"]
                result_sha256 = [string]$published["result_sha256"]
                status = $expectedOutcome
            }
        }
        finally { [Array]::Clear($resultBytes, 0, $resultBytes.Length) }
    }
    catch { $sourcePrimaryError = $_ }
    finally {
        try {
            if ($null -ne $envelope) {
                foreach ($payload in @($envelope["payloads"])) { if ($payload["bytes"] -is [byte[]]) { [Array]::Clear([byte[]]$payload["bytes"], 0, ([byte[]]$payload["bytes"]).Length) } }
            }
        }
        catch { $sourceCleanupError = $_ }
        try { if ($null -ne $envelopeBytes) { [Array]::Clear($envelopeBytes, 0, $envelopeBytes.Length) } }
        catch { if ($null -eq $sourceCleanupError) { $sourceCleanupError = $_ } }
        if ($null -ne $sourceStream) {
            Close-MrieRawDisposable -Disposable $sourceStream -Stage "SOURCE_STREAM" -MonotonicDeadlineTicks $MonotonicDeadlineTicks -PreservePrimary:($null -ne $sourcePrimaryError -or $null -ne $sourceCleanupError)
        }
        if ($null -eq $sourcePrimaryError -and $null -ne $sourceCleanupError) { throw $sourceCleanupError }
    }
    if ($null -ne $sourcePrimaryError) { throw $sourcePrimaryError }
    }
    finally { $script:MrieRawActiveDeadlineTicks = [int64]0 }
}
