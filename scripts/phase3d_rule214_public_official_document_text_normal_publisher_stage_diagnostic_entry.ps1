# MRIE Rule 214 Stage A normal-outcome microstage diagnostic entry point.
# DORMANT STATIC SOURCE ONLY. This file is not authority to run a process,
# contact a provider, perform a rehearsal, or consume Tier 1 authority.

$script:Rule213StageChannelEnabled = $true

function Write-MrieRule213Stage {
    param([int] $RecordNumber)
    if (-not $script:Rule213StageChannelEnabled) { return }
    try {
        [byte[]] $Record = switch ($RecordNumber) {
            1  { [byte[]] @(77,82,73,69,213,1,0,33,165,90,195,10); break }
            2  { [byte[]] @(77,82,73,69,213,1,0,34,165,90,195,10); break }
            3  { [byte[]] @(77,82,73,69,213,1,1,65,165,90,195,10); break }
            4  { [byte[]] @(77,82,73,69,213,1,1,66,165,90,195,10); break }
            5  { [byte[]] @(77,82,73,69,213,1,1,67,165,90,195,10); break }
            6  { [byte[]] @(77,82,73,69,213,1,1,68,165,90,195,10); break }
            7  { [byte[]] @(77,82,73,69,213,1,1,69,165,90,195,10); break }
            8  { [byte[]] @(77,82,73,69,213,1,1,70,165,90,195,10); break }
            9  { [byte[]] @(77,82,73,69,213,1,1,71,165,90,195,10); break }
            10 { [byte[]] @(77,82,73,69,213,1,1,72,165,90,195,10); break }
            11 { [byte[]] @(77,82,73,69,213,1,2,81,165,90,195,10); break }
            12 { [byte[]] @(77,82,73,69,213,1,2,82,165,90,195,10); break }
            13 { [byte[]] @(77,82,73,69,213,1,2,83,165,90,195,10); break }
            14 { [byte[]] @(77,82,73,69,213,1,2,84,165,90,195,10); break }
            15 { [byte[]] @(77,82,73,69,213,1,2,85,165,90,195,10); break }
            16 { [byte[]] @(77,82,73,69,213,1,2,86,165,90,195,10); break }
            17 { [byte[]] @(77,82,73,69,213,1,2,87,165,90,195,10); break }
            18 { [byte[]] @(77,82,73,69,213,1,2,88,165,90,195,10); break }
            19 { [byte[]] @(77,82,73,69,213,1,2,89,165,90,195,10); break }
            20 { [byte[]] @(77,82,73,69,214,1,2,90,165,90,195,10); break }
            21 { [byte[]] @(77,82,73,69,214,1,2,91,165,90,195,10); break }
            22 { [byte[]] @(77,82,73,69,214,1,2,92,165,90,195,10); break }
            23 { [byte[]] @(77,82,73,69,214,1,2,93,165,90,195,10); break }
            24 { [byte[]] @(77,82,73,69,214,1,2,94,165,90,195,10); break }
            25 { [byte[]] @(77,82,73,69,214,1,2,95,165,90,195,10); break }
            default { $script:Rule213StageChannelEnabled = $false; return }
        }
        $StandardOutput = [Console]::OpenStandardOutput()
        $StandardOutput.Write($Record, 0, $Record.Length)
        $StandardOutput.Flush()
    }
    catch {
        $script:Rule213StageChannelEnabled = $false
    }
}

Write-MrieRule213Stage 1

$script:EmergencyOutcomePublicationArmed = $false
$script:NormalOutcomePublicationReady = $false

function Publish-MrieStageAPrecommonFatalOutcome {
    param(
        [string] $EmergencyMode,
        [string] $EmergencyActionId,
        [string] $EmergencyAttempt,
        [string] $EmergencyPlanSha256
    )

    Write-MrieRule213Stage 3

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
        if (($EmergencyMode -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL' -and
             $EmergencyMode -cne 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE') -or
            $EmergencyActionId -cnotmatch '^[0-9a-f]{32}$' -or
            $EmergencyAttempt -cne 'attempt-000001' -or
            $EmergencyPlanSha256 -cnotmatch '^[0-9A-F]{64}$') {
            throw [System.InvalidOperationException]::new('EMERGENCY_INPUT_BINDING_INVALID')
        }

        $Slug = if($EmergencyMode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){
            'inert-official-document-text-rehearsal'
        }else{
            'public-official-document-text-evidence'
        }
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

        if ($EmergencyMode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL') {
            $AuthorityDisposition = 'NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT'
            $ContactPhase = 'INERT_FIXTURE_ONLY'
            $RetrievalClockAssurance = 'NOT_APPLICABLE'
            $RetrievalTimeDisposition = 'NOT_APPLICABLE'
        }
        else {
            $AuthorityDisposition = 'NOT_CONSUMED_PROVED_PRECONTACT'
            $ContactPhase = 'PRECONTACT'
            $RetrievalClockAssurance = 'NOT_OBSERVED'
            $RetrievalTimeDisposition = 'NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF'
        }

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
            ',"expected_name_count":17' +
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
            ',"schema":"mrie.rule99.public_official_document_text.entry_outcome.v4"' +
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
        Write-MrieRule213Stage 4

        [void] (& $AssertEmergencyDirectDirectory $EvidenceRoot)
        & $AssertEmergencyLeafAbsent $PendingPath 'EMERGENCY_PENDING_INITIAL'
        & $AssertEmergencyLeafAbsent $OutcomePath 'EMERGENCY_FINAL_INITIAL'
        Write-MrieRule213Stage 5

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
            Write-MrieRule213Stage 6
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
        Write-MrieRule213Stage 7

        $PendingReadback = & $ReadEmergencyDirectFile $PendingPath 'EMERGENCY_PENDING_READBACK'
        if ($PendingReadback.byte_count -ne $OutcomeBytes.Length -or
            $PendingReadback.sha256 -cne $ExpectedHash) {
            throw [System.InvalidOperationException]::new('PENDING_READBACK_MISMATCH')
        }
        Write-MrieRule213Stage 8

        [void] (& $AssertEmergencyDirectDirectory $EvidenceRoot)
        & $AssertEmergencyDirectFile $PendingPath 'EMERGENCY_PENDING_PREMOVE'
        & $AssertEmergencyLeafAbsent $OutcomePath 'EMERGENCY_FINAL_PREMOVE'
        & $AssertEmergencyDeadline 'EMERGENCY_MOVE_BEFORE'
        [System.IO.File]::Move($PendingPath, $OutcomePath)
        & $AssertEmergencyDeadline 'EMERGENCY_MOVE_AFTER'
        Write-MrieRule213Stage 9
        & $AssertEmergencyLeafAbsent $PendingPath 'EMERGENCY_PENDING_POSTMOVE'
        & $AssertEmergencyDirectFile $OutcomePath 'EMERGENCY_FINAL_POSTMOVE'

        $FinalReadback = & $ReadEmergencyDirectFile $OutcomePath 'EMERGENCY_FINAL_READBACK'
        if ($FinalReadback.byte_count -ne $OutcomeBytes.Length -or
            $FinalReadback.sha256 -cne $ExpectedHash) {
            throw [System.InvalidOperationException]::new('FINAL_READBACK_MISMATCH')
        }
        Write-MrieRule213Stage 10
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
    ($RawEntryArguments[1] -cne 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL' -and
        $RawEntryArguments[1] -cne 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE') -or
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
Write-MrieRule213Stage 2

$script:PSModuleAutoLoadingPreference = 'None'
$global:PSModuleAutoLoadingPreference = 'None'
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$ProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$EntryPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_rule214_public_official_document_text_normal_publisher_stage_diagnostic_entry.ps1'
)
$TransportPath = [System.IO.Path]::Combine(
    $ProjectRoot,
    'scripts',
    'phase3d_rule214_public_official_document_text_normal_publisher_stage_diagnostic_transport.mjs'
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
$MaximumDiagnosticStderrBytes = 32768L
$MaximumTerminalBytes = 262144L
$PublicationDeadlineMilliseconds = 210000L
$WorkDeadlineMilliseconds = 180000L
$ConnectorOperation = 'SYSTEM_NET_HTTP_HTTP11_GET_RESPONSE_HEADERS_READ_EXACT_BODY'
$RequestSchema = 'mrie.rule99.public_official_document_text.request.v1'
$ResponseSchema = 'mrie.rule99.public_official_document_text.response_metadata.v1'
$IntentSchema = 'mrie.rule99.public_official_document_text.source_intent.v1'
$ReturnedTextSchema = 'mrie.rule99.public_official_document_text.returned_text.v1'
$OutcomeSchema = 'mrie.rule99.public_official_document_text.entry_outcome.v4'
$TerminalSchemaV2 = 'mrie.rule99.public_official_document_text.terminal.v2'
$TerminalSchemaV3 = 'mrie.rule214.public_official_document_text.normal_publisher_stage_diagnostic.terminal.v1'
$RedirectPolicy = 'REFUSE_ALL_REDIRECTS_AND_CROSS_ORIGIN'
$LiveProviders = @('GITHUB_ACTIONS','MICROSOFT_AZURE_PIPELINES','AWS_CODEBUILD')
$LiveProviderOrigins = [ordered]@{
    GITHUB_ACTIONS = 'https://docs.github.com'
    MICROSOFT_AZURE_PIPELINES = 'https://learn.microsoft.com'
    AWS_CODEBUILD = 'https://docs.aws.amazon.com'
}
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
$AuthorityDisposition = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'NOT_APPLICABLE_INERT_NO_EXTERNAL_CONTACT'}else{'NOT_CONSUMED_PROVED_PRECONTACT'}
$ContactPhase = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'INERT_FIXTURE_ONLY'}else{'PRECONTACT'}
$EvidenceIdentity = $null
$IntentIdentity = $null
$RetrievalTime = $null
$RetrievalTimeDisposition = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'NOT_APPLICABLE'}else{'NOT_CAPTURED_BEFORE_PROVED_ENTITY_EOF'}
$RetrievalClockAssurance = if($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL'){'NOT_APPLICABLE'}else{'NOT_OBSERVED'}
$ObservedStatusCode = 0L
$ObservedContentLength = 0L
$ObservedContentType = 'NOT_OBSERVED'
$ObservedContentEncoding = 'NOT_OBSERVED'
$Handler = $null
$Client = $null
$Request = $null
$Response = $null
$ResponseStream = $null
$FixtureStream = $null
$Cancellation = $null
$HttpDeadlineMilliseconds = 0L
$HttpCompletionOptionResponseHeadersRead = $null
$SendAsyncMethod = $null
$CleanupFailureObserved = $false
$EnvironmentValidationDisposition = 'NOT_REACHED'
$ExpectedEnvironmentNameCount = 17L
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

function Wait-MrieHttpTask {
    param([object] $Task, [string] $Stage)
    $Primary = $null
    $Result = $null
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Stage + '_WORK_BEFORE') }
    catch { $Primary = $_ }
    if ($null -eq $Primary) {
        try {
            if ($HttpDeadlineMilliseconds -le 0L) { throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_UNSET') }
            $Remaining = $HttpDeadlineMilliseconds - $Stopwatch.ElapsedMilliseconds
            if ($Remaining -le 0L) {
                if ($null -ne $Cancellation) { $Cancellation.Cancel() }
                throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED')
            }
            $Completed = $false
            $WaitFailure = $null
            try { $Completed = $Task.Wait([int] [Math]::Min($Remaining, [int]::MaxValue)) }
            catch { $WaitFailure = $_; $Completed = $true }
            if (-not $Completed) {
                if ($null -ne $Cancellation) { $Cancellation.Cancel() }
                throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED')
            }
            try { $Result = $Task.GetAwaiter().GetResult() }
            catch [System.Threading.Tasks.TaskCanceledException] { throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }
            catch [System.OperationCanceledException] { throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }
            if ($null -ne $WaitFailure) { throw $WaitFailure }
        }
        catch { $Primary = $_ }
    }
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Stage + '_WORK_AFTER') }
    catch { if ($null -eq $Primary) { $Primary = $_ } }
    try {
        if ($HttpDeadlineMilliseconds -le 0L -or $Stopwatch.ElapsedMilliseconds -ge $HttpDeadlineMilliseconds -or
            ($null -ne $Cancellation -and $Cancellation.IsCancellationRequested)) {
            if ($null -ne $Cancellation -and -not $Cancellation.IsCancellationRequested) { $Cancellation.Cancel() }
            throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED')
        }
    }
    catch { if ($null -eq $Primary) { $Primary = $_ } }
    if ($null -ne $Primary) { throw $Primary }
    return $Result
}

function Assert-MrieHttpDeadline {
    param([string] $Stage)
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds ($Stage + '_WORK_DEADLINE')
    if ($HttpDeadlineMilliseconds -le 0L -or $Stopwatch.ElapsedMilliseconds -ge $HttpDeadlineMilliseconds -or
        ($null -ne $Cancellation -and $Cancellation.IsCancellationRequested)) {
        if ($null -ne $Cancellation -and -not $Cancellation.IsCancellationRequested) { $Cancellation.Cancel() }
        throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED')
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
    if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 14 }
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
        if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 15 }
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
    if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 16 }
    $PendingReadback = Read-MrieBoundedDirectFile $Pending $MaximumBytes '' $PublicationDeadlineMilliseconds
    $ExpectedHash = Get-MrieUpperSha256 $Bytes $PublicationDeadlineMilliseconds
    if ($PendingReadback.byte_count -ne $Bytes.Length -or $PendingReadback.sha256 -ne $ExpectedHash) {
        throw (New-MrieStageARefusal 'PENDING_READBACK_MISMATCH')
    }
    if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 17 }
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_MOVE_BEFORE')
    [System.IO.File]::Move($Pending, $Final)
    Assert-MrieStageADeadline $PublicationDeadlineMilliseconds ($Label + '_MOVE_AFTER')
    if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 18 }
    $FinalReadback = Read-MrieBoundedDirectFile $Final $MaximumBytes '' $PublicationDeadlineMilliseconds
    if ($FinalReadback.byte_count -ne $Bytes.Length -or $FinalReadback.sha256 -ne $ExpectedHash) {
        throw (New-MrieStageARefusal 'FINAL_READBACK_MISMATCH')
    }
    if ($Label -ceq 'ENTRY_OUTCOME') { Write-MrieRule213Stage 19 }
    return [ordered]@{ path = $Final; byte_count = [int64] $Bytes.Length; sha256 = $ExpectedHash }
}

function Assert-MrieExactEnvironment {
    param(
        [string] $ExpectedPlanPath,
        [string] $ExpectedTempRoot
    )
    $Expected = [ordered]@{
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
    $script:EnvironmentValidationDisposition = 'EXACT_17_MEMBER_MATCH'
    return $Expected
}

function Get-MrieModeContract {
    if ($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL') {
        return [ordered]@{
            slug = 'inert-official-document-text-rehearsal'
            plan_schema = 'mrie.rule99.public_official_document_text.inert_plan.v1'
            terminal_schema = $TerminalSchemaV3
            diagnostic_enabled = $true
        }
    }
    return [ordered]@{
        slug = 'public-official-document-text-evidence'
        plan_schema = 'mrie.rule99.public_official_document_text.live_plan.v1'
        terminal_schema = $TerminalSchemaV2
        diagnostic_enabled = $false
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
        'entry_byte_count','entry_path',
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
    if ($Contract.diagnostic_enabled) {
        $Keys += @('diagnostic_stderr_byte_limit','diagnostic_stderr_path','diagnostic_stderr_pending_path')
    }
    Assert-MrieExactKeys $Plan $Keys 'plan'
    $StringKeys = @(
        'action_id','action_root','allowed_content_encoding','attempt','canonical_origin','canonical_uri',
        'capture_root','connector_operation','entry_path','entry_sha256','evidence_path','evidence_pending_path',
        'expected_media_type','fixture_path','fixture_sha256','freshness_not_after_utc','freshness_not_before_utc',
        'intent_path','intent_pending_path','intent_schema','method','mode','outcome_path','outcome_pending_path','outcome_schema',
        'plan_path','product_label','provider_label','redirect_policy','request_schema','response_schema',
        'returned_text_schema','schema','stderr_capture_path','stderr_capture_pending_path','stdout_capture_path',
        'stdout_capture_pending_path','temp_root','terminal_path','terminal_pending_path','terminal_schema',
        'transport_path','transport_sha256','work_root'
    )
    if ($Contract.diagnostic_enabled) {
        $StringKeys += @('diagnostic_stderr_path','diagnostic_stderr_pending_path')
    }
    foreach ($Key in $StringKeys) { Assert-MrieStageAString $Plan[$Key] ('PLAN_' + $Key.ToUpperInvariant()) }
    $IntegerKeys = @(
        'application_retry_count','body_byte_limit','entry_byte_count','entry_publication_deadline_seconds',
        'entry_work_deadline_seconds','fixture_byte_count','host_cancellation_deadline_seconds',
        'host_termination_deadline_seconds','http_deadline_seconds','outer_deadline_seconds',
        'preflight_deadline_seconds','publication_reserve_seconds','read_buffer_bytes',
        'response_header_byte_limit','termination_reserve_seconds','transport_byte_count','uri_ascii_byte_limit'
    )
    if ($Contract.diagnostic_enabled) { $IntegerKeys += 'diagnostic_stderr_byte_limit' }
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
    if ($Contract.diagnostic_enabled) {
        $Bindings.diagnostic_stderr_path = [System.IO.Path]::Combine($ExpectedEvidence,'raw-child-stderr.bin')
        $Bindings.diagnostic_stderr_pending_path = [System.IO.Path]::Combine($ExpectedEvidence,'raw-child-stderr.bin.pending')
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
    if ($Contract.diagnostic_enabled -and
        $Plan.diagnostic_stderr_byte_limit -ne $MaximumDiagnosticStderrBytes) {
        throw (New-MrieStageARefusal 'PLAN_DIAGNOSTIC_STDERR_LIMIT_MISMATCH')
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
    if ($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL') {
        if ($Plan.provider_label -cne 'INERT_FIXTURE' -or $Plan.product_label -cne 'INERT_FIXTURE' -or
            $Plan.fixture_path -cne $FixturePath -or $Plan.fixture_sha256 -notmatch '^[0-9A-F]{64}$' -or
            $Plan.fixture_byte_count -lt 1L -or $PathSet.Contains($FixturePath)) {
            throw (New-MrieStageARefusal 'INERT_SOURCE_BINDING_MISMATCH')
        }
    }
    else {
        if ($LiveProviders -cnotcontains $Plan.provider_label -or $Plan.product_label -cne $Plan.provider_label -or
            $Plan.canonical_origin -cne [string] $LiveProviderOrigins[$Plan.provider_label] -or
            $Plan.fixture_path -cne '' -or $Plan.fixture_sha256 -cne 'NOT_APPLICABLE' -or
            $Plan.fixture_byte_count -ne 0L) { throw (New-MrieStageARefusal 'LIVE_SOURCE_BINDING_MISMATCH') }
    }
    $NotBefore = [DateTimeOffset]::MinValue
    $NotAfter = [DateTimeOffset]::MinValue
    $DateStyles = [Globalization.DateTimeStyles]::AssumeUniversal -bor [Globalization.DateTimeStyles]::AdjustToUniversal
    if (-not [DateTimeOffset]::TryParseExact($Plan.freshness_not_before_utc,'yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture,$DateStyles,[ref] $NotBefore) -or
        -not [DateTimeOffset]::TryParseExact($Plan.freshness_not_after_utc,'yyyy-MM-ddTHH:mm:ss.fffffffZ',[Globalization.CultureInfo]::InvariantCulture,$DateStyles,[ref] $NotAfter) -or
        $NotBefore -ge $NotAfter) { throw (New-MrieStageARefusal 'FRESHNESS_POLICY_INVALID') }
    return [ordered]@{ contract=$Contract; uri=$Uri; not_before=$NotBefore; not_after=$NotAfter; bindings=$Bindings }
}

function New-MrieConfiguredHttpObjects {
    param([System.Collections.IDictionary] $Plan, [Uri] $Uri)
    $AssemblyName = 'System.Net.Http, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b03f5f7f11d50a3a'
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'SYSTEM_NET_HTTP_LOAD_IMMEDIATELY_BEFORE'
    $Assembly = [System.Reflection.Assembly]::Load($AssemblyName)
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'SYSTEM_NET_HTTP_LOAD_IMMEDIATELY_AFTER'
    if ($Assembly.FullName -cne $AssemblyName) { throw (New-MrieStageARefusal 'SYSTEM_NET_HTTP_IDENTITY_MISMATCH') }
    $TypeNames = @(
        'System.Net.Http.HttpClientHandler','System.Net.Http.HttpMessageHandler','System.Net.Http.HttpClient',
        'System.Net.Http.HttpRequestMessage','System.Net.Http.HttpMethod','System.Net.Http.HttpCompletionOption'
    )
    $Types = [ordered]@{}
    foreach ($TypeName in $TypeNames) {
        $Resolved = $Assembly.GetType($TypeName, $true, $false)
        if ($null -eq $Resolved -or -not [object]::ReferenceEquals($Resolved.Assembly, $Assembly)) {
            throw (New-MrieStageARefusal 'SYSTEM_NET_HTTP_TYPE_IDENTITY_MISMATCH')
        }
        $Types[$TypeName] = $Resolved
    }
    $HandlerType = [Type] $Types['System.Net.Http.HttpClientHandler']
    $MessageHandlerType = [Type] $Types['System.Net.Http.HttpMessageHandler']
    $ClientType = [Type] $Types['System.Net.Http.HttpClient']
    $RequestType = [Type] $Types['System.Net.Http.HttpRequestMessage']
    $MethodType = [Type] $Types['System.Net.Http.HttpMethod']
    $CompletionType = [Type] $Types['System.Net.Http.HttpCompletionOption']
    $HandlerConstructor = $HandlerType.GetConstructor([Type]::EmptyTypes)
    $ClientConstructor = $ClientType.GetConstructor([Type[]] @($MessageHandlerType, [bool]))
    $RequestConstructor = $RequestType.GetConstructor([Type[]] @($MethodType, [Uri]))
    $GetMethodProperty = $MethodType.GetProperty('Get', [System.Reflection.BindingFlags]'Public,Static')
    $script:SendAsyncMethod = $ClientType.GetMethod(
        'SendAsync',
        [Type[]] @($RequestType, $CompletionType, [System.Threading.CancellationToken])
    )
    if ($null -eq $HandlerConstructor -or $null -eq $ClientConstructor -or $null -eq $RequestConstructor -or
        $null -eq $GetMethodProperty -or $null -eq $SendAsyncMethod -or
        -not [object]::ReferenceEquals($SendAsyncMethod.DeclaringType, $ClientType)) {
        throw (New-MrieStageARefusal 'SYSTEM_NET_HTTP_MEMBER_BINDING_MISMATCH')
    }
    $script:HttpCompletionOptionResponseHeadersRead = [Enum]::Parse($CompletionType, 'ResponseHeadersRead', $false)
    $HttpGet = $GetMethodProperty.GetValue($null, $null)
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_HANDLER_CREATE_IMMEDIATELY_BEFORE'
    $script:Handler = $HandlerConstructor.Invoke([object[]] @())
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_HANDLER_CREATE_IMMEDIATELY_AFTER'
    $Handler.AllowAutoRedirect = $false
    $Handler.UseProxy = $false
    $Handler.Proxy = $null
    $Handler.UseCookies = $false
    $Handler.UseDefaultCredentials = $false
    $Handler.Credentials = $null
    $Handler.PreAuthenticate = $false
    $Handler.AutomaticDecompression = [System.Net.DecompressionMethods]::None
    $Handler.MaxResponseHeadersLength = 64
    $RevocationProperty = $Handler.PSObject.Properties['CheckCertificateRevocationList']
    if ($null -eq $RevocationProperty) { throw (New-MrieStageARefusal 'REVOCATION_CONFIGURATION_UNAVAILABLE') }
    $Handler.CheckCertificateRevocationList = $false
    if ($Handler.AllowAutoRedirect -ne $false -or $Handler.UseProxy -ne $false -or $null -ne $Handler.Proxy -or
        $Handler.UseCookies -ne $false -or $Handler.UseDefaultCredentials -ne $false -or $null -ne $Handler.Credentials -or
        $Handler.PreAuthenticate -ne $false -or $Handler.AutomaticDecompression -ne [System.Net.DecompressionMethods]::None -or
        $Handler.MaxResponseHeadersLength -ne 64 -or $Handler.CheckCertificateRevocationList -ne $false -or
        $Handler.ClientCertificates.Count -ne 0) { throw (New-MrieStageARefusal 'HTTP_HANDLER_READBACK_MISMATCH') }
    $CustomCallback = $Handler.PSObject.Properties['ServerCertificateCustomValidationCallback']
    if ($null -eq $CustomCallback -or $null -ne $CustomCallback.Value) { throw (New-MrieStageARefusal 'CUSTOM_CERTIFICATE_CALLBACK_REFUSED') }
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_CLIENT_CREATE_IMMEDIATELY_BEFORE'
    $script:Client = $ClientConstructor.Invoke([object[]] @($Handler, $false))
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_CLIENT_CREATE_IMMEDIATELY_AFTER'
    $Client.Timeout = [System.Threading.Timeout]::InfiniteTimeSpan
    $DefaultHeaderCount = 0
    foreach ($DefaultHeader in $Client.DefaultRequestHeaders) { $DefaultHeaderCount++ }
    if ($Client.Timeout -ne [System.Threading.Timeout]::InfiniteTimeSpan -or $DefaultHeaderCount -ne 0) {
        throw (New-MrieStageARefusal 'HTTP_CLIENT_READBACK_MISMATCH')
    }
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_REQUEST_CREATE_IMMEDIATELY_BEFORE'
    $script:Request = $RequestConstructor.Invoke([object[]] @($HttpGet, $Uri))
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_REQUEST_CREATE_IMMEDIATELY_AFTER'
    $Request.Version = [Version]::new(1,1)
    if ($null -ne $Request.Content -or $Request.Method.Method -cne 'GET' -or $Request.Version -ne [Version]::new(1,1) -or
        $Request.RequestUri.AbsoluteUri -cne $Uri.AbsoluteUri) {
        throw (New-MrieStageARefusal 'HTTP_REQUEST_SHAPE_MISMATCH')
    }
    foreach ($Name in @('Accept','Accept-Charset','Accept-Encoding','Cache-Control','Connection','User-Agent')) {
        if (-not $Request.Headers.TryAddWithoutValidation($Name, [string] $Plan.request_headers[$Name])) {
            throw (New-MrieStageARefusal 'REQUEST_HEADER_SET_FAILED')
        }
    }
    $ExpectedNames = @('Accept','Accept-Charset','Accept-Encoding','Cache-Control','Connection','User-Agent')
    $ActualNames = [System.Collections.Generic.List[string]]::new()
    foreach ($Header in $Request.Headers) { [void] $ActualNames.Add($Header.Key) }
    $Actual = $ActualNames.ToArray(); [System.Array]::Sort($Actual,[System.StringComparer]::OrdinalIgnoreCase)
    $Expected = [string[]] $ExpectedNames.Clone(); [System.Array]::Sort($Expected,[System.StringComparer]::OrdinalIgnoreCase)
    if ($Actual.Length -ne $Expected.Length) { throw (New-MrieStageARefusal 'REQUEST_HEADER_ALLOWLIST_MISMATCH') }
    for ($Index=0; $Index -lt $Actual.Length; $Index++) { if ($Actual[$Index] -ine $Expected[$Index]) { throw (New-MrieStageARefusal 'REQUEST_HEADER_ALLOWLIST_MISMATCH') } }
    Assert-MrieRequestReadback $Plan $Uri $false
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'CANCELLATION_SOURCE_CREATE_IMMEDIATELY_BEFORE'
    $script:Cancellation = [System.Threading.CancellationTokenSource]::new()
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'CANCELLATION_SOURCE_CREATE_IMMEDIATELY_AFTER'
}

function Get-MrieSemanticHeaderBytes {
    param([object] $Message)
    $Builder = [System.Text.StringBuilder]::new()
    foreach ($Header in $Message.Headers) {
        [void] $Builder.Append($Header.Key); [void] $Builder.Append(':')
        [void] $Builder.Append([string]::Join(',', [string[]] @($Header.Value)))
        [void] $Builder.Append("`r`n")
    }
    foreach ($Header in $Message.Content.Headers) {
        [void] $Builder.Append($Header.Key); [void] $Builder.Append(':')
        [void] $Builder.Append([string]::Join(',', [string[]] @($Header.Value)))
        [void] $Builder.Append("`r`n")
    }
    return [int64] $Utf8NoBomStrict.GetByteCount($Builder.ToString())
}

function Assert-MrieRequestReadback {
    param(
        [System.Collections.IDictionary] $Plan,
        [Uri] $Uri,
        [bool] $IncludeHost
    )
    if ($null -ne $Request.Content -or $Request.Method.Method -cne 'GET' -or
        $Request.Version -ne [Version]::new(1,1) -or
        -not [string]::Equals($Request.RequestUri.AbsoluteUri, $Uri.AbsoluteUri, [System.StringComparison]::Ordinal)) {
        throw (New-MrieStageARefusal 'HTTP_REQUEST_FINAL_SHAPE_MISMATCH')
    }
    $ExpectedHeaders = [ordered]@{
        'Accept' = [string] $Plan.request_headers.Accept
        'Accept-Charset' = [string] $Plan.request_headers.'Accept-Charset'
        'Accept-Encoding' = [string] $Plan.request_headers.'Accept-Encoding'
        'Cache-Control' = [string] $Plan.request_headers.'Cache-Control'
        'Connection' = [string] $Plan.request_headers.Connection
        'User-Agent' = [string] $Plan.request_headers.'User-Agent'
    }
    if ($IncludeHost) { $ExpectedHeaders['Host'] = $Uri.Host }
    $ActualNames = [System.Collections.Generic.List[string]]::new()
    foreach ($Header in $Request.Headers) { [void] $ActualNames.Add([string] $Header.Key) }
    $Actual = $ActualNames.ToArray()
    [System.Array]::Sort($Actual, [System.StringComparer]::OrdinalIgnoreCase)
    $Expected = [string[]] @($ExpectedHeaders.Keys)
    [System.Array]::Sort($Expected, [System.StringComparer]::OrdinalIgnoreCase)
    if ($Actual.Length -ne $Expected.Length) { throw (New-MrieStageARefusal 'REQUEST_HEADER_ALLOWLIST_MISMATCH') }
    for ($Index = 0; $Index -lt $Expected.Length; $Index++) {
        if (-not [string]::Equals($Actual[$Index], $Expected[$Index], [System.StringComparison]::OrdinalIgnoreCase)) {
            throw (New-MrieStageARefusal 'REQUEST_HEADER_ALLOWLIST_MISMATCH')
        }
    }
    foreach ($Name in $ExpectedHeaders.Keys) {
        $Values = [System.Collections.Generic.IEnumerable[string]] $null
        if (-not $Request.Headers.TryGetValues([string] $Name, [ref] $Values)) {
            throw (New-MrieStageARefusal 'REQUEST_HEADER_READBACK_MISSING')
        }
        $ValueArray = [string[]] @($Values)
        $CanonicalValue = [string]::Join(', ', $ValueArray)
        if ($ValueArray.Length -lt 1 -or
            -not [string]::Equals($CanonicalValue, [string] $ExpectedHeaders[$Name], [System.StringComparison]::Ordinal)) {
            throw (New-MrieStageARefusal 'REQUEST_HEADER_VALUE_MISMATCH')
        }
    }
    if ($IncludeHost -and
        (-not [string]::Equals($Request.Headers.Host, $Uri.Host, [System.StringComparison]::Ordinal) -or
         $Request.Headers.Host.IndexOf(':') -ge 0)) {
        throw (New-MrieStageARefusal 'HOST_HEADER_READBACK_MISMATCH')
    }
}

function Get-MrieLiveSource {
    param([System.Collections.IDictionary] $Plan, [Uri] $Uri)
    $Request.Headers.Host = $Uri.Host
    Assert-MrieRequestReadback $Plan $Uri $true
    $SendArguments = [object[]] @($Request, $HttpCompletionOptionResponseHeadersRead, $Cancellation.Token)
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'SEND_IMMEDIATELY_BEFORE'
    Assert-MrieHttpDeadline 'SEND_IMMEDIATELY_BEFORE'
    $script:AuthorityDisposition = 'CONSUMED_OR_UNRESOLVED'
    $script:ContactPhase = 'REQUEST_SEND_STARTED'
    $script:AuthorityConsumed = $true
    $SendTask = $SendAsyncMethod.Invoke($Client, $SendArguments)
    $script:Response = Wait-MrieHttpTask $SendTask 'SEND'
    $script:AuthorityDisposition = 'CONSUMED'
    $script:ContactPhase = 'RESPONSE_HEADERS_RECEIVED'
    if ($null -eq $Response) { throw (New-MrieStageARefusal 'HTTP_RESPONSE_MISSING') }
    $script:ObservedStatusCode = [int64] $Response.StatusCode
    if ($ObservedStatusCode -ne 200L -or $Response.Version -ne [Version]::new(1,1)) {
        throw (New-MrieStageARefusal 'HTTP_STATUS_OR_VERSION_REFUSED')
    }
    $HeaderValues = [System.Collections.Generic.IEnumerable[string]] $null
    $HasLocation = $Response.Headers.TryGetValues('Location', [ref] $HeaderValues)
    $HeaderValues = [System.Collections.Generic.IEnumerable[string]] $null
    $HasTransferEncoding = $Response.Headers.TryGetValues('Transfer-Encoding', [ref] $HeaderValues)
    $HeaderValues = [System.Collections.Generic.IEnumerable[string]] $null
    $HasTrailer = $Response.Headers.TryGetValues('Trailer', [ref] $HeaderValues)
    $HeaderValues = [System.Collections.Generic.IEnumerable[string]] $null
    $HasContentRange = $Response.Content.Headers.TryGetValues('Content-Range', [ref] $HeaderValues)
    if ($HasLocation -or $HasTransferEncoding -or $HasTrailer -or $HasContentRange) {
        throw (New-MrieStageARefusal 'REDIRECT_OR_FRAMING_HEADER_REFUSED')
    }
    $EncodingValues = [string[]] @($Response.Content.Headers.ContentEncoding)
    if ($EncodingValues.Length -gt 1 -or ($EncodingValues.Length -eq 1 -and $EncodingValues[0] -cne 'identity')) {
        throw (New-MrieStageARefusal 'CONTENT_ENCODING_REFUSED')
    }
    $Length = $Response.Content.Headers.ContentLength
    if ($null -eq $Length) { throw (New-MrieStageARefusal 'CONTENT_LENGTH_REFUSED') }
    $LengthValue = [int64] $Length
    if ($LengthValue -lt 1L -or $LengthValue -gt [int64] $Plan.body_byte_limit) {
        throw (New-MrieStageARefusal 'CONTENT_LENGTH_REFUSED')
    }
    $script:ObservedContentLength = $LengthValue
    $Media = $Response.Content.Headers.ContentType
    if ($null -eq $Media -or $Media.MediaType -cne $Plan.expected_media_type) {
        throw (New-MrieStageARefusal 'CONTENT_TYPE_REFUSED')
    }
    $MediaParameters = @($Media.Parameters)
    if ($MediaParameters.Length -gt 1 -or
        ($MediaParameters.Length -eq 1 -and
         ($MediaParameters[0].Name -cne 'charset' -or ([string] $MediaParameters[0].Value).Trim('"') -cne 'utf-8')) -or
        ($null -ne $Media.CharSet -and $Media.CharSet.Trim('"') -cne 'utf-8')) {
        throw (New-MrieStageARefusal 'CONTENT_TYPE_PARAMETER_REFUSED')
    }
    $script:ObservedContentType = [string] $Media.MediaType
    $script:ObservedContentEncoding = if($EncodingValues.Length -eq 0){''}else{'identity'}
    if ((Get-MrieSemanticHeaderBytes $Response) -gt [int64] $Plan.response_header_byte_limit) {
        throw (New-MrieStageARefusal 'SEMANTIC_HEADER_BOUND_REFUSED')
    }
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'RESPONSE_STREAM_ACQUIRE_IMMEDIATELY_BEFORE'
    Assert-MrieHttpDeadline 'RESPONSE_STREAM_ACQUIRE_IMMEDIATELY_BEFORE'
    $StreamTask = $Response.Content.ReadAsStreamAsync()
    if (-not $StreamTask.IsCompleted) { throw (New-MrieStageARefusal 'RESPONSE_STREAM_ACQUISITION_NOT_SYNCHRONOUS') }
    $script:ResponseStream = Wait-MrieHttpTask $StreamTask 'RESPONSE_STREAM_ACQUIRE'
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'RESPONSE_STREAM_ACQUIRE_IMMEDIATELY_AFTER'
    return [ordered]@{
        stream=$ResponseStream; content_length=$LengthValue; content_type=$Media.MediaType;
        content_encoding=if($EncodingValues.Length -eq 0){''}else{'identity'}; status_code=200; http_version='1.1'
    }
}

function Get-MrieInertSource {
    param([System.Collections.IDictionary] $Plan, [Uri] $Uri)
    $Request.Headers.Host = $Uri.Host
    Assert-MrieRequestReadback $Plan $Uri $true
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
    if ($Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE') { $script:ContactPhase = 'ENTITY_READ_STARTED' }
    while ($Offset -lt $Bytes.Length) {
        Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_READ_BEFORE'
        $Count = [Math]::Min($Buffer.Length, $Bytes.Length - $Offset)
        Assert-MrieHttpDeadline 'ENTITY_READ_IMMEDIATELY_BEFORE'
        $ReadTask = $Source.stream.ReadAsync($Buffer, 0, $Count, $Cancellation.Token)
        $Read = Wait-MrieHttpTask $ReadTask 'ENTITY_READ'
        Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_READ_AFTER'
        if ($Read -le 0) { throw (New-MrieStageARefusal 'PREMATURE_ENTITY_EOF') }
        [System.Buffer]::BlockCopy($Buffer, 0, $Bytes, $Offset, $Read)
        $Offset += $Read
    }
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_EOF_READ_BEFORE'
    Assert-MrieHttpDeadline 'ENTITY_EOF_READ_IMMEDIATELY_BEFORE'
    $EofTask = $Source.stream.ReadAsync($Buffer, 0, 1, $Cancellation.Token)
    $Extra = Wait-MrieHttpTask $EofTask 'ENTITY_EOF_READ'
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'ENTITY_EOF_READ_AFTER'
    if ($Extra -ne 0) { throw (New-MrieStageARefusal 'EXCESS_ENTITY_BYTES') }
    if ($Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE') {
        $script:RetrievalTime = [DateTimeOffset]::UtcNow
        $script:RetrievalTimeDisposition = 'CAPTURED_IMMEDIATELY_AFTER_PROVED_ENTITY_EOF'
        $script:RetrievalClockAssurance = 'UNAUTHENTICATED_HOST_WALL_CLOCK'
        $script:ContactPhase = 'ENTITY_EOF_COMPLETED'
    }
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
Write-MrieRule213Stage 11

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
    $PlanIdentity = Read-MrieBoundedDirectFile ([string] $Environment.MRIE_RULE99_STAGEA_PLAN_PATH) $MaximumPlanBytes $PlanSha256
    $Plan = ConvertFrom-MrieStageACanonicalJsonBytes $PlanIdentity.bytes 'plan'
    $Validated = Assert-MriePlan $Plan $Environment
    $EntryIdentity = Read-MrieBoundedDirectFile $EntryPath 4194304L ([string] $Plan.entry_sha256)
    $TransportIdentity = Read-MrieBoundedDirectFile $TransportPath 4194304L ([string] $Plan.transport_sha256)
    if ($EntryIdentity.byte_count -ne [int64] $Plan.entry_byte_count -or $TransportIdentity.byte_count -ne [int64] $Plan.transport_byte_count) {
        throw (New-MrieStageARefusal 'IMPLEMENTATION_BYTE_COUNT_MISMATCH')
    }
    New-MrieConfiguredHttpObjects $Plan $Validated.uri
    $IntentRecord = [ordered]@{
        action_id=$ActionId; attempt=$Attempt;
        authority_disposition=$AuthorityDisposition; connector_operation=$ConnectorOperation;
        contact_phase=$ContactPhase; mode=$Mode; product_label=[string] $Plan.product_label;
        provider_label=[string] $Plan.provider_label; schema=$IntentSchema;
        source_identifier_sha256=(Get-MrieUpperSha256 ($Utf8NoBomStrict.GetBytes([string] $Plan.canonical_uri)) $WorkDeadlineMilliseconds)
    }
    $IntentBytes = $Utf8NoBomStrict.GetBytes((ConvertTo-MrieStageACanonicalJsonText $IntentRecord) + "`n")
    $IntentIdentity = Write-MrieCreateOnceRecord $Plan.intent_pending_path $Plan.intent_path $IntentBytes $MaximumTerminalBytes 'SOURCE_INTENT'
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_BODY_TIMER_START_IMMEDIATELY_BEFORE'
    $RequestedHttpDeadline = $Stopwatch.ElapsedMilliseconds + ([int64] $Plan.http_deadline_seconds * 1000L)
    $script:HttpDeadlineMilliseconds = [Math]::Min($WorkDeadlineMilliseconds, $RequestedHttpDeadline)
    $HttpRemaining = $HttpDeadlineMilliseconds - $Stopwatch.ElapsedMilliseconds
    if ($HttpRemaining -le 0L) { throw (New-MrieStageARefusal 'HTTP_BODY_DEADLINE_EXPIRED') }
    $Cancellation.CancelAfter([int] [Math]::Min($HttpRemaining, [int]::MaxValue))
    Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'HTTP_BODY_TIMER_START_IMMEDIATELY_AFTER'
    $Source = $null
    if ($Mode -eq 'INERT_OFFICIAL_DOCUMENT_TEXT_REHEARSAL') {
        $Source = Get-MrieInertSource $Plan $Validated.uri
    }
    else {
        $Source = Get-MrieLiveSource $Plan $Validated.uri
    }
    $ObservedStatusCode = [int64] $Source.status_code
    $ObservedContentLength = [int64] $Source.content_length
    $ObservedContentType = [string] $Source.content_type
    $ObservedContentEncoding = [string] $Source.content_encoding
    $Body = Read-MrieExactEntityBytes $Source ([int] $Plan.read_buffer_bytes)
    $FreshnessFailure = $null
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'FRESHNESS_VALIDATION_IMMEDIATELY_BEFORE' }
    catch { $FreshnessFailure = $_ }
    if ($null -eq $FreshnessFailure) {
        try {
            if ($Mode -eq 'RULE99_PUBLIC_OFFICIAL_DOCUMENT_TEXT_EVIDENCE' -and
                ($RetrievalTime -lt $Validated.not_before -or $RetrievalTime -gt $Validated.not_after)) {
                throw (New-MrieStageARefusal 'FRESHNESS_POLICY_REFUSED')
            }
        }
        catch { $FreshnessFailure = $_ }
    }
    try { Assert-MrieStageADeadline $WorkDeadlineMilliseconds 'FRESHNESS_VALIDATION_IMMEDIATELY_AFTER' }
    catch { if ($null -eq $FreshnessFailure) { $FreshnessFailure = $_ } }
    if ($null -ne $FreshnessFailure) { throw $FreshnessFailure }
    $EvidenceIdentity = Write-MrieCreateOnceRecord $Plan.evidence_pending_path $Plan.evidence_path $Body $MaximumBodyBytes 'RETURNED_TEXT'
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
    Close-MrieStageADisposable $ResponseStream 'RESPONSE_STREAM' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $FixtureStream 'FIXTURE_STREAM' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $Response 'HTTP_RESPONSE' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $Request 'HTTP_REQUEST' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $Client 'HTTP_CLIENT' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $Handler 'HTTP_HANDLER' ([ref] $Failure) $PublicationDeadlineMilliseconds
    Close-MrieStageADisposable $Cancellation 'CANCELLATION_SOURCE' ([ref] $Failure) $PublicationDeadlineMilliseconds
}
}
catch {
    $OuterFailure = $_
    if (-not $script:EmergencyOutcomePublicationArmed) {
        [Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')
        exit 70
    }
    if (-not $script:NormalOutcomePublicationReady) {
        try {
            $EmergencyRefusal = Publish-MrieStageAPrecommonFatalOutcome `
                $Mode $ActionId $Attempt $PlanSha256
            [Console]::Error.Write($EmergencyRefusal)
            exit 2
        }
        catch {
            [Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')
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
    Write-MrieRule213Stage 12
    $OutcomeAttempted = $true
    Write-MrieRule213Stage 20
    $StopwatchVariable = Get-Variable -Name Stopwatch -Scope Script -ErrorAction SilentlyContinue
    if ($null -eq $StopwatchVariable -or $null -eq $StopwatchVariable.Value) {
        $script:Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    }
    Write-MrieRule213Stage 21
    $Status = 'ENTRY_SUCCESS'
    $Refusal = 'NONE'
    if ($null -ne $Failure) { $Status='ENTRY_REFUSED'; $Refusal=Get-MrieStageACode $Failure }
    Write-MrieRule213Stage 22
    $Outcome = New-MrieEntryOutcomeRecord $Status $Refusal $Plan
    Write-MrieRule213Stage 23
    $OutcomeBytes = $Utf8NoBomStrict.GetBytes((ConvertTo-MrieStageACanonicalJsonText $Outcome) + "`n")
    Write-MrieRule213Stage 24
    $OutcomePath = if($Plan.outcome_path -ne ''){[string]$Plan.outcome_path}else{$DerivedOutcomePath}
    Write-MrieRule213Stage 25
    $OutcomePendingPath = if($Plan.outcome_pending_path -ne ''){[string]$Plan.outcome_pending_path}else{$DerivedOutcomePendingPath}
    Write-MrieRule213Stage 13
    [void] (Write-MrieCreateOnceRecord $OutcomePendingPath $OutcomePath $OutcomeBytes $MaximumTerminalBytes 'ENTRY_OUTCOME')
}
catch {
    [Console]::Error.Write('ENTRY_OUTCOME_PUBLICATION_OR_READBACK_FAILED')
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
    [Console]::Error.Write((Get-MrieStageACode $Failure))
    exit 2
}
exit 0
