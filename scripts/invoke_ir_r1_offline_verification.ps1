[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("REHEARSE_TOOL")]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [ValidateSet(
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
    )]
    [string]$Scenario,

    [Parameter(Mandatory = $true)]
    [ValidatePattern("^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$")]
    [string]$RehearsalId,

    [Parameter(ValueFromRemainingArguments = $true)]
    [object[]]$UnexpectedArguments = @()
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

if ($UnexpectedArguments.Count -ne 0) {
    throw "Unexpected positional arguments are prohibited."
}

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$brokerPath = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"
$brokerInterpreterPath = Join-Path $PSHOME "powershell.exe"
$syntheticChildPath = Join-Path $PSHOME "powershell.exe"
$reportsPath = Join-Path $projectRoot "reports"
$boundaryBase = Join-Path $projectRoot "reports\ir-s1-boundary"
$utf8 = New-Object System.Text.UTF8Encoding($false, $true)
$maxRecordBytes = 65536
$maxGoverningIdentityBytes = 16777216
$commandMaximumDurationMilliseconds = 10000
$firstCommandReadinessTimeoutMilliseconds = 8000
$jobReconciliationTimeoutMilliseconds = 5000
$monitorOverrunReconciliationTimeoutMilliseconds = 1000
$failurePublicationExitBudgetMilliseconds = 13000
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
$capacityRetainedIdentityCapPerProcess = 128
$capacityAuxiliaryHandleCapPerProcess = 16
$capacityAggregateSupervisoryHandleCap = 288
$commandDeadlineDurationMilliseconds = if ($Scenario -ceq "batch_flush_deadline_crossing") {
    $batchFlushFixtureDeadlineMilliseconds
}
elseif ($Scenario -in $transitionFixtureDeadlineScenarios) {
    $transitionFixtureDeadlineMilliseconds
}
elseif ($Scenario -in $shortFixtureDeadlineScenarios) {
    $shortFixtureDeadlineMilliseconds
}
else {
    $commandMaximumDurationMilliseconds
}
$commandDeadlinePolicy = if (
    $Scenario -in $shortFixtureDeadlineScenarios -or
    $Scenario -in $transitionFixtureDeadlineScenarios
) {
    "AUTHORIZED_SHORTER_FIXTURE"
}
else {
    "UNIVERSAL_MAXIMUM"
}
$stateRoot = $null
$jobHandle = $null
$brokerProcess = $null
$currentChild = $null
$ownsStateRoot = $false
$terminalSlotToken = $null
$stopSlotToken = $null
$temporaryDirectory = $null
$temporaryDirectoryIdentity = $null
$syntheticDestination = $null
$syntheticDestinationIdentity = $null
$coordinatorStage = "PREFLIGHT"
$pathIdentityRegistry = New-Object 'System.Collections.Generic.Dictionary[string,object]' ([System.StringComparer]::OrdinalIgnoreCase)
$script:createOnceCommittedFailure = $false
$script:createOnceRecoveryIdentities = @()
$script:pendingCreateOnceRecoveryIdentity = $null
$script:retainedIdentityPeak = 0
$script:retainedIdentityNewAcquisitions = 0
$script:retainedIdentityReleases = 0
$script:retainedIdentityReuses = 0

if (
    $failurePublicationExitBudgetMilliseconds -ne
        ($monitorOverrunReconciliationTimeoutMilliseconds +
            (2 * $jobReconciliationTimeoutMilliseconds) + 2000) -or
    $failurePublicationExitBudgetMilliseconds -le $jobReconciliationTimeoutMilliseconds
) {
    throw "The failure-publication exit budget is inconsistent."
}
if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch."
}
$expectedWindowsPowerShell = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
if (
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($brokerInterpreterPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    ) -or
    -not [string]::Equals(
        [System.IO.Path]::GetFullPath($syntheticChildPath),
        [System.IO.Path]::GetFullPath($expectedWindowsPowerShell),
        [System.StringComparison]::OrdinalIgnoreCase
    )
) {
    throw "The Windows PowerShell runtime identity is invalid."
}
if (-not [System.IO.File]::Exists($brokerPath)) {
    throw "The exact IR-S1 broker entry path is unavailable."
}
if (-not [System.IO.File]::Exists($brokerInterpreterPath)) {
    throw "The exact broker interpreter is unavailable."
}
if (-not [System.IO.File]::Exists($syntheticChildPath)) {
    throw "The exact synthetic-child executable is unavailable."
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
    ) {
        return ([int64]$Value).ToString([System.Globalization.CultureInfo]::InvariantCulture)
    }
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
    if ($empty.Length -gt $TargetBytes) {
        throw "A canonical capacity sentinel target is too small."
    }
    $value = [ordered]@{
        payload_padding = ("X" * ($TargetBytes - $empty.Length))
        schema = $Schema
    }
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
        $capacityRetainedIdentityCapPerProcess -le 0 -or
        $capacityAuxiliaryHandleCapPerProcess -le 0 -or
        $capacityAggregateSupervisoryHandleCap -ne (
            2 * ($capacityRetainedIdentityCapPerProcess + $capacityAuxiliaryHandleCapPerProcess)
        )
    ) {
        throw "The requested evidence capacity is infeasible before acquisition or construction."
    }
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
    if (
        $sampleSentinelBytes.Length -ne 1900 -or
        $batchSentinelBytes.Length -ne 40068 -or
        $batchSentinelBytes.Length -gt 43018 -or
        $inventorySentinelBytes.Length -ne 34997 -or
        $timeoutTailSentinelBytes.Length -ne 44311 -or
        $timeoutTailSentinelBytes.Length -gt 45065
    ) {
        throw "A canonical worst-case evidence sentinel exceeds its derived byte bound."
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
        $script:retainedIdentityPeak,
        $script:pathIdentityRegistry.Count
    )
    if ($PassThru) {
        return $identity
    }
}

function Assert-RetainedPathIdentities {
    foreach ($entry in @($script:pathIdentityRegistry.Values)) {
        $entry.Identity.Revalidate()
    }
}

function New-GoverningIdentityRecord {
    param(
        [Parameter(Mandatory = $true)][string]$Role,
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)]
        [ValidateSet("PROJECT_ROOT", "WINDOWS_ROOT")]
        [string]$PathScope,
        [AllowNull()][object]$Identity = $null,
        [bool]$RequireSingleLink = $true
    )

    $fullPath = [System.IO.Path]::GetFullPath($Path)
    if ($PathScope -ceq "PROJECT_ROOT") {
        Assert-NoReparseChain -Path $fullPath -LeafIsFile $true | Out-Null
    }
    else {
        $windowsRoot = [System.IO.Path]::GetFullPath($env:SystemRoot).TrimEnd("\")
        if (-not $fullPath.StartsWith($windowsRoot + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "A Windows runtime identity escaped the frozen Windows root."
        }
    }
    if ($null -eq $Identity) {
        $Identity = Add-RetainedPathIdentity `
            -Path $fullPath `
            -Directory $false `
            -RequireSingleLink $RequireSingleLink `
            -PassThru
    }
    $Identity.Revalidate()
    $bytes = $Identity.ReadAllBytes($maxGoverningIdentityBytes)
    return [ordered]@{
        byte_count = $bytes.Length
        canonical_path = $fullPath.Replace("\", "/")
        path_scope = $PathScope
        role = $Role
        sha256 = Get-Sha256Hex -Bytes $bytes
    }
}

function Release-RetainedPathIdentity {
    param(
        [Parameter(Mandatory = $true)][object]$Identity,
        [switch]$Delete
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
    if ([bool]$Delete -ne [bool]$matchedEntry.Deletable) {
        throw "A retained-path release capability mismatch was rejected."
    }
    $Identity.Revalidate()
    [void]$script:pathIdentityRegistry.Remove($matchedKey)
    try {
        if ($Delete) { $Identity.DeleteExact() } else { $Identity.Dispose() }
    }
    finally { $script:retainedIdentityReleases++ }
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
    $createdIdentity = $null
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
            throw "Coordinator create-once publication returned an invalid strict-retention result."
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
            throw "Coordinator create-once committed-failure result is invalid."
        }
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        throw "Coordinator create-once publication committed without strict final retention."
    }
    else {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.Identity) {
            $script:createOnceRecoveryIdentities += $publication.Identity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        throw "Coordinator create-once publication returned an unknown disposition."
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
        throw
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
    if ($null -ne $Identity) {
        $bytes = $Identity.ReadAllBytes($maxRecordBytes)
    }
    else {
        $stream = New-Object System.IO.FileStream(
            $Path,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read
        )
        try {
            if ($stream.Length -le 0 -or $stream.Length -gt $maxRecordBytes) {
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
        }
        finally {
            $stream.Dispose()
        }
    }
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191) {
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

function New-CoordinatorFailureDiagnostic {
    param(
        [Parameter(Mandatory = $true)]
        [System.Management.Automation.ErrorRecord]$ErrorRecord,
        [Parameter(Mandatory = $true)]
        [ValidateSet(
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
        )]
        [string]$Stage
    )

    $exception = $ErrorRecord.Exception
    $originalMessage = [string]$exception.Message
    $rawMessage = $originalMessage
    if ($rawMessage.Length -eq 0) {
        $rawMessage = "Exception message was empty."
    }
    $redactedMessage = $rawMessage
    if ($null -ne $stateRoot -and $stateRoot.Length -gt 0) {
        $redactedMessage = $redactedMessage.Replace($stateRoot, "<STATE_ROOT>")
    }
    $redactedMessage = $redactedMessage.Replace($projectRoot, "<PROJECT_ROOT>")
    $redactedMessage = [regex]::Replace(
        $redactedMessage,
        '[\p{Cc}]',
        "?"
    )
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
    $exceptionType = $exception.GetType().FullName
    if (
        $exceptionType.Length -lt 1 -or
        $exceptionType.Length -gt 256 -or
        $exceptionType -cnotmatch '\A[A-Za-z_][A-Za-z0-9_.+`]*\z'
    ) {
        $exceptionType = "System.Exception"
    }
    return [ordered]@{
        exception_hresult = [int]$exception.HResult
        exception_message_prefix = $redactedMessage
        exception_message_sha256 = Get-Sha256Hex -Bytes $utf8.GetBytes($originalMessage)
        exception_message_truncated = $messageTruncated
        exception_type = $exceptionType
        schema = "mrie.ir_s1_coordinator_failure_diagnostic.v1"
        stage = $Stage
    }
}

function Assert-ExactProperties {
    param(
        [Parameter(Mandatory = $true)][object]$Value,
        [Parameter(Mandatory = $true)][string[]]$Expected,
        [Parameter(Mandatory = $true)][string]$Label
    )

    $actual = @($Value.PSObject.Properties.Name | Sort-Object)
    $wanted = @($Expected | Sort-Object)
    if ($null -ne (Compare-Object -ReferenceObject $wanted -DifferenceObject $actual)) {
        throw "$Label has an invalid field set."
    }
}

function Wait-ForEvidence {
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
        if ($null -ne $script:brokerProcess -and $script:brokerProcess.HasExited) {
            return "BROKER_EXITED"
        }
        Start-Sleep -Milliseconds 20
    }
    return "TIMEOUT"
}

function ConvertTo-CommandArgument {
    param([Parameter(Mandatory = $true)][string]$Value)

    if ($Value.Contains('"')) {
        throw "A fixed process argument contains a prohibited quote."
    }
    return '"' + $Value + '"'
}

function New-IrS1CommandDescriptor {
    param(
        [Parameter(Mandatory = $true)][int]$CommandOrdinal,
        [Parameter(Mandatory = $true)][string]$ExecutablePath,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [Parameter(Mandatory = $true)][string]$CommandProfileId
    )

    if ($CommandProfileId -cnotin @(
        "WINDOWS_POWERSHELL_SHORT_1500MS_V1",
        "WINDOWS_POWERSHELL_LONG_30000MS_V1",
        "WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"
    )) { throw "The command profile is not one of the three governed profiles." }
    $runtimeIdentity = @($governingIdentities | Where-Object { $_.role -ceq "WINDOWS_POWERSHELL_RUNTIME" })
    if ($runtimeIdentity.Count -ne 1) { throw "The command executable governing identity is unavailable." }
    return [ordered]@{
        arguments = @($Arguments)
        authorization_payload_sha256 = $payloadSha256
        command_ordinal = $CommandOrdinal
        command_profile_id = $CommandProfileId
        creation_flags = $frozenCommandCreationFlags
        environment = [ordered]@{
            SystemRoot = [string]$env:SystemRoot
            TEMP = $temporaryDirectory
            TMP = $temporaryDirectory
            WINDIR = [string]$env:SystemRoot
        }
        executable_governing_identity_sha256 = [string]$runtimeIdentity[0].sha256
        executable_path = [System.IO.Path]::GetFullPath($ExecutablePath)
        job_name = $jobName
        scenario = $Scenario
        schema = $commandDescriptorSchema
        working_directory = [System.IO.Path]::GetFullPath($WorkingDirectory)
    }
}

$jobTypeSource = @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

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
            path, bytes, requireSingleLink, allowDelete);
    }

    private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore(
        string path,
        byte[] bytes,
        bool requireSingleLink,
        bool allowDelete)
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
                    "PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);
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
                        0,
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
                        0,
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
                        0,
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
                        0,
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

public sealed class MrieIrS1CoordinatorJobHandle : SafeHandleZeroOrMinusOneIsInvalid
{
    private MrieIrS1CoordinatorJobHandle() : base(true) { }
    protected override bool ReleaseHandle() { return CloseHandle(handle); }
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr value);
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1IoCounters
{
    public ulong ReadOperationCount;
    public ulong WriteOperationCount;
    public ulong OtherOperationCount;
    public ulong ReadTransferCount;
    public ulong WriteTransferCount;
    public ulong OtherTransferCount;
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1BasicLimits
{
    public long PerProcessUserTimeLimit;
    public long PerJobUserTimeLimit;
    public uint LimitFlags;
    public UIntPtr MinimumWorkingSetSize;
    public UIntPtr MaximumWorkingSetSize;
    public uint ActiveProcessLimit;
    public UIntPtr Affinity;
    public uint PriorityClass;
    public uint SchedulingClass;
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1ExtendedLimits
{
    public MrieIrS1BasicLimits BasicLimitInformation;
    public MrieIrS1IoCounters IoInfo;
    public UIntPtr ProcessMemoryLimit;
    public UIntPtr JobMemoryLimit;
    public UIntPtr PeakProcessMemoryUsed;
    public UIntPtr PeakJobMemoryUsed;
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

[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
internal struct MrieIrS1StartupInfo
{
    public uint cb;
    public string lpReserved;
    public string lpDesktop;
    public string lpTitle;
    public uint dwX;
    public uint dwY;
    public uint dwXSize;
    public uint dwYSize;
    public uint dwXCountChars;
    public uint dwYCountChars;
    public uint dwFillAttribute;
    public uint dwFlags;
    public ushort wShowWindow;
    public ushort cbReserved2;
    public IntPtr lpReserved2;
    public IntPtr hStdInput;
    public IntPtr hStdOutput;
    public IntPtr hStdError;
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1ProcessInformation
{
    public IntPtr hProcess;
    public IntPtr hThread;
    public uint dwProcessId;
    public uint dwThreadId;
}

[StructLayout(LayoutKind.Sequential)]
internal struct MrieIrS1SecurityAttributes
{
    public uint nLength;
    public IntPtr lpSecurityDescriptor;
    [MarshalAs(UnmanagedType.Bool)]
    public bool bInheritHandle;
}

public sealed class MrieIrS1CapturedOutput
{
    public byte[] Stdout { get; private set; }
    public byte[] Stderr { get; private set; }

    internal MrieIrS1CapturedOutput(byte[] stdout, byte[] stderr)
    {
        Stdout = stdout;
        Stderr = stderr;
    }
}

public sealed class MrieIrS1SuspendedChild : IDisposable
{
    private IntPtr processHandle;
    private IntPtr threadHandle;
    private IntPtr stdoutReadHandle;
    private IntPtr stderrReadHandle;
    public uint ProcessId { get; private set; }
    public string ProcessCreationFileTimeUtc { get; private set; }
    public string ProcessImagePath { get; private set; }

    internal MrieIrS1SuspendedChild(
        IntPtr process,
        IntPtr thread,
        IntPtr stdoutRead,
        IntPtr stderrRead,
        uint processId)
    {
        processHandle = process;
        threadHandle = thread;
        stdoutReadHandle = stdoutRead;
        stderrReadHandle = stderrRead;
        ProcessId = processId;
        System.Runtime.InteropServices.ComTypes.FILETIME creation;
        System.Runtime.InteropServices.ComTypes.FILETIME exit;
        System.Runtime.InteropServices.ComTypes.FILETIME kernel;
        System.Runtime.InteropServices.ComTypes.FILETIME user;
        if (!GetProcessTimes(processHandle, out creation, out exit, out kernel, out user))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        ulong creationUnsigned = ((ulong)(uint)creation.dwHighDateTime << 32) | (uint)creation.dwLowDateTime;
        ProcessCreationFileTimeUtc = creationUnsigned.ToString(System.Globalization.CultureInfo.InvariantCulture);
        var image = new StringBuilder(32768);
        uint imageLength = (uint)image.Capacity;
        if (!QueryFullProcessImageName(processHandle, 0, image, ref imageLength) || imageLength == 0)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        ProcessImagePath = System.IO.Path.GetFullPath(image.ToString());
    }

    public void Resume()
    {
        if (ResumeThread(threadHandle) == UInt32.MaxValue)
            throw new Win32Exception(Marshal.GetLastWin32Error());
    }

    public bool Wait(int milliseconds)
    {
        uint result = WaitForSingleObject(processHandle, (uint)milliseconds);
        if (result == 0) return true;
        if (result == 258) return false;
        throw new Win32Exception(Marshal.GetLastWin32Error());
    }

    public uint ExitCode()
    {
        uint value;
        if (!GetExitCodeProcess(processHandle, out value))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return value;
    }

    private static byte[] ReadBoundedPipe(IntPtr handle, int maximum)
    {
        if (handle == IntPtr.Zero)
            throw new InvalidOperationException("A captured-output handle is unavailable.");
        if (maximum < 0)
            throw new ArgumentOutOfRangeException("maximum");
        using (var output = new System.IO.MemoryStream())
        {
            var buffer = new byte[4096];
            while (true)
            {
                uint read;
                if (!ReadFile(handle, buffer, (uint)buffer.Length, out read, IntPtr.Zero))
                {
                    int error = Marshal.GetLastWin32Error();
                    if (error == 109) break;
                    throw new Win32Exception(error);
                }
                if (read == 0) break;
                if (output.Length + read > maximum)
                    throw new InvalidOperationException("Captured child output exceeded its bound.");
                output.Write(buffer, 0, (int)read);
            }
            return output.ToArray();
        }
    }

    public MrieIrS1CapturedOutput ReadCaptured(int maximumPerStream)
    {
        if (!Wait(0))
            throw new InvalidOperationException("Captured output cannot be read before process exit.");
        byte[] stdout = ReadBoundedPipe(stdoutReadHandle, maximumPerStream);
        byte[] stderr = ReadBoundedPipe(stderrReadHandle, maximumPerStream);
        return new MrieIrS1CapturedOutput(stdout, stderr);
    }

    public void Dispose()
    {
        if (stderrReadHandle != IntPtr.Zero) { CloseHandle(stderrReadHandle); stderrReadHandle = IntPtr.Zero; }
        if (stdoutReadHandle != IntPtr.Zero) { CloseHandle(stdoutReadHandle); stdoutReadHandle = IntPtr.Zero; }
        if (threadHandle != IntPtr.Zero) { CloseHandle(threadHandle); threadHandle = IntPtr.Zero; }
        if (processHandle != IntPtr.Zero) { CloseHandle(processHandle); processHandle = IntPtr.Zero; }
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint ResumeThread(IntPtr thread);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(IntPtr handle, uint milliseconds);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetExitCodeProcess(IntPtr process, out uint exitCode);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetProcessTimes(
        IntPtr process,
        out System.Runtime.InteropServices.ComTypes.FILETIME creation,
        out System.Runtime.InteropServices.ComTypes.FILETIME exit,
        out System.Runtime.InteropServices.ComTypes.FILETIME kernel,
        out System.Runtime.InteropServices.ComTypes.FILETIME user);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool QueryFullProcessImageName(
        IntPtr process,
        uint flags,
        StringBuilder imagePath,
        ref uint size);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool ReadFile(
        IntPtr file,
        byte[] buffer,
        uint count,
        out uint read,
        IntPtr overlapped);
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr value);
}

public static class MrieIrS1CoordinatorJob
{
    private const uint KillOnClose = 0x00002000;
    private const uint Breakaway = 0x00000800;
    private const uint SilentBreakaway = 0x00001000;
    private const uint CreateSuspended = 0x00000004;
    private const uint CreateNoWindow = 0x08000000;
    private const uint CreateUnicodeEnvironment = 0x00000400;
    private const uint StartfUseStdHandles = 0x00000100;
    private const uint HandleFlagInherit = 0x00000001;

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern MrieIrS1CoordinatorJobHandle CreateJobObject(
        IntPtr attributes,
        string name);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetInformationJobObject(
        MrieIrS1CoordinatorJobHandle job,
        int informationClass,
        ref MrieIrS1ExtendedLimits information,
        uint length);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool QueryInformationJobObject(
        MrieIrS1CoordinatorJobHandle job,
        int informationClass,
        out MrieIrS1ExtendedLimits information,
        uint length,
        IntPtr returnedLength);

    [DllImport("kernel32.dll", EntryPoint = "QueryInformationJobObject", SetLastError = true)]
    private static extern bool QueryBasicAccounting(
        MrieIrS1CoordinatorJobHandle job,
        int informationClass,
        out MrieIrS1BasicAccounting information,
        uint length,
        IntPtr returnedLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool AssignProcessToJobObject(
        MrieIrS1CoordinatorJobHandle job,
        IntPtr process);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool IsProcessInJob(
        IntPtr process,
        MrieIrS1CoordinatorJobHandle job,
        out bool result);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateJobObject(MrieIrS1CoordinatorJobHandle job, uint exitCode);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CreateProcess(
        string applicationName,
        StringBuilder commandLine,
        IntPtr processAttributes,
        IntPtr threadAttributes,
        bool inheritHandles,
        uint creationFlags,
        IntPtr environment,
        string currentDirectory,
        ref MrieIrS1StartupInfo startupInfo,
        out MrieIrS1ProcessInformation processInformation);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CreatePipe(
        out IntPtr readPipe,
        out IntPtr writePipe,
        ref MrieIrS1SecurityAttributes attributes,
        uint size);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetHandleInformation(
        IntPtr handle,
        uint mask,
        uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateProcess(IntPtr process, uint exitCode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr value);

    private static void CloseOwned(ref IntPtr value)
    {
        if (value != IntPtr.Zero)
        {
            CloseHandle(value);
            value = IntPtr.Zero;
        }
    }

    private static string Quote(string value)
    {
        if (value.IndexOf('\0') >= 0) throw new ArgumentException("NUL is prohibited.");
        var result = new StringBuilder();
        result.Append('"');
        int slashes = 0;
        foreach (char current in value)
        {
            if (current == '\\') { slashes++; continue; }
            if (current == '"')
            {
                result.Append('\\', (slashes * 2) + 1);
                result.Append('"');
                slashes = 0;
                continue;
            }
            result.Append('\\', slashes);
            slashes = 0;
            result.Append(current);
        }
        result.Append('\\', slashes * 2);
        result.Append('"');
        return result.ToString();
    }

    public static MrieIrS1CoordinatorJobHandle Create(string name)
    {
        MrieIrS1CoordinatorJobHandle job = CreateJobObject(IntPtr.Zero, name);
        int error = Marshal.GetLastWin32Error();
        if (job == null || job.IsInvalid) throw new Win32Exception(error);
        if (error == 183) { job.Dispose(); throw new InvalidOperationException("Job name collision."); }
        var limits = new MrieIrS1ExtendedLimits();
        limits.BasicLimitInformation.LimitFlags = KillOnClose;
        if (!SetInformationJobObject(
            job,
            9,
            ref limits,
            (uint)Marshal.SizeOf(typeof(MrieIrS1ExtendedLimits))))
        {
            int setError = Marshal.GetLastWin32Error();
            job.Dispose();
            throw new Win32Exception(setError);
        }
        MrieIrS1ExtendedLimits observed;
        if (!QueryInformationJobObject(
            job,
            9,
            out observed,
            (uint)Marshal.SizeOf(typeof(MrieIrS1ExtendedLimits)),
            IntPtr.Zero))
        {
            int queryError = Marshal.GetLastWin32Error();
            job.Dispose();
            throw new Win32Exception(queryError);
        }
        uint flags = observed.BasicLimitInformation.LimitFlags;
        if ((flags & KillOnClose) == 0 || (flags & (Breakaway | SilentBreakaway)) != 0)
        {
            job.Dispose();
            throw new InvalidOperationException("Job limits are invalid.");
        }
        return job;
    }

    public static uint Active(MrieIrS1CoordinatorJobHandle job)
    {
        MrieIrS1BasicAccounting information;
        if (!QueryBasicAccounting(
            job,
            1,
            out information,
            (uint)Marshal.SizeOf(typeof(MrieIrS1BasicAccounting)),
            IntPtr.Zero))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return information.ActiveProcesses;
    }

    public static void Stop(MrieIrS1CoordinatorJobHandle job)
    {
        if (!TerminateJobObject(job, 197))
            throw new Win32Exception(Marshal.GetLastWin32Error());
    }

    public static MrieIrS1SuspendedChild CreateSuspendedChild(
        MrieIrS1CoordinatorJobHandle job,
        string application,
        string[] arguments,
        string currentDirectory,
        string systemRoot,
        string temporaryDirectory)
    {
        var command = new StringBuilder(Quote(application));
        foreach (string argument in arguments) command.Append(' ').Append(Quote(argument));
        string environmentText =
            "SystemRoot=" + systemRoot + "\0" +
            "TEMP=" + temporaryDirectory + "\0" +
            "TMP=" + temporaryDirectory + "\0" +
            "WINDIR=" + systemRoot + "\0\0";
        IntPtr environment = Marshal.StringToHGlobalUni(environmentText);
        IntPtr stdoutRead = IntPtr.Zero;
        IntPtr stdoutWrite = IntPtr.Zero;
        IntPtr stderrRead = IntPtr.Zero;
        IntPtr stderrWrite = IntPtr.Zero;
        IntPtr stdinRead = IntPtr.Zero;
        IntPtr stdinWrite = IntPtr.Zero;
        IntPtr processHandle = IntPtr.Zero;
        IntPtr threadHandle = IntPtr.Zero;
        bool processCreated = false;
        var startup = new MrieIrS1StartupInfo();
        startup.cb = (uint)Marshal.SizeOf(typeof(MrieIrS1StartupInfo));
        var created = new MrieIrS1ProcessInformation();
        try
        {
            var attributes = new MrieIrS1SecurityAttributes();
            attributes.nLength = (uint)Marshal.SizeOf(typeof(MrieIrS1SecurityAttributes));
            attributes.bInheritHandle = true;
            if (!CreatePipe(out stdoutRead, out stdoutWrite, ref attributes, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (!SetHandleInformation(stdoutRead, HandleFlagInherit, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (!CreatePipe(out stderrRead, out stderrWrite, ref attributes, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (!SetHandleInformation(stderrRead, HandleFlagInherit, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (!CreatePipe(out stdinRead, out stdinWrite, ref attributes, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (!SetHandleInformation(stdinWrite, HandleFlagInherit, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            startup.dwFlags = StartfUseStdHandles;
            startup.hStdInput = stdinRead;
            startup.hStdOutput = stdoutWrite;
            startup.hStdError = stderrWrite;
            if (!CreateProcess(
                application,
                command,
                IntPtr.Zero,
                IntPtr.Zero,
                true,
                CreateSuspended | CreateNoWindow | CreateUnicodeEnvironment,
                environment,
                currentDirectory,
                ref startup,
                out created))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            processCreated = true;
            processHandle = created.hProcess;
            threadHandle = created.hThread;
            CloseOwned(ref stdoutWrite);
            CloseOwned(ref stderrWrite);
            CloseOwned(ref stdinRead);
            CloseOwned(ref stdinWrite);
            if (!AssignProcessToJobObject(job, processHandle))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            bool inJob;
            if (!IsProcessInJob(processHandle, job, out inJob) || !inJob)
                throw new InvalidOperationException("Suspended child is not in the exact job.");
            var result = new MrieIrS1SuspendedChild(
                processHandle,
                threadHandle,
                stdoutRead,
                stderrRead,
                created.dwProcessId);
            processHandle = IntPtr.Zero;
            threadHandle = IntPtr.Zero;
            stdoutRead = IntPtr.Zero;
            stderrRead = IntPtr.Zero;
            return result;
        }
        catch
        {
            if (processCreated && processHandle != IntPtr.Zero)
                TerminateProcess(processHandle, 197);
            throw;
        }
        finally
        {
            Marshal.FreeHGlobal(environment);
            CloseOwned(ref stdinWrite);
            CloseOwned(ref stdinRead);
            CloseOwned(ref stderrWrite);
            CloseOwned(ref stderrRead);
            CloseOwned(ref stdoutWrite);
            CloseOwned(ref stdoutRead);
            CloseOwned(ref threadHandle);
            CloseOwned(ref processHandle);
        }
    }
}
'@

try {
    if ($Scenario -ceq "capacity_cap_plus_one") {
        $inventoryCapRejected = $false
        $retainedCapRejected = $false
        try {
            Assert-IrS1CapacityContract `
                -RequestedInventoryMembers ($capacityMaximumInventoryMembers + 1) `
                -ProspectiveRetainedIdentityMaximum $capacityCalculatedBrokerRetainedIdentityMax | Out-Null
        }
        catch { $inventoryCapRejected = $true }
        try {
            Assert-IrS1CapacityContract `
                -RequestedInventoryMembers $capacityMaximumInventoryMembers `
                -ProspectiveRetainedIdentityMaximum ($capacityRetainedIdentityCapPerProcess + 1) | Out-Null
        }
        catch { $retainedCapRejected = $true }
        if (-not $inventoryCapRejected -or -not $retainedCapRejected) {
            throw "The dual capacity-cap-plus-one fixture was not rejected before state acquisition."
        }
        throw "The dual capacity-cap-plus-one fixture was rejected before state/path/handle/file acquisition."
    }
    $capacityPreflight = Assert-IrS1CapacityContract `
        -RequestedInventoryMembers $capacityMaximumInventoryMembers `
        -ProspectiveRetainedIdentityMaximum $capacityCalculatedBrokerRetainedIdentityMax
    $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $principal = New-Object System.Security.Principal.WindowsPrincipal($identity)
        if ($principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
            throw "REHEARSE_TOOL coordinator execution must remain non-elevated."
        }
    }
    finally {
        $identity.Dispose()
    }

    $rootItem = Get-Item -LiteralPath $projectRoot -Force
    if (
        -not $rootItem.PSIsContainer -or
        ($rootItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        [System.IO.Path]::GetFullPath($rootItem.FullName) -cne $expectedRoot
    ) {
        throw "The MRIE project-root identity is invalid."
    }
    if (-not [System.IO.Directory]::Exists($reportsPath)) {
        throw "The pre-existing project-local reports directory is required."
    }
    Assert-NoReparseChain -Path $reportsPath -LeafIsFile $false | Out-Null
    Assert-NoReparseChain -Path $brokerPath -LeafIsFile $true | Out-Null
    $bootstrapEntries = @([System.IO.Directory]::GetFileSystemEntries($reportsPath) | Sort-Object)
    $env:TEMP = $reportsPath
    $env:TMP = $reportsPath
    $coordinatorStage = "BOOTSTRAP_RETAINED_TYPES"
    Add-Type -TypeDefinition $jobTypeSource -Language CSharp
    $postBootstrapEntries = @([System.IO.Directory]::GetFileSystemEntries($reportsPath) | Sort-Object)
    if ($null -ne (Compare-Object -ReferenceObject $bootstrapEntries -DifferenceObject $postBootstrapEntries)) {
        throw "The retained-handle bootstrap left an unexpected reports artifact."
    }
    $coordinatorPath = Join-Path $projectRoot "scripts\invoke_ir_r1_offline_verification.ps1"
    if ([System.IO.Path]::GetFullPath($PSCommandPath) -cne $coordinatorPath) {
        throw "The coordinator entry identity is invalid."
    }
    Add-RetainedPathIdentity -Path $projectRoot -Directory $true
    Add-RetainedPathIdentity -Path $reportsPath -Directory $true
    $coordinatorIdentity = Add-RetainedPathIdentity -Path $coordinatorPath -Directory $false -PassThru
    $brokerIdentity = Add-RetainedPathIdentity -Path $brokerPath -Directory $false -PassThru
    $brokerInterpreterIdentity = Add-RetainedPathIdentity -Path $brokerInterpreterPath -Directory $false -RequireSingleLink $false -PassThru
    $syntheticChildIdentity = Add-RetainedPathIdentity -Path $syntheticChildPath -Directory $false -RequireSingleLink $false -PassThru
    Assert-RetainedPathIdentities

    $governingIdentitySpecifications = @(
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "docs\adr\0012-ir-r1-offline-windows-egress-boundary.md"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "ADR_0012" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "tests\test_ir_s1_boundary_adversarial.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "ADVERSARIAL_TEST" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "config\base.yaml"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "BASE_CONFIGURATION" },
        [pscustomobject]@{ Identity = $brokerIdentity; Path = $brokerPath; PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "BROKER" },
        [pscustomobject]@{ Identity = $coordinatorIdentity; Path = $coordinatorPath; PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "COORDINATOR" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "docs\CURRENT_PHASE.md"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "CURRENT_PHASE" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "requirements.lock"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "DEPENDENCY_LOCK" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "src\mrie\doctor.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "DOCTOR" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "scripts\check.ps1"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "GATE" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "scripts\ir_r1_controller.ps1"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "LAUNCHER_CONTROLLER" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "scripts\ir_r1_run.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "LAUNCHER_PYTHON" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "docs\OPERATING_MODEL.md"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "OPERATING_MODEL" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "pyproject.toml"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "PROJECT_CONFIGURATION" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot ".venv\Scripts\python.exe"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "PROJECT_PYTHON_RUNTIME" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "docs\sources\IR_R1_RUNTIME_TRUST_BOUNDARY.md"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "RUNTIME_TRUST_BOUNDARY" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "scripts\security_check.ps1"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "SECURITY_GATE" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "config\sources\yfinance.v1.yaml"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "SOURCE_CONFIGURATION" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "docs\sources\YFINANCE_SOURCE_MAPPING_V1.md"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "SOURCE_MAPPING_DOCUMENT" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "tests\test_ir_s1_synthetic_gate.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "SYNTHETIC_GATE_TEST" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "tests\test_cli.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "TEST_CLI" },
        [pscustomobject]@{ Identity = $null; Path = (Join-Path $projectRoot "tests\test_doctor.py"); PathScope = "PROJECT_ROOT"; RequireSingleLink = $true; Role = "TEST_DOCTOR" },
        [pscustomobject]@{ Identity = $brokerInterpreterIdentity; Path = $brokerInterpreterPath; PathScope = "WINDOWS_ROOT"; RequireSingleLink = $false; Role = "WINDOWS_POWERSHELL_RUNTIME" }
    )
    $governingIdentities = @(
        foreach ($specification in $governingIdentitySpecifications) {
            New-GoverningIdentityRecord `
                -Role ([string]$specification.Role) `
                -Path ([string]$specification.Path) `
                -PathScope ([string]$specification.PathScope) `
                -Identity $specification.Identity `
                -RequireSingleLink ([bool]$specification.RequireSingleLink)
        }
    ) | Sort-Object -Property { [string]$_['role'] }
    $governingIdentityManifest = [ordered]@{
        identities = @($governingIdentities)
        schema = "mrie.ir_s1_governing_identity_manifest.v1"
    }
    $governingIdentityManifestSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value $governingIdentityManifest
    )
    Assert-RetainedPathIdentities
    $coordinatorStage = "PREPARE_BOUNDARY_BASE"
    if (-not [System.IO.Directory]::Exists($boundaryBase)) {
        [System.IO.Directory]::CreateDirectory($boundaryBase) | Out-Null
    }
    Assert-NoReparseChain -Path $boundaryBase -LeafIsFile $false | Out-Null
    Add-RetainedPathIdentity -Path $boundaryBase -Directory $true
    Assert-RetainedPathIdentities

    $recordContractManifest = Get-IrS1RecordContractManifest
    $recordContractBytes = ConvertTo-CanonicalBytes -Value $recordContractManifest
    $recordContractSha256 = Get-Sha256Hex -Bytes $recordContractBytes
    if (
        $recordContractBytes.Length -ne 10857 -or
        $recordContractSha256 -cne
            "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800"
    ) {
        throw "The expanded IR-S1 record-contract manifest identity is invalid."
    }
    $payload = [ordered]@{
        authorization_id = $RehearsalId
        broker_relative_path = "scripts/ir_r1_no_egress_broker.ps1"
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        child_identity_scheme = $childIdentityScheme
        command_descriptor_schema = $commandDescriptorSchema
        command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds
        command_deadline_policy = $commandDeadlinePolicy
        command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds
        coordinator_relative_path = "scripts/invoke_ir_r1_offline_verification.ps1"
        deadline_transition_permit_schema = $deadlineTransitionPermitSchema
        first_command_readiness_timeout_milliseconds = $firstCommandReadinessTimeoutMilliseconds
        governing_identities = @($governingIdentities)
        governing_identity_count = [int]$governingIdentities.Count
        governing_identity_manifest_sha256 = $governingIdentityManifestSha256
        mode = "REHEARSE_TOOL"
        job_reconciliation_timeout_milliseconds = $jobReconciliationTimeoutMilliseconds
        policy_backend = "PROJECT_LOCAL_FAKE"
        proof_class = "SYNTHETIC_ORCHESTRATION_ONLY"
        record_contract_count = [int]$recordContractManifest.records.Count
        record_contract_manifest_sha256 = $recordContractSha256
        record_contract_schema = "mrie.ir_s1_record_contract_manifest.v3"
        record_max_bytes = $maxRecordBytes
        scenario = $Scenario
        schema = "mrie.ir_s1_host_boundary_authorization_payload.v7"
    }
    $payloadSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $payload)
    $relativeStateRoot = "reports/ir-s1-boundary/$RehearsalId-$($payloadSha256.ToLowerInvariant())"
    $stateRoot = [System.IO.Path]::GetFullPath((Join-Path $projectRoot ($relativeStateRoot.Replace("/", "\"))))
    $coordinatorStage = "CREATE_STATE_ROOT"
    $stateCapacity = Assert-IrS1StateCapacity -ProspectiveStateRoot $stateRoot
    if ([System.IO.Directory]::Exists($stateRoot) -or [System.IO.File]::Exists($stateRoot)) {
        throw "The create-once rehearsal state root already exists."
    }
    [System.IO.Directory]::CreateDirectory($stateRoot) | Out-Null
    Assert-NoReparseChain -Path $stateRoot -LeafIsFile $false | Out-Null
    Add-RetainedPathIdentity -Path $stateRoot -Directory $true
    Assert-RetainedPathIdentities
    $authorization = [ordered]@{
        authorization_payload = $payload
        authorization_payload_sha256 = $payloadSha256
        schema = "mrie.ir_s1_host_boundary_authorization.v1"
        state_root_relative_path = $relativeStateRoot
    }
    $authorizationBytes = ConvertTo-CanonicalBytes -Value $authorization
    $authorizationEnvelopeSha256 = Get-Sha256Hex -Bytes $authorizationBytes
    $terminalSlotToken = (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_payload_sha256 = $payloadSha256
        slot_name = "terminal.json"
        token_schema = "mrie.ir_s1_output_slot_token.v1"
    }))).Substring(0, 32).ToLowerInvariant()
    $stopSlotToken = (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value ([ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_payload_sha256 = $payloadSha256
        slot_name = "stop-request.json"
        token_schema = "mrie.ir_s1_output_slot_token.v1"
    }))).Substring(0, 32).ToLowerInvariant()
    $ownsStateRoot = $true
    $coordinatorStage = "WRITE_BOOTSTRAP_RECORDS"
    Write-CreateOnceJson -Path (Join-Path $stateRoot "state-root-reservation.json") -Value ([ordered]@{
        authorization_payload_sha256 = $payloadSha256
        coordinator_pid = $PID
        schema = "mrie.ir_s1_state_root_reservation.v1"
    })
    Write-CreateOnceJson -Path (Join-Path $stateRoot "terminal-slot-claim.json") -Value ([ordered]@{
        authorization_payload_sha256 = $payloadSha256
        coordinator_pid = $PID
        owner = "BROKER"
        schema = "mrie.ir_s1_output_slot_claim.v1"
        slot_name = "terminal.json"
        slot_token = $terminalSlotToken
    })
    Write-CreateOnceJson -Path (Join-Path $stateRoot "stop-slot-claim.json") -Value ([ordered]@{
        authorization_payload_sha256 = $payloadSha256
        coordinator_pid = $PID
        owner = "COORDINATOR"
        schema = "mrie.ir_s1_output_slot_claim.v1"
        slot_name = "stop-request.json"
        slot_token = $stopSlotToken
    })
    Write-CreateOnceJson -Path (Join-Path $stateRoot "record-contracts.json") -Value $recordContractManifest

    $coordinatorStage = "RETAIN_SYNTHETIC_DESTINATION"
    $syntheticDestination = Join-Path $stateRoot "synthetic-destination"
    $temporaryDirectory = Join-Path $stateRoot "process-temp"
    [System.IO.Directory]::CreateDirectory($syntheticDestination) | Out-Null
    Assert-NoReparseChain -Path $syntheticDestination -LeafIsFile $false | Out-Null
    $syntheticDestinationIdentity = Add-RetainedPathIdentity `
        -Path $syntheticDestination `
        -Directory $true `
        -Deletable `
        -PassThru
    Assert-RetainedPathIdentities
    $coordinatorStage = "RETAIN_PROCESS_TEMP"
    [System.IO.Directory]::CreateDirectory($temporaryDirectory) | Out-Null
    Assert-NoReparseChain -Path $temporaryDirectory -LeafIsFile $false | Out-Null
    $temporaryDirectoryIdentity = Add-RetainedPathIdentity `
        -Path $temporaryDirectory `
        -Directory $true `
        -Deletable `
        -PassThru
    Assert-RetainedPathIdentities
    $env:TEMP = $temporaryDirectory
    $env:TMP = $temporaryDirectory
    $coordinatorStage = "WRITE_SYNTHETIC_FIXTURE"
    [System.IO.File]::WriteAllBytes(
        (Join-Path $syntheticDestination "fixture.bin"),
        [byte[]](70, 65, 75, 69)
    )

    $coordinatorStage = "WRITE_AUTHORIZATION_RECORDS"
    $authorizationRecord = $authorization
    if ($Scenario -eq "authorization_file_mismatch") {
        $authorizationRecord = [ordered]@{
            authorization_payload = $payload
            authorization_payload_sha256 = "0000000000000000000000000000000000000000000000000000000000000000"
            schema = "mrie.ir_s1_host_boundary_authorization.v1"
            state_root_relative_path = $relativeStateRoot
        }
    }
    Write-CreateOnceJson `
        -Path (Join-Path $stateRoot "authorization.json") `
        -Value $authorizationRecord
    $candidateIdentityManifestSha256 = if ($Scenario -eq "identity_manifest_mismatch") {
        "0000000000000000000000000000000000000000000000000000000000000000"
    }
    else {
        $governingIdentityManifestSha256
    }
    Write-CreateOnceJson -Path (Join-Path $stateRoot "candidate-identities.json") -Value ([ordered]@{
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = $RehearsalId
        authorization_payload_sha256 = $payloadSha256
        governing_identities = @($governingIdentities)
        governing_identity_count = [int]$governingIdentities.Count
        governing_identity_manifest_sha256 = $candidateIdentityManifestSha256
        schema = "mrie.ir_s1_candidate_identities.v2"
    })

    $coordinatorStage = "CREATE_COORDINATOR_JOB"
    $jobName = "Local\MRIE-IR-S1-$($payloadSha256.Substring(0, 24))"
    $jobHandle = [MrieIrS1CoordinatorJob]::Create($jobName)
    if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0) {
        throw "The newly created Job Object is not empty."
    }

    $self = [System.Diagnostics.Process]::GetCurrentProcess()
    try {
        $coordinatorStartTicks = $self.StartTime.ToUniversalTime().Ticks.ToString()
    }
    finally {
        $self.Dispose()
    }
    $request = [ordered]@{
        action = "ACTIVATE"
        authorization = $authorization
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        broker_relative_path = "scripts/ir_r1_no_egress_broker.ps1"
        coordinator_pid = $PID
        coordinator_start_ticks = $coordinatorStartTicks
        job_name = $jobName
        schema = "mrie.ir_s1_boundary_tool_request.v1"
        stop_slot_token = $stopSlotToken
        terminal_slot_token = $terminalSlotToken
    }
    $requestPath = Join-Path $stateRoot "request.json"
    Write-CreateOnceJson -Path $requestPath -Value $request

    if ($Scenario -eq "stale_state") {
        Write-CreateOnceJson -Path (Join-Path $stateRoot "unexpected-state.json") -Value ([ordered]@{
            injected = $true
            schema = "mrie.ir_s1_stale_state_fixture.v1"
        })
    }

    $coordinatorStage = "START_BROKER"
    $brokerStart = New-Object System.Diagnostics.ProcessStartInfo
    $brokerStart.FileName = $brokerInterpreterPath
    $brokerStart.Arguments = @(
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        (ConvertTo-CommandArgument -Value $brokerPath),
        "-Mode",
        "REHEARSE_TOOL",
        "-RequestPath",
        (ConvertTo-CommandArgument -Value $requestPath)
    ) -join " "
    $brokerStart.WorkingDirectory = $projectRoot
    $brokerStart.UseShellExecute = $false
    $brokerStart.CreateNoWindow = $true
    $brokerStart.RedirectStandardInput = $true
    $brokerStart.RedirectStandardOutput = $true
    $brokerStart.RedirectStandardError = $true
    $brokerStart.LoadUserProfile = $false
    $brokerStart.EnvironmentVariables.Clear()
    $brokerStart.EnvironmentVariables["SystemRoot"] = $env:SystemRoot
    $brokerStart.EnvironmentVariables["WINDIR"] = $env:WINDIR
    $brokerStart.EnvironmentVariables["TEMP"] = $temporaryDirectory
    $brokerStart.EnvironmentVariables["TMP"] = $temporaryDirectory
    $brokerStart.EnvironmentVariables["PSModulePath"] = Join-Path $PSHOME "Modules"
    $brokerProcess = New-Object System.Diagnostics.Process
    $brokerProcess.StartInfo = $brokerStart
    Assert-RetainedPathIdentities
    if (-not $brokerProcess.Start()) {
        throw "The exact broker entry path did not start."
    }
    $brokerProcess.StandardInput.Close()

    $coordinatorStage = "ORCHESTRATE_REHEARSAL"
    $barrierPath = Join-Path $stateRoot "barrier-ready.json"
    $terminalPath = Join-Path $stateRoot "terminal.json"
    $failurePath = Join-Path $stateRoot "failure.json"
    $cleanupReadyPath = Join-Path $stateRoot "broker-cleanup-ready.json"
    $observed = Wait-ForEvidence -Paths @(
        $barrierPath,
        $cleanupReadyPath,
        $terminalPath,
        $failurePath
    ) -TimeoutMilliseconds 12000
    if ($observed -eq "TIMEOUT" -or $observed -eq "BROKER_EXITED" -or $observed -ceq $failurePath) {
        throw "The fake broker did not establish a valid readiness or contained terminal state."
    }

    $usedLeaseNonces = New-Object 'System.Collections.Generic.HashSet[string]'
    if ($observed -ceq $barrierPath) {
        $barrier = Read-StrictJson -Path $barrierPath
        Assert-ExactProperties -Value $barrier -Expected @(
            "authorization_envelope_sha256",
            "authorization_id",
            "authorization_payload_sha256",
            "external_connectivity_probe_performed",
            "fake_backend_sha256",
            "job_active_processes",
            "job_name",
            "lease_sequence",
            "network_contact_attempted",
            "policy_backend",
            "revalidation_sequence",
            "rule_filter_fingerprint_sha256",
            "schema",
            "service_profile_fingerprint_sha256"
        ) -Label "barrier readiness"
        if (
            $barrier.schema -cne "mrie.ir_s1_fake_barrier_ready.v1" -or
            $barrier.authorization_id -cne $RehearsalId -or
            $barrier.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $barrier.authorization_payload_sha256 -cne $payloadSha256 -or
            $barrier.job_name -cne $jobName -or
            $barrier.job_active_processes -ne 0 -or
            $barrier.lease_sequence -ne 0 -or
            $barrier.policy_backend -cne "PROJECT_LOCAL_FAKE" -or
            $barrier.revalidation_sequence -ne 0 -or
            $barrier.fake_backend_sha256 -isnot [string] -or
            $barrier.fake_backend_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $barrier.rule_filter_fingerprint_sha256 -isnot [string] -or
            $barrier.rule_filter_fingerprint_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $barrier.service_profile_fingerprint_sha256 -isnot [string] -or
            $barrier.service_profile_fingerprint_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $barrier.external_connectivity_probe_performed -ne $false -or
            $barrier.network_contact_attempted -ne $false -or
            [MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0
        ) {
            throw "The fake broker readiness contract is invalid."
        }

        $barrierBackendSha256 = [string]$barrier.fake_backend_sha256
        $barrierRuleFilterFingerprintSha256 = [string]$barrier.rule_filter_fingerprint_sha256
        $barrierServiceProfileFingerprintSha256 = [string]$barrier.service_profile_fingerprint_sha256
        $lastLeaseRevalidationSequence = 0
        if ($Scenario -eq "parent_death_after_barrier") {
            while ($true) {
                Start-Sleep -Milliseconds 100
            }
        }
        $commandCount = if ($Scenario -in @(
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
        $nextDeadlinePredecessorTimeoutObserved = $false
        for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {
            Assert-RetainedPathIdentities
            $suffix = $ordinal.ToString("0000")
            $longRunning = $Scenario -in @(
                "rule_drift",
                "filter_drift",
                "service_drift",
                "profile_drift",
                "continuous_rule_drift",
                "continuous_filter_drift",
                "continuous_service_drift",
                "continuous_profile_drift",
                "monitor_overrun",
                "command_timeout",
                "posttermination_observation_failure",
                "hung_ordinary_command",
                "fast_schedule_capacity_boundary",
                "batch_flush_deadline_crossing",
                "parent_death",
                "consumed_record_mismatch",
                "cleanup_while_active"
            )
            $program = if ($Scenario -eq "monitor_overrun") {
                "[System.Threading.Thread]::Sleep(8000)"
            }
            elseif ($longRunning) {
                "[System.Threading.Thread]::Sleep(30000)"
            }
            else {
                "[System.Threading.Thread]::Sleep(1500)"
            }
            $arguments = @("-NoLogo", "-NoProfile", "-NonInteractive", "-Command", $program)
            $commandProfileId = if ($Scenario -eq "monitor_overrun") {
                "WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"
            }
            elseif ($longRunning) {
                "WINDOWS_POWERSHELL_LONG_30000MS_V1"
            }
            else {
                "WINDOWS_POWERSHELL_SHORT_1500MS_V1"
            }
            $commandDescriptor = New-IrS1CommandDescriptor `
                -CommandOrdinal $ordinal `
                -ExecutablePath $syntheticChildPath `
                -Arguments $arguments `
                -WorkingDirectory $projectRoot `
                -CommandProfileId $commandProfileId
            $commandDescriptorSha256 = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $commandDescriptor)
            $currentChild = [MrieIrS1CoordinatorJob]::CreateSuspendedChild(
                $jobHandle,
                $syntheticChildPath,
                $arguments,
                $projectRoot,
                $env:SystemRoot,
                $temporaryDirectory
            )
            if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 1) {
                throw "The suspended child is not the sole active job process."
            }
            $publishedDescriptor = $commandDescriptor
            if ($Scenario -ceq "command_descriptor_mutation") {
                $publishedDescriptor = [ordered]@{}
                foreach ($descriptorKey in @($commandDescriptor.Keys)) {
                    $publishedDescriptor[[string]$descriptorKey] = $commandDescriptor[$descriptorKey]
                }
                $publishedDescriptor.arguments = @($arguments[0..3]) + @("[System.Threading.Thread]::Sleep(1501)")
            }
            $publishedProcessId = [int]$currentChild.ProcessId
            $publishedCreationFileTimeUtc = [string]$currentChild.ProcessCreationFileTimeUtc
            $publishedImagePath = [string]$currentChild.ProcessImagePath
            if ($Scenario -ceq "child_identity_replay" -and $ordinal -eq 1) {
                $firstChildReplayIdentity = [ordered]@{
                    process_id = $publishedProcessId
                    process_creation_filetime_utc = $publishedCreationFileTimeUtc
                    process_image_path = $publishedImagePath
                }
            }
            elseif ($Scenario -ceq "child_identity_replay" -and $ordinal -eq 2) {
                $publishedProcessId = [int]$firstChildReplayIdentity.process_id
                $publishedCreationFileTimeUtc = [string]$firstChildReplayIdentity.process_creation_filetime_utc
                $publishedImagePath = [string]$firstChildReplayIdentity.process_image_path
            }
            Write-CreateOnceJson -Path (Join-Path $stateRoot "child-ready-$suffix.json") -Value ([ordered]@{
                authorization_payload_sha256 = $payloadSha256
                command_descriptor = $publishedDescriptor
                command_descriptor_sha256 = $commandDescriptorSha256
                command_ordinal = $ordinal
                job_membership_verified = $true
                process_creation_filetime_utc = $publishedCreationFileTimeUtc
                process_id = $publishedProcessId
                process_image_path = $publishedImagePath
                schema = "mrie.ir_s1_suspended_child.v2"
                sole_job_member_verified = $true
                suspended = $true
                suspended_state_verified = $true
            })
            $childReadyPath = Join-Path $stateRoot "child-ready-$suffix.json"
            $childReadyIdentity = Add-RetainedPathIdentity -Path $childReadyPath -Directory $false -PassThru
            $childReadySha256 = Get-Sha256Hex -Bytes ($childReadyIdentity.ReadAllBytes($maxRecordBytes))

            $leasePath = Join-Path $stateRoot "start-lease-$suffix.json"
            $predecessorTimeoutPath = Join-Path $stateRoot "command-timeout-observed-0001.json"
            $leaseWaitPaths = if (
                $Scenario -ceq "next_deadline_transition_pause" -and
                $ordinal -eq 2
            ) {
                @($predecessorTimeoutPath, $leasePath, $terminalPath, $failurePath)
            }
            else {
                @($leasePath, $terminalPath, $failurePath)
            }
            $observed = Wait-ForEvidence `
                -Paths $leaseWaitPaths `
                -TimeoutMilliseconds $firstCommandReadinessTimeoutMilliseconds
            if (
                $Scenario -ceq "next_deadline_transition_pause" -and
                $ordinal -eq 2 -and
                $observed -ceq $predecessorTimeoutPath
            ) {
                $predecessorTimeout = Read-StrictJson -Path $predecessorTimeoutPath
                if (
                    $predecessorTimeout.schema -cne "mrie.ir_s1_command_timeout_observed.v5" -or
                    $predecessorTimeout.command_ordinal -ne 1 -or
                    $predecessorTimeout.precedence_stage -cne
                        "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE_FINAL_ADJACENT_CONSUMPTION"
                ) { throw "The predecessor timeout alternate is invalid." }
                foreach ($absentSecondCommandName in @(
                    "command-deadline-0002.json",
                    "prestart-revalidation-0002.json",
                    "start-lease-0002.json",
                    "lease-consumed-0002.json",
                    "child-running-0002.json",
                    "command-output-0002.json",
                    "command-complete-0002.json"
                )) {
                    if ([System.IO.File]::Exists((Join-Path $stateRoot $absentSecondCommandName))) {
                        throw "The predecessor timeout admitted forbidden command-2 evidence."
                    }
                }
                $nextDeadlinePredecessorTimeoutObserved = $true
                break
            }
            if ($observed -cne $leasePath) {
                throw "A fresh start lease was not issued."
            }
            if ($Scenario -eq "parent_death_after_lease") {
                while ($true) {
                    Start-Sleep -Milliseconds 100
                }
            }
            $leaseIdentity = Add-RetainedPathIdentity `
                -Path $leasePath `
                -Directory $false `
                -PassThru
            $leaseBytes = $leaseIdentity.ReadAllBytes($maxRecordBytes)
            $leaseSha256 = Get-Sha256Hex -Bytes $leaseBytes
            $lease = Read-StrictJson -Path $leasePath -Identity $leaseIdentity
            $deadlinePath = Join-Path $stateRoot "command-deadline-$suffix.json"
            $deadlineIdentity = Add-RetainedPathIdentity `
                -Path $deadlinePath `
                -Directory $false `
                -PassThru
            $deadlineBytes = $deadlineIdentity.ReadAllBytes($maxRecordBytes)
            $deadlineSha256 = Get-Sha256Hex -Bytes $deadlineBytes
            $deadline = Read-StrictJson -Path $deadlinePath -Identity $deadlineIdentity
            Assert-ExactProperties -Value $deadline -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "capacity_contract_sha256",
                "child_process_creation_filetime_utc",
                "child_process_id",
                "child_process_image_path",
                "child_ready_sha256",
                "command_binding_sha256",
                "command_deadline_duration_milliseconds",
                "command_deadline_policy",
                "command_maximum_duration_milliseconds",
                "command_ordinal",
                "command_descriptor_sha256",
                "deadline_monotonic_ticks",
                "duration_ticks",
                "issued_monotonic_ticks",
                "monotonic_frequency",
                "predecessor_checked_monotonic_ticks",
                "predecessor_command_complete_sha256",
                "predecessor_command_deadline_sha256",
                "predecessor_command_ordinal",
                "predecessor_command_output_sha256",
                "predecessor_gate_sequence",
                "predecessor_lease_consumed_sha256",
                "predecessor_start_lease_sha256",
                "predecessor_transition_binding_sha256",
                "scenario",
                "schema"
            ) -Label "command deadline"
            $deadlineIssued = 0L
            $deadlineDurationTicks = 0L
            $deadlineTicks = 0L
            $deadlineFrequency = 0L
            $expectedDeadlineDurationTicks = ConvertTo-CheckedMonotonicTicks `
                -Milliseconds $commandDeadlineDurationMilliseconds
            if (
                $deadline.schema -cne "mrie.ir_s1_command_deadline.v5" -or
                $deadline.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
                $deadline.authorization_id -cne $RehearsalId -or
                $deadline.authorization_payload_sha256 -cne $payloadSha256 -or
                $deadline.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
                $deadline.command_deadline_duration_milliseconds -ne $commandDeadlineDurationMilliseconds -or
                $deadline.command_deadline_policy -cne $commandDeadlinePolicy -or
                $deadline.command_maximum_duration_milliseconds -ne $commandMaximumDurationMilliseconds -or
                $deadline.command_ordinal -ne $ordinal -or
                $deadline.command_descriptor_sha256 -cne $commandDescriptorSha256 -or
                $deadline.child_ready_sha256 -cne $childReadySha256 -or
                $deadline.child_process_id -ne [int]$currentChild.ProcessId -or
                $deadline.child_process_creation_filetime_utc -cne [string]$currentChild.ProcessCreationFileTimeUtc -or
                $deadline.child_process_image_path -cne [string]$currentChild.ProcessImagePath -or
                $deadline.command_binding_sha256 -isnot [string] -or
                $deadline.command_binding_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $deadline.scenario -cne $Scenario -or
                -not [Int64]::TryParse([string]$deadline.issued_monotonic_ticks, [ref]$deadlineIssued) -or
                -not [Int64]::TryParse([string]$deadline.duration_ticks, [ref]$deadlineDurationTicks) -or
                -not [Int64]::TryParse([string]$deadline.deadline_monotonic_ticks, [ref]$deadlineTicks) -or
                -not [Int64]::TryParse([string]$deadline.monotonic_frequency, [ref]$deadlineFrequency) -or
                $deadlineIssued -le 0 -or
                $deadlineDurationTicks -ne $expectedDeadlineDurationTicks -or
                $deadlineFrequency -ne [System.Diagnostics.Stopwatch]::Frequency -or
                $deadlineTicks -ne (Add-CheckedMonotonicTicks `
                    -StartTicks $deadlineIssued `
                    -DurationTicks $deadlineDurationTicks)
            ) {
                throw "The authorization-bound command deadline is invalid."
            }
            if ($ordinal -eq 1) {
                if (
                    $deadline.predecessor_checked_monotonic_ticks -cne "NONE" -or
                    $deadline.predecessor_command_complete_sha256 -cne "NONE" -or
                    $deadline.predecessor_command_deadline_sha256 -cne "NONE" -or
                    $deadline.predecessor_command_ordinal -ne 0 -or
                    $deadline.predecessor_command_output_sha256 -cne "NONE" -or
                    $deadline.predecessor_gate_sequence -ne 0 -or
                    $deadline.predecessor_lease_consumed_sha256 -cne "NONE" -or
                    $deadline.predecessor_start_lease_sha256 -cne "NONE" -or
                    $deadline.predecessor_transition_binding_sha256 -cne "NONE"
                ) { throw "The first command deadline contains predecessor evidence." }
            }
            else {
                $predecessorOrdinal = $ordinal - 1
                $predecessorSuffix = $predecessorOrdinal.ToString("0000")
                $predecessorPaths = [ordered]@{
                    deadline = Join-Path $stateRoot "command-deadline-$predecessorSuffix.json"
                    start_lease = Join-Path $stateRoot "start-lease-$predecessorSuffix.json"
                    lease_consumed = Join-Path $stateRoot "lease-consumed-$predecessorSuffix.json"
                    command_output = Join-Path $stateRoot "command-output-$predecessorSuffix.json"
                    command_complete = Join-Path $stateRoot "command-complete-$predecessorSuffix.json"
                }
                $predecessorRecords = @{}
                $predecessorHashes = @{}
                foreach ($predecessorName in $predecessorPaths.Keys) {
                    $predecessorPath = [string]$predecessorPaths[$predecessorName]
                    $predecessorIdentity = Add-RetainedPathIdentity `
                        -Path $predecessorPath `
                        -Directory $false `
                        -PassThru
                    $predecessorRecords[$predecessorName] = Read-StrictJson `
                        -Path $predecessorPath `
                        -Identity $predecessorIdentity
                    $predecessorHashes[$predecessorName] = Get-Sha256Hex -Bytes (
                        $predecessorIdentity.ReadAllBytes($maxRecordBytes)
                    )
                    if ($predecessorRecords[$predecessorName].command_ordinal -ne $predecessorOrdinal) {
                        throw "A deadline predecessor has the wrong command ordinal."
                    }
                }
                $predecessorCheckedTicks = 0L
                $expectedPredecessorTransitionBindingSha256 = Get-Sha256Hex -Bytes (
                    ConvertTo-CanonicalBytes -Value ([ordered]@{
                        child_process_creation_filetime_utc = [string]$predecessorRecords.deadline.child_process_creation_filetime_utc
                        child_process_id = [int]$predecessorRecords.deadline.child_process_id
                        child_process_image_path = [string]$predecessorRecords.deadline.child_process_image_path
                        child_ready_sha256 = [string]$predecessorRecords.deadline.child_ready_sha256
                        command_complete_sha256 = [string]$predecessorHashes.command_complete
                        command_binding_sha256 = [string]$predecessorRecords.deadline.command_binding_sha256
                        command_descriptor_sha256 = [string]$predecessorRecords.deadline.command_descriptor_sha256
                        command_output_sha256 = [string]$predecessorHashes.command_output
                        command_ordinal = $predecessorOrdinal
                        deadline_sha256 = [string]$predecessorHashes.deadline
                        gate_sequence = [int]$deadline.predecessor_gate_sequence
                        lease_binding_state = "CONSUMED"
                        lease_consumed_sha256 = [string]$predecessorHashes.lease_consumed
                        lease_sha256 = [string]$predecessorHashes.start_lease
                        next_command_binding_sha256 = [string]$deadline.command_binding_sha256
                        stage = "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE"
                        transition = "ISSUE_NEXT_COMMAND_DEADLINE"
                    })
                )
                if (
                    $deadline.predecessor_command_ordinal -ne $predecessorOrdinal -or
                    -not [Int64]::TryParse(
                        [string]$deadline.predecessor_checked_monotonic_ticks,
                        [ref]$predecessorCheckedTicks
                    ) -or
                    $predecessorCheckedTicks -le 0 -or
                    $predecessorCheckedTicks -ge $deadlineIssued -or
                    (
                        $deadline.predecessor_gate_sequence -isnot [int] -and
                        $deadline.predecessor_gate_sequence -isnot [long]
                    ) -or
                    $deadline.predecessor_gate_sequence -le 0 -or
                    $deadline.predecessor_command_deadline_sha256 -cne [string]$predecessorHashes.deadline -or
                    $deadline.predecessor_start_lease_sha256 -cne [string]$predecessorHashes.start_lease -or
                    $deadline.predecessor_lease_consumed_sha256 -cne [string]$predecessorHashes.lease_consumed -or
                    $deadline.predecessor_command_output_sha256 -cne [string]$predecessorHashes.command_output -or
                    $deadline.predecessor_command_complete_sha256 -cne [string]$predecessorHashes.command_complete -or
                    $deadline.predecessor_transition_binding_sha256 -cne $expectedPredecessorTransitionBindingSha256
                ) { throw "The next command deadline predecessor chain is invalid." }
            }
            $expectedRevalidationSequence = $lastLeaseRevalidationSequence + 1
            $prestartPath = Join-Path $stateRoot "prestart-revalidation-$suffix.json"
            $prestartIdentity = Add-RetainedPathIdentity `
                -Path $prestartPath `
                -Directory $false `
                -PassThru
            $prestartBytes = $prestartIdentity.ReadAllBytes($maxRecordBytes)
            $prestartSha256 = Get-Sha256Hex -Bytes $prestartBytes
            $prestart = Read-StrictJson -Path $prestartPath -Identity $prestartIdentity
            Assert-ExactProperties -Value $prestart -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "expected_fake_backend_sha256",
                "expected_rule_filter_fingerprint_sha256",
                "expected_service_profile_fingerprint_sha256",
                "observed_fake_backend_sha256",
                "observed_rule_filter_fingerprint_sha256",
                "observed_service_profile_fingerprint_sha256",
                "revalidation_sequence",
                "schema",
                "state"
            ) -Label "prestart revalidation"
            $prestartBindingValid = (
                $prestart.schema -ceq "mrie.ir_s1_fake_prestart_revalidation.v1" -and
                $prestart.authorization_id -ceq $RehearsalId -and
                $prestart.authorization_envelope_sha256 -ceq $authorizationEnvelopeSha256 -and
                $prestart.authorization_payload_sha256 -ceq $payloadSha256 -and
                $prestart.expected_fake_backend_sha256 -ceq $barrierBackendSha256 -and
                $prestart.observed_fake_backend_sha256 -ceq $barrierBackendSha256 -and
                $prestart.expected_rule_filter_fingerprint_sha256 -ceq $barrierRuleFilterFingerprintSha256 -and
                $prestart.observed_rule_filter_fingerprint_sha256 -ceq $barrierRuleFilterFingerprintSha256 -and
                $prestart.expected_service_profile_fingerprint_sha256 -ceq $barrierServiceProfileFingerprintSha256 -and
                $prestart.observed_service_profile_fingerprint_sha256 -ceq $barrierServiceProfileFingerprintSha256 -and
                $prestart.state -ceq "MATCH"
            )
            $prestartSequenceValid = (
                $prestart.revalidation_sequence -is [int] -and
                $prestart.revalidation_sequence -eq $expectedRevalidationSequence -and
                $prestart.revalidation_sequence -eq $ordinal
            )
            Assert-ExactProperties -Value $lease -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "child_ready_sha256",
                "command_binding_sha256",
                "command_deadline_duration_milliseconds",
                "command_deadline_monotonic_ticks",
                "command_deadline_policy",
                "command_deadline_sha256",
                "command_maximum_duration_milliseconds",
                "command_ordinal",
                "command_descriptor_sha256",
                "expires_monotonic_ticks",
                "expected_fake_backend_sha256",
                "issued_monotonic_ticks",
                "job_name",
                "lease_nonce",
                "monotonic_frequency",
                "observed_fake_backend_sha256",
                "prestart_revalidation_sha256",
                "process_id",
                "process_creation_filetime_utc",
                "process_image_path",
                "revalidation_sequence",
                "rule_filter_fingerprint_sha256",
                "schema",
                "sequence",
                "service_profile_fingerprint_sha256"
            ) -Label "start lease"
            $leaseValid = $true
            $leaseRejectionReason = "BINDING_INVALID"
            if (
                $lease.schema -cne "mrie.ir_s1_start_lease.v3" -or
                $lease.authorization_id -cne $RehearsalId -or
                $lease.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
                $lease.authorization_payload_sha256 -cne $payloadSha256 -or
                $lease.command_deadline_duration_milliseconds -ne $commandDeadlineDurationMilliseconds -or
                $lease.command_deadline_monotonic_ticks -cne $deadlineTicks.ToString() -or
                $lease.command_deadline_policy -cne $commandDeadlinePolicy -or
                $lease.command_deadline_sha256 -cne $deadlineSha256 -or
                $lease.command_maximum_duration_milliseconds -ne $commandMaximumDurationMilliseconds -or
                $lease.command_ordinal -ne $ordinal -or
                $lease.job_name -cne $jobName -or
                $lease.command_descriptor_sha256 -cne $commandDescriptorSha256 -or
                $lease.child_ready_sha256 -cne $childReadySha256 -or
                $lease.process_id -ne [int]$currentChild.ProcessId -or
                $lease.process_creation_filetime_utc -cne [string]$currentChild.ProcessCreationFileTimeUtc -or
                $lease.process_image_path -cne [string]$currentChild.ProcessImagePath -or
                $lease.command_binding_sha256 -cne [string]$deadline.command_binding_sha256
            ) {
                $leaseValid = $false
            }
            elseif (
                -not $prestartBindingValid -or
                $lease.prestart_revalidation_sha256 -cne $prestartSha256 -or
                $lease.expected_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.observed_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.rule_filter_fingerprint_sha256 -cne $barrierRuleFilterFingerprintSha256 -or
                $lease.service_profile_fingerprint_sha256 -cne $barrierServiceProfileFingerprintSha256
            ) {
                $leaseValid = $false
                $leaseRejectionReason = "FINGERPRINT_MISMATCH"
            }
            elseif (
                -not $prestartSequenceValid -or
                $lease.revalidation_sequence -isnot [int] -or
                $lease.revalidation_sequence -ne $expectedRevalidationSequence -or
                $lease.revalidation_sequence -ne $ordinal
            ) {
                $leaseValid = $false
                $leaseRejectionReason = "REVALIDATION_SEQUENCE_INVALID"
            }
            elseif ($lease.lease_nonce -isnot [string] -or $lease.lease_nonce -cnotmatch "^lease-[a-f0-9]{24}-[0-9]{4}$") {
                $leaseValid = $false
                $leaseRejectionReason = "NONCE_INVALID"
            }
            elseif ($usedLeaseNonces.Contains([string]$lease.lease_nonce)) {
                $leaseValid = $false
                $leaseRejectionReason = "NONCE_REPLAYED"
            }
            elseif ($lease.sequence -isnot [int] -or $lease.sequence -ne $ordinal) {
                $leaseValid = $false
                $leaseRejectionReason = "LEASE_SEQUENCE_INVALID"
            }
            $issued = 0L
            $frequency = 0L
            $expiry = 0L
            if (
                -not [Int64]::TryParse([string]$lease.issued_monotonic_ticks, [ref]$issued) -or
                -not [Int64]::TryParse([string]$lease.monotonic_frequency, [ref]$frequency) -or
                -not [Int64]::TryParse([string]$lease.expires_monotonic_ticks, [ref]$expiry) -or
                $issued -le 0 -or
                $frequency -ne [System.Diagnostics.Stopwatch]::Frequency -or
                $expiry -gt ($issued + (5 * $frequency))
            ) {
                $leaseValid = $false
                $leaseRejectionReason = "EXPIRY_INVALID"
            }
            elseif ($expiry -le [System.Diagnostics.Stopwatch]::GetTimestamp()) {
                $leaseValid = $false
                $leaseRejectionReason = "STALE"
            }
            if (-not $leaseValid) {
                Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-rejected-$suffix.json") -Value ([ordered]@{
                    command_ordinal = $ordinal
                    reason = $leaseRejectionReason
                    schema = "mrie.ir_s1_start_lease_rejection.v1"
                })
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
                $currentChild.Wait(5000) | Out-Null
                $currentChild.Dispose()
                $currentChild = $null
                break
            }

            Assert-RetainedPathIdentities
            $leaseIdentity.Revalidate()
            $deadlineIdentity.Revalidate()
            if (
                [MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 1 -or
                $expiry -le [System.Diagnostics.Stopwatch]::GetTimestamp() -or
                $deadlineTicks -le [System.Diagnostics.Stopwatch]::GetTimestamp() -or
                $lease.revalidation_sequence -ne ($lastLeaseRevalidationSequence + 1) -or
                $lease.prestart_revalidation_sha256 -cne $prestartSha256 -or
                $lease.expected_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.observed_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.rule_filter_fingerprint_sha256 -cne $barrierRuleFilterFingerprintSha256 -or
                $lease.service_profile_fingerprint_sha256 -cne $barrierServiceProfileFingerprintSha256
            ) {
                Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-rejected-$suffix.json") -Value ([ordered]@{
                    command_ordinal = $ordinal
                    reason = "PRE_RESUME_REVALIDATION_FAILED"
                    schema = "mrie.ir_s1_start_lease_rejection.v1"
                })
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
                $currentChild.Wait(5000) | Out-Null
                $currentChild.Dispose()
                $currentChild = $null
                break
            }
            if (-not $usedLeaseNonces.Add([string]$lease.lease_nonce)) {
                throw "A validated start-lease nonce could not be consumed once."
            }
            if ($Scenario -eq "final_boundary_expiry") {
                while ($expiry -gt [System.Diagnostics.Stopwatch]::GetTimestamp()) {
                    Start-Sleep -Milliseconds 10
                }
            }
            Assert-RetainedPathIdentities
            $leaseIdentity.Revalidate()
            $deadlineIdentity.Revalidate()
            if (
                [MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 1 -or
                $expiry -le [System.Diagnostics.Stopwatch]::GetTimestamp() -or
                $deadlineTicks -le [System.Diagnostics.Stopwatch]::GetTimestamp() -or
                $lease.revalidation_sequence -ne ($lastLeaseRevalidationSequence + 1) -or
                $lease.prestart_revalidation_sha256 -cne $prestartSha256 -or
                $lease.expected_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.observed_fake_backend_sha256 -cne $barrierBackendSha256 -or
                $lease.rule_filter_fingerprint_sha256 -cne $barrierRuleFilterFingerprintSha256 -or
                $lease.service_profile_fingerprint_sha256 -cne $barrierServiceProfileFingerprintSha256
            ) {
                $finalRejectionReason = if (
                    $expiry -le [System.Diagnostics.Stopwatch]::GetTimestamp()
                ) {
                    "STALE_BEFORE_RESUME"
                }
                elseif ($deadlineTicks -le [System.Diagnostics.Stopwatch]::GetTimestamp()) {
                    "COMMAND_DEADLINE_EXPIRED_BEFORE_RESUME"
                }
                else {
                    "LEASE_DRIFTED_BEFORE_RESUME"
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-rejected-$suffix.json") -Value ([ordered]@{
                    command_ordinal = $ordinal
                    reason = $finalRejectionReason
                    schema = "mrie.ir_s1_start_lease_rejection.v1"
                })
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
                $currentChild.Wait(5000) | Out-Null
                $currentChild.Dispose()
                $currentChild = $null
                break
            }
            $beforeLeaseConsumptionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if (
                $beforeLeaseConsumptionTicks -ge $expiry -or
                $beforeLeaseConsumptionTicks -ge $deadlineTicks
            ) {
                $preConsumptionRejectionReason = if ($beforeLeaseConsumptionTicks -ge $expiry) {
                    "STALE_BEFORE_RESUME"
                }
                else {
                    "COMMAND_DEADLINE_EXPIRED_BEFORE_RESUME"
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-rejected-$suffix.json") -Value ([ordered]@{
                    command_ordinal = $ordinal
                    reason = $preConsumptionRejectionReason
                    schema = "mrie.ir_s1_start_lease_rejection.v1"
                })
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
                $currentChild.Wait(5000) | Out-Null
                $currentChild.Dispose()
                $currentChild = $null
                break
            }
            $lastLeaseRevalidationSequence = [int]$lease.revalidation_sequence
            $consumedLeaseSha256 = if ($Scenario -eq "consumed_record_mismatch") {
                "0000000000000000000000000000000000000000000000000000000000000000"
            }
            else {
                $leaseSha256
            }
            Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-consumed-$suffix.json") -Value ([ordered]@{
                authorization_envelope_sha256 = $authorizationEnvelopeSha256
                authorization_id = $RehearsalId
                authorization_payload_sha256 = $payloadSha256
                command_binding_sha256 = [string]$deadline.command_binding_sha256
                command_descriptor_sha256 = $commandDescriptorSha256
                command_ordinal = $ordinal
                lease_nonce = [string]$lease.lease_nonce
                lease_sha256 = $consumedLeaseSha256
                revalidation_sequence = [int]$lease.revalidation_sequence
                schema = "mrie.ir_s1_start_lease_consumed.v2"
                sequence = [int]$lease.sequence
            })
            $immediatePreResumeTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if (
                $immediatePreResumeTicks -ge $expiry -or
                $immediatePreResumeTicks -ge $deadlineTicks
            ) {
                $immediateRejectionReason = if ($immediatePreResumeTicks -ge $expiry) {
                    "STALE_BEFORE_RESUME"
                }
                else {
                    "COMMAND_DEADLINE_EXPIRED_BEFORE_RESUME"
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "lease-rejected-$suffix.json") -Value ([ordered]@{
                    command_ordinal = $ordinal
                    reason = $immediateRejectionReason
                    schema = "mrie.ir_s1_start_lease_rejection.v1"
                })
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
                $currentChild.Wait(5000) | Out-Null
                $currentChild.Dispose()
                $currentChild = $null
                break
            }
            $currentChild.Resume()
            Write-CreateOnceJson -Path (Join-Path $stateRoot "child-running-$suffix.json") -Value ([ordered]@{
                command_binding_sha256 = [string]$deadline.command_binding_sha256
                command_descriptor_sha256 = $commandDescriptorSha256
                command_ordinal = $ordinal
                process_creation_filetime_utc = [string]$currentChild.ProcessCreationFileTimeUtc
                process_id = [int]$currentChild.ProcessId
                process_image_path = [string]$currentChild.ProcessImagePath
                schema = "mrie.ir_s1_child_running.v2"
                start_lease_consumed = $true
            })

            if ($Scenario -eq "parent_death") {
                while ($true) {
                    Start-Sleep -Milliseconds 100
                }
            }
            if ($longRunning) {
                if (-not $currentChild.Wait(15000)) {
                    throw "The broker did not terminate the fault-injection child."
                }
            }
            else {
                if (-not $currentChild.Wait(5000)) {
                    throw "The deterministic synthetic child timed out."
                }
            }
            $completionObservedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            $deadlineExpiredAtCompletion = $completionObservedTicks -ge $deadlineTicks
            $childExitCode = [long]$currentChild.ExitCode()
            $capturedOutput = $currentChild.ReadCaptured(8192)
            $stdoutBytes = [byte[]]$capturedOutput.Stdout
            $stderrBytes = [byte[]]$capturedOutput.Stderr
            $stdoutSha256 = Get-Sha256Hex -Bytes $stdoutBytes
            $stderrSha256 = Get-Sha256Hex -Bytes $stderrBytes
            $monitorOverrunTerminationObserved = (
                $Scenario -ceq "monitor_overrun" -and
                $longRunning -and
                $ordinal -eq 1 -and
                $childExitCode -eq 409 -and
                $completionObservedTicks -gt [long]$deadline.issued_monotonic_ticks -and
                $stdoutBytes.Length -eq 0 -and
                $stderrBytes.Length -eq 0
            )
            if ($Scenario -ceq "monitor_overrun" -and -not $monitorOverrunTerminationObserved) {
                throw "The monitor-overrun child did not preserve its exact termination contract."
            }
            $commandOutputPublished = $false
            if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved) {
                $outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($outputAdmissionTicks -lt $deadlineTicks) {
                    Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json") -Value ([ordered]@{
                        admitted_monotonic_ticks = $outputAdmissionTicks.ToString()
                        authorization_envelope_sha256 = $authorizationEnvelopeSha256
                        authorization_id = $RehearsalId
                        authorization_payload_sha256 = $payloadSha256
                        command_deadline_monotonic_ticks = $deadlineTicks.ToString()
                        command_deadline_sha256 = $deadlineSha256
                        command_binding_sha256 = [string]$deadline.command_binding_sha256
                        command_descriptor_sha256 = $commandDescriptorSha256
                        command_ordinal = $ordinal
                        deadline_expired = $false
                        exit_code = $childExitCode
                        schema = "mrie.ir_s1_bounded_command_output.v3"
                        stderr_byte_count = $stderrBytes.Length
                        stderr_sha256 = $stderrSha256
                        stdout_byte_count = $stdoutBytes.Length
                        stdout_sha256 = $stdoutSha256
                    })
                    $commandOutputPublished = $true
                }
                else {
                    $deadlineExpiredAtCompletion = $true
                }
            }
            $currentChild.Dispose()
            $currentChild = $null
            $zeroWatch = [System.Diagnostics.Stopwatch]::StartNew()
            while ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0 -and $zeroWatch.ElapsedMilliseconds -lt 5000) {
                Start-Sleep -Milliseconds 20
            }
            if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0) {
                throw "The Job Object did not reconcile between commands."
            }
            $decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
            if ($deadlineExpiredAtCompletion -or $decisionAdmissionTicks -ge $deadlineTicks) {
                $deadlineExpiredAtCompletion = $true
                break
            }
            if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved) {
                throw "The bounded child output was not preserved before completion handling."
            }
            if (-not $longRunning -and $childExitCode -ne 0) {
                throw "The deterministic synthetic child failed."
            }
            if (
                ($stdoutBytes.Length -ne 0 -or $stderrBytes.Length -ne 0)
            ) {
                throw "The deterministic synthetic child emitted unexpected output."
            }
            if (-not $longRunning -or $Scenario -ceq "fast_schedule_capacity_boundary") {
                $completeAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
                if ($completeAdmissionTicks -ge $deadlineTicks) {
                    $deadlineExpiredAtCompletion = $true
                    break
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "command-complete-$suffix.json") -Value ([ordered]@{
                    active_processes = 0
                    admitted_monotonic_ticks = $completeAdmissionTicks.ToString()
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = $RehearsalId
                    authorization_payload_sha256 = $payloadSha256
                    command_deadline_monotonic_ticks = $deadlineTicks.ToString()
                    command_deadline_sha256 = $deadlineSha256
                    command_binding_sha256 = [string]$deadline.command_binding_sha256
                    command_descriptor_sha256 = $commandDescriptorSha256
                    command_ordinal = $ordinal
                    deadline_expired = $false
                    exit_code = $childExitCode
                    schema = "mrie.ir_s1_command_complete.v3"
                    stderr_byte_count = $stderrBytes.Length
                    stderr_sha256 = $stderrSha256
                    stdout_byte_count = $stdoutBytes.Length
                    stdout_sha256 = $stdoutSha256
                })
            }
        }
    }

    if (
        $Scenario -ceq "next_deadline_transition_pause" -and
        -not $nextDeadlinePredecessorTimeoutObserved
    ) { throw "The next-deadline predecessor timeout alternate was not admitted." }
    $observed = Wait-ForEvidence -Paths @($cleanupReadyPath, $terminalPath, $failurePath) -TimeoutMilliseconds 12000
    if ($observed -cne $cleanupReadyPath -and $observed -cne $terminalPath) {
        throw "The broker did not reach bounded cleanup."
    }
    $cleanupReady = Read-StrictJson -Path $cleanupReadyPath
    Assert-ExactProperties -Value $cleanupReady -Expected @(
        "active_processes",
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "fake_cleanup_disposition",
        "fake_instances_remaining",
        "job_reconciliation_receipt",
        "job_reconciliation_receipt_sha256",
        "schema",
        "timeout_deadline_monotonic_ticks",
        "timeout_evidence_sha256",
        "timeout_last_admitted_cadence_sequence",
        "timeout_observed_monotonic_ticks",
        "timeout_post_deadline_sample_admitted",
        "timeout_post_deadline_terminal_outcome_admitted",
        "timeout_reason",
        "timeout_scheduled_monotonic_ticks"
    ) -Label "broker cleanup readiness"
    $timeoutScenario = $Scenario -in $timeoutScenarios
    $cleanupReconciliation = $cleanupReady.job_reconciliation_receipt
    Assert-ExactProperties -Value $cleanupReconciliation -Expected @(
        "active_processes_final", "bound_milliseconds", "completed_monotonic_ticks",
        "elapsed_ticks", "exit_code", "first_posttermination_observation_active_processes",
        "first_posttermination_observation_failure_code", "first_posttermination_observation_outcome",
        "first_posttermination_observation_sequence", "monotonic_frequency",
        "observation_attempt_count", "observation_failure_count", "observation_sequence_final",
        "purpose", "schema", "started_monotonic_ticks", "termination_sequence",
        "zero_active_processes_observation_sequence"
    ) -Label "broker cleanup reconciliation receipt"
    $cleanupReconciliationFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
        $cleanupReconciliation.PSObject.Properties.Name | Sort-Object
    )
    if (
        (Get-Sha256Hex -Bytes $cleanupReconciliationFieldRegistryBytes) -cne
            "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498"
    ) { throw "The broker cleanup reconciliation field registry identity is invalid." }
    $cleanupReconciliationSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value $cleanupReconciliation
    )
    $reconciliationFrequency = [long]$cleanupReconciliation.monotonic_frequency
    $reconciliationStarted = [long]$cleanupReconciliation.started_monotonic_ticks
    $reconciliationCompleted = [long]$cleanupReconciliation.completed_monotonic_ticks
    $reconciliationElapsed = [long]$cleanupReconciliation.elapsed_ticks
    $reconciliationBoundTicks = [long][System.Math]::Ceiling(
        ([decimal]$reconciliationFrequency * [decimal]5000) / [decimal]1000
    )
    $firstObservationFailed = $Scenario -ceq "posttermination_observation_failure"
    if (
        $cleanupReady.job_reconciliation_receipt_sha256 -cne $cleanupReconciliationSha256 -or
        $cleanupReconciliation.schema -cne "mrie.ir_s1_job_reconciliation_receipt.v1" -or
        $cleanupReconciliation.active_processes_final -ne 0 -or
        $cleanupReconciliation.bound_milliseconds -ne 5000 -or
        $cleanupReconciliation.exit_code -ne 197 -or
        $cleanupReconciliation.purpose -cne "OPERATIONAL_CONTAINMENT" -or
        $cleanupReconciliation.termination_sequence -ne 1 -or
        $cleanupReconciliation.first_posttermination_observation_sequence -ne 2 -or
        $cleanupReconciliation.observation_attempt_count -lt 1 -or
        $cleanupReconciliation.observation_sequence_final -ne (1 + $cleanupReconciliation.observation_attempt_count) -or
        $cleanupReconciliation.zero_active_processes_observation_sequence -ne $cleanupReconciliation.observation_sequence_final -or
        $cleanupReconciliation.observation_failure_count -ge $cleanupReconciliation.observation_attempt_count -or
        $reconciliationFrequency -le 0 -or
        $reconciliationStarted -le 0 -or
        $reconciliationCompleted -lt $reconciliationStarted -or
        $reconciliationElapsed -ne ($reconciliationCompleted - $reconciliationStarted) -or
        $reconciliationElapsed -ge $reconciliationBoundTicks -or
        (
            $firstObservationFailed -and
            (
                $null -ne $cleanupReconciliation.first_posttermination_observation_active_processes -or
                $cleanupReconciliation.first_posttermination_observation_failure_code -cne "ACTIVE_QUERY_FAILED" -or
                $cleanupReconciliation.first_posttermination_observation_outcome -cne "FAILED" -or
                $cleanupReconciliation.observation_failure_count -ne 1 -or
                $cleanupReconciliation.observation_sequence_final -lt 3
            )
        ) -or
        (
            -not $firstObservationFailed -and
            (
                $cleanupReconciliation.first_posttermination_observation_active_processes -isnot [int] -or
                $cleanupReconciliation.first_posttermination_observation_active_processes -lt 0 -or
                $cleanupReconciliation.first_posttermination_observation_failure_code -cne "NONE" -or
                $cleanupReconciliation.first_posttermination_observation_outcome -cne "OBSERVED" -or
                $cleanupReconciliation.observation_failure_count -ne 0
            )
        )
    ) { throw "The broker cleanup reconciliation receipt is invalid." }
    if (
        $cleanupReady.schema -cne "mrie.ir_s1_broker_cleanup_ready.v3" -or
        $cleanupReady.authorization_id -cne $RehearsalId -or
        $cleanupReady.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
        $cleanupReady.authorization_payload_sha256 -cne $payloadSha256 -or
        $cleanupReady.active_processes -ne 0 -or
        $cleanupReady.fake_instances_remaining -isnot [int] -or
        $cleanupReady.fake_instances_remaining -lt 0 -or
        $cleanupReady.timeout_post_deadline_sample_admitted -ne $false -or
        $cleanupReady.timeout_post_deadline_terminal_outcome_admitted -ne $false -or
        (
            $timeoutScenario -and
            (
                $cleanupReady.timeout_evidence_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $cleanupReady.timeout_reason -cne "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED"
            )
        ) -or
        (
            -not $timeoutScenario -and
            (
                $cleanupReady.timeout_deadline_monotonic_ticks -cne "NONE" -or
                $cleanupReady.timeout_evidence_sha256 -cne "NONE" -or
                $cleanupReady.timeout_last_admitted_cadence_sequence -ne 0 -or
                $cleanupReady.timeout_observed_monotonic_ticks -cne "NONE" -or
                $cleanupReady.timeout_reason -cne "NONE" -or
                $cleanupReady.timeout_scheduled_monotonic_ticks -cne "NONE"
            )
        )
    ) {
        throw "The broker cleanup-readiness authorization binding is invalid."
    }
    if ($timeoutScenario) {
        $timeoutPath = Join-Path $stateRoot "command-timeout-observed-0001.json"
        $timeoutIdentity = Add-RetainedPathIdentity `
            -Path $timeoutPath `
            -Directory $false `
            -PassThru
        $timeoutBytes = $timeoutIdentity.ReadAllBytes($maxRecordBytes)
        $timeoutRecord = Read-StrictJson -Path $timeoutPath -Identity $timeoutIdentity
        Assert-ExactProperties -Value $timeoutRecord -Expected @(
            "authorization_envelope_sha256", "authorization_id", "authorization_payload_sha256",
            "capacity_contract_sha256", "command_deadline_duration_milliseconds",
            "command_deadline_issued_monotonic_ticks", "command_deadline_policy",
            "command_deadline_sha256", "command_maximum_duration_milliseconds", "command_ordinal",
            "competing_terminal_signal", "deadline_monotonic_ticks", "durable_batch_chain_sha256",
            "job_reconciliation_receipt", "job_reconciliation_receipt_sha256",
            "job_stop_requested", "last_admitted_cadence_sequence",
            "last_admitted_monotonic_ticks", "last_admission_monotonic_ticks",
            "monotonic_frequency", "no_post_deadline_sequence_proof_sha256",
            "observed_monotonic_ticks", "post_deadline_sample_admitted",
            "post_deadline_terminal_outcome_admitted", "precedence_stage", "reason", "scenario",
            "scheduled_monotonic_ticks", "schema", "timeout_expired", "uncommitted_tail_count",
            "uncommitted_tail_disposition"
        ) -Label "command timeout evidence"
        $timeoutFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
            $timeoutRecord.PSObject.Properties.Name | Sort-Object
        )
        if (
            @($timeoutRecord.PSObject.Properties).Count -ne 32 -or
            (Get-Sha256Hex -Bytes $timeoutFieldRegistryBytes) -cne
                "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B"
        ) { throw "The command timeout field registry identity is invalid." }
        $timeoutReconciliation = $timeoutRecord.job_reconciliation_receipt
        Assert-ExactProperties -Value $timeoutReconciliation -Expected @(
            "active_processes_final", "bound_milliseconds", "completed_monotonic_ticks",
            "elapsed_ticks", "exit_code", "first_posttermination_observation_active_processes",
            "first_posttermination_observation_failure_code", "first_posttermination_observation_outcome",
            "first_posttermination_observation_sequence", "monotonic_frequency",
            "observation_attempt_count", "observation_failure_count", "observation_sequence_final",
            "purpose", "schema", "started_monotonic_ticks", "termination_sequence",
            "zero_active_processes_observation_sequence"
        ) -Label "timeout job reconciliation receipt"
        $timeoutReconciliationFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
            $timeoutReconciliation.PSObject.Properties.Name | Sort-Object
        )
        if (
            (Get-Sha256Hex -Bytes $timeoutReconciliationFieldRegistryBytes) -cne
                "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498"
        ) { throw "The timeout reconciliation field registry identity is invalid." }
        $timeoutReconciliationSha256 = Get-Sha256Hex -Bytes (
            ConvertTo-CanonicalBytes -Value $timeoutReconciliation
        )
        $timeoutFrequency = [long]$timeoutReconciliation.monotonic_frequency
        $timeoutReconciliationStarted = [long]$timeoutReconciliation.started_monotonic_ticks
        $timeoutReconciliationCompleted = [long]$timeoutReconciliation.completed_monotonic_ticks
        $timeoutReconciliationElapsed = [long]$timeoutReconciliation.elapsed_ticks
        $timeoutReconciliationBoundTicks = [long][System.Math]::Ceiling(
            ([decimal]$timeoutFrequency * [decimal]5000) / [decimal]1000
        )
        $timeoutFirstObservationFailed = $Scenario -ceq "posttermination_observation_failure"
        if (
            $timeoutBytes.Length -gt 8192 -or
            $timeoutRecord.schema -cne "mrie.ir_s1_command_timeout_observed.v5" -or
            $timeoutRecord.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $timeoutRecord.authorization_id -cne $RehearsalId -or
            $timeoutRecord.authorization_payload_sha256 -cne $payloadSha256 -or
            $timeoutRecord.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
            $timeoutRecord.scenario -cne $Scenario -or
            $timeoutRecord.command_ordinal -ne 1 -or
            $timeoutRecord.job_stop_requested -ne $true -or
            $timeoutRecord.timeout_expired -ne $true -or
            $timeoutRecord.post_deadline_sample_admitted -ne $false -or
            $timeoutRecord.post_deadline_terminal_outcome_admitted -ne $false -or
            $timeoutRecord.reason -cne "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED" -or
            $timeoutRecord.job_reconciliation_receipt_sha256 -cne $timeoutReconciliationSha256 -or
            $cleanupReady.timeout_evidence_sha256 -cne (Get-Sha256Hex -Bytes $timeoutBytes) -or
            $timeoutReconciliation.schema -cne "mrie.ir_s1_job_reconciliation_receipt.v1" -or
            $timeoutReconciliation.purpose -cne "COMMAND_DEADLINE_EXPIRY" -or
            $timeoutReconciliation.active_processes_final -ne 0 -or
            $timeoutReconciliation.bound_milliseconds -ne 5000 -or
            $timeoutReconciliation.exit_code -ne 408 -or
            $timeoutReconciliation.termination_sequence -ne 1 -or
            $timeoutReconciliation.first_posttermination_observation_sequence -ne 2 -or
            $timeoutReconciliation.observation_attempt_count -lt 1 -or
            $timeoutReconciliation.observation_sequence_final -ne
                (1 + $timeoutReconciliation.observation_attempt_count) -or
            $timeoutReconciliation.zero_active_processes_observation_sequence -ne
                $timeoutReconciliation.observation_sequence_final -or
            $timeoutReconciliation.observation_failure_count -ge
                $timeoutReconciliation.observation_attempt_count -or
            $timeoutFrequency -le 0 -or
            $timeoutReconciliationStarted -le 0 -or
            $timeoutReconciliationCompleted -lt $timeoutReconciliationStarted -or
            $timeoutReconciliationElapsed -ne
                ($timeoutReconciliationCompleted - $timeoutReconciliationStarted) -or
            $timeoutReconciliationElapsed -ge $timeoutReconciliationBoundTicks -or
            (
                $timeoutFirstObservationFailed -and
                (
                    $null -ne $timeoutReconciliation.first_posttermination_observation_active_processes -or
                    $timeoutReconciliation.first_posttermination_observation_failure_code -cne
                        "ACTIVE_QUERY_FAILED" -or
                    $timeoutReconciliation.first_posttermination_observation_outcome -cne "FAILED" -or
                    $timeoutReconciliation.observation_failure_count -ne 1 -or
                    $timeoutReconciliation.observation_sequence_final -lt 3
                )
            ) -or
            (
                -not $timeoutFirstObservationFailed -and
                (
                    $timeoutReconciliation.first_posttermination_observation_active_processes -isnot [int] -or
                    $timeoutReconciliation.first_posttermination_observation_active_processes -lt 0 -or
                    $timeoutReconciliation.first_posttermination_observation_failure_code -cne "NONE" -or
                    $timeoutReconciliation.first_posttermination_observation_outcome -cne "OBSERVED" -or
                    $timeoutReconciliation.observation_failure_count -ne 0
                )
            )
        ) { throw "The command timeout reconciliation evidence is invalid." }
        if (
            $Scenario -ceq "next_deadline_transition_pause" -and
            $timeoutRecord.precedence_stage -cne
                "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE_FINAL_ADJACENT_CONSUMPTION"
        ) { throw "The next-deadline timeout stage is invalid." }
    }
    if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0) {
        throw "Synthetic cleanup was requested while a job process remained active."
    }
    Assert-RetainedPathIdentities
    $env:TEMP = $reportsPath
    $env:TMP = $reportsPath
    $temporaryDirectoryIdentity.Revalidate()
    if ([System.IO.Directory]::GetFileSystemEntries($temporaryDirectory).Count -ne 0) {
        throw "The process-temp directory contains an unexpected residual."
    }
    Release-RetainedPathIdentity -Identity $temporaryDirectoryIdentity -Delete
    $temporaryDirectoryIdentity = $null
    if ([System.IO.Directory]::Exists($temporaryDirectory)) {
        throw "The process-temp directory remains after cleanup."
    }
    Write-CreateOnceJson -Path (Join-Path $stateRoot "process-temp-cleanup.json") -Value ([ordered]@{
        active_processes_before_cleanup = 0
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = $RehearsalId
        authorization_payload_sha256 = $payloadSha256
        cleanup_writer = "COORDINATOR"
        process_temp_remaining = $false
        schema = "mrie.ir_s1_process_temp_cleanup.v1"
    })
    if ([System.IO.Directory]::Exists($syntheticDestination)) {
        $syntheticDestinationIdentity.Revalidate()
        $fixturePath = Join-Path $syntheticDestination "fixture.bin"
        $syntheticEntries = @([System.IO.Directory]::GetFileSystemEntries($syntheticDestination))
        if ($syntheticEntries.Count -ne 1 -or $syntheticEntries[0] -cne $fixturePath) {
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
        Release-RetainedPathIdentity -Identity $fixtureIdentity -Delete
        Release-RetainedPathIdentity -Identity $syntheticDestinationIdentity -Delete
        $syntheticDestinationIdentity = $null
    }
    Write-CreateOnceJson -Path (Join-Path $stateRoot "synthetic-cleanup.json") -Value ([ordered]@{
        active_processes_before_cleanup = 0
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = $RehearsalId
        authorization_payload_sha256 = $payloadSha256
        cleanup_writer = "COORDINATOR"
        coordinator_preinventory_writes_closed = $true
        schema = "mrie.ir_s1_synthetic_cleanup.v2"
        synthetic_destination_remaining = $false
    })
    $syntheticCleanupClosureIdentity = Add-RetainedPathIdentity `
        -Path (Join-Path $stateRoot "synthetic-cleanup.json") `
        -Directory $false -RequireSingleLink $true -Deletable:$false -PassThru
    $syntheticCleanupClosureIdentity.Revalidate()
    $inventoryFailurePath = Join-Path $stateRoot "evidence-inventory.json"
    $completionEvidencePaths = if ($Scenario -ceq "inventory_seal_failure") {
        @($inventoryFailurePath, $terminalPath, $failurePath)
    }
    else {
        @($terminalPath, $failurePath)
    }
    $observed = Wait-ForEvidence -Paths $completionEvidencePaths -TimeoutMilliseconds 8000
    if ($Scenario -ceq "inventory_seal_failure") {
        if (-not $brokerProcess.WaitForExit(5000) -or $brokerProcess.ExitCode -eq 0) {
            throw "The inventory-seal failure broker did not fail nonzero."
        }
        $brokerError = $brokerProcess.StandardError.ReadToEnd()
        $brokerOutput = $brokerProcess.StandardOutput.ReadToEnd()
        if (
            $observed -cne $inventoryFailurePath -or
            $brokerError.Length -ne 0 -or
            $brokerOutput.Length -ne 0 -or
            -not [System.IO.File]::Exists($inventoryFailurePath) -or
            [System.IO.File]::Exists($terminalPath) -or
            [System.IO.File]::Exists($failurePath) -or
            [System.IO.File]::Exists((Join-Path $stateRoot "rehearsal-output-manifest.json"))
        ) {
            throw "Inventory-seal failure publication crossed its physical seal."
        }
        $inventoryFailureIdentity = Add-RetainedPathIdentity `
            -Path $inventoryFailurePath -Directory $false -PassThru
        $inventoryFailureBytes = $inventoryFailureIdentity.ReadAllBytes($maxRecordBytes)
        $inventoryFailure = Read-StrictJson `
            -Path $inventoryFailurePath -Identity $inventoryFailureIdentity
        Assert-ExactProperties -Value $inventoryFailure -Expected @(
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
        ) -Label "physically sealed failure inventory"
        if (
            $inventoryFailure.schema -cne "mrie.ir_s1_evidence_inventory.v3" -or
            $inventoryFailure.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $inventoryFailure.authorization_id -cne $RehearsalId -or
            $inventoryFailure.authorization_payload_sha256 -cne $payloadSha256 -or
            $inventoryFailure.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
            $inventoryFailure.publication_stage -cne "INVENTORY_SEALED" -or
            $inventoryFailure.hard_item_cap -ne $capacityMaximumInventoryMembers -or
            $inventoryFailure.item_count -ne $inventoryFailure.items.Count -or
            $inventoryFailure.item_count -le 0 -or
            $inventoryFailure.item_count -gt $capacityMaximumInventoryMembers -or
            (Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value $inventoryFailure)) -cne
                (Get-Sha256Hex -Bytes $inventoryFailureBytes)
        ) {
            throw "The physically sealed failure inventory is not canonical."
        }
        $failureInventoryNames = @()
        foreach ($failureItem in @($inventoryFailure.items)) {
            Assert-ExactProperties -Value $failureItem -Expected @(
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
            ) -Label "physically sealed failure inventory item"
            $failureName = [string]$failureItem.relative_path
            $failureItemPath = Join-Path $stateRoot $failureName
            if (
                [string]::IsNullOrWhiteSpace($failureName) -or
                [System.IO.Path]::GetFileName($failureName) -cne $failureName -or
                $failureItem.inventory_member -ne $true -or
                $failureItem.publication_stage -cne "PRE_INVENTORY" -or
                $failureItem.byte_count -le 0 -or
                $failureItem.byte_count -gt $failureItem.max_bytes -or
                $failureItem.max_bytes -ne $maxRecordBytes -or
                $failureItem.sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                -not [System.IO.File]::Exists($failureItemPath)
            ) { throw "A physically sealed failure inventory item is invalid." }
            $failureItemIdentity = Add-RetainedPathIdentity `
                -Path $failureItemPath `
                -Directory $false `
                -PassThru
            $failureItemBytes = $failureItemIdentity.ReadAllBytes($maxRecordBytes)
            [void](Read-StrictJson -Path $failureItemPath -Identity $failureItemIdentity)
            if (
                $failureItemBytes.Length -ne $failureItem.byte_count -or
                (Get-Sha256Hex -Bytes $failureItemBytes) -cne [string]$failureItem.sha256
            ) { throw "A physically sealed failure inventory member changed." }
            $failureInventoryNames += $failureName
        }
        if (@($failureInventoryNames | Sort-Object -Unique).Count -ne $failureInventoryNames.Count) {
            throw "The physically sealed failure inventory contains a duplicate path."
        }
        $expectedFailureFiles = @($failureInventoryNames | Sort-Object) + @("evidence-inventory.json")
        $actualFailureFiles = @([System.IO.Directory]::GetFiles($stateRoot) | ForEach-Object { [System.IO.Path]::GetFileName($_) } | Sort-Object)
        if ($null -ne (Compare-Object -ReferenceObject @($expectedFailureFiles | Sort-Object) -DifferenceObject $actualFailureFiles)) {
            throw "Post-seal evidence exists outside the durable failure inventory."
        }
        foreach ($fileName in $expectedFailureFiles) {
            $exactFailurePath = Join-Path $stateRoot $fileName
            $exactFailureKey = [System.IO.Path]::GetFullPath($exactFailurePath).TrimEnd("\")
            if (-not $script:pathIdentityRegistry.ContainsKey($exactFailureKey)) {
                throw "A sealed failure artifact lacks a retained identity."
            }
            Assert-NoReparseChain -Path $exactFailurePath -LeafIsFile $true | Out-Null
            Release-RetainedPathIdentity `
                -Identity $script:pathIdentityRegistry[$exactFailureKey].Identity
            [System.IO.File]::Delete($exactFailurePath)
        }
        $stateRootKey = [System.IO.Path]::GetFullPath($stateRoot).TrimEnd("\")
        if ($script:pathIdentityRegistry.ContainsKey($stateRootKey)) {
            Release-RetainedPathIdentity -Identity $script:pathIdentityRegistry[$stateRootKey].Identity
        }
        Assert-NoReparseChain -Path $stateRoot -LeafIsFile $false | Out-Null
        [System.IO.Directory]::Delete($stateRoot, $false)
        $ownsStateRoot = $false
        exit 0
    }
    $coordinatorStage = "VERIFY_TERMINAL"
    if ($observed -cne $terminalPath) {
        throw "The fake broker did not publish a valid terminal record."
    }
    if (-not $brokerProcess.WaitForExit(5000) -or $brokerProcess.ExitCode -ne 0) {
        throw "The fake broker process did not exit cleanly."
    }
    $brokerError = $brokerProcess.StandardError.ReadToEnd()
    $brokerErrorBytes = $utf8.GetBytes($brokerError)
    if ($brokerError.Length -ne 0) {
        throw "The fake broker emitted unexpected error output."
    }
    $brokerOutput = $brokerProcess.StandardOutput.ReadToEnd()
    $brokerOutputBytes = $utf8.GetBytes($brokerOutput)
    if ($brokerOutput.Length -ne 0) {
        throw "The fake broker emitted unexpected standard output."
    }

    $terminalIdentity = Add-RetainedPathIdentity -Path $terminalPath -Directory $false -PassThru
    $terminal = Read-StrictJson -Path $terminalPath -Identity $terminalIdentity
    Assert-RetainedPathIdentities
    Assert-ExactProperties -Value $terminal -Expected @(
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "barrier_ready_observed",
        "bootstrap_retained_identity_count",
        "bootstrap_retained_identity_digest_sha256",
        "broker_registry_current_count",
        "broker_registry_new_acquisitions",
        "broker_registry_peak",
        "broker_registry_releases",
        "broker_registry_reuses",
        "capacity_fixture_batch5_rejected",
        "capacity_fixture_command_count",
        "capacity_fixture_handle129_rejected",
        "capacity_fixture_sample41_rejected",
        "capacity_fixture_samples_per_command",
        "capacity_fixture_total_batches",
        "capacity_fixture_total_samples",
        "child_created_before_ready",
        "cleanup_while_active_rejected",
        "capacity_contract_sha256",
        "command_deadline_duration_milliseconds",
        "command_deadline_policy",
        "command_maximum_duration_milliseconds",
        "command_timeout_detected",
        "coordinator_loss_detected",
        "drift_detected",
        "deadline_permit_binding_mismatch_rejected",
        "elevation_performed",
        "evidence_inventory_count",
        "evidence_inventory_sha256",
        "evidence_schema_inventory_sha256",
        "expected_fault_observed",
        "external_connectivity_probe_performed",
        "fake_cleanup_disposition",
        "fake_instance_count_remaining",
        "fake_instances_remaining",
        "final_continuous_batch_sha256",
        "firewall_access_performed",
        "host_boundary_authority_consumed",
        "host_boundary_authority_state",
        "host_mutation_performed",
        "job_breakaway_allowed",
        "job_kill_on_close",
        "job_reconciliation_receipt_sha256",
        "job_terminated",
        "mode",
        "monitor_overrun_detected",
        "mutate_then_throw_conservative",
        "mutation_intent_recorded",
        "network_contact_attempted",
        "policy_backend",
        "policy_shape_tamper_rejected",
        "proof_class",
        "process_temp_remaining",
        "publication_stage",
        "scenario",
        "schema",
        "source_authority_consumed",
        "source_authority_state",
        "source_or_protected_path_accessed",
        "stale_or_replayed_lease_rejected",
        "start_lease_validated",
        "status",
        "suspended_assignment_verified",
        "synthetic_destination_remaining",
        "terminal_slot_token",
        "terminal_reason",
        "terminal_competing_outcome",
        "terminal_permit_consumed",
        "terminal_permit_disposition",
        "terminal_permit_final_checked_monotonic_ticks",
        "terminal_permit_gate_sequence",
        "terminal_permit_transition_binding_sha256",
        "timeout_deadline_monotonic_ticks",
        "timeout_evidence_sha256",
        "timeout_last_admitted_cadence_sequence",
        "timeout_observed_monotonic_ticks",
        "timeout_post_deadline_sample_admitted",
        "timeout_post_deadline_terminal_outcome_admitted",
        "timeout_reason",
        "timeout_scheduled_monotonic_ticks",
        "total_continuous_batches",
        "total_continuous_samples",
        "uncommitted_tail_count",
        "uncommitted_tail_disposition",
        "zero_active_processes_before_cleanup"
    ) -Label "rehearsal terminal"
    $terminalFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
        $terminal.PSObject.Properties.Name | Sort-Object
    )
    if (
        @($terminal.PSObject.Properties).Count -ne 87 -or
        $terminalFieldRegistryBytes.Length -ne 2554 -or
        (Get-Sha256Hex -Bytes $terminalFieldRegistryBytes) -cne
            "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D"
    ) { throw "The terminal field registry identity is invalid." }
    $terminalBootstrapNames = @(
        "authorization.json",
        "candidate-identities.json",
        "record-contracts.json",
        "request.json",
        "state-root-reservation.json",
        "stop-slot-claim.json",
        "terminal-slot-claim.json"
    )
    if ($Scenario -ceq "stale_state") { $terminalBootstrapNames += "unexpected-state.json" }
    $expectedBootstrapDigest = Get-Sha256Hex -Bytes (ConvertTo-CanonicalBytes -Value @(
        foreach ($terminalBootstrapName in $terminalBootstrapNames) {
            $terminalBootstrapPath = Join-Path $stateRoot $terminalBootstrapName
            $terminalBootstrapIdentity = Add-RetainedPathIdentity `
                -Path $terminalBootstrapPath `
                -Directory $false `
                -PassThru
            [ordered]@{
                relative_path = $terminalBootstrapName
                sha256 = Get-Sha256Hex -Bytes (
                    $terminalBootstrapIdentity.ReadAllBytes($maxRecordBytes)
                )
            }
        }
    ))
    $noTerminalPermitContext = $Scenario -in @(
        "mutate_then_throw",
        "stale_state",
        "parent_death_before_barrier",
        "parent_death_after_barrier"
    )
    $expectedTerminalPermitDisposition = if ($timeoutScenario) {
        "TIMEOUT_PRECEDENCE"
    }
    elseif ($noTerminalPermitContext) {
        "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
    }
    elseif ($Scenario -ceq "monitor_overrun") {
        $terminalPermitCheckedTicks = 0L
        $terminalDeadlinePaths = @(
            [System.IO.Directory]::GetFiles(
                $stateRoot,
                "command-deadline-*.json",
                [System.IO.SearchOption]::TopDirectoryOnly
            ) | Sort-Object
        )
        $monitorOverrunTerminalPermitShapeValid = if ($terminalDeadlinePaths.Count -ne 1) {
            $false
        }
        else {
            $terminalContextDeadlinePath = $terminalDeadlinePaths[0]
            $terminalContextDeadlineIdentity = Add-RetainedPathIdentity `
                -Path $terminalContextDeadlinePath `
                -Directory $false `
                -PassThru
            $terminalContextDeadlineBytes = $terminalContextDeadlineIdentity.ReadAllBytes($maxRecordBytes)
            $terminalContextDeadlineSha256 = Get-Sha256Hex -Bytes $terminalContextDeadlineBytes
            $terminalContextDeadline = Read-StrictJson `
                -Path $terminalContextDeadlinePath `
                -Identity $terminalContextDeadlineIdentity
            $terminalContextOrdinal = [int]$terminalContextDeadline.command_ordinal
            $terminalContextSuffix = $terminalContextOrdinal.ToString("0000")
            $terminalContextChildReadyPath = Join-Path $stateRoot "child-ready-$terminalContextSuffix.json"
            $terminalContextLeasePath = Join-Path $stateRoot "start-lease-$terminalContextSuffix.json"
            $terminalContextConsumedPath = Join-Path $stateRoot "lease-consumed-$terminalContextSuffix.json"
            $terminalContextOverrunPath = Join-Path $stateRoot "monitor-overrun-observed-$terminalContextSuffix.json"
            $terminalContextTimeoutPath = Join-Path $stateRoot "command-timeout-observed-$terminalContextSuffix.json"
            $terminalContextOutputPath = Join-Path $stateRoot "command-output-$terminalContextSuffix.json"
            $terminalContextCompletePath = Join-Path $stateRoot "command-complete-$terminalContextSuffix.json"
            if (
                $terminalContextOrdinal -ne 1 -or
                -not [System.IO.File]::Exists($terminalContextChildReadyPath) -or
                -not [System.IO.File]::Exists($terminalContextLeasePath) -or
                -not [System.IO.File]::Exists($terminalContextConsumedPath) -or
                -not [System.IO.File]::Exists($terminalContextOverrunPath) -or
                [System.IO.File]::Exists($terminalContextTimeoutPath) -or
                [System.IO.Directory]::Exists($terminalContextTimeoutPath) -or
                [System.IO.File]::Exists($terminalContextOutputPath) -or
                [System.IO.Directory]::Exists($terminalContextOutputPath) -or
                [System.IO.File]::Exists($terminalContextCompletePath) -or
                [System.IO.Directory]::Exists($terminalContextCompletePath)
            ) { $false }
            else {
                $terminalContextChildReadyIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextChildReadyPath -Directory $false -PassThru
                $terminalContextLeaseIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextLeasePath -Directory $false -PassThru
                $terminalContextConsumedIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextConsumedPath -Directory $false -PassThru
                $terminalContextOverrunIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextOverrunPath -Directory $false -PassThru
                $terminalContextChildReadySha256 = Get-Sha256Hex -Bytes (
                    $terminalContextChildReadyIdentity.ReadAllBytes($maxRecordBytes)
                )
                $terminalContextLeaseSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextLeaseIdentity.ReadAllBytes($maxRecordBytes)
                )
                $terminalContextConsumedSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextConsumedIdentity.ReadAllBytes($maxRecordBytes)
                )
                $terminalContextOverrunBytes = $terminalContextOverrunIdentity.ReadAllBytes($maxRecordBytes)
                $terminalContextOverrunSha256 = Get-Sha256Hex -Bytes $terminalContextOverrunBytes
                $terminalContextOverrun = Read-StrictJson `
                    -Path $terminalContextOverrunPath `
                    -Identity $terminalContextOverrunIdentity
                Assert-ExactProperties -Value $terminalContextOverrun -Expected @(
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
                ) -Label "coordinator monitor-overrun evidence"
                $overrunScheduledTicks = 0L
                $overrunMissedTicks = 0L
                $overrunObservedTicks = 0L
                $terminalPermitTickValid = [Int64]::TryParse(
                    [string]$terminal.terminal_permit_final_checked_monotonic_ticks,
                    [ref]$terminalPermitCheckedTicks
                )
                $overrunTimingValid = (
                    [Int64]::TryParse(
                        [string]$terminalContextOverrun.scheduled_monotonic_ticks,
                        [ref]$overrunScheduledTicks
                    ) -and
                    [Int64]::TryParse(
                        [string]$terminalContextOverrun.missed_interval_deadline_ticks,
                        [ref]$overrunMissedTicks
                    ) -and
                    [Int64]::TryParse(
                        [string]$terminalContextOverrun.observed_monotonic_ticks,
                        [ref]$overrunObservedTicks
                    )
                )
                $expectedTerminalTransitionBindingSha256 = Get-Sha256Hex -Bytes (
                    ConvertTo-CanonicalBytes -Value ([ordered]@{
                        authorization_envelope_sha256 = $authorizationEnvelopeSha256
                        authorization_id = [string]$terminal.authorization_id
                        authorization_payload_sha256 = $payloadSha256
                        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
                        child_process_creation_filetime_utc = [string]$terminalContextDeadline.child_process_creation_filetime_utc
                        child_process_id = [int]$terminalContextDeadline.child_process_id
                        child_process_image_path = [string]$terminalContextDeadline.child_process_image_path
                        child_ready_sha256 = $terminalContextChildReadySha256
                        command_binding_sha256 = [string]$terminalContextDeadline.command_binding_sha256
                        command_complete_sha256 = "NONE"
                        command_deadline_issued_monotonic_ticks = [string]$terminalContextDeadline.issued_monotonic_ticks
                        command_deadline_monotonic_ticks = [string]$terminalContextDeadline.deadline_monotonic_ticks
                        command_deadline_sha256 = $terminalContextDeadlineSha256
                        command_descriptor_sha256 = [string]$terminalContextDeadline.command_descriptor_sha256
                        command_ordinal = $terminalContextOrdinal
                        command_output_sha256 = "NONE"
                        gate_sequence = [int]$terminal.terminal_permit_gate_sequence
                        lease_binding_state = "CONSUMED"
                        lease_consumed_sha256 = $terminalContextConsumedSha256
                        lease_sha256 = $terminalContextLeaseSha256
                        monitor_overrun_admission_monotonic_ticks = [string]$terminal.terminal_permit_final_checked_monotonic_ticks
                        monitor_overrun_evidence_name = [System.IO.Path]::GetFileName($terminalContextOverrunPath)
                        monitor_overrun_evidence_sha256 = $terminalContextOverrunSha256
                        next_command_binding_sha256 = "NONE"
                        stage = "MONITOR_OVERRUN_PUBLICATION_ADMISSION"
                        transition = "COMMIT_MONITOR_OVERRUN"
                    })
                )
                (
                    $terminal.terminal_permit_consumed -eq $true -and
                    $terminalPermitTickValid -and
                    $terminalPermitCheckedTicks -gt [long]$terminalContextDeadline.issued_monotonic_ticks -and
                    $terminalPermitCheckedTicks -lt [long]$terminalContextDeadline.deadline_monotonic_ticks -and
                    $terminal.terminal_permit_gate_sequence -eq 2 -and
                    $terminal.terminal_permit_transition_binding_sha256 -ceq
                        $expectedTerminalTransitionBindingSha256 -and
                    $terminalContextChildReadySha256 -ceq [string]$terminalContextDeadline.child_ready_sha256 -and
                    $terminalContextOverrunSha256 -ceq (Get-Sha256Hex -Bytes (
                        ConvertTo-CanonicalBytes -Value $terminalContextOverrun
                    )) -and
                    $terminalContextOverrun.schema -ceq "mrie.ir_s1_monitor_overrun.v6" -and
                    $terminalContextOverrun.authorization_id -ceq [string]$terminal.authorization_id -and
                    $terminalContextOverrun.authorization_envelope_sha256 -ceq $authorizationEnvelopeSha256 -and
                    $terminalContextOverrun.authorization_payload_sha256 -ceq $payloadSha256 -and
                    $terminalContextOverrun.capacity_contract_sha256 -ceq [string]$capacityPreflight.Sha256 -and
                    $terminalContextOverrun.active_processes_at_terminal_observation -eq 0 -and
                    $terminalContextOverrun.cadence_milliseconds -eq $continuousCadenceMilliseconds -and
                    $terminalContextOverrun.cadence_ticks -ceq [string]$capacityPreflight.Contract.cadence_ticks -and
                    $terminalContextOverrun.command_deadline_monotonic_ticks -ceq [string]$terminalContextDeadline.deadline_monotonic_ticks -and
                    $terminalContextOverrun.command_deadline_sha256 -ceq $terminalContextDeadlineSha256 -and
                    $terminalContextOverrun.command_ordinal -eq 1 -and
                    $terminalContextOverrun.deadline_precedence_checked -eq $true -and
                    $terminalContextOverrun.fixture_child_terminated -eq $true -and
                    $terminalContextOverrun.last_admitted_cadence_sequence -eq $fullBatchFixtureSamplesPerBatch -and
                    $overrunTimingValid -and
                    $overrunScheduledTicks -gt 0 -and
                    $overrunMissedTicks -eq ($overrunScheduledTicks + [long]$capacityPreflight.Contract.cadence_ticks) -and
                    $overrunObservedTicks -ge $overrunMissedTicks -and
                    $overrunObservedTicks -lt [long]$terminalContextDeadline.deadline_monotonic_ticks -and
                    $terminalContextOverrun.observed_terminal_signal -ceq "CHILD_EXITED" -and
                    $terminalContextOverrun.sample_admitted -eq $false -and
                    $terminalContextOverrun.termination_exit_code -eq 409
                )
            }
        }
        "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
    }
    else {
        "FRESH_PERMIT_CONSUMED"
    }
    $expectedTerminalCompetingOutcome = if ($timeoutScenario) { "TIMEOUT" } else { "NONE" }
    $terminalPermitShapeValid = if (
        $expectedTerminalPermitDisposition -ceq "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
    ) {
        [bool]$monitorOverrunTerminalPermitShapeValid
    }
    elseif ($expectedTerminalPermitDisposition -ceq "FRESH_PERMIT_CONSUMED") {
        $terminalPermitCheckedTicks = 0L
        $terminalDeadlinePaths = @(
            [System.IO.Directory]::GetFiles(
                $stateRoot,
                "command-deadline-*.json",
                [System.IO.SearchOption]::TopDirectoryOnly
            ) | Sort-Object
        )
        if ($terminalDeadlinePaths.Count -eq 0) { $false }
        else {
            $terminalContextDeadlinePath = $terminalDeadlinePaths[-1]
            $terminalContextDeadlineIdentity = Add-RetainedPathIdentity `
                -Path $terminalContextDeadlinePath `
                -Directory $false `
                -PassThru
            $terminalContextDeadline = Read-StrictJson `
                -Path $terminalContextDeadlinePath `
                -Identity $terminalContextDeadlineIdentity
            $terminalContextOrdinal = [int]$terminalContextDeadline.command_ordinal
            $terminalContextSuffix = $terminalContextOrdinal.ToString("0000")
            $terminalContextLeasePath = Join-Path $stateRoot "start-lease-$terminalContextSuffix.json"
            $terminalContextConsumedPath = Join-Path $stateRoot "lease-consumed-$terminalContextSuffix.json"
            $terminalContextRejectedPath = Join-Path $stateRoot "lease-rejected-$terminalContextSuffix.json"
            $terminalContextOutputPath = Join-Path $stateRoot "command-output-$terminalContextSuffix.json"
            $terminalContextCompletePath = Join-Path $stateRoot "command-complete-$terminalContextSuffix.json"
            $terminalContextLeaseSha256 = "NONE"
            $terminalContextConsumedSha256 = "NONE"
            $terminalContextOutputSha256 = "NONE"
            $terminalContextCompleteSha256 = "NONE"
            if ([System.IO.File]::Exists($terminalContextLeasePath)) {
                $terminalContextLeaseIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextLeasePath -Directory $false -PassThru
                $terminalContextLeaseSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextLeaseIdentity.ReadAllBytes($maxRecordBytes)
                )
            }
            if ([System.IO.File]::Exists($terminalContextConsumedPath)) {
                $terminalContextConsumedIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextConsumedPath -Directory $false -PassThru
                $terminalContextConsumedSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextConsumedIdentity.ReadAllBytes($maxRecordBytes)
                )
            }
            if ([System.IO.File]::Exists($terminalContextOutputPath)) {
                $terminalContextOutputIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextOutputPath -Directory $false -PassThru
                $terminalContextOutputSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextOutputIdentity.ReadAllBytes($maxRecordBytes)
                )
            }
            if ([System.IO.File]::Exists($terminalContextCompletePath)) {
                $terminalContextCompleteIdentity = Add-RetainedPathIdentity `
                    -Path $terminalContextCompletePath -Directory $false -PassThru
                $terminalContextCompleteSha256 = Get-Sha256Hex -Bytes (
                    $terminalContextCompleteIdentity.ReadAllBytes($maxRecordBytes)
                )
            }
            $terminalContextLeaseState = if (
                [System.IO.File]::Exists($terminalContextConsumedPath)
            ) { "CONSUMED" }
            elseif ([System.IO.File]::Exists($terminalContextRejectedPath)) { "REJECTED" }
            elseif ([System.IO.File]::Exists($terminalContextLeasePath)) { "ISSUED_NOT_CONSUMED" }
            else { "NOT_ISSUED" }
            $expectedTerminalTransitionBindingSha256 = Get-Sha256Hex -Bytes (
                ConvertTo-CanonicalBytes -Value ([ordered]@{
                    child_process_creation_filetime_utc = [string]$terminalContextDeadline.child_process_creation_filetime_utc
                    child_process_id = [int]$terminalContextDeadline.child_process_id
                    child_process_image_path = [string]$terminalContextDeadline.child_process_image_path
                    child_ready_sha256 = [string]$terminalContextDeadline.child_ready_sha256
                    command_complete_sha256 = $terminalContextCompleteSha256
                    command_binding_sha256 = [string]$terminalContextDeadline.command_binding_sha256
                    command_descriptor_sha256 = [string]$terminalContextDeadline.command_descriptor_sha256
                    command_output_sha256 = $terminalContextOutputSha256
                    command_ordinal = $terminalContextOrdinal
                    deadline_sha256 = Get-Sha256Hex -Bytes (
                        $terminalContextDeadlineIdentity.ReadAllBytes($maxRecordBytes)
                    )
                    gate_sequence = [int]$terminal.terminal_permit_gate_sequence
                    lease_binding_state = $terminalContextLeaseState
                    lease_consumed_sha256 = $terminalContextConsumedSha256
                    lease_sha256 = $terminalContextLeaseSha256
                    next_command_binding_sha256 = "NONE"
                    stage = "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE"
                    transition = "ACCEPT_SCENARIO_TERMINAL"
                })
            )
        (
            $terminal.terminal_permit_consumed -eq $true -and
            [Int64]::TryParse(
                [string]$terminal.terminal_permit_final_checked_monotonic_ticks,
                [ref]$terminalPermitCheckedTicks
            ) -and
            $terminalPermitCheckedTicks -gt 0 -and
            $terminalPermitCheckedTicks -lt [long]$terminalContextDeadline.deadline_monotonic_ticks -and
            $terminal.terminal_permit_gate_sequence -gt 0 -and
            $terminal.terminal_permit_transition_binding_sha256 -ceq
                $expectedTerminalTransitionBindingSha256
        )
        }
    }
    else {
        (
            $terminal.terminal_permit_consumed -eq $false -and
            $terminal.terminal_permit_final_checked_monotonic_ticks -ceq "NONE" -and
            $terminal.terminal_permit_gate_sequence -eq 0 -and
            $terminal.terminal_permit_transition_binding_sha256 -ceq "NONE"
        )
    }
    $expectedFakeRemaining = $Scenario -in @(
        "mutate_then_throw",
        "rule_drift",
        "filter_drift",
        "service_drift",
        "profile_drift",
        "continuous_rule_drift",
        "continuous_filter_drift",
        "continuous_service_drift",
        "continuous_profile_drift"
    )
    $expectedFakeCount = if ($Scenario -eq "mutate_then_throw") {
        1
    }
    elseif ($Scenario -in @(
        "rule_drift",
        "filter_drift",
        "service_drift",
        "profile_drift",
        "continuous_rule_drift",
        "continuous_filter_drift",
        "continuous_service_drift",
        "continuous_profile_drift"
    )) {
        2
    }
    else {
        0
    }
    $expectedFakeDisposition = if ($expectedFakeRemaining) {
        "CONSERVATIVE_RESIDUAL_RETAINED"
    }
    elseif ($Scenario -eq "stale_state") {
        "NO_INSTANCES_CREATED"
    }
    else {
        "EXACT_INSTANCES_REMOVED"
    }
    if (
        $terminal.schema -cne "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
        $terminal.authorization_id -cne $RehearsalId -or
        $terminal.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
        $terminal.authorization_payload_sha256 -cne $payloadSha256 -or
        $terminal.bootstrap_retained_identity_count -ne $terminalBootstrapNames.Count -or
        $terminal.bootstrap_retained_identity_digest_sha256 -cne $expectedBootstrapDigest -or
        $terminal.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
        $terminal.mode -cne "REHEARSE_TOOL" -or
        $terminal.scenario -cne $Scenario -or
        $terminal.status -cne "PASS_SYNTHETIC" -or
        $terminal.proof_class -cne "SYNTHETIC_ORCHESTRATION_ONLY" -or
        $terminal.policy_backend -cne "PROJECT_LOCAL_FAKE" -or
        $terminal.publication_stage -cne "TERMINAL_WRITTEN" -or
        $terminal.final_continuous_batch_sha256 -isnot [string] -or
        $terminal.final_continuous_batch_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
        $terminal.total_continuous_batches -isnot [int] -or
        $terminal.total_continuous_batches -lt 0 -or
        $terminal.total_continuous_batches -gt $capacityMaximumBatchesTotal -or
        $terminal.total_continuous_samples -isnot [int] -or
        $terminal.total_continuous_samples -lt 0 -or
        $terminal.total_continuous_samples -gt $capacityMaximumSamplesTotal -or
        $terminal.broker_registry_peak -isnot [int] -or
        $terminal.broker_registry_peak -gt $capacityCalculatedBrokerRetainedIdentityMax -or
        $terminal.deadline_permit_binding_mismatch_rejected -ne ($Scenario -ceq "deadline_permit_binding_mismatch") -or
        $terminal.capacity_fixture_command_count -ne $(if ($Scenario -ceq "fast_schedule_capacity_boundary") { 2 } else { 0 }) -or
        $terminal.capacity_fixture_samples_per_command -ne $(if ($Scenario -ceq "fast_schedule_capacity_boundary") { 20 } else { 0 }) -or
        $terminal.capacity_fixture_total_samples -ne $(if ($Scenario -ceq "fast_schedule_capacity_boundary") { 40 } else { 0 }) -or
        $terminal.capacity_fixture_total_batches -ne $(if ($Scenario -ceq "fast_schedule_capacity_boundary") { 4 } else { 0 }) -or
        $terminal.capacity_fixture_sample41_rejected -ne ($Scenario -ceq "fast_schedule_capacity_boundary") -or
        $terminal.capacity_fixture_batch5_rejected -ne ($Scenario -ceq "fast_schedule_capacity_boundary") -or
        $terminal.capacity_fixture_handle129_rejected -ne ($Scenario -ceq "fast_schedule_capacity_boundary") -or
        $terminal.uncommitted_tail_count -isnot [int] -or
        $terminal.uncommitted_tail_count -lt 0 -or
        $terminal.uncommitted_tail_count -ge $capacitySamplesPerBatch -or
        $terminal.uncommitted_tail_disposition -cnotin @(
            "NONE",
            "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC",
            "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
        ) -or
        $terminal.command_deadline_duration_milliseconds -ne $commandDeadlineDurationMilliseconds -or
        $terminal.command_deadline_policy -cne $commandDeadlinePolicy -or
        $terminal.command_maximum_duration_milliseconds -ne $commandMaximumDurationMilliseconds -or
        $terminal.command_timeout_detected -ne $timeoutScenario -or
        $terminal.host_boundary_authority_state -cne "NOT_GRANTED" -or
        $terminal.host_boundary_authority_consumed -ne $false -or
        $terminal.source_authority_state -cne "NOT_GRANTED" -or
        $terminal.source_authority_consumed -ne $false -or
        $terminal.elevation_performed -ne $false -or
        $terminal.firewall_access_performed -ne $false -or
        $terminal.host_mutation_performed -ne $false -or
        $terminal.external_connectivity_probe_performed -ne $false -or
        $terminal.network_contact_attempted -ne $false -or
        $terminal.monitor_overrun_detected -ne ($Scenario -eq "monitor_overrun") -or
        $terminal.policy_shape_tamper_rejected -ne ($Scenario -eq "policy_shape_tamper") -or
        $terminal.source_or_protected_path_accessed -ne $false -or
        $terminal.evidence_inventory_count -isnot [int] -or
        $terminal.evidence_inventory_count -le 0 -or
        $terminal.evidence_inventory_sha256 -isnot [string] -or
        $terminal.evidence_inventory_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
        $terminal.evidence_schema_inventory_sha256 -isnot [string] -or
        $terminal.evidence_schema_inventory_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
        $terminal.fake_cleanup_disposition -cne $expectedFakeDisposition -or
        $terminal.fake_instance_count_remaining -ne $expectedFakeCount -or
        $terminal.fake_instances_remaining -ne $expectedFakeRemaining -or
        $terminal.process_temp_remaining -ne $false -or
        $terminal.synthetic_destination_remaining -ne $false -or
        $terminal.terminal_slot_token -cne $terminalSlotToken -or
        $terminal.job_reconciliation_receipt_sha256 -cne
            $cleanupReady.job_reconciliation_receipt_sha256 -or
        $terminal.terminal_competing_outcome -cne $expectedTerminalCompetingOutcome -or
        $terminal.terminal_permit_disposition -cne $expectedTerminalPermitDisposition -or
        -not $terminalPermitShapeValid -or
        $terminal.timeout_evidence_sha256 -cne $cleanupReady.timeout_evidence_sha256 -or
        $terminal.timeout_deadline_monotonic_ticks -cne $cleanupReady.timeout_deadline_monotonic_ticks -or
        $terminal.timeout_last_admitted_cadence_sequence -ne $cleanupReady.timeout_last_admitted_cadence_sequence -or
        $terminal.timeout_observed_monotonic_ticks -cne $cleanupReady.timeout_observed_monotonic_ticks -or
        $terminal.timeout_post_deadline_sample_admitted -ne $false -or
        $terminal.timeout_post_deadline_terminal_outcome_admitted -ne $false -or
        $terminal.timeout_reason -cne $cleanupReady.timeout_reason -or
        $terminal.timeout_scheduled_monotonic_ticks -cne $cleanupReady.timeout_scheduled_monotonic_ticks -or
        $terminal.zero_active_processes_before_cleanup -ne $true -or
        $terminal.child_created_before_ready -ne $false
    ) {
        throw "The rehearsal terminal facts are invalid."
    }

    $terminalBytes = $terminalIdentity.ReadAllBytes($maxRecordBytes)
    $evidenceInventoryPath = Join-Path $stateRoot "evidence-inventory.json"
    $evidenceInventoryIdentity = Add-RetainedPathIdentity `
        -Path $evidenceInventoryPath `
        -Directory $false `
        -PassThru
    $evidenceInventoryBytes = $evidenceInventoryIdentity.ReadAllBytes($maxRecordBytes)
    $evidenceInventory = Read-StrictJson `
        -Path $evidenceInventoryPath `
        -Identity $evidenceInventoryIdentity
    Assert-ExactProperties -Value $evidenceInventory -Expected @(
        "authorization_envelope_sha256",
        "authorization_id",
        "authorization_payload_sha256",
        "capacity_contract_sha256",
        "hard_item_cap",
        "item_count",
        "items",
        "publication_stage",
        "projected_retained_identity_peak",
        "registry_count_after_seal",
        "registry_count_before_seal",
        "retained_identity_reuse_count",
        "schema"
    ) -Label "evidence inventory"
    if (
        $evidenceInventory.schema -cne "mrie.ir_s1_evidence_inventory.v3" -or
        $evidenceInventory.authorization_id -cne $RehearsalId -or
        $evidenceInventory.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
        $evidenceInventory.authorization_payload_sha256 -cne $payloadSha256 -or
        $evidenceInventory.capacity_contract_sha256 -cne [string]$capacityPreflight.Sha256 -or
        $evidenceInventory.hard_item_cap -ne $capacityMaximumInventoryMembers -or
        $evidenceInventory.publication_stage -cne "INVENTORY_SEALED" -or
        $evidenceInventory.registry_count_after_seal -ne ($evidenceInventory.registry_count_before_seal + 1) -or
        $evidenceInventory.projected_retained_identity_peak -ne ($evidenceInventory.registry_count_before_seal + 2) -or
        $evidenceInventory.projected_retained_identity_peak -gt $capacityRetainedIdentityCapPerProcess -or
        $evidenceInventory.item_count -ne [int]$terminal.evidence_inventory_count -or
        (Get-Sha256Hex -Bytes $evidenceInventoryBytes) -cne $terminal.evidence_inventory_sha256
    ) {
        throw "The terminal does not bind the retained evidence inventory."
    }
    $commandOutputReceipts = @()
    $commandOutputPaths = @(
        [System.IO.Directory]::GetFiles(
            $stateRoot,
            "command-output-*.json",
            [System.IO.SearchOption]::TopDirectoryOnly
        ) | Sort-Object
    )
    foreach ($commandOutputPath in $commandOutputPaths) {
        $commandOutputIdentity = Add-RetainedPathIdentity `
            -Path $commandOutputPath `
            -Directory $false `
            -PassThru
        $commandOutputBytes = $commandOutputIdentity.ReadAllBytes($maxRecordBytes)
        $commandOutput = Read-StrictJson `
            -Path $commandOutputPath `
            -Identity $commandOutputIdentity
        Assert-ExactProperties -Value $commandOutput -Expected @(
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
        $commandOutputAdmissionTicks = 0L
        $outputDeadlineTicks = 0L
        $outputDeadlinePath = Join-Path $stateRoot (
            "command-deadline-" + ([int]$commandOutput.command_ordinal).ToString("0000") + ".json"
        )
        $outputDeadlineIdentity = Add-RetainedPathIdentity `
            -Path $outputDeadlinePath `
            -Directory $false `
            -PassThru
        $outputDeadline = Read-StrictJson `
            -Path $outputDeadlinePath `
            -Identity $outputDeadlineIdentity
        $outputDeadlineSha256 = Get-Sha256Hex -Bytes (
            $outputDeadlineIdentity.ReadAllBytes($maxRecordBytes)
        )
        if (
            $commandOutput.schema -cne "mrie.ir_s1_bounded_command_output.v3" -or
            $commandOutput.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $commandOutput.authorization_id -cne $RehearsalId -or
            $commandOutput.authorization_payload_sha256 -cne $payloadSha256 -or
            $commandOutput.command_binding_sha256 -cne $outputDeadline.command_binding_sha256 -or
            $commandOutput.command_deadline_sha256 -cne $outputDeadlineSha256 -or
            $commandOutput.command_descriptor_sha256 -cne $outputDeadline.command_descriptor_sha256 -or
            $commandOutput.deadline_expired -ne $false -or
            $commandOutput.command_ordinal -isnot [int] -or
            $commandOutput.command_ordinal -le 0 -or
            -not [Int64]::TryParse(
                [string]$commandOutput.admitted_monotonic_ticks,
                [ref]$commandOutputAdmissionTicks
            ) -or
            -not [Int64]::TryParse(
                [string]$outputDeadline.deadline_monotonic_ticks,
                [ref]$outputDeadlineTicks
            ) -or
            $commandOutput.command_deadline_monotonic_ticks -cne $outputDeadlineTicks.ToString() -or
            $commandOutputAdmissionTicks -le 0 -or
            $commandOutputAdmissionTicks -ge $outputDeadlineTicks -or
            $commandOutput.stderr_byte_count -isnot [int] -or
            $commandOutput.stderr_byte_count -lt 0 -or
            $commandOutput.stderr_sha256 -isnot [string] -or
            $commandOutput.stderr_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $commandOutput.stdout_byte_count -isnot [int] -or
            $commandOutput.stdout_byte_count -lt 0 -or
            $commandOutput.stdout_sha256 -isnot [string] -or
            $commandOutput.stdout_sha256 -cnotmatch "^[0-9A-F]{64}$"
        ) {
            throw "A bounded command-output receipt is invalid."
        }
        $commandOutputReceipts += [ordered]@{
            command_ordinal = [int]$commandOutput.command_ordinal
            record_byte_count = $commandOutputBytes.Length
            record_sha256 = Get-Sha256Hex -Bytes $commandOutputBytes
            stderr_byte_count = [int]$commandOutput.stderr_byte_count
            stderr_sha256 = [string]$commandOutput.stderr_sha256
            stdout_byte_count = [int]$commandOutput.stdout_byte_count
            stdout_sha256 = [string]$commandOutput.stdout_sha256
        }
    }
    $projectedCoordinatorRegistryPeak = [System.Math]::Max(
        [int]$script:retainedIdentityPeak,
        ([int]$script:pathIdentityRegistry.Count + 1)
    )
    $coordinatorStage = "PUBLISH_OUTPUT"
    $outputManifest = [ordered]@{
        aggregate_handle_peak_with_auxiliary = ([int]$terminal.broker_registry_peak + $projectedCoordinatorRegistryPeak + (2 * $capacityAuxiliaryHandleCapPerProcess))
        authorization_envelope_sha256 = $authorizationEnvelopeSha256
        authorization_id = $RehearsalId
        authorization_payload_sha256 = $payloadSha256
        broker_stderr_byte_count = $brokerErrorBytes.Length
        broker_stderr_sha256 = Get-Sha256Hex -Bytes $brokerErrorBytes
        broker_stdout_byte_count = $brokerOutputBytes.Length
        broker_stdout_sha256 = Get-Sha256Hex -Bytes $brokerOutputBytes
        broker_registry_peak = [int]$terminal.broker_registry_peak
        capacity_fixture_command_count = [int]$terminal.capacity_fixture_command_count
        capacity_fixture_samples_per_command = [int]$terminal.capacity_fixture_samples_per_command
        capacity_fixture_total_batches = [int]$terminal.capacity_fixture_total_batches
        capacity_fixture_total_samples = [int]$terminal.capacity_fixture_total_samples
        command_output_count = $commandOutputReceipts.Count
        command_outputs = @($commandOutputReceipts)
        coordinator_registry_peak = $projectedCoordinatorRegistryPeak
        evidence_inventory_byte_count = $evidenceInventoryBytes.Length
        evidence_inventory_sha256 = Get-Sha256Hex -Bytes $evidenceInventoryBytes
        evidence_schema_inventory_sha256 = [string]$terminal.evidence_schema_inventory_sha256
        publication_stage = "OUTPUT_WRITTEN"
        record_contract_manifest_sha256 = $recordContractSha256
        capacity_contract_sha256 = [string]$capacityPreflight.Sha256
        final_continuous_batch_sha256 = [string]$terminal.final_continuous_batch_sha256
        schema = "mrie.ir_s1_rehearsal_output_manifest.v3"
        total_continuous_batches = [int]$terminal.total_continuous_batches
        total_continuous_samples = [int]$terminal.total_continuous_samples
        terminal_byte_count = $terminalBytes.Length
        terminal_sha256 = Get-Sha256Hex -Bytes $terminalBytes
        terminal_slot_token = $terminalSlotToken
    }
    Write-CreateOnceJson `
        -Path (Join-Path $stateRoot "rehearsal-output-manifest.json") `
        -Value $outputManifest
    Assert-RetainedPathIdentities
    $outputManifestPath = Join-Path $stateRoot "rehearsal-output-manifest.json"
    $outputManifestIdentity = Add-RetainedPathIdentity `
        -Path $outputManifestPath `
        -Directory $false `
        -PassThru
    $outputManifestBytes = $outputManifestIdentity.ReadAllBytes($maxRecordBytes)
    $stdoutBytes = New-Object byte[] ($outputManifestBytes.Length + 1)
    [System.Buffer]::BlockCopy(
        $outputManifestBytes,
        0,
        $stdoutBytes,
        0,
        $outputManifestBytes.Length
    )
    $stdoutBytes[$outputManifestBytes.Length] = 10
    $standardOutput = [Console]::OpenStandardOutput()
    $standardOutput.Write($stdoutBytes, 0, $stdoutBytes.Length)
    $standardOutput.Flush()
    exit 0
}
catch {
    $coordinatorFailure = $_
    $coordinatorFailureDiagnostic = New-CoordinatorFailureDiagnostic `
        -ErrorRecord $coordinatorFailure `
        -Stage $coordinatorStage
    if ($null -ne $currentChild) {
        try { $currentChild.Dispose() } catch { }
        $currentChild = $null
    }
    if ($null -ne $jobHandle) {
        try {
            if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -gt 0) {
                [MrieIrS1CoordinatorJob]::Stop($jobHandle)
            }
        }
        catch {
        }
    }
    $coordinatorPreinventoryWritesClosed = (
        $ownsStateRoot -and
        $null -ne $stateRoot -and
        [System.IO.File]::Exists((Join-Path $stateRoot "synthetic-cleanup.json"))
    )
    $postSealPublication = (
        $ownsStateRoot -and
        $null -ne $stateRoot -and
        [System.IO.File]::Exists((Join-Path $stateRoot "evidence-inventory.json"))
    )
    if ($ownsStateRoot -and $null -ne $stateRoot -and -not $postSealPublication -and -not $coordinatorPreinventoryWritesClosed) {
        try {
            $stopPath = Join-Path $stateRoot "stop-request.json"
            if (-not [System.IO.File]::Exists($stopPath)) {
                Write-CreateOnceJson -Path $stopPath -Value ([ordered]@{
                    authorization_payload_sha256 = $payloadSha256
                    failure_diagnostic = $coordinatorFailureDiagnostic
                    reason = "COORDINATOR_FAIL_CLOSED"
                    schema = "mrie.ir_s1_stop_request.v2"
                    slot_token = $stopSlotToken
                })
            }
        }
        catch {
        }
    }
    if ($null -ne $brokerProcess -and -not $brokerProcess.HasExited) {
        try {
            if (-not $brokerProcess.WaitForExit($failurePublicationExitBudgetMilliseconds)) {
                $brokerProcess.Kill()
                $brokerProcess.WaitForExit()
            }
        }
        catch {
        }
    }
    $failureCleanupSucceeded = $true
    if ($ownsStateRoot -and $null -ne $stateRoot -and -not $coordinatorPreinventoryWritesClosed) {
        try {
            if ($null -ne $jobHandle) {
                $zeroWatch = [System.Diagnostics.Stopwatch]::StartNew()
                while (
                    [MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0 -and
                    $zeroWatch.ElapsedMilliseconds -lt 5000
                ) {
                    Start-Sleep -Milliseconds 20
                }
                if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0) {
                    throw "The failed coordinator job did not reconcile to zero."
                }
            }
            $env:TEMP = $reportsPath
            $env:TMP = $reportsPath

            if ($null -ne $temporaryDirectoryIdentity) {
                $temporaryDirectoryIdentity.Revalidate()
                if ([System.IO.Directory]::GetFileSystemEntries($temporaryDirectory).Count -ne 0) {
                    throw "The failed process-temp directory contains an unexpected residual."
                }
                Release-RetainedPathIdentity `
                    -Identity $temporaryDirectoryIdentity `
                    -Delete
                $temporaryDirectoryIdentity = $null
            }
            elseif (
                $null -ne $temporaryDirectory -and
                [System.IO.Directory]::Exists($temporaryDirectory)
            ) {
                throw "An unbound failed process-temp directory remains."
            }
            $processTempCleanupPath = Join-Path $stateRoot "process-temp-cleanup.json"
            if (
                -not $postSealPublication -and
                -not [System.IO.File]::Exists($processTempCleanupPath)
            ) {
                Write-CreateOnceJson -Path $processTempCleanupPath -Value ([ordered]@{
                    active_processes_before_cleanup = 0
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = $RehearsalId
                    authorization_payload_sha256 = $payloadSha256
                    cleanup_writer = "COORDINATOR_AFTER_FAILURE"
                    process_temp_remaining = $false
                    schema = "mrie.ir_s1_process_temp_cleanup.v1"
                })
            }

            if ($null -ne $syntheticDestinationIdentity) {
                $syntheticDestinationIdentity.Revalidate()
                $failureFixturePath = Join-Path $syntheticDestination "fixture.bin"
                $failureSyntheticEntries = @(
                    [System.IO.Directory]::GetFileSystemEntries($syntheticDestination)
                )
                if (
                    $failureSyntheticEntries.Count -ne 1 -or
                    $failureSyntheticEntries[0] -cne $failureFixturePath
                ) {
                    throw "The failed synthetic destination contains an unexpected residual."
                }
                Assert-NoReparseChain -Path $failureFixturePath -LeafIsFile $true | Out-Null
                $failureFixtureIdentity = Add-RetainedPathIdentity `
                    -Path $failureFixturePath `
                    -Directory $false `
                    -Deletable `
                    -PassThru
                $failureFixtureBytes = $failureFixtureIdentity.ReadAllBytes(4)
                if (
                    $failureFixtureBytes.Length -ne 4 -or
                    $failureFixtureBytes[0] -ne 70 -or
                    $failureFixtureBytes[1] -ne 65 -or
                    $failureFixtureBytes[2] -ne 75 -or
                    $failureFixtureBytes[3] -ne 69
                ) {
                    throw "The failed synthetic fixture identity is invalid."
                }
                Release-RetainedPathIdentity -Identity $failureFixtureIdentity -Delete
                Release-RetainedPathIdentity `
                    -Identity $syntheticDestinationIdentity `
                    -Delete
                $syntheticDestinationIdentity = $null
            }
            elseif (
                $null -ne $syntheticDestination -and
                [System.IO.Directory]::Exists($syntheticDestination)
            ) {
                throw "An unbound failed synthetic destination remains."
            }
            $syntheticCleanupPath = Join-Path $stateRoot "synthetic-cleanup.json"
            if (
                -not $postSealPublication -and
                -not [System.IO.File]::Exists($syntheticCleanupPath)
            ) {
                Write-CreateOnceJson -Path $syntheticCleanupPath -Value ([ordered]@{
                    active_processes_before_cleanup = 0
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = $RehearsalId
                    authorization_payload_sha256 = $payloadSha256
                    cleanup_writer = "COORDINATOR_AFTER_FAILURE"
                    coordinator_preinventory_writes_closed = $true
                    schema = "mrie.ir_s1_synthetic_cleanup.v2"
                    synthetic_destination_remaining = $false
                })
            }
        }
        catch {
            $failureCleanupSucceeded = $false
        }
    }
    if (-not $failureCleanupSucceeded) {
        [Console]::Error.WriteLine("IR-S1 coordinator failure cleanup remained conservative.")
    }
    [Console]::Error.WriteLine("IR-S1 coordinator failed closed.")
    exit 1
}
finally {
    if ($null -ne $brokerProcess) {
        $brokerProcess.Dispose()
    }
    if ($null -ne $jobHandle) {
        $jobHandle.Dispose()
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
}
