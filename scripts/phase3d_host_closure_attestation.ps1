#requires -Version 5.1

[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateLength(1, 48)]
    [ValidateScript({
        if ($_ -cnotmatch '\A[a-z0-9]+(?:-[a-z0-9]+)*\z') {
            throw "ActionId must be a lowercase ASCII token."
        }
        $true
    })]
    [string]$ActionId
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$PSModuleAutoLoadingPreference = "None"
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false, $true)

$script:SchemaVersion = "mrie.phase3d_host_closure_attestation.v1"
$script:ExpectedProjectRoot = "C:\Projects\Market Rotation Intelligence Engine"
$script:ExpectedHostPath =
    "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
$script:ExpectedProbePath = [System.IO.Path]::Combine(
    $script:ExpectedProjectRoot,
    "scripts\phase3d_host_closure_attestation.ps1"
)
$script:MaximumRecordBytes = 8192
$script:MaximumOutputBytes = 1048576
$script:TerminalReserveBytes = 16384
$script:MaximumPathCharacters = 512
$script:MaximumIdentityCharacters = 2048
$script:MaximumNativeModules = 192
$script:MaximumManagedAssemblies = 256
$script:MaximumStartupResources = 16
$script:MaximumLeafBytes = [int64]268435456
$script:MaximumObservationMilliseconds = [int64]120000
$script:OutputBytesWritten = [int64]0
$script:ClaimCount = 0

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
        [System.Collections.Specialized.OrderedDictionary]$Record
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
            $null = $builder.Append(
                [string]::Format(
                    [System.Globalization.CultureInfo]::InvariantCulture,
                    "{0}",
                    $value
                )
            )
        }
        else {
            $null = $builder.Append(
                (ConvertTo-JsonStringLiteral -Value ([string]$value))
            )
        }
    }
    $null = $builder.Append('}')
    $null = $builder.Append("`n")
    $bytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes(
        $builder.ToString()
    )
    if ($bytes.Length -gt $script:MaximumRecordBytes) {
        throw [System.InvalidOperationException]::new(
            "MRIE_HOST_ATTESTATION_FAULT:RECORD_LIMIT"
        )
    }
    return $bytes
}

function Write-CanonicalRecord {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Specialized.OrderedDictionary]$Record,

        [switch]$Terminal
    )

    $bytes = ConvertTo-CanonicalJsonBytes -Record $Record
    $ceiling = if ($Terminal) {
        $script:MaximumOutputBytes
    }
    else {
        $script:MaximumOutputBytes - $script:TerminalReserveBytes
    }
    if ($script:OutputBytesWritten + $bytes.Length -gt $ceiling) {
        throw [System.InvalidOperationException]::new(
            "MRIE_HOST_ATTESTATION_FAULT:OUTPUT_LIMIT"
        )
    }
    [Console]::Out.Write(
        [System.Text.UTF8Encoding]::new($false, $true).GetString($bytes)
    )
    [Console]::Out.Flush()
    $script:OutputBytesWritten += $bytes.Length
}

function Throw-ProbeFault {
    param(
        [Parameter(Mandatory = $true)]
        [ValidatePattern('\A[A-Z0-9_]+\z')]
        [string]$Code
    )

    throw [System.InvalidOperationException]::new(
        "MRIE_HOST_ATTESTATION_FAULT:$Code"
    )
}

function Get-ProbeFaultCode {
    param(
        [Parameter(Mandatory = $true)]
        [System.Management.Automation.ErrorRecord]$ErrorRecord
    )

    $message = [string]$ErrorRecord.Exception.Message
    $prefix = "MRIE_HOST_ATTESTATION_FAULT:"
    if ($message.StartsWith($prefix, [System.StringComparison]::Ordinal)) {
        $candidate = $message.Substring($prefix.Length)
        if ($candidate -cmatch '\A[A-Z0-9_]+\z') {
            return $candidate
        }
    }
    return "UNCLASSIFIED_PROBE_FAILURE"
}

function Assert-ObservationDeadline {
    param(
        [Parameter(Mandatory = $true)]
        [System.Diagnostics.Stopwatch]$Stopwatch
    )

    if ($Stopwatch.ElapsedMilliseconds -ge $script:MaximumObservationMilliseconds) {
        Throw-ProbeFault -Code "OBSERVATION_DEADLINE"
    }
}

function Get-BoundedCanonicalCandidatePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ReportedPath
    )

    if (
        $ReportedPath.Length -lt 3 -or
        $ReportedPath.Length -gt $script:MaximumPathCharacters -or
        $ReportedPath.IndexOf([char]0) -ge 0 -or
        $ReportedPath.StartsWith("\\", [System.StringComparison]::Ordinal) -or
        $ReportedPath.StartsWith("\\?\", [System.StringComparison]::Ordinal) -or
        $ReportedPath.IndexOf(':', 2) -ge 0 -or
        -not [System.IO.Path]::IsPathRooted($ReportedPath)
    ) {
        Throw-ProbeFault -Code "CANDIDATE_PATH_INVALID"
    }
    $fullPath = [System.IO.Path]::GetFullPath($ReportedPath)
    if ($fullPath -cne $ReportedPath) {
        Throw-ProbeFault -Code "CANDIDATE_PATH_NOT_CANONICAL"
    }

    $allowedRoots = @(
        "C:\Windows\System32\",
        "C:\Windows\Microsoft.NET\",
        "C:\Windows\assembly\",
        "C:\Windows\WinSxS\"
    )
    $allowed = $false
    foreach ($allowedRoot in $allowedRoots) {
        if ($fullPath.StartsWith(
                $allowedRoot,
                [System.StringComparison]::OrdinalIgnoreCase
            )) {
            $allowed = $true
            break
        }
    }
    if (-not $allowed) {
        Throw-ProbeFault -Code "CANDIDATE_PATH_OUTSIDE_FROZEN_OS_ROOTS"
    }
    return $fullPath
}

function Write-UnprovedNativeClaim {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ReportedPath,

        [Parameter(Mandatory = $true)]
        [string]$ReportedName,

        [Parameter(Mandatory = $true)]
        [string]$NativeBaseAddress,

        [Parameter(Mandatory = $true)]
        [int64]$NativeImageBytes
    )

    if (
        $ReportedName.Length -gt $script:MaximumIdentityCharacters -or
        $NativeBaseAddress.Length -gt 32 -or
        $NativeBaseAddress -cnotmatch '\A[0-9]+\z' -or
        $NativeImageBytes -lt 1 -or
        $NativeImageBytes -gt $script:MaximumLeafBytes
    ) {
        Throw-ProbeFault -Code "NATIVE_CLAIM_LIMIT"
    }

    $canonicalPath = Get-BoundedCanonicalCandidatePath -ReportedPath $ReportedPath
    $script:ClaimCount += 1
    $record = [ordered]@{
        schema_version = $script:SchemaVersion
        record_type = "NATIVE_MODULE_UNPROVED"
        action_id = $ActionId
        ordinal = $script:ClaimCount
        claim_class = "CURRENT_PROCESS_NATIVE_MODULE"
        reported_path = $canonicalPath
        reported_name = $ReportedName
        native_base_address = $NativeBaseAddress
        native_image_bytes = $NativeImageBytes
        candidate_bytes = "UNMEASURED"
        candidate_sha256 = "UNMEASURED"
        child_handle_decimal = "NONE"
        handle_retained_until_barrier_release = $false
        runtime_string_parent_open_authority = "NONE"
        handle_disposition = "NO_FILE_HANDLE"
        influence_proof = "CURRENT_PROCESS_MODULE_OBJECT_NOT_INDEPENDENTLY_PROVED"
        network_egress_protection = $false
        accepted_identity = $false
        terminal = $false
        success = $false
        rule2_satisfied = $false
    }
    Write-CanonicalRecord -Record $record
}

function Write-UnprovedManagedClaim {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ReportedName,

        [Parameter(Mandatory = $true)]
        [string]$ManagedIdentity,

        [Parameter(Mandatory = $true)]
        [string]$ManagedMvid
    )

    if (
        $ReportedName.Length -gt $script:MaximumIdentityCharacters -or
        $ManagedIdentity.Length -gt $script:MaximumIdentityCharacters -or
        $ManagedMvid.Length -gt 64
    ) {
        Throw-ProbeFault -Code "MANAGED_IDENTITY_LIMIT"
    }
    $script:ClaimCount += 1
    $record = [ordered]@{
        schema_version = $script:SchemaVersion
        record_type = "MANAGED_ASSEMBLY_UNPROVED"
        action_id = $ActionId
        ordinal = $script:ClaimCount
        claim_class = "MANAGED_ASSEMBLY"
        reported_path = "NONE"
        reported_name = $ReportedName
        managed_identity = $ManagedIdentity
        managed_mvid = $ManagedMvid
        child_handle_decimal = "NONE"
        handle_retained_until_barrier_release = $false
        runtime_string_parent_open_authority = "NONE"
        handle_disposition = "NO_FILE_HANDLE"
        influence_proof = "MANAGED_ASSEMBLY_OBJECT_NOT_INDEPENDENTLY_PROVED"
        network_egress_protection = $false
        accepted_identity = $false
        terminal = $false
        success = $false
        rule2_satisfied = $false
    }
    Write-CanonicalRecord -Record $record
}

function Write-UnprovedResourceClaim {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [string]$Disposition
    )

    $canonicalPath = Get-BoundedCanonicalCandidatePath -ReportedPath $LiteralPath
    $script:ClaimCount += 1
    $record = [ordered]@{
        schema_version = $script:SchemaVersion
        record_type = "STARTUP_RESOURCE_UNPROVED"
        action_id = $ActionId
        ordinal = $script:ClaimCount
        claim_class = "EXACT_LITERAL_STARTUP_RESOURCE"
        reported_path = $canonicalPath
        candidate_presence = $Disposition
        child_handle_decimal = "NONE"
        handle_retained_until_barrier_release = $false
        runtime_string_parent_open_authority = "NONE"
        handle_disposition = "NO_FILE_HANDLE"
        influence_proof = "STARTUP_INFLUENCE_NOT_INDEPENDENTLY_PROVED"
        network_egress_protection = $false
        accepted_identity = $false
        terminal = $false
        success = $false
        rule2_satisfied = $false
    }
    Write-CanonicalRecord -Record $record
}

$currentProcess = $null
$stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
$primaryReasonCode = "INCOMPLETE_CLOSURE"
$barrierDisposition = "NOT_APPLICABLE_NO_AUTHORIZED_HANDLE_DUPLICATION"
$nativeModuleCount = 0
$managedAssemblyCount = 0
$startupResourceCount = 0

try {
    if ($PSBoundParameters.Count -ne 1 -or -not $PSBoundParameters.ContainsKey("ActionId")) {
        Throw-ProbeFault -Code "PARAMETER_SET_INVALID"
    }
    if ($args.Count -ne 0) {
        Throw-ProbeFault -Code "UNBOUND_ARGUMENT_REFUSED"
    }
    if ($MyInvocation.InvocationName -ceq "." -or $null -ne $ExecutionContext.SessionState.Module) {
        Throw-ProbeFault -Code "DOT_SOURCE_OR_MODULE_IMPORT_REFUSED"
    }
    $invokedProbePath = [System.IO.Path]::GetFullPath(
        [string]$MyInvocation.MyCommand.Path
    )
    if ($invokedProbePath -cne $script:ExpectedProbePath) {
        Throw-ProbeFault -Code "PROBE_PATH_MISMATCH"
    }
    $projectRoot = [System.IO.Path]::GetFullPath(
        [System.IO.Path]::Combine($PSScriptRoot, "..")
    )
    if ($projectRoot -cne $script:ExpectedProjectRoot) {
        Throw-ProbeFault -Code "PROJECT_ROOT_MISMATCH"
    }
    if ([System.IO.Path]::GetFullPath([Environment]::CurrentDirectory) -cne $projectRoot) {
        Throw-ProbeFault -Code "WORKING_DIRECTORY_MISMATCH"
    }
    if ([IntPtr]::Size -ne 8) {
        Throw-ProbeFault -Code "WINDOWS_X64_REQUIRED"
    }
    if (
        [string]$PSVersionTable.PSEdition -cne "Desktop" -or
        $PSVersionTable.PSVersion.Major -ne 5 -or
        $PSVersionTable.PSVersion.Minor -ne 1
    ) {
        Throw-ProbeFault -Code "WINDOWS_POWERSHELL51_REQUIRED"
    }

    $commandLineArguments = [Environment]::GetCommandLineArgs()
    $expectedArguments = @(
        $script:ExpectedHostPath,
        "-NoLogo",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        $script:ExpectedProbePath,
        "-ActionId",
        $ActionId
    )
    if ($commandLineArguments.Count -ne $expectedArguments.Count) {
        Throw-ProbeFault -Code "COMMAND_VECTOR_MISMATCH"
    }
    for ($argumentIndex = 0; $argumentIndex -lt $expectedArguments.Count; $argumentIndex++) {
        if ([string]$commandLineArguments[$argumentIndex] -cne $expectedArguments[$argumentIndex]) {
            Throw-ProbeFault -Code "COMMAND_VECTOR_MISMATCH"
        }
    }

    $currentProcess = [System.Diagnostics.Process]::GetCurrentProcess()
    if (
        $null -eq $currentProcess.MainModule -or
        [System.IO.Path]::GetFullPath([string]$currentProcess.MainModule.FileName) -cne
            $script:ExpectedHostPath
    ) {
        Throw-ProbeFault -Code "HOST_PATH_MISMATCH"
    }

    $beginRecord = [ordered]@{
        schema_version = $script:SchemaVersion
        record_type = "PROBE_BEGIN"
        action_id = $ActionId
        process_id = [int]$currentProcess.Id
        host_path_claim = $script:ExpectedHostPath
        status = "CANDIDATE_OBSERVATION_ONLY"
        closure_disposition = "INCOMPLETE_CLOSURE"
        runtime_string_parent_open_authority = "NONE"
        network_egress_protection = $false
        clean_environment_proof = $false
        hermeticity = $false
        terminal = $false
        success = $false
        rule2_satisfied = $false
    }
    Write-CanonicalRecord -Record $beginRecord

    $nativeModules = $currentProcess.Modules
    $nativeModuleCount = [int]$nativeModules.Count
    if (
        $nativeModuleCount -lt 1 -or
        $nativeModuleCount -gt $script:MaximumNativeModules
    ) {
        Throw-ProbeFault -Code "NATIVE_MODULE_COUNT_LIMIT"
    }
    for ($nativeIndex = 0; $nativeIndex -lt $nativeModuleCount; $nativeIndex++) {
        Assert-ObservationDeadline -Stopwatch $stopwatch
        $nativeModule = $nativeModules[$nativeIndex]
        Write-UnprovedNativeClaim `
            -ReportedPath ([string]$nativeModule.FileName) `
            -ReportedName ([string]$nativeModule.ModuleName) `
            -NativeBaseAddress $nativeModule.BaseAddress.ToInt64().ToString(
                [System.Globalization.CultureInfo]::InvariantCulture
            ) `
            -NativeImageBytes ([int64]$nativeModule.ModuleMemorySize)
    }

    $managedAssemblies = [AppDomain]::CurrentDomain.GetAssemblies()
    $managedAssemblyCount = [int]$managedAssemblies.Count
    if (
        $managedAssemblyCount -lt 1 -or
        $managedAssemblyCount -gt $script:MaximumManagedAssemblies
    ) {
        Throw-ProbeFault -Code "MANAGED_ASSEMBLY_COUNT_LIMIT"
    }
    for ($managedIndex = 0; $managedIndex -lt $managedAssemblyCount; $managedIndex++) {
        Assert-ObservationDeadline -Stopwatch $stopwatch
        $managedAssembly = $managedAssemblies[$managedIndex]
        $managedName = [string]$managedAssembly.GetName().Name
        $managedIdentity = [string]$managedAssembly.FullName
        $managedMvid = "UNAVAILABLE"
        try {
            $managedMvid = $managedAssembly.ManifestModule.ModuleVersionId.ToString(
                "D"
            ).ToUpperInvariant()
        }
        catch {
            $managedMvid = "UNAVAILABLE"
        }
        Write-UnprovedManagedClaim `
            -ReportedName $managedName `
            -ManagedIdentity $managedIdentity `
            -ManagedMvid $managedMvid
    }

    $literalStartupResources = @(
        "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe.config",
        "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\Config\machine.config",
        "C:\Windows\System32\WindowsPowerShell\v1.0\types.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\Certificate.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\Diagnostics.Format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\DotNetTypes.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\Event.Format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\FileSystem.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\GetEvent.types.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\Help.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\HelpV3.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\PowerShellCore.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\PowerShellTrace.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\Registry.format.ps1xml",
        "C:\Windows\System32\WindowsPowerShell\v1.0\WSMan.Format.ps1xml"
    )
    $startupResourceCount = $literalStartupResources.Count
    if (
        $startupResourceCount -lt 1 -or
        $startupResourceCount -gt $script:MaximumStartupResources
    ) {
        Throw-ProbeFault -Code "STARTUP_RESOURCE_COUNT_LIMIT"
    }
    foreach ($literalResource in $literalStartupResources) {
        Assert-ObservationDeadline -Stopwatch $stopwatch
        Write-UnprovedResourceClaim `
            -LiteralPath $literalResource `
            -Disposition "NOT_INSPECTED_NO_AUTHORIZED_FILE_OPEN"
    }

    $summaryRecord = [ordered]@{
        schema_version = $script:SchemaVersion
        record_type = "PROBE_OBSERVATION_SUMMARY"
        action_id = $ActionId
        process_id = [int]$currentProcess.Id
        status = "CANDIDATE_CLAIMS_REPORTED_WITHOUT_FILE_OPEN"
        closure_disposition = "INCOMPLETE_CLOSURE"
        native_module_count = $nativeModuleCount
        managed_assembly_count = $managedAssemblyCount
        literal_startup_resource_count = $startupResourceCount
        retained_handle_count = 0
        candidate_claim_count = $script:ClaimCount
        aggregate_candidate_bytes = 0
        release_protocol = "NOT_APPLICABLE"
        runtime_string_parent_open_authority = "NONE"
        outside_root_file_open_count = 0
        raw_handle_use = "NONE"
        managed_identity_proof = "NOT_INDEPENDENTLY_PROVED"
        startup_resource_influence_proof = "NOT_INDEPENDENTLY_PROVED"
        network_egress_protection = $false
        terminal = $false
        success = $false
        rule2_satisfied = $false
    }
    Write-CanonicalRecord -Record $summaryRecord
    $primaryReasonCode = "INCOMPLETE_CLOSURE"
}
catch {
    $primaryReasonCode = Get-ProbeFaultCode -ErrorRecord $_
}
finally {
    if ($null -ne $currentProcess) {
        try {
            $currentProcess.Dispose()
        }
        catch {
            $primaryReasonCode = "PROCESS_OBJECT_RELEASE_FAILED"
        }
    }
    $stopwatch.Stop()
}

$terminalRecord = [ordered]@{
    schema_version = $script:SchemaVersion
    record_type = "PROBE_TERMINAL"
    action_id = $ActionId
    status = "REFUSAL"
    reason_code = $primaryReasonCode
    closure_disposition = "INCOMPLETE_CLOSURE"
    native_module_count = $nativeModuleCount
    managed_assembly_count = $managedAssemblyCount
    literal_startup_resource_count = $startupResourceCount
    candidate_claim_count = $script:ClaimCount
    retained_handle_count_before_release = 0
    aggregate_candidate_bytes = 0
    handles_released = $true
    barrier_disposition = $barrierDisposition
    runtime_string_parent_open_authority = "NONE"
    outside_root_file_open_count = 0
    managed_identity_proof = "NOT_INDEPENDENTLY_PROVED"
    startup_resource_influence_proof = "NOT_INDEPENDENTLY_PROVED"
    process_tree_containment = "PARENT_ONLY_NOT_PROVED_BY_PROBE"
    accepted_identity = $false
    complete_closure_manifest = $false
    network_egress_protection = $false
    clean_environment_proof = $false
    hermeticity = $false
    terminal = $true
    success = $false
    rule2_satisfied = $false
}
Write-CanonicalRecord -Record $terminalRecord -Terminal
exit 5
