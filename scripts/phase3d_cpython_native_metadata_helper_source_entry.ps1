# MRIE Phase 3D native-metadata-helper source-envelope public entry point.
#
# DORMANT STATIC SOURCE ONLY. This file is not authority to run any mode. It is
# eligible for invocation only through the separately frozen and accepted
# direct-process transport and exact Windows PowerShell 5.1 command prefix.

[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet(
        'INERT_TOOLCHAIN_REHEARSAL',
        'RAW_STATIC_VERIFICATION',
        'CANONICAL_BYTE_IDENTICAL_PUBLICATION'
    )]
    [string] $Mode,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9a-f]{32}$')]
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

$PretrustStartupEnvironmentNamesToRemove = @(
    'HOMEDRIVE'
    'HOMEPATH'
    'USERDOMAIN'
    'USERNAME'
    'USERPROFILE'
)

foreach ($PretrustStartupEnvironmentNameToRemove in $PretrustStartupEnvironmentNamesToRemove) {
    [System.Environment]::SetEnvironmentVariable(
        $PretrustStartupEnvironmentNameToRemove,
        $null,
        [System.EnvironmentVariableTarget]::Process
    )
}

$ProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$NamespaceRoot = [System.IO.Path]::Combine(
    $ProjectRoot,
    'reports',
    'phase3d-native-metadata-helper-source'
)
$TransportPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_cpython_native_metadata_helper_source_transport.mjs'
)
$VerifierPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_cpython_native_metadata_helper_raw_verifier.ps1'
)
$PublisherPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_cpython_native_metadata_helper_publisher.ps1'
)
$MaximumPlanBytes = 1048576L
$MaximumScriptBytes = 4194304L
$MaximumRecordBytes = 4194304L
$Utf8NoBom = [System.Text.UTF8Encoding]::new($false, $true)
$Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

$ModeContract = switch ($Mode) {
    'INERT_TOOLCHAIN_REHEARSAL' {
        [ordered] @{
            slug = 'inert-toolchain-rehearsal'
            schema = 'mrie.phase3d.native_metadata_helper_source_inert_rehearsal_plan.v1'
            work_seconds = 900L
            outer_seconds = 1500L
            expected_status = 'INERT_TOOLCHAIN_REHEARSAL_CANDIDATE'
        }
        break
    }
    'RAW_STATIC_VERIFICATION' {
        [ordered] @{
            slug = 'raw-static-verification'
            schema = 'mrie.phase3d.native_metadata_helper_source_verification_plan.v1'
            work_seconds = 1800L
            outer_seconds = 2400L
            expected_status = 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE'
        }
        break
    }
    'CANONICAL_BYTE_IDENTICAL_PUBLICATION' {
        [ordered] @{
            slug = 'canonical-byte-identical-publication'
            schema = 'mrie.phase3d.native_metadata_helper_source_publication_plan.v1'
            work_seconds = 600L
            outer_seconds = 1200L
            expected_status = 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_CANDIDATE'
        }
        break
    }
    default { throw [System.InvalidOperationException]::new('INVALID_MODE') }
}
$script:EntryOperationDeadlineMilliseconds = [int64] $ModeContract.work_seconds * 1000L

function Assert-SourceToolchainDeadline {
    param(
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Stage
    )
    if ($DeadlineMilliseconds -le 0L -or $Stopwatch.ElapsedMilliseconds -ge $DeadlineMilliseconds) {
        throw (New-SourceToolchainRefusal 'ENTRY_OPERATION_DEADLINE' "The cooperative deadline expired at ${Stage}.")
    }
}

$ReducedAssuranceDisclosures = [ordered] @{
    child_process_absence = 'NOT_INDEPENDENTLY_PROVED'
    clean_environment_proof = $false
    execution_policy_scope = 'PROCESS_ONLY'
    filesystem_access_evidence = 'INCOMPLETE__APPLICATION_DECLARED_ONLY'
    filesystem_containment = 'NOT_PROVIDED'
    hermeticity = $false
    identity_assurance = 'NOT_SEALED__DRIFT_DETECTION_ONLY'
    network_egress_protection = $false
    os_loader_closure = 'UNATTESTED_TRUSTED_HOST_ASSUMPTION'
    outer_transport_containment = 'NOT_PROVIDED'
    outside_root_loader_contact_extent = 'NOT_INDEPENDENTLY_PROVED'
    persistent_execution_policy_mutation = $false
    powershell_child_process_creation = 'PROHIBITED'
    powershell_host_atomic_job_containment = 'NOT_PROVIDED'
    process_tree_proof = 'NOT_INDEPENDENTLY_PROVIDED'
    same_account_concurrent_mutation_assumption = 'ABSENT_DURING_GOVERNED_RUN'
    same_account_concurrent_mutation_protection = $false
    script_trust_basis = 'EXACT_ACCEPTED_IN_ROOT_IDENTITY_NOT_EXECUTION_POLICY'
    source_toolchain_host_identity = 'UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION'
    source_toolchain_host_startup_closure = 'UNATTESTED_TRUSTED_HOST_ASSUMPTION'
    source_toolchain_launch_transport = 'UNATTESTED'
    static_verifier_evidence = 'SELF_REPORTED_NOT_INDEPENDENT_ATTESTATION'
    synchronous_operation_preemption = $false
    transport_runtime_identity = 'UNAUTHENTICATED_AMBIENT_CODEX_NODE_ASSUMPTION'
    transport_source_identity = 'EXACT_ACCEPTED_IN_ROOT_BYTES'
}

function New-SourceToolchainRefusal {
    param(
        [Parameter(Mandatory = $true)][string] $Code,
        [Parameter(Mandatory = $true)][string] $Detail
    )
    return [System.InvalidOperationException]::new("${Code}: ${Detail}")
}

function Close-SourceToolchainDisposable {
    param(
        [Parameter(Mandatory = $true)][System.IDisposable] $Disposable,
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Stage,
        [switch] $PreservePrimary
    )
    $FirstFailure = $null
    try {
        Assert-SourceToolchainDeadline `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Stage}_DISPOSE_BEFORE"
    }
    catch {
        $FirstFailure = $_.Exception
    }
    try {
        $Disposable.Dispose()
    }
    catch {
        if ($null -eq $FirstFailure) {
            $FirstFailure = $_.Exception
        }
    }
    try {
        Assert-SourceToolchainDeadline `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Stage}_DISPOSE_AFTER"
    }
    catch {
        if ($null -eq $FirstFailure) {
            $FirstFailure = $_.Exception
        }
    }
    if (-not $PreservePrimary -and $null -ne $FirstFailure) {
        throw $FirstFailure
    }
}

function Clear-SourceToolchainByteArray {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Bytes,
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Stage,
        [switch] $PreservePrimary
    )
    $FirstFailure = $null
    try {
        Assert-SourceToolchainDeadline `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Stage}_CLEAR_BEFORE"
    }
    catch {
        $FirstFailure = $_.Exception
    }
    try {
        [Array]::Clear($Bytes, 0, $Bytes.Length)
    }
    catch {
        if ($null -eq $FirstFailure) {
            $FirstFailure = $_.Exception
        }
    }
    try {
        Assert-SourceToolchainDeadline `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Stage}_CLEAR_AFTER"
    }
    catch {
        if ($null -eq $FirstFailure) {
            $FirstFailure = $_.Exception
        }
    }
    if (-not $PreservePrimary -and $null -ne $FirstFailure) {
        throw $FirstFailure
    }
}

function Close-SourceToolchainExecutorLeases {
    param(
        [AllowNull()][System.Collections.IDictionary] $VerifierLease,
        [AllowNull()][System.Collections.IDictionary] $PublisherLease,
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [switch] $PreservePrimary
    )
    $FirstFailure = $null
    if ($null -ne $VerifierLease -and $null -ne $VerifierLease.stream) {
        try {
            Close-SourceToolchainDisposable `
                -Disposable $VerifierLease.stream `
                -DeadlineMilliseconds $DeadlineMilliseconds `
                -Stage 'VERIFIER_LEASE_STREAM' `
                -PreservePrimary:$PreservePrimary
        }
        catch {
            if ($null -eq $FirstFailure) {
                $FirstFailure = $_.Exception
            }
        }
    }
    if ($null -ne $PublisherLease -and $null -ne $PublisherLease.stream) {
        try {
            Close-SourceToolchainDisposable `
                -Disposable $PublisherLease.stream `
                -DeadlineMilliseconds $DeadlineMilliseconds `
                -Stage 'PUBLISHER_LEASE_STREAM' `
                -PreservePrimary:$PreservePrimary
        }
        catch {
            if ($null -eq $FirstFailure) {
                $FirstFailure = $_.Exception
            }
        }
    }
    if (-not $PreservePrimary -and $null -ne $FirstFailure) {
        throw $FirstFailure
    }
}

function Get-SafeErrorText {
param([AllowNull()][object]$Value)
$Text=[string]$Value
if(!$Text){return '[N/A]'}
if($Text.Length -le 1024){return $Text}
return $Text.Substring(0,1013)+'[TRUNCATED]'
}

function Test-ExactSha256 {
    param([Parameter(Mandatory = $true)][string] $Value)
    return [System.Text.RegularExpressions.Regex]::IsMatch($Value, '^[0-9A-F]{64}$')
}

function Get-UpperSha256 {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Bytes,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds,
        [string] $Stage = 'SHA256'
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_BEFORE"
    $AlgorithmPrimaryFailure = $false
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_CREATE_BEFORE"
    $Algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_CREATE_AFTER"
        $Digest = ([System.BitConverter]::ToString(
            $Algorithm.ComputeHash($Bytes)
        )).Replace('-', '')
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_AFTER"
        return $Digest
    }
    catch {
        $AlgorithmPrimaryFailure = $true
        throw
    }
    finally {
        Close-SourceToolchainDisposable `
            -Disposable $Algorithm `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Stage}_ALGORITHM" `
            -PreservePrimary:$AlgorithmPrimaryFailure
    }
}

function Test-ByteEquality {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Left,
        [Parameter(Mandatory = $true)][byte[]] $Right
    )
    if ($Left.Length -ne $Right.Length) { return $false }
    for ($Index = 0; $Index -lt $Left.Length; $Index++) {
        if ($Left[$Index] -ne $Right[$Index]) { return $false }
    }
    return $true
}

function Get-NormalizedInRootPath {
    param(
        [Parameter(Mandatory = $true)][string] $Candidate,
        [switch] $AllowRoot
    )
    if ($Candidate.IndexOf([char] 0) -ge 0) {
        throw (New-SourceToolchainRefusal 'INVALID_PATH' 'A governed path contains NUL.')
    }
    $Full = [System.IO.Path]::GetFullPath($Candidate)
    $Root = [System.IO.Path]::GetFullPath($ProjectRoot)
    if ($Full.Equals($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
        if (-not $AllowRoot) {
            throw (New-SourceToolchainRefusal 'ROOT_PATH_REFUSED' 'The project root is not an eligible leaf.')
        }
        return $Full
    }
    $Prefix = $Root.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
    if (-not $Full.StartsWith($Prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-SourceToolchainRefusal 'PATH_ESCAPE' 'A governed path escaped the project root.')
    }
    $VenvPrefix = [System.IO.Path]::Combine($Root, '.venv') + [System.IO.Path]::DirectorySeparatorChar
    if (
        $Full.Equals($VenvPrefix.TrimEnd([System.IO.Path]::DirectorySeparatorChar), [System.StringComparison]::OrdinalIgnoreCase) -or
        $Full.StartsWith($VenvPrefix, [System.StringComparison]::OrdinalIgnoreCase)
    ) {
        throw (New-SourceToolchainRefusal 'VENV_CONTACT_PROHIBITED' 'Class 0C may not contact .venv.')
    }
    return $Full
}

function Assert-ExistingDirectPath {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][ValidateSet('File', 'Directory')][string] $Kind,
        [switch] $AllowRoot,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds,
        [string] $Stage = 'DIRECT_PATH'
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_BEFORE"
    $Full = Get-NormalizedInRootPath -Candidate $Path -AllowRoot:$AllowRoot
    $Root = [System.IO.Path]::GetFullPath($ProjectRoot)
    $Relative = $Full.Substring($Root.Length).TrimStart([System.IO.Path]::DirectorySeparatorChar)
    $Current = $Root
    if ($Relative.Length -gt 0) {
        foreach ($Part in $Relative.Split([System.IO.Path]::DirectorySeparatorChar)) {
            if ($Part.Length -eq 0 -or $Part -ceq '.' -or $Part -ceq '..') {
                throw (New-SourceToolchainRefusal 'NONCANONICAL_PATH' 'A governed path segment is invalid.')
            }
            $Current = [System.IO.Path]::Combine($Current, $Part)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_ATTRIBUTES_BEFORE"
            $Attributes = [System.IO.File]::GetAttributes($Current)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_ATTRIBUTES_AFTER"
            if (($Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw (New-SourceToolchainRefusal 'REPARSE_PATH_REFUSED' 'A governed path contains a reparse point.')
            }
        }
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_LEAF_ATTRIBUTES_BEFORE"
    $LeafAttributes = [System.IO.File]::GetAttributes($Full)
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_LEAF_ATTRIBUTES_AFTER"
    if (($LeafAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw (New-SourceToolchainRefusal 'REPARSE_PATH_REFUSED' 'A governed leaf is a reparse point.')
    }
    $IsDirectory = ($LeafAttributes -band [System.IO.FileAttributes]::Directory) -ne 0
    if ($Kind -ceq 'File' -and $IsDirectory) {
        throw (New-SourceToolchainRefusal 'EXPECTED_FILE' 'A governed leaf is not a file.')
    }
    if ($Kind -ceq 'Directory' -and -not $IsDirectory) {
        throw (New-SourceToolchainRefusal 'EXPECTED_DIRECTORY' 'A governed leaf is not a directory.')
    }
    # The exact transport lstat-binds every pre-existing mode input as one
    # regular nlink=1 file of the plan-declared size after this entry publishes
    # its clock marker and before the transport publishes acceptance.  This
    # entry then retained-reads and re-proves non-reparse path attributes and
    # exact bytes.  Create-once leaves remain bound by their retained handles
    # and the disclosed no-concurrent-mutation assumption; no provider cmdlet
    # or module is needed for path admission.
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_AFTER"
    return $Full
}

function Read-BoundedDirectFile {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][int64] $MaximumBytes,
        [Parameter(Mandatory = $true)][string] $Label,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_READ_BEFORE"
    $DirectPath = Assert-ExistingDirectPath -Path $Path -Kind File -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PATH"
    $StreamPrimaryFailure = $false
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_OPEN_BEFORE"
    $Stream = [System.IO.FileStream]::new(
        $DirectPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read,
        65536,
        [System.IO.FileOptions]::SequentialScan
    )
    try {
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_OPEN_AFTER"
        if ($Stream.Length -lt 0 -or $Stream.Length -gt $MaximumBytes) {
            throw (New-SourceToolchainRefusal 'FILE_BOUND_REFUSED' "${Label} violates its byte bound.")
        }
        $Bytes = [System.Array]::CreateInstance([byte], [int] $Stream.Length)
        $Offset = 0
        while ($Offset -lt $Bytes.Length) {
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_CHUNK_BEFORE"
            $Read = $Stream.Read($Bytes, $Offset, $Bytes.Length - $Offset)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_CHUNK_AFTER"
            if ($Read -le 0) {
                throw (New-SourceToolchainRefusal 'SHORT_READ' "${Label} ended early.")
            }
            $Offset += $Read
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_EOF_BEFORE"
        if ($Stream.ReadByte() -ne -1 -or $Stream.Length -ne $Bytes.Length) {
            throw (New-SourceToolchainRefusal 'FILE_DRIFT' "${Label} changed during read.")
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_READ_AFTER"
        return $Bytes
    }
    catch {
        $StreamPrimaryFailure = $true
        throw
    }
    finally {
        Close-SourceToolchainDisposable `
            -Disposable $Stream `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Label}_STREAM" `
            -PreservePrimary:$StreamPrimaryFailure
    }
}

function Open-RetainedExecutorLease {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][int64] $ExpectedByteCount,
        [Parameter(Mandatory = $true)][string] $ExpectedSha256,
        [Parameter(Mandatory = $true)][string] $Role,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_BEFORE"
    if (-not (Test-ExactSha256 -Value $ExpectedSha256)) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_SHA256_INVALID' "${Role} SHA-256 is invalid.")
    }
    $Direct = Assert-ExistingDirectPath -Path $Path -Kind File -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_PATH"
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_OPEN_BEFORE"
    $Stream = [System.IO.FileStream]::new(
        $Direct,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read,
        65536,
        [System.IO.FileOptions]::SequentialScan
    )
    try {
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_OPEN_AFTER"
        if ($Stream.Length -ne $ExpectedByteCount -or $Stream.Length -gt $MaximumScriptBytes) {
            throw (New-SourceToolchainRefusal 'EXECUTOR_SIZE_DRIFT' "${Role} byte count changed.")
        }
        $Bytes = [System.Array]::CreateInstance([byte], [int] $Stream.Length)
        $Offset = 0
        while ($Offset -lt $Bytes.Length) {
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_CHUNK_BEFORE"
            $Read = $Stream.Read($Bytes, $Offset, $Bytes.Length - $Offset)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_CHUNK_AFTER"
            if ($Read -le 0) { throw (New-SourceToolchainRefusal 'EXECUTOR_SHORT_READ' "${Role} ended early.") }
            $Offset += $Read
        }
        $Hash = Get-UpperSha256 -Bytes $Bytes -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_HASH"
        if ($Hash -cne $ExpectedSha256) {
            throw (New-SourceToolchainRefusal 'EXECUTOR_IDENTITY_DRIFT' "${Role} SHA-256 changed.")
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Role}_LEASE_AFTER"
        return [ordered] @{
            path = $Direct
            byte_count = [int64] $Bytes.Length
            sha256 = $Hash
            role = $Role
            stream = $Stream
        }
    }
    catch {
        Close-SourceToolchainDisposable `
            -Disposable $Stream `
            -DeadlineMilliseconds $DeadlineMilliseconds `
            -Stage "${Role}_LEASE_STREAM" `
            -PreservePrimary
        throw
    }
}

function Assert-RetainedExecutorLeaseUnchanged {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Lease,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_BEFORE"
    $Stream = [System.IO.FileStream] $Lease.stream
    if ($Stream.Length -ne [int64] $Lease.byte_count) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_RETAINED_SIZE_DRIFT' "$($Lease.role) changed while retained.")
    }
    $Stream.Position = 0
    $Bytes = [System.Array]::CreateInstance([byte], [int] $Stream.Length)
    $Offset = 0
    while ($Offset -lt $Bytes.Length) {
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_CHUNK_BEFORE"
        $Read = $Stream.Read($Bytes, $Offset, $Bytes.Length - $Offset)
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_CHUNK_AFTER"
        if ($Read -le 0) { throw (New-SourceToolchainRefusal 'EXECUTOR_RETAINED_SHORT_READ' "$($Lease.role) ended early.") }
        $Offset += $Read
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_PROBE_BEFORE"
    $Beyond = $Stream.ReadByte()
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_PROBE_AFTER"
    if (
        $Beyond -ne -1 -or
        (Get-UpperSha256 -Bytes $Bytes -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_HASH") -cne [string] $Lease.sha256
    ) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_RETAINED_IDENTITY_DRIFT' "$($Lease.role) changed while retained.")
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "$($Lease.role)_RETAINED_AFTER"
}

function ConvertTo-CanonicalJsonString {
    param([AllowNull()][object] $Value, [int] $Depth = 0)
    if ($Depth -gt 32) { throw (New-SourceToolchainRefusal 'JSON_DEPTH' 'Canonical JSON depth exceeds 32.') }
    if ($null -eq $Value) { return 'null' }
    if ($Value -is [string]) {
        $Builder = [System.Text.StringBuilder]::new()
        [void] $Builder.Append('"')
        foreach ($Character in $Value.ToCharArray()) {
            $Code = [int] $Character
            if ($Code -eq 8) { [void] $Builder.Append('\b') }
            elseif ($Code -eq 9) { [void] $Builder.Append('\t') }
            elseif ($Code -eq 10) { [void] $Builder.Append('\n') }
            elseif ($Code -eq 12) { [void] $Builder.Append('\f') }
            elseif ($Code -eq 13) { [void] $Builder.Append('\r') }
            elseif ($Code -eq 34) { [void] $Builder.Append('\"') }
            elseif ($Code -eq 92) { [void] $Builder.Append('\\') }
            elseif ($Code -lt 32 -or $Code -gt 126) {
                [void] $Builder.Append(('\u{0:x4}' -f $Code))
            }
            else { [void] $Builder.Append($Character) }
        }
        [void] $Builder.Append('"')
        return $Builder.ToString()
    }
    if ($Value -is [bool]) { if ($Value) { return 'true' } return 'false' }
    if (
        $Value -is [byte] -or $Value -is [sbyte] -or
        $Value -is [int16] -or $Value -is [uint16] -or
        $Value -is [int32] -or $Value -is [uint32] -or
        $Value -is [int64] -or $Value -is [uint64]
    ) {
        [decimal] $Integer = $Value
        if ($Integer -lt -9007199254740991L -or $Integer -gt 9007199254740991L) {
            throw (New-SourceToolchainRefusal 'JSON_INTEGER_RANGE' 'Integer is outside the exact shared range.')
        }
        return $Integer.ToString('0', [System.Globalization.CultureInfo]::InvariantCulture)
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $Keys = [System.Collections.Generic.List[string]]::new()
        foreach ($Key in $Value.Keys) {
            if ($Key -isnot [string]) { throw (New-SourceToolchainRefusal 'JSON_KEY_TYPE' 'JSON key is not a string.') }
            $Keys.Add($Key)
        }
        $Keys.Sort([System.StringComparer]::Ordinal)
        $Members = [System.Collections.Generic.List[string]]::new()
        foreach ($Key in $Keys) {
            $Members.Add(
                (ConvertTo-CanonicalJsonString -Value $Key -Depth ($Depth + 1)) + ':' +
                (ConvertTo-CanonicalJsonString -Value $Value[$Key] -Depth ($Depth + 1))
            )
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
    throw (New-SourceToolchainRefusal 'JSON_VALUE_TYPE' 'Value is not canonicalizable.')
}

# Byte-level, ASCII-safe canonical JSON parser. It rejects duplicate or
# unsorted members, floats, negative zero, unknown whitespace, BOM/CR, excess
# depth, and values outside the exact shared integer range. The permissive
# built-in object decoder is intentionally absent from this entry point.
function ConvertFrom-MrieSourceCanonicalJson {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Bytes,
        [Parameter(Mandatory = $true)][int64] $MaximumBytes,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds,
        [string] $Stage = 'CANONICAL_JSON'
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_BEFORE"
    if ($Bytes.Length -lt 2 -or $Bytes.Length -gt $MaximumBytes) {
        throw (New-SourceToolchainRefusal 'JSON_BOUND' 'Canonical JSON violates its byte bound.')
    }
    if ($Bytes[$Bytes.Length - 1] -ne 10) {
        throw (New-SourceToolchainRefusal 'JSON_TERMINAL_LF' 'Canonical JSON must end with one LF.')
    }
    for ($ByteIndex = 0; $ByteIndex -lt $Bytes.Length - 1; $ByteIndex++) {
        if ($Bytes[$ByteIndex] -lt 32 -or $Bytes[$ByteIndex] -gt 126) {
            throw (New-SourceToolchainRefusal 'JSON_ASCII_SAFE' 'Canonical JSON contains a non-ASCII-safe byte.')
        }
    }
    $script:JsonBytes = $Bytes
    $script:JsonIndex = 0
    $script:JsonEnd = $Bytes.Length - 1

    function Read-MrieJsonString {
        if ($script:JsonIndex -ge $script:JsonEnd -or $script:JsonBytes[$script:JsonIndex] -ne 34) {
            throw (New-SourceToolchainRefusal 'JSON_STRING_EXPECTED' 'Expected a JSON string.')
        }
        $script:JsonIndex++
        $Builder = [System.Text.StringBuilder]::new()
        while ($script:JsonIndex -lt $script:JsonEnd) {
            $Byte = $script:JsonBytes[$script:JsonIndex]
            $script:JsonIndex++
            if ($Byte -eq 34) { return $Builder.ToString() }
            if ($Byte -eq 92) {
                if ($script:JsonIndex -ge $script:JsonEnd) { throw (New-SourceToolchainRefusal 'JSON_ESCAPE_TRUNCATED' 'Escape ended early.') }
                $Escape = [char] $script:JsonBytes[$script:JsonIndex]
                $script:JsonIndex++
                if ($Escape -ceq '"') { [void] $Builder.Append('"') }
                elseif ($Escape -ceq '\') { [void] $Builder.Append('\') }
                elseif ($Escape -ceq 'b') { [void] $Builder.Append([char] 8) }
                elseif ($Escape -ceq 'f') { [void] $Builder.Append([char] 12) }
                elseif ($Escape -ceq 'n') { [void] $Builder.Append([char] 10) }
                elseif ($Escape -ceq 'r') { [void] $Builder.Append([char] 13) }
                elseif ($Escape -ceq 't') { [void] $Builder.Append([char] 9) }
                elseif ($Escape -ceq 'u') {
                    if ($script:JsonIndex + 4 -gt $script:JsonEnd) { throw (New-SourceToolchainRefusal 'JSON_UNICODE_TRUNCATED' 'Unicode escape ended early.') }
                    $Hex = $Utf8NoBom.GetString(
                        $script:JsonBytes[(($script:JsonIndex))..(($script:JsonIndex + 3))]
                    )
                    if (-not [System.Text.RegularExpressions.Regex]::IsMatch($Hex, '^[0-9a-f]{4}$')) {
                        throw (New-SourceToolchainRefusal 'JSON_UNICODE_NONCANONICAL' 'Unicode escape is not four lowercase hex digits.')
                    }
                    $Code = [Convert]::ToInt32($Hex, 16)
                    if ($Code -ge 0xD800 -and $Code -le 0xDFFF) {
                        throw (New-SourceToolchainRefusal 'JSON_SURROGATE_REFUSED' 'Surrogate escapes are not permitted.')
                    }
                    if ($Code -ge 32 -and $Code -le 126) {
                        throw (New-SourceToolchainRefusal 'JSON_OVERESCAPED_ASCII' 'Printable ASCII must not use a Unicode escape.')
                    }
                    [void] $Builder.Append([char] $Code)
                    $script:JsonIndex += 4
                }
                else { throw (New-SourceToolchainRefusal 'JSON_ESCAPE_INVALID' 'JSON escape is unsupported.') }
                continue
            }
            if ($Byte -lt 32 -or $Byte -gt 126) { throw (New-SourceToolchainRefusal 'JSON_STRING_BYTE' 'String byte is invalid.') }
            [void] $Builder.Append([char] $Byte)
        }
        throw (New-SourceToolchainRefusal 'JSON_STRING_TRUNCATED' 'JSON string ended early.')
    }

    function Read-MrieJsonValue {
        param([int] $Depth)
        if ($Depth -gt 32 -or $script:JsonIndex -ge $script:JsonEnd) {
            throw (New-SourceToolchainRefusal 'JSON_VALUE_BOUND' 'JSON value is missing or too deep.')
        }
        $Byte = $script:JsonBytes[$script:JsonIndex]
        if ($Byte -eq 34) { return Read-MrieJsonString }
        if ($Byte -eq 123) {
            $script:JsonIndex++
            $Object = [ordered] @{}
            $Previous = $null
            if ($script:JsonIndex -lt $script:JsonEnd -and $script:JsonBytes[$script:JsonIndex] -eq 125) {
                $script:JsonIndex++
                return $Object
            }
            while ($true) {
                $Key = Read-MrieJsonString
                if ($null -ne $Previous -and [System.StringComparer]::Ordinal.Compare($Previous, $Key) -ge 0) {
                    throw (New-SourceToolchainRefusal 'JSON_MEMBER_ORDER' 'Object members are duplicate or not ordinally sorted.')
                }
                if ($script:JsonIndex -ge $script:JsonEnd -or $script:JsonBytes[$script:JsonIndex] -ne 58) {
                    throw (New-SourceToolchainRefusal 'JSON_COLON_EXPECTED' 'Object member lacks a colon.')
                }
                $script:JsonIndex++
                $Object.Add($Key, (Read-MrieJsonValue -Depth ($Depth + 1)))
                $Previous = $Key
                if ($script:JsonIndex -ge $script:JsonEnd) { throw (New-SourceToolchainRefusal 'JSON_OBJECT_TRUNCATED' 'Object ended early.') }
                $Separator = $script:JsonBytes[$script:JsonIndex]
                $script:JsonIndex++
                if ($Separator -eq 125) { return $Object }
                if ($Separator -ne 44) { throw (New-SourceToolchainRefusal 'JSON_OBJECT_SEPARATOR' 'Object separator is invalid.') }
            }
        }
        if ($Byte -eq 91) {
            $script:JsonIndex++
            $Array = [System.Collections.ArrayList]::new()
            if ($script:JsonIndex -lt $script:JsonEnd -and $script:JsonBytes[$script:JsonIndex] -eq 93) {
                $script:JsonIndex++
                return ,($Array.ToArray())
            }
            while ($true) {
                [void] $Array.Add((Read-MrieJsonValue -Depth ($Depth + 1)))
                if ($script:JsonIndex -ge $script:JsonEnd) { throw (New-SourceToolchainRefusal 'JSON_ARRAY_TRUNCATED' 'Array ended early.') }
                $Separator = $script:JsonBytes[$script:JsonIndex]
                $script:JsonIndex++
                if ($Separator -eq 93) { return ,($Array.ToArray()) }
                if ($Separator -ne 44) { throw (New-SourceToolchainRefusal 'JSON_ARRAY_SEPARATOR' 'Array separator is invalid.') }
            }
        }
        foreach ($Literal in @(
            [ordered] @{ text = 'false'; value = $false },
            [ordered] @{ text = 'null'; value = $null },
            [ordered] @{ text = 'true'; value = $true }
        )) {
            $LiteralBytes = [System.Text.Encoding]::ASCII.GetBytes([string] $Literal.text)
            if ($script:JsonIndex + $LiteralBytes.Length -le $script:JsonEnd) {
                $Matches = $true
                for ($Offset = 0; $Offset -lt $LiteralBytes.Length; $Offset++) {
                    if ($script:JsonBytes[$script:JsonIndex + $Offset] -ne $LiteralBytes[$Offset]) { $Matches = $false; break }
                }
                if ($Matches) {
                    $script:JsonIndex += $LiteralBytes.Length
                    return $Literal.value
                }
            }
        }
        $Start = $script:JsonIndex
        if ($script:JsonBytes[$script:JsonIndex] -eq 45) { $script:JsonIndex++ }
        if ($script:JsonIndex -ge $script:JsonEnd) { throw (New-SourceToolchainRefusal 'JSON_INTEGER_TRUNCATED' 'Integer ended early.') }
        if ($script:JsonBytes[$script:JsonIndex] -eq 48) {
            $script:JsonIndex++
            if ($Start + 1 -ne $script:JsonIndex) { throw (New-SourceToolchainRefusal 'JSON_NEGATIVE_ZERO' 'Negative zero is prohibited.') }
        }
        elseif ($script:JsonBytes[$script:JsonIndex] -ge 49 -and $script:JsonBytes[$script:JsonIndex] -le 57) {
            while (
                $script:JsonIndex -lt $script:JsonEnd -and
                $script:JsonBytes[$script:JsonIndex] -ge 48 -and
                $script:JsonBytes[$script:JsonIndex] -le 57
            ) { $script:JsonIndex++ }
        }
        else { throw (New-SourceToolchainRefusal 'JSON_INTEGER_EXPECTED' 'JSON value is not recognized.') }
        $Token = [System.Text.Encoding]::ASCII.GetString($script:JsonBytes[$Start..($script:JsonIndex - 1)])
        [int64] $Integer = 0
        if (-not [int64]::TryParse(
            $Token,
            [System.Globalization.NumberStyles]::AllowLeadingSign,
            [System.Globalization.CultureInfo]::InvariantCulture,
            [ref] $Integer
        ) -or $Integer -lt -9007199254740991L -or $Integer -gt 9007199254740991L) {
            throw (New-SourceToolchainRefusal 'JSON_INTEGER_RANGE' 'Integer is invalid or outside the exact shared range.')
        }
        return $Integer
    }

    $Value = Read-MrieJsonValue -Depth 0
    if ($script:JsonIndex -ne $script:JsonEnd) {
        throw (New-SourceToolchainRefusal 'JSON_EXCESS_DATA' 'Canonical JSON has excess data.')
    }
    $Reencoded = $Utf8NoBom.GetBytes((ConvertTo-CanonicalJsonString -Value $Value) + "`n")
    if (-not (Test-ByteEquality -Left $Bytes -Right $Reencoded)) {
        throw (New-SourceToolchainRefusal 'JSON_REENCODE_MISMATCH' 'Canonical JSON did not round-trip exactly.')
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Stage}_AFTER"
    return $Value
}

# The source envelope has one controlling fixed-order exception to the generic
# sorted-key record grammar: schema,records at the top level and
# name,byte_count,sha256,base64 inside each of the three records. This bounded
# byte cursor accepts only that exact ASCII representation.
function Read-ExactSourceEnvelopePayloadIdentities {
    param(
        [Parameter(Mandatory = $true)][byte[]] $Bytes,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage 'SOURCE_ENVELOPE_PARSE_BEFORE'
    if ($Bytes.Length -lt 2 -or $Bytes.Length -gt 1048576L -or $Bytes[$Bytes.Length - 1] -ne 10) {
        throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BOUND_OR_LF' 'The source envelope violates its byte/LF contract.')
    }
    for ($AsciiIndex = 0; $AsciiIndex -lt $Bytes.Length - 1; $AsciiIndex++) {
        if (($AsciiIndex % 65536) -eq 0) {
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage 'SOURCE_ENVELOPE_ASCII_SCAN'
        }
        if ($Bytes[$AsciiIndex] -lt 32 -or $Bytes[$AsciiIndex] -gt 126) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_ASCII_SAFE' 'The source envelope is not canonical ASCII-safe UTF-8.')
        }
    }
    $CursorBox = [int[]] @(0)
    $End = $Bytes.Length - 1

    function Assert-EnvelopeLiteral {
        param([Parameter(Mandatory = $true)][string] $Literal)
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage 'SOURCE_ENVELOPE_LITERAL_BEFORE'
        $LiteralBytes = [System.Text.Encoding]::ASCII.GetBytes($Literal)
        if ($CursorBox[0] + $LiteralBytes.Length -gt $End) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_LITERAL_TRUNCATED' 'The source envelope ended inside a fixed literal.')
        }
        for ($LiteralIndex = 0; $LiteralIndex -lt $LiteralBytes.Length; $LiteralIndex++) {
            if ($Bytes[$CursorBox[0] + $LiteralIndex] -ne $LiteralBytes[$LiteralIndex]) {
                throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_LITERAL_MISMATCH' 'The source envelope fixed order or spelling changed.')
            }
        }
        $CursorBox[0] += $LiteralBytes.Length
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage 'SOURCE_ENVELOPE_LITERAL_AFTER'
    }

    function Read-EnvelopeExactInteger {
        param(
            [Parameter(Mandatory = $true)][int64] $Maximum,
            [Parameter(Mandatory = $true)][string] $Label
        )
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_INTEGER_BEFORE"
        $Start = $CursorBox[0]
        if ($CursorBox[0] -ge $End -or $Bytes[$CursorBox[0]] -lt 49 -or $Bytes[$CursorBox[0]] -gt 57) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_INTEGER' "${Label} is zero, missing, or noncanonical.")
        }
        while ($CursorBox[0] -lt $End -and $Bytes[$CursorBox[0]] -ge 48 -and $Bytes[$CursorBox[0]] -le 57) { $CursorBox[0]++ }
        $Token = [System.Text.Encoding]::ASCII.GetString($Bytes, $Start, $CursorBox[0] - $Start)
        [int64] $Value = 0L
        if (-not [int64]::TryParse(
            $Token,
            [System.Globalization.NumberStyles]::None,
            [System.Globalization.CultureInfo]::InvariantCulture,
            [ref] $Value
        ) -or $Value -le 0L -or $Value -gt $Maximum) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_INTEGER' "${Label} violates its exact bound.")
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_INTEGER_AFTER"
        return $Value
    }

    function Read-EnvelopeSha256 {
        param([Parameter(Mandatory = $true)][string] $Label)
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_DECLARED_HASH_BEFORE"
        if ($CursorBox[0] + 64 -gt $End) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_HASH_TRUNCATED' "${Label} SHA-256 ended early.")
        }
        $Hash = [System.Text.Encoding]::ASCII.GetString($Bytes, $CursorBox[0], 64)
        if (-not (Test-ExactSha256 -Value $Hash)) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_HASH_INVALID' "${Label} SHA-256 is invalid.")
        }
        $CursorBox[0] += 64
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_DECLARED_HASH_AFTER"
        return $Hash
    }

    function Read-EnvelopeBase64 {
        param(
            [Parameter(Mandatory = $true)][int64] $MaximumDecodedBytes,
            [Parameter(Mandatory = $true)][string] $Label
        )
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_BASE64_SCAN_BEFORE"
        $Start = $CursorBox[0]
        $MaximumEncodedBytes = [int64] ([Math]::Ceiling($MaximumDecodedBytes / 3.0) * 4.0)
        while ($CursorBox[0] -lt $End -and $Bytes[$CursorBox[0]] -ne 34) {
            $Byte = $Bytes[$CursorBox[0]]
            if (-not (
                ($Byte -ge 65 -and $Byte -le 90) -or
                ($Byte -ge 97 -and $Byte -le 122) -or
                ($Byte -ge 48 -and $Byte -le 57) -or
                $Byte -eq 43 -or $Byte -eq 47 -or $Byte -eq 61
            )) {
                throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BASE64_ALPHABET' "${Label} Base64 contains a noncanonical byte.")
            }
            $CursorBox[0]++
            if (($CursorBox[0] - $Start) -gt $MaximumEncodedBytes) {
                throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BASE64_BOUND' "${Label} Base64 exceeds its encoded bound.")
            }
            if ((($CursorBox[0] - $Start) % 65536) -eq 0) {
                Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_BASE64_SCAN_PROGRESS"
            }
        }
        if ($CursorBox[0] -ge $End -or $CursorBox[0] -eq $Start) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BASE64_TRUNCATED' "${Label} Base64 is empty or unterminated.")
        }
        $Text = [System.Text.Encoding]::ASCII.GetString($Bytes, $Start, $CursorBox[0] - $Start)
        if (
            ($Text.Length % 4) -ne 0 -or
            -not [System.Text.RegularExpressions.Regex]::IsMatch(
                $Text,
                '^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$'
            )
        ) {
            throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BASE64_CANONICAL' "${Label} Base64 grammar is noncanonical.")
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_BASE64_DECODE_BEFORE"
        try { $Decoded = [Convert]::FromBase64String($Text) }
        catch { throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_BASE64_DECODE' "${Label} Base64 decoding failed.") }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_BASE64_DECODE_AFTER"
        if ([Convert]::ToBase64String($Decoded) -cne $Text) {
            $RoundTripFailure = New-SourceToolchainRefusal `
                'SOURCE_ENVELOPE_BASE64_REENCODE' `
                "${Label} Base64 did not round-trip exactly."
            Clear-SourceToolchainByteArray `
                -Bytes $Decoded `
                -DeadlineMilliseconds $DeadlineMilliseconds `
                -Stage "${Label}_BASE64_ROUNDTRIP" `
                -PreservePrimary
            throw $RoundTripFailure
        }
        return $Decoded
    }

    $Names = @(
        'phase3d_cpython_native_metadata_helper.cs',
        'phase3d_cpython_native_metadata_helper.dll',
        'phase3d_cpython_native_metadata_helper_build_provenance.json'
    )
    $Bounds = @(131072L, 262144L, 131072L)
    $Identities = [System.Collections.Generic.List[object]]::new()
    [int64] $Aggregate = 0L
    Assert-EnvelopeLiteral '{"schema":"mrie.phase3d.native_metadata_helper_project_source.v1","records":['
    for ($RecordIndex = 0; $RecordIndex -lt 3; $RecordIndex++) {
        if ($RecordIndex -gt 0) { Assert-EnvelopeLiteral ',' }
        Assert-EnvelopeLiteral ('{"name":"' + $Names[$RecordIndex] + '","byte_count":')
        $DeclaredCount = Read-EnvelopeExactInteger -Maximum $Bounds[$RecordIndex] -Label $Names[$RecordIndex]
        Assert-EnvelopeLiteral ',"sha256":"'
        $DeclaredHash = Read-EnvelopeSha256 -Label $Names[$RecordIndex]
        Assert-EnvelopeLiteral '","base64":"'
        $Decoded = Read-EnvelopeBase64 -MaximumDecodedBytes $Bounds[$RecordIndex] -Label $Names[$RecordIndex]
        $DecodedPrimaryFailure = $false
        try {
            Assert-EnvelopeLiteral '"}'
            if (
                $Decoded.LongLength -ne $DeclaredCount -or
                (Get-UpperSha256 -Bytes $Decoded -DeadlineMilliseconds $DeadlineMilliseconds -Stage "SOURCE_ENVELOPE_PAYLOAD_${RecordIndex}_HASH") -cne $DeclaredHash
            ) {
                throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_PAYLOAD_IDENTITY' "$($Names[$RecordIndex]) payload identity changed.")
            }
            $Aggregate += $Decoded.LongLength
            if ($Aggregate -gt 524288L) {
                throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_AGGREGATE_BOUND' 'Decoded payload aggregate exceeds 524288 bytes.')
            }
            $Identities.Add([ordered] @{
                byte_count = [int64] $DeclaredCount
                name = $Names[$RecordIndex]
                sha256 = $DeclaredHash
            })
        }
        catch {
            $DecodedPrimaryFailure = $true
            throw
        }
        finally {
            Clear-SourceToolchainByteArray `
                -Bytes $Decoded `
                -DeadlineMilliseconds $DeadlineMilliseconds `
                -Stage "SOURCE_ENVELOPE_PAYLOAD_${RecordIndex}" `
                -PreservePrimary:$DecodedPrimaryFailure
        }
    }
    Assert-EnvelopeLiteral ']}'
    if ($CursorBox[0] -ne $End) {
        throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_EXCESS_DATA' 'The source envelope has excess data before its terminal LF.')
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage 'SOURCE_ENVELOPE_PARSE_AFTER'
    return $Identities.ToArray()
}

function Assert-ExactDictionaryKeys {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Value,
        [Parameter(Mandatory = $true)][string[]] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    if ($Value.Count -ne $Expected.Count) {
        throw (New-SourceToolchainRefusal 'PLAN_KEYSET' "${Label} key count changed.")
    }
    $ExpectedSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($Key in $Expected) { [void] $ExpectedSet.Add($Key) }
    foreach ($Key in $Value.Keys) {
        if ($Key -isnot [string] -or -not $ExpectedSet.Contains([string] $Key)) {
            throw (New-SourceToolchainRefusal 'PLAN_UNKNOWN_MEMBER' "${Label} contains an unknown member.")
        }
    }
}

function Assert-ExactInteger {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][int64] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    if ($Value -isnot [int64] -or [int64] $Value -ne $Expected) {
        throw (New-SourceToolchainRefusal 'PLAN_INTEGER_MISMATCH' "${Label} changed or is not an exact integer.")
    }
}

function Assert-ExactPathValue {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][string] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    if ($Value -isnot [string]) { throw (New-SourceToolchainRefusal 'PLAN_PATH_TYPE' "${Label} is not a string.") }
    if (-not ([string] $Value).Equals($Expected, [System.StringComparison]::Ordinal)) {
        throw (New-SourceToolchainRefusal 'PLAN_PATH_TEXT_MISMATCH' "${Label} is not the exact accepted path string.")
    }
    $Observed = Get-NormalizedInRootPath -Candidate ([string] $Value)
    $Wanted = Get-NormalizedInRootPath -Candidate $Expected
    if (-not $Observed.Equals($Wanted, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-SourceToolchainRefusal 'PLAN_PATH_MISMATCH' "${Label} changed.")
    }
}

function Get-PureInRootPlanPath {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][string] $Label
    )
    if ($Value -isnot [string] -or ([string] $Value).Length -eq 0) {
        throw (New-SourceToolchainRefusal 'PLAN_PATH_TYPE' "${Label} is not one nonempty string.")
    }
    $Text = [string] $Value
    if (-not [System.IO.Path]::IsPathRooted($Text)) {
        throw (New-SourceToolchainRefusal 'PLAN_PATH_NOT_ROOTED' "${Label} is not an absolute path.")
    }
    $Normalized = Get-NormalizedInRootPath -Candidate $Text
    if (-not $Normalized.Equals($Text, [System.StringComparison]::Ordinal)) {
        throw (New-SourceToolchainRefusal 'PLAN_PATH_TEXT_MISMATCH' "${Label} is not exact canonical path text.")
    }
    return $Normalized
}

function Get-ExactPathPresence {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Label
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PRESENCE_NORMALIZE_BEFORE"
    $Direct = Get-NormalizedInRootPath -Candidate $Path
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PRESENCE_QUERY_BEFORE"
    $Present = $false
    try {
        [void] [System.IO.File]::GetAttributes($Direct)
        $Present = $true
    }
    catch [System.IO.FileNotFoundException] { }
    catch [System.IO.DirectoryNotFoundException] { }
    catch {
        throw (New-SourceToolchainRefusal 'PATH_PRESENCE_UNPROVED' "${Label} presence query failed: $(Get-SafeErrorText -Value $_.Exception.Message)")
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PRESENCE_QUERY_AFTER"
    return $Present
}

function Assert-ExactPathAbsent {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][int64] $DeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Label
    )
    $Present = Get-ExactPathPresence -Path $Path -DeadlineMilliseconds $DeadlineMilliseconds -Label $Label
    if ($Present) {
        throw (New-SourceToolchainRefusal 'PATH_ABSENCE_UNPROVED' "${Label} is still present.")
    }
    return
}

function Assert-ExecutorResultArtifact {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Result,
        [Parameter(Mandatory = $true)][string] $ExpectedFinalPath,
        [Parameter(Mandatory = $true)][string] $ExpectedPendingPath,
        [Parameter(Mandatory = $true)][string] $Label,
        [Parameter(Mandatory = $true)][ValidateSet('RAW', 'PUBLICATION')][string] $ArtifactKind,
        [Parameter(Mandatory = $true)][string] $ExpectedStatus,
        [Parameter(Mandatory = $true)][bool] $ExpectedRefusal,
        [Parameter(Mandatory = $true)][object[]] $ExpectedPayloadIdentities,
        [Parameter(Mandatory = $true)][string] $ExpectedSourcePath,
        [Parameter(Mandatory = $true)][int64] $ExpectedSourceByteCount,
        [Parameter(Mandatory = $true)][string] $ExpectedSourceSha256,
        [AllowNull()][object[]] $ExpectedPublicationOutputs = $null,
        [int64] $DeadlineMilliseconds = $script:EntryOperationDeadlineMilliseconds
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_RESULT_BINDING_BEFORE"
    Assert-ExactPathValue -Value $Result.result_path -Expected $ExpectedFinalPath -Label "${Label}.result_path"
    if (
        $Result.result_byte_count -isnot [int64] -or
        [int64] $Result.result_byte_count -le 0L -or
        [int64] $Result.result_byte_count -gt $MaximumRecordBytes
    ) { throw (New-SourceToolchainRefusal 'EXECUTOR_RESULT_BYTE_COUNT' "${Label} returned an invalid result byte count.") }
    if ($Result.result_sha256 -isnot [string] -or -not (Test-ExactSha256 -Value ([string] $Result.result_sha256))) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_RESULT_SHA256' "${Label} returned an invalid result SHA-256.")
    }
    [void] (Assert-ExactPathAbsent -Path $ExpectedPendingPath -DeadlineMilliseconds $DeadlineMilliseconds -Label "${Label}_PENDING_BEFORE_READBACK")
    $FinalBytes = Read-BoundedDirectFile `
        -Path $ExpectedFinalPath `
        -MaximumBytes $MaximumRecordBytes `
        -Label "${Label} final result" `
        -DeadlineMilliseconds $DeadlineMilliseconds
    Assert-ExactInteger -Value $Result.result_byte_count -Expected ([int64] $FinalBytes.LongLength) -Label "${Label}.result_byte_count"
    $FinalSha256 = Get-UpperSha256 -Bytes $FinalBytes -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_RESULT_HASH"
    if ($FinalSha256 -cne [string] $Result.result_sha256) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_RESULT_IDENTITY_DRIFT' "${Label} returned identity differs from its exact final leaf.")
    }
    [void] (Assert-ExactPathAbsent -Path $ExpectedPendingPath -DeadlineMilliseconds $DeadlineMilliseconds -Label "${Label}_PENDING_AFTER_READBACK")
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_DURABLE_PARSE_BEFORE"
    $DurableRecord = ConvertFrom-MrieSourceCanonicalJson `
        -Bytes $FinalBytes `
        -MaximumBytes $MaximumRecordBytes `
        -DeadlineMilliseconds $DeadlineMilliseconds `
        -Stage "${Label}_DURABLE_CANONICAL_JSON"
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_DURABLE_PARSE_AFTER"
    if ($DurableRecord -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_DURABLE_RECORD_OBJECT' "${Label} durable result is not a canonical JSON object.")
    }
    if ($ArtifactKind -ceq 'RAW') {
        Assert-ExactDictionaryKeys -Value $DurableRecord -Expected @(
            'action_id', 'assurance_disclosures', 'attempt_count', 'contract_sha256',
            'expected_refusal', 'mode', 'payload_identities', 'rule98_summary', 'schema',
            'source_envelope_byte_count', 'source_envelope_path', 'source_envelope_sha256', 'status'
        ) -Label "${Label} durable raw result"
        if (
            $DurableRecord.schema -cne 'mrie.phase3d.native_metadata_helper_raw_verification_result.v1' -or
            $DurableRecord.action_id -cne $ActionId -or
            $DurableRecord.attempt_count -isnot [int64] -or
            [int64] $DurableRecord.attempt_count -ne [int64] $AttemptCount -or
            $DurableRecord.mode -cne $Mode -or
            $DurableRecord.status -cne $ExpectedStatus -or
            $DurableRecord.expected_refusal -isnot [bool] -or
            $DurableRecord.expected_refusal -ne $ExpectedRefusal -or
            $Result.status -cne $ExpectedStatus -or
            $Result.expected_refusal -isnot [bool] -or
            $Result.expected_refusal -ne $ExpectedRefusal -or
            $DurableRecord.source_envelope_path -cne $ExpectedSourcePath -or
            $DurableRecord.source_envelope_byte_count -isnot [int64] -or
            [int64] $DurableRecord.source_envelope_byte_count -ne $ExpectedSourceByteCount -or
            $DurableRecord.source_envelope_sha256 -cne $ExpectedSourceSha256 -or
            -not (Test-RawContractSha256 -Record $DurableRecord -Kind $ArtifactKind -Mode $Mode -Status $ExpectedStatus -Refusal $ExpectedRefusal ) -or
            $DurableRecord.assurance_disclosures -isnot [System.Collections.IDictionary] -or
            $DurableRecord.rule98_summary -isnot [System.Collections.IDictionary]
        ) { throw (New-SourceToolchainRefusal 'EXECUTOR_DURABLE_RAW_BINDING' "${Label} durable raw-result semantics changed.") }
        Assert-ExactPayloadIdentities -Value $DurableRecord.payload_identities -Expected $ExpectedPayloadIdentities -Label "${Label} durable payload_identities"
        Assert-ExactPayloadIdentities -Value $Result.payload_identities -Expected $ExpectedPayloadIdentities -Label "${Label} returned payload_identities"
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PAYLOAD_CROSSBIND_BEFORE"
        if (
            (ConvertTo-CanonicalJsonString -Value $DurableRecord.payload_identities) -cne
            (ConvertTo-CanonicalJsonString -Value $Result.payload_identities)
        ) { throw (New-SourceToolchainRefusal 'EXECUTOR_DURABLE_PAYLOAD_CROSSBIND' "${Label} durable and returned payload identities differ.") }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_PAYLOAD_CROSSBIND_AFTER"
    }
    else {
        Assert-ExactDictionaryKeys -Value $DurableRecord -Expected @(
            'accepted_entry_terminal', 'accepted_helper_input_evidence', 'accepted_transport_terminal',
            'accepted_verification_result', 'action_id', 'attempt_count', 'byte_identical',
            'compile_load_reflect_invoke', 'expected_outcome', 'mode', 'outputs',
            'payload_identities', 'schema_version', 'source_envelope', 'status'
        ) -Label "${Label} durable publication manifest"
        $ExpectedOutcome = if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
            'EXPECTED_NON_PE_REFUSAL_WITH_DISPOSABLE_PUBLICATION_MECHANICS'
        }
        else { 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE' }
        $SourceEnvelope = Get-StrictResultDictionary -Value $DurableRecord.source_envelope -Expected @(
            'byte_count', 'path', 'sha256'
        ) -Label "${Label} durable source_envelope"
        if (
            $DurableRecord.schema_version -cne 'mrie.phase3d.native_metadata_helper_publication_manifest.v1' -or
            $DurableRecord.action_id -cne $ActionId -or
            $DurableRecord.attempt_count -isnot [int64] -or
            [int64] $DurableRecord.attempt_count -ne [int64] $AttemptCount -or
            $DurableRecord.mode -cne $Mode -or
            $DurableRecord.status -cne $ExpectedStatus -or
            $Result.status -cne $ExpectedStatus -or
            $Result.expected_refusal -isnot [bool] -or
            $Result.expected_refusal -ne $ExpectedRefusal -or
            $DurableRecord.expected_outcome -cne $ExpectedOutcome -or
            $DurableRecord.byte_identical -isnot [bool] -or
            $DurableRecord.byte_identical -ne $true -or
            $DurableRecord.compile_load_reflect_invoke -isnot [bool] -or
            $DurableRecord.compile_load_reflect_invoke -ne $false -or
            $SourceEnvelope.path -cne $ExpectedSourcePath -or
            $SourceEnvelope.byte_count -isnot [int64] -or
            [int64] $SourceEnvelope.byte_count -ne $ExpectedSourceByteCount -or
            $SourceEnvelope.sha256 -cne $ExpectedSourceSha256
        ) { throw (New-SourceToolchainRefusal 'EXECUTOR_DURABLE_PUBLICATION_BINDING' "${Label} durable publication semantics changed.") }
        Assert-ExactPayloadIdentities -Value $DurableRecord.payload_identities -Expected $ExpectedPayloadIdentities -Label "${Label} durable payload_identities"
        Assert-ExactPublicationOutputs -Value $DurableRecord.outputs -Expected $ExpectedPublicationOutputs -Label "${Label} durable outputs"
        Assert-ExactPublicationOutputs -Value $Result.publication_outputs -Expected $ExpectedPublicationOutputs -Label "${Label} returned publication_outputs"
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_OUTPUT_CROSSBIND_BEFORE"
        if (
            (ConvertTo-CanonicalJsonString -Value $DurableRecord.outputs) -cne
            (ConvertTo-CanonicalJsonString -Value $Result.publication_outputs)
        ) { throw (New-SourceToolchainRefusal 'EXECUTOR_DURABLE_OUTPUT_CROSSBIND' "${Label} durable and returned publication outputs differ.") }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_OUTPUT_CROSSBIND_AFTER"
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $DeadlineMilliseconds -Stage "${Label}_RESULT_BINDING_AFTER"
    return [ordered] @{
        byte_count = [int64] $FinalBytes.LongLength
        path = $ExpectedFinalPath
        sha256 = $FinalSha256
    }
}

function Write-StagedAtomicCreateOnceRecord {
    param(
        [Parameter(Mandatory = $true)][string] $PendingPath,
        [Parameter(Mandatory = $true)][string] $FinalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Record,
        [Parameter(Mandatory = $true)][int64] $PublicationDeadlineMilliseconds,
        [Parameter(Mandatory = $true)][int64] $RecoveryDeadlineMilliseconds,
        [Parameter(Mandatory = $true)][string] $Label
    )
    if (
        $PublicationDeadlineMilliseconds -le 0L -or
        $RecoveryDeadlineMilliseconds -le $PublicationDeadlineMilliseconds -or
        ($RecoveryDeadlineMilliseconds - $PublicationDeadlineMilliseconds) -gt 300000L
    ) {
        throw (New-SourceToolchainRefusal 'PUBLICATION_DEADLINE_BINDING' "${Label} publication and recovery deadlines are not finite, ordered, and bounded.")
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_NORMALIZE_BEFORE"
    $Pending = Get-NormalizedInRootPath -Candidate $PendingPath
    $Final = Get-NormalizedInRootPath -Candidate $FinalPath
    $PendingParent = Assert-ExistingDirectPath -Path ([System.IO.Path]::GetDirectoryName($Pending)) -Kind Directory -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_PENDING_PARENT"
    $FinalParent = Assert-ExistingDirectPath -Path ([System.IO.Path]::GetDirectoryName($Final)) -Kind Directory -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FINAL_PARENT"
    if (-not $PendingParent.Equals($FinalParent, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-SourceToolchainRefusal 'PUBLICATION_PARENT_MISMATCH' "${Label} paths have different parents.")
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_COLLISION_CHECK_BEFORE"
    [void] (Assert-ExactPathAbsent -Path $Pending -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Label "${Label}_PENDING_PREFLIGHT")
    [void] (Assert-ExactPathAbsent -Path $Final -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Label "${Label}_FINAL_PREFLIGHT")
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_COLLISION_CHECK_AFTER"
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_SERIALIZE_BEFORE"
    $Bytes = $Utf8NoBom.GetBytes((ConvertTo-CanonicalJsonString -Value $Record) + "`n")
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_SERIALIZE_AFTER"
    if ($Bytes.Length -gt $MaximumRecordBytes) { throw (New-SourceToolchainRefusal 'PUBLICATION_BOUND' "${Label} exceeds its bound.") }
    $ExpectedHash = Get-UpperSha256 -Bytes $Bytes -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_EXPECTED_HASH"
    $PendingCreateReturned = $false
    $FinalMoveReturned = $false
    $Stream = $null
    $StreamPrimaryFailure = $false
    try {
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_OPEN_BEFORE"
        try {
            $Stream = [System.IO.FileStream]::new(
                $Pending,
                [System.IO.FileMode]::CreateNew,
                [System.IO.FileAccess]::ReadWrite,
                [System.IO.FileShare]::None,
                65536,
                [System.IO.FileOptions]::WriteThrough
            )
            $PendingCreateReturned = $true
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_OPEN_AFTER"
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_WRITE_BEFORE"
            $Stream.Write($Bytes, 0, $Bytes.Length)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_WRITE_AFTER"
            $Stream.Flush($true)
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FLUSH_AFTER"
            $Stream.Position = 0
            $Readback = [System.Array]::CreateInstance([byte], $Bytes.Length)
            $Offset = 0
            while ($Offset -lt $Readback.Length) {
                Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_STAGED_READ_PROGRESS"
                $Read = $Stream.Read($Readback, $Offset, $Readback.Length - $Offset)
                if ($Read -le 0) { throw (New-SourceToolchainRefusal 'PUBLICATION_SHORT_READ' "${Label} staged readback ended early.") }
                $Offset += $Read
            }
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_STAGED_EOF_BEFORE"
            if ($Stream.ReadByte() -ne -1 -or -not (Test-ByteEquality -Left $Bytes -Right $Readback)) {
                throw (New-SourceToolchainRefusal 'PUBLICATION_READBACK' "${Label} staged readback changed.")
            }
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_STAGED_READBACK_AFTER"
        }
        catch {
            $StreamPrimaryFailure = $true
            throw
        }
        finally {
            if ($null -ne $Stream) {
                Close-SourceToolchainDisposable `
                    -Disposable $Stream `
                    -DeadlineMilliseconds $PublicationDeadlineMilliseconds `
                    -Stage "${Label}_STAGED_STREAM" `
                    -PreservePrimary:$StreamPrimaryFailure
            }
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FINAL_PUBLICATION_BEFORE"
        [System.IO.File]::Move($Pending, $Final)
        $FinalMoveReturned = $true
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FINAL_PUBLICATION_AFTER"
        [void] (Assert-ExactPathAbsent -Path $Pending -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Label "${Label}_PENDING_AFTER_PUBLICATION")
        $FinalBytes = Read-BoundedDirectFile -Path $Final -MaximumBytes $MaximumRecordBytes -Label "${Label} final readback" -DeadlineMilliseconds $PublicationDeadlineMilliseconds
        if (-not (Test-ByteEquality -Left $Bytes -Right $FinalBytes)) {
            throw (New-SourceToolchainRefusal 'PUBLICATION_FINAL_READBACK' "${Label} final readback changed.")
        }
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FINAL_HASH_BEFORE"
        $FinalHash = Get-UpperSha256 -Bytes $FinalBytes -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Stage "${Label}_FINAL_HASH"
        if ($FinalHash -cne $ExpectedHash) {
            throw (New-SourceToolchainRefusal 'PUBLICATION_FINAL_HASH' "${Label} final hash changed.")
        }
        [void] (Assert-ExactPathAbsent -Path $Pending -DeadlineMilliseconds $PublicationDeadlineMilliseconds -Label "${Label}_PENDING_FINAL_REPROOF")
    }
    catch {
        $PrimaryPublicationFailure = $_.Exception
        try {
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_ADMISSION"
            $NoMutationProved = $false
            $FinalPresent = Get-ExactPathPresence -Path $Final -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_FINAL"
            $PendingPresent = Get-ExactPathPresence -Path $Pending -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_PENDING"
            if ($FinalPresent -and $PendingPresent) {
                throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_COLLISION' "${Label} final and pending are both present during recovery.")
            }
            if ($FinalPresent) {
                if (-not $FinalMoveReturned) {
                    throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_FINAL_NOT_OWNED' "${Label} final exists but the governed final move did not return.")
                }
                $RecoveryFinalBytes = Read-BoundedDirectFile -Path $Final -MaximumBytes $MaximumRecordBytes -Label "${Label} recovery final" -DeadlineMilliseconds $RecoveryDeadlineMilliseconds
                $RecoveryFinalHash = Get-UpperSha256 -Bytes $RecoveryFinalBytes -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_FINAL_HASH"
                if (
                    -not (Test-ByteEquality -Left $Bytes -Right $RecoveryFinalBytes) -or
                    $RecoveryFinalHash -cne $ExpectedHash
                ) { throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_FINAL_IDENTITY' "${Label} recovery final is not the exact staged record.") }
                Assert-SourceToolchainDeadline -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_MOVE_BEFORE"
                [System.IO.File]::Move($Final, $Pending)
                Assert-SourceToolchainDeadline -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_MOVE_AFTER"
            }
            elseif (-not $PendingPresent) {
                if (-not $PendingCreateReturned) {
                    [void] (Assert-ExactPathAbsent -Path $Final -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_UNCREATED_FINAL_ABSENCE")
                    [void] (Assert-ExactPathAbsent -Path $Pending -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_UNCREATED_PENDING_ABSENCE")
                    $NoMutationProved = $true
                }
                else {
                    throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_OBJECT_MISSING' "${Label} has neither its final nor pending object during recovery after pending creation returned.")
                }
            }
            if (-not $NoMutationProved) {
                [void] (Assert-ExactPathAbsent -Path $Final -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_FINAL_ABSENCE")
                $RecoveredPending = Assert-ExistingDirectPath -Path $Pending -Kind File -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_PENDING_PATH"
                if (-not $RecoveredPending.Equals($Pending, [System.StringComparison]::Ordinal)) {
                    throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_PENDING_PATH' "${Label} recovered pending path changed.")
                }
                $RecoveredPendingBytes = Read-BoundedDirectFile -Path $Pending -MaximumBytes $MaximumRecordBytes -Label "${Label} recovered pending" -DeadlineMilliseconds $RecoveryDeadlineMilliseconds
                $RecoveredPendingHash = Get-UpperSha256 -Bytes $RecoveredPendingBytes -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_PENDING_HASH"
                if (
                    -not (Test-ByteEquality -Left $Bytes -Right $RecoveredPendingBytes) -or
                    $RecoveredPendingHash -cne $ExpectedHash
                ) { throw (New-SourceToolchainRefusal 'PUBLICATION_RECOVERY_PENDING_IDENTITY' "${Label} recovered pending identity changed.") }
                [void] (Assert-ExactPathAbsent -Path $Final -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Label "${Label}_RECOVERY_FINAL_ABSENCE_REPROOF")
            }
            Assert-SourceToolchainDeadline -DeadlineMilliseconds $RecoveryDeadlineMilliseconds -Stage "${Label}_RECOVERY_COMPLETE"
        }
        catch {
            throw (New-SourceToolchainRefusal 'PUBLICATION_READBACK_AND_ROLLBACK_UNRESOLVED' "${Label} final readback failed and rollback was not proved: $(Get-SafeErrorText -Value $PrimaryPublicationFailure.Message) | $(Get-SafeErrorText -Value $_.Exception.Message)")
        }
        throw $PrimaryPublicationFailure
    }
    return [ordered] @{
        bytes = [int64] $FinalBytes.Length
        path = $Final
        sha256 = $FinalHash
        status = 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED'
    }
}

function Assert-ExactEnvironment {
    param([Parameter(Mandatory = $true)][string] $ExpectedTempRoot)
    $Expected = [ordered] @{
        'MRIE_HELPER_SOURCE_ACTION_ID' = $ActionId
        'MRIE_HELPER_SOURCE_ATTEMPT_COUNT' = [string] $AttemptCount
        'MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256' = [System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256')
        'MRIE_HELPER_SOURCE_MODE' = $Mode
        'MRIE_HELPER_SOURCE_PLAN_SHA256' = $PlanSha256
        'MRIE_HELPER_SOURCE_TRANSPORT_SHA256' = [System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_TRANSPORT_SHA256')
        'PATHEXT' = '.MRIE_DISABLED'
        'Path' = $ExpectedTempRoot
        'PSExecutionPolicyPreference' = 'Bypass'
        'PSModulePath' = $ExpectedTempRoot
        'SystemDrive' = 'C:'
        'SystemRoot' = 'C:\Windows'
        'TEMP' = $ExpectedTempRoot
        'TMP' = $ExpectedTempRoot
        'WINDIR' = 'C:\Windows'
    }
    $Actual = [System.Environment]::GetEnvironmentVariables([System.EnvironmentVariableTarget]::Process)
    if ($Actual.Count -gt 64) {
        throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEYSET_BOUND' 'Process environment key count exceeds the bounded diagnostic limit.')
    }
    $ExpectedNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($Key in $Expected.Keys) {
        if (-not $ExpectedNames.Add([string] $Key)) {
            throw (New-SourceToolchainRefusal 'ENVIRONMENT_EXPECTED_LOGICAL_DUPLICATE' 'Expected environment names are not unique under Windows comparison semantics.')
        }
    }
    $ActualValues = [System.Collections.Generic.Dictionary[string,string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    $Surplus = [System.Collections.Generic.List[string]]::new()
    foreach ($ActualKeyObject in $Actual.Keys) {
        if ($ActualKeyObject -isnot [string]) {
            throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEY_TYPE' 'Process environment contains a non-string key.')
        }
        $ActualKey = [string] $ActualKeyObject
        if (
            $ActualKey.Length -eq 0 -or
            $ActualKey.Length -gt 128 -or
            -not [System.Text.RegularExpressions.Regex]::IsMatch($ActualKey, '\A[A-Za-z_][A-Za-z0-9_]*\z')
        ) {
            throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEY_NAME_BOUND' 'Process environment contains an unreportable key name.')
        }
        if ($ActualValues.ContainsKey($ActualKey)) {
            throw (New-SourceToolchainRefusal 'ENVIRONMENT_ACTUAL_LOGICAL_DUPLICATE' 'Process environment names are not unique under Windows comparison semantics.')
        }
        $ActualValues.Add($ActualKey, [string] $Actual[$ActualKeyObject])
        if (-not $ExpectedNames.Contains($ActualKey)) { $Surplus.Add($ActualKey) }
    }
    $Missing = [System.Collections.Generic.List[string]]::new()
    foreach ($Key in $Expected.Keys) {
        if (-not $ActualValues.ContainsKey([string] $Key)) { $Missing.Add([string] $Key) }
    }
    if ($Missing.Count -ne 0 -or $Surplus.Count -ne 0) {
        $Missing.Sort([System.StringComparer]::OrdinalIgnoreCase)
        $Surplus.Sort([System.StringComparer]::OrdinalIgnoreCase)
        throw (New-SourceToolchainRefusal 'ENVIRONMENT_KEYSET_DRIFT' "Process environment keyset changed; missing=[$($Missing -join ',')]; surplus=[$($Surplus -join ',')].")
    }
    foreach ($Key in $Expected.Keys) {
        if (-not ([string] $ActualValues[[string] $Key]).Equals(
            [string] $Expected[$Key],
            [System.StringComparison]::Ordinal
        )) { throw (New-SourceToolchainRefusal 'ENVIRONMENT_DRIFT' "Environment member ${Key} changed.") }
    }
}

function Assert-EntryWorkDeadline {
    param([Parameter(Mandatory = $true)][string] $Stage)
    if ($Stopwatch.ElapsedMilliseconds -ge ([int64] $ModeContract.work_seconds * 1000L)) {
        throw (New-SourceToolchainRefusal 'ENTRY_WORK_DEADLINE' "The fixed entry work budget expired at ${Stage}.")
    }
}

function Wait-ExactEntryClockAcceptance {
    param(
        [Parameter(Mandatory = $true)][string] $Path,
        [Parameter(Mandatory = $true)][string] $PendingPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $MarkerIdentity,
        [Parameter(Mandatory = $true)][string] $EntryPointSha256,
        [Parameter(Mandatory = $true)][string] $TransportSourceSha256
    )
    while ($Stopwatch.ElapsedMilliseconds -lt 30000L) {
        if ([System.IO.File]::Exists($Path)) {
            $Bytes = Read-BoundedDirectFile -Path $Path -MaximumBytes $MaximumRecordBytes -Label 'entry clock acceptance' -DeadlineMilliseconds 30000L
            Assert-SourceToolchainDeadline -DeadlineMilliseconds 30000L -Stage 'ENTRY_CLOCK_ACCEPTANCE_PARSE_BEFORE'
            $Record = ConvertFrom-MrieSourceCanonicalJson -Bytes $Bytes -MaximumBytes $MaximumRecordBytes -DeadlineMilliseconds 30000L -Stage 'ENTRY_CLOCK_ACCEPTANCE_CANONICAL_JSON'
            Assert-SourceToolchainDeadline -DeadlineMilliseconds 30000L -Stage 'ENTRY_CLOCK_ACCEPTANCE_PARSE_AFTER'
            Assert-ExactDictionaryKeys -Value $Record -Expected @(
                'ack_commit_is_final_linearization', 'ack_deadline_seconds', 'action_id',
                'attempt_count', 'commit_semantics', 'entry_clock_marker_byte_count',
                'entry_clock_marker_path', 'entry_clock_marker_sha256', 'entrypoint_sha256',
                'mode', 'plan_sha256', 'schema_version',
                'staging_admission_elapsed_milliseconds', 'status', 'stopwatch_semantics',
                'transport_source_sha256'
            ) -Label 'entry clock acceptance'
            if (
                $Record.schema_version -cne 'mrie.phase3d.native_metadata_helper_source_entry_clock_accepted.v1' -or
                $Record.status -cne 'ENTRY_CLOCK_ACCEPTED' -or
                $Record.action_id -cne $ActionId -or
                $Record.attempt_count -isnot [int64] -or [int64] $Record.attempt_count -ne $AttemptCount -or
                $Record.mode -cne $Mode -or $Record.plan_sha256 -cne $PlanSha256 -or
                $Record.entrypoint_sha256 -cne $EntryPointSha256 -or
                $Record.transport_source_sha256 -cne $TransportSourceSha256 -or
                $Record.entry_clock_marker_sha256 -cne $MarkerIdentity.sha256 -or
                $Record.entry_clock_marker_path -cne $MarkerIdentity.path -or
                $Record.entry_clock_marker_byte_count -isnot [int64] -or
                [int64] $Record.entry_clock_marker_byte_count -ne [int64] $MarkerIdentity.bytes -or
                $Record.ack_commit_is_final_linearization -ne $true -or
                $Record.ack_deadline_seconds -isnot [int64] -or [int64] $Record.ack_deadline_seconds -ne 30L -or
                $Record.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
                $Record.stopwatch_semantics -cne 'TRANSPORT_MONOTONIC_FROM_IMMEDIATELY_BEFORE_SPAWN' -or
                $Record.staging_admission_elapsed_milliseconds -isnot [int64] -or
                [int64] $Record.staging_admission_elapsed_milliseconds -lt 0L -or
                [int64] $Record.staging_admission_elapsed_milliseconds -gt 30000L
            ) { throw (New-SourceToolchainRefusal 'CLOCK_ACCEPTANCE_BINDING' 'Transport clock acceptance changed.') }
            if ([System.IO.File]::Exists($PendingPath) -or [System.IO.Directory]::Exists($PendingPath)) {
                throw (New-SourceToolchainRefusal 'CLOCK_ACCEPTANCE_PENDING' 'Clock acceptance pending path remains.')
            }
            return [ordered] @{
                bytes = [int64] $Bytes.Length
                path = $Path
                sha256 = Get-UpperSha256 -Bytes $Bytes -DeadlineMilliseconds 30000L -Stage 'ENTRY_CLOCK_ACCEPTANCE_HASH'
                status = 'ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED'
            }
        }
        [System.Threading.Thread]::Sleep(25)
    }
    throw (New-SourceToolchainRefusal 'CLOCK_ACCEPTANCE_DEADLINE' 'Transport clock acceptance missed 30 seconds.')
}

function Get-StrictResultDictionary {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][string[]] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    $Dictionary = [ordered] @{}
    if ($Value -is [System.Collections.IDictionary]) {
        foreach ($Key in $Value.Keys) { $Dictionary.Add([string] $Key, $Value[$Key]) }
    }
    elseif ($null -ne $Value) {
        foreach ($Property in $Value.PSObject.Properties) {
            if ($Property.MemberType -notin @('NoteProperty', 'Property')) { continue }
            $Dictionary.Add([string] $Property.Name, $Property.Value)
        }
    }
    else { throw (New-SourceToolchainRefusal 'EXECUTOR_RESULT_NULL' "${Label} returned null.") }
    Assert-ExactDictionaryKeys -Value $Dictionary -Expected $Expected -Label $Label
    return $Dictionary
}

function Assert-ExactPayloadIdentities {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][object[]] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    $Items = @($Value)
    if ($Items.Count -ne 3 -or $Expected.Count -ne 3) {
        throw (New-SourceToolchainRefusal 'PAYLOAD_IDENTITY_COUNT' "${Label} must contain exactly three identities.")
    }
    for ($Index = 0; $Index -lt 3; $Index++) {
        $Identity = Get-StrictResultDictionary -Value $Items[$Index] -Expected @(
            'byte_count', 'name', 'sha256'
        ) -Label "${Label}[${Index}]"
        if (
            $Identity.byte_count -isnot [int64] -or
            [int64] $Identity.byte_count -ne [int64] $Expected[$Index].byte_count -or
            $Identity.name -cne [string] $Expected[$Index].name -or
            $Identity.sha256 -cne [string] $Expected[$Index].sha256
        ) { throw (New-SourceToolchainRefusal 'PAYLOAD_IDENTITY_MISMATCH' "${Label}[${Index}] changed.") }
    }
}

function Assert-ExactPublicationOutputs {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][object[]] $Expected,
        [Parameter(Mandatory = $true)][string] $Label
    )
    $Items = @($Value)
    if ($Items.Count -ne 3 -or $Expected.Count -ne 3) {
        throw (New-SourceToolchainRefusal 'PUBLICATION_OUTPUT_COUNT' "${Label} must contain exactly three output identities.")
    }
    for ($Index = 0; $Index -lt 3; $Index++) {
        $Identity = Get-StrictResultDictionary -Value $Items[$Index] -Expected @(
            'byte_count', 'name', 'path', 'sha256'
        ) -Label "${Label}[${Index}]"
        $ExpectedIdentity = Get-StrictResultDictionary -Value $Expected[$Index] -Expected @(
            'byte_count', 'name', 'path', 'sha256'
        ) -Label "expected ${Label}[${Index}]"
        if (
            $Identity.byte_count -isnot [int64] -or
            [int64] $Identity.byte_count -ne [int64] $ExpectedIdentity.byte_count -or
            $Identity.name -cne [string] $ExpectedIdentity.name -or
            $Identity.path -cne [string] $ExpectedIdentity.path -or
            $Identity.sha256 -cne [string] $ExpectedIdentity.sha256 -or
            -not (Test-ExactSha256 -Value ([string] $Identity.sha256))
        ) { throw (New-SourceToolchainRefusal 'PUBLICATION_OUTPUT_MISMATCH' "${Label}[${Index}] changed.") }
    }
}

function Read-AcceptedCanonicalEvidence {
    param(
        [AllowNull()][object] $Path,
        [AllowNull()][object] $ByteCount,
        [AllowNull()][object] $Sha256,
        [Parameter(Mandatory = $true)][string] $Label
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage "${Label}_IDENTITY_BEFORE"
    if ($Path -isnot [string] -or ([string] $Path).Length -eq 0) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_PATH' "${Label} path is missing.")
    }
    if ($ByteCount -isnot [int64] -or [int64] $ByteCount -le 0L -or [int64] $ByteCount -gt $MaximumRecordBytes) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_BYTE_COUNT' "${Label} byte count is invalid.")
    }
    if ($Sha256 -isnot [string] -or -not (Test-ExactSha256 -Value ([string] $Sha256))) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_SHA256' "${Label} SHA-256 is invalid.")
    }
    $DirectPath = Assert-ExistingDirectPath -Path ([string] $Path) -Kind File -Stage "${Label}_PATH"
    if (-not $DirectPath.Equals([string] $Path, [System.StringComparison]::Ordinal)) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_PATH_TEXT' "${Label} path is not exact canonical text.")
    }
    $Bytes = Read-BoundedDirectFile -Path $DirectPath -MaximumBytes $MaximumRecordBytes -Label $Label
    if (
        $Bytes.LongLength -ne [int64] $ByteCount -or
        (Get-UpperSha256 -Bytes $Bytes -Stage "${Label}_HASH") -cne [string] $Sha256
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_IDENTITY_DRIFT' "${Label} identity changed.") }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage "${Label}_PARSE_BEFORE"
    $Record = ConvertFrom-MrieSourceCanonicalJson -Bytes $Bytes -MaximumBytes $MaximumRecordBytes -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage "${Label}_CANONICAL_JSON"
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage "${Label}_PARSE_AFTER"
    if ($Record -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_OBJECT' "${Label} is not a canonical JSON object.")
    }
    return [ordered] @{
        byte_count = [int64] $Bytes.LongLength
        path = $DirectPath
        record = $Record
        sha256 = [string] $Sha256
    }
}

function Assert-ExactPublishedIdentity {
    param(
        [AllowNull()][object] $Value,
        [Parameter(Mandatory = $true)][string] $Label,
        [string] $ExpectedStatus = ''
    )
    $ExpectedKeys = @('bytes', 'path', 'sha256')
    if ($ExpectedStatus.Length -gt 0) { $ExpectedKeys += 'status' }
    $Identity = Get-StrictResultDictionary -Value $Value -Expected $ExpectedKeys -Label $Label
    if (
        $Identity.bytes -isnot [int64] -or [int64] $Identity.bytes -le 0L -or
        $Identity.path -isnot [string] -or ([string] $Identity.path).Length -eq 0 -or
        $Identity.sha256 -isnot [string] -or -not (Test-ExactSha256 -Value ([string] $Identity.sha256)) -or
        ($ExpectedStatus.Length -gt 0 -and $Identity.status -cne $ExpectedStatus)
    ) { throw (New-SourceToolchainRefusal 'PUBLISHED_IDENTITY_INVALID' "${Label} is invalid.") }
    return $Identity
}

function Assert-AcceptedVerificationRecord {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Record,
        [Parameter(Mandatory = $true)][object[]] $PayloadIdentities,
        [Parameter(Mandatory = $true)][string] $SourcePath,
        [Parameter(Mandatory = $true)][int64] $SourceByteCount,
        [Parameter(Mandatory = $true)][string] $SourceSha256
    )
    Assert-ExactDictionaryKeys -Value $Record -Expected @(
        'action_id', 'assurance_disclosures', 'attempt_count', 'contract_sha256',
        'expected_refusal', 'mode', 'payload_identities', 'rule98_summary', 'schema',
        'source_envelope_byte_count', 'source_envelope_path', 'source_envelope_sha256', 'status'
    ) -Label 'accepted verification result'
    if (
        $Record.schema -cne 'mrie.phase3d.native_metadata_helper_raw_verification_result.v1' -or
        $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
        $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
        $Record.expected_refusal -ne $false -or
        $Record.action_id -isnot [string] -or [string] $Record.action_id -cnotmatch '^[0-9a-f]{32}$' -or
        $Record.attempt_count -isnot [int64] -or [int64] $Record.attempt_count -lt 1L -or
        [int64] $Record.attempt_count -gt 999999L -or
        $Record.contract_sha256 -isnot [string] -or -not (Test-ExactSha256 -Value ([string] $Record.contract_sha256)) -or
        $Record.source_envelope_path -cne $SourcePath -or
        $Record.source_envelope_byte_count -isnot [int64] -or
        [int64] $Record.source_envelope_byte_count -ne $SourceByteCount -or
        $Record.source_envelope_sha256 -cne $SourceSha256 -or
        $Record.assurance_disclosures -isnot [System.Collections.IDictionary] -or
        $Record.rule98_summary -isnot [System.Collections.IDictionary]
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_VERIFICATION_BINDING' 'Accepted verification result changed.') }
    Assert-ExactPayloadIdentities -Value $Record.payload_identities -Expected $PayloadIdentities -Label 'accepted verification payload_identities'
}

function Assert-AcceptedEntryTerminalRecord {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Record,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $VerificationIdentity,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $EntryIdentity,
        [Parameter(Mandatory = $true)][object[]] $PayloadIdentities
    )
    Assert-ExactDictionaryKeys -Value $Record -Expected @(
        'action_id', 'attempt_count', 'candidate_disposition', 'completed_at_utc', 'disclosures',
        'elapsed_milliseconds', 'entry_clock_acceptance', 'entry_clock_marker', 'entrypoint_sha256',
        'executor_result', 'executor_source_identities', 'mode', 'plan_sha256', 'schema_version',
        'status', 'terminal_commit', 'transport_source_sha256', 'work_deadline_seconds'
    ) -Label 'accepted entry terminal'
    if (
        $Record.schema_version -cne 'mrie.phase3d.native_metadata_helper_source_entry_terminal.v1' -or
        $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
        $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
        $Record.action_id -cne [string] $VerificationIdentity.record.action_id -or
        $Record.attempt_count -isnot [int64] -or
        [int64] $Record.attempt_count -ne [int64] $VerificationIdentity.record.attempt_count -or
        $Record.candidate_disposition -cne 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED' -or
        $Record.completed_at_utc -isnot [string] -or ([string] $Record.completed_at_utc).Length -eq 0 -or
        $Record.disclosures -isnot [System.Collections.IDictionary] -or
        $Record.elapsed_milliseconds -isnot [int64] -or [int64] $Record.elapsed_milliseconds -lt 0L -or
        [int64] $Record.elapsed_milliseconds -gt 2100000L -or
        $Record.work_deadline_seconds -isnot [int64] -or [int64] $Record.work_deadline_seconds -ne 1800L -or
        -not (Test-ExactSha256 -Value ([string] $Record.entrypoint_sha256)) -or
        -not (Test-ExactSha256 -Value ([string] $Record.plan_sha256)) -or
        -not (Test-ExactSha256 -Value ([string] $Record.transport_source_sha256))
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_ENTRY_TERMINAL_BINDING' 'Accepted entry terminal changed.') }

    $ExecutorResultRecord = Get-StrictResultDictionary -Value $Record.executor_result -Expected @(
        'expected_refusal', 'payload_identities', 'result_byte_count', 'result_path', 'result_sha256', 'status'
    ) -Label 'accepted entry executor_result'
    if (
        $ExecutorResultRecord.expected_refusal -ne $false -or
        $ExecutorResultRecord.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
        $ExecutorResultRecord.result_byte_count -isnot [int64] -or
        [int64] $ExecutorResultRecord.result_byte_count -ne [int64] $VerificationIdentity.byte_count -or
        $ExecutorResultRecord.result_path -cne [string] $VerificationIdentity.path -or
        $ExecutorResultRecord.result_sha256 -cne [string] $VerificationIdentity.sha256
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_ENTRY_EXECUTOR_RESULT' 'Accepted entry executor result does not bind the verification result.') }
    Assert-ExactPayloadIdentities -Value $ExecutorResultRecord.payload_identities -Expected $PayloadIdentities -Label 'accepted entry executor payload_identities'

    $ExecutorSources = @($Record.executor_source_identities)
    if ($ExecutorSources.Count -ne 1) {
        throw (New-SourceToolchainRefusal 'ACCEPTED_ENTRY_EXECUTOR_SOURCES' 'Raw accepted entry terminal must bind exactly one verifier source.')
    }
    $ExecutorSource = Get-StrictResultDictionary -Value $ExecutorSources[0] -Expected @(
        'byte_count', 'path', 'role', 'sha256'
    ) -Label 'accepted entry verifier source'
    if (
        $ExecutorSource.byte_count -isnot [int64] -or [int64] $ExecutorSource.byte_count -le 0L -or
        $ExecutorSource.role -cne 'raw verifier' -or
        $ExecutorSource.path -isnot [string] -or ([string] $ExecutorSource.path).Length -eq 0 -or
        $ExecutorSource.sha256 -isnot [string] -or -not (Test-ExactSha256 -Value ([string] $ExecutorSource.sha256))
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_ENTRY_EXECUTOR_SOURCE' 'Accepted entry verifier source identity is invalid.') }

    [void] (Assert-ExactPublishedIdentity -Value $Record.entry_clock_marker -Label 'accepted entry clock marker' -ExpectedStatus 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED')
    [void] (Assert-ExactPublishedIdentity -Value $Record.entry_clock_acceptance -Label 'accepted entry clock acceptance' -ExpectedStatus 'ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED')
    $Commit = Get-StrictResultDictionary -Value $Record.terminal_commit -Expected @(
        'commit_semantics', 'final_path', 'pending_path', 'synchronous_operation_preemption',
        'terminal_commit_is_final_linearization'
    ) -Label 'accepted entry terminal commit'
    if (
        $Commit.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
        $Commit.final_path -cne [string] $EntryIdentity.path -or
        $Commit.pending_path -cne ([string] $EntryIdentity.path + '.pending') -or
        $Commit.synchronous_operation_preemption -ne $false -or
        $Commit.terminal_commit_is_final_linearization -ne $false
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_ENTRY_COMMIT' 'Accepted entry terminal commit semantics changed.') }
}

function Assert-AcceptedTransportTerminalRecord {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Record,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $EntryRecord,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $EntryIdentity,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $TransportIdentity
    )
    Assert-ExactDictionaryKeys -Value $Record -Expected @(
        'action_id', 'assurance', 'attempt_count', 'candidate_disposition', 'capture',
        'completed_at_utc', 'deadlines', 'disclosures', 'entry_clock_acceptance',
        'entry_clock_marker', 'entry_clock_error', 'entry_clock_consumption_exact',
        'entry_terminal_error', 'entry_terminal_identity', 'entrypoint_final_read_error',
        'entrypoint_sha256_after', 'entrypoint_sha256_before', 'host', 'mode',
        'plan_final_read_error', 'plan_sha256_after', 'plan_sha256_before', 'schema_version',
        'status', 'transport_source_final_read_error', 'transport_source_sha256_after',
        'transport_source_sha256_before', 'transport_terminal_commit'
    ) -Label 'accepted transport terminal'
    if (
        $Record.schema_version -cne 'mrie.phase3d.native_metadata_helper_source_transport_terminal.v1' -or
        $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
        $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
        $Record.action_id -cne [string] $EntryRecord.action_id -or
        $Record.attempt_count -isnot [int64] -or [int64] $Record.attempt_count -ne [int64] $EntryRecord.attempt_count -or
        $Record.candidate_disposition -cne 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED' -or
        $Record.completed_at_utc -isnot [string] -or ([string] $Record.completed_at_utc).Length -eq 0 -or
        $Record.entry_clock_error -ne $null -or $Record.entry_terminal_error -ne $null -or
        $Record.entrypoint_final_read_error -ne $null -or $Record.plan_final_read_error -ne $null -or
        $Record.transport_source_final_read_error -ne $null -or
        $Record.entry_clock_consumption_exact -ne $true -or
        $Record.entrypoint_sha256_before -cne [string] $EntryRecord.entrypoint_sha256 -or
        $Record.entrypoint_sha256_after -cne [string] $EntryRecord.entrypoint_sha256 -or
        $Record.plan_sha256_before -cne [string] $EntryRecord.plan_sha256 -or
        $Record.plan_sha256_after -cne [string] $EntryRecord.plan_sha256 -or
        $Record.transport_source_sha256_before -cne [string] $EntryRecord.transport_source_sha256 -or
        $Record.transport_source_sha256_after -cne [string] $EntryRecord.transport_source_sha256 -or
        $Record.assurance -isnot [System.Collections.IDictionary] -or
        $Record.disclosures -isnot [System.Collections.IDictionary]
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_BINDING' 'Accepted transport terminal changed.') }

    $EntryTerminalIdentity = Get-StrictResultDictionary -Value $Record.entry_terminal_identity -Expected @(
        'byte_count', 'path', 'sha256'
    ) -Label 'accepted transport entry terminal identity'
    if (
        $EntryTerminalIdentity.byte_count -isnot [int64] -or
        [int64] $EntryTerminalIdentity.byte_count -ne [int64] $EntryIdentity.byte_count -or
        $EntryTerminalIdentity.path -cne [string] $EntryIdentity.path -or
        $EntryTerminalIdentity.sha256 -cne [string] $EntryIdentity.sha256
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_ENTRY_IDENTITY' 'Accepted transport terminal does not bind the accepted entry terminal.') }

    $TransportClockMarker = Get-StrictResultDictionary -Value $Record.entry_clock_marker -Expected @(
        'bytes', 'path', 'sha256'
    ) -Label 'accepted transport clock marker'
    $EntryClockMarker = Get-StrictResultDictionary -Value $EntryRecord.entry_clock_marker -Expected @(
        'bytes', 'path', 'sha256', 'status'
    ) -Label 'accepted entry clock marker cross-binding'
    $TransportClockAcceptance = Get-StrictResultDictionary -Value $Record.entry_clock_acceptance -Expected @(
        'byte_count', 'path', 'sha256'
    ) -Label 'accepted transport clock acceptance'
    $EntryClockAcceptance = Get-StrictResultDictionary -Value $EntryRecord.entry_clock_acceptance -Expected @(
        'bytes', 'path', 'sha256', 'status'
    ) -Label 'accepted entry clock acceptance cross-binding'
    if (
        $TransportClockMarker.bytes -isnot [int64] -or
        [int64] $TransportClockMarker.bytes -ne [int64] $EntryClockMarker.bytes -or
        $TransportClockMarker.path -cne [string] $EntryClockMarker.path -or
        $TransportClockMarker.sha256 -cne [string] $EntryClockMarker.sha256 -or
        $TransportClockAcceptance.byte_count -isnot [int64] -or
        [int64] $TransportClockAcceptance.byte_count -ne [int64] $EntryClockAcceptance.bytes -or
        $TransportClockAcceptance.path -cne [string] $EntryClockAcceptance.path -or
        $TransportClockAcceptance.sha256 -cne [string] $EntryClockAcceptance.sha256
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_CLOCK_BINDING' 'Accepted transport clock evidence does not bind accepted entry clock evidence.') }

    $HostRecord = Get-StrictResultDictionary -Value $Record.host -Expected @(
        'absolute_path', 'exit_code', 'observed_termination', 'termination_requested', 'signal', 'spawn_error'
    ) -Label 'accepted transport host'
    if (
        $HostRecord.absolute_path -cne 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -or
        $HostRecord.exit_code -isnot [int64] -or [int64] $HostRecord.exit_code -ne 0L -or
        $HostRecord.observed_termination -ne $true -or $HostRecord.termination_requested -ne $false -or
        $HostRecord.signal -ne $null -or $HostRecord.spawn_error -ne $null
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_HOST' 'Accepted transport host outcome changed.') }

    $CaptureRecord = Get-StrictResultDictionary -Value $Record.capture -Expected @(
        'capture_error', 'stderr_byte_count', 'stderr_final_read_error', 'stderr_overflow',
        'stderr_sha256', 'stdout_byte_count', 'stdout_final_read_error', 'stdout_overflow', 'stdout_sha256'
    ) -Label 'accepted transport capture'
    if (
        $CaptureRecord.capture_error -ne $null -or $CaptureRecord.stderr_final_read_error -ne $null -or
        $CaptureRecord.stdout_final_read_error -ne $null -or $CaptureRecord.stderr_overflow -ne $false -or
        $CaptureRecord.stdout_overflow -ne $false -or
        $CaptureRecord.stderr_byte_count -isnot [int64] -or [int64] $CaptureRecord.stderr_byte_count -lt 0L -or
        $CaptureRecord.stdout_byte_count -isnot [int64] -or [int64] $CaptureRecord.stdout_byte_count -lt 0L -or
        -not (Test-ExactSha256 -Value ([string] $CaptureRecord.stderr_sha256)) -or
        -not (Test-ExactSha256 -Value ([string] $CaptureRecord.stdout_sha256))
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_CAPTURE' 'Accepted transport capture changed.') }

    $Deadlines = Get-StrictResultDictionary -Value $Record.deadlines -Expected @(
        'entry_clock_acceptance_seconds', 'entry_clock_marker_seconds', 'finalization_reserve_seconds',
        'outer_hard_seconds', 'outer_hard_expired_at_terminal', 'prespawn_seconds',
        'termination_observation_seconds', 'work_seconds'
    ) -Label 'accepted transport deadlines'
    if (
        $Deadlines.entry_clock_acceptance_seconds -isnot [int64] -or [int64] $Deadlines.entry_clock_acceptance_seconds -ne 30L -or
        $Deadlines.entry_clock_marker_seconds -isnot [int64] -or [int64] $Deadlines.entry_clock_marker_seconds -ne 30L -or
        $Deadlines.finalization_reserve_seconds -isnot [int64] -or [int64] $Deadlines.finalization_reserve_seconds -ne 300L -or
        $Deadlines.outer_hard_seconds -isnot [int64] -or [int64] $Deadlines.outer_hard_seconds -ne 2400L -or
        $Deadlines.outer_hard_expired_at_terminal -ne $false -or
        $Deadlines.prespawn_seconds -isnot [int64] -or [int64] $Deadlines.prespawn_seconds -ne 300L -or
        $Deadlines.termination_observation_seconds -isnot [int64] -or [int64] $Deadlines.termination_observation_seconds -ne 30L -or
        $Deadlines.work_seconds -isnot [int64] -or [int64] $Deadlines.work_seconds -ne 1800L
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_DEADLINES' 'Accepted transport deadline evidence changed.') }

    $Commit = Get-StrictResultDictionary -Value $Record.transport_terminal_commit -Expected @(
        'commit_semantics', 'final_path', 'pending_path', 'synchronous_operation_preemption',
        'terminal_commit_is_final_linearization'
    ) -Label 'accepted transport terminal commit'
    if (
        $Commit.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
        $Commit.final_path -cne [string] $TransportIdentity.path -or
        $Commit.pending_path -cne ([string] $TransportIdentity.path + '.pending') -or
        $Commit.synchronous_operation_preemption -ne $false -or
        $Commit.terminal_commit_is_final_linearization -ne $true
    ) { throw (New-SourceToolchainRefusal 'ACCEPTED_TRANSPORT_COMMIT' 'Accepted transport terminal commit semantics changed.') }
}

function Assert-ExecutorCommandContract {
    param(
        [Parameter(Mandatory = $true)][string] $Name,
        [Parameter(Mandatory = $true)][string[]] $Parameters
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'EXECUTOR_FUNCTION_LOOKUP_BEFORE'
    $Command = $ExecutionContext.SessionState.InvokeCommand.GetCommand(
        $Name,
        [System.Management.Automation.CommandTypes]::Function
    )
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'EXECUTOR_FUNCTION_LOOKUP_AFTER'
    if ($null -eq $Command) {
        throw (New-SourceToolchainRefusal 'EXECUTOR_FUNCTION_CONTRACT' "${Name} is not an exact local function.")
    }
    $CommonParameters = @(
        'Debug', 'ErrorAction', 'ErrorVariable', 'InformationAction',
        'InformationVariable', 'OutBuffer', 'OutVariable', 'PipelineVariable',
        'Verbose', 'WarningAction', 'WarningVariable'
    )
    $AllowedSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($Parameter in $Parameters) {
        [void] $AllowedSet.Add($Parameter)
    }
    foreach ($Parameter in $CommonParameters) { [void] $AllowedSet.Add($Parameter) }
    foreach ($Parameter in $Parameters) {
        if (-not $Command.Parameters.ContainsKey($Parameter)) {
            throw (New-SourceToolchainRefusal 'EXECUTOR_FUNCTION_CONTRACT' "${Name} omitted parameter ${Parameter}.")
        }
    }
    foreach ($Parameter in $Command.Parameters.Keys) {
        if (-not $AllowedSet.Contains([string] $Parameter)) {
            throw (New-SourceToolchainRefusal 'EXECUTOR_FUNCTION_CONTRACT' "${Name} exposed surplus parameter ${Parameter}.")
        }
    }
}

function Test-RawContractSha256 {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary] $Record,
        [Parameter(Mandatory = $true)][ValidateSet('RAW', 'PUBLICATION')][string] $Kind,
        [Parameter(Mandatory = $true)][string] $Mode,
        [Parameter(Mandatory = $true)][string] $Status,
        [Parameter(Mandatory = $true)][bool] $Refusal
    )
    $InertExpectedNonPeSentinelExact = (
        $Kind -ceq 'RAW' -and
        $Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL' -and
        $Status -ceq 'EXPECTED_NON_PE_REFUSAL' -and
        $Refusal -eq $true -and
        $Record.mode -ceq 'INERT_TOOLCHAIN_REHEARSAL' -and
        $Record.status -ceq 'EXPECTED_NON_PE_REFUSAL' -and
        $Record.expected_refusal -is [bool] -and
        $Record.expected_refusal -eq $true -and
        $Record.contract_sha256 -is [string] -and
        ([string] $Record.contract_sha256) -ceq 'NOT_APPLICABLE_INERT_EXPECTED_NON_PE'
    )
    if ($InertExpectedNonPeSentinelExact) { return $true }
    $RawStaticCandidateExact = (
        $Kind -ceq 'RAW' -and
        $Mode -ceq 'RAW_STATIC_VERIFICATION' -and
        $Status -ceq 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -and
        $Refusal -eq $false -and
        $Record.mode -ceq 'RAW_STATIC_VERIFICATION' -and
        $Record.status -ceq 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -and
        $Record.expected_refusal -is [bool] -and
        $Record.expected_refusal -eq $false
    )
    return (
        $RawStaticCandidateExact -and
        $Record.contract_sha256 -is [string] -and
        $Record.contract_sha256.Length -eq 64 -and
        (Test-ExactSha256 -Value ([string] $Record.contract_sha256))
    )
}

$PretrustExpectedTempRoot = [System.IO.Path]::Combine(
    $NamespaceRoot,
    'actions',
    $ModeContract.slug,
    $ActionId,
    ('attempt-{0:D6}' -f $AttemptCount),
    'temp'
)
$PretrustNormalizedEnvironment = [ordered] @{
    'PATHEXT' = '.MRIE_DISABLED'
    'Path' = $PretrustExpectedTempRoot
    'PSModulePath' = $PretrustExpectedTempRoot
}
foreach ($PretrustNormalizedEnvironmentName in $PretrustNormalizedEnvironment.Keys) {
    [System.Environment]::SetEnvironmentVariable(
        [string] $PretrustNormalizedEnvironmentName,
        [string] $PretrustNormalizedEnvironment[$PretrustNormalizedEnvironmentName],
        [System.EnvironmentVariableTarget]::Process
    )
}
Assert-ExactEnvironment -ExpectedTempRoot $PretrustExpectedTempRoot

$EntryTerminalPath = $null
$EntryTerminalPendingPath = $null
$EntryTerminalPublished = $false
$EntryClockMarkerIdentity = $null
$EntryClockAcceptanceIdentity = $null
$ExecutorResult = $null
$VerifierLease = $null
$PublisherLease = $null
$ExitCode = 1

try {
    $Root = Assert-ExistingDirectPath -Path $ProjectRoot -Kind Directory -AllowRoot
    $ExpectedEntryPath = [System.IO.Path]::Combine(
        $Root,
        'scripts',
        'phase3d_cpython_native_metadata_helper_source_entry.ps1'
    )
    $ObservedEntryPath = Assert-ExistingDirectPath -Path $PSCommandPath -Kind File
    if (-not $ObservedEntryPath.Equals($ExpectedEntryPath, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-SourceToolchainRefusal 'ENTRYPOINT_PATH_DRIFT' 'Public entry-point path changed.')
    }
    $EntryBytes = Read-BoundedDirectFile -Path $ObservedEntryPath -MaximumBytes $MaximumScriptBytes -Label 'entry point'
    $EntryPointSha256 = Get-UpperSha256 -Bytes $EntryBytes
    $ExpectedEntryPointSha256 = [System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_ENTRYPOINT_SHA256')
    $TransportSourceSha256 = [System.Environment]::GetEnvironmentVariable('MRIE_HELPER_SOURCE_TRANSPORT_SHA256')
    if (
        -not (Test-ExactSha256 -Value $ExpectedEntryPointSha256) -or
        -not (Test-ExactSha256 -Value $TransportSourceSha256) -or
        $EntryPointSha256 -cne $ExpectedEntryPointSha256
    ) { throw (New-SourceToolchainRefusal 'ENTRYPOINT_IDENTITY_BINDING' 'Entry/transport identity binding changed.') }
    if (
        -not [System.Environment]::CurrentDirectory.Equals($Root, [System.StringComparison]::OrdinalIgnoreCase) -or
        -not $PWD.ProviderPath.Equals($Root, [System.StringComparison]::OrdinalIgnoreCase)
    ) { throw (New-SourceToolchainRefusal 'WORKING_DIRECTORY_DRIFT' 'Working directory is not the project root.') }

    $AttemptName = 'attempt-{0:D6}' -f $AttemptCount
    $PlanPath = [System.IO.Path]::Combine(
        $NamespaceRoot, 'plans', $ModeContract.slug, $ActionId, $AttemptName, 'plan.json'
    )
    $ActionRoot = [System.IO.Path]::Combine(
        $NamespaceRoot, 'actions', $ModeContract.slug, $ActionId, $AttemptName
    )
    $WorkRoot = [System.IO.Path]::Combine($ActionRoot, 'work')
    $TempRoot = [System.IO.Path]::Combine($ActionRoot, 'temp')
    if (-not $TempRoot.Equals($PretrustExpectedTempRoot, [System.StringComparison]::Ordinal)) {
        throw (New-SourceToolchainRefusal 'ENVIRONMENT_TEMP_ROOT_BINDING' 'Pretrust environment temp-root binding changed.')
    }
    $CaptureRoot = [System.IO.Path]::Combine($ActionRoot, 'capture')
    $EvidenceRoot = [System.IO.Path]::Combine($ActionRoot, 'evidence')
    $DisposableRoot = ''
    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        $DisposableRoot = [System.IO.Path]::Combine($ActionRoot, 'disposable')
    }
    foreach ($Directory in @($ActionRoot, $WorkRoot, $TempRoot, $CaptureRoot, $EvidenceRoot)) {
        [void] (Assert-ExistingDirectPath -Path $Directory -Kind Directory)
    }
    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        [void] (Assert-ExistingDirectPath -Path $DisposableRoot -Kind Directory)
    }
    $PlanBytesBeforeClock = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'action plan before clock handshake'
    if ((Get-UpperSha256 -Bytes $PlanBytesBeforeClock) -cne $PlanSha256) {
        throw (New-SourceToolchainRefusal 'PLAN_IDENTITY_DRIFT' 'Action-plan SHA-256 changed before the clock handshake.')
    }
    Assert-SourceToolchainDeadline -DeadlineMilliseconds 30000L -Stage 'PLAN_BEFORE_CLOCK_PARSE_BEFORE'
    $PlanBeforeClock = ConvertFrom-MrieSourceCanonicalJson `
        -Bytes $PlanBytesBeforeClock `
        -MaximumBytes $MaximumPlanBytes `
        -DeadlineMilliseconds 30000L
    Assert-SourceToolchainDeadline -DeadlineMilliseconds 30000L -Stage 'PLAN_BEFORE_CLOCK_PARSE_AFTER'
    if ($PlanBeforeClock -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'PLAN_OBJECT_REQUIRED' 'Action plan is not an object.')
    }
    if (
        $PlanBeforeClock.schema_version -cne $ModeContract.schema -or
        $PlanBeforeClock.mode -cne $Mode -or
        $PlanBeforeClock.action_id -cne $ActionId -or
        $PlanBeforeClock.attempt_count -isnot [int64] -or
        [int64] $PlanBeforeClock.attempt_count -ne $AttemptCount
    ) { throw (New-SourceToolchainRefusal 'PLAN_BINDING_MISMATCH' 'Pre-clock action-plan binding changed.') }

    $ExpectedStdoutCapturePath = [System.IO.Path]::Combine($CaptureRoot, 'stdout.bin')
    $ExpectedStderrCapturePath = [System.IO.Path]::Combine($CaptureRoot, 'stderr.bin')
    $ExpectedClockStartedPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-started.json')
    $ExpectedClockStartedPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-started.json.pending')
    $ExpectedClockAcceptancePath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-accepted.json')
    $ExpectedClockAcceptancePendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-clock-accepted.json.pending')
    $ExpectedEntryTerminalPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-terminal.json')
    $ExpectedEntryTerminalPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-terminal.json.pending')
    $ExpectedTransportTerminalPath = [System.IO.Path]::Combine($EvidenceRoot, 'transport-terminal.json')
    $ExpectedTransportTerminalPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'transport-terminal.json.pending')
    foreach ($BoundPath in @(
        [ordered] @{ label = 'stdout_capture_path'; observed = $PlanBeforeClock.stdout_capture_path; expected = $ExpectedStdoutCapturePath },
        [ordered] @{ label = 'stderr_capture_path'; observed = $PlanBeforeClock.stderr_capture_path; expected = $ExpectedStderrCapturePath },
        [ordered] @{ label = 'clock_started_path'; observed = $PlanBeforeClock.clock_started_path; expected = $ExpectedClockStartedPath },
        [ordered] @{ label = 'clock_started_pending_path'; observed = $PlanBeforeClock.clock_started_pending_path; expected = $ExpectedClockStartedPendingPath },
        [ordered] @{ label = 'clock_acceptance_path'; observed = $PlanBeforeClock.clock_acceptance_path; expected = $ExpectedClockAcceptancePath },
        [ordered] @{ label = 'clock_acceptance_pending_path'; observed = $PlanBeforeClock.clock_acceptance_pending_path; expected = $ExpectedClockAcceptancePendingPath },
        [ordered] @{ label = 'entry_terminal_path'; observed = $PlanBeforeClock.entry_terminal_path; expected = $ExpectedEntryTerminalPath },
        [ordered] @{ label = 'entry_terminal_pending_path'; observed = $PlanBeforeClock.entry_terminal_pending_path; expected = $ExpectedEntryTerminalPendingPath },
        [ordered] @{ label = 'transport_terminal_path'; observed = $PlanBeforeClock.transport_terminal_path; expected = $ExpectedTransportTerminalPath },
        [ordered] @{ label = 'transport_terminal_pending_path'; observed = $PlanBeforeClock.transport_terminal_pending_path; expected = $ExpectedTransportTerminalPendingPath }
    )) {
        Assert-ExactPathValue -Value $BoundPath.observed -Expected $BoundPath.expected -Label $BoundPath.label
    }
    $ExpectedRawResultPathBeforeClock = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json')
    $ExpectedRawResultPendingPathBeforeClock = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json.pending')
    $ExpectedPublicationManifestPathBeforeClock = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json')
    $ExpectedPublicationManifestPendingPathBeforeClock = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json.pending')
    if ($Mode -ne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
        Assert-ExactPathValue -Value $PlanBeforeClock.raw_verification_result_path -Expected $ExpectedRawResultPathBeforeClock -Label 'raw_verification_result_path'
        Assert-ExactPathValue -Value $PlanBeforeClock.raw_verification_result_pending_path -Expected $ExpectedRawResultPendingPathBeforeClock -Label 'raw_verification_result_pending_path'
    }
    if ($Mode -ne 'RAW_STATIC_VERIFICATION') {
        Assert-ExactPathValue -Value $PlanBeforeClock.publication_manifest_path -Expected $ExpectedPublicationManifestPathBeforeClock -Label 'publication_manifest_path'
        Assert-ExactPathValue -Value $PlanBeforeClock.publication_manifest_pending_path -Expected $ExpectedPublicationManifestPendingPathBeforeClock -Label 'publication_manifest_pending_path'
    }

    $ClockStartedPath = [string] $PlanBeforeClock.clock_started_path
    $ClockStartedPendingPath = [string] $PlanBeforeClock.clock_started_pending_path
    $ClockAcceptancePath = [string] $PlanBeforeClock.clock_acceptance_path
    $ClockAcceptancePendingPath = [string] $PlanBeforeClock.clock_acceptance_pending_path
    $EntryTerminalPath = [string] $PlanBeforeClock.entry_terminal_path
    $EntryTerminalPendingPath = [string] $PlanBeforeClock.entry_terminal_pending_path
    if ($Stopwatch.ElapsedMilliseconds -ge 30000L) {
        throw (New-SourceToolchainRefusal 'CLOCK_MARKER_DEADLINE' 'Entry clock marker missed 30 seconds.')
    }
    $ClockMarker = [ordered] @{
        action_id = $ActionId
        attempt_count = [int64] $AttemptCount
        entrypoint_sha256 = $EntryPointSha256
        mode = $Mode
        plan_sha256 = $PlanSha256
        schema_version = 'mrie.phase3d.native_metadata_helper_source_entry_clock_started.v1'
        status = 'ENTRY_CLOCK_STARTED'
        stopwatch_elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
        stopwatch_semantics = 'STOPWATCH_STARTED_BEFORE_MARKER_PUBLICATION'
    }
    $EntryClockMarkerIdentity = Write-StagedAtomicCreateOnceRecord `
        -PendingPath $ClockStartedPendingPath `
        -FinalPath $ClockStartedPath `
        -Record $ClockMarker `
        -PublicationDeadlineMilliseconds 25000L `
        -RecoveryDeadlineMilliseconds 30000L `
        -Label 'entry clock-start marker'
    $EntryClockAcceptanceIdentity = Wait-ExactEntryClockAcceptance `
        -Path $ClockAcceptancePath `
        -PendingPath $ClockAcceptancePendingPath `
        -MarkerIdentity $EntryClockMarkerIdentity `
        -EntryPointSha256 $EntryPointSha256 `
        -TransportSourceSha256 $TransportSourceSha256
    Assert-EntryWorkDeadline -Stage 'after clock handshake'

    $PlanBytes = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'action plan'
    if (
        (Get-UpperSha256 -Bytes $PlanBytes) -cne $PlanSha256 -or
        -not (Test-ByteEquality -Left $PlanBytesBeforeClock -Right $PlanBytes)
    ) {
        throw (New-SourceToolchainRefusal 'PLAN_IDENTITY_DRIFT' 'Action-plan SHA-256 changed.')
    }
    $PlanParseDeadlineMilliseconds = [int64] $ModeContract.work_seconds * 1000L
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PlanParseDeadlineMilliseconds -Stage 'PLAN_PARSE_BEFORE'
    $Plan = ConvertFrom-MrieSourceCanonicalJson `
        -Bytes $PlanBytes `
        -MaximumBytes $MaximumPlanBytes `
        -DeadlineMilliseconds $PlanParseDeadlineMilliseconds
    Assert-SourceToolchainDeadline -DeadlineMilliseconds $PlanParseDeadlineMilliseconds -Stage 'PLAN_PARSE_AFTER'
    if ($Plan -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'PLAN_OBJECT_REQUIRED' 'Action plan is not an object.')
    }

    $CommonKeys = @(
        'action_id', 'action_root', 'assurance_acknowledgements', 'attempt_count', 'bounds',
        'capture_root', 'clock_acceptance_deadline_seconds', 'clock_acceptance_path',
        'clock_acceptance_pending_path', 'clock_marker_deadline_seconds',
        'clock_started_path', 'clock_started_pending_path', 'disposable_root',
        'entry_terminal_path', 'entry_terminal_pending_path', 'entrypoint_byte_count',
        'entrypoint_path', 'entrypoint_sha256',
        'evidence_root', 'expected_outcome', 'finalization_reserve_seconds', 'mode',
        'outer_hard_deadline_seconds', 'plan_path', 'prespawn_deadline_seconds', 'project_root',
        'publisher_byte_count', 'publisher_path', 'publisher_sha256', 'schema_version',
        'source_envelope_byte_count', 'source_envelope_path', 'source_envelope_sha256',
        'stderr_capture_path', 'stdout_capture_path', 'temp_root',
        'termination_observation_seconds', 'transport_byte_count', 'transport_path',
        'transport_sha256', 'transport_terminal_path', 'transport_terminal_pending_path',
        'verifier_byte_count', 'verifier_path', 'verifier_sha256', 'work_deadline_seconds',
        'work_root'
    )
    $ModeKeys = switch ($Mode) {
        'INERT_TOOLCHAIN_REHEARSAL' {
            @(
                'disposable_binary_output_path', 'disposable_provenance_output_path',
                'disposable_source_output_path', 'expected_raw_verifier_status',
                'publication_manifest_path', 'publication_manifest_pending_path',
                'raw_verification_result_path', 'raw_verification_result_pending_path'
            )
            break
        }
        'RAW_STATIC_VERIFICATION' {
            @(
                'helper_contract', 'raw_verification_result_path',
                'raw_verification_result_pending_path', 'source_review_byte_count',
                'source_review_path', 'source_review_sha256'
            )
            break
        }
        'CANONICAL_BYTE_IDENTICAL_PUBLICATION' {
            @(
                'accepted_entry_terminal_byte_count', 'accepted_entry_terminal_path',
                'accepted_entry_terminal_sha256',
                'accepted_helper_input_evidence_byte_count',
                'accepted_helper_input_evidence_path', 'accepted_helper_input_evidence_sha256',
                'accepted_transport_terminal_byte_count', 'accepted_transport_terminal_path',
                'accepted_transport_terminal_sha256',
                'accepted_helper_input_status', 'accepted_verification_result_byte_count',
                'accepted_verification_result_path', 'accepted_verification_result_sha256',
                'binary_payload_byte_count', 'binary_payload_sha256',
                'output_binary_byte_count', 'output_binary_path', 'output_binary_sha256',
                'output_provenance_byte_count', 'output_provenance_path',
                'output_provenance_sha256', 'output_source_byte_count', 'output_source_path',
                'output_source_sha256', 'provenance_payload_byte_count',
                'provenance_payload_sha256', 'source_payload_byte_count',
                'source_payload_sha256',
                'publication_manifest_path', 'publication_manifest_pending_path'
            )
            break
        }
    }
    Assert-ExactDictionaryKeys -Value $Plan -Expected ($CommonKeys + $ModeKeys) -Label 'action plan'
    if (
        $Plan.schema_version -cne $ModeContract.schema -or $Plan.mode -cne $Mode -or
        $Plan.action_id -cne $ActionId -or $Plan.attempt_count -isnot [int64] -or
        [int64] $Plan.attempt_count -ne $AttemptCount -or
        $Plan.project_root -cne $Root
    ) { throw (New-SourceToolchainRefusal 'PLAN_BINDING_MISMATCH' 'Action-plan binding changed.') }
    $ExpectedPlanOutcome = switch ($Mode) {
        'INERT_TOOLCHAIN_REHEARSAL' { 'INERT_TOOLCHAIN_REHEARSAL_CANDIDATE'; break }
        'RAW_STATIC_VERIFICATION' { 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE'; break }
        'CANONICAL_BYTE_IDENTICAL_PUBLICATION' { 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_CANDIDATE'; break }
    }
    if ($Plan.expected_outcome -cne $ExpectedPlanOutcome) {
        throw (New-SourceToolchainRefusal 'PLAN_EXPECTED_OUTCOME' 'Action-plan expected outcome changed.')
    }
    Assert-ExactPathValue -Value $Plan.plan_path -Expected $PlanPath -Label 'plan_path'
    Assert-ExactPathValue -Value $Plan.action_root -Expected $ActionRoot -Label 'action_root'
    Assert-ExactPathValue -Value $Plan.work_root -Expected $WorkRoot -Label 'work_root'
    Assert-ExactPathValue -Value $Plan.temp_root -Expected $TempRoot -Label 'temp_root'
    Assert-ExactPathValue -Value $Plan.capture_root -Expected $CaptureRoot -Label 'capture_root'
    Assert-ExactPathValue -Value $Plan.evidence_root -Expected $EvidenceRoot -Label 'evidence_root'
    Assert-ExactPathValue -Value $Plan.stdout_capture_path -Expected $ExpectedStdoutCapturePath -Label 'stdout_capture_path'
    Assert-ExactPathValue -Value $Plan.stderr_capture_path -Expected $ExpectedStderrCapturePath -Label 'stderr_capture_path'
    Assert-ExactPathValue -Value $Plan.clock_started_path -Expected $ExpectedClockStartedPath -Label 'clock_started_path'
    Assert-ExactPathValue -Value $Plan.clock_started_pending_path -Expected $ExpectedClockStartedPendingPath -Label 'clock_started_pending_path'
    Assert-ExactPathValue -Value $Plan.clock_acceptance_path -Expected $ExpectedClockAcceptancePath -Label 'clock_acceptance_path'
    Assert-ExactPathValue -Value $Plan.clock_acceptance_pending_path -Expected $ExpectedClockAcceptancePendingPath -Label 'clock_acceptance_pending_path'
    Assert-ExactPathValue -Value $Plan.entry_terminal_path -Expected $ExpectedEntryTerminalPath -Label 'entry_terminal_path'
    Assert-ExactPathValue -Value $Plan.entry_terminal_pending_path -Expected $ExpectedEntryTerminalPendingPath -Label 'entry_terminal_pending_path'
    Assert-ExactPathValue -Value $Plan.transport_terminal_path -Expected $ExpectedTransportTerminalPath -Label 'transport_terminal_path'
    Assert-ExactPathValue -Value $Plan.transport_terminal_pending_path -Expected $ExpectedTransportTerminalPendingPath -Label 'transport_terminal_pending_path'
    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        Assert-ExactPathValue -Value $Plan.disposable_root -Expected $DisposableRoot -Label 'disposable_root'
    }
    elseif ($Plan.disposable_root -isnot [string] -or $Plan.disposable_root.Length -ne 0) {
        throw (New-SourceToolchainRefusal 'PLAN_DISPOSABLE_ROOT' 'Non-inert plan must bind an empty disposable root.')
    }
    Assert-ExactPathValue -Value $Plan.transport_path -Expected $TransportPath -Label 'transport_path'
    Assert-ExactPathValue -Value $Plan.entrypoint_path -Expected $ObservedEntryPath -Label 'entrypoint_path'
    Assert-ExactInteger -Value $Plan.entrypoint_byte_count -Expected $EntryBytes.Length -Label 'entrypoint_byte_count'
    if ($Plan.entrypoint_sha256 -cne $EntryPointSha256) { throw (New-SourceToolchainRefusal 'PLAN_ENTRYPOINT_HASH' 'Entry-point hash changed.') }
    if ($Plan.transport_sha256 -cne $TransportSourceSha256) { throw (New-SourceToolchainRefusal 'PLAN_TRANSPORT_HASH' 'Transport hash changed.') }
    Assert-ExactInteger -Value $Plan.clock_marker_deadline_seconds -Expected 30L -Label 'clock_marker_deadline_seconds'
    Assert-ExactInteger -Value $Plan.clock_acceptance_deadline_seconds -Expected 30L -Label 'clock_acceptance_deadline_seconds'
    Assert-ExactInteger -Value $Plan.prespawn_deadline_seconds -Expected 300L -Label 'prespawn_deadline_seconds'
    Assert-ExactInteger -Value $Plan.finalization_reserve_seconds -Expected 300L -Label 'finalization_reserve_seconds'
    Assert-ExactInteger -Value $Plan.termination_observation_seconds -Expected 30L -Label 'termination_observation_seconds'
    Assert-ExactInteger -Value $Plan.work_deadline_seconds -Expected $ModeContract.work_seconds -Label 'work_deadline_seconds'
    Assert-ExactInteger -Value $Plan.outer_hard_deadline_seconds -Expected $ModeContract.outer_seconds -Label 'outer_hard_deadline_seconds'

    $TransportBytes = Read-BoundedDirectFile -Path $TransportPath -MaximumBytes 2097152L -Label 'transport source'
    Assert-ExactInteger -Value $Plan.transport_byte_count -Expected $TransportBytes.Length -Label 'transport_byte_count'
    if ((Get-UpperSha256 -Bytes $TransportBytes) -cne $TransportSourceSha256) {
        throw (New-SourceToolchainRefusal 'TRANSPORT_IDENTITY_DRIFT' 'Transport source changed.')
    }
    if ($Plan.assurance_acknowledgements -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'PLAN_ASSURANCE_OBJECT' 'Assurance acknowledgements are not an object.')
    }
    Assert-ExactDictionaryKeys -Value $Plan.assurance_acknowledgements -Expected @(
        'class0c_disjoint', 'no_attachment_contact', 'no_network', 'no_outside_root_data',
        'no_tier1_authority', 'no_venv_contact', 'not_independent_attestation',
        'same_account_concurrent_mutation_assumption', 'synchronous_operation_preemption'
    ) -Label 'assurance_acknowledgements'
    if (
        $Plan.assurance_acknowledgements.class0c_disjoint -ne $true -or
        $Plan.assurance_acknowledgements.no_attachment_contact -ne $true -or
        $Plan.assurance_acknowledgements.no_network -ne $true -or
        $Plan.assurance_acknowledgements.no_outside_root_data -ne $true -or
        $Plan.assurance_acknowledgements.no_tier1_authority -ne $true -or
        $Plan.assurance_acknowledgements.no_venv_contact -ne $true -or
        $Plan.assurance_acknowledgements.not_independent_attestation -ne $true -or
        $Plan.assurance_acknowledgements.same_account_concurrent_mutation_assumption -cne 'ABSENT_DURING_GOVERNED_RUN' -or
        $Plan.assurance_acknowledgements.synchronous_operation_preemption -ne $false
    ) { throw (New-SourceToolchainRefusal 'PLAN_ASSURANCE_MISMATCH' 'Assurance acknowledgement changed.') }

    if ($Plan.bounds -isnot [System.Collections.IDictionary]) {
        throw (New-SourceToolchainRefusal 'PLAN_BOUNDS_OBJECT' 'Bounds are not an object.')
    }
    $BoundValues = [ordered] @{
        aggregate_decoded_payload_bytes = 524288L
        call_edges = 65536L
        csharp_payload_bytes = 131072L
        data_directories = 16L
        dll_payload_bytes = 262144L
        entry_source_bytes = 4194304L
        envelope_bytes = 1048576L
        exception_clauses = 4096L
        il_bytes = 262144L
        metadata_rows = 131072L
        metadata_stream_name_ascii_bytes = 32L
        metadata_streams = 8L
        methods = 4096L
        pe_sections = 96L
        plan_bytes = 1048576L
        provenance_payload_bytes = 131072L
        publisher_source_bytes = 4194304L
        result_or_terminal_bytes = 4194304L
        stderr_bytes = 1048576L
        stdout_bytes = 1048576L
        transport_source_bytes = 2097152L
        verifier_source_bytes = 4194304L
    }
    Assert-ExactDictionaryKeys -Value $Plan.bounds -Expected ([string[]] $BoundValues.Keys) -Label 'bounds'
    foreach ($BoundName in $BoundValues.Keys) {
        Assert-ExactInteger -Value $Plan.bounds[$BoundName] -Expected $BoundValues[$BoundName] -Label "bounds.${BoundName}"
    }

    $ExpectedRawResultPath = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json')
    $ExpectedRawResultPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json.pending')
    $ExpectedPublicationManifestPath = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json')
    $ExpectedPublicationManifestPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json.pending')
    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        $ExpectedSourceEnvelopePath = [System.IO.Path]::Combine(
            $Root,
            'tests',
            'fixtures',
            'phase3d_cpython_native_metadata_helper_inert_envelope.v1.json'
        )
    }
    else {
        $ExpectedSourceEnvelopePath = [System.IO.Path]::Combine(
            $Root,
            'docs',
            'manifests',
            'phase3d_cpython_native_metadata_helper_project_source.v1.json'
        )
    }
    Assert-ExactPathValue `
        -Value $Plan.source_envelope_path `
        -Expected $ExpectedSourceEnvelopePath `
        -Label 'source_envelope_path'

    $PureModePaths = [System.Collections.Generic.List[string]]::new()
    foreach ($CommonGovernedPath in @(
        $PlanPath, $ActionRoot, $WorkRoot, $TempRoot, $CaptureRoot, $EvidenceRoot,
        $ExpectedStdoutCapturePath, $ExpectedStderrCapturePath,
        $ExpectedClockStartedPath, $ExpectedClockStartedPendingPath,
        $ExpectedClockAcceptancePath, $ExpectedClockAcceptancePendingPath,
        $ExpectedEntryTerminalPath, $ExpectedEntryTerminalPendingPath,
        $ExpectedTransportTerminalPath, $ExpectedTransportTerminalPendingPath,
        $ObservedEntryPath, $TransportPath, $ExpectedSourceEnvelopePath
    )) { [void] $PureModePaths.Add([string] $CommonGovernedPath) }

    if ($Mode -ne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
        Assert-ExactPathValue -Value $Plan.verifier_path -Expected $VerifierPath -Label 'verifier_path'
        [void] $PureModePaths.Add($VerifierPath)
    }
    elseif ($Plan.verifier_path -isnot [string] -or $Plan.verifier_path -cne '') {
        throw (New-SourceToolchainRefusal 'SURPLUS_VERIFIER_PATH' 'Publication mode verifier_path must be the exact empty string.')
    }
    if ($Mode -ne 'RAW_STATIC_VERIFICATION') {
        Assert-ExactPathValue -Value $Plan.publisher_path -Expected $PublisherPath -Label 'publisher_path'
        [void] $PureModePaths.Add($PublisherPath)
    }
    elseif ($Plan.publisher_path -isnot [string] -or $Plan.publisher_path -cne '') {
        throw (New-SourceToolchainRefusal 'SURPLUS_PUBLISHER_PATH' 'Raw mode publisher_path must be the exact empty string.')
    }

    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        Assert-ExactPathValue -Value $Plan.raw_verification_result_path -Expected $ExpectedRawResultPath -Label 'raw_verification_result_path'
        Assert-ExactPathValue -Value $Plan.raw_verification_result_pending_path -Expected $ExpectedRawResultPendingPath -Label 'raw_verification_result_pending_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_path -Expected $ExpectedPublicationManifestPath -Label 'publication_manifest_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_pending_path -Expected $ExpectedPublicationManifestPendingPath -Label 'publication_manifest_pending_path'
        $ExpectedDisposableSource = [System.IO.Path]::Combine($DisposableRoot, 'phase3d_cpython_native_metadata_helper.cs')
        $ExpectedDisposableProvenance = [System.IO.Path]::Combine($DisposableRoot, 'phase3d_cpython_native_metadata_helper_build_provenance.json')
        $ExpectedDisposableBinary = [System.IO.Path]::Combine($DisposableRoot, 'phase3d_cpython_native_metadata_helper.dll')
        Assert-ExactPathValue -Value $Plan.disposable_source_output_path -Expected $ExpectedDisposableSource -Label 'disposable_source_output_path'
        Assert-ExactPathValue -Value $Plan.disposable_provenance_output_path -Expected $ExpectedDisposableProvenance -Label 'disposable_provenance_output_path'
        Assert-ExactPathValue -Value $Plan.disposable_binary_output_path -Expected $ExpectedDisposableBinary -Label 'disposable_binary_output_path'
        foreach ($ModePath in @(
            $ExpectedRawResultPath, $ExpectedRawResultPendingPath,
            $ExpectedPublicationManifestPath, $ExpectedPublicationManifestPendingPath,
            $DisposableRoot, $ExpectedDisposableSource, $ExpectedDisposableProvenance, $ExpectedDisposableBinary
        )) { [void] $PureModePaths.Add([string] $ModePath) }
    }
    elseif ($Mode -ceq 'RAW_STATIC_VERIFICATION') {
        Assert-ExactPathValue -Value $Plan.raw_verification_result_path -Expected $ExpectedRawResultPath -Label 'raw_verification_result_path'
        Assert-ExactPathValue -Value $Plan.raw_verification_result_pending_path -Expected $ExpectedRawResultPendingPath -Label 'raw_verification_result_pending_path'
        $PreflightSourceReviewPath = Get-PureInRootPlanPath -Value $Plan.source_review_path -Label 'source_review_path'
        foreach ($ModePath in @(
            $ExpectedRawResultPath, $ExpectedRawResultPendingPath, $PreflightSourceReviewPath
        )) { [void] $PureModePaths.Add([string] $ModePath) }
    }
    else {
        Assert-ExactPathValue -Value $Plan.publication_manifest_path -Expected $ExpectedPublicationManifestPath -Label 'publication_manifest_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_pending_path -Expected $ExpectedPublicationManifestPendingPath -Label 'publication_manifest_pending_path'
        $ExpectedOutputSource = [System.IO.Path]::Combine($Root, 'scripts', 'phase3d_cpython_native_metadata_helper.cs')
        $ExpectedOutputBinary = [System.IO.Path]::Combine($Root, 'scripts', 'phase3d_cpython_native_metadata_helper.dll')
        $ExpectedOutputProvenance = [System.IO.Path]::Combine(
            $Root,
            'docs',
            'manifests',
            'phase3d_cpython_native_metadata_helper_build_provenance.json'
        )
        Assert-ExactPathValue -Value $Plan.output_source_path -Expected $ExpectedOutputSource -Label 'output_source_path'
        Assert-ExactPathValue -Value $Plan.output_binary_path -Expected $ExpectedOutputBinary -Label 'output_binary_path'
        Assert-ExactPathValue -Value $Plan.output_provenance_path -Expected $ExpectedOutputProvenance -Label 'output_provenance_path'
        $PreflightAcceptedVerificationPath = Get-PureInRootPlanPath -Value $Plan.accepted_verification_result_path -Label 'accepted_verification_result_path'
        $PreflightAcceptedEntryTerminalPath = Get-PureInRootPlanPath -Value $Plan.accepted_entry_terminal_path -Label 'accepted_entry_terminal_path'
        $PreflightAcceptedTransportTerminalPath = Get-PureInRootPlanPath -Value $Plan.accepted_transport_terminal_path -Label 'accepted_transport_terminal_path'
        $PreflightAcceptedHelperInputPath = Get-PureInRootPlanPath -Value $Plan.accepted_helper_input_evidence_path -Label 'accepted_helper_input_evidence_path'
        foreach ($ModePath in @(
            $ExpectedPublicationManifestPath, $ExpectedPublicationManifestPendingPath,
            $ExpectedOutputSource, $ExpectedOutputBinary, $ExpectedOutputProvenance,
            $PreflightAcceptedVerificationPath, $PreflightAcceptedEntryTerminalPath,
            $PreflightAcceptedTransportTerminalPath, $PreflightAcceptedHelperInputPath
        )) { [void] $PureModePaths.Add([string] $ModePath) }
    }

    $PurePathSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($PureModePath in $PureModePaths) {
        if (-not $PurePathSet.Add($PureModePath)) {
            throw (New-SourceToolchainRefusal 'PLAN_PATH_COLLISION' 'Two governed plan paths collide before source authority admission.')
        }
    }

    $SourceEnvelopePath = Assert-ExistingDirectPath `
        -Path $ExpectedSourceEnvelopePath `
        -Kind File `
        -Stage 'SOURCE_ENVELOPE_AUTHORITY'
    if (-not $SourceEnvelopePath.Equals([string] $Plan.source_envelope_path, [System.StringComparison]::Ordinal)) {
        throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_PATH_TEXT' 'Source-envelope path is not the exact accepted path string.')
    }
    $SourceEnvelopeBytes = Read-BoundedDirectFile -Path $SourceEnvelopePath -MaximumBytes 1048576L -Label 'source envelope'
    Assert-ExactInteger -Value $Plan.source_envelope_byte_count -Expected $SourceEnvelopeBytes.Length -Label 'source_envelope_byte_count'
    if (
        -not (Test-ExactSha256 -Value ([string] $Plan.source_envelope_sha256)) -or
        (Get-UpperSha256 -Bytes $SourceEnvelopeBytes) -cne [string] $Plan.source_envelope_sha256
    ) { throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_IDENTITY_DRIFT' 'Source-envelope identity changed.') }
    $SourcePayloadIdentities = @(Read-ExactSourceEnvelopePayloadIdentities -Bytes $SourceEnvelopeBytes)
    if ($SourcePayloadIdentities.Count -ne 3) {
        throw (New-SourceToolchainRefusal 'SOURCE_ENVELOPE_PAYLOAD_COUNT' 'The source envelope did not contain exactly three payload identities.')
    }
    $SourcePayloadIdentity = $SourcePayloadIdentities[0]
    $BinaryPayloadIdentity = $SourcePayloadIdentities[1]
    $ProvenancePayloadIdentity = $SourcePayloadIdentities[2]

    $ExpectedRawResultPath = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json')
    $ExpectedRawResultPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'raw-verification-result.json.pending')
    $ExpectedPublicationManifestPath = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json')
    $ExpectedPublicationManifestPendingPath = [System.IO.Path]::Combine($EvidenceRoot, 'publication-manifest.json.pending')
    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        if ($Plan.expected_raw_verifier_status -cne 'EXPECTED_NON_PE_REFUSAL') {
            throw (New-SourceToolchainRefusal 'INERT_EXPECTED_REFUSAL_DRIFT' 'Inert expected-refusal status changed.')
        }
        Assert-ExactPathValue -Value $Plan.raw_verification_result_path -Expected $ExpectedRawResultPath -Label 'raw_verification_result_path'
        Assert-ExactPathValue -Value $Plan.raw_verification_result_pending_path -Expected $ExpectedRawResultPendingPath -Label 'raw_verification_result_pending_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_path -Expected $ExpectedPublicationManifestPath -Label 'publication_manifest_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_pending_path -Expected $ExpectedPublicationManifestPendingPath -Label 'publication_manifest_pending_path'
        foreach ($DisposableOutput in @(
            [string] $Plan.disposable_source_output_path,
            [string] $Plan.disposable_provenance_output_path,
            [string] $Plan.disposable_binary_output_path
        )) {
            $DirectDisposableOutput = Get-NormalizedInRootPath -Candidate $DisposableOutput
            $DisposablePrefix = $DisposableRoot.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
            if (-not $DirectDisposableOutput.StartsWith($DisposablePrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw (New-SourceToolchainRefusal 'INERT_OUTPUT_PATH_ESCAPE' 'An inert output escaped the disposable root.')
            }
        }
        if (
            $Plan.disposable_source_output_path -ceq $Plan.disposable_provenance_output_path -or
            $Plan.disposable_source_output_path -ceq $Plan.disposable_binary_output_path -or
            $Plan.disposable_provenance_output_path -ceq $Plan.disposable_binary_output_path
        ) { throw (New-SourceToolchainRefusal 'INERT_OUTPUT_PATH_COLLISION' 'Inert output paths collide.') }
    }
    elseif ($Mode -ceq 'RAW_STATIC_VERIFICATION') {
        Assert-ExactPathValue -Value $Plan.raw_verification_result_path -Expected $ExpectedRawResultPath -Label 'raw_verification_result_path'
        Assert-ExactPathValue -Value $Plan.raw_verification_result_pending_path -Expected $ExpectedRawResultPendingPath -Label 'raw_verification_result_pending_path'
        $SourceReviewBytes = Read-BoundedDirectFile `
            -Path ([string] $Plan.source_review_path) `
            -MaximumBytes $MaximumRecordBytes `
            -Label 'accepted source review'
        Assert-ExactInteger -Value $Plan.source_review_byte_count -Expected $SourceReviewBytes.Length -Label 'source_review_byte_count'
        if (
            -not (Test-ExactSha256 -Value ([string] $Plan.source_review_sha256)) -or
            (Get-UpperSha256 -Bytes $SourceReviewBytes) -cne [string] $Plan.source_review_sha256
        ) { throw (New-SourceToolchainRefusal 'SOURCE_REVIEW_IDENTITY_DRIFT' 'Accepted source-review identity changed.') }
        if ($Plan.helper_contract -isnot [System.Collections.IDictionary]) {
            throw (New-SourceToolchainRefusal 'HELPER_CONTRACT_REQUIRED' 'Raw mode requires one closed helper contract.')
        }
    }
    else {
        Assert-ExactPathValue -Value $Plan.publication_manifest_path -Expected $ExpectedPublicationManifestPath -Label 'publication_manifest_path'
        Assert-ExactPathValue -Value $Plan.publication_manifest_pending_path -Expected $ExpectedPublicationManifestPendingPath -Label 'publication_manifest_pending_path'
        $ExpectedOutputSource = [System.IO.Path]::Combine($Root, 'scripts', 'phase3d_cpython_native_metadata_helper.cs')
        $ExpectedOutputBinary = [System.IO.Path]::Combine($Root, 'scripts', 'phase3d_cpython_native_metadata_helper.dll')
        $ExpectedOutputProvenance = [System.IO.Path]::Combine(
            $Root,
            'docs',
            'manifests',
            'phase3d_cpython_native_metadata_helper_build_provenance.json'
        )
        Assert-ExactPathValue -Value $Plan.output_source_path -Expected $ExpectedOutputSource -Label 'output_source_path'
        Assert-ExactPathValue -Value $Plan.output_binary_path -Expected $ExpectedOutputBinary -Label 'output_binary_path'
        Assert-ExactPathValue -Value $Plan.output_provenance_path -Expected $ExpectedOutputProvenance -Label 'output_provenance_path'
        Assert-ExactInteger -Value $Plan.source_payload_byte_count -Expected ([int64] $SourcePayloadIdentity.byte_count) -Label 'source_payload_byte_count'
        Assert-ExactInteger -Value $Plan.binary_payload_byte_count -Expected ([int64] $BinaryPayloadIdentity.byte_count) -Label 'binary_payload_byte_count'
        Assert-ExactInteger -Value $Plan.provenance_payload_byte_count -Expected ([int64] $ProvenancePayloadIdentity.byte_count) -Label 'provenance_payload_byte_count'
        Assert-ExactInteger -Value $Plan.output_source_byte_count -Expected ([int64] $SourcePayloadIdentity.byte_count) -Label 'output_source_byte_count'
        Assert-ExactInteger -Value $Plan.output_binary_byte_count -Expected ([int64] $BinaryPayloadIdentity.byte_count) -Label 'output_binary_byte_count'
        Assert-ExactInteger -Value $Plan.output_provenance_byte_count -Expected ([int64] $ProvenancePayloadIdentity.byte_count) -Label 'output_provenance_byte_count'
        if (
            $Plan.source_payload_sha256 -cne [string] $SourcePayloadIdentity.sha256 -or
            $Plan.binary_payload_sha256 -cne [string] $BinaryPayloadIdentity.sha256 -or
            $Plan.provenance_payload_sha256 -cne [string] $ProvenancePayloadIdentity.sha256 -or
            $Plan.output_source_sha256 -cne [string] $SourcePayloadIdentity.sha256 -or
            $Plan.output_binary_sha256 -cne [string] $BinaryPayloadIdentity.sha256 -or
            $Plan.output_provenance_sha256 -cne [string] $ProvenancePayloadIdentity.sha256
        ) { throw (New-SourceToolchainRefusal 'PAYLOAD_OUTPUT_IDENTITY_BINDING' 'Payload or canonical-output identity changed.') }
        if ($Plan.accepted_helper_input_status -cne 'ACCEPTED_NATIVE_METADATA_HELPER_INPUT_CANDIDATE') {
            throw (New-SourceToolchainRefusal 'HELPER_INPUT_ACCEPTANCE_STATUS' 'Helper-input acceptance status changed.')
        }
        $AcceptedVerificationIdentity = Read-AcceptedCanonicalEvidence `
            -Path $Plan.accepted_verification_result_path `
            -ByteCount $Plan.accepted_verification_result_byte_count `
            -Sha256 $Plan.accepted_verification_result_sha256 `
            -Label 'accepted verification result'
        $AcceptedEntryTerminalIdentity = Read-AcceptedCanonicalEvidence `
            -Path $Plan.accepted_entry_terminal_path `
            -ByteCount $Plan.accepted_entry_terminal_byte_count `
            -Sha256 $Plan.accepted_entry_terminal_sha256 `
            -Label 'accepted entry terminal'
        $AcceptedTransportTerminalIdentity = Read-AcceptedCanonicalEvidence `
            -Path $Plan.accepted_transport_terminal_path `
            -ByteCount $Plan.accepted_transport_terminal_byte_count `
            -Sha256 $Plan.accepted_transport_terminal_sha256 `
            -Label 'accepted transport terminal'
        $AcceptedHelperInputIdentity = Read-AcceptedCanonicalEvidence `
            -Path $Plan.accepted_helper_input_evidence_path `
            -ByteCount $Plan.accepted_helper_input_evidence_byte_count `
            -Sha256 $Plan.accepted_helper_input_evidence_sha256 `
            -Label 'accepted helper-input evidence'

        $BoundEvidencePaths = @(
            [string] $AcceptedVerificationIdentity.path,
            [string] $AcceptedEntryTerminalIdentity.path,
            [string] $AcceptedTransportTerminalIdentity.path,
            [string] $AcceptedHelperInputIdentity.path
        )
        $EvidencePathSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
        foreach ($BoundEvidencePath in $BoundEvidencePaths) {
            if (-not $EvidencePathSet.Add($BoundEvidencePath)) {
                throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_PATH_COLLISION' 'Accepted evidence paths are not pairwise distinct.')
            }
            foreach ($ProhibitedEvidenceAlias in @(
                $SourceEnvelopePath, $ExpectedOutputSource, $ExpectedOutputBinary,
                $ExpectedOutputProvenance, $ExpectedPublicationManifestPath,
                $EntryTerminalPath, $PlanPath, $ObservedEntryPath, $TransportPath
            )) {
                if ($BoundEvidencePath.Equals([string] $ProhibitedEvidenceAlias, [System.StringComparison]::OrdinalIgnoreCase)) {
                    throw (New-SourceToolchainRefusal 'ACCEPTED_EVIDENCE_PATH_ALIAS' 'Accepted evidence aliases a governed input, output, code, plan, or current terminal path.')
                }
            }
        }

        Assert-AcceptedVerificationRecord `
            -Record $AcceptedVerificationIdentity.record `
            -PayloadIdentities $SourcePayloadIdentities `
            -SourcePath $SourceEnvelopePath `
            -SourceByteCount ([int64] $SourceEnvelopeBytes.LongLength) `
            -SourceSha256 ([string] $Plan.source_envelope_sha256)
        Assert-AcceptedEntryTerminalRecord `
            -Record $AcceptedEntryTerminalIdentity.record `
            -VerificationIdentity $AcceptedVerificationIdentity `
            -EntryIdentity $AcceptedEntryTerminalIdentity `
            -PayloadIdentities $SourcePayloadIdentities
        Assert-AcceptedTransportTerminalRecord `
            -Record $AcceptedTransportTerminalIdentity.record `
            -EntryRecord $AcceptedEntryTerminalIdentity.record `
            -EntryIdentity $AcceptedEntryTerminalIdentity `
            -TransportIdentity $AcceptedTransportTerminalIdentity
    }

    $ZeroHash = '0000000000000000000000000000000000000000000000000000000000000000'
    if ($Mode -ceq 'RAW_STATIC_VERIFICATION') {
        if ($Plan.publisher_path -cne '' -or $Plan.publisher_sha256 -cne $ZeroHash) {
            throw (New-SourceToolchainRefusal 'SURPLUS_PUBLISHER_BINDING' 'Raw mode may not bind publisher code.')
        }
        Assert-ExactInteger -Value $Plan.publisher_byte_count -Expected 0L -Label 'publisher_byte_count'
    }
    elseif ($Mode -ceq 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
        if ($Plan.verifier_path -cne '' -or $Plan.verifier_sha256 -cne $ZeroHash) {
            throw (New-SourceToolchainRefusal 'SURPLUS_VERIFIER_BINDING' 'Publication mode may not bind verifier code.')
        }
        Assert-ExactInteger -Value $Plan.verifier_byte_count -Expected 0L -Label 'verifier_byte_count'
    }

    if ($Mode -ne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
        Assert-ExactPathValue -Value $Plan.verifier_path -Expected $VerifierPath -Label 'verifier_path'
        $VerifierLease = Open-RetainedExecutorLease `
            -Path $VerifierPath `
            -ExpectedByteCount ([int64] $Plan.verifier_byte_count) `
            -ExpectedSha256 ([string] $Plan.verifier_sha256) `
            -Role 'raw verifier'
    }
    if ($Mode -ne 'RAW_STATIC_VERIFICATION') {
        Assert-ExactPathValue -Value $Plan.publisher_path -Expected $PublisherPath -Label 'publisher_path'
        $PublisherLease = Open-RetainedExecutorLease `
            -Path $PublisherPath `
            -ExpectedByteCount ([int64] $Plan.publisher_byte_count) `
            -ExpectedSha256 ([string] $Plan.publisher_sha256) `
            -Role 'publisher'
    }

    # These are the only executor loads. Mode ordering is fixed: verifier then
    # publisher for inert, verifier only for raw, publisher only for canonical.
    if ($null -ne $VerifierLease) {
        $VerifierExecutorPath = [string] $VerifierLease.path
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'VERIFIER_DOT_SOURCE_BEFORE'
        . $VerifierExecutorPath
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'VERIFIER_DOT_SOURCE_AFTER'
    }
    if ($null -ne $PublisherLease) {
        $PublisherExecutorPath = [string] $PublisherLease.path
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'PUBLISHER_DOT_SOURCE_BEFORE'
        . $PublisherExecutorPath
        Assert-SourceToolchainDeadline -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds -Stage 'PUBLISHER_DOT_SOURCE_AFTER'
    }
    if ($null -ne $VerifierLease) {
        Assert-RetainedExecutorLeaseUnchanged -Lease $VerifierLease
        Assert-ExecutorCommandContract -Name 'Invoke-MrieHelperRawVerification' -Parameters @(
            'SourceEnvelopePath', 'Plan', 'AttemptRoot', 'WorkRoot', 'EvidenceRoot',
            'MonotonicDeadlineTicks'
        )
    }
    if ($null -ne $PublisherLease) {
        Assert-RetainedExecutorLeaseUnchanged -Lease $PublisherLease
        Assert-ExecutorCommandContract -Name 'Invoke-MrieHelperPublication' -Parameters @(
            'SourceEnvelopePath', 'Plan', 'AttemptRoot', 'WorkRoot', 'DisposableRoot',
            'EvidenceRoot', 'MonotonicDeadlineTicks'
        )
    }
    $PlanBytesBeforeDispatch = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'plan before dispatch'
    if (
        (Get-UpperSha256 -Bytes $PlanBytesBeforeDispatch) -cne $PlanSha256 -or
        -not (Test-ByteEquality -Left $PlanBytesBeforeClock -Right $PlanBytesBeforeDispatch)
    ) {
        throw (New-SourceToolchainRefusal 'PLAN_PRE_DISPATCH_DRIFT' 'Plan changed before dispatch.')
    }
    Assert-EntryWorkDeadline -Stage 'immediately before executor dispatch'
    $RemainingWorkMilliseconds = ([int64] $ModeContract.work_seconds * 1000L) - [int64] $Stopwatch.ElapsedMilliseconds
    $DeadlineTicks = [System.Diagnostics.Stopwatch]::GetTimestamp() + [int64] (
        ($RemainingWorkMilliseconds * [System.Diagnostics.Stopwatch]::Frequency) / 1000L
    )

    $VerifierBounds = [ordered] @{
        aggregate_decoded_payload_bytes = 524288L
        call_edges = 65536L
        csharp_payload_bytes = 131072L
        data_directories = 16L
        dll_payload_bytes = 262144L
        envelope_bytes = 1048576L
        exception_clauses = 4096L
        il_bytes = 262144L
        metadata_rows = 131072L
        metadata_stream_name_ascii_bytes = 32L
        metadata_streams = 8L
        methods = 4096L
        pe_sections = 96L
        provenance_payload_bytes = 131072L
        result_or_terminal_bytes = 4194304L
    }
    $PublisherBounds = [ordered] @{
        csharp_payload_bytes = 131072L
        dll_payload_bytes = 262144L
        envelope_bytes = 1048576L
        aggregate_decoded_payload_bytes = 524288L
        provenance_payload_bytes = 131072L
        result_or_terminal_bytes = 4194304L
    }

    if ($Mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
        $VerifierPlan = [ordered] @{
            action_id = $ActionId
            attempt_count = [int64] $AttemptCount
            bounds = $VerifierBounds
            expected_outcome = 'EXPECTED_NON_PE_REFUSAL'
            helper_contract = $null
            mode = $Mode
            result_path = [string] $Plan.raw_verification_result_path
            result_pending_path = [string] $Plan.raw_verification_result_pending_path
            schema_version = [string] $Plan.schema_version
            source_envelope_byte_count = [int64] $Plan.source_envelope_byte_count
            source_envelope_path = $SourceEnvelopePath
            source_envelope_sha256 = [string] $Plan.source_envelope_sha256
        }
        $RawResult = Invoke-MrieHelperRawVerification `
            -SourceEnvelopePath $SourceEnvelopePath -Plan $VerifierPlan `
            -AttemptRoot $ActionRoot -WorkRoot $WorkRoot -EvidenceRoot $EvidenceRoot `
            -MonotonicDeadlineTicks $DeadlineTicks
        $RawResult = Get-StrictResultDictionary -Value $RawResult -Expected @(
            'status', 'result_path', 'result_byte_count', 'result_sha256',
            'expected_refusal', 'payload_identities'
        ) -Label 'raw verifier result'
        [void] (Assert-ExecutorResultArtifact `
            -Result $RawResult `
            -ExpectedFinalPath ([string] $Plan.raw_verification_result_path) `
            -ExpectedPendingPath ([string] $Plan.raw_verification_result_pending_path) `
            -ArtifactKind 'RAW' `
            -ExpectedStatus 'EXPECTED_NON_PE_REFUSAL' `
            -ExpectedRefusal $true `
            -ExpectedPayloadIdentities $SourcePayloadIdentities `
            -ExpectedSourcePath $SourceEnvelopePath `
            -ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) `
            -ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) `
            -Label 'inert raw verifier result')
        if ($RawResult.status -cne 'EXPECTED_NON_PE_REFUSAL' -or $RawResult.expected_refusal -ne $true) {
            throw (New-SourceToolchainRefusal 'INERT_VERIFIER_RESULT' 'Inert verifier did not prove its expected refusal.')
        }
        Assert-ExactPayloadIdentities -Value $RawResult.payload_identities -Expected $SourcePayloadIdentities -Label 'inert raw verifier payload_identities'
        $ExpectedPublicationOutputs = @(
            [ordered] @{
                byte_count = [int64] $SourcePayloadIdentity.byte_count
                name = 'phase3d_cpython_native_metadata_helper.cs'
                path = [string] $Plan.disposable_source_output_path
                sha256 = [string] $SourcePayloadIdentity.sha256
            },
            [ordered] @{
                byte_count = [int64] $ProvenancePayloadIdentity.byte_count
                name = 'phase3d_cpython_native_metadata_helper_build_provenance.json'
                path = [string] $Plan.disposable_provenance_output_path
                sha256 = [string] $ProvenancePayloadIdentity.sha256
            },
            [ordered] @{
                byte_count = [int64] $BinaryPayloadIdentity.byte_count
                name = 'phase3d_cpython_native_metadata_helper.dll'
                path = [string] $Plan.disposable_binary_output_path
                sha256 = [string] $BinaryPayloadIdentity.sha256
            }
        )
        $PublisherPlan = [ordered] @{
            schema_version = 'mrie.phase3d.native_metadata_helper_source_publication_plan.v1'
            action_id = $ActionId
            attempt_count = [int64] $AttemptCount
            mode = $Mode
            source_envelope_path = $SourceEnvelopePath
            source_envelope_byte_count = [int64] $Plan.source_envelope_byte_count
            source_envelope_sha256 = [string] $Plan.source_envelope_sha256
            accepted_verification_result_path = ''
            accepted_verification_result_byte_count = 0L
            accepted_verification_result_sha256 = $ZeroHash
            accepted_entry_terminal_path = ''
            accepted_entry_terminal_byte_count = 0L
            accepted_entry_terminal_sha256 = $ZeroHash
            accepted_transport_terminal_path = ''
            accepted_transport_terminal_byte_count = 0L
            accepted_transport_terminal_sha256 = $ZeroHash
            accepted_helper_input_evidence_path = ''
            accepted_helper_input_evidence_byte_count = 0L
            accepted_helper_input_evidence_sha256 = $ZeroHash
            accepted_helper_input_status = 'NOT_APPLICABLE__INERT_FIXTURE'
            source_payload_byte_count = [int64] $SourcePayloadIdentity.byte_count
            source_payload_sha256 = [string] $SourcePayloadIdentity.sha256
            binary_payload_byte_count = [int64] $BinaryPayloadIdentity.byte_count
            binary_payload_sha256 = [string] $BinaryPayloadIdentity.sha256
            provenance_payload_byte_count = [int64] $ProvenancePayloadIdentity.byte_count
            provenance_payload_sha256 = [string] $ProvenancePayloadIdentity.sha256
            output_source_path = [string] $Plan.disposable_source_output_path
            output_source_byte_count = [int64] $SourcePayloadIdentity.byte_count
            output_source_sha256 = [string] $SourcePayloadIdentity.sha256
            output_provenance_path = [string] $Plan.disposable_provenance_output_path
            output_provenance_byte_count = [int64] $ProvenancePayloadIdentity.byte_count
            output_provenance_sha256 = [string] $ProvenancePayloadIdentity.sha256
            output_binary_path = [string] $Plan.disposable_binary_output_path
            output_binary_byte_count = [int64] $BinaryPayloadIdentity.byte_count
            output_binary_sha256 = [string] $BinaryPayloadIdentity.sha256
            result_path = [string] $Plan.publication_manifest_path
            result_pending_path = [string] $Plan.publication_manifest_pending_path
            expected_outcome = 'EXPECTED_NON_PE_REFUSAL_WITH_DISPOSABLE_PUBLICATION_MECHANICS'
            bounds = $PublisherBounds
        }
        $PublicationResult = Invoke-MrieHelperPublication `
            -SourceEnvelopePath $SourceEnvelopePath -Plan $PublisherPlan `
            -AttemptRoot $ActionRoot -WorkRoot $WorkRoot -DisposableRoot $DisposableRoot `
            -EvidenceRoot $EvidenceRoot -MonotonicDeadlineTicks $DeadlineTicks
        $PublicationResult = Get-StrictResultDictionary -Value $PublicationResult -Expected @(
            'status', 'result_path', 'result_byte_count', 'result_sha256',
            'expected_refusal', 'publication_outputs'
        ) -Label 'publisher result'
        [void] (Assert-ExecutorResultArtifact `
            -Result $PublicationResult `
            -ExpectedFinalPath ([string] $Plan.publication_manifest_path) `
            -ExpectedPendingPath ([string] $Plan.publication_manifest_pending_path) `
            -ArtifactKind 'PUBLICATION' `
            -ExpectedStatus 'INERT_PUBLICATION_PROVED' `
            -ExpectedRefusal $false `
            -ExpectedPayloadIdentities $SourcePayloadIdentities `
            -ExpectedSourcePath $SourceEnvelopePath `
            -ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) `
            -ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) `
            -ExpectedPublicationOutputs $ExpectedPublicationOutputs `
            -Label 'inert publisher result')
        if ($PublicationResult.status -cne 'INERT_PUBLICATION_PROVED' -or $PublicationResult.expected_refusal -ne $false) {
            throw (New-SourceToolchainRefusal 'INERT_PUBLISHER_RESULT' 'Inert publisher mechanics were not proved.')
        }
        $ExecutorResult = [ordered] @{
            publication = $PublicationResult
            raw_verification = $RawResult
            status = $ModeContract.expected_status
        }
    }
    elseif ($Mode -ceq 'RAW_STATIC_VERIFICATION') {
        $VerifierPlan = [ordered] @{
            action_id = $ActionId
            attempt_count = [int64] $AttemptCount
            bounds = $VerifierBounds
            expected_outcome = 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE'
            helper_contract = $Plan.helper_contract
            mode = $Mode
            result_path = [string] $Plan.raw_verification_result_path
            result_pending_path = [string] $Plan.raw_verification_result_pending_path
            schema_version = [string] $Plan.schema_version
            source_envelope_byte_count = [int64] $Plan.source_envelope_byte_count
            source_envelope_path = $SourceEnvelopePath
            source_envelope_sha256 = [string] $Plan.source_envelope_sha256
        }
        $RawResult = Invoke-MrieHelperRawVerification `
            -SourceEnvelopePath $SourceEnvelopePath -Plan $VerifierPlan `
            -AttemptRoot $ActionRoot -WorkRoot $WorkRoot -EvidenceRoot $EvidenceRoot `
            -MonotonicDeadlineTicks $DeadlineTicks
        $RawResult = Get-StrictResultDictionary -Value $RawResult -Expected @(
            'status', 'result_path', 'result_byte_count', 'result_sha256',
            'expected_refusal', 'payload_identities'
        ) -Label 'raw verifier result'
        [void] (Assert-ExecutorResultArtifact `
            -Result $RawResult `
            -ExpectedFinalPath ([string] $Plan.raw_verification_result_path) `
            -ExpectedPendingPath ([string] $Plan.raw_verification_result_pending_path) `
            -ArtifactKind 'RAW' `
            -ExpectedStatus 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' `
            -ExpectedRefusal $false `
            -ExpectedPayloadIdentities $SourcePayloadIdentities `
            -ExpectedSourcePath $SourceEnvelopePath `
            -ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) `
            -ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) `
            -Label 'raw verifier result')
        if ($RawResult.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or $RawResult.expected_refusal -ne $false) {
            throw (New-SourceToolchainRefusal 'RAW_VERIFIER_RESULT' 'Raw verifier did not produce its exact candidate.')
        }
        Assert-ExactPayloadIdentities -Value $RawResult.payload_identities -Expected $SourcePayloadIdentities -Label 'raw verifier payload_identities'
        $ExecutorResult = $RawResult
    }
    else {
        $ExpectedPublicationOutputs = @(
            [ordered] @{
                byte_count = [int64] $Plan.output_source_byte_count
                name = 'phase3d_cpython_native_metadata_helper.cs'
                path = [string] $Plan.output_source_path
                sha256 = [string] $Plan.output_source_sha256
            },
            [ordered] @{
                byte_count = [int64] $Plan.output_provenance_byte_count
                name = 'phase3d_cpython_native_metadata_helper_build_provenance.json'
                path = [string] $Plan.output_provenance_path
                sha256 = [string] $Plan.output_provenance_sha256
            },
            [ordered] @{
                byte_count = [int64] $Plan.output_binary_byte_count
                name = 'phase3d_cpython_native_metadata_helper.dll'
                path = [string] $Plan.output_binary_path
                sha256 = [string] $Plan.output_binary_sha256
            }
        )
        $PublisherPlan = [ordered] @{
            schema_version = 'mrie.phase3d.native_metadata_helper_source_publication_plan.v1'
            action_id = $ActionId
            attempt_count = [int64] $AttemptCount
            mode = $Mode
            source_envelope_path = $SourceEnvelopePath
            source_envelope_byte_count = [int64] $Plan.source_envelope_byte_count
            source_envelope_sha256 = [string] $Plan.source_envelope_sha256
            accepted_verification_result_path = [string] $Plan.accepted_verification_result_path
            accepted_verification_result_byte_count = [int64] $Plan.accepted_verification_result_byte_count
            accepted_verification_result_sha256 = [string] $Plan.accepted_verification_result_sha256
            accepted_entry_terminal_path = [string] $Plan.accepted_entry_terminal_path
            accepted_entry_terminal_byte_count = [int64] $Plan.accepted_entry_terminal_byte_count
            accepted_entry_terminal_sha256 = [string] $Plan.accepted_entry_terminal_sha256
            accepted_transport_terminal_path = [string] $Plan.accepted_transport_terminal_path
            accepted_transport_terminal_byte_count = [int64] $Plan.accepted_transport_terminal_byte_count
            accepted_transport_terminal_sha256 = [string] $Plan.accepted_transport_terminal_sha256
            accepted_helper_input_evidence_path = [string] $Plan.accepted_helper_input_evidence_path
            accepted_helper_input_evidence_byte_count = [int64] $Plan.accepted_helper_input_evidence_byte_count
            accepted_helper_input_evidence_sha256 = [string] $Plan.accepted_helper_input_evidence_sha256
            accepted_helper_input_status = [string] $Plan.accepted_helper_input_status
            source_payload_byte_count = [int64] $Plan.source_payload_byte_count
            source_payload_sha256 = [string] $Plan.source_payload_sha256
            binary_payload_byte_count = [int64] $Plan.binary_payload_byte_count
            binary_payload_sha256 = [string] $Plan.binary_payload_sha256
            provenance_payload_byte_count = [int64] $Plan.provenance_payload_byte_count
            provenance_payload_sha256 = [string] $Plan.provenance_payload_sha256
            output_source_path = [string] $Plan.output_source_path
            output_source_byte_count = [int64] $Plan.output_source_byte_count
            output_source_sha256 = [string] $Plan.output_source_sha256
            output_provenance_path = [string] $Plan.output_provenance_path
            output_provenance_byte_count = [int64] $Plan.output_provenance_byte_count
            output_provenance_sha256 = [string] $Plan.output_provenance_sha256
            output_binary_path = [string] $Plan.output_binary_path
            output_binary_byte_count = [int64] $Plan.output_binary_byte_count
            output_binary_sha256 = [string] $Plan.output_binary_sha256
            result_path = [string] $Plan.publication_manifest_path
            result_pending_path = [string] $Plan.publication_manifest_pending_path
            expected_outcome = 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE'
            bounds = $PublisherBounds
        }
        $PublicationResult = Invoke-MrieHelperPublication `
            -SourceEnvelopePath $SourceEnvelopePath -Plan $PublisherPlan `
            -AttemptRoot $ActionRoot -WorkRoot $WorkRoot -DisposableRoot $null `
            -EvidenceRoot $EvidenceRoot -MonotonicDeadlineTicks $DeadlineTicks
        $PublicationResult = Get-StrictResultDictionary -Value $PublicationResult -Expected @(
            'status', 'result_path', 'result_byte_count', 'result_sha256',
            'expected_refusal', 'publication_outputs'
        ) -Label 'publisher result'
        [void] (Assert-ExecutorResultArtifact `
            -Result $PublicationResult `
            -ExpectedFinalPath ([string] $Plan.publication_manifest_path) `
            -ExpectedPendingPath ([string] $Plan.publication_manifest_pending_path) `
            -ArtifactKind 'PUBLICATION' `
            -ExpectedStatus 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE' `
            -ExpectedRefusal $false `
            -ExpectedPayloadIdentities $SourcePayloadIdentities `
            -ExpectedSourcePath $SourceEnvelopePath `
            -ExpectedSourceByteCount ([int64] $Plan.source_envelope_byte_count) `
            -ExpectedSourceSha256 ([string] $Plan.source_envelope_sha256) `
            -ExpectedPublicationOutputs $ExpectedPublicationOutputs `
            -Label 'canonical publisher result')
        if ($PublicationResult.status -cne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE' -or $PublicationResult.expected_refusal -ne $false) {
            throw (New-SourceToolchainRefusal 'CANONICAL_PUBLISHER_RESULT' 'Publisher did not produce its exact completion result.')
        }
        $ExecutorResult = [ordered] @{
            publication = $PublicationResult
            status = $ModeContract.expected_status
        }
    }

    Assert-EntryWorkDeadline -Stage 'after executor return'
    $script:EntryOperationDeadlineMilliseconds = ([int64] $ModeContract.work_seconds + 300L) * 1000L
    $PlanAfter = Read-BoundedDirectFile -Path $PlanPath -MaximumBytes $MaximumPlanBytes -Label 'plan after executor'
    if (
        (Get-UpperSha256 -Bytes $PlanAfter) -cne $PlanSha256 -or
        -not (Test-ByteEquality -Left $PlanBytesBeforeClock -Right $PlanAfter)
    ) {
        throw (New-SourceToolchainRefusal 'PLAN_POST_EXECUTOR_DRIFT' 'Plan changed during execution.')
    }
    if ($null -ne $VerifierLease) { Assert-RetainedExecutorLeaseUnchanged -Lease $VerifierLease }
    if ($null -ne $PublisherLease) { Assert-RetainedExecutorLeaseUnchanged -Lease $PublisherLease }
    $EntryAfter = Read-BoundedDirectFile -Path $ObservedEntryPath -MaximumBytes $MaximumScriptBytes -Label 'entry point final'
    $TransportAfter = Read-BoundedDirectFile -Path $TransportPath -MaximumBytes 2097152L -Label 'transport final'
    if (
        (Get-UpperSha256 -Bytes $EntryAfter) -cne $EntryPointSha256 -or
        (Get-UpperSha256 -Bytes $TransportAfter) -cne $TransportSourceSha256
    ) { throw (New-SourceToolchainRefusal 'CODE_POST_EXECUTOR_DRIFT' 'Entry or transport changed during execution.') }

    $ExecutorIdentities = @()
    if ($null -ne $VerifierLease) {
        $ExecutorIdentities += ,([ordered] @{
            byte_count = [int64] $VerifierLease.byte_count
            path = [string] $VerifierLease.path
            role = [string] $VerifierLease.role
            sha256 = [string] $VerifierLease.sha256
        })
    }
    if ($null -ne $PublisherLease) {
        $ExecutorIdentities += ,([ordered] @{
            byte_count = [int64] $PublisherLease.byte_count
            path = [string] $PublisherLease.path
            role = [string] $PublisherLease.role
            sha256 = [string] $PublisherLease.sha256
        })
    }
    $LeaseCloseFailure = $null
    try {
        Close-SourceToolchainExecutorLeases `
            -VerifierLease $VerifierLease `
            -PublisherLease $PublisherLease `
            -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds
    }
    catch {
        $LeaseCloseFailure = $_.Exception
    }
    finally {
        $VerifierLease = $null
        $PublisherLease = $null
    }
    if ($null -ne $LeaseCloseFailure) {
        throw $LeaseCloseFailure
    }
    $Terminal = [ordered] @{
        action_id = $ActionId
        attempt_count = [int64] $AttemptCount
        candidate_disposition = 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
        completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
        disclosures = $ReducedAssuranceDisclosures
        elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
        entry_clock_acceptance = $EntryClockAcceptanceIdentity
        entry_clock_marker = $EntryClockMarkerIdentity
        entrypoint_sha256 = $EntryPointSha256
        executor_result = $ExecutorResult
        executor_source_identities = $ExecutorIdentities
        mode = $Mode
        plan_sha256 = $PlanSha256
        schema_version = 'mrie.phase3d.native_metadata_helper_source_entry_terminal.v1'
        status = $ModeContract.expected_status
        terminal_commit = [ordered] @{
            commit_semantics = 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION'
            final_path = $EntryTerminalPath
            pending_path = $EntryTerminalPendingPath
            synchronous_operation_preemption = $false
            terminal_commit_is_final_linearization = $false
        }
        transport_source_sha256 = $TransportSourceSha256
        work_deadline_seconds = [int64] $ModeContract.work_seconds
    }
    [void] (Write-StagedAtomicCreateOnceRecord `
        -PendingPath $EntryTerminalPendingPath `
        -FinalPath $EntryTerminalPath `
        -Record $Terminal `
        -PublicationDeadlineMilliseconds (($ModeContract.work_seconds + 270L) * 1000L) `
        -RecoveryDeadlineMilliseconds (($ModeContract.work_seconds + 300L) * 1000L) `
        -Label 'entry terminal')
    $EntryTerminalPublished = $true
    $ExitCode = 0
}
catch {
    $Failure = $_.Exception
    $script:EntryOperationDeadlineMilliseconds = ([int64] $ModeContract.work_seconds + 300L) * 1000L
    try {
        Close-SourceToolchainExecutorLeases `
            -VerifierLease $VerifierLease `
            -PublisherLease $PublisherLease `
            -DeadlineMilliseconds $script:EntryOperationDeadlineMilliseconds `
            -PreservePrimary
    }
    catch {
        # The original entry failure remains primary even if cleanup itself fails.
    }
    finally {
        $VerifierLease = $null
        $PublisherLease = $null
    }
    if ($null -ne $EntryTerminalPath -and -not $EntryTerminalPublished) {
        try {
            $FailureTerminal = [ordered] @{
                action_id = $ActionId
                attempt_count = [int64] $AttemptCount
                candidate_disposition = 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                completed_at_utc = [System.DateTime]::UtcNow.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
                disclosures = $ReducedAssuranceDisclosures
                elapsed_milliseconds = [int64] $Stopwatch.ElapsedMilliseconds
                entry_clock_acceptance = $EntryClockAcceptanceIdentity
                entry_clock_marker = $EntryClockMarkerIdentity
                error_detail = Get-SafeErrorText -Value $Failure.Message
                error_type = $Failure.GetType().FullName
                executor_result = $ExecutorResult
                mode = $Mode
                plan_sha256 = $PlanSha256
                schema_version = 'mrie.phase3d.native_metadata_helper_source_entry_terminal.v1'
                status = 'FAIL_CLOSED'
            }
            [void] (Write-StagedAtomicCreateOnceRecord `
                -PendingPath $EntryTerminalPendingPath `
                -FinalPath $EntryTerminalPath `
                -Record $FailureTerminal `
                -PublicationDeadlineMilliseconds (($ModeContract.work_seconds + 270L) * 1000L) `
                -RecoveryDeadlineMilliseconds (($ModeContract.work_seconds + 300L) * 1000L) `
                -Label 'entry failure terminal')
            $EntryTerminalPublished = $true
        }
        catch {
            # Missing or conflicting terminal evidence remains a hard refusal.
        }
    }
    [Console]::Error.WriteLine((Get-SafeErrorText -Value $Failure.Message))
    $ExitCode = 1
}
finally {
    $Stopwatch.Stop()
}

exit $ExitCode
