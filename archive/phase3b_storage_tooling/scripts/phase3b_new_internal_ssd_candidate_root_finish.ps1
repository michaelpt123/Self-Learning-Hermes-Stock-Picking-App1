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
$ExpectedDataPartitionGuid = '{73d9852e-d279-4337-8375-6da66d762103}'
$ExpectedDataPartitionNumber = 2
$ExpectedDataPartitionOffset = [UInt64]16777216
$ExpectedDataPartitionSize = [UInt64]1000187363328
$ExpectedVolumeUniqueId = '\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\'
$ExpectedVolumeObjectId = '{1}\\WINDOWS-QOMNG6Q\root/Microsoft/Windows/Storage/Providers_v2\WSP_Volume.ObjectId="{2259b5cd-7405-11f1-9944-806e6f6e6963}:VO:\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\"'
$ExpectedVolumeSize = [UInt64]1000187359232
$ExpectedSystemSerial = 'TY251022A1E0255'
$ExpectedSystemName = 'Timetec 30TT253X2-1T'
$ExpectedUsbSerial = '017E19C250C0'
$ExpectedCustodianSid = 'S-1-5-21-4231702041-3234388728-2310396672-1004'
$VolumeLabel = 'MRIE_SECURE'
$DriveLetter = 'M'
$BasicDataGuid = '{EBD0A0A2-B9E5-4433-87C0-68B6B72699C7}'
$MsrGuid = '{E3C9E316-0B5C-4DB8-817D-F92DF00215AE}'
$AuthoritativeRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$CandidateName = 'Market Rotation Intelligence Engine'
$MarkerName = 'NONAUTHORITATIVE_CANDIDATE.json'
$CandidateRootAlias = 'M:\Market Rotation Intelligence Engine'
$CandidateMarkerAlias = 'M:\Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json'

$InitialRuntimeResultPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_provisioning_runtime_result.json'
$ExpectedInitialRuntimeLength = [UInt64]7279
$ExpectedInitialRuntimeHash = '82FB19582647F40605EEA844F904304DC724B2C27B9D2C47E39AFEA2A44FC7A6'
$ContinuationRuntimeResultPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_provisioning_continuation_runtime_result.json'
$ExpectedContinuationRuntimeLength = [UInt64]9495
$ExpectedContinuationRuntimeHash = 'CB0A0DB42E9FBB68FC29E10E59DB54A86B6C8E2E97CD8AA55D9C61183FF731DF'
$RuntimeResultDirectory = 'C:\Projects\Market Rotation Intelligence Engine\reports'
$RuntimeResultName = 'phase3b_new_internal_ssd_candidate_root_finish_runtime_result.json'
$RuntimeResultPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_new_internal_ssd_candidate_root_finish_runtime_result.json'

$CurrentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
$CurrentPrincipal = [Security.Principal.WindowsPrincipal]::new($CurrentIdentity)
$AdministratorRole = [Security.Principal.WindowsBuiltInRole]::Administrator
$IsAdministrator = $CurrentPrincipal.IsInRole($AdministratorRole)
$CustodianSid = $CurrentIdentity.User
$SystemSid = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
$AdministratorsSid = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')

$State = [ordered]@{
    schema_version = 'mrie.phase3b.new_internal_ssd.candidate_root_finish.v1'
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
        disk_guid = $ExpectedDiskGuid
        data_partition_guid = $ExpectedDataPartitionGuid
        volume_unique_id = $ExpectedVolumeUniqueId
        volume_object_id = $ExpectedVolumeObjectId
    }
    prior_results = $null
    precheck = $null
    mutation_attempted = $false
    mutation_attempts = [Collections.Generic.List[string]]::new()
    mutations_completed = [Collections.Generic.List[string]]::new()
    postcheck = $null
    runtime_result_write_error = $null
    error = $null
}

$script:LastPublishSucceeded = $true

function Assert-Condition {
    param(
        [Parameter(Mandatory)][bool]$Condition,
        [Parameter(Mandatory)][string]$Message
    )

    if (-not $Condition) {
        throw [InvalidOperationException]::new($Message)
    }
}

function Assert-ExactStringSequence {
    param(
        [Parameter(Mandatory)][object[]]$Actual,
        [Parameter(Mandatory)][string[]]$Expected,
        [Parameter(Mandatory)][string]$Message
    )

    $ActualValues = @($Actual | ForEach-Object { [string]$_ })
    Assert-Condition ($ActualValues.Count -eq $Expected.Count) $Message
    for ($Index = 0; $Index -lt $Expected.Count; $Index++) {
        Assert-Condition ([string]$ActualValues[$Index] -ceq [string]$Expected[$Index]) $Message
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
    $AllDisks = @(Get-Disk -ErrorAction Stop)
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
    Assert-Condition ([string]$Target.Guid -ieq $ExpectedDiskGuid) 'The Samsung disk GUID drifted.'
    Assert-Condition (-not [bool]$Target.IsBoot) 'The Samsung unexpectedly has the boot role.'
    Assert-Condition (-not [bool]$Target.IsSystem) 'The Samsung unexpectedly has the system role.'
    Assert-Condition (-not [bool]$Target.IsOffline) 'The Samsung is offline.'
    Assert-Condition (-not [bool]$Target.IsReadOnly) 'The Samsung is read-only.'
    Assert-Condition (-not [bool]$Target.IsClustered) 'The Samsung is clustered.'
    Assert-Condition (-not [bool]$Target.IsHighlyAvailable) 'The Samsung is highly available.'
    Assert-Condition ([string]$Target.HealthStatus -ceq 'Healthy') 'The Samsung disk is not healthy.'
    Assert-Condition (@($Target.OperationalStatus | Where-Object { [string]$_ -ceq 'Online' }).Count -eq 1) 'The Samsung disk is not online.'

    $SystemMatches = @($AllDisks | Where-Object {
        [string]$_.FriendlyName -ceq $ExpectedSystemName -and
        [string]$_.SerialNumber -ceq $ExpectedSystemSerial -and
        [string]$_.BusType -ceq 'SATA' -and
        [bool]$_.IsBoot -and
        [bool]$_.IsSystem
    })
    Assert-Condition ($SystemMatches.Count -eq 1) 'The frozen SATA Windows system disk did not reconcile.'
    Assert-Condition ([int]$SystemMatches[0].Number -ne [int]$Target.Number) 'The target resolved to the Windows system disk.'

    $UsbMatches = @($AllDisks | Where-Object {
        [string]$_.SerialNumber -ceq $ExpectedUsbSerial -and
        [string]$_.BusType -ceq 'USB'
    })
    Assert-Condition ($UsbMatches.Count -eq 1) 'The frozen USB device did not reconcile.'
    Assert-Condition ([int]$UsbMatches[0].Number -ne [int]$Target.Number) 'The target resolved to removable USB media.'

    $Win32Matches = @(Get-CimInstance -ClassName Win32_DiskDrive -ErrorAction Stop | Where-Object {
        [UInt32]$_.Index -eq [UInt32]$Target.Number -and
        [string]$_.Model -ceq $ExpectedFriendlyName -and
        [string]$_.FirmwareRevision -ceq $ExpectedFirmware -and
        [string]$_.SerialNumber -ceq $ExpectedSerial -and
        [string]$_.PNPDeviceID -ceq $ExpectedPnpId -and
        [string]$_.MediaType -ceq 'Fixed hard disk media'
    })
    Assert-Condition ($Win32Matches.Count -eq 1) 'The Win32 Samsung identity did not reconcile.'

    $PhysicalMatches = @(Get-PhysicalDisk -ErrorAction Stop | Where-Object {
        [string]$_.FriendlyName -ceq $ExpectedFriendlyName -and
        [string]$_.SerialNumber -ceq $ExpectedSerial -and
        [string]$_.UniqueId -ceq $ExpectedUniqueId -and
        [UInt64]$_.Size -eq $ExpectedSize -and
        [string]$_.BusType -ceq 'NVMe' -and
        [string]$_.MediaType -ceq 'SSD'
    })
    Assert-Condition ($PhysicalMatches.Count -eq 1) 'The PhysicalDisk Samsung identity did not reconcile.'
    $Physical = $PhysicalMatches[0]
    Assert-Condition ([string]$Physical.HealthStatus -ceq 'Healthy') 'PhysicalDisk health is not Healthy.'
    Assert-Condition (@($Physical.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -eq 1) 'PhysicalDisk operational state is not OK.'
    Assert-Condition (-not [bool]$Physical.IsPartial) 'The PhysicalDisk Samsung target is partial.'

    $PnpMatches = @(Get-PnpDevice -Class DiskDrive -PresentOnly -ErrorAction Stop | Where-Object {
        [string]$_.InstanceId -ceq $ExpectedPnpId -and
        [string]$_.FriendlyName -ceq $ExpectedFriendlyName -and
        [string]$_.Status -ceq 'OK'
    })
    Assert-Condition ($PnpMatches.Count -eq 1) 'The PnP Samsung identity did not reconcile.'

    [pscustomobject]@{
        Disk = $Target
        PhysicalDisk = $Physical
        AllDisks = $AllDisks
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

function Get-ExactTargetPartitions {
    param([Parameter(Mandatory)]$BoundDisk)

    $Partitions = @(Get-Partition -Disk $BoundDisk -ErrorAction Stop)
    foreach ($Partition in $Partitions) {
        Assert-Condition ([int]$Partition.DiskNumber -eq [int]$BoundDisk.Number) 'A partition did not bind to the exact Samsung disk object.'
    }
    return $Partitions
}

function Get-FrozenMsrPartition {
    param(
        [Parameter(Mandatory)]$BoundDisk,
        [Parameter(Mandatory)][object[]]$Partitions
    )

    $Matches = @($Partitions | Where-Object {
        [string]$_.Guid -ieq $ExpectedMsrPartitionGuid -and
        [string]$_.GptType -ieq $MsrGuid -and
        [string]$_.Type -ceq 'Reserved' -and
        [UInt64]$_.Offset -eq $ExpectedMsrOffset -and
        [UInt64]$_.Size -eq $ExpectedMsrSize
    })
    Assert-Condition ($Matches.Count -eq 1) 'The exact Microsoft Reserved partition did not reconcile.'
    $Msr = $Matches[0]
    Assert-Condition (Test-PartitionHasNoDriveLetter $Msr) 'The Microsoft Reserved partition acquired a drive letter.'
    $NonEmptyAccessPaths = @($Msr.AccessPaths | Where-Object { -not [string]::IsNullOrWhiteSpace([string]$_) })
    Assert-Condition ($NonEmptyAccessPaths.Count -eq 0) 'The Microsoft Reserved partition acquired a mount path.'
    $MsrVolumes = @(Get-Volume -Partition $Msr -ErrorAction Stop)
    Assert-Condition ($MsrVolumes.Count -eq 0) 'The Microsoft Reserved partition unexpectedly resolves to a volume.'
    return $Msr
}

function Get-CanonicalVolumePaths {
    param([Parameter(Mandatory)]$BoundVolume)

    $Root = [string]$BoundVolume.Path
    Assert-Condition ([string]$Root -ieq $ExpectedVolumeUniqueId) 'The canonical volume-GUID path drifted.'
    Assert-Condition ($Root.StartsWith('\\?\Volume{', [StringComparison]::OrdinalIgnoreCase)) 'The target volume path is not a volume-GUID path.'
    Assert-Condition ($Root.EndsWith('\', [StringComparison]::Ordinal)) 'The volume-GUID path lacks its terminal separator.'

    [ordered]@{
        volume_root = $Root
        candidate_root = $Root + $CandidateName
        candidate_marker = $Root + $CandidateName + '\' + $MarkerName
    }
}

function Get-AclEvidence {
    param([Parameter(Mandatory)][string]$LiteralPath)

    $Acl = Get-Acl -LiteralPath $LiteralPath -ErrorAction Stop
    $OwnerSid = ([Security.Principal.NTAccount]$Acl.Owner).Translate([Security.Principal.SecurityIdentifier])
    $Rules = @($Acl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier]))
    $ExpectedSids = @($ExpectedCustodianSid, $SystemSid.Value, $AdministratorsSid.Value)
    $ExpectedInheritance = [Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit

    Assert-Condition ([bool]$Acl.AreAccessRulesProtected) "ACL inheritance is not protected on $LiteralPath."
    Assert-Condition ([string]$OwnerSid.Value -ceq $ExpectedCustodianSid) "The frozen Custodian is not owner of $LiteralPath."
    Assert-Condition ($Rules.Count -eq 3) "The ACL on $LiteralPath does not contain exactly three access rules."

    foreach ($Rule in $Rules) {
        Assert-Condition (-not [bool]$Rule.IsInherited) "An inherited access rule exists on $LiteralPath."
        Assert-Condition ($ExpectedSids -ccontains [string]$Rule.IdentityReference.Value) "An unexpected trustee exists on $LiteralPath."
        Assert-Condition ([string]$Rule.AccessControlType -ceq 'Allow') "A non-Allow rule exists on $LiteralPath."
        Assert-Condition ([int]$Rule.FileSystemRights -eq [int][Security.AccessControl.FileSystemRights]::FullControl) "A trustee lacks exact FullControl on $LiteralPath."
        Assert-Condition ([int]$Rule.InheritanceFlags -eq [int]$ExpectedInheritance) "A trustee has unexpected inheritance flags on $LiteralPath."
        Assert-Condition ([int]$Rule.PropagationFlags -eq [int][Security.AccessControl.PropagationFlags]::None) "A trustee has unexpected propagation flags on $LiteralPath."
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
                inherited = [bool]$_.IsInherited
                inheritance = [string]$_.InheritanceFlags
                propagation = [string]$_.PropagationFlags
            }
        })
    }
}

function New-ProtectedCandidateAcl {
    param([Parameter(Mandatory)][string]$CanonicalCandidatePath)

    Assert-Condition ($CanonicalCandidatePath -ieq ($ExpectedVolumeUniqueId + $CandidateName)) 'The ACL target is not the exact canonical candidate root.'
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

    Set-Acl -LiteralPath $CanonicalCandidatePath -AclObject $Acl -ErrorAction Stop
}

function Get-FrozenResultRecord {
    param(
        [Parameter(Mandatory)][string]$LiteralPath,
        [Parameter(Mandatory)][UInt64]$ExpectedLength,
        [Parameter(Mandatory)][string]$ExpectedHash
    )

    Assert-Condition ([IO.File]::Exists($LiteralPath)) "A frozen prior runtime result is missing: $LiteralPath"
    $Item = Get-Item -LiteralPath $LiteralPath -Force -ErrorAction Stop
    Assert-Condition ([UInt64]$Item.Length -eq $ExpectedLength) "A frozen prior runtime-result length changed: $LiteralPath"
    $Hash = (Get-FileHash -LiteralPath $LiteralPath -Algorithm SHA256 -ErrorAction Stop).Hash
    Assert-Condition ([string]$Hash -ceq $ExpectedHash) "A frozen prior runtime-result hash changed: $LiteralPath"
    $Record = Get-Content -LiteralPath $LiteralPath -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop

    [pscustomobject]@{
        Path = $LiteralPath
        Length = [UInt64]$Item.Length
        Hash = [string]$Hash
        Record = $Record
    }
}

function Get-FrozenPriorResults {
    $Initial = Get-FrozenResultRecord `
        -LiteralPath $InitialRuntimeResultPath `
        -ExpectedLength $ExpectedInitialRuntimeLength `
        -ExpectedHash $ExpectedInitialRuntimeHash
    $InitialRecord = $Initial.Record
    Assert-Condition ([string]$InitialRecord.schema_version -ceq 'mrie.phase3b.new_internal_ssd.provisioning.v1') 'The initial result schema drifted.'
    Assert-Condition ([string]$InitialRecord.mode -ceq 'Run') 'The initial result is not a Run result.'
    Assert-Condition ([string]$InitialRecord.status -ceq 'PARTIAL_MUTATION_REQUIRES_REVIEW') 'The initial result status drifted.'
    Assert-Condition ([string]$InitialRecord.stage -ceq 'CREATE_DATA_PARTITION') 'The initial result stage drifted.'
    Assert-Condition ([string]$InitialRecord.frozen_target.unique_id -ceq $ExpectedUniqueId) 'The initial result records another target.'
    Assert-ExactStringSequence -Actual @($InitialRecord.mutation_attempts) -Expected @('INITIALIZE_GPT') -Message 'The initial result mutation-attempt ledger drifted.'
    Assert-ExactStringSequence -Actual @($InitialRecord.mutations_completed) -Expected @('INITIALIZE_GPT') -Message 'The initial result completed-mutation ledger drifted.'

    $Continuation = Get-FrozenResultRecord `
        -LiteralPath $ContinuationRuntimeResultPath `
        -ExpectedLength $ExpectedContinuationRuntimeLength `
        -ExpectedHash $ExpectedContinuationRuntimeHash
    $ContinuationRecord = $Continuation.Record
    Assert-Condition ([string]$ContinuationRecord.schema_version -ceq 'mrie.phase3b.new_internal_ssd.provisioning_continuation.v1') 'The continuation result schema drifted.'
    Assert-Condition ([string]$ContinuationRecord.mode -ceq 'Run') 'The continuation result is not a Run result.'
    Assert-Condition ([string]$ContinuationRecord.status -ceq 'PARTIAL_MUTATION_REQUIRES_REVIEW') 'The continuation result status drifted.'
    Assert-Condition ([string]$ContinuationRecord.stage -ceq 'CREATE_CANDIDATE_ROOT') 'The continuation result stage drifted.'
    Assert-Condition ([bool]$ContinuationRecord.administrator_effective) 'The continuation result did not record its elevated token.'
    Assert-Condition ([string]$ContinuationRecord.custodian_sid -ceq $ExpectedCustodianSid) 'The continuation result Custodian SID drifted.'
    Assert-Condition ([string]$ContinuationRecord.frozen_target.unique_id -ceq $ExpectedUniqueId) 'The continuation result records another target.'
    Assert-ExactStringSequence `
        -Actual @($ContinuationRecord.mutation_attempts) `
        -Expected @('CREATE_DATA_PARTITION', 'FORMAT_NTFS_4096_MRIE_SECURE', 'PROTECT_VOLUME_ROOT_ACL', 'ASSIGN_M', 'CREATE_CANDIDATE_ROOT') `
        -Message 'The continuation mutation-attempt ledger drifted.'
    Assert-ExactStringSequence `
        -Actual @($ContinuationRecord.mutations_completed) `
        -Expected @('CREATE_DATA_PARTITION', 'FORMAT_NTFS_4096_MRIE_SECURE', 'PROTECT_VOLUME_ROOT_ACL', 'ASSIGN_M') `
        -Message 'The continuation completed-mutation ledger drifted.'
    Assert-Condition ([string]$ContinuationRecord.error.type -ceq 'System.ArgumentException') 'The continuation stop type drifted.'
    Assert-Condition ([string]$ContinuationRecord.error.message -like 'Path cannot be the empty string or all whitespace.*') 'The continuation stop message drifted.'

    [ordered]@{
        initial = [ordered]@{
            path = $Initial.Path
            length = $Initial.Length
            sha256 = $Initial.Hash
            status = [string]$InitialRecord.status
            stage = [string]$InitialRecord.stage
        }
        continuation = [ordered]@{
            path = $Continuation.Path
            length = $Continuation.Length
            sha256 = $Continuation.Hash
            status = [string]$ContinuationRecord.status
            stage = [string]$ContinuationRecord.stage
        }
    }
}

function Resolve-ExactProvisionedBinding {
    $Resolved = Resolve-ExactTarget
    $Target = $Resolved.Disk
    Assert-Condition ([string]$Target.PartitionStyle -ceq 'GPT') 'The Samsung is not GPT.'
    Assert-Condition ([int]$Target.NumberOfPartitions -eq 2) 'The Samsung does not report exactly two partitions.'
    Assert-Condition ([UInt64]$Target.LargestFreeExtent -eq 0) 'The Samsung is not fully allocated.'

    $Partitions = @(Get-ExactTargetPartitions $Target | Sort-Object PartitionNumber)
    Assert-Condition ($Partitions.Count -eq 2) 'The Samsung partition set does not contain exactly two partitions.'
    $Msr = Get-FrozenMsrPartition -BoundDisk $Target -Partitions $Partitions
    $DataMatches = @($Partitions | Where-Object {
        [string]$_.Guid -ieq $ExpectedDataPartitionGuid -and
        [string]$_.GptType -ieq $BasicDataGuid -and
        [int]$_.PartitionNumber -eq $ExpectedDataPartitionNumber -and
        [UInt64]$_.Offset -eq $ExpectedDataPartitionOffset -and
        [UInt64]$_.Size -eq $ExpectedDataPartitionSize
    })
    Assert-Condition ($DataMatches.Count -eq 1) 'The exact Samsung Basic Data partition did not reconcile.'
    $Data = $DataMatches[0]
    Assert-Condition ([string]$Data.DriveLetter -ceq $DriveLetter) 'The exact Samsung data partition does not own M:.'
    Assert-Condition (@($Data.AccessPaths | Where-Object { [string]$_ -ieq 'M:\' }).Count -eq 1) 'The exact Samsung data partition does not expose M:\.'

    $Unexpected = @($Partitions | Where-Object {
        [string]$_.Guid -ine $ExpectedMsrPartitionGuid -and
        [string]$_.Guid -ine $ExpectedDataPartitionGuid
    })
    Assert-Condition ($Unexpected.Count -eq 0) 'An unexpected partition exists on the Samsung.'

    $Volumes = @(Get-Volume -Partition $Data -ErrorAction Stop)
    Assert-Condition ($Volumes.Count -eq 1) 'The exact Samsung data partition did not resolve to exactly one volume.'
    $Volume = $Volumes[0]
    Assert-Condition ([string]$Volume.UniqueId -ieq $ExpectedVolumeUniqueId) 'The Samsung volume unique ID drifted.'
    Assert-Condition ([string]$Volume.Path -ieq $ExpectedVolumeUniqueId) 'The Samsung volume canonical path drifted.'
    Assert-Condition ([string]$Volume.ObjectId -ceq $ExpectedVolumeObjectId) 'The Samsung volume object ID drifted.'
    Assert-Condition ([string]$Volume.FileSystemLabel -ceq $VolumeLabel) 'The Samsung volume label is not MRIE_SECURE.'
    Assert-Condition ([string]$Volume.FileSystemType -ceq 'NTFS') 'The Samsung volume filesystem is not NTFS.'
    Assert-Condition ([UInt32]$Volume.AllocationUnitSize -eq 4096) 'The Samsung volume allocation unit is not 4096 bytes.'
    Assert-Condition ([UInt64]$Volume.Size -eq $ExpectedVolumeSize) 'The Samsung volume size drifted.'
    Assert-Condition ([string]$Volume.DriveType -ceq 'Fixed') 'The Samsung volume is not fixed media.'
    Assert-Condition ([string]$Volume.HealthStatus -ceq 'Healthy') 'The Samsung volume is not healthy.'
    Assert-Condition (@($Volume.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -eq 1) 'The Samsung volume operational state is not OK.'

    $AliasVolumes = @(Get-Volume -DriveLetter $DriveLetter -ErrorAction Stop)
    Assert-Condition ($AliasVolumes.Count -eq 1) 'M: did not resolve to exactly one volume.'
    Assert-Condition ([string]$AliasVolumes[0].UniqueId -ieq $ExpectedVolumeUniqueId) 'M: resolves to a different volume unique ID.'
    Assert-Condition ([string]$AliasVolumes[0].ObjectId -ceq $ExpectedVolumeObjectId) 'M: resolves to a different volume object ID.'

    $LabelVolumes = @(Get-Volume -ErrorAction Stop | Where-Object { [string]$_.FileSystemLabel -ceq $VolumeLabel })
    Assert-Condition ($LabelVolumes.Count -eq 1) 'MRIE_SECURE does not identify exactly one volume.'
    Assert-Condition ([string]$LabelVolumes[0].UniqueId -ieq $ExpectedVolumeUniqueId) 'MRIE_SECURE labels a different volume.'

    $LogicalM = @(Get-CimInstance -ClassName Win32_LogicalDisk -ErrorAction Stop | Where-Object { [string]$_.DeviceID -ceq 'M:' })
    Assert-Condition ($LogicalM.Count -eq 1) 'Win32 does not expose exactly one M: logical disk.'
    Assert-Condition ([string]$LogicalM[0].FileSystem -ceq 'NTFS') 'Win32 reports a non-NTFS M: filesystem.'
    Assert-Condition ([string]$LogicalM[0].VolumeName -ceq $VolumeLabel) 'Win32 reports an unexpected M: label.'

    $PsDriveMatches = @(Get-PSDrive -Name $DriveLetter -PSProvider FileSystem -ErrorAction Stop)
    Assert-Condition ($PsDriveMatches.Count -eq 1) 'PowerShell does not expose exactly one FileSystem PSDrive M.'
    Assert-Condition ([string]$PsDriveMatches[0].Provider.Name -ceq 'FileSystem') 'PowerShell PSDrive M uses another provider.'
    Assert-Condition ([string]$PsDriveMatches[0].Root -ceq 'M:\') 'PowerShell PSDrive M is redirected away from the operating-system M:\ root.'
    Assert-Condition ([string]::IsNullOrWhiteSpace([string]$PsDriveMatches[0].DisplayRoot)) 'PowerShell PSDrive M has a redirected display root.'
    $ProviderResolvedM = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath('M:\')
    Assert-Condition ([string]$ProviderResolvedM -ceq 'M:\') 'PowerShell provider resolution redirects M:\ away from the operating-system volume.'

    $ConfiguredPoolMembers = [Collections.Generic.List[object]]::new()
    foreach ($Pool in @(Get-StoragePool -ErrorAction Stop | Where-Object { -not [bool]$_.IsPrimordial })) {
        foreach ($Member in @($Pool | Get-PhysicalDisk -ErrorAction Stop)) {
            $ConfiguredPoolMembers.Add($Member)
        }
    }
    $TargetPoolMembership = @($ConfiguredPoolMembers | Where-Object {
        [string]$_.UniqueId -ceq $ExpectedUniqueId -and
        [string]$_.SerialNumber -ceq $ExpectedSerial
    })
    Assert-Condition ($TargetPoolMembership.Count -eq 0) 'The Samsung belongs to a configured storage pool.'
    Assert-Condition (@(Get-StorageJob -ErrorAction Stop).Count -eq 0) 'A storage job is active.'

    $Paths = Get-CanonicalVolumePaths $Volume
    Assert-Condition ([IO.Directory]::Exists($Paths.volume_root)) 'The canonical Samsung volume root is unavailable.'
    Assert-Condition ([IO.Directory]::Exists('M:\')) 'The M: volume root is unavailable.'
    $CanonicalRootAcl = Get-AclEvidence $Paths.volume_root
    $AliasRootAcl = Get-AclEvidence 'M:\'
    Assert-Condition ([string]$CanonicalRootAcl.sddl -ceq [string]$AliasRootAcl.sddl) 'The M: and canonical volume-root ACL evidence differ.'

    $ResolvedAgain = Resolve-ExactTarget
    Assert-Condition ([int]$ResolvedAgain.Disk.Number -eq [int]$Target.Number) 'The Samsung disk-number alias drifted during binding.'
    Assert-Condition ([string]$ResolvedAgain.Disk.Guid -ieq $ExpectedDiskGuid) 'The Samsung disk GUID drifted during binding.'

    [pscustomobject]@{
        Resolved = $Resolved
        Disk = $Target
        Partitions = $Partitions
        Msr = $Msr
        DataPartition = $Data
        Volume = $Volume
        Paths = $Paths
        RootAcl = $CanonicalRootAcl
    }
}

function Assert-CandidateNamesAbsent {
    param([Parameter(Mandatory)]$Binding)

    Assert-Condition (-not [IO.Directory]::Exists($Binding.Paths.candidate_root)) 'The canonical candidate directory already exists.'
    Assert-Condition (-not [IO.File]::Exists($Binding.Paths.candidate_root)) 'A canonical file collides with the candidate-directory name.'
    Assert-Condition (-not [IO.Directory]::Exists($CandidateRootAlias)) 'The M: candidate directory already exists.'
    Assert-Condition (-not [IO.File]::Exists($CandidateRootAlias)) 'An M: file collides with the candidate-directory name.'

    $CanonicalMatches = @(Get-ChildItem -LiteralPath $Binding.Paths.volume_root -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $CandidateName })
    $AliasMatches = @(Get-ChildItem -LiteralPath 'M:\' -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $CandidateName })
    Assert-Condition ($CanonicalMatches.Count -eq 0) 'The candidate name exists in the canonical volume-root namespace.'
    Assert-Condition ($AliasMatches.Count -eq 0) 'The candidate name exists in the M: volume-root namespace.'
    Assert-Condition (-not [IO.File]::Exists($Binding.Paths.candidate_marker)) 'The canonical candidate marker already exists.'
    Assert-Condition (-not [IO.File]::Exists($CandidateMarkerAlias)) 'The M: candidate marker already exists.'
}

function Get-RealCandidateDirectory {
    param([Parameter(Mandatory)]$Binding)

    $CanonicalMatches = @(Get-ChildItem -LiteralPath $Binding.Paths.volume_root -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $CandidateName })
    $AliasMatches = @(Get-ChildItem -LiteralPath 'M:\' -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $CandidateName })
    Assert-Condition ($CanonicalMatches.Count -eq 1) 'The canonical namespace does not contain exactly one candidate name.'
    Assert-Condition ($AliasMatches.Count -eq 1) 'The M: namespace does not contain exactly one candidate name.'

    $CanonicalItem = Get-Item -LiteralPath $Binding.Paths.candidate_root -Force -ErrorAction Stop
    $AliasItem = Get-Item -LiteralPath $CandidateRootAlias -Force -ErrorAction Stop
    Assert-Condition ([bool]$CanonicalItem.PSIsContainer) 'The canonical candidate is not a directory.'
    Assert-Condition ([bool]$AliasItem.PSIsContainer) 'The M: candidate is not a directory.'
    Assert-Condition ([string]$CanonicalItem.Name -ceq $CandidateName) 'The canonical candidate name casing drifted.'
    Assert-Condition ([string]$AliasItem.Name -ceq $CandidateName) 'The M: candidate name casing drifted.'
    Assert-Condition (($CanonicalItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The canonical candidate is a reparse point.'
    Assert-Condition (($AliasItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The M: candidate is a reparse point.'

    [pscustomobject]@{
        CanonicalItem = $CanonicalItem
        AliasItem = $AliasItem
    }
}

function Assert-CandidateMarkerAbsent {
    param([Parameter(Mandatory)]$Binding)

    Assert-Condition (-not [IO.File]::Exists($Binding.Paths.candidate_marker)) 'The canonical candidate marker already exists.'
    Assert-Condition (-not [IO.File]::Exists($CandidateMarkerAlias)) 'The M: candidate marker already exists.'
    Assert-Condition (-not [IO.Directory]::Exists($Binding.Paths.candidate_marker)) 'A canonical directory collides with the marker name.'
    Assert-Condition (-not [IO.Directory]::Exists($CandidateMarkerAlias)) 'An M: directory collides with the marker name.'
    $CanonicalMatches = @(Get-ChildItem -LiteralPath $Binding.Paths.candidate_root -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $MarkerName })
    $AliasMatches = @(Get-ChildItem -LiteralPath $CandidateRootAlias -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $MarkerName })
    Assert-Condition ($CanonicalMatches.Count -eq 0) 'The marker name exists in the canonical candidate namespace.'
    Assert-Condition ($AliasMatches.Count -eq 0) 'The marker name exists in the M: candidate namespace.'
}

function Get-CandidateEvidence {
    param([Parameter(Mandatory)]$Binding)

    [void](Get-RealCandidateDirectory $Binding)
    $CanonicalAcl = Get-AclEvidence $Binding.Paths.candidate_root
    $AliasAcl = Get-AclEvidence $CandidateRootAlias
    Assert-Condition ([string]$CanonicalAcl.sddl -ceq [string]$AliasAcl.sddl) 'The canonical and M: candidate ACL evidence differ.'

    $CanonicalMarkerMatches = @(Get-ChildItem -LiteralPath $Binding.Paths.candidate_root -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $MarkerName })
    $AliasMarkerMatches = @(Get-ChildItem -LiteralPath $CandidateRootAlias -Force -ErrorAction Stop | Where-Object { [string]$_.Name -ieq $MarkerName })
    Assert-Condition ($CanonicalMarkerMatches.Count -eq 1) 'The canonical candidate does not contain exactly one marker name.'
    Assert-Condition ($AliasMarkerMatches.Count -eq 1) 'The M: candidate does not contain exactly one marker name.'

    $CanonicalMarker = Get-Item -LiteralPath $Binding.Paths.candidate_marker -Force -ErrorAction Stop
    $AliasMarker = Get-Item -LiteralPath $CandidateMarkerAlias -Force -ErrorAction Stop
    Assert-Condition (-not [bool]$CanonicalMarker.PSIsContainer) 'The canonical candidate marker is not a file.'
    Assert-Condition (-not [bool]$AliasMarker.PSIsContainer) 'The M: candidate marker is not a file.'
    Assert-Condition (($CanonicalMarker.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The canonical candidate marker is a reparse point.'
    Assert-Condition (($AliasMarker.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) 'The M: candidate marker is a reparse point.'

    $CanonicalText = Get-Content -LiteralPath $Binding.Paths.candidate_marker -Raw -ErrorAction Stop
    $AliasText = Get-Content -LiteralPath $CandidateMarkerAlias -Raw -ErrorAction Stop
    Assert-Condition ([string]$CanonicalText -ceq [string]$AliasText) 'The canonical and M: marker contents differ.'
    $Record = $CanonicalText | ConvertFrom-Json -ErrorAction Stop
    Assert-Condition ([string]$Record.schema_version -ceq 'mrie.non_authoritative_candidate.v1') 'The candidate marker schema is unexpected.'
    Assert-Condition ([string]$Record.state -ceq 'NONAUTHORITATIVE_CANDIDATE') 'The candidate marker state is not non-authoritative.'
    Assert-Condition ([string]$Record.authoritative_root -ceq $AuthoritativeRoot) 'The candidate marker changed the authoritative root.'
    Assert-Condition ([string]$Record.candidate_root -ceq $CandidateRootAlias) 'The candidate marker records another M: path.'
    Assert-Condition ([string]$Record.canonical_candidate_root -ieq $Binding.Paths.candidate_root) 'The candidate marker records another canonical path.'
    Assert-Condition ([string]$Record.disk_serial -ceq $ExpectedSerial) 'The candidate marker records another disk serial.'
    Assert-Condition ([string]$Record.disk_unique_id -ceq $ExpectedUniqueId) 'The candidate marker records another disk unique ID.'
    Assert-Condition ([string]$Record.disk_guid -ieq $ExpectedDiskGuid) 'The candidate marker records another disk GUID.'
    Assert-Condition ([string]$Record.msr_partition_guid -ieq $ExpectedMsrPartitionGuid) 'The candidate marker records another reserved partition.'
    Assert-Condition ([string]$Record.partition_guid -ieq $ExpectedDataPartitionGuid) 'The candidate marker records another data partition.'
    Assert-Condition ([string]$Record.volume_unique_id -ieq $ExpectedVolumeUniqueId) 'The candidate marker records another volume unique ID.'
    Assert-Condition ([string]$Record.volume_object_id -ceq $ExpectedVolumeObjectId) 'The candidate marker records another volume object ID.'
    Assert-Condition ([string]$Record.volume_label -ceq $VolumeLabel) 'The candidate marker records another volume label.'
    Assert-Condition (-not [bool]$Record.candidate_is_authoritative) 'The candidate marker improperly declares the candidate authoritative.'
    Assert-Condition (-not [bool]$Record.migration_authorized) 'The candidate marker improperly authorizes migration.'
    Assert-Condition (-not [bool]$Record.cutover_authorized) 'The candidate marker improperly authorizes cutover.'
    Assert-Condition (-not [string]::IsNullOrWhiteSpace([string]$Record.created_at_utc)) 'The candidate marker lacks its creation timestamp.'

    $CanonicalHash = (Get-FileHash -LiteralPath $Binding.Paths.candidate_marker -Algorithm SHA256 -ErrorAction Stop).Hash
    $AliasHash = (Get-FileHash -LiteralPath $CandidateMarkerAlias -Algorithm SHA256 -ErrorAction Stop).Hash
    Assert-Condition ([string]$CanonicalHash -ceq [string]$AliasHash) 'The canonical and M: marker hashes differ.'

    [ordered]@{
        canonical_candidate_root = $Binding.Paths.candidate_root
        candidate_alias = $CandidateRootAlias
        candidate_root_acl = $CanonicalAcl
        marker_path = $Binding.Paths.candidate_marker
        marker_alias = $CandidateMarkerAlias
        marker_length = [UInt64]$CanonicalMarker.Length
        marker_sha256 = [string]$CanonicalHash
        marker_state = [string]$Record.state
        marker_created_at_utc = [string]$Record.created_at_utc
    }
}

function Get-BindingEvidence {
    param([Parameter(Mandatory)]$Binding)

    [ordered]@{
        disk = Get-DiskSummary $Binding.Disk
        msr_partition = [ordered]@{
            number = [int]$Binding.Msr.PartitionNumber
            guid = [string]$Binding.Msr.Guid
            gpt_type = [string]$Binding.Msr.GptType
            offset = [UInt64]$Binding.Msr.Offset
            size_bytes = [UInt64]$Binding.Msr.Size
        }
        data_partition = [ordered]@{
            number = [int]$Binding.DataPartition.PartitionNumber
            guid = [string]$Binding.DataPartition.Guid
            gpt_type = [string]$Binding.DataPartition.GptType
            offset = [UInt64]$Binding.DataPartition.Offset
            size_bytes = [UInt64]$Binding.DataPartition.Size
            drive_letter = [string]$Binding.DataPartition.DriveLetter
            access_paths = @($Binding.DataPartition.AccessPaths | ForEach-Object { [string]$_ })
        }
        volume = [ordered]@{
            unique_id = [string]$Binding.Volume.UniqueId
            object_id = [string]$Binding.Volume.ObjectId
            path = [string]$Binding.Volume.Path
            drive_letter = [string]$Binding.Volume.DriveLetter
            label = [string]$Binding.Volume.FileSystemLabel
            filesystem = [string]$Binding.Volume.FileSystemType
            allocation_unit_size = [UInt32]$Binding.Volume.AllocationUnitSize
            size_bytes = [UInt64]$Binding.Volume.Size
            remaining_bytes = [UInt64]$Binding.Volume.SizeRemaining
            health_status = [string]$Binding.Volume.HealthStatus
            operational_status = @($Binding.Volume.OperationalStatus | ForEach-Object { [string]$_ })
        }
        volume_root_acl = $Binding.RootAcl
        canonical_volume_root = $Binding.Paths.volume_root
        powershell_m_root = 'M:\'
    }
}

function Assert-RuntimeResultNameAbsent {
    Assert-Condition ([IO.Directory]::Exists($RuntimeResultDirectory)) 'The project-local reports directory is unavailable.'
    Assert-Condition (-not [IO.File]::Exists($RuntimeResultPath)) 'The immutable finish runtime-result file already exists.'
    Assert-Condition (-not [IO.Directory]::Exists($RuntimeResultPath)) 'A directory collides with the immutable finish runtime-result path.'
    $Matches = @(Get-ChildItem -LiteralPath $RuntimeResultDirectory -Force -ErrorAction Stop | Where-Object {
        [string]$_.Name -ieq $RuntimeResultName
    })
    Assert-Condition ($Matches.Count -eq 0) 'The immutable finish runtime-result name already exists in the reports namespace.'
}

function Invoke-PreMutationCheck {
    Assert-Condition ([string]$CustodianSid.Value -ceq $ExpectedCustodianSid) 'The current identity is not the frozen Custodian SID.'
    Assert-RuntimeResultNameAbsent
    $PriorResults = Get-FrozenPriorResults
    $Binding = Resolve-ExactProvisionedBinding
    Assert-CandidateNamesAbsent $Binding

    [ordered]@{
        disposition = 'READY_TO_FINISH_CANDIDATE_ROOT'
        prior_results = $PriorResults
        binding = Get-BindingEvidence $Binding
        candidate_root_absent = $true
        candidate_marker_absent = $true
    }
}

function Invoke-PostCheck {
    $PriorResults = Get-FrozenPriorResults
    $Binding = Resolve-ExactProvisionedBinding
    $Candidate = Get-CandidateEvidence $Binding

    [ordered]@{
        disposition = 'CANDIDATE_ROOT_FINISHED_AND_VERIFIED'
        prior_results = $PriorResults
        binding = Get-BindingEvidence $Binding
        candidate = $Candidate
        authoritative_root = $AuthoritativeRoot
        migration_authorized = $false
        cutover_authorized = $false
    }
}

function Register-MutationAttempt {
    param([Parameter(Mandatory)][string]$Name)

    $State.mutation_attempted = $true
    $State.mutation_attempts.Add($Name)
}

function Write-TextFileCreateNew {
    param(
        [Parameter(Mandatory)][string]$LiteralPath,
        [Parameter(Mandatory)][string]$Text
    )

    $Bytes = [Text.UTF8Encoding]::new($false).GetBytes($Text)
    $Stream = $null
    try {
        $Stream = [IO.File]::Open(
            $LiteralPath,
            [IO.FileMode]::CreateNew,
            [IO.FileAccess]::Write,
            [IO.FileShare]::None
        )
        $Stream.Write($Bytes, 0, $Bytes.Length)
        $Stream.Flush($true)
    }
    finally {
        if ($null -ne $Stream) {
            $Stream.Dispose()
        }
    }
}

function Publish-State {
    param([Parameter(Mandatory)][bool]$WriteRuntimeResult)

    $State.completed_at_utc = [DateTime]::UtcNow.ToString('o')
    $Json = $State | ConvertTo-Json -Depth 14
    $script:LastPublishSucceeded = $true
    if ($WriteRuntimeResult) {
        try {
            Write-TextFileCreateNew -LiteralPath $RuntimeResultPath -Text $Json
        }
        catch {
            $script:LastPublishSucceeded = $false
            $State.runtime_result_write_error = $_.Exception.Message
            $Json = $State | ConvertTo-Json -Depth 14
        }
    }

    try {
        Write-Output $Json
    }
    catch {
        # The immutable Run result is attempted before stdout. A stdout failure
        # cannot replace or downgrade already persisted evidence.
    }
}

try {
    if ($Mode -eq 'Verify') {
        $State.stage = 'VERIFY_FINISHED_CANDIDATE_ROOT'
        $State.postcheck = Invoke-PostCheck
        $State.status = 'CANDIDATE_ROOT_FINISHED_AND_VERIFIED'
        $State.stage = 'COMPLETE'
        Publish-State $false
        exit 0
    }

    $State.stage = 'PRE_MUTATION_CHECK'
    $State.precheck = Invoke-PreMutationCheck
    $State.prior_results = $State.precheck.prior_results

    if ($Mode -eq 'Plan') {
        $State.status = 'READY_TO_FINISH_CANDIDATE_ROOT'
        $State.stage = 'COMPLETE'
        Publish-State $false
        exit 0
    }

    Assert-Condition (-not [bool]$IsAdministrator) 'Run mode must remain non-elevated.'

    $State.stage = 'FINAL_BINDING_BARRIER'
    $Binding = Resolve-ExactProvisionedBinding
    Assert-CandidateNamesAbsent $Binding

    $State.stage = 'CREATE_CANDIDATE_ROOT'
    $Binding = Resolve-ExactProvisionedBinding
    Assert-CandidateNamesAbsent $Binding
    Register-MutationAttempt 'CREATE_CANDIDATE_ROOT'
    $CreatedCandidate = New-Item -ItemType Directory -Path $CandidateRootAlias -ErrorAction Stop
    $State.mutations_completed.Add('CREATE_CANDIDATE_ROOT')
    Assert-Condition ([bool]$CreatedCandidate.PSIsContainer) 'The candidate-root creation did not return a directory.'

    $State.stage = 'VERIFY_CREATED_CANDIDATE_ROOT'
    $Binding = Resolve-ExactProvisionedBinding
    [void](Get-RealCandidateDirectory $Binding)
    Assert-CandidateMarkerAbsent $Binding

    $State.stage = 'PROTECT_CANDIDATE_ROOT'
    $Binding = Resolve-ExactProvisionedBinding
    [void](Get-RealCandidateDirectory $Binding)
    Assert-CandidateMarkerAbsent $Binding
    Register-MutationAttempt 'PROTECT_CANDIDATE_ROOT_ACL'
    New-ProtectedCandidateAcl -CanonicalCandidatePath $Binding.Paths.candidate_root
    $State.mutations_completed.Add('PROTECT_CANDIDATE_ROOT_ACL')

    $State.stage = 'VERIFY_PROTECTED_CANDIDATE_ROOT'
    $Binding = Resolve-ExactProvisionedBinding
    [void](Get-RealCandidateDirectory $Binding)
    [void](Get-AclEvidence $Binding.Paths.candidate_root)
    Assert-CandidateMarkerAbsent $Binding

    $State.stage = 'WRITE_CANDIDATE_MARKER'
    $Binding = Resolve-ExactProvisionedBinding
    [void](Get-RealCandidateDirectory $Binding)
    [void](Get-AclEvidence $Binding.Paths.candidate_root)
    Assert-CandidateMarkerAbsent $Binding
    $CandidateRecord = [ordered]@{
        schema_version = 'mrie.non_authoritative_candidate.v1'
        state = 'NONAUTHORITATIVE_CANDIDATE'
        created_at_utc = [DateTime]::UtcNow.ToString('o')
        authoritative_root = $AuthoritativeRoot
        candidate_root = $CandidateRootAlias
        canonical_candidate_root = $Binding.Paths.candidate_root
        disk_serial = $ExpectedSerial
        disk_unique_id = $ExpectedUniqueId
        disk_guid = $ExpectedDiskGuid
        msr_partition_guid = $ExpectedMsrPartitionGuid
        partition_guid = $ExpectedDataPartitionGuid
        volume_unique_id = $ExpectedVolumeUniqueId
        volume_object_id = $ExpectedVolumeObjectId
        volume_label = $VolumeLabel
        candidate_is_authoritative = $false
        migration_authorized = $false
        cutover_authorized = $false
    }
    Register-MutationAttempt 'WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER'
    Write-TextFileCreateNew -LiteralPath $CandidateMarkerAlias -Text ($CandidateRecord | ConvertTo-Json -Depth 6)
    $State.mutations_completed.Add('WRITE_NONAUTHORITATIVE_CANDIDATE_MARKER')

    $State.stage = 'POST_FINISH_VERIFY'
    $State.postcheck = Invoke-PostCheck
    $State.status = 'CANDIDATE_ROOT_FINISHED_AND_VERIFIED'
    $State.stage = 'COMPLETE'
    Publish-State $true
    if (-not $script:LastPublishSucceeded) {
        exit 1
    }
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
