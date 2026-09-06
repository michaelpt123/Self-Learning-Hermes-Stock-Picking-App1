[CmdletBinding()]
param(
    [ValidateSet('Validate', 'Run')]
    [string]$Mode = 'Validate',
    [switch]$DefineOnly,
    [string]$LauncherSourceSha256 = '',
    [string]$ControllerSourceSha256 = '',
    [byte[]]$StartupAttestationKey = @(),
    [byte[]]$StartupAttestationNonce = @()
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# This script has exactly one live target.  Drive M is an alias only; every
# mutating call uses a retained handle opened through the frozen volume GUID.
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
$ExpectedVolumeUniqueId = '\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\'
$ExpectedVolumeObjectId = '{1}\\WINDOWS-QOMNG6Q\root/Microsoft/Windows/Storage/Providers_v2\WSP_Volume.ObjectId="{2259b5cd-7405-11f1-9944-806e6f6e6963}:VO:\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\"'
$ExpectedVolumeSize = [UInt64]1000187359232
$ExpectedSystemSerial = 'TY251022A1E0255'
$ExpectedSystemName = 'Timetec 30TT253X2-1T'
$ExpectedUsbSerial = '017E19C250C0'
$ExpectedDataPartitionNumber = 2
$ExpectedDataPartitionOffset = [UInt64]16777216
$ExpectedDataPartitionSize = [UInt64]1000187363328
$ExpectedCustodianSid = 'S-1-5-21-4231702041-3234388728-2310396672-1004'
$ExpectedTargetLength = [Int64]56
$ExpectedTargetAttributes = [UInt32]0x26
$ExpectedMarkerLength = [Int64]1133
$VolumeLabel = 'MRIE_SECURE'
$DriveLetter = 'M'
$CandidateName = 'Market Rotation Intelligence Engine'
$MarkerName = 'NONAUTHORITATIVE_CANDIDATE.json'
$SystemMetadataName = 'System Volume Information'
$TargetName = '.dropbox.device'
$CandidatePath = $ExpectedVolumeUniqueId + $CandidateName
$MarkerPath = $CandidatePath + '\' + $MarkerName
$TargetPath = $ExpectedVolumeUniqueId + $TargetName
$AuthoritativeRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$FixtureRoot = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3b_r4_root_residue_fixture'
$BasicDataGuid = '{EBD0A0A2-B9E5-4433-87C0-68B6B72699C7}'
$MsrGuid = '{E3C9E316-0B5C-4DB8-817D-F92DF00215AE}'

$FrozenControllerNativePath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_root_residue_remediation.native.dll'
$FrozenControllerNativeSha256 = '50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862'
$FrozenControllerNativeSize = [UInt64]51200
$FrozenControllerNativeFullName = 'phase3b_r4_root_residue_remediation.native, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null'
$FrozenControllerNativeModuleVersionId = '11694045-B72E-4554-B735-9314595F343A'

# These values are deliberately not guessed.  The execution-freeze patch must
# replace them with the exact reviewed audit identity before the integrated Run
# can proceed.  There is deliberately no separately invokable fixture or audit.
$FrozenR4AuditPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_post_remediation_readiness_audit.ps1'
$FrozenR4AuditSha256 = 'DE187D9DE76C064AC938EF768D1FF00E1E3DB824E700FC8AB1B15E05BE7F6C04'
$FrozenR4AuditSize = [UInt64]144460
$FrozenR4StorageHelperPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_storage_observation.ps1'
$FrozenR4StorageHelperSha256 = '0F84CC7DA0BF610B861FD44E96ACC62725872411837DF0205FD00E16FE6014FF'
$FrozenR4StorageHelperSize = [UInt64]26236
$FrozenR4NativePath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_post_remediation_readiness_audit.native.dll'
$FrozenR4NativeSha256 = '5B6058BA903BE220445C68B39C4063D30D982AE66A836A4162D34201A211AEFE'
$FrozenR4NativeSize = [UInt64]43520
$FrozenR4NativeFullName = 'phase3b_r4_post_remediation_readiness_audit.native, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null'
$FrozenR4NativeModuleVersionId = '071298B9-6F7D-482B-85A7-01C09EF74C64'
$FrozenR4AttemptId = '942560f44ffa4187ba8d5feff5fef278'
$ExpectedWindowsPowerShellPath = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$MaxFrozenR4AuditBytes = [UInt64]1048576
$MaxFrozenR4StorageHelperBytes = [UInt64]262144
$MaxFrozenR4NativeBytes = [UInt64]524288
$MaxFrozenR4EnvelopeBytes = [UInt64]65536
$TrustedWindowsPowerShellHome = 'C:\Windows\System32\WindowsPowerShell\v1.0'
$TrustedModuleRoot = 'C:\Windows\System32\WindowsPowerShell\v1.0\Modules'
$TrustedStorageManifest = 'C:\Windows\System32\WindowsPowerShell\v1.0\Modules\Storage\Storage.psd1'
$TrustedCimManifest = 'C:\Windows\System32\WindowsPowerShell\v1.0\Modules\CimCmdlets\CimCmdlets.psd1'
$TrustedPnpManifest = 'C:\Windows\System32\WindowsPowerShell\v1.0\Modules\PnpDevice\PnpDevice.psd1'

$ExpectedSystemSid = 'S-1-5-18'
$ExpectedAdministratorsSid = 'S-1-5-32-544'
$ExpectedFullControlMask = [UInt32]0x001F01FF
$ExpectedCustodianRootMask = [UInt32]0x001200A9

$FrozenProcessBasenames = @(
    'Dropbox.exe',
    'DropboxUpdate.exe',
    'DropboxInstaller.exe',
    'DropboxService.exe',
    'DbxSvc.exe'
)
$FrozenServiceNames = @('dbxsvc', 'DropboxUpdate', 'DropboxUpdater')

# Native desired-access and sharing values are deliberately explicit.  The
# root and target barriers omit FILE_SHARE_WRITE and FILE_SHARE_DELETE.
$RootBarrierDesiredAccessPlan = [UInt32]0x00020081 # + FILE_LIST_DIRECTORY
$RootBarrierDesiredAccessRun = [UInt32]0x00060081  # + WRITE_DAC
$TargetBarrierDesiredAccess = [UInt32]0x00030080   # DELETE | READ_CONTROL | FILE_READ_ATTRIBUTES
$MetadataDesiredAccess = [UInt32]0x00020080
$DirectoryEnumerationDesiredAccess = [UInt32]0x00020081
$ExactReadDesiredAccess = [UInt32]0x00020081
$FixtureCleanupDesiredAccess = [UInt32]0x00070081 # DELETE | WRITE_DAC | READ_CONTROL | LIST_DIRECTORY | READ_ATTRIBUTES
$FixtureRootCreateDesiredAccess = [UInt32]0x00070087 # cleanup + ADD_FILE + ADD_SUBDIRECTORY
$FixtureParentCreateDesiredAccess = [UInt32]0x00070085 # cleanup + ADD_SUBDIRECTORY
$FixtureReportsDesiredAccess = [UInt32]0x00020085 # READ_CONTROL | LIST | ADD_SUBDIRECTORY | READ_ATTRIBUTES
$RuntimeResultReportsDesiredAccess = [UInt32]0x00020083 # READ_CONTROL | LIST | ADD_FILE | READ_ATTRIBUTES
$RuntimeResultFileDesiredAccess = [UInt32]0x00020083 # READ_CONTROL | READ_DATA | WRITE_DATA | READ_ATTRIBUTES
$RestrictiveShareMode = [UInt32]0x00000001        # FILE_SHARE_READ only
$MetadataShareMode = [UInt32]0x00000007           # READ | WRITE | DELETE


function Initialize-NativeInterop {
    param([switch]$RequirePreloaded)

    Assert-Condition ([IO.Path]::GetFullPath($FrozenControllerNativePath) -ceq $FrozenControllerNativePath) 'The controller native DLL path is not exact and absolute.'
    Assert-Condition ([IO.Path]::GetDirectoryName($FrozenControllerNativePath) -ceq ($AuthoritativeRoot + '\scripts')) 'The controller native DLL escaped the project-local scripts directory.'
    Assert-Condition ($FrozenControllerNativeSha256 -cmatch '^[A-F0-9]{64}$') 'The controller native DLL SHA-256 is not frozen.'
    Assert-Condition ($FrozenControllerNativeSize -gt 0 -and $FrozenControllerNativeSize -le 524288) 'The controller native DLL size is not a valid frozen value.'
    Assert-Condition ($FrozenControllerNativeModuleVersionId -cmatch '^[A-F0-9]{8}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{12}$') 'The controller native DLL MVID is not frozen.'
    $NativeType = 'Mrie.Phase3BR4R.Native' -as [type]
    $AssemblyPreloaded = $null -ne $NativeType
    if ($RequirePreloaded) {
        Assert-Condition $AssemblyPreloaded 'Run requires the launcher to preload the exact controller native assembly from embedded retained bytes.'
    }
    if ($AssemblyPreloaded) {
        $Assembly = $NativeType.Assembly
    } else {
        [byte[]]$NativeBytes = [IO.File]::ReadAllBytes($FrozenControllerNativePath)
        Assert-Condition ([UInt64]$NativeBytes.Length -eq $FrozenControllerNativeSize) 'The controller native DLL byte size drifted.'
        Assert-Condition ((ConvertTo-UpperSha256 $NativeBytes) -ceq $FrozenControllerNativeSha256) 'The controller native DLL SHA-256 drifted.'
        $Assembly = [Reflection.Assembly]::Load($NativeBytes)
        $NativeType = $Assembly.GetType('Mrie.Phase3BR4R.Native', $false, $false)
    }
    Assert-Condition ([string]::IsNullOrEmpty([string]$Assembly.Location)) 'The controller native DLL was not loaded from retained bytes only.'
    Assert-Condition ([string]$Assembly.FullName -ceq $FrozenControllerNativeFullName) 'The controller native assembly full name drifted.'
    $ObservedMvid = $Assembly.ManifestModule.ModuleVersionId.ToString('D').ToUpperInvariant()
    Assert-Condition ($ObservedMvid -ceq $FrozenControllerNativeModuleVersionId) 'The controller native assembly MVID drifted.'
    Assert-Condition ($null -ne $NativeType -and $NativeType.IsPublic -and $NativeType.IsAbstract -and $NativeType.IsSealed) 'The exact controller native static type is absent.'
    Assert-Condition ([object]::ReferenceEquals($NativeType.Assembly, $Assembly)) 'The controller native type resolved from a different assembly.'
    $ContractMethod = $NativeType.GetMethod('AssertNativeBehaviorContract')
    Assert-Condition ($null -ne $ContractMethod -and $ContractMethod.IsPublic -and $ContractMethod.IsStatic) 'The controller native behavior assertion export is absent.'
    Assert-Condition ($ContractMethod.ReturnType -eq [void] -and $ContractMethod.GetParameters().Count -eq 0) 'The controller native behavior assertion signature drifted.'
    [void]$ContractMethod.Invoke($null, @())
    [ordered]@{
        path = $FrozenControllerNativePath
        sha256 = $FrozenControllerNativeSha256
        size_bytes = [UInt64]$FrozenControllerNativeSize
        assembly_full_name = [string]$Assembly.FullName
        module_version_id = $ObservedMvid
        loaded_from_retained_bytes = $true
        assembly_preloaded = [bool]$AssemblyPreloaded
        live_compilation = $false
        native_abi_asserted = $true
        native_behavior_contract_asserted = $true
    }
}

function ConvertTo-UpperHex {
    param([Parameter(Mandatory)][byte[]]$Bytes)
    ([BitConverter]::ToString($Bytes)).Replace('-', '')
}

function Write-ControllerStartAttestation {
    param(
        [Parameter(Mandatory)][string]$LauncherSha256,
        [Parameter(Mandatory)][string]$ControllerSha256,
        [Parameter(Mandatory)][byte[]]$Key,
        [Parameter(Mandatory)][byte[]]$Nonce
    )

    Assert-Condition ($FrozenR4AttemptId -cmatch '^[a-f0-9]{32}$') 'The controller-start attestation requires the exact frozen attempt ID.'
    Assert-Condition ($LauncherSha256 -cmatch '^[A-F0-9]{64}$') 'The controller-start attestation requires the exact uppercase launcher SHA-256.'
    Assert-Condition ($ControllerSha256 -cmatch '^[A-F0-9]{64}$') 'The controller-start attestation requires the exact uppercase controller SHA-256.'
    Assert-Condition ($FrozenControllerNativeSha256 -cmatch '^[A-F0-9]{64}$') 'The controller-start attestation requires the exact frozen controller-native SHA-256.'
    Assert-Condition ($Key.Length -eq 32) 'The controller-start attestation key must contain exactly 32 bytes.'
    Assert-Condition ($Nonce.Length -eq 32) 'The controller-start attestation nonce must contain exactly 32 bytes.'

    $Schema = 'MRIE_PHASE3B_R4_CONTROLLER_START_V1'
    $ProcessIdText = ([Diagnostics.Process]::GetCurrentProcess().Id).ToString([Globalization.CultureInfo]::InvariantCulture)
    $NonceHex = ConvertTo-UpperHex $Nonce
    $CanonicalText = @(
        $Schema,
        $FrozenR4AttemptId,
        $LauncherSha256,
        $ControllerSha256,
        $FrozenControllerNativeSha256,
        $ProcessIdText,
        $NonceHex
    ) -join "`n"
    [byte[]]$CanonicalBytes = [Text.Encoding]::ASCII.GetBytes($CanonicalText)
    [byte[]]$MacBytes = $null
    $Hmac = $null
    try {
        $Hmac = [Security.Cryptography.HMACSHA256]::new($Key)
        $MacBytes = $Hmac.ComputeHash($CanonicalBytes)
    }
    finally {
        if ($null -ne $Hmac) { $Hmac.Dispose() }
        [Array]::Clear($Key, 0, $Key.Length)
    }
    $MacHex = ConvertTo-UpperHex $MacBytes
    $Frame = @(
        $Schema,
        $FrozenR4AttemptId,
        $LauncherSha256,
        $ControllerSha256,
        $FrozenControllerNativeSha256,
        $ProcessIdText,
        $NonceHex,
        $MacHex
    ) -join '|'
    [byte[]]$FrameBytes = [Text.UTF8Encoding]::new($false, $true).GetBytes($Frame + "`r`n")
    $ErrorStream = [Console]::OpenStandardError()
    $ErrorStream.Write($FrameBytes, 0, $FrameBytes.Length)
    $ErrorStream.Flush()

    [ordered]@{
        schema = $Schema
        attempt_id = $FrozenR4AttemptId
        launcher_source_sha256 = $LauncherSha256
        controller_source_sha256 = $ControllerSha256
        controller_native_sha256 = $FrozenControllerNativeSha256
        process_id = [int]$ProcessIdText
        nonce_hex = $NonceHex
        hmac_sha256 = $MacHex
        frame_encoding = 'UTF-8'
        frame_terminator = 'CRLF'
        key_cleared = $true
    }
}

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
    $ActualStrings = @($Actual | ForEach-Object { [string]$_ })
    Assert-Condition ($ActualStrings.Count -eq $Expected.Count) $Message
    for ($Index = 0; $Index -lt $Expected.Count; $Index++) {
        Assert-Condition ($ActualStrings[$Index] -ceq $Expected[$Index]) $Message
    }
}

function ConvertTo-UpperSha256 {
    param([Parameter(Mandatory)][byte[]]$Bytes)
    $Sha = [Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($Sha.ComputeHash($Bytes))).Replace('-', '')
    }
    finally {
        $Sha.Dispose()
    }
}

function Convert-FileEvidence {
    param([Parameter(Mandatory)]$Evidence)
    [ordered]@{
        final_path = [string]$Evidence.FinalPath
        volume_serial_number = ('{0:X16}' -f [UInt64]$Evidence.VolumeSerialNumber)
        file_id = [string]$Evidence.FileIdHex
        allocation_size = [Int64]$Evidence.AllocationSize
        length = [Int64]$Evidence.Length
        link_count = [UInt32]$Evidence.LinkCount
        delete_pending = [bool]$Evidence.DeletePending
        is_directory = [bool]$Evidence.IsDirectory
        attributes = ('0x{0:X8}' -f [UInt32]$Evidence.Attributes)
        reparse_tag = ('0x{0:X8}' -f [UInt32]$Evidence.ReparseTag)
        creation_time = [Int64]$Evidence.CreationTime
        last_access_time = [Int64]$Evidence.LastAccessTime
        last_write_time = [Int64]$Evidence.LastWriteTime
        change_time = [Int64]$Evidence.ChangeTime
    }
}

function Convert-SecurityEvidence {
    param([Parameter(Mandatory)]$Evidence)
    [ordered]@{
        owner_sid = [string]$Evidence.OwnerSid
        group_sid = [string]$Evidence.GroupSid
        control = ('0x{0:X4}' -f ([int]$Evidence.Control -band 0xFFFF))
        dacl_hex = [string]$Evidence.DaclHex
        sddl = [string]$Evidence.Sddl
        observable_hash_sha256 = [string]$Evidence.ObservableHashSha256
        aces = @($Evidence.Aces | ForEach-Object {
            [ordered]@{
                sid = [string]$_.Sid
                mask = ('0x{0:X8}' -f ([UInt32]$_.Mask))
                flags = ('0x{0:X2}' -f ([int]$_.AceFlags -band 0xFF))
                type = [string]$_.AceType
                inherited = [bool]$_.Inherited
            }
        })
    }
}

function Assert-FileIdentityEqual {
    param(
        [Parameter(Mandatory)]$First,
        [Parameter(Mandatory)]$Second,
        [Parameter(Mandatory)][string]$Label
    )
    Assert-Condition ([UInt64]$First.VolumeSerialNumber -eq [UInt64]$Second.VolumeSerialNumber) "$Label volume serial drifted."
    Assert-Condition ([string]$First.FileIdHex -ceq [string]$Second.FileIdHex) "$Label native file ID drifted."
    Assert-Condition ([string]$First.FinalPath -ieq [string]$Second.FinalPath) "$Label final GUID path drifted."
    Assert-Condition ([bool]$First.IsDirectory -eq [bool]$Second.IsDirectory) "$Label type drifted."
    Assert-Condition ([UInt32]$First.ReparseTag -eq [UInt32]$Second.ReparseTag) "$Label reparse tag drifted."
}

function Assert-TargetEvidence {
    param([Parameter(Mandatory)]$Evidence)
    Assert-Condition ([string]$Evidence.FinalPath -ieq $TargetPath) 'The retained target handle resolved away from the frozen volume-GUID path.'
    Assert-Condition (-not [bool]$Evidence.IsDirectory) 'The target is no longer a regular file entry.'
    Assert-Condition ([Int64]$Evidence.Length -eq $ExpectedTargetLength) 'The target length drifted from 56 bytes.'
    Assert-Condition ([UInt32]$Evidence.LinkCount -eq 1) 'The target link count is not exactly one.'
    Assert-Condition (-not [bool]$Evidence.DeletePending) 'The target was already delete-pending.'
    Assert-Condition ([UInt32]$Evidence.Attributes -eq $ExpectedTargetAttributes) 'The target attributes drifted.'
    Assert-Condition ([UInt32]$Evidence.ReparseTag -eq 0) 'The target is a reparse point.'
}

function Assert-TreeFullControlSecurity {
    param(
        [Parameter(Mandatory)]$Evidence,
        [Parameter(Mandatory)][string]$Label
    )
    Assert-Condition (($Evidence.Control -band 0x1000) -ne 0) "$Label DACL is not protected."
    Assert-Condition ($Evidence.Aces.Count -eq 3) "$Label does not have exactly three ACEs."
    $ExpectedSids = @($ExpectedCustodianSid, $ExpectedSystemSid, $ExpectedAdministratorsSid)
    foreach ($Ace in @($Evidence.Aces)) {
        Assert-Condition ($ExpectedSids -ccontains [string]$Ace.Sid) "$Label has an unexpected trustee."
        Assert-Condition ([string]$Ace.AceType -ceq 'AccessAllowed') "$Label has a non-Allow ACE."
        Assert-Condition ([UInt32]$Ace.Mask -eq $ExpectedFullControlMask) "$Label has a non-FullControl ACE."
        Assert-Condition ([int]$Ace.AceFlags -eq 3) "$Label ACE is not exact OI/CI inheritance."
        Assert-Condition (-not [bool]$Ace.Inherited) "$Label has an inherited ACE."
    }
    foreach ($Sid in $ExpectedSids) {
        Assert-Condition (@($Evidence.Aces | Where-Object { [string]$_.Sid -ceq $Sid }).Count -eq 1) "$Label trustee is missing or duplicated."
    }
}

function Assert-PreventionRootSecurity {
    param([Parameter(Mandatory)]$Evidence)
    Assert-Condition (($Evidence.Control -band 0x1000) -ne 0) 'The prevention root DACL is not protected.'
    Assert-Condition ($Evidence.Aces.Count -eq 3) 'The prevention root does not have exactly three ACEs.'
    $Masks = @{
        $ExpectedSystemSid = $ExpectedFullControlMask
        $ExpectedAdministratorsSid = $ExpectedFullControlMask
        $ExpectedCustodianSid = $ExpectedCustodianRootMask
    }
    foreach ($Ace in @($Evidence.Aces)) {
        Assert-Condition ($Masks.ContainsKey([string]$Ace.Sid)) 'The prevention root has an unexpected trustee.'
        Assert-Condition ([string]$Ace.AceType -ceq 'AccessAllowed') 'The prevention root has a non-Allow ACE.'
        Assert-Condition ([UInt32]$Ace.Mask -eq [UInt32]$Masks[[string]$Ace.Sid]) 'A prevention root ACE has the wrong mask.'
        Assert-Condition ([int]$Ace.AceFlags -eq 0) 'A prevention root ACE is inheritable or inherited.'
        Assert-Condition (-not [bool]$Ace.Inherited) 'The prevention root has an inherited ACE.'
    }
    foreach ($Sid in @($ExpectedSystemSid, $ExpectedAdministratorsSid, $ExpectedCustodianSid)) {
        Assert-Condition (@($Evidence.Aces | Where-Object { [string]$_.Sid -ceq $Sid }).Count -eq 1) 'A prevention root trustee is missing or duplicated.'
    }
}

function Assert-SecurityEqual {
    param(
        [Parameter(Mandatory)]$First,
        [Parameter(Mandatory)]$Second,
        [Parameter(Mandatory)][string]$Label
    )
    Assert-Condition ([string]$First.OwnerSid -ceq [string]$Second.OwnerSid) "$Label owner changed."
    Assert-Condition ([string]$First.GroupSid -ceq [string]$Second.GroupSid) "$Label primary group changed."
    Assert-Condition ([int]$First.Control -eq [int]$Second.Control) "$Label control flags changed."
    Assert-Condition ([string]$First.DaclHex -ceq [string]$Second.DaclHex) "$Label raw DACL changed."
    Assert-Condition ([string]$First.ObservableHashSha256 -ceq [string]$Second.ObservableHashSha256) "$Label observable security hash changed."
}

function Assert-CurrentExecutionToken {
    $Token = [Mrie.Phase3BR4R.Native]::InspectCurrentToken()
    Assert-Condition ([string]$Token.UserSid -ceq $ExpectedCustodianSid) 'The controller user SID is not the frozen Custodian SID.'
    Assert-Condition (-not [bool]$Token.Elevated) 'The controller refuses an elevated token.'
    Assert-Condition ([int]$Token.IntegrityRid -eq 8192) 'The controller requires exact Medium integrity.'
    Assert-Condition ([int]$Token.MandatoryPolicy -eq 1) 'The controller requires exact TOKEN_MANDATORY_POLICY_NO_WRITE_UP (1).'
    Assert-Condition (-not [bool]$Token.AdministratorsEnabled) 'The controller refuses an effective Administrator token.'
    foreach ($Privilege in @($Token.RelevantPrivileges)) {
        Assert-Condition (-not [bool]$Privilege.Enabled) "The controller token has enabled privilege $($Privilege.Name)."
    }
    return $Token
}

function Assert-ExactExecutionHost {
    Assert-Condition ([string]$PSVersionTable.PSEdition -ceq 'Desktop') 'Run requires Windows PowerShell Desktop edition.'
    Assert-Condition ([int]$PSVersionTable.PSVersion.Major -eq 5 -and [int]$PSVersionTable.PSVersion.Minor -eq 1) 'Run requires exact Windows PowerShell 5.1.'
    Assert-Condition ([Environment]::Is64BitProcess -and [IntPtr]::Size -eq 8) 'Run requires an exact 64-bit process.'
    $CurrentHostPath = [IO.Path]::GetFullPath([Diagnostics.Process]::GetCurrentProcess().MainModule.FileName)
    Assert-Condition ($CurrentHostPath -ieq $ExpectedWindowsPowerShellPath) 'Run requires the exact System32 Windows PowerShell executable.'
    [ordered]@{
        ps_edition = [string]$PSVersionTable.PSEdition
        ps_version = [string]$PSVersionTable.PSVersion
        is_64_bit_process = [bool][Environment]::Is64BitProcess
        intptr_size = [int][IntPtr]::Size
        executable_path = $CurrentHostPath
    }
}

function Initialize-TrustedPowerShellRuntime {
    Assert-Condition ([IO.Directory]::Exists($TrustedWindowsPowerShellHome)) 'The exact trusted Windows PowerShell home is absent.'
    Assert-Condition ([IO.Directory]::Exists($TrustedModuleRoot)) 'The exact trusted System32 module root is absent.'
    $env:SystemRoot = 'C:\Windows'
    $env:WINDIR = 'C:\Windows'
    $env:SystemDrive = 'C:'
    $env:COMSPEC = 'C:\Windows\System32\cmd.exe'
    $env:PATH = 'C:\Windows\System32;C:\Windows;C:\Windows\System32\WindowsPowerShell\v1.0'
    $env:PATHEXT = '.COM;.EXE;.BAT;.CMD'
    $env:PSModulePath = $TrustedModuleRoot
    $script:PSModuleAutoloadingPreference = 'None'

    $RequiredModules = [ordered]@{
        Storage = $TrustedStorageManifest
        CimCmdlets = $TrustedCimManifest
        PnpDevice = $TrustedPnpManifest
    }
    foreach ($ModuleName in $RequiredModules.Keys) {
        $ManifestPath = [string]$RequiredModules[$ModuleName]
        Assert-Condition ([IO.File]::Exists($ManifestPath)) "The exact trusted $ModuleName manifest is absent."
        Microsoft.PowerShell.Core\Import-Module -Name $ManifestPath -Force -ErrorAction Stop
    }

    $RequiredCommands = [ordered]@{
        'Storage\Get-Disk' = $TrustedStorageManifest
        'Storage\Get-PhysicalDisk' = $TrustedStorageManifest
        'Storage\Get-Partition' = $TrustedStorageManifest
        'Storage\Get-Volume' = $TrustedStorageManifest
        'CimCmdlets\Get-CimInstance' = $TrustedCimManifest
        'PnpDevice\Get-PnpDevice' = $TrustedPnpManifest
    }
    $CommandEvidence = [Collections.Generic.List[object]]::new()
    foreach ($QualifiedName in $RequiredCommands.Keys) {
        $Commands = @(Microsoft.PowerShell.Core\Get-Command -Name $QualifiedName -ErrorAction Stop)
        Assert-Condition ($Commands.Count -eq 1) "The trusted command $QualifiedName resolved ambiguously."
        $Command = $Commands[0]
        Assert-Condition ($null -ne $Command.Module) "The trusted command $QualifiedName has no module provenance."
        $ObservedModulePath = [IO.Path]::GetFullPath([string]$Command.Module.Path)
        Assert-Condition ($ObservedModulePath -ieq [string]$RequiredCommands[$QualifiedName]) "The trusted command $QualifiedName resolved outside its frozen System32 manifest."
        $CommandEvidence.Add([ordered]@{
            qualified_name = [string]$QualifiedName
            command_type = [string]$Command.CommandType
            module_name = [string]$Command.ModuleName
            module_path = $ObservedModulePath
        })
    }

    $GetPsDriveCommands = @(Microsoft.PowerShell.Core\Get-Command -Name 'Microsoft.PowerShell.Management\Get-PSDrive' -CommandType Cmdlet -ErrorAction Stop)
    Assert-Condition ($GetPsDriveCommands.Count -eq 1) 'The trusted Get-PSDrive command resolved ambiguously.'
    $GetPsDriveAssembly = [IO.Path]::GetFullPath([string]$GetPsDriveCommands[0].ImplementingType.Assembly.Location)
    $ExpectedManagementAssembly = $TrustedWindowsPowerShellHome + '\Microsoft.PowerShell.Commands.Management.dll'
    Assert-Condition ($GetPsDriveAssembly -ieq $ExpectedManagementAssembly) 'Get-PSDrive resolved outside the frozen Windows PowerShell management assembly.'
    $CommandEvidence.Add([ordered]@{
        qualified_name = 'Microsoft.PowerShell.Management\Get-PSDrive'
        command_type = [string]$GetPsDriveCommands[0].CommandType
        module_name = [string]$GetPsDriveCommands[0].ModuleName
        module_path = $GetPsDriveAssembly
    })

    [ordered]@{
        ps_module_path = [string]$env:PSModulePath
        system_root = [string]$env:SystemRoot
        path = [string]$env:PATH
        module_autoloading_preference = [string]$script:PSModuleAutoloadingPreference
        commands = @($CommandEvidence)
    }
}

function Get-DiskSummary {
    param([Parameter(Mandatory)]$Disk)
    [ordered]@{
        number = [int]$Disk.Number
        friendly_name = [string]$Disk.FriendlyName
        serial_number = [string]$Disk.SerialNumber
        unique_id = [string]$Disk.UniqueId
        path = [string]$Disk.Path
        location = [string]$Disk.Location
        bus_type = [string]$Disk.BusType
        partition_style = [string]$Disk.PartitionStyle
        partition_count = [int]$Disk.NumberOfPartitions
        is_boot = [bool]$Disk.IsBoot
        is_system = [bool]$Disk.IsSystem
        is_offline = [bool]$Disk.IsOffline
        is_read_only = [bool]$Disk.IsReadOnly
        health_status = [string]$Disk.HealthStatus
        operational_status = @($Disk.OperationalStatus | ForEach-Object { [string]$_ })
        size_bytes = [UInt64]$Disk.Size
        logical_sector_size = [UInt32]$Disk.LogicalSectorSize
        physical_sector_size = [UInt32]$Disk.PhysicalSectorSize
        guid = [string]$Disk.Guid
        largest_free_extent = [UInt64]$Disk.LargestFreeExtent
    }
}

function Resolve-ExactTarget {
    $Matches = @(Storage\Get-Disk -UniqueId $ExpectedUniqueId -ErrorAction Stop)
    Assert-Condition ($Matches.Count -eq 1) 'The frozen Samsung unique ID did not resolve to exactly one disk.'
    $Target = $Matches[0]
    Assert-Condition ([string]$Target.FriendlyName -ceq $ExpectedFriendlyName) 'The Samsung friendly name drifted.'
    Assert-Condition ([string]$Target.SerialNumber -ceq $ExpectedSerial) 'The Samsung serial number drifted.'
    Assert-Condition ([string]$Target.UniqueId -ceq $ExpectedUniqueId) 'The Samsung unique ID drifted.'
    Assert-Condition ([UInt64]$Target.Size -eq $ExpectedSize) 'The Samsung size drifted.'
    Assert-Condition ([string]$Target.Path -ceq $ExpectedPath) 'The Samsung native path drifted.'
    Assert-Condition ([string]$Target.Location -ceq $ExpectedLocation) 'The Samsung location drifted.'
    Assert-Condition ([string]$Target.BusType -ceq 'NVMe') 'The Samsung bus type drifted.'
    Assert-Condition ([UInt32]$Target.LogicalSectorSize -eq $ExpectedLogicalSectorSize) 'The Samsung logical sector size drifted.'
    Assert-Condition ([UInt32]$Target.PhysicalSectorSize -eq $ExpectedPhysicalSectorSize) 'The Samsung physical sector size drifted.'
    Assert-Condition ([string]$Target.Guid -ieq $ExpectedDiskGuid) 'The Samsung disk GUID drifted.'
    Assert-Condition (-not [bool]$Target.IsBoot -and -not [bool]$Target.IsSystem) 'The target acquired a boot or system role.'
    Assert-Condition (-not [bool]$Target.IsOffline -and -not [bool]$Target.IsReadOnly) 'The target is offline or read-only.'
    Assert-Condition (-not [bool]$Target.IsClustered -and -not [bool]$Target.IsHighlyAvailable) 'The target is clustered or highly available.'
    Assert-Condition ([string]$Target.HealthStatus -ceq 'Healthy') 'The Samsung disk is not healthy.'
    Assert-Condition (@($Target.OperationalStatus | Where-Object { [string]$_ -ceq 'Online' }).Count -eq 1) 'The Samsung disk is not online.'

    $EscapedPnpId = $ExpectedPnpId.Replace('\', '\\').Replace("'", "''")
    $Win32Matches = @(CimCmdlets\Get-CimInstance -ClassName Win32_DiskDrive -Filter "PNPDeviceID = '$EscapedPnpId'" -Property Index,Model,FirmwareRevision,SerialNumber,PNPDeviceID,MediaType -ErrorAction Stop)
    Assert-Condition ($Win32Matches.Count -eq 1) 'The exact Win32 Samsung identity did not reconcile.'
    Assert-Condition ([UInt32]$Win32Matches[0].Index -eq [UInt32]$Target.Number) 'The Win32 disk number alias drifted.'
    Assert-Condition ([string]$Win32Matches[0].Model -ceq $ExpectedFriendlyName) 'The Win32 Samsung model drifted.'
    Assert-Condition ([string]$Win32Matches[0].FirmwareRevision -ceq $ExpectedFirmware) 'The Samsung firmware drifted.'
    Assert-Condition ([string]$Win32Matches[0].SerialNumber -ceq $ExpectedSerial) 'The Win32 Samsung serial drifted.'
    Assert-Condition ([string]$Win32Matches[0].PNPDeviceID -ceq $ExpectedPnpId) 'The Samsung PnP identity drifted.'
    Assert-Condition ([string]$Win32Matches[0].MediaType -ceq 'Fixed hard disk media') 'The Samsung is not fixed media.'

    $PhysicalMatches = @(Storage\Get-PhysicalDisk -UniqueId $ExpectedUniqueId -ErrorAction Stop)
    Assert-Condition ($PhysicalMatches.Count -eq 1) 'The exact PhysicalDisk Samsung identity did not reconcile.'
    $Physical = $PhysicalMatches[0]
    Assert-Condition ([string]$Physical.FriendlyName -ceq $ExpectedFriendlyName) 'The PhysicalDisk friendly name drifted.'
    Assert-Condition ([string]$Physical.SerialNumber -ceq $ExpectedSerial) 'The PhysicalDisk serial drifted.'
    Assert-Condition ([UInt64]$Physical.Size -eq $ExpectedSize) 'The PhysicalDisk size drifted.'
    Assert-Condition ([string]$Physical.BusType -ceq 'NVMe' -and [string]$Physical.MediaType -ceq 'SSD') 'The PhysicalDisk media identity drifted.'
    Assert-Condition ([string]$Physical.HealthStatus -ceq 'Healthy') 'The PhysicalDisk is not healthy.'
    Assert-Condition (@($Physical.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -eq 1) 'The PhysicalDisk operational state is not OK.'
    Assert-Condition (-not [bool]$Physical.IsPartial) 'The PhysicalDisk is partial.'

    $PnpMatches = @(PnpDevice\Get-PnpDevice -InstanceId $ExpectedPnpId -PresentOnly -ErrorAction Stop)
    Assert-Condition ($PnpMatches.Count -eq 1) 'The exact PnP Samsung identity did not reconcile.'
    Assert-Condition ([string]$PnpMatches[0].FriendlyName -ceq $ExpectedFriendlyName -and [string]$PnpMatches[0].Status -ceq 'OK') 'The PnP Samsung state drifted.'

    [pscustomobject]@{ Disk = $Target; PhysicalDisk = $Physical }
}

function Test-PartitionHasNoDriveLetter {
    param([Parameter(Mandatory)]$Partition)
    if ($null -eq $Partition.DriveLetter) { return $true }
    $Value = [string]$Partition.DriveLetter
    return [string]::IsNullOrEmpty($Value) -or ($Value.Length -eq 1 -and [int][char]$Value[0] -eq 0)
}

function Resolve-ExactProvisionedBinding {
    $Resolved = Resolve-ExactTarget
    $Target = $Resolved.Disk
    Assert-Condition ([string]$Target.PartitionStyle -ceq 'GPT') 'The Samsung is not GPT.'
    Assert-Condition ([int]$Target.NumberOfPartitions -eq 2) 'The Samsung does not report exactly two partitions.'
    Assert-Condition ([UInt64]$Target.LargestFreeExtent -eq 0) 'The Samsung is not fully allocated.'

    $Partitions = @(Storage\Get-Partition -Disk $Target -ErrorAction Stop | Sort-Object PartitionNumber)
    Assert-Condition ($Partitions.Count -eq 2) 'The Samsung partition set does not contain exactly two partitions.'
    foreach ($Partition in $Partitions) {
        Assert-Condition ([int]$Partition.DiskNumber -eq [int]$Target.Number) 'A partition did not bind to the exact Samsung disk object.'
    }
    $MsrMatches = @($Partitions | Where-Object {
        [string]$_.Guid -ieq $ExpectedMsrPartitionGuid -and
        [string]$_.GptType -ieq $MsrGuid -and
        [string]$_.Type -ceq 'Reserved' -and
        [UInt64]$_.Offset -eq $ExpectedMsrOffset -and
        [UInt64]$_.Size -eq $ExpectedMsrSize
    })
    Assert-Condition ($MsrMatches.Count -eq 1) 'The exact Microsoft Reserved partition did not reconcile.'
    $Msr = $MsrMatches[0]
    Assert-Condition (Test-PartitionHasNoDriveLetter $Msr) 'The Microsoft Reserved partition acquired a drive letter.'
    Assert-Condition (@($Msr.AccessPaths | Where-Object { -not [string]::IsNullOrWhiteSpace([string]$_) }).Count -eq 0) 'The Microsoft Reserved partition acquired a mount path.'
    Assert-Condition (@(Storage\Get-Volume -Partition $Msr -ErrorAction Stop).Count -eq 0) 'The Microsoft Reserved partition unexpectedly resolves to a volume.'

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

    $Volumes = @(Storage\Get-Volume -Partition $Data -ErrorAction Stop)
    Assert-Condition ($Volumes.Count -eq 1) 'The exact Samsung partition did not resolve to exactly one volume.'
    $Volume = $Volumes[0]
    Assert-Condition ([string]$Volume.UniqueId -ieq $ExpectedVolumeUniqueId) 'The Samsung volume unique ID drifted.'
    Assert-Condition ([string]$Volume.Path -ieq $ExpectedVolumeUniqueId) 'The Samsung volume path drifted.'
    Assert-Condition ([string]$Volume.ObjectId -ceq $ExpectedVolumeObjectId) 'The Samsung volume object ID drifted.'
    Assert-Condition ([string]$Volume.FileSystemLabel -ceq $VolumeLabel) 'The Samsung volume label drifted.'
    Assert-Condition ([string]$Volume.FileSystemType -ceq 'NTFS') 'The Samsung volume is not NTFS.'
    Assert-Condition ([UInt32]$Volume.AllocationUnitSize -eq 4096) 'The Samsung allocation unit size drifted.'
    Assert-Condition ([UInt64]$Volume.Size -eq $ExpectedVolumeSize) 'The Samsung volume size drifted.'
    Assert-Condition ([string]$Volume.DriveType -ceq 'Fixed') 'The Samsung volume is not fixed media.'
    Assert-Condition ([string]$Volume.HealthStatus -ceq 'Healthy') 'The Samsung volume is not healthy.'
    Assert-Condition (@($Volume.OperationalStatus | Where-Object { [string]$_ -ceq 'OK' }).Count -eq 1) 'The Samsung volume operational state is not OK.'

    $AliasVolumes = @(Storage\Get-Volume -DriveLetter $DriveLetter -ErrorAction Stop)
    Assert-Condition ($AliasVolumes.Count -eq 1) 'M: does not resolve to exactly one volume.'
    Assert-Condition ([string]$AliasVolumes[0].UniqueId -ieq $ExpectedVolumeUniqueId) 'M: resolves to a different volume.'
    Assert-Condition ([string]$AliasVolumes[0].ObjectId -ceq $ExpectedVolumeObjectId) 'M: resolves to a different volume object.'

    $LabelVolumes = @(Storage\Get-Volume -FileSystemLabel $VolumeLabel -ErrorAction Stop)
    Assert-Condition ($LabelVolumes.Count -eq 1) 'MRIE_SECURE does not identify exactly one volume.'
    Assert-Condition ([string]$LabelVolumes[0].UniqueId -ieq $ExpectedVolumeUniqueId) 'MRIE_SECURE labels a different volume.'

    $LogicalM = @(CimCmdlets\Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID = 'M:'" -Property DeviceID,FileSystem,VolumeName -ErrorAction Stop)
    Assert-Condition ($LogicalM.Count -eq 1) 'Win32 does not expose exactly one M: logical disk.'
    Assert-Condition ([string]$LogicalM[0].FileSystem -ceq 'NTFS' -and [string]$LogicalM[0].VolumeName -ceq $VolumeLabel) 'Win32 reports unexpected M: volume metadata.'

    $PsDriveMatches = @(Microsoft.PowerShell.Management\Get-PSDrive -Name $DriveLetter -PSProvider FileSystem -ErrorAction Stop)
    Assert-Condition ($PsDriveMatches.Count -eq 1) 'PowerShell does not expose exactly one FileSystem M: drive.'
    Assert-Condition ([string]$PsDriveMatches[0].Root -ceq 'M:\') 'PowerShell M: is redirected.'
    Assert-Condition ([string]::IsNullOrWhiteSpace([string]$PsDriveMatches[0].DisplayRoot)) 'PowerShell M: has a redirected display root.'
    $ProviderResolvedM = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath('M:\')
    Assert-Condition ([string]$ProviderResolvedM -ceq 'M:\') 'PowerShell provider resolution redirects M:.'

    $Again = @(Storage\Get-Disk -UniqueId $ExpectedUniqueId -ErrorAction Stop)
    Assert-Condition ($Again.Count -eq 1) 'The exact Samsung vanished during binding.'
    Assert-Condition ([int]$Again[0].Number -eq [int]$Target.Number -and [string]$Again[0].Guid -ieq $ExpectedDiskGuid) 'The exact Samsung binding drifted.'

    [pscustomobject]@{
        Disk = $Target
        PhysicalDisk = $Resolved.PhysicalDisk
        Partitions = $Partitions
        Msr = $Msr
        DataPartition = $Data
        Volume = $Volume
    }
}

function Assert-BindingsEqual {
    param(
        [Parameter(Mandatory)]$First,
        [Parameter(Mandatory)]$Second
    )
    Assert-Condition ([int]$First.Disk.Number -eq [int]$Second.Disk.Number) 'The disk-number alias drifted across the final barrier.'
    Assert-Condition ([string]$First.Disk.Guid -ieq [string]$Second.Disk.Guid) 'The disk GUID drifted across the final barrier.'
    Assert-Condition ([string]$First.Volume.UniqueId -ieq [string]$Second.Volume.UniqueId) 'The volume unique ID drifted across the final barrier.'
    Assert-Condition ([string]$First.Volume.ObjectId -ceq [string]$Second.Volume.ObjectId) 'The volume object ID drifted across the final barrier.'
    Assert-Condition ([string]$First.DataPartition.Guid -ieq [string]$Second.DataPartition.Guid) 'The data-partition GUID drifted across the final barrier.'
}

function Get-ImmediateRootEntries {
    param([Parameter(Mandatory)]$RootHandle)
    $Entries = [Collections.Generic.List[object]]::new()
    foreach ($Evidence in @([Mrie.Phase3BR4R.Native]::EnumerateDirectory($RootHandle))) {
        $Entries.Add([ordered]@{
            name = [string]$Evidence.Name
            file_id = [string]$Evidence.FileIdHex
            is_directory = [bool]$Evidence.IsDirectory
            attributes = ('0x{0:X8}' -f [UInt32]$Evidence.Attributes)
            length = $(if ([bool]$Evidence.IsDirectory) { $null } else { [Int64]$Evidence.Length })
            reparse_tag = ('0x{0:X8}' -f [UInt32]$Evidence.ReparseTag)
        })
    }
    return @($Entries | Sort-Object -Property name)
}

function Assert-RootEntrySet {
    param(
        [Parameter(Mandatory)][object[]]$Entries,
        [Parameter(Mandatory)][ValidateSet('Before', 'After')][string]$Phase,
        [Parameter(Mandatory)][string]$ExpectedCandidateFileId,
        [string]$ExpectedTargetFileId = ''
    )
    $Names = @($Entries | ForEach-Object { [string]$_.name } | Sort-Object)
    $ExpectedNames = if ($Phase -ceq 'Before') {
        @($TargetName, $CandidateName, $SystemMetadataName) | Sort-Object
    }
    else {
        @($CandidateName, $SystemMetadataName) | Sort-Object
    }
    Assert-ExactStringSequence -Actual $Names -Expected $ExpectedNames -Message "The $Phase root entry set is not exact."
    $Candidate = @($Entries | Where-Object { [string]$_.name -ceq $CandidateName })
    Assert-Condition ($Candidate.Count -eq 1 -and [bool]$Candidate[0].is_directory) 'The protected candidate root is absent or not a directory.'
    Assert-Condition ([string]$Candidate[0].file_id -ceq $ExpectedCandidateFileId) 'The protected candidate root namespace identity drifted.'
    Assert-Condition ([string]$Candidate[0].reparse_tag -ceq '0x00000000') 'The protected candidate root is a reparse point.'
    $SystemMetadata = @($Entries | Where-Object { [string]$_.name -ceq $SystemMetadataName })
    Assert-Condition ($SystemMetadata.Count -eq 1 -and [bool]$SystemMetadata[0].is_directory) 'System Volume Information is absent or not a directory.'
    Assert-Condition ([string]$SystemMetadata[0].reparse_tag -ceq '0x00000000') 'System Volume Information is a reparse point.'
    if ($Phase -ceq 'Before') {
        Assert-Condition (-not [string]::IsNullOrWhiteSpace($ExpectedTargetFileId)) 'The expected target file ID is absent.'
        $Target = @($Entries | Where-Object { [string]$_.name -ceq $TargetName })
        Assert-Condition ($Target.Count -eq 1 -and -not [bool]$Target[0].is_directory) 'The exact residue target is absent or not a file.'
        Assert-Condition ([string]$Target[0].file_id -ceq $ExpectedTargetFileId) 'The exact residue target namespace identity drifted.'
        Assert-Condition ([Int64]$Target[0].length -eq $ExpectedTargetLength) 'The root entry target length drifted.'
        Assert-Condition ([string]$Target[0].attributes -ceq '0x00000026') 'The root entry target attributes drifted.'
        Assert-Condition ([string]$Target[0].reparse_tag -ceq '0x00000000') 'The root entry target is a reparse point.'
    }
}

function Resolve-ServiceAccountSid {
    param(
        [Parameter(Mandatory)][string]$StartName,
        [Parameter(Mandatory)][string]$CurrentAccountName
    )
    switch ($StartName.ToUpperInvariant()) {
        'LOCALSYSTEM' { return $ExpectedSystemSid }
        'NT AUTHORITY\SYSTEM' { return $ExpectedSystemSid }
        'LOCALSERVICE' { return 'S-1-5-19' }
        'NT AUTHORITY\LOCAL SERVICE' { return 'S-1-5-19' }
        'NETWORKSERVICE' { return 'S-1-5-20' }
        'NT AUTHORITY\NETWORK SERVICE' { return 'S-1-5-20' }
    }
    if ($StartName -ieq $CurrentAccountName) {
        return $ExpectedCustodianSid
    }
    $CurrentParts = @($CurrentAccountName.Split('\', 2))
    if (
        $CurrentParts.Count -eq 2 -and
        [string]$CurrentParts[0] -ieq [Environment]::MachineName -and
        $StartName -ieq ('.\' + [string]$CurrentParts[1])
    ) {
        return $ExpectedCustodianSid
    }
    throw [InvalidOperationException]::new('The service account is not an exact governed well-known or current identity.')
}

function Convert-TokenEvidence {
    param([Parameter(Mandatory)]$Token)
    [ordered]@{
        process_id = [int]$Token.ProcessId
        process_creation_time = [Int64]$Token.ProcessCreationTime
        image_basename = [string]$Token.ImageBasename
        image_path_sha256 = [string]$Token.ImagePathSha256
        user_sid = [string]$Token.UserSid
        elevated = [bool]$Token.Elevated
        elevation_type = [string]$Token.ElevationType
        integrity_sid = [string]$Token.IntegritySid
        integrity_rid = [int]$Token.IntegrityRid
        mandatory_policy = [int]$Token.MandatoryPolicy
        administrators_present = [bool]$Token.AdministratorsPresent
        administrators_enabled = [bool]$Token.AdministratorsEnabled
        administrators_deny_only = [bool]$Token.AdministratorsDenyOnly
        authentication_id = [string]$Token.LogonLuid
        relevant_privileges = @($Token.RelevantPrivileges | Sort-Object Name | ForEach-Object {
            [ordered]@{
                name = [string]$_.Name
                present = [bool]$_.Present
                enabled = [bool]$_.Enabled
                enabled_by_default = [bool]$_.EnabledByDefault
                removed = [bool]$_.Removed
            }
        })
    }
}

function Convert-ProcessHandleSnapshotEvidence {
    param([Parameter(Mandatory)]$Snapshot)
    [ordered]@{
        process_id = [int]$Snapshot.ProcessId
        process_creation_time = [Int64]$Snapshot.ProcessCreationTime
        file_object_type_index = [UInt32]$Snapshot.FileObjectTypeIndex
        snapshot_handle_count = [UInt64]$Snapshot.SnapshotHandleCount
        mutation_access_mask = ('0x{0:X8}' -f [UInt32]$Snapshot.MutationAccessMask)
        mutation_access_candidate_count = [UInt64]$Snapshot.MutationAccessCandidateCount
        duplicated_candidate_count = [UInt64]$Snapshot.DuplicatedCandidateCount
        non_disk_candidate_count = [UInt64]$Snapshot.NonDiskCandidateCount
        matching_handle_count = @($Snapshot.MatchingHandles).Count
        matching_handles = @($Snapshot.MatchingHandles | Sort-Object ProtectedObject, HandleValueHex | ForEach-Object {
            [ordered]@{
                handle_value = [string]$_.HandleValueHex
                object_type_index = [UInt32]$_.ObjectTypeIndex
                granted_access = ('0x{0:X8}' -f [UInt32]$_.GrantedAccess)
                mutation_access = ('0x{0:X8}' -f [UInt32]$_.MutationAccess)
                protected_object = [string]$_.ProtectedObject
                volume_serial_number = ('0x{0:X16}' -f [UInt64]$_.VolumeSerialNumber)
                file_id = [string]$_.FileIdHex
            }
        })
        inspection_failure_count = @($Snapshot.Failures).Count
        inspection_failures = @($Snapshot.Failures | Sort-Object HandleValueHex, Stage | ForEach-Object {
            [ordered]@{
                handle_value = [string]$_.HandleValueHex
                object_type_index = [UInt32]$_.ObjectTypeIndex
                granted_access = ('0x{0:X8}' -f [UInt32]$_.GrantedAccess)
                mutation_access = ('0x{0:X8}' -f [UInt32]$_.MutationAccess)
                stage = [string]$_.Stage
                native_error_code = [int]$_.NativeErrorCode
            }
        })
        unrelated_handle_names_or_paths_emitted = $false
    }
}

function Test-SafeSourceToken {
    param([Parameter(Mandatory)]$Token)
    if ([string]$Token.UserSid -cne $ExpectedCustodianSid) { return $false }
    if ([bool]$Token.Elevated -or [bool]$Token.AdministratorsEnabled) { return $false }
    if ([int]$Token.IntegrityRid -ne 8192) { return $false }
    if ([int]$Token.MandatoryPolicy -ne 1) { return $false }
    if (@($Token.RelevantPrivileges | Where-Object { [bool]$_.Enabled }).Count -ne 0) { return $false }
    return $true
}

function Get-SourceSnapshot {
    param(
        [Parameter(Mandatory)][bool]$RestrictiveBarriersHeld,
        [Parameter(Mandatory)][object[]]$ProtectedFileIdentities,
        [Parameter(Mandatory)][string[]]$ProtectedIdentityLabels,
        [Parameter(Mandatory)][UInt32]$FileObjectTypeIndex
    )
    Assert-Condition ($FileObjectTypeIndex -gt 0) 'The fixture-proved File object-type index is absent.'
    Assert-Condition ($ProtectedFileIdentities.Count -eq 4) 'The protected file-identity set is incomplete.'
    Assert-ExactStringSequence `
        -Actual @($ProtectedIdentityLabels) `
        -Expected @('volume_root', 'candidate_root', 'target', 'marker') `
        -Message 'The protected handle-identity labels drifted.'

    $Issues = [Collections.Generic.List[string]]::new()
    $Processes = [Collections.Generic.List[object]]::new()
    $Services = [Collections.Generic.List[object]]::new()
    $NativeTokensByPid = @{}
    $HandleSnapshotsByPid = @{}
    [int]$MutationCapableHandleCount = 0
    [int]$UnknownHandleCount = 0
    $CurrentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $CurrentAccountName = [string]$CurrentIdentity.Name
    }
    finally {
        $CurrentIdentity.Dispose()
    }
    Assert-Condition (-not [string]::IsNullOrWhiteSpace($CurrentAccountName)) 'The exact current account name is unavailable.'

    foreach ($FrozenName in $FrozenProcessBasenames) {
        $EscapedName = $FrozenName.Replace("'", "''")
        $Rows = @(CimCmdlets\Get-CimInstance -ClassName Win32_Process -Filter "Name = '$EscapedName'" -Property Name,ProcessId -ErrorAction Stop)
        foreach ($Row in $Rows) {
            if ([string]$Row.Name -ine $FrozenName) {
                $Issues.Add('PROCESS_SELECTOR_DRIFT')
                continue
            }
            $PidValue = [int]$Row.ProcessId
            if ($NativeTokensByPid.ContainsKey($PidValue)) { continue }
            $Token = $null
            try {
                $Token = [Mrie.Phase3BR4R.Native]::InspectProcessToken($PidValue)
                $NativeTokensByPid[$PidValue] = $Token
                if ([string]$Token.ImageBasename -ine $FrozenName) {
                    $Issues.Add("PROCESS_IMAGE_BASENAME_MISMATCH:$PidValue")
                }
                if (-not (Test-SafeSourceToken $Token)) {
                    $Issues.Add("PROCESS_TOKEN_NOT_GOVERNED:$PidValue")
                }
            }
            catch {
                $Issues.Add("PROCESS_TOKEN_UNINSPECTABLE:$PidValue")
                $UnknownHandleCount++
                continue
            }

            $TokenRecord = Convert-TokenEvidence $Token
            try {
                $HandleSnapshot = [Mrie.Phase3BR4R.Native]::InspectProcessMutationHandles(
                    $PidValue,
                    [Int64]$Token.ProcessCreationTime,
                    $FileObjectTypeIndex,
                    ([Mrie.Phase3BR4R.FileEvidence[]]$ProtectedFileIdentities),
                    $ProtectedIdentityLabels
                )
                $HandleSnapshotsByPid[$PidValue] = $HandleSnapshot
                $HandleRecord = Convert-ProcessHandleSnapshotEvidence $HandleSnapshot
                $TokenRecord['handle_snapshot'] = $HandleRecord
                $MatchingCount = @($HandleSnapshot.MatchingHandles).Count
                $FailureCount = @($HandleSnapshot.Failures).Count
                $MutationCapableHandleCount += $MatchingCount
                $UnknownHandleCount += $FailureCount
                if ($MatchingCount -ne 0) {
                    $Issues.Add("MUTATION_CAPABLE_PROTECTED_HANDLE:$PidValue")
                }
                if ($FailureCount -ne 0) {
                    $Issues.Add("PROCESS_HANDLE_SNAPSHOT_INCOMPLETE:$PidValue")
                }
            }
            catch {
                $TokenRecord['handle_snapshot'] = $null
                $Issues.Add("PROCESS_HANDLE_SNAPSHOT_UNAVAILABLE:$PidValue")
                $UnknownHandleCount++
            }
            $Processes.Add($TokenRecord)
        }
    }

    foreach ($ServiceName in $FrozenServiceNames) {
        $EscapedServiceName = $ServiceName.Replace("'", "''")
        $Rows = @(CimCmdlets\Get-CimInstance -ClassName Win32_Service -Filter "Name = '$EscapedServiceName'" -Property Name,State,ProcessId,StartName,StartMode -ErrorAction Stop)
        Assert-Condition ($Rows.Count -le 1) "Service $ServiceName resolved ambiguously."
        if ($Rows.Count -eq 0) {
            $Services.Add([ordered]@{
                name = $ServiceName
                present = $false
                state = $null
                active = $false
                process_id = 0
                start_mode = $null
                account_sid = $null
                process_token = $null
                process_handle_snapshot = $null
            })
            continue
        }
        $Service = $Rows[0]
        if ([string]$Service.Name -ine $ServiceName) {
            $Issues.Add("SERVICE_SELECTOR_DRIFT:$ServiceName")
        }
        $AccountSid = $null
        try {
            $AccountSid = Resolve-ServiceAccountSid `
                -StartName ([string]$Service.StartName) `
                -CurrentAccountName $CurrentAccountName
        }
        catch {
            $Issues.Add("SERVICE_ACCOUNT_UNRESOLVED:$ServiceName")
        }
        if (
            $null -ne $AccountSid -and
            [string]$AccountSid -cne $ExpectedCustodianSid -and
            [string]$Service.StartMode -cne 'Disabled'
        ) {
            $Issues.Add("ENABLED_SERVICE_ACCOUNT_NOT_GOVERNED_BY_PREVENTION:$ServiceName")
        }
        $ServiceTokenRecord = $null
        $ServiceHandleRecord = $null
        $ServiceActive = [string]$Service.State -cne 'Stopped'
        if ($ServiceActive) {
            $ServicePid = [int]$Service.ProcessId
            if ($ServicePid -le 0) {
                $Issues.Add("ACTIVE_SERVICE_PID_INVALID:$ServiceName")
                $UnknownHandleCount++
            }
            else {
                $ServiceToken = $null
                try {
                    $ServiceToken = [Mrie.Phase3BR4R.Native]::InspectProcessToken($ServicePid)
                    $ServiceTokenRecord = Convert-TokenEvidence $ServiceToken
                    if ($null -ne $AccountSid -and [string]$ServiceToken.UserSid -cne [string]$AccountSid) {
                        $Issues.Add("SERVICE_TOKEN_ACCOUNT_MISMATCH:$ServiceName")
                    }
                    if (-not (Test-SafeSourceToken $ServiceToken)) {
                        $Issues.Add("ACTIVE_SERVICE_TOKEN_NOT_GOVERNED:$ServiceName")
                    }
                    if ($NativeTokensByPid.ContainsKey($ServicePid)) {
                        $Known = $NativeTokensByPid[$ServicePid]
                        if ([Int64]$Known.ProcessCreationTime -ne [Int64]$ServiceToken.ProcessCreationTime -or [string]$Known.UserSid -cne [string]$ServiceToken.UserSid) {
                            $Issues.Add("SERVICE_PROCESS_RECONCILIATION_FAILED:$ServiceName")
                        }
                    }
                    else {
                        $NativeTokensByPid[$ServicePid] = $ServiceToken
                    }
                }
                catch {
                    $Issues.Add("SERVICE_TOKEN_UNINSPECTABLE:$ServiceName")
                    $UnknownHandleCount++
                }
                if ($null -ne $ServiceToken) {
                    if ($HandleSnapshotsByPid.ContainsKey($ServicePid)) {
                        $KnownSnapshot = $HandleSnapshotsByPid[$ServicePid]
                        if ([Int64]$KnownSnapshot.ProcessCreationTime -ne [Int64]$ServiceToken.ProcessCreationTime) {
                            $Issues.Add("SERVICE_HANDLE_SNAPSHOT_RECONCILIATION_FAILED:$ServiceName")
                        }
                        $ServiceHandleRecord = Convert-ProcessHandleSnapshotEvidence $KnownSnapshot
                    }
                    else {
                        try {
                            $ServiceHandleSnapshot = [Mrie.Phase3BR4R.Native]::InspectProcessMutationHandles(
                                $ServicePid,
                                [Int64]$ServiceToken.ProcessCreationTime,
                                $FileObjectTypeIndex,
                                ([Mrie.Phase3BR4R.FileEvidence[]]$ProtectedFileIdentities),
                                $ProtectedIdentityLabels
                            )
                            $HandleSnapshotsByPid[$ServicePid] = $ServiceHandleSnapshot
                            $ServiceHandleRecord = Convert-ProcessHandleSnapshotEvidence $ServiceHandleSnapshot
                            $MatchingCount = @($ServiceHandleSnapshot.MatchingHandles).Count
                            $FailureCount = @($ServiceHandleSnapshot.Failures).Count
                            $MutationCapableHandleCount += $MatchingCount
                            $UnknownHandleCount += $FailureCount
                            if ($MatchingCount -ne 0) {
                                $Issues.Add("MUTATION_CAPABLE_PROTECTED_SERVICE_HANDLE:$ServiceName")
                            }
                            if ($FailureCount -ne 0) {
                                $Issues.Add("SERVICE_HANDLE_SNAPSHOT_INCOMPLETE:$ServiceName")
                            }
                        }
                        catch {
                            $Issues.Add("SERVICE_HANDLE_SNAPSHOT_UNAVAILABLE:$ServiceName")
                            $UnknownHandleCount++
                        }
                    }
                }
            }
        }
        elseif ([int]$Service.ProcessId -ne 0) {
            $Issues.Add("STOPPED_SERVICE_PID_NOT_ZERO:$ServiceName")
            $UnknownHandleCount++
        }
        $Services.Add([ordered]@{
            name = [string]$Service.Name
            present = $true
            state = [string]$Service.State
            active = [bool]$ServiceActive
            process_id = [int]$Service.ProcessId
            start_mode = [string]$Service.StartMode
            account_sid = $AccountSid
            process_token = $ServiceTokenRecord
            process_handle_snapshot = $ServiceHandleRecord
        })
    }

    $RmRecords = @()
    try {
        # Restart Manager is given exact file resources only. Directory
        # observation is performed through the retained native handles above;
        # directory registration support is not assumed.
        $RmRecords = @([Mrie.Phase3BR4R.Native]::GetRestartManagerProcesses(@($TargetPath, $MarkerPath)))
    }
    catch {
        $Issues.Add('RESTART_MANAGER_QUERY_UNAVAILABLE')
    }
    $RmOutput = [Collections.Generic.List[object]]::new()
    $CurrentPid = [Diagnostics.Process]::GetCurrentProcess().Id
    foreach ($Rm in @($RmRecords | Sort-Object ProcessId, ProcessCreationTime)) {
        $PidValue = [int]$Rm.ProcessId
        $IsController = $PidValue -eq $CurrentPid
        $KnownSelectedSource = $NativeTokensByPid.ContainsKey($PidValue)
        if (-not $IsController -and -not $KnownSelectedSource) {
            $Issues.Add("SCOPED_HANDLE_PROCESS_OUTSIDE_FROZEN_SELECTORS:$PidValue")
        }
        if ($KnownSelectedSource -and [Int64]$NativeTokensByPid[$PidValue].ProcessCreationTime -ne [Int64]$Rm.ProcessCreationTime) {
            $Issues.Add("SCOPED_HANDLE_PID_REUSE_OR_START_TIME_DRIFT:$PidValue")
        }
        $NativeSnapshotAvailable = $HandleSnapshotsByPid.ContainsKey($PidValue)
        if ($KnownSelectedSource -and -not $NativeSnapshotAvailable) {
            $Issues.Add("SCOPED_HANDLE_NATIVE_RECONCILIATION_UNAVAILABLE:$PidValue")
            $UnknownHandleCount++
        }
        $NativeMutationMatchCount = if ($NativeSnapshotAvailable) {
            @($HandleSnapshotsByPid[$PidValue].MatchingHandles).Count
        }
        else {
            $null
        }
        $RmOutput.Add([ordered]@{
            process_id = $PidValue
            process_creation_time = [Int64]$Rm.ProcessCreationTime
            controller = $IsController
            frozen_source_selector_match = $KnownSelectedSource
            native_handle_snapshot_available = $NativeSnapshotAvailable
            native_mutation_capable_match_count = $NativeMutationMatchCount
        })
    }

    if (-not $RestrictiveBarriersHeld) {
        $Issues.Add('KERNEL_SHARE_BARRIERS_NOT_HELD')
    }
    $ObservedSourceCount = $Processes.Count + @($Services | Where-Object { [bool]$_.active }).Count
    if ($ObservedSourceCount -eq 0) {
        $Issues.Add('SOURCE_NOT_OBSERVED_FILENAME_ALONE_IS_NOT_ATTRIBUTION')
    }
    $SortedProcesses = @($Processes | Sort-Object process_id, process_creation_time)
    $SortedServices = @($Services | Sort-Object name)
    $SortedIssues = @($Issues | Sort-Object -Unique)
    $ProcessReconciliation = @($SortedProcesses | ForEach-Object {
        $HandleRecord = $_.handle_snapshot
        [ordered]@{
            process_id = [int]$_.process_id
            process_creation_time = [Int64]$_.process_creation_time
            image_basename = [string]$_.image_basename
            image_path_sha256 = [string]$_.image_path_sha256
            user_sid = [string]$_.user_sid
            elevated = [bool]$_.elevated
            elevation_type = [string]$_.elevation_type
            integrity_sid = [string]$_.integrity_sid
            integrity_rid = [int]$_.integrity_rid
            mandatory_policy = [int]$_.mandatory_policy
            administrators_present = [bool]$_.administrators_present
            administrators_enabled = [bool]$_.administrators_enabled
            administrators_deny_only = [bool]$_.administrators_deny_only
            authentication_id = [string]$_.authentication_id
            relevant_privileges = @($_.relevant_privileges)
            exact_mutation_handle_matches = $(if ($null -eq $HandleRecord) { $null } else { @($HandleRecord.matching_handles) })
            handle_inspection_failures = $(if ($null -eq $HandleRecord) { $null } else { @($HandleRecord.inspection_failures) })
        }
    })
    $ServiceReconciliation = @($SortedServices | ForEach-Object {
        $HandleRecord = $_.process_handle_snapshot
        [ordered]@{
            name = [string]$_.name
            present = [bool]$_.present
            state = [string]$_.state
            active = [bool]$_.active
            process_id = [int]$_.process_id
            start_mode = [string]$_.start_mode
            account_sid = $_.account_sid
            process_token = $_.process_token
            exact_mutation_handle_matches = $(if ($null -eq $HandleRecord) { $null } else { @($HandleRecord.matching_handles) })
            handle_inspection_failures = $(if ($null -eq $HandleRecord) { $null } else { @($HandleRecord.inspection_failures) })
        }
    })
    $FingerprintObject = [ordered]@{
        processes = $ProcessReconciliation
        services = $ServiceReconciliation
        restart_manager = @($RmOutput)
        issues = $SortedIssues
        mutation_capable_source_handle_count = [int]$MutationCapableHandleCount
        unknown_or_uninspectable_source_handle_count = [int]$UnknownHandleCount
    }
    $FingerprintBytes = [Text.Encoding]::UTF8.GetBytes(($FingerprintObject | ConvertTo-Json -Depth 12 -Compress))
    [ordered]@{
        classification = $(if ($SortedIssues.Count -eq 0) { 'INFERRED' } else { 'DATA_INSUFFICIENT' })
        process_selector = @($FrozenProcessBasenames)
        service_selector = @($FrozenServiceNames)
        processes = $SortedProcesses
        services = $SortedServices
        restart_manager_corroboration = @($RmOutput)
        issues = $SortedIssues
        handle_snapshot_method = 'NtQueryInformationProcess(ProcessHandleInformation) / selected PIDs only'
        mutation_capable_source_handle_count = [int]$MutationCapableHandleCount
        unknown_or_uninspectable_source_handle_count = [int]$UnknownHandleCount
        process_name_or_restart_manager_absence_used_as_zero_handle_proof = $false
        unrelated_handle_names_or_paths_emitted = $false
        reconciliation_sha256 = ConvertTo-UpperSha256 $FingerprintBytes
    }
}

function Assert-SourceSnapshotReady {
    param([Parameter(Mandatory)]$Snapshot)
    Assert-Condition ([string]$Snapshot.classification -ceq 'INFERRED') 'Source evidence is insufficient for this narrowly governed prevention.'
    Assert-Condition (@($Snapshot.issues).Count -eq 0) 'The source snapshot contains an unresolved issue.'
    Assert-Condition ([int]$Snapshot.mutation_capable_source_handle_count -eq 0) 'A mutation-capable source handle remains.'
    Assert-Condition ([int]$Snapshot.unknown_or_uninspectable_source_handle_count -eq 0) 'A source handle or token is unknown or uninspectable.'
}

function Assert-SourceSnapshotsEqual {
    param(
        [Parameter(Mandatory)]$Before,
        [Parameter(Mandatory)]$After
    )
    Assert-Condition ([string]$Before.reconciliation_sha256 -ceq [string]$After.reconciliation_sha256) 'The source process/service/token/handle snapshot drifted after the DACL mutation.'
}

function Assert-ExactFixturePath {
    param([Parameter(Mandatory)][string]$Path)
    $Full = [IO.Path]::GetFullPath($Path)
    $Frozen = [IO.Path]::GetFullPath($FixtureRoot)
    $Allowed = $Full -ceq $Frozen -or $Full.StartsWith($Frozen + '\', [StringComparison]::Ordinal)
    Assert-Condition $Allowed 'A fixture operation escaped the one frozen project-local scratch tree.'
    return $Full
}

function Set-FixtureDirectorySecurity {
    param(
        [Parameter(Mandatory)]$Handle,
        [Parameter(Mandatory)][UInt32]$CustodianMask,
        [Parameter(Mandatory)][bool]$Protected
    )
    [Mrie.Phase3BR4R.Native]::SetFixtureDacl(
        $Handle,
        $ExpectedCustodianSid,
        $CustodianMask,
        $Protected
    )
}

function Get-FixtureNativeState {
    param([Parameter(Mandatory)]$Handle)
    Assert-Condition (-not $Handle.IsInvalid -and -not $Handle.IsClosed) 'A retained fixture handle is unavailable.'
    [pscustomobject]@{
        File = [Mrie.Phase3BR4R.Native]::InspectFile($Handle)
        Security = [Mrie.Phase3BR4R.Native]::InspectSecurity($Handle)
    }
}

function Get-ExactFixtureChildren {
    param([Parameter(Mandatory)]$Handle)
    $Names = [Collections.Generic.List[string]]::new()
    Assert-Condition (-not $Handle.IsInvalid -and -not $Handle.IsClosed) 'A retained fixture directory handle is unavailable.'
    $Parent = [Mrie.Phase3BR4R.Native]::InspectFile($Handle)
    Assert-Condition ([bool]$Parent.IsDirectory) 'Fixture enumeration parent is not a directory.'
    Assert-Condition ([UInt32]$Parent.ReparseTag -eq 0) 'Fixture enumeration parent is a reparse point.'
    foreach ($Entry in @([Mrie.Phase3BR4R.Native]::EnumerateDirectory($Handle))) {
        Assert-Condition (-not [string]::IsNullOrWhiteSpace([string]$Entry.Name)) 'Fixture enumeration returned an empty child name.'
        Assert-Condition ([string]$Entry.Name -cne '.' -and [string]$Entry.Name -cne '..') 'Fixture enumeration returned a traversal entry.'
        $Names.Add([string]$Entry.Name)
    }
    $Names.Sort([StringComparer]::Ordinal)
    return @($Names.ToArray())
}

function Get-ExactFixtureChildEntry {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)][string]$Name
    )
    $Matches = [Collections.Generic.List[object]]::new()
    foreach ($Entry in @([Mrie.Phase3BR4R.Native]::EnumerateDirectory($ParentHandle))) {
        if ([string]$Entry.Name -ceq $Name) { $Matches.Add($Entry) }
    }
    Assert-Condition ($Matches.Count -le 1) 'A retained fixture parent returned an ambiguous exact child name.'
    if ($Matches.Count -eq 0) { return $null }
    return $Matches[0]
}

function Get-FixtureDirectoryEntryEvidence {
    param([Parameter(Mandatory)]$Handle)
    $Result = [Collections.Generic.List[object]]::new()
    foreach ($Entry in @([Mrie.Phase3BR4R.Native]::EnumerateDirectory($Handle))) {
        $Result.Add([ordered]@{
            name = [string]$Entry.Name
            file_id = [string]$Entry.FileIdHex
            length = [Int64]$Entry.Length
            allocation_size = [Int64]$Entry.AllocationSize
            attributes = ('0x{0:X8}' -f [UInt32]$Entry.Attributes)
            reparse_tag = ('0x{0:X8}' -f [UInt32]$Entry.ReparseTag)
            is_directory = [bool]$Entry.IsDirectory
        })
    }
    return @($Result | Sort-Object { [string]$_.name })
}

function Assert-FixtureParentEntryIdentity {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)]$FrozenIdentity
    )
    $Entry = Get-ExactFixtureChildEntry -ParentHandle $ParentHandle -Name $Name
    Assert-Condition ($null -ne $Entry) 'A frozen fixture parent entry is absent.'
    Assert-Condition ([string]$Entry.FileIdHex -ceq [string]$FrozenIdentity.File.FileIdHex) 'A frozen fixture parent-entry file ID drifted.'
    Assert-Condition ([bool]$Entry.IsDirectory -eq [bool]$FrozenIdentity.File.IsDirectory) 'A frozen fixture parent-entry type drifted.'
    Assert-Condition ([UInt32]$Entry.ReparseTag -eq 0) 'A frozen fixture parent entry became a reparse point.'
}

function Assert-ExactFixtureTreeForCleanup {
    param(
        [Parameter(Mandatory)][Collections.IDictionary]$FrozenIdentities,
        [Parameter(Mandatory)]$ReportsHandle,
        [Parameter(Mandatory)]$RootHandle,
        [Parameter(Mandatory)]$PositiveProtectedHandle,
        [Parameter(Mandatory)]$PositiveInheritingHandle,
        [Parameter(Mandatory)]$BarrierTargetHandle,
        [Parameter(Mandatory)]$NegativeParentHandle,
        [Parameter(Mandatory)]$NegativeChildHandle
    )
    $ExpectedLabels = @(
        'fixture_root',
        'positive_protected_child',
        'positive_inheriting_child',
        'barrier_target',
        'negative_control_parent',
        'negative_inheriting_child'
    )
    Assert-Condition ($FrozenIdentities.Count -eq $ExpectedLabels.Count) 'The fixture identity ledger is incomplete; cleanup is forbidden.'
    $Handles = [ordered]@{
        fixture_root = $RootHandle
        positive_protected_child = $PositiveProtectedHandle
        positive_inheriting_child = $PositiveInheritingHandle
        barrier_target = $BarrierTargetHandle
        negative_control_parent = $NegativeParentHandle
        negative_inheriting_child = $NegativeChildHandle
    }
    foreach ($Label in $ExpectedLabels) {
        Assert-Condition ($FrozenIdentities.Contains($Label)) 'A frozen fixture identity is missing; cleanup is forbidden.'
        $Current = Get-FixtureNativeState $Handles[$Label]
        Assert-FileIdentityEqual $FrozenIdentities[$Label].File $Current.File 'Fixture cleanup retained-handle identity gate'
    }

    Assert-FixtureParentEntryIdentity -ParentHandle $ReportsHandle -Name 'phase3b_r4_root_residue_fixture' -FrozenIdentity $FrozenIdentities.fixture_root
    Assert-FixtureParentEntryIdentity -ParentHandle $RootHandle -Name 'positive_protected_child' -FrozenIdentity $FrozenIdentities.positive_protected_child
    Assert-FixtureParentEntryIdentity -ParentHandle $RootHandle -Name 'positive_inheriting_child' -FrozenIdentity $FrozenIdentities.positive_inheriting_child
    Assert-FixtureParentEntryIdentity -ParentHandle $RootHandle -Name 'barrier_target.bin' -FrozenIdentity $FrozenIdentities.barrier_target
    Assert-FixtureParentEntryIdentity -ParentHandle $RootHandle -Name 'negative_control_parent' -FrozenIdentity $FrozenIdentities.negative_control_parent
    Assert-FixtureParentEntryIdentity -ParentHandle $NegativeParentHandle -Name 'inheriting_child' -FrozenIdentity $FrozenIdentities.negative_inheriting_child

    Assert-ExactStringSequence `
        -Actual @(Get-ExactFixtureChildren $RootHandle) `
        -Expected @(
            'barrier_target.bin',
            'negative_control_parent',
            'positive_inheriting_child',
            'positive_protected_child'
        ) `
        -Message 'The fixture root contains an unexpected or missing entry; cleanup is forbidden.'
    Assert-ExactStringSequence `
        -Actual @(Get-ExactFixtureChildren $NegativeParentHandle) `
        -Expected @('inheriting_child') `
        -Message 'The fixture negative-control parent contains an unexpected or missing entry; cleanup is forbidden.'
    foreach ($LeafHandle in @($PositiveProtectedHandle, $PositiveInheritingHandle, $NegativeChildHandle)) {
        Assert-Condition (@(Get-ExactFixtureChildren $LeafHandle).Count -eq 0) 'A fixture leaf directory is nonempty; cleanup is forbidden.'
    }
}

function New-FixtureOperationRecord {
    param([Parameter(Mandatory)][bool]$Required)
    [ordered]@{
        required = $Required
        attempted = $false
        completed = $false
        error = $null
    }
}

function Invoke-FixtureOperation {
    param(
        [Parameter(Mandatory)][Collections.IDictionary]$Record,
        [Parameter(Mandatory)][scriptblock]$Action
    )
    Assert-Condition (-not [bool]$Record.attempted) 'A one-shot fixture operation was invoked more than once.'
    $Record.attempted = $true
    try {
        $Value = & $Action
        $Record.completed = $true
        return $Value
    }
    catch {
        $Record.error = [ordered]@{
            type = [string]$_.Exception.GetType().FullName
            message = [string]$_.Exception.Message
        }
        throw
    }
}

function Remove-ExactFixtureDirectoryNonRecursive {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)]$FrozenIdentity,
        [Parameter(Mandatory)]$RetainedHandle,
        [Parameter(Mandatory)][Collections.IDictionary]$ObjectLedger
    )
    [void](Invoke-FixtureOperation -Record $ObjectLedger.cleanup_acl -Action {
        $Current = [Mrie.Phase3BR4R.Native]::InspectFile($RetainedHandle)
        Assert-FileIdentityEqual $FrozenIdentity.File $Current 'Fixture non-recursive deletion identity barrier'
        Assert-Condition ([bool]$Current.IsDirectory) 'Fixture deletion object type drifted.'
        Assert-Condition ([UInt32]$Current.ReparseTag -eq 0) 'Fixture deletion object is a reparse point.'
        Assert-FixtureParentEntryIdentity -ParentHandle $ParentHandle -Name $Name -FrozenIdentity $FrozenIdentity
        Assert-Condition (@([Mrie.Phase3BR4R.Native]::EnumerateDirectory($RetainedHandle)).Count -eq 0) 'Fixture directory is nonempty; retained-handle cleanup is forbidden.'
        [Mrie.Phase3BR4R.Native]::SetFixtureDacl(
            $RetainedHandle,
            $ExpectedCustodianSid,
            $ExpectedFullControlMask,
            $true
        )
        $AfterDacl = [Mrie.Phase3BR4R.Native]::InspectFile($RetainedHandle)
        Assert-FileIdentityEqual $FrozenIdentity.File $AfterDacl 'Fixture cleanup DACL identity barrier'
        Assert-TreeFullControlSecurity ([Mrie.Phase3BR4R.Native]::InspectSecurity($RetainedHandle)) 'Fixture cleanup directory'
        Assert-Condition (@([Mrie.Phase3BR4R.Native]::EnumerateDirectory($RetainedHandle)).Count -eq 0) 'Fixture directory became nonempty immediately before retained-handle deletion.'
    })
    [void](Invoke-FixtureOperation -Record $ObjectLedger.delete -Action {
        Assert-FixtureParentEntryIdentity -ParentHandle $ParentHandle -Name $Name -FrozenIdentity $FrozenIdentity
        [Mrie.Phase3BR4R.Native]::SetDeleteDisposition($RetainedHandle)
        $RetainedHandle.Dispose()
        Assert-Condition ($null -eq (Get-ExactFixtureChildEntry -ParentHandle $ParentHandle -Name $Name)) 'An exact retained-parent fixture directory deletion did not complete.'
    })
}

function Remove-ExactFixtureFile {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)]$FrozenIdentity,
        [Parameter(Mandatory)]$RetainedHandle,
        [Parameter(Mandatory)][Collections.IDictionary]$ObjectLedger
    )
    [void](Invoke-FixtureOperation -Record $ObjectLedger.delete -Action {
        $Current = [Mrie.Phase3BR4R.Native]::InspectFile($RetainedHandle)
        Assert-FileIdentityEqual $FrozenIdentity.File $Current 'Fixture file deletion identity barrier'
        Assert-Condition (-not [bool]$Current.IsDirectory) 'Fixture file deletion object type drifted.'
        Assert-Condition ([UInt32]$Current.ReparseTag -eq 0) 'Fixture file deletion object is a reparse point.'
        Assert-FixtureParentEntryIdentity -ParentHandle $ParentHandle -Name $Name -FrozenIdentity $FrozenIdentity
        [Mrie.Phase3BR4R.Native]::SetDeleteDisposition($RetainedHandle)
        $RetainedHandle.Dispose()
        Assert-Condition ($null -eq (Get-ExactFixtureChildEntry -ParentHandle $ParentHandle -Name $Name)) 'An exact retained-parent fixture file deletion did not complete.'
    })
}

function Remove-ExactFixtureTreeLeafFirst {
    param(
        [Parameter(Mandatory)][Collections.IDictionary]$FrozenIdentities,
        [Parameter(Mandatory)][Collections.IDictionary]$ObjectLedger,
        [Parameter(Mandatory)]$ReportsHandle,
        [Parameter(Mandatory)]$RootBarrierHandle,
        [Parameter(Mandatory)]$TargetBarrierHandle,
        [Parameter(Mandatory)]$PositiveProtectedHandle,
        [Parameter(Mandatory)]$PositiveInheritingHandle,
        [Parameter(Mandatory)]$NegativeParentHandle,
        [Parameter(Mandatory)]$NegativeChildHandle
    )
    # The preceding full-tree identity/namespace pass is deliberately repeated
    # by each retained-handle deletion.  An unexpected entry therefore causes
    # a stop before any deletion; a later race makes the affected directory
    # nonempty and leaves it intact rather than expanding cleanup scope.
    Assert-ExactFixtureTreeForCleanup `
        -FrozenIdentities $FrozenIdentities `
        -ReportsHandle $ReportsHandle `
        -RootHandle $RootBarrierHandle `
        -PositiveProtectedHandle $PositiveProtectedHandle `
        -PositiveInheritingHandle $PositiveInheritingHandle `
        -BarrierTargetHandle $TargetBarrierHandle `
        -NegativeParentHandle $NegativeParentHandle `
        -NegativeChildHandle $NegativeChildHandle

    try {
        Remove-ExactFixtureFile `
            -ParentHandle $RootBarrierHandle `
            -Name 'barrier_target.bin' `
            -FrozenIdentity $FrozenIdentities.barrier_target `
            -RetainedHandle $TargetBarrierHandle `
            -ObjectLedger $ObjectLedger.barrier_target
        $TargetBarrierHandle = $null

        Remove-ExactFixtureDirectoryNonRecursive `
            -ParentHandle $NegativeParentHandle `
            -Name 'inheriting_child' `
            -FrozenIdentity $FrozenIdentities.negative_inheriting_child `
            -RetainedHandle $NegativeChildHandle `
            -ObjectLedger $ObjectLedger.negative_inheriting_child
        $NegativeChildHandle = $null
        Remove-ExactFixtureDirectoryNonRecursive `
            -ParentHandle $RootBarrierHandle `
            -Name 'negative_control_parent' `
            -FrozenIdentity $FrozenIdentities.negative_control_parent `
            -RetainedHandle $NegativeParentHandle `
            -ObjectLedger $ObjectLedger.negative_control_parent
        $NegativeParentHandle = $null
        Remove-ExactFixtureDirectoryNonRecursive `
            -ParentHandle $RootBarrierHandle `
            -Name 'positive_inheriting_child' `
            -FrozenIdentity $FrozenIdentities.positive_inheriting_child `
            -RetainedHandle $PositiveInheritingHandle `
            -ObjectLedger $ObjectLedger.positive_inheriting_child
        $PositiveInheritingHandle = $null
        Remove-ExactFixtureDirectoryNonRecursive `
            -ParentHandle $RootBarrierHandle `
            -Name 'positive_protected_child' `
            -FrozenIdentity $FrozenIdentities.positive_protected_child `
            -RetainedHandle $PositiveProtectedHandle `
            -ObjectLedger $ObjectLedger.positive_protected_child
        $PositiveProtectedHandle = $null
        Remove-ExactFixtureDirectoryNonRecursive `
            -ParentHandle $ReportsHandle `
            -Name 'phase3b_r4_root_residue_fixture' `
            -FrozenIdentity $FrozenIdentities.fixture_root `
            -RetainedHandle $RootBarrierHandle `
            -ObjectLedger $ObjectLedger.fixture_root
        $RootBarrierHandle = $null
        Assert-Condition ($null -eq (Get-ExactFixtureChildEntry -ParentHandle $ReportsHandle -Name 'phase3b_r4_root_residue_fixture')) 'The exact fixture root remained after retained-parent cleanup.'
    }
    finally {
        # The outer fixture owns all retained handles so it can record exact
        # residual namespace state before closing anything after an error.
    }
}

function Invoke-NonPropagationFixture {
    $FrozenFixture = [IO.Path]::GetFullPath($FixtureRoot)
    $FrozenAuthoritativeRoot = [IO.Path]::GetFullPath($AuthoritativeRoot)
    Assert-Condition ($FrozenFixture.StartsWith($FrozenAuthoritativeRoot + '\reports\', [StringComparison]::Ordinal)) 'The fixture root is outside the exact project-local reports boundary.'

    $PositiveProtected = $FrozenFixture + '\positive_protected_child'
    $PositiveInheriting = $FrozenFixture + '\positive_inheriting_child'
    $BarrierTarget = $FrozenFixture + '\barrier_target.bin'
    $NegativeParent = $FrozenFixture + '\negative_control_parent'
    $NegativeChild = $NegativeParent + '\inheriting_child'
    foreach ($FrozenPath in @($PositiveProtected, $PositiveInheriting, $BarrierTarget, $NegativeParent, $NegativeChild)) {
        [void](Assert-ExactFixturePath $FrozenPath)
    }

    $FixtureReadyForCleanup = $false
    $FrozenIdentities = [ordered]@{}
    $AuthoritativeRootHandle = $null
    $ReportsHandle = $null
    $RootHandle = $null
    $TargetHandle = $null
    $PositiveProtectedHandle = $null
    $PositiveInheritingHandle = $null
    $NegativeParentHandle = $null
    $NegativeChildHandle = $null
    $ObjectLedger = [ordered]@{
        fixture_root = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $true
            prevention_acl = New-FixtureOperationRecord $true
            cleanup_acl = New-FixtureOperationRecord $true
            delete = New-FixtureOperationRecord $true
        }
        positive_protected_child = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $true
            cleanup_acl = New-FixtureOperationRecord $true
            delete = New-FixtureOperationRecord $true
        }
        positive_inheriting_child = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $false
            cleanup_acl = New-FixtureOperationRecord $true
            delete = New-FixtureOperationRecord $true
        }
        barrier_target = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $false
            cleanup_acl = New-FixtureOperationRecord $false
            delete = New-FixtureOperationRecord $true
        }
        negative_control_parent = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $false
            propagating_acl = New-FixtureOperationRecord $true
            cleanup_acl = New-FixtureOperationRecord $true
            delete = New-FixtureOperationRecord $true
        }
        negative_inheriting_child = [ordered]@{
            create = New-FixtureOperationRecord $true
            initial_acl = New-FixtureOperationRecord $false
            cleanup_acl = New-FixtureOperationRecord $true
            delete = New-FixtureOperationRecord $true
        }
    }
    $Evidence = [ordered]@{
        fixture_root = $FrozenFixture
        root_desired_access = ('0x{0:X8}' -f $FixtureRootCreateDesiredAccess)
        target_desired_access = ('0x{0:X8}' -f $TargetBarrierDesiredAccess)
        restrictive_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
        metadata_desired_access = ('0x{0:X8}' -f $MetadataDesiredAccess)
        metadata_share_mode = ('0x{0:X8}' -f $MetadataShareMode)
        nonpropagation_proved = $false
        negative_control_detected = $false
        share_barriers_proved = $false
        cleaned = $false
        object_ledger = $ObjectLedger
        parent_handle_ledger = [ordered]@{
            authoritative_root = [ordered]@{ open = New-FixtureOperationRecord $true }
            reports = [ordered]@{ open = New-FixtureOperationRecord $true }
        }
        primary_error = $null
        cleanup_error = $null
        residual_state = $null
    }
    $State.fixture = $Evidence
    $PrimaryFailure = $null
    $CleanupFailure = $null
    try {
        $AuthoritativeRootHandle = Invoke-FixtureOperation -Record $Evidence.parent_handle_ledger.authoritative_root.open -Action {
            [Mrie.Phase3BR4R.Native]::OpenNoFollow($FrozenAuthoritativeRoot, $DirectoryEnumerationDesiredAccess, $MetadataShareMode)
        }
        $AuthoritativeState = Get-FixtureNativeState $AuthoritativeRootHandle
        Assert-Condition ([bool]$AuthoritativeState.File.IsDirectory -and [UInt32]$AuthoritativeState.File.ReparseTag -eq 0) 'The retained authoritative project root is not a non-reparse directory.'
        $ExpectedAuthoritativeSuffix = '\Projects\Market Rotation Intelligence Engine'
        Assert-Condition ([string]$AuthoritativeState.File.FinalPath.EndsWith($ExpectedAuthoritativeSuffix, [StringComparison]::OrdinalIgnoreCase)) 'The retained authoritative project root final path drifted.'

        $ReportsHandle = Invoke-FixtureOperation -Record $Evidence.parent_handle_ledger.reports.open -Action {
            [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($AuthoritativeRootHandle, 'reports', $FixtureReportsDesiredAccess, $MetadataShareMode, $true)
        }
        $ReportsState = Get-FixtureNativeState $ReportsHandle
        Assert-Condition ([bool]$ReportsState.File.IsDirectory -and [UInt32]$ReportsState.File.ReparseTag -eq 0) 'The retained reports parent is not a non-reparse directory.'
        Assert-Condition ([string]$ReportsState.File.FinalPath -ieq ([string]$AuthoritativeState.File.FinalPath).TrimEnd('\') + '\reports') 'The retained reports final path drifted from the retained authoritative root.'

        $RootHandle = Invoke-FixtureOperation -Record $ObjectLedger.fixture_root.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($ReportsHandle, 'phase3b_r4_root_residue_fixture', $FixtureRootCreateDesiredAccess, $RestrictiveShareMode, $true)
        }
        [void](Invoke-FixtureOperation -Record $ObjectLedger.fixture_root.initial_acl -Action {
            Set-FixtureDirectorySecurity -Handle $RootHandle -CustodianMask $ExpectedFullControlMask -Protected $true
        })
        $FrozenIdentities.fixture_root = Get-FixtureNativeState $RootHandle
        Assert-FixtureParentEntryIdentity -ParentHandle $ReportsHandle -Name 'phase3b_r4_root_residue_fixture' -FrozenIdentity $FrozenIdentities.fixture_root

        $PositiveProtectedHandle = Invoke-FixtureOperation -Record $ObjectLedger.positive_protected_child.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($RootHandle, 'positive_protected_child', $FixtureCleanupDesiredAccess, $RestrictiveShareMode, $true)
        }
        [void](Invoke-FixtureOperation -Record $ObjectLedger.positive_protected_child.initial_acl -Action {
            Set-FixtureDirectorySecurity -Handle $PositiveProtectedHandle -CustodianMask $ExpectedFullControlMask -Protected $true
        })
        $FrozenIdentities.positive_protected_child = Get-FixtureNativeState $PositiveProtectedHandle

        $PositiveInheritingHandle = Invoke-FixtureOperation -Record $ObjectLedger.positive_inheriting_child.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($RootHandle, 'positive_inheriting_child', $FixtureCleanupDesiredAccess, $RestrictiveShareMode, $true)
        }
        $FrozenIdentities.positive_inheriting_child = Get-FixtureNativeState $PositiveInheritingHandle

        $NegativeParentHandle = Invoke-FixtureOperation -Record $ObjectLedger.negative_control_parent.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($RootHandle, 'negative_control_parent', $FixtureParentCreateDesiredAccess, $RestrictiveShareMode, $true)
        }
        $FrozenIdentities.negative_control_parent = Get-FixtureNativeState $NegativeParentHandle
        $NegativeChildHandle = Invoke-FixtureOperation -Record $ObjectLedger.negative_inheriting_child.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($NegativeParentHandle, 'inheriting_child', $FixtureCleanupDesiredAccess, $RestrictiveShareMode, $true)
        }
        $FrozenIdentities.negative_inheriting_child = Get-FixtureNativeState $NegativeChildHandle

        $TargetHandle = Invoke-FixtureOperation -Record $ObjectLedger.barrier_target.create -Action {
            [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow($RootHandle, 'barrier_target.bin', $TargetBarrierDesiredAccess, $RestrictiveShareMode, $false)
        }
        $FrozenIdentities.barrier_target = Get-FixtureNativeState $TargetHandle
        Assert-Condition ([Int64]$FrozenIdentities.barrier_target.File.Length -eq 0) 'The atomic fixture barrier target is not exactly zero bytes.'

        $ProtectedBefore = $FrozenIdentities.positive_protected_child
        $InheritingBefore = $FrozenIdentities.positive_inheriting_child
        $NegativeBefore = $FrozenIdentities.negative_inheriting_child
        Assert-TreeFullControlSecurity $ProtectedBefore.Security 'Fixture protected child before state'
        Assert-Condition (($InheritingBefore.Security.Control -band 0x1000) -eq 0) 'Fixture inheriting child is unexpectedly protected.'
        Assert-Condition (@($InheritingBefore.Security.Aces | Where-Object { [bool]$_.Inherited }).Count -eq 3) 'Fixture inheriting child did not genuinely inherit all three ACEs.'

        $ProtectedMetadataOpenBefore = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($PositiveProtected, $MetadataDesiredAccess, $MetadataShareMode)
        $InheritingMetadataOpenBefore = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($PositiveInheriting, $MetadataDesiredAccess, $MetadataShareMode)
        Assert-Condition ($ProtectedMetadataOpenBefore -eq 0 -and $InheritingMetadataOpenBefore -eq 0) 'Fixture child metadata-open baseline failed.'

        $RootBarrierIdentity = [Mrie.Phase3BR4R.Native]::InspectFile($RootHandle)
        $TargetBarrierIdentity = [Mrie.Phase3BR4R.Native]::InspectFile($TargetHandle)
        Assert-FileIdentityEqual $FrozenIdentities.fixture_root.File $RootBarrierIdentity 'Retained fixture root barrier identity'
        Assert-FileIdentityEqual $FrozenIdentities.barrier_target.File $TargetBarrierIdentity 'Retained fixture target barrier identity'
        Assert-FileIdentityEqual $FrozenIdentities.positive_protected_child.File ([Mrie.Phase3BR4R.Native]::InspectFile($PositiveProtectedHandle)) 'Retained positive protected cleanup identity'
        Assert-FileIdentityEqual $FrozenIdentities.positive_inheriting_child.File ([Mrie.Phase3BR4R.Native]::InspectFile($PositiveInheritingHandle)) 'Retained positive inheriting cleanup identity'
        Assert-FileIdentityEqual $FrozenIdentities.negative_control_parent.File ([Mrie.Phase3BR4R.Native]::InspectFile($NegativeParentHandle)) 'Retained negative parent cleanup identity'
        Assert-FileIdentityEqual $FrozenIdentities.negative_inheriting_child.File ([Mrie.Phase3BR4R.Native]::InspectFile($NegativeChildHandle)) 'Retained negative child cleanup identity'

        # Non-vacuously prove the exact per-PID native handle inspector against
        # the current controller and two known retained fixture objects before
        # any SSD query can occur.
        $FixtureControllerToken = [Mrie.Phase3BR4R.Native]::InspectCurrentToken()
        $FixtureFileObjectTypeIndex = [Mrie.Phase3BR4R.Native]::GetCurrentProcessFileObjectTypeIndex(
            $RootHandle,
            $TargetHandle
        )
        $FixtureHandleSnapshot = [Mrie.Phase3BR4R.Native]::InspectProcessMutationHandles(
            [int]$FixtureControllerToken.ProcessId,
            [Int64]$FixtureControllerToken.ProcessCreationTime,
            $FixtureFileObjectTypeIndex,
            [Mrie.Phase3BR4R.FileEvidence[]]@($RootBarrierIdentity, $TargetBarrierIdentity),
            [string[]]@('fixture_root', 'fixture_target')
        )
        Assert-Condition (@($FixtureHandleSnapshot.Failures).Count -eq 0) 'The fixture per-PID handle snapshot had an uninspectable mutation candidate.'
        Assert-Condition (@($FixtureHandleSnapshot.MatchingHandles).Count -eq 2) 'The fixture per-PID handle snapshot did not find exactly the two retained protected objects.'
        $FixtureRootHandleMatch = @($FixtureHandleSnapshot.MatchingHandles | Where-Object { [string]$_.ProtectedObject -ceq 'fixture_root' })
        $FixtureTargetHandleMatch = @($FixtureHandleSnapshot.MatchingHandles | Where-Object { [string]$_.ProtectedObject -ceq 'fixture_target' })
        Assert-Condition ($FixtureRootHandleMatch.Count -eq 1) 'The fixture root handle match was absent or ambiguous.'
        Assert-Condition ($FixtureTargetHandleMatch.Count -eq 1) 'The fixture target handle match was absent or ambiguous.'
        Assert-Condition ([UInt32]$FixtureRootHandleMatch[0].MutationAccess -eq [UInt32]0x00050006) 'The fixture root handle mutation-access classification drifted.'
        Assert-Condition ([UInt32]$FixtureTargetHandleMatch[0].MutationAccess -eq [UInt32]0x00010000) 'The fixture target handle mutation-access classification drifted.'
        $Evidence.per_pid_handle_inspector_proved = $true
        $Evidence.file_object_type_index = [UInt32]$FixtureFileObjectTypeIndex
        $Evidence.per_pid_handle_inspector = Convert-ProcessHandleSnapshotEvidence $FixtureHandleSnapshot
        $FixtureReadyForCleanup = $true
        $RootAddFileHandleError = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($FrozenFixture, [UInt32]0x00000002, $MetadataShareMode)
        $RootAddDirectoryHandleError = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($FrozenFixture, [UInt32]0x00000004, $MetadataShareMode)
        $TargetWriteError = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($BarrierTarget, [UInt32]0x00000002, $MetadataShareMode)
        $TargetDeleteError = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($BarrierTarget, [UInt32]0x00010000, $MetadataShareMode)
        foreach ($ErrorCode in @($RootAddFileHandleError, $RootAddDirectoryHandleError, $TargetWriteError, $TargetDeleteError)) {
            Assert-Condition ($ErrorCode -eq 32) 'A fixture restrictive-share challenge did not fail with ERROR_SHARING_VIOLATION (32).'
        }
        $Evidence.share_barriers_proved = $true
        $Evidence.share_barrier_claim = 'SECOND_HANDLE_TO_EXACT_ROOT_OR_TARGET_OBJECT_ONLY'
        $Evidence.path_based_child_creation_blocked_by_share_claim = $false
        $Evidence.path_based_child_creation_governed_by_post_dacl_accesscheck = $true
        $Evidence.share_challenges = [ordered]@{
            root_add_file_handle_error = $RootAddFileHandleError
            root_add_directory_handle_error = $RootAddDirectoryHandleError
            root_delete_child_share_conflict_not_claimed = $true
            target_write_handle_error = $TargetWriteError
            target_delete_handle_error = $TargetDeleteError
        }

        [void](Invoke-FixtureOperation -Record $ObjectLedger.fixture_root.prevention_acl -Action {
            [Mrie.Phase3BR4R.Native]::SetRootPreventionDacl($RootHandle, $ExpectedCustodianSid)
        })
        $FixtureRootAfter = [Mrie.Phase3BR4R.Native]::InspectSecurity($RootHandle)
        Assert-PreventionRootSecurity $FixtureRootAfter
        $ProtectedAfter = Get-FixtureNativeState $PositiveProtectedHandle
        $InheritingAfter = Get-FixtureNativeState $PositiveInheritingHandle
        Assert-FileIdentityEqual $ProtectedBefore.File $ProtectedAfter.File 'Fixture protected child'
        Assert-SecurityEqual $ProtectedBefore.Security $ProtectedAfter.Security 'Fixture protected child'
        Assert-FileIdentityEqual $InheritingBefore.File $InheritingAfter.File 'Fixture inheriting child'
        Assert-SecurityEqual $InheritingBefore.Security $InheritingAfter.Security 'Fixture inheriting child'
        $ProtectedMetadataOpenAfter = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($PositiveProtected, $MetadataDesiredAccess, $MetadataShareMode)
        $InheritingMetadataOpenAfter = [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($PositiveInheriting, $MetadataDesiredAccess, $MetadataShareMode)
        Assert-Condition ($ProtectedMetadataOpenAfter -eq $ProtectedMetadataOpenBefore -and $InheritingMetadataOpenAfter -eq $InheritingMetadataOpenBefore) 'Fixture child metadata-open access changed.'
        $Evidence.nonpropagation_proved = $true
        $Evidence.positive = [ordered]@{
            protected_child_file_id = [string]$ProtectedBefore.File.FileIdHex
            protected_child_dacl_sha256_before = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$ProtectedBefore.Security.DaclHex)
            protected_child_dacl_sha256_after = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$ProtectedAfter.Security.DaclHex)
            inheriting_child_file_id = [string]$InheritingBefore.File.FileIdHex
            inheriting_child_dacl_sha256_before = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$InheritingBefore.Security.DaclHex)
            inheriting_child_dacl_sha256_after = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$InheritingAfter.Security.DaclHex)
        }

        [void](Invoke-FixtureOperation -Record $ObjectLedger.negative_control_parent.propagating_acl -Action {
            [Mrie.Phase3BR4R.Native]::SetFixturePropagatingDacl(
                $NegativeParentHandle,
                $ExpectedCustodianSid,
                ([UInt32]0x001200A9)
            )
        })
        $NegativeAfter = Get-FixtureNativeState $NegativeChildHandle
        Assert-FileIdentityEqual $NegativeBefore.File $NegativeAfter.File 'Fixture negative-control child'
        $NegativeChanged = [string]$NegativeBefore.Security.DaclHex -cne [string]$NegativeAfter.Security.DaclHex -or [int]$NegativeBefore.Security.Control -ne [int]$NegativeAfter.Security.Control
        Assert-Condition $NegativeChanged 'The independent propagating negative control did not change its inheriting child; the harness is vacuous.'
        $Evidence.negative_control_detected = $true
        $Evidence.negative_control = [ordered]@{
            child_file_id = [string]$NegativeBefore.File.FileIdHex
            dacl_sha256_before = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$NegativeBefore.Security.DaclHex)
            dacl_sha256_after = [Mrie.Phase3BR4R.Native]::HashUtf8([string]$NegativeAfter.Security.DaclHex)
            control_before = ('0x{0:X4}' -f ([int]$NegativeBefore.Security.Control -band 0xFFFF))
            control_after = ('0x{0:X4}' -f ([int]$NegativeAfter.Security.Control -band 0xFFFF))
        }
    }
    catch {
        $PrimaryFailure = $_
        $Evidence.primary_error = [ordered]@{
            type = [string]$_.Exception.GetType().FullName
            message = [string]$_.Exception.Message
        }
    }
    finally {
        try {
            if ($FixtureReadyForCleanup) {
                Remove-ExactFixtureTreeLeafFirst `
                    -FrozenIdentities $FrozenIdentities `
                    -ObjectLedger $ObjectLedger `
                    -ReportsHandle $ReportsHandle `
                    -RootBarrierHandle $RootHandle `
                    -TargetBarrierHandle $TargetHandle `
                    -PositiveProtectedHandle $PositiveProtectedHandle `
                    -PositiveInheritingHandle $PositiveInheritingHandle `
                    -NegativeParentHandle $NegativeParentHandle `
                    -NegativeChildHandle $NegativeChildHandle
                $RootHandle = $null
                $TargetHandle = $null
                $PositiveProtectedHandle = $null
                $PositiveInheritingHandle = $null
                $NegativeParentHandle = $null
                $NegativeChildHandle = $null
                $Evidence.cleaned = $true
                $Evidence.cleanup_disposition = 'EXACT_IDENTITY_GATED_LEAF_FIRST_COMPLETE'
            }
            elseif ($null -ne $RootHandle) {
                $Evidence.cleanup_disposition = 'LEFT_INTACT_IDENTITY_OR_BARRIER_GATE_INCOMPLETE'
            }
            else {
                $Evidence.cleanup_disposition = 'NO_FIXTURE_ROOT_HANDLE_ACQUIRED'
            }
        }
        catch {
            $CleanupFailure = $_
            $Evidence.cleanup_error = [ordered]@{
                type = [string]$_.Exception.GetType().FullName
                message = [string]$_.Exception.Message
            }
            $Evidence.cleanup_disposition = 'PARTIAL_OR_FAILED_HANDLE_BOUND_CLEANUP'
        }
        finally {
            $Residual = [ordered]@{
                reports_fixture_entry = $null
                fixture_root_children = $null
                negative_parent_children = $null
                observation_error = $null
            }
            try {
                if ($null -ne $ReportsHandle -and -not $ReportsHandle.IsClosed) {
                    $ReportsEntry = Get-ExactFixtureChildEntry -ParentHandle $ReportsHandle -Name 'phase3b_r4_root_residue_fixture'
                    if ($null -ne $ReportsEntry) {
                        $Residual.reports_fixture_entry = [ordered]@{
                            name = [string]$ReportsEntry.Name
                            file_id = [string]$ReportsEntry.FileIdHex
                            is_directory = [bool]$ReportsEntry.IsDirectory
                            reparse_tag = ('0x{0:X8}' -f [UInt32]$ReportsEntry.ReparseTag)
                        }
                    }
                }
                if ($null -ne $RootHandle -and -not $RootHandle.IsClosed) {
                    $Residual.fixture_root_children = @(Get-FixtureDirectoryEntryEvidence $RootHandle)
                }
                if ($null -ne $NegativeParentHandle -and -not $NegativeParentHandle.IsClosed) {
                    $Residual.negative_parent_children = @(Get-FixtureDirectoryEntryEvidence $NegativeParentHandle)
                }
            }
            catch {
                $Residual.observation_error = [ordered]@{
                    type = [string]$_.Exception.GetType().FullName
                    message = [string]$_.Exception.Message
                }
            }
            $Evidence.residual_state = $Residual
            if ($null -ne $TargetHandle) { $TargetHandle.Dispose(); $TargetHandle = $null }
            if ($null -ne $NegativeChildHandle) { $NegativeChildHandle.Dispose(); $NegativeChildHandle = $null }
            if ($null -ne $NegativeParentHandle) { $NegativeParentHandle.Dispose(); $NegativeParentHandle = $null }
            if ($null -ne $PositiveInheritingHandle) { $PositiveInheritingHandle.Dispose(); $PositiveInheritingHandle = $null }
            if ($null -ne $PositiveProtectedHandle) { $PositiveProtectedHandle.Dispose(); $PositiveProtectedHandle = $null }
            if ($null -ne $RootHandle) { $RootHandle.Dispose(); $RootHandle = $null }
            if ($null -ne $ReportsHandle) { $ReportsHandle.Dispose(); $ReportsHandle = $null }
            if ($null -ne $AuthoritativeRootHandle) { $AuthoritativeRootHandle.Dispose(); $AuthoritativeRootHandle = $null }
        }
    }
    if ($null -ne $PrimaryFailure -or $null -ne $CleanupFailure) {
        throw [InvalidOperationException]::new('The disposable fixture failed; exact primary, cleanup, operation-ledger, and residual evidence is retained in state.')
    }
    return $Evidence
}

function Assert-RetainedProjectChildBinding {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)]$ChildEvidence,
        [Parameter(Mandatory)][bool]$Directory
    )

    $ParentEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($ParentHandle)
    Assert-Condition ([bool]$ParentEvidence.IsDirectory -and [UInt32]$ParentEvidence.ReparseTag -eq 0) 'A project-source binding parent is not a non-reparse directory.'
    Assert-Condition (-not [bool]$ParentEvidence.DeletePending) 'A project-source binding parent is delete-pending.'
    $Matches = @(
        [Mrie.Phase3BR4R.Native]::EnumerateDirectory($ParentHandle) |
            Where-Object { [string]$_.Name -ceq $Name }
    )
    Assert-Condition ($Matches.Count -eq 1) "The retained project parent does not contain exactly one ordinal child named $Name."
    $Entry = $Matches[0]
    Assert-Condition ([string]$Entry.FileIdHex -ceq [string]$ChildEvidence.FileIdHex) "The retained project child $Name file ID drifted from its parent entry."
    Assert-Condition ([bool]$Entry.IsDirectory -eq $Directory -and [bool]$ChildEvidence.IsDirectory -eq $Directory) "The retained project child $Name type drifted."
    Assert-Condition ([UInt32]$Entry.ReparseTag -eq 0 -and [UInt32]$ChildEvidence.ReparseTag -eq 0) "The retained project child $Name is a reparse point."
    Assert-Condition ([UInt64]$ParentEvidence.VolumeSerialNumber -eq [UInt64]$ChildEvidence.VolumeSerialNumber) "The retained project child $Name resolved to a different volume."
    $ExpectedFinalPath = ([string]$ParentEvidence.FinalPath).TrimEnd('\') + '\' + $Name
    Assert-Condition ([string]$ChildEvidence.FinalPath -ieq $ExpectedFinalPath) "The retained project child $Name final GUID path drifted from its parent."
}

function Read-FrozenProjectLeaf {
    param(
        [Parameter(Mandatory)]$ParentHandle,
        [Parameter(Mandatory)]$ParentEvidence,
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][UInt64]$ExpectedSize,
        [Parameter(Mandatory)][UInt64]$MaximumSize,
        [Parameter(Mandatory)][string]$ExpectedSha256,
        [Parameter(Mandatory)][string]$Label
    )

    Assert-Condition ($ExpectedSize -le $MaximumSize -and $MaximumSize -le [UInt64][int]::MaxValue) "$Label has an invalid exact-read size bound."
    Assert-Condition ($ExpectedSha256 -cmatch '^[A-F0-9]{64}$') "$Label has an invalid frozen SHA-256."
    $Handle = $null
    try {
        $Handle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
            $ParentHandle,
            $Name,
            $ExactReadDesiredAccess,
            $RestrictiveShareMode,
            $false
        )
        $Before = [Mrie.Phase3BR4R.Native]::InspectFile($Handle)
        Assert-Condition (-not [bool]$Before.IsDirectory -and [UInt32]$Before.ReparseTag -eq 0) "$Label is not a non-reparse regular file."
        Assert-Condition (-not [bool]$Before.DeletePending) "$Label is delete-pending."
        Assert-Condition ([Int64]$Before.Length -eq [Int64]$ExpectedSize) "$Label byte size drifted before its exact read."
        Assert-Condition ([string]$Before.FinalPath -ieq ([string]$ParentEvidence.FinalPath).TrimEnd('\') + '\' + $Name) "$Label final GUID path drifted from the retained scripts parent."
        Assert-RetainedProjectChildBinding -ParentHandle $ParentHandle -Name $Name -ChildEvidence $Before -Directory $false

        [byte[]]$Bytes = [Mrie.Phase3BR4R.Native]::ReadExactBytes(
            $Handle,
            [int]$MaximumSize
        )
        $After = [Mrie.Phase3BR4R.Native]::InspectFile($Handle)
        Assert-FileIdentityEqual $Before $After "$Label exact read"
        Assert-Condition ([Int64]$After.Length -eq [Int64]$ExpectedSize -and [UInt64]$Bytes.Length -eq $ExpectedSize) "$Label byte size drifted during its exact read."
        Assert-RetainedProjectChildBinding -ParentHandle $ParentHandle -Name $Name -ChildEvidence $After -Directory $false
        $Hash = ConvertTo-UpperSha256 $Bytes
        Assert-Condition ($Hash -ceq $ExpectedSha256) "$Label SHA-256 drifted."
        [pscustomobject]@{
            Bytes = $Bytes
            Hash = $Hash
            Evidence = [ordered]@{
                before = Convert-FileEvidence $Before
                after = Convert-FileEvidence $After
                opened_relative_to_retained_scripts_parent = $true
                restrictive_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
                exact_read_bound = [UInt64]$MaximumSize
            }
        }
    }
    finally {
        if ($null -ne $Handle) { $Handle.Dispose() }
    }
}

function New-RuntimeResultReservation {
    param([Parameter(Mandatory)][string]$Name)

    Assert-Condition ($Name -ceq [IO.Path]::GetFileName($Name)) 'The runtime-result reservation requires one exact child name.'
    Assert-Condition ($Name -cmatch '^phase3b_r4_root_residue_remediation_[a-f0-9]{32}_runtime_result\.json$') 'The runtime-result child name escaped its frozen attempt schema.'
    $RootHandle = $null
    $ReportsHandle = $null
    $FileHandle = $null
    $Stream = $null
    try {
        $RootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
            $AuthoritativeRoot,
            $DirectoryEnumerationDesiredAccess,
            $MetadataShareMode
        )
        $RootEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($RootHandle)
        Assert-Condition ([bool]$RootEvidence.IsDirectory -and [UInt32]$RootEvidence.ReparseTag -eq 0) 'The runtime-result authoritative root is not a non-reparse directory.'
        Assert-Condition (-not [bool]$RootEvidence.DeletePending) 'The runtime-result authoritative root is delete-pending.'
        Assert-Condition ([string]$RootEvidence.FinalPath.EndsWith('\Projects\Market Rotation Intelligence Engine', [StringComparison]::OrdinalIgnoreCase)) 'The runtime-result authoritative-root final GUID path drifted.'

        $ReportsHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
            $RootHandle,
            'reports',
            $RuntimeResultReportsDesiredAccess,
            $MetadataShareMode,
            $true
        )
        $ReportsEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($ReportsHandle)
        Assert-Condition ([bool]$ReportsEvidence.IsDirectory -and [UInt32]$ReportsEvidence.ReparseTag -eq 0) 'The runtime-result reports parent is not a non-reparse directory.'
        Assert-Condition (-not [bool]$ReportsEvidence.DeletePending) 'The runtime-result reports parent is delete-pending.'
        Assert-Condition ([string]$ReportsEvidence.FinalPath -ieq ([string]$RootEvidence.FinalPath).TrimEnd('\') + '\reports') 'The runtime-result reports final GUID path drifted from the retained authoritative root.'
        Assert-RetainedProjectChildBinding -ParentHandle $RootHandle -Name 'reports' -ChildEvidence $ReportsEvidence -Directory $true

        $ExistingEntries = @(
            [Mrie.Phase3BR4R.Native]::EnumerateDirectory($ReportsHandle) |
                Where-Object { [string]$_.Name -ceq $Name }
        )
        Assert-Condition ($ExistingEntries.Count -eq 0) 'The exact attempt-specific runtime-result entry already exists.'

        $FileHandle = [Mrie.Phase3BR4R.Native]::CreateRelativeNoFollow(
            $ReportsHandle,
            $Name,
            $RuntimeResultFileDesiredAccess,
            $RestrictiveShareMode,
            $false
        )
        $FileEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($FileHandle)
        Assert-Condition (-not [bool]$FileEvidence.IsDirectory -and [UInt32]$FileEvidence.ReparseTag -eq 0) 'The newly reserved runtime result is not a non-reparse regular file.'
        Assert-Condition (-not [bool]$FileEvidence.DeletePending) 'The newly reserved runtime result is delete-pending.'
        Assert-Condition ([Int64]$FileEvidence.Length -eq 0 -and [UInt32]$FileEvidence.LinkCount -eq 1) 'The newly reserved runtime result is not one empty link.'
        Assert-RetainedProjectChildBinding -ParentHandle $ReportsHandle -Name $Name -ChildEvidence $FileEvidence -Directory $false

        $Stream = [IO.FileStream]::new(
            $FileHandle,
            [IO.FileAccess]::ReadWrite,
            4096,
            $false
        )
        $Reservation = [pscustomobject]@{
            Stream = $Stream
            FileHandle = $FileHandle
            ReportsHandle = $ReportsHandle
            RootHandle = $RootHandle
            FileEvidence = $FileEvidence
            ReportsEvidence = $ReportsEvidence
            RootEvidence = $RootEvidence
            Name = $Name
        }
        $Stream = $null
        $FileHandle = $null
        $ReportsHandle = $null
        $RootHandle = $null
        return $Reservation
    }
    finally {
        if ($null -ne $Stream) { $Stream.Dispose() }
        if ($null -ne $FileHandle) { $FileHandle.Dispose() }
        if ($null -ne $ReportsHandle) { $ReportsHandle.Dispose() }
        if ($null -ne $RootHandle) { $RootHandle.Dispose() }
    }
}

function Get-FrozenR4ExecutionBundle {
    Assert-Condition ($FrozenR4AuditSha256 -cmatch '^[A-F0-9]{64}$') 'The fresh R4 audit SHA-256 has not been frozen.'
    Assert-Condition ($FrozenR4StorageHelperSha256 -cmatch '^[A-F0-9]{64}$') 'The R4 storage-helper SHA-256 has not been frozen.'
    Assert-Condition ($FrozenR4NativeSha256 -cmatch '^[A-F0-9]{64}$') 'The R4 native DLL SHA-256 has not been frozen.'
    Assert-Condition ($FrozenR4AuditSize -gt 0 -and $FrozenR4AuditSize -le $MaxFrozenR4AuditBytes) 'The fresh R4 audit byte size is not a valid frozen value.'
    Assert-Condition ($FrozenR4StorageHelperSize -gt 0 -and $FrozenR4StorageHelperSize -le $MaxFrozenR4StorageHelperBytes) 'The R4 storage-helper byte size is not a valid frozen value.'
    Assert-Condition ($FrozenR4NativeSize -gt 0 -and $FrozenR4NativeSize -le $MaxFrozenR4NativeBytes) 'The R4 native DLL byte size is not a valid frozen value.'
    Assert-Condition ($FrozenR4NativeFullName -cne '__FROZEN_R4_NATIVE_FULL_NAME_REQUIRED__') 'The R4 native DLL full name has not been frozen.'
    Assert-Condition ($FrozenR4NativeModuleVersionId -cmatch '^[A-F0-9]{8}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{12}$') 'The R4 native DLL MVID has not been frozen.'
    Assert-Condition ($FrozenR4AttemptId -cmatch '^[a-f0-9]{32}$') 'The integrated attempt ID has not been frozen.'
    Assert-Condition ([IO.Path]::GetFullPath($FrozenR4AuditPath) -ceq $FrozenR4AuditPath) 'The R4 audit path is not the exact frozen absolute path.'
    Assert-Condition ([IO.Path]::GetFullPath($FrozenR4StorageHelperPath) -ceq $FrozenR4StorageHelperPath) 'The R4 helper path is not the exact frozen absolute path.'
    Assert-Condition ([IO.Path]::GetFullPath($FrozenR4NativePath) -ceq $FrozenR4NativePath) 'The R4 native DLL path is not the exact frozen absolute path.'
    Assert-Condition ([IO.Path]::GetDirectoryName($FrozenR4AuditPath) -ceq ($AuthoritativeRoot + '\scripts')) 'The R4 audit escaped the exact project-local scripts directory.'
    Assert-Condition ([IO.Path]::GetDirectoryName($FrozenR4StorageHelperPath) -ceq ($AuthoritativeRoot + '\scripts')) 'The R4 helper escaped the exact project-local scripts directory.'
    Assert-Condition ([IO.Path]::GetDirectoryName($FrozenR4NativePath) -ceq ($AuthoritativeRoot + '\scripts')) 'The R4 native DLL escaped the exact project-local scripts directory.'

    $AuthoritativeRootHandle = $null
    $ScriptsHandle = $null
    $RuntimeBarrierHandle = $null
    try {
        # The native assembly was already verified and loaded from the
        # launcher's embedded bytes.  Every project source below is therefore
        # opened relative to retained, non-reparse project-root parents.
        $AuthoritativeRootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
            $AuthoritativeRoot,
            $DirectoryEnumerationDesiredAccess,
            $MetadataShareMode
        )
        $AuthoritativeBefore = [Mrie.Phase3BR4R.Native]::InspectFile($AuthoritativeRootHandle)
        Assert-Condition ([bool]$AuthoritativeBefore.IsDirectory -and [UInt32]$AuthoritativeBefore.ReparseTag -eq 0) 'The R4 source authoritative root is not a non-reparse directory.'
        Assert-Condition (-not [bool]$AuthoritativeBefore.DeletePending) 'The R4 source authoritative root is delete-pending.'
        Assert-Condition ([string]$AuthoritativeBefore.FinalPath.EndsWith('\Projects\Market Rotation Intelligence Engine', [StringComparison]::OrdinalIgnoreCase)) 'The R4 source authoritative-root final GUID path drifted.'

        $ScriptsHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow(
            $AuthoritativeRootHandle,
            'scripts',
            $DirectoryEnumerationDesiredAccess,
            $MetadataShareMode,
            $true
        )
        $ScriptsBefore = [Mrie.Phase3BR4R.Native]::InspectFile($ScriptsHandle)
        Assert-Condition ([bool]$ScriptsBefore.IsDirectory -and [UInt32]$ScriptsBefore.ReparseTag -eq 0) 'The retained scripts parent is not a non-reparse directory.'
        Assert-Condition (-not [bool]$ScriptsBefore.DeletePending) 'The retained scripts parent is delete-pending.'
        Assert-Condition ([string]$ScriptsBefore.FinalPath -ieq ([string]$AuthoritativeBefore.FinalPath).TrimEnd('\') + '\scripts') 'The retained scripts final GUID path drifted from the authoritative root.'
        Assert-RetainedProjectChildBinding -ParentHandle $AuthoritativeRootHandle -Name 'scripts' -ChildEvidence $ScriptsBefore -Directory $true

        $Audit = Read-FrozenProjectLeaf `
            -ParentHandle $ScriptsHandle `
            -ParentEvidence $ScriptsBefore `
            -Name ([IO.Path]::GetFileName($FrozenR4AuditPath)) `
            -ExpectedSize $FrozenR4AuditSize `
            -MaximumSize $MaxFrozenR4AuditBytes `
            -ExpectedSha256 $FrozenR4AuditSha256 `
            -Label 'fresh R4 audit'
        $Helper = Read-FrozenProjectLeaf `
            -ParentHandle $ScriptsHandle `
            -ParentEvidence $ScriptsBefore `
            -Name ([IO.Path]::GetFileName($FrozenR4StorageHelperPath)) `
            -ExpectedSize $FrozenR4StorageHelperSize `
            -MaximumSize $MaxFrozenR4StorageHelperBytes `
            -ExpectedSha256 $FrozenR4StorageHelperSha256 `
            -Label 'R4 storage helper'
        $R4Native = Read-FrozenProjectLeaf `
            -ParentHandle $ScriptsHandle `
            -ParentEvidence $ScriptsBefore `
            -Name ([IO.Path]::GetFileName($FrozenR4NativePath)) `
            -ExpectedSize $FrozenR4NativeSize `
            -MaximumSize $MaxFrozenR4NativeBytes `
            -ExpectedSha256 $FrozenR4NativeSha256 `
            -Label 'R4 native DLL'

        $ScriptsAfter = [Mrie.Phase3BR4R.Native]::InspectFile($ScriptsHandle)
        $AuthoritativeAfter = [Mrie.Phase3BR4R.Native]::InspectFile($AuthoritativeRootHandle)
        Assert-FileIdentityEqual $ScriptsBefore $ScriptsAfter 'R4 scripts parent prebinding'
        Assert-FileIdentityEqual $AuthoritativeBefore $AuthoritativeAfter 'R4 authoritative-root prebinding'
        Assert-RetainedProjectChildBinding -ParentHandle $AuthoritativeRootHandle -Name 'scripts' -ChildEvidence $ScriptsAfter -Directory $true

        Assert-Condition ([IO.Path]::GetFullPath($ExpectedWindowsPowerShellPath) -ceq $ExpectedWindowsPowerShellPath) 'The child Windows PowerShell path is not exact and absolute.'
        $RuntimeBarrierHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow(
            $ExpectedWindowsPowerShellPath,
            $MetadataDesiredAccess,
            $RestrictiveShareMode
        )
        $RuntimeEvidence = [Mrie.Phase3BR4R.Native]::InspectFile($RuntimeBarrierHandle)
        Assert-Condition (-not [bool]$RuntimeEvidence.IsDirectory -and [UInt32]$RuntimeEvidence.ReparseTag -eq 0) 'The retained child runtime is not a non-reparse file.'
        Assert-Condition (-not [bool]$RuntimeEvidence.DeletePending) 'The retained child runtime is delete-pending.'
        $ExpectedRuntimeSuffix = '\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
        Assert-Condition ([string]$RuntimeEvidence.FinalPath.EndsWith($ExpectedRuntimeSuffix, [StringComparison]::OrdinalIgnoreCase)) 'The retained child runtime final path drifted from System32 Windows PowerShell.'
        [pscustomobject]@{
            AuditBytes = $Audit.Bytes
            AuditHash = $Audit.Hash
            AuditEvidence = $Audit.Evidence
            HelperBytes = $Helper.Bytes
            HelperHash = $Helper.Hash
            HelperEvidence = $Helper.Evidence
            R4NativeBytes = $R4Native.Bytes
            R4NativeHash = $R4Native.Hash
            R4NativeEvidence = $R4Native.Evidence
            AuthoritativeRootEvidence = Convert-FileEvidence $AuthoritativeAfter
            ScriptsEvidence = Convert-FileEvidence $ScriptsAfter
            RuntimeBarrierHandle = $RuntimeBarrierHandle
            RuntimeEvidence = $RuntimeEvidence
        }
        $RuntimeBarrierHandle = $null
    }
    finally {
        if ($null -ne $RuntimeBarrierHandle) { $RuntimeBarrierHandle.Dispose() }
        if ($null -ne $ScriptsHandle) { $ScriptsHandle.Dispose() }
        if ($null -ne $AuthoritativeRootHandle) { $AuthoritativeRootHandle.Dispose() }
    }
}

function Write-UInt64BigEndian {
    param(
        [Parameter(Mandatory)][IO.Stream]$Stream,
        [Parameter(Mandatory)][UInt64]$Value
    )
    [byte[]]$Bytes = [BitConverter]::GetBytes($Value)
    if ([BitConverter]::IsLittleEndian) { [Array]::Reverse($Bytes) }
    $Stream.Write($Bytes, 0, $Bytes.Length)
}

function Invoke-FrozenConditionalR4Audit {
    param(
        [Parameter(Mandatory)]$ExecutionBundle,
        [Parameter(Mandatory)]$ControllerToken,
        [Parameter(Mandatory)]$FixtureEvidence,
        [Parameter(Mandatory)]$FinalSnapshot,
        [Parameter(Mandatory)][bool]$RootBarrierHeldThroughPostcheck,
        [Parameter(Mandatory)][int]$ControllerDestinationHandleCount
    )
    Assert-Condition ($ControllerSourceSha256 -cmatch '^[A-F0-9]{64}$') 'The launcher did not inject the frozen controller SHA-256.'
    Assert-Condition ($ControllerDestinationHandleCount -eq 0) 'A controller destination handle remains open before fresh R4.'
    [byte[]]$AuditBytes = $ExecutionBundle.AuditBytes
    [byte[]]$HelperBytes = $ExecutionBundle.HelperBytes
    [byte[]]$R4NativeBytes = $ExecutionBundle.R4NativeBytes
    Assert-Condition ([UInt64]$AuditBytes.Length -eq $FrozenR4AuditSize) 'The retained R4 audit bytes drifted before child handoff.'
    Assert-Condition ([UInt64]$HelperBytes.Length -eq $FrozenR4StorageHelperSize) 'The retained R4 helper bytes drifted before child handoff.'
    Assert-Condition ([UInt64]$R4NativeBytes.Length -eq $FrozenR4NativeSize) 'The retained R4 native DLL bytes drifted before child handoff.'
    Assert-Condition ((ConvertTo-UpperSha256 $AuditBytes) -ceq $FrozenR4AuditSha256) 'The retained R4 audit hash drifted before child handoff.'
    Assert-Condition ((ConvertTo-UpperSha256 $HelperBytes) -ceq $FrozenR4StorageHelperSha256) 'The retained R4 helper hash drifted before child handoff.'
    Assert-Condition ((ConvertTo-UpperSha256 $R4NativeBytes) -ceq $FrozenR4NativeSha256) 'The retained R4 native DLL hash drifted before child handoff.'
    Assert-Condition ($null -ne $ExecutionBundle.RuntimeBarrierHandle -and -not $ExecutionBundle.RuntimeBarrierHandle.IsClosed) 'The retained System32 Windows PowerShell barrier is unavailable.'
    $RuntimeBeforeStart = [Mrie.Phase3BR4R.Native]::InspectFile($ExecutionBundle.RuntimeBarrierHandle)
    Assert-FileIdentityEqual $ExecutionBundle.RuntimeEvidence $RuntimeBeforeStart 'Retained System32 Windows PowerShell runtime'

    $Envelope = [ordered]@{
        schema = 'mrie.phase3b.dropbox-remediation.r4-handoff.v1'
        attempt_id = $FrozenR4AttemptId
        r4_authorized = $true
        source_prevention_complete = $true
        exact_delete_complete = $true
        postcheck_absent = $true
        other_deletion = $false
        candidate_content_read = $false
        migration = $false
        cutover = $false
        target_unique_id = $ExpectedUniqueId
        target_volume_guid = $ExpectedVolumeUniqueId
        audit_source_path = $FrozenR4AuditPath
        audit_source_sha256 = $FrozenR4AuditSha256
        audit_source_size = [UInt64]$FrozenR4AuditSize
        storage_helper_sha256 = $FrozenR4StorageHelperSha256
        storage_helper_size = [UInt64]$FrozenR4StorageHelperSize
        native_assembly_path = $FrozenR4NativePath
        native_assembly_sha256 = $FrozenR4NativeSha256
        native_assembly_size = [UInt64]$FrozenR4NativeSize
        controller_source_sha256 = $ControllerSourceSha256
        controller_user_sid = [string]$ControllerToken.UserSid
        controller_authentication_id = [string]$ControllerToken.LogonLuid
        controller_integrity_rid = [int]$ControllerToken.IntegrityRid
        controller_mandatory_policy = [int]$ControllerToken.MandatoryPolicy
        controller_elevated = [bool]$ControllerToken.Elevated
        controller_elevation_type = [string]$ControllerToken.ElevationType
        controller_effective_admin = [bool]$ControllerToken.AdministratorsEnabled
        controller_destination_handle_count = [int]$ControllerDestinationHandleCount
        fixture_nonpropagation_proved = [bool]$FixtureEvidence.nonpropagation_proved
        fixture_negative_control_detected = [bool]$FixtureEvidence.negative_control_detected
        fixture_share_barriers_proved = [bool]$FixtureEvidence.share_barriers_proved
        final_reconciliation_complete = $true
        mutation_capable_source_handle_count = [int]$FinalSnapshot.mutation_capable_source_handle_count
        unknown_or_uninspectable_source_handle_count = [int]$FinalSnapshot.unknown_or_uninspectable_source_handle_count
        final_reconciliation_sha256 = [string]$FinalSnapshot.reconciliation_sha256
        restrictive_root_barrier_held_through_postcheck = $RootBarrierHeldThroughPostcheck
    }
    [byte[]]$EnvelopeBytes = [Text.Encoding]::UTF8.GetBytes(($Envelope | ConvertTo-Json -Depth 8 -Compress))
    Assert-Condition ($EnvelopeBytes.Length -gt 0 -and $EnvelopeBytes.Length -le 65536) 'The exact controller envelope has an invalid length.'

    $Bootstrap = @'
$ErrorActionPreference = 'Stop'
function Read-ExactFrameBytes {
    param([IO.Stream]$Stream, [int]$Count)
    [byte[]]$Buffer = [byte[]]::new($Count)
    [int]$Offset = 0
    while ($Offset -lt $Count) {
        [int]$Read = $Stream.Read($Buffer, $Offset, $Count - $Offset)
        if ($Read -le 0) { exit 91 }
        $Offset += $Read
    }
    return ,$Buffer
}
function Read-FrameLength {
    param([IO.Stream]$Stream)
    [byte[]]$Bytes = Read-ExactFrameBytes -Stream $Stream -Count 8
    if ([BitConverter]::IsLittleEndian) { [Array]::Reverse($Bytes) }
    return [BitConverter]::ToUInt64($Bytes, 0)
}
$Raw = [Console]::OpenStandardInput()
[UInt64]$AuditLength = Read-FrameLength $Raw
if ($AuditLength -eq 0 -or $AuditLength -gt 1048576) { exit 93 }
[byte[]]$AuditBytes = Read-ExactFrameBytes -Stream $Raw -Count ([int]$AuditLength)
[UInt64]$HelperLength = Read-FrameLength $Raw
if ($HelperLength -eq 0 -or $HelperLength -gt 262144) { exit 94 }
[byte[]]$HelperBytes = Read-ExactFrameBytes -Stream $Raw -Count ([int]$HelperLength)
[UInt64]$NativeLength = Read-FrameLength $Raw
if ($NativeLength -eq 0 -or $NativeLength -gt 524288) { exit 96 }
[byte[]]$NativeBytes = Read-ExactFrameBytes -Stream $Raw -Count ([int]$NativeLength)
[UInt64]$EnvelopeLength = Read-FrameLength $Raw
if ($EnvelopeLength -eq 0 -or $EnvelopeLength -gt 65536) { exit 95 }
[byte[]]$EnvelopeBytes = Read-ExactFrameBytes -Stream $Raw -Count ([int]$EnvelopeLength)
if ($Raw.ReadByte() -ne -1) { exit 92 }
$StrictUtf8 = [Text.UTF8Encoding]::new($false, $true)
$AuditText = $StrictUtf8.GetString($AuditBytes)
$AuditScript = [ScriptBlock]::Create($AuditText)
& $AuditScript `
    -Mode ConditionalRun `
    -ExecutedAuditBytes $AuditBytes `
    -StorageHelperBytes $HelperBytes `
    -NativeAssemblyBytes $NativeBytes `
    -ControllerEnvelopeBytes $EnvelopeBytes
'@
    [byte[]]$BootstrapBytes = [Text.Encoding]::Unicode.GetBytes($Bootstrap)
    $EncodedBootstrap = [Convert]::ToBase64String($BootstrapBytes)
    $StartInfo = [Diagnostics.ProcessStartInfo]::new()
    $StartInfo.FileName = $ExpectedWindowsPowerShellPath
    $StartInfo.Arguments = '-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand ' + $EncodedBootstrap
    $StartInfo.WorkingDirectory = 'C:\Windows\System32'
    $StartInfo.UseShellExecute = $false
    $StartInfo.CreateNoWindow = $true
    $StartInfo.RedirectStandardInput = $true
    $StartInfo.RedirectStandardOutput = $true
    $StartInfo.RedirectStandardError = $true
    $StartInfo.EnvironmentVariables.Clear()
    $SystemRootValue = 'C:\Windows'
    Assert-Condition ([IO.Directory]::Exists($SystemRootValue)) 'The exact reviewed child SystemRoot is unavailable.'
    $ReviewedChildEnvironment = [ordered]@{
        SystemRoot = $SystemRootValue
        WINDIR = $SystemRootValue
        SystemDrive = [IO.Path]::GetPathRoot($SystemRootValue).TrimEnd('\')
        COMSPEC = $SystemRootValue + '\System32\cmd.exe'
        PATH = $SystemRootValue + '\System32;' + $SystemRootValue + ';' + $SystemRootValue + '\System32\WindowsPowerShell\v1.0'
        PATHEXT = '.COM;.EXE;.BAT;.CMD'
        PSModulePath = $TrustedModuleRoot
    }
    foreach ($EnvironmentName in $ReviewedChildEnvironment.Keys) {
        $StartInfo.EnvironmentVariables.Add(
            [string]$EnvironmentName,
            [string]$ReviewedChildEnvironment[$EnvironmentName]
        )
    }
    $Child = [Diagnostics.Process]::new()
    $Child.StartInfo = $StartInfo
    $ChildStarted = $false
    try {
        Assert-Condition ($Child.Start()) 'The frozen Windows PowerShell R4 child did not start.'
        $ChildStarted = $true
        $StdoutTask = $Child.StandardOutput.ReadToEndAsync()
        $StderrTask = $Child.StandardError.ReadToEndAsync()
        $InputStream = $Child.StandardInput.BaseStream
        Write-UInt64BigEndian -Stream $InputStream -Value ([UInt64]$AuditBytes.Length)
        $InputStream.Write($AuditBytes, 0, $AuditBytes.Length)
        Write-UInt64BigEndian -Stream $InputStream -Value ([UInt64]$HelperBytes.Length)
        $InputStream.Write($HelperBytes, 0, $HelperBytes.Length)
        Write-UInt64BigEndian -Stream $InputStream -Value ([UInt64]$R4NativeBytes.Length)
        $InputStream.Write($R4NativeBytes, 0, $R4NativeBytes.Length)
        Write-UInt64BigEndian -Stream $InputStream -Value ([UInt64]$EnvelopeBytes.Length)
        $InputStream.Write($EnvelopeBytes, 0, $EnvelopeBytes.Length)
        $InputStream.Flush()
        $Child.StandardInput.Close()
        # The authorization forbids process termination. The child therefore
        # completes naturally; outer orchestration may monitor this wait.
        $Child.WaitForExit()
        $Stdout = $StdoutTask.GetAwaiter().GetResult()
        $Stderr = $StderrTask.GetAwaiter().GetResult()
        Assert-Condition ([string]::IsNullOrWhiteSpace($Stderr)) 'The fresh R4 child emitted unexpected stderr.'
        Assert-Condition (-not [string]::IsNullOrWhiteSpace($Stdout)) 'The fresh R4 child emitted no JSON result.'
        try {
            $AuditResult = $Stdout | ConvertFrom-Json -ErrorAction Stop
        }
        catch {
            throw [InvalidOperationException]::new('The fresh R4 child output was not exactly one JSON document.')
        }
        $RequiredStringScalars = [ordered]@{
            schema = 'mrie.phase3b.r4.result.v1'
            attemptId = $FrozenR4AttemptId
            executedSourceSha256 = $FrozenR4AuditSha256
            storageHelperSha256 = $FrozenR4StorageHelperSha256
            nativeAssemblySha256 = $FrozenR4NativeSha256
            nativeAssemblyFullName = $FrozenR4NativeFullName
            nativeAssemblyModuleVersionId = $FrozenR4NativeModuleVersionId
            powerShellRuntime = 'Windows PowerShell 5.1 x64 / System32'
            controllerHandoffSha256 = (ConvertTo-UpperSha256 $EnvelopeBytes)
        }
        foreach ($PropertyName in $RequiredStringScalars.Keys) {
            $Property = $AuditResult.PSObject.Properties[[string]$PropertyName]
            Assert-Condition ($null -ne $Property) "The fresh R4 child omitted mandatory scalar $PropertyName."
            Assert-Condition ($Property.Value -is [string]) "The fresh R4 child property $PropertyName is not an exact string scalar."
            Assert-Condition ([string]$Property.Value -ceq [string]$RequiredStringScalars[$PropertyName]) "The fresh R4 child property $PropertyName drifted."
        }
        foreach ($PropertyName in @('executedSourceSha256', 'storageHelperSha256', 'nativeAssemblySha256', 'controllerHandoffSha256')) {
            Assert-Condition ([string]$AuditResult.$PropertyName -cmatch '^[A-F0-9]{64}$') "The fresh R4 child property $PropertyName is not uppercase SHA-256."
        }
        $RequiredByteScalars = [ordered]@{
            executedSourceBytes = [UInt64]$FrozenR4AuditSize
            storageHelperBytes = [UInt64]$FrozenR4StorageHelperSize
            nativeAssemblyBytes = [UInt64]$FrozenR4NativeSize
        }
        foreach ($PropertyName in $RequiredByteScalars.Keys) {
            $Property = $AuditResult.PSObject.Properties[[string]$PropertyName]
            Assert-Condition ($null -ne $Property) "The fresh R4 child omitted mandatory scalar $PropertyName."
            Assert-Condition (
                $Property.Value -is [int] -or
                $Property.Value -is [long] -or
                $Property.Value -is [UInt32] -or
                $Property.Value -is [UInt64]
            ) "The fresh R4 child property $PropertyName is not an exact integral scalar."
            Assert-Condition ([UInt64]$Property.Value -eq [UInt64]$RequiredByteScalars[$PropertyName]) "The fresh R4 child property $PropertyName drifted."
        }
        $DispositionProperty = $AuditResult.PSObject.Properties['disposition']
        Assert-Condition ($null -ne $DispositionProperty -and $DispositionProperty.Value -is [string]) 'The fresh R4 child disposition is not a mandatory string scalar.'
        $ExpectedExitCode = switch ([string]$DispositionProperty.Value) {
            'READY_FOR_R5_DECISION' { 0 }
            'NOT_READY' { 2 }
            'DATA_INSUFFICIENT' { 3 }
            default { throw [InvalidOperationException]::new('The fresh R4 child returned an invalid disposition.') }
        }
        Assert-Condition ($Child.ExitCode -eq $ExpectedExitCode) 'The fresh R4 child exit code did not match its disposition.'
        [ordered]@{
            audit_source_sha256 = $FrozenR4AuditSha256
            audit_size_bytes = [UInt64]$AuditBytes.Length
            storage_helper_sha256 = $FrozenR4StorageHelperSha256
            storage_helper_size_bytes = [UInt64]$HelperBytes.Length
            native_assembly_sha256 = $FrozenR4NativeSha256
            native_assembly_size_bytes = [UInt64]$R4NativeBytes.Length
            attempt_id = $FrozenR4AttemptId
            controller_envelope_sha256 = ConvertTo-UpperSha256 $EnvelopeBytes
            child_exit_code = [int]$Child.ExitCode
            result = $AuditResult
        }
    }
    finally {
        $Child.Dispose()
        if ($null -ne $ExecutionBundle.RuntimeBarrierHandle) {
            $ExecutionBundle.RuntimeBarrierHandle.Dispose()
            $ExecutionBundle.RuntimeBarrierHandle = $null
        }
        $script:R4RuntimeBarrierHandle = $null
    }
}

function Invoke-IntegratedRun {
    Assert-Condition ($null -ne $State.execution_host) 'The controller-start exact-host gate did not complete.'
    Assert-Condition ($null -ne $State.controller_native) 'The controller-start native-assembly gate did not complete.'
    Assert-Condition ($null -ne $State.controller_start_attestation) 'The authenticated controller-start frame was not emitted.'
    $State.trusted_powershell_runtime = Initialize-TrustedPowerShellRuntime
    $ControllerToken = Assert-CurrentExecutionToken
    $State.controller = [ordered]@{
        source_sha256 = $ControllerSourceSha256
        user_sid = [string]$ControllerToken.UserSid
        authentication_id = [string]$ControllerToken.LogonLuid
        integrity_rid = [int]$ControllerToken.IntegrityRid
        mandatory_policy = [int]$ControllerToken.MandatoryPolicy
        elevated = [bool]$ControllerToken.Elevated
        elevation_type = [string]$ControllerToken.ElevationType
        effective_admin = [bool]$ControllerToken.AdministratorsEnabled
    }
    $State.controller_elevation_type = [string]$ControllerToken.ElevationType

    $State.stage = 'R4_SOURCE_AND_RUNTIME_PREBINDING'
    $ExecutionBundle = Get-FrozenR4ExecutionBundle
    $script:R4RuntimeBarrierHandle = $ExecutionBundle.RuntimeBarrierHandle
    $State.r4_prebinding = [ordered]@{
        audit_source_path = $FrozenR4AuditPath
        audit_source_sha256 = [string]$ExecutionBundle.AuditHash
        audit_source_size = [UInt64]$ExecutionBundle.AuditBytes.Length
        audit_source_handle_binding = $ExecutionBundle.AuditEvidence
        storage_helper_path = $FrozenR4StorageHelperPath
        storage_helper_sha256 = [string]$ExecutionBundle.HelperHash
        storage_helper_size = [UInt64]$ExecutionBundle.HelperBytes.Length
        storage_helper_handle_binding = $ExecutionBundle.HelperEvidence
        native_assembly_path = $FrozenR4NativePath
        native_assembly_sha256 = [string]$ExecutionBundle.R4NativeHash
        native_assembly_size = [UInt64]$ExecutionBundle.R4NativeBytes.Length
        native_assembly_full_name = $FrozenR4NativeFullName
        native_assembly_module_version_id = $FrozenR4NativeModuleVersionId
        native_assembly_handle_binding = $ExecutionBundle.R4NativeEvidence
        authoritative_root_handle_binding = $ExecutionBundle.AuthoritativeRootEvidence
        scripts_parent_handle_binding = $ExecutionBundle.ScriptsEvidence
        child_runtime = Convert-FileEvidence $ExecutionBundle.RuntimeEvidence
        retained_before_fixture_and_live_mutation = $true
    }

    # This fixture is an inseparable first phase of the single Run.  No public
    # mode exists that can execute it independently or replay it.
    $State.stage = 'FIXTURE'
    $Fixture = Invoke-NonPropagationFixture
    Assert-Condition ([bool]$Fixture.cleaned) 'The exact disposable fixture was not cleaned.'
    Assert-Condition ([bool]$Fixture.nonpropagation_proved) 'The positive NTFS non-propagation fixture failed.'
    Assert-Condition ([bool]$Fixture.negative_control_detected) 'The independent propagation control failed.'
    Assert-Condition ([bool]$Fixture.share_barriers_proved) 'The restrictive-share fixture failed.'
    $State.fixture = $Fixture

    $State.stage = 'LIVE_BINDING_AND_BARRIERS'
    $BindingBefore = Resolve-ExactProvisionedBinding
    $State.storage_binding = [ordered]@{
        disk = Get-DiskSummary $BindingBefore.Disk
        data_partition_guid = [string]$BindingBefore.DataPartition.Guid
        volume_unique_id = [string]$BindingBefore.Volume.UniqueId
        volume_object_id = [string]$BindingBefore.Volume.ObjectId
    }

    $script:RootHandle = [Mrie.Phase3BR4R.Native]::OpenNoFollow($ExpectedVolumeUniqueId, $RootBarrierDesiredAccessRun, $RestrictiveShareMode)
    $script:TargetHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($script:RootHandle, $TargetName, $TargetBarrierDesiredAccess, $RestrictiveShareMode, $false)
    $script:CandidateHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($script:RootHandle, $CandidateName, $MetadataDesiredAccess, $RestrictiveShareMode, $true)
    $script:MarkerHandle = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($script:CandidateHandle, $MarkerName, $MetadataDesiredAccess, $RestrictiveShareMode, $false)
    $State.restrictive_handles = [ordered]@{
        root_desired_access = ('0x{0:X8}' -f $RootBarrierDesiredAccessRun)
        root_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
        target_desired_access = ('0x{0:X8}' -f $TargetBarrierDesiredAccess)
        target_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
        candidate_desired_access = ('0x{0:X8}' -f $MetadataDesiredAccess)
        candidate_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
        marker_desired_access = ('0x{0:X8}' -f $MetadataDesiredAccess)
        marker_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
    }

    $RootFileBefore = [Mrie.Phase3BR4R.Native]::InspectFile($script:RootHandle)
    Assert-Condition ([string]$RootFileBefore.FinalPath -ieq $ExpectedVolumeUniqueId) 'The root handle resolved away from the frozen volume GUID.'
    Assert-Condition ([bool]$RootFileBefore.IsDirectory -and [UInt32]$RootFileBefore.ReparseTag -eq 0) 'The frozen volume root is not a non-reparse directory.'
    $TargetFileBefore = [Mrie.Phase3BR4R.Native]::InspectFile($script:TargetHandle)
    Assert-TargetEvidence $TargetFileBefore
    $CandidateFileBefore = [Mrie.Phase3BR4R.Native]::InspectFile($script:CandidateHandle)
    Assert-Condition ([string]$CandidateFileBefore.FinalPath -ieq $CandidatePath) 'The candidate root final path drifted.'
    Assert-Condition ([bool]$CandidateFileBefore.IsDirectory -and [UInt32]$CandidateFileBefore.ReparseTag -eq 0) 'The candidate root is not a non-reparse directory.'
    $MarkerFileBefore = [Mrie.Phase3BR4R.Native]::InspectFile($script:MarkerHandle)
    Assert-Condition ([string]$MarkerFileBefore.FinalPath -ieq $MarkerPath) 'The marker final path drifted.'
    Assert-Condition (-not [bool]$MarkerFileBefore.IsDirectory -and [UInt32]$MarkerFileBefore.ReparseTag -eq 0) 'The marker is not a non-reparse file.'
    Assert-Condition ([Int64]$MarkerFileBefore.Length -eq $ExpectedMarkerLength -and [UInt32]$MarkerFileBefore.LinkCount -eq 1) 'The marker length or link count drifted.'

    $RootSecurityBefore = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:RootHandle)
    $TargetSecurityBefore = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:TargetHandle)
    $CandidateSecurityBefore = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:CandidateHandle)
    $MarkerSecurityBefore = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:MarkerHandle)
    Assert-TreeFullControlSecurity $RootSecurityBefore 'Volume root before state'
    Assert-TreeFullControlSecurity $CandidateSecurityBefore 'Protected candidate root'
    Assert-Condition ([string]$RootSecurityBefore.OwnerSid -ceq $ExpectedCustodianSid) 'The volume-root owner is not the frozen Custodian.'
    Assert-Condition ([string]$CandidateSecurityBefore.OwnerSid -ceq $ExpectedCustodianSid) 'The candidate-root owner is not the frozen Custodian.'
    Assert-Condition ([string]$TargetSecurityBefore.OwnerSid -ceq $ExpectedCustodianSid) 'The exact target owner is not the frozen Custodian.'

    $RootEntriesBefore = @(Get-ImmediateRootEntries -RootHandle $script:RootHandle)
    Assert-RootEntrySet `
        -Entries $RootEntriesBefore `
        -Phase Before `
        -ExpectedCandidateFileId ([string]$CandidateFileBefore.FileIdHex) `
        -ExpectedTargetFileId ([string]$TargetFileBefore.FileIdHex)
    $CandidateMetadataHandleBefore = $null
    try {
        $CandidateMetadataHandleBefore = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($script:RootHandle, $CandidateName, $MetadataDesiredAccess, $MetadataShareMode, $true)
        $CandidateMetadataFileBefore = [Mrie.Phase3BR4R.Native]::InspectFile($CandidateMetadataHandleBefore)
        Assert-FileIdentityEqual $CandidateFileBefore $CandidateMetadataFileBefore 'Candidate relative metadata-open precheck'
        $CandidateParentEntryBefore = @($RootEntriesBefore | Where-Object { [string]$_.name -ceq $CandidateName })
        Assert-Condition ($CandidateParentEntryBefore.Count -eq 1) 'The candidate relative metadata-open parent entry is ambiguous.'
        Assert-Condition ([string]$CandidateParentEntryBefore[0].file_id -ceq [string]$CandidateMetadataFileBefore.FileIdHex) 'The candidate relative metadata-open did not bind the retained parent entry.'
        Assert-Condition ([string]$CandidateParentEntryBefore[0].reparse_tag -ceq '0x00000000') 'The candidate relative metadata-open parent entry is a reparse point.'
    }
    finally {
        if ($null -ne $CandidateMetadataHandleBefore) { $CandidateMetadataHandleBefore.Dispose() }
    }
    foreach ($ErrorCode in @(
        [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($ExpectedVolumeUniqueId, [UInt32]0x00000002, $MetadataShareMode),
        [Mrie.Phase3BR4R.Native]::TryOpenErrorCode($ExpectedVolumeUniqueId, [UInt32]0x00000004, $MetadataShareMode),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:RootHandle, $CandidateName, [UInt32]0x00000002, $MetadataShareMode, $true),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:RootHandle, $CandidateName, [UInt32]0x00000004, $MetadataShareMode, $true),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:RootHandle, $TargetName, [UInt32]0x00000002, $MetadataShareMode, $false),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:RootHandle, $TargetName, [UInt32]0x00010000, $MetadataShareMode, $false),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:CandidateHandle, $MarkerName, [UInt32]0x00000002, $MetadataShareMode, $false),
        [Mrie.Phase3BR4R.Native]::TryOpenRelativeErrorCode($script:CandidateHandle, $MarkerName, [UInt32]0x00010000, $MetadataShareMode, $false)
    )) {
        Assert-Condition ($ErrorCode -eq 32) 'A live restrictive-share challenge did not return ERROR_SHARING_VIOLATION (32).'
    }

    $BindingFinal = Resolve-ExactProvisionedBinding
    Assert-BindingsEqual $BindingBefore $BindingFinal
    $RootFileBarrier = [Mrie.Phase3BR4R.Native]::InspectFile($script:RootHandle)
    $TargetFileBarrier = [Mrie.Phase3BR4R.Native]::InspectFile($script:TargetHandle)
    $CandidateFileBarrier = [Mrie.Phase3BR4R.Native]::InspectFile($script:CandidateHandle)
    $MarkerFileBarrier = [Mrie.Phase3BR4R.Native]::InspectFile($script:MarkerHandle)
    Assert-FileIdentityEqual $RootFileBefore $RootFileBarrier 'Volume root pre-mutation barrier'
    Assert-FileIdentityEqual $TargetFileBefore $TargetFileBarrier 'Exact target pre-mutation barrier'
    Assert-FileIdentityEqual $CandidateFileBefore $CandidateFileBarrier 'Candidate root pre-mutation barrier'
    Assert-FileIdentityEqual $MarkerFileBefore $MarkerFileBarrier 'Marker pre-mutation barrier'
    $ProtectedIdentityLabels = [string[]]@('volume_root', 'candidate_root', 'target', 'marker')
    $ProtectedFileIdentities = [Mrie.Phase3BR4R.FileEvidence[]]@(
        $RootFileBarrier,
        $CandidateFileBarrier,
        $TargetFileBarrier,
        $MarkerFileBarrier
    )
    $FileObjectTypeIndex = [UInt32]$Fixture.file_object_type_index

    $State.stage = 'SOURCE_RECONCILIATION_BEFORE_DACL'
    $SourceBefore = Get-SourceSnapshot `
        -RestrictiveBarriersHeld $true `
        -ProtectedFileIdentities $ProtectedFileIdentities `
        -ProtectedIdentityLabels $ProtectedIdentityLabels `
        -FileObjectTypeIndex $FileObjectTypeIndex
    $State.source_before = $SourceBefore
    Assert-SourceSnapshotReady $SourceBefore

    # No query, fallback, or unrelated mutation is inserted between this final
    # reconciliation and the one DACL-only handle-bound operation.
    $State.stage = 'SET_EXACT_ROOT_DACL'
    $State.dacl_mutation_attempted = $true
    $State.mutation_attempted = $true
    $State.mutation_attempts.Add('SET_EXACT_ROOT_DACL')
    [Mrie.Phase3BR4R.Native]::SetRootPreventionDacl($script:RootHandle, $ExpectedCustodianSid)
    $State.dacl_mutation_completed = $true
    $State.mutations_completed.Add('SET_EXACT_ROOT_DACL')

    $RootFileAfterDacl = [Mrie.Phase3BR4R.Native]::InspectFile($script:RootHandle)
    $RootSecurityAfterDacl = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:RootHandle)
    $CandidateFileAfterDacl = [Mrie.Phase3BR4R.Native]::InspectFile($script:CandidateHandle)
    $CandidateSecurityAfterDacl = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:CandidateHandle)
    $MarkerFileAfterDacl = [Mrie.Phase3BR4R.Native]::InspectFile($script:MarkerHandle)
    $MarkerSecurityAfterDacl = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:MarkerHandle)
    Assert-FileIdentityEqual $RootFileBefore $RootFileAfterDacl 'Volume root after DACL'
    Assert-Condition ([string]$RootSecurityAfterDacl.OwnerSid -ceq [string]$RootSecurityBefore.OwnerSid) 'The DACL-only operation changed the volume-root owner.'
    Assert-Condition ([string]$RootSecurityAfterDacl.GroupSid -ceq [string]$RootSecurityBefore.GroupSid) 'The DACL-only operation changed the volume-root primary group.'
    Assert-PreventionRootSecurity $RootSecurityAfterDacl
    Assert-FileIdentityEqual $CandidateFileBefore $CandidateFileAfterDacl 'Protected candidate root after DACL'
    Assert-SecurityEqual $CandidateSecurityBefore $CandidateSecurityAfterDacl 'Protected candidate root after DACL'
    Assert-FileIdentityEqual $MarkerFileBefore $MarkerFileAfterDacl 'Marker after DACL'
    Assert-SecurityEqual $MarkerSecurityBefore $MarkerSecurityAfterDacl 'Marker after DACL'
    $CandidateMetadataHandleAfter = $null
    try {
        $CandidateMetadataHandleAfter = [Mrie.Phase3BR4R.Native]::OpenRelativeNoFollow($script:RootHandle, $CandidateName, $MetadataDesiredAccess, $MetadataShareMode, $true)
        $CandidateMetadataFileAfter = [Mrie.Phase3BR4R.Native]::InspectFile($CandidateMetadataHandleAfter)
        Assert-FileIdentityEqual $CandidateMetadataFileBefore $CandidateMetadataFileAfter 'Candidate relative metadata-open after parent DACL'
        $RootEntriesAfterDacl = @(Get-ImmediateRootEntries -RootHandle $script:RootHandle)
        $CandidateParentEntryAfter = @($RootEntriesAfterDacl | Where-Object { [string]$_.name -ceq $CandidateName })
        Assert-Condition ($CandidateParentEntryAfter.Count -eq 1) 'The candidate relative metadata-open parent entry became ambiguous after the parent DACL operation.'
        Assert-Condition ([string]$CandidateParentEntryAfter[0].file_id -ceq [string]$CandidateMetadataFileAfter.FileIdHex) 'The candidate relative metadata-open no longer binds the retained parent entry after the parent DACL operation.'
        Assert-Condition ([string]$CandidateParentEntryAfter[0].reparse_tag -ceq '0x00000000') 'The candidate relative metadata-open parent entry became a reparse point after the parent DACL operation.'
    }
    finally {
        if ($null -ne $CandidateMetadataHandleAfter) { $CandidateMetadataHandleAfter.Dispose() }
    }

    $State.root_security = [ordered]@{
        before = Convert-SecurityEvidence $RootSecurityBefore
        after = Convert-SecurityEvidence $RootSecurityAfterDacl
        dacl_security_information_only = $true
        sacl_read_or_hashed = $false
    }
    $State.candidate_security_unchanged = $true

    $State.stage = 'SOURCE_RECONCILIATION_AFTER_DACL'
    $SourceAfter = Get-SourceSnapshot `
        -RestrictiveBarriersHeld $true `
        -ProtectedFileIdentities $ProtectedFileIdentities `
        -ProtectedIdentityLabels $ProtectedIdentityLabels `
        -FileObjectTypeIndex $FileObjectTypeIndex
    $State.source_after = $SourceAfter
    Assert-SourceSnapshotReady $SourceAfter
    Assert-SourceSnapshotsEqual $SourceBefore $SourceAfter
    $State.final_reconciliation_complete = $true
    $State.final_reconciliation_sha256 = [string]$SourceAfter.reconciliation_sha256
    $State.mutation_capable_source_handle_count = [int]$SourceAfter.mutation_capable_source_handle_count
    $State.unknown_or_uninspectable_source_handle_count = [int]$SourceAfter.unknown_or_uninspectable_source_handle_count

    $TargetFileFinal = [Mrie.Phase3BR4R.Native]::InspectFile($script:TargetHandle)
    $TargetSecurityFinal = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:TargetHandle)
    Assert-TargetEvidence $TargetFileFinal
    Assert-FileIdentityEqual $TargetFileBefore $TargetFileFinal 'Exact target immediately before deletion'
    Assert-SecurityEqual $TargetSecurityBefore $TargetSecurityFinal 'Exact target immediately before deletion'
    $RootEntriesBeforeDelete = @(Get-ImmediateRootEntries -RootHandle $script:RootHandle)
    Assert-RootEntrySet `
        -Entries $RootEntriesBeforeDelete `
        -Phase Before `
        -ExpectedCandidateFileId ([string]$CandidateFileBefore.FileIdHex) `
        -ExpectedTargetFileId ([string]$TargetFileBefore.FileIdHex)
    Assert-Condition (-not [Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:RootHandle, [UInt32]0x00000002)) 'The ordinary Custodian token can still create a top-level file.'
    Assert-Condition (-not [Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:RootHandle, [UInt32]0x00000004)) 'The ordinary Custodian token can still create a top-level directory.'
    Assert-Condition (-not [Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:RootHandle, [UInt32]0x00000040)) 'The ordinary Custodian token still has FILE_DELETE_CHILD at the root.'
    Assert-Condition ([Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:CandidateHandle, $MetadataDesiredAccess)) 'The ordinary Custodian token lost candidate metadata access.'

    $State.stage = 'DELETE_EXACT_RETAINED_TARGET'
    $State.mutation_attempts.Add('DELETE_EXACT_RETAINED_TARGET')
    [Mrie.Phase3BR4R.Native]::SetDeleteDisposition($script:TargetHandle)
    $script:TargetHandle.Dispose()
    $script:TargetHandle = $null
    [int]$TargetEntryCountAfterDelete = 0
    foreach ($Entry in @([Mrie.Phase3BR4R.Native]::EnumerateDirectory($script:RootHandle))) {
        if ([string]$Entry.Name -ceq $TargetName) { $TargetEntryCountAfterDelete++ }
    }
    Assert-Condition ($TargetEntryCountAfterDelete -eq 0) 'The exact target remained in the retained volume-root namespace after deletion.'
    $State.delete_mutation_completed = $true
    $State.mutations_completed.Add('DELETE_EXACT_RETAINED_TARGET')

    $State.stage = 'REMEDIATION_POSTCHECK'
    $RootEntriesAfter = @(Get-ImmediateRootEntries -RootHandle $script:RootHandle)
    Assert-RootEntrySet `
        -Entries $RootEntriesAfter `
        -Phase After `
        -ExpectedCandidateFileId ([string]$CandidateFileBefore.FileIdHex)
    $RootFilePostcheck = [Mrie.Phase3BR4R.Native]::InspectFile($script:RootHandle)
    $RootSecurityPostcheck = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:RootHandle)
    $CandidateFilePostcheck = [Mrie.Phase3BR4R.Native]::InspectFile($script:CandidateHandle)
    $CandidateSecurityPostcheck = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:CandidateHandle)
    $MarkerFilePostcheck = [Mrie.Phase3BR4R.Native]::InspectFile($script:MarkerHandle)
    $MarkerSecurityPostcheck = [Mrie.Phase3BR4R.Native]::InspectSecurity($script:MarkerHandle)
    Assert-FileIdentityEqual $RootFileBefore $RootFilePostcheck 'Volume root postcheck'
    Assert-PreventionRootSecurity $RootSecurityPostcheck
    Assert-Condition ([string]$RootSecurityPostcheck.ObservableHashSha256 -ceq [string]$RootSecurityAfterDacl.ObservableHashSha256) 'The prevention root security drifted during postcheck.'
    Assert-FileIdentityEqual $CandidateFileBefore $CandidateFilePostcheck 'Candidate root postcheck'
    Assert-SecurityEqual $CandidateSecurityBefore $CandidateSecurityPostcheck 'Candidate root postcheck'
    Assert-FileIdentityEqual $MarkerFileBefore $MarkerFilePostcheck 'Marker postcheck'
    Assert-SecurityEqual $MarkerSecurityBefore $MarkerSecurityPostcheck 'Marker postcheck'
    Assert-Condition (-not [Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:RootHandle, [UInt32]0x00000002)) 'The postcheck token can create a top-level file.'
    Assert-Condition (-not [Mrie.Phase3BR4R.Native]::HasCurrentAccess($script:RootHandle, [UInt32]0x00000004)) 'The postcheck token can create a top-level directory.'
    $State.restrictive_root_barrier_held_through_postcheck = $true
    $State.postcheck = [ordered]@{
        target_absent = $true
        root_entries = $RootEntriesAfter
        candidate_identity_unchanged = $true
        marker_identity_unchanged = $true
        root_prevention_dacl_exact = $true
        current_token_top_level_create_denied = $true
        root_barrier_held = $true
    }

    # The retained handles govern the exact remediation through its final
    # postcheck, then all controller-held destination handles are closed before
    # the independent R4 child begins its own read-only observation.
    $script:MarkerHandle.Dispose()
    $script:MarkerHandle = $null
    $script:CandidateHandle.Dispose()
    $script:CandidateHandle = $null
    $script:RootHandle.Dispose()
    $script:RootHandle = $null
    $ControllerDestinationHandleCount = @(
        $script:MarkerHandle,
        $script:CandidateHandle,
        $script:TargetHandle,
        $script:RootHandle
    ).Where({ $null -ne $_ }).Count
    Assert-Condition ($ControllerDestinationHandleCount -eq 0) 'A controller destination handle remains after the pre-R4 close gate.'
    $State.controller_destination_handles_closed_before_r4 = $true
    $State.controller_destination_handle_count_before_r4 = [int]$ControllerDestinationHandleCount

    $State.stage = 'CONDITIONAL_FRESH_R4'
    $State.fresh_r4 = Invoke-FrozenConditionalR4Audit `
        -ExecutionBundle $ExecutionBundle `
        -ControllerToken $ControllerToken `
        -FixtureEvidence $Fixture `
        -FinalSnapshot $SourceAfter `
        -RootBarrierHeldThroughPostcheck $true `
        -ControllerDestinationHandleCount $ControllerDestinationHandleCount
    $State.status = 'COMPLETE'
    $State.stage = 'COMPLETE'
    return [string]$State.fresh_r4.result.disposition
}

if ($DefineOnly) { return }

if ($Mode -ceq 'Validate') {
    $ControllerNative = Initialize-NativeInterop
    $ExpectedDescriptor = [Mrie.Phase3BR4R.Native]::ExpectedRootSecurity($ExpectedCustodianSid)
    Assert-PreventionRootSecurity $ExpectedDescriptor
    [ordered]@{
        schema = 'mrie.phase3b.dropbox-remediation.controller-validation.v1'
        status = 'PASS'
        mode = 'NON_MUTATING_VALIDATE'
        live_storage_query = $false
        source_query = $false
        fixture_created = $false
        mutation = $false
        controller_native = $ControllerNative
        expected_root_dacl = Convert-SecurityEvidence $ExpectedDescriptor
    } | ConvertTo-Json -Depth 8 -Compress
    return
}

$State = [ordered]@{
    schema = 'mrie.phase3b.dropbox-remediation.integrated-result.v1'
    attempt_id = $FrozenR4AttemptId
    mode = $Mode
    started_at_utc = [DateTime]::UtcNow.ToString('o')
    completed_at_utc = $null
    status = 'RUNNING'
    stage = 'START'
    execution_host = $null
    trusted_powershell_runtime = $null
    controller_native = $null
    controller_start_attestation = $null
    launcher_source_sha256 = $null
    controller = $null
    controller_elevation_type = $null
    r4_prebinding = $null
    fixture = $null
    storage_binding = $null
    restrictive_handles = $null
    source_before = $null
    source_after = $null
    root_security = $null
    candidate_security_unchanged = $false
    mutation_attempted = $false
    mutation_attempts = [Collections.Generic.List[string]]::new()
    mutations_completed = [Collections.Generic.List[string]]::new()
    dacl_mutation_attempted = $false
    dacl_mutation_completed = $false
    delete_mutation_completed = $false
    final_reconciliation_complete = $false
    final_reconciliation_sha256 = $null
    mutation_capable_source_handle_count = $null
    unknown_or_uninspectable_source_handle_count = $null
    restrictive_root_barrier_held_through_postcheck = $false
    controller_destination_handles_closed_before_r4 = $false
    controller_destination_handle_count_before_r4 = $null
    postcheck = $null
    fresh_r4 = $null
    runtime_result_path = $null
    runtime_result_absent_before_reservation = $false
    runtime_result_reserved = $false
    runtime_result_handle_binding = $null
    scope = [ordered]@{
        only_deletion_target = $TargetPath
        target_content_read = $false
        candidate_content_read_by_controller = $false
        other_deletion = $false
        network = $false
        elevation = $false
        process_or_service_control = $false
        migration = $false
        cutover = $false
    }
    error = $null
}
$script:RootHandle = $null
$script:TargetHandle = $null
$script:CandidateHandle = $null
$script:MarkerHandle = $null
$script:R4RuntimeBarrierHandle = $null
$RuntimeResultStream = $null
$RuntimeResultFileHandle = $null
$RuntimeResultReportsHandle = $null
$RuntimeResultRootHandle = $null
$RuntimeResultCreatedEvidence = $null
$RuntimeResultReportsEvidence = $null
$RuntimeResultRootEvidence = $null
$RuntimeResultName = $null
$ExitCode = 0
try {
    $State.execution_host = Assert-ExactExecutionHost
    Assert-Condition ($LauncherSourceSha256 -cmatch '^[A-F0-9]{64}$') 'Run requires the one-read launcher to inject its exact uppercase SHA-256.'
    Assert-Condition ($ControllerSourceSha256 -cmatch '^[A-F0-9]{64}$') 'Run requires the one-read launcher to inject the exact uppercase controller SHA-256.'
    Assert-Condition ($null -ne $StartupAttestationKey -and $StartupAttestationKey.Length -eq 32) 'Run requires an exact 32-byte startup-attestation key.'
    Assert-Condition ($null -ne $StartupAttestationNonce -and $StartupAttestationNonce.Length -eq 32) 'Run requires an exact 32-byte startup-attestation nonce.'
    $State.launcher_source_sha256 = $LauncherSourceSha256
    $State.controller_native = Initialize-NativeInterop -RequirePreloaded
    try {
        $State.controller_start_attestation = Write-ControllerStartAttestation `
            -LauncherSha256 $LauncherSourceSha256 `
            -ControllerSha256 $ControllerSourceSha256 `
            -Key $StartupAttestationKey `
            -Nonce $StartupAttestationNonce
    }
    finally {
        [Array]::Clear($StartupAttestationKey, 0, $StartupAttestationKey.Length)
    }
    Assert-Condition ($FrozenR4AttemptId -cmatch '^[a-f0-9]{32}$') 'The integrated attempt ID must be frozen before result reservation.'
    $RuntimeResultName = 'phase3b_r4_root_residue_remediation_' + $FrozenR4AttemptId + '_runtime_result.json'
    $RuntimeResultPath = $AuthoritativeRoot + '\reports\' + $RuntimeResultName
    Assert-Condition ([IO.Path]::GetFullPath($RuntimeResultPath) -ceq $RuntimeResultPath) 'The runtime-result path is not exact and absolute.'
    Assert-Condition ([IO.Path]::GetDirectoryName($RuntimeResultPath) -ceq ($AuthoritativeRoot + '\reports')) 'The runtime-result path escaped the exact reports directory.'
    $RuntimeResultReservation = New-RuntimeResultReservation -Name $RuntimeResultName
    $RuntimeResultStream = $RuntimeResultReservation.Stream
    $RuntimeResultFileHandle = $RuntimeResultReservation.FileHandle
    $RuntimeResultReportsHandle = $RuntimeResultReservation.ReportsHandle
    $RuntimeResultRootHandle = $RuntimeResultReservation.RootHandle
    $RuntimeResultCreatedEvidence = $RuntimeResultReservation.FileEvidence
    $RuntimeResultReportsEvidence = $RuntimeResultReservation.ReportsEvidence
    $RuntimeResultRootEvidence = $RuntimeResultReservation.RootEvidence
    $State.runtime_result_path = $RuntimeResultPath
    $State.runtime_result_absent_before_reservation = $true
    $State.runtime_result_reserved = $true
    $State.runtime_result_handle_binding = [ordered]@{
        created_relative_to_retained_reports_parent = $true
        atomic_fail_if_exists = $true
        restrictive_share_mode = ('0x{0:X8}' -f $RestrictiveShareMode)
        root = Convert-FileEvidence $RuntimeResultRootEvidence
        reports = Convert-FileEvidence $RuntimeResultReportsEvidence
        file = Convert-FileEvidence $RuntimeResultCreatedEvidence
    }
    $Disposition = Invoke-IntegratedRun
    $ExitCode = switch ($Disposition) {
        'READY_FOR_R5_DECISION' { 0 }
        'NOT_READY' { 2 }
        'DATA_INSUFFICIENT' { 3 }
        default { 3 }
    }
}
catch {
    $State.error = [ordered]@{
        type = [string]$_.Exception.GetType().FullName
        message = [string]$_.Exception.Message
    }
    if ([bool]$State.delete_mutation_completed) {
        $State.status = 'REMEDIATION_COMPLETE_AUDIT_OR_EVIDENCE_FAILURE'
    }
    elseif ([bool]$State.dacl_mutation_completed) {
        $State.status = 'PARTIAL_MUTATION_REQUIRES_REVIEW'
    }
    elseif ([bool]$State.dacl_mutation_attempted) {
        $State.status = 'MUTATION_RESULT_UNKNOWN_REQUIRES_REVIEW'
    }
    else {
        $State.status = 'STOPPED_FAIL_CLOSED_BEFORE_LIVE_MUTATION'
    }
    $ExitCode = 3
}
finally {
    try {
        foreach ($HandleName in @('MarkerHandle', 'CandidateHandle', 'TargetHandle', 'RootHandle')) {
            $Handle = Get-Variable -Scope Script -Name $HandleName -ValueOnly -ErrorAction SilentlyContinue
            if ($null -ne $Handle) {
                try { $Handle.Dispose() } catch { }
                Set-Variable -Scope Script -Name $HandleName -Value $null
            }
        }
        if ($null -ne $script:R4RuntimeBarrierHandle) {
            try { $script:R4RuntimeBarrierHandle.Dispose() } catch { }
            $script:R4RuntimeBarrierHandle = $null
        }
        $State.completed_at_utc = [DateTime]::UtcNow.ToString('o')
        $FinalJson = $State | ConvertTo-Json -Depth 18 -Compress
        if ($null -ne $RuntimeResultStream) {
            [byte[]]$FinalJsonBytes = [Text.Encoding]::UTF8.GetBytes($FinalJson)
            $RuntimeResultStream.Write($FinalJsonBytes, 0, $FinalJsonBytes.Length)
            $RuntimeResultStream.Flush($true)
            Assert-Condition ([Int64]$RuntimeResultStream.Length -eq [Int64]$FinalJsonBytes.Length) 'The flushed runtime-result byte size did not match the final JSON.'
            $RuntimeResultStream.Position = 0
            [byte[]]$PersistedResultBytes = [byte[]]::new($FinalJsonBytes.Length)
            [int]$ReadOffset = 0
            while ($ReadOffset -lt $PersistedResultBytes.Length) {
                $ReadCount = $RuntimeResultStream.Read(
                    $PersistedResultBytes,
                    $ReadOffset,
                    $PersistedResultBytes.Length - $ReadOffset
                )
                Assert-Condition ($ReadCount -gt 0) 'The flushed runtime result ended before its expected byte size.'
                $ReadOffset += $ReadCount
            }
            Assert-Condition ($RuntimeResultStream.ReadByte() -eq -1) 'The flushed runtime result exceeded its expected byte size.'
            Assert-Condition (
                (ConvertTo-UpperSha256 $PersistedResultBytes) -ceq
                (ConvertTo-UpperSha256 $FinalJsonBytes)
            ) 'The flushed runtime-result SHA-256 did not match the final JSON.'

            $RuntimeResultAfter = [Mrie.Phase3BR4R.Native]::InspectFile($RuntimeResultFileHandle)
            Assert-FileIdentityEqual $RuntimeResultCreatedEvidence $RuntimeResultAfter 'Runtime-result retained file'
            Assert-Condition ([Int64]$RuntimeResultAfter.Length -eq [Int64]$FinalJsonBytes.Length) 'The retained runtime-result file length drifted after flush.'
            Assert-Condition (-not [bool]$RuntimeResultAfter.DeletePending -and [UInt32]$RuntimeResultAfter.LinkCount -eq 1) 'The retained runtime result became delete-pending or acquired another link.'
            Assert-RetainedProjectChildBinding -ParentHandle $RuntimeResultReportsHandle -Name $RuntimeResultName -ChildEvidence $RuntimeResultAfter -Directory $false

            $RuntimeResultReportsAfter = [Mrie.Phase3BR4R.Native]::InspectFile($RuntimeResultReportsHandle)
            $RuntimeResultRootAfter = [Mrie.Phase3BR4R.Native]::InspectFile($RuntimeResultRootHandle)
            Assert-FileIdentityEqual $RuntimeResultReportsEvidence $RuntimeResultReportsAfter 'Runtime-result reports parent'
            Assert-FileIdentityEqual $RuntimeResultRootEvidence $RuntimeResultRootAfter 'Runtime-result authoritative root'
            Assert-RetainedProjectChildBinding -ParentHandle $RuntimeResultRootHandle -Name 'reports' -ChildEvidence $RuntimeResultReportsAfter -Directory $true
        }
        [Console]::Out.WriteLine($FinalJson)
    }
    finally {
        if ($null -ne $RuntimeResultStream) { try { $RuntimeResultStream.Dispose() } catch { }; $RuntimeResultStream = $null }
        if ($null -ne $RuntimeResultFileHandle) { try { $RuntimeResultFileHandle.Dispose() } catch { }; $RuntimeResultFileHandle = $null }
        if ($null -ne $RuntimeResultReportsHandle) { try { $RuntimeResultReportsHandle.Dispose() } catch { }; $RuntimeResultReportsHandle = $null }
        if ($null -ne $RuntimeResultRootHandle) { try { $RuntimeResultRootHandle.Dispose() } catch { }; $RuntimeResultRootHandle = $null }
    }
}
exit $ExitCode
