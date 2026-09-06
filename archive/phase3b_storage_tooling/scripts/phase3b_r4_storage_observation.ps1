[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [Collections.IDictionary]$InvocationGate
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ExpectedFriendlyName = 'Samsung SSD 990 PRO 1TB'
$ExpectedFirmware = '8B2QJXD7'
$ExpectedSerial = '0025_3845_6141_9547.'
$ExpectedUniqueId = 'eui.0025384561419547'
$ExpectedSize = [UInt64]1000204886016
$ExpectedLogicalSectorSize = [UInt32]512
$ExpectedPhysicalSectorSize = [UInt32]4096
$ExpectedPath = '\\?\scsi#disk&ven_nvme&prod_samsung_ssd_990#5&e9e4346&0&000000#{53f56307-b6bf-11d0-94f2-00a0c91efb8b}'
$ExpectedLocation = 'Integrated : Bus 1 : Device 0 : Function 0 : Adapter 1'
$ExpectedPnpId = 'SCSI\DISK&VEN_NVME&PROD_SAMSUNG_SSD_990\5&E9E4346&0&000000'
$ExpectedDiskGuid = '{95efed31-6b17-4f6c-b270-d16290a97db1}'
$ExpectedMsrPartitionGuid = '{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}'
$ExpectedMsrOffset = [UInt64]17408
$ExpectedMsrSize = [UInt64]16759808
$ExpectedDataPartitionGuid = '{73d9852e-d279-4337-8375-6da66d762103}'
$ExpectedDataPartitionNumber = 2
$ExpectedDataPartitionOffset = [UInt64]16777216
$ExpectedDataPartitionSize = [UInt64]1000187363328
$ExpectedVolumeUniqueId = '\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\'
$ExpectedVolumeObjectId = '{1}\WINDOWS-QOMNG6Q\root/Microsoft/Windows/Storage/Providers_v2\WSP_Volume.ObjectId="{2259b5cd-7405-11f1-9944-806e6f6e6963}:VO:\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}"'
$ExpectedVolumeSize = [UInt64]1000187359232
$VolumeLabel = 'MRIE_SECURE'
$DriveLetter = 'M'
$BasicDataGuid = '{EBD0A0A2-B9E5-4433-87C0-68B6B72699C7}'
$MsrGuid = '{E3C9E316-0B5C-4DB8-817D-F92DF00215AE}'
$ExpectedPowerShellHome = 'C:\Windows\System32\WindowsPowerShell\v1.0'
$ExpectedPowerShellExe = $ExpectedPowerShellHome + '\powershell.exe'
$ExpectedModuleRoot = $ExpectedPowerShellHome + '\Modules'
$ExpectedGateSchema = 'mrie.phase3b.r4.storage-helper-gate.v1'

class MrieAssertionException : System.Exception {
    [string]$ReasonCode

    MrieAssertionException([string]$ReasonCode) : base('MRIE_ASSERTION_FAILED') {
        $this.ReasonCode = $ReasonCode
    }
}

function Convert-DiskRecord {
    param([Parameter(Mandatory)]$Disk)

    [ordered]@{
        number = [int]$Disk.Number
        friendly_name = [string]$Disk.FriendlyName
        serial_number = [string]$Disk.SerialNumber
        unique_id = [string]$Disk.UniqueId
        unique_id_format = [string]$Disk.UniqueIdFormat
        path = [string]$Disk.Path
        location = [string]$Disk.Location
        bus_type = [string]$Disk.BusType
        partition_style = [string]$Disk.PartitionStyle
        partition_count = [int]$Disk.NumberOfPartitions
        is_boot = [bool]$Disk.IsBoot
        is_system = [bool]$Disk.IsSystem
        is_offline = [bool]$Disk.IsOffline
        is_read_only = [bool]$Disk.IsReadOnly
        is_clustered = [bool]$Disk.IsClustered
        is_highly_available = [bool]$Disk.IsHighlyAvailable
        health_status = [string]$Disk.HealthStatus
        operational_status = @($Disk.OperationalStatus | ForEach-Object { [string]$_ })
        size_bytes = [UInt64]$Disk.Size
        allocated_size = [UInt64]$Disk.AllocatedSize
        largest_free_extent = [UInt64]$Disk.LargestFreeExtent
        logical_sector_size = [UInt32]$Disk.LogicalSectorSize
        physical_sector_size = [UInt32]$Disk.PhysicalSectorSize
        guid = [string]$Disk.Guid
    }
}

function Convert-PartitionRecord {
    param([Parameter(Mandatory)]$Partition)

    [ordered]@{
        disk_number = [int]$Partition.DiskNumber
        number = [int]$Partition.PartitionNumber
        guid = [string]$Partition.Guid
        gpt_type = [string]$Partition.GptType
        type = [string]$Partition.Type
        offset = [UInt64]$Partition.Offset
        size_bytes = [UInt64]$Partition.Size
        drive_letter = [string]$Partition.DriveLetter
        access_paths = @($Partition.AccessPaths | ForEach-Object { [string]$_ } | Sort-Object)
        is_active = [bool]$Partition.IsActive
        is_boot = [bool]$Partition.IsBoot
        is_hidden = [bool]$Partition.IsHidden
        is_offline = [bool]$Partition.IsOffline
        is_read_only = [bool]$Partition.IsReadOnly
        is_shadow_copy = [bool]$Partition.IsShadowCopy
        is_system = [bool]$Partition.IsSystem
    }
}

function Convert-VolumeRecord {
    param([Parameter(Mandatory)]$Volume)

    [ordered]@{
        unique_id = [string]$Volume.UniqueId
        object_id = [string]$Volume.ObjectId
        path = [string]$Volume.Path
        drive_letter = [string]$Volume.DriveLetter
        label = [string]$Volume.FileSystemLabel
        filesystem = [string]$Volume.FileSystemType
        allocation_unit_size = [UInt32]$Volume.AllocationUnitSize
        size_bytes = [UInt64]$Volume.Size
        remaining_bytes = [UInt64]$Volume.SizeRemaining
        drive_type = [string]$Volume.DriveType
        health_status = [string]$Volume.HealthStatus
        operational_status = @($Volume.OperationalStatus | ForEach-Object { [string]$_ })
    }
}

function Assert-Exact {
    param(
        [Parameter(Mandatory)][bool]$Condition,
        [Parameter(Mandatory)][string]$ReasonCode
    )

    if (-not $Condition) {
        throw [MrieAssertionException]::new($ReasonCode)
    }
}

$Stage = 'START'
$Started = [DateTime]::UtcNow.ToString('o')
$TrustedCommandRecords = @()
$GateRecord = $null

try {
    $Stage = 'INVOCATION_GATE'
    $ExpectedGateKeys = @(
        'schema', 'attempt_id', 'audit_source_sha256',
        'controller_handoff_sha256', 'nonce'
    )
    Assert-Exact ($InvocationGate.Count -eq $ExpectedGateKeys.Count) 'INVOCATION_GATE_KEYS_INVALID'
    foreach ($GateKey in $ExpectedGateKeys) {
        Assert-Exact ($InvocationGate.Contains($GateKey)) 'INVOCATION_GATE_KEYS_INVALID'
        Assert-Exact ($InvocationGate[$GateKey] -is [string]) 'INVOCATION_GATE_VALUE_TYPE_INVALID'
    }
    $GateSchema = [string]$InvocationGate['schema']
    $GateAttemptId = [string]$InvocationGate['attempt_id']
    $GateAuditHash = [string]$InvocationGate['audit_source_sha256']
    $GateControllerHash = [string]$InvocationGate['controller_handoff_sha256']
    $GateNonce = [string]$InvocationGate['nonce']
    Assert-Exact ([string]::IsNullOrEmpty([string]$PSCommandPath)) 'INVOCATION_GATE_DIRECT_FILE_EXECUTION_REJECTED'
    Assert-Exact ([string]::IsNullOrEmpty([string]$MyInvocation.MyCommand.Path)) 'INVOCATION_GATE_PATH_COMMAND_REJECTED'
    Assert-Exact ($GateSchema -ceq $ExpectedGateSchema) 'INVOCATION_GATE_SCHEMA_INVALID'
    Assert-Exact ([regex]::IsMatch($GateAttemptId, '\A[0-9a-f]{32}\z')) 'INVOCATION_GATE_ATTEMPT_INVALID'
    Assert-Exact ([regex]::IsMatch($GateAuditHash, '\A[A-F0-9]{64}\z')) 'INVOCATION_GATE_AUDIT_HASH_INVALID'
    Assert-Exact ([regex]::IsMatch($GateControllerHash, '\A[A-F0-9]{64}\z')) 'INVOCATION_GATE_CONTROLLER_HASH_INVALID'
    Assert-Exact ([regex]::IsMatch($GateNonce, '\A[A-F0-9]{64}\z')) 'INVOCATION_GATE_NONCE_INVALID'
    $Sha256 = [Security.Cryptography.SHA256]::Create()
    try {
        $NonceHash = [BitConverter]::ToString(
            $Sha256.ComputeHash([Text.Encoding]::ASCII.GetBytes($GateNonce))
        ).Replace('-', '')
    }
    finally {
        $Sha256.Dispose()
    }
    $GateRecord = [ordered]@{
        schema = $GateSchema
        attempt_id = $GateAttemptId
        audit_source_sha256 = $GateAuditHash
        controller_handoff_sha256 = $GateControllerHash
        nonce_sha256 = $NonceHash
    }

    $Stage = 'TRUSTED_RUNTIME'
    $ProcessPath = [Diagnostics.Process]::GetCurrentProcess().MainModule.FileName
    Assert-Exact ([IntPtr]::Size -eq 8) 'POWERSHELL_PROCESS_NOT_64_BIT'
    Assert-Exact (
        [string]::Equals(
            [string]$ProcessPath,
            $ExpectedPowerShellExe,
            [StringComparison]::OrdinalIgnoreCase
        )
    ) 'POWERSHELL_PROCESS_PATH_DRIFT'
    Assert-Exact ([string]$PSHOME -ceq $ExpectedPowerShellHome) 'POWERSHELL_HOME_DRIFT'
    Assert-Exact (
        ([int]$PSVersionTable.PSVersion.Major -eq 5) -and
        ([int]$PSVersionTable.PSVersion.Minor -eq 1)
    ) 'POWERSHELL_VERSION_DRIFT'
    Assert-Exact (
        [string]$ExecutionContext.SessionState.LanguageMode -ceq 'FullLanguage'
    ) 'POWERSHELL_LANGUAGE_MODE_DRIFT'
    $env:PSModulePath = $ExpectedModuleRoot
    $PSModuleAutoLoadingPreference = 'None'
    $ModuleManifests = [ordered]@{
        'Microsoft.PowerShell.Utility' = $ExpectedModuleRoot + '\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1'
        'Storage' = $ExpectedModuleRoot + '\Storage\Storage.psd1'
        'CimCmdlets' = $ExpectedModuleRoot + '\CimCmdlets\CimCmdlets.psd1'
        'PnpDevice' = $ExpectedModuleRoot + '\PnpDevice\PnpDevice.psd1'
    }
    foreach ($Manifest in $ModuleManifests.Values) {
        Assert-Exact ([IO.File]::Exists([string]$Manifest)) 'TRUSTED_MODULE_MANIFEST_MISSING'
        [void](Microsoft.PowerShell.Core\Import-Module -Name ([string]$Manifest) -Force -ErrorAction Stop)
    }
    $CommandNames = @(
        'Storage\Get-Disk',
        'Storage\Get-Partition',
        'Storage\Get-Volume',
        'Storage\Get-PhysicalDisk',
        'Storage\Get-StoragePool',
        'Storage\Get-VirtualDisk',
        'PnpDevice\Get-PnpDevice',
        'CimCmdlets\Get-CimInstance'
    )
    foreach ($CommandName in $CommandNames) {
        $Resolved = @(Microsoft.PowerShell.Core\Get-Command -Name $CommandName -ErrorAction Stop)
        Assert-Exact ($Resolved.Count -eq 1) 'TRUSTED_COMMAND_MATCH_COUNT_INVALID'
        Assert-Exact (-not [string]::IsNullOrWhiteSpace([string]$Resolved[0].Module.Path)) 'TRUSTED_COMMAND_MODULE_PATH_ABSENT'
        $ExpectedCommandModulePath = if ($CommandName.StartsWith('Storage\', [StringComparison]::Ordinal)) {
            [string]$ModuleManifests['Storage']
        }
        elseif ($CommandName.StartsWith('PnpDevice\', [StringComparison]::Ordinal)) {
            [string]$ModuleManifests['PnpDevice']
        }
        else {
            [string]$ModuleManifests['CimCmdlets']
        }
        Assert-Exact (
            [string]::Equals(
                [string]$Resolved[0].Module.Path,
                $ExpectedCommandModulePath,
                [StringComparison]::OrdinalIgnoreCase
            )
        ) 'TRUSTED_COMMAND_MODULE_PATH_DRIFT'
        $TrustedCommandRecords += [ordered]@{
            name = $CommandName
            module_name = [string]$Resolved[0].ModuleName
            module_version = [string]$Resolved[0].Module.Version
            module_path = [string]$Resolved[0].Module.Path
        }
    }

    $Stage = 'EXACT_DISK'
    $DiskMatches = @(Storage\Get-Disk -UniqueId $ExpectedUniqueId -ErrorAction Stop)
    Assert-Exact ($DiskMatches.Count -eq 1) 'EXACT_DISK_MATCH_COUNT_INVALID'
    $DiskRecords = @($DiskMatches | ForEach-Object { Convert-DiskRecord $_ })
    $Disk = $DiskMatches[0]
    $Stage = 'EXACT_DISK_IDENTITY_BARRIER'
    Assert-Exact ([string]$Disk.FriendlyName -ceq $ExpectedFriendlyName) 'DISK_FRIENDLY_NAME_DRIFT'
    Assert-Exact ([string]$Disk.SerialNumber -ceq $ExpectedSerial) 'DISK_SERIAL_DRIFT'
    Assert-Exact ([string]$Disk.UniqueId -ceq $ExpectedUniqueId) 'DISK_UNIQUE_ID_DRIFT'
    Assert-Exact ([string]$Disk.Path -ceq $ExpectedPath) 'DISK_PATH_DRIFT'
    Assert-Exact ([string]$Disk.Location -ceq $ExpectedLocation) 'DISK_LOCATION_DRIFT'
    Assert-Exact ([string]$Disk.BusType -ceq 'NVMe') 'DISK_BUS_TYPE_DRIFT'
    Assert-Exact ([UInt64]$Disk.Size -eq $ExpectedSize) 'DISK_SIZE_DRIFT'
    Assert-Exact ([UInt32]$Disk.LogicalSectorSize -eq $ExpectedLogicalSectorSize) 'DISK_LOGICAL_SECTOR_DRIFT'
    Assert-Exact ([UInt32]$Disk.PhysicalSectorSize -eq $ExpectedPhysicalSectorSize) 'DISK_PHYSICAL_SECTOR_DRIFT'

    $Partitions = @()
    $PartitionRecords = @()
    $MsrMatches = @()
    $DataMatches = @()
    $VolumeMatches = @()
    $VolumeRecords = @()
    $PhysicalMatches = @()
    $PhysicalRecords = @()
    $PoolRecords = @()
    $VirtualDiskRecords = @()
    $PnpRecords = @()
    $Win32DiskRecords = @()

    if ($DiskMatches.Count -eq 1) {
        $Stage = 'PARTITIONS'
        $Partitions = @(Storage\Get-Partition -Disk $Disk -ErrorAction Stop | Sort-Object PartitionNumber)
        $PartitionRecords = @($Partitions | ForEach-Object { Convert-PartitionRecord $_ })
        $MsrMatches = @($Partitions | Where-Object { [string]$_.Guid -ieq $ExpectedMsrPartitionGuid })
        $DataMatches = @($Partitions | Where-Object { [string]$_.Guid -ieq $ExpectedDataPartitionGuid })

        if ($DataMatches.Count -eq 1) {
            $Stage = 'VOLUME'
            $VolumeMatches = @(Storage\Get-Volume -Partition $DataMatches[0] -ErrorAction Stop)
            $VolumeRecords = @($VolumeMatches | ForEach-Object { Convert-VolumeRecord $_ })
        }

        $Stage = 'PHYSICAL_DISK'
        $PhysicalMatches = @(Storage\Get-PhysicalDisk -UniqueId $ExpectedUniqueId -ErrorAction Stop)
        $PhysicalRecords = @($PhysicalMatches | ForEach-Object {
            [ordered]@{
                friendly_name = [string]$_.FriendlyName
                serial_number = [string]$_.SerialNumber
                unique_id = [string]$_.UniqueId
                bus_type = [string]$_.BusType
                media_type = [string]$_.MediaType
                size_bytes = [UInt64]$_.Size
                health_status = [string]$_.HealthStatus
                operational_status = @($_.OperationalStatus | ForEach-Object { [string]$_ })
                is_partial = [bool]$_.IsPartial
                object_id = [string]$_.ObjectId
            }
        })
        if ($PhysicalMatches.Count -eq 1) {
            $Stage = 'STORAGE_ASSOCIATIONS'
            $PoolRecords = @(
                Storage\Get-StoragePool -PhysicalDisk $PhysicalMatches[0] -ErrorAction Stop |
                    ForEach-Object {
                        [ordered]@{
                            object_id = [string]$_.ObjectId
                            friendly_name = [string]$_.FriendlyName
                            is_primordial = [bool]$_.IsPrimordial
                            health_status = [string]$_.HealthStatus
                        }
                    }
            )
            $VirtualDiskRecords = @(
                Storage\Get-VirtualDisk -PhysicalDisk $PhysicalMatches[0] -ErrorAction Stop |
                    ForEach-Object {
                        [ordered]@{
                            object_id = [string]$_.ObjectId
                            friendly_name = [string]$_.FriendlyName
                            health_status = [string]$_.HealthStatus
                        }
                    }
            )
        }

        $Stage = 'PNP_AND_CIM'
        $PnpRecords = @(
            PnpDevice\Get-PnpDevice -InstanceId $ExpectedPnpId -PresentOnly -ErrorAction Stop |
                ForEach-Object {
                    [ordered]@{
                        instance_id = [string]$_.InstanceId
                        friendly_name = [string]$_.FriendlyName
                        class = [string]$_.Class
                        status = [string]$_.Status
                    }
                }
        )
        $Win32DiskRecords = @(
            CimCmdlets\Get-CimInstance -ClassName Win32_DiskDrive -Filter "Index = $([int]$Disk.Number)" -ErrorAction Stop |
                ForEach-Object {
                    [ordered]@{
                        index = [UInt32]$_.Index
                        model = [string]$_.Model
                        firmware = [string]$_.FirmwareRevision
                        serial_number = [string]$_.SerialNumber
                        pnp_device_id = [string]$_.PNPDeviceID
                        media_type = [string]$_.MediaType
                        size_bytes = [UInt64]$_.Size
                    }
                }
        )
    }

    $Stage = 'EXACT_IDENTITY_BARRIER'
    $Disk = $DiskMatches[0]
    Assert-Exact ([string]$Disk.FriendlyName -ceq $ExpectedFriendlyName) 'DISK_FRIENDLY_NAME_DRIFT'
    Assert-Exact ([string]$Disk.SerialNumber -ceq $ExpectedSerial) 'DISK_SERIAL_DRIFT'
    Assert-Exact ([string]$Disk.UniqueId -ceq $ExpectedUniqueId) 'DISK_UNIQUE_ID_DRIFT'
    Assert-Exact ([string]$Disk.Path -ceq $ExpectedPath) 'DISK_PATH_DRIFT'
    Assert-Exact ([string]$Disk.Location -ceq $ExpectedLocation) 'DISK_LOCATION_DRIFT'
    Assert-Exact ([string]$Disk.BusType -ceq 'NVMe') 'DISK_BUS_TYPE_DRIFT'
    Assert-Exact ([string]$Disk.PartitionStyle -ceq 'GPT') 'DISK_PARTITION_STYLE_DRIFT'
    Assert-Exact ([int]$Disk.NumberOfPartitions -eq 2) 'DISK_PARTITION_COUNT_DRIFT'
    Assert-Exact ([UInt64]$Disk.Size -eq $ExpectedSize) 'DISK_SIZE_DRIFT'
    Assert-Exact ([UInt32]$Disk.LogicalSectorSize -eq $ExpectedLogicalSectorSize) 'DISK_LOGICAL_SECTOR_DRIFT'
    Assert-Exact ([UInt32]$Disk.PhysicalSectorSize -eq $ExpectedPhysicalSectorSize) 'DISK_PHYSICAL_SECTOR_DRIFT'
    Assert-Exact ([UInt64]$Disk.LargestFreeExtent -eq 0) 'DISK_FREE_EXTENT_DRIFT'
    Assert-Exact ([string]$Disk.Guid -ieq $ExpectedDiskGuid) 'DISK_GUID_DRIFT'
    Assert-Exact (-not [bool]$Disk.IsBoot) 'DISK_BECAME_BOOT'
    Assert-Exact (-not [bool]$Disk.IsSystem) 'DISK_BECAME_SYSTEM'
    Assert-Exact (-not [bool]$Disk.IsOffline) 'DISK_BECAME_OFFLINE'
    Assert-Exact (-not [bool]$Disk.IsReadOnly) 'DISK_BECAME_READ_ONLY'
    Assert-Exact (-not [bool]$Disk.IsClustered) 'DISK_BECAME_CLUSTERED'
    Assert-Exact (-not [bool]$Disk.IsHighlyAvailable) 'DISK_BECAME_HIGHLY_AVAILABLE'
    Assert-Exact ([string]$Disk.HealthStatus -ceq 'Healthy') 'DISK_HEALTH_DRIFT'
    Assert-Exact (@($Disk.OperationalStatus | Where-Object { [string]$_ -ceq 'Online' }).Count -ge 1) 'DISK_NOT_ONLINE'

    Assert-Exact ($Partitions.Count -eq 2) 'PARTITION_COUNT_DRIFT'
    Assert-Exact ($MsrMatches.Count -eq 1) 'MSR_PARTITION_MATCH_COUNT_INVALID'
    Assert-Exact ($DataMatches.Count -eq 1) 'DATA_PARTITION_MATCH_COUNT_INVALID'
    $Msr = $MsrMatches[0]
    $Data = $DataMatches[0]
    Assert-Exact ([string]$Msr.GptType -ieq $MsrGuid) 'MSR_GPT_TYPE_DRIFT'
    Assert-Exact ([string]$Msr.Type -ceq 'Reserved') 'MSR_TYPE_DRIFT'
    Assert-Exact ([UInt64]$Msr.Offset -eq $ExpectedMsrOffset) 'MSR_OFFSET_DRIFT'
    Assert-Exact ([UInt64]$Msr.Size -eq $ExpectedMsrSize) 'MSR_SIZE_DRIFT'
    Assert-Exact ([string]::IsNullOrEmpty([string]$Msr.DriveLetter)) 'MSR_DRIVE_LETTER_PRESENT'
    Assert-Exact (@($Msr.AccessPaths).Count -eq 0) 'MSR_ACCESS_PATH_PRESENT'
    Assert-Exact ([int]$Data.PartitionNumber -eq $ExpectedDataPartitionNumber) 'DATA_PARTITION_NUMBER_DRIFT'
    Assert-Exact ([string]$Data.GptType -ieq $BasicDataGuid) 'DATA_GPT_TYPE_DRIFT'
    Assert-Exact ([UInt64]$Data.Offset -eq $ExpectedDataPartitionOffset) 'DATA_OFFSET_DRIFT'
    Assert-Exact ([UInt64]$Data.Size -eq $ExpectedDataPartitionSize) 'DATA_SIZE_DRIFT'
    Assert-Exact ([string]$Data.DriveLetter -ceq $DriveLetter) 'DATA_DRIVE_LETTER_DRIFT'
    Assert-Exact (-not [bool]$Data.IsActive) 'DATA_PARTITION_BECAME_ACTIVE'
    Assert-Exact (-not [bool]$Data.IsBoot) 'DATA_PARTITION_BECAME_BOOT'
    Assert-Exact (-not [bool]$Data.IsHidden) 'DATA_PARTITION_BECAME_HIDDEN'
    Assert-Exact (-not [bool]$Data.IsOffline) 'DATA_PARTITION_BECAME_OFFLINE'
    Assert-Exact (-not [bool]$Data.IsReadOnly) 'DATA_PARTITION_BECAME_READ_ONLY'
    Assert-Exact (-not [bool]$Data.IsSystem) 'DATA_PARTITION_BECAME_SYSTEM'
    Assert-Exact (-not [bool]$Data.IsShadowCopy) 'DATA_PARTITION_BECAME_SHADOW_COPY'
    $DataAccessPaths = @($Data.AccessPaths | ForEach-Object { [string]$_ })
    Assert-Exact (@($DataAccessPaths | Where-Object { $_ -ieq 'M:\' }).Count -eq 1) 'DATA_MOUNT_PATH_MISSING'
    Assert-Exact (@($DataAccessPaths | Where-Object { ($_ -ine 'M:\') -and ($_ -ine $ExpectedVolumeUniqueId) }).Count -eq 0) 'DATA_UNAPPROVED_ACCESS_PATH'

    Assert-Exact ($VolumeMatches.Count -eq 1) 'EXACT_VOLUME_MATCH_COUNT_INVALID'
    $Volume = $VolumeMatches[0]
    Assert-Exact ([string]$Volume.UniqueId -ieq $ExpectedVolumeUniqueId) 'VOLUME_UNIQUE_ID_DRIFT'
    Assert-Exact ([string]$Volume.ObjectId -ceq $ExpectedVolumeObjectId) 'VOLUME_OBJECT_ID_DRIFT'
    Assert-Exact ([string]$Volume.Path -ieq $ExpectedVolumeUniqueId) 'VOLUME_PATH_DRIFT'
    Assert-Exact ([string]$Volume.DriveLetter -ceq $DriveLetter) 'VOLUME_DRIVE_LETTER_DRIFT'
    Assert-Exact ([string]$Volume.FileSystemLabel -ceq $VolumeLabel) 'VOLUME_LABEL_DRIFT'
    Assert-Exact ([string]$Volume.FileSystemType -ceq 'NTFS') 'VOLUME_FILESYSTEM_DRIFT'
    Assert-Exact ([UInt32]$Volume.AllocationUnitSize -eq 4096) 'VOLUME_ALLOCATION_UNIT_DRIFT'
    Assert-Exact ([UInt64]$Volume.Size -eq $ExpectedVolumeSize) 'VOLUME_SIZE_DRIFT'
    Assert-Exact ([string]$Volume.DriveType -ceq 'Fixed') 'VOLUME_DRIVE_TYPE_DRIFT'
    Assert-Exact ([string]$Volume.HealthStatus -ceq 'Healthy') 'VOLUME_HEALTH_DRIFT'
    Assert-Exact (@($Volume.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -ge 1) 'VOLUME_OPERATIONAL_STATUS_DRIFT'

    Assert-Exact ($PhysicalMatches.Count -eq 1) 'PHYSICAL_DISK_MATCH_COUNT_INVALID'
    $Physical = $PhysicalMatches[0]
    Assert-Exact ([string]$Physical.FriendlyName -ceq $ExpectedFriendlyName) 'PHYSICAL_FRIENDLY_NAME_DRIFT'
    Assert-Exact ([string]$Physical.SerialNumber -ceq $ExpectedSerial) 'PHYSICAL_SERIAL_DRIFT'
    Assert-Exact ([string]$Physical.UniqueId -ceq $ExpectedUniqueId) 'PHYSICAL_UNIQUE_ID_DRIFT'
    Assert-Exact ([string]$Physical.BusType -ceq 'NVMe') 'PHYSICAL_BUS_TYPE_DRIFT'
    Assert-Exact ([string]$Physical.MediaType -ceq 'SSD') 'PHYSICAL_MEDIA_TYPE_DRIFT'
    Assert-Exact ([UInt64]$Physical.Size -eq $ExpectedSize) 'PHYSICAL_SIZE_DRIFT'
    Assert-Exact ([string]$Physical.HealthStatus -ceq 'Healthy') 'PHYSICAL_HEALTH_DRIFT'
    Assert-Exact (-not [bool]$Physical.IsPartial) 'PHYSICAL_DISK_PARTIAL'
    Assert-Exact (@($PoolRecords | Where-Object { -not [bool]$_.is_primordial }).Count -eq 0) 'CONFIGURED_STORAGE_POOL_PRESENT'
    Assert-Exact ($VirtualDiskRecords.Count -eq 0) 'ASSOCIATED_VIRTUAL_DISK_PRESENT'

    Assert-Exact ($PnpRecords.Count -eq 1) 'PNP_MATCH_COUNT_INVALID'
    Assert-Exact ([string]$PnpRecords[0].instance_id -ceq $ExpectedPnpId) 'PNP_ID_DRIFT'
    Assert-Exact ([string]$PnpRecords[0].friendly_name -ceq $ExpectedFriendlyName) 'PNP_FRIENDLY_NAME_DRIFT'
    Assert-Exact ([string]$PnpRecords[0].class -ceq 'DiskDrive') 'PNP_CLASS_DRIFT'
    Assert-Exact ([string]$PnpRecords[0].status -ceq 'OK') 'PNP_STATUS_DRIFT'
    Assert-Exact ($Win32DiskRecords.Count -eq 1) 'WIN32_DISK_MATCH_COUNT_INVALID'
    Assert-Exact ([string]$Win32DiskRecords[0].model -ceq $ExpectedFriendlyName) 'WIN32_MODEL_DRIFT'
    Assert-Exact ([string]$Win32DiskRecords[0].firmware -ceq $ExpectedFirmware) 'WIN32_FIRMWARE_DRIFT'
    Assert-Exact ([string]$Win32DiskRecords[0].serial_number -ceq $ExpectedSerial) 'WIN32_SERIAL_DRIFT'
    Assert-Exact ([string]$Win32DiskRecords[0].pnp_device_id -ceq $ExpectedPnpId) 'WIN32_PNP_ID_DRIFT'
    Assert-Exact ([UInt64]$Win32DiskRecords[0].size_bytes -eq $ExpectedSize) 'WIN32_SIZE_DRIFT'

    $Stage = 'COMPLETE'
    [ordered]@{
        schema = 'mrie.phase3b.r4.storage-observation.v1'
        status = 'OBSERVED'
        started_at_utc = $Started
        completed_at_utc = [DateTime]::UtcNow.ToString('o')
        frozen_expected = [ordered]@{
            friendly_name = $ExpectedFriendlyName
            firmware = $ExpectedFirmware
            serial_number = $ExpectedSerial
            unique_id = $ExpectedUniqueId
            size_bytes = $ExpectedSize
            logical_sector_size = $ExpectedLogicalSectorSize
            physical_sector_size = $ExpectedPhysicalSectorSize
            path = $ExpectedPath
            location = $ExpectedLocation
            pnp_id = $ExpectedPnpId
            disk_guid = $ExpectedDiskGuid
            msr_partition_guid = $ExpectedMsrPartitionGuid
            msr_offset = $ExpectedMsrOffset
            msr_size = $ExpectedMsrSize
            data_partition_guid = $ExpectedDataPartitionGuid
            data_partition_number = $ExpectedDataPartitionNumber
            data_partition_offset = $ExpectedDataPartitionOffset
            data_partition_size = $ExpectedDataPartitionSize
            volume_unique_id = $ExpectedVolumeUniqueId
            volume_object_id = $ExpectedVolumeObjectId
            volume_size = $ExpectedVolumeSize
            volume_label = $VolumeLabel
        }
        trusted_runtime = [ordered]@{
            process_path = [string]$ProcessPath
            process_bits = [IntPtr]::Size * 8
            powershell_version = [string]$PSVersionTable.PSVersion
            powershell_home = [string]$PSHOME
            language_mode = [string]$ExecutionContext.SessionState.LanguageMode
            module_root = $ExpectedModuleRoot
            commands = @($TrustedCommandRecords)
        }
        invocation_gate = $GateRecord
        disks = $DiskRecords
        partitions = $PartitionRecords
        volumes = $VolumeRecords
        physical_disks = $PhysicalRecords
        associated_storage_pools = $PoolRecords
        associated_virtual_disks = $VirtualDiskRecords
        pnp_devices = $PnpRecords
        win32_disks = $Win32DiskRecords
        marker_content_read = $false
        destination_namespace_enumeration = $false
        recursive_enumeration = $false
        mutation = $false
        network = $false
        uac = $false
        privilege_enablement = $false
    }
}
catch {
    $FailureDisposition = 'DATA_INSUFFICIENT'
    $ReasonCode = 'STORAGE_HELPER_QUERY_OR_RUNTIME_FAILURE'
    if ($_.Exception -is [MrieAssertionException]) {
        $ReasonCode = [string]$_.Exception.ReasonCode
        if ($Stage -notin @('INVOCATION_GATE', 'TRUSTED_RUNTIME')) {
            $FailureDisposition = 'NOT_READY'
        }
    }
    [ordered]@{
        schema = 'mrie.phase3b.r4.storage-observation.v1'
        status = 'ERROR'
        started_at_utc = $Started
        completed_at_utc = [DateTime]::UtcNow.ToString('o')
        failed_stage = $Stage
        failure_disposition = $FailureDisposition
        reason_code = $ReasonCode
        invocation_gate = $GateRecord
        marker_content_read = $false
        destination_namespace_enumeration = $false
        recursive_enumeration = $false
        mutation = $false
        network = $false
        uac = $false
        privilege_enablement = $false
    }
}
