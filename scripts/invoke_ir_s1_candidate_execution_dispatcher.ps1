[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Mode,

    [string]$ExpectedHead,
    [string]$ExpectedTree,
    [string]$ExpectedCandidateManifestSha256,
    [int64]$ExpectedCandidateManifestBytes = 0
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$utf8NoBom = [System.Text.UTF8Encoding]::new($false, $true)

function Get-Sha256Hex {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [byte[]]$Bytes
    )

    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString(
            $sha256.ComputeHash($Bytes)
        )).Replace('-', '')
    }
    finally {
        $sha256.Dispose()
    }
}

function Assert-DirectDirectoryChain {
    param(
        [Parameter(Mandatory = $true)][string]$RootPath,
        [Parameter(Mandatory = $true)][string]$DirectoryPath
    )

    $rootFullPath = [System.IO.Path]::GetFullPath($RootPath)
    $directoryFullPath = [System.IO.Path]::GetFullPath($DirectoryPath)
    $rootPrefix = $rootFullPath.TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    ) + [System.IO.Path]::DirectorySeparatorChar
    if (
        -not [string]::Equals(
            $directoryFullPath,
            $rootFullPath,
            [System.StringComparison]::OrdinalIgnoreCase
        ) -and
        -not $directoryFullPath.StartsWith(
            $rootPrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )
    ) {
        throw "Directory escapes the project root: $directoryFullPath"
    }

    $directories = [System.Collections.Generic.List[string]]::new()
    [void]$directories.Add($rootFullPath)
    if (-not [string]::Equals(
            $directoryFullPath,
            $rootFullPath,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        $relative = $directoryFullPath.Substring($rootPrefix.Length)
        $current = $rootFullPath
        foreach ($component in $relative.Split(
                [System.IO.Path]::DirectorySeparatorChar
            )) {
            if ([string]::IsNullOrEmpty($component)) {
                throw "Directory chain contains an empty component: $directoryFullPath"
            }
            $current = [System.IO.Path]::Combine($current, $component)
            [void]$directories.Add($current)
        }
    }

    foreach ($directory in $directories) {
        $attributes = [System.IO.File]::GetAttributes($directory)
        if (($attributes -band [System.IO.FileAttributes]::Directory) -eq 0) {
            throw "Expected a directory in the path chain: $directory"
        }
        if (($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Reparse directory is prohibited: $directory"
        }
        if (($attributes -band [System.IO.FileAttributes]::Device) -ne 0) {
            throw "Device directory is prohibited: $directory"
        }
    }
}

function Get-FileIdentity {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)

    $attributes = [System.IO.File]::GetAttributes($LiteralPath)
    if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0) {
        throw "Expected a file but found a directory: $LiteralPath"
    }
    if (($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw "Reparse points are prohibited: $LiteralPath"
    }
    if (($attributes -band [System.IO.FileAttributes]::Device) -ne 0) {
        throw "Device paths are prohibited: $LiteralPath"
    }
    $bytes = [System.IO.File]::ReadAllBytes($LiteralPath)
    return [pscustomobject]@{
        Bytes = $bytes
        ByteCount = [int64]$bytes.LongLength
        Sha256 = Get-Sha256Hex -Bytes $bytes
    }
}

function Get-ExceptionRecord {
    param([Parameter(Mandatory = $true)][System.Exception]$Exception)

    $message = [string]$Exception.Message
    $exceptionText = [string]$Exception.ToString()
    return [ordered]@{
        exceptionType = $Exception.GetType().FullName
        hResult = [int]$Exception.HResult
        messageUtf8Base64 = [Convert]::ToBase64String(
            $utf8NoBom.GetBytes($message)
        )
        exceptionTextUtf8Base64 = [Convert]::ToBase64String(
            $utf8NoBom.GetBytes($exceptionText)
        )
    }
}

function Get-GitScalar {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )

    $priorPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        $output = & git -C $ProjectRoot @Arguments 2>&1
        $exitCode = [int]$LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $priorPreference
    }
    if ($exitCode -ne 0) {
        $text = [string]($output -join [Environment]::NewLine)
        throw "Git read failed with exit code ${exitCode}: $text"
    }
    return ([string]($output -join [Environment]::NewLine)).Trim()
}

function Get-CandidateManifestIdentity {
    param([Parameter(Mandatory = $true)][string]$ProjectRoot)

    $relativePaths = @(
        'scripts/invoke_ir_r1_offline_verification.ps1',
        'scripts/ir_r1_no_egress_broker.ps1',
        'tests/test_ir_s1_boundary_adversarial.py',
        'scripts/check.ps1',
        'scripts/security_check.ps1',
        'src/mrie/doctor.py',
        'tests/test_cli.py',
        'tests/test_doctor.py',
        'tests/test_ir_s1_synthetic_gate.py'
    )
    $entries = @()
    foreach ($relativePath in $relativePaths) {
        $literalPath = [System.IO.Path]::GetFullPath(
            [System.IO.Path]::Combine(
                $ProjectRoot,
                $relativePath.Replace('/', [System.IO.Path]::DirectorySeparatorChar)
            )
        )
        Assert-DirectDirectoryChain `
            -RootPath $ProjectRoot `
            -DirectoryPath ([System.IO.Path]::GetDirectoryName($literalPath))
        $identity = Get-FileIdentity -LiteralPath $literalPath
        $entries += [ordered]@{
            path = $relativePath
            bytes = [int64]$identity.ByteCount
            sha256 = $identity.Sha256
        }
    }
    $json = ConvertTo-Json -Compress -Depth 3 -InputObject @($entries)
    $bytes = $utf8NoBom.GetBytes($json)
    return [pscustomobject]@{
        ByteCount = [int64]$bytes.LongLength
        Sha256 = Get-Sha256Hex -Bytes $bytes
    }
}

function Invoke-BoundedChild {
    param(
        [Parameter(Mandatory = $true)][string]$FileName,
        [Parameter(Mandatory = $true)][string]$Arguments,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [Parameter(Mandatory = $true)][int]$TimeoutMilliseconds,
        [Parameter(Mandatory = $true)][int]$MaximumStreamBytes
    )

    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $FileName
    $startInfo.Arguments = $Arguments
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $false
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true

    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    $stdoutStream = [System.IO.MemoryStream]::new($MaximumStreamBytes)
    $stderrStream = [System.IO.MemoryStream]::new($MaximumStreamBytes)
    $readBufferBytes = 8192
    $stdoutBuffer = New-Object byte[] $readBufferBytes
    $stderrBuffer = New-Object byte[] $readBufferBytes
    $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    $started = $false
    $killed = $false
    $limitExceeded = $false
    $timedOut = $false
    $captureComplete = $false
    $captureException = $null
    $terminationRequestedAtMilliseconds = $null
    try {
        $beforeStartUtc = [DateTimeOffset]::UtcNow.ToString('o')
        if (-not $process.Start()) {
            throw 'Dispatcher child process did not start.'
        }
        $started = $true
        $childProcessId = [int]$process.Id
        $stdoutObservedBytes = [int64]0
        $stderrObservedBytes = [int64]0
        $stdoutOpen = $true
        $stderrOpen = $true
        $stdoutTask = $process.StandardOutput.BaseStream.ReadAsync(
            $stdoutBuffer,
            0,
            $stdoutBuffer.Length
        )
        $stderrTask = $process.StandardError.BaseStream.ReadAsync(
            $stderrBuffer,
            0,
            $stderrBuffer.Length
        )

        while ($stdoutOpen -or $stderrOpen -or -not $process.HasExited) {
            if (
                $null -eq $terminationRequestedAtMilliseconds -and
                $stopwatch.ElapsedMilliseconds -gt $TimeoutMilliseconds
            ) {
                $timedOut = $true
                $terminationRequestedAtMilliseconds = (
                    $stopwatch.ElapsedMilliseconds
                )
            }
            if (
                $null -eq $terminationRequestedAtMilliseconds -and
                ($limitExceeded -or $null -ne $captureException)
            ) {
                $terminationRequestedAtMilliseconds = (
                    $stopwatch.ElapsedMilliseconds
                )
            }
            if (
                $null -ne $terminationRequestedAtMilliseconds -and
                -not $process.HasExited -and
                -not $killed
            ) {
                try {
                    $process.Kill()
                    $killed = $true
                }
                catch {
                    if ($null -eq $captureException) {
                        $captureException = $_.Exception.GetBaseException()
                    }
                }
            }

            $pendingTasks = [System.Collections.Generic.List[
                System.Threading.Tasks.Task
            ]]::new()
            $pendingLabels = [System.Collections.Generic.List[string]]::new()
            if ($stdoutOpen) {
                [void]$pendingTasks.Add($stdoutTask)
                [void]$pendingLabels.Add('STDOUT')
            }
            if ($stderrOpen) {
                [void]$pendingTasks.Add($stderrTask)
                [void]$pendingLabels.Add('STDERR')
            }

            if ($pendingTasks.Count -gt 0) {
                $completedIndex = [System.Threading.Tasks.Task]::WaitAny(
                    $pendingTasks.ToArray(),
                    50
                )
                if ($completedIndex -ge 0) {
                    $completedLabel = $pendingLabels[$completedIndex]
                    if ($completedLabel -ceq 'STDOUT') {
                        try {
                            $readCount = [int]$stdoutTask.GetAwaiter().GetResult()
                            if ($readCount -eq 0) {
                                $stdoutOpen = $false
                            }
                            else {
                                $stdoutObservedBytes += $readCount
                                $stdoutRemaining = [Math]::Max(
                                    [int64]0,
                                    ([int64]$MaximumStreamBytes -
                                        [int64]$stdoutStream.Length)
                                )
                                $stdoutWriteCount = [Math]::Min(
                                    [int64]$readCount,
                                    [int64]$stdoutRemaining
                                )
                                if ($stdoutWriteCount -gt 0) {
                                    $stdoutStream.Write(
                                        $stdoutBuffer,
                                        0,
                                        [int]$stdoutWriteCount
                                    )
                                }
                                if ($stdoutWriteCount -lt $readCount) {
                                    $limitExceeded = $true
                                }
                                $stdoutTask = (
                                    $process.StandardOutput.BaseStream.ReadAsync(
                                        $stdoutBuffer,
                                        0,
                                        $stdoutBuffer.Length
                                    )
                                )
                            }
                        }
                        catch {
                            $stdoutOpen = $false
                            if ($null -eq $captureException) {
                                $captureException = $_.Exception.GetBaseException()
                            }
                        }
                    }
                    else {
                        try {
                            $readCount = [int]$stderrTask.GetAwaiter().GetResult()
                            if ($readCount -eq 0) {
                                $stderrOpen = $false
                            }
                            else {
                                $stderrObservedBytes += $readCount
                                $stderrRemaining = [Math]::Max(
                                    [int64]0,
                                    ([int64]$MaximumStreamBytes -
                                        [int64]$stderrStream.Length)
                                )
                                $stderrWriteCount = [Math]::Min(
                                    [int64]$readCount,
                                    [int64]$stderrRemaining
                                )
                                if ($stderrWriteCount -gt 0) {
                                    $stderrStream.Write(
                                        $stderrBuffer,
                                        0,
                                        [int]$stderrWriteCount
                                    )
                                }
                                if ($stderrWriteCount -lt $readCount) {
                                    $limitExceeded = $true
                                }
                                $stderrTask = (
                                    $process.StandardError.BaseStream.ReadAsync(
                                        $stderrBuffer,
                                        0,
                                        $stderrBuffer.Length
                                    )
                                )
                            }
                        }
                        catch {
                            $stderrOpen = $false
                            if ($null -eq $captureException) {
                                $captureException = $_.Exception.GetBaseException()
                            }
                        }
                    }
                }
            }
            else {
                [void]$process.WaitForExit(50)
            }

            if (
                $null -ne $terminationRequestedAtMilliseconds -and
                ($stopwatch.ElapsedMilliseconds -
                    $terminationRequestedAtMilliseconds) -gt 5000
            ) {
                break
            }
        }

        if ($process.HasExited) {
            $process.WaitForExit()
        }
        $captureComplete = (
            $process.HasExited -and
            -not $stdoutOpen -and
            -not $stderrOpen -and
            $null -eq $captureException
        )

        $afterExitUtc = [DateTimeOffset]::UtcNow.ToString('o')
        $stdoutAll = $stdoutStream.ToArray()
        $stderrAll = $stderrStream.ToArray()
        $stdoutBytes = $stdoutAll
        $stderrBytes = $stderrAll

        $exitCode = $null
        if ($process.HasExited) {
            $exitCode = [int]$process.ExitCode
        }
        $errorRecord = $null
        if ($null -ne $captureException) {
            $errorRecord = Get-ExceptionRecord -Exception $captureException
        }
        return [ordered]@{
            beforeStartUtc = $beforeStartUtc
            afterExitUtc = $afterExitUtc
            processStarted = $started
            pid = $childProcessId
            exitCode = $exitCode
            elapsedMilliseconds = [int64]$stopwatch.ElapsedMilliseconds
            timedOut = $timedOut
            outputLimitExceeded = $limitExceeded
            outerProcessKillCallReturned = $killed
            processTreeContainment = 'NONE_DIRECT_CHILD_ONLY'
            captureComplete = $captureComplete
            stdoutObservedBytes = [int64]$stdoutObservedBytes
            stdoutCapturedBytes = [int64]$stdoutBytes.LongLength
            stdoutSha256 = Get-Sha256Hex -Bytes $stdoutBytes
            stdoutUtf8Base64 = [Convert]::ToBase64String($stdoutBytes)
            stderrObservedBytes = [int64]$stderrObservedBytes
            stderrCapturedBytes = [int64]$stderrBytes.LongLength
            stderrSha256 = Get-Sha256Hex -Bytes $stderrBytes
            stderrUtf8Base64 = [Convert]::ToBase64String($stderrBytes)
            captureError = $errorRecord
        }
    }
    finally {
        $stopwatch.Stop()
        $stdoutStream.Dispose()
        $stderrStream.Dispose()
        $process.Dispose()
    }
}

function Write-CreateOnceUtf8Json {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][string]$Json
    )

    $bytes = $utf8NoBom.GetBytes($Json)
    $stream = [System.IO.FileStream]::new(
        $LiteralPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write,
        [System.IO.FileShare]::None
    )
    try {
        $stream.Write($bytes, 0, $bytes.Length)
        $stream.Flush($true)
    }
    finally {
        $stream.Dispose()
    }
    return [pscustomobject]@{
        ByteCount = [int64]$bytes.LongLength
        Sha256 = Get-Sha256Hex -Bytes $bytes
    }
}

$expectedProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$projectRoot = [System.IO.Path]::GetFullPath(
    [System.IO.Path]::Combine($PSScriptRoot, '..')
)
$rehearsalRoot = [System.IO.Path]::GetFullPath(
    [System.IO.Path]::Combine(
        $projectRoot,
        'reports',
        'rehearsals',
        'ir-s1-candidate-79-dispatcher'
    )
)
$fixturePath = [System.IO.Path]::Combine($rehearsalRoot, 'fixture.ps1')
$rehearsalEvidencePath = [System.IO.Path]::Combine(
    $rehearsalRoot,
    'rehearsal-result.json'
)
$authorizedEvidencePath = [System.IO.Path]::Combine(
    $rehearsalRoot,
    'authorized-execution-result.json'
)
$checkScriptPath = [System.IO.Path]::Combine(
    $projectRoot,
    'scripts',
    'check.ps1'
)
$powershellExecutable = [System.Diagnostics.Process]::GetCurrentProcess(
).MainModule.FileName
$expectedPowerShellExecutable = [System.IO.Path]::Combine(
    $PSHOME,
    'powershell.exe'
)
$result = [ordered]@{
    schema = 'mrie.ir_s1_candidate_execution_dispatcher.v1'
    candidate = 79
    mode = $Mode
    projectRoot = $projectRoot
    guardAccepted = $false
    childLaunchAttempted = $false
    hostPowerShellLaunchAttempted = $false
    candidatePayloadMutationAttempted = $false
    candidateExecutionAttempted = $false
    outsideRootCandidateRuntimeTargetContactAttempted = $false
    networkContactAttempted = $false
    elevationPerformed = $false
    hostSecurityMutationPerformed = $false
    beforeGuardUtc = [DateTimeOffset]::UtcNow.ToString('o')
    dispatcherRuntime = [ordered]@{
        executable = $powershellExecutable
        expectedExecutable = $expectedPowerShellExecutable
        psVersion = $PSVersionTable.PSVersion.ToString()
        psEdition = [string]$PSVersionTable.PSEdition
        executableBinding = 'CURRENT_PROCESS_EXACTLY_MATCHES_PSHOME_POWERSHELL_EXE'
    }
    childContainment = 'DIRECT_CHILD_ONLY_NO_PROCESS_TREE_CONTAINMENT'
    streamCapture = 'CONCURRENT_BINARY_CAPTURE_WITH_FIXED_PER_STREAM_CAP'
}
$guardReasons = [System.Collections.Generic.List[string]]::new()

try {
    Assert-DirectDirectoryChain `
        -RootPath $expectedProjectRoot `
        -DirectoryPath $projectRoot
    Assert-DirectDirectoryChain `
        -RootPath $projectRoot `
        -DirectoryPath $PSScriptRoot
    Assert-DirectDirectoryChain `
        -RootPath $projectRoot `
        -DirectoryPath $rehearsalRoot
    Assert-DirectDirectoryChain `
        -RootPath $projectRoot `
        -DirectoryPath ([System.IO.Path]::GetDirectoryName($checkScriptPath))
}
catch {
    [void]$guardReasons.Add('DIRECT_DIRECTORY_CHAIN_REJECTED')
    $result['directoryChainError'] = Get-ExceptionRecord -Exception (
        $_.Exception
    )
}

if (-not [string]::Equals(
        $projectRoot,
        $expectedProjectRoot,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
    [void]$guardReasons.Add('PROJECT_ROOT_MISMATCH')
}
if (($Mode -cne 'REHEARSAL') -and ($Mode -cne 'AUTHORIZED_EXECUTION')) {
    [void]$guardReasons.Add('MODE_REJECTED')
}
if (-not [string]::Equals(
        $powershellExecutable,
        $expectedPowerShellExecutable,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
    [void]$guardReasons.Add('POWERSHELL_RUNTIME_MISMATCH')
}

$targetScriptPath = $null
$evidencePath = $null
$childArguments = $null
$childArgumentVector = @()
$timeoutMilliseconds = 30000
$maximumStreamBytes = 1048576

if ($Mode -ceq 'REHEARSAL') {
    if (
        -not [string]::IsNullOrEmpty($ExpectedHead) -or
        -not [string]::IsNullOrEmpty($ExpectedTree) -or
        -not [string]::IsNullOrEmpty($ExpectedCandidateManifestSha256) -or
        $ExpectedCandidateManifestBytes -ne 0
    ) {
        [void]$guardReasons.Add('REHEARSAL_IDENTITY_ARGUMENT_REJECTED')
    }
    $targetScriptPath = $fixturePath
    $evidencePath = $rehearsalEvidencePath
    $childArguments = (
        '-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
        $fixturePath + '"'
    )
    $childArgumentVector = @(
        '-NoLogo',
        '-NoProfile',
        '-NonInteractive',
        '-ExecutionPolicy',
        'Bypass',
        '-File',
        $fixturePath
    )
    try {
        $fixtureIdentity = Get-FileIdentity -LiteralPath $fixturePath
        $result['fixture'] = [ordered]@{
            path = $fixturePath
            bytes = [int64]$fixtureIdentity.ByteCount
            sha256 = $fixtureIdentity.Sha256
        }
        if ($fixtureIdentity.ByteCount -ne 390) {
            [void]$guardReasons.Add('FIXTURE_BYTE_COUNT_MISMATCH')
        }
        if ($fixtureIdentity.Sha256 -cne
            '2D17692B191E0B778E4568F0A14979E4F8214AE4317C4442C62380A7A399BF24') {
            [void]$guardReasons.Add('FIXTURE_SHA256_MISMATCH')
        }
    }
    catch {
        [void]$guardReasons.Add('FIXTURE_IDENTITY_FAILED')
        $result['fixtureIdentityError'] = Get-ExceptionRecord -Exception (
            $_.Exception
        )
    }
}
elseif ($Mode -ceq 'AUTHORIZED_EXECUTION') {
    $targetScriptPath = $checkScriptPath
    $evidencePath = $authorizedEvidencePath
    $childArguments = (
        '-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
        $checkScriptPath + '" -IrS1OfflineVerification'
    )
    $childArgumentVector = @(
        '-NoLogo',
        '-NoProfile',
        '-NonInteractive',
        '-ExecutionPolicy',
        'Bypass',
        '-File',
        $checkScriptPath,
        '-IrS1OfflineVerification'
    )
    $timeoutMilliseconds = 7200000
    $maximumStreamBytes = 16777216

    if ($ExpectedHead -cnotmatch '\A[0-9a-f]{40}\z') {
        [void]$guardReasons.Add('EXPECTED_HEAD_REJECTED')
    }
    if ($ExpectedTree -cnotmatch '\A[0-9a-f]{40}\z') {
        [void]$guardReasons.Add('EXPECTED_TREE_REJECTED')
    }
    if ($ExpectedCandidateManifestSha256 -cnotmatch '\A[0-9A-F]{64}\z') {
        [void]$guardReasons.Add('EXPECTED_MANIFEST_SHA256_REJECTED')
    }
    if (
        $ExpectedCandidateManifestBytes -le 0 -or
        $ExpectedCandidateManifestBytes -gt 1000000
    ) {
        [void]$guardReasons.Add('EXPECTED_MANIFEST_BYTE_COUNT_REJECTED')
    }

    if ($guardReasons.Count -eq 0) {
        try {
            $actualHead = Get-GitScalar -ProjectRoot $projectRoot -Arguments @(
                'rev-parse',
                'HEAD'
            )
            $actualTree = Get-GitScalar -ProjectRoot $projectRoot -Arguments @(
                'rev-parse',
                'HEAD^{tree}'
            )
            $trackedStatus = Get-GitScalar -ProjectRoot $projectRoot -Arguments @(
                'status',
                '--porcelain=v1',
                '--untracked-files=all'
            )
            $manifestIdentity = Get-CandidateManifestIdentity -ProjectRoot (
                $projectRoot
            )
            $result['repository'] = [ordered]@{
                expectedHead = $ExpectedHead
                actualHead = $actualHead
                expectedTree = $ExpectedTree
                actualTree = $actualTree
                trackedStatus = $trackedStatus
                candidateManifestBytes = [int64]$manifestIdentity.ByteCount
                expectedCandidateManifestBytes = (
                    $ExpectedCandidateManifestBytes
                )
                expectedCandidateManifestSha256 = (
                    $ExpectedCandidateManifestSha256
                )
                actualCandidateManifestSha256 = $manifestIdentity.Sha256
            }
            if ($actualHead -cne $ExpectedHead) {
                [void]$guardReasons.Add('HEAD_MISMATCH')
            }
            if ($actualTree -cne $ExpectedTree) {
                [void]$guardReasons.Add('TREE_MISMATCH')
            }
            if (-not [string]::IsNullOrEmpty($trackedStatus)) {
                [void]$guardReasons.Add('TRACKED_STATUS_NOT_CLEAN')
            }
            if ($manifestIdentity.ByteCount -ne
                $ExpectedCandidateManifestBytes) {
                [void]$guardReasons.Add('CANDIDATE_MANIFEST_BYTE_COUNT_MISMATCH')
            }
            if ($manifestIdentity.Sha256 -cne
                $ExpectedCandidateManifestSha256) {
                [void]$guardReasons.Add('CANDIDATE_MANIFEST_SHA256_MISMATCH')
            }
        }
        catch {
            [void]$guardReasons.Add('REPOSITORY_IDENTITY_FAILED')
            $result['repositoryIdentityError'] = Get-ExceptionRecord -Exception (
                $_.Exception
            )
        }
    }
}

$result['targetScriptPath'] = $targetScriptPath
$result['evidencePath'] = $evidencePath
$result['timeoutMilliseconds'] = $timeoutMilliseconds
$result['maximumStreamBytes'] = $maximumStreamBytes
$result['command'] = [ordered]@{
    executable = $powershellExecutable
    arguments = @($childArgumentVector)
    workingDirectory = $projectRoot
}

if (
    -not [string]::IsNullOrEmpty($evidencePath) -and
    (
        [System.IO.File]::Exists($evidencePath) -or
        [System.IO.Directory]::Exists($evidencePath)
    )
) {
    [void]$guardReasons.Add('EVIDENCE_PATH_ALREADY_EXISTS')
}

if ($guardReasons.Count -gt 0) {
    $result['classification'] = 'INPUT_GUARD_REJECTED'
    $result['guardReasons'] = @($guardReasons)
}
else {
    $result['guardAccepted'] = $true
    $result['childLaunchAttempted'] = $true
    $result['hostPowerShellLaunchAttempted'] = $true
    if ($Mode -ceq 'AUTHORIZED_EXECUTION') {
        $result['candidateExecutionAttempted'] = $true
        $result['outsideRootCandidateRuntimeTargetContactAttempted'] = $null
        $result['outsideRootCandidateRuntimeTargetContactDisposition'] = (
            'POSSIBLE_AFTER_AUTHORIZED_CHILD_START_CALLER_GOVERNED'
        )
    }
    try {
        $child = Invoke-BoundedChild `
            -FileName $powershellExecutable `
            -Arguments $childArguments `
            -WorkingDirectory $projectRoot `
            -TimeoutMilliseconds $timeoutMilliseconds `
            -MaximumStreamBytes $maximumStreamBytes
        $result['child'] = $child

        if ($Mode -ceq 'REHEARSAL') {
            $rehearsalExact = (
                $child.processStarted -and
                $child.exitCode -eq 23 -and
                -not $child.timedOut -and
                -not $child.outputLimitExceeded -and
                -not $child.outerProcessKillCallReturned -and
                $child.captureComplete -and
                $null -eq $child.captureError -and
                $child.stdoutObservedBytes -eq 156 -and
                $child.stdoutCapturedBytes -eq 156 -and
                $child.stdoutSha256 -ceq
                    'CD0192D27586391E65486795692772F638FC03182D7D1EB1E73DD714D3C46B54' -and
                $child.stderrObservedBytes -eq 43 -and
                $child.stderrCapturedBytes -eq 43 -and
                $child.stderrSha256 -ceq
                    '2A7D1EF140A85FB6DDCA8308C1ECB0BCE6E42251EF0461B7BB0294B7AC0C0940'
            )
            $result['rehearsalExact'] = [bool]$rehearsalExact
            if ($rehearsalExact) {
                $result['classification'] = 'REHEARSAL_CAPTURE_COMPLETE'
            }
            else {
                $result['classification'] = 'REHEARSAL_CAPTURE_MISMATCH'
            }
        }
        elseif (
            $child.processStarted -and
            -not $child.timedOut -and
            -not $child.outputLimitExceeded -and
            $child.captureComplete
        ) {
            if ($child.exitCode -eq 0) {
                $result['classification'] = 'AUTHORIZED_CHILD_EXITED_ZERO'
            }
            else {
                $result['classification'] = 'AUTHORIZED_CHILD_EXITED_NONZERO'
            }
        }
        else {
            $result['classification'] = 'AUTHORIZED_CHILD_CAPTURE_FAILED'
        }
    }
    catch {
        $result['classification'] = 'CHILD_DISPATCH_FAILED'
        $result['dispatchError'] = Get-ExceptionRecord -Exception $_.Exception
    }
}

$result['authorityDisposition'] = if ($Mode -ceq 'REHEARSAL') {
    'NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED'
}
else {
    'CALLER_GOVERNED_TIER_1_DISPOSITION_REQUIRED'
}
$result['terminalUtc'] = [DateTimeOffset]::UtcNow.ToString('o')
$result['evidenceCreateMode'] = 'CREATE_NEW_NO_OVERWRITE'
$result['evidenceDurabilityClaim'] = 'CALLER_MUST_VERIFY_POST_RETURN'
$result['evidenceWriteAttempted'] = (
    -not [string]::IsNullOrEmpty($evidencePath) -and
    -not [System.IO.File]::Exists($evidencePath) -and
    -not [System.IO.Directory]::Exists($evidencePath)
)
$json = ConvertTo-Json -Compress -Depth 10 -InputObject $result

if (
    -not [string]::IsNullOrEmpty($evidencePath) -and
    -not [System.IO.File]::Exists($evidencePath) -and
    -not [System.IO.Directory]::Exists($evidencePath)
) {
    try {
        [void](Write-CreateOnceUtf8Json `
            -LiteralPath $evidencePath `
            -Json $json)
    }
    catch {
        $result['classification'] = 'EVIDENCE_WRITE_FAILED'
        $result['evidenceWriteError'] = Get-ExceptionRecord -Exception (
            $_.Exception
        )
        $result['terminalUtc'] = [DateTimeOffset]::UtcNow.ToString('o')
        $json = ConvertTo-Json -Compress -Depth 10 -InputObject $result
    }
}

[Console]::Out.Write($json)
