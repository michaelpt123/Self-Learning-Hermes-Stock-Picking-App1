[CmdletBinding()]
param()

Microsoft.PowerShell.Core\Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$projectRoot = "C:\Projects\Market Rotation Intelligence Engine"
$payloadPath = [IO.Path]::Combine(
    $projectRoot,
    "scripts",
    "phase3b_same_disk_elevated_readonly_payload.ps1"
)
$authorizationPath = [IO.Path]::Combine(
    $projectRoot,
    "docs",
    "manifests",
    "phase3b_same_disk_elevated_readonly_preflight_attempt_11c41546728a42e5943169585340559f_authorization.md"
)
$expectedPayloadSha256 = "48FEC9F1FC5547EB1F5EF3222F419A400139F2A111177501914F4B3A57A06951"
$expectedPayloadLength = [long]117914
$expectedAuthorizationSha256 = "463B3C19E225F3BB0C474C5D45678AF12B4954371A1C4ECE68CBBC6C31C4FB5B"
$expectedAuthorizationLength = [long]10727
$attemptId = "11c41546728a42e5943169585340559f"
$childDeadlineMilliseconds = 300000
$parentDeadlineMilliseconds = 330000
$overallChildDeadlineMilliseconds = 375000

if (-not ([Convert].GetMethods().Name -contains "ToHexString") -or
    -not [Enum]::IsDefined([IO.Pipes.PipeOptions], "CurrentUserOnly") -or
    $PSVersionTable.PSEdition -cne "Core" -or
    $PSVersionTable.PSVersion -lt [version]"7.0") {
    throw "Launcher requires PowerShell 7 with current-user-only pipe support."
}
if (-not [regex]::IsMatch($attemptId, "^[0-9a-f]{32}$")) {
    throw "Launcher contains an invalid frozen attempt identifier."
}

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if ($identity.IsSystem -or $principal.IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator
    )) {
    throw "Launcher must run under the current non-elevated, non-SYSTEM token."
}

function Get-Sha256Hex {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)

    $sha256 = [Security.Cryptography.SHA256]::Create()
    try {
        return [Convert]::ToHexString($sha256.ComputeHash($Bytes))
    }
    finally {
        $sha256.Dispose()
    }
}

function Assert-FrozenFile {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][long]$ExpectedLength,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256
    )

    if ($ExpectedLength -le 0 -or
        -not [regex]::IsMatch($ExpectedSha256, "^[0-9A-F]{64}$")) {
        throw "Launcher contains an incomplete frozen-file identity."
    }
    $bytes = [IO.File]::ReadAllBytes($Path)
    if ($bytes.LongLength -ne $ExpectedLength) {
        throw "Frozen file length mismatch: $Path"
    }
    $actualSha256 = Get-Sha256Hex -Bytes $bytes
    if (-not [Security.Cryptography.CryptographicOperations]::FixedTimeEquals(
            [Convert]::FromHexString($actualSha256),
            [Convert]::FromHexString($ExpectedSha256)
        )) {
        throw "Frozen file SHA-256 mismatch: $Path"
    }
    return ,$bytes
}

$authorizationBytes = Assert-FrozenFile -Path $authorizationPath -ExpectedLength $expectedAuthorizationLength -ExpectedSha256 $expectedAuthorizationSha256
$payloadBytes = Assert-FrozenFile -Path $payloadPath -ExpectedLength $expectedPayloadLength -ExpectedSha256 $expectedPayloadSha256

$pipeName = "mrie-r3-" + [Guid]::NewGuid().ToString("N")
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try {
    $channelKeyBytes = [byte[]]::new(32)
    $rng.GetBytes($channelKeyBytes)
    $channelKeyHex = [Convert]::ToHexString($channelKeyBytes)
}
finally {
    $rng.Dispose()
}

$payloadText = [Text.UTF8Encoding]::new($false).GetString($payloadBytes)
$payloadPipeName = "mrie-p3-payload-" + [Guid]::NewGuid().ToString("N")
$replacements = [ordered]@{
    "__MRIE_PIPE_NAME__"            = $pipeName
    "__MRIE_ATTEMPT_ID__"           = $attemptId
    "__MRIE_EXPECTED_USER_SID__"    = $identity.User.Value
    "__MRIE_TEMPLATE_SHA256__"      = $expectedPayloadSha256
    "__MRIE_AUTHORIZATION_SHA256__" = $expectedAuthorizationSha256
}
foreach ($placeholder in $replacements.Keys) {
    if (($payloadText.Split($placeholder).Count - 1) -ne 1) {
        throw "Payload placeholder count is not exactly one: $placeholder"
    }
    $payloadText = $payloadText.Replace(
        $placeholder,
        $replacements[$placeholder]
    )
}
if (($payloadText.Split("__MRIE_CHANNEL_KEY__").Count - 1) -ne 1 -or
    [regex]::IsMatch(
        $payloadText.Replace("__MRIE_CHANNEL_KEY__", ""),
        "__MRIE_"
    )) {
    throw "Payload contains an invalid unresolved-placeholder set."
}

$expandedPayloadBytes = [Text.UTF8Encoding]::new($false).GetBytes($payloadText)
$expandedPayloadSha256 = Get-Sha256Hex -Bytes $expandedPayloadBytes
$executedPayloadText = $payloadText.Replace(
    "__MRIE_CHANNEL_KEY__",
    $channelKeyHex
)
$executedPayloadBytes = [Text.UTF8Encoding]::new($false).GetBytes(
    $executedPayloadText
)
$executedPayloadSha256 = Get-Sha256Hex -Bytes $executedPayloadBytes
$stub = '$ErrorActionPreference="Stop";$n="' + $payloadPipeName + '";$h="' +
    $expandedPayloadSha256 + '";$k="' + $channelKeyHex + '";$eh="' +
    $executedPayloadSha256 + '";$l=' + $expandedPayloadBytes.LongLength +
    ';$el=' + $executedPayloadBytes.LongLength +
    ';$e=[Environment].GetMethod("Exit",[type[]]@([int]));$z=' +
    '[Linq.Expressions.Expression]::Parameter([object],"s");$c=' +
    '[Linq.Expressions.Expression]::Call($e,' +
    '[Linq.Expressions.Expression]::Constant(123));$d=' +
    '[Linq.Expressions.Expression]::Lambda([Threading.TimerCallback],$c,' +
    '[Linq.Expressions.ParameterExpression[]]@($z)).Compile();$t=' +
    '[Threading.Timer]::new($d,$null,360000,' +
    '[Threading.Timeout]::Infinite);try{$p=' +
    '[IO.Pipes.NamedPipeClientStream]::new(".",$n,' +
    '[IO.Pipes.PipeDirection]::In);try{$p.Connect(30000);' +
    '$m=[IO.MemoryStream]::new();try{$x=$p.CopyToAsync($m);' +
    'if(-not$x.Wait(30000)){[Environment]::Exit(123)};' +
    '[void]$x.GetAwaiter().GetResult();$b=$m.ToArray()}' +
    'finally{$m.Dispose()}}finally{$p.Dispose()};if($b.LongLength-ne$l)' +
    '{throw "Payload length mismatch."};$q=' +
    '[Security.Cryptography.SHA256]::Create();try{$a=' +
    '([BitConverter]::ToString($q.ComputeHash($b))).Replace("-","")}' +
    'finally{$q.Dispose()};if($a-cne$h){throw "Payload hash mismatch."}' +
    ';' +
    '$s=[Text.UTF8Encoding]::new($false).GetString($b);$u=' +
    '"__MRIE_CHANNEL_KEY__";if(([regex]::Matches($s,' +
    '[regex]::Escape($u))).Count-ne1)' +
    '{throw "Channel-key placeholder mismatch."};$s=$s.Replace($u,$k);' +
    '$j=[Text.UTF8Encoding]::new($false).GetBytes($s);if($j.LongLength-ne$el)' +
    '{throw "Executed payload length mismatch."};$v=' +
    '[Security.Cryptography.SHA256]::Create();try{$w=' +
    '([BitConverter]::ToString($v.ComputeHash($j))).Replace("-","")}' +
    'finally{$v.Dispose()};if($w-cne$eh){throw "Executed payload hash mismatch."};' +
    '&([ScriptBlock]::Create($s))}finally{' +
    '[void]$t.Change([Threading.Timeout]::Infinite,' +
    '[Threading.Timeout]::Infinite);$t.Dispose()}'
$encodedCommand = [Convert]::ToBase64String(
    [Text.Encoding]::Unicode.GetBytes($stub)
)
if ($encodedCommand.Length -gt 6000) {
    throw "Hash-verifying in-memory loader exceeds its frozen launch limit."
}

$pipeOptions = [IO.Pipes.PipeOptions]::Asynchronous -bor
    [IO.Pipes.PipeOptions]::CurrentUserOnly
$payloadServer = [IO.Pipes.NamedPipeServerStream]::new(
    $payloadPipeName,
    [IO.Pipes.PipeDirection]::Out,
    1,
    [IO.Pipes.PipeTransmissionMode]::Byte,
    $pipeOptions
)
$server = [IO.Pipes.NamedPipeServerStream]::new(
    $pipeName,
    [IO.Pipes.PipeDirection]::In,
    1,
    [IO.Pipes.PipeTransmissionMode]::Byte,
    $pipeOptions
)

$systemDirectory = [Environment]::SystemDirectory
if (-not $systemDirectory.Equals(
        "C:\Windows\System32",
        [StringComparison]::OrdinalIgnoreCase
    )) {
    throw "Trusted System32 path does not match the frozen host baseline."
}
$windowsDirectory = [IO.Directory]::GetParent($systemDirectory).FullName
$powerShellHome = [IO.Path]::Combine(
    $systemDirectory,
    "WindowsPowerShell",
    "v1.0"
)
$powerShellPath = [IO.Path]::Combine($powerShellHome, "powershell.exe")
$moduleRoot = [IO.Path]::Combine($powerShellHome, "Modules")
$commandPath = [IO.Path]::Combine($systemDirectory, "cmd.exe")
if (-not [IO.File]::Exists($powerShellPath) -or
    -not [IO.File]::Exists($commandPath) -or
    -not [IO.Directory]::Exists($moduleRoot)) {
    throw "A trusted Windows runtime path is missing."
}

$childEnvironment = [ordered]@{
    "SystemRoot"                    = $windowsDirectory
    "WINDIR"                       = $windowsDirectory
    "SystemDrive"                  = "C:"
    "USERPROFILE"                  = "C:\Users\Michael"
    "COMSPEC"                      = $commandPath
    "PATH"                         = [string]::Join(
        ";",
        @(
            $systemDirectory,
            [IO.Path]::Combine($systemDirectory, "Wbem"),
            $powerShellHome,
            $windowsDirectory
        )
    )
    "PSModulePath"                 = $moduleRoot
}
$priorEnvironment = [ordered]@{}
foreach ($entry in [Environment]::GetEnvironmentVariables(
        [EnvironmentVariableTarget]::Process
    ).GetEnumerator()) {
    $priorEnvironment[[string]$entry.Key] = [string]$entry.Value
}

$child = $null
$childLifetimeStopwatch = $null
$reader = $null
$transcript = $null
$transportError = $null
try {
    $payloadConnection = $payloadServer.WaitForConnectionAsync()
    $connection = $server.WaitForConnectionAsync()
    try {
        foreach ($name in @($priorEnvironment.Keys)) {
            [Environment]::SetEnvironmentVariable(
                $name,
                $null,
                [EnvironmentVariableTarget]::Process
            )
        }
        foreach ($name in @($childEnvironment.Keys)) {
            [Environment]::SetEnvironmentVariable(
                $name,
                $childEnvironment[$name],
                [EnvironmentVariableTarget]::Process
            )
        }
        $startInfo = [Diagnostics.ProcessStartInfo]::new()
        $startInfo.FileName = $powerShellPath
        $startInfo.Arguments = [string]::Join(
            " ",
            @(
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-EncodedCommand",
                $encodedCommand
            )
        )
        $startInfo.WorkingDirectory = $systemDirectory
        $startInfo.UseShellExecute = $true
        $startInfo.Verb = "runas"
        $startInfo.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
        $child = [Diagnostics.Process]::Start($startInfo)
        if ($null -eq $child) {
            throw "Elevated Windows PowerShell process did not start."
        }
        $childLifetimeStopwatch = [Diagnostics.Stopwatch]::StartNew()
    }
    finally {
        foreach ($name in @($childEnvironment.Keys)) {
            [Environment]::SetEnvironmentVariable(
                $name,
                $null,
                [EnvironmentVariableTarget]::Process
            )
        }
        foreach ($name in @($priorEnvironment.Keys)) {
            [Environment]::SetEnvironmentVariable(
                $name,
                $priorEnvironment[$name],
                [EnvironmentVariableTarget]::Process
            )
        }
    }

    if (-not $payloadConnection.Wait(35000)) {
        throw "Timed out waiting for the elevated in-memory payload channel."
    }
    $payloadWrite = $payloadServer.WriteAsync(
        $expandedPayloadBytes,
        0,
        $expandedPayloadBytes.Length
    )
    if (-not $payloadWrite.Wait(60000)) {
        throw "Timed out sending the bounded in-memory payload."
    }
    $payloadWrite.GetAwaiter().GetResult()
    $payloadServer.Flush()
    $payloadServer.Dispose()
    $payloadServer = $null

    if (-not $connection.Wait(75000)) {
        throw "Timed out waiting for the elevated result channel."
    }
    $reader = [IO.StreamReader]::new(
        $server,
        [Text.UTF8Encoding]::new($false),
        $true,
        4096,
        $true
    )
    $readTask = $reader.ReadToEndAsync()
    if (-not $readTask.Wait($parentDeadlineMilliseconds)) {
        throw "Timed out waiting for the bounded elevated payload transcript."
    }
    $transcript = $readTask.GetAwaiter().GetResult()
    if ($transcript.Length -gt 6291456) {
        throw "Elevated payload transcript exceeds the six-megabyte limit."
    }
    if (-not $child.WaitForExit(15000)) {
        throw "Elevated payload did not exit after its result channel closed."
    }
}
catch {
    $transportError = $_.Exception.Message
}
finally {
    if ($null -ne $payloadServer) {
        $payloadServer.Dispose()
    }
    if ($null -ne $reader) {
        $reader.Dispose()
    }
    $server.Dispose()
    if ($null -ne $child) {
        try {
            if (-not $child.HasExited) {
                $elapsedMilliseconds = if ($null -ne $childLifetimeStopwatch) {
                    [long]$childLifetimeStopwatch.ElapsedMilliseconds
                }
                else {
                    [long]0
                }
                $remainingMilliseconds = [Math]::Max(
                    [long]0,
                    [long]$overallChildDeadlineMilliseconds -
                        $elapsedMilliseconds
                )
                if ($remainingMilliseconds -gt 0) {
                    [void]$child.WaitForExit([int]$remainingMilliseconds)
                }
            }
        }
        catch {
            if ($null -eq $transportError) {
                $transportError = $_.Exception.Message
            }
        }
    }
}

$childProcessId = if ($null -ne $child) { $child.Id } else { $null }
$childReconciled = $false
$childExitCode = $null
if ($null -ne $child) {
    try {
        $childReconciled = $child.HasExited
        if ($childReconciled) {
            $childExitCode = $child.ExitCode
        }
    }
    catch {
        if ($null -eq $transportError) {
            $transportError = $_.Exception.Message
        }
    }
}

function Get-HmacHex {
    param([Parameter(Mandatory = $true)][string]$Text)

    $hmac = [Security.Cryptography.HMACSHA256]::new($channelKeyBytes)
    try {
        return [Convert]::ToHexString(
            $hmac.ComputeHash([Text.Encoding]::UTF8.GetBytes($Text))
        )
    }
    finally {
        $hmac.Dispose()
    }
}

$lines = @()
$frames = [Collections.Generic.List[object]]::new()
$validationError = $null
$queryStartingAuthenticated = $false
$resultStatus = $null
try {
    if ([string]::IsNullOrWhiteSpace($transcript)) {
        throw "Elevated payload returned no authenticated frames."
    }
    foreach ($line in [regex]::Split($transcript.Trim(), "\r?\n")) {
        if (-not [string]::IsNullOrWhiteSpace($line)) {
            $lines += $line
        }
    }
    if ($lines.Count -gt 3) {
        throw "Elevated payload returned more than three frames."
    }
    $expectedFrameTypes = @("CHILD_STARTED", "QUERY_STARTING", "RESULT")
    for ($index = 0; $index -lt $lines.Count; $index++) {
        $document = $null
        try {
            $document = [Text.Json.JsonDocument]::Parse($lines[$index])
            $root = $document.RootElement
            $schema = $root.GetProperty("schema_version").GetString()
            $frameAttemptId = $root.GetProperty("attempt_id").GetString()
            $sequence = $root.GetProperty("sequence").GetInt32()
            $type = $root.GetProperty("type").GetString()
            $payloadJson = $root.GetProperty("payload_json").GetString()
            $actualHmac = $root.GetProperty("hmac_sha256").GetString()
            if ($schema -cne "mrie.elevated_pipe_frame.v1" -or
                $frameAttemptId -cne $attemptId -or
                $sequence -ne ($index + 1) -or
                [string]::IsNullOrWhiteSpace($payloadJson) -or
                -not [regex]::IsMatch($actualHmac, "^[0-9A-F]{64}$")) {
                throw "Elevated payload frame envelope validation failed."
            }
            $macInput = [string]::Concat(
                $attemptId, "|", $sequence, "|", $type, "|", $payloadJson
            )
            $expectedHmac = Get-HmacHex -Text $macInput
            if (-not [Security.Cryptography.CryptographicOperations]::FixedTimeEquals(
                    [Convert]::FromHexString($actualHmac),
                    [Convert]::FromHexString($expectedHmac)
                )) {
                throw "Elevated payload frame HMAC validation failed."
            }
            [void]$frames.Add([ordered]@{
                sequence     = $sequence
                type         = $type
                payload_json = $payloadJson
            })
            if ($type -cne $expectedFrameTypes[$index]) {
                throw "Elevated payload frame type sequence is invalid."
            }
        }
        finally {
            if ($null -ne $document) {
                $document.Dispose()
            }
        }
    }

    if ($frames.Count -ge 1) {
        $startedDocument = [Text.Json.JsonDocument]::Parse(
            $frames[0].payload_json
        )
        try {
            $startedRoot = $startedDocument.RootElement
            if ($startedRoot.GetProperty("process_id").GetInt32() -ne
                    $childProcessId -or
                $startedRoot.GetProperty("user_sid").GetString() -cne
                    $identity.User.Value -or
                $startedRoot.GetProperty(
                    "payload_template_sha256"
                ).GetString() -cne $expectedPayloadSha256 -or
                $startedRoot.GetProperty("authorization_sha256").GetString() -cne
                    $expectedAuthorizationSha256) {
                throw "Elevated child identity or frozen provenance validation failed."
            }
        }
        finally {
            $startedDocument.Dispose()
        }
    }

    if ($frames.Count -ge 2) {
        $queryDocument = [Text.Json.JsonDocument]::Parse(
            $frames[1].payload_json
        )
        try {
            $queryRoot = $queryDocument.RootElement
            if ([string]::IsNullOrWhiteSpace(
                    $queryRoot.GetProperty("query_started_at").GetString()
                ) -or
                $queryRoot.GetProperty("first_query").GetString() -cne
                    "Storage\Get-Disk -Number 0" -or
                $queryRoot.GetProperty("authorized_scope").GetString() -cne
                    "exact Disk 0 and C:") {
                throw "Elevated query-start frame validation failed."
            }
            $queryStartingAuthenticated = $true
        }
        finally {
            $queryDocument.Dispose()
        }
    }

    if ($frames.Count -ge 3) {
        $resultDocument = [Text.Json.JsonDocument]::Parse(
            $frames[2].payload_json
        )
        try {
            $resultRoot = $resultDocument.RootElement
            $resultStatus = $resultRoot.GetProperty("status").GetString()
            if ($resultRoot.GetProperty("schema_version").GetString() -cne
                    "mrie.same_disk_elevated_readonly_preflight.v3" -or
                $resultRoot.GetProperty("attempt_id").GetString() -cne
                    $attemptId -or
                $resultRoot.GetProperty(
                    "payload_template_sha256"
                ).GetString() -cne $expectedPayloadSha256 -or
                $resultRoot.GetProperty("authorization_sha256").GetString() -cne
                    $expectedAuthorizationSha256 -or
                $resultStatus -notin @(
                    "EVIDENCE_COMPLETE",
                    "NOT_READY",
                    "DATA_INSUFFICIENT",
                    "DRIFT_BLOCKED"
                )) {
                throw "Elevated result provenance or status validation failed."
            }
        }
        finally {
            $resultDocument.Dispose()
        }
    }

    if ($lines.Count -ne 3) {
        throw "Elevated payload returned an incomplete frame sequence."
    }
}
catch {
    $validationError = $_.Exception.Message
}

$success = $null -eq $transportError -and
    $null -eq $validationError -and
    $childReconciled -and
    $childExitCode -eq 0 -and
    $frames.Count -eq 3 -and
    $queryStartingAuthenticated

if (-not $success) {
    $failure = [ordered]@{
        schema_version             = "mrie.same_disk_elevated_readonly_launcher_failure.v1"
        attempt_id                 = $attemptId
        authority_consumed         = $true
        disposition                = "NO_RETRY_AUTHORITY_CONSUMED"
        observed_at                = [DateTimeOffset]::Now.ToString("o")
        child_started              = $null -ne $child
        child_process_id           = $childProcessId
        child_reconciled           = $childReconciled
        child_exit_code            = $childExitCode
        transport_error            = $transportError
        validation_error           = $validationError
        query_start_authenticated  = $queryStartingAuthenticated
        authenticated_frame_count = $frames.Count
        authenticated_frames       = @($frames)
        result_status              = $resultStatus
    }
    if ($null -ne $child) {
        $child.Dispose()
    }
    $failureJson = $failure |
        Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 8 -Compress
    [Console]::Out.WriteLine($failureJson)
    exit 1
}

if ($null -ne $child) {
    $child.Dispose()
}
[Console]::Out.WriteLine($frames[2].payload_json)
