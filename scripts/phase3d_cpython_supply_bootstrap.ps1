# MRIE Phase 3D CPython trust-anchor supply bootstrap public entry point.
#
# DORMANT STATIC SOURCE ONLY. This file is not authority to run any mode.
# It is designed to be invoked only through the separately frozen and accepted
# direct-process transport with the exact Windows PowerShell 5.1 command prefix.

[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('SYNTHETIC_REHEARSAL', 'PREACTIVATION_SUPPLY', 'CANONICAL_ACTIVATION')]
    [string] $Mode,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-Z0-9][A-Z0-9_-]{7,39}$')]
    [string] $ActionId,

    [Parameter(Mandatory = $true)]
    [ValidateRange(1, 999999)]
    [int] $AttemptCount,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9A-F]{64}$')]
    [string] $PlanSha256
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$PSModuleAutoloadingPreference = 'None'

$ProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$NamespaceRoot = [System.IO.Path]::Combine(
    $ProjectRoot,
    'reports',
    'phase3d-cpython-supply-bootstrap'
)
$SupplyExecutorPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_cpython_supply_executor.ps1'
)
$ActivationExecutorPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_cpython_activation_executor.ps1'
)

# Replaced only after both structurally separate executors reach final bytes.
$ExpectedSupplyExecutorSha256 = '301D29F7F41EB01299832C301F4FF3D6C9CCE968E48F98502D89135E654CFE47'
$ExpectedActivationExecutorSha256 = '2BAA469FD9563B8730B951B0B020A3FDA31CC197C780321D0C47019529AAC999'

$MaximumHelperBytes = 8388608L
$MaximumPlanBytes = 1048576L
$MaximumActivationTerminalBytes = 67108864L
$WorkDeadlineSeconds = 3300
$RecoveryFinalizationDeadlineSeconds = 3600
$MutationAdmissionFloorSeconds = 300
$Utf8NoBom = [System.Text.UTF8Encoding]::new($false, $true)
$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

function New-BootstrapRefusal {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Code,

        [Parameter(Mandatory = $true)]
        [string] $Detail
    )

    return [System.InvalidOperationException]::new("${Code}: ${Detail}")
}

function Test-ExactSha256 {
    param([Parameter(Mandatory = $true)][string] $Value)
    return [System.Text.RegularExpressions.Regex]::IsMatch($Value, '^[0-9A-F]{64}$')
}

function Get-UpperSha256 {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]] $Bytes
    )

    $Algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString(
            $Algorithm.ComputeHash($Bytes)
        )).Replace('-', '')
    }
    finally {
        $Algorithm.Dispose()
    }
}

function Test-ByteEquality {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Left,
        [Parameter(Mandatory = $true)][byte[]] $Right
    )

    if ($Left.Length -ne $Right.Length) {
        return $false
    }
    for ($Index = 0; $Index -lt $Left.Length; $Index++) {
        if ($Left[$Index] -ne $Right[$Index]) {
            return $false
        }
    }
    return $true
}

function Get-NormalizedInRootPath {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Candidate,

        [switch] $AllowRoot
    )

    $Full = [System.IO.Path]::GetFullPath($Candidate)
    $Root = [System.IO.Path]::GetFullPath($ProjectRoot)
    if ($Full.Equals($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
        if (-not $AllowRoot) {
            throw (New-BootstrapRefusal 'ROOT_PATH_REFUSED' 'The project root is not an eligible leaf.')
        }
        return $Full
    }
    $Prefix = $Root.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
    if (-not $Full.StartsWith($Prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-BootstrapRefusal 'PATH_ESCAPE' 'A governed path escaped the project root.')
    }
    return $Full
}

function Assert-ExistingDirectPath {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Path,

        [Parameter(Mandatory = $true)]
        [ValidateSet('File', 'Directory')]
        [string] $Kind,

        [switch] $AllowRoot
    )

    $Full = Get-NormalizedInRootPath -Candidate $Path -AllowRoot:$AllowRoot
    $Root = [System.IO.Path]::GetFullPath($ProjectRoot)
    $Relative = $Full.Substring($Root.Length).TrimStart([System.IO.Path]::DirectorySeparatorChar)
    $Current = $Root
    if ($Relative.Length -gt 0) {
        foreach ($Part in $Relative.Split([System.IO.Path]::DirectorySeparatorChar)) {
            if ($Part.Length -eq 0) {
                throw (New-BootstrapRefusal 'EMPTY_PATH_SEGMENT' 'A governed path has an empty segment.')
            }
            $Current = [System.IO.Path]::Combine($Current, $Part)
            $Attributes = [System.IO.File]::GetAttributes($Current)
            if (($Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw (New-BootstrapRefusal 'REPARSE_PATH_REFUSED' 'A governed path contains a reparse point.')
            }
        }
    }

    $LeafAttributes = [System.IO.File]::GetAttributes($Full)
    if (($LeafAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw (New-BootstrapRefusal 'REPARSE_PATH_REFUSED' 'A governed leaf is a reparse point.')
    }
    $IsDirectory = ($LeafAttributes -band [System.IO.FileAttributes]::Directory) -ne 0
    if ($Kind -eq 'File' -and $IsDirectory) {
        throw (New-BootstrapRefusal 'EXPECTED_FILE' 'A governed leaf is not a regular file.')
    }
    if (
        $Kind -eq 'File' -and
        ($LeafAttributes -band ([System.IO.FileAttributes]::SparseFile -bor [System.IO.FileAttributes]::Device)) -ne 0
    ) {
        throw (New-BootstrapRefusal 'SPECIAL_FILE_REFUSED' 'A governed leaf is sparse, device-backed, or otherwise special.')
    }
    if ($Kind -eq 'File') {
        $Item = Get-Item -LiteralPath $Full -Force -ErrorAction Stop
        $LinkTypeProperty = $Item.PSObject.Properties['LinkType']
        if ($null -eq $LinkTypeProperty) {
            throw (New-BootstrapRefusal 'SINGLE_LINK_ASSURANCE_UNAVAILABLE' 'The provider did not expose direct-file link assurance.')
        }
        if (-not [string]::IsNullOrEmpty([string] $LinkTypeProperty.Value)) {
            throw (New-BootstrapRefusal 'NON_SINGLE_LINK_FILE_REFUSED' 'A governed file is a symbolic, junction, or hard link.')
        }
    }
    if ($Kind -eq 'Directory' -and -not $IsDirectory) {
        throw (New-BootstrapRefusal 'EXPECTED_DIRECTORY' 'A governed leaf is not a directory.')
    }
    return $Full
}

function Read-BoundedDirectFile {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Path,

        [Parameter(Mandatory = $true)]
        [long] $MaximumBytes,

        [Parameter(Mandatory = $true)]
        [string] $Label
    )

    $DirectPath = Assert-ExistingDirectPath -Path $Path -Kind File
    $Stream = [System.IO.FileStream]::new(
        $DirectPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read,
        65536,
        [System.IO.FileOptions]::SequentialScan
    )
    try {
        if ($Stream.Length -lt 0 -or $Stream.Length -gt $MaximumBytes) {
            throw (New-BootstrapRefusal 'FILE_BOUND_REFUSED' "${Label} violates its byte bound.")
        }
        $Length = [int] $Stream.Length
        $Bytes = [System.Array]::CreateInstance([byte], $Length)
        $Offset = 0
        while ($Offset -lt $Length) {
            $Read = $Stream.Read($Bytes, $Offset, $Length - $Offset)
            if ($Read -le 0) {
                throw (New-BootstrapRefusal 'SHORT_READ' "${Label} ended before its declared length.")
            }
            $Offset += $Read
        }
        if ($Stream.ReadByte() -ne -1) {
            throw (New-BootstrapRefusal 'FILE_DRIFT' "${Label} grew during read.")
        }
        return $Bytes
    }
    finally {
        $Stream.Dispose()
    }
}

function ConvertTo-CanonicalJsonString {
    param(
        [AllowNull()][object] $Value,
        [int] $Depth = 0
    )

    if ($Depth -gt 32) {
        throw (New-BootstrapRefusal 'CANONICAL_JSON_DEPTH_LIMIT' 'Canonical JSON depth exceeds 32.')
    }

    if ($null -eq $Value) {
        return 'null'
    }
    if ($Value -is [string]) {
        $Builder = [System.Text.StringBuilder]::new()
        [void] $Builder.Append('"')
        foreach ($Character in $Value.ToCharArray()) {
            $Code = [int] $Character
            switch ($Code) {
                8 { [void] $Builder.Append('\b'); continue }
                9 { [void] $Builder.Append('\t'); continue }
                10 { [void] $Builder.Append('\n'); continue }
                12 { [void] $Builder.Append('\f'); continue }
                13 { [void] $Builder.Append('\r'); continue }
                34 { [void] $Builder.Append('\"'); continue }
                92 { [void] $Builder.Append('\\'); continue }
            }
            if ($Code -lt 32 -or $Code -gt 126) {
                [void] $Builder.Append(('\u{0:x4}' -f $Code))
            }
            else {
                [void] $Builder.Append($Character)
            }
        }
        [void] $Builder.Append('"')
        return $Builder.ToString()
    }
    if ($Value -is [bool]) {
        if ($Value) { return 'true' }
        return 'false'
    }
    if (
        $Value -is [byte] -or
        $Value -is [sbyte] -or
        $Value -is [int16] -or
        $Value -is [uint16] -or
        $Value -is [int32] -or
        $Value -is [uint32] -or
        $Value -is [int64] -or
        $Value -is [uint64]
    ) {
        [decimal] $IntegerValue = $Value
        if ($IntegerValue -lt -9007199254740991L -or $IntegerValue -gt 9007199254740991L) {
            throw (New-BootstrapRefusal 'CANONICAL_JSON_INTEGER_RANGE_REFUSED' 'Canonical integers must be exactly representable across the Node and PowerShell codecs.')
        }
        return $IntegerValue.ToString('0', [System.Globalization.CultureInfo]::InvariantCulture)
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $Keys = [System.Collections.Generic.List[string]]::new()
        foreach ($Key in $Value.Keys) {
            if ($Key -isnot [string]) {
                throw (New-BootstrapRefusal 'NON_STRING_JSON_KEY' 'Terminal JSON keys must be strings.')
            }
            $Keys.Add($Key)
        }
        $Keys.Sort([System.StringComparer]::Ordinal)
        $Members = [System.Collections.Generic.List[string]]::new()
        foreach ($Key in $Keys) {
            $EncodedKey = ConvertTo-CanonicalJsonString -Value $Key -Depth ($Depth + 1)
            $EncodedValue = ConvertTo-CanonicalJsonString -Value $Value[$Key] -Depth ($Depth + 1)
            $Members.Add("${EncodedKey}:${EncodedValue}")
        }
        return '{' + [string]::Join(',', $Members.ToArray()) + '}'
    }
    if ($Value -is [System.Collections.IEnumerable]) {
        $Items = [System.Collections.Generic.List[string]]::new()
        foreach ($Item in $Value) {
            $Items.Add((ConvertTo-CanonicalJsonString -Value $Item -Depth ($Depth + 1)))
        }
        return '[' + [string]::Join(',', $Items.ToArray()) + ']'
    }
    throw (New-BootstrapRefusal 'UNSUPPORTED_JSON_VALUE' 'Terminal value is not canonicalizable.')
}

function Write-CreateOnceTerminal {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Path,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary] $Record
    )

    $DirectPath = Get-NormalizedInRootPath -Candidate $Path
    $Parent = Assert-ExistingDirectPath -Path ([System.IO.Path]::GetDirectoryName($DirectPath)) -Kind Directory
    if (-not $DirectPath.StartsWith(
        $Parent.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        throw (New-BootstrapRefusal 'TERMINAL_PARENT_MISMATCH' 'Terminal parent binding changed.')
    }

    $Json = (ConvertTo-CanonicalJsonString -Value $Record) + "`n"
    $Bytes = $Utf8NoBom.GetBytes($Json)
    if ($Bytes.Length -gt 4194304) {
        throw (New-BootstrapRefusal 'TERMINAL_SIZE_LIMIT' 'Bootstrap terminal exceeds the fixed byte bound.')
    }
    $Stream = [System.IO.FileStream]::new(
        $DirectPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write,
        [System.IO.FileShare]::None,
        65536,
        [System.IO.FileOptions]::WriteThrough
    )
    try {
        $Stream.Write($Bytes, 0, $Bytes.Length)
        $Stream.Flush($true)
    }
    finally {
        $Stream.Dispose()
    }

    $Readback = Read-BoundedDirectFile -Path $DirectPath -MaximumBytes 4194304L -Label 'bootstrap terminal readback'
    if (-not (Test-ByteEquality -Left $Bytes -Right $Readback)) {
        throw (New-BootstrapRefusal 'FINAL_READBACK_MISMATCH' 'Bootstrap terminal readback changed.')
    }
    return [ordered] @{
        bytes = [int64] $Readback.Length
        sha256 = Get-UpperSha256 -Bytes $Readback
    }
}

function Write-StagedAtomicCreateOnceRecord {
    param(
        [Parameter(Mandatory = $true)]
        [string] $PendingPath,

        [Parameter(Mandatory = $true)]
        [string] $FinalPath,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary] $Record,

        [Parameter(Mandatory = $true)]
        [int64] $PublicationDeadlineMilliseconds,

        [Parameter(Mandatory = $true)]
        [string] $Label
    )

    $DirectPendingPath = Get-NormalizedInRootPath -Candidate $PendingPath
    $DirectFinalPath = Get-NormalizedInRootPath -Candidate $FinalPath
    if ($DirectPendingPath.Equals($DirectFinalPath, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_PATH_COLLISION' "${Label} pending and final paths must differ.")
    }
    $PendingParent = Assert-ExistingDirectPath -Path ([System.IO.Path]::GetDirectoryName($DirectPendingPath)) -Kind Directory
    $FinalParent = Assert-ExistingDirectPath -Path ([System.IO.Path]::GetDirectoryName($DirectFinalPath)) -Kind Directory
    if (-not $PendingParent.Equals($FinalParent, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_PARENT_MISMATCH' "${Label} paths must share one direct parent.")
    }
    if (
        [System.IO.File]::Exists($DirectPendingPath) -or
        [System.IO.Directory]::Exists($DirectPendingPath) -or
        [System.IO.File]::Exists($DirectFinalPath) -or
        [System.IO.Directory]::Exists($DirectFinalPath)
    ) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_COLLISION' "${Label} pending or final path already exists.")
    }

    $Json = (ConvertTo-CanonicalJsonString -Value $Record) + "`n"
    $Bytes = $Utf8NoBom.GetBytes($Json)
    if ($Bytes.Length -gt 4194304) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_SIZE_LIMIT' "${Label} exceeds the fixed byte bound.")
    }
    $Identity = [ordered] @{
        bytes = [int64] $Bytes.Length
        path = $DirectFinalPath
        sha256 = Get-UpperSha256 -Bytes $Bytes
        status = 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED'
    }

    $Stream = [System.IO.FileStream]::new(
        $DirectPendingPath,
        [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::ReadWrite,
        [System.IO.FileShare]::None,
        65536,
        [System.IO.FileOptions]::WriteThrough
    )
    try {
        $Stream.Write($Bytes, 0, $Bytes.Length)
        $Stream.Flush($true)
        if ($Stream.Length -ne $Bytes.Length) {
            throw (New-BootstrapRefusal 'STAGED_PUBLICATION_SIZE_MISMATCH' "${Label} staged size changed.")
        }
        $Stream.Position = 0
        $Readback = [System.Array]::CreateInstance([byte], $Bytes.Length)
        $Offset = 0
        while ($Offset -lt $Readback.Length) {
            $Read = $Stream.Read($Readback, $Offset, $Readback.Length - $Offset)
            if ($Read -le 0) {
                throw (New-BootstrapRefusal 'STAGED_PUBLICATION_SHORT_READ' "${Label} staged readback ended early.")
            }
            $Offset += $Read
        }
        if ($Stream.ReadByte() -ne -1 -or -not (Test-ByteEquality -Left $Bytes -Right $Readback)) {
            throw (New-BootstrapRefusal 'STAGED_PUBLICATION_FINAL_READBACK_MISMATCH' "${Label} staged readback changed.")
        }
    }
    finally {
        $Stream.Dispose()
    }

    if (
        [System.IO.File]::Exists($DirectFinalPath) -or
        [System.IO.Directory]::Exists($DirectFinalPath)
    ) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_DESTINATION_COLLISION' "${Label} final path already exists.")
    }
    if ($Stopwatch.ElapsedMilliseconds -ge $PublicationDeadlineMilliseconds) {
        throw (New-BootstrapRefusal 'STAGED_PUBLICATION_DEADLINE_EXPIRED' "${Label} missed its fixed prepublication deadline.")
    }
    [System.IO.File]::Move($DirectPendingPath, $DirectFinalPath)
    return $Identity
}

function Wait-ExactEntryClockAcceptance {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][string] $PendingPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $MarkerIdentity,
        [Parameter(Mandatory = $true)][string] $ActionId,
        [Parameter(Mandatory = $true)][int] $AttemptCount,
        [Parameter(Mandatory = $true)][string] $Mode,
        [Parameter(Mandatory = $true)][string] $PlanSha256,
        [Parameter(Mandatory = $true)][string] $EntryPointSha256,
        [Parameter(Mandatory = $true)][string] $TransportSourceSha256
    )

    $DirectPath = Get-NormalizedInRootPath -Candidate $Path
    $DirectPendingPath = Get-NormalizedInRootPath -Candidate $PendingPath
    $AcceptanceDeadlineMilliseconds = 30000L

    while ($Stopwatch.ElapsedMilliseconds -lt $AcceptanceDeadlineMilliseconds) {
        if ([System.IO.File]::Exists($DirectPath)) {
            $Bytes = Read-BoundedDirectFile -Path $DirectPath -MaximumBytes 4194304L -Label 'entry clock acceptance'
            $Text = $Utf8NoBom.GetString($Bytes)
            $ElapsedMatches = [System.Text.RegularExpressions.Regex]::Matches(
                $Text,
                '"staging_admission_elapsed_milliseconds":(0|[1-9][0-9]*)',
                [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
            )
            [int64] $StagingAdmissionElapsedMilliseconds = 0
            if (
                $ElapsedMatches.Count -ne 1 -or
                -not [int64]::TryParse(
                    $ElapsedMatches[0].Groups[1].Value,
                    [System.Globalization.NumberStyles]::None,
                    [System.Globalization.CultureInfo]::InvariantCulture,
                    [ref] $StagingAdmissionElapsedMilliseconds
                ) -or
                $StagingAdmissionElapsedMilliseconds -lt 0 -or
                $StagingAdmissionElapsedMilliseconds -gt 30000
            ) {
                throw (New-BootstrapRefusal 'ENTRY_CLOCK_ACCEPTANCE_INTEGER_INVALID' 'The transport clock-acceptance elapsed field is not one exact bounded integer.')
            }
            $CanonicalRecord = [ordered] @{
                ack_commit_is_final_linearization = $true
                ack_deadline_seconds = 30L
                action_id = $ActionId
                attempt_count = [int64] $AttemptCount
                commit_semantics = 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION'
                entry_clock_marker_byte_count = [int64] $MarkerIdentity.bytes
                entry_clock_marker_path = [string] $MarkerIdentity.path
                entry_clock_marker_sha256 = [string] $MarkerIdentity.sha256
                entrypoint_sha256 = $EntryPointSha256
                mode = $Mode
                plan_sha256 = $PlanSha256
                schema_version = 'mrie.phase3d.cpython-supply-bootstrap-clock-accepted.v1'
                staging_admission_elapsed_milliseconds = $StagingAdmissionElapsedMilliseconds
                status = 'ENTRY_CLOCK_ACCEPTED'
                stopwatch_semantics = 'TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN'
                transport_source_sha256 = $TransportSourceSha256
            }
            $CanonicalBytes = $Utf8NoBom.GetBytes((ConvertTo-CanonicalJsonString -Value $CanonicalRecord) + "`n")
            if (-not (Test-ByteEquality -Left $Bytes -Right $CanonicalBytes)) {
                throw (New-BootstrapRefusal 'ENTRY_CLOCK_ACCEPTANCE_NOT_CANONICAL' 'The transport clock acceptance is not exact canonical JSON.')
            }
            if ($Stopwatch.ElapsedMilliseconds -ge $AcceptanceDeadlineMilliseconds) {
                throw (New-BootstrapRefusal 'ENTRY_CLOCK_ACCEPTANCE_OBSERVATION_DEADLINE_EXPIRED' 'The exact transport clock acceptance was not observed within 30 seconds.')
            }
            if (
                [System.IO.File]::Exists($DirectPendingPath) -or
                [System.IO.Directory]::Exists($DirectPendingPath)
            ) {
                throw (New-BootstrapRefusal 'ENTRY_CLOCK_ACCEPTANCE_PENDING_REMAINS' 'The transport clock-acceptance pending path remained after final publication.')
            }
            return [ordered] @{
                bytes = [int64] $Bytes.Length
                path = $DirectPath
                pending_path = $DirectPendingPath
                sha256 = Get-UpperSha256 -Bytes $Bytes
                staging_admission_elapsed_milliseconds = $StagingAdmissionElapsedMilliseconds
                status = 'ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED'
            }
        }
        [System.Threading.Thread]::Sleep(25)
    }
    throw (New-BootstrapRefusal 'ENTRY_CLOCK_ACCEPTANCE_DEADLINE_EXPIRED' 'The transport did not atomically publish its exact clock acceptance within 30 seconds.')
}

function Get-DurableActivationOutcomeForBootstrapCatch {
    param(
        [Parameter(Mandatory = $true)][string] $EvidenceRoot,
        [Parameter(Mandatory = $true)][string] $ExpectedActionId,
        [Parameter(Mandatory = $true)][int] $ExpectedAttemptCount
    )

    Assert-WithinRecoveryFinalizationDeadline
    $DirectEvidenceRoot = Assert-ExistingDirectPath -Path $EvidenceRoot -Kind Directory
    $ActivationTerminalPath = Get-NormalizedInRootPath -Candidate (
        [System.IO.Path]::Combine($DirectEvidenceRoot, 'activation-terminal.json')
    )
    if (-not [System.IO.File]::Exists($ActivationTerminalPath)) {
        if ([System.IO.Directory]::Exists($ActivationTerminalPath)) {
            throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_NONFILE_COLLISION' 'The activation terminal path is occupied by a directory.')
        }
        Assert-WithinRecoveryFinalizationDeadline
        return [ordered] @{ disposition = 'PROVED_ABSENT' }
    }

    $Parser = Get-Command -Name 'ConvertFrom-MrieCanonicalJson' -CommandType Function -ErrorAction SilentlyContinue
    if ($null -eq $Parser) {
        throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_PARSER_UNAVAILABLE' 'The bounded canonical activation-terminal parser is unavailable.')
    }
    $Bytes = Read-BoundedDirectFile -Path $ActivationTerminalPath -MaximumBytes $MaximumActivationTerminalBytes -Label 'activation terminal catch reconciliation'
    if ($Bytes.Length -lt 1) {
        throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_EMPTY' 'The activation terminal is empty.')
    }
    $Record = ConvertFrom-MrieCanonicalJson -Bytes $Bytes -MaximumBytes $MaximumActivationTerminalBytes
    if ($Record -isnot [System.Collections.IDictionary]) {
        throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_INVALID' 'The activation terminal is not a canonical dictionary.')
    }
    if (
        $Record.schema_version -cne 'mrie.phase3d_cpython_activation_terminal.v1' -or
        $Record.mode -cne 'CANONICAL_ACTIVATION' -or
        $Record.action_id -cne $ExpectedActionId -or
        $Record.attempt_count -isnot [int64] -or
        [int64] $Record.attempt_count -ne [int64] $ExpectedAttemptCount -or
        $Record.candidate_runtime_execution -cne 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
    ) {
        throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_BINDING_MISMATCH' 'The durable activation terminal binding is not exact.')
    }

    $TerminalSha256 = Get-UpperSha256 -Bytes $Bytes
    if (
        $Record.activation_operation -ceq 'NORMAL_ACTIVATION' -and
        $Record.status -ceq 'CANONICAL_ACTIVATION_CANDIDATE' -and
        $Record.durable_activation_commit -is [bool] -and
        $Record.durable_activation_commit -eq $true -and
        $Record.durable_recovery_rollback -is [bool] -and
        $Record.durable_recovery_rollback -eq $false -and
        $Record.canonical_delta_count -is [int64] -and
        [int64] $Record.canonical_delta_count -eq 2
    ) {
        Assert-WithinRecoveryFinalizationDeadline
        return [ordered] @{
            disposition = 'DURABLE_NORMAL_COMMIT'
            executor_result = [ordered] @{
                status = 'CANONICAL_ACTIVATION_CANDIDATE'
                activation_operation = 'NORMAL_ACTIVATION'
                durable_activation_commit = $true
                durable_recovery_rollback = $false
                terminal_path = $ActivationTerminalPath
                terminal_sha256 = $TerminalSha256
                terminal_byte_count = [int64] $Bytes.Length
            }
        }
    }
    if (
        $Record.activation_operation -ceq 'RECOVERY_ONLY_RECONCILIATION' -and
        $Record.status -ceq 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE' -and
        $Record.durable_activation_commit -is [bool] -and
        $Record.durable_activation_commit -eq $false -and
        $Record.durable_recovery_rollback -is [bool] -and
        $Record.durable_recovery_rollback -eq $true -and
        $Record.canonical_delta_count -is [int64] -and
        [int64] $Record.canonical_delta_count -eq 0 -and
        $Record.recovery_only_no_normal_delta -is [bool] -and
        $Record.recovery_only_no_normal_delta -eq $true
    ) {
        Assert-WithinRecoveryFinalizationDeadline
        return [ordered] @{
            disposition = 'DURABLE_RECOVERY_ROLLBACK'
            executor_result = [ordered] @{
                status = 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE'
                activation_operation = 'RECOVERY_ONLY_RECONCILIATION'
                durable_activation_commit = $false
                durable_recovery_rollback = $true
                terminal_path = $ActivationTerminalPath
                terminal_sha256 = $TerminalSha256
                terminal_byte_count = [int64] $Bytes.Length
            }
        }
    }
    throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_NOT_DURABLE_OUTCOME' 'The activation terminal does not prove an exact normal commit or recovery rollback.')
}

function Get-SafeErrorText {
    param([AllowNull()][object] $Value)
    $Text = [string] $Value
    if ($Text.Length -le 1024) {
        return $Text
    }
    return $Text.Substring(0, 1024) + '[TRUNCATED]'
}

function Assert-ExactEnvironment {
    param(
        [Parameter(Mandatory = $true)]
        [string] $ExpectedTempRoot
    )

    $Expected = [ordered] @{
        'MRIE_BOOTSTRAP_ACTION_ID' = $ActionId
        'MRIE_BOOTSTRAP_ATTEMPT_COUNT' = [string] $AttemptCount
        'MRIE_BOOTSTRAP_ENTRYPOINT_SHA256' = [System.Environment]::GetEnvironmentVariable('MRIE_BOOTSTRAP_ENTRYPOINT_SHA256')
        'MRIE_BOOTSTRAP_MODE' = $Mode
        'MRIE_BOOTSTRAP_PLAN_SHA256' = $PlanSha256
        'MRIE_BOOTSTRAP_TRANSPORT_SHA256' = [System.Environment]::GetEnvironmentVariable('MRIE_BOOTSTRAP_TRANSPORT_SHA256')
        'PATHEXT' = ''
        'Path' = ''
        'PSModulePath' = ''
        'PSExecutionPolicyPreference' = 'Bypass'
        'SystemRoot' = 'C:\Windows'
        'TEMP' = $ExpectedTempRoot
        'TMP' = $ExpectedTempRoot
        'WINDIR' = 'C:\Windows'
    }
    $Actual = [System.Environment]::GetEnvironmentVariables(
        [System.EnvironmentVariableTarget]::Process
    )
    if ($Actual.Count -ne $Expected.Count) {
        throw (New-BootstrapRefusal 'ENVIRONMENT_KEYSET_DRIFT' 'Process environment key count changed.')
    }
    foreach ($Key in $Expected.Keys) {
        if (-not $Actual.Contains($Key)) {
            throw (New-BootstrapRefusal 'ENVIRONMENT_KEY_MISSING' "Required environment key ${Key} is absent.")
        }
        $ActualValue = [string] $Actual[$Key]
        if (-not $ActualValue.Equals([string] $Expected[$Key], [System.StringComparison]::Ordinal)) {
            throw (New-BootstrapRefusal 'ENVIRONMENT_VALUE_DRIFT' "Environment key ${Key} changed.")
        }
    }
}

function Assert-WithinDeadline {
    if ($Stopwatch.Elapsed.TotalSeconds -ge $WorkDeadlineSeconds) {
        throw (New-BootstrapRefusal 'COOPERATIVE_DEADLINE_EXPIRED' 'The in-script cooperative deadline expired.')
    }
}

function Assert-WithinRecoveryFinalizationDeadline {
    if ($Stopwatch.Elapsed.TotalSeconds -ge $RecoveryFinalizationDeadlineSeconds) {
        throw (New-BootstrapRefusal 'RECOVERY_FINALIZATION_DEADLINE_EXPIRED' 'The cooperative recovery/finalization allocation expired.')
    }
}

$TerminalPath = $null
$TerminalPublished = $false
$ExitCode = 1
$SupplyHashBefore = $null
$SupplyHashAfter = $null
$ActivationHashBefore = $null
$ActivationHashAfter = $null
$ExecutorResult = $null
$DurableActivationCommit = $false
$DurableRecoveryRollback = $false
$ActivationDispatchBegan = $false
$EvidenceRoot = $null
$EntryClockMarkerIdentity = $null
$EntryClockAcceptanceIdentity = $null
$InnerActivationTerminalReconciliationRequired = $false
$InnerActivationTerminalReconciliationError = $null
$ReducedAssuranceDisclosures = [ordered] @{
    bootstrap_host_identity = 'UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION'
    bootstrap_host_startup_closure = 'UNATTESTED_TRUSTED_HOST_ASSUMPTION'
    bootstrap_launch_transport = 'UNATTESTED'
    execution_policy_scope = 'PROCESS_ONLY'
    persistent_execution_policy_mutation = $false
    script_trust_basis = 'EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY'
    outer_bootstrap_process_containment = 'NOT_PROVIDED'
    child_process_creation = 'PROHIBITED'
    child_process_absence = 'NOT_INDEPENDENTLY_PROVED'
    process_tree_proof = 'NOT_INDEPENDENTLY_PROVIDED'
    os_loader_closure = 'UNATTESTED_TRUSTED_HOST_ASSUMPTION'
    outside_root_loader_contact_extent = 'NOT_INDEPENDENTLY_PROVED'
    identity_assurance = 'NOT_SEALED__DRIFT_DETECTION_ONLY'
    same_account_concurrent_mutation_assumption = 'ABSENT_DURING_GOVERNED_RUN'
    same_account_concurrent_mutation_protection = $false
    filesystem_containment = 'NOT_PROVIDED'
    filesystem_access_evidence = 'INCOMPLETE__APPLICATION_DECLARED_ONLY'
    network_egress_protection = $false
    clean_environment_proof = $false
    synchronous_operation_preemption = $false
    hermeticity = $false
}

try {
    if (-not (Test-ExactSha256 -Value $ExpectedSupplyExecutorSha256)) {
        throw (New-BootstrapRefusal 'SUPPLY_EXECUTOR_IDENTITY_UNSET' 'The supply-executor hash placeholder is unresolved.')
    }
    if (-not (Test-ExactSha256 -Value $ExpectedActivationExecutorSha256)) {
        throw (New-BootstrapRefusal 'ACTIVATION_EXECUTOR_IDENTITY_UNSET' 'The activation-executor hash placeholder is unresolved.')
    }

    $Root = Assert-ExistingDirectPath -Path $ProjectRoot -Kind Directory -AllowRoot
    $ExpectedEntryPointPath = [System.IO.Path]::Combine(
        $Root,
        'scripts',
        'phase3d_cpython_supply_bootstrap.ps1'
    )
    $ObservedEntryPointPath = Assert-ExistingDirectPath -Path $PSCommandPath -Kind File
    if (-not $ObservedEntryPointPath.Equals(
        $ExpectedEntryPointPath,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        throw (New-BootstrapRefusal 'ENTRYPOINT_PATH_DRIFT' 'The public entry-point path changed.')
    }
    $EntryPointSha256 = Get-UpperSha256 -Bytes (
        Read-BoundedDirectFile -Path $ObservedEntryPointPath -MaximumBytes $MaximumHelperBytes -Label 'public entry point'
    )
    $ExpectedEntryPointSha256 = [System.Environment]::GetEnvironmentVariable('MRIE_BOOTSTRAP_ENTRYPOINT_SHA256')
    $TransportSourceSha256 = [System.Environment]::GetEnvironmentVariable('MRIE_BOOTSTRAP_TRANSPORT_SHA256')
    if (
        -not (Test-ExactSha256 -Value $ExpectedEntryPointSha256) -or
        -not (Test-ExactSha256 -Value $TransportSourceSha256) -or
        $EntryPointSha256 -cne $ExpectedEntryPointSha256
    ) {
        throw (New-BootstrapRefusal 'BOOTSTRAP_CODE_IDENTITY_BINDING_INVALID' 'Transport or entry-point identity binding changed.')
    }
    if (-not [System.Environment]::CurrentDirectory.Equals(
        $Root,
        [System.StringComparison]::OrdinalIgnoreCase
    )) {
        throw (New-BootstrapRefusal 'WORKING_DIRECTORY_DRIFT' 'Native working directory is not the accepted project root.')
    }
    if (-not $PWD.ProviderPath.Equals($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-BootstrapRefusal 'POWERSHELL_LOCATION_DRIFT' 'PowerShell location is not the accepted project root.')
    }

    $ModeSlug = switch ($Mode) {
        'SYNTHETIC_REHEARSAL' { 'synthetic-rehearsal' }
        'PREACTIVATION_SUPPLY' { 'preactivation-supply' }
        'CANONICAL_ACTIVATION' { 'canonical-activation' }
        default { throw (New-BootstrapRefusal 'INVALID_MODE' 'Unexpected mode reached dispatch.') }
    }
    $AttemptName = 'attempt-{0:D6}' -f $AttemptCount
    $PlanPath = [System.IO.Path]::Combine(
        $NamespaceRoot,
        'plans',
        $ModeSlug,
        $ActionId,
        "${AttemptName}.plan.json"
    )
    $ActionRoot = [System.IO.Path]::Combine(
        $NamespaceRoot,
        'actions',
        $ModeSlug,
        $ActionId,
        $AttemptName
    )
    $CaptureRoot = [System.IO.Path]::Combine($ActionRoot, 'capture')
    $EvidenceRoot = [System.IO.Path]::Combine($ActionRoot, 'evidence')
    $TempRoot = [System.IO.Path]::Combine($ActionRoot, 'temp')
    $StagingRoot = [System.IO.Path]::Combine($ActionRoot, 'staging')
    $DisposableRoot = [System.IO.Path]::Combine($ActionRoot, 'disposable')
    $RollbackRoot = [System.IO.Path]::Combine($ActionRoot, 'rollback')
    $QuarantineRoot = [System.IO.Path]::Combine($ActionRoot, 'quarantine')
    $TerminalPath = [System.IO.Path]::Combine($EvidenceRoot, 'bootstrap-terminal.json')
    $TerminalPendingPath = "${TerminalPath}.pending"

    [void] (Assert-ExistingDirectPath -Path $ActionRoot -Kind Directory)
    [void] (Assert-ExistingDirectPath -Path $CaptureRoot -Kind Directory)
    [void] (Assert-ExistingDirectPath -Path $EvidenceRoot -Kind Directory)
    [void] (Assert-ExistingDirectPath -Path $TempRoot -Kind Directory)
    Assert-ExactEnvironment -ExpectedTempRoot $TempRoot
    Assert-WithinDeadline

    if ($Stopwatch.ElapsedMilliseconds -ge 30000) {
        throw (New-BootstrapRefusal 'ENTRY_CLOCK_MARKER_DEADLINE_EXPIRED' 'The entry clock-start marker missed its fixed publication bound.')
    }
    $EntryClockMarkerPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-started.json')
    $EntryClockMarkerPendingPath = "${EntryClockMarkerPath}.pending"
    $EntryClockAcceptancePath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-accepted.json')
    $EntryClockAcceptancePendingPath = "${EntryClockAcceptancePath}.pending"
    foreach ($CollisionPath in @(
        $EntryClockMarkerPath,
        $EntryClockMarkerPendingPath,
        $EntryClockAcceptancePath,
        $EntryClockAcceptancePendingPath
    )) {
        if (
            [System.IO.File]::Exists($CollisionPath) -or
            [System.IO.Directory]::Exists($CollisionPath)
        ) {
            throw (New-BootstrapRefusal 'ENTRY_CLOCK_HANDSHAKE_COLLISION' 'A create-once clock-handshake path already exists.')
        }
    }
    $EntryClockMarker = [ordered] @{
        schema_version = 'mrie.phase3d.cpython-supply-bootstrap-clock-start.v1'
        action_id = $ActionId
        attempt_count = $AttemptCount
        mode = $Mode
        plan_sha256 = $PlanSha256
        entrypoint_sha256 = $EntryPointSha256
        status = 'ENTRY_CLOCK_STARTED'
        stopwatch_elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
        stopwatch_semantics = 'STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION'
    }
    $EntryClockMarkerIdentity = Write-StagedAtomicCreateOnceRecord `
        -PendingPath $EntryClockMarkerPendingPath `
        -FinalPath $EntryClockMarkerPath `
        -Record $EntryClockMarker `
        -PublicationDeadlineMilliseconds 30000L `
        -Label 'entry clock-start marker'
    $EntryClockAcceptanceIdentity = Wait-ExactEntryClockAcceptance `
        -Path $EntryClockAcceptancePath `
        -PendingPath $EntryClockAcceptancePendingPath `
        -MarkerIdentity $EntryClockMarkerIdentity `
        -ActionId $ActionId `
        -AttemptCount $AttemptCount `
        -Mode $Mode `
        -PlanSha256 $PlanSha256 `
        -EntryPointSha256 $EntryPointSha256 `
        -TransportSourceSha256 $TransportSourceSha256
    Assert-WithinDeadline

    $PlanBytes = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'action plan'
    $ObservedPlanSha256 = Get-UpperSha256 -Bytes $PlanBytes
    if ($ObservedPlanSha256 -ne $PlanSha256) {
        throw (New-BootstrapRefusal 'PLAN_IDENTITY_DRIFT' 'Action-plan SHA-256 changed.')
    }

    $SupplyBytesBefore = Read-BoundedDirectFile -Path $SupplyExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'supply executor'
    $SupplyHashBefore = Get-UpperSha256 -Bytes $SupplyBytesBefore
    if ($SupplyHashBefore -ne $ExpectedSupplyExecutorSha256) {
        throw (New-BootstrapRefusal 'SUPPLY_EXECUTOR_IDENTITY_DRIFT' 'Supply-executor SHA-256 changed.')
    }
    $ActivationBytesBefore = Read-BoundedDirectFile -Path $ActivationExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'activation executor'
    $ActivationHashBefore = Get-UpperSha256 -Bytes $ActivationBytesBefore
    if ($ActivationHashBefore -ne $ExpectedActivationExecutorSha256) {
        throw (New-BootstrapRefusal 'ACTIVATION_EXECUTOR_IDENTITY_DRIFT' 'Activation-executor SHA-256 changed.')
    }

    # These are the only helper loads. Both identities are verified before any
    # helper code runs, and every governed path is fixed and project-local.
    . $SupplyExecutorPath
    . $ActivationExecutorPath

    $SupplyBytesAfterLoad = Read-BoundedDirectFile -Path $SupplyExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'supply executor after load'
    $SupplyHashAfterLoad = Get-UpperSha256 -Bytes $SupplyBytesAfterLoad
    $ActivationBytesAfterLoad = Read-BoundedDirectFile -Path $ActivationExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'activation executor after load'
    $ActivationHashAfterLoad = Get-UpperSha256 -Bytes $ActivationBytesAfterLoad
    if ($SupplyHashAfterLoad -ne $SupplyHashBefore -or $ActivationHashAfterLoad -ne $ActivationHashBefore) {
        throw (New-BootstrapRefusal 'HELPER_LOAD_TIME_DRIFT' 'A helper changed while it was loaded.')
    }

    $SupplyCommand = Get-Command -Name 'Invoke-MrieCpythonTrustAnchorSupply' -CommandType Function -ErrorAction Stop
    $ActivationCommand = Get-Command -Name 'Invoke-MrieCpythonTrustAnchorActivation' -CommandType Function -ErrorAction Stop
    if ($null -eq $SupplyCommand -or $null -eq $ActivationCommand) {
        throw (New-BootstrapRefusal 'HELPER_CONTRACT_MISSING' 'A required executor function is unavailable.')
    }

    $Context = [ordered] @{
        schema_version = 'mrie.phase3d.cpython-supply-bootstrap-context.v1'
        project_root = $Root
        namespace_root = $NamespaceRoot
        action_id = $ActionId
        attempt_count = $AttemptCount
        mode = $Mode
        plan_path = $PlanPath
        plan_sha256 = $PlanSha256
        plan_bytes = $PlanBytes
        transport_source_sha256 = $TransportSourceSha256
        entrypoint_sha256 = $EntryPointSha256
        entry_clock_marker = $EntryClockMarkerIdentity
        entry_clock_acceptance = $EntryClockAcceptanceIdentity
        supply_executor_sha256 = $SupplyHashAfterLoad
        activation_executor_sha256 = $ActivationHashAfterLoad
        action_root = $ActionRoot
        capture_root = $CaptureRoot
        evidence_root = $EvidenceRoot
        temp_root = $TempRoot
        staging_root = $StagingRoot
        disposable_root = $DisposableRoot
        rollback_root = $RollbackRoot
        quarantine_root = $QuarantineRoot
        synthetic_fixture_path = [System.IO.Path]::Combine(
            $Root,
            'tests',
            'fixtures',
            'phase3d_cpython_supply_bootstrap_fixture.b64'
        )
        canonical_venv_root = [System.IO.Path]::Combine($Root, '.venv')
        canonical_base_container = [System.IO.Path]::Combine($Root, '.venv', '_base')
        canonical_runtime_root = [System.IO.Path]::Combine(
            $Root,
            '.venv',
            '_base',
            'cpython-3.12.10-amd64'
        )
        canonical_pyvenv_cfg = [System.IO.Path]::Combine($Root, '.venv', 'pyvenv.cfg')
        child_process_creation = 'PROHIBITED'
        stopwatch = $Stopwatch
        deadline_seconds = $WorkDeadlineSeconds
        work_deadline_seconds = $WorkDeadlineSeconds
        recovery_finalization_deadline_seconds = $RecoveryFinalizationDeadlineSeconds
        mutation_admission_floor_seconds = $MutationAdmissionFloorSeconds
    }

    # The last in-host identity gate that can refuse activation runs before the
    # activation executor is admitted.  Once that executor durably commits its
    # final-readback terminal, no outer layer may relabel canonical state as
    # rolled back or fail-closed.
    $PlanBytesBeforeDispatch = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'action plan immediately before dispatch'
    if ((Get-UpperSha256 -Bytes $PlanBytesBeforeDispatch) -ne $PlanSha256) {
        throw (New-BootstrapRefusal 'PLAN_PRE_DISPATCH_DRIFT' 'Action plan changed before executor dispatch.')
    }
    $SupplyHashAfter = Get-UpperSha256 -Bytes (
        Read-BoundedDirectFile -Path $SupplyExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'supply executor immediately before dispatch'
    )
    $ActivationHashAfter = Get-UpperSha256 -Bytes (
        Read-BoundedDirectFile -Path $ActivationExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'activation executor immediately before dispatch'
    )
    if ($SupplyHashAfter -ne $SupplyHashBefore -or $ActivationHashAfter -ne $ActivationHashBefore) {
        throw (New-BootstrapRefusal 'HELPER_PRE_DISPATCH_DRIFT' 'A helper changed before executor dispatch.')
    }
    Assert-WithinDeadline
    $ExecutorResult = switch ($Mode) {
        'SYNTHETIC_REHEARSAL' {
            Invoke-MrieCpythonTrustAnchorSupply -Context $Context
            break
        }
        'PREACTIVATION_SUPPLY' {
            Invoke-MrieCpythonTrustAnchorSupply -Context $Context
            break
        }
        'CANONICAL_ACTIVATION' {
            $ActivationDispatchBegan = $true
            Invoke-MrieCpythonTrustAnchorActivation -Context $Context
            break
        }
        default {
            throw (New-BootstrapRefusal 'INVALID_MODE' 'Unexpected mode reached executor dispatch.')
        }
    }
    if ($ExecutorResult -isnot [System.Collections.IDictionary]) {
        throw (New-BootstrapRefusal 'INVALID_EXECUTOR_RESULT' 'Executor result must be a dictionary.')
    }
    if (-not $ExecutorResult.Contains('status')) {
        throw (New-BootstrapRefusal 'EXECUTOR_RESULT_NOT_CANDIDATE' 'Executor result omitted its exact candidate status.')
    }
    $ExpectedStatus = [string] $ExecutorResult['status']
    switch ($Mode) {
        'SYNTHETIC_REHEARSAL' {
            if ($ExpectedStatus -cne 'SYNTHETIC_REHEARSAL_CANDIDATE') {
                throw (New-BootstrapRefusal 'EXECUTOR_RESULT_NOT_CANDIDATE' 'Synthetic executor status changed.')
            }
        }
        'PREACTIVATION_SUPPLY' {
            if ($ExpectedStatus -cne 'PREACTIVATION_SUPPLY_CANDIDATE') {
                throw (New-BootstrapRefusal 'EXECUTOR_RESULT_NOT_CANDIDATE' 'Preactivation executor status changed.')
            }
        }
        'CANONICAL_ACTIVATION' {
            if ($ExpectedStatus -ceq 'CANONICAL_ACTIVATION_CANDIDATE') {
                if (
                    -not $ExecutorResult.Contains('durable_activation_commit') -or
                    $ExecutorResult['durable_activation_commit'] -ne $true
                ) {
                    throw (New-BootstrapRefusal 'ACTIVATION_COMMIT_RESULT_INVALID' 'Normal activation omitted its durable commit proof.')
                }
                $DurableActivationCommit = $true
            }
            elseif ($ExpectedStatus -ceq 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE') {
                if (
                    -not $ExecutorResult.Contains('durable_activation_commit') -or
                    $ExecutorResult['durable_activation_commit'] -ne $false -or
                    -not $ExecutorResult.Contains('durable_recovery_rollback') -or
                    $ExecutorResult['durable_recovery_rollback'] -ne $true
                ) {
                    throw (New-BootstrapRefusal 'ACTIVATION_RECOVERY_RESULT_INVALID' 'Recovery-only activation omitted its durable rollback proof.')
                }
                $DurableRecoveryRollback = $true
            }
            else {
                throw (New-BootstrapRefusal 'EXECUTOR_RESULT_NOT_CANDIDATE' 'Activation executor status changed.')
            }
        }
        default {
            throw (New-BootstrapRefusal 'INVALID_MODE' 'Unexpected mode reached result validation.')
        }
    }

    if ($Mode -ne 'CANONICAL_ACTIVATION') {
        $PlanBytesAfter = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'action plan after executor'
        if ((Get-UpperSha256 -Bytes $PlanBytesAfter) -ne $PlanSha256) {
            throw (New-BootstrapRefusal 'PLAN_POST_EXECUTOR_DRIFT' 'Action plan changed during execution.')
        }
        $SupplyHashAfter = Get-UpperSha256 -Bytes (
            Read-BoundedDirectFile -Path $SupplyExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'supply executor final identity'
        )
        $ActivationHashAfter = Get-UpperSha256 -Bytes (
            Read-BoundedDirectFile -Path $ActivationExecutorPath -MaximumBytes $MaximumHelperBytes -Label 'activation executor final identity'
        )
        if ($SupplyHashAfter -ne $SupplyHashBefore -or $ActivationHashAfter -ne $ActivationHashBefore) {
            throw (New-BootstrapRefusal 'HELPER_POST_EXECUTOR_DRIFT' 'A helper changed during execution.')
        }
    }

    $TerminalPublicationDeadlineMilliseconds = 3300000L
    if ($ExpectedStatus -ceq 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE') {
        Assert-WithinRecoveryFinalizationDeadline
        $TerminalPublicationDeadlineMilliseconds = 3600000L
    }
    else {
        Assert-WithinDeadline
    }
    $Terminal = [ordered] @{
        schema_version = 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1'
        action_id = $ActionId
        attempt_count = $AttemptCount
        mode = $Mode
        status = $ExpectedStatus
        candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
        completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
        work_deadline_seconds = $WorkDeadlineSeconds
        recovery_finalization_deadline_seconds = $RecoveryFinalizationDeadlineSeconds
        mutation_admission_floor_seconds = $MutationAdmissionFloorSeconds
        elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
        plan_sha256 = $PlanSha256
        entry_clock_marker = $EntryClockMarkerIdentity
        entry_clock_acceptance = $EntryClockAcceptanceIdentity
        supply_executor_sha256 = $SupplyHashAfter
        activation_executor_sha256 = $ActivationHashAfter
        executor_result = $ExecutorResult
        disclosures = $ReducedAssuranceDisclosures
        terminal_commit = [ordered] @{
            commit_semantics = 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION'
            final_path = $TerminalPath
            pending_path = $TerminalPendingPath
            synchronous_operation_preemption = $false
            terminal_commit_is_final_linearization = $true
        }
    }
    [void] (Write-StagedAtomicCreateOnceRecord `
        -PendingPath $TerminalPendingPath `
        -FinalPath $TerminalPath `
        -Record $Terminal `
        -PublicationDeadlineMilliseconds $TerminalPublicationDeadlineMilliseconds `
        -Label 'bootstrap terminal')
    $TerminalPublished = $true
    $ExitCode = 0
}
catch {
    $Failure = $_.Exception
    if (
        $Mode -ceq 'CANONICAL_ACTIVATION' -and
        $ActivationDispatchBegan -and
        -not $DurableActivationCommit -and
        -not $DurableRecoveryRollback
    ) {
        try {
            $ReconciledActivationOutcome = Get-DurableActivationOutcomeForBootstrapCatch `
                -EvidenceRoot $EvidenceRoot `
                -ExpectedActionId $ActionId `
                -ExpectedAttemptCount $AttemptCount
            if ($ReconciledActivationOutcome.disposition -ceq 'DURABLE_NORMAL_COMMIT') {
                $ExecutorResult = $ReconciledActivationOutcome.executor_result
                $DurableActivationCommit = $true
            }
            elseif ($ReconciledActivationOutcome.disposition -ceq 'DURABLE_RECOVERY_ROLLBACK') {
                $ExecutorResult = $ReconciledActivationOutcome.executor_result
                $DurableRecoveryRollback = $true
            }
            elseif ($ReconciledActivationOutcome.disposition -cne 'PROVED_ABSENT') {
                throw (New-BootstrapRefusal 'ACTIVATION_TERMINAL_RECONCILIATION_INVALID' 'The catch-time activation-terminal disposition is invalid.')
            }
        }
        catch {
            $InnerActivationTerminalReconciliationRequired = $true
            $InnerActivationTerminalReconciliationError = Get-SafeErrorText -Value $_.Exception.Message
        }
    }
    if ($DurableActivationCommit -and $null -ne $TerminalPath -and -not $TerminalPublished) {
        try {
            $CommittedFaultTerminal = [ordered] @{
                schema_version = 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1'
                action_id = $ActionId
                attempt_count = $AttemptCount
                mode = $Mode
                status = 'CANONICAL_ACTIVATION_COMMITTED_POST_COMMIT_FAULT'
                candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
                elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
                error_type = $Failure.GetType().FullName
                error_detail = Get-SafeErrorText -Value $Failure.Message
                executor_result = $ExecutorResult
                durable_activation_commit = $true
                post_commit_consistency = 'FAULT_OR_UNCERTAIN__COMMIT_NOT_RELABELED'
                disclosures = $ReducedAssuranceDisclosures
            }
            [void] (Write-CreateOnceTerminal -Path $TerminalPath -Record $CommittedFaultTerminal)
            $TerminalPublished = $true
        }
        catch {
            # The executor's durable activation terminal remains the commit.
        }
    }
    elseif ($DurableRecoveryRollback -and $null -ne $TerminalPath -and -not $TerminalPublished) {
        try {
            $CommittedRecoveryFaultTerminal = [ordered] @{
                schema_version = 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1'
                action_id = $ActionId
                attempt_count = $AttemptCount
                mode = $Mode
                status = 'CANONICAL_ACTIVATION_RECOVERY_COMMITTED_POST_COMMIT_FAULT'
                candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
                elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
                error_type = $Failure.GetType().FullName
                error_detail = Get-SafeErrorText -Value $Failure.Message
                executor_result = $ExecutorResult
                durable_activation_commit = $false
                durable_recovery_rollback = $true
                post_commit_consistency = 'FAULT_OR_UNCERTAIN__RECOVERY_ROLLBACK_NOT_RELABELED'
                disclosures = $ReducedAssuranceDisclosures
            }
            [void] (Write-CreateOnceTerminal -Path $TerminalPath -Record $CommittedRecoveryFaultTerminal)
            $TerminalPublished = $true
        }
        catch {
            # The executor's durable recovery terminal remains the rollback.
        }
    }
    elseif (
        $InnerActivationTerminalReconciliationRequired -and
        $null -ne $TerminalPath -and
        -not $TerminalPublished
    ) {
        try {
            $ReconciliationTerminal = [ordered] @{
                schema_version = 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1'
                action_id = $ActionId
                attempt_count = $AttemptCount
                mode = $Mode
                status = 'INNER_ACTIVATION_TERMINAL_RECONCILIATION_REQUIRED__NO_RELABEL'
                candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
                elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
                error_type = $Failure.GetType().FullName
                error_detail = Get-SafeErrorText -Value $Failure.Message
                activation_terminal_reconciliation_error = $InnerActivationTerminalReconciliationError
                canonical_state_disposition = 'NOT_RELABELED__INNER_ACTIVATION_TERMINAL_RECONCILIATION_REQUIRED'
                disclosures = $ReducedAssuranceDisclosures
            }
            [void] (Write-CreateOnceTerminal -Path $TerminalPath -Record $ReconciliationTerminal)
            $TerminalPublished = $true
        }
        catch {
            # Absence is safer than a contradictory FAIL_CLOSED disposition.
        }
    }
    elseif ($null -ne $TerminalPath -and -not $TerminalPublished) {
        try {
            $FailureTerminal = [ordered] @{
                schema_version = 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1'
                action_id = $ActionId
                attempt_count = $AttemptCount
                mode = $Mode
                status = 'FAIL_CLOSED'
                candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
                elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
                work_deadline_seconds = $WorkDeadlineSeconds
                recovery_finalization_deadline_seconds = $RecoveryFinalizationDeadlineSeconds
                mutation_admission_floor_seconds = $MutationAdmissionFloorSeconds
                error_type = $Failure.GetType().FullName
                error_detail = Get-SafeErrorText -Value $Failure.Message
                plan_sha256 = $PlanSha256
                supply_executor_sha256_before = $SupplyHashBefore
                supply_executor_sha256_after = $SupplyHashAfter
                activation_executor_sha256_before = $ActivationHashBefore
                activation_executor_sha256_after = $ActivationHashAfter
                disclosures = $ReducedAssuranceDisclosures
            }
            [void] (Write-CreateOnceTerminal -Path $TerminalPath -Record $FailureTerminal)
            $TerminalPublished = $true
        }
        catch {
            # Missing, conflicting, or unreadable terminal evidence remains a refusal.
        }
    }
    [Console]::Error.WriteLine((Get-SafeErrorText -Value $Failure.Message))
    $ExitCode = 1
}
finally {
    $Stopwatch.Stop()
}

exit $ExitCode
