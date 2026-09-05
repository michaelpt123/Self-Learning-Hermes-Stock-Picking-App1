[CmdletBinding()]
param(
    [ValidateSet('Validate', 'SelfTest', 'ConditionalRun')]
    [string]$Mode = 'Validate',

    [byte[]]$ExecutedAuditBytes,

    [byte[]]$StorageHelperBytes,

    [byte[]]$NativeAssemblyBytes,

    [byte[]]$ControllerEnvelopeBytes
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$InformationPreference = 'SilentlyContinue'
$VerbosePreference = 'SilentlyContinue'
$WarningPreference = 'SilentlyContinue'

# This file is the frozen, non-mutating Phase 3B R4 audit. ConditionalRun is
# valid only when these exact source bytes, the frozen helper bytes, the
# precompiled native-assembly bytes, and the controller envelope are supplied
# by the controller's bounded in-memory bootstrap. ConditionalRun never opens
# a project source or assembly path.

$script:ExpectedAuditPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_post_remediation_readiness_audit.ps1'
$script:ExpectedHelperPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_storage_observation.ps1'
$script:ExpectedNativeAssemblyPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3b_r4_post_remediation_readiness_audit.native.dll'
$script:ExpectedNativeAssemblyFullName = 'phase3b_r4_post_remediation_readiness_audit.native, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null'
$script:ExpectedNativeAssemblyModuleVersionId = '071298B9-6F7D-482B-85A7-01C09EF74C64'
$script:ExpectedPowerShellExe = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$script:ExpectedPowerShellHome = 'C:\Windows\System32\WindowsPowerShell\v1.0'
$script:ExpectedModuleRoot = $script:ExpectedPowerShellHome + '\Modules'
$script:MaximumAuditBytes = [UInt64]1048576
$script:MaximumHelperBytes = [UInt64]262144
$script:MaximumNativeAssemblyBytes = [UInt64]524288
$script:MaximumEnvelopeBytes = [UInt64]65536
$script:EmptySha256 = 'E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855'

$script:ExpectedCustodianSid = 'S-1-5-21-4231702041-3234388728-2310396672-1004'
$script:SystemSid = 'S-1-5-18'
$script:AdministratorsSid = 'S-1-5-32-544'
$script:PlannedReaderSids = @(
    'S-1-1-0', 'S-1-2-0', 'S-1-2-1', 'S-1-5-3', 'S-1-5-4',
    'S-1-5-11', 'S-1-5-15', 'S-1-5-32-545', 'S-1-5-113'
)
$script:RelevantPrivileges = @(
    'SeBackupPrivilege',
    'SeRestorePrivilege',
    'SeTakeOwnershipPrivilege',
    'SeSecurityPrivilege',
    'SeDebugPrivilege',
    'SeManageVolumePrivilege'
)

$script:ExpectedFriendlyName = 'Samsung SSD 990 PRO 1TB'
$script:ExpectedFirmware = '8B2QJXD7'
$script:ExpectedSerial = '0025_3845_6141_9547.'
$script:ExpectedUniqueId = 'eui.0025384561419547'
$script:ExpectedDiskGuid = '{95efed31-6b17-4f6c-b270-d16290a97db1}'
$script:ExpectedMsrGuid = '{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}'
$script:ExpectedDataGuid = '{73d9852e-d279-4337-8375-6da66d762103}'
$script:ExpectedVolumeGuid = '\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\'
$script:ExpectedVolumeLabel = 'MRIE_SECURE'
$script:ExpectedVolumeSize = [UInt64]1000187359232
$script:ExpectedDiskSize = [UInt64]1000204886016
$script:ExpectedMsrOffset = [UInt64]17408
$script:ExpectedMsrSize = [UInt64]16759808
$script:ExpectedDataOffset = [UInt64]16777216
$script:ExpectedDataSize = [UInt64]1000187363328
$script:ExpectedVolumeObjectId = '{1}\WINDOWS-QOMNG6Q\root/Microsoft/Windows/Storage/Providers_v2\WSP_Volume.ObjectId="{2259b5cd-7405-11f1-9944-806e6f6e6963}:VO:\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}"'
$script:ExpectedPnpId = 'SCSI\DISK&VEN_NVME&PROD_SAMSUNG_SSD_990\5&E9E4346&0&000000'
$script:ExpectedDevicePath = '\\?\scsi#disk&ven_nvme&prod_samsung_ssd_990#5&e9e4346&0&000000#{53f56307-b6bf-11d0-94f2-00a0c91efb8b}'
$script:ExpectedLocation = 'Integrated : Bus 1 : Device 0 : Function 0 : Adapter 1'

$script:CandidateComponent = 'Market Rotation Intelligence Engine'
$script:MarkerComponent = 'NONAUTHORITATIVE_CANDIDATE.json'
$script:CandidateAlias = 'M:\Market Rotation Intelligence Engine'
$script:MarkerAlias = 'M:\Market Rotation Intelligence Engine\NONAUTHORITATIVE_CANDIDATE.json'
$script:CanonicalCandidate = $script:ExpectedVolumeGuid + $script:CandidateComponent
$script:CanonicalMarker = $script:CanonicalCandidate + '\' + $script:MarkerComponent
$script:AuthoritativeRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$script:ExpectedMarkerLength = 1133
$script:ExpectedMarkerSha256 = 'A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18'

$script:FileReadData = [UInt32]0x00000001
$script:FileReadAttributes = [UInt32]0x00000080
$script:ReadControl = [UInt32]0x00020000
$script:Synchronize = [UInt32]0x00100000
$script:AccessSystemSecurity = [UInt32]0x01000000
$script:BaseMetadataAccess = [UInt32]($script:FileReadAttributes -bor $script:ReadControl)
$script:DirectoryEnumerationAccess = [UInt32]($script:BaseMetadataAccess -bor $script:FileReadData)
$script:MarkerReadAccess = [UInt32]($script:BaseMetadataAccess -bor $script:FileReadData -bor $script:Synchronize)
$script:FileShareRead = [UInt32]0x00000001
$script:FileAttributeDirectory = [UInt32]0x00000010
$script:FileAttributeReparsePoint = [UInt32]0x00000400
$script:FileAttributeCompressed = [UInt32]0x00000800
$script:FileAttributeSparse = [UInt32]0x00000200
$script:FileAttributeEncrypted = [UInt32]0x00004000
$script:FileVolumeIsCompressed = [UInt32]0x00008000
$script:FileReadOnlyVolume = [UInt32]0x00080000
$script:FileAllAccess = [UInt32]0x001F01FF
$script:ExpectedVolumeCustodianAccess = [UInt32]0x001200A9
$script:TokenMandatoryPolicyNoWriteUp = 1
$script:SecurityMandatoryMediumRid = 8192

$script:DangerousRights = [ordered]@{
    ADD_FILE_OR_WRITE_DATA = [UInt32]0x00000002
    ADD_SUBDIRECTORY_OR_APPEND_DATA = [UInt32]0x00000004
    WRITE_EA = [UInt32]0x00000010
    DELETE_CHILD = [UInt32]0x00000040
    WRITE_ATTRIBUTES = [UInt32]0x00000100
    DELETE = [UInt32]0x00010000
    WRITE_DAC = [UInt32]0x00040000
    WRITE_OWNER = [UInt32]0x00080000
}
$script:AccessProbes = [ordered]@{
    READ_DATA_OR_LIST_DIRECTORY = [UInt32]0x00000001
    READ_ATTRIBUTES = [UInt32]0x00000080
    READ_CONTROL = [UInt32]0x00020000
    ADD_FILE_OR_WRITE_DATA = [UInt32]0x00000002
    ADD_SUBDIRECTORY_OR_APPEND_DATA = [UInt32]0x00000004
    WRITE_EA = [UInt32]0x00000010
    DELETE_CHILD = [UInt32]0x00000040
    WRITE_ATTRIBUTES = [UInt32]0x00000100
    DELETE = [UInt32]0x00010000
    WRITE_DAC = [UInt32]0x00040000
    WRITE_OWNER = [UInt32]0x00080000
}

class MrieR4AuditException : System.Exception {
    [string]$ReasonCode
    [string]$Disposition
    [int]$NativeError
    [string]$NtStatus

    MrieR4AuditException(
        [string]$ReasonCode,
        [string]$Disposition,
        [int]$NativeError,
        [string]$NtStatus
    ) : base('MRIE_R4_AUDIT_FAILED') {
        $this.ReasonCode = $ReasonCode
        $this.Disposition = $Disposition
        $this.NativeError = $NativeError
        $this.NtStatus = $NtStatus
    }
}

function New-R4Exception {
    param(
        [Parameter(Mandatory)][string]$ReasonCode,
        [ValidateSet('NOT_READY', 'DATA_INSUFFICIENT')][string]$Disposition = 'DATA_INSUFFICIENT',
        [int]$NativeError = 0,
        [string]$NtStatus = ''
    )
    return [MrieR4AuditException]::new($ReasonCode, $Disposition, $NativeError, $NtStatus)
}

function Throw-R4 {
    param(
        [Parameter(Mandatory)][string]$ReasonCode,
        [ValidateSet('NOT_READY', 'DATA_INSUFFICIENT')][string]$Disposition = 'DATA_INSUFFICIENT',
        [int]$NativeError = 0,
        [string]$NtStatus = ''
    )
    throw (New-R4Exception -ReasonCode $ReasonCode -Disposition $Disposition -NativeError $NativeError -NtStatus $NtStatus)
}

function Get-R4Sha256 {
    param([Parameter(Mandatory)][AllowEmptyCollection()][byte[]]$Bytes)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-', '')
    }
    finally {
        $sha.Dispose()
    }
}

function Get-R4DomainHash {
    param(
        [Parameter(Mandatory)][string]$Domain,
        [Parameter(Mandatory)][AllowEmptyCollection()][byte[]]$Bytes
    )
    [byte[]]$prefix = [Text.Encoding]::ASCII.GetBytes($Domain)
    [byte[]]$combined = [byte[]]::new($prefix.Length + 1 + $Bytes.Length)
    [Array]::Copy($prefix, 0, $combined, 0, $prefix.Length)
    $combined[$prefix.Length] = 0
    [Array]::Copy($Bytes, 0, $combined, $prefix.Length + 1, $Bytes.Length)
    return Get-R4Sha256 -Bytes $combined
}

function ConvertTo-R4Utf8Strict {
    param([Parameter(Mandatory)][AllowEmptyCollection()][byte[]]$Bytes)
    $encoding = [Text.UTF8Encoding]::new($false, $true)
    try {
        return $encoding.GetString($Bytes)
    }
    catch {
        Throw-R4 -ReasonCode 'INPUT_UTF8_INVALID'
    }
}

function Test-R4SameString {
    param($Left, $Right)
    return (
        ($Left -is [string]) -and
        ($Right -is [string]) -and
        [string]::Equals([string]$Left, [string]$Right, [StringComparison]::OrdinalIgnoreCase)
    )
}

function ConvertTo-R4Hex32 {
    param([UInt32]$Value)
    return ('0x{0:X8}' -f $Value)
}

function ConvertTo-R4Json {
    param([Parameter(Mandatory)]$Value, [int]$Depth = 24)
    return (Microsoft.PowerShell.Utility\ConvertTo-Json -InputObject $Value -Depth $Depth -Compress)
}

$script:RuntimeLedger = [ordered]@{
    mode = $Mode
    stage = 'START'
    trustedRuntimeObserved = $false
    controllerEnvelopeAccepted = $false
    tokenObservationAttempted = $false
    tokenObserved = $false
    storageHelperInvocationsAttempted = 0
    storageHelperInvocationsCompleted = 0
    destinationHandleOpenAttempted = $false
    markerContentReadsAttempted = 0
    markerContentReadsCompleted = 0
    retainedCanonicalShareBarrierEstablished = $false
    retainedCanonicalShareBarrierHeldThroughThirdRead = $false
    destinationHandleCloseAttempts = @()
    allDestinationHandlesClosed = $false
    restartManagerQueryAttempted = $false
    destinationWrite = $false
    network = $false
    uac = $false
    privilegeEnablement = $false
    migration = $false
    cutover = $false
}
$script:PartialEvidence = [ordered]@{}
$script:ExecutedSourceSha256 = $script:EmptySha256
$script:StorageHelperSha256 = $script:EmptySha256
$script:NativeAssemblySha256 = $script:EmptySha256
$script:ExecutedSourceLength = [UInt64]0
$script:StorageHelperLength = [UInt64]0
$script:NativeAssemblyLength = [UInt64]0
$script:NativeAssemblyFullName = ''
$script:NativeAssemblyModuleVersionId = ''
$script:ControllerHandoffSha256 = $script:EmptySha256
$script:AttemptId = $null
$script:PowerShellRuntime = [ordered]@{}
$script:TrackedHandles = [Collections.ArrayList]::new()
$script:InvocationCommandPath = [string]$MyInvocation.MyCommand.Path
$script:InvocationPSCommandPath = [string]$PSCommandPath

function Initialize-R4TrustedRuntime {
    param(
        [Parameter(Mandatory)][byte[]]$AssemblyBytes,
        [switch]$IncludeStorageModules
    )

    $script:RuntimeLedger.stage = 'TRUSTED_RUNTIME'
    $processPath = [Diagnostics.Process]::GetCurrentProcess().MainModule.FileName
    $runtime = [ordered]@{
        processPath = [string]$processPath
        processBits = [IntPtr]::Size * 8
        powerShellVersion = [string]$PSVersionTable.PSVersion
        powerShellHome = [string]$PSHOME
        languageMode = [string]$ExecutionContext.SessionState.LanguageMode
        psCommandPath = $script:InvocationPSCommandPath
        invocationCommandPath = $script:InvocationCommandPath
        moduleRoot = $script:ExpectedModuleRoot
        commands = @()
        nativeAssembly = $null
        abi = $null
    }
    $script:PowerShellRuntime = $runtime
    $script:PartialEvidence.powerShellRuntime = $runtime
    $script:RuntimeLedger.trustedRuntimeObserved = $true

    if ([IntPtr]::Size -ne 8) { Throw-R4 -ReasonCode 'POWERSHELL_PROCESS_NOT_64_BIT' }
    if (-not (Test-R4SameString $processPath $script:ExpectedPowerShellExe)) {
        Throw-R4 -ReasonCode 'POWERSHELL_PROCESS_PATH_DRIFT'
    }
    if (-not [string]::Equals([string]$PSHOME, $script:ExpectedPowerShellHome, [StringComparison]::Ordinal)) {
        Throw-R4 -ReasonCode 'POWERSHELL_HOME_DRIFT'
    }
    if (
        ([int]$PSVersionTable.PSVersion.Major -ne 5) -or
        ([int]$PSVersionTable.PSVersion.Minor -ne 1)
    ) {
        Throw-R4 -ReasonCode 'POWERSHELL_VERSION_DRIFT'
    }
    if ([string]$ExecutionContext.SessionState.LanguageMode -cne 'FullLanguage') {
        Throw-R4 -ReasonCode 'POWERSHELL_LANGUAGE_MODE_DRIFT'
    }
    if ($Mode -ceq 'ConditionalRun') {
        if (
            -not [string]::IsNullOrEmpty($script:InvocationPSCommandPath) -or
            -not [string]::IsNullOrEmpty($script:InvocationCommandPath)
        ) {
            Throw-R4 -ReasonCode 'CONDITIONAL_DIRECT_PATH_INVOCATION_REJECTED'
        }
    }

    $env:PSModulePath = $script:ExpectedModuleRoot
    $script:PSModuleAutoLoadingPreference = 'None'
    $utilityManifest = $script:ExpectedModuleRoot + '\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1'
    if (-not [IO.File]::Exists($utilityManifest)) {
        Throw-R4 -ReasonCode 'TRUSTED_MODULE_MANIFEST_MISSING'
    }
    [void](Microsoft.PowerShell.Core\Import-Module -Name $utilityManifest -Force -ErrorAction Stop)
    if (
        [UInt64]$AssemblyBytes.Length -eq 0 -or
        [UInt64]$AssemblyBytes.Length -gt $script:MaximumNativeAssemblyBytes
    ) {
        Throw-R4 -ReasonCode 'NATIVE_ASSEMBLY_SIZE_INVALID'
    }
    $script:NativeAssemblyLength = [UInt64]$AssemblyBytes.Length
    $script:NativeAssemblySha256 = Get-R4Sha256 -Bytes $AssemblyBytes
    try {
        $nativeAssembly = [Reflection.Assembly]::Load($AssemblyBytes)
    }
    catch {
        Throw-R4 -ReasonCode 'NATIVE_ASSEMBLY_LOAD_FAILED'
    }
    $script:NativeAssemblyFullName = [string]$nativeAssembly.FullName
    $script:NativeAssemblyModuleVersionId = $nativeAssembly.ManifestModule.ModuleVersionId.ToString().ToUpperInvariant()
    if (
        $script:NativeAssemblyFullName -cne $script:ExpectedNativeAssemblyFullName -or
        $script:NativeAssemblyModuleVersionId -cne $script:ExpectedNativeAssemblyModuleVersionId -or
        -not [string]::IsNullOrEmpty([string]$nativeAssembly.Location)
    ) {
        Throw-R4 -ReasonCode 'NATIVE_ASSEMBLY_IDENTITY_MISMATCH'
    }
    $nativeType = $nativeAssembly.GetType('Mrie.Phase3BR4Audit.Native', $false, $false)
    if ($null -eq $nativeType -or -not [object]::ReferenceEquals($nativeType.Assembly, $nativeAssembly)) {
        Throw-R4 -ReasonCode 'NATIVE_ASSEMBLY_TYPE_PROVENANCE_INVALID'
    }
    $runtime.nativeAssembly = [ordered]@{
        sha256 = $script:NativeAssemblySha256
        bytes = $script:NativeAssemblyLength
        fullName = $script:NativeAssemblyFullName
        moduleVersionId = $script:NativeAssemblyModuleVersionId
        loadedFromRetainedBytes = $true
        location = [string]$nativeAssembly.Location
    }
    $script:PartialEvidence.nativeAssembly = $runtime.nativeAssembly
    try {
        $runtime.abi = [Mrie.Phase3BR4Audit.Native]::AssertAbi()
    }
    catch {
        Throw-R4 -ReasonCode 'NATIVE_ABI_ASSERTION_FAILED'
    }
    if ([int]$runtime.abi.pointerBits -ne 64) {
        Throw-R4 -ReasonCode 'NATIVE_ABI_ASSERTION_FAILED'
    }

    if ($IncludeStorageModules) {
        $manifests = [ordered]@{
            Storage = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
            CimCmdlets = $script:ExpectedModuleRoot + '\CimCmdlets\CimCmdlets.psd1'
            PnpDevice = $script:ExpectedModuleRoot + '\PnpDevice\PnpDevice.psd1'
        }
        foreach ($entry in $manifests.GetEnumerator()) {
            if (-not [IO.File]::Exists([string]$entry.Value)) {
                Throw-R4 -ReasonCode 'TRUSTED_MODULE_MANIFEST_MISSING'
            }
            [void](Microsoft.PowerShell.Core\Import-Module -Name ([string]$entry.Value) -Force -ErrorAction Stop)
        }
        $expectedCommands = [ordered]@{
            'Storage\Get-Disk' = $manifests.Storage
            'Storage\Get-Partition' = $manifests.Storage
            'Storage\Get-Volume' = $manifests.Storage
            'Storage\Get-PhysicalDisk' = $manifests.Storage
            'Storage\Get-StoragePool' = $manifests.Storage
            'Storage\Get-VirtualDisk' = $manifests.Storage
            'PnpDevice\Get-PnpDevice' = $manifests.PnpDevice
            'CimCmdlets\Get-CimInstance' = $manifests.CimCmdlets
        }
        $commandRecords = @()
        foreach ($entry in $expectedCommands.GetEnumerator()) {
            $resolved = @(Microsoft.PowerShell.Core\Get-Command -Name ([string]$entry.Key) -ErrorAction Stop)
            if ($resolved.Count -ne 1) {
                Throw-R4 -ReasonCode 'TRUSTED_COMMAND_MATCH_COUNT_INVALID'
            }
            $actualPath = [string]$resolved[0].Module.Path
            if (-not [string]::Equals($actualPath, [string]$entry.Value, [StringComparison]::OrdinalIgnoreCase)) {
                Throw-R4 -ReasonCode 'TRUSTED_COMMAND_MODULE_PATH_DRIFT'
            }
            $commandRecords += [ordered]@{
                name = [string]$entry.Key
                moduleName = [string]$resolved[0].ModuleName
                moduleVersion = [string]$resolved[0].Module.Version
                modulePath = $actualPath
            }
        }
        $runtime.commands = @($commandRecords)
    }
    return $runtime
}

function ConvertFrom-R4ControllerEnvelope {
    param([Parameter(Mandatory)][byte[]]$Bytes)
    $text = ConvertTo-R4Utf8Strict -Bytes $Bytes
    try {
        return ,([Mrie.Phase3BR4Audit.StrictFlatJson]::Parse($text))
    }
    catch {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_INVALID_JSON'
    }
}

function Test-R4ExactKeySet {
    param(
        [Parameter(Mandatory)][Collections.Generic.Dictionary[string, object]]$Value,
        [Parameter(Mandatory)][string[]]$Expected
    )
    if ($Value.Count -ne $Expected.Count) { return $false }
    foreach ($key in $Expected) {
        if (-not $Value.ContainsKey($key)) { return $false }
    }
    return $true
}

function Assert-R4ControllerEnvelope {
    param([Parameter(Mandatory)][Collections.Generic.Dictionary[string, object]]$Controller)

    $expectedKeys = @(
        'schema', 'attempt_id', 'r4_authorized', 'source_prevention_complete',
        'exact_delete_complete', 'postcheck_absent', 'other_deletion',
        'candidate_content_read', 'migration', 'cutover', 'target_unique_id',
        'target_volume_guid', 'audit_source_sha256', 'audit_source_path',
        'audit_source_size', 'storage_helper_sha256', 'storage_helper_size',
        'native_assembly_path', 'native_assembly_sha256', 'native_assembly_size',
        'controller_source_sha256', 'controller_user_sid',
        'controller_authentication_id', 'controller_integrity_rid',
        'controller_mandatory_policy', 'controller_elevated',
        'controller_effective_admin', 'controller_elevation_type',
        'fixture_nonpropagation_proved', 'fixture_negative_control_detected',
        'fixture_share_barriers_proved', 'final_reconciliation_complete',
        'mutation_capable_source_handle_count',
        'unknown_or_uninspectable_source_handle_count',
        'controller_destination_handle_count', 'final_reconciliation_sha256',
        'restrictive_root_barrier_held_through_postcheck'
    )
    if (-not (Test-R4ExactKeySet -Value $Controller -Expected $expectedKeys)) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_KEYS_INVALID'
    }
    foreach ($field in @(
        'schema', 'attempt_id', 'target_unique_id', 'target_volume_guid',
        'audit_source_sha256', 'audit_source_path', 'storage_helper_sha256',
        'native_assembly_path', 'native_assembly_sha256',
        'controller_source_sha256', 'controller_user_sid',
        'controller_authentication_id', 'final_reconciliation_sha256'
    )) {
        if ($Controller[$field] -isnot [string]) {
            Throw-R4 -ReasonCode ('CONTROLLER_ENVELOPE_' + $field.ToUpperInvariant() + '_TYPE_INVALID')
        }
    }
    foreach ($field in @(
        'audit_source_size', 'storage_helper_size', 'native_assembly_size',
        'controller_integrity_rid', 'controller_mandatory_policy',
        'controller_elevation_type', 'mutation_capable_source_handle_count',
        'unknown_or_uninspectable_source_handle_count',
        'controller_destination_handle_count'
    )) {
        if ($Controller[$field] -isnot [Int64]) {
            Throw-R4 -ReasonCode ('CONTROLLER_ENVELOPE_' + $field.ToUpperInvariant() + '_TYPE_INVALID')
        }
    }
    if ([string]$Controller['schema'] -cne 'mrie.phase3b.dropbox-remediation.r4-handoff.v1') {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_SCHEMA_INVALID'
    }
    $attempt = [string]$Controller['attempt_id']
    if ($attempt -cnotmatch '\A[0-9a-f]{32}\z') {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_ATTEMPT_INVALID'
    }
    $script:AttemptId = $attempt
    $script:RuntimeLedger.attemptId = $attempt

    $trueFields = @(
        'r4_authorized', 'source_prevention_complete', 'exact_delete_complete',
        'postcheck_absent', 'fixture_nonpropagation_proved',
        'fixture_negative_control_detected', 'fixture_share_barriers_proved',
        'final_reconciliation_complete', 'restrictive_root_barrier_held_through_postcheck'
    )
    $falseFields = @(
        'other_deletion', 'candidate_content_read', 'migration', 'cutover',
        'controller_elevated', 'controller_effective_admin'
    )
    foreach ($field in $trueFields) {
        if (($Controller[$field] -isnot [bool]) -or (-not [bool]$Controller[$field])) {
            Throw-R4 -ReasonCode ('CONTROLLER_ENVELOPE_' + $field.ToUpperInvariant() + '_INVALID')
        }
    }
    foreach ($field in $falseFields) {
        if (($Controller[$field] -isnot [bool]) -or [bool]$Controller[$field]) {
            Throw-R4 -ReasonCode ('CONTROLLER_ENVELOPE_' + $field.ToUpperInvariant() + '_INVALID')
        }
    }
    if ([string]$Controller['target_unique_id'] -cne $script:ExpectedUniqueId) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_TARGET_MISMATCH'
    }
    if (-not (Test-R4SameString $Controller['target_volume_guid'] $script:ExpectedVolumeGuid)) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_VOLUME_MISMATCH'
    }
    if ([string]$Controller['audit_source_path'] -cne $script:ExpectedAuditPath) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_AUDIT_SOURCE_PATH_MISMATCH'
    }
    if ([string]$Controller['audit_source_sha256'] -cne $script:ExecutedSourceSha256) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_AUDIT_HASH_MISMATCH'
    }
    if ([string]$Controller['storage_helper_sha256'] -cne $script:StorageHelperSha256) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_HELPER_HASH_MISMATCH'
    }
    if ([string]$Controller['native_assembly_path'] -cne $script:ExpectedNativeAssemblyPath) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_NATIVE_ASSEMBLY_PATH_MISMATCH'
    }
    if ([string]$Controller['native_assembly_sha256'] -cne $script:NativeAssemblySha256) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_NATIVE_ASSEMBLY_HASH_MISMATCH'
    }
    if (
        ([Int64]$Controller['audit_source_size'] -ne [Int64]$script:ExecutedSourceLength) -or
        ([Int64]$Controller['storage_helper_size'] -ne [Int64]$script:StorageHelperLength) -or
        ([Int64]$Controller['native_assembly_size'] -ne [Int64]$script:NativeAssemblyLength)
    ) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_SOURCE_SIZE_MISMATCH'
    }
    foreach ($field in @('audit_source_sha256', 'storage_helper_sha256', 'native_assembly_sha256', 'controller_source_sha256', 'final_reconciliation_sha256')) {
        if ([string]$Controller[$field] -cnotmatch '\A[A-F0-9]{64}\z') {
            Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_HASH_INVALID'
        }
    }
    if ([string]$Controller['controller_user_sid'] -cne $script:ExpectedCustodianSid) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_USER_SID_MISMATCH'
    }
    if ([string]$Controller['controller_authentication_id'] -cnotmatch '\A[A-F0-9]{8}:[A-F0-9]{8}\z') {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_AUTHENTICATION_ID_INVALID'
    }
    if ([Int64]$Controller['controller_integrity_rid'] -ne $script:SecurityMandatoryMediumRid) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_INTEGRITY_INVALID'
    }
    if ([Int64]$Controller['controller_mandatory_policy'] -ne $script:TokenMandatoryPolicyNoWriteUp) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_MANDATORY_POLICY_INVALID'
    }
    if ([Int64]$Controller['controller_elevation_type'] -notin @(1, 3)) {
        Throw-R4 -ReasonCode 'CONTROLLER_ENVELOPE_ELEVATION_TYPE_INVALID'
    }
    foreach ($field in @(
        'mutation_capable_source_handle_count',
        'unknown_or_uninspectable_source_handle_count',
        'controller_destination_handle_count'
    )) {
        if ([Int64]$Controller[$field] -ne 0) {
            Throw-R4 -ReasonCode ('CONTROLLER_ENVELOPE_' + $field.ToUpperInvariant() + '_INVALID')
        }
    }
    $script:RuntimeLedger.controllerEnvelopeAccepted = $true
    return $Controller
}

function Register-R4Handle {
    param(
        [Parameter(Mandatory)][string]$Label,
        [Parameter(Mandatory)][IntPtr]$Handle,
        [Parameter(Mandatory)][bool]$Destination
    )
    if (($Handle -eq [IntPtr]::Zero) -or ($Handle -eq [IntPtr](-1))) {
        Throw-R4 -ReasonCode 'INVALID_HANDLE_REGISTERED'
    }
    $record = [ordered]@{
        label = $Label
        handle = $Handle
        handleHex = ('0x{0:X16}' -f $Handle.ToInt64())
        destination = $Destination
        closed = $false
        closeAttempts = @()
    }
    [void]$script:TrackedHandles.Add($record)
    if ($Destination) { $script:RuntimeLedger.allDestinationHandlesClosed = $false }
    return $record
}

function Add-R4CloseAttemptEvidence {
    param(
        [Parameter(Mandatory)]$Record,
        [Parameter(Mandatory)][bool]$Success,
        [Parameter(Mandatory)][int]$NativeError
    )
    $attempt = [ordered]@{
        label = [string]$Record.label
        handleHex = [string]$Record.handleHex
        attempt = @($Record.closeAttempts).Count + 1
        success = $Success
        nativeError = $NativeError
    }
    $Record.closeAttempts = @($Record.closeAttempts) + @($attempt)
    $script:RuntimeLedger.destinationHandleCloseAttempts = @(
        $script:RuntimeLedger.destinationHandleCloseAttempts
    ) + @($attempt)
    if ($Success) {
        $Record.closed = $true
        $Record.handle = [IntPtr]::Zero
    }
    return $attempt
}

function Close-R4TrackedHandle {
    param([Parameter(Mandatory)]$Record)
    if ([bool]$Record.closed) { return $true }
    $nativeError = 0
    $closed = [Mrie.Phase3BR4Audit.Native]::CloseChecked([IntPtr]$Record.handle, [ref]$nativeError)
    [void](Add-R4CloseAttemptEvidence -Record $Record -Success ([bool]$closed) -NativeError ([int]$nativeError))
    return [bool]$closed
}

function Close-R4AllHandles {
    param([switch]$DestinationOnly)
    $records = @($script:TrackedHandles)
    [Array]::Reverse($records)
    foreach ($record in $records) {
        if ($DestinationOnly -and (-not [bool]$record.destination)) { continue }
        if (-not [bool]$record.closed) { [void](Close-R4TrackedHandle -Record $record) }
    }
    # One bounded retry preserves every failed handle record instead of
    # clearing it or falsely claiming closure.
    foreach ($record in $records) {
        if ($DestinationOnly -and (-not [bool]$record.destination)) { continue }
        if (-not [bool]$record.closed) { [void](Close-R4TrackedHandle -Record $record) }
    }
    $remaining = @($records | Where-Object {
        (-not [bool]$_.closed) -and ((-not $DestinationOnly) -or [bool]$_.destination)
    })
    if ($remaining.Count -gt 0) {
        Throw-R4 -ReasonCode 'ONE_OR_MORE_AUDIT_HANDLES_FAILED_TO_CLOSE'
    }
    if ($DestinationOnly) {
        $script:RuntimeLedger.allDestinationHandlesClosed = $true
    }
    return $true
}

function Get-R4TokenContext {
    $script:RuntimeLedger.stage = 'TOKEN_OBSERVATION'
    $script:RuntimeLedger.tokenObservationAttempted = $true
    try {
        $capture = [Mrie.Phase3BR4Audit.Native]::CaptureToken()
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'TOKEN_OBSERVATION_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch {
        Throw-R4 -ReasonCode 'TOKEN_OBSERVATION_FAILED'
    }
    $processTokenRecord = Register-R4Handle -Label 'process_token' -Handle $capture.ProcessToken -Destination $false
    $impersonationTokenRecord = Register-R4Handle -Label 'impersonation_token' -Handle $capture.ImpersonationToken -Destination $false

    $groupText = @($capture.GroupRecords) -join "`n"
    $privilegeText = @($capture.PrivilegeRecords) -join "`n"
    $relevantPrivileges = @(
        foreach ($item in @($capture.RelevantPrivileges)) {
            [ordered]@{
                name = [string]$item.Name
                present = [bool]$item.Present
                enabled = [bool]$item.Enabled
            }
        }
    )
    $seSecurity = @($relevantPrivileges | Where-Object { [string]$_.name -ceq 'SeSecurityPrivilege' })
    $record = [ordered]@{
        userSid = [string]$capture.UserSid
        elevated = [bool]$capture.Elevated
        elevationType = [int]$capture.ElevationType
        effectiveAdministrator = [bool]$capture.EffectiveAdministrator
        integritySid = [string]$capture.IntegritySid
        integrityRid = [int]$capture.IntegrityRid
        mandatoryPolicy = [int]$capture.MandatoryPolicy
        mandatoryPolicyMask = ConvertTo-R4Hex32 -Value ([UInt32]$capture.MandatoryPolicy)
        groupCount = [int]$capture.GroupCount
        groupSetSha256 = Get-R4DomainHash -Domain 'MRIE-R4-TOKEN-GROUPS-V1' -Bytes ([Text.Encoding]::ASCII.GetBytes($groupText))
        relevantGroups = @(
            foreach ($item in @($capture.RelevantGroups)) {
                [ordered]@{
                    sid = [string]$item.Sid
                    attributes = ConvertTo-R4Hex32 -Value ([UInt32]$item.Attributes)
                }
            }
        )
        privilegeCount = [int]$capture.PrivilegeCount
        privilegeSetSha256 = Get-R4DomainHash -Domain 'MRIE-R4-TOKEN-PRIVILEGES-V1' -Bytes ([Text.Encoding]::ASCII.GetBytes($privilegeText))
        seSecurityPrivilegePresent = if ($seSecurity.Count -eq 1) { [bool]$seSecurity[0].present } else { $null }
        seSecurityPrivilegeEnabled = if ($seSecurity.Count -eq 1) { [bool]$seSecurity[0].enabled } else { $null }
        relevantPrivileges = @($relevantPrivileges)
        authenticationId = [string]$capture.AuthenticationId
    }
    # Preserve the complete observation before any safety adjudication.
    $script:PartialEvidence.token = $record
    $script:RuntimeLedger.tokenObserved = $true
    if ($seSecurity.Count -ne 1) {
        Throw-R4 -ReasonCode 'TOKEN_PRIVILEGE_OBSERVATION_INVALID'
    }

    if (-not (Close-R4TrackedHandle -Record $processTokenRecord)) {
        if (-not (Close-R4TrackedHandle -Record $processTokenRecord)) {
            Throw-R4 -ReasonCode 'PROCESS_TOKEN_HANDLE_CLOSE_FAILED'
        }
    }
    return [ordered]@{
        record = $record
        impersonationToken = [IntPtr]$capture.ImpersonationToken
        impersonationTokenRecord = $impersonationTokenRecord
    }
}

function Assert-R4TokenGate {
    param(
        [Parameter(Mandatory)]$TokenContext,
        [Parameter(Mandatory)][Collections.Generic.Dictionary[string, object]]$Controller
    )
    $record = $TokenContext.record
    $privileges = @($record.relevantPrivileges)
    $privilegeNames = @($privileges | ForEach-Object { [string]$_.name } | Sort-Object)
    $expectedPrivilegeNames = @($script:RelevantPrivileges | Sort-Object)
    $privilegesExact = (
        $privilegeNames.Count -eq $expectedPrivilegeNames.Count -and
        (($privilegeNames -join "`n") -ceq ($expectedPrivilegeNames -join "`n")) -and
        @($privileges | Where-Object {
            ($_.present -isnot [bool]) -or ($_.enabled -isnot [bool]) -or [bool]$_.enabled
        }).Count -eq 0
    )
    $safe = (
        [string]$record.userSid -ceq $script:ExpectedCustodianSid -and
        $record.elevated -is [bool] -and (-not [bool]$record.elevated) -and
        $record.effectiveAdministrator -is [bool] -and (-not [bool]$record.effectiveAdministrator) -and
        [int]$record.integrityRid -eq $script:SecurityMandatoryMediumRid -and
        [int]$record.mandatoryPolicy -eq $script:TokenMandatoryPolicyNoWriteUp -and
        [string]$record.mandatoryPolicyMask -ceq '0x00000001' -and
        [int]$record.elevationType -in @(1, 3) -and
        $privilegesExact
    )
    if (-not $safe) { Throw-R4 -ReasonCode 'AUDIT_TOKEN_OUT_OF_SCOPE' }
    $reconciled = (
        [string]$Controller['controller_user_sid'] -ceq [string]$record.userSid -and
        [string]$Controller['controller_authentication_id'] -ceq [string]$record.authenticationId -and
        [int]$Controller['controller_integrity_rid'] -eq [int]$record.integrityRid -and
        [int]$Controller['controller_mandatory_policy'] -eq [int]$record.mandatoryPolicy -and
        [bool]$Controller['controller_elevated'] -eq [bool]$record.elevated -and
        [bool]$Controller['controller_effective_admin'] -eq [bool]$record.effectiveAdministrator -and
        [int]$Controller['controller_elevation_type'] -eq [int]$record.elevationType
    )
    if (-not $reconciled) { Throw-R4 -ReasonCode 'AUDIT_TOKEN_CONTROLLER_HANDOFF_MISMATCH' }
    return $true
}

function Copy-R4ByteRange {
    param(
        [Parameter(Mandatory)][byte[]]$Bytes,
        [Parameter(Mandatory)][int]$Offset,
        [Parameter(Mandatory)][int]$Length
    )
    if ($Offset -lt 0 -or $Length -lt 0 -or ($Offset + $Length) -gt $Bytes.Length) {
        Throw-R4 -ReasonCode 'BINARY_RANGE_INVALID'
    }
    [byte[]]$output = [byte[]]::new($Length)
    [Array]::Copy($Bytes, $Offset, $output, 0, $Length)
    return $output
}

function Read-R4UInt16 {
    param([byte[]]$Bytes, [int]$Offset)
    if ($Offset -lt 0 -or ($Offset + 2) -gt $Bytes.Length) { Throw-R4 -ReasonCode 'BINARY_UINT16_BOUNDS' }
    return [BitConverter]::ToUInt16($Bytes, $Offset)
}

function Read-R4UInt32 {
    param([byte[]]$Bytes, [int]$Offset)
    if ($Offset -lt 0 -or ($Offset + 4) -gt $Bytes.Length) { Throw-R4 -ReasonCode 'BINARY_UINT32_BOUNDS' }
    return [BitConverter]::ToUInt32($Bytes, $Offset)
}

function Get-R4SidRecord {
    param([byte[]]$Bytes, [int]$Offset, [int]$Limit)
    if ($Offset -lt 0 -or $Limit -gt $Bytes.Length -or ($Offset + 8) -gt $Limit) {
        Throw-R4 -ReasonCode 'SID_BOUNDS_INVALID'
    }
    $revision = [int]$Bytes[$Offset]
    $count = [int]$Bytes[$Offset + 1]
    $length = 8 + (4 * $count)
    if ($revision -ne 1 -or $count -gt 15 -or ($Offset + $length) -gt $Limit) {
        Throw-R4 -ReasonCode 'SID_ENCODING_INVALID'
    }
    [UInt64]$authority = 0
    for ($index = 0; $index -lt 6; $index++) {
        $authority = ($authority -shl 8) -bor [UInt64]$Bytes[$Offset + 2 + $index]
    }
    $parts = @('S', [string]$revision, [string]$authority)
    for ($index = 0; $index -lt $count; $index++) {
        $parts += [string](Read-R4UInt32 -Bytes $Bytes -Offset ($Offset + 8 + (4 * $index)))
    }
    return [ordered]@{ text = ($parts -join '-'); length = $length }
}

function Convert-R4GenericMask {
    param([UInt32]$Mask)
    [UInt32]$mapped = $Mask
    if (($mapped -band [UInt32]0x80000000) -ne 0) {
        $mapped = [UInt32](($mapped -band [UInt32]0x7FFFFFFF) -bor [UInt32]0x00120089)
    }
    if (($mapped -band [UInt32]0x40000000) -ne 0) {
        $mapped = [UInt32](($mapped -band [UInt32]0xBFFFFFFF) -bor [UInt32]0x00120116)
    }
    if (($mapped -band [UInt32]0x20000000) -ne 0) {
        $mapped = [UInt32](($mapped -band [UInt32]0xDFFFFFFF) -bor [UInt32]0x001200A0)
    }
    if (($mapped -band [UInt32]0x10000000) -ne 0) {
        $mapped = [UInt32](($mapped -band [UInt32]0xEFFFFFFF) -bor [UInt32]0x001F01FF)
    }
    return $mapped
}

function ConvertFrom-R4SecurityDescriptor {
    param([Parameter(Mandatory)][byte[]]$Bytes)
    if ($Bytes.Length -lt 20) { Throw-R4 -ReasonCode 'SECURITY_DESCRIPTOR_HEADER_TRUNCATED' }
    [UInt16]$control = Read-R4UInt16 -Bytes $Bytes -Offset 2
    [UInt32]$ownerOffset = Read-R4UInt32 -Bytes $Bytes -Offset 4
    [UInt32]$groupOffset = Read-R4UInt32 -Bytes $Bytes -Offset 8
    [UInt32]$daclOffset = Read-R4UInt32 -Bytes $Bytes -Offset 16
    $ambiguities = @()
    if (($control -band 0x8000) -eq 0) { $ambiguities += 'SECURITY_DESCRIPTOR_NOT_SELF_RELATIVE' }
    $ownerSid = $null
    $groupSid = $null
    if ($ownerOffset -eq 0) { $ambiguities += 'OWNER_SID_ABSENT' }
    else { $ownerSid = (Get-R4SidRecord -Bytes $Bytes -Offset ([int]$ownerOffset) -Limit $Bytes.Length).text }
    if ($groupOffset -eq 0) { $ambiguities += 'PRIMARY_GROUP_SID_ABSENT' }
    else { $groupSid = (Get-R4SidRecord -Bytes $Bytes -Offset ([int]$groupOffset) -Limit $Bytes.Length).text }
    $daclPresent = (($control -band 0x0004) -ne 0)
    if (-not $daclPresent -or $daclOffset -eq 0) {
        return [ordered]@{
            ownerSid = $ownerSid; primaryGroupSid = $groupSid; control = [int]$control
            daclPresent = $daclPresent; nullDacl = $true; daclProtected = (($control -band 0x1000) -ne 0)
            daclSha256 = $null; daclCanonical = $true; aceCount = 0; inheritedAceCount = 0
            omittedAceCount = 0; ambiguities = @($ambiguities); aces = @()
        }
    }
    if (($daclOffset + 8) -gt $Bytes.Length) { Throw-R4 -ReasonCode 'DACL_HEADER_OUT_OF_BOUNDS' }
    [UInt16]$aclSize = Read-R4UInt16 -Bytes $Bytes -Offset ([int]$daclOffset + 2)
    [UInt16]$aceCount = Read-R4UInt16 -Bytes $Bytes -Offset ([int]$daclOffset + 4)
    $aclEnd = [int]$daclOffset + [int]$aclSize
    if ($aclSize -lt 8 -or $aclEnd -gt $Bytes.Length) { Throw-R4 -ReasonCode 'DACL_LENGTH_INVALID' }
    $cursor = [int]$daclOffset + 8
    $aces = @()
    $inheritedCount = 0
    $omittedCount = 0
    $ranks = @()
    for ($index = 0; $index -lt $aceCount; $index++) {
        if (($cursor + 4) -gt $aclEnd) { Throw-R4 -ReasonCode 'ACE_HEADER_TRUNCATED' }
        $aceType = [int]$Bytes[$cursor]
        $aceFlags = [int]$Bytes[$cursor + 1]
        $aceSize = [int](Read-R4UInt16 -Bytes $Bytes -Offset ($cursor + 2))
        $aceEnd = $cursor + $aceSize
        if ($aceSize -lt 4 -or $aceEnd -gt $aclEnd) { Throw-R4 -ReasonCode 'ACE_LENGTH_INVALID' }
        if (($aceFlags -band 0x10) -ne 0) { $inheritedCount++ }
        if (($aceFlags -band (-bnot 0x1F)) -ne 0) { $ambiguities += ('ACE_{0}_FLAGS_UNSUPPORTED' -f $index) }
        if ($aceType -notin @(0, 1)) {
            $ambiguities += ('ACE_{0}_TYPE_0x{1:X2}_UNSUPPORTED' -f $index, $aceType)
            $omittedCount++
            $cursor = $aceEnd
            continue
        }
        if ($aceSize -lt 12) { Throw-R4 -ReasonCode 'STANDARD_ACE_TOO_SHORT' }
        [UInt32]$mask = Read-R4UInt32 -Bytes $Bytes -Offset ($cursor + 4)
        $sid = Get-R4SidRecord -Bytes $Bytes -Offset ($cursor + 8) -Limit $aceEnd
        if (($cursor + 8 + [int]$sid.length) -ne $aceEnd) { $ambiguities += ('ACE_{0}_TRAILING_BYTES' -f $index) }
        $qualifier = if ($aceType -eq 0) { 'ALLOW' } else { 'DENY' }
        $inherited = (($aceFlags -band 0x10) -ne 0)
        $rank = 0
        if ($inherited) { $rank += 2 }
        if ($aceType -ne 1) { $rank += 1 }
        $ranks += $rank
        $aces += [ordered]@{
            index = $index
            qualifier = $qualifier
            flags = ('0x{0:X2}' -f $aceFlags)
            mask = ConvertTo-R4Hex32 -Value $mask
            mappedMask = ConvertTo-R4Hex32 -Value (Convert-R4GenericMask -Mask $mask)
            sid = [string]$sid.text
            inherited = $inherited
            inheritOnly = (($aceFlags -band 0x08) -ne 0)
        }
        $cursor = $aceEnd
    }
    if ($cursor -ne $aclEnd) { $ambiguities += 'DACL_TRAILING_OR_UNPARSED_BYTES' }
    $sortedRanks = @($ranks)
    [Array]::Sort($sortedRanks)
    $canonical = ($omittedCount -eq 0 -and (($ranks -join ',') -ceq ($sortedRanks -join ',')))
    if (-not $canonical) { $ambiguities += 'DACL_ORDER_NOT_PROVEN_CANONICAL' }
    $ambiguities = @($ambiguities | Sort-Object -Unique)
    return [ordered]@{
        ownerSid = $ownerSid
        primaryGroupSid = $groupSid
        control = [int]$control
        daclPresent = $true
        nullDacl = $false
        daclProtected = (($control -band 0x1000) -ne 0)
        daclSha256 = Get-R4Sha256 -Bytes (Copy-R4ByteRange -Bytes $Bytes -Offset ([int]$daclOffset) -Length ([int]$aclSize))
        daclCanonical = $canonical
        aceCount = [int]$aceCount
        inheritedAceCount = $inheritedCount
        omittedAceCount = $omittedCount
        ambiguities = @($ambiguities)
        aces = @($aces)
    }
}

function ConvertFrom-R4MandatoryLabelDescriptor {
    param([Parameter(Mandatory)][byte[]]$Bytes)
    if ($Bytes.Length -lt 20) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_DESCRIPTOR_TRUNCATED' }
    [UInt16]$control = Read-R4UInt16 -Bytes $Bytes -Offset 2
    [UInt32]$saclOffset = Read-R4UInt32 -Bytes $Bytes -Offset 12
    if (($control -band 0x8000) -eq 0) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_DESCRIPTOR_NOT_SELF_RELATIVE' }
    if (($control -band 0x0010) -eq 0 -or $saclOffset -eq 0) {
        return [ordered]@{
            status = 'OBSERVED_ABSENT'; descriptorSha256 = Get-R4Sha256 -Bytes $Bytes; aceCount = 0
            implicitObjectIntegritySid = 'S-1-16-8192'; implicitObjectIntegrityRid = 8192
            implicitObjectPolicyMask = '0x00000001'; objectLabelSource = 'WINDOWS_IMPLICIT_MEDIUM_DEFAULT'
        }
    }
    if (($saclOffset + 8) -gt $Bytes.Length) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACL_HEADER_TRUNCATED' }
    $revision = [int]$Bytes[[int]$saclOffset]
    [UInt16]$aclSize = Read-R4UInt16 -Bytes $Bytes -Offset ([int]$saclOffset + 2)
    [UInt16]$aceCount = Read-R4UInt16 -Bytes $Bytes -Offset ([int]$saclOffset + 4)
    $aclEnd = [int]$saclOffset + [int]$aclSize
    if ($revision -notin @(2, 4) -or $aclSize -lt 8 -or $aclEnd -gt $Bytes.Length) {
        Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACL_SHAPE_INVALID'
    }
    if ($aceCount -eq 0 -and $aclSize -eq 8) {
        return [ordered]@{
            status = 'OBSERVED_ABSENT'; descriptorSha256 = Get-R4Sha256 -Bytes $Bytes; aceCount = 0
            implicitObjectIntegritySid = 'S-1-16-8192'; implicitObjectIntegrityRid = 8192
            implicitObjectPolicyMask = '0x00000001'; objectLabelSource = 'WINDOWS_IMPLICIT_MEDIUM_DEFAULT'
        }
    }
    if ($aceCount -ne 1) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACL_SHAPE_INVALID' }
    $cursor = [int]$saclOffset + 8
    if (($cursor + 8) -gt $aclEnd) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACE_TRUNCATED' }
    $aceType = [int]$Bytes[$cursor]
    $aceFlags = [int]$Bytes[$cursor + 1]
    $aceSize = [int](Read-R4UInt16 -Bytes $Bytes -Offset ($cursor + 2))
    if ($aceType -ne 0x11 -or $aceSize -lt 20 -or ($cursor + $aceSize) -ne $aclEnd) {
        Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACE_SHAPE_INVALID'
    }
    [UInt32]$policy = Read-R4UInt32 -Bytes $Bytes -Offset ($cursor + 4)
    $sid = Get-R4SidRecord -Bytes $Bytes -Offset ($cursor + 8) -Limit $aclEnd
    if (($cursor + 8 + [int]$sid.length) -ne $aclEnd) { Throw-R4 -ReasonCode 'MANDATORY_LABEL_ACE_TRAILING_DATA' }
    $sidParts = ([string]$sid.text).Split('-')
    return [ordered]@{
        status = 'OBSERVED'
        descriptorSha256 = Get-R4Sha256 -Bytes $Bytes
        aceCount = 1
        aceFlags = ('0x{0:X2}' -f $aceFlags)
        policyMask = ConvertTo-R4Hex32 -Value $policy
        integritySid = [string]$sid.text
        integrityRid = [int]$sidParts[$sidParts.Length - 1]
    }
}

function Get-R4SecurityRecord {
    param(
        [Parameter(Mandatory)][IntPtr]$Handle,
        [Parameter(Mandatory)][IntPtr]$ImpersonationToken,
        [Parameter(Mandatory)][bool]$SeSecurityPrivilegeEnabled
    )
    try {
        [byte[]]$descriptor = [Mrie.Phase3BR4Audit.Native]::GetSecurityDescriptor($Handle, [UInt32]0x00000007)
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'SECURITY_DESCRIPTOR_QUERY_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch {
        Throw-R4 -ReasonCode 'SECURITY_DESCRIPTOR_QUERY_FAILED'
    }
    $parsed = ConvertFrom-R4SecurityDescriptor -Bytes $descriptor
    $access = [ordered]@{}
    foreach ($entry in $script:AccessProbes.GetEnumerator()) {
        try {
            $access[[string]$entry.Key] = [bool][Mrie.Phase3BR4Audit.Native]::CheckAccess(
                $ImpersonationToken,
                $descriptor,
                [UInt32]$entry.Value
            )
        }
        catch [ComponentModel.Win32Exception] {
            Throw-R4 -ReasonCode 'CONTROLLER_ACCESS_CHECK_FAILED' -NativeError $_.Exception.NativeErrorCode
        }
        catch {
            Throw-R4 -ReasonCode 'CONTROLLER_ACCESS_CHECK_FAILED'
        }
    }
    $broad = @()
    foreach ($ace in @($parsed.aces)) {
        if (
            [string]$ace.qualifier -cne 'ALLOW' -or
            [bool]$ace.inheritOnly -or
            [string]$ace.sid -notin $script:PlannedReaderSids
        ) { continue }
        [UInt32]$mapped = [Convert]::ToUInt32(([string]$ace.mappedMask).Substring(2), 16)
        $rights = @()
        foreach ($right in $script:DangerousRights.GetEnumerator()) {
            if (($mapped -band [UInt32]$right.Value) -ne 0) { $rights += [string]$right.Key }
        }
        if ($rights.Count -gt 0) {
            $broad += [ordered]@{ sid = [string]$ace.sid; rights = @($rights | Sort-Object) }
        }
    }
    $optional = [ordered]@{
        privilegeEnabledBeforeAudit = $SeSecurityPrivilegeEnabled
        privilegeEnabledByAudit = $false
        mandatoryLabel = $null
        fullSacl = $null
    }
    try {
        [byte[]]$labelDescriptor = [Mrie.Phase3BR4Audit.Native]::GetSecurityDescriptor($Handle, [UInt32]0x00000010)
        $optional.mandatoryLabel = ConvertFrom-R4MandatoryLabelDescriptor -Bytes $labelDescriptor
    }
    catch [MrieR4AuditException] {
        $optional.mandatoryLabel = [ordered]@{
            status = 'UNAVAILABLE'
            error = [ordered]@{ reasonCode = $_.Exception.ReasonCode }
        }
    }
    catch [ComponentModel.Win32Exception] {
        $optional.mandatoryLabel = [ordered]@{
            status = 'UNAVAILABLE'
            error = [ordered]@{ reasonCode = 'MANDATORY_LABEL_QUERY_FAILED'; nativeError = $_.Exception.NativeErrorCode }
        }
    }
    catch {
        $optional.mandatoryLabel = [ordered]@{
            status = 'UNAVAILABLE'
            error = [ordered]@{ reasonCode = 'MANDATORY_LABEL_QUERY_FAILED' }
        }
    }
    if ($SeSecurityPrivilegeEnabled) {
        try {
            [byte[]]$sacl = [Mrie.Phase3BR4Audit.Native]::GetSecurityDescriptor($Handle, [UInt32]0x00000008)
            $optional.fullSacl = [ordered]@{ status = 'OBSERVED'; descriptorSha256 = Get-R4Sha256 -Bytes $sacl }
        }
        catch [ComponentModel.Win32Exception] {
            $optional.fullSacl = [ordered]@{
                status = 'UNAVAILABLE'
                error = [ordered]@{ reasonCode = 'FULL_SACL_QUERY_FAILED'; nativeError = $_.Exception.NativeErrorCode }
            }
        }
        catch {
            $optional.fullSacl = [ordered]@{ status = 'UNAVAILABLE'; error = [ordered]@{ reasonCode = 'FULL_SACL_QUERY_FAILED' } }
        }
    }
    else {
        $optional.fullSacl = [ordered]@{ status = 'NOT_READ'; reason = 'SE_SECURITY_PRIVILEGE_NOT_ENABLED' }
    }
    return [ordered]@{
        ownerSid = $parsed.ownerSid
        primaryGroupSid = $parsed.primaryGroupSid
        descriptorSha256 = Get-R4Sha256 -Bytes $descriptor
        daclSha256 = $parsed.daclSha256
        daclPresent = [bool]$parsed.daclPresent
        nullDacl = [bool]$parsed.nullDacl
        daclProtected = [bool]$parsed.daclProtected
        daclCanonical = [bool]$parsed.daclCanonical
        aceCount = [int]$parsed.aceCount
        inheritedAceCount = [int]$parsed.inheritedAceCount
        omittedAceCount = [int]$parsed.omittedAceCount
        ambiguities = @($parsed.ambiguities)
        aces = @($parsed.aces)
        broadPrincipalDangerousAllows = @($broad)
        currentTokenOwnerDaclAccessCheck = $access
        optionalSystemSecurity = $optional
    }
}

function ConvertFrom-R4NativeFileObservation {
    param(
        [Parameter(Mandatory)]$Observation,
        [Parameter(Mandatory)][string]$Label,
        [Parameter(Mandatory)][string]$RequestedPath
    )
    return [ordered]@{
        label = $Label
        requestedPath = $RequestedPath
        finalGuidPath = [string]$Observation.FinalGuidPath
        finalDosPath = [string]$Observation.FinalDosPath
        finalNtPath = [string]$Observation.FinalNtPath
        volumeSerial64 = [string]$Observation.VolumeSerial64
        fileId128 = [string]$Observation.FileId128
        fileId64 = [string]$Observation.FileId64
        attributes = ConvertTo-R4Hex32 -Value ([UInt32]$Observation.Attributes)
        reparseTag = ConvertTo-R4Hex32 -Value ([UInt32]$Observation.ReparseTag)
        standard = [ordered]@{
            allocationSize = [Int64]$Observation.AllocationSize
            endOfFile = [Int64]$Observation.EndOfFile
            numberOfLinks = [UInt32]$Observation.NumberOfLinks
            deletePending = [bool]$Observation.DeletePending
            directory = [bool]$Observation.Directory
        }
        volume = [ordered]@{
            label = [string]$Observation.VolumeLabel
            serial32 = ('{0:X8}' -f [UInt32]$Observation.VolumeSerial32)
            maximumComponentLength = [UInt32]$Observation.MaximumComponentLength
            filesystemFlags = ConvertTo-R4Hex32 -Value ([UInt32]$Observation.FileSystemFlags)
            filesystemName = [string]$Observation.FileSystemName
        }
    }
}

function Get-R4StageRecord {
    param(
        [Parameter(Mandatory)][IntPtr]$Handle,
        [Parameter(Mandatory)][string]$Label,
        [Parameter(Mandatory)][string]$RequestedPath,
        [Parameter(Mandatory)][UInt32]$OpenShareMode
    )
    try { $native = [Mrie.Phase3BR4Audit.Native]::InspectFile($Handle) }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'NATIVE_FILE_OBSERVATION_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch { Throw-R4 -ReasonCode 'NATIVE_FILE_OBSERVATION_FAILED' }
    $record = ConvertFrom-R4NativeFileObservation -Observation $native -Label $Label -RequestedPath $RequestedPath
    $record.openShareMode = ConvertTo-R4Hex32 -Value $OpenShareMode
    $record.securityRead = $false
    $bindingText = @(
        $record.finalGuidPath, $record.finalNtPath, $record.volumeSerial64,
        $record.fileId128, $record.attributes, $record.reparseTag,
        [string]$record.standard.endOfFile, [string]$record.standard.numberOfLinks,
        [string]$record.standard.deletePending, [string]$record.standard.directory,
        $record.volume.label, $record.volume.serial32, $record.volume.filesystemFlags,
        $record.volume.filesystemName, $record.openShareMode
    ) -join "`n"
    $record.stageIdentitySha256 = Get-R4DomainHash -Domain 'MRIE-R4-PRE-SECURITY-STAGE-IDENTITY-V1' -Bytes ([Text.Encoding]::UTF8.GetBytes($bindingText))
    return $record
}

function Get-R4ObjectRecord {
    param(
        [Parameter(Mandatory)][IntPtr]$Handle,
        [Parameter(Mandatory)][string]$Label,
        [Parameter(Mandatory)][string]$RequestedPath,
        [Parameter(Mandatory)]$TokenContext,
        [Parameter(Mandatory)][UInt32]$OpenShareMode
    )
    $record = Get-R4StageRecord -Handle $Handle -Label $Label -RequestedPath $RequestedPath -OpenShareMode $OpenShareMode
    $security = Get-R4SecurityRecord `
        -Handle $Handle `
        -ImpersonationToken ([IntPtr]$TokenContext.impersonationToken) `
        -SeSecurityPrivilegeEnabled ([bool]$TokenContext.record.seSecurityPrivilegeEnabled)
    [void]$record.Remove('securityRead')
    $record.security = $security
    $bindingText = @(
        $record.finalGuidPath, $record.volumeSerial64, $record.fileId128,
        $record.attributes, $record.reparseTag, [string]$record.standard.allocationSize,
        [string]$record.standard.endOfFile, [string]$record.standard.numberOfLinks,
        [string]$record.standard.deletePending, [string]$record.standard.directory,
        $record.volume.label, $record.volume.serial32, $record.volume.filesystemFlags,
        $record.volume.filesystemName, $record.openShareMode,
        $security.descriptorSha256, $security.daclSha256,
        $security.optionalSystemSecurity.mandatoryLabel.descriptorSha256
    ) -join "`n"
    $record.bindingSha256 = Get-R4DomainHash -Domain 'MRIE-R4-OBJECT-BINDING-V1' -Bytes ([Text.Encoding]::UTF8.GetBytes($bindingText))
    return $record
}

function Normalize-R4GuidPath {
    param($Value)
    if ($Value -isnot [string]) { return '' }
    return ([string]$Value).Replace('/', '\').TrimEnd([char]'\').ToLowerInvariant()
}

function Get-R4ExpectedGuidPath {
    param([ValidateSet('volumeRoot', 'candidateRoot', 'marker')][string]$Label)
    if ($Label -ceq 'volumeRoot') { return $script:ExpectedVolumeGuid }
    if ($Label -ceq 'candidateRoot') { return $script:CanonicalCandidate }
    return $script:CanonicalMarker
}

function Assert-R4SafeStageRecord {
    param(
        [Parameter(Mandatory)]$Record,
        [ValidateSet('volumeRoot', 'candidateRoot', 'marker')][string]$Label,
        $Parent
    )
    if ((Normalize-R4GuidPath $Record.finalGuidPath) -cne (Normalize-R4GuidPath (Get-R4ExpectedGuidPath $Label))) {
        Throw-R4 -ReasonCode 'STAGED_OBJECT_GUID_PATH_MISMATCH' -Disposition 'NOT_READY'
    }
    if (
        [string]$Record.volumeSerial64 -cnotmatch '\A[A-F0-9]{16}\z' -or
        [string]$Record.fileId128 -cnotmatch '\A[A-F0-9]{32}\z'
    ) { Throw-R4 -ReasonCode 'STAGED_OBJECT_IDENTITY_INVALID' }
    if ($null -ne $Parent -and [string]$Parent.volumeSerial64 -cne [string]$Record.volumeSerial64) {
        Throw-R4 -ReasonCode 'STAGED_OBJECT_CROSSED_VOLUME' -Disposition 'NOT_READY'
    }
    [UInt32]$attributes = [Convert]::ToUInt32(([string]$Record.attributes).Substring(2), 16)
    [UInt32]$reparseTag = [Convert]::ToUInt32(([string]$Record.reparseTag).Substring(2), 16)
    [UInt32]$unsafe = $script:FileAttributeReparsePoint -bor $script:FileAttributeSparse -bor $script:FileAttributeCompressed -bor $script:FileAttributeEncrypted
    if (($attributes -band $unsafe) -ne 0 -or $reparseTag -ne 0) {
        Throw-R4 -ReasonCode 'STAGED_OBJECT_UNSAFE_ATTRIBUTES' -Disposition 'NOT_READY'
    }
    $directory = ($Label -cne 'marker')
    if (
        [bool]$Record.standard.directory -ne $directory -or
        [bool]$Record.standard.deletePending -or
        ((($attributes -band $script:FileAttributeDirectory) -ne 0) -ne $directory)
    ) { Throw-R4 -ReasonCode 'STAGED_OBJECT_TYPE_OR_STATE_INVALID' -Disposition 'NOT_READY' }
    if ($Label -ceq 'marker' -and (
        [Int64]$Record.standard.endOfFile -ne $script:ExpectedMarkerLength -or
        [UInt32]$Record.standard.numberOfLinks -ne 1
    )) { Throw-R4 -ReasonCode 'STAGED_MARKER_SHAPE_INVALID' -Disposition 'NOT_READY' }
    [UInt32]$filesystemFlags = [Convert]::ToUInt32(([string]$Record.volume.filesystemFlags).Substring(2), 16)
    if (
        [string]$Record.volume.filesystemName -cne 'NTFS' -or
        [string]$Record.volume.label -cne $script:ExpectedVolumeLabel -or
        [string]$Record.volume.serial32 -cne ([string]$Record.volumeSerial64).Substring(8) -or
        (($filesystemFlags -band ($script:FileReadOnlyVolume -bor $script:FileVolumeIsCompressed)) -ne 0)
    ) { Throw-R4 -ReasonCode 'STAGED_OBJECT_VOLUME_METADATA_INVALID' -Disposition 'NOT_READY' }
    $Record.stageBarrierPassedBeforeDescendantOpen = $true
    return $true
}

function Assert-R4SameIdentity {
    param([Parameter(Mandatory)]$Observed, [Parameter(Mandatory)]$Expected)
    if (
        [string]$Observed.fileId128 -cne [string]$Expected.fileId128 -or
        [string]$Observed.fileId64 -cne [string]$Expected.fileId64 -or
        [string]$Observed.volumeSerial64 -cne [string]$Expected.volumeSerial64 -or
        (Normalize-R4GuidPath $Observed.finalGuidPath) -cne (Normalize-R4GuidPath $Expected.finalGuidPath)
    ) { Throw-R4 -ReasonCode 'STAGED_OBJECT_IDENTITY_DRIFT' -Disposition 'NOT_READY' }
    return $true
}

function Test-R4AliasNamespaceBarrier {
    param([Parameter(Mandatory)]$Namespace, [Parameter(Mandatory)][string]$ExpectedFinalNt)
    if ([int]$Namespace.WNetStatus -in @(0, 234)) {
        Throw-R4 -ReasonCode 'M_ALIAS_NETWORK_MAPPING_PRESENT' -Disposition 'NOT_READY'
    }
    if ([int]$Namespace.WNetStatus -ne 2250) {
        Throw-R4 -ReasonCode 'M_NETWORK_MAPPING_QUERY_FAILED' -NativeError ([int]$Namespace.WNetStatus)
    }
    $targets = @($Namespace.DosDeviceTargets)
    if (
        $targets.Count -ne 1 -or
        [bool]$Namespace.DosDeviceLooksLikeSubst -or
        (Normalize-R4GuidPath $targets[0]) -cne (Normalize-R4GuidPath $ExpectedFinalNt)
    ) { Throw-R4 -ReasonCode 'M_ALIAS_DOS_DEVICE_MISMATCH' -Disposition 'NOT_READY' }
    return $true
}

function Get-R4AliasObservation {
    param([Parameter(Mandatory)][string]$ExpectedFinalNt)
    $namespace = [Mrie.Phase3BR4Audit.Native]::ProbeAliasNamespace()
    $partial = [ordered]@{
        mountedVolumeName = $null
        volumePathNames = @()
        dosDeviceTargets = @($namespace.DosDeviceTargets)
        canonicalDriveType = $null
        mDriveType = $null
        dosDeviceLooksLikeSubst = [bool]$namespace.DosDeviceLooksLikeSubst
        networkMappingStatus = if ([int]$namespace.WNetStatus -eq 2250) { 'NOT_CONNECTED' } else { 'OTHER' }
        networkRemoteName = $namespace.RemoteName
        namespacePreflightCompletedBeforeMAliasPathApiOrOpen = $true
        mountQueriesCompletedAfterNamespaceBarrier = $false
    }
    $script:PartialEvidence.aliasNamespacePreflight = $partial
    [void](Test-R4AliasNamespaceBarrier -Namespace $namespace -ExpectedFinalNt $ExpectedFinalNt)
    $mount = [Mrie.Phase3BR4Audit.Native]::CaptureAliasMount($script:ExpectedVolumeGuid)
    $partial.mountedVolumeName = [string]$mount.MountedVolumeName
    $partial.volumePathNames = @($mount.VolumePathNames)
    $partial.canonicalDriveType = [int]$mount.CanonicalDriveType
    $partial.mDriveType = [int]$mount.MDriveType
    $partial.mountQueriesCompletedAfterNamespaceBarrier = $true
    return $partial
}

function Test-R4AliasObservationMatches {
    param([Parameter(Mandatory)]$Aliases, [Parameter(Mandatory)]$RootRecord)
    $paths = @($Aliases.volumePathNames | ForEach-Object { ([string]$_).ToLowerInvariant() })
    $targets = @($Aliases.dosDeviceTargets)
    return (
        (Test-R4SameString $Aliases.mountedVolumeName $script:ExpectedVolumeGuid) -and
        $paths.Count -eq 1 -and $paths[0] -ceq 'm:\' -and
        $targets.Count -eq 1 -and
        (Normalize-R4GuidPath $targets[0]) -ceq (Normalize-R4GuidPath $RootRecord.finalNtPath) -and
        (-not [bool]$Aliases.dosDeviceLooksLikeSubst) -and
        [int]$Aliases.canonicalDriveType -eq 3 -and [int]$Aliases.mDriveType -eq 3 -and
        [string]$Aliases.networkMappingStatus -ceq 'NOT_CONNECTED' -and
        $null -eq $Aliases.networkRemoteName -and
        [bool]$Aliases.namespacePreflightCompletedBeforeMAliasPathApiOrOpen -and
        [bool]$Aliases.mountQueriesCompletedAfterNamespaceBarrier
    )
}

function Open-R4Chain {
    param(
        [ValidateSet('canonical', 'alias', 'reopened')][string]$Prefix,
        [Parameter(Mandatory)][string]$RootPath,
        [Parameter(Mandatory)]$TokenContext,
        $ExpectedChain,
        $AliasPreflight
    )
    $directoryAccess = if ($Prefix -in @('canonical', 'reopened')) { $script:DirectoryEnumerationAccess } else { $script:BaseMetadataAccess }
    [UInt32]$securityAccess = if ([bool]$TokenContext.record.seSecurityPrivilegeEnabled) { $script:AccessSystemSecurity } else { 0 }
    [UInt32]$directoryDesired = $directoryAccess -bor $securityAccess
    [UInt32]$markerDesired = if ($Prefix -in @('canonical', 'reopened')) {
        $script:MarkerReadAccess -bor $securityAccess
    } else { $script:BaseMetadataAccess -bor $securityAccess }
    [UInt32]$shareMode = $script:FileShareRead
    if ($Prefix -ceq 'alias') {
        if ($null -eq $ExpectedChain -or $null -eq $AliasPreflight) {
            Throw-R4 -ReasonCode 'ALIAS_PREFLIGHT_OR_EXPECTED_BINDING_MISSING'
        }
        if (-not (Test-R4AliasObservationMatches -Aliases $AliasPreflight -RootRecord $ExpectedChain.volumeRoot)) {
            Throw-R4 -ReasonCode 'ALIAS_PREFLIGHT_BARRIER_FAILED' -Disposition 'NOT_READY'
        }
    }
    $rootPathRequested = $RootPath
    $candidatePath = if ($Prefix -ceq 'alias') { $script:CandidateAlias } else { $script:CanonicalCandidate }
    $markerPath = if ($Prefix -ceq 'alias') { $script:MarkerAlias } else { $script:CanonicalMarker }
    try {
        $rootHandle = [Mrie.Phase3BR4Audit.Native]::OpenDirect(
            $RootPath, $true, $directoryDesired, $shareMode
        )
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'DIRECT_NO_FOLLOW_HANDLE_OPEN_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    $rootTracked = Register-R4Handle -Label ($Prefix + '_volume_root') -Handle $rootHandle -Destination $true
    $rootStage = Get-R4StageRecord `
        -Handle $rootHandle `
        -Label ($Prefix + '_volume_root') `
        -RequestedPath $rootPathRequested `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $rootStage -Label 'volumeRoot' -Parent $null)
    if ($null -ne $ExpectedChain) { [void](Assert-R4SameIdentity -Observed $rootStage -Expected $ExpectedChain.volumeRoot) }
    if ($Prefix -ceq 'alias') {
        if (-not (Test-R4AliasObservationMatches -Aliases $AliasPreflight -RootRecord $rootStage)) {
            Throw-R4 -ReasonCode 'ALIAS_POSTOPEN_BARRIER_FAILED' -Disposition 'NOT_READY'
        }
        $rootStage.aliasBarrierPassedBeforeSecurityOrDescendantOpen = $true
    }
    $root = Get-R4ObjectRecord `
        -Handle $rootHandle `
        -Label ($Prefix + '_volume_root') `
        -RequestedPath $rootPathRequested `
        -TokenContext $TokenContext `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $root -Label 'volumeRoot' -Parent $null)
    [void](Assert-R4SameIdentity -Observed $root -Expected $rootStage)
    $root.preSecurityIdentityBarrier = $rootStage

    try {
        $candidateHandle = [Mrie.Phase3BR4Audit.Native]::OpenRelative(
            $rootHandle, $script:CandidateComponent, $true, $directoryDesired, $shareMode
        )
    }
    catch [Mrie.Phase3BR4Audit.NativeStatusException] {
        Throw-R4 -ReasonCode 'RELATIVE_NO_FOLLOW_HANDLE_OPEN_FAILED' -NtStatus ('0x{0:X8}' -f ([UInt32]$_.Exception.Status))
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'RELATIVE_NO_FOLLOW_HANDLE_OPEN_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    $candidateTracked = Register-R4Handle -Label ($Prefix + '_candidate_root') -Handle $candidateHandle -Destination $true
    $candidateStage = Get-R4StageRecord `
        -Handle $candidateHandle `
        -Label ($Prefix + '_candidate_root') `
        -RequestedPath $candidatePath `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $candidateStage -Label 'candidateRoot' -Parent $root)
    if ($null -ne $ExpectedChain) { [void](Assert-R4SameIdentity -Observed $candidateStage -Expected $ExpectedChain.candidateRoot) }
    $candidate = Get-R4ObjectRecord `
        -Handle $candidateHandle `
        -Label ($Prefix + '_candidate_root') `
        -RequestedPath $candidatePath `
        -TokenContext $TokenContext `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $candidate -Label 'candidateRoot' -Parent $root)
    [void](Assert-R4SameIdentity -Observed $candidate -Expected $candidateStage)
    $candidate.preSecurityIdentityBarrier = $candidateStage

    try {
        $markerHandle = [Mrie.Phase3BR4Audit.Native]::OpenRelative(
            $candidateHandle, $script:MarkerComponent, $false, $markerDesired, $shareMode
        )
    }
    catch [Mrie.Phase3BR4Audit.NativeStatusException] {
        Throw-R4 -ReasonCode 'RELATIVE_NO_FOLLOW_HANDLE_OPEN_FAILED' -NtStatus ('0x{0:X8}' -f ([UInt32]$_.Exception.Status))
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'RELATIVE_NO_FOLLOW_HANDLE_OPEN_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    $markerTracked = Register-R4Handle -Label ($Prefix + '_marker') -Handle $markerHandle -Destination $true
    $markerStage = Get-R4StageRecord `
        -Handle $markerHandle `
        -Label ($Prefix + '_marker') `
        -RequestedPath $markerPath `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $markerStage -Label 'marker' -Parent $candidate)
    if ($null -ne $ExpectedChain) { [void](Assert-R4SameIdentity -Observed $markerStage -Expected $ExpectedChain.marker) }
    $marker = Get-R4ObjectRecord `
        -Handle $markerHandle `
        -Label ($Prefix + '_marker') `
        -RequestedPath $markerPath `
        -TokenContext $TokenContext `
        -OpenShareMode $shareMode
    [void](Assert-R4SafeStageRecord -Record $marker -Label 'marker' -Parent $candidate)
    [void](Assert-R4SameIdentity -Observed $marker -Expected $markerStage)
    $marker.preSecurityIdentityBarrier = $markerStage
    return [ordered]@{
        records = [ordered]@{ volumeRoot = $root; candidateRoot = $candidate; marker = $marker }
        handles = [ordered]@{
            volumeRoot = $rootTracked; candidateRoot = $candidateTracked; marker = $markerTracked
        }
    }
}

function Get-R4ChildSnapshot {
    param([Parameter(Mandatory)][IntPtr]$Handle)
    try { $entries = @([Mrie.Phase3BR4Audit.Native]::EnumerateDirectory($Handle)) }
    catch [Mrie.Phase3BR4Audit.NativeStatusException] {
        Throw-R4 `
            -ReasonCode 'HANDLE_BOUND_DIRECTORY_ENUMERATION_FAILED' `
            -NtStatus ('0x{0:X8}' -f ([UInt32]$_.Exception.Status))
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'HANDLE_BOUND_DIRECTORY_ENUMERATION_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch { Throw-R4 -ReasonCode 'HANDLE_BOUND_DIRECTORY_ENUMERATION_FAILED' }
    return @(
        foreach ($entry in $entries) {
            [ordered]@{
                name = [string]$entry.Name
                kind = [string]$entry.Kind
                attributes = ConvertTo-R4Hex32 -Value ([UInt32]$entry.Attributes)
                lengthBytes = if ([bool]$entry.HasLength) { [Int64]$entry.LengthBytes } else { $null }
                allocationSize = [Int64]$entry.AllocationSize
                reparsePoint = [bool]$entry.ReparsePoint
                reparseTag = ConvertTo-R4Hex32 -Value ([UInt32]$entry.ReparseTag)
                fileId64 = [string]$entry.FileId64
            }
        }
    )
}

function Read-R4Marker {
    param([Parameter(Mandatory)]$Chain)
    $marker = $Chain.records.marker
    if (
        [bool]$marker.standard.directory -or [bool]$marker.standard.deletePending -or
        [Int64]$marker.standard.endOfFile -ne $script:ExpectedMarkerLength -or
        [UInt32]$marker.standard.numberOfLinks -ne 1 -or
        [string]$marker.reparseTag -cne '0x00000000' -or
        (([Convert]::ToUInt32(([string]$marker.attributes).Substring(2), 16) -band $script:FileAttributeReparsePoint) -ne 0)
    ) { Throw-R4 -ReasonCode 'MARKER_SHAPE_INVALID' -Disposition 'NOT_READY' }
    $script:RuntimeLedger.markerContentReadsAttempted = [int]$script:RuntimeLedger.markerContentReadsAttempted + 1
    try {
        [byte[]]$bytes = [Mrie.Phase3BR4Audit.Native]::ReadExactBytes(
            [IntPtr]$Chain.handles.marker.handle,
            $script:ExpectedMarkerLength
        )
    }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'MARKER_READ_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch { Throw-R4 -ReasonCode 'MARKER_READ_FAILED' }
    $script:RuntimeLedger.markerContentReadsCompleted = [int]$script:RuntimeLedger.markerContentReadsCompleted + 1
    return [ordered]@{
        bytes = $bytes
        length = $bytes.Length
        sha256 = Get-R4Sha256 -Bytes $bytes
        fileId128 = [string]$marker.fileId128
        volumeSerial64 = [string]$marker.volumeSerial64
        readThroughIdentityReconciledNoFollowHandle = $true
        otherContentRead = $false
    }
}

function New-R4Nonce {
    [byte[]]$bytes = [byte[]]::new(32)
    $rng = [Security.Cryptography.RNGCryptoServiceProvider]::new()
    try { $rng.GetBytes($bytes) }
    finally { $rng.Dispose() }
    return [BitConverter]::ToString($bytes).Replace('-', '')
}

function Get-R4HelperGatePublic {
    param([Parameter(Mandatory)][Collections.IDictionary]$Gate)
    return [ordered]@{
        schema = [string]$Gate['schema']
        attempt_id = [string]$Gate['attempt_id']
        audit_source_sha256 = [string]$Gate['audit_source_sha256']
        controller_handoff_sha256 = [string]$Gate['controller_handoff_sha256']
        nonce_sha256 = Get-R4Sha256 -Bytes ([Text.Encoding]::ASCII.GetBytes([string]$Gate['nonce']))
    }
}

function Test-R4HelperScope {
    param([Parameter(Mandatory)]$Record)
    foreach ($field in @(
        'marker_content_read', 'destination_namespace_enumeration',
        'recursive_enumeration', 'mutation', 'network', 'uac',
        'privilege_enablement'
    )) {
        if ($Record -is [Collections.IDictionary]) {
            if (-not $Record.Contains($field)) { return $false }
            $value = $Record[$field]
        }
        else {
            $property = $Record.PSObject.Properties[$field]
            if ($null -eq $property) { return $false }
            $value = $property.Value
        }
        if ($value -isnot [bool] -or [bool]$value) {
            return $false
        }
    }
    return $true
}

function Invoke-R4StorageHelper {
    param(
        [Parameter(Mandatory)][scriptblock]$HelperScript,
        [Parameter(Mandatory)][Collections.IDictionary]$Gate,
        [ValidateSet('storageFirst', 'storageSecond')][string]$EvidenceSlot
    )
    $script:RuntimeLedger.storageHelperInvocationsAttempted = [int]$script:RuntimeLedger.storageHelperInvocationsAttempted + 1
    $rawOutput = @()
    try {
        $rawOutput = @(& $HelperScript -InvocationGate $Gate)
    }
    catch {
        $rawOutput = @(
            [ordered]@{
                schema = 'mrie.phase3b.r4.storage-observation.v1'
                status = 'ERROR'
                started_at_utc = $null
                completed_at_utc = [DateTime]::UtcNow.ToString('o')
                failed_stage = 'IN_MEMORY_INVOCATION'
                failure_disposition = 'DATA_INSUFFICIENT'
                reason_code = 'STORAGE_HELPER_IN_MEMORY_INVOCATION_FAILED'
                invocation_gate = Get-R4HelperGatePublic -Gate $Gate
                marker_content_read = $false
                destination_namespace_enumeration = $false
                recursive_enumeration = $false
                mutation = $false
                network = $false
                uac = $false
                privilege_enablement = $false
            }
        )
    }
    if ($rawOutput.Count -ne 1) {
        $record = [ordered]@{
            schema = 'mrie.phase3b.r4.storage-observation.v1'
            status = 'ERROR'
            failed_stage = 'OUTPUT_CARDINALITY'
            failure_disposition = 'DATA_INSUFFICIENT'
            reason_code = 'STORAGE_HELPER_OUTPUT_CARDINALITY_INVALID'
            invocation_gate = Get-R4HelperGatePublic -Gate $Gate
            marker_content_read = $false
            destination_namespace_enumeration = $false
            recursive_enumeration = $false
            mutation = $false
            network = $false
            uac = $false
            privilege_enablement = $false
        }
    }
    else { $record = $rawOutput[0] }

    # Preserve even ERROR/untrusted observations before adjudicating them.
    $script:PartialEvidence[$EvidenceSlot] = $record
    $script:RuntimeLedger.storageHelperInvocationsCompleted = [int]$script:RuntimeLedger.storageHelperInvocationsCompleted + 1

    if ($null -eq $record -or [string]$record.schema -cne 'mrie.phase3b.r4.storage-observation.v1') {
        Throw-R4 -ReasonCode 'STORAGE_HELPER_SCHEMA_INVALID'
    }
    if (-not (Test-R4HelperScope -Record $record)) {
        Throw-R4 -ReasonCode 'STORAGE_HELPER_SCOPE_DECLARATION_INVALID'
    }
    $expectedGate = Get-R4HelperGatePublic -Gate $Gate
    if ((ConvertTo-R4Json $record.invocation_gate) -cne (ConvertTo-R4Json $expectedGate)) {
        Throw-R4 -ReasonCode 'STORAGE_HELPER_GATE_ECHO_MISMATCH'
    }
    if ([string]$record.status -ceq 'OBSERVED') { return $record }
    if ([string]$record.status -ceq 'ERROR') {
        $reason = [string]$record.reason_code
        $disposition = [string]$record.failure_disposition
        if ($reason -cnotmatch '\A[A-Z][A-Z0-9_]{0,95}\z' -or $disposition -notin @('NOT_READY', 'DATA_INSUFFICIENT')) {
            Throw-R4 -ReasonCode 'STORAGE_HELPER_ERROR_ENVELOPE_INVALID'
        }
        Throw-R4 -ReasonCode $reason -Disposition $disposition
    }
    Throw-R4 -ReasonCode 'STORAGE_HELPER_STATUS_INVALID'
}

function Test-R4ScalarArrayEqual {
    param($Left, $Right)
    $leftArray = @($Left)
    $rightArray = @($Right)
    if ($leftArray.Count -ne $rightArray.Count) { return $false }
    for ($index = 0; $index -lt $leftArray.Count; $index++) {
        if ([string]$leftArray[$index] -cne [string]$rightArray[$index]) { return $false }
    }
    return $true
}

function Get-R4StorageProjectionJson {
    param([Parameter(Mandatory)]$Snapshot)
    $projection = [ordered]@{
        schema = $Snapshot.schema
        status = $Snapshot.status
        frozen_expected = $Snapshot.frozen_expected
        trusted_runtime = $Snapshot.trusted_runtime
        invocation_gate = $Snapshot.invocation_gate
        disks = @($Snapshot.disks)
        partitions = @($Snapshot.partitions)
        volumes = @(
            foreach ($volume in @($Snapshot.volumes)) {
                [ordered]@{
                    unique_id = $volume.unique_id
                    object_id = $volume.object_id
                    path = $volume.path
                    drive_letter = $volume.drive_letter
                    label = $volume.label
                    filesystem = $volume.filesystem
                    allocation_unit_size = $volume.allocation_unit_size
                    size_bytes = $volume.size_bytes
                    drive_type = $volume.drive_type
                    health_status = $volume.health_status
                    operational_status = @($volume.operational_status)
                }
            }
        )
        physical_disks = @($Snapshot.physical_disks)
        associated_storage_pools = @($Snapshot.associated_storage_pools)
        associated_virtual_disks = @($Snapshot.associated_virtual_disks)
        pnp_devices = @($Snapshot.pnp_devices)
        win32_disks = @($Snapshot.win32_disks)
        marker_content_read = $Snapshot.marker_content_read
        destination_namespace_enumeration = $Snapshot.destination_namespace_enumeration
        recursive_enumeration = $Snapshot.recursive_enumeration
        mutation = $Snapshot.mutation
        network = $Snapshot.network
        uac = $Snapshot.uac
        privilege_enablement = $Snapshot.privilege_enablement
    }
    return ConvertTo-R4Json -Value $projection -Depth 20
}

function Add-R4Check {
    param(
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers,
        [Parameter(Mandatory)][string]$Id,
        [Parameter(Mandatory)][bool]$Condition,
        [Parameter(Mandatory)][string]$Summary,
        [switch]$Unknown
    )
    $status = if ($Condition) { 'PASS' } elseif ($Unknown) { 'UNKNOWN' } else { 'BLOCKING' }
    [void]$Checks.Add([ordered]@{ id = $Id; status = $status; summary = $Summary })
    if (-not $Condition -and -not $Unknown) { [void]$Blockers.Add($Id) }
}

function Test-R4StorageEvidence {
    param(
        [Parameter(Mandatory)]$First,
        [Parameter(Mandatory)]$Second,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    if ([string]$First.status -cne 'OBSERVED' -or [string]$Second.status -cne 'OBSERVED') {
        [void]$Unknown.Add('STORAGE_OBSERVATION_INCOMPLETE')
        return
    }
    $expectedCommandPaths = [ordered]@{
        'Storage\Get-Disk' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'Storage\Get-Partition' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'Storage\Get-Volume' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'Storage\Get-PhysicalDisk' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'Storage\Get-StoragePool' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'Storage\Get-VirtualDisk' = $script:ExpectedModuleRoot + '\Storage\Storage.psd1'
        'PnpDevice\Get-PnpDevice' = $script:ExpectedModuleRoot + '\PnpDevice\PnpDevice.psd1'
        'CimCmdlets\Get-CimInstance' = $script:ExpectedModuleRoot + '\CimCmdlets\CimCmdlets.psd1'
    }
    $runtime = $First.trusted_runtime
    $commands = @($runtime.commands)
    $runtimeOkay = (
        (Test-R4SameString $runtime.process_path $script:ExpectedPowerShellExe) -and
        [int]$runtime.process_bits -eq 64 -and
        [string]$runtime.powershell_version -cmatch '\A5\.1(?:\.\d+){1,2}\z' -and
        (Test-R4SameString $runtime.powershell_home $script:ExpectedPowerShellHome) -and
        [string]$runtime.language_mode -ceq 'FullLanguage' -and
        (Test-R4SameString $runtime.module_root $script:ExpectedModuleRoot) -and
        $commands.Count -eq $expectedCommandPaths.Count
    )
    if ($runtimeOkay) {
        foreach ($entry in $expectedCommandPaths.GetEnumerator()) {
            $matches = @($commands | Where-Object { [string]$_.name -ceq [string]$entry.Key })
            if (
                $matches.Count -ne 1 -or
                -not (Test-R4SameString $matches[0].module_path $entry.Value) -or
                [string]::IsNullOrWhiteSpace([string]$matches[0].module_name) -or
                [string]::IsNullOrWhiteSpace([string]$matches[0].module_version)
            ) { $runtimeOkay = $false; break }
        }
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'R4-TRUSTED-RUNTIME-01' -Condition $runtimeOkay -Summary 'Only frozen 64-bit System32 Windows PowerShell modules supply storage queries.'

    $disks = @($First.disks)
    $diskOkay = $disks.Count -eq 1
    if ($diskOkay) {
        $disk = $disks[0]
        $diskOkay = (
            [string]$disk.friendly_name -ceq $script:ExpectedFriendlyName -and
            [string]$disk.serial_number -ceq $script:ExpectedSerial -and
            [string]$disk.unique_id -ceq $script:ExpectedUniqueId -and
            [string]$disk.path -ceq $script:ExpectedDevicePath -and
            [string]$disk.location -ceq $script:ExpectedLocation -and
            [string]$disk.bus_type -ceq 'NVMe' -and
            (Test-R4SameString $disk.guid $script:ExpectedDiskGuid) -and
            [string]$disk.partition_style -ceq 'GPT' -and [int]$disk.partition_count -eq 2 -and
            [UInt64]$disk.size_bytes -eq $script:ExpectedDiskSize -and
            [UInt32]$disk.logical_sector_size -eq 512 -and [UInt32]$disk.physical_sector_size -eq 4096 -and
            [UInt64]$disk.largest_free_extent -eq 0 -and
            (-not [bool]$disk.is_boot) -and (-not [bool]$disk.is_system) -and
            (-not [bool]$disk.is_offline) -and (-not [bool]$disk.is_read_only) -and
            (-not [bool]$disk.is_clustered) -and (-not [bool]$disk.is_highly_available) -and
            [string]$disk.health_status -ceq 'Healthy' -and
            'Online' -cin @($disk.operational_status)
        )
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-DISK-01' -Condition $diskOkay -Summary 'Exact Samsung disk identity and safe role state.'

    $partitions = @($First.partitions)
    $msr = @($partitions | Where-Object { Test-R4SameString $_.guid $script:ExpectedMsrGuid })
    $data = @($partitions | Where-Object { Test-R4SameString $_.guid $script:ExpectedDataGuid })
    $partitionOkay = $partitions.Count -eq 2 -and $msr.Count -eq 1 -and $data.Count -eq 1
    if ($partitionOkay) {
        $msrPaths = @($msr[0].access_paths)
        $dataPaths = @($data[0].access_paths)
        $unapproved = @($dataPaths | Where-Object {
            (-not (Test-R4SameString $_ 'M:\')) -and (-not (Test-R4SameString $_ $script:ExpectedVolumeGuid))
        })
        $partitionOkay = (
            (Test-R4SameString $msr[0].gpt_type '{E3C9E316-0B5C-4DB8-817D-F92DF00215AE}') -and
            [string]$msr[0].type -ceq 'Reserved' -and
            [UInt64]$msr[0].offset -eq $script:ExpectedMsrOffset -and
            [UInt64]$msr[0].size_bytes -eq $script:ExpectedMsrSize -and
            [string]::IsNullOrEmpty([string]$msr[0].drive_letter) -and $msrPaths.Count -eq 0 -and
            [int]$data[0].number -eq 2 -and
            (Test-R4SameString $data[0].gpt_type '{EBD0A0A2-B9E5-4433-87C0-68B6B72699C7}') -and
            [UInt64]$data[0].offset -eq $script:ExpectedDataOffset -and
            [UInt64]$data[0].size_bytes -eq $script:ExpectedDataSize -and
            (Test-R4SameString $data[0].drive_letter 'M') -and
            @($dataPaths | Where-Object { Test-R4SameString $_ 'M:\' }).Count -eq 1 -and
            $unapproved.Count -eq 0 -and
            (-not [bool]$data[0].is_active) -and (-not [bool]$data[0].is_boot) -and
            (-not [bool]$data[0].is_hidden) -and (-not [bool]$data[0].is_offline) -and
            (-not [bool]$data[0].is_read_only) -and (-not [bool]$data[0].is_system) -and
            (-not [bool]$data[0].is_shadow_copy)
        )
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-PARTITIONS-01' -Condition $partitionOkay -Summary 'Exact MSR and Basic Data layout.'

    $volumes = @($First.volumes)
    $physical = @($First.physical_disks)
    $volumeOkay = $volumes.Count -eq 1 -and $physical.Count -eq 1
    if ($volumeOkay) {
        $volume = $volumes[0]
        $diskPhysical = $physical[0]
        $volumeOkay = (
            (Test-R4SameString $volume.unique_id $script:ExpectedVolumeGuid) -and
            (Test-R4SameString $volume.path $script:ExpectedVolumeGuid) -and
            [string]$volume.object_id -ceq $script:ExpectedVolumeObjectId -and
            (Test-R4SameString $volume.drive_letter 'M') -and
            [string]$volume.label -ceq $script:ExpectedVolumeLabel -and
            [string]$volume.filesystem -ceq 'NTFS' -and
            [UInt32]$volume.allocation_unit_size -eq 4096 -and
            [UInt64]$volume.size_bytes -eq $script:ExpectedVolumeSize -and
            [string]$volume.drive_type -ceq 'Fixed' -and [string]$volume.health_status -ceq 'Healthy' -and
            'OK' -cin @($volume.operational_status) -and
            [string]$diskPhysical.friendly_name -ceq $script:ExpectedFriendlyName -and
            [string]$diskPhysical.serial_number -ceq $script:ExpectedSerial -and
            [string]$diskPhysical.unique_id -ceq $script:ExpectedUniqueId -and
            [string]$diskPhysical.bus_type -ceq 'NVMe' -and [string]$diskPhysical.media_type -ceq 'SSD' -and
            [UInt64]$diskPhysical.size_bytes -eq $script:ExpectedDiskSize -and
            [string]$diskPhysical.health_status -ceq 'Healthy' -and
            'OK' -cin @($diskPhysical.operational_status) -and (-not [bool]$diskPhysical.is_partial) -and
            @($First.associated_storage_pools | Where-Object { -not [bool]$_.is_primordial }).Count -eq 0 -and
            @($First.associated_virtual_disks).Count -eq 0
        )
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-01' -Condition $volumeOkay -Summary 'Exact dedicated fixed NTFS volume and backing state.'

    $pnp = @($First.pnp_devices)
    $win32 = @($First.win32_disks)
    $corroborationOkay = (
        $pnp.Count -eq 1 -and $win32.Count -eq 1 -and
        [string]$pnp[0].instance_id -ceq $script:ExpectedPnpId -and
        [string]$pnp[0].friendly_name -ceq $script:ExpectedFriendlyName -and
        [string]$pnp[0].class -ceq 'DiskDrive' -and [string]$pnp[0].status -ceq 'OK' -and
        [string]$win32[0].model -ceq $script:ExpectedFriendlyName -and
        [string]$win32[0].firmware -ceq $script:ExpectedFirmware -and
        [string]$win32[0].serial_number -ceq $script:ExpectedSerial -and
        [string]$win32[0].pnp_device_id -ceq $script:ExpectedPnpId -and
        [string]$win32[0].media_type -ceq 'Fixed hard disk media' -and
        [UInt64]$win32[0].size_bytes -eq $script:ExpectedDiskSize
    )
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-CORROBORATION-01' -Condition $corroborationOkay -Summary 'PnP and Win32 identity agree.'

    $stable = (Get-R4StorageProjectionJson $First) -ceq (Get-R4StorageProjectionJson $Second)
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-STABILITY-01' -Condition $stable -Summary 'Two complete storage snapshots agree.'
}

function ConvertTo-R4SnapshotIndex {
    param($Entries)
    $index = [Collections.Generic.Dictionary[string, object]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($entry in @($Entries)) {
        $name = [string]$entry.name
        if ([string]::IsNullOrEmpty($name) -or $index.ContainsKey($name)) {
            Throw-R4 -ReasonCode 'CHILD_SNAPSHOT_NAME_INVALID'
        }
        $index.Add($name, $entry)
    }
    return ,$index
}

function Test-R4ChildrenEvidence {
    param(
        [Parameter(Mandatory)]$Native,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    try {
        $firstRoot = ConvertTo-R4SnapshotIndex $Native.childrenFirst.volumeRoot
        $firstCandidate = ConvertTo-R4SnapshotIndex $Native.childrenFirst.candidateRoot
        $secondRoot = ConvertTo-R4SnapshotIndex $Native.childrenSecond.volumeRoot
        $secondCandidate = ConvertTo-R4SnapshotIndex $Native.childrenSecond.candidateRoot
        $finalRoot = ConvertTo-R4SnapshotIndex $Native.childrenRetainedFinal.volumeRoot
        $finalCandidate = ConvertTo-R4SnapshotIndex $Native.childrenRetainedFinal.candidateRoot
    }
    catch {
        [void]$Unknown.Add('HANDLE_BOUND_CHILD_SNAPSHOT_INVALID')
        return
    }
    if (
        $firstRoot.ContainsKey('.dropbox.device') -or
        $secondRoot.ContainsKey('.dropbox.device') -or
        $finalRoot.ContainsKey('.dropbox.device')
    ) {
        [void]$Blockers.Add('UNAPPROVED_DROPBOX_DEVICE_REAPPEARED')
    }
    $expectedRootNames = @(@($script:CandidateComponent, 'System Volume Information') | Sort-Object)
    $expectedCandidateNames = @($script:MarkerComponent)
    $snapshots = @(
        [ordered]@{ root = $firstRoot; candidate = $firstCandidate; chain = $Native.canonical },
        [ordered]@{ root = $secondRoot; candidate = $secondCandidate; chain = $Native.reopened },
        [ordered]@{ root = $finalRoot; candidate = $finalCandidate; chain = $Native.retained }
    )
    $shapeOkay = $true
    foreach ($snapshot in $snapshots) {
        $rootNames = @($snapshot.root.Keys | Sort-Object)
        $candidateNames = @($snapshot.candidate.Keys | Sort-Object)
        $hasExactNames = (
            (Test-R4ScalarArrayEqual $rootNames $expectedRootNames) -and
            (Test-R4ScalarArrayEqual $candidateNames $expectedCandidateNames)
        )
        if (-not $hasExactNames) {
            $shapeOkay = $false
            continue
        }
        if (
            [string]$snapshot.root[$script:CandidateComponent].kind -cne 'DIRECTORY' -or
            [string]$snapshot.root['System Volume Information'].kind -cne 'DIRECTORY' -or
            [string]$snapshot.candidate[$script:MarkerComponent].kind -cne 'FILE' -or
            [Int64]$snapshot.candidate[$script:MarkerComponent].lengthBytes -ne $script:ExpectedMarkerLength -or
            [bool]$snapshot.root[$script:CandidateComponent].reparsePoint -or
            [bool]$snapshot.root['System Volume Information'].reparsePoint -or
            [bool]$snapshot.candidate[$script:MarkerComponent].reparsePoint -or
            [string]$snapshot.root[$script:CandidateComponent].reparseTag -cne '0x00000000' -or
            [string]$snapshot.root['System Volume Information'].reparseTag -cne '0x00000000' -or
            [string]$snapshot.candidate[$script:MarkerComponent].reparseTag -cne '0x00000000' -or
            [string]$snapshot.root[$script:CandidateComponent].fileId64 -cne [string]$snapshot.chain.candidateRoot.fileId64 -or
            [string]$snapshot.candidate[$script:MarkerComponent].fileId64 -cne [string]$snapshot.chain.marker.fileId64
        ) { $shapeOkay = $false }
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-CHILDREN-01' -Condition $shapeOkay -Summary 'Only approved immediate children exist in handle-bound snapshots.'
    $firstJson = ConvertTo-R4Json @($Native.childrenFirst)
    $stable = (
        $firstJson -ceq (ConvertTo-R4Json @($Native.childrenSecond)) -and
        $firstJson -ceq (ConvertTo-R4Json @($Native.childrenRetainedFinal))
    )
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-VOLUME-CHILD-STABILITY-01' -Condition $stable -Summary 'Three handle-bound immediate-child snapshots agree while the first canonical ancestor chain remains retained.'
}

function Test-R4SecurityShape {
    param(
        [ValidateSet('volumeRoot', 'candidateRoot', 'marker')][string]$Label,
        [Parameter(Mandatory)]$Security
    )
    if ([string]::IsNullOrEmpty([string]$Security.ownerSid) -or [string]::IsNullOrEmpty([string]$Security.primaryGroupSid)) {
        return [ordered]@{ blocked = $false; unknown = $true }
    }
    if ([string]$Security.ownerSid -cne $script:ExpectedCustodianSid) {
        return [ordered]@{ blocked = $true; unknown = $false }
    }
    if (
        -not [bool]$Security.daclPresent -or [bool]$Security.nullDacl -or
        -not [bool]$Security.daclCanonical -or [int]$Security.omittedAceCount -ne 0 -or
        @($Security.ambiguities).Count -ne 0 -or @($Security.broadPrincipalDangerousAllows).Count -ne 0
    ) { return [ordered]@{ blocked = $true; unknown = $false } }
    $aces = @($Security.aces)
    $sids = @($aces | ForEach-Object { [string]$_.sid } | Sort-Object)
    $expectedSids = @(@(
        $script:ExpectedCustodianSid,
        $script:SystemSid,
        $script:AdministratorsSid
    ) | Sort-Object)
    if (
        $aces.Count -ne 3 -or
        -not (Test-R4ScalarArrayEqual $sids $expectedSids) -or
        @($aces | Where-Object { [string]$_.qualifier -cne 'ALLOW' }).Count -ne 0
    ) { return [ordered]@{ blocked = $true; unknown = $false } }

    if ($Label -ceq 'volumeRoot') {
        $expectedMasks = @{
            $script:ExpectedCustodianSid = ('0x{0:X8}' -f $script:ExpectedVolumeCustodianAccess)
            $script:SystemSid = ('0x{0:X8}' -f $script:FileAllAccess)
            $script:AdministratorsSid = ('0x{0:X8}' -f $script:FileAllAccess)
        }
        if (-not [bool]$Security.daclProtected -or [int]$Security.inheritedAceCount -ne 0) {
            return [ordered]@{ blocked = $true; unknown = $false }
        }
        foreach ($ace in $aces) {
            if (
                [string]$ace.flags -cne '0x00' -or [bool]$ace.inherited -or
                [string]$ace.mask -cne [string]$expectedMasks[[string]$ace.sid]
            ) { return [ordered]@{ blocked = $true; unknown = $false } }
        }
    }
    elseif ($Label -ceq 'candidateRoot') {
        if (-not [bool]$Security.daclProtected -or [int]$Security.inheritedAceCount -ne 0) {
            return [ordered]@{ blocked = $true; unknown = $false }
        }
        foreach ($ace in $aces) {
            if (
                [string]$ace.flags -cne '0x03' -or [bool]$ace.inherited -or
                [string]$ace.mask -cne ('0x{0:X8}' -f $script:FileAllAccess)
            ) { return [ordered]@{ blocked = $true; unknown = $false } }
        }
    }
    else {
        if ([bool]$Security.daclProtected -or [int]$Security.inheritedAceCount -ne 3) {
            return [ordered]@{ blocked = $true; unknown = $false }
        }
        foreach ($ace in $aces) {
            if (
                -not [bool]$ace.inherited -or [bool]$ace.inheritOnly -or
                [string]$ace.flags -cne '0x10' -or
                [string]$ace.mask -cne ('0x{0:X8}' -f $script:FileAllAccess)
            ) { return [ordered]@{ blocked = $true; unknown = $false } }
        }
    }
    $access = $Security.currentTokenOwnerDaclAccessCheck
    if ($null -eq $access) { return [ordered]@{ blocked = $false; unknown = $true } }
    foreach ($readRight in @('READ_DATA_OR_LIST_DIRECTORY', 'READ_ATTRIBUTES', 'READ_CONTROL')) {
        if (-not [bool]$access[$readRight]) { return [ordered]@{ blocked = $true; unknown = $false } }
    }
    if ($Label -ceq 'volumeRoot') {
        $expectedDangerous = [ordered]@{
            ADD_FILE_OR_WRITE_DATA = $false
            ADD_SUBDIRECTORY_OR_APPEND_DATA = $false
            WRITE_EA = $false
            DELETE_CHILD = $false
            WRITE_ATTRIBUTES = $false
            DELETE = $false
            WRITE_DAC = $true
            WRITE_OWNER = $false
        }
        foreach ($entry in $expectedDangerous.GetEnumerator()) {
            if ([bool]$access[[string]$entry.Key] -ne [bool]$entry.Value) {
                return [ordered]@{ blocked = $true; unknown = $false }
            }
        }
    }
    else {
        foreach ($right in $script:DangerousRights.Keys) {
            if (-not [bool]$access[[string]$right]) { return [ordered]@{ blocked = $true; unknown = $false } }
        }
    }
    $optional = $Security.optionalSystemSecurity
    if ($null -eq $optional -or [bool]$optional.privilegeEnabledByAudit) {
        return [ordered]@{ blocked = $false; unknown = $true }
    }
    $mandatory = $optional.mandatoryLabel
    if ($null -eq $mandatory -or [string]$mandatory.descriptorSha256 -cnotmatch '\A[A-F0-9]{64}\z') {
        return [ordered]@{ blocked = $false; unknown = $true }
    }
    if ([string]$mandatory.status -ceq 'OBSERVED') {
        $labelSafe = (
            [int]$mandatory.aceCount -eq 1 -and [string]$mandatory.aceFlags -ceq '0x00' -and
            [string]$mandatory.policyMask -ceq '0x00000001' -and
            [string]$mandatory.integritySid -ceq 'S-1-16-8192' -and [int]$mandatory.integrityRid -eq 8192
        )
    }
    elseif ([string]$mandatory.status -ceq 'OBSERVED_ABSENT') {
        $labelSafe = (
            [int]$mandatory.aceCount -eq 0 -and
            [string]$mandatory.implicitObjectIntegritySid -ceq 'S-1-16-8192' -and
            [int]$mandatory.implicitObjectIntegrityRid -eq 8192 -and
            [string]$mandatory.implicitObjectPolicyMask -ceq '0x00000001' -and
            [string]$mandatory.objectLabelSource -ceq 'WINDOWS_IMPLICIT_MEDIUM_DEFAULT'
        )
    }
    else { return [ordered]@{ blocked = $false; unknown = $true } }
    if (-not $labelSafe) { return [ordered]@{ blocked = $true; unknown = $false } }
    return [ordered]@{ blocked = $false; unknown = $false }
}

function Test-R4NativeEvidence {
    param(
        [Parameter(Mandatory)]$Native,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    $chains = @(
        $Native.canonical,
        $Native.alias,
        $Native.retained,
        $Native.reopened,
        $Native.reopenedFinal
    )
    if (@($chains | Where-Object { $null -eq $_ }).Count -ne 0) {
        [void]$Unknown.Add('NATIVE_CHAIN_INCOMPLETE')
        return
    }
    $objectIds = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $volumeSerials = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $identitiesOkay = $true
    $shareModesOkay = $true
    $securityBlocked = $false
    $securityUnknown = $false
    foreach ($label in @('volumeRoot', 'candidateRoot', 'marker')) {
        $records = @($chains | ForEach-Object { $_[$label] })
        $first = $records[0]
        [void]$objectIds.Add([string]$first.fileId128)
        [void]$volumeSerials.Add([string]$first.volumeSerial64)
        foreach ($record in $records) {
            if (
                [string]$record.fileId128 -cne [string]$first.fileId128 -or
                [string]$record.fileId64 -cne [string]$first.fileId64 -or
                [string]$record.volumeSerial64 -cne [string]$first.volumeSerial64 -or
                (Normalize-R4GuidPath $record.finalGuidPath) -cne (Normalize-R4GuidPath (Get-R4ExpectedGuidPath $label)) -or
                [string]$record.bindingSha256 -cne [string]$first.bindingSha256
            ) { $identitiesOkay = $false }
            if ([string]$record.openShareMode -cne '0x00000001') {
                $shareModesOkay = $false
            }
        }
        [UInt32]$attributes = [Convert]::ToUInt32(([string]$first.attributes).Substring(2), 16)
        [UInt32]$unsafe = $script:FileAttributeReparsePoint -bor $script:FileAttributeSparse -bor $script:FileAttributeCompressed -bor $script:FileAttributeEncrypted
        if (
            ($attributes -band $unsafe) -ne 0 -or [string]$first.reparseTag -cne '0x00000000' -or
            [string]$first.volume.filesystemName -cne 'NTFS' -or
            [string]$first.volume.label -cne $script:ExpectedVolumeLabel -or
            [string]$first.volume.serial32 -cne ([string]$first.volumeSerial64).Substring(8) -or
            [bool]$first.standard.deletePending
        ) { $identitiesOkay = $false }
        if ($label -ceq 'marker') {
            if (
                [bool]$first.standard.directory -or [Int64]$first.standard.endOfFile -ne $script:ExpectedMarkerLength -or
                [UInt32]$first.standard.numberOfLinks -ne 1
            ) { $identitiesOkay = $false }
        }
        elseif (-not [bool]$first.standard.directory) { $identitiesOkay = $false }
        $securityShape = Test-R4SecurityShape -Label $label -Security $first.security
        if ([bool]$securityShape.blocked) { $securityBlocked = $true }
        if ([bool]$securityShape.unknown) { $securityUnknown = $true }
    }
    $identitiesOkay = $identitiesOkay -and $objectIds.Count -eq 3 -and $volumeSerials.Count -eq 1
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-IDENTITY-01' -Condition $identitiesOkay -Summary 'No-follow GUID/M chains retain exact native identities.'
    $shareBarrierOkay = (
        $shareModesOkay -and
        [bool]$Native.retainedCanonicalShareBarrierEstablished -and
        [bool]$Native.retainedCanonicalShareBarrierHeldThroughThirdRead -and
        [int]$Native.markerContentReadsAttempted -eq 3 -and
        [int]$Native.markerContentReadsCompleted -eq 3
    )
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-SHARE-BARRIER-01' -Condition $shareBarrierOkay -Summary 'Every destination handle allows sharing for reads only, and the first canonical ancestor chain remains open through the third marker read.'
    $securityIndeterminate = (-not $securityBlocked) -and $securityUnknown
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-ACL-01-R4' -Condition (-not $securityBlocked -and -not $securityUnknown) -Summary 'Exact practical owner/DACL/co-controller model and current-token access.' -Unknown:$securityIndeterminate
    if ($securityUnknown) { [void]$Unknown.Add('SECURITY_SEMANTICS_INCOMPLETE') }
}

function Test-R4AliasEvidence {
    param(
        [Parameter(Mandatory)]$Aliases,
        [Parameter(Mandatory)]$Native,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    if ($null -eq $Aliases.first -or $null -eq $Aliases.second) {
        [void]$Unknown.Add('ALIAS_OR_NATIVE_SNAPSHOTS_MISSING')
        return
    }
    $condition = (
        (Test-R4AliasObservationMatches $Aliases.first $Native.retained.volumeRoot) -and
        (Test-R4AliasObservationMatches $Aliases.second $Native.reopenedFinal.volumeRoot)
    )
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-ALIAS-01' -Condition $condition -Summary 'Mount-manager, DOS-device, SUBST, and SMB views reconcile to the retained canonical chains and only M:.'
    $stable = (ConvertTo-R4Json $Aliases.first) -ceq (ConvertTo-R4Json $Aliases.second)
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-ALIAS-STABILITY-01' -Condition $stable -Summary 'Pre-open and final WNet, DOS-device, and mount-manager snapshots agree.'
}

function ConvertTo-R4MarkerEvidence {
    param(
        [Parameter(Mandatory)]$FirstRead,
        [Parameter(Mandatory)]$SecondRead,
        [Parameter(Mandatory)]$ThirdRead
    )
    $firstBase64 = [Convert]::ToBase64String([byte[]]$FirstRead.bytes)
    $secondBase64 = [Convert]::ToBase64String([byte[]]$SecondRead.bytes)
    $thirdBase64 = [Convert]::ToBase64String([byte[]]$ThirdRead.bytes)
    $bytesEqual = (
        [int]$FirstRead.length -eq [int]$SecondRead.length -and
        [int]$FirstRead.length -eq [int]$ThirdRead.length -and
        $firstBase64 -ceq $secondBase64 -and
        $firstBase64 -ceq $thirdBase64
    )
    $record = $null
    $parseStatus = 'INVALID'
    if ($bytesEqual -and [string]$FirstRead.sha256 -ceq $script:ExpectedMarkerSha256) {
        try {
            $text = ConvertTo-R4Utf8Strict -Bytes ([byte[]]$FirstRead.bytes)
            $record = Microsoft.PowerShell.Utility\ConvertFrom-Json -InputObject $text -ErrorAction Stop
            $parseStatus = 'PARSED'
        }
        catch {
            $record = $null
            $parseStatus = 'INVALID'
        }
    }
    return [ordered]@{
        first = [ordered]@{
            length = [int]$FirstRead.length; sha256 = [string]$FirstRead.sha256; base64 = $firstBase64
            fileId128 = [string]$FirstRead.fileId128; volumeSerial64 = [string]$FirstRead.volumeSerial64
            readThroughIdentityReconciledNoFollowHandle = [bool]$FirstRead.readThroughIdentityReconciledNoFollowHandle
        }
        second = [ordered]@{
            length = [int]$SecondRead.length; sha256 = [string]$SecondRead.sha256; base64 = $secondBase64
            fileId128 = [string]$SecondRead.fileId128; volumeSerial64 = [string]$SecondRead.volumeSerial64
            readThroughIdentityReconciledNoFollowHandle = [bool]$SecondRead.readThroughIdentityReconciledNoFollowHandle
        }
        third = [ordered]@{
            length = [int]$ThirdRead.length; sha256 = [string]$ThirdRead.sha256; base64 = $thirdBase64
            fileId128 = [string]$ThirdRead.fileId128; volumeSerial64 = [string]$ThirdRead.volumeSerial64
            readThroughIdentityReconciledNoFollowHandle = [bool]$ThirdRead.readThroughIdentityReconciledNoFollowHandle
        }
        exactBytesEqual = $bytesEqual
        parseStatus = $parseStatus
        record = $record
        otherContentRead = $false
    }
}

function Test-R4MarkerEvidence {
    param(
        [Parameter(Mandatory)]$Marker,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Blockers
    )
    $record = $Marker.record
    $keys = if ($null -eq $record) { @() } else { @($record.PSObject.Properties.Name | Sort-Object) }
    $expectedKeys = @(
        'schema_version', 'state', 'created_at_utc', 'authoritative_root',
        'candidate_root', 'canonical_candidate_root', 'disk_serial',
        'disk_unique_id', 'disk_guid', 'msr_partition_guid', 'partition_guid',
        'volume_unique_id', 'volume_object_id', 'volume_label',
        'candidate_is_authoritative', 'migration_authorized', 'cutover_authorized'
    ) | Sort-Object
    $contentOkay = (
        [bool]$Marker.exactBytesEqual -and
        [int]$Marker.first.length -eq $script:ExpectedMarkerLength -and
        [int]$Marker.second.length -eq $script:ExpectedMarkerLength -and
        [int]$Marker.third.length -eq $script:ExpectedMarkerLength -and
        [string]$Marker.first.sha256 -ceq $script:ExpectedMarkerSha256 -and
        [string]$Marker.second.sha256 -ceq $script:ExpectedMarkerSha256 -and
        [string]$Marker.third.sha256 -ceq $script:ExpectedMarkerSha256 -and
        [string]$Marker.first.fileId128 -ceq [string]$Marker.second.fileId128 -and
        [string]$Marker.first.fileId128 -ceq [string]$Marker.third.fileId128 -and
        [string]$Marker.first.volumeSerial64 -ceq [string]$Marker.second.volumeSerial64 -and
        [string]$Marker.first.volumeSerial64 -ceq [string]$Marker.third.volumeSerial64 -and
        [bool]$Marker.first.readThroughIdentityReconciledNoFollowHandle -and
        [bool]$Marker.second.readThroughIdentityReconciledNoFollowHandle -and
        [bool]$Marker.third.readThroughIdentityReconciledNoFollowHandle -and
        [string]$Marker.parseStatus -ceq 'PARSED' -and
        (Test-R4ScalarArrayEqual $keys $expectedKeys)
    )
    if ($contentOkay) {
        $contentOkay = (
            [string]$record.schema_version -ceq 'mrie.non_authoritative_candidate.v1' -and
            [string]$record.state -ceq 'NONAUTHORITATIVE_CANDIDATE' -and
            -not [string]::IsNullOrWhiteSpace([string]$record.created_at_utc) -and
            [string]$record.authoritative_root -ceq $script:AuthoritativeRoot -and
            [string]$record.candidate_root -ceq $script:CandidateAlias -and
            (Test-R4SameString $record.canonical_candidate_root $script:CanonicalCandidate) -and
            [string]$record.disk_serial -ceq $script:ExpectedSerial -and
            [string]$record.disk_unique_id -ceq $script:ExpectedUniqueId -and
            (Test-R4SameString $record.disk_guid $script:ExpectedDiskGuid) -and
            (Test-R4SameString $record.msr_partition_guid $script:ExpectedMsrGuid) -and
            (Test-R4SameString $record.partition_guid $script:ExpectedDataGuid) -and
            (Test-R4SameString $record.volume_unique_id $script:ExpectedVolumeGuid) -and
            [string]$record.volume_object_id -ceq $script:ExpectedVolumeObjectId -and
            [string]$record.volume_label -ceq $script:ExpectedVolumeLabel -and
            $record.candidate_is_authoritative -is [bool] -and (-not [bool]$record.candidate_is_authoritative) -and
            $record.migration_authorized -is [bool] -and (-not [bool]$record.migration_authorized) -and
            $record.cutover_authorized -is [bool] -and (-not [bool]$record.cutover_authorized)
        )
    }
    Add-R4Check -Checks $Checks -Blockers $Blockers -Id 'ROOT-NONAUTH-01' -Condition $contentOkay -Summary 'Three identity-reconciled reads defeat ABA substitution, match the exact non-authoritative marker, and keep migration/cutover false.'
}

function Test-R4TokenAndControllerEvidence {
    param(
        [Parameter(Mandatory)]$Token,
        [Parameter(Mandatory)][Collections.Generic.Dictionary[string, object]]$Controller,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    $privileges = @($Token.relevantPrivileges)
    $tokenOkay = (
        [string]$Token.userSid -ceq $script:ExpectedCustodianSid -and
        (-not [bool]$Token.elevated) -and (-not [bool]$Token.effectiveAdministrator) -and
        [int]$Token.integrityRid -eq 8192 -and [int]$Token.mandatoryPolicy -eq 1 -and
        [string]$Token.mandatoryPolicyMask -ceq '0x00000001' -and
        [int]$Token.elevationType -in @(1, 3) -and
        $privileges.Count -eq $script:RelevantPrivileges.Count -and
        @($privileges | Where-Object { [bool]$_.enabled }).Count -eq 0
    )
    $Checks.Add([ordered]@{
        id = 'R4-TOKEN-01'; status = if ($tokenOkay) { 'PASS' } else { 'UNKNOWN' }
        summary = 'Exact Custodian executes non-elevated at Medium integrity without privilege change.'
    }) | Out-Null
    if (-not $tokenOkay) { [void]$Unknown.Add('AUDIT_TOKEN_OUT_OF_SCOPE') }
    $controllerOkay = (
        [string]$Controller['controller_user_sid'] -ceq [string]$Token.userSid -and
        [string]$Controller['controller_authentication_id'] -ceq [string]$Token.authenticationId -and
        [int]$Controller['controller_integrity_rid'] -eq [int]$Token.integrityRid -and
        [int]$Controller['controller_mandatory_policy'] -eq [int]$Token.mandatoryPolicy -and
        [bool]$Controller['controller_elevated'] -eq [bool]$Token.elevated -and
        [bool]$Controller['controller_effective_admin'] -eq [bool]$Token.effectiveAdministrator -and
        [int]$Controller['controller_elevation_type'] -eq [int]$Token.elevationType -and
        [bool]$Controller['fixture_nonpropagation_proved'] -and
        [bool]$Controller['fixture_negative_control_detected'] -and
        [bool]$Controller['fixture_share_barriers_proved'] -and
        [bool]$Controller['final_reconciliation_complete'] -and
        [Int64]$Controller['mutation_capable_source_handle_count'] -eq 0 -and
        [Int64]$Controller['unknown_or_uninspectable_source_handle_count'] -eq 0 -and
        [Int64]$Controller['controller_destination_handle_count'] -eq 0 -and
        [bool]$Controller['restrictive_root_barrier_held_through_postcheck']
    )
    $Checks.Add([ordered]@{
        id = 'R4-CONTROLLER-RECONCILIATION-01'; status = if ($controllerOkay) { 'PASS' } else { 'UNKNOWN' }
        summary = 'Hash-bound controller fixture, token, barrier, and final source-handle reconciliation passed.'
    }) | Out-Null
    if (-not $controllerOkay) { [void]$Unknown.Add('CONTROLLER_RECONCILIATION_UNPROVEN') }
}

function Test-R4ReferenceState {
    param(
        [Parameter(Mandatory)]$State,
        [Parameter(Mandatory)][Collections.ArrayList]$Checks,
        [Parameter(Mandatory)][Collections.Generic.HashSet[string]]$Unknown
    )
    $condition = (
        [string]$State.status -ceq 'OBSERVED' -and @($State.processes).Count -eq 0 -and
        [UInt32]$State.rebootReasons -eq 0 -and @($State.resources).Count -eq 1 -and
        [string]$State.resources[0] -ceq $script:CanonicalMarker -and
        [string]$State.scopeLimitation -ceq 'CANONICAL_MARKER_FILE_ONLY_DIRECTORIES_NOT_REGISTERED'
    )
    $Checks.Add([ordered]@{
        id = 'ROOT-STATE-01'; status = if ($condition) { 'PASS' } else { 'UNKNOWN' }
        summary = 'No Restart-Manager-detectable reference to the canonical marker remained after audit handles closed.'
    }) | Out-Null
    if (-not $condition) { [void]$Unknown.Add('SCOPED_REFERENCE_STATE_UNRESOLVED') }
}

function Resolve-R4Disposition {
    param([Parameter(Mandatory)]$Evidence)
    $checks = [Collections.ArrayList]::new()
    $blockers = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $unknown = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    Test-R4TokenAndControllerEvidence -Token $Evidence.token -Controller $Evidence.controllerHandoff -Checks $checks -Unknown $unknown
    Test-R4StorageEvidence -First $Evidence.storageFirst -Second $Evidence.storageSecond -Checks $checks -Blockers $blockers -Unknown $unknown
    Test-R4NativeEvidence -Native $Evidence.native -Checks $checks -Blockers $blockers -Unknown $unknown
    Test-R4ChildrenEvidence -Native $Evidence.native -Checks $checks -Blockers $blockers -Unknown $unknown
    Test-R4AliasEvidence -Aliases $Evidence.aliases -Native $Evidence.native -Checks $checks -Blockers $blockers -Unknown $unknown
    Test-R4MarkerEvidence -Marker $Evidence.marker -Checks $checks -Blockers $blockers
    Test-R4ReferenceState -State $Evidence.referencingState -Checks $checks -Unknown $unknown
    $reasons = @($blockers) + @($unknown)
    $reasons = @($reasons | Sort-Object -Unique)
    $disposition = if ($blockers.Count -gt 0) { 'NOT_READY' } elseif ($unknown.Count -gt 0) { 'DATA_INSUFFICIENT' } else { 'READY_FOR_R5_DECISION' }
    return [ordered]@{ disposition = $disposition; checks = @($checks); reasonCodes = @($reasons) }
}

function Get-R4RetainedChain {
    param(
        [Parameter(Mandatory)]$Chain,
        [Parameter(Mandatory)]$TokenContext,
        [ValidateSet('retained', 'reopenedFinal')][string]$Prefix = 'retained'
    )
    return [ordered]@{
        volumeRoot = Get-R4ObjectRecord `
            -Handle ([IntPtr]$Chain.handles.volumeRoot.handle) `
            -Label ($Prefix + '_volume_root') `
            -RequestedPath $script:ExpectedVolumeGuid `
            -TokenContext $TokenContext `
            -OpenShareMode $script:FileShareRead
        candidateRoot = Get-R4ObjectRecord `
            -Handle ([IntPtr]$Chain.handles.candidateRoot.handle) `
            -Label ($Prefix + '_candidate_root') `
            -RequestedPath $script:CanonicalCandidate `
            -TokenContext $TokenContext `
            -OpenShareMode $script:FileShareRead
        marker = Get-R4ObjectRecord `
            -Handle ([IntPtr]$Chain.handles.marker.handle) `
            -Label ($Prefix + '_marker') `
            -RequestedPath $script:CanonicalMarker `
            -TokenContext $TokenContext `
            -OpenShareMode $script:FileShareRead
    }
}

function Get-R4RestartManagerEvidence {
    $script:RuntimeLedger.restartManagerQueryAttempted = $true
    try { $native = [Mrie.Phase3BR4Audit.Native]::CaptureRestartManager($script:CanonicalMarker) }
    catch [ComponentModel.Win32Exception] {
        Throw-R4 -ReasonCode 'RESTART_MANAGER_QUERY_FAILED' -NativeError $_.Exception.NativeErrorCode
    }
    catch { Throw-R4 -ReasonCode 'RESTART_MANAGER_QUERY_FAILED' }
    return [ordered]@{
        status = 'OBSERVED'
        resources = @($script:CanonicalMarker)
        processes = @(
            foreach ($process in @($native.Processes)) {
                [ordered]@{
                    processId = [int]$process.ProcessId
                    applicationName = [string]$process.ApplicationName
                    serviceShortName = [string]$process.ServiceShortName
                    applicationType = [int]$process.ApplicationType
                    applicationStatus = [UInt32]$process.ApplicationStatus
                    terminalSessionId = [UInt32]$process.TerminalSessionId
                    restartable = [bool]$process.Restartable
                }
            }
        )
        rebootReasons = [UInt32]$native.RebootReasons
        scopeLimitation = 'CANONICAL_MARKER_FILE_ONLY_DIRECTORIES_NOT_REGISTERED'
    }
}

function Get-R4OfflineNativeAssemblyBytes {
    if ($Mode -ceq 'ConditionalRun') {
        Throw-R4 -ReasonCode 'OFFLINE_NATIVE_ASSEMBLY_PATH_READ_REJECTED'
    }
    if (-not [IO.File]::Exists($script:ExpectedNativeAssemblyPath)) {
        Throw-R4 -ReasonCode 'OFFLINE_NATIVE_ASSEMBLY_MISSING'
    }
    [byte[]]$bytes = [IO.File]::ReadAllBytes($script:ExpectedNativeAssemblyPath)
    if (
        [UInt64]$bytes.Length -eq 0 -or
        [UInt64]$bytes.Length -gt $script:MaximumNativeAssemblyBytes
    ) {
        Throw-R4 -ReasonCode 'OFFLINE_NATIVE_ASSEMBLY_SIZE_INVALID'
    }
    return ,$bytes
}

function Get-R4ValidationResult {
    [byte[]]$nativeBytes = Get-R4OfflineNativeAssemblyBytes
    [void](Initialize-R4TrustedRuntime -AssemblyBytes $nativeBytes)
    [UInt32]$mutationMask = [Convert]::ToUInt32('F00D0156', 16)
    foreach ($access in @($script:BaseMetadataAccess, $script:DirectoryEnumerationAccess, $script:MarkerReadAccess)) {
        if (([UInt32]$access -band $mutationMask) -ne 0) {
            Throw-R4 -ReasonCode 'METADATA_HANDLE_IS_MUTATION_CAPABLE'
        }
    }
    return [ordered]@{
        schema = 'mrie.phase3b.r4.validation.v1'
        status = 'PASS'
        mode = 'NON_MUTATING_VALIDATE'
        conditionalRunOnly = $true
        inMemoryAuditHelperAndNativeAssemblyBytesRequired = $true
        nativeAssemblySha256 = $script:NativeAssemblySha256
        nativeAssemblyBytes = $script:NativeAssemblyLength
        nativeAssemblyFullName = $script:NativeAssemblyFullName
        nativeAssemblyModuleVersionId = $script:NativeAssemblyModuleVersionId
        nativeAbi = $script:PowerShellRuntime.abi
        liveCompilation = $false
        exactSystem32PowerShellRequired = $true
        stagedAliasIdentityBarrierRequired = $true
        threeIndependentMarkerReadsRequired = $true
        retainedCanonicalShareReadBarrierRequired = $true
        positiveHandleClosureRequiredBeforeFinalQueries = $true
        tokenMandatoryPolicyRequired = 1
        powerShellRuntime = 'Windows PowerShell 5.1 x64 / System32'
        destinationWrite = $false
        network = $false
        uac = $false
        privilegeEnablement = $false
        historicalOrPrivateAccess = $false
    }
}

function Get-R4SelfTestResult {
    [byte[]]$nativeBytes = Get-R4OfflineNativeAssemblyBytes
    [void](Initialize-R4TrustedRuntime -AssemblyBytes $nativeBytes)
    $script:ExecutedSourceSha256 = 'A' * 64
    $script:StorageHelperSha256 = 'B' * 64
    $script:ExecutedSourceLength = 123
    $script:StorageHelperLength = 45
    $fake = [ordered]@{
        schema = 'mrie.phase3b.dropbox-remediation.r4-handoff.v1'
        attempt_id = 'a' * 32
        r4_authorized = $true
        source_prevention_complete = $true
        exact_delete_complete = $true
        postcheck_absent = $true
        other_deletion = $false
        candidate_content_read = $false
        migration = $false
        cutover = $false
        target_unique_id = $script:ExpectedUniqueId
        target_volume_guid = $script:ExpectedVolumeGuid
        audit_source_sha256 = $script:ExecutedSourceSha256
        audit_source_path = $script:ExpectedAuditPath
        audit_source_size = 123
        storage_helper_sha256 = $script:StorageHelperSha256
        storage_helper_size = 45
        native_assembly_path = $script:ExpectedNativeAssemblyPath
        native_assembly_sha256 = $script:NativeAssemblySha256
        native_assembly_size = $script:NativeAssemblyLength
        controller_source_sha256 = 'C' * 64
        controller_user_sid = $script:ExpectedCustodianSid
        controller_authentication_id = '00000000:000003E7'
        controller_integrity_rid = 8192
        controller_mandatory_policy = 1
        controller_elevated = $false
        controller_effective_admin = $false
        controller_elevation_type = 3
        fixture_nonpropagation_proved = $true
        fixture_negative_control_detected = $true
        fixture_share_barriers_proved = $true
        final_reconciliation_complete = $true
        mutation_capable_source_handle_count = 0
        unknown_or_uninspectable_source_handle_count = 0
        controller_destination_handle_count = 0
        final_reconciliation_sha256 = 'D' * 64
        restrictive_root_barrier_held_through_postcheck = $true
    }
    [byte[]]$fakeBytes = [Text.UTF8Encoding]::new($false).GetBytes((ConvertTo-R4Json $fake))
    $parsed = ConvertFrom-R4ControllerEnvelope -Bytes $fakeBytes
    [void](Assert-R4ControllerEnvelope -Controller $parsed)

    $closeRecord = [ordered]@{
        label = 'synthetic'; handle = [IntPtr]123; handleHex = '0x000000000000007B'
        destination = $true; closed = $false; closeAttempts = @()
    }
    [void](Add-R4CloseAttemptEvidence -Record $closeRecord -Success $false -NativeError 5)
    if ([bool]$closeRecord.closed -or @($closeRecord.closeAttempts).Count -ne 1) {
        Throw-R4 -ReasonCode 'SELF_TEST_CLOSE_FAILURE_LEDGER_FAILED'
    }
    [void](Add-R4CloseAttemptEvidence -Record $closeRecord -Success $true -NativeError 0)
    if (-not [bool]$closeRecord.closed -or @($closeRecord.closeAttempts).Count -ne 2) {
        Throw-R4 -ReasonCode 'SELF_TEST_CLOSE_RETRY_LEDGER_FAILED'
    }

    $firstBytes = [Text.Encoding]::UTF8.GetBytes('same-length-a')
    $secondBytes = [Text.Encoding]::UTF8.GetBytes('same-length-b')
    $readTemplate = [ordered]@{
        bytes = $firstBytes; length = $firstBytes.Length; sha256 = Get-R4Sha256 $firstBytes
        fileId128 = '1' * 32; volumeSerial64 = '2' * 16
        readThroughIdentityReconciledNoFollowHandle = $true
    }
    $changed = [ordered]@{}
    foreach ($entry in $readTemplate.GetEnumerator()) { $changed[$entry.Key] = $entry.Value }
    $changed.bytes = $secondBytes
    $changed.sha256 = Get-R4Sha256 $secondBytes
    $stableMarker = ConvertTo-R4MarkerEvidence `
        -FirstRead $readTemplate `
        -SecondRead $readTemplate `
        -ThirdRead $readTemplate
    if (-not [bool]$stableMarker.exactBytesEqual) {
        Throw-R4 -ReasonCode 'SELF_TEST_STABLE_MARKER_SEQUENCE_FAILED'
    }
    $markerStability = ConvertTo-R4MarkerEvidence `
        -FirstRead $readTemplate `
        -SecondRead $changed `
        -ThirdRead $readTemplate
    if ([bool]$markerStability.exactBytesEqual) {
        Throw-R4 -ReasonCode 'SELF_TEST_MARKER_ABA_STABILITY_FAILED'
    }

    $directoryStatusClassificationOkay = (
        [Mrie.Phase3BR4Audit.Native]::ClassifyDirectoryQueryStatus(0) -ceq 'SUCCESS' -and
        [Mrie.Phase3BR4Audit.Native]::ClassifyDirectoryQueryStatus(-2147483642) -ceq 'NO_MORE_FILES' -and
        [Mrie.Phase3BR4Audit.Native]::ClassifyDirectoryQueryStatus(-1073741820) -ceq 'ERROR'
    )
    if (-not $directoryStatusClassificationOkay) {
        Throw-R4 -ReasonCode 'SELF_TEST_DIRECTORY_STATUS_CLASSIFICATION_FAILED'
    }

    $duplicateRejected = $false
    try {
        [void][Mrie.Phase3BR4Audit.StrictFlatJson]::Parse('{"a":1,"a":2}')
    }
    catch { $duplicateRejected = $true }
    if (-not $duplicateRejected) {
        Throw-R4 -ReasonCode 'SELF_TEST_DUPLICATE_JSON_KEY_FAILED'
    }

    $syntheticPrivileges = @(
        foreach ($name in $script:RelevantPrivileges) {
            [ordered]@{ name = $name; present = $false; enabled = $false }
        }
    )
    foreach ($elevationType in @(1, 3)) {
        $parsed['controller_elevation_type'] = [Int64]$elevationType
        $syntheticToken = [ordered]@{
            record = [ordered]@{
                userSid = $script:ExpectedCustodianSid
                elevated = $false
                elevationType = $elevationType
                effectiveAdministrator = $false
                integrityRid = $script:SecurityMandatoryMediumRid
                mandatoryPolicy = $script:TokenMandatoryPolicyNoWriteUp
                mandatoryPolicyMask = '0x00000001'
                relevantPrivileges = $syntheticPrivileges
                authenticationId = '00000000:000003E7'
            }
        }
        [void](Assert-R4TokenGate -TokenContext $syntheticToken -Controller $parsed)
    }
    $parsed['controller_elevation_type'] = [Int64]1
    $syntheticToken.record.elevationType = 2
    $unsafeTypeRejected = $false
    try { [void](Assert-R4TokenGate -TokenContext $syntheticToken -Controller $parsed) }
    catch {
        $failure = Get-R4FailureDetails -ErrorRecord $_
        $unsafeTypeRejected = [string]$failure.reasonCode -ceq 'AUDIT_TOKEN_OUT_OF_SCOPE'
    }
    if (-not $unsafeTypeRejected) {
        Throw-R4 -ReasonCode 'SELF_TEST_UNSAFE_ELEVATION_TYPE_FAILED'
    }
    $syntheticToken.record.elevationType = 3
    $elevationMismatchRejected = $false
    try { [void](Assert-R4TokenGate -TokenContext $syntheticToken -Controller $parsed) }
    catch {
        $failure = Get-R4FailureDetails -ErrorRecord $_
        $elevationMismatchRejected = [string]$failure.reasonCode -ceq 'AUDIT_TOKEN_CONTROLLER_HANDOFF_MISMATCH'
    }
    if (-not $elevationMismatchRejected) {
        Throw-R4 -ReasonCode 'SELF_TEST_ELEVATION_RECONCILIATION_FAILED'
    }

    $script:ControllerHandoffSha256 = 'E' * 64
    $syntheticGate = [ordered]@{
        schema = 'mrie.phase3b.r4.storage-helper-gate.v1'
        attempt_id = 'a' * 32
        audit_source_sha256 = $script:ExecutedSourceSha256
        controller_handoff_sha256 = $script:ControllerHandoffSha256
        nonce = 'F' * 64
    }
    $syntheticHelper = {
        param([Collections.IDictionary]$InvocationGate)
        [ordered]@{
            schema = 'mrie.phase3b.r4.storage-observation.v1'
            status = 'ERROR'
            started_at_utc = '2026-09-05T00:00:00.0000000Z'
            completed_at_utc = '2026-09-05T00:00:00.0000000Z'
            failed_stage = 'SYNTHETIC'
            failure_disposition = 'DATA_INSUFFICIENT'
            reason_code = 'SYNTHETIC_HELPER_ERROR'
            invocation_gate = Get-R4HelperGatePublic -Gate $InvocationGate
            marker_content_read = $false
            destination_namespace_enumeration = $false
            recursive_enumeration = $false
            mutation = $false
            network = $false
            uac = $false
            privilege_enablement = $false
        }
    }
    $helperErrorPreserved = $false
    $helperErrorRejected = $false
    $helperCaughtReason = ''
    try {
        [void](Invoke-R4StorageHelper -HelperScript $syntheticHelper -Gate $syntheticGate -EvidenceSlot 'storageFirst')
    }
    catch {
        $helperErrorRejected = $true
        $helperCaughtReason = [string](Get-R4FailureDetails -ErrorRecord $_).reasonCode
        $helperErrorPreserved = (
            $script:PartialEvidence.Contains('storageFirst') -and
            [string]$script:PartialEvidence['storageFirst'].status -ceq 'ERROR' -and
            [string]$script:PartialEvidence['storageFirst'].reason_code -ceq 'SYNTHETIC_HELPER_ERROR'
        )
    }
    $script:PartialEvidence.syntheticHelperCaughtReason = $helperCaughtReason
    if (
        -not $helperErrorRejected -or
        -not $helperErrorPreserved -or
        $helperCaughtReason -cne 'SYNTHETIC_HELPER_ERROR'
    ) {
        Throw-R4 -ReasonCode 'SELF_TEST_HELPER_ERROR_EVIDENCE_FAILED'
    }
    return [ordered]@{
        schema = 'mrie.phase3b.r4.self-test.v1'
        status = 'PASS'
        validatedEnvelopeKeys = @($parsed.Keys | Sort-Object)
        safeElevationTypes = @(1, 3)
        safeElevationTypesExercised = $true
        unsafeElevationTypeRejected = $true
        controllerElevationMismatchRejected = $true
        closeFailureRetainedUntilRetry = $true
        sameLengthMarkerRewriteDetected = $true
        threeReadStableSequenceAccepted = $true
        markerAbaSequenceRejected = $true
        directoryStatusClassificationPassed = $true
        strictJsonDuplicateKeysRejected = $true
        helperErrorEvidencePreservedBeforeRejection = $true
        helperErrorReasonPreserved = $helperCaughtReason
        nativeAssemblyLoadedFromRetainedBytes = $true
        nativeAssemblySha256 = $script:NativeAssemblySha256
        nativeAssemblyBytes = $script:NativeAssemblyLength
        nativeAssemblyFullName = $script:NativeAssemblyFullName
        nativeAssemblyModuleVersionId = $script:NativeAssemblyModuleVersionId
        fixedFileIdBothFileNameOffset = 104
        directoryQueryApi = 'NtQueryDirectoryFile'
        retainedCanonicalShareMode = '0x00000001'
        hostQuery = $false
        destinationWrite = $false
    }
}

function Invoke-R4ConditionalAudit {
    $script:RuntimeLedger.stage = 'IN_MEMORY_SOURCE_BINDING'
    if (
        $null -eq $ExecutedAuditBytes -or
        $null -eq $StorageHelperBytes -or
        $null -eq $NativeAssemblyBytes -or
        $null -eq $ControllerEnvelopeBytes
    ) {
        Throw-R4 -ReasonCode 'CONDITIONAL_IN_MEMORY_INPUT_MISSING'
    }
    $script:ExecutedSourceLength = [UInt64]$ExecutedAuditBytes.Length
    $script:StorageHelperLength = [UInt64]$StorageHelperBytes.Length
    $script:NativeAssemblyLength = [UInt64]$NativeAssemblyBytes.Length
    $script:ExecutedSourceSha256 = Get-R4Sha256 -Bytes $ExecutedAuditBytes
    $script:StorageHelperSha256 = Get-R4Sha256 -Bytes $StorageHelperBytes
    $script:NativeAssemblySha256 = Get-R4Sha256 -Bytes $NativeAssemblyBytes
    if (
        $script:ExecutedSourceLength -eq 0 -or $script:ExecutedSourceLength -gt $script:MaximumAuditBytes -or
        $script:StorageHelperLength -eq 0 -or $script:StorageHelperLength -gt $script:MaximumHelperBytes -or
        $script:NativeAssemblyLength -eq 0 -or $script:NativeAssemblyLength -gt $script:MaximumNativeAssemblyBytes -or
        [UInt64]$ControllerEnvelopeBytes.Length -eq 0 -or [UInt64]$ControllerEnvelopeBytes.Length -gt $script:MaximumEnvelopeBytes
    ) { Throw-R4 -ReasonCode 'CONDITIONAL_IN_MEMORY_INPUT_SIZE_INVALID' }
    [void](ConvertTo-R4Utf8Strict -Bytes $ExecutedAuditBytes)
    $helperText = ConvertTo-R4Utf8Strict -Bytes $StorageHelperBytes

    [void](Initialize-R4TrustedRuntime -AssemblyBytes $NativeAssemblyBytes -IncludeStorageModules)
    $script:RuntimeLedger.stage = 'CONTROLLER_ENVELOPE'
    $script:ControllerHandoffSha256 = Get-R4DomainHash -Domain 'MRIE-R4-CONTROLLER-HANDOFF-RAW-UTF8-V1' -Bytes $ControllerEnvelopeBytes
    $controller = ConvertFrom-R4ControllerEnvelope -Bytes $ControllerEnvelopeBytes
    [void](Assert-R4ControllerEnvelope -Controller $controller)
    $script:PartialEvidence.controllerHandoff = $controller

    try { $helperScript = [ScriptBlock]::Create($helperText) }
    catch { Throw-R4 -ReasonCode 'STORAGE_HELPER_SCRIPTBLOCK_CREATION_FAILED' }
    $helperGate = [ordered]@{
        schema = 'mrie.phase3b.r4.storage-helper-gate.v1'
        attempt_id = $script:AttemptId
        audit_source_sha256 = $script:ExecutedSourceSha256
        controller_handoff_sha256 = $script:ControllerHandoffSha256
        nonce = New-R4Nonce
    }
    $script:PartialEvidence.storageHelperInvocationGate = Get-R4HelperGatePublic $helperGate

    # This token observation and fail-closed gate precede every R4 storage or
    # destination query.
    $tokenContext = Get-R4TokenContext
    [void](Assert-R4TokenGate -TokenContext $tokenContext -Controller $controller)

    $script:RuntimeLedger.stage = 'STORAGE_FIRST'
    $storageFirst = Invoke-R4StorageHelper -HelperScript $helperScript -Gate $helperGate -EvidenceSlot 'storageFirst'

    $script:RuntimeLedger.stage = 'CANONICAL_FIRST'
    $script:RuntimeLedger.destinationHandleOpenAttempted = $true
    $canonicalChain = Open-R4Chain -Prefix 'canonical' -RootPath $script:ExpectedVolumeGuid -TokenContext $tokenContext
    $script:RuntimeLedger.retainedCanonicalShareBarrierEstablished = $true
    $childrenFirst = [ordered]@{
        volumeRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$canonicalChain.handles.volumeRoot.handle))
        candidateRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$canonicalChain.handles.candidateRoot.handle))
    }

    $script:RuntimeLedger.stage = 'ALIAS_PREFLIGHT_AND_FIRST'
    $aliasesFirst = Get-R4AliasObservation -ExpectedFinalNt ([string]$canonicalChain.records.volumeRoot.finalNtPath)
    $aliasChain = Open-R4Chain -Prefix 'alias' -RootPath 'M:\' -TokenContext $tokenContext -ExpectedChain $canonicalChain.records -AliasPreflight $aliasesFirst

    $script:RuntimeLedger.stage = 'MARKER_READ_FIRST'
    $markerFirst = Read-R4Marker -Chain $canonicalChain

    # Keep the entire first canonical chain open with share-read only. This
    # prevents same-account rename, delete, and writable reopen operations on
    # every retained ancestor while an independent canonical chain is opened.
    $script:RuntimeLedger.stage = 'CANONICAL_REOPEN_WHILE_FIRST_RETAINED'
    $reopenedChain = Open-R4Chain -Prefix 'reopened' -RootPath $script:ExpectedVolumeGuid -TokenContext $tokenContext -ExpectedChain $canonicalChain.records
    $childrenSecond = [ordered]@{
        volumeRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$reopenedChain.handles.volumeRoot.handle))
        candidateRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$reopenedChain.handles.candidateRoot.handle))
    }
    $script:RuntimeLedger.stage = 'MARKER_READ_SECOND'
    $markerSecond = Read-R4Marker -Chain $reopenedChain

    $script:RuntimeLedger.stage = 'FINAL_RECONCILIATION_WHILE_CHAINS_RETAINED'
    $childrenRetainedFinal = [ordered]@{
        volumeRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$canonicalChain.handles.volumeRoot.handle))
        candidateRoot = @(Get-R4ChildSnapshot -Handle ([IntPtr]$canonicalChain.handles.candidateRoot.handle))
    }
    $markerThird = Read-R4Marker -Chain $canonicalChain
    $retained = Get-R4RetainedChain `
        -Chain $canonicalChain `
        -TokenContext $tokenContext `
        -Prefix 'retained'
    $reopenedFinal = Get-R4RetainedChain `
        -Chain $reopenedChain `
        -TokenContext $tokenContext `
        -Prefix 'reopenedFinal'
    $script:RuntimeLedger.retainedCanonicalShareBarrierHeldThroughThirdRead = $true
    $markerEvidence = ConvertTo-R4MarkerEvidence `
        -FirstRead $markerFirst `
        -SecondRead $markerSecond `
        -ThirdRead $markerThird

    $script:RuntimeLedger.stage = 'CLOSE_ALL_CHAINS_AND_TOKEN'
    [void](Close-R4AllHandles -DestinationOnly)
    $impersonationRecord = $tokenContext.impersonationTokenRecord
    if (-not (Close-R4TrackedHandle -Record $impersonationRecord)) {
        if (-not (Close-R4TrackedHandle -Record $impersonationRecord)) {
            Throw-R4 -ReasonCode 'IMPERSONATION_TOKEN_HANDLE_CLOSE_FAILED'
        }
    }
    if (@($script:TrackedHandles | Where-Object { [bool]$_.destination -and (-not [bool]$_.closed) }).Count -ne 0) {
        Throw-R4 -ReasonCode 'DESTINATION_HANDLE_CLOSE_GATE_FAILED'
    }
    $script:RuntimeLedger.allDestinationHandlesClosed = $true

    $script:RuntimeLedger.stage = 'STORAGE_SECOND'
    $storageSecond = Invoke-R4StorageHelper -HelperScript $helperScript -Gate $helperGate -EvidenceSlot 'storageSecond'
    $script:RuntimeLedger.stage = 'ALIAS_FINAL'
    $aliasesSecond = Get-R4AliasObservation -ExpectedFinalNt ([string]$reopenedChain.records.volumeRoot.finalNtPath)
    $script:RuntimeLedger.stage = 'SCOPED_RESTART_MANAGER'
    $referencingState = Get-R4RestartManagerEvidence

    $evidence = [ordered]@{
        powerShellRuntime = $script:PowerShellRuntime
        token = $tokenContext.record
        controllerHandoff = $controller
        storageHelperInvocationGate = Get-R4HelperGatePublic $helperGate
        storageFirst = $storageFirst
        storageSecond = $storageSecond
        native = [ordered]@{
            canonical = $canonicalChain.records
            alias = $aliasChain.records
            retained = $retained
            reopened = $reopenedChain.records
            reopenedFinal = $reopenedFinal
            childrenFirst = $childrenFirst
            childrenSecond = $childrenSecond
            childrenRetainedFinal = $childrenRetainedFinal
            retainedCanonicalShareBarrierEstablished = [bool]$script:RuntimeLedger.retainedCanonicalShareBarrierEstablished
            retainedCanonicalShareBarrierHeldThroughThirdRead = [bool]$script:RuntimeLedger.retainedCanonicalShareBarrierHeldThroughThirdRead
            markerContentReadsAttempted = [int]$script:RuntimeLedger.markerContentReadsAttempted
            markerContentReadsCompleted = [int]$script:RuntimeLedger.markerContentReadsCompleted
            allAuditHandlesClosedBeforeFinalStorageAndStateQueries = $true
            impersonationTokenClosedBeforeFinalStorageAndStateQueries = $true
            handleCloseLedger = @($script:TrackedHandles | ForEach-Object {
                [ordered]@{ label = $_.label; handleHex = $_.handleHex; destination = $_.destination; closed = $_.closed; closeAttempts = @($_.closeAttempts) }
            })
        }
        aliases = [ordered]@{ first = $aliasesFirst; second = $aliasesSecond }
        marker = $markerEvidence
        referencingState = $referencingState
    }
    $decision = Resolve-R4Disposition -Evidence $evidence
    $script:RuntimeLedger.stage = 'COMPLETE'
    return [ordered]@{
        schema = 'mrie.phase3b.r4.result.v1'
        attemptId = $script:AttemptId
        startedAtUtc = $script:StartedAtUtc
        completedAtUtc = [DateTime]::UtcNow.ToString('o')
        disposition = [string]$decision.disposition
        executedSourceSha256 = $script:ExecutedSourceSha256
        storageHelperSha256 = $script:StorageHelperSha256
        nativeAssemblySha256 = $script:NativeAssemblySha256
        executedSourceBytes = $script:ExecutedSourceLength
        storageHelperBytes = $script:StorageHelperLength
        nativeAssemblyBytes = $script:NativeAssemblyLength
        nativeAssemblyFullName = $script:NativeAssemblyFullName
        nativeAssemblyModuleVersionId = $script:NativeAssemblyModuleVersionId
        powerShellRuntime = 'Windows PowerShell 5.1 x64 / System32'
        controllerHandoffSha256 = $script:ControllerHandoffSha256
        checks = @($decision.checks)
        reasonCodes = @($decision.reasonCodes)
        evidence = $evidence
        validation = [ordered]@{
            conditionalInvocationOnly = $true
            inMemoryAuditBytes = $true
            inMemoryHelperBytes = $true
            inMemoryNativeAssemblyBytes = $true
            noProjectSourceOrAssemblyPathReopen = $true
            liveCompilation = $false
            fixedFileIdBothFileNameOffset = 104
            fileStandardInfoBooleanWidth = 1
            directoryQueryApi = 'NtQueryDirectoryFile'
            directoryQueryBufferBytes = 4096
            directoryQueryReturnSingleEntry = $true
            threeIdentityReconciledMarkerReads = $true
            retainedCanonicalShareMode = '0x00000001'
            retainedCanonicalShareBarrierHeldThroughThirdRead = [bool]$script:RuntimeLedger.retainedCanonicalShareBarrierHeldThroughThirdRead
        }
        executionLedger = $script:RuntimeLedger
        scope = [ordered]@{
            conditionalInvocationOnly = $true
            destinationWrite = $false
            network = $false
            uac = $false
            privilegeEnablement = $false
            historicalOrPrivateAccess = $false
            otherContentRead = $false
            migration = $false
            cutover = $false
        }
        limitations = @(
            'READY_FOR_R5_DECISION does not authorize or execute R5, migration, or cutover.',
            'Actual future Reader denial remains deferred to the separately authorized R6 proof.',
            'Restart Manager is canonical marker-file-only; root/candidate coverage comes from native identity handles and controller reconciliation.',
            'The C: project root remains the sole authoritative MRIE root.'
        )
    }
}

function Get-R4FailureDetails {
    param([Parameter(Mandatory)]$ErrorRecord)
    $current = $ErrorRecord.Exception
    for ($depth = 0; $depth -lt 8 -and $null -ne $current; $depth++) {
        if ($current -is [MrieR4AuditException]) {
            return [ordered]@{
                reasonCode = [string]$current.ReasonCode
                disposition = [string]$current.Disposition
                nativeError = [int]$current.NativeError
                ntStatus = [string]$current.NtStatus
            }
        }
        if ($current -is [ComponentModel.Win32Exception]) {
            return [ordered]@{
                reasonCode = 'UNHANDLED_NATIVE_QUERY_FAILURE'
                disposition = 'DATA_INSUFFICIENT'
                nativeError = [int]$current.NativeErrorCode
                ntStatus = ''
            }
        }
        if ([string]$current.GetType().FullName -ceq 'Mrie.Phase3BR4Audit.NativeStatusException') {
            return [ordered]@{
                reasonCode = 'UNHANDLED_NATIVE_STATUS_FAILURE'
                disposition = 'DATA_INSUFFICIENT'
                nativeError = 0
                ntStatus = ('0x{0:X8}' -f ([UInt32]$current.Status))
            }
        }
        $current = $current.InnerException
    }
    return [ordered]@{
        reasonCode = 'UNHANDLED_AUDIT_FAILURE'
        disposition = 'DATA_INSUFFICIENT'
        nativeError = 0
        ntStatus = ''
    }
}

function New-R4ErrorResult {
    param([Parameter(Mandatory)]$Failure)
    $errorEvidence = [ordered]@{ reasonCode = [string]$Failure.reasonCode }
    if ([int]$Failure.nativeError -ne 0) { $errorEvidence.nativeError = [int]$Failure.nativeError }
    if (-not [string]::IsNullOrEmpty([string]$Failure.ntStatus)) { $errorEvidence.ntStatus = [string]$Failure.ntStatus }
    return [ordered]@{
        schema = 'mrie.phase3b.r4.result.v1'
        attemptId = $script:AttemptId
        startedAtUtc = $script:StartedAtUtc
        completedAtUtc = [DateTime]::UtcNow.ToString('o')
        disposition = [string]$Failure.disposition
        executedSourceSha256 = $script:ExecutedSourceSha256
        storageHelperSha256 = $script:StorageHelperSha256
        nativeAssemblySha256 = $script:NativeAssemblySha256
        executedSourceBytes = $script:ExecutedSourceLength
        storageHelperBytes = $script:StorageHelperLength
        nativeAssemblyBytes = $script:NativeAssemblyLength
        nativeAssemblyFullName = $script:NativeAssemblyFullName
        nativeAssemblyModuleVersionId = $script:NativeAssemblyModuleVersionId
        powerShellRuntime = 'Windows PowerShell 5.1 x64 / System32'
        controllerHandoffSha256 = $script:ControllerHandoffSha256
        checks = @()
        reasonCodes = @([string]$Failure.reasonCode)
        evidence = [ordered]@{ partial = $script:PartialEvidence; error = $errorEvidence }
        validation = [ordered]@{
            conditionalInvocationOnly = ($Mode -ceq 'ConditionalRun')
            inMemoryAuditBytes = ($script:ExecutedSourceLength -gt 0)
            inMemoryHelperBytes = ($script:StorageHelperLength -gt 0)
            inMemoryNativeAssemblyBytes = ($script:NativeAssemblyLength -gt 0)
            noProjectSourceOrAssemblyPathReopen = $true
            liveCompilation = $false
            fixedFileIdBothFileNameOffset = 104
            fileStandardInfoBooleanWidth = 1
            directoryQueryApi = 'NtQueryDirectoryFile'
            directoryQueryBufferBytes = 4096
            directoryQueryReturnSingleEntry = $true
            threeIdentityReconciledMarkerReads = ([int]$script:RuntimeLedger.markerContentReadsCompleted -eq 3)
            retainedCanonicalShareMode = '0x00000001'
            retainedCanonicalShareBarrierHeldThroughThirdRead = [bool]$script:RuntimeLedger.retainedCanonicalShareBarrierHeldThroughThirdRead
        }
        executionLedger = $script:RuntimeLedger
        scope = [ordered]@{
            conditionalInvocationOnly = ($Mode -ceq 'ConditionalRun')
            destinationWrite = $false
            network = $false
            uac = $false
            privilegeEnablement = $false
            historicalOrPrivateAccess = $false
            otherContentRead = $false
            migration = $false
            cutover = $false
        }
        limitations = @('The audit failed closed before any later phase was authorized.')
    }
}

$script:StartedAtUtc = [DateTime]::UtcNow.ToString('o')
$result = $null
$caught = $null
try {
    if ($Mode -ceq 'Validate') { $result = Get-R4ValidationResult }
    elseif ($Mode -ceq 'SelfTest') { $result = Get-R4SelfTestResult }
    else { $result = Invoke-R4ConditionalAudit }
}
catch { $caught = $_ }

if ($null -ne $caught) {
    # Best-effort bounded cleanup retains every failed attempt. A cleanup
    # failure controls the final error because final queries are then unsafe.
    try { [void](Close-R4AllHandles) }
    catch { $caught = $_ }
    $failure = Get-R4FailureDetails -ErrorRecord $caught
    $result = New-R4ErrorResult -Failure $failure
}

$json = ConvertTo-R4Json -Value $result -Depth 32
[Console]::Out.Write($json)
[Console]::Out.Write("`n")
if ($Mode -ceq 'ConditionalRun') {
    $exitCode = if ([string]$result.disposition -ceq 'READY_FOR_R5_DECISION') { 0 } elseif ([string]$result.disposition -ceq 'NOT_READY') { 2 } else { 3 }
    exit $exitCode
}
$directStatus = if (
    $result -is [Collections.IDictionary] -and
    $result.Contains('status')
) {
    [string]$result['status']
}
elseif ($null -ne $result.PSObject.Properties['status']) {
    [string]$result.status
}
else { '' }
if ($directStatus -ceq 'PASS') { exit 0 }
exit 3
