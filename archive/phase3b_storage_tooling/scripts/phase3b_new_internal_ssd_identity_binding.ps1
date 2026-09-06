#Requires -Version 5.1

[CmdletBinding()]
param([switch]$DefineOnly)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$schemaVersion = "mrie.phase3b.new_internal_ssd.identity_binding.v1"
$expectedDiskNumber = 1
$expectedFriendlyName = "Samsung SSD 990 PRO 1TB"
$expectedFirmware = "8B2QJXD7"
$minimumExpectedBytes = [UInt64]999000000000
$maximumExpectedBytes = [UInt64]1001000000000

function Get-TrimmedText {
    param([AllowNull()][object]$Value)

    if ($null -eq $Value) {
        return $null
    }
    $text = ([string]$Value).Trim().Trim([char]0)
    if ($text.Length -eq 0) {
        return $null
    }
    return $text
}

function Get-NormalizedIdentityText {
    param([AllowNull()][object]$Value)

    $text = Get-TrimmedText -Value $Value
    if ($null -eq $text) {
        return $null
    }
    return $text.ToUpperInvariant()
}

function Get-NormalizedSerial {
    param([AllowNull()][object]$Value)

    $text = Get-NormalizedIdentityText -Value $Value
    if ($null -eq $text) {
        return $null
    }
    return [System.Text.RegularExpressions.Regex]::Replace($text, "\s+", "")
}

function Get-StringArray {
    param([AllowNull()][object]$Value)

    $values = [System.Collections.Generic.List[string]]::new()
    foreach ($item in @($Value)) {
        $text = Get-TrimmedText -Value $item
        if ($null -ne $text) {
            $values.Add($text)
        }
    }
    $array = $values.ToArray()
    [Array]::Sort($array, [StringComparer]::OrdinalIgnoreCase)
    return @($array)
}

function Get-NormalizedIdentityArray {
    param([AllowNull()][object]$Value)

    $unique = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($item in @($Value)) {
        $text = Get-NormalizedIdentityText -Value $item
        if ($null -ne $text) {
            [void]$unique.Add($text)
        }
    }
    $array = @($unique)
    [Array]::Sort($array, [StringComparer]::Ordinal)
    return @($array)
}

function Get-Sha256Hex {
    param([Parameter(Mandatory = $true)][string]$Text)

    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
        $digest = $sha.ComputeHash($bytes)
        return ([BitConverter]::ToString($digest)).Replace("-", "")
    }
    finally {
        $sha.Dispose()
    }
}

function Stop-IdentityBinding {
    param(
        [Parameter(Mandatory = $true)][string]$ReasonCode,
        [Parameter(Mandatory = $true)][string]$Message
    )

    $exception = [InvalidOperationException]::new($Message)
    $exception.Data["MRIE_REASON_CODE"] = $ReasonCode
    throw $exception
}

function Get-RequiredProperty {
    param(
        [Parameter(Mandatory = $true)][object]$InputObject,
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$ReasonCode
    )

    if ($InputObject -is [Collections.IDictionary]) {
        if (-not $InputObject.Contains($Name) -or $null -eq $InputObject[$Name]) {
            Stop-IdentityBinding $ReasonCode "Required dictionary key '$Name' was unavailable."
        }
        return $InputObject[$Name]
    }

    $property = $InputObject.PSObject.Properties[$Name]
    if ($null -eq $property -or $null -eq $property.Value) {
        Stop-IdentityBinding $ReasonCode "Required object property '$Name' was unavailable."
    }
    return $property.Value
}

function Get-RequiredBoolean {
    param(
        [Parameter(Mandatory = $true)][object]$InputObject,
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$ReasonCode
    )

    $value = Get-RequiredProperty -InputObject $InputObject -Name $Name -ReasonCode $ReasonCode
    if ($value -isnot [bool]) {
        Stop-IdentityBinding $ReasonCode "Required property '$Name' was not Boolean."
    }
    return [bool]$value
}

function Get-RequiredUInt64 {
    param(
        [Parameter(Mandatory = $true)][object]$InputObject,
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$ReasonCode
    )

    $value = Get-RequiredProperty -InputObject $InputObject -Name $Name -ReasonCode $ReasonCode
    $parsed = [UInt64]0
    if (-not [UInt64]::TryParse(
            ([string]$value),
            [Globalization.NumberStyles]::Integer,
            [Globalization.CultureInfo]::InvariantCulture,
            [ref]$parsed
        )) {
        Stop-IdentityBinding $ReasonCode "Required property '$Name' was not an unsigned integer."
    }
    return $parsed
}

function Get-RequiredSingleton {
    param(
        [AllowEmptyCollection()][object[]]$Items,
        [Parameter(Mandatory = $true)][string]$ReasonCode,
        [Parameter(Mandatory = $true)][string]$Message
    )

    $array = @($Items)
    if ($array.Count -ne 1) {
        Stop-IdentityBinding $ReasonCode $Message
    }
    return $array[0]
}

function Get-EffectiveTokenObservation {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    if ($null -eq $identity -or $null -eq $identity.User) {
        Stop-IdentityBinding "TOKEN_IDENTITY_UNAVAILABLE" "The effective Windows token identity was unavailable."
    }
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    $isAdministrator = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $userSid = $identity.User.Value
    $isSystem = $userSid -eq "S-1-5-18"
    $whoamiOutput = @(C:\Windows\System32\whoami.exe /groups /fo csv /nh 2>&1)
    if ($LASTEXITCODE -ne 0) {
        Stop-IdentityBinding "TOKEN_INTEGRITY_QUERY_FAILED" "The trusted whoami integrity query failed."
    }
    $integrityMatches = [System.Text.RegularExpressions.Regex]::Matches(
        ($whoamiOutput -join "`n"),
        "S-1-16-[0-9]+"
    )
    $integritySids = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($match in $integrityMatches) {
        [void]$integritySids.Add($match.Value)
    }
    if ($integritySids.Count -ne 1) {
        Stop-IdentityBinding "TOKEN_INTEGRITY_CARDINALITY_INVALID" "Exactly one mandatory-integrity SID was not observed."
    }
    $integritySid = @($integritySids)[0]
    $integrityRid = [int](($integritySid -split "-")[-1])
    $highIntegrityObserved = $integrityRid -ge 12288
    $approvedNonElevatedIntegrity = $integrityRid -le 8192

    return [ordered]@{
        user_sid_reference             = "SID_SHA256:" + (Get-Sha256Hex -Text $userSid)
        administrator_effective       = [bool]$isAdministrator
        system_effective              = [bool]$isSystem
        high_integrity_observed       = [bool]$highIntegrityObserved
        integrity_sid_observed        = $integritySid
        integrity_rid_observed        = $integrityRid
        approved_non_elevated_integrity = [bool]$approvedNonElevatedIntegrity
    }
}

function Assert-PreliminarySelector {
    param([Parameter(Mandatory = $true)][object]$Disk)

    $operational = @(Get-StringArray -Value $Disk.OperationalStatus)
    $diskNumber = Get-RequiredUInt64 -InputObject $Disk -Name "Number" -ReasonCode "DISK_NUMBER_MISSING"
    $partitionCount = Get-RequiredUInt64 -InputObject $Disk -Name "NumberOfPartitions" -ReasonCode "PARTITION_COUNT_MISSING"
    $isBoot = Get-RequiredBoolean -InputObject $Disk -Name "IsBoot" -ReasonCode "BOOT_ROLE_MISSING"
    $isSystem = Get-RequiredBoolean -InputObject $Disk -Name "IsSystem" -ReasonCode "SYSTEM_ROLE_MISSING"
    $size = Get-RequiredUInt64 -InputObject $Disk -Name "Size" -ReasonCode "DISK_SIZE_MISSING"
    if ($diskNumber -ne [UInt64]$expectedDiskNumber) {
        Stop-IdentityBinding "VOLATILE_ALIAS_DRIFT" "The preliminary Disk 1 locator changed."
    }
    if ((Get-TrimmedText $Disk.FriendlyName) -ne $expectedFriendlyName) {
        Stop-IdentityBinding "MODEL_SELECTOR_MISMATCH" "The friendly-name selector did not match."
    }
    if ((Get-TrimmedText $Disk.BusType) -ne "NVMe") {
        Stop-IdentityBinding "BUS_SELECTOR_MISMATCH" "The prospective device is not NVMe."
    }
    if ((Get-TrimmedText $Disk.PartitionStyle) -ne "RAW") {
        Stop-IdentityBinding "LAYOUT_SELECTOR_MISMATCH" "The prospective device is no longer RAW."
    }
    if ($partitionCount -ne 0) {
        Stop-IdentityBinding "PARTITION_SELECTOR_MISMATCH" "The prospective device no longer has zero partitions."
    }
    if ($isBoot -or $isSystem) {
        Stop-IdentityBinding "SYSTEM_ROLE_SELECTOR_MISMATCH" "The prospective device has a boot or system role."
    }
    if ((Get-TrimmedText $Disk.HealthStatus) -ne "Healthy") {
        Stop-IdentityBinding "HEALTH_SELECTOR_MISMATCH" "The prospective device is not Healthy."
    }
    if ($operational.Count -ne 1 -or $operational[0] -ne "Online") {
        Stop-IdentityBinding "OPERATIONAL_SELECTOR_MISMATCH" "The prospective disk is not exactly Online."
    }
    if ($size -lt $minimumExpectedBytes -or $size -gt $maximumExpectedBytes) {
        Stop-IdentityBinding "CAPACITY_SELECTOR_MISMATCH" "The prospective device is outside the frozen nominal 1 TB range."
    }
}

function Convert-ProviderIdentitySnapshot {
    param(
        [Parameter(Mandatory = $true)][object]$Disk,
        [Parameter(Mandatory = $true)][object]$PhysicalDisk,
        [Parameter(Mandatory = $true)][object]$Win32Disk,
        [Parameter(Mandatory = $true)][object]$PnpDevice,
        [Parameter(Mandatory = $true)][object]$LocationProperty,
        [Parameter(Mandatory = $true)][int]$ExpectedDiskNumber
    )

    $disk = $Disk
    $physical = $PhysicalDisk
    $win32 = $Win32Disk
    $pnp = $PnpDevice
    Assert-PreliminarySelector -Disk $disk
    $pnpInstanceId = Get-TrimmedText -Value $win32.PNPDeviceID
    if ($null -eq $pnpInstanceId) {
        Stop-IdentityBinding "PNP_ID_MISSING" "The PnP device-instance ID was unavailable."
    }

    $locationProperties = @($LocationProperty)
    if ($locationProperties.Count -ne 1) {
        Stop-IdentityBinding "PNP_LOCATION_PROPERTY_CARDINALITY_INVALID" "The PnP location-path lookup did not return one property object."
    }
    $locationPathsRaw = @(Get-StringArray -Value $locationProperties[0].Data)
    $locationPaths = @(Get-NormalizedIdentityArray -Value $locationProperties[0].Data)
    if ($locationPaths.Count -eq 0) {
        Stop-IdentityBinding "PNP_LOCATION_PATH_MISSING" "No PnP location path was returned."
    }

    $diskNumber = Get-RequiredUInt64 -InputObject $disk -Name "Number" -ReasonCode "DISK_NUMBER_MISSING"
    $physicalDeviceId = Get-RequiredUInt64 -InputObject $physical -Name "DeviceId" -ReasonCode "PHYSICAL_DEVICE_ID_MISSING"
    $win32Index = Get-RequiredUInt64 -InputObject $win32 -Name "Index" -ReasonCode "WIN32_INDEX_MISSING"
    if ($diskNumber -ne [UInt64]$ExpectedDiskNumber -or $physicalDeviceId -ne $diskNumber -or $win32Index -ne $diskNumber) {
        Stop-IdentityBinding "PROVIDER_DEVICE_MAPPING_MISMATCH" "Disk, physical-disk, and Win32 device indexes did not map to one device."
    }
    if ((Get-NormalizedIdentityText -Value $pnp.InstanceId) -cne (Get-NormalizedIdentityText -Value $pnpInstanceId)) {
        Stop-IdentityBinding "PNP_INSTANCE_MAPPING_MISMATCH" "The returned PnP instance did not match the Win32 PnP identity."
    }
    if ((Get-TrimmedText -Value $pnp.Class) -ne "DiskDrive") {
        Stop-IdentityBinding "PNP_CLASS_MISMATCH" "The returned PnP object was not a disk drive."
    }

    $diskSerial = Get-NormalizedSerial -Value $disk.SerialNumber
    $physicalSerial = Get-NormalizedSerial -Value $physical.SerialNumber
    $win32Serial = Get-NormalizedSerial -Value $win32.SerialNumber
    if ($null -eq $diskSerial -or $null -eq $physicalSerial -or $null -eq $win32Serial) {
        Stop-IdentityBinding "SERIAL_PROVIDER_VALUE_MISSING" "Every required serial provider must return a value."
    }
    $serials = @(
        @($diskSerial, $physicalSerial, $win32Serial) |
            Where-Object { $null -ne $_ } |
            Select-Object -Unique
    )
    if ($serials.Count -ne 1) {
        Stop-IdentityBinding "SERIAL_PROVIDER_DISAGREEMENT" "The storage providers did not return one consistent serial."
    }

    $diskUniqueId = Get-TrimmedText -Value $disk.UniqueId
    $diskUniqueIdFormat = Get-TrimmedText -Value $disk.UniqueIdFormat
    $physicalUniqueId = Get-TrimmedText -Value $physical.UniqueId
    $physicalUniqueIdFormat = Get-TrimmedText -Value $physical.UniqueIdFormat
    $diskPath = Get-TrimmedText -Value $disk.Path
    $physicalObjectId = Get-TrimmedText -Value $physical.ObjectId
    $win32DeviceId = Get-TrimmedText -Value $win32.DeviceID
    foreach ($required in @(
            $diskUniqueId,
            $diskUniqueIdFormat,
            $physicalUniqueId,
            $physicalUniqueIdFormat,
            $diskPath,
            $physicalObjectId,
            $win32DeviceId
        )) {
        if ($null -eq $required) {
            Stop-IdentityBinding "STABLE_IDENTITY_FIELD_MISSING" "A required provider-qualified identity field was unavailable."
        }
    }

    $firmwareValues = @(
        @(
            (Get-NormalizedIdentityText -Value $physical.FirmwareVersion),
            (Get-NormalizedIdentityText -Value $win32.FirmwareRevision)
        ) |
            Where-Object { $null -ne $_ } |
            Select-Object -Unique
    )
    if ($null -eq (Get-NormalizedIdentityText -Value $physical.FirmwareVersion) -or
        $null -eq (Get-NormalizedIdentityText -Value $win32.FirmwareRevision)) {
        Stop-IdentityBinding "FIRMWARE_PROVIDER_VALUE_MISSING" "Both required firmware providers must return a value."
    }
    if ($firmwareValues.Count -ne 1 -or $firmwareValues[0] -cne $expectedFirmware) {
        Stop-IdentityBinding "FIRMWARE_PROVIDER_DISAGREEMENT" "The firmware providers did not agree with the frozen selector."
    }

    $sizes = @(
        @(
            (Get-RequiredUInt64 -InputObject $disk -Name "Size" -ReasonCode "DISK_SIZE_MISSING"),
            (Get-RequiredUInt64 -InputObject $physical -Name "Size" -ReasonCode "PHYSICAL_SIZE_MISSING"),
            (Get-RequiredUInt64 -InputObject $win32 -Name "Size" -ReasonCode "WIN32_SIZE_MISSING")
        ) |
            Select-Object -Unique
    )
    if ($sizes.Count -ne 1) {
        Stop-IdentityBinding "SIZE_PROVIDER_DISAGREEMENT" "The storage providers did not agree on exact byte capacity."
    }
    if ((Get-TrimmedText $physical.BusType) -ne "NVMe" -or (Get-TrimmedText $physical.MediaType) -ne "SSD") {
        Stop-IdentityBinding "PHYSICAL_CLASS_MISMATCH" "The physical provider did not report an NVMe SSD."
    }
    if ((Get-TrimmedText $physical.HealthStatus) -ne "Healthy") {
        Stop-IdentityBinding "PHYSICAL_HEALTH_MISMATCH" "The physical provider did not report Healthy."
    }
    $physicalOperational = @(Get-StringArray -Value $physical.OperationalStatus)
    if ($physicalOperational.Count -ne 1 -or $physicalOperational[0] -ne "OK") {
        Stop-IdentityBinding "PHYSICAL_OPERATIONAL_MISMATCH" "The physical provider did not report exactly OK."
    }
    if ((Get-TrimmedText $win32.Status) -ne "OK" -or (Get-TrimmedText $pnp.Status) -ne "OK") {
        Stop-IdentityBinding "DEVICE_STATUS_MISMATCH" "Win32 or PnP did not report OK."
    }
    if ((Get-NormalizedIdentityText -Value $physical.FriendlyName) -cne $expectedFriendlyName.ToUpperInvariant() -or
        (Get-NormalizedIdentityText -Value $win32.Model) -cne $expectedFriendlyName.ToUpperInvariant()) {
        Stop-IdentityBinding "MODEL_PROVIDER_DISAGREEMENT" "The physical and Win32 model providers did not agree with the frozen selector."
    }

    $tuple = [ordered]@{
        serial_normalized          = $serials[0]
        disk_unique_id             = $diskUniqueId
        disk_unique_id_format      = $diskUniqueIdFormat
        physical_unique_id         = $physicalUniqueId
        physical_unique_id_format  = $physicalUniqueIdFormat
        disk_path                  = $diskPath
        pnp_device_instance_id     = $pnpInstanceId
        pnp_location_paths         = @($locationPaths)
        physical_object_id         = $physicalObjectId
        exact_size_bytes           = [UInt64]$sizes[0]
        storage_disk_number_alias  = [UInt64]$diskNumber
        physical_device_id_alias   = [UInt64]$physicalDeviceId
        win32_index_alias           = [UInt64]$win32Index
        win32_device_id_alias       = $win32DeviceId
        pnp_class                   = Get-TrimmedText -Value $pnp.Class
        friendly_name              = Get-TrimmedText -Value $disk.FriendlyName
        firmware                   = $firmwareValues[0]
        bus_type                   = Get-TrimmedText -Value $disk.BusType
        media_type                 = Get-TrimmedText -Value $physical.MediaType
    }
    $tupleJson = $tuple | Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 5 -Compress

    return [ordered]@{
        identity_tuple_sha256      = Get-Sha256Hex -Text $tupleJson
        identity_tuple             = $tuple
        current_aliases            = [ordered]@{
            disk_number            = [int]$disk.Number
            physical_device_id     = Get-TrimmedText -Value $physical.DeviceId
            win32_device_id        = $win32DeviceId
        }
        corroborating_observations = [ordered]@{
            disk_serial_raw             = Get-TrimmedText -Value $disk.SerialNumber
            physical_serial_raw         = Get-TrimmedText -Value $physical.SerialNumber
            win32_serial_raw            = Get-TrimmedText -Value $win32.SerialNumber
            disk_location               = Get-TrimmedText -Value $disk.Location
            physical_location           = Get-TrimmedText -Value $physical.PhysicalLocation
            win32_model                 = Get-TrimmedText -Value $win32.Model
            win32_interface_type        = Get-TrimmedText -Value $win32.InterfaceType
            win32_media_type            = Get-TrimmedText -Value $win32.MediaType
            disk_health                 = Get-TrimmedText -Value $disk.HealthStatus
            disk_operational            = @(Get-StringArray -Value $disk.OperationalStatus)
            physical_health             = Get-TrimmedText -Value $physical.HealthStatus
            physical_operational        = @($physicalOperational)
            pnp_class                   = Get-TrimmedText -Value $pnp.Class
            pnp_friendly_name           = Get-TrimmedText -Value $pnp.FriendlyName
            pnp_problem                 = Get-TrimmedText -Value $pnp.Problem
            pnp_location_paths_raw      = @($locationPathsRaw)
        }
    }
}

function Read-IdentitySnapshot {
    param([Parameter(Mandatory = $true)][int]$DiskNumber)

    $disk = Get-RequiredSingleton `
        -Items @(Storage\Get-Disk -Number $DiskNumber -ErrorAction Stop) `
        -ReasonCode "DISK_CARDINALITY_INVALID" `
        -Message "The exact disk-number lookup did not return one object."
    $physical = Get-RequiredSingleton `
        -Items @(Storage\Get-PhysicalDisk -DeviceNumber $DiskNumber -ErrorAction Stop) `
        -ReasonCode "PHYSICAL_DISK_CARDINALITY_INVALID" `
        -Message "The physical-disk lookup did not return one object."
    $win32 = Get-RequiredSingleton `
        -Items @(CimCmdlets\Get-CimInstance -ClassName Win32_DiskDrive -Filter "Index = $DiskNumber" -ErrorAction Stop) `
        -ReasonCode "WIN32_DISK_CARDINALITY_INVALID" `
        -Message "The Win32 disk lookup did not return one object."
    $pnpInstanceId = Get-TrimmedText -Value $win32.PNPDeviceID
    if ($null -eq $pnpInstanceId) {
        Stop-IdentityBinding "PNP_ID_MISSING" "The PnP device-instance ID was unavailable."
    }
    $pnp = Get-RequiredSingleton `
        -Items @(PnpDevice\Get-PnpDevice -InstanceId $pnpInstanceId -PresentOnly -ErrorAction Stop) `
        -ReasonCode "PNP_CARDINALITY_INVALID" `
        -Message "The present PnP lookup did not return one object."
    $locationProperty = Get-RequiredSingleton `
        -Items @(PnpDevice\Get-PnpDeviceProperty -InstanceId $pnpInstanceId -KeyName "DEVPKEY_Device_LocationPaths" -ErrorAction Stop) `
        -ReasonCode "PNP_LOCATION_PROPERTY_CARDINALITY_INVALID" `
        -Message "The PnP location-path lookup did not return one property object."

    return Convert-ProviderIdentitySnapshot `
        -Disk $disk `
        -PhysicalDisk $physical `
        -Win32Disk $win32 `
        -PnpDevice $pnp `
        -LocationProperty $locationProperty `
        -ExpectedDiskNumber $DiskNumber
}

function Assert-NonElevatedToken {
    param([Parameter(Mandatory = $true)][object]$Observation)

    $administrator = Get-RequiredBoolean -InputObject $Observation -Name "administrator_effective" -ReasonCode "TOKEN_ADMIN_STATE_MISSING"
    $system = Get-RequiredBoolean -InputObject $Observation -Name "system_effective" -ReasonCode "TOKEN_SYSTEM_STATE_MISSING"
    $highIntegrity = Get-RequiredBoolean -InputObject $Observation -Name "high_integrity_observed" -ReasonCode "TOKEN_INTEGRITY_STATE_MISSING"
    $approvedIntegrity = Get-RequiredBoolean -InputObject $Observation -Name "approved_non_elevated_integrity" -ReasonCode "TOKEN_INTEGRITY_APPROVAL_MISSING"
    if ($administrator -or $system -or $highIntegrity -or -not $approvedIntegrity) {
        Stop-IdentityBinding "ELEVATED_TOKEN_PROHIBITED" "R1A requires a non-elevated, non-SYSTEM effective token."
    }
}

function Assert-IdentityBarrierStable {
    param(
        [Parameter(Mandatory = $true)][object]$First,
        [Parameter(Mandatory = $true)][object]$Second
    )

    if ((Get-TrimmedText -Value $First.identity_tuple_sha256) -cne
        (Get-TrimmedText -Value $Second.identity_tuple_sha256)) {
        Stop-IdentityBinding "IDENTITY_BARRIER_DRIFT" "The exact provider-qualified identity tuple changed across the two barriers."
    }
}

if ($DefineOnly) {
    return
}

$queryStarted = $false
$tokenObservation = $null
$firstSnapshot = $null
$secondSnapshot = $null
$status = "DATA_INSUFFICIENT"
$reasonCodes = [System.Collections.Generic.List[string]]::new()
$failure = $null

try {
    $tokenObservation = Get-EffectiveTokenObservation
    Assert-NonElevatedToken -Observation $tokenObservation
    $queryStarted = $true
    $selectorMatch = Get-RequiredSingleton `
        -Items @(Storage\Get-Disk -Number $expectedDiskNumber -ErrorAction Stop) `
        -ReasonCode "PRELIMINARY_SELECTOR_CARDINALITY_INVALID" `
        -Message "The frozen preliminary selector did not match exactly one disk."
    Assert-PreliminarySelector -Disk $selectorMatch

    $firstSnapshot = Read-IdentitySnapshot -DiskNumber $expectedDiskNumber
    $secondSnapshot = Read-IdentitySnapshot -DiskNumber $expectedDiskNumber
    Assert-IdentityBarrierStable -First $firstSnapshot -Second $secondSnapshot

    $status = "READY_FOR_R1B_FREEZE"
    $reasonCodes.Add("EXACT_IDENTITY_BOUND")
    $reasonCodes.Add("IDENTITY_BARRIER_STABLE")
}
catch {
    $reason = Get-TrimmedText -Value $_.Exception.Data["MRIE_REASON_CODE"]
    if ($null -eq $reason) {
        $reason = "IDENTITY_QUERY_FAILED"
    }
    $reasonCodes.Add($reason)
    $failure = [ordered]@{
        type    = $_.Exception.GetType().FullName
        message = $_.Exception.Message
    }
}

$result = [ordered]@{
    schema_version                 = $schemaVersion
    status                         = $status
    reason_codes                   = @($reasonCodes)
    observed_at_utc                = [DateTime]::UtcNow.ToString("o")
    authority                      = [ordered]@{
        stage                         = "R1A_IDENTITY_BINDING"
        query_started                 = $queryStarted
        authority_consumed            = $queryStarted
        non_elevated_required          = $true
        effective_token                = $tokenObservation
        substantive_r2_queries_issued = $false
        host_mutation_commands_issued = 0
    }
    frozen_preliminary_selector    = [ordered]@{
        disk_number_alias_only = $expectedDiskNumber
        friendly_name          = $expectedFriendlyName
        firmware              = $expectedFirmware
        bus_type              = "NVMe"
        minimum_size_bytes    = $minimumExpectedBytes
        maximum_size_bytes    = $maximumExpectedBytes
        partition_style       = "RAW"
        partition_count       = 0
        is_boot               = $false
        is_system             = $false
        health                = "Healthy"
    }
    first_identity_barrier         = $firstSnapshot
    second_identity_barrier        = $secondSnapshot
    failure                        = $failure
    unchanged_host_assertion       = [ordered]@{
        storage_layout_changed    = $false
        namespace_changed         = $false
        security_changed          = $false
        configuration_changed     = $false
        raw_sector_or_content_read = $false
    }
}

$json = $result | Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 12 -Compress
[Console]::Out.WriteLine($json)
if ($status -ne "READY_FOR_R1B_FREEZE") {
    exit 2
}
