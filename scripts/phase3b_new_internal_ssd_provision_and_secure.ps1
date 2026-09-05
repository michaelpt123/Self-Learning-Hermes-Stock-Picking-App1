[CmdletBinding()]
param(
    [ValidateSet('Plan', 'Run', 'Verify')]
    [string]$Mode = 'Plan'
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
$ExpectedRecoveryAllocatedSize = [UInt64]17522688
$ExpectedSystemSerial = 'TY251022A1E0255'
$ExpectedSystemName = 'Timetec 30TT253X2-1T'
$ExpectedUsbSerial = '017E19C250C0'
$VolumeLabel = 'MRIE_SECURE'
$DriveLetter = 'M'
$VolumeRoot = 'M:\'
$CandidateRoot = 'M:\Market Rotation Intelligence Engine'
$CandidateMarker = 'M:\Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json'
$BasicDataGuid = '{EBD0A0A2-B9E5-4433-87C0-68B6B72699C7}'
$MsrGuid = '{E3C9E316-0B5C-4DB8-817D-F92DF00215AE}'
$PriorRuntimeResultPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_provisioning_runtime_result.json'
$ExpectedPriorRuntimeLength = [UInt64]7279
$ExpectedPriorRuntimeHash = '82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6'
$RuntimeResultPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_provisioning_continuation_runtime_result.json'

$CurrentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
$CurrentPrincipal = [Security.Principal.WindowsPrincipal]::new($CurrentIdentity)
$AdministratorRole = [Security.Principal.WindowsBuiltInRole]::Administrator
$IsAdministrator = $CurrentPrincipal.IsInRole($AdministratorRole)
$CustodianSid = $CurrentIdentity.User
$SystemSid = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
$AdministratorsSid = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')

$State = [ordered]@{
    schema_version = 'mrie.phase3b.new_internal_ssd.provisioning_continuation.v1'
    mode = $Mode
    started_at_utc = [DateTime]::UtcNow.ToString('o')
    completed_at_utc = $null
    status = 'RUNNING'
    stage = 'START'
    administrator_effective = [bool]$IsAdministrator
    custodian_sid = [string]$CustodianSid.Value
    frozen_target = [ordered]@{
        friendly_name = $ExpectedFriendlyName
        firmware = $ExpectedFirmware
        serial_number = $ExpectedSerial
        unique_id = $ExpectedUniqueId
        size_bytes = $ExpectedSize
        path = $ExpectedPath
        location = $ExpectedLocation
        pnp_device_id = $ExpectedPnpId
    }
    prior_partial_result = $null
    precheck = $null
    mutation_attempted = $false
    mutation_attempts = [Collections.Generic.List[string]]::new()
    mutations_completed = [Collections.Generic.List[string]]::new()
    postcheck = $null
    runtime_result_write_error = $null
    error = $null
}

function Assert-Condition {
    param(
        [Parameter(Mandatory)]
        [bool]$Condition,
        [Parameter(Mandatory)]
        [string]$Message
    )

    if (-not $Condition) {
        throw [InvalidOperationException]::new($Message)
    }
}

function Get-DiskSummary {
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
        logical_sector_size = [UInt32]$Disk.LogicalSectorSize
        physical_sector_size = [UInt32]$Disk.PhysicalSectorSize
        guid = [string]$Disk.Guid
        allocated_size = [UInt64]$Disk.AllocatedSize
        largest_free_extent = [UInt64]$Disk.LargestFreeExtent
    }
}

function Resolve-ExactTarget {
    $AllDisks = @(Get-Disk)
    $Matches = @($AllDisks | Where-Object {
        [string]$_.FriendlyName -ceq $ExpectedFriendlyName -and
        [string]$_.SerialNumber -ceq $ExpectedSerial -and
        [string]$_.UniqueId -ceq $ExpectedUniqueId -and
        [UInt64]$_.Size -eq $ExpectedSize -and
        [string]$_.Path -ceq $ExpectedPath -and
        [string]$_.Location -ceq $ExpectedLocation -and
        [string]$_.BusType -ceq 'NVMe' -and
        [UInt32]$_.LogicalSectorSize -eq $ExpectedLogicalSectorSize -and
        [UInt32]$_.PhysicalSectorSize -eq $ExpectedPhysicalSectorSize
    })

    Assert-Condition ($Matches.Count -eq 1) 'The exact frozen Samsung identity did not resolve to exactly one disk.'
    $Target = $Matches[0]

    Assert-Condition ([string]$Target.Guid -ieq $ExpectedDiskGuid) 'The frozen Samsung disk GUID drifted from the reconciled recovery state.'

    Assert-Condition (-not [bool]$Target.IsBoot) 'The frozen target unexpectedly has the boot role.'
    Assert-Condition (-not [bool]$Target.IsSystem) 'The frozen target unexpectedly has the system role.'
    Assert-Condition (-not [bool]$Target.IsOffline) 'The frozen target is offline.'
    Assert-Condition (-not [bool]$Target.IsReadOnly) 'The frozen target is read-only.'
    Assert-Condition (-not [bool]$Target.IsClustered) 'The frozen target is clustered.'
    Assert-Condition (-not [bool]$Target.IsHighlyAvailable) 'The frozen target is highly available.'
    Assert-Condition ([string]$Target.HealthStatus -ceq 'Healthy') 'The frozen target is not healthy.'
    Assert-Condition (@($Target.OperationalStatus | Where-Object { [string]$_ -ceq 'Online' }).Count -eq 1) 'The frozen target is not online.'

    $SystemMatches = @($AllDisks | Where-Object {
        [string]$_.FriendlyName -ceq $ExpectedSystemName -and
        [string]$_.SerialNumber -ceq $ExpectedSystemSerial -and
        [string]$_.BusType -ceq 'SATA' -and
        [bool]$_.IsBoot -and
        [bool]$_.IsSystem
    })
    Assert-Condition ($SystemMatches.Count -eq 1) 'The separately frozen SATA Windows system disk did not reconcile.'
    Assert-Condition ([int]$SystemMatches[0].Number -ne [int]$Target.Number) 'The target resolved to the Windows system disk.'

    $UsbMatches = @($AllDisks | Where-Object {
        [string]$_.SerialNumber -ceq $ExpectedUsbSerial -and
        [string]$_.BusType -ceq 'USB'
    })
    Assert-Condition ($UsbMatches.Count -eq 1) 'The separately frozen USB device did not reconcile.'
    Assert-Condition ([int]$UsbMatches[0].Number -ne [int]$Target.Number) 'The target resolved to removable USB media.'

    $Win32Matches = @(Get-CimInstance -ClassName Win32_DiskDrive | Where-Object {
        [UInt32]$_.Index -eq [UInt32]$Target.Number -and
        [string]$_.Model -ceq $ExpectedFriendlyName -and
        [string]$_.FirmwareRevision -ceq $ExpectedFirmware -and
        [string]$_.SerialNumber -ceq $ExpectedSerial -and
        [string]$_.PNPDeviceID -ceq $ExpectedPnpId -and
        [string]$_.MediaType -ceq 'Fixed hard disk media'
    })
    Assert-Condition ($Win32Matches.Count -eq 1) 'The Win32 target identity did not reconcile.'

    $PhysicalMatches = @(Get-PhysicalDisk | Where-Object {
        [string]$_.FriendlyName -ceq $ExpectedFriendlyName -and
        [string]$_.SerialNumber -ceq $ExpectedSerial -and
        [string]$_.UniqueId -ceq $ExpectedUniqueId -and
        [UInt64]$_.Size -eq $ExpectedSize -and
        [string]$_.BusType -ceq 'NVMe' -and
        [string]$_.MediaType -ceq 'SSD'
    })
    Assert-Condition ($PhysicalMatches.Count -eq 1) 'The PhysicalDisk target identity did not reconcile.'
    $Physical = $PhysicalMatches[0]
    Assert-Condition ([string]$Physical.HealthStatus -ceq 'Healthy') 'PhysicalDisk health is not Healthy.'
    Assert-Condition (@($Physical.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -eq 1) 'PhysicalDisk operational state is not OK.'
    Assert-Condition (-not [bool]$Physical.IsPartial) 'The PhysicalDisk target is partial.'

    $PnpMatches = @(Get-PnpDevice -Class DiskDrive -PresentOnly | Where-Object {
        [string]$_.InstanceId -ceq $ExpectedPnpId -and
        [string]$_.FriendlyName -ceq $ExpectedFriendlyName -and
        [string]$_.Status -ceq 'OK'
    })
    Assert-Condition ($PnpMatches.Count -eq 1) 'The PnP target identity did not reconcile.'

    [pscustomobject]@{
        Disk = $Target
        PhysicalDisk = $Physical
        Win32Disk = $Win32Matches[0]
        PnpDisk = $PnpMatches[0]
        AllDisks = $AllDisks
    }
}

function Get-SupplementalReliability {
    param([Parameter(Mandatory)]$PhysicalDisk)

    try {
        $Counter = $PhysicalDisk | Get-StorageReliabilityCounter
        return [ordered]@{
            available = $true
            temperature_c = $Counter.Temperature
            temperature_max_c = $Counter.TemperatureMax
            wear_percent = $Counter.Wear
            power_on_hours = $Counter.PowerOnHours
            read_errors_total = $Counter.ReadErrorsTotal
            write_errors_total = $Counter.WriteErrorsTotal
            error = $null
        }
    }
    catch {
        return [ordered]@{
            available = $false
            temperature_c = $null
            temperature_max_c = $null
            wear_percent = $null
            power_on_hours = $null
            read_errors_total = $null
            write_errors_total = $null
            error = $_.Exception.Message
        }
    }
}

function Test-PartitionHasNoDriveLetter {
    param([Parameter(Mandatory)]$Partition)

    if ($null -eq $Partition.DriveLetter) {
        return $true
    }

    $Value = [string]$Partition.DriveLetter
    return (
        [string]::IsNullOrEmpty($Value) -or
        ($Value.Length -eq 1 -and [int][char]$Value[0] -eq 0)
    )
}

function Get-FrozenMsrPartition {
    param(
        [Parameter(Mandatory)]$BoundDisk,
        [switch]$RequireOnlyPartition
    )

    $Partitions = @(Get-ExactTargetPartitions $BoundDisk)
    if ($RequireOnlyPartition) {
        Assert-Condition ($Partitions.Count -eq 1) 'The recovery target does not contain exactly one partition.'
    }

    $Matches = @($Partitions | Where-Object {
        [string]$_.Guid -ieq $ExpectedMsrPartitionGuid -and
        [string]$_.GptType -ieq $MsrGuid -and
        [string]$_.Type -ceq 'Reserved' -and
        [UInt64]$_.Offset -eq $ExpectedMsrOffset -and
        [UInt64]$_.Size -eq $ExpectedMsrSize
    })
    Assert-Condition ($Matches.Count -eq 1) 'The exact Windows-created Microsoft Reserved partition did not reconcile.'
    $Msr = $Matches[0]
    Assert-Condition (Test-PartitionHasNoDriveLetter $Msr) 'The Microsoft Reserved partition acquired a drive letter.'

    $NonEmptyAccessPaths = @($Msr.AccessPaths | Where-Object {
        -not [string]::IsNullOrWhiteSpace([string]$_)
    })
    Assert-Condition ($NonEmptyAccessPaths.Count -eq 0) 'The Microsoft Reserved partition acquired a mount path.'

    $MsrVolumes = @(Get-Volume -Partition $Msr -ErrorAction Stop)
    Assert-Condition ($MsrVolumes.Count -eq 0) 'The Microsoft Reserved partition unexpectedly resolves to a volume.'
    return $Msr
}

function Get-PriorPartialResultEvidence {
    Assert-Condition ([IO.File]::Exists($PriorRuntimeResultPath)) 'The frozen prior partial-result file is missing.'
    $Item = Get-Item -LiteralPath $PriorRuntimeResultPath -ErrorAction Stop
    Assert-Condition ([UInt64]$Item.Length -eq $ExpectedPriorRuntimeLength) 'The frozen prior partial-result length changed.'

    $Hash = (Get-FileHash -LiteralPath $PriorRuntimeResultPath -Algorithm SHA256 -ErrorAction Stop).Hash
    Assert-Condition ([string]$Hash -ceq $ExpectedPriorRuntimeHash) 'The frozen prior partial-result hash changed.'

    $Record = Get-Content -LiteralPath $PriorRuntimeResultPath -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    Assert-Condition ([string]$Record.schema_version -ceq 'mrie.phase3b.new_internal_ssd.provisioning.v1') 'The prior result schema is unexpected.'
    Assert-Condition ([string]$Record.mode -ceq 'Run') 'The prior result is not a Run result.'
    Assert-Condition ([string]$Record.status -ceq 'PARTIAL_MUTATION_REQUIRES_REVIEW') 'The prior result is not the frozen partial result.'
    Assert-Condition ([string]$Record.stage -ceq 'CREATE_DATA_PARTITION') 'The prior result stopped at a different stage.'
    Assert-Condition ([bool]$Record.administrator_effective) 'The prior result did not record an elevated Administrator token.'
    Assert-Condition ([string]$Record.frozen_target.serial_number -ceq $ExpectedSerial) 'The prior result records a different disk serial.'
    Assert-Condition ([string]$Record.frozen_target.unique_id -ceq $ExpectedUniqueId) 'The prior result records a different disk unique ID.'

    $Attempts = @($Record.mutation_attempts)
    $Completed = @($Record.mutations_completed)
    Assert-Condition ($Attempts.Count -eq 1 -and [string]$Attempts[0] -ceq 'INITIALIZE_GPT') 'The prior mutation-attempt ledger is unexpected.'
    Assert-Condition ($Completed.Count -eq 1 -and [string]$Completed[0] -ceq 'INITIALIZE_GPT') 'The prior completed-mutation ledger is unexpected.'
    Assert-Condition ([string]$Record.error.message -ceq 'A partition appeared before the guarded partition creation.') 'The prior stop reason is unexpected.'

    [ordered]@{
        path = $PriorRuntimeResultPath
        length = [UInt64]$Item.Length
        sha256 = [string]$Hash
        status = [string]$Record.status
        stage = [string]$Record.stage
        sole_attempted_mutation = [string]$Attempts[0]
        sole_completed_mutation = [string]$Completed[0]
    }
}

function Invoke-PreMutationCheck {
    $State.prior_partial_result = Get-PriorPartialResultEvidence
    $Resolved = Resolve-ExactTarget
    $Target = $Resolved.Disk

    Assert-Condition ([string]$Target.PartitionStyle -ceq 'GPT') 'The recovery target is not GPT.'
    Assert-Condition ([int]$Target.NumberOfPartitions -eq 1) 'The recovery target does not report exactly one partition.'
    Assert-Condition ([UInt64]$Target.AllocatedSize -eq $ExpectedRecoveryAllocatedSize) 'The recovery target allocated size drifted.'
    $Msr = Get-FrozenMsrPartition -BoundDisk $Target -RequireOnlyPartition

    $AllVolumes = @(Get-Volume -ErrorAction Stop)
    $LetterVolumes = @($AllVolumes | Where-Object { [string]$_.DriveLetter -ceq $DriveLetter })
    Assert-Condition ($LetterVolumes.Count -eq 0) 'Drive letter M is already assigned to a volume.'

    $LabelVolumes = @($AllVolumes | Where-Object { [string]$_.FileSystemLabel -ceq $VolumeLabel })
    Assert-Condition ($LabelVolumes.Count -eq 0) 'The MRIE_SECURE label already exists.'

    $AllLogicalDisks = @(Get-CimInstance Win32_LogicalDisk -ErrorAction Stop)
    $LogicalM = @($AllLogicalDisks | Where-Object { [string]$_.DeviceID -ceq 'M:' })
    Assert-Condition ($LogicalM.Count -eq 0) 'A Win32 logical disk already uses M:.'

    $AllPsDrives = @(Get-PSDrive -PSProvider FileSystem -ErrorAction Stop)
    $PsDriveM = @($AllPsDrives | Where-Object { [string]$_.Name -ceq $DriveLetter })
    Assert-Condition ($PsDriveM.Count -eq 0) 'A filesystem PSDrive already uses M:.'

    [void](Get-Command Get-SmbMapping -ErrorAction Stop)
    $AllSmbMappings = @(Get-SmbMapping -ErrorAction Stop)
    $SmbM = @($AllSmbMappings | Where-Object { [string]$_.LocalPath -ceq 'M:' })
    Assert-Condition ($SmbM.Count -eq 0) 'An SMB mapping already uses M:.'

    $ConfiguredPoolMembers = [Collections.Generic.List[object]]::new()
    foreach ($Pool in @(Get-StoragePool | Where-Object { -not [bool]$_.IsPrimordial })) {
        foreach ($Member in @($Pool | Get-PhysicalDisk)) {
            $ConfiguredPoolMembers.Add($Member)
        }
    }
    $TargetPoolMembership = @($ConfiguredPoolMembers | Where-Object {
        [string]$_.UniqueId -ceq $ExpectedUniqueId -and
        [string]$_.SerialNumber -ceq $ExpectedSerial
    })
    Assert-Condition ($TargetPoolMembership.Count -eq 0) 'The target belongs to a configured/non-primordial storage pool.'

    $StorageJobs = @(Get-StorageJob)
    Assert-Condition ($StorageJobs.Count -eq 0) 'A storage job is active.'

    $ResolvedAgain = Resolve-ExactTarget
    Assert-Condition ([int]$ResolvedAgain.Disk.Number -eq [int]$Target.Number) 'The target disk-number alias drifted during the precheck.'
    Assert-Condition ([string]$ResolvedAgain.Disk.PartitionStyle -ceq 'GPT') 'The recovery target changed from GPT during the precheck.'
    Assert-Condition ([int]$ResolvedAgain.Disk.NumberOfPartitions -eq 1) 'The recovery target partition count changed during the precheck.'
    Assert-Condition ([UInt64]$ResolvedAgain.Disk.AllocatedSize -eq $ExpectedRecoveryAllocatedSize) 'The recovery target allocated size changed during the precheck.'
    $MsrAgain = Get-FrozenMsrPartition -BoundDisk $ResolvedAgain.Disk -RequireOnlyPartition
    Assert-Condition ([string]$MsrAgain.Guid -ieq [string]$Msr.Guid) 'The Microsoft Reserved partition identity drifted during the precheck.'

    [ordered]@{
        disposition = 'READY_TO_CONTINUE_AFTER_INITIALIZE'
        first_identity = Get-DiskSummary $Target
        second_identity = Get-DiskSummary $ResolvedAgain.Disk
        msr_partition = [ordered]@{
            guid = [string]$Msr.Guid
            gpt_type = [string]$Msr.GptType
            type = [string]$Msr.Type
            offset = [UInt64]$Msr.Offset
            size = [UInt64]$Msr.Size
            drive_letter_absent = $true
            access_path_absent = $true
            volume_absent = $true
        }
        physical_object_id = [string]$Resolved.PhysicalDisk.ObjectId
        pnp_device_id = [string]$Resolved.PnpDisk.InstanceId
        win32_device_id = [string]$Resolved.Win32Disk.DeviceID
        configured_pool_membership = $false
        active_storage_jobs = 0
        drive_letter_m_absent = $true
        label_absent = $true
        candidate_root_absent = $true
        supplemental_reliability = Get-SupplementalReliability $Resolved.PhysicalDisk
    }
}

function Assert-TargetStillExact {
    param([Parameter(Mandatory)][int]$DiskNumber)

    $Resolved = Resolve-ExactTarget
    Assert-Condition ([int]$Resolved.Disk.Number -eq $DiskNumber) 'The exact target moved to a different disk-number alias during provisioning.'
    return $Resolved.Disk
}

function Get-ExactTargetPartitions {
    param([Parameter(Mandatory)]$BoundDisk)

    $Partitions = @(Get-Partition -Disk $BoundDisk -ErrorAction Stop)
    foreach ($Partition in $Partitions) {
        Assert-Condition ([int]$Partition.DiskNumber -eq [int]$BoundDisk.Number) 'A partition did not reconcile to the exact target disk object.'
    }
    return $Partitions
}

function Get-ExactPartitionVolume {
    param([Parameter(Mandatory)]$BoundPartition)

    $Volumes = @(Get-Volume -Partition $BoundPartition -ErrorAction Stop)
    Assert-Condition ($Volumes.Count -eq 1) 'The exact target partition did not resolve to exactly one volume.'
    return $Volumes[0]
}

function Get-CanonicalVolumePaths {
    param([Parameter(Mandatory)]$BoundVolume)

    $Root = [string]$BoundVolume.Path
    Assert-Condition (-not [string]::IsNullOrWhiteSpace($Root)) 'The exact target volume has no canonical path.'
    Assert-Condition ($Root.StartsWith('\\?\Volume{', [StringComparison]::OrdinalIgnoreCase)) 'The target volume path is not a volume-GUID path.'
    Assert-Condition ($Root.EndsWith('\', [StringComparison]::Ordinal)) 'The target volume-GUID path lacks its terminal separator.'

    [ordered]@{
        volume_root = $Root
        candidate_root = $Root + 'Market Rotation Intelligence Engine'
        candidate_marker = $Root + 'Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json'
    }
}

function Register-MutationAttempt {
    param([Parameter(Mandatory)][string]$Name)

    $State.mutation_attempted = $true
    $State.mutation_attempts.Add($Name)
}

function Resolve-ProvisionedBinding {
    param(
        [Parameter(Mandatory)][string]$PartitionGuid,
        [Parameter(Mandatory)][string]$VolumeUniqueId,
        [Parameter(Mandatory)][string]$VolumeObjectId,
        [switch]$RequireDriveLetter
    )

    $Resolved = Resolve-ExactTarget
    $Partitions = @(Get-ExactTargetPartitions $Resolved.Disk)
    $Matches = @($Partitions | Where-Object {
        [string]$_.Guid -ieq $PartitionGuid -and
        [string]$_.GptType -ieq $BasicDataGuid
    })
    Assert-Condition ($Matches.Count -eq 1) 'The exact created data partition did not reconcile to the Samsung disk.'
    $Partition = $Matches[0]

    $Volume = Get-ExactPartitionVolume $Partition
    Assert-Condition ([string]$Volume.UniqueId -ieq $VolumeUniqueId) 'The created volume unique ID drifted.'
    Assert-Condition ([string]$Volume.ObjectId -ieq $VolumeObjectId) 'The created volume object ID drifted.'

    if ($RequireDriveLetter) {
        Assert-Condition ([string]$Partition.DriveLetter -ceq $DriveLetter) 'The exact target partition does not own M:.'
        $AliasVolumes = @(Get-Volume -DriveLetter $DriveLetter -ErrorAction Stop)
        Assert-Condition ($AliasVolumes.Count -eq 1) 'M: does not resolve to exactly one volume.'
        Assert-Condition ([string]$AliasVolumes[0].UniqueId -ieq $VolumeUniqueId) 'M: resolves to a different volume unique ID.'
        Assert-Condition ([string]$AliasVolumes[0].ObjectId -ieq $VolumeObjectId) 'M: resolves to a different volume object ID.'
    }
    else {
        Assert-Condition (Test-PartitionHasNoDriveLetter $Partition) 'The exact target partition acquired a drive letter before the guarded assignment.'
    }

    [pscustomobject]@{
        Resolved = $Resolved
        Partition = $Partition
        Volume = $Volume
        Paths = Get-CanonicalVolumePaths $Volume
    }
}

function Assert-DriveLetterAvailable {
    $AllVolumes = @(Get-Volume -ErrorAction Stop)
    $LetterVolumes = @($AllVolumes | Where-Object { [string]$_.DriveLetter -ceq $DriveLetter })
    Assert-Condition ($LetterVolumes.Count -eq 0) 'Drive letter M became assigned to a volume before the guarded assignment.'

    $AllLogicalDisks = @(Get-CimInstance Win32_LogicalDisk -ErrorAction Stop)
    $LogicalM = @($AllLogicalDisks | Where-Object { [string]$_.DeviceID -ceq 'M:' })
    Assert-Condition ($LogicalM.Count -eq 0) 'A Win32 logical disk began using M: before the guarded assignment.'

    $AllPsDrives = @(Get-PSDrive -PSProvider FileSystem -ErrorAction Stop)
    $PsDriveM = @($AllPsDrives | Where-Object { [string]$_.Name -ceq $DriveLetter })
    Assert-Condition ($PsDriveM.Count -eq 0) 'A filesystem PSDrive began using M: before the guarded assignment.'

    [void](Get-Command Get-SmbMapping -ErrorAction Stop)
    $AllSmbMappings = @(Get-SmbMapping -ErrorAction Stop)
    $SmbM = @($AllSmbMappings | Where-Object { [string]$_.LocalPath -ceq 'M:' })
    Assert-Condition ($SmbM.Count -eq 0) 'An SMB mapping began using M: before the guarded assignment.'
}

function Assert-ChildNameAbsent {
    param(
        [Parameter(Mandatory)][string]$ParentPath,
        [Parameter(Mandatory)][string]$ChildName,
        [Parameter(Mandatory)][string]$Message
    )

    $Matches = @(Get-ChildItem -LiteralPath $ParentPath -Force -ErrorAction Stop | Where-Object {
        [string]$_.Name -ceq $ChildName
    })
    Assert-Condition ($Matches.Count -eq 0) $Message
}

function New-ProtectedAcl {
    param([Parameter(Mandatory)][string]$LiteralPath)

    $Acl = [Security.AccessControl.DirectorySecurity]::new()
    $Acl.SetAccessRuleProtection($true, $false)
    $Acl.SetOwner($CustodianSid)

    $Inheritance = [Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit
    $Propagation = [Security.AccessControl.PropagationFlags]::None
    $Allow = [Security.AccessControl.AccessControlType]::Allow

    foreach ($Sid in @($CustodianSid, $SystemSid, $AdministratorsSid)) {
        $Rule = [Security.AccessControl.FileSystemAccessRule]::new(
            $Sid,
            [Security.AccessControl.FileSystemRights]::FullControl,
            $Inheritance,
            $Propagation,
            $Allow
        )
        [void]$Acl.AddAccessRule($Rule)
    }

    Set-Acl -LiteralPath $LiteralPath -AclObject $Acl -ErrorAction Stop
}

function Get-AclEvidence {
    param([Parameter(Mandatory)][string]$LiteralPath)

    $Acl = Get-Acl -LiteralPath $LiteralPath -ErrorAction Stop
    $OwnerSid = ([Security.Principal.NTAccount]$Acl.Owner).Translate([Security.Principal.SecurityIdentifier])
    $Rules = @($Acl.GetAccessRules($true, $false, [Security.Principal.SecurityIdentifier]))
    $ExpectedSids = @($CustodianSid.Value, $SystemSid.Value, $AdministratorsSid.Value)

    Assert-Condition ([bool]$Acl.AreAccessRulesProtected) "ACL inheritance is not protected on $LiteralPath."
    Assert-Condition ([string]$OwnerSid.Value -ceq [string]$CustodianSid.Value) "The Custodian is not owner of $LiteralPath."
    Assert-Condition ($Rules.Count -eq 3) "The explicit ACL on $LiteralPath does not contain exactly three rules."

    foreach ($Rule in $Rules) {
        Assert-Condition ($ExpectedSids -ccontains [string]$Rule.IdentityReference.Value) "An unexpected trustee exists on $LiteralPath."
        Assert-Condition ([string]$Rule.AccessControlType -ceq 'Allow') "A non-Allow rule exists on $LiteralPath."
        Assert-Condition ([int]$Rule.FileSystemRights -eq [int][Security.AccessControl.FileSystemRights]::FullControl) "A trustee lacks exact FullControl on $LiteralPath."
        Assert-Condition ([string]$Rule.InheritanceFlags -match 'ContainerInherit') "Container inheritance is missing on $LiteralPath."
        Assert-Condition ([string]$Rule.InheritanceFlags -match 'ObjectInherit') "Object inheritance is missing on $LiteralPath."
    }

    foreach ($ExpectedSid in $ExpectedSids) {
        Assert-Condition (@($Rules | Where-Object { [string]$_.IdentityReference.Value -ceq $ExpectedSid }).Count -eq 1) "An expected trustee is missing or duplicated on $LiteralPath."
    }

    [ordered]@{
        path = $LiteralPath
        owner_sid = [string]$OwnerSid.Value
        inheritance_protected = [bool]$Acl.AreAccessRulesProtected
        sddl = [string]$Acl.Sddl
        explicit_rules = @($Rules | ForEach-Object {
            [ordered]@{
                sid = [string]$_.IdentityReference.Value
                rights = [string]$_.FileSystemRights
                access_type = [string]$_.AccessControlType
                inheritance = [string]$_.InheritanceFlags
                propagation = [string]$_.PropagationFlags
            }
        })
    }
}

function Invoke-PostProvisionCheck {
    $Resolved = Resolve-ExactTarget
    $Target = $Resolved.Disk

    Assert-Condition ([string]$Target.PartitionStyle -ceq 'GPT') 'The provisioned target is not GPT.'

    $Partitions = @(Get-ExactTargetPartitions $Target | Sort-Object PartitionNumber)
    $BasicDataPartitions = @($Partitions | Where-Object { [string]$_.GptType -ieq $BasicDataGuid })
    Assert-Condition ($BasicDataPartitions.Count -eq 1) 'Exactly one Microsoft Basic Data partition was not found.'
    $DataPartition = $BasicDataPartitions[0]
    Assert-Condition ([string]$DataPartition.DriveLetter -ceq $DriveLetter) 'The exact Microsoft Basic Data partition does not own M:.'

    $MsrPartition = Get-FrozenMsrPartition -BoundDisk $Target
    Assert-Condition ($Partitions.Count -eq 2) 'The provisioned target does not contain exactly the frozen reserved partition and one data partition.'

    $UnexpectedPartitions = @($Partitions | Where-Object {
        [string]$_.GptType -ine $BasicDataGuid -and [string]$_.GptType -ine $MsrGuid
    })
    Assert-Condition ($UnexpectedPartitions.Count -eq 0) 'An unexpected partition type exists on the provisioned target.'
    Assert-Condition ($Partitions.Count -eq 2) 'The target partition set did not reconcile exactly.'
    Assert-Condition ([string]$MsrPartition.Guid -ieq $ExpectedMsrPartitionGuid) 'The frozen Microsoft Reserved partition identity changed.'

    $Volume = Get-ExactPartitionVolume $DataPartition
    $AliasVolumes = @(Get-Volume -DriveLetter $DriveLetter -ErrorAction Stop)
    Assert-Condition ($AliasVolumes.Count -eq 1) 'Exactly one M: alias was not found.'
    Assert-Condition ([string]$AliasVolumes[0].UniqueId -ieq [string]$Volume.UniqueId) 'M: does not resolve to the exact target volume identity.'
    Assert-Condition ([string]$AliasVolumes[0].ObjectId -ieq [string]$Volume.ObjectId) 'M: does not resolve to the exact target volume object.'
    Assert-Condition ([string]$Volume.FileSystemLabel -ceq $VolumeLabel) 'The M: label is not MRIE_SECURE.'
    Assert-Condition ([string]$Volume.FileSystemType -ceq 'NTFS') 'The M: filesystem is not NTFS.'
    Assert-Condition ([UInt32]$Volume.AllocationUnitSize -eq 4096) 'The M: allocation unit is not 4096 bytes.'
    Assert-Condition ([string]$Volume.DriveType -ceq 'Fixed') 'The M: volume is not fixed media.'
    Assert-Condition ([string]$Volume.HealthStatus -ceq 'Healthy') 'The M: volume is not healthy.'
    $CanonicalPaths = Get-CanonicalVolumePaths $Volume
    Assert-Condition ([IO.Directory]::Exists($CanonicalPaths.candidate_root)) 'The canonical non-authoritative candidate root is missing.'
    Assert-Condition ([IO.File]::Exists($CanonicalPaths.candidate_marker)) 'The canonical non-authoritative candidate marker is missing.'
    Assert-Condition ([IO.Directory]::Exists($CandidateRoot)) 'The M: alias does not expose the candidate root.'
    Assert-Condition ([IO.File]::Exists($CandidateMarker)) 'The M: alias does not expose the candidate marker.'

    $CandidateItem = Get-Item -LiteralPath $CanonicalPaths.candidate_root -Force -ErrorAction Stop
    Assert-Condition (($CandidateItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The candidate root is a reparse point.'

    $RootAcl = Get-AclEvidence $CanonicalPaths.volume_root
    $CandidateAcl = Get-AclEvidence $CanonicalPaths.candidate_root

    $MarkerRecord = Get-Content -LiteralPath $CanonicalPaths.candidate_marker -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    Assert-Condition ([string]$MarkerRecord.state -ceq 'NONAUTHORITATIVE_CANDIDATE') 'The candidate marker does not preserve non-authoritative state.'
    Assert-Condition ([string]$MarkerRecord.authoritative_root -ceq 'C:\Projects\Market Rotation Intelligence Engine') 'The candidate marker changed the authoritative root.'
    Assert-Condition ([string]$MarkerRecord.disk_unique_id -ceq $ExpectedUniqueId) 'The candidate marker records a different disk identity.'
    Assert-Condition ([string]$MarkerRecord.partition_guid -ieq [string]$DataPartition.Guid) 'The candidate marker records a different partition identity.'
    Assert-Condition ([string]$MarkerRecord.volume_unique_id -ieq [string]$Volume.UniqueId) 'The candidate marker records a different volume identity.'
    Assert-Condition ([string]$MarkerRecord.volume_object_id -ieq [string]$Volume.ObjectId) 'The candidate marker records a different volume object.'
    Assert-Condition (-not [bool]$MarkerRecord.migration_authorized) 'The candidate marker improperly authorizes migration.'
    Assert-Condition (-not [bool]$MarkerRecord.cutover_authorized) 'The candidate marker improperly authorizes cutover.'

    $ResolvedAgain = Resolve-ExactTarget
    Assert-Condition ([int]$ResolvedAgain.Disk.Number -eq [int]$Target.Number) 'The target identity drifted during post-provision verification.'

    [ordered]@{
        disposition = 'PROVISIONED_AND_VERIFIED'
        first_identity = Get-DiskSummary $Target
        second_identity = Get-DiskSummary $ResolvedAgain.Disk
        partition_count = $Partitions.Count
        partitions = @($Partitions | ForEach-Object {
            [ordered]@{
                number = [int]$_.PartitionNumber
                guid = [string]$_.Guid
                gpt_type = [string]$_.GptType
                drive_letter = [string]$_.DriveLetter
                size_bytes = [UInt64]$_.Size
                access_paths = @($_.AccessPaths | ForEach-Object { [string]$_ })
            }
        })
        volume = [ordered]@{
            drive_letter = [string]$Volume.DriveLetter
            label = [string]$Volume.FileSystemLabel
            filesystem = [string]$Volume.FileSystemType
            allocation_unit_size = [UInt32]$Volume.AllocationUnitSize
            size_bytes = [UInt64]$Volume.Size
            remaining_bytes = [UInt64]$Volume.SizeRemaining
            health_status = [string]$Volume.HealthStatus
            operational_status = @($Volume.OperationalStatus | ForEach-Object { [string]$_ })
            unique_id = [string]$Volume.UniqueId
            object_id = [string]$Volume.ObjectId
            path = [string]$Volume.Path
        }
        volume_root_acl = $RootAcl
        candidate_root_acl = $CandidateAcl
        canonical_volume_root = $CanonicalPaths.volume_root
        canonical_candidate_root = $CanonicalPaths.candidate_root
        candidate_alias = $CandidateRoot
        candidate_marker = $CanonicalPaths.candidate_marker
        marker_state = [string]$MarkerRecord.state
        supplemental_reliability = Get-SupplementalReliability $Resolved.PhysicalDisk
    }
}

function Publish-State {
    param([Parameter(Mandatory)][bool]$WriteRuntimeResult)

    $State.completed_at_utc = [DateTime]::UtcNow.ToString('o')
    $Json = $State | ConvertTo-Json -Depth 12
    if ($WriteRuntimeResult) {
        try {
            [IO.File]::WriteAllText($RuntimeResultPath, $Json, [Text.UTF8Encoding]::new($false))
        }
        catch {
            $State.runtime_result_write_error = $_.Exception.Message
            $Json = $State | ConvertTo-Json -Depth 12
        }
    }
    try {
        Write-Output $Json
    }
    catch {
        # Persistent publication is attempted first for Run mode. Stdout failure
        # must never replace or downgrade the already captured state.
    }
}

try {
    if ($Mode -eq 'Verify') {
        $State.stage = 'POST_PROVISION_VERIFY'
        $State.postcheck = Invoke-PostProvisionCheck
        $State.status = 'PROVISIONED_AND_VERIFIED'
        Publish-State $false
        exit 0
    }

    $State.stage = 'PRE_MUTATION_CHECK'
    $State.precheck = Invoke-PreMutationCheck

    if ($Mode -eq 'Plan') {
        $State.status = 'READY_TO_CONTINUE_AFTER_INITIALIZE'
        $State.stage = 'COMPLETE'
        Publish-State $false
        exit 0
    }

    Assert-Condition ([bool]$IsAdministrator) 'Run mode requires an elevated Administrator token.'
    $TargetNumber = [int]$State.precheck.first_identity.number

    $State.stage = 'FINAL_IDENTITY_BARRIER'
    $FinalTarget = Assert-TargetStillExact $TargetNumber
    Assert-Condition ([string]$FinalTarget.PartitionStyle -ceq 'GPT') 'The final recovery target is not GPT.'
    Assert-Condition ([int]$FinalTarget.NumberOfPartitions -eq 1) 'The final recovery target does not contain exactly one partition.'
    Assert-Condition ([UInt64]$FinalTarget.AllocatedSize -eq $ExpectedRecoveryAllocatedSize) 'The final recovery target allocated size drifted.'
    [void](Get-FrozenMsrPartition -BoundDisk $FinalTarget -RequireOnlyPartition)

    $State.stage = 'CREATE_DATA_PARTITION'
    Register-MutationAttempt 'CREATE_DATA_PARTITION'
    $CreatedPartitions = @(New-Partition -DiskId $ExpectedUniqueId -UseMaximumSize -GptType $BasicDataGuid -AssignDriveLetter:$false -ErrorAction Stop)
    Assert-Condition ($CreatedPartitions.Count -eq 1) 'New-Partition did not return exactly one partition.'
    $CreatedPartitionGuid = [string]$CreatedPartitions[0].Guid
    Assert-Condition (-not [string]::IsNullOrWhiteSpace($CreatedPartitionGuid)) 'The created partition has no stable GPT partition GUID.'
    $State.mutations_completed.Add('CREATE_DATA_PARTITION')

    $State.stage = 'FORMAT_NTFS'
    $AfterPartition = Assert-TargetStillExact $TargetNumber
    $TargetPartitions = @(Get-ExactTargetPartitions $AfterPartition)
    $CreatedPartitionMatches = @($TargetPartitions | Where-Object {
        [string]$_.Guid -ieq $CreatedPartitionGuid -and
        [string]$_.GptType -ieq $BasicDataGuid
    })
    Assert-Condition ($CreatedPartitionMatches.Count -eq 1) 'The newly created partition did not rebind uniquely to the exact Samsung disk.'
    $BoundPartition = $CreatedPartitionMatches[0]
    Assert-Condition (Test-PartitionHasNoDriveLetter $BoundPartition) 'The created partition unexpectedly acquired a drive letter.'
    Register-MutationAttempt 'FORMAT_NTFS_4096_MRIE_SECURE'
    $FormattedVolumes = @(Format-Volume -Partition $BoundPartition -FileSystem NTFS -NewFileSystemLabel $VolumeLabel -AllocationUnitSize 4096 -Confirm:$false -Force -ErrorAction Stop)
    Assert-Condition ($FormattedVolumes.Count -eq 1) 'Format-Volume did not return exactly one volume.'
    $FormattedVolumeUniqueId = [string]$FormattedVolumes[0].UniqueId
    $FormattedVolumeObjectId = [string]$FormattedVolumes[0].ObjectId
    Assert-Condition (-not [string]::IsNullOrWhiteSpace($FormattedVolumeUniqueId)) 'The formatted volume has no stable unique ID.'
    Assert-Condition (-not [string]::IsNullOrWhiteSpace($FormattedVolumeObjectId)) 'The formatted volume has no stable object ID.'
    $State.mutations_completed.Add('FORMAT_NTFS_4096_MRIE_SECURE')

    $State.stage = 'REBIND_FORMATTED_VOLUME'
    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId
    Assert-Condition ([string]$Binding.Volume.FileSystemLabel -ceq $VolumeLabel) 'The exact formatted volume label is not MRIE_SECURE.'
    Assert-Condition ([string]$Binding.Volume.FileSystemType -ceq 'NTFS') 'The exact formatted volume filesystem is not NTFS.'
    Assert-Condition ([UInt32]$Binding.Volume.AllocationUnitSize -eq 4096) 'The exact formatted volume allocation unit is not 4096 bytes.'

    $LabelVolumes = @(Get-Volume -ErrorAction Stop | Where-Object { [string]$_.FileSystemLabel -ceq $VolumeLabel })
    Assert-Condition ($LabelVolumes.Count -eq 1) 'MRIE_SECURE does not identify exactly one formatted volume.'
    Assert-Condition ([string]$LabelVolumes[0].UniqueId -ieq $FormattedVolumeUniqueId) 'MRIE_SECURE labels a different volume.'

    $State.stage = 'PROTECT_VOLUME_ROOT'
    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId
    Register-MutationAttempt 'PROTECT_VOLUME_ROOT_ACL'
    New-ProtectedAcl $Binding.Paths.volume_root
    $State.mutations_completed.Add('PROTECT_VOLUME_ROOT_ACL')
    [void](Get-AclEvidence $Binding.Paths.volume_root)

    $State.stage = 'ASSIGN_M'
    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId
    Assert-DriveLetterAvailable
    Register-MutationAttempt 'ASSIGN_M'
    Set-Partition -InputObject $Binding.Partition -NewDriveLetter $DriveLetter -Confirm:$false -ErrorAction Stop
    $State.mutations_completed.Add('ASSIGN_M')

    $State.stage = 'WAIT_FOR_VOLUME'
    $Binding = $null
    $LastBindingError = 'No binding attempt completed.'
    for ($Attempt = 0; $Attempt -lt 40; $Attempt++) {
        try {
            $Binding = Resolve-ProvisionedBinding `
                -PartitionGuid $CreatedPartitionGuid `
                -VolumeUniqueId $FormattedVolumeUniqueId `
                -VolumeObjectId $FormattedVolumeObjectId `
                -RequireDriveLetter
            break
        }
        catch {
            $LastBindingError = $_.Exception.Message
        }
        Start-Sleep -Milliseconds 250
    }
    Assert-Condition ($null -ne $Binding) "M: did not reconcile to the exact created partition and volume: $LastBindingError"
    [void](Get-AclEvidence $Binding.Paths.volume_root)

    $State.stage = 'CREATE_CANDIDATE_ROOT'
    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId `
        -RequireDriveLetter
    Assert-ChildNameAbsent `
        -ParentPath $Binding.Paths.volume_root `
        -ChildName 'Market Rotation Intelligence Engine' `
        -Message 'The candidate-root name appeared before its guarded creation.'
    Register-MutationAttempt 'CREATE_CANDIDATE_ROOT'
    $CreatedCandidate = New-Item -ItemType Directory -Path $Binding.Paths.candidate_root -ErrorAction Stop
    $State.mutations_completed.Add('CREATE_CANDIDATE_ROOT')
    Assert-Condition ([bool]$CreatedCandidate.PSIsContainer) 'The candidate-root creation did not return a directory.'

    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId `
        -RequireDriveLetter
    $CandidateItem = Get-Item -LiteralPath $Binding.Paths.candidate_root -Force -ErrorAction Stop
    Assert-Condition ([bool]$CandidateItem.PSIsContainer) 'The created candidate root is not a directory.'
    Assert-Condition (($CandidateItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The created candidate root is a reparse point.'

    $State.stage = 'PROTECT_CANDIDATE_ROOT'
    Register-MutationAttempt 'PROTECT_CANDIDATE_ROOT_ACL'
    New-ProtectedAcl $Binding.Paths.candidate_root
    $State.mutations_completed.Add('PROTECT_CANDIDATE_ROOT_ACL')
    [void](Get-AclEvidence $Binding.Paths.candidate_root)

    $State.stage = 'WRITE_CANDIDATE_MARKER'
    $Binding = Resolve-ProvisionedBinding `
        -PartitionGuid $CreatedPartitionGuid `
        -VolumeUniqueId $FormattedVolumeUniqueId `
        -VolumeObjectId $FormattedVolumeObjectId `
        -RequireDriveLetter
    $CandidateItem = Get-Item -LiteralPath $Binding.Paths.candidate_root -Force -ErrorAction Stop
    Assert-Condition (($CandidateItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The candidate root became a reparse point before marker creation.'
    Assert-ChildNameAbsent `
        -ParentPath $Binding.Paths.candidate_root `
        -ChildName 'NONAUTHORITATIVE_CANDIDATE.json' `
        -Message 'The candidate marker appeared before its guarded creation.'
    $CandidateRecord = [ordered]@{
        schema_version = 'mrie.non_authoritative_candidate.v1'
        state = 'NONAUTHORITATIVE_CANDIDATE'
        created_at_utc = [DateTime]::UtcNow.ToString('o')
        authoritative_root = 'C:\Projects\Market Rotation Intelligence Engine'
        candidate_root = $CandidateRoot
        canonical_candidate_root = $Binding.Paths.candidate_root
        disk_serial = $ExpectedSerial
        disk_unique_id = $ExpectedUniqueId
        partition_guid = $CreatedPartitionGuid
        volume_unique_id = [string]$Binding.Volume.UniqueId
        volume_object_id = [string]$Binding.Volume.ObjectId
        migration_authorized = $false
        cutover_authorized = $false
    }
    $MarkerBytes = [Text.UTF8Encoding]::new($false).GetBytes(($CandidateRecord | ConvertTo-Json -Depth 5))
    Register-MutationAttempt 'WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER'
    $MarkerStream = $null
    try {
        $MarkerStream = [IO.File]::Open(
            $Binding.Paths.candidate_marker,
            [IO.FileMode]::CreateNew,
            [IO.FileAccess]::Write,
            [IO.FileShare]::None
        )
        $MarkerStream.Write($MarkerBytes, 0, $MarkerBytes.Length)
        $MarkerStream.Flush()
    }
    finally {
        if ($null -ne $MarkerStream) {
            $MarkerStream.Dispose()
        }
    }
    $State.mutations_completed.Add('WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER')

    $State.stage = 'POST_PROVISION_VERIFY'
    $State.postcheck = Invoke-PostProvisionCheck
    $State.status = 'PROVISIONED_AND_VERIFIED'
    $State.stage = 'COMPLETE'
    Publish-State $true
    exit 0
}
catch {
    $State.status = if ($State.mutation_attempted) { 'PARTIAL_MUTATION_REQUIRES_REVIEW' } else { 'BLOCKED_BEFORE_MUTATION' }
    $State.error = [ordered]@{
        type = $_.Exception.GetType().FullName
        message = $_.Exception.Message
        stage = $State.stage
    }
    Publish-State ($Mode -eq 'Run')
    exit 1
}
