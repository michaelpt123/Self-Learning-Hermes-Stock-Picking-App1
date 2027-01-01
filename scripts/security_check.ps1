[CmdletBinding()]
param(
    [switch]$RequireClean,
    [switch]$AllowReproductionBackup,
    [switch]$IrI1OfflineVerification,
    [switch]$IrS1OfflineVerification
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
$utf8 = New-Object System.Text.UTF8Encoding($false, $true)

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$expectedLockHash = "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvRoot = Join-Path $projectRoot ".venv"
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$venvSitePackages = Join-Path $projectRoot ".venv\Lib\site-packages"
$sourceRoot = Join-Path $projectRoot "src"
$reproductionBackup = Join-Path $projectRoot ".venv.phase1d-previous"
$helperEnvelopeRelativePath = "docs/manifests/phase3d_cpython_native_metadata_helper_project_source.v1.json"
$helperSourceRelativePath = "scripts/phase3d_cpython_native_metadata_helper.cs"
$helperDllRelativePath = "scripts/phase3d_cpython_native_metadata_helper.dll"
$helperProvenanceRelativePath = "docs/manifests/phase3d_cpython_native_metadata_helper_build_provenance.json"
$helperGatePins = [ordered]@{
    schema = "mrie.phase3d.native_metadata_helper_gate_pins.v1"
    state = "UNSET"
    envelope_sha256 = "UNSET"
    source_sha256 = "UNSET"
    dll_sha256 = "UNSET"
    provenance_sha256 = "UNSET"
    verification_result_sha256 = "UNSET"
    entry_terminal_sha256 = "UNSET"
    transport_terminal_sha256 = "UNSET"
    helper_input_acceptance_sha256 = "UNSET"
    publication_manifest_sha256 = "UNSET"
    published_source_sha256 = "UNSET"
    published_provenance_sha256 = "UNSET"
    published_dll_sha256 = "UNSET"
}
$guardHandles = @()
$doctorBoundaryArgs = @("doctor", "--json")
if ($IrI1OfflineVerification -and $IrS1OfflineVerification) {
    throw "IR-I1 and IR-S1 offline verification modes are mutually exclusive."
}
if ($IrI1OfflineVerification -or $IrS1OfflineVerification) {
    $doctorBoundaryArgs += "--offline-no-protected-data"
}

function New-PythonInvocationEnvelopeBase64 {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ProgramBase64,

        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$StandardInput,

        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$InvocationArguments
    )

    $envelopeJson = ConvertTo-Json -Compress -Depth 3 -InputObject ([ordered]@{
        schema = "mrie.security_python_invocation.v1"
        program_base64 = $ProgramBase64
        stdin_text = $StandardInput
        argv = @($InvocationArguments)
    })
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($envelopeJson))
}

function Invoke-PythonInvocationEnvelope {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$PythonPath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Bootstrap,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$InvocationBase64
    )

    if (
        $InvocationBase64 -cnotmatch
            '\A(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?\z'
    ) {
        throw "Security Python invocation envelope Base64 is invalid."
    }
    if ($Bootstrap.IndexOf([char]0) -ge 0) {
        throw "Security Python invocation bootstrap contains a null character."
    }

    $invocationProgram = (
        "_mrie_security_invocation_envelope_base64 = '$InvocationBase64'" +
        [Environment]::NewLine +
        $Bootstrap
    )
    $utf8NoBom = [Text.UTF8Encoding]::new($false, $true)
    $invocationBytes = $utf8NoBom.GetBytes($invocationProgram)
    $stdinWriteChunkByteCount = 65536
    $transportFailureExitWaitMilliseconds = 5000
    $transportFailureDrainWaitMilliseconds = 5000
    $startInfo = [Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $PythonPath
    $startInfo.Arguments = "-I -S -B -X utf8 -"
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = $utf8NoBom
    $startInfo.StandardErrorEncoding = $utf8NoBom

    $process = [Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    $processStarted = $false
    $stdinCloseAttempted = $false
    try {
        if (-not $process.Start()) {
            throw "Security Python invocation process did not start."
        }
        $processStarted = $true
        $standardOutputTask = $process.StandardOutput.ReadToEndAsync()
        $standardErrorTask = $process.StandardError.ReadToEndAsync()

        $confirmedStdinByteCount = 0
        $transportFailureStage = $null
        $transportFailureException = $null
        $stdinCloseException = $null
        try {
            while ($confirmedStdinByteCount -lt $invocationBytes.Length) {
                $writeByteCount = [Math]::Min(
                    $stdinWriteChunkByteCount,
                    $invocationBytes.Length - $confirmedStdinByteCount
                )
                $process.StandardInput.BaseStream.Write(
                    $invocationBytes,
                    [int]$confirmedStdinByteCount,
                    [int]$writeByteCount
                )
                $confirmedStdinByteCount += $writeByteCount
            }
        }
        catch {
            $transportFailureStage = "STDIN_WRITE"
            $transportFailureException = $_.Exception.GetBaseException()
        }

        if ($null -eq $transportFailureException) {
            try {
                $process.StandardInput.BaseStream.Flush()
            }
            catch {
                $transportFailureStage = "STDIN_FLUSH"
                $transportFailureException = $_.Exception.GetBaseException()
            }
        }

        try {
            $process.StandardInput.Close()
        }
        catch {
            if ($null -eq $transportFailureException) {
                $transportFailureStage = "STDIN_CLOSE"
                $transportFailureException = $_.Exception.GetBaseException()
            }
            else {
                $stdinCloseException = $_.Exception.GetBaseException()
            }
        }
        finally {
            $stdinCloseAttempted = $true
        }

        if ($null -eq $transportFailureException) {
            $process.WaitForExit()
            $standardOutput = $standardOutputTask.GetAwaiter().GetResult()
            $standardError = $standardErrorTask.GetAwaiter().GetResult()
            return [pscustomobject]@{
                ExitCode = [int]$process.ExitCode
                StandardOutput = [string]$standardOutput
                StandardError = [string]$standardError
            }
        }

        $childReaped = $false
        $childKillAttempted = $false
        $childKillSucceeded = $false
        $childWaitException = $null
        $childKillException = $null
        $childReapException = $null
        try {
            $childReaped = $process.WaitForExit(
                $transportFailureExitWaitMilliseconds
            )
        }
        catch {
            $childWaitException = $_.Exception.GetBaseException()
        }

        if (-not $childReaped) {
            $childKillAttempted = $true
            try {
                $process.Kill()
                $childKillSucceeded = $true
            }
            catch {
                $childKillException = $_.Exception.GetBaseException()
            }
            try {
                $childReaped = $process.WaitForExit(
                    $transportFailureExitWaitMilliseconds
                )
            }
            catch {
                $childReapException = $_.Exception.GetBaseException()
            }
        }

        $childExitCode = $null
        if ($childReaped) {
            $childExitCode = [int]$process.ExitCode
        }

        $standardOutput = ""
        $standardOutputDrain = "TIMEOUT"
        try {
            if ($standardOutputTask.Wait($transportFailureDrainWaitMilliseconds)) {
                $standardOutput = $standardOutputTask.GetAwaiter().GetResult()
                $standardOutputDrain = "COMPLETE"
            }
        }
        catch {
            $standardOutputDrain = "FAULTED"
        }

        $standardError = ""
        $standardErrorDrain = "TIMEOUT"
        try {
            if ($standardErrorTask.Wait($transportFailureDrainWaitMilliseconds)) {
                $standardError = $standardErrorTask.GetAwaiter().GetResult()
                $standardErrorDrain = "COMPLETE"
            }
        }
        catch {
            $standardErrorDrain = "FAULTED"
        }

        $stdinCloseExceptionType = $null
        if ($null -ne $stdinCloseException) {
            $stdinCloseExceptionType = $stdinCloseException.GetType().FullName
        }
        $childWaitExceptionType = $null
        if ($null -ne $childWaitException) {
            $childWaitExceptionType = $childWaitException.GetType().FullName
        }
        $childKillExceptionType = $null
        if ($null -ne $childKillException) {
            $childKillExceptionType = $childKillException.GetType().FullName
        }
        $childReapExceptionType = $null
        if ($null -ne $childReapException) {
            $childReapExceptionType = $childReapException.GetType().FullName
        }

        $transportDiagnostic = ConvertTo-Json -Compress -Depth 3 -InputObject ([ordered]@{
            schema = "mrie.security_python_transport_failure.v1"
            stage = $transportFailureStage
            confirmed_stdin_bytes = [long]$confirmedStdinByteCount
            invocation_bytes = [long]$invocationBytes.Length
            child_reaped = [bool]$childReaped
            child_exit_code = $childExitCode
            child_kill_attempted = [bool]$childKillAttempted
            child_kill_succeeded = [bool]$childKillSucceeded
            stdout_drain = $standardOutputDrain
            stderr_drain = $standardErrorDrain
            standard_output_text_utf8_base64 = [Convert]::ToBase64String(
                $utf8NoBom.GetBytes([string]$standardOutput)
            )
            standard_error_text_utf8_base64 = [Convert]::ToBase64String(
                $utf8NoBom.GetBytes([string]$standardError)
            )
            exception_type = $transportFailureException.GetType().FullName
            exception_hresult = [int]$transportFailureException.HResult
            exception_message_utf8_base64 = [Convert]::ToBase64String(
                $utf8NoBom.GetBytes([string]$transportFailureException.Message)
            )
            stdin_close_exception_type = $stdinCloseExceptionType
            child_wait_exception_type = $childWaitExceptionType
            child_kill_exception_type = $childKillExceptionType
            child_reap_exception_type = $childReapExceptionType
        })
        throw "Security Python invocation transport failed: $transportDiagnostic"
    }
    finally {
        if ($processStarted -and -not $stdinCloseAttempted) {
            try {
                $process.StandardInput.Close()
            }
            catch {
                # The active exception remains authoritative.
            }
        }
        $process.Dispose()
    }
}

function Write-Utf8StandardError {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Text
    )

    if ($Text.Length -eq 0) {
        return
    }
    $bytes = $utf8.GetBytes($Text)
    $stream = [Console]::OpenStandardError()
    $stream.Write($bytes, 0, $bytes.Length)
    $stream.Flush()
}

function Get-IrS1OrdinalIndexAfter {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Text,

        [Parameter(Mandatory = $true)]
        [string]$Marker,

        [Parameter(Mandatory = $true)]
        [int]$PredecessorIndex
    )

    if ($PredecessorIndex -lt 0) {
        return -1
    }
    return $Text.IndexOf(
        $Marker,
        $PredecessorIndex + 1,
        [StringComparison]::Ordinal
    )
}

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}

function Test-IrS1EntryContracts {
    $irS1FrozenFileContracts = @(
        @{
            Path = Join-Path $projectRoot "scripts\invoke_ir_r1_offline_verification.ps1"
            ByteCount = [long]243634
            Sha256 = "7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9"
        },
        @{
            Path = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"
            ByteCount = [long]435826
            Sha256 = "27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE"
        },
        @{
            Path = Join-Path $projectRoot "tests\test_ir_s1_boundary_adversarial.py"
            ByteCount = [long]503426
            Sha256 = "3A0D1134753152438FF21CCEAC2EE9D1C7A4815CEC29D0571055E0B70DBF7378"
        }
    )
    foreach ($frozenFileContract in $irS1FrozenFileContracts) {
        $frozenPath = [string]$frozenFileContract.Path
        if (-not (Test-Path -LiteralPath $frozenPath -PathType Leaf)) {
            throw "IR-S1 frozen file is unavailable: '$frozenPath'."
        }
        $frozenInfo = Get-Item -LiteralPath $frozenPath
        if ($frozenInfo.Length -ne [long]$frozenFileContract.ByteCount) {
            throw "IR-S1 frozen file byte count differs from the reviewed identity."
        }
        $frozenSha256 = (
            Get-FileHash -LiteralPath $frozenPath -Algorithm SHA256
        ).Hash.ToUpperInvariant()
        if ($frozenSha256 -cne [string]$frozenFileContract.Sha256) {
            throw "IR-S1 frozen file SHA-256 differs from the reviewed identity."
        }
    }

    $irS1EntryContracts = @(
        @{
            Path = Join-Path $projectRoot "scripts\invoke_ir_r1_offline_verification.ps1"
            ExpectedCommandCount = 37
            Parameters = @("Mode", "Scenario", "RehearsalId", "UnexpectedArguments")
            AllowedCommands = @(
                "Add-CheckedMonotonicTicks",
                "Add-RetainedPathIdentity",
                "Add-Type",
                "Assert-ExactProperties",
                "Assert-IrS1CapacityContract",
                "Assert-IrS1StateCapacity",
                "Assert-NoReparseChain",
                "Assert-RetainedPathIdentities",
                "Compare-Object",
                "Compare-IrS1UnicodeScalarString",
                "ConvertFrom-Json",
                "ConvertTo-CanonicalBytes",
                "ConvertTo-CheckedMonotonicTicks",
                "ConvertTo-CommandArgument",
                "ConvertTo-IrS1CanonicalJson",
                "ForEach-Object",
                "Get-IrS1RecordContractManifest",
                "Get-IrS1CapacityContract",
                "Get-Item",
                "Get-Sha256Hex",
                "Join-Path",
                "Measure-Object",
                "New-CoordinatorFailureDiagnostic",
                "New-GoverningIdentityRecord",
                "New-IrS1CommandDescriptor",
                "New-IrS1CanonicalCapacitySentinel",
                "New-Object",
                "Out-Null",
                "Read-StrictJson",
                "Release-RetainedPathIdentity",
                "Resolve-Path",
                "Set-StrictMode",
                "Sort-Object",
                "Start-Sleep",
                "Wait-ForEvidence",
                "Where-Object",
                "Write-CreateOnceJson"
            )
        },
        @{
            Path = Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"
            ExpectedCommandCount = 81
            Parameters = @("Mode", "RequestPath", "UnexpectedArguments")
            AllowedCommands = @(
                "Add-CheckedMonotonicTicks",
                "Add-CoordinatorCommandEvidence",
                "Add-EvidenceProvenance",
                "Add-RetainedPathIdentity",
                "Add-Type",
                "Assert-ExactProperties",
                "Assert-IrS1BatchCapacity",
                "Assert-IrS1CapacityContract",
                "Assert-IrS1RetainedIdentityCapacity",
                "Assert-IrS1SampleCapacity",
                "Assert-IrS1StateCapacity",
                "Assert-FakePolicyBackend",
                "Assert-NoReparseChain",
                "Assert-RetainedPathIdentities",
                "Assert-SafeIdentifier",
                "Assert-ValidStopRequest",
                "Compare-Object",
                "Compare-IrS1UnicodeScalarString",
                "ConvertFrom-Json",
                "ConvertTo-BrokerDiagnosticScalarMessage",
                "ConvertTo-CanonicalBytes",
                "ConvertTo-CheckedMonotonicTicks",
                "ConvertTo-IrS1CanonicalJson",
                "Ensure-ProcessTempCleanup",
                "ForEach-Object",
                "Get-FakePolicyFingerprints",
                "Get-FileSha256",
                "Get-IrS1RecordContractManifest",
                "Get-IrS1CapacityContract",
                "Get-RetainedCommandBinding",
                "Get-Item",
                "Get-Sha256Hex",
                "Invoke-CommandTimeoutContainment",
                "Invoke-CommandTimeoutOutcome",
                "Invoke-ContinuousChildMonitoring",
                "Invoke-FakeDriftInjection",
                "Invoke-FakePolicyTamperProof",
                "Invoke-MutateThenThrowFixture",
                "Invoke-TerminateFirstBoundedJobReconciliation",
                "Invoke-SyntheticCapacityBoundarySamples",
                "Join-Path",
                "Measure-Object",
                "New-BrokerFailureDiagnostic",
                "New-DriftedFakeBackend",
                "New-CommandTimeoutResult",
                "New-ActiveCommandDeadlineContext",
                "New-FakeBackend",
                "New-FakeMutationOperation",
                "New-FakeRule",
                "New-IrS1CanonicalCapacitySentinel",
                "New-Object",
                "Out-Null",
                "Publish-CommandDeadlineForBinding",
                "Read-StrictBytes",
                "Read-StrictJson",
                "Release-RetainedPathIdentity",
                "Remove-ExactSyntheticDestination",
                "Remove-FakeInstances",
                "Resolve-Path",
                "Resolve-ActiveCommandDeadline",
                "Resolve-RecordContract",
                "Set-StrictMode",
                "Sort-Object",
                "Start-Sleep",
                "Stop-And-ReconcileJob",
                "Test-ProcessIdentityAlive",
                "Use-DeadlineTransitionPermit",
                "Wait-UntilIrS1MonotonicTicks",
                "Wait-ForCommandPathOrLoss",
                "Wait-ForPathOrLoss",
                "Where-Object",
                "Write-ContinuousRevalidationSample",
                "Write-ContinuousRevalidationBatch",
                "Write-CreateOnceJson",
                "Write-CreateOnceJsonBeforeDeadline",
                "Write-EvidenceInventory",
                "Write-FakeRuleDisposition",
                "Write-MonitorOverrunEvidence",
                "Write-BrokerFailureDiagnosticToStandardError",
                "Write-ReplaceJson",
                "Write-Terminal"
            )
        }
    )
    $irS1ForbiddenCommands = @(
        "Get-NetFirewallRule",
        "New-NetFirewallRule",
        "Set-NetFirewallRule",
        "Remove-NetFirewallRule",
        "Get-NetFirewallProfile",
        "Set-NetFirewallProfile",
        "Get-NetFirewallPortFilter",
        "Get-NetFirewallAddressFilter",
        "Get-Service",
        "Set-Service",
        "Start-Service",
        "Stop-Service",
        "Restart-Service",
        "Invoke-WebRequest",
        "Invoke-RestMethod",
        "Test-NetConnection",
        "Resolve-DnsName",
        "nslookup.exe",
        "netsh.exe",
        "curl.exe"
    )
    $irS1ForbiddenTextPatterns = @(
        "(?i)System\.Net\.(Sockets|Dns|Http)",
        "(?i)System\.ServiceProcess",
        "(?i)System\.Management\.ManagementObject",
        "(?i)-ComObject\b",
        "(?i)\[(wmi|wmiclass)\]",
        "(?i)Start-Process[^\r\n]*-Verb\s+RunAs",
        "(?i)query[12]\.finance\.yahoo\.com",
        "(?i)data[\\/]+raw[\\/]+yahoo",
        "(?i)data[\\/]+private",
        "(?i)(?<![A-Za-z0-9_])M:[\\/]"
    )

    foreach ($entryContract in $irS1EntryContracts) {
        $entryPath = [string]$entryContract.Path
        if (-not (Test-Path -LiteralPath $entryPath -PathType Leaf)) {
            throw "IR-S1 exact entry path is unavailable: '$entryPath'."
        }
        $parseTokens = $null
        $parseErrors = $null
        $entryAst = [System.Management.Automation.Language.Parser]::ParseFile(
            $entryPath,
            [ref]$parseTokens,
            [ref]$parseErrors
        )
        if (@($parseErrors).Count -ne 0) {
            throw "IR-S1 exact entry path does not parse cleanly: '$entryPath'."
        }
        if ($null -ne $entryAst.DynamicParamBlock) {
            throw "IR-S1 exact entry path may not define dynamic parameters."
        }
        $typeDefinitions = @(
            $entryAst.FindAll(
                {
                    param($node)
                    $node -is [System.Management.Automation.Language.TypeDefinitionAst]
                },
                $true
            )
        )
        if ($typeDefinitions.Count -ne 0) {
            throw "IR-S1 exact entry path may not define PowerShell types."
        }
        $paramBlockAttributes = @($entryAst.ParamBlock.Attributes)
        $cmdletBindingReflectionType = if ($paramBlockAttributes.Count -eq 1) {
            $paramBlockAttributes[0].TypeName.GetReflectionType()
        }
        else {
            $null
        }
        if (
            $paramBlockAttributes.Count -ne 1 -or
            $paramBlockAttributes[0] -isnot
                [System.Management.Automation.Language.AttributeAst] -or
            $paramBlockAttributes[0].TypeName.FullName -cne "CmdletBinding" -or
            $paramBlockAttributes[0].Extent.Text -cne '[CmdletBinding()]' -or
            -not [object]::ReferenceEquals(
                $cmdletBindingReflectionType,
                [System.Management.Automation.CmdletBindingAttribute]
            )
        ) {
            throw "IR-S1 exact entry path CmdletBinding identity differs from the built-in contract."
        }
        $parameterAsts = @($entryAst.ParamBlock.Parameters)
        $actualParameters = @(
            $parameterAsts | ForEach-Object { $_.Name.VariablePath.UserPath }
        )
        $expectedParameters = @([string[]]$entryContract.Parameters)
        if ($actualParameters.Count -ne $expectedParameters.Count) {
            throw "IR-S1 exact entry path exposes an unexpected caller parameter: '$entryPath'."
        }
        for ($parameterIndex = 0; $parameterIndex -lt $expectedParameters.Count; $parameterIndex++) {
            if ($actualParameters[$parameterIndex] -cne $expectedParameters[$parameterIndex]) {
                throw "IR-S1 exact entry path parameter order differs from the reviewed contract: '$entryPath'."
            }
        }

        $unexpectedParameter = $parameterAsts[$parameterAsts.Count - 1]
        if ($unexpectedParameter.Name.VariablePath.UserPath -cne "UnexpectedArguments") {
            throw "IR-S1 exact entry path must end with the reviewed residual-input parameter."
        }
        $unexpectedParameterAttributes = @(
            $unexpectedParameter.Attributes |
                Where-Object { $_ -is [System.Management.Automation.Language.AttributeAst] }
        )
        $unexpectedTypeConstraints = @(
            $unexpectedParameter.Attributes |
                Where-Object { $_ -is [System.Management.Automation.Language.TypeConstraintAst] }
        )
        if (
            $unexpectedParameterAttributes.Count -ne 1 -or
            $unexpectedTypeConstraints.Count -ne 1 -or
            $unexpectedTypeConstraints[0].TypeName.FullName -cne "object[]"
        ) {
            throw "IR-S1 residual-input parameter attributes differ from the reviewed object-array contract."
        }
        $remainingArgumentsAttribute = $unexpectedParameterAttributes[0]
        if (
            $remainingArgumentsAttribute.TypeName.FullName -cne "Parameter" -or
            $remainingArgumentsAttribute.PositionalArguments.Count -ne 0 -or
            $remainingArgumentsAttribute.NamedArguments.Count -ne 1 -or
            $remainingArgumentsAttribute.NamedArguments[0].ArgumentName -cne
                "ValueFromRemainingArguments" -or
            $remainingArgumentsAttribute.NamedArguments[0].Argument -isnot
                [System.Management.Automation.Language.VariableExpressionAst] -or
            $remainingArgumentsAttribute.NamedArguments[0].Argument.VariablePath.UserPath -cne "true" -or
            $remainingArgumentsAttribute.NamedArguments[0].Argument.Extent.Text -cne '$true'
        ) {
            throw "IR-S1 residual-input parameter must use the one exact remaining-arguments attribute."
        }
        if (
            $unexpectedParameter.DefaultValue -isnot
                [System.Management.Automation.Language.ArrayExpressionAst] -or
            $unexpectedParameter.DefaultValue.Extent.Text -cne '@()' -or
            $unexpectedParameter.DefaultValue.SubExpression.Statements.Count -ne 0
        ) {
            throw "IR-S1 residual-input parameter must use the exact empty-array default."
        }

        $aliasAttributes = @()
        $remainingArgumentsAttributes = @()
        foreach ($parameterAst in $parameterAsts) {
            foreach ($attributeAst in @(
                $parameterAst.Attributes |
                    Where-Object { $_ -is [System.Management.Automation.Language.AttributeAst] }
            )) {
                $expectedAttributeReflectionType = switch -CaseSensitive (
                    $attributeAst.TypeName.FullName
                ) {
                    "Alias" {
                        [System.Management.Automation.AliasAttribute]
                    }
                    "Parameter" {
                        [System.Management.Automation.ParameterAttribute]
                    }
                    "ValidateSet" {
                        [System.Management.Automation.ValidateSetAttribute]
                    }
                    "ValidatePattern" {
                        [System.Management.Automation.ValidatePatternAttribute]
                    }
                    "ValidateNotNullOrEmpty" {
                        [System.Management.Automation.ValidateNotNullOrEmptyAttribute]
                    }
                    default {
                        $null
                    }
                }
                if (
                    $null -eq $expectedAttributeReflectionType -or
                    -not [object]::ReferenceEquals(
                        $attributeAst.TypeName.GetReflectionType(),
                        $expectedAttributeReflectionType
                    )
                ) {
                    throw "IR-S1 exact entry path attribute identity differs from the built-in contract."
                }
                if (
                    [regex]::IsMatch(
                        $attributeAst.TypeName.FullName,
                        '(?i)(^|\.)Alias(Attribute)?$'
                    )
                ) {
                    $aliasAttributes += $attributeAst
                }
                if (@(
                    $attributeAst.NamedArguments |
                        Where-Object { $_.ArgumentName -ieq "ValueFromRemainingArguments" }
                ).Count -ne 0) {
                    $remainingArgumentsAttributes += $attributeAst
                }
            }
        }
        if ($aliasAttributes.Count -ne 0) {
            throw "IR-S1 exact entry path exposes a prohibited parameter alias."
        }
        if (
            $remainingArgumentsAttributes.Count -ne 1 -or
            -not [object]::ReferenceEquals(
                $remainingArgumentsAttributes[0],
                $remainingArgumentsAttribute
            )
        ) {
            throw "IR-S1 exact entry path exposes an unreviewed catch-all input surface."
        }

        $automaticArgsReferences = @(
            $entryAst.FindAll(
                {
                    param($node)
                    $node -is [System.Management.Automation.Language.VariableExpressionAst] -and
                        $node.VariablePath.UserPath -ieq "args"
                },
                $true
            )
        )
        if ($automaticArgsReferences.Count -ne 0) {
            throw "IR-S1 exact entry path may not read the strict-mode-unsafe automatic args variable."
        }

        $topLevelStatements = @($entryAst.EndBlock.Statements)
        $residualInputGuards = @(
            $entryAst.FindAll(
                {
                    param($node)
                    $node -is [System.Management.Automation.Language.IfStatementAst] -and
                        $node.Extent.Text -match '\$UnexpectedArguments'
                },
                $true
            )
        )
        if (
            $topLevelStatements.Count -lt 4 -or
            $residualInputGuards.Count -ne 1 -or
            -not [object]::ReferenceEquals($topLevelStatements[2], $residualInputGuards[0]) -or
            $residualInputGuards[0].Clauses.Count -ne 1 -or
            $null -ne $residualInputGuards[0].ElseClause -or
            $residualInputGuards[0].Clauses[0].Item1.Extent.Text -cne
                '$UnexpectedArguments.Count -ne 0' -or
            $residualInputGuards[0].Clauses[0].Item2.Statements.Count -ne 1 -or
            $residualInputGuards[0].Clauses[0].Item2.Statements[0] -isnot
                [System.Management.Automation.Language.ThrowStatementAst] -or
            $residualInputGuards[0].Clauses[0].Item2.Statements[0].Pipeline.Extent.Text -cne
                '"Unexpected positional arguments are prohibited."'
        ) {
            throw "IR-S1 exact entry path residual-input guard differs from the reviewed pre-state contract."
        }
        $commandAsts = @(
            $entryAst.FindAll(
                {
                    param($node)
                    $node -is [System.Management.Automation.Language.CommandAst]
                },
                $true
            )
        )
        if (@($commandAsts | Where-Object { $null -eq $_.GetCommandName() }).Count -ne 0) {
            throw "IR-S1 exact entry path contains a dynamic or unresolved command invocation."
        }
        $commandNames = @($commandAsts | ForEach-Object { $_.GetCommandName() } | Sort-Object -Unique)
        $allowedCommands = @([string[]]$entryContract.AllowedCommands | Sort-Object -Unique)
        if (
            $commandNames.Count -ne [int]$entryContract.ExpectedCommandCount -or
            $allowedCommands.Count -ne [int]$entryContract.ExpectedCommandCount -or
            (Compare-Object -ReferenceObject $allowedCommands -DifferenceObject $commandNames)
        ) {
            throw "IR-S1 exact entry path command inventory differs from the reviewed allowlist."
        }
        foreach ($forbiddenCommand in $irS1ForbiddenCommands) {
            if ($commandNames -icontains $forbiddenCommand) {
                throw "IR-S1 exact entry path contains a forbidden host or network command."
            }
        }
        $entryText = [System.IO.File]::ReadAllText($entryPath, [System.Text.Encoding]::UTF8)
        $nativeLibraries = @(
            [regex]::Matches($entryText, 'DllImport\("([^"]+)"') |
                ForEach-Object { $_.Groups[1].Value } |
                Sort-Object -Unique
        )
        if ($nativeLibraries.Count -ne 1 -or $nativeLibraries[0] -cne "kernel32.dll") {
            throw "IR-S1 exact entry path native dependency inventory is not kernel32-only."
        }
        foreach ($forbiddenPattern in $irS1ForbiddenTextPatterns) {
            if ([regex]::IsMatch($entryText, $forbiddenPattern)) {
                throw "IR-S1 exact entry path contains a forbidden host, network, or destination surface."
            }
        }
    }

    $coordinatorText = [System.IO.File]::ReadAllText(
        (Join-Path $projectRoot "scripts\invoke_ir_r1_offline_verification.ps1"),
        [System.Text.Encoding]::UTF8
    )
    $brokerText = [System.IO.File]::ReadAllText(
        (Join-Path $projectRoot "scripts\ir_r1_no_egress_broker.ps1"),
        [System.Text.Encoding]::UTF8
    )
    foreach ($recordContractSourceText in @($coordinatorText, $brokerText)) {
        if (
            -not $recordContractSourceText.Contains(
                '$compactRecordContractBytes.Length -ne 5086'
            ) -or
            -not $recordContractSourceText.Contains(
        '0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A'
            ) -or
            -not $recordContractSourceText.Contains(
        'A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800'
            ) -or
            $recordContractSourceText.Contains(
                '585B1EA947E2E499D97AF3EE3D0C0BF445BDC04E34E93389E96A1CCA50E3927E'
            ) -or
            $recordContractSourceText.Contains(
                '815F0F06D002544F4888D24A9DA1679B961A126F6B363A1EE8512338C9A2E0F9'
            )
        ) {
            throw "IR-S1 entry source lacks the exact current record-contract identities."
        }
        if (
            -not $recordContractSourceText.Contains(
                '$ordinaryMaxBatchesPerCommand = [long][System.Math]::Ceiling('
            ) -or
            -not $recordContractSourceText.Contains(
                '$capacityFixtureMaxBatchesPerCommand = [long][System.Math]::Ceiling('
            ) -or
            -not $recordContractSourceText.Contains(
                '$maxBatchesPerCommand = [long][System.Math]::Max('
            ) -or
            -not $recordContractSourceText.Contains(
                '$maxSamples -ne $capacityMaximumSamplesPerCommand'
            ) -or
            -not $recordContractSourceText.Contains(
                '$ordinaryMaxBatchesPerCommand -ne 1'
            ) -or
            -not $recordContractSourceText.Contains(
                '$capacityFixtureMaxBatchesPerCommand -ne 2'
            ) -or
            -not $recordContractSourceText.Contains(
                '$maxBatchesPerCommand -ne $capacityMaximumBatchesPerCommand'
            ) -or
            $recordContractSourceText.Contains(
                '$maxSamples -gt $capacityMaximumSamplesPerCommand'
            )
        ) {
            throw "IR-S1 entry source does not bind the exact half-open sample and batch capacity."
        }
    }
    $fixtureDeadlineScenarioPartitionsText = @'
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
'@
    foreach ($deadlinePartitionSourceText in @($coordinatorText, $brokerText)) {
        if (
            ([regex]::Matches(
                $deadlinePartitionSourceText,
                [regex]::Escape($fixtureDeadlineScenarioPartitionsText)
            )).Count -ne 1
        ) {
            throw "IR-S1 entry source does not bind the exact fixture deadline partitions."
        }
    }
    $coordinatorDeadlineDurationPolicyText = @'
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
'@
    $brokerDeadlineDurationPolicyText = @'
$expectedCommandDeadlineDurationMilliseconds = if (
    [string]$payload.scenario -ceq "batch_flush_deadline_crossing"
) {
    $batchFlushFixtureDeadlineMilliseconds
}
elseif (
    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios
) {
    $transitionFixtureDeadlineMilliseconds
}
elseif (
    [string]$payload.scenario -in $shortFixtureDeadlineScenarios
) {
    $shortFixtureDeadlineMilliseconds
}
else {
    $commandMaximumDurationMilliseconds
}
$expectedCommandDeadlinePolicy = if (
    [string]$payload.scenario -in $shortFixtureDeadlineScenarios -or
    [string]$payload.scenario -in $transitionFixtureDeadlineScenarios
) {
    "AUTHORIZED_SHORTER_FIXTURE"
}
else {
    "UNIVERSAL_MAXIMUM"
}
'@
    if (
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($coordinatorDeadlineDurationPolicyText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($brokerDeadlineDurationPolicyText)
        )).Count -ne 1
    ) {
        throw "IR-S1 entry source does not bind the exact fixture deadline duration and policy partitions."
    }
    if (
        -not $coordinatorText.Contains('$recordContractBytes.Length -ne 10857') -or
        -not $brokerText.Contains('$expectedRecordContractBytes.Length -ne 10857')
    ) {
        throw "IR-S1 entry source lacks its exact expanded record-contract length expression."
    }
    $requiredCoordinatorDeadlineText = @(
        '$commandMaximumDurationMilliseconds = 10000',
        '$firstCommandReadinessTimeoutMilliseconds = 8000',
        '$jobReconciliationTimeoutMilliseconds = 5000',
        '$monitorOverrunReconciliationTimeoutMilliseconds = 1000',
        '$failurePublicationExitBudgetMilliseconds = 13000',
        '$commandDescriptorSchema = "mrie.ir_s1_command_descriptor.v1"',
        '$deadlineTransitionPermitSchema = "mrie.ir_s1_deadline_transition_permit.v2"',
        '$childIdentityScheme = "PID_AND_PROCESS_CREATION_FILETIME_UTC"',
        '$frozenCommandCreationFlags = 134218756',
        '$shortFixtureDeadlineMilliseconds = 2500',
        '$transitionFixtureDeadlineMilliseconds = 9000',
        '$batchFlushFixtureDeadlineMilliseconds = 6000',
        '$shortFixtureDeadlineScenarioRegistrySha256 = "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB"',
        '$transitionFixtureDeadlineScenarioRegistrySha256 = "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"',
        '$continuousCadenceMilliseconds = 500',
        '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"',
        '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"',
        '"[System.Threading.Thread]::Sleep(1500)"',
        '"[System.Threading.Thread]::Sleep(8000)"',
        '"command_timeout",',
        '"deadline_cadence_collision"',
        '"completion_handoff_deadline_crossing"',
        '$capacityMaximumSamplesPerCommand = 20',
        '$capacityMaximumSamplesTotal = 40',
        '$capacitySamplesPerBatch = 20',
        '$capacityFixtureSamplesPerBatch = 19',
        '$fullBatchFixtureSamplesPerBatch = 10',
        '$capacityMaximumBatchesPerCommand = 2',
        '$capacityMaximumBatchesTotal = 4',
        '$ordinaryMaxBatchesPerCommand = [long][System.Math]::Ceiling(',
        '$capacityFixtureMaxBatchesPerCommand = [long][System.Math]::Ceiling(',
        '($capacitySamplesPerBatch * $continuousCadenceMilliseconds) -ne',
        '($capacityFixtureSamplesPerBatch + 1) -ne $maxSamples',
        '$capacityMaximumInventoryMembers = 53',
        '$capacityMaximumFinalJsonRecords = 56',
        '$capacityHardRootEntryCap = 60',
        '$capacityCalculatedEvidenceBytes = 3705017',
        '$capacityCalculatedBrokerRetainedIdentityMax = 81',
        '$capacityFixtureBrokerRetainedIdentityPeak = 66',
        '$capacityFixtureCoordinatorRetainedIdentityPeak = 56',
        '$capacityFixtureAggregateHandlePeakWithAuxiliary = 154',
        '$capacityFixtureInventoryMembers = 38',
        '$capacityFixtureFinalJsonRecords = 41',
        '$capacityFixtureFinalPhaseByteBound = 2556750',
        '$calculatedFixtureInventoryBytes -ne 25382',
        '$capacityMaximumDerivedPathCharacters = 228',
        'Assert-IrS1CapacityContract',
        'Assert-IrS1StateCapacity',
        'New-IrS1CanonicalCapacitySentinel',
        '"deadline_revalidation_crossing"',
        '"delayed_permit_consumption"',
        '"deadline_permit_binding_mismatch"',
        '"batch_flush_deadline_crossing"',
        '"inventory_seal_failure"',
        '"command_descriptor_mutation"',
        '"child_identity_replay"',
        '"next_deadline_transition_pause"',
        '"posttermination_observation_failure"',
        '"job_reconciliation_nonconvergence"',
        'command_deadline_duration_milliseconds = $commandDeadlineDurationMilliseconds',
        'command_maximum_duration_milliseconds = $commandMaximumDurationMilliseconds',
        '$immediatePreResumeTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()',
        '$immediatePreResumeTicks -ge $deadlineTicks',
        '$currentChild.Resume()',
        'admitted_monotonic_ticks = $outputAdmissionTicks.ToString()',
        'deadline_expired = $false',
        'mrie.ir_s1_bounded_command_output.v3',
        'mrie.ir_s1_command_complete.v3'
        'mrie.ir_s1_suspended_child.v2'
        'mrie.ir_s1_start_lease_consumed.v2'
        'coordinator_preinventory_writes_closed = $true'
    )
    foreach ($requiredText in $requiredCoordinatorDeadlineText) {
        if (-not $coordinatorText.Contains($requiredText)) {
            throw "IR-S1 coordinator lacks a required universal command-deadline invariant."
        }
    }
    if (
        $coordinatorText.IndexOf('$immediatePreResumeTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()') -ge
            $coordinatorText.IndexOf('$currentChild.Resume()') -or
        $coordinatorText -match '\[long\]\$TimeoutDeadline\s*=\s*0|\$timeoutDeadline\b'
    ) {
        throw "IR-S1 coordinator exposes an optional deadline or resumes before deadline precedence."
    }
    $predecessorRetainedHashText = @'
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
'@
    if (
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($predecessorRetainedHashText)
        )).Count -ne 1 -or
        $coordinatorText.Contains('Get-FileSha256')
    ) {
        throw "IR-S1 coordinator predecessor hashing is not bound to retained bytes."
    }
    $failurePublicationBudgetText = @'
if (
    $failurePublicationExitBudgetMilliseconds -ne
        ($monitorOverrunReconciliationTimeoutMilliseconds +
            (2 * $jobReconciliationTimeoutMilliseconds) + 2000) -or
    $failurePublicationExitBudgetMilliseconds -le $jobReconciliationTimeoutMilliseconds
) {
    throw "The failure-publication exit budget is inconsistent."
}
'@
    $failureStopPublicationText = @'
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
'@
    $failurePublicationWaitText = @'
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
'@
    $failureStopPublicationIndex = $coordinatorText.IndexOf($failureStopPublicationText)
    $failurePublicationWaitIndex = $coordinatorText.IndexOf($failurePublicationWaitText)
    if (
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($failurePublicationBudgetText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($failureStopPublicationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($failurePublicationWaitText)
        )).Count -ne 1 -or
        $failureStopPublicationIndex -lt 0 -or
        $failurePublicationWaitIndex -le $failureStopPublicationIndex -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$failurePublicationExitBudgetMilliseconds = 13000')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$monitorOverrunReconciliationTimeoutMilliseconds +' + "`n" +
                '            (2 * $jobReconciliationTimeoutMilliseconds) + 2000')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$failurePublicationExitBudgetMilliseconds -le $jobReconciliationTimeoutMilliseconds')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$brokerProcess.WaitForExit($failurePublicationExitBudgetMilliseconds)')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$brokerProcess.WaitForExit(5000)')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$continuousCadenceMilliseconds = 500')
        )).Count -ne 1
    ) {
        throw "IR-S1 coordinator failure-publication exit budget is not exact."
    }
    $descriptorCloneText = @'
                $publishedDescriptor = [ordered]@{}
                foreach ($descriptorKey in @($commandDescriptor.Keys)) {
                    $publishedDescriptor[[string]$descriptorKey] = $commandDescriptor[$descriptorKey]
                }
                $publishedDescriptor.arguments = @($arguments[0..3]) + @("[System.Threading.Thread]::Sleep(1501)")
'@
    if (
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($descriptorCloneText)
        )).Count -ne 1 -or
        $coordinatorText.Contains('$commandDescriptor.PSObject.Properties') -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('[MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 1')
        )).Count -ne 3
    ) {
        throw "IR-S1 coordinator does not preserve the exact suspended-child descriptor or sole-member binding."
    }

    $requiredBrokerDeadlineText = @(
        '$commandMaximumDurationMilliseconds = 10000',
        '$firstCommandReadinessTimeoutMilliseconds = 8000',
        '$jobReconciliationTimeoutMilliseconds = 5000',
        'mrie.ir_s1_command_descriptor.v1',
        'mrie.ir_s1_deadline_transition_permit.v2',
        'PID_AND_PROCESS_CREATION_FILETIME_UTC',
        '$shortFixtureDeadlineMilliseconds = 2500',
        '$transitionFixtureDeadlineMilliseconds = 9000',
        '$batchFlushFixtureDeadlineMilliseconds = 6000',
        '$shortFixtureDeadlineScenarioRegistrySha256 = "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB"',
        '$transitionFixtureDeadlineScenarioRegistrySha256 = "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"',
        '$monitorOverrunForcedObservationMilliseconds = 5500',
        '$monitorOverrunReconciliationTimeoutMilliseconds = 1000',
        '$monitorOverrunPublicationReserveMilliseconds = 1000',
        '$monitorOverrunRequiredBudgetMilliseconds = 7500',
        '$continuousCadenceMilliseconds = 500',
        '"WINDOWS_POWERSHELL_SHORT_1500MS_V1"',
        '"WINDOWS_POWERSHELL_OVERRUN_8000MS_V1"',
        '"[System.Threading.Thread]::Sleep(1500)"',
        '"[System.Threading.Thread]::Sleep(8000)"',
        'Wait-ForCommandPathOrLoss',
        'Get-RetainedCommandBinding',
        'Publish-CommandDeadlineForBinding',
        'START_LEASE_RESPONSE_WAIT',
        'COMMAND_COMPLETION_WAIT',
        'BEFORE_PRESTART_PUBLICATION',
        'BEFORE_START_LEASE_PUBLICATION',
        'AFTER_MONITOR_RETURN',
        'AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF',
        'IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE',
        'IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE',
        'Resolve-ActiveCommandDeadline',
        'Use-DeadlineTransitionPermit',
        'Wait-UntilIrS1MonotonicTicks',
        '$context.DeadlineIdentity.ReadAllBytes($maxRecordBytes)',
        'FLUSH_CROSSED_DEADLINE_NOT_ADMITTED',
        'PREDEADLINE_UNCOMMITTED_DIAGNOSTIC',
        '$capacityRetainedIdentityCapPerProcess = 128',
        '$capacityAuxiliaryHandleCapPerProcess = 16',
        '$capacityAggregateSupervisoryHandleCap = 288',
        'MAXIMUM_MONOTONIC_DEADLINE_EXPIRED',
        'no_post_deadline_sequence_proof_sha256',
        'post_deadline_sample_admitted = $false',
        'post_deadline_terminal_outcome_admitted = $false',
        'mrie.ir_s1_command_deadline.v5',
        'mrie.ir_s1_command_timeout_observed.v5',
        'mrie.ir_s1_continuous_revalidation_batch.v2',
        'mrie.ir_s1_monitor_overrun.v6',
        'mrie.ir_s1_start_lease.v3',
        'mrie.ir_s1_fake_policy_cleanup.v4',
        'mrie.ir_s1_broker_cleanup_ready.v3',
        'mrie.ir_s1_boundary_tool_rehearsal.v8',
        '$capacityMaximumSamplesPerCommand = 20',
        '$capacityMaximumSamplesTotal = 40',
        '$capacitySamplesPerBatch = 20',
        '$capacityFixtureSamplesPerBatch = 19',
        '$fullBatchFixtureSamplesPerBatch = 10',
        '$capacityMaximumBatchesPerCommand = 2',
        '$capacityMaximumBatchesTotal = 4',
        '$ordinaryMaxBatchesPerCommand = [long][System.Math]::Ceiling(',
        '$capacityFixtureMaxBatchesPerCommand = [long][System.Math]::Ceiling(',
        '($capacitySamplesPerBatch * $continuousCadenceMilliseconds) -ne',
        '($capacityFixtureSamplesPerBatch + 1) -ne $maxSamples',
        '$capacityMaximumInventoryMembers = 53',
        '$capacityMaximumFinalJsonRecords = 56',
        '$capacityHardRootEntryCap = 60',
        '$capacityCalculatedEvidenceBytes = 3705017',
        '$capacityCalculatedBrokerRetainedIdentityMax = 81',
        '$capacityFixtureBrokerRetainedIdentityPeak = 66',
        '$capacityFixtureCoordinatorRetainedIdentityPeak = 56',
        '$capacityFixtureAggregateHandlePeakWithAuxiliary = 154',
        '$capacityFixtureInventoryMembers = 38',
        '$capacityFixtureFinalJsonRecords = 41',
        '$capacityFixtureFinalPhaseByteBound = 2556750',
        '$calculatedFixtureInventoryBytes -ne 25382',
        '$capacityMaximumDerivedPathCharacters = 228',
        'Assert-IrS1CapacityContract',
        'Assert-IrS1StateCapacity',
        'New-IrS1CanonicalCapacitySentinel',
        'INVENTORY_SEALING',
        'TERMINAL_WRITING',
        'SYNTHETIC_CAPACITY_BOUNDARY',
        'ADMIT_CONTINUOUS_BATCH',
        'ISSUE_NEXT_COMMAND_DEADLINE',
        'ACCEPT_COMMAND_COMPLETION',
        'ACCEPT_SCENARIO_TERMINAL',
        'public static void Terminate(MrieIrS1BrokerJobHandle job, uint exitCode)',
        'TerminateJobObject(job, exitCode)',
        'termination_exit_code = 409',
        'fixture_child_terminated = $true'
        'Invoke-TerminateFirstBoundedJobReconciliation'
        '[MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)'
        'JOB_RECONCILIATION_NONCONVERGENCE'
        'INJECTED_POSTTERMINATION_OBSERVATION_FAILURE'
        'coordinator_preinventory_writes_closed = $true'
        'public void RevalidateActiveIdentity()'
        'WaitForSingleObject(retained, 0)'
        'child.RevalidateActiveIdentity()'
        '$childProcessIdentity.RevalidateActiveIdentity()'
        '$script:pendingNextCommandBinding.ChildProcessIdentity.RevalidateActiveIdentity()'
        '$commandBinding.ChildProcessIdentity.RevalidateActiveIdentity()'
    )
    foreach ($requiredText in $requiredBrokerDeadlineText) {
        if (-not $brokerText.Contains($requiredText)) {
            throw "IR-S1 broker lacks a required deadline-precedence or timeout-containment invariant."
        }
    }
    $absoluteWaitStart = $brokerText.IndexOf(
        "function Wait-UntilIrS1MonotonicTicks {",
        [System.StringComparison]::Ordinal
    )
    $absoluteWaitEnd = if ($absoluteWaitStart -ge 0) {
        $brokerText.IndexOf(
            "`nfunction Get-IrS1CapacityContract {",
            $absoluteWaitStart,
            [System.StringComparison]::Ordinal
        )
    }
    else { -1 }
    $absoluteWaitText = if (
        $absoluteWaitStart -ge 0 -and $absoluteWaitEnd -gt $absoluteWaitStart
    ) {
        $brokerText.Substring($absoluteWaitStart, $absoluteWaitEnd - $absoluteWaitStart)
    }
    else { "" }
    $absoluteWaitRequired = @(
        '$TargetTicks -le 0 -or $frequency -le 0',
        '$observedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()',
        'if ($observedTicks -ge $TargetTicks)',
        '$remainingTicks = $TargetTicks - $observedTicks',
        '[System.Math]::Ceiling(',
        '[System.Math]::Max(1, [System.Math]::Min(20, $remainingMilliseconds))'
    )
    if (
        $absoluteWaitText.Length -eq 0 -or
        @($absoluteWaitRequired | Where-Object { -not $absoluteWaitText.Contains($_) }).Count -ne 0 -or
        ([regex]::Matches($absoluteWaitText, '(?m)^\s*return\s*$')).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('Wait-UntilIrS1MonotonicTicks')
        )).Count -ne 7 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-TargetTicks ([long]$context.DeadlineTicks)')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-TargetTicks $CommandDeadlineTicks')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-TargetTicks ([long]$script:activeCommandDeadlineContext.DeadlineTicks)')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-TargetTicks ([long]$completionHandoffPermit.Permit.DeadlineTicks)')
        )).Count -ne 1 -or
        $brokerText.Contains(
            'Start-Sleep -Milliseconds ($commandDeadlineDurationMilliseconds + 100)'
        )
    ) {
        throw "IR-S1 broker absolute monotonic fixture wait contract is not exact."
    }
    if ($brokerText -match '\[long\]\$TimeoutDeadline\s*=\s*0|\$timeoutDeadline\b') {
        throw "IR-S1 broker exposes an optional or sentinel command deadline."
    }
    if (([regex]::Matches($brokerText, '\.RevalidateActiveIdentity\(\)')).Count -ne 4) {
        throw "IR-S1 broker does not prove exact-handle liveness at every suspended-child boundary."
    }
    if (([regex]::Matches(
        $brokerText,
        [regex]::Escape('$continuousCadenceMilliseconds = 500')
    )).Count -ne 2) {
        throw "IR-S1 broker cadence copies differ from the exact contract."
    }
$monitorOverrunBudgetGuardText = @'
if (
    $monitorOverrunForcedObservationMilliseconds -ne
        (($fullBatchFixtureSamplesPerBatch + 1) * $continuousCadenceMilliseconds) -or
    $monitorOverrunRequiredBudgetMilliseconds -ne
        ($monitorOverrunForcedObservationMilliseconds +
            $monitorOverrunReconciliationTimeoutMilliseconds +
            $monitorOverrunPublicationReserveMilliseconds) -or
    $monitorOverrunRequiredBudgetMilliseconds -ge $commandMaximumDurationMilliseconds
) {
    throw "The monitor-overrun containment budget is inconsistent."
}
'@
    $monitorOverrunEntryDeadlineText = @'
    if ($ObservedMonotonicTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $ObservedMonotonicTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $ObservedTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_ENTRY_DEADLINE"
    }
'@
    $monitorOverrunPreReconciliationText = @'
    $overrunReconciliationTicks = ConvertTo-CheckedMonotonicTicks `
        -Milliseconds $monitorOverrunReconciliationTimeoutMilliseconds
    $publicationReserveTicks = ConvertTo-CheckedMonotonicTicks `
        -Milliseconds $monitorOverrunPublicationReserveMilliseconds
    $latestSafeOverrunReconciliationStartTicks = (
        $CommandDeadlineTicks - $overrunReconciliationTicks - $publicationReserveTicks
    )
    if (
        $CommandDeadlineIssuedTicks -le 0 -or
        $latestSafeOverrunReconciliationStartTicks -le $CommandDeadlineIssuedTicks -or
        $SampleCount -lt 0
    ) {
        throw "Monitor-overrun containment received an invalid command budget."
    }
    $beforeOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($beforeOverrunReconciliationTicks -ge $CommandDeadlineTicks) {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $beforeOverrunReconciliationTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $ObservedTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_BEFORE_RECONCILIATION_DEADLINE"
    }
    if ($beforeOverrunReconciliationTicks -ge $latestSafeOverrunReconciliationStartTicks) {
        $script:failureDetail = "MONITOR_OVERRUN_RECONCILIATION_BUDGET_EXHAUSTED"
        throw "Monitor-overrun reconciliation cannot start within its reserved command-deadline budget."
    }
    $overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 409 `
        -Purpose "MONITOR_OVERRUN" `
        -BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds
'@
    $monitorOverrunPostReconciliationText = @'
    $script:monitorOverrunChildTerminated = $true
    $activeAtTerminalObservation = [int]$overrunReconciliation.active_processes_final
    $afterOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    if ($afterOverrunReconciliationTicks -ge $CommandDeadlineTicks) {
        $postReconciliationTerminalSignal = if ($activeAtTerminalObservation -eq 0) {
            "CHILD_EXITED"
        }
        else {
            $ObservedTerminalSignal
        }
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks $afterOverrunReconciliationTicks `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal $postReconciliationTerminalSignal `
            -PrecedenceStage "MONITOR_OVERRUN_AFTER_RECONCILIATION_DEADLINE"
    }
    if ($activeAtTerminalObservation -ne 0) {
        throw "Monitor-overrun termination did not reconcile to zero active processes."
    }
    $latestSafeOverrunPublicationTicks = $CommandDeadlineTicks - $publicationReserveTicks
    if ($afterOverrunReconciliationTicks -ge $latestSafeOverrunPublicationTicks) {
        $script:failureDetail = "MONITOR_OVERRUN_PUBLICATION_BUDGET_EXHAUSTED"
        throw "Monitor-overrun evidence cannot start within its reserved publication budget."
    }
'@
    $monitorOverrunPostPublicationText = @'
    if ($overrunPublication.Disposition -ceq "DEADLINE_REJECTED") {
        return New-CommandTimeoutResult `
            -CommandOrdinal $CommandOrdinal `
            -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
            -CommandDeadlineTicks $CommandDeadlineTicks `
            -CommandDeadlineSha256 $CommandDeadlineSha256 `
            -ScheduledMonotonicTicks $ScheduledMonotonicTicks `
            -ObservedMonotonicTicks ([long]$overrunPublication.AdmissionTicks) `
            -SampleCount $SampleCount `
            -CompetingTerminalSignal "CHILD_EXITED" `
            -PrecedenceStage "MONITOR_OVERRUN_PUBLICATION_ADMISSION_DEADLINE"
    }
    if ($overrunPublication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {
        throw "Monitor-overrun publication returned an invalid admitted disposition."
    }
'@
    $committedOverrunDeadlineExemptionText = @'
            if (
                $monitorResult.Outcome -cnotin @("TIMEOUT", "MONITOR_OVERRUN") -and
                $afterMonitorReturnTicks -ge $commandDeadlineTicks
            ) {
'@
    $deadlineAwareResultContractMarkers = @(
        'public string Disposition { get; private set; }',
        'public long AdmissionTicks { get; private set; }',
        'public MrieIrS1RetainedPath Identity { get; private set; }',
        'public MrieIrS1RetainedPath RecoveryIdentity { get; private set; }',
        'public int FailureHResult { get; private set; }'
    )
    $deadlineAwareCreateCoreMarkers = @(
        'string stagingPath = finalPath + ".pending";',
        'uint access = GenericRead | GenericWrite | DeleteAccess;',
        'if (!FlushFileBuffers(handle))',
        'stagedInformation = Information(handle);',
        'Failed staged create-once write left namespace residue.',
        'SafeFileHandle stagedReadHandle = CreateFile(',
        'ShareRead | ShareDelete,',
        'Failed staged bridge acquisition cannot authorize cleanup.',
        'Failed staged bridge acquisition left namespace residue.',
        'Staged read identity changed before publication admission.',
        'Staged create-once identity changed immediately before publication.',
        'if (enforceDeadline && admissionTicks >= deadlineTicks)',
        '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))',
        'moved = true;',
        'Published create-once identity changed across atomic rename.',
        'Strict final identity disagrees with the staged publication identity.',
        '"PUBLISHED_STRICT_RETAINED", admissionTicks, finalIdentity, null, 0);',
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
        '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        'Failed prepublication bridge identity cannot authorize cleanup.',
        'Failed prepublication create-once attempt left namespace residue.'
    )
    $exclusiveStagedCreateText = @'
        SafeFileHandle handle = CreateFile(
            stagingPath, access, 0, IntPtr.Zero, CreateNew, OpenReparsePoint, IntPtr.Zero);
'@
    $ordinaryCreateWrapperCallText = @'
    $publication = [MrieIrS1RetainedPath]::CreateWriteFlush(
        $canonicalPath, $bytes, $true, $false
    )
'@
    $coordinatorOrdinaryCreateForwardText = @'
        return CreateWriteFlushCore(
            path, bytes, requireSingleLink, allowDelete);
'@
    $brokerOrdinaryCreateForwardText = @'
        return CreateWriteFlushCore(
            path, bytes, requireSingleLink, allowDelete, 0, false);
'@
    $replacementFixtureWriterText = @'
    if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal)) {
        $stream = New-Object System.IO.FileStream(
            $Path, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
        try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) }
        finally { $stream.Dispose() }
        return
    }
'@
    $stagedPathCapacityText = @'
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
'@
    $deadlineAwareOrdinaryDispatchMarkers = @(
        '$publication = [MrieIrS1RetainedPath]::CreateWriteFlush(',
        '$publication.Disposition -ceq "PUBLISHED_STRICT_RETAINED"',
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
        '"PUBLISHED_UNACCEPTED_UNVERIFIED"',
        '$script:createOnceCommittedFailure = $true',
        '$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity',
        '$script:pendingCreateOnceRecoveryIdentity = $createdIdentity',
        'CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE'
    )
    $deadlineAwareWrapperStateMarkers = @(
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"',
        '$CommitContext.State = "ACTIVE"',
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"',
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"',
        '$script:createOnceCommittedFailure = $true',
        '$script:createOnceRecoveryIdentities += $publication.RecoveryIdentity',
        '$script:pendingCreateOnceRecoveryIdentity = $createdIdentity',
        'Disposition = "DEADLINE_REJECTED"',
        'Disposition = "PUBLISHED_STRICT_RETAINED"'
    )
    $deadlineAwareWrapperCallText = @'
    try {
        $publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(
            $canonicalPath, $bytes, $true, $false, $PublicationDeadlineTicks
        )
    }
    catch {
        $CommitContext.State = "ACTIVE"
        throw
    }
'@
    $monitorOverrunPublicationCallText = @'
    $overrunPublication = Write-CreateOnceJsonBeforeDeadline `
        -Path $overrunEvidencePath `
        -PublicationDeadlineTicks $CommandDeadlineTicks `
        -CommitContext $overrunContext `
        -EvidenceName $overrunEvidenceName `
        -Value $overrunRecord
'@
    $monitorOverrunGateGuardText = @'
        (
            $overrunContext.GateSequence -ne 0 -and
            $overrunContext.GateSequence -ne $script:deadlineGateSequence
        ) -or
        $script:deadlineGateSequence -lt 0 -or
        $script:deadlineGateSequence -ge [Int32]::MaxValue
'@
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunGateGuardText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape(
                '$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)'
            )
        )).Count -ne 1 -or
        $brokerText.Contains('$overrunContext.GateSequence -ne 1') -or
        $brokerText.Contains('$script:deadlineGateSequence -ne 1')
    ) {
        throw "IR-S1 broker monitor-overrun gate-sequence contract is not exact."
    }
    $monitorOverrunBindingCommitText = @'
    $monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)
    $monitorOverrunTransitionBindingSha256 = Get-Sha256Hex -Bytes (
        ConvertTo-CanonicalBytes -Value ([ordered]@{
            authorization_envelope_sha256 = $authorizationEnvelopeSha256
            authorization_id = [string]$payload.authorization_id
            authorization_payload_sha256 = $payloadSha256
            capacity_contract_sha256 = [string]$capacityPreflight.Sha256
            child_process_creation_filetime_utc = [string]$overrunContext.ChildProcessCreationFileTimeUtc
            child_process_id = [int]$overrunContext.ChildProcessId
            child_process_image_path = [string]$overrunContext.ChildProcessImagePath
            child_ready_sha256 = [string]$overrunContext.ChildReadySha256
            command_binding_sha256 = [string]$overrunContext.CommandBindingSha256
            command_complete_sha256 = "NONE"
            command_deadline_issued_monotonic_ticks = $CommandDeadlineIssuedTicks.ToString()
            command_deadline_monotonic_ticks = $CommandDeadlineTicks.ToString()
            command_deadline_sha256 = $CommandDeadlineSha256
            command_descriptor_sha256 = [string]$overrunContext.CommandDescriptorSha256
            command_ordinal = $CommandOrdinal
            command_output_sha256 = "NONE"
            gate_sequence = $monitorOverrunGateSequence
            lease_binding_state = [string]$overrunContext.LeaseBindingState
            lease_consumed_sha256 = [string]$overrunContext.LeaseConsumedSha256
            lease_sha256 = [string]$overrunContext.LeaseSha256
            monitor_overrun_admission_monotonic_ticks = ([long]$overrunPublication.AdmissionTicks).ToString()
            monitor_overrun_evidence_name = $overrunEvidenceName
            monitor_overrun_evidence_sha256 = $retainedOverrunEvidenceSha256
            next_command_binding_sha256 = "NONE"
            stage = "MONITOR_OVERRUN_PUBLICATION_ADMISSION"
            transition = "COMMIT_MONITOR_OVERRUN"
        })
    )
    $script:deadlineGateSequence = $monitorOverrunGateSequence
    $overrunContext.GateSequence = $monitorOverrunGateSequence
    $overrunContext.MonitorOverrunTransitionBindingSha256 = $monitorOverrunTransitionBindingSha256
    $script:monitorOverrunDetected = $true
    $overrunContext.State = "MONITOR_OVERRUN_COMMITTED"
'@
    $monitorOverrunTerminalAcceptanceText = @'
        if (
            $expectedOverrunTerminalBindingSha256 -cne
                $overrunTerminalContext.MonitorOverrunTransitionBindingSha256
        ) {
            throw "Committed monitor-overrun terminal transition binding is invalid."
        }
        $script:terminalPermitDisposition = "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
        $script:terminalPermitFinalCheckedMonotonicTicks = (
            [long]$overrunTerminalContext.MonitorOverrunAdmissionTicks
        ).ToString()
        $script:terminalPermitGateSequence = [int]$overrunTerminalContext.GateSequence
        $script:terminalPermitTransitionBindingSha256 = [string]$overrunTerminalContext.MonitorOverrunTransitionBindingSha256
        $script:terminalPermitConsumed = $true
        $overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"
'@
    $createOnceRetentionInitializationText = @'
$script:createOnceCommittedFailure = $false
$script:createOnceRecoveryIdentities = @()
$script:pendingCreateOnceRecoveryIdentity = $null
'@
    $createOnceRegistryFailureTransferText = @'
        if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $script:pendingCreateOnceRecoveryIdentity
            $script:pendingCreateOnceRecoveryIdentity = $null
        }
'@
    $ordinaryCreateOnceStrictResultShapeText = @'
        if (
            $null -eq $publication.Identity -or
            $null -ne $publication.RecoveryIdentity -or
            $publication.AdmissionTicks -ne 0 -or
            $publication.FailureHResult -ne 0
        ) {
'@
    $ordinaryCreateOnceUnacceptedResultShapeText = @'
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
'@
    $deadlineRejectedResultShapeText = @'
        if (
            $null -ne $publication.Identity -or
            $null -ne $publication.RecoveryIdentity -or
            $publication.FailureHResult -ne 0 -or
            $publication.AdmissionTicks -lt $PublicationDeadlineTicks
        ) {
'@
    $deadlineUnacceptedResultShapeText = @'
        if (
            $null -ne $publication.Identity -or
            $publication.AdmissionTicks -le 0 -or
            $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or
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
'@
    $deadlineStrictResultShapeText = @'
    if (
        $null -eq $createdIdentity -or
        $null -ne $publication.RecoveryIdentity -or
        $publication.AdmissionTicks -le 0 -or
        $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or
        $publication.FailureHResult -ne 0
    ) {
'@
    $coordinatorInvalidStrictHandlingText = @'
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            throw "Coordinator create-once publication returned an invalid strict-retention result."
'@
    $coordinatorInvalidUnacceptedHandlingText = @'
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            throw "Coordinator create-once committed-failure result is invalid."
'@
    $coordinatorUnacceptedHandlingText = @'
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        throw "Coordinator create-once publication committed without strict final retention."
'@
    $coordinatorUnknownDispositionHandlingText = @'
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
'@
    $ordinaryInvalidStrictHandlingText = @'
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "Ordinary create-once publication returned an invalid strict-retention result."
'@
    $ordinaryInvalidUnacceptedHandlingText = @'
            $script:createOnceCommittedFailure = $true
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "Ordinary create-once committed-failure result is invalid."
'@
    $ordinaryUnacceptedHandlingText = @'
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Ordinary create-once publication committed without strict final retention."
'@
    $ordinaryUnknownDispositionHandlingText = @'
    else {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.Identity) {
            $script:createOnceRecoveryIdentities += $publication.Identity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Ordinary create-once publication returned an unknown disposition."
    }
'@
    $deadlineInvalidUnacceptedHandlingText = @'
        $script:createOnceCommittedFailure = $true
        if (
            $null -ne $publication.Identity -or
            $publication.AdmissionTicks -le 0 -or
            $publication.AdmissionTicks -ge $PublicationDeadlineTicks -or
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
            if ($null -ne $publication.Identity) {
                $script:createOnceRecoveryIdentities += $publication.Identity
            }
            if ($null -ne $publication.RecoveryIdentity) {
                $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
            }
            $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            throw "A committed deadline-aware publication returned an invalid recovery result."
        }
'@
    $deadlineUnacceptedHandlingText = @'
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Deadline-aware create-once publication committed without strict final retention."
'@
    $deadlineUnknownDispositionHandlingText = @'
    if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED") {
        $script:createOnceCommittedFailure = $true
        if ($null -ne $publication.Identity) {
            $script:createOnceRecoveryIdentities += $publication.Identity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "Deadline-aware create-once publication returned an unknown disposition."
    }
'@
    $deadlineInvalidStrictHandlingText = @'
        $script:createOnceCommittedFailure = $true
        if ($null -ne $createdIdentity) {
            $script:createOnceRecoveryIdentities += $createdIdentity
        }
        if ($null -ne $publication.RecoveryIdentity) {
            $script:createOnceRecoveryIdentities += $publication.RecoveryIdentity
        }
        $CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"
        $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        throw "An admitted deadline-aware publication returned an invalid result."
'@
    $createOncePendingRecoveryDisposalText = @'
    if ($null -ne $script:pendingCreateOnceRecoveryIdentity) {
        $script:pendingCreateOnceRecoveryIdentity.Dispose()
    }
'@
    $createOnceRecoveryDisposalText = @'
    foreach ($recoveryIdentity in @($script:createOnceRecoveryIdentities)) {
        if ($null -ne $recoveryIdentity) {
            $recoveryIdentity.Dispose()
        }
    }
'@
    $coordinatorStateRootOwnershipText = @'
    $ownsStateRoot = $true
    $coordinatorStage = "WRITE_BOOTSTRAP_RECORDS"
    Write-CreateOnceJson -Path (Join-Path $stateRoot "state-root-reservation.json") -Value ([ordered]@{
'@
    $reconciliationBoundBindingText = @'
    $expectedBoundMilliseconds = if ($Purpose -ceq "MONITOR_OVERRUN") {
        $monitorOverrunReconciliationTimeoutMilliseconds
    }
    else {
        $jobReconciliationTimeoutMilliseconds
    }
    if ($BoundMilliseconds -ne $expectedBoundMilliseconds) {
        throw "The terminate-first reconciliation bound is inconsistent with its purpose."
    }
'@
    $reconciliationTimerOrderingText = @'
    $startedTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $boundTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $BoundMilliseconds
    $absoluteDeadlineTicks = Add-CheckedMonotonicTicks -StartTicks $startedTicks -DurationTicks $boundTicks
    [MrieIrS1BrokerJob]::Terminate($jobHandle,$ExitCode)
    $afterTerminationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
    $script:jobTerminated = $true
    if ($afterTerminationTicks -ge $absoluteDeadlineTicks) {
        $script:failureDetail = "JOB_RECONCILIATION_NONCONVERGENCE"
        throw "The terminate-first Job Object operation exhausted its exact $($BoundMilliseconds)ms reconciliation bound."
    }
'@
    $stagedBridgeOpenText = @'
        SafeFileHandle stagedReadHandle = CreateFile(
            stagingPath,
            GenericRead,
            ShareRead | ShareDelete,
            IntPtr.Zero,
            OpenExisting,
            OpenReparsePoint,
            IntPtr.Zero);
'@
    $immediatePreAdmissionIdentityText = @'
            if (
                !Same(stagedInformation, Information(stagedReadHandle), false) ||
                !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged create-once identity changed immediately before publication.");
            admissionTicks = enforceDeadline
                ? System.Diagnostics.Stopwatch.GetTimestamp()
                : 0;
            if (enforceDeadline && admissionTicks >= deadlineTicks)
'@
    $coordinatorImmediatePreMoveIdentityText = @'
            if (
                !Same(stagedInformation, Information(stagedReadHandle), false) ||
                !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged create-once identity changed immediately before publication.");
            if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))
'@
    $initialWriteFailureCleanupText = @'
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
'@
    $bridgeAcquisitionFailureCleanupText = @'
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
'@
    $retainedStagedAdmissionText = @'
            FileInformation retainedStagedInformation = Information(stagedReadHandle);
            if (
                !Same(stagedInformation, retainedStagedInformation, false) ||
                !String.Equals(stagingPath, FinalPath(stagedReadHandle), StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Staged read identity changed before publication admission.");
'@
    $postMoveStrictRetentionText = @'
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
                    "PUBLISHED_STRICT_RETAINED", admissionTicks, finalIdentity, null, 0);
'@
    $coordinatorPostMoveStrictRetentionText = @'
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
'@
    $prepublicationFailureCleanupText = @'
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
'@
    $deadlineAwareCoreStart = $brokerText.IndexOf(
        '    private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore('
    )
    $deadlineAwareCoreEnd = if ($deadlineAwareCoreStart -ge 0) {
        $brokerText.IndexOf(
            '    public static MrieIrS1RetainedPath Open(',
            $deadlineAwareCoreStart
        )
    }
    else { -1 }
    if ($deadlineAwareCoreStart -lt 0 -or $deadlineAwareCoreEnd -le $deadlineAwareCoreStart) {
        throw "IR-S1 deadline-aware native publication source boundaries are invalid."
    }
    $deadlineAwareCoreFunctionText = $brokerText.Substring(
        $deadlineAwareCoreStart,
        $deadlineAwareCoreEnd - $deadlineAwareCoreStart
    )
    $createOnceRetentionInitializationIndex = $brokerText.IndexOf(
        $createOnceRetentionInitializationText
    )
    $unexpectedArgumentsGuardIndex = $brokerText.IndexOf(
        'if ($UnexpectedArguments.Count -ne 0) {'
    )
    $firstOrdinaryCreateOnceCallIndex = $brokerText.IndexOf(
        'Write-CreateOnceJson -Path'
    )
    $deadlineAwareResultContractValid = $true
    foreach ($deadlineAwareResultContractMarker in $deadlineAwareResultContractMarkers) {
        if (
            ([regex]::Matches(
                $brokerText,
                [regex]::Escape($deadlineAwareResultContractMarker)
            )).Count -ne 1
        ) {
            $deadlineAwareResultContractValid = $false
            break
        }
    }
    $deadlineAwareCoreMarkersValid = $true
    foreach ($deadlineAwareCoreMarker in $deadlineAwareCreateCoreMarkers) {
        if (-not $deadlineAwareCoreFunctionText.Contains($deadlineAwareCoreMarker)) {
            $deadlineAwareCoreMarkersValid = $false
            break
        }
    }
    $deadlineAwareCoreOrderedMarkers = @(
        'string stagingPath = finalPath + ".pending";',
        'SafeFileHandle handle = CreateFile(',
        'if (!FlushFileBuffers(handle))',
        'stagedInformation = Information(handle);',
        'Failed staged create-once write left namespace residue.',
        'handle.Dispose();',
        'SafeFileHandle stagedReadHandle = CreateFile(',
        'Staged read identity changed before publication admission.',
        'Staged create-once identity changed immediately before publication.',
        'admissionTicks = enforceDeadline',
        'if (enforceDeadline && admissionTicks >= deadlineTicks)',
        '"DEADLINE_REJECTED", admissionTicks, null, null, 0);',
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))',
        'moved = true;',
        'Published create-once identity changed across atomic rename.',
        'finalIdentity = Open(',
        'Strict final identity disagrees with the staged publication identity.',
        'stagedReadHandle.Dispose();',
        'stagedReadHandle = null;',
        '"PUBLISHED_STRICT_RETAINED", admissionTicks, finalIdentity, null, 0);'
    )
    $deadlineAwareCoreOrderValid = $true
    $deadlineAwareCoreOrderCursor = -1
    foreach ($deadlineAwareCoreOrderedMarker in $deadlineAwareCoreOrderedMarkers) {
        $deadlineAwareCoreNextIndex = $deadlineAwareCoreFunctionText.IndexOf(
            $deadlineAwareCoreOrderedMarker,
            $deadlineAwareCoreOrderCursor + 1
        )
        if ($deadlineAwareCoreNextIndex -le $deadlineAwareCoreOrderCursor) {
            $deadlineAwareCoreOrderValid = $false
            break
        }
        $deadlineAwareCoreOrderCursor = $deadlineAwareCoreNextIndex
    }
    $movedFailureMatch = [regex]::Match(
        $deadlineAwareCoreFunctionText,
        '(?s)            if \(moved\)\r?\n            \{(?<body>.*?)\r?\n            \}\r?\n            try\r?\n            \{\r?\n                if \(\r?\n                    stagedReadHandle != null'
    )
    $movedFailureBody = if ($movedFailureMatch.Success) {
        [string]$movedFailureMatch.Groups['body'].Value
    }
    else { "" }
    $movedFailureContainmentValid = (
        $movedFailureMatch.Success -and
        $movedFailureBody.Contains('PUBLISHED_UNACCEPTED_RECOVERY_RETAINED') -and
        $movedFailureBody.Contains('PUBLISHED_UNACCEPTED_UNVERIFIED') -and
        $movedFailureBody -notmatch 'DeleteExact|File\.Delete|Directory\.Delete|MoveFileEx\s*\(\s*finalPath'
    )
    $atomicMoveIndex = $deadlineAwareCoreFunctionText.IndexOf(
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))'
    )
    $postMoveContainmentText = if (
        $atomicMoveIndex -ge 0 -and
        $movedFailureMatch.Success -and
        ($movedFailureMatch.Index + $movedFailureMatch.Length) -gt $atomicMoveIndex
    ) {
        $deadlineAwareCoreFunctionText.Substring(
            $atomicMoveIndex,
            ($movedFailureMatch.Index + $movedFailureMatch.Length) - $atomicMoveIndex
        )
    }
    else { "" }
    $postMoveContainmentValid = (
        $postMoveContainmentText.Contains('PUBLISHED_STRICT_RETAINED') -and
        $postMoveContainmentText.Contains('PUBLISHED_UNACCEPTED_RECOVERY_RETAINED') -and
        $postMoveContainmentText.Contains('PUBLISHED_UNACCEPTED_UNVERIFIED') -and
        $postMoveContainmentText -notmatch
            'DeleteExact|File\.Delete|Directory\.Delete|MoveFileEx\s*\(\s*finalPath'
    )
    $ordinaryCreateStart = $brokerText.IndexOf('function Write-CreateOnceJson {')
    $deadlineCreateStart = $brokerText.IndexOf('function Write-CreateOnceJsonBeforeDeadline {')
    $replaceCreateStart = $brokerText.IndexOf('function Write-ReplaceJson {')
    if (
        $ordinaryCreateStart -lt 0 -or
        $deadlineCreateStart -le $ordinaryCreateStart -or
        $replaceCreateStart -le $deadlineCreateStart
    ) {
        throw "IR-S1 typed create-once wrapper source boundaries are invalid."
    }
    $ordinaryCreateText = $brokerText.Substring(
        $ordinaryCreateStart,
        $deadlineCreateStart - $ordinaryCreateStart
    )
    $deadlineCreateText = $brokerText.Substring(
        $deadlineCreateStart,
        $replaceCreateStart - $deadlineCreateStart
    )
    if (
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape('$script:createOnceCommittedFailure = $true')
        )).Count -ne 5
    ) {
        throw "IR-S1 broker create-once committed-failure flag inventory is not exact."
    }
    $unexpectedEvidencePrimaryPreservationText = @'
    try {
        Add-EvidenceProvenance -Path $Path -Writer "BROKER"
    }
    catch {
        $script:createOnceCommittedFailure = $true
        if ($script:failureDetail -cne "UNEXPECTED_EVIDENCE_ARTIFACT") {
            $script:failureDetail = "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
        }
        throw
    }
'@
    $ordinaryRegistryAdmissionIndex = $ordinaryCreateText.IndexOf(
        '$script:retainedIdentityNewAcquisitions++'
    )
    $ordinaryProvenancePreservationIndex = $ordinaryCreateText.IndexOf(
        $unexpectedEvidencePrimaryPreservationText
    )
    if (
        $ordinaryRegistryAdmissionIndex -lt 0 -or
        $ordinaryProvenancePreservationIndex -le $ordinaryRegistryAdmissionIndex -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($unexpectedEvidencePrimaryPreservationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape('Add-EvidenceProvenance -Path $Path -Writer "BROKER"')
        )).Count -ne 1
    ) {
        throw "IR-S1 create-once recovery can overwrite the primary unexpected-evidence diagnosis."
    }
    $deadlineAwareOrdinaryDispatchValid = $true
    foreach ($deadlineAwareOrdinaryDispatchMarker in $deadlineAwareOrdinaryDispatchMarkers) {
        if (-not $ordinaryCreateText.Contains($deadlineAwareOrdinaryDispatchMarker)) {
            $deadlineAwareOrdinaryDispatchValid = $false
            break
        }
    }
    $deadlineAwareWrapperStatesValid = $true
    foreach ($deadlineAwareWrapperStateMarker in $deadlineAwareWrapperStateMarkers) {
        if (-not $deadlineCreateText.Contains($deadlineAwareWrapperStateMarker)) {
            $deadlineAwareWrapperStatesValid = $false
            break
        }
    }
    $deadlineWrapperArmedIndex = $deadlineCreateText.IndexOf(
        '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_ARMED"'
    )
    $deadlineWrapperNativeIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$publication = [MrieIrS1RetainedPath]::CreateWriteFlushBeforeDeadline(' `
        -PredecessorIndex $deadlineWrapperArmedIndex
    $deadlineWrapperPreMoveResetIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$CommitContext.State = "ACTIVE"' `
        -PredecessorIndex $deadlineWrapperNativeIndex
    $deadlineWrapperRejectedIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker 'if ($publication.Disposition -ceq "DEADLINE_REJECTED")' `
        -PredecessorIndex $deadlineWrapperPreMoveResetIndex
    $deadlineWrapperRejectedResetIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$CommitContext.State = "ACTIVE"' `
        -PredecessorIndex $deadlineWrapperRejectedIndex
    $deadlineWrapperPendingIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$CommitContext.State = "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION"' `
        -PredecessorIndex $deadlineWrapperRejectedResetIndex
    $deadlineWrapperUnacceptedIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",' `
        -PredecessorIndex $deadlineWrapperPendingIndex
    $deadlineWrapperFirstFaultIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"' `
        -PredecessorIndex $deadlineWrapperUnacceptedIndex
    $deadlineWrapperStrictIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker 'if ($publication.Disposition -cne "PUBLISHED_STRICT_RETAINED")' `
        -PredecessorIndex $deadlineWrapperFirstFaultIndex
    $deadlineWrapperRegistryIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker '$script:pathIdentityRegistry.Add($canonicalPath, [pscustomobject]@{' `
        -PredecessorIndex $deadlineWrapperStrictIndex
    $deadlineWrapperProvenanceIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker 'Add-EvidenceProvenance -Path $Path -Writer "BROKER"' `
        -PredecessorIndex $deadlineWrapperRegistryIndex
    $deadlineWrapperSuccessReturnIndex = Get-IrS1OrdinalIndexAfter `
        -Text $deadlineCreateText `
        -Marker 'Disposition = "PUBLISHED_STRICT_RETAINED"' `
        -PredecessorIndex $deadlineWrapperProvenanceIndex
    $deadlineAwareWrapperOrderValid = (
        $deadlineWrapperArmedIndex -ge 0 -and
        $deadlineWrapperNativeIndex -gt $deadlineWrapperArmedIndex -and
        $deadlineWrapperPreMoveResetIndex -gt $deadlineWrapperNativeIndex -and
        $deadlineWrapperRejectedIndex -gt $deadlineWrapperPreMoveResetIndex -and
        $deadlineWrapperRejectedResetIndex -gt $deadlineWrapperRejectedIndex -and
        $deadlineWrapperPendingIndex -gt $deadlineWrapperRejectedResetIndex -and
        $deadlineWrapperUnacceptedIndex -gt $deadlineWrapperPendingIndex -and
        $deadlineWrapperFirstFaultIndex -gt $deadlineWrapperUnacceptedIndex -and
        $deadlineWrapperStrictIndex -gt $deadlineWrapperFirstFaultIndex -and
        $deadlineWrapperRegistryIndex -gt $deadlineWrapperStrictIndex -and
        $deadlineWrapperProvenanceIndex -gt $deadlineWrapperRegistryIndex -and
        $deadlineWrapperSuccessReturnIndex -gt $deadlineWrapperProvenanceIndex
    )
    $monitorOverrunFunctionStart = $brokerText.IndexOf(
        'function Write-MonitorOverrunEvidence {'
    )
    $commandTimeoutResultFunctionStart = $brokerText.IndexOf(
        'function New-CommandTimeoutResult {'
    )
    if (
        $monitorOverrunFunctionStart -lt 0 -or
        $commandTimeoutResultFunctionStart -le $monitorOverrunFunctionStart
    ) {
        throw "IR-S1 monitor-overrun function source boundaries are invalid."
    }
    $monitorOverrunFunctionText = $brokerText.Substring(
        $monitorOverrunFunctionStart,
        $commandTimeoutResultFunctionStart - $monitorOverrunFunctionStart
    )
    $preReconciliationCutoffIndex = $monitorOverrunFunctionText.IndexOf(
        '$beforeOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()'
    )
    $specialReconciliationIndex = $monitorOverrunFunctionText.IndexOf(
        '$overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation'
    )
    $postReconciliationCutoffIndex = $monitorOverrunFunctionText.IndexOf(
        '$afterOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()'
    )
    $overrunPublicationIndex = $monitorOverrunFunctionText.IndexOf(
        '$overrunPublication = Write-CreateOnceJsonBeforeDeadline'
    )
    $publicationRejectionIndex = $monitorOverrunFunctionText.IndexOf(
        'if ($overrunPublication.Disposition -ceq "DEADLINE_REJECTED")'
    )
    $strictPublicationIndex = $monitorOverrunFunctionText.IndexOf(
        'if ($overrunPublication.Disposition -cne "PUBLISHED_STRICT_RETAINED")'
    )
    $retainedPublicationIndex = $monitorOverrunFunctionText.IndexOf(
        '$retainedOverrunEvidenceSha256 = Get-Sha256Hex -Bytes ('
    )
    $overrunGateGuardIndex = $monitorOverrunFunctionText.IndexOf(
        $monitorOverrunGateGuardText
    )
    $overrunGateSuccessorIndex = $monitorOverrunFunctionText.IndexOf(
        '$monitorOverrunGateSequence = [int]($script:deadlineGateSequence + 1)'
    )
    $overrunBindingIndex = $monitorOverrunFunctionText.IndexOf(
        '$monitorOverrunTransitionBindingSha256 = Get-Sha256Hex -Bytes ('
    )
    $globalGateCommitIndex = $monitorOverrunFunctionText.IndexOf(
        '$script:deadlineGateSequence = $monitorOverrunGateSequence'
    )
    $contextGateCommitIndex = $monitorOverrunFunctionText.IndexOf(
        '$overrunContext.GateSequence = $monitorOverrunGateSequence'
    )
    $contextBindingCommitIndex = $monitorOverrunFunctionText.IndexOf(
        '$overrunContext.MonitorOverrunTransitionBindingSha256 = $monitorOverrunTransitionBindingSha256'
    )
    $overrunDetectedIndex = $monitorOverrunFunctionText.IndexOf(
        '$script:monitorOverrunDetected = $true'
    )
    $overrunCommittedIndex = $monitorOverrunFunctionText.IndexOf(
        '$overrunContext.State = "MONITOR_OVERRUN_COMMITTED"'
    )
    $overrunReturnIndex = $monitorOverrunFunctionText.IndexOf(
        'Outcome = "MONITOR_OVERRUN"'
    )
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunBudgetGuardText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunEntryDeadlineText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunPreReconciliationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunPostReconciliationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunPostPublicationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($committedOverrunDeadlineExemptionText)
        )).Count -ne 1 -or
        -not $deadlineAwareResultContractValid -or
        -not $deadlineAwareCoreMarkersValid -or
        -not $deadlineAwareCoreOrderValid -or
        -not $movedFailureContainmentValid -or
        -not $postMoveContainmentValid -or
        -not $deadlineAwareOrdinaryDispatchValid -or
        -not $deadlineAwareWrapperStatesValid -or
        -not $deadlineAwareWrapperOrderValid -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryCreateWrapperCallText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($brokerOrdinaryCreateForwardText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($stagedBridgeOpenText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($exclusiveStagedCreateText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($immediatePreAdmissionIdentityText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($initialWriteFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($bridgeAcquisitionFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($retainedStagedAdmissionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($postMoveStrictRetentionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineAwareCoreFunctionText,
            [regex]::Escape($prepublicationFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($deadlineAwareWrapperCallText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunPublicationCallText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $monitorOverrunFunctionText,
            [regex]::Escape($monitorOverrunGateGuardText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $monitorOverrunFunctionText,
            [regex]::Escape($monitorOverrunBindingCommitText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($monitorOverrunTerminalAcceptanceText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($createOnceRetentionInitializationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryCreateOnceStrictResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($replacementFixtureWriterText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryCreateOnceUnacceptedResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryInvalidStrictHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryInvalidUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $ordinaryCreateText,
            [regex]::Escape($ordinaryUnknownDispositionHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineRejectedResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineUnacceptedResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineStrictResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineInvalidUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineUnknownDispositionHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape($deadlineInvalidStrictHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($createOnceRegistryFailureTransferText)
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($createOncePendingRecoveryDisposalText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($createOnceRecoveryDisposalText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($stagedPathCapacityText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('private const uint MoveFileWriteThrough = 0x00000008;')
        )).Count -ne 1 -or
        $brokerText.Contains('MoveFileReplaceExisting') -or
        $brokerText.Contains('SharedWriterExpected') -or
        $brokerText.Contains('sharedWriterExpected') -or
        $brokerText.Contains('writeAccessRetained') -or
        $brokerText.Contains('expectSharedWriter') -or
        $brokerText.Contains('retainWriteAccess') -or
        $createOnceRetentionInitializationIndex -lt 0 -or
        $unexpectedArgumentsGuardIndex -lt 0 -or
        $createOnceRetentionInitializationIndex -le $unexpectedArgumentsGuardIndex -or
        $firstOrdinaryCreateOnceCallIndex -le $createOnceRetentionInitializationIndex -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($reconciliationBoundBindingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($reconciliationTimerOrderingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('new MrieIrS1CreateOnceDeadlineResult(')
        )).Count -ne 6 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('OpenWithCapabilities(')
        )).Count -ne 6 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape('$CommitContext.State = "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED"')
        )).Count -ne 6 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape('$script:createOnceCommittedFailure = $true')
        )).Count -ne 5 -or
        ([regex]::Matches(
            $deadlineCreateText,
            [regex]::Escape('$CommitContext.State = "ACTIVE"')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE')
        )).Count -ne 14 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-BoundMilliseconds $monitorOverrunReconciliationTimeoutMilliseconds')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('-BoundMilliseconds $jobReconciliationTimeoutMilliseconds')
        )).Count -ne 3 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$boundTicks = ConvertTo-CheckedMonotonicTicks -Milliseconds $BoundMilliseconds')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('bound_milliseconds = $BoundMilliseconds')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('return (Write-MonitorOverrunEvidence `')
        )).Count -ne 5 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('Write-MonitorOverrunEvidence')
        )).Count -ne 6 -or
        $brokerText.Contains('ExistingReconciliationReceipt') -or
        $brokerText.Contains('MONITOR_OVERRUN_PUBLICATION_DEADLINE_EXHAUSTED') -or
        $brokerText.Contains('$afterOverrunPublicationTicks') -or
        $brokerText.Contains('MONITOR_OVERRUN_AFTER_PUBLICATION_DEADLINE') -or
        -not $brokerText.Contains('$script:createOnceRecoveryIdentities = @()') -or
        -not $brokerText.Contains('$script:pendingCreateOnceRecoveryIdentity = $null') -or
        ([regex]::Matches(
            $monitorOverrunFunctionText,
            [regex]::Escape('return New-CommandTimeoutResult `')
        )).Count -ne 4 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$sample.Outcome -cin @("TIMEOUT", "MONITOR_OVERRUN")')
        )).Count -ne 1 -or
        $monitorOverrunFunctionText.Contains('$overrunContext.GateSequence -ne 1') -or
        $monitorOverrunFunctionText.Contains('$script:deadlineGateSequence -ne 1') -or
        $preReconciliationCutoffIndex -lt 0 -or
        $specialReconciliationIndex -le $preReconciliationCutoffIndex -or
        $postReconciliationCutoffIndex -le $specialReconciliationIndex -or
        $overrunPublicationIndex -le $postReconciliationCutoffIndex -or
        $publicationRejectionIndex -le $overrunPublicationIndex -or
        $strictPublicationIndex -le $publicationRejectionIndex -or
        $retainedPublicationIndex -le $strictPublicationIndex -or
        $overrunGateGuardIndex -le $retainedPublicationIndex -or
        $overrunGateSuccessorIndex -le $overrunGateGuardIndex -or
        $overrunBindingIndex -le $overrunGateSuccessorIndex -or
        $globalGateCommitIndex -le $overrunBindingIndex -or
        $contextGateCommitIndex -le $globalGateCommitIndex -or
        $contextBindingCommitIndex -le $contextGateCommitIndex -or
        $overrunDetectedIndex -le $contextBindingCommitIndex -or
        $overrunCommittedIndex -le $overrunDetectedIndex -or
        $overrunReturnIndex -le $overrunCommittedIndex
    ) {
        throw "IR-S1 monitor-overrun reconciliation and publication budgets are not exact."
    }
    $monitorHelperPrecedenceCursor = -1
    foreach ($monitorHelperPrecedenceMarker in @(
        'if ($ObservedMonotonicTicks -ge $CommandDeadlineTicks)',
        'if ($ObservedMonotonicTicks -lt $intervalDeadlineTicks)',
        'if ($ObservedTerminalSignal -ceq "CHILD_EXITED")',
        'return [pscustomobject]@{ Outcome = "CHILD_EXITED"; SampleCount = $SampleCount }',
        '$beforeOverrunReconciliationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()',
        '$overrunReconciliation = Invoke-TerminateFirstBoundedJobReconciliation'
    )) {
        if (([regex]::Matches(
            $monitorOverrunFunctionText,
            [regex]::Escape($monitorHelperPrecedenceMarker)
        )).Count -ne 1) {
            throw "IR-S1 monitor-overrun child-exit precedence marker is not unique."
        }
        $monitorHelperPrecedenceNext = if ($monitorHelperPrecedenceCursor -lt 0) {
            $monitorOverrunFunctionText.IndexOf(
                $monitorHelperPrecedenceMarker,
                [StringComparison]::Ordinal
            )
        }
        else {
            Get-IrS1OrdinalIndexAfter `
                -Text $monitorOverrunFunctionText `
                -Marker $monitorHelperPrecedenceMarker `
                -PredecessorIndex $monitorHelperPrecedenceCursor
        }
        if ($monitorHelperPrecedenceNext -le $monitorHelperPrecedenceCursor) {
            throw "IR-S1 monitor-overrun child-exit precedence is invalid."
        }
        $monitorHelperPrecedenceCursor = $monitorHelperPrecedenceNext
    }
    $coordinatorCreateCoreStart = $coordinatorText.IndexOf(
        '    private static MrieIrS1CreateOnceDeadlineResult CreateWriteFlushCore('
    )
    $coordinatorCreateCoreEnd = if ($coordinatorCreateCoreStart -ge 0) {
        $coordinatorText.IndexOf(
            '    public static MrieIrS1RetainedPath Open(',
            $coordinatorCreateCoreStart
        )
    }
    else { -1 }
    $coordinatorCreateWrapperStart = $coordinatorText.IndexOf(
        'function Write-CreateOnceJson {'
    )
    $coordinatorCreateWrapperEnd = if ($coordinatorCreateWrapperStart -ge 0) {
        $coordinatorText.IndexOf(
            'function Read-StrictJson {',
            $coordinatorCreateWrapperStart
        )
    }
    else { -1 }
    if (
        $coordinatorCreateCoreStart -lt 0 -or
        $coordinatorCreateCoreEnd -le $coordinatorCreateCoreStart -or
        $coordinatorCreateWrapperStart -lt 0 -or
        $coordinatorCreateWrapperEnd -le $coordinatorCreateWrapperStart
    ) {
        throw "IR-S1 coordinator typed create-once source boundaries are invalid."
    }
    $coordinatorCreateCoreText = $coordinatorText.Substring(
        $coordinatorCreateCoreStart,
        $coordinatorCreateCoreEnd - $coordinatorCreateCoreStart
    )
    $coordinatorCreateWrapperText = $coordinatorText.Substring(
        $coordinatorCreateWrapperStart,
        $coordinatorCreateWrapperEnd - $coordinatorCreateWrapperStart
    )
    $coordinatorCreateCoreMarkers = @(
        'string stagingPath = finalPath + ".pending";',
        'uint access = GenericRead | GenericWrite | DeleteAccess;',
        'if (!FlushFileBuffers(handle))',
        'stagedInformation = Information(handle);',
        'Failed staged create-once write left namespace residue.',
        'SafeFileHandle stagedReadHandle = CreateFile(',
        'ShareRead | ShareDelete,',
        'Failed staged bridge acquisition cannot authorize cleanup.',
        'Failed staged bridge acquisition left namespace residue.',
        'Staged read identity changed before publication admission.',
        'Staged create-once identity changed immediately before publication.',
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))',
        'moved = true;',
        'Published create-once identity changed across atomic rename.',
        'Strict final identity disagrees with the staged publication identity.',
        '"PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);',
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
        '"PUBLISHED_UNACCEPTED_UNVERIFIED",',
        'Failed prepublication bridge identity cannot authorize cleanup.',
        'Failed prepublication create-once attempt left namespace residue.'
    )
    $coordinatorCreateCoreMarkersValid = $true
    foreach ($coordinatorCreateCoreMarker in $coordinatorCreateCoreMarkers) {
        if (-not $coordinatorCreateCoreText.Contains($coordinatorCreateCoreMarker)) {
            $coordinatorCreateCoreMarkersValid = $false
            break
        }
    }
    $coordinatorCreateCoreOrderedMarkers = @(
        'string stagingPath = finalPath + ".pending";',
        'SafeFileHandle handle = CreateFile(',
        'if (!FlushFileBuffers(handle))',
        'stagedInformation = Information(handle);',
        'Failed staged create-once write left namespace residue.',
        'handle.Dispose();',
        'SafeFileHandle stagedReadHandle = CreateFile(',
        'Staged read identity changed before publication admission.',
        'Staged create-once identity changed immediately before publication.',
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))',
        'moved = true;',
        'Published create-once identity changed across atomic rename.',
        'finalIdentity = Open(',
        'Strict final identity disagrees with the staged publication identity.',
        'stagedReadHandle.Dispose();',
        'stagedReadHandle = null;',
        '"PUBLISHED_STRICT_RETAINED", 0, finalIdentity, null, 0);',
        '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",',
        '"PUBLISHED_UNACCEPTED_UNVERIFIED",'
    )
    $coordinatorCreateCoreOrderValid = $true
    $coordinatorCreateCoreOrderCursor = -1
    foreach ($coordinatorCreateCoreOrderedMarker in $coordinatorCreateCoreOrderedMarkers) {
        $coordinatorCreateCoreNextIndex = $coordinatorCreateCoreText.IndexOf(
            $coordinatorCreateCoreOrderedMarker,
            $coordinatorCreateCoreOrderCursor + 1
        )
        if ($coordinatorCreateCoreNextIndex -le $coordinatorCreateCoreOrderCursor) {
            $coordinatorCreateCoreOrderValid = $false
            break
        }
        $coordinatorCreateCoreOrderCursor = $coordinatorCreateCoreNextIndex
    }
    $coordinatorAtomicMoveIndex = $coordinatorCreateCoreText.IndexOf(
        'if (!MoveFileEx(stagingPath, finalPath, MoveFileWriteThrough))'
    )
    $coordinatorPrepublicationCleanupIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorCreateCoreText `
        -Marker 'Failed prepublication bridge identity cannot authorize cleanup.' `
        -PredecessorIndex $coordinatorAtomicMoveIndex
    $coordinatorPostMoveText = if (
        $coordinatorAtomicMoveIndex -ge 0 -and
        $coordinatorPrepublicationCleanupIndex -gt $coordinatorAtomicMoveIndex
    ) {
        $coordinatorCreateCoreText.Substring(
            $coordinatorAtomicMoveIndex,
            $coordinatorPrepublicationCleanupIndex - $coordinatorAtomicMoveIndex
        )
    }
    else { "" }
    $coordinatorResidualGuardIndex = $coordinatorText.IndexOf(
        'if ($UnexpectedArguments.Count -ne 0) {'
    )
    $coordinatorRetentionInitializationIndex = $coordinatorText.IndexOf(
        $createOnceRetentionInitializationText
    )
    $coordinatorFirstCreateOnceCallIndex = $coordinatorText.IndexOf(
        'Write-CreateOnceJson -Path'
    )
    $coordinatorStopTokenIndex = $coordinatorText.IndexOf(
        '$stopSlotToken = (Get-Sha256Hex -Bytes ('
    )
    $coordinatorOwnershipIndex = $coordinatorText.IndexOf(
        $coordinatorStateRootOwnershipText
    )
    $coordinatorFinallyMatches = [regex]::Matches(
        $coordinatorText,
        '(?m)^finally \{\r?$'
    )
    $coordinatorFinallyIndex = if ($coordinatorFinallyMatches.Count -eq 1) {
        $coordinatorFinallyMatches[0].Index
    }
    else { -1 }
    $coordinatorPendingDisposeIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$script:pendingCreateOnceRecoveryIdentity.Dispose()' `
        -PredecessorIndex $coordinatorFinallyIndex
    $coordinatorRecoveryDisposeIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker $createOnceRecoveryDisposalText `
        -PredecessorIndex $coordinatorPendingDisposeIndex
    $coordinatorRegistryDisposeIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'foreach ($entry in @($script:pathIdentityRegistry.Values))' `
        -PredecessorIndex $coordinatorRecoveryDisposeIndex
    $coordinatorResultContractValid = $true
    foreach ($deadlineAwareResultContractMarker in $deadlineAwareResultContractMarkers) {
        if (
            ([regex]::Matches(
                $coordinatorText,
                [regex]::Escape($deadlineAwareResultContractMarker)
            )).Count -ne 1
        ) {
            $coordinatorResultContractValid = $false
            break
        }
    }
    if (
        -not $coordinatorResultContractValid -or
        -not $coordinatorCreateCoreMarkersValid -or
        -not $coordinatorCreateCoreOrderValid -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($initialWriteFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($exclusiveStagedCreateText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($bridgeAcquisitionFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($retainedStagedAdmissionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($coordinatorImmediatePreMoveIdentityText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($coordinatorPostMoveStrictRetentionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateCoreText,
            [regex]::Escape($prepublicationFailureCleanupText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($ordinaryCreateWrapperCallText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($coordinatorOrdinaryCreateForwardText)
        )).Count -ne 1 -or
        $coordinatorPostMoveText -match
            'DeleteExact|File\.Delete|Directory\.Delete|MoveFileEx\s*\(\s*finalPath' -or
        $coordinatorCreateCoreText.Contains('CreateWriteFlushBeforeDeadline(') -or
        $coordinatorText.Contains('public static MrieIrS1RetainedPath CreateWriteFlush(') -or
        $coordinatorCreateCoreText.Contains(
            'return Open(finalPath, false, requireSingleLink, allowDelete);'
        ) -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('new MrieIrS1CreateOnceDeadlineResult(')
        )).Count -ne 5 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('OpenWithCapabilities(')
        )).Count -ne 5 -or
        -not $coordinatorCreateWrapperText.Contains(
            '$publication = [MrieIrS1RetainedPath]::CreateWriteFlush('
        ) -or
        -not $coordinatorCreateWrapperText.Contains(
            '$publication.Disposition -ceq "PUBLISHED_STRICT_RETAINED"'
        ) -or
        -not $coordinatorCreateWrapperText.Contains(
            '"PUBLISHED_UNACCEPTED_RECOVERY_RETAINED",'
        ) -or
        -not $coordinatorCreateWrapperText.Contains(
            '"PUBLISHED_UNACCEPTED_UNVERIFIED"'
        ) -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape('$script:createOnceCommittedFailure = $true')
        )).Count -ne 5 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($createOnceRegistryFailureTransferText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($ordinaryCreateOnceStrictResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($ordinaryCreateOnceUnacceptedResultShapeText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($coordinatorInvalidStrictHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($coordinatorInvalidUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($coordinatorUnacceptedHandlingText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorCreateWrapperText,
            [regex]::Escape($coordinatorUnknownDispositionHandlingText)
        )).Count -ne 1 -or
        -not $coordinatorCreateWrapperText.Contains(
            '$script:pendingCreateOnceRecoveryIdentity = $createdIdentity'
        ) -or
        $coordinatorCreateWrapperText.Contains('$createdIdentity.Dispose()') -or
        $coordinatorText.Contains(
            'if ($Path.EndsWith(".replacement", [System.StringComparison]::Ordinal))'
        ) -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($createOnceRetentionInitializationText)
        )).Count -ne 1 -or
        $coordinatorResidualGuardIndex -lt 0 -or
        $coordinatorRetentionInitializationIndex -le $coordinatorResidualGuardIndex -or
        $coordinatorFirstCreateOnceCallIndex -le $coordinatorRetentionInitializationIndex -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($coordinatorStateRootOwnershipText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$ownsStateRoot = $true')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($createOncePendingRecoveryDisposalText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($createOnceRecoveryDisposalText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($stagedPathCapacityText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('private const uint MoveFileWriteThrough = 0x00000008;')
        )).Count -ne 1 -or
        $coordinatorText.Contains('MoveFileReplaceExisting') -or
        $coordinatorText.Contains('SharedWriterExpected') -or
        $coordinatorText.Contains('sharedWriterExpected') -or
        $coordinatorText.Contains('writeAccessRetained') -or
        $coordinatorText.Contains('expectSharedWriter') -or
        $coordinatorText.Contains('retainWriteAccess') -or
        $coordinatorStopTokenIndex -lt 0 -or
        $coordinatorOwnershipIndex -le $coordinatorStopTokenIndex -or
        $coordinatorFirstCreateOnceCallIndex -le $coordinatorOwnershipIndex -or
        $coordinatorFinallyIndex -lt 0 -or
        $coordinatorPendingDisposeIndex -le $coordinatorFinallyIndex -or
        $coordinatorRecoveryDisposeIndex -le $coordinatorPendingDisposeIndex -or
        $coordinatorRegistryDisposeIndex -le $coordinatorRecoveryDisposeIndex
    ) {
        throw "IR-S1 coordinator typed create-once publication and recovery are not exact."
    }
    $completionHandoffStart = $brokerText.IndexOf(
        '$script:brokerStage = "COMMAND_COMPLETION_HANDOFF"'
    )
    $cleanupWhileActiveStart = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker ('if (' + "`n" + '                $scenario -eq "cleanup_while_active"') `
        -PredecessorIndex $completionHandoffStart
    if (
        $completionHandoffStart -lt 0 -or
        $cleanupWhileActiveStart -le $completionHandoffStart
    ) {
        throw "IR-S1 command-completion handoff source boundaries are invalid."
    }
    $completionHandoffText = $brokerText.Substring(
        $completionHandoffStart,
        $cleanupWhileActiveStart - $completionHandoffStart
    )
    $commandEvidenceStart = $brokerText.IndexOf(
        'function Add-CoordinatorCommandEvidence {'
    )
    $commandEvidenceEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`nfunction Write-EvidenceInventory {" `
        -PredecessorIndex $commandEvidenceStart
    if (
        $commandEvidenceStart -lt 0 -or
        $commandEvidenceEnd -le $commandEvidenceStart
    ) {
        throw "IR-S1 coordinator command-evidence source boundaries are invalid."
    }
    $commandEvidenceText = $brokerText.Substring(
        $commandEvidenceStart,
        $commandEvidenceEnd - $commandEvidenceStart
    )
    $outputIdentityAcquisitionText = @'
            $outputIdentity = Add-RetainedPathIdentity `
                -Path $outputPath `
                -Directory $false `
                -PassThru
'@
    $completeIdentityAcquisitionText = @'
            $completeIdentity = Add-RetainedPathIdentity `
                -Path $completePath `
                -Directory $false `
                -PassThru
'@
    $priorOutputBindingText = @'
            $priorOutputSha256 = [string](
                $script:activeCommandDeadlineContext.CommandOutputSha256
            )
'@
    $priorCompleteBindingText = @'
            $priorCompleteSha256 = [string](
                $script:activeCommandDeadlineContext.CommandCompleteSha256
            )
'@
    $commandEvidenceBindingCursor = -1
    foreach ($commandEvidenceBindingMarker in @(
        '$outputSha256 = "NONE"',
        'if ([System.IO.File]::Exists($outputPath))',
        '$outputIdentity = Add-RetainedPathIdentity',
        '-Path $outputPath',
        '-Directory $false',
        '-PassThru',
        '$output = Read-StrictJson -Path $outputPath -Identity $outputIdentity',
        '$outputSha256 = Get-FileSha256 -Path $outputPath -Identity $outputIdentity',
        'Add-EvidenceProvenance -Path $outputPath -Writer "COORDINATOR"',
        '$null -ne $script:activeCommandDeadlineContext -and',
        '$script:activeCommandDeadlineContext.CommandOrdinal -eq $ordinal -and',
        '$script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")',
        $priorOutputBindingText,
        '$outputSha256 -ceq "NONE" -and',
        '$priorOutputSha256 -cne "NONE"',
        'An absent coordinator command-output artifact has a retained hash binding.',
        '$outputSha256 -cne "NONE" -and',
        '$priorOutputSha256 -cnotin @("NONE", $outputSha256)',
        'A coordinator command-output artifact conflicts with its retained hash binding.',
        '$script:activeCommandDeadlineContext.CommandOutputSha256 = $outputSha256',
        '$completeSha256 = "NONE"',
        'if ([System.IO.File]::Exists($completePath))',
        '$completeIdentity = Add-RetainedPathIdentity',
        '-Path $completePath',
        '-Directory $false',
        '-PassThru',
        '$complete = Read-StrictJson -Path $completePath -Identity $completeIdentity',
        '$completeSha256 = Get-FileSha256 -Path $completePath -Identity $completeIdentity',
        'Add-EvidenceProvenance -Path $completePath -Writer "COORDINATOR"',
        '$null -ne $script:activeCommandDeadlineContext -and',
        '$script:activeCommandDeadlineContext.CommandOrdinal -eq $ordinal -and',
        '$script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")',
        $priorCompleteBindingText,
        '$completeSha256 -ceq "NONE" -and',
        '$priorCompleteSha256 -cne "NONE"',
        'An absent coordinator command-complete artifact has a retained hash binding.',
        '$completeSha256 -cne "NONE" -and',
        '$outputSha256 -ceq "NONE" -or',
        '$script:activeCommandDeadlineContext.CommandOutputSha256 -cne',
        '$outputSha256 -or',
        '$priorCompleteSha256 -cnotin @("NONE", $completeSha256)',
        'A coordinator command-complete artifact conflicts with its retained hash binding.',
        '$script:activeCommandDeadlineContext.CommandCompleteSha256 = $completeSha256'
    )) {
        $commandEvidenceBindingNext = if ($commandEvidenceBindingCursor -lt 0) {
            $commandEvidenceText.IndexOf(
                $commandEvidenceBindingMarker,
                [StringComparison]::Ordinal
            )
        }
        else {
            Get-IrS1OrdinalIndexAfter `
                -Text $commandEvidenceText `
                -Marker $commandEvidenceBindingMarker `
                -PredecessorIndex $commandEvidenceBindingCursor
        }
        if ($commandEvidenceBindingNext -le $commandEvidenceBindingCursor) {
            throw "IR-S1 coordinator command-evidence retained binding is incomplete or out of order."
        }
        $commandEvidenceBindingCursor = $commandEvidenceBindingNext
    }
    foreach ($commandEvidenceUniqueMarker in @(
        '$outputSha256 = "NONE"',
        'if ([System.IO.File]::Exists($outputPath))',
        '$outputIdentity = Add-RetainedPathIdentity',
        '$output = Read-StrictJson -Path $outputPath -Identity $outputIdentity',
        '$outputSha256 = Get-FileSha256 -Path $outputPath -Identity $outputIdentity',
        'Add-EvidenceProvenance -Path $outputPath -Writer "COORDINATOR"',
        $priorOutputBindingText,
        '$outputSha256 -ceq "NONE" -and',
        '$priorOutputSha256 -cne "NONE"',
        'An absent coordinator command-output artifact has a retained hash binding.',
        '$outputSha256 -cne "NONE" -and',
        '$priorOutputSha256 -cnotin @("NONE", $outputSha256)',
        'A coordinator command-output artifact conflicts with its retained hash binding.',
        '$script:activeCommandDeadlineContext.CommandOutputSha256 = $outputSha256',
        '$completeSha256 = "NONE"',
        'if ([System.IO.File]::Exists($completePath))',
        '$completeIdentity = Add-RetainedPathIdentity',
        '$complete = Read-StrictJson -Path $completePath -Identity $completeIdentity',
        '$completeSha256 = Get-FileSha256 -Path $completePath -Identity $completeIdentity',
        'Add-EvidenceProvenance -Path $completePath -Writer "COORDINATOR"',
        $priorCompleteBindingText,
        '$completeSha256 -ceq "NONE" -and',
        '$priorCompleteSha256 -cne "NONE"',
        'An absent coordinator command-complete artifact has a retained hash binding.',
        '$completeSha256 -cne "NONE" -and',
        '$outputSha256 -ceq "NONE" -or',
        '$script:activeCommandDeadlineContext.CommandOutputSha256 -cne',
        '$outputSha256 -or',
        '$priorCompleteSha256 -cnotin @("NONE", $completeSha256)',
        'A coordinator command-complete artifact conflicts with its retained hash binding.',
        '$script:activeCommandDeadlineContext.CommandCompleteSha256 = $completeSha256'
    )) {
        if (([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape($commandEvidenceUniqueMarker)
        )).Count -ne 1) {
            throw "IR-S1 coordinator command-evidence retained binding marker is not unique."
        }
    }
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('Add-CoordinatorCommandEvidence')
        )).Count -ne 3 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape('$script:activeCommandDeadlineContext.State -cin @("ACTIVE", "ACCEPTED")')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape('$script:activeCommandDeadlineContext.CommandOrdinal -eq $ordinal -and')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape('$null -ne $script:activeCommandDeadlineContext -and')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape('$outputIdentity = Add-RetainedPathIdentity')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape('$completeIdentity = Add-RetainedPathIdentity')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape($outputIdentityAcquisitionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $commandEvidenceText,
            [regex]::Escape($completeIdentityAcquisitionText)
        )).Count -ne 1
    ) {
        throw "IR-S1 coordinator command-evidence retained binding inventory is invalid."
    }
    $normalCommandEvidenceStart = $brokerText.IndexOf(
        '            Add-CoordinatorCommandEvidence -MaximumOrdinal $ordinal'
    )
    $normalCommandEvidenceEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker '            if ($scenario -ceq "delayed_permit_consumption") {' `
        -PredecessorIndex $normalCommandEvidenceStart
    if (
        $normalCommandEvidenceStart -lt 0 -or
        $normalCommandEvidenceEnd -le $normalCommandEvidenceStart
    ) {
        throw "IR-S1 normal command-evidence handoff boundaries are invalid."
    }
    $normalCommandEvidenceText = $brokerText.Substring(
        $normalCommandEvidenceStart,
        $normalCommandEvidenceEnd - $normalCommandEvidenceStart
    )
    $normalCommandEvidenceCallIndex = $normalCommandEvidenceText.IndexOf(
        'Add-CoordinatorCommandEvidence -MaximumOrdinal $ordinal'
    )
    $normalOutputBindingGuardIndex = Get-IrS1OrdinalIndexAfter `
        -Text $normalCommandEvidenceText `
        -Marker '$script:activeCommandDeadlineContext.CommandOutputSha256 -cnotmatch' `
        -PredecessorIndex $normalCommandEvidenceCallIndex
    $normalCompleteBindingGuardIndex = Get-IrS1OrdinalIndexAfter `
        -Text $normalCommandEvidenceText `
        -Marker '$script:activeCommandDeadlineContext.CommandCompleteSha256 -cnotmatch' `
        -PredecessorIndex $normalOutputBindingGuardIndex
    $normalBindingRejectionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $normalCommandEvidenceText `
        -Marker 'Completed command evidence lacks independent retained hash bindings.' `
        -PredecessorIndex $normalCompleteBindingGuardIndex
    $normalCompletionPermitIndex = Get-IrS1OrdinalIndexAfter `
        -Text $normalCommandEvidenceText `
        -Marker '$completionHandoffPermit = Resolve-ActiveCommandDeadline' `
        -PredecessorIndex $normalBindingRejectionIndex
    if (
        $normalCommandEvidenceCallIndex -lt 0 -or
        $normalOutputBindingGuardIndex -le $normalCommandEvidenceCallIndex -or
        $normalCompleteBindingGuardIndex -le $normalOutputBindingGuardIndex -or
        $normalBindingRejectionIndex -le $normalCompleteBindingGuardIndex -or
        $normalCompletionPermitIndex -le $normalBindingRejectionIndex -or
        ([regex]::Matches(
            $normalCommandEvidenceText,
            [regex]::Escape('"^[0-9A-F]{64}$"')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $normalCommandEvidenceText,
            [regex]::Escape('"^[0-9A-F]{64}$" -or')
        )).Count -ne 1
    ) {
        throw "IR-S1 completed command evidence is not independently bound before handoff."
    }
    $postCommandEvidenceCallIndex = $brokerText.IndexOf(
        '    Add-CoordinatorCommandEvidence -MaximumOrdinal $commandCount'
    )
    $postCommandEvidenceRetentionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker '    Assert-RetainedPathIdentities' `
        -PredecessorIndex $postCommandEvidenceCallIndex
    $postCommandEvidenceTerminalIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker '    if ($null -eq $script:activeCommandDeadlineContext)' `
        -PredecessorIndex $postCommandEvidenceRetentionIndex
    if (
        $postCommandEvidenceCallIndex -lt 0 -or
        $postCommandEvidenceRetentionIndex -le $postCommandEvidenceCallIndex -or
        $postCommandEvidenceTerminalIndex -le $postCommandEvidenceRetentionIndex
    ) {
        throw "IR-S1 post-command evidence retention is not complete before terminal handling."
    }
    $overrunDispositionIndex = $completionHandoffText.IndexOf(
        'if ($monitorResult.Outcome -ceq "MONITOR_OVERRUN")'
    )
    $minimumSampleGuardIndex = $completionHandoffText.IndexOf(
        '$monitorResult.SampleCount -lt 2'
    )
    if (
        $overrunDispositionIndex -lt 0 -or
        $minimumSampleGuardIndex -le $overrunDispositionIndex -or
        ([regex]::Matches(
            $completionHandoffText,
            [regex]::Escape('$monitorResult.Outcome -ceq "MONITOR_OVERRUN"')
        )).Count -ne 1 -or
        -not $completionHandoffText.Contains('$scenario -cne "monitor_overrun"') -or
        -not $completionHandoffText.Contains('-not $monitorOverrunDetected') -or
        -not $completionHandoffText.Contains(
            '$script:activeCommandDeadlineContext.State -cne "MONITOR_OVERRUN_COMMITTED"'
        ) -or
        -not $completionHandoffText.Contains('$monitorResult.SampleCount -ne $fullBatchFixtureSamplesPerBatch') -or
        -not $completionHandoffText.Contains('$script:observationState.CadenceSequence -ne $fullBatchFixtureSamplesPerBatch') -or
        -not $completionHandoffText.Contains('$script:observationState.DurableBatchSequence -ne 1') -or
        -not $completionHandoffText.Contains('$script:observationState.BatchBuffer.Count -ne 0') -or
        -not $completionHandoffText.Contains(
            '$monitorResult.Outcome -cnotin @("COORDINATOR_LOST", "STOP_REQUESTED", "TIMEOUT")'
        ) -or
        $completionHandoffText.Contains(
            '$monitorResult.Outcome -cnotin @("COORDINATOR_LOST", "STOP_REQUESTED", "TIMEOUT", "MONITOR_OVERRUN")'
        )
    ) {
        throw "IR-S1 monitor-overrun disposition is not exact and minimum-preserving."
    }
    $timeoutOverwriteGuardStateListText = @'
        $script:activeCommandDeadlineContext.State -in @(
            "MONITOR_OVERRUN_PUBLICATION_ARMED",
            "MONITOR_OVERRUN_PUBLISHED_PENDING_VALIDATION",
            "MONITOR_OVERRUN_PUBLICATION_FAULT_COMMITTED",
            "MONITOR_OVERRUN_COMMITTED",
            "MONITOR_OVERRUN_TERMINAL_ACCEPTED"
        )
'@
    $activeDeadlineContextFunctionStart = $brokerText.IndexOf(
        'function New-ActiveCommandDeadlineContext {'
    )
    $timeoutOutcomeFunctionStart = $brokerText.IndexOf(
        'function Invoke-CommandTimeoutOutcome {'
    )
    $processTempCleanupFunctionStart = $brokerText.IndexOf(
        'function Ensure-ProcessTempCleanup {'
    )
    if (
        $commandTimeoutResultFunctionStart -lt 0 -or
        $activeDeadlineContextFunctionStart -le $commandTimeoutResultFunctionStart -or
        $timeoutOutcomeFunctionStart -lt 0 -or
        $processTempCleanupFunctionStart -le $timeoutOutcomeFunctionStart
    ) {
        throw "IR-S1 timeout-overwrite guard source boundaries are invalid."
    }
    $commandTimeoutResultFunctionText = $brokerText.Substring(
        $commandTimeoutResultFunctionStart,
        $activeDeadlineContextFunctionStart - $commandTimeoutResultFunctionStart
    )
    $timeoutOutcomeFunctionText = $brokerText.Substring(
        $timeoutOutcomeFunctionStart,
        $processTempCleanupFunctionStart - $timeoutOutcomeFunctionStart
    )
    $newTimeoutStateGuardIndex = $commandTimeoutResultFunctionText.IndexOf(
        '$script:activeCommandDeadlineContext.State -in @('
    )
    $newTimeoutReconciliationIndex = $commandTimeoutResultFunctionText.IndexOf(
        '$reconciliation = Invoke-TerminateFirstBoundedJobReconciliation'
    )
    $timeoutOutcomeStateGuardIndex = $timeoutOutcomeFunctionText.IndexOf(
        '$script:activeCommandDeadlineContext.State -in @('
    )
    $timeoutOutcomeMutationIndex = $timeoutOutcomeFunctionText.IndexOf(
        '$script:activeCommandDeadlineContext.State = "TIMED_OUT"'
    )
    $timeoutOutcomeContainmentIndex = $timeoutOutcomeFunctionText.IndexOf(
        'Invoke-CommandTimeoutContainment -TimeoutResult $TimeoutResult'
    )
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($timeoutOverwriteGuardStateListText)
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('A committed or armed monitor-overrun transition cannot be overwritten by timeout.')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('A committed or armed monitor-overrun transition cannot enter timeout containment.')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$overrunTerminalContext.State = "MONITOR_OVERRUN_TERMINAL_ACCEPTED"')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$script:terminalPermitDisposition = "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"')
        )).Count -ne 1 -or
        $newTimeoutStateGuardIndex -lt 0 -or
        $newTimeoutReconciliationIndex -le $newTimeoutStateGuardIndex -or
        $timeoutOutcomeStateGuardIndex -lt 0 -or
        $timeoutOutcomeMutationIndex -le $timeoutOutcomeStateGuardIndex -or
        $timeoutOutcomeContainmentIndex -le $timeoutOutcomeMutationIndex
    ) {
        throw "IR-S1 monitor-overrun lifecycle cannot prevent timeout overwrite or exact terminal acceptance."
    }
    $boundChildStart = $brokerText.IndexOf(
        'public sealed class MrieIrS1BoundChild : IDisposable'
    )
    $boundChildEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`npublic static class MrieIrS1BrokerJob" `
        -PredecessorIndex $boundChildStart
    if ($boundChildStart -lt 0 -or $boundChildEnd -le $boundChildStart) {
        throw "IR-S1 retained child-identity source boundaries are invalid."
    }
    $boundChildText = $brokerText.Substring(
        $boundChildStart,
        $boundChildEnd - $boundChildStart
    )
    foreach ($requiredBoundChildText in @(
        'bool hasCreationIdentity = ProcessCreationFileTimeUtc != null;',
        'bool hasImageIdentity = ProcessImagePath != null;',
        'if (hasCreationIdentity != hasImageIdentity)',
        'The retained child identity is incomplete.',
        'if (hasCreationIdentity && ProcessCreationFileTimeUtc != observedCreation)',
        'uint waitResult = WaitForSingleObject(retained, 0);',
        'if (waitResult == WaitObject0)',
        'The initial child image identity is unavailable after exit.',
        'int imageError = Marshal.GetLastWin32Error();',
        'uint raceWaitResult = WaitForSingleObject(retained, 0);',
        'if (raceWaitResult == WaitObject0)',
        'if (raceWaitResult != WaitTimeout)',
        'throw new Win32Exception(imageError);',
        'if (hasImageIdentity && !String.Equals(',
        'if (waitResult != WaitTimeout)'
    )) {
        if (-not $boundChildText.Contains($requiredBoundChildText)) {
            throw "IR-S1 retained child identity is not exit-aware and fail-closed."
        }
    }
    if (
        ([regex]::Matches(
            $boundChildText,
            [regex]::Escape('if (waitResult == WaitFailed)')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $boundChildText,
            [regex]::Escape('if (raceWaitResult == WaitFailed)')
        )).Count -ne 1 -or
        $boundChildText.IndexOf(
            'if (hasCreationIdentity && ProcessCreationFileTimeUtc != observedCreation)'
        ) -ge $boundChildText.IndexOf(
            'uint waitResult = WaitForSingleObject(retained, 0);'
        ) -or
        $boundChildText.IndexOf(
            'uint waitResult = WaitForSingleObject(retained, 0);'
        ) -ge $boundChildText.IndexOf('if (!QueryFullProcessImageName(') -or
        $boundChildText.IndexOf('if (!QueryFullProcessImageName(') -ge
            $boundChildText.IndexOf(
                'uint raceWaitResult = WaitForSingleObject(retained, 0);'
            )
    ) {
        throw "IR-S1 retained child identity ordering or wait-failure handling is invalid."
    }
    $continuousMonitorStart = $brokerText.IndexOf(
        'function Invoke-ContinuousChildMonitoring {'
    )
    $continuousMonitorEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`nfunction Assert-ValidStopRequest {" `
        -PredecessorIndex $continuousMonitorStart
    if ($continuousMonitorStart -lt 0 -or $continuousMonitorEnd -le $continuousMonitorStart) {
        throw "IR-S1 continuous-monitor source boundaries are invalid."
    }
    $continuousMonitorText = $brokerText.Substring(
        $continuousMonitorStart,
        $continuousMonitorEnd - $continuousMonitorStart
    )
    $observedTerminalSignalDerivationText = @'
        $activeProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)
        $commandCompleteObserved = [System.IO.File]::Exists($CompletePath)
        $observedTerminalSignal = if (-not $coordinatorAlive) {
            "COORDINATOR_LOST"
        }
        elseif ($stopRequested) {
            "STOP_REQUESTED"
        }
        elseif ($commandCompleteObserved -or $activeProcesses -eq 0) {
            "CHILD_EXITED"
        }
        else {
            "NONE"
        }
        $afterTerminalObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()
'@
    if (
        ([regex]::Matches(
            $continuousMonitorText,
            [regex]::Escape($observedTerminalSignalDerivationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $continuousMonitorText,
            [regex]::Escape('$activeProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $continuousMonitorText,
            [regex]::Escape('$commandCompleteObserved -or $activeProcesses -eq 0')
        )).Count -ne 1 -or
        -not $continuousMonitorText.Contains('Outcome = "CHILD_EXITED"') -or
        $continuousMonitorText.Contains(
            '$beforeTerminalObservationTicks -ge $intervalDeadlineTicks'
        ) -or
        $continuousMonitorText -match
            '\$activeProcesses\s*-(?:eq|ne|gt|ge|lt|le)\s*1\b' -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('[MrieIrS1BrokerJob]::Active($jobHandle) -ne 1')
        )).Count -ne 2
    ) {
        throw "IR-S1 process-tree cardinality is not exact before resume and positive after resume."
    }
    if ($brokerText.Contains('throw "The Job Object was not empty between commands."')) {
        throw "IR-S1 capacity convergence is followed by a stale global Job Object sample."
    }
    $capacityFunctionStart = $brokerText.IndexOf(
        'function Invoke-SyntheticCapacityBoundarySamples {'
    )
    $capacityFunctionEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`nfunction Invoke-ContinuousChildMonitoring {" `
        -PredecessorIndex $capacityFunctionStart
    if ($capacityFunctionStart -lt 0 -or $capacityFunctionEnd -le $capacityFunctionStart) {
        throw "IR-S1 capacity-proof source boundaries are invalid."
    }
    $capacityFunctionText = $brokerText.Substring(
        $capacityFunctionStart,
        $capacityFunctionEnd - $capacityFunctionStart
    )
    $batchFunctionStart = $brokerText.IndexOf('function Write-ContinuousRevalidationBatch {')
    $batchFunctionEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`nfunction Write-ContinuousRevalidationSample {" `
        -PredecessorIndex $batchFunctionStart
    $sampleFunctionEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker "`nfunction Assert-IrS1SampleCapacity {" `
        -PredecessorIndex $batchFunctionEnd
    if (
        $batchFunctionStart -lt 0 -or
        $batchFunctionEnd -le $batchFunctionStart -or
        $sampleFunctionEnd -le $batchFunctionEnd
    ) {
        throw "IR-S1 continuous-batch source boundaries are invalid."
    }
    $batchFunctionText = $brokerText.Substring(
        $batchFunctionStart,
        $batchFunctionEnd - $batchFunctionStart
    )
    $sampleFunctionText = $brokerText.Substring(
        $batchFunctionEnd,
        $sampleFunctionEnd - $batchFunctionEnd
    )
    $exactBatchTargetSelectorText = @'
    $expectedSamplesPerBatch = if ($scenario -cin @(
        "batch_flush_deadline_crossing",
        "monitor_overrun"
    )) {
        $fullBatchFixtureSamplesPerBatch
    }
    elseif ($scenario -ceq "fast_schedule_capacity_boundary") {
        $capacityFixtureSamplesPerBatch
    }
    else {
        $capacitySamplesPerBatch
    }
'@
    $exactCapacityTailText = @'
    if ($script:observationState.BatchBuffer.Count -ne 1) {
        throw "The deterministic 20-sample fixture did not leave its exact one-sample tail."
    }
    $syntheticTailResult = Write-ContinuousRevalidationBatch `
        -CommandOrdinal $CommandOrdinal `
        -CommandDeadlineTicks $CommandDeadlineTicks `
        -CommandDeadlineSha256 $CommandDeadlineSha256 `
        -Partial
    if ($syntheticTailResult.Outcome -ceq "TIMEOUT") { return $syntheticTailResult }
    if ($script:observationState.BatchBuffer.Count -ne 0) {
        throw "The deterministic 20-sample fixture did not admit its one-sample tail."
    }
'@
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($exactBatchTargetSelectorText)
        )).Count -ne 2 -or
        -not $batchFunctionText.Contains(
            '$samples.Count -gt $expectedSamplesPerBatch -or (-not $Partial -and $samples.Count -ne $expectedSamplesPerBatch)'
        ) -or
        -not $sampleFunctionText.Contains(
            '$script:observationState.BatchBuffer.Count -eq $expectedSamplesPerBatch'
        ) -or
        ([regex]::Matches(
            $capacityFunctionText,
            [regex]::Escape('$script:observationState.BatchBuffer.Count -eq $capacityFixtureSamplesPerBatch')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape(').Length -gt 1900')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $capacityFunctionText,
            [regex]::Escape($exactCapacityTailText)
        )).Count -ne 1
    ) {
        throw "IR-S1 ordinary batching, the 19+1 capacity fixture, and exact ten-sample fixtures are not separated."
    }
    $capacityReconciliationText = @'
    $capacityReconciliation = Invoke-TerminateFirstBoundedJobReconciliation `
        -ExitCode 410 `
        -Purpose "CAPACITY_FIXTURE_COMPLETION" `
        -BoundMilliseconds $jobReconciliationTimeoutMilliseconds
    if ($capacityReconciliation.active_processes_final -ne 0) {
        throw "The capacity fixture did not reconcile to zero."
    }
'@
    $capacityReconciliationIndex = $capacityFunctionText.IndexOf(
        $capacityReconciliationText,
        [StringComparison]::Ordinal
    )
    $capacityCompletionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $capacityFunctionText `
        -Marker '$script:syntheticCapacityCommandsCompleted++' `
        -PredecessorIndex $capacityReconciliationIndex
    if (
        $capacityReconciliationIndex -lt 0 -or
        $capacityCompletionIndex -le $capacityReconciliationIndex -or
        ([regex]::Matches(
            $capacityFunctionText,
            [regex]::Escape($capacityReconciliationText)
        )).Count -ne 1
    ) {
        throw "IR-S1 capacity fixture lacks exact terminate-first zero convergence."
    }
    $postJobOverrunCallText = @'
        if ($afterTerminalObservationTicks -ge $intervalDeadlineTicks) {
            return (Write-MonitorOverrunEvidence `
                -CommandOrdinal $CommandOrdinal `
                -ScheduledMonotonicTicks $scheduledTicks `
                -ObservedMonotonicTicks $afterTerminalObservationTicks `
                -CommandDeadlineIssuedTicks $CommandDeadlineIssuedTicks `
                -CommandDeadlineTicks $CommandDeadlineTicks `
                -CommandDeadlineSha256 $CommandDeadlineSha256 `
                -SampleCount $commandSampleCount `
                -ObservedTerminalSignal $observedTerminalSignal)
        }
'@
    if (([regex]::Matches(
        $continuousMonitorText,
        [regex]::Escape($postJobOverrunCallText)
    )).Count -ne 1) {
        throw "IR-S1 continuous-monitor post-job overrun call is not exact."
    }
    $continuousMonitorPrecedenceCursor = -1
    foreach ($continuousMonitorPrecedenceMarker in @(
        '-PrecedenceStage "AFTER_JOB_AND_COMPLETION_OBSERVATION"',
        'if ($observedTerminalSignal -ceq "CHILD_EXITED")',
        '-PrecedenceStage "BEFORE_CHILD_EXIT_OUTCOME"',
        'return [pscustomobject]@{ Outcome = "CHILD_EXITED"; SampleCount = $commandSampleCount }',
        'if ($afterTerminalObservationTicks -ge $intervalDeadlineTicks)',
        '-ObservedTerminalSignal $observedTerminalSignal)',
        '$sample = Write-ContinuousRevalidationSample'
    )) {
        if (([regex]::Matches(
            $continuousMonitorText,
            [regex]::Escape($continuousMonitorPrecedenceMarker)
        )).Count -ne 1) {
            throw "IR-S1 continuous-monitor child-exit precedence marker is not unique."
        }
        $continuousMonitorPrecedenceNext = if ($continuousMonitorPrecedenceCursor -lt 0) {
            $continuousMonitorText.IndexOf(
                $continuousMonitorPrecedenceMarker,
                [StringComparison]::Ordinal
            )
        }
        else {
            Get-IrS1OrdinalIndexAfter `
                -Text $continuousMonitorText `
                -Marker $continuousMonitorPrecedenceMarker `
                -PredecessorIndex $continuousMonitorPrecedenceCursor
        }
        if ($continuousMonitorPrecedenceNext -le $continuousMonitorPrecedenceCursor) {
            throw "IR-S1 continuous-monitor child-exit precedence is invalid."
        }
        $continuousMonitorPrecedenceCursor = $continuousMonitorPrecedenceNext
    }
    $forcedOverrunBranchStart = $continuousMonitorText.IndexOf(
        'if ($forceDeadlineCrossingDuringTerminalObservation) {'
    )
    $forcedOverrunBranchEnd = Get-IrS1OrdinalIndexAfter `
        -Text $continuousMonitorText `
        -Marker '$beforeCoordinatorObservationTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()' `
        -PredecessorIndex $forcedOverrunBranchStart
    if (
        $forcedOverrunBranchStart -lt 0 -or
        $forcedOverrunBranchEnd -le $forcedOverrunBranchStart
    ) {
        throw "IR-S1 forced monitor-overrun source boundaries are invalid."
    }
    $forcedOverrunBranchText = $continuousMonitorText.Substring(
        $forcedOverrunBranchStart,
        $forcedOverrunBranchEnd - $forcedOverrunBranchStart
    )
    $forcedOverrunCallIndex = $forcedOverrunBranchText.IndexOf(
        'return (Write-MonitorOverrunEvidence `',
        [StringComparison]::Ordinal
    )
    $forcedOverrunSignalIndex = Get-IrS1OrdinalIndexAfter `
        -Text $forcedOverrunBranchText `
        -Marker '-ObservedTerminalSignal "NONE")' `
        -PredecessorIndex $forcedOverrunCallIndex
    if (
        $forcedOverrunCallIndex -lt 0 -or
        $forcedOverrunSignalIndex -le $forcedOverrunCallIndex -or
        ([regex]::Matches(
            $forcedOverrunBranchText,
            [regex]::Escape('return (Write-MonitorOverrunEvidence `')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $forcedOverrunBranchText,
            [regex]::Escape('-ObservedTerminalSignal "NONE")')
        )).Count -ne 1
    ) {
        throw "IR-S1 forced monitor overrun can inherit a stale terminal signal."
    }
    $cleanupActiveText = @'
                $cleanupActiveProcesses = [MrieIrS1BrokerJob]::Active($jobHandle)
                if ($cleanupActiveProcesses -eq 0) {
                    throw "The cleanup-ordering child was not active."
                }
                Write-CreateOnceJson -Path (Join-Path $stateRoot "cleanup-refused-active-job.json") -Value ([ordered]@{
                    active_processes = [int64]$cleanupActiveProcesses
'@
    if (([regex]::Matches(
        $brokerText,
        [regex]::Escape($cleanupActiveText)
    )).Count -ne 1) {
        throw "IR-S1 active-cleanup refusal does not retain the actual positive process-tree count."
    }
    if (
        ([regex]::Matches(
            $brokerText,
            'public static void Terminate\(MrieIrS1BrokerJobHandle job, uint exitCode\)'
        )).Count -ne 1 -or
        $brokerText -match 'public static void Stop\(' -or
        $brokerText -match 'private const uint StopAccess'
    ) {
        throw "IR-S1 broker Job Object exposes a lifecycle primitive other than exact termination."
    }

    $brokerDiagnosticScalarNormalizerStart = $brokerText.IndexOf(
        "function ConvertTo-BrokerDiagnosticScalarMessage {"
    )
    $brokerDiagnosticConstructorStart = $brokerText.IndexOf(
        "function New-BrokerFailureDiagnostic {"
    )
    $brokerDiagnosticWriterStart = $brokerText.IndexOf(
        "function Write-BrokerFailureDiagnosticToStandardError {"
    )
    $brokerDiagnosticWriterEnd = Get-IrS1OrdinalIndexAfter `
        -Text $brokerText `
        -Marker '$timeoutScenarioRegistryBytes =' `
        -PredecessorIndex $brokerDiagnosticWriterStart
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('function ConvertTo-BrokerDiagnosticScalarMessage {')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('function New-BrokerFailureDiagnostic {')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('function Write-BrokerFailureDiagnosticToStandardError {')
        )).Count -ne 1 -or
        $brokerDiagnosticScalarNormalizerStart -lt 0 -or
        $brokerDiagnosticConstructorStart -le $brokerDiagnosticScalarNormalizerStart -or
        $brokerDiagnosticWriterStart -le $brokerDiagnosticConstructorStart -or
        $brokerDiagnosticWriterEnd -le $brokerDiagnosticWriterStart
    ) {
        throw "IR-S1 broker failure-diagnostic source boundaries are invalid."
    }
    $brokerDiagnosticScalarNormalizerText = $brokerText.Substring(
        $brokerDiagnosticScalarNormalizerStart,
        $brokerDiagnosticConstructorStart - $brokerDiagnosticScalarNormalizerStart
    )
    $brokerDiagnosticConstructorText = $brokerText.Substring(
        $brokerDiagnosticConstructorStart,
        $brokerDiagnosticWriterStart - $brokerDiagnosticConstructorStart
    )
    $brokerDiagnosticWriterText = $brokerText.Substring(
        $brokerDiagnosticWriterStart,
        $brokerDiagnosticWriterEnd - $brokerDiagnosticWriterStart
    )
    foreach ($requiredScalarNormalizerText in @(
        '[char]::IsHighSurrogate($character)',
        '[char]::IsLowSurrogate($Message[$index + 1])',
        '[char]::IsLowSurrogate($character)',
        '[void]$builder.Append([char]0xFFFD)',
        '$repaired = $true',
        'Message = $builder.ToString()',
        'Repaired = $repaired'
    )) {
        if (-not $brokerDiagnosticScalarNormalizerText.Contains($requiredScalarNormalizerText)) {
            throw "IR-S1 broker diagnostic scalar normalization is incomplete."
        }
    }
    foreach ($brokerDiagnosticStage in @(
        "VALIDATE_AUTHORIZATION_RECORD",
        "VALIDATE_GOVERNING_IDENTITY_RECORD",
        "ORCHESTRATE_REHEARSAL",
        "CONTINUOUS_CHILD_MONITORING",
        "COMMAND_COMPLETION_HANDOFF",
        "TERMINATE_AND_CLEANUP",
        "PUBLISH_INVENTORY",
        "PUBLISH_TERMINAL"
    )) {
        if (-not $brokerDiagnosticConstructorText.Contains('"' + $brokerDiagnosticStage + '"')) {
            throw "IR-S1 broker failure diagnostic lacks a finite governed stage."
        }
    }
    foreach ($requiredBrokerDiagnosticText in @(
        '$originalMessage = [string]$Exception.Message',
        '$scalarMessage = ConvertTo-BrokerDiagnosticScalarMessage -Message $originalMessage',
        '$normalizedMessage = [string]$scalarMessage.Message',
        '$redactedMessage = $redactedMessage.Replace($stateRoot, "<STATE_ROOT>")',
        '$redactedMessage = $redactedMessage.Replace($projectRoot, "<PROJECT_ROOT>")',
        '$redactedMessage = [regex]::Replace($redactedMessage, ''[\p{Cc}]'', "?")',
        '$messageTruncated = $redactedMessage.Length -gt 1024',
        '[char]::IsHighSurrogate($redactedMessage[$prefixLength - 1])',
        '[char]::IsLowSurrogate($redactedMessage[$prefixLength])',
        '$exceptionType -cnotmatch ''\A[A-Za-z_][A-Za-z0-9_.+`]*\z''',
        'exception_message_scalar_repaired = [bool]$scalarMessage.Repaired',
        'exception_message_sha256 = Get-Sha256Hex -Bytes ($utf8.GetBytes($normalizedMessage))',
        'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"',
        '(ConvertTo-CanonicalBytes -Value $diagnostic).Length -gt $brokerFailureDiagnosticMaximumBytes'
    )) {
        if (-not $brokerDiagnosticConstructorText.Contains($requiredBrokerDiagnosticText)) {
            throw "IR-S1 broker failure diagnostic lacks an exact bounded or redacted invariant."
        }
    }
    $brokerDiagnosticFieldIndex = -1
    foreach ($brokerDiagnosticField in @(
        "exception_hresult",
        "exception_message_prefix",
        "exception_message_scalar_repaired",
        "exception_message_sha256",
        "exception_message_truncated",
        "exception_type",
        "schema",
        "stage"
    )) {
        $nextBrokerDiagnosticFieldIndex = $brokerDiagnosticConstructorText.IndexOf(
            "        $brokerDiagnosticField ="
        )
        if ($nextBrokerDiagnosticFieldIndex -le $brokerDiagnosticFieldIndex) {
            throw "IR-S1 broker failure diagnostic field order differs from the exact contract."
        }
        $brokerDiagnosticFieldIndex = $nextBrokerDiagnosticFieldIndex
    }
    $writerCanonicalIndex = $brokerDiagnosticWriterText.IndexOf(
        '$diagnosticBytes = ConvertTo-CanonicalBytes -Value $Diagnostic'
    )
    $writerBoundIndex = $brokerDiagnosticWriterText.IndexOf(
        'if ($diagnosticBytes.Length -gt $brokerFailureDiagnosticMaximumBytes)'
    )
    $writerFrameIndex = $brokerDiagnosticWriterText.IndexOf(
        '$framedBytes = New-Object byte[] ($diagnosticBytes.Length + 1)'
    )
    $writerLfIndex = $brokerDiagnosticWriterText.IndexOf(
        '$framedBytes[$diagnosticBytes.Length] = 10'
    )
    $writerOpenIndex = $brokerDiagnosticWriterText.IndexOf(
        '$standardError = [Console]::OpenStandardError()'
    )
    $writerWriteIndex = $brokerDiagnosticWriterText.IndexOf(
        '$standardError.Write($framedBytes, 0, $framedBytes.Length)'
    )
    $writerFlushIndex = $brokerDiagnosticWriterText.IndexOf('$standardError.Flush()')
    if (
        -not $brokerText.Contains('$brokerFailureDiagnosticMaximumBytes = 4095') -or
        $writerCanonicalIndex -lt 0 -or
        $writerCanonicalIndex -ge $writerBoundIndex -or
        $writerBoundIndex -ge $writerFrameIndex -or
        $writerFrameIndex -ge $writerLfIndex -or
        $writerLfIndex -ge $writerOpenIndex -or
        $writerOpenIndex -ge $writerWriteIndex -or
        $writerWriteIndex -ge $writerFlushIndex -or
        ([regex]::Matches($brokerText, '\[Console\]::OpenStandardError\(\)')).Count -ne 1 -or
        $brokerDiagnosticWriterText.Contains('WriteLine') -or
        $brokerDiagnosticWriterText.Contains('Write-Error') -or
        $brokerDiagnosticWriterText.Contains('$framedBytes[$diagnosticBytes.Length] = 13') -or
        $brokerDiagnosticConstructorText.Contains('$utf8.GetBytes($originalMessage)')
    ) {
        throw "IR-S1 broker stderr is not one canonical diagnostic bounded to 4096 LF-framed bytes."
    }

    $earlyBrokerFailureBranchSpecs = @(
        [pscustomobject]@{
            EndMarker = '$canonicalRequest = [ordered]@{'
            ExceptionVariable = '$authorizationFailureException'
            DiagnosticVariable = '$authorizationFailureDiagnostic'
            Detail = 'AUTHORIZATION_FILE_MISMATCH'
            Scenario = 'authorization_file_mismatch'
            Stage = 'VALIDATE_AUTHORIZATION_RECORD'
        },
        [pscustomobject]@{
            EndMarker = 'Assert-RetainedPathIdentities'
            ExceptionVariable = '$identityFailureException'
            DiagnosticVariable = '$identityFailureDiagnostic'
            Detail = 'GOVERNING_IDENTITY_MISMATCH'
            Scenario = 'identity_manifest_mismatch'
            Stage = 'VALIDATE_GOVERNING_IDENTITY_RECORD'
        }
    )
    foreach ($earlyBrokerFailureBranchSpec in $earlyBrokerFailureBranchSpecs) {
        $earlyBrokerFailureBranchMarker = (
            'if ([string]$payload.scenario -ceq "' +
                $earlyBrokerFailureBranchSpec.Scenario + '")'
        )
        if (([regex]::Matches(
            $brokerText,
            [regex]::Escape($earlyBrokerFailureBranchMarker)
        )).Count -ne 1) {
            throw "IR-S1 broker governed early bounded-failure branch is not unique."
        }
        $earlyBrokerFailureBranchStart = $brokerText.IndexOf(
            $earlyBrokerFailureBranchMarker
        )
        $earlyBrokerFailureBranchEnd = Get-IrS1OrdinalIndexAfter `
            -Text $brokerText `
            -Marker $earlyBrokerFailureBranchSpec.EndMarker `
            -PredecessorIndex $earlyBrokerFailureBranchStart
        if (
            $earlyBrokerFailureBranchStart -lt 0 -or
            $earlyBrokerFailureBranchEnd -le $earlyBrokerFailureBranchStart
        ) {
            throw "IR-S1 broker early bounded-failure branch boundaries are invalid."
        }
        $earlyBrokerFailureBranchText = $brokerText.Substring(
            $earlyBrokerFailureBranchStart,
            $earlyBrokerFailureBranchEnd - $earlyBrokerFailureBranchStart
        )
        $earlyBrokerFailureConstructorIndex = $earlyBrokerFailureBranchText.IndexOf(
            $earlyBrokerFailureBranchSpec.DiagnosticVariable +
                ' = New-BrokerFailureDiagnostic'
        )
        $earlyBrokerFailureExceptionBindingIndex = Get-IrS1OrdinalIndexAfter `
            -Text $earlyBrokerFailureBranchText `
            -Marker ('-Exception ' + $earlyBrokerFailureBranchSpec.ExceptionVariable) `
            -PredecessorIndex $earlyBrokerFailureConstructorIndex
        $earlyBrokerFailureStageBindingIndex = Get-IrS1OrdinalIndexAfter `
            -Text $earlyBrokerFailureBranchText `
            -Marker ('-Stage "' + $earlyBrokerFailureBranchSpec.Stage + '"') `
            -PredecessorIndex $earlyBrokerFailureExceptionBindingIndex
        $earlyBrokerFailurePublishIndex = $earlyBrokerFailureBranchText.IndexOf(
            'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value ([ordered]@{'
        )
        $earlyBrokerFailureRecordBindingIndex = Get-IrS1OrdinalIndexAfter `
            -Text $earlyBrokerFailureBranchText `
            -Marker ('failure_diagnostic = ' + $earlyBrokerFailureBranchSpec.DiagnosticVariable) `
            -PredecessorIndex $earlyBrokerFailurePublishIndex
        $earlyBrokerFailureStderrIndex = $earlyBrokerFailureBranchText.IndexOf(
            'Write-BrokerFailureDiagnosticToStandardError'
        )
        $earlyBrokerFailureStderrBindingIndex = Get-IrS1OrdinalIndexAfter `
            -Text $earlyBrokerFailureBranchText `
            -Marker ('-Diagnostic ' + $earlyBrokerFailureBranchSpec.DiagnosticVariable) `
            -PredecessorIndex $earlyBrokerFailureStderrIndex
        $earlyBrokerFailureExitIndex = $earlyBrokerFailureBranchText.IndexOf('exit 1')
        if (
            $earlyBrokerFailureConstructorIndex -lt 0 -or
            $earlyBrokerFailureExceptionBindingIndex -le $earlyBrokerFailureConstructorIndex -or
            $earlyBrokerFailureStageBindingIndex -le $earlyBrokerFailureExceptionBindingIndex -or
            $earlyBrokerFailurePublishIndex -le $earlyBrokerFailureStageBindingIndex -or
            $earlyBrokerFailureRecordBindingIndex -le $earlyBrokerFailurePublishIndex -or
            $earlyBrokerFailureStderrIndex -le $earlyBrokerFailurePublishIndex -or
            $earlyBrokerFailureStderrBindingIndex -le $earlyBrokerFailureStderrIndex -or
            $earlyBrokerFailureExitIndex -le $earlyBrokerFailureStderrIndex -or
            ([regex]::Matches(
                $earlyBrokerFailureBranchText,
                'New-BrokerFailureDiagnostic'
            )).Count -ne 1 -or
            ([regex]::Matches(
                $earlyBrokerFailureBranchText,
                [regex]::Escape('-Exception ' + $earlyBrokerFailureBranchSpec.ExceptionVariable)
            )).Count -ne 1 -or
            ([regex]::Matches(
                $earlyBrokerFailureBranchText,
                [regex]::Escape('-Stage "' + $earlyBrokerFailureBranchSpec.Stage + '"')
            )).Count -ne 1 -or
            ([regex]::Matches($earlyBrokerFailureBranchText, 'Write-CreateOnceJson')).Count -ne 1 -or
            ([regex]::Matches(
                $earlyBrokerFailureBranchText,
                'Write-BrokerFailureDiagnosticToStandardError'
            )).Count -ne 1 -or
            ([regex]::Matches($earlyBrokerFailureBranchText, '(?m)^\s*exit 1\s*$')).Count -ne 1 -or
            -not $earlyBrokerFailureBranchText.Contains(
                '-Stage "' + $earlyBrokerFailureBranchSpec.Stage + '"'
            ) -or
            -not $earlyBrokerFailureBranchText.Contains(
                'detail = "' + $earlyBrokerFailureBranchSpec.Detail + '"'
            ) -or
            -not $earlyBrokerFailureBranchText.Contains(
                'failure_diagnostic = ' + $earlyBrokerFailureBranchSpec.DiagnosticVariable
            ) -or
            -not $earlyBrokerFailureBranchText.Contains(
                '-Diagnostic ' + $earlyBrokerFailureBranchSpec.DiagnosticVariable
            ) -or
            -not $earlyBrokerFailureBranchText.Contains(
                'create_once_publication_disposition = "NONE"'
            ) -or
            -not $earlyBrokerFailureBranchText.Contains(
                'schema = "mrie.ir_s1_boundary_tool_failure.v3"'
            ) -or
            $earlyBrokerFailureBranchText.Contains(
                'throw ' + $earlyBrokerFailureBranchSpec.ExceptionVariable
            )
        ) {
            throw "IR-S1 broker early bounded failure does not publish, emit canonical stderr, and exit in exact order."
        }
    }

    $brokerCatchAnchor = '$brokerFailure = $_'
    if (([regex]::Matches(
        $brokerText,
        [regex]::Escape($brokerCatchAnchor)
    )).Count -ne 1) {
        throw "IR-S1 broker generic catch anchor is not unique."
    }
    $brokerFailureCaptureIndex = $brokerText.IndexOf($brokerCatchAnchor)
    $brokerCatchText = $brokerText.Substring($brokerFailureCaptureIndex)
    $catchExceptionCaptureIndex = $brokerCatchText.IndexOf(
        '$brokerFailureException = $brokerFailure.Exception'
    )
    $catchStageCaptureIndex = $brokerCatchText.IndexOf(
        '$brokerFailureStage = [string]$script:brokerStage'
    )
    $catchMessageCaptureIndex = $brokerCatchText.IndexOf(
        '$brokerFailureOriginalMessage = [string]$brokerFailureException.Message'
    )
    $catchScalarRepairIndex = $brokerCatchText.IndexOf(
        '$brokerFailureScalarMessage = ConvertTo-BrokerDiagnosticScalarMessage'
    )
    $catchMessageShaIndex = $brokerCatchText.IndexOf(
        '$brokerFailureOriginalMessageSha256 = Get-Sha256Hex -Bytes ('
    )
    $catchDiagnosticIndex = $brokerCatchText.IndexOf(
        '$brokerFailureDiagnostic = New-BrokerFailureDiagnostic'
    )
    $catchDiagnosticExceptionBindingIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '-Exception $brokerFailureException' `
        -PredecessorIndex $catchDiagnosticIndex
    $catchDiagnosticStageBindingIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '-Stage $brokerFailureStage' `
        -PredecessorIndex $catchDiagnosticExceptionBindingIndex
    $catchPostSealIndex = $brokerCatchText.IndexOf('$postSealFailure = (')
    $catchTerminateIndex = $brokerCatchText.IndexOf(
        '[MrieIrS1BrokerJob]::Terminate($jobHandle, 197)'
    )
    $catchReconcileIndex = $brokerCatchText.IndexOf('Stop-And-ReconcileJob')
    $catchRemoveIndex = $brokerCatchText.IndexOf('Remove-FakeInstances')
    $catchPublicationGuardIndex = $brokerCatchText.IndexOf(
        'if (-not $terminalWritten -and -not $postSealFailure -and $script:publicationStage -ceq "PRE_INVENTORY")'
    )
    $catchFailureDetailIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '$failureDetail = if (' `
        -PredecessorIndex $catchPublicationGuardIndex
    $catchUnexpectedPrimaryMarker = (
        '$script:failureDetail -ceq "UNEXPECTED_EVIDENCE_ARTIFACT"'
    )
    $catchUnexpectedPrimaryIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker $catchUnexpectedPrimaryMarker `
        -PredecessorIndex $catchFailureDetailIndex
    $catchUnexpectedDetailValueIndex = if ($catchUnexpectedPrimaryIndex -ge 0) {
        $brokerCatchText.IndexOf(
            '"UNEXPECTED_EVIDENCE_ARTIFACT"',
            $catchUnexpectedPrimaryIndex + $catchUnexpectedPrimaryMarker.Length,
            [StringComparison]::Ordinal
        )
    }
    else { -1 }
    $catchCreateOnceFallbackIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker 'elseif ($script:createOnceCommittedFailure)' `
        -PredecessorIndex $catchUnexpectedDetailValueIndex
    $catchDispositionDerivationIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '$createOncePublicationDisposition = if ($script:createOnceCommittedFailure)' `
        -PredecessorIndex $catchCreateOnceFallbackIndex
    $catchDispositionCommittedIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '"CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"' `
        -PredecessorIndex $catchDispositionDerivationIndex
    $catchDispositionNoneIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '"NONE"' `
        -PredecessorIndex $catchDispositionCommittedIndex
    $catchOuterFailureStartIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '$failure = [ordered]@{' `
        -PredecessorIndex $catchDispositionNoneIndex
    $catchOuterFailureDispositionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker 'create_once_publication_disposition = $createOncePublicationDisposition' `
        -PredecessorIndex $catchOuterFailureStartIndex
    $catchOuterFailureDetailIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker 'detail = $failureDetail' `
        -PredecessorIndex $catchOuterFailureDispositionIndex
    $catchOuterFailureDiagnosticIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker 'failure_diagnostic = $brokerFailureDiagnostic' `
        -PredecessorIndex $catchOuterFailureDetailIndex
    $catchOuterFailureSchemaIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker 'schema = "mrie.ir_s1_boundary_tool_failure.v3"' `
        -PredecessorIndex $catchOuterFailureDiagnosticIndex
    $catchFailurePublicationIndex = $brokerCatchText.IndexOf(
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value $failure'
    )
    $catchPostSealNoPublicationIndex = $brokerCatchText.IndexOf('elseif ($postSealFailure)')
    $catchStderrScenarioIndex = $brokerCatchText.IndexOf(
        '$scenario -cne "inventory_seal_failure"'
    )
    $catchStderrSuppressionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $brokerCatchText `
        -Marker '-not $postSealFailure' `
        -PredecessorIndex $catchStderrScenarioIndex
    $catchStderrIndex = $brokerCatchText.IndexOf(
        'Write-BrokerFailureDiagnosticToStandardError'
    )
    if (
        $catchExceptionCaptureIndex -le 0 -or
        $catchStageCaptureIndex -le $catchExceptionCaptureIndex -or
        $catchMessageCaptureIndex -le $catchStageCaptureIndex -or
        $catchScalarRepairIndex -le $catchMessageCaptureIndex -or
        $catchMessageShaIndex -le $catchScalarRepairIndex -or
        $catchDiagnosticIndex -le $catchMessageShaIndex -or
        $catchDiagnosticExceptionBindingIndex -le $catchDiagnosticIndex -or
        $catchDiagnosticStageBindingIndex -le $catchDiagnosticExceptionBindingIndex -or
        $catchPostSealIndex -le $catchDiagnosticStageBindingIndex -or
        $catchTerminateIndex -le $catchPostSealIndex -or
        $catchReconcileIndex -le $catchPostSealIndex -or
        $catchRemoveIndex -le $catchReconcileIndex -or
        $catchPublicationGuardIndex -le $catchTerminateIndex -or
        $catchPublicationGuardIndex -le $catchRemoveIndex -or
        $catchFailureDetailIndex -le $catchPublicationGuardIndex -or
        $catchUnexpectedPrimaryIndex -le $catchFailureDetailIndex -or
        $catchUnexpectedDetailValueIndex -le $catchUnexpectedPrimaryIndex -or
        $catchCreateOnceFallbackIndex -le $catchUnexpectedDetailValueIndex -or
        $catchDispositionDerivationIndex -le $catchCreateOnceFallbackIndex -or
        $catchDispositionCommittedIndex -le $catchDispositionDerivationIndex -or
        $catchDispositionNoneIndex -le $catchDispositionCommittedIndex -or
        $catchOuterFailureStartIndex -le $catchDispositionNoneIndex -or
        $catchOuterFailureDispositionIndex -le $catchOuterFailureStartIndex -or
        $catchOuterFailureDetailIndex -le $catchOuterFailureDispositionIndex -or
        $catchOuterFailureDiagnosticIndex -le $catchOuterFailureDetailIndex -or
        $catchOuterFailureSchemaIndex -le $catchOuterFailureDiagnosticIndex -or
        $catchFailurePublicationIndex -le $catchOuterFailureSchemaIndex -or
        $catchPostSealNoPublicationIndex -le $catchFailurePublicationIndex -or
        $catchStderrScenarioIndex -le $catchPostSealNoPublicationIndex -or
        $catchStderrSuppressionIndex -le $catchStderrScenarioIndex -or
        $catchStderrIndex -le $catchStderrSuppressionIndex -or
        ([regex]::Matches(
            $brokerCatchText,
            [regex]::Escape('$brokerFailureDiagnostic = New-BrokerFailureDiagnostic')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerCatchText,
            [regex]::Escape('-Exception $brokerFailureException')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerCatchText,
            [regex]::Escape('-Stage $brokerFailureStage')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('create_once_publication_disposition')
        )).Count -ne 3 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('schema = "mrie.ir_s1_boundary_tool_failure.v3"')
        )).Count -ne 3 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$createOncePublicationDisposition')
        )).Count -ne 2 -or
        $brokerCatchText.Contains('$scenario -ceq "unexpected_evidence_artifact" -and') -or
        ([regex]::Matches(
            $brokerCatchText,
            [regex]::Escape($catchUnexpectedPrimaryMarker)
        )).Count -ne 1 -or
        ([regex]::Matches($brokerCatchText, 'Write-CreateOnceJson')).Count -ne 1 -or
        $brokerCatchText.Contains('Write-ReplaceJson') -or
        $brokerCatchText.Contains('Write-EvidenceInventory') -or
        $brokerCatchText.Contains('Write-Terminal') -or
        -not $brokerCatchText.Contains(
            'exception_message_scalar_repaired = [bool]$brokerFailureScalarMessage.Repaired'
        ) -or
        -not $brokerCatchText.Contains(
            'exception_message_sha256 = $brokerFailureOriginalMessageSha256'
        ) -or
        -not $brokerCatchText.Contains(
            'schema = "mrie.ir_s1_broker_failure_diagnostic.v2"'
        ) -or
        -not $brokerCatchText.Contains('$physicalInventorySealExists -or') -or
        -not $brokerCatchText.Contains('"INVENTORY_SEALING", "INVENTORY_SEALED", "TERMINAL_WRITING",') -or
        -not $brokerCatchText.Contains('"TERMINAL_WRITTEN", "OUTPUT_WRITTEN"')
    ) {
        throw "IR-S1 broker failure containment, publication, or stderr order is invalid."
    }
    $postSealNoPublicationText = $brokerCatchText.Substring(
        $catchPostSealNoPublicationIndex,
        $catchStderrScenarioIndex - $catchPostSealNoPublicationIndex
    )
    if ($postSealNoPublicationText -match 'Write-[A-Za-z]') {
        throw "IR-S1 broker post-seal failure path can publish new evidence."
    }
    $brokerFailureWriterPrefix = (
        'Write-CreateOnceJson -Path (Join-Path $stateRoot "failure.json") -Value '
    )
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($brokerFailureWriterPrefix)
        )).Count -ne 3 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($brokerFailureWriterPrefix + '([ordered]@{')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($brokerFailureWriterPrefix + '$failure')
        )).Count -ne 1
    ) {
        throw "IR-S1 broker failure writer inventory is not exactly two inline and one generic create-once writer."
    }
    $pendingBatchInitializationText = @'
$script:activeDeadlineTransitionPermit = $null
$script:pendingBatchAdmission = $null
$script:pendingNextCommandBinding = $null
'@
    $perCommandStageResetText = @'
        for ($ordinal = 1; $ordinal -le $commandCount; $ordinal++) {
            $script:brokerStage = "ORCHESTRATE_REHEARSAL"
            $suffix = $ordinal.ToString("0000")
'@
    $childIdentityReplayGuardText = @'
    $childIdentityRejectionMessage = "The retained child process identity is stale, replayed, or substituted."
    $identityWasPreviouslyBound = @(
        $script:boundChildProcessIdentities | Where-Object {
            $_.ProcessId -eq [uint32]$childReady.process_id -and
            $_.ProcessCreationFileTimeUtc -ceq [string]$childReady.process_creation_filetime_utc -and
            $_.ProcessImagePath -ceq [string]$childReady.process_image_path
        }
    ).Count -ne 0
    if ($identityWasPreviouslyBound) {
        throw $childIdentityRejectionMessage
    }
    $childProcessIdentity = [MrieIrS1BrokerJob]::OpenBoundChild($jobHandle, [uint32]$childReady.process_id)
'@
    $childIdentityPostOpenRejectionText = @'
    if (
        $childProcessIdentity.ProcessCreationFileTimeUtc -cne [string]$childReady.process_creation_filetime_utc -or
        $childProcessIdentity.ProcessImagePath -cne [string]$childReady.process_image_path -or
        -not $childProcessIdentity.IsInJob($jobHandle) -or
        [MrieIrS1BrokerJob]::Active($jobHandle) -ne 1
    ) { $childProcessIdentity.Dispose(); throw $childIdentityRejectionMessage }
'@
    $childIdentityReplayCause = (
        'The retained child process identity is stale, replayed, or substituted.'
    )
    if (
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($pendingBatchInitializationText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$script:pendingBatchAdmission = $null')
        )).Count -ne 4 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('$script:brokerStage = "ORCHESTRATE_REHEARSAL"')
        )).Count -ne 2 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($perCommandStageResetText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($childIdentityReplayGuardText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($childIdentityPostOpenRejectionText)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape($childIdentityReplayCause)
        )).Count -ne 1 -or
        ([regex]::Matches(
            $brokerText,
            [regex]::Escape('throw $childIdentityRejectionMessage')
        )).Count -ne 2
    ) {
        throw "IR-S1 Candidate 66 pending-admission, per-command stage, or child-replay guard is not exact."
    }

    $coordinatorMonitorOverrunTerminationText = @'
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
'@
    $coordinatorLongRunningStart = $coordinatorText.IndexOf(
        '            $longRunning = $Scenario -in @('
    )
    $coordinatorLongRunningEnd = if ($coordinatorLongRunningStart -ge 0) {
        $coordinatorText.IndexOf(
            '            $program = if ($Scenario -eq "monitor_overrun")',
            $coordinatorLongRunningStart
        )
    }
    else { -1 }
    $coordinatorLongRunningText = if (
        $coordinatorLongRunningStart -ge 0 -and
        $coordinatorLongRunningEnd -gt $coordinatorLongRunningStart
    ) {
        $coordinatorText.Substring(
            $coordinatorLongRunningStart,
            $coordinatorLongRunningEnd - $coordinatorLongRunningStart
        )
    }
    else { "" }
    $coordinatorExitCodeCaptureIndex = $coordinatorText.IndexOf(
        '$childExitCode = [long]$currentChild.ExitCode()'
    )
    $coordinatorCaptureIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$capturedOutput = $currentChild.ReadCaptured(8192)' `
        -PredecessorIndex $coordinatorExitCodeCaptureIndex
    $coordinatorOverrunPredicateIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$monitorOverrunTerminationObserved = (' `
        -PredecessorIndex $coordinatorCaptureIndex
    $coordinatorOverrunRejectionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'throw "The monitor-overrun child did not preserve its exact termination contract."' `
        -PredecessorIndex $coordinatorOverrunPredicateIndex
    $coordinatorOutputFlagFalseIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$commandOutputPublished = $false' `
        -PredecessorIndex $coordinatorOverrunRejectionIndex
    $coordinatorOutputSuppressionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if (-not $deadlineExpiredAtCompletion -and -not $monitorOverrunTerminationObserved)' `
        -PredecessorIndex $coordinatorOutputFlagFalseIndex
    $coordinatorOutputSampleIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$outputAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()' `
        -PredecessorIndex $coordinatorOutputSuppressionIndex
    $coordinatorOutputAdmissionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if ($outputAdmissionTicks -lt $deadlineTicks)' `
        -PredecessorIndex $coordinatorOutputSampleIndex
    $coordinatorOutputPublicationIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-output-$suffix.json")' `
        -PredecessorIndex $coordinatorOutputAdmissionIndex
    $coordinatorOutputFlagTrueIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$commandOutputPublished = $true' `
        -PredecessorIndex $coordinatorOutputPublicationIndex
    $coordinatorOutputExpiryElseIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'else {' `
        -PredecessorIndex $coordinatorOutputFlagTrueIndex
    $coordinatorOutputExpirySetIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$deadlineExpiredAtCompletion = $true' `
        -PredecessorIndex $coordinatorOutputExpiryElseIndex
    $coordinatorDisposeIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$currentChild.Dispose()' `
        -PredecessorIndex $coordinatorOutputExpirySetIndex
    $coordinatorActiveZeroIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if ([MrieIrS1CoordinatorJob]::Active($jobHandle) -ne 0)' `
        -PredecessorIndex $coordinatorDisposeIndex
    $coordinatorZeroReconciliationIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'throw "The Job Object did not reconcile between commands."' `
        -PredecessorIndex $coordinatorActiveZeroIndex
    $coordinatorDecisionSampleIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$decisionAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()' `
        -PredecessorIndex $coordinatorZeroReconciliationIndex
    $coordinatorDecisionExpiryIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if ($deadlineExpiredAtCompletion -or $decisionAdmissionTicks -ge $deadlineTicks)' `
        -PredecessorIndex $coordinatorDecisionSampleIndex
    $coordinatorOutputPreservationGuardIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if (-not $commandOutputPublished -and -not $monitorOverrunTerminationObserved)' `
        -PredecessorIndex $coordinatorDecisionExpiryIndex
    $coordinatorDecisionSegment = ""
    $coordinatorDecisionBreakIndex = -1
    if (
        $coordinatorDecisionExpiryIndex -ge 0 -and
        $coordinatorOutputPreservationGuardIndex -gt $coordinatorDecisionExpiryIndex
    ) {
        $coordinatorDecisionSegment = $coordinatorText.Substring(
            $coordinatorDecisionExpiryIndex,
            $coordinatorOutputPreservationGuardIndex - $coordinatorDecisionExpiryIndex
        )
        $coordinatorDecisionBreakMatches = [regex]::Matches(
            $coordinatorDecisionSegment,
            '(?m)^\s*break\s*$'
        )
        if ($coordinatorDecisionBreakMatches.Count -eq 1) {
            $coordinatorDecisionBreakIndex = (
                $coordinatorDecisionExpiryIndex + $coordinatorDecisionBreakMatches[0].Index
            )
        }
    }
    $coordinatorOutputPreservationRejectionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'throw "The bounded child output was not preserved before completion handling."' `
        -PredecessorIndex $coordinatorOutputPreservationGuardIndex
    $coordinatorNonzeroRejectionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'throw "The deterministic synthetic child failed."' `
        -PredecessorIndex $coordinatorOutputPreservationRejectionIndex
    $coordinatorOutputRejectionIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'throw "The deterministic synthetic child emitted unexpected output."' `
        -PredecessorIndex $coordinatorNonzeroRejectionIndex
    $coordinatorCompleteSampleIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker '$completeAdmissionTicks = [System.Diagnostics.Stopwatch]::GetTimestamp()' `
        -PredecessorIndex $coordinatorOutputRejectionIndex
    $coordinatorCompleteExpiryIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'if ($completeAdmissionTicks -ge $deadlineTicks)' `
        -PredecessorIndex $coordinatorCompleteSampleIndex
    $coordinatorCompletePublicationIndex = Get-IrS1OrdinalIndexAfter `
        -Text $coordinatorText `
        -Marker 'Write-CreateOnceJson -Path (Join-Path $stateRoot "command-complete-$suffix.json")' `
        -PredecessorIndex $coordinatorCompleteExpiryIndex
    $coordinatorCompletionSegment = ""
    $coordinatorCompleteBreakIndex = -1
    if (
        $coordinatorCompleteExpiryIndex -ge 0 -and
        $coordinatorCompletePublicationIndex -gt $coordinatorCompleteExpiryIndex
    ) {
        $coordinatorCompletionSegment = $coordinatorText.Substring(
            $coordinatorCompleteExpiryIndex,
            $coordinatorCompletePublicationIndex - $coordinatorCompleteExpiryIndex
        )
        $coordinatorCompleteBreakMatches = [regex]::Matches(
            $coordinatorCompletionSegment,
            '(?m)^\s*break\s*$'
        )
        if ($coordinatorCompleteBreakMatches.Count -eq 1) {
            $coordinatorCompleteBreakIndex = (
                $coordinatorCompleteExpiryIndex + $coordinatorCompleteBreakMatches[0].Index
            )
        }
    }
    if (
        $coordinatorLongRunningStart -lt 0 -or
        $coordinatorLongRunningEnd -le $coordinatorLongRunningStart -or
        $coordinatorLongRunningText.Contains('"job_reconciliation_nonconvergence"') -or
        $coordinatorExitCodeCaptureIndex -lt 0 -or
        $coordinatorCaptureIndex -le $coordinatorExitCodeCaptureIndex -or
        $coordinatorOverrunPredicateIndex -le $coordinatorCaptureIndex -or
        $coordinatorOverrunRejectionIndex -le $coordinatorOverrunPredicateIndex -or
        $coordinatorOutputFlagFalseIndex -le $coordinatorOverrunRejectionIndex -or
        $coordinatorOutputSuppressionIndex -le $coordinatorOutputFlagFalseIndex -or
        $coordinatorOutputSampleIndex -le $coordinatorOutputSuppressionIndex -or
        $coordinatorOutputAdmissionIndex -le $coordinatorOutputSampleIndex -or
        $coordinatorOutputPublicationIndex -le $coordinatorOutputAdmissionIndex -or
        $coordinatorOutputFlagTrueIndex -le $coordinatorOutputPublicationIndex -or
        $coordinatorOutputExpiryElseIndex -le $coordinatorOutputFlagTrueIndex -or
        $coordinatorOutputExpirySetIndex -le $coordinatorOutputExpiryElseIndex -or
        $coordinatorDisposeIndex -le $coordinatorOutputExpirySetIndex -or
        $coordinatorActiveZeroIndex -le $coordinatorDisposeIndex -or
        $coordinatorZeroReconciliationIndex -le $coordinatorActiveZeroIndex -or
        $coordinatorDecisionSampleIndex -le $coordinatorZeroReconciliationIndex -or
        $coordinatorDecisionExpiryIndex -le $coordinatorDecisionSampleIndex -or
        $coordinatorDecisionBreakIndex -le $coordinatorDecisionExpiryIndex -or
        $coordinatorOutputPreservationGuardIndex -le $coordinatorDecisionBreakIndex -or
        $coordinatorOutputPreservationRejectionIndex -le $coordinatorOutputPreservationGuardIndex -or
        $coordinatorNonzeroRejectionIndex -le $coordinatorOutputPreservationRejectionIndex -or
        $coordinatorOutputRejectionIndex -le $coordinatorNonzeroRejectionIndex -or
        $coordinatorCompleteSampleIndex -le $coordinatorOutputRejectionIndex -or
        $coordinatorCompleteExpiryIndex -le $coordinatorCompleteSampleIndex -or
        $coordinatorCompleteBreakIndex -le $coordinatorCompleteExpiryIndex -or
        $coordinatorCompletePublicationIndex -le $coordinatorCompleteBreakIndex -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape($coordinatorMonitorOverrunTerminationText)
        )).Count -ne 1 -or
        -not $coordinatorText.Contains(
            'if (-not $longRunning -and $childExitCode -ne 0)'
        ) -or
        -not $coordinatorText.Contains(
            'if (-not $longRunning -or $Scenario -ceq "fast_schedule_capacity_boundary")'
        )
    ) {
        throw "IR-S1 coordinator deadline decisions, rejection, and command completion are misordered."
    }
    $coordinatorOutputAdmissionSegment = $coordinatorText.Substring(
        $coordinatorCaptureIndex,
        $coordinatorDisposeIndex - $coordinatorCaptureIndex
    )
    if (
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$currentChild.ExitCode()')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorText,
            [regex]::Escape('$currentChild.ReadCaptured(8192)')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorOutputAdmissionSegment,
            [regex]::Escape('$commandOutputPublished = $false')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorOutputAdmissionSegment,
            [regex]::Escape('$commandOutputPublished = $true')
        )).Count -ne 1 -or
        ([regex]::Matches(
            $coordinatorOutputAdmissionSegment,
            '(?m)^\s*else \{\r?\n\s+\$deadlineExpiredAtCompletion = \$true\r?\n\s*\}'
        )).Count -ne 1
    ) {
        throw "IR-S1 coordinator output capture or admission state transition is not unique and exact."
    }
    foreach ($requiredCachedCoordinatorOutputText in @(
        '$stdoutBytes = [byte[]]$capturedOutput.Stdout',
        '$stderrBytes = [byte[]]$capturedOutput.Stderr',
        '$stdoutSha256 = Get-Sha256Hex -Bytes $stdoutBytes',
        '$stderrSha256 = Get-Sha256Hex -Bytes $stderrBytes',
        'exit_code = $childExitCode',
        'stderr_byte_count = $stderrBytes.Length',
        'stdout_byte_count = $stdoutBytes.Length',
        'if (-not $longRunning -and $childExitCode -ne 0)',
        '($stdoutBytes.Length -ne 0 -or $stderrBytes.Length -ne 0)'
    )) {
        if (-not $coordinatorText.Contains($requiredCachedCoordinatorOutputText)) {
            throw "IR-S1 coordinator does not use its single cached child result consistently."
        }
    }
    $coordinatorCompletionPath = $coordinatorText.Substring(
        $coordinatorDecisionSampleIndex,
        $coordinatorCompletePublicationIndex - $coordinatorDecisionSampleIndex
    )
    if (
        -not $coordinatorDecisionSegment.Contains('$deadlineExpiredAtCompletion = $true') -or
        ([regex]::Matches($coordinatorDecisionSegment, '(?m)^\s*break\s*$')).Count -ne 1 -or
        ([regex]::Matches($coordinatorDecisionSegment, '(?m)^\s*continue\s*$')).Count -ne 0 -or
        -not $coordinatorCompletionSegment.Contains('$deadlineExpiredAtCompletion = $true') -or
        ([regex]::Matches($coordinatorCompletionSegment, '(?m)^\s*break\s*$')).Count -ne 1 -or
        ([regex]::Matches($coordinatorCompletionSegment, '(?m)^\s*continue\s*$')).Count -ne 0 -or
        $coordinatorCompletionPath.Contains('$decisionAdmissionTicks -lt $deadlineTicks') -or
        $coordinatorCompletionPath.Contains('$completeAdmissionTicks -lt $deadlineTicks') -or
        $coordinatorCompletionPath.Contains(
            '-not $deadlineExpiredAtCompletion -and $childExitCode -ne 0'
        )
    ) {
        throw "IR-S1 coordinator admits a stale or nonbreaking post-reconciliation decision path."
    }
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

function Get-IrS1CanonicalSha256 {
    param([Parameter(Mandatory = $true)][AllowNull()][object]$Value)

    $bytes = ConvertTo-CanonicalBytes -Value $Value
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($algorithm.ComputeHash($bytes))).Replace("-", "")
    }
    finally { $algorithm.Dispose() }
}

function Assert-IrS1CanonicalJsonKnownAnswers {
    $decomposedEAcute = "e" + [char]0x0301
    $precomposedEAcute = [string][char]0x00E9
    $bmpPrivateUse = [string][char]0xE000
    $linearB = [char]::ConvertFromUtf32(0x10000)
    $grinningFace = [char]::ConvertFromUtf32(0x1F600)
    $unicodeVector = [System.Collections.Generic.Dictionary[string, object]]::new(
        [System.StringComparer]::Ordinal
    )
    $unicodeVector["A"] = "ascii"
    $unicodeVector[$decomposedEAcute] = "decomposed"
    $unicodeVector[$precomposedEAcute] = "precomposed"
    $unicodeVector[$bmpPrivateUse] = "bmp-private"
    $unicodeVector[$linearB] = "linear-b"
    $unicodeVector[$grinningFace] = "grin"
    $knownAnswers = @(
        [pscustomobject]@{
            Value = [ordered]@{
                z = 0
                m = @([ordered]@{ b = 2; a = 1 }, "keep", $null, $true, $false, [long]-7)
                a = [ordered]@{ z = 2; a = 1 }
            }
            Length = 71
            Hex = "7B2261223A7B2261223A312C227A223A327D2C226D223A5B7B2261223A312C2262223A327D2C226B656570222C6E756C6C2C747275652C66616C73652C2D375D2C227A223A307D"
            Sha256 = "ACAC0830B9848FEC0803EC6952409BF685EACA1414CBCF7D6E235527AF234AA7"
        },
        [pscustomobject]@{
            Value = $unicodeVector
            Length = 103
            Hex = "7B2241223A226173636969222C2265CC81223A226465636F6D706F736564222C22C3A9223A22707265636F6D706F736564222C22EE8080223A22626D702D70726976617465222C22F0908080223A226C696E6561722D62222C22F09F9880223A226772696E227D"
            Sha256 = "AFC1DA737C115E68849EFAE90E42153522ABB60916A9F4EFFDAB01964FF9B253"
        },
        [pscustomobject]@{
            Value = [ordered]@{
                control = ([string][char]0 + [char]8 + [char]12 + "`n`r`t" + [char]0x1F)
                text = 'quote" slash/ backslash\'
                unicode = ([string][char]0x2028 + [char]0x2029)
            }
            Length = 91
            Hex = "7B22636F6E74726F6C223A225C75303030305C625C665C6E5C725C745C7530303166222C2274657874223A2271756F74655C2220736C6173682F206261636B736C6173685C5C222C22756E69636F6465223A22E280A8E280A9227D"
            Sha256 = "96226E942AB30B789228669400EA4150F988E573C54B323201DAAC172EEB82F5"
        },
        [pscustomobject]@{
            Value = [ordered]@{ max = [long]::MaxValue; min = [long]::MinValue; zero = 0 }
            Length = 63
            Hex = "7B226D6178223A393232333337323033363835343737353830372C226D696E223A2D393232333337323033363835343737353830382C227A65726F223A307D"
            Sha256 = "F0312149245BC3A9766E8FE6E878016C359B5B8EA0BB65CF054F49ED68900F99"
        },
        [pscustomobject]@{
            Value = [object[]]@()
            Length = 2
            Hex = "5B5D"
            Sha256 = "4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945"
        },
        [pscustomobject]@{
            Value = [ordered]@{ empty = [object[]]@() }
            Length = 12
            Hex = "7B22656D707479223A5B5D7D"
            Sha256 = "EDA9ECA4C570ABFBEF83A18BF980B82A2FC695C64FF34854FC129E7B06F128C0"
        }
    )
    foreach ($knownAnswer in $knownAnswers) {
        $bytes = ConvertTo-CanonicalBytes -Value $knownAnswer.Value
        $hex = ([System.BitConverter]::ToString($bytes)).Replace("-", "")
        if (
            $bytes.Length -ne $knownAnswer.Length -or
            $hex -cne $knownAnswer.Hex -or
            (Get-IrS1Sha256 -Bytes $bytes) -cne $knownAnswer.Sha256
        ) { throw "IR-S1 canonical JSON known-answer identity is invalid." }
    }
}

function Get-IrS1Sha256 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)

    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($algorithm.ComputeHash($Bytes))).Replace("-", "")
    }
    finally {
        $algorithm.Dispose()
    }
}

function New-IrS1CanonicalCapacitySentinel {
    param(
        [Parameter(Mandatory = $true)][string]$Schema,
        [Parameter(Mandatory = $true)][int]$TargetBytes
    )

    $empty = ConvertTo-CanonicalBytes -Value ([ordered]@{
        payload_padding = ""
        schema = $Schema
    })
    if ($empty.Length -gt $TargetBytes) {
        throw "IR-S1 security sentinel target is too small."
    }
    $bytes = ConvertTo-CanonicalBytes -Value ([ordered]@{
        payload_padding = ("X" * ($TargetBytes - $empty.Length))
        schema = $Schema
    })
    if ($bytes.Length -ne $TargetBytes) {
        throw "IR-S1 security sentinel does not meet its exact canonical byte bound."
    }
    return $bytes
}

function Get-IrS1ExpectedCapacityContract {
    $frequency = [long][System.Diagnostics.Stopwatch]::Frequency
    $deadlineTicks = [long][System.Math]::Ceiling(
        ([decimal]$frequency * [decimal]10000) / [decimal]1000
    )
    $cadenceTicks = [long][System.Math]::Ceiling(
        ([decimal]$frequency * [decimal]500) / [decimal]1000
    )
    $maxSamples = [long](
        1L + [long][System.Math]::Floor(
            ([decimal]($deadlineTicks - 1L)) / [decimal]$cadenceTicks
        )
    )
    $ordinaryMaxBatchesPerCommand = [long][System.Math]::Ceiling(
        [decimal]$maxSamples / [decimal]20
    )
    $capacityFixtureMaxBatchesPerCommand = [long][System.Math]::Ceiling(
        [decimal]$maxSamples / [decimal]19
    )
    $maxBatchesPerCommand = [long][System.Math]::Max(
        $ordinaryMaxBatchesPerCommand,
        $capacityFixtureMaxBatchesPerCommand
    )
    $sampleSentinel = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_continuous_revalidation_sample.v1" -TargetBytes 1900
    $batchSentinel = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_continuous_revalidation_batch.v2" `
        -TargetBytes (2048 + (20 * $sampleSentinel.Length) + 20)
    $inventorySentinel = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_evidence_inventory.v3" -TargetBytes (1024 + (53 * 640) + 53)
    $timeoutTailSentinel = New-IrS1CanonicalCapacitySentinel `
        -Schema "mrie.ir_s1_command_timeout_observed.v5" `
        -TargetBytes (8192 + (19 * $sampleSentinel.Length) + 19)
    $calculatedInventoryMembers = 49 + (2 * 2)
    $calculatedFinalRecords = $calculatedInventoryMembers + 3
    $calculatedRootEntries = $calculatedFinalRecords + 1 + 2 + 1
    $calculatedEvidenceBytes = ($calculatedInventoryMembers * 65536) + 34997 + (3 * 65536) + 4
    $calculatedBrokerRetainedIdentities = 4 + 22 + $calculatedInventoryMembers + 2
    $calculatedGeneralAggregatePeak = $calculatedBrokerRetainedIdentities + 128 + (2 * 16)
    $calculatedFixtureInventoryMembers = 14 + 16 + 4 + 4
    $calculatedFixtureInventoryBytes = (
        1024 + ($calculatedFixtureInventoryMembers * 640) + $calculatedFixtureInventoryMembers
    )
    $calculatedFixtureFinalRecords = $calculatedFixtureInventoryMembers + 3
    $calculatedFixtureBrokerPeak = 26 + $calculatedFixtureInventoryMembers + 2
    $calculatedFixtureFinalPhaseBytes = (
        (34 * 65536) + (4 * 43018) + $calculatedFixtureInventoryBytes + (2 * 65536)
    )
    $calculatedFixtureAggregatePeak = $calculatedFixtureBrokerPeak + 56 + (2 * 16)
    $maximumStateRoot = Join-Path (
        Join-Path $projectRoot "reports\ir-s1-boundary"
    ) (("r" * 48) + "-" + ("f" * 64))
    $maximumBatchPath = Join-Path $maximumStateRoot "continuous-revalidation-batch-0004.json"
    $maximumMutablePath = Join-Path $maximumStateRoot "mutable-backend-swap\retained-original.json"
    if (
        $deadlineTicks -le 0 -or
        $cadenceTicks -le 0 -or
        $maxSamples -ne 20 -or
        $ordinaryMaxBatchesPerCommand -ne 1 -or
        $capacityFixtureMaxBatchesPerCommand -ne 2 -or
        $maxBatchesPerCommand -ne 2 -or
        (20 * 500) -ne 10000 -or
        (19 + 1) -ne $maxSamples -or
        (2 * 10) -ne $maxSamples -or
        (20L * $cadenceTicks) -lt $deadlineTicks -or
        $sampleSentinel.Length -ne 1900 -or
        $batchSentinel.Length -ne 40068 -or
        $batchSentinel.Length -gt 43018 -or
        $inventorySentinel.Length -ne 34997 -or
        $timeoutTailSentinel.Length -ne 44311 -or
        $timeoutTailSentinel.Length -gt 45065 -or
        $calculatedInventoryMembers -ne 53 -or
        $calculatedFinalRecords -ne 56 -or
        $calculatedRootEntries -ne 60 -or
        $calculatedEvidenceBytes -ne 3705017 -or
        $calculatedBrokerRetainedIdentities -ne 81 -or
        $calculatedGeneralAggregatePeak -ne 241 -or
        $calculatedGeneralAggregatePeak -gt 288 -or
        $calculatedFixtureInventoryMembers -ne 38 -or
        $calculatedFixtureInventoryBytes -ne 25382 -or
        $calculatedFixtureFinalRecords -ne 41 -or
        $calculatedFixtureBrokerPeak -ne 66 -or
        $calculatedFixtureFinalPhaseBytes -ne 2556750 -or
        $calculatedFixtureAggregatePeak -ne 154 -or
        $maximumStateRoot.Length -ne 184 -or
        $maximumBatchPath.Length -ne 224 -or
        $maximumMutablePath.Length -ne 228 -or
        (240 - $maximumMutablePath.Length) -ne 12
    ) {
        throw "IR-S1 security capacity arithmetic is invalid."
    }
    return [ordered]@{
        aggregate_supervisory_handle_cap = 288
        auxiliary_handle_cap_per_process = 16
        cadence_milliseconds = 500
        cadence_ticks = $cadenceTicks.ToString()
        calculated_broker_retained_identity_max = 81
        calculated_evidence_bytes = 3705017
        calculated_max_samples_per_command = [int]$maxSamples
        capacity_fixture_aggregate_handle_peak_with_auxiliary = 154
        capacity_fixture_broker_retained_identity_peak = 66
        capacity_fixture_coordinator_retained_identity_peak = 56
        capacity_fixture_final_json_records = 41
        capacity_fixture_final_phase_byte_bound = 2556750
        capacity_fixture_inventory_members = 38
        capacity_fixture_samples_per_command = 20
        capacity_fixture_total_batches = 4
        capacity_fixture_total_samples = 40
        command_deadline_milliseconds = 10000
        command_deadline_ticks = $deadlineTicks.ToString()
        fixed_preinventory_records = 49
        hard_evidence_byte_ceiling = 8388608
        hard_path_characters = 240
        hard_root_entry_cap = 60
        half_open_cadence_formula = "1+floor((D-1)/C)"
        inventory_fixed_bytes = 1024
        inventory_item_max_bytes = 640
        inventory_max_bytes = 34997
        maximum_batches_per_command = 2
        maximum_batches_total = 4
        maximum_commands = 2
        maximum_derived_path_characters = 228
        maximum_final_json_records = 56
        maximum_inventory_members = 53
        maximum_samples_per_batch = 20
        maximum_samples_per_command = 20
        maximum_samples_total = 40
        maximum_state_root_characters = 184
        monotonic_frequency = $frequency.ToString()
        publication_stages = @(
            "PRE_INVENTORY",
            "INVENTORY_SEALING",
            "INVENTORY_SEALED",
            "TERMINAL_WRITING",
            "TERMINAL_WRITTEN",
            "OUTPUT_WRITTEN"
        )
        record_max_bytes = 65536
        retained_identity_cap_per_process = 128
        sample_max_bytes = 1900
        sample_batch_fixed_bytes = 2048
        sample_batch_max_bytes = 43018
        schema = "mrie.ir_s1_capacity_contract.v3"
        timeout_record_max_bytes = 8192
        timeout_tail_max_bytes = 45065
    }
}

function Assert-IrS1ExactProperties {
    param(
        [Parameter(Mandatory = $true)][object]$Value,
        [Parameter(Mandatory = $true)][string[]]$Expected,
        [Parameter(Mandatory = $true)][string]$Label
    )

    if ($null -eq $Value) {
        throw "IR-S1 $Label is absent."
    }
    $actual = @($Value.PSObject.Properties.Name | Sort-Object)
    $wanted = @($Expected | Sort-Object)
    if ($null -ne (Compare-Object -ReferenceObject $wanted -DifferenceObject $actual)) {
        throw "IR-S1 $Label has an invalid exact field set."
    }
}

function Assert-IrS1AuthorizationBinding {
    param(
        [Parameter(Mandatory = $true)][object]$Record,
        [Parameter(Mandatory = $true)][string]$AuthorizationId,
        [Parameter(Mandatory = $true)][string]$AuthorizationEnvelopeSha256,
        [Parameter(Mandatory = $true)][string]$AuthorizationPayloadSha256
    )

    if (
        $Record.authorization_id -cne $AuthorizationId -or
        $Record.authorization_envelope_sha256 -cne $AuthorizationEnvelopeSha256 -or
        $Record.authorization_payload_sha256 -cne $AuthorizationPayloadSha256
    ) {
        throw "IR-S1 evidence is not bound to the exact authorization envelope and payload."
    }
}

function Assert-IrS1BrokerFailureDiagnostic {
    param(
        [Parameter(Mandatory = $true)][object]$Diagnostic,
        [Parameter(Mandatory = $true)][string]$StateDirectory
    )

    Assert-IrS1ExactProperties -Value $Diagnostic -Expected @(
        "exception_hresult",
        "exception_message_prefix",
        "exception_message_scalar_repaired",
        "exception_message_sha256",
        "exception_message_truncated",
        "exception_type",
        "schema",
        "stage"
    ) -Label "broker failure diagnostic"
    $allowedStages = @(
        "VALIDATE_AUTHORIZATION_RECORD",
        "VALIDATE_GOVERNING_IDENTITY_RECORD",
        "ORCHESTRATE_REHEARSAL",
        "CONTINUOUS_CHILD_MONITORING",
        "COMMAND_COMPLETION_HANDOFF",
        "TERMINATE_AND_CLEANUP",
        "PUBLISH_INVENTORY",
        "PUBLISH_TERMINAL"
    )
    $messagePrefix = $Diagnostic.exception_message_prefix
    if (
        $Diagnostic.schema -cne "mrie.ir_s1_broker_failure_diagnostic.v2" -or
        $Diagnostic.stage -isnot [string] -or
        $Diagnostic.stage -cnotin $allowedStages -or
        (
            $Diagnostic.exception_hresult -isnot [int] -and
            $Diagnostic.exception_hresult -isnot [long]
        ) -or
        [long]$Diagnostic.exception_hresult -lt [int]::MinValue -or
        [long]$Diagnostic.exception_hresult -gt [int]::MaxValue -or
        $Diagnostic.exception_type -isnot [string] -or
        $Diagnostic.exception_type.Length -lt 1 -or
        $Diagnostic.exception_type.Length -gt 256 -or
        $Diagnostic.exception_type -cnotmatch '\A[A-Za-z_][A-Za-z0-9_.+`]*\z' -or
        $messagePrefix -isnot [string] -or
        $messagePrefix.Length -lt 1 -or
        $messagePrefix.Length -gt 1024 -or
        $messagePrefix -cmatch '[\p{Cc}]' -or
        $messagePrefix.IndexOf($projectRoot, [System.StringComparison]::Ordinal) -ge 0 -or
        $messagePrefix.IndexOf($StateDirectory, [System.StringComparison]::Ordinal) -ge 0 -or
        $Diagnostic.exception_message_scalar_repaired -isnot [bool] -or
        $Diagnostic.exception_message_sha256 -isnot [string] -or
        $Diagnostic.exception_message_sha256 -cnotmatch '\A[0-9A-F]{64}\z' -or
        $Diagnostic.exception_message_truncated -isnot [bool]
    ) {
        throw "IR-S1 broker failure diagnostic violates its exact typed and redacted contract."
    }
    for ($prefixIndex = 0; $prefixIndex -lt $messagePrefix.Length; $prefixIndex++) {
        if ([char]::IsHighSurrogate($messagePrefix[$prefixIndex])) {
            if (
                $prefixIndex + 1 -ge $messagePrefix.Length -or
                -not [char]::IsLowSurrogate($messagePrefix[$prefixIndex + 1])
            ) {
                throw "IR-S1 broker failure diagnostic prefix contains an isolated surrogate."
            }
            $prefixIndex++
        }
        elseif ([char]::IsLowSurrogate($messagePrefix[$prefixIndex])) {
            throw "IR-S1 broker failure diagnostic prefix contains an isolated surrogate."
        }
    }
    $diagnosticBytes = ConvertTo-CanonicalBytes -Value $Diagnostic
    if (
        $diagnosticBytes.Length -gt 4095 -or
        ($diagnosticBytes.Length + 1) -gt 4096
    ) {
        throw "IR-S1 broker failure diagnostic exceeds its canonical LF-framed byte bound."
    }
}

function Assert-IrS1JobReconciliationReceipt {
    param(
        [Parameter(Mandatory = $true)][object]$Receipt,
        [Parameter(Mandatory = $true)][string]$Purpose,
        [Parameter(Mandatory = $true)][int]$ExitCode,
        [Parameter(Mandatory = $true)][bool]$FirstObservationFailed
    )

    Assert-IrS1ExactProperties -Value $Receipt -Expected @(
        "active_processes_final", "bound_milliseconds", "completed_monotonic_ticks",
        "elapsed_ticks", "exit_code", "first_posttermination_observation_active_processes",
        "first_posttermination_observation_failure_code", "first_posttermination_observation_outcome",
        "first_posttermination_observation_sequence", "monotonic_frequency",
        "observation_attempt_count", "observation_failure_count", "observation_sequence_final",
        "purpose", "schema", "started_monotonic_ticks", "termination_sequence",
        "zero_active_processes_observation_sequence"
    ) -Label "job reconciliation receipt"
    $receiptFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
        $Receipt.PSObject.Properties.Name | Sort-Object
    )
    if (
        (Get-IrS1Sha256 -Bytes $receiptFieldRegistryBytes) -cne
            "7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498"
    ) { throw "IR-S1 job reconciliation field registry identity is invalid." }
    $frequency = [long]$Receipt.monotonic_frequency
    $started = [long]$Receipt.started_monotonic_ticks
    $completed = [long]$Receipt.completed_monotonic_ticks
    $elapsed = [long]$Receipt.elapsed_ticks
    $boundTicks = [long][System.Math]::Ceiling(
        ([decimal]$frequency * [decimal]5000) / [decimal]1000
    )
    if (
        $Receipt.schema -cne "mrie.ir_s1_job_reconciliation_receipt.v1" -or
        $Receipt.purpose -cne $Purpose -or
        $Receipt.active_processes_final -ne 0 -or
        $Receipt.bound_milliseconds -ne 5000 -or
        $Receipt.exit_code -ne $ExitCode -or
        $Receipt.termination_sequence -ne 1 -or
        $Receipt.first_posttermination_observation_sequence -ne 2 -or
        $Receipt.observation_attempt_count -lt 1 -or
        $Receipt.observation_sequence_final -ne (1 + $Receipt.observation_attempt_count) -or
        $Receipt.zero_active_processes_observation_sequence -ne $Receipt.observation_sequence_final -or
        $Receipt.observation_failure_count -ge $Receipt.observation_attempt_count -or
        $frequency -le 0 -or
        $started -le 0 -or
        $completed -lt $started -or
        $elapsed -ne ($completed - $started) -or
        $elapsed -ge $boundTicks -or
        (
            $FirstObservationFailed -and
            (
                $null -ne $Receipt.first_posttermination_observation_active_processes -or
                $Receipt.first_posttermination_observation_failure_code -cne "ACTIVE_QUERY_FAILED" -or
                $Receipt.first_posttermination_observation_outcome -cne "FAILED" -or
                $Receipt.observation_failure_count -ne 1 -or
                $Receipt.observation_sequence_final -lt 3
            )
        ) -or
        (
            -not $FirstObservationFailed -and
            (
                $Receipt.first_posttermination_observation_active_processes -isnot [int] -or
                $Receipt.first_posttermination_observation_active_processes -lt 0 -or
                $Receipt.first_posttermination_observation_failure_code -cne "NONE" -or
                $Receipt.first_posttermination_observation_outcome -cne "OBSERVED" -or
                $Receipt.observation_failure_count -ne 0
            )
        )
    ) { throw "IR-S1 job reconciliation receipt is invalid." }
}

function Assert-IrS1TimeoutPropagation {
    param(
        [Parameter(Mandatory = $true)][object]$Record,
        [Parameter(Mandatory = $true)][bool]$IsTimeoutScenario,
        [AllowNull()][object]$TimeoutRecord,
        [Parameter(Mandatory = $true)][string]$TimeoutSha256
    )

    if (
        $Record.timeout_post_deadline_sample_admitted -ne $false -or
        $Record.timeout_post_deadline_terminal_outcome_admitted -ne $false
    ) {
        throw "IR-S1 timeout propagation admits a post-deadline outcome."
    }
    if ($IsTimeoutScenario) {
        if (
            $null -eq $TimeoutRecord -or
            $Record.timeout_deadline_monotonic_ticks -cne
                [string]$TimeoutRecord.deadline_monotonic_ticks -or
            $Record.timeout_evidence_sha256 -cne $TimeoutSha256 -or
            $Record.timeout_last_admitted_cadence_sequence -ne
                $TimeoutRecord.last_admitted_cadence_sequence -or
            $Record.timeout_observed_monotonic_ticks -cne
                [string]$TimeoutRecord.observed_monotonic_ticks -or
            $Record.timeout_reason -cne "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED" -or
            $Record.timeout_scheduled_monotonic_ticks -cne
                [string]$TimeoutRecord.scheduled_monotonic_ticks
        ) {
            throw "IR-S1 timeout evidence was not propagated exactly."
        }
    }
    elseif (
        $Record.timeout_deadline_monotonic_ticks -cne "NONE" -or
        $Record.timeout_evidence_sha256 -cne "NONE" -or
        $Record.timeout_last_admitted_cadence_sequence -ne 0 -or
        $Record.timeout_observed_monotonic_ticks -cne "NONE" -or
        $Record.timeout_reason -cne "NONE" -or
        $Record.timeout_scheduled_monotonic_ticks -cne "NONE"
    ) {
        throw "IR-S1 non-timeout evidence contains a timeout propagation claim."
    }
}

function Assert-IrS1GuardedBoundaryEntry {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path,

        [Parameter(Mandatory = $true)][bool]$Directory
    )

    $fullPath = [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    if (
        -not $GuardedBoundaryEntries.ContainsKey($fullPath) -or
        [bool]$GuardedBoundaryEntries[$fullPath] -ne $Directory
    ) {
        throw "IR-S1 boundary entry is absent from the retained pre-read inventory."
    }
    $attributes = [System.IO.File]::GetAttributes($fullPath)
    $actualDirectory = (
        ($attributes -band [System.IO.FileAttributes]::Directory) -ne 0
    )
    if (
        ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $actualDirectory -ne $Directory
    ) {
        throw "IR-S1 guarded boundary entry changed type or became a reparse point."
    }
}

function Test-IrS1GuardedBoundaryFilePresent {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path
    )

    $fullPath = [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    if (
        -not $GuardedBoundaryEntries.ContainsKey($fullPath) -or
        [bool]$GuardedBoundaryEntries[$fullPath]
    ) {
        return $false
    }
    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $fullPath `
        -Directory $false
    return $true
}

function Read-IrS1GuardedBoundaryText {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path
    )

    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
}

function Read-IrS1GuardedBoundaryBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path
    )

    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return ,([System.IO.File]::ReadAllBytes($Path))
}

function Get-IrS1GuardedBoundaryFileSha256 {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path
    )

    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToUpperInvariant()
}

function Get-IrS1GuardedBoundaryFileLength {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$Path
    )

    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $Path `
        -Directory $false
    return ([System.IO.FileInfo]$Path).Length
}

function Get-IrS1GuardedBoundaryFilePaths {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$DirectoryPath,

        [string]$SearchPattern = "*"
    )

    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $DirectoryPath `
        -Directory $true
    $fullDirectoryPath = [System.IO.Path]::GetFullPath($DirectoryPath).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $wildcard = [System.Management.Automation.WildcardPattern]::new(
        $SearchPattern,
        [System.Management.Automation.WildcardOptions]::IgnoreCase
    )
    $paths = [System.Collections.Generic.List[string]]::new()
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        if (
            [bool]$entry.Value -or
            -not [string]::Equals(
                [System.IO.Path]::GetDirectoryName([string]$entry.Key),
                $fullDirectoryPath,
                [System.StringComparison]::OrdinalIgnoreCase
            ) -or
            -not $wildcard.IsMatch([System.IO.Path]::GetFileName([string]$entry.Key))
        ) {
            continue
        }
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path ([string]$entry.Key) `
            -Directory $false
        [void]$paths.Add([string]$entry.Key)
    }
    $orderedPaths = [string[]]$paths.ToArray()
    [System.Array]::Sort($orderedPaths, [System.StringComparer]::Ordinal)
    return $orderedPaths
}

function Assert-IrS1GuardedBoundaryTreeSnapshot {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$RootPath
    )

    $fullRootPath = [System.IO.Path]::GetFullPath($RootPath).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $fullRootPath `
        -Directory $true
    $rootPrefix = $fullRootPath + [System.IO.Path]::DirectorySeparatorChar
    $expectedEntries = [System.Collections.Generic.List[string]]::new()
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        $entryPath = [string]$entry.Key
        if (-not $entryPath.StartsWith(
            $rootPrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            continue
        }
        $entryKind = if ([bool]$entry.Value) { "D" } else { "F" }
        [void]$expectedEntries.Add($entryKind + "`0" + $entryPath)
    }

    $discoveredEntries = [System.Collections.Generic.List[string]]::new()
    $discoveredPaths = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )
    $pendingDirectories = [System.Collections.Generic.Stack[string]]::new()
    $pendingDirectories.Push($fullRootPath)
    while ($pendingDirectories.Count -ne 0) {
        $currentDirectoryPath = $pendingDirectories.Pop()
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $currentDirectoryPath `
            -Directory $true
        $currentEntryPaths = [string[]]@(
            [System.IO.Directory]::EnumerateFileSystemEntries($currentDirectoryPath)
        )
        foreach ($currentEntryPath in $currentEntryPaths) {
            $fullEntryPath = [System.IO.Path]::GetFullPath($currentEntryPath).TrimEnd(
                [System.IO.Path]::DirectorySeparatorChar
            )
            if (
                -not $GuardedBoundaryEntries.ContainsKey($fullEntryPath) -or
                -not $discoveredPaths.Add($fullEntryPath)
            ) {
                throw "IR-S1 boundary tree differs from the retained pre-read inventory."
            }
            $entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]
            Assert-IrS1GuardedBoundaryEntry `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $fullEntryPath `
                -Directory $entryIsDirectory
            $entryKind = if ($entryIsDirectory) { "D" } else { "F" }
            [void]$discoveredEntries.Add($entryKind + "`0" + $fullEntryPath)
            if ($entryIsDirectory) {
                $pendingDirectories.Push($fullEntryPath)
            }
        }
    }

    $orderedExpectedEntries = [string[]]$expectedEntries.ToArray()
    $orderedDiscoveredEntries = [string[]]$discoveredEntries.ToArray()
    [System.Array]::Sort(
        $orderedExpectedEntries,
        [System.StringComparer]::OrdinalIgnoreCase
    )
    [System.Array]::Sort(
        $orderedDiscoveredEntries,
        [System.StringComparer]::OrdinalIgnoreCase
    )
    if ($orderedExpectedEntries.Count -ne $orderedDiscoveredEntries.Count) {
        throw "IR-S1 boundary tree differs from the retained pre-read inventory."
    }
    for ($index = 0; $index -lt $orderedExpectedEntries.Count; $index++) {
        if (-not [string]::Equals(
            $orderedExpectedEntries[$index],
            $orderedDiscoveredEntries[$index],
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            throw "IR-S1 boundary tree differs from the retained pre-read inventory."
        }
    }
}

function Assert-IrS1GuardedBoundaryStateSnapshot {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries,

        [Parameter(Mandatory = $true)][string]$DirectoryPath,

        [Parameter(Mandatory = $true)][string[]]$ExpectedFilePaths
    )

    Assert-IrS1GuardedBoundaryTreeSnapshot `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -RootPath $DirectoryPath
    $fullDirectoryPath = [System.IO.Path]::GetFullPath($DirectoryPath).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $currentFilePaths = [System.Collections.Generic.List[string]]::new()
    $currentDirectoryCount = 0
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        if (-not [string]::Equals(
            [System.IO.Path]::GetDirectoryName([string]$entry.Key),
            $fullDirectoryPath,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            continue
        }
        if ([bool]$entry.Value) {
            $currentDirectoryCount += 1
        }
        else {
            [void]$currentFilePaths.Add([string]$entry.Key)
        }
    }
    if ($currentDirectoryCount -ne 0) {
        throw "IR-S1 state retains an unexpected disposable directory."
    }
    $orderedExpectedFilePaths = [string[]]@($ExpectedFilePaths)
    $orderedCurrentFilePaths = [string[]]$currentFilePaths.ToArray()
    [System.Array]::Sort(
        $orderedCurrentFilePaths,
        [System.StringComparer]::OrdinalIgnoreCase
    )
    [System.Array]::Sort(
        $orderedExpectedFilePaths,
        [System.StringComparer]::OrdinalIgnoreCase
    )
    if ($orderedCurrentFilePaths.Count -ne $orderedExpectedFilePaths.Count) {
        throw "IR-S1 state file inventory changed after retained pre-read capture."
    }
    for ($index = 0; $index -lt $orderedCurrentFilePaths.Count; $index++) {
        if (-not [string]::Equals(
            $orderedCurrentFilePaths[$index],
            $orderedExpectedFilePaths[$index],
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            throw "IR-S1 state file inventory changed after retained pre-read capture."
        }
    }
}

function Get-IrS1PreservedFailureStates {
    param(
        [Parameter(Mandatory = $true)][string]$BoundaryBase,
        [Parameter(Mandatory = $true)][string[]]$StateDirectories,
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries
    )

    $legacyExpectedFileNames = [string[]]@(
        "process-temp-cleanup.json",
        "record-contracts.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "terminal-slot-claim.json"
    )
    $candidate43CommonFileNames = [string[]]@(
        "authorization.json",
        "candidate-identities.json",
        "process-temp-cleanup.json",
        "record-contracts.json",
        "request.json",
        "state-root-reservation.json",
        "stop-request.json",
        "stop-slot-claim.json",
        "synthetic-cleanup.json",
        "terminal-slot-claim.json"
    )
    $candidate43StaleFileNames = [string[]]@(
        $candidate43CommonFileNames + "unexpected-state.json"
    )
    $candidate49FailureStateName =
        "ir-s1-test-mutable-backend-replacement-000000000-" +
        "64cd15dbcc88bc323f8ed56a7bad39ea913ced551193250bafa1828e46ceeb00"
    $candidate53ParentDeathBeforeBarrierStateName =
        "ir-s1-test-parent-death-before-barrier-" +
        "021dac176ddf11c511b95cd884142d3feedf956d6c2dc5831be432f1edfc3487"
    $candidate53CurrentPhaseSha256 =
        "1E27D5B27E4843DA3F070AD759A1782CCA543FB6B1B232C14914BF78B7C09D7C"
    $candidate55CurrentPhaseSha256 =
        "B79FBE3AFC29B9C3D544488EB3325D5DBDA84E181D8E22A79C0F7C9F150EE6C5"
    $candidate56CurrentPhaseSha256 =
        "D55521FB2D71D43B206A5487FB1982BD65169713E555FE0F2F98ABE6237C3A36"
    $candidate57CurrentPhaseSha256 =
        "095ED42956F8573223DD53614E99056C7F4FC3B409F35D5312E0820CFC4C96A2"
    $candidate59CurrentPhaseSha256 =
        "E1ACC4D0F06AB5B37FADFF9719A096B1BE381B632D83FB1CE14ACA6205AE321F"
    $candidate60CurrentPhaseSha256 =
        "6EF4B26F8F984BD1D9C9917CB81EFB1AA3FDA0B9758F247D405FA3DC18CE7AC6"
    $candidate62CurrentPhaseSha256 =
        "F0907982CC7B70B0769E1059D100D460DB4CA516DC78DA00C9F39C5319501FBA"
    $candidate64CurrentPhaseSha256 =
        "133300A3338CA6CB9BF35E81331679DFE7813F0AF975B743E97C7BC62ECDBEC2"
    $candidate65CurrentPhaseSha256 =
        "67496EB68F5A3738FBC34333A515BED28B91519CA7D756A34BF4EFA17BA72B5A"
    $candidate66CurrentPhaseSha256 =
        "F18BEBEC57F8700AE80BEBB63138F2C1C6BA32E30F2FFEB90CD89EF2B8FBAE87"
    $candidate67CurrentPhaseSha256 =
        "89CDC932E146CCEF236C2554D33B220998942FF8DDDF925D5B29A5CF70C35402"
    $candidate68CurrentPhaseSha256 =
        "9C20062FF23E14AA1EAE43603D5C5682A6E8A17E8DEDA717D4CA4257CBCDADAA"
    $candidate69CurrentPhaseSha256 =
        "B948755B39A4CAD986D9A02D740D9905B00FDE10888E12D4C4CBD5A0652FA52B"
    $candidate70CurrentPhaseSha256 =
        "B2EC90435E666D60670C09A50081155CAF91F3F6AA1B0C6EE613CD1ADCCCF850"
    $candidate74CurrentPhaseSha256 =
        "CCDA085F08C4E1485BDE9417D6CE6CEE9A3A2BFA5A61FBA935761DBD1FFDB5F7"
    $candidate76CurrentPhaseSha256 =
        "76D9C6174B0C4D1273185E2060BFD0B08803E32CE893422AE7F7F7A0B0BD9DA0"
    $aggregateContracts = @(
        [pscustomobject]@{
            Candidate = 33
            FileCount = 294
            ManifestBytes = 64877
            ManifestSha256 = "767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77"
            RootCount = 49
            Schema = "mrie.ir_s1_stop_request.v1"
            TotalEvidenceBytes = 596618
        },
        [pscustomobject]@{
            Candidate = 34
            FileCount = 294
            ManifestBytes = 64877
            ManifestSha256 = "D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8"
            RootCount = 49
            Schema = "mrie.ir_s1_stop_request.v2"
            TotalEvidenceBytes = 622248
        },
        [pscustomobject]@{
            Candidate = 43
            FileCount = 491
            ManifestBytes = 107813
            ManifestSha256 = "0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA"
            RootCount = 49
            Schema = "mrie.ir_s1_stop_request.v2"
            TotalEvidenceBytes = 1640880
        },
        [pscustomobject]@{
            Candidate = 49
            FileCount = 10
            ManifestBytes = 2357
            ManifestSha256 = "D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0"
            RootCount = 1
            Schema = "mrie.ir_s1_stop_request.v2"
            TotalEvidenceBytes = 33608
        },
        [pscustomobject]@{
            Candidate = 53
            FileCount = 585
            ManifestBytes = 127850
            ManifestSha256 = "66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB"
            RootCount = 49
            Schema = "mrie.ir_s1_stop_request.v2"
            TotalEvidenceBytes = 1675458
        },
        [pscustomobject]@{
            Candidate = 55
            FileCount = 727
            ManifestBytes = 159457
            ManifestSha256 = "63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736"
            RootCount = 49
            Schema = "mrie.ir_s1_candidate_55_failed_attempt.v1"
            TotalEvidenceBytes = 2686709
        },
        [pscustomobject]@{
            Candidate = 56
            FileCount = 909
            ManifestBytes = 200080
            ManifestSha256 = "7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F"
            RootCount = 49
            Schema = "mrie.ir_s1_candidate_56_failed_attempt.v1"
            TotalEvidenceBytes = 3528563
        },
        [pscustomobject]@{
            Candidate = 57
            FileCount = 1165
            ManifestBytes = 257582
            ManifestSha256 = "D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312"
            RootCount = 49
            Schema = "mrie.ir_s1_candidate_57_failed_attempt.v1"
            TotalEvidenceBytes = 4200161
        },
        [pscustomobject]@{
            Candidate = 59
            FileCount = 1185
            ManifestBytes = 262030
            ManifestSha256 = "6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D"
            RootCount = 49
            Schema = "mrie.ir_s1_candidate_59_failed_attempt.v1"
            TotalEvidenceBytes = 4242876
        },
        [pscustomobject]@{
            Candidate = 60
            FileCount = 1233
            ManifestBytes = 273022
            ManifestSha256 = "21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D"
            RootCount = 49
            Schema = "mrie.ir_s1_candidate_60_failed_attempt.v1"
            TotalEvidenceBytes = 4436611
        },
        [pscustomobject]@{
            Candidate = 62
            FileCount = 1318
            ManifestBytes = 293138
            ManifestSha256 = "1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_62_failed_attempt.v1"
            TotalEvidenceBytes = 5353375
        },
        [pscustomobject]@{
            Candidate = 64
            FileCount = 1284
            ManifestBytes = 284549
            ManifestSha256 = "F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_64_failed_attempt.v1"
            TotalEvidenceBytes = 4680274
        },
        [pscustomobject]@{
            Candidate = 65
            FileCount = 1345
            ManifestBytes = 297613
            ManifestSha256 = "CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_65_failed_attempt.v1"
            TotalEvidenceBytes = 4826860
        },
        [pscustomobject]@{
            Candidate = 66
            FileCount = 1358
            ManifestBytes = 300643
            ManifestSha256 = "5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_66_failed_attempt.v1"
            TotalEvidenceBytes = 4885180
        },
        [pscustomobject]@{
            Candidate = 67
            FileCount = 1361
            ManifestBytes = 301341
            ManifestSha256 = "6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_67_failed_attempt.v1"
            TotalEvidenceBytes = 4909771
        },
        [pscustomobject]@{
            Candidate = 68
            FileCount = 1360
            ManifestBytes = 301105
            ManifestSha256 = "71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_68_failed_attempt.v1"
            TotalEvidenceBytes = 4908070
        },
        [pscustomobject]@{
            Candidate = 69
            FileCount = 1361
            ManifestBytes = 301341
            ManifestSha256 = "F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_69_failed_attempt.v1"
            TotalEvidenceBytes = 4909751
        },
        [pscustomobject]@{
            Candidate = 70
            FileCount = 1361
            ManifestBytes = 301341
            ManifestSha256 = "B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_70_failed_attempt.v1"
            TotalEvidenceBytes = 4909780
        },
        [pscustomobject]@{
            Candidate = 74
            FileCount = 1361
            ManifestBytes = 301341
            ManifestSha256 = "8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_74_failed_attempt.v1"
            TotalEvidenceBytes = 4908608
        },
        [pscustomobject]@{
            Candidate = 76
            FileCount = 1361
            ManifestBytes = 301341
            ManifestSha256 = "6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B"
            RootCount = 48
            Schema = "mrie.ir_s1_candidate_76_failed_attempt.v1"
            TotalEvidenceBytes = 4909897
        }
    )
    if (
        @($aggregateContracts).Count -ne 20 -or
        [long](($aggregateContracts | Measure-Object RootCount -Sum).Sum) -ne 922 -or
        [long](($aggregateContracts | Measure-Object FileCount -Sum).Sum) -ne 20363 -or
        [long](($aggregateContracts | Measure-Object TotalEvidenceBytes -Sum).Sum) -ne 72865298
    ) {
        throw "The combined preserved IR-S1 evidence aggregate contract is invalid."
    }
    $preservedStateNamesBySchema = @{}
    foreach ($aggregateContract in @(
        $aggregateContracts | Where-Object { $_.Candidate -notin @(43, 49, 53, 55, 56, 57, 59, 60, 62, 64, 65, 66, 67, 68, 69, 70, 74, 76) }
    )) {
        $preservedStateNamesBySchema.Add(
            [string]$aggregateContract.Schema,
            [System.Collections.Generic.List[string]]::new()
        )
    }
    $candidate43StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate49StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate53StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate55StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate56StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate57StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate59StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate60StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate62StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate64StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate65StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate66StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate67StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate68StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate69StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate70StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate74StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate76StateNames = [System.Collections.Generic.List[string]]::new()
    $candidate43CommonRootCount = 0
    $candidate43StaleRootCount = 0
    $candidate55FailureRootCount = 0
    $candidate55TerminalRootCount = 0
    $candidate56FailureRootCount = 0
    $candidate56TerminalRootCount = 0
    $candidate57FailureRootCount = 0
    $candidate57TerminalRootCount = 0
    $candidate59FailureRootCount = 0
    $candidate59TerminalRootCount = 0
    $candidate60FailureRootCount = 0
    $candidate60TerminalRootCount = 0
    $candidate60IncompleteRootCount = 0
    $candidate62FailureRootCount = 0
    $candidate62TerminalRootCount = 0
    $candidate62TerminalOutputPresentRootCount = 0
    $candidate62TerminalOutputAbsentRootCount = 0
    $candidate62ExpectedContainmentRootCount = 0
    $candidate64FailureRootCount = 0
    $candidate64TerminalRootCount = 0
    $candidate64TerminalOutputPresentRootCount = 0
    $candidate64TerminalOutputAbsentRootCount = 0
    $candidate64ExpectedContainmentRootCount = 0
    $candidate65FailureRootCount = 0
    $candidate65TerminalRootCount = 0
    $candidate65TerminalOutputPresentRootCount = 0
    $candidate65TerminalOutputAbsentRootCount = 0
    $candidate65ExpectedContainmentRootCount = 0
    $candidate66FailureRootCount = 0
    $candidate66TerminalRootCount = 0
    $candidate66TerminalOutputPresentRootCount = 0
    $candidate66TerminalOutputAbsentRootCount = 0
    $candidate66ExpectedContainmentRootCount = 0
    $candidate67FailureRootCount = 0
    $candidate67TerminalRootCount = 0
    $candidate67TerminalOutputPresentRootCount = 0
    $candidate67TerminalOutputAbsentRootCount = 0
    $candidate67ExpectedContainmentRootCount = 0
    $candidate68FailureRootCount = 0
    $candidate68TerminalRootCount = 0
    $candidate68TerminalOutputPresentRootCount = 0
    $candidate68TerminalOutputAbsentRootCount = 0
    $candidate68ExpectedContainmentRootCount = 0
    $candidate69FailureRootCount = 0
    $candidate69TerminalRootCount = 0
    $candidate69TerminalOutputPresentRootCount = 0
    $candidate69TerminalOutputAbsentRootCount = 0
    $candidate69ExpectedContainmentRootCount = 0
    $candidate70FailureRootCount = 0
    $candidate70TerminalRootCount = 0
    $candidate70TerminalOutputPresentRootCount = 0
    $candidate70TerminalOutputAbsentRootCount = 0
    $candidate70ExpectedContainmentRootCount = 0
    $candidate74FailureRootCount = 0
    $candidate74TerminalRootCount = 0
    $candidate74TerminalOutputPresentRootCount = 0
    $candidate74TerminalOutputAbsentRootCount = 0
    $candidate74ExpectedContainmentRootCount = 0
    $candidate76FailureRootCount = 0
    $candidate76TerminalRootCount = 0
    $candidate76TerminalOutputPresentRootCount = 0
    $candidate76TerminalOutputAbsentRootCount = 0
    $candidate76ExpectedContainmentRootCount = 0
    $candidate60IncompleteStateNames = [string[]]@(
        "ir-s1-test-fast-schedule-capacity-boundary-028795abeb64da5cce64e7aa5ef2edc0d0eb1b4642fd8a0b256e8d5aa358514e",
        "ir-s1-test-job-reconciliation-nonconvergence-1306382b059d59f15c82b70972bed0eaea6d155fb81c04685c394c266032bbf0"
    )
    $candidate60ExpectedTerminals = [ordered]@{
        "ir-s1-test-command-timeout-b3dd02874c127dc56a25abe5c7c0b800c32c34e2aa1f676af13354032fc64e85" =
            [pscustomobject]@{ Scenario = "command_timeout"; TerminalReason = "COMMAND_TIMEOUT_CONTAINED" }
        "ir-s1-test-filter-drift-71e34bf15941540708f863f00959c7a2735f3cab3d07069e2c4f4663f7832244" =
            [pscustomobject]@{ Scenario = "filter_drift"; TerminalReason = "FILTER_DRIFT_CONTAINED" }
        "ir-s1-test-final-boundary-expiry-a3d3a0858cd3d3baf80929b73bb9c6bed4b5baf4b30f939c403d10344f7e9ce3" =
            [pscustomobject]@{ Scenario = "final_boundary_expiry"; TerminalReason = "FINAL_BOUNDARY_EXPIRY_REJECTED" }
        "ir-s1-test-fingerprint-mismatch-37fe315ec3b65aa506c6354962212d22af18bcf2106c1c4aeebb0df0aed23a1f" =
            [pscustomobject]@{ Scenario = "fingerprint_mismatch"; TerminalReason = "FINGERPRINT_MISMATCH_REJECTED" }
        "ir-s1-test-mutate-then-throw-4b6d802e5fc0e64dd633eae1edf3f24a3854ac4b160ef0660a3700df3f1609f2" =
            [pscustomobject]@{ Scenario = "mutate_then_throw"; TerminalReason = "MUTATE_THEN_THROW_CONTAINED" }
        "ir-s1-test-parent-death-9113d94b2f40a32ce376e10286a0045060a13320533de3ff1328b31c4609ca26" =
            [pscustomobject]@{ Scenario = "parent_death"; TerminalReason = "COORDINATOR_LOSS_CONTAINED" }
        "ir-s1-test-parent-death-after-barrier-d5d95bcaa878f206b365c43b8933b503bb6bf312445a75a82151e5ff6cf3d525" =
            [pscustomobject]@{ Scenario = "parent_death_after_barrier"; TerminalReason = "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED" }
        "ir-s1-test-parent-death-after-lease-5eeca64cd39dda2d522d3de42c98da7a1c2215014dc16192f2ac01cb0a2265ed" =
            [pscustomobject]@{ Scenario = "parent_death_after_lease"; TerminalReason = "COORDINATOR_LOSS_AFTER_LEASE_CONTAINED" }
        "ir-s1-test-parent-death-before-barrier-9557b0da9127cdd6e8ae396283372955abdeb6b908ff1d89c69cb58e4e4ef37e" =
            [pscustomobject]@{ Scenario = "parent_death_before_barrier"; TerminalReason = "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED" }
        "ir-s1-test-profile-drift-c1390a13fbd72e3a06897626acde31a4d279aebaa66fd3cc909c75ccab09532b" =
            [pscustomobject]@{ Scenario = "profile_drift"; TerminalReason = "PROFILE_DRIFT_CONTAINED" }
        "ir-s1-test-rule-drift-3b078807f371ddc3d2b36b595047eba30104ac0b0bf2d8aa33034f6560616ec0" =
            [pscustomobject]@{ Scenario = "rule_drift"; TerminalReason = "RULE_DRIFT_CONTAINED" }
        "ir-s1-test-service-drift-bfc08b883afdef1db23692fec894455363e4219b17b58d575b8079c6011434a7" =
            [pscustomobject]@{ Scenario = "service_drift"; TerminalReason = "SERVICE_DRIFT_CONTAINED" }
        "ir-s1-test-skipped-revalidation-9529c6dfcfdafa54290a98758cab9682faa1b74472d0e751dbc7f3bc5059e5d6" =
            [pscustomobject]@{ Scenario = "skipped_revalidation"; TerminalReason = "SKIPPED_REVALIDATION_REJECTED" }
        "ir-s1-test-stale-lease-97846b78a6916a42c19064320d9f64a2656178f403b9962fd71bfadc6498dcf5" =
            [pscustomobject]@{ Scenario = "stale_lease"; TerminalReason = "STALE_LEASE_REJECTED" }
        "ir-s1-test-stale-state-ffa67baa6fe67c18e28eb3043286d690b5cabb4f3a6cbcc9d859098ce73670ab" =
            [pscustomobject]@{ Scenario = "stale_state"; TerminalReason = "STALE_STATE_REJECTED" }
    }
    if (
        $candidate60IncompleteStateNames.Count -ne 2 -or
        @($candidate60ExpectedTerminals.Keys).Count -ne 15
    ) {
        throw "Candidate 60 preserved attempt outcome inventory is invalid."
    }
    $candidate62ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-fa1175a8eb808b1f97d4847b969eea64e9e689f4abfc0ee2d5872c22495c8f5c" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-command-descriptor-mutation-c14810c52f0b8304f3378850f50a40ae1f93247041d401494faddd136649e8ef" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-1e3c7c9265c05eb5ce747e824bd92475ad3f1966a311df88adf1e8838e277839" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-463373880f003c83b9df7ecc48e25ec206ba2aaf1b8228aeb0f58cc8d2549aad" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-88c663e6a88bfa675fcb2221b75b88c5dc6da4030320d0a3000ad8299a3e5e08" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-6a067700ae34b098430699013210fbf1f9d98fc4b5b252b645ee194bf18f8eb8" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
    }
    $candidate62TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-cleanup-while-active-83391f181d8c92456ac10635c38c3d1a5ab5f84960690b3e08324a3cec165e64",
        "ir-s1-test-continuous-filter-drift-2a5a5ea3a02ebf5aac11494318a3f05200e4afba2b6c55b278728117d81a3892",
        "ir-s1-test-continuous-rule-drift-8c838670cdbe55cda8f1ca8ff1fbf42cf4c1c128d355fee809570a860d65216e",
        "ir-s1-test-continuous-service-drift-f63fc73880c25f83d7c57dfec3ead05171fea0291a2d4ab703a290269908209c",
        "ir-s1-test-filter-drift-cdd19a856dd4a8783ad8671b6823e117508bd14cd01f83b7aa892888013d642d",
        "ir-s1-test-parent-death-269ad5bc7b61305fd6d672847d71b3037ec8cff10cee340bdc5e1c53a1507582",
        "ir-s1-test-parent-death-after-barrier-afbbf95360e99e8450759162893e7e3ad15b7e92488669851a31f70293884ea8",
        "ir-s1-test-parent-death-after-lease-ca3a8a0c0c55abd2219cbcb67d6e6e73e976fa5cb6355b1101acf16036bad653",
        "ir-s1-test-parent-death-before-barrier-d4b861f0a833f2e0c795dbcb364e6ce0da2308b3aa397b8a1e8433c44f684038",
        "ir-s1-test-profile-drift-302d72e0269a28a9b2a77e0372d5258c14ebb39ee20c4cdd3e9076a001eb9c8a",
        "ir-s1-test-rule-drift-ddfa68dbd57e708c2c07898166ace2e7c40ec5acbb33d0dd9b171805b9444b39",
        "ir-s1-test-service-drift-e73ca3b69ebcaeef6492a8fd80acf19fecfdfb4fd3240b954b72bd4d588ce793"
    )
    if (
        @($candidate62ExpectedContainmentFailures.Keys).Count -ne 6 -or
        $candidate62TerminalWithoutOutputStateNames.Count -ne 12
    ) {
        throw "Candidate 62 preserved attempt outcome inventory is invalid."
    }
    $candidate64ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-2b63fc4344f4374fab1923f7f6c2c791a57897ec03f90454a33cad04b4a8047e" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-command-descriptor-mutation-350773d6ab663cff23e91e06991ef51e200688fa089b444739f416b72787a7c5" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-47e53c97ae3321810fc03ae8546f57b057c30a72852ac96b7e2f5660fc174079" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-760556153123c5d30803e5ae294a9ea54de4cf54b40d83c505f31fe1b568a073" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-5bc47763176609b3114550872de804ba885d5f19cde1210540fe2c5184c02d16" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-5dab617b9870f6490324210baf85949e3a5bfdc7c15b1ee1f0a8de6ec36d3913" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-499825cad9a407f0175515b574a1f025d6d2ae39268b5a4d4d41ca474be21233" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate64TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-e29ee5466a62a247d27b65d03db5f9c8ba76d2aabb8bfc032281bb09c47efb94",
        "ir-s1-test-parent-death-after-barrier-bcc8848964150af5d9e51c5f62068ea9899dcf0774ce0c8a416a0fdda9edbd1e",
        "ir-s1-test-parent-death-after-lease-fb3813b6b5b43fb60b6223affc8ba01a9d0e2802570d2fdfd85d0246a145b32f",
        "ir-s1-test-parent-death-before-barrier-767c1a59a5f7b8e76f0b42560d0306acba7990f0b78b9074e0914e072c9c7b7c"
    )
    if (
        @($candidate64ExpectedContainmentFailures.Keys).Count -ne 7 -or
        $candidate64TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 64 preserved attempt outcome inventory is invalid."
    }
    $candidate65ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-559a7df0048d16fc4dc462d27bc5143554bfbf89850906c6cefbc2c7bd75aba9" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-command-descriptor-mutation-51bcaaa0de4502bc57d56486fe09b9d4037ee7780faefb67290deadddbe25eac" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-972ecf17cd94d8eae86d2de235fe5907996fba2fcaf61542240df1626b771eac" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-389a61681a3b67b9c06ee761be7d77291099da4134e7af6d8209d42ec918f0ba" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-6e0aba96e3d55f64e296f77b43a579a8c48186f1b4d3838bfdec2aa0f5c83f7d" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-366434bb7e3a676d7f2e4b62809e5130bba41b5910051d40aabe59ec2d7a9142" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-e80152e6842e48929c49cac32acc6336e29cb15ff9546751b7ae9e9b5452add7" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate65TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-698b966243d32b900f938a7ae468319ee9f8fd072e2542cbcdfe955f5d00626c",
        "ir-s1-test-parent-death-after-barrier-8d930d614741d6f50106c228e7a225af9caa232815eb42c3c71670a5acb45bbe",
        "ir-s1-test-parent-death-after-lease-d55d7b463a1e723eedbe4efb9ff003b5d15ba894d0634fd607c829c41546724b",
        "ir-s1-test-parent-death-before-barrier-b0d4ae8e23fb68cb94da8d86311d55c0ae494edd8ac6473e659d7925c8aa50a8"
    )
    if (
        @($candidate65ExpectedContainmentFailures.Keys).Count -ne 7 -or
        $candidate65TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 65 preserved attempt outcome inventory is invalid."
    }
    $candidate66ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-1f78a05f42d6f3694232f8e01bf0a1769f416267c926f8fc8225c3ae3fd653cf" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-c486294f03d69e4ea45f19582bff317fd93982745a9d337b83a09a56b82576b0" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-c26c8b232ee4b76b574f8c2d1ed469798c17bf1430cc6b1fa01df9afd7bdf23f" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-71a7fc1967fad5ee0f3a78eaecce601ff52f3d331653f0e4db59e3653f0eea05" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-5be502a2dae4c46a5e3cc7f72cbc6502f96b88141913fee7b07fdfa9405ec369" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-dfe477e9f35f36658e104d353512744937ee57b06fe28b736f7b2a177be75aa3" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-2bdbf3f79b99d7e1be1cc38f1c7bd92a2780bf94c457ca2f8cbd899cc0ae6d9e" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-6abf5b7aaceb65420833a7edc0141a17adbfb239cde9721afe6bcf4be20423f5" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate66TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-224c113501dae853b7827d2cc3f402648e62430e8c18ff1e9bc5e4f2cc5726b1",
        "ir-s1-test-parent-death-after-barrier-86dbd7ae14f07c9dfaf9eba87463a54350058c9e278125067b94595bd6425bcd",
        "ir-s1-test-parent-death-after-lease-7d80eb6a13e73cc1bc782bffee8eae46e000350275ee216c67d7d98b550dfda6",
        "ir-s1-test-parent-death-before-barrier-16976afdf3bfdef5d9829160fd9f78c4e1cb7f653a32c430d5410b71be2224d2"
    )
    if (
        @($candidate66ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate66TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 66 preserved attempt outcome inventory is invalid."
    }
    $candidate67ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-48252fbb8b7b197ffd05d1d80592cdfcef76aca57d6ab87c72e78508975ec4dd" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-c3e14722f6cbeaefdbd616e44ab2280ff97b4c54381ef831e30707531a3b7200" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-fb2b22ae10b46a0cc0d5787878c2da730eb6b0fadd336afed825b7d19285d813" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-5115a4d3210cae4a14479602f23f2af205334f3dfcbf648a2ecc1b32e3f1960d" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-aa6f35b8c901d6a102c5be28feb7f85881e7898efb4e64fa2e590e2688c9c50a" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-19bc38f3c2d7923f3668259505e92439df6d4948ef770a38faaecd03d591853d" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-f486be8883097212e075227ab883fc33d7328d1757f152e29a552fec50edd110" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-70c8a0e6539269d985675e18c1ba23fcd27ca5e8e4dc3f254d9973497d7f26b4" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate67TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-5e196539e025dd27b4d9350e64c6cded0d0dc693555b89d8bb19c16a4e0d9365",
        "ir-s1-test-parent-death-after-barrier-5a859053aa643803ec17d70572a3c40592503c7e3ca9c532626c009f1e543b21",
        "ir-s1-test-parent-death-after-lease-a313dd90dd80373ec9c37a0595d538ab9a6a840b62e86dc21b9ac7571e9ddf2b",
        "ir-s1-test-parent-death-before-barrier-fe85692c0442896959e73eb299fe72db12c4f168d275c4defd7f534e31662479"
    )
    if (
        @($candidate67ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate67TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 67 preserved attempt outcome inventory is invalid."
    }
    $candidate68ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-3351748ff4889076d16da6c9b39f6615f2c1ba7aa15f0361866c871426d86df4" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-04ee911224d047e96bc6f34f504720945acba59c6f511c27da05d36b71492628" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-5d403b8cd82dd8d5962220e8636390ccbc956f9ff1248de48c63a11c4cc27e30" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-c14f6f350fdf48244a465d6d6eab70eaef5ae11f8278c3eac56295e5ffa59cb8" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-beec9a77795cbbafe89908c5f6b3be47ef26b34817e4b6e2153e087d17f9e924" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-adf7c1762afcd3e311c12c670855d170c7c3863b9270007a74320272496b90e4" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-f45b290e88cc63f1e1434c38183ae249b3a02b750ab082ced55fe436b3790059" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-77bcd69d604aa951e23474288593e732b014cfbebf0368e4c52268d45bb5fb2f" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate68TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-71cc0c81b0a5772f273db3d347e0cdfbc8137d029b1c80b72ed9aeb003e9e9e2",
        "ir-s1-test-parent-death-after-barrier-a5afaaeaaf692e6666a1ee7c3947e65336529e1e5348c251c523864e6cdfc6b8",
        "ir-s1-test-parent-death-after-lease-865e67f5ebe9701fd7f33318882dbf3d4967268cee54b1188fcf6da980bc002e",
        "ir-s1-test-parent-death-before-barrier-06485f1248ec8f5160cf0c891a395ea6f31863b93a2693ec5f831823df6fe0db"
    )
    if (
        @($candidate68ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate68TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 68 preserved attempt outcome inventory is invalid."
    }
    $candidate69ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-b819f210690ec57ad46001476f0123e1c8b91f55514344d74eed369a3f428572" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-e69c40cbab4d890386b437ff58a128cc326b98464743d81ec6981aba7daba5e0" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-8c414b60d9f8218c43f103a611d91a44e0f9177e77cecdac668715058aea1bba" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-d4cca7071e71056bba5c6498871fda3f5db92bf1df18a62d481dc5d0e93d94d7" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-3439172fc3a2867b6ec313e038091f0cf6c33bd599501898433b3ed02633778b" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-17a45039c8a44b51b98805f238254f045820018d169577bc9fba2432e34af0f2" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-4287aeb9837d30a8d1f1351ecd7008ab0722ef50faac1f2cc1a58794ae00e2fb" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-f7afc5d1df9f0bbe05da933869abaa7d3d371a5bb6460a65c2b446c5bd75e559" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate69TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-6af046e3878e2635e458aa09c106c00ae3458ef459c1edd9105ce552843c0939",
        "ir-s1-test-parent-death-after-barrier-37e7f67f9977d527fab8a1c256f98a95ecd9bfb26f6990223016ed6613f262cc",
        "ir-s1-test-parent-death-after-lease-57f2bf193e22dad6fd14172ba6030887348c0b1048eff96161fffa8fc677dd8e",
        "ir-s1-test-parent-death-before-barrier-bba3ff4b018d7cba7f5880f47932376a9362ed9910ec62555a129328b85b60c7"
    )
    if (
        @($candidate69ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate69TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 69 preserved attempt outcome inventory is invalid."
    }
    $candidate70ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-1fc2f6ca09ff3f972807eee0ad9a8b9d1a9a7a1b972ef1349105ca2447d0f71c" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-de462111bc0f20e3d849867579200048e218731aa31c21b198500c1dbdedfc8e" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-f928f9b8691a3fe950eff7a71276474933a65e70dc00a27d96d0bfce87e1866c" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-1a8a08b00d09318e6e0cf3bbbdf00cb4c731c4797658b31d4e8ed1ee4670df8f" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-d78c512bcbc10626cf9984f313748344d39b4e451f6e7750851478a30889871a" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-d7da19015fc24359dcc0b16ba665a01032ab53259de64c34a39498fd992fae16" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-3c2e519010b523395315c912ee2a6ac82cf5a65c2642817ad78893a827e8315b" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-bbea9e7fe0de72ccf2e5dedd76ac0dbc1a3e6f49efaf2899df158f44e97b0486" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate70TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-495fa96d009f1850aeb3dc5892c64cc72de71aad0d7c952f928ff040c9e25410",
        "ir-s1-test-parent-death-after-barrier-adf2b1e335735360768ec02fc154f3590ff325e1c4b11e2f0b78928f2b2798cc",
        "ir-s1-test-parent-death-after-lease-c40f381eca8cd034ddff937d5f386cf33da10f23ece0000a6dafe44ea3c4e751",
        "ir-s1-test-parent-death-before-barrier-16c248d99729ca5121799ae6b32b3a676c70b1497a86af25a260a556d0b47f17"
    )
    if (
        @($candidate70ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate70TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 70 preserved attempt outcome inventory is invalid."
    }
    $candidate74ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-98b40619334ede30ebc17c8b847bac0874a06a4f18635798f3a729988273f7ea" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-4013283340227d7a150abdc3da76b3f78ec2549612457fb5f7a8e84292771a02" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-d6361c1d6c472506709a53e2e949b3a78f26eeac9e22962008785176e69c86a7" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-8fa3c7eb973e66c32350d6712d8156306a0a5487615a26b560578a33bbe4327b" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-4fd01a10d1830677a0a55f13ed1f7ac341b03fc5608f18fa34bacfe7402c9c5f" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-8071371af435102a9c4ba68f64a81f35b4e139de0c84b9cb00e57c20cadaaa42" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-83c0ef8d60a544271a718dedf663f0ddd0ba2c56f93a9564704752e4f33ae410" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-a21581094b9e1115f831847050f1cf155ff57a2fc2352f3dd759bfa644c00ac8" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate74TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-0417220b4efe5029565e08eae2b596ae81c7b8f814e69e0ad02192e4a01a7268",
        "ir-s1-test-parent-death-after-barrier-b167c7c5952f08d934746171720acd477b9100214f0df7a2c2b6b468b2f9ed07",
        "ir-s1-test-parent-death-after-lease-dca9c6d2578389868a487c10c91a0451b105bdf017d16df685dd5e17d9560977",
        "ir-s1-test-parent-death-before-barrier-a4d474212c91ec63c6f11f6cce9141a495397034cbb971d6c42dd48c005a3973"
    )
    if (
        @($candidate74ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate74TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 74 preserved attempt outcome inventory is invalid."
    }
    $candidate76ExpectedContainmentFailures = [ordered]@{
        "ir-s1-test-authorization-file-mismatch-cebfe8df6f238362847b60124aca0d486b5970fe99b755372c296fb910faf0ae" =
            [pscustomobject]@{
                Detail = "AUTHORIZATION_FILE_MISMATCH"
                Stage = "VALIDATE_AUTHORIZATION_RECORD"
                MessageSha256 = "747AB262BA4482925E65BBAB78F0F58172025FF47E056A2585F0D35BE1D4D2DE"
            }
        "ir-s1-test-child-identity-replay-ff06db7b0b2a6a8ebf40cce0fdb01a9f9413bfb51753d066fed2ba59c1cbb3cc" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "05754C1996252B77F16BD38B4DFB97C52625690BFE9098738754E1C55BB541AD"
            }
        "ir-s1-test-command-descriptor-mutation-f921caef9b02d99d6ee1448c370ff886864d085a8617e893ba0b39d4505e8363" =
            [pscustomobject]@{
                Detail = "BOUNDED_BROKER_FAILURE"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "6A689A6980C44D7F294DCC4ABE66A31A95633E90C599B548AC90716A8341226C"
            }
        "ir-s1-test-consumed-record-mismatch-678b2dc61077f3f391f029eae23aa0079f6bc1d882fb39b7faaf074a586ddaa9" =
            [pscustomobject]@{
                Detail = "CONSUMED_RECORD_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "00CE3D997FED9EB854033236B760778AEB87C0AD1BAC6F6CABAAE742374EB553"
            }
        "ir-s1-test-identity-manifest-mismatch-0648f9644236579162a8c814f5510d18661c022be044926ad5d85b01a3300f51" =
            [pscustomobject]@{
                Detail = "GOVERNING_IDENTITY_MISMATCH"
                Stage = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                MessageSha256 = "9634759E81D77D69243D697D3A774CF3F0355E71D2F63E3E575923081D18B52E"
            }
        "ir-s1-test-job-reconciliation-nonconvergence-64d76c8c9ecf4b989f6ce2b69e8fba61f1b7a10c3e3bbc7bbc3dc1711ebcf8c9" =
            [pscustomobject]@{
                Detail = "JOB_RECONCILIATION_NONCONVERGENCE"
                Stage = "TERMINATE_AND_CLEANUP"
                MessageSha256 = "36549BEA84777DFFFC4992E80BDA6543ABF43C32BE3858103B71C09A938BA18E"
            }
        "ir-s1-test-mutable-backend-replacement-000000000-0798f0d653e9dd1d1cd38617e3f3eddf68d35e5c891aa43fc142c2f44c2b981a" =
            [pscustomobject]@{
                Detail = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                Stage = "ORCHESTRATE_REHEARSAL"
                MessageSha256 = "E9F963DA6AF4B24DCC72B90F83A38DA026C5080515D4F62C1ADDD2826AA130F0"
            }
        "ir-s1-test-unexpected-evidence-artifact-a8c60fbc7898ac7d8b2e84ffc774407684ae5d2fb7acb187ffacdec5c57b2c5e" =
            [pscustomobject]@{
                Detail = "UNEXPECTED_EVIDENCE_ARTIFACT"
                Stage = "PUBLISH_INVENTORY"
                MessageSha256 = "DE849FCE976A32DA937C21B05C923EB39B24DE7E002BDD33C430004F68C5DE16"
            }
    }
    $candidate76TerminalWithoutOutputStateNames = [string[]]@(
        "ir-s1-test-parent-death-1aff252fd5abcdc0066ed5dacbf8c33a96137d71974811ea13f769e328920125",
        "ir-s1-test-parent-death-after-barrier-cd2e900e297062fde556a47b5d9e264f33e523a4a1e0d376fb8214a8bc435c01",
        "ir-s1-test-parent-death-after-lease-8689fbb6ce7d10bdeba684222c3441450b96b30e7ef621c32bf0ba1ca89aa33c",
        "ir-s1-test-parent-death-before-barrier-494a86841cbb923a8eaf834d912656db814458f07593de951036ebd26fc16b91"
    )
    if (
        @($candidate76ExpectedContainmentFailures.Keys).Count -ne 8 -or
        $candidate76TerminalWithoutOutputStateNames.Count -ne 4
    ) {
        throw "Candidate 76 preserved attempt outcome inventory is invalid."
    }
    foreach ($stateDirectory in $StateDirectories) {
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $stateDirectory `
            -Directory $true
        $stateName = [System.IO.Path]::GetFileName($stateDirectory)
        if ($stateName -notmatch '^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?-[a-f0-9]{64}$') {
            throw "IR-S1 boundary root contains an invalid state namespace."
        }
        $filePaths = [string[]]@([System.IO.Directory]::EnumerateFiles($stateDirectory))
        $directoryPaths = [string[]]@(
            [System.IO.Directory]::EnumerateDirectories($stateDirectory)
        )
        foreach ($filePath in $filePaths) {
            Assert-IrS1GuardedBoundaryEntry `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $filePath `
                -Directory $false
        }
        foreach ($directoryPath in $directoryPaths) {
            Assert-IrS1GuardedBoundaryEntry `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $directoryPath `
                -Directory $true
        }
        $fileNames = [string[]]@(
            $filePaths | ForEach-Object { [System.IO.Path]::GetFileName($_) }
        )
        $directoryNames = [string[]]@(
            $directoryPaths | ForEach-Object { [System.IO.Path]::GetFileName($_) }
        )
        [System.Array]::Sort($fileNames, [System.StringComparer]::Ordinal)
        [System.Array]::Sort($directoryNames, [System.StringComparer]::Ordinal)
        $candidateIdentitiesPath = Join-Path $stateDirectory "candidate-identities.json"
        if (
            Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $candidateIdentitiesPath
        ) {
            $candidateIdentities = (
                Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $candidateIdentitiesPath |
                    ConvertFrom-Json
            )
            $candidate53CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 197522 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate53CurrentPhaseSha256
                    }
            )
            if ($candidate53CurrentPhaseIdentities.Count -eq 1) {
                $candidate53FailurePath = Join-Path $stateDirectory "failure.json"
                if (
                    -not (
                        Test-IrS1GuardedBoundaryFilePresent `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate53FailurePath
                    ) -or
                    (
                        Test-IrS1GuardedBoundaryFilePresent `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path (Join-Path $stateDirectory "terminal.json")
                    )
                ) {
                    throw "Candidate 53 preserved failure evidence has an invalid outcome."
                }
                $candidate53Failure = (
                    Read-IrS1GuardedBoundaryText `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate53FailurePath |
                        ConvertFrom-Json
                )
                if (
                    [string]$candidate53Failure.schema -cne
                        "mrie.ir_s1_boundary_tool_failure.v1" -or
                    [string]$candidate53Failure.status -cne "FAIL_SYNTHETIC"
                ) {
                    throw "Candidate 53 preserved failure evidence has an invalid outcome."
                }
                [void]$candidate53StateNames.Add($stateName)
                continue
            }
            $candidate55CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 203081 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate55CurrentPhaseSha256
                    }
            )
            if ($candidate55CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 55 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate55FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate55TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate55FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate55FailurePath
                )
                $candidate55TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate55TerminalPath
                )
                if ($candidate55FailurePresent -eq $candidate55TerminalPresent) {
                    throw "Candidate 55 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate55FailurePresent) {
                    $candidate55Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate55FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate55Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v1" -or
                        [string]$candidate55Failure.status -cne "FAIL_SYNTHETIC"
                    ) {
                        throw "Candidate 55 preserved attempt failure evidence has an invalid outcome."
                    }
                    $candidate55FailureRootCount++
                }
                else {
                    $candidate55Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate55TerminalPath |
                            ConvertFrom-Json
                    )
                    $candidate55TerminalIsExpected = (
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-before-barrier-5bafaa44212dd5b3cc6a3258b3fbfb0008cb48ec66d4a2bb5c7c048035ae8dc2" -and
                            [string]$candidate55Terminal.scenario -ceq
                                "parent_death_before_barrier" -and
                            [string]$candidate55Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-stale-state-1cb7d9599b5681d7613fa20f49d9ceef4ad47a24ecb62a711e53998dc785c399" -and
                            [string]$candidate55Terminal.scenario -ceq "stale_state" -and
                            [string]$candidate55Terminal.terminal_reason -ceq
                                "STALE_STATE_REJECTED"
                        )
                    )
                    if (
                        [string]$candidate55Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v6" -or
                        [string]$candidate55Terminal.status -cne "PASS_SYNTHETIC" -or
                        -not $candidate55TerminalIsExpected
                    ) {
                        throw "Candidate 55 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate55TerminalRootCount++
                }
                [void]$candidate55StateNames.Add($stateName)
                continue
            }
            $candidate56CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 206571 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate56CurrentPhaseSha256
                    }
            )
            if ($candidate56CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 56 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate56FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate56TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate56FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate56FailurePath
                )
                $candidate56TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate56TerminalPath
                )
                if ($candidate56FailurePresent -eq $candidate56TerminalPresent) {
                    throw "Candidate 56 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate56FailurePresent) {
                    $candidate56Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate56FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate56Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v1" -or
                        [string]$candidate56Failure.status -cne "FAIL_SYNTHETIC"
                    ) {
                        throw "Candidate 56 preserved attempt failure evidence has an invalid outcome."
                    }
                    $candidate56FailureRootCount++
                }
                else {
                    $candidate56Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate56TerminalPath |
                            ConvertFrom-Json
                    )
                    $candidate56TerminalIsExpected = (
                        (
                            $stateName -ceq
                                "ir-s1-test-mutate-then-throw-78878d24df0beb61e5d309dcbd0223b94f622f29a8a5ce6fb0c143caef499d13" -and
                            [string]$candidate56Terminal.scenario -ceq
                                "mutate_then_throw" -and
                            [string]$candidate56Terminal.terminal_reason -ceq
                                "MUTATE_THEN_THROW_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-before-barrier-797b826d02f22dd4319bedf1e6114573dc3977334fa6499fedfaaa1376bc337e" -and
                            [string]$candidate56Terminal.scenario -ceq
                                "parent_death_before_barrier" -and
                            [string]$candidate56Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-after-barrier-e6d8c48a8ee81305cfb6a293596350e84a868f4c7bed80df44a802714ce1699f" -and
                            [string]$candidate56Terminal.scenario -ceq
                                "parent_death_after_barrier" -and
                            [string]$candidate56Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-stale-state-1843d58a068d7e0f55a8fd0d49ede75e915d0d954c934d169838f067dd14e149" -and
                            [string]$candidate56Terminal.scenario -ceq "stale_state" -and
                            [string]$candidate56Terminal.terminal_reason -ceq
                                "STALE_STATE_REJECTED"
                        )
                    )
                    if (
                        [string]$candidate56Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v6" -or
                        [string]$candidate56Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate56Terminal.job_terminated -ne $true -or
                        -not $candidate56TerminalIsExpected
                    ) {
                        throw "Candidate 56 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate56TerminalRootCount++
                }
                [void]$candidate56StateNames.Add($stateName)
                continue
            }
            $candidate57CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 209566 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate57CurrentPhaseSha256
                    }
            )
            if ($candidate57CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 57 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate57FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate57TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate57FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate57FailurePath
                )
                $candidate57TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate57TerminalPath
                )
                if ($candidate57FailurePresent -eq $candidate57TerminalPresent) {
                    throw "Candidate 57 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate57FailurePresent) {
                    $candidate57Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate57FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate57Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v1" -or
                        [string]$candidate57Failure.status -cne "FAIL_SYNTHETIC"
                    ) {
                        throw "Candidate 57 preserved attempt failure evidence has an invalid outcome."
                    }
                    $candidate57FailureRootCount++
                }
                else {
                    $candidate57Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate57TerminalPath |
                            ConvertFrom-Json
                    )
                    $candidate57TerminalIsExpected = (
                        (
                            $stateName -ceq
                                "ir-s1-test-mutate-then-throw-5990c322762fc1369c00ec709ccf4fea41f582689877b43f6300828bdc4d30f2" -and
                            [string]$candidate57Terminal.scenario -ceq
                                "mutate_then_throw" -and
                            [string]$candidate57Terminal.terminal_reason -ceq
                                "MUTATE_THEN_THROW_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-before-barrier-c230852bcef45ee0a99ab050abb5a77f230a0b9a232da2435fe1d35e4a89b0f1" -and
                            [string]$candidate57Terminal.scenario -ceq
                                "parent_death_before_barrier" -and
                            [string]$candidate57Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-after-barrier-1422f370f37631688790aea3522e144f2a9fff548c4af9ea9e6a272655bacef5" -and
                            [string]$candidate57Terminal.scenario -ceq
                                "parent_death_after_barrier" -and
                            [string]$candidate57Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-stale-state-98b2a53bec2bb9920b4c35b3c8c7b38a74d40b8fcdc7b568d646aaaaab4cc5df" -and
                            [string]$candidate57Terminal.scenario -ceq "stale_state" -and
                            [string]$candidate57Terminal.terminal_reason -ceq
                                "STALE_STATE_REJECTED"
                        )
                    )
                    if (
                        [string]$candidate57Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v6" -or
                        [string]$candidate57Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate57Terminal.job_terminated -ne $true -or
                        -not $candidate57TerminalIsExpected
                    ) {
                        throw "Candidate 57 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate57TerminalRootCount++
                }
                [void]$candidate57StateNames.Add($stateName)
                continue
            }
            $candidate59CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 215804 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate59CurrentPhaseSha256
                    }
            )
            if ($candidate59CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 59 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate59FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate59TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate59FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate59FailurePath
                )
                $candidate59TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate59TerminalPath
                )
                if ($candidate59FailurePresent -eq $candidate59TerminalPresent) {
                    throw "Candidate 59 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate59FailurePresent) {
                    $candidate59Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate59FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate59Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v2" -or
                        [string]$candidate59Failure.status -cne "FAIL_SYNTHETIC"
                    ) {
                        throw "Candidate 59 preserved attempt failure evidence has an invalid outcome."
                    }
                    $candidate59FailureRootCount++
                }
                else {
                    $candidate59Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate59TerminalPath |
                            ConvertFrom-Json
                    )
                    $candidate59TerminalIsExpected = (
                        (
                            $stateName -ceq
                                "ir-s1-test-mutate-then-throw-eeb5e93934795de5a57ade4de10e99e61d63a356d2c85b3508c8a8820acedc0d" -and
                            [string]$candidate59Terminal.scenario -ceq
                                "mutate_then_throw" -and
                            [string]$candidate59Terminal.terminal_reason -ceq
                                "MUTATE_THEN_THROW_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-before-barrier-8ac8b62d9417024562cb669443681565dc78c4119075279047ea5f51eec5ab1a" -and
                            [string]$candidate59Terminal.scenario -ceq
                                "parent_death_before_barrier" -and
                            [string]$candidate59Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_BEFORE_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-parent-death-after-barrier-9f883f7c4f0b863baa403beee60e027e64318f2e7667a26db924ca8c8208243d" -and
                            [string]$candidate59Terminal.scenario -ceq
                                "parent_death_after_barrier" -and
                            [string]$candidate59Terminal.terminal_reason -ceq
                                "COORDINATOR_LOSS_AFTER_BARRIER_CONTAINED"
                        ) -or
                        (
                            $stateName -ceq
                                "ir-s1-test-stale-state-d48ec0ce4a4e64da382443d838187fd4a4e9cbe9ac407c571bfc429ad228fea2" -and
                            [string]$candidate59Terminal.scenario -ceq "stale_state" -and
                            [string]$candidate59Terminal.terminal_reason -ceq
                                "STALE_STATE_REJECTED"
                        )
                    )
                    if (
                        [string]$candidate59Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v6" -or
                        [string]$candidate59Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate59Terminal.job_terminated -ne $true -or
                        -not $candidate59TerminalIsExpected
                    ) {
                        throw "Candidate 59 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate59TerminalRootCount++
                }
                [void]$candidate59StateNames.Add($stateName)
                continue
            }
            $candidate60CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 217674 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate60CurrentPhaseSha256
                    }
            )
            if ($candidate60CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 60 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate60FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate60TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate60FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate60FailurePath
                )
                $candidate60TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate60TerminalPath
                )
                $candidate60IsExpectedIncomplete = (
                    $candidate60IncompleteStateNames -ccontains $stateName
                )
                $candidate60IsExpectedTerminal = (
                    @($candidate60ExpectedTerminals.Keys) -ccontains $stateName
                )
                if ($candidate60FailurePresent -and $candidate60TerminalPresent) {
                    throw "Candidate 60 preserved attempt evidence has conflicting terminal dispositions."
                }
                if (-not $candidate60FailurePresent -and -not $candidate60TerminalPresent) {
                    if (-not $candidate60IsExpectedIncomplete) {
                        throw "Candidate 60 preserved attempt evidence has an unexpected incomplete disposition."
                    }
                    $candidate60IncompleteRootCount++
                }
                elseif ($candidate60FailurePresent) {
                    if ($candidate60IsExpectedIncomplete -or $candidate60IsExpectedTerminal) {
                        throw "Candidate 60 preserved attempt failure evidence is assigned to the wrong exact root."
                    }
                    $candidate60Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate60FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate60Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v2" -or
                        [string]$candidate60Failure.status -cne "FAIL_SYNTHETIC"
                    ) {
                        throw "Candidate 60 preserved attempt failure evidence has an invalid outcome."
                    }
                    $candidate60FailureRootCount++
                }
                else {
                    if ($candidate60IsExpectedIncomplete -or -not $candidate60IsExpectedTerminal) {
                        throw "Candidate 60 preserved attempt terminal evidence is assigned to the wrong exact root."
                    }
                    $candidate60Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate60TerminalPath |
                            ConvertFrom-Json
                    )
                    $candidate60ExpectedTerminal = $candidate60ExpectedTerminals[$stateName]
                    if (
                        [string]$candidate60Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v6" -or
                        [string]$candidate60Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate60Terminal.job_terminated -ne $true -or
                        [string]$candidate60Terminal.scenario -cne
                            [string]$candidate60ExpectedTerminal.Scenario -or
                        [string]$candidate60Terminal.terminal_reason -cne
                            [string]$candidate60ExpectedTerminal.TerminalReason
                    ) {
                        throw "Candidate 60 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate60TerminalRootCount++
                }
                [void]$candidate60StateNames.Add($stateName)
                continue
            }
            $candidate62CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 223526 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate62CurrentPhaseSha256
                    }
            )
            if ($candidate62CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 62 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate62FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate62TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate62OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate62FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate62FailurePath
                )
                $candidate62TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate62TerminalPath
                )
                $candidate62OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate62OutputManifestPath
                )
                if ($candidate62FailurePresent -eq $candidate62TerminalPresent) {
                    throw "Candidate 62 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate62FailurePresent) {
                    if ($candidate62OutputManifestPresent) {
                        throw "Candidate 62 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate62Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate62FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate62Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v2" -or
                        [string]$candidate62Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate62Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate62Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 62 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate62ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate62ExpectedContainment =
                            $candidate62ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate62Failure.detail -cne
                                [string]$candidate62ExpectedContainment.Detail -or
                            [string]$candidate62Failure.failure_diagnostic.stage -cne
                                [string]$candidate62ExpectedContainment.Stage -or
                            [string]$candidate62Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate62ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 62 expected containment evidence differs from its recorded identity."
                        }
                        $candidate62ExpectedContainmentRootCount++
                    }
                    $candidate62FailureRootCount++
                }
                else {
                    $candidate62Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate62TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate62Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v7" -or
                        [string]$candidate62Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate62Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 62 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate62TerminalShouldLackOutput = (
                        $candidate62TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate62OutputManifestPresent -eq
                            $candidate62TerminalShouldLackOutput
                    ) {
                        throw "Candidate 62 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate62OutputManifestPresent) {
                        $candidate62TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate62TerminalOutputAbsentRootCount++
                    }
                    $candidate62TerminalRootCount++
                }
                [void]$candidate62StateNames.Add($stateName)
                continue
            }
            $candidate64CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 225854 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate64CurrentPhaseSha256
                    }
            )
            if ($candidate64CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 64 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate64FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate64TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate64OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate64FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate64FailurePath
                )
                $candidate64TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate64TerminalPath
                )
                $candidate64OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate64OutputManifestPath
                )
                if ($candidate64FailurePresent -eq $candidate64TerminalPresent) {
                    throw "Candidate 64 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate64FailurePresent) {
                    if ($candidate64OutputManifestPresent) {
                        throw "Candidate 64 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate64Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate64FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate64Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate64Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate64Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate64Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 64 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate64ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate64ExpectedContainment =
                            $candidate64ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate64Failure.detail -cne
                                [string]$candidate64ExpectedContainment.Detail -or
                            [string]$candidate64Failure.failure_diagnostic.stage -cne
                                [string]$candidate64ExpectedContainment.Stage -or
                            [string]$candidate64Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate64ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 64 expected containment evidence differs from its recorded identity."
                        }
                        $candidate64ExpectedContainmentRootCount++
                    }
                    $candidate64FailureRootCount++
                }
                else {
                    $candidate64Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate64TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate64Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate64Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate64Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 64 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate64TerminalShouldLackOutput = (
                        $candidate64TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate64OutputManifestPresent -eq
                            $candidate64TerminalShouldLackOutput
                    ) {
                        throw "Candidate 64 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate64OutputManifestPresent) {
                        $candidate64TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate64TerminalOutputAbsentRootCount++
                    }
                    $candidate64TerminalRootCount++
                }
                [void]$candidate64StateNames.Add($stateName)
                continue
            }
            $candidate65CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 230092 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate65CurrentPhaseSha256
                    }
            )
            if ($candidate65CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 65 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate65FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate65TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate65OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate65FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate65FailurePath
                )
                $candidate65TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate65TerminalPath
                )
                $candidate65OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate65OutputManifestPath
                )
                if ($candidate65FailurePresent -eq $candidate65TerminalPresent) {
                    throw "Candidate 65 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate65FailurePresent) {
                    if ($candidate65OutputManifestPresent) {
                        throw "Candidate 65 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate65Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate65FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate65Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate65Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate65Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate65Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 65 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate65ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate65ExpectedContainment =
                            $candidate65ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate65Failure.detail -cne
                                [string]$candidate65ExpectedContainment.Detail -or
                            [string]$candidate65Failure.failure_diagnostic.stage -cne
                                [string]$candidate65ExpectedContainment.Stage -or
                            [string]$candidate65Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate65ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 65 expected containment evidence differs from its recorded identity."
                        }
                        $candidate65ExpectedContainmentRootCount++
                    }
                    $candidate65FailureRootCount++
                }
                else {
                    $candidate65Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate65TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate65Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate65Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate65Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 65 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate65TerminalShouldLackOutput = (
                        $candidate65TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate65OutputManifestPresent -eq
                            $candidate65TerminalShouldLackOutput
                    ) {
                        throw "Candidate 65 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate65OutputManifestPresent) {
                        $candidate65TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate65TerminalOutputAbsentRootCount++
                    }
                    $candidate65TerminalRootCount++
                }
                [void]$candidate65StateNames.Add($stateName)
                continue
            }
            $candidate66CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 231631 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate66CurrentPhaseSha256
                    }
            )
            if ($candidate66CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 66 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate66FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate66TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate66OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate66FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate66FailurePath
                )
                $candidate66TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate66TerminalPath
                )
                $candidate66OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate66OutputManifestPath
                )
                if ($candidate66FailurePresent -eq $candidate66TerminalPresent) {
                    throw "Candidate 66 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate66FailurePresent) {
                    if ($candidate66OutputManifestPresent) {
                        throw "Candidate 66 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate66Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate66FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate66Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate66Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate66Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate66Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 66 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate66ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate66ExpectedContainment =
                            $candidate66ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate66Failure.detail -cne
                                [string]$candidate66ExpectedContainment.Detail -or
                            [string]$candidate66Failure.failure_diagnostic.stage -cne
                                [string]$candidate66ExpectedContainment.Stage -or
                            [string]$candidate66Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate66ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 66 expected containment evidence differs from its recorded identity."
                        }
                        $candidate66ExpectedContainmentRootCount++
                    }
                    $candidate66FailureRootCount++
                }
                else {
                    $candidate66Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate66TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate66Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate66Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate66Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 66 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate66TerminalShouldLackOutput = (
                        $candidate66TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate66OutputManifestPresent -eq
                            $candidate66TerminalShouldLackOutput
                    ) {
                        throw "Candidate 66 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate66OutputManifestPresent) {
                        $candidate66TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate66TerminalOutputAbsentRootCount++
                    }
                    $candidate66TerminalRootCount++
                }
                [void]$candidate66StateNames.Add($stateName)
                continue
            }
            $candidate67CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 234958 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate67CurrentPhaseSha256
                    }
            )
            if ($candidate67CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 67 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate67FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate67TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate67OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate67FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate67FailurePath
                )
                $candidate67TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate67TerminalPath
                )
                $candidate67OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate67OutputManifestPath
                )
                if ($candidate67FailurePresent -eq $candidate67TerminalPresent) {
                    throw "Candidate 67 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate67FailurePresent) {
                    if ($candidate67OutputManifestPresent) {
                        throw "Candidate 67 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate67Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate67FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate67Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate67Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate67Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate67Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 67 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate67ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate67ExpectedContainment =
                            $candidate67ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate67Failure.detail -cne
                                [string]$candidate67ExpectedContainment.Detail -or
                            [string]$candidate67Failure.failure_diagnostic.stage -cne
                                [string]$candidate67ExpectedContainment.Stage -or
                            [string]$candidate67Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate67ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 67 expected containment evidence differs from its recorded identity."
                        }
                        $candidate67ExpectedContainmentRootCount++
                    }
                    $candidate67FailureRootCount++
                }
                else {
                    $candidate67Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate67TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate67Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate67Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate67Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 67 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate67TerminalShouldLackOutput = (
                        $candidate67TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate67OutputManifestPresent -eq
                            $candidate67TerminalShouldLackOutput
                    ) {
                        throw "Candidate 67 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate67OutputManifestPresent) {
                        $candidate67TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate67TerminalOutputAbsentRootCount++
                    }
                    $candidate67TerminalRootCount++
                }
                [void]$candidate67StateNames.Add($stateName)
                continue
            }
            $candidate68CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 236567 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate68CurrentPhaseSha256
                    }
            )
            if ($candidate68CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 68 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate68FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate68TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate68OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate68FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate68FailurePath
                )
                $candidate68TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate68TerminalPath
                )
                $candidate68OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate68OutputManifestPath
                )
                if ($candidate68FailurePresent -eq $candidate68TerminalPresent) {
                    throw "Candidate 68 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate68FailurePresent) {
                    if ($candidate68OutputManifestPresent) {
                        throw "Candidate 68 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate68Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate68FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate68Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate68Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate68Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate68Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 68 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate68ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate68ExpectedContainment =
                            $candidate68ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate68Failure.detail -cne
                                [string]$candidate68ExpectedContainment.Detail -or
                            [string]$candidate68Failure.failure_diagnostic.stage -cne
                                [string]$candidate68ExpectedContainment.Stage -or
                            [string]$candidate68Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate68ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 68 expected containment evidence differs from its recorded identity."
                        }
                        $candidate68ExpectedContainmentRootCount++
                    }
                    $candidate68FailureRootCount++
                }
                else {
                    $candidate68Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate68TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate68Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate68Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate68Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 68 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate68TerminalShouldLackOutput = (
                        $candidate68TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate68OutputManifestPresent -eq
                            $candidate68TerminalShouldLackOutput
                    ) {
                        throw "Candidate 68 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate68OutputManifestPresent) {
                        $candidate68TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate68TerminalOutputAbsentRootCount++
                    }
                    $candidate68TerminalRootCount++
                }
                [void]$candidate68StateNames.Add($stateName)
                continue
            }
            $candidate69CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 237786 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate69CurrentPhaseSha256
                    }
            )
            if ($candidate69CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 69 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate69FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate69TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate69OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate69FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate69FailurePath
                )
                $candidate69TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate69TerminalPath
                )
                $candidate69OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate69OutputManifestPath
                )
                if ($candidate69FailurePresent -eq $candidate69TerminalPresent) {
                    throw "Candidate 69 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate69FailurePresent) {
                    if ($candidate69OutputManifestPresent) {
                        throw "Candidate 69 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate69Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate69FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate69Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate69Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate69Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate69Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 69 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate69ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate69ExpectedContainment =
                            $candidate69ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate69Failure.detail -cne
                                [string]$candidate69ExpectedContainment.Detail -or
                            [string]$candidate69Failure.failure_diagnostic.stage -cne
                                [string]$candidate69ExpectedContainment.Stage -or
                            [string]$candidate69Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate69ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 69 expected containment evidence differs from its recorded identity."
                        }
                        $candidate69ExpectedContainmentRootCount++
                    }
                    $candidate69FailureRootCount++
                }
                else {
                    $candidate69Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate69TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate69Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate69Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate69Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 69 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate69TerminalShouldLackOutput = (
                        $candidate69TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate69OutputManifestPresent -eq
                            $candidate69TerminalShouldLackOutput
                    ) {
                        throw "Candidate 69 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate69OutputManifestPresent) {
                        $candidate69TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate69TerminalOutputAbsentRootCount++
                    }
                    $candidate69TerminalRootCount++
                }
                [void]$candidate69StateNames.Add($stateName)
                continue
            }
            $candidate70CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 240763 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate70CurrentPhaseSha256
                    }
            )
            if ($candidate70CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 70 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate70FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate70TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate70OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate70FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate70FailurePath
                )
                $candidate70TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate70TerminalPath
                )
                $candidate70OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate70OutputManifestPath
                )
                if ($candidate70FailurePresent -eq $candidate70TerminalPresent) {
                    throw "Candidate 70 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate70FailurePresent) {
                    if ($candidate70OutputManifestPresent) {
                        throw "Candidate 70 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate70Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate70FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate70Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate70Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate70Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate70Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 70 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate70ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate70ExpectedContainment =
                            $candidate70ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate70Failure.detail -cne
                                [string]$candidate70ExpectedContainment.Detail -or
                            [string]$candidate70Failure.failure_diagnostic.stage -cne
                                [string]$candidate70ExpectedContainment.Stage -or
                            [string]$candidate70Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate70ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 70 expected containment evidence differs from its recorded identity."
                        }
                        $candidate70ExpectedContainmentRootCount++
                    }
                    $candidate70FailureRootCount++
                }
                else {
                    $candidate70Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate70TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate70Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate70Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate70Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 70 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate70TerminalShouldLackOutput = (
                        $candidate70TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate70OutputManifestPresent -eq
                            $candidate70TerminalShouldLackOutput
                    ) {
                        throw "Candidate 70 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate70OutputManifestPresent) {
                        $candidate70TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate70TerminalOutputAbsentRootCount++
                    }
                    $candidate70TerminalRootCount++
                }
                [void]$candidate70StateNames.Add($stateName)
                continue
            }
            $candidate74CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 247704 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate74CurrentPhaseSha256
                    }
            )
            if ($candidate74CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 74 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate74FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate74TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate74OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate74FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate74FailurePath
                )
                $candidate74TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate74TerminalPath
                )
                $candidate74OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate74OutputManifestPath
                )
                if ($candidate74FailurePresent -eq $candidate74TerminalPresent) {
                    throw "Candidate 74 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate74FailurePresent) {
                    if ($candidate74OutputManifestPresent) {
                        throw "Candidate 74 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate74Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate74FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate74Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate74Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate74Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate74Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 74 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate74ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate74ExpectedContainment =
                            $candidate74ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate74Failure.detail -cne
                                [string]$candidate74ExpectedContainment.Detail -or
                            [string]$candidate74Failure.failure_diagnostic.stage -cne
                                [string]$candidate74ExpectedContainment.Stage -or
                            [string]$candidate74Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate74ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 74 expected containment evidence differs from its recorded identity."
                        }
                        $candidate74ExpectedContainmentRootCount++
                    }
                    $candidate74FailureRootCount++
                }
                else {
                    $candidate74Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate74TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate74Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate74Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate74Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 74 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate74TerminalShouldLackOutput = (
                        $candidate74TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate74OutputManifestPresent -eq
                            $candidate74TerminalShouldLackOutput
                    ) {
                        throw "Candidate 74 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate74OutputManifestPresent) {
                        $candidate74TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate74TerminalOutputAbsentRootCount++
                    }
                    $candidate74TerminalRootCount++
                }
                [void]$candidate74StateNames.Add($stateName)
                continue
            }
            $candidate76CurrentPhaseIdentities = @(
                $candidateIdentities.governing_identities |
                    Where-Object {
                        [long]$_.byte_count -eq 255127 -and
                        [string]$_.canonical_path -ceq
                            "C:/Projects/Market Rotation Intelligence Engine/docs/CURRENT_PHASE.md" -and
                        [string]$_.path_scope -ceq "PROJECT_ROOT" -and
                        [string]$_.role -ceq "CURRENT_PHASE" -and
                        [string]$_.sha256 -ceq $candidate76CurrentPhaseSha256
                    }
            )
            if ($candidate76CurrentPhaseIdentities.Count -eq 1) {
                if ($directoryNames.Count -ne 0) {
                    throw "Candidate 76 preserved attempt evidence topology differs from its recorded identity."
                }
                $candidate76FailurePath = Join-Path $stateDirectory "failure.json"
                $candidate76TerminalPath = Join-Path $stateDirectory "terminal.json"
                $candidate76OutputManifestPath =
                    Join-Path $stateDirectory "rehearsal-output-manifest.json"
                $candidate76FailurePresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate76FailurePath
                )
                $candidate76TerminalPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate76TerminalPath
                )
                $candidate76OutputManifestPresent = (
                    Test-IrS1GuardedBoundaryFilePresent `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $candidate76OutputManifestPath
                )
                if ($candidate76FailurePresent -eq $candidate76TerminalPresent) {
                    throw "Candidate 76 preserved attempt evidence has an invalid terminal disposition."
                }
                if ($candidate76FailurePresent) {
                    if ($candidate76OutputManifestPresent) {
                        throw "Candidate 76 preserved failure evidence unexpectedly has an output manifest."
                    }
                    $candidate76Failure = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate76FailurePath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate76Failure.schema -cne
                            "mrie.ir_s1_boundary_tool_failure.v3" -or
                        [string]$candidate76Failure.status -cne "FAIL_SYNTHETIC" -or
                        [string]$candidate76Failure.mode -cne "REHEARSE_TOOL" -or
                        [string]$candidate76Failure.failure_diagnostic.schema -cne
                            "mrie.ir_s1_broker_failure_diagnostic.v2"
                    ) {
                        throw "Candidate 76 preserved attempt failure evidence has an invalid outcome."
                    }
                    if (@($candidate76ExpectedContainmentFailures.Keys) -ccontains $stateName) {
                        $candidate76ExpectedContainment =
                            $candidate76ExpectedContainmentFailures[$stateName]
                        if (
                            [string]$candidate76Failure.detail -cne
                                [string]$candidate76ExpectedContainment.Detail -or
                            [string]$candidate76Failure.failure_diagnostic.stage -cne
                                [string]$candidate76ExpectedContainment.Stage -or
                            [string]$candidate76Failure.failure_diagnostic.exception_message_sha256 -cne
                                [string]$candidate76ExpectedContainment.MessageSha256
                        ) {
                            throw "Candidate 76 expected containment evidence differs from its recorded identity."
                        }
                        $candidate76ExpectedContainmentRootCount++
                    }
                    $candidate76FailureRootCount++
                }
                else {
                    $candidate76Terminal = (
                        Read-IrS1GuardedBoundaryText `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $candidate76TerminalPath |
                            ConvertFrom-Json
                    )
                    if (
                        [string]$candidate76Terminal.schema -cne
                            "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                        [string]$candidate76Terminal.status -cne "PASS_SYNTHETIC" -or
                        [bool]$candidate76Terminal.job_terminated -ne $true
                    ) {
                        throw "Candidate 76 preserved attempt terminal evidence has an invalid outcome."
                    }
                    $candidate76TerminalShouldLackOutput = (
                        $candidate76TerminalWithoutOutputStateNames -ccontains $stateName
                    )
                    if (
                        $candidate76OutputManifestPresent -eq
                            $candidate76TerminalShouldLackOutput
                    ) {
                        throw "Candidate 76 preserved terminal output disposition differs from its recorded identity."
                    }
                    if ($candidate76OutputManifestPresent) {
                        $candidate76TerminalOutputPresentRootCount++
                    }
                    else {
                        $candidate76TerminalOutputAbsentRootCount++
                    }
                    $candidate76TerminalRootCount++
                }
                [void]$candidate76StateNames.Add($stateName)
                continue
            }
        }
        if (
            ($fileNames -join "`n") -ceq ($legacyExpectedFileNames -join "`n") -and
            $directoryNames.Count -eq 1 -and
            $directoryNames[0] -ceq "synthetic-destination"
        ) {
            if (
                @(
                    [System.IO.Directory]::EnumerateFileSystemEntries(
                        $directoryPaths[0]
                    )
                ).Count -ne 0
            ) {
                throw "Preserved IR-S1 failure evidence topology differs from its recorded identity."
            }
            $stopRequestPath = Join-Path $stateDirectory "stop-request.json"
            $stopRequest = (
                Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $stopRequestPath |
                    ConvertFrom-Json
            )
            if (-not $preservedStateNamesBySchema.ContainsKey([string]$stopRequest.schema)) {
                throw "Preserved IR-S1 failure evidence has an unexpected stop-request schema."
            }
            [void]$preservedStateNamesBySchema[[string]$stopRequest.schema].Add($stateName)
            continue
        }
        $candidate43CommonTopology = (
            $directoryNames.Count -eq 0 -and
            ($fileNames -join "`n") -ceq ($candidate43CommonFileNames -join "`n")
        )
        $candidate43StaleTopology = (
            $directoryNames.Count -eq 0 -and
            ($fileNames -join "`n") -ceq ($candidate43StaleFileNames -join "`n")
        )
        if ($candidate43CommonTopology -or $candidate43StaleTopology) {
            $stopRequestPath = Join-Path $stateDirectory "stop-request.json"
            $stopRequest = (
                Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $stopRequestPath |
                    ConvertFrom-Json
            )
            if ([string]$stopRequest.schema -cne "mrie.ir_s1_stop_request.v2") {
                throw "Preserved IR-S1 pre-readiness failure evidence has an unexpected stop-request schema."
            }
            if ($stateName -ceq $candidate49FailureStateName) {
                if (-not $candidate43CommonTopology) {
                    throw "Candidate 49 preserved failure evidence topology differs from its recorded identity."
                }
                [void]$candidate49StateNames.Add($stateName)
                continue
            }
            [void]$candidate43StateNames.Add($stateName)
            if ($candidate43StaleTopology) {
                $candidate43StaleRootCount++
            }
            else {
                $candidate43CommonRootCount++
            }
        }
    }

    if (
        $candidate43CommonRootCount -ne 48 -or
        $candidate43StaleRootCount -ne 1
    ) {
        throw "Candidate 43 preserved failure evidence topology differs from its recorded identity."
    }
    if (
        $candidate55FailureRootCount -ne 47 -or
        $candidate55TerminalRootCount -ne 2
    ) {
        throw "Candidate 55 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate56FailureRootCount -ne 45 -or
        $candidate56TerminalRootCount -ne 4
    ) {
        throw "Candidate 56 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate57FailureRootCount -ne 45 -or
        $candidate57TerminalRootCount -ne 4
    ) {
        throw "Candidate 57 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate59FailureRootCount -ne 45 -or
        $candidate59TerminalRootCount -ne 4
    ) {
        throw "Candidate 59 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate60FailureRootCount -ne 32 -or
        $candidate60TerminalRootCount -ne 15 -or
        $candidate60IncompleteRootCount -ne 2
    ) {
        throw "Candidate 60 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate62FailureRootCount -ne 19 -or
        $candidate62TerminalRootCount -ne 29 -or
        $candidate62TerminalOutputPresentRootCount -ne 17 -or
        $candidate62TerminalOutputAbsentRootCount -ne 12 -or
        $candidate62ExpectedContainmentRootCount -ne 6
    ) {
        throw "Candidate 62 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate64FailureRootCount -ne 18 -or
        $candidate64TerminalRootCount -ne 30 -or
        $candidate64TerminalOutputPresentRootCount -ne 26 -or
        $candidate64TerminalOutputAbsentRootCount -ne 4 -or
        $candidate64ExpectedContainmentRootCount -ne 7
    ) {
        throw "Candidate 64 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate65FailureRootCount -ne 12 -or
        $candidate65TerminalRootCount -ne 36 -or
        $candidate65TerminalOutputPresentRootCount -ne 32 -or
        $candidate65TerminalOutputAbsentRootCount -ne 4 -or
        $candidate65ExpectedContainmentRootCount -ne 7
    ) {
        throw "Candidate 65 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate66FailureRootCount -ne 9 -or
        $candidate66TerminalRootCount -ne 39 -or
        $candidate66TerminalOutputPresentRootCount -ne 35 -or
        $candidate66TerminalOutputAbsentRootCount -ne 4 -or
        $candidate66ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 66 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate67FailureRootCount -ne 8 -or
        $candidate67TerminalRootCount -ne 40 -or
        $candidate67TerminalOutputPresentRootCount -ne 36 -or
        $candidate67TerminalOutputAbsentRootCount -ne 4 -or
        $candidate67ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 67 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate68FailureRootCount -ne 8 -or
        $candidate68TerminalRootCount -ne 40 -or
        $candidate68TerminalOutputPresentRootCount -ne 36 -or
        $candidate68TerminalOutputAbsentRootCount -ne 4 -or
        $candidate68ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 68 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate69FailureRootCount -ne 8 -or
        $candidate69TerminalRootCount -ne 40 -or
        $candidate69TerminalOutputPresentRootCount -ne 36 -or
        $candidate69TerminalOutputAbsentRootCount -ne 4 -or
        $candidate69ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 69 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate70FailureRootCount -ne 8 -or
        $candidate70TerminalRootCount -ne 40 -or
        $candidate70TerminalOutputPresentRootCount -ne 36 -or
        $candidate70TerminalOutputAbsentRootCount -ne 4 -or
        $candidate70ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 70 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate74FailureRootCount -ne 8 -or
        $candidate74TerminalRootCount -ne 40 -or
        $candidate74TerminalOutputPresentRootCount -ne 36 -or
        $candidate74TerminalOutputAbsentRootCount -ne 4 -or
        $candidate74ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 74 preserved attempt evidence outcomes differ from their recorded identity."
    }
    if (
        $candidate76FailureRootCount -ne 8 -or
        $candidate76TerminalRootCount -ne 40 -or
        $candidate76TerminalOutputPresentRootCount -ne 36 -or
        $candidate76TerminalOutputAbsentRootCount -ne 4 -or
        $candidate76ExpectedContainmentRootCount -ne 8
    ) {
        throw "Candidate 76 preserved attempt evidence outcomes differ from their recorded identity."
    }

    $preservedStates = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )
    foreach ($aggregateContract in $aggregateContracts) {
        [System.Collections.Generic.List[string]]$preservedStateNames = $null
        if ([int]$aggregateContract.Candidate -eq 43) {
            $preservedStateNames = $candidate43StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 49) {
            $preservedStateNames = $candidate49StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 53) {
            $preservedStateNames = $candidate53StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 55) {
            $preservedStateNames = $candidate55StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 56) {
            $preservedStateNames = $candidate56StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 57) {
            $preservedStateNames = $candidate57StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 59) {
            $preservedStateNames = $candidate59StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 60) {
            $preservedStateNames = $candidate60StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 62) {
            $preservedStateNames = $candidate62StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 64) {
            $preservedStateNames = $candidate64StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 65) {
            $preservedStateNames = $candidate65StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 66) {
            $preservedStateNames = $candidate66StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 67) {
            $preservedStateNames = $candidate67StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 68) {
            $preservedStateNames = $candidate68StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 69) {
            $preservedStateNames = $candidate69StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 70) {
            $preservedStateNames = $candidate70StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 74) {
            $preservedStateNames = $candidate74StateNames
        }
        elseif ([int]$aggregateContract.Candidate -eq 76) {
            $preservedStateNames = $candidate76StateNames
        }
        else {
            $preservedStateNames =
                $preservedStateNamesBySchema[[string]$aggregateContract.Schema]
        }
        if ($null -eq $preservedStateNames) {
            throw "Preserved IR-S1 failure evidence selection is invalid."
        }
        if ($preservedStateNames.Count -eq 0) {
            throw "Candidate $($aggregateContract.Candidate) preserved IR-S1 evidence is required."
        }
        if ($preservedStateNames.Count -ne [int]$aggregateContract.RootCount) {
            throw "Candidate $($aggregateContract.Candidate) preserved IR-S1 evidence root count differs from its recorded identity."
        }

        $orderedStateNames = [string[]]$preservedStateNames.ToArray()
        [System.Array]::Sort($orderedStateNames, [System.StringComparer]::Ordinal)
        $manifestFragments = [System.Collections.Generic.List[string]]::new()
        $totalEvidenceBytes = [long]0
        foreach ($stateName in $orderedStateNames) {
            $stateDirectory = Join-Path $BoundaryBase $stateName
            [void]$preservedStates.Add($stateDirectory)
            $manifestRelativePaths = [string[]]@(
                if ([int]$aggregateContract.Candidate -eq 53) {
                    $recursiveFilePaths = [System.Collections.Generic.List[string]]::new()
                    $recursiveDirectoryPaths = [System.Collections.Generic.List[string]]::new()
                    $pendingDirectories = [System.Collections.Generic.Stack[string]]::new()
                    $pendingDirectories.Push($stateDirectory)
                    while ($pendingDirectories.Count -gt 0) {
                        $directoryPath = $pendingDirectories.Pop()
                        foreach (
                            $entryPath in [System.IO.Directory]::EnumerateFileSystemEntries(
                                $directoryPath
                            )
                        ) {
                            $fullEntryPath = [System.IO.Path]::GetFullPath($entryPath).TrimEnd(
                                [System.IO.Path]::DirectorySeparatorChar
                            )
                            if (-not $GuardedBoundaryEntries.ContainsKey($fullEntryPath)) {
                                throw "Candidate 53 preserved failure evidence differs from the retained pre-read inventory."
                            }
                            $entryIsDirectory = [bool]$GuardedBoundaryEntries[$fullEntryPath]
                            Assert-IrS1GuardedBoundaryEntry `
                                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                                -Path $fullEntryPath `
                                -Directory $entryIsDirectory
                            $entryRelativePath = $fullEntryPath.Substring(
                                $stateDirectory.Length + 1
                            ).Replace("\", "/")
                            if ($entryIsDirectory) {
                                [void]$recursiveDirectoryPaths.Add($entryRelativePath)
                                $pendingDirectories.Push($fullEntryPath)
                            }
                            else {
                                [void]$recursiveFilePaths.Add($entryRelativePath)
                            }
                        }
                    }
                    $orderedDirectoryPaths = [string[]]$recursiveDirectoryPaths.ToArray()
                    [System.Array]::Sort(
                        $orderedDirectoryPaths,
                        [System.StringComparer]::Ordinal
                    )
                    $expectedDirectoryPaths = if (
                        $stateName -ceq $candidate53ParentDeathBeforeBarrierStateName
                    ) {
                        [string[]]@("process-temp", "synthetic-destination")
                    }
                    else {
                        [string[]]@()
                    }
                    if (
                        ($orderedDirectoryPaths -join "`n") -cne
                            ($expectedDirectoryPaths -join "`n")
                    ) {
                        throw "Candidate 53 preserved failure evidence topology differs from its recorded identity."
                    }
                    $orderedRecursiveFilePaths = [string[]]$recursiveFilePaths.ToArray()
                    [System.Array]::Sort(
                        $orderedRecursiveFilePaths,
                        [System.StringComparer]::Ordinal
                    )
                    $orderedRecursiveFilePaths
                }
                elseif ([int]$aggregateContract.Candidate -in @(43, 49, 55, 56, 57, 59, 60, 62, 64, 65, 66, 67, 68, 69, 70, 74, 76)) {
                    $preReadinessFileNames = [string[]]@(
                        Get-IrS1GuardedBoundaryFilePaths `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -DirectoryPath $stateDirectory |
                            ForEach-Object { [System.IO.Path]::GetFileName($_) }
                    )
                    [System.Array]::Sort(
                        $preReadinessFileNames,
                        [System.StringComparer]::Ordinal
                    )
                    $preReadinessFileNames
                }
                else {
                    $legacyExpectedFileNames
                }
            )
            foreach ($relativeFilePath in $manifestRelativePaths) {
                $evidencePath = Join-Path $stateDirectory $relativeFilePath
                $evidenceLength = Get-IrS1GuardedBoundaryFileLength `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $evidencePath
                $totalEvidenceBytes += $evidenceLength
                $relativePath = $stateName + "/" + $relativeFilePath
                $fileSha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $evidencePath
                [void]$manifestFragments.Add(
                    '{"path":"' + $relativePath + '","bytes":' +
                    $evidenceLength.ToString(
                        [System.Globalization.CultureInfo]::InvariantCulture
                    ) + ',"sha256":"' + $fileSha256 + '"}'
                )
            }
        }
        $manifestBytes = $utf8.GetBytes(
            "[" + [string]::Join(",", $manifestFragments.ToArray()) + "]"
        )
        if (
            $manifestFragments.Count -ne [int]$aggregateContract.FileCount -or
            $totalEvidenceBytes -ne [long]$aggregateContract.TotalEvidenceBytes -or
            $manifestBytes.Length -ne [int]$aggregateContract.ManifestBytes -or
            (Get-IrS1Sha256 -Bytes $manifestBytes) -cne
                [string]$aggregateContract.ManifestSha256
        ) {
            throw "Candidate $($aggregateContract.Candidate) preserved IR-S1 evidence differs from its recorded exact aggregate."
        }
    }
    if ($preservedStates.Count -ne 922) {
        throw "The combined preserved IR-S1 evidence root count is invalid."
    }
    return ,$preservedStates
}

function Test-IrS1CleanState {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, bool]]$GuardedBoundaryEntries
    )

    $boundaryBase = Join-Path $projectRoot "reports\ir-s1-boundary"
    if (-not [System.IO.Directory]::Exists($boundaryBase)) {
        throw "Candidate 33, Candidate 34, Candidate 43, Candidate 49, Candidate 53, Candidate 55, Candidate 56, Candidate 57, Candidate 59, Candidate 60, Candidate 62, Candidate 64, Candidate 65, Candidate 66, Candidate 67, Candidate 68, Candidate 69, Candidate 70, Candidate 74, and Candidate 76 preserved attempt evidence boundary is required."
    }
    Assert-IrS1GuardedBoundaryEntry `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -Path $boundaryBase `
        -Directory $true
    Assert-IrS1GuardedBoundaryTreeSnapshot `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -RootPath $boundaryBase

    $fullBoundaryBase = [System.IO.Path]::GetFullPath($boundaryBase).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $stateDirectoryList = [System.Collections.Generic.List[string]]::new()
    $boundaryFileList = [System.Collections.Generic.List[string]]::new()
    foreach ($entry in $GuardedBoundaryEntries.GetEnumerator()) {
        $entryPath = [string]$entry.Key
        if (-not [string]::Equals(
            [System.IO.Path]::GetDirectoryName($entryPath),
            $fullBoundaryBase,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            continue
        }
        if ([bool]$entry.Value) {
            [void]$stateDirectoryList.Add($entryPath)
        }
        else {
            [void]$boundaryFileList.Add($entryPath)
        }
    }
    $stateDirectories = [string[]]$stateDirectoryList.ToArray()
    [System.Array]::Sort($stateDirectories, [System.StringComparer]::Ordinal)
    foreach ($stateDirectory in $stateDirectories) {
        Assert-IrS1GuardedBoundaryEntry `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $stateDirectory `
            -Directory $true
    }
    $boundaryFiles = [string[]]$boundaryFileList.ToArray()
    [System.Array]::Sort($boundaryFiles, [System.StringComparer]::Ordinal)
    if ($boundaryFiles.Count -ne 0) {
        throw "IR-S1 boundary root contains an unexpected top-level file."
    }
    $preservedFailureStates = Get-IrS1PreservedFailureStates `
        -BoundaryBase $boundaryBase `
        -StateDirectories $stateDirectories `
        -GuardedBoundaryEntries $GuardedBoundaryEntries
    foreach ($stateDirectory in $stateDirectories) {
        $stateName = [System.IO.Path]::GetFileName($stateDirectory)
        if ($preservedFailureStates.Contains($stateDirectory)) {
            continue
        }
        $terminalPath = Join-Path $stateDirectory "terminal.json"
        $failurePath = Join-Path $stateDirectory "failure.json"
        $evidenceInventoryPath = Join-Path $stateDirectory "evidence-inventory.json"
        $outputManifestPath = Join-Path $stateDirectory "rehearsal-output-manifest.json"
        $fakeCleanupPath = Join-Path $stateDirectory "fake-policy-cleanup.json"
        $processTempCleanupPath = Join-Path $stateDirectory "process-temp-cleanup.json"
        $syntheticCleanupPath = Join-Path $stateDirectory "synthetic-cleanup.json"
        $allEvidencePaths = [string[]]@(
            Get-IrS1GuardedBoundaryFilePaths `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -DirectoryPath $stateDirectory
        )
        $allEvidencePathSet = [System.Collections.Generic.HashSet[string]]::new(
            [System.StringComparer]::OrdinalIgnoreCase
        )
        foreach ($evidencePath in $allEvidencePaths) {
            if (-not $allEvidencePathSet.Add($evidencePath)) {
                throw "IR-S1 retained evidence snapshot contains a duplicate path."
            }
        }
        Assert-IrS1GuardedBoundaryStateSnapshot `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -DirectoryPath $stateDirectory `
            -ExpectedFilePaths $allEvidencePaths
        $hasTerminal = Test-IrS1GuardedBoundaryFilePresent `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $terminalPath
        $hasFailure = Test-IrS1GuardedBoundaryFilePresent `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $failurePath
        if (
            $hasTerminal -eq $hasFailure -or
            -not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $processTempCleanupPath) -or
            -not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $syntheticCleanupPath) -or
            ($hasTerminal -and -not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $fakeCleanupPath)) -or
            ($hasTerminal -and -not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $evidenceInventoryPath)) -or
            ($hasTerminal -and -not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $outputManifestPath))
        ) {
            throw "IR-S1 state is incomplete or lacks cleanup evidence."
        }
        if (
            @(
                $allEvidencePaths |
                    Where-Object { [System.IO.Path]::GetExtension($_) -cne ".json" }
            ).Count -ne 0
        ) {
            throw "IR-S1 state retains an unexpected non-evidence file."
        }
        $totalEvidenceBytes = [long]0
        foreach ($evidencePath in $allEvidencePaths) {
            $evidenceLength = Get-IrS1GuardedBoundaryFileLength `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $evidencePath
            $totalEvidenceBytes += $evidenceLength
            if (
                $evidencePath.Length -gt 228 -or
                $evidencePath.Length -gt 240 -or
                $evidenceLength -gt 65536
            ) {
                throw "IR-S1 evidence exceeds its frozen path or record capacity."
            }
        }
        if (
            $stateDirectory.Length -gt 184 -or
            $allEvidencePaths.Count -gt 56 -or
            $allEvidencePaths.Count -gt 60 -or
            $totalEvidenceBytes -gt 8388608
        ) {
            throw "IR-S1 final evidence root exceeds its frozen capacity."
        }

        $requestPath = Join-Path $stateDirectory "request.json"
        $authorizationPath = Join-Path $stateDirectory "authorization.json"
        $recordContractsPath = Join-Path $stateDirectory "record-contracts.json"
        $candidateIdentitiesPath = Join-Path $stateDirectory "candidate-identities.json"
        foreach (
            $requiredPath in @(
                $requestPath,
                $authorizationPath,
                $recordContractsPath,
                $candidateIdentitiesPath
            )
        ) {
            if (-not (Test-IrS1GuardedBoundaryFilePresent `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $requiredPath)) {
                throw "IR-S1 state lacks required authorization or contract evidence."
            }
        }

        $request = Read-IrS1GuardedBoundaryText `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $requestPath |
                ConvertFrom-Json
        $authorization = $request.authorization
        $payload = $authorization.authorization_payload
        $scenario = [string]$payload.scenario
        $authorizationId = [string]$payload.authorization_id
        $authorizationPayloadSha256 = Get-IrS1CanonicalSha256 -Value $payload
        $authorizationEnvelopeSha256 = Get-IrS1CanonicalSha256 -Value $authorization
        Assert-IrS1ExactProperties -Value $payload -Expected @(
            "authorization_id",
            "broker_relative_path",
            "capacity_contract_sha256",
            "child_identity_scheme",
            "command_descriptor_schema",
            "command_deadline_duration_milliseconds",
            "command_deadline_policy",
            "command_maximum_duration_milliseconds",
            "coordinator_relative_path",
            "deadline_transition_permit_schema",
            "first_command_readiness_timeout_milliseconds",
            "governing_identities",
            "governing_identity_count",
            "governing_identity_manifest_sha256",
            "mode",
            "job_reconciliation_timeout_milliseconds",
            "policy_backend",
            "proof_class",
            "record_contract_count",
            "record_contract_manifest_sha256",
            "record_contract_schema",
            "record_max_bytes",
            "scenario",
            "schema"
        ) -Label "authorization payload"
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
        $shortFixtureDeadlineRegistryBytes = ConvertTo-CanonicalBytes -Value @(
            $shortFixtureDeadlineScenarios | Sort-Object
        )
        $transitionFixtureDeadlineRegistryBytes = ConvertTo-CanonicalBytes -Value @(
            $transitionFixtureDeadlineScenarios | Sort-Object
        )
        if (
            $shortFixtureDeadlineRegistryBytes.Length -ne 118 -or
            (Get-IrS1Sha256 -Bytes $shortFixtureDeadlineRegistryBytes) -cne
                "3FE47A16E98B80D71BA6C411E9E047ED0FD9FC83281AC41C87282548492AB9CB" -or
            $transitionFixtureDeadlineRegistryBytes.Length -ne 135 -or
            (Get-IrS1Sha256 -Bytes $transitionFixtureDeadlineRegistryBytes) -cne
                "268B5A944654103A3FFCA3D9BCA466C55F79828A8E2B6F4D71665933F9C6EC55"
        ) { throw "IR-S1 fixture deadline registry identity is invalid." }
        $isTransitionFixtureDeadline = $scenario -cin $transitionFixtureDeadlineScenarios
        $isShortFixtureDeadline = (
            $scenario -cin $shortFixtureDeadlineScenarios -or
            $isTransitionFixtureDeadline
        )
        $expectedCommandDeadlineDurationMilliseconds = if (
            $scenario -ceq "batch_flush_deadline_crossing"
        ) {
            6000
        }
        elseif ($isTransitionFixtureDeadline) {
            9000
        }
        elseif ($isShortFixtureDeadline) {
            2500
        }
        else {
            10000
        }
        $expectedCommandDeadlinePolicy = if ($isShortFixtureDeadline) {
            "AUTHORIZED_SHORTER_FIXTURE"
        }
        else {
            "UNIVERSAL_MAXIMUM"
        }
        $expectedCapacityContract = Get-IrS1ExpectedCapacityContract
        $expectedCapacityContractSha256 = Get-IrS1CanonicalSha256 `
            -Value $expectedCapacityContract
        if (
            $request.schema -cne "mrie.ir_s1_boundary_tool_request.v1" -or
            $authorization.schema -cne "mrie.ir_s1_host_boundary_authorization.v1" -or
            $payload.schema -cne "mrie.ir_s1_host_boundary_authorization_payload.v7" -or
            $payload.capacity_contract_sha256 -isnot [string] -or
            $payload.capacity_contract_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
            $payload.capacity_contract_sha256 -cne $expectedCapacityContractSha256 -or
            $payload.child_identity_scheme -cne "PID_AND_PROCESS_CREATION_FILETIME_UTC" -or
            $payload.command_descriptor_schema -cne "mrie.ir_s1_command_descriptor.v1" -or
            $payload.deadline_transition_permit_schema -cne "mrie.ir_s1_deadline_transition_permit.v2" -or
            $payload.first_command_readiness_timeout_milliseconds -ne 8000 -or
            $payload.job_reconciliation_timeout_milliseconds -ne 5000 -or
            $payload.mode -cne "REHEARSE_TOOL" -or
            $payload.policy_backend -cne "PROJECT_LOCAL_FAKE" -or
            $payload.proof_class -cne "SYNTHETIC_ORCHESTRATION_ONLY" -or
            $payload.broker_relative_path -cne "scripts/ir_r1_no_egress_broker.ps1" -or
            $payload.coordinator_relative_path -cne "scripts/invoke_ir_r1_offline_verification.ps1" -or
            $payload.command_maximum_duration_milliseconds -ne 10000 -or
            $payload.command_deadline_duration_milliseconds -ne $expectedCommandDeadlineDurationMilliseconds -or
            $payload.command_deadline_policy -cne $expectedCommandDeadlinePolicy -or
            $payload.record_contract_count -ne 41 -or
            $payload.record_contract_schema -cne "mrie.ir_s1_record_contract_manifest.v3" -or
            $payload.record_max_bytes -ne 65536 -or
            $authorization.authorization_payload_sha256 -cne $authorizationPayloadSha256 -or
            $request.authorization_envelope_sha256 -cne $authorizationEnvelopeSha256 -or
            $stateName -cne "$authorizationId-$($authorizationPayloadSha256.ToLowerInvariant())"
        ) {
            throw "IR-S1 authorization payload v7 or state-root binding is invalid."
        }

        $authorizationFileSha256 = Get-IrS1GuardedBoundaryFileSha256 `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $authorizationPath
        if ($scenario -ceq "authorization_file_mismatch") {
            if ($authorizationFileSha256 -ceq $authorizationEnvelopeSha256) {
                throw "IR-S1 authorization mismatch fixture did not remain mismatched."
            }
        }
        elseif ($authorizationFileSha256 -cne $authorizationEnvelopeSha256) {
            throw "IR-S1 authorization file differs from the request-bound envelope."
        }

        $recordContracts = Read-IrS1GuardedBoundaryText `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $recordContractsPath |
                ConvertFrom-Json
        $contractRecords = @($recordContracts.records)
        $expandedRecordContractBytes = ConvertTo-CanonicalBytes -Value $recordContracts
        if (
            $recordContracts.schema -cne "mrie.ir_s1_record_contract_manifest.v3" -or
            $contractRecords.Count -ne 41 -or
            @($contractRecords.name_template | Sort-Object -Unique).Count -ne 41 -or
            $expandedRecordContractBytes.Length -ne 10857 -or
            (Get-IrS1Sha256 -Bytes $expandedRecordContractBytes) -cne
        "A5E09793ACEC6BB0C9D3E2F0F34A0813E90D28633FF5FF61591B714C08ADE800" -or
            $payload.record_contract_manifest_sha256 -cne (
                Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $recordContractsPath
            )
        ) {
            throw "IR-S1 record-contract manifest is not the exact 41-record contract."
        }
        $requiredContractSpecifications = @(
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
        if ($requiredContractSpecifications.Count -ne 41) {
            throw "IR-S1 security gate does not encode the exact 41-record contract."
        }
        $compactRecordContractBytes = ConvertTo-CanonicalBytes -Value @(
            $requiredContractSpecifications
        )
        if (
            $compactRecordContractBytes.Length -ne 5086 -or
            (Get-IrS1Sha256 -Bytes $compactRecordContractBytes) -cne
        "0F5078AFE82AC62BE9722E7B8D944AC78C62FF976F40AC3E8435E3BEBFA32F2A"
        ) {
        throw "IR-S1 compact current record-contract registry identity is invalid."
        }
        foreach ($requiredContract in $requiredContractSpecifications) {
            $requiredNameTemplate = [string]$requiredContract[0]
            $requiredPublicationStage = if ($requiredNameTemplate -ceq "evidence-inventory.json") {
                "INVENTORY_SEALED"
            }
            elseif ($requiredNameTemplate -ceq "terminal.json") {
                "TERMINAL_WRITTEN"
            }
            elseif ($requiredNameTemplate -ceq "rehearsal-output-manifest.json") {
                "OUTPUT_WRITTEN"
            }
            else { "PRE_INVENTORY" }
            $requiredMaxCount = if (
                $requiredNameTemplate -ceq "continuous-revalidation-batch-{batch4}.json"
            ) {
                4
            }
            elseif ($requiredNameTemplate.Contains("{ordinal4}")) {
                2
            }
            else { 1 }
            $matchingContracts = @(
                $contractRecords | Where-Object {
                    $_.name_template -ceq $requiredNameTemplate -and
                    $_.schema -ceq [string]$requiredContract[1] -and
                    $_.writer -ceq [string]$requiredContract[2] -and
                    $_.transition -ceq [string]$requiredContract[3] -and
                    $_.max_bytes -eq 65536 -and
                    $_.max_count -eq $requiredMaxCount -and
                    $_.publication_stage -ceq $requiredPublicationStage -and
                    $_.inventory_member -eq ($requiredPublicationStage -ceq "PRE_INVENTORY")
                }
            )
            if ($matchingContracts.Count -ne 1) {
                throw "IR-S1 record-contract manifest lacks a required current contract."
            }
        }

        $candidateIdentities = Read-IrS1GuardedBoundaryText `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $candidateIdentitiesPath |
                ConvertFrom-Json
        Assert-IrS1AuthorizationBinding -Record $candidateIdentities -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
        $expectedIdentityRoles = @(
            "ADR_0012",
            "ADVERSARIAL_TEST",
            "BASE_CONFIGURATION",
            "BROKER",
            "COORDINATOR",
            "CURRENT_PHASE",
            "DEPENDENCY_LOCK",
            "DOCTOR",
            "GATE",
            "LAUNCHER_CONTROLLER",
            "LAUNCHER_PYTHON",
            "OPERATING_MODEL",
            "PROJECT_CONFIGURATION",
            "PROJECT_PYTHON_RUNTIME",
            "RUNTIME_TRUST_BOUNDARY",
            "SECURITY_GATE",
            "SOURCE_CONFIGURATION",
            "SOURCE_MAPPING_DOCUMENT",
            "SYNTHETIC_GATE_TEST",
            "TEST_CLI",
            "TEST_DOCTOR",
            "WINDOWS_POWERSHELL_RUNTIME"
        )
        $payloadIdentities = @($payload.governing_identities)
        $candidateIdentityRecords = @($candidateIdentities.governing_identities)
        $identityRoles = @($payloadIdentities | ForEach-Object { [string]$_.role })
        $identityRoleDifference = @(
            Compare-Object -CaseSensitive -ReferenceObject $expectedIdentityRoles -DifferenceObject $identityRoles -SyncWindow 0
        )
        if (
            $candidateIdentities.schema -cne "mrie.ir_s1_candidate_identities.v2" -or
            $payload.governing_identity_count -ne 22 -or
            $candidateIdentities.governing_identity_count -ne 22 -or
            $payloadIdentities.Count -ne 22 -or
            $candidateIdentityRecords.Count -ne 22 -or
            $identityRoleDifference.Count -ne 0 -or
            (ConvertTo-Json -InputObject $candidateIdentityRecords -Compress -Depth 12) -cne (
                ConvertTo-Json -InputObject $payloadIdentities -Compress -Depth 12
            )
        ) {
            throw "IR-S1 governing identity inventory is not the exact 22-record manifest."
        }
        $identityManifest = [ordered]@{
            identities = $payloadIdentities
            schema = "mrie.ir_s1_governing_identity_manifest.v1"
        }
        $identityManifestSha256 = Get-IrS1CanonicalSha256 -Value $identityManifest
        if ($payload.governing_identity_manifest_sha256 -cne $identityManifestSha256) {
            throw "IR-S1 authorization payload is not bound to the governing identity manifest."
        }
        if ($scenario -ceq "identity_manifest_mismatch") {
            if (
                $candidateIdentities.governing_identity_manifest_sha256 -cne ("0" * 64) -or
                $candidateIdentities.governing_identity_manifest_sha256 -ceq $identityManifestSha256
            ) {
                throw "IR-S1 identity-manifest mismatch fixture did not remain mismatched."
            }
        }
        elseif ($candidateIdentities.governing_identity_manifest_sha256 -cne $identityManifestSha256) {
            throw "IR-S1 candidate identities are not bound to their exact manifest."
        }
        foreach ($identity in $payloadIdentities) {
            $identityPath = [System.IO.Path]::GetFullPath([string]$identity.canonical_path)
            $normalizedIdentityPath = $identityPath.Replace("\", "/")
            $projectPrefix = $projectRoot.TrimEnd("\") + "\"
            $windowsPrefix = $env:SystemRoot.TrimEnd("\") + "\"
            if (
                $normalizedIdentityPath -cne [string]$identity.canonical_path -or
                -not [System.IO.File]::Exists($identityPath) -or
                (
                    $identity.path_scope -ceq "PROJECT_ROOT" -and
                    -not $identityPath.StartsWith(
                        $projectPrefix,
                        [System.StringComparison]::OrdinalIgnoreCase
                    )
                ) -or
                (
                    $identity.path_scope -ceq "WINDOWS_ROOT" -and
                    -not $identityPath.StartsWith(
                        $windowsPrefix,
                        [System.StringComparison]::OrdinalIgnoreCase
                    )
                ) -or
                $identity.path_scope -cnotin @("PROJECT_ROOT", "WINDOWS_ROOT") -or
                (Get-Item -LiteralPath $identityPath).Length -ne [long]$identity.byte_count -or
                (Get-FileHash -LiteralPath $identityPath -Algorithm SHA256).Hash.ToUpperInvariant() -cne [string]$identity.sha256
            ) {
                throw "IR-S1 governing identity differs from its exact path, byte count, or SHA-256."
            }
        }

        $uncontractedArtifactSeen = $false
        foreach ($jsonPath in @($allEvidencePaths | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $jsonBytes = Read-IrS1GuardedBoundaryBytes `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $jsonPath
            if (
                $jsonBytes.Length -eq 0 -or
                $jsonBytes.Length -gt 65536 -or
                ($jsonBytes.Length -ge 3 -and $jsonBytes[0] -eq 239 -and $jsonBytes[1] -eq 187 -and $jsonBytes[2] -eq 191) -or
                $jsonBytes[$jsonBytes.Length - 1] -in @(10, 13)
            ) {
                throw "IR-S1 evidence violates the bounded canonical-byte contract."
            }
            $jsonName = [System.IO.Path]::GetFileName($jsonPath)
            $record = [System.Text.Encoding]::UTF8.GetString($jsonBytes) | ConvertFrom-Json
            $canonicalJsonBytes = ConvertTo-CanonicalBytes -Value $record
            if ($canonicalJsonBytes.Length -ne $jsonBytes.Length) {
                throw "IR-S1 evidence is not exact canonical JSON v1."
            }
            for ($canonicalIndex = 0; $canonicalIndex -lt $jsonBytes.Length; $canonicalIndex++) {
                if ($canonicalJsonBytes[$canonicalIndex] -ne $jsonBytes[$canonicalIndex]) {
                    throw "IR-S1 evidence is not exact canonical JSON v1."
                }
            }
            $contractMatches = @()
            foreach ($contract in $contractRecords) {
                $contractPattern = "^" + [regex]::Escape([string]$contract.name_template).Replace(
                    "\{ordinal4}",
                    "[0-9]{4}"
                ).Replace(
                    "\{batch4}",
                    "[0-9]{4}"
                ) + "$"
                if ($jsonName -cmatch $contractPattern) {
                    $contractMatches += $contract
                }
            }
            if (
                $contractMatches.Count -eq 0 -and
                $scenario -ceq "unexpected_evidence_artifact" -and
                $jsonName -ceq "uncontracted-safe-name.json" -and
                $record.schema -ceq "mrie.ir_s1_uncontracted_fixture.v1"
            ) {
                $uncontractedArtifactSeen = $true
                continue
            }
            if ($contractMatches.Count -ne 1 -or $record.schema -cne [string]$contractMatches[0].schema) {
                throw "IR-S1 evidence does not match exactly one current record contract."
            }
        }
        if (
            ($scenario -ceq "unexpected_evidence_artifact") -ne $uncontractedArtifactSeen
        ) {
            throw "IR-S1 unexpected-evidence regression fixture is inconsistent."
        }

        $authorizationBoundPatterns = @(
            "barrier-ready.json",
            "broker-cleanup-ready.json",
            "broker-started.json",
            "candidate-identities.json",
            "cleanup-refused-active-job.json",
            "command-complete-*.json",
            "command-deadline-*.json",
            "command-output-*.json",
            "command-timeout-observed-*.json",
            "drift-injection-*.json",
            "evidence-inventory.json",
            "failure.json",
            "fake-policy-cleanup.json",
            "lease-consumed-*.json",
            "mutate-then-throw-observed.json",
            "monitor-overrun-observed-*.json",
            "mutation-intent.json",
            "prestart-revalidation-*.json",
            "policy-tamper-observed.json",
            "process-temp-cleanup.json",
            "rehearsal-output-manifest.json",
            "rule-disposition-ipv4.json",
            "rule-disposition-ipv6.json",
            "rule-final-success-ipv4.json",
            "rule-final-success-ipv6.json",
            "start-lease-*.json",
            "synthetic-cleanup.json",
            "terminal.json",
            "uncontracted-safe-name.json"
        )
        $boundPaths = @{}
        foreach ($boundPattern in $authorizationBoundPatterns) {
            foreach ($boundPath in @($allEvidencePaths | Where-Object {
                [System.IO.Path]::GetFileName($_) -like $boundPattern
            })) {
                if ($boundPaths.ContainsKey($boundPath)) {
                    continue
                }
                $boundPaths[$boundPath] = $true
                $boundRecord = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $boundPath |
                        ConvertFrom-Json
                Assert-IrS1AuthorizationBinding -Record $boundRecord -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            }
        }

        $cleanupRefusalPath = Join-Path $stateDirectory "cleanup-refused-active-job.json"
        $cleanupRefusalPresent = $allEvidencePathSet.Contains($cleanupRefusalPath)
        if (($scenario -ceq "cleanup_while_active") -ne $cleanupRefusalPresent) {
            throw "IR-S1 active-cleanup refusal evidence cardinality is invalid."
        }
        if ($cleanupRefusalPresent) {
            $cleanupRefusal = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $cleanupRefusalPath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $cleanupRefusal -Expected @(
                "active_processes",
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "cleanup_entered",
                "reason",
                "schema"
            ) -Label "active-cleanup refusal"
            Assert-IrS1AuthorizationBinding -Record $cleanupRefusal -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            if (
                (
                    $cleanupRefusal.active_processes -isnot [int] -and
                    $cleanupRefusal.active_processes -isnot [long]
                ) -or
                [long]$cleanupRefusal.active_processes -le 0 -or
                $cleanupRefusal.cleanup_entered -ne $false -or
                [string]$cleanupRefusal.reason -cne "ACTIVE_PROCESS_PRESENT" -or
                [string]$cleanupRefusal.schema -cne "mrie.ir_s1_cleanup_refusal.v1"
            ) {
                throw "IR-S1 active-cleanup refusal evidence is invalid."
            }
        }

        $deadlinePaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like "command-deadline-*.json"
                } |
                Sort-Object
        )
        $childReadyPaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like "child-ready-*.json"
                } |
                Sort-Object
        )
        if ($deadlinePaths.Count -ne $childReadyPaths.Count) {
            throw "IR-S1 does not have exactly one universal deadline per command."
        }
        $deadlineRecords = @{}
        for ($deadlineIndex = 0; $deadlineIndex -lt $deadlinePaths.Count; $deadlineIndex++) {
            $commandOrdinal = $deadlineIndex + 1
            $commandSuffix = $commandOrdinal.ToString("0000")
            if (
                [System.IO.Path]::GetFileName($deadlinePaths[$deadlineIndex]) -cne
                    "command-deadline-$commandSuffix.json" -or
                [System.IO.Path]::GetFileName($childReadyPaths[$deadlineIndex]) -cne
                    "child-ready-$commandSuffix.json"
            ) {
                throw "IR-S1 command-deadline ordinals do not match the command inventory."
            }
            $childReadyPath = $childReadyPaths[$deadlineIndex]
            $childReady = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $childReadyPath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $childReady -Expected @(
                "authorization_payload_sha256",
                "command_descriptor",
                "command_descriptor_sha256",
                "command_ordinal",
                "job_membership_verified",
                "process_creation_filetime_utc",
                "process_id",
                "process_image_path",
                "schema",
                "sole_job_member_verified",
                "suspended",
                "suspended_state_verified"
            ) -Label "suspended child"
            $commandDescriptor = $childReady.command_descriptor
            Assert-IrS1ExactProperties -Value $commandDescriptor -Expected @(
                "arguments",
                "authorization_payload_sha256",
                "command_ordinal",
                "command_profile_id",
                "creation_flags",
                "environment",
                "executable_governing_identity_sha256",
                "executable_path",
                "job_name",
                "scenario",
                "schema",
                "working_directory"
            ) -Label "command descriptor"
            $commandDescriptorSha256 = Get-IrS1CanonicalSha256 -Value $commandDescriptor
            $childReadySha256 = Get-IrS1GuardedBoundaryFileSha256 `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $childReadyPath
            $expectedCommandBindingSha256 = Get-IrS1CanonicalSha256 -Value ([ordered]@{
                authorization_payload_sha256 = $authorizationPayloadSha256
                child_process_creation_filetime_utc = [string]$childReady.process_creation_filetime_utc
                child_process_id = [int]$childReady.process_id
                child_process_image_path = [string]$childReady.process_image_path
                child_ready_sha256 = $childReadySha256
                command_descriptor_sha256 = $commandDescriptorSha256
                command_ordinal = $commandOrdinal
                job_name = [string]$commandDescriptor.job_name
                scenario = $scenario
            })
            if (
                $childReady.schema -cne "mrie.ir_s1_suspended_child.v2" -or
                $childReady.authorization_payload_sha256 -cne $authorizationPayloadSha256 -or
                $childReady.command_ordinal -ne $commandOrdinal -or
                $childReady.command_descriptor_sha256 -cne $commandDescriptorSha256 -or
                $childReady.job_membership_verified -ne $true -or
                $childReady.sole_job_member_verified -ne $true -or
                $childReady.suspended -ne $true -or
                $childReady.suspended_state_verified -ne $true -or
                $commandDescriptor.schema -cne "mrie.ir_s1_command_descriptor.v1" -or
                $commandDescriptor.authorization_payload_sha256 -cne $authorizationPayloadSha256 -or
                $commandDescriptor.command_ordinal -ne $commandOrdinal -or
                $commandDescriptor.scenario -cne $scenario -or
                $commandDescriptor.working_directory -cne $projectRoot -or
                $commandDescriptor.creation_flags -ne 134218756
            ) {
                throw "IR-S1 suspended-child command binding is invalid."
            }
            $deadline = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $deadlinePaths[$deadlineIndex] |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $deadline -Expected @(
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
                "command_descriptor_sha256",
                "command_maximum_duration_milliseconds",
                "command_ordinal",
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
            Assert-IrS1AuthorizationBinding -Record $deadline -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $deadlineIssuedTicks = [long]$deadline.issued_monotonic_ticks
            $deadlineDurationTicks = [long]$deadline.duration_ticks
            $deadlineMonotonicTicks = [long]$deadline.deadline_monotonic_ticks
            $deadlineFrequency = [long]$deadline.monotonic_frequency
            $expectedDurationTicks = [long][System.Math]::Ceiling(
                ([decimal]$deadlineFrequency * [decimal]$expectedCommandDeadlineDurationMilliseconds) /
                    [decimal]1000
            )
            if (
                $deadline.schema -cne "mrie.ir_s1_command_deadline.v5" -or
                $deadline.capacity_contract_sha256 -cne $payload.capacity_contract_sha256 -or
                $deadline.child_process_creation_filetime_utc -cne $childReady.process_creation_filetime_utc -or
                $deadline.child_process_id -ne $childReady.process_id -or
                $deadline.child_process_image_path -cne $childReady.process_image_path -or
                $deadline.child_ready_sha256 -cne $childReadySha256 -or
                $deadline.command_binding_sha256 -cne $expectedCommandBindingSha256 -or
                $deadline.command_descriptor_sha256 -cne $commandDescriptorSha256 -or
                $deadline.scenario -cne $scenario -or
                $deadline.command_ordinal -ne $commandOrdinal -or
                $deadline.command_deadline_duration_milliseconds -ne
                    $expectedCommandDeadlineDurationMilliseconds -or
                $deadline.command_deadline_policy -cne $expectedCommandDeadlinePolicy -or
                $deadline.command_maximum_duration_milliseconds -ne 10000 -or
                $deadlineIssuedTicks -le 0 -or
                $deadlineFrequency -le 0 -or
                $deadlineDurationTicks -ne $expectedDurationTicks -or
                $deadlineFrequency -ne
                    [long]$expectedCapacityContract.monotonic_frequency -or
                $deadlineMonotonicTicks -ne ($deadlineIssuedTicks + $deadlineDurationTicks) -or
                $deadlineMonotonicTicks -le $deadlineIssuedTicks
            ) {
                throw "IR-S1 universal command-deadline v5 evidence is invalid."
            }
            if ($commandOrdinal -eq 1) {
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
                ) { throw "IR-S1 first command deadline has predecessor evidence." }
            }
            else {
                $predecessorOrdinal = $commandOrdinal - 1
                $predecessorSuffix = $predecessorOrdinal.ToString("0000")
                if (-not $deadlineRecords.ContainsKey($predecessorSuffix)) {
                    throw "IR-S1 next command deadline lacks its predecessor deadline."
                }
                $predecessorDeadline = $deadlineRecords[$predecessorSuffix]
                $predecessorLeasePath = Join-Path $stateDirectory "start-lease-$predecessorSuffix.json"
                $predecessorConsumedPath = Join-Path $stateDirectory "lease-consumed-$predecessorSuffix.json"
                $predecessorOutputPath = Join-Path $stateDirectory "command-output-$predecessorSuffix.json"
                $predecessorCompletePath = Join-Path $stateDirectory "command-complete-$predecessorSuffix.json"
                $predecessorLeaseSha256 = Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $predecessorLeasePath
                $predecessorConsumedSha256 = Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $predecessorConsumedPath
                $predecessorOutputSha256 = Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $predecessorOutputPath
                $predecessorCompleteSha256 = Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $predecessorCompletePath
                $expectedPredecessorTransitionBinding = Get-IrS1CanonicalSha256 -Value ([ordered]@{
                    child_process_creation_filetime_utc = [string]$predecessorDeadline.Record.child_process_creation_filetime_utc
                    child_process_id = [int]$predecessorDeadline.Record.child_process_id
                    child_process_image_path = [string]$predecessorDeadline.Record.child_process_image_path
                    child_ready_sha256 = [string]$predecessorDeadline.Record.child_ready_sha256
                    command_complete_sha256 = $predecessorCompleteSha256
                    command_binding_sha256 = [string]$predecessorDeadline.Record.command_binding_sha256
                    command_descriptor_sha256 = [string]$predecessorDeadline.Record.command_descriptor_sha256
                    command_output_sha256 = $predecessorOutputSha256
                    command_ordinal = $predecessorOrdinal
                    deadline_sha256 = [string]$predecessorDeadline.Sha256
                    gate_sequence = [int]$deadline.predecessor_gate_sequence
                    lease_binding_state = "CONSUMED"
                    lease_consumed_sha256 = $predecessorConsumedSha256
                    lease_sha256 = $predecessorLeaseSha256
                    next_command_binding_sha256 = [string]$deadline.command_binding_sha256
                    stage = "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE"
                    transition = "ISSUE_NEXT_COMMAND_DEADLINE"
                })
                if (
                    $deadline.predecessor_command_ordinal -ne $predecessorOrdinal -or
                    [long]$deadline.predecessor_checked_monotonic_ticks -le 0 -or
                    [long]$deadline.predecessor_checked_monotonic_ticks -ge $deadlineIssuedTicks -or
                    $deadline.predecessor_gate_sequence -le 0 -or
                    $deadline.predecessor_command_deadline_sha256 -cne [string]$predecessorDeadline.Sha256 -or
                    $deadline.predecessor_start_lease_sha256 -cne $predecessorLeaseSha256 -or
                    $deadline.predecessor_lease_consumed_sha256 -cne $predecessorConsumedSha256 -or
                    $deadline.predecessor_command_output_sha256 -cne $predecessorOutputSha256 -or
                    $deadline.predecessor_command_complete_sha256 -cne $predecessorCompleteSha256 -or
                    $deadline.predecessor_transition_binding_sha256 -cne
                        $expectedPredecessorTransitionBinding
                ) { throw "IR-S1 next command deadline predecessor chain is invalid." }
            }
            $deadlineRecords[$commandSuffix] = [pscustomobject]@{
                Record = $deadline
                Sha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $deadlinePaths[$deadlineIndex]
            }
        }

        $leasePaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like "start-lease-*.json"
                } |
                Sort-Object
        )
        foreach ($leasePath in $leasePaths) {
            $leaseName = [System.IO.Path]::GetFileName($leasePath)
            if ($leaseName -cnotmatch '^start-lease-([0-9]{4})\.json$') {
                throw "IR-S1 start-lease filename is invalid."
            }
            $leaseSuffix = [string]$Matches[1]
            if (-not $deadlineRecords.ContainsKey($leaseSuffix)) {
                throw "IR-S1 start lease is not bound to a universal command deadline."
            }
            $leaseDeadline = $deadlineRecords[$leaseSuffix]
            $lease = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $leasePath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $lease -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "command_deadline_duration_milliseconds",
                "command_deadline_monotonic_ticks",
                "command_deadline_policy",
                "command_deadline_sha256",
                "command_binding_sha256",
                "command_descriptor_sha256",
                "command_maximum_duration_milliseconds",
                "command_ordinal",
                "expires_monotonic_ticks",
                "expected_fake_backend_sha256",
                "issued_monotonic_ticks",
                "job_name",
                "lease_nonce",
                "monotonic_frequency",
                "observed_fake_backend_sha256",
                "prestart_revalidation_sha256",
                "child_ready_sha256",
                "process_creation_filetime_utc",
                "process_id",
                "process_image_path",
                "revalidation_sequence",
                "rule_filter_fingerprint_sha256",
                "schema",
                "sequence",
                "service_profile_fingerprint_sha256"
            ) -Label "start lease"
            Assert-IrS1AuthorizationBinding -Record $lease -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            if (
                $lease.schema -cne "mrie.ir_s1_start_lease.v3" -or
                $lease.command_ordinal -ne [int]$leaseSuffix -or
                $lease.command_deadline_sha256 -cne [string]$leaseDeadline.Sha256 -or
                $lease.command_deadline_monotonic_ticks -cne
                    [string]$leaseDeadline.Record.deadline_monotonic_ticks -or
                $lease.command_deadline_duration_milliseconds -ne
                    $leaseDeadline.Record.command_deadline_duration_milliseconds -or
                $lease.command_deadline_policy -cne $leaseDeadline.Record.command_deadline_policy -or
                $lease.command_binding_sha256 -cne $leaseDeadline.Record.command_binding_sha256 -or
                $lease.command_descriptor_sha256 -cne $leaseDeadline.Record.command_descriptor_sha256 -or
                $lease.child_ready_sha256 -cne $leaseDeadline.Record.child_ready_sha256 -or
                $lease.process_id -ne $leaseDeadline.Record.child_process_id -or
                $lease.process_creation_filetime_utc -cne $leaseDeadline.Record.child_process_creation_filetime_utc -or
                $lease.process_image_path -cne $leaseDeadline.Record.child_process_image_path -or
                $lease.command_maximum_duration_milliseconds -ne
                    $leaseDeadline.Record.command_maximum_duration_milliseconds -or
                [long]$lease.issued_monotonic_ticks -le 0 -or
                [long]$lease.monotonic_frequency -le 0
            ) {
                throw "IR-S1 start-lease v3 is not bound to its exact command deadline."
            }
        }

        $continuousPaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like
                        "continuous-revalidation-batch-*.json"
                } |
                Sort-Object
        )
        if ($continuousPaths.Count -gt 4) {
            throw "IR-S1 continuous-revalidation batch capacity was exceeded."
        }
        $priorBatchSequence = 0
        $priorBatchSha256 = ("0" * 64)
        $totalContinuousSamples = 0
        $perCommandBatchCounts = @{}
        $perCommandSampleCounts = @{}
        $priorContinuousCommandOrdinal = 0
        $capacityFixtureExpectedBatchSampleCounts = @(19, 1, 19, 1)
        $capacityFixtureExpectedBatchCommandOrdinals = @(1, 1, 2, 2)
        $expectedMaximumBatchesPerCommand = if (
            $scenario -ceq "fast_schedule_capacity_boundary"
        ) { 2 } else { 1 }
        for ($continuousIndex = 0; $continuousIndex -lt $continuousPaths.Count; $continuousIndex++) {
            $batchSequence = $continuousIndex + 1
            $continuous = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $continuousPaths[$continuousIndex] |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $continuous -Expected @(
                "admission_state",
                "authorization_payload_sha256",
                "batch_sha256",
                "capacity_contract_sha256",
                "command_batch_sequence",
                "command_deadline_monotonic_ticks",
                "command_deadline_sha256",
                "command_ordinal",
                "first_global_cadence_sequence",
                "global_batch_sequence",
                "last_global_cadence_sequence",
                "previous_batch_sequence",
                "previous_batch_sha256",
                "sample_count",
                "samples",
                "schema"
            ) -Label "continuous revalidation batch"
            $commandSuffix = ([int]$continuous.command_ordinal).ToString("0000")
            $commandKey = [string]$continuous.command_ordinal
            $commandBatchCount = if ($perCommandBatchCounts.ContainsKey($commandKey)) {
                [int]$perCommandBatchCounts[$commandKey] + 1
            }
            else { 1 }
            $priorCommandSampleCount = if ($perCommandSampleCounts.ContainsKey($commandKey)) {
                [int]$perCommandSampleCounts[$commandKey]
            }
            else { 0 }
            $commandSampleTotal = $priorCommandSampleCount + [int]$continuous.sample_count
            $batchPayload = [ordered]@{
                authorization_payload_sha256 = [string]$continuous.authorization_payload_sha256
                capacity_contract_sha256 = [string]$continuous.capacity_contract_sha256
                command_batch_sequence = [int]$continuous.command_batch_sequence
                command_deadline_monotonic_ticks = [string]$continuous.command_deadline_monotonic_ticks
                command_deadline_sha256 = [string]$continuous.command_deadline_sha256
                command_ordinal = [int]$continuous.command_ordinal
                first_global_cadence_sequence = [int]$continuous.first_global_cadence_sequence
                global_batch_sequence = [int]$continuous.global_batch_sequence
                last_global_cadence_sequence = [int]$continuous.last_global_cadence_sequence
                previous_batch_sequence = [int]$continuous.previous_batch_sequence
                previous_batch_sha256 = [string]$continuous.previous_batch_sha256
                sample_count = [int]$continuous.sample_count
                samples = @($continuous.samples)
            }
            $expectedFirstSampleSequence = $totalContinuousSamples + 1
            $sampleIndex = 0
            foreach ($sample in @($continuous.samples)) {
                $sampleIndex += 1
                $expectedGlobalSampleSequence = $totalContinuousSamples + $sampleIndex
                Assert-IrS1ExactProperties -Value $sample -Expected @(
                    "admitted_monotonic_ticks",
                    "cadence_milliseconds",
                    "cadence_sequence",
                    "cadence_ticks",
                    "classification",
                    "command_ordinal",
                    "command_sample_count",
                    "drift_component",
                    "evidence_basis",
                    "expected_backend_sha256",
                    "expected_filters_sha256",
                    "expected_profiles_sha256",
                    "expected_rule_filter_fingerprint_sha256",
                    "expected_rules_sha256",
                    "expected_service_profile_fingerprint_sha256",
                    "expected_services_sha256",
                    "observed_backend_sha256",
                    "observed_filters_sha256",
                    "observed_monotonic_ticks",
                    "observed_profiles_sha256",
                    "observed_rule_filter_fingerprint_sha256",
                    "observed_rules_sha256",
                    "observed_service_profile_fingerprint_sha256",
                    "observed_services_sha256",
                    "previous_observed_monotonic_ticks",
                    "scheduled_monotonic_ticks",
                    "state"
                ) -Label "continuous revalidation sample"
                if (
                    $sample.cadence_sequence -ne $expectedGlobalSampleSequence -or
                    $sample.command_ordinal -ne [int]$continuous.command_ordinal -or
                    $sample.command_sample_count -ne
                        ($priorCommandSampleCount + $sampleIndex) -or
                    $sample.evidence_basis -cne $(if (
                        $scenario -ceq "fast_schedule_capacity_boundary"
                    ) { "SYNTHETIC_CAPACITY_BOUNDARY" } else { "ACTUAL_MONOTONIC_REVALIDATION" }) -or
                    [long]$sample.observed_monotonic_ticks -le 0 -or
                    [long]$sample.admitted_monotonic_ticks -le 0 -or
                    [long]$sample.admitted_monotonic_ticks -ge
                        [long]$continuous.command_deadline_monotonic_ticks -or
                    [System.Text.Encoding]::UTF8.GetByteCount(
                        (ConvertTo-Json -InputObject $sample -Compress -Depth 12)
                    ) -gt 1900
                ) {
                    throw "IR-S1 continuous-revalidation sample is invalid."
                }
                $expectedClassification = switch (
                    ([string]$sample.evidence_basis + "|" + [string]$sample.state)
                ) {
                    "ACTUAL_MONOTONIC_REVALIDATION|MATCH" { "ORDINARY_MONITORING_MATCH" }
                    "ACTUAL_MONOTONIC_REVALIDATION|DRIFT" { "ORDINARY_MONITORING_DRIFT" }
                    "SYNTHETIC_CAPACITY_BOUNDARY|MATCH" { "SYNTHETIC_CAPACITY_MATCH" }
                    default { "INVALID" }
                }
                if ($sample.classification -cne $expectedClassification) {
                    throw "IR-S1 continuous-revalidation classification is outside its finite map."
                }
            }
            if (
                [System.IO.Path]::GetFileName($continuousPaths[$continuousIndex]) -cne
                    "continuous-revalidation-batch-$($batchSequence.ToString('0000')).json" -or
                $continuous.schema -cne "mrie.ir_s1_continuous_revalidation_batch.v2" -or
                $continuous.authorization_payload_sha256 -cne $authorizationPayloadSha256 -or
                $continuous.capacity_contract_sha256 -cne $payload.capacity_contract_sha256 -or
                $continuous.global_batch_sequence -ne $batchSequence -or
                $continuous.previous_batch_sequence -ne $priorBatchSequence -or
                $continuous.previous_batch_sha256 -cne $priorBatchSha256 -or
                $continuous.admission_state -cne "PENDING_UNTIL_POST_WRITE_GATE" -or
                $continuous.command_ordinal -lt 1 -or
                $continuous.command_ordinal -gt 2 -or
                $continuous.command_ordinal -lt $priorContinuousCommandOrdinal -or
                $continuous.command_batch_sequence -ne $commandBatchCount -or
                $commandBatchCount -gt 2 -or
                $commandBatchCount -gt $expectedMaximumBatchesPerCommand -or
                $commandSampleTotal -gt 20 -or
                $continuous.sample_count -lt 1 -or
                $continuous.sample_count -gt 20 -or
                ($scenario -ceq "fast_schedule_capacity_boundary" -and (
                    [int]$continuous.sample_count -ne
                        $capacityFixtureExpectedBatchSampleCounts[$continuousIndex] -or
                    [int]$continuous.command_ordinal -ne
                        $capacityFixtureExpectedBatchCommandOrdinals[$continuousIndex]
                )) -or
                @($continuous.samples).Count -ne $continuous.sample_count -or
                $continuous.first_global_cadence_sequence -ne $expectedFirstSampleSequence -or
                $continuous.last_global_cadence_sequence -ne
                    ($expectedFirstSampleSequence + [int]$continuous.sample_count - 1) -or
                -not $deadlineRecords.ContainsKey($commandSuffix) -or
                $continuous.command_deadline_monotonic_ticks -cne
                    [string]$deadlineRecords[$commandSuffix].Record.deadline_monotonic_ticks -or
                $continuous.command_deadline_sha256 -cne
                    [string]$deadlineRecords[$commandSuffix].Sha256 -or
                $continuous.batch_sha256 -cne (Get-IrS1CanonicalSha256 -Value $batchPayload) -or
                (Get-IrS1GuardedBoundaryFileLength `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $continuousPaths[$continuousIndex]) -gt 43018
            ) {
                throw "IR-S1 continuous-revalidation batch violates capacity or chain admission."
            }
            $perCommandBatchCounts[$commandKey] = $commandBatchCount
            $perCommandSampleCounts[$commandKey] = $commandSampleTotal
            $priorContinuousCommandOrdinal = [int]$continuous.command_ordinal
            $totalContinuousSamples += [int]$continuous.sample_count
            if ($totalContinuousSamples -gt 40) {
                throw "IR-S1 continuous-revalidation sample capacity was exceeded."
            }
            $priorBatchSequence = $batchSequence
            $priorBatchSha256 = [string]$continuous.batch_sha256
        }
        if (
            $scenario -ceq "fast_schedule_capacity_boundary" -and
            $continuousPaths.Count -ne 4
        ) {
            throw "IR-S1 capacity fixture lacks its exact 19+1 / 19+1 batch distribution."
        }

        foreach ($outputKind in @("command-output", "command-complete")) {
            $outputPaths = @(
                $allEvidencePaths |
                    Where-Object {
                        [System.IO.Path]::GetFileName($_) -like "$outputKind-*.json"
                    } |
                    Sort-Object
            )
            foreach ($outputPath in $outputPaths) {
                $outputName = [System.IO.Path]::GetFileName($outputPath)
                if ($outputName -cnotmatch "^$outputKind-([0-9]{4})\.json$") {
                    throw "IR-S1 bounded command-output filename is invalid."
                }
                $outputSuffix = [string]$Matches[1]
                if (-not $deadlineRecords.ContainsKey($outputSuffix)) {
                    throw "IR-S1 bounded command output lacks its command deadline."
                }
                $outputDeadline = $deadlineRecords[$outputSuffix]
                $output = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $outputPath |
                        ConvertFrom-Json
                $outputExpectedProperties = @(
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
                )
                if ($outputKind -ceq "command-complete") {
                    $outputExpectedProperties += "active_processes"
                }
                Assert-IrS1ExactProperties -Value $output -Expected $outputExpectedProperties -Label $outputKind
                Assert-IrS1AuthorizationBinding -Record $output -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
                $expectedOutputSchema = if ($outputKind -ceq "command-output") {
                    "mrie.ir_s1_bounded_command_output.v3"
                }
                else {
                    "mrie.ir_s1_command_complete.v3"
                }
                if (
                    $output.schema -cne $expectedOutputSchema -or
                    $output.command_ordinal -ne [int]$outputSuffix -or
                    $output.command_binding_sha256 -cne [string]$outputDeadline.Record.command_binding_sha256 -or
                    $output.command_deadline_sha256 -cne [string]$outputDeadline.Sha256 -or
                    $output.command_descriptor_sha256 -cne [string]$outputDeadline.Record.command_descriptor_sha256 -or
                    $output.command_deadline_monotonic_ticks -cne
                        [string]$outputDeadline.Record.deadline_monotonic_ticks -or
                    $output.deadline_expired -ne $false -or
                    [long]$output.admitted_monotonic_ticks -ge
                        [long]$outputDeadline.Record.deadline_monotonic_ticks -or
                    ($scenario -ceq "fast_schedule_capacity_boundary" -and
                        $output.exit_code -ne 410) -or
                    ($outputKind -ceq "command-complete" -and $output.active_processes -ne 0)
                ) {
                    throw "IR-S1 bounded command output was not admitted before its exact deadline."
                }
            }
        }

        $timeoutScenarios = @(
            "command_timeout",
            "hung_ordinary_command",
            "deadline_cadence_collision",
            "completion_handoff_deadline_crossing",
            "deadline_revalidation_crossing",
            "delayed_permit_consumption",
            "batch_flush_deadline_crossing",
            "next_deadline_transition_pause",
            "posttermination_observation_failure"
        )
        $timeoutScenarioRegistryBytes = ConvertTo-CanonicalBytes -Value @(
            $timeoutScenarios | Sort-Object
        )
        if (
            $timeoutScenarioRegistryBytes.Length -ne 276 -or
            (Get-IrS1Sha256 -Bytes $timeoutScenarioRegistryBytes) -cne
                "28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052"
        ) { throw "IR-S1 timeout-scenario registry identity is invalid." }
        $timeoutPaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like
                        "command-timeout-observed-*.json"
                } |
                Sort-Object
        )
        $isTimeoutScenario = $scenario -cin $timeoutScenarios
        if (($isTimeoutScenario -and $timeoutPaths.Count -ne 1) -or
            (-not $isTimeoutScenario -and $timeoutPaths.Count -ne 0)) {
            throw "IR-S1 command-timeout evidence cardinality is invalid."
        }
        $timeoutRecord = $null
        $timeoutSha256 = "NONE"
        if ($isTimeoutScenario) {
            if ([System.IO.Path]::GetFileName($timeoutPaths[0]) -cne "command-timeout-observed-0001.json") {
                throw "IR-S1 command-timeout evidence ordinal is invalid."
            }
            $timeoutRecord = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $timeoutPaths[0] |
                    ConvertFrom-Json
            if ((Get-IrS1GuardedBoundaryFileLength `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $timeoutPaths[0]) -gt 8192) {
                throw "IR-S1 command-timeout evidence exceeds its proven byte capacity."
            }
            Assert-IrS1ExactProperties -Value $timeoutRecord -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "command_deadline_duration_milliseconds",
                "command_deadline_issued_monotonic_ticks",
                "command_deadline_policy",
                "command_deadline_sha256",
                "command_maximum_duration_milliseconds",
                "command_ordinal",
                "competing_terminal_signal",
                "capacity_contract_sha256",
                "deadline_monotonic_ticks",
                "durable_batch_chain_sha256",
                "job_reconciliation_receipt",
                "job_reconciliation_receipt_sha256",
                "job_stop_requested",
                "last_admitted_cadence_sequence",
                "last_admitted_monotonic_ticks",
                "last_admission_monotonic_ticks",
                "monotonic_frequency",
                "no_post_deadline_sequence_proof_sha256",
                "observed_monotonic_ticks",
                "post_deadline_sample_admitted",
                "post_deadline_terminal_outcome_admitted",
                "precedence_stage",
                "reason",
                "scenario",
                "scheduled_monotonic_ticks",
                "schema",
                "timeout_expired",
                "uncommitted_tail_count",
                "uncommitted_tail_disposition"
            ) -Label "command timeout"
            $timeoutFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
                $timeoutRecord.PSObject.Properties.Name | Sort-Object
            )
            if (
                @($timeoutRecord.PSObject.Properties).Count -ne 32 -or
                (Get-IrS1Sha256 -Bytes $timeoutFieldRegistryBytes) -cne
                    "71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B"
            ) { throw "IR-S1 command-timeout field registry identity is invalid." }
            Assert-IrS1AuthorizationBinding -Record $timeoutRecord -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            if (-not $deadlineRecords.ContainsKey("0001")) {
                throw "IR-S1 command timeout lacks command-deadline evidence."
            }
            $timeoutDeadline = $deadlineRecords["0001"]
            $timeoutObservedTicks = [long]$timeoutRecord.observed_monotonic_ticks
            $timeoutDeadlineTicks = [long]$timeoutRecord.deadline_monotonic_ticks
            $timeoutScheduledTicks = [long]$timeoutRecord.scheduled_monotonic_ticks
            $timeoutReconciliation = $timeoutRecord.job_reconciliation_receipt
            Assert-IrS1JobReconciliationReceipt `
                -Receipt $timeoutReconciliation `
                -Purpose "COMMAND_DEADLINE_EXPIRY" `
                -ExitCode 408 `
                -FirstObservationFailed ($scenario -ceq "posttermination_observation_failure")
            $timeoutReconciledTicks = [long]$timeoutReconciliation.completed_monotonic_ticks
            if (
                $timeoutRecord.schema -cne "mrie.ir_s1_command_timeout_observed.v5" -or
                $timeoutRecord.capacity_contract_sha256 -cne $payload.capacity_contract_sha256 -or
                $timeoutRecord.scenario -cne $scenario -or
                $timeoutRecord.command_ordinal -ne 1 -or
                $timeoutRecord.reason -cne "MAXIMUM_MONOTONIC_DEADLINE_EXPIRED" -or
                $timeoutRecord.timeout_expired -ne $true -or
                $timeoutRecord.post_deadline_sample_admitted -ne $false -or
                $timeoutRecord.post_deadline_terminal_outcome_admitted -ne $false -or
                $timeoutRecord.job_stop_requested -ne $true -or
                $timeoutRecord.job_reconciliation_receipt_sha256 -cne
                    (Get-IrS1CanonicalSha256 -Value $timeoutReconciliation) -or
                $timeoutRecord.command_deadline_sha256 -cne [string]$timeoutDeadline.Sha256 -or
                $timeoutRecord.command_deadline_issued_monotonic_ticks -cne
                    [string]$timeoutDeadline.Record.issued_monotonic_ticks -or
                $timeoutRecord.deadline_monotonic_ticks -cne
                    [string]$timeoutDeadline.Record.deadline_monotonic_ticks -or
                $timeoutRecord.command_deadline_duration_milliseconds -ne
                    $timeoutDeadline.Record.command_deadline_duration_milliseconds -or
                $timeoutRecord.command_deadline_policy -cne
                    $timeoutDeadline.Record.command_deadline_policy -or
                $timeoutRecord.command_maximum_duration_milliseconds -ne
                    $timeoutDeadline.Record.command_maximum_duration_milliseconds -or
                $timeoutRecord.monotonic_frequency -cne
                    [string]$timeoutDeadline.Record.monotonic_frequency -or
                $timeoutObservedTicks -lt $timeoutDeadlineTicks -or
                $timeoutReconciledTicks -lt $timeoutObservedTicks -or
                $timeoutScheduledTicks -le 0 -or
                [string]::IsNullOrEmpty([string]$timeoutRecord.precedence_stage) -or
                $timeoutRecord.durable_batch_chain_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $timeoutRecord.uncommitted_tail_count -lt 0 -or
                $timeoutRecord.uncommitted_tail_count -ge 20 -or
                $timeoutRecord.uncommitted_tail_disposition -cnotin @(
                    "NONE",
                    "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC",
                    "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
                )
            ) {
                throw "IR-S1 command-timeout v5 containment evidence is invalid."
            }
            $expectedLastAdmittedSequence = if (
                $timeoutRecord.uncommitted_tail_disposition -ceq
                    "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
            ) {
                $totalContinuousSamples + [int]$timeoutRecord.uncommitted_tail_count
            }
            else {
                $totalContinuousSamples
            }
            if ($timeoutRecord.last_admitted_cadence_sequence -ne $expectedLastAdmittedSequence) {
                throw "IR-S1 timeout does not close the exact admitted cadence sequence."
            }
            if ($expectedLastAdmittedSequence -eq 0) {
                if (
                    $timeoutRecord.last_admitted_monotonic_ticks -cne "NONE" -or
                    $timeoutRecord.last_admission_monotonic_ticks -cne "NONE"
                ) {
                    throw "IR-S1 timeout empty-cadence sentinel is invalid."
                }
            }
            elseif (
                $continuousPaths.Count -gt 0 -and
                $timeoutRecord.uncommitted_tail_disposition -cne
                    "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
            ) {
                $lastContinuous = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $continuousPaths[$continuousPaths.Count - 1] |
                        ConvertFrom-Json
                $lastContinuousSample = @($lastContinuous.samples)[-1]
                if (
                    $timeoutRecord.last_admitted_monotonic_ticks -cne
                        [string]$lastContinuousSample.observed_monotonic_ticks -or
                    $timeoutRecord.last_admission_monotonic_ticks -cne
                        [string]$lastContinuousSample.admitted_monotonic_ticks -or
                    [long]$timeoutRecord.last_admitted_monotonic_ticks -ge $timeoutDeadlineTicks -or
                    [long]$timeoutRecord.last_admission_monotonic_ticks -ge $timeoutDeadlineTicks
                ) {
                    throw "IR-S1 timeout last-admitted cadence evidence is invalid."
                }
            }
            elseif (
                [long]$timeoutRecord.last_admitted_monotonic_ticks -le 0 -or
                [long]$timeoutRecord.last_admitted_monotonic_ticks -ge $timeoutDeadlineTicks -or
                [long]$timeoutRecord.last_admission_monotonic_ticks -le 0 -or
                [long]$timeoutRecord.last_admission_monotonic_ticks -ge $timeoutDeadlineTicks
            ) {
                throw "IR-S1 timeout diagnostic-tail chronology is invalid."
            }
            $sequenceProof = [ordered]@{
                command_ordinal = 1
                deadline_monotonic_ticks = $timeoutDeadlineTicks.ToString()
                last_admitted_cadence_sequence = $expectedLastAdmittedSequence
                last_admitted_monotonic_ticks = [string]$timeoutRecord.last_admitted_monotonic_ticks
                last_admission_monotonic_ticks = [string]$timeoutRecord.last_admission_monotonic_ticks
                post_deadline_sample_admitted = $false
                post_deadline_terminal_outcome_admitted = $false
            }
            $expectedDurableBatchHash = if (
                $continuousPaths.Count -eq 0
            ) {
                "0" * 64
            }
            elseif (
                $timeoutRecord.uncommitted_tail_disposition -ceq
                    "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
            ) {
                [string]$lastContinuous.previous_batch_sha256
            }
            else {
                [string]$priorBatchSha256
            }
            if (
                $timeoutRecord.no_post_deadline_sequence_proof_sha256 -cne
                    (Get-IrS1CanonicalSha256 -Value $sequenceProof) -or
                $timeoutRecord.durable_batch_chain_sha256 -cne $expectedDurableBatchHash -or
                $allEvidencePathSet.Contains(
                    (Join-Path $stateDirectory "continuous-revalidation-batch-$((($continuousPaths.Count) + 1).ToString('0000')).json")
                )
            ) {
                throw "IR-S1 timeout no-post-deadline sequence proof is invalid."
            }
            if ($scenario -cin @("command_timeout", "hung_ordinary_command")) {
                if (
                    $timeoutRecord.job_stop_requested -ne $true -or
                    $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-output-0001.json")) -or
                    $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-complete-0001.json"))
                ) {
                    throw "IR-S1 active-command timeout containment is invalid."
                }
            }
            elseif ($scenario -ceq "deadline_cadence_collision") {
                if (
                    $timeoutRecord.precedence_stage -cne "FORCED_COLLISION_WAKE" -or
                    $timeoutRecord.competing_terminal_signal -cne
                        "NOT_OBSERVED_DEADLINE_PRECEDENCE" -or
                    $timeoutRecord.job_stop_requested -ne $true -or
                    -not $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-output-0001.json")) -or
                    -not $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-complete-0001.json"))
                ) {
                    throw "IR-S1 deadline/cadence collision did not preserve deadline precedence."
                }
            }
            elseif ($scenario -ceq "completion_handoff_deadline_crossing") {
                if (
                    $timeoutRecord.precedence_stage -cne
                        "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF" -or
                    $timeoutRecord.competing_terminal_signal -cne "CHILD_EXITED" -or
                    $timeoutRecord.job_stop_requested -ne $true -or
                    -not $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-output-0001.json")) -or
                    -not $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-complete-0001.json")) -or
                    $allEvidencePathSet.Contains((Join-Path $stateDirectory "command-deadline-0002.json"))
                ) {
                    throw "IR-S1 completion-handoff deadline crossing did not preserve deadline precedence."
                }
            }
            elseif ($scenario -ceq "deadline_revalidation_crossing") {
                if (
                    -not $timeoutRecord.precedence_stage.EndsWith(
                        "_AFTER_RETAINED_DEADLINE_REVALIDATION",
                        [System.StringComparison]::Ordinal
                    ) -or
                    $timeoutRecord.job_stop_requested -ne $true
                ) {
                    throw "IR-S1 retained-deadline revalidation crossing was not contained."
                }
            }
            elseif ($scenario -ceq "delayed_permit_consumption") {
                if (
                    $timeoutRecord.precedence_stage -cne
                        "AFTER_COMPLETION_JOB_AND_POLICY_HANDOFF_FINAL_ADJACENT_CONSUMPTION" -or
                    $timeoutRecord.competing_terminal_signal -cne "CHILD_EXITED" -or
                    $timeoutRecord.job_stop_requested -ne $true
                ) {
                    throw "IR-S1 delayed permit consumption was not contained at consumption."
                }
            }
            elseif ($scenario -ceq "batch_flush_deadline_crossing") {
                if (
                    -not $timeoutRecord.precedence_stage.StartsWith(
                        "AFTER_CONTINUOUS_BATCH_WRITE",
                        [System.StringComparison]::Ordinal
                    ) -or
                    $timeoutRecord.uncommitted_tail_disposition -cne
                        "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED" -or
                    $timeoutRecord.uncommitted_tail_count -ne 0 -or
                    $timeoutRecord.job_stop_requested -ne $true -or
                    $timeoutRecord.last_admitted_cadence_sequence -ne 10 -or
                    $continuousPaths.Count -ne 1 -or
                    $timeoutRecord.durable_batch_chain_sha256 -cne ("0" * 64) -or
                    $allEvidencePathSet.Contains(
                        (Join-Path $stateDirectory "continuous-revalidation-batch-0002.json")
                    )
                ) {
                    throw "IR-S1 batch-flush deadline crossing admitted post-deadline evidence."
                }
            }
            elseif ($scenario -ceq "next_deadline_transition_pause") {
                $forbiddenSecondCommandEvidence = @(
                    "command-deadline-0002.json",
                    "prestart-revalidation-0002.json",
                    "start-lease-0002.json",
                    "lease-consumed-0002.json",
                    "child-running-0002.json",
                    "command-output-0002.json",
                    "command-complete-0002.json"
                )
                $presentForbiddenSecondCommandEvidence = @(
                    $forbiddenSecondCommandEvidence | Where-Object {
                        $allEvidencePathSet.Contains((Join-Path $stateDirectory $_))
                    }
                )
                if (
                    $timeoutRecord.precedence_stage -cne
                        "IMMEDIATELY_BEFORE_NEXT_COMMAND_DEADLINE_FINAL_ADJACENT_CONSUMPTION" -or
                    $timeoutRecord.job_stop_requested -ne $true -or
                    -not $allEvidencePathSet.Contains((Join-Path $stateDirectory "child-ready-0002.json")) -or
                    $presentForbiddenSecondCommandEvidence.Count -ne 0
                ) {
                    throw "IR-S1 next-deadline transition pause escaped timeout precedence."
                }
            }
            elseif ($scenario -ceq "posttermination_observation_failure") {
                if (
                    $timeoutReconciliation.termination_sequence -ne 1 -or
                    $timeoutReconciliation.observation_sequence_final -lt 3 -or
                    $timeoutReconciliation.observation_failure_count -ne 1 -or
                    $timeoutReconciliation.active_processes_final -ne 0
                ) {
                    throw "IR-S1 posttermination observation failure did not recover within the bound."
                }
            }
            else {
                throw "IR-S1 timeout scenario lacks an exact containment classification."
            }
            $timeoutSha256 = Get-IrS1GuardedBoundaryFileSha256 `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $timeoutPaths[0]
        }

        $processTempCleanup = Read-IrS1GuardedBoundaryText `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $processTempCleanupPath |
                ConvertFrom-Json
        $syntheticCleanup = Read-IrS1GuardedBoundaryText `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -Path $syntheticCleanupPath |
                ConvertFrom-Json
        if (
            $processTempCleanup.schema -cne "mrie.ir_s1_process_temp_cleanup.v1" -or
            $processTempCleanup.active_processes_before_cleanup -ne 0 -or
            $processTempCleanup.process_temp_remaining -ne $false -or
            $syntheticCleanup.schema -cne "mrie.ir_s1_synthetic_cleanup.v2" -or
            $syntheticCleanup.active_processes_before_cleanup -ne 0 -or
            $syntheticCleanup.coordinator_preinventory_writes_closed -ne $true -or
            $syntheticCleanup.synthetic_destination_remaining -ne $false
        ) {
            throw "IR-S1 local cleanup is not zero-process and complete."
        }

        if ($hasFailure) {
            $failure = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $failurePath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $failure -Expected @(
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "create_once_publication_disposition",
                "detail",
                "failure_diagnostic",
                "mode",
                "schema",
                "status"
            ) -Label "bounded failure"
            Assert-IrS1AuthorizationBinding `
                -Record $failure `
                -AuthorizationId $authorizationId `
                -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 `
                -AuthorizationPayloadSha256 $authorizationPayloadSha256
            Assert-IrS1BrokerFailureDiagnostic `
                -Diagnostic $failure.failure_diagnostic `
                -StateDirectory $stateDirectory
            $expectedFailureDetails = @{
                authorization_file_mismatch = "AUTHORIZATION_FILE_MISMATCH"
                consumed_record_mismatch = "CONSUMED_RECORD_MISMATCH"
                identity_manifest_mismatch = "GOVERNING_IDENTITY_MISMATCH"
                mutable_backend_replacement = "MUTABLE_BACKEND_IDENTITY_MISMATCH"
                unexpected_evidence_artifact = "UNEXPECTED_EVIDENCE_ARTIFACT"
                command_descriptor_mutation = "BOUNDED_BROKER_FAILURE"
                child_identity_replay = "BOUNDED_BROKER_FAILURE"
                job_reconciliation_nonconvergence = "JOB_RECONCILIATION_NONCONVERGENCE"
            }
            $expectedFailureStages = @{
                authorization_file_mismatch = "VALIDATE_AUTHORIZATION_RECORD"
                consumed_record_mismatch = "ORCHESTRATE_REHEARSAL"
                identity_manifest_mismatch = "VALIDATE_GOVERNING_IDENTITY_RECORD"
                mutable_backend_replacement = "ORCHESTRATE_REHEARSAL"
                unexpected_evidence_artifact = "PUBLISH_INVENTORY"
                command_descriptor_mutation = "ORCHESTRATE_REHEARSAL"
                child_identity_replay = "ORCHESTRATE_REHEARSAL"
                job_reconciliation_nonconvergence = "TERMINATE_AND_CLEANUP"
            }
            $expectedPublicationDisposition = if (
                $scenario -ceq "unexpected_evidence_artifact"
            ) {
                "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
            }
            else {
                "NONE"
            }
            if (
                -not $expectedFailureDetails.ContainsKey($scenario) -or
                -not $expectedFailureStages.ContainsKey($scenario) -or
                $failure.schema -cne "mrie.ir_s1_boundary_tool_failure.v3" -or
                $failure.mode -cne "REHEARSE_TOOL" -or
                $failure.status -cne "FAIL_SYNTHETIC" -or
                $failure.create_once_publication_disposition -isnot [string] -or
                $failure.create_once_publication_disposition -cnotin @(
                    "NONE",
                    "CREATE_ONCE_COMMITTED_WITHOUT_COMPLETE_ACCEPTANCE"
                ) -or
                $failure.create_once_publication_disposition -cne
                    $expectedPublicationDisposition -or
                $failure.detail -cne [string]$expectedFailureDetails[$scenario] -or
                $failure.failure_diagnostic.stage -cne [string]$expectedFailureStages[$scenario] -or
                $allEvidencePathSet.Contains((Join-Path $stateDirectory "evidence-inventory.json")) -or
                $allEvidencePathSet.Contains((Join-Path $stateDirectory "rehearsal-output-manifest.json"))
            ) {
                throw "IR-S1 bounded-failure evidence is not precisely classified."
            }
            $expectedFailureMessages = @{
                authorization_file_mismatch =
                    "The retained authorization record does not match the request."
                consumed_record_mismatch =
                    "The coordinator did not consume the exact start lease."
                identity_manifest_mismatch =
                    "The retained candidate identity record is not the canonical authorized manifest."
                mutable_backend_replacement =
                    "The retained fake-backend identity was replaced."
                unexpected_evidence_artifact =
                    "An evidence artifact does not match exactly one frozen filename contract."
                command_descriptor_mutation =
                    "The command descriptor or suspended-child binding is invalid."
                child_identity_replay =
                    "The retained child process identity is stale, replayed, or substituted."
                job_reconciliation_nonconvergence =
                    "The terminate-first Job Object reconciliation did not converge within exactly 5000ms."
            }
            if (
                $expectedFailureMessages.Count -ne 8 -or
                -not $expectedFailureMessages.ContainsKey($scenario)
            ) {
                throw "IR-S1 bounded-failure diagnostic message coverage is incomplete."
            }
            $expectedFailureMessage = [string]$expectedFailureMessages[$scenario]
            if (
                $failure.failure_diagnostic.exception_message_prefix -cne
                    $expectedFailureMessage -or
                $failure.failure_diagnostic.exception_message_scalar_repaired -ne $false -or
                $failure.failure_diagnostic.exception_message_sha256 -cne
                    (Get-IrS1Sha256 -Bytes $utf8.GetBytes($expectedFailureMessage)) -or
                $failure.failure_diagnostic.exception_message_truncated -ne $false
            ) {
                throw "IR-S1 bounded-failure diagnostic does not bind its original message."
            }
        }

        $fakeBackendPath = Join-Path $stateDirectory "fake-policy-backend.json"
        if ($allEvidencePathSet.Contains($fakeBackendPath)) {
            $fakeBackend = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $fakeBackendPath |
                    ConvertFrom-Json
            if (
                $fakeBackend.schema -cne "mrie.ir_s1_project_local_fake_policy.v2" -or
                $fakeBackend.active_store.schema -cne "mrie.ir_s1_fake_active_store.v1" -or
                $fakeBackend.effective_policy.schema -cne "mrie.ir_s1_fake_effective_policy.v1" -or
                $fakeBackend.policy_source.schema -cne "mrie.ir_s1_fake_policy_source.v1" -or
                $fakeBackend.policy_store.schema -cne "mrie.ir_s1_fake_policy_store.v1" -or
                @($fakeBackend.profiles).Count -ne 3 -or
                @($fakeBackend.profiles | Where-Object {
                    $_.schema -cne "mrie.ir_s1_fake_firewall_profile.v1"
                }).Count -ne 0
            ) {
                throw "IR-S1 retained fake-policy backend does not use production-shaped schemas."
            }
        }

        if ($hasTerminal) {
            $terminal = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $terminalPath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $terminal -Expected @(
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
            ) -Label "terminal"
            $terminalFieldRegistryBytes = ConvertTo-CanonicalBytes -Value @(
                $terminal.PSObject.Properties.Name | Sort-Object
            )
            if (
                @($terminal.PSObject.Properties).Count -ne 87 -or
                $terminalFieldRegistryBytes.Length -ne 2554 -or
                (Get-IrS1Sha256 -Bytes $terminalFieldRegistryBytes) -cne
                    "F614CEAB66B437345E47C9F581DBE5D41AC28CB062C34E61B909244B56BC428D"
            ) { throw "IR-S1 terminal field registry identity is invalid." }
            Assert-IrS1AuthorizationBinding -Record $terminal -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $bootstrapNames = @(
                "authorization.json",
                "candidate-identities.json",
                "record-contracts.json",
                "request.json",
                "state-root-reservation.json",
                "stop-slot-claim.json",
                "terminal-slot-claim.json"
            )
            if ($scenario -ceq "stale_state") {
                $bootstrapNames += "unexpected-state.json"
            }
            $bootstrapManifest = @(
                foreach ($bootstrapName in $bootstrapNames) {
                    $bootstrapPath = Join-Path $stateDirectory $bootstrapName
                    if (-not $allEvidencePathSet.Contains($bootstrapPath)) {
                        throw "IR-S1 bootstrap retained-identity evidence is incomplete."
                    }
                    [ordered]@{
                        relative_path = $bootstrapName
                        sha256 = Get-IrS1Sha256 -Bytes (
                            Read-IrS1GuardedBoundaryBytes `
                                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                                -Path $bootstrapPath
                        )
                    }
                }
            )
            $expectedBootstrapDigest = Get-IrS1CanonicalSha256 -Value $bootstrapManifest
            $stateRootReservation = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path (Join-Path $stateDirectory "state-root-reservation.json") |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $stateRootReservation -Expected @(
                "authorization_payload_sha256", "coordinator_pid", "schema"
            ) -Label "state-root reservation"
            if (
                $stateRootReservation.schema -cne "mrie.ir_s1_state_root_reservation.v1" -or
                $stateRootReservation.authorization_payload_sha256 -cne $authorizationPayloadSha256 -or
                $stateRootReservation.coordinator_pid -ne $request.coordinator_pid
            ) {
                throw "IR-S1 state-root reservation binding is invalid."
            }
            $unexpectedStatePath = Join-Path $stateDirectory "unexpected-state.json"
            if ($scenario -ceq "stale_state") {
                $unexpectedState = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $unexpectedStatePath |
                        ConvertFrom-Json
                Assert-IrS1ExactProperties -Value $unexpectedState -Expected @(
                    "injected", "schema"
                ) -Label "unexpected state"
                if (
                    $unexpectedState.schema -cne "mrie.ir_s1_stale_state_fixture.v1" -or
                    $unexpectedState.injected -ne $true
                ) {
                    throw "IR-S1 stale-state bootstrap fixture is invalid."
                }
            }
            elseif ($allEvidencePathSet.Contains($unexpectedStatePath)) {
                throw "IR-S1 unexpected state exists outside the stale-state fixture."
            }
            if (
        $terminal.schema -cne "mrie.ir_s1_boundary_tool_rehearsal.v8" -or
                $terminal.mode -cne "REHEARSE_TOOL" -or
                $terminal.scenario -cne $scenario -or
                $terminal.status -cne "PASS_SYNTHETIC" -or
                $terminal.proof_class -cne "SYNTHETIC_ORCHESTRATION_ONLY" -or
                $terminal.policy_backend -cne "PROJECT_LOCAL_FAKE" -or
                $terminal.bootstrap_retained_identity_count -ne $bootstrapNames.Count -or
                $terminal.bootstrap_retained_identity_digest_sha256 -cne $expectedBootstrapDigest -or
                $terminal.job_reconciliation_receipt_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $terminal.capacity_contract_sha256 -cne $payload.capacity_contract_sha256 -or
                $terminal.publication_stage -cne "TERMINAL_WRITTEN" -or
                $terminal.final_continuous_batch_sha256 -cnotmatch "^[0-9A-F]{64}$" -or
                $terminal.total_continuous_batches -lt 0 -or
                $terminal.total_continuous_batches -gt 4 -or
                $terminal.total_continuous_samples -lt 0 -or
                $terminal.total_continuous_samples -gt 40 -or
                $terminal.broker_registry_current_count -lt 0 -or
                $terminal.broker_registry_current_count -gt 128 -or
                $terminal.broker_registry_peak -lt $terminal.broker_registry_current_count -or
                $terminal.broker_registry_peak -gt 81 -or
                $terminal.broker_registry_new_acquisitions -lt
                    $terminal.broker_registry_current_count -or
                $terminal.broker_registry_releases -lt 0 -or
                $terminal.broker_registry_reuses -lt 0 -or
                $terminal.uncommitted_tail_count -lt 0 -or
                $terminal.uncommitted_tail_count -ge 20 -or
                $terminal.host_boundary_authority_state -cne "NOT_GRANTED" -or
                $terminal.source_authority_state -cne "NOT_GRANTED" -or
                $terminal.zero_active_processes_before_cleanup -ne $true -or
                $terminal.process_temp_remaining -ne $false -or
                $terminal.synthetic_destination_remaining -ne $false -or
                $terminal.elevation_performed -ne $false -or
                $terminal.firewall_access_performed -ne $false -or
                $terminal.host_mutation_performed -ne $false -or
                $terminal.external_connectivity_probe_performed -ne $false -or
                $terminal.network_contact_attempted -ne $false -or
                $terminal.source_or_protected_path_accessed -ne $false -or
                $terminal.host_boundary_authority_consumed -ne $false -or
                $terminal.source_authority_consumed -ne $false -or
                $terminal.terminal_permit_disposition -cnotin @(
                    "FRESH_PERMIT_CONSUMED",
                    "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT",
                    "TIMEOUT_PRECEDENCE",
                    "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
                ) -or
                $terminal.command_deadline_duration_milliseconds -ne
                    $expectedCommandDeadlineDurationMilliseconds -or
                $terminal.command_deadline_policy -cne $expectedCommandDeadlinePolicy -or
                $terminal.command_maximum_duration_milliseconds -ne 10000 -or
                $terminal.command_timeout_detected -ne $isTimeoutScenario -or
                $terminal.monitor_overrun_detected -ne ($scenario -ceq "monitor_overrun") -or
                $terminal.deadline_permit_binding_mismatch_rejected -ne (
                    $scenario -ceq "deadline_permit_binding_mismatch"
                ) -or
                $terminal.policy_shape_tamper_rejected -ne ($scenario -ceq "policy_shape_tamper")
            ) {
                throw "IR-S1 terminal v7 evidence is not clean synthetic proof."
            }
            $noTerminalPermitContext = $scenario -cin @(
                "mutate_then_throw",
                "stale_state",
                "parent_death_before_barrier",
                "parent_death_after_barrier"
            )
            $expectedTerminalPermitDisposition = if ($isTimeoutScenario) {
                "TIMEOUT_PRECEDENCE"
            }
            elseif ($scenario -ceq "monitor_overrun") {
                "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
            }
            elseif ($noTerminalPermitContext) {
                "NOT_APPLICABLE_NO_COMMAND_CONTEXT"
            }
            else {
                "FRESH_PERMIT_CONSUMED"
            }
            $expectedTerminalCompetingOutcome = if ($isTimeoutScenario) { "TIMEOUT" } else { "NONE" }
            if (
                $terminal.terminal_permit_disposition -cne $expectedTerminalPermitDisposition -or
                $terminal.terminal_competing_outcome -cne $expectedTerminalCompetingOutcome
            ) { throw "IR-S1 terminal permit and reconciliation correlation is invalid." }
            if (
                $expectedTerminalPermitDisposition -ceq
                    "MONITOR_OVERRUN_PREDEADLINE_ADMISSION_COMMIT"
            ) {
                $terminalPermitCheckedTicks = [long]$terminal.terminal_permit_final_checked_monotonic_ticks
                $lastDeadlineSuffix = @($deadlineRecords.Keys | Sort-Object)[-1]
                $terminalDeadline = $deadlineRecords[$lastDeadlineSuffix]
                $terminalChildReadyPath = Join-Path $stateDirectory "child-ready-$lastDeadlineSuffix.json"
                $terminalLeasePath = Join-Path $stateDirectory "start-lease-$lastDeadlineSuffix.json"
                $terminalConsumedPath = Join-Path $stateDirectory "lease-consumed-$lastDeadlineSuffix.json"
                $terminalOverrunPath = Join-Path $stateDirectory "monitor-overrun-observed-$lastDeadlineSuffix.json"
                $terminalTimeoutPath = Join-Path $stateDirectory "command-timeout-observed-$lastDeadlineSuffix.json"
                $terminalOutputPath = Join-Path $stateDirectory "command-output-$lastDeadlineSuffix.json"
                $terminalCompletePath = Join-Path $stateDirectory "command-complete-$lastDeadlineSuffix.json"
                if (
                    $lastDeadlineSuffix -cne "0001" -or
                    -not $allEvidencePathSet.Contains($terminalChildReadyPath) -or
                    -not $allEvidencePathSet.Contains($terminalLeasePath) -or
                    -not $allEvidencePathSet.Contains($terminalConsumedPath) -or
                    -not $allEvidencePathSet.Contains($terminalOverrunPath) -or
                    $allEvidencePathSet.Contains($terminalTimeoutPath) -or
                    $allEvidencePathSet.Contains($terminalOutputPath) -or
                    $allEvidencePathSet.Contains($terminalCompletePath)
                ) {
                    throw "IR-S1 committed monitor-overrun receipt lacks exclusive evidence."
                }
                $terminalChildReadySha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $terminalChildReadyPath
                $terminalLeaseSha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $terminalLeasePath
                $terminalConsumedSha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $terminalConsumedPath
                $terminalOverrunSha256 = Get-IrS1GuardedBoundaryFileSha256 `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $terminalOverrunPath
                $expectedTerminalTransitionBinding = Get-IrS1CanonicalSha256 -Value ([ordered]@{
                    authorization_envelope_sha256 = $authorizationEnvelopeSha256
                    authorization_id = $authorizationId
                    authorization_payload_sha256 = $authorizationPayloadSha256
                    capacity_contract_sha256 = [string]$payload.capacity_contract_sha256
                    child_process_creation_filetime_utc = [string]$terminalDeadline.Record.child_process_creation_filetime_utc
                    child_process_id = [int]$terminalDeadline.Record.child_process_id
                    child_process_image_path = [string]$terminalDeadline.Record.child_process_image_path
                    child_ready_sha256 = $terminalChildReadySha256
                    command_binding_sha256 = [string]$terminalDeadline.Record.command_binding_sha256
                    command_complete_sha256 = "NONE"
                    command_deadline_issued_monotonic_ticks = [string]$terminalDeadline.Record.issued_monotonic_ticks
                    command_deadline_monotonic_ticks = [string]$terminalDeadline.Record.deadline_monotonic_ticks
                    command_deadline_sha256 = [string]$terminalDeadline.Sha256
                    command_descriptor_sha256 = [string]$terminalDeadline.Record.command_descriptor_sha256
                    command_ordinal = [int]$terminalDeadline.Record.command_ordinal
                    command_output_sha256 = "NONE"
                    gate_sequence = [int]$terminal.terminal_permit_gate_sequence
                    lease_binding_state = "CONSUMED"
                    lease_consumed_sha256 = $terminalConsumedSha256
                    lease_sha256 = $terminalLeaseSha256
                    monitor_overrun_admission_monotonic_ticks = [string]$terminal.terminal_permit_final_checked_monotonic_ticks
                    monitor_overrun_evidence_name = [System.IO.Path]::GetFileName($terminalOverrunPath)
                    monitor_overrun_evidence_sha256 = $terminalOverrunSha256
                    next_command_binding_sha256 = "NONE"
                    stage = "MONITOR_OVERRUN_PUBLICATION_ADMISSION"
                    transition = "COMMIT_MONITOR_OVERRUN"
                })
                if (
                    $terminal.terminal_permit_consumed -ne $true -or
                    $terminalPermitCheckedTicks -le [long]$terminalDeadline.Record.issued_monotonic_ticks -or
                    $terminalPermitCheckedTicks -ge [long]$terminalDeadline.Record.deadline_monotonic_ticks -or
                    $terminal.terminal_permit_gate_sequence -ne 2 -or
                    $terminalChildReadySha256 -cne [string]$terminalDeadline.Record.child_ready_sha256 -or
                    $terminal.terminal_permit_transition_binding_sha256 -cne
                        $expectedTerminalTransitionBinding
                ) {
                    throw "IR-S1 committed monitor-overrun terminal receipt is invalid."
                }
            }
            elseif ($expectedTerminalPermitDisposition -cne "FRESH_PERMIT_CONSUMED") {
                if (
                    $terminal.terminal_permit_consumed -ne $false -or
                    $terminal.terminal_permit_final_checked_monotonic_ticks -cne "NONE" -or
                    $terminal.terminal_permit_gate_sequence -ne 0 -or
                    $terminal.terminal_permit_transition_binding_sha256 -cne "NONE"
                ) { throw "IR-S1 terminal contains an invalid non-fresh permit sentinel." }
            }
            else {
                $terminalPermitCheckedTicks = [long]$terminal.terminal_permit_final_checked_monotonic_ticks
                $lastDeadlineSuffix = @($deadlineRecords.Keys | Sort-Object)[-1]
                $terminalDeadline = $deadlineRecords[$lastDeadlineSuffix]
                $terminalLeasePath = Join-Path $stateDirectory "start-lease-$lastDeadlineSuffix.json"
                $terminalConsumedPath = Join-Path $stateDirectory "lease-consumed-$lastDeadlineSuffix.json"
                $terminalRejectedPath = Join-Path $stateDirectory "lease-rejected-$lastDeadlineSuffix.json"
                $terminalOutputPath = Join-Path $stateDirectory "command-output-$lastDeadlineSuffix.json"
                $terminalCompletePath = Join-Path $stateDirectory "command-complete-$lastDeadlineSuffix.json"
                $terminalLeaseSha256 = if ($allEvidencePathSet.Contains($terminalLeasePath)) {
                    Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $terminalLeasePath
                }
                else { "NONE" }
                $terminalConsumedSha256 = if ($allEvidencePathSet.Contains($terminalConsumedPath)) {
                    Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $terminalConsumedPath
                }
                else { "NONE" }
                $terminalOutputSha256 = if ($allEvidencePathSet.Contains($terminalOutputPath)) {
                    Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $terminalOutputPath
                }
                else { "NONE" }
                $terminalCompleteSha256 = if ($allEvidencePathSet.Contains($terminalCompletePath)) {
                    Get-IrS1GuardedBoundaryFileSha256 -GuardedBoundaryEntries $GuardedBoundaryEntries -Path $terminalCompletePath
                }
                else { "NONE" }
                $terminalLeaseState = if ($allEvidencePathSet.Contains($terminalConsumedPath)) {
                    "CONSUMED"
                }
                elseif ($allEvidencePathSet.Contains($terminalRejectedPath)) { "REJECTED" }
                elseif ($allEvidencePathSet.Contains($terminalLeasePath)) { "ISSUED_NOT_CONSUMED" }
                else { "NOT_ISSUED" }
                $expectedTerminalTransitionBinding = Get-IrS1CanonicalSha256 -Value ([ordered]@{
                    child_process_creation_filetime_utc = [string]$terminalDeadline.Record.child_process_creation_filetime_utc
                    child_process_id = [int]$terminalDeadline.Record.child_process_id
                    child_process_image_path = [string]$terminalDeadline.Record.child_process_image_path
                    child_ready_sha256 = [string]$terminalDeadline.Record.child_ready_sha256
                    command_complete_sha256 = $terminalCompleteSha256
                    command_binding_sha256 = [string]$terminalDeadline.Record.command_binding_sha256
                    command_descriptor_sha256 = [string]$terminalDeadline.Record.command_descriptor_sha256
                    command_output_sha256 = $terminalOutputSha256
                    command_ordinal = [int]$terminalDeadline.Record.command_ordinal
                    deadline_sha256 = [string]$terminalDeadline.Sha256
                    gate_sequence = [int]$terminal.terminal_permit_gate_sequence
                    lease_binding_state = $terminalLeaseState
                    lease_consumed_sha256 = $terminalConsumedSha256
                    lease_sha256 = $terminalLeaseSha256
                    next_command_binding_sha256 = "NONE"
                    stage = "IMMEDIATELY_BEFORE_TERMINAL_ACCEPTANCE"
                    transition = "ACCEPT_SCENARIO_TERMINAL"
                })
                if (
                    $terminal.terminal_permit_consumed -ne $true -or
                    $terminalPermitCheckedTicks -le 0 -or
                    $terminalPermitCheckedTicks -ge [long]$terminalDeadline.Record.deadline_monotonic_ticks -or
                    $terminal.terminal_permit_gate_sequence -le 0 -or
                    $terminal.terminal_permit_transition_binding_sha256 -cne
                        $expectedTerminalTransitionBinding
                ) { throw "IR-S1 fresh terminal permit binding is invalid." }
            }
            $isCapacityFixture = $scenario -ceq "fast_schedule_capacity_boundary"
            if (
                $terminal.capacity_fixture_command_count -ne $(if ($isCapacityFixture) { 2 } else { 0 }) -or
                $terminal.capacity_fixture_samples_per_command -ne $(if ($isCapacityFixture) { 20 } else { 0 }) -or
                $terminal.capacity_fixture_total_samples -ne $(if ($isCapacityFixture) { 40 } else { 0 }) -or
                $terminal.capacity_fixture_total_batches -ne $(if ($isCapacityFixture) { 4 } else { 0 }) -or
                $terminal.capacity_fixture_sample41_rejected -ne $isCapacityFixture -or
                $terminal.capacity_fixture_batch5_rejected -ne $isCapacityFixture -or
                $terminal.capacity_fixture_handle129_rejected -ne $isCapacityFixture
            ) {
                throw "IR-S1 terminal capacity-boundary fixture totals are invalid."
            }
            if ($isCapacityFixture -and (
                $terminal.broker_registry_peak -ne 66 -or
                $terminal.evidence_inventory_count -ne 38 -or
                $allEvidencePaths.Count -ne 41 -or
                [long](($allEvidencePaths | ForEach-Object {
                    Get-IrS1GuardedBoundaryFileLength `
                        -GuardedBoundaryEntries $GuardedBoundaryEntries `
                        -Path $_
                } | Measure-Object -Sum).Sum) -gt 2556750
            )) {
                throw "IR-S1 capacity fixture exceeds its exact final-phase envelope."
            }
            Assert-IrS1TimeoutPropagation -Record $terminal -IsTimeoutScenario $isTimeoutScenario -TimeoutRecord $timeoutRecord -TimeoutSha256 $timeoutSha256
            $evidenceInventoryBytes = Read-IrS1GuardedBoundaryBytes `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $evidenceInventoryPath
            $evidenceInventory = [System.Text.Encoding]::UTF8.GetString(
                $evidenceInventoryBytes
            ) | ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $evidenceInventory -Expected @(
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
            Assert-IrS1AuthorizationBinding -Record $evidenceInventory -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $inventoryItems = @($evidenceInventory.items)
            $expectedInventoryPaths = @(
                $allEvidencePaths | Where-Object {
                    [System.IO.Path]::GetFileName($_) -cnotin @(
                        "evidence-inventory.json",
                        "terminal.json",
                        "rehearsal-output-manifest.json"
                    )
                } | Sort-Object { [System.IO.Path]::GetFileName($_) }
            )
            if (
                $evidenceInventory.schema -cne "mrie.ir_s1_evidence_inventory.v3" -or
                $evidenceInventory.capacity_contract_sha256 -cne
                    $payload.capacity_contract_sha256 -or
                $evidenceInventory.publication_stage -cne "INVENTORY_SEALED" -or
                $evidenceInventory.hard_item_cap -ne 53 -or
                $evidenceInventory.item_count -ne $inventoryItems.Count -or
                $inventoryItems.Count -ne $expectedInventoryPaths.Count -or
                $inventoryItems.Count -gt 53 -or
                $evidenceInventory.registry_count_after_seal -ne
                    ($evidenceInventory.registry_count_before_seal + 1) -or
                $evidenceInventory.projected_retained_identity_peak -ne
                    ($evidenceInventory.registry_count_before_seal + 2) -or
                $evidenceInventory.projected_retained_identity_peak -gt 128 -or
                $evidenceInventory.retained_identity_reuse_count -lt $inventoryItems.Count -or
                $evidenceInventoryBytes.Length -gt 34997
            ) {
                throw "IR-S1 evidence inventory v3 violates its sealed capacity."
            }
            $schemaInventoryItems = @()
            for ($inventoryIndex = 0; $inventoryIndex -lt $inventoryItems.Count; $inventoryIndex++) {
                $inventoryItem = $inventoryItems[$inventoryIndex]
                Assert-IrS1ExactProperties -Value $inventoryItem -Expected @(
                    "byte_count",
                    "inventory_member",
                    "max_count",
                    "max_bytes",
                    "name_template",
                    "publication_stage",
                    "relative_path",
                    "schema",
                    "sha256",
                    "transition",
                    "writer"
                ) -Label "evidence inventory item"
                $expectedInventoryPath = $expectedInventoryPaths[$inventoryIndex]
                $expectedInventoryName = [System.IO.Path]::GetFileName($expectedInventoryPath)
                $expectedInventoryBytes = Read-IrS1GuardedBoundaryBytes `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $expectedInventoryPath
                $inventoryContracts = @(
                    foreach ($contract in $contractRecords) {
                        $inventoryPattern = "^" + [regex]::Escape(
                            [string]$contract.name_template
                        ).Replace("\{ordinal4}", "[0-9]{4}").Replace(
                            "\{batch4}",
                            "[0-9]{4}"
                        ) + "$"
                        if ($expectedInventoryName -cmatch $inventoryPattern) {
                            $contract
                        }
                    }
                )
                if (
                    $inventoryContracts.Count -ne 1 -or
                    $inventoryItem.relative_path -cne $expectedInventoryName -or
                    $inventoryItem.byte_count -ne $expectedInventoryBytes.Length -or
                    $inventoryItem.sha256 -cne
                        (Get-IrS1Sha256 -Bytes $expectedInventoryBytes) -or
                    $inventoryItem.inventory_member -ne $true -or
                    $inventoryItem.publication_stage -cne "PRE_INVENTORY" -or
                    $inventoryItem.max_bytes -ne 65536 -or
                    $inventoryItem.max_count -lt 1 -or
                    $inventoryItem.max_count -gt 4 -or
                    $inventoryItem.name_template -cne
                        [string]$inventoryContracts[0].name_template -or
                    $inventoryItem.max_count -ne [int]$inventoryContracts[0].max_count -or
                    $inventoryItem.schema -cne [string]$inventoryContracts[0].schema -or
                    $inventoryItem.transition -cne
                        [string]$inventoryContracts[0].transition -or
                    $inventoryItem.writer -cne [string]$inventoryContracts[0].writer
                ) {
                    throw "IR-S1 evidence inventory item is not bound to its exact file."
                }
                $schemaInventoryItems += [ordered]@{
                    inventory_member = [bool]$inventoryItem.inventory_member
                    max_count = [int]$inventoryItem.max_count
                    max_bytes = [int]$inventoryItem.max_bytes
                    name_template = [string]$inventoryItem.name_template
                    publication_stage = [string]$inventoryItem.publication_stage
                    relative_path = [string]$inventoryItem.relative_path
                    schema = [string]$inventoryItem.schema
                    transition = [string]$inventoryItem.transition
                    writer = [string]$inventoryItem.writer
                }
            }
            $schemaInventory = [ordered]@{
                items = @($schemaInventoryItems)
                schema = "mrie.ir_s1_evidence_schema_inventory.v1"
            }
            $expectedInventorySha256 = Get-IrS1Sha256 -Bytes $evidenceInventoryBytes
            if (
                $terminal.evidence_inventory_count -ne $inventoryItems.Count -or
                $terminal.evidence_inventory_sha256 -cne $expectedInventorySha256 -or
                $terminal.evidence_schema_inventory_sha256 -cne
                    (Get-IrS1CanonicalSha256 -Value $schemaInventory)
            ) {
                throw "IR-S1 terminal is not bound to the exact sealed inventory."
            }

            $expectedFinalBatchSha256 = if ($isTimeoutScenario) {
                [string]$timeoutRecord.durable_batch_chain_sha256
            }
            else {
                [string]$priorBatchSha256
            }
            $expectedTotalBatches = if (
                $isTimeoutScenario -and
                $timeoutRecord.uncommitted_tail_disposition -ceq
                    "FLUSH_CROSSED_DEADLINE_NOT_ADMITTED"
            ) {
                $continuousPaths.Count - 1
            }
            else {
                $continuousPaths.Count
            }
            $expectedTotalSamples = $totalContinuousSamples
            if (
                $isTimeoutScenario -and
                $timeoutRecord.uncommitted_tail_disposition -ceq
                    "PREDEADLINE_UNCOMMITTED_DIAGNOSTIC"
            ) {
                $expectedTotalSamples += [int]$timeoutRecord.uncommitted_tail_count
            }
            if (
                $terminal.final_continuous_batch_sha256 -cne $expectedFinalBatchSha256 -or
                $terminal.total_continuous_batches -ne $expectedTotalBatches -or
                $terminal.total_continuous_samples -ne $expectedTotalSamples
            ) {
                throw "IR-S1 terminal does not bind the admitted continuous-evidence chain."
            }

            $outputManifestBytes = Read-IrS1GuardedBoundaryBytes `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $outputManifestPath
            $outputManifest = [System.Text.Encoding]::UTF8.GetString(
                $outputManifestBytes
            ) | ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $outputManifest -Expected @(
                "aggregate_handle_peak_with_auxiliary",
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "broker_stderr_byte_count",
                "broker_stderr_sha256",
                "broker_stdout_byte_count",
                "broker_stdout_sha256",
                "broker_registry_peak",
                "capacity_contract_sha256",
                "capacity_fixture_command_count",
                "capacity_fixture_samples_per_command",
                "capacity_fixture_total_batches",
                "capacity_fixture_total_samples",
                "command_output_count",
                "command_outputs",
                "coordinator_registry_peak",
                "evidence_inventory_byte_count",
                "evidence_inventory_sha256",
                "evidence_schema_inventory_sha256",
                "final_continuous_batch_sha256",
                "publication_stage",
                "record_contract_manifest_sha256",
                "schema",
                "terminal_byte_count",
                "terminal_sha256",
                "terminal_slot_token",
                "total_continuous_batches",
                "total_continuous_samples"
            ) -Label "output manifest"
            Assert-IrS1AuthorizationBinding -Record $outputManifest -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $terminalBytes = Read-IrS1GuardedBoundaryBytes `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $terminalPath
            if (
                $outputManifest.schema -cne "mrie.ir_s1_rehearsal_output_manifest.v3" -or
                $outputManifest.publication_stage -cne "OUTPUT_WRITTEN" -or
                $outputManifest.capacity_contract_sha256 -cne
                    $payload.capacity_contract_sha256 -or
                $outputManifest.evidence_inventory_byte_count -ne
                    $evidenceInventoryBytes.Length -or
                $outputManifest.evidence_inventory_sha256 -cne $expectedInventorySha256 -or
                $outputManifest.evidence_schema_inventory_sha256 -cne
                    $terminal.evidence_schema_inventory_sha256 -or
                $outputManifest.final_continuous_batch_sha256 -cne
                    $terminal.final_continuous_batch_sha256 -or
                $outputManifest.total_continuous_batches -ne
                    $terminal.total_continuous_batches -or
                $outputManifest.total_continuous_samples -ne
                    $terminal.total_continuous_samples -or
                $outputManifest.record_contract_manifest_sha256 -cne
                    $payload.record_contract_manifest_sha256 -or
                $outputManifest.terminal_byte_count -ne $terminalBytes.Length -or
                $outputManifest.terminal_sha256 -cne (Get-IrS1Sha256 -Bytes $terminalBytes) -or
                @($outputManifest.command_outputs).Count -ne
                    $outputManifest.command_output_count -or
                $outputManifest.command_output_count -gt 2
            ) {
                throw "IR-S1 output manifest v3 does not close the publication state machine."
            }
            if (
                $outputManifest.broker_registry_peak -gt 81 -or
                $outputManifest.coordinator_registry_peak -gt 128 -or
                $outputManifest.aggregate_handle_peak_with_auxiliary -ne (
                    $outputManifest.broker_registry_peak +
                    $outputManifest.coordinator_registry_peak + 32
                ) -or
                $outputManifest.aggregate_handle_peak_with_auxiliary -gt 288 -or
                $outputManifest.capacity_fixture_command_count -ne
                    $terminal.capacity_fixture_command_count -or
                $outputManifest.capacity_fixture_samples_per_command -ne
                    $terminal.capacity_fixture_samples_per_command -or
                $outputManifest.capacity_fixture_total_batches -ne
                    $terminal.capacity_fixture_total_batches -or
                $outputManifest.capacity_fixture_total_samples -ne
                    $terminal.capacity_fixture_total_samples
            ) {
                throw "IR-S1 output manifest v3 handle or fixture totals are invalid."
            }
            if ($isCapacityFixture -and (
                $outputManifest.broker_registry_peak -ne 66 -or
                $outputManifest.coordinator_registry_peak -ne 56 -or
                $outputManifest.aggregate_handle_peak_with_auxiliary -ne 154
            )) {
                throw "IR-S1 capacity fixture handle peaks do not match the proven exact envelope."
            }
            if ($isTimeoutScenario) {
                $expectedTimeoutTerminalReason = switch ($scenario) {
                    "command_timeout" { "COMMAND_TIMEOUT_CONTAINED" }
                    "hung_ordinary_command" { "UNIVERSAL_COMMAND_TIMEOUT_CONTAINED" }
                    "deadline_cadence_collision" { "DEADLINE_CADENCE_COLLISION_CONTAINED" }
                    "completion_handoff_deadline_crossing" { "COMPLETION_HANDOFF_DEADLINE_CONTAINED" }
                    "deadline_revalidation_crossing" { "DEADLINE_REVALIDATION_CROSSING_CONTAINED" }
                    "delayed_permit_consumption" { "DELAYED_PERMIT_CONSUMPTION_CONTAINED" }
                    "batch_flush_deadline_crossing" { "BATCH_FLUSH_DEADLINE_CROSSING_CONTAINED" }
                    "next_deadline_transition_pause" { "NEXT_DEADLINE_TRANSITION_PAUSE_CONTAINED" }
                    "posttermination_observation_failure" { "POSTTERMINATION_OBSERVATION_FAILURE_RECOVERED" }
                }
                if ($terminal.terminal_reason -cne $expectedTimeoutTerminalReason) {
                    throw "IR-S1 timeout terminal reason is not exactly classified."
                }
            }

            $conservativeScenarios = @(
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
            $noInstanceScenarios = @("stale_state", "parent_death_before_barrier")
            $isConservative = $scenario -cin $conservativeScenarios
            $expectedRemaining = if ($scenario -ceq "mutate_then_throw") {
                1
            }
            elseif ($isConservative) {
                2
            }
            else {
                0
            }
            $expectedDisposition = if ($isConservative) {
                "CONSERVATIVE_RESIDUAL_RETAINED"
            }
            elseif ($scenario -cin $noInstanceScenarios) {
                "NO_INSTANCES_CREATED"
            }
            else {
                "EXACT_INSTANCES_REMOVED"
            }
            $fakeCleanup = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $fakeCleanupPath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $fakeCleanup -Expected @(
                "active_processes_before_cleanup",
                "authorization_envelope_sha256",
                "authorization_id",
                "authorization_payload_sha256",
                "disposition",
                "exact_fake_instances_removed",
                "exact_fake_instances_remaining",
                "ledger_sequence",
                "reconciled_backend_sha256",
                "reconciled_disposition_sequences",
                "reconciled_filters_sha256",
                "reconciled_instance_ids",
                "reconciled_profiles_sha256",
                "reconciled_rule_filter_fingerprint_sha256",
                "reconciled_rules_sha256",
                "reconciled_service_profile_fingerprint_sha256",
                "reconciled_services_sha256",
                "reconciliation_basis",
                "schema",
                "timeout_deadline_monotonic_ticks",
                "timeout_evidence_sha256",
                "timeout_last_admitted_cadence_sequence",
                "timeout_observed_monotonic_ticks",
                "timeout_post_deadline_sample_admitted",
                "timeout_post_deadline_terminal_outcome_admitted",
                "timeout_reason",
                "timeout_scheduled_monotonic_ticks"
            ) -Label "fake-policy cleanup"
            Assert-IrS1AuthorizationBinding -Record $fakeCleanup -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $expectedRemoved = if ($expectedDisposition -ceq "EXACT_INSTANCES_REMOVED") {
                2
            }
            else {
                0
            }
            if (
                $fakeCleanup.schema -cne "mrie.ir_s1_fake_policy_cleanup.v4" -or
                $fakeCleanup.active_processes_before_cleanup -ne 0 -or
                $fakeCleanup.disposition -cne $expectedDisposition -or
                $fakeCleanup.exact_fake_instances_remaining -ne $expectedRemaining -or
                $fakeCleanup.exact_fake_instances_removed -ne $expectedRemoved -or
                $terminal.fake_cleanup_disposition -cne $expectedDisposition -or
                $terminal.fake_instances_remaining -ne $isConservative -or
                $terminal.fake_instance_count_remaining -ne $expectedRemaining -or
                $terminal.mutate_then_throw_conservative -ne (
                    $scenario -ceq "mutate_then_throw"
                ) -or
                $allEvidencePathSet.Contains($fakeBackendPath) -ne $isConservative
            ) {
                throw "IR-S1 exact terminal cleanup matrix is inconsistent."
            }
            Assert-IrS1TimeoutPropagation -Record $fakeCleanup -IsTimeoutScenario $isTimeoutScenario -TimeoutRecord $timeoutRecord -TimeoutSha256 $timeoutSha256

            $brokerCleanupReadyPath = Join-Path $stateDirectory "broker-cleanup-ready.json"
            if (-not $allEvidencePathSet.Contains($brokerCleanupReadyPath)) {
                throw "IR-S1 broker cleanup-ready evidence is unavailable."
            }
            $brokerCleanupReady = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $brokerCleanupReadyPath |
                    ConvertFrom-Json
            Assert-IrS1ExactProperties -Value $brokerCleanupReady -Expected @(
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
            ) -Label "broker cleanup-ready"
            Assert-IrS1AuthorizationBinding -Record $brokerCleanupReady -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
            $cleanupReconciliation = $brokerCleanupReady.job_reconciliation_receipt
            Assert-IrS1JobReconciliationReceipt `
                -Receipt $cleanupReconciliation `
                -Purpose "OPERATIONAL_CONTAINMENT" `
                -ExitCode 197 `
                -FirstObservationFailed ($scenario -ceq "posttermination_observation_failure")
            if (
                $brokerCleanupReady.schema -cne "mrie.ir_s1_broker_cleanup_ready.v3" -or
                $brokerCleanupReady.active_processes -ne 0 -or
                $brokerCleanupReady.fake_cleanup_disposition -cne $expectedDisposition -or
                $brokerCleanupReady.fake_instances_remaining -ne $expectedRemaining -or
                $brokerCleanupReady.job_reconciliation_receipt_sha256 -cne
                    (Get-IrS1CanonicalSha256 -Value $cleanupReconciliation)
            ) {
                throw "IR-S1 broker cleanup-ready v3 does not match final cleanup."
            }
            Assert-IrS1TimeoutPropagation -Record $brokerCleanupReady -IsTimeoutScenario $isTimeoutScenario -TimeoutRecord $timeoutRecord -TimeoutSha256 $timeoutSha256
            if (
                $terminal.job_reconciliation_receipt_sha256 -cne
                    $brokerCleanupReady.job_reconciliation_receipt_sha256
            ) { throw "IR-S1 terminal permit and reconciliation correlation is invalid." }

            $monitorOverrunPaths = @(
                $allEvidencePaths |
                    Where-Object {
                        [System.IO.Path]::GetFileName($_) -like
                            "monitor-overrun-observed-*.json"
                    }
            )
            if ($scenario -ceq "monitor_overrun") {
                if (
                    $monitorOverrunPaths.Count -ne 1 -or
                    [System.IO.Path]::GetFileName($monitorOverrunPaths[0]) -cne (
                        "monitor-overrun-observed-0001.json"
                    )
                ) {
                    throw "IR-S1 monitor-overrun evidence cardinality is invalid."
                }
                $monitorOverrun = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $monitorOverrunPaths[0] |
                        ConvertFrom-Json
                Assert-IrS1ExactProperties -Value $monitorOverrun -Expected @(
                    "authorization_envelope_sha256",
                    "authorization_id",
                    "authorization_payload_sha256",
                    "active_processes_at_terminal_observation",
                    "cadence_milliseconds",
                    "cadence_ticks",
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
                    "capacity_contract_sha256",
                    "schema",
                    "termination_exit_code"
                ) -Label "monitor overrun"
                Assert-IrS1AuthorizationBinding -Record $monitorOverrun -AuthorizationId $authorizationId -AuthorizationEnvelopeSha256 $authorizationEnvelopeSha256 -AuthorizationPayloadSha256 $authorizationPayloadSha256
                if (-not $deadlineRecords.ContainsKey("0001")) {
                    throw "IR-S1 monitor-overrun evidence lacks its command deadline."
                }
                $monitorDeadline = $deadlineRecords["0001"]
                if (
                    $monitorOverrun.schema -cne "mrie.ir_s1_monitor_overrun.v6" -or
                    $monitorOverrun.capacity_contract_sha256 -cne $payload.capacity_contract_sha256 -or
                    $monitorOverrun.command_ordinal -ne 1 -or
                    $monitorOverrun.cadence_milliseconds -ne 500 -or
                    [long]$monitorOverrun.cadence_ticks -le 0 -or
                    $monitorOverrun.command_deadline_sha256 -cne
                        [string]$monitorDeadline.Sha256 -or
                    $monitorOverrun.command_deadline_monotonic_ticks -cne
                        [string]$monitorDeadline.Record.deadline_monotonic_ticks -or
                    $monitorOverrun.deadline_precedence_checked -ne $true -or
                    $monitorOverrun.last_admitted_cadence_sequence -ne $totalContinuousSamples -or
                    $continuousPaths.Count -ne 1 -or
                    $totalContinuousSamples -ne 10 -or
                    [long]$monitorOverrun.missed_interval_deadline_ticks -ne
                        ([long]$monitorOverrun.scheduled_monotonic_ticks +
                            [long]$monitorOverrun.cadence_ticks) -or
                    [long]$monitorOverrun.observed_monotonic_ticks -lt
                        [long]$monitorOverrun.missed_interval_deadline_ticks -or
                    [long]$monitorOverrun.observed_monotonic_ticks -ge
                        [long]$monitorDeadline.Record.deadline_monotonic_ticks -or
                    $monitorOverrun.sample_admitted -ne $false -or
                    $monitorOverrun.active_processes_at_terminal_observation -ne 0 -or
                    $monitorOverrun.fixture_child_terminated -ne $true -or
                    $monitorOverrun.termination_exit_code -ne 409 -or
                    $monitorOverrun.observed_terminal_signal -cne "CHILD_EXITED"
                ) {
                    throw "IR-S1 monitor-overrun v6 deadline evidence is invalid."
                }
            }
            elseif ($monitorOverrunPaths.Count -ne 0) {
                throw "IR-S1 monitor-overrun evidence exists outside its exact scenario."
            }
        }

        $mutationIntentPath = Join-Path $stateDirectory "mutation-intent.json"
        $pendingDispositionPaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like "rule-disposition-*.json"
                } |
                Sort-Object
        )
        $finalSuccessPaths = @(
            $allEvidencePaths |
                Where-Object {
                    [System.IO.Path]::GetFileName($_) -like "rule-final-success-*.json"
                } |
                Sort-Object
        )
        $noDispositionScenarios = @(
            "authorization_file_mismatch",
            "identity_manifest_mismatch",
            "parent_death_before_barrier",
            "stale_state"
        )
        if ($scenario -cin $noDispositionScenarios) {
            if (
                $allEvidencePathSet.Contains($mutationIntentPath) -or
                $pendingDispositionPaths.Count -ne 0 -or
                $finalSuccessPaths.Count -ne 0
            ) {
                throw "IR-S1 no-disposition scenario contains mutation-ledger evidence."
            }
        }
        else {
            if (-not $allEvidencePathSet.Contains($mutationIntentPath)) {
                throw "IR-S1 mutation-ledger intent is unavailable."
            }
            $mutationIntent = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $mutationIntentPath |
                    ConvertFrom-Json
            $intendedOperations = @($mutationIntent.intended_operations)
            if (
                $mutationIntent.schema -cne "mrie.ir_s1_fake_mutation_intent.v3" -or
                $mutationIntent.ledger_sequence -ne 1 -or
                $mutationIntent.actual_host_boundary_authority_state -cne "NOT_GRANTED" -or
                $mutationIntent.fake_backend -cne "PROJECT_LOCAL_FAKE" -or
                $mutationIntent.simulated_disposition -cne "INTENT_RECORDED" -or
                $intendedOperations.Count -ne 2
            ) {
                throw "IR-S1 mutation-intent v3 evidence is invalid."
            }
            $expectedOperationSequences = @(2, 4)
            $filterSchemas = @{
                address = "mrie.ir_s1_fake_address_filter.v1"
                application = "mrie.ir_s1_fake_application_filter.v1"
                interface_type = "mrie.ir_s1_fake_interface_type_filter.v1"
                port_protocol = "mrie.ir_s1_fake_port_protocol_filter.v1"
                profile = "mrie.ir_s1_fake_profile_filter.v1"
                security = "mrie.ir_s1_fake_security_filter.v1"
                service = "mrie.ir_s1_fake_service_filter.v1"
            }
            foreach ($operationIndex in 0..1) {
                $operation = $intendedOperations[$operationIndex]
                if (
                    $operation.schema -cne "mrie.ir_s1_fake_mutation_operation.v1" -or
                    $operation.ledger_sequence -ne $expectedOperationSequences[$operationIndex] -or
                    $operation.active_store_projection.schema -cne (
                        "mrie.ir_s1_fake_active_store_rule.v1"
                    ) -or
                    $operation.effective_policy.schema -cne (
                        "mrie.ir_s1_fake_effective_policy.v1"
                    ) -or
                    $operation.policy_source.schema -cne "mrie.ir_s1_fake_policy_source.v1" -or
                    $operation.policy_store.schema -cne "mrie.ir_s1_fake_policy_store.v1" -or
                    @($operation.profiles).Count -ne 3 -or
                    @($operation.profiles | Where-Object {
                        $_.schema -cne "mrie.ir_s1_fake_firewall_profile.v1"
                    }).Count -ne 0
                ) {
                    throw "IR-S1 intended mutation is not production-shaped fake policy evidence."
                }
                foreach ($filterName in $filterSchemas.Keys) {
                    $filterRecords = @($operation.filters.PSObject.Properties[$filterName].Value)
                    $expectedFilterCount = if ($filterName -ceq "profile") { 3 } else { 1 }
                    if (
                        $filterRecords.Count -ne $expectedFilterCount -or
                        @($filterRecords | Where-Object {
                            $_.schema -cne [string]$filterSchemas[$filterName]
                        }).Count -ne 0
                    ) {
                        throw "IR-S1 intended mutation contains an invalid fake-policy filter schema."
                    }
                }
            }

            $expectedFamilies = if ($scenario -ceq "mutate_then_throw") {
                @("ipv4")
            }
            else {
                @("ipv4", "ipv6")
            }
            $expectedFinalCount = if ($scenario -ceq "mutate_then_throw") { 0 } else { 2 }
            if (
                $pendingDispositionPaths.Count -ne $expectedFamilies.Count -or
                $finalSuccessPaths.Count -ne $expectedFinalCount
            ) {
                throw "IR-S1 pending/final mutation-ledger cardinality is invalid."
            }
            for ($familyIndex = 0; $familyIndex -lt $expectedFamilies.Count; $familyIndex++) {
                $family = [string]$expectedFamilies[$familyIndex]
                $familyUpper = $family.ToUpperInvariant()
                $operation = $intendedOperations[$familyIndex]
                $pendingPath = Join-Path $stateDirectory "rule-disposition-$family.json"
                if (-not $allEvidencePathSet.Contains($pendingPath)) {
                    throw "IR-S1 pending mutation disposition is unavailable."
                }
                $pending = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $pendingPath |
                        ConvertFrom-Json
                if (
                    $pending.schema -cne "mrie.ir_s1_fake_rule_disposition.v3" -or
                    $pending.ledger_sequence -ne $expectedOperationSequences[$familyIndex] -or
                    $pending.address_family -cne $familyUpper -or
                    $pending.disposition -cne "PENDING_OR_UNKNOWN" -or
                    $pending.possible_mutation -ne $true -or
                    (ConvertTo-Json -InputObject $pending.intended_operation -Compress -Depth 12) -cne (
                        ConvertTo-Json -InputObject $operation -Compress -Depth 12
                    )
                ) {
                    throw "IR-S1 pending mutation disposition v3 is invalid."
                }
                if ($scenario -ceq "mutate_then_throw") {
                    continue
                }
                $finalPath = Join-Path $stateDirectory "rule-final-success-$family.json"
                if (-not $allEvidencePathSet.Contains($finalPath)) {
                    throw "IR-S1 final mutation success evidence is unavailable."
                }
                $finalSuccess = Read-IrS1GuardedBoundaryText `
                    -GuardedBoundaryEntries $GuardedBoundaryEntries `
                    -Path $finalPath |
                        ConvertFrom-Json
                if (
                    $finalSuccess.schema -cne "mrie.ir_s1_fake_rule_final_success.v1" -or
                    $finalSuccess.ledger_sequence -ne ($pending.ledger_sequence + 1) -or
                    $finalSuccess.pending_ledger_sequence -ne $pending.ledger_sequence -or
                    $finalSuccess.pending_disposition_sha256 -cne (
                        Get-IrS1GuardedBoundaryFileSha256 `
                            -GuardedBoundaryEntries $GuardedBoundaryEntries `
                            -Path $pendingPath
                    ) -or
                    $finalSuccess.address_family -cne $familyUpper -or
                    $finalSuccess.disposition -cne "CREATED_EXACT_FAKE_RULE" -or
                    (ConvertTo-Json -InputObject $finalSuccess.intended_operation -Compress -Depth 12) -cne (
                        ConvertTo-Json -InputObject $operation -Compress -Depth 12
                    )
                ) {
                    throw "IR-S1 final mutation success does not close its pending v3 disposition."
                }
            }
        }

        foreach ($jsonPath in @($allEvidencePaths | Where-Object {
            [System.IO.Path]::GetFileName($_) -like "*.json"
        })) {
            $record = Read-IrS1GuardedBoundaryText `
                -GuardedBoundaryEntries $GuardedBoundaryEntries `
                -Path $jsonPath |
                    ConvertFrom-Json
            foreach ($pidField in @("broker_pid", "coordinator_pid", "process_id")) {
                $pidProperty = $record.PSObject.Properties[$pidField]
                if ($null -eq $pidProperty) {
                    continue
                }
                if (
                    $pidProperty.Value -isnot [int] -and
                    $pidProperty.Value -isnot [long]
                ) {
                    throw "IR-S1 evidence contains a malformed process identifier."
                }
                $processId = [long]$pidProperty.Value
                if ($processId -le 0 -or $processId -gt [int]::MaxValue) {
                    throw "IR-S1 evidence contains an out-of-range process identifier."
                }
                try {
                    $process = [System.Diagnostics.Process]::GetProcessById([int]$processId)
                }
                catch [System.ArgumentException] {
                    $process = $null
                }
                if ($null -ne $process) {
                    $process.Dispose()
                    throw "IR-S1 evidence references a process that is still active."
                }
            }
        }
        Assert-IrS1GuardedBoundaryStateSnapshot `
            -GuardedBoundaryEntries $GuardedBoundaryEntries `
            -DirectoryPath $stateDirectory `
            -ExpectedFilePaths $allEvidencePaths
    }
    Assert-IrS1GuardedBoundaryTreeSnapshot `
        -GuardedBoundaryEntries $GuardedBoundaryEntries `
        -RootPath $boundaryBase
}

Push-Location -LiteralPath $projectRoot
try {
    $pathGuardSource = @'
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public sealed class MrieGuardedPath
{
    public string Path { get; private set; }
    public bool IsDirectory { get; private set; }

    public MrieGuardedPath(string path, bool isDirectory)
    {
        Path = path;
        IsDirectory = isDirectory;
    }
}

public sealed class MrieGuardTreeResult
{
    public List<SafeFileHandle> Handles { get; private set; }
    public List<MrieGuardedPath> Entries { get; private set; }

    public MrieGuardTreeResult()
    {
        Handles = new List<SafeFileHandle>();
        Entries = new List<MrieGuardedPath>();
    }
}

public static class MriePathGuard
{
    private const uint GenericRead = 0x80000000;
    private const uint ShareRead = 0x00000001;
    private const uint OpenExisting = 3;
    private const uint AttributeDirectory = 0x00000010;
    private const uint AttributeReparsePoint = 0x00000400;
    private const uint BackupSemantics = 0x02000000;
    private const uint OpenReparsePoint = 0x00200000;

    [StructLayout(LayoutKind.Sequential)]
    private struct ByHandleFileInformation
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
        out ByHandleFileInformation information);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern uint GetFinalPathNameByHandle(
        SafeFileHandle handle,
        StringBuilder path,
        uint capacity,
        uint flags);

    private static string NormalizeHandlePath(string value)
    {
        if (value.StartsWith(@"\\?\UNC\", StringComparison.OrdinalIgnoreCase))
            value = @"\\" + value.Substring(8);
        else if (value.StartsWith(@"\\?\", StringComparison.OrdinalIgnoreCase))
            value = value.Substring(4);
        return Path.GetFullPath(value).TrimEnd(Path.DirectorySeparatorChar);
    }

    public static SafeFileHandle OpenAndValidate(string path, bool directory)
    {
        uint desiredAccess = GenericRead;
        uint shareMode = ShareRead;
        uint flags = OpenReparsePoint | (directory ? BackupSemantics : 0);
        SafeFileHandle handle = CreateFile(
            path,
            desiredAccess,
            shareMode,
            IntPtr.Zero,
            OpenExisting,
            flags,
            IntPtr.Zero);
        if (handle.IsInvalid)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        try
        {
            ByHandleFileInformation information;
            if (!GetFileInformationByHandle(handle, out information))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            bool actualDirectory = (information.FileAttributes & AttributeDirectory) != 0;
            if ((information.FileAttributes & AttributeReparsePoint) != 0 || actualDirectory != directory)
                throw new InvalidOperationException("Guarded path is linked or has the wrong type.");
            if (!actualDirectory && information.NumberOfLinks != 1)
                throw new InvalidOperationException("Guarded file has more than one filesystem name.");

            StringBuilder buffer = new StringBuilder(32768);
            uint length = GetFinalPathNameByHandle(handle, buffer, (uint)buffer.Capacity, 0);
            if (length == 0 || length >= buffer.Capacity)
                throw new Win32Exception(Marshal.GetLastWin32Error());
            string expected = Path.GetFullPath(path).TrimEnd(Path.DirectorySeparatorChar);
            string opened = NormalizeHandlePath(buffer.ToString());
            if (!String.Equals(expected, opened, StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Guarded path changed identity or location.");
            return handle;
        }
        catch
        {
            handle.Dispose();
            throw;
        }
    }

    public static List<SafeFileHandle> GuardTree(string root)
    {
        var handles = new List<SafeFileHandle>();
        var pending = new Stack<string>();
        pending.Push(root);
        try
        {
            while (pending.Count != 0)
            {
                string path = pending.Pop();
                FileAttributes attributes = File.GetAttributes(path);
                bool directory = (attributes & FileAttributes.Directory) != 0;
                SafeFileHandle handle = OpenAndValidate(path, directory);
                handles.Add(handle);
                if (directory)
                {
                    foreach (string entry in Directory.EnumerateFileSystemEntries(path))
                        pending.Push(entry);
                }
            }
            return handles;
        }
        catch
        {
            foreach (SafeFileHandle handle in handles)
                handle.Dispose();
            throw;
        }
    }

    public static MrieGuardTreeResult GuardTreeWithInventory(string root)
    {
        var result = new MrieGuardTreeResult();
        var pending = new Stack<string>();
        pending.Push(root);
        try
        {
            while (pending.Count != 0)
            {
                string path = pending.Pop();
                FileAttributes attributes = File.GetAttributes(path);
                bool directory = (attributes & FileAttributes.Directory) != 0;
                SafeFileHandle handle = OpenAndValidate(path, directory);
                result.Handles.Add(handle);
                result.Entries.Add(new MrieGuardedPath(Path.GetFullPath(path), directory));
                if (directory)
                {
                    foreach (string entry in Directory.EnumerateFileSystemEntries(path))
                        pending.Push(entry);
                }
            }
            return result;
        }
        catch
        {
            foreach (SafeFileHandle handle in result.Handles)
                handle.Dispose();
            throw;
        }
    }
}
'@
    if (-not ("MriePathGuard" -as [type])) {
        Add-Type -TypeDefinition $pathGuardSource -Language CSharp
    }

    # Keep exact, non-reparse, unique-file read locks on the authorized root,
    # source tree, and virtual environment for every Python invocation. The
    # read-only sharing mode permits imports while denying replacement/writes.
    $guardHandles += [MriePathGuard]::OpenAndValidate($projectRoot, $true)
    $venvGuard = [MriePathGuard]::GuardTreeWithInventory($venvRoot)
    $guardHandles += @($venvGuard.Handles)
    $sourceGuard = [MriePathGuard]::GuardTreeWithInventory($sourceRoot)
    $guardHandles += @($sourceGuard.Handles)
    if ($IrS1OfflineVerification) {
        $scriptsRoot = Join-Path $projectRoot "scripts"
        $scriptsGuard = [MriePathGuard]::GuardTreeWithInventory($scriptsRoot)
        $guardHandles += @($scriptsGuard.Handles)
        $testsRoot = Join-Path $projectRoot "tests"
        $testsGuard = [MriePathGuard]::GuardTreeWithInventory($testsRoot)
        $guardHandles += @($testsGuard.Handles)
        Assert-IrS1CanonicalJsonKnownAnswers
        Test-IrS1EntryContracts
        $irS1BoundaryBase = Join-Path $projectRoot "reports\ir-s1-boundary"
        $irS1GuardedBoundaryEntries =
            [System.Collections.Generic.Dictionary[string, bool]]::new(
                [System.StringComparer]::OrdinalIgnoreCase
            )
        if ([System.IO.Directory]::Exists($irS1BoundaryBase)) {
            $irS1BoundaryGuard = [MriePathGuard]::GuardTreeWithInventory($irS1BoundaryBase)
            $guardHandles += @($irS1BoundaryGuard.Handles)
            foreach ($guardedEntry in $irS1BoundaryGuard.Entries) {
                $guardedPath = [System.IO.Path]::GetFullPath(
                    [string]$guardedEntry.Path
                ).TrimEnd([System.IO.Path]::DirectorySeparatorChar)
                if ($irS1GuardedBoundaryEntries.ContainsKey($guardedPath)) {
                    throw "IR-S1 retained pre-read inventory contains a duplicate path."
                }
                $irS1GuardedBoundaryEntries.Add(
                    $guardedPath,
                    [bool]$guardedEntry.IsDirectory
                )
            }
        }
        Test-IrS1CleanState -GuardedBoundaryEntries $irS1GuardedBoundaryEntries
    }
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        throw "MRIE virtual environment is unavailable."
    }
    if (-not (Test-Path -LiteralPath $venvSitePackages -PathType Container)) {
        throw "MRIE virtual-environment packages are unavailable."
    }
    $pthFiles = @([System.IO.Directory]::EnumerateFiles(
        (Join-Path $venvRoot "Scripts"),
        "*._pth",
        [System.IO.SearchOption]::TopDirectoryOnly
    ))
    if ($pthFiles.Count -ne 0) {
        throw "Python path-override files are prohibited in the MRIE virtual environment."
    }

    $status = @(& git status --porcelain=v1)
    if ($LASTEXITCODE -ne 0) { throw "Git status could not be read." }
    if ($RequireClean -and $status.Count -ne 0) {
        throw "Security verification requires a clean worktree."
    }

    $branch = (& git branch --show-current).Trim()
    if ($LASTEXITCODE -ne 0 -or $branch -cne "main") {
        throw "Security verification requires the main branch."
    }
    $remotes = @(& git remote)
    if ($LASTEXITCODE -ne 0 -or $remotes.Count -ne 0) {
        throw "Security verification requires no Git remote."
    }
    if (Test-Path -LiteralPath (Join-Path $projectRoot ".gitmodules")) {
        throw "Git submodules are prohibited."
    }

    $attributesPath = Join-Path $projectRoot ".gitattributes"
    $attributesText = [System.IO.File]::ReadAllText($attributesPath, $utf8)
    if (
        $attributesText.Length -eq 0 -or
        $attributesText[0] -eq [char]0xFEFF -or
        $attributesText.Contains("`r") -or
        -not $attributesText.EndsWith("`n", [StringComparison]::Ordinal)
    ) {
        throw "Git attributes must be strict UTF-8 with LF endings and no BOM."
    }
    $helperEnvelopeAttributeRule = (
        "/$helperEnvelopeRelativePath " +
        "-text -eol -filter -diff -merge -ident -working-tree-encoding"
    )
    $helperDllAttributeRule = (
        "/$helperDllRelativePath " +
        "-text -eol -filter -diff -merge -ident -working-tree-encoding"
    )
    $attributeLines = @($attributesText.Split("`n"))
    if (@($attributeLines | Where-Object { $_ -ceq $helperEnvelopeAttributeRule }).Count -ne 1) {
        throw "The exact helper-envelope Git-attribute rule is missing or duplicated."
    }
    if (@($attributeLines | Where-Object { $_ -ceq $helperDllAttributeRule }).Count -ne 1) {
        throw "The exact helper-DLL Git-attribute rule is missing or duplicated."
    }
    $genericDllAttributeRules = @(
        $attributeLines | Where-Object {
            $line = $_.Trim()
            $line.Length -ne 0 -and
            -not $line.StartsWith("#", [StringComparison]::Ordinal) -and
            $line -cmatch '(^|/)\*\.dll(?:\s|$)'
        }
    )
    if ($genericDllAttributeRules.Count -ne 0) {
        throw "Extension-wide DLL Git attributes are prohibited."
    }

    $helperAttributeNames = @(
        "text",
        "eol",
        "filter",
        "diff",
        "merge",
        "ident",
        "working-tree-encoding"
    )
    $effectiveHelperAttributes = @(
        & git check-attr @helperAttributeNames -- `
            $helperEnvelopeRelativePath `
            $helperDllRelativePath
    )
    if ($LASTEXITCODE -ne 0) {
        throw "Effective helper Git attributes could not be resolved."
    }
    $expectedEffectiveHelperAttributes = @(
        foreach ($helperAttributePath in @($helperEnvelopeRelativePath, $helperDllRelativePath)) {
            foreach ($helperAttributeName in $helperAttributeNames) {
                "${helperAttributePath}: ${helperAttributeName}: unset"
            }
        }
    )
    if ($effectiveHelperAttributes.Count -ne $expectedEffectiveHelperAttributes.Count) {
        throw "Effective helper Git attributes are incomplete."
    }
    for ($attributeIndex = 0; $attributeIndex -lt $expectedEffectiveHelperAttributes.Count; $attributeIndex += 1) {
        if (-not [string]::Equals(
                [string]$effectiveHelperAttributes[$attributeIndex],
                [string]$expectedEffectiveHelperAttributes[$attributeIndex],
                [StringComparison]::Ordinal
            )) {
            throw "A later Git-attribute rule overrides the exact helper path contract."
        }
    }

    $worktreeOutput = @(& git worktree list --porcelain)
    if ($LASTEXITCODE -ne 0) { throw "Git worktree topology could not be read." }
    $worktreeCount = @($worktreeOutput | Where-Object { $_ -like "worktree *" }).Count
    if ($worktreeCount -ne 1) { throw "Exactly one MRIE worktree is required." }

    if (Test-Path -LiteralPath $reproductionBackup) {
        $backupItem = Get-Item -LiteralPath $reproductionBackup -Force
        if (-not $AllowReproductionBackup -or -not $backupItem.PSIsContainer -or $backupItem.LinkType) {
            throw "Unexpected Phase 1D reproduction backup exists."
        }
    }

    $trackedFiles = @(& git ls-files)
    if ($LASTEXITCODE -ne 0 -or $trackedFiles.Count -eq 0) {
        throw "Tracked-file inventory is unavailable."
    }
    $forbiddenTracked = @(
        $trackedFiles | Where-Object {
            $normalized = $_.Replace("\", "/")
            ($normalized -match "(^|/)\.env($|\.)" -and $normalized -cne ".env.example") -or
            $normalized -match "(?i)\.(duckdb|wal|parquet|arrow|feather|pem|key|pfx|p12|bak|backup)$" -or
            (
                $normalized -match "^data/(cache|raw|silver|gold|quarantine)/" -and
                $normalized -notmatch "/\.gitkeep$"
            )
        }
    )
    if ($forbiddenTracked.Count -ne 0) {
        throw "Forbidden tracked artifact(s): $($forbiddenTracked -join ', ')."
    }

    $normalizedTrackedFiles = @(
        $trackedFiles | ForEach-Object { $_.Replace("\", "/") }
    )
    $trackedDllFiles = @(
        $normalizedTrackedFiles | Where-Object {
            [regex]::IsMatch([string]$_, '(?i)\.dll\z')
        }
    )
    if ($trackedDllFiles.Count -gt 1 -or
        ($trackedDllFiles.Count -eq 1 -and $trackedDllFiles[0] -cne $helperDllRelativePath)) {
        throw "A tracked DLL outside the exact helper path is prohibited."
    }
    if ($helperGatePins.state -ceq "ACCEPTED" -and $trackedDllFiles.Count -ne 1) {
        throw "The accepted helper DLL tracked inventory is incomplete."
    }
    $helperControlledPaths = @(
        $helperEnvelopeRelativePath,
        $helperSourceRelativePath,
        $helperDllRelativePath,
        $helperProvenanceRelativePath
    )
    foreach ($helperControlledPath in $helperControlledPaths) {
        $helperControlledFullPath = Join-Path $projectRoot ($helperControlledPath.Replace("/", "\"))
        $helperControlledTracked = @(
            $normalizedTrackedFiles | Where-Object { $_ -ceq $helperControlledPath }
        ).Count -eq 1
        if ((Test-Path -LiteralPath $helperControlledFullPath) -and -not $helperControlledTracked) {
            throw "Untracked helper-controlled path is prohibited: '$helperControlledPath'."
        }
    }

    $trackedRuntimeSources = @(
        $trackedFiles | Where-Object {
            $_.Replace("\", "/") -match "^src/mrie/.*\.py$"
        } | ForEach-Object { $_.Replace("\", "/") } | Sort-Object -CaseSensitive
    )
    if ($trackedRuntimeSources.Count -eq 0) {
        throw "Tracked runtime-source inventory is unavailable."
    }
    $sourceRootPrefix = $sourceRoot.TrimEnd("\") + "\"
    $guardedRuntimeSources = @(
        @(
            foreach ($entry in $sourceGuard.Entries) {
                if ([bool]$entry.IsDirectory) { continue }
                $entryPath = [string]$entry.Path
                if (-not $entryPath.StartsWith(
                    $sourceRootPrefix,
                    [StringComparison]::OrdinalIgnoreCase
                )) {
                    throw "Guarded runtime-source entry escaped the source root."
                }
                $relativePath = "src/" + $entryPath.Substring(
                    $sourceRootPrefix.Length
                ).Replace("\", "/")
                if ($relativePath -cmatch "^src/mrie/.*\.py$") {
                    $relativePath
                }
            }
        ) | Sort-Object -CaseSensitive
    )
    if ($guardedRuntimeSources.Count -eq 0) {
        throw "Guarded runtime-source inventory is unavailable."
    }
    if ($guardedRuntimeSources.Count -ne $trackedRuntimeSources.Count) {
        throw "Guarded MRIE runtime-source inventory does not match Git."
    }
    for ($index = 0; $index -lt $trackedRuntimeSources.Count; $index++) {
        if (-not [String]::Equals(
            $guardedRuntimeSources[$index],
            $trackedRuntimeSources[$index],
            [StringComparison]::Ordinal
        )) {
            throw "Guarded MRIE runtime-source inventory does not match Git."
        }
    }
    $runtimeSources = @($guardedRuntimeSources)
    $sitePackagesPrefix = $venvSitePackages.TrimEnd("\") + "\"
    $sitePackageEntries = @(
        foreach ($entry in $venvGuard.Entries) {
            $entryPath = [string]$entry.Path
            if ($entryPath.StartsWith(
                $sitePackagesPrefix,
                [StringComparison]::OrdinalIgnoreCase
            )) {
                [ordered]@{
                    path = $entryPath.Substring($sitePackagesPrefix.Length).Replace("\", "/")
                    directory = [bool]$entry.IsDirectory
                }
            }
        }
    )
    if ($sitePackageEntries.Count -eq 0) {
        throw "Virtual-environment import inventory is unavailable."
    }
    $importInventoryJson = ConvertTo-Json -Compress -Depth 3 -InputObject ([ordered]@{
        mrie = @($runtimeSources)
        tracked_mrie = @($trackedRuntimeSources)
        site_packages = @($sitePackageEntries)
        tracked_files = @($trackedFiles)
    })

    & git check-ignore --quiet --no-index -- .env
    if ($LASTEXITCODE -ne 0) { throw "The project-root .env is not ignored." }
    & git check-ignore --quiet --no-index -- data/warehouse/mrie.duckdb
    if ($LASTEXITCODE -ne 0) { throw "The governed DuckDB file is not ignored." }

    $exactMrieImportBootstrap = @'
from __future__ import annotations

import importlib.abc
import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path, PurePosixPath


class _SourceOnlyLoader(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname: str) -> object:
        if fullname != self.name:
            raise ImportError("Fixed source binding does not match the requested module.")
        source = self.get_data(self.path)
        return self.source_to_code(source, self.path)


class _ExactMrieFinder(importlib.abc.MetaPathFinder):
    def __init__(
        self,
        root: Path,
        guarded_paths: object,
        tracked_paths: object,
    ) -> None:
        if not isinstance(guarded_paths, list) or not all(
            isinstance(path, str) for path in guarded_paths
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")
        if not isinstance(tracked_paths, list) or not all(
            isinstance(path, str) for path in tracked_paths
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")

        guarded_inventory = [path.replace("\\", "/") for path in guarded_paths]
        tracked_inventory = [path.replace("\\", "/") for path in tracked_paths]
        if (
            len(set(guarded_inventory)) != len(guarded_inventory)
            or len(set(tracked_inventory)) != len(tracked_inventory)
        ):
            raise SystemExit("MRIE runtime-source inventory is invalid.")
        if sorted(guarded_inventory) != sorted(tracked_inventory):
            raise SystemExit("Guarded MRIE runtime-source inventory does not match Git.")

        modules: dict[str, tuple[Path, bool]] = {}
        for normalized in guarded_inventory:
            if not normalized.startswith("src/mrie/") or not normalized.endswith(".py"):
                raise SystemExit("MRIE runtime-source inventory is invalid.")
            relative_path = PurePosixPath(normalized)
            if (
                relative_path.is_absolute()
                or ".." in relative_path.parts
                or relative_path.as_posix() != normalized
            ):
                raise SystemExit("MRIE runtime-source inventory is invalid.")
            module_parts = list(relative_path.parts[2:])
            if not module_parts or any(
                not part.isidentifier()
                for part in (*module_parts[:-1], module_parts[-1][:-3])
                if part != "__init__"
            ):
                raise SystemExit("MRIE runtime-source inventory is invalid.")

            is_package = module_parts[-1] == "__init__.py"
            if is_package:
                name_parts = module_parts[:-1]
            else:
                name_parts = [*module_parts[:-1], module_parts[-1][:-3]]
            fullname = ".".join(["mrie", *name_parts])
            source_path = root.joinpath(*relative_path.parts)
            if fullname in modules:
                raise SystemExit("MRIE runtime-source inventory is ambiguous.")
            modules[fullname] = (source_path, is_package)

        if modules.get("mrie") != (root / "src/mrie/__init__.py", True):
            raise SystemExit("MRIE package identity is absent from the runtime inventory.")
        self.modules = modules

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if fullname != "mrie" and not fullname.startswith("mrie."):
            return None
        binding = self.modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError("Unapproved MRIE module is outside the fixed inventory.")
        source_path, is_package = binding
        loader = _SourceOnlyLoader(fullname, str(source_path))
        return importlib.util.spec_from_file_location(
            fullname,
            source_path,
            loader=loader,
            submodule_search_locations=[str(source_path.parent)] if is_package else None,
        )


def _trusted_system_roots(project_root: Path, site_root: Path) -> set[str]:
    trusted_search_path: list[str] = []
    normalized_project_root = project_root.resolve(strict=False)
    normalized_site_root = site_root.resolve(strict=False)
    for raw_path in sys.path:
        if not raw_path:
            continue
        candidate = Path(raw_path).resolve(strict=False)
        if (
            candidate == normalized_project_root
            or normalized_project_root in candidate.parents
            or candidate == normalized_site_root
            or normalized_site_root in candidate.parents
            or any(
                part.casefold() in {"site-packages", "dist-packages"}
                for part in candidate.parts
            )
        ):
            continue
        trusted_search_path.append(str(candidate))

    trusted_roots: set[str] = set()
    candidate_roots = set(sys.stdlib_module_names) | set(sys.builtin_module_names)
    for root_name in candidate_roots:
        if not root_name.isidentifier():
            continue
        try:
            is_available = (
                importlib.machinery.BuiltinImporter.find_spec(root_name) is not None
                or importlib.machinery.FrozenImporter.find_spec(root_name) is not None
                or importlib.machinery.PathFinder.find_spec(
                    root_name, trusted_search_path
                )
                is not None
            )
        except (AttributeError, ImportError, OSError, ValueError):
            is_available = False
        if is_available:
            trusted_roots.add(root_name)
    return trusted_roots


class _ExactSitePackagesFinder(importlib.abc.MetaPathFinder):
    def __init__(self, project_root: Path, site_root: Path, entries: object) -> None:
        if not isinstance(entries, list):
            raise SystemExit("Virtual-environment import inventory is invalid.")

        candidates: dict[str, tuple[int, Path, bool, str]] = {}

        def add_candidate(
            fullname: str,
            priority: int,
            source_path: Path,
            is_package: bool,
            loader_kind: str,
        ) -> None:
            current = candidates.get(fullname)
            candidate = (priority, source_path, is_package, loader_kind)
            if current is None or priority < current[0]:
                candidates[fullname] = candidate
            elif priority == current[0] and candidate != current:
                raise SystemExit("Virtual-environment import inventory is ambiguous.")

        validated_entries: list[tuple[PurePosixPath, bool]] = []
        seen_paths: set[PurePosixPath] = set()
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"path", "directory"}:
                raise SystemExit("Virtual-environment import inventory is invalid.")
            raw_path = entry["path"]
            is_directory = entry["directory"]
            if not isinstance(raw_path, str) or not isinstance(is_directory, bool):
                raise SystemExit("Virtual-environment import inventory is invalid.")
            if "\\" in raw_path:
                raise SystemExit("Virtual-environment import inventory is invalid.")
            relative_path = PurePosixPath(raw_path)
            if (
                relative_path.is_absolute()
                or not relative_path.parts
                or ".." in relative_path.parts
                or relative_path in seen_paths
            ):
                raise SystemExit("Virtual-environment import inventory is invalid.")
            seen_paths.add(relative_path)
            validated_entries.append((relative_path, is_directory))

        extension_suffixes = tuple(importlib.machinery.EXTENSION_SUFFIXES)
        for relative_path, is_directory in validated_entries:
            if is_directory:
                continue
            parent_parts = relative_path.parts[:-1]
            if any(not part.isidentifier() or part == "__pycache__" for part in parent_parts):
                continue
            filename = relative_path.name
            loader_kind: str
            if filename.endswith(".py"):
                module_part = filename[:-3]
                loader_kind = "source"
                suffix_priority = 1
            else:
                matching_suffix = next(
                    (suffix for suffix in extension_suffixes if filename.endswith(suffix)),
                    None,
                )
                if matching_suffix is None:
                    continue
                module_part = filename[: -len(matching_suffix)]
                loader_kind = "extension"
                suffix_priority = 0
            if not module_part.isidentifier():
                continue

            is_package = module_part == "__init__"
            name_parts = parent_parts if is_package else (*parent_parts, module_part)
            if not name_parts:
                continue
            fullname = ".".join(name_parts)
            priority = suffix_priority if is_package else suffix_priority + 2
            add_candidate(
                fullname,
                priority,
                site_root.joinpath(*relative_path.parts),
                is_package,
                loader_kind,
            )

        for relative_path, is_directory in validated_entries:
            if not is_directory or any(
                not part.isidentifier() or part == "__pycache__"
                for part in relative_path.parts
            ):
                continue
            add_candidate(
                ".".join(relative_path.parts),
                4,
                site_root.joinpath(*relative_path.parts),
                True,
                "namespace",
            )

        self.allowed_system_roots = _trusted_system_roots(
            project_root, site_root
        ) | {"mrie"}
        excluded_roots = self.allowed_system_roots
        self.modules = {
            fullname: binding
            for fullname, binding in candidates.items()
            if fullname.partition(".")[0] not in excluded_roots
        }
        self.restricted_roots = {
            fullname.partition(".")[0] for fullname in self.modules
        }
        if not self.restricted_roots:
            raise SystemExit("Virtual-environment import inventory has no importable modules.")

    def find_spec(
        self,
        fullname: str,
        path: object = None,
        target: object = None,
    ) -> importlib.machinery.ModuleSpec | None:
        root_name = fullname.partition(".")[0]
        if root_name in self.allowed_system_roots:
            return None
        if root_name not in self.restricted_roots:
            raise ModuleNotFoundError(
                "Unapproved top-level dependency is outside the fixed inventory."
            )
        binding = self.modules.get(fullname)
        if binding is None:
            raise ModuleNotFoundError(
                "Unapproved project dependency module is outside the fixed inventory."
            )
        _, source_path, is_package, loader_kind = binding
        if loader_kind == "namespace":
            spec = importlib.machinery.ModuleSpec(fullname, loader=None, is_package=True)
            spec.submodule_search_locations = [str(source_path)]
            return spec
        if loader_kind == "extension":
            loader: importlib.abc.Loader = importlib.machinery.ExtensionFileLoader(
                fullname, str(source_path)
            )
        else:
            loader = _SourceOnlyLoader(fullname, str(source_path))
        return importlib.util.spec_from_file_location(
            fullname,
            source_path,
            loader=loader,
            submodule_search_locations=[str(source_path.parent)] if is_package else None,
        )


try:
    _import_inventory = json.loads(sys.stdin.read())
    _mrie_inventory = _import_inventory["mrie"]
    _tracked_mrie_inventory = _import_inventory["tracked_mrie"]
    _site_packages_inventory = _import_inventory["site_packages"]
except (AttributeError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
    raise SystemExit("Fixed import inventory could not be decoded.") from exc
_project_root = Path(sys.argv[1])
_exact_mrie_finder = _ExactMrieFinder(
    _project_root, _mrie_inventory, _tracked_mrie_inventory
)
_exact_site_packages_finder = _ExactSitePackagesFinder(
    _project_root,
    _project_root / ".venv/Lib/site-packages",
    _site_packages_inventory,
)
sys.meta_path.insert(0, _exact_site_packages_finder)
sys.meta_path.insert(0, _exact_mrie_finder)
'@
    $trackedContentScannerBody = @'
import base64
import binascii
import hashlib
import json
import re
from pathlib import Path

root = Path(sys.argv[1])
from mrie.errors import GovernedFileError
from mrie.paths import safe_read_bytes

expected_lock_hash = sys.argv[2]
helper_envelope_path = sys.argv[3]
helper_dll_path = sys.argv[4]
helper_source_path = sys.argv[5]
helper_provenance_path = sys.argv[6]
try:
    helper_gate_pins = json.loads(sys.argv[7])
    tracked_paths = _import_inventory["tracked_files"]
except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
    raise SystemExit("Tracked-file inventory or helper gate pins could not be decoded.") from exc

if (
    not isinstance(tracked_paths, list)
    or not tracked_paths
    or not all(isinstance(path, str) and path for path in tracked_paths)
    or len(set(path.replace("\\", "/") for path in tracked_paths)) != len(tracked_paths)
):
    raise SystemExit("Tracked-file inventory is invalid.")

controlled_paths = (
    helper_envelope_path,
    helper_source_path,
    helper_dll_path,
    helper_provenance_path,
)
if (
    any(not isinstance(path, str) or not path or "\\" in path for path in controlled_paths)
    or len(set(controlled_paths)) != len(controlled_paths)
):
    raise SystemExit("Helper-controlled path binding is invalid.")

pin_hash_fields = (
    "envelope_sha256",
    "source_sha256",
    "dll_sha256",
    "provenance_sha256",
    "verification_result_sha256",
    "entry_terminal_sha256",
    "transport_terminal_sha256",
    "helper_input_acceptance_sha256",
    "publication_manifest_sha256",
    "published_source_sha256",
    "published_provenance_sha256",
    "published_dll_sha256",
)
expected_pin_keys = {"schema", "state", *pin_hash_fields}
if (
    not isinstance(helper_gate_pins, dict)
    or set(helper_gate_pins) != expected_pin_keys
    or helper_gate_pins.get("schema")
    != "mrie.phase3d.native_metadata_helper_gate_pins.v1"
    or helper_gate_pins.get("state") not in {"UNSET", "ACCEPTED"}
):
    raise SystemExit("Helper gate pin contract is invalid.")
if helper_gate_pins["state"] == "UNSET":
    if any(helper_gate_pins[field] != "UNSET" for field in pin_hash_fields):
        raise SystemExit("Unset helper gate pins contain an accepted identity.")
else:
    if any(
        not isinstance(helper_gate_pins[field], str)
        or re.fullmatch(r"[0-9A-F]{64}", helper_gate_pins[field]) is None
        for field in pin_hash_fields
    ):
        raise SystemExit("Accepted helper gate pins are incomplete or malformed.")

text_signatures = (
    ("private key", re.compile("-----BEGIN " + r"(RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b" + r"AKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b" + r"gh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("provider API key", re.compile(r"\b" + r"sk-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(r"\b" + r"xox[baprs]-[A-Za-z0-9-]{20,}\b")),
)
binary_signatures = (
    ("private key", re.compile(br"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(br"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(br"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("provider API key", re.compile(br"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(br"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
)


def scan_text(label, content):
    result = False
    for name, pattern in text_signatures:
        if pattern.search(content):
            print(f"Potential {name} signature in {label}.", file=sys.stderr)
            result = True
    return result


def scan_binary(label, payload):
    result = False
    for name, pattern in binary_signatures:
        if pattern.search(payload):
            print(f"Potential {name} signature in {label}.", file=sys.stderr)
            result = True
    return result


def reject_duplicate_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def reject_non_integer_number(_value):
    raise ValueError("non-integer JSON number")


def parse_helper_envelope(payload):
    if len(payload) == 0 or len(payload) > 1_048_576:
        raise ValueError("source envelope size is outside the accepted bound")
    if payload.startswith(b"\xef\xbb\xbf") or b"\r" in payload:
        raise ValueError("source envelope encoding is noncanonical")
    if not payload.endswith(b"\n") or payload.count(b"\n") != 1:
        raise ValueError("source envelope must be exactly one line plus LF")
    text = payload[:-1].decode("utf-8", errors="strict")
    parsed = json.loads(
        text,
        object_pairs_hook=reject_duplicate_members,
        parse_float=reject_non_integer_number,
        parse_constant=reject_non_integer_number,
    )
    if list(parsed) != ["schema", "records"]:
        raise ValueError("source envelope top-level members are noncanonical")
    if parsed["schema"] != "mrie.phase3d.native_metadata_helper_project_source.v1":
        raise ValueError("source envelope schema is not accepted")
    records = parsed["records"]
    expected_names = (
        "phase3d_cpython_native_metadata_helper.cs",
        "phase3d_cpython_native_metadata_helper.dll",
        "phase3d_cpython_native_metadata_helper_build_provenance.json",
    )
    if not isinstance(records, list) or len(records) != len(expected_names):
        raise ValueError("source envelope record inventory is invalid")
    decoded = {}
    aggregate_count = 0
    limits = (131_072, 262_144, 131_072)
    for index, (record, expected_name, limit) in enumerate(
        zip(records, expected_names, limits, strict=True)
    ):
        if not isinstance(record, dict) or list(record) != [
            "name",
            "byte_count",
            "sha256",
            "base64",
        ]:
            raise ValueError(f"source envelope record {index} is noncanonical")
        if record["name"] != expected_name:
            raise ValueError(f"source envelope record {index} label is invalid")
        byte_count = record["byte_count"]
        if (
            isinstance(byte_count, bool)
            or not isinstance(byte_count, int)
            or byte_count <= 0
            or byte_count > limit
        ):
            raise ValueError(f"source envelope record {index} count is invalid")
        sha256 = record["sha256"]
        if not isinstance(sha256, str) or re.fullmatch(r"[0-9A-F]{64}", sha256) is None:
            raise ValueError(f"source envelope record {index} hash is invalid")
        encoded = record["base64"]
        if not isinstance(encoded, str) or not encoded:
            raise ValueError(f"source envelope record {index} Base64 is invalid")
        try:
            encoded_bytes = encoded.encode("ascii", errors="strict")
            decoded_bytes = base64.b64decode(encoded_bytes, validate=True)
        except (UnicodeError, binascii.Error, ValueError) as exc:
            raise ValueError(f"source envelope record {index} Base64 is invalid") from exc
        if base64.b64encode(decoded_bytes) != encoded_bytes:
            raise ValueError(f"source envelope record {index} Base64 is noncanonical")
        if len(decoded_bytes) != byte_count:
            raise ValueError(f"source envelope record {index} count mismatches")
        if hashlib.sha256(decoded_bytes).hexdigest().upper() != sha256:
            raise ValueError(f"source envelope record {index} hash mismatches")
        aggregate_count += len(decoded_bytes)
        if aggregate_count > 524_288:
            raise ValueError("source envelope aggregate payload exceeds the accepted bound")
        decoded[expected_name] = decoded_bytes
    canonical = (
        json.dumps(parsed, ensure_ascii=True, separators=(",", ":"), sort_keys=False).encode(
            "ascii"
        )
        + b"\n"
    )
    if canonical != payload:
        raise ValueError("source envelope serialization is noncanonical")
    return decoded


failed = False
controlled_payloads = {}
normalized_tracked_paths = []
for raw_path in tracked_paths:
    normalized_path = raw_path.replace("\\", "/")
    normalized_tracked_paths.append(normalized_path)
    try:
        payload = safe_read_bytes(raw_path, root)
    except GovernedFileError as exc:
        print(
            f"Tracked-file safe read failed for {raw_path} ({type(exc).__name__}).",
            file=sys.stderr,
        )
        failed = True
        continue
    if normalized_path in controlled_paths:
        controlled_payloads[normalized_path] = payload
    if normalized_path == helper_dll_path:
        failed = scan_binary(f"tracked helper DLL '{raw_path}'", payload) or failed
        continue
    try:
        content = payload.decode("utf-8", errors="strict")
    except UnicodeError as exc:
        print(
            f"Tracked-file UTF-8 decode failed for {raw_path} ({type(exc).__name__}).",
            file=sys.stderr,
        )
        failed = True
        continue
    if normalized_path == "requirements.lock":
        lock_hash = hashlib.sha256(payload).hexdigest().upper()
        if lock_hash != expected_lock_hash:
            print("Dependency lock hash does not match the accepted contract.", file=sys.stderr)
            failed = True
    failed = scan_text(f"tracked file '{raw_path}'", content) or failed

controlled_present = set(controlled_payloads)
if helper_gate_pins["state"] == "UNSET":
    unexpected = sorted(controlled_present)
    if unexpected:
        print(
            "Helper-controlled material is present before exact gate pins exist: "
            + ", ".join(unexpected),
            file=sys.stderr,
        )
        failed = True
else:
    if controlled_present != set(controlled_paths):
        print("Accepted helper-controlled tracked inventory is incomplete.", file=sys.stderr)
        failed = True
    elif not failed:
        envelope_payload = controlled_payloads[helper_envelope_path]
        try:
            decoded_records = parse_helper_envelope(envelope_payload)
            source_payload = decoded_records[
                "phase3d_cpython_native_metadata_helper.cs"
            ]
            dll_payload = decoded_records[
                "phase3d_cpython_native_metadata_helper.dll"
            ]
            provenance_payload = decoded_records[
                "phase3d_cpython_native_metadata_helper_build_provenance.json"
            ]
            source_text = source_payload.decode("utf-8", errors="strict")
            provenance_text = provenance_payload.decode("utf-8", errors="strict")
        except (KeyError, TypeError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
            print(
                f"Helper source envelope validation failed ({type(exc).__name__}).",
                file=sys.stderr,
            )
            failed = True
        else:
            failed = scan_text("decoded helper C# review aid", source_text) or failed
            failed = scan_text("decoded helper provenance", provenance_text) or failed
            failed = scan_binary("decoded helper DLL", dll_payload) or failed
            expected_hashes = {
                "envelope_sha256": hashlib.sha256(envelope_payload).hexdigest().upper(),
                "source_sha256": hashlib.sha256(source_payload).hexdigest().upper(),
                "dll_sha256": hashlib.sha256(dll_payload).hexdigest().upper(),
                "provenance_sha256": hashlib.sha256(provenance_payload).hexdigest().upper(),
                "published_source_sha256": hashlib.sha256(
                    controlled_payloads[helper_source_path]
                ).hexdigest().upper(),
                "published_provenance_sha256": hashlib.sha256(
                    controlled_payloads[helper_provenance_path]
                ).hexdigest().upper(),
                "published_dll_sha256": hashlib.sha256(
                    controlled_payloads[helper_dll_path]
                ).hexdigest().upper(),
            }
            for field, actual_hash in expected_hashes.items():
                if helper_gate_pins[field] != actual_hash:
                    print(f"Helper gate pin mismatch: {field}.", file=sys.stderr)
                    failed = True
            if controlled_payloads[helper_source_path] != source_payload:
                print("Published helper C# is not byte-identical to the envelope.", file=sys.stderr)
                failed = True
            if controlled_payloads[helper_provenance_path] != provenance_payload:
                print("Published helper provenance is not byte-identical to the envelope.", file=sys.stderr)
                failed = True
            if controlled_payloads[helper_dll_path] != dll_payload:
                print("Published helper DLL is not byte-identical to the envelope.", file=sys.stderr)
                failed = True

raise SystemExit(1 if failed else 0)
'@
    $trackedContentScanner = $exactMrieImportBootstrap + "`n" + $trackedContentScannerBody
    $pythonEnvelopeBootstrap = @'
import base64
import binascii
import io
import json
import sys


def _reject_duplicate_json_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate invocation envelope member")
        result[key] = value
    return result


try:
    envelope_base64 = _mrie_security_invocation_envelope_base64
    if not isinstance(envelope_base64, str) or not envelope_base64:
        raise ValueError("empty invocation envelope")
    envelope_bytes = base64.b64decode(envelope_base64, validate=True)
    envelope = json.loads(
        envelope_bytes.decode("utf-8"),
        object_pairs_hook=_reject_duplicate_json_members,
    )
except (
    binascii.Error,
    OSError,
    TypeError,
    UnicodeError,
    ValueError,
    json.JSONDecodeError,
) as exc:
    raise SystemExit("Security Python invocation envelope could not be decoded.") from exc
if (
    not isinstance(envelope, dict)
    or set(envelope) != {"schema", "program_base64", "stdin_text", "argv"}
    or envelope.get("schema") != "mrie.security_python_invocation.v1"
    or not isinstance(envelope.get("program_base64"), str)
    or not envelope["program_base64"]
    or not isinstance(envelope.get("stdin_text"), str)
    or not isinstance(envelope.get("argv"), list)
    or not all(
        isinstance(argument, str) and "\x00" not in argument
        for argument in envelope["argv"]
    )
):
    raise SystemExit("Security Python invocation envelope is invalid.")
try:
    program = base64.b64decode(envelope["program_base64"], validate=True)
except (binascii.Error, ValueError) as exc:
    raise SystemExit("Security Python invocation program is invalid.") from exc
if not program:
    raise SystemExit("Security Python invocation program is invalid.")

sys.stdin = io.StringIO(envelope["stdin_text"])
sys.argv = ["mrie-security-check", *envelope["argv"]]
exec(compile(program, "<mrie-security-check>", "exec"), {"__name__": "__main__"})
'@
    $trackedScannerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($trackedContentScanner)
    )
    $helperGatePinsJson = $helperGatePins | ConvertTo-Json -Compress -Depth 4
    $trackedInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $trackedScannerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments @(
            $projectRoot,
            $expectedLockHash,
            $helperEnvelopeRelativePath,
            $helperDllRelativePath,
            $helperSourceRelativePath,
            $helperProvenanceRelativePath,
            $helperGatePinsJson
        )
    $trackedInvocation = Invoke-PythonInvocationEnvelope `
        -PythonPath $venvPython `
        -Bootstrap $pythonEnvelopeBootstrap `
        -InvocationBase64 $trackedInvocationBase64
    if ($trackedInvocation.StandardOutput) {
        [Console]::Out.Write($trackedInvocation.StandardOutput)
    }
    if ($trackedInvocation.StandardError) {
        Write-Utf8StandardError -Text $trackedInvocation.StandardError
    }
    if ($trackedInvocation.ExitCode -ne 0) {
        throw "Tracked-file containment, lock, or secret verification failed."
    }

    $signatureDefinitions = @(
        @{ Name = "private key"; Pattern = "-----BEGIN " + "(RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----" },
        @{ Name = "AWS access key"; Pattern = "\b" + "AKIA[0-9A-Z]{16}\b" },
        @{ Name = "GitHub token"; Pattern = "\b" + "gh[pousr]_[A-Za-z0-9]{30,}\b" },
        @{ Name = "provider API key"; Pattern = "\b" + "sk-[A-Za-z0-9_-]{20,}\b" },
        @{ Name = "Slack token"; Pattern = "\b" + "xox[baprs]-[A-Za-z0-9-]{20,}\b" }
    )
    $historyText = @(
        & git log --all --format=fuller --patch --no-ext-diff --text -- `
            . `
            ":(exclude)$helperDllRelativePath"
    ) | Out-String
    if ($LASTEXITCODE -ne 0) { throw "Git history could not be scanned." }
    foreach ($signature in $signatureDefinitions) {
        if ([regex]::IsMatch($historyText, [string]$signature.Pattern)) {
            throw "Potential $($signature.Name) signature exists in Git history."
        }
    }

    # The exact helper DLL is deliberately marked -diff, so ordinary patch
    # history cannot expose its bytes to the text scanner.  Enumerate only the
    # exact path's historical blobs, read each blob through a raw byte stream,
    # and apply the byte-pattern scanner without decoding DLL content as text.
    $helperHistoryBinaryScannerBody = @'
import base64
import binascii
import re
import sys


if len(sys.argv) != 2 or re.fullmatch(r"[0-9a-f]{40,64}", sys.argv[1]) is None:
    raise SystemExit("Historical helper blob identity is invalid.")
encoded = sys.stdin.read()
if not encoded or re.fullmatch(r"[A-Za-z0-9+/]*={0,2}", encoded) is None:
    raise SystemExit("Historical helper blob transport is invalid.")
try:
    payload = base64.b64decode(encoded.encode("ascii"), validate=True)
except (UnicodeError, binascii.Error, ValueError) as exc:
    raise SystemExit("Historical helper blob transport is invalid.") from exc
if base64.b64encode(payload).decode("ascii") != encoded:
    raise SystemExit("Historical helper blob transport is noncanonical.")
if len(payload) == 0 or len(payload) > 262_144:
    raise SystemExit("Historical helper blob size is outside the accepted bound.")
patterns = (
    ("private key", re.compile(br"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(br"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(br"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("provider API key", re.compile(br"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Slack token", re.compile(br"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
)
for label, pattern in patterns:
    if pattern.search(payload):
        raise SystemExit(f"Potential {label} signature exists in historical helper DLL blob {sys.argv[1]}.")
'@
    $helperHistoryBinaryScannerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($helperHistoryBinaryScannerBody)
    )
    $helperHistoryObjectLines = @(
        & git rev-list --objects --all -- $helperDllRelativePath
    )
    if ($LASTEXITCODE -ne 0) {
        throw "Exact helper DLL history could not be enumerated."
    }
    $helperHistoryObjectIds = [System.Collections.Generic.HashSet[string]]::new(
        [StringComparer]::Ordinal
    )
    foreach ($helperHistoryObjectLine in $helperHistoryObjectLines) {
        $helperHistoryObjectMatch = [regex]::Match(
            [string]$helperHistoryObjectLine,
            '\A([0-9a-f]{40,64}) (.+)\z',
            [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
        )
        if (-not $helperHistoryObjectMatch.Success) {
            continue
        }
        if ([string]::Equals(
                $helperHistoryObjectMatch.Groups[2].Value.Replace("\", "/"),
                $helperDllRelativePath,
                [StringComparison]::Ordinal
            )) {
            [void]$helperHistoryObjectIds.Add($helperHistoryObjectMatch.Groups[1].Value)
        }
    }
    $gitApplication = Get-Command git -CommandType Application -ErrorAction Stop
    foreach ($helperHistoryObjectId in @($helperHistoryObjectIds | Sort-Object -CaseSensitive)) {
        $blobProcess = [System.Diagnostics.Process]::new()
        $blobBytes = [System.IO.MemoryStream]::new()
        try {
            $blobProcess.StartInfo = [System.Diagnostics.ProcessStartInfo]::new()
            $blobProcess.StartInfo.FileName = $gitApplication.Source
            $blobProcess.StartInfo.Arguments = "cat-file blob $helperHistoryObjectId"
            $blobProcess.StartInfo.WorkingDirectory = $projectRoot
            $blobProcess.StartInfo.UseShellExecute = $false
            $blobProcess.StartInfo.CreateNoWindow = $true
            $blobProcess.StartInfo.RedirectStandardInput = $false
            $blobProcess.StartInfo.RedirectStandardOutput = $true
            $blobProcess.StartInfo.RedirectStandardError = $true
            if (-not $blobProcess.Start()) {
                throw "Historical helper DLL blob reader could not start."
            }
            $blobErrorTask = $blobProcess.StandardError.ReadToEndAsync()
            $blobBuffer = [byte[]]::new(65536)
            while (($blobRead = $blobProcess.StandardOutput.BaseStream.Read(
                        $blobBuffer,
                        0,
                        $blobBuffer.Length
                    )) -gt 0) {
                if ($blobBytes.Length + $blobRead -gt 262144L) {
                    try { $blobProcess.Kill() } catch { }
                    throw "Historical helper DLL blob exceeds the accepted bound."
                }
                $blobBytes.Write($blobBuffer, 0, $blobRead)
            }
            $blobProcess.WaitForExit()
            $blobError = $blobErrorTask.GetAwaiter().GetResult()
            if ($blobProcess.ExitCode -ne 0 -or -not [string]::IsNullOrEmpty($blobError)) {
                throw "Historical helper DLL blob could not be read exactly."
            }
            $blobPayload = $blobBytes.ToArray()
            $blobInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
                -ProgramBase64 $helperHistoryBinaryScannerBase64 `
                -StandardInput ([Convert]::ToBase64String($blobPayload)) `
                -InvocationArguments @($helperHistoryObjectId)
            $blobScan = Invoke-PythonInvocationEnvelope `
                -PythonPath $venvPython `
                -Bootstrap $pythonEnvelopeBootstrap `
                -InvocationBase64 $blobInvocationBase64
            if ($blobScan.StandardOutput) {
                [Console]::Out.Write($blobScan.StandardOutput)
            }
            if ($blobScan.StandardError) {
                Write-Utf8StandardError -Text $blobScan.StandardError
            }
            if ($blobScan.ExitCode -ne 0) {
                throw "Historical helper DLL raw-byte security scan failed."
            }
        }
        finally {
            $blobBytes.Dispose()
            $blobProcess.Dispose()
        }
    }

    $networkImportScannerBody = @'
import ast
from pathlib import Path

FORBIDDEN_MODULES = frozenset(
    {
        "aiohttp",
        "alpaca",
        "curl_cffi",
        "ftplib",
        "http",
        "httpx",
        "ib_insync",
        "imaplib",
        "nntplib",
        "openai",
        "poplib",
        "requests",
        "smtplib",
        "socket",
        "socketserver",
        "ssl",
        "telnetlib",
        "urllib.request",
        "urllib.robotparser",
        "urllib3",
        "websocket",
        "websockets",
        "xmlrpc.client",
        "yfinance",
    }
)


def is_forbidden(module: str) -> bool:
    normalized = module.casefold().lstrip(".")
    return any(
        normalized == forbidden or normalized.startswith(f"{forbidden}.")
        for forbidden in FORBIDDEN_MODULES
    )


def is_allowed_static_import(path: Path, module: str, root: Path) -> bool:
    candidate = path if path.is_absolute() else root / path
    try:
        relative = candidate.resolve(strict=True).relative_to(
            root.resolve(strict=True)
        ).as_posix()
    except (OSError, RuntimeError, ValueError):
        return False
    normalized = module.casefold().lstrip(".")
    top_level = normalized.partition(".")[0]
    return (
        relative == "src/mrie/sources/yfinance_live.py"
        and top_level in {"curl_cffi", "yfinance"}
    )


def dynamic_module_name(call: ast.Call) -> str | None:
    argument: ast.expr | None = call.args[0] if call.args else None
    if argument is None:
        argument = next(
            (keyword.value for keyword in call.keywords if keyword.arg == "name"),
            None,
        )
    if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
        return argument.value
    return None


project_root = Path(sys.argv[1])
root = Path(sys.argv[2])
from mrie.errors import GovernedFileError
from mrie.paths import safe_read_text

failed = False
for raw_path in sys.argv[3:]:
    path = Path(raw_path)
    try:
        tree = ast.parse(safe_read_text(path, root), filename=str(path))
    except (GovernedFileError, SyntaxError, UnicodeError) as exc:
        print(
            f"Network-import scan could not parse {path.name} ({type(exc).__name__}).",
            file=sys.stderr,
        )
        failed = True
        continue

    dynamic_import_aliases = {"__import__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "importlib":
            for alias in node.names:
                if alias.name == "import_module":
                    dynamic_import_aliases.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module == "builtins":
            for alias in node.names:
                if alias.name == "__import__":
                    dynamic_import_aliases.add(alias.asname or alias.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = node.value
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            dynamic_value = (
                isinstance(value, ast.Name) and value.id in dynamic_import_aliases
            ) or (
                isinstance(value, ast.Attribute)
                and value.attr in {"__import__", "import_module"}
            )
            if (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "getattr"
                and len(value.args) >= 2
                and isinstance(value.args[1], ast.Constant)
                and value.args[1].value in {"__import__", "import_module"}
            ):
                dynamic_value = True
            if dynamic_value:
                dynamic_import_aliases.update(
                    target.id for target in targets if isinstance(target, ast.Name)
                )

    findings: set[tuple[int, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if is_forbidden(alias.name) and not is_allowed_static_import(
                    path, alias.name, root
                ):
                    findings.add((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            candidates = {node.module, *(f"{node.module}.{alias.name}" for alias in node.names)}
            for candidate in candidates:
                if is_forbidden(candidate) and not is_allowed_static_import(
                    path, candidate, root
                ):
                    findings.add((node.lineno, candidate))
        elif isinstance(node, ast.Call):
            dynamic_call = False
            if isinstance(node.func, ast.Name):
                dynamic_call = node.func.id in dynamic_import_aliases
                if (
                    node.func.id == "getattr"
                    and len(node.args) >= 2
                    and isinstance(node.args[1], ast.Constant)
                    and node.args[1].value in {"__import__", "import_module"}
                ):
                    dynamic_call = True
            elif (
                isinstance(node.func, ast.Attribute)
                and node.func.attr in {"__import__", "import_module"}
            ):
                dynamic_call = True
            if dynamic_call:
                dynamic_name = dynamic_module_name(node)
                if dynamic_name is None:
                    findings.add((node.lineno, "<unresolved dynamic import>"))
                elif is_forbidden(dynamic_name):
                    findings.add((node.lineno, dynamic_name))

    for line_number, module in sorted(findings):
        print(
            f"Unauthorized runtime import in {path.name}:{line_number}: {module}",
            file=sys.stderr,
        )
        failed = True

raise SystemExit(1 if failed else 0)
'@
    $networkImportScanner = $exactMrieImportBootstrap + "`n" + $networkImportScannerBody
    $networkScannerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($networkImportScanner)
    )
    $networkInvocationArguments = @($projectRoot, $projectRoot) + @($runtimeSources)
    $networkInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $networkScannerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments $networkInvocationArguments
    $networkInvocation = Invoke-PythonInvocationEnvelope `
        -PythonPath $venvPython `
        -Bootstrap $pythonEnvelopeBootstrap `
        -InvocationBase64 $networkInvocationBase64
    if ($networkInvocation.StandardOutput) {
        [Console]::Out.Write($networkInvocation.StandardOutput)
    }
    if ($networkInvocation.StandardError) {
        Write-Utf8StandardError -Text $networkInvocation.StandardError
    }
    if ($networkInvocation.ExitCode -ne 0) {
        throw "An unauthorized external-network or brokerage import exists in runtime source."
    }

    $isolatedModuleRunnerBody = @'
import runpy
from pathlib import Path

root = Path(sys.argv[1])
sys.path.append(str(root / ".venv/Lib/site-packages"))
sys.argv = ["mrie", *sys.argv[2:]]
runpy.run_module("mrie.__main__", run_name="__main__")
'@
    $isolatedModuleRunner = $exactMrieImportBootstrap + "`n" + $isolatedModuleRunnerBody
    $moduleRunnerBase64 = [Convert]::ToBase64String(
        [Text.Encoding]::UTF8.GetBytes($isolatedModuleRunner)
    )

    $warehouseInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $moduleRunnerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments @($projectRoot, "warehouse", "status", "--json")
    $warehouseInvocation = Invoke-PythonInvocationEnvelope `
        -PythonPath $venvPython `
        -Bootstrap $pythonEnvelopeBootstrap `
        -InvocationBase64 $warehouseInvocationBase64
    if ($warehouseInvocation.StandardError) {
        Write-Utf8StandardError -Text $warehouseInvocation.StandardError
    }
    if ($warehouseInvocation.ExitCode -ne 0) {
        throw "Warehouse status failed during security verification."
    }
    $warehouseJson = $warehouseInvocation.StandardOutput
    $warehouse = $warehouseJson | ConvertFrom-Json
    if (-not $warehouse.is_current -or $warehouse.current_version -ne 1) {
        throw "Warehouse migration state is not the accepted version."
    }

    $doctorInvocationArguments = @($projectRoot) + @($doctorBoundaryArgs)
    $doctorInvocationBase64 = New-PythonInvocationEnvelopeBase64 `
        -ProgramBase64 $moduleRunnerBase64 `
        -StandardInput $importInventoryJson `
        -InvocationArguments $doctorInvocationArguments
    $doctorInvocation = Invoke-PythonInvocationEnvelope `
        -PythonPath $venvPython `
        -Bootstrap $pythonEnvelopeBootstrap `
        -InvocationBase64 $doctorInvocationBase64
    if ($doctorInvocation.ExitCode -ne 0) {
        if ($doctorInvocation.StandardOutput) {
            [Console]::Out.Write($doctorInvocation.StandardOutput)
        }
        if ($doctorInvocation.StandardError) {
            Write-Utf8StandardError -Text $doctorInvocation.StandardError
        }
        $doctorFailureDiagnostic = "Doctor failing-check diagnostics unavailable or invalid."
        try {
            $doctorFailure = $doctorInvocation.StandardOutput | ConvertFrom-Json
            $declaredFailCount = $doctorFailure.counts.FAIL
            if (
                $null -eq $declaredFailCount -or
                (
                    $declaredFailCount -isnot [int] -and
                    $declaredFailCount -isnot [long]
                ) -or
                [long]$declaredFailCount -lt 1 -or
                [long]$declaredFailCount -gt 64
            ) {
                throw "Doctor failure count is invalid."
            }
            $doctorChecks = @($doctorFailure.checks)
            if ($doctorChecks.Count -lt [long]$declaredFailCount -or $doctorChecks.Count -gt 128) {
                throw "Doctor failure check inventory is invalid."
            }
            $doctorFailIdentifiers = @()
            $doctorFailIdentifierSet = [System.Collections.Generic.HashSet[string]]::new(
                [System.StringComparer]::Ordinal
            )
            foreach ($doctorCheck in $doctorChecks) {
                if ($null -eq $doctorCheck) {
                    throw "Doctor failure check entry is invalid."
                }
                if ([string]$doctorCheck.status -ceq "FAIL") {
                    $doctorFailIdentifier = $doctorCheck.identifier
                    if (
                        $doctorFailIdentifier -isnot [string] -or
                        $doctorFailIdentifier.Length -lt 1 -or
                        $doctorFailIdentifier.Length -gt 64 -or
                        $doctorFailIdentifier -cnotmatch '\A[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+\z' -or
                        -not $doctorFailIdentifierSet.Add($doctorFailIdentifier)
                    ) {
                        throw "Doctor failing-check identifier is invalid."
                    }
                    $doctorFailIdentifiers += $doctorFailIdentifier
                }
            }
            if ($doctorFailIdentifiers.Count -ne [long]$declaredFailCount) {
                throw "Doctor failure count does not match its failing-check inventory."
            }
            $doctorFailureDiagnostic = (
                "Doctor failing check identifiers: " +
                (ConvertTo-Json -InputObject @($doctorFailIdentifiers) -Compress)
            )
        }
        catch {
            $doctorFailureDiagnostic = "Doctor failing-check diagnostics unavailable or invalid."
        }
        Write-Utf8StandardError -Text ("`r`n" + $doctorFailureDiagnostic + "`r`n")
        throw "Doctor failed during security verification."
    }
    if ($doctorInvocation.StandardError) {
        Write-Utf8StandardError -Text $doctorInvocation.StandardError
    }
    $doctorJson = $doctorInvocation.StandardOutput
    $doctor = $doctorJson | ConvertFrom-Json
    if ($doctor.counts.FAIL -ne 0) { throw "Doctor reported a failed security check." }

    Write-Host "MRIE security and secret checks passed."
    Write-Host "Tracked files: $($trackedFiles.Count); Git history signatures: clear."
}
finally {
    foreach ($handle in $guardHandles) {
        if ($null -ne $handle) { $handle.Dispose() }
    }
    Pop-Location
}
