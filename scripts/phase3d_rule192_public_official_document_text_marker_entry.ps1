# MRIE Rule 192 inert Stage A fixed-marker entry point.
# DORMANT STATIC SOURCE ONLY. This file is not authority to run a process,
# contact a provider, perform a rehearsal, or consume Tier 1 authority. It is
# inert-only and emits no input-derived stdout or stderr content.

try {
    $script:Rule192MarkerStream = [System.Console]::OpenStandardOutput()
    $Rule192MarkerZero = [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,48,95,83,67,82,73,80,84,95,66,79,68,89,95,69,78,84,69,82,69,68,95,57,70,51,67,55,65,50,49,10)
    $script:Rule192MarkerStream.Write($Rule192MarkerZero, 0, $Rule192MarkerZero.Length)
    $script:Rule192MarkerStream.Flush()
    $script:Rule192MarkerStage = 0
    $Rule192MarkerZero = $null
}
catch {
    exit 70
}

function Write-MrieRule192Marker {
    param([int] $MarkerIndex)
    if ($MarkerIndex -lt 1 -or $MarkerIndex -gt 8 -or
        $script:Rule192MarkerStage -ne ($MarkerIndex - 1)) {
        throw [System.InvalidOperationException]::new('RULE192_MARKER_ORDER_REFUSED')
    }
    $MarkerBytes = switch ($MarkerIndex) {
        1 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,49,95,77,65,78,85,65,76,95,65,82,71,85,77,69,78,84,83,95,65,67,67,69,80,84,69,68,95,54,68,56,66,50,52,69,53,10); break }
        2 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,50,95,67,79,77,77,79,78,95,73,78,73,84,73,65,76,73,90,65,84,73,79,78,95,82,69,65,68,89,95,66,55,65,49,53,67,51,57,10); break }
        3 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,51,95,69,78,86,73,82,79,78,77,69,78,84,95,67,79,78,84,82,65,67,84,95,65,67,67,69,80,84,69,68,95,51,69,54,50,68,56,70,52,10); break }
        4 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,52,95,80,76,65,78,95,65,78,68,95,73,77,80,76,69,77,69,78,84,65,84,73,79,78,95,65,67,67,69,80,84,69,68,95,56,49,67,57,65,53,55,66,10); break }
        5 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,53,95,73,78,69,82,84,95,87,79,82,75,95,83,85,67,67,69,69,68,69,68,95,52,65,55,69,50,68,49,54,10); break }
        6 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,54,95,79,85,84,67,79,77,69,95,80,85,66,76,73,67,65,84,73,79,78,95,66,69,71,73,78,95,67,53,66,56,51,70,57,48,10); break }
        7 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,55,95,79,85,84,67,79,77,69,95,80,85,66,76,73,67,65,84,73,79,78,95,67,79,77,80,76,69,84,69,95,70,49,50,68,54,65,52,56,10); break }
        8 { [byte[]] @(77,82,73,69,95,82,85,76,69,49,57,49,95,86,49,95,48,56,95,67,79,78,84,82,79,76,76,69,68,95,82,69,84,85,82,78,95,82,69,65,68,89,95,55,50,69,52,66,57,67,49,10); break }
        default { throw [System.InvalidOperationException]::new('RULE192_MARKER_INDEX_REFUSED') }
    }
    $script:Rule192MarkerStream.Write($MarkerBytes, 0, $MarkerBytes.Length)
    $script:Rule192MarkerStream.Flush()
    $script:Rule192MarkerStage = $MarkerIndex
}

$script:EmergencyOutcomePublicationArmed = $false
$script:NormalOutcomePublicationReady = $false

function Publish-MrieStageAPrecommonFatalOutcome {
    param(
        [string] $EmergencyMode,
        [string] $EmergencyActionId,
        [string] $EmergencyAttempt,
        [string] $EmergencyPlanSha256
    )

    $EmergencyProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
    $EmergencyNamespaceRoot = [System.IO.Path]::Combine(
        $EmergencyProjectRoot,
        'reports',
        'phase3d-rule99-public-official-document-text'
    )
    $EmergencyDeadlineMilliseconds = 210000L
    $EmergencyMaximumOutcomeBytes = 262144L
    $EmergencyStopwatch = [System.Diagnostics.Stopwatch]::StartNew()

    $AssertEmergencyDeadline = {
        param([string] $Stage)
        if ($EmergencyStopwatch.ElapsedMilliseconds -ge $EmergencyDeadlineMilliseconds) {
            throw [System.InvalidOperationException]::new('COOPERATIVE_DEADLINE_EXPIRED')
        }
    }

    $CloseEmergencyDisposable = {
        param(
            [AllowNull()][object] $Disposable,
            [string] $Label,
            [ref] $Primary
        )
        if ($null -eq $Disposable) { return }
        $CleanupFailure = $null
        try { & $AssertEmergencyDeadline ($Label + '_DISPOSE_BEFORE') }
        catch { $CleanupFailure = $_ }
        try { $Disposable.Dispose() }
        catch { if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }
        try { & $AssertEmergencyDeadline ($Label + '_DISPOSE_AFTER') }
        catch { if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }
        if ($null -ne $CleanupFailure -and $null -eq $Primary.Value) {
            $Primary.Value = $CleanupFailure
        }
    }

    $GetEmergencySha256 = {
        param([byte[]] $Bytes)
        $Hasher = $null
        $HashFailure = $null
        $HashText = $null
        try { & $AssertEmergencyDeadline 'EMERGENCY_SHA256_BEFORE' }
        catch { $HashFailure = $_ }
        if ($null -eq $HashFailure) {
            try {
                $Hasher = [System.Security.Cryptography.SHA256]::Create()
                $Digest = $Hasher.ComputeHash($Bytes)
                $Builder = [System.Text.StringBuilder]::new(64)
                foreach ($Byte in $Digest) { [void] $Builder.Append($Byte.ToString('X2')) }
                $HashText = $Builder.ToString()
            }
            catch { $HashFailure = $_ }
        }
        & $CloseEmergencyDisposable $Hasher 'EMERGENCY_SHA256' ([ref] $HashFailure)
        try { & $AssertEmergencyDeadline 'EMERGENCY_SHA256_AFTER' }
        catch { if ($null -eq $HashFailure) { $HashFailure = $_ } }
        if ($null -ne $HashFailure) { throw $HashFailure }
        return $HashText
    }

    $AssertEmergencyDirectDirectory = {
        param([string] $Candidate)
        & $AssertEmergencyDeadline 'EMERGENCY_DIRECTORY_NORMALIZE_BEFORE'
        $Full = [System.IO.Path]::GetFullPath($Candidate)
        if (-not [string]::Equals($Full, $Candidate, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw [System.InvalidOperationException]::new('NONCANONICAL_PATH')
        }
        $RootWithSlash = $EmergencyProjectRoot + [System.IO.Path]::DirectorySeparatorChar
        if (-not [string]::Equals($Full, $EmergencyProjectRoot, [System.StringComparison]::OrdinalIgnoreCase) -and
            -not $Full.StartsWith($RootWithSlash, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw [System.InvalidOperationException]::new('PATH_ESCAPE')
        }
        & $AssertEmergencyDeadline 'EMERGENCY_DIRECTORY_NORMALIZE_AFTER'

        & $AssertEmergencyDeadline 'EMERGENCY_ROOT_PROBE_BEFORE'
        $RootInfo = [System.IO.DirectoryInfo]::new($EmergencyProjectRoot)
        if (-not $RootInfo.Exists -or
            (($RootInfo.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)) {
            throw [System.InvalidOperationException]::new('PROJECT_ROOT_NOT_DIRECT')
        }
        & $AssertEmergencyDeadline 'EMERGENCY_ROOT_PROBE_AFTER'

        $Relative = $Full.Substring($EmergencyProjectRoot.Length).TrimStart('\')
        $Current = $EmergencyProjectRoot
        foreach ($Part in $Relative.Split([System.IO.Path]::DirectorySeparatorChar)) {
            if ([string]::IsNullOrEmpty($Part)) { continue }
            $Current = [System.IO.Path]::Combine($Current, $Part)
            & $AssertEmergencyDeadline 'EMERGENCY_DIRECTORY_COMPONENT_PROBE_BEFORE'
            $Info = [System.IO.DirectoryInfo]::new($Current)
            if (-not $Info.Exists -or
                (($Info.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)) {
                throw [System.InvalidOperationException]::new('DIRECT_DIRECTORY_REQUIRED')
            }
            & $AssertEmergencyDeadline 'EMERGENCY_DIRECTORY_COMPONENT_PROBE_AFTER'
        }
        return $Full
    }

    $AssertEmergencyLeafAbsent = {
        param([string] $Candidate, [string] $Label)
        & $AssertEmergencyDeadline ($Label + '_ABSENCE_PROBE_BEFORE')
        if ([System.IO.File]::Exists($Candidate) -or [System.IO.Directory]::Exists($Candidate)) {
            throw [System.InvalidOperationException]::new('PUBLICATION_COLLISION')
        }
        & $AssertEmergencyDeadline ($Label + '_ABSENCE_PROBE_AFTER')
    }

    $AssertEmergencyDirectFile = {
        param([string] $Candidate, [string] $Label)
        [void] (& $AssertEmergencyDirectDirectory ([System.IO.Path]::GetDirectoryName($Candidate)))
        & $AssertEmergencyDeadline ($Label + '_DIRECT_FILE_PROBE_BEFORE')
        $Info = [System.IO.FileInfo]::new($Candidate)
        if (-not $Info.Exists -or
            (($Info.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)) {
            throw [System.InvalidOperationException]::new('DIRECT_FILE_REQUIRED')
        }
        & $AssertEmergencyDeadline ($Label + '_DIRECT_FILE_PROBE_AFTER')
    }

    $ReadEmergencyDirectFile = {
        param([string] $Candidate, [string] $Label)
        & $AssertEmergencyDirectFile $Candidate $Label
        $Stream = $null
        $ReadFailure = $null
        $Bytes = $null
        try {
            & $AssertEmergencyDeadline ($Label + '_OPEN_BEFORE')
            $Stream = [System.IO.FileStream]::new(
                $Candidate,
                [System.IO.FileMode]::Open,
                [System.IO.FileAccess]::Read,
                [System.IO.FileShare]::Read,
                4096,
                [System.IO.FileOptions]::SequentialScan
            )
            & $AssertEmergencyDeadline ($Label + '_OPEN_AFTER')
            if ($Stream.Length -le 0L -or
                $Stream.Length -gt $EmergencyMaximumOutcomeBytes -or
                $Stream.Length -gt [int]::MaxValue) {
                throw [System.InvalidOperationException]::new('FILE_BOUND_REFUSED')
            }
            $Bytes = [byte[]]::new([int] $Stream.Length)
            $Offset = 0
            while ($Offset -lt $Bytes.Length) {
                $Count = [Math]::Min(65536, $Bytes.Length - $Offset)
                & $AssertEmergencyDeadline ($Label + '_READ_BEFORE')
                $Read = $Stream.Read($Bytes, $Offset, $Count)
                & $AssertEmergencyDeadline ($Label + '_READ_AFTER')
                if ($Read -le 0) { throw [System.InvalidOperationException]::new('PREMATURE_FILE_EOF') }
                $Offset += $Read
            }
            & $AssertEmergencyDeadline ($Label + '_EOF_BEFORE')
            if ($Stream.ReadByte() -ne -1) {
                throw [System.InvalidOperationException]::new('EXCESS_FILE_BYTES')
            }
            & $AssertEmergencyDeadline ($Label + '_EOF_AFTER')
            & $AssertEmergencyDirectFile $Candidate $Label
        }
        catch { $ReadFailure = $_ }
        finally { & $CloseEmergencyDisposable $Stream ($Label + '_STREAM') ([ref] $ReadFailure) }
        if ($null -ne $ReadFailure) { throw $ReadFailure }
        $Hash = & $GetEmergencySha256 $Bytes
        return [ordered]@{
            byte_count = [int64] $Bytes.Length
            sha256 = $Hash
        }
    }

    try {
        if ($EmergencyMode -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL' -or
            $EmergencyActionId -cnotmatch '^[0-9a-f]{32}$' -or
            $EmergencyAttempt -cne 'attempt-000001' -or
            $EmergencyPlanSha256 -cnotmatch '^[0-9A-F]{64}$') {
            throw [System.InvalidOperationException]::new('EMERGENCY_INPUT_BINDING_INVALID')
        }

        $Slug = 'inert-official-document-text-rehearsal'
        $ActionRoot = [System.IO.Path]::Combine(
            $EmergencyNamespaceRoot,
            'actions',
            $Slug,
            $EmergencyActionId,
            $EmergencyAttempt
        )
        $EvidenceRoot = [System.IO.Path]::Combine($ActionRoot, 'evidence')
        $OutcomePath = [System.IO.Path]::Combine($EvidenceRoot, 'entry-outcome.json')
        $PendingPath = $OutcomePath + '.pending'
        [void] (& $AssertEmergencyDirectDirectory $EvidenceRoot)

        & $AssertEmergencyDeadline 'EMERGENCY_ENTRY_BINDING_READ_BEFORE'
        $EntryBinding = [string] [Environment]::GetEnvironmentVariable(
            'MRIE_RULE99_STAGEA_ENTRY_SHA256',
            'Process'
        )
        & $AssertEmergencyDeadline 'EMERGENCY_ENTRY_BINDING_READ_AFTER'
        & $AssertEmergencyDeadline 'EMERGENCY_TRANSPORT_BINDING_READ_BEFORE'
        $TransportBinding = [string] [Environment]::GetEnvironmentVariable(
            'MRIE_RULE99_STAGEA_TRANSPORT_SHA256',
            'Process'
        )
        & $AssertEmergencyDeadline 'EMERGENCY_TRANSPORT_BINDING_READ_AFTER'
        $RefusalCode = 'STAGE_A_UNCLASSIFIED_REFUSAL'
        if ($EntryBinding -cnotmatch '^[0-9A-F]{64}$' -or
            $TransportBinding -cnotmatch '^[0-9A-F]{64}$') {
            $EntryBinding = 'NOT_APPLICABLE'
            $TransportBinding = 'NOT_APPLICABLE'
            $RefusalCode = 'LAUNCH_SHA256_BINDING_INVALID'
        }

        $AuthorityDisposition = 'NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT'
        $ContactPhase = 'INERT_FIXTURE_ONLY'
        $RetrievalClockAssurance = 'NOT_APPLICABLE'
        $RetrievalTimeDisposition = 'NOT_APPLICABLE'

        $OutcomeJson = (
            '{"action_id":"' + $EmergencyActionId +
            '","actual_name_count":-1' +
            ',"attempt":"' + $EmergencyAttempt +
            '","authority_consumed":false' +
            ',"authority_disposition":"' + $AuthorityDisposition +
            '","cleanup_disposition":"CLEANUP_COMPLETE"' +
            ',"contact_phase":"' + $ContactPhase +
            '","content_encoding":"NOT_OBSERVED"' +
            ',"content_length":0' +
            ',"content_type":"NOT_OBSERVED"' +
            ',"entry_sha256":"' + $EntryBinding +
            '","entry_status":"ENTRY_REFUSED"' +
            ',"environment_validation_disposition":"NOT_REACHED"' +
            ',"environment_values_persisted":false' +
            ',"evidence_byte_count":0' +
            ',"evidence_path":""' +
            ',"evidence_sha256":"NOT_APPLICABLE"' +
            ',"expected_name_count":22' +
            ',"intent_byte_count":0' +
            ',"intent_path":""' +
            ',"intent_sha256":"NOT_APPLICABLE"' +
            ',"missing_names":[]' +
            ',"mode":"' + $EmergencyMode +
            '","observed_status_code":0' +
            ',"plan_sha256":"' + $EmergencyPlanSha256 +
            '","refusal_code":"' + $RefusalCode +
            '","retrieval_clock_assurance":"' + $RetrievalClockAssurance +
            '","retrieval_time_disposition":"' + $RetrievalTimeDisposition +
            '","retrieval_time_utc":""' +
            ',"schema":"mrie.rule99.public_official_document_text.entry_outcome.v3"' +
            ',"surplus_names":[]' +
            ',"terminal_ownership":"OUTER_TRANSPORT_SOLE_OWNER"' +
            ',"transport_sha256":"' + $TransportBinding +
            '","value_drift_names":[]}'
        )
        $Utf8NoBomStrict = [System.Text.UTF8Encoding]::new($false, $true)
        $OutcomeBytes = $Utf8NoBomStrict.GetBytes($OutcomeJson + "`n")
        if ($OutcomeBytes.Length -le 0 -or $OutcomeBytes.Length -gt $EmergencyMaximumOutcomeBytes) {
            throw [System.InvalidOperationException]::new('PUBLICATION_BOUND_REFUSED')
        }
        $ExpectedHash = & $GetEmergencySha256 $OutcomeBytes

        [void] (& $AssertEmergencyDirectDirectory $EvidenceRoot)
        & $AssertEmergencyLeafAbsent $PendingPath 'EMERGENCY_PENDING_INITIAL'
        & $AssertEmergencyLeafAbsent $OutcomePath 'EMERGENCY_FINAL_INITIAL'

        $PendingStream = $null
        $PublicationFailure = $null
        try {
            & $AssertEmergencyDeadline 'EMERGENCY_CREATE_BEFORE'
            $PendingStream = [System.IO.FileStream]::new(
                $PendingPath,
                [System.IO.FileMode]::CreateNew,
                [System.IO.FileAccess]::ReadWrite,
                [System.IO.FileShare]::None,
                4096,
                [System.IO.FileOptions]::WriteThrough
            )
            & $AssertEmergencyDeadline 'EMERGENCY_CREATE_AFTER'
            $Offset = 0
            while ($Offset -lt $OutcomeBytes.Length) {
                $Count = [Math]::Min(65536, $OutcomeBytes.Length - $Offset)
                & $AssertEmergencyDeadline 'EMERGENCY_WRITE_BEFORE'
                $PendingStream.Write($OutcomeBytes, $Offset, $Count)
                & $AssertEmergencyDeadline 'EMERGENCY_WRITE_AFTER'
                $Offset += $Count
            }
            & $AssertEmergencyDeadline 'EMERGENCY_FLUSH_BEFORE'
            $PendingStream.Flush($true)
            & $AssertEmergencyDeadline 'EMERGENCY_FLUSH_AFTER'
        }
        catch { $PublicationFailure = $_ }
        finally {
            & $CloseEmergencyDisposable $PendingStream 'EMERGENCY_PENDING' ([ref] $PublicationFailure)
        }
        if ($null -ne $PublicationFailure) { throw $PublicationFailure }

        $PendingReadback = & $ReadEmergencyDirectFile $PendingPath 'EMERGENCY_PENDING_READBACK'
        if ($PendingReadback.byte_count -ne $OutcomeBytes.Length -or
            $PendingReadback.sha256 -cne $ExpectedHash) {
            throw [System.InvalidOperationException]::new('PENDING_READBACK_MISMATCH')
        }

        [void] (& $AssertEmergencyDirectDirectory $EvidenceRoot)
        & $AssertEmergencyDirectFile $PendingPath 'EMERGENCY_PENDING_PREMOVE'
        & $AssertEmergencyLeafAbsent $OutcomePath 'EMERGENCY_FINAL_PREMOVE'
        & $AssertEmergencyDeadline 'EMERGENCY_MOVE_BEFORE'
        [System.IO.File]::Move($PendingPath, $OutcomePath)
        & $AssertEmergencyDeadline 'EMERGENCY_MOVE_AFTER'
        & $AssertEmergencyLeafAbsent $PendingPath 'EMERGENCY_PENDING_POSTMOVE'
        & $AssertEmergencyDirectFile $OutcomePath 'EMERGENCY_FINAL_POSTMOVE'

        $FinalReadback = & $ReadEmergencyDirectFile $OutcomePath 'EMERGENCY_FINAL_READBACK'
        if ($FinalReadback.byte_count -ne $OutcomeBytes.Length -or
            $FinalReadback.sha256 -cne $ExpectedHash) {
            throw [System.InvalidOperationException]::new('FINAL_READBACK_MISMATCH')
        }
        & $AssertEmergencyLeafAbsent $PendingPath 'EMERGENCY_PENDING_FINAL'
        return $RefusalCode
    }
    finally {
        $EmergencyStopwatch.Stop()
    }
}

try {
$RawEntryArguments = @($args)
if ($RawEntryArguments.Count -ne 8) {
    throw [System.InvalidOperationException]::new('STAGE_A_UNCLASSIFIED_REFUSAL')
}
for ($ArgumentIndex = 0; $ArgumentIndex -lt 8; $ArgumentIndex++) {
    if ($RawEntryArguments[$ArgumentIndex] -isnot [string]) {
        throw [System.InvalidOperationException]::new('STAGE_A_UNCLASSIFIED_REFUSAL')
    }
}
if (
    $RawEntryArguments[0] -cne '-Mode' -or
    $RawEntryArguments[2] -cne '-ActionId' -or
    $RawEntryArguments[4] -cne '-Attempt' -or
    $RawEntryArguments[6] -cne '-PlanSha256'
) {
    throw [System.InvalidOperationException]::new('STAGE_A_UNCLASSIFIED_REFUSAL')
}
if (
    $RawEntryArguments[1] -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL' -or
    $RawEntryArguments[3] -cnotmatch '^[0-9a-f]{32}$' -or
    $RawEntryArguments[5] -cne 'attempt-000001' -or
    $RawEntryArguments[7] -cnotmatch '^[0-9A-F]{64}$'
) {
    throw [System.InvalidOperationException]::new('STAGE_A_UNCLASSIFIED_REFUSAL')
}
$Mode = $RawEntryArguments[1]
$ActionId = $RawEntryArguments[3]
$Attempt = $RawEntryArguments[5]
$PlanSha256 = $RawEntryArguments[7]
$RawEntryArguments = $null
$script:EmergencyOutcomePublicationArmed = $true
Write-MrieRule192Marker 1

$script:PSModuleAutoLoadingPreference = 'None'
$global:PSModuleAutoLoadingPreference = 'None'
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$ProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$EntryPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_rule192_public_official_document_text_marker_entry.ps1'
)
$TransportPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_rule192_public_official_document_text_marker_transport.mjs'
)
$FixturePath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'tests',
    'fixtures',
    'phase3d_rule99_public_official_document_text_inert_response.v1.json'
)
$NamespaceRoot = [System.IO.Path]::Combine(
    $ProjectRoot,
    'reports',
    'phase3d-rule99-public-official-document-text'
)
$MaximumPlanBytes = 131072L
$MaximumUriAsciiBytes = 4096L
$MaximumResponseHeaderBytes = 65536L
$MaximumBodyBytes = 1048576L
$MaximumReadBufferBytes = 65536L
$MaximumTerminalBytes = 262144L
$PublicationDeadlineMilliseconds = 210000L
$WorkDeadlineMilliseconds = 180000L
$ConnectorOperation = 'SYSTEM_NET_HTTP_HTTP11_GET_RESPONSE_HEADERS_READ_EXACT_BODY'
$RequestSchema = 'mrie.rule99.public_official_document_text.request.v1'
$ResponseSchema = 'mrie.rule99.public_official_document_text.response_metadata.v1'
$IntentSchema = 'mrie.rule99.public_official_document_text.source_intent.v1'
$ReturnedTextSchema = 'mrie.rule99.public_official_document_text.returned_text.v1'
$OutcomeSchema = 'mrie.rule99.public_official_document_text.entry_outcome.v3'
$TerminalSchema = 'mrie.rule192.public_official_document_text.marker_terminal.v1'
$MarkerSchema = 'mrie.rule192.public_official_document_text.entry_marker.v1'
$MarkerAggregateByteCount = 489L
$MarkerAggregateSha256 = '9FCB7C873A54B50F8FA6D052325F75209BF23BC9CDC0A42048618BAA73F50760'
$MarkerCount = 9L
$RedirectPolicy = 'REFUSE_ALL_REDIRECTS_AND_CROSS_ORIGIN'
$ExactExclusions = @(
    'AUTHENTICATED_OR_PRIVATE_SURFACE',
    'ACCOUNT_TENANT_PROJECT_REPOSITORY_OR_USER_DATA',
    'DISCOVERY_SEARCH_LISTING_PAGINATION_OR_METADATA_LOOKUP',
    'REDIRECT_CROSS_ORIGIN_RETRY_FALLBACK_OR_ALTERNATE_OBJECT',
    'PACKAGE_SOURCE_ATTACHMENT_ARTIFACT_OR_BUILD_OUTPUT_BYTES',
    'ACCOUNT_QUALIFICATION_BUILD_PACKAGE_RETURN_OR_PROVIDER_SELECTION'
)
$ExactTerminalStates = @(
    'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL_CANDIDATE',
    'RULE99_PUBLIC_OFFICIAL_DOCUMENT_EVIDENCE_CANDIDATE',
    'REFUSED'
)
$Stopwatch = $null
$Utf8NoBomStrict = [System.Text.UTF8Encoding]::new($false, $true)
$Failure = $null
$OutcomeAttempted = $false
$AuthorityConsumed = $false
$AuthorityDisposition = 'NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT'
$ContactPhase = 'INERT_FIXTURE_ONLY'
$EvidenceIdentity = $null
$IntentIdentity = $null
$RetrievalTime = $null
$RetrievalTimeDisposition = 'NOT_APPLICABLE'
$RetrievalClockAssurance = 'NOT_APPLICABLE'
$ObservedStatusCode = 0L
$ObservedContentLength = 0L
$ObservedContentType = 'NOT_OBSERVED'
$ObservedContentEncoding = 'NOT_OBSERVED'
$FixtureStream = $null
$CleanupFailureObserved = $false
$EnvironmentValidationDisposition = 'NOT_REACHED'
$ExpectedEnvironmentNameCount = 22L
$ActualEnvironmentNameCount = -1L
$MissingEnvironmentNames = [string[]] @()
$SurplusEnvironmentNames = [string[]] @()
$ValueDriftEnvironmentNames = [string[]] @()
$EnvironmentValuesPersisted = $false
$RawLaunchEntrySha256Binding = [string] [Environment]::GetEnvironmentVariable(
    'MRIE_RULE99_STAGEA_ENTRY_SHA256',
    'Process'
)
$RawLaunchTransportSha256Binding = [string] [Environment]::GetEnvironmentVariable(
    'MRIE_RULE99_STAGEA_TRANSPORT_SHA256',
    'Process'
)
$LaunchEntrySha256Binding = 'NOT_APPLICABLE'
$LaunchTransportSha256Binding = 'NOT_APPLICABLE'

function New-MrieStageARefusal {
    param([string] $Code)
    if ($Code -notmatch '^[A-Z0-9_]{1,96}$') {
        $Code = 'UNNORMALIZED_REFUSAL'
    }
    $Exception = [System.InvalidOperationException]::new($Code)
    $Exception.Data['mrie_code'] = $Code
    return $Exception
}

function Get-MrieStageACode {
    param([AllowNull()][object] $Value)
    if ($null -ne $Value -and $null -ne $Value.Exception) {
        $Candidate = [string] $Value.Exception.Data['mrie_code']
        if ($Candidate -match '^[A-Z0-9_]{1,96}$') { return $Candidate }
    }
    return 'STAGE_A_UNCLASSIFIED_REFUSAL'
}

function Assert-MrieStageADeadline {
    param([int64] $LimitMilliseconds, [string] $Stage)
    if ($LimitMilliseconds -le 0L -or $Stopwatch.ElapsedMilliseconds -ge $LimitMilliseconds) {
        throw (New-MrieStageARefusal 'COOPERATIVE_DEADLINE_EXPIRED')
    }
}

function Test-MrieStageAInteger {
    param([AllowNull()][object] $Value)
    return ($Value -is [byte] -or $Value -is [int16] -or $Value -is [int32] -or $Value -is [int64])
}

function Assert-MrieStageAString {
    param([AllowNull()][object] $Value, [string] $Label)
    if ($Value -isnot [string]) { throw (New-MrieStageARefusal ($Label + '_NOT_STRING')) }
}

function Assert-MrieStageAInteger {
    param([AllowNull()][object] $Value, [string] $Label)
    if (-not (Test-MrieStageAInteger $Value)) { throw (New-MrieStageARefusal ($Label + '_NOT_INTEGER')) }
}

function Assert-MrieExactStringArray {
    param([AllowNull()][object] $Value, [string[]] $Expected, [string] $Label)
    if ($Value -isnot [System.Array] -or $Value.Length -ne $Expected.Length) {
        throw (New-MrieStageARefusal ($Label + '_MISMATCH'))
    }
    for ($Index = 0; $Index -lt $Expected.Length; $Index++) {
        if ($Value[$Index] -isnot [string] -or $Value[$Index] -cne $Expected[$Index]) {
            throw (New-MrieStageARefusal ($Label + '_MISMATCH'))
        }
    }
}

function Close-MrieStageADisposable {
    param(
        [AllowNull()][object] $Disposable,
        [string] $Label,
        [ref] $Primary,
        [int64] $DeadlineMilliseconds
    )
    if ($null -eq $Disposable) { return }
    $CleanupFailure = $null
    try { Assert-MrieStageADeadline $DeadlineMilliseconds ($Label + '_DISPOSE_BEFORE') }
    catch { $CleanupFailure = $_; $script:CleanupFailureObserved = $true }
    try { $Disposable.Dispose() }
    catch { $script:CleanupFailureObserved = $true; if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }
    try { Assert-MrieStageADeadline $DeadlineMilliseconds ($Label + '_DISPOSE_AFTER') }
    catch { $script:CleanupFailureObserved = $true; if ($null -eq $CleanupFailure) { $CleanupFailure = $_ } }
    if ($null -ne $CleanupFailure -and $null -eq $Primary.Value) {
        $Primary.Value = $CleanupFailure
    }
}

function Get-MrieUpperSha256 {
    param([byte[]] $Bytes, [int64] $DeadlineMilliseconds)
    $Hasher = $null
    $LocalFailure = $null
    $Result = $null
    try { Assert-MrieStageADeadline $DeadlineMilliseconds 'SHA256_BEFORE' }
    catch { $LocalFailure = $_ }
    if ($null -eq $LocalFailure) {
        try {
            $Hasher = [System.Security.Cryptography.SHA256]::Create()
            $Digest = $Hasher.ComputeHash($Bytes)
            $Builder = [System.Text.StringBuilder]::new(64)
            foreach ($Byte in $Digest) { [void] $Builder.Append($Byte.ToString('X2')) }
            $Result = $Builder.ToString()
        }
        catch { $LocalFailure = $_ }
    }
    Close-MrieStageADisposable $Hasher 'SHA256' ([ref] $LocalFailure) $DeadlineMilliseconds
    try { Assert-MrieStageADeadline $DeadlineMilliseconds 'SHA256_AFTER' }
    catch { if ($null -eq $LocalFailure) { $LocalFailure = $_ } }
    if ($null -ne $LocalFailure) { throw $LocalFailure }
    return $Result
}

function ConvertTo-MrieStageAPlainValue {
    param([AllowNull()][object] $Value, [int] $Depth = 0)
    if ($Depth -gt 32) { throw (New-MrieStageARefusal 'JSON_DEPTH_EXCEEDED') }
    if ($null -eq $Value) { return $null }
    if ($Value -is [string] -or $Value -is [bool] -or
        $Value -is [byte] -or $Value -is [int16] -or $Value -is [int32] -or $Value -is [int64]) {
        return $Value
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $Result = [ordered]@{}
        foreach ($Key in $Value.Keys) {
            if ($Key -isnot [string]) { throw (New-MrieStageARefusal 'JSON_NONSTRING_KEY') }
            $Result[[string] $Key] = ConvertTo-MrieStageAPlainValue $Value[$Key] ($Depth + 1)
        }
        return $Result
    }
    if ($Value -is [System.Array] -or $Value -is [System.Collections.IList]) {
        $Items = [System.Collections.Generic.List[object]]::new()
        foreach ($Item in $Value) {
            [void] $Items.Add((ConvertTo-MrieStageAPlainValue $Item ($Depth + 1)))
        }
        return $Items.ToArray()
    }
    if ($Value -is [System.Management.Automation.PSCustomObject]) {
        $Result = [ordered]@{}
        foreach ($Property in $Value.PSObject.Properties) {
            $Result[$Property.Name] = ConvertTo-MrieStageAPlainValue $Property.Value ($Depth + 1)
        }
        return $Result
    }
    throw (New-MrieStageARefusal 'JSON_UNSUPPORTED_VALUE')
}

function ConvertTo-MrieStageAJsonStringLiteral {
    param([string] $Value)
    $Builder = [System.Text.StringBuilder]::new()
    [void] $Builder.Append('"')
    foreach ($Character in $Value.ToCharArray()) {
        $Code = [int] $Character
        switch ($Code) {
            34 { [void] $Builder.Append('\"'); continue }
            92 { [void] $Builder.Append('\\'); continue }
            8 { [void] $Builder.Append('\b'); continue }
            9 { [void] $Builder.Append('\t'); continue }
            10 { [void] $Builder.Append('\n'); continue }
            12 { [void] $Builder.Append('\f'); continue }
            13 { [void] $Builder.Append('\r'); continue }
        }
        if ($Code -lt 32 -or $Code -gt 126) { [void] $Builder.Append(('\u{0:x4}' -f $Code)); continue }
        [void] $Builder.Append($Character)
    }
    [void] $Builder.Append('"')
    return $Builder.ToString()
}

function ConvertTo-MrieStageACanonicalJsonText {
    param([AllowNull()][object] $Value, [int] $Depth = 0)
    if ($Depth -gt 32) { throw (New-MrieStageARefusal 'JSON_DEPTH_EXCEEDED') }
    if ($null -eq $Value) { return 'null' }
    if ($Value -is [string]) { return ConvertTo-MrieStageAJsonStringLiteral $Value }
    if ($Value -is [bool]) { if ($Value) { return 'true' } else { return 'false' } }
    if ($Value -is [byte] -or $Value -is [int16] -or $Value -is [int32] -or $Value -is [int64]) {
        return ([System.Convert]::ToString($Value, [System.Globalization.CultureInfo]::InvariantCulture))
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $Keys = [string[]] @($Value.Keys | ForEach-Object { [string] $_ })
        [System.Array]::Sort($Keys, [System.StringComparer]::Ordinal)
        $Members = [System.Collections.Generic.List[string]]::new()
        foreach ($Key in $Keys) {
            [void] $Members.Add(
                (ConvertTo-MrieStageAJsonStringLiteral $Key) + ':' +
                (ConvertTo-MrieStageACanonicalJsonText $Value[$Key] ($Depth + 1))
            )
        }
        return '{' + [string]::Join(',', $Members.ToArray()) + '}'
    }
    if ($Value -is [System.Array] -or $Value -is [System.Collections.IList]) {
        $Members = [System.Collections.Generic.List[string]]::new()
        foreach ($Item in $Value) {
            [void] $Members.Add((ConvertTo-MrieStageACanonicalJsonText $Item ($Depth + 1)))
        }
        return '[' + [string]::Join(',', $Members.ToArray()) + ']'
    }
    throw (New-MrieStageARefusal 'JSON_UNSUPPORTED_VALUE')
}

function ConvertFrom-MrieStageACanonicalJsonBytes {
    param([byte[]] $Bytes, [string] $Label)
    $Primary = $null
    $Plain = $null
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Label + '_CANONICAL_PARSE_BEFORE') }
    catch { $Primary = $_ }
    if ($null -eq $Primary) {
        try {
            if ($Bytes.Length -le 0) { throw (New-MrieStageARefusal 'EMPTY_CANONICAL_JSON') }
            if ($Bytes.Length -ge 3 -and $Bytes[0] -eq 239 -and $Bytes[1] -eq 187 -and $Bytes[2] -eq 191) {
                throw (New-MrieStageARefusal 'UTF8_BOM_REFUSED')
            }
            try { $Text = $Utf8NoBomStrict.GetString($Bytes) }
            catch { throw (New-MrieStageARefusal 'MALFORMED_UTF8') }
            try { $Parsed = ConvertFrom-Json -InputObject $Text -ErrorAction Stop }
            catch { throw (New-MrieStageARefusal 'MALFORMED_JSON') }
            $Plain = ConvertTo-MrieStageAPlainValue $Parsed
            $Canonical = ConvertTo-MrieStageACanonicalJsonText $Plain
            $CanonicalBytes = $Utf8NoBomStrict.GetBytes($Canonical + "`n")
            if ($CanonicalBytes.Length -ne $Bytes.Length) { throw (New-MrieStageARefusal 'NONCANONICAL_JSON') }
            for ($Index = 0; $Index -lt $Bytes.Length; $Index++) {
                if ($Bytes[$Index] -ne $CanonicalBytes[$Index]) { throw (New-MrieStageARefusal 'NONCANONICAL_JSON') }
            }
        }
        catch { $Primary = $_ }
    }
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Label + '_CANONICAL_PARSE_AFTER') }
    catch { if ($null -eq $Primary) { $Primary = $_ } }
    if ($null -ne $Primary) { throw $Primary }
    return $Plain
}

function Assert-MrieExactKeys {
    param([System.Collections.IDictionary] $Value, [string[]] $Expected, [string] $Label)
    if ($null -eq $Value) { throw (New-MrieStageARefusal 'INVALID_OBJECT') }
    $Actual = [string[]] @($Value.Keys | ForEach-Object { [string] $_ })
    [System.Array]::Sort($Actual, [System.StringComparer]::Ordinal)
    $Wanted = [string[]] $Expected.Clone()
    [System.Array]::Sort($Wanted, [System.StringComparer]::Ordinal)
    if ($Actual.Length -ne $Wanted.Length) { throw (New-MrieStageARefusal 'UNKNOWN_OR_MISSING_MEMBER') }
    for ($Index = 0; $Index -lt $Actual.Length; $Index++) {
        if (-not [string]::Equals($Actual[$Index], $Wanted[$Index], [System.StringComparison]::Ordinal)) {
            throw (New-MrieStageARefusal 'UNKNOWN_OR_MISSING_MEMBER')
        }
    }
}

function Get-MrieNormalizedInRootPath {
    param([string] $Candidate, [bool] $AllowRoot = $false)
    if ([string]::IsNullOrEmpty($Candidate) -or $Candidate.IndexOf([char] 0) -ge 0) {
        throw (New-MrieStageARefusal 'INVALID_PATH')
    }
    if ($Candidate.StartsWith('\\', [System.StringComparison]::Ordinal) -or
        $Candidate.StartsWith('\\?\', [System.StringComparison]::Ordinal) -or
        $Candidate.StartsWith('\\.\', [System.StringComparison]::Ordinal) -or
        $Candidate.IndexOf('*') -ge 0 -or $Candidate.IndexOf('?') -ge 0 -or
        $Candidate.IndexOf(':', 3) -ge 0) {
        throw (New-MrieStageARefusal 'DEVICE_UNC_ADS_OR_WILDCARD_PATH_REFUSED')
    }
    $Full = [System.IO.Path]::GetFullPath($Candidate)
    if (-not [string]::Equals($Full, $Candidate, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-MrieStageARefusal 'NONCANONICAL_PATH')
    }
    $RootWithSlash = $ProjectRoot + [System.IO.Path]::DirectorySeparatorChar
    if ([string]::Equals($Full, $ProjectRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        if (-not $AllowRoot) { throw (New-MrieStageARefusal 'ROOT_PATH_REFUSED') }
        return $Full
    }
    if (-not $Full.StartsWith($RootWithSlash, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-MrieStageARefusal 'PATH_ESCAPE')
    }
    $Relative = $Full.Substring($RootWithSlash.Length)
    foreach ($Part in $Relative.Split([System.IO.Path]::DirectorySeparatorChar)) {
        if ([string]::IsNullOrEmpty($Part) -or $Part -eq '.' -or $Part -eq '..' -or
            $Part.EndsWith(' ', [System.StringComparison]::Ordinal) -or
            $Part.EndsWith('.', [System.StringComparison]::Ordinal)) {
            throw (New-MrieStageARefusal 'AMBIGUOUS_PATH_COMPONENT')
        }
        $Stem = $Part.Split('.')[0].ToUpperInvariant()
        if ($Stem -match '^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$') {
            throw (New-MrieStageARefusal 'RESERVED_PATH_COMPONENT')
        }
    }
    return $Full
}

function Assert-MrieExistingDirectPath {
    param(
        [string] $Candidate,
        [ValidateSet('File','Directory')][string] $Kind,
        [int64] $DeadlineMilliseconds = $WorkDeadlineMilliseconds
    )
    $Full = Get-MrieNormalizedInRootPath $Candidate ($Kind -eq 'Directory' -and $Candidate -eq $ProjectRoot)
    Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_ROOT_PROBE_IMMEDIATELY_BEFORE'
    $Root = [System.IO.DirectoryInfo]::new($ProjectRoot)
    if (-not $Root.Exists -or (($Root.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)) {
        throw (New-MrieStageARefusal 'PROJECT_ROOT_NOT_DIRECT')
    }
    Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_ROOT_PROBE_IMMEDIATELY_AFTER'
    $Relative = $Full.Substring($ProjectRoot.Length).TrimStart('\')
    $Current = $ProjectRoot
    foreach ($Part in $Relative.Split('\')) {
        if ([string]::IsNullOrEmpty($Part)) { continue }
        $Current = [System.IO.Path]::Combine($Current, $Part)
        $Item = [System.IO.FileSystemInfo] $null
        Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_COMPONENT_PROBE_IMMEDIATELY_BEFORE'
        if ([System.IO.Directory]::Exists($Current)) { $Item = [System.IO.DirectoryInfo]::new($Current) }
        elseif ([System.IO.File]::Exists($Current)) { $Item = [System.IO.FileInfo]::new($Current) }
        else { throw (New-MrieStageARefusal 'GOVERNED_PATH_MISSING') }
        if (($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw (New-MrieStageARefusal 'REPARSE_PATH_REFUSED')
        }
        Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_COMPONENT_PROBE_IMMEDIATELY_AFTER'
    }
    Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_LEAF_KIND_IMMEDIATELY_BEFORE'
    if ($Kind -eq 'File' -and -not [System.IO.File]::Exists($Full)) {
        throw (New-MrieStageARefusal 'DIRECT_FILE_REQUIRED')
    }
    if ($Kind -eq 'Directory' -and -not [System.IO.Directory]::Exists($Full)) {
        throw (New-MrieStageARefusal 'DIRECT_DIRECTORY_REQUIRED')
    }
    Assert-MrieStageADeadline $DeadlineMilliseconds 'DIRECT_PATH_LEAF_KIND_IMMEDIATELY_AFTER'
    return $Full
}

function Read-MrieBoundedDirectFile {
    param(
        [string] $Path,
        [int64] $MaximumBytes,
        [string] $ExpectedSha256 = '',
        [int64] $DeadlineMilliseconds = $WorkDeadlineMilliseconds
    )
    [void] (Assert-MrieExistingDirectPath $Path 'File' $DeadlineMilliseconds)
    $Stream = $null
    $LocalFailure = $null
    $Result = $null
    try {
        Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_OPEN_IMMEDIATELY_BEFORE'
        $Stream = [System.IO.FileStream]::new(
            $Path,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            4096,
            [System.IO.FileOptions]::SequentialScan
        )
        Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_OPEN_IMMEDIATELY_AFTER'
        if ($Stream.Length -le 0L -or $Stream.Length -gt $MaximumBytes -or $Stream.Length -gt [int]::MaxValue) {
            throw (New-MrieStageARefusal 'FILE_BOUND_REFUSED')
        }
        $Bytes = [byte[]]::new([int] $Stream.Length)
        $Offset = 0
        while ($Offset -lt $Bytes.Length) {
            Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_CHUNK_BEFORE'
            $Read = $Stream.Read($Bytes, $Offset, $Bytes.Length - $Offset)
            Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_CHUNK_AFTER'
            if ($Read -le 0) { throw (New-MrieStageARefusal 'PREMATURE_FILE_EOF') }
            $Offset += $Read
        }
        Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_EOF_IMMEDIATELY_BEFORE'
        if ($Stream.ReadByte() -ne -1) { throw (New-MrieStageARefusal 'EXCESS_FILE_BYTES') }
        Assert-MrieStageADeadline $DeadlineMilliseconds 'READ_FILE_EOF_IMMEDIATELY_AFTER'
        [void] (Assert-MrieExistingDirectPath $Path 'File' $DeadlineMilliseconds)
        $Hash = Get-MrieUpperSha256 $Bytes $DeadlineMilliseconds
        if ($ExpectedSha256 -ne '' -and -not [string]::Equals($Hash, $ExpectedSha256, [System.StringComparison]::Ordinal)) {
            throw (New-MrieStageARefusal 'FILE_IDENTITY_MISMATCH')
        }
        $Result = [ordered]@{ bytes = $Bytes; byte_count = [int64] $Bytes.Length; sha256 = $Hash }
    }
    catch { $LocalFailure = $_ }
    finally { Close-MrieStageADisposable $Stream 'READ_FILE_STREAM' ([ref] $LocalFailure) $DeadlineMilliseconds }
    if ($null -ne $LocalFailure) { throw $LocalFailure }
    return $Result
}

function Write-MrieCreateOnceRecord {
    param(
        [string] $PendingPath,
        [string] $FinalPath,
        [byte[]] $Bytes,
        [int64] $MaximumBytes,
        [string] $Label
    )
    if ($Bytes.Length -le 0 -or $Bytes.Length -gt $MaximumBytes) {
        throw (New-MrieStageARefusal 'PUBLICATION_BOUND_REFUSED')
    }
    $Pending = Get-MrieNormalizedInRootPath $PendingPath
    $Final = Get-MrieNormalizedInRootPath $FinalPath
    if ([string]::Equals($Pending, $Final, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-MrieStageARefusal 'PUBLICATION_PATH_COLLISION')
    }
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_COLLISION_PROBE_IMMEDIATELY_BEFORE')
    if ([System.IO.File]::Exists($Pending) -or [System.IO.Directory]::Exists($Pending) -or
        [System.IO.File]::Exists($Final) -or [System.IO.Directory]::Exists($Final)) {
        throw (New-MrieStageARefusal 'PUBLICATION_COLLISION')
    }
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_COLLISION_PROBE_IMMEDIATELY_AFTER')
    [void] (Assert-MrieExistingDirectPath ([System.IO.Path]::GetDirectoryName($Pending)) 'Directory' $PublicationDeadlineMilliseconds)
    [void] (Assert-MrieExistingDirectPath ([System.IO.Path]::GetDirectoryName($Final)) 'Directory' $PublicationDeadlineMilliseconds)
    $Stream = $null
    $LocalFailure = $null
    try {
        Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_CREATE_BEFORE')
        $Stream = [System.IO.FileStream]::new(
            $Pending,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::ReadWrite,
            [System.IO.FileShare]::None,
            4096,
            [System.IO.FileOptions]::WriteThrough
        )
        Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_CREATE_AFTER')
        $Offset = 0
        while ($Offset -lt $Bytes.Length) {
            $Count = [Math]::Min(65536, $Bytes.Length - $Offset)
            Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_WRITE_BEFORE')
            $Stream.Write($Bytes, $Offset, $Count)
            Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_WRITE_AFTER')
            $Offset += $Count
        }
        Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_FLUSH_IMMEDIATELY_BEFORE')
        $Stream.Flush($true)
        Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_FLUSH_IMMEDIATELY_AFTER')
    }
    catch { $LocalFailure = $_; throw }
    finally { Close-MrieStageADisposable $Stream ($Label + '_PENDING_STREAM') ([ref] $LocalFailure) $PublicationDeadlineMilliseconds }
    if ($null -ne $LocalFailure) { throw $LocalFailure }
    $PendingReadback = Read-MrieBoundedDirectFile $Pending $MaximumBytes '' $PublicationDeadlineMilliseconds
    $ExpectedHash = Get-MrieUpperSha256 $Bytes $PublicationDeadlineMilliseconds
    if ($PendingReadback.byte_count -ne $Bytes.Length -or $PendingReadback.sha256 -ne $ExpectedHash) {
        throw (New-MrieStageARefusal 'PENDING_READBACK_MISMATCH')
    }
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_MOVE_BEFORE')
    [System.IO.File]::Move($Pending, $Final)
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_MOVE_AFTER')
    $FinalReadback = Read-MrieBoundedDirectFile $Final $MaximumBytes '' $PublicationDeadlineMilliseconds
    if ($FinalReadback.byte_count -ne $Bytes.Length -or $FinalReadback.sha256 -ne $ExpectedHash) {
        throw (New-MrieStageARefusal 'FINAL_READBACK_MISMATCH')
    }
    return [ordered]@{ path = $Final; byte_count = [int64] $Bytes.Length; sha256 = $ExpectedHash }
}

function Assert-MrieExactEnvironment {
    param(
        [string] $ExpectedPlanPath,
        [string] $ExpectedTempRoot
    )
    $Expected = [ordered]@{
        HOMEDRIVE = ''
        HOMEPATH = ''
        MRIE_RULE99_STAGEA_ACTION_ID = $ActionId
        MRIE_RULE99_STAGEA_ATTEMPT = $Attempt
        MRIE_RULE99_STAGEA_ENTRY_PATH = $EntryPath
        MRIE_RULE99_STAGEA_ENTRY_SHA256 = $LaunchEntrySha256Binding
        MRIE_RULE99_STAGEA_MODE = $Mode
        MRIE_RULE99_STAGEA_PLAN_PATH = $ExpectedPlanPath
        MRIE_RULE99_STAGEA_PLAN_SHA256 = $PlanSha256
        MRIE_RULE99_STAGEA_TRANSPORT_PATH = $TransportPath
        MRIE_RULE99_STAGEA_TRANSPORT_SHA256 = $LaunchTransportSha256Binding
        Path = ''
        PATHEXT = ''
        PSExecutionPolicyPreference = 'Bypass'
        PSModulePath = ''
        SystemDrive = 'C:'
        SystemRoot = 'C:\Windows'
        TEMP = $ExpectedTempRoot
        TMP = $ExpectedTempRoot
        USERDOMAIN = ''
        USERNAME = ''
        USERPROFILE = ''
    }
    if ($Expected.Count -ne $ExpectedEnvironmentNameCount) {
        throw (New-MrieStageARefusal 'EXPECTED_ENVIRONMENT_NAME_COUNT_MISMATCH')
    }
    $ExpectedNormalizedNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($ExpectedKey in $Expected.Keys) {
        [void] $ExpectedNormalizedNames.Add(([string] $ExpectedKey).ToUpperInvariant())
    }
    $Actual = [Environment]::GetEnvironmentVariables('Process')
    $RawActualCount = [int64] $Actual.Count
    if ($RawActualCount -gt 64L) {
        $script:EnvironmentValidationDisposition = 'OBSERVED_ENVIRONMENT_OVER_LIMIT'
        $script:ActualEnvironmentNameCount = -1L
        throw (New-MrieStageARefusal 'ENVIRONMENT_NAME_COUNT_BOUND_EXCEEDED')
    }
    $script:ActualEnvironmentNameCount = $RawActualCount
    $Seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    $NormalizedSeen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    $ActualNames = [System.Collections.Generic.List[string]]::new()
    foreach ($KeyObject in $Actual.Keys) {
        $Key = [string] $KeyObject
        $RawNameIsAscii = $Key.Length -ge 1 -and $Key.Length -le 128
        if ($RawNameIsAscii) {
            foreach ($NameCharacter in $Key.ToCharArray()) {
                if ([int] $NameCharacter -gt 127) {
                    $RawNameIsAscii = $false
                    break
                }
            }
        }
        if (-not $RawNameIsAscii) {
            $script:EnvironmentValidationDisposition = 'LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME'
            $script:MissingEnvironmentNames = [string[]] @()
            $script:SurplusEnvironmentNames = [string[]] @()
            $script:ValueDriftEnvironmentNames = [string[]] @()
            throw (New-MrieStageARefusal 'UNREPORTABLE_ENVIRONMENT_NAME')
        }
        $NormalizedKey = $Key.ToUpperInvariant()
        if ($NormalizedKey -notmatch '^[A-Z_][A-Z0-9_]{0,127}$') {
            $script:EnvironmentValidationDisposition = 'LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME'
            $script:MissingEnvironmentNames = [string[]] @()
            $script:SurplusEnvironmentNames = [string[]] @()
            $script:ValueDriftEnvironmentNames = [string[]] @()
            throw (New-MrieStageARefusal 'UNREPORTABLE_ENVIRONMENT_NAME')
        }
        if (-not $Seen.Add($Key) -or -not $NormalizedSeen.Add($NormalizedKey)) {
            $script:EnvironmentValidationDisposition = 'LOGICAL_DUPLICATE_OR_UNREPORTABLE_NAME'
            $script:MissingEnvironmentNames = [string[]] @()
            $script:SurplusEnvironmentNames = [string[]] @()
            $script:ValueDriftEnvironmentNames = [string[]] @()
            throw (New-MrieStageARefusal 'DUPLICATE_ENVIRONMENT_NAME')
        }
        [void] $ActualNames.Add($NormalizedKey)
    }
    $Missing = [System.Collections.Generic.List[string]]::new()
    $Surplus = [System.Collections.Generic.List[string]]::new()
    foreach ($Key in $Expected.Keys) {
        if (-not $Seen.Contains([string] $Key)) { [void] $Missing.Add(([string] $Key).ToUpperInvariant()) }
    }
    foreach ($Key in $ActualNames) {
        if (-not $ExpectedNormalizedNames.Contains($Key)) { [void] $Surplus.Add($Key) }
    }
    $MissingArray = [string[]] $Missing.ToArray()
    $SurplusArray = [string[]] $Surplus.ToArray()
    [System.Array]::Sort($MissingArray, [System.StringComparer]::Ordinal)
    [System.Array]::Sort($SurplusArray, [System.StringComparer]::Ordinal)
    if (($MissingArray.Length + $SurplusArray.Length) -gt 64) {
        $script:EnvironmentValidationDisposition = 'OBSERVED_ENVIRONMENT_OVER_LIMIT'
        $script:ActualEnvironmentNameCount = -1L
        throw (New-MrieStageARefusal 'ENVIRONMENT_DIAGNOSTIC_NAME_BOUND_EXCEEDED')
    }
    if ($MissingArray.Length -gt 0 -or $SurplusArray.Length -gt 0) {
        $script:EnvironmentValidationDisposition = 'KEYSET_DRIFT'
        $script:MissingEnvironmentNames = $MissingArray
        $script:SurplusEnvironmentNames = $SurplusArray
        if ($SurplusArray.Length -gt 0) { throw (New-MrieStageARefusal 'UNKNOWN_ENVIRONMENT_NAME') }
        throw (New-MrieStageARefusal 'MISSING_ENVIRONMENT_NAME')
    }
    $GovernedBindingNames = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($GovernedBindingName in @(
        'MRIE_RULE99_STAGEA_ENTRY_SHA256',
        'MRIE_RULE99_STAGEA_PLAN_PATH',
        'MRIE_RULE99_STAGEA_TRANSPORT_SHA256',
        'TEMP',
        'TMP'
    )) {
        [void] $GovernedBindingNames.Add($GovernedBindingName)
    }
    $ValueDrift = [System.Collections.Generic.List[string]]::new()
    $EmptyGovernedBindings = [System.Collections.Generic.List[string]]::new()
    $ActualTempValue = $null
    $ActualTmpValue = $null
    foreach ($KeyObject in $Actual.Keys) {
        $Key = [string] $KeyObject
        $NormalizedKey = $Key.ToUpperInvariant()
        $ExpectedValue = [string] $Expected[$Key]
        $ActualValue = [string] $Actual[$KeyObject]
        if (-not [string]::Equals($ActualValue, $ExpectedValue, [System.StringComparison]::Ordinal)) {
            [void] $ValueDrift.Add($NormalizedKey)
        }
        if ($GovernedBindingNames.Contains($NormalizedKey) -and
            [string]::IsNullOrEmpty($ActualValue)) {
            [void] $EmptyGovernedBindings.Add($NormalizedKey)
        }
        if ($NormalizedKey -ceq 'TEMP') { $ActualTempValue = $ActualValue }
        if ($NormalizedKey -ceq 'TMP') { $ActualTmpValue = $ActualValue }
    }
    $ValueDriftArray = [string[]] $ValueDrift.ToArray()
    [System.Array]::Sort($ValueDriftArray, [System.StringComparer]::Ordinal)
    $EmptyGovernedBindingArray = [string[]] $EmptyGovernedBindings.ToArray()
    [System.Array]::Sort($EmptyGovernedBindingArray, [System.StringComparer]::Ordinal)
    if ($EmptyGovernedBindingArray.Length -gt 0) {
        $script:EnvironmentValidationDisposition = 'VALUE_DRIFT'
        $script:ValueDriftEnvironmentNames = $EmptyGovernedBindingArray
        throw (New-MrieStageARefusal 'ENVIRONMENT_BINDING_EMPTY')
    }
    $ExactTempTmpDrift = (
        $ValueDriftArray.Length -eq 2 -and
        $ValueDriftArray[0] -ceq 'TEMP' -and
        $ValueDriftArray[1] -ceq 'TMP'
    )
    if ($ExactTempTmpDrift -and
        -not [string]::IsNullOrEmpty([string] $ActualTempValue) -and
        -not [string]::IsNullOrEmpty([string] $ActualTmpValue) -and
        -not [string]::Equals(
            [string] $ActualTempValue,
            [string] $ActualTmpValue,
            [System.StringComparison]::Ordinal
        )) {
        $script:EnvironmentValidationDisposition = 'VALUE_DRIFT'
        $script:ValueDriftEnvironmentNames = [string[]] @('TEMP','TMP')
        throw (New-MrieStageARefusal 'TEMP_TMP_MISMATCH')
    }
    if ($ValueDriftArray.Length -gt 0) {
        $script:EnvironmentValidationDisposition = 'VALUE_DRIFT'
        $script:ValueDriftEnvironmentNames = $ValueDriftArray
        throw (New-MrieStageARefusal 'ENVIRONMENT_VALUE_DRIFT')
    }
    $HookNames = @('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','HOME','WINDIR','APPDOMAIN_MANAGER_ASM','APPDOMAIN_MANAGER_TYPE','DEVPATH')
    foreach ($Hook in $HookNames) {
        if ($Seen.Contains($Hook)) { throw (New-MrieStageARefusal 'CONFIGURATION_HOOK_PRESENT') }
    }
    foreach ($Key in $Seen) {
        if ($Key -match '^(NUGET_|PIP_|AWS_|AZURE_|GOOGLE_|COR_|COMPLUS_|CORECLR_)') {
            throw (New-MrieStageARefusal 'CONFIGURATION_HOOK_PREFIX_PRESENT')
        }
    }
    $script:EnvironmentValidationDisposition = 'EXACT_22_MEMBER_MATCH'
    return $Expected
}

function Get-MrieModeContract {
    if ($Mode -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL') {
        throw (New-MrieStageARefusal 'MODE_REFUSED')
    }
    return [ordered]@{
        slug = 'inert-official-document-text-rehearsal'
        plan_schema = 'mrie.rule192.public_official_document_text.inert_marker_plan.v1'
        terminal_schema = $TerminalSchema
    }
}

function Assert-MrieCanonicalUri {
    param([string] $Value)
    if ([string]::IsNullOrEmpty($Value) -or $Value.Length -gt $MaximumUriAsciiBytes) {
        throw (New-MrieStageARefusal 'URI_BOUND_REFUSED')
    }
    foreach ($Character in $Value.ToCharArray()) { if ([int] $Character -gt 127) { throw (New-MrieStageARefusal 'URI_NONASCII') } }
    if (-not $Value.StartsWith('https://', [System.StringComparison]::Ordinal)) { throw (New-MrieStageARefusal 'URI_SCHEME_REFUSED') }
    $Uri = $null
    if (-not [System.Uri]::TryCreate($Value, [System.UriKind]::Absolute, [ref] $Uri)) { throw (New-MrieStageARefusal 'URI_MALFORMED') }
    if ($Uri.Scheme -ne 'https' -or -not $Uri.IsDefaultPort -or $Uri.Port -ne 443 -or
        $Uri.UserInfo -ne '' -or $Uri.Query -ne '' -or $Uri.Fragment -ne '' -or
        $Uri.HostNameType -ne [System.UriHostNameType]::Dns) {
        throw (New-MrieStageARefusal 'URI_COMPONENT_REFUSED')
    }
    if ($Uri.Host -cne $Uri.Host.ToLowerInvariant() -or
        $Uri.Host -notmatch '^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)(?:\.(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?))+$') {
        throw (New-MrieStageARefusal 'URI_DNS_HOST_REFUSED')
    }
    if ($Value -match '^https://[^/]+:443(?:/|$)' -or $Value.IndexOf('\') -ge 0 -or
        $Uri.AbsolutePath -match '//|(?:^|/)\.{1,2}(?:/|$)' -or $Value -cne $Uri.AbsoluteUri) {
        throw (New-MrieStageARefusal 'URI_NOT_CANONICAL')
    }
    return $Uri
}

function Assert-MriePlan {
    param([System.Collections.IDictionary] $Plan, [System.Collections.IDictionary] $Environment)
    $Contract = Get-MrieModeContract
    $Keys = @(
        'action_id','action_root','allowed_content_encoding','application_retry_count','attempt','body_byte_limit',
        'canonical_origin','canonical_uri','canonical_uri_allowlist','capture_root','connector_arguments','connector_operation',
        'entry_byte_count','entry_marker_aggregate_byte_count','entry_marker_aggregate_sha256',
        'entry_marker_count','entry_marker_schema','entry_path',
        'entry_sha256','evidence_path','evidence_pending_path','expected_media_type','fixture_byte_count',
        'fixture_path','fixture_sha256','freshness_not_after_utc','freshness_not_before_utc','http_deadline_seconds',
        'host_cancellation_deadline_seconds','host_termination_deadline_seconds','intent_path','intent_pending_path',
        'intent_schema','method','mode','outcome_path','outcome_pending_path','outcome_schema','outer_deadline_seconds','plan_path',
        'preflight_deadline_seconds','product_label','provider_label','publication_reserve_seconds',
        'read_buffer_bytes','redirect_policy','request_headers','request_schema','response_header_byte_limit',
        'response_schema','returned_text_schema','schema','stderr_capture_path','stderr_capture_pending_path',
        'stdout_capture_path','stdout_capture_pending_path','temp_root','terminal_path','terminal_pending_path',
        'terminal_schema','terminal_states','termination_reserve_seconds','transport_byte_count','transport_path',
        'transport_sha256','uri_ascii_byte_limit','work_root','entry_work_deadline_seconds',
        'entry_publication_deadline_seconds','exclusions'
    )
    Assert-MrieExactKeys $Plan $Keys 'plan'
    $StringKeys = @(
        'action_id','action_root','allowed_content_encoding','attempt','canonical_origin','canonical_uri',
        'capture_root','connector_operation','entry_marker_aggregate_sha256','entry_marker_schema',
        'entry_path','entry_sha256','evidence_path','evidence_pending_path',
        'expected_media_type','fixture_path','fixture_sha256','freshness_not_after_utc','freshness_not_before_utc',
        'intent_path','intent_pending_path','intent_schema','method','mode','outcome_path','outcome_pending_path','outcome_schema',
        'plan_path','product_label','provider_label','redirect_policy','request_schema','response_schema',
        'returned_text_schema','schema','stderr_capture_path','stderr_capture_pending_path','stdout_capture_path',
        'stdout_capture_pending_path','temp_root','terminal_path','terminal_pending_path','terminal_schema',
        'transport_path','transport_sha256','work_root'
    )
    foreach ($Key in $StringKeys) { Assert-MrieStageAString $Plan[$Key] ('PLAN_' + $Key.ToUpperInvariant()) }
    $IntegerKeys = @(
        'application_retry_count','body_byte_limit','entry_byte_count','entry_marker_aggregate_byte_count',
        'entry_marker_count','entry_publication_deadline_seconds',
        'entry_work_deadline_seconds','fixture_byte_count','host_cancellation_deadline_seconds',
        'host_termination_deadline_seconds','http_deadline_seconds','outer_deadline_seconds',
        'preflight_deadline_seconds','publication_reserve_seconds','read_buffer_bytes',
        'response_header_byte_limit','termination_reserve_seconds','transport_byte_count','uri_ascii_byte_limit'
    )
    foreach ($Key in $IntegerKeys) { Assert-MrieStageAInteger $Plan[$Key] ('PLAN_' + $Key.ToUpperInvariant()) }
    if ($Plan.canonical_uri_allowlist -isnot [System.Array] -or
        $Plan.request_headers -isnot [System.Collections.IDictionary] -or
        $Plan.connector_arguments -isnot [System.Collections.IDictionary]) {
        throw (New-MrieStageARefusal 'PLAN_COMPOSITE_TYPE_MISMATCH')
    }
    Assert-MrieExactStringArray $Plan.exclusions $ExactExclusions 'PLAN_EXCLUSIONS'
    Assert-MrieExactStringArray $Plan.terminal_states $ExactTerminalStates 'PLAN_TERMINAL_STATES'
    if ($Plan.schema -cne $Contract.plan_schema -or $Plan.action_id -cne $ActionId -or
        $Plan.attempt -cne $Attempt -or $Plan.mode -cne $Mode -or $Plan.method -cne 'GET') {
        throw (New-MrieStageARefusal 'PLAN_BINDING_MISMATCH')
    }
    $ExpectedPlan = [System.IO.Path]::Combine($NamespaceRoot,'plans',$Contract.slug,$ActionId,$Attempt,'action-plan.json')
    $ExpectedActionRoot = [System.IO.Path]::Combine($NamespaceRoot,'actions',$Contract.slug,$ActionId,$Attempt)
    $ExpectedWork = [System.IO.Path]::Combine($ExpectedActionRoot,'work')
    $ExpectedTemp = [System.IO.Path]::Combine($ExpectedActionRoot,'temp')
    $ExpectedCapture = [System.IO.Path]::Combine($ExpectedActionRoot,'capture')
    $ExpectedEvidence = [System.IO.Path]::Combine($ExpectedActionRoot,'evidence')
    $Bindings = [ordered]@{
        plan_path = $ExpectedPlan; action_root = $ExpectedActionRoot; work_root = $ExpectedWork;
        temp_root = $ExpectedTemp; capture_root = $ExpectedCapture;
        stdout_capture_path = [System.IO.Path]::Combine($ExpectedCapture,'stdout.bin');
        stdout_capture_pending_path = [System.IO.Path]::Combine($ExpectedCapture,'stdout.bin.pending');
        stderr_capture_path = [System.IO.Path]::Combine($ExpectedCapture,'stderr.bin');
        stderr_capture_pending_path = [System.IO.Path]::Combine($ExpectedCapture,'stderr.bin.pending');
        evidence_path = [System.IO.Path]::Combine($ExpectedEvidence,'returned-text.bin');
        evidence_pending_path = [System.IO.Path]::Combine($ExpectedEvidence,'returned-text.bin.pending');
        intent_path = [System.IO.Path]::Combine($ExpectedEvidence,'source-intent.json');
        intent_pending_path = [System.IO.Path]::Combine($ExpectedEvidence,'source-intent.json.pending');
        outcome_path = [System.IO.Path]::Combine($ExpectedEvidence,'entry-outcome.json');
        outcome_pending_path = [System.IO.Path]::Combine($ExpectedEvidence,'entry-outcome.json.pending');
        terminal_path = [System.IO.Path]::Combine($ExpectedEvidence,'terminal.json');
        terminal_pending_path = [System.IO.Path]::Combine($ExpectedEvidence,'terminal.json.pending');
        entry_path = $EntryPath; transport_path = $TransportPath
    }
    foreach ($Key in $Bindings.Keys) {
        $Actual = [string] $Plan[$Key]
        $Expected = [string] $Bindings[$Key]
        if (-not [string]::Equals($Actual, $Expected, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw (New-MrieStageARefusal 'PLAN_PATH_BINDING_MISMATCH')
        }
        [void] (Get-MrieNormalizedInRootPath $Actual)
    }
    $PathSet = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($Key in $Bindings.Keys) { if (-not $PathSet.Add([string] $Plan[$Key])) { throw (New-MrieStageARefusal 'PLAN_PATH_COLLISION') } }
    if ($Plan.entry_sha256 -cne $Environment.MRIE_RULE99_STAGEA_ENTRY_SHA256 -or
        $Plan.transport_sha256 -cne $Environment.MRIE_RULE99_STAGEA_TRANSPORT_SHA256 -or
        $Plan.plan_path -cne $Environment.MRIE_RULE99_STAGEA_PLAN_PATH -or
        -not [string]::Equals([string] $Environment.TEMP, $ExpectedTemp, [System.StringComparison]::OrdinalIgnoreCase) -or
        -not [string]::Equals([string] $Environment.TMP, $ExpectedTemp, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-MrieStageARefusal 'PLAN_ENVIRONMENT_IDENTITY_MISMATCH')
    }
    if ($Plan.body_byte_limit -lt 1L -or $Plan.body_byte_limit -gt $MaximumBodyBytes -or
        $Plan.uri_ascii_byte_limit -ne $MaximumUriAsciiBytes -or
        $Plan.response_header_byte_limit -ne $MaximumResponseHeaderBytes -or
        $Plan.read_buffer_bytes -lt 1L -or $Plan.read_buffer_bytes -gt $MaximumReadBufferBytes -or
        $Plan.http_deadline_seconds -lt 1L -or $Plan.http_deadline_seconds -gt 120L -or
        $Plan.publication_reserve_seconds -ne 30L -or $Plan.termination_reserve_seconds -ne 30L -or
        $Plan.outer_deadline_seconds -ne 300L -or $Plan.allowed_content_encoding -cne 'ABSENT_OR_IDENTITY') {
        throw (New-MrieStageARefusal 'PLAN_LIMIT_MISMATCH')
    }
    if ($Plan.application_retry_count -ne 0L -or $Plan.preflight_deadline_seconds -ne 30L -or
        $Plan.entry_work_deadline_seconds -ne 180L -or $Plan.entry_publication_deadline_seconds -ne 210L -or
        $Plan.host_cancellation_deadline_seconds -ne 240L -or $Plan.host_termination_deadline_seconds -ne 270L -or
        $Plan.connector_operation -cne $ConnectorOperation -or $Plan.intent_schema -cne $IntentSchema -or
        $Plan.redirect_policy -cne $RedirectPolicy -or $Plan.request_schema -cne $RequestSchema -or
        $Plan.response_schema -cne $ResponseSchema -or $Plan.returned_text_schema -cne $ReturnedTextSchema -or
        $Plan.outcome_schema -cne $OutcomeSchema -or $Plan.terminal_schema -cne $Contract.terminal_schema) {
        throw (New-MrieStageARefusal 'PLAN_CONNECTOR_SCHEMA_OR_DEADLINE_MISMATCH')
    }
    if ($Plan.entry_marker_aggregate_byte_count -ne $MarkerAggregateByteCount -or
        $Plan.entry_marker_aggregate_sha256 -cne $MarkerAggregateSha256 -or
        $Plan.entry_marker_count -ne $MarkerCount -or
        $Plan.entry_marker_schema -cne $MarkerSchema) {
        throw (New-MrieStageARefusal 'PLAN_MARKER_CONTRACT_MISMATCH')
    }
    Assert-MrieExactKeys $Plan.connector_arguments @('completion_option','http_version','request_body','uri_source') 'connector_arguments'
    foreach ($Key in @('completion_option','http_version','request_body','uri_source')) {
        Assert-MrieStageAString $Plan.connector_arguments[$Key] ('CONNECTOR_ARGUMENT_' + $Key.ToUpperInvariant())
    }
    if ($Plan.connector_arguments.completion_option -cne 'RESPONSE_HEADERS_READ' -or
        $Plan.connector_arguments.http_version -cne '1.1' -or $Plan.connector_arguments.request_body -cne 'NONE' -or
        $Plan.connector_arguments.uri_source -cne 'EXACT_CANONICAL_URI') {
        throw (New-MrieStageARefusal 'CONNECTOR_ARGUMENTS_MISMATCH')
    }
    Assert-MrieExactKeys $Plan.request_headers @('Accept','Accept-Charset','Accept-Encoding','Cache-Control','Connection','User-Agent') 'request_headers'
    foreach ($Key in @('Accept','Accept-Charset','Accept-Encoding','Cache-Control','Connection','User-Agent')) {
        Assert-MrieStageAString $Plan.request_headers[$Key] ('REQUEST_HEADER_' + $Key.ToUpperInvariant().Replace('-','_'))
    }
    if ($Plan.request_headers.Accept -cne 'text/html, text/plain, application/json' -or
        $Plan.request_headers.'Accept-Charset' -cne 'utf-8' -or
        $Plan.request_headers.'Accept-Encoding' -cne 'identity' -or
        $Plan.request_headers.'Cache-Control' -cne 'no-store, no-cache' -or
        $Plan.request_headers.Connection -cne 'close' -or
        $Plan.request_headers.'User-Agent' -cne 'MRIE-Rule99-StageA/1.0') {
        throw (New-MrieStageARefusal 'REQUEST_HEADER_CONTRACT_MISMATCH')
    }
    if (@('text/html','text/plain','application/json') -cnotcontains $Plan.expected_media_type) {
        throw (New-MrieStageARefusal 'MEDIA_TYPE_REFUSED')
    }
    $Uri = Assert-MrieCanonicalUri ([string] $Plan.canonical_uri)
    $ExpectedOrigin = 'https://' + $Uri.Host
    if ($Plan.canonical_origin -cne $ExpectedOrigin) { throw (New-MrieStageARefusal 'CANONICAL_ORIGIN_MISMATCH') }
    Assert-MrieExactStringArray $Plan.canonical_uri_allowlist @([string] $Plan.canonical_uri) 'URI_ALLOWLIST_NOT_SINGLETON'
    if ($Plan.provider_label -cne 'INERT_FIXTURE' -or $Plan.product_label -cne 'INERT_FIXTURE' -or
        $Plan.fixture_path -cne $FixturePath -or $Plan.fixture_sha256 -notmatch '^[0-9A-F]{64}$' -or
        $Plan.fixture_byte_count -lt 1L -or $PathSet.Contains($FixturePath)) {
        throw (New-MrieStageARefusal 'INERT_SOURCE_BINDING_MISMATCH')
    }
    $NotBefore = [DateTimeOffset]::MinValue
    $NotAfter = [DateTimeOffset]::MinValue
    $DateStyles = [Globalization.DateTimeStyles]::AssumeUniversal -bor [Globalization.DateTimeStyles]::AdjustToUniversal
    if (-not [DateTimeOffset]::TryParseExact($Plan.freshness_not_before_utc,'yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture,$DateStyles,[ref] $NotBefore) -or
        -not [DateTimeOffset]::TryParseExact($Plan.freshness_not_after_utc,'yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture,$DateStyles,[ref] $NotAfter) -or
        $NotBefore -ge $NotAfter) { throw (New-MrieStageARefusal 'FRESHNESS_POLICY_INVALID') }
    return [ordered]@{ contract=$Contract; uri=$Uri; not_before=$NotBefore; not_after=$NotAfter; bindings=$Bindings }
}

function Get-MrieInertSource {
    param([System.Collections.IDictionary] $Plan)
    $FixtureIdentity = Read-MrieBoundedDirectFile $FixturePath 131072L ([string] $Plan.fixture_sha256)
    if ($FixtureIdentity.byte_count -ne [int64] $Plan.fixture_byte_count) { throw (New-MrieStageARefusal 'FIXTURE_COUNT_MISMATCH') }
    $Fixture = ConvertFrom-MrieStageACanonicalJsonBytes $FixtureIdentity.bytes 'fixture'
    Assert-MrieExactKeys $Fixture @('body_chunks','content_encoding','content_length','content_range','content_type','http_version','location','schema','status_code','trailer','transfer_encoding') 'fixture'
    foreach ($Key in @('content_encoding','content_range','content_type','http_version','location','schema','trailer','transfer_encoding')) {
        Assert-MrieStageAString $Fixture[$Key] ('FIXTURE_' + $Key.ToUpperInvariant())
    }
    Assert-MrieStageAInteger $Fixture.content_length 'FIXTURE_CONTENT_LENGTH'
    Assert-MrieStageAInteger $Fixture.status_code 'FIXTURE_STATUS_CODE'
    if ($Fixture.body_chunks -isnot [System.Array]) { throw (New-MrieStageARefusal 'FIXTURE_BODY_CHUNKS_NOT_ARRAY') }
    if ($Fixture.schema -cne 'mrie.rule99.public_official_document_text.inert_response.v1' -or
        $Fixture.status_code -ne 200L -or $Fixture.http_version -cne '1.1' -or
        $Fixture.location -cne '' -or $Fixture.transfer_encoding -cne '' -or $Fixture.trailer -cne '' -or
        $Fixture.content_range -cne '' -or @('','identity') -cnotcontains $Fixture.content_encoding -or
        $Fixture.content_type -cne ($Plan.expected_media_type + '; charset=utf-8') -or
        $Fixture.content_length -lt 1L -or $Fixture.content_length -gt [int64] $Plan.body_byte_limit) {
        throw (New-MrieStageARefusal 'INERT_RESPONSE_CONTRACT_MISMATCH')
    }
    $Bytes = [System.Collections.Generic.List[byte]]::new()
    foreach ($Chunk in $Fixture.body_chunks) {
        if ($Chunk -isnot [System.Array] -or $Chunk.Length -lt 1 -or $Chunk.Length -gt [int64] $Plan.read_buffer_bytes) {
            throw (New-MrieStageARefusal 'INERT_CHUNK_BOUND_REFUSED')
        }
        foreach ($Value in $Chunk) {
            if (($Value -isnot [byte] -and $Value -isnot [int16] -and $Value -isnot [int32] -and $Value -isnot [int64]) -or
                $Value -lt 0L -or $Value -gt 255L) { throw (New-MrieStageARefusal 'INERT_CHUNK_BYTE_REFUSED') }
            $Bytes.Add([byte] $Value)
        }
    }
    if ($Bytes.Count -ne [int64] $Fixture.content_length) { throw (New-MrieStageARefusal 'INERT_CONTENT_LENGTH_MISMATCH') }
    $script:FixtureStream = [System.IO.MemoryStream]::new($Bytes.ToArray(), $false)
    return [ordered]@{
        stream=$FixtureStream; content_length=[int64] $Fixture.content_length;
        content_type=[string] $Plan.expected_media_type; content_encoding=[string] $Fixture.content_encoding;
        status_code=200; http_version='1.1'
    }
}

function Read-MrieExactEntityBytes {
    param([System.Collections.IDictionary] $Source, [int] $BufferSize)
    if ($Source.content_length -gt [int]::MaxValue) { throw (New-MrieStageARefusal 'CONTENT_LENGTH_RUNTIME_BOUND') }
    $Bytes = [byte[]]::new([int] $Source.content_length)
    $Buffer = [byte[]]::new($BufferSize)
    $Offset = 0
    while ($Offset -lt $Bytes.Length) {
        Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_READ_BEFORE'
        $Count = [Math]::Min($Buffer.Length, $Bytes.Length - $Offset)
        $Read = $Source.stream.Read($Buffer, 0, $Count)
        Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_READ_AFTER'
        if ($Read -le 0) { throw (New-MrieStageARefusal 'PREMATURE_ENTITY_EOF') }
        [System.Buffer]::BlockCopy($Buffer, 0, $Bytes, $Offset, $Read)
        $Offset += $Read
    }
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_EOF_READ_BEFORE'
    $Extra = $Source.stream.ReadByte()
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_EOF_READ_AFTER'
    if ($Extra -ne -1) { throw (New-MrieStageARefusal 'EXCESS_ENTITY_BYTES') }
    $TextValidationFailure = $null
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_TEXT_VALIDATION_IMMEDIATELY_BEFORE' }
    catch { $TextValidationFailure = $_ }
    if ($null -eq $TextValidationFailure) {
        try {
            if ($Bytes.Length -ge 3 -and $Bytes[0] -eq 239 -and $Bytes[1] -eq 187 -and $Bytes[2] -eq 191) {
                throw (New-MrieStageARefusal 'UTF8_BOM_REFUSED')
            }
            try { [void] $Utf8NoBomStrict.GetString($Bytes) }
            catch { throw (New-MrieStageARefusal 'MALFORMED_UTF8') }
        }
        catch { $TextValidationFailure = $_ }
    }
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_TEXT_VALIDATION_IMMEDIATELY_AFTER' }
    catch { if ($null -eq $TextValidationFailure) { $TextValidationFailure = $_ } }
    if ($null -ne $TextValidationFailure) { throw $TextValidationFailure }
    return $Bytes
}

function New-MrieEntryOutcomeRecord {
    param([string] $EntryStatus, [string] $RefusalCode, [System.Collections.IDictionary] $Plan)
    $EvidencePathValue = ''; $EvidenceCount = 0L; $EvidenceSha = 'NOT_APPLICABLE'
    if ($null -ne $EvidenceIdentity) {
        $EvidencePathValue = [string] $EvidenceIdentity.path
        $EvidenceCount = [int64] $EvidenceIdentity.byte_count
        $EvidenceSha = [string] $EvidenceIdentity.sha256
    }
    $IntentPathValue = ''; $IntentCount = 0L; $IntentSha = 'NOT_APPLICABLE'
    if ($null -ne $IntentIdentity) {
        $IntentPathValue = [string] $IntentIdentity.path
        $IntentCount = [int64] $IntentIdentity.byte_count
        $IntentSha = [string] $IntentIdentity.sha256
    }
    $Retrieval = ''
    if ($null -ne $RetrievalTime) { $Retrieval = $RetrievalTime.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture) }
    return [ordered]@{
        action_id=$ActionId; attempt=$Attempt; authority_consumed=[bool] $AuthorityConsumed;
        authority_disposition=$AuthorityDisposition;
        cleanup_disposition=if($CleanupFailureObserved){'CLEANUP_FAILURE'}else{'CLEANUP_COMPLETE'};
        contact_phase=$ContactPhase;
        content_encoding=$ObservedContentEncoding; content_length=[int64] $ObservedContentLength;
        content_type=$ObservedContentType;
        environment_validation_disposition=$EnvironmentValidationDisposition;
        environment_values_persisted=[bool] $EnvironmentValuesPersisted;
        evidence_byte_count=$EvidenceCount; evidence_path=$EvidencePathValue; evidence_sha256=$EvidenceSha;
        expected_name_count=[int64] $ExpectedEnvironmentNameCount;
        entry_sha256=[string] $Plan.entry_sha256;
        entry_status=$EntryStatus; intent_byte_count=$IntentCount; intent_path=$IntentPathValue;
        intent_sha256=$IntentSha; actual_name_count=[int64] $ActualEnvironmentNameCount;
        missing_names=[string[]] $MissingEnvironmentNames; mode=$Mode; observed_status_code=[int64] $ObservedStatusCode;
        plan_sha256=$PlanSha256; refusal_code=$RefusalCode;
        retrieval_clock_assurance=$RetrievalClockAssurance; retrieval_time_disposition=$RetrievalTimeDisposition;
        retrieval_time_utc=$Retrieval; schema=$OutcomeSchema;
        surplus_names=[string[]] $SurplusEnvironmentNames;
        terminal_ownership='OUTER_TRANSPORT_SOLE_OWNER'; transport_sha256=[string] $Plan.transport_sha256;
        value_drift_names=[string[]] $ValueDriftEnvironmentNames
    }
}

$Plan = [ordered]@{
    canonical_uri='https://precontact.invalid/'; provider_label='UNAVAILABLE'; product_label='UNAVAILABLE';
    entry_sha256=$LaunchEntrySha256Binding; fixture_sha256='NOT_APPLICABLE'; transport_sha256=$LaunchTransportSha256Binding;
    outcome_path=''; outcome_pending_path=''
}
$ModeContract = Get-MrieModeContract
$DerivedPlanPath = [System.IO.Path]::Combine(
    $NamespaceRoot,
    'plans',
    $ModeContract.slug,
    $ActionId,
    $Attempt,
    'action-plan.json'
)
$DerivedActionRoot = [System.IO.Path]::Combine($NamespaceRoot,'actions',$ModeContract.slug,$ActionId,$Attempt)
$DerivedTempRoot = [System.IO.Path]::Combine($DerivedActionRoot,'temp')
$DerivedOutcomePath = [System.IO.Path]::Combine($DerivedActionRoot,'evidence','entry-outcome.json')
$DerivedOutcomePendingPath = $DerivedOutcomePath + '.pending'
$script:NormalOutcomePublicationReady = $true
Write-MrieRule192Marker 2

try {
    if ($RawLaunchEntrySha256Binding -cnotmatch '^[0-9A-F]{64}$' -or
        $RawLaunchTransportSha256Binding -cnotmatch '^[0-9A-F]{64}$') {
        throw (New-MrieStageARefusal 'LAUNCH_SHA256_BINDING_INVALID')
    }
    $LaunchEntrySha256Binding = $RawLaunchEntrySha256Binding
    $LaunchTransportSha256Binding = $RawLaunchTransportSha256Binding
    $Plan.entry_sha256 = $LaunchEntrySha256Binding
    $Plan.transport_sha256 = $LaunchTransportSha256Binding
    $Environment = Assert-MrieExactEnvironment $DerivedPlanPath $DerivedTempRoot
    $Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTRY_START'
    if (-not [Environment]::Is64BitProcess -or [IntPtr]::Size -ne 8) { throw (New-MrieStageARefusal 'SYSTEM32_64BIT_DISPOSITION_REFUSED') }
    if (-not [string]::Equals([Environment]::CurrentDirectory, $ProjectRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw (New-MrieStageARefusal 'CURRENT_DIRECTORY_MISMATCH')
    }
    [void] (Assert-MrieExistingDirectPath ([string] $Environment.TEMP) 'Directory')
    foreach ($Directory in @(
        $ProjectRoot,$NamespaceRoot,[System.IO.Path]::Combine($NamespaceRoot,'plans'),
        [System.IO.Path]::Combine($NamespaceRoot,'plans',$ModeContract.slug),
        [System.IO.Path]::Combine($NamespaceRoot,'plans',$ModeContract.slug,$ActionId),
        [System.IO.Path]::Combine($NamespaceRoot,'plans',$ModeContract.slug,$ActionId,$Attempt),
        [System.IO.Path]::Combine($NamespaceRoot,'actions'),
        [System.IO.Path]::Combine($NamespaceRoot,'actions',$ModeContract.slug),
        [System.IO.Path]::Combine($NamespaceRoot,'actions',$ModeContract.slug,$ActionId),
        $DerivedActionRoot,[System.IO.Path]::Combine($DerivedActionRoot,'work'),
        [System.IO.Path]::Combine($DerivedActionRoot,'temp'),[System.IO.Path]::Combine($DerivedActionRoot,'capture'),
        [System.IO.Path]::Combine($DerivedActionRoot,'evidence')
    )) { [void] (Assert-MrieExistingDirectPath $Directory 'Directory') }
    Write-MrieRule192Marker 3
    $PlanIdentity = Read-MrieBoundedDirectFile ([string] $Environment.MRIE_RULE99_STAGEA_PLAN_PATH) $MaximumPlanBytes $PlanSha256
    $Plan = ConvertFrom-MrieStageACanonicalJsonBytes $PlanIdentity.bytes 'plan'
    [void] (Assert-MriePlan $Plan $Environment)
    $EntryIdentity = Read-MrieBoundedDirectFile $EntryPath 4194304L ([string] $Plan.entry_sha256)
    $TransportIdentity = Read-MrieBoundedDirectFile $TransportPath 4194304L ([string] $Plan.transport_sha256)
    if ($EntryIdentity.byte_count -ne [int64] $Plan.entry_byte_count -or $TransportIdentity.byte_count -ne [int64] $Plan.transport_byte_count) {
        throw (New-MrieStageARefusal 'IMPLEMENTATION_BYTE_COUNT_MISMATCH')
    }
    Write-MrieRule192Marker 4
    $IntentRecord = [ordered]@{
        action_id=$ActionId; attempt=$Attempt;
        authority_disposition=$AuthorityDisposition; connector_operation=$ConnectorOperation;
        contact_phase=$ContactPhase; mode=$Mode; product_label=[string] $Plan.product_label;
        provider_label=[string] $Plan.provider_label; schema=$IntentSchema;
        source_identifier_sha256=(Get-MrieUpperSha256 ($Utf8NoBomStrict.GetBytes([string] $Plan.canonical_uri)) $WorkDeadlineMilliseconds)
    }
    $IntentBytes = $Utf8NoBomStrict.GetBytes((ConvertTo-MrieStageACanonicalJsonText $IntentRecord) + "`n")
    $IntentIdentity = Write-MrieCreateOnceRecord $Plan.intent_pending_path $Plan.intent_path $IntentBytes $MaximumTerminalBytes 'SOURCE_INTENT'
    $Source = Get-MrieInertSource $Plan
    $ObservedStatusCode = [int64] $Source.status_code
    $ObservedContentLength = [int64] $Source.content_length
    $ObservedContentType = [string] $Source.content_type
    $ObservedContentEncoding = [string] $Source.content_encoding
    $Body = Read-MrieExactEntityBytes $Source ([int] $Plan.read_buffer_bytes)
    $EvidenceIdentity = Write-MrieCreateOnceRecord $Plan.evidence_pending_path $Plan.evidence_path $Body $MaximumBodyBytes 'RETURNED_TEXT'
    Write-MrieRule192Marker 5
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'POST_WORK_HANDOFF'
}
catch {
    $Failure = $_
    if ($EnvironmentValidationDisposition -eq 'NOT_REACHED') {
        $ActualEnvironmentNameCount = -1L
        $MissingEnvironmentNames = [string[]] @()
        $SurplusEnvironmentNames = [string[]] @()
        $ValueDriftEnvironmentNames = [string[]] @()
    }
}
finally {
    Close-MrieStageADisposable $FixtureStream 'FIXTURE_STREAM' ([ref] $Failure) $PublicationDeadlineMilliseconds
}
}
catch {
    $OuterFailure = $_
    if (-not $script:EmergencyOutcomePublicationArmed) {
        exit 70
    }
    if (-not $script:NormalOutcomePublicationReady) {
        try {
            $EmergencyRefusal = Publish-MrieStageAPrecommonFatalOutcome `
                $Mode $ActionId $Attempt $PlanSha256
            exit 2
        }
        catch {
            exit 70
        }
    }
    try {
        $FailureVariable = Get-Variable -Name Failure -Scope Script -ErrorAction SilentlyContinue
        if ($null -eq $FailureVariable -or $null -eq $FailureVariable.Value) {
            $script:Failure = $OuterFailure
        }
    }
    catch {
        $script:Failure = $OuterFailure
    }
}

try {
    $EmitOutcomeMarkers = ($script:Rule192MarkerStage -eq 5)
    if ($EmitOutcomeMarkers) { Write-MrieRule192Marker 6 }
    $OutcomeAttempted = $true
    $StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue
    if ($null -eq $StopwatchVariable -or $null -eq $StopwatchVariable.Value) {
        $script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    }
    $Status = 'ENTRY_SUCCESS'
    $Refusal = 'NONE'
    if ($null -ne $Failure) { $Status='ENTRY_REFUSED'; $Refusal=Get-MrieStageACode $Failure }
    $Outcome = New-MrieEntryOutcomeRecord $Status $Refusal $Plan
    $OutcomeBytes = $Utf8NoBomStrict.GetBytes((ConvertTo-MrieStageACanonicalJsonText $Outcome) + "`n")
    $OutcomePath = if($Plan.outcome_path -ne ''){[string]$Plan.outcome_path}else{$DerivedOutcomePath}
    $OutcomePendingPath = if($Plan.outcome_pending_path -ne ''){[string]$Plan.outcome_pending_path}else{$DerivedOutcomePendingPath}
    [void] (Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes $MaximumTerminalBytes 'ENTRY_OUTCOME')
    if ($EmitOutcomeMarkers) { Write-MrieRule192Marker 7 }
}
catch {
    try {
        $StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue
        if ($null -ne $StopwatchVariable -and $null -ne $StopwatchVariable.Value) {
            $StopwatchVariable.Value.Stop()
        }
    }
    catch {}
    exit 70
}

$Stopwatch.Stop()
if ($null -ne $Failure) {
    if ($script:Rule192MarkerStage -eq 7) {
        try { Write-MrieRule192Marker 8 }
        catch { exit 70 }
    }
    exit 2
}
if ($script:Rule192MarkerStage -ne 7) { exit 70 }
try { Write-MrieRule192Marker 8 }
catch { exit 70 }
exit 0
