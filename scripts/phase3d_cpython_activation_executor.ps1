$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

# Inert activation helper library.  The exact public entry point dot-sources this
# file only after both executor identities are pinned.  No top-level action runs.
$script:MrieActivationProjectRoot = "C:\Projects\Market Rotation Intelligence Engine"
$script:MrieActivationPlanSchema = "mrie.phase3d_cpython_activation_plan.v1"
$script:MrieActivationTerminalSchema = "mrie.phase3d_cpython_activation_terminal.v1"
$script:MrieDisposableProofPlanSchema = "mrie.phase3d_cpython_disposable_activation_proof_plan.v1"
$script:MrieDisposableProofTerminalSchema = "mrie.phase3d_cpython_disposable_activation_proof_terminal.v1"
$script:MrieActivationMutationJournalSchema = "mrie.phase3d_cpython_activation_mutation_journal.v1"
$script:MrieActivationRecoveryJournalSchema = "mrie.phase3d_cpython_activation_recovery_journal.v1"
$script:MrieActivationMaximumEvidenceBytes = 67108864
$script:MrieActivationMaximumOuterEvidenceBytes = 4194304
$script:MrieActivationMaximumPathCharacters = 240
$script:MrieActivationRollbackReserveMilliseconds = 180000

function Throw-MrieActivationFault {
    param([Parameter(Mandatory = $true)][string]$Code)
    throw [InvalidOperationException]::new("MRIE_CPYTHON_ACTIVATION_FAULT:" + $Code)
}

function Get-MrieActivationFaultCode {
    param([Parameter(Mandatory = $true)]$ErrorRecord)
    $message = [string]$ErrorRecord.Exception.Message
    $prefix = "MRIE_CPYTHON_ACTIVATION_FAULT:"
    if ($message.StartsWith($prefix, [StringComparison]::Ordinal)) { return $message.Substring($prefix.Length) }
    return "UNCLASSIFIED_FAILURE"
}

function Assert-MrieActivationDeadline {
    param([Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks, [Parameter(Mandatory = $true)][string]$Stage)
    if (
        $DeadlineUtcTicks -le 0 -or
        $null -eq $script:MrieSupplyActiveStopwatch -or
        -not $script:MrieSupplyActiveStopwatch.IsRunning -or
        [int64]$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds -ge $DeadlineUtcTicks
    ) {
        Throw-MrieActivationFault -Code ("DEADLINE_EXPIRED_" + $Stage)
    }
}

function Assert-MrieActivationMutationAdmissionBudget {
    param([Parameter(Mandatory = $true)][string]$Stage)
    Assert-MrieActivationDeadline -DeadlineUtcTicks $script:MrieSupplyWorkDeadlineElapsedMilliseconds -Stage $Stage
    [int64]$remaining = [int64]$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds - [int64]$script:MrieSupplyActiveStopwatch.ElapsedMilliseconds
    if ($remaining -lt [int64]$script:MrieSupplyMutationAdmissionFloorMilliseconds) {
        Throw-MrieActivationFault -Code ("MUTATION_ADMISSION_FLOOR_REFUSED_" + $Stage)
    }
}

function Assert-MrieActivationMutationAdmission {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context, [Parameter(Mandatory = $true)][string]$Stage)
    Assert-MrieActivationMutationAdmissionBudget -Stage $Stage
    if (
        [int64]$Context.mutation_admission_floor_seconds * 1000 -ne $script:MrieSupplyMutationAdmissionFloorMilliseconds -or
        [int64]$Context.recovery_finalization_deadline_seconds * 1000 -ne $script:MrieSupplyRecoveryDeadlineElapsedMilliseconds
    ) { Throw-MrieActivationFault -Code "MUTATION_ADMISSION_CONTEXT_DRIFT" }
}

function Get-MrieActivationPostMutationVerificationDeadlineElapsedMilliseconds {
    [int64]$deadline = [int64]$script:MrieSupplyRecoveryDeadlineElapsedMilliseconds - [int64]$script:MrieActivationRollbackReserveMilliseconds
    if ($deadline -le [int64]$script:MrieSupplyWorkDeadlineElapsedMilliseconds) {
        Throw-MrieActivationFault -Code "POST_MUTATION_VERIFICATION_DEADLINE_INVALID"
    }
    return $deadline
}

function ConvertTo-MrieCanonicalJsonBytes {
    param([Parameter(Mandatory = $true)]$Value, [Parameter(Mandatory = $true)][int]$MaximumBytes)
    # Shared codec contract: UTF8Encoding, InvariantCulture, sorted Ordinal keys,
    # duplicate key refusal, allow_nan=false, and exactly one final LF.
    return ConvertTo-MrieSupplyCanonicalJsonBytes -Value $Value -MaximumBytes $MaximumBytes
}

function Assert-MrieActivationExactKeys {
    param([System.Collections.IDictionary]$Record, [string[]]$Expected, [string]$Code)
    if ($Record.Count -ne $Expected.Count) { Throw-MrieActivationFault -Code $Code }
    foreach ($key in $Expected) { if (-not $Record.Contains($key)) { Throw-MrieActivationFault -Code $Code } }
    foreach ($key in $Record.Keys) {
        if ($key -isnot [string] -or [string]$key -cnotin $Expected) { Throw-MrieActivationFault -Code $Code }
    }
}

function ConvertFrom-MrieActivationTickText {
    param([Parameter(Mandatory = $true)][string]$Value)
    if ($Value -cnotmatch '^(?:0|[1-9][0-9]{0,18})$') { Throw-MrieActivationFault -Code "UTC_TICK_TEXT_INVALID" }
    [int64]$ticks = 0
    if (-not [int64]::TryParse($Value, [Globalization.NumberStyles]::None, [Globalization.CultureInfo]::InvariantCulture, [ref]$ticks)) {
        Throw-MrieActivationFault -Code "UTC_TICK_TEXT_OUT_OF_RANGE"
    }
    if ($ticks -lt [DateTime]::MinValue.Ticks -or $ticks -gt [DateTime]::MaxValue.Ticks) {
        Throw-MrieActivationFault -Code "UTC_TICK_TEXT_OUTSIDE_DATETIME_RANGE"
    }
    return $ticks
}

function Get-MrieNormalActivationPlanKeys {
    return @(
        'accepted_candidate_acceptance_path','accepted_candidate_acceptance_sha256',
        'accepted_candidate_action_id','accepted_candidate_activation_executor_sha256',
        'accepted_candidate_attempt_count','accepted_candidate_bootstrap_terminal_path',
        'accepted_candidate_bootstrap_terminal_sha256','accepted_candidate_content_sha256',
        'accepted_candidate_entrypoint_sha256','accepted_candidate_plan_sha256',
        'accepted_candidate_status','accepted_candidate_supply_executor_sha256',
        'accepted_candidate_supply_terminal_path','accepted_candidate_supply_terminal_sha256',
        'accepted_candidate_transport_source_sha256','accepted_candidate_transport_terminal_path',
        'accepted_candidate_transport_terminal_sha256','accepted_provenance_sha256','action_id',
        'activation_operation','attempt_count','candidate_base_container',
        'expected_pyvenv_cfg_before_sha256','mode','replacement_pyvenv_cfg_sha256','schema_version'
    )
}

function Get-MrieRecoveryActivationPlanKeys {
    return @(
        'action_id','activation_operation','attempt_count','mode','recovery_chain_depth',
        'recovery_expected_candidate_content_sha256','recovery_expected_original_pyvenv_cfg_sha256',
        'recovery_expected_outcome','recovery_origin_action_id',
        'recovery_origin_activation_executor_sha256','recovery_origin_attempt_count',
        'recovery_origin_entrypoint_sha256','recovery_origin_journal_path',
        'recovery_origin_journal_sha256','recovery_origin_plan_path','recovery_origin_plan_sha256',
        'recovery_origin_supply_executor_sha256','recovery_origin_transport_source_sha256',
        'recovery_origin_terminal_byte_count','recovery_origin_terminal_disposition',
        'recovery_origin_terminal_path','recovery_origin_terminal_sha256_or_none',
        'recovery_predecessor_action_id','recovery_predecessor_attempt_count',
        'recovery_predecessor_evidence_kind','recovery_predecessor_evidence_path',
        'recovery_predecessor_evidence_sha256','recovery_predecessor_terminal_byte_count',
        'recovery_predecessor_terminal_disposition','recovery_predecessor_terminal_path',
        'recovery_predecessor_terminal_sha256_or_none','recovery_retained_candidate_path',
        'recovery_retained_candidate_sha256','schema_version'
    )
}

function Assert-MrieExactIdentity {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieSupplySha256Text -Value $ExpectedSha256 -Code "ACTIVATION_EXPECTED_SHA256_INVALID"
    if (-not [IO.File]::Exists($LiteralPath)) { Throw-MrieActivationFault -Code "EXACT_IDENTITY_FILE_ABSENT" }
    Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $LiteralPath
    $attributes = [IO.File]::GetAttributes($LiteralPath)
    if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { Throw-MrieActivationFault -Code "EXACT_IDENTITY_REPARSE_REFUSED" }
    $info = [IO.FileInfo]::new($LiteralPath)
    if ($info.Length -lt 0 -or $info.Length -gt $MaximumBytes) { Throw-MrieActivationFault -Code "EXACT_IDENTITY_SIZE_REFUSED" }
    $observed = Get-MrieSupplyFileSha256 -LiteralPath $LiteralPath -MaximumBytes $MaximumBytes -DeadlineUtcTicks $DeadlineUtcTicks
    if ($observed -cne $ExpectedSha256) { Throw-MrieActivationFault -Code "EXACT_IDENTITY_DRIFT" }
    return [ordered]@{
        byte_count = [int64]$info.Length
        FileId = "NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING"
        last_write_utc_ticks = ([int64]$info.LastWriteTimeUtc.Ticks).ToString([Globalization.CultureInfo]::InvariantCulture)
        sha256 = $observed
        VolumeSerialNumber = "NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING"
    }
}

function Get-MrieActivationRestorableFileMetadata {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $LiteralPath
    $sha256 = Get-MrieSupplyFileSha256 -LiteralPath $LiteralPath -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $info = [IO.FileInfo]::new($LiteralPath)
    $refused = [IO.FileAttributes]::Encrypted -bor [IO.FileAttributes]::Compressed -bor
        [IO.FileAttributes]::SparseFile -bor [IO.FileAttributes]::ReparsePoint -bor [IO.FileAttributes]::Device
    if (($info.Attributes -band $refused) -ne 0) {
        Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_ATTRIBUTE_REFUSED"
    }
    $item = Get-Item -LiteralPath $LiteralPath -Force -ErrorAction Stop
    $linkType = $item.PSObject.Properties['LinkType']
    if ($null -eq $linkType) { Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_LINKTYPE_UNAVAILABLE" }
    if (-not [string]::IsNullOrEmpty([string]$linkType.Value)) { Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_LINK_REFUSED" }
    $streams = @(Get-Item -LiteralPath $LiteralPath -Stream * -Force -ErrorAction Stop)
    if ($streams.Count -ne 1 -or [string]$streams[0].Stream -cne ':$DATA') {
        Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_ALTERNATE_DATA_STREAM_REFUSED"
    }
    $security = [IO.File]::GetAccessControl($LiteralPath)
    $sddl = $security.GetSecurityDescriptorSddlForm([Security.AccessControl.AccessControlSections]::All)
    if ([string]::IsNullOrEmpty($sddl) -or $sddl.Length -gt 65536) {
        Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_SDDL_REFUSED"
    }
    return [ordered]@{
        alternate_data_streams = @([ordered]@{ length = [int64]$streams[0].Length; stream = ':$DATA' })
        attributes = [int64]$info.Attributes
        creation_time_utc_ticks = ([int64]$info.CreationTimeUtc.Ticks).ToString([Globalization.CultureInfo]::InvariantCulture)
        ea_assurance = 'UNPROVABLE_WITHIN_ACCEPTED_NO_NATIVE_BOUNDARY__ACTIVATION_REFUSED'
        last_access_time_utc_ticks = ([int64]$info.LastAccessTimeUtc.Ticks).ToString([Globalization.CultureInfo]::InvariantCulture)
        last_write_time_utc_ticks = ([int64]$info.LastWriteTimeUtc.Ticks).ToString([Globalization.CultureInfo]::InvariantCulture)
        length = [int64]$info.Length
        link_type = ''
        object_id_assurance = 'UNPROVABLE_WITHIN_ACCEPTED_NO_NATIVE_BOUNDARY__ACTIVATION_REFUSED'
        security_descriptor_sddl = $sddl
        sha256 = $sha256
        short_name_assurance = 'UNPROVABLE_WITHIN_ACCEPTED_NO_NATIVE_BOUNDARY__ACTIVATION_REFUSED'
    }
}

function Assert-MrieActivationRestorableMetadataCompleteness {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Metadata)
    if (
        $Metadata.ea_assurance -cne 'PROVED_ABSENT' -or
        $Metadata.object_id_assurance -cne 'PROVED_ABSENT' -or
        $Metadata.short_name_assurance -cne 'PROVED_ABSENT'
    ) { Throw-MrieActivationFault -Code 'RESTORABLE_METADATA_NATIVE_ONLY_FIELDS_UNPROVABLE__ACTIVATION_REFUSED' }
}

function Assert-MrieActivationDirectFileIdentityCompleteness {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Identity)
    if (
        $Identity.FileId -ceq 'NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING' -or
        $Identity.VolumeSerialNumber -ceq 'NOT_AVAILABLE_WITHOUT_PROHIBITED_DYNAMIC_NATIVE_BINDING'
    ) { Throw-MrieActivationFault -Code 'DIRECT_FILE_IDENTITY_UNPROVABLE_WITHIN_NO_NATIVE_BOUNDARY__ACTIVATION_REFUSED' }
}

function Set-MrieActivationRestorableFileMetadata {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Metadata,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RESTORABLE_METADATA_REAPPLY"
    Assert-MrieActivationRestorableMetadataCompleteness -Metadata $Metadata
    Assert-MrieSupplyDirectRegularSingleLink -LiteralPath $LiteralPath
    if (
        $Metadata.link_type -cne '' -or
        $Metadata.alternate_data_streams -isnot [Collections.IList] -or
        $Metadata.alternate_data_streams.Count -ne 1 -or
        $Metadata.alternate_data_streams[0].stream -cne ':$DATA' -or
        [int64]$Metadata.alternate_data_streams[0].length -ne [int64]$Metadata.length
    ) { Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_CONTRACT_INVALID" }
    [IO.File]::SetCreationTimeUtc($LiteralPath, [DateTime]::new((ConvertFrom-MrieActivationTickText -Value ([string]$Metadata.creation_time_utc_ticks)), [DateTimeKind]::Utc))
    [IO.File]::SetLastAccessTimeUtc($LiteralPath, [DateTime]::new((ConvertFrom-MrieActivationTickText -Value ([string]$Metadata.last_access_time_utc_ticks)), [DateTimeKind]::Utc))
    [IO.File]::SetLastWriteTimeUtc($LiteralPath, [DateTime]::new((ConvertFrom-MrieActivationTickText -Value ([string]$Metadata.last_write_time_utc_ticks)), [DateTimeKind]::Utc))
    $security = [Security.AccessControl.FileSecurity]::new()
    $security.SetSecurityDescriptorSddlForm([string]$Metadata.security_descriptor_sddl)
    [IO.File]::SetAccessControl($LiteralPath, $security)
    [IO.File]::SetAttributes($LiteralPath, [IO.FileAttributes][int64]$Metadata.attributes)
    $after = Get-MrieActivationRestorableFileMetadata -LiteralPath $LiteralPath -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieActivationRestorableMetadataEqual -Before $Metadata -After $after
    return $after
}

function Assert-MrieActivationRestorableMetadataEqual {
    param([System.Collections.IDictionary]$Before, [System.Collections.IDictionary]$After)
    $beforeBytes = ConvertTo-MrieCanonicalJsonBytes -Value $Before -MaximumBytes 1048576
    $afterBytes = ConvertTo-MrieCanonicalJsonBytes -Value $After -MaximumBytes 1048576
    if ((Get-MrieSupplySha256 -Bytes $beforeBytes) -cne (Get-MrieSupplySha256 -Bytes $afterBytes)) {
        Throw-MrieActivationFault -Code "PYVENV_RESTORABLE_METADATA_MISMATCH"
    }
}

function Get-MrieActivationCandidateBinding {
    param([string]$ProjectRoot, [string]$BaseContainer, [int64]$DeadlineUtcTicks)
    $runtimeRoot = [IO.Path]::Combine($BaseContainer, 'cpython-3.12.10-amd64')
    $children = [Collections.Generic.List[string]]::new()
    foreach ($child in [IO.Directory]::EnumerateFileSystemEntries($BaseContainer)) {
        $children.Add((Get-MrieCanonicalPath -LiteralPath $child))
        if ($children.Count -gt 1) { Throw-MrieActivationFault -Code "BASE_CONTAINER_NOT_EXACT_SOLE_CHILD_TOPOLOGY" }
    }
    if (
        $children.Count -ne 1 -or
        -not [string]::Equals($children[0], $runtimeRoot, [StringComparison]::OrdinalIgnoreCase) -or
        -not [IO.Directory]::Exists($runtimeRoot)
    ) { Throw-MrieActivationFault -Code "BASE_CONTAINER_NOT_EXACT_SOLE_RUNTIME_CHILD" }
    Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $runtimeRoot
    $inventory = Get-MrieSupplyTreeInventory -ProjectRoot $ProjectRoot -InventoryRoot $BaseContainer -DeadlineUtcTicks $DeadlineUtcTicks
    $binding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $inventory.record
    return [ordered]@{
        content_sha256 = [string]$binding.sha256
        inventory = $inventory.record
        runtime_root = $runtimeRoot
    }
}

function Write-MrieActivationCreateOnceFile {
    param([string]$ProjectRoot, [string]$LiteralPath, [byte[]]$Bytes)
    if ($Bytes.Length -gt $script:MrieActivationMaximumEvidenceBytes) { Throw-MrieActivationFault -Code "ACTIVATION_FILE_SIZE_LIMIT" }
    Write-MrieSupplyCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $LiteralPath -Bytes $Bytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
}

function Write-MrieActivationTerminal {
    param(
        [string]$ProjectRoot,
        [string]$TerminalPath,
        [System.Collections.IDictionary]$Record,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [ValidateSet('NONE','BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION','AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK')]
        [string]$SyntheticFailureStage = 'NONE'
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACTIVATION_TERMINAL_BEFORE_CONSTRUCTION'
    if ($SyntheticFailureStage -ceq 'BEFORE_TERMINAL_CONSTRUCTION') {
        Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_BEFORE_TERMINAL_CONSTRUCTION'
    }
    $canonical = ConvertTo-MrieCanonicalJsonBytes -Value $Record -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACTIVATION_TERMINAL_BEFORE_PUBLICATION'
    if ($SyntheticFailureStage -ceq 'BEFORE_TERMINAL_PUBLICATION') {
        Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_BEFORE_TERMINAL_PUBLICATION'
    }
    Write-MrieActivationCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $TerminalPath -Bytes $canonical
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACTIVATION_TERMINAL_AFTER_PUBLICATION'
    if ($SyntheticFailureStage -ceq 'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK') {
        Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK'
    }
    $readbackInfo = [IO.FileInfo]::new($TerminalPath)
    if (-not $readbackInfo.Exists -or $readbackInfo.Length -ne $canonical.Length -or $readbackInfo.Length -gt $script:MrieActivationMaximumEvidenceBytes) {
        Throw-MrieActivationFault -Code "ACTIVATION_TERMINAL_READBACK_PRE_SIZE_MISMATCH"
    }
    $readback = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACTIVATION_TERMINAL_FINAL_READBACK"
    $sha256 = Get-MrieSupplySha256 -Bytes $readback
    if ($readback.Length -ne $canonical.Length -or $sha256 -cne (Get-MrieSupplySha256 -Bytes $canonical)) {
        Throw-MrieActivationFault -Code "ACTIVATION_TERMINAL_FINAL_READBACK_UNCERTAIN"
    }
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'ACTIVATION_TERMINAL_AFTER_FINAL_READBACK'
    if ($SyntheticFailureStage -ceq 'AFTER_TERMINAL_FINAL_READBACK') {
        Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_AFTER_TERMINAL_FINAL_READBACK'
    }
    return [ordered]@{ terminal_byte_count = [int64]$readback.Length; terminal_path = $TerminalPath; terminal_sha256 = $sha256 }
}

function Write-MrieActivationEvidenceRecord {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Record,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "EVIDENCE_RECORD_BEFORE_PUBLICATION"
    $canonical = ConvertTo-MrieCanonicalJsonBytes -Value $Record -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    Write-MrieActivationCreateOnceFile -ProjectRoot $ProjectRoot -LiteralPath $LiteralPath -Bytes $canonical
    $readback = Read-MrieSupplyBoundedFileBytes -LiteralPath $LiteralPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "EVIDENCE_RECORD_FINAL_READBACK"
    $sha256 = Get-MrieSupplySha256 -Bytes $readback
    if ($readback.Length -ne $canonical.Length -or $sha256 -cne (Get-MrieSupplySha256 -Bytes $canonical)) {
        Throw-MrieActivationFault -Code "EVIDENCE_RECORD_FINAL_READBACK_UNCERTAIN"
    }
    return [ordered]@{
        byte_count = [int64]$readback.Length
        path = $LiteralPath
        sha256 = $sha256
    }
}

function Read-MrieActivationExactRecord {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [Parameter(Mandatory = $true)][string]$Stage
    )
    $identity = Assert-MrieExactIdentity -LiteralPath $LiteralPath -ExpectedSha256 $ExpectedSha256 -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks
    $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $LiteralPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage $Stage
    $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    if ($record -isnot [Collections.IDictionary]) { Throw-MrieActivationFault -Code ($Stage + "_NOT_OBJECT") }
    return [ordered]@{ identity = $identity; record = $record }
}

function Get-MrieActivationDurableCommitResult {
    param(
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [string]$PostCommitFault
    )
    if (-not [IO.File]::Exists($TerminalPath)) { return $null }
    try {
        $info = [IO.FileInfo]::new($TerminalPath)
        if ($info.Length -le 0 -or $info.Length -gt $script:MrieActivationMaximumEvidenceBytes) { return $null }
        $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage "ACTIVATION_COMMIT_TERMINAL_READBACK"
        if ($bytes.Length -ne $info.Length) { return $null }
        $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
        if (
            $record -isnot [Collections.IDictionary] -or
            $record.schema_version -cne $script:MrieActivationTerminalSchema -or
            $record.status -cne 'CANONICAL_ACTIVATION_CANDIDATE' -or
            $record.mode -cne 'CANONICAL_ACTIVATION' -or
            $record.activation_operation -cne 'NORMAL_ACTIVATION' -or
            $record.action_id -cne $Context.action_id -or
            [int64]$record.attempt_count -ne [int64]$Context.attempt_count -or
            $record.durable_activation_commit -isnot [bool] -or
            $record.durable_recovery_rollback -isnot [bool] -or
            $record.durable_activation_commit -ne $true -or
            $record.durable_recovery_rollback -ne $false -or
            -not (Test-MrieSupplyExactInteger -Value $record.canonical_delta_count) -or
            [int64]$record.canonical_delta_count -ne 2 -or
            $record.candidate_runtime_execution -cne 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
        ) { return $null }
        return [ordered]@{
            durable_activation_commit = $true
            durable_recovery_rollback = $false
            postcommit_fault = $PostCommitFault
            status = 'CANONICAL_ACTIVATION_CANDIDATE'
            terminal_byte_count = [int64]$bytes.Length
            terminal_path = $TerminalPath
            terminal_sha256 = Get-MrieSupplySha256 -Bytes $bytes
        }
    }
    catch { return $null }
}

function Get-MrieActivationDurableRecoveryResult {
    param(
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [string]$PostCommitFault
    )
    if (-not [IO.File]::Exists($TerminalPath)) { return $null }
    try {
        $info = [IO.FileInfo]::new($TerminalPath)
        if ($info.Length -le 0 -or $info.Length -gt $script:MrieActivationMaximumEvidenceBytes) { return $null }
        $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds) -Stage "ACTIVATION_RECOVERY_COMMIT_TERMINAL_READBACK"
        if ($bytes.Length -ne $info.Length) { return $null }
        $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
        if (
            $record -isnot [Collections.IDictionary] -or
            $record.schema_version -cne $script:MrieActivationTerminalSchema -or
            $record.status -cne 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE' -or
            $record.mode -cne 'CANONICAL_ACTIVATION' -or
            $record.activation_operation -cne 'RECOVERY_ONLY_RECONCILIATION' -or
            $record.action_id -cne $Context.action_id -or
            [int64]$record.attempt_count -ne [int64]$Context.attempt_count -or
            $record.durable_activation_commit -isnot [bool] -or
            $record.durable_recovery_rollback -isnot [bool] -or
            $record.durable_activation_commit -ne $false -or
            $record.durable_recovery_rollback -ne $true -or
            [int64]$record.canonical_delta_count -ne 0 -or
            $record.candidate_runtime_execution -cne 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
        ) { return $null }
        return [ordered]@{
            durable_activation_commit = $false
            durable_recovery_rollback = $true
            postcommit_fault = $PostCommitFault
            status = 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE'
            terminal_byte_count = [int64]$bytes.Length
            terminal_path = $TerminalPath
            terminal_sha256 = Get-MrieSupplySha256 -Bytes $bytes
        }
    }
    catch { return $null }
}

function Publish-MrieActivationFailureTerminalPreservingPrimary {
    param([string]$ProjectRoot, [string]$TerminalPath, [System.Collections.IDictionary]$Record)
    try {
        if (-not [IO.File]::Exists($TerminalPath)) {
            $null = Write-MrieActivationTerminal -ProjectRoot $ProjectRoot -TerminalPath $TerminalPath -Record $Record -DeadlineUtcTicks (Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds)
        }
        return $null
    }
    catch { return [string]$_.Exception.Message }
}

function Move-MrieActivationStaleTerminalToQuarantine {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][string]$QuarantinePath,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [ValidateSet('NONE','BEFORE_STALE_TERMINAL_MOVE','AFTER_STALE_TERMINAL_MOVE')]
        [string]$SyntheticFailureStage = 'NONE'
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'STALE_TERMINAL_QUARANTINE_START'
    foreach ($path in @($TerminalPath,$QuarantinePath)) { Assert-MrieExactProjectDescendant -ProjectRoot $ProjectRoot -LiteralPath $path }
    Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $TerminalPath
    if ([IO.File]::Exists($QuarantinePath) -or [IO.Directory]::Exists($QuarantinePath)) {
        Throw-MrieActivationFault -Code 'STALE_UNCOMMITTED_TERMINAL_QUARANTINE_COLLISION'
    }
    $before = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'STALE_TERMINAL_BEFORE_QUARANTINE_READ'
    $beforeSha256 = Get-MrieSupplySha256 -Bytes $before
    if ($SyntheticFailureStage -ceq 'BEFORE_STALE_TERMINAL_MOVE') { Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_BEFORE_STALE_TERMINAL_MOVE' }
    [IO.File]::Move($TerminalPath, $QuarantinePath)
    if ($SyntheticFailureStage -ceq 'AFTER_STALE_TERMINAL_MOVE') { Throw-MrieActivationFault -Code 'CONTROLLED_DISPOSABLE_FAILURE_AFTER_STALE_TERMINAL_MOVE' }
    $after = Read-MrieSupplyBoundedFileBytes -LiteralPath $QuarantinePath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'STALE_TERMINAL_AFTER_QUARANTINE_READ'
    if ($after.Length -ne $before.Length -or (Get-MrieSupplySha256 -Bytes $after) -cne $beforeSha256) {
        Throw-MrieActivationFault -Code 'STALE_TERMINAL_QUARANTINE_READBACK_DRIFT'
    }
    return [ordered]@{
        byte_count = [int64]$after.Length
        disposition = 'QUARANTINED_UNCOMMITTED_TERMINAL__NOT_A_PASS'
        original_path = $TerminalPath
        quarantine_path = $QuarantinePath
        sha256 = $beforeSha256
    }
}

function Add-MrieActivationAssuranceFields {
    param([Parameter(Mandatory = $true)][System.Collections.Specialized.OrderedDictionary]$Record)
    $fields = Get-MrieSupplyReducedAssurance
    foreach ($key in $fields.Keys) {
        if ($Record.Contains($key)) { Throw-MrieActivationFault -Code "ACTIVATION_ASSURANCE_FIELD_COLLISION" }
        $Record.Add([string]$key, $fields[$key])
    }
}

function Get-MrieReplacementPyvenvConfigBytes {
    $runtimeRoot = [IO.Path]::Combine($script:MrieActivationProjectRoot, '.venv', '_base', 'cpython-3.12.10-amd64')
    $runtimeExecutable = [IO.Path]::Combine($runtimeRoot, 'python.exe')
    $text = "home = ${runtimeRoot}`ninclude-system-site-packages = false`nversion = 3.12.10`nexecutable = ${runtimeExecutable}`n"
    return ,[Text.UTF8Encoding]::new($false, $true).GetBytes($text)
}

function Publish-MrieCpythonBaseCreateOnce {
    param([string]$CandidateBaseContainer, [string]$CanonicalBaseContainer)
    # Canonical delta 1: atomic create-once directory publication on one volume.
    if ([IO.Directory]::Exists($CanonicalBaseContainer) -or [IO.File]::Exists($CanonicalBaseContainer)) {
        Throw-MrieActivationFault -Code "CANONICAL_BASE_ALREADY_EXISTS"
    }
    [IO.Directory]::Move($CandidateBaseContainer, $CanonicalBaseContainer)
}

function Replace-MriePyvenvConfigAtomic {
    param([string]$ReplacementPath, [string]$CanonicalPath, [string]$BackupPath)
    # Canonical delta 2: atomic replacement with a preserved before-image.
    if ([IO.File]::Exists($BackupPath) -or [IO.Directory]::Exists($BackupPath)) {
        Throw-MrieActivationFault -Code "PYVENV_BACKUP_COLLISION"
    }
    [IO.File]::Replace($ReplacementPath, $CanonicalPath, $BackupPath, $true)
}

function Restore-MriePyvenvConfigFromBeforeImage {
    param(
        [string]$BackupPath,
        [string]$CanonicalPath,
        [string]$QuarantinePath,
        [System.Collections.IDictionary]$RestorableMetadata,
        [int64]$DeadlineUtcTicks
    )
    if ([IO.File]::Exists($QuarantinePath) -or [IO.Directory]::Exists($QuarantinePath)) {
        Throw-MrieActivationFault -Code "PYVENV_QUARANTINE_COLLISION"
    }
    [IO.File]::Replace($BackupPath, $CanonicalPath, $QuarantinePath, $true)
    return Set-MrieActivationRestorableFileMetadata -LiteralPath $CanonicalPath -Metadata $RestorableMetadata -DeadlineUtcTicks $DeadlineUtcTicks
}

function Get-MrieActivationProtectedVenvIdentity {
    param([string]$ProjectRoot, [string]$VenvRoot, [int64]$DeadlineUtcTicks)
    $launcherPath = [IO.Path]::Combine($VenvRoot, 'Scripts', 'python.exe')
    $dependencySite = [IO.Path]::Combine($VenvRoot, 'Lib', 'site-packages')
    Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $launcherPath
    Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $dependencySite
    $launcher = Get-MrieSupplyFileRecord -LiteralPath $launcherPath -MaximumBytes 16777216 -DeadlineUtcTicks $DeadlineUtcTicks -LinkAssurance 'UNCHANGED_CANONICAL_LAUNCHER'
    $dependencyInventory = Get-MrieSupplyTreeInventory -ProjectRoot $ProjectRoot -InventoryRoot $dependencySite -DeadlineUtcTicks $DeadlineUtcTicks -MaximumRegularFiles $script:MrieSupplyMaximumDependencyRegularFiles -MaximumDirectories $script:MrieSupplyMaximumDependencyDirectories
    $dependencyBinding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $dependencyInventory.record
    $protectedInventory = Get-MrieSupplyTreeInventory -ProjectRoot $ProjectRoot -InventoryRoot $VenvRoot -DeadlineUtcTicks $DeadlineUtcTicks -MaximumRegularFiles $script:MrieSupplyMaximumDependencyRegularFiles -MaximumDirectories $script:MrieSupplyMaximumDependencyDirectories -ExcludedTopLevelNames @('_base','pyvenv.cfg')
    $protectedBinding = Get-MrieSupplyInventoryContentBinding -InventoryRecord $protectedInventory.record
    return [ordered]@{
        dependency_site_content_sha256 = [string]$dependencyBinding.sha256
        dependency_site_inventory_sha256 = [string]$dependencyInventory.sha256
        dependency_site_path = $dependencySite
        launcher_byte_count = [int64]$launcher.byte_count
        launcher_path = $launcherPath
        launcher_sha256 = [string]$launcher.sha256
        protected_projection_content_sha256 = [string]$protectedBinding.sha256
        protected_projection_inventory = $protectedInventory.record
        protected_projection_inventory_sha256 = [string]$protectedInventory.sha256
    }
}

function Assert-MrieActivationProtectedVenvIdentityUnchanged {
    param([System.Collections.IDictionary]$Before, [System.Collections.IDictionary]$After)
    foreach ($key in @('dependency_site_content_sha256','dependency_site_inventory_sha256','dependency_site_path','launcher_byte_count','launcher_path','launcher_sha256','protected_projection_content_sha256','protected_projection_inventory_sha256')) {
        if ([string]$Before[$key] -cne [string]$After[$key]) { Throw-MrieActivationFault -Code "LAUNCHER_OR_DEPENDENCY_SITE_IDENTITY_CHANGED" }
    }
}

function Get-MrieActivationMutationState {
    param([System.Collections.IDictionary]$Preflight, [string]$CandidateBase, [string]$ReplacementPath, [string]$BackupPath, [int64]$DeadlineUtcTicks, [switch]$BestEffort)
    $canonicalBaseExists = [IO.Directory]::Exists([string]$Preflight.canonical_base_container)
    $candidateBaseExists = [IO.Directory]::Exists($CandidateBase)
    $backupExists = [IO.File]::Exists($BackupPath)
    $replacementExists = [IO.File]::Exists($ReplacementPath)
    $configHash = $null
    $configHashStatus = 'ABSENT'
    if ([IO.File]::Exists([string]$Preflight.canonical_pyvenv_cfg)) {
        try {
            $configHash = Get-MrieSupplyFileSha256 -LiteralPath ([string]$Preflight.canonical_pyvenv_cfg) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
            $configHashStatus = 'MEASURED'
        }
        catch {
            if (-not $BestEffort) { throw }
            $configHashStatus = 'MEASUREMENT_UNCERTAIN:' + (Get-MrieActivationFaultCode -ErrorRecord $_)
        }
    }
    return [ordered]@{
        backup_exists = $backupExists
        candidate_base_exists = $candidateBaseExists
        canonical_base_exists = $canonicalBaseExists
        canonical_config_sha256 = $configHash
        canonical_config_sha256_status = $configHashStatus
        replacement_exists = $replacementExists
    }
}

function Assert-MrieActivationImmediatePreMutationRecheck {
    param(
        [System.Collections.IDictionary]$Plan,
        [System.Collections.IDictionary]$Context,
        [System.Collections.IDictionary]$AcceptedCandidate,
        [System.Collections.IDictionary]$EarlierPreflight,
        [int64]$DeadlineUtcTicks
    )
    $freshAccepted = Assert-MrieAcceptedPreactivationCandidate -Plan $Plan -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
    $fresh = Assert-MrieActivationPreflight -Plan $Plan -Context $Context -AcceptedCandidate $freshAccepted -DeadlineUtcTicks $DeadlineUtcTicks
    if (
        $freshAccepted.binding.content_sha256 -cne $AcceptedCandidate.binding.content_sha256 -or
        $freshAccepted.supply_terminal_identity.sha256 -cne $AcceptedCandidate.supply_terminal_identity.sha256 -or
        $fresh.before_identity.sha256 -cne $EarlierPreflight.before_identity.sha256 -or
        (Get-MrieSupplySha256 -Bytes (ConvertTo-MrieCanonicalJsonBytes -Value $fresh.before_restorable_metadata -MaximumBytes 1048576)) -cne
            (Get-MrieSupplySha256 -Bytes (ConvertTo-MrieCanonicalJsonBytes -Value $EarlierPreflight.before_restorable_metadata -MaximumBytes 1048576)) -or
        (Get-MrieSupplySha256 -Bytes ([byte[]]$fresh.replacement_bytes)) -cne (Get-MrieSupplySha256 -Bytes ([byte[]]$EarlierPreflight.replacement_bytes))
    ) { Throw-MrieActivationFault -Code "IMMEDIATE_PRE_MUTATION_DRIFT_REFUSAL" }
    return [ordered]@{ accepted_candidate = $freshAccepted; preflight = $fresh }
}

function Assert-MrieActivationSyntheticImmediatePreMutationRecheck {
    param(
        [System.Collections.IDictionary]$AcceptedCandidate,
        [System.Collections.IDictionary]$EarlierPreflight,
        [System.Collections.IDictionary]$Context,
        [int64]$DeadlineUtcTicks
    )
    $binding = Get-MrieActivationCandidateBinding -ProjectRoot ([string]$Context.project_root) -BaseContainer ([string]$AcceptedCandidate.candidate_base_container) -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeIdentity = Assert-MrieExactIdentity -LiteralPath ([string]$EarlierPreflight.canonical_pyvenv_cfg) -ExpectedSha256 ([string]$EarlierPreflight.before_identity.sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath ([string]$EarlierPreflight.canonical_pyvenv_cfg) -DeadlineUtcTicks $DeadlineUtcTicks
    $protected = Get-MrieActivationProtectedVenvIdentity -ProjectRoot ([string]$Context.project_root) -VenvRoot ([string]$Context.canonical_venv_root) -DeadlineUtcTicks $DeadlineUtcTicks
    if (
        $binding.content_sha256 -cne $AcceptedCandidate.binding.content_sha256 -or
        (Get-MrieSupplySha256 -Bytes (ConvertTo-MrieCanonicalJsonBytes -Value $beforeMetadata -MaximumBytes 1048576)) -cne
            (Get-MrieSupplySha256 -Bytes (ConvertTo-MrieCanonicalJsonBytes -Value $EarlierPreflight.before_restorable_metadata -MaximumBytes 1048576)) -or
        $protected.protected_projection_inventory_sha256 -cne $EarlierPreflight.protected_venv_identity.protected_projection_inventory_sha256
    ) { Throw-MrieActivationFault -Code 'SYNTHETIC_IMMEDIATE_PRE_MUTATION_DRIFT_REFUSAL' }
    $freshPreflight = [ordered]@{
        before_identity = $beforeIdentity
        before_restorable_metadata = $beforeMetadata
        canonical_base_container = [string]$EarlierPreflight.canonical_base_container
        canonical_pyvenv_cfg = [string]$EarlierPreflight.canonical_pyvenv_cfg
        protected_venv_identity = $protected
        replacement_bytes = [byte[]]$EarlierPreflight.replacement_bytes
    }
    $freshAccepted = [ordered]@{
        acceptance_identity = $AcceptedCandidate.acceptance_identity
        binding = $binding
        bootstrap_terminal_identity = $AcceptedCandidate.bootstrap_terminal_identity
        candidate_base_container = [string]$AcceptedCandidate.candidate_base_container
        supply_terminal_identity = $AcceptedCandidate.supply_terminal_identity
        transport_terminal_identity = $AcceptedCandidate.transport_terminal_identity
    }
    return [ordered]@{ accepted_candidate = $freshAccepted; preflight = $freshPreflight }
}

function Assert-MrieAcceptedPreactivationCandidate {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationExactKeys -Record $Plan -Expected (Get-MrieNormalActivationPlanKeys) -Code "ACTIVATION_PLAN_KEYS_INVALID"
    if (
        $Plan.schema_version -cne $script:MrieActivationPlanSchema -or
        $Plan.mode -cne 'CANONICAL_ACTIVATION' -or
        $Plan.activation_operation -cne 'NORMAL_ACTIVATION' -or
        $Plan.action_id -cne $Context.action_id -or
        $Plan.accepted_candidate_status -cne 'ACCEPTED_PREACTIVATION_CANDIDATE'
    ) { Throw-MrieActivationFault -Code "ACCEPTED_PREACTIVATION_BINDING_INVALID" }
    Assert-MrieExactInteger -Value $Plan.attempt_count
    if ([int64]$Plan.attempt_count -ne [int64]$Context.attempt_count) { Throw-MrieActivationFault -Code "ACTIVATION_ATTEMPT_MISMATCH" }
    foreach ($hashKey in @(
        'accepted_candidate_acceptance_sha256','accepted_candidate_activation_executor_sha256',
        'accepted_candidate_bootstrap_terminal_sha256','accepted_candidate_content_sha256',
        'accepted_candidate_entrypoint_sha256','accepted_candidate_plan_sha256',
        'accepted_candidate_supply_executor_sha256','accepted_candidate_supply_terminal_sha256',
        'accepted_candidate_transport_source_sha256',
        'accepted_candidate_transport_terminal_sha256','accepted_provenance_sha256',
        'expected_pyvenv_cfg_before_sha256','replacement_pyvenv_cfg_sha256'
    )) { Assert-MrieSupplySha256Text -Value $Plan[$hashKey] -Code "ACTIVATION_HASH_BINDING_INVALID" }
    if (
        $Plan.accepted_candidate_supply_executor_sha256 -cne $Context.supply_executor_sha256 -or
        $Plan.accepted_candidate_activation_executor_sha256 -cne $Context.activation_executor_sha256 -or
        $Plan.accepted_candidate_entrypoint_sha256 -cne $Context.entrypoint_sha256 -or
        $Plan.accepted_candidate_transport_source_sha256 -cne $Context.transport_source_sha256
    ) { Throw-MrieActivationFault -Code "ACCEPTED_PREACTIVATION_CURRENT_CODE_IDENTITY_MISMATCH" }
    $candidate = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.candidate_base_container)
    Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath $candidate
    Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath $candidate
    $namespace = Get-MrieSupplyAcceptedActionNamespace -ProjectRoot ([string]$Context.project_root) -ModeSlug 'preactivation-supply' -ActionId ([string]$Plan.accepted_candidate_action_id) -AttemptCount ([int64]$Plan.accepted_candidate_attempt_count)
    if ($candidate -cne [string]$namespace.candidate_base_container) { Throw-MrieActivationFault -Code "PREACTIVATION_CANDIDATE_EXACT_NAMESPACE_MISMATCH" }
    $terminalPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.accepted_candidate_supply_terminal_path)
    $bootstrapPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.accepted_candidate_bootstrap_terminal_path)
    $transportPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.accepted_candidate_transport_terminal_path)
    $acceptancePath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.accepted_candidate_acceptance_path)
    if (
        $terminalPath -cne [string]$namespace.inner_terminal_path -or
        $bootstrapPath -cne [string]$namespace.bootstrap_terminal_path -or
        $transportPath -cne [string]$namespace.transport_terminal_path -or
        $acceptancePath -cne [string]$namespace.acceptance_path
    ) { Throw-MrieActivationFault -Code "PREACTIVATION_EVIDENCE_EXACT_NAMESPACE_MISMATCH" }
    foreach ($boundPath in @($terminalPath,$bootstrapPath,$transportPath,$acceptancePath)) {
        Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath $boundPath
        Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath $boundPath
    }
    $terminalIdentity = Assert-MrieExactIdentity -LiteralPath $terminalPath -ExpectedSha256 ([string]$Plan.accepted_candidate_supply_terminal_sha256) -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks
    $bootstrapIdentity = Assert-MrieExactIdentity -LiteralPath $bootstrapPath -ExpectedSha256 ([string]$Plan.accepted_candidate_bootstrap_terminal_sha256) -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks
    $transportIdentity = Assert-MrieExactIdentity -LiteralPath $transportPath -ExpectedSha256 ([string]$Plan.accepted_candidate_transport_terminal_sha256) -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks
    $acceptanceIdentity = Assert-MrieExactIdentity -LiteralPath $acceptancePath -ExpectedSha256 ([string]$Plan.accepted_candidate_acceptance_sha256) -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieSupplyActionId -Value $Plan.accepted_candidate_action_id
    Assert-MrieExactInteger -Value $Plan.accepted_candidate_attempt_count
    $terminalBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $terminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_PREACTIVATION_INNER_TERMINAL_READ"
    $terminalRecord = ConvertFrom-MrieCanonicalJson -Bytes $terminalBytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    $bootstrapRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $bootstrapPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_PREACTIVATION_BOOTSTRAP_TERMINAL_READ") -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    $transportRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $transportPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_PREACTIVATION_TRANSPORT_TERMINAL_READ") -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    $acceptanceRecord = ConvertFrom-MrieCanonicalJson -Bytes (Read-MrieSupplyBoundedFileBytes -LiteralPath $acceptancePath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "ACCEPTED_PREACTIVATION_DECISION_READ") -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    foreach ($record in @($terminalRecord,$bootstrapRecord,$transportRecord,$acceptanceRecord)) {
        if ($record -isnot [Collections.IDictionary]) { Throw-MrieActivationFault -Code 'ACCEPTED_CANDIDATE_RECORD_STRUCTURE_INVALID' }
    }
    if (
        $transportRecord.host -isnot [Collections.IDictionary] -or
        $transportRecord.capture -isnot [Collections.IDictionary] -or
        $transportRecord.deadline -isnot [Collections.IDictionary] -or
        $transportRecord.entry_clock_handshake -isnot [Collections.IDictionary] -or
        $transportRecord.script_terminal_identity -isnot [Collections.IDictionary] -or
        $transportRecord.host_in_flight_marker_retired -isnot [Collections.IDictionary] -or
        $transportRecord.disclosures -isnot [Collections.IDictionary] -or
        $transportRecord.transport_terminal_commit -isnot [Collections.IDictionary] -or
        $terminalRecord.entry_clock_marker -isnot [Collections.IDictionary] -or
        $terminalRecord.entry_clock_acceptance -isnot [Collections.IDictionary] -or
        $bootstrapRecord.entry_clock_marker -isnot [Collections.IDictionary] -or
        $bootstrapRecord.entry_clock_acceptance -isnot [Collections.IDictionary] -or
        $terminalRecord.package_and_provenance -isnot [Collections.IDictionary] -or
        $bootstrapRecord.executor_result -isnot [Collections.IDictionary]
    ) { Throw-MrieActivationFault -Code "ACCEPTED_CANDIDATE_TRANSPORT_TERMINAL_STRUCTURE_INVALID" }
    $acceptedClockContext = [ordered]@{
        action_id = [string]$Plan.accepted_candidate_action_id
        attempt_count = [int64]$Plan.accepted_candidate_attempt_count
        entry_clock_acceptance = $terminalRecord.entry_clock_acceptance
        entry_clock_marker = $terminalRecord.entry_clock_marker
        entrypoint_sha256 = [string]$Plan.accepted_candidate_entrypoint_sha256
        evidence_root = [IO.Path]::GetDirectoryName($terminalPath)
        mode = 'PREACTIVATION_SUPPLY'
        plan_sha256 = [string]$Plan.accepted_candidate_plan_sha256
        project_root = [string]$Context.project_root
        transport_source_sha256 = [string]$Plan.accepted_candidate_transport_source_sha256
    }
    $acceptedClockEvidence = Assert-MrieSupplyEntryClockEvidenceBinding -Context $acceptedClockContext -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieSupplyClockIdentityEqual -Actual $bootstrapRecord.entry_clock_marker -Expected $acceptedClockEvidence.marker_identity -Code 'ACCEPTED_CANDIDATE_BOOTSTRAP_CLOCK_MARKER_MISMATCH'
    Assert-MrieSupplyClockIdentityEqual -Actual $bootstrapRecord.entry_clock_acceptance -Expected $acceptedClockEvidence.acceptance_identity -Code 'ACCEPTED_CANDIDATE_BOOTSTRAP_CLOCK_ACCEPTANCE_MISMATCH'
    Assert-MrieExactInteger -Value $transportRecord.host.exit_code
    Assert-MrieSupplyExactKeys -Record $transportRecord.deadline -Expected @(
        'action_deadline_expired','action_deadline_seconds','entry_clock_acceptance_deadline_seconds',
        'entry_clock_marker_deadline_seconds','hard_termination_expired','host_hard_termination_seconds',
        'mutation_admission_floor_seconds','prespawn_deadline_seconds','recovery_finalization_deadline_seconds',
        'terminal_prepublication_admission_elapsed_milliseconds','termination_observation_seconds',
        'transport_finalization_reserve_seconds','work_deadline_seconds'
    ) -Code 'ACCEPTED_CANDIDATE_TRANSPORT_DEADLINE_KEYS_INVALID'
    foreach ($deadlineKey in @(
        'action_deadline_seconds','work_deadline_seconds','recovery_finalization_deadline_seconds',
        'mutation_admission_floor_seconds','host_hard_termination_seconds','termination_observation_seconds',
        'transport_finalization_reserve_seconds','entry_clock_marker_deadline_seconds',
        'entry_clock_acceptance_deadline_seconds','prespawn_deadline_seconds',
        'terminal_prepublication_admission_elapsed_milliseconds'
    )) { Assert-MrieExactInteger -Value $transportRecord.deadline[$deadlineKey] }
    Assert-MrieExactInteger -Value $transportRecord.host_in_flight_marker_retired.bytes
    foreach ($booleanValue in @(
        $transportRecord.host.observed_termination,$transportRecord.capture.stdout_overflow,
        $transportRecord.capture.stderr_overflow,$transportRecord.capture.stdout_persisted_byte_count_exact,
        $transportRecord.capture.stderr_persisted_byte_count_exact,$transportRecord.deadline.action_deadline_expired,
        $transportRecord.deadline.hard_termination_expired,
        $transportRecord.disclosures.same_account_concurrent_mutation_protection,
        $transportRecord.disclosures.synchronous_operation_preemption,$transportRecord.activation_chain_exact
    )) { Assert-MrieSupplyExactBoolean -Value $booleanValue -Code 'ACCEPTED_CANDIDATE_TRANSPORT_BOOLEAN_INVALID' }
    if (
        $terminalRecord -isnot [Collections.IDictionary] -or
        $terminalRecord.schema_version -cne 'mrie.phase3d_cpython_supply_terminal.v1' -or
        $terminalRecord.mode -cne 'PREACTIVATION_SUPPLY' -or
        $terminalRecord.status -cne 'PREACTIVATION_SUPPLY_CANDIDATE' -or
        $terminalRecord.action_id -cne $Plan.accepted_candidate_action_id -or
        [int64]$terminalRecord.attempt_count -ne [int64]$Plan.accepted_candidate_attempt_count -or
        $terminalRecord.activated_candidate_base_container -cne $candidate -or
        $terminalRecord.activated_candidate_content_sha256 -cne $Plan.accepted_candidate_content_sha256 -or
        $terminalRecord.package_and_provenance.provenance_evidence_sha256 -cne $Plan.accepted_provenance_sha256
    ) { Throw-MrieActivationFault -Code "ACCEPTED_CANDIDATE_TERMINAL_SEMANTIC_BINDING_MISMATCH" }
    if (
        $bootstrapRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-terminal.v1' -or
        $bootstrapRecord.status -cne 'PREACTIVATION_SUPPLY_CANDIDATE' -or
        $bootstrapRecord.mode -cne 'PREACTIVATION_SUPPLY' -or
        $bootstrapRecord.action_id -cne $Plan.accepted_candidate_action_id -or
        [int64]$bootstrapRecord.attempt_count -ne [int64]$Plan.accepted_candidate_attempt_count -or
        $bootstrapRecord.plan_sha256 -cne $Plan.accepted_candidate_plan_sha256 -or
        $bootstrapRecord.supply_executor_sha256 -cne $Plan.accepted_candidate_supply_executor_sha256 -or
        $bootstrapRecord.activation_executor_sha256 -cne $Plan.accepted_candidate_activation_executor_sha256 -or
        $bootstrapRecord.executor_result.terminal_path -cne $terminalPath -or
        $bootstrapRecord.executor_result.terminal_sha256 -cne $Plan.accepted_candidate_supply_terminal_sha256
    ) { Throw-MrieActivationFault -Code "ACCEPTED_CANDIDATE_BOOTSTRAP_TERMINAL_SEMANTIC_BINDING_MISMATCH" }
    if (
        $transportRecord.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-transport.v1' -or
        $transportRecord.status -cne 'PREACTIVATION_SUPPLY_CANDIDATE' -or
        $transportRecord.mode -cne 'PREACTIVATION_SUPPLY' -or
        $transportRecord.action_id -cne $Plan.accepted_candidate_action_id -or
        [int64]$transportRecord.attempt_count -ne [int64]$Plan.accepted_candidate_attempt_count -or
        $transportRecord.plan_sha256_before -cne $Plan.accepted_candidate_plan_sha256 -or
        $transportRecord.plan_sha256_after -cne $Plan.accepted_candidate_plan_sha256 -or
        $transportRecord.script_terminal_identity.sha256 -cne $Plan.accepted_candidate_bootstrap_terminal_sha256 -or
        $transportRecord.entrypoint_sha256_before -cne $Plan.accepted_candidate_entrypoint_sha256 -or
        $transportRecord.entrypoint_sha256_after -cne $Plan.accepted_candidate_entrypoint_sha256 -or
        $transportRecord.transport_source_sha256_before -cne $Plan.accepted_candidate_transport_source_sha256 -or
        $transportRecord.transport_source_sha256_after -cne $Plan.accepted_candidate_transport_source_sha256 -or
        [int64]$transportRecord.host.exit_code -ne 0 -or
        $transportRecord.host.absolute_path -cne 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -or
        $transportRecord.host.observed_termination -ne $true -or
        $null -ne $transportRecord.host.signal -or
        $null -ne $transportRecord.host.spawn_error -or
        $transportRecord.capture.stdout_overflow -ne $false -or
        $transportRecord.capture.stderr_overflow -ne $false -or
        $transportRecord.capture.stdout_persisted_byte_count_exact -ne $true -or
        $transportRecord.capture.stderr_persisted_byte_count_exact -ne $true -or
        $transportRecord.deadline.action_deadline_expired -ne $false -or
        $transportRecord.deadline.hard_termination_expired -ne $false -or
        [int64]$transportRecord.deadline.action_deadline_seconds -ne 4500 -or
        [int64]$transportRecord.deadline.entry_clock_marker_deadline_seconds -ne 30 -or
        [int64]$transportRecord.deadline.entry_clock_acceptance_deadline_seconds -ne 30 -or
        [int64]$transportRecord.deadline.prespawn_deadline_seconds -ne 300 -or
        [int64]$transportRecord.deadline.work_deadline_seconds -ne 3300 -or
        [int64]$transportRecord.deadline.recovery_finalization_deadline_seconds -ne 3600 -or
        [int64]$transportRecord.deadline.mutation_admission_floor_seconds -ne 300 -or
        [int64]$transportRecord.deadline.host_hard_termination_seconds -ne 3900 -or
        [int64]$transportRecord.deadline.termination_observation_seconds -ne 30 -or
        [int64]$transportRecord.deadline.transport_finalization_reserve_seconds -ne 270 -or
        [int64]$transportRecord.deadline.terminal_prepublication_admission_elapsed_milliseconds -lt 0 -or
        [int64]$transportRecord.deadline.terminal_prepublication_admission_elapsed_milliseconds -ge 4500000 -or
        $transportRecord.host_in_flight_marker_retired.status -cne 'HOST_TERMINATION_OBSERVED_AND_MARKER_RETIRED' -or
        $transportRecord.host_in_flight_marker_retired.path -cne [IO.Path]::Combine([IO.Path]::GetDirectoryName($terminalPath), 'host-in-flight-retired.json') -or
        [string]::IsNullOrEmpty([string]$transportRecord.host_in_flight_marker_retired.sha256) -or
        [int64]$transportRecord.host_in_flight_marker_retired.bytes -le 0 -or
        $transportRecord.disclosures.bootstrap_host_identity -cne 'UNAUTHENTICATED_PRETRUST_BOOTSTRAP_ASSUMPTION' -or
        $transportRecord.disclosures.bootstrap_launch_transport -cne 'UNATTESTED' -or
        $transportRecord.disclosures.child_process_creation -cne 'PROHIBITED' -or
        $transportRecord.disclosures.identity_assurance -cne 'NOT_SEALED__DRIFT_DETECTION_ONLY' -or
        $transportRecord.disclosures.same_account_concurrent_mutation_protection -ne $false -or
        $transportRecord.disclosures.synchronous_operation_preemption -ne $false -or
        $transportRecord.activation_chain_exact -ne $true
    ) { Throw-MrieActivationFault -Code "ACCEPTED_CANDIDATE_TRANSPORT_TERMINAL_SEMANTIC_BINDING_MISMATCH" }
    Assert-MrieSupplyTransportClockAndCommitBinding -TransportRecord $transportRecord -TransportTerminalPath $transportPath -ClockEvidence $acceptedClockEvidence
    Assert-MrieSupplySha256Text -Value ([string]$transportRecord.host_in_flight_marker_retired.sha256) -Code 'ACCEPTED_CANDIDATE_RETIRED_HOST_MARKER_HASH_INVALID'
    Assert-MrieActivationExactKeys -Record $acceptanceRecord -Expected @(
        'accepted_status','action_id','activation_executor_sha256','attempt_count','bootstrap_terminal_sha256',
        'candidate_base_container','candidate_content_sha256','plan_sha256','provenance_evidence_sha256',
        'entrypoint_sha256','mode','schema_version','supply_executor_sha256','supply_terminal_sha256','transport_source_sha256',
        'transport_terminal_sha256'
    ) -Code "PREACTIVATION_ACCEPTANCE_EVIDENCE_KEYS_INVALID"
    if (
        $acceptanceRecord.schema_version -cne 'mrie.phase3d_cpython_preactivation_acceptance.v1' -or
        $acceptanceRecord.accepted_status -cne 'ACCEPTED_PREACTIVATION_CANDIDATE' -or
        $acceptanceRecord.mode -cne 'PREACTIVATION_SUPPLY' -or
        $acceptanceRecord.action_id -cne $Plan.accepted_candidate_action_id -or
        [int64]$acceptanceRecord.attempt_count -ne [int64]$Plan.accepted_candidate_attempt_count -or
        $acceptanceRecord.candidate_base_container -cne $candidate -or
        $acceptanceRecord.candidate_content_sha256 -cne $Plan.accepted_candidate_content_sha256 -or
        $acceptanceRecord.provenance_evidence_sha256 -cne $Plan.accepted_provenance_sha256 -or
        $acceptanceRecord.supply_terminal_sha256 -cne $Plan.accepted_candidate_supply_terminal_sha256 -or
        $acceptanceRecord.bootstrap_terminal_sha256 -cne $Plan.accepted_candidate_bootstrap_terminal_sha256 -or
        $acceptanceRecord.transport_terminal_sha256 -cne $Plan.accepted_candidate_transport_terminal_sha256 -or
        $acceptanceRecord.plan_sha256 -cne $Plan.accepted_candidate_plan_sha256 -or
        $acceptanceRecord.supply_executor_sha256 -cne $Plan.accepted_candidate_supply_executor_sha256 -or
        $acceptanceRecord.activation_executor_sha256 -cne $Plan.accepted_candidate_activation_executor_sha256 -or
        $acceptanceRecord.entrypoint_sha256 -cne $Plan.accepted_candidate_entrypoint_sha256 -or
        $acceptanceRecord.transport_source_sha256 -cne $Plan.accepted_candidate_transport_source_sha256
    ) { Throw-MrieActivationFault -Code "PREACTIVATION_ACCEPTANCE_EVIDENCE_SEMANTIC_MISMATCH" }
    $binding = Get-MrieActivationCandidateBinding -ProjectRoot ([string]$Context.project_root) -BaseContainer $candidate -DeadlineUtcTicks $DeadlineUtcTicks
    if ($binding.content_sha256 -cne [string]$Plan.accepted_candidate_content_sha256) {
        Throw-MrieActivationFault -Code "ACCEPTED_CANDIDATE_CONTENT_DRIFT"
    }
    return [ordered]@{
        acceptance_identity = $acceptanceIdentity
        binding = $binding
        bootstrap_terminal_identity = $bootstrapIdentity
        candidate_base_container = $candidate
        supply_terminal_identity = $terminalIdentity
        terminal_record = $terminalRecord
        transport_terminal_identity = $transportIdentity
    }
}

function Get-MrieActivationActionNamespace {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$NamespaceRoot,
        [Parameter(Mandatory = $true)][string]$ActionId,
        [Parameter(Mandatory = $true)][int64]$AttemptCount
    )
    Assert-MrieSupplyActionId -Value $ActionId
    if ($AttemptCount -lt 1 -or $AttemptCount -gt 999999) { Throw-MrieActivationFault -Code "ACTIVATION_NAMESPACE_ATTEMPT_REFUSED" }
    $expectedNamespaceRoot = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($ProjectRoot, 'reports', 'phase3d-cpython-supply-bootstrap'))
    $actualNamespaceRoot = Get-MrieCanonicalPath -LiteralPath $NamespaceRoot
    if ($actualNamespaceRoot -cne $expectedNamespaceRoot) { Throw-MrieActivationFault -Code "ACTIVATION_NAMESPACE_ROOT_MISMATCH" }
    $attemptName = 'attempt-{0:D6}' -f $AttemptCount
    $actionRoot = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($actualNamespaceRoot, 'actions', 'canonical-activation', $ActionId, $attemptName))
    $evidenceRoot = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($actionRoot, 'evidence'))
    return [ordered]@{
        action_root = $actionRoot
        activation_terminal_path = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'activation-terminal.json'))
        evidence_root = $evidenceRoot
        mutation_journal_path = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'activation-mutation-journal.json'))
        plan_path = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($actualNamespaceRoot, 'plans', 'canonical-activation', $ActionId, ($attemptName + '.plan.json')))
        recovery_journal_path = Get-MrieCanonicalPath -LiteralPath ([IO.Path]::Combine($evidenceRoot, 'activation-recovery-journal.json'))
    }
}

function Get-MrieActivationRecoveryTerminalObservation {
    param(
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][ValidateSet('NORMAL_ACTIVATION','RECOVERY_ONLY_RECONCILIATION')][string]$TerminalKind,
        [Parameter(Mandatory = $true)][string]$ExpectedDisposition,
        [Parameter(Mandatory = $true)]$ExpectedByteCount,
        [Parameter(Mandatory = $true)][string]$ExpectedSha256OrNone,
        [Parameter(Mandatory = $true)][string]$ExpectedActionId,
        [Parameter(Mandatory = $true)][int64]$ExpectedAttemptCount,
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieExactInteger -Value $ExpectedByteCount
    if ([int64]$ExpectedByteCount -lt 0) { Throw-MrieActivationFault -Code 'RECOVERY_TERMINAL_BYTE_COUNT_INVALID' }
    $exists = [IO.File]::Exists($TerminalPath)
    if (-not $exists) {
        if (
            $ExpectedDisposition -cne 'ABSENT' -or
            [int64]$ExpectedByteCount -ne 0 -or
            $ExpectedSha256OrNone -cne 'NONE'
        ) { Throw-MrieActivationFault -Code 'RECOVERY_TERMINAL_ABSENCE_PLAN_BINDING_MISMATCH' }
        return [ordered]@{
            byte_count = [int64]0
            canonical_commit_validation = 'NO_TERMINAL_PRESENT'
            disposition = 'ABSENT'
            path = $TerminalPath
            retention = 'NOT_APPLICABLE'
            sha256_or_none = 'NONE'
            terminal_kind = $TerminalKind
        }
    }
    if ($ExpectedDisposition -cne 'PRESENT_NONCOMMIT_RETAINED') {
        Throw-MrieActivationFault -Code 'RECOVERY_TERMINAL_PRESENCE_PLAN_BINDING_MISMATCH'
    }
    Assert-MrieSupplySha256Text -Value $ExpectedSha256OrNone -Code 'RECOVERY_TERMINAL_SHA256_PLAN_BINDING_INVALID'
    Assert-MrieExactProjectDescendant -ProjectRoot $ProjectRoot -LiteralPath $TerminalPath
    Assert-MrieNonReparsePath -ProjectRoot $ProjectRoot -LiteralPath $TerminalPath
    $bytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $TerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'RECOVERY_BOUND_STALE_TERMINAL_READ'
    $sha256 = Get-MrieSupplySha256 -Bytes $bytes
    if (
        [int64]$bytes.Length -ne [int64]$ExpectedByteCount -or
        $sha256 -cne $ExpectedSha256OrNone
    ) { Throw-MrieActivationFault -Code 'RECOVERY_TERMINAL_PRESENT_IDENTITY_DRIFT' }
    $validDurableCommit = $false
    try {
        $record = ConvertFrom-MrieCanonicalJson -Bytes $bytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
        $canonical = ConvertTo-MrieCanonicalJsonBytes -Value $record -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
        $canonicalExact = $canonical.Length -eq $bytes.Length -and (Get-MrieSupplySha256 -Bytes $canonical) -ceq $sha256
        if ($TerminalKind -ceq 'NORMAL_ACTIVATION') {
            $validDurableCommit = (
                $canonicalExact -and $record -is [Collections.IDictionary] -and
                $record.schema_version -ceq $script:MrieActivationTerminalSchema -and
                $record.status -ceq 'CANONICAL_ACTIVATION_CANDIDATE' -and
                $record.mode -ceq 'CANONICAL_ACTIVATION' -and
                $record.activation_operation -ceq 'NORMAL_ACTIVATION' -and
                $record.action_id -ceq $ExpectedActionId -and
                [int64]$record.attempt_count -eq $ExpectedAttemptCount -and
                $record.durable_activation_commit -is [bool] -and
                $record.durable_recovery_rollback -is [bool] -and
                $record.durable_activation_commit -eq $true -and
                $record.durable_recovery_rollback -eq $false -and
                (Test-MrieSupplyExactInteger -Value $record.canonical_delta_count) -and
                [int64]$record.canonical_delta_count -eq 2 -and
                $record.candidate_runtime_execution -ceq 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            )
        }
        else {
            $validDurableCommit = (
                $canonicalExact -and $record -is [Collections.IDictionary] -and
                $record.schema_version -ceq $script:MrieActivationTerminalSchema -and
                $record.status -ceq 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE' -and
                $record.mode -ceq 'CANONICAL_ACTIVATION' -and
                $record.activation_operation -ceq 'RECOVERY_ONLY_RECONCILIATION' -and
                $record.action_id -ceq $ExpectedActionId -and
                [int64]$record.attempt_count -eq $ExpectedAttemptCount -and
                $record.durable_activation_commit -is [bool] -and
                $record.durable_recovery_rollback -is [bool] -and
                $record.durable_activation_commit -eq $false -and
                $record.durable_recovery_rollback -eq $true -and
                [int64]$record.canonical_delta_count -eq 0 -and
                $record.candidate_runtime_execution -ceq 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            )
        }
    }
    catch { $validDurableCommit = $false }
    if ($validDurableCommit) {
        if ($TerminalKind -ceq 'NORMAL_ACTIVATION') { Throw-MrieActivationFault -Code 'RECOVERY_OF_DURABLE_ACTIVATION_COMMIT_PROHIBITED' }
        Throw-MrieActivationFault -Code 'RECOVERY_AFTER_DURABLE_RECOVERY_COMMIT_PROHIBITED'
    }
    return [ordered]@{
        byte_count = [int64]$bytes.Length
        canonical_commit_validation = 'NOT_A_VALID_DURABLE_COMMIT'
        disposition = 'PRESENT_NONCOMMIT_RETAINED'
        path = $TerminalPath
        retention = 'RETAINED_AT_EXACT_PREDECESSOR_PATH__NOT_OVERWRITTEN'
        sha256_or_none = $sha256
        terminal_kind = $TerminalKind
    }
}

function Assert-MrieRecoveryActivationPlan {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationExactKeys -Record $Plan -Expected (Get-MrieRecoveryActivationPlanKeys) -Code "ACTIVATION_RECOVERY_PLAN_KEYS_INVALID"
    if (
        $Plan.schema_version -cne $script:MrieActivationPlanSchema -or
        $Plan.mode -cne 'CANONICAL_ACTIVATION' -or
        $Plan.activation_operation -cne 'RECOVERY_ONLY_RECONCILIATION' -or
        $Plan.action_id -cne $Context.action_id -or
        $Plan.recovery_expected_outcome -cne 'CANONICAL_ROLLBACK_AND_QUARANTINE'
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_PLAN_BINDING_INVALID" }
    foreach ($integerKey in @(
        'attempt_count','recovery_chain_depth','recovery_origin_attempt_count',
        'recovery_origin_terminal_byte_count','recovery_predecessor_attempt_count',
        'recovery_predecessor_terminal_byte_count'
    )) {
        Assert-MrieExactInteger -Value $Plan[$integerKey]
    }
    if (
        [int64]$Plan.attempt_count -ne [int64]$Context.attempt_count -or
        [int64]$Plan.recovery_chain_depth -lt 1 -or
        [int64]$Plan.recovery_chain_depth -gt 64
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_INTEGER_BINDING_INVALID" }
    foreach ($actionKey in @('action_id','recovery_origin_action_id','recovery_predecessor_action_id')) {
        Assert-MrieSupplyActionId -Value ([string]$Plan[$actionKey])
    }
    if ($Plan.action_id -ceq $Plan.recovery_origin_action_id -or $Plan.action_id -ceq $Plan.recovery_predecessor_action_id) {
        Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_REQUIRES_NEW_ACTION_ROOT"
    }
    foreach ($hashKey in @(
        'recovery_expected_candidate_content_sha256','recovery_expected_original_pyvenv_cfg_sha256',
        'recovery_origin_activation_executor_sha256','recovery_origin_entrypoint_sha256',
        'recovery_origin_journal_sha256','recovery_origin_plan_sha256',
        'recovery_origin_supply_executor_sha256','recovery_origin_transport_source_sha256',
        'recovery_predecessor_evidence_sha256','recovery_retained_candidate_sha256'
    )) { Assert-MrieSupplySha256Text -Value ([string]$Plan[$hashKey]) -Code "ACTIVATION_RECOVERY_HASH_INVALID" }
    if (
        $Plan.recovery_origin_supply_executor_sha256 -cne $Context.supply_executor_sha256 -or
        $Plan.recovery_origin_activation_executor_sha256 -cne $Context.activation_executor_sha256 -or
        $Plan.recovery_origin_entrypoint_sha256 -cne $Context.entrypoint_sha256 -or
        $Plan.recovery_origin_transport_source_sha256 -cne $Context.transport_source_sha256
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_CURRENT_CODE_IDENTITY_MISMATCH" }
    if ($Plan.recovery_retained_candidate_sha256 -cne $Plan.recovery_expected_candidate_content_sha256) {
        Throw-MrieActivationFault -Code 'ACTIVATION_RECOVERY_RETAINED_CANDIDATE_HASH_BINDING_INVALID'
    }

    $originNamespace = Get-MrieActivationActionNamespace -ProjectRoot ([string]$Context.project_root) -NamespaceRoot ([string]$Context.namespace_root) -ActionId ([string]$Plan.recovery_origin_action_id) -AttemptCount ([int64]$Plan.recovery_origin_attempt_count)
    $originPlanPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_origin_plan_path)
    $originJournalPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_origin_journal_path)
    $originTerminalPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_origin_terminal_path)
    if (
        $originPlanPath -cne [string]$originNamespace.plan_path -or
        $originJournalPath -cne [string]$originNamespace.mutation_journal_path -or
        $originTerminalPath -cne [string]$originNamespace.activation_terminal_path
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_ORIGIN_NAMESPACE_MISMATCH" }
    foreach ($path in @($originPlanPath,$originJournalPath)) {
        Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath $path
        Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath $path
    }
    $originPlanBound = Read-MrieActivationExactRecord -LiteralPath $originPlanPath -ExpectedSha256 ([string]$Plan.recovery_origin_plan_sha256) -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_ORIGIN_PLAN_READ"
    $originPlan = $originPlanBound.record
    Assert-MrieActivationExactKeys -Record $originPlan -Expected (Get-MrieNormalActivationPlanKeys) -Code "ACTIVATION_RECOVERY_ORIGIN_PLAN_KEYS_INVALID"
    if (
        $originPlan.schema_version -cne $script:MrieActivationPlanSchema -or
        $originPlan.mode -cne 'CANONICAL_ACTIVATION' -or
        $originPlan.activation_operation -cne 'NORMAL_ACTIVATION' -or
        $originPlan.action_id -cne $Plan.recovery_origin_action_id -or
        [int64]$originPlan.attempt_count -ne [int64]$Plan.recovery_origin_attempt_count -or
        $originPlan.accepted_candidate_content_sha256 -cne $Plan.recovery_expected_candidate_content_sha256 -or
        $originPlan.expected_pyvenv_cfg_before_sha256 -cne $Plan.recovery_expected_original_pyvenv_cfg_sha256 -or
        $originPlan.accepted_candidate_supply_executor_sha256 -cne $Plan.recovery_origin_supply_executor_sha256 -or
        $originPlan.accepted_candidate_activation_executor_sha256 -cne $Plan.recovery_origin_activation_executor_sha256 -or
        $originPlan.accepted_candidate_entrypoint_sha256 -cne $Plan.recovery_origin_entrypoint_sha256 -or
        $originPlan.accepted_candidate_transport_source_sha256 -cne $Plan.recovery_origin_transport_source_sha256
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_ORIGIN_PLAN_SEMANTIC_MISMATCH" }

    $originJournalBound = Read-MrieActivationExactRecord -LiteralPath $originJournalPath -ExpectedSha256 ([string]$Plan.recovery_origin_journal_sha256) -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_ORIGIN_JOURNAL_READ"
    $originJournal = $originJournalBound.record
    if (
        $originJournal.schema_version -cne $script:MrieActivationMutationJournalSchema -or
        $originJournal.status -cne 'PRE_MUTATION_INTENT_DURABLE' -or
        $originJournal.activation_operation -cne 'NORMAL_ACTIVATION' -or
        $originJournal.action_id -cne $Plan.recovery_origin_action_id -or
        [int64]$originJournal.attempt_count -ne [int64]$Plan.recovery_origin_attempt_count -or
        $originJournal.plan_identity.sha256 -cne $Plan.recovery_origin_plan_sha256 -or
        $originJournal.source_candidate_identity.content_sha256 -cne $Plan.recovery_expected_candidate_content_sha256 -or
        $originJournal.before_pyvenv_cfg_identity.sha256 -cne $Plan.recovery_expected_original_pyvenv_cfg_sha256 -or
        $originJournal.code_identities.activation_executor_sha256 -cne $Plan.recovery_origin_activation_executor_sha256 -or
        $originJournal.code_identities.supply_executor_sha256 -cne $Plan.recovery_origin_supply_executor_sha256 -or
        $originJournal.code_identities.entrypoint_sha256 -cne $Plan.recovery_origin_entrypoint_sha256 -or
        $originJournal.code_identities.transport_source_sha256 -cne $Plan.recovery_origin_transport_source_sha256
    ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_ORIGIN_JOURNAL_SEMANTIC_MISMATCH" }

    $predecessorNamespace = Get-MrieActivationActionNamespace -ProjectRoot ([string]$Context.project_root) -NamespaceRoot ([string]$Context.namespace_root) -ActionId ([string]$Plan.recovery_predecessor_action_id) -AttemptCount ([int64]$Plan.recovery_predecessor_attempt_count)
    $predecessorPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_predecessor_evidence_path)
    $predecessorTerminalPath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_predecessor_terminal_path)
    if ([int64]$Plan.recovery_chain_depth -eq 1) {
        if (
            $Plan.recovery_predecessor_evidence_kind -cne 'NORMAL_ACTIVATION_MUTATION_JOURNAL' -or
            $Plan.recovery_predecessor_action_id -cne $Plan.recovery_origin_action_id -or
            [int64]$Plan.recovery_predecessor_attempt_count -ne [int64]$Plan.recovery_origin_attempt_count -or
            $predecessorPath -cne $originJournalPath -or
            $Plan.recovery_predecessor_evidence_sha256 -cne $Plan.recovery_origin_journal_sha256 -or
            $predecessorTerminalPath -cne $originTerminalPath -or
            $Plan.recovery_predecessor_terminal_disposition -cne $Plan.recovery_origin_terminal_disposition -or
            [int64]$Plan.recovery_predecessor_terminal_byte_count -ne [int64]$Plan.recovery_origin_terminal_byte_count -or
            $Plan.recovery_predecessor_terminal_sha256_or_none -cne $Plan.recovery_origin_terminal_sha256_or_none
        ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_FIRST_PREDECESSOR_INVALID" }
    }
    else {
        if (
            $Plan.recovery_predecessor_evidence_kind -cne 'RECOVERY_ONLY_MUTATION_JOURNAL' -or
            $predecessorPath -cne [string]$predecessorNamespace.recovery_journal_path -or
            $predecessorTerminalPath -cne [string]$predecessorNamespace.activation_terminal_path
        ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_CHAIN_PREDECESSOR_INVALID" }
    }
    Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath $predecessorPath
    Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath $predecessorPath
    $predecessorBound = Read-MrieActivationExactRecord -LiteralPath $predecessorPath -ExpectedSha256 ([string]$Plan.recovery_predecessor_evidence_sha256) -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_PREDECESSOR_EVIDENCE_READ"
    if ([int64]$Plan.recovery_chain_depth -gt 1) {
        if (
            $predecessorBound.record.schema_version -cne $script:MrieActivationRecoveryJournalSchema -or
            $predecessorBound.record.status -cne 'RECOVERY_INTENT_DURABLE' -or
            $predecessorBound.record.activation_operation -cne 'RECOVERY_ONLY_RECONCILIATION' -or
            $predecessorBound.record.action_id -cne $Plan.recovery_predecessor_action_id -or
            [int64]$predecessorBound.record.attempt_count -ne [int64]$Plan.recovery_predecessor_attempt_count -or
            $predecessorBound.record.origin_action_id -cne $Plan.recovery_origin_action_id -or
            [int64]$predecessorBound.record.origin_attempt_count -ne [int64]$Plan.recovery_origin_attempt_count -or
            $predecessorBound.record.origin_journal_identity.path -cne $Plan.recovery_origin_journal_path -or
            $predecessorBound.record.origin_journal_identity.sha256 -cne $Plan.recovery_origin_journal_sha256 -or
            $predecessorBound.record.origin_plan_identity.path -cne $Plan.recovery_origin_plan_path -or
            $predecessorBound.record.origin_plan_identity.sha256 -cne $Plan.recovery_origin_plan_sha256 -or
            $predecessorBound.record.code_identities.activation_executor_sha256 -cne $Plan.recovery_origin_activation_executor_sha256 -or
            $predecessorBound.record.code_identities.entrypoint_sha256 -cne $Plan.recovery_origin_entrypoint_sha256 -or
            $predecessorBound.record.code_identities.supply_executor_sha256 -cne $Plan.recovery_origin_supply_executor_sha256 -or
            $predecessorBound.record.code_identities.transport_source_sha256 -cne $Plan.recovery_origin_transport_source_sha256 -or
            $predecessorBound.record.retained_candidate_source_identity.sha256 -cne $Plan.recovery_expected_candidate_content_sha256 -or
            [int64]$predecessorBound.record.recovery_chain_depth -ne ([int64]$Plan.recovery_chain_depth - 1)
        ) { Throw-MrieActivationFault -Code "ACTIVATION_RECOVERY_PREDECESSOR_SEMANTIC_MISMATCH" }
    }
    $originTerminalObservation = Get-MrieActivationRecoveryTerminalObservation -TerminalPath $originTerminalPath -TerminalKind 'NORMAL_ACTIVATION' -ExpectedDisposition ([string]$Plan.recovery_origin_terminal_disposition) -ExpectedByteCount $Plan.recovery_origin_terminal_byte_count -ExpectedSha256OrNone ([string]$Plan.recovery_origin_terminal_sha256_or_none) -ExpectedActionId ([string]$Plan.recovery_origin_action_id) -ExpectedAttemptCount ([int64]$Plan.recovery_origin_attempt_count) -ProjectRoot ([string]$Context.project_root) -DeadlineUtcTicks $DeadlineUtcTicks
    $predecessorTerminalObservation = $(if ([int64]$Plan.recovery_chain_depth -eq 1) {
        $originTerminalObservation
    } else {
        Get-MrieActivationRecoveryTerminalObservation -TerminalPath $predecessorTerminalPath -TerminalKind 'RECOVERY_ONLY_RECONCILIATION' -ExpectedDisposition ([string]$Plan.recovery_predecessor_terminal_disposition) -ExpectedByteCount $Plan.recovery_predecessor_terminal_byte_count -ExpectedSha256OrNone ([string]$Plan.recovery_predecessor_terminal_sha256_or_none) -ExpectedActionId ([string]$Plan.recovery_predecessor_action_id) -ExpectedAttemptCount ([int64]$Plan.recovery_predecessor_attempt_count) -ProjectRoot ([string]$Context.project_root) -DeadlineUtcTicks $DeadlineUtcTicks
    })
    $retainedCandidatePath = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.recovery_retained_candidate_path)
    $allowedRetainedCandidatePaths = [Collections.Generic.List[string]]::new()
    if ([int64]$Plan.recovery_chain_depth -eq 1) {
        foreach ($path in @(
            [string]$originJournal.canonical_paths.candidate_base_container,
            [string]$originJournal.canonical_paths.canonical_base_container,
            [string]$originJournal.canonical_paths.quarantine_base_container
        )) { if (-not $allowedRetainedCandidatePaths.Contains($path)) { $allowedRetainedCandidatePaths.Add($path) } }
    }
    else {
        foreach ($path in @(
            [string]$predecessorBound.record.retained_candidate_source_identity.path,
            [string]$predecessorBound.record.recovery_paths.quarantine_base_container
        )) { if (-not $allowedRetainedCandidatePaths.Contains($path)) { $allowedRetainedCandidatePaths.Add($path) } }
    }
    if (-not $allowedRetainedCandidatePaths.Contains($retainedCandidatePath)) {
        Throw-MrieActivationFault -Code 'ACTIVATION_RECOVERY_RETAINED_CANDIDATE_PATH_NOT_CHAIN_BOUND'
    }
    Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath $retainedCandidatePath
    Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath $retainedCandidatePath
    if (-not [IO.Directory]::Exists($retainedCandidatePath)) {
        Throw-MrieActivationFault -Code 'ACTIVATION_RECOVERY_RETAINED_CANDIDATE_SOURCE_ABSENT'
    }
    $retainedCandidateBinding = Get-MrieActivationCandidateBinding -ProjectRoot ([string]$Context.project_root) -BaseContainer $retainedCandidatePath -DeadlineUtcTicks $DeadlineUtcTicks
    if ($retainedCandidateBinding.content_sha256 -cne $Plan.recovery_retained_candidate_sha256) {
        Throw-MrieActivationFault -Code 'ACTIVATION_RECOVERY_RETAINED_CANDIDATE_SOURCE_DRIFT'
    }
    $retainedCandidateSourceIdentity = [ordered]@{
        content_sha256 = [string]$retainedCandidateBinding.content_sha256
        path = $retainedCandidatePath
        sha256 = [string]$retainedCandidateBinding.content_sha256
    }
    return [ordered]@{
        origin_journal = $originJournal
        origin_journal_identity = $originJournalBound.identity
        origin_namespace = $originNamespace
        origin_plan = $originPlan
        origin_plan_identity = $originPlanBound.identity
        origin_terminal_observation = $originTerminalObservation
        predecessor_evidence_identity = $predecessorBound.identity
        predecessor_evidence_record = $predecessorBound.record
        predecessor_terminal_observation = $predecessorTerminalObservation
        retained_candidate_source_identity = $retainedCandidateSourceIdentity
    }
}

function Assert-MrieActivationPreflight {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$AcceptedCandidate,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PREFLIGHT"
    $canonicalBase = Get-MrieCanonicalPath -LiteralPath ([string]$Context.canonical_base_container)
    $canonicalConfig = Get-MrieCanonicalPath -LiteralPath ([string]$Context.canonical_pyvenv_cfg)
    if (
        $canonicalBase -cne [IO.Path]::Combine([string]$Context.project_root, '.venv', '_base') -or
        $canonicalConfig -cne [IO.Path]::Combine([string]$Context.project_root, '.venv', 'pyvenv.cfg')
    ) { Throw-MrieActivationFault -Code "CANONICAL_TARGET_BINDING_INVALID" }
    if ([IO.Directory]::Exists($canonicalBase) -or [IO.File]::Exists($canonicalBase)) {
        Throw-MrieActivationFault -Code "CANONICAL_BASE_NOT_CREATE_ONCE"
    }
    Assert-MrieNonReparsePath -ProjectRoot ([string]$Context.project_root) -LiteralPath ([string]$Context.canonical_venv_root)
    $beforeIdentity = Assert-MrieExactIdentity -LiteralPath $canonicalConfig -ExpectedSha256 ([string]$Plan.expected_pyvenv_cfg_before_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeRestorableMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $canonicalConfig -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieActivationDirectFileIdentityCompleteness -Identity $beforeIdentity
    Assert-MrieActivationRestorableMetadataCompleteness -Metadata $beforeRestorableMetadata
    if ($beforeRestorableMetadata.sha256 -cne $beforeIdentity.sha256) { Throw-MrieActivationFault -Code "PYVENV_BEFORE_IDENTITY_METADATA_HASH_MISMATCH" }
    $replacementBytes = Get-MrieReplacementPyvenvConfigBytes
    if ((Get-MrieSupplySha256 -Bytes $replacementBytes) -cne [string]$Plan.replacement_pyvenv_cfg_sha256) {
        Throw-MrieActivationFault -Code "PYVENV_REPLACEMENT_IDENTITY_MISMATCH"
    }
    if (-not [string]::Equals(
        [IO.Path]::GetPathRoot([string]$AcceptedCandidate.candidate_base_container),
        [IO.Path]::GetPathRoot($canonicalBase),
        [StringComparison]::OrdinalIgnoreCase
    )) { Throw-MrieActivationFault -Code "ATOMIC_PUBLICATION_VOLUME_MISMATCH" }
    $protectedVenvIdentity = Get-MrieActivationProtectedVenvIdentity -ProjectRoot ([string]$Context.project_root) -VenvRoot ([string]$Context.canonical_venv_root) -DeadlineUtcTicks $DeadlineUtcTicks
    return [ordered]@{
        before_identity = $beforeIdentity
        before_restorable_metadata = $beforeRestorableMetadata
        canonical_base_container = $canonicalBase
        canonical_pyvenv_cfg = $canonicalConfig
        protected_venv_identity = $protectedVenvIdentity
        replacement_bytes = $replacementBytes
    }
}

function Get-MrieActivationProtectedVenvCompactBinding {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Identity)
    return [ordered]@{
        dependency_site_content_sha256 = [string]$Identity.dependency_site_content_sha256
        dependency_site_inventory_sha256 = [string]$Identity.dependency_site_inventory_sha256
        dependency_site_path = [string]$Identity.dependency_site_path
        launcher_byte_count = [int64]$Identity.launcher_byte_count
        launcher_path = [string]$Identity.launcher_path
        launcher_sha256 = [string]$Identity.launcher_sha256
        protected_projection_content_sha256 = [string]$Identity.protected_projection_content_sha256
        protected_projection_inventory_sha256 = [string]$Identity.protected_projection_inventory_sha256
    }
}

function New-MrieActivationNormalIntentJournal {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$AcceptedCandidate,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Preflight,
        [Parameter(Mandatory = $true)][string]$ReplacementPath,
        [Parameter(Mandatory = $true)][string]$BackupPath,
        [Parameter(Mandatory = $true)][string]$QuarantineConfig,
        [Parameter(Mandatory = $true)][string]$QuarantineBase,
        [Parameter(Mandatory = $true)][string]$TerminalPath,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $projectRoot = [string]$Context.project_root
    $beforeBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath ([string]$Preflight.canonical_pyvenv_cfg) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks -Stage "PYVENV_BEFORE_IMAGE_READ"
    if ((Get-MrieSupplySha256 -Bytes $beforeBytes) -cne [string]$Preflight.before_identity.sha256) {
        Throw-MrieActivationFault -Code "PYVENV_BEFORE_IMAGE_READBACK_HASH_MISMATCH"
    }
    $beforeEvidencePath = [IO.Path]::Combine([string]$Context.evidence_root, 'pyvenv.cfg.before-image')
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $beforeEvidencePath -Bytes $beforeBytes
    $beforeEvidenceIdentity = Assert-MrieExactIdentity -LiteralPath $beforeEvidencePath -ExpectedSha256 ([string]$Preflight.before_identity.sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeEvidenceIdentity.Add('path', $beforeEvidencePath)

    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $ReplacementPath -Bytes ([byte[]]$Preflight.replacement_bytes)
    $replacementIdentity = Assert-MrieExactIdentity -LiteralPath $ReplacementPath -ExpectedSha256 ([string]$Plan.replacement_pyvenv_cfg_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $replacementIdentity.Add('path', $ReplacementPath)

    $sourceInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'source-candidate-inventory-before.json')) -Record $AcceptedCandidate.binding.inventory -DeadlineUtcTicks $DeadlineUtcTicks
    $protectedInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'protected-venv-inventory-before.json')) -Record $Preflight.protected_venv_identity.protected_projection_inventory -DeadlineUtcTicks $DeadlineUtcTicks
    $planIdentity = Assert-MrieExactIdentity -LiteralPath ([string]$Context.plan_path) -ExpectedSha256 ([string]$Context.plan_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $planIdentity.Add('path', [string]$Context.plan_path)
    $journalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'activation-mutation-journal.json')
    $journal = [ordered]@{
        accepted_candidate_evidence = [ordered]@{
            acceptance_identity = $AcceptedCandidate.acceptance_identity
            bootstrap_terminal_identity = $AcceptedCandidate.bootstrap_terminal_identity
            supply_terminal_identity = $AcceptedCandidate.supply_terminal_identity
            transport_terminal_identity = $AcceptedCandidate.transport_terminal_identity
        }
        action_id = [string]$Context.action_id
        activation_operation = 'NORMAL_ACTIVATION'
        atomic_operations = @('ATOMIC_CREATE_ONCE_BASE_PUBLICATION','ATOMIC_PYVENV_CFG_REPLACEMENT_WITH_BEFORE_IMAGE')
        attempt_count = [int64]$Context.attempt_count
        before_image_evidence_identity = $beforeEvidenceIdentity
        before_pyvenv_cfg_identity = $Preflight.before_identity
        before_pyvenv_cfg_restorable_metadata = $Preflight.before_restorable_metadata
        canonical_paths = [ordered]@{
            backup_path = $BackupPath
            before_image_evidence_path = $beforeEvidencePath
            candidate_base_container = [string]$AcceptedCandidate.candidate_base_container
            canonical_base_container = [string]$Preflight.canonical_base_container
            canonical_pyvenv_cfg = [string]$Preflight.canonical_pyvenv_cfg
            quarantine_base_container = $QuarantineBase
            quarantine_pyvenv_cfg = $QuarantineConfig
            replacement_path = $ReplacementPath
            terminal_path = $TerminalPath
        }
        code_identities = [ordered]@{
            activation_executor_sha256 = [string]$Context.activation_executor_sha256
            entrypoint_sha256 = [string]$Context.entrypoint_sha256
            supply_executor_sha256 = [string]$Context.supply_executor_sha256
            transport_source_sha256 = [string]$Context.transport_source_sha256
        }
        crash_window_state_machine = @(
            'PRE_DELTA1__CANDIDATE_AT_SOURCE__CANONICAL_BASE_ABSENT__CONFIG_ORIGINAL',
            'POST_DELTA1_PRE_DELTA2__CANONICAL_BASE_PRESENT__CONFIG_ORIGINAL',
            'POST_DELTA2_PRE_TERMINAL__CANONICAL_BASE_PRESENT__CONFIG_REPLACED__BACKUP_PRESENT',
            'DURABLE_COMMIT__EXACT_SUCCESS_TERMINAL_FINAL_READBACK'
        )
        journal_path = $journalPath
        mode = 'CANONICAL_ACTIVATION'
        plan_identity = $planIdentity
        protected_venv_before_evidence_identity = $protectedInventoryEvidence
        protected_venv_before_identity = Get-MrieActivationProtectedVenvCompactBinding -Identity $Preflight.protected_venv_identity
        recovery_recipe = @(
            'REFUSE_IF_DURABLE_SUCCESS_TERMINAL_EXISTS',
            'VERIFY_ORIGIN_PLAN_JOURNAL_CODE_AND_BEFORE_IMAGE_IDENTITIES',
            'RESTORE_ORIGINAL_PYVENV_BYTES_AND_REAPPLY_RESTORABLE_METADATA',
            'QUARANTINE_PUBLISHED_BASE_WITH_EXACT_CONTENT_BINDING',
            'PROVE_CANONICAL_BASE_ABSENT_CONFIG_ORIGINAL_PROTECTED_VENV_UNCHANGED',
            'PUBLISH_FAIL_CLOSED_OR_RECOVERY_ROLLBACK_TERMINAL_WITH_FINAL_READBACK'
        )
        replacement_pyvenv_cfg_identity = $replacementIdentity
        schema_version = $script:MrieActivationMutationJournalSchema
        source_candidate_identity = [ordered]@{
            base_container = [string]$AcceptedCandidate.candidate_base_container
            content_sha256 = [string]$AcceptedCandidate.binding.content_sha256
            inventory_evidence_identity = $sourceInventoryEvidence
        }
        status = 'PRE_MUTATION_INTENT_DURABLE'
    }
    $journalIdentity = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath $journalPath -Record $journal -DeadlineUtcTicks $DeadlineUtcTicks
    return [ordered]@{
        before_evidence_identity = $beforeEvidenceIdentity
        journal_identity = $journalIdentity
        journal_record = $journal
        protected_inventory_evidence = $protectedInventoryEvidence
        replacement_identity = $replacementIdentity
        source_inventory_evidence = $sourceInventoryEvidence
    }
}

function Move-MrieActivationRetainedCandidateToRecoveryQuarantine {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$SourcePath,
        [Parameter(Mandatory = $true)][string]$DestinationPath,
        [Parameter(Mandatory = $true)][string]$ExpectedContentSha256,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'RECOVERY_RETAINED_CANDIDATE_CARRY_FORWARD'
    foreach ($path in @($SourcePath,$DestinationPath)) { Assert-MrieExactProjectDescendant -ProjectRoot $ProjectRoot -LiteralPath $path }
    if (-not [IO.Directory]::Exists($SourcePath)) { Throw-MrieActivationFault -Code 'RECOVERY_RETAINED_CANDIDATE_CARRY_SOURCE_ABSENT' }
    if ($SourcePath -cne $DestinationPath -and ([IO.Directory]::Exists($DestinationPath) -or [IO.File]::Exists($DestinationPath))) {
        Throw-MrieActivationFault -Code 'RECOVERY_RETAINED_CANDIDATE_CARRY_DESTINATION_COLLISION'
    }
    $before = Get-MrieActivationCandidateBinding -ProjectRoot $ProjectRoot -BaseContainer $SourcePath -DeadlineUtcTicks $DeadlineUtcTicks
    if ($before.content_sha256 -cne $ExpectedContentSha256) { Throw-MrieActivationFault -Code 'RECOVERY_RETAINED_CANDIDATE_CARRY_SOURCE_DRIFT' }
    if ($SourcePath -cne $DestinationPath) { [IO.Directory]::Move($SourcePath, $DestinationPath) }
    $after = Get-MrieActivationCandidateBinding -ProjectRoot $ProjectRoot -BaseContainer $DestinationPath -DeadlineUtcTicks $DeadlineUtcTicks
    if ($after.content_sha256 -cne $ExpectedContentSha256) { Throw-MrieActivationFault -Code 'RECOVERY_RETAINED_CANDIDATE_CARRY_READBACK_DRIFT' }
    return [ordered]@{
        content_sha256 = [string]$after.content_sha256
        destination_path = $DestinationPath
        operation = $(if ($SourcePath -ceq $DestinationPath) { 'ALREADY_AT_CURRENT_RECOVERY_QUARANTINE' } else { 'ATOMIC_DIRECTORY_MOVE_TO_CURRENT_RECOVERY_QUARANTINE' })
        source_path = $SourcePath
    }
}

function Invoke-MrieActivationRollbackToOriginal {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$OriginJournal,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$OriginPlan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][string]$RecoveryQuarantineBase,
        [Parameter(Mandatory = $true)][string]$RecoveryQuarantineConfig,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [System.Collections.IDictionary]$PredecessorEvidence,
        [string]$RetainedCandidateSourcePath
    )
    Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_START"
    $projectRoot = [string]$Context.project_root
    $paths = $OriginJournal.canonical_paths
    $canonicalBase = [string]$paths.canonical_base_container
    $canonicalConfig = [string]$paths.canonical_pyvenv_cfg
    $candidateBase = [string]$paths.candidate_base_container
    $backupPath = [string]$paths.backup_path
    $beforeEvidencePath = [string]$paths.before_image_evidence_path
    $replacementPath = [string]$paths.replacement_path
    $beforeMetadata = $OriginJournal.before_pyvenv_cfg_restorable_metadata
    $beforeSha256 = [string]$OriginJournal.before_pyvenv_cfg_identity.sha256
    $candidateSha256 = [string]$OriginJournal.source_candidate_identity.content_sha256
    $beforeEvidenceIdentity = Assert-MrieExactIdentity -LiteralPath $beforeEvidencePath -ExpectedSha256 $beforeSha256 -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeEvidenceIdentity.Add('path', $beforeEvidencePath)

    $stateBefore = [ordered]@{
        backup_exists = [IO.File]::Exists($backupPath)
        candidate_source_exists = [IO.Directory]::Exists($candidateBase)
        canonical_base_exists = [IO.Directory]::Exists($canonicalBase)
        canonical_config_sha256 = $(if ([IO.File]::Exists($canonicalConfig)) { Get-MrieSupplyFileSha256 -LiteralPath $canonicalConfig -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks } else { $null })
        replacement_exists = [IO.File]::Exists($replacementPath)
    }
    if (-not [IO.File]::Exists($canonicalConfig)) { Throw-MrieActivationFault -Code "RECOVERY_CANONICAL_CONFIG_ABSENT" }

    $configRecoveryOperation = 'CONFIG_ALREADY_ORIGINAL'
    if ([string]$stateBefore.canonical_config_sha256 -cne $beforeSha256) {
        Assert-MrieActivationDeadline -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_CONFIG_RESTORE"
        if ([IO.File]::Exists($backupPath)) {
            $null = Restore-MriePyvenvConfigFromBeforeImage -BackupPath $backupPath -CanonicalPath $canonicalConfig -QuarantinePath $RecoveryQuarantineConfig -RestorableMetadata $beforeMetadata -DeadlineUtcTicks $DeadlineUtcTicks
            $configRecoveryOperation = 'ATOMIC_RESTORE_FROM_ACTIVATION_BACKUP'
        }
        else {
            $recoverySource = [IO.Path]::Combine([string]$Context.temp_root, 'pyvenv.cfg.recovery-source')
            $sourceBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $beforeEvidencePath -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks -Stage "RECOVERY_BEFORE_EVIDENCE_READ"
            Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $recoverySource -Bytes $sourceBytes
            $null = Restore-MriePyvenvConfigFromBeforeImage -BackupPath $recoverySource -CanonicalPath $canonicalConfig -QuarantinePath $RecoveryQuarantineConfig -RestorableMetadata $beforeMetadata -DeadlineUtcTicks $DeadlineUtcTicks
            $configRecoveryOperation = 'ATOMIC_RESTORE_FROM_DURABLE_BEFORE_EVIDENCE'
        }
    }
    else {
        $null = Set-MrieActivationRestorableFileMetadata -LiteralPath $canonicalConfig -Metadata $beforeMetadata -DeadlineUtcTicks $DeadlineUtcTicks
    }
    $configFinalMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $canonicalConfig -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieActivationRestorableMetadataEqual -Before $beforeMetadata -After $configFinalMetadata

    if ([string]::IsNullOrEmpty($RetainedCandidateSourcePath)) {
        $observedSources = [Collections.Generic.List[string]]::new()
        foreach ($location in @($candidateBase,$canonicalBase,[string]$paths.quarantine_base_container)) {
            if ([IO.Directory]::Exists($location) -and -not $observedSources.Contains($location)) { $observedSources.Add($location) }
        }
        if ($observedSources.Count -ne 1) { Throw-MrieActivationFault -Code 'RECOVERY_RETAINED_CANDIDATE_SOURCE_NOT_EXACTLY_ONE' }
        $RetainedCandidateSourcePath = $observedSources[0]
    }
    $carryForward = Move-MrieActivationRetainedCandidateToRecoveryQuarantine -ProjectRoot $projectRoot -SourcePath $RetainedCandidateSourcePath -DestinationPath $RecoveryQuarantineBase -ExpectedContentSha256 $candidateSha256 -DeadlineUtcTicks $DeadlineUtcTicks
    $baseRecoveryOperation = [string]$carryForward.operation

    $candidateLocations = [Collections.Generic.List[string]]::new()
    foreach ($location in @($candidateBase,$canonicalBase,[string]$paths.quarantine_base_container,$RecoveryQuarantineBase,$RetainedCandidateSourcePath)) {
        if (-not [string]::IsNullOrEmpty($location) -and -not $candidateLocations.Contains($location)) { $candidateLocations.Add($location) }
    }
    if ($null -ne $PredecessorEvidence -and $PredecessorEvidence.recovery_paths -is [Collections.IDictionary]) {
        $predecessorQuarantine = [string]$PredecessorEvidence.recovery_paths.quarantine_base_container
        if (-not [string]::IsNullOrEmpty($predecessorQuarantine) -and -not $candidateLocations.Contains($predecessorQuarantine)) { $candidateLocations.Add($predecessorQuarantine) }
    }
    $retainedCandidates = [Collections.Generic.List[object]]::new()
    foreach ($location in $candidateLocations) {
        if ([IO.Directory]::Exists($location)) {
            Assert-MrieExactProjectDescendant -ProjectRoot $projectRoot -LiteralPath $location
            $binding = Get-MrieActivationCandidateBinding -ProjectRoot $projectRoot -BaseContainer $location -DeadlineUtcTicks $DeadlineUtcTicks
            if ($binding.content_sha256 -cne $candidateSha256) { Throw-MrieActivationFault -Code "RECOVERY_RETAINED_CANDIDATE_CONTENT_MISMATCH" }
            $retainedCandidates.Add([ordered]@{ content_sha256 = [string]$binding.content_sha256; path = $location })
        }
    }
    if ($retainedCandidates.Count -ne 1) { Throw-MrieActivationFault -Code "RECOVERY_RETAINED_CANDIDATE_LOCATION_NOT_EXACTLY_ONE" }
    if ([IO.Directory]::Exists($canonicalBase) -or [IO.File]::Exists($canonicalBase)) { Throw-MrieActivationFault -Code "RECOVERY_CANONICAL_BASE_STILL_PRESENT" }
    $configFinalIdentity = Assert-MrieExactIdentity -LiteralPath $canonicalConfig -ExpectedSha256 $beforeSha256 -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $protectedAfter = Get-MrieActivationProtectedVenvIdentity -ProjectRoot $projectRoot -VenvRoot ([string]$Context.canonical_venv_root) -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieActivationProtectedVenvIdentityUnchanged -Before $OriginJournal.protected_venv_before_identity -After $protectedAfter
    return [ordered]@{
        base_recovery_operation = $baseRecoveryOperation
        before_image_evidence_identity = $beforeEvidenceIdentity
        config_recovery_operation = $configRecoveryOperation
        final_canonical_config_identity = $configFinalIdentity
        final_canonical_config_restorable_metadata = $configFinalMetadata
        final_protected_venv_identity = Get-MrieActivationProtectedVenvCompactBinding -Identity $protectedAfter
        retained_candidate = $retainedCandidates[0]
        retained_candidate_carry_forward = $carryForward
        state_before_recovery = $stateBefore
        status = 'CANONICAL_ROLLBACK_AND_QUARANTINE_PROVED'
    }
}

function Invoke-MrieDisposableControlledFailure {
    param([string]$Scenario, [string]$Stage)
    if ($Scenario -ceq $Stage) {
        Throw-MrieActivationFault -Code ("CONTROLLED_DISPOSABLE_FAILURE_" + $Stage)
    }
}

function Get-MrieActivationDisposableEntryClockContext {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan)
    return [ordered]@{
        action_id = [string]$Plan.action_id
        attempt_count = [int64]$Plan.attempt_count
        entry_clock_acceptance = $Plan.entry_clock_acceptance
        entry_clock_marker = $Plan.entry_clock_marker
        entrypoint_sha256 = [string]$Plan.entrypoint_sha256
        evidence_root = [string]$Plan.entry_clock_evidence_root
        mode = [string]$Plan.entry_clock_mode
        plan_sha256 = [string]$Plan.entry_clock_plan_sha256
        project_root = [string]$Plan.project_root
        transport_source_sha256 = [string]$Plan.transport_source_sha256
    }
}

function Invoke-MrieDisposableActivationScenario {
    param(
        [System.Collections.IDictionary]$Plan,
        [string]$TemplateBase,
        [string]$Scenario,
        [string]$ScenarioRoot,
        [int64]$DeadlineUtcTicks
    )
    $entryClockContext = Get-MrieActivationDisposableEntryClockContext -Plan $Plan
    $null = Assert-MrieSupplyEntryClockEvidenceBinding -Context $entryClockContext -DeadlineUtcTicks $DeadlineUtcTicks
    $projectRoot = [string]$Plan.project_root
    $venvRoot = [IO.Path]::Combine($ScenarioRoot, 'venv')
    $inputRoot = [IO.Path]::Combine($ScenarioRoot, 'input')
    $evidenceRoot = [IO.Path]::Combine($ScenarioRoot, 'evidence')
    $rollbackRoot = [IO.Path]::Combine($ScenarioRoot, 'rollback')
    $quarantineRoot = [IO.Path]::Combine($ScenarioRoot, 'quarantine')
    foreach ($directory in @($ScenarioRoot,$venvRoot,$inputRoot,$evidenceRoot,$rollbackRoot,$quarantineRoot)) {
        New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $directory
    }
    $candidateBase = [IO.Path]::Combine($inputRoot, '_base')
    Copy-MrieSupplyTreeCreateOnce -ProjectRoot $projectRoot -SourceRoot $TemplateBase -DestinationRoot $candidateBase -DeadlineUtcTicks $DeadlineUtcTicks
    $configPath = [IO.Path]::Combine($venvRoot, 'pyvenv.cfg')
    $initialBytes = [Text.UTF8Encoding]::new($false, $true).GetBytes("home = disposable-before" + [char]10)
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $configPath -Bytes $initialBytes
    $beforeMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $configPath -DeadlineUtcTicks $DeadlineUtcTicks
    $replacementPath = [IO.Path]::Combine($evidenceRoot, 'pyvenv.cfg.replacement')
    $replacementBytes = [Text.UTF8Encoding]::new($false, $true).GetBytes("home = disposable-after" + [char]10)
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $replacementPath -Bytes $replacementBytes
    $backupPath = [IO.Path]::Combine($rollbackRoot, 'pyvenv.cfg.before-image')
    $quarantineConfig = [IO.Path]::Combine($quarantineRoot, 'pyvenv.cfg.replacement')
    $publishedBase = [IO.Path]::Combine($venvRoot, '_base')
    $quarantineBase = [IO.Path]::Combine($quarantineRoot, '_base')
    $scenarioTerminalPath = [IO.Path]::Combine($evidenceRoot, 'scenario-terminal.json')
    $faultObserved = 'NONE'
    $seamHits = [Collections.Generic.List[string]]::new()
    try {
        Assert-MrieActivationMutationAdmissionBudget -Stage ("DISPOSABLE_" + $Scenario + "_DELTA1")
        Publish-MrieCpythonBaseCreateOnce -CandidateBaseContainer $candidateBase -CanonicalBaseContainer $publishedBase
        Invoke-MrieDisposableControlledFailure -Scenario $Scenario -Stage 'AFTER_DELTA1'
        Assert-MrieActivationMutationAdmissionBudget -Stage ("DISPOSABLE_" + $Scenario + "_DELTA2")
        Replace-MriePyvenvConfigAtomic -ReplacementPath $replacementPath -CanonicalPath $configPath -BackupPath $backupPath
        Invoke-MrieDisposableControlledFailure -Scenario $Scenario -Stage 'AFTER_DELTA2'
        Invoke-MrieDisposableControlledFailure -Scenario $Scenario -Stage 'BEFORE_CONFIG_RESTORE'
    }
    catch {
        if ([string]$_.Exception.Message -cnotmatch '^MRIE_CPYTHON_ACTIVATION_FAULT:CONTROLLED_DISPOSABLE_FAILURE_') { throw }
        $faultObserved = Get-MrieActivationFaultCode -ErrorRecord $_
        $seamHits.Add($faultObserved)
    }

    [int64]$recoveryAttempt = 0
    $recoveryComplete = $false
    while (-not $recoveryComplete) {
        $recoveryAttempt += 1
        if ($recoveryAttempt -gt 5) { Throw-MrieActivationFault -Code "DISPOSABLE_RECOVERY_ATTEMPT_LIMIT" }
        try {
            if ($Scenario -ceq 'REPEATED_RECOVERY_INTERRUPTION' -and $recoveryAttempt -eq 1) {
                Throw-MrieActivationFault -Code "CONTROLLED_DISPOSABLE_FAILURE_RECOVERY_ATTEMPT_1"
            }
            $configHash = Get-MrieSupplyFileSha256 -LiteralPath $configPath -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
            if ($configHash -cne [string]$beforeMetadata.sha256) {
                if (-not [IO.File]::Exists($backupPath)) { Throw-MrieActivationFault -Code "DISPOSABLE_BACKUP_REQUIRED_FOR_RESTORE" }
                $null = Restore-MriePyvenvConfigFromBeforeImage -BackupPath $backupPath -CanonicalPath $configPath -QuarantinePath $quarantineConfig -RestorableMetadata $beforeMetadata -DeadlineUtcTicks $DeadlineUtcTicks
            }
            else {
                $null = Set-MrieActivationRestorableFileMetadata -LiteralPath $configPath -Metadata $beforeMetadata -DeadlineUtcTicks $DeadlineUtcTicks
            }
            if (
                $Scenario -ceq 'AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE' -and
                -not $seamHits.Contains('CONTROLLED_DISPOSABLE_FAILURE_AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE')
            ) { Throw-MrieActivationFault -Code "CONTROLLED_DISPOSABLE_FAILURE_AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE" }
            if ($Scenario -ceq 'REPEATED_RECOVERY_INTERRUPTION' -and $recoveryAttempt -eq 2) {
                Throw-MrieActivationFault -Code "CONTROLLED_DISPOSABLE_FAILURE_RECOVERY_ATTEMPT_2"
            }
            if ([IO.Directory]::Exists($publishedBase)) {
                $null = Move-MrieActivationRetainedCandidateToRecoveryQuarantine -ProjectRoot $projectRoot -SourcePath $publishedBase -DestinationPath $quarantineBase -ExpectedContentSha256 ([string]$Plan.expected_candidate_content_sha256) -DeadlineUtcTicks $DeadlineUtcTicks
            }
            if (
                $Scenario -ceq 'AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK' -and
                -not $seamHits.Contains('CONTROLLED_DISPOSABLE_FAILURE_AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK')
            ) { Throw-MrieActivationFault -Code "CONTROLLED_DISPOSABLE_FAILURE_AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK" }
            $recoveryComplete = $true
        }
        catch {
            if ([string]$_.Exception.Message -cnotmatch '^MRIE_CPYTHON_ACTIVATION_FAULT:CONTROLLED_DISPOSABLE_FAILURE_') { throw }
            $faultObserved = Get-MrieActivationFaultCode -ErrorRecord $_
            $seamHits.Add($faultObserved)
        }
    }

    $finalMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $configPath -DeadlineUtcTicks $DeadlineUtcTicks
    Assert-MrieActivationRestorableMetadataEqual -Before $beforeMetadata -After $finalMetadata
    if ([IO.Directory]::Exists($publishedBase) -or (Get-MrieSupplyFileSha256 -LiteralPath $configPath -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks) -cne [string]$beforeMetadata.sha256) {
        Throw-MrieActivationFault -Code "DISPOSABLE_FINAL_ROLLBACK_STATE_MISMATCH"
    }
    $retainedBase = $(if ([IO.Directory]::Exists($quarantineBase)) { $quarantineBase } else { $candidateBase })
    if ($Scenario -ceq 'THREE_HOP_RECOVERY_CARRY_FORWARD') {
        foreach ($hop in 2..3) {
            $hopParent = [IO.Path]::Combine($quarantineRoot, ('recovery-hop-{0:D2}' -f $hop))
            New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $hopParent
            $hopDestination = [IO.Path]::Combine($hopParent, '_base')
            $null = Move-MrieActivationRetainedCandidateToRecoveryQuarantine -ProjectRoot $projectRoot -SourcePath $retainedBase -DestinationPath $hopDestination -ExpectedContentSha256 ([string]$Plan.expected_candidate_content_sha256) -DeadlineUtcTicks $DeadlineUtcTicks
            try { Throw-MrieActivationFault -Code ("CONTROLLED_DISPOSABLE_FAILURE_AFTER_RECOVERY_HOP_" + $hop) }
            catch {
                if ([string]$_.Exception.Message -cnotmatch '^MRIE_CPYTHON_ACTIVATION_FAULT:CONTROLLED_DISPOSABLE_FAILURE_') { throw }
                $seamHits.Add((Get-MrieActivationFaultCode -ErrorRecord $_))
            }
            $retainedBase = $hopDestination
        }
        if ([IO.Directory]::Exists($quarantineBase)) { Throw-MrieActivationFault -Code 'DISPOSABLE_THREE_HOP_STALE_FIRST_QUARANTINE_REMAINED' }
    }
    $bindingRetained = Get-MrieActivationCandidateBinding -ProjectRoot $projectRoot -BaseContainer $retainedBase -DeadlineUtcTicks $DeadlineUtcTicks
    if ($bindingRetained.content_sha256 -cne [string]$Plan.expected_candidate_content_sha256) { Throw-MrieActivationFault -Code "DISPOSABLE_RETAINED_CONTENT_DRIFT" }
    $scenarioRecord = [ordered]@{
        before_pyvenv_cfg_restorable_metadata = $beforeMetadata
        candidate_content_sha256 = [string]$bindingRetained.content_sha256
        canonical_base_absent = $true
        canonical_config_restorable_metadata_final = $finalMetadata
        controlled_fault_observed = $faultObserved
        recovery_attempt_count = $recoveryAttempt
        scenario = $Scenario
        seam_hits = @($seamHits.ToArray())
        status = 'DISPOSABLE_SCENARIO_RECOVERY_PROVED'
    }
    $durableTerminalReconciled = $false
    $terminalFailureStage = $(if ($Scenario -cin @(
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
    )) { $Scenario } else { 'NONE' })
    try {
        $scenarioTerminal = Write-MrieActivationTerminal -ProjectRoot $projectRoot -TerminalPath $scenarioTerminalPath -Record $scenarioRecord -DeadlineUtcTicks $DeadlineUtcTicks -SyntheticFailureStage $terminalFailureStage
        $durableTerminalReconciled = $true
    }
    catch {
        if ([string]$_.Exception.Message -cnotmatch '^MRIE_CPYTHON_ACTIVATION_FAULT:CONTROLLED_DISPOSABLE_FAILURE_') { throw }
        $terminalFault = Get-MrieActivationFaultCode -ErrorRecord $_
        $seamHits.Add($terminalFault)
        if ($terminalFailureStage -cin @('BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION')) {
            if ([IO.File]::Exists($scenarioTerminalPath)) { Throw-MrieActivationFault -Code 'DISPOSABLE_PREPUBLICATION_FAILURE_LEFT_STALE_TERMINAL' }
        }
        else {
            if (-not [IO.File]::Exists($scenarioTerminalPath)) { Throw-MrieActivationFault -Code 'DISPOSABLE_POSTPUBLICATION_TERMINAL_MISSING' }
            $terminalReadback = Read-MrieSupplyBoundedFileBytes -LiteralPath $scenarioTerminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage "DISPOSABLE_TERMINAL_COMMIT_RECONCILIATION"
            $expectedTerminalBytes = ConvertTo-MrieCanonicalJsonBytes -Value $scenarioRecord -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
            $terminalRecord = ConvertFrom-MrieCanonicalJson -Bytes $terminalReadback -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
            if (
                (Get-MrieSupplySha256 -Bytes $terminalReadback) -cne (Get-MrieSupplySha256 -Bytes $expectedTerminalBytes) -or
                $terminalRecord.status -cne 'DISPOSABLE_SCENARIO_RECOVERY_PROVED' -or
                $terminalRecord.status -ceq 'CANONICAL_ACTIVATION_CANDIDATE'
            ) { Throw-MrieActivationFault -Code 'DISPOSABLE_POSTPUBLICATION_TERMINAL_RECONCILIATION_FAILED' }
            $durableTerminalReconciled = $true
        }
    }
    return [ordered]@{
        candidate_content_sha256 = [string]$bindingRetained.content_sha256
        durable_terminal_reconciled = $durableTerminalReconciled
        final_metadata_sha256 = Get-MrieSupplySha256 -Bytes (ConvertTo-MrieCanonicalJsonBytes -Value $finalMetadata -MaximumBytes 1048576)
        recovery_attempt_count = $recoveryAttempt
        scenario = $Scenario
        seam_hits = @($seamHits.ToArray())
        status = 'DISPOSABLE_SCENARIO_RECOVERY_PROVED'
        terminal_path = $(if ([IO.File]::Exists($scenarioTerminalPath)) { $scenarioTerminalPath } else { $null })
    }
}

function Invoke-MrieSharedCanonicalPathSyntheticScenario {
    param(
        [System.Collections.IDictionary]$Plan,
        [string]$TemplateBase,
        [string]$Scenario,
        [string]$ScenarioRoot,
        [int64]$DeadlineUtcTicks
    )
    $entryClockContext = Get-MrieActivationDisposableEntryClockContext -Plan $Plan
    $null = Assert-MrieSupplyEntryClockEvidenceBinding -Context $entryClockContext -DeadlineUtcTicks $DeadlineUtcTicks
    $projectRoot = [string]$Plan.project_root
    $sharedRoot = [IO.Path]::Combine($ScenarioRoot, 'shared-canonical-path')
    $venvRoot = [IO.Path]::Combine($sharedRoot, 'venv')
    $scriptsRoot = [IO.Path]::Combine($venvRoot, 'Scripts')
    $libRoot = [IO.Path]::Combine($venvRoot, 'Lib')
    $dependencySite = [IO.Path]::Combine($libRoot, 'site-packages')
    $candidateRoot = [IO.Path]::Combine($sharedRoot, 'candidate')
    $candidateBase = [IO.Path]::Combine($candidateRoot, '_base')
    $evidenceRoot = [IO.Path]::Combine($sharedRoot, 'evidence')
    $tempRoot = [IO.Path]::Combine($sharedRoot, 'temp')
    $rollbackRoot = [IO.Path]::Combine($sharedRoot, 'rollback')
    $quarantineRoot = [IO.Path]::Combine($sharedRoot, 'quarantine')
    foreach ($directory in @($sharedRoot,$venvRoot,$scriptsRoot,$libRoot,$dependencySite,$candidateRoot,$evidenceRoot,$tempRoot,$rollbackRoot,$quarantineRoot)) {
        New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $directory
    }
    Copy-MrieSupplyTreeCreateOnce -ProjectRoot $projectRoot -SourceRoot $TemplateBase -DestinationRoot $candidateBase -DeadlineUtcTicks $DeadlineUtcTicks
    $launcherSource = [IO.Path]::Combine($candidateBase, 'python.exe')
    $launcherBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $launcherSource -MaximumBytes 16777216 -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SYNTHETIC_SHARED_PATH_LAUNCHER_FIXTURE_READ'
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine($scriptsRoot, 'python.exe')) -Bytes $launcherBytes
    $canonicalConfig = [IO.Path]::Combine($venvRoot, 'pyvenv.cfg')
    $beforeBytes = [Text.UTF8Encoding]::new($false, $true).GetBytes('home = shared-path-before' + [char]10)
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $canonicalConfig -Bytes $beforeBytes
    $beforeSha256 = Get-MrieSupplySha256 -Bytes $beforeBytes
    $beforeIdentity = Assert-MrieExactIdentity -LiteralPath $canonicalConfig -ExpectedSha256 $beforeSha256 -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
    $beforeMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $canonicalConfig -DeadlineUtcTicks $DeadlineUtcTicks
    $candidateBinding = Get-MrieActivationCandidateBinding -ProjectRoot $projectRoot -BaseContainer $candidateBase -DeadlineUtcTicks $DeadlineUtcTicks
    $protectedIdentity = Get-MrieActivationProtectedVenvIdentity -ProjectRoot $projectRoot -VenvRoot $venvRoot -DeadlineUtcTicks $DeadlineUtcTicks
    $replacementBytes = Get-MrieReplacementPyvenvConfigBytes
    $replacementSha256 = Get-MrieSupplySha256 -Bytes $replacementBytes
    $scenarioHash = Get-MrieSupplySha256 -Bytes ([Text.UTF8Encoding]::new($false, $true).GetBytes($Scenario))
    $scenarioActionId = 'R97SHARED-' + $scenarioHash.Substring(0, 16)
    $placeholderIdentity = [ordered]@{ path = $candidateBase; sha256 = [string]$candidateBinding.content_sha256 }
    $syntheticPlan = [ordered]@{
        accepted_candidate_action_id = $scenarioActionId
        accepted_candidate_attempt_count = [int64]1
        accepted_candidate_content_sha256 = [string]$candidateBinding.content_sha256
        accepted_candidate_supply_terminal_sha256 = [string]$candidateBinding.content_sha256
        accepted_provenance_sha256 = [string]$candidateBinding.content_sha256
        action_id = $scenarioActionId
        activation_operation = 'NORMAL_ACTIVATION'
        attempt_count = [int64]1
        expected_pyvenv_cfg_before_sha256 = $beforeSha256
        mode = 'CANONICAL_ACTIVATION'
        replacement_pyvenv_cfg_sha256 = $replacementSha256
        schema_version = $script:MrieActivationPlanSchema
        synthetic_shared_path_scenario = $Scenario
    }
    $planPath = [IO.Path]::Combine($evidenceRoot, 'synthetic-shared-activation.plan.json')
    $planBytes = ConvertTo-MrieCanonicalJsonBytes -Value $syntheticPlan -MaximumBytes 1048576
    Write-MrieActivationCreateOnceFile -ProjectRoot $projectRoot -LiteralPath $planPath -Bytes $planBytes
    $planSha256 = Get-MrieSupplySha256 -Bytes $planBytes
    $context = [ordered]@{
        action_id = $scenarioActionId
        activation_executor_sha256 = [string]$Plan.activation_executor_sha256
        attempt_count = [int64]1
        canonical_base_container = [IO.Path]::Combine($venvRoot, '_base')
        canonical_pyvenv_cfg = $canonicalConfig
        canonical_venv_root = $venvRoot
        child_process_creation = 'PROHIBITED'
        entrypoint_sha256 = [string]$Plan.entrypoint_sha256
        evidence_root = $evidenceRoot
        mode = 'CANONICAL_ACTIVATION'
        mutation_admission_floor_seconds = [int64]$Plan.mutation_admission_floor_seconds
        namespace_root = $sharedRoot
        plan_path = $planPath
        plan_sha256 = $planSha256
        project_root = $projectRoot
        quarantine_root = $quarantineRoot
        recovery_finalization_deadline_seconds = [int64]$Plan.recovery_finalization_deadline_seconds
        rollback_root = $rollbackRoot
        schema_version = 'mrie.phase3d.cpython-supply-bootstrap-context.v1'
        supply_executor_sha256 = [string]$Plan.supply_executor_sha256
        temp_root = $tempRoot
        transport_source_sha256 = [string]$Plan.transport_source_sha256
    }
    $acceptedCandidate = [ordered]@{
        acceptance_identity = $placeholderIdentity
        binding = $candidateBinding
        bootstrap_terminal_identity = $placeholderIdentity
        candidate_base_container = $candidateBase
        supply_terminal_identity = $placeholderIdentity
        transport_terminal_identity = $placeholderIdentity
    }
    $preflight = [ordered]@{
        before_identity = $beforeIdentity
        before_restorable_metadata = $beforeMetadata
        canonical_base_container = [string]$context.canonical_base_container
        canonical_pyvenv_cfg = $canonicalConfig
        protected_venv_identity = $protectedIdentity
        replacement_bytes = $replacementBytes
    }
    $harness = [ordered]@{
        accepted_candidate = $acceptedCandidate
        entry_clock_context = $entryClockContext
        failure_stage = $(if ($Scenario -ceq 'SUCCESS') { 'NONE' } else { $Scenario })
        preflight = $preflight
        synthetic_scope = 'ISOLATED_RULE97_SHARED_CANONICAL_PATH'
    }
    $observedPrimary = $null
    $result = $null
    try {
        $result = Invoke-MriePhase3dCpythonCanonicalActivation -Plan $syntheticPlan -Context $context -DeadlineUtcTicks $DeadlineUtcTicks -SyntheticHarness $harness
    }
    catch {
        $observedPrimary = Get-MrieActivationFaultCode -ErrorRecord $_
        if ($observedPrimary -cne ('CONTROLLED_DISPOSABLE_FAILURE_' + $Scenario)) { throw }
    }
    $terminalPath = [IO.Path]::Combine($evidenceRoot, 'activation-terminal.json')
    if (-not [IO.File]::Exists($terminalPath)) { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_PATH_TERMINAL_MISSING' }
    $terminalBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $terminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $DeadlineUtcTicks -Stage 'SYNTHETIC_SHARED_PATH_TERMINAL_READ'
    $terminalRecord = ConvertFrom-MrieCanonicalJson -Bytes $terminalBytes -MaximumBytes $script:MrieActivationMaximumEvidenceBytes
    $commitExpected = $Scenario -cin @('SUCCESS','AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK')
    if ($commitExpected) {
        if (
            $terminalRecord.status -cne 'CANONICAL_ACTIVATION_CANDIDATE' -or
            $terminalRecord.durable_activation_commit -ne $true -or
            -not [IO.Directory]::Exists([string]$context.canonical_base_container)
        ) { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_PATH_DURABLE_COMMIT_NOT_PROVED' }
    }
    else {
        if (
            $terminalRecord.status -cne 'FAIL_CLOSED' -or
            [IO.Directory]::Exists([string]$context.canonical_base_container) -or
            (Get-MrieSupplyFileSha256 -LiteralPath $canonicalConfig -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks) -cne $beforeSha256 -or
            -not [IO.Directory]::Exists([IO.Path]::Combine($quarantineRoot, '_base'))
        ) { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_PATH_FAIL_CLOSED_ROLLBACK_NOT_PROVED' }
    }
    return [ordered]@{
        canonical_path_outcome = $(if ($commitExpected) { 'DURABLE_SYNTHETIC_COMMIT_CANDIDATE' } else { 'FAIL_CLOSED_WITH_ROLLBACK_AND_QUARANTINE' })
        controlled_primary_fault = $observedPrimary
        mutation_journal_path = [IO.Path]::Combine($evidenceRoot, 'activation-mutation-journal.json')
        scenario = $Scenario
        shared_function = 'Invoke-MriePhase3dCpythonCanonicalActivation'
        status = 'SHARED_CANONICAL_PATH_SCENARIO_PROVED'
        terminal_path = $terminalPath
        terminal_sha256 = Get-MrieSupplySha256 -Bytes $terminalBytes
    }
}

function Invoke-MriePhase3dCpythonDisposableActivationProof {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan)
    Assert-MrieActivationExactKeys -Record $Plan -Expected @(
        'action_id','activation_executor_sha256','attempt_count','candidate_base_container','disposable_root','entrypoint_sha256',
        'entry_clock_acceptance','entry_clock_evidence_root','entry_clock_marker','entry_clock_mode','entry_clock_plan_sha256',
        'expected_candidate_content_sha256','project_root','recovery_deadline_elapsed_milliseconds',
        'mutation_admission_floor_seconds','recovery_finalization_deadline_seconds','schema_version',
        'supply_executor_sha256','synthetic_matrix_profile','transport_source_sha256','work_deadline_elapsed_milliseconds'
    ) -Code "DISPOSABLE_PROOF_PLAN_KEYS_INVALID"
    if (
        $Plan.schema_version -cne $script:MrieDisposableProofPlanSchema -or
        $Plan.synthetic_matrix_profile -cne 'FULL_RULE96_FAILURE_MATRIX_V1' -or
        $Plan.entry_clock_mode -cnotin @('SYNTHETIC_REHEARSAL','PREACTIVATION_SUPPLY')
    ) { Throw-MrieActivationFault -Code "DISPOSABLE_PROOF_SCHEMA_OR_MATRIX_PROFILE_INVALID" }
    foreach ($key in @('attempt_count','recovery_deadline_elapsed_milliseconds','work_deadline_elapsed_milliseconds')) { Assert-MrieExactInteger -Value $Plan[$key] }
    Assert-MrieSupplySha256Text -Value $Plan.expected_candidate_content_sha256 -Code "DISPOSABLE_PROOF_CONTENT_HASH_INVALID"
    foreach ($hashKey in @('activation_executor_sha256','entrypoint_sha256','supply_executor_sha256','transport_source_sha256')) {
        Assert-MrieSupplySha256Text -Value $Plan[$hashKey] -Code 'DISPOSABLE_PROOF_CODE_IDENTITY_INVALID'
    }
    [int64]$deadline = [int64]$Plan.work_deadline_elapsed_milliseconds
    if (
        $deadline -ne $script:MrieSupplyWorkDeadlineElapsedMilliseconds -or
        [int64]$Plan.recovery_deadline_elapsed_milliseconds -ne $script:MrieSupplyRecoveryDeadlineElapsedMilliseconds
    ) { Throw-MrieActivationFault -Code "DISPOSABLE_PROOF_DEADLINE_BINDING_INVALID" }
    Assert-MrieActivationDeadline -DeadlineUtcTicks $deadline -Stage "DISPOSABLE_PROOF_START"
    $projectRoot = [string]$Plan.project_root
    if ($projectRoot -cne $script:MrieActivationProjectRoot) { Throw-MrieActivationFault -Code "DISPOSABLE_PROOF_PROJECT_ROOT_INVALID" }
    $entryClockContext = Get-MrieActivationDisposableEntryClockContext -Plan $Plan
    $null = Assert-MrieSupplyEntryClockEvidenceBinding -Context $entryClockContext -DeadlineUtcTicks $deadline
    $disposableRoot = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.disposable_root)
    $candidateBase = Get-MrieCanonicalPath -LiteralPath ([string]$Plan.candidate_base_container)
    Assert-MrieExactProjectDescendant -ProjectRoot $projectRoot -LiteralPath $disposableRoot
    if (-not (Test-MrieSupplyDescendant -Root $disposableRoot -Candidate $candidateBase)) { Throw-MrieActivationFault -Code "DISPOSABLE_CANDIDATE_OUTSIDE_PROOF_ROOT" }
    $bindingBefore = Get-MrieActivationCandidateBinding -ProjectRoot $projectRoot -BaseContainer $candidateBase -DeadlineUtcTicks $deadline
    if ($bindingBefore.content_sha256 -cne [string]$Plan.expected_candidate_content_sha256) { Throw-MrieActivationFault -Code "DISPOSABLE_CANDIDATE_DRIFT" }

    $proofRoot = [IO.Path]::Combine($disposableRoot, 'activation-proof-matrix')
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath $proofRoot
    $scenarios = @(
        'SUCCESS','AFTER_DELTA1','AFTER_DELTA2','BEFORE_CONFIG_RESTORE',
        'AFTER_CONFIG_RESTORE_BEFORE_BASE_QUARANTINE',
        'AFTER_BASE_QUARANTINE_BEFORE_FINAL_READBACK',
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK',
        'REPEATED_RECOVERY_INTERRUPTION','THREE_HOP_RECOVERY_CARRY_FORWARD'
    )
    $results = [Collections.Generic.List[object]]::new()
    [int64]$index = 0
    foreach ($scenario in $scenarios) {
        $index += 1
        $scenarioRoot = [IO.Path]::Combine($proofRoot, ('scenario-{0:D2}-{1}' -f $index, $scenario.ToLowerInvariant().Replace('_','-')))
        $result = Invoke-MrieDisposableActivationScenario -Plan $Plan -TemplateBase $candidateBase -Scenario $scenario -ScenarioRoot $scenarioRoot -DeadlineUtcTicks $deadline
        if ($result.status -cne 'DISPOSABLE_SCENARIO_RECOVERY_PROVED') { Throw-MrieActivationFault -Code "DISPOSABLE_MATRIX_SCENARIO_NOT_PROVED" }
        $results.Add($result)
    }
    $sharedScenarios = @(
        'SUCCESS','AFTER_INTENT_JOURNAL','AFTER_DELTA1','AFTER_DELTA2',
        'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
        'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
    )
    $sharedResults = [Collections.Generic.List[object]]::new()
    [int64]$sharedIndex = 0
    foreach ($scenario in $sharedScenarios) {
        $sharedIndex += 1
        $scenarioRoot = [IO.Path]::Combine($proofRoot, ('shared-scenario-{0:D2}-{1}' -f $sharedIndex, $scenario.ToLowerInvariant().Replace('_','-')))
        $sharedResult = Invoke-MrieSharedCanonicalPathSyntheticScenario -Plan $Plan -TemplateBase $candidateBase -Scenario $scenario -ScenarioRoot $scenarioRoot -DeadlineUtcTicks $deadline
        if ($sharedResult.status -cne 'SHARED_CANONICAL_PATH_SCENARIO_PROVED') { Throw-MrieActivationFault -Code 'SHARED_CANONICAL_PATH_SCENARIO_NOT_PROVED' }
        $sharedResults.Add($sharedResult)
    }
    $manifest = [ordered]@{
        action_id = [string]$Plan.action_id
        attempt_count = [int64]$Plan.attempt_count
        candidate_content_sha256 = [string]$Plan.expected_candidate_content_sha256
        matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
        scenario_count = [int64]$results.Count
        scenarios = @($results.ToArray())
        schema_version = 'mrie.phase3d_cpython_disposable_activation_matrix.v1'
        shared_canonical_path_function = 'Invoke-MriePhase3dCpythonCanonicalActivation'
        shared_canonical_path_scenario_count = [int64]$sharedResults.Count
        shared_canonical_path_scenarios = @($sharedResults.ToArray())
        status = 'DISPOSABLE_ACTIVATION_FAILURE_MATRIX_CANDIDATE'
    }
    $manifestPath = [IO.Path]::Combine($proofRoot, 'disposable-activation-matrix.json')
    $manifestIdentity = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath $manifestPath -Record $manifest -DeadlineUtcTicks $deadline
    $terminalPath = [IO.Path]::Combine($proofRoot, 'disposable-activation-terminal.json')
    $record = [ordered]@{
        action_id = [string]$Plan.action_id
        attempt_count = [int64]$Plan.attempt_count
        candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
        content_sha256 = [string]$Plan.expected_candidate_content_sha256
        failure_matrix_identity = $manifestIdentity
        matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
        rollback_status = 'SHARED_SUCCESS_COMMIT_AND_FAILURE_ROLLBACK_PATHS_PROVED'
        schema_version = $script:MrieDisposableProofTerminalSchema
        status = 'DISPOSABLE_ACTIVATION_PROOF_CANDIDATE'
    }
    Add-MrieActivationAssuranceFields -Record $record
    $terminal = Write-MrieActivationTerminal -ProjectRoot $projectRoot -TerminalPath $terminalPath -Record $record -DeadlineUtcTicks $deadline
    return [ordered]@{
        failure_matrix_path = [string]$manifestIdentity.path
        failure_matrix_sha256 = [string]$manifestIdentity.sha256
        matrix_profile = 'FULL_RULE96_FAILURE_MATRIX_V1'
        rollback_status = 'SHARED_SUCCESS_COMMIT_AND_FAILURE_ROLLBACK_PATHS_PROVED'
        status = 'DISPOSABLE_ACTIVATION_PROOF_CANDIDATE'
        terminal_byte_count = [int64]$terminal.terminal_byte_count
        terminal_path = [string]$terminal.terminal_path
        terminal_sha256 = [string]$terminal.terminal_sha256
    }
}

function Invoke-MriePhase3dCpythonCanonicalActivation {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks,
        [System.Collections.IDictionary]$SyntheticHarness
    )
    if ($null -eq $SyntheticHarness) {
        $entryClockContext = $Context
    }
    else {
        Assert-MrieActivationExactKeys -Record $SyntheticHarness -Expected @('accepted_candidate','entry_clock_context','failure_stage','preflight','synthetic_scope') -Code 'SYNTHETIC_SHARED_ACTIVATION_HARNESS_KEYS_INVALID'
        if ($SyntheticHarness.entry_clock_context -isnot [Collections.IDictionary]) { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_ACTIVATION_CLOCK_CONTEXT_INVALID' }
        $entryClockContext = $SyntheticHarness.entry_clock_context
    }
    $entryClockEvidence = Assert-MrieSupplyEntryClockEvidenceBinding -Context $entryClockContext -DeadlineUtcTicks $DeadlineUtcTicks
    if ($null -eq $SyntheticHarness) {
        $accepted = Assert-MrieAcceptedPreactivationCandidate -Plan $Plan -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
        $preflight = Assert-MrieActivationPreflight -Plan $Plan -Context $Context -AcceptedCandidate $accepted -DeadlineUtcTicks $DeadlineUtcTicks
        $syntheticFailureStage = 'NONE'
    }
    else {
        if ($SyntheticHarness.synthetic_scope -cne 'ISOLATED_RULE97_SHARED_CANONICAL_PATH') { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_ACTIVATION_SCOPE_INVALID' }
        $accepted = $SyntheticHarness.accepted_candidate
        $preflight = $SyntheticHarness.preflight
        Assert-MrieActivationDirectFileIdentityCompleteness -Identity $preflight.before_identity
        Assert-MrieActivationRestorableMetadataCompleteness -Metadata $preflight.before_restorable_metadata
        $syntheticFailureStage = [string]$SyntheticHarness.failure_stage
        if ($syntheticFailureStage -cnotin @(
            'NONE','AFTER_INTENT_JOURNAL','AFTER_DELTA1','AFTER_DELTA2',
            'BEFORE_TERMINAL_CONSTRUCTION','BEFORE_TERMINAL_PUBLICATION',
            'AFTER_TERMINAL_PUBLICATION_BEFORE_FINAL_READBACK','AFTER_TERMINAL_FINAL_READBACK'
        )) { Throw-MrieActivationFault -Code 'SYNTHETIC_SHARED_ACTIVATION_FAILURE_STAGE_INVALID' }
    }
    $DRIFT_REFUSAL_BEFORE_MUTATION = $true
    if (-not $DRIFT_REFUSAL_BEFORE_MUTATION) { Throw-MrieActivationFault -Code "DRIFT_REFUSAL_BEFORE_MUTATION_REQUIRED" }
    $projectRoot = [string]$Context.project_root
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath ([string]$Context.rollback_root)
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath ([string]$Context.quarantine_root)
    $replacementPath = [IO.Path]::Combine([string]$Context.temp_root, 'pyvenv.cfg.replacement')
    $backupPath = [IO.Path]::Combine([string]$Context.rollback_root, 'pyvenv.cfg.before-image')
    $quarantineConfig = [IO.Path]::Combine([string]$Context.quarantine_root, 'pyvenv.cfg.replacement')
    $quarantineBase = [IO.Path]::Combine([string]$Context.quarantine_root, '_base')
    $terminalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'activation-terminal.json')
    # Every potentially long post-delta verification is cut off before the
    # recovery deadline, reserving 180 seconds for rollback/quarantine/readback.
    [int64]$finalizationDeadline = Get-MrieActivationPostMutationVerificationDeadlineElapsedMilliseconds
    $journalBundle = $null
    try {
        $immediate = $(if ($null -eq $SyntheticHarness) {
            Assert-MrieActivationImmediatePreMutationRecheck -Plan $Plan -Context $Context -AcceptedCandidate $accepted -EarlierPreflight $preflight -DeadlineUtcTicks $DeadlineUtcTicks
        } else {
            Assert-MrieActivationSyntheticImmediatePreMutationRecheck -AcceptedCandidate $accepted -EarlierPreflight $preflight -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
        })
        $accepted = $immediate.accepted_candidate
        $preflight = $immediate.preflight
        $journalBundle = New-MrieActivationNormalIntentJournal -Plan $Plan -Context $Context -AcceptedCandidate $accepted -Preflight $preflight -ReplacementPath $replacementPath -BackupPath $backupPath -QuarantineConfig $quarantineConfig -QuarantineBase $quarantineBase -TerminalPath $terminalPath -DeadlineUtcTicks $DeadlineUtcTicks
        Invoke-MrieDisposableControlledFailure -Scenario $syntheticFailureStage -Stage 'AFTER_INTENT_JOURNAL'
        $journalRecheck = $(if ($null -eq $SyntheticHarness) {
            Assert-MrieActivationImmediatePreMutationRecheck -Plan $Plan -Context $Context -AcceptedCandidate $accepted -EarlierPreflight $preflight -DeadlineUtcTicks $DeadlineUtcTicks
        } else {
            Assert-MrieActivationSyntheticImmediatePreMutationRecheck -AcceptedCandidate $accepted -EarlierPreflight $preflight -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
        })
        if (
            $journalRecheck.accepted_candidate.binding.content_sha256 -cne $journalBundle.journal_record.source_candidate_identity.content_sha256 -or
            $journalRecheck.preflight.before_identity.sha256 -cne $journalBundle.journal_record.before_pyvenv_cfg_identity.sha256 -or
            $journalRecheck.preflight.protected_venv_identity.protected_projection_inventory_sha256 -cne $journalBundle.journal_record.protected_venv_before_identity.protected_projection_inventory_sha256
        ) { Throw-MrieActivationFault -Code "PRE_MUTATION_JOURNAL_RECHECK_MISMATCH" }
        $accepted = $journalRecheck.accepted_candidate
        $preflight = $journalRecheck.preflight

        Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA1"
        Publish-MrieCpythonBaseCreateOnce -CandidateBaseContainer ([string]$accepted.candidate_base_container) -CanonicalBaseContainer ([string]$preflight.canonical_base_container)
        Invoke-MrieDisposableControlledFailure -Scenario $syntheticFailureStage -Stage 'AFTER_DELTA1'
        $stateAfterDelta1 = Get-MrieActivationMutationState -Preflight $preflight -CandidateBase ([string]$accepted.candidate_base_container) -ReplacementPath $replacementPath -BackupPath $backupPath -DeadlineUtcTicks $finalizationDeadline
        if (-not [bool]$stateAfterDelta1.canonical_base_exists -or [bool]$stateAfterDelta1.candidate_base_exists -or [bool]$stateAfterDelta1.backup_exists) {
            Throw-MrieActivationFault -Code "CANONICAL_DELTA1_OBSERVED_STATE_MISMATCH"
        }
        Assert-MrieActivationMutationAdmission -Context $Context -Stage "CANONICAL_DELTA2"
        Replace-MriePyvenvConfigAtomic -ReplacementPath $replacementPath -CanonicalPath ([string]$preflight.canonical_pyvenv_cfg) -BackupPath $backupPath
        Invoke-MrieDisposableControlledFailure -Scenario $syntheticFailureStage -Stage 'AFTER_DELTA2'
        $stateAfterDelta2 = Get-MrieActivationMutationState -Preflight $preflight -CandidateBase ([string]$accepted.candidate_base_container) -ReplacementPath $replacementPath -BackupPath $backupPath -DeadlineUtcTicks $finalizationDeadline
        if (
            -not [bool]$stateAfterDelta2.canonical_base_exists -or -not [bool]$stateAfterDelta2.backup_exists -or
            [bool]$stateAfterDelta2.replacement_exists -or
            [string]$stateAfterDelta2.canonical_config_sha256 -cne [string]$Plan.replacement_pyvenv_cfg_sha256
        ) { Throw-MrieActivationFault -Code "CANONICAL_DELTA2_OBSERVED_STATE_MISMATCH" }

        $published = Get-MrieActivationCandidateBinding -ProjectRoot $projectRoot -BaseContainer ([string]$preflight.canonical_base_container) -DeadlineUtcTicks $finalizationDeadline
        if ($published.content_sha256 -cne [string]$Plan.accepted_candidate_content_sha256) { Throw-MrieActivationFault -Code "CANONICAL_BASE_FINAL_IDENTITY_MISMATCH" }
        $canonicalConfigIdentity = Assert-MrieExactIdentity -LiteralPath ([string]$preflight.canonical_pyvenv_cfg) -ExpectedSha256 ([string]$Plan.replacement_pyvenv_cfg_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $finalizationDeadline
        $canonicalConfigMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath ([string]$preflight.canonical_pyvenv_cfg) -DeadlineUtcTicks $finalizationDeadline
        $backupIdentity = Assert-MrieExactIdentity -LiteralPath $backupPath -ExpectedSha256 ([string]$Plan.expected_pyvenv_cfg_before_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $finalizationDeadline
        $backupIdentity.Add('path', $backupPath)
        $backupMetadata = Get-MrieActivationRestorableFileMetadata -LiteralPath $backupPath -DeadlineUtcTicks $finalizationDeadline
        $protectedAfter = Get-MrieActivationProtectedVenvIdentity -ProjectRoot $projectRoot -VenvRoot ([string]$Context.canonical_venv_root) -DeadlineUtcTicks $finalizationDeadline
        Assert-MrieActivationProtectedVenvIdentityUnchanged -Before $preflight.protected_venv_identity -After $protectedAfter
        $publishedInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'published-candidate-inventory-after.json')) -Record $published.inventory -DeadlineUtcTicks $finalizationDeadline
        $protectedAfterEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'protected-venv-inventory-after.json')) -Record $protectedAfter.protected_projection_inventory -DeadlineUtcTicks $finalizationDeadline
        $rollbackInventory = Get-MrieSupplyTreeInventory -ProjectRoot $projectRoot -InventoryRoot ([string]$Context.rollback_root) -DeadlineUtcTicks $finalizationDeadline
        $rollbackInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'rollback-inventory-after.json')) -Record $rollbackInventory.record -DeadlineUtcTicks $finalizationDeadline
        $quarantineInventory = Get-MrieSupplyTreeInventory -ProjectRoot $projectRoot -InventoryRoot ([string]$Context.quarantine_root) -DeadlineUtcTicks $finalizationDeadline
        $quarantineInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'quarantine-inventory-after.json')) -Record $quarantineInventory.record -DeadlineUtcTicks $finalizationDeadline
        $finalMutationState = Get-MrieActivationMutationState -Preflight $preflight -CandidateBase ([string]$accepted.candidate_base_container) -ReplacementPath $replacementPath -BackupPath $backupPath -DeadlineUtcTicks $finalizationDeadline
        $record = [ordered]@{
            acceptance_status = 'NOT_ACCEPTED'
            accepted_candidate_action_id = [string]$Plan.accepted_candidate_action_id
            accepted_candidate_attempt_count = [int64]$Plan.accepted_candidate_attempt_count
            accepted_candidate_supply_terminal_sha256 = [string]$Plan.accepted_candidate_supply_terminal_sha256
            accepted_provenance_sha256 = [string]$Plan.accepted_provenance_sha256
            action_id = [string]$Context.action_id
            activation_backup_identity = $backupIdentity
            activation_backup_metadata = $backupMetadata
            activation_operation = 'NORMAL_ACTIVATION'
            atomic_operations = @('ATOMIC_CREATE_ONCE_BASE_PUBLICATION','ATOMIC_PYVENV_CFG_REPLACEMENT_WITH_BEFORE_IMAGE')
            attempt_count = [int64]$Context.attempt_count
            before_image_evidence_identity = $journalBundle.before_evidence_identity
            before_pyvenv_cfg_identity = $preflight.before_identity
            before_pyvenv_cfg_restorable_metadata = $preflight.before_restorable_metadata
            candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
            candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            canonical_delta_count = [int64]2
            canonical_pyvenv_cfg_identity = $canonicalConfigIdentity
            canonical_pyvenv_cfg_metadata = $canonicalConfigMetadata
            content_sha256 = [string]$published.content_sha256
            crash_window_classification = 'BOTH_CANONICAL_DELTAS_OBSERVED_AND_REVERIFIED'
            durable_activation_commit = $true
            durable_recovery_rollback = $false
            entry_clock_acceptance = $entryClockEvidence.acceptance_identity
            entry_clock_marker = $entryClockEvidence.marker_identity
            final_mutation_state = $finalMutationState
            mode = 'CANONICAL_ACTIVATION'
            mutation_journal_identity = $journalBundle.journal_identity
            protected_venv_identity_after = Get-MrieActivationProtectedVenvCompactBinding -Identity $protectedAfter
            protected_venv_identity_before = Get-MrieActivationProtectedVenvCompactBinding -Identity $preflight.protected_venv_identity
            protected_venv_inventory_after_evidence_identity = $protectedAfterEvidence
            protected_venv_inventory_before_evidence_identity = $journalBundle.protected_inventory_evidence
            published_candidate_inventory_evidence_identity = $publishedInventoryEvidence
            quarantine_inventory_evidence_identity = $quarantineInventoryEvidence
            replacement_pyvenv_cfg_identity = $journalBundle.replacement_identity
            rollback_inventory_evidence_identity = $rollbackInventoryEvidence
            source_candidate_inventory_evidence_identity = $journalBundle.source_inventory_evidence
            source_candidate_inventory_binding_sha256 = [string]$accepted.binding.content_sha256
            schema_version = $script:MrieActivationTerminalSchema
            status = 'CANONICAL_ACTIVATION_CANDIDATE'
        }
        Add-MrieActivationAssuranceFields -Record $record
        Assert-MrieActivationDeadline -DeadlineUtcTicks $finalizationDeadline -Stage "ACTIVATION_SUCCESS_TERMINAL_ADMISSION"
        $terminalReadback = Write-MrieActivationTerminal -ProjectRoot $projectRoot -TerminalPath $terminalPath -Record $record -DeadlineUtcTicks $finalizationDeadline -SyntheticFailureStage $syntheticFailureStage
        return [ordered]@{
            durable_activation_commit = $true
            durable_recovery_rollback = $false
            status = 'CANONICAL_ACTIVATION_CANDIDATE'
            terminal_byte_count = [int64]$terminalReadback.terminal_byte_count
            terminal_path = [string]$terminalReadback.terminal_path
            terminal_sha256 = [string]$terminalReadback.terminal_sha256
        }
    }
    catch {
        $primary = $_
        $committed = Get-MrieActivationDurableCommitResult -TerminalPath $terminalPath -Context $Context -PostCommitFault ([string]$primary.Exception.Message)
        if ($null -ne $committed) { return $committed }
        [int64]$recoveryDeadline = Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds
        $rollbackStatus = 'RECOVERY_NOT_ATTEMPTED__JOURNAL_NOT_COMMITTED'
        $recoveryEvidence = $null
        $recoveryEvidenceIdentity = $null
        $secondaryRecoveryError = $null
        if ($null -ne $journalBundle) {
            try {
                $recoveryEvidence = Invoke-MrieActivationRollbackToOriginal -OriginJournal $journalBundle.journal_record -OriginPlan $Plan -Context $Context -RecoveryQuarantineBase $quarantineBase -RecoveryQuarantineConfig $quarantineConfig -DeadlineUtcTicks $recoveryDeadline
                $rollbackStatus = 'CANONICAL_ROLLBACK_AND_QUARANTINE_PROVED'
                $recoveryEvidenceIdentity = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'in-process-recovery-evidence.json')) -Record $recoveryEvidence -DeadlineUtcTicks $recoveryDeadline
            }
            catch {
                $secondaryRecoveryError = [string]$_.Exception.Message
                $rollbackStatus = 'ROLLBACK_OR_QUARANTINE_FINAL_READBACK_UNCERTAIN'
            }
        }
        $staleTerminalDisposition = $null
        $staleTerminalDispositionIdentity = $null
        if ([IO.File]::Exists($terminalPath)) {
            $staleTerminal = [IO.Path]::Combine([string]$Context.quarantine_root, 'stale-uncommitted-activation-terminal.json')
            try {
                $staleTerminalDisposition = Move-MrieActivationStaleTerminalToQuarantine -ProjectRoot $projectRoot -TerminalPath $terminalPath -QuarantinePath $staleTerminal -DeadlineUtcTicks $recoveryDeadline
            }
            catch {
                $staleTerminalSecondary = [string]$_.Exception.Message
                if ($null -eq $secondaryRecoveryError) { $secondaryRecoveryError = $staleTerminalSecondary } else { $secondaryRecoveryError += ' | ' + $staleTerminalSecondary }
                if (-not [IO.File]::Exists($terminalPath) -and [IO.File]::Exists($staleTerminal)) {
                    try {
                        $staleBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $staleTerminal -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $recoveryDeadline -Stage 'STALE_TERMINAL_MOVE_INTERRUPTION_RECONCILIATION'
                        $staleTerminalDisposition = [ordered]@{
                            byte_count = [int64]$staleBytes.Length
                            disposition = 'QUARANTINED_AFTER_INTERRUPTED_MOVE__NOT_A_PASS'
                            original_path = $terminalPath
                            quarantine_path = $staleTerminal
                            sha256 = Get-MrieSupplySha256 -Bytes $staleBytes
                        }
                    }
                    catch { $rollbackStatus = 'STALE_TERMINAL_QUARANTINE_FINAL_READBACK_UNCERTAIN' }
                }
                elseif ([IO.File]::Exists($terminalPath) -and -not [IO.File]::Exists($staleTerminal)) {
                    try {
                        $staleBytes = Read-MrieSupplyBoundedFileBytes -LiteralPath $terminalPath -MaximumBytes $script:MrieActivationMaximumEvidenceBytes -DeadlineUtcTicks $recoveryDeadline -Stage 'STALE_TERMINAL_RETAINED_COLLISION_READ'
                        $staleTerminalDisposition = [ordered]@{
                            byte_count = [int64]$staleBytes.Length
                            disposition = 'FAIL_CLOSED_TERMINAL_PATH_OCCUPIED_BY_RETAINED_STALE_EVIDENCE__NOT_A_PASS'
                            original_path = $terminalPath
                            quarantine_path = $null
                            sha256 = Get-MrieSupplySha256 -Bytes $staleBytes
                        }
                    }
                    catch { $rollbackStatus = 'STALE_TERMINAL_RETAINED_IDENTITY_UNCERTAIN' }
                }
                else { $rollbackStatus = 'STALE_TERMINAL_MOVE_AMBIGUOUS__NO_PASS' }
            }
            if ($null -ne $staleTerminalDisposition) {
                try {
                    $staleTerminalDispositionIdentity = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'stale-terminal-disposition.json')) -Record $staleTerminalDisposition -DeadlineUtcTicks $recoveryDeadline
                }
                catch {
                    if ($null -eq $secondaryRecoveryError) { $secondaryRecoveryError = [string]$_.Exception.Message } else { $secondaryRecoveryError += ' | ' + [string]$_.Exception.Message }
                }
            }
        }
        if (-not [IO.File]::Exists($terminalPath)) {
            $failure = [ordered]@{
                action_id = [string]$Context.action_id
                activation_operation = 'NORMAL_ACTIVATION'
                attempt_count = [int64]$Context.attempt_count
                durable_activation_commit = $false
                durable_recovery_rollback = $false
                entry_clock_acceptance = $entryClockEvidence.acceptance_identity
                entry_clock_marker = $entryClockEvidence.marker_identity
                failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary
                in_process_recovery_evidence_identity = $recoveryEvidenceIdentity
                mode = 'CANONICAL_ACTIVATION'
                mutation_journal_identity = $(if ($null -ne $journalBundle) { $journalBundle.journal_identity } else { $null })
                recovery_evidence = $recoveryEvidence
                rollback_status = $rollbackStatus
                schema_version = $script:MrieActivationTerminalSchema
                secondary_recovery_error = $secondaryRecoveryError
                stale_terminal_disposition = $staleTerminalDisposition
                stale_terminal_disposition_identity = $staleTerminalDispositionIdentity
                status = 'FAIL_CLOSED'
                uncertain_ambiguous_state_prohibits_success_or_pass = $true
            }
            Add-MrieActivationAssuranceFields -Record $failure
            $null = Publish-MrieActivationFailureTerminalPreservingPrimary -ProjectRoot $projectRoot -TerminalPath $terminalPath -Record $failure
        }
        throw $primary
    }
}

function Invoke-MriePhase3dCpythonRecoveryOnlyActivation {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Plan,
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context,
        [Parameter(Mandatory = $true)][int64]$DeadlineUtcTicks
    )
    $entryClockEvidence = Assert-MrieSupplyEntryClockEvidenceBinding -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
    $binding = Assert-MrieRecoveryActivationPlan -Plan $Plan -Context $Context -DeadlineUtcTicks $DeadlineUtcTicks
    $projectRoot = [string]$Context.project_root
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath ([string]$Context.rollback_root)
    New-MrieSupplyDirectory -ProjectRoot $projectRoot -LiteralPath ([string]$Context.quarantine_root)
    $terminalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'activation-terminal.json')
    $recoveryJournalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'activation-recovery-journal.json')
    $recoveryQuarantineBase = [IO.Path]::Combine([string]$Context.quarantine_root, '_base')
    $recoveryQuarantineConfig = [IO.Path]::Combine([string]$Context.quarantine_root, 'pyvenv.cfg.replaced')
    [int64]$recoveryDeadline = Get-MrieSupplyRecoveryDeadlineElapsedMilliseconds
    $recoveryJournalIdentity = $null
    try {
        $planIdentity = Assert-MrieExactIdentity -LiteralPath ([string]$Context.plan_path) -ExpectedSha256 ([string]$Context.plan_sha256) -MaximumBytes 1048576 -DeadlineUtcTicks $DeadlineUtcTicks
        $planIdentity.Add('path', [string]$Context.plan_path)
        $stateBefore = [ordered]@{
            backup_exists = [IO.File]::Exists([string]$binding.origin_journal.canonical_paths.backup_path)
            candidate_source_exists = [IO.Directory]::Exists([string]$binding.origin_journal.canonical_paths.candidate_base_container)
            canonical_base_exists = [IO.Directory]::Exists([string]$binding.origin_journal.canonical_paths.canonical_base_container)
            canonical_config_exists = [IO.File]::Exists([string]$binding.origin_journal.canonical_paths.canonical_pyvenv_cfg)
        }
        $recoveryJournal = [ordered]@{
            action_id = [string]$Context.action_id
            activation_operation = 'RECOVERY_ONLY_RECONCILIATION'
            allowed_recovery_operations = @('ATOMIC_ORIGINAL_CONFIG_RESTORE','RESTORABLE_METADATA_REAPPLY','PUBLISHED_BASE_QUARANTINE')
            attempt_count = [int64]$Context.attempt_count
            canonical_delta_count = [int64]0
            code_identities = [ordered]@{
                activation_executor_sha256 = [string]$Context.activation_executor_sha256
                entrypoint_sha256 = [string]$Context.entrypoint_sha256
                supply_executor_sha256 = [string]$Context.supply_executor_sha256
                transport_source_sha256 = [string]$Context.transport_source_sha256
            }
            journal_path = $recoveryJournalPath
            mode = 'CANONICAL_ACTIVATION'
            origin_action_id = [string]$Plan.recovery_origin_action_id
            origin_attempt_count = [int64]$Plan.recovery_origin_attempt_count
            origin_journal_identity = [ordered]@{ path = [string]$Plan.recovery_origin_journal_path; sha256 = [string]$Plan.recovery_origin_journal_sha256 }
            origin_plan_identity = [ordered]@{ path = [string]$Plan.recovery_origin_plan_path; sha256 = [string]$Plan.recovery_origin_plan_sha256 }
            origin_terminal_observation = $binding.origin_terminal_observation
            plan_identity = $planIdentity
            predecessor_evidence_identity = [ordered]@{
                kind = [string]$Plan.recovery_predecessor_evidence_kind
                path = [string]$Plan.recovery_predecessor_evidence_path
                sha256 = [string]$Plan.recovery_predecessor_evidence_sha256
            }
            predecessor_terminal_observation = $binding.predecessor_terminal_observation
            recovery_chain_depth = [int64]$Plan.recovery_chain_depth
            recovery_paths = [ordered]@{
                quarantine_base_container = $recoveryQuarantineBase
                quarantine_pyvenv_cfg = $recoveryQuarantineConfig
                terminal_path = $terminalPath
            }
            recovery_recipe = $binding.origin_journal.recovery_recipe
            retained_candidate_source_identity = $binding.retained_candidate_source_identity
            schema_version = $script:MrieActivationRecoveryJournalSchema
            state_before_recovery = $stateBefore
            status = 'RECOVERY_INTENT_DURABLE'
        }
        $recoveryJournalIdentity = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath $recoveryJournalPath -Record $recoveryJournal -DeadlineUtcTicks $DeadlineUtcTicks
        $recovery = Invoke-MrieActivationRollbackToOriginal -OriginJournal $binding.origin_journal -OriginPlan $binding.origin_plan -Context $Context -RecoveryQuarantineBase $recoveryQuarantineBase -RecoveryQuarantineConfig $recoveryQuarantineConfig -DeadlineUtcTicks $recoveryDeadline -PredecessorEvidence $binding.predecessor_evidence_record -RetainedCandidateSourcePath ([string]$binding.retained_candidate_source_identity.path)
        $protectedFinal = Get-MrieActivationProtectedVenvIdentity -ProjectRoot $projectRoot -VenvRoot ([string]$Context.canonical_venv_root) -DeadlineUtcTicks $recoveryDeadline
        $protectedFinalEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'protected-venv-inventory-recovery-final.json')) -Record $protectedFinal.protected_projection_inventory -DeadlineUtcTicks $recoveryDeadline
        $quarantineInventory = Get-MrieSupplyTreeInventory -ProjectRoot $projectRoot -InventoryRoot ([string]$Context.quarantine_root) -DeadlineUtcTicks $recoveryDeadline
        $quarantineInventoryEvidence = Write-MrieActivationEvidenceRecord -ProjectRoot $projectRoot -LiteralPath ([IO.Path]::Combine([string]$Context.evidence_root, 'recovery-quarantine-inventory.json')) -Record $quarantineInventory.record -DeadlineUtcTicks $recoveryDeadline
        $record = [ordered]@{
            action_id = [string]$Context.action_id
            activation_operation = 'RECOVERY_ONLY_RECONCILIATION'
            attempt_count = [int64]$Context.attempt_count
            candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
            candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
            canonical_delta_count = [int64]0
            durable_activation_commit = $false
            durable_recovery_rollback = $true
            entry_clock_acceptance = $entryClockEvidence.acceptance_identity
            entry_clock_marker = $entryClockEvidence.marker_identity
            mode = 'CANONICAL_ACTIVATION'
            origin_action_id = [string]$Plan.recovery_origin_action_id
            origin_attempt_count = [int64]$Plan.recovery_origin_attempt_count
            origin_journal_identity = [ordered]@{ path = [string]$Plan.recovery_origin_journal_path; sha256 = [string]$Plan.recovery_origin_journal_sha256 }
            origin_terminal_observation = $binding.origin_terminal_observation
            predecessor_terminal_observation = $binding.predecessor_terminal_observation
            protected_venv_final_evidence_identity = $protectedFinalEvidence
            quarantine_inventory_evidence_identity = $quarantineInventoryEvidence
            recovery_chain_depth = [int64]$Plan.recovery_chain_depth
            recovery_evidence = $recovery
            recovery_journal_identity = $recoveryJournalIdentity
            recovery_only_no_normal_delta = $true
            retained_candidate_source_identity = $binding.retained_candidate_source_identity
            schema_version = $script:MrieActivationTerminalSchema
            status = 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE'
        }
        Add-MrieActivationAssuranceFields -Record $record
        $terminalReadback = Write-MrieActivationTerminal -ProjectRoot $projectRoot -TerminalPath $terminalPath -Record $record -DeadlineUtcTicks $recoveryDeadline
        return [ordered]@{
            durable_activation_commit = $false
            durable_recovery_rollback = $true
            status = 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE'
            terminal_byte_count = [int64]$terminalReadback.terminal_byte_count
            terminal_path = [string]$terminalReadback.terminal_path
            terminal_sha256 = [string]$terminalReadback.terminal_sha256
        }
    }
    catch {
        $primary = $_
        $committed = Get-MrieActivationDurableRecoveryResult -TerminalPath $terminalPath -Context $Context -PostCommitFault ([string]$primary.Exception.Message)
        if ($null -ne $committed) { return $committed }
        if (-not [IO.File]::Exists($terminalPath)) {
            $failure = [ordered]@{
                action_id = [string]$Context.action_id
                activation_operation = 'RECOVERY_ONLY_RECONCILIATION'
                attempt_count = [int64]$Context.attempt_count
                candidate_disposition = 'CPYTHON_TRUST_ANCHOR_SUPPLY_BOOTSTRAP_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED'
                candidate_runtime_execution = 'CANDIDATE_RUNTIME_EXECUTION_PROHIBITED'
                durable_activation_commit = $false
                durable_recovery_rollback = $false
                entry_clock_acceptance = $entryClockEvidence.acceptance_identity
                entry_clock_marker = $entryClockEvidence.marker_identity
                failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary
                mode = 'CANONICAL_ACTIVATION'
                recovery_journal_identity = $recoveryJournalIdentity
                schema_version = $script:MrieActivationTerminalSchema
                status = 'FAIL_CLOSED'
                uncertain_ambiguous_state_prohibits_success_or_pass = $true
            }
            Add-MrieActivationAssuranceFields -Record $failure
            $null = Publish-MrieActivationFailureTerminalPreservingPrimary -ProjectRoot $projectRoot -TerminalPath $terminalPath -Record $failure
        }
        throw $primary
    }
}

function Invoke-MrieCpythonTrustAnchorActivation {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Context)
    $activationOperation = 'UNPARSED'
    try {
        Initialize-MrieSupplyMonotonicDeadlineContext -Context $Context
        if (
            $Context.schema_version -cne 'mrie.phase3d.cpython-supply-bootstrap-context.v1' -or
            $Context.project_root -cne $script:MrieActivationProjectRoot -or
            $Context.mode -cne 'CANONICAL_ACTIVATION' -or
            $Context.child_process_creation -cne 'PROHIBITED'
        ) { Throw-MrieActivationFault -Code "ACTIVATION_CONTEXT_BINDING_INVALID" }
        Assert-MrieSupplyActionId -Value $Context.action_id
        Assert-MrieExactInteger -Value $Context.attempt_count
        foreach ($hashKey in @('transport_source_sha256','entrypoint_sha256','supply_executor_sha256','activation_executor_sha256','plan_sha256')) {
            Assert-MrieSupplySha256Text -Value ([string]$Context[$hashKey]) -Code "ACTIVATION_CONTEXT_CODE_IDENTITY_INVALID"
        }
        foreach ($pathKey in @('action_root','capture_root','evidence_root','temp_root','rollback_root','quarantine_root')) {
            Assert-MrieExactProjectDescendant -ProjectRoot ([string]$Context.project_root) -LiteralPath ([string]$Context[$pathKey])
        }
        $deadline = Get-MrieSupplyDeadlineFromContext -Context $Context
        $null = Assert-MrieSupplyEntryClockEvidenceBinding -Context $Context -DeadlineUtcTicks $deadline
        $plan = ConvertFrom-MrieCanonicalJson -Bytes ([byte[]]$Context.plan_bytes) -MaximumBytes 1048576
        if ($plan -isnot [Collections.IDictionary]) { Throw-MrieActivationFault -Code "ACTIVATION_PLAN_NOT_OBJECT" }
        $activationOperation = [string]$plan.activation_operation
        if ($activationOperation -ceq 'NORMAL_ACTIVATION') {
            $result = Invoke-MriePhase3dCpythonCanonicalActivation -Plan $plan -Context $Context -DeadlineUtcTicks $deadline
            if (
                $result -isnot [Collections.IDictionary] -or
                $result.status -cne 'CANONICAL_ACTIVATION_CANDIDATE' -or
                $result.durable_activation_commit -isnot [bool] -or
                $result.durable_recovery_rollback -isnot [bool] -or
                $result.durable_activation_commit -ne $true -or
                $result.durable_recovery_rollback -ne $false
            ) { Throw-MrieActivationFault -Code "ACTIVATION_PUBLIC_NORMAL_RESULT_INVALID" }
        }
        elseif ($activationOperation -ceq 'RECOVERY_ONLY_RECONCILIATION') {
            $result = Invoke-MriePhase3dCpythonRecoveryOnlyActivation -Plan $plan -Context $Context -DeadlineUtcTicks $deadline
            if (
                $result -isnot [Collections.IDictionary] -or
                $result.status -cne 'CANONICAL_ACTIVATION_RECOVERY_ROLLBACK_CANDIDATE' -or
                $result.durable_activation_commit -ne $false -or
                $result.durable_recovery_rollback -ne $true
            ) { Throw-MrieActivationFault -Code "ACTIVATION_PUBLIC_RECOVERY_RESULT_INVALID" }
        }
        else { Throw-MrieActivationFault -Code "ACTIVATION_OPERATION_REFUSED" }
        return $result
    }
    catch {
        $primary = $_
        try {
            $terminalPath = [IO.Path]::Combine([string]$Context.evidence_root, 'activation-terminal.json')
            if ($activationOperation -ceq 'NORMAL_ACTIVATION') {
                $committed = Get-MrieActivationDurableCommitResult -TerminalPath $terminalPath -Context $Context -PostCommitFault ([string]$primary.Exception.Message)
                if ($null -ne $committed) { return $committed }
            }
            elseif ($activationOperation -ceq 'RECOVERY_ONLY_RECONCILIATION') {
                $committed = Get-MrieActivationDurableRecoveryResult -TerminalPath $terminalPath -Context $Context -PostCommitFault ([string]$primary.Exception.Message)
                if ($null -ne $committed) { return $committed }
            }
            if (-not [IO.File]::Exists($terminalPath)) {
                $failure = [ordered]@{
                    action_id = [string]$Context.action_id
                    activation_operation = $activationOperation
                    attempt_count = [int64]$Context.attempt_count
                    durable_activation_commit = $false
                    durable_recovery_rollback = $false
                    entry_clock_acceptance = Get-MrieSupplyContextClockIdentityForTerminal -Context $Context -Key 'entry_clock_acceptance'
                    entry_clock_marker = Get-MrieSupplyContextClockIdentityForTerminal -Context $Context -Key 'entry_clock_marker'
                    failure_code = Get-MrieActivationFaultCode -ErrorRecord $primary
                    mode = [string]$Context.mode
                    mutation_disposition = 'PREFLIGHT_PREPARATION_OR_RECOVERY_REFUSAL__ACTUAL_STATE_MUST_BE_RECONCILED__NO_ZERO_MUTATION_CLAIM'
                    schema_version = $script:MrieActivationTerminalSchema
                    status = 'FAIL_CLOSED'
                }
                Add-MrieActivationAssuranceFields -Record $failure
                $null = Publish-MrieActivationFailureTerminalPreservingPrimary -ProjectRoot ([string]$Context.project_root) -TerminalPath $terminalPath -Record $failure
            }
        }
        catch { }
        throw $primary
    }
}
