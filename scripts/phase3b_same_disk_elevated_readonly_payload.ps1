[CmdletBinding()]
param()

Microsoft.PowerShell.Core\Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$pipeName = "__MRIE_PIPE_NAME__"
$channelKeyHex = "__MRIE_CHANNEL_KEY__"
$attemptId = "__MRIE_ATTEMPT_ID__"
$expectedUserSid = "__MRIE_EXPECTED_USER_SID__"
$payloadTemplateSha256 = "__MRIE_TEMPLATE_SHA256__"
$authorizationSha256 = "__MRIE_AUTHORIZATION_SHA256__"
$deadlineMilliseconds = 300000

$expected = [ordered]@{
    system_directory = "C:\Windows\System32"
    disk = [ordered]@{
        number              = 0
        serial_number       = "TY251022A1E0255"
        unique_id_normalized = "ATA Timetec 30TT253X2-1T TY251022A1E0255"
        guid                = "a31421ff-ecff-41e7-9f24-5e9afc3d6c8e"
        size                = [uint64]1024209543168
        largest_free_extent = [uint64]0
    }
    c_partition = [ordered]@{
        disk_number      = 0
        partition_number = 3
        guid             = "8faea5a8-a531-4c8a-9f4f-e8424f13e6e0"
        offset           = [uint64]658505728
        size             = [uint64]1013310291968
    }
    c_volume_unique_id = "\\?\Volume{8faea5a8-a531-4c8a-9f4f-e8424f13e6e0}\"
    partitions = @(
        [ordered]@{
            number = 1
            guid   = "d0486df7-e6ad-47a4-b1f0-21658c8a9f3e"
            gpt_type = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
            offset = [uint64]1048576
            size   = [uint64]523239424
        },
        [ordered]@{
            number = 2
            guid   = "c4a253fc-79ae-463b-bc5a-894a404f5ae2"
            gpt_type = "e3c9e316-0b5c-4db8-817d-f92df00215ae"
            offset = [uint64]524288000
            size   = [uint64]134217728
        },
        [ordered]@{
            number = 3
            guid   = "8faea5a8-a531-4c8a-9f4f-e8424f13e6e0"
            gpt_type = "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7"
            offset = [uint64]658505728
            size   = [uint64]1013310291968
        },
        [ordered]@{
            number = 4
            guid   = "45080c4f-261e-4bf8-b93c-a2c237ee50cd"
            gpt_type = "de94bba4-06d1-4d40-a16a-bfd50179d6ac"
            offset = [uint64]1013968797696
            size   = [uint64]10240393216
        }
    )
}

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
$isAdmin = $principal.IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)

$result = [ordered]@{
    schema_version          = "mrie.same_disk_elevated_readonly_preflight.v3"
    attempt_id              = $attemptId
    payload_template_sha256 = $payloadTemplateSha256
    authorization_sha256    = $authorizationSha256
    observed_at             = ([DateTimeOffset]::Now.ToString("o"))
    completed_at            = $null
    status                  = "BOOTSTRAP_PENDING"
    query_started_at        = $null
    identity                = [ordered]@{
        name           = $identity.Name
        sid            = $identity.User.Value
        process_id     = [Diagnostics.Process]::GetCurrentProcess().Id
        is_system      = $identity.IsSystem
        is_admin_token = $isAdmin
    }
    trusted_runtime         = $null
    expected_baseline       = $expected
    baseline_failures       = [Collections.Generic.List[string]]::new()
    critical_failures       = [Collections.Generic.List[string]]::new()
    blocking_findings       = [Collections.Generic.List[string]]::new()
    warnings                = [Collections.Generic.List[string]]::new()
    health_assessment       = $null
    encryption_assessment   = $null
    recovery_assessment     = $null
    dirty_bit_assessment    = $null
    vss_assessment          = $null
    native_output_assessment = $null
    disk0                   = $null
    physical_disk0          = $null
    reliability             = $null
    partitions              = $null
    c_partition             = $null
    c_volume                = $null
    efi_volume              = $null
    recovery_volume         = $null
    dos_device_bindings     = $null
    supported_size          = $null
    bitlocker               = $null
    manage_bde              = $null
    encryptable             = $null
    recovery                = $null
    bcd_bootmgr             = $null
    bcd_current             = $null
    bcd_references          = @()
    bcd_ramdisk_options     = $null
    bcd_assessment          = $null
    dirty_bit               = $null
    vss_storage             = $null
    vss_shadows             = $null
    fatal_error             = $null
}

$pipe = $null
$writer = $null
$deadlineTimer = $null
$deadlineCallback = $null
$jobInteropType = $null
$jobHandle = [IntPtr]::Zero
$frameState = [ordered]@{ sequence = 0 }
$nativeOutputBudget = [ordered]@{
    limit = [long]262144
    used  = [long]0
}

function Convert-HexToBytes {
    param([Parameter(Mandatory = $true)][string]$Hex)

    if (($Hex.Length % 2) -ne 0 -or
        -not [regex]::IsMatch($Hex, "^[0-9A-Fa-f]+$")) {
        throw "Invalid hexadecimal channel key."
    }
    $bytes = [byte[]]::new($Hex.Length / 2)
    for ($index = 0; $index -lt $bytes.Length; $index++) {
        $bytes[$index] = [Convert]::ToByte($Hex.Substring($index * 2, 2), 16)
    }
    return ,$bytes
}

$channelKey = Convert-HexToBytes -Hex $channelKeyHex

function Get-HmacHex {
    param([Parameter(Mandatory = $true)][string]$Text)

    $hmac = [Security.Cryptography.HMACSHA256]::new($channelKey)
    try {
        $digest = $hmac.ComputeHash([Text.Encoding]::UTF8.GetBytes($Text))
        return ([BitConverter]::ToString($digest)).Replace("-", "")
    }
    finally {
        $hmac.Dispose()
    }
}

function New-JobInteropType {
    $assemblyName = [Reflection.AssemblyName]::new(
        "MrieReadOnlyJobInterop"
    )
    $assemblyBuilder = [AppDomain]::CurrentDomain.DefineDynamicAssembly(
        $assemblyName,
        [Reflection.Emit.AssemblyBuilderAccess]::Run
    )
    $moduleBuilder = $assemblyBuilder.DefineDynamicModule(
        "MrieReadOnlyJobInteropNative"
    )
    $typeAttributes = [Reflection.TypeAttributes]::Public -bor
        [Reflection.TypeAttributes]::Sealed -bor
        [Reflection.TypeAttributes]::Abstract
    $methodAttributes = [Reflection.MethodAttributes]::Public -bor
        [Reflection.MethodAttributes]::Static -bor
        [Reflection.MethodAttributes]::PinvokeImpl
    $typeBuilder = $moduleBuilder.DefineType(
        "MrieReadOnlyJobNative",
        $typeAttributes
    )
    $specifications = @(
        [ordered]@{
            name       = "CreateJobObjectW"
            returnType = [IntPtr]
            parameters = [type[]]@([IntPtr], [string])
        },
        [ordered]@{
            name       = "SetInformationJobObject"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [int], [IntPtr], [uint32]
            )
        },
        [ordered]@{
            name       = "AssignProcessToJobObject"
            returnType = [bool]
            parameters = [type[]]@([IntPtr], [IntPtr])
        },
        [ordered]@{
            name       = "IsProcessInJob"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [IntPtr], [bool].MakeByRefType()
            )
        },
        [ordered]@{
            name       = "QueryInformationJobObject"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [int], [IntPtr], [uint32],
                [uint32].MakeByRefType()
            )
        },
        [ordered]@{
            name       = "CreateProcessW"
            returnType = [bool]
            parameters = [type[]]@(
                [string], [Text.StringBuilder], [IntPtr], [IntPtr],
                [bool], [uint32], [IntPtr], [string], [IntPtr], [IntPtr]
            )
        },
        [ordered]@{
            name       = "InitializeProcThreadAttributeList"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [int], [uint32], [UIntPtr].MakeByRefType()
            )
        },
        [ordered]@{
            name       = "UpdateProcThreadAttribute"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [uint32], [UIntPtr], [IntPtr], [UIntPtr],
                [IntPtr], [IntPtr]
            )
        },
        [ordered]@{
            name       = "DeleteProcThreadAttributeList"
            returnType = [void]
            parameters = [type[]]@([IntPtr])
        },
        [ordered]@{
            name       = "ResumeThread"
            returnType = [uint32]
            parameters = [type[]]@([IntPtr])
        },
        [ordered]@{
            name       = "TerminateProcess"
            returnType = [bool]
            parameters = [type[]]@([IntPtr], [uint32])
        },
        [ordered]@{
            name       = "WaitForSingleObject"
            returnType = [uint32]
            parameters = [type[]]@([IntPtr], [uint32])
        },
        [ordered]@{
            name       = "GetExitCodeProcess"
            returnType = [bool]
            parameters = [type[]]@(
                [IntPtr], [uint32].MakeByRefType()
            )
        },
        [ordered]@{
            name       = "QueryDosDeviceW"
            returnType = [uint32]
            parameters = [type[]]@(
                [string], [IntPtr], [uint32]
            )
        },
        [ordered]@{
            name       = "CloseHandle"
            returnType = [bool]
            parameters = [type[]]@([IntPtr])
        }
    )
    foreach ($specification in $specifications) {
        $methodBuilder = $typeBuilder.DefinePInvokeMethod(
            $specification.name,
            "kernel32.dll",
            $methodAttributes,
            [Reflection.CallingConventions]::Standard,
            $specification.returnType,
            $specification.parameters,
            [Runtime.InteropServices.CallingConvention]::Winapi,
            [Runtime.InteropServices.CharSet]::Unicode
        )
        $methodBuilder.SetImplementationFlags(
            $methodBuilder.GetMethodImplementationFlags() -bor
            [Reflection.MethodImplAttributes]::PreserveSig
        )
    }
    return $typeBuilder.CreateType()
}

function Test-ProcessInFrozenJob {
    param([Parameter(Mandatory = $true)][IntPtr]$ProcessHandle)

    $arguments = [object[]]@($ProcessHandle, $jobHandle, $false)
    $callSucceeded = [bool]$jobInteropType.GetMethod(
        "IsProcessInJob"
    ).Invoke($null, $arguments)
    return $callSucceeded -and [bool]$arguments[2]
}

function Get-FrozenJobProcessIds {
    $capacity = 64
    $bufferSize = 8 + ($capacity * [IntPtr]::Size)
    $buffer = [Runtime.InteropServices.Marshal]::AllocHGlobal($bufferSize)
    try {
        for ($offset = 0; $offset -lt $bufferSize; $offset += 4) {
            [Runtime.InteropServices.Marshal]::WriteInt32($buffer, $offset, 0)
        }
        $arguments = [object[]]@(
            $jobHandle,
            3,
            $buffer,
            [uint32]$bufferSize,
            [uint32]0
        )
        $querySucceeded = [bool]$jobInteropType.GetMethod(
            "QueryInformationJobObject"
        ).Invoke($null, $arguments)
        if (-not $querySucceeded) {
            throw "Could not query frozen job process accounting."
        }
        $assigned = [Runtime.InteropServices.Marshal]::ReadInt32($buffer, 0)
        $listed = [Runtime.InteropServices.Marshal]::ReadInt32($buffer, 4)
        if ($assigned -lt 1 -or $listed -lt 1 -or
            $assigned -ne $listed -or $listed -gt $capacity) {
            throw "Frozen job process accounting is inconsistent."
        }
        $processIds = [Collections.Generic.List[long]]::new()
        for ($index = 0; $index -lt $listed; $index++) {
            [void]$processIds.Add(
                [Runtime.InteropServices.Marshal]::ReadInt64(
                    $buffer,
                    8 + ($index * [IntPtr]::Size)
                )
            )
        }
        return @($processIds)
    }
    finally {
        [Runtime.InteropServices.Marshal]::FreeHGlobal($buffer)
    }
}

function Assert-OnlyPayloadInFrozenJob {
    $payloadProcessId = [long]$result.identity.process_id
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        $processIds = @(Get-FrozenJobProcessIds)
        if ($processIds.Count -eq 1 -and
            $processIds[0] -eq $payloadProcessId) {
            return
        }
        [Threading.Thread]::Sleep(50)
    }
    throw "Frozen job retains a process other than the elevated payload."
}

function Write-AuthenticatedFrame {
    param(
        [Parameter(Mandatory = $true)][string]$Type,
        [Parameter(Mandatory = $true)]$Payload
    )

    $frameState.sequence++
    $payloadJson = $Payload |
        Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 12 -Compress
    $macInput = [string]::Concat(
        $attemptId, "|", $frameState.sequence, "|", $Type, "|", $payloadJson
    )
    $frame = [ordered]@{
        schema_version = "mrie.elevated_pipe_frame.v1"
        attempt_id     = $attemptId
        sequence       = $frameState.sequence
        type           = $Type
        payload_json   = $payloadJson
        hmac_sha256    = Get-HmacHex -Text $macInput
    }
    $frameJson = $frame |
        Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 4 -Compress
    if ($frameJson.Length -gt 2097152) {
        throw "Authenticated frame exceeds the two-megabyte limit."
    }
    $writer.WriteLine($frameJson)
    $writer.Flush()
}

function Capture-ReadOnly {
    param([Parameter(Mandatory = $true)][scriptblock]$Action)

    try {
        $values = @(& $Action)
        [ordered]@{
            status = if ($values.Count -gt 0) {
                "OBSERVED"
            }
            else {
                "DATA_INSUFFICIENT"
            }
            value  = $values
            error  = $null
        }
    }
    catch {
        [ordered]@{
            status = "DATA_INSUFFICIENT"
            value  = @()
            error  = $_.Exception.Message
        }
    }
}

function Invoke-NativeReadOnly {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [ValidateRange(1000, 60000)][int]$TimeoutMilliseconds = 30000
    )

    $terminationReason = $null
    $outputLimitScope = $null

    if (-not [IO.File]::Exists($FilePath) -or
        -not $FilePath.StartsWith(
            $systemDirectory + "\",
            [StringComparison]::OrdinalIgnoreCase
        )) {
        return [ordered]@{
            status    = "DATA_INSUFFICIENT"
            command   = $FilePath
            arguments = $Arguments
            exit_code = $null
            stdout    = @()
            stderr    = @()
            stdout_bytes = 0
            stderr_bytes = 0
            terminated = $false
            termination_exit_code = $null
            termination_reason = $null
            output_limit_scope = $null
            retained_output_discarded = $false
            native_run_output_used_bytes = [long]$nativeOutputBudget.used
            error     = "Native path is missing or outside trusted System32."
        }
    }
    foreach ($argument in $Arguments) {
        if ([string]::IsNullOrWhiteSpace($argument) -or
            -not [regex]::IsMatch(
                $argument,
                "^[A-Za-z0-9{}:._=/\\-]+$"
            )) {
            return [ordered]@{
                status    = "DATA_INSUFFICIENT"
                command   = $FilePath
                arguments = $Arguments
                exit_code = $null
                stdout    = @()
                stderr    = @()
                stdout_bytes = 0
                stderr_bytes = 0
                terminated = $false
                termination_exit_code = $null
                termination_reason = $null
                output_limit_scope = $null
                retained_output_discarded = $false
                native_run_output_used_bytes = [long]$nativeOutputBudget.used
                error     = "Native argument is outside the frozen token grammar."
            }
        }
    }

    $commandLine = [Text.StringBuilder]::new()
    [void]$commandLine.Append('"').Append($FilePath).Append('"')
    foreach ($argument in $Arguments) {
        [void]$commandLine.Append(" ").Append($argument)
    }

    $createProcessMethod = $jobInteropType.GetMethod("CreateProcessW")
    $initializeAttributeListMethod = $jobInteropType.GetMethod(
        "InitializeProcThreadAttributeList"
    )
    $updateAttributeMethod = $jobInteropType.GetMethod(
        "UpdateProcThreadAttribute"
    )
    $deleteAttributeListMethod = $jobInteropType.GetMethod(
        "DeleteProcThreadAttributeList"
    )
    $assignJobMethod = $jobInteropType.GetMethod("AssignProcessToJobObject")
    $resumeThreadMethod = $jobInteropType.GetMethod("ResumeThread")
    $terminateProcessMethod = $jobInteropType.GetMethod("TerminateProcess")
    $waitMethod = $jobInteropType.GetMethod("WaitForSingleObject")
    $getExitCodeMethod = $jobInteropType.GetMethod("GetExitCodeProcess")
    $closeHandleMethod = $jobInteropType.GetMethod("CloseHandle")

    $startupInfo = [IntPtr]::Zero
    $processInformation = [IntPtr]::Zero
    $attributeList = [IntPtr]::Zero
    $attributeListInitialized = $false
    $handleList = [IntPtr]::Zero
    $stdinPipe = $null
    $stdoutPipe = $null
    $stderrPipe = $null
    $stdinClientHandle = $null
    $stdoutClientHandle = $null
    $stderrClientHandle = $null
    $stdinHandleReference = $false
    $stdoutHandleReference = $false
    $stderrHandleReference = $false
    $stdinLocalClientDisposed = $false
    $stdoutLocalClientDisposed = $false
    $stderrLocalClientDisposed = $false
    $stdinNativeHandle = [IntPtr]::Zero
    $stdoutNativeHandle = [IntPtr]::Zero
    $stderrNativeHandle = [IntPtr]::Zero
    $stdoutMemory = $null
    $stderrMemory = $null
    $stdoutTask = $null
    $stderrTask = $null
    $processHandle = [IntPtr]::Zero
    $threadHandle = [IntPtr]::Zero
    $processId = $null
    $processCreated = $false
    $processKnownExited = $false
    $processTerminatedByPayload = $false
    $terminationExitCodeUsed = $null
    $containmentFailure = $false
    try {
        $stdinPipe = [IO.Pipes.AnonymousPipeServerStream]::new(
            [IO.Pipes.PipeDirection]::Out,
            [IO.HandleInheritability]::Inheritable
        )
        $stdoutPipe = [IO.Pipes.AnonymousPipeServerStream]::new(
            [IO.Pipes.PipeDirection]::In,
            [IO.HandleInheritability]::Inheritable
        )
        $stderrPipe = [IO.Pipes.AnonymousPipeServerStream]::new(
            [IO.Pipes.PipeDirection]::In,
            [IO.HandleInheritability]::Inheritable
        )
        $stdinClientHandle = $stdinPipe.ClientSafePipeHandle
        $stdoutClientHandle = $stdoutPipe.ClientSafePipeHandle
        $stderrClientHandle = $stderrPipe.ClientSafePipeHandle
        $stdinClientHandle.DangerousAddRef([ref]$stdinHandleReference)
        $stdoutClientHandle.DangerousAddRef([ref]$stdoutHandleReference)
        $stderrClientHandle.DangerousAddRef([ref]$stderrHandleReference)
        $stdinNativeHandle = $stdinClientHandle.DangerousGetHandle()
        $stdoutNativeHandle = $stdoutClientHandle.DangerousGetHandle()
        $stderrNativeHandle = $stderrClientHandle.DangerousGetHandle()

        $startupInfo = [Runtime.InteropServices.Marshal]::AllocHGlobal(112)
        $processInformation = [Runtime.InteropServices.Marshal]::AllocHGlobal(24)
        for ($offset = 0; $offset -lt 112; $offset += 4) {
            [Runtime.InteropServices.Marshal]::WriteInt32(
                $startupInfo,
                $offset,
                0
            )
        }
        for ($offset = 0; $offset -lt 24; $offset += 4) {
            [Runtime.InteropServices.Marshal]::WriteInt32(
                $processInformation,
                $offset,
                0
            )
        }
        [Runtime.InteropServices.Marshal]::WriteInt32($startupInfo, 0, 112)
        [Runtime.InteropServices.Marshal]::WriteInt32($startupInfo, 60, 0x100)
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInfo,
            80,
            $stdinNativeHandle
        )
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInfo,
            88,
            $stdoutNativeHandle
        )
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInfo,
            96,
            $stderrNativeHandle
        )

        $attributeListSizeArguments = [object[]]@(
            [IntPtr]::Zero,
            1,
            [uint32]0,
            [UIntPtr]::Zero
        )
        [void]$initializeAttributeListMethod.Invoke(
            $null,
            $attributeListSizeArguments
        )
        $attributeListSize = [UIntPtr]$attributeListSizeArguments[3]
        if ($attributeListSize -eq [UIntPtr]::Zero -or
            $attributeListSize.ToUInt64() -gt 1048576) {
            throw "Native process attribute-list sizing failed."
        }
        $attributeList = [Runtime.InteropServices.Marshal]::AllocHGlobal(
            [IntPtr]::new([int64]$attributeListSize.ToUInt64())
        )
        $attributeListArguments = [object[]]@(
            $attributeList,
            1,
            [uint32]0,
            $attributeListSize
        )
        if (-not [bool]$initializeAttributeListMethod.Invoke(
                $null,
                $attributeListArguments
            )) {
            throw "Native process attribute-list initialization failed."
        }
        $attributeListInitialized = $true

        $handleListSize = 3 * [IntPtr]::Size
        $handleList = [Runtime.InteropServices.Marshal]::AllocHGlobal(
            $handleListSize
        )
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $handleList,
            0,
            $stdinNativeHandle
        )
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $handleList,
            [IntPtr]::Size,
            $stdoutNativeHandle
        )
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $handleList,
            2 * [IntPtr]::Size,
            $stderrNativeHandle
        )
        $attributeArguments = [object[]]@(
            $attributeList,
            [uint32]0,
            [UIntPtr]::new([uint64]0x00020002),
            $handleList,
            [UIntPtr]::new([uint64]$handleListSize),
            [IntPtr]::Zero,
            [IntPtr]::Zero
        )
        if (-not [bool]$updateAttributeMethod.Invoke(
                $null,
                $attributeArguments
            )) {
            throw "Native process handle-list restriction failed."
        }
        [Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInfo,
            104,
            $attributeList
        )

        $creationArguments = [object[]]@(
            $FilePath,
            $commandLine,
            [IntPtr]::Zero,
            [IntPtr]::Zero,
            $true,
            [uint32]0x08080004,
            [IntPtr]::Zero,
            $systemDirectory,
            $startupInfo,
            $processInformation
        )
        $createSucceeded = $false
        try {
            $createSucceeded = [bool]$createProcessMethod.Invoke(
                $null,
                $creationArguments
            )
        }
        finally {
            if ($stderrHandleReference) {
                try {
                    $stderrClientHandle.DangerousRelease()
                    $stderrHandleReference = $false
                }
                catch {}
            }
            if ($stdoutHandleReference) {
                try {
                    $stdoutClientHandle.DangerousRelease()
                    $stdoutHandleReference = $false
                }
                catch {}
            }
            if ($stdinHandleReference) {
                try {
                    $stdinClientHandle.DangerousRelease()
                    $stdinHandleReference = $false
                }
                catch {}
            }
        }
        if (-not $createSucceeded) {
            throw "Suspended native process did not start."
        }
        $processCreated = $true
        $processHandle = [Runtime.InteropServices.Marshal]::ReadIntPtr(
            $processInformation,
            0
        )
        $threadHandle = [Runtime.InteropServices.Marshal]::ReadIntPtr(
            $processInformation,
            8
        )
        $processId = [Runtime.InteropServices.Marshal]::ReadInt32(
            $processInformation,
            16
        )
        if ($processHandle -eq [IntPtr]::Zero -or
            $threadHandle -eq [IntPtr]::Zero -or
            $processId -le 0) {
            $containmentFailure = $true
            throw "Suspended native process identity is malformed."
        }

        $stdinPipe.DisposeLocalCopyOfClientHandle()
        $stdinLocalClientDisposed = $true
        $stdoutPipe.DisposeLocalCopyOfClientHandle()
        $stdoutLocalClientDisposed = $true
        $stderrPipe.DisposeLocalCopyOfClientHandle()
        $stderrLocalClientDisposed = $true
        $stdinPipe.Dispose()
        $stdinPipe = $null

        $processInJob = Test-ProcessInFrozenJob -ProcessHandle $processHandle
        if (-not $processInJob) {
            $assigned = [bool]$assignJobMethod.Invoke(
                $null,
                [object[]]@($jobHandle, $processHandle)
            )
            $processInJob = $assigned -and
                (Test-ProcessInFrozenJob -ProcessHandle $processHandle)
        }
        if (-not $processInJob) {
            $containmentFailure = $true
            throw "Suspended native process could not be contained before execution."
        }

        $nativeOutputEncoding = [Console]::OutputEncoding
        $maximumCombinedOutputBytes = [long]65536
        $stdoutBuffer = [byte[]]::new(8192)
        $stderrBuffer = [byte[]]::new(8192)
        $stdoutMemory = [IO.MemoryStream]::new()
        $stderrMemory = [IO.MemoryStream]::new()
        $combinedOutputBytes = [long]0
        $stdoutComplete = $false
        $stderrComplete = $false
        $stdoutTask = $stdoutPipe.ReadAsync(
            $stdoutBuffer,
            0,
            $stdoutBuffer.Length
        )
        $stderrTask = $stderrPipe.ReadAsync(
            $stderrBuffer,
            0,
            $stderrBuffer.Length
        )

        $resumeResult = [uint32]$resumeThreadMethod.Invoke(
            $null,
            [object[]]@($threadHandle)
        )
        if ($resumeResult -ne [uint32]1) {
            $containmentFailure = $true
            throw "Contained native process did not resume from exactly one suspension."
        }
        if (-not [bool]$closeHandleMethod.Invoke(
                $null,
                [object[]]@($threadHandle)
            )) {
            $containmentFailure = $true
            throw "Contained native thread handle did not close after resume."
        }
        $threadHandle = [IntPtr]::Zero

        $nativeStopwatch = [Diagnostics.Stopwatch]::StartNew()
        $postExitDrainStopwatch = $null
        while (-not ($processKnownExited -and
                $stdoutComplete -and $stderrComplete)) {
            if (-not $processKnownExited) {
                $waitResult = [uint32]$waitMethod.Invoke(
                    $null,
                    [object[]]@($processHandle, [uint32]0)
                )
                if ($waitResult -eq [uint32]0) {
                    $processKnownExited = $true
                    $postExitDrainStopwatch = [Diagnostics.Stopwatch]::StartNew()
                }
                elseif ($waitResult -ne [uint32]258) {
                    $containmentFailure = $true
                    throw "Native process wait failed."
                }
                elseif ($nativeStopwatch.ElapsedMilliseconds -ge
                        $TimeoutMilliseconds -and
                    $null -eq $terminationReason) {
                    $terminationReason = "TIMEOUT"
                }
            }

            $madeReadProgress = $false
            if (-not $stdoutComplete -and $stdoutTask.IsCompleted) {
                $stdoutRead = [int]$stdoutTask.GetAwaiter().GetResult()
                $madeReadProgress = $true
                if ($stdoutRead -eq 0) {
                    $stdoutComplete = $true
                }
                else {
                    if ($null -eq $terminationReason) {
                        $chunkBytes = [long]$stdoutRead
                        $commandLimitExceeded =
                            $combinedOutputBytes + $chunkBytes -gt
                                $maximumCombinedOutputBytes
                        $runLimitExceeded =
                            [long]$nativeOutputBudget.used + $chunkBytes -gt
                                [long]$nativeOutputBudget.limit
                        if ($commandLimitExceeded -or $runLimitExceeded) {
                            $terminationReason = "OUTPUT_LIMIT"
                            $outputLimitScope = if ($commandLimitExceeded -and
                                $runLimitExceeded) {
                                "COMMAND_AND_RUN"
                            }
                            elseif ($commandLimitExceeded) {
                                "COMMAND"
                            }
                            else {
                                "RUN"
                            }
                        }
                        else {
                            $stdoutMemory.Write(
                                $stdoutBuffer,
                                0,
                                $stdoutRead
                            )
                            $combinedOutputBytes += $chunkBytes
                            $nativeOutputBudget.used =
                                [long]$nativeOutputBudget.used + $chunkBytes
                        }
                    }
                    $stdoutTask = $stdoutPipe.ReadAsync(
                        $stdoutBuffer,
                        0,
                        $stdoutBuffer.Length
                    )
                }
            }
            if (-not $stderrComplete -and $stderrTask.IsCompleted) {
                $stderrRead = [int]$stderrTask.GetAwaiter().GetResult()
                $madeReadProgress = $true
                if ($stderrRead -eq 0) {
                    $stderrComplete = $true
                }
                else {
                    if ($null -eq $terminationReason) {
                        $chunkBytes = [long]$stderrRead
                        $commandLimitExceeded =
                            $combinedOutputBytes + $chunkBytes -gt
                                $maximumCombinedOutputBytes
                        $runLimitExceeded =
                            [long]$nativeOutputBudget.used + $chunkBytes -gt
                                [long]$nativeOutputBudget.limit
                        if ($commandLimitExceeded -or $runLimitExceeded) {
                            $terminationReason = "OUTPUT_LIMIT"
                            $outputLimitScope = if ($commandLimitExceeded -and
                                $runLimitExceeded) {
                                "COMMAND_AND_RUN"
                            }
                            elseif ($commandLimitExceeded) {
                                "COMMAND"
                            }
                            else {
                                "RUN"
                            }
                        }
                        else {
                            $stderrMemory.Write(
                                $stderrBuffer,
                                0,
                                $stderrRead
                            )
                            $combinedOutputBytes += $chunkBytes
                            $nativeOutputBudget.used =
                                [long]$nativeOutputBudget.used + $chunkBytes
                        }
                    }
                    $stderrTask = $stderrPipe.ReadAsync(
                        $stderrBuffer,
                        0,
                        $stderrBuffer.Length
                    )
                }
            }

            if ($null -ne $terminationReason -and -not $processKnownExited) {
                $terminationExitCode = if ($terminationReason -ceq "TIMEOUT") {
                    [uint32]124
                }
                else {
                    [uint32]126
                }
                if (-not [bool]$terminateProcessMethod.Invoke(
                        $null,
                        [object[]]@($processHandle, $terminationExitCode)
                    )) {
                    $containmentFailure = $true
                    throw "Rejected native process could not be terminated."
                }
                $processTerminatedByPayload = $true
                $terminationExitCodeUsed = $terminationExitCode
                $terminationWait = [uint32]$waitMethod.Invoke(
                    $null,
                    [object[]]@($processHandle, [uint32]5000)
                )
                if ($terminationWait -ne [uint32]0) {
                    $containmentFailure = $true
                    throw "Rejected native process could not be reconciled."
                }
                $processKnownExited = $true
                $postExitDrainStopwatch = [Diagnostics.Stopwatch]::StartNew()
            }

            if ($processKnownExited -and
                (-not $stdoutComplete -or -not $stderrComplete) -and
                $null -ne $postExitDrainStopwatch -and
                $postExitDrainStopwatch.ElapsedMilliseconds -ge 5000) {
                try {
                    Assert-OnlyPayloadInFrozenJob
                }
                catch {
                    $containmentFailure = $true
                    throw
                }
                $containmentFailure = $true
                throw "Native output did not close within its bounded drain window."
            }
            if (-not $madeReadProgress) {
                [Threading.Thread]::Sleep(5)
            }
        }

        try {
            Assert-OnlyPayloadInFrozenJob
        }
        catch {
            $containmentFailure = $true
            throw
        }
        if ($terminationReason -ceq "TIMEOUT") {
            return [ordered]@{
                status     = "TIMEOUT_TERMINATED"
                command    = $FilePath
                arguments  = $Arguments
                exit_code  = 124
                job_member = $true
                stdout     = @()
                stderr     = @()
                stdout_bytes = if ($null -eq $stdoutMemory) {
                    0
                }
                else {
                    [long]$stdoutMemory.Length
                }
                stderr_bytes = if ($null -eq $stderrMemory) {
                    0
                }
                else {
                    [long]$stderrMemory.Length
                }
                terminated = $processTerminatedByPayload
                termination_exit_code = $terminationExitCodeUsed
                termination_reason = $terminationReason
                output_limit_scope = $null
                retained_output_discarded = $combinedOutputBytes -gt 0
                native_run_output_used_bytes =
                    [long]$nativeOutputBudget.used
                error      = "Native read-only query exceeded its deadline."
            }
        }
        if ($terminationReason -ceq "OUTPUT_LIMIT") {
            return [ordered]@{
                status     = "OUTPUT_LIMIT_REJECTED"
                command    = $FilePath
                arguments  = $Arguments
                exit_code  = $null
                job_member = $true
                stdout     = @()
                stderr     = @()
                stdout_bytes = if ($null -eq $stdoutMemory) {
                    0
                }
                else {
                    [long]$stdoutMemory.Length
                }
                stderr_bytes = if ($null -eq $stderrMemory) {
                    0
                }
                else {
                    [long]$stderrMemory.Length
                }
                terminated = $processTerminatedByPayload
                termination_exit_code = $terminationExitCodeUsed
                termination_reason = $terminationReason
                output_limit_scope = $outputLimitScope
                retained_output_discarded = $combinedOutputBytes -gt 0
                native_run_output_used_bytes =
                    [long]$nativeOutputBudget.used
                error      = "Native output exceeded a frozen byte budget."
            }
        }

        $exitCodeArguments = [object[]]@($processHandle, [uint32]0)
        if (-not [bool]$getExitCodeMethod.Invoke($null, $exitCodeArguments)) {
            $containmentFailure = $true
            throw "Native process exit code could not be read."
        }
        $exitCode = [uint32]$exitCodeArguments[1]
        $stdout = $nativeOutputEncoding.GetString($stdoutMemory.ToArray())
        $stderr = $nativeOutputEncoding.GetString($stderrMemory.ToArray())
        $stdoutLines = @()
        if (-not [string]::IsNullOrEmpty($stdout)) {
            $stdoutLines = @([regex]::Split($stdout.TrimEnd(), "\r?\n"))
        }
        $stderrLines = @()
        if (-not [string]::IsNullOrEmpty($stderr)) {
            $stderrLines = @([regex]::Split($stderr.TrimEnd(), "\r?\n"))
        }
        [ordered]@{
            status    = if ($exitCode -eq 0) {
                "OBSERVED"
            }
            else {
                "DATA_INSUFFICIENT"
            }
            command   = $FilePath
            arguments = $Arguments
            exit_code = $exitCode
            job_member = $true
            stdout    = $stdoutLines
            stderr    = $stderrLines
            stdout_bytes = [long]$stdoutMemory.Length
            stderr_bytes = [long]$stderrMemory.Length
            terminated = $false
            termination_exit_code = $null
            termination_reason = $null
            output_limit_scope = $null
            retained_output_discarded = $false
            native_run_output_used_bytes = [long]$nativeOutputBudget.used
            error     = if ($exitCode -eq 0) {
                $null
            }
            else {
                "Native read-only query returned a nonzero exit code."
            }
        }
    }
    catch {
        $nativeError = $_.Exception.Message
        $cleanupError = $null
        if ($processCreated -and -not $processKnownExited -and
            $processHandle -ne [IntPtr]::Zero) {
            try {
                $immediateWait = [uint32]$waitMethod.Invoke(
                    $null,
                    [object[]]@($processHandle, [uint32]0)
                )
                if ($immediateWait -eq [uint32]0) {
                    $processKnownExited = $true
                }
                else {
                    if (-not [bool]$terminateProcessMethod.Invoke(
                            $null,
                            [object[]]@($processHandle, [uint32]125)
                        )) {
                        throw "TerminateProcess failed."
                    }
                    $processTerminatedByPayload = $true
                    $terminationExitCodeUsed = [uint32]125
                    $cleanupWait = [uint32]$waitMethod.Invoke(
                        $null,
                        [object[]]@($processHandle, [uint32]5000)
                    )
                    if ($cleanupWait -ne [uint32]0) {
                        throw "Terminated process did not reach a signaled state."
                    }
                    $processKnownExited = $true
                }
            }
            catch {
                $cleanupError = $_.Exception.Message
            }
        }
        if ($processCreated -and -not $processKnownExited) {
            [Environment]::Exit(125)
        }
        try {
            Assert-OnlyPayloadInFrozenJob
        }
        catch {
            $containmentFailure = $true
            if ($null -eq $cleanupError) {
                $cleanupError = $_.Exception.Message
            }
        }
        if ($null -ne $cleanupError) {
            throw "Native process containment could not be reconciled: $nativeError; $cleanupError"
        }
        if ($containmentFailure) {
            throw $nativeError
        }
        [ordered]@{
            status    = "DATA_INSUFFICIENT"
            command   = $FilePath
            arguments = $Arguments
            exit_code = $null
            stdout    = @()
            stderr    = @()
            stdout_bytes = if ($null -eq $stdoutMemory) {
                0
            }
            else {
                [long]$stdoutMemory.Length
            }
            stderr_bytes = if ($null -eq $stderrMemory) {
                0
            }
            else {
                [long]$stderrMemory.Length
            }
            terminated = $processTerminatedByPayload
            termination_exit_code = $terminationExitCodeUsed
            termination_reason = $terminationReason
            output_limit_scope = if ($terminationReason -ceq "OUTPUT_LIMIT") {
                $outputLimitScope
            }
            else {
                $null
            }
            retained_output_discarded = if ($null -ne $stdoutMemory -or
                $null -ne $stderrMemory) {
                (($null -ne $stdoutMemory -and $stdoutMemory.Length -gt 0) -or
                    ($null -ne $stderrMemory -and $stderrMemory.Length -gt 0))
            }
            else {
                $false
            }
            native_run_output_used_bytes = [long]$nativeOutputBudget.used
            error     = $nativeError
        }
    }
    finally {
        if ($stderrHandleReference) {
            try {
                $stderrClientHandle.DangerousRelease()
                $stderrHandleReference = $false
            }
            catch {}
        }
        if ($stdoutHandleReference) {
            try {
                $stdoutClientHandle.DangerousRelease()
                $stdoutHandleReference = $false
            }
            catch {}
        }
        if ($stdinHandleReference) {
            try {
                $stdinClientHandle.DangerousRelease()
                $stdinHandleReference = $false
            }
            catch {}
        }
        if ($null -ne $stderrPipe -and -not $stderrLocalClientDisposed) {
            try {
                $stderrPipe.DisposeLocalCopyOfClientHandle()
                $stderrLocalClientDisposed = $true
            }
            catch {}
        }
        if ($null -ne $stdoutPipe -and -not $stdoutLocalClientDisposed) {
            try {
                $stdoutPipe.DisposeLocalCopyOfClientHandle()
                $stdoutLocalClientDisposed = $true
            }
            catch {}
        }
        if ($null -ne $stdinPipe -and -not $stdinLocalClientDisposed) {
            try {
                $stdinPipe.DisposeLocalCopyOfClientHandle()
                $stdinLocalClientDisposed = $true
            }
            catch {}
        }
        if ($null -ne $stdoutMemory) {
            try { $stdoutMemory.Dispose() }
            catch {}
        }
        if ($null -ne $stderrMemory) {
            try { $stderrMemory.Dispose() }
            catch {}
        }
        if ($null -ne $stdinPipe) {
            try { $stdinPipe.Dispose() }
            catch {}
        }
        if ($null -ne $stdoutPipe) {
            try { $stdoutPipe.Dispose() }
            catch {}
        }
        if ($null -ne $stderrPipe) {
            try { $stderrPipe.Dispose() }
            catch {}
        }
        if ($threadHandle -ne [IntPtr]::Zero) {
            try {
                [void]$closeHandleMethod.Invoke(
                    $null,
                    [object[]]@($threadHandle)
                )
            }
            catch {}
        }
        if ($processHandle -ne [IntPtr]::Zero) {
            try {
                [void]$closeHandleMethod.Invoke(
                    $null,
                    [object[]]@($processHandle)
                )
            }
            catch {}
        }
        if ($attributeList -ne [IntPtr]::Zero) {
            if ($attributeListInitialized) {
                try {
                    [void]$deleteAttributeListMethod.Invoke(
                        $null,
                        [object[]]@($attributeList)
                    )
                }
                catch {}
            }
            try {
                [Runtime.InteropServices.Marshal]::FreeHGlobal($attributeList)
            }
            catch {}
        }
        if ($handleList -ne [IntPtr]::Zero) {
            try {
                [Runtime.InteropServices.Marshal]::FreeHGlobal($handleList)
            }
            catch {}
        }
        if ($startupInfo -ne [IntPtr]::Zero) {
            try {
                [Runtime.InteropServices.Marshal]::FreeHGlobal($startupInfo)
            }
            catch {}
        }
        if ($processInformation -ne [IntPtr]::Zero) {
            try {
                [Runtime.InteropServices.Marshal]::FreeHGlobal(
                    $processInformation
                )
            }
            catch {}
        }
    }
}

function Normalize-GuidText {
    param($Value)

    if ($null -eq $Value) {
        return ""
    }
    return ([string]$Value).Trim().Trim(
        [char[]]@("{", "}")
    ).ToLowerInvariant()
}

function Normalize-StrictGuidText {
    param($Value)

    if ($null -eq $Value) {
        return ""
    }
    $text = ([string]$Value).Trim()
    $guidPattern = "[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
    $match = [regex]::Match(
        $text,
        "(?i)^(?:\{(?<braced>" + $guidPattern + ")\}|" +
            "(?<bare>" + $guidPattern + "))$"
    )
    if (-not $match.Success) {
        return ""
    }
    $identifier = if ($match.Groups["braced"].Success) {
        $match.Groups["braced"].Value.ToLowerInvariant()
    }
    else {
        $match.Groups["bare"].Value.ToLowerInvariant()
    }
    if ($identifier -ceq "00000000-0000-0000-0000-000000000000") {
        return ""
    }
    return $identifier
}

function Normalize-BcdIdentifierText {
    param(
        $Value,
        [string[]]$AllowedAliases = @()
    )

    $guid = Normalize-StrictGuidText -Value $Value
    if (-not [string]::IsNullOrWhiteSpace($guid)) {
        return $guid
    }
    if ($null -eq $Value) {
        return ""
    }
    $text = ([string]$Value).Trim()
    foreach ($alias in $AllowedAliases) {
        if ([string]::Equals(
                $text,
                "{" + $alias + "}",
                [StringComparison]::OrdinalIgnoreCase
            )) {
            return $alias.ToLowerInvariant()
        }
    }
    return ""
}

function Normalize-Whitespace {
    param($Value)

    if ($null -eq $Value) {
        return ""
    }
    return [regex]::Replace(([string]$Value).Trim(), "\s+", " ")
}

function Add-CriticalFailure {
    param([Parameter(Mandatory = $true)][string]$Code)
    if (-not $result.critical_failures.Contains($Code)) {
        [void]$result.critical_failures.Add($Code)
    }
}

function Add-BlockingFinding {
    param([Parameter(Mandatory = $true)][string]$Code)
    if (-not $result.blocking_findings.Contains($Code)) {
        [void]$result.blocking_findings.Add($Code)
    }
}

function Test-HasText {
    param($Value)
    return $null -ne $Value -and
        -not [string]::IsNullOrWhiteSpace([string]$Value)
}

function Normalize-StateToken {
    param($Value)
    if ($null -eq $Value) {
        return ""
    }
    return [regex]::Replace(
        ([string]$Value).ToUpperInvariant(),
        "[^A-Z0-9]",
        ""
    )
}

function Get-NativeText {
    param($Capture)
    if ($null -eq $Capture -or $Capture.status -ne "OBSERVED") {
        return ""
    }
    return [string]::Join([Environment]::NewLine, @($Capture.stdout))
}

function Get-LabeledValue {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][string]$LabelPattern
    )
    $matches = [regex]::Matches(
        $Text,
        "(?im)^\s*(?:" + $LabelPattern + ")\s*:\s*(?<value>.*?)\s*$"
    )
    if ($matches.Count -ne 1) {
        return $null
    }
    return $matches[0].Groups["value"].Value.Trim()
}

function Get-BcdElementValue {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][string]$Element,
        [switch]$AllowMissing
    )

    $matches = [regex]::Matches(
        $Text,
        "(?im)^[ \t]*" + [regex]::Escape($Element) +
            "[ \t]+(?<value>\S.*?)[ \t]*\r?$"
    )
    if ($matches.Count -eq 0 -and $AllowMissing.IsPresent) {
        return $null
    }
    if ($matches.Count -ne 1) {
        throw "A required BCD element is missing or duplicated."
    }
    $value = $matches[0].Groups["value"].Value.Trim()
    if ([string]::IsNullOrWhiteSpace($value)) {
        throw "A required BCD element is empty."
    }
    return $value
}

function Get-SingularBcdGuidListElement {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][string]$Element
    )

    $lines = [regex]::Split($Text, "\r?\n")
    $lineIndexes = [Collections.Generic.List[int]]::new()
    $labelPattern = "(?i)^[ \t]*" + [regex]::Escape($Element) + "\b"
    for ($lineIndex = 0; $lineIndex -lt $lines.Count; $lineIndex++) {
        if ([regex]::IsMatch($lines[$lineIndex], $labelPattern)) {
            [void]$lineIndexes.Add($lineIndex)
        }
    }

    $assessment = [ordered]@{
        label_count           = $lineIndexes.Count
        valid                 = $false
        identifier            = ""
        continuation_detected = $false
    }
    if ($lineIndexes.Count -ne 1) {
        return [pscustomobject]$assessment
    }

    $elementLineIndex = $lineIndexes[0]
    $elementMatch = [regex]::Match(
        $lines[$elementLineIndex],
        "(?i)^(?<indent>[ \t]*)" + [regex]::Escape($Element) +
            "[ \t]+\{(?<id>[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}" +
            "[0-9a-f]{12})\}[ \t]*$"
    )
    if (-not $elementMatch.Success -or
        $elementMatch.Groups["id"].Value -ceq
            "00000000-0000-0000-0000-000000000000") {
        return [pscustomobject]$assessment
    }

    $elementIndent = $elementMatch.Groups["indent"].Value
    for ($followingIndex = $elementLineIndex + 1;
        $followingIndex -lt $lines.Count;
        $followingIndex++) {
        $followingLine = $lines[$followingIndex]
        if ([string]::IsNullOrWhiteSpace($followingLine)) {
            continue
        }
        $nextElementPattern = "^" + [regex]::Escape($elementIndent) +
            "[A-Za-z][A-Za-z0-9_:-]*[ \t]+\S"
        if (-not [regex]::IsMatch($followingLine, $nextElementPattern)) {
            $assessment.continuation_detected = $true
            return [pscustomobject]$assessment
        }
        break
    }

    $assessment.valid = $true
    $assessment.identifier =
        $elementMatch.Groups["id"].Value.ToLowerInvariant()
    return [pscustomobject]$assessment
}

function Assert-BcdObjectHeader {
    param(
        [Parameter(Mandatory = $true)][string]$Text,
        [Parameter(Mandatory = $true)][string]$ExpectedHeader
    )

    $matches = [regex]::Matches(
        $Text,
        "(?im)^[ \t]*" + [regex]::Escape($ExpectedHeader) +
            "[ \t]*\r?$"
    )
    if ($matches.Count -ne 1) {
        throw "A BCD object header is missing or duplicated."
    }
}

function Get-VolumeDosDeviceName {
    param([Parameter(Mandatory = $true)][string]$UniqueId)

    $match = [regex]::Match(
        $UniqueId,
        "(?i)^\\\\\?\\(?<name>Volume\{[0-9a-f]{8}-" +
            "(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\})\\$"
    )
    if (-not $match.Success) {
        throw "A volume identity is not a canonical volume-GUID path."
    }
    return $match.Groups["name"].Value
}

function Get-DosDeviceTarget {
    param([Parameter(Mandatory = $true)][string]$Name)

    if (-not [regex]::IsMatch(
            $Name,
            "(?i)^(?:C:|Volume\{[0-9a-f]{8}-" +
                "(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\})$"
        )) {
        throw "A DOS-device query name is outside the frozen grammar."
    }
    $capacity = 32768
    $buffer = [Runtime.InteropServices.Marshal]::AllocHGlobal($capacity * 2)
    try {
        $arguments = [object[]]@($Name, $buffer, [uint32]$capacity)
        $length = [uint32]$jobInteropType.GetMethod(
            "QueryDosDeviceW"
        ).Invoke($null, $arguments)
        if ($length -eq 0 -or $length -ge $capacity) {
            throw "A DOS-device target could not be read completely."
        }
        $raw = [Runtime.InteropServices.Marshal]::PtrToStringUni(
            $buffer,
            [int]$length
        )
        $targets = @(
            $raw.Split(
                [char[]]@([char]0),
                [StringSplitOptions]::RemoveEmptyEntries
            )
        )
        if ($targets.Count -ne 1 -or
            -not [regex]::IsMatch(
                $targets[0],
                "^\\Device\\HarddiskVolume[1-9][0-9]*$"
            )) {
            throw "A DOS-device name did not resolve to one disk-volume target."
        }
        return $targets[0]
    }
    finally {
        [Runtime.InteropServices.Marshal]::FreeHGlobal($buffer)
    }
}

function Test-BcdPartitionBinding {
    param(
        $Value,
        [Parameter(Mandatory = $true)][string]$DeviceTarget,
        [string]$DriveLetter = ""
    )

    if (-not (Test-HasText $Value)) {
        return $false
    }
    $accepted = @("partition=" + $DeviceTarget)
    if (-not [string]::IsNullOrWhiteSpace($DriveLetter)) {
        $accepted += "partition=" + $DriveLetter
    }
    foreach ($candidate in $accepted) {
        if ([string]::Equals(
                [string]$Value,
                $candidate,
                [StringComparison]::OrdinalIgnoreCase
            )) {
            return $true
        }
    }
    return $false
}

function Get-BcdRecoveryRamdiskOptionsIdentifier {
    param(
        $Value,
        [Parameter(Mandatory = $true)][string]$DeviceTarget
    )

    if (-not (Test-HasText $Value)) {
        return ""
    }
    $pattern = "(?i)^ramdisk=\[" + [regex]::Escape($DeviceTarget) +
        "\]\\Recovery\\WindowsRE\\Winre\.wim," +
        "\{(?<options>ramdiskoptions|[0-9a-f]{8}-" +
        "(?:[0-9a-f]{4}-){3}[0-9a-f]{12})\}$"
    $match = [regex]::Match(([string]$Value).Trim(), $pattern)
    if (-not $match.Success) {
        return ""
    }
    $options = $match.Groups["options"].Value.ToLowerInvariant()
    if ($options -notin @(
            "ramdiskoptions",
            "ae5534e0-a924-466c-b836-758539a3ee3a"
        )) {
        return ""
    }
    return "ae5534e0-a924-466c-b836-758539a3ee3a"
}

function Test-NativeOutputPresent {
    param($Capture)
    return $null -ne $Capture -and
        $Capture.status -eq "OBSERVED" -and
        -not [string]::IsNullOrWhiteSpace((Get-NativeText -Capture $Capture))
}

function Add-BaselineFailure {
    param([Parameter(Mandatory = $true)][string]$Code)
    if (-not $result.baseline_failures.Contains($Code)) {
        [void]$result.baseline_failures.Add($Code)
    }
}

try {
    if ($identity.IsSystem -or -not $isAdmin -or
        $identity.User.Value -cne $expectedUserSid) {
        throw "Payload requires the expected elevated, non-SYSTEM user identity."
    }

    $systemDirectory = [Environment]::SystemDirectory
    if (-not $systemDirectory.Equals(
            $expected.system_directory,
            [StringComparison]::OrdinalIgnoreCase
        )) {
        throw "Trusted System32 path does not match the frozen host baseline."
    }
    $windowsDirectory = [IO.Directory]::GetParent($systemDirectory).FullName
    $powerShellHome = [IO.Path]::Combine(
        $systemDirectory, "WindowsPowerShell", "v1.0"
    )
    $moduleRoot = [IO.Path]::Combine($powerShellHome, "Modules")
    if (-not [Environment]::CurrentDirectory.Equals(
            $systemDirectory,
            [StringComparison]::OrdinalIgnoreCase
        )) {
        throw "Elevated working directory is not trusted System32."
    }
    $expectedPath = [string]::Join(
        ";",
        @(
            $systemDirectory,
            [IO.Path]::Combine($systemDirectory, "Wbem"),
            $powerShellHome,
            $windowsDirectory
        )
    )
    $machineModuleRoot = "C:\Program Files\WindowsPowerShell\Modules"
    $startupModulePaths = @(
        $moduleRoot,
        [string]::Join(";", @($machineModuleRoot, $moduleRoot))
    )
    $allowedEnvironmentNames = [Collections.Generic.HashSet[string]]::new(
        [StringComparer]::OrdinalIgnoreCase
    )
    foreach ($allowedEnvironmentName in @(
            "SystemRoot", "WINDIR", "SystemDrive", "USERPROFILE", "COMSPEC",
            "PATH", "PSModulePath", "PathEXT", "PSExecutionPolicyPreference"
        )) {
        [void]$allowedEnvironmentNames.Add($allowedEnvironmentName)
    }
    if (-not $env:SystemRoot.Equals(
            $windowsDirectory,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $env:WINDIR.Equals(
            $windowsDirectory,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        $env:SystemDrive -cne "C:" -or
        -not $env:USERPROFILE.Equals(
            "C:\Users\Michael",
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $env:COMSPEC.Equals(
            [IO.Path]::Combine($systemDirectory, "cmd.exe"),
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not $env:PATH.Equals(
            $expectedPath,
            [StringComparison]::OrdinalIgnoreCase
        ) -or
        -not ($startupModulePaths -contains $env:PSModulePath) -or
        $env:PathEXT -cne ".CPL" -or
        $env:PSExecutionPolicyPreference -cne "Bypass") {
        throw "Elevated startup environment does not match its frozen allowlist."
    }
    $startupEnvironment = [Environment]::GetEnvironmentVariables(
        [EnvironmentVariableTarget]::Process
    )
    if ($startupEnvironment.Count -ne $allowedEnvironmentNames.Count) {
        throw "Elevated startup environment contains an unexpected name count."
    }
    foreach ($environmentEntry in $startupEnvironment.GetEnumerator()) {
        $environmentName = [string]$environmentEntry.Key
        if (-not $allowedEnvironmentNames.Contains($environmentName)) {
            throw "Elevated startup environment contains an unallowlisted name."
        }
        if ($environmentName -match
                "^(?i:COR_|CORECLR_|COMPLUS_|DOTNET_|APPDOMAIN_)" -or
            $environmentName -match "^(?i:DEVPATH|CORPATH|__COMPAT_LAYER)$") {
            throw "Elevated startup contains a forbidden managed-code activation variable."
        }
    }

    if ([IntPtr]::Size -ne 8) {
        throw "Frozen kill-on-close job layout requires a 64-bit process."
    }
    $jobInteropType = New-JobInteropType
    $createJobMethod = $jobInteropType.GetMethod("CreateJobObjectW")
    $setJobMethod = $jobInteropType.GetMethod("SetInformationJobObject")
    $assignJobMethod = $jobInteropType.GetMethod("AssignProcessToJobObject")
    $jobHandle = [IntPtr]$createJobMethod.Invoke(
        $null,
        [object[]]@([IntPtr]::Zero, $null)
    )
    if ($jobHandle -eq [IntPtr]::Zero) {
        throw "Could not create the frozen kill-on-close job."
    }
    $jobInformation = [Runtime.InteropServices.Marshal]::AllocHGlobal(144)
    try {
        for ($offset = 0; $offset -lt 144; $offset += 4) {
            [Runtime.InteropServices.Marshal]::WriteInt32(
                $jobInformation,
                $offset,
                0
            )
        }
        [Runtime.InteropServices.Marshal]::WriteInt32(
            $jobInformation,
            16,
            0x00002000
        )
        $jobConfigured = [bool]$setJobMethod.Invoke(
            $null,
            [object[]]@($jobHandle, 9, $jobInformation, [uint32]144)
        )
        if (-not $jobConfigured) {
            throw "Could not configure kill-on-close for the frozen job."
        }
    }
    finally {
        [Runtime.InteropServices.Marshal]::FreeHGlobal($jobInformation)
    }
    $currentProcess = [Diagnostics.Process]::GetCurrentProcess()
    try {
        $jobAssigned = [bool]$assignJobMethod.Invoke(
            $null,
            [object[]]@($jobHandle, $currentProcess.Handle)
        )
        if (-not $jobAssigned -or
            -not (Test-ProcessInFrozenJob -ProcessHandle $currentProcess.Handle)) {
            throw "Elevated payload is not contained by the frozen job."
        }
    }
    finally {
        $currentProcess.Dispose()
    }

    $exitMethod = [Environment].GetMethod("Exit", [type[]]@([int]))
    $timerState = [Linq.Expressions.Expression]::Parameter([object], "state")
    $exitCall = [Linq.Expressions.Expression]::Call(
        $exitMethod,
        [Linq.Expressions.Expression]::Constant(124)
    )
    $deadlineCallback = [Linq.Expressions.Expression]::Lambda(
        [Threading.TimerCallback],
        $exitCall,
        [Linq.Expressions.ParameterExpression[]]@($timerState)
    ).Compile()
    $deadlineTimer = [Threading.Timer]::new(
        $deadlineCallback,
        $null,
        $deadlineMilliseconds,
        [Threading.Timeout]::Infinite
    )

    $pipe = [IO.Pipes.NamedPipeClientStream]::new(
        ".",
        $pipeName,
        [IO.Pipes.PipeDirection]::Out,
        [IO.Pipes.PipeOptions]::None
    )
    $pipe.Connect(60000)
    $writer = [IO.StreamWriter]::new(
        $pipe,
        [Text.UTF8Encoding]::new($false),
        4096,
        $true
    )

    $env:PSModulePath = $moduleRoot
    $env:PATH = [string]::Join(
        ";",
        @(
            $systemDirectory,
            [IO.Path]::Combine($systemDirectory, "Wbem"),
            $powerShellHome,
            $windowsDirectory
        )
    )
    $PSModuleAutoLoadingPreference = "None"
    $baseManifests = @(
        [IO.Path]::Combine(
            $moduleRoot,
            "Microsoft.PowerShell.Utility",
            "Microsoft.PowerShell.Utility.psd1"
        ),
        [IO.Path]::Combine(
            $moduleRoot,
            "Microsoft.PowerShell.Management",
            "Microsoft.PowerShell.Management.psd1"
        )
    )
    foreach ($manifest in $baseManifests) {
        if (-not [IO.File]::Exists($manifest)) {
            throw "Required trusted base module manifest is missing."
        }
        Microsoft.PowerShell.Core\Import-Module -Name $manifest -Force -ErrorAction Stop
    }

    $PSModuleAutoLoadingPreference = "All"
    $queryManifests = @(
        [IO.Path]::Combine($moduleRoot, "Storage", "Storage.psd1"),
        [IO.Path]::Combine($moduleRoot, "BitLocker", "BitLocker.psd1"),
        [IO.Path]::Combine($moduleRoot, "CimCmdlets", "CimCmdlets.psd1")
    )
    foreach ($manifest in $queryManifests) {
        if (-not [IO.File]::Exists($manifest)) {
            throw "Required trusted query module manifest is missing."
        }
        Microsoft.PowerShell.Core\Import-Module -Name $manifest -Force -ErrorAction Stop
    }
    $PSModuleAutoLoadingPreference = "None"

    $commandNames = @(
        "Storage\Get-Disk",
        "Storage\Get-PhysicalDisk",
        "Storage\Get-StorageReliabilityCounter",
        "Storage\Get-Partition",
        "Storage\Get-Volume",
        "Storage\Get-PartitionSupportedSize",
        "BitLocker\Get-BitLockerVolume",
        "CimCmdlets\Get-CimInstance",
        "Microsoft.PowerShell.Utility\ConvertTo-Json",
        "Microsoft.PowerShell.Utility\Select-Object",
        "Microsoft.PowerShell.Utility\Sort-Object"
    )
    $resolvedCommands = [Collections.Generic.List[object]]::new()
    foreach ($commandName in $commandNames) {
        $commands = @(
            Microsoft.PowerShell.Core\Get-Command -Name $commandName -ErrorAction Stop
        )
        if ($commands.Count -ne 1 -or $null -eq $commands[0].Module -or
            [string]::IsNullOrWhiteSpace($commands[0].Module.Path) -or
            -not $commands[0].Module.Path.StartsWith(
                $windowsDirectory + "\",
                [StringComparison]::OrdinalIgnoreCase
            )) {
            throw "A query command did not resolve to one trusted Windows module."
        }
        [void]$resolvedCommands.Add([ordered]@{
            name        = $commandName
            module_name = $commands[0].ModuleName
            module_path = $commands[0].Module.Path
        })
    }

    $result.trusted_runtime = [ordered]@{
        system_directory  = $systemDirectory
        powershell_home   = $powerShellHome
        module_root       = $moduleRoot
        working_directory = [Environment]::CurrentDirectory
        commands          = $resolvedCommands
        deadline_ms       = $deadlineMilliseconds
        native_timeout_ms = 30000
        native_drain_ms   = 5000
        native_command_output_limit_bytes = 65536
        native_run_output_limit_bytes = $nativeOutputBudget.limit
        startup_environment = "PARENT_ALLOWLIST_AND_CHILD_VERIFIED"
        process_job       = [ordered]@{
            configured          = $true
            current_process_in_job = $true
            limit               = "KILL_ON_JOB_CLOSE"
            handle_lifetime     = "PROCESS_EXIT"
            accounting_capacity = 64
            native_creation     = "CREATE_SUSPENDED_THEN_VERIFY_JOB"
            inherited_handles   = "STDIN_STDOUT_STDERR_ONLY"
            breakaway_requested = $false
        }
    }
    $result.status = "QUERY_PENDING"
    Write-AuthenticatedFrame -Type "CHILD_STARTED" -Payload ([ordered]@{
        observed_at             = ([DateTimeOffset]::Now.ToString("o"))
        process_id              = $result.identity.process_id
        user_sid                = $result.identity.sid
        payload_template_sha256 = $payloadTemplateSha256
        authorization_sha256    = $authorizationSha256
        trusted_runtime         = $result.trusted_runtime
    })

    $result.query_started_at = [DateTimeOffset]::Now.ToString("o")
    Write-AuthenticatedFrame -Type "QUERY_STARTING" -Payload ([ordered]@{
        query_started_at = $result.query_started_at
        first_query      = "Storage\Get-Disk -Number 0"
        authorized_scope = "exact Disk 0 and C:"
    })

    $result.disk0 = Capture-ReadOnly {
        @(Storage\Get-Disk -Number 0 |
            Microsoft.PowerShell.Utility\Select-Object Number, FriendlyName,
            SerialNumber, UniqueId, Guid, Path, Location, BusType, MediaType,
            PartitionStyle, Size, LargestFreeExtent, IsBoot, IsSystem,
            IsOffline, IsReadOnly, IsClustered, OperationalStatus, HealthStatus)
    }
    $result.partitions = Capture-ReadOnly {
        @(Storage\Get-Partition -DiskNumber 0 |
            Microsoft.PowerShell.Utility\Sort-Object PartitionNumber |
            Microsoft.PowerShell.Utility\Select-Object DiskNumber,
            PartitionNumber, DriveLetter, Type, GptType, Guid, Offset, Size,
            IsBoot, IsSystem, IsHidden, IsReadOnly, IsOffline,
            NoDefaultDriveLetter, AccessPaths)
    }
    $result.c_partition = Capture-ReadOnly {
        @(Storage\Get-Partition -DriveLetter C |
            Microsoft.PowerShell.Utility\Select-Object DiskNumber,
            PartitionNumber, DriveLetter, Type, GptType, Guid, Offset, Size,
            IsBoot, IsSystem, IsHidden, IsReadOnly, IsOffline,
            NoDefaultDriveLetter, AccessPaths)
    }
    $result.c_volume = Capture-ReadOnly {
        $volume = Storage\Get-Volume -DriveLetter C
        $cim = CimCmdlets\Get-CimInstance Win32_Volume -Filter "DriveLetter='C:'"
        [ordered]@{
            drive_letter        = $volume.DriveLetter
            label               = $volume.FileSystemLabel
            filesystem          = [string]$volume.FileSystemType
            drive_type          = [string]$volume.DriveType
            path                = $volume.Path
            unique_id           = $volume.UniqueId
            size                = $volume.Size
            size_remaining      = $volume.SizeRemaining
            allocation_unit     = $volume.AllocationUnitSize
            health_status       = [string]$volume.HealthStatus
            operational_status  = @($volume.OperationalStatus)
            boot_volume         = $cim.BootVolume
            system_volume       = $cim.SystemVolume
            pagefile_present    = $cim.PageFilePresent
            dirty_bit_cim       = $cim.DirtyBitSet
            supports_disk_quota = $cim.SupportsDiskQuotas
            quotas_enabled      = $cim.QuotasEnabled
        }
    }
    $result.physical_disk0 = Capture-ReadOnly {
        @(Storage\Get-PhysicalDisk -DeviceNumber 0 |
            Microsoft.PowerShell.Utility\Select-Object DeviceId, DeviceNumber,
            FriendlyName, SerialNumber, UniqueId, BusType, MediaType, CanPool,
            CannotPoolReason, OperationalStatus, HealthStatus, Size,
            AllocatedSize)
    }

    foreach ($captureName in @(
            "disk0", "partitions", "c_partition", "c_volume", "physical_disk0"
        )) {
        $capture = $result[$captureName]
        if ($capture.status -ne "OBSERVED") {
            Add-CriticalFailure -Code ("MISSING_" + $captureName.ToUpperInvariant())
        }
    }

    if ($result.disk0.status -eq "OBSERVED" -and
        @($result.disk0.value).Count -eq 1) {
        $disk = @($result.disk0.value)[0]
        if ([int]$disk.Number -ne $expected.disk.number -or
            ([string]$disk.SerialNumber).Trim() -cne $expected.disk.serial_number -or
            (Normalize-Whitespace $disk.UniqueId) -cne
                $expected.disk.unique_id_normalized -or
            (Normalize-GuidText $disk.Guid) -cne $expected.disk.guid -or
            [uint64]$disk.Size -ne $expected.disk.size -or
            [uint64]$disk.LargestFreeExtent -ne
                $expected.disk.largest_free_extent -or
            ([string]$disk.PartitionStyle) -cne "GPT" -or
            -not [bool]$disk.IsBoot -or -not [bool]$disk.IsSystem -or
            [bool]$disk.IsOffline -or [bool]$disk.IsReadOnly) {
            Add-BaselineFailure -Code "DISK0_IDENTITY_OR_LAYOUT_DRIFT"
        }
    }
    else {
        Add-CriticalFailure -Code "DISK0_CARDINALITY_NOT_ONE"
    }

    if ($result.c_partition.status -eq "OBSERVED" -and
        @($result.c_partition.value).Count -eq 1) {
        $cPartition = @($result.c_partition.value)[0]
        if ([int]$cPartition.DiskNumber -ne $expected.c_partition.disk_number -or
            [int]$cPartition.PartitionNumber -ne
                $expected.c_partition.partition_number -or
            (Normalize-GuidText $cPartition.Guid) -cne $expected.c_partition.guid -or
            [uint64]$cPartition.Offset -ne $expected.c_partition.offset -or
            [uint64]$cPartition.Size -ne $expected.c_partition.size) {
            Add-BaselineFailure -Code "C_PARTITION_IDENTITY_OR_LAYOUT_DRIFT"
        }
    }
    else {
        Add-CriticalFailure -Code "C_PARTITION_CARDINALITY_NOT_ONE"
    }

    if ($result.c_volume.status -eq "OBSERVED" -and
        @($result.c_volume.value).Count -eq 1) {
        $cVolume = @($result.c_volume.value)[0]
        if ([string]$cVolume.drive_letter -cne "C" -or
            -not ([string]$cVolume.filesystem).Equals(
                "NTFS",
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            -not ([string]$cVolume.drive_type).Equals(
                "Fixed",
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            -not ([string]$cVolume.unique_id).Equals(
                $expected.c_volume_unique_id,
                [StringComparison]::OrdinalIgnoreCase
            )) {
            Add-BaselineFailure -Code "C_VOLUME_IDENTITY_OR_FILESYSTEM_DRIFT"
        }
    }
    else {
        Add-CriticalFailure -Code "C_VOLUME_CARDINALITY_NOT_ONE"
    }

    if ($result.partitions.status -eq "OBSERVED" -and
        @($result.partitions.value).Count -eq $expected.partitions.Count) {
        foreach ($expectedPartition in $expected.partitions) {
            $matches = @()
            foreach ($observedPartition in $result.partitions.value) {
                if ([int]$observedPartition.PartitionNumber -eq
                    $expectedPartition.number) {
                    $matches += $observedPartition
                }
            }
            if ($matches.Count -ne 1 -or
                (Normalize-GuidText $matches[0].Guid) -cne
                    $expectedPartition.guid -or
                (Normalize-GuidText $matches[0].GptType) -cne
                    $expectedPartition.gpt_type -or
                [uint64]$matches[0].Offset -ne $expectedPartition.offset -or
                [uint64]$matches[0].Size -ne $expectedPartition.size) {
                Add-BaselineFailure -Code (
                    "PARTITION_" + $expectedPartition.number + "_DRIFT"
                )
            }
        }
    }
    else {
        Add-BaselineFailure -Code "DISK0_PARTITION_CARDINALITY_DRIFT"
    }

    if ($result.physical_disk0.status -eq "OBSERVED" -and
        @($result.physical_disk0.value).Count -eq 1) {
        $physicalDisk = @($result.physical_disk0.value)[0]
        if (([string]$physicalDisk.SerialNumber).Trim() -cne
                $expected.disk.serial_number -or
            [uint64]$physicalDisk.Size -ne $expected.disk.size) {
            Add-BaselineFailure -Code "PHYSICAL_DISK0_IDENTITY_DRIFT"
        }
    }
    else {
        Add-CriticalFailure -Code "PHYSICAL_DISK0_CARDINALITY_NOT_ONE"
    }

    if ($result.baseline_failures.Count -eq 0 -and
        $result.critical_failures.Count -eq 0) {
        $result.efi_volume = Capture-ReadOnly {
            $partition = @(
                Storage\Get-Partition -DiskNumber 0 -PartitionNumber 1
            )
            if ($partition.Count -ne 1) {
                throw "EFI partition lookup was not singleton."
            }
            $volume = @(Storage\Get-Volume -Partition $partition[0])
            if ($volume.Count -ne 1) {
                throw "EFI volume lookup was not singleton."
            }
            [ordered]@{
                disk_number       = $partition[0].DiskNumber
                partition_number  = $partition[0].PartitionNumber
                partition_guid    = $partition[0].Guid
                partition_offset  = $partition[0].Offset
                partition_size    = $partition[0].Size
                access_paths      = @($partition[0].AccessPaths)
                drive_letter      = $volume[0].DriveLetter
                filesystem        = [string]$volume[0].FileSystemType
                path              = $volume[0].Path
                unique_id         = $volume[0].UniqueId
                volume_size       = $volume[0].Size
                size_remaining    = $volume[0].SizeRemaining
                health_status     = [string]$volume[0].HealthStatus
                operational_status = @($volume[0].OperationalStatus)
            }
        }
        $result.recovery_volume = Capture-ReadOnly {
            $partition = @(
                Storage\Get-Partition -DiskNumber 0 -PartitionNumber 4
            )
            if ($partition.Count -ne 1) {
                throw "Recovery partition lookup was not singleton."
            }
            $volume = @(Storage\Get-Volume -Partition $partition[0])
            if ($volume.Count -ne 1) {
                throw "Recovery volume lookup was not singleton."
            }
            [ordered]@{
                disk_number       = $partition[0].DiskNumber
                partition_number  = $partition[0].PartitionNumber
                partition_guid    = $partition[0].Guid
                partition_offset  = $partition[0].Offset
                partition_size    = $partition[0].Size
                access_paths      = @($partition[0].AccessPaths)
                drive_letter      = $volume[0].DriveLetter
                filesystem        = [string]$volume[0].FileSystemType
                path              = $volume[0].Path
                unique_id         = $volume[0].UniqueId
                volume_size       = $volume[0].Size
                size_remaining    = $volume[0].SizeRemaining
                health_status     = [string]$volume[0].HealthStatus
                operational_status = @($volume[0].OperationalStatus)
            }
        }
        if ($result.efi_volume.status -ne "OBSERVED" -or
            @($result.efi_volume.value).Count -ne 1) {
            Add-CriticalFailure -Code "EFI_VOLUME_NOT_SINGLETON"
        }
        if ($result.recovery_volume.status -ne "OBSERVED" -or
            @($result.recovery_volume.value).Count -ne 1) {
            Add-CriticalFailure -Code "RECOVERY_VOLUME_NOT_SINGLETON"
        }

        $efiVolume = if ($result.efi_volume.status -eq "OBSERVED" -and
            @($result.efi_volume.value).Count -eq 1) {
            @($result.efi_volume.value)[0]
        }
        else {
            $null
        }
        $recoveryVolume = if (
            $result.recovery_volume.status -eq "OBSERVED" -and
            @($result.recovery_volume.value).Count -eq 1
        ) {
            @($result.recovery_volume.value)[0]
        }
        else {
            $null
        }
        if ($null -ne $efiVolume -and
            ([int]$efiVolume.disk_number -ne 0 -or
                [int]$efiVolume.partition_number -ne 1 -or
                (Normalize-GuidText $efiVolume.partition_guid) -cne
                    $expected.partitions[0].guid -or
                [uint64]$efiVolume.partition_offset -ne
                    $expected.partitions[0].offset -or
                [uint64]$efiVolume.partition_size -ne
                    $expected.partitions[0].size)) {
            Add-BaselineFailure -Code "EFI_PARTITION_VOLUME_BINDING_DRIFT"
        }
        if ($null -ne $efiVolume -and
            (-not ([string]$efiVolume.filesystem).Equals(
                    "FAT32",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or
                (Test-HasText $efiVolume.drive_letter) -or
                [uint64]$efiVolume.volume_size -eq 0 -or
                [uint64]$efiVolume.volume_size -gt
                    [uint64]$efiVolume.partition_size -or
                -not ([string]$efiVolume.path).Equals(
                    [string]$efiVolume.unique_id,
                    [StringComparison]::OrdinalIgnoreCase
                ))) {
            Add-CriticalFailure -Code "EFI_VOLUME_BINDING_MALFORMED"
        }
        if ($null -ne $recoveryVolume -and
            ([int]$recoveryVolume.disk_number -ne 0 -or
                [int]$recoveryVolume.partition_number -ne 4 -or
                (Normalize-GuidText $recoveryVolume.partition_guid) -cne
                    $expected.partitions[3].guid -or
                [uint64]$recoveryVolume.partition_offset -ne
                    $expected.partitions[3].offset -or
                [uint64]$recoveryVolume.partition_size -ne
                    $expected.partitions[3].size)) {
            Add-BaselineFailure -Code "RECOVERY_PARTITION_VOLUME_BINDING_DRIFT"
        }
        if ($null -ne $recoveryVolume -and
            (-not ([string]$recoveryVolume.filesystem).Equals(
                    "NTFS",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or
                (Test-HasText $recoveryVolume.drive_letter) -or
                [uint64]$recoveryVolume.volume_size -eq 0 -or
                [uint64]$recoveryVolume.volume_size -gt
                    [uint64]$recoveryVolume.partition_size -or
                -not ([string]$recoveryVolume.path).Equals(
                    [string]$recoveryVolume.unique_id,
                    [StringComparison]::OrdinalIgnoreCase
                ))) {
            Add-CriticalFailure -Code "RECOVERY_VOLUME_BINDING_MALFORMED"
        }

        if ($null -ne $efiVolume -and $null -ne $recoveryVolume) {
            $result.dos_device_bindings = Capture-ReadOnly {
                $cVolumeName = Get-VolumeDosDeviceName -UniqueId (
                    [string]$cVolume.unique_id
                )
                $efiVolumeName = Get-VolumeDosDeviceName -UniqueId (
                    [string]$efiVolume.unique_id
                )
                $recoveryVolumeName = Get-VolumeDosDeviceName -UniqueId (
                    [string]$recoveryVolume.unique_id
                )
                [ordered]@{
                    c_drive_name          = "C:"
                    c_drive_target        = Get-DosDeviceTarget -Name "C:"
                    c_volume_name         = $cVolumeName
                    c_volume_target       = Get-DosDeviceTarget -Name $cVolumeName
                    efi_volume_name       = $efiVolumeName
                    efi_volume_target     = Get-DosDeviceTarget -Name $efiVolumeName
                    recovery_volume_name  = $recoveryVolumeName
                    recovery_volume_target = Get-DosDeviceTarget -Name (
                        $recoveryVolumeName
                    )
                }
            }
        }
        else {
            $result.dos_device_bindings = [ordered]@{
                status = "DATA_INSUFFICIENT"
                value  = @()
                error  = "EFI or recovery volume metadata is unavailable."
            }
        }
        $dosBindings = $null
        if ($result.dos_device_bindings.status -ne "OBSERVED" -or
            @($result.dos_device_bindings.value).Count -ne 1) {
            Add-CriticalFailure -Code "DOS_DEVICE_BINDINGS_NOT_SINGLETON"
        }
        else {
            $dosBindings = @($result.dos_device_bindings.value)[0]
            $distinctTargets = [Collections.Generic.HashSet[string]]::new(
                [StringComparer]::OrdinalIgnoreCase
            )
            [void]$distinctTargets.Add($dosBindings.c_volume_target)
            [void]$distinctTargets.Add($dosBindings.efi_volume_target)
            [void]$distinctTargets.Add($dosBindings.recovery_volume_target)
            if (-not [string]::Equals(
                    $dosBindings.c_drive_target,
                    $dosBindings.c_volume_target,
                    [StringComparison]::OrdinalIgnoreCase
                ) -or $distinctTargets.Count -ne 3) {
                Add-CriticalFailure -Code "DOS_DEVICE_BINDINGS_INCONSISTENT"
            }
        }

        $diskHealth = Normalize-StateToken $disk.HealthStatus
        $diskOperational = @()
        foreach ($state in @($disk.OperationalStatus)) {
            $diskOperational += Normalize-StateToken $state
        }
        $physicalHealth = Normalize-StateToken $physicalDisk.HealthStatus
        $physicalOperational = @()
        foreach ($state in @($physicalDisk.OperationalStatus)) {
            $physicalOperational += Normalize-StateToken $state
        }
        $volumeHealth = Normalize-StateToken $cVolume.health_status
        $volumeOperational = @()
        foreach ($state in @($cVolume.operational_status)) {
            $volumeOperational += Normalize-StateToken $state
        }
        $result.health_assessment = [ordered]@{
            disk_health          = $diskHealth
            disk_operational     = $diskOperational
            physical_health      = $physicalHealth
            physical_operational = $physicalOperational
            volume_health        = $volumeHealth
            volume_operational   = $volumeOperational
        }
        if (-not (Test-HasText $diskHealth) -or
            $diskOperational.Count -eq 0 -or
            -not (Test-HasText $physicalHealth) -or
            $physicalOperational.Count -eq 0 -or
            -not (Test-HasText $volumeHealth) -or
            $volumeOperational.Count -eq 0) {
            Add-CriticalFailure -Code "STORAGE_HEALTH_FIELDS_MISSING"
        }
        elseif ($diskHealth -cne "HEALTHY" -or
            $diskOperational.Count -ne 1 -or
            $diskOperational[0] -cne "ONLINE" -or
            $physicalHealth -cne "HEALTHY" -or
            $physicalOperational.Count -ne 1 -or
            $physicalOperational[0] -cne "OK" -or
            $volumeHealth -cne "HEALTHY" -or
            $volumeOperational.Count -ne 1 -or
            $volumeOperational[0] -cne "OK") {
            Add-BlockingFinding -Code "STORAGE_OR_FILESYSTEM_NOT_HEALTHY"
        }

        $result.reliability = Capture-ReadOnly {
            @(Storage\Get-PhysicalDisk -DeviceNumber 0 |
                Storage\Get-StorageReliabilityCounter |
                Microsoft.PowerShell.Utility\Select-Object Temperature,
                TemperatureMax, Wear, ReadErrorsCorrected, ReadErrorsTotal,
                ReadErrorsUncorrected, WriteErrorsCorrected, WriteErrorsTotal,
                WriteErrorsUncorrected, PowerOnHours, StartStopCycleCount,
                LoadUnloadCycleCount)
        }
        if ($result.reliability.status -ne "OBSERVED" -or
            @($result.reliability.value).Count -ne 1) {
            Add-CriticalFailure -Code "STORAGE_RELIABILITY_NOT_SINGLETON"
        }
        else {
            $reliabilityValue = @($result.reliability.value)[0]
            $reliabilityFields = @(
                "Temperature", "TemperatureMax", "Wear",
                "ReadErrorsCorrected", "ReadErrorsTotal",
                "ReadErrorsUncorrected", "WriteErrorsCorrected",
                "WriteErrorsTotal", "WriteErrorsUncorrected", "PowerOnHours",
                "StartStopCycleCount", "LoadUnloadCycleCount"
            )
            $reliabilityObservedCount = 0
            foreach ($field in $reliabilityFields) {
                if ($null -ne $reliabilityValue.$field) {
                    $reliabilityObservedCount++
                }
            }
            if ($reliabilityObservedCount -eq 0) {
                Add-CriticalFailure -Code "STORAGE_RELIABILITY_FIELDS_EMPTY"
            }
            if ($null -eq $reliabilityValue.ReadErrorsUncorrected -or
                $null -eq $reliabilityValue.WriteErrorsUncorrected) {
                Add-CriticalFailure -Code (
                    "STORAGE_UNCORRECTED_ERROR_COUNTERS_MISSING"
                )
            }
            else {
                $readErrorsUncorrected = [uint64](
                    $reliabilityValue.ReadErrorsUncorrected
                )
                $writeErrorsUncorrected = [uint64](
                    $reliabilityValue.WriteErrorsUncorrected
                )
                if ($readErrorsUncorrected -gt 0 -or
                    $writeErrorsUncorrected -gt 0) {
                    Add-BlockingFinding -Code (
                        "STORAGE_UNCORRECTED_ERRORS_OBSERVED"
                    )
                }
            }
        }

        $result.supported_size = Capture-ReadOnly {
            $supported = Storage\Get-PartitionSupportedSize -DriveLetter C
            $current = (Storage\Get-Partition -DriveLetter C).Size
            [ordered]@{
                current_size       = $current
                size_min           = $supported.SizeMin
                size_max           = $supported.SizeMax
                maximum_shrink     = $current - $supported.SizeMin
                maximum_extend_now = $supported.SizeMax - $current
            }
        }

        $result.bitlocker = Capture-ReadOnly {
            @(BitLocker\Get-BitLockerVolume -MountPoint "C:" |
                Microsoft.PowerShell.Utility\Select-Object MountPoint,
                VolumeType, CapacityGB, VolumeStatus, EncryptionPercentage,
                ProtectionStatus, EncryptionMethod, LockStatus,
                AutoUnlockEnabled)
        }
        $result.encryptable = Capture-ReadOnly {
            @(CimCmdlets\Get-CimInstance -Namespace "root/CIMV2/Security/MicrosoftVolumeEncryption" -ClassName Win32_EncryptableVolume -Filter "DriveLetter='C:'" |
                Microsoft.PowerShell.Utility\Select-Object DeviceID,
                DriveLetter, PersistentVolumeID)
        }

        $native = [ordered]@{
            reagentc   = [IO.Path]::Combine($systemDirectory, "reagentc.exe")
            bcdedit    = [IO.Path]::Combine($systemDirectory, "bcdedit.exe")
            fsutil     = [IO.Path]::Combine($systemDirectory, "fsutil.exe")
            manage_bde = [IO.Path]::Combine($systemDirectory, "manage-bde.exe")
            vssadmin   = [IO.Path]::Combine($systemDirectory, "vssadmin.exe")
        }
        $result.recovery = Invoke-NativeReadOnly -FilePath $native.reagentc -Arguments @("/info")
        $result.bcd_bootmgr = Invoke-NativeReadOnly -FilePath $native.bcdedit -Arguments @("/enum", "{bootmgr}", "/v")
        $result.bcd_current = Invoke-NativeReadOnly -FilePath $native.bcdedit -Arguments @("/enum", "{current}", "/v")
        $result.dirty_bit = Invoke-NativeReadOnly -FilePath $native.fsutil -Arguments @("dirty", "query", "C:")
        $result.manage_bde = Invoke-NativeReadOnly -FilePath $native.manage_bde -Arguments @("-status", "C:")
        $result.vss_storage = Invoke-NativeReadOnly -FilePath $native.vssadmin -Arguments @("list", "shadowstorage", "/for=C:")
        $result.vss_shadows = Invoke-NativeReadOnly -FilePath $native.vssadmin -Arguments @("list", "shadows", "/for=C:")

        $recoveryText = Get-NativeText -Capture $result.recovery
        $recoveryStatus = Get-LabeledValue -Text $recoveryText -LabelPattern "Windows RE status"
        $recoveryLocation = Get-LabeledValue -Text $recoveryText -LabelPattern "Windows RE location"
        $recoveryBcdId = Get-LabeledValue -Text $recoveryText -LabelPattern "Boot Configuration Data \(BCD\) identifier"
        $recoveryBcdNormalized = Normalize-StrictGuidText $recoveryBcdId
        $currentRecoveryId = $null
        if ($result.bcd_current.status -eq "OBSERVED") {
            $currentText = [string]::Join(
                [Environment]::NewLine,
                $result.bcd_current.stdout
            )
            $recoverySequenceAssessment =
                Get-SingularBcdGuidListElement `
                    -Text $currentText `
                    -Element "recoverysequence"
            if ($recoverySequenceAssessment.valid) {
                $currentRecoveryId =
                    $recoverySequenceAssessment.identifier
            }
            elseif ($recoverySequenceAssessment.label_count -gt 0) {
                Add-CriticalFailure -Code "RECOVERYSEQUENCE_PARSE_FAILED"
            }
        }
        $recoveryReferenceId = $null
        $bcdReferences = [Collections.Generic.List[object]]::new()
        if ((Normalize-StateToken $recoveryStatus) -ceq "ENABLED") {
            $reagentIdentifierValid = [regex]::IsMatch(
                $recoveryBcdNormalized,
                "^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$"
            ) -and $recoveryBcdNormalized -cne
                "00000000-0000-0000-0000-000000000000"
            if ($reagentIdentifierValid -and
                (Test-HasText $currentRecoveryId) -and
                $currentRecoveryId -ceq $recoveryBcdNormalized) {
                $recoveryReferenceId = $recoveryBcdNormalized
            }
            else {
                Add-CriticalFailure -Code (
                    "WINRE_RECOVERY_IDENTIFIER_NOT_SINGULAR_OR_EQUAL"
                )
            }
        }
        if ($null -ne $recoveryReferenceId) {
            $referenceResult = Invoke-NativeReadOnly `
                -FilePath $native.bcdedit `
                -Arguments @("/enum", "{$recoveryReferenceId}", "/v")
            [void]$bcdReferences.Add([ordered]@{
                identifier = $recoveryReferenceId
                query      = $referenceResult
            })
            if ($referenceResult.status -ne "OBSERVED") {
                Add-CriticalFailure -Code "RECOVERY_BCD_QUERY_FAILED"
            }
        }
        $result.bcd_references = @($bcdReferences)

        if ($result.supported_size.status -ne "OBSERVED" -or
            @($result.supported_size.value).Count -ne 1) {
            Add-CriticalFailure -Code "SUPPORTED_SIZE_NOT_SINGLETON"
        }
        else {
            $sizeEvidence = @($result.supported_size.value)[0]
            $currentSize = [uint64]$sizeEvidence.current_size
            $sizeMin = [uint64]$sizeEvidence.size_min
            $sizeMax = [uint64]$sizeEvidence.size_max
            if ($currentSize -ne $expected.c_partition.size -or
                $sizeMin -le 0 -or $sizeMin -gt $currentSize -or
                $sizeMax -lt $currentSize -or
                ($expected.disk.largest_free_extent -eq 0 -and
                    $sizeMax -ne $currentSize) -or
                [uint64]$sizeEvidence.maximum_shrink -ne
                    ($currentSize - $sizeMin) -or
                [uint64]$sizeEvidence.maximum_extend_now -ne
                    ($sizeMax - $currentSize)) {
                Add-CriticalFailure -Code "SUPPORTED_SIZE_INCONSISTENT"
            }
            elseif ([uint64]$sizeEvidence.maximum_shrink -eq 0) {
                Add-BlockingFinding -Code "NO_CURRENTLY_SUPPORTED_SHRINK"
            }
        }

        foreach ($nativeName in @(
            "recovery", "bcd_bootmgr", "bcd_current", "dirty_bit",
            "vss_storage", "vss_shadows"
            )) {
            if (-not (Test-NativeOutputPresent $result[$nativeName])) {
                Add-CriticalFailure -Code ("FAILED_" + $nativeName.ToUpperInvariant())
            }
        }

        $bitLockerParsed = $null
        if ($result.bitlocker.status -eq "OBSERVED" -and
            @($result.bitlocker.value).Count -eq 1) {
            $bitLockerValue = @($result.bitlocker.value)[0]
            $bitLockerPercentage = $null
            try {
                if ($null -eq $bitLockerValue.EncryptionPercentage) {
                    throw "Missing encryption percentage."
                }
                $bitLockerPercentage = [double]$bitLockerValue.EncryptionPercentage
            }
            catch {
            }
            $bitLockerCapacity = [double]$bitLockerValue.CapacityGB
            $expectedCapacity = [double]$expected.c_partition.size / 1GB
            if ((Normalize-StateToken $bitLockerValue.MountPoint) -eq "C" -and
                (Normalize-StateToken $bitLockerValue.VolumeType) -in @(
                    "OPERATINGSYSTEM",
                    "OPERATINGSYSTEMVOLUME"
                ) -and
                (Test-HasText $bitLockerValue.VolumeStatus) -and
                $null -ne $bitLockerPercentage -and
                $bitLockerPercentage -ge 0 -and
                $bitLockerPercentage -le 100 -and
                (Test-HasText $bitLockerValue.ProtectionStatus) -and
                (Test-HasText $bitLockerValue.EncryptionMethod) -and
                (Test-HasText $bitLockerValue.LockStatus) -and
                $bitLockerCapacity -gt 0 -and
                [Math]::Abs($bitLockerCapacity - $expectedCapacity) -le 1.0) {
                $bitLockerParsed = [ordered]@{
                    source             = "Get-BitLockerVolume"
                    conversion         = Normalize-StateToken $bitLockerValue.VolumeStatus
                    percentage         = $bitLockerPercentage
                    protection         = Normalize-StateToken $bitLockerValue.ProtectionStatus
                    method             = Normalize-StateToken $bitLockerValue.EncryptionMethod
                    lock               = Normalize-StateToken $bitLockerValue.LockStatus
                }
            }
            else {
                Add-CriticalFailure -Code "BITLOCKER_FIELDS_MALFORMED"
            }
        }
        elseif ($result.bitlocker.status -eq "OBSERVED") {
            Add-CriticalFailure -Code "BITLOCKER_CARDINALITY_NOT_ONE"
        }

        $manageBdeParsed = $null
        $manageBdeText = Get-NativeText -Capture $result.manage_bde
        if (Test-NativeOutputPresent $result.manage_bde) {
            $manageConversion = Get-LabeledValue -Text $manageBdeText -LabelPattern "Conversion Status"
            $managePercentageText = Get-LabeledValue -Text $manageBdeText -LabelPattern "Percentage Encrypted"
            $manageMethod = Get-LabeledValue -Text $manageBdeText -LabelPattern "Encryption Method"
            $manageProtection = Get-LabeledValue -Text $manageBdeText -LabelPattern "Protection Status"
            $manageLock = Get-LabeledValue -Text $manageBdeText -LabelPattern "Lock Status"
            $managePercentage = $null
            $percentageMatch = [regex]::Match(
                [string]$managePercentageText,
                "^\s*(?<value>[0-9]+(?:\.[0-9]+)?)\s*%\s*$"
            )
            if ($percentageMatch.Success) {
                $managePercentage = [double]::Parse(
                    $percentageMatch.Groups["value"].Value,
                    [Globalization.CultureInfo]::InvariantCulture
                )
            }
            if ([regex]::IsMatch($manageBdeText, "(?im)^\s*Volume\s+C:\s*") -and
                (Test-HasText $manageConversion) -and
                $null -ne $managePercentage -and
                $managePercentage -ge 0 -and $managePercentage -le 100 -and
                (Test-HasText $manageMethod) -and
                (Test-HasText $manageProtection) -and
                (Test-HasText $manageLock)) {
                $manageBdeParsed = [ordered]@{
                    source             = "manage-bde"
                    conversion         = Normalize-StateToken $manageConversion
                    percentage         = $managePercentage
                    protection         = (Normalize-StateToken $manageProtection).Replace(
                        "PROTECTION",
                        ""
                    )
                    method             = Normalize-StateToken $manageMethod
                    lock               = Normalize-StateToken $manageLock
                }
            }
            else {
                Add-CriticalFailure -Code "MANAGE_BDE_FIELDS_MALFORMED"
            }
        }

        if ($null -eq $bitLockerParsed -and $null -eq $manageBdeParsed) {
            Add-CriticalFailure -Code "ENCRYPTION_STATE_NOT_OBSERVED"
        }
        elseif ($null -eq $bitLockerParsed -or $null -eq $manageBdeParsed) {
            [void]$result.warnings.Add("ENCRYPTION_SECONDARY_SOURCE_UNAVAILABLE")
        }
        else {
            $normalizedBitLockerProtection = $bitLockerParsed.protection.Replace(
                "PROTECTION",
                ""
            )
            $methodsEquivalent = $bitLockerParsed.method -ceq $manageBdeParsed.method -or
                ($bitLockerParsed.method -ceq "NONE" -and
                    $manageBdeParsed.method -ceq "NONE")
            if ($bitLockerParsed.conversion -cne $manageBdeParsed.conversion -or
                [Math]::Abs(
                    $bitLockerParsed.percentage - $manageBdeParsed.percentage
                ) -gt 0.1 -or
                $normalizedBitLockerProtection -cne
                    $manageBdeParsed.protection -or
                -not $methodsEquivalent -or
                $bitLockerParsed.lock -cne $manageBdeParsed.lock) {
                Add-CriticalFailure -Code "ENCRYPTION_SOURCES_DISAGREE"
            }
        }
        $result.encryption_assessment = [ordered]@{
            bitlocker  = $bitLockerParsed
            manage_bde = $manageBdeParsed
        }
        $encryptionPrimary = if ($null -ne $bitLockerParsed) {
            $bitLockerParsed
        }
        else {
            $manageBdeParsed
        }
        if ($null -ne $encryptionPrimary) {
            if ($encryptionPrimary.lock -cne "UNLOCKED") {
                Add-BlockingFinding -Code "C_VOLUME_NOT_UNLOCKED"
            }
            if ($encryptionPrimary.conversion -notin @(
                    "FULLYDECRYPTED",
                    "FULLYENCRYPTED"
                )) {
                Add-BlockingFinding -Code "ENCRYPTION_CONVERSION_NOT_STABLE"
            }
            if ($encryptionPrimary.protection -notin @("ON", "OFF")) {
                Add-CriticalFailure -Code "ENCRYPTION_PROTECTION_UNKNOWN"
            }
            if ($encryptionPrimary.conversion -ceq "FULLYDECRYPTED" -and
                ([double]$encryptionPrimary.percentage -ne 0 -or
                    $encryptionPrimary.method -cne "NONE")) {
                Add-CriticalFailure -Code "DECRYPTED_STATE_INCONSISTENT"
            }
            if ($encryptionPrimary.conversion -ceq "FULLYENCRYPTED" -and
                ([double]$encryptionPrimary.percentage -ne 100 -or
                    $encryptionPrimary.method -ceq "NONE")) {
                Add-CriticalFailure -Code "ENCRYPTED_STATE_INCONSISTENT"
            }
        }

        $result.recovery_assessment = [ordered]@{
            status                       = Normalize-StateToken $recoveryStatus
            location                     = $recoveryLocation
            reagent_bcd_identifier       = $recoveryBcdNormalized
            current_recovery_identifiers = @($currentRecoveryId)
        }
        if (-not (Test-HasText $recoveryStatus)) {
            Add-CriticalFailure -Code "WINRE_STATUS_MALFORMED"
        }
        elseif ((Normalize-StateToken $recoveryStatus) -ceq "ENABLED") {
            if (-not (Test-HasText $recoveryLocation) -or
                -not [regex]::IsMatch(
                    $recoveryLocation,
                    "(?i)^\\\\\?\\GLOBALROOT\\device\\harddisk0" +
                        "\\partition4\\Recovery\\WindowsRE\\?$"
                ) -or
                -not [regex]::IsMatch(
                    $recoveryBcdNormalized,
                    "^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$"
                ) -or
                $recoveryBcdNormalized -ceq
                    "00000000-0000-0000-0000-000000000000") {
                Add-CriticalFailure -Code "WINRE_BINDING_MALFORMED"
            }
        }
        elseif ((Normalize-StateToken $recoveryStatus) -ceq "DISABLED") {
            Add-BlockingFinding -Code "WINRE_DISABLED"
        }
        else {
            Add-CriticalFailure -Code "WINRE_STATUS_UNKNOWN"
        }

        $result.bcd_assessment = Capture-ReadOnly {
            if ($null -eq $dosBindings) {
                throw "Exact DOS-device bindings are unavailable."
            }
            $bootmgrText = Get-NativeText -Capture $result.bcd_bootmgr
            $currentBcdText = Get-NativeText -Capture $result.bcd_current
            Assert-BcdObjectHeader -Text $bootmgrText `
                -ExpectedHeader "Windows Boot Manager"
            Assert-BcdObjectHeader -Text $currentBcdText `
                -ExpectedHeader "Windows Boot Loader"

            $bootmgrIdentifier = Normalize-BcdIdentifierText -Value (
                Get-BcdElementValue -Text $bootmgrText -Element "identifier"
            ) -AllowedAliases @("bootmgr")
            if ($bootmgrIdentifier -notin @(
                    "bootmgr",
                    "9dea862c-5cdd-4e70-acc1-f32b344d4795"
                )) {
                throw "The boot-manager identifier is incorrect."
            }
            $currentIdentifier = Normalize-BcdIdentifierText -Value (
                Get-BcdElementValue -Text $currentBcdText -Element "identifier"
            ) -AllowedAliases @("current")
            if ($currentIdentifier -cne "current" -and
                -not [regex]::IsMatch(
                    $currentIdentifier,
                    "^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$"
                )) {
                throw "The current-loader identifier is malformed."
            }
            $bootDefault = Normalize-BcdIdentifierText -Value (
                Get-BcdElementValue -Text $bootmgrText -Element "default"
            ) -AllowedAliases @("current")
            if (($currentIdentifier -ceq "current" -and
                    $bootDefault -cne "current") -or
                ($currentIdentifier -cne "current" -and
                    $bootDefault -notin @("current", $currentIdentifier))) {
                throw "The boot-manager default is not the current loader."
            }

            $bootDevice = Get-BcdElementValue `
                -Text $bootmgrText -Element "device"
            $bootPath = Get-BcdElementValue `
                -Text $bootmgrText -Element "path"
            $bootDescription = Get-BcdElementValue `
                -Text $bootmgrText -Element "description"
            if (-not (Test-BcdPartitionBinding -Value $bootDevice `
                    -DeviceTarget $dosBindings.efi_volume_target) -or
                -not [string]::Equals(
                    $bootPath,
                    "\EFI\Microsoft\Boot\bootmgfw.efi",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or
                -not [string]::Equals(
                    $bootDescription,
                    "Windows Boot Manager",
                    [StringComparison]::OrdinalIgnoreCase
                )) {
                throw "The boot manager is not bound to Disk 0 partition 1."
            }

            $currentDevice = Get-BcdElementValue `
                -Text $currentBcdText -Element "device"
            $currentOsDevice = Get-BcdElementValue `
                -Text $currentBcdText -Element "osdevice"
            $currentPath = Get-BcdElementValue `
                -Text $currentBcdText -Element "path"
            $currentSystemRoot = Get-BcdElementValue `
                -Text $currentBcdText -Element "systemroot"
            $currentDescription = Get-BcdElementValue `
                -Text $currentBcdText -Element "description"
            if (-not (Test-BcdPartitionBinding -Value $currentDevice `
                    -DeviceTarget $dosBindings.c_volume_target `
                    -DriveLetter "C:") -or
                -not (Test-BcdPartitionBinding -Value $currentOsDevice `
                    -DeviceTarget $dosBindings.c_volume_target `
                    -DriveLetter "C:") -or
                -not [string]::Equals(
                    $currentPath,
                    "\Windows\system32\winload.efi",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or
                -not [string]::Equals(
                    $currentSystemRoot,
                    "\Windows",
                    [StringComparison]::OrdinalIgnoreCase
                ) -or -not (Test-HasText $currentDescription)) {
                throw "The current loader is not bound to exact C:."
            }

            $normalizedRecoveryStatus = Normalize-StateToken $recoveryStatus
            $currentRecoveryEnabled = Normalize-StateToken (
                Get-BcdElementValue -Text $currentBcdText `
                    -Element "recoveryenabled" -AllowMissing
            )
            $recoveryBinding = $null
            if ($normalizedRecoveryStatus -ceq "ENABLED") {
                if ($currentRecoveryEnabled -cne "YES" -or
                    $currentRecoveryId -cne $recoveryBcdNormalized -or
                    $recoveryReferenceId -cne $recoveryBcdNormalized) {
                    throw "ReAgentC and current-loader recovery bindings disagree."
                }
                $references = @($result.bcd_references)
                if ($references.Count -ne 1 -or
                    $references[0].identifier -cne $recoveryBcdNormalized -or
                    $references[0].query.status -ne "OBSERVED") {
                    throw "The recovery BCD object was not singularly observed."
                }
                $referenceText = Get-NativeText -Capture $references[0].query
                Assert-BcdObjectHeader -Text $referenceText `
                    -ExpectedHeader "Windows Boot Loader"
                $referenceIdentifier = Normalize-StrictGuidText (
                    Get-BcdElementValue -Text $referenceText `
                        -Element "identifier"
                )
                $referenceDescription = Get-BcdElementValue `
                    -Text $referenceText -Element "description"
                $referenceDevice = Get-BcdElementValue `
                    -Text $referenceText -Element "device"
                $referenceOsDevice = Get-BcdElementValue `
                    -Text $referenceText -Element "osdevice"
                $referencePath = Get-BcdElementValue `
                    -Text $referenceText -Element "path"
                $referenceSystemRoot = Get-BcdElementValue `
                    -Text $referenceText -Element "systemroot"
                $referenceWinPe = Normalize-StateToken (
                    Get-BcdElementValue -Text $referenceText -Element "winpe"
                )
                $deviceRamdiskOptions =
                    Get-BcdRecoveryRamdiskOptionsIdentifier `
                        -Value $referenceDevice `
                        -DeviceTarget $dosBindings.recovery_volume_target
                $osDeviceRamdiskOptions =
                    Get-BcdRecoveryRamdiskOptionsIdentifier `
                        -Value $referenceOsDevice `
                        -DeviceTarget $dosBindings.recovery_volume_target
                if ($referenceIdentifier -cne $recoveryBcdNormalized -or
                    -not [string]::Equals(
                        $referenceDescription,
                        "Windows Recovery Environment",
                        [StringComparison]::OrdinalIgnoreCase
                    ) -or
                    -not (Test-HasText $deviceRamdiskOptions) -or
                    $deviceRamdiskOptions -cne $osDeviceRamdiskOptions -or
                    -not [string]::Equals(
                        $referencePath,
                        "\Windows\system32\winload.efi",
                        [StringComparison]::OrdinalIgnoreCase
                    ) -or
                    -not [string]::Equals(
                        $referenceSystemRoot,
                        "\Windows",
                        [StringComparison]::OrdinalIgnoreCase
                    ) -or $referenceWinPe -cne "YES") {
                    throw "The recovery loader is not bound to Disk 0 partition 4."
                }

                $result.bcd_ramdisk_options = Invoke-NativeReadOnly `
                    -FilePath $native.bcdedit `
                    -Arguments @(
                        "/enum",
                        "{$deviceRamdiskOptions}",
                        "/v"
                    )
                if ($result.bcd_ramdisk_options.status -ne "OBSERVED") {
                    throw "The ramdisk-options BCD object was not observed."
                }
                $ramdiskOptionsText = Get-NativeText `
                    -Capture $result.bcd_ramdisk_options
                Assert-BcdObjectHeader -Text $ramdiskOptionsText `
                    -ExpectedHeader "Ramdisk Definitional Options"
                $ramdiskOptionsIdentifier = Normalize-BcdIdentifierText -Value (
                    Get-BcdElementValue -Text $ramdiskOptionsText `
                        -Element "identifier"
                ) -AllowedAliases @("ramdiskoptions")
                $ramdiskOptionsDescription = Get-BcdElementValue `
                    -Text $ramdiskOptionsText -Element "description"
                $ramdiskSdiDevice = Get-BcdElementValue `
                    -Text $ramdiskOptionsText -Element "ramdisksdidevice"
                $ramdiskSdiPath = Get-BcdElementValue `
                    -Text $ramdiskOptionsText -Element "ramdisksdipath"
                if ($ramdiskOptionsIdentifier -notin @(
                        "ramdiskoptions",
                        $deviceRamdiskOptions
                    ) -or
                    -not [string]::Equals(
                        $ramdiskOptionsDescription,
                        "Ramdisk Options",
                        [StringComparison]::OrdinalIgnoreCase
                    ) -or
                    -not (Test-BcdPartitionBinding `
                        -Value $ramdiskSdiDevice `
                        -DeviceTarget $dosBindings.recovery_volume_target) -or
                    -not [string]::Equals(
                        $ramdiskSdiPath,
                        "\Recovery\WindowsRE\boot.sdi",
                        [StringComparison]::OrdinalIgnoreCase
                    )) {
                    throw "Ramdisk options are not bound to Disk 0 partition 4."
                }
                $ramdiskOptionsBinding = [ordered]@{
                    identifier = $ramdiskOptionsIdentifier
                    description = $ramdiskOptionsDescription
                    sdidevice   = $ramdiskSdiDevice
                    sdipath     = $ramdiskSdiPath
                }
                $recoveryBinding = [ordered]@{
                    identifier = $referenceIdentifier
                    description = $referenceDescription
                    device     = $referenceDevice
                    osdevice   = $referenceOsDevice
                    path       = $referencePath
                    systemroot = $referenceSystemRoot
                    winpe      = $referenceWinPe
                    ramdisk_options = $ramdiskOptionsBinding
                }
            }
            elseif ($normalizedRecoveryStatus -ceq "DISABLED") {
                if ((Test-HasText $currentRecoveryEnabled) -and
                    $currentRecoveryEnabled -cne "NO") {
                    throw "Disabled WinRE conflicts with the current loader."
                }
            }
            else {
                throw "WinRE state cannot be reconciled with BCD."
            }

            [ordered]@{
                bootmgr_identifier = $bootmgrIdentifier
                bootmgr_device     = $bootDevice
                bootmgr_path       = $bootPath
                bootmgr_default    = $bootDefault
                current_identifier = $currentIdentifier
                current_description = $currentDescription
                current_device     = $currentDevice
                current_osdevice   = $currentOsDevice
                current_path       = $currentPath
                current_systemroot = $currentSystemRoot
                recovery           = $recoveryBinding
                dos_devices        = $dosBindings
            }
        }
        if ($result.bcd_assessment.status -ne "OBSERVED" -or
            @($result.bcd_assessment.value).Count -ne 1) {
            Add-CriticalFailure -Code "BCD_BINDING_RECONCILIATION_FAILED"
        }

        $dirtyText = Get-NativeText -Capture $result.dirty_bit
        $dirtyNative = $null
        if ([regex]::IsMatch($dirtyText, "(?i)\b(?:is\s+)?not\s+dirty\b")) {
            $dirtyNative = $false
        }
        elseif ([regex]::IsMatch($dirtyText, "(?i)\bis\s+dirty\b")) {
            $dirtyNative = $true
        }
        $dirtyCim = $cVolume.dirty_bit_cim
        $result.dirty_bit_assessment = [ordered]@{
            native = $dirtyNative
            cim    = $dirtyCim
        }
        if ($null -eq $dirtyNative -or $null -eq $dirtyCim) {
            Add-CriticalFailure -Code "DIRTY_BIT_MALFORMED"
        }
        elseif ([bool]$dirtyNative -ne [bool]$dirtyCim) {
            Add-CriticalFailure -Code "DIRTY_BIT_SOURCES_DISAGREE"
        }
        elseif ([bool]$dirtyNative) {
            Add-BlockingFinding -Code "C_VOLUME_DIRTY"
        }

        $vssAssessment = [ordered]@{}
        foreach ($vssName in @("vss_storage", "vss_shadows")) {
            $vssText = Get-NativeText -Capture $result[$vssName]
            $vssHasExplicitNone = [regex]::IsMatch(
                $vssText,
                "(?i)No items found that satisfy the query"
            )
            $vssHasC = [regex]::IsMatch(
                $vssText,
                "(?i)(?:\(C:\)|\\Volume\{8faea5a8-a531-4c8a-9f4f-e8424f13e6e0\})"
            )
            $vssAssessment[$vssName] = [ordered]@{
                explicit_none = $vssHasExplicitNone
                references_c  = $vssHasC
            }
            if (-not $vssHasExplicitNone -and -not $vssHasC) {
                Add-CriticalFailure -Code ("MALFORMED_" + $vssName.ToUpperInvariant())
            }
        }
        $result.vss_assessment = $vssAssessment
    }

    Assert-OnlyPayloadInFrozenJob
    if ($result.baseline_failures.Count -gt 0) {
        $result.status = "DRIFT_BLOCKED"
    }
    elseif ($result.critical_failures.Count -gt 0) {
        $result.status = "DATA_INSUFFICIENT"
    }
    elseif ($result.blocking_findings.Count -gt 0) {
        $result.status = "NOT_READY"
    }
    else {
        $result.status = "EVIDENCE_COMPLETE"
    }
}
catch {
    $result.fatal_error = $_.Exception.Message
    if ($null -eq $result.query_started_at) {
        $result.status = "BOOTSTRAP_FAILED"
    }
    else {
        $result.status = "DATA_INSUFFICIENT"
    }
}
finally {
    $result.native_output_assessment = [ordered]@{
        command_limit_bytes = 65536
        run_limit_bytes     = [long]$nativeOutputBudget.limit
        run_used_bytes      = [long]$nativeOutputBudget.used
    }
    $result.completed_at = [DateTimeOffset]::Now.ToString("o")
    if ($null -ne $writer) {
        try {
            Write-AuthenticatedFrame -Type "RESULT" -Payload $result
        }
        catch {
            $result.fatal_error = "Result-frame write failed: " +
                $_.Exception.Message
        }
        $writer.Dispose()
    }
    if ($null -ne $pipe) {
        $pipe.Dispose()
    }
    if ($null -ne $deadlineTimer) {
        [void]$deadlineTimer.Change(
            [Threading.Timeout]::Infinite,
            [Threading.Timeout]::Infinite
        )
        $deadlineTimer.Dispose()
    }
}

if ($null -eq $writer) {
    exit 2
}
