param(
    [Parameter(Mandatory = $true)]
    [string]$PlanPath,

    [Parameter(Mandatory = $true)]
    [ValidateRange(1, 16384)]
    [int]$ExpectedPlanByteCount,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$ExpectedPlanSha256,

    [Parameter(Mandatory = $true)]
    [ValidateRange(1, 131072)]
    [int]$ExpectedReaderByteCount,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$ExpectedReaderSha256
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$PSModuleAutoLoadingPreference = 'None'

$script:AuthorityConsumed = $false
$script:TerminalLeafCreated = $false
$script:TerminalWriteFlushed = $false
$script:TerminalReadbackVerified = $false
$script:OutputAttempted = $false
$script:RawBytes = $null
$script:DecodedChars = $null
$script:DecodedCount = 0

$script:AuthorizedRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$script:ReaderPath = 'C:\Projects\Market Rotation Intelligence Engine\scripts\phase3d_rule189_engine_only_diagnostic_reader.ps1'
$script:RehearsalPlanPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\plans\rule189-engine-only-diagnostic-reader-rehearsal\8f6c2d14a9034be7b51d68c2f0749a3e\attempt-000001\action-plan.json'
$script:DiagnosticPlanPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\plans\rule189-engine-only-diagnostic-redacted-review\d3a94f7b1c684e20a65f09b27e318c4d\attempt-000001\action-plan.json'
$script:RehearsalInputPath = 'C:\Projects\Market Rotation Intelligence Engine\tests\fixtures\rule185_diagnostic_reader_inert_stderr.bin'
$script:DiagnosticInputPath = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions\inert-official-document-text-rehearsal\f1763d9a4b2c4e08a7516d0c9e2b483f\attempt-000001\evidence\raw-child-stderr.bin'
$script:ActionsRoot = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions'

function Get-UpperSha256 {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    $hashBytes = $null
    try {
        $hashBytes = $algorithm.ComputeHash($Bytes)
        return ([System.BitConverter]::ToString($hashBytes)).Replace('-', '')
    }
    finally {
        if ($null -ne $hashBytes) {
            [System.Array]::Clear($hashBytes, 0, $hashBytes.Length)
            $hashBytes = $null
        }
        $algorithm.Dispose()
    }
}

function Test-ExpectedSha256 {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256
    )
    if ($ExpectedSha256.Length -ne 64) {
        throw 'EXPECTED_SHA256_LENGTH'
    }
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    $hashBytes = $null
    try {
        $hashBytes = $algorithm.ComputeHash($Bytes)
        if ($hashBytes.Length -ne 32) {
            throw 'SHA256_RESULT_LENGTH'
        }
        for ($index = 0; $index -lt $hashBytes.Length; $index += 1) {
            $highCode = [int][char]$ExpectedSha256[$index * 2]
            $lowCode = [int][char]$ExpectedSha256[($index * 2) + 1]
            if ($highCode -ge 48 -and $highCode -le 57) {
                $high = $highCode - 48
            }
            elseif ($highCode -ge 65 -and $highCode -le 70) {
                $high = $highCode - 55
            }
            else {
                throw 'EXPECTED_SHA256_FORM'
            }
            if ($lowCode -ge 48 -and $lowCode -le 57) {
                $low = $lowCode - 48
            }
            elseif ($lowCode -ge 65 -and $lowCode -le 70) {
                $low = $lowCode - 55
            }
            else {
                throw 'EXPECTED_SHA256_FORM'
            }
            if ($hashBytes[$index] -ne (($high * 16) + $low)) {
                return $false
            }
        }
        return $true
    }
    finally {
        if ($null -ne $hashBytes) {
            [System.Array]::Clear($hashBytes, 0, $hashBytes.Length)
            $hashBytes = $null
        }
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
    param([Parameter(Mandatory = $true)][string]$Path)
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
        [Parameter(Mandatory = $true)]
        [ValidateSet('FILE', 'DIRECTORY')]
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
    $item = [System.IO.FileInfo]::new($Path)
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

function Assert-ExactFileIdentity {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][int]$ExpectedByteCount,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    $beforeState = Get-RegularFileState -Path $Path
    if ($beforeState.length -ne $ExpectedByteCount -or
        $beforeState.length -lt 1 -or
        $beforeState.length -gt $MaximumBytes) {
        throw 'IDENTITY_LENGTH'
    }
    $stream = $null
    $bytes = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $Path,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            4096,
            [System.IO.FileOptions]::SequentialScan
        )
        if (-not $stream.CanRead -or $stream.CanWrite -or
            $stream.Name -cne $Path -or
            $stream.SafeFileHandle.IsInvalid -or
            $stream.SafeFileHandle.IsClosed -or
            $stream.Length -ne $ExpectedByteCount) {
            throw 'IDENTITY_HANDLE'
        }
        $duringState = Get-RegularFileState -Path $Path
        Assert-FileStateEqual -Expected $beforeState -Observed $duringState
        $bytes = [byte[]]::new([int]$stream.Length)
        $readCount = $stream.Read($bytes, 0, $bytes.Length)
        if ($readCount -ne $bytes.Length -or
            $stream.Position -ne $stream.Length) {
            throw 'IDENTITY_READ'
        }
        $heldState = Get-RegularFileState -Path $Path
        Assert-FileStateEqual -Expected $beforeState -Observed $heldState
        if (-not (Test-ExpectedSha256 `
            -Bytes $bytes `
            -ExpectedSha256 $ExpectedSha256)) {
            throw 'IDENTITY_HASH'
        }
    }
    finally {
        if ($null -ne $stream) {
            $stream.Dispose()
            $stream = $null
        }
        if ($null -ne $bytes) {
            [System.Array]::Clear($bytes, 0, $bytes.Length)
            $bytes = $null
        }
    }
    $afterState = Get-RegularFileState -Path $Path
    Assert-FileStateEqual -Expected $beforeState -Observed $afterState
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
    $labels = [System.Collections.Generic.List[string]]::new()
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
        redactor_schema = 'mrie.rule189.closed_dictionary_redactor.v1'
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

function Quote-JsonSafeString {
    param([Parameter(Mandatory = $true)][string]$Value)
    if ($Value.Length -lt 1 -or $Value.Length -gt 1024) {
        throw 'JSON_STRING_BOUND'
    }
    for ($index = 0; $index -lt $Value.Length; $index += 1) {
        $code = [int][char]$Value[$index]
        if ($code -lt 32 -or $code -gt 126 -or $code -eq 34 -or $code -eq 92) {
            throw 'JSON_STRING_UNSAFE'
        }
    }
    return ([string][char]34) + $Value + ([string][char]34)
}

function Format-JsonInteger {
    param([Parameter(Mandatory = $true)][int64]$Value)
    if ($Value -lt 0) {
        throw 'JSON_INTEGER_NEGATIVE'
    }
    return $Value.ToString([System.Globalization.CultureInfo]::InvariantCulture)
}

function Format-JsonBoolean {
    param([Parameter(Mandatory = $true)][bool]$Value)
    if ($Value) {
        return 'true'
    }
    return 'false'
}

function Get-SummaryJson {
    param([Parameter(Mandatory = $true)]$Summary)
    $builder = [System.Text.StringBuilder]::new(512)
    [void]$builder.Append('{"byte_count":')
    [void]$builder.Append((Format-JsonInteger -Value $Summary.byte_count))
    [void]$builder.Append(',"cause_code":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Summary.cause_code))
    [void]$builder.Append(',"decoded_character_count":')
    [void]$builder.Append((Format-JsonInteger -Value $Summary.decoded_character_count))
    [void]$builder.Append(',"line_count":')
    [void]$builder.Append((Format-JsonInteger -Value $Summary.line_count))
    [void]$builder.Append(',"matched_labels":[')
    for ($index = 0; $index -lt $Summary.matched_labels.Length; $index += 1) {
        if ($index -gt 0) {
            [void]$builder.Append(',')
        }
        [void]$builder.Append((
            Quote-JsonSafeString -Value ([string]$Summary.matched_labels[$index])
        ))
    }
    [void]$builder.Append('],"redactor_schema":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Summary.redactor_schema))
    [void]$builder.Append('}')
    return $builder.ToString()
}

function Get-TerminalJson {
    param(
        [Parameter(Mandatory = $true)]$Contract,
        [Parameter(Mandatory = $true)][string]$Status,
        [Parameter(Mandatory = $true)][string]$Code,
        [Parameter(Mandatory = $true)][int]$ObservedCount,
        [Parameter(Mandatory = $true)][string]$InputSha256,
        [Parameter(Mandatory = $true)][string]$IdentityDisposition,
        [Parameter(Mandatory = $true)][string]$LocationIdentityAssurance,
        [Parameter(Mandatory = $true)][bool]$ExpectedContentMatched,
        [Parameter(Mandatory = $true)][string]$SummaryJson
    )
    $builder = [System.Text.StringBuilder]::new(3072)
    [void]$builder.Append('{"action_id":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Contract.action_id))
    [void]$builder.Append(',"assurance":')
    [void]$builder.Append((Quote-JsonSafeString -Value 'REDUCED_ASSURANCE_ROOT_CONTROLLED_RULE185_MANAGED_EQUIVALENT'))
    [void]$builder.Append(',"attempt":"attempt-000001"')
    [void]$builder.Append(',"authority_consumed":')
    [void]$builder.Append((Format-JsonBoolean -Value $script:AuthorityConsumed))
    [void]$builder.Append(',"child_process_absence":"NOT_INDEPENDENTLY_PROVED"')
    [void]$builder.Append(',"clean_environment_proof":false')
    [void]$builder.Append(',"code":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Code))
    [void]$builder.Append(',"direct_file_id_proof":false')
    [void]$builder.Append(',"expected_content_identity_matched":')
    [void]$builder.Append((Format-JsonBoolean -Value $ExpectedContentMatched))
    [void]$builder.Append(',"filesystem_access_evidence":"INCOMPLETE__APPLICATION_DECLARED_ONLY"')
    [void]$builder.Append(',"filesystem_containment":"NOT_PROVIDED"')
    [void]$builder.Append(',"final_handle_path_proof":false')
    [void]$builder.Append(',"hermeticity":false')
    [void]$builder.Append(',"input_byte_count":')
    [void]$builder.Append((Format-JsonInteger -Value $ObservedCount))
    [void]$builder.Append(',"input_identity_assurance":"EXACT_FIXED_PATH_AND_EXPECTED_BYTES_WITH_PRE_DURING_POST_REVALIDATION_UNDER_NO_CONCURRENT_MUTATION_ASSUMPTION"')
    [void]$builder.Append(',"input_identity_disposition":')
    [void]$builder.Append((Quote-JsonSafeString -Value $IdentityDisposition))
    [void]$builder.Append(',"input_role":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Contract.input_role))
    [void]$builder.Append(',"input_sha256":')
    [void]$builder.Append((Quote-JsonSafeString -Value $InputSha256))
    [void]$builder.Append(',"location_identity_assurance":')
    [void]$builder.Append((Quote-JsonSafeString -Value $LocationIdentityAssurance))
    [void]$builder.Append(',"mode":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Contract.mode))
    [void]$builder.Append(',"network_egress_protection":false')
    [void]$builder.Append(',"plan_interpretation":"IDENTITY_ONLY__NEVER_PARSED__NEVER_CONFIGURATION"')
    [void]$builder.Append(',"process_tree_containment":"NOT_PROVIDED"')
    [void]$builder.Append(',"qualification":"UNTRUSTED_CHILD_DIAGNOSTIC / NONAUTHORITATIVE_CAUSE_CLUE / NOT_CAUSAL_PROOF / NOT_REHEARSAL_EVIDENCE / NOT_RULE2_CREDIT"')
    [void]$builder.Append(',"raw_material_disposition":"NOT_EMITTED_NOT_PERSISTED_MUTABLE_BUFFERS_ZERO_FILLED_BEST_EFFORT_RUNTIME_COPIES_UNPROVED"')
    [void]$builder.Append(',"reader_runtime_surface":"ENGINE_ONLY_LOCAL_FUNCTIONS_AND_ACCEPTED_BCL_ALLOWLIST"')
    [void]$builder.Append(',"retry_allowed":false')
    [void]$builder.Append(',"same_account_concurrent_mutation_assumption":"ABSENT_DURING_ACTION_NOT_ENFORCED"')
    [void]$builder.Append(',"same_account_concurrent_mutation_protection":false')
    [void]$builder.Append(',"schema":"mrie.rule189.engine_only_diagnostic_reader_terminal.v1"')
    [void]$builder.Append(',"status":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Status))
    [void]$builder.Append(',"summary":')
    [void]$builder.Append($SummaryJson)
    [void]$builder.Append(',"transport_assurance":"UNAUTHENTICATED_TOOL_ORCHESTRATION_ASSUMPTION__NOT_ACCEPTED_SUPERVISOR__NOT_INDEPENDENT_EVIDENCE_SOURCE"')
    [void]$builder.Append('}')
    return $builder.ToString()
}

function Get-ReceiptJson {
    param(
        [Parameter(Mandatory = $true)]$Contract,
        [Parameter(Mandatory = $true)][string]$Status,
        [Parameter(Mandatory = $true)][string]$Code,
        [Parameter(Mandatory = $true)][int]$TerminalByteCount,
        [Parameter(Mandatory = $true)][bool]$TerminalHashComputed,
        [Parameter(Mandatory = $true)][bool]$TerminalReadbackVerified
    )
    $builder = [System.Text.StringBuilder]::new(768)
    [void]$builder.Append('{"action_id":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Contract.action_id))
    [void]$builder.Append(',"attempt":"attempt-000001","code":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Code))
    [void]$builder.Append(',"readback_assurance":"SELF_REPORTED_READBACK_CANDIDATE_PENDING_ROOT_INDEPENDENT_READBACK"')
    [void]$builder.Append(',"schema":"mrie.rule189.engine_only_diagnostic_reader_receipt.v1","status":')
    [void]$builder.Append((Quote-JsonSafeString -Value $Status))
    [void]$builder.Append(',"terminal_byte_count":')
    [void]$builder.Append((Format-JsonInteger -Value $TerminalByteCount))
    [void]$builder.Append(',"terminal_hash_computed":')
    [void]$builder.Append((Format-JsonBoolean -Value $TerminalHashComputed))
    [void]$builder.Append(',"terminal_readback_verified":')
    [void]$builder.Append((Format-JsonBoolean -Value $TerminalReadbackVerified))
    [void]$builder.Append('}')
    return $builder.ToString()
}

function Get-RefusalJson {
    $builder = [System.Text.StringBuilder]::new(512)
    [void]$builder.Append('{"authority_consumed":')
    [void]$builder.Append((Format-JsonBoolean -Value $script:AuthorityConsumed))
    [void]$builder.Append(',"code":"RULE189_REFUSED_WITHOUT_RAW_DISCLOSURE"')
    [void]$builder.Append(',"schema":"mrie.rule189.engine_only_diagnostic_reader_refusal.v1"')
    [void]$builder.Append(',"terminal_leaf_created":')
    [void]$builder.Append((Format-JsonBoolean -Value $script:TerminalLeafCreated))
    [void]$builder.Append(',"terminal_readback_verified":')
    [void]$builder.Append((Format-JsonBoolean -Value $script:TerminalReadbackVerified))
    [void]$builder.Append(',"terminal_write_flushed":')
    [void]$builder.Append((Format-JsonBoolean -Value $script:TerminalWriteFlushed))
    [void]$builder.Append('}')
    return $builder.ToString()
}

function Write-BoundedStdoutJson {
    param(
        [Parameter(Mandatory = $true)][string]$Json,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    if ($script:OutputAttempted) {
        throw 'OUTPUT_ALREADY_ATTEMPTED'
    }
    $script:OutputAttempted = $true
    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    $bytes = $encoding.GetBytes($Json + [char]10)
    $stream = $null
    try {
        if ($bytes.Length -lt 1 -or $bytes.Length -gt $MaximumBytes) {
            throw 'OUTPUT_BOUND'
        }
        $stream = [System.Console]::OpenStandardOutput()
        $stream.Write($bytes, 0, $bytes.Length)
        $stream.Flush()
    }
    finally {
        if ($null -ne $stream) {
            $stream.Dispose()
            $stream = $null
        }
        [System.Array]::Clear($bytes, 0, $bytes.Length)
        $bytes = $null
    }
}

function Get-ActionContract {
    param([Parameter(Mandatory = $true)][string]$ExactPlanPath)
    if ($ExactPlanPath -ceq $script:RehearsalPlanPath) {
        return [ordered]@{
            action_id = '8f6c2d14a9034be7b51d68c2f0749a3e'
            action_name = 'rule189-engine-only-diagnostic-reader-rehearsal'
            expected_input_byte_count = 77
            expected_input_sha256 = '5053A76D59237454F93AB47DC80A2B4356EA9A045ECA74F2105D3EF260070E45'
            input_path = $script:RehearsalInputPath
            input_role = 'INERT_REHEARSAL_FIXTURE'
            maximum_input_bytes = 284
            maximum_summary_bytes = 1024
            maximum_terminal_bytes = 4096
            maximum_stdout_bytes = 4096
            mode = 'REHEARSAL'
            terminal_path = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions\rule189-engine-only-diagnostic-reader-rehearsal\8f6c2d14a9034be7b51d68c2f0749a3e\attempt-000001\terminal.json'
        }
    }
    if ($ExactPlanPath -ceq $script:DiagnosticPlanPath) {
        return [ordered]@{
            action_id = 'd3a94f7b1c684e20a65f09b27e318c4d'
            action_name = 'rule189-engine-only-diagnostic-redacted-review'
            expected_input_byte_count = 284
            expected_input_sha256 = '5EDB30E3E3A9160A582232FA1DB99E9828FFF733375631DD639D9CAFAC789B28'
            input_path = $script:DiagnosticInputPath
            input_role = 'RULE178_FINAL_EXACT_DIAGNOSTIC'
            maximum_input_bytes = 284
            maximum_summary_bytes = 1024
            maximum_terminal_bytes = 4096
            maximum_stdout_bytes = 4096
            mode = 'DIAGNOSTIC'
            terminal_path = 'C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-rule99-public-official-document-text\actions\rule189-engine-only-diagnostic-redacted-review\d3a94f7b1c684e20a65f09b27e318c4d\attempt-000001\terminal.json'
        }
    }
    throw 'PLAN_PATH_NOT_ELIGIBLE'
}

function New-ExactTerminalParent {
    param(
        [Parameter(Mandatory = $true)]$Contract,
        [Parameter(Mandatory = $true)][string]$TerminalPath
    )
    Assert-ExistingChain -Path $script:ActionsRoot -LeafKind 'DIRECTORY'
    $actionRoot = [System.IO.Path]::Combine(
        $script:ActionsRoot,
        $Contract.action_name
    )
    $actionIdRoot = [System.IO.Path]::Combine(
        $actionRoot,
        $Contract.action_id
    )
    $attemptRoot = [System.IO.Path]::Combine(
        $actionIdRoot,
        'attempt-000001'
    )
    $expectedTerminal = [System.IO.Path]::Combine(
        $attemptRoot,
        'terminal.json'
    )
    if ($TerminalPath -cne $expectedTerminal) {
        throw 'TERMINAL_BINDING'
    }
    foreach ($path in @($actionRoot, $actionIdRoot, $attemptRoot)) {
        Assert-InRoot -Path $path
        if ([System.IO.File]::Exists($path) -or
            [System.IO.Directory]::Exists($path)) {
            throw 'TERMINAL_NAMESPACE_COLLISION'
        }
        [void][System.IO.Directory]::CreateDirectory($path)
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
        [Parameter(Mandatory = $true)][string]$Json,
        [Parameter(Mandatory = $true)][int]$MaximumBytes
    )
    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    $canonical = $encoding.GetBytes($Json + [char]10)
    $readback = $null
    $terminalHash = $null
    try {
        if ($canonical.Length -lt 1 -or $canonical.Length -gt $MaximumBytes) {
            throw 'TERMINAL_BOUND'
        }
        Assert-ExistingChain -Path $Parent -LeafKind 'DIRECTORY'
        if ([System.IO.File]::Exists($Path) -or
            [System.IO.Directory]::Exists($Path)) {
            throw 'TERMINAL_PREEXISTS'
        }
        $stream = [System.IO.FileStream]::new(
            $Path,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None,
            4096,
            [System.IO.FileOptions]::WriteThrough
        )
        $script:TerminalLeafCreated = $true
        try {
            $stream.Write($canonical, 0, $canonical.Length)
            $stream.Flush($true)
            $script:TerminalWriteFlushed = $true
        }
        finally {
            $stream.Dispose()
        }
        $writtenState = Get-RegularFileState -Path $Path
        if ($writtenState.length -ne $canonical.Length) {
            throw 'TERMINAL_WRITTEN_LENGTH'
        }
        $readStream = [System.IO.FileStream]::new(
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
            $readback = [byte[]]::new($canonical.Length)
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
        $terminalHash = Get-UpperSha256 -Bytes $readback
        if ($terminalHash.Length -ne 64) {
            throw 'TERMINAL_HASH_LENGTH'
        }
        $script:TerminalReadbackVerified = $true
        return [ordered]@{
            byte_count = $readback.Length
            hash_computed = $true
        }
    }
    finally {
        if ($null -ne $readback) {
            [System.Array]::Clear($readback, 0, $readback.Length)
            $readback = $null
        }
        $terminalHash = $null
        [System.Array]::Clear($canonical, 0, $canonical.Length)
        $canonical = $null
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
    $contract = Get-ActionContract -ExactPlanPath $planFull
    Assert-ExactFileIdentity `
        -Path $planFull `
        -ExpectedByteCount $ExpectedPlanByteCount `
        -ExpectedSha256 $ExpectedPlanSha256 `
        -MaximumBytes 16384
    Assert-ExactFileIdentity `
        -Path $executingPath `
        -ExpectedByteCount $ExpectedReaderByteCount `
        -ExpectedSha256 $ExpectedReaderSha256 `
        -MaximumBytes 131072

    $input = Get-FullPathStrict -Path $contract.input_path
    $terminal = Get-FullPathStrict -Path $contract.terminal_path
    if ($input -cne $contract.input_path -or
        $terminal -cne $contract.terminal_path) {
        throw 'CONTRACT_PATH'
    }
    $terminalParent = New-ExactTerminalParent `
        -Contract $contract `
        -TerminalPath $terminal

    $summary = $null
    $summaryJson = $null
    $status = 'REFUSED'
    $code = 'DIAGNOSTIC_READ_OR_REDACTION_REFUSED'
    $observedCount = 0
    $terminalInputSha256 = 'UNAVAILABLE'
    $inputIdentityDisposition = 'NOT_OBSERVED'
    $locationIdentityAssurance = 'NOT_ESTABLISHED'
    $retainedHandleChecksCompleted = $false
    $expectedContentMatched = $false
    $fileStream = $null
    $beforeState = $null
    try {
        $script:AuthorityConsumed = $true
        $beforeState = Get-RegularFileState -Path $input
        if ($beforeState.length -ne $contract.expected_input_byte_count -or
            $beforeState.length -gt $contract.maximum_input_bytes) {
            throw 'INPUT_PRE_LENGTH'
        }
        $fileStream = [System.IO.FileStream]::new(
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
            $fileStream.Length -ne $contract.expected_input_byte_count) {
            throw 'INPUT_HANDLE'
        }
        $duringState = Get-RegularFileState -Path $input
        Assert-FileStateEqual -Expected $beforeState -Observed $duringState
        $script:RawBytes = [byte[]]::new([int]$fileStream.Length)
        $readCount = $fileStream.Read(
            $script:RawBytes,
            0,
            $script:RawBytes.Length
        )
        if ($readCount -ne $script:RawBytes.Length -or
            $fileStream.Position -ne $fileStream.Length -or
            $fileStream.Length -ne $contract.expected_input_byte_count) {
            throw 'INPUT_SINGLE_READ'
        }
        $heldAfterState = Get-RegularFileState -Path $input
        Assert-FileStateEqual -Expected $beforeState -Observed $heldAfterState
        $retainedHandleChecksCompleted = $true
        $observedCount = $script:RawBytes.Length
        if (-not (Test-ExpectedSha256 `
            -Bytes $script:RawBytes `
            -ExpectedSha256 $contract.expected_input_sha256)) {
            $inputIdentityDisposition = 'EXPECTED_IDENTITY_MISMATCH_WITHHELD'
            throw 'INPUT_CONTENT_IDENTITY'
        }
        $terminalInputSha256 = $contract.expected_input_sha256
        $inputIdentityDisposition = 'EXPECTED_IDENTITY_MATCHED'
        $expectedContentMatched = $true
        $encoding = [System.Text.UTF8Encoding]::new($false, $true)
        $script:DecodedChars = [char[]]::new(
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
        $summaryJson = Get-SummaryJson -Summary $summary
        $summaryEncoding = [System.Text.UTF8Encoding]::new($false, $true)
        $summaryBytes = $summaryEncoding.GetBytes($summaryJson)
        try {
            if ($summaryBytes.Length -gt $contract.maximum_summary_bytes) {
                throw 'SUMMARY_BOUND'
            }
        }
        finally {
            [System.Array]::Clear($summaryBytes, 0, $summaryBytes.Length)
            $summaryBytes = $null
        }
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
            redactor_schema = 'mrie.rule189.closed_dictionary_redactor.v1'
        }
        $summaryJson = Get-SummaryJson -Summary $summary
        $status = 'REFUSED'
        $code = 'DIAGNOSTIC_READ_OR_REDACTION_REFUSED'
    }
    finally {
        if ($null -ne $fileStream) {
            $fileStream.Dispose()
            $fileStream = $null
        }
        Clear-SensitiveBuffers
    }

    if ($script:AuthorityConsumed -and $null -ne $beforeState) {
        try {
            $afterState = Get-RegularFileState -Path $input
            Assert-FileStateEqual -Expected $beforeState -Observed $afterState
            if ($retainedHandleChecksCompleted) {
                $locationIdentityAssurance = 'RULE185_MANAGED_EQUIVALENT_FIXED_PATH_RETAINED_HANDLE_PRE_DURING_POST_REVALIDATION'
            }
            else {
                $locationIdentityAssurance = 'PRE_POST_STATE_ONLY_RETAINED_HANDLE_PROOF_INCOMPLETE'
            }
        }
        catch {
            if ($inputIdentityDisposition -ceq 'EXPECTED_IDENTITY_MATCHED') {
                $inputIdentityDisposition = 'EXPECTED_CONTENT_MATCHED_POST_STATE_REVALIDATION_REFUSED'
            }
            else {
                $expectedContentMatched = $false
            }
            $locationIdentityAssurance = 'POST_READ_REVALIDATION_REFUSED'
            $status = 'REFUSED'
            $code = 'INPUT_POST_READ_REVALIDATION_REFUSED'
            $summary = [ordered]@{
                byte_count = $observedCount
                cause_code = 'READER_REFUSAL'
                decoded_character_count = 0
                line_count = 0
                matched_labels = @()
                redactor_schema = 'mrie.rule189.closed_dictionary_redactor.v1'
            }
            $summaryJson = Get-SummaryJson -Summary $summary
        }
    }

    $terminalJson = Get-TerminalJson `
        -Contract $contract `
        -Status $status `
        -Code $code `
        -ObservedCount $observedCount `
        -InputSha256 $terminalInputSha256 `
        -IdentityDisposition $inputIdentityDisposition `
        -LocationIdentityAssurance $locationIdentityAssurance `
        -ExpectedContentMatched $expectedContentMatched `
        -SummaryJson $summaryJson
    $receipt = Write-CanonicalTerminal `
        -Path $terminal `
        -Parent $terminalParent `
        -Json $terminalJson `
        -MaximumBytes $contract.maximum_terminal_bytes
    $receiptJson = Get-ReceiptJson `
        -Contract $contract `
        -Status $status `
        -Code $code `
        -TerminalByteCount $receipt.byte_count `
        -TerminalHashComputed $receipt.hash_computed `
        -TerminalReadbackVerified $script:TerminalReadbackVerified
    Write-BoundedStdoutJson `
        -Json $receiptJson `
        -MaximumBytes $contract.maximum_stdout_bytes
    if ($status -ceq 'OBSERVED') {
        exit 0
    }
    exit 20
}
catch {
    Clear-SensitiveBuffers
    if (-not $script:OutputAttempted) {
        try {
            $refusalJson = Get-RefusalJson
            Write-BoundedStdoutJson -Json $refusalJson -MaximumBytes 4096
        }
        catch {
        }
    }
    exit 90
}
