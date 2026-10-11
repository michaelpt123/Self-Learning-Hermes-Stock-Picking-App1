[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("REHEARSE_TOOL")]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$RequestPath,

    [Parameter(ValueFromRemainingArguments = $true)]
    [object[]]$UnexpectedArguments = @()
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

if ($UnexpectedArguments.Count -ne 0) {
    throw "Unexpected positional arguments are prohibited."
}

$script:createOnceCommittedFailure = $false
$script:createOnceRecoveryIdentities = @()
$script:pendingCreateOnceRecoveryIdentity = $null

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$boundaryBase = Join-Path $projectRoot "reports\ir-s1-boundary"
$utf8 = New-Object System.Text.UTF8Encoding($false, $true)
$maxRecordBytes = 65536
$brokerFailureDiagnosticMaximumBytes = 4095
$maxGoverningIdentityBytes = 16777216
$commandMaximumDurationMilliseconds = 10000
$firstCommandReadinessTimeoutMilliseconds = 8000
$jobReconciliationTimeoutMilliseconds = 5000
$monitorOverrunForcedObservationMilliseconds = 5500
$monitorOverrunReconciliationTimeoutMilliseconds = 1000
$monitorOverrunPublicationReserveMilliseconds = 1000
$monitorOverrunRequiredBudgetMilliseconds = 7500
$commandDescriptorSchema = "mrie.ir_s1_command_descriptor.v1"
$deadlineTransitionPermitSchema = "mrie.ir_s1_deadline_transition_permit.v2"
$childIdentityScheme = "PID_AND_PROCESS_CREATION_FILETIME_UTC"
$frozenCommandProfileId = "WINDOWS_POWERSHELL_NO_PROFILE_NONINTERACTIVE_V1"
$frozenCommandCreationFlags = 134218756
$shortFixtureDeadlineMilliseconds = 2500
$transitionFixtureDeadlineMilliseconds = 9000
$batchFlushFixtureDeadlineMilliseconds = 6000
$timeoutScenarioRegistrySha256 = "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052"
$shortFixtureDeadlineScenarioRegistrySha256 = "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB"
$transitionFixtureDeadlineScenarioRegistrySha256 = "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"
$timeoutScenarios = @(
    "batch_flush_deadline_crossing",
    "command_timeout",
    "completion_handoff_deadline_crossing",
    "deadline_cadence_collision",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "hung_ordinary_command",
    "next_deadline_transition_pause",
    "posttermination_observation_failure"
)
$shortFixtureDeadlineScenarios = @(
    "batch_flush_deadline_crossing",
    "command_timeout",
    "deadline_cadence_collision",
    "posttermination_observation_failure"
)
$transitionFixtureDeadlineScenarios = @(
    "completion_handoff_deadline_crossing",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "next_deadline_transition_pause"
)
$continuousCadenceMilliseconds = 500
$capacityMaximumCommands = 2
$capacityMaximumSamplesPerCommand = 20
$capacityMaximumSamplesTotal = 40
$capacitySamplesPerBatch = 20
$capacityFixtureSamplesPerBatch = 19
$fullBatchFixtureSamplesPerBatch = 10
$capacityMaximumBatchesPerCommand = 2
$capacityMaximumBatchesTotal = 4
$capacityFixedPreInventoryRecords = 49
$capacityMaximumInventoryMembers = 53
$capacityMaximumFinalJsonRecords = 56
$capacityHardRootEntryCap = 60
$capacityHardEvidenceByteCeiling = 8388608
$capacityCalculatedEvidenceBytes = 3705017
$capacityCalculatedBrokerRetainedIdentityMax = 81
$capacityFixtureBrokerRetainedIdentityPeak = 66
$capacityFixtureCoordinatorRetainedIdentityPeak = 56
$capacityFixtureAggregateHandlePeakWithAuxiliary = 154
$capacityFixtureSamplesPerCommand = 20
$capacityFixtureTotalSamples = 40
$capacityFixtureTotalBatches = 4
$capacityFixtureInventoryMembers = 38
$capacityFixtureFinalJsonRecords = 41
$capacityFixtureFinalPhaseByteBound = 2556750
$capacityMaximumStateRootCharacters = 184
$capacityMaximumDerivedPathCharacters = 228
$capacityMaximumRehearsalIdCharacters = 48
$capacityHardPathCharacters = 240
$continuousClassificationByEvidenceState = @{
    "ACTUAL_MONOTONIC_REVALIDATION|MATCH" = "ORDINARY_MONITORING_MATCH"
    "ACTUAL_MONOTONIC_REVALIDATION|DRIFT" = "ORDINARY_MONITORING_DRIFT"
    "SYNTHETIC_CAPACITY_BOUNDARY|MATCH" = "SYNTHETIC_CAPACITY_MATCH"
}
$capacityRetainedIdentityCapPerProcess = 128
$capacityAuxiliaryHandleCapPerProcess = 16
$capacityAggregateSupervisoryHandleCap = 288

if (
    $monitorOverrunForcedObservationMilliseconds -ne
        (($fullBatchFixtureSamplesPerBatch + 1) * $continuousCadenceMilliseconds) -or
    $monitorOverrunRequiredBudgetMilliseconds -ne
        ($monitorOverrunForcedObservationMilliseconds +
            $monitorOverrunReconciliationTimeoutMilliseconds +
            $monitorOverrunPublicationReserveMilliseconds) -or
    $monitorOverrunRequiredBudgetMilliseconds -ge $commandMaximumDurationMilliseconds
) {
    throw "The monitor-overrun containment budget is inconsistent."
}
$pathIdentityRegistry = New-Object 'System.Collections.Generic.Dictionary[string,object]' ([System.StringComparer]::OrdinalIgnoreCase)
$script:retainedIdentityPeak = 0
$script:retainedIdentityNewAcquisitions = 0
$script:retainedIdentityReleases = 0
$script:retainedIdentityReuses = 0
$script:evidenceAdmissionEnabled = $false
$script:evidenceProvenance = @{}
$script:recordContractRecords = @()

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch."
}

function Assert-ExactProperties {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [string[]]$Expected,

        [Parameter(Mandatory = $true)]
        [string]$Label
    )

    if ($null -eq $Value) {
        throw "$Label is absent."
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $actual = @(
            $Value.Keys |
                ForEach-Object { [string] $_ } |
                Sort-Object
        )
    }
    else {
        $actual = @($Value.PSObject.Properties.Name | Sort-Object)
    }
    $wanted = @($Expected | Sort-Object)
    if ($null -ne (Compare-Object -ReferenceObject $wanted -DifferenceObject $actual)) {
        throw "$Label has an invalid field set."
    }
}

function Assert-SafeIdentifier {
    param([Parameter(Mandatory = $true)][string]$Value)

    if ($Value -cnotmatch "^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$") {
        throw "The rehearsal identifier is invalid."
    }
}

function Assert-NoReparseChain {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][bool]$LeafIsFile
    )

    $full = [System.IO.Path]::GetFullPath($Path)
    $rootFull = [System.IO.Path]::GetFullPath($projectRoot).TrimEnd("\")
    if (-not $full.StartsWith($rootFull + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "A governed path escaped the project root."
    }
    $relative = $full.Substring($rootFull.Length + 1)
    if ($relative.Contains(":")) {
        throw "Alternate path streams are prohibited."
    }
    $cursor = $rootFull
    $parts = @($relative.Split("\"))
    for ($index = 0; $index -lt $parts.Count; $index++) {
        $cursor = Join-Path $cursor $parts[$index]
        $item = Get-Item -LiteralPath $cursor -Force
        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Reparse traversal is prohibited."
        }
        $isLeaf = $index -eq ($parts.Count - 1)
        if ($isLeaf -and $LeafIsFile -and $item.PSIsContainer) {
            throw "The governed leaf has the wrong type."
        }
        if ($isLeaf -and -not $LeafIsFile -and -not $item.PSIsContainer) {
            throw "The governed leaf has the wrong type."
        }
        if (-not $isLeaf -and -not $item.PSIsContainer) {
            throw "A governed ancestor has the wrong type."
        }
    }
    return $full
}

function Compare-IrS1UnicodeScalarString {
    param(
        [Parameter(Mandatory = $true)][string]$Left,
        [Parameter(Mandatory = $true)][string]$Right
    )

    $leftIndex = 0
    $rightIndex = 0
    while ($leftIndex -lt $Left.Length -and $rightIndex -lt $Right.Length) {
        $leftUnit = [int]$Left[$leftIndex]
        if ($leftUnit -ge 0xD800 -and $leftUnit -le 0xDBFF) {
            if (
                $leftIndex + 1 -ge $Left.Length -or
                [int]$Left[$leftIndex + 1] -lt 0xDC00 -or
                [int]$Left[$leftIndex + 1] -gt 0xDFFF
            ) { throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates." }
            $leftScalar = 0x10000 + (($leftUnit - 0xD800) * 0x400) + ([int]$Left[$leftIndex + 1] - 0xDC00)
            $leftIndex += 2
        }
        elseif ($leftUnit -ge 0xDC00 -and $leftUnit -le 0xDFFF) {
            throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates."
        }
        else { $leftScalar = $leftUnit; $leftIndex++ }
        $rightUnit = [int]$Right[$rightIndex]
        if ($rightUnit -ge 0xD800 -and $rightUnit -le 0xDBFF) {
            if (
                $rightIndex + 1 -ge $Right.Length -or
                [int]$Right[$rightIndex + 1] -lt 0xDC00 -or
                [int]$Right[$rightIndex + 1] -gt 0xDFFF
            ) { throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates." }
            $rightScalar = 0x10000 + (($rightUnit - 0xD800) * 0x400) + ([int]$Right[$rightIndex + 1] - 0xDC00)
            $rightIndex += 2
        }
        elseif ($rightUnit -ge 0xDC00 -and $rightUnit -le 0xDFFF) {
            throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates."
        }
        else { $rightScalar = $rightUnit; $rightIndex++ }
        if ($leftScalar -lt $rightScalar) { return -1 }
        if ($leftScalar -gt $rightScalar) { return 1 }
    }
    if ($leftIndex -lt $Left.Length) { return 1 }
    if ($rightIndex -lt $Right.Length) { return -1 }
    return 0
}

function ConvertTo-IrS1CanonicalJson {
    param(
        [Parameter(Mandatory = $true)][AllowNull()][AllowEmptyCollection()][object]$Value,
        [int]$Depth = 0,
        [AllowNull()][System.Collections.ArrayList]$Ancestors = $null
    )

    if ($Depth -gt 12) { throw "Canonical JSON nesting exceeds depth 12." }
    if ($null -eq $Ancestors) { $Ancestors = [System.Collections.ArrayList]::new() }
    if ($null -eq $Value) { return "null" }
    if ($Value -is [bool]) { return $(if ($Value) { "true" } else { "false" }) }
    if ($Value -is [string]) {
        $builder = [System.Text.StringBuilder]::new()
        [void]$builder.Append([char]34)
        for ($index = 0; $index -lt $Value.Length; $index++) {
            $unit = [int]$Value[$index]
            if ($unit -ge 0xD800 -and $unit -le 0xDBFF) {
                if (
                    $index + 1 -ge $Value.Length -or
                    [int]$Value[$index + 1] -lt 0xDC00 -or
                    [int]$Value[$index + 1] -gt 0xDFFF
                ) { throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates." }
                [void]$builder.Append($Value[$index])
                $index++
                [void]$builder.Append($Value[$index])
                continue
            }
            if ($unit -ge 0xDC00 -and $unit -le 0xDFFF) {
                throw "Canonical JSON strings may not contain unpaired UTF-16 surrogates."
            }
            if ($unit -eq 8) { [void]$builder.Append('\b'); continue }
            if ($unit -eq 9) { [void]$builder.Append('\t'); continue }
            if ($unit -eq 10) { [void]$builder.Append('\n'); continue }
            if ($unit -eq 12) { [void]$builder.Append('\f'); continue }
            if ($unit -eq 13) { [void]$builder.Append('\r'); continue }
            if ($unit -eq 34) {
                [void]$builder.Append('\')
                [void]$builder.Append([char]34)
                continue
            }
            if ($unit -eq 92) { [void]$builder.Append('\\'); continue }
            if ($unit -lt 0x20) {
                [void]$builder.Append('\u')
                [void]$builder.Append($unit.ToString("x4", [System.Globalization.CultureInfo]::InvariantCulture))
            }
            else { [void]$builder.Append($Value[$index]) }
        }
        [void]$builder.Append([char]34)
        return $builder.ToString()
    }
    if (
        $Value -is [sbyte] -or
        $Value -is [int16] -or
        $Value -is [int32] -or
        $Value -is [int64]
    ) { return ([int64]$Value).ToString([System.Globalization.CultureInfo]::InvariantCulture) }
    if ($Value -is [decimal] -or $Value -is [single] -or $Value -is [double]) {
        throw "Canonical JSON prohibits floating-point and decimal numbers."
    }
    $isArray = $Value -is [System.Array]
    $isDictionary = $Value -is [System.Collections.IDictionary]
    $isObject = $Value -is [System.Management.Automation.PSCustomObject]
    if (-not $isArray -and -not $isDictionary -and -not $isObject) {
        throw "Canonical JSON encountered an unsupported value type."
    }
    foreach ($ancestor in $Ancestors) {
        if ([object]::ReferenceEquals($ancestor, $Value)) {
            throw "Canonical JSON cyclic containers are prohibited."
        }
    }
    [void]$Ancestors.Add($Value)
    try {
        $builder = [System.Text.StringBuilder]::new()
        if ($isArray) {
            if ($Value.Rank -ne 1) { throw "Canonical JSON permits only one-dimensional arrays." }
            [void]$builder.Append('[')
            for ($index = 0; $index -lt $Value.Length; $index++) {
                if ($index -ne 0) { [void]$builder.Append(',') }
                [void]$builder.Append((ConvertTo-IrS1CanonicalJson -Value $Value.GetValue($index) -Depth ($Depth + 1) -Ancestors $Ancestors))
            }
            [void]$builder.Append(']')
            return $builder.ToString()
        }
        $keys = [System.Collections.Generic.List[string]]::new()
        $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
        if ($isDictionary) {
            foreach ($key in $Value.Keys) {
                if ($key -isnot [string] -or -not $seen.Add($key)) {
                    throw "Canonical JSON object keys must be unique strings."
                }
                $keys.Add($key)
            }
        }
        else {
            foreach ($property in @($Value.PSObject.Properties)) {
                $key = [string]$property.Name
                if (-not $seen.Add($key)) { throw "Canonical JSON object keys must be unique strings." }
                $keys.Add($key)
            }
        }
        for ($index = 1; $index -lt $keys.Count; $index++) {
            $candidate = $keys[$index]
            $position = $index - 1
            while (
                $position -ge 0 -and
                (Compare-IrS1UnicodeScalarString -Left $keys[$position] -Right $candidate) -gt 0
            ) {
                $keys[$position + 1] = $keys[$position]
                $position--
            }
            $keys[$position + 1] = $candidate
        }
        [void]$builder.Append('{')
        for ($index = 0; $index -lt $keys.Count; $index++) {
            if ($index -ne 0) { [void]$builder.Append(',') }
            $key = $keys[$index]
            [void]$builder.Append((ConvertTo-IrS1CanonicalJson -Value $key -Depth ($Depth + 1) -Ancestors $Ancestors))
            [void]$builder.Append(':')
            if ($isDictionary) {
                $entry = $Value[$key]
            }
            else {
                $entry = $Value.PSObject.Properties[$key].Value
            }
            [void]$builder.Append((ConvertTo-IrS1CanonicalJson -Value $entry -Depth ($Depth + 1) -Ancestors $Ancestors))
        }
        [void]$builder.Append('}')
        return $builder.ToString()
    }
    finally { $Ancestors.RemoveAt($Ancestors.Count - 1) }
}

function ConvertTo-CanonicalBytes {
    param([Parameter(Mandatory = $true)][AllowNull()][AllowEmptyCollection()][object]$Value)

    return $utf8.GetBytes((ConvertTo-IrS1CanonicalJson -Value $Value))
}

function Get-Sha256Hex {
    param([Parameter(Mandatory = $true)][AllowEmptyCollection()][byte[]]$Bytes)

    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($algorithm.ComputeHash($Bytes))).Replace("-", "")
    }
    finally {
        $algorithm.Dispose()
    }
}

function ConvertTo-BrokerDiagnosticScalarMessage {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Message
    )

    $builder = New-Object System.Text.StringBuilder
    $repaired = $false
    for ($index = 0; $index -lt $Message.Length; $index++) {
        $character = $Message[$index]
        if ([char]::IsHighSurrogate($character)) {
            if (
                $index + 1 -lt $Message.Length -and
                [char]::IsLowSurrogate($Message[$index + 1])
            ) {
                [void]$builder.Append($character)
                [void]$builder.Append($Message[$index + 1])
                $index++
            }
            else {
                [void]$builder.Append([char]0xFFFD)
                $repaired = $true
            }
        }
        elseif ([char]::IsLowSurrogate($character)) {
            [void]$builder.Append([char]0xFFFD)
            $repaired = $true
        }
        else {
            [void]$builder.Append($character)
        }
    }
    return [pscustomobject]@{
        Message = $builder.ToString()
        Repaired = $repaired
    }
}

function New-BrokerFailureDiagnostic {
    param(
        [Parameter(Mandatory = $true)]
        [System.Exception]$Exception,

        [Parameter(Mandatory = $true)]
        [ValidateSet(
            "VALIDATE_AUTHORIZATION_RECORD",
            "VALIDATE_GOVERNING_IDENTITY_RECORD",
            "ORCHESTRATE_REHEARSAL",
            "CONTINUOUS_CHILD_MONITORING",
            "COMMAND_COMPLETION_HANDOFF",
            "TERMINATE_AND_CLEANUP",
            "PUBLISH_INVENTORY",
            "PUBLISH_TERMINAL"
        )]
        [string]$Stage
    )

    $originalMessage = [string]$Exception.Message
    $scalarMessage = ConvertTo-BrokerDiagnosticScalarMessage -Message $originalMessage
    $normalizedMessage = [string]$scalarMessage.Message
    $rawMessage = $normalizedMessage
    if ($rawMessage.Length -eq 0) {
        $rawMessage = "Exception message was empty."
    }
    $redactedMessage = $rawMessage
    if ($null -ne $stateRoot -and $stateRoot.Length -gt 0) {
        $redactedMessage = $redactedMessage.Replace($stateRoot, "<STATE_ROOT>")
    }
    $redactedMessage = $redactedMessage.Replace($projectRoot, "<PROJECT_ROOT>")
    $redactedMessage = [regex]::Replace($redactedMessage, '[\p{Cc}]', "?")
    $messageTruncated = $redactedMessage.Length -gt 1024
    if ($messageTruncated) {
        $prefixLength = 1024
        if (
            [char]::IsHighSurrogate($redactedMessage[$prefixLength - 1]) -and
            [char]::IsLowSurrogate($redactedMessage[$prefixLength])
        ) {
            $prefixLength--
        }
        $redactedMessage = $redactedMessage.Substring(0, $prefixLength)
    }
    $exceptionType = $Exception.GetType().FullName
    if (
        $exceptionType.Length -lt 1 -or
        $exceptionType.Length -gt 256 -or
        $exceptionType -cnotmatch '\A[A-Za-z_][A-Za-z0-9_.+`]*\z'
    ) {
        $exceptionType = "System.Exception"
    }
    $diagnostic = [ordered]@{
        exception_hresult = [int]$Exception.HResult
        exception_message_prefix = $redactedMessage
        exception_message_scalar_repaired = [bool]$scalarMessage.Repaired
        exception_message_sha256 = Get-Sha256Hex -Bytes ($utf8.GetBytes($normalizedMessage))
        exception_message_truncated = $messageTruncated
        exception_type = $exceptionType
        schema = "mrie.ir_s1_broker_failure_diagnostic.v2"
        stage = $Stage
    }
    if ((ConvertTo-CanonicalBytes -Value $diagnostic).Length -gt $brokerFailureDiagnosticMaximumBytes) {
        throw "The bounded broker failure diagnostic exceeds its byte limit."
    }
    return $diagnostic
}

function Write-BrokerFailureDiagnosticToStandardError {
    param([Parameter(Mandatory = $true)][object]$Diagnostic)

    $diagnosticBytes = ConvertTo-CanonicalBytes -Value $Diagnostic
    if ($diagnosticBytes.Length -gt $brokerFailureDiagnosticMaximumBytes) {
        throw "The bounded broker failure diagnostic exceeds its byte limit."
    }
    $framedBytes = New-Object byte[] ($diagnosticBytes.Length + 1)
    [System.Buffer]::BlockCopy(
        $diagnosticBytes,
        0,
        $framedBytes,
        0,
        $diagnosticBytes.Length
    )
    $framedBytes[$diagnosticBytes.Length] = 10
    $standardError = [Console]::OpenStandardError()
    $standardError.Write($framedBytes, 0, $framedBytes.Length)
    $standardError.Flush()
}

$timeoutScenarioRegistryBytes = ConvertTo-CanonicalBytes -Value $timeoutScenarios
if (
    $timeoutScenarioRegistryBytes.Length -ne 276 -or
    (Get-Sha256Hex -Bytes $timeoutScenarioRegistryBytes) -cne $timeoutScenarioRegistrySha256
) { throw "The frozen timeout-scenario registry identity is invalid." }
$shortFixtureDeadlineScenarioRegistryBytes = ConvertTo-CanonicalBytes `
    -Value $shortFixtureDeadlineScenarios
if (
    $shortFixtureDeadlineScenarioRegistryBytes.Length -ne 118 -or
    (Get-Sha256Hex -Bytes $shortFixtureDeadlineScenarioRegistryBytes) -cne
        $shortFixtureDeadlineScenarioRegistrySha256
) { throw "The frozen short-fixture deadline registry identity is invalid." }
$transitionFixtureDeadlineScenarioRegistryBytes = ConvertTo-CanonicalBytes `
    -Value $transitionFixtureDeadlineScenarios
if (
    $transitionFixtureDeadlineScenarioRegistryBytes.Length -ne 135 -or
    (Get-Sha256Hex -Bytes $transitionFixtureDeadlineScenarioRegistryBytes) -cne
        $transitionFixtureDeadlineScenarioRegistrySha256
) { throw "The frozen transition-fixture deadline registry identity is invalid." }

function ConvertTo-CheckedMonotonicTicks {
    param([Parameter(Mandatory = $true)][long]$Milliseconds)

    $frequency = [long][System.Diagnostics.Stopwatch]::Frequency
    if ($Milliseconds -le 0 -or $frequency -le 0) {
        throw "A monotonic duration must be positive."
    }
    if ($Milliseconds -gt ([Int64]::MaxValue / $frequency)) {
        throw "A monotonic duration overflowed Int64 multiplication."
    }
    $product = [long]($Milliseconds * $frequency)
    $ticks = [long]($product / 1000)
    if (($product % 1000) -ne 0) {
        if ($ticks -eq [Int64]::MaxValue) {
            throw "A monotonic duration overflowed Int64 rounding."
        }
        $ticks++
    }
    if ($ticks -le 0) {
        throw "A monotonic duration truncated to a nonpositive tick count."
    }
    return $ticks
}

function Add-CheckedMonotonicTicks {
    param(
        [Parameter(Mandatory = $true)][long]$StartTicks,
        [Parameter(Mandatory = $true)][long]$DurationTicks
    )

    if (
        $StartTicks -le 0 -or
        $DurationTicks -le 0 -or
        $StartTicks -gt ([Int64]::MaxValue - $DurationTicks)
    ) {
        throw "A monotonic deadline is invalid or overflows Int64."
    }
    return [long]($StartTicks + $DurationTicks)
}

function Wait-UntilIrS1MonotonicTicks {
    param([Parameter(Mandatory = $true)][long]$TargetTicks)

    $frequency = [long][System.Diagnostics.Stopwatch]::Frequency
    if ($TargetTicks -le 0 -or $frequency -le 0) {
        throw "A monotonic fixture target is invalid."
    }
    while ($true) {
        $observedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($observedTicks -ge $TargetTicks) {
            return
        }
        $remainingTicks = $TargetTicks - $observedTicks
        $remainingMilliseconds = [int][System.Math]::Ceiling(
            ([decimal]$remainingTicks * [decimal]1000) / [decimal]$frequency
        )
        Start-Sleep -Milliseconds (
            [System.Math]::Max(1, [System.Math]::Min(20, $remainingMilliseconds))
        )
    }
}

function Get-IrS1CapacityContract {
    $frequency = [long][System.Diagnostics.Stopwatch]::Frequency
    $deadlineTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $commandMaximumDurationMilliseconds
    $cadenceTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $continuousCadenceMilliseconds
    if ($deadlineTicks -le 0 -or $cadenceTicks -le 0) {
        throw "The evidence-capacity monotonic inputs are invalid."
    }
    $maxSamples = [long](
        1L + [long][System.Math]::Floor(
            ([decimal]($deadlineTicks - 1L)) / [decimal]$cadenceTicks
        )
    )
    $ordinaryMaxBatchesPerCommand = [long][System.Math]::Ceiling(
        [decimal]$maxSamples / [decimal]$capacitySamplesPerBatch
    )
    $capacityFixtureMaxBatchesPerCommand = [long][System.Math]::Ceiling(
        [decimal]$maxSamples / [decimal]$capacityFixtureSamplesPerBatch
    )
    $maxBatchesPerCommand = [long][System.Math]::Max(
        $ordinaryMaxBatchesPerCommand,
        $capacityFixtureMaxBatchesPerCommand
    )
    if (
        $maxSamples -ne $capacityMaximumSamplesPerCommand -or
        $ordinaryMaxBatchesPerCommand -ne 1 -or
        $capacityFixtureMaxBatchesPerCommand -ne 2 -or
        $maxBatchesPerCommand -ne $capacityMaximumBatchesPerCommand -or
        ($capacitySamplesPerBatch * $continuousCadenceMilliseconds) -ne
            $commandMaximumDurationMilliseconds -or
        ($capacityFixtureSamplesPerBatch + 1) -ne $maxSamples -or
        (2 * $fullBatchFixtureSamplesPerBatch) -ne $maxSamples -or
        ([long]$capacitySamplesPerBatch * $cadenceTicks) -lt $deadlineTicks
    ) {
        throw "The half-open cadence does not equal the authorized sample and batch capacity."
    }
    $maxSamplesTotal = [long]($capacityMaximumCommands * $capacityMaximumSamplesPerCommand)
    $maxBatchesTotal = [long]($capacityMaximumCommands * $capacityMaximumBatchesPerCommand)
    $inventoryMembers = [long]($capacityFixedPreInventoryRecords + $maxBatchesTotal)
    $finalJsonRecords = [long]($inventoryMembers + 3L)
    if (
        $maxSamplesTotal -ne $capacityMaximumSamplesTotal -or
        $maxBatchesTotal -ne $capacityMaximumBatchesTotal -or
        $inventoryMembers -ne $capacityMaximumInventoryMembers -or
        $finalJsonRecords -ne $capacityMaximumFinalJsonRecords
    ) {
        throw "The evidence-capacity arithmetic is inconsistent."
    }
    return [ordered]@{
        aggregate_supervisory_handle_cap = $capacityAggregateSupervisoryHandleCap
        auxiliary_handle_cap_per_process = $capacityAuxiliaryHandleCapPerProcess
        cadence_milliseconds = $continuousCadenceMilliseconds
        cadence_ticks = $cadenceTicks.ToString()
        calculated_broker_retained_identity_max = $capacityCalculatedBrokerRetainedIdentityMax
        calculated_evidence_bytes = $capacityCalculatedEvidenceBytes
        calculated_max_samples_per_command = [int]$maxSamples
        capacity_fixture_aggregate_handle_peak_with_auxiliary = $capacityFixtureAggregateHandlePeakWithAuxiliary
        capacity_fixture_broker_retained_identity_peak = $capacityFixtureBrokerRetainedIdentityPeak
        capacity_fixture_coordinator_retained_identity_peak = $capacityFixtureCoordinatorRetainedIdentityPeak
        capacity_fixture_final_json_records = $capacityFixtureFinalJsonRecords
        capacity_fixture_final_phase_byte_bound = $capacityFixtureFinalPhaseByteBound
        capacity_fixture_inventory_members = $capacityFixtureInventoryMembers
        capacity_fixture_samples_per_command = $capacityFixtureSamplesPerCommand
        capacity_fixture_total_batches = $capacityFixtureTotalBatches
        capacity_fixture_total_samples = $capacityFixtureTotalSamples
        command_deadline_milliseconds = $commandMaximumDurationMilliseconds
        command_deadline_ticks = $deadlineTicks.ToString()
        fixed_preinventory_records = $capacityFixedPreInventoryRecords
        hard_evidence_byte_ceiling = $capacityHardEvidenceByteCeiling
        hard_path_characters = $capacityHardPathCharacters
        hard_root_entry_cap = $capacityHardRootEntryCap
        half_open_cadence_formula = "1+floor((D-1)/C)"
        inventory_fixed_bytes = 1024
        inventory_item_max_bytes = 640
        inventory_max_bytes = 34997
        maximum_batches_per_command = $capacityMaximumBatchesPerCommand
        maximum_batches_total = $capacityMaximumBatchesTotal
        maximum_commands = $capacityMaximumCommands
        maximum_derived_path_characters = $capacityMaximumDerivedPathCharacters
        maximum_final_json_records = $capacityMaximumFinalJsonRecords
        maximum_inventory_members = $capacityMaximumInventoryMembers
        maximum_samples_per_batch = $capacitySamplesPerBatch
        maximum_samples_per_command = $capacityMaximumSamplesPerCommand
        maximum_samples_total = $capacityMaximumSamplesTotal
        maximum_state_root_characters = $capacityMaximumStateRootCharacters
        monotonic_frequency = $frequency.ToString()
        publication_stages = @("PRE_INVENTORY", "INVENTORY_SEALING", "INVENTORY_SEALED", "TERMINAL_WRITING", "TERMINAL_WRITTEN", "OUTPUT_WRITTEN")
        record_max_bytes = $maxRecordBytes
        retained_identity_cap_per_process = $capacityRetainedIdentityCapPerProcess
        sample_max_bytes = 1900
        sample_batch_fixed_bytes = 2048
        sample_batch_max_bytes = 43018
        schema = "mrie.ir_s1_capacity_contract.v3"
        timeout_record_max_bytes = 8192
        timeout_tail_max_bytes = 45065
    }
}

function New-IrS1CanonicalCapacitySentinel {
    param(
        [Parameter(Mandatory = $true)][string]$Schema,
        [Parameter(Mandatory = $true)][int]$TargetBytes
    )

    $empty = ConvertTo-CanonicalBytes -Value ([ordered]@{ payload_padding = ""; schema = $Schema })
    if ($empty.Length -gt $TargetBytes) { throw "A canonical capacity sentinel target is too small." }
    $value = [ordered]@{ payload_padding = ("X" * ($TargetBytes - $empty.Length)); schema = $Schema }
    $bytes = ConvertTo-CanonicalBytes -Value $value
    if ($bytes.Length -ne $TargetBytes) {
        throw "A canonical capacity sentinel does not match its exact byte target."
    }
    return $bytes
}

function Assert-IrS1CapacityContract {
    param(
        [Parameter(Mandatory = $true)][int]$RequestedInventoryMembers,
        [Parameter(Mandatory = $true)][int]$ProspectiveRetainedIdentityMaximum
    )

    $contract = Get-IrS1CapacityContract
    $bytes = ConvertTo-CanonicalBytes -Value $contract
    $sha256 = Get-Sha256Hex -Bytes $bytes
    $sampleSentinelBytes = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_continuous_revalidation_sample.v1" -TargetBytes 1900
    $batchSentinelBytes = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_continuous_revalidation_batch.v2" `
        -TargetBytes (2048 + ($capacitySamplesPerBatch * $sampleSentinelBytes.Length) + $capacitySamplesPerBatch)
    $inventorySentinelBytes = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_evidence_inventory.v3" `
        -TargetBytes (1024 + ($capacityMaximumInventoryMembers * 640) + $capacityMaximumInventoryMembers)
    $timeoutTailSentinelBytes = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_command_timeout_observed.v5" `
        -TargetBytes (8192 + (($capacitySamplesPerBatch - 1) * $sampleSentinelBytes.Length) + ($capacitySamplesPerBatch - 1))
    $calculatedBrokerRetainedIdentities = 4 + 22 + $capacityMaximumInventoryMembers + 2
    $calculatedEvidenceBytes = (
        ($capacityMaximumInventoryMembers * $maxRecordBytes) +
        34997 + (3 * $maxRecordBytes) + 4
    )
    $calculatedRootEntryEnvelope = $capacityMaximumFinalJsonRecords + 1 + 2 + 1
    $calculatedFixtureTotalSamples = $capacityMaximumCommands * $capacityFixtureSamplesPerCommand
    $calculatedFixtureTotalBatches = $capacityMaximumCommands * $capacityMaximumBatchesPerCommand
    $calculatedFixtureInventoryMembers = 14 + 16 + $capacityFixtureTotalBatches + 4
    $calculatedFixtureInventoryBytes = (
        1024 + ($calculatedFixtureInventoryMembers * 640) + $calculatedFixtureInventoryMembers
    )
    $calculatedFixtureFinalRecords = $calculatedFixtureInventoryMembers + 3
    $calculatedFixtureBrokerPeak = 26 + $calculatedFixtureInventoryMembers + 2
    $calculatedFixtureFinalPhaseBytes = (
        (34 * $maxRecordBytes) +
        ($capacityFixtureTotalBatches * 43018) +
        $calculatedFixtureInventoryBytes + (2 * $maxRecordBytes)
    )
    $calculatedFixtureAggregatePeak = (
        $calculatedFixtureBrokerPeak +
        $capacityFixtureCoordinatorRetainedIdentityPeak +
        (2 * $capacityAuxiliaryHandleCapPerProcess)
    )
    if (
        $RequestedInventoryMembers -ne $capacityMaximumInventoryMembers -or
        $ProspectiveRetainedIdentityMaximum -ne $capacityCalculatedBrokerRetainedIdentityMax -or
        $calculatedBrokerRetainedIdentities -ne $capacityCalculatedBrokerRetainedIdentityMax -or
        $calculatedEvidenceBytes -ne $capacityCalculatedEvidenceBytes -or
        $calculatedRootEntryEnvelope -ne $capacityHardRootEntryCap -or
        $capacityCalculatedBrokerRetainedIdentityMax -ge $capacityRetainedIdentityCapPerProcess -or
        $capacityFixtureBrokerRetainedIdentityPeak -ne 66 -or
        $capacityFixtureCoordinatorRetainedIdentityPeak -ne 56 -or
        $capacityFixtureAggregateHandlePeakWithAuxiliary -ne 154 -or
        $capacityFixtureAggregateHandlePeakWithAuxiliary -gt $capacityAggregateSupervisoryHandleCap -or
        $capacityFixtureSamplesPerCommand -ne 20 -or
        $capacityFixtureSamplesPerCommand -ne $capacityMaximumSamplesPerCommand -or
        $capacityFixtureTotalSamples -ne 40 -or
        $capacityFixtureTotalSamples -ne $capacityMaximumSamplesTotal -or
        $calculatedFixtureTotalSamples -ne $capacityFixtureTotalSamples -or
        $capacityFixtureTotalBatches -ne 4 -or
        $capacityFixtureTotalBatches -ne $capacityMaximumBatchesTotal -or
        $calculatedFixtureTotalBatches -ne $capacityFixtureTotalBatches -or
        $calculatedFixtureInventoryBytes -ne 25382 -or
        ($capacityCalculatedBrokerRetainedIdentityMax + $capacityRetainedIdentityCapPerProcess + (2 * $capacityAuxiliaryHandleCapPerProcess)) -ne 241 -or
        241 -gt $capacityAggregateSupervisoryHandleCap -or
        $capacityFixtureInventoryMembers -ne 38 -or
        $calculatedFixtureInventoryMembers -ne $capacityFixtureInventoryMembers -or
        $capacityFixtureFinalJsonRecords -ne 41 -or
        $calculatedFixtureFinalRecords -ne $capacityFixtureFinalJsonRecords -or
        $capacityFixtureFinalPhaseByteBound -ne 2556750 -or
        $calculatedFixtureFinalPhaseBytes -ne $capacityFixtureFinalPhaseByteBound -or
        $calculatedFixtureBrokerPeak -ne $capacityFixtureBrokerRetainedIdentityPeak -or
        $calculatedFixtureAggregatePeak -ne $capacityFixtureAggregateHandlePeakWithAuxiliary -or
        $capacityMaximumFinalJsonRecords -gt $capacityHardRootEntryCap -or
        $capacityCalculatedEvidenceBytes -gt $capacityHardEvidenceByteCeiling -or
        $sampleSentinelBytes.Length -ne 1900 -or
        $batchSentinelBytes.Length -ne 40068 -or
        $batchSentinelBytes.Length -gt 43018 -or
        $inventorySentinelBytes.Length -ne 34997 -or
        $timeoutTailSentinelBytes.Length -ne 44311 -or
        $timeoutTailSentinelBytes.Length -gt 45065 -or
        $capacityAggregateSupervisoryHandleCap -ne (
            2 * ($capacityRetainedIdentityCapPerProcess + $capacityAuxiliaryHandleCapPerProcess)
        )
    ) {
        throw "The broker evidence capacity is infeasible before mutation or readiness."
    }
    return [pscustomobject]@{ Contract = $contract; Sha256 = $sha256 }
}

function Assert-IrS1StateCapacity {
    param([Parameter(Mandatory = $true)][ValidateNotNullOrEmpty()][string]$ProspectiveStateRoot)

    $root = [System.IO.Path]::GetFullPath($ProspectiveStateRoot)
    $maximumRoot = Join-Path $boundaryBase (("r" * $capacityMaximumRehearsalIdCharacters) + "-" + ("f" * 64))
    $maximumBatchPath = Join-Path $maximumRoot "continuous-revalidation-batch-0004.json"
    $maximumMutablePath = Join-Path $maximumRoot "mutable-backend-swap\retained-original.json"
    $templates = @((Get-IrS1RecordContractManifest).records | ForEach-Object { [string]$_.name_template })
    $relativePaths = @(
        foreach ($template in $templates) {
            $template.Replace("{ordinal4}", "0002").Replace("{batch4}", "0004")
        }
        "fake-policy-backend.json.replacement"
        "mutable-backend-swap\retained-original.json"
        "synthetic-capacity-boundary.bin"
        "mutable-backend-swap"
        "process-temp"
    )
    $derivedPaths = @($relativePaths | ForEach-Object { Join-Path $root $_ })
    $maximumDerived = [int](($derivedPaths | ForEach-Object { $_.Length } | Measure-Object -Maximum).Maximum)
    $mutableSentinel = Join-Path $root "mutable-backend-swap\retained-original.json"
    $batchSentinel = Join-Path $root "continuous-revalidation-batch-0004.json"
    $maximumPublicationPath = ($maximumMutablePath + ".pending").Length
    $prospectivePublicationPath = $maximumDerived + ".pending".Length
    if (
        $maximumRoot.Length -ne 184 -or
        $maximumBatchPath.Length -ne 224 -or
        $maximumMutablePath.Length -ne 228 -or
        $root.Length -gt $capacityMaximumStateRootCharacters -or
        $batchSentinel.Length -gt 224 -or
        $mutableSentinel.Length -gt 228 -or
        $maximumDerived -ne $mutableSentinel.Length -or
        $maximumDerived -gt $capacityMaximumDerivedPathCharacters -or
        $maximumPublicationPath -ne 236 -or
        $maximumPublicationPath -gt $capacityHardPathCharacters -or
        $prospectivePublicationPath -gt $capacityHardPathCharacters
    ) {
        throw "The evidence path capacity is infeasible before state-root creation."
    }
    return [pscustomobject]@{ MaximumDerivedPathCharacters = $maximumDerived; PathCount = $derivedPaths.Count }
}

function Get-IrS1RecordContractManifest {
    $specifications = @(
        @("authorization.json", "mrie.ir_s1_host_boundary_authorization.v1", "COORDINATOR", "CREATE_ONCE_BEFORE_BROKER"),
        @("barrier-ready.json", "mrie.ir_s1_fake_barrier_ready.v1", "BROKER", "CREATE_ONCE_AFTER_FAKE_POLICY_VALIDATION"),
        @("broker-cleanup-ready.json", "mrie.ir_s1_broker_cleanup_ready.v3", "BROKER", "CREATE_ONCE_AFTER_ZERO_PROCESS_FAKE_CLEANUP"),
        @("broker-started.json", "mrie.ir_s1_broker_started.v1", "BROKER", "CREATE_ONCE_AFTER_REQUEST_VALIDATION"),
        @("candidate-identities.json", "mrie.ir_s1_candidate_identities.v2", "COORDINATOR", "CREATE_ONCE_BEFORE_BROKER"),
        @("child-ready-{ordinal4}.json", "mrie.ir_s1_suspended_child.v2", "COORDINATOR", "CREATE_ONCE_AFTER_SUSPENDED_ASSIGNMENT"),
        @("child-running-{ordinal4}.json", "mrie.ir_s1_child_running.v2", "COORDINATOR", "CREATE_ONCE_AFTER_LEASE_CONSUMPTION"),
        @("cleanup-refused-active-job.json", "mrie.ir_s1_cleanup_refusal.v1", "BROKER", "CREATE_ONCE_ON_ACTIVE_CLEANUP_REFUSAL"),
        @("command-complete-{ordinal4}.json", "mrie.ir_s1_command_complete.v3", "COORDINATOR", "CREATE_ONCE_BEFORE_BOUND_DEADLINE_AFTER_COMMAND_EXIT"),
        @("command-deadline-{ordinal4}.json", "mrie.ir_s1_command_deadline.v5", "BROKER", "CREATE_ONCE_AFTER_RETAINED_CHILD_READINESS_BINDING"),
        @("command-output-{ordinal4}.json", "mrie.ir_s1_bounded_command_output.v3", "COORDINATOR", "CREATE_ONCE_BEFORE_BOUND_DEADLINE_AFTER_COMMAND_EXIT"),
        @("command-timeout-observed-{ordinal4}.json", "mrie.ir_s1_command_timeout_observed.v5", "BROKER", "CREATE_ONCE_AFTER_TERMINATE_FIRST_BOUNDED_RECONCILIATION"),
        @("continuous-revalidation-batch-{batch4}.json", "mrie.ir_s1_continuous_revalidation_batch.v2", "BROKER", "CREATE_ONCE_FOR_GOVERNED_PREDEADLINE_SAMPLE_BATCH_IN_GLOBAL_HASH_CHAIN"),
        @("drift-injection-{ordinal4}.json", "mrie.ir_s1_drift_injection.v1", "BROKER", "CREATE_ONCE_BEFORE_SYNTHETIC_DRIFT_INJECTION"),
        @("evidence-inventory.json", "mrie.ir_s1_evidence_inventory.v3", "BROKER", "CREATE_ONCE_AFTER_CLEANUP"),
        @("failure.json", "mrie.ir_s1_boundary_tool_failure.v3", "BROKER", "CREATE_ONCE_ON_BOUNDED_FAILURE"),
        @("fake-policy-backend.json", "mrie.ir_s1_project_local_fake_policy.v2", "BROKER", "EXACT_REPLACEMENT_FAKE_POLICY_TRANSITION"),
        @("fake-policy-cleanup.json", "mrie.ir_s1_fake_policy_cleanup.v4", "BROKER", "CREATE_ONCE_AFTER_ZERO_PROCESS_RECONCILIATION"),
        @("lease-consumed-{ordinal4}.json", "mrie.ir_s1_start_lease_consumed.v2", "COORDINATOR", "CREATE_ONCE_IMMEDIATELY_BEFORE_RESUME"),
        @("lease-rejected-{ordinal4}.json", "mrie.ir_s1_start_lease_rejection.v1", "COORDINATOR", "CREATE_ONCE_ON_INVALID_LEASE"),
        @("mutate-then-throw-observed.json", "mrie.ir_s1_mutate_then_throw_observed.v1", "BROKER", "CREATE_ONCE_AFTER_EXPECTED_FAKE_THROW"),
        @("mutation-intent.json", "mrie.ir_s1_fake_mutation_intent.v3", "BROKER", "CREATE_ONCE_BEFORE_FIRST_FAKE_MUTATION"),
        @("monitor-overrun-observed-{ordinal4}.json", "mrie.ir_s1_monitor_overrun.v6", "BROKER", "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE"),
        @("policy-tamper-observed.json", "mrie.ir_s1_fake_policy_tamper_proof.v1", "BROKER", "CREATE_ONCE_AFTER_ALL_IN_MEMORY_TAMPERS_REJECTED"),
        @("prestart-revalidation-{ordinal4}.json", "mrie.ir_s1_fake_prestart_revalidation.v1", "BROKER", "CREATE_ONCE_IMMEDIATELY_BEFORE_START_LEASE"),
        @("process-temp-cleanup.json", "mrie.ir_s1_process_temp_cleanup.v1", "COORDINATOR_OR_BROKER", "CREATE_ONCE_AFTER_ZERO_PROCESS_CLEANUP"),
        @("record-contracts.json", "mrie.ir_s1_record_contract_manifest.v3", "COORDINATOR", "CREATE_ONCE_BEFORE_AUTHORIZATION"),
        @("rehearsal-output-manifest.json", "mrie.ir_s1_rehearsal_output_manifest.v3", "COORDINATOR", "CREATE_ONCE_AFTER_TERMINAL_BEFORE_STDOUT"),
        @("request.json", "mrie.ir_s1_boundary_tool_request.v1", "COORDINATOR", "CREATE_ONCE_BEFORE_BROKER"),
        @("rule-disposition-ipv4.json", "mrie.ir_s1_fake_rule_disposition.v3", "BROKER", "CREATE_ONCE_BEFORE_FAKE_IPV4_MUTATION"),
        @("rule-disposition-ipv6.json", "mrie.ir_s1_fake_rule_disposition.v3", "BROKER", "CREATE_ONCE_BEFORE_FAKE_IPV6_MUTATION"),
        @("rule-final-success-ipv4.json", "mrie.ir_s1_fake_rule_final_success.v1", "BROKER", "CREATE_ONCE_AFTER_FAKE_IPV4_MUTATION_VALIDATION"),
        @("rule-final-success-ipv6.json", "mrie.ir_s1_fake_rule_final_success.v1", "BROKER", "CREATE_ONCE_AFTER_FAKE_IPV6_MUTATION_VALIDATION"),
        @("start-lease-{ordinal4}.json", "mrie.ir_s1_start_lease.v3", "BROKER", "CREATE_ONCE_AFTER_MONOTONIC_REVALIDATION_AND_BOUND_DEADLINE"),
        @("state-root-reservation.json", "mrie.ir_s1_state_root_reservation.v1", "COORDINATOR", "CREATE_ONCE_AFTER_STATE_ROOT_CREATION"),
        @("stop-request.json", "mrie.ir_s1_stop_request.v2", "COORDINATOR", "CREATE_ONCE_ON_COORDINATOR_FAILURE"),
        @("stop-slot-claim.json", "mrie.ir_s1_output_slot_claim.v1", "COORDINATOR", "CREATE_ONCE_AFTER_STATE_ROOT_RESERVATION"),
        @("synthetic-cleanup.json", "mrie.ir_s1_synthetic_cleanup.v2", "COORDINATOR_OR_BROKER", "CREATE_ONCE_AFTER_ZERO_PROCESS_CLEANUP_AND_COORDINATOR_PREINVENTORY_CLOSURE"),
        @("terminal-slot-claim.json", "mrie.ir_s1_output_slot_claim.v1", "COORDINATOR", "CREATE_ONCE_AFTER_STATE_ROOT_RESERVATION"),
        @("terminal.json", "mrie.ir_s1_boundary_tool_rehearsal.v8", "BROKER", "CREATE_ONCE_AFTER_EVIDENCE_INVENTORY"),
        @("unexpected-state.json", "mrie.ir_s1_stale_state_fixture.v1", "COORDINATOR", "CREATE_ONCE_FOR_STALE_STATE_FIXTURE")
    )
    $compactRecordContractBytes = ConvertTo-CanonicalBytes -Value @($specifications)
    if (
        $specifications.Count -ne 41 -or
        $compactRecordContractBytes.Length -ne 5086 -or
        (Get-Sha256Hex -Bytes $compactRecordContractBytes) -cne
            "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A"
    ) {
        throw "The compact IR-S1 record-contract tuple registry identity is invalid."
    }
    $records = @(
        foreach ($specification in $specifications) {
            $nameTemplate = [string]$specification[0]
            $publicationStage = if ($nameTemplate -ceq "evidence-inventory.json") {
                "INVENTORY_SEALED"
            }
            elseif ($nameTemplate -ceq "terminal.json") {
                "TERMINAL_WRITTEN"
            }
            elseif ($nameTemplate -ceq "rehearsal-output-manifest.json") {
                "OUTPUT_WRITTEN"
            }
            else {
                "PRE_INVENTORY"
            }
            $maxCount = if ($nameTemplate -ceq "continuous-revalidation-batch-{batch4}.json") {
                $capacityMaximumBatchesTotal
            }
            elseif ($nameTemplate.Contains("{ordinal4}")) {
                $capacityMaximumCommands
            }
            else {
                1
            }
            [ordered]@{
                inventory_member = ($publicationStage -ceq "PRE_INVENTORY")
                max_count = $maxCount
                max_bytes = $maxRecordBytes
                name_template = $nameTemplate
                publication_stage = $publicationStage
                schema = [string]$specification[1]
                transition = [string]$specification[3]
                writer = [string]$specification[2]
            }
        }
    )
    return [ordered]@{
        records = @($records)
        schema = "mrie.ir_s1_record_contract_manifest.v3"
    }
}

function Add-RetainedPathIdentity {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][bool]$Directory,
        [bool]$RequireSingleLink = $true,
        [switch]$Deletable,
        [switch]$PassThru
    )

    $canonicalPath = [System.IO.Path]::GetFullPath($Path).TrimEnd("\")
    if ($script:pathIdentityRegistry.ContainsKey($canonicalPath)) {
        $entry = $script:pathIdentityRegistry[$canonicalPath]
        if (
            [bool]$entry.Directory -ne $Directory -or
            [bool]$entry.RequireSingleLink -ne $RequireSingleLink -or
            [bool]$entry.Deletable -ne [bool]$Deletable
        ) {
            throw "A retained-path capability mismatch was rejected."
        }
        $entry.Identity.Revalidate()
        $script:retainedIdentityReuses++
        if ($PassThru) { return $entry.Identity }
        return
    }
    if ($script:pathIdentityRegistry.Count -ge $capacityRetainedIdentityCapPerProcess) {
        throw "The retained-identity registry capacity was exceeded before handle acquisition."
    }
    $identity = [MrieIrS1RetainedPath]::Open(
        $canonicalPath,
        $Directory,
        $RequireSingleLink,
        [bool]$Deletable
    )
    $script:pathIdentityRegistry.Add($canonicalPath, [pscustomobject]@{
        CanonicalPath = $canonicalPath
        Deletable = [bool]$Deletable
        Directory = $Directory
        Identity = $identity
        RequireSingleLink = $RequireSingleLink
    })
    $script:retainedIdentityNewAcquisitions++
    $script:retainedIdentityPeak = [System.Math]::Max(
        $script:retainedIdentityPeak, $script:pathIdentityRegistry.Count
    )
    if ($PassThru) {
        return $identity
    }
}

function Release-RetainedPathIdentity {
    param(
        [Parameter(Mandatory = $true)][object]$Identity,
        [switch]$Delete,
        [switch]$AbandonAfterProvenDrift
    )

    $matchedKey = $null
    $matchedEntry = $null
    foreach ($key in @($script:pathIdentityRegistry.Keys)) {
        $candidate = $script:pathIdentityRegistry[$key]
        if ([object]::ReferenceEquals($Identity, $candidate.Identity)) {
            if ($null -ne $matchedKey) { throw "A retained identity is registered more than once." }
            $matchedKey = $key
            $matchedEntry = $candidate
        }
    }
    if ($null -eq $matchedKey) { throw "The retained identity is not registered." }
    if (-not $AbandonAfterProvenDrift -and [bool]$Delete -ne [bool]$matchedEntry.Deletable) {
        throw "A retained-path release capability mismatch was rejected."
    }
    if (-not $AbandonAfterProvenDrift) { $Identity.Revalidate() }
    [void]$script:pathIdentityRegistry.Remove($matchedKey)
    try {
        if ($AbandonAfterProvenDrift) { $Identity.Dispose() }
        elseif ($Delete) { $Identity.DeleteExact() }
        else { $Identity.Dispose() }
    }
    finally { $script:retainedIdentityReleases++ }
}

function Assert-RetainedPathIdentities {
    foreach ($entry in @($script:pathIdentityRegistry.Values)) {
        $entry.Identity.Revalidate()
    }
}

function Read-StrictBytes {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][int]$Maximum,
        [object]$Identity = $null
    )

    if ($null -ne $Identity) {
        return $Identity.ReadAllBytes($Maximum)
    }

    $stream = New-Object System.IO.FileStream(
        $Path,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    try {
        if ($stream.Length -le 0 -or $stream.Length -gt $Maximum) {
            throw "A governed record has an invalid size."
        }
        $bytes = New-Object byte[] ([int]$stream.Length)
        $offset = 0
        while ($offset -lt $bytes.Length) {
            $count = $stream.Read($bytes, $offset, $bytes.Length - $offset)
            if ($count -le 0) {
                throw "A governed record could not be read completely."
            }
            $offset += $count
        }
        return $bytes
    }
    finally {
        $stream.Dispose()
    }
}

function Read-StrictJson {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [object]$Identity = $null
    )

    if ($null -eq $Identity) {
        $retainedType = "MrieIrS1RetainedPath" -as [type]
        if ($null -ne $retainedType) {
            $Identity = Add-RetainedPathIdentity `
                -Path $Path `
                -Directory $false `
                -PassThru
        }
    }
    $bytes = Read-StrictBytes -Path $Path -Maximum $maxRecordBytes -Identity $Identity
    if ($bytes.Length -ge 3 -and $bytes[0] -eq  239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191) {
        throw "UTF-8 BOMs are prohibited."
    }
    $text = $utf8.GetString($bytes)
    if ($text.EndsWith("`r") -or $text.EndsWith("`n")) {
        throw "Terminal newlines are prohibited in governed records."
    }
    $value = $text | ConvertFrom-Json
    $canonicalBytes = ConvertTo-CanonicalBytes -Value $value
    if ($canonicalBytes.Length -ne $bytes.Length) {
        throw "A governed record is not exact canonical JSON v1."
    }
    for ($index = 0; $index -lt $bytes.Length; $index++) {
        if ($canonicalBytes[$index] -ne $bytes[$index]) {
            throw "A governed record is not exact canonical JSON v1."
        }
    }
    return $value
}

function Resolve-RecordContract {
    param([Parameter(Mandatory = $true)][string]$Name)

    $matches = @(
        foreach ($contract in @($script:recordContractRecords)) {
            $escapedTemplate = [System.Text.RegularExpressions.Regex]::Escape(
                [string]$contract.name_template
            )
            $namePattern = "^" + $escapedTemplate.Replace(
                "\{ordinal4}",
                "[0-9]{4}"
            ).Replace(
                "\{batch4}",
                "[0-9]{4}"
            ) + "$"
            if ($Name -cmatch $namePattern) {
                $contract
            }
        }
    )
    if ($matches.Count -ne 1) {
        $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
        throw "An evidence artifact does not match exactly one frozen filename contract."
    }
    return $matches[0]
}

function Add-EvidenceProvenance {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][ValidateSet("BROKER", "COORDINATOR")][string]$Writer
    )

    if (-not $script:evidenceAdmissionEnabled) {
        return
    }
    $full = [System.IO.Path]::GetFullPath($Path)
    if ([System.IO.Path]::GetDirectoryName($full) -cne $stateRoot) {
        throw "Evidence provenance is restricted to the exact state root."
    }
    $name = [System.IO.Path]::GetFileName($full)
    $contract = Resolve-RecordContract -Name $name
    $writerAllowed = (
        $contract.writer -ceq $Writer -or
        $contract.writer -ceq "COORDINATOR_OR_BROKER"
    )
    if (-not $writerAllowed) {
        $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
        throw "An evidence writer does not match its frozen record contract."
    }
    if (
        $script:evidenceProvenance.ContainsKey($name) -and
        (
            $script:evidenceProvenance[$name].Writer -cne $Writer -or
            $script:evidenceProvenance[$name].Transition -cne [string]$contract.transition
        )
    ) {
        $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
        throw "An evidence artifact has conflicting writer or transition provenance."
    }
    $script:evidenceProvenance[$name] = [pscustomobject]@{
        Transition = [string]$contract.transition
        Writer = $Writer
    }
}

function Write-CreateOnceJson {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][object]$Value
    )

    $bytes = ConvertTo-CanonicalBytes -Value $Value
    if ($bytes.Length -gt $maxRecordBytes) {
        throw "A governed record exceeds its size bound."
    }
    if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal)) {
        $stream = New-Object System.IO.FileStream(
            $Path, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
        try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) }
        finally { $stream.Dispose() }
        return
    }
    $canonicalPath = [System.IO.Path]::GetFullPath($Path).TrimEnd("\")
    if ($script:pathIdentityRegistry.ContainsKey($canonicalPath)) {
        throw "Create-once publication targeted an already retained path."
    }
    if ($script:pathIdentityRegistry.Count -ge $capacityRetainedIdentityCapPerProcess) {
        throw "Create-once publication exceeded retained capacity before handle acquisition."
    }
    $publication = [MrieIrS1RetainedPath]::CreateWriteFlush(
        $canonicalPath, $bytes, $true, $false
    )
    if ($publication.Disposition -ceq "PUBLISHED_STRICT_RETAINED") {
        if (
            $null -eq $publication.Identity -or
            $null -ne $publication.RecoveryIdentity -or
            $publication.AdmissionTicks -ne 0 -or
            $publication.FailureHResult -ne 0
        ) {
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "Ordinary create-once publication returned an invalid strict-retention result."
        }
        $createdIdentity = $publication.Identity
    }
    elseif ($publication.Disposition -in @(
        "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",
        "PUBLISHED_UNACCEPTED_UNVERIFIED"
    )) {
        if (
            $null -ne $publication.Identity -or
            $publication.AdmissionTicks -ne 0 -or
            $publication.FailureHResult -eq 0 -or
            (
                $publication.Disposition -ceq "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and
                $null -eq $publication.RecoveryIdentity
            ) -or
            (
                $publication.Disposition -ceq "PUBLISHED_UNACCEPTED_UNVERIFIED" -and
                $null -ne $publication.RecoveryIdentity
            )
        ) {
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "Ordinary create-once committed-failure result is invalid."
        }
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Ordinary create-once publication committed without strict final retention."
    }
    else {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.Identity) {
            $script:createOnceRecoveryIdentities += $publication.Identity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Ordinary create-once publication returned an unknown disposition."
    }
    $script:pendingCreateOnceRecoveryIdentity = $createdIdentity
    try {
        $script:pathIdentityRegistry.Add($canonicalPath, [pscustomobject]@{
            CanonicalPath = $canonicalPath; Deletable = $false; Directory = $false
            Identity = $createdIdentity; RequireSingleLink = $true
        })
        $script:pendingCreateOnceRecoveryIdentity = $null
        $script:retainedIdentityNewAcquisitions++
        $script:retainedIdentityPeak = [System.Math]::Max(
            $script:retainedIdentityPeak, $script:pathIdentityRegistry.Count
        )
    }
    catch {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $script:pendingCreateOnceRecoveryIdentity
            $script:pendingCreateOnceRecoveryIdentity = $null
        }
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw
    }
    try {
        Add-EvidenceProvenance -Path $Path -Writer "BROKER"
    }
    catch {
        $script:createOnceCommittedFailure = $true
        if ($script:failureDetail -cne "UNEXPECTED_EVIDENCE_ARTIFACT") {
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        }
        throw
    }
}

function Write-CreateOnceJsonBeforeDeadline {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][object]$Value,
        [Parameter(Mandatory = $true)][long]$PublicationDeadlineTicks,
        [Parameter(Mandatory = $true)][object]$CommitContext,
        [Parameter(Mandatory = $true)][string]$EvidenceName
    )

    if ($PublicationDeadlineTicks -le 0) {
        throw "A create-once publication deadline is invalid."
    }
    $bytes = ConvertTo-CanonicalBytes -Value $Value
    $evidenceSha256 = Get-Sha256Hex -Bytes $bytes
    if ($bytes.Length -gt $maxRecordBytes) {
        throw "A governed record exceeds its size bound."
    }
    if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal)) {
        throw "Deadline-aware create-once publication cannot target a replacement path."
    }
    $canonicalPath = [System.IO.Path]::GetFullPath($Path).TrimEnd("\")
    if ($script:pathIdentityRegistry.ContainsKey($canonicalPath)) {
        throw "Create-once publication targeted an already retained path."
    }
    if ($script:pathIdentityRegistry.Count -ge $capacityRetainedIdentityCapPerProcess) {
        throw "Create-once publication exceeded retained capacity before handle acquisition."
    }
    if (
        $CommitContext.State -cne "ACTIVE" -or
        $CommitContext.DeadlineTicks -ne $PublicationDeadlineTicks -or
        $CommitContext.MonitorOverrunAdmissionTicks -ne 0 -or
        $CommitContext.MonitorOverrunEvidenceName -cne "NONE" -or
        $CommitContext.MonitorOverrunEvidenceSha256 -cne "NONE"
    ) {
        throw "Deadline-aware create-once publication context is invalid."
    }
    if (
        [System.IO.Path]::GetDirectoryName($canonicalPath) -cne $stateRoot -or
        [System.IO.Path]::GetFileName($canonicalPath) -cne $EvidenceName
    ) {
        throw "Deadline-aware create-once publication path is outside its exact evidence contract."
    }
    $publicationContract = Resolve-RecordContract -Name $EvidenceName
    if (
        $publicationContract.writer -cne "BROKER" -or
        $publicationContract.schema -cne "mrie.ir_s1_monitor_overrun.v6" -or
        $publicationContract.transition -cne
            "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE" -or
        $script:evidenceProvenance.ContainsKey($EvidenceName)
    ) {
        throw "Deadline-aware create-once publication provenance is not uniquely admissible."
    }
    $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"
    try {
        $publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(
            $canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks
        )
    }
    catch {
        $CommitContext.State = "ACTIVE"
        throw
    }
    if ($publication.Disposition -ceq "DEADLINE_REJECTED") {
        if (
            $null -ne $publication.Identity -or
            $null -ne $publication.RecoveryIdentity -or
            $publication.FailureHResult -ne 0 -or
            $publication.AdmissionTicks -lt $PublicationDeadlineTicks
        ) {
            throw "A rejected deadline-aware publication returned an invalid result."
        }
        $CommitContext.State = "ACTIVE"
        return [pscustomobject]@{
            AdmissionTicks = [long]$publication.AdmissionTicks
            EvidenceSha256 = $evidenceSha256
            Disposition = "DEADLINE_REJECTED"
        }
    }
    if ($publication.Disposition -in @(
        "PUBLISHED_STRICT_RETAINED",
        "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",
        "PUBLISHED_UNACCEPTED_UNVERIFIED"
    )) {
        $CommitContext.MonitorOverrunAdmissionTicks = [long]$publication.AdmissionTicks
        $CommitContext.MonitorOverrunEvidenceName = $EvidenceName
        $CommitContext.MonitorOverrunEvidenceSha256 = $evidenceSha256
        $CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"
    }
    if ($publication.Disposition -in @(
        "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",
        "PUBLISHED_UNACCEPTED_UNVERIFIED"
    )) {
        $script:createOnceCommittedFailure = $true
        if (
            $null -ne $publication.Identity -or
            $publication.AdmissionTicks -le 0 -or
            $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or
            $publication.FailureHResult -eq 0 -or
            (
                $publication.Disposition -ceq "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED" -and
                $null -eq $publication.RecoveryIdentity
            ) -or
            (
                $publication.Disposition -ceq "PUBLISHED_UNACCEPTED_UNVERIFIED" -and
                $null -ne $publication.RecoveryIdentity
            )
        ) {
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "A committed deadline-aware publication returned an invalid recovery result."
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Deadline-aware create-once publication committed without strict final retention."
    }
    if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.Identity) {
            $script:createOnceRecoveryIdentities += $publication.Identity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Deadline-aware create-once publication returned an unknown disposition."
    }
    $createdIdentity = $publication.Identity
    if (
        $null -eq $createdIdentity -or
        $null -ne $publication.RecoveryIdentity -or
        $publication.AdmissionTicks -le 0 -or
        $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or
        $publication.FailureHResult -ne 0
    ) {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $createdIdentity) {
            $script:createOnceRecoveryIdentities += $createdIdentity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "An admitted deadline-aware publication returned an invalid result."
    }
    $script:pendingCreateOnceRecoveryIdentity = $createdIdentity
    try {
        $script:pathIdentityRegistry.Add($canonicalPath, [pscustomobject]@{
            CanonicalPath = $canonicalPath; Deletable = $false; Directory = $false
            Identity = $createdIdentity; RequireSingleLink = $true
        })
        $script:pendingCreateOnceRecoveryIdentity = $null
        $script:retainedIdentityNewAcquisitions++
        $script:retainedIdentityPeak = [System.Math]::Max(
            $script:retainedIdentityPeak, $script:pathIdentityRegistry.Count
        )
    }
    catch {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $script:pendingCreateOnceRecoveryIdentity
            $script:pendingCreateOnceRecoveryIdentity = $null
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw
    }
    try {
        Add-EvidenceProvenance -Path $Path -Writer "BROKER"
    }
    catch {
        $script:createOnceCommittedFailure = $true
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw
    }
    return [pscustomobject]@{
        AdmissionTicks = [long]$publication.AdmissionTicks
        EvidenceSha256 = $evidenceSha256
        Disposition = "PUBLISHED_STRICT_RETAINED"
    }
}

function Write-ReplaceJson {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][object]$Value,
        [object]$PriorIdentity = $null
    )

    $temporary = $Path + ".replacement"
    if ([System.IO.File]::Exists($temporary)) {
        throw "A fake-backend replacement collision exists."
    }
    Write-CreateOnceJson -Path $temporary -Value $Value
    if ($null -ne $PriorIdentity) {
        Release-RetainedPathIdentity -Identity $PriorIdentity -Delete
    }
    if ([System.IO.File]::Exists($Path)) {
        throw "The retained fake-backend generation was not deleted."
    }
    [System.IO.File]::Move($temporary, $Path)
    Assert-NoReparseChain -Path $Path -LeafIsFile $true | Out-Null
    Add-EvidenceProvenance -Path $Path -Writer "BROKER"
    return Add-RetainedPathIdentity `
        -Path $Path `
        -Directory $false `
        -Deletable `
        -PassThru
}

function Get-FileSha256 {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][object]$Identity
    )
    return Get-Sha256Hex -Bytes (
        Read-StrictBytes -Path $Path -Maximum $maxRecordBytes -Identity $Identity
    )
}

function Test-ProcessIdentityAlive {
    param(
        [Parameter(Mandatory = $true)][System.Diagnostics.Process]$Process,
        [Parameter(Mandatory = $true)][string]$StartTicks
    )

    try {
        if ($Process.HasExited) {
            return $false
        }
        return $Process.StartTime.ToUniversalTime().Ticks.ToString() -ceq $StartTicks
    }
    catch {
        return $false
    }
}

function Wait-ForPathOrLoss {
    param(
        [Parameter(Mandatory = $true)][string[]]$Paths,
        [Parameter(Mandatory = $true)][int]$TimeoutMilliseconds
    )

    $watch = [System.Diagnostics.Stopwatch]::StartNew()
    while ($watch.ElapsedMilliseconds -lt $TimeoutMilliseconds) {
        foreach ($candidate in $Paths) {
            if ([System.IO.File]::Exists($candidate)) {
                return $candidate
            }
        }
        if (-not (Test-ProcessIdentityAlive -Process $script:coordinatorProcess -StartTicks $script:coordinatorStartTicks)) {
            return "COORDINATOR_LOST"
        }
        Start-Sleep -Milliseconds 20
    }
    return "TIMEOUT"
}

function Wait-ForCommandPathOrLoss {
    param(
        [Parameter(Mandatory = $true)][string[]]$Paths,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$PrecedenceStage
    )

    if ($CommandDeadlineTicks -le 0 -or [string]::IsNullOrEmpty($PrecedenceStage)) {
        throw "A command-bound wait requires a positive frozen deadline and precedence stage."
    }
    while ($true) {
        $beforeObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeObservationTicks -ge $CommandDeadlineTicks) {
            return [pscustomobject]@{
                CompetingTerminalSignal = "NOT_OBSERVED_DEADLINE_PRECEDENCE"
                ObservedMonotonicTicks = $beforeObservationTicks
                Outcome = "DEADLINE"
                Path = $null
                PrecedenceStage = ($PrecedenceStage + "_BEFORE_OBSERVATION")
            }
        }
        $observedPath = $null
        foreach ($candidate in $Paths) {
            if ([System.IO.File]::Exists($candidate)) {
                $observedPath = $candidate
                break
            }
        }
        $coordinatorAlive = Test-ProcessIdentityAlive `
            -Process $script:coordinatorProcess `
            -StartTicks $script:coordinatorStartTicks
        $afterObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        $competingTerminalSignal = if (-not $coordinatorAlive) {
            "COORDINATOR_LOST"
        }
        elseif (
            $null -ne $observedPath -and
            [System.IO.Path]::GetFileName($observedPath) -ceq "stop-request.json"
        ) {
            "STOP_REQUESTED"
        }
        else {
            "NONE"
        }
        if ($afterObservationTicks -ge $CommandDeadlineTicks) {
            return [pscustomobject]@{
                CompetingTerminalSignal = $competingTerminalSignal
                ObservedMonotonicTicks = $afterObservationTicks
                Outcome = "DEADLINE"
                Path = $observedPath
                PrecedenceStage = ($PrecedenceStage + "_AFTER_OBSERVATION")
            }
        }
        if ($null -ne $observedPath) {
            return [pscustomobject]@{
                CompetingTerminalSignal = $competingTerminalSignal
                ObservedMonotonicTicks = $afterObservationTicks
                Outcome = "PATH"
                Path = $observedPath
                PrecedenceStage = $PrecedenceStage
            }
        }
        if (-not $coordinatorAlive) {
            return [pscustomobject]@{
                CompetingTerminalSignal = "COORDINATOR_LOST"
                ObservedMonotonicTicks = $afterObservationTicks
                Outcome = "COORDINATOR_LOST"
                Path = $null
                PrecedenceStage = $PrecedenceStage
            }
        }
        Start-Sleep -Milliseconds 5
    }
}

$jobTypeSource = @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public sealed class MrieIrS1ExpectedFakeMutationException : Exception
{
    public MrieIrS1ExpectedFakeMutationException(string message) : base(message) { }
}

public sealed class MrieIrS1CreateOnceDeadlineResult
{
    public string Disposition { get; private set; }
    public long AdmissionTicks { get; private set; }
    public MrieIrS1RetainedPath Identity { get; private set; }
    public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }
    public int FailureHResult { get; private set; }

    internal MrieIrS1CreateOnceDeadlineResult(
        string disposition,
        long admissionTicks,
        MrieIrS1RetainedPath identity,
        MrieIrS1RetainedPath recoveryIdentity,
        int failureHResult)
    {
        Disposition = disposition;
        AdmissionTicks = admissionTicks;
        Identity = identity;
        RecoveryIdentity = recoveryIdentity;
        FailureHResult = failureHResult;
    }
}

public sealed class MrieIrS1RetainedPath : IDisposable
{
    private const uint GenericRead = 0x80000000;
    private const uint GenericWrite = 0x40000000;
    private const uint DeleteAccess = 0x00010000;
    private const uint FileReadAttributes = 0x00000080;
    private const uint ShareRead = 0x00000001;
    private const uint ShareWrite = 0x00000002;
    private const uint ShareDelete = 0x00000004;
    private const uint OpenExisting = 3;
    private const uint CreateNew = 1;
    private const uint MoveFileWriteThrough = 0x00000008;
    private const int FileDispositionInfo = 4;
    private const uint AttributeDirectory = 0x00000010;
    private const uint AttributeReparsePoint = 0x00000400;
    private const uint BackupSemantics = 0x02000000;
    private const uint OpenReparsePoint = 0x00200000;

    [StructLayout(LayoutKind.Sequential)]
    private struct FileInformation
    {
        public uint FileAttributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME CreationTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastAccessTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWriteTime;
        public uint VolumeSerialNumber;
        public uint FileSizeHigh;
        public uint FileSizeLow;
        public uint NumberOfLinks;
        public uint FileIndexHigh;
        public uint FileIndexLow;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct FileDispositionInformation
    {
        [MarshalAs(UnmanagedType.Bool)]
        public bool DeleteFile;
    }

    private SafeFileHandle retained;
    private readonly string expectedPath;
    private readonly bool directory;
    private readonly bool singleLinkRequired;
    private readonly bool deleteAllowed;
    private readonly FileInformation snapshot;

    private MrieIrS1RetainedPath(
        SafeFileHandle handle,
        string path,
        bool isDirectory,
        bool requireSingleLink,
        bool allowDelete,
        FileInformation information)
    {
        retained = handle;
        expectedPath = Normalize(path);
        directory = isDirectory;
        singleLinkRequired = requireSingleLink;
        deleteAllowed = allowDelete;
        snapshot = information;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern SafeFileHandle CreateFile(
        string fileName,
        uint desiredAccess,
        uint shareMode,
        IntPtr securityAttributes,
        uint creationDisposition,
        uint flagsAndAttributes,
        IntPtr templateFile);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetFileInformationByHandle(
        SafeFileHandle handle,
        out FileInformation information);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern uint GetFinalPathNameByHandle(
        SafeFileHandle handle,
        StringBuilder path,
        uint capacity,
        uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetFilePointerEx(
        SafeFileHandle handle,
        long distance,
        out long newPosition,
        uint moveMethod);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool ReadFile(
        SafeFileHandle handle,
        byte[] buffer,
        uint count,
        out uint read,
        IntPtr overlapped);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool WriteFile(
        SafeFileHandle handle,
        byte[] buffer,
        uint count,
        out uint written,
        IntPtr overlapped);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool FlushFileBuffers(SafeFileHandle handle);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool MoveFileEx(
        string existingFileName,
        string newFileName,
        uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetFileInformationByHandle(
        SafeFileHandle handle,
        int fileInformationClass,
        ref FileDispositionInformation information,
        uint bufferSize);

    private static string Normalize(string value)
    {
        if (value.StartsWith(@"\\?\UNC\", StringComparison.OrdinalIgnoreCase))
            value = @"\\" + value.Substring(8);
        else if (value.StartsWith(@"\\?\", StringComparison.OrdinalIgnoreCase))
            value = value.Substring(4);
        return System.IO.Path.GetFullPath(value).TrimEnd(System.IO.Path.DirectorySeparatorChar);
    }

    private static FileInformation Information(SafeFileHandle handle)
    {
        FileInformation result;
        if (!GetFileInformationByHandle(handle, out result))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return result;
    }

    private static string FinalPath(SafeFileHandle handle)
    {
        var buffer = new StringBuilder(32768);
        uint length = GetFinalPathNameByHandle(handle, buffer, (uint)buffer.Capacity, 0);
        if (length == 0 || length >= buffer.Capacity)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return Normalize(buffer.ToString());
    }

    private static bool Same(FileInformation left, FileInformation right, bool isDirectory)
    {
        bool common =
            left.FileAttributes == right.FileAttributes &&
            left.VolumeSerialNumber == right.VolumeSerialNumber &&
            left.NumberOfLinks == right.NumberOfLinks &&
            left.FileIndexHigh == right.FileIndexHigh &&
            left.FileIndexLow == right.FileIndexLow;
        if (isDirectory) return common;
        return common &&
            left.CreationTime.dwHighDateTime == right.CreationTime.dwHighDateTime &&
            left.CreationTime.dwLowDateTime == right.CreationTime.dwLowDateTime &&
            left.LastWriteTime.dwHighDateTime == right.LastWriteTime.dwHighDateTime &&
            left.LastWriteTime.dwLowDateTime == right.LastWriteTime.dwLowDateTime &&
            left.FileSizeHigh == right.FileSizeHigh &&
            left.FileSizeLow == right.FileSizeLow;
    }

    public static MrieIrS1RetainedPath Open(string path, bool isDirectory)
    {
        return Open(path, isDirectory, true, false);
    }

    public static MrieIrS1RetainedPath Open(
        string path,
        bool isDirectory,
        bool requireSingleLink)
    {
        return Open(path, isDirectory, requireSingleLink, false);
    }

    public static MrieIrS1CreateOnceDeadlineResult CreateWriteFlush(
        string path,
        byte[] bytes,
        bool requireSingleLink,
        bool allowDelete)
    {
        return CreateWriteFlushCore(
            path, bytes, requireSingleLink, allowDelete, 0, false);
    }

    public static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushBeforeDeadline(
        string path,
        byte[] bytes,
        bool requireSingleLink,
        bool allowDelete,
        long deadlineTicks)
    {
        if (deadlineTicks <= 0)
            throw new InvalidOperationException("Create-once publication deadline is invalid.");
        return CreateWriteFlushCore(
            path, bytes, requireSingleLink, allowDelete, deadlineTicks, true);
    }

    private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore(
        string path,
        byte[] bytes,
        bool requireSingleLink,
        bool allowDelete,
        long deadlineTicks,
        bool enforceDeadline)
    {
        if (bytes == null || bytes.Length == 0)
            throw new InvalidOperationException("Create-once bytes are absent.");
        string finalPath = Normalize(path);
        string stagingPath = finalPath + ".pending";
        uint access = GenericRead | GenericWrite | DeleteAccess;
        SafeFileHandle handle = CreateFile(
            stagingPath, access, 0, IntPtr.Zero, CreateNew, OpenReparsePoint, IntPtr.Zero);
        if (handle.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        FileInformation stagedInformation;
        try
        {
            int offset = 0;
            while (offset < bytes.Length)
            {
                int wanted = Math.Min(65536, bytes.Length - offset);
                byte[] chunk = new byte[wanted];
                Buffer.BlockCopy(bytes, offset, chunk, 0, wanted);
                uint written;
                if (!WriteFile(handle, chunk, (uint)wanted, out written, IntPtr.Zero) || written != wanted)
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                offset += wanted;
            }
            if (!FlushFileBuffers(handle))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            stagedInformation = Information(handle);
            if (
                (stagedInformation.FileAttributes & (AttributeDirectory | AttributeReparsePoint)) != 0 ||
                (requireSingleLink && stagedInformation.NumberOfLinks != 1) ||
                !String.Equals(stagingPath, FinalPath(handle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged create-once path identity is invalid.");
        }
        catch
        {
            try
            {
                var disposition = new FileDispositionInformation { DeleteFile = true };
                if (!SetFileInformationByHandle(
                    handle,
                    FileDispositionInfo,
                    ref disposition,
                    (uint)Marshal.SizeOf(typeof(FileDispositionInformation))))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            finally
            {
                handle.Dispose();
            }
            if (
                System.IO.File.Exists(stagingPath) ||
                System.IO.Directory.Exists(stagingPath))
                throw new InvalidOperationException("Failed staged create-once write left namespace residue.");
            throw;
        }
        handle.Dispose();
        SafeFileHandle stagedReadHandle = CreateFile(
            stagingPath,
            GenericRead,
            ShareRead | ShareDelete,
            IntPtr.Zero,
            OpenExisting,
            OpenReparsePoint,
            IntPtr.Zero);
        if (stagedReadHandle.IsInvalid)
        {
            int bridgeOpenError = Marshal.GetLastWin32Error();
            stagedReadHandle.Dispose();
            try
            {
                using (MrieIrS1RetainedPath stagedCleanupIdentity = OpenWithCapabilities(
                    stagingPath, false, requireSingleLink, true, false, true))
                {
                    if (
                        !Same(stagedInformation, stagedCleanupIdentity.snapshot, false) ||
                        !String.Equals(stagingPath, FinalPath(stagedCleanupIdentity.retained), StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("Failed staged bridge acquisition cannot authorize cleanup.");
                    stagedCleanupIdentity.DeleteExact();
                }
                if (
                    System.IO.File.Exists(stagingPath) ||
                    System.IO.Directory.Exists(stagingPath) ||
                    System.IO.File.Exists(finalPath) ||
                    System.IO.Directory.Exists(finalPath))
                    throw new InvalidOperationException("Failed staged bridge acquisition left namespace residue.");
            }
            catch (Exception cleanupFailure)
            {
                throw new InvalidOperationException(
                    "Failed staged bridge acquisition cleanup was not exact.",
                    cleanupFailure);
            }
            throw new Win32Exception(bridgeOpenError);
        }
        bool moved = false;
        long admissionTicks = 0;
        try
        {
            FileInformation retainedStagedInformation = Information(stagedReadHandle);
            if (
                !Same(stagedInformation, retainedStagedInformation, false) ||
                !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged read identity changed before publication admission.");
            if (
                !Same(stagedInformation, Information(stagedReadHandle), false) ||
                !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged create-once identity changed immediately before publication.");
            admissionTicks = enforceDeadline
                ? System.Diagnostics.Stopwatch.GetTimestamp()
                : 0;
            if (enforceDeadline && admissionTicks >= deadlineTicks)
            {
                using (MrieIrS1RetainedPath stagedIdentity = OpenWithCapabilities(
                    stagingPath, false, requireSingleLink, true, false, true))
                {
                    if (!Same(stagedInformation, stagedIdentity.snapshot, false))
                        throw new InvalidOperationException("Staged create-once identity changed before deadline rejection.");
                    stagedIdentity.DeleteExact();
                }
                stagedReadHandle.Dispose();
                stagedReadHandle = null;
                if (
                    System.IO.File.Exists(stagingPath) ||
                    System.IO.Directory.Exists(stagingPath) ||
                    System.IO.File.Exists(finalPath) ||
                    System.IO.Directory.Exists(finalPath))
                    throw new InvalidOperationException("Rejected create-once publication left namespace residue.");
                return new MrieIrS1CreateOnceDeadlineResult(
                    "DEADLINE_REJECTED", admissionTicks, null, null, 0);
            }
            if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            moved = true;
            MrieIrS1RetainedPath finalIdentity = null;
            try
            {
                if (
                    !Same(stagedInformation, Information(stagedReadHandle), false) ||
                    !String.Equals(finalPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                    throw new InvalidOperationException("Published create-once identity changed across atomic rename.");
                finalIdentity = Open(
                    finalPath, false, requireSingleLink, allowDelete);
                if (
                    !Same(stagedInformation, finalIdentity.snapshot, false) ||
                    !Same(stagedInformation, Information(stagedReadHandle), false) ||
                    !String.Equals(finalPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                    throw new InvalidOperationException("Strict final identity disagrees with the staged publication identity.");
                stagedReadHandle.Dispose();
                stagedReadHandle = null;
                return new MrieIrS1CreateOnceDeadlineResult(
                    "PUBLISHED_STRICT_RETAINED", admissionTicks, finalIdentity, null, 0);
            }
            catch (Exception strictRetentionFailure)
            {
                if (finalIdentity != null)
                {
                    finalIdentity.Dispose();
                    finalIdentity = null;
                }
                try
                {
                    FileInformation recoveryInformation = Information(stagedReadHandle);
                    if (
                        !Same(stagedInformation, recoveryInformation, false) ||
                        !String.Equals(finalPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("The committed create-once identity is not recoverable.");
                    MrieIrS1RetainedPath recoveryIdentity = new MrieIrS1RetainedPath(
                        stagedReadHandle,
                        finalPath,
                        false,
                        requireSingleLink,
                        false,
                        stagedInformation);
                    stagedReadHandle = null;
                    return new MrieIrS1CreateOnceDeadlineResult(
                        "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",
                        admissionTicks,
                        null,
                        recoveryIdentity,
                        strictRetentionFailure.HResult);
                }
                catch (Exception recoveryFailure)
                {
                    if (stagedReadHandle != null) stagedReadHandle.Dispose();
                    stagedReadHandle = null;
                    return new MrieIrS1CreateOnceDeadlineResult(
                        "PUBLISHED_UNACCEPTED_UNVERIFIED",
                        admissionTicks,
                        null,
                        null,
                        recoveryFailure.HResult);
                }
            }
        }
        catch (Exception publicationFailure)
        {
            if (moved)
            {
                try
                {
                    FileInformation recoveryInformation = Information(stagedReadHandle);
                    if (
                        !Same(stagedInformation, recoveryInformation, false) ||
                        !String.Equals(finalPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("The committed create-once identity is not recoverable.");
                    MrieIrS1RetainedPath recoveryIdentity = new MrieIrS1RetainedPath(
                        stagedReadHandle,
                        finalPath,
                        false,
                        requireSingleLink,
                        false,
                        stagedInformation);
                    stagedReadHandle = null;
                    return new MrieIrS1CreateOnceDeadlineResult(
                        "PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",
                        admissionTicks,
                        null,
                        recoveryIdentity,
                        publicationFailure.HResult);
                }
                catch (Exception recoveryFailure)
                {
                    if (stagedReadHandle != null) stagedReadHandle.Dispose();
                    stagedReadHandle = null;
                    return new MrieIrS1CreateOnceDeadlineResult(
                        "PUBLISHED_UNACCEPTED_UNVERIFIED",
                        admissionTicks,
                        null,
                        null,
                        recoveryFailure.HResult);
                }
            }
            try
            {
                if (
                    stagedReadHandle != null &&
                    !stagedReadHandle.IsInvalid &&
                    !stagedReadHandle.IsClosed)
                {
                    FileInformation bridgeInformation = Information(stagedReadHandle);
                    if (
                        !Same(stagedInformation, bridgeInformation, false) ||
                        !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("Failed prepublication bridge identity cannot authorize cleanup.");
                    using (MrieIrS1RetainedPath stagedCleanupIdentity = OpenWithCapabilities(
                        stagingPath, false, requireSingleLink, true, false, true))
                    {
                        if (
                            !Same(stagedInformation, stagedCleanupIdentity.snapshot, false) ||
                            !Same(bridgeInformation, stagedCleanupIdentity.snapshot, false))
                            throw new InvalidOperationException("Failed prepublication cleanup identity is invalid.");
                        stagedCleanupIdentity.DeleteExact();
                    }
                    stagedReadHandle.Dispose();
                    stagedReadHandle = null;
                }
                if (
                    System.IO.File.Exists(stagingPath) ||
                    System.IO.Directory.Exists(stagingPath) ||
                    System.IO.File.Exists(finalPath) ||
                    System.IO.Directory.Exists(finalPath))
                    throw new InvalidOperationException("Failed prepublication create-once attempt left namespace residue.");
            }
            catch (Exception cleanupFailure)
            {
                if (stagedReadHandle != null) stagedReadHandle.Dispose();
                stagedReadHandle = null;
                throw new InvalidOperationException(
                    "Failed prepublication create-once cleanup was not exact.",
                    cleanupFailure);
            }
            throw;
        }
    }

    public static MrieIrS1RetainedPath Open(
        string path,
        bool isDirectory,
        bool requireSingleLink,
        bool allowDelete)
    {
        return OpenWithCapabilities(
            path,
            isDirectory,
            requireSingleLink,
            allowDelete,
            isDirectory,
            allowDelete);
    }

    private static MrieIrS1RetainedPath OpenWithCapabilities(
        string path,
        bool isDirectory,
        bool requireSingleLink,
        bool allowDelete,
        bool shareWrite,
        bool shareDelete)
    {
        uint access =
            (allowDelete ? DeleteAccess : 0) |
            (isDirectory ? FileReadAttributes : GenericRead);
        uint sharing = ShareRead | (shareWrite ? ShareWrite : 0) | (shareDelete ? ShareDelete : 0);
        uint flags = OpenReparsePoint | (isDirectory ? BackupSemantics : 0);
        SafeFileHandle handle = CreateFile(
            path,
            access,
            sharing,
            IntPtr.Zero,
            OpenExisting,
            flags,
            IntPtr.Zero);
        if (handle.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        try
        {
            FileInformation information = Information(handle);
            bool actualDirectory = (information.FileAttributes & AttributeDirectory) != 0;
            if (
                (information.FileAttributes & AttributeReparsePoint) != 0 ||
                actualDirectory != isDirectory ||
                (!isDirectory && requireSingleLink && information.NumberOfLinks != 1))
                throw new InvalidOperationException("Retained path identity is invalid.");
            string expected = Normalize(path);
            if (!String.Equals(expected, FinalPath(handle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Retained path resolved elsewhere.");
            return new MrieIrS1RetainedPath(
                handle,
                expected,
                isDirectory,
                requireSingleLink,
                allowDelete,
                information);
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    public void Revalidate()
    {
        if (retained == null || retained.IsInvalid || retained.IsClosed)
            throw new InvalidOperationException("Retained path handle is unavailable.");
        FileInformation current = Information(retained);
        if (
            !Same(snapshot, current, directory) ||
            !String.Equals(expectedPath, FinalPath(retained), StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Retained path identity drifted.");
        using (MrieIrS1RetainedPath second = OpenWithCapabilities(
            expectedPath,
            directory,
            singleLinkRequired,
            false,
            directory,
            deleteAllowed))
        {
            if (!Same(snapshot, second.snapshot, directory))
                throw new InvalidOperationException("Second-open path identity disagrees.");
        }
    }

    public byte[] ReadAllBytes(int maximum)
    {
        if (directory) throw new InvalidOperationException("A directory cannot be read as bytes.");
        Revalidate();
        ulong length = ((ulong)snapshot.FileSizeHigh << 32) | snapshot.FileSizeLow;
        if (length == 0 || length > (ulong)maximum || length > Int32.MaxValue)
            throw new InvalidOperationException("Retained file size is invalid.");
        long position;
        if (!SetFilePointerEx(retained, 0, out position, 0))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        byte[] result = new byte[(int)length];
        int offset = 0;
        while (offset < result.Length)
        {
            uint read;
            int wanted = Math.Min(65536, result.Length - offset);
            byte[] chunk = new byte[wanted];
            if (!ReadFile(retained, chunk, (uint)wanted, out read, IntPtr.Zero))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (read == 0) throw new InvalidOperationException("Retained file ended early.");
            Buffer.BlockCopy(chunk, 0, result, offset, (int)read);
            offset += (int)read;
        }
        Revalidate();
        return result;
    }

    public void DeleteExact()
    {
        if (!deleteAllowed)
            throw new InvalidOperationException("Retained path deletion was not authorized at open.");
        Revalidate();
        var disposition = new FileDispositionInformation { DeleteFile = true };
        if (!SetFileInformationByHandle(
            retained,
            FileDispositionInfo,
            ref disposition,
            (uint)Marshal.SizeOf(typeof(FileDispositionInformation))))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        retained.Dispose();
        retained = null;
        if (System.IO.File.Exists(expectedPath) || System.IO.Directory.Exists(expectedPath))
            throw new InvalidOperationException("The retained path was not deleted.");
    }

    public void Dispose()
    {
        if (retained != null)
        {
            retained.Dispose();
            retained = null;
        }
    }
}

public sealed class MrieIrS1BrokerJobHandle : SafeHandleZeroOrMinusOneIsInvalid
{
    private MrieIrS1BrokerJobHandle() : base(true) { }
    protected override bool ReleaseHandle() { return CloseHandle(handle); }
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr value);
}

public sealed class MrieIrS1BoundChildHandle : SafeHandleZeroOrMinusOneIsInvalid
{
    private MrieIrS1BoundChildHandle() : base(true) { }
    protected override bool ReleaseHandle() { return CloseHandle(handle); }
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr value);
}

public sealed class MrieIrS1BoundChild : IDisposable
{
    private const uint WaitObject0 = 0x00000000;
    private const uint WaitTimeout = 0x00000102;
    private const uint WaitFailed = 0xFFFFFFFF;
    private MrieIrS1BoundChildHandle retained;
    public uint ProcessId { get; private set; }
    public string ProcessCreationFileTimeUtc { get; private set; }
    public string ProcessImagePath { get; private set; }

    internal MrieIrS1BoundChild(MrieIrS1BoundChildHandle handle, uint processId)
    {
        retained = handle;
        ProcessId = processId;
        RevalidateIdentity();
    }

    public void RevalidateIdentity()
    {
        if (retained == null || retained.IsInvalid || retained.IsClosed)
            throw new InvalidOperationException("The retained child-process handle is unavailable.");
        System.Runtime.InteropServices.ComTypes.FILETIME creation;
        System.Runtime.InteropServices.ComTypes.FILETIME exit;
        System.Runtime.InteropServices.ComTypes.FILETIME kernel;
        System.Runtime.InteropServices.ComTypes.FILETIME user;
        if (!GetProcessTimes(retained, out creation, out exit, out kernel, out user))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        ulong creationUnsigned = ((ulong)(uint)creation.dwHighDateTime << 32) | (uint)creation.dwLowDateTime;
        string observedCreation = creationUnsigned.ToString(System.Globalization.CultureInfo.InvariantCulture);
        bool hasCreationIdentity = ProcessCreationFileTimeUtc != null;
        bool hasImageIdentity = ProcessImagePath != null;
        if (hasCreationIdentity != hasImageIdentity)
            throw new InvalidOperationException("The retained child identity is incomplete.");
        if (hasCreationIdentity && ProcessCreationFileTimeUtc != observedCreation)
            throw new InvalidOperationException("The retained child creation FILETIME changed.");
        uint waitResult = WaitForSingleObject(retained, 0);
        if (waitResult == WaitFailed)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        if (waitResult != WaitObject0 && waitResult != WaitTimeout)
            throw new InvalidOperationException("The retained child process returned an invalid liveness state.");
        if (waitResult == WaitObject0)
        {
            if (!hasImageIdentity)
                throw new InvalidOperationException("The initial child image identity is unavailable after exit.");
            return;
        }
        var image = new StringBuilder(32768);
        uint imageLength = (uint)image.Capacity;
        if (!QueryFullProcessImageName(retained, 0, image, ref imageLength) || imageLength == 0)
        {
            int imageError = Marshal.GetLastWin32Error();
            uint raceWaitResult = WaitForSingleObject(retained, 0);
            if (raceWaitResult == WaitFailed)
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (raceWaitResult == WaitObject0)
            {
                if (!hasImageIdentity)
                    throw new Win32Exception(imageError);
                return;
            }
            if (raceWaitResult != WaitTimeout)
                throw new InvalidOperationException("The retained child process returned an invalid liveness state.");
            throw new Win32Exception(imageError);
        }
        string observedImage = System.IO.Path.GetFullPath(image.ToString());
        if (hasImageIdentity && !String.Equals(ProcessImagePath, observedImage, StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("The retained child image path changed.");
        ProcessCreationFileTimeUtc = observedCreation;
        ProcessImagePath = observedImage;
    }

    public void RevalidateActiveIdentity()
    {
        RevalidateIdentity();
        uint waitResult = WaitForSingleObject(retained, 0);
        if (waitResult == WaitFailed)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        if (waitResult == WaitObject0)
            throw new InvalidOperationException("The retained child process has exited.");
        if (waitResult != WaitTimeout)
            throw new InvalidOperationException("The retained child process returned an invalid liveness state.");
    }

    public bool IsInJob(MrieIrS1BrokerJobHandle job)
    {
        bool result;
        if (!IsProcessInJob(retained, job, out result))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return result;
    }

    public void Dispose() { if (retained != null) { retained.Dispose(); retained = null; } }

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetProcessTimes(
        MrieIrS1BoundChildHandle process,
        out System.Runtime.InteropServices.ComTypes.FILETIME creation,
        out System.Runtime.InteropServices.ComTypes.FILETIME exit,
        out System.Runtime.InteropServices.ComTypes.FILETIME kernel,
        out System.Runtime.InteropServices.ComTypes.FILETIME user);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool QueryFullProcessImageName(
        MrieIrS1BoundChildHandle process, uint flags, StringBuilder imagePath, ref uint size);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool IsProcessInJob(
        MrieIrS1BoundChildHandle process, MrieIrS1BrokerJobHandle job, out bool result);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(
        MrieIrS1BoundChildHandle process, uint milliseconds);
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1BasicAccounting
{
    public long TotalUserTime;
    public long TotalKernelTime;
    public long ThisPeriodTotalUserTime;
    public long ThisPeriodTotalKernelTime;
    public uint TotalPageFaultCount;
    public uint TotalProcesses;
    public uint ActiveProcesses;
    public uint TotalTerminatedProcesses;
}

public static class MrieIrS1BrokerJob
{
    private const uint QueryAccess = 0x0004;
    private const uint TerminateAccess = 0x0008;
    private const uint ProcessQueryLimitedInformation = 0x1000;
    private const uint Synchronize = 0x00100000;

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern MrieIrS1BrokerJobHandle OpenJobObject(
        uint desiredAccess,
        bool inheritHandle,
        string name);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool QueryInformationJobObject(
        MrieIrS1BrokerJobHandle job,
        int informationClass,
        out MrieIrS1BasicAccounting information,
        uint length,
        IntPtr returnedLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateJobObject(MrieIrS1BrokerJobHandle job, uint exitCode);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern MrieIrS1BoundChildHandle OpenProcess(
        uint desiredAccess, bool inheritHandle, uint processId);

    public static MrieIrS1BrokerJobHandle Open(string name)
    {
        MrieIrS1BrokerJobHandle result = OpenJobObject(QueryAccess | TerminateAccess, false, name);
        if (result == null || result.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return result;
    }

    public static uint Active(MrieIrS1BrokerJobHandle job)
    {
        MrieIrS1BasicAccounting information;
        if (!QueryInformationJobObject(
            job,
            1,
            out information,
            (uint)Marshal.SizeOf(typeof(MrieIrS1BasicAccounting)),
            IntPtr.Zero))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return information.ActiveProcesses;
    }

    public static void Terminate(MrieIrS1BrokerJobHandle job, uint exitCode)
    {
        if (!TerminateJobObject(job, exitCode))
            throw new Win32Exception(Marshal.GetLastWin32Error());
    }

    public static MrieIrS1BoundChild OpenBoundChild(MrieIrS1BrokerJobHandle job, uint processId)
    {
        MrieIrS1BoundChildHandle handle = OpenProcess(
            ProcessQueryLimitedInformation | Synchronize, false, processId);
        if (handle == null || handle.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        try
        {
            var child = new MrieIrS1BoundChild(handle, processId);
            if (!child.IsInJob(job))
            {
                child.Dispose();
                throw new InvalidOperationException("The retained child is not in the exact Job Object.");
            }
            child.RevalidateActiveIdentity();
            return child;
        }
        catch { handle.Dispose(); throw; }
    }
}
'@

$requestFull = [System.IO.Path]::GetFullPath($RequestPath)
$baseFull = [System.IO.Path]::GetFullPath($boundaryBase).TrimEnd("\")
if (-not $requestFull.StartsWith($baseFull + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "The broker request is outside the IR-S1 boundary tree."
}
if ([System.IO.Path]::GetFileName($requestFull) -cne "request.json") {
    throw "The broker request filename is invalid."
}
$requestFull = Assert-NoReparseChain -Path $requestFull -LeafIsFile $true
Add-Type -TypeDefinition $jobTypeSource -Language CSharp
$brokerScriptPath = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"
if ([System.IO.Path]::GetFullPath($PSCommandPath) -cne $brokerScriptPath) {
    throw "The broker entry identity is invalid."
}
$reportsPath = Join-Path $projectRoot "reports"
$requestParent = [System.IO.Path]::GetDirectoryName($requestFull)
Add-RetainedPathIdentity -Path $projectRoot -Directory $true
Add-RetainedPathIdentity -Path $reportsPath -Directory $true
Add-RetainedPathIdentity -Path $boundaryBase -Directory $true
Add-RetainedPathIdentity -Path $requestParent -Directory $true
Add-RetainedPathIdentity -Path $brokerScriptPath -Directory $false
$requestIdentity = Add-RetainedPathIdentity `
    -Path $requestFull `
    -Directory $false `
    -PassThru
$requestBytes = $requestIdentity.ReadAllBytes($maxRecordBytes)
$request = Read-StrictJson -Path $requestFull -Identity $requestIdentity

Assert-ExactProperties -Value $request -Expected @(
    "action",
    "authorization",
    "authorization_envelope_sha256",
    "broker_relative_path",
    "coordinator_pid",
    "coordinator_start_ticks",
    "job_name",
    "schema",
    "stop_slot_token",
    "terminal_slot_token"
) -Label "broker request"
if ($request.schema -cne "mrie.ir_s1_boundary_tool_request.v1" -or $request.action -cne "ACTIVATE") {
    throw "The broker request contract is invalid."
}
if (
    $request.authorization_envelope_sha256 -isnot [string] -or
    $request.authorization_envelope_sha256 -cnotmatch "^[0-9A-F]{64}$"
) {
    throw "The authorization-envelope digest is invalid."
}
if ($request.broker_relative_path -cne "scripts/ir_r1_no_egress_broker.ps1") {
    throw "The broker identity is invalid."
}
if ($request.coordinator_pid -isnot [int] -or $request.coordinator_pid -le 0) {
    throw "The coordinator process identifier is invalid."
}
if ($request.coordinator_start_ticks -isnot [string] -or $request.coordinator_start_ticks -cnotmatch "^[0-9]{10,20}$") {
    throw "The coordinator process start identity is invalid."
}
if ($request.job_name -isnot [string] -or $request.job_name -cnotmatch "^Local\\MRIE-IR-S1-[0-9A-F]{24}$") {
    throw "The Job Object identity is invalid."
}
if (
    $request.stop_slot_token -isnot [string] -or
    $request.stop_slot_token -cnotmatch "^[0-9a-f]{32}$" -or
    $request.terminal_slot_token -isnot [string] -or
    $request.terminal_slot_token -cnotmatch "^[0-9a-f]{32}$" -or
    $request.stop_slot_token -ceq $request.terminal_slot_token
) {
    throw "The output-slot ownership tokens are invalid."
}

$authorization = $request.authorization
Assert-ExactProperties -Value $authorization -Expected @(
    "authorization_payload",
    "authorization_payload_sha256",
    "schema",
    "state_root_relative_path"
) -Label "authorization envelope"
if ($authorization.schema -cne "mrie.ir_s1_host_boundary_authorization.v1") {
    throw "The authorization envelope schema is invalid."
}
$payload = $authorization.authorization_payload
Assert-ExactProperties -Value $payload -Expected @(
    "authorization_id",
    "broker_relative_path",
    "capacity_contract_sha256",
    "child_identity_scheme",
    "command_descriptor_schema",
    "command_deadline_duration_milliseconds",
    "command_deadline_policy",
    "command_maximum_duration_milliseconds",
    "coordinator_relative_path",
    "deadline_transition_permit_schema",
    "first_command_readiness_timeout_milliseconds",
    "governing_identities",
    "governing_identity_count",
    "governing_identity_manifest_sha256",
    "job_reconciliation_timeout_milliseconds",
    "mode",
    "policy_backend",
    "proof_class",
    "record_contract_count",
    "record_contract_manifest_sha256",
    "record_contract_schema",
    "record_max_bytes",
    "scenario",
    "schema"
) -Label "authorization payload"
Assert-SafeIdentifier -Value ([string]$payload.authorization_id)

$actualPowerShellRuntimePath = [System.IO.Path]::GetFullPath((Join-Path $PSHOME "powershell.exe"))
$expectedPowerShellRuntimePath = [System.IO.Path]::GetFullPath(
    (Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe")
)
if (-not [string]::Equals(
    $actualPowerShellRuntimePath,
    $expectedPowerShellRuntimePath,
    [System.StringComparison]::OrdinalIgnoreCase
)) {
    throw "The broker is not hosted by the frozen Windows PowerShell runtime."
}
$expectedGoverningIdentityPaths = [ordered]@{
    ADR_0012 = Join-Path $projectRoot "docs\adr\0012-ir-r1-offline-windows-egress-boundary.md"
    ADVERSARIAL_TEST = Join-Path $projectRoot "tests\test_ir_s1_boundary_adversarial.py"
    BASE_CONFIGURATION = Join-Path $projectRoot "config\base.yaml"
    BROKER = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"
    COORDINATOR = Join-Path $projectRoot "scripts\invoke_ir_r1_offline_verification.ps1"
    CURRENT_PHASE = Join-Path $projectRoot "docs\CURRENT_PHASE.md"
    DEPENDENCY_LOCK = Join-Path $projectRoot "requirements.lock"
    DOCTOR = Join-Path $projectRoot "src\mrie\doctor.py"
    GATE = Join-Path $projectRoot "scripts\check.ps1"
    LAUNCHER_CONTROLLER = Join-Path $projectRoot "scripts\ir_r1_controller.ps1"
    LAUNCHER_PYTHON = Join-Path $projectRoot "scripts\ir_r1_run.py"
    OPERATING_MODEL = Join-Path $projectRoot "docs\OPERATING_MODEL.md"
    PROJECT_CONFIGURATION = Join-Path $projectRoot "pyproject.toml"
    PROJECT_PYTHON_RUNTIME = Join-Path $projectRoot ".venv\Scripts\python.exe"
    RUNTIME_TRUST_BOUNDARY = Join-Path $projectRoot "docs\sources\IR_R1_RUNTIME_TRUST_BOUNDARY.md"
    SECURITY_GATE = Join-Path $projectRoot "scripts\security_check.ps1"
    SOURCE_CONFIGURATION = Join-Path $projectRoot "config\sources\yfinance.v1.yaml"
    SOURCE_MAPPING_DOCUMENT = Join-Path $projectRoot "docs\sources\YFINANCE_SOURCE_MAPPING_V1.md"
    SYNTHETIC_GATE_TEST = Join-Path $projectRoot "tests\test_ir_s1_synthetic_gate.py"
    TEST_CLI = Join-Path $projectRoot "tests\test_cli.py"
    TEST_DOCTOR = Join-Path $projectRoot "tests\test_doctor.py"
    WINDOWS_POWERSHELL_RUNTIME = $actualPowerShellRuntimePath
}
$expectedGoverningRoles = @($expectedGoverningIdentityPaths.Keys | Sort-Object)
$payloadGoverningIdentities = @($payload.governing_identities)
if (
    $payload.governing_identity_count -isnot [int] -or
    $payload.governing_identity_count -ne $expectedGoverningRoles.Count -or
    $payloadGoverningIdentities.Count -ne $expectedGoverningRoles.Count -or
    $payload.governing_identity_manifest_sha256 -isnot [string] -or
    $payload.governing_identity_manifest_sha256 -cnotmatch "^[0-9A-F]{64}$"
) {
    throw "The governing identity manifest cardinality or digest is invalid."
}
$canonicalGoverningIdentities = @()
$seenGoverningPaths = @{}
for ($identityIndex = 0; $identityIndex -lt $expectedGoverningRoles.Count; $identityIndex++) {
    $governingIdentity = $payloadGoverningIdentities[$identityIndex]
    Assert-ExactProperties -Value $governingIdentity -Expected @(
        "byte_count",
        "canonical_path",
        "path_scope",
        "role",
        "sha256"
    ) -Label "governing identity"
    $expectedRole = [string]$expectedGoverningRoles[$identityIndex]
    $expectedPath = [System.IO.Path]::GetFullPath(
        [string]$expectedGoverningIdentityPaths[$expectedRole]
    )
    $expectedCanonicalPath = $expectedPath.Replace("\", "/")
    $expectedScope = if ($expectedRole -ceq "WINDOWS_POWERSHELL_RUNTIME") {
        "WINDOWS_ROOT"
    }
    else {
        "PROJECT_ROOT"
    }
    if (
        $governingIdentity.role -isnot [string] -or
        $governingIdentity.role -cne $expectedRole -or
        $governingIdentity.canonical_path -isnot [string] -or
        $governingIdentity.canonical_path -cne $expectedCanonicalPath -or
        $governingIdentity.path_scope -isnot [string] -or
        $governingIdentity.path_scope -cne $expectedScope -or
        $governingIdentity.byte_count -isnot [int] -or
        $governingIdentity.byte_count -le 0 -or
        $governingIdentity.sha256 -isnot [string] -or
        $governingIdentity.sha256 -cnotmatch "^[0-9A-F]{64}$" -or
        $seenGoverningPaths.ContainsKey($expectedCanonicalPath)
    ) {
        throw "A governing identity is malformed, duplicated, or out of canonical order."
    }
    $seenGoverningPaths[$expectedCanonicalPath] = $true
    if ($expectedScope -ceq "PROJECT_ROOT") {
        Assert-NoReparseChain -Path $expectedPath -LeafIsFile $true | Out-Null
    }
    $requireSingleLink = $expectedScope -ceq "PROJECT_ROOT"
    $governingRetainedIdentity = Add-RetainedPathIdentity `
        -Path $expectedPath `
        -Directory $false `
        -RequireSingleLink $requireSingleLink `
        -PassThru
    $governingBytes = $governingRetainedIdentity.ReadAllBytes($maxGoverningIdentityBytes)
    if (
        $governingBytes.Length -ne [int]$governingIdentity.byte_count -or
        (Get-Sha256Hex -Bytes $governingBytes) -cne [string]$governingIdentity.sha256
    ) {
        throw "A live governing identity does not match its authorized exact bytes."
    }
    $canonicalGoverningIdentities += [ordered]@{
        byte_count = [int]$governingIdentity.byte_count
        canonical_path = [string]$governingIdentity.canonical_path
        path_scope = [string]$governingIdentity.path_scope
        role = [string]$governingIdentity.role
        sha256 = [string]$governingIdentity.sha256
    }
}
$canonicalGoverningIdentityManifest = [ordered]@{
    identities = @($canonicalGoverningIdentities)
    schema = "mrie.ir_s1_governing_identity_manifest.v1"
}
if (
    (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $canonicalGoverningIdentityManifest)) -cne
        [string]$payload.governing_identity_manifest_sha256
) {
    throw "The governing identity manifest digest is invalid."
}
Assert-RetainedPathIdentities

$allowedScenarios = @(
    "success",
    "mutate_then_throw",
    "rule_drift",
    "filter_drift",
    "service_drift",
    "profile_drift",
    "continuous_rule_drift",
    "continuous_filter_drift",
    "continuous_service_drift",
    "continuous_profile_drift",
    "monitor_overrun",
    "policy_shape_tamper",
    "command_timeout",
    "hung_ordinary_command",
    "deadline_cadence_collision",
    "fast_schedule_capacity_boundary",
    "capacity_cap_plus_one",
    "completion_handoff_deadline_crossing",
    "deadline_revalidation_crossing",
    "delayed_permit_consumption",
    "deadline_permit_binding_mismatch",
    "batch_flush_deadline_crossing",
    "inventory_seal_failure",
    "parent_death",
    "parent_death_before_barrier",
    "parent_death_after_barrier",
    "parent_death_after_lease",
    "stale_lease",
    "replayed_lease",
    "fingerprint_mismatch",
    "skipped_revalidation",
    "duplicate_revalidation",
    "final_boundary_expiry",
    "authorization_file_mismatch",
    "identity_manifest_mismatch",
    "consumed_record_mismatch",
    "mutable_backend_replacement",
    "unexpected_evidence_artifact",
    "stale_state",
    "child_before_start",
    "cleanup_while_active",
    "command_descriptor_mutation",
    "child_identity_replay",
    "next_deadline_transition_pause",
    "posttermination_observation_failure",
    "job_reconciliation_nonconvergence"
)
if ($allowedScenarios -cnotcontains ([string]$payload.scenario)) {
    throw "The rehearsal scenario is invalid."
}
$expectedCommandDeadlineDurationMilliseconds = if (
    [string]$payload.scenario -ceq "batch_flush_deadline_crossing"
) {
    $batchFlushFixtureDeadlineMilliseconds
}
elseif (
    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios
) {
    $transitionFixtureDeadlineMilliseconds
}
elseif (
    [string]$payload.scenario -in $shortFixtureDeadlineScenarios
) {
    $shortFixtureDeadlineMilliseconds
}
else {
    $commandMaximumDurationMilliseconds
}
$expectedCommandDeadlinePolicy = if (
    [string]$payload.scenario -in $shortFixtureDeadlineScenarios -or
    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios
) {
    "AUTHORIZED_SHORTER_FIXTURE"
}
else {
    "UNIVERSAL_MAXIMUM"
}
if (
    $payload.schema -cne "mrie.ir_s1_host_boundary_authorization_payload.v7" -or
    $payload.mode -cne "REHEARSE_TOOL" -or
    $payload.policy_backend -cne "PROJECT_LOCAL_FAKE" -or
    $payload.proof_class -cne "SYNTHETIC_ORCHESTRATION_ONLY" -or
    $payload.record_contract_count -isnot [int] -or
    $payload.record_contract_count -le 0 -or
    $payload.record_contract_manifest_sha256 -isnot [string] -or
    $payload.record_contract_manifest_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
    $payload.record_contract_schema -cne "mrie.ir_s1_record_contract_manifest.v3" -or
    $payload.record_max_bytes -ne $maxRecordBytes -or
    $payload.command_maximum_duration_milliseconds -isnot [int] -or
    $payload.command_maximum_duration_milliseconds -ne $commandMaximumDurationMilliseconds -or
    $payload.command_maximum_duration_milliseconds -le 0 -or
    $payload.command_deadline_duration_milliseconds -isnot [int] -or
    $payload.command_deadline_duration_milliseconds -ne $expectedCommandDeadlineDurationMilliseconds -or
    $payload.command_deadline_duration_milliseconds -le 0 -or
    $payload.command_deadline_duration_milliseconds -gt $payload.command_maximum_duration_milliseconds -or
    $payload.command_deadline_policy -cne $expectedCommandDeadlinePolicy -or
    $payload.command_descriptor_schema -cne $commandDescriptorSchema -or
    $payload.deadline_transition_permit_schema -cne $deadlineTransitionPermitSchema -or
    $payload.child_identity_scheme -cne $childIdentityScheme -or
    $payload.first_command_readiness_timeout_milliseconds -ne $firstCommandReadinessTimeoutMilliseconds -or
    $payload.job_reconciliation_timeout_milliseconds -ne $jobReconciliationTimeoutMilliseconds -or
    $payload.coordinator_relative_path -cne "scripts/invoke_ir_r1_offline_verification.ps1" -or
    $payload.broker_relative_path -cne "scripts/ir_r1_no_egress_broker.ps1"
) {
    throw "The authorization payload is invalid."
}
$capacityPreflight = Assert-IrS1CapacityContract `
    -RequestedInventoryMembers $capacityMaximumInventoryMembers `
    -ProspectiveRetainedIdentityMaximum $capacityCalculatedBrokerRetainedIdentityMax
if (
    $payload.capacity_contract_sha256 -isnot [string] -or
    $payload.capacity_contract_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
    $payload.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256
) {
    throw "The independently reconstructed capacity-contract digest is invalid."
}

$canonicalPayload = [ordered]@{
    authorization_id = [string]$payload.authorization_id
    broker_relative_path = [string]$payload.broker_relative_path
    capacity_contract_sha256 = [string]$payload.capacity_contract_sha256
    child_identity_scheme = [string]$payload.child_identity_scheme
    command_descriptor_schema = [string]$payload.command_descriptor_schema
    command_deadline_duration_milliseconds = [int]$payload.command_deadline_duration_milliseconds
    command_deadline_policy = [string]$payload.command_deadline_policy
    command_maximum_duration_milliseconds = [int]$payload.command_maximum_duration_milliseconds
    coordinator_relative_path = [string]$payload.coordinator_relative_path
    deadline_transition_permit_schema = [string]$payload.deadline_transition_permit_schema
    first_command_readiness_timeout_milliseconds = [int]$payload.first_command_readiness_timeout_milliseconds
    governing_identities = @($canonicalGoverningIdentities)
    governing_identity_count = [int]$payload.governing_identity_count
    governing_identity_manifest_sha256 = [string]$payload.governing_identity_manifest_sha256
    job_reconciliation_timeout_milliseconds = [int]$payload.job_reconciliation_timeout_milliseconds
    mode = [string]$payload.mode
    policy_backend = [string]$payload.policy_backend
    proof_class = [string]$payload.proof_class
    record_contract_count = [int]$payload.record_contract_count
    record_contract_manifest_sha256 = [string]$payload.record_contract_manifest_sha256
    record_contract_schema = [string]$payload.record_contract_schema
    record_max_bytes = [int]$payload.record_max_bytes
    scenario = [string]$payload.scenario
    schema = [string]$payload.schema
}
$payloadBytes = ConvertTo-CanonicalBytes -Value $canonicalPayload
$payloadSha256 = Get-Sha256Hex -Bytes $payloadBytes
if ($authorization.authorization_payload_sha256 -cne $payloadSha256) {
    throw "The authorization payload digest is invalid."
}
$expectedRelativeRoot = "reports/ir-s1-boundary/$($payload.authorization_id)-$($payloadSha256.ToLowerInvariant())"
if ($authorization.state_root_relative_path -cne $expectedRelativeRoot) {
    throw "The derived state-root identity is invalid."
}
$candidateStateRoot = [System.IO.Path]::GetFullPath((Join-Path $projectRoot ($expectedRelativeRoot.Replace("/", "\"))))
if ([System.IO.Path]::GetDirectoryName($requestFull) -cne $candidateStateRoot) {
    throw "The request path does not match the independently derived state root."
}
$stateCapacity = Assert-IrS1StateCapacity -ProspectiveStateRoot $candidateStateRoot
$candidateStateRoot = Assert-NoReparseChain -Path $candidateStateRoot -LeafIsFile $false
$stateRoot = $candidateStateRoot
Assert-RetainedPathIdentities

$canonicalAuthorization = [ordered]@{
    authorization_payload = $canonicalPayload
    authorization_payload_sha256 = $payloadSha256
    schema = "mrie.ir_s1_host_boundary_authorization.v1"
    state_root_relative_path = $expectedRelativeRoot
}
$canonicalAuthorizationBytes = ConvertTo-CanonicalBytes -Value $canonicalAuthorization
$authorizationEnvelopeSha256 = Get-Sha256Hex -Bytes $canonicalAuthorizationBytes
if ($request.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256) {
    throw "The embedded authorization-envelope digest is invalid."
}
$expectedTerminalSlotToken = (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
    authorization_envelope_sha256 = $authorizationEnvelopeSha256
    authorization_payload_sha256 = $payloadSha256
    slot_name = "terminal.json"
    token_schema = "mrie.ir_s1_output_slot_token.v1"
}))).Substring(0, 32).ToLowerInvariant()
$expectedStopSlotToken = (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
    authorization_envelope_sha256 = $authorizationEnvelopeSha256
    authorization_payload_sha256 = $payloadSha256
    slot_name = "stop-request.json"
    token_schema = "mrie.ir_s1_output_slot_token.v1"
}))).Substring(0, 32).ToLowerInvariant()
if (
    $request.terminal_slot_token -cne $expectedTerminalSlotToken -or
    $request.stop_slot_token -cne $expectedStopSlotToken
) {
    throw "The output-slot tokens are not bound to the authorization envelope."
}
$authorizationPath = Join-Path $stateRoot "authorization.json"
$authorizationIdentity = Add-RetainedPathIdentity `
    -Path $authorizationPath `
    -Directory $false `
    -PassThru
$authorizationBytes = $authorizationIdentity.ReadAllBytes($maxRecordBytes)
$authorizationRecord = Read-StrictJson -Path $authorizationPath -Identity $authorizationIdentity
if (
    (Get-Sha256Hex -Bytes $authorizationBytes) -cne $authorizationEnvelopeSha256 -or
    (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $authorizationRecord)) -cne
        $authorizationEnvelopeSha256
) {
    if ([string]$payload.scenario -ceq "authorization_file_mismatch") {
        $authorizationFailureException = [System.InvalidOperationException]::new(
            "The retained authorization record does not match the request."
        )
        $authorizationFailureDiagnostic = New-BrokerFailureDiagnostic `
            -Exception $authorizationFailureException `
            -Stage "VALIDATE_AUTHORIZATION_RECORD"
        Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value ([ordered]@{
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            create_once_publication_disposition = "NONE"
            detail = "AUTHORIZATION_FILE_MISMATCH"
            failure_diagnostic = $authorizationFailureDiagnostic
            mode = "REHEARSE_TOOL"
            schema = "mrie.ir_s1_boundary_tool_failure.v3"
            status = "FAIL_SYNTHETIC"
        })
        try {
            Write-BrokerFailureDiagnosticToStandardError `
                -Diagnostic $authorizationFailureDiagnostic
        }
        catch {
        }
        exit 1
    }
    throw "The retained authorization record does not match the request."
}
$canonicalRequest = [ordered]@{
    action = "ACTIVATE"
    authorization = $canonicalAuthorization
    authorization_envelope_sha256 = $authorizationEnvelopeSha256
    broker_relative_path = "scripts/ir_r1_no_egress_broker.ps1"
    coordinator_pid = [int]$request.coordinator_pid
    coordinator_start_ticks = [string]$request.coordinator_start_ticks
    job_name = [string]$request.job_name
    schema = "mrie.ir_s1_boundary_tool_request.v1"
    stop_slot_token = [string]$request.stop_slot_token
    terminal_slot_token = [string]$request.terminal_slot_token
}
if ((Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $canonicalRequest)) -cne (Get-Sha256Hex -Bytes $requestBytes)) {
    throw "The broker request is not canonical."
}

$expectedRecordContractManifest = Get-IrS1RecordContractManifest
$expectedRecordContractBytes = ConvertTo-CanonicalBytes -Value $expectedRecordContractManifest
if (
    $expectedRecordContractBytes.Length -ne 10857 -or
    (Get-Sha256Hex -Bytes $expectedRecordContractBytes) -cne
            "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800"
) {
        throw "The expanded IR-S1 record-contract manifest identity is invalid."
}
if (
    $payload.record_contract_count -ne [int]$expectedRecordContractManifest.records.Count -or
    $payload.record_contract_manifest_sha256 -cne (Get-Sha256Hex -Bytes $expectedRecordContractBytes)
) {
    throw "The authorization payload record-contract binding is invalid."
}
$recordContractPath = Join-Path $stateRoot "record-contracts.json"
$recordContractIdentity = Add-RetainedPathIdentity `
    -Path $recordContractPath `
    -Directory $false `
    -PassThru
$recordContractBytes = $recordContractIdentity.ReadAllBytes($maxRecordBytes)
$recordContract = Read-StrictJson -Path $recordContractPath -Identity $recordContractIdentity
Assert-ExactProperties -Value $recordContract -Expected @("records", "schema") -Label "record-contract manifest"
if (
    $recordContract.schema -cne "mrie.ir_s1_record_contract_manifest.v3" -or
    @($recordContract.records).Count -ne [int]$payload.record_contract_count -or
    (Get-Sha256Hex -Bytes $recordContractBytes) -cne [string]$payload.record_contract_manifest_sha256 -or
    (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $recordContract)) -cne
        (Get-Sha256Hex -Bytes $expectedRecordContractBytes)
) {
    throw "The retained record-contract manifest is invalid."
}
$script:recordContractRecords = @($recordContract.records)
$script:evidenceAdmissionEnabled = $true
$candidateIdentityPath = Join-Path $stateRoot "candidate-identities.json"
$candidateIdentityRetained = Add-RetainedPathIdentity `
    -Path $candidateIdentityPath `
    -Directory $false `
    -PassThru
$candidateIdentityBytes = $candidateIdentityRetained.ReadAllBytes($maxRecordBytes)
$candidateIdentityRecord = Read-StrictJson `
    -Path $candidateIdentityPath `
    -Identity $candidateIdentityRetained
Assert-ExactProperties -Value $candidateIdentityRecord -Expected @(
    "authorization_envelope_sha256",
    "authorization_id",
    "authorization_payload_sha256",
    "governing_identities",
    "governing_identity_count",
    "governing_identity_manifest_sha256",
    "schema"
) -Label "candidate identity record"
$canonicalCandidateIdentityRecord = [ordered]@{
    authorization_envelope_sha256 = $authorizationEnvelopeSha256
    authorization_id = [string]$payload.authorization_id
    authorization_payload_sha256 = $payloadSha256
    governing_identities = @($canonicalGoverningIdentities)
    governing_identity_count = [int]$payload.governing_identity_count
    governing_identity_manifest_sha256 = [string]$payload.governing_identity_manifest_sha256
    schema = "mrie.ir_s1_candidate_identities.v2"
}
$candidateIdentityMismatch = (
    $candidateIdentityRecord.schema -cne "mrie.ir_s1_candidate_identities.v2" -or
    $candidateIdentityRecord.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
    $candidateIdentityRecord.authorization_id -cne [string]$payload.authorization_id -or
    $candidateIdentityRecord.authorization_payload_sha256 -cne $payloadSha256 -or
    $candidateIdentityRecord.governing_identity_count -ne [int]$payload.governing_identity_count -or
    $candidateIdentityRecord.governing_identity_manifest_sha256 -cne
        [string]$payload.governing_identity_manifest_sha256 -or
    (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value @($candidateIdentityRecord.governing_identities))) -cne
        (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value @($canonicalGoverningIdentities))) -or
    (Get-Sha256Hex -Bytes $candidateIdentityBytes) -cne
        (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $canonicalCandidateIdentityRecord))
)
if ($candidateIdentityMismatch) {
    if ([string]$payload.scenario -ceq "identity_manifest_mismatch") {
        $identityFailureException = [System.InvalidOperationException]::new(
            "The retained candidate identity record is not the canonical authorized manifest."
        )
        $identityFailureDiagnostic = New-BrokerFailureDiagnostic `
            -Exception $identityFailureException `
            -Stage "VALIDATE_GOVERNING_IDENTITY_RECORD"
        Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value ([ordered]@{
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            create_once_publication_disposition = "NONE"
            detail = "GOVERNING_IDENTITY_MISMATCH"
            failure_diagnostic = $identityFailureDiagnostic
            mode = "REHEARSE_TOOL"
            schema = "mrie.ir_s1_boundary_tool_failure.v3"
            status = "FAIL_SYNTHETIC"
        })
        try {
            Write-BrokerFailureDiagnosticToStandardError `
                -Diagnostic $identityFailureDiagnostic
        }
        catch {
        }
        exit 1
    }
    throw "The retained candidate identity record is not the canonical authorized manifest."
}
Assert-RetainedPathIdentities
$coordinatorBootstrapRecords = @(
    "authorization.json",
    "candidate-identities.json",
    "record-contracts.json",
    "request.json",
    "state-root-reservation.json",
    "stop-slot-claim.json",
    "terminal-slot-claim.json"
)
if ([System.IO.File]::Exists((Join-Path $stateRoot "unexpected-state.json"))) {
    if ([string]$payload.scenario -cne "stale_state") {
        throw "The unexpected-state fixture is prohibited outside stale_state."
    }
    $coordinatorBootstrapRecords += "unexpected-state.json"
}
elseif ([string]$payload.scenario -ceq "stale_state") {
    throw "The stale-state fixture is required for stale_state."
}
$bootstrapIdentities = @()
foreach ($bootstrapName in $coordinatorBootstrapRecords) {
    $bootstrapPath = Join-Path $stateRoot $bootstrapName
    if (-not [System.IO.File]::Exists($bootstrapPath)) {
        throw "A required coordinator bootstrap artifact is absent."
    }
    $bootstrapIdentity = Add-RetainedPathIdentity `
        -Path $bootstrapPath `
        -Directory $false `
        -RequireSingleLink $true `
        -Deletable:$false `
        -PassThru
    $bootstrapRecord = Read-StrictJson -Path $bootstrapPath -Identity $bootstrapIdentity
    if ($bootstrapName -ceq "state-root-reservation.json") {
        Assert-ExactProperties -Value $bootstrapRecord -Expected @(
            "authorization_payload_sha256", "coordinator_pid", "schema"
        ) -Label "state-root reservation"
        if (
            $bootstrapRecord.schema -cne "mrie.ir_s1_state_root_reservation.v1" -or
            $bootstrapRecord.authorization_payload_sha256 -cne $payloadSha256 -or
            $bootstrapRecord.coordinator_pid -ne [int]$request.coordinator_pid
        ) { throw "The state-root reservation binding is invalid." }
    }
    elseif ($bootstrapName -ceq "unexpected-state.json") {
        Assert-ExactProperties -Value $bootstrapRecord -Expected @("injected", "schema") -Label "unexpected state"
        if ($bootstrapRecord.schema -cne "mrie.ir_s1_stale_state_fixture.v1" -or $bootstrapRecord.injected -ne $true) {
            throw "The unexpected-state fixture is invalid."
        }
    }
    $bootstrapIdentities += $bootstrapIdentity
    Add-EvidenceProvenance -Path $bootstrapPath -Writer "COORDINATOR"
}
$bootstrapIdentityDigest = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value @(
    foreach ($bootstrapName in $coordinatorBootstrapRecords) {
        $bootstrapPath = Join-Path $stateRoot $bootstrapName
        [ordered]@{
            relative_path = $bootstrapName
            sha256 = Get-Sha256Hex -Bytes ((Add-RetainedPathIdentity -Path $bootstrapPath -Directory $false -RequireSingleLink $true -Deletable:$false -PassThru).ReadAllBytes($maxRecordBytes))
        }
    }
))
$bootstrapRetentionCount = $coordinatorBootstrapRecords.Count
if ($bootstrapRetentionCount -ne $(if ([string]$payload.scenario -ceq "stale_state") { 8 } else { 7 })) {
    throw "The bootstrap retained-identity count is invalid."
}

$terminalSlotClaim = Read-StrictJson -Path (Join-Path $stateRoot "terminal-slot-claim.json")
$stopSlotClaim = Read-StrictJson -Path (Join-Path $stateRoot "stop-slot-claim.json")
foreach ($claim in @($terminalSlotClaim, $stopSlotClaim)) {
    Assert-ExactProperties -Value $claim -Expected @(
        "authorization_payload_sha256",
        "coordinator_pid",
        "owner",
        "schema",
        "slot_name",
        "slot_token"
    ) -Label "output-slot claim"
}
if (
    $terminalSlotClaim.schema -cne "mrie.ir_s1_output_slot_claim.v1" -or
    $terminalSlotClaim.authorization_payload_sha256 -cne $payloadSha256 -or
    $terminalSlotClaim.coordinator_pid -ne [int]$request.coordinator_pid -or
    $terminalSlotClaim.owner -cne "BROKER" -or
    $terminalSlotClaim.slot_name -cne "terminal.json" -or
    $terminalSlotClaim.slot_token -cne [string]$request.terminal_slot_token -or
    $stopSlotClaim.schema -cne "mrie.ir_s1_output_slot_claim.v1" -or
    $stopSlotClaim.authorization_payload_sha256 -cne $payloadSha256 -or
    $stopSlotClaim.coordinator_pid -ne [int]$request.coordinator_pid -or
    $stopSlotClaim.owner -cne "COORDINATOR" -or
    $stopSlotClaim.slot_name -cne "stop-request.json" -or
    $stopSlotClaim.slot_token -cne [string]$request.stop_slot_token
) {
    throw "The pre-reserved output-slot ownership contract is invalid."
}
Assert-RetainedPathIdentities

$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object System.Security.Principal.WindowsPrincipal($identity)
if ($principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "REHEARSE_TOOL broker execution must remain non-elevated."
}

$script:coordinatorProcess = [System.Diagnostics.Process]::GetProcessById([int]$request.coordinator_pid)
$script:coordinatorStartTicks = [string]$request.coordinator_start_ticks
if (-not (Test-ProcessIdentityAlive -Process $script:coordinatorProcess -StartTicks $script:coordinatorStartTicks)) {
    throw "The coordinator process identity is stale."
}
$jobHandle = [MrieIrS1BrokerJob]::Open([string]$request.job_name)
$scenario = [string]$payload.scenario
$commandDeadlineDurationMilliseconds = [int]$payload.command_deadline_duration_milliseconds
$commandDeadlinePolicy = [string]$payload.command_deadline_policy
$fakeBackendPath = Join-Path $stateRoot "fake-policy-backend.json"
$fakeBackendIdentity = $null
$expectedBackendSha256 = $null
$expectedRulesSha256 = $null
$expectedFiltersSha256 = $null
$expectedServicesSha256 = $null
$expectedProfilesSha256 = $null
$expectedRuleFilterFingerprintSha256 = $null
$expectedServiceProfileFingerprintSha256 = $null
$lastRevalidationSequence = 0
$continuousCadenceMilliseconds = 500
$continuousCadenceTicks = ConvertTo-CheckedMonotonicTicks `
    -Milliseconds $continuousCadenceMilliseconds
$script:publicationStage = "PRE_INVENTORY"
$script:observationState = [pscustomobject]@{
    CadenceSequence = 0
    LastObservedTicks = 0L
    LastAdmissionTicks = 0L
    BatchBuffer = @()
    DurableBatchSequence = 0
    DurableBatchHash = ("0" * 64)
    UncommittedTailDisposition = "NONE"
}
$script:continuousBatchCountsByCommand = @{}
$script:activeCommandDeadlineContext = $null
$script:activeDeadlineTransitionPermit = $null
$script:pendingBatchAdmission = $null
$script:pendingNextCommandBinding = $null
$script:boundChildProcessIdentities = @()
$script:lastJobReconciliationReceipt = $null
$script:jobNonconvergenceInjectionConsumed = $false
$script:deadlineGateSequence = 0
$script:terminalPermitDisposition = "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
$script:terminalPermitFinalCheckedMonotonicTicks = "NONE"
$script:terminalPermitGateSequence = 0
$script:terminalPermitTransitionBindingSha256 = "NONE"
$script:terminalPermitConsumed = $false
$script:terminalCompetingOutcome = "NONE"
$fakeCleanupDisposition = "NOT_RECONCILED"
$fakeInstanceCountRemaining = 0
$fakeCleanupLedgerSequence = 1
$fakeReconciledDispositionSequences = @()
$fakeReconciledInstanceIds = @()
$fakeReconciliationBasis = "NO_DISPOSITIONS"
$fakeReconciledBackendSha256 = "NONE"
$fakeReconciledRulesSha256 = "NONE"
$fakeReconciledFiltersSha256 = "NONE"
$fakeReconciledServicesSha256 = "NONE"
$fakeReconciledProfilesSha256 = "NONE"
$fakeReconciledRuleFilterFingerprintSha256 = "NONE"
$fakeReconciledServiceProfileFingerprintSha256 = "NONE"
$script:failureDetail = "BOUNDED_BROKER_FAILURE"
$script:brokerStage = "ORCHESTRATE_REHEARSAL"
$script:brokerFailureDiagnosticEmitted = $false
$terminalWritten = $false
$jobTerminated = $false
$barrierReady = $false
$assignmentVerified = $false
$leaseValidated = $false
$leaseRejected = $false
$driftDetected = $false
$monitorOverrunDetected = $false
$script:monitorOverrunChildTerminated = $false
$script:deadlinePermitBindingMismatchRejected = $false
$script:syntheticCapacityCommandsCompleted = 0
$script:syntheticSample41Rejected = $false
$script:syntheticBatch5Rejected = $false
$script:syntheticHandle129Rejected = $false
$policyShapeTamperRejected = $false
$timeoutDetected = $false
$timeoutDeadlineMonotonicTicks = "NONE"
$timeoutEvidenceSha256 = "NONE"
$timeoutLastAdmittedCadenceSequence = 0
$timeoutObservedMonotonicTicks = "NONE"
$timeoutPostDeadlineSampleAdmitted = $false
$timeoutPostDeadlineTerminalOutcomeAdmitted = $false
$timeoutReason = "NONE"
$timeoutScheduledMonotonicTicks = "NONE"
$coordinatorLoss = $false
$mutationIntent = $false
$mutateThenThrow = $false
$cleanupWhileActiveRejected = $false
$childCreatedBeforeReady = $false
$expectedFault = $scenario -cne "success"
$terminalReason = "COMPLETE"
$startNonce = "lease-$($payloadSha256.Substring(0, 24).ToLowerInvariant())-0001"
$commandCount = 0

function New-FakeRule {
    param([Parameter(Mandatory = $true)][ValidateSet("IPV4", "IPV6")][string]$AddressFamily)

    $suffix = $AddressFamily.ToLowerInvariant()
    $remoteAddress = if ($AddressFamily -ceq "IPV4") { "0.0.0.0/0" } else { "::/0" }
    return [ordered]@{
        action = "BLOCK"
        address_family = $AddressFamily
        direction = "OUTBOUND"
        display_group = "MRIE-IR-S1-$($payloadSha256.Substring(0, 16).ToLowerInvariant())"
        display_name = "MRIE-IR-S1-$suffix-$($payloadSha256.Substring(0, 16).ToLowerInvariant())"
        enabled = $true
        enforcement_status = "ENFORCED"
        instance_id = "fake-$suffix-$($payloadSha256.Substring(0, 16).ToLowerInvariant())"
        interface_type = "ANY"
        local_address = "ANY"
        local_port = "ANY"
        policy_store = "PROJECT_LOCAL_FAKE_PERSISTENT_STORE"
        policy_store_source = "LOCAL"
        profiles = @("DOMAIN", "PRIVATE", "PUBLIC")
        program = "ANY"
        protocol = "ANY"
        remote_address = $remoteAddress
        remote_port = "ANY"
        security_descriptor = "NOT_APPLICABLE"
        service = "ANY"
    }
}

function New-FakeBackend {
    param([bool]$IncludeIpv6)

    $rules = @((New-FakeRule -AddressFamily "IPV4"))
    if ($IncludeIpv6) {
        $rules += New-FakeRule -AddressFamily "IPV6"
    }
    $addressFilters = @()
    $applicationFilters = @()
    $interfaceTypeFilters = @()
    $portProtocolFilters = @()
    $profileFilters = @()
    $securityFilters = @()
    $serviceFilters = @()
    $activeStoreRules = @()
    foreach ($rule in $rules) {
        $addressFilters += [ordered]@{
            address_family = [string]$rule.address_family
            local_address = "ANY"
            remote_address = [string]$rule.remote_address
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_address_filter.v1"
        }
        $applicationFilters += [ordered]@{
            package = "ANY"
            program = "ANY"
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_application_filter.v1"
        }
        $interfaceTypeFilters += [ordered]@{
            interface_type = "ANY"
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_interface_type_filter.v1"
        }
        $portProtocolFilters += [ordered]@{
            local_port = "ANY"
            protocol = "ANY"
            remote_port = "ANY"
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_port_protocol_filter.v1"
        }
        foreach ($profileName in @("DOMAIN", "PRIVATE", "PUBLIC")) {
            $profileFilters += [ordered]@{
                profile = $profileName
                rule_instance_id = [string]$rule.instance_id
                schema = "mrie.ir_s1_fake_profile_filter.v1"
            }
        }
        $securityFilters += [ordered]@{
            authentication = "NOT_REQUIRED"
            encryption = "NOT_REQUIRED"
            local_user = "ANY"
            remote_machine = "ANY"
            remote_user = "ANY"
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_security_filter.v1"
        }
        $serviceFilters += [ordered]@{
            rule_instance_id = [string]$rule.instance_id
            schema = "mrie.ir_s1_fake_service_filter.v1"
            service = "ANY"
        }
        $activeStoreRules += [ordered]@{
            action = [string]$rule.action
            address_family = [string]$rule.address_family
            direction = [string]$rule.direction
            display_group = [string]$rule.display_group
            display_name = [string]$rule.display_name
            enabled = [bool]$rule.enabled
            enforcement_status = [string]$rule.enforcement_status
            instance_id = [string]$rule.instance_id
            interface_type = [string]$rule.interface_type
            local_address = [string]$rule.local_address
            local_port = [string]$rule.local_port
            policy_source = "PROJECT_LOCAL_FAKE"
            profiles = @($rule.profiles)
            program = [string]$rule.program
            protocol = [string]$rule.protocol
            remote_address = [string]$rule.remote_address
            remote_port = [string]$rule.remote_port
            schema = "mrie.ir_s1_fake_active_store_rule.v1"
            security_descriptor = [string]$rule.security_descriptor
            service = [string]$rule.service
            source_store = [string]$rule.policy_store
        }
    }
    $backend = [ordered]@{
        active_store = [ordered]@{
            policy_source = "PROJECT_LOCAL_FAKE"
            rules = @($activeStoreRules)
            schema = "mrie.ir_s1_fake_active_store.v1"
            store_name = "ActiveStore"
        }
        bfe = [ordered]@{
            dependencies = @()
            display_name = "Base Filtering Engine"
            identity = "FAKE_BFE"
            name = "BFE"
            process_id = 4101
            running = $true
            service_type = "WIN32_SHARE_PROCESS"
            start_type = "AUTOMATIC"
            state = "RUNNING"
        }
        effective_policy = [ordered]@{
            active_store_name = "ActiveStore"
            enforced = $true
            enforcement_status = "ENFORCED"
            policy_source = "PROJECT_LOCAL_FAKE"
            rule_instance_ids = @($rules | ForEach-Object { [string]$_.instance_id })
            schema = "mrie.ir_s1_fake_effective_policy.v1"
        }
        filters = [ordered]@{
            address = @($addressFilters)
            application = @($applicationFilters)
            interface_type = @($interfaceTypeFilters)
            port_protocol = @($portProtocolFilters)
            profile = @($profileFilters)
            security = @($securityFilters)
            service = @($serviceFilters)
        }
        firewall_service = [ordered]@{
            dependencies = @("BFE")
            display_name = "Windows Defender Firewall"
            identity = "FAKE_MPS_SVC"
            name = "MpsSvc"
            process_id = 4102
            running = $true
            service_type = "WIN32_SHARE_PROCESS"
            start_type = "AUTOMATIC"
            state = "RUNNING"
        }
        policy_source = [ordered]@{
            name = "PROJECT_LOCAL_FAKE"
            schema = "mrie.ir_s1_fake_policy_source.v1"
            source_store = "PROJECT_LOCAL_FAKE_PERSISTENT_STORE"
            source_type = "LOCAL"
        }
        policy_store = [ordered]@{
            name = "PROJECT_LOCAL_FAKE_PERSISTENT_STORE"
            schema = "mrie.ir_s1_fake_policy_store.v1"
            store_type = "PERSISTENT_LOCAL"
            writable = $true
        }
        profiles = @(
            foreach ($profileName in @("DOMAIN", "PRIVATE", "PUBLIC")) {
                [ordered]@{
                    allow_inbound_rules = $true
                    allow_local_firewall_rules = $true
                    allow_local_ipsec_rules = $true
                    default_inbound_action = "BLOCK"
                    default_outbound_action = "ALLOW"
                    enabled = $true
                    log_allowed = $false
                    log_blocked = $true
                    log_ignored = $false
                    name = $profileName
                    notify_on_listen = $false
                    schema = "mrie.ir_s1_fake_firewall_profile.v1"
                }
            }
        )
        rules = @($rules)
        schema = "mrie.ir_s1_project_local_fake_policy.v2"
    }
    Assert-FakePolicyBackend -Backend $backend
    return $backend
}

function Assert-FakePolicyBackend {
    param([Parameter(Mandatory = $true)][object]$Backend)

    Assert-ExactProperties -Value $Backend -Expected @(
        "active_store",
        "bfe",
        "effective_policy",
        "filters",
        "firewall_service",
        "policy_source",
        "policy_store",
        "profiles",
        "rules",
        "schema"
    ) -Label "fake-policy backend"
    if ($Backend.schema -cne "mrie.ir_s1_project_local_fake_policy.v2") {
        throw "The fake-policy backend schema is invalid."
    }
    $rules = @($Backend.rules)
    if ($rules.Count -lt 1 -or $rules.Count -gt 2) {
        throw "The fake-policy rule cardinality is invalid."
    }
    $ruleIds = @()
    for ($ruleIndex = 0; $ruleIndex -lt $rules.Count; $ruleIndex++) {
        $rule = $rules[$ruleIndex]
        Assert-ExactProperties -Value $rule -Expected @(
            "action",
            "address_family",
            "direction",
            "display_group",
            "display_name",
            "enabled",
            "enforcement_status",
            "instance_id",
            "interface_type",
            "local_address",
            "local_port",
            "policy_store",
            "policy_store_source",
            "profiles",
            "program",
            "protocol",
            "remote_address",
            "remote_port",
            "security_descriptor",
            "service"
        ) -Label "fake-policy rule"
        $expectedFamily = if ($ruleIndex -eq 0) { "IPV4" } else { "IPV6" }
        $expectedSuffix = $expectedFamily.ToLowerInvariant()
        $expectedRemote = if ($expectedFamily -ceq "IPV4") { "0.0.0.0/0" } else { "::/0" }
        if (
            $rule.action -cne "BLOCK" -or
            $rule.address_family -cne $expectedFamily -or
            $rule.direction -cne "OUTBOUND" -or
            $rule.display_group -cne "MRIE-IR-S1-$($payloadSha256.Substring(0, 16).ToLowerInvariant())" -or
            $rule.display_name -cne "MRIE-IR-S1-$expectedSuffix-$($payloadSha256.Substring(0, 16).ToLowerInvariant())" -or
            $rule.enabled -isnot [bool] -or
            $rule.enforcement_status -cnotin @("ENFORCED", "NOT_ENFORCED") -or
            $rule.instance_id -cne "fake-$expectedSuffix-$($payloadSha256.Substring(0, 16).ToLowerInvariant())" -or
            $rule.interface_type -cne "ANY" -or
            $rule.local_address -cne "ANY" -or
            $rule.local_port -cne "ANY" -or
            $rule.policy_store -cne "PROJECT_LOCAL_FAKE_PERSISTENT_STORE" -or
            $rule.policy_store_source -cne "LOCAL" -or
            @($rule.profiles).Count -ne 3 -or
            $rule.profiles[0] -cne "DOMAIN" -or
            $rule.profiles[1] -cne "PRIVATE" -or
            $rule.profiles[2] -cne "PUBLIC" -or
            $rule.program -cne "ANY" -or
            $rule.protocol -cne "ANY" -or
            $rule.remote_address -cne $expectedRemote -or
            $rule.remote_port -cne "ANY" -or
            $rule.security_descriptor -cne "NOT_APPLICABLE" -or
            $rule.service -cne "ANY"
        ) {
            throw "A fake-policy rule has an invalid production-shaped value set."
        }
        $ruleIds += [string]$rule.instance_id
    }
    if (@($ruleIds | Sort-Object -Unique).Count -ne $rules.Count) {
        throw "The fake-policy rule instances are duplicated."
    }

    Assert-ExactProperties -Value $Backend.filters -Expected @(
        "address",
        "application",
        "interface_type",
        "port_protocol",
        "profile",
        "security",
        "service"
    ) -Label "fake-policy filters"
    $filterSpecifications = @(
        @("address", @("address_family", "local_address", "remote_address", "rule_instance_id", "schema"), "mrie.ir_s1_fake_address_filter.v1", 1),
        @("application", @("package", "program", "rule_instance_id", "schema"), "mrie.ir_s1_fake_application_filter.v1", 1),
        @("interface_type", @("interface_type", "rule_instance_id", "schema"), "mrie.ir_s1_fake_interface_type_filter.v1", 1),
        @("port_protocol", @("local_port", "protocol", "remote_port", "rule_instance_id", "schema"), "mrie.ir_s1_fake_port_protocol_filter.v1", 1),
        @("profile", @("profile", "rule_instance_id", "schema"), "mrie.ir_s1_fake_profile_filter.v1", 3),
        @("security", @("authentication", "encryption", "local_user", "remote_machine", "remote_user", "rule_instance_id", "schema"), "mrie.ir_s1_fake_security_filter.v1", 1),
        @("service", @("rule_instance_id", "schema", "service"), "mrie.ir_s1_fake_service_filter.v1", 1)
    )
    foreach ($filterSpecification in $filterSpecifications) {
        $filterName = [string]$filterSpecification[0]
        $filterItems = @($Backend.filters.$filterName)
        $perRule = [int]$filterSpecification[3]
        if ($filterItems.Count -ne ($rules.Count * $perRule)) {
            throw "A fake-policy filter family has invalid cardinality."
        }
        $seenFilterKeys = @{}
        foreach ($filter in $filterItems) {
            Assert-ExactProperties `
                -Value $filter `
                -Expected @($filterSpecification[1]) `
                -Label "fake-policy $filterName filter"
            if (
                $filter.schema -cne [string]$filterSpecification[2] -or
                $filter.rule_instance_id -isnot [string] -or
                $ruleIds -cnotcontains [string]$filter.rule_instance_id
            ) {
                throw "A fake-policy filter is not bound to one exact rule instance."
            }
            $filterKey = if ($filterName -ceq "profile") {
                "$($filter.rule_instance_id)|$($filter.profile)"
            }
            else {
                [string]$filter.rule_instance_id
            }
            if ($seenFilterKeys.ContainsKey($filterKey)) {
                throw "A fake-policy filter association is duplicated."
            }
            $seenFilterKeys[$filterKey] = $true
            $boundRule = @($rules | Where-Object { $_.instance_id -ceq $filter.rule_instance_id })[0]
            switch ($filterName) {
                "address" {
                    if (
                        $filter.address_family -cne $boundRule.address_family -or
                        $filter.local_address -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.local_address) -or
                        $filter.remote_address -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.remote_address)
                    ) { throw "The fake address filter has invalid typed values." }
                }
                "application" {
                    if (
                        $filter.package -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.package) -or
                        $filter.program -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.program)
                    ) {
                        throw "The fake application filter is invalid."
                    }
                }
                "interface_type" {
                    if ($filter.interface_type -cnotin @("ANY", "LAN", "WIRELESS", "REMOTE_ACCESS")) {
                        throw "The fake interface-type filter is invalid."
                    }
                }
                "port_protocol" {
                    if (
                        $filter.local_port -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.local_port) -or
                        $filter.protocol -cnotin @("ANY", "TCP", "UDP") -or
                        $filter.remote_port -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.remote_port)
                    ) { throw "The fake port/protocol filter is invalid." }
                }
                "profile" {
                    if ($filter.profile -cnotin @("DOMAIN", "PRIVATE", "PUBLIC")) {
                        throw "The fake profile filter is invalid."
                    }
                }
                "security" {
                    if (
                        $filter.authentication -cne "NOT_REQUIRED" -or
                        $filter.encryption -cne "NOT_REQUIRED" -or
                        $filter.local_user -cne "ANY" -or
                        $filter.remote_machine -cne "ANY" -or
                        $filter.remote_user -cne "ANY"
                    ) { throw "The fake security filter is invalid." }
                }
                "service" {
                    if (
                        $filter.service -isnot [string] -or
                        [string]::IsNullOrWhiteSpace([string]$filter.service)
                    ) {
                        throw "The fake service filter is invalid."
                    }
                }
            }
        }
    }

    $serviceSpecifications = @(
        [pscustomobject]@{
            Dependencies = @()
            DisplayName = "Base Filtering Engine"
            Identity = "FAKE_BFE"
            Name = "BFE"
            ProcessId = 4101
            Service = $Backend.bfe
        },
        [pscustomobject]@{
            Dependencies = @("BFE")
            DisplayName = "Windows Defender Firewall"
            Identity = "FAKE_MPS_SVC"
            Name = "MpsSvc"
            ProcessId = 4102
            Service = $Backend.firewall_service
        }
    )
    foreach ($serviceSpec in $serviceSpecifications) {
        $service = $serviceSpec.Service
        Assert-ExactProperties -Value $service -Expected @(
            "dependencies",
            "display_name",
            "identity",
            "name",
            "process_id",
            "running",
            "service_type",
            "start_type",
            "state"
        ) -Label "fake Windows service"
        if (
            $service.name -cne [string]$serviceSpec.Name -or
            $service.display_name -cne [string]$serviceSpec.DisplayName -or
            $service.identity -cne [string]$serviceSpec.Identity -or
            $service.process_id -isnot [int] -or
            $service.process_id -ne [int]$serviceSpec.ProcessId -or
            $service.running -isnot [bool] -or
            $service.service_type -cne "WIN32_SHARE_PROCESS" -or
            $service.start_type -cne "AUTOMATIC" -or
            $service.state -cnotin @("RUNNING", "STOPPED") -or
            ([bool]$service.running -and $service.state -cne "RUNNING") -or
            (-not [bool]$service.running -and $service.state -cne "STOPPED") -or
            @($service.dependencies).Count -ne @($serviceSpec.Dependencies).Count -or
            $null -ne (Compare-Object -ReferenceObject @($serviceSpec.Dependencies) -DifferenceObject @($service.dependencies))
        ) {
            throw "The fake BFE or MpsSvc service shape is invalid."
        }
    }

    $profiles = @($Backend.profiles)
    if ($profiles.Count -ne 3) {
        throw "The fake firewall profile cardinality is invalid."
    }
    for ($profileIndex = 0; $profileIndex -lt $profiles.Count; $profileIndex++) {
        $profile = $profiles[$profileIndex]
        Assert-ExactProperties -Value $profile -Expected @(
            "allow_inbound_rules",
            "allow_local_firewall_rules",
            "allow_local_ipsec_rules",
            "default_inbound_action",
            "default_outbound_action",
            "enabled",
            "log_allowed",
            "log_blocked",
            "log_ignored",
            "name",
            "notify_on_listen",
            "schema"
        ) -Label "fake firewall profile"
        $expectedProfileName = @("DOMAIN", "PRIVATE", "PUBLIC")[$profileIndex]
        if (
            $profile.schema -cne "mrie.ir_s1_fake_firewall_profile.v1" -or
            $profile.name -cne $expectedProfileName -or
            $profile.allow_inbound_rules -isnot [bool] -or
            $profile.allow_local_firewall_rules -isnot [bool] -or
            $profile.allow_local_ipsec_rules -isnot [bool] -or
            $profile.default_inbound_action -cnotin @("BLOCK", "ALLOW") -or
            $profile.default_outbound_action -cnotin @("BLOCK", "ALLOW") -or
            $profile.enabled -isnot [bool] -or
            $profile.log_allowed -isnot [bool] -or
            $profile.log_blocked -isnot [bool] -or
            $profile.log_ignored -isnot [bool] -or
            $profile.notify_on_listen -isnot [bool]
        ) {
            throw "A fake firewall profile has an invalid complete state."
        }
    }

    Assert-ExactProperties -Value $Backend.policy_store -Expected @(
        "name", "schema", "store_type", "writable"
    ) -Label "fake persistent policy store"
    if (
        $Backend.policy_store.name -cne "PROJECT_LOCAL_FAKE_PERSISTENT_STORE" -or
        $Backend.policy_store.schema -cne "mrie.ir_s1_fake_policy_store.v1" -or
        $Backend.policy_store.store_type -cne "PERSISTENT_LOCAL" -or
        $Backend.policy_store.writable -isnot [bool]
    ) { throw "The fake persistent policy store is invalid." }
    Assert-ExactProperties -Value $Backend.policy_source -Expected @(
        "name", "schema", "source_store", "source_type"
    ) -Label "fake policy source"
    if (
        $Backend.policy_source.name -cne "PROJECT_LOCAL_FAKE" -or
        $Backend.policy_source.schema -cne "mrie.ir_s1_fake_policy_source.v1" -or
        $Backend.policy_source.source_store -cne $Backend.policy_store.name -or
        $Backend.policy_source.source_type -cne "LOCAL"
    ) { throw "The fake policy source is invalid." }
    Assert-ExactProperties -Value $Backend.effective_policy -Expected @(
        "active_store_name",
        "enforced",
        "enforcement_status",
        "policy_source",
        "rule_instance_ids",
        "schema"
    ) -Label "fake effective policy"
    if (
        $Backend.effective_policy.active_store_name -cne "ActiveStore" -or
        $Backend.effective_policy.enforced -isnot [bool] -or
        $Backend.effective_policy.enforcement_status -cnotin @("ENFORCED", "NOT_ENFORCED") -or
        $Backend.effective_policy.policy_source -cne $Backend.policy_source.name -or
        $Backend.effective_policy.schema -cne "mrie.ir_s1_fake_effective_policy.v1" -or
        @($Backend.effective_policy.rule_instance_ids).Count -ne $rules.Count -or
        $null -ne (Compare-Object -ReferenceObject $ruleIds -DifferenceObject @($Backend.effective_policy.rule_instance_ids))
    ) { throw "The fake effective-policy projection is invalid." }
    Assert-ExactProperties -Value $Backend.active_store -Expected @(
        "policy_source", "rules", "schema", "store_name"
    ) -Label "fake ActiveStore projection"
    if (
        $Backend.active_store.policy_source -cne $Backend.policy_source.name -or
        $Backend.active_store.schema -cne "mrie.ir_s1_fake_active_store.v1" -or
        $Backend.active_store.store_name -cne "ActiveStore" -or
        @($Backend.active_store.rules).Count -ne $rules.Count
    ) { throw "The fake ActiveStore projection is invalid." }
    for ($activeIndex = 0; $activeIndex -lt $rules.Count; $activeIndex++) {
        $activeRule = @($Backend.active_store.rules)[$activeIndex]
        Assert-ExactProperties -Value $activeRule -Expected @(
            "action",
            "address_family",
            "direction",
            "display_group",
            "display_name",
            "enabled",
            "enforcement_status",
            "instance_id",
            "interface_type",
            "local_address",
            "local_port",
            "policy_source",
            "profiles",
            "program",
            "protocol",
            "remote_address",
            "remote_port",
            "schema",
            "security_descriptor",
            "service",
            "source_store"
        ) -Label "fake ActiveStore rule"
        $sourceRule = $rules[$activeIndex]
        if (
            $activeRule.schema -cne "mrie.ir_s1_fake_active_store_rule.v1" -or
            $activeRule.policy_source -cne $Backend.policy_source.name -or
            $activeRule.source_store -cne $Backend.policy_store.name -or
            $activeRule.instance_id -cne $sourceRule.instance_id -or
            $activeRule.address_family -cne $sourceRule.address_family
        ) { throw "A fake ActiveStore rule identity is invalid." }
        foreach ($projectedProperty in @(
            "action",
            "direction",
            "display_group",
            "display_name",
            "enabled",
            "enforcement_status",
            "interface_type",
            "local_address",
            "local_port",
            "profiles",
            "program",
            "protocol",
            "remote_address",
            "remote_port",
            "security_descriptor",
            "service"
        )) {
            if (
                (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $activeRule.$projectedProperty)) -cne
                    (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $sourceRule.$projectedProperty))
            ) {
                throw "A fake ActiveStore rule projection is inconsistent."
            }
        }
    }
}

function Invoke-FakePolicyTamperProof {
    param([Parameter(Mandatory = $true)][object]$Baseline)

    Assert-FakePolicyBackend -Backend $Baseline
    $caseNames = @(
        "ACTIVE_STORE_DUPLICATE",
        "ADDRESS_FILTER_SCHEMA_TAMPER",
        "APPLICATION_FILTER_SCHEMA_TAMPER",
        "BACKEND_EXTRA_FIELD",
        "BACKEND_MISSING_FIELD",
        "BFE_WRONG_TYPE",
        "EFFECTIVE_POLICY_DUPLICATE_INSTANCE",
        "FILTER_DUPLICATE",
        "INSTANCE_ID_TAMPER",
        "INTERFACE_TYPE_FILTER_SCHEMA_TAMPER",
        "MPSSVC_DEPENDENCY_DUPLICATE",
        "POLICY_SOURCE_WRONG_TYPE",
        "POLICY_STORE_WRONG_TYPE",
        "PORT_PROTOCOL_FILTER_SCHEMA_TAMPER",
        "PROFILE_DUPLICATE",
        "PROFILE_FILTER_SCHEMA_TAMPER",
        "PROFILE_WRONG_TYPE",
        "RULE_DUPLICATE",
        "RULE_WRONG_TYPE",
        "SECURITY_FILTER_SCHEMA_TAMPER",
        "SERVICE_FILTER_SCHEMA_TAMPER"
    )
    $rejectedCases = @()
    foreach ($caseName in $caseNames) {
        $baselineJson = $utf8.GetString((ConvertTo-CanonicalBytes -Value $Baseline))
        $tampered = $baselineJson | ConvertFrom-Json
        switch ($caseName) {
            "ACTIVE_STORE_DUPLICATE" {
                $tampered.active_store.rules = @($tampered.active_store.rules) + @(
                    $tampered.active_store.rules[0]
                )
            }
            "ADDRESS_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.address[0].schema = "TAMPERED"
            }
            "APPLICATION_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.application[0].schema = "TAMPERED"
            }
            "BACKEND_EXTRA_FIELD" {
                $tampered = (
                    $baselineJson.Substring(0, $baselineJson.Length - 1) +
                    ',"unexpected":true}'
                ) | ConvertFrom-Json
            }
            "BACKEND_MISSING_FIELD" {
                $tampered.PSObject.Properties.Remove("schema")
            }
            "BFE_WRONG_TYPE" { $tampered.bfe.process_id = "4101" }
            "EFFECTIVE_POLICY_DUPLICATE_INSTANCE" {
                $tampered.effective_policy.rule_instance_ids[1] =
                    $tampered.effective_policy.rule_instance_ids[0]
            }
            "FILTER_DUPLICATE" {
                $tampered.filters.address = @($tampered.filters.address) + @(
                    $tampered.filters.address[0]
                )
            }
            "INSTANCE_ID_TAMPER" { $tampered.rules[0].instance_id = "fake-tampered" }
            "INTERFACE_TYPE_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.interface_type[0].schema = "TAMPERED"
            }
            "MPSSVC_DEPENDENCY_DUPLICATE" {
                $tampered.firewall_service.dependencies = @("BFE", "BFE")
            }
            "POLICY_SOURCE_WRONG_TYPE" { $tampered.policy_source.source_type = 7 }
            "POLICY_STORE_WRONG_TYPE" { $tampered.policy_store.writable = "true" }
            "PORT_PROTOCOL_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.port_protocol[0].schema = "TAMPERED"
            }
            "PROFILE_DUPLICATE" {
                $tampered.profiles = @($tampered.profiles) + @($tampered.profiles[0])
            }
            "PROFILE_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.profile[0].schema = "TAMPERED"
            }
            "PROFILE_WRONG_TYPE" { $tampered.profiles[0].enabled = "true" }
            "RULE_DUPLICATE" {
                $tampered.rules = @($tampered.rules) + @($tampered.rules[0])
            }
            "RULE_WRONG_TYPE" { $tampered.rules[0].enabled = "true" }
            "SECURITY_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.security[0].schema = "TAMPERED"
            }
            "SERVICE_FILTER_SCHEMA_TAMPER" {
                $tampered.filters.service[0].schema = "TAMPERED"
            }
        }
        $rejected = $false
        try {
            Assert-FakePolicyBackend -Backend $tampered
        }
        catch {
            $rejected = $true
        }
        if (-not $rejected) {
            throw "A required production-shaped fake-policy tamper was accepted."
        }
        $rejectedCases += $caseName
    }
    if (
        $rejectedCases.Count -ne $caseNames.Count -or
        $null -ne (Compare-Object -ReferenceObject $caseNames -DifferenceObject $rejectedCases)
    ) {
        throw "The production-shaped fake-policy tamper proof is incomplete."
    }
    return @($rejectedCases)
}

function Get-FakePolicyFingerprints {
    param([Parameter(Mandatory = $true)][object]$Backend)

    Assert-FakePolicyBackend -Backend $Backend
    $rules = [ordered]@{
        rules = @($Backend.rules)
        schema = "mrie.ir_s1_fake_rules_fingerprint_input.v1"
    }
    $filters = [ordered]@{
        filters = $Backend.filters
        schema = "mrie.ir_s1_fake_filters_fingerprint_input.v1"
    }
    $services = [ordered]@{
        bfe = $Backend.bfe
        firewall_service = $Backend.firewall_service
        schema = "mrie.ir_s1_fake_services_fingerprint_input.v1"
    }
    $profiles = [ordered]@{
        profiles = $Backend.profiles
        schema = "mrie.ir_s1_fake_profiles_fingerprint_input.v1"
    }
    $ruleFilter = [ordered]@{
        active_store = $Backend.active_store
        effective_policy = $Backend.effective_policy
        filters = $Backend.filters
        policy_source = $Backend.policy_source
        policy_store = $Backend.policy_store
        rules = @($Backend.rules)
        schema = "mrie.ir_s1_fake_rule_filter_fingerprint_input.v1"
    }
    $serviceProfile = [ordered]@{
        bfe = $Backend.bfe
        firewall_service = $Backend.firewall_service
        profiles = $Backend.profiles
        schema = "mrie.ir_s1_fake_service_profile_fingerprint_input.v1"
    }
    return [pscustomobject]@{
        FiltersSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $filters)
        ProfilesSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $profiles)
        RuleFilterSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $ruleFilter)
        RulesSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $rules)
        ServiceProfileSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $serviceProfile)
        ServicesSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $services)
    }
}

function New-FakeMutationOperation {
    param(
        [Parameter(Mandatory = $true)][object]$Backend,
        [Parameter(Mandatory = $true)][ValidateSet("IPV4", "IPV6")][string]$AddressFamily,
        [Parameter(Mandatory = $true)][int]$LedgerSequence
    )

    $fingerprints = Get-FakePolicyFingerprints -Backend $Backend
    $rule = @($Backend.rules | Where-Object { $_.address_family -ceq $AddressFamily })[0]
    $instanceId = [string]$rule.instance_id
    return [ordered]@{
        active_store_projection = @(
            $Backend.active_store.rules | Where-Object { $_.instance_id -ceq $instanceId }
        )[0]
        bfe = $Backend.bfe
        effective_policy = $Backend.effective_policy
        expected_after_backend_sha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $Backend)
        expected_after_filters_sha256 = [string]$fingerprints.FiltersSha256
        expected_after_profiles_sha256 = [string]$fingerprints.ProfilesSha256
        expected_after_rule_filter_fingerprint_sha256 = [string]$fingerprints.RuleFilterSha256
        expected_after_rules_sha256 = [string]$fingerprints.RulesSha256
        expected_after_service_profile_fingerprint_sha256 = [string]$fingerprints.ServiceProfileSha256
        expected_after_services_sha256 = [string]$fingerprints.ServicesSha256
        filters = [ordered]@{
            address = @($Backend.filters.address | Where-Object { $_.rule_instance_id -ceq $instanceId })
            application = @($Backend.filters.application | Where-Object { $_.rule_instance_id -ceq $instanceId })
            interface_type = @($Backend.filters.interface_type | Where-Object { $_.rule_instance_id -ceq $instanceId })
            port_protocol = @($Backend.filters.port_protocol | Where-Object { $_.rule_instance_id -ceq $instanceId })
            profile = @($Backend.filters.profile | Where-Object { $_.rule_instance_id -ceq $instanceId })
            security = @($Backend.filters.security | Where-Object { $_.rule_instance_id -ceq $instanceId })
            service = @($Backend.filters.service | Where-Object { $_.rule_instance_id -ceq $instanceId })
        }
        firewall_service = $Backend.firewall_service
        ledger_sequence = $LedgerSequence
        policy_source = $Backend.policy_source
        policy_store = $Backend.policy_store
        profiles = @($Backend.profiles)
        rule = [ordered]@{
            action = [string]$rule.action
            address_family = [string]$rule.address_family
            direction = [string]$rule.direction
            display_group = [string]$rule.display_group
            display_name = [string]$rule.display_name
            enabled = [bool]$rule.enabled
            enforcement_status = [string]$rule.enforcement_status
            instance_id = [string]$rule.instance_id
            interface_type = [string]$rule.interface_type
            local_address = [string]$rule.local_address
            local_port = [string]$rule.local_port
            operation = "CREATE"
            policy_store = [string]$rule.policy_store
            policy_store_source = [string]$rule.policy_store_source
            profiles = @($rule.profiles)
            program = [string]$rule.program
            protocol = [string]$rule.protocol
            remote_address = [string]$rule.remote_address
            remote_port = [string]$rule.remote_port
            security_descriptor = [string]$rule.security_descriptor
            service = [string]$rule.service
        }
        schema = "mrie.ir_s1_fake_mutation_operation.v1"
    }
}

function Write-FakeRuleDisposition {
    param(
        [Parameter(Mandatory = $true)][object]$Backend,
        [Parameter(Mandatory = $true)][object]$IntendedOperation,
        [switch]$ThrowAfterMutationBeforeFinalSuccess
    )

    $addressFamily = [string]$IntendedOperation.rule.address_family
    $pendingName = if ($addressFamily -ceq "IPV4") {
        "rule-disposition-ipv4.json"
    }
    else {
        "rule-disposition-ipv6.json"
    }
    $finalName = if ($addressFamily -ceq "IPV4") {
        "rule-final-success-ipv4.json"
    }
    else {
        "rule-final-success-ipv6.json"
    }
    $priorBackendSha256 = if ($null -eq $script:fakeBackendIdentity) {
        "ABSENT"
    }
    else {
        Get-FileSha256 -Path $fakeBackendPath -Identity $script:fakeBackendIdentity
    }
    Write-CreateOnceJson -Path (Join-Path $stateRoot $pendingName) -Value ([ordered]@{
        address_family = $addressFamily
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        disposition = "PENDING_OR_UNKNOWN"
        intended_operation = $IntendedOperation
        ledger_sequence = [int]$IntendedOperation.ledger_sequence
        possible_mutation = $true
        prior_backend_sha256 = $priorBackendSha256
        schema = "mrie.ir_s1_fake_rule_disposition.v3"
    })
    Assert-RetainedPathIdentities
    $script:fakeBackendIdentity = Write-ReplaceJson `
        -Path $fakeBackendPath `
        -Value $Backend `
        -PriorIdentity $script:fakeBackendIdentity
    $observed = Read-StrictJson -Path $fakeBackendPath -Identity $script:fakeBackendIdentity
    $observedBytes = $script:fakeBackendIdentity.ReadAllBytes($maxRecordBytes)
    Assert-FakePolicyBackend -Backend $observed
    if ($ThrowAfterMutationBeforeFinalSuccess) {
        throw [MrieIrS1ExpectedFakeMutationException]::new("EXPECTED_FAKE_MUTATION_SENTINEL")
    }
    $fingerprints = Get-FakePolicyFingerprints -Backend $observed
    if (
        (Get-Sha256Hex -Bytes $observedBytes) -cne
            [string]$IntendedOperation.expected_after_backend_sha256 -or
        $fingerprints.RulesSha256 -cne [string]$IntendedOperation.expected_after_rules_sha256 -or
        $fingerprints.FiltersSha256 -cne [string]$IntendedOperation.expected_after_filters_sha256 -or
        $fingerprints.ServicesSha256 -cne [string]$IntendedOperation.expected_after_services_sha256 -or
        $fingerprints.ProfilesSha256 -cne [string]$IntendedOperation.expected_after_profiles_sha256 -or
        $fingerprints.RuleFilterSha256 -cne
            [string]$IntendedOperation.expected_after_rule_filter_fingerprint_sha256 -or
        $fingerprints.ServiceProfileSha256 -cne
            [string]$IntendedOperation.expected_after_service_profile_fingerprint_sha256
    ) {
        throw "The exact fake-rule transition did not reach its intended fingerprint set."
    }
    $returnedRule = @(
        $observed.rules | Where-Object { $_.address_family -ceq $addressFamily }
    )[0]
    Write-CreateOnceJson -Path (Join-Path $stateRoot $finalName) -Value ([ordered]@{
        address_family = $addressFamily
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        disposition = "CREATED_EXACT_FAKE_RULE"
        intended_operation = $IntendedOperation
        ledger_sequence = ([int]$IntendedOperation.ledger_sequence + 1)
        observed_backend_sha256 = Get-Sha256Hex -Bytes $observedBytes
        observed_filters_sha256 = [string]$fingerprints.FiltersSha256
        observed_profiles_sha256 = [string]$fingerprints.ProfilesSha256
        observed_rule_filter_fingerprint_sha256 = [string]$fingerprints.RuleFilterSha256
        observed_rules_sha256 = [string]$fingerprints.RulesSha256
        observed_service_profile_fingerprint_sha256 = [string]$fingerprints.ServiceProfileSha256
        observed_services_sha256 = [string]$fingerprints.ServicesSha256
        pending_disposition_sha256 = Get-Sha256Hex -Bytes (
            Read-StrictBytes `
                -Path (Join-Path $stateRoot $pendingName) `
                -Maximum $maxRecordBytes
        )
        pending_ledger_sequence = [int]$IntendedOperation.ledger_sequence
        returned_rule_instance = $returnedRule
        schema = "mrie.ir_s1_fake_rule_final_success.v1"
    })
}

function New-DriftedFakeBackend {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("RULES", "FILTERS", "SERVICES", "PROFILES")]
        [string]$Component
    )

    $drifted = New-FakeBackend -IncludeIpv6 $true
    switch ($Component) {
        "RULES" {
            $drifted.rules[0].enabled = $false
            $drifted.active_store.rules[0].enabled = $false
        }
        "FILTERS" { $drifted.filters.port_protocol[0].protocol = "TCP" }
        "SERVICES" {
            $drifted.firewall_service.running = $false
            $drifted.firewall_service.state = "STOPPED"
        }
        "PROFILES" { $drifted.profiles[2].enabled = $false }
    }
    Assert-FakePolicyBackend -Backend $drifted
    return $drifted
}

function Invoke-FakeDriftInjection {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)]
        [ValidateSet("RULES", "FILTERS", "SERVICES", "PROFILES")]
        [string]$Component,
        [Parameter(Mandatory = $true)]
        [ValidateSet("INJECTION_IMMEDIATE", "ORDINARY_MONITORING_DEFERRED")]
        [string]$ClassificationMode,
        [Parameter(Mandatory = $true)][bool]$ClassificationPerformed,
        [Parameter(Mandatory = $true)][int]$TriggerAfterCadenceSequence
    )

    $drifted = New-DriftedFakeBackend -Component $Component
    $injectedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $suffix = $CommandOrdinal.ToString("0000")
    Write-CreateOnceJson -Path (Join-Path $stateRoot "drift-injection-$suffix.json") -Value ([ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        cadence_sample_admitted = $false
        classification_mode = $ClassificationMode
        classification_performed = $ClassificationPerformed
        command_ordinal = $CommandOrdinal
        component = $Component
        expected_pre_backend_sha256 = $expectedBackendSha256
        injected_monotonic_ticks = $injectedTicks.ToString()
        intended_post_backend_sha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $drifted)
        monotonic_frequency = [System.Diagnostics.Stopwatch]::Frequency.ToString()
        schema = "mrie.ir_s1_drift_injection.v1"
        trigger_after_cadence_sequence = $TriggerAfterCadenceSequence
    })
    $script:fakeBackendIdentity = Write-ReplaceJson `
        -Path $fakeBackendPath `
        -Value $drifted `
        -PriorIdentity $script:fakeBackendIdentity
}

function Write-MonitorOverrunEvidence {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$ScheduledMonotonicTicks,
        [Parameter(Mandatory = $true)][long]$ObservedMonotonicTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineIssuedTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256,
        [Parameter(Mandatory = $true)][int]$SampleCount,
        [Parameter(Mandatory = $true)]
        [ValidateSet("NONE", "CHILD_EXITED", "COORDINATOR_LOST", "STOP_REQUESTED")]
        [string]$ObservedTerminalSignal
    )

    $overrunContext = $script:activeCommandDeadlineContext
    if (
        $null -eq $overrunContext -or
        $overrunContext.State -cne "ACTIVE" -or
        $overrunContext.CommandOrdinal -ne $CommandOrdinal -or
        $overrunContext.IssuedTicks -ne $CommandDeadlineIssuedTicks -or
        $overrunContext.DeadlineTicks -ne $CommandDeadlineTicks -or
        $overrunContext.DeadlineSha256 -cne $CommandDeadlineSha256 -or
        $overrunContext.MonitorOverrunAdmissionTicks -ne 0 -or
        $overrunContext.MonitorOverrunEvidenceName -cne "NONE" -or
        $overrunContext.MonitorOverrunEvidenceSha256 -cne "NONE" -or
        $overrunContext.MonitorOverrunTransitionBindingSha256 -cne "NONE" -or
        $null -ne $script:activeDeadlineTransitionPermit
    ) {
        throw "Monitor-overrun publication lacks one exact active command context."
    }
    if ($ObservedMonotonicTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $ObservedMonotonicTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $ObservedTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_ENTRY_DEADLINE"
    }
    $intervalDeadlineTicks = Add-CheckedMonotonicTicks `
        -StartTicks $ScheduledMonotonicTicks `
        -DurationTicks $continuousCadenceTicks
    if ($ObservedMonotonicTicks -lt $intervalDeadlineTicks) {
        throw "A monitor overrun cannot be admitted before its frozen interval deadline."
    }
    if ($ObservedTerminalSignal -ceq "CHILD_EXITED") {
        return [pscustomobject]@{ Outcome = "CHILD_EXITED"; SampleCount = $SampleCount }
    }
    $overrunReconciliationTicks = ConvertTo-CheckedMonotonicTicks `
        -Milliseconds $monitorOverrunReconciliationTimeoutMilliseconds
    $publicationReserveTicks = ConvertTo-CheckedMonotonicTicks `
        -Milliseconds $monitorOverrunPublicationReserveMilliseconds
    $latestSafeOverrunReconciliationStartTicks = (
        $CommandDeadlineTicks - $overrunReconciliationTicks - $publicationReserveTicks
    )
    if (
        $CommandDeadlineIssuedTicks -le 0 -or
        $latestSafeOverrunReconciliationStartTicks -le $CommandDeadlineIssuedTicks -or
        $SampleCount -lt 0
    ) {
        throw "Monitor-overrun containment received an invalid command budget."
    }
    $beforeOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($beforeOverrunReconciliationTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $beforeOverrunReconciliationTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $ObservedTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_BEFORE_RECONCILIATION_DEADLINE"
    }
    if ($beforeOverrunReconciliationTicks -ge $latestSafeOverrunReconciliationStartTicks) {
        $script:failureDetail = "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED"
        throw "Monitor-overrun reconciliation cannot start within its reserved command-deadline budget."
    }
    $overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 409 `
        -Purpose "MONITOR_OVERRUN" `
        -BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds
    $script:monitorOverrunChildTerminated = $true
    $activeAtTerminalObservation = [int]$overrunReconciliation.active_processes_final
    $afterOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($afterOverrunReconciliationTicks -ge $CommandDeadlineTicks) {
        $postReconciliationTerminalSignal = if ($activeAtTerminalObservation -eq 0) {
            "CHILD_EXITED"
        }
        else {
            $ObservedTerminalSignal
        }
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $afterOverrunReconciliationTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $postReconciliationTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_AFTER_RECONCILIATION_DEADLINE"
    }
    if ($activeAtTerminalObservation -ne 0) {
        throw "Monitor-overrun termination did not reconcile to zero active processes."
    }
    $latestSafeOverrunPublicationTicks = $CommandDeadlineTicks - $publicationReserveTicks
    if ($afterOverrunReconciliationTicks -ge $latestSafeOverrunPublicationTicks) {
        $script:failureDetail = "MONITOR_OVERRUN_PUBLICATION_BUDGET_EXHAUSTED"
        throw "Monitor-overrun evidence cannot start within its reserved publication budget."
    }
    $suffix = $CommandOrdinal.ToString("0000")
    $overrunEvidenceName = "monitor-overrun-observed-$suffix.json"
    $overrunEvidencePath = Join-Path $stateRoot $overrunEvidenceName
    $overrunRecord = [ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        active_processes_at_terminal_observation = $activeAtTerminalObservation
        cadence_milliseconds = $continuousCadenceMilliseconds
        cadence_ticks = $continuousCadenceTicks.ToString()
        command_deadline_monotonic_ticks = $CommandDeadlineTicks.ToString()
        command_deadline_sha256 = $CommandDeadlineSha256
        command_ordinal = $CommandOrdinal
        deadline_precedence_checked = $true
        last_admitted_cadence_sequence = [int]$script:observationState.CadenceSequence
        missed_interval_deadline_ticks = $intervalDeadlineTicks.ToString()
        observed_monotonic_ticks = $ObservedMonotonicTicks.ToString()
        observed_terminal_signal = "CHILD_EXITED"
        sample_admitted = $false
        scheduled_monotonic_ticks = $ScheduledMonotonicTicks.ToString()
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        schema = "mrie.ir_s1_monitor_overrun.v6"
        fixture_child_terminated = $true
        termination_exit_code = 409
    }
    $expectedOverrunEvidenceSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value $overrunRecord
    )
    $overrunPublication = Write-CreateOnceJsonBeforeDeadline `
        -Path $overrunEvidencePath `
        -PublicationDeadlineTicks $CommandDeadlineTicks `
        -CommitContext $overrunContext `
        -EvidenceName $overrunEvidenceName `
        -Value $overrunRecord
    if ($overrunPublication.Disposition -ceq "DEADLINE_REJECTED") {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks ([long]$overrunPublication.AdmissionTicks) `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal "CHILD_EXITED" `
            -PrecedenceStage "MONITOR_OVERRUN_PUBLICATION_ADMISSION_DEADLINE"
    }
    if ($overrunPublication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {
        throw "Monitor-overrun publication returned an invalid admitted disposition."
    }
    $overrunEvidenceCanonicalPath = [System.IO.Path]::GetFullPath(
        $overrunEvidencePath
    ).TrimEnd("\")
    if (-not $script:pathIdentityRegistry.ContainsKey($overrunEvidenceCanonicalPath)) {
        throw "Committed monitor-overrun evidence lacks a retained final identity."
    }
    $overrunEvidenceRegistryEntry = $script:pathIdentityRegistry[$overrunEvidenceCanonicalPath]
    $retainedOverrunEvidenceSha256 = Get-Sha256Hex -Bytes (
        $overrunEvidenceRegistryEntry.Identity.ReadAllBytes($maxRecordBytes)
    )
    if (
        $overrunPublication.AdmissionTicks -le $CommandDeadlineIssuedTicks -or
        $overrunPublication.AdmissionTicks -ge $CommandDeadlineTicks -or
        $overrunPublication.EvidenceSha256 -cne $expectedOverrunEvidenceSha256 -or
        $retainedOverrunEvidenceSha256 -cne $expectedOverrunEvidenceSha256 -or
        $overrunContext.State -cne "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION" -or
        $overrunContext.MonitorOverrunAdmissionTicks -ne $overrunPublication.AdmissionTicks -or
        $overrunContext.MonitorOverrunEvidenceName -cne $overrunEvidenceName -or
        $overrunContext.MonitorOverrunEvidenceSha256 -cne $expectedOverrunEvidenceSha256 -or
        $overrunContext.MonitorOverrunTransitionBindingSha256 -cne "NONE" -or
        (
            $overrunContext.GateSequence -ne 0 -and
            $overrunContext.GateSequence -ne $script:deadlineGateSequence
        ) -or
        $script:deadlineGateSequence -lt 0 -or
        $script:deadlineGateSequence -ge [Int32]::MaxValue
    ) {
        throw "Committed monitor-overrun publication binding is invalid."
    }
    $monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)
    $monitorOverrunTransitionBindingSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value ([ordered]@{
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            capacity_contract_sha256 = [string]$capacityPreflight.Sha256
            child_process_creation_filetime_utc = [string]$overrunContext.ChildProcessCreationFileTimeUtc
            child_process_id = [int]$overrunContext.ChildProcessId
            child_process_image_path = [string]$overrunContext.ChildProcessImagePath
            child_ready_sha256 = [string]$overrunContext.ChildReadySha256
            command_binding_sha256 = [string]$overrunContext.CommandBindingSha256
            command_complete_sha256 = "NONE"
            command_deadline_issued_monotonic_ticks = $CommandDeadlineIssuedTicks.ToString()
            command_deadline_monotonic_ticks = $CommandDeadlineTicks.ToString()
            command_deadline_sha256 = $CommandDeadlineSha256
            command_descriptor_sha256 = [string]$overrunContext.CommandDescriptorSha256
            command_ordinal = $CommandOrdinal
            command_output_sha256 = "NONE"
            gate_sequence = $monitorOverrunGateSequence
            lease_binding_state = [string]$overrunContext.LeaseBindingState
            lease_consumed_sha256 = [string]$overrunContext.LeaseConsumedSha256
            lease_sha256 = [string]$overrunContext.LeaseSha256
            monitor_overrun_admission_monotonic_ticks = ([long]$overrunPublication.AdmissionTicks).ToString()
            monitor_overrun_evidence_name = $overrunEvidenceName
            monitor_overrun_evidence_sha256 = $retainedOverrunEvidenceSha256
            next_command_binding_sha256 = "NONE"
            stage = "MONITOR_OVERRUN_PUBLICATION_ADMISSION"
            transition = "COMMIT_MONITOR_OVERRUN"
        })
    )
    $script:deadlineGateSequence = $monitorOverrunGateSequence
    $overrunContext.GateSequence = $monitorOverrunGateSequence
    $overrunContext.MonitorOverrunTransitionBindingSha256 = $monitorOverrunTransitionBindingSha256
    $script:monitorOverrunDetected = $true
    $overrunContext.State = "MONITOR_OVERRUN_COMMITTED"
    return [pscustomobject]@{
        Outcome = "MONITOR_OVERRUN"
        SampleCount = $SampleCount
    }
}

function New-CommandTimeoutResult {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineIssuedTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256,
        [Parameter(Mandatory = $true)][long]$ScheduledMonotonicTicks,
        [Parameter(Mandatory = $true)][long]$ObservedMonotonicTicks,
        [Parameter(Mandatory = $true)][int]$SampleCount,
        [Parameter(Mandatory = $true)]
        [ValidateSet("NONE", "CHILD_EXITED", "COORDINATOR_LOST", "STOP_REQUESTED", "NOT_OBSERVED_DEADLINE_PRECEDENCE")]
        [string]$CompetingTerminalSignal,
        [Parameter(Mandatory = $true)][string]$PrecedenceStage
    )

    if (
        $null -ne $script:activeCommandDeadlineContext -and
        $script:activeCommandDeadlineContext.State -in @(
            "MONITOR_OVERRUN_PUBLICATION_ARMED",
            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",
            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",
            "MONITOR_OVERRUN_COMMITTED",
            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"
        )
    ) {
        throw "A committed or armed monitor-overrun transition cannot be overwritten by timeout."
    }
    $reconciliation = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 408 `
        -Purpose "COMMAND_DEADLINE_EXPIRY" `
        -BoundMilliseconds $jobReconciliationTimeoutMilliseconds
    if ($null -ne $script:activeDeadlineTransitionPermit) {
        $script:activeDeadlineTransitionPermit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
    }
    if ($null -ne $script:activeCommandDeadlineContext) {
        $script:activeCommandDeadlineContext.State = "TIMED_OUT"
    }
    $observationSnapshot = $script:observationState
    if (
        $CommandOrdinal -le 0 -or
        $CommandDeadlineIssuedTicks -le 0 -or
        $CommandDeadlineTicks -le $CommandDeadlineIssuedTicks -or
        $ObservedMonotonicTicks -lt $CommandDeadlineTicks -or
        $ScheduledMonotonicTicks -le 0 -or
        $SampleCount -lt 0 -or
        $CommandDeadlineSha256 -cnotmatch "^[0-9A-F]{64}$" -or
        [string]::IsNullOrEmpty($PrecedenceStage)
    ) {
        throw "A command-timeout result is invalid."
    }
    return [pscustomobject]@{
        CommandDeadlineIssuedTicks = $CommandDeadlineIssuedTicks
        CommandDeadlineSha256 = $CommandDeadlineSha256
        CommandDeadlineTicks = $CommandDeadlineTicks
        CommandOrdinal = $CommandOrdinal
        CompetingTerminalSignal = $CompetingTerminalSignal
        LastAdmittedCadenceSequence = [int]$observationSnapshot.CadenceSequence
        LastAdmittedMonotonicTicks = [long]$observationSnapshot.LastObservedTicks
        LastAdmissionMonotonicTicks = [long]$observationSnapshot.LastAdmissionTicks
        ObservedMonotonicTicks = $ObservedMonotonicTicks
        Outcome = "TIMEOUT"
        PostDeadlineSampleAdmitted = $false
        PostDeadlineTerminalOutcomeAdmitted = $false
        PrecedenceStage = $PrecedenceStage
        ReconciliationReceipt = $reconciliation
        SampleCount = $SampleCount
        ScheduledMonotonicTicks = $ScheduledMonotonicTicks
    }
}

function New-ActiveCommandDeadlineContext {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$IssuedTicks,
        [Parameter(Mandatory = $true)][long]$DeadlineTicks,
        [Parameter(Mandatory = $true)][string]$DeadlineSha256,
        [Parameter(Mandatory = $true)][object]$DeadlineIdentity,
        [Parameter(Mandatory = $true)][object]$CommandBinding
    )

    if (
        $CommandOrdinal -lt 1 -or $CommandOrdinal -gt $capacityMaximumCommands -or
        $IssuedTicks -le 0 -or $DeadlineTicks -le $IssuedTicks -or
        $DeadlineSha256 -cnotmatch "^[0-9A-F]{64}$"
    ) {
        throw "An active command-deadline context is invalid."
    }
    return [pscustomobject]@{
        BatchChainSha256 = [string]$script:observationState.DurableBatchHash
        ChildProcessCreationFileTimeUtc = [string]$CommandBinding.ChildProcessCreationFileTimeUtc
        ChildProcessId = [int]$CommandBinding.ChildProcessId
        ChildProcessImagePath = [string]$CommandBinding.ChildProcessImagePath
        ChildProcessIdentity = $CommandBinding.ChildProcessIdentity
        ChildReadyIdentity = $CommandBinding.ChildReadyIdentity
        ChildReadySha256 = [string]$CommandBinding.ChildReadySha256
        CommandBindingSha256 = [string]$CommandBinding.CommandBindingSha256
        CommandCompleteSha256 = "NONE"
        CommandDescriptorSha256 = [string]$CommandBinding.CommandDescriptorSha256
        CommandOrdinal = $CommandOrdinal
        CommandOutputSha256 = "NONE"
        DeadlineIdentity = $DeadlineIdentity
        DeadlinePolicySha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
            capacity_contract_sha256 = [string]$capacityPreflight.Sha256
            command_deadline_sha256 = $DeadlineSha256
            command_ordinal = $CommandOrdinal
            policy = $commandDeadlinePolicy
        }))
        DeadlineSha256 = $DeadlineSha256
        DeadlineTicks = $DeadlineTicks
        GateSequence = 0
        IssuedTicks = $IssuedTicks
        LeaseBindingState = "NOT_ISSUED"
        LeaseConsumedSha256 = "NONE"
        LeaseSha256 = "NONE"
        MonitorOverrunAdmissionTicks = 0L
        MonitorOverrunEvidenceName = "NONE"
        MonitorOverrunEvidenceSha256 = "NONE"
        MonitorOverrunTransitionBindingSha256 = "NONE"
        RetainedEvidenceSha256 = $DeadlineSha256
        State = "ACTIVE"
    }
}

function Get-RetainedCommandBinding {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][string]$ChildReadyPath
    )

    $childReadyIdentity = Add-RetainedPathIdentity `
        -Path $ChildReadyPath `
        -Directory $false `
        -PassThru
    $childReadyBytes = $childReadyIdentity.ReadAllBytes($maxRecordBytes)
    $childReadySha256 = Get-Sha256Hex -Bytes $childReadyBytes
    $childReady = Read-StrictJson -Path $ChildReadyPath -Identity $childReadyIdentity
    Assert-ExactProperties -Value $childReady -Expected @(
        "authorization_payload_sha256", "command_descriptor", "command_descriptor_sha256",
        "command_ordinal", "job_membership_verified", "process_creation_filetime_utc",
        "process_id", "process_image_path", "schema", "sole_job_member_verified",
        "suspended", "suspended_state_verified"
    ) -Label "suspended child record"
    $descriptor = $childReady.command_descriptor
    Assert-ExactProperties -Value $descriptor -Expected @(
        "arguments", "authorization_payload_sha256", "command_ordinal", "command_profile_id",
        "creation_flags", "environment", "executable_governing_identity_sha256",
        "executable_path", "job_name", "scenario", "schema", "working_directory"
    ) -Label "command descriptor"
    Assert-ExactProperties -Value $descriptor.environment -Expected @("SystemRoot", "TEMP", "TMP", "WINDIR") -Label "command environment"
    $arguments = @($descriptor.arguments)
    $expectedProgram = switch ([string]$descriptor.command_profile_id) {
        "WINDOWS_POWERSHELL_SHORT_1500MS_V1" { "[System.Threading.Thread]::Sleep(1500)" }
        "WINDOWS_POWERSHELL_LONG_30000MS_V1" { "[System.Threading.Thread]::Sleep(30000)" }
        "WINDOWS_POWERSHELL_OVERRUN_8000MS_V1" { "[System.Threading.Thread]::Sleep(8000)" }
        default { throw "The command profile is not one of the three governed profiles." }
    }
    $runtimeIdentity = @($canonicalGoverningIdentities | Where-Object { $_.role -ceq "WINDOWS_POWERSHELL_RUNTIME" })
    $descriptorSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $descriptor)
    if (
        $childReady.schema -cne "mrie.ir_s1_suspended_child.v2" -or
        $childReady.authorization_payload_sha256 -cne $payloadSha256 -or
        $childReady.command_ordinal -ne $CommandOrdinal -or
        $childReady.job_membership_verified -ne $true -or
        $childReady.sole_job_member_verified -ne $true -or
        $childReady.suspended -ne $true -or
        $childReady.suspended_state_verified -ne $true -or
        $childReady.command_descriptor_sha256 -cne $descriptorSha256 -or
        $descriptor.schema -cne $commandDescriptorSchema -or
        $descriptor.authorization_payload_sha256 -cne $payloadSha256 -or
        $descriptor.command_ordinal -ne $CommandOrdinal -or
        $descriptor.executable_path -cne $actualPowerShellRuntimePath -or
        $runtimeIdentity.Count -ne 1 -or
        $descriptor.executable_governing_identity_sha256 -cne [string]$runtimeIdentity[0].sha256 -or
        $descriptor.working_directory -cne $projectRoot -or
        $descriptor.job_name -cne [string]$request.job_name -or
        $descriptor.scenario -cne $scenario -or
        $descriptor.creation_flags -ne $frozenCommandCreationFlags -or
        $arguments.Count -ne 5 -or $arguments[0] -cne "-NoLogo" -or
        $arguments[1] -cne "-NoProfile" -or $arguments[2] -cne "-NonInteractive" -or
        $arguments[3] -cne "-Command" -or $arguments[4] -cne $expectedProgram -or
        $descriptor.environment.SystemRoot -cne [string]$env:SystemRoot -or
        $descriptor.environment.TEMP -cne (Join-Path $stateRoot "process-temp") -or
        $descriptor.environment.TMP -cne (Join-Path $stateRoot "process-temp") -or
        $descriptor.environment.WINDIR -cne [string]$env:SystemRoot -or
        $childReady.process_id -isnot [int] -or $childReady.process_id -le 0 -or
        $childReady.process_creation_filetime_utc -isnot [string] -or
        $childReady.process_creation_filetime_utc -cnotmatch "^[0-9]{10,20}$" -or
        $childReady.process_image_path -cne $actualPowerShellRuntimePath
    ) { throw "The command descriptor or suspended-child binding is invalid." }
    $childIdentityRejectionMessage = "The retained child process identity is stale, replayed, or substituted."
    $identityWasPreviouslyBound = @(
        $script:boundChildProcessIdentities | Where-Object {
            $_.ProcessId -eq [uint32]$childReady.process_id -and
            $_.ProcessCreationFileTimeUtc -ceq [string]$childReady.process_creation_filetime_utc -and
            $_.ProcessImagePath -ceq [string]$childReady.process_image_path
        }
    ).Count -ne 0
    if ($identityWasPreviouslyBound) {
        throw $childIdentityRejectionMessage
    }
    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild($jobHandle, [uint32]$childReady.process_id)
    $childProcessIdentity.RevalidateActiveIdentity()
    if (
        $childProcessIdentity.ProcessCreationFileTimeUtc -cne [string]$childReady.process_creation_filetime_utc -or
        $childProcessIdentity.ProcessImagePath -cne [string]$childReady.process_image_path -or
        -not $childProcessIdentity.IsInJob($jobHandle) -or
        [MrieIrS1BrokerJob]::Active($jobHandle) -ne 1
    ) { $childProcessIdentity.Dispose(); throw $childIdentityRejectionMessage }
    $script:boundChildProcessIdentities += $childProcessIdentity
    $bindingSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
        authorization_payload_sha256 = $payloadSha256
        child_process_creation_filetime_utc = [string]$childReady.process_creation_filetime_utc
        child_process_id = [int]$childReady.process_id
        child_process_image_path = [string]$childReady.process_image_path
        child_ready_sha256 = $childReadySha256
        command_descriptor_sha256 = $descriptorSha256
        command_ordinal = $CommandOrdinal
        job_name = [string]$request.job_name
        scenario = $scenario
    }))
    Add-EvidenceProvenance -Path $ChildReadyPath -Writer "COORDINATOR"
    return [pscustomobject]@{
        ChildProcessCreationFileTimeUtc = [string]$childReady.process_creation_filetime_utc
        ChildProcessId = [int]$childReady.process_id
        ChildProcessImagePath = [string]$childReady.process_image_path
        ChildProcessIdentity = $childProcessIdentity
        ChildReadyIdentity = $childReadyIdentity
        ChildReadySha256 = $childReadySha256
        CommandBindingSha256 = $bindingSha256
        CommandDescriptorSha256 = $descriptorSha256
        CommandOrdinal = $CommandOrdinal
    }
}

function Publish-CommandDeadlineForBinding {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][object]$CommandBinding,
        [AllowNull()][object]$PredecessorPermit = $null
    )

    $predecessorCommandOrdinal = 0
    $predecessorCommandDeadlineSha256 = "NONE"
    $predecessorStartLeaseSha256 = "NONE"
    $predecessorLeaseConsumedSha256 = "NONE"
    $predecessorCommandOutputSha256 = "NONE"
    $predecessorCommandCompleteSha256 = "NONE"
    $predecessorCheckedMonotonicTicks = "NONE"
    $predecessorGateSequence = 0
    $predecessorTransitionBindingSha256 = "NONE"
    if ($CommandOrdinal -gt 1) {
        $predecessorContext = $script:activeCommandDeadlineContext
        if (
            $null -eq $PredecessorPermit -or
            $null -eq $predecessorContext -or
            -not [bool]$PredecessorPermit.Consumed -or
            [string]$PredecessorPermit.PermitSchema -cne $deadlineTransitionPermitSchema -or
            [string]$PredecessorPermit.Transition -cne "ISSUE_NEXT_COMMAND_DEADLINE" -or
            [int]$PredecessorPermit.CommandOrdinal -ne ($CommandOrdinal - 1)
        ) { throw "The next deadline lacks its exact consumed predecessor permit." }
        $predecessorSuffix = ($CommandOrdinal - 1).ToString("0000")
        $predecessorPaths = [ordered]@{
            deadline = Join-Path $stateRoot "command-deadline-$predecessorSuffix.json"
            start_lease = Join-Path $stateRoot "start-lease-$predecessorSuffix.json"
            lease_consumed = Join-Path $stateRoot "lease-consumed-$predecessorSuffix.json"
            command_output = Join-Path $stateRoot "command-output-$predecessorSuffix.json"
            command_complete = Join-Path $stateRoot "command-complete-$predecessorSuffix.json"
        }
        $predecessorHashes = @{}
        foreach ($predecessorName in $predecessorPaths.Keys) {
            $predecessorPath = [string]$predecessorPaths[$predecessorName]
            $predecessorIdentity = Add-RetainedPathIdentity -Path $predecessorPath -Directory $false -PassThru
            $predecessorRecord = Read-StrictJson -Path $predecessorPath -Identity $predecessorIdentity
            $predecessorHashes[$predecessorName] = Get-FileSha256 -Path $predecessorPath -Identity $predecessorIdentity
            if ($predecessorRecord.command_ordinal -ne ($CommandOrdinal - 1)) {
                throw "A next-deadline predecessor has the wrong command ordinal."
            }
        }
        if (
            [string]$predecessorHashes.deadline -cne [string]$PredecessorPermit.DeadlineSha256 -or
            [string]$predecessorHashes.start_lease -cne [string]$PredecessorPermit.LeaseSha256 -or
            [string]$predecessorHashes.lease_consumed -cne [string]$predecessorContext.LeaseConsumedSha256 -or
            [string]$predecessorHashes.command_output -cne [string]$predecessorContext.CommandOutputSha256 -or
            [string]$predecessorHashes.command_complete -cne [string]$predecessorContext.CommandCompleteSha256
        ) { throw "The next deadline predecessor hash chain is invalid." }
        $predecessorCommandOrdinal = $CommandOrdinal - 1
        $predecessorCommandDeadlineSha256 = [string]$predecessorHashes.deadline
        $predecessorStartLeaseSha256 = [string]$predecessorHashes.start_lease
        $predecessorLeaseConsumedSha256 = [string]$predecessorHashes.lease_consumed
        $predecessorCommandOutputSha256 = [string]$predecessorHashes.command_output
        $predecessorCommandCompleteSha256 = [string]$predecessorHashes.command_complete
        $predecessorCheckedMonotonicTicks = ([long]$PredecessorPermit.CheckedMonotonicTicks).ToString()
        $predecessorGateSequence = [int]$PredecessorPermit.GateSequence
        $predecessorTransitionBindingSha256 = [string]$PredecessorPermit.TransitionBindingSha256
    }
    $issuedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $durationTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $commandDeadlineDurationMilliseconds
    $deadlineTicks = Add-CheckedMonotonicTicks -StartTicks $issuedTicks -DurationTicks $durationTicks
    $suffix = $CommandOrdinal.ToString("0000")
    $deadlinePath = Join-Path $stateRoot "command-deadline-$suffix.json"
    $deadlineRecord = [ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        child_process_creation_filetime_utc = [string]$CommandBinding.ChildProcessCreationFileTimeUtc
        child_process_id = [int]$CommandBinding.ChildProcessId
        child_process_image_path = [string]$CommandBinding.ChildProcessImagePath
        child_ready_sha256 = [string]$CommandBinding.ChildReadySha256
        command_binding_sha256 = [string]$CommandBinding.CommandBindingSha256
        command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds
        command_deadline_policy = $commandDeadlinePolicy
        command_descriptor_sha256 = [string]$CommandBinding.CommandDescriptorSha256
        command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds
        command_ordinal = $CommandOrdinal
        deadline_monotonic_ticks = $deadlineTicks.ToString()
        duration_ticks = $durationTicks.ToString()
        issued_monotonic_ticks = $issuedTicks.ToString()
        monotonic_frequency = [System.Diagnostics.Stopwatch]::Frequency.ToString()
        predecessor_checked_monotonic_ticks = $predecessorCheckedMonotonicTicks
        predecessor_command_complete_sha256 = $predecessorCommandCompleteSha256
        predecessor_command_deadline_sha256 = $predecessorCommandDeadlineSha256
        predecessor_command_ordinal = $predecessorCommandOrdinal
        predecessor_command_output_sha256 = $predecessorCommandOutputSha256
        predecessor_gate_sequence = $predecessorGateSequence
        predecessor_lease_consumed_sha256 = $predecessorLeaseConsumedSha256
        predecessor_start_lease_sha256 = $predecessorStartLeaseSha256
        predecessor_transition_binding_sha256 = $predecessorTransitionBindingSha256
        scenario = $scenario
        schema = "mrie.ir_s1_command_deadline.v5"
    }
    Write-CreateOnceJson -Path $deadlinePath -Value $deadlineRecord
    $deadlineIdentity = Add-RetainedPathIdentity -Path $deadlinePath -Directory $false -PassThru
    $deadlineBytes = $deadlineIdentity.ReadAllBytes($maxRecordBytes)
    $deadlineSha256 = Get-Sha256Hex -Bytes $deadlineBytes
    if ((Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $deadlineRecord)) -cne $deadlineSha256) {
        throw "The command deadline was not durably read back in canonical form."
    }
    $postwriteTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($postwriteTicks -ge $deadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal -CommandDeadlineIssuedTicks $issuedTicks `
            -CommandDeadlineTicks $deadlineTicks -CommandDeadlineSha256 $deadlineSha256 `
            -ScheduledMonotonicTicks $issuedTicks -ObservedMonotonicTicks $postwriteTicks `
            -SampleCount 0 -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "IMMEDIATELY_AFTER_NEXT_COMMAND_DEADLINE_DURABLE_READBACK"
    }
    $context = New-ActiveCommandDeadlineContext `
        -CommandOrdinal $CommandOrdinal -IssuedTicks $issuedTicks -DeadlineTicks $deadlineTicks `
        -DeadlineSha256 $deadlineSha256 -DeadlineIdentity $deadlineIdentity `
        -CommandBinding $CommandBinding
    return [pscustomobject]@{
        CommandDeadlineDurationTicks = $durationTicks
        CommandDeadlineIdentity = $deadlineIdentity
        CommandDeadlineIssuedTicks = $issuedTicks
        CommandDeadlinePath = $deadlinePath
        CommandDeadlineSha256 = $deadlineSha256
        CommandDeadlineTicks = $deadlineTicks
        Context = $context
        Outcome = "DEADLINE_ISSUED"
    }
}

function Resolve-ActiveCommandDeadline {
    param(
        [Parameter(Mandatory = $true)][string]$Stage,
        [Parameter(Mandatory = $true)]
        [ValidateSet("NONE", "CHILD_EXITED", "COORDINATOR_LOST", "STOP_REQUESTED", "NOT_OBSERVED_DEADLINE_PRECEDENCE")]
        [string]$CompetingTerminalSignal,
        [Parameter(Mandatory = $true)][int]$SampleCount
    )

    $stageTransitions = @{
        AFTER_CONTINUOUS_BATCH_WRITE = "ADMIT_CONTINUOUS_BATCH"
        IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE = "ISSUE_NEXT_COMMAND_DEADLINE"
        AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF = "ACCEPT_COMMAND_COMPLETION"
        IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE = "ACCEPT_SCENARIO_TERMINAL"
    }
    if (-not $stageTransitions.ContainsKey($Stage)) {
        throw "A deadline gate stage is not in the exact transition map."
    }
    $context = $script:activeCommandDeadlineContext
    if ($null -eq $context -or $context.State -cnotin @("ACTIVE", "ACCEPTED")) {
        throw "No reusable active command deadline is available."
    }
    $now = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($now -ge [long]$context.DeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal ([int]$context.CommandOrdinal) `
            -CommandDeadlineIssuedTicks ([long]$context.IssuedTicks) `
            -CommandDeadlineTicks ([long]$context.DeadlineTicks) `
            -CommandDeadlineSha256 ([string]$context.DeadlineSha256) `
            -ScheduledMonotonicTicks ([long]$context.IssuedTicks) `
            -ObservedMonotonicTicks $now `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $CompetingTerminalSignal `
            -PrecedenceStage $Stage
    }
    if ($scenario -ceq "deadline_revalidation_crossing") {
        Wait-UntilIrS1MonotonicTicks -TargetTicks ([long]$context.DeadlineTicks)
    }
    $context.DeadlineIdentity.Revalidate()
    $context.ChildReadyIdentity.Revalidate()
    $context.ChildProcessIdentity.RevalidateIdentity()
    $retainedBytes = $context.DeadlineIdentity.ReadAllBytes($maxRecordBytes)
    $retainedSha256 = Get-Sha256Hex -Bytes $retainedBytes
    $retainedDeadlinePolicySha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value ([ordered]@{
            capacity_contract_sha256 = [string]$capacityPreflight.Sha256
            command_deadline_sha256 = [string]$context.DeadlineSha256
            command_ordinal = [int]$context.CommandOrdinal
            policy = $commandDeadlinePolicy
        })
    )
    if (
        $retainedSha256 -cne [string]$context.DeadlineSha256 -or
        $retainedSha256 -cne [string]$context.RetainedEvidenceSha256 -or
        $retainedDeadlinePolicySha256 -cne [string]$context.DeadlinePolicySha256
    ) {
        throw "The retained command-deadline evidence changed."
    }
    $afterRevalidation = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($afterRevalidation -ge [long]$context.DeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal ([int]$context.CommandOrdinal) `
            -CommandDeadlineIssuedTicks ([long]$context.IssuedTicks) `
            -CommandDeadlineTicks ([long]$context.DeadlineTicks) `
            -CommandDeadlineSha256 ([string]$context.DeadlineSha256) `
            -ScheduledMonotonicTicks ([long]$context.IssuedTicks) `
            -ObservedMonotonicTicks $afterRevalidation `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $CompetingTerminalSignal `
            -PrecedenceStage ($Stage + "_AFTER_RETAINED_DEADLINE_REVALIDATION")
    }
    $script:deadlineGateSequence++
    $context.GateSequence = $script:deadlineGateSequence
    $nextCommandBindingSha256 = if ($Stage -ceq "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE") {
        if ($null -eq $script:pendingNextCommandBinding) { throw "The prepared next-command binding is absent." }
        $script:pendingNextCommandBinding.ChildReadyIdentity.Revalidate()
        $script:pendingNextCommandBinding.ChildProcessIdentity.RevalidateActiveIdentity()
        [string]$script:pendingNextCommandBinding.CommandBindingSha256
    }
    else { "NONE" }
    if ($context.LeaseBindingState -cnotin @("NOT_ISSUED", "ISSUED_NOT_CONSUMED", "CONSUMED", "REJECTED")) {
        throw "The lease binding state is invalid."
    }
    $transitionBindingSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
        child_process_creation_filetime_utc = [string]$context.ChildProcessCreationFileTimeUtc
        child_process_id = [int]$context.ChildProcessId
        child_process_image_path = [string]$context.ChildProcessImagePath
        child_ready_sha256 = [string]$context.ChildReadySha256
        command_complete_sha256 = [string]$context.CommandCompleteSha256
        command_binding_sha256 = [string]$context.CommandBindingSha256
        command_descriptor_sha256 = [string]$context.CommandDescriptorSha256
        command_output_sha256 = [string]$context.CommandOutputSha256
        command_ordinal = [int]$context.CommandOrdinal
        deadline_sha256 = [string]$context.DeadlineSha256
        gate_sequence = $script:deadlineGateSequence
        lease_binding_state = [string]$context.LeaseBindingState
        lease_consumed_sha256 = [string]$context.LeaseConsumedSha256
        lease_sha256 = [string]$context.LeaseSha256
        next_command_binding_sha256 = $nextCommandBindingSha256
        stage = $Stage
        transition = [string]$stageTransitions[$Stage]
    }))
    $permit = [pscustomobject]@{
        CheckedMonotonicTicks = $afterRevalidation
        ChildProcessCreationFileTimeUtc = [string]$context.ChildProcessCreationFileTimeUtc
        ChildProcessId = [int]$context.ChildProcessId
        ChildProcessImagePath = [string]$context.ChildProcessImagePath
        ChildReadySha256 = [string]$context.ChildReadySha256
        CommandBindingSha256 = [string]$context.CommandBindingSha256
        CommandDescriptorSha256 = [string]$context.CommandDescriptorSha256
        CommandOrdinal = [int]$context.CommandOrdinal
        CompetingTerminalSignal = $CompetingTerminalSignal
        Consumed = $false
        DeadlinePolicySha256 = [string]$context.DeadlinePolicySha256
        DeadlineSha256 = [string]$context.DeadlineSha256
        DeadlineTicks = [long]$context.DeadlineTicks
        GateSequence = $script:deadlineGateSequence
        LeaseBindingState = [string]$context.LeaseBindingState
        LeaseSha256 = [string]$context.LeaseSha256
        NextCommandBindingSha256 = $nextCommandBindingSha256
        PermitSchema = $deadlineTransitionPermitSchema
        SampleCount = $SampleCount
        Stage = $Stage
        Transition = [string]$stageTransitions[$Stage]
        TransitionBindingSha256 = $transitionBindingSha256
    }
    $script:activeDeadlineTransitionPermit = $permit
    return [pscustomobject]@{ Outcome = "PERMIT"; Permit = $permit }
}

function Use-DeadlineTransitionPermit {
    param(
        [Parameter(Mandatory = $true)][object]$Permit,
        [Parameter(Mandatory = $true)][string]$Transition
    )

    Assert-ExactProperties -Value $Permit -Expected @(
        "CheckedMonotonicTicks",
        "ChildProcessCreationFileTimeUtc",
        "ChildProcessId",
        "ChildProcessImagePath",
        "ChildReadySha256",
        "CommandBindingSha256",
        "CommandDescriptorSha256",
        "CommandOrdinal",
        "CompetingTerminalSignal",
        "Consumed",
        "DeadlinePolicySha256",
        "DeadlineSha256",
        "DeadlineTicks",
        "GateSequence",
        "LeaseBindingState",
        "LeaseSha256",
        "NextCommandBindingSha256",
        "PermitSchema",
        "SampleCount",
        "Stage",
        "Transition",
        "TransitionBindingSha256"
    ) -Label "deadline transition permit"
    $context = $script:activeCommandDeadlineContext
    $stageTransitions = @{
        AFTER_CONTINUOUS_BATCH_WRITE = "ADMIT_CONTINUOUS_BATCH"
        IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE = "ISSUE_NEXT_COMMAND_DEADLINE"
        AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF = "ACCEPT_COMMAND_COMPLETION"
        IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE = "ACCEPT_SCENARIO_TERMINAL"
    }
    $consumptionDeadlineSha256 = "INVALID"
    try {
        if ($null -eq $context) { throw "The active deadline context is absent." }
        $context.DeadlineIdentity.Revalidate()
        $context.ChildReadyIdentity.Revalidate()
        $context.ChildProcessIdentity.RevalidateIdentity()
        $consumptionDeadlineBytes = $context.DeadlineIdentity.ReadAllBytes($maxRecordBytes)
        $consumptionDeadlineSha256 = Get-Sha256Hex -Bytes $consumptionDeadlineBytes
    }
    catch {
        $Permit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
        $script:deadlinePermitBindingMismatchRejected = $true
        throw "A deadline transition permit could not revalidate its retained deadline identity."
    }
    $expectedNextBindingSha256 = if ($Transition -ceq "ISSUE_NEXT_COMMAND_DEADLINE") {
        if ($null -eq $script:pendingNextCommandBinding) { "INVALID" }
        else { [string]$script:pendingNextCommandBinding.CommandBindingSha256 }
    }
    else { "NONE" }
    $expectedTransitionBindingSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
        child_process_creation_filetime_utc = [string]$context.ChildProcessCreationFileTimeUtc
        child_process_id = [int]$context.ChildProcessId
        child_process_image_path = [string]$context.ChildProcessImagePath
        child_ready_sha256 = [string]$context.ChildReadySha256
        command_complete_sha256 = [string]$context.CommandCompleteSha256
        command_binding_sha256 = [string]$context.CommandBindingSha256
        command_descriptor_sha256 = [string]$context.CommandDescriptorSha256
        command_output_sha256 = [string]$context.CommandOutputSha256
        command_ordinal = [int]$context.CommandOrdinal
        deadline_sha256 = [string]$context.DeadlineSha256
        gate_sequence = [int]$context.GateSequence
        lease_binding_state = [string]$context.LeaseBindingState
        lease_consumed_sha256 = [string]$context.LeaseConsumedSha256
        lease_sha256 = [string]$context.LeaseSha256
        next_command_binding_sha256 = $expectedNextBindingSha256
        stage = [string]$Permit.Stage
        transition = $Transition
    }))
    $valid = (
        $null -ne $context -and
        $null -ne $script:activeDeadlineTransitionPermit -and
        [object]::ReferenceEquals($Permit, $script:activeDeadlineTransitionPermit) -and
        -not [bool]$Permit.Consumed -and
        $stageTransitions.ContainsKey([string]$Permit.Stage) -and
        [string]$stageTransitions[[string]$Permit.Stage] -ceq $Transition -and
        [string]$Permit.Transition -ceq $Transition -and
        [int]$Permit.CommandOrdinal -eq [int]$context.CommandOrdinal -and
        [string]$Permit.PermitSchema -ceq $deadlineTransitionPermitSchema -and
        [string]$Permit.CommandDescriptorSha256 -ceq [string]$context.CommandDescriptorSha256 -and
        [string]$Permit.ChildReadySha256 -ceq [string]$context.ChildReadySha256 -and
        [int]$Permit.ChildProcessId -eq [int]$context.ChildProcessId -and
        [string]$Permit.ChildProcessCreationFileTimeUtc -ceq [string]$context.ChildProcessCreationFileTimeUtc -and
        [string]$Permit.ChildProcessImagePath -ceq [string]$context.ChildProcessImagePath -and
        [string]$Permit.CommandBindingSha256 -ceq [string]$context.CommandBindingSha256 -and
        [string]$Permit.LeaseBindingState -ceq [string]$context.LeaseBindingState -and
        [string]$Permit.LeaseSha256 -ceq [string]$context.LeaseSha256 -and
        [string]$Permit.NextCommandBindingSha256 -ceq $expectedNextBindingSha256 -and
        [string]$Permit.TransitionBindingSha256 -ceq $expectedTransitionBindingSha256 -and
        [string]$Permit.DeadlineSha256 -ceq [string]$context.DeadlineSha256 -and
        $consumptionDeadlineSha256 -ceq [string]$context.DeadlineSha256 -and
        $consumptionDeadlineSha256 -ceq [string]$Permit.DeadlineSha256 -and
        [string]$Permit.DeadlinePolicySha256 -ceq [string]$context.DeadlinePolicySha256 -and
        [long]$Permit.DeadlineTicks -eq [long]$context.DeadlineTicks -and
        [int]$Permit.GateSequence -eq [int]$context.GateSequence -and
        [int]$Permit.GateSequence -eq [int]$script:deadlineGateSequence -and
        [long]$Permit.CheckedMonotonicTicks -gt 0 -and
        [long]$Permit.CheckedMonotonicTicks -lt [long]$context.DeadlineTicks -and
        [int]$Permit.SampleCount -ge 0 -and
        [string]$Permit.CompetingTerminalSignal -in @(
            "NONE", "CHILD_EXITED", "COORDINATOR_LOST", "STOP_REQUESTED",
            "NOT_OBSERVED_DEADLINE_PRECEDENCE"
        )
    )
    if (-not $valid) {
        $Permit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
        $script:deadlinePermitBindingMismatchRejected = $true
        throw "A deadline transition permit was stale, reused, or unbound."
    }
    if ($scenario -ceq "next_deadline_transition_pause" -and $Transition -ceq "ISSUE_NEXT_COMMAND_DEADLINE") {
        Wait-UntilIrS1MonotonicTicks -TargetTicks ([long]$context.DeadlineTicks)
    }
    $finalAdjacentMonotonicTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($finalAdjacentMonotonicTicks -ge [long]$context.DeadlineTicks) {
        $Permit.Consumed = $true
        $script:activeDeadlineTransitionPermit = $null
        if (
            $Transition -ceq "ADMIT_CONTINUOUS_BATCH" -and
            $null -eq $script:pendingBatchAdmission
        ) {
            throw "A deadline-crossed batch permit lacks its pending admission."
        }
        if ($Transition -ceq "ADMIT_CONTINUOUS_BATCH") {
            $script:observationState = [pscustomobject]@{
                CadenceSequence = [int]$script:observationState.CadenceSequence
                LastObservedTicks = [long]$script:observationState.LastObservedTicks
                LastAdmissionTicks = [long]$script:observationState.LastAdmissionTicks
                BatchBuffer = @()
                DurableBatchSequence = [int]$script:observationState.DurableBatchSequence
                DurableBatchHash = [string]$script:observationState.DurableBatchHash
                UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
            }
            $script:pendingBatchAdmission = $null
        }
        return New-CommandTimeoutResult `
            -CommandOrdinal ([int]$context.CommandOrdinal) `
            -CommandDeadlineIssuedTicks ([long]$context.IssuedTicks) `
            -CommandDeadlineTicks ([long]$context.DeadlineTicks) `
            -CommandDeadlineSha256 ([string]$context.DeadlineSha256) `
            -ScheduledMonotonicTicks ([long]$context.IssuedTicks) `
            -ObservedMonotonicTicks $finalAdjacentMonotonicTicks `
            -SampleCount ([int]$Permit.SampleCount) `
            -CompetingTerminalSignal ([string]$Permit.CompetingTerminalSignal) `
            -PrecedenceStage (([string]$Permit.Stage) + "_FINAL_ADJACENT_CONSUMPTION")
    }
    $Permit.CheckedMonotonicTicks = $finalAdjacentMonotonicTicks
    $Permit.Consumed = $true
    $script:activeDeadlineTransitionPermit = $null
    switch ($Transition) {
        "ADMIT_CONTINUOUS_BATCH" {
            $pending = $script:pendingBatchAdmission
            if ($null -eq $pending) { throw "A pending batch admission is absent." }
            $script:observationState = [pscustomobject]@{
                CadenceSequence = [int]$script:observationState.CadenceSequence
                LastObservedTicks = [long]$script:observationState.LastObservedTicks
                LastAdmissionTicks = [long]$script:observationState.LastAdmissionTicks
                BatchBuffer = @()
                DurableBatchSequence = [int]$pending.GlobalBatchSequence
                DurableBatchHash = [string]$pending.BatchSha256
                UncommittedTailDisposition = "NONE"
            }
            $script:continuousBatchCountsByCommand[[string]$pending.CommandKey] =
                [int]$pending.CommandBatchSequence
            $context.BatchChainSha256 = [string]$pending.BatchSha256
            $script:pendingBatchAdmission = $null
        }
        "ISSUE_NEXT_COMMAND_DEADLINE" {
            $issuedDeadline = Publish-CommandDeadlineForBinding `
                -CommandOrdinal ([int]$script:pendingNextCommandBinding.CommandOrdinal) `
                -CommandBinding $script:pendingNextCommandBinding `
                -PredecessorPermit $Permit
            if ($issuedDeadline.Outcome -ceq "TIMEOUT") { return $issuedDeadline }
            $context.State = "CLOSED_FOR_NEXT_DEADLINE"
            $script:activeCommandDeadlineContext = $issuedDeadline.Context
            $script:pendingNextCommandBinding = $null
            return [pscustomobject]@{ Outcome = "PERMIT_CONSUMED"; Transition = $Transition; Deadline = $issuedDeadline }
        }
        "ACCEPT_COMMAND_COMPLETION" { $context.State = "ACCEPTED" }
        "ACCEPT_SCENARIO_TERMINAL" { $context.State = "TERMINAL_ACCEPTED" }
        default { throw "A consumed permit resolved to no in-memory transition." }
    }
    return [pscustomobject]@{ Outcome = "PERMIT_CONSUMED"; Transition = $Transition }
}

function Write-ContinuousRevalidationBatch {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256,
        [switch]$Partial
    )

    $expectedSamplesPerBatch = if ($scenario -cin @(
        "batch_flush_deadline_crossing",
        "monitor_overrun"
    )) {
        $fullBatchFixtureSamplesPerBatch
    }
    elseif ($scenario -ceq "fast_schedule_capacity_boundary") {
        $capacityFixtureSamplesPerBatch
    }
    else {
        $capacitySamplesPerBatch
    }
    $samples = @($script:observationState.BatchBuffer)
    if ($samples.Count -eq 0) { return $null }
    if ($samples.Count -gt $expectedSamplesPerBatch -or (-not $Partial -and $samples.Count -ne $expectedSamplesPerBatch)) {
        throw "A continuous-revalidation batch has an invalid sample count."
    }
    $commandKey = $CommandOrdinal.ToString()
    $commandBatch = if ($script:continuousBatchCountsByCommand.ContainsKey($commandKey)) {
        [int]$script:continuousBatchCountsByCommand[$commandKey] + 1
    }
    else { 1 }
    $nextGlobalBatch = [int]$script:observationState.DurableBatchSequence + 1
    Assert-IrS1BatchCapacity `
        -CommandBatchCount $commandBatch `
        -GlobalBatchCount $nextGlobalBatch
    $priorHash = [string]$script:observationState.DurableBatchHash
    $batchPayload = [ordered]@{
        authorization_payload_sha256 = $payloadSha256
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        command_batch_sequence = $commandBatch
        command_deadline_monotonic_ticks = $CommandDeadlineTicks.ToString()
        command_deadline_sha256 = $CommandDeadlineSha256
        command_ordinal = $CommandOrdinal
        first_global_cadence_sequence = [int]$samples[0].cadence_sequence
        global_batch_sequence = $nextGlobalBatch
        last_global_cadence_sequence = [int]$samples[-1].cadence_sequence
        previous_batch_sequence = [int]$script:observationState.DurableBatchSequence
        previous_batch_sha256 = $priorHash
        sample_count = $samples.Count
        samples = @($samples)
    }
    $batchSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $batchPayload)
    $batchRecord = [ordered]@{
        admission_state = "PENDING_UNTIL_POST_WRITE_GATE"
        authorization_payload_sha256 = $payloadSha256
        batch_sha256 = $batchSha256
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        command_batch_sequence = $commandBatch
        command_deadline_monotonic_ticks = $CommandDeadlineTicks.ToString()
        command_deadline_sha256 = $CommandDeadlineSha256
        command_ordinal = $CommandOrdinal
        first_global_cadence_sequence = [int]$samples[0].cadence_sequence
        global_batch_sequence = $nextGlobalBatch
        last_global_cadence_sequence = [int]$samples[-1].cadence_sequence
        previous_batch_sequence = [int]$script:observationState.DurableBatchSequence
        previous_batch_sha256 = $priorHash
        sample_count = $samples.Count
        samples = @($samples)
        schema = "mrie.ir_s1_continuous_revalidation_batch.v2"
    }
    $batchBytes = ConvertTo-CanonicalBytes -Value $batchRecord
    if ($batchBytes.Length -gt 43018) {
        throw "A continuous-revalidation batch exceeds its proven byte capacity."
    }
    $batchSuffix = $nextGlobalBatch.ToString("0000")
    Write-CreateOnceJson `
        -Path (Join-Path $stateRoot "continuous-revalidation-batch-$batchSuffix.json") `
        -Value $batchRecord
    if ($scenario -ceq "batch_flush_deadline_crossing") {
        Wait-UntilIrS1MonotonicTicks -TargetTicks $CommandDeadlineTicks
    }
    $script:pendingBatchAdmission = [pscustomobject]@{
        BatchSha256 = $batchSha256
        CommandBatchSequence = $commandBatch
        CommandKey = $commandKey
        GlobalBatchSequence = $nextGlobalBatch
    }
    $postWrite = Resolve-ActiveCommandDeadline `
        -Stage "AFTER_CONTINUOUS_BATCH_WRITE" `
        -CompetingTerminalSignal "NONE" `
        -SampleCount ([int]$samples[-1].command_sample_count)
    if ($postWrite.Outcome -ceq "TIMEOUT") {
        $script:observationState = [pscustomobject]@{
            CadenceSequence = [int]$script:observationState.CadenceSequence
            LastObservedTicks = [long]$script:observationState.LastObservedTicks
            LastAdmissionTicks = [long]$script:observationState.LastAdmissionTicks
            BatchBuffer = @()
            DurableBatchSequence = [int]$script:observationState.DurableBatchSequence
            DurableBatchHash = [string]$script:observationState.DurableBatchHash
            UncommittedTailDisposition = "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
        }
        $script:pendingBatchAdmission = $null
        return $postWrite
    }
    $batchPermitConsumption = Use-DeadlineTransitionPermit `
        -Permit $postWrite.Permit -Transition "ADMIT_CONTINUOUS_BATCH"
    if ($batchPermitConsumption.Outcome -ceq "TIMEOUT") { return $batchPermitConsumption }
    return [pscustomobject]@{ Outcome = "BATCH_ADMITTED"; BatchSha256 = $batchSha256 }
}

function Write-ContinuousRevalidationSample {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$ScheduledMonotonicTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineIssuedTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256,
        [Parameter(Mandatory = $true)][int]$CommandSampleCount
    )

    $entryTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($entryTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $entryTicks `
            -SampleCount $CommandSampleCount `
            -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "SAMPLE_ENTRY"
    }
    Assert-RetainedPathIdentities
    $afterIdentityTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($afterIdentityTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $afterIdentityTicks `
            -SampleCount $CommandSampleCount `
            -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "SAMPLE_AFTER_IDENTITY_VALIDATION"
    }
    $intervalDeadlineTicks = Add-CheckedMonotonicTicks `
        -StartTicks $ScheduledMonotonicTicks `
        -DurationTicks $continuousCadenceTicks
    $beforeReadTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($beforeReadTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $beforeReadTicks `
            -SampleCount $CommandSampleCount `
            -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "SAMPLE_BEFORE_POLICY_READ"
    }
    if ($beforeReadTicks -ge $intervalDeadlineTicks) {
        return (Write-MonitorOverrunEvidence `
            -CommandOrdinal $CommandOrdinal `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $beforeReadTicks `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -SampleCount $CommandSampleCount `
            -ObservedTerminalSignal "NONE")
    }
    $observedBackend = Read-StrictJson `
        -Path $fakeBackendPath `
        -Identity $script:fakeBackendIdentity
    $observedBackendSha256 = Get-FileSha256 `
        -Path $fakeBackendPath `
        -Identity $script:fakeBackendIdentity
    $observedFingerprints = Get-FakePolicyFingerprints -Backend $observedBackend
    $observedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($observedTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $observedTicks `
            -SampleCount $CommandSampleCount `
            -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "SAMPLE_AFTER_POLICY_VALIDATION"
    }
    if (
        $observedTicks -lt $ScheduledMonotonicTicks -or
        $observedTicks -ge $intervalDeadlineTicks
    ) {
        return (Write-MonitorOverrunEvidence `
            -CommandOrdinal $CommandOrdinal `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $observedTicks `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -SampleCount $CommandSampleCount `
            -ObservedTerminalSignal "NONE")
    }
    if (
        [long]$script:observationState.LastObservedTicks -ne 0 -and
        $observedTicks -le [long]$script:observationState.LastObservedTicks
    ) {
        throw "Continuous monitoring produced a non-increasing monotonic observation."
    }
    $mismatches = @()
    if ($observedFingerprints.RulesSha256 -cne $expectedRulesSha256) {
        $mismatches += "RULES"
    }
    if ($observedFingerprints.FiltersSha256 -cne $expectedFiltersSha256) {
        $mismatches += "FILTERS"
    }
    if ($observedFingerprints.ServicesSha256 -cne $expectedServicesSha256) {
        $mismatches += "SERVICES"
    }
    if ($observedFingerprints.ProfilesSha256 -cne $expectedProfilesSha256) {
        $mismatches += "PROFILES"
    }
    if (
        $mismatches.Count -eq 0 -and
        (
            $observedBackendSha256 -cne $expectedBackendSha256 -or
            $observedFingerprints.RuleFilterSha256 -cne $expectedRuleFilterFingerprintSha256 -or
            $observedFingerprints.ServiceProfileSha256 -cne $expectedServiceProfileFingerprintSha256
        )
    ) {
        $mismatches += "BACKEND"
    }
    $state = if ($mismatches.Count -eq 0) { "MATCH" } else { "DRIFT" }
    $component = if ($mismatches.Count -eq 0) {
        "NONE"
    }
    elseif ($mismatches.Count -eq 1) {
        [string]$mismatches[0]
    }
    else {
        "MULTIPLE"
    }
    $classificationKey = "ACTUAL_MONOTONIC_REVALIDATION|$state"
    if (-not $continuousClassificationByEvidenceState.ContainsKey($classificationKey)) {
        throw "Continuous classification lacks an exact governed mapping."
    }
    $classification = [string]$continuousClassificationByEvidenceState[$classificationKey]
    $admissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($admissionTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $admissionTicks `
            -SampleCount $CommandSampleCount `
            -CompetingTerminalSignal "NONE" `
            -PrecedenceStage "SAMPLE_BEFORE_ADMISSION"
    }
    $nextCommandSampleCount = $CommandSampleCount + 1
    $priorObservationState = $script:observationState
    $nextGlobalCadenceSequence = [int]$priorObservationState.CadenceSequence + 1
    Assert-IrS1SampleCapacity `
        -CommandSampleCount $nextCommandSampleCount `
        -GlobalSampleCount $nextGlobalCadenceSequence
    $observation = [ordered]@{
        admitted_monotonic_ticks = $admissionTicks.ToString()
        cadence_milliseconds = $continuousCadenceMilliseconds
        cadence_sequence = $nextGlobalCadenceSequence
        cadence_ticks = $continuousCadenceTicks.ToString()
        classification = $classification
        command_ordinal = $CommandOrdinal
        command_sample_count = $nextCommandSampleCount
        drift_component = $component
        evidence_basis = "ACTUAL_MONOTONIC_REVALIDATION"
        expected_backend_sha256 = $expectedBackendSha256
        expected_filters_sha256 = $expectedFiltersSha256
        expected_profiles_sha256 = $expectedProfilesSha256
        expected_rule_filter_fingerprint_sha256 = $expectedRuleFilterFingerprintSha256
        expected_rules_sha256 = $expectedRulesSha256
        expected_service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
        expected_services_sha256 = $expectedServicesSha256
        observed_backend_sha256 = $observedBackendSha256
        observed_filters_sha256 = [string]$observedFingerprints.FiltersSha256
        observed_monotonic_ticks = $observedTicks.ToString()
        observed_profiles_sha256 = [string]$observedFingerprints.ProfilesSha256
        observed_rule_filter_fingerprint_sha256 = [string]$observedFingerprints.RuleFilterSha256
        observed_rules_sha256 = [string]$observedFingerprints.RulesSha256
        observed_service_profile_fingerprint_sha256 = [string]$observedFingerprints.ServiceProfileSha256
        observed_services_sha256 = [string]$observedFingerprints.ServicesSha256
        previous_observed_monotonic_ticks = if ([long]$priorObservationState.LastObservedTicks -eq 0) {
            "NONE"
        }
        else {
            ([long]$priorObservationState.LastObservedTicks).ToString()
        }
        scheduled_monotonic_ticks = $ScheduledMonotonicTicks.ToString()
        state = $state
    }
    if ((ConvertTo-CanonicalBytes -Value $observation).Length -gt 1900) {
        throw "A continuous-revalidation observation exceeds its proven byte capacity."
    }
    $successorObservationState = [pscustomobject]@{
        CadenceSequence = $nextGlobalCadenceSequence
        LastObservedTicks = $observedTicks
        LastAdmissionTicks = $admissionTicks
        BatchBuffer = @($priorObservationState.BatchBuffer) + @($observation)
        DurableBatchSequence = [int]$priorObservationState.DurableBatchSequence
        DurableBatchHash = [string]$priorObservationState.DurableBatchHash
        UncommittedTailDisposition = [string]$priorObservationState.UncommittedTailDisposition
    }
    # Publish the complete self-consistent observation successor before any fallible flush.
    $script:observationState = $successorObservationState
    $expectedSamplesPerBatch = if ($scenario -cin @(
        "batch_flush_deadline_crossing",
        "monitor_overrun"
    )) {
        $fullBatchFixtureSamplesPerBatch
    }
    elseif ($scenario -ceq "fast_schedule_capacity_boundary") {
        $capacityFixtureSamplesPerBatch
    }
    else {
        $capacitySamplesPerBatch
    }
    if ($script:observationState.BatchBuffer.Count -eq $expectedSamplesPerBatch) {
        $batchResult = Write-ContinuousRevalidationBatch `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256
        if ($null -ne $batchResult -and $batchResult.Outcome -ceq "TIMEOUT") {
            return $batchResult
        }
    }
    return [pscustomobject]@{
        CadenceSequence = [int]$script:observationState.CadenceSequence
        Component = $component
        ObservedMonotonicTicks = $observedTicks
        Outcome = "SAMPLE_ADMITTED"
        State = $state
    }
}

function Assert-IrS1SampleCapacity {
    param([Parameter(Mandatory = $true)][int]$CommandSampleCount,[Parameter(Mandatory = $true)][int]$GlobalSampleCount)
    if ($CommandSampleCount -gt $capacityMaximumSamplesPerCommand -or $GlobalSampleCount -gt $capacityMaximumSamplesTotal) {
        throw "The continuous-revalidation sample capacity was exceeded before state/path/handle/file construction."
    }
}

function Assert-IrS1BatchCapacity {
    param([Parameter(Mandatory = $true)][int]$CommandBatchCount,[Parameter(Mandatory = $true)][int]$GlobalBatchCount)
    if ($CommandBatchCount -gt $capacityMaximumBatchesPerCommand -or $GlobalBatchCount -gt $capacityMaximumBatchesTotal) {
        throw "The continuous-revalidation batch capacity was exceeded before state/path/handle/file construction."
    }
}

function Assert-IrS1RetainedIdentityCapacity {
    param([Parameter(Mandatory = $true)][int]$ProspectiveCount)
    if ($ProspectiveCount -gt $capacityRetainedIdentityCapPerProcess) {
        throw "The retained identity capacity was exceeded before state/path/handle/file construction."
    }
}

function Invoke-SyntheticCapacityBoundarySamples {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineIssuedTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256
    )

    for ($syntheticCommandSample = 1; $syntheticCommandSample -le $capacityMaximumSamplesPerCommand; $syntheticCommandSample++) {
        $syntheticTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($syntheticTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $CommandDeadlineIssuedTicks `
                -ObservedMonotonicTicks $syntheticTicks `
                -SampleCount ($syntheticCommandSample - 1) `
                -CompetingTerminalSignal "NONE" `
                -PrecedenceStage "SYNTHETIC_CAPACITY_BOUNDARY"
        }
        $prior = $script:observationState
        $globalSequence = [int]$prior.CadenceSequence + 1
        Assert-IrS1SampleCapacity `
            -CommandSampleCount $syntheticCommandSample `
            -GlobalSampleCount $globalSequence
        $syntheticObservation = [ordered]@{
            admitted_monotonic_ticks = $syntheticTicks.ToString()
            cadence_milliseconds = $continuousCadenceMilliseconds
            cadence_sequence = $globalSequence
            cadence_ticks = $continuousCadenceTicks.ToString()
            classification = [string]$continuousClassificationByEvidenceState[
                "SYNTHETIC_CAPACITY_BOUNDARY|MATCH"
            ]
            command_ordinal = $CommandOrdinal
            command_sample_count = $syntheticCommandSample
            drift_component = "NONE"
            evidence_basis = "SYNTHETIC_CAPACITY_BOUNDARY"
            expected_backend_sha256 = $expectedBackendSha256
            expected_filters_sha256 = $expectedFiltersSha256
            expected_profiles_sha256 = $expectedProfilesSha256
            expected_rule_filter_fingerprint_sha256 = $expectedRuleFilterFingerprintSha256
            expected_rules_sha256 = $expectedRulesSha256
            expected_service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
            expected_services_sha256 = $expectedServicesSha256
            observed_backend_sha256 = $expectedBackendSha256
            observed_filters_sha256 = $expectedFiltersSha256
            observed_monotonic_ticks = $syntheticTicks.ToString()
            observed_profiles_sha256 = $expectedProfilesSha256
            observed_rule_filter_fingerprint_sha256 = $expectedRuleFilterFingerprintSha256
            observed_rules_sha256 = $expectedRulesSha256
            observed_service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
            observed_services_sha256 = $expectedServicesSha256
            previous_observed_monotonic_ticks = if ([long]$prior.LastObservedTicks -eq 0) { "NONE" } else { ([long]$prior.LastObservedTicks).ToString() }
            scheduled_monotonic_ticks = $syntheticTicks.ToString()
            state = "MATCH"
        }
        if ((ConvertTo-CanonicalBytes -Value $syntheticObservation).Length -gt 1900) {
            throw "A synthetic capacity observation exceeds its canonical byte bound."
        }
        $script:observationState = [pscustomobject]@{
            CadenceSequence = $globalSequence
            LastObservedTicks = $syntheticTicks
            LastAdmissionTicks = $syntheticTicks
            BatchBuffer = @($prior.BatchBuffer) + @($syntheticObservation)
            DurableBatchSequence = [int]$prior.DurableBatchSequence
            DurableBatchHash = [string]$prior.DurableBatchHash
            UncommittedTailDisposition = [string]$prior.UncommittedTailDisposition
        }
        if ($script:observationState.BatchBuffer.Count -eq $capacityFixtureSamplesPerBatch) {
            $syntheticBatchResult = Write-ContinuousRevalidationBatch `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256
            if ($syntheticBatchResult.Outcome -ceq "TIMEOUT") { return $syntheticBatchResult }
        }
    }
    if ($script:observationState.BatchBuffer.Count -ne 1) {
        throw "The deterministic 20-sample fixture did not leave its exact one-sample tail."
    }
    $syntheticTailResult = Write-ContinuousRevalidationBatch `
        -CommandOrdinal $CommandOrdinal `
        -CommandDeadlineTicks $CommandDeadlineTicks `
        -CommandDeadlineSha256 $CommandDeadlineSha256 `
        -Partial
    if ($syntheticTailResult.Outcome -ceq "TIMEOUT") { return $syntheticTailResult }
    if ($script:observationState.BatchBuffer.Count -ne 0) {
        throw "The deterministic 20-sample fixture did not admit its one-sample tail."
    }
    $capacityReconciliation = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 410 `
        -Purpose "CAPACITY_FIXTURE_COMPLETION" `
        -BoundMilliseconds $jobReconciliationTimeoutMilliseconds
    if ($capacityReconciliation.active_processes_final -ne 0) {
        throw "The capacity fixture did not reconcile to zero."
    }
    $script:syntheticCapacityCommandsCompleted++
    if ($CommandOrdinal -eq $capacityMaximumCommands) {
        $sample41Rejected = $false
        try {
            Assert-IrS1SampleCapacity -CommandSampleCount 21 -GlobalSampleCount 41
        }
        catch { $sample41Rejected = $true }
        if (-not $sample41Rejected) {
            throw "A synthetic capacity cap-plus-one predicate was accepted."
        }
        $script:syntheticSample41Rejected = $true

        $batch5Rejected = $false
        try {
            Assert-IrS1BatchCapacity -CommandBatchCount 3 -GlobalBatchCount 5
        }
        catch { $batch5Rejected = $true }
        if (-not $batch5Rejected) {
            throw "A synthetic capacity cap-plus-one predicate was accepted."
        }
        $script:syntheticBatch5Rejected = $true

        $handle129Rejected = $false
        try { Assert-IrS1RetainedIdentityCapacity -ProspectiveCount 129 }
        catch { $handle129Rejected = $true }
        if (-not $handle129Rejected) {
            throw "A synthetic capacity cap-plus-one predicate was accepted."
        }
        $script:syntheticHandle129Rejected = $true
        if ([System.IO.File]::Exists((Join-Path $stateRoot "continuous-revalidation-batch-0005.json"))) {
            throw "The rejected fifth batch created evidence."
        }
    }
    return [pscustomobject]@{ Outcome = "CHILD_EXITED"; SampleCount = $capacityMaximumSamplesPerCommand }
}

function Invoke-ContinuousChildMonitoring {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][string]$StopPath,
        [Parameter(Mandatory = $true)][ValidateNotNullOrEmpty()][string]$CompletePath,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineIssuedTicks,
        [Parameter(Mandatory = $true)][long]$CommandDeadlineTicks,
        [Parameter(Mandatory = $true)][string]$CommandDeadlineSha256,
        [AllowNull()][string]$DeferredDriftComponent,
        [int]$ReturnAfterSamples = 0,
        [switch]$ForceOverrunAfterFullBatch,
        [switch]$ForceDeadlineCollisionAfterSecondSample
    )

    $expectedDurationTicks = ConvertTo-CheckedMonotonicTicks `
        -Milliseconds $commandDeadlineDurationMilliseconds
    if (
        $CommandDeadlineIssuedTicks -le 0 -or
        $CommandDeadlineTicks -ne (Add-CheckedMonotonicTicks `
            -StartTicks $CommandDeadlineIssuedTicks `
            -DurationTicks $expectedDurationTicks) -or
        $CommandDeadlineSha256 -cnotmatch "^[0-9A-F]{64}$" -or
        ($ForceOverrunAfterFullBatch -and $ForceDeadlineCollisionAfterSecondSample)
    ) {
        throw "Continuous monitoring received an invalid frozen command deadline."
    }
    $scheduledTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $commandSampleCount = 0
    $deferredInjectionWritten = $false
    $forceDeadlineCrossingDuringTerminalObservation = $false
    $forceCommandDeadlineCollision = $false
    while ($true) {
        $beforeTerminalObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeTerminalObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $beforeTerminalObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal "NOT_OBSERVED_DEADLINE_PRECEDENCE" `
                -PrecedenceStage "LOOP_ENTRY"
        }
        if ($forceCommandDeadlineCollision) {
            Wait-UntilIrS1MonotonicTicks -TargetTicks $CommandDeadlineTicks
            $forceCommandDeadlineCollision = $false
            $afterCollisionWakeTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($afterCollisionWakeTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $afterCollisionWakeTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "NOT_OBSERVED_DEADLINE_PRECEDENCE" `
                    -PrecedenceStage "FORCED_COLLISION_WAKE"
            }
            $beforeTerminalObservationTicks = $afterCollisionWakeTicks
        }
        $intervalDeadlineTicks = Add-CheckedMonotonicTicks `
            -StartTicks $scheduledTicks `
            -DurationTicks $continuousCadenceTicks
        if ($forceDeadlineCrossingDuringTerminalObservation) {
            while ([System.Diagnostics.Stopwatch]::GetTimestamp() -lt $intervalDeadlineTicks) {
                Start-Sleep -Milliseconds 1
            }
            $forceDeadlineCrossingDuringTerminalObservation = $false
            $afterForcedOverrunDelayTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($afterForcedOverrunDelayTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $afterForcedOverrunDelayTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "NOT_OBSERVED_DEADLINE_PRECEDENCE" `
                    -PrecedenceStage "FORCED_OVERRUN_WAKE"
            }
            return (Write-MonitorOverrunEvidence `
                -CommandOrdinal $CommandOrdinal `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterForcedOverrunDelayTicks `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -SampleCount $commandSampleCount `
                -ObservedTerminalSignal "NONE")
        }
        $beforeCoordinatorObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeCoordinatorObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $beforeCoordinatorObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal "NOT_OBSERVED_DEADLINE_PRECEDENCE" `
                -PrecedenceStage "BEFORE_COORDINATOR_OBSERVATION"
        }
        $coordinatorAlive = Test-ProcessIdentityAlive `
            -Process $script:coordinatorProcess `
            -StartTicks $script:coordinatorStartTicks
        $afterCoordinatorObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($afterCoordinatorObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterCoordinatorObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal $(if ($coordinatorAlive) { "NONE" } else { "COORDINATOR_LOST" }) `
                -PrecedenceStage "AFTER_COORDINATOR_OBSERVATION"
        }
        $beforeStopObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeStopObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $beforeStopObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal $(if ($coordinatorAlive) { "NONE" } else { "COORDINATOR_LOST" }) `
                -PrecedenceStage "BEFORE_STOP_OBSERVATION"
        }
        $stopRequested = [System.IO.File]::Exists($StopPath)
        $afterStopObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($afterStopObservationTicks -ge $CommandDeadlineTicks) {
            $deadlineSignal = if (-not $coordinatorAlive) {
                "COORDINATOR_LOST"
            }
            elseif ($stopRequested) {
                "STOP_REQUESTED"
            }
            else {
                "NONE"
            }
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterStopObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal $deadlineSignal `
                -PrecedenceStage "AFTER_STOP_OBSERVATION"
        }
        $beforeJobObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeJobObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $beforeJobObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal $(if (-not $coordinatorAlive) { "COORDINATOR_LOST" } elseif ($stopRequested) { "STOP_REQUESTED" } else { "NONE" }) `
                -PrecedenceStage "BEFORE_JOB_OBSERVATION"
        }
        $activeProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)
        $commandCompleteObserved = [System.IO.File]::Exists($CompletePath)
        $observedTerminalSignal = if (-not $coordinatorAlive) {
            "COORDINATOR_LOST"
        }
        elseif ($stopRequested) {
            "STOP_REQUESTED"
        }
        elseif ($commandCompleteObserved -or $activeProcesses -eq 0) {
            "CHILD_EXITED"
        }
        else {
            "NONE"
        }
        $afterTerminalObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($afterTerminalObservationTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterTerminalObservationTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal $observedTerminalSignal `
                -PrecedenceStage "AFTER_JOB_AND_COMPLETION_OBSERVATION"
        }
        if ($observedTerminalSignal -ceq "CHILD_EXITED") {
            $beforeExitOutcomeTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($beforeExitOutcomeTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $beforeExitOutcomeTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "CHILD_EXITED" `
                    -PrecedenceStage "BEFORE_CHILD_EXIT_OUTCOME"
            }
            return [pscustomobject]@{ Outcome = "CHILD_EXITED"; SampleCount = $commandSampleCount }
        }
        if ($afterTerminalObservationTicks -ge $intervalDeadlineTicks) {
            return (Write-MonitorOverrunEvidence `
                -CommandOrdinal $CommandOrdinal `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterTerminalObservationTicks `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -SampleCount $commandSampleCount `
                -ObservedTerminalSignal $observedTerminalSignal)
        }
        if (-not $coordinatorAlive) {
            if ([System.Diagnostics.Stopwatch]::GetTimestamp() -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks ([System.Diagnostics.Stopwatch]::GetTimestamp()) `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "COORDINATOR_LOST" `
                    -PrecedenceStage "BEFORE_COORDINATOR_LOSS_OUTCOME"
            }
            return [pscustomobject]@{ Outcome = "COORDINATOR_LOST"; SampleCount = $commandSampleCount }
        }
        if ($stopRequested) {
            Assert-ValidStopRequest -Path $StopPath
            $afterStopValidationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($afterStopValidationTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $afterStopValidationTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "STOP_REQUESTED" `
                    -PrecedenceStage "AFTER_STOP_VALIDATION"
            }
            if ($afterStopValidationTicks -ge $intervalDeadlineTicks) {
                return (Write-MonitorOverrunEvidence `
                    -CommandOrdinal $CommandOrdinal `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $afterStopValidationTicks `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -SampleCount $commandSampleCount `
                    -ObservedTerminalSignal "STOP_REQUESTED")
            }
            return [pscustomobject]@{ Outcome = "STOP_REQUESTED"; SampleCount = $commandSampleCount }
        }
        $now = $afterTerminalObservationTicks
        if ($now -ge $scheduledTicks) {
            $beforeSampleTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($beforeSampleTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $beforeSampleTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "NONE" `
                    -PrecedenceStage "BEFORE_SAMPLE"
            }
            $sample = Write-ContinuousRevalidationSample `
                -CommandOrdinal $CommandOrdinal `
                -ScheduledMonotonicTicks $scheduledTicks `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -CommandSampleCount $commandSampleCount
            if ($sample.Outcome -cin @("TIMEOUT", "MONITOR_OVERRUN")) {
                return $sample
            }
            $commandSampleCount++
            $afterSampleTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($afterSampleTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $afterSampleTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "NONE" `
                    -PrecedenceStage "AFTER_SAMPLE_ADMISSION"
            }
            if ($sample.State -ceq "DRIFT") {
                return [pscustomobject]@{
                    Component = [string]$sample.Component
                    Outcome = "DRIFT"
                    SampleCount = $commandSampleCount
                }
            }
            if (
                -not [string]::IsNullOrEmpty($DeferredDriftComponent) -and
                -not $deferredInjectionWritten -and
                $commandSampleCount -eq 2
            ) {
                Invoke-FakeDriftInjection `
                    -CommandOrdinal $CommandOrdinal `
                    -Component $DeferredDriftComponent `
                    -ClassificationMode "ORDINARY_MONITORING_DEFERRED" `
                    -ClassificationPerformed $false `
                    -TriggerAfterCadenceSequence ([int]$sample.CadenceSequence)
                $deferredInjectionWritten = $true
                $afterInjectionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($afterInjectionTicks -ge $CommandDeadlineTicks) {
                    return New-CommandTimeoutResult `
                        -CommandOrdinal $CommandOrdinal `
                        -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                        -CommandDeadlineTicks $CommandDeadlineTicks `
                        -CommandDeadlineSha256 $CommandDeadlineSha256 `
                        -ScheduledMonotonicTicks $scheduledTicks `
                        -ObservedMonotonicTicks $afterInjectionTicks `
                        -SampleCount $commandSampleCount `
                        -CompetingTerminalSignal "NONE" `
                        -PrecedenceStage "AFTER_DRIFT_INJECTION"
                }
            }
            if ($ReturnAfterSamples -gt 0 -and $commandSampleCount -ge $ReturnAfterSamples) {
                $beforeSampleTargetTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($beforeSampleTargetTicks -ge $CommandDeadlineTicks) {
                    return New-CommandTimeoutResult `
                        -CommandOrdinal $CommandOrdinal `
                        -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                        -CommandDeadlineTicks $CommandDeadlineTicks `
                        -CommandDeadlineSha256 $CommandDeadlineSha256 `
                        -ScheduledMonotonicTicks $scheduledTicks `
                        -ObservedMonotonicTicks $beforeSampleTargetTicks `
                        -SampleCount $commandSampleCount `
                        -CompetingTerminalSignal "NONE" `
                        -PrecedenceStage "BEFORE_SAMPLE_TARGET_OUTCOME"
                }
                return [pscustomobject]@{
                    Outcome = "SAMPLE_TARGET_REACHED"
                    SampleCount = $commandSampleCount
                }
            }
            $scheduledTicks = Add-CheckedMonotonicTicks `
                -StartTicks $scheduledTicks `
                -DurationTicks $continuousCadenceTicks
            if ($ForceOverrunAfterFullBatch -and $commandSampleCount -eq $fullBatchFixtureSamplesPerBatch) {
                $forceDeadlineCrossingDuringTerminalObservation = $true
            }
            if ($ForceDeadlineCollisionAfterSecondSample -and $commandSampleCount -eq 2) {
                $forceCommandDeadlineCollision = $true
            }
            $beforeContinueTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($beforeContinueTicks -ge $CommandDeadlineTicks) {
                return New-CommandTimeoutResult `
                    -CommandOrdinal $CommandOrdinal `
                    -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $CommandDeadlineTicks `
                    -CommandDeadlineSha256 $CommandDeadlineSha256 `
                    -ScheduledMonotonicTicks $scheduledTicks `
                    -ObservedMonotonicTicks $beforeContinueTicks `
                    -SampleCount $commandSampleCount `
                    -CompetingTerminalSignal "NONE" `
                    -PrecedenceStage "BEFORE_LOOP_CONTINUATION"
            }
            continue
        }
        $beforeSleepTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($beforeSleepTicks -ge $CommandDeadlineTicks) {
            return New-CommandTimeoutResult `
                -CommandOrdinal $CommandOrdinal `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $beforeSleepTicks `
                -SampleCount $commandSampleCount `
                -CompetingTerminalSignal "NONE" `
                -PrecedenceStage "BEFORE_SLEEP"
        }
        Start-Sleep -Milliseconds 5
    }
}

function Assert-ValidStopRequest {
    param([Parameter(Mandatory = $true)][string]$Path)

    $stop = Read-StrictJson -Path $Path
    Assert-ExactProperties -Value $stop -Expected @(
        "authorization_payload_sha256",
        "failure_diagnostic",
        "reason",
        "schema",
        "slot_token"
    ) -Label "stop request"
    Assert-ExactProperties -Value $stop.failure_diagnostic -Expected @(
        "exception_hresult",
        "exception_message_prefix",
        "exception_message_sha256",
        "exception_message_truncated",
        "exception_type",
        "schema",
        "stage"
    ) -Label "coordinator failure diagnostic"
    $diagnostic = $stop.failure_diagnostic
    if (
        $stop.schema -cne "mrie.ir_s1_stop_request.v2" -or
        $stop.authorization_payload_sha256 -cne $payloadSha256 -or
        $stop.reason -cne "COORDINATOR_FAIL_CLOSED" -or
        $stop.slot_token -cne [string]$request.stop_slot_token -or
        $diagnostic.schema -cne "mrie.ir_s1_coordinator_failure_diagnostic.v1" -or
        $diagnostic.stage -cnotin @(
            "PREFLIGHT",
            "BOOTSTRAP_RETAINED_TYPES",
            "PREPARE_BOUNDARY_BASE",
            "CREATE_STATE_ROOT",
            "WRITE_BOOTSTRAP_RECORDS",
            "RETAIN_SYNTHETIC_DESTINATION",
            "RETAIN_PROCESS_TEMP",
            "WRITE_SYNTHETIC_FIXTURE",
            "WRITE_AUTHORIZATION_RECORDS",
            "CREATE_COORDINATOR_JOB",
            "START_BROKER",
            "ORCHESTRATE_REHEARSAL",
            "VERIFY_TERMINAL",
            "PUBLISH_OUTPUT"
        ) -or
        (
            $diagnostic.exception_hresult -isnot [int] -and
            $diagnostic.exception_hresult -isnot [long]
        ) -or
        [long]$diagnostic.exception_hresult -lt [int]::MinValue -or
        [long]$diagnostic.exception_hresult -gt [int]::MaxValue -or
        $diagnostic.exception_type -isnot [string] -or
        $diagnostic.exception_type.Length -lt 1 -or
        $diagnostic.exception_type.Length -gt 256 -or
        $diagnostic.exception_type -cnotmatch '\A[A-Za-z_][A-Za-z0-9_.+`]*\z' -or
        $diagnostic.exception_message_prefix -isnot [string] -or
        $diagnostic.exception_message_prefix.Length -lt 1 -or
        $diagnostic.exception_message_prefix.Length -gt 1024 -or
        $diagnostic.exception_message_prefix -cmatch '[\p{Cc}]' -or
        $diagnostic.exception_message_sha256 -isnot [string] -or
        $diagnostic.exception_message_sha256 -cnotmatch '\A[0-9A-F]{64}\z' -or
        $diagnostic.exception_message_truncated -isnot [bool]
    ) {
        throw "The stop-request slot ownership contract is invalid."
    }
    Add-EvidenceProvenance -Path $Path -Writer "COORDINATOR"
    Assert-RetainedPathIdentities
}

function Invoke-MutateThenThrowFixture {
    param(
        [Parameter(Mandatory = $true)][object]$Backend,
        [Parameter(Mandatory = $true)][object]$IntendedOperation
    )

    Write-FakeRuleDisposition `
        -Backend $Backend `
        -IntendedOperation $IntendedOperation `
        -ThrowAfterMutationBeforeFinalSuccess
}

function Remove-FakeInstances {
    Assert-RetainedPathIdentities
    if ([MrieIrS1BrokerJob]::Active($jobHandle) -ne 0) {
        throw "Fake-instance cleanup is prohibited while a job process is active."
    }
    $intentPath = Join-Path $stateRoot "mutation-intent.json"
    $expectedIpv4Backend = New-FakeBackend -IncludeIpv6 $false
    $expectedFullBackend = New-FakeBackend -IncludeIpv6 $true
    $expectedOperations = @(
        (New-FakeMutationOperation `
            -Backend $expectedIpv4Backend `
            -AddressFamily "IPV4" `
            -LedgerSequence 2),
        (New-FakeMutationOperation `
            -Backend $expectedFullBackend `
            -AddressFamily "IPV6" `
            -LedgerSequence 4)
    )
    $ledgerSteps = @(
        [pscustomobject]@{
            AddressFamily = "IPV4"
            ExpectedBackend = $expectedIpv4Backend
            ExpectedOperation = $expectedOperations[0]
            FinalPath = Join-Path $stateRoot "rule-final-success-ipv4.json"
            PendingPath = Join-Path $stateRoot "rule-disposition-ipv4.json"
            PriorBackendSha256 = "ABSENT"
        },
        [pscustomobject]@{
            AddressFamily = "IPV6"
            ExpectedBackend = $expectedFullBackend
            ExpectedOperation = $expectedOperations[1]
            FinalPath = Join-Path $stateRoot "rule-final-success-ipv6.json"
            PendingPath = Join-Path $stateRoot "rule-disposition-ipv6.json"
            PriorBackendSha256 = [string]$expectedOperations[0].expected_after_backend_sha256
        }
    )
    $lastLedgerSequence = 0
    if ([System.IO.File]::Exists($intentPath)) {
        $intent = Read-StrictJson -Path $intentPath
        Assert-ExactProperties -Value $intent -Expected @(
            "actual_host_boundary_authority_state",
            "authorization_envelope_sha256",
            "authorization_id",
            "authorization_payload_sha256",
            "fake_backend",
            "intended_operations",
            "ledger_sequence",
            "schema",
            "simulated_disposition"
        ) -Label "fake mutation intent"
        if (
            $intent.schema -cne "mrie.ir_s1_fake_mutation_intent.v3" -or
            $intent.authorization_id -cne [string]$payload.authorization_id -or
            $intent.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $intent.authorization_payload_sha256 -cne $payloadSha256 -or
            $intent.actual_host_boundary_authority_state -cne "NOT_GRANTED" -or
            $intent.fake_backend -cne "PROJECT_LOCAL_FAKE" -or
            $intent.simulated_disposition -cne "INTENT_RECORDED" -or
            $intent.ledger_sequence -ne 1 -or
            @($intent.intended_operations).Count -ne 2 -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value @($intent.intended_operations))) -cne
                (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $expectedOperations))
        ) {
            throw "The fake mutation intent ledger is invalid."
        }
        $lastLedgerSequence = 1
    }

    $validatedPendingDispositions = @()
    $validatedFinalSuccesses = @()
    $validatedLedgerSequences = @()
    $unresolvedPendingDisposition = $false
    for ($index = 0; $index -lt $ledgerSteps.Count; $index++) {
        $step = $ledgerSteps[$index]
        if (-not [System.IO.File]::Exists([string]$step.PendingPath)) {
            for ($laterIndex = $index; $laterIndex -lt $ledgerSteps.Count; $laterIndex++) {
                if (
                    [System.IO.File]::Exists([string]$ledgerSteps[$laterIndex].PendingPath) -or
                    [System.IO.File]::Exists([string]$ledgerSteps[$laterIndex].FinalPath)
                ) {
                    throw "The fake mutation disposition ledger has a sequence gap."
                }
            }
            break
        }
        if ($lastLedgerSequence -eq 0) {
            throw "A fake mutation disposition exists without its intent ledger."
        }
        $expectedOperation = $step.ExpectedOperation
        $pending = Read-StrictJson -Path ([string]$step.PendingPath)
        Assert-ExactProperties -Value $pending -Expected @(
            "address_family",
            "authorization_envelope_sha256",
            "authorization_id",
            "authorization_payload_sha256",
            "disposition",
            "intended_operation",
            "ledger_sequence",
            "possible_mutation",
            "prior_backend_sha256",
            "schema"
        ) -Label "fake rule pending disposition"
        if (
            $pending.schema -cne "mrie.ir_s1_fake_rule_disposition.v3" -or
            $pending.authorization_id -cne [string]$payload.authorization_id -or
            $pending.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $pending.authorization_payload_sha256 -cne $payloadSha256 -or
            $pending.disposition -cne "PENDING_OR_UNKNOWN" -or
            $pending.address_family -cne [string]$step.AddressFamily -or
            $pending.possible_mutation -isnot [bool] -or
            -not [bool]$pending.possible_mutation -or
            $pending.prior_backend_sha256 -cne [string]$step.PriorBackendSha256 -or
            $pending.ledger_sequence -ne ($lastLedgerSequence + 1) -or
            $pending.ledger_sequence -ne [int]$expectedOperation.ledger_sequence -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $pending.intended_operation)) -cne
                (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $expectedOperation)) -or
            $pending.intended_operation.ledger_sequence -ne $pending.ledger_sequence
        ) {
            throw "The fake rule pending disposition ledger is invalid."
        }
        $validatedPendingDispositions += $pending
        $validatedLedgerSequences += [int]$pending.ledger_sequence
        $lastLedgerSequence = [int]$pending.ledger_sequence

        if (-not [System.IO.File]::Exists([string]$step.FinalPath)) {
            for ($laterIndex = $index + 1; $laterIndex -lt $ledgerSteps.Count; $laterIndex++) {
                if (
                    [System.IO.File]::Exists([string]$ledgerSteps[$laterIndex].PendingPath) -or
                    [System.IO.File]::Exists([string]$ledgerSteps[$laterIndex].FinalPath)
                ) {
                    throw "A later fake mutation transition exists after an unresolved disposition."
                }
            }
            $unresolvedPendingDisposition = $true
            break
        }

        $final = Read-StrictJson -Path ([string]$step.FinalPath)
        Assert-ExactProperties -Value $final -Expected @(
            "address_family",
            "authorization_envelope_sha256",
            "authorization_id",
            "authorization_payload_sha256",
            "disposition",
            "intended_operation",
            "ledger_sequence",
            "observed_backend_sha256",
            "observed_filters_sha256",
            "observed_profiles_sha256",
            "observed_rule_filter_fingerprint_sha256",
            "observed_rules_sha256",
            "observed_service_profile_fingerprint_sha256",
            "observed_services_sha256",
            "pending_disposition_sha256",
            "pending_ledger_sequence",
            "returned_rule_instance",
            "schema"
        ) -Label "fake rule final-success disposition"
        $expectedReturnedRule = @(
            $step.ExpectedBackend.rules |
                Where-Object { $_.address_family -ceq [string]$step.AddressFamily }
        )[0]
        $pendingBytes = Read-StrictBytes `
            -Path ([string]$step.PendingPath) `
            -Maximum $maxRecordBytes
        if (
            $final.schema -cne "mrie.ir_s1_fake_rule_final_success.v1" -or
            $final.authorization_id -cne [string]$payload.authorization_id -or
            $final.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $final.authorization_payload_sha256 -cne $payloadSha256 -or
            $final.disposition -cne "CREATED_EXACT_FAKE_RULE" -or
            $final.address_family -cne [string]$step.AddressFamily -or
            $final.ledger_sequence -ne ($lastLedgerSequence + 1) -or
            $final.pending_ledger_sequence -ne $lastLedgerSequence -or
            $final.pending_disposition_sha256 -cne (Get-Sha256Hex -Bytes $pendingBytes) -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $final.intended_operation)) -cne
                (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $expectedOperation)) -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $final.returned_rule_instance)) -cne
                (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $expectedReturnedRule)) -or
            $final.observed_backend_sha256 -cne
                [string]$expectedOperation.expected_after_backend_sha256 -or
            $final.observed_rules_sha256 -cne
                [string]$expectedOperation.expected_after_rules_sha256 -or
            $final.observed_filters_sha256 -cne
                [string]$expectedOperation.expected_after_filters_sha256 -or
            $final.observed_services_sha256 -cne
                [string]$expectedOperation.expected_after_services_sha256 -or
            $final.observed_profiles_sha256 -cne
                [string]$expectedOperation.expected_after_profiles_sha256 -or
            $final.observed_rule_filter_fingerprint_sha256 -cne
                [string]$expectedOperation.expected_after_rule_filter_fingerprint_sha256 -or
            $final.observed_service_profile_fingerprint_sha256 -cne
                [string]$expectedOperation.expected_after_service_profile_fingerprint_sha256
        ) {
            throw "The fake rule final-success disposition ledger is invalid."
        }
        $validatedFinalSuccesses += $final
        $validatedLedgerSequences += [int]$final.ledger_sequence
        $lastLedgerSequence = [int]$final.ledger_sequence
    }

    $script:fakeCleanupLedgerSequence = $lastLedgerSequence + 1
    $script:fakeReconciledDispositionSequences = @($validatedLedgerSequences)
    $script:fakeReconciledInstanceIds = @(
        $validatedPendingDispositions |
            ForEach-Object { [string]$_.intended_operation.rule.instance_id } |
            Sort-Object
    )
    if ($null -eq $script:fakeBackendIdentity) {
        if ([System.IO.File]::Exists($fakeBackendPath)) {
            throw "An unbound fake-policy backend exists."
        }
        if ($validatedPendingDispositions.Count -ne 0) {
            throw "Disposition-ledger instances are absent before governed cleanup."
        }
        $script:fakeCleanupDisposition = "NO_INSTANCES_CREATED"
        $script:fakeInstanceCountRemaining = 0
        $script:fakeReconciliationBasis = "NO_DISPOSITIONS"
        return
    }

    $script:fakeBackendIdentity.Revalidate()
    $backendBytes = Read-StrictBytes `
        -Path $fakeBackendPath `
        -Maximum $maxRecordBytes `
        -Identity $script:fakeBackendIdentity
    if (
        ($backendBytes.Length -ge 3 -and $backendBytes[0] -eq 239 -and $backendBytes[1] -eq 187 -and $backendBytes[2] -eq 191) -or
        $backendBytes[$backendBytes.Length - 1] -eq 10 -or
        $backendBytes[$backendBytes.Length - 1] -eq 13
    ) {
        throw "The fake-policy backend encoding is invalid."
    }
    $backend = Read-StrictJson `
        -Path $fakeBackendPath `
        -Identity $script:fakeBackendIdentity
    Assert-FakePolicyBackend -Backend $backend
    $observedIds = @(
        @($backend.rules) |
            ForEach-Object { [string]$_.instance_id } |
            Sort-Object
    )
    if ($observedIds.Count -eq 0 -or @($observedIds | Where-Object { $_ -cnotmatch "^fake-ipv[46]-[a-f0-9]{16}$" }).Count -ne 0) {
        throw "The fake-policy backend instance inventory is invalid."
    }
    $script:fakeInstanceCountRemaining = $observedIds.Count
    $backendFingerprints = Get-FakePolicyFingerprints -Backend $backend
    $backendSha256 = Get-Sha256Hex -Bytes $backendBytes
    $script:fakeReconciledBackendSha256 = $backendSha256
    $script:fakeReconciledRulesSha256 = [string]$backendFingerprints.RulesSha256
    $script:fakeReconciledFiltersSha256 = [string]$backendFingerprints.FiltersSha256
    $script:fakeReconciledServicesSha256 = [string]$backendFingerprints.ServicesSha256
    $script:fakeReconciledProfilesSha256 = [string]$backendFingerprints.ProfilesSha256
    $script:fakeReconciledRuleFilterFingerprintSha256 = [string]$backendFingerprints.RuleFilterSha256
    $script:fakeReconciledServiceProfileFingerprintSha256 = [string]$backendFingerprints.ServiceProfileSha256

    $lastFinalSuccess = if ($validatedFinalSuccesses.Count -gt 0) {
        $validatedFinalSuccesses[$validatedFinalSuccesses.Count - 1]
    }
    else {
        $null
    }
    $exactInventory = (
        -not $unresolvedPendingDisposition -and
        $validatedPendingDispositions.Count -gt 0 -and
        $validatedFinalSuccesses.Count -eq $validatedPendingDispositions.Count -and
        $null -eq (
            Compare-Object `
                -ReferenceObject @($script:fakeReconciledInstanceIds) `
                -DifferenceObject $observedIds
        )
    )
    $exactFingerprints = (
        -not $unresolvedPendingDisposition -and
        $null -ne $lastFinalSuccess -and
        $backendSha256 -ceq [string]$lastFinalSuccess.observed_backend_sha256 -and
        $backendFingerprints.RulesSha256 -ceq [string]$lastFinalSuccess.observed_rules_sha256 -and
        $backendFingerprints.FiltersSha256 -ceq [string]$lastFinalSuccess.observed_filters_sha256 -and
        $backendFingerprints.ServicesSha256 -ceq [string]$lastFinalSuccess.observed_services_sha256 -and
        $backendFingerprints.ProfilesSha256 -ceq [string]$lastFinalSuccess.observed_profiles_sha256 -and
        $backendFingerprints.RuleFilterSha256 -ceq
            [string]$lastFinalSuccess.observed_rule_filter_fingerprint_sha256 -and
        $backendFingerprints.ServiceProfileSha256 -ceq
            [string]$lastFinalSuccess.observed_service_profile_fingerprint_sha256
    )
    if ($exactInventory -and $exactFingerprints) {
        $removedCount = $observedIds.Count
        Release-RetainedPathIdentity -Identity $script:fakeBackendIdentity -Delete
        $script:fakeBackendIdentity = $null
        if ([System.IO.File]::Exists($fakeBackendPath)) {
            throw "The exact fake-policy instances were not removed."
        }
        $script:fakeCleanupDisposition = "EXACT_INSTANCES_REMOVED"
        $script:fakeInstanceCountRemaining = 0
        $script:fakeReconciliationBasis = "EXACT_DISPOSITION_CHAIN"
        $script:fakeReconciledInstanceIds = @($observedIds)
        return
    }

    $script:fakeCleanupDisposition = "CONSERVATIVE_RESIDUAL_RETAINED"
    $script:fakeReconciliationBasis = if ($unresolvedPendingDisposition) {
        "PENDING_OR_UNKNOWN_DISPOSITION"
    }
    else {
        "DISPOSITION_CHAIN_MISMATCH"
    }
}

function Invoke-TerminateFirstBoundedJobReconciliation {
    param(
        [Parameter(Mandatory = $true)][uint32]$ExitCode,
        [Parameter(Mandatory = $true)]
        [ValidateSet("COMMAND_DEADLINE_EXPIRY", "MONITOR_OVERRUN", "CAPACITY_FIXTURE_COMPLETION", "OPERATIONAL_CONTAINMENT")]
        [string]$Purpose,
        [Parameter(Mandatory = $true)][int]$BoundMilliseconds
    )

    $expectedBoundMilliseconds = if ($Purpose -ceq "MONITOR_OVERRUN") {
        $monitorOverrunReconciliationTimeoutMilliseconds
    }
    else {
        $jobReconciliationTimeoutMilliseconds
    }
    if ($BoundMilliseconds -ne $expectedBoundMilliseconds) {
        throw "The terminate-first reconciliation bound is inconsistent with its purpose."
    }
    $startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $boundTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $BoundMilliseconds
    $absoluteDeadlineTicks = Add-CheckedMonotonicTicks -StartTicks $startedTicks -DurationTicks $boundTicks
    [MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)
    $afterTerminationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $script:jobTerminated = $true
    if ($afterTerminationTicks -ge $absoluteDeadlineTicks) {
        $script:failureDetail = "JOB_RECONCILIATION_NONCONVERGENCE"
        throw "The terminate-first Job Object operation exhausted its exact $($BoundMilliseconds)ms reconciliation bound."
    }
    $injectNonconvergence = (
        $scenario -ceq "job_reconciliation_nonconvergence" -and
        -not $script:jobNonconvergenceInjectionConsumed
    )
    if ($injectNonconvergence) {
        $script:jobNonconvergenceInjectionConsumed = $true
    }
    $terminationSequence = 1
    $observationSequence = 1
    $observationAttemptCount = 0
    $observationFailureCount = 0
    $firstObservationActiveProcesses = $null
    $firstObservationFailureCode = "NONE"
    $firstObservationOutcome = "NONE"
    $firstObservationSequence = 2
    while ($true) {
        $nowTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($nowTicks -ge $absoluteDeadlineTicks) {
            $script:failureDetail = "JOB_RECONCILIATION_NONCONVERGENCE"
            throw "The terminate-first Job Object reconciliation did not converge within exactly $($BoundMilliseconds)ms."
        }
        $observationSequence++
        $observationAttemptCount++
        $observationSucceeded = $false
        $active = $null
        try {
            if ($injectNonconvergence) {
                $active = 1
            }
            elseif ($scenario -ceq "posttermination_observation_failure" -and $observationSequence -eq 2) {
                throw "INJECTED_POSTTERMINATION_OBSERVATION_FAILURE"
            }
            else {
                $active = [int][MrieIrS1BrokerJob]::Active($jobHandle)
            }
            $observationSucceeded = $true
            if ($observationSequence -eq $firstObservationSequence) {
                $firstObservationActiveProcesses = [int]$active
                $firstObservationOutcome = "OBSERVED"
            }
        }
        catch {
            $observationFailureCount++
            if ($observationSequence -eq $firstObservationSequence) {
                $firstObservationActiveProcesses = $null
                $firstObservationFailureCode = "ACTIVE_QUERY_FAILED"
                $firstObservationOutcome = "FAILED"
            }
        }
        if ($observationSucceeded -and $active -eq 0) {
            $completedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            $elapsedTicks = [long]($completedTicks - $startedTicks)
            if (
                $observationSequence -ne (1 + $observationAttemptCount) -or
                $elapsedTicks -lt 0 -or
                $elapsedTicks -ge $boundTicks -or
                $observationFailureCount -ge $observationAttemptCount
            ) { throw "The terminate-first reconciliation receipt invariants failed." }
            $receipt = [ordered]@{
                active_processes_final = 0
                bound_milliseconds = $BoundMilliseconds
                completed_monotonic_ticks = $completedTicks.ToString()
                elapsed_ticks = $elapsedTicks.ToString()
                exit_code = [int]$ExitCode
                first_posttermination_observation_active_processes = $firstObservationActiveProcesses
                first_posttermination_observation_failure_code = $firstObservationFailureCode
                first_posttermination_observation_outcome = $firstObservationOutcome
                first_posttermination_observation_sequence = $firstObservationSequence
                monotonic_frequency = [System.Diagnostics.Stopwatch]::Frequency.ToString()
                observation_attempt_count = $observationAttemptCount
                observation_failure_count = $observationFailureCount
                observation_sequence_final = $observationSequence
                purpose = $Purpose
                schema = "mrie.ir_s1_job_reconciliation_receipt.v1"
                started_monotonic_ticks = $startedTicks.ToString()
                termination_sequence = $terminationSequence
                zero_active_processes_observation_sequence = $observationSequence
            }
            Assert-ExactProperties -Value $receipt -Expected @(
                "active_processes_final", "bound_milliseconds", "completed_monotonic_ticks",
                "elapsed_ticks", "exit_code", "first_posttermination_observation_active_processes",
                "first_posttermination_observation_failure_code", "first_posttermination_observation_outcome",
                "first_posttermination_observation_sequence", "monotonic_frequency",
                "observation_attempt_count", "observation_failure_count", "observation_sequence_final",
                "purpose", "schema", "started_monotonic_ticks", "termination_sequence",
                "zero_active_processes_observation_sequence"
            ) -Label "job reconciliation receipt"
            $reconciliationFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
                $receipt.Keys | Sort-Object
            )
            if (
                (Get-Sha256Hex -Bytes $reconciliationFieldRegistryBytes) -cne
                    "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498"
            ) { throw "The job reconciliation field registry identity is invalid." }
            return $receipt
        }
        $remainingTicks = $absoluteDeadlineTicks - [System.Diagnostics.Stopwatch]::GetTimestamp()
        if ($remainingTicks -le 0) { continue }
        $remainingMilliseconds = [int][System.Math]::Ceiling(
            ([decimal]$remainingTicks * 1000) / [decimal][System.Diagnostics.Stopwatch]::Frequency
        )
        Start-Sleep -Milliseconds ([System.Math]::Max(1, [System.Math]::Min(20, $remainingMilliseconds)))
    }
}

function Stop-And-ReconcileJob {
    $script:lastJobReconciliationReceipt = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 197 `
        -Purpose "OPERATIONAL_CONTAINMENT" `
        -BoundMilliseconds $jobReconciliationTimeoutMilliseconds
}

function Invoke-CommandTimeoutContainment {
    param([Parameter(Mandatory = $true)][object]$TimeoutResult)

    if (
        $TimeoutResult.Outcome -cne "TIMEOUT" -or
        $TimeoutResult.ObservedMonotonicTicks -lt $TimeoutResult.CommandDeadlineTicks -or
        $TimeoutResult.PostDeadlineSampleAdmitted -ne $false -or
        $TimeoutResult.PostDeadlineTerminalOutcomeAdmitted -ne $false
    ) {
        throw "The command-timeout containment input is invalid."
    }
    $reconciliation = $TimeoutResult.ReconciliationReceipt
    $activeAfterReconciliation = [int]$reconciliation.active_processes_final
    if ($activeAfterReconciliation -ne 0) {
        throw "Command-timeout containment did not reconcile the Job Object."
    }
    $reconciliationReceiptSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value $reconciliation
    )
    $lastObserved = if ($TimeoutResult.LastAdmittedMonotonicTicks -eq 0) {
        "NONE"
    }
    else {
        $TimeoutResult.LastAdmittedMonotonicTicks.ToString()
    }
    $lastAdmission = if ($TimeoutResult.LastAdmissionMonotonicTicks -eq 0) {
        "NONE"
    }
    else {
        $TimeoutResult.LastAdmissionMonotonicTicks.ToString()
    }
    $sequenceProof = [ordered]@{
        command_ordinal = [int]$TimeoutResult.CommandOrdinal
        deadline_monotonic_ticks = $TimeoutResult.CommandDeadlineTicks.ToString()
        last_admitted_cadence_sequence = [int]$TimeoutResult.LastAdmittedCadenceSequence
        last_admitted_monotonic_ticks = $lastObserved
        last_admission_monotonic_ticks = $lastAdmission
        post_deadline_sample_admitted = $false
        post_deadline_terminal_outcome_admitted = $false
    }
    $sequenceProofSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $sequenceProof)
    $suffix = ([int]$TimeoutResult.CommandOrdinal).ToString("0000")
    $timeoutPath = Join-Path $stateRoot "command-timeout-observed-$suffix.json"
    $timeoutRecord = [ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds
        command_deadline_issued_monotonic_ticks = $TimeoutResult.CommandDeadlineIssuedTicks.ToString()
        command_deadline_policy = $commandDeadlinePolicy
        command_deadline_sha256 = [string]$TimeoutResult.CommandDeadlineSha256
        command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds
        command_ordinal = [int]$TimeoutResult.CommandOrdinal
        competing_terminal_signal = [string]$TimeoutResult.CompetingTerminalSignal
        deadline_monotonic_ticks = $TimeoutResult.CommandDeadlineTicks.ToString()
        job_stop_requested = $true
        job_reconciliation_receipt = $reconciliation
        job_reconciliation_receipt_sha256 = $reconciliationReceiptSha256
        last_admitted_cadence_sequence = [int]$TimeoutResult.LastAdmittedCadenceSequence
        last_admitted_monotonic_ticks = $lastObserved
        last_admission_monotonic_ticks = $lastAdmission
        monotonic_frequency = [System.Diagnostics.Stopwatch]::Frequency.ToString()
        no_post_deadline_sequence_proof_sha256 = $sequenceProofSha256
        observed_monotonic_ticks = $TimeoutResult.ObservedMonotonicTicks.ToString()
        post_deadline_sample_admitted = $false
        post_deadline_terminal_outcome_admitted = $false
        precedence_stage = [string]$TimeoutResult.PrecedenceStage
        reason = "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED"
        scenario = $scenario
        scheduled_monotonic_ticks = $TimeoutResult.ScheduledMonotonicTicks.ToString()
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        durable_batch_chain_sha256 = [string]$script:observationState.DurableBatchHash
        uncommitted_tail_count = [int]$script:observationState.BatchBuffer.Count
        uncommitted_tail_disposition = [string]$script:observationState.UncommittedTailDisposition
        schema = "mrie.ir_s1_command_timeout_observed.v5"
        timeout_expired = $true
    }
    $timeoutFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
        $timeoutRecord.Keys | Sort-Object
    )
    if (
        $timeoutRecord.Count -ne 32 -or
        (Get-Sha256Hex -Bytes $timeoutFieldRegistryBytes) -cne
            "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B"
    ) { throw "The command-timeout field registry identity is invalid." }
    $timeoutBytes = ConvertTo-CanonicalBytes -Value $timeoutRecord
    if ($timeoutBytes.Length -gt 8192) {
        throw "The command-timeout record exceeds its proven byte capacity."
    }
    Write-CreateOnceJson -Path $timeoutPath -Value $timeoutRecord
    $timeoutIdentity = Add-RetainedPathIdentity -Path $timeoutPath -Directory $false -PassThru
    $script:timeoutEvidenceSha256 = Get-FileSha256 -Path $timeoutPath -Identity $timeoutIdentity
    $script:timeoutDeadlineMonotonicTicks = $TimeoutResult.CommandDeadlineTicks.ToString()
    $script:timeoutLastAdmittedCadenceSequence = [int]$TimeoutResult.LastAdmittedCadenceSequence
    $script:timeoutObservedMonotonicTicks = $TimeoutResult.ObservedMonotonicTicks.ToString()
    $script:timeoutPostDeadlineSampleAdmitted = $false
    $script:timeoutPostDeadlineTerminalOutcomeAdmitted = $false
    $script:timeoutReason = "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED"
    $script:timeoutScheduledMonotonicTicks = $TimeoutResult.ScheduledMonotonicTicks.ToString()
    $script:timeoutDetected = $true
}

function Invoke-CommandTimeoutOutcome {
    param([Parameter(Mandatory = $true)][object]$TimeoutResult)

    if (
        $null -ne $script:activeCommandDeadlineContext -and
        $script:activeCommandDeadlineContext.State -in @(
            "MONITOR_OVERRUN_PUBLICATION_ARMED",
            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",
            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",
            "MONITOR_OVERRUN_COMMITTED",
            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"
        )
    ) {
        throw "A committed or armed monitor-overrun transition cannot enter timeout containment."
    }
    if (
        $null -ne $script:activeCommandDeadlineContext -and
        $script:activeCommandDeadlineContext.CommandOrdinal -eq
            [int]$TimeoutResult.CommandOrdinal
    ) {
        $script:activeCommandDeadlineContext.State = "TIMED_OUT"
    }
    Invoke-CommandTimeoutContainment -TimeoutResult $TimeoutResult
    $script:terminalCompetingOutcome = "TIMEOUT"
    $timeoutTerminalReason = switch ($scenario) {
        "command_timeout" { "COMMAND_TIMEOUT_CONTAINED" }
        "hung_ordinary_command" { "UNIVERSAL_COMMAND_TIMEOUT_CONTAINED" }
        "deadline_cadence_collision" { "DEADLINE_CADENCE_COLLISION_CONTAINED" }
        "completion_handoff_deadline_crossing" { "COMPLETION_HANDOFF_DEADLINE_CONTAINED" }
        "deadline_revalidation_crossing" { "DEADLINE_REVALIDATION_CROSSING_CONTAINED" }
        "delayed_permit_consumption" { "DELAYED_PERMIT_CONSUMPTION_CONTAINED" }
        "batch_flush_deadline_crossing" { "BATCH_FLUSH_DEADLINE_CROSSING_CONTAINED" }
        "next_deadline_transition_pause" { "NEXT_DEADLINE_TRANSITION_PAUSE_CONTAINED" }
        "posttermination_observation_failure" { "POSTTERMINATION_OBSERVATION_FAILURE_RECOVERED" }
        default { throw "An unexpected command reached its universal maximum deadline." }
    }
    return $timeoutTerminalReason
}

function Ensure-ProcessTempCleanup {
    param([Parameter(Mandatory = $true)][string]$Writer)

    if ([MrieIrS1BrokerJob]::Active($jobHandle) -ne 0) {
        throw "Process-temp cleanup is prohibited while a job process remains active."
    }
    $processTempPath = Join-Path $stateRoot "process-temp"
    $cleanupPath = Join-Path $stateRoot "process-temp-cleanup.json"
    $cleanupPublishedLocally = $false
    if ([System.IO.Directory]::Exists($processTempPath)) {
        Assert-NoReparseChain -Path $processTempPath -LeafIsFile $false | Out-Null
        $processTempIdentity = Add-RetainedPathIdentity `
            -Path $processTempPath `
            -Directory $true `
            -Deletable `
            -PassThru
        $processTempIdentity.Revalidate()
        if ([System.IO.Directory]::GetFileSystemEntries($processTempPath).Count -ne 0) {
            throw "The process-temp directory contains an unexpected residual."
        }
        Release-RetainedPathIdentity -Identity $processTempIdentity -Delete
    }
    if ([System.IO.Directory]::Exists($processTempPath)) {
        throw "The process-temp directory remains after cleanup."
    }
    if (-not [System.IO.File]::Exists($cleanupPath)) {
        Write-CreateOnceJson -Path $cleanupPath -Value ([ordered]@{
            active_processes_before_cleanup = 0
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            cleanup_writer = $Writer
            process_temp_remaining = $false
            schema = "mrie.ir_s1_process_temp_cleanup.v1"
        })
        $cleanupPublishedLocally = $true
    }
    if (
        -not $cleanupPublishedLocally -and
        (Test-ProcessIdentityAlive `
            -Process $script:coordinatorProcess `
            -StartTicks $script:coordinatorStartTicks)
    ) {
        $processTempCleanup = Read-StrictJson -Path $cleanupPath
    }
    else {
        $processTempCleanup = Read-StrictJson -Path $cleanupPath
    }
    Assert-ExactProperties -Value $processTempCleanup -Expected @(
        "active_processes_before_cleanup",
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "cleanup_writer",
        "process_temp_remaining",
        "schema"
    ) -Label "process-temp cleanup"
    if (
        $processTempCleanup.schema -cne "mrie.ir_s1_process_temp_cleanup.v1" -or
        $processTempCleanup.authorization_id -cne [string]$payload.authorization_id -or
        $processTempCleanup.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
        $processTempCleanup.authorization_payload_sha256 -cne $payloadSha256 -or
        $processTempCleanup.active_processes_before_cleanup -ne 0 -or
        $processTempCleanup.process_temp_remaining -ne $false -or
        $processTempCleanup.cleanup_writer -cnotin @(
            "COORDINATOR",
            "COORDINATOR_AFTER_FAILURE",
            "BROKER_AFTER_COORDINATOR_LOSS",
            "BROKER_VERIFIED_ABSENT"
        )
    ) {
        throw "The process-temp cleanup authorization binding is invalid."
    }
    $processCleanupWriter = if (
        [string]$processTempCleanup.cleanup_writer -clike "COORDINATOR*"
    ) {
        "COORDINATOR"
    }
    else {
        "BROKER"
    }
    Add-EvidenceProvenance -Path $cleanupPath -Writer $processCleanupWriter
}

function Remove-ExactSyntheticDestination {
    if ([MrieIrS1BrokerJob]::Active($jobHandle) -ne 0) {
        throw "Synthetic cleanup is prohibited while a job process remains active."
    }
    $syntheticPath = Join-Path $stateRoot "synthetic-destination"
    if (-not [System.IO.Directory]::Exists($syntheticPath)) {
        return
    }
    Assert-NoReparseChain -Path $syntheticPath -LeafIsFile $false | Out-Null
    $syntheticIdentity = Add-RetainedPathIdentity `
        -Path $syntheticPath `
        -Directory $true `
        -Deletable `
        -PassThru
    $fixturePath = Join-Path $syntheticPath "fixture.bin"
    $entries = @([System.IO.Directory]::GetFileSystemEntries($syntheticPath))
    if ($entries.Count -ne 1 -or $entries[0] -cne $fixturePath) {
        throw "The synthetic destination contains an unexpected residual."
    }
    Assert-NoReparseChain -Path $fixturePath -LeafIsFile $true | Out-Null
    $fixtureIdentity = Add-RetainedPathIdentity `
        -Path $fixturePath `
        -Directory $false `
        -Deletable `
        -PassThru
    $fixtureBytes = $fixtureIdentity.ReadAllBytes(4)
    if (
        $fixtureBytes.Length -ne 4 -or
        $fixtureBytes[0] -ne 70 -or
        $fixtureBytes[1] -ne 65 -or
        $fixtureBytes[2] -ne 75 -or
        $fixtureBytes[3] -ne 69
    ) {
        throw "The retained synthetic fixture identity is invalid."
    }
    $syntheticIdentity.Revalidate()
    Release-RetainedPathIdentity -Identity $fixtureIdentity -Delete
    Release-RetainedPathIdentity -Identity $syntheticIdentity -Delete
}

function Add-CoordinatorCommandEvidence {
    param([Parameter(Mandatory = $true)][int]$MaximumOrdinal)

    for ($ordinal = 1; $ordinal -le $MaximumOrdinal; $ordinal++) {
        $suffix = $ordinal.ToString("0000")
        $outputPath = Join-Path $stateRoot "command-output-$suffix.json"
        $completePath = Join-Path $stateRoot "command-complete-$suffix.json"
        $deadlinePath = Join-Path $stateRoot "command-deadline-$suffix.json"
        $deadline = $null
        $deadlineSha256 = $null
        $deadlineTicks = 0L
        if ([System.IO.File]::Exists($deadlinePath)) {
            $deadlineIdentity = Add-RetainedPathIdentity -Path $deadlinePath -Directory $false -PassThru
            $deadline = Read-StrictJson -Path $deadlinePath -Identity $deadlineIdentity
            $deadlineSha256 = Get-FileSha256 -Path $deadlinePath -Identity $deadlineIdentity
            if (-not [Int64]::TryParse([string]$deadline.deadline_monotonic_ticks, [ref]$deadlineTicks)) {
                throw "A coordinator command deadline has invalid ticks."
            }
        }
        $output = $null
        $outputSha256 = "NONE"
        if ([System.IO.File]::Exists($outputPath)) {
            $outputIdentity = Add-RetainedPathIdentity `
                -Path $outputPath `
                -Directory $false `
                -PassThru
            $output = Read-StrictJson -Path $outputPath -Identity $outputIdentity
            Assert-ExactProperties -Value $output -Expected @(
                "admitted_monotonic_ticks",
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "command_binding_sha256",
                "command_deadline_monotonic_ticks",
                "command_deadline_sha256",
                "command_descriptor_sha256",
                "command_ordinal",
                "deadline_expired",
                "exit_code",
                "schema",
                "stderr_byte_count",
                "stderr_sha256",
                "stdout_byte_count",
                "stdout_sha256"
            ) -Label "bounded command output"
            $outputAdmissionTicks = 0L
            if (
                $null -eq $deadline -or
                $output.schema -cne "mrie.ir_s1_bounded_command_output.v3" -or
                $output.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
                $output.authorization_id -cne [string]$payload.authorization_id -or
                $output.authorization_payload_sha256 -cne $payloadSha256 -or
                $output.command_binding_sha256 -cne $deadline.command_binding_sha256 -or
                $output.command_deadline_monotonic_ticks -cne $deadlineTicks.ToString() -or
                $output.command_deadline_sha256 -cne $deadlineSha256 -or
                $output.command_descriptor_sha256 -cne $deadline.command_descriptor_sha256 -or
                $output.command_ordinal -ne $ordinal -or
                $output.deadline_expired -ne $false -or
                -not [Int64]::TryParse([string]$output.admitted_monotonic_ticks, [ref]$outputAdmissionTicks) -or
                $outputAdmissionTicks -le 0 -or
                $outputAdmissionTicks -ge $deadlineTicks -or
                (
                    $output.exit_code -isnot [int] -and
                    $output.exit_code -isnot [long]
                ) -or
                $output.stderr_byte_count -isnot [int] -or
                $output.stderr_byte_count -lt 0 -or
                $output.stderr_sha256 -isnot [string] -or
                $output.stderr_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $output.stdout_byte_count -isnot [int] -or
                $output.stdout_byte_count -lt 0 -or
                $output.stdout_sha256 -isnot [string] -or
                $output.stdout_sha256 -cnotmatch "^[0-9A-F]{64}$"
            ) {
                throw "A coordinator command-output artifact is invalid."
            }
            $outputSha256 = Get-FileSha256 -Path $outputPath -Identity $outputIdentity
            Add-EvidenceProvenance -Path $outputPath -Writer "COORDINATOR"
        }
        if (
            $null -ne $script:activeCommandDeadlineContext -and
            $script:activeCommandDeadlineContext.CommandOrdinal -eq $ordinal -and
            $script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")
        ) {
            $priorOutputSha256 = [string](
                $script:activeCommandDeadlineContext.CommandOutputSha256
            )
            if (
                $outputSha256 -ceq "NONE" -and
                $priorOutputSha256 -cne "NONE"
            ) {
                throw "An absent coordinator command-output artifact has a retained hash binding."
            }
            if (
                $outputSha256 -cne "NONE" -and
                $priorOutputSha256 -cnotin @("NONE", $outputSha256)
            ) {
                throw "A coordinator command-output artifact conflicts with its retained hash binding."
            }
            $script:activeCommandDeadlineContext.CommandOutputSha256 = $outputSha256
        }
        $completeSha256 = "NONE"
        if ([System.IO.File]::Exists($completePath)) {
            $completeIdentity = Add-RetainedPathIdentity `
                -Path $completePath `
                -Directory $false `
                -PassThru
            $complete = Read-StrictJson -Path $completePath -Identity $completeIdentity
            Assert-ExactProperties -Value $complete -Expected @(
                "active_processes",
                "admitted_monotonic_ticks",
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "command_binding_sha256",
                "command_deadline_monotonic_ticks",
                "command_deadline_sha256",
                "command_descriptor_sha256",
                "command_ordinal",
                "deadline_expired",
                "exit_code",
                "schema",
                "stderr_byte_count",
                "stderr_sha256",
                "stdout_byte_count",
                "stdout_sha256"
            ) -Label "completed command"
            $completeAdmissionTicks = 0L
            if (
                $null -eq $output -or
                $null -eq $deadline -or
                $complete.schema -cne "mrie.ir_s1_command_complete.v3" -or
                $complete.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
                $complete.authorization_id -cne [string]$payload.authorization_id -or
                $complete.authorization_payload_sha256 -cne $payloadSha256 -or
                $complete.active_processes -ne 0 -or
                $complete.command_binding_sha256 -cne $deadline.command_binding_sha256 -or
                $complete.command_deadline_monotonic_ticks -cne $deadlineTicks.ToString() -or
                $complete.command_deadline_sha256 -cne $deadlineSha256 -or
                $complete.command_descriptor_sha256 -cne $deadline.command_descriptor_sha256 -or
                $complete.command_ordinal -ne $ordinal -or
                $complete.deadline_expired -ne $false -or
                -not [Int64]::TryParse([string]$complete.admitted_monotonic_ticks, [ref]$completeAdmissionTicks) -or
                $completeAdmissionTicks -le 0 -or
                $completeAdmissionTicks -ge $deadlineTicks -or
                $complete.exit_code -ne $output.exit_code -or
                $complete.stderr_byte_count -ne $output.stderr_byte_count -or
                $complete.stderr_sha256 -cne $output.stderr_sha256 -or
                $complete.stdout_byte_count -ne $output.stdout_byte_count -or
                $complete.stdout_sha256 -cne $output.stdout_sha256
            ) {
                throw "A coordinator command-complete artifact is invalid."
            }
            $completeSha256 = Get-FileSha256 -Path $completePath -Identity $completeIdentity
            Add-EvidenceProvenance -Path $completePath -Writer "COORDINATOR"
        }
        if (
            $null -ne $script:activeCommandDeadlineContext -and
            $script:activeCommandDeadlineContext.CommandOrdinal -eq $ordinal -and
            $script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")
        ) {
            $priorCompleteSha256 = [string](
                $script:activeCommandDeadlineContext.CommandCompleteSha256
            )
            if (
                $completeSha256 -ceq "NONE" -and
                $priorCompleteSha256 -cne "NONE"
            ) {
                throw "An absent coordinator command-complete artifact has a retained hash binding."
            }
            if (
                $completeSha256 -cne "NONE" -and
                (
                    $outputSha256 -ceq "NONE" -or
                    $script:activeCommandDeadlineContext.CommandOutputSha256 -cne
                        $outputSha256 -or
                    $priorCompleteSha256 -cnotin @("NONE", $completeSha256)
                )
            ) {
                throw "A coordinator command-complete artifact conflicts with its retained hash binding."
            }
            $script:activeCommandDeadlineContext.CommandCompleteSha256 = $completeSha256
        }
    }
}

function Write-EvidenceInventory {
    if ($script:publicationStage -cne "PRE_INVENTORY") {
        throw "Evidence inventory publication is out of order."
    }
    $closurePath = Join-Path $stateRoot "synthetic-cleanup.json"
    $closureIdentity = Add-RetainedPathIdentity -Path $closurePath -Directory $false -PassThru
    $closureRecord = Read-StrictJson -Path $closurePath -Identity $closureIdentity
    if (
        $closureRecord.schema -cne "mrie.ir_s1_synthetic_cleanup.v2" -or
        $closureRecord.coordinator_preinventory_writes_closed -ne $true
    ) { throw "Coordinator PRE_INVENTORY publication is not durably closed." }
    $unexpectedDirectories = @(
        [System.IO.Directory]::GetDirectories(
            $stateRoot,
            "*",
            [System.IO.SearchOption]::TopDirectoryOnly
        )
    )
    if ($unexpectedDirectories.Count -ne 0) {
        $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
        throw "An unexpected evidence directory remains before inventory admission."
    }
    $paths = @(
        [System.IO.Directory]::GetFiles(
            $stateRoot,
            "*",
            [System.IO.SearchOption]::TopDirectoryOnly
        ) | Sort-Object
    )
    $items = @()
    $schemaItems = @()
    $contractCounts = @{}
    foreach ($path in $paths) {
        $name = [System.IO.Path]::GetFileName($path)
        if ($items.Count -ge $capacityMaximumInventoryMembers) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "Evidence inventory item limit was exceeded."
        }
        $matchingContracts = @(
            foreach ($contract in @($recordContract.records)) {
                Assert-ExactProperties -Value $contract -Expected @(
                    "inventory_member",
                    "max_count",
                    "max_bytes",
                    "name_template",
                    "publication_stage",
                    "schema",
                    "transition",
                    "writer"
                ) -Label "record contract"
                $escapedTemplate = [System.Text.RegularExpressions.Regex]::Escape(
                    [string]$contract.name_template
                )
                $namePattern = "^" + $escapedTemplate.Replace(
                    "\{ordinal4}",
                    "[0-9]{4}"
                ).Replace(
                    "\{batch4}",
                    "[0-9]{4}"
                ) + "$"
                if ($name -cmatch $namePattern) {
                    $contract
                }
            }
        )
        if ($matchingContracts.Count -ne 1) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence artifact does not match exactly one frozen filename contract."
        }
        $matchedContract = $matchingContracts[0]
        $contractKey = [string]$matchedContract.name_template
        $contractCount = if ($contractCounts.ContainsKey($contractKey)) {
            [int]$contractCounts[$contractKey] + 1
        }
        else {
            1
        }
        if ($contractCount -gt [int]$matchedContract.max_count) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence artifact exceeds its frozen runtime multiplicity."
        }
        $contractCounts[$contractKey] = $contractCount
        if (
            $matchedContract.max_bytes -ne $maxRecordBytes -or
            $matchedContract.max_count -isnot [int] -or
            $matchedContract.max_count -le 0 -or
            $matchedContract.publication_stage -cne "PRE_INVENTORY" -or
            $matchedContract.inventory_member -ne $true -or
            $matchedContract.schema -isnot [string] -or
            [string]::IsNullOrWhiteSpace([string]$matchedContract.schema) -or
            $matchedContract.writer -cnotin @("BROKER", "COORDINATOR", "COORDINATOR_OR_BROKER") -or
            $matchedContract.transition -isnot [string] -or
            $matchedContract.transition -cnotmatch "^[A-Z0-9_]+$"
        ) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence artifact has an invalid frozen writer or transition contract."
        }
        if (-not $script:evidenceProvenance.ContainsKey($name)) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence artifact has no transition-time writer provenance."
        }
        $provenance = $script:evidenceProvenance[$name]
        if (
            $provenance.Transition -cne [string]$matchedContract.transition -or
            (
                $matchedContract.writer -cne [string]$provenance.Writer -and
                $matchedContract.writer -cne "COORDINATOR_OR_BROKER"
            )
        ) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence artifact violates its writer or transition provenance."
        }
        $canonicalEvidencePath = [System.IO.Path]::GetFullPath($path).TrimEnd("\")
        if (-not $script:pathIdentityRegistry.ContainsKey($canonicalEvidencePath)) {
            throw "An inventory member has no retained create/write/flush identity."
        }
        $evidenceEntry = $script:pathIdentityRegistry[$canonicalEvidencePath]
        if ([bool]$evidenceEntry.Directory) {
            throw "An inventory member is registered as a directory."
        }
        $evidenceIdentity = $evidenceEntry.Identity
        $evidenceIdentity.Revalidate()
        $script:retainedIdentityReuses++
        $bytes = $evidenceIdentity.ReadAllBytes(([int]$matchedContract.max_bytes))
        if (
            $bytes.Length -ge 3 -and
            $bytes[0] -eq 239 -and
            $bytes[1] -eq 187 -and
            $bytes[2] -eq 191
        ) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence record contains a prohibited UTF-8 BOM."
        }
        try {
            $record = Read-StrictJson -Path $path -Identity $evidenceIdentity
        }
        catch {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw
        }
        if (
            $record.schema -isnot [string] -or
            $record.schema -cne [string]$matchedContract.schema
        ) {
            $script:failureDetail = "UNEXPECTED_EVIDENCE_ARTIFACT"
            throw "An evidence record does not match its frozen schema contract."
        }
        $items += [ordered]@{
            byte_count = $bytes.Length
            inventory_member = [bool]$matchedContract.inventory_member
            max_count = [int]$matchedContract.max_count
            max_bytes = [int]$matchedContract.max_bytes
            name_template = [string]$matchedContract.name_template
            publication_stage = [string]$matchedContract.publication_stage
            relative_path = $name
            schema = [string]$record.schema
            sha256 = Get-Sha256Hex -Bytes $bytes
            transition = [string]$matchedContract.transition
            writer = [string]$matchedContract.writer
        }
        $schemaItems += [ordered]@{
            inventory_member = [bool]$matchedContract.inventory_member
            max_count = [int]$matchedContract.max_count
            max_bytes = [int]$matchedContract.max_bytes
            name_template = [string]$matchedContract.name_template
            publication_stage = [string]$matchedContract.publication_stage
            relative_path = $name
            schema = [string]$record.schema
            transition = [string]$matchedContract.transition
            writer = [string]$matchedContract.writer
        }
    }
    if ($items.Count -eq 0) {
        throw "The evidence inventory is empty."
    }

    $registryCountBeforeSeal = [int]$script:pathIdentityRegistry.Count
    $projectedRegistryPeak = $registryCountBeforeSeal + 2
    if ($projectedRegistryPeak -gt $capacityRetainedIdentityCapPerProcess) {
        throw "Inventory and terminal retained-handle reserves exceed capacity."
    }
    $inventoryPath = Join-Path $stateRoot "evidence-inventory.json"
    $inventoryRecord = [ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        item_count = $items.Count
        items = @($items)
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        hard_item_cap = $capacityMaximumInventoryMembers
        publication_stage = "INVENTORY_SEALED"
        projected_retained_identity_peak = $projectedRegistryPeak
        registry_count_before_seal = $registryCountBeforeSeal
        registry_count_after_seal = ($registryCountBeforeSeal + 1)
        retained_identity_reuse_count = [int]$script:retainedIdentityReuses
        schema = "mrie.ir_s1_evidence_inventory.v3"
    }
    $inventoryBytes = ConvertTo-CanonicalBytes -Value $inventoryRecord
    if ($inventoryBytes.Length -gt 34997) {
        throw "The encoded evidence inventory exceeds its proven byte capacity."
    }
    $schemaInventoryBytes = ConvertTo-CanonicalBytes -Value ([ordered]@{
        items = @($schemaItems)
        schema = "mrie.ir_s1_evidence_schema_inventory.v1"
    })
    $inventorySha256 = Get-Sha256Hex -Bytes $inventoryBytes
    $schemaInventorySha256 = Get-Sha256Hex -Bytes $schemaInventoryBytes
    $script:publicationStage = "INVENTORY_SEALING"
    Write-CreateOnceJson -Path $inventoryPath -Value $inventoryRecord
    $inventoryIdentity = Add-RetainedPathIdentity `
        -Path $inventoryPath `
        -Directory $false `
        -PassThru
    $sealedInventoryBytes = $inventoryIdentity.ReadAllBytes($maxRecordBytes)
    $sealedInventory = Read-StrictJson -Path $inventoryPath -Identity $inventoryIdentity
    Assert-ExactProperties -Value $sealedInventory -Expected @(
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "capacity_contract_sha256",
        "hard_item_cap",
        "item_count",
        "items",
        "projected_retained_identity_peak",
        "publication_stage",
        "registry_count_after_seal",
        "registry_count_before_seal",
        "retained_identity_reuse_count",
        "schema"
    ) -Label "sealed evidence inventory"
    if (
        $sealedInventory.schema -cne "mrie.ir_s1_evidence_inventory.v3" -or
        $sealedInventory.publication_stage -cne "INVENTORY_SEALED" -or
        $sealedInventory.item_count -ne $items.Count -or
        $sealedInventory.items.Count -ne $items.Count -or
        $sealedInventoryBytes.Length -ne $inventoryBytes.Length -or
        (Get-Sha256Hex -Bytes $sealedInventoryBytes) -cne $inventorySha256 -or
        (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $sealedInventory)) -cne $inventorySha256
    ) { throw "The durable evidence inventory failed strict readback." }
    foreach ($sealedItem in @($sealedInventory.items)) {
        Assert-ExactProperties -Value $sealedItem -Expected @(
            "byte_count",
            "inventory_member",
            "max_bytes",
            "max_count",
            "name_template",
            "publication_stage",
            "relative_path",
            "schema",
            "sha256",
            "transition",
            "writer"
        ) -Label "sealed evidence inventory item"
    }
    $afterSealPaths = @(
        [System.IO.Directory]::GetFiles(
            $stateRoot,
            "*",
            [System.IO.SearchOption]::TopDirectoryOnly
        ) | Sort-Object
    )
    $expectedAfterSealPaths = @($paths + @($inventoryPath) | Sort-Object)
    $sealedItemPaths = @($sealedInventory.items | ForEach-Object {
        Join-Path $stateRoot ([string]$_.relative_path)
    } | Sort-Object)
    if (
        (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $afterSealPaths)) -cne
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $expectedAfterSealPaths)) -or
        (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $paths)) -cne
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $sealedItemPaths))
    ) {
        throw "The evidence namespace changed across durable inventory publication."
    }
    $script:publicationStage = "INVENTORY_SEALED"
    if ($scenario -ceq "inventory_seal_failure") {
        throw "Synthetic broker-only failure after exact durable inventory seal verification."
    }
    return [pscustomobject]@{
        Count = $items.Count
        Sha256 = $inventorySha256
        SchemaSha256 = $schemaInventorySha256
    }
}

function Write-Terminal {
    param(
        [Parameter(Mandatory = $true)][string]$Reason,
        [Parameter(Mandatory = $true)][object]$Inventory
    )

    if ($script:publicationStage -cne "INVENTORY_SEALED") {
        throw "Terminal publication requires a sealed evidence inventory."
    }
    $syntheticPath = Join-Path $stateRoot "synthetic-destination"
    $projectedTerminalRegistryCurrent = [int]$script:pathIdentityRegistry.Count + 1
    $projectedTerminalRegistryPeak = [System.Math]::Max(
        [int]$script:retainedIdentityPeak,
        $projectedTerminalRegistryCurrent
    )
    $terminal = [ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        barrier_ready_observed = [bool]$script:barrierReady
        bootstrap_retained_identity_count = [int]$bootstrapRetentionCount
        bootstrap_retained_identity_digest_sha256 = [string]$bootstrapIdentityDigest
        broker_registry_current_count = $projectedTerminalRegistryCurrent
        broker_registry_new_acquisitions = ([int]$script:retainedIdentityNewAcquisitions + 1)
        broker_registry_peak = $projectedTerminalRegistryPeak
        broker_registry_releases = [int]$script:retainedIdentityReleases
        broker_registry_reuses = [int]$script:retainedIdentityReuses
        capacity_fixture_batch5_rejected = [bool]$script:syntheticBatch5Rejected
        capacity_fixture_command_count = [int]$script:syntheticCapacityCommandsCompleted
        capacity_fixture_handle129_rejected = [bool]$script:syntheticHandle129Rejected
        capacity_fixture_sample41_rejected = [bool]$script:syntheticSample41Rejected
        capacity_fixture_samples_per_command = $(if ($scenario -ceq "fast_schedule_capacity_boundary") { 20 } else { 0 })
        capacity_fixture_total_batches = $(if ($scenario -ceq "fast_schedule_capacity_boundary") { 4 } else { 0 })
        capacity_fixture_total_samples = $(if ($scenario -ceq "fast_schedule_capacity_boundary") { 40 } else { 0 })
        child_created_before_ready = [bool]$script:childCreatedBeforeReady
        cleanup_while_active_rejected = [bool]$script:cleanupWhileActiveRejected
        command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds
        command_deadline_policy = $commandDeadlinePolicy
        command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds
        command_timeout_detected = [bool]$script:timeoutDetected
        coordinator_loss_detected = [bool]$script:coordinatorLoss
        drift_detected = [bool]$script:driftDetected
        deadline_permit_binding_mismatch_rejected = [bool]$script:deadlinePermitBindingMismatchRejected
        elevation_performed = $false
        evidence_inventory_count = [int]$Inventory.Count
        evidence_inventory_sha256 = [string]$Inventory.Sha256
        evidence_schema_inventory_sha256 = [string]$Inventory.SchemaSha256
        expected_fault_observed = [bool]$expectedFault
        external_connectivity_probe_performed = $false
        fake_cleanup_disposition = [string]$script:fakeCleanupDisposition
        fake_instance_count_remaining = [int]$script:fakeInstanceCountRemaining
        fake_instances_remaining = [System.IO.File]::Exists($fakeBackendPath)
        firewall_access_performed = $false
        host_boundary_authority_consumed = $false
        host_boundary_authority_state = "NOT_GRANTED"
        host_mutation_performed = $false
        job_breakaway_allowed = $false
        job_kill_on_close = $true
        job_reconciliation_receipt_sha256 = $(if ($null -eq $script:lastJobReconciliationReceipt) { "NONE" } else { Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $script:lastJobReconciliationReceipt) })
        job_terminated = [bool]$script:jobTerminated
        mode = "REHEARSE_TOOL"
        monitor_overrun_detected = [bool]$script:monitorOverrunDetected
        mutate_then_throw_conservative = [bool]$script:mutateThenThrow
        mutation_intent_recorded = [bool]$script:mutationIntent
        network_contact_attempted = $false
        policy_backend = "PROJECT_LOCAL_FAKE"
        policy_shape_tamper_rejected = [bool]$script:policyShapeTamperRejected
        proof_class = "SYNTHETIC_ORCHESTRATION_ONLY"
        process_temp_remaining = [System.IO.Directory]::Exists((Join-Path $stateRoot "process-temp"))
        scenario = $scenario
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        final_continuous_batch_sha256 = [string]$script:observationState.DurableBatchHash
        publication_stage = "TERMINAL_WRITTEN"
        schema = "mrie.ir_s1_boundary_tool_rehearsal.v8"
        total_continuous_batches = [int]$script:observationState.DurableBatchSequence
        total_continuous_samples = [int]$script:observationState.CadenceSequence
        uncommitted_tail_count = [int]$script:observationState.BatchBuffer.Count
        uncommitted_tail_disposition = [string]$script:observationState.UncommittedTailDisposition
        source_authority_consumed = $false
        source_authority_state = "NOT_GRANTED"
        source_or_protected_path_accessed = $false
        stale_or_replayed_lease_rejected = [bool]$script:leaseRejected
        start_lease_validated = [bool]$script:leaseValidated
        status = "PASS_SYNTHETIC"
        suspended_assignment_verified = [bool]$script:assignmentVerified
        synthetic_destination_remaining = [System.IO.Directory]::Exists($syntheticPath)
        terminal_slot_token = [string]$request.terminal_slot_token
        terminal_reason = $Reason
        terminal_competing_outcome = [string]$script:terminalCompetingOutcome
        terminal_permit_consumed = [bool]$script:terminalPermitConsumed
        terminal_permit_disposition = [string]$script:terminalPermitDisposition
        terminal_permit_final_checked_monotonic_ticks = [string]$script:terminalPermitFinalCheckedMonotonicTicks
        terminal_permit_gate_sequence = [int]$script:terminalPermitGateSequence
        terminal_permit_transition_binding_sha256 = [string]$script:terminalPermitTransitionBindingSha256
        timeout_deadline_monotonic_ticks = [string]$script:timeoutDeadlineMonotonicTicks
        timeout_evidence_sha256 = [string]$script:timeoutEvidenceSha256
        timeout_last_admitted_cadence_sequence = [int]$script:timeoutLastAdmittedCadenceSequence
        timeout_observed_monotonic_ticks = [string]$script:timeoutObservedMonotonicTicks
        timeout_post_deadline_sample_admitted = [bool]$script:timeoutPostDeadlineSampleAdmitted
        timeout_post_deadline_terminal_outcome_admitted = [bool]$script:timeoutPostDeadlineTerminalOutcomeAdmitted
        timeout_reason = [string]$script:timeoutReason
        timeout_scheduled_monotonic_ticks = [string]$script:timeoutScheduledMonotonicTicks
        zero_active_processes_before_cleanup = ($null -ne $script:lastJobReconciliationReceipt -and $script:lastJobReconciliationReceipt.active_processes_final -eq 0)
    }
    $terminalFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
        $terminal.Keys | Sort-Object
    )
    if (
        $terminal.Count -ne 87 -or
        $terminalFieldRegistryBytes.Length -ne 2554 -or
        (Get-Sha256Hex -Bytes $terminalFieldRegistryBytes) -cne
            "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D"
    ) { throw "The terminal field registry identity is invalid." }
    $script:publicationStage = "TERMINAL_WRITING"
    Write-CreateOnceJson -Path (Join-Path $stateRoot "terminal.json") -Value $terminal
    $script:publicationStage = "TERMINAL_WRITTEN"
    $script:terminalWritten = $true
}

try {
    Assert-RetainedPathIdentities
    Write-CreateOnceJson -Path (Join-Path $stateRoot "broker-started.json") -Value ([ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        broker_pid = $PID
        coordinator_identity_verified = $true
        mode = "REHEARSE_TOOL"
        schema = "mrie.ir_s1_broker_started.v1"
    })

    if ($scenario -eq "parent_death_before_barrier") {
        $parentLossStopPath = Join-Path $stateRoot "stop-request.json"
        $observed = Wait-ForPathOrLoss `
            -Paths @($parentLossStopPath) `
            -TimeoutMilliseconds 20000
        if ($observed -cne "COORDINATOR_LOST") {
            throw "The before-barrier parent-death fixture did not lose its coordinator."
        }
        $coordinatorLoss = $true
        $terminalReason = "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"
    }
    elseif ([System.IO.File]::Exists((Join-Path $stateRoot "unexpected-state.json"))) {
        if ($scenario -cne "stale_state") {
            throw "Unexpected pre-existing state was observed."
        }
        $leaseRejected = $true
        $terminalReason = "STALE_STATE_REJECTED"
    }
    else {
        $plannedIpv4Backend = New-FakeBackend -IncludeIpv6 $false
        $plannedFullBackend = New-FakeBackend -IncludeIpv6 $true
        if ($scenario -eq "policy_shape_tamper") {
            $tamperCases = @(Invoke-FakePolicyTamperProof -Baseline $plannedFullBackend)
            Write-CreateOnceJson -Path (Join-Path $stateRoot "policy-tamper-observed.json") -Value ([ordered]@{
                all_cases_rejected = $true
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                case_count = $tamperCases.Count
                cases = @($tamperCases)
                schema = "mrie.ir_s1_fake_policy_tamper_proof.v1"
            })
            $policyShapeTamperRejected = $true
        }
        $plannedIpv4Operation = New-FakeMutationOperation `
            -Backend $plannedIpv4Backend `
            -AddressFamily "IPV4" `
            -LedgerSequence 2
        $plannedIpv6Operation = New-FakeMutationOperation `
            -Backend $plannedFullBackend `
            -AddressFamily "IPV6" `
            -LedgerSequence 4
        Write-CreateOnceJson -Path (Join-Path $stateRoot "mutation-intent.json") -Value ([ordered]@{
            actual_host_boundary_authority_state = "NOT_GRANTED"
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            fake_backend = "PROJECT_LOCAL_FAKE"
            intended_operations = @($plannedIpv4Operation, $plannedIpv6Operation)
            ledger_sequence = 1
            schema = "mrie.ir_s1_fake_mutation_intent.v3"
            simulated_disposition = "INTENT_RECORDED"
        })
        $mutationIntent = $true
        if ($scenario -eq "mutate_then_throw") {
            try {
                Invoke-MutateThenThrowFixture `
                    -Backend $plannedIpv4Backend `
                    -IntendedOperation $plannedIpv4Operation
                throw "The expected fake-mutation sentinel was not thrown."
            }
            catch [MrieIrS1ExpectedFakeMutationException] {
                if ($_.Exception.Message -cne "EXPECTED_FAKE_MUTATION_SENTINEL") {
                    throw
                }
                $mutateThenThrow = $true
                $terminalReason = "MUTATE_THEN_THROW_CONTAINED"
                Write-CreateOnceJson -Path (Join-Path $stateRoot "mutate-then-throw-observed.json") -Value ([ordered]@{
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = [string]$payload.authorization_id
                    authorization_payload_sha256 = $payloadSha256
                    exception_type = "MrieIrS1ExpectedFakeMutationException"
                    sentinel = "EXPECTED_FAKE_MUTATION_SENTINEL"
                    schema = "mrie.ir_s1_mutate_then_throw_observed.v1"
                })
            }
        }
        else {
            Write-FakeRuleDisposition `
                -Backend $plannedIpv4Backend `
                -IntendedOperation $plannedIpv4Operation
            Write-FakeRuleDisposition `
                -Backend $plannedFullBackend `
                -IntendedOperation $plannedIpv6Operation
            $expectedBackend = $plannedFullBackend
            $expectedFingerprints = Get-FakePolicyFingerprints -Backend $expectedBackend
            $observedBackend = Read-StrictJson `
                -Path $fakeBackendPath `
                -Identity $fakeBackendIdentity
            $observedFingerprints = Get-FakePolicyFingerprints -Backend $observedBackend
            $expectedBackendSha256 = Get-FileSha256 `
                -Path $fakeBackendPath `
                -Identity $fakeBackendIdentity
            $expectedRulesSha256 = [string]$expectedFingerprints.RulesSha256
            $expectedFiltersSha256 = [string]$expectedFingerprints.FiltersSha256
            $expectedServicesSha256 = [string]$expectedFingerprints.ServicesSha256
            $expectedProfilesSha256 = [string]$expectedFingerprints.ProfilesSha256
            $expectedRuleFilterFingerprintSha256 = [string]$expectedFingerprints.RuleFilterSha256
            $expectedServiceProfileFingerprintSha256 = [string]$expectedFingerprints.ServiceProfileSha256
            if (
                $observedFingerprints.RulesSha256 -cne $expectedRulesSha256 -or
                $observedFingerprints.FiltersSha256 -cne $expectedFiltersSha256 -or
                $observedFingerprints.ServicesSha256 -cne $expectedServicesSha256 -or
                $observedFingerprints.ProfilesSha256 -cne $expectedProfilesSha256 -or
                $observedFingerprints.RuleFilterSha256 -cne $expectedRuleFilterFingerprintSha256 -or
                $observedFingerprints.ServiceProfileSha256 -cne $expectedServiceProfileFingerprintSha256
            ) {
                throw "The retained fake-policy fingerprint baseline is invalid."
            }
            if ($scenario -eq "child_before_start") {
                Start-Sleep -Milliseconds 250
                if ([MrieIrS1BrokerJob]::Active($jobHandle) -ne 0) {
                    $childCreatedBeforeReady = $true
                    throw "A child existed before barrier readiness."
                }
            }
            Write-CreateOnceJson -Path (Join-Path $stateRoot "barrier-ready.json") -Value ([ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                external_connectivity_probe_performed = $false
                fake_backend_sha256 = $expectedBackendSha256
                job_active_processes = 0
                job_name = [string]$request.job_name
                lease_sequence = 0
                network_contact_attempted = $false
                policy_backend = "PROJECT_LOCAL_FAKE"
                revalidation_sequence = 0
                rule_filter_fingerprint_sha256 = $expectedRuleFilterFingerprintSha256
                schema = "mrie.ir_s1_fake_barrier_ready.v1"
                service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
            })
            $barrierReady = $true
            if ($scenario -eq "parent_death_after_barrier") {
                $parentLossStopPath = Join-Path $stateRoot "stop-request.json"
                $observed = Wait-ForPathOrLoss `
                    -Paths @($parentLossStopPath) `
                    -TimeoutMilliseconds 20000
                if ($observed -cne "COORDINATOR_LOST") {
                    throw "The after-barrier parent-death fixture did not lose its coordinator."
                }
                $coordinatorLoss = $true
                $terminalReason = "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"
            }
            if ($scenario -eq "mutable_backend_replacement") {
                $swapDirectory = Join-Path $stateRoot "mutable-backend-swap"
                [System.IO.Directory]::CreateDirectory($swapDirectory) | Out-Null
                Assert-NoReparseChain -Path $swapDirectory -LeafIsFile $false | Out-Null
                $swapDirectoryIdentity = Add-RetainedPathIdentity `
                    -Path $swapDirectory `
                    -Directory $true `
                    -Deletable `
                    -PassThru
                $replacementPath = $fakeBackendPath + ".replacement"
                $retainedOriginalPath = Join-Path $swapDirectory "retained-original.json"
                Write-CreateOnceJson -Path $replacementPath -Value $expectedBackend
                [System.IO.File]::Move($fakeBackendPath, $retainedOriginalPath)
                [System.IO.File]::Move($replacementPath, $fakeBackendPath)
                $identityMismatchObserved = $false
                try {
                    $fakeBackendIdentity.Revalidate()
                }
                catch {
                    $identityMismatchObserved = $true
                }
                if (-not $identityMismatchObserved) {
                    throw "The mutable-backend identity replacement was not detected."
                }
                Release-RetainedPathIdentity `
                    -Identity $fakeBackendIdentity `
                    -AbandonAfterProvenDrift
                $fakeBackendIdentity = $null
                $retainedOriginalIdentity = Add-RetainedPathIdentity `
                    -Path $retainedOriginalPath `
                    -Directory $false `
                    -Deletable `
                    -PassThru
                Release-RetainedPathIdentity -Identity $retainedOriginalIdentity -Delete
                Release-RetainedPathIdentity -Identity $swapDirectoryIdentity -Delete
                $replacementResidualIdentity = Add-RetainedPathIdentity `
                    -Path $fakeBackendPath `
                    -Directory $false `
                    -PassThru
                if (
                    (Get-FileSha256 `
                        -Path $fakeBackendPath `
                        -Identity $replacementResidualIdentity) -cne $expectedBackendSha256
                ) {
                    throw "The byte-identical mutable-backend replacement changed content."
                }
                throw "The retained fake-backend identity was replaced."
            }
        }
    }

    if ($barrierReady -and -not $coordinatorLoss) {
        $commandCount = if ($scenario -in @(
            "success",
            "replayed_lease",
            "duplicate_revalidation",
            "fast_schedule_capacity_boundary",
            "child_identity_replay",
            "next_deadline_transition_pause"
        )) {
            2
        }
        else {
            1
        }
        for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {
            $script:brokerStage = "ORCHESTRATE_REHEARSAL"
            $suffix = $ordinal.ToString("0000")
            Assert-RetainedPathIdentities
            $childReadyPath = Join-Path $stateRoot "child-ready-$suffix.json"
            $stopPath = Join-Path $stateRoot "stop-request.json"
            $readinessObserved = Wait-ForPathOrLoss `
                -Paths @($childReadyPath, $stopPath) `
                -TimeoutMilliseconds $firstCommandReadinessTimeoutMilliseconds
            if ($readinessObserved -ceq "COORDINATOR_LOST") {
                $coordinatorLoss = $true
                $terminalReason = "COORDINATOR_LOSS_CONTAINED"
                break
            }
            if ($readinessObserved -ceq "TIMEOUT") {
                throw "The independently bounded first-command readiness wait expired before any command deadline existed."
            }
            if ($readinessObserved -ceq $stopPath) {
                Assert-ValidStopRequest -Path $stopPath
                break
            }
            $commandBinding = Get-RetainedCommandBinding -CommandOrdinal $ordinal -ChildReadyPath $childReadyPath
            $script:pendingNextCommandBinding = $commandBinding
            $assignmentVerified = $true
            if ($ordinal -gt 1) {
                $nextDeadlinePermit = Resolve-ActiveCommandDeadline `
                    -Stage "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE" `
                    -CompetingTerminalSignal "NONE" `
                    -SampleCount 0
                if ($nextDeadlinePermit.Outcome -ceq "TIMEOUT") {
                    $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $nextDeadlinePermit
                    break
                }
                $nextDeadlineConsumption = Use-DeadlineTransitionPermit `
                    -Permit $nextDeadlinePermit.Permit `
                    -Transition "ISSUE_NEXT_COMMAND_DEADLINE"
                if ($nextDeadlineConsumption.Outcome -ceq "TIMEOUT") {
                    $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $nextDeadlineConsumption
                    break
                }
                $issuedDeadline = $nextDeadlineConsumption.Deadline
            }
            else {
                $issuedDeadline = Publish-CommandDeadlineForBinding -CommandOrdinal $ordinal -CommandBinding $commandBinding
                if ($issuedDeadline.Outcome -ceq "TIMEOUT") {
                    $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $issuedDeadline
                    break
                }
                $script:activeCommandDeadlineContext = $issuedDeadline.Context
            }
            $commandDeadlineIssuedTicks = [long]$issuedDeadline.CommandDeadlineIssuedTicks
            $commandDeadlineDurationTicks = [long]$issuedDeadline.CommandDeadlineDurationTicks
            $commandDeadlineTicks = [long]$issuedDeadline.CommandDeadlineTicks
            $commandDeadlinePath = [string]$issuedDeadline.CommandDeadlinePath
            $commandDeadlineIdentity = $issuedDeadline.CommandDeadlineIdentity
            $commandDeadlineSha256 = [string]$issuedDeadline.CommandDeadlineSha256
            $childReady = Read-StrictJson -Path $childReadyPath
            Assert-ExactProperties -Value $childReady -Expected @(
                "authorization_payload_sha256",
                "command_descriptor",
                "command_descriptor_sha256",
                "command_ordinal",
                "job_membership_verified",
                "process_creation_filetime_utc",
                "process_id",
                "process_image_path",
                "schema",
                "sole_job_member_verified",
                "suspended",
                "suspended_state_verified"
            ) -Label "suspended child record"
            if (
                $childReady.schema -cne "mrie.ir_s1_suspended_child.v2" -or
                $childReady.authorization_payload_sha256 -cne $payloadSha256 -or
                $childReady.command_ordinal -ne $ordinal -or
                $childReady.job_membership_verified -ne $true -or
                $childReady.sole_job_member_verified -ne $true -or
                $childReady.suspended -ne $true -or
                $childReady.suspended_state_verified -ne $true -or
                [MrieIrS1BrokerJob]::Active($jobHandle) -ne 1
            ) {
                throw "The suspended-child membership record is invalid."
            }
            $commandBinding.ChildProcessIdentity.RevalidateActiveIdentity()

            $observedBackend = Read-StrictJson `
                -Path $fakeBackendPath `
                -Identity $fakeBackendIdentity
            $observedBackendSha256 = Get-FileSha256 `
                -Path $fakeBackendPath `
                -Identity $fakeBackendIdentity
            $observedFingerprints = Get-FakePolicyFingerprints -Backend $observedBackend
            if (
                $observedBackendSha256 -cne $expectedBackendSha256 -or
                $observedFingerprints.RuleFilterSha256 -cne $expectedRuleFilterFingerprintSha256 -or
                $observedFingerprints.ServiceProfileSha256 -cne $expectedServiceProfileFingerprintSha256
            ) {
                throw "The pre-start fake-policy revalidation did not match."
            }
            $revalidationSequence = $lastRevalidationSequence + 1
            if ($revalidationSequence -ne $ordinal -or $revalidationSequence -le $lastRevalidationSequence) {
                throw "The pre-start revalidation sequence is invalid."
            }
            $publishedRevalidationSequence = $revalidationSequence
            if ($scenario -eq "skipped_revalidation" -and $ordinal -eq 1) {
                $publishedRevalidationSequence = 2
            }
            elseif ($scenario -eq "duplicate_revalidation" -and $ordinal -eq 2) {
                $publishedRevalidationSequence = 1
            }
            $prestartRecord = [ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                expected_fake_backend_sha256 = $expectedBackendSha256
                expected_rule_filter_fingerprint_sha256 = $expectedRuleFilterFingerprintSha256
                expected_service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
                observed_fake_backend_sha256 = $observedBackendSha256
                observed_rule_filter_fingerprint_sha256 = [string]$observedFingerprints.RuleFilterSha256
                observed_service_profile_fingerprint_sha256 = [string]$observedFingerprints.ServiceProfileSha256
                revalidation_sequence = $publishedRevalidationSequence
                schema = "mrie.ir_s1_fake_prestart_revalidation.v1"
                state = "MATCH"
            }
            $prestartBytes = ConvertTo-CanonicalBytes -Value $prestartRecord
            $prestartSha256 = Get-Sha256Hex -Bytes $prestartBytes
            $beforePrestartPublicationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($beforePrestartPublicationTicks -ge $commandDeadlineTicks) {
                $prestartTimeout = New-CommandTimeoutResult `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                    -ObservedMonotonicTicks $beforePrestartPublicationTicks `
                    -SampleCount 0 `
                    -CompetingTerminalSignal "NONE" `
                    -PrecedenceStage "BEFORE_PRESTART_PUBLICATION"
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $prestartTimeout
                break
            }
            Write-CreateOnceJson `
                -Path (Join-Path $stateRoot "prestart-revalidation-$suffix.json") `
                -Value $prestartRecord
            $lastRevalidationSequence = $revalidationSequence

            $sequence = $ordinal
            $nonce = "lease-$($payloadSha256.Substring(0, 24).ToLowerInvariant())-$suffix"
            if ($scenario -eq "replayed_lease" -and $ordinal -eq 2) {
                $sequence = 1
                $nonce = $startNonce
            }
            if ($ordinal -eq 1) {
                $startNonce = $nonce
            }
            $issued = [System.Diagnostics.Stopwatch]::GetTimestamp()
            $monotonicFrequency = [System.Diagnostics.Stopwatch]::Frequency
            $leaseDurationTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds 5000
            $expiry = Add-CheckedMonotonicTicks `
                -StartTicks $issued `
                -DurationTicks $leaseDurationTicks
            if ($scenario -eq "stale_lease") {
                $expiry = 0
            }
            $leaseRuleFilterFingerprintSha256 = $expectedRuleFilterFingerprintSha256
            if ($scenario -eq "fingerprint_mismatch") {
                $leaseRuleFilterFingerprintSha256 = "0000000000000000000000000000000000000000000000000000000000000000"
            }
            $leasePath = Join-Path $stateRoot "start-lease-$suffix.json"
            $leaseRecord = [ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds
                command_deadline_monotonic_ticks = $commandDeadlineTicks.ToString()
                command_deadline_policy = $commandDeadlinePolicy
                command_deadline_sha256 = $commandDeadlineSha256
                command_binding_sha256 = [string]$commandBinding.CommandBindingSha256
                command_descriptor_sha256 = [string]$commandBinding.CommandDescriptorSha256
                command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds
                command_ordinal = $ordinal
                expires_monotonic_ticks = $expiry.ToString()
                expected_fake_backend_sha256 = $expectedBackendSha256
                issued_monotonic_ticks = $issued.ToString()
                job_name = [string]$request.job_name
                lease_nonce = $nonce
                monotonic_frequency = $monotonicFrequency.ToString()
                observed_fake_backend_sha256 = $observedBackendSha256
                prestart_revalidation_sha256 = $prestartSha256
                process_id = [int]$childReady.process_id
                process_creation_filetime_utc = [string]$commandBinding.ChildProcessCreationFileTimeUtc
                process_image_path = [string]$commandBinding.ChildProcessImagePath
                child_ready_sha256 = [string]$commandBinding.ChildReadySha256
                revalidation_sequence = $publishedRevalidationSequence
                rule_filter_fingerprint_sha256 = $leaseRuleFilterFingerprintSha256
                schema = "mrie.ir_s1_start_lease.v3"
                sequence = $sequence
                service_profile_fingerprint_sha256 = $expectedServiceProfileFingerprintSha256
            }
            $leaseBytes = ConvertTo-CanonicalBytes -Value $leaseRecord
            $leaseSha256 = Get-Sha256Hex -Bytes $leaseBytes
            $commandDeadlineIdentity.Revalidate()
            if ((Get-FileSha256 -Path $commandDeadlinePath -Identity $commandDeadlineIdentity) -cne $commandDeadlineSha256) {
                throw "The frozen command deadline changed before start-lease publication."
            }
            $beforeStartLeasePublicationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($beforeStartLeasePublicationTicks -ge $commandDeadlineTicks) {
                $startLeaseTimeout = New-CommandTimeoutResult `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                    -ObservedMonotonicTicks $beforeStartLeasePublicationTicks `
                    -SampleCount 0 `
                    -CompetingTerminalSignal "NONE" `
                    -PrecedenceStage "BEFORE_START_LEASE_PUBLICATION"
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $startLeaseTimeout
                break
            }
            Write-CreateOnceJson -Path $leasePath -Value $leaseRecord
            $script:activeCommandDeadlineContext.LeaseBindingState = "ISSUED_NOT_CONSUMED"
            $script:activeCommandDeadlineContext.LeaseSha256 = $leaseSha256

            $runningPath = Join-Path $stateRoot "child-running-$suffix.json"
            $rejectedPath = Join-Path $stateRoot "lease-rejected-$suffix.json"
            $commandWait = Wait-ForCommandPathOrLoss `
                -Paths @($runningPath, $rejectedPath, $stopPath) `
                -CommandDeadlineTicks $commandDeadlineTicks `
                -PrecedenceStage "START_LEASE_RESPONSE_WAIT"
            if ($commandWait.Outcome -ceq "DEADLINE") {
                $leaseResponseTimeout = New-CommandTimeoutResult `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                    -ObservedMonotonicTicks ([long]$commandWait.ObservedMonotonicTicks) `
                    -SampleCount 0 `
                    -CompetingTerminalSignal ([string]$commandWait.CompetingTerminalSignal) `
                    -PrecedenceStage ([string]$commandWait.PrecedenceStage)
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $leaseResponseTimeout
                break
            }
            if ($commandWait.Outcome -ceq "COORDINATOR_LOST") {
                $coordinatorLoss = $true
                $terminalReason = if ($scenario -eq "parent_death_after_lease") {
                    "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED"
                }
                else {
                    "COORDINATOR_LOSS_CONTAINED"
                }
                break
            }
            $observed = [string]$commandWait.Path
            if ($observed -ceq $rejectedPath) {
                $rejection = Read-StrictJson -Path $rejectedPath
                Assert-ExactProperties -Value $rejection -Expected @(
                    "command_ordinal",
                    "reason",
                    "schema"
                ) -Label "start-lease rejection"
                $expectedRejectionReason = switch ($scenario) {
                    "stale_lease" { "STALE" }
                    "replayed_lease" { "NONCE_REPLAYED" }
                    "fingerprint_mismatch" { "FINGERPRINT_MISMATCH" }
                    "skipped_revalidation" { "REVALIDATION_SEQUENCE_INVALID" }
                    "duplicate_revalidation" { "REVALIDATION_SEQUENCE_INVALID" }
                    "final_boundary_expiry" { "STALE_BEFORE_RESUME" }
                    default { "UNEXPECTED" }
                }
                if (
                    $rejection.schema -cne "mrie.ir_s1_start_lease_rejection.v1" -or
                    $rejection.command_ordinal -ne $ordinal -or
                    $rejection.reason -cne $expectedRejectionReason
                ) {
                    throw "The coordinator reported an invalid lease-rejection invariant."
                }
                Add-EvidenceProvenance -Path $rejectedPath -Writer "COORDINATOR"
                $script:activeCommandDeadlineContext.LeaseBindingState = "REJECTED"
                $leaseRejected = $true
                $jobTerminated = $true
                $terminalReason = switch ($scenario) {
                    "stale_lease" { "STALE_LEASE_REJECTED" }
                    "replayed_lease" { "REPLAYED_LEASE_REJECTED" }
                    "fingerprint_mismatch" { "FINGERPRINT_MISMATCH_REJECTED" }
                    "skipped_revalidation" { "SKIPPED_REVALIDATION_REJECTED" }
                    "duplicate_revalidation" { "DUPLICATE_REVALIDATION_REJECTED" }
                    "final_boundary_expiry" { "FINAL_BOUNDARY_EXPIRY_REJECTED" }
                }
                break
            }
            if ($observed -ceq $stopPath) {
                Assert-ValidStopRequest -Path $stopPath
                break
            }
            $consumedPath = Join-Path $stateRoot "lease-consumed-$suffix.json"
            $consumedIdentity = Add-RetainedPathIdentity `
                -Path $consumedPath `
                -Directory $false `
                -PassThru
            $consumed = Read-StrictJson -Path $consumedPath -Identity $consumedIdentity
            $consumedSha256 = Get-FileSha256 -Path $consumedPath -Identity $consumedIdentity
            Assert-ExactProperties -Value $consumed -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "command_binding_sha256",
                "command_descriptor_sha256",
                "command_ordinal",
                "lease_nonce",
                "lease_sha256",
                "revalidation_sequence",
                "schema",
                "sequence"
            ) -Label "consumed start lease"
            if (
                $consumed.schema -cne "mrie.ir_s1_start_lease_consumed.v2" -or
                $consumed.authorization_id -cne [string]$payload.authorization_id -or
                $consumed.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
                $consumed.authorization_payload_sha256 -cne $payloadSha256 -or
                $consumed.command_binding_sha256 -cne $commandBinding.CommandBindingSha256 -or
                $consumed.command_descriptor_sha256 -cne $commandBinding.CommandDescriptorSha256 -or
                $consumed.command_ordinal -ne $ordinal -or
                $consumed.lease_nonce -cne $nonce -or
                $consumed.lease_sha256 -cne $leaseSha256 -or
                $consumed.revalidation_sequence -ne $revalidationSequence -or
                $consumed.sequence -ne $sequence
            ) {
                throw "The coordinator did not consume the exact start lease."
            }
            Add-EvidenceProvenance -Path $consumedPath -Writer "COORDINATOR"
            $script:activeCommandDeadlineContext.LeaseBindingState = "CONSUMED"
            $script:activeCommandDeadlineContext.LeaseConsumedSha256 = $consumedSha256
            $running = Read-StrictJson -Path $runningPath
            Assert-ExactProperties -Value $running -Expected @(
                "command_binding_sha256",
                "command_descriptor_sha256",
                "command_ordinal",
                "process_creation_filetime_utc",
                "process_id",
                "process_image_path",
                "schema",
                "start_lease_consumed"
            ) -Label "running child"
            if (
                $running.schema -cne "mrie.ir_s1_child_running.v2" -or
                $running.command_binding_sha256 -cne $commandBinding.CommandBindingSha256 -or
                $running.command_descriptor_sha256 -cne $commandBinding.CommandDescriptorSha256 -or
                $running.command_ordinal -ne $ordinal -or
                $running.process_creation_filetime_utc -cne $commandBinding.ChildProcessCreationFileTimeUtc -or
                $running.process_id -ne $commandBinding.ChildProcessId -or
                $running.process_image_path -cne $commandBinding.ChildProcessImagePath -or
                $running.start_lease_consumed -ne $true
            ) {
                throw "The running-child record is not bound to the consumed lease."
            }
            Add-EvidenceProvenance -Path $runningPath -Writer "COORDINATOR"
            $commandDeadlineIdentity.Revalidate()
            if ((Get-FileSha256 -Path $commandDeadlinePath -Identity $commandDeadlineIdentity) -cne $commandDeadlineSha256) {
                throw "The frozen command deadline changed before continuous monitoring."
            }
            $leaseValidated = $true

            if ($scenario -in @("rule_drift", "filter_drift", "service_drift", "profile_drift")) {
                $beforeImmediateDriftTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($beforeImmediateDriftTicks -ge $commandDeadlineTicks) {
                    $immediateTimeout = New-CommandTimeoutResult `
                        -CommandOrdinal $ordinal `
                        -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                        -CommandDeadlineTicks $commandDeadlineTicks `
                        -CommandDeadlineSha256 $commandDeadlineSha256 `
                        -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                        -ObservedMonotonicTicks $beforeImmediateDriftTicks `
                        -SampleCount 0 `
                        -CompetingTerminalSignal "NONE" `
                        -PrecedenceStage "BEFORE_IMMEDIATE_DRIFT"
                    Invoke-CommandTimeoutContainment -TimeoutResult $immediateTimeout
                    throw "An unexpected command deadline expired before immediate drift containment."
                }
                $immediateDriftComponent = switch ($scenario) {
                    "rule_drift" { "RULES" }
                    "filter_drift" { "FILTERS" }
                    "service_drift" { "SERVICES" }
                    "profile_drift" { "PROFILES" }
                }
                Invoke-FakeDriftInjection `
                    -CommandOrdinal $ordinal `
                    -Component $immediateDriftComponent `
                    -ClassificationMode "INJECTION_IMMEDIATE" `
                    -ClassificationPerformed $true `
                    -TriggerAfterCadenceSequence 0
                $immediateObservedBackend = Read-StrictJson `
                    -Path $fakeBackendPath `
                    -Identity $fakeBackendIdentity
                $immediateFingerprints = Get-FakePolicyFingerprints -Backend $immediateObservedBackend
                $immediateMismatches = @()
                if ($immediateFingerprints.RulesSha256 -cne $expectedRulesSha256) {
                    $immediateMismatches += "RULES"
                }
                if ($immediateFingerprints.FiltersSha256 -cne $expectedFiltersSha256) {
                    $immediateMismatches += "FILTERS"
                }
                if ($immediateFingerprints.ServicesSha256 -cne $expectedServicesSha256) {
                    $immediateMismatches += "SERVICES"
                }
                if ($immediateFingerprints.ProfilesSha256 -cne $expectedProfilesSha256) {
                    $immediateMismatches += "PROFILES"
                }
                if (
                    $immediateMismatches.Count -ne 1 -or
                    $immediateMismatches[0] -cne $immediateDriftComponent
                ) {
                    throw "The immediate injection classification did not match its exact component."
                }
                $afterImmediateDriftTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($afterImmediateDriftTicks -ge $commandDeadlineTicks) {
                    $immediateTimeout = New-CommandTimeoutResult `
                        -CommandOrdinal $ordinal `
                        -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                        -CommandDeadlineTicks $commandDeadlineTicks `
                        -CommandDeadlineSha256 $commandDeadlineSha256 `
                        -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                        -ObservedMonotonicTicks $afterImmediateDriftTicks `
                        -SampleCount 0 `
                        -CompetingTerminalSignal "NONE" `
                        -PrecedenceStage "AFTER_IMMEDIATE_DRIFT_VALIDATION"
                    Invoke-CommandTimeoutContainment -TimeoutResult $immediateTimeout
                    throw "An unexpected command deadline expired during immediate drift containment."
                }
                $driftDetected = $true
                $terminalReason = ($scenario.ToUpperInvariant() + "_CONTAINED")
                break
            }
            $deferredDriftComponent = switch ($scenario) {
                "continuous_rule_drift" { "RULES" }
                "continuous_filter_drift" { "FILTERS" }
                "continuous_service_drift" { "SERVICES" }
                "continuous_profile_drift" { "PROFILES" }
                default { $null }
            }
            $returnAfterSamples = if ($scenario -eq "cleanup_while_active") { 2 } else { 0 }
            $script:brokerStage = "CONTINUOUS_CHILD_MONITORING"
            if ($scenario -ceq "fast_schedule_capacity_boundary") {
                $monitorResult = Invoke-SyntheticCapacityBoundarySamples `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256
            }
            else {
                $monitorResult = Invoke-ContinuousChildMonitoring `
                    -CommandOrdinal $ordinal `
                    -StopPath $stopPath `
                    -CompletePath (Join-Path $stateRoot "command-complete-$suffix.json") `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -DeferredDriftComponent $deferredDriftComponent `
                    -ReturnAfterSamples $returnAfterSamples `
                    -ForceOverrunAfterFullBatch:($scenario -eq "monitor_overrun") `
                    -ForceDeadlineCollisionAfterSecondSample:($scenario -eq "deadline_cadence_collision")
            }
            $script:brokerStage = "COMMAND_COMPLETION_HANDOFF"
            if ($monitorResult.Outcome -ceq "TIMEOUT") {
                if ($null -ne $script:pendingBatchAdmission) {
                    throw "A timeout retained a pending batch admission."
                }
                if ($script:observationState.BatchBuffer.Count -gt 0) {
                    $script:observationState.UncommittedTailDisposition = "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
                }
            }
            elseif ($script:observationState.BatchBuffer.Count -gt 0) {
                $partialBatchResult = Write-ContinuousRevalidationBatch `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -Partial
                if ($null -ne $partialBatchResult -and $partialBatchResult.Outcome -ceq "TIMEOUT") {
                    $monitorResult = $partialBatchResult
                }
            }
            $afterMonitorReturnTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if (
                $monitorResult.Outcome -cnotin @("TIMEOUT", "MONITOR_OVERRUN") -and
                $afterMonitorReturnTicks -ge $commandDeadlineTicks
            ) {
                $competingTerminalSignal = switch ([string]$monitorResult.Outcome) {
                    "COORDINATOR_LOST" { "COORDINATOR_LOST" }
                    "STOP_REQUESTED" { "STOP_REQUESTED" }
                    "CHILD_EXITED" { "CHILD_EXITED" }
                    default { "NONE" }
                }
                $monitorResult = New-CommandTimeoutResult `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                    -ObservedMonotonicTicks $afterMonitorReturnTicks `
                    -SampleCount ([int]$monitorResult.SampleCount) `
                    -CompetingTerminalSignal $competingTerminalSignal `
                    -PrecedenceStage "AFTER_MONITOR_RETURN"
            }
            if ($monitorResult.Outcome -ceq "MONITOR_OVERRUN") {
                if (
                    $scenario -cne "monitor_overrun" -or
                    -not $monitorOverrunDetected -or
                    $script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED" -or
                    $monitorResult.SampleCount -ne $fullBatchFixtureSamplesPerBatch -or
                    $script:observationState.CadenceSequence -ne $fullBatchFixtureSamplesPerBatch -or
                    $script:observationState.DurableBatchSequence -ne 1 -or
                    $script:observationState.BatchBuffer.Count -ne 0
                ) {
                    throw "A monitor overrun occurred outside its exact full-batch adversarial fixture."
                }
                $terminalReason = "MONITOR_OVERRUN_CONTAINED"
                break
            }
            if (
                $monitorResult.SampleCount -lt 2 -and
                $monitorResult.Outcome -cnotin @("COORDINATOR_LOST", "STOP_REQUESTED", "TIMEOUT")
            ) {
                throw "Continuous monitoring did not obtain the frozen minimum sample count."
            }
            if ($monitorResult.Outcome -ceq "COORDINATOR_LOST") {
                $coordinatorLoss = $true
                $terminalReason = "COORDINATOR_LOSS_CONTAINED"
                break
            }
            if ($monitorResult.Outcome -ceq "STOP_REQUESTED") {
                break
            }
            if ($monitorResult.Outcome -ceq "DRIFT") {
                $expectedComponent = $deferredDriftComponent
                if (
                    [string]::IsNullOrEmpty($expectedComponent) -or
                    $monitorResult.Component -cne $expectedComponent
                ) {
                    throw "Continuous monitoring classified the wrong drift component."
                }
                $driftDetected = $true
                $terminalReason = ($scenario.ToUpperInvariant() + "_CONTAINED")
                break
            }
            if ($monitorResult.Outcome -ceq "TIMEOUT") {
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $monitorResult
                break
            }
            if (
                $scenario -eq "cleanup_while_active" -and
                $monitorResult.Outcome -ceq "SAMPLE_TARGET_REACHED"
            ) {
                $cleanupActiveProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)
                if ($cleanupActiveProcesses -eq 0) {
                    throw "The cleanup-ordering child was not active."
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "cleanup-refused-active-job.json") -Value ([ordered]@{
                    active_processes = [int64]$cleanupActiveProcesses
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = [string]$payload.authorization_id
                    authorization_payload_sha256 = $payloadSha256
                    cleanup_entered = $false
                    reason = "ACTIVE_PROCESS_PRESENT"
                    schema = "mrie.ir_s1_cleanup_refusal.v1"
                })
                $cleanupWhileActiveRejected = $true
                $terminalReason = "ACTIVE_CLEANUP_REJECTED"
                break
            }
            if ($monitorResult.Outcome -cne "CHILD_EXITED") {
                throw "Continuous monitoring returned an invalid terminal outcome."
            }

            $completePath = Join-Path $stateRoot "command-complete-$suffix.json"
            $commandWait = Wait-ForCommandPathOrLoss `
                -Paths @($completePath, $stopPath) `
                -CommandDeadlineTicks $commandDeadlineTicks `
                -PrecedenceStage "COMMAND_COMPLETION_WAIT"
            if ($commandWait.Outcome -ceq "DEADLINE") {
                $completionTimeout = New-CommandTimeoutResult `
                    -CommandOrdinal $ordinal `
                    -CommandDeadlineIssuedTicks $commandDeadlineIssuedTicks `
                    -CommandDeadlineTicks $commandDeadlineTicks `
                    -CommandDeadlineSha256 $commandDeadlineSha256 `
                    -ScheduledMonotonicTicks $commandDeadlineIssuedTicks `
                    -ObservedMonotonicTicks ([long]$commandWait.ObservedMonotonicTicks) `
                    -SampleCount ([int]$monitorResult.SampleCount) `
                    -CompetingTerminalSignal "CHILD_EXITED" `
                    -PrecedenceStage ([string]$commandWait.PrecedenceStage)
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $completionTimeout
                break
            }
            if ($commandWait.Outcome -ceq "COORDINATOR_LOST") {
                $coordinatorLoss = $true
                $terminalReason = "COORDINATOR_LOSS_CONTAINED"
                break
            }
            $observed = [string]$commandWait.Path
            if ($observed -ceq $stopPath) {
                Assert-ValidStopRequest -Path $stopPath
                break
            }
            if ($scenario -eq "completion_handoff_deadline_crossing") {
                Wait-UntilIrS1MonotonicTicks `
                    -TargetTicks ([long]$script:activeCommandDeadlineContext.DeadlineTicks)
            }
            if (
                (Get-FileSha256 -Path $fakeBackendPath -Identity $fakeBackendIdentity) -cne
                    $expectedBackendSha256
            ) {
                throw "The fake-policy lease drifted unexpectedly."
            }
            Add-CoordinatorCommandEvidence -MaximumOrdinal $ordinal
            if (
                $script:activeCommandDeadlineContext.CommandOutputSha256 -cnotmatch
                    "^[0-9A-F]{64}$" -or
                $script:activeCommandDeadlineContext.CommandCompleteSha256 -cnotmatch
                    "^[0-9A-F]{64}$"
            ) {
                throw "Completed command evidence lacks independent retained hash bindings."
            }
            $completionHandoffPermit = Resolve-ActiveCommandDeadline `
                -Stage "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF" `
                -CompetingTerminalSignal "CHILD_EXITED" `
                -SampleCount ([int]$monitorResult.SampleCount)
            if ($completionHandoffPermit.Outcome -ceq "TIMEOUT") {
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $completionHandoffPermit
                break
            }
            if ($scenario -ceq "delayed_permit_consumption") {
                Wait-UntilIrS1MonotonicTicks `
                    -TargetTicks ([long]$completionHandoffPermit.Permit.DeadlineTicks)
            }
            if ($scenario -ceq "deadline_permit_binding_mismatch") {
                $completionHandoffPermit.Permit.DeadlineSha256 = ("F" * 64)
                try {
                    Use-DeadlineTransitionPermit `
                        -Permit $completionHandoffPermit.Permit `
                        -Transition "ACCEPT_COMMAND_COMPLETION" | Out-Null
                    throw "The deadline-permit binding mismatch was accepted."
                }
                catch {
                    if (-not $script:deadlinePermitBindingMismatchRejected) { throw }
                    $script:activeCommandDeadlineContext.State = "ACCEPTED"
                    $terminalReason = "DEADLINE_PERMIT_BINDING_MISMATCH_REJECTED"
                    break
                }
            }
            $completionConsumption = Use-DeadlineTransitionPermit `
                -Permit $completionHandoffPermit.Permit `
                -Transition "ACCEPT_COMMAND_COMPLETION"
            if ($completionConsumption.Outcome -ceq "TIMEOUT") {
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $completionConsumption
                break
            }
        }
    }

    switch ($scenario) {
        { $_ -in @("success", "unexpected_evidence_artifact", "fast_schedule_capacity_boundary", "inventory_seal_failure") } {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated) {
                throw "The successful lifecycle did not complete its required transitions."
            }
        }
        "mutate_then_throw" {
            if (-not $mutationIntent -or -not $mutateThenThrow -or $barrierReady) {
                throw "The mutate-then-throw lifecycle was not conservatively contained."
            }
        }
        { $_ -in @(
            "rule_drift",
            "filter_drift",
            "service_drift",
            "profile_drift",
            "continuous_rule_drift",
            "continuous_filter_drift",
            "continuous_service_drift",
            "continuous_profile_drift"
        ) } {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $driftDetected) {
                throw "The fake-policy drift lifecycle did not complete its required transitions."
            }
        }
        { $_ -in $timeoutScenarios } {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $timeoutDetected) {
                throw "The command-timeout lifecycle did not complete its required transitions."
            }
        }
        "deadline_permit_binding_mismatch" {
            if (
                -not $barrierReady -or
                -not $assignmentVerified -or
                -not $leaseValidated -or
                -not $script:deadlinePermitBindingMismatchRejected -or
                $timeoutDetected
            ) {
                throw "The deadline-permit binding mismatch was not rejected without retry."
            }
        }
        "job_reconciliation_nonconvergence" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated) {
                throw "The bounded job-reconciliation nonconvergence fixture did not reach containment."
            }
        }
        "monitor_overrun" {
            if (
                -not $barrierReady -or
                -not $assignmentVerified -or
                -not $leaseValidated -or
                -not $monitorOverrunDetected
            ) {
                throw "The monitor-overrun lifecycle did not fail on its first missed cadence."
            }
        }
        "policy_shape_tamper" {
            if (
                -not $barrierReady -or
                -not $assignmentVerified -or
                -not $leaseValidated -or
                -not $policyShapeTamperRejected
            ) {
                throw "The production-shaped fake-policy tamper proof was incomplete."
            }
            $terminalReason = "POLICY_SHAPE_TAMPER_REJECTED"
        }
        "parent_death" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $coordinatorLoss) {
                throw "The coordinator-loss lifecycle did not complete its required transitions."
            }
        }
        "parent_death_before_barrier" {
            if ($barrierReady -or $assignmentVerified -or $leaseValidated -or -not $coordinatorLoss) {
                throw "The before-barrier coordinator-loss lifecycle was not contained."
            }
        }
        "parent_death_after_barrier" {
            if (-not $barrierReady -or $assignmentVerified -or $leaseValidated -or -not $coordinatorLoss) {
                throw "The after-barrier coordinator-loss lifecycle was not contained."
            }
        }
        "parent_death_after_lease" {
            if (-not $barrierReady -or -not $assignmentVerified -or $leaseValidated -or -not $coordinatorLoss) {
                throw "The after-lease coordinator-loss lifecycle was not contained."
            }
        }
        "stale_lease" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseRejected) {
                throw "The stale-lease lifecycle did not fail closed."
            }
        }
        "replayed_lease" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $leaseRejected) {
                throw "The replayed-lease lifecycle did not fail closed."
            }
        }
        { $_ -in @("fingerprint_mismatch", "skipped_revalidation", "final_boundary_expiry") } {
            if (-not $barrierReady -or -not $assignmentVerified -or $leaseValidated -or -not $leaseRejected) {
                throw "The injected lease invariant did not fail closed."
            }
        }
        "duplicate_revalidation" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $leaseRejected) {
                throw "The duplicate-revalidation lifecycle did not fail closed."
            }
        }
        "stale_state" {
            if ($barrierReady -or -not $leaseRejected) {
                throw "The stale-state lifecycle did not fail closed before readiness."
            }
        }
        "child_before_start" {
            if (-not $barrierReady -or $childCreatedBeforeReady -or -not $assignmentVerified -or -not $leaseValidated) {
                throw "The child-before-readiness lifecycle was not prevented."
            }
            $terminalReason = "CHILD_BEFORE_START_PREVENTED"
        }
        "cleanup_while_active" {
            if (-not $barrierReady -or -not $assignmentVerified -or -not $leaseValidated -or -not $cleanupWhileActiveRejected) {
                throw "The active-process cleanup lifecycle did not fail closed."
            }
        }
        default {
            throw "The scenario invariant set is incomplete."
        }
    }

    $script:brokerStage = "TERMINATE_AND_CLEANUP"
    Assert-RetainedPathIdentities
    Stop-And-ReconcileJob
    if ($null -eq $script:lastJobReconciliationReceipt) {
        throw "Broker cleanup lacks its terminate-first reconciliation receipt."
    }
    $cleanupReconciliationReceiptSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value $script:lastJobReconciliationReceipt
    )
    Remove-FakeInstances
    $exactRemoved = if ($fakeCleanupDisposition -ceq "EXACT_INSTANCES_REMOVED") {
        @($fakeReconciledInstanceIds).Count
    }
    else {
        0
    }
    Write-CreateOnceJson -Path (Join-Path $stateRoot "fake-policy-cleanup.json") -Value ([ordered]@{
        active_processes_before_cleanup = 0
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        disposition = $fakeCleanupDisposition
        exact_fake_instances_removed = $exactRemoved
        exact_fake_instances_remaining = $fakeInstanceCountRemaining
        ledger_sequence = $fakeCleanupLedgerSequence
        reconciled_backend_sha256 = $fakeReconciledBackendSha256
        reconciled_disposition_sequences = @($fakeReconciledDispositionSequences)
        reconciled_filters_sha256 = $fakeReconciledFiltersSha256
        reconciled_instance_ids = @($fakeReconciledInstanceIds)
        reconciled_profiles_sha256 = $fakeReconciledProfilesSha256
        reconciled_rule_filter_fingerprint_sha256 = $fakeReconciledRuleFilterFingerprintSha256
        reconciled_rules_sha256 = $fakeReconciledRulesSha256
        reconciled_service_profile_fingerprint_sha256 = $fakeReconciledServiceProfileFingerprintSha256
        reconciled_services_sha256 = $fakeReconciledServicesSha256
        reconciliation_basis = $fakeReconciliationBasis
        schema = "mrie.ir_s1_fake_policy_cleanup.v4"
        timeout_deadline_monotonic_ticks = [string]$timeoutDeadlineMonotonicTicks
        timeout_evidence_sha256 = [string]$timeoutEvidenceSha256
        timeout_last_admitted_cadence_sequence = [int]$timeoutLastAdmittedCadenceSequence
        timeout_observed_monotonic_ticks = [string]$timeoutObservedMonotonicTicks
        timeout_post_deadline_sample_admitted = [bool]$timeoutPostDeadlineSampleAdmitted
        timeout_post_deadline_terminal_outcome_admitted = [bool]$timeoutPostDeadlineTerminalOutcomeAdmitted
        timeout_reason = [string]$timeoutReason
        timeout_scheduled_monotonic_ticks = [string]$timeoutScheduledMonotonicTicks
    })
    Write-CreateOnceJson -Path (Join-Path $stateRoot "broker-cleanup-ready.json") -Value ([ordered]@{
        active_processes = 0
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = [string]$payload.authorization_id
        authorization_payload_sha256 = $payloadSha256
        fake_cleanup_disposition = $fakeCleanupDisposition
        fake_instances_remaining = $fakeInstanceCountRemaining
        job_reconciliation_receipt = $script:lastJobReconciliationReceipt
        job_reconciliation_receipt_sha256 = $cleanupReconciliationReceiptSha256
        schema = "mrie.ir_s1_broker_cleanup_ready.v3"
        timeout_deadline_monotonic_ticks = [string]$timeoutDeadlineMonotonicTicks
        timeout_evidence_sha256 = [string]$timeoutEvidenceSha256
        timeout_last_admitted_cadence_sequence = [int]$timeoutLastAdmittedCadenceSequence
        timeout_observed_monotonic_ticks = [string]$timeoutObservedMonotonicTicks
        timeout_post_deadline_sample_admitted = [bool]$timeoutPostDeadlineSampleAdmitted
        timeout_post_deadline_terminal_outcome_admitted = [bool]$timeoutPostDeadlineTerminalOutcomeAdmitted
        timeout_reason = [string]$timeoutReason
        timeout_scheduled_monotonic_ticks = [string]$timeoutScheduledMonotonicTicks
    })

    $syntheticCleanupPath = Join-Path $stateRoot "synthetic-cleanup.json"
    $syntheticCleanupPublishedLocally = $false
    $cleanupObserved = Wait-ForPathOrLoss -Paths @($syntheticCleanupPath) -TimeoutMilliseconds 3000
    if ($cleanupObserved -eq "COORDINATOR_LOST") {
        $coordinatorLoss = $true
        Remove-ExactSyntheticDestination
        Write-CreateOnceJson -Path $syntheticCleanupPath -Value ([ordered]@{
            active_processes_before_cleanup = 0
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            cleanup_writer = "BROKER_AFTER_COORDINATOR_LOSS"
            coordinator_preinventory_writes_closed = $true
            schema = "mrie.ir_s1_synthetic_cleanup.v2"
            synthetic_destination_remaining = $false
        })
        $syntheticCleanupPublishedLocally = $true
    }
    elseif ($cleanupObserved -eq "TIMEOUT") {
        throw "Synthetic-destination cleanup was not attested."
    }
    if ($syntheticCleanupPublishedLocally) {
        $syntheticCleanup = Read-StrictJson -Path $syntheticCleanupPath
    }
    else {
        $syntheticCleanup = Read-StrictJson -Path $syntheticCleanupPath
    }
    Assert-ExactProperties -Value $syntheticCleanup -Expected @(
        "active_processes_before_cleanup",
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "cleanup_writer",
        "coordinator_preinventory_writes_closed",
        "schema",
        "synthetic_destination_remaining"
    ) -Label "synthetic cleanup"
    if (
        $syntheticCleanup.schema -cne "mrie.ir_s1_synthetic_cleanup.v2" -or
        $syntheticCleanup.authorization_id -cne [string]$payload.authorization_id -or
        $syntheticCleanup.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
        $syntheticCleanup.authorization_payload_sha256 -cne $payloadSha256 -or
        $syntheticCleanup.active_processes_before_cleanup -ne 0 -or
        $syntheticCleanup.coordinator_preinventory_writes_closed -ne $true -or
        $syntheticCleanup.synthetic_destination_remaining -ne $false -or
        $syntheticCleanup.cleanup_writer -cnotin @(
            "COORDINATOR",
            "COORDINATOR_AFTER_FAILURE",
            "BROKER_AFTER_COORDINATOR_LOSS"
        )
    ) {
        throw "The synthetic cleanup authorization binding is invalid."
    }
    $syntheticCleanupWriter = if (
        [string]$syntheticCleanup.cleanup_writer -clike "COORDINATOR*"
    ) {
        "COORDINATOR"
    }
    else {
        "BROKER"
    }
    Add-EvidenceProvenance -Path $syntheticCleanupPath -Writer $syntheticCleanupWriter
    if ([System.IO.Directory]::Exists((Join-Path $stateRoot "synthetic-destination"))) {
        throw "The synthetic destination remains after cleanup."
    }
    $tempCleanupWriter = if ($coordinatorLoss) {
        "BROKER_AFTER_COORDINATOR_LOSS"
    }
    else {
        "BROKER_VERIFIED_ABSENT"
    }
    Ensure-ProcessTempCleanup -Writer $tempCleanupWriter
    Add-CoordinatorCommandEvidence -MaximumOrdinal $commandCount
    Assert-RetainedPathIdentities
    if ($null -eq $script:activeCommandDeadlineContext) {
        $script:terminalPermitDisposition = "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
    }
    elseif ($script:activeCommandDeadlineContext.State -ceq "TIMED_OUT") {
        $script:terminalPermitDisposition = "TIMEOUT_PRECEDENCE"
    }
    elseif ($script:activeCommandDeadlineContext.State -ceq "MONITOR_OVERRUN_COMMITTED") {
        $overrunTerminalContext = $script:activeCommandDeadlineContext
        $overrunTerminalSuffix = ([int]$overrunTerminalContext.CommandOrdinal).ToString("0000")
        $overrunTerminalEvidenceName = "monitor-overrun-observed-$overrunTerminalSuffix.json"
        $overrunTerminalEvidencePath = Join-Path $stateRoot $overrunTerminalEvidenceName
        $overrunTerminalCanonicalPath = [System.IO.Path]::GetFullPath(
            $overrunTerminalEvidencePath
        ).TrimEnd("\")
        $overrunTimeoutPath = Join-Path $stateRoot "command-timeout-observed-$overrunTerminalSuffix.json"
        $overrunOutputPath = Join-Path $stateRoot "command-output-$overrunTerminalSuffix.json"
        $overrunCompletePath = Join-Path $stateRoot "command-complete-$overrunTerminalSuffix.json"
        $overrunTimeoutCanonicalPath = [System.IO.Path]::GetFullPath($overrunTimeoutPath).TrimEnd("\")
        $overrunOutputCanonicalPath = [System.IO.Path]::GetFullPath($overrunOutputPath).TrimEnd("\")
        $overrunCompleteCanonicalPath = [System.IO.Path]::GetFullPath($overrunCompletePath).TrimEnd("\")
        if (
            $scenario -cne "monitor_overrun" -or
            $terminalReason -cne "MONITOR_OVERRUN_CONTAINED" -or
            -not $monitorOverrunDetected -or
            -not $script:monitorOverrunChildTerminated -or
            [MrieIrS1BrokerJob]::Active($jobHandle) -ne 0 -or
            $null -ne $script:activeDeadlineTransitionPermit -or
            $overrunTerminalContext.CommandOrdinal -ne $commandCount -or
            $overrunTerminalContext.CommandOrdinal -ne 1 -or
            $overrunTerminalContext.IssuedTicks -le 0 -or
            $overrunTerminalContext.DeadlineTicks -le $overrunTerminalContext.IssuedTicks -or
            $overrunTerminalContext.MonitorOverrunAdmissionTicks -le $overrunTerminalContext.IssuedTicks -or
            $overrunTerminalContext.MonitorOverrunAdmissionTicks -ge $overrunTerminalContext.DeadlineTicks -or
            $overrunTerminalContext.DeadlineSha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $overrunTerminalContext.MonitorOverrunEvidenceName -cne $overrunTerminalEvidenceName -or
            $overrunTerminalContext.MonitorOverrunEvidenceSha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $overrunTerminalContext.MonitorOverrunTransitionBindingSha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $overrunTerminalContext.GateSequence -ne 2 -or
            $script:deadlineGateSequence -ne 2 -or
            $overrunTerminalContext.LeaseBindingState -cne "CONSUMED" -or
            $overrunTerminalContext.LeaseSha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $overrunTerminalContext.LeaseConsumedSha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $overrunTerminalContext.CommandOutputSha256 -cne "NONE" -or
            $overrunTerminalContext.CommandCompleteSha256 -cne "NONE" -or
            $timeoutDetected -or
            $timeoutEvidenceSha256 -cne "NONE" -or
            $timeoutDeadlineMonotonicTicks -cne "NONE" -or
            $timeoutLastAdmittedCadenceSequence -ne 0 -or
            $timeoutObservedMonotonicTicks -cne "NONE" -or
            $timeoutPostDeadlineSampleAdmitted -or
            $timeoutPostDeadlineTerminalOutcomeAdmitted -or
            $timeoutReason -cne "NONE" -or
            $timeoutScheduledMonotonicTicks -cne "NONE" -or
            $script:terminalCompetingOutcome -cne "NONE" -or
            $script:createOnceCommittedFailure -or
            $null -ne $script:pendingCreateOnceRecoveryIdentity -or
            @($script:createOnceRecoveryIdentities).Count -ne 0 -or
            [System.IO.File]::Exists($overrunTimeoutPath) -or
            [System.IO.Directory]::Exists($overrunTimeoutPath) -or
            [System.IO.File]::Exists($overrunOutputPath) -or
            [System.IO.Directory]::Exists($overrunOutputPath) -or
            [System.IO.File]::Exists($overrunCompletePath) -or
            [System.IO.Directory]::Exists($overrunCompletePath) -or
            $script:pathIdentityRegistry.ContainsKey($overrunTimeoutCanonicalPath) -or
            $script:pathIdentityRegistry.ContainsKey($overrunOutputCanonicalPath) -or
            $script:pathIdentityRegistry.ContainsKey($overrunCompleteCanonicalPath) -or
            $script:evidenceProvenance.ContainsKey("command-timeout-observed-$overrunTerminalSuffix.json") -or
            $script:evidenceProvenance.ContainsKey("command-output-$overrunTerminalSuffix.json") -or
            $script:evidenceProvenance.ContainsKey("command-complete-$overrunTerminalSuffix.json") -or
            -not $script:pathIdentityRegistry.ContainsKey($overrunTerminalCanonicalPath) -or
            -not $script:evidenceProvenance.ContainsKey($overrunTerminalEvidenceName)
        ) {
            throw "Committed monitor-overrun terminal admission lacks its exact exclusive state."
        }
        $overrunTerminalRegistryEntry = $script:pathIdentityRegistry[$overrunTerminalCanonicalPath]
        $overrunTerminalProvenance = $script:evidenceProvenance[$overrunTerminalEvidenceName]
        if (
            $overrunTerminalRegistryEntry.CanonicalPath -cne $overrunTerminalCanonicalPath -or
            $overrunTerminalRegistryEntry.Deletable -ne $false -or
            $overrunTerminalRegistryEntry.Directory -ne $false -or
            $overrunTerminalRegistryEntry.RequireSingleLink -ne $true -or
            $null -eq $overrunTerminalRegistryEntry.Identity -or
            $overrunTerminalProvenance.Writer -cne "BROKER" -or
            $overrunTerminalProvenance.Transition -cne
                "CREATE_ONCE_BEFORE_COMMAND_DEADLINE_ON_FIRST_MISSED_MONOTONIC_CADENCE"
        ) {
            throw "Committed monitor-overrun evidence is not strictly retained or provenanced."
        }
        $overrunTerminalRegistryEntry.Identity.Revalidate()
        $overrunTerminalBytes = $overrunTerminalRegistryEntry.Identity.ReadAllBytes($maxRecordBytes)
        $overrunTerminalSha256 = Get-Sha256Hex -Bytes $overrunTerminalBytes
        $overrunTerminalRecord = Read-StrictJson `
            -Path $overrunTerminalEvidencePath `
            -Identity $overrunTerminalRegistryEntry.Identity
        Assert-ExactProperties -Value $overrunTerminalRecord -Expected @(
            "active_processes_at_terminal_observation",
            "authorization_envelope_sha256",
            "authorization_id",
            "authorization_payload_sha256",
            "cadence_milliseconds",
            "cadence_ticks",
            "capacity_contract_sha256",
            "command_deadline_monotonic_ticks",
            "command_deadline_sha256",
            "command_ordinal",
            "deadline_precedence_checked",
            "fixture_child_terminated",
            "last_admitted_cadence_sequence",
            "missed_interval_deadline_ticks",
            "observed_monotonic_ticks",
            "observed_terminal_signal",
            "sample_admitted",
            "scheduled_monotonic_ticks",
            "schema",
            "termination_exit_code"
        ) -Label "committed monitor-overrun evidence"
        $overrunScheduledTicks = 0L
        $overrunMissedIntervalTicks = 0L
        $overrunObservedTicks = 0L
        if (
            $overrunTerminalSha256 -cne $overrunTerminalContext.MonitorOverrunEvidenceSha256 -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $overrunTerminalRecord)) -cne $overrunTerminalSha256 -or
            $overrunTerminalRecord.schema -cne "mrie.ir_s1_monitor_overrun.v6" -or
            $overrunTerminalRecord.authorization_id -cne [string]$payload.authorization_id -or
            $overrunTerminalRecord.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $overrunTerminalRecord.authorization_payload_sha256 -cne $payloadSha256 -or
            $overrunTerminalRecord.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
            $overrunTerminalRecord.active_processes_at_terminal_observation -ne 0 -or
            $overrunTerminalRecord.cadence_milliseconds -ne $continuousCadenceMilliseconds -or
            $overrunTerminalRecord.cadence_ticks -cne $continuousCadenceTicks.ToString() -or
            $overrunTerminalRecord.command_deadline_monotonic_ticks -cne $overrunTerminalContext.DeadlineTicks.ToString() -or
            $overrunTerminalRecord.command_deadline_sha256 -cne $overrunTerminalContext.DeadlineSha256 -or
            $overrunTerminalRecord.command_ordinal -ne $overrunTerminalContext.CommandOrdinal -or
            $overrunTerminalRecord.deadline_precedence_checked -ne $true -or
            $overrunTerminalRecord.fixture_child_terminated -ne $true -or
            $overrunTerminalRecord.last_admitted_cadence_sequence -ne $fullBatchFixtureSamplesPerBatch -or
            -not [Int64]::TryParse([string]$overrunTerminalRecord.scheduled_monotonic_ticks, [ref]$overrunScheduledTicks) -or
            -not [Int64]::TryParse([string]$overrunTerminalRecord.missed_interval_deadline_ticks, [ref]$overrunMissedIntervalTicks) -or
            -not [Int64]::TryParse([string]$overrunTerminalRecord.observed_monotonic_ticks, [ref]$overrunObservedTicks) -or
            $overrunScheduledTicks -le 0 -or
            $overrunMissedIntervalTicks -ne (Add-CheckedMonotonicTicks `
                -StartTicks $overrunScheduledTicks `
                -DurationTicks $continuousCadenceTicks) -or
            $overrunObservedTicks -lt $overrunMissedIntervalTicks -or
            $overrunObservedTicks -ge $overrunTerminalContext.DeadlineTicks -or
            $overrunTerminalRecord.observed_terminal_signal -cne "CHILD_EXITED" -or
            $overrunTerminalRecord.sample_admitted -ne $false -or
            $overrunTerminalRecord.termination_exit_code -ne 409
        ) {
            throw "Committed monitor-overrun evidence failed its exact terminal contract."
        }
        $overrunTerminalContext.DeadlineIdentity.Revalidate()
        $overrunTerminalContext.ChildReadyIdentity.Revalidate()
        $overrunTerminalContext.ChildProcessIdentity.RevalidateIdentity()
        if (
            (Get-Sha256Hex -Bytes (
                $overrunTerminalContext.DeadlineIdentity.ReadAllBytes($maxRecordBytes)
            )) -cne $overrunTerminalContext.DeadlineSha256 -or
            (Get-Sha256Hex -Bytes (
                $overrunTerminalContext.ChildReadyIdentity.ReadAllBytes($maxRecordBytes)
            )) -cne $overrunTerminalContext.ChildReadySha256
        ) {
            throw "Committed monitor-overrun terminal admission lost a retained command identity."
        }
        $expectedOverrunTerminalBindingSha256 = Get-Sha256Hex -Bytes (
            ConvertTo-CanonicalBytes -Value ([ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                capacity_contract_sha256 = [string]$capacityPreflight.Sha256
                child_process_creation_filetime_utc = [string]$overrunTerminalContext.ChildProcessCreationFileTimeUtc
                child_process_id = [int]$overrunTerminalContext.ChildProcessId
                child_process_image_path = [string]$overrunTerminalContext.ChildProcessImagePath
                child_ready_sha256 = [string]$overrunTerminalContext.ChildReadySha256
                command_binding_sha256 = [string]$overrunTerminalContext.CommandBindingSha256
                command_complete_sha256 = "NONE"
                command_deadline_issued_monotonic_ticks = $overrunTerminalContext.IssuedTicks.ToString()
                command_deadline_monotonic_ticks = $overrunTerminalContext.DeadlineTicks.ToString()
                command_deadline_sha256 = [string]$overrunTerminalContext.DeadlineSha256
                command_descriptor_sha256 = [string]$overrunTerminalContext.CommandDescriptorSha256
                command_ordinal = [int]$overrunTerminalContext.CommandOrdinal
                command_output_sha256 = "NONE"
                gate_sequence = [int]$overrunTerminalContext.GateSequence
                lease_binding_state = [string]$overrunTerminalContext.LeaseBindingState
                lease_consumed_sha256 = [string]$overrunTerminalContext.LeaseConsumedSha256
                lease_sha256 = [string]$overrunTerminalContext.LeaseSha256
                monitor_overrun_admission_monotonic_ticks = $overrunTerminalContext.MonitorOverrunAdmissionTicks.ToString()
                monitor_overrun_evidence_name = [string]$overrunTerminalContext.MonitorOverrunEvidenceName
                monitor_overrun_evidence_sha256 = [string]$overrunTerminalContext.MonitorOverrunEvidenceSha256
                next_command_binding_sha256 = "NONE"
                stage = "MONITOR_OVERRUN_PUBLICATION_ADMISSION"
                transition = "COMMIT_MONITOR_OVERRUN"
            })
        )
        if (
            $expectedOverrunTerminalBindingSha256 -cne
                $overrunTerminalContext.MonitorOverrunTransitionBindingSha256
        ) {
            throw "Committed monitor-overrun terminal transition binding is invalid."
        }
        $script:terminalPermitDisposition = "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
        $script:terminalPermitFinalCheckedMonotonicTicks = (
            [long]$overrunTerminalContext.MonitorOverrunAdmissionTicks
        ).ToString()
        $script:terminalPermitGateSequence = [int]$overrunTerminalContext.GateSequence
        $script:terminalPermitTransitionBindingSha256 = [string]$overrunTerminalContext.MonitorOverrunTransitionBindingSha256
        $script:terminalPermitConsumed = $true
        $overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"
    }
    elseif ($script:activeCommandDeadlineContext.State -in @("ACTIVE", "ACCEPTED")) {
        $terminalAcceptancePermit = Resolve-ActiveCommandDeadline `
            -Stage "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE" `
            -CompetingTerminalSignal "CHILD_EXITED" `
            -SampleCount 0
        if ($terminalAcceptancePermit.Outcome -ceq "TIMEOUT") {
            $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $terminalAcceptancePermit
            $script:terminalPermitDisposition = "TIMEOUT_PRECEDENCE"
        }
        else {
            $terminalConsumption = Use-DeadlineTransitionPermit `
                -Permit $terminalAcceptancePermit.Permit `
                -Transition "ACCEPT_SCENARIO_TERMINAL"
            if ($terminalConsumption.Outcome -ceq "TIMEOUT") {
                $terminalReason = Invoke-CommandTimeoutOutcome -TimeoutResult $terminalConsumption
                $script:terminalPermitDisposition = "TIMEOUT_PRECEDENCE"
            }
            else {
                $script:terminalPermitDisposition = "FRESH_PERMIT_CONSUMED"
                $script:terminalPermitFinalCheckedMonotonicTicks = [string]$terminalAcceptancePermit.Permit.CheckedMonotonicTicks
                $script:terminalPermitGateSequence = [int]$terminalAcceptancePermit.Permit.GateSequence
                $script:terminalPermitTransitionBindingSha256 = [string]$terminalAcceptancePermit.Permit.TransitionBindingSha256
                $script:terminalPermitConsumed = [bool]$terminalAcceptancePermit.Permit.Consumed
            }
        }
    }
    else {
        throw "A non-timeout command context cannot bypass a fresh terminal permit."
    }
    $script:brokerStage = "PUBLISH_INVENTORY"
    if ($scenario -eq "unexpected_evidence_artifact") {
        Write-CreateOnceJson `
            -Path (Join-Path $stateRoot "uncontracted-safe-name.json") `
            -Value ([ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                schema = "mrie.ir_s1_uncontracted_fixture.v1"
            })
    }
    $inventory = Write-EvidenceInventory
    Assert-RetainedPathIdentities
    $script:brokerStage = "PUBLISH_TERMINAL"
    Write-Terminal -Reason $terminalReason -Inventory $inventory
    exit 0
}
catch {
    $brokerFailure = $_
    $brokerFailureException = $brokerFailure.Exception
    $brokerFailureStage = [string]$script:brokerStage
    $brokerFailureOriginalMessage = [string]$brokerFailureException.Message
    $brokerFailureScalarMessage = ConvertTo-BrokerDiagnosticScalarMessage `
        -Message $brokerFailureOriginalMessage
    $brokerFailureNormalizedMessage = [string]$brokerFailureScalarMessage.Message
    $brokerFailureOriginalMessageSha256 = Get-Sha256Hex -Bytes (
        $utf8.GetBytes($brokerFailureNormalizedMessage)
    )
    try {
        $brokerFailureDiagnostic = New-BrokerFailureDiagnostic `
            -Exception $brokerFailureException `
            -Stage $brokerFailureStage
    }
    catch {
        $fallbackDiagnosticMessage = $brokerFailureNormalizedMessage
        if ($fallbackDiagnosticMessage.Length -eq 0) {
            $fallbackDiagnosticMessage = "Exception message was empty."
        }
        $fallbackDiagnosticMessage = $fallbackDiagnosticMessage.Replace(
            $stateRoot,
            "<STATE_ROOT>"
        ).Replace($projectRoot, "<PROJECT_ROOT>")
        $fallbackDiagnosticMessage = [regex]::Replace(
            $fallbackDiagnosticMessage,
            '[\p{Cc}]',
            "?"
        )
        $fallbackDiagnosticTruncated = $fallbackDiagnosticMessage.Length -gt 256
        if ($fallbackDiagnosticTruncated) {
            $fallbackPrefixLength = 256
            if (
                [char]::IsHighSurrogate($fallbackDiagnosticMessage[$fallbackPrefixLength - 1]) -and
                [char]::IsLowSurrogate($fallbackDiagnosticMessage[$fallbackPrefixLength])
            ) {
                $fallbackPrefixLength--
            }
            $fallbackDiagnosticMessage = $fallbackDiagnosticMessage.Substring(
                0,
                $fallbackPrefixLength
            )
        }
        $brokerFailureDiagnostic = [ordered]@{
            exception_hresult = [int]$brokerFailureException.HResult
            exception_message_prefix = $fallbackDiagnosticMessage
            exception_message_scalar_repaired = [bool]$brokerFailureScalarMessage.Repaired
            exception_message_sha256 = $brokerFailureOriginalMessageSha256
            exception_message_truncated = $fallbackDiagnosticTruncated
            exception_type = "System.Exception"
            schema = "mrie.ir_s1_broker_failure_diagnostic.v2"
            stage = $brokerFailureStage
        }
    }
    $physicalInventorySealExists = (
        $null -ne $stateRoot -and
        [System.IO.File]::Exists((Join-Path $stateRoot "evidence-inventory.json"))
    )
    $postSealFailure = (
        $physicalInventorySealExists -or
        $script:publicationStage -in @(
            "INVENTORY_SEALING", "INVENTORY_SEALED", "TERMINAL_WRITING",
            "TERMINAL_WRITTEN", "OUTPUT_WRITTEN"
        )
    )
    try {
        if ($postSealFailure) {
            if ($null -ne $jobHandle -and [MrieIrS1BrokerJob]::Active($jobHandle) -ne 0) {
                [MrieIrS1BrokerJob]::Terminate($jobHandle, 197)
            }
        }
        else {
            Stop-And-ReconcileJob
            Remove-FakeInstances
        }
    }
    catch { }
    if (-not $terminalWritten -and -not $postSealFailure -and $script:publicationStage -ceq "PRE_INVENTORY") {
        try {
            $failureDetail = if (
                $script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"
            ) {
                "UNEXPECTED_EVIDENCE_ARTIFACT"
            }
            elseif ($script:createOnceCommittedFailure) {
                "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            }
            else {
                switch ($scenario) {
                    "consumed_record_mismatch" { "CONSUMED_RECORD_MISMATCH" }
                    "mutable_backend_replacement" { "MUTABLE_BACKEND_IDENTITY_MISMATCH" }
                    "unexpected_evidence_artifact" { "UNEXPECTED_EVIDENCE_ARTIFACT" }
                    default { [string]$script:failureDetail }
                }
            }
            $createOncePublicationDisposition = if ($script:createOnceCommittedFailure) {
                "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            }
            else {
                "NONE"
            }
            $failure = [ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = [string]$payload.authorization_id
                authorization_payload_sha256 = $payloadSha256
                create_once_publication_disposition = $createOncePublicationDisposition
                detail = $failureDetail
                failure_diagnostic = $brokerFailureDiagnostic
                mode = "REHEARSE_TOOL"
                schema = "mrie.ir_s1_boundary_tool_failure.v3"
                status = "FAIL_SYNTHETIC"
            }
            Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value $failure
        }
        catch {
        }
    }
    elseif ($postSealFailure) {
        $script:failureDetail = "POST_SEAL_NONPASS_INCOMPLETE"
    }
    if (
        $scenario -cne "inventory_seal_failure" -and
        -not $postSealFailure -and
        -not $script:brokerFailureDiagnosticEmitted
    ) {
        try {
            Write-BrokerFailureDiagnosticToStandardError `
                -Diagnostic $brokerFailureDiagnostic
            $script:brokerFailureDiagnosticEmitted = $true
        }
        catch {
        }
    }
    exit 1
}
finally {
    foreach ($boundChildIdentity in @($script:boundChildProcessIdentities)) {
        if ($null -ne $boundChildIdentity) {
            $boundChildIdentity.Dispose()
        }
    }
    if ($null -ne $jobHandle) {
        $jobHandle.Dispose()
    }
    if ($null -ne $script:coordinatorProcess) {
        $script:coordinatorProcess.Dispose()
    }
    if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {
        $script:pendingCreateOnceRecoveryIdentity.Dispose()
    }
    foreach ($recoveryIdentity in @($script:createOnceRecoveryIdentities)) {
        if ($null -ne $recoveryIdentity) {
            $recoveryIdentity.Dispose()
        }
    }
    foreach ($entry in @($script:pathIdentityRegistry.Values)) {
        if ($null -ne $entry.Identity) {
            $entry.Identity.Dispose()
        }
    }
    $identity.Dispose()
}
