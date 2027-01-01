[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PlanPath,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$ExpectedPlanSha256
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$PSModuleAutoLoadingPreference = 'None'

$script:AuthorityConsumed = $false
$script:TerminalPublished = $false
$script:RawBytes = $null
$script:DecodedChars = $null
$script:DecodedCount = 0

$script:AuthorizedRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$script:ReaderPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3d_rule185_diagnostic_reader.ps1'
$script:RehearsalPlanPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\plans\rule186-diagnostic-reader-rehearsal\4c2e1a97d8b3406f9e51c72ab4830d65\attempt-000001\action-plan.json'
$script:DiagnosticPlanPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\plans\rule186-diagnostic-redacted-review\2b7e94c1a8d34f60b5c719e2036ad48f\attempt-000001\action-plan.json'
$script:RehearsalInputPath = 'C:\Projects\Market Rotation Intelligence Engine\tests\fixtures\rule185_diagnostic_reader_inert_stderr.bin'
$script:DiagnosticInputPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions\inert-official-document-text-rehearsal\f1763d9a4b2c4e08a7516d0c9e2b483f\attempt-000001\evidence\raw-child-stderr.bin'
$script:ActionsRoot = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions'
$script:HostPath = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'

function Get-UpperSha256 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString(
            $algorithm.ComputeHash($Bytes)
        )).Replace('-', '')
    }
    finally {
        $algorithm.Dispose()
    }
}

function Get-FullPathStrict {
    param([Parameter(Mandatory = $true)][string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) {
        throw 'PATH_EMPTY'
    }
    if (-not [System.IO.Path]::IsPathRooted($Path) -or
        $Path.StartsWith('\\', [System.StringComparison]::Ordinal) -or
        $Path.StartsWith('\\?\', [System.StringComparison]::Ordinal) -or
        $Path.StartsWith('\\.\', [System.StringComparison]::Ordinal) -or
        $Path.StartsWith('\??\', [System.StringComparison]::Ordinal) -or
        $Path.Length -lt 3 -or
        $Path[1] -ne [char]':' -or
        $Path.IndexOf(':', 2) -ge 0) {
        throw 'PATH_FORM'
    }
    $full = [System.IO.Path]::GetFullPath($Path)
    if ($full -cne $Path) {
        throw 'PATH_NOT_CANONICAL'
    }
    return $full
}

function Assert-InRoot {
    param(
        [Parameter(Mandatory = $true)][string]$Path
    )
    $prefix = $script:AuthorizedRoot.TrimEnd('\') + '\'
    if (-not $Path.StartsWith(
        $prefix,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        throw 'PATH_OUTSIDE_ROOT'
    }
}

function Assert-DirectoryAttributes {
    param([Parameter(Mandatory = $true)][string]$Path)
    if (-not [System.IO.Directory]::Exists($Path) -or
        [System.IO.File]::Exists($Path)) {
        throw 'DIRECTORY_REQUIRED'
    }
    $attributes = [System.IO.File]::GetAttributes($Path)
    if (($attributes -band [System.IO.FileAttributes]::Directory) -eq 0 -or
        ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($attributes -band [System.IO.FileAttributes]::Device) -ne 0) {
        throw 'DIRECTORY_ATTRIBUTES'
    }
}

function Assert-ExistingChain {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][ValidateSet('FILE', 'DIRECTORY')]
        [string]$LeafKind
    )
    Assert-DirectoryAttributes -Path $script:AuthorizedRoot
    Assert-InRoot -Path $Path
    $relative = $Path.Substring(
        $script:AuthorizedRoot.TrimEnd('\').Length
    ).TrimStart('\')
    $segments = $relative.Split(
        [char[]]@('\'),
        [System.StringSplitOptions]::RemoveEmptyEntries
    )
    if ($segments.Length -lt 1) {
        throw 'PATH_SEGMENTS'
    }
    $current = $script:AuthorizedRoot.TrimEnd('\')
    for ($index = 0; $index -lt $segments.Length; $index += 1) {
        $current = [System.IO.Path]::Combine($current, $segments[$index])
        $isLeaf = $index -eq ($segments.Length - 1)
        if ($isLeaf -and $LeafKind -ceq 'FILE') {
            if (-not [System.IO.File]::Exists($current) -or
                [System.IO.Directory]::Exists($current)) {
                throw 'FILE_REQUIRED'
            }
            $attributes = [System.IO.File]::GetAttributes($current)
            if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::Device) -ne 0) {
                throw 'FILE_ATTRIBUTES'
            }
        }
        else {
            Assert-DirectoryAttributes -Path $current
        }
    }
}

function Get-RegularFileState {
    param([Parameter(Mandatory = $true)][string]$Path)
    Assert-ExistingChain -Path $Path -LeafKind 'FILE'
    $item = New-Object System.IO.FileInfo($Path)
    $item.Refresh()
    if (-not $item.Exists) {
        throw 'FILE_STATE_ABSENT'
    }
    $attributes = $item.Attributes
    if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
        ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($attributes -band [System.IO.FileAttributes]::Device) -ne 0) {
        throw 'FILE_STATE_ATTRIBUTES'
    }
    return [ordered]@{
        attributes = [int64]$attributes
        creation_utc_ticks = $item.CreationTimeUtc.Ticks
        last_write_utc_ticks = $item.LastWriteTimeUtc.Ticks
        length = $item.Length
    }
}

function Assert-FileStateEqual {
    param(
        [Parameter(Mandatory = $true)]$Expected,
        [Parameter(Mandatory = $true)]$Observed
    )
    foreach ($name in @(
        'attributes',
        'creation_utc_ticks',
        'last_write_utc_ticks',
        'length'
    )) {
        if ($Expected[$name] -ne $Observed[$name]) {
            throw 'FILE_STATE_DRIFT'
        }
    }
}

function Assert-ExactPlanKeys {
    param([Parameter(Mandatory = $true)]$Plan)
    $expected = @(
        'action_id',
        'attempt',
        'authorized_root',
        'child_process_absence',
        'child_process_creation',
        'clean_environment_proof',
        'direct_file_id_proof',
        'environment_contract',
        'expected_input_byte_count',
        'expected_input_sha256',
        'expected_plan_sha256_source',
        'filesystem_access_evidence',
        'filesystem_containment',
        'final_handle_path_proof',
        'hermeticity',
        'host_assurance',
        'host_count_maximum',
        'host_path',
        'input_identity_assurance',
        'input_path',
        'input_role',
        'launch_argument_contract',
        'maximum_input_bytes',
        'maximum_summary_bytes',
        'maximum_terminal_bytes',
        'mode',
        'network_egress_protection',
        'no_raw_disclosure',
        'orchestration_assurance',
        'outer_deadline_ms',
        'plan_path',
        'pre_post_path_revalidation',
        'process_tree_containment',
        'reader_path',
        'reader_sha256',
        'redactor_schema',
        'retry_allowed',
        'same_account_concurrent_mutation_assumption',
        'same_account_concurrent_mutation_protection',
        'schema',
        'stderr_maximum_bytes',
        'stdout_maximum_bytes',
        'terminal_path',
        'transport_contract',
        'working_directory'
    )
    $actual = @($Plan.PSObject.Properties.Name)
    if ($actual.Count -ne $expected.Count) {
        throw 'PLAN_KEY_COUNT'
    }
    for ($index = 0; $index -lt $expected.Count; $index += 1) {
        if ($actual[$index] -cne $expected[$index]) {
            throw 'PLAN_KEYS_OR_ORDER'
        }
    }
}

function Test-ContainsAsciiToken {
    param(
        [Parameter(Mandatory = $true)][char[]]$Characters,
        [Parameter(Mandatory = $true)][int]$CharacterCount,
        [Parameter(Mandatory = $true)][string]$Token
    )
    if ($Token.Length -lt 1 -or $Token.Length -gt $CharacterCount) {
        return $false
    }
    $lastStart = $CharacterCount - $Token.Length
    for ($start = 0; $start -le $lastStart; $start += 1) {
        $matched = $true
        for ($offset = 0; $offset -lt $Token.Length; $offset += 1) {
            $left = [int][char]$Characters[$start + $offset]
            $right = [int][char]$Token[$offset]
            if ($left -ge 65 -and $left -le 90) {
                $left += 32
            }
            if ($right -ge 65 -and $right -le 90) {
                $right += 32
            }
            if ($left -ne $right) {
                $matched = $false
                break
            }
        }
        if ($matched) {
            return $true
        }
    }
    return $false
}

function Test-AnyAsciiToken {
    param(
        [Parameter(Mandatory = $true)][char[]]$Characters,
        [Parameter(Mandatory = $true)][int]$CharacterCount,
        [Parameter(Mandatory = $true)][string[]]$Tokens
    )
    foreach ($token in $Tokens) {
        if (Test-ContainsAsciiToken `
            -Characters $Characters `
            -CharacterCount $CharacterCount `
            -Token $token) {
            return $true
        }
    }
    return $false
}

function Get-RedactedSummary {
    param(
        [Parameter(Mandatory = $true)][char[]]$Characters,
        [Parameter(Mandatory = $true)][int]$CharacterCount,
        [Parameter(Mandatory = $true)][int]$ByteCount
    )
    $definitions = [ordered]@{
        ACCESS_DENIED = @('access denied', 'access_denied', 'access-denied', 'unauthorizedaccess')
        BROKEN_PIPE = @('broken pipe', 'broken_pipe', 'broken-pipe')
        CANNOT_WRITE = @('cannot write', 'cannot_write', 'cannot-write', 'write failed', 'write_failed', 'write-failed')
        CLEANUP_FAILURE = @('cleanup failure', 'cleanup_failure', 'cleanup-failure')
        COMMAND_NOT_FOUND = @('commandnotfound', 'not recognized as the name')
        ENTRY_OUTCOME_MISSING = @('entry outcome missing', 'entry_outcome_missing', 'entry-outcome-missing', 'entry outcome unavailable')
        FILE_NOT_FOUND = @('filenotfound', 'could not find file')
        IDENTIFIER_ALREADY_DECLARED = @('identifier', 'already been declared')
        INVALID_OPERATION = @('invalidoperationexception')
        IO_EXCEPTION = @('ioexception')
        JS_KERNEL = @('js kernel', 'js_kernel', 'js-kernel')
        NODE_REPL = @('node repl', 'node_repl', 'node-repl', 'noderepl')
        NULL_REFERENCE = @('nullreferenceexception')
        OBJECT_DISPOSED = @('objectdisposedexception')
        PARAMETER_BINDING = @('parameterbinding')
        PARSER_ERROR = @('parsererror', 'parse error', 'parse_error', 'parse-error')
        PIPE_ENDED = @('pipe has been ended', 'pipe ended', 'pipe closed')
        REFERENCE_ERROR = @('referenceerror')
        RESET = @('reset')
        STDERR = @('stderr')
        STDIN_WRITE = @('stdin write', 'stdin_write', 'stdin-write')
        STDOUT = @('stdout')
        SYNTAX_ERROR = @('syntaxerror')
        TIMEOUT = @('timed out', 'timed_out', 'timed-out', 'timeout')
        TYPE_ERROR = @('typeerror')
    }
    $labels = New-Object System.Collections.Generic.List[string]
    foreach ($entry in $definitions.GetEnumerator()) {
        $isMatch = Test-AnyAsciiToken `
            -Characters $Characters `
            -CharacterCount $CharacterCount `
            -Tokens ([string[]]$entry.Value)
        if ($entry.Key -ceq 'IDENTIFIER_ALREADY_DECLARED') {
            $isMatch = $isMatch -and (
                Test-ContainsAsciiToken `
                    -Characters $Characters `
                    -CharacterCount $CharacterCount `
                    -Token 'identifier'
            ) -and (
                Test-ContainsAsciiToken `
                    -Characters $Characters `
                    -CharacterCount $CharacterCount `
                    -Token 'already'
            ) -and (
                Test-ContainsAsciiToken `
                    -Characters $Characters `
                    -CharacterCount $CharacterCount `
                    -Token 'declared'
            )
        }
        if ($isMatch) {
            [void]$labels.Add([string]$entry.Key)
        }
    }

    $cause = 'UNCLASSIFIED_BOUNDED_DIAGNOSTIC'
    if ($labels.Contains('STDIN_WRITE') -and
        ($labels.Contains('PIPE_ENDED') -or $labels.Contains('BROKEN_PIPE'))) {
        $cause = 'STDIN_WRITE_PIPE_ENDED'
    }
    elseif ($labels.Contains('IO_EXCEPTION') -and
        ($labels.Contains('PIPE_ENDED') -or $labels.Contains('BROKEN_PIPE'))) {
        $cause = 'IO_PIPE_ENDED'
    }
    elseif ($labels.Contains('IDENTIFIER_ALREADY_DECLARED') -and
        $labels.Contains('SYNTAX_ERROR')) {
        $cause = 'TOP_LEVEL_BINDING_REDECLARATION'
    }
    elseif ($labels.Contains('OBJECT_DISPOSED')) {
        $cause = 'OBJECT_DISPOSED'
    }
    elseif ($labels.Contains('ACCESS_DENIED')) {
        $cause = 'ACCESS_DENIED'
    }
    elseif ($labels.Contains('FILE_NOT_FOUND')) {
        $cause = 'FILE_NOT_FOUND'
    }
    elseif ($labels.Contains('PARSER_ERROR') -or
        $labels.Contains('SYNTAX_ERROR')) {
        $cause = 'PARSER_OR_SYNTAX_ERROR'
    }
    elseif ($labels.Contains('TYPE_ERROR')) {
        $cause = 'TYPE_ERROR'
    }
    elseif ($labels.Contains('REFERENCE_ERROR') -or
        $labels.Contains('NULL_REFERENCE')) {
        $cause = 'REFERENCE_ERROR'
    }
    elseif ($labels.Contains('TIMEOUT')) {
        $cause = 'TIMEOUT'
    }
    elseif ($labels.Contains('ENTRY_OUTCOME_MISSING')) {
        $cause = 'ENTRY_OUTCOME_MISSING'
    }

    $lineCount = 1
    for ($index = 0; $index -lt $CharacterCount; $index += 1) {
        if ($Characters[$index] -eq [char]10) {
            $lineCount += 1
        }
    }
    return [ordered]@{
        byte_count = $ByteCount
        cause_code = $cause
        decoded_character_count = $CharacterCount
        line_count = $lineCount
        matched_labels = @($labels.ToArray())
        redactor_schema = 'mrie.rule186.closed_dictionary_redactor.v2'
    }
}

function Clear-SensitiveBuffers {
    if ($null -ne $script:RawBytes) {
        [System.Array]::Clear(
            $script:RawBytes,
            0,
            $script:RawBytes.Length
        )
        $script:RawBytes = $null
    }
    if ($null -ne $script:DecodedChars) {
        [System.Array]::Clear(
            $script:DecodedChars,
            0,
            $script:DecodedChars.Length
        )
        $script:DecodedChars = $null
    }
    $script:DecodedCount = 0
}

function New-ExactTerminalParent {
    param(
        [Parameter(Mandatory = $true)][string]$ActionName,
        [Parameter(Mandatory = $true)][string]$ActionId,
        [Parameter(Mandatory = $true)][string]$TerminalPath
    )
    Assert-ExistingChain -Path $script:ActionsRoot -LeafKind 'DIRECTORY'
    $actionRoot = [System.IO.Path]::Combine($script:ActionsRoot, $ActionName)
    $actionIdRoot = [System.IO.Path]::Combine($actionRoot, $ActionId)
    $attemptRoot = [System.IO.Path]::Combine($actionIdRoot, 'attempt-000001')
    $expectedTerminal = [System.IO.Path]::Combine($attemptRoot, 'terminal.json')
    if ($TerminalPath -cne $expectedTerminal) {
        throw 'TERMINAL_BINDING'
    }
    foreach ($path in @($actionRoot, $actionIdRoot, $attemptRoot)) {
        Assert-InRoot -Path $path
        if ([System.IO.File]::Exists($path) -or
            [System.IO.Directory]::Exists($path)) {
            throw 'TERMINAL_NAMESPACE_COLLISION'
        }
        [System.IO.Directory]::CreateDirectory($path) | Out-Null
        Assert-DirectoryAttributes -Path $path
    }
    if ([System.IO.File]::Exists($TerminalPath) -or
        [System.IO.Directory]::Exists($TerminalPath)) {
        throw 'TERMINAL_PREEXISTS'
    }
    return $attemptRoot
}

function Write-CanonicalTerminal {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Parent,
        [Parameter(Mandatory = $true)]$Terminal,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    $encoding = New-Object System.Text.UTF8Encoding($false)
    $json = $Terminal | ConvertTo-Json -Compress -Depth 8
    $canonical = $encoding.GetBytes($json + [char]10)
    $readback = $null
    try {
        if ($canonical.Length -lt 1 -or $canonical.Length -gt $MaximumBytes) {
            throw 'TERMINAL_BOUND'
        }
        Assert-ExistingChain -Path $Parent -LeafKind 'DIRECTORY'
        if ([System.IO.File]::Exists($Path) -or
            [System.IO.Directory]::Exists($Path)) {
            throw 'TERMINAL_PREEXISTS'
        }
        $stream = New-Object System.IO.FileStream(
            $Path,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None,
            4096,
            [System.IO.FileOptions]::WriteThrough
        )
        try {
            $stream.Write($canonical, 0, $canonical.Length)
            $stream.Flush($true)
        }
        finally {
            $stream.Dispose()
        }
        $script:TerminalPublished = $true

        $writtenState = Get-RegularFileState -Path $Path
        if ($writtenState.length -ne $canonical.Length) {
            throw 'TERMINAL_WRITTEN_LENGTH'
        }
        $readStream = New-Object System.IO.FileStream(
            $Path,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            4096,
            [System.IO.FileOptions]::SequentialScan
        )
        try {
            if (-not $readStream.CanRead -or $readStream.CanWrite -or
                $readStream.Name -cne $Path -or
                $readStream.Length -ne $canonical.Length) {
                throw 'TERMINAL_READBACK_HANDLE'
            }
            $readback = New-Object byte[] $canonical.Length
            $readCount = $readStream.Read($readback, 0, $readback.Length)
            if ($readCount -ne $readback.Length -or
                $readStream.Position -ne $readStream.Length) {
                throw 'TERMINAL_READBACK_LENGTH'
            }
        }
        finally {
            $readStream.Dispose()
        }
        for ($index = 0; $index -lt $canonical.Length; $index += 1) {
            if ($canonical[$index] -ne $readback[$index]) {
                throw 'TERMINAL_READBACK_BYTES'
            }
        }
        $finalState = Get-RegularFileState -Path $Path
        Assert-FileStateEqual -Expected $writtenState -Observed $finalState
        return [ordered]@{
            byte_count = $readback.Length
            sha256 = Get-UpperSha256 -Bytes $readback
        }
    }
    finally {
        if ($null -ne $readback) {
            [System.Array]::Clear($readback, 0, $readback.Length)
            $readback = $null
        }
        [System.Array]::Clear($canonical, 0, $canonical.Length)
        $canonical = $null
        $json = $null
    }
}

try {
    if ([string]::IsNullOrWhiteSpace($PSCommandPath)) {
        throw 'EXECUTING_SCRIPT_PATH_UNAVAILABLE'
    }
    $executingPath = Get-FullPathStrict -Path $PSCommandPath
    if ($executingPath -cne $script:ReaderPath) {
        throw 'EXECUTING_SCRIPT_PATH_MISMATCH'
    }

    $planFull = Get-FullPathStrict -Path $PlanPath
    if ($planFull -cne $script:RehearsalPlanPath -and
        $planFull -cne $script:DiagnosticPlanPath) {
        throw 'PLAN_PATH_NOT_ELIGIBLE'
    }
    Assert-ExistingChain -Path $planFull -LeafKind 'FILE'
    $planState = Get-RegularFileState -Path $planFull
    if ($planState.length -lt 1 -or $planState.length -gt 16384) {
        throw 'PLAN_LENGTH'
    }

    $planBytes = [System.IO.File]::ReadAllBytes($planFull)
    try {
        if ($planBytes.Length -ne $planState.length -or
            (Get-UpperSha256 -Bytes $planBytes) -cne $ExpectedPlanSha256) {
            throw 'PLAN_IDENTITY'
        }
        $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
        $planText = $strictUtf8.GetString($planBytes)
        if (-not $planText.EndsWith([string][char]10) -or
            $planText.Contains([char]13) -or
            $planText.Contains([char]0) -or
            $planText.IndexOf([char]10) -ne ($planText.Length - 1)) {
            throw 'PLAN_ENCODING_OR_FORM'
        }
        $plan = $planText | ConvertFrom-Json
    }
    finally {
        [System.Array]::Clear($planBytes, 0, $planBytes.Length)
        $planBytes = $null
        $planText = $null
    }
    $planStateAfter = Get-RegularFileState -Path $planFull
    Assert-FileStateEqual -Expected $planState -Observed $planStateAfter

    Assert-ExactPlanKeys -Plan $plan
    if ($plan.schema -cne 'mrie.rule186.diagnostic_reader_plan.v2' -or
        $plan.attempt -cne 'attempt-000001' -or
        $plan.action_id -cnotmatch '^[a-f0-9]{32}$' -or
        $plan.authorized_root -cne $script:AuthorizedRoot -or
        $plan.plan_path -cne $planFull -or
        $plan.reader_path -cne $script:ReaderPath -or
        $plan.host_path -cne $script:HostPath -or
        $plan.child_process_absence -cne 'NOT_INDEPENDENTLY_PROVED' -or
        $plan.child_process_creation -cne 'PROHIBITED' -or
        $plan.clean_environment_proof -ne $false -or
        $plan.host_count_maximum -ne 1 -or
        $plan.direct_file_id_proof -ne $false -or
        $plan.filesystem_access_evidence -cne 'INCOMPLETE__APPLICATION_DECLARED_ONLY' -or
        $plan.filesystem_containment -cne 'NOT_PROVIDED' -or
        $plan.final_handle_path_proof -ne $false -or
        $plan.hermeticity -ne $false -or
        $plan.pre_post_path_revalidation -ne $true -or
        $plan.process_tree_containment -cne 'NOT_PROVIDED' -or
        $plan.network_egress_protection -ne $false -or
        $plan.no_raw_disclosure -ne $true -or
        $plan.retry_allowed -ne $false -or
        $plan.maximum_input_bytes -ne 284 -or
        $plan.maximum_summary_bytes -ne 1024 -or
        $plan.maximum_terminal_bytes -ne 4096 -or
        $plan.outer_deadline_ms -ne 30000 -or
        $plan.stdout_maximum_bytes -ne 4096 -or
        $plan.stderr_maximum_bytes -ne 4096 -or
        $plan.working_directory -cne $script:AuthorizedRoot -or
        $plan.redactor_schema -cne 'mrie.rule186.closed_dictionary_redactor.v2' -or
        $plan.expected_plan_sha256_source -cne 'EXTERNAL_ACCEPTED_PLAN_IDENTITY' -or
        $plan.transport_contract -cne 'RULE187_FUNCTIONS_EXEC_YIELD45000_OUTPUT2048_SHELL_COMMAND_ESCALATED_NO_PREFIX_LOGIN_FALSE_TIMEOUT30000_UNEXPECTED_YIELD_TERMINATE_WAIT10000_OUTPUT2048_V2' -or
        $plan.orchestration_assurance -cne 'UNAUTHENTICATED_TOOL_ORCHESTRATION_ASSUMPTION__NOT_ACCEPTED_SUPERVISOR__NOT_INDEPENDENT_EVIDENCE_SOURCE' -or
        $plan.host_assurance -cne 'UNAUTHENTICATED_RULE186_PROCESS_HOST_ASSUMPTION__UNATTESTED_TRUSTED_HOST_ASSUMPTION__REDUCED_ASSURANCE__NOT_INDEPENDENT_ATTESTATION' -or
        $plan.launch_argument_contract -cne 'SYSTEM32_POWERSHELL_NOLOGO_NOPROFILE_NONINTERACTIVE_EXECUTIONPOLICY_BYPASS_FILE_READER_PLANPATH_EXTERNAL_PLAN_SHA256' -or
        $plan.environment_contract -cne 'NO_PROFILE_NONINTERACTIVE_INHERITED_UNMEASURED_NO_APPLICATION_ENV_READ' -or
        $plan.input_identity_assurance -cne 'EXACT_FIXED_PATH_AND_EXPECTED_BYTES_WITH_PRE_DURING_POST_REVALIDATION_UNDER_NO_CONCURRENT_MUTATION_ASSUMPTION' -or
        $plan.same_account_concurrent_mutation_assumption -cne 'ABSENT_DURING_ACTION_NOT_ENFORCED' -or
        $plan.same_account_concurrent_mutation_protection -ne $false) {
        throw 'PLAN_INVARIANT'
    }

    $readerState = Get-RegularFileState -Path $executingPath
    if ($readerState.length -lt 1 -or $readerState.length -gt 131072) {
        throw 'READER_LENGTH'
    }
    $selfBytes = [System.IO.File]::ReadAllBytes($executingPath)
    try {
        if ($selfBytes.Length -ne $readerState.length -or
            (Get-UpperSha256 -Bytes $selfBytes) -cne ([string]$plan.reader_sha256)) {
            throw 'READER_IDENTITY'
        }
    }
    finally {
        [System.Array]::Clear($selfBytes, 0, $selfBytes.Length)
        $selfBytes = $null
    }
    $readerStateAfter = Get-RegularFileState -Path $executingPath
    Assert-FileStateEqual -Expected $readerState -Observed $readerStateAfter

    $input = Get-FullPathStrict -Path ([string]$plan.input_path)
    $terminal = Get-FullPathStrict -Path ([string]$plan.terminal_path)
    $actionName = $null
    if ($plan.mode -ceq 'REHEARSAL') {
        $actionName = 'rule186-diagnostic-reader-rehearsal'
        if ($planFull -cne $script:RehearsalPlanPath -or
            $plan.action_id -cne '4c2e1a97d8b3406f9e51c72ab4830d65' -or
            $input -cne $script:RehearsalInputPath -or
            $plan.input_role -cne 'INERT_REHEARSAL_FIXTURE' -or
            $plan.expected_input_byte_count -ne 77 -or
            $plan.expected_input_sha256 -cne '5053A76D59237454F93AB47DC80A2B4356EA9A045ECA74F2105D3EF260070E45') {
            throw 'REHEARSAL_BINDING'
        }
    }
    elseif ($plan.mode -ceq 'DIAGNOSTIC') {
        $actionName = 'rule186-diagnostic-redacted-review'
        if ($planFull -cne $script:DiagnosticPlanPath -or
            $plan.action_id -cne '2b7e94c1a8d34f60b5c719e2036ad48f' -or
            $input -cne $script:DiagnosticInputPath -or
            $plan.input_role -cne 'RULE178_FINAL_EXACT_DIAGNOSTIC' -or
            $plan.expected_input_byte_count -ne 284 -or
            $plan.expected_input_sha256 -cne '5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28') {
            throw 'DIAGNOSTIC_BINDING'
        }
    }
    else {
        throw 'MODE'
    }
    if ($plan.expected_input_byte_count -lt 1 -or
        $plan.expected_input_byte_count -gt $plan.maximum_input_bytes -or
        ([string]$plan.expected_input_sha256) -cnotmatch '^[A-F0-9]{64}$') {
        throw 'INPUT_BOUND'
    }

    $terminalParent = New-ExactTerminalParent `
        -ActionName $actionName `
        -ActionId ([string]$plan.action_id) `
        -TerminalPath $terminal

    $summary = $null
    $status = 'REFUSED'
    $code = 'DIAGNOSTIC_READ_OR_REDACTION_REFUSED'
    $observedCount = 0
    $terminalInputSha256 = 'UNAVAILABLE'
    $inputIdentityDisposition = 'NOT_OBSERVED'
    $candidateSha256 = $null
    $expectedContentMatched = $false
    $fileStream = $null
    try {
        $beforeState = Get-RegularFileState -Path $input
        if ($beforeState.length -ne $plan.expected_input_byte_count -or
            $beforeState.length -gt $plan.maximum_input_bytes) {
            throw 'INPUT_PRE_LENGTH'
        }

        $script:AuthorityConsumed = $true
        $fileStream = New-Object System.IO.FileStream(
            $input,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            4096,
            [System.IO.FileOptions]::SequentialScan
        )
        if (-not $fileStream.CanRead -or $fileStream.CanWrite -or
            $fileStream.Name -cne $input -or
            $fileStream.SafeFileHandle.IsInvalid -or
            $fileStream.SafeFileHandle.IsClosed -or
            $fileStream.Length -ne $plan.expected_input_byte_count) {
            throw 'INPUT_HANDLE'
        }
        $duringState = Get-RegularFileState -Path $input
        Assert-FileStateEqual -Expected $beforeState -Observed $duringState

        $script:RawBytes = New-Object byte[] ([int]$fileStream.Length)
        $readCount = $fileStream.Read(
            $script:RawBytes,
            0,
            $script:RawBytes.Length
        )
        if ($readCount -ne $script:RawBytes.Length -or
            $fileStream.Position -ne $fileStream.Length -or
            $fileStream.Length -ne $plan.expected_input_byte_count) {
            throw 'INPUT_SINGLE_READ'
        }
        $heldAfterState = Get-RegularFileState -Path $input
        Assert-FileStateEqual -Expected $beforeState -Observed $heldAfterState

        $observedCount = $script:RawBytes.Length
        $candidateSha256 = Get-UpperSha256 -Bytes $script:RawBytes
        if ($candidateSha256 -cne ([string]$plan.expected_input_sha256)) {
            $inputIdentityDisposition = 'EXPECTED_IDENTITY_MISMATCH_WITHHELD'
            $candidateSha256 = $null
            throw 'INPUT_CONTENT_IDENTITY'
        }
        $terminalInputSha256 = [string]$plan.expected_input_sha256
        $inputIdentityDisposition = 'EXPECTED_IDENTITY_MATCHED'
        $candidateSha256 = $null

        $encoding = New-Object System.Text.UTF8Encoding($false, $true)
        $script:DecodedChars = New-Object char[] (
            $encoding.GetMaxCharCount($script:RawBytes.Length)
        )
        $script:DecodedCount = $encoding.GetChars(
            $script:RawBytes,
            0,
            $script:RawBytes.Length,
            $script:DecodedChars,
            0
        )
        $summary = Get-RedactedSummary `
            -Characters $script:DecodedChars `
            -CharacterCount $script:DecodedCount `
            -ByteCount $observedCount
        $summaryBytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes(
            ($summary | ConvertTo-Json -Compress -Depth 6)
        )
        try {
            if ($summaryBytes.Length -gt $plan.maximum_summary_bytes) {
                throw 'SUMMARY_BOUND'
            }
        }
        finally {
            [System.Array]::Clear($summaryBytes, 0, $summaryBytes.Length)
            $summaryBytes = $null
        }
        $expectedContentMatched = $true
        $status = 'OBSERVED'
        $code = 'REDACTED_DIAGNOSTIC_SUMMARY_CREATED'
    }
    catch {
        $summary = [ordered]@{
            byte_count = $observedCount
            cause_code = 'READER_REFUSAL'
            decoded_character_count = 0
            line_count = 0
            matched_labels = @()
            redactor_schema = 'mrie.rule186.closed_dictionary_redactor.v2'
        }
        $status = 'REFUSED'
        $code = 'DIAGNOSTIC_READ_OR_REDACTION_REFUSED'
    }
    finally {
        if ($null -ne $fileStream) {
            $fileStream.Dispose()
            $fileStream = $null
        }
        $candidateSha256 = $null
        Clear-SensitiveBuffers
    }

    if ($script:AuthorityConsumed) {
        try {
            $afterState = Get-RegularFileState -Path $input
            Assert-FileStateEqual -Expected $beforeState -Observed $afterState
        }
        catch {
            $expectedContentMatched = $false
            $status = 'REFUSED'
            $code = 'INPUT_POST_READ_REVALIDATION_REFUSED'
            $summary = [ordered]@{
                byte_count = $observedCount
                cause_code = 'READER_REFUSAL'
                decoded_character_count = 0
                line_count = 0
                matched_labels = @()
                redactor_schema = 'mrie.rule186.closed_dictionary_redactor.v2'
            }
        }
    }

    $terminalObject = [ordered]@{
        action_id = [string]$plan.action_id
        assurance = 'REDUCED_ASSURANCE_ROOT_CONTROLLED_RULE185_MANAGED_EQUIVALENT'
        attempt = [string]$plan.attempt
        authority_consumed = $script:AuthorityConsumed
        child_process_absence = [string]$plan.child_process_absence
        clean_environment_proof = $false
        code = $code
        direct_file_id_proof = $false
        expected_content_identity_matched = $expectedContentMatched
        filesystem_access_evidence = [string]$plan.filesystem_access_evidence
        filesystem_containment = [string]$plan.filesystem_containment
        final_handle_path_proof = $false
        hermeticity = $false
        input_byte_count = $observedCount
        input_identity_assurance = [string]$plan.input_identity_assurance
        input_identity_disposition = $inputIdentityDisposition
        input_role = [string]$plan.input_role
        input_sha256 = $terminalInputSha256
        location_identity_assurance = 'RULE185_MANAGED_EQUIVALENT_FIXED_PATH_RETAINED_HANDLE_PRE_DURING_POST_REVALIDATION'
        mode = [string]$plan.mode
        network_egress_protection = $false
        process_tree_containment = [string]$plan.process_tree_containment
        qualification = 'UNTRUSTED_CHILD_DIAGNOSTIC / NONAUTHORITATIVE_CAUSE_CLUE / NOT_CAUSAL_PROOF / NOT_REHEARSAL_EVIDENCE / NOT_RULE2_CREDIT'
        raw_material_disposition = 'NOT_EMITTED_NOT_PERSISTED_MUTABLE_BUFFERS_ZERO_FILLED_BEST_EFFORT_RUNTIME_COPIES_UNPROVED'
        retry_allowed = $false
        same_account_concurrent_mutation_assumption = [string]$plan.same_account_concurrent_mutation_assumption
        same_account_concurrent_mutation_protection = $false
        schema = 'mrie.rule186.diagnostic_reader_terminal.v2'
        status = $status
        summary = $summary
        transport_assurance = [string]$plan.orchestration_assurance
    }
    $receipt = Write-CanonicalTerminal `
        -Path $terminal `
        -Parent $terminalParent `
        -Terminal $terminalObject `
        -MaximumBytes ([int]$plan.maximum_terminal_bytes)
    $receiptObject = [ordered]@{
        action_id = [string]$plan.action_id
        attempt = [string]$plan.attempt
        code = $code
        readback_assurance = 'SELF_REPORTED_READBACK_CANDIDATE_PENDING_ROOT_INDEPENDENT_READBACK'
        schema = 'mrie.rule186.diagnostic_reader_receipt.v2'
        status = $status
        terminal_byte_count = $receipt.byte_count
        terminal_sha256 = $receipt.sha256
    }
    Write-Output ($receiptObject | ConvertTo-Json -Compress -Depth 4)
    if ($status -ceq 'OBSERVED') {
        exit 0
    }
    exit 20
}
catch {
    Clear-SensitiveBuffers
    $refusal = [ordered]@{
        authority_consumed = $script:AuthorityConsumed
        code = 'RULE186_REFUSED_WITHOUT_RAW_DISCLOSURE'
        schema = 'mrie.rule186.diagnostic_reader_refusal.v2'
        terminal_published = $script:TerminalPublished
    }
    Write-Output ($refusal | ConvertTo-Json -Compress -Depth 3)
    exit 90
}
