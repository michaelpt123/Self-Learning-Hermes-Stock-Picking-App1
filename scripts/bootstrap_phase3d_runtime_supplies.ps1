$rawArguments = @($args)
$scriptInvocationName = [string]$MyInvocation.InvocationName

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$PSModuleAutoLoadingPreference = "None"
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false, $true)

$script:ExpectedProjectRoot = "C:\Projects\Market Rotation Intelligence Engine"
$script:ControllerSchema = "mrie.phase3d_runtime_bootstrap_controller.v1"
$script:MetadataPlanSchema = "mrie.phase3d_bootstrap_metadata_plan.v1"
$script:SourceCatalogSchema = "mrie.phase3d_bootstrap_source_catalog.v1"
$script:MetadataEvidenceSchema = "mrie.phase3d_bootstrap_metadata_evidence.v1"
$script:SyntheticProviderKind = "IN_PROCESS_IMMUTABLE_STREAM_LOOPBACK_V1"
$script:MaximumArgumentCharacters = 512
$script:MaximumRecordBytes = 65536
$script:MaximumMatrixBytes = 1048576
$script:MaximumChunkBytes = 1048576
$script:SyntheticChunkBytes = 16
$script:AggregatePayloadCeiling = [int64]1342177280
$script:RegistryExpectedCaseCount = 40
$script:RegistryExpectedByteCount = 8504
$script:RegistryExpectedSha256 = "0614A1745FB73408AA1507CA7C7032B592593CD2B80C9AC82BC5BB80FBFB7934"
$script:NativeMethods = $null

function ConvertTo-UpperHex {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $builder = [System.Text.StringBuilder]::new($Bytes.Length * 2)
    foreach ($value in $Bytes) {
        $null = $builder.Append($value.ToString("X2", [System.Globalization.CultureInfo]::InvariantCulture))
    }
    return $builder.ToString()
}

function Get-Sha256Hex {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ConvertTo-UpperHex -Bytes $algorithm.ComputeHash($Bytes)
    }
    finally {
        $algorithm.Dispose()
    }
}

function ConvertTo-JsonStringLiteral {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Value
    )

    $builder = [System.Text.StringBuilder]::new($Value.Length + 16)
    $null = $builder.Append('"')
    foreach ($character in $Value.ToCharArray()) {
        $code = [int][char]$character
        if ($code -eq 34) {
            $null = $builder.Append('\"')
        }
        elseif ($code -eq 92) {
            $null = $builder.Append('\\')
        }
        elseif ($code -eq 8) {
            $null = $builder.Append('\b')
        }
        elseif ($code -eq 9) {
            $null = $builder.Append('\t')
        }
        elseif ($code -eq 10) {
            $null = $builder.Append('\n')
        }
        elseif ($code -eq 12) {
            $null = $builder.Append('\f')
        }
        elseif ($code -eq 13) {
            $null = $builder.Append('\r')
        }
        elseif ($code -lt 32 -or $code -gt 126) {
            $null = $builder.Append('\u')
            $null = $builder.Append(
                $code.ToString("x4", [System.Globalization.CultureInfo]::InvariantCulture)
            )
        }
        else {
            $null = $builder.Append($character)
        }
    }
    $null = $builder.Append('"')
    return $builder.ToString()
}

function ConvertTo-CanonicalJsonBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record,

        [Parameter(Mandatory = $true)]
        [int]$MaximumBytes
    )

    $builder = [System.Text.StringBuilder]::new()
    $null = $builder.Append('{')
    $first = $true
    [string[]]$keys = @(
        $Record.Keys | ForEach-Object { [string]$_ }
    )
    [System.Array]::Sort($keys, [System.StringComparer]::Ordinal)
    foreach ($key in $keys) {
        if (-not $first) {
            $null = $builder.Append(',')
        }
        $first = $false
        $null = $builder.Append((ConvertTo-JsonStringLiteral -Value $key))
        $null = $builder.Append(':')
        $value = $Record[$key]
        if ($null -eq $value) {
            $null = $builder.Append("null")
        }
        elseif ($value -is [bool]) {
            $null = $builder.Append($(if ([bool]$value) { "true" } else { "false" }))
        }
        elseif (
            $value -is [byte] -or $value -is [sbyte] -or
            $value -is [int16] -or $value -is [uint16] -or
            $value -is [int32] -or $value -is [uint32] -or
            $value -is [int64] -or $value -is [uint64]
        ) {
            $null = $builder.Append(([string]::Format(
                [System.Globalization.CultureInfo]::InvariantCulture,
                "{0}",
                $value
            )))
        }
        else {
            $null = $builder.Append((ConvertTo-JsonStringLiteral -Value ([string]$value)))
        }
    }
    $null = $builder.Append('}')
    $null = $builder.Append("`n")
    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    $bytes = $encoding.GetBytes($builder.ToString())
    if ($bytes.Length -gt $MaximumBytes) {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_FAULT:RECORD_LIMIT")
    }
    return $bytes
}

function Write-StdoutRecord {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    [string[]]$keys = @($Record.Keys)
    for ($outerIndex = 1; $outerIndex -lt $keys.Count; $outerIndex++) {
        $candidate = $keys[$outerIndex]
        $innerIndex = $outerIndex - 1
        while (
            $innerIndex -ge 0 -and
            [string]::CompareOrdinal($keys[$innerIndex], $candidate) -gt 0
        ) {
            $keys[$innerIndex + 1] = $keys[$innerIndex]
            $innerIndex -= 1
        }
        $keys[$innerIndex + 1] = $candidate
    }
    $canonicalRecord = [ordered]@{}
    foreach ($key in $keys) {
        $canonicalRecord.Add($key, $Record[$key])
    }
    $bytes = ConvertTo-CanonicalJsonBytes `
        -Record $canonicalRecord `
        -MaximumBytes $script:MaximumRecordBytes
    $text = [System.Text.UTF8Encoding]::new($false, $true).GetString($bytes)
    [Console]::Out.Write($text)
    [Console]::Out.Flush()
}

function Add-ReducedAssuranceJsonFields {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    $Record.Add("assurance_profile", "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1")
    $Record.Add("identity_assurance", "NOT_SEALED__DRIFT_DETECTION_ONLY")
    $Record.Add("same_account_concurrent_mutation_assumption", "ABSENT_DURING_GOVERNED_RUN")
    $Record.Add("same_account_concurrent_mutation_protection", $false)
    $Record.Add("filesystem_containment", "NOT_PROVIDED")
    $Record.Add("filesystem_access_evidence", "INCOMPLETE__APPLICATION_DECLARED_ONLY")
    $Record.Add("atomic_filesystem_capacity_enforcement", $false)
    $Record.Add("outside_root_filesystem_effects", "NOT_VERIFIED")
    $Record.Add("network_egress_protection", $false)
    $Record.Add("native_egress", "NOT_VERIFIED")
    $Record.Add("clean_environment_proof", $false)
    $Record.Add("hermeticity", $false)
    $Record.Add("accepted_data_access", "PROHIBITED")
    $Record.Add("process_tree_containment", "UNPROVABLE")
    Assert-ReducedAssuranceJsonFields -Record $Record
}

function Add-ReducedAssuranceLineFields {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    $Record.Add("assurance_profile", "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1")
    $Record.Add("identity_assurance", "NOT_SEALED__DRIFT_DETECTION_ONLY")
    $Record.Add("same_account_concurrent_mutation_assumption", "ABSENT_DURING_GOVERNED_RUN")
    $Record.Add("same_account_concurrent_mutation_protection", "false")
    $Record.Add("filesystem_containment", "NOT_PROVIDED")
    $Record.Add("filesystem_access_evidence", "INCOMPLETE__APPLICATION_DECLARED_ONLY")
    $Record.Add("atomic_filesystem_capacity_enforcement", "false")
    $Record.Add("outside_root_filesystem_effects", "NOT_VERIFIED")
    $Record.Add("network_egress_protection", "false")
    $Record.Add("native_egress", "NOT_VERIFIED")
    $Record.Add("clean_environment_proof", "false")
    $Record.Add("hermeticity", "false")
    $Record.Add("accepted_data_access", "PROHIBITED")
    $Record.Add("process_tree_containment", "UNPROVABLE")
    Assert-ReducedAssuranceLineFields -Record $Record
}

function Assert-ReducedAssuranceJsonFields {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    $expectedStrings = [ordered]@{
        assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        outside_root_filesystem_effects = "NOT_VERIFIED"
        native_egress = "NOT_VERIFIED"
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
    }
    foreach ($keyObject in $expectedStrings.Keys) {
        $key = [string]$keyObject
        $value = $Record[$keyObject]
        if (
            $null -eq $value -or
            $value.GetType() -ne [string] -or
            -not [string]::Equals(
                [string]$value,
                [string]$expectedStrings[$keyObject],
                [System.StringComparison]::Ordinal
            )
        ) {
            Throw-ControllerFault -Code ("ASSURANCE_FIELD_REFUSED_" + $key.ToUpperInvariant())
        }
    }
    foreach ($key in @(
        "same_account_concurrent_mutation_protection",
        "atomic_filesystem_capacity_enforcement",
        "network_egress_protection",
        "clean_environment_proof",
        "hermeticity"
    )) {
        $value = $Record[$key]
        if ($null -eq $value -or $value.GetType() -ne [bool] -or [bool]$value) {
            Throw-ControllerFault -Code ("ASSURANCE_FIELD_REFUSED_" + $key.ToUpperInvariant())
        }
    }
}

function Assert-ReducedAssuranceLineFields {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    $expected = [ordered]@{
        assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = "false"
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        atomic_filesystem_capacity_enforcement = "false"
        outside_root_filesystem_effects = "NOT_VERIFIED"
        network_egress_protection = "false"
        native_egress = "NOT_VERIFIED"
        clean_environment_proof = "false"
        hermeticity = "false"
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
    }
    foreach ($keyObject in $expected.Keys) {
        $key = [string]$keyObject
        $value = $Record[$keyObject]
        if (
            $null -eq $value -or
            $value.GetType() -ne [string] -or
            -not [string]::Equals(
                [string]$value,
                [string]$expected[$keyObject],
                [System.StringComparison]::Ordinal
            )
        ) {
            Throw-ControllerFault -Code ("ASSURANCE_LINE_FIELD_REFUSED_" + $key.ToUpperInvariant())
        }
    }
}

function ConvertTo-ReducedAssuranceJsonBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record,

        [Parameter(Mandatory = $true)]
        [int]$MaximumBytes
    )

    Assert-ReducedAssuranceJsonFields -Record $Record
    return ConvertTo-CanonicalJsonBytes -Record $Record -MaximumBytes $MaximumBytes
}

function Write-SyntheticStdoutRecord {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    Assert-ReducedAssuranceJsonFields -Record $Record
    Write-StdoutRecord -Record $Record
}

function Write-ControllerRefusal {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Mode,

        [Parameter(Mandatory = $true)]
        [string]$ActionId,

        [Parameter(Mandatory = $true)]
        [string]$ReasonCode
    )

    $record = [ordered]@{
        schema_version = $script:ControllerSchema
        mode = $Mode
        action_id = $ActionId
        status = "REFUSED"
        terminal_stage = "CONTROLLER_PRE_ADMISSION"
        reason_code = $ReasonCode
        official_action_admitted = $false
        source_contact = "NOT_ATTEMPTED"
        governed_target_contact = "NOT_ATTEMPTED"
        authority_disposition = "NOT_GRANTED_OR_CONSUMED"
        token_disposition = "UNCHANGED_BY_CONTROLLER_REFUSAL"
        rule2_satisfied = $false
        tier1_authority = "NONE"
    }
    if ($Mode -ceq "SYNTHETIC_BOOTSTRAP_REHEARSAL") {
        Add-ReducedAssuranceJsonFields -Record $record
        Write-SyntheticStdoutRecord -Record $record
        return
    }
    Write-StdoutRecord -Record $record
}

function Write-SyntheticFailureRecord {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ActionId,

        [Parameter(Mandatory = $true)]
        [string]$ReasonCode
    )

    $record = [ordered]@{
        schema_version = $script:ControllerSchema
        mode = "SYNTHETIC_BOOTSTRAP_REHEARSAL"
        action_id = $ActionId
        status = "FAIL_CLOSED"
        terminal_stage = "SYNTHETIC_EXECUTION"
        reason_code = $ReasonCode
        provider = $script:SyntheticProviderKind
        official_action_admitted = $false
        network_contact = "NO_NETWORK_CAPABLE_PROVIDER_CALLED"
        rule83_target_contact = "PROHIBITED_BY_SYNTHETIC_DESTINATION_BINDING"
        rule2_satisfied = $false
        tier1_authority = "NONE"
    }
    Add-ReducedAssuranceJsonFields -Record $record
    Write-SyntheticStdoutRecord -Record $record
}

function Parse-ExactArguments {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$RawArguments
    )

    $totalCharacters = 0
    foreach ($argument in $RawArguments) {
        if ($argument -isnot [string]) {
            throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:NON_STRING_ARGUMENT")
        }
        $totalCharacters += ([string]$argument).Length
        if ($totalCharacters -gt $script:MaximumArgumentCharacters) {
            throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:ARGUMENT_LIMIT")
        }
    }
    if ($RawArguments.Count -ne 4) {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:EXACT_ARGUMENT_COUNT_REQUIRED")
    }
    if ([string]$RawArguments[0] -cne "-Mode" -or [string]$RawArguments[2] -cne "-ActionId") {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:EXACT_ARGUMENT_ORDER_REQUIRED")
    }
    $mode = [string]$RawArguments[1]
    $actionId = [string]$RawArguments[3]
    if ($mode -cnotin @(
        "SYNTHETIC_BOOTSTRAP_REHEARSAL",
        "AUTHORIZED_OFFICIAL_METADATA_CAPTURE",
        "AUTHORIZED_OFFICIAL_PACKAGE_TRANSFER"
    )) {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:MODE_NOT_EXACT")
    }
    if (
        $actionId.Length -gt 48 -or
        $actionId -cnotmatch "\A[a-z0-9]+(?:-[a-z0-9]+)*\z"
    ) {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:ACTION_ID_NOT_CANONICAL")
    }
    return [ordered]@{
        mode = $mode
        action_id = $actionId
    }
}

function Throw-ControllerFault {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Code
    )

    throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_FAULT:" + $Code)
}

function Get-ControllerFaultCode {
    param(
        [Parameter(Mandatory = $true)]
        [System.Management.Automation.ErrorRecord]$ErrorRecord
    )

    $message = [string]$ErrorRecord.Exception.Message
    $prefix = "MRIE_BOOTSTRAP_FAULT:"
    if ($message.StartsWith($prefix, [System.StringComparison]::Ordinal)) {
        return $message.Substring($prefix.Length)
    }
    return "UNCLASSIFIED_EXCEPTION"
}

function Add-ExactNativeMethod {
    param(
        [Parameter(Mandatory = $true)]
        [System.Reflection.Emit.TypeBuilder]$TypeBuilder,

        [Parameter(Mandatory = $true)]
        [string]$Name,

        [Parameter(Mandatory = $true)]
        [Type]$ReturnType,

        [Parameter(Mandatory = $true)]
        [Type[]]$ParameterTypes,

        [Parameter(Mandatory = $true)]
        [System.Runtime.InteropServices.CharSet]$CharacterSet
    )

    $methodAttributes = (
        [System.Reflection.MethodAttributes]::Public -bor
        [System.Reflection.MethodAttributes]::Static -bor
        [System.Reflection.MethodAttributes]::PinvokeImpl
    )
    $method = $TypeBuilder.DefineMethod($Name, $methodAttributes, $ReturnType, $ParameterTypes)
    $attributeType = [System.Runtime.InteropServices.DllImportAttribute]
    $attributeConstructor = $attributeType.GetConstructor([Type[]]@([string]))
    $attributeFields = [System.Reflection.FieldInfo[]]@(
        $attributeType.GetField("EntryPoint"),
        $attributeType.GetField("ExactSpelling"),
        $attributeType.GetField("CharSet"),
        $attributeType.GetField("SetLastError"),
        $attributeType.GetField("CallingConvention"),
        $attributeType.GetField("PreserveSig")
    )
    $attributeValues = [object[]]@(
        $Name,
        $true,
        $CharacterSet,
        $false,
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        $true
    )
    $attribute = [System.Reflection.Emit.CustomAttributeBuilder]::new(
        $attributeConstructor,
        [object[]]@("kernel32.dll"),
        $attributeFields,
        $attributeValues
    )
    $method.SetCustomAttribute($attribute)
    $method.SetImplementationFlags(
        $method.GetMethodImplementationFlags() -bor
        [System.Reflection.MethodImplAttributes]::PreserveSig
    )
    return $method
}

function New-NativeMethodsType {
    $assemblyName = [System.Reflection.AssemblyName]::new("MriePhase3DBootstrapNativeAssembly")
    $assemblyBuilder = [System.AppDomain]::CurrentDomain.DefineDynamicAssembly(
        $assemblyName,
        [System.Reflection.Emit.AssemblyBuilderAccess]::Run
    )
    $moduleBuilder = $assemblyBuilder.DefineDynamicModule("MriePhase3DBootstrapNativeModule")
    $typeAttributes = (
        [System.Reflection.TypeAttributes]::Public -bor
        [System.Reflection.TypeAttributes]::Sealed -bor
        [System.Reflection.TypeAttributes]::Abstract
    )
    $typeBuilder = $moduleBuilder.DefineType("MriePhase3DBootstrapNative", $typeAttributes)
    $null = Add-ExactNativeMethod `
        -TypeBuilder $typeBuilder `
        -Name "CreateDirectoryW" `
        -ReturnType ([bool]) `
        -ParameterTypes ([Type[]]@([string], [IntPtr])) `
        -CharacterSet ([System.Runtime.InteropServices.CharSet]::Unicode)
    $null = Add-ExactNativeMethod `
        -TypeBuilder $typeBuilder `
        -Name "CreateFileW" `
        -ReturnType ([IntPtr]) `
        -ParameterTypes ([Type[]]@(
            [string], [uint32], [uint32], [IntPtr], [uint32], [uint32], [IntPtr]
        )) `
        -CharacterSet ([System.Runtime.InteropServices.CharSet]::Unicode)
    $null = Add-ExactNativeMethod `
        -TypeBuilder $typeBuilder `
        -Name "GetFileInformationByHandle" `
        -ReturnType ([bool]) `
        -ParameterTypes ([Type[]]@([IntPtr], [IntPtr])) `
        -CharacterSet ([System.Runtime.InteropServices.CharSet]::None)
    $null = Add-ExactNativeMethod `
        -TypeBuilder $typeBuilder `
        -Name "GetFinalPathNameByHandleW" `
        -ReturnType ([uint32]) `
        -ParameterTypes ([Type[]]@(
            [IntPtr], [System.Text.StringBuilder], [uint32], [uint32]
        )) `
        -CharacterSet ([System.Runtime.InteropServices.CharSet]::Unicode)
    $null = Add-ExactNativeMethod `
        -TypeBuilder $typeBuilder `
        -Name "CloseHandle" `
        -ReturnType ([bool]) `
        -ParameterTypes ([Type[]]@([IntPtr])) `
        -CharacterSet ([System.Runtime.InteropServices.CharSet]::None)

    return $typeBuilder.CreateType()
}

function Get-NativeMethods {
    if ($null -eq $script:NativeMethods) {
        $script:NativeMethods = New-NativeMethodsType
    }
    return $script:NativeMethods
}

function Get-NormalizedFinalPath {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$Handle
    )

    $native = Get-NativeMethods
    $builder = [System.Text.StringBuilder]::new(32768)
    $length = $native::GetFinalPathNameByHandleW($Handle, $builder, [uint32]$builder.Capacity, [uint32]0)
    if ($length -eq 0 -or $length -ge [uint32]$builder.Capacity) {
        Throw-ControllerFault -Code "FINAL_PATH_QUERY_FAILED"
    }
    $value = $builder.ToString()
    if ($value.StartsWith("\\?\", [System.StringComparison]::Ordinal)) {
        $value = $value.Substring(4)
    }
    return [System.IO.Path]::GetFullPath($value)
}

function Get-HandleIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$Handle
    )

    $native = Get-NativeMethods
    $buffer = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(52)
    try {
        for ($index = 0; $index -lt 52; $index += 1) {
            [System.Runtime.InteropServices.Marshal]::WriteByte($buffer, $index, [byte]0)
        }
        if (-not $native::GetFileInformationByHandle($Handle, $buffer)) {
            Throw-ControllerFault -Code "HANDLE_IDENTITY_QUERY_FAILED"
        }
        $identityBytes = [byte[]]::new(52)
        [System.Runtime.InteropServices.Marshal]::Copy($buffer, $identityBytes, 0, 52)
        $attributes = [System.BitConverter]::ToUInt32($identityBytes, 0)
        $volumeSerial = [System.BitConverter]::ToUInt32($identityBytes, 28)
        $sizeHigh = [System.BitConverter]::ToUInt32($identityBytes, 32)
        $sizeLow = [System.BitConverter]::ToUInt32($identityBytes, 36)
        $linkCount = [System.BitConverter]::ToUInt32($identityBytes, 40)
        $fileIndexHigh = [System.BitConverter]::ToUInt32($identityBytes, 44)
        $fileIndexLow = [System.BitConverter]::ToUInt32($identityBytes, 48)
        $length = [uint64]$sizeLow + ([uint64]$sizeHigh * [uint64]4294967296)
        return [ordered]@{
            attributes = $attributes
            volume_serial = $volumeSerial
            length = $length
            link_count = $linkCount
            file_index_high = $fileIndexHigh
            file_index_low = $fileIndexLow
            final_path = Get-NormalizedFinalPath -Handle $Handle
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($buffer)
    }
}

function Open-DirectPathHandle {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath
    )

    $native = Get-NativeMethods
    $shareReadWriteDelete = [uint32]7
    $openExisting = [uint32]3
    $backupSemanticsAndOpenReparse = [uint32]0x02200000
    $handle = $native::CreateFileW(
        $LiteralPath,
        [uint32]0,
        $shareReadWriteDelete,
        [IntPtr]::Zero,
        $openExisting,
        $backupSemanticsAndOpenReparse,
        [IntPtr]::Zero
    )
    if ($handle.ToInt64() -eq -1) {
        Throw-ControllerFault -Code "DIRECT_HANDLE_OPEN_FAILED"
    }
    return $handle
}

function Assert-DirectIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [bool]$ExpectDirectory
    )

    $native = Get-NativeMethods
    $handle = Open-DirectPathHandle -LiteralPath $LiteralPath
    try {
        $identity = Get-HandleIdentity -Handle $handle
        $isDirectory = ([uint32]$identity.attributes -band [uint32]0x10) -ne 0
        $isReparse = ([uint32]$identity.attributes -band [uint32]0x400) -ne 0
        if ($isDirectory -ne $ExpectDirectory -or $isReparse) {
            Throw-ControllerFault -Code "DIRECT_IDENTITY_TYPE_REFUSED"
        }
        $expected = [System.IO.Path]::GetFullPath($LiteralPath)
        if (-not [string]::Equals(
            [string]$identity.final_path,
            $expected,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            Throw-ControllerFault -Code "DIRECT_IDENTITY_NAMESPACE_MISMATCH"
        }
        if (-not $ExpectDirectory -and [uint32]$identity.link_count -ne [uint32]1) {
            Throw-ControllerFault -Code "DIRECT_IDENTITY_LINK_COUNT_REFUSED"
        }
        return $identity
    }
    finally {
        $null = $native::CloseHandle($handle)
    }
}

function New-DirectDirectory {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [bool]$GovernedTokenMutation,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Inventory,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $native = Get-NativeMethods
    $entry = New-MutationInventoryEntry `
        -LiteralPath $LiteralPath `
        -ExpectedType "DIRECTORY" `
        -GovernedTokenMutation $GovernedTokenMutation
    $Inventory.Add($entry)
    $State.all_mutations.Add($entry)
    Update-MutationUncertainty -State $State
    if (-not $native::CreateDirectoryW($LiteralPath, [IntPtr]::Zero)) {
        Throw-ControllerFault -Code "CREATE_NEW_DIRECTORY_FAILED"
    }
    $entry.creation_observed = $true
    $identity = Assert-DirectIdentity -LiteralPath $LiteralPath -ExpectDirectory $true
    $entry.direct_identity_verified = $true
    $entry.final_identity_verified = $true
    $entry.content_complete = $true
    $entry.mutation_settled = $true
    Update-MutationUncertainty -State $State
    return $identity
}

function Get-PathState {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath
    )

    try {
        $attributes = [uint32][System.IO.File]::GetAttributes($LiteralPath)
    }
    catch {
        $caught = $_.Exception
        if ($caught.GetType() -eq [System.Management.Automation.MethodInvocationException]) {
            if ($null -eq $caught.InnerException) {
                return "UNPROVABLE"
            }
            $caught = $caught.InnerException
        }
        if (
            $caught.GetType() -eq [System.IO.FileNotFoundException] -or
            $caught.GetType() -eq [System.IO.DirectoryNotFoundException]
        ) {
            return "ABSENT"
        }
        return "UNPROVABLE"
    }
    if (($attributes -band [uint32]0x400) -ne 0) {
        return "PRESENT_REPARSE"
    }
    if (($attributes -band [uint32]0x10) -ne 0) {
        return "PRESENT_DIRECTORY"
    }
    return "PRESENT_FILE"
}

function New-MutationInventoryEntry {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [ValidateSet("DIRECTORY", "FILE")]
        [string]$ExpectedType,

        [Parameter(Mandatory = $true)]
        [bool]$GovernedTokenMutation
    )

    return [ordered]@{
        path = $LiteralPath
        expected_type = $ExpectedType
        governed_token_mutation = $GovernedTokenMutation
        mutation_attempted = $true
        creation_observed = $false
        creation_proved_absent = $false
        retained_after_uncertain_attempt = $false
        direct_identity_verified = $false
        final_identity_verified = $false
        content_complete = ($ExpectedType -ceq "DIRECTORY")
        mutation_settled = $false
    }
}

function Update-MutationUncertainty {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $uncertain = $false
    $governedUncertain = $false
    foreach ($entry in $State.all_mutations) {
        try {
            Assert-MutationInventoryEntrySchema -Entry $entry
        }
        catch {
            $uncertain = $true
            $governedUncertain = $true
            continue
        }
        if ($entry.mutation_attempted -and -not $entry.mutation_settled) {
            $uncertain = $true
            if ($entry.governed_token_mutation) {
                $governedUncertain = $true
            }
        }
    }
    $State.mutation_uncertain = $uncertain
    $State.governed_mutation_uncertain = $governedUncertain
}

function Write-CreateOnceRecord {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes,

        [Parameter(Mandatory = $true)]
        [int]$MaximumBytes,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Inventory,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    if ($Bytes.Length -gt $MaximumBytes) {
        Throw-ControllerFault -Code "EVIDENCE_LIMIT"
    }
    $entry = New-MutationInventoryEntry `
        -LiteralPath $LiteralPath `
        -ExpectedType "FILE" `
        -GovernedTokenMutation $false
    $Inventory.Add($entry)
    $State.all_mutations.Add($entry)
    Update-MutationUncertainty -State $State
    $stream = $null
    $primaryException = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $LiteralPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None,
            4096,
            ([System.IO.FileOptions]::WriteThrough -bor [System.IO.FileOptions]::SequentialScan)
        )
        $entry.creation_observed = $true
        $null = Assert-RetainedFileIdentity -Stream $stream -LiteralPath $LiteralPath -ExpectedLength 0
        $entry.direct_identity_verified = $true
        $stream.Write($Bytes, 0, $Bytes.Length)
        if ($stream.Position -ne [int64]$Bytes.Length) {
            Throw-ControllerFault -Code "RECORD_SHORT_WRITE"
        }
        $stream.Flush($true)
        $identity = Get-HandleIdentity -Handle $stream.SafeFileHandle.DangerousGetHandle()
        if (
            ([uint32]$identity.attributes -band [uint32]0x10) -ne 0 -or
            ([uint32]$identity.attributes -band [uint32]0x400) -ne 0 -or
            [uint32]$identity.link_count -ne [uint32]1 -or
            [uint64]$identity.length -ne [uint64]$Bytes.Length
        ) {
            Throw-ControllerFault -Code "RECORD_DIRECT_IDENTITY_REFUSED"
        }
        if (-not [string]::Equals(
            [string]$identity.final_path,
            [System.IO.Path]::GetFullPath($LiteralPath),
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            Throw-ControllerFault -Code "RECORD_NAMESPACE_MISMATCH"
        }
        $entry.final_identity_verified = $true
        $entry.content_complete = $true
        $entry.mutation_settled = $true
        Update-MutationUncertainty -State $State
    }
    catch {
        $primaryException = $_.Exception
    }
    finally {
        if ($null -ne $stream) {
            try {
                $stream.Dispose()
            }
            catch {
                if ($null -eq $primaryException) {
                    $primaryException = $_.Exception
                }
            }
        }
    }
    if ($null -ne $primaryException) {
        throw $primaryException
    }
}

function ConvertTo-CanonicalLinesBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record
    )

    $builder = [System.Text.StringBuilder]::new()
    foreach ($keyObject in $Record.Keys) {
        $key = [string]$keyObject
        $value = [string]$Record[$keyObject]
        if (
            $key -cnotmatch "^[a-z0-9._]+$" -or
            $value.Length -eq 0 -or
            $value.IndexOf("`r", [System.StringComparison]::Ordinal) -ge 0 -or
            $value.IndexOf("`n", [System.StringComparison]::Ordinal) -ge 0 -or
            $value.IndexOf([char]0) -ge 0
        ) {
            Throw-ControllerFault -Code "CANONICAL_LINE_VALUE_REFUSED"
        }
        $null = $builder.Append($key)
        $null = $builder.Append('=')
        $null = $builder.Append($value)
        $null = $builder.Append("`n")
    }
    return [System.Text.UTF8Encoding]::new($false, $true).GetBytes($builder.ToString())
}

function Parse-CanonicalLines {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes,

        [Parameter(Mandatory = $true)]
        [string[]]$ExpectedKeys,

        [Parameter(Mandatory = $true)]
        [int]$MaximumBytes
    )

    if ($Bytes.Length -eq 0 -or $Bytes.Length -gt $MaximumBytes) {
        Throw-ControllerFault -Code "CANONICAL_RECORD_SIZE_REFUSED"
    }
    if ($Bytes.Length -ge 3 -and $Bytes[0] -eq 0xEF -and $Bytes[1] -eq 0xBB -and $Bytes[2] -eq 0xBF) {
        Throw-ControllerFault -Code "CANONICAL_RECORD_BOM_REFUSED"
    }
    $text = [System.Text.UTF8Encoding]::new($false, $true).GetString($Bytes)
    if ($text.IndexOf("`r", [System.StringComparison]::Ordinal) -ge 0 -or -not $text.EndsWith("`n", [System.StringComparison]::Ordinal)) {
        Throw-ControllerFault -Code "CANONICAL_RECORD_NEWLINE_REFUSED"
    }
    foreach ($character in $text.ToCharArray()) {
        $code = [int][char]$character
        if ($code -gt 126 -or ($code -lt 32 -and $code -ne 10)) {
            Throw-ControllerFault -Code "CANONICAL_RECORD_CHARACTER_REFUSED"
        }
    }
    $lines = $text.Substring(0, $text.Length - 1).Split([char]10)
    if ($lines.Count -ne $ExpectedKeys.Count) {
        Throw-ControllerFault -Code "CANONICAL_RECORD_FIELD_COUNT_REFUSED"
    }
    $record = [ordered]@{}
    for ($index = 0; $index -lt $ExpectedKeys.Count; $index += 1) {
        $line = [string]$lines[$index]
        $separator = $line.IndexOf('=')
        if ($separator -le 0) {
            Throw-ControllerFault -Code "CANONICAL_RECORD_SEPARATOR_REFUSED"
        }
        $key = $line.Substring(0, $separator)
        $value = $line.Substring($separator + 1)
        if ($key -cne $ExpectedKeys[$index] -or $value.Length -eq 0 -or $record.Contains($key)) {
            Throw-ControllerFault -Code "CANONICAL_RECORD_SCHEMA_REFUSED"
        }
        $record.Add($key, $value)
    }
    return $record
}

function ConvertFrom-ExactPositiveInt64 {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Value,

        [Parameter(Mandatory = $true)]
        [string]$Field
    )

    if ($Value -cnotmatch "^[1-9][0-9]*$") {
        Throw-ControllerFault -Code ("EXACT_INTEGER_REFUSED_" + $Field)
    }
    $parsed = [int64]0
    if (-not [int64]::TryParse(
        $Value,
        [System.Globalization.NumberStyles]::None,
        [System.Globalization.CultureInfo]::InvariantCulture,
        [ref]$parsed
    )) {
        Throw-ControllerFault -Code ("EXACT_INTEGER_REFUSED_" + $Field)
    }
    return $parsed
}

function Get-RoleDefinitions {
    return @(
        [ordered]@{
            role = "POWERSHELL7"
            product = "POWERSHELL"
            version = "SYNTHETIC-7"
            architecture = "WIN-X64"
            filename = "powershell-7-win-x64.zip"
            initial_url = "https://www.python.org/mrie-synthetic/powershell-7-win-x64.zip"
            redirect_hosts = "www.python.org"
            redirect_path_prefix = "/mrie-synthetic/"
            ceiling = [int64]536870912
            payload_text = "MRIE_SYNTHETIC_POWERSHELL7_PAYLOAD_V1`n"
        },
        [ordered]@{
            role = "PORTABLE_GIT"
            product = "GIT_FOR_WINDOWS"
            version = "SYNTHETIC-PORTABLE"
            architecture = "WIN-X64"
            filename = "portable-git-win-x64.zip"
            initial_url = "https://github.com/mrie-synthetic/portable-git-win-x64.zip"
            redirect_hosts = "github.com,release-assets.githubusercontent.com"
            redirect_path_prefix = "/mrie-synthetic/"
            ceiling = [int64]536870912
            payload_text = "MRIE_SYNTHETIC_PORTABLE_GIT_PAYLOAD_V1`n"
        },
        [ordered]@{
            role = "CPYTHON"
            product = "CPYTHON_EMBED"
            version = "3.12.10-SYNTHETIC"
            architecture = "WIN-X64"
            filename = "python-3.12.10-embed-amd64.zip"
            initial_url = "https://www.python.org/mrie-synthetic/python-3.12.10-embed-amd64.zip"
            redirect_hosts = "www.python.org"
            redirect_path_prefix = "/mrie-synthetic/"
            ceiling = [int64]268435456
            payload_text = "MRIE_SYNTHETIC_CPYTHON_EMBED_PAYLOAD_V1`n"
        }
    )
}

function New-SyntheticProvider {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Fault
    )

    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    $roles = Get-RoleDefinitions
    $payloads = [ordered]@{}
    foreach ($role in $roles) {
        $bytes = $encoding.GetBytes([string]$role.payload_text)
        $payloads.Add([string]$role.role, $bytes)
    }
    return [ordered]@{
        kind = $script:SyntheticProviderKind
        fault = $Fault
        roles = $roles
        payloads = $payloads
        source_handle_counter = 0
    }
}

function Get-MetadataPlanExpectedKeys {
    $keys = [System.Collections.Generic.List[string]]::new()
    $keys.Add("schema_version")
    $keys.Add("plan_id")
    $keys.Add("source_count")
    for ($index = 1; $index -le 3; $index += 1) {
        foreach ($suffix in @(
            "role", "initial_url", "redirect_hosts", "redirect_path_prefix",
            "query_policy", "max_redirects", "expected_media_type"
        )) {
            $keys.Add("source" + $index + "." + $suffix)
        }
    }
    foreach ($key in @(
        "assurance_profile",
        "identity_assurance",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection",
        "filesystem_containment",
        "filesystem_access_evidence",
        "atomic_filesystem_capacity_enforcement",
        "outside_root_filesystem_effects",
        "network_egress_protection",
        "native_egress",
        "clean_environment_proof",
        "hermeticity",
        "accepted_data_access",
        "process_tree_containment"
    )) {
        $keys.Add($key)
    }
    return $keys.ToArray()
}

function Get-SourceCatalogExpectedKeys {
    $keys = [System.Collections.Generic.List[string]]::new()
    $keys.Add("schema_version")
    $keys.Add("catalog_id")
    $keys.Add("role_count")
    for ($index = 1; $index -le 3; $index += 1) {
        foreach ($suffix in @(
            "role", "product", "version", "architecture", "filename",
            "initial_url", "redirect_hosts", "redirect_path_prefix", "query_policy",
            "max_redirects", "expected_length", "expected_sha256", "role_ceiling",
            "evidence_identity", "authentication_disposition"
        )) {
            $keys.Add("role" + $index + "." + $suffix)
        }
    }
    foreach ($key in @(
        "assurance_profile",
        "identity_assurance",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection",
        "filesystem_containment",
        "filesystem_access_evidence",
        "atomic_filesystem_capacity_enforcement",
        "outside_root_filesystem_effects",
        "network_egress_protection",
        "native_egress",
        "clean_environment_proof",
        "hermeticity",
        "accepted_data_access",
        "process_tree_containment"
    )) {
        $keys.Add($key)
    }
    return $keys.ToArray()
}

function Get-SyntheticMetadataPlanBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider
    )

    $record = [ordered]@{
        schema_version = $script:MetadataPlanSchema
        plan_id = "RULE86-SYNTHETIC-METADATA-PLAN-V1"
        source_count = "3"
    }
    $index = 0
    foreach ($role in $Provider.roles) {
        $index += 1
        $initialUrl = [string]$role.initial_url
        if ($Provider.fault -ceq "UNAPPROVED_INITIAL_HOST" -and $index -eq 1) {
            $initialUrl = "https://unapproved.invalid/mrie-synthetic/payload.zip"
        }
        $record.Add("source" + $index + ".role", [string]$role.role)
        $record.Add("source" + $index + ".initial_url", $initialUrl)
        $record.Add("source" + $index + ".redirect_hosts", [string]$role.redirect_hosts)
        $record.Add("source" + $index + ".redirect_path_prefix", [string]$role.redirect_path_prefix)
        $record.Add("source" + $index + ".query_policy", "EMPTY")
        $record.Add("source" + $index + ".max_redirects", "4")
        $record.Add("source" + $index + ".expected_media_type", "application/octet-stream")
    }
    Add-ReducedAssuranceLineFields -Record $record
    return ConvertTo-CanonicalLinesBytes -Record $record
}

function Get-SyntheticCatalogBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider
    )

    $record = [ordered]@{
        schema_version = $script:SourceCatalogSchema
        catalog_id = "RULE86-SYNTHETIC-SOURCE-CATALOG-V1"
        role_count = "3"
    }
    $index = 0
    foreach ($role in $Provider.roles) {
        $index += 1
        $roleName = [string]$role.role
        $payload = [byte[]]$Provider.payloads[[string]$role.role]
        $expectedLength = [int64]$payload.Length
        if ($Provider.fault -ceq "ZERO_LENGTH" -and $index -eq 1) {
            $expectedLength = 0
        }
        elseif ($Provider.fault -ceq "ONE_BYTE_OVER_LIMIT" -and $index -eq 1) {
            $expectedLength = [int64]$role.ceiling + 1
        }
        $expectedHash = Get-Sha256Hex -Bytes $payload
        if ($Provider.fault -ceq "WRONG_SHA256" -and $index -eq 1) {
            $expectedHash = "0000000000000000000000000000000000000000000000000000000000000000"
        }
        $record.Add("role" + $index + ".role", $roleName)
        $record.Add("role" + $index + ".product", [string]$role.product)
        $record.Add("role" + $index + ".version", [string]$role.version)
        $record.Add("role" + $index + ".architecture", [string]$role.architecture)
        $record.Add("role" + $index + ".filename", [string]$role.filename)
        $record.Add("role" + $index + ".initial_url", [string]$role.initial_url)
        $record.Add("role" + $index + ".redirect_hosts", [string]$role.redirect_hosts)
        $record.Add("role" + $index + ".redirect_path_prefix", [string]$role.redirect_path_prefix)
        $record.Add("role" + $index + ".query_policy", "EMPTY")
        $record.Add("role" + $index + ".max_redirects", "4")
        $record.Add("role" + $index + ".expected_length", $expectedLength.ToString([System.Globalization.CultureInfo]::InvariantCulture))
        $record.Add("role" + $index + ".expected_sha256", $expectedHash)
        $record.Add("role" + $index + ".role_ceiling", ([int64]$role.ceiling).ToString([System.Globalization.CultureInfo]::InvariantCulture))
        $record.Add("role" + $index + ".evidence_identity", "SYNTHETIC-IN-PROCESS-" + $index)
        $record.Add("role" + $index + ".authentication_disposition", "SYNTHETIC_NOT_UPSTREAM_AUTHENTICATED")
    }
    Add-ReducedAssuranceLineFields -Record $record
    return ConvertTo-CanonicalLinesBytes -Record $record
}

function Assert-AllowedInitialUri {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Value,

        [Parameter(Mandatory = $true)]
        [string]$AllowedHosts,

        [Parameter(Mandatory = $true)]
        [string]$PathPrefix
    )

    $uri = [System.Uri]::new($Value, [System.UriKind]::Absolute)
    if (
        $uri.Scheme -cne "https" -or $uri.Port -ne 443 -or
        $uri.UserInfo.Length -ne 0 -or $uri.Fragment.Length -ne 0 -or
        $uri.Query.Length -ne 0 -or
        $uri.DnsSafeHost -cnotmatch "^[a-z0-9.-]+$" -or
        $uri.DnsSafeHost -cne $uri.DnsSafeHost.ToLowerInvariant() -or
        $uri.AbsolutePath.StartsWith($PathPrefix, [System.StringComparison]::Ordinal) -eq $false
    ) {
        Throw-ControllerFault -Code "INITIAL_URI_POLICY_REFUSED"
    }
    $initialHost = [string]$AllowedHosts.Split(',')[0]
    if ($uri.DnsSafeHost -cne $initialHost) {
        Throw-ControllerFault -Code "INITIAL_HOST_REFUSED"
    }
    return $uri
}

function Parse-MetadataPlan {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $record = Parse-CanonicalLines -Bytes $Bytes -ExpectedKeys (Get-MetadataPlanExpectedKeys) -MaximumBytes 65536
    Assert-ReducedAssuranceLineFields -Record $record
    if (
        $record.schema_version -cne $script:MetadataPlanSchema -or
        $record.plan_id -cne "RULE86-SYNTHETIC-METADATA-PLAN-V1" -or
        $record.source_count -cne "3"
    ) {
        Throw-ControllerFault -Code "METADATA_PLAN_HEADER_REFUSED"
    }
    $definitions = @(Get-RoleDefinitions)
    $roles = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    for ($index = 1; $index -le 3; $index += 1) {
        $prefix = "source" + $index + "."
        $role = [string]$record[$prefix + "role"]
        $definition = $definitions[$index - 1]
        if ($role -cne [string]$definition.role -or -not $roles.Add($role)) {
            Throw-ControllerFault -Code "METADATA_PLAN_ROLE_MAP_REFUSED"
        }
        $maxRedirects = ConvertFrom-ExactPositiveInt64 -Value ([string]$record[$prefix + "max_redirects"]) -Field "MAX_REDIRECTS"
        if ($maxRedirects -ne 4) {
            Throw-ControllerFault -Code "METADATA_PLAN_REDIRECT_LIMIT_REFUSED"
        }
        if (
            [string]$record[$prefix + "query_policy"] -cne "EMPTY" -or
            [string]$record[$prefix + "expected_media_type"] -cne "application/octet-stream"
        ) {
            Throw-ControllerFault -Code "METADATA_PLAN_POLICY_REFUSED"
        }
        if (
            [string]$record[$prefix + "redirect_hosts"] -cne [string]$definition.redirect_hosts -or
            [string]$record[$prefix + "redirect_path_prefix"] -cne [string]$definition.redirect_path_prefix
        ) {
            Throw-ControllerFault -Code "METADATA_PLAN_SOURCE_CONTRACT_REFUSED"
        }
        $null = Assert-AllowedInitialUri `
            -Value ([string]$record[$prefix + "initial_url"]) `
            -AllowedHosts ([string]$definition.redirect_hosts) `
            -PathPrefix ([string]$definition.redirect_path_prefix)
        if ([string]$record[$prefix + "initial_url"] -cne [string]$definition.initial_url) {
            Throw-ControllerFault -Code "METADATA_PLAN_INITIAL_URL_REFUSED"
        }
    }
    return $record
}

function Parse-SourceCatalog {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $record = Parse-CanonicalLines -Bytes $Bytes -ExpectedKeys (Get-SourceCatalogExpectedKeys) -MaximumBytes 65536
    Assert-ReducedAssuranceLineFields -Record $record
    if (
        $record.schema_version -cne $script:SourceCatalogSchema -or
        $record.catalog_id -cne "RULE86-SYNTHETIC-SOURCE-CATALOG-V1" -or
        $record.role_count -cne "3"
    ) {
        Throw-ControllerFault -Code "SOURCE_CATALOG_HEADER_REFUSED"
    }
    $definitions = @(Get-RoleDefinitions)
    $roles = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    for ($index = 1; $index -le 3; $index += 1) {
        $prefix = "role" + $index + "."
        $role = [string]$record[$prefix + "role"]
        $definition = $definitions[$index - 1]
        if ($role -cne [string]$definition.role -or -not $roles.Add($role)) {
            Throw-ControllerFault -Code "SOURCE_CATALOG_ROLE_MAP_REFUSED"
        }
        $expectedLength = ConvertFrom-ExactPositiveInt64 -Value ([string]$record[$prefix + "expected_length"]) -Field "EXPECTED_LENGTH"
        $roleCeiling = ConvertFrom-ExactPositiveInt64 -Value ([string]$record[$prefix + "role_ceiling"]) -Field "ROLE_CEILING"
        $maxRedirects = ConvertFrom-ExactPositiveInt64 -Value ([string]$record[$prefix + "max_redirects"]) -Field "MAX_REDIRECTS"
        if ($roleCeiling -ne [int64]$definition.ceiling -or $expectedLength -gt [int64]$definition.ceiling) {
            Throw-ControllerFault -Code "SOURCE_CATALOG_LENGTH_OVER_LIMIT"
        }
        if (
            [string]$record[$prefix + "product"] -cne [string]$definition.product -or
            [string]$record[$prefix + "version"] -cne [string]$definition.version -or
            [string]$record[$prefix + "architecture"] -cne [string]$definition.architecture -or
            [string]$record[$prefix + "filename"] -cne [string]$definition.filename -or
            [string]$record[$prefix + "redirect_hosts"] -cne [string]$definition.redirect_hosts -or
            [string]$record[$prefix + "redirect_path_prefix"] -cne [string]$definition.redirect_path_prefix -or
            [string]$record[$prefix + "query_policy"] -cne "EMPTY" -or
            $maxRedirects -ne 4 -or
            [string]$record[$prefix + "evidence_identity"] -cne ("SYNTHETIC-IN-PROCESS-" + $index) -or
            [string]$record[$prefix + "authentication_disposition"] -cne "SYNTHETIC_NOT_UPSTREAM_AUTHENTICATED"
        ) {
            Throw-ControllerFault -Code "SOURCE_CATALOG_ROLE_CONTRACT_REFUSED"
        }
        if ([string]$record[$prefix + "expected_sha256"] -cnotmatch "^[0-9A-F]{64}$") {
            Throw-ControllerFault -Code "SOURCE_CATALOG_SHA256_REFUSED"
        }
        $null = Assert-AllowedInitialUri `
            -Value ([string]$record[$prefix + "initial_url"]) `
            -AllowedHosts ([string]$definition.redirect_hosts) `
            -PathPrefix ([string]$definition.redirect_path_prefix)
        if ([string]$record[$prefix + "initial_url"] -cne [string]$definition.initial_url) {
            Throw-ControllerFault -Code "SOURCE_CATALOG_INITIAL_URL_REFUSED"
        }
    }
    return $record
}

function Get-RoleIndex {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Catalog,

        [Parameter(Mandatory = $true)]
        [string]$Role
    )

    for ($index = 1; $index -le 3; $index += 1) {
        if ([string]$Catalog["role" + $index + ".role"] -ceq $Role) {
            return $index
        }
    }
    Throw-ControllerFault -Code "ROLE_NOT_IN_CATALOG"
}

function Get-SyntheticRedirectChain {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Role,

        [Parameter(Mandatory = $true)]
        [string]$InitialUrl,

        [Parameter(Mandatory = $true)]
        [string]$Fault
    )

    $chain = [System.Collections.Generic.List[string]]::new()
    $chain.Add($InitialUrl)
    if ($Role -ceq "PORTABLE_GIT") {
        if ($Fault -ceq "UNAPPROVED_REDIRECT_HOST") {
            $chain.Add("https://unapproved.invalid/mrie-synthetic/asset.zip")
        }
        elseif ($Fault -ceq "UNAPPROVED_REDIRECT_PATH") {
            $chain.Add("https://release-assets.githubusercontent.com/not-approved/asset.zip")
        }
        elseif ($Fault -ceq "QUERY_DRIFT") {
            $chain.Add("https://release-assets.githubusercontent.com/mrie-synthetic/asset.zip?drift=1")
        }
        elseif ($Fault -ceq "REDIRECT_LOOP") {
            $chain.Add("https://release-assets.githubusercontent.com/mrie-synthetic/asset.zip")
            $chain.Add($InitialUrl)
        }
        elseif ($Fault -ceq "REDIRECT_LIMIT") {
            for ($index = 1; $index -le 5; $index += 1) {
                $chain.Add("https://release-assets.githubusercontent.com/mrie-synthetic/asset-" + $index + ".zip")
            }
        }
        elseif ($Fault -ceq "HTTPS_DOWNGRADE") {
            $chain.Add("http://release-assets.githubusercontent.com/mrie-synthetic/asset.zip")
        }
    }
    return $chain.ToArray()
}

function Get-SyntheticResponseMetadata {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [string]$Role
    )

    if (-not $Provider.payloads.Contains($Role)) {
        Throw-ControllerFault -Code "SYNTHETIC_RESPONSE_ROLE_REFUSED"
    }
    $declaredLength = [int64]([byte[]]$Provider.payloads[$Role]).Length
    if ($Provider.fault -ceq "WRONG_DECLARED_LENGTH" -and $Role -ceq "POWERSHELL7") {
        $declaredLength += 1
    }
    $response = [ordered]@{
        role = $Role
        declared_length = $declaredLength.ToString([System.Globalization.CultureInfo]::InvariantCulture)
        media_type = "application/octet-stream"
        content_encoding = "IDENTITY"
        transfer_framing = "CONTENT_LENGTH"
    }
    Add-ReducedAssuranceJsonFields -Record $response
    return $response
}

function Assert-RedirectChain {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Chain,

        [Parameter(Mandatory = $true)]
        [string]$AllowedHosts,

        [Parameter(Mandatory = $true)]
        [string]$PathPrefix,

        [Parameter(Mandatory = $true)]
        [int]$MaximumRedirects
    )

    if ($Chain.Count -lt 1 -or ($Chain.Count - 1) -gt $MaximumRedirects) {
        Throw-ControllerFault -Code "REDIRECT_LIMIT_REFUSED"
    }
    $visited = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    for ($index = 0; $index -lt $Chain.Count; $index += 1) {
        $value = [string]$Chain[$index]
        if (-not $visited.Add($value)) {
            Throw-ControllerFault -Code "REDIRECT_LOOP_REFUSED"
        }
        $uri = [System.Uri]::new($value, [System.UriKind]::Absolute)
        if (
            $uri.Scheme -cne "https" -or $uri.Port -ne 443 -or
            $uri.UserInfo.Length -ne 0 -or $uri.Fragment.Length -ne 0 -or
            $uri.Query.Length -ne 0 -or
            -not $uri.AbsolutePath.StartsWith($PathPrefix, [System.StringComparison]::Ordinal)
        ) {
            Throw-ControllerFault -Code "REDIRECT_URI_POLICY_REFUSED"
        }
        $allowed = $false
        foreach ($host in $AllowedHosts.Split(',')) {
            if ($uri.DnsSafeHost -ceq $host) {
                $allowed = $true
            }
        }
        if (-not $allowed) {
            Throw-ControllerFault -Code "REDIRECT_HOST_REFUSED"
        }
    }
}

function New-ActionState {
    return [ordered]@{
        initial_root_preflight_complete = $false
        initial_root_preflight_clean = $false
        initial_root_fingerprint = "UNSET"
        repeated_root_preflight_complete = $false
        repeated_root_preflight_equal = $false
        contact_intent_started = $false
        contact_intent_durable = $false
        external_contact_possible = $false
        mutation_intent_started = $false
        mutation_intent_durable = $false
        governed_object_created = $false
        mutation_uncertain = $false
        governed_mutation_uncertain = $false
        observed_flow_fault_code = "NONE"
        primary_fault_code = "NONE"
        secondary_safety_fault_code = "NONE"
        complete = $false
        roles_completed = 0
        all_mutations = [System.Collections.Generic.List[object]]::new()
        scaffold_objects = [System.Collections.Generic.List[object]]::new()
        created_objects = [System.Collections.Generic.List[object]]::new()
        retained_records = [System.Collections.Generic.List[object]]::new()
        observed_objects = [System.Collections.Generic.List[object]]::new()
    }
}

function Resolve-MetadataTerminal {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    if ($State.complete) {
        return "OFFICIAL_METADATA_CAPTURE_COMPLETE_CANDIDATE"
    }
    if ($State.contact_intent_started -or $State.external_contact_possible) {
        return "PARTIAL_OR_UNCERTAIN_METADATA_CAPTURE_RETAINED"
    }
    return "METADATA_PRECONTACT_REFUSED"
}

function Resolve-PackageTerminal {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    if ($State.complete) {
        return "OFFICIAL_TRANSFER_COMPLETE_UNVERIFIED"
    }
    if (
        $State.mutation_intent_started -or
        $State.governed_object_created -or
        $State.governed_mutation_uncertain
    ) {
        return "PARTIAL_OFFICIAL_TRANSFER_RETAINED"
    }
    if ($State.contact_intent_started -or $State.external_contact_possible) {
        if (
            -not $State.initial_root_preflight_clean -or
            -not $State.repeated_root_preflight_complete -or
            -not $State.repeated_root_preflight_equal
        ) {
            return "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED"
        }
        return "PACKAGE_POSTCONTACT_REFUSED"
    }
    if (-not $State.initial_root_preflight_complete -or -not $State.initial_root_preflight_clean) {
        return "PACKAGE_PRECONTACT_TOKEN_UNUSABLE_RETAINED"
    }
    return "PACKAGE_PRECONTACT_REFUSED"
}

function Get-OutcomeDisposition {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Outcome
    )

    switch -CaseSensitive ($Outcome) {
        "METADATA_PRECONTACT_REFUSED" {
            return @("NOT_CONSUMED", "UNTOUCHED_UNCONSUMED")
        }
        "PARTIAL_OR_UNCERTAIN_METADATA_CAPTURE_RETAINED" {
            return @("AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY", "UNTOUCHED_UNCONSUMED")
        }
        "OFFICIAL_METADATA_CAPTURE_COMPLETE_CANDIDATE" {
            return @("CONSUMED", "UNTOUCHED_UNCONSUMED")
        }
        "PACKAGE_PRECONTACT_REFUSED" {
            return @("NOT_CONSUMED", "UNTOUCHED_UNCONSUMED")
        }
        "PACKAGE_PRECONTACT_TOKEN_UNUSABLE_RETAINED" {
            return @("NOT_CONSUMED", "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE")
        }
        "PACKAGE_POSTCONTACT_REFUSED" {
            return @("AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY", "UNTOUCHED_UNCONSUMED")
        }
        "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" {
            return @("AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY", "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE")
        }
        "PARTIAL_OFFICIAL_TRANSFER_RETAINED" {
            return @("AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY", "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE")
        }
        "OFFICIAL_TRANSFER_COMPLETE_UNVERIFIED" {
            return @("CONSUMED", "CONSUMED_PERMANENTLY")
        }
        default {
            return @("NOT_APPLICABLE", "NOT_APPLICABLE")
        }
    }
}

function Invoke-FaultPoint {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ConfiguredFault,

        [Parameter(Mandatory = $true)]
        [string]$Point
    )

    if ($ConfiguredFault -ceq $Point) {
        Throw-ControllerFault -Code ("INJECTED_" + $Point)
    }
}

function Get-RootPreflight {
    param(
        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$Fault
    )

    if ($Fault -ceq "PREFLIGHT_UNCERTAIN") {
        $uncertain = [ordered]@{
            complete = $false
            clean = $false
            fingerprint = "UNPROVABLE"
        }
        Add-ReducedAssuranceJsonFields -Record $uncertain
        return $uncertain
    }
    $paths = @(
        [System.IO.Path]::Combine($CaseRoot, "runtime-supply-synthetic"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-supply-synthetic", "input"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-supply-synthetic", "input", "powershell-7-win-x64.zip"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-supply-synthetic", "input", "portable-git-win-x64.zip"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-provisioning-synthetic"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-provisioning-synthetic", "input"),
        [System.IO.Path]::Combine($CaseRoot, "runtime-provisioning-synthetic", "input", "python-3.12.10-embed-amd64.zip")
    )
    $builder = [System.Text.StringBuilder]::new()
    $clean = $true
    foreach ($path in $paths) {
        $state = Get-PathState -LiteralPath $path
        if ($state -cne "ABSENT") {
            $clean = $false
        }
        $null = $builder.Append($state)
        $null = $builder.Append('|')
    }
    $result = [ordered]@{
        complete = $true
        clean = $clean
        fingerprint = $builder.ToString()
    }
    Add-ReducedAssuranceJsonFields -Record $result
    return $result
}

function Write-PreflightEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [string]$Stage,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Preflight,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    if ($Stage -cnotin @("INITIAL", "REPEATED")) {
        Throw-ControllerFault -Code "PREFLIGHT_EVIDENCE_STAGE_REFUSED"
    }
    Assert-ReducedAssuranceJsonFields -Record $Preflight
    $fingerprintBytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes(
        [string]$Preflight.fingerprint
    )
    $record = [ordered]@{
        schema_version = $script:ControllerSchema
        record_kind = "ROOT_PREFLIGHT_EVIDENCE"
        case_id = $CaseId
        stage = $Stage
        complete = [bool]$Preflight.complete
        clean = [bool]$Preflight.clean
        fingerprint = [string]$Preflight.fingerprint
        fingerprint_sha256 = Get-Sha256Hex -Bytes $fingerprintBytes
        provider = $script:SyntheticProviderKind
    }
    Add-ReducedAssuranceJsonFields -Record $record
    $bytes = ConvertTo-ReducedAssuranceJsonBytes -Record $record -MaximumBytes $script:MaximumRecordBytes
    $path = [System.IO.Path]::Combine(
        $CaseRoot,
        "root-preflight-" + $Stage.ToLowerInvariant() + ".json"
    )
    Write-CreateOnceRecord `
        -LiteralPath $path `
        -Bytes $bytes `
        -MaximumBytes $script:MaximumRecordBytes `
        -Inventory $State.retained_records `
        -State $State
}

function Write-IntentRecord {
    param(
        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$Name,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $record = [ordered]@{
        schema_version = $script:ControllerSchema
        record_kind = $Name
        case_id = $CaseId
        provider = $script:SyntheticProviderKind
        durable_before_boundary = $true
    }
    Add-ReducedAssuranceJsonFields -Record $record
    $bytes = ConvertTo-ReducedAssuranceJsonBytes -Record $record -MaximumBytes $script:MaximumRecordBytes
    $path = [System.IO.Path]::Combine($CaseRoot, $Name + ".json")
    Write-CreateOnceRecord `
        -LiteralPath $path `
        -Bytes $bytes `
        -MaximumBytes $script:MaximumRecordBytes `
        -Inventory $State.retained_records `
        -State $State
}

function Open-SyntheticSourceHandles {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Handles
    )

    if ($Handles.Count -ne 0) {
        Throw-ControllerFault -Code "SOURCE_HANDLE_INVENTORY_NOT_EMPTY"
    }
    $roleNames = @("POWERSHELL7", "PORTABLE_GIT", "CPYTHON")
    if ($Provider.fault -ceq "MISSING_SOURCE_BINDING") {
        $roleNames = @("POWERSHELL7", "PORTABLE_GIT")
    }
    elseif ($Provider.fault -ceq "DUPLICATE_SOURCE_BINDING") {
        $roleNames = @("POWERSHELL7", "PORTABLE_GIT", "PORTABLE_GIT")
    }
    foreach ($roleName in $roleNames) {
        $Provider.source_handle_counter = [int]$Provider.source_handle_counter + 1
        $boundRole = $roleName
        if ($Provider.fault -ceq "CROSS_ROLE_SOURCE_BINDING" -and $roleName -ceq "POWERSHELL7") {
            $boundRole = "CPYTHON"
        }
        $payload = [byte[]]$Provider.payloads[$roleName]
        if ($Provider.fault -ceq "SHORT_STREAM" -and $roleName -ceq "POWERSHELL7") {
            $payload = $payload[0..($payload.Length - 2)]
        }
        elseif ($Provider.fault -ceq "EXTRA_BYTE" -and $roleName -ceq "POWERSHELL7") {
            $expanded = [byte[]]::new($payload.Length + 1)
            [Array]::Copy($payload, $expanded, $payload.Length)
            $expanded[$expanded.Length - 1] = [byte]0x5A
            $payload = $expanded
        }
        $handleRecord = [ordered]@{
            handle_id = "SYNTHETIC-HANDLE-" + ([int]$Provider.source_handle_counter).ToString("D3", [System.Globalization.CultureInfo]::InvariantCulture)
            declared_role = $roleName
            bound_role = $boundRole
            stream = $null
            read_calls = 0
        }
        $Handles.Add($handleRecord)
        $handleRecord.stream = [System.IO.MemoryStream]::new($payload, $false)
    }
}

function Assert-SourceBindings {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Handles
    )

    if ($Handles.Count -ne 3) {
        Throw-ControllerFault -Code "SOURCE_BINDING_COUNT_REFUSED"
    }
    $roles = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    $ids = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($handle in $Handles) {
        if (
            [string]$handle.declared_role -cne [string]$handle.bound_role -or
            -not $roles.Add([string]$handle.declared_role) -or
            -not $ids.Add([string]$handle.handle_id)
        ) {
            Throw-ControllerFault -Code "SOURCE_BINDING_ROLE_REFUSED"
        }
    }
}

function Read-SyntheticSource {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Handle,

        [Parameter(Mandatory = $true)]
        [byte[]]$Buffer,

        [Parameter(Mandatory = $true)]
        [int]$Count,

        [Parameter(Mandatory = $true)]
        [string]$Fault
    )

    $Handle.read_calls = [int]$Handle.read_calls + 1
    if ($Fault -ceq "READ_FAILURE" -and [string]$Handle.declared_role -ceq "POWERSHELL7" -and [int]$Handle.read_calls -eq 2) {
        Throw-ControllerFault -Code "SOURCE_READ_FAILURE"
    }
    return $Handle.stream.Read($Buffer, 0, $Count)
}

function Assert-PreDebit {
    param(
        [Parameter(Mandatory = $true)]
        [int64]$CurrentLength,

        [Parameter(Mandatory = $true)]
        [int64]$Increment,

        [Parameter(Mandatory = $true)]
        [int64]$ExpectedLength,

        [Parameter(Mandatory = $true)]
        [int64]$RoleCeiling,

        [Parameter(Mandatory = $true)]
        [int64]$AggregateCurrent,

        [Parameter(Mandatory = $true)]
        [int64]$AggregateCeiling
    )

    if ($Increment -lt 0 -or $CurrentLength -lt 0 -or $AggregateCurrent -lt 0) {
        Throw-ControllerFault -Code "PREDEBIT_NEGATIVE_REFUSED"
    }
    if (
        $CurrentLength -gt $ExpectedLength -or
        $Increment -gt ($ExpectedLength - $CurrentLength)
    ) {
        Throw-ControllerFault -Code "PREDEBIT_EXPECTED_LENGTH_REFUSED"
    }
    if (
        $CurrentLength -gt $RoleCeiling -or
        $Increment -gt ($RoleCeiling - $CurrentLength)
    ) {
        Throw-ControllerFault -Code "PREDEBIT_ROLE_CEILING_REFUSED"
    }
    if (
        $AggregateCurrent -gt $AggregateCeiling -or
        $Increment -gt ($AggregateCeiling - $AggregateCurrent)
    ) {
        Throw-ControllerFault -Code "PREDEBIT_AGGREGATE_CEILING_REFUSED"
    }
}

function Write-DestinationChunk {
    param(
        [Parameter(Mandatory = $true)]
        [System.IO.FileStream]$Stream,

        [Parameter(Mandatory = $true)]
        [byte[]]$Buffer,

        [Parameter(Mandatory = $true)]
        [int]$Count,

        [Parameter(Mandatory = $true)]
        [string]$Role,

        [Parameter(Mandatory = $true)]
        [string]$Fault,

        [Parameter(Mandatory = $true)]
        [int]$WriteOrdinal
    )

    $before = $Stream.Position
    $writeCount = $Count
    if ($Fault -ceq "SHORT_WRITE" -and $Role -ceq "POWERSHELL7" -and $WriteOrdinal -eq 1) {
        $writeCount = $Count - 1
    }
    if ($writeCount -gt 0) {
        $Stream.Write($Buffer, 0, $writeCount)
    }
    $advanced = $Stream.Position - $before
    if ($advanced -ne [int64]$writeCount) {
        Throw-ControllerFault -Code "DESTINATION_POSITION_MISMATCH"
    }
    return [int]$advanced
}

function Assert-RetainedFileIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [System.IO.FileStream]$Stream,

        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [int64]$ExpectedLength
    )

    $identity = Get-HandleIdentity -Handle $Stream.SafeFileHandle.DangerousGetHandle()
    if (
        ([uint32]$identity.attributes -band [uint32]0x10) -ne 0 -or
        ([uint32]$identity.attributes -band [uint32]0x400) -ne 0 -or
        [uint32]$identity.link_count -ne [uint32]1 -or
        [uint64]$identity.length -ne [uint64]$ExpectedLength -or
        -not [string]::Equals(
            [string]$identity.final_path,
            [System.IO.Path]::GetFullPath($LiteralPath),
            [System.StringComparison]::OrdinalIgnoreCase
        )
    ) {
        Throw-ControllerFault -Code "PAYLOAD_DIRECT_IDENTITY_REFUSED"
    }
    return $identity
}

function Invoke-OnePassPayloadTransfer {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Handle,

        [Parameter(Mandatory = $true)]
        [string]$DestinationPath,

        [Parameter(Mandatory = $true)]
        [int64]$ExpectedLength,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedSha256,

        [Parameter(Mandatory = $true)]
        [int64]$RoleCeiling,

        [Parameter(Mandatory = $true)]
        [ref]$AggregateWritten,

        [Parameter(Mandatory = $true)]
        [string]$Fault,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $role = [string]$Handle.declared_role
    $inventoryEntry = New-MutationInventoryEntry `
        -LiteralPath $DestinationPath `
        -ExpectedType "FILE" `
        -GovernedTokenMutation $true
    $State.created_objects.Add($inventoryEntry)
    $State.all_mutations.Add($inventoryEntry)
    Update-MutationUncertainty -State $State
    $hash = [System.Security.Cryptography.SHA256]::Create()
    $buffer = [byte[]]::new($script:SyntheticChunkBytes)
    $bytesWritten = [int64]0
    $writeOrdinal = 0
    $stream = $null
    $primaryException = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $DestinationPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None,
            4096,
            ([System.IO.FileOptions]::WriteThrough -bor [System.IO.FileOptions]::SequentialScan)
        )
        $inventoryEntry.creation_observed = $true
        $State.governed_object_created = $true
        $null = Assert-RetainedFileIdentity `
            -Stream $stream `
            -LiteralPath $DestinationPath `
            -ExpectedLength 0
        $inventoryEntry.direct_identity_verified = $true
        while ($bytesWritten -lt $ExpectedLength) {
            $remaining = $ExpectedLength - $bytesWritten
            $requested = [int][System.Math]::Min([int64]$buffer.Length, $remaining)
            $read = Read-SyntheticSource -Handle $Handle -Buffer $buffer -Count $requested -Fault $Fault
            if ($read -eq 0) {
                Throw-ControllerFault -Code "SHORT_STREAM_DETECTED"
            }
            Assert-PreDebit `
                -CurrentLength $bytesWritten `
                -Increment ([int64]$read) `
                -ExpectedLength $ExpectedLength `
                -RoleCeiling $RoleCeiling `
                -AggregateCurrent ([int64]$AggregateWritten.Value) `
                -AggregateCeiling $script:AggregatePayloadCeiling
            $writeOrdinal += 1
            $actualWrite = Write-DestinationChunk `
                -Stream $stream `
                -Buffer $buffer `
                -Count $read `
                -Role $role `
                -Fault $Fault `
                -WriteOrdinal $writeOrdinal
            if ($actualWrite -gt 0) {
                $null = $hash.TransformBlock($buffer, 0, $actualWrite, $buffer, 0)
                $bytesWritten += [int64]$actualWrite
                $AggregateWritten.Value = [int64]$AggregateWritten.Value + [int64]$actualWrite
            }
            if ($actualWrite -ne $read) {
                Throw-ControllerFault -Code "SHORT_WRITE_DETECTED"
            }
            if ($writeOrdinal -eq 1) {
                Invoke-FaultPoint -ConfiguredFault $Fault -Point ("MID_" + $role)
            }
        }
        $probe = [byte[]]::new(1)
        $extra = Read-SyntheticSource -Handle $Handle -Buffer $probe -Count 1 -Fault $Fault
        if ($extra -ne 0) {
            Throw-ControllerFault -Code "EXTRA_BYTE_DETECTED"
        }
        $null = $hash.TransformFinalBlock([byte[]]::new(0), 0, 0)
        $observedHash = ConvertTo-UpperHex -Bytes $hash.Hash
        if ($observedHash -cne $ExpectedSha256) {
            Throw-ControllerFault -Code "STREAMED_SHA256_MISMATCH"
        }
        if ($Fault -ceq "FLUSH_FAILURE" -and $role -ceq "POWERSHELL7") {
            Throw-ControllerFault -Code "INJECTED_FLUSH_FAILURE"
        }
        $stream.Flush($true)
        $null = Assert-RetainedFileIdentity `
            -Stream $stream `
            -LiteralPath $DestinationPath `
            -ExpectedLength $ExpectedLength
        $inventoryEntry.final_identity_verified = $true
        $inventoryEntry.content_complete = $true
        $inventoryEntry.mutation_settled = $true
        Update-MutationUncertainty -State $State
    }
    catch {
        $primaryException = $_.Exception
    }
    finally {
        try {
            $hash.Dispose()
        }
        catch {
            if ($null -eq $primaryException) {
                $primaryException = $_.Exception
            }
        }
        if ($null -ne $stream) {
            try {
                $stream.Dispose()
            }
            catch {
                if ($null -eq $primaryException) {
                    $primaryException = $_.Exception
                }
            }
        }
    }
    if ($null -ne $primaryException) {
        throw $primaryException
    }
}

function Write-MetadataEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [string]$Role,

        [Parameter(Mandatory = $true)]
        [string]$HandleId,

        [Parameter(Mandatory = $true)]
        [string]$InitialUrl,

        [Parameter(Mandatory = $true)]
        [int]$RedirectCount,

        [Parameter(Mandatory = $true)]
        [int64]$DeclaredLength,

        [Parameter(Mandatory = $true)]
        [string]$Fault,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $uriBytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes($InitialUrl)
    $record = [ordered]@{
        schema_version = $script:MetadataEvidenceSchema
        case_id = $CaseId
        role = $Role
        source_handle_id = $HandleId
        initial_uri_sha256 = Get-Sha256Hex -Bytes $uriBytes
        redirect_count = $RedirectCount
        declared_length = $DeclaredLength
        media_type = "application/octet-stream"
        provider = $script:SyntheticProviderKind
        authentication_disposition = "SYNTHETIC_NOT_UPSTREAM_AUTHENTICATED"
    }
    if ($Fault -ceq "EVIDENCE_LIMIT" -and $Role -ceq "POWERSHELL7") {
        $record.Add("injected_oversize", ("X" * ($script:MaximumRecordBytes + 1)))
    }
    Add-ReducedAssuranceJsonFields -Record $record
    $bytes = ConvertTo-ReducedAssuranceJsonBytes -Record $record -MaximumBytes $script:MaximumRecordBytes
    $path = [System.IO.Path]::Combine($CaseRoot, "metadata-" + $Role.ToLowerInvariant() + ".json")
    Write-CreateOnceRecord `
        -LiteralPath $path `
        -Bytes $bytes `
        -MaximumBytes $script:MaximumRecordBytes `
        -Inventory $State.retained_records `
        -State $State
}

function Invoke-RemoteMetadataPreflight {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Catalog,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Handles,

        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    Assert-SourceBindings -Handles $Handles
    foreach ($handle in $Handles) {
        $role = [string]$handle.declared_role
        $catalogIndex = Get-RoleIndex -Catalog $Catalog -Role $role
        $planIndex = 0
        for ($candidate = 1; $candidate -le 3; $candidate += 1) {
            if ([string]$Plan["source" + $candidate + ".role"] -ceq $role) {
                $planIndex = $candidate
            }
        }
        if ($planIndex -eq 0) {
            Throw-ControllerFault -Code "PLAN_ROLE_BINDING_MISSING"
        }
        $planPrefix = "source" + $planIndex + "."
        $catalogPrefix = "role" + $catalogIndex + "."
        $initialUrl = [string]$Plan[$planPrefix + "initial_url"]
        $chain = Get-SyntheticRedirectChain -Role $role -InitialUrl $initialUrl -Fault ([string]$Provider.fault)
        Assert-RedirectChain `
            -Chain $chain `
            -AllowedHosts ([string]$Plan[$planPrefix + "redirect_hosts"]) `
            -PathPrefix ([string]$Plan[$planPrefix + "redirect_path_prefix"]) `
            -MaximumRedirects 4
        $response = Get-SyntheticResponseMetadata -Provider $Provider -Role $role
        Assert-ReducedAssuranceJsonFields -Record $response
        if (
            [string]$response.role -cne $role -or
            [string]$response.media_type -cne "application/octet-stream" -or
            [string]$response.content_encoding -cne "IDENTITY" -or
            [string]$response.transfer_framing -cne "CONTENT_LENGTH"
        ) {
            Throw-ControllerFault -Code "REMOTE_RESPONSE_POLICY_REFUSED"
        }
        $declaredLength = ConvertFrom-ExactPositiveInt64 `
            -Value ([string]$response.declared_length) `
            -Field "REMOTE_DECLARED_LENGTH"
        $catalogLength = ConvertFrom-ExactPositiveInt64 `
            -Value ([string]$Catalog[$catalogPrefix + "expected_length"]) `
            -Field "CATALOG_EXPECTED_LENGTH"
        if ($declaredLength -ne $catalogLength) {
            Throw-ControllerFault -Code "REMOTE_DECLARED_LENGTH_MISMATCH"
        }
        Write-MetadataEvidence `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -Role $role `
            -HandleId ([string]$handle.handle_id) `
            -InitialUrl $initialUrl `
            -RedirectCount ($chain.Count - 1) `
            -DeclaredLength $declaredLength `
            -Fault ([string]$Provider.fault) `
            -State $State
    }
}

function Invoke-MetadataCaptureResponses {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Handles,

        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    Assert-SourceBindings -Handles $Handles
    foreach ($handle in $Handles) {
        $role = [string]$handle.declared_role
        $planIndex = 0
        for ($candidate = 1; $candidate -le 3; $candidate += 1) {
            if ([string]$Plan["source" + $candidate + ".role"] -ceq $role) {
                $planIndex = $candidate
            }
        }
        if ($planIndex -eq 0) {
            Throw-ControllerFault -Code "METADATA_PLAN_ROLE_BINDING_MISSING"
        }
        $prefix = "source" + $planIndex + "."
        $initialUrl = [string]$Plan[$prefix + "initial_url"]
        $chain = Get-SyntheticRedirectChain -Role $role -InitialUrl $initialUrl -Fault ([string]$Provider.fault)
        Assert-RedirectChain `
            -Chain $chain `
            -AllowedHosts ([string]$Plan[$prefix + "redirect_hosts"]) `
            -PathPrefix ([string]$Plan[$prefix + "redirect_path_prefix"]) `
            -MaximumRedirects 4
        $response = Get-SyntheticResponseMetadata -Provider $Provider -Role $role
        Assert-ReducedAssuranceJsonFields -Record $response
        if (
            [string]$response.role -cne $role -or
            [string]$response.media_type -cne "application/octet-stream" -or
            [string]$response.content_encoding -cne "IDENTITY" -or
            [string]$response.transfer_framing -cne "CONTENT_LENGTH"
        ) {
            Throw-ControllerFault -Code "METADATA_RESPONSE_POLICY_REFUSED"
        }
        $declaredLength = ConvertFrom-ExactPositiveInt64 `
            -Value ([string]$response.declared_length) `
            -Field "METADATA_DECLARED_LENGTH"
        Write-MetadataEvidence `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -Role $role `
            -HandleId ([string]$handle.handle_id) `
            -InitialUrl $initialUrl `
            -RedirectCount ($chain.Count - 1) `
            -DeclaredLength $declaredLength `
            -Fault ([string]$Provider.fault) `
            -State $State
    }
}

function Close-SyntheticHandles {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$Handles
    )

    $firstCloseException = $null
    foreach ($handle in $Handles) {
        if ($null -ne $handle.stream) {
            try {
                $handle.stream.Dispose()
            }
            catch {
                if ($null -eq $firstCloseException) {
                    $firstCloseException = $_.Exception
                }
            }
        }
    }
    if ($null -ne $firstCloseException) {
        throw $firstCloseException
    }
}

function Invoke-SharedMetadataFlow {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $handles = [System.Collections.Generic.List[object]]::new()
    $primaryException = $null
    try {
        $plan = Parse-MetadataPlan -Bytes (Get-SyntheticMetadataPlanBytes -Provider $Provider)
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_BEFORE_CONTACT_INTENT"
        $State.contact_intent_started = $true
        Write-IntentRecord -CaseRoot $CaseRoot -Name "metadata-contact-intent" -CaseId $CaseId -State $State
        $State.contact_intent_durable = $true
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_AFTER_CONTACT_INTENT"
        $State.external_contact_possible = $true
        Open-SyntheticSourceHandles -Provider $Provider -Handles $handles
        Invoke-MetadataCaptureResponses `
            -Provider $Provider `
            -Plan $plan `
            -Handles $handles `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -State $State
        $State.complete = $true
    }
    catch {
        $primaryException = $_.Exception
    }
    finally {
        try {
            Close-SyntheticHandles -Handles $handles
        }
        catch {
            if ($null -eq $primaryException) {
                $primaryException = $_.Exception
            }
        }
    }
    if ($null -ne $primaryException) {
        throw $primaryException
    }
}

function Invoke-SharedPackageFlow {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Provider,

        [Parameter(Mandatory = $true)]
        [string]$CaseRoot,

        [Parameter(Mandatory = $true)]
        [string]$CaseId,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    $handles = [System.Collections.Generic.List[object]]::new()
    $primaryException = $null
    $supplyRoot = [System.IO.Path]::Combine($CaseRoot, "runtime-supply-synthetic")
    $supplyInput = [System.IO.Path]::Combine($supplyRoot, "input")
    $provisioningRoot = [System.IO.Path]::Combine($CaseRoot, "runtime-provisioning-synthetic")
    $provisioningInput = [System.IO.Path]::Combine($provisioningRoot, "input")
    try {
        $initial = Get-RootPreflight -CaseRoot $CaseRoot -Fault ([string]$Provider.fault)
        $State.initial_root_preflight_complete = [bool]$initial.complete
        $State.initial_root_preflight_clean = [bool]$initial.clean
        $State.initial_root_fingerprint = [string]$initial.fingerprint
        Write-PreflightEvidence `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -Stage "INITIAL" `
            -Preflight $initial `
            -State $State
        if (-not $State.initial_root_preflight_complete -or -not $State.initial_root_preflight_clean) {
            Throw-ControllerFault -Code "INITIAL_ROOT_PREFLIGHT_REFUSED"
        }
        $plan = Parse-MetadataPlan -Bytes (Get-SyntheticMetadataPlanBytes -Provider $Provider)
        $catalog = Parse-SourceCatalog -Bytes (Get-SyntheticCatalogBytes -Provider $Provider)
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_BEFORE_CONTACT_INTENT"
        if ([string]$Provider.fault -ceq "PRECONTACT_REFUSAL") {
            Throw-ControllerFault -Code "INJECTED_PRECONTACT_REFUSAL"
        }
        $State.contact_intent_started = $true
        Write-IntentRecord -CaseRoot $CaseRoot -Name "package-contact-intent" -CaseId $CaseId -State $State
        $State.contact_intent_durable = $true
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_AFTER_CONTACT_INTENT"
        $State.external_contact_possible = $true
        Open-SyntheticSourceHandles -Provider $Provider -Handles $handles
        Invoke-RemoteMetadataPreflight `
            -Provider $Provider `
            -Plan $plan `
            -Catalog $catalog `
            -Handles $handles `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -State $State
        if ([string]$Provider.fault -ceq "ROOT_DRIFT_AFTER_CONTACT") {
            $null = New-DirectDirectory `
                -LiteralPath $supplyRoot `
                -GovernedTokenMutation $false `
                -Inventory $State.observed_objects `
                -State $State
        }
        $repeated = Get-RootPreflight -CaseRoot $CaseRoot -Fault "NONE"
        $State.repeated_root_preflight_complete = [bool]$repeated.complete
        $State.repeated_root_preflight_equal = (
            [bool]$repeated.clean -and
            [string]$repeated.fingerprint -ceq [string]$State.initial_root_fingerprint
        )
        Write-PreflightEvidence `
            -CaseRoot $CaseRoot `
            -CaseId $CaseId `
            -Stage "REPEATED" `
            -Preflight $repeated `
            -State $State
        if (-not $State.repeated_root_preflight_complete -or -not $State.repeated_root_preflight_equal) {
            Throw-ControllerFault -Code "REPEATED_ROOT_PREFLIGHT_DRIFT"
        }
        if ([string]$Provider.fault -ceq "POSTCONTACT_REFUSAL") {
            Throw-ControllerFault -Code "INJECTED_POSTCONTACT_REFUSAL"
        }
        $State.mutation_intent_started = $true
        Write-IntentRecord -CaseRoot $CaseRoot -Name "package-mutation-intent" -CaseId $CaseId -State $State
        $State.mutation_intent_durable = $true
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_AFTER_MUTATION_INTENT"

        $null = New-DirectDirectory `
            -LiteralPath $supplyRoot `
            -GovernedTokenMutation $true `
            -Inventory $State.created_objects `
            -State $State
        $State.governed_object_created = $true
        Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "INTERRUPT_AFTER_FIRST_NAMESPACE_MUTATION"
        $null = New-DirectDirectory `
            -LiteralPath $supplyInput `
            -GovernedTokenMutation $true `
            -Inventory $State.created_objects `
            -State $State
        $null = New-DirectDirectory `
            -LiteralPath $provisioningRoot `
            -GovernedTokenMutation $true `
            -Inventory $State.created_objects `
            -State $State
        $null = New-DirectDirectory `
            -LiteralPath $provisioningInput `
            -GovernedTokenMutation $true `
            -Inventory $State.created_objects `
            -State $State

        $aggregateWritten = [int64]0
        $orderedRoles = @("POWERSHELL7", "PORTABLE_GIT", "CPYTHON")
        for ($roleOrdinal = 0; $roleOrdinal -lt $orderedRoles.Count; $roleOrdinal += 1) {
            $roleName = [string]$orderedRoles[$roleOrdinal]
            $handle = $null
            foreach ($candidateHandle in $handles) {
                if ([string]$candidateHandle.declared_role -ceq $roleName) {
                    $handle = $candidateHandle
                }
            }
            if ($null -eq $handle) {
                Throw-ControllerFault -Code "TRANSFER_HANDLE_MISSING"
            }
            $catalogIndex = Get-RoleIndex -Catalog $catalog -Role $roleName
            $prefix = "role" + $catalogIndex + "."
            $destinationDirectory = $(if ($roleName -ceq "CPYTHON") { $provisioningInput } else { $supplyInput })
            $destinationPath = [System.IO.Path]::Combine($destinationDirectory, [string]$catalog[$prefix + "filename"])
            $expectedLength = ConvertFrom-ExactPositiveInt64 -Value ([string]$catalog[$prefix + "expected_length"]) -Field "TRANSFER_LENGTH"
            $roleCeiling = ConvertFrom-ExactPositiveInt64 -Value ([string]$catalog[$prefix + "role_ceiling"]) -Field "TRANSFER_CEILING"
            Invoke-OnePassPayloadTransfer `
                -Handle $handle `
                -DestinationPath $destinationPath `
                -ExpectedLength $expectedLength `
                -ExpectedSha256 ([string]$catalog[$prefix + "expected_sha256"]) `
                -RoleCeiling $roleCeiling `
                -AggregateWritten ([ref]$aggregateWritten) `
                -Fault ([string]$Provider.fault) `
                -State $State
            $State.roles_completed = [int]$State.roles_completed + 1
            if ($roleOrdinal -eq 0) {
                Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "BETWEEN_POWERSHELL7_AND_PORTABLE_GIT"
            }
            elseif ($roleOrdinal -eq 1) {
                Invoke-FaultPoint -ConfiguredFault ([string]$Provider.fault) -Point "BETWEEN_PORTABLE_GIT_AND_CPYTHON"
            }
        }
        $State.complete = $true
    }
    catch {
        $primaryException = $_.Exception
    }
    finally {
        try {
            Close-SyntheticHandles -Handles $handles
        }
        catch {
            if ($null -eq $primaryException) {
                $primaryException = $_.Exception
            }
        }
    }
    if ($null -ne $primaryException) {
        throw $primaryException
    }
}

function Assert-MutationInventoryEntrySchema {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Entry
    )

    $expectedKeys = @(
        "path",
        "expected_type",
        "governed_token_mutation",
        "mutation_attempted",
        "creation_observed",
        "creation_proved_absent",
        "retained_after_uncertain_attempt",
        "direct_identity_verified",
        "final_identity_verified",
        "content_complete",
        "mutation_settled"
    )
    $entryKeys = @($Entry.Keys)
    if (
        $Entry.Count -ne $expectedKeys.Count -or
        $entryKeys.Count -ne $expectedKeys.Count
    ) {
        Throw-ControllerFault -Code "INVENTORY_ENTRY_SCHEMA_FIELD_COUNT_UNPROVABLE"
    }
    for ($index = 0; $index -lt $expectedKeys.Count; $index += 1) {
        $keyObject = $entryKeys[$index]
        if (
            $keyObject -isnot [string] -or
            [string]$keyObject -cne $expectedKeys[$index]
        ) {
            Throw-ControllerFault -Code "INVENTORY_ENTRY_SCHEMA_KEY_UNPROVABLE"
        }
    }
    if ($Entry.path -isnot [string]) {
        Throw-ControllerFault -Code "INVENTORY_PATH_TYPE_UNPROVABLE"
    }
    $literalPath = [string]$Entry.path
    if (
        $literalPath.Length -eq 0 -or
        $literalPath.IndexOf("`r", [System.StringComparison]::Ordinal) -ge 0 -or
        $literalPath.IndexOf("`n", [System.StringComparison]::Ordinal) -ge 0 -or
        $literalPath.IndexOf([char]0) -ge 0
    ) {
        Throw-ControllerFault -Code "INVENTORY_PATH_VALUE_UNPROVABLE"
    }
    $normalizedPath = $null
    try {
        $normalizedPath = [System.IO.Path]::GetFullPath($literalPath)
    }
    catch {
        Throw-ControllerFault -Code "INVENTORY_PATH_CANONICALIZATION_UNPROVABLE"
    }
    if (-not [string]::Equals(
        $literalPath,
        $normalizedPath,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        Throw-ControllerFault -Code "INVENTORY_PATH_NOT_CANONICAL"
    }
    $syntheticRootPrefix = [System.IO.Path]::Combine(
        [System.IO.Path]::Combine($script:ExpectedProjectRoot, "build"),
        "phase3d-bootstrap-synthetic-rehearsal-"
    )
    if (
        $literalPath.Length -le $syntheticRootPrefix.Length -or
        -not $literalPath.StartsWith(
            $syntheticRootPrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )
    ) {
        Throw-ControllerFault -Code "INVENTORY_PATH_OUTSIDE_SYNTHETIC_ROOT"
    }
    if (
        $Entry.expected_type -isnot [string] -or
        [string]$Entry.expected_type -cnotin @("DIRECTORY", "FILE")
    ) {
        Throw-ControllerFault -Code "INVENTORY_OBJECT_TYPE_UNPROVABLE"
    }
    foreach ($booleanKey in @(
        "governed_token_mutation",
        "mutation_attempted",
        "creation_observed",
        "creation_proved_absent",
        "retained_after_uncertain_attempt",
        "direct_identity_verified",
        "final_identity_verified",
        "content_complete",
        "mutation_settled"
    )) {
        if ($Entry[$booleanKey] -isnot [bool]) {
            Throw-ControllerFault -Code (
                "INVENTORY_BOOLEAN_FIELD_UNPROVABLE_" + $booleanKey.ToUpperInvariant()
            )
        }
    }
    if (-not $Entry.mutation_attempted) {
        Throw-ControllerFault -Code "INVENTORY_MUTATION_ATTEMPT_NOT_RECORDED"
    }
    if ($Entry.creation_observed -and $Entry.creation_proved_absent) {
        Throw-ControllerFault -Code "INVENTORY_CREATION_STATE_CONTRADICTORY"
    }
    if ($Entry.final_identity_verified -and -not $Entry.direct_identity_verified) {
        Throw-ControllerFault -Code "INVENTORY_IDENTITY_STATE_CONTRADICTORY"
    }
    if (
        $Entry.expected_type -ceq "DIRECTORY" -and
        -not $Entry.content_complete
    ) {
        Throw-ControllerFault -Code "INVENTORY_DIRECTORY_CONTENT_STATE_UNPROVABLE"
    }
    if (
        $Entry.expected_type -ceq "FILE" -and
        $Entry.content_complete -and
        -not $Entry.creation_observed
    ) {
        Throw-ControllerFault -Code "INVENTORY_FILE_COMPLETION_CREATION_UNPROVABLE"
    }
    if (
        $Entry.expected_type -ceq "FILE" -and
        $Entry.content_complete -and
        -not $Entry.final_identity_verified
    ) {
        Throw-ControllerFault -Code "INVENTORY_FILE_COMPLETION_IDENTITY_UNPROVABLE"
    }
    if (
        $Entry.creation_proved_absent -and
        (
            -not $Entry.mutation_settled -or
            $Entry.retained_after_uncertain_attempt -or
            $Entry.direct_identity_verified -or
            $Entry.final_identity_verified
        )
    ) {
        Throw-ControllerFault -Code "INVENTORY_PROVED_ABSENCE_STATE_CONTRADICTORY"
    }
    if (
        $Entry.retained_after_uncertain_attempt -and
        (
            $Entry.creation_proved_absent -or
            -not $Entry.direct_identity_verified -or
            -not $Entry.final_identity_verified
        )
    ) {
        Throw-ControllerFault -Code "INVENTORY_RETAINED_IDENTITY_STATE_UNPROVABLE"
    }
    if (
        $Entry.mutation_settled -and
        -not $Entry.creation_proved_absent -and
        (
            -not $Entry.direct_identity_verified -or
            -not $Entry.final_identity_verified -or
            (
                -not $Entry.content_complete -and
                -not $Entry.retained_after_uncertain_attempt
            )
        )
    ) {
        Throw-ControllerFault -Code "INVENTORY_SETTLED_STATE_UNPROVABLE"
    }
    if (
        $Entry.mutation_settled -and
        -not $Entry.creation_proved_absent -and
        -not $Entry.creation_observed -and
        -not $Entry.retained_after_uncertain_attempt
    ) {
        Throw-ControllerFault -Code "INVENTORY_UNOBSERVED_SETTLED_STATE_UNPROVABLE"
    }
}

function Resolve-MutationInventoryEntry {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Entry
    )

    Assert-MutationInventoryEntrySchema -Entry $Entry
    $literalPath = [string]$Entry.path
    $pathState = Get-PathState -LiteralPath $literalPath
    if ($pathState -ceq "ABSENT") {
        if ($Entry.creation_observed) {
            Throw-ControllerFault -Code "OBSERVED_CREATION_NOT_RETAINED"
        }
        if (
            $Entry.retained_after_uncertain_attempt -or
            $Entry.direct_identity_verified -or
            $Entry.final_identity_verified
        ) {
            Throw-ControllerFault -Code "IDENTIFIED_OBJECT_NOT_RETAINED"
        }
        $Entry.creation_proved_absent = $true
        $Entry.mutation_settled = $true
        Assert-MutationInventoryEntrySchema -Entry $Entry
        return $false
    }

    $expectedState = $(if ($Entry.expected_type -ceq "DIRECTORY") {
        "PRESENT_DIRECTORY"
    }
    else {
        "PRESENT_FILE"
    })
    if ($pathState -cne $expectedState) {
        Throw-ControllerFault -Code "INVENTORY_OBJECT_STATE_UNPROVABLE"
    }
    if ($Entry.creation_proved_absent) {
        Throw-ControllerFault -Code "PROVED_ABSENT_OBJECT_NOW_PRESENT"
    }
    $wasSettled = $Entry.mutation_settled
    $null = Assert-DirectIdentity `
        -LiteralPath $literalPath `
        -ExpectDirectory ($Entry.expected_type -ceq "DIRECTORY")
    $Entry.direct_identity_verified = $true
    $Entry.final_identity_verified = $true
    if (-not $wasSettled -or -not $Entry.content_complete) {
        $Entry.retained_after_uncertain_attempt = $true
    }
    $Entry.mutation_settled = $true
    Assert-MutationInventoryEntrySchema -Entry $Entry
    return $true
}

function Assert-RetainedState {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State,

        [Parameter(Mandatory = $true)]
        [bool]$RetainedRequired
    )

    $retainedPresent = 0
    $resolutionFailed = $false
    if ($State.complete -isnot [bool]) {
        $resolutionFailed = $true
    }
    foreach ($ledgerEntry in $State.all_mutations) {
        $typedMatches = 0
        foreach ($inventory in @(
            $State.scaffold_objects,
            $State.created_objects,
            $State.retained_records,
            $State.observed_objects
        )) {
            foreach ($typedEntry in $inventory) {
                if ([object]::ReferenceEquals($ledgerEntry, $typedEntry)) {
                    $typedMatches += 1
                }
            }
        }
        if ($typedMatches -ne 1) {
            $resolutionFailed = $true
        }
    }
    foreach ($inventory in @(
        $State.scaffold_objects,
        $State.created_objects,
        $State.retained_records,
        $State.observed_objects
    )) {
        foreach ($typedEntry in $inventory) {
            $globalMatches = 0
            foreach ($ledgerEntry in $State.all_mutations) {
                if ([object]::ReferenceEquals($typedEntry, $ledgerEntry)) {
                    $globalMatches += 1
                }
            }
            if ($globalMatches -ne 1) {
                $resolutionFailed = $true
            }
        }
    }
    if (
        $State.all_mutations.Count -ne (
            $State.scaffold_objects.Count +
            $State.created_objects.Count +
            $State.retained_records.Count +
            $State.observed_objects.Count
        )
    ) {
        $resolutionFailed = $true
    }
    $entriesToResolve = [System.Collections.Generic.List[object]]::new()
    foreach ($sourceInventory in @(
        $State.all_mutations,
        $State.scaffold_objects,
        $State.created_objects,
        $State.retained_records,
        $State.observed_objects
    )) {
        foreach ($candidateEntry in $sourceInventory) {
            $alreadyRegistered = $false
            foreach ($registeredEntry in $entriesToResolve) {
                if ([object]::ReferenceEquals($candidateEntry, $registeredEntry)) {
                    $alreadyRegistered = $true
                    break
                }
            }
            if (-not $alreadyRegistered) {
                $entriesToResolve.Add($candidateEntry)
            }
        }
    }
    foreach ($entry in $State.scaffold_objects) {
        try {
            if (
                $entry -isnot [System.Collections.Specialized.OrderedDictionary] -or
                $entry.expected_type -isnot [string] -or
                [string]$entry.expected_type -cne "DIRECTORY" -or
                $entry.governed_token_mutation -isnot [bool] -or
                $entry.governed_token_mutation
            ) {
                Throw-ControllerFault -Code "SCAFFOLD_OBJECT_CLASS_UNPROVABLE"
            }
        }
        catch {
            $resolutionFailed = $true
        }
    }
    foreach ($entry in $State.created_objects) {
        try {
            if (
                $entry -isnot [System.Collections.Specialized.OrderedDictionary] -or
                $entry.expected_type -isnot [string] -or
                [string]$entry.expected_type -cnotin @("DIRECTORY", "FILE") -or
                $entry.governed_token_mutation -isnot [bool] -or
                -not $entry.governed_token_mutation
            ) {
                Throw-ControllerFault -Code "CREATED_OBJECT_CLASS_UNPROVABLE"
            }
        }
        catch {
            $resolutionFailed = $true
        }
    }
    foreach ($entry in $State.retained_records) {
        try {
            if (
                $entry -isnot [System.Collections.Specialized.OrderedDictionary] -or
                $entry.expected_type -isnot [string] -or
                [string]$entry.expected_type -cne "FILE" -or
                $entry.governed_token_mutation -isnot [bool] -or
                $entry.governed_token_mutation
            ) {
                Throw-ControllerFault -Code "EVIDENCE_RECORD_CLASS_UNPROVABLE"
            }
        }
        catch {
            $resolutionFailed = $true
        }
    }
    foreach ($entry in $State.observed_objects) {
        try {
            if (
                $entry -isnot [System.Collections.Specialized.OrderedDictionary] -or
                $entry.expected_type -isnot [string] -or
                [string]$entry.expected_type -cne "DIRECTORY" -or
                $entry.governed_token_mutation -isnot [bool] -or
                $entry.governed_token_mutation
            ) {
                Throw-ControllerFault -Code "OBSERVED_OBJECT_CLASS_UNPROVABLE"
            }
        }
        catch {
            $resolutionFailed = $true
        }
    }
    $unionMutationUncertain = $false
    $unionGovernedMutationUncertain = $false
    foreach ($entry in $entriesToResolve) {
        $globalMatches = 0
        foreach ($ledgerEntry in $State.all_mutations) {
            if ([object]::ReferenceEquals($entry, $ledgerEntry)) {
                $globalMatches += 1
            }
        }
        $scaffoldMatches = 0
        foreach ($typedEntry in $State.scaffold_objects) {
            if ([object]::ReferenceEquals($entry, $typedEntry)) {
                $scaffoldMatches += 1
            }
        }
        $createdMatches = 0
        foreach ($typedEntry in $State.created_objects) {
            if ([object]::ReferenceEquals($entry, $typedEntry)) {
                $createdMatches += 1
            }
        }
        $retainedMatches = 0
        foreach ($typedEntry in $State.retained_records) {
            if ([object]::ReferenceEquals($entry, $typedEntry)) {
                $retainedMatches += 1
            }
        }
        $observedMatches = 0
        foreach ($typedEntry in $State.observed_objects) {
            if ([object]::ReferenceEquals($entry, $typedEntry)) {
                $observedMatches += 1
            }
        }
        $typedMatches = $scaffoldMatches + $createdMatches + $retainedMatches + $observedMatches
        $membershipValid = ($globalMatches -eq 1 -and $typedMatches -eq 1)
        $schemaValid = $true
        try {
            Assert-MutationInventoryEntrySchema -Entry $entry
        }
        catch {
            $schemaValid = $false
            $resolutionFailed = $true
        }
        $classValid = $false
        $retainedCountingClass = $false
        if ($schemaValid) {
            if (
                $scaffoldMatches -eq 1 -and
                $entry.expected_type -ceq "DIRECTORY" -and
                -not $entry.governed_token_mutation
            ) {
                $classValid = $true
            }
            elseif (
                $createdMatches -eq 1 -and
                $entry.expected_type -cin @("DIRECTORY", "FILE") -and
                $entry.governed_token_mutation
            ) {
                $classValid = $true
                $retainedCountingClass = $true
            }
            elseif (
                $retainedMatches -eq 1 -and
                $entry.expected_type -ceq "FILE" -and
                -not $entry.governed_token_mutation
            ) {
                $classValid = $true
                $retainedCountingClass = $true
            }
            elseif (
                $observedMatches -eq 1 -and
                $entry.expected_type -ceq "DIRECTORY" -and
                -not $entry.governed_token_mutation
            ) {
                $classValid = $true
                $retainedCountingClass = $true
            }
        }
        if (-not $membershipValid -or -not $classValid) {
            $resolutionFailed = $true
        }
        $entryPresent = $false
        $entryResolved = $false
        try {
            $entryPresent = Resolve-MutationInventoryEntry -Entry $entry
            $entryResolved = $true
        }
        catch {
            $resolutionFailed = $true
        }
        if (
            $entryResolved -and
            $entryPresent -and
            $membershipValid -and
            $classValid -and
            $retainedCountingClass
        ) {
            $retainedPresent += 1
        }
        $entryUncertain = (
            -not $entryResolved -or
            -not $membershipValid -or
            -not $classValid
        )
        if (
            $schemaValid -and
            $entry.mutation_attempted -and
            -not $entry.mutation_settled
        ) {
            $entryUncertain = $true
        }
        if ($entryUncertain) {
            $unionMutationUncertain = $true
            if (
                -not $schemaValid -or
                -not $membershipValid -or
                -not $classValid -or
                ($schemaValid -and $entry.governed_token_mutation)
            ) {
                $unionGovernedMutationUncertain = $true
            }
        }
        if (
            $State.complete -is [bool] -and
            $State.complete -and
            $schemaValid -and
            $entry.expected_type -ceq "FILE" -and
            -not $entry.content_complete
        ) {
            $resolutionFailed = $true
        }
    }
    $State.mutation_uncertain = $unionMutationUncertain
    $State.governed_mutation_uncertain = $unionGovernedMutationUncertain
    if ($unionMutationUncertain) {
        $resolutionFailed = $true
    }
    if ($resolutionFailed) {
        Throw-ControllerFault -Code "RETENTION_STATE_UNPROVABLE"
    }
    if ($RetainedRequired -and $retainedPresent -eq 0) {
        Throw-ControllerFault -Code "EXPECTED_RETAINED_STATE_MISSING"
    }
}

function Get-ObservedActionStage {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    if ([bool]$State.complete) {
        return "COMPLETE"
    }
    if (
        [bool]$State.mutation_intent_started -or
        [bool]$State.governed_object_created -or
        [bool]$State.governed_mutation_uncertain
    ) {
        return "POSTMUTATION"
    }
    if ([bool]$State.contact_intent_started -or [bool]$State.external_contact_possible) {
        return "POSTCONTACT"
    }
    return "PRECONTACT"
}

function New-SyntheticCase {
    param(
        [Parameter(Mandatory = $true)][string]$Id,
        [Parameter(Mandatory = $true)][string]$Flow,
        [Parameter(Mandatory = $true)][string]$Fault,
        [Parameter(Mandatory = $true)][string]$ExpectedFaultCode,
        [Parameter(Mandatory = $true)][string]$ExpectedStage,
        [Parameter(Mandatory = $true)][int]$ExpectedRolesCompleted,
        [Parameter(Mandatory = $true)][string]$ExpectedOutcome,
        [Parameter(Mandatory = $true)][string]$ExpectedAuthority,
        [Parameter(Mandatory = $true)][string]$ExpectedToken,
        [Parameter(Mandatory = $true)][bool]$RetainedRequired
    )

    $case = [ordered]@{
        id = $Id
        flow = $Flow
        fault = $Fault
        expected_fault_code = $ExpectedFaultCode
        expected_stage = $ExpectedStage
        expected_roles_completed = $ExpectedRolesCompleted
        expected_outcome = $ExpectedOutcome
        expected_authority = $ExpectedAuthority
        expected_token = $ExpectedToken
        retained_required = $RetainedRequired
    }
    Add-ReducedAssuranceJsonFields -Record $case
    return $case
}

function Get-SyntheticCaseRegistry {
    return @(
        (New-SyntheticCase "metadata-precontact" "METADATA" "INTERRUPT_BEFORE_CONTACT_INTENT" "INJECTED_INTERRUPT_BEFORE_CONTACT_INTENT" "PRECONTACT" 0 "METADATA_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $false),
        (New-SyntheticCase "metadata-partial" "METADATA" "INTERRUPT_AFTER_CONTACT_INTENT" "INJECTED_INTERRUPT_AFTER_CONTACT_INTENT" "POSTCONTACT" 0 "PARTIAL_OR_UNCERTAIN_METADATA_CAPTURE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "UNTOUCHED_UNCONSUMED" $true),
        (New-SyntheticCase "metadata-complete" "METADATA" "NONE" "NONE" "COMPLETE" 0 "OFFICIAL_METADATA_CAPTURE_COMPLETE_CANDIDATE" "CONSUMED" "UNTOUCHED_UNCONSUMED" $true),
        (New-SyntheticCase "package-success" "PACKAGE" "NONE" "NONE" "COMPLETE" 3 "OFFICIAL_TRANSFER_COMPLETE_UNVERIFIED" "CONSUMED" "CONSUMED_PERMANENTLY" $true),
        (New-SyntheticCase "target-collision" "PACKAGE" "TARGET_COLLISION" "INITIAL_ROOT_PREFLIGHT_REFUSED" "PRECONTACT" 0 "PACKAGE_PRECONTACT_TOKEN_UNUSABLE_RETAINED" "NOT_CONSUMED" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "missing-binding" "PACKAGE" "MISSING_SOURCE_BINDING" "SOURCE_BINDING_COUNT_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "duplicate-binding" "PACKAGE" "DUPLICATE_SOURCE_BINDING" "SOURCE_BINDING_ROLE_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "cross-role-binding" "PACKAGE" "CROSS_ROLE_SOURCE_BINDING" "SOURCE_BINDING_ROLE_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "initial-host" "PACKAGE" "UNAPPROVED_INITIAL_HOST" "INITIAL_HOST_REFUSED" "PRECONTACT" 0 "PACKAGE_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $false),
        (New-SyntheticCase "redirect-host" "PACKAGE" "UNAPPROVED_REDIRECT_HOST" "REDIRECT_HOST_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "redirect-path" "PACKAGE" "UNAPPROVED_REDIRECT_PATH" "REDIRECT_URI_POLICY_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "query-drift" "PACKAGE" "QUERY_DRIFT" "REDIRECT_URI_POLICY_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "redirect-loop" "PACKAGE" "REDIRECT_LOOP" "REDIRECT_LOOP_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "redirect-limit" "PACKAGE" "REDIRECT_LIMIT" "REDIRECT_LIMIT_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "https-downgrade" "PACKAGE" "HTTPS_DOWNGRADE" "REDIRECT_URI_POLICY_REFUSED" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "zero-length" "PACKAGE" "ZERO_LENGTH" "EXACT_INTEGER_REFUSED_EXPECTED_LENGTH" "PRECONTACT" 0 "PACKAGE_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $false),
        (New-SyntheticCase "exact-limit" "ARITHMETIC" "EXACT_LIMIT" "NONE" "ARITHMETIC" 0 "ARITHMETIC_EXACT_LIMIT_ACCEPTED" "NOT_APPLICABLE" "NOT_APPLICABLE" $false),
        (New-SyntheticCase "one-byte-over" "PACKAGE" "ONE_BYTE_OVER_LIMIT" "SOURCE_CATALOG_LENGTH_OVER_LIMIT" "PRECONTACT" 0 "PACKAGE_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $true),
        (New-SyntheticCase "aggregate-overflow" "ARITHMETIC" "AGGREGATE_OVERFLOW" "NONE" "ARITHMETIC" 0 "ARITHMETIC_AGGREGATE_OVERFLOW_REFUSED" "NOT_APPLICABLE" "NOT_APPLICABLE" $false),
        (New-SyntheticCase "short-stream" "PACKAGE" "SHORT_STREAM" "SHORT_STREAM_DETECTED" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "extra-byte" "PACKAGE" "EXTRA_BYTE" "EXTRA_BYTE_DETECTED" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "wrong-declared-length" "PACKAGE" "WRONG_DECLARED_LENGTH" "REMOTE_DECLARED_LENGTH_MISMATCH" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "wrong-sha256" "PACKAGE" "WRONG_SHA256" "STREAMED_SHA256_MISMATCH" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "read-failure" "PACKAGE" "READ_FAILURE" "SOURCE_READ_FAILURE" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "short-write" "PACKAGE" "SHORT_WRITE" "SHORT_WRITE_DETECTED" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "flush-failure" "PACKAGE" "FLUSH_FAILURE" "INJECTED_FLUSH_FAILURE" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "evidence-limit" "PACKAGE" "EVIDENCE_LIMIT" "RECORD_LIMIT" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-before-contact" "PACKAGE" "INTERRUPT_BEFORE_CONTACT_INTENT" "INJECTED_INTERRUPT_BEFORE_CONTACT_INTENT" "PRECONTACT" 0 "PACKAGE_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $false),
        (New-SyntheticCase "interrupt-after-contact" "PACKAGE" "INTERRUPT_AFTER_CONTACT_INTENT" "INJECTED_INTERRUPT_AFTER_CONTACT_INTENT" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-after-mutation-intent" "PACKAGE" "INTERRUPT_AFTER_MUTATION_INTENT" "INJECTED_INTERRUPT_AFTER_MUTATION_INTENT" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-after-first-mutation" "PACKAGE" "INTERRUPT_AFTER_FIRST_NAMESPACE_MUTATION" "INJECTED_INTERRUPT_AFTER_FIRST_NAMESPACE_MUTATION" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-mid-powershell" "PACKAGE" "MID_POWERSHELL7" "INJECTED_MID_POWERSHELL7" "POSTMUTATION" 0 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-mid-git" "PACKAGE" "MID_PORTABLE_GIT" "INJECTED_MID_PORTABLE_GIT" "POSTMUTATION" 1 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-mid-cpython" "PACKAGE" "MID_CPYTHON" "INJECTED_MID_CPYTHON" "POSTMUTATION" 2 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-between-powershell-git" "PACKAGE" "BETWEEN_POWERSHELL7_AND_PORTABLE_GIT" "INJECTED_BETWEEN_POWERSHELL7_AND_PORTABLE_GIT" "POSTMUTATION" 1 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "interrupt-between-git-cpython" "PACKAGE" "BETWEEN_PORTABLE_GIT_AND_CPYTHON" "INJECTED_BETWEEN_PORTABLE_GIT_AND_CPYTHON" "POSTMUTATION" 2 "PARTIAL_OFFICIAL_TRANSFER_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "root-drift-after-contact" "PACKAGE" "ROOT_DRIFT_AFTER_CONTACT" "REPEATED_ROOT_PREFLIGHT_DRIFT" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_TOKEN_UNUSABLE_RETAINED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true),
        (New-SyntheticCase "postcontact-refusal" "PACKAGE" "POSTCONTACT_REFUSAL" "INJECTED_POSTCONTACT_REFUSAL" "POSTCONTACT" 0 "PACKAGE_POSTCONTACT_REFUSED" "AUTHORITY_CONSUMED_OR_UNPROVABLE__NO_RETRY" "UNTOUCHED_UNCONSUMED" $true),
        (New-SyntheticCase "precontact-refusal" "PACKAGE" "PRECONTACT_REFUSAL" "INJECTED_PRECONTACT_REFUSAL" "PRECONTACT" 0 "PACKAGE_PRECONTACT_REFUSED" "NOT_CONSUMED" "UNTOUCHED_UNCONSUMED" $false),
        (New-SyntheticCase "preflight-uncertain" "PACKAGE" "PREFLIGHT_UNCERTAIN" "INITIAL_ROOT_PREFLIGHT_REFUSED" "PRECONTACT" 0 "PACKAGE_PRECONTACT_TOKEN_UNUSABLE_RETAINED" "NOT_CONSUMED" "TOKEN_CONSUMED_OR_UNPROVABLE__NO_REUSE" $true)
    )
}

function Get-RegistryBytes {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Registry
    )

    $builder = [System.Text.StringBuilder]::new()
    $assuranceHeader = [ordered]@{}
    Add-ReducedAssuranceLineFields -Record $assuranceHeader
    $assuranceBytes = ConvertTo-CanonicalLinesBytes -Record $assuranceHeader
    $null = $builder.Append(
        [System.Text.UTF8Encoding]::new($false, $true).GetString($assuranceBytes)
    )
    foreach ($case in $Registry) {
        Assert-ReducedAssuranceJsonFields -Record $case
        $values = @(
            [string]$case.id,
            [string]$case.flow,
            [string]$case.fault,
            [string]$case.expected_fault_code,
            [string]$case.expected_stage,
            ([int]$case.expected_roles_completed).ToString([System.Globalization.CultureInfo]::InvariantCulture),
            [string]$case.expected_outcome,
            [string]$case.expected_authority,
            [string]$case.expected_token,
            $(if ([bool]$case.retained_required) { "true" } else { "false" })
        )
        $null = $builder.Append([string]::Join('|', $values))
        $null = $builder.Append("`n")
    }
    return [System.Text.UTF8Encoding]::new($false, $true).GetBytes($builder.ToString())
}

function Invoke-ArithmeticCase {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Fault
    )

    if ($Fault -ceq "EXACT_LIMIT") {
        Assert-PreDebit -CurrentLength 90 -Increment 10 -ExpectedLength 100 -RoleCeiling 100 -AggregateCurrent 90 -AggregateCeiling 100
        return "ARITHMETIC_EXACT_LIMIT_ACCEPTED"
    }
    if ($Fault -ceq "AGGREGATE_OVERFLOW") {
        try {
            Assert-PreDebit `
                -CurrentLength 0 `
                -Increment 2 `
                -ExpectedLength 2 `
                -RoleCeiling 2 `
                -AggregateCurrent ([int64]::MaxValue - 1) `
                -AggregateCeiling ([int64]::MaxValue)
        }
        catch {
            if ((Get-ControllerFaultCode -ErrorRecord $_) -cne "PREDEBIT_AGGREGATE_CEILING_REFUSED") {
                throw
            }
            return "ARITHMETIC_AGGREGATE_OVERFLOW_REFUSED"
        }
        Throw-ControllerFault -Code "AGGREGATE_OVERFLOW_NOT_REFUSED"
    }
    Throw-ControllerFault -Code "UNKNOWN_ARITHMETIC_CASE"
}

function Invoke-SyntheticCase {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Case,

        [Parameter(Mandatory = $true)]
        [string]$MatrixRoot,

        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$State
    )

    try {
    $caseRoot = [System.IO.Path]::Combine($MatrixRoot, [string]$Case.id)
    $null = New-DirectDirectory `
        -LiteralPath $caseRoot `
        -GovernedTokenMutation $false `
        -Inventory $State.scaffold_objects `
        -State $State
    $provider = New-SyntheticProvider -Fault ([string]$Case.fault)
    $faultCode = "NONE"
    $primaryException = $null
    $outcome = "UNSET"
    $observedStage = "UNSET"

    if ([string]$Case.flow -ceq "ARITHMETIC") {
        $outcome = Invoke-ArithmeticCase -Fault ([string]$Case.fault)
        $observedStage = "ARITHMETIC"
    }
    else {
        if ([string]$Case.fault -ceq "TARGET_COLLISION") {
            $collisionPath = [System.IO.Path]::Combine($caseRoot, "runtime-supply-synthetic")
            $null = New-DirectDirectory `
                -LiteralPath $collisionPath `
                -GovernedTokenMutation $false `
                -Inventory $State.observed_objects `
                -State $State
        }
        try {
            if ([string]$Case.flow -ceq "METADATA") {
                Invoke-SharedMetadataFlow -Provider $provider -CaseRoot $caseRoot -CaseId ([string]$Case.id) -State $State
            }
            elseif ([string]$Case.flow -ceq "PACKAGE") {
                Invoke-SharedPackageFlow -Provider $provider -CaseRoot $caseRoot -CaseId ([string]$Case.id) -State $State
            }
            else {
                Throw-ControllerFault -Code "UNKNOWN_CASE_FLOW"
            }
        }
        catch {
            $primaryException = $_.Exception
            $faultCode = Get-ControllerFaultCode -ErrorRecord $_
            $State.observed_flow_fault_code = $faultCode
        }
        if ([string]$Case.flow -ceq "METADATA") {
            $outcome = Resolve-MetadataTerminal -State $State
        }
        else {
            $outcome = Resolve-PackageTerminal -State $State
        }
        $observedStage = Get-ObservedActionStage -State $State
    }
    try {
        Assert-RetainedState -State $State -RetainedRequired ([bool]$Case.retained_required)
    }
    catch {
        $retentionFaultCode = Get-ControllerFaultCode -ErrorRecord $_
        if ($null -ne $primaryException) {
            $State.primary_fault_code = $faultCode
            $State.secondary_safety_fault_code = $retentionFaultCode
            throw [System.InvalidOperationException]::new(
                (
                    "MRIE_BOOTSTRAP_FAULT:CASE_RETENTION_PROOF_FAILED_AFTER_PRIMARY_" +
                    $faultCode +
                    "__SECONDARY_" +
                    $retentionFaultCode
                ),
                $primaryException
            )
        }
        $State.primary_fault_code = $retentionFaultCode
        throw
    }

    $disposition = Get-OutcomeDisposition -Outcome $outcome
    if (
        $faultCode -cne [string]$Case.expected_fault_code -or
        $observedStage -cne [string]$Case.expected_stage -or
        [int]$State.roles_completed -ne [int]$Case.expected_roles_completed -or
        $outcome -cne [string]$Case.expected_outcome -or
        [string]$disposition[0] -cne [string]$Case.expected_authority -or
        [string]$disposition[1] -cne [string]$Case.expected_token
    ) {
        Throw-ControllerFault -Code ("CASE_EXPECTATION_MISMATCH_" + [string]$Case.id)
    }

    $result = [ordered]@{
        schema_version = $script:ControllerSchema
        case_id = [string]$Case.id
        flow = [string]$Case.flow
        fault = [string]$Case.fault
        expected_fault_code = [string]$Case.expected_fault_code
        observed_fault_code = $faultCode
        expected_stage = [string]$Case.expected_stage
        observed_stage = $observedStage
        expected_roles_completed = [int]$Case.expected_roles_completed
        observed_roles_completed = [int]$State.roles_completed
        expected_outcome = [string]$Case.expected_outcome
        observed_outcome = $outcome
        authority_disposition = [string]$disposition[0]
        token_disposition = [string]$disposition[1]
        scaffold_object_count = [int]$State.scaffold_objects.Count
        created_object_count = [int]$State.created_objects.Count
        retained_record_count = [int]$State.retained_records.Count
        observed_object_count = [int]$State.observed_objects.Count
        status = "CASE_EXPECTATION_MATCHED_NONTERMINAL"
        terminal = $false
        success = $false
    }
    Add-ReducedAssuranceJsonFields -Record $result
    $resultBytes = ConvertTo-ReducedAssuranceJsonBytes -Record $result -MaximumBytes $script:MaximumRecordBytes
    Write-CreateOnceRecord `
        -LiteralPath ([System.IO.Path]::Combine($caseRoot, "case-terminal.json")) `
        -Bytes $resultBytes `
        -MaximumBytes $script:MaximumRecordBytes `
        -Inventory $State.retained_records `
        -State $State
    return $result
    }
    catch {
        $unhandledException = $_.Exception
        $unhandledFaultCode = Get-ControllerFaultCode -ErrorRecord $_
        if ([string]$State.primary_fault_code -ceq "NONE") {
            $State.primary_fault_code = $unhandledFaultCode
        }
        try {
            Assert-RetainedState -State $State -RetainedRequired ([bool]$Case.retained_required)
        }
        catch {
            if ([string]$State.secondary_safety_fault_code -ceq "NONE") {
                $State.secondary_safety_fault_code = Get-ControllerFaultCode -ErrorRecord $_
            }
        }
        if ([string]$State.secondary_safety_fault_code -cne "NONE") {
            throw [System.InvalidOperationException]::new(
                (
                    "MRIE_BOOTSTRAP_FAULT:CASE_PRIMARY_" +
                    [string]$State.primary_fault_code +
                    "__SECONDARY_" +
                    [string]$State.secondary_safety_fault_code
                ),
                $unhandledException
            )
        }
        throw $unhandledException
    }
}

function Invoke-EmbeddedSyntheticMatrix {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ActionId,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot
    )

    if ([IntPtr]::Size -ne 8) {
        Throw-ControllerFault -Code "WINDOWS_X64_ABI_REQUIRED"
    }
    $null = Assert-DirectIdentity -LiteralPath $ProjectRoot -ExpectDirectory $true
    $buildRoot = [System.IO.Path]::Combine($ProjectRoot, "build")
    $null = Assert-DirectIdentity -LiteralPath $buildRoot -ExpectDirectory $true
    $matrixRoot = [System.IO.Path]::Combine(
        $buildRoot,
        "phase3d-bootstrap-synthetic-rehearsal-" + $ActionId
    )
    $matrixState = New-ActionState
    $caseStates = [System.Collections.Generic.List[object]]::new()
    try {
        $null = New-DirectDirectory `
            -LiteralPath $matrixRoot `
            -GovernedTokenMutation $false `
            -Inventory $matrixState.scaffold_objects `
            -State $matrixState
        $registry = @(Get-SyntheticCaseRegistry)
        $registryBytes = Get-RegistryBytes -Registry $registry
        $registryHash = Get-Sha256Hex -Bytes $registryBytes
        if (
            $script:RegistryExpectedCaseCount -ne 40 -or
            $registry.Count -ne $script:RegistryExpectedCaseCount -or
            $script:RegistryExpectedByteCount -lt 0 -or
            $registryBytes.Length -ne $script:RegistryExpectedByteCount -or
            $registryHash -cne $script:RegistryExpectedSha256
        ) {
            Throw-ControllerFault -Code "SYNTHETIC_REGISTRY_IDENTITY_MISMATCH"
        }
        Write-CreateOnceRecord `
            -LiteralPath ([System.IO.Path]::Combine($matrixRoot, "case-registry.txt")) `
            -Bytes $registryBytes `
            -MaximumBytes $script:MaximumMatrixBytes `
            -Inventory $matrixState.retained_records `
            -State $matrixState

        $results = [System.Collections.Generic.List[object]]::new()
        foreach ($case in $registry) {
            $caseState = New-ActionState
            $caseStates.Add($caseState)
            $results.Add((Invoke-SyntheticCase -Case $case -MatrixRoot $matrixRoot -State $caseState))
        }
        if (
            $results.Count -ne $registry.Count -or
            $results.Count -ne $script:RegistryExpectedCaseCount
        ) {
            Throw-ControllerFault -Code "SYNTHETIC_CASE_COUNT_MISMATCH"
        }
        foreach ($caseState in $caseStates) {
            try {
                Assert-RetainedState -State $caseState -RetainedRequired $false
            }
            catch {
                if ([string]$caseState.primary_fault_code -ceq "NONE") {
                    $caseState.primary_fault_code = Get-ControllerFaultCode -ErrorRecord $_
                }
                throw
            }
        }
        try {
            Assert-RetainedState -State $matrixState -RetainedRequired $false
        }
        catch {
            if ([string]$matrixState.primary_fault_code -ceq "NONE") {
                $matrixState.primary_fault_code = Get-ControllerFaultCode -ErrorRecord $_
            }
            throw
        }
        $completionRecord = [ordered]@{
            schema_version = $script:ControllerSchema
            mode = "SYNTHETIC_BOOTSTRAP_REHEARSAL"
            action_id = $ActionId
            provider = $script:SyntheticProviderKind
            status = "SYNTHETIC_MATRIX_COMPLETE_NONTERMINAL"
            terminal_stage = "CONTROLLER_PROVISIONAL_MATRIX_COMPLETION"
            terminal = $false
            success = $false
            case_count = [int]$results.Count
            registry_case_count = [int]$registry.Count
            registry_byte_count = [int]$registryBytes.Length
            registry_sha256 = $registryHash
            official_action_admitted = $false
            network_contact = "NO_NETWORK_CAPABLE_PROVIDER_CALLED"
            official_modes_hard_refused = $true
            rule83_target_contact = "PROHIBITED_BY_SYNTHETIC_DESTINATION_BINDING"
            supervisor_terminal_required = $true
            rule2_satisfied = $false
            source_authentication = "NOT_ESTABLISHED"
            tier1_authority = "NONE"
        }
        Add-ReducedAssuranceJsonFields -Record $completionRecord
        Write-SyntheticStdoutRecord -Record $completionRecord
        return $true
    }
    catch {
        $primaryErrorRecord = $_
        $primaryException = $_.Exception
        $primaryReasonCode = Get-ControllerFaultCode -ErrorRecord $primaryErrorRecord
        $caseObservedFlowFault = "NONE"
        $casePrimaryFaultBeforeSafetyFailure = "NONE"
        $caseSecondarySafetyFault = "NONE"
        foreach ($caseState in $caseStates) {
            if ([string]$caseState.primary_fault_code -cne "NONE") {
                $caseObservedFlowFault = [string]$caseState.observed_flow_fault_code
                $casePrimaryFaultBeforeSafetyFailure = [string]$caseState.primary_fault_code
                $caseSecondarySafetyFault = [string]$caseState.secondary_safety_fault_code
                break
            }
        }
        $failureRecord = [ordered]@{
            schema_version = $script:ControllerSchema
            mode = "SYNTHETIC_BOOTSTRAP_REHEARSAL"
            action_id = $ActionId
            provider = $script:SyntheticProviderKind
            status = "FAIL_CLOSED"
            assurance = "NON_SECURITY_REHEARSAL_ONLY"
            reason_code = $primaryReasonCode
            case_observed_flow_fault = $caseObservedFlowFault
            case_primary_fault_before_safety_failure = $casePrimaryFaultBeforeSafetyFailure
            case_secondary_safety_fault = $caseSecondarySafetyFault
            matrix_primary_fault_before_safety_failure = [string]$matrixState.primary_fault_code
            matrix_secondary_safety_fault = [string]$matrixState.secondary_safety_fault_code
            network_contact = "NO_NETWORK_CAPABLE_PROVIDER_CALLED"
            official_modes_hard_refused = $true
            rule83_target_contact = "PROHIBITED_BY_SYNTHETIC_DESTINATION_BINDING"
            rule2_satisfied = $false
            source_authentication = "NOT_ESTABLISHED"
            tier1_authority = "NONE"
        }
        Add-ReducedAssuranceJsonFields -Record $failureRecord
        $retentionValidated = $true
        foreach ($caseState in $caseStates) {
            try {
                Assert-RetainedState -State $caseState -RetainedRequired $false
            }
            catch {
                $retentionValidated = $false
                if ([string]$caseState.primary_fault_code -ceq "NONE") {
                    $caseState.primary_fault_code = $primaryReasonCode
                }
                if ([string]$caseState.secondary_safety_fault_code -ceq "NONE") {
                    $caseState.secondary_safety_fault_code = Get-ControllerFaultCode -ErrorRecord $_
                }
            }
        }
        try {
            Assert-RetainedState -State $matrixState -RetainedRequired $false
        }
        catch {
            $retentionValidated = $false
            if ([string]$matrixState.primary_fault_code -ceq "NONE") {
                $matrixState.primary_fault_code = $primaryReasonCode
            }
            if ([string]$matrixState.secondary_safety_fault_code -ceq "NONE") {
                $matrixState.secondary_safety_fault_code = Get-ControllerFaultCode -ErrorRecord $_
            }
        }
        $caseObservedFlowFault = "NONE"
        $casePrimaryFaultBeforeSafetyFailure = "NONE"
        $caseSecondarySafetyFault = "NONE"
        foreach ($caseState in $caseStates) {
            if ([string]$caseState.primary_fault_code -cne "NONE") {
                $caseObservedFlowFault = [string]$caseState.observed_flow_fault_code
                $casePrimaryFaultBeforeSafetyFailure = [string]$caseState.primary_fault_code
                $caseSecondarySafetyFault = [string]$caseState.secondary_safety_fault_code
                break
            }
        }
        $failureRecord.case_observed_flow_fault = $caseObservedFlowFault
        $failureRecord.case_primary_fault_before_safety_failure = $casePrimaryFaultBeforeSafetyFailure
        $failureRecord.case_secondary_safety_fault = $caseSecondarySafetyFault
        $failureRecord.matrix_primary_fault_before_safety_failure = [string]$matrixState.primary_fault_code
        $failureRecord.matrix_secondary_safety_fault = [string]$matrixState.secondary_safety_fault_code
        $matrixRootOwnedByCurrentInvocation = $false
        if (
            $retentionValidated -and
            $matrixState.scaffold_objects.Count -eq 1
        ) {
            $matrixRootEntry = $matrixState.scaffold_objects[0]
            $matrixRootOwnedByCurrentInvocation = (
                [string]::Equals(
                    $matrixRootEntry.path,
                    $matrixRoot,
                    [System.StringComparison]::OrdinalIgnoreCase
                ) -and
                $matrixRootEntry.expected_type -ceq "DIRECTORY" -and
                -not $matrixRootEntry.governed_token_mutation -and
                $matrixRootEntry.creation_observed -and
                $matrixRootEntry.direct_identity_verified -and
                $matrixRootEntry.final_identity_verified -and
                $matrixRootEntry.content_complete -and
                $matrixRootEntry.mutation_settled -and
                -not $matrixRootEntry.retained_after_uncertain_attempt -and
                -not $matrixRootEntry.creation_proved_absent
            )
        }
        $terminalPath = [System.IO.Path]::Combine($matrixRoot, "rehearsal-terminal.json")
        $terminalEligibilityFaultCode = "NONE"
        $terminalPersistenceFaultCode = "NONE"
        if ($retentionValidated -and $matrixRootOwnedByCurrentInvocation) {
            $matrixRootTerminalState = Get-PathState -LiteralPath $matrixRoot
            $terminalPathState = Get-PathState -LiteralPath $terminalPath
            if ($matrixRootTerminalState -cne "PRESENT_DIRECTORY") {
                $terminalEligibilityFaultCode = "TERMINAL_MATRIX_ROOT_STATE_" + $matrixRootTerminalState
            }
            elseif ($terminalPathState -cne "ABSENT") {
                $terminalEligibilityFaultCode = "TERMINAL_PATH_STATE_" + $terminalPathState
            }
            else {
                try {
                    $failureBytes = ConvertTo-ReducedAssuranceJsonBytes -Record $failureRecord -MaximumBytes $script:MaximumRecordBytes
                    Write-CreateOnceRecord `
                        -LiteralPath $terminalPath `
                        -Bytes $failureBytes `
                        -MaximumBytes $script:MaximumRecordBytes `
                        -Inventory $matrixState.retained_records `
                        -State $matrixState
                }
                catch {
                    $terminalPersistenceFaultCode = Get-ControllerFaultCode -ErrorRecord $_
                    if ([string]$matrixState.primary_fault_code -ceq "NONE") {
                        $matrixState.primary_fault_code = $primaryReasonCode
                    }
                    try {
                        Assert-RetainedState -State $matrixState -RetainedRequired $false
                    }
                    catch {
                        if ([string]$matrixState.secondary_safety_fault_code -ceq "NONE") {
                            $matrixState.secondary_safety_fault_code = Get-ControllerFaultCode -ErrorRecord $_
                        }
                    }
                }
            }
        }
        $pairedFailureReason = "MATRIX_PRIMARY_" + $primaryReasonCode
        $pairedFailurePresent = $false
        if ($caseSecondarySafetyFault -cne "NONE") {
            $pairedFailurePresent = $true
            $pairedFailureReason += (
                "__CASE_PRIMARY_" +
                $casePrimaryFaultBeforeSafetyFailure +
                "__CASE_SECONDARY_" +
                $caseSecondarySafetyFault
            )
        }
        if ([string]$matrixState.secondary_safety_fault_code -cne "NONE") {
            $pairedFailurePresent = $true
            $pairedFailureReason += (
                "__MATRIX_STATE_PRIMARY_" +
                [string]$matrixState.primary_fault_code +
                "__MATRIX_STATE_SECONDARY_" +
                [string]$matrixState.secondary_safety_fault_code
            )
        }
        if ($terminalPersistenceFaultCode -cne "NONE") {
            $pairedFailurePresent = $true
            $pairedFailureReason += "__TERMINAL_PERSISTENCE_" + $terminalPersistenceFaultCode
        }
        if ($terminalEligibilityFaultCode -cne "NONE") {
            $pairedFailurePresent = $true
            $pairedFailureReason += "__TERMINAL_ELIGIBILITY_" + $terminalEligibilityFaultCode
        }
        if ($pairedFailurePresent) {
            throw [System.InvalidOperationException]::new(
                ("MRIE_BOOTSTRAP_FAULT:" + $pairedFailureReason),
                $primaryException
            )
        }
        throw $primaryException
    }
}

$argumentMode = "INVALID_OR_ABSENT"
$argumentActionId = "INVALID_OR_ABSENT"
try {
    if (
        $rawArguments.Count -eq 4 -and
        $rawArguments[0] -is [string] -and
        $rawArguments[1] -is [string] -and
        $rawArguments[2] -is [string] -and
        [string]$rawArguments[0] -ceq "-Mode" -and
        [string]$rawArguments[2] -ceq "-ActionId" -and
        [string]$rawArguments[1] -cin @(
            "SYNTHETIC_BOOTSTRAP_REHEARSAL",
            "AUTHORIZED_OFFICIAL_METADATA_CAPTURE",
            "AUTHORIZED_OFFICIAL_PACKAGE_TRANSFER"
        )
    ) {
        $argumentMode = [string]$rawArguments[1]
    }
    if ($scriptInvocationName -ceq "." -or $null -ne $ExecutionContext.SessionState.Module) {
        throw [System.InvalidOperationException]::new("MRIE_BOOTSTRAP_ARGUMENT:DOT_SOURCE_OR_MODULE_IMPORT_REFUSED")
    }
    $invocation = Parse-ExactArguments -RawArguments $rawArguments
    $argumentMode = [string]$invocation.mode
    $argumentActionId = [string]$invocation.action_id
}
catch {
    $reason = [string]$_.Exception.Message
    if ($reason.StartsWith("MRIE_BOOTSTRAP_ARGUMENT:", [System.StringComparison]::Ordinal)) {
        $reason = $reason.Substring("MRIE_BOOTSTRAP_ARGUMENT:".Length)
    }
    Write-ControllerRefusal -Mode $argumentMode -ActionId $argumentActionId -ReasonCode $reason
    exit 2
}

$projectRoot = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($PSScriptRoot, ".."))
if ($projectRoot -cne $script:ExpectedProjectRoot) {
    Write-ControllerRefusal `
        -Mode $argumentMode `
        -ActionId $argumentActionId `
        -ReasonCode "PROJECT_ROOT_MISMATCH"
    exit 3
}

switch -CaseSensitive ($argumentMode) {
    "SYNTHETIC_BOOTSTRAP_REHEARSAL" {
        try {
            $completionRecordWritten = Invoke-EmbeddedSyntheticMatrix `
                -ActionId $argumentActionId `
                -ProjectRoot $projectRoot
            if (
                $completionRecordWritten -isnot [bool] -or
                -not [bool]$completionRecordWritten
            ) {
                Throw-ControllerFault -Code "SYNTHETIC_MATRIX_COMPLETION_RECORD_NOT_WRITTEN"
            }
            exit 0
        }
        catch {
            $reason = Get-ControllerFaultCode -ErrorRecord $_
            Write-SyntheticFailureRecord -ActionId $argumentActionId -ReasonCode $reason
            exit 5
        }
    }
    "AUTHORIZED_OFFICIAL_METADATA_CAPTURE" {
        Write-ControllerRefusal `
            -Mode $argumentMode `
            -ActionId $argumentActionId `
            -ReasonCode "OFFICIAL_MODE_HARD_REFUSED_STATIC_CONTROLLER"
        exit 4
    }
    "AUTHORIZED_OFFICIAL_PACKAGE_TRANSFER" {
        Write-ControllerRefusal `
            -Mode $argumentMode `
            -ActionId $argumentActionId `
            -ReasonCode "OFFICIAL_MODE_HARD_REFUSED_STATIC_CONTROLLER"
        exit 4
    }
    default {
        Write-ControllerRefusal `
            -Mode $argumentMode `
            -ActionId $argumentActionId `
            -ReasonCode "MODE_NOT_EXACT"
        exit 2
    }
}
