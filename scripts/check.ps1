[CmdletBinding(DefaultParameterSetName = "LegacyVerification")]
param(
    [Parameter(ParameterSetName = "LegacyVerification")]
    [switch]$IrI1OfflineVerification,

    [Parameter(ParameterSetName = "LegacyVerification")]
    [switch]$IrS1OfflineVerification,

    [Parameter(Mandatory = $true, ParameterSetName = "Phase3dTrustedSyntheticRuntimeGate")]
    [switch]$Phase3dTrustedSyntheticRuntimeGate
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$phase3dTrustedSyntheticRuntimeGateSelected =
    $PSCmdlet.ParameterSetName -ceq "Phase3dTrustedSyntheticRuntimeGate"
if (
    $phase3dTrustedSyntheticRuntimeGateSelected -ne
    $Phase3dTrustedSyntheticRuntimeGate.IsPresent
) {
    throw "The Phase 3D trusted-synthetic runtime-gate parameter set is invalid."
}

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$expectedTrustedSyntheticAssurance = [ordered]@{
    assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
    identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
    same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
    same_account_concurrent_mutation_protection = $false
    filesystem_containment = "NOT_PROVIDED"
    filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
    atomic_filesystem_capacity_enforcement = $false
    outside_root_filesystem_effects = "NOT_VERIFIED"
    network_egress_protection = $false
    native_egress = "NOT_VERIFIED"
    clean_environment_proof = $false
    hermeticity = $false
    accepted_data_access = "PROHIBITED"
    process_tree_containment = "UNPROVABLE"
    runtime_result = "RUNTIME_EVIDENCE_NOT_PRODUCED"
}
$expectedTrustedSyntheticGateAssurance = [ordered]@{
    assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
    identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
    same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
    same_account_concurrent_mutation_protection = $false
    filesystem_containment = "NOT_PROVIDED"
    filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
    atomic_filesystem_capacity_enforcement = $false
    outside_root_filesystem_effects = "NOT_VERIFIED"
    network_egress_protection = $false
    native_egress = "NOT_VERIFIED"
    clean_environment_proof = $false
    hermeticity = $false
    accepted_data_access = "PROHIBITED"
    process_tree_containment = "UNPROVABLE"
}
$trustedSyntheticRuntimeEvidenceEligibility = if (
    $phase3dTrustedSyntheticRuntimeGateSelected -and
    $Phase3dTrustedSyntheticRuntimeGate.IsPresent
) {
    "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
}
else {
    "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
}

function Write-TrustedSyntheticStaticContract {
    Write-Host "Trusted-synthetic static contract (not a runtime result):"
    foreach ($assuranceFieldName in $expectedTrustedSyntheticAssurance.Keys) {
        $assuranceValue = $expectedTrustedSyntheticAssurance[$assuranceFieldName]
        $assuranceText = if ($assuranceValue -is [bool]) {
            $assuranceValue.ToString().ToLowerInvariant()
        }
        else {
            [string]$assuranceValue
        }
        Write-Host ("{0}={1}" -f $assuranceFieldName, $assuranceText)
    }
    Write-Host ("runtime_evidence_eligibility={0}" -f `
            $trustedSyntheticRuntimeEvidenceEligibility)
}

function Test-Phase3dExactString {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [string]$Expected
    )

    return (
        $Value -is [string] -and
        [string]::Equals(
            [string]$Value,
            $Expected,
            [System.StringComparison]::Ordinal
        )
    )
}

function Assert-Phase3dExactStringPredicateContract {
    $expected = "MRIE_EXACT_STRING"
    if (-not (Test-Phase3dExactString -Value $expected -Expected $expected)) {
        throw "The exact-string predicate rejected its exact scalar control."
    }

    $invalidValues = [System.Collections.Generic.List[object]]::new()
    $null = $invalidValues.Add([object]([object[]]@($expected)))
    $null = $invalidValues.Add([pscustomobject]@{ value = $expected })
    $null = $invalidValues.Add([int64]92)
    $null = $invalidValues.Add($null)
    foreach ($invalidValue in $invalidValues) {
        if (Test-Phase3dExactString -Value $invalidValue -Expected $expected) {
            throw "The exact-string predicate accepted a non-string value."
        }
    }

    $composed = [string][char]0x00E9
    $decomposed = [string]::Concat("e", [char]0x0301)
    if (Test-Phase3dExactString -Value $decomposed -Expected $composed) {
        throw "The exact-string predicate accepted a non-ordinal Unicode equivalent."
    }
}

Assert-Phase3dExactStringPredicateContract

# Every legacy verification outcome binds the exact reduced-assurance disclosure
# before the first fallible project operation. The authenticated gate emits JSON only.
if (-not $phase3dTrustedSyntheticRuntimeGateSelected) {
    Write-TrustedSyntheticStaticContract
}

$projectRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$venvRuff = Join-Path $projectRoot ".venv\Scripts\ruff.exe"
$venvMrie = Join-Path $projectRoot ".venv\Scripts\mrie.exe"
$coverageJson = Join-Path $projectRoot ".mrie-coverage-check.json"
$securityScript = Join-Path $projectRoot "scripts\security_check.ps1"
$doctorBoundaryArgs = @()
$pytestBoundaryArgs = @()
$expectedDoctorAccessMode = "FULL"
$expectedDoctorRuntimeEvidenceEligibility =
    "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"

function Assert-TrustedSyntheticDoctorStaticContract {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Doctor,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Surface,

        [Parameter(Mandatory = $true)]
        [ValidateSet("FULL", "OFFLINE_NO_PROTECTED_DATA")]
        [string]$ExpectedAccessMode,

        [Parameter(Mandatory = $true)]
        [ValidateSet(
            "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE",
            "INELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
        )]
        [string]$ExpectedRuntimeEvidenceEligibility
    )

    if (-not (Test-Phase3dExactString `
            -Value $Doctor.access_mode `
            -Expected $ExpectedAccessMode)) {
        throw "$Surface doctor JSON reported the wrong access mode."
    }
    if (
        -not (Test-Phase3dExactString `
            -Value $Doctor.runtime_evidence_eligibility `
            -Expected $ExpectedRuntimeEvidenceEligibility)
    ) {
        throw "$Surface doctor JSON reported the wrong runtime-evidence eligibility."
    }

    $assuranceContainerProperty = $Doctor.PSObject.Properties["trusted_synthetic_static_contract"]
    if (
        ($null -eq $assuranceContainerProperty) -or
        -not (Test-Phase3dExactString `
            -Value $assuranceContainerProperty.Name `
            -Expected "trusted_synthetic_static_contract")
    ) {
        throw "$Surface doctor JSON omitted the trusted-synthetic static contract."
    }
    $actualAssurance = $assuranceContainerProperty.Value
    $actualAssuranceProperties = @($actualAssurance.PSObject.Properties)
    if ($actualAssuranceProperties.Count -ne $expectedTrustedSyntheticAssurance.Count) {
        throw "$Surface doctor JSON reported the wrong trusted-synthetic assurance field count."
    }
    $expectedAssuranceNames = @($expectedTrustedSyntheticAssurance.Keys)
    for ($assuranceIndex = 0; $assuranceIndex -lt $expectedAssuranceNames.Count; $assuranceIndex++) {
        if (-not (Test-Phase3dExactString `
                -Value $actualAssuranceProperties[$assuranceIndex].Name `
                -Expected $expectedAssuranceNames[$assuranceIndex])) {
            throw "$Surface doctor JSON changed trusted-synthetic assurance field order or case."
        }
    }
    foreach ($assuranceFieldName in $expectedTrustedSyntheticAssurance.Keys) {
        $assuranceProperty = $actualAssurance.PSObject.Properties[$assuranceFieldName]
        if ($null -eq $assuranceProperty) {
            throw "$Surface doctor JSON omitted trusted-synthetic assurance field $assuranceFieldName."
        }
        if (-not (Test-Phase3dExactString `
                -Value $assuranceProperty.Name `
                -Expected $assuranceFieldName)) {
            throw "$Surface doctor JSON changed trusted-synthetic assurance field case for $assuranceFieldName."
        }
        $actualAssuranceValue = $assuranceProperty.Value
        $expectedAssuranceValue = $expectedTrustedSyntheticAssurance[$assuranceFieldName]
        if ($expectedAssuranceValue -is [bool]) {
            if (($actualAssuranceValue -isnot [bool]) -or
                ([bool]$actualAssuranceValue -ne [bool]$expectedAssuranceValue)) {
                throw "$Surface doctor JSON reported the wrong trusted-synthetic assurance value for $assuranceFieldName."
            }
        }
        elseif (
            $expectedAssuranceValue -isnot [string] -or
            -not (Test-Phase3dExactString `
                -Value $actualAssuranceValue `
                -Expected $expectedAssuranceValue)
        ) {
            throw "$Surface doctor JSON reported the wrong trusted-synthetic assurance value for $assuranceFieldName."
        }
    }
}

function Assert-Phase3dTrustedSyntheticGateAssurance {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Mapping,

        [Parameter(Mandatory = $true)]
        [ValidateSet("UNPROVABLE", "WINDOWS_JOB_OBJECT_ENFORCED")]
        [string]$ExpectedProcessTreeContainment,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    foreach ($fieldName in $expectedTrustedSyntheticGateAssurance.Keys) {
        $property = $Mapping.PSObject.Properties[$fieldName]
        if (
            ($null -eq $property) -or
            -not (Test-Phase3dExactString -Value $property.Name -Expected $fieldName)
        ) {
            throw "$Label omitted or changed the case of reduced-assurance field $fieldName."
        }
        $expectedValue = if (Test-Phase3dExactString `
                -Value $fieldName `
                -Expected "process_tree_containment") {
            $ExpectedProcessTreeContainment
        }
        else {
            $expectedTrustedSyntheticGateAssurance[$fieldName]
        }
        if ($expectedValue -is [bool]) {
            if (($property.Value -isnot [bool]) -or ([bool]$property.Value -ne $expectedValue)) {
                throw "$Label changed reduced-assurance field $fieldName."
            }
        }
        elseif (
            $expectedValue -isnot [string] -or
            -not (Test-Phase3dExactString `
                -Value $property.Value `
                -Expected $expectedValue)
        ) {
            throw "$Label changed reduced-assurance field $fieldName."
        }
    }
}

$phase3dGateLaunchEnvironmentNames = @(
    "MRIE_PHASE3D_GATE_PLAN",
    "MRIE_PHASE3D_GATE_PLAN_SHA256",
    "MRIE_PHASE3D_GATE_CLAIM",
    "MRIE_PHASE3D_GATE_CLAIM_SHA256",
    "MRIE_PHASE3D_GATE_LAUNCH_SECRET"
)
$phase3dGateProtectedRoots = @("data", "private", "logs", "models", "reports")
$phase3dGateSelectors = @(
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_contains_no_real_boundary_or_network_command"
)
$phase3dGateProbeModuleRows = @(
    [pscustomobject][ordered]@{
        module = "mrie"
        path = "mrie/__init__.py"
        origin_kind = "PACKAGE_INIT"
    },
    [pscustomobject][ordered]@{
        module = "mrie.errors"
        path = "mrie/errors.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.paths"
        path = "mrie/paths.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver"
        path = "mrie/silver/__init__.py"
        origin_kind = "PACKAGE_INIT"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver.manifests"
        path = "mrie/silver/manifests.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver.normalize"
        path = "mrie/silver/normalize.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver.publish"
        path = "mrie/silver/publish.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver.quality"
        path = "mrie/silver/quality.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.silver.reader"
        path = "mrie/silver/reader.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources"
        path = "mrie/sources/__init__.py"
        origin_kind = "PACKAGE_INIT"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.attempt_ledger"
        path = "mrie/sources/attempt_ledger.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.calendar"
        path = "mrie/sources/calendar.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.manifests"
        path = "mrie/sources/manifests.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.models"
        path = "mrie/sources/models.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.retry"
        path = "mrie/sources/retry.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.storage"
        path = "mrie/sources/storage.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.universe"
        path = "mrie/sources/universe.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.verification"
        path = "mrie/sources/verification.py"
        origin_kind = "SOURCE_MODULE"
    },
    [pscustomobject][ordered]@{
        module = "mrie.sources.yahoo_chart"
        path = "mrie/sources/yahoo_chart.py"
        origin_kind = "SOURCE_MODULE"
    }
)
$phase3dGateOriginPolicy = [pscustomobject][ordered]@{
    allowed_non_mrie_file_origins = @(
        "ACCEPTED_DEPENDENCY_SITE",
        "BASE_CPYTHON_LIB",
        "BASE_CPYTHON_DLLS_NATIVE",
        "BASE_CPYTHON_ROOT_NATIVE"
    )
    bytecode_cache = "FRESH_EXACT_EMPTY_PREFIX_NO_TARGET_PYC"
    builtins_and_frozen = "ALLOWED"
    canonical_root_fallback = "PROHIBITED"
    mrie_origins = "EXACT_STAGE_TARGET_MATRIX_ONLY"
    namespace_origins = "DECLARED_BOUNDARIES_ONLY"
    schema_version = "mrie.phase3d_trusted_synthetic_stage_probe_origin_policy.v1"
}
$phase3dGateOriginPolicySha256 =
    "21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5"

function Get-Phase3dSha256HexFromBytes {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return [Convert]::ToHexString($algorithm.ComputeHash($Bytes))
    }
    finally {
        $algorithm.Dispose()
    }
}

function Get-Phase3dSha256HexFromFile {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path
    )

    $stream = [System.IO.File]::Open(
        $Path,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $algorithm = [System.Security.Cryptography.SHA256]::Create()
    try {
        return [Convert]::ToHexString($algorithm.ComputeHash($stream))
    }
    finally {
        $algorithm.Dispose()
        $stream.Dispose()
    }
}

function Get-Phase3dCanonicalStringArrayJson {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$Values
    )

    $options = New-Object System.Text.Json.JsonSerializerOptions
    $options.Encoder = [System.Text.Encodings.Web.JavaScriptEncoder]::UnsafeRelaxedJsonEscaping
    $encodedValues = foreach ($value in $Values) {
        [System.Text.Json.JsonSerializer]::Serialize([string]$value, $options)
    }
    return "[" + ([string]::Join(",", [string[]]$encodedValues)) + "]"
}

function Get-Phase3dCanonicalStringArraySha256 {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$Values
    )

    $canonicalJson = Get-Phase3dCanonicalStringArrayJson -Values $Values
    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    return Get-Phase3dSha256HexFromBytes -Bytes $strictUtf8.GetBytes($canonicalJson)
}

function Assert-Phase3dExactProperties {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Object,

        [Parameter(Mandatory = $true)]
        [string[]]$ExpectedNames,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label,

        [switch]$RequireOrder
    )

    $actualNames = @($Object.PSObject.Properties | ForEach-Object { $_.Name })
    if ($actualNames.Count -ne $ExpectedNames.Count) {
        throw "$Label has the wrong property count."
    }
    $expectedSet = New-Object 'System.Collections.Generic.HashSet[string]' (
        [System.StringComparer]::Ordinal
    )
    foreach ($expectedName in $ExpectedNames) {
        if (-not $expectedSet.Add($expectedName)) {
            throw "$Label declares a duplicate expected property."
        }
    }
    $actualSet = New-Object 'System.Collections.Generic.HashSet[string]' (
        [System.StringComparer]::Ordinal
    )
    foreach ($actualName in $actualNames) {
        if (-not $actualSet.Add([string]$actualName) -or -not $expectedSet.Contains($actualName)) {
            throw "$Label has an unexpected or duplicate property."
        }
    }
    if ($RequireOrder.IsPresent) {
        for ($index = 0; $index -lt $ExpectedNames.Count; $index++) {
            if ([string]$actualNames[$index] -cne $ExpectedNames[$index]) {
                throw "$Label changed property order."
            }
        }
    }
}

function Assert-Phase3dExactStringSequence {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [object[]]$Actual,

        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$Expected,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    if ($Actual.Count -ne $Expected.Count) {
        throw "$Label has the wrong item count."
    }
    for ($index = 0; $index -lt $Expected.Count; $index++) {
        if (($Actual[$index] -isnot [string]) -or ([string]$Actual[$index] -cne $Expected[$index])) {
            throw "$Label changed item order, type, case, or value."
        }
    }
}

function Assert-Phase3dUniqueJsonProperties {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Element
    )

    if ($Element.ValueKind -eq [System.Text.Json.JsonValueKind]::Object) {
        $names = New-Object 'System.Collections.Generic.HashSet[string]' (
            [System.StringComparer]::Ordinal
        )
        foreach ($property in $Element.EnumerateObject()) {
            if (-not $names.Add($property.Name)) {
                throw "Gate JSON contains a duplicate property."
            }
            Assert-Phase3dUniqueJsonProperties -Element $property.Value
        }
    }
    elseif ($Element.ValueKind -eq [System.Text.Json.JsonValueKind]::Array) {
        foreach ($item in $Element.EnumerateArray()) {
            Assert-Phase3dUniqueJsonProperties -Element $item
        }
    }
}

function ConvertFrom-Phase3dStrictJsonBytes {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    if (
        $Bytes.Length -eq 0 -or
        $Bytes.Length -gt 32768 -or
        ($Bytes.Length -ge 3 -and $Bytes[0] -eq 0xEF -and $Bytes[1] -eq 0xBB -and $Bytes[2] -eq 0xBF)
    ) {
        throw "$Label has an invalid byte envelope."
    }
    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    $text = $strictUtf8.GetString($Bytes)
    if ($strictUtf8.GetByteCount($text) -ne $Bytes.Length) {
        throw "$Label is not canonical UTF-8."
    }
    $document = [System.Text.Json.JsonDocument]::Parse($text)
    try {
        Assert-Phase3dUniqueJsonProperties -Element $document.RootElement
    }
    finally {
        $document.Dispose()
    }
    try {
        return $text | ConvertFrom-Json -Depth 100
    }
    catch {
        throw "$Label is not valid JSON."
    }
}

function Test-Phase3dJsonInteger {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [AllowNull()]
        [object]$Value
    )

    return $Value -is [long]
}

function Assert-Phase3dCanonicalAbsolutePath {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    if (
        $Path.IndexOf([char]0) -ge 0 -or
        $Path.IndexOf("`r") -ge 0 -or
        $Path.IndexOf("`n") -ge 0 -or
        $Path.StartsWith("\\", [System.StringComparison]::Ordinal) -or
        -not [System.IO.Path]::IsPathFullyQualified($Path) -or
        [System.IO.Path]::GetFullPath($Path) -cne $Path
    ) {
        throw "$Label is not one exact canonical local absolute path."
    }
}

function Assert-Phase3dDirectDirectory {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dCanonicalAbsolutePath -Path $Path -Label $Label
    $item = Get-Item -LiteralPath $Path -Force
    if (
        -not $item.PSIsContainer -or
        ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $item.FullName -cne $Path
    ) {
        throw "$Label is not one direct non-reparse directory."
    }
}

function Assert-Phase3dNoProtectedReference {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Value,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$AuthorizedRoot,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    $normalizedValue = $Value.Replace("/", "\")
    if (
        $normalizedValue -match '\\{2,}' -or
        $normalizedValue.IndexOf("\?\", [System.StringComparison]::Ordinal) -ge 0 -or
        $normalizedValue.IndexOf("\.\", [System.StringComparison]::Ordinal) -ge 0 -or
        $normalizedValue.IndexOf("\??\", [System.StringComparison]::Ordinal) -ge 0 -or
        $normalizedValue.IndexOf("\Device\", [System.StringComparison]::OrdinalIgnoreCase) -ge 0 -or
        $normalizedValue -match '(?i)(?:^|\\)[^\\;]*~[0-9](?:\\|$)' -or
        $normalizedValue -match '(?i)%[0-9a-f]{2}' -or
        $normalizedValue -match '(?:^|[\\:])\.\.?\\' -or
        $normalizedValue -match '(?i)(?:^|\\)[^\\;,\r\n]*[. ](?:\\|$|[;,=:\"''()\[\]{}])'
    ) {
        throw "$Label contains a prohibited path alias."
    }
    $relativeTokens = [regex]::Split(
        $normalizedValue,
        '[\s;,=:"''()\[\]{}]+'
    )
    foreach ($protectedRoot in $phase3dGateProtectedRoots) {
        $absoluteProtectedRoot = $AuthorizedRoot + "\" + $protectedRoot
        $currentDriveProtectedRoot = $absoluteProtectedRoot.Substring(2)
        $driveRelativeProtectedRoot =
            $absoluteProtectedRoot.Substring(0, 2) + $absoluteProtectedRoot.Substring(3)
        foreach ($protectedCandidate in @(
                $absoluteProtectedRoot,
                $currentDriveProtectedRoot,
                $driveRelativeProtectedRoot
            )) {
            $searchOffset = 0
            while ($searchOffset -lt $normalizedValue.Length) {
                $matchOffset = $normalizedValue.IndexOf(
                    $protectedCandidate,
                    $searchOffset,
                    [System.StringComparison]::OrdinalIgnoreCase
                )
                if ($matchOffset -lt 0) {
                    break
                }
                $afterOffset = $matchOffset + $protectedCandidate.Length
                if (
                    $afterOffset -eq $normalizedValue.Length -or
                    $normalizedValue[$afterOffset] -eq [char]0x5C -or
                    $normalizedValue[$afterOffset] -in @(
                        ';', ',', '=', ':', '.', '"', "'", ' ', "`t", "`r", "`n",
                        '(', ')', '[', ']', '{', '}'
                    )
                ) {
                    throw "$Label contains a protected reference."
                }
                $searchOffset = $matchOffset + 1
            }
        }
        foreach ($token in $relativeTokens) {
            $candidate = $token
            while ($candidate.StartsWith(".\", [System.StringComparison]::Ordinal)) {
                $candidate = $candidate.Substring(2)
            }
            if (
                $candidate.Equals($protectedRoot, [System.StringComparison]::OrdinalIgnoreCase) -or
                $candidate.StartsWith(
                    $protectedRoot + "\",
                    [System.StringComparison]::OrdinalIgnoreCase
                ) -or
                $candidate -match ('(?i)^' + [regex]::Escape($protectedRoot) + '[. ]+(?:\\|$)')
            ) {
                throw "$Label contains a protected reference."
            }
        }
    }
}

function Get-Phase3dBaseEnvironmentContract {
    [CmdletBinding()]
    param()

    $launchNameSet = New-Object 'System.Collections.Generic.HashSet[string]' (
        [System.StringComparer]::OrdinalIgnoreCase
    )
    foreach ($launchName in $phase3dGateLaunchEnvironmentNames) {
        if (-not $launchNameSet.Add($launchName)) {
            throw "Gate launch environment inventory is invalid."
        }
    }
    $values = New-Object 'System.Collections.Generic.Dictionary[string,string]' (
        [System.StringComparer]::Ordinal
    )
    $casefoldNames = New-Object 'System.Collections.Generic.HashSet[string]' (
        [System.StringComparer]::Ordinal
    )
    foreach ($entry in [Environment]::GetEnvironmentVariables(
            [EnvironmentVariableTarget]::Process
        ).GetEnumerator()) {
        $name = [string]$entry.Key
        if ($launchNameSet.Contains($name)) {
            if ($phase3dGateLaunchEnvironmentNames -cnotcontains $name) {
                throw "Gate launch environment variable casing is invalid."
            }
            continue
        }
        if ($name -cnotmatch '^[A-Za-z_][A-Za-z0-9_]*$') {
            throw "Gate base environment contains a non-canonical name."
        }
        $foldedName = $name.ToLowerInvariant()
        if (-not $casefoldNames.Add($foldedName)) {
            throw "Gate base environment contains a casefold collision."
        }
        $value = [string]$entry.Value
        if ($value.IndexOf([char]0) -ge 0) {
            throw "Gate base environment contains a null character."
        }
        $values.Add($name, $value)
    }

    foreach ($proxyName in @("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")) {
        foreach ($name in $values.Keys) {
            if ($name.Equals($proxyName, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw "Gate base environment contains a prohibited proxy binding."
            }
        }
    }

    $sortKeys = [string[]]@(
        foreach ($name in $values.Keys) {
            $name.ToLowerInvariant() + [char]0 + $name
        }
    )
    [Array]::Sort($sortKeys, [System.StringComparer]::Ordinal)
    $orderedNames = [string[]]@(
        foreach ($sortKey in $sortKeys) {
            $separator = $sortKey.IndexOf([char]0)
            $sortKey.Substring($separator + 1)
        }
    )
    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    $rows = foreach ($name in $orderedNames) {
        $valueBytes = $strictUtf8.GetBytes($values[$name])
        $nameJson = Get-Phase3dCanonicalStringArrayJson -Values @($name)
        $encodedName = $nameJson.Substring(1, $nameJson.Length - 2)
        $valueSha256 = Get-Phase3dSha256HexFromBytes -Bytes $valueBytes
        '{"name":' + $encodedName + ',"value_sha256":"' + $valueSha256 +
            '","value_utf8_bytes":' + $valueBytes.Length.ToString(
                [System.Globalization.CultureInfo]::InvariantCulture
            ) + '}'
    }
    $projection = "[" + ([string]::Join(",", [string[]]$rows)) + "]"
    $projectionSha256 = Get-Phase3dSha256HexFromBytes -Bytes $strictUtf8.GetBytes($projection)
    return [pscustomobject]@{
        Values = $values
        OrderedNames = $orderedNames
        Sha256 = $projectionSha256
    }
}

function Assert-Phase3dFileIdentity {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Identity,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ExpectedPath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ExpectedProvenance,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dExactProperties `
        -Object $Identity `
        -ExpectedNames @("path", "bytes", "sha256", "provenance") `
        -Label $Label
    if (
        ($Identity.path -isnot [string]) -or
        ([string]$Identity.path -cne $ExpectedPath) -or
        ($Identity.provenance -isnot [string]) -or
        ([string]$Identity.provenance -cne $ExpectedProvenance) -or
        ($Identity.bytes -isnot [long]) -or
        ([long]$Identity.bytes -le 0) -or
        ($Identity.sha256 -isnot [string]) -or
        ([string]$Identity.sha256 -cnotmatch '^[0-9A-F]{64}$')
    ) {
        throw "$Label has an invalid binding."
    }
    Assert-Phase3dCanonicalAbsolutePath -Path ([string]$Identity.path) -Label "$Label path"
    $file = Get-Item -LiteralPath ([string]$Identity.path) -Force
    if (
        $file.PSIsContainer -or
        ($file.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $file.FullName -cne [string]$Identity.path -or
        [long]$file.Length -ne [long]$Identity.bytes -or
        (Get-Phase3dSha256HexFromFile -Path ([string]$Identity.path)) -cne
            [string]$Identity.sha256
    ) {
        throw "$Label does not match the exact direct file."
    }
}

function Assert-Phase3dDirectoryIdentity {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Identity,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ExpectedPath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ExpectedProvenance,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dExactProperties `
        -Object $Identity `
        -ExpectedNames @("path", "bytes", "sha256", "provenance") `
        -Label $Label
    if (
        ($Identity.path -isnot [string]) -or
        ([string]$Identity.path -cne $ExpectedPath) -or
        ($Identity.provenance -isnot [string]) -or
        ([string]$Identity.provenance -cne $ExpectedProvenance) -or
        ($Identity.bytes -isnot [long]) -or
        ([long]$Identity.bytes -le 0) -or
        ([long]$Identity.bytes -gt 536870912) -or
        ($Identity.sha256 -isnot [string]) -or
        ([string]$Identity.sha256 -cnotmatch '^[0-9A-F]{64}$')
    ) {
        throw "$Label has an invalid binding."
    }
    Assert-Phase3dDirectDirectory -Path ([string]$Identity.path) -Label "$Label path"
}

function Assert-Phase3dDirectoryBinding {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Binding,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ExpectedPath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dExactProperties `
        -Object $Binding `
        -ExpectedNames @("path", "device", "inode") `
        -Label $Label `
        -RequireOrder
    if (
        ($Binding.path -isnot [string]) -or
        [string]$Binding.path -cne $ExpectedPath -or
        -not (Test-Phase3dJsonInteger -Value $Binding.device) -or
        -not (Test-Phase3dJsonInteger -Value $Binding.inode) -or
        [long]$Binding.device -lt 0 -or
        [long]$Binding.inode -lt 0
    ) {
        throw "$Label has an invalid path or identity."
    }
    Assert-Phase3dDirectDirectory -Path $ExpectedPath -Label $Label
}

function Open-Phase3dDirectoryIdentityLease {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dCanonicalAbsolutePath -Path $Path -Label "$Label path"
    Assert-Phase3dDirectDirectory -Path $Path -Label $Label

    $assemblyName = [System.Reflection.AssemblyName]::new(
        "MriePhase3dNativeDirectoryIdentity"
    )
    $assemblyBuilder = [System.Reflection.Emit.AssemblyBuilder]::DefineDynamicAssembly(
        $assemblyName,
        [System.Reflection.Emit.AssemblyBuilderAccess]::Run
    )
    $moduleBuilder = $assemblyBuilder.DefineDynamicModule(
        "MriePhase3dNativeDirectoryIdentity"
    )
    $typeAttributes = (
        [System.Reflection.TypeAttributes]::Public -bor
        [System.Reflection.TypeAttributes]::Abstract -bor
        [System.Reflection.TypeAttributes]::Sealed
    )
    $typeBuilder = $moduleBuilder.DefineType(
        "MriePhase3dNativeDirectoryIdentity",
        $typeAttributes
    )
    $methodAttributes = (
        [System.Reflection.MethodAttributes]::Public -bor
        [System.Reflection.MethodAttributes]::Static -bor
        [System.Reflection.MethodAttributes]::PinvokeImpl
    )
    # CharSet.Unicode maps this managed stub to the exact native CreateFileW export.
    $createFileMethod = $typeBuilder.DefinePInvokeMethod(
        "CreateFile",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [Microsoft.Win32.SafeHandles.SafeFileHandle],
        [Type[]]@(
            [string], [uint32], [uint32], [IntPtr], [uint32], [uint32], [IntPtr]
        ),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::Unicode
    )
    $getInformationMethod = $typeBuilder.DefinePInvokeMethod(
        "GetFileInformationByHandle",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [bool],
        [Type[]]@(
            [Microsoft.Win32.SafeHandles.SafeFileHandle],
            [IntPtr]
        ),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::None
    )
    $getHandleInformationMethod = $typeBuilder.DefinePInvokeMethod(
        "GetHandleInformation",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [bool],
        [Type[]]@(
            [Microsoft.Win32.SafeHandles.SafeFileHandle],
            [uint32].MakeByRefType()
        ),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::None
    )
    foreach ($method in @(
            $createFileMethod,
            $getInformationMethod,
            $getHandleInformationMethod
        )) {
        $method.SetImplementationFlags(
            $method.GetMethodImplementationFlags() -bor
            [System.Reflection.MethodImplAttributes]::PreserveSig
        )
    }
    $nativeType = $typeBuilder.CreateType()

    $fileReadAttributes = [uint32]0x00000080
    $fileShareReadWrite = [uint32]0x00000003
    $openExisting = [uint32]3
    $openDirectoryWithoutFollowingReparse = [uint32]0x02200000
    $handle = $nativeType::CreateFile(
        $Path,
        $fileReadAttributes,
        $fileShareReadWrite,
        [IntPtr]::Zero,
        $openExisting,
        $openDirectoryWithoutFollowingReparse,
        [IntPtr]::Zero
    )
    if ($null -eq $handle -or $handle.IsInvalid -or $handle.IsClosed) {
        if ($null -ne $handle) {
            $handle.Dispose()
        }
        throw "$Label native identity handle could not be opened."
    }

    $informationBytes = 52
    $informationBuffer = [IntPtr]::Zero
    try {
        $informationBuffer = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(
            $informationBytes
        )
        [uint32]$handleFlags = 0
        if (
            -not $nativeType::GetHandleInformation($handle, [ref]$handleFlags) -or
            ($handleFlags -band [uint32]1) -ne 0
        ) {
            throw "$Label native identity handle is inheritable or unqueryable."
        }
        if (-not $nativeType::GetFileInformationByHandle($handle, $informationBuffer)) {
            throw "$Label native identity information is unavailable."
        }

        $attributes = [int64](
            [int64][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $informationBuffer, 0
            ) -band 0xFFFFFFFFL
        )
        $volumeSerial = [int64](
            [int64][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $informationBuffer, 28
            ) -band 0xFFFFFFFFL
        )
        $fileIndexHigh = [int64](
            [int64][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $informationBuffer, 44
            ) -band 0xFFFFFFFFL
        )
        $fileIndexLow = [int64](
            [int64][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $informationBuffer, 48
            ) -band 0xFFFFFFFFL
        )
        $fileIndex = (
            [decimal]$fileIndexHigh * [decimal]4294967296L + [decimal]$fileIndexLow
        )
        if (
            ($attributes -band 0x00000400L) -ne 0 -or
            ($attributes -band 0x00000010L) -eq 0 -or
            $fileIndex -gt [decimal][long]::MaxValue
        ) {
            throw "$Label native identity is not one direct supported directory."
        }

        return [pscustomobject]@{
            Handle = $handle
            Path = $Path
            Device = $volumeSerial
            Inode = [long]$fileIndex
        }
    }
    catch {
        $handle.Dispose()
        throw
    }
    finally {
        if ($informationBuffer -ne [IntPtr]::Zero) {
            [System.Runtime.InteropServices.Marshal]::FreeHGlobal($informationBuffer)
        }
    }
}

function Assert-Phase3dEmptyDirectory {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Label
    )

    Assert-Phase3dDirectDirectory -Path $Path -Label $Label
    $enumerator = [System.IO.Directory]::EnumerateFileSystemEntries($Path).GetEnumerator()
    try {
        if ($enumerator.MoveNext()) {
            throw "$Label is not empty."
        }
    }
    finally {
        $enumerator.Dispose()
    }
}

function Get-Phase3dCompactJsonSha256 {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [ValidateRange(1, 100)]
        [int]$Depth
    )

    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    $json = ConvertTo-Json -InputObject $Value -Compress -Depth $Depth
    return Get-Phase3dSha256HexFromBytes -Bytes $strictUtf8.GetBytes($json)
}

function Get-Phase3dProbeModuleInventorySha256 {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Rows
    )

    $canonicalRows = @(
        foreach ($row in $Rows) {
            [pscustomobject][ordered]@{
                module = [string]$row.module
                origin_kind = [string]$row.origin_kind
                path = [string]$row.path
            }
        }
    )
    return Get-Phase3dCompactJsonSha256 -Value $canonicalRows -Depth 4
}

function New-Phase3dGateClaimConsumption {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Stage,

        [Parameter(Mandatory = $true)]
        [long]$Ordinal,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ClaimNonce,

        [Parameter(Mandatory = $true)]
        [long]$ParentPid,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$PlanSha256,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$ClaimSha256
    )

    $consumption = [ordered]@{
        schema_version = "mrie.phase3d_trusted_synthetic_gate_claim_consumption.v1"
        status = "GATE_CLAIM_CONSUMED_NONTERMINAL"
        stage = $Stage
        ordinal = $Ordinal
        claim_nonce = $ClaimNonce
        parent_pid = $ParentPid
        plan_sha256 = $PlanSha256
        claim_sha256 = $ClaimSha256
        consumed_at_utc = [datetimeoffset]::UtcNow.ToString(
            "yyyy-MM-ddTHH:mm:ss.ffffffZ",
            [System.Globalization.CultureInfo]::InvariantCulture
        )
    }
    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    $payload = $strictUtf8.GetBytes(
        (ConvertTo-Json -InputObject $consumption -Compress -Depth 4)
    )
    if ($payload.Length -le 0 -or $payload.Length -gt 4096) {
        throw "Trusted-synthetic claim-consumption evidence exceeded its byte envelope."
    }
    $stream = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $Path,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::Read,
            4096,
            [System.IO.FileOptions]::WriteThrough
        )
        $stream.Write($payload, 0, $payload.Length)
        $stream.Flush($true)
    }
    catch {
        throw "Trusted-synthetic gate claim was already consumed or could not be consumed."
    }
    finally {
        if ($null -ne $stream) {
            $stream.Dispose()
        }
    }
    $file = Get-Item -LiteralPath $Path -Force
    $sha256 = Get-Phase3dSha256HexFromFile -Path $Path
    if (
        $file.PSIsContainer -or
        ($file.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        $file.FullName -cne $Path -or
        [long]$file.Length -ne [long]$payload.Length -or
        $sha256 -cne (Get-Phase3dSha256HexFromBytes -Bytes $payload)
    ) {
        throw "Trusted-synthetic claim-consumption evidence changed after publication."
    }
    return [pscustomobject][ordered]@{
        path = $Path
        bytes = [long]$payload.Length
        sha256 = $sha256
    }
}

function Get-Phase3dMonotonicSeconds {
    return [double][System.Diagnostics.Stopwatch]::GetTimestamp() /
        [double][System.Diagnostics.Stopwatch]::Frequency
}

function Invoke-Phase3dTrustedSyntheticChild {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$ArgumentVector,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$WorkingDirectory,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.Dictionary[string, string]]$BaseEnvironment,

        [Parameter(Mandatory = $true)]
        [double]$MonotonicDeadline,

        [switch]$PytestIsolation
    )

    if ($ArgumentVector.Count -lt 2) {
        throw "Trusted-synthetic child argument vector is empty."
    }
    $deadlineValidationNow = Get-Phase3dMonotonicSeconds
    $boundedDeadline = [Math]::Min($MonotonicDeadline, $deadlineValidationNow + 900.0)
    $cleanupDeadline = [double]::PositiveInfinity
    $remainingMilliseconds = [Math]::Floor(
        ($boundedDeadline - $deadlineValidationNow) * 1000.0
    )
    if ($remainingMilliseconds -le 0) {
        throw "Trusted-synthetic child deadline expired before process creation."
    }
    $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $ArgumentVector[0]
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = $strictUtf8
    $startInfo.StandardErrorEncoding = $strictUtf8
    $startInfo.Environment.Clear()
    foreach ($environmentEntry in $BaseEnvironment.GetEnumerator()) {
        $startInfo.Environment[$environmentEntry.Key] = $environmentEntry.Value
    }
    if ($PytestIsolation.IsPresent) {
        $startInfo.Environment["PYTEST_ADDOPTS"] = ""
        $startInfo.Environment["PYTEST_PLUGINS"] = ""
        $startInfo.Environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    }
    foreach ($launchName in $phase3dGateLaunchEnvironmentNames) {
        if ($startInfo.Environment.ContainsKey($launchName)) {
            throw "Trusted-synthetic child environment retained a gate launch binding."
        }
    }
    for ($argumentIndex = 1; $argumentIndex -lt $ArgumentVector.Count; $argumentIndex++) {
        $startInfo.ArgumentList.Add($ArgumentVector[$argumentIndex])
    }

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    $processStarted = $false
    try {
        if (-not $process.Start()) {
            throw "Trusted-synthetic child process did not start."
        }
        $processStarted = $true
        $process.StandardInput.Close()

        $standardOutputBuilder = New-Object System.Text.StringBuilder
        $standardErrorBuilder = New-Object System.Text.StringBuilder
        $standardOutputBytes = 0L
        $standardErrorBytes = 0L
        $standardOutputBuffer = New-Object char[] 4096
        $standardErrorBuffer = New-Object char[] 4096
        $standardOutputComplete = $false
        $standardErrorComplete = $false
        $standardOutputTask = $process.StandardOutput.ReadAsync(
            $standardOutputBuffer, 0, $standardOutputBuffer.Length
        )
        $standardErrorTask = $process.StandardError.ReadAsync(
            $standardErrorBuffer, 0, $standardErrorBuffer.Length
        )
        $readDeadline = $boundedDeadline
        $captureLimitExceeded = $false
        $captureTimedOut = $false
        while (-not $standardOutputComplete -or -not $standardErrorComplete) {
            $activeTasks = New-Object 'System.Collections.Generic.List[System.Threading.Tasks.Task]'
            if (-not $standardOutputComplete) {
                $activeTasks.Add($standardOutputTask)
            }
            if (-not $standardErrorComplete) {
                $activeTasks.Add($standardErrorTask)
            }
            $waitMilliseconds = [Math]::Floor(
                ($readDeadline - (Get-Phase3dMonotonicSeconds)) * 1000.0
            )
            if ($waitMilliseconds -le 0) {
                $captureTimedOut = $true
                break
            }
            $completedTaskIndex = [System.Threading.Tasks.Task]::WaitAny(
                $activeTasks.ToArray(),
                [int][Math]::Min($waitMilliseconds, [int]::MaxValue)
            )
            if ($completedTaskIndex -lt 0) {
                $captureTimedOut = $true
                break
            }
            $completedTask = $activeTasks[$completedTaskIndex]
            if (
                -not $standardOutputComplete -and
                [object]::ReferenceEquals($completedTask, $standardOutputTask)
            ) {
                $readCharacters = [int]$standardOutputTask.GetAwaiter().GetResult()
                if ($readCharacters -eq 0) {
                    $standardOutputComplete = $true
                }
                else {
                    $standardOutputBytes += $strictUtf8.GetByteCount(
                        $standardOutputBuffer, 0, $readCharacters
                    )
                    if ($standardOutputBytes -gt 16777216L) {
                        $captureLimitExceeded = $true
                        break
                    }
                    [void]$standardOutputBuilder.Append(
                        $standardOutputBuffer, 0, $readCharacters
                    )
                    $standardOutputTask = $process.StandardOutput.ReadAsync(
                        $standardOutputBuffer, 0, $standardOutputBuffer.Length
                    )
                }
            }
            elseif (-not $standardErrorComplete) {
                $readCharacters = [int]$standardErrorTask.GetAwaiter().GetResult()
                if ($readCharacters -eq 0) {
                    $standardErrorComplete = $true
                }
                else {
                    $standardErrorBytes += $strictUtf8.GetByteCount(
                        $standardErrorBuffer, 0, $readCharacters
                    )
                    if ($standardErrorBytes -gt 16777216L) {
                        $captureLimitExceeded = $true
                        break
                    }
                    [void]$standardErrorBuilder.Append(
                        $standardErrorBuffer, 0, $readCharacters
                    )
                    $standardErrorTask = $process.StandardError.ReadAsync(
                        $standardErrorBuffer, 0, $standardErrorBuffer.Length
                    )
                }
            }
        }
        if ($captureTimedOut -or $captureLimitExceeded) {
            $process.Kill($true)
            $cleanupDeadline = [Math]::Min(
                $boundedDeadline + 30.0,
                (Get-Phase3dMonotonicSeconds) + 30.0
            )
            $cleanupWaitMilliseconds = [Math]::Floor(
                ($cleanupDeadline - (Get-Phase3dMonotonicSeconds)) * 1000.0
            )
            if (
                $cleanupWaitMilliseconds -le 0 -or
                -not $process.WaitForExit(
                    [int][Math]::Min($cleanupWaitMilliseconds, [int]::MaxValue)
                )
            ) {
                throw "Trusted-synthetic child process tree did not stop within cleanup grace."
            }
            if ($captureTimedOut) {
                throw "Trusted-synthetic child exceeded its bounded deadline."
            }
            throw "Trusted-synthetic child exceeded its capture hard limit."
        }
        $finalWaitMilliseconds = [Math]::Floor(
            ($readDeadline - (Get-Phase3dMonotonicSeconds)) * 1000.0
        )
        if (
            $finalWaitMilliseconds -le 0 -or
            -not $process.WaitForExit(
                [int][Math]::Min($finalWaitMilliseconds, [int]::MaxValue)
            )
        ) {
            $process.Kill($true)
            $cleanupDeadline = [Math]::Min(
                $boundedDeadline + 30.0,
                (Get-Phase3dMonotonicSeconds) + 30.0
            )
            $cleanupWaitMilliseconds = [Math]::Floor(
                ($cleanupDeadline - (Get-Phase3dMonotonicSeconds)) * 1000.0
            )
            if (
                $cleanupWaitMilliseconds -le 0 -or
                -not $process.WaitForExit(
                    [int][Math]::Min($cleanupWaitMilliseconds, [int]::MaxValue)
                )
            ) {
                throw "Trusted-synthetic child process tree did not stop within cleanup grace."
            }
            throw "Trusted-synthetic child exceeded its bounded deadline."
        }
        $process.WaitForExit()
        return [pscustomobject]@{
            ExitCode = [int]$process.ExitCode
            StandardOutput = $standardOutputBuilder.ToString()
            StandardError = $standardErrorBuilder.ToString()
            StandardOutputBytes = [int]$standardOutputBytes
            StandardErrorBytes = [int]$standardErrorBytes
        }
    }
    catch {
        if ($processStarted) {
            try {
                if (-not $process.HasExited) {
                    $process.Kill($true)
                    if ([double]::IsPositiveInfinity($cleanupDeadline)) {
                        $cleanupDeadline = [Math]::Min(
                            $boundedDeadline + 30.0,
                            (Get-Phase3dMonotonicSeconds) + 30.0
                        )
                    }
                    $cleanupWaitMilliseconds = [Math]::Floor(
                        ($cleanupDeadline - (Get-Phase3dMonotonicSeconds)) * 1000.0
                    )
                    if (
                        $cleanupWaitMilliseconds -le 0 -or
                        -not $process.WaitForExit(
                            [int][Math]::Min($cleanupWaitMilliseconds, [int]::MaxValue)
                        )
                    ) {
                        throw "Trusted-synthetic child cleanup exceeded its grace."
                    }
                }
            }
            catch {
                throw "Trusted-synthetic child cleanup failed closed."
            }
        }
        throw
    }
    finally {
        $process.Dispose()
    }
}

function Write-Phase3dTrustedSyntheticGateResult {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("GATE_VERIFIED_NONTERMINAL", "GATE_FAILED_NONTERMINAL")]
        [string]$Status,

        [Parameter(Mandatory = $true)]
        [string]$Stage,

        [Parameter(Mandatory = $true)]
        [string]$PlanSha256,

        [Parameter(Mandatory = $true)]
        [string]$ClaimSha256,

        [Parameter(Mandatory = $true)]
        [string]$CommandSha256,

        [Parameter(Mandatory = $true)]
        [ValidateSet("VERIFIED_NONTERMINAL", "FAILED_NONTERMINAL", "NOT_RUN")]
        [string]$DoctorStatus,

        [Parameter(Mandatory = $true)]
        [ValidateSet("VERIFIED_NONTERMINAL", "FAILED_NONTERMINAL", "NOT_RUN")]
        [string]$TestStatus,

        [Parameter(Mandatory = $true)]
        [string]$RuntimeIdentitySha256,

        [Parameter(Mandatory = $true)]
        [string]$DependencyIdentitySha256,

        [Parameter(Mandatory = $true)]
        [string]$SourceIdentitySha256,

        [Parameter(Mandatory = $true)]
        [string]$GitIdentitySha256,

        [Parameter(Mandatory = $true)]
        [ValidateSet("VERIFIED_NONTERMINAL", "FAILED_NONTERMINAL", "NOT_RUN")]
        [string]$StageProbeStatus,

        [Parameter(Mandatory = $true)]
        [string]$StageProbeBindingSha256,

        [Parameter(Mandatory = $true)]
        [string]$StageRuntimeTreeSha256,

        [Parameter(Mandatory = $true)]
        [string]$StageProbeResultSha256,

        [Parameter(Mandatory = $true)]
        [object]$ClaimConsumption
    )

    Assert-Phase3dExactProperties `
        -Object $ClaimConsumption `
        -ExpectedNames @("path", "bytes", "sha256") `
        -Label "Gate claim-consumption result" `
        -RequireOrder
    $result = [ordered]@{
        schema_version = "mrie.phase3d_trusted_synthetic_gate_result.v3"
        status = $Status
        stage = $Stage
        plan_sha256 = $PlanSha256
        claim_sha256 = $ClaimSha256
        command_sha256 = $CommandSha256
        doctor_status = $DoctorStatus
        test_status = $TestStatus
        runtime_identity_sha256 = $RuntimeIdentitySha256
        dependency_identity_sha256 = $DependencyIdentitySha256
        source_identity_sha256 = $SourceIdentitySha256
        git_identity_sha256 = $GitIdentitySha256
        stage_probe_status = $StageProbeStatus
        stage_probe_binding_sha256 = $StageProbeBindingSha256
        stage_runtime_tree_sha256 = $StageRuntimeTreeSha256
        stage_probe_result_sha256 = $StageProbeResultSha256
        claim_consumption = $ClaimConsumption
        network_status = "PROHIBITED_AND_UNOBSERVED"
        protected_reference_status = "REFUSED_BEFORE_PROCESS_CREATE"
        assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        atomic_filesystem_capacity_enforcement = $false
        outside_root_filesystem_effects = "NOT_VERIFIED"
        network_egress_protection = $false
        native_egress = "NOT_VERIFIED"
        clean_environment_proof = $false
        hermeticity = $false
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
    }
    Assert-Phase3dTrustedSyntheticGateAssurance `
        -Mapping ([pscustomobject]$result) `
        -ExpectedProcessTreeContainment "UNPROVABLE" `
        -Label "Gate result"
    $resultJson = $result | ConvertTo-Json -Compress -Depth 10
    [Console]::Out.Write($resultJson + [char]10)
}

function Invoke-Phase3dTrustedSyntheticRuntimeGate {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$AuthorizedRoot
    )

    $resultStage = "UNVERIFIED"
    $resultPlanSha256 = "NOT_VERIFIED"
    $resultClaimSha256 = "NOT_VERIFIED"
    $resultCommandSha256 = "NOT_VERIFIED"
    $resultDoctorStatus = "NOT_RUN"
    $resultTestStatus = "NOT_RUN"
    $resultRuntimeIdentitySha256 = "NOT_VERIFIED"
    $resultDependencyIdentitySha256 = "NOT_VERIFIED"
    $resultSourceIdentitySha256 = "NOT_VERIFIED"
    $resultGitIdentitySha256 = "NOT_VERIFIED"
    $resultStageProbeStatus = "NOT_RUN"
    $resultStageProbeBindingSha256 = "NOT_VERIFIED"
    $resultStageRuntimeTreeSha256 = "NOT_VERIFIED"
    $resultStageProbeResultSha256 = "NOT_VERIFIED"
    $resultClaimConsumption = [pscustomobject][ordered]@{
        path = "NOT_VERIFIED"
        bytes = 0L
        sha256 = "NOT_VERIFIED"
    }
    $workDeadline = [double]::PositiveInfinity
    $cleanupDeadline = [double]::PositiveInfinity
    $evidenceDeadline = [double]::PositiveInfinity
    $launchSecretBytes = $null
    $currentDirectoryLease = $null
    try {
        Assert-Phase3dCanonicalAbsolutePath -Path $AuthorizedRoot -Label "Authorized root"
        Assert-Phase3dDirectDirectory -Path $AuthorizedRoot -Label "Authorized root"
        $launchValues = @{}
        foreach ($launchName in $phase3dGateLaunchEnvironmentNames) {
            $launchValue = [Environment]::GetEnvironmentVariable(
                $launchName,
                [EnvironmentVariableTarget]::Process
            )
            if ([string]::IsNullOrWhiteSpace($launchValue)) {
                throw "Trusted-synthetic gate launch bindings are incomplete."
            }
            $launchValues[$launchName] = [string]$launchValue
        }
        if (
            $launchValues["MRIE_PHASE3D_GATE_PLAN_SHA256"] -cnotmatch '^[0-9A-F]{64}$' -or
            $launchValues["MRIE_PHASE3D_GATE_CLAIM_SHA256"] -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "Trusted-synthetic gate launch digests are invalid."
        }
        $resultPlanSha256 = $launchValues["MRIE_PHASE3D_GATE_PLAN_SHA256"]
        $resultClaimSha256 = $launchValues["MRIE_PHASE3D_GATE_CLAIM_SHA256"]

        Assert-Phase3dCanonicalAbsolutePath `
            -Path $launchValues["MRIE_PHASE3D_GATE_PLAN"] `
            -Label "Trusted-synthetic gate plan"
        Assert-Phase3dCanonicalAbsolutePath `
            -Path $launchValues["MRIE_PHASE3D_GATE_CLAIM"] `
            -Label "Trusted-synthetic gate claim"
        $governedGateBase = Join-Path $AuthorizedRoot (
            "build\phase3d-trusted-synthetic-evidence\" +
            "phase3d-silver-reproduction-entry-candidate-1"
        )
        $governedGatePrefix = $governedGateBase + "\"
        if (
            -not $launchValues["MRIE_PHASE3D_GATE_PLAN"].StartsWith(
                $governedGatePrefix,
                [System.StringComparison]::Ordinal
            ) -or
            -not $launchValues["MRIE_PHASE3D_GATE_CLAIM"].StartsWith(
                $governedGatePrefix,
                [System.StringComparison]::Ordinal
            )
        ) {
            throw "Trusted-synthetic gate plan or claim escaped its governed rehearsal prefix."
        }
        $planRelativeComponents = $launchValues["MRIE_PHASE3D_GATE_PLAN"].Substring(
            $governedGatePrefix.Length
        ).Split([char]0x5C)
        $claimRelativeComponents = $launchValues["MRIE_PHASE3D_GATE_CLAIM"].Substring(
            $governedGatePrefix.Length
        ).Split([char]0x5C)
        if (
            $planRelativeComponents.Count -ne 4 -or
            $claimRelativeComponents.Count -ne 4 -or
            $planRelativeComponents[0] -cne $claimRelativeComponents[0] -or
            -not $planRelativeComponents[0].StartsWith(
                "rehearsal-", [System.StringComparison]::Ordinal
            ) -or
            $planRelativeComponents[1] -cne "scratch-environment" -or
            $claimRelativeComponents[1] -cne "scratch-environment" -or
            $planRelativeComponents[2] -cne "runtime-gate" -or
            $claimRelativeComponents[2] -cne "runtime-gate"
        ) {
            throw "Trusted-synthetic gate plan and claim paths changed governed layout."
        }
        $reproductionId = $planRelativeComponents[0].Substring("rehearsal-".Length)
        if ($reproductionId -cnotmatch '^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$') {
            throw "Trusted-synthetic gate reproduction identifier is invalid."
        }
        $runtimeGateDirectory = Join-Path $governedGateBase (
            "rehearsal-" + $reproductionId + "\scratch-environment\runtime-gate"
        )
        $scratchEnvironmentDirectory = Split-Path -LiteralPath $runtimeGateDirectory -Parent
        $expectedGatePaths = @(
            [pscustomobject]@{
                Stage = "DISPOSABLE_SOURCE"
                Ordinal = 1L
                Plan = Join-Path $runtimeGateDirectory "disposable-source-plan.json"
                Claim = Join-Path $runtimeGateDirectory "disposable-source-claim.json"
                Target = Join-Path $scratchEnvironmentDirectory "source\src"
                Cache = Join-Path $runtimeGateDirectory "disposable-source-bytecode-cache"
                Consumption = Join-Path `
                    $runtimeGateDirectory `
                    "disposable-source-claim-consumption.json"
            },
            [pscustomobject]@{
                Stage = "ACTIVATED_RUNTIME"
                Ordinal = 2L
                Plan = Join-Path $runtimeGateDirectory "activated-runtime-plan.json"
                Claim = Join-Path $runtimeGateDirectory "activated-runtime-claim.json"
                Target = Join-Path $scratchEnvironmentDirectory "worker-site"
                Cache = Join-Path $runtimeGateDirectory "activated-runtime-bytecode-cache"
                Consumption = Join-Path `
                    $runtimeGateDirectory `
                    "activated-runtime-claim-consumption.json"
            }
        )
        $selectedGatePaths = $null
        foreach ($candidateGatePaths in $expectedGatePaths) {
            if (
                $launchValues["MRIE_PHASE3D_GATE_PLAN"] -ceq $candidateGatePaths.Plan -and
                $launchValues["MRIE_PHASE3D_GATE_CLAIM"] -ceq $candidateGatePaths.Claim
            ) {
                $selectedGatePaths = $candidateGatePaths
            }
        }
        if ($null -eq $selectedGatePaths) {
            throw "Trusted-synthetic gate plan and claim are not one exact stage pair."
        }
        $resultStage = $selectedGatePaths.Stage
        Assert-Phase3dNoProtectedReference `
            -Value $selectedGatePaths.Plan `
            -AuthorizedRoot $AuthorizedRoot `
            -Label "Trusted-synthetic gate plan path"
        Assert-Phase3dNoProtectedReference `
            -Value $selectedGatePaths.Claim `
            -AuthorizedRoot $AuthorizedRoot `
            -Label "Trusted-synthetic gate claim path"
        foreach ($stagePath in @(
                $selectedGatePaths.Target,
                $selectedGatePaths.Cache,
                $selectedGatePaths.Consumption
            )) {
            Assert-Phase3dCanonicalAbsolutePath `
                -Path $stagePath `
                -Label "Trusted-synthetic gate stage path"
            Assert-Phase3dNoProtectedReference `
                -Value $stagePath `
                -AuthorizedRoot $AuthorizedRoot `
                -Label "Trusted-synthetic gate stage path"
        }
        foreach ($governedDirectory in @(
                (Join-Path $AuthorizedRoot "build"),
                (Join-Path $AuthorizedRoot "build\phase3d-trusted-synthetic-evidence"),
                $governedGateBase,
                (Join-Path $governedGateBase ("rehearsal-" + $reproductionId)),
                (Split-Path -LiteralPath $runtimeGateDirectory -Parent),
                $runtimeGateDirectory,
                $selectedGatePaths.Target,
                $selectedGatePaths.Cache
            )) {
            Assert-Phase3dDirectDirectory `
                -Path $governedDirectory `
                -Label "Trusted-synthetic gate governed directory"
        }

        $planFile = Get-Item -LiteralPath $selectedGatePaths.Plan -Force
        $claimFile = Get-Item -LiteralPath $selectedGatePaths.Claim -Force
        foreach ($boundFile in @($planFile, $claimFile)) {
            if (
                $boundFile.PSIsContainer -or
                ($boundFile.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                $boundFile.Length -le 0 -or
                $boundFile.Length -gt 32768
            ) {
                throw "Trusted-synthetic gate input is not one bounded direct file."
            }
        }
        $planBytes = [System.IO.File]::ReadAllBytes($selectedGatePaths.Plan)
        $claimBytes = [System.IO.File]::ReadAllBytes($selectedGatePaths.Claim)
        if (
            (Get-Phase3dSha256HexFromBytes -Bytes $planBytes) -cne $resultPlanSha256 -or
            (Get-Phase3dSha256HexFromBytes -Bytes $claimBytes) -cne $resultClaimSha256
        ) {
            throw "Trusted-synthetic gate input digest mismatch."
        }
        $plan = ConvertFrom-Phase3dStrictJsonBytes -Bytes $planBytes -Label "Gate plan"
        $claim = ConvertFrom-Phase3dStrictJsonBytes -Bytes $claimBytes -Label "Gate claim"

        Assert-Phase3dExactProperties -Object $plan -ExpectedNames @(
            "schema_version", "status", "stage", "ordinal", "authorized_root",
            "powershell7_identity", "gate_identity", "doctor_identity", "test_identity",
            "runtime_identity", "dependency_identity", "source_identity", "git_identity",
            "stage_probe_binding", "bytecode_cache_contract", "claim_consumption_contract",
            "canonical_argv", "canonical_environment", "canonical_cwd", "command_sha256",
            "selector_inventory", "deadline_contract", "capture_contract", "job_contract",
            "handle_contract", "network_contract", "protected_reference_contract",
            "assurance_profile", "identity_assurance",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "filesystem_containment",
            "filesystem_access_evidence", "atomic_filesystem_capacity_enforcement",
            "outside_root_filesystem_effects", "network_egress_protection", "native_egress",
            "clean_environment_proof", "hermeticity", "accepted_data_access",
            "process_tree_containment"
        ) -Label "Gate plan" -RequireOrder
        Assert-Phase3dExactProperties -Object $claim -ExpectedNames @(
            "schema_version", "status", "stage", "ordinal", "claim_nonce", "parent_pid",
            "plan_path", "plan_sha256", "command_sha256", "monotonic_deadline",
            "launch_secret_sha256", "environment_sha256", "plan_hmac_sha256",
            "assurance_profile", "identity_assurance",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "filesystem_containment",
            "filesystem_access_evidence", "atomic_filesystem_capacity_enforcement",
            "outside_root_filesystem_effects", "network_egress_protection", "native_egress",
            "clean_environment_proof", "hermeticity", "accepted_data_access",
            "process_tree_containment"
        ) -Label "Gate claim" -RequireOrder
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.ordinal) -or
            -not (Test-Phase3dJsonInteger -Value $claim.ordinal) -or
            [string]$plan.schema_version -cne "mrie.phase3d_trusted_synthetic_gate_plan.v3" -or
            [string]$plan.status -cne "GATE_PLAN_ISSUED_NONTERMINAL" -or
            [string]$claim.schema_version -cne "mrie.phase3d_trusted_synthetic_gate_claim.v2" -or
            [string]$claim.status -cne "GATE_CLAIM_ISSUED_NONTERMINAL" -or
            [string]$plan.stage -cne $selectedGatePaths.Stage -or
            [string]$claim.stage -cne $selectedGatePaths.Stage -or
            [long]$plan.ordinal -ne $selectedGatePaths.Ordinal -or
            [long]$claim.ordinal -ne $selectedGatePaths.Ordinal -or
            [string]$plan.authorized_root -cne $AuthorizedRoot -or
            [string]$claim.plan_path -cne $selectedGatePaths.Plan -or
            [string]$claim.plan_sha256 -cne $resultPlanSha256 -or
            [string]$claim.command_sha256 -cne [string]$plan.command_sha256
        ) {
            throw "Trusted-synthetic gate plan and claim binding mismatch."
        }
        Assert-Phase3dTrustedSyntheticGateAssurance `
            -Mapping $plan `
            -ExpectedProcessTreeContainment "UNPROVABLE" `
            -Label "Gate plan"
        Assert-Phase3dTrustedSyntheticGateAssurance `
            -Mapping $claim `
            -ExpectedProcessTreeContainment "UNPROVABLE" `
            -Label "Gate claim"
        if (
            ($claim.claim_nonce -isnot [string]) -or
            ([string]$claim.claim_nonce -cnotmatch '^[0-9a-f]{64}$') -or
            -not (Test-Phase3dJsonInteger -Value $claim.parent_pid) -or
            [long]$claim.parent_pid -le 0 -or
            ($claim.monotonic_deadline -isnot [double]) -or
            [double]$claim.monotonic_deadline -le (Get-Phase3dMonotonicSeconds) -or
            [double]$claim.monotonic_deadline -gt ((Get-Phase3dMonotonicSeconds) + 900.0) -or
            [string]$claim.launch_secret_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$claim.environment_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$claim.plan_hmac_sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "Trusted-synthetic gate claim values are invalid."
        }
        $parentProcess = (Get-Process -Id $PID -ErrorAction Stop).Parent
        if ($null -eq $parentProcess -or [long]$parentProcess.Id -ne [long]$claim.parent_pid) {
            throw "Trusted-synthetic gate parent process identity mismatch."
        }

        if ($launchValues["MRIE_PHASE3D_GATE_LAUNCH_SECRET"] -cnotmatch '^[0-9A-F]{64}$') {
            throw "Trusted-synthetic gate launch secret encoding is invalid."
        }
        $launchSecretBytes = [Convert]::FromHexString(
            $launchValues["MRIE_PHASE3D_GATE_LAUNCH_SECRET"]
        )
        if (
            $launchSecretBytes.Length -ne 32 -or
            (Get-Phase3dSha256HexFromBytes -Bytes $launchSecretBytes) -cne
                [string]$claim.launch_secret_sha256
        ) {
            throw "Trusted-synthetic gate launch secret identity is invalid."
        }
        $hmac = [System.Security.Cryptography.HMACSHA256]::new($launchSecretBytes)
        try {
            $computedPlanHmac = [Convert]::ToHexString($hmac.ComputeHash($planBytes))
        }
        finally {
            $hmac.Dispose()
        }
        if (-not [System.Security.Cryptography.CryptographicOperations]::FixedTimeEquals(
                [Convert]::FromHexString($computedPlanHmac),
                [Convert]::FromHexString([string]$claim.plan_hmac_sha256)
            )) {
            throw "Trusted-synthetic gate plan authentication failed."
        }

        $baseEnvironment = Get-Phase3dBaseEnvironmentContract
        Assert-Phase3dExactProperties `
            -Object $plan.canonical_environment `
            -ExpectedNames @(
                "base_environment_sha256", "ordered_base_names", "launch_binding_names"
            ) `
            -Label "Gate canonical environment"
        Assert-Phase3dExactStringSequence `
            -Actual @($plan.canonical_environment.ordered_base_names) `
            -Expected $baseEnvironment.OrderedNames `
            -Label "Gate canonical base environment names"
        Assert-Phase3dExactStringSequence `
            -Actual @($plan.canonical_environment.launch_binding_names) `
            -Expected $phase3dGateLaunchEnvironmentNames `
            -Label "Gate launch binding names"
        if (
            [string]$plan.canonical_environment.base_environment_sha256 -cne
                $baseEnvironment.Sha256 -or
            [string]$claim.environment_sha256 -cne $baseEnvironment.Sha256
        ) {
            throw "Trusted-synthetic gate base environment identity mismatch."
        }
        if (
            -not $baseEnvironment.Values.ContainsKey("PSModulePath") -or
            -not $baseEnvironment.Values.ContainsKey("TEMP") -or
            -not $baseEnvironment.Values.ContainsKey("PYTHONPYCACHEPREFIX") -or
            $baseEnvironment.Values["PSModulePath"] -cne $baseEnvironment.Values["TEMP"] -or
            $baseEnvironment.Values["PYTHONPYCACHEPREFIX"] -cne $selectedGatePaths.Cache
        ) {
            throw "Trusted-synthetic gate runtime temp or bytecode-cache binding is invalid."
        }
        foreach ($environmentValue in $baseEnvironment.Values.Values) {
            Assert-Phase3dNoProtectedReference `
                -Value $environmentValue `
                -AuthorizedRoot $AuthorizedRoot `
                -Label "Gate base environment"
        }
        Assert-Phase3dDirectDirectory `
            -Path $baseEnvironment.Values["PSModulePath"] `
            -Label "Gate PowerShell module path"

        Assert-Phase3dExactProperties `
            -Object $plan.canonical_cwd `
            -ExpectedNames @("path", "device", "inode") `
            -Label "Gate canonical working directory"
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.canonical_cwd.device) -or
            -not (Test-Phase3dJsonInteger -Value $plan.canonical_cwd.inode) -or
            [string]$plan.canonical_cwd.path -cne $AuthorizedRoot -or
            [long]$plan.canonical_cwd.device -lt 0 -or
            [long]$plan.canonical_cwd.inode -lt 0
        ) {
            throw "Trusted-synthetic gate working-directory identity is invalid."
        }
        $actualCurrentDirectory = [IO.Path]::GetFullPath(
            [Environment]::CurrentDirectory
        )
        if ($actualCurrentDirectory -cne $AuthorizedRoot) {
            throw "Trusted-synthetic gate actual working-directory path is invalid."
        }
        $currentDirectoryLease = Open-Phase3dDirectoryIdentityLease `
            -Path $actualCurrentDirectory `
            -Label "Trusted-synthetic gate actual working directory"
        if (
            $currentDirectoryLease.Path -cne [string]$plan.canonical_cwd.path -or
            [long]$currentDirectoryLease.Device -ne [long]$plan.canonical_cwd.device -or
            [long]$currentDirectoryLease.Inode -ne [long]$plan.canonical_cwd.inode
        ) {
            throw "Trusted-synthetic gate actual working-directory identity changed."
        }

        $expectedPowerShellPath = [Environment]::ProcessPath
        $expectedGatePath = Join-Path $AuthorizedRoot "scripts\check.ps1"
        $expectedDoctorPath = Join-Path $AuthorizedRoot "src\mrie\doctor.py"
        $expectedTestPath = Join-Path $AuthorizedRoot "tests\test_ir_s1_synthetic_gate.py"
        $expectedRuntimePath = Join-Path $AuthorizedRoot ".venv\Scripts\python.exe"
        $expectedDependencyPath = Join-Path $AuthorizedRoot ".venv"
        $expectedSourcePath = Join-Path $AuthorizedRoot "src"
        $expectedGitPath = "C:\Program Files\Git\cmd\git.exe"
        Assert-Phase3dFileIdentity $plan.powershell7_identity $expectedPowerShellPath `
            "PROJECT_STANDARD_POWERSHELL7_IDENTITY" "Gate PowerShell 7 identity"
        Assert-Phase3dFileIdentity $plan.gate_identity $expectedGatePath `
            "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY" "Gate script identity"
        Assert-Phase3dFileIdentity $plan.doctor_identity $expectedDoctorPath `
            "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY" "Gate Doctor identity"
        Assert-Phase3dFileIdentity $plan.test_identity $expectedTestPath `
            "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY" "Gate test identity"
        Assert-Phase3dFileIdentity $plan.runtime_identity $expectedRuntimePath `
            "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY" "Gate runtime identity"
        Assert-Phase3dDirectoryIdentity $plan.dependency_identity $expectedDependencyPath `
            "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_TREE_IDENTITY" "Gate dependency identity"
        Assert-Phase3dDirectoryIdentity $plan.source_identity $expectedSourcePath `
            "TRUSTED_SYNTHETIC_GATE_SOURCE_TREE_IDENTITY" "Gate source identity"
        Assert-Phase3dFileIdentity $plan.git_identity $expectedGitPath `
            "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY" "Gate Git identity"
        if (
            [long]$plan.dependency_identity.bytes -ne 406412876L -or
            [string]$plan.dependency_identity.sha256 -cne
                "3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0"
        ) {
            throw "Trusted-synthetic gate dependency attestation is not the accepted inventory."
        }
        foreach ($identity in @(
                $plan.powershell7_identity, $plan.gate_identity, $plan.doctor_identity,
                $plan.test_identity, $plan.runtime_identity, $plan.dependency_identity,
                $plan.source_identity, $plan.git_identity
            )) {
            Assert-Phase3dNoProtectedReference `
                -Value ([string]$identity.path) `
                -AuthorizedRoot $AuthorizedRoot `
                -Label "Gate identity"
        }

        Assert-Phase3dExactProperties `
            -Object $plan.canonical_argv `
            -ExpectedNames @("ordered_values", "sha256") `
            -Label "Gate canonical argv"
        $expectedCanonicalArgv = @(
            $expectedPowerShellPath, "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
            $expectedGatePath, "-Phase3dTrustedSyntheticRuntimeGate"
        )
        Assert-Phase3dExactStringSequence `
            -Actual @($plan.canonical_argv.ordered_values) `
            -Expected $expectedCanonicalArgv `
            -Label "Gate canonical argv"
        $canonicalArgvSha256 = Get-Phase3dCanonicalStringArraySha256 -Values $expectedCanonicalArgv
        if (
            [string]$plan.canonical_argv.sha256 -cne $canonicalArgvSha256 -or
            [string]$plan.command_sha256 -cne $canonicalArgvSha256
        ) {
            throw "Trusted-synthetic gate command identity mismatch."
        }
        $resultCommandSha256 = $canonicalArgvSha256

        Assert-Phase3dExactProperties `
            -Object $plan.selector_inventory `
            -ExpectedNames @("count", "ordered_values", "sha256") `
            -Label "Gate selector inventory"
        Assert-Phase3dExactStringSequence `
            -Actual @($plan.selector_inventory.ordered_values) `
            -Expected $phase3dGateSelectors `
            -Label "Gate selector inventory"
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.selector_inventory.count) -or
            [long]$plan.selector_inventory.count -ne 2L -or
            [string]$plan.selector_inventory.sha256 -cne
                (Get-Phase3dCanonicalStringArraySha256 -Values $phase3dGateSelectors)
        ) {
            throw "Trusted-synthetic gate selector identity mismatch."
        }

        Assert-Phase3dExactProperties `
            -Object $plan.bytecode_cache_contract `
            -ExpectedNames @(
                "path", "device", "inode", "initial_entry_count",
                "required_final_entry_count", "policy"
            ) `
            -Label "Gate bytecode-cache contract" `
            -RequireOrder
        if (
            ($plan.bytecode_cache_contract.path -isnot [string]) -or
            [string]$plan.bytecode_cache_contract.path -cne $selectedGatePaths.Cache -or
            -not (Test-Phase3dJsonInteger -Value $plan.bytecode_cache_contract.device) -or
            -not (Test-Phase3dJsonInteger -Value $plan.bytecode_cache_contract.inode) -or
            -not (Test-Phase3dJsonInteger `
                -Value $plan.bytecode_cache_contract.initial_entry_count) -or
            -not (Test-Phase3dJsonInteger `
                -Value $plan.bytecode_cache_contract.required_final_entry_count) -or
            [long]$plan.bytecode_cache_contract.device -lt 0 -or
            [long]$plan.bytecode_cache_contract.inode -lt 0 -or
            [long]$plan.bytecode_cache_contract.initial_entry_count -ne 0L -or
            [long]$plan.bytecode_cache_contract.required_final_entry_count -ne 0L -or
            [string]$plan.bytecode_cache_contract.policy -cne
                "FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"
        ) {
            throw "Trusted-synthetic gate bytecode-cache contract is invalid."
        }
        Assert-Phase3dEmptyDirectory `
            -Path $selectedGatePaths.Cache `
            -Label "Trusted-synthetic gate bytecode cache"

        Assert-Phase3dExactProperties `
            -Object $plan.claim_consumption_contract `
            -ExpectedNames @("path", "schema_version", "status", "creation", "flush", "collision") `
            -Label "Gate claim-consumption contract" `
            -RequireOrder
        if (
            ($plan.claim_consumption_contract.path -isnot [string]) -or
            [string]$plan.claim_consumption_contract.path -cne
                $selectedGatePaths.Consumption -or
            [string]$plan.claim_consumption_contract.schema_version -cne
                "mrie.phase3d_trusted_synthetic_gate_claim_consumption.v1" -or
            [string]$plan.claim_consumption_contract.status -cne
                "CLAIM_CONSUMPTION_REQUIRED_NONTERMINAL" -or
            [string]$plan.claim_consumption_contract.creation -cne
                "CREATE_NEW_BEFORE_ANY_PYTHON_CHILD" -or
            [string]$plan.claim_consumption_contract.flush -cne
                "FLUSH_TO_DISK_BEFORE_ANY_PYTHON_CHILD" -or
            [string]$plan.claim_consumption_contract.collision -cne
                "REFUSE_BEFORE_ANY_PYTHON_CHILD"
        ) {
            throw "Trusted-synthetic gate claim-consumption contract is invalid."
        }

        Assert-Phase3dExactProperties `
            -Object $plan.deadline_contract `
            -ExpectedNames @(
                "deadline_utc", "work_seconds", "cleanup_grace_seconds",
                "evidence_grace_seconds", "outer_timeout_seconds"
            ) `
            -Label "Gate deadline contract" `
            -RequireOrder
        $parsedDeadlineUtc = [datetimeoffset]::MinValue
        $deadlineValidationNow = [datetimeoffset]::UtcNow
        $monotonicValidationNow = Get-Phase3dMonotonicSeconds
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.deadline_contract.work_seconds) -or
            -not (Test-Phase3dJsonInteger -Value $plan.deadline_contract.cleanup_grace_seconds) -or
            -not (Test-Phase3dJsonInteger -Value $plan.deadline_contract.evidence_grace_seconds) -or
            -not (Test-Phase3dJsonInteger -Value $plan.deadline_contract.outer_timeout_seconds) -or
            [string]$plan.deadline_contract.deadline_utc -cnotmatch
                '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$' -or
            -not [datetimeoffset]::TryParseExact(
                [string]$plan.deadline_contract.deadline_utc,
                "yyyy-MM-ddTHH:mm:ss.ffffffZ",
                [System.Globalization.CultureInfo]::InvariantCulture,
                [System.Globalization.DateTimeStyles]::AssumeUniversal,
                [ref]$parsedDeadlineUtc
            ) -or
            $parsedDeadlineUtc -le $deadlineValidationNow -or
            $parsedDeadlineUtc -gt $deadlineValidationNow.AddSeconds(900.0) -or
            [long]$plan.deadline_contract.work_seconds -ne 900L -or
            [long]$plan.deadline_contract.cleanup_grace_seconds -ne 30L -or
            [long]$plan.deadline_contract.evidence_grace_seconds -ne 10L -or
            [long]$plan.deadline_contract.outer_timeout_seconds -ne 940L
        ) {
            throw "Trusted-synthetic gate deadline contract is invalid."
        }
        $utcRemainingSeconds = ($parsedDeadlineUtc - $deadlineValidationNow).TotalSeconds
        $monotonicRemainingSeconds =
            [double]$claim.monotonic_deadline - $monotonicValidationNow
        if ([Math]::Abs($utcRemainingSeconds - $monotonicRemainingSeconds) -gt 2.0) {
            throw "Trusted-synthetic gate wall-clock and monotonic deadlines diverged."
        }
        $workDeadline = [double]$claim.monotonic_deadline
        $cleanupDeadline = $workDeadline +
            [double]$plan.deadline_contract.cleanup_grace_seconds
        $evidenceDeadline = $cleanupDeadline +
            [double]$plan.deadline_contract.evidence_grace_seconds
        Assert-Phase3dExactProperties $plan.capture_contract @(
            "stdout_hard_limit_bytes", "stdout_retain_limit_bytes",
            "stderr_hard_limit_bytes", "complete_result_required"
        ) "Gate capture contract"
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.capture_contract.stdout_hard_limit_bytes) -or
            -not (Test-Phase3dJsonInteger -Value $plan.capture_contract.stdout_retain_limit_bytes) -or
            -not (Test-Phase3dJsonInteger -Value $plan.capture_contract.stderr_hard_limit_bytes) -or
            [long]$plan.capture_contract.stdout_hard_limit_bytes -ne 16777216L -or
            [long]$plan.capture_contract.stdout_retain_limit_bytes -ne 32768L -or
            [long]$plan.capture_contract.stderr_hard_limit_bytes -ne 16777216L -or
            ($plan.capture_contract.complete_result_required -isnot [bool]) -or
            -not [bool]$plan.capture_contract.complete_result_required
        ) {
            throw "Trusted-synthetic gate capture contract is invalid."
        }

        Assert-Phase3dExactProperties $plan.job_contract @(
            "admission", "creation", "resume", "name", "worker_query_before_plan",
            "kill_on_close", "active_process_limit", "pass_requires"
        ) "Gate Job contract"
        Assert-Phase3dExactStringSequence @($plan.job_contract.pass_requires) @(
            "JOB_MEMBERSHIP_CONFIRMED", "LIMITS_CONFIRMED", "PROCESS_TREE_STATUS_EMPTY",
            "ACTIVE_PROCESSES_AFTER_ZERO"
        ) "Gate Job pass requirements"
        if (
            -not (Test-Phase3dJsonInteger -Value $plan.job_contract.active_process_limit) -or
            [string]$plan.job_contract.admission -cne "PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE" -or
            [string]$plan.job_contract.creation -cne "CREATE_SUSPENDED" -or
            [string]$plan.job_contract.resume -cne "ONLY_AFTER_ATOMIC_JOB_ASSIGNMENT" -or
            [string]$plan.job_contract.name -cne
                ("Local\MRIE_PHASE3D_SYNTHETIC_" + [string]$claim.claim_nonce) -or
            ($plan.job_contract.worker_query_before_plan -isnot [bool]) -or
            -not [bool]$plan.job_contract.worker_query_before_plan -or
            ($plan.job_contract.kill_on_close -isnot [bool]) -or
            -not [bool]$plan.job_contract.kill_on_close -or
            [long]$plan.job_contract.active_process_limit -ne 16L
        ) {
            throw "Trusted-synthetic gate Job contract is invalid."
        }
        Assert-Phase3dExactProperties $plan.handle_contract @(
            "inheritance", "inherited_handles", "parent_retained_handles",
            "protected_data_handles"
        ) "Gate handle contract"
        Assert-Phase3dExactStringSequence @($plan.handle_contract.inherited_handles) @(
            "STDIN_NUL_READ", "STDOUT_PIPE_WRITE", "STDERR_PIPE_WRITE"
        ) "Gate inherited handles"
        Assert-Phase3dExactStringSequence @($plan.handle_contract.parent_retained_handles) @(
            "GIT_CONFIG", "DEPENDENCY_RUNTIME", "DIRECTORIES"
        ) "Gate parent-retained handles"
        if (
            [string]$plan.handle_contract.inheritance -cne
                "PROC_THREAD_ATTRIBUTE_HANDLE_LIST_ONLY" -or
            [string]$plan.handle_contract.protected_data_handles -cne "PROHIBITED"
        ) {
            throw "Trusted-synthetic gate handle contract is invalid."
        }
        Assert-Phase3dExactProperties $plan.network_contract @(
            "policy", "protocols", "remote_endpoints", "proxy_environment", "result_required"
        ) "Gate network contract"
        if (
            [string]$plan.network_contract.policy -cne "PROHIBITED" -or
            [string]$plan.network_contract.protocols -cne "NONE" -or
            [string]$plan.network_contract.remote_endpoints -cne "NONE" -or
            [string]$plan.network_contract.proxy_environment -cne "ABSENT" -or
            [string]$plan.network_contract.result_required -cne "PROHIBITED_AND_UNOBSERVED"
        ) {
            throw "Trusted-synthetic gate network contract is invalid."
        }
        Assert-Phase3dExactProperties $plan.protected_reference_contract @(
            "admission", "protected_roots", "aliases", "handles", "result_required"
        ) "Gate protected-reference contract"
        Assert-Phase3dExactStringSequence `
            -Actual @($plan.protected_reference_contract.protected_roots) `
            -Expected $phase3dGateProtectedRoots `
            -Label "Gate protected roots"
        if (
            [string]$plan.protected_reference_contract.admission -cne
                "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_REJECTED_BEFORE_PROCESS_CREATE" -or
            [string]$plan.protected_reference_contract.aliases -cne "REJECT" -or
            [string]$plan.protected_reference_contract.handles -cne "PROHIBITED" -or
            [string]$plan.protected_reference_contract.result_required -cne
                "REFUSED_BEFORE_PROCESS_CREATE"
        ) {
            throw "Trusted-synthetic gate protected-reference contract is invalid."
        }

        $stageProbeBootstrapLines = @(
            'import hashlib',
            'import importlib',
            'import json',
            'import os',
            'import stat',
            'import sys',
            'from pathlib import Path',
            'if len(sys.argv) != 16:',
            '    raise SystemExit(64)',
            'def fail():',
            '    raise SystemExit(65)',
            'def canonical_path(value):',
            '    if not value or "\x00" in value or "\r" in value or "\n" in value:',
            '        fail()',
            '    path = Path(os.path.abspath(value))',
            '    if str(path) != value or not path.is_absolute():',
            '        fail()',
            '    return path',
            'def exact_int(value):',
            '    try:',
            '        parsed = int(value)',
            '    except ValueError:',
            '        fail()',
            '    if parsed < 0 or str(parsed) != value:',
            '        fail()',
            '    return parsed',
            'def exact_sha256(value):',
            '    if len(value) != 64 or any(char not in "0123456789ABCDEF" for char in value):',
            '        fail()',
            '    return value',
            'def identity(info):',
            '    return (int(info.st_dev), int(info.st_ino))',
            'def direct_directory(path):',
            '    try:',
            '        info = os.lstat(path)',
            '    except OSError:',
            '        fail()',
            '    attributes = int(getattr(info, "st_file_attributes", 0))',
            '    if not stat.S_ISDIR(info.st_mode) or attributes & 0x400:',
            '        fail()',
            '    return info',
            'def within(path, boundary):',
            '    try:',
            '        return os.path.normcase(os.path.commonpath((str(path), str(boundary)))) == os.path.normcase(str(boundary))',
            '    except ValueError:',
            '        return False',
            'def same_path(left, right):',
            '    return os.path.normcase(str(left)) == os.path.normcase(str(right))',
            'def empty_directory(path, expected_identity):',
            '    if identity(direct_directory(path)) != expected_identity:',
            '        fail()',
            '    try:',
            '        with os.scandir(path) as iterator:',
            '            if next(iterator, None) is not None:',
            '                fail()',
            '    except OSError:',
            '        fail()',
            'def tree_inventory(root, expected_identity):',
            '    if identity(direct_directory(root)) != expected_identity:',
            '        fail()',
            '    rows = []',
            '    seen_identities = {expected_identity}',
            '    folded_paths = set()',
            '    total_bytes = 0',
            '    entry_count = 0',
            '    def visit(directory, relative_parts, depth):',
            '        nonlocal total_bytes, entry_count',
            '        if depth > 128:',
            '            fail()',
            '        try:',
            '            with os.scandir(directory) as iterator:',
            '                entries = sorted(iterator, key=lambda item: item.name)',
            '        except OSError:',
            '            fail()',
            '        for entry in entries:',
            '            entry_count += 1',
            '            if entry_count > 20000 or entry.name in {".", ".."} or "/" in entry.name or "\\" in entry.name:',
            '                fail()',
            '            try:',
            '                info = entry.stat(follow_symlinks=False)',
            '            except OSError:',
            '                fail()',
            '            attributes = int(getattr(info, "st_file_attributes", 0))',
            '            if attributes & 0x400:',
            '                fail()',
            '            entry_identity = identity(info)',
            '            if entry_identity in seen_identities:',
            '                fail()',
            '            seen_identities.add(entry_identity)',
            '            parts = (*relative_parts, entry.name)',
            '            relative = "/".join(parts)',
            '            folded = relative.casefold()',
            '            if folded in folded_paths:',
            '                fail()',
            '            folded_paths.add(folded)',
            '            if stat.S_ISDIR(info.st_mode):',
            '                if entry.name.casefold() == "__pycache__":',
            '                    fail()',
            '                visit(Path(entry.path), parts, depth + 1)',
            '                continue',
            '            if not stat.S_ISREG(info.st_mode) or int(info.st_nlink) != 1:',
            '                fail()',
            '            if entry.name.casefold().endswith((".pyc", ".pyo")):',
            '                fail()',
            '            size = int(info.st_size)',
            '            if size < 0 or size > 67108864:',
            '                fail()',
            '            total_bytes += size',
            '            if total_bytes > 536870912:',
            '                fail()',
            '            digest = hashlib.sha256()',
            '            try:',
            '                with open(entry.path, "rb", buffering=0) as stream:',
            '                    opened = os.fstat(stream.fileno())',
            '                    if identity(opened) != entry_identity or int(opened.st_size) != size:',
            '                        fail()',
            '                    remaining = size',
            '                    while remaining:',
            '                        chunk = stream.read(min(1048576, remaining))',
            '                        if not chunk:',
            '                            fail()',
            '                        digest.update(chunk)',
            '                        remaining -= len(chunk)',
            '                    if stream.read(1):',
            '                        fail()',
            '                    closed = os.fstat(stream.fileno())',
            '            except OSError:',
            '                fail()',
            '            try:',
            '                after = os.lstat(entry.path)',
            '            except OSError:',
            '                fail()',
            '            if (',
            '                identity(closed) != entry_identity',
            '                or identity(after) != entry_identity',
            '                or int(closed.st_size) != size',
            '                or int(after.st_size) != size',
            '                or int(closed.st_mtime_ns) != int(opened.st_mtime_ns)',
            '                or int(after.st_mtime_ns) != int(opened.st_mtime_ns)',
            '            ):',
            '                fail()',
            '            rows.append({"path": relative, "bytes": size, "sha256": digest.hexdigest().upper()})',
            '    visit(root, (), 0)',
            '    rows.sort(key=lambda item: item["path"])',
            '    payload = json.dumps(rows, allow_nan=False, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")',
            '    if len(payload) > 8388608:',
            '        fail()',
            '    if identity(direct_directory(root)) != expected_identity:',
            '        fail()',
            '    return (len(rows), total_bytes, hashlib.sha256(payload).hexdigest().upper())',
            'target = canonical_path(sys.argv[1])',
            'dependency_site = canonical_path(sys.argv[2])',
            'cache = canonical_path(sys.argv[3])',
            'canonical_source = canonical_path(sys.argv[4])',
            'target_identity = (exact_int(sys.argv[5]), exact_int(sys.argv[6]))',
            'dependency_identity = (exact_int(sys.argv[7]), exact_int(sys.argv[8]))',
            'cache_identity = (exact_int(sys.argv[9]), exact_int(sys.argv[10]))',
            'expected_tree = (exact_int(sys.argv[11]), exact_int(sys.argv[12]), exact_sha256(sys.argv[13]))',
            'expected_module_sha256 = exact_sha256(sys.argv[14])',
            'expected_origin_policy_sha256 = exact_sha256(sys.argv[15])',
            'if expected_origin_policy_sha256 != "21B7D997AD5ED13BEE006F6DB6416D6EFF4B498560EEDBA021F20672CE8834C5":',
            '    fail()',
            'if same_path(target, canonical_source) or within(target, canonical_source):',
            '    fail()',
            'if identity(direct_directory(dependency_site)) != dependency_identity:',
            '    fail()',
            'if Path(os.path.abspath(os.getcwd())) != target:',
            '    fail()',
            'if identity(direct_directory(Path(os.path.abspath(os.getcwd())))) != target_identity:',
            '    fail()',
            'if (',
            '    sys.flags.isolated != 1',
            '    or sys.flags.no_site != 1',
            '    or not sys.flags.safe_path',
            '    or sys.flags.utf8_mode != 1',
            '    or not sys.dont_write_bytecode',
            '    or sys.pycache_prefix != str(cache)',
            '    or os.environ.get("PYTHONPYCACHEPREFIX") != str(cache)',
            '):',
            '    fail()',
            'empty_directory(cache, cache_identity)',
            'tree_before = tree_inventory(target, target_identity)',
            'if tree_before != expected_tree:',
            '    fail()',
            'module_rows = [',
            '    {"module": "mrie", "path": "mrie/__init__.py", "origin_kind": "PACKAGE_INIT"},',
            '    {"module": "mrie.errors", "path": "mrie/errors.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.paths", "path": "mrie/paths.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.silver", "path": "mrie/silver/__init__.py", "origin_kind": "PACKAGE_INIT"},',
            '    {"module": "mrie.silver.manifests", "path": "mrie/silver/manifests.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.silver.normalize", "path": "mrie/silver/normalize.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.silver.publish", "path": "mrie/silver/publish.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.silver.quality", "path": "mrie/silver/quality.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.silver.reader", "path": "mrie/silver/reader.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources", "path": "mrie/sources/__init__.py", "origin_kind": "PACKAGE_INIT"},',
            '    {"module": "mrie.sources.attempt_ledger", "path": "mrie/sources/attempt_ledger.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.calendar", "path": "mrie/sources/calendar.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.manifests", "path": "mrie/sources/manifests.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.models", "path": "mrie/sources/models.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.retry", "path": "mrie/sources/retry.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.storage", "path": "mrie/sources/storage.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.universe", "path": "mrie/sources/universe.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.verification", "path": "mrie/sources/verification.py", "origin_kind": "SOURCE_MODULE"},',
            '    {"module": "mrie.sources.yahoo_chart", "path": "mrie/sources/yahoo_chart.py", "origin_kind": "SOURCE_MODULE"},',
            ']',
            'module_payload = json.dumps(module_rows, allow_nan=False, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")',
            'if hashlib.sha256(module_payload).hexdigest().upper() != expected_module_sha256:',
            '    fail()',
            'base_root = Path(os.path.abspath(sys.base_prefix))',
            'base_lib = base_root / "Lib"',
            'base_dlls = base_root / "DLLs"',
            'retained_path = []',
            'for raw_path in tuple(sys.path):',
            '    if not raw_path:',
            '        fail()',
            '    candidate = Path(os.path.abspath(raw_path))',
            '    if within(candidate, canonical_source):',
            '        fail()',
            '    if (',
            '        within(candidate, base_lib)',
            '        or within(candidate, base_dlls)',
            '        or same_path(candidate, base_root)',
            '        or (same_path(candidate.parent, base_root) and candidate.suffix.casefold() == ".zip")',
            '    ):',
            '        retained_path.append(str(candidate))',
            'sys.path[:] = [str(target), str(dependency_site), *retained_path]',
            'if any(within(Path(os.path.abspath(item)), canonical_source) for item in sys.path):',
            '    fail()',
            'expected_origins = {}',
            'for row in module_rows:',
            '    expected_origin = target.joinpath(*row["path"].split("/"))',
            '    expected_origins[row["module"]] = expected_origin',
            '    module = importlib.import_module(row["module"])',
            '    spec = getattr(module, "__spec__", None)',
            '    origin = getattr(spec, "origin", None)',
            '    module_file = getattr(module, "__file__", None)',
            '    if not isinstance(origin, str) or not isinstance(module_file, str):',
            '        fail()',
            '    if not same_path(Path(os.path.abspath(origin)), expected_origin):',
            '        fail()',
            '    if not same_path(Path(os.path.abspath(module_file)), expected_origin):',
            '        fail()',
            '    locations = getattr(spec, "submodule_search_locations", None)',
            '    if row["origin_kind"] == "PACKAGE_INIT":',
            '        if locations is None or [Path(os.path.abspath(item)) for item in locations] != [expected_origin.parent]:',
            '            fail()',
            '    elif locations is not None:',
            '        fail()',
            'prohibited_roots = {"aiohttp", "curl_cffi", "httpx", "requests", "urllib3", "yfinance"}',
            'native_suffixes = {".pyd", ".dll"}',
            'for module_name, module in sorted(sys.modules.items()):',
            '    if module_name.partition(".")[0] in prohibited_roots:',
            '        fail()',
            '    spec = getattr(module, "__spec__", None)',
            '    if spec is None:',
            '        if module_name != "__main__" and getattr(module, "__file__", None) is not None:',
            '            fail()',
            '        continue',
            '    origin = getattr(spec, "origin", None)',
            '    locations = getattr(spec, "submodule_search_locations", None)',
            '    if module_name == "mrie" or module_name.startswith("mrie."):',
            '        if module_name not in expected_origins or not isinstance(origin, str):',
            '            fail()',
            '        if not same_path(Path(os.path.abspath(origin)), expected_origins[module_name]):',
            '            fail()',
            '    if origin not in {None, "built-in", "frozen"}:',
            '        if not isinstance(origin, str):',
            '            fail()',
            '        origin_path = Path(os.path.abspath(origin))',
            '        if within(origin_path, canonical_source):',
            '            fail()',
            '        if within(origin_path, target):',
            '            if module_name not in expected_origins or not same_path(origin_path, expected_origins[module_name]):',
            '                fail()',
            '        elif within(origin_path, dependency_site):',
            '            pass',
            '        elif within(origin_path, base_lib):',
            '            pass',
            '        elif within(origin_path, base_dlls) and origin_path.suffix.casefold() in native_suffixes:',
            '            pass',
            '        elif within(origin_path, base_root) and origin_path.suffix.casefold() in native_suffixes:',
            '            pass',
            '        else:',
            '            fail()',
            '    if locations is not None:',
            '        observed_locations = [Path(os.path.abspath(item)) for item in locations]',
            '        if not observed_locations:',
            '            fail()',
            '        for location in observed_locations:',
            '            if within(location, canonical_source):',
            '                fail()',
            '            if module_name in expected_origins:',
            '                if not same_path(location, expected_origins[module_name].parent):',
            '                    fail()',
            '            elif not (within(location, dependency_site) or within(location, base_lib)):',
            '                fail()',
            'importlib.invalidate_caches()',
            'tree_after = tree_inventory(target, target_identity)',
            'if tree_after != tree_before:',
            '    fail()',
            'if identity(direct_directory(Path(os.path.abspath(os.getcwd())))) != target_identity:',
            '    fail()',
            'empty_directory(cache, cache_identity)',
            'result = {',
            '    "schema_version": "mrie.phase3d_trusted_synthetic_stage_probe_result.v1",',
            '    "status": "VERIFIED_NONTERMINAL",',
            '    "target_root": str(target),',
            '    "target_device": target_identity[0],',
            '    "target_inode": target_identity[1],',
            '    "working_directory_device": target_identity[0],',
            '    "working_directory_inode": target_identity[1],',
            '    "runtime_tree_file_count": tree_after[0],',
            '    "runtime_tree_total_bytes": tree_after[1],',
            '    "runtime_tree_sha256": tree_after[2],',
            '    "module_inventory_sha256": expected_module_sha256,',
            '    "origin_policy_sha256": expected_origin_policy_sha256,',
            '    "bytecode_cache_status": "EMPTY_UNCHANGED",',
            '}',
            'sys.stdout.buffer.write(json.dumps(result, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n")'
        )
        $doctorBootstrapLines = @(
            'import os',
            'import sys',
            'from pathlib import Path',
            'if len(sys.argv) != 5:',
            '    raise SystemExit(64)',
            'root = Path(os.path.abspath(sys.argv[1]))',
            'dependency_root = Path(os.path.abspath(sys.argv[2]))',
            'git_executable = Path(os.path.abspath(sys.argv[3]))',
            'cache = Path(os.path.abspath(sys.argv[4]))',
            'expected_dependency_root = root / ".venv"',
            'if (',
            '    str(root) != sys.argv[1]',
            '    or str(dependency_root) != sys.argv[2]',
            '    or str(git_executable) != sys.argv[3]',
            '    or str(cache) != sys.argv[4]',
            '    or os.path.normcase(str(dependency_root)) != os.path.normcase(str(expected_dependency_root))',
            '    or not git_executable.is_absolute()',
            '    or git_executable.name.casefold() != "git.exe"',
            '    or sys.flags.isolated != 1',
            '    or sys.flags.no_site != 1',
            '    or not sys.flags.safe_path',
            '    or sys.flags.utf8_mode != 1',
            '    or not sys.dont_write_bytecode',
            '    or sys.pycache_prefix != str(cache)',
            '    or os.environ.get("PYTHONPYCACHEPREFIX") != str(cache)',
            '):',
            '    raise SystemExit(65)',
            'source = root / "src"',
            'dependency_site = dependency_root / "Lib" / "site-packages"',
            'sys.path[:0] = [str(source), str(dependency_site)]',
            'from mrie.doctor import DoctorAccessMode, run_doctor',
            'report = run_doctor(',
            '    root,',
            '    access_mode=DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA,',
            '    git_executable=git_executable,',
            ')',
            'sys.stdout.write(report.to_json() + "\n")',
            'raise SystemExit(report.exit_code)'
        )
        $pytestBootstrapLines = @(
            'import os',
            'import sys',
            'from pathlib import Path',
            'if len(sys.argv) != 6:',
            '    raise SystemExit(64)',
            'root = Path(os.path.abspath(sys.argv[1]))',
            'dependency_root = Path(os.path.abspath(sys.argv[2]))',
            'cache = Path(os.path.abspath(sys.argv[3]))',
            'selectors = tuple(sys.argv[4:])',
            'expected_dependency_root = root / ".venv"',
            'expected_selectors = (',
            '    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",',
            '    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_contains_no_real_boundary_or_network_command",',
            ')',
            'if (',
            '    str(root) != sys.argv[1]',
            '    or str(dependency_root) != sys.argv[2]',
            '    or str(cache) != sys.argv[3]',
            '    or os.path.normcase(str(dependency_root)) != os.path.normcase(str(expected_dependency_root))',
            '    or selectors != expected_selectors',
            '    or sys.flags.isolated != 1',
            '    or sys.flags.no_site != 1',
            '    or not sys.flags.safe_path',
            '    or sys.flags.utf8_mode != 1',
            '    or not sys.dont_write_bytecode',
            '    or sys.pycache_prefix != str(cache)',
            '    or os.environ.get("PYTHONPYCACHEPREFIX") != str(cache)',
            '):',
            '    raise SystemExit(65)',
            'source = root / "src"',
            'dependency_site = dependency_root / "Lib" / "site-packages"',
            'sys.path[:0] = [str(source), str(dependency_site)]',
            'import pytest',
            'pytest_arguments = [',
            '    "-q",',
            '    "-r",',
            '    "a",',
            '    "--color=no",',
            '    "--noconftest",',
            '    "--assert=plain",',
            '    "-p",',
            '    "no:cacheprovider",',
            '    "-W",',
            '    "error",',
            '    "-c",',
            '    "NUL",',
            '    *selectors,',
            ']',
            'raise SystemExit(pytest.main(pytest_arguments, plugins=[]))'
        )
        $stageProbeBootstrap = [string]::Join("`n", $stageProbeBootstrapLines) + "`n"
        $doctorBootstrap = [string]::Join("`n", $doctorBootstrapLines) + "`n"
        $pytestBootstrap = [string]::Join("`n", $pytestBootstrapLines) + "`n"
        $strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
        if (
            $strictUtf8.GetByteCount($stageProbeBootstrap) -ne 13909 -or
            (Get-Phase3dSha256HexFromBytes `
                -Bytes $strictUtf8.GetBytes($stageProbeBootstrap)) -cne
                "E40292366DE7BC27357387FD7170D7F10C5D285C71E5F621C6A4051809347528" -or
            $strictUtf8.GetByteCount($doctorBootstrap) -ne 1343 -or
            (Get-Phase3dSha256HexFromBytes -Bytes $strictUtf8.GetBytes($doctorBootstrap)) -cne
                "7C6EF9B1B1CDA124AE2FB5877F17CA8AEC9FAEBFFA54D0B837C06C3E2B486F03" -or
            $strictUtf8.GetByteCount($pytestBootstrap) -ne 1482 -or
            (Get-Phase3dSha256HexFromBytes -Bytes $strictUtf8.GetBytes($pytestBootstrap)) -cne
                "F58C30E602980FBF57B011BB3A9641E8FF746A9A7730A3B2A65FD1F90F0B8E6A"
        ) {
            throw "Trusted-synthetic gate child bootstrap identity is invalid."
        }

        Assert-Phase3dExactProperties `
            -Object $plan.stage_probe_binding `
            -ExpectedNames @(
                "kind", "target_root", "target_identity", "target_inventory",
                "working_directory", "dependency_site", "module_inventory",
                "origin_policy_sha256", "bootstrap_identity"
            ) `
            -Label "Gate stage-probe binding" `
            -RequireOrder
        if (
            [string]$plan.stage_probe_binding.kind -cne $selectedGatePaths.Stage -or
            [string]$plan.stage_probe_binding.target_root -cne $selectedGatePaths.Target
        ) {
            throw "Trusted-synthetic gate stage-probe target binding is invalid."
        }
        Assert-Phase3dDirectoryBinding `
            -Binding $plan.stage_probe_binding.target_identity `
            -ExpectedPath $selectedGatePaths.Target `
            -Label "Gate stage-probe target identity"
        Assert-Phase3dDirectoryBinding `
            -Binding $plan.stage_probe_binding.working_directory `
            -ExpectedPath $selectedGatePaths.Target `
            -Label "Gate stage-probe working directory"
        if (
            [long]$plan.stage_probe_binding.working_directory.device -ne
                [long]$plan.stage_probe_binding.target_identity.device -or
            [long]$plan.stage_probe_binding.working_directory.inode -ne
                [long]$plan.stage_probe_binding.target_identity.inode
        ) {
            throw "Trusted-synthetic gate stage-probe working directory changed identity."
        }
        $expectedDependencySitePath = Join-Path $expectedDependencyPath "Lib\site-packages"
        Assert-Phase3dDirectoryBinding `
            -Binding $plan.stage_probe_binding.dependency_site `
            -ExpectedPath $expectedDependencySitePath `
            -Label "Gate stage-probe dependency site"
        Assert-Phase3dExactProperties `
            -Object $plan.stage_probe_binding.target_inventory `
            -ExpectedNames @("file_count", "total_bytes", "sha256") `
            -Label "Gate stage-probe target inventory" `
            -RequireOrder
        if (
            -not (Test-Phase3dJsonInteger `
                -Value $plan.stage_probe_binding.target_inventory.file_count) -or
            -not (Test-Phase3dJsonInteger `
                -Value $plan.stage_probe_binding.target_inventory.total_bytes) -or
            [long]$plan.stage_probe_binding.target_inventory.file_count -ne 19L -or
            [long]$plan.stage_probe_binding.target_inventory.total_bytes -le 0L -or
            [long]$plan.stage_probe_binding.target_inventory.total_bytes -gt 536870912L -or
            [string]$plan.stage_probe_binding.target_inventory.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "Trusted-synthetic gate stage-probe target inventory is invalid."
        }
        Assert-Phase3dExactProperties `
            -Object $plan.stage_probe_binding.module_inventory `
            -ExpectedNames @("count", "ordered_values", "sha256") `
            -Label "Gate stage-probe module inventory" `
            -RequireOrder
        $actualModuleRows = @($plan.stage_probe_binding.module_inventory.ordered_values)
        if (
            -not (Test-Phase3dJsonInteger `
                -Value $plan.stage_probe_binding.module_inventory.count) -or
            [long]$plan.stage_probe_binding.module_inventory.count -ne
                [long]$phase3dGateProbeModuleRows.Count -or
            $actualModuleRows.Count -ne $phase3dGateProbeModuleRows.Count
        ) {
            throw "Trusted-synthetic gate stage-probe module inventory count is invalid."
        }
        for ($moduleIndex = 0; $moduleIndex -lt $phase3dGateProbeModuleRows.Count; $moduleIndex++) {
            $actualModuleRow = $actualModuleRows[$moduleIndex]
            $expectedModuleRow = $phase3dGateProbeModuleRows[$moduleIndex]
            Assert-Phase3dExactProperties `
                -Object $actualModuleRow `
                -ExpectedNames @("module", "path", "origin_kind") `
                -Label "Gate stage-probe module row" `
                -RequireOrder
            if (
                [string]$actualModuleRow.module -cne [string]$expectedModuleRow.module -or
                [string]$actualModuleRow.path -cne [string]$expectedModuleRow.path -or
                [string]$actualModuleRow.origin_kind -cne [string]$expectedModuleRow.origin_kind
            ) {
                throw "Trusted-synthetic gate stage-probe module inventory changed."
            }
        }
        $expectedModuleInventorySha256 = Get-Phase3dProbeModuleInventorySha256 `
            -Rows $phase3dGateProbeModuleRows
        $computedOriginPolicySha256 = Get-Phase3dCompactJsonSha256 `
            -Value $phase3dGateOriginPolicy `
            -Depth 4
        if (
            [string]$plan.stage_probe_binding.module_inventory.sha256 -cne
                $expectedModuleInventorySha256 -or
            $computedOriginPolicySha256 -cne $phase3dGateOriginPolicySha256 -or
            [string]$plan.stage_probe_binding.origin_policy_sha256 -cne
                $phase3dGateOriginPolicySha256
        ) {
            throw "Trusted-synthetic gate stage-probe policy identity is invalid."
        }
        Assert-Phase3dExactProperties `
            -Object $plan.stage_probe_binding.bootstrap_identity `
            -ExpectedNames @("bytes", "sha256") `
            -Label "Gate stage-probe bootstrap identity" `
            -RequireOrder
        if (
            -not (Test-Phase3dJsonInteger `
                -Value $plan.stage_probe_binding.bootstrap_identity.bytes) -or
            [long]$plan.stage_probe_binding.bootstrap_identity.bytes -ne 13909L -or
            [string]$plan.stage_probe_binding.bootstrap_identity.sha256 -cne
                "E40292366DE7BC27357387FD7170D7F10C5D285C71E5F621C6A4051809347528"
        ) {
            throw "Trusted-synthetic gate stage-probe bootstrap binding is invalid."
        }
        $resultStageProbeBindingSha256 = Get-Phase3dCompactJsonSha256 `
            -Value $plan.stage_probe_binding `
            -Depth 10
        $resultStageRuntimeTreeSha256 =
            [string]$plan.stage_probe_binding.target_inventory.sha256

        $doctorArgumentVector = @(
            $expectedRuntimePath, "-I", "-S", "-B", "-P", "-X", "utf8", "-X",
            ("pycache_prefix=" + $selectedGatePaths.Cache), "-c", $doctorBootstrap,
            $AuthorizedRoot, $expectedDependencyPath, $expectedGitPath, $selectedGatePaths.Cache
        )
        $pytestArgumentVector = @(
            $expectedRuntimePath, "-I", "-S", "-B", "-P", "-X", "utf8", "-X",
            ("pycache_prefix=" + $selectedGatePaths.Cache), "-c", $pytestBootstrap,
            $AuthorizedRoot, $expectedDependencyPath, $selectedGatePaths.Cache
        ) + $phase3dGateSelectors
        $stageProbeArgumentVector = @(
            $expectedRuntimePath, "-I", "-S", "-B", "-P", "-X", "utf8", "-X",
            ("pycache_prefix=" + $selectedGatePaths.Cache), "-c", $stageProbeBootstrap,
            $selectedGatePaths.Target,
            $expectedDependencySitePath,
            $selectedGatePaths.Cache,
            $expectedSourcePath,
            [string]$plan.stage_probe_binding.target_identity.device,
            [string]$plan.stage_probe_binding.target_identity.inode,
            [string]$plan.stage_probe_binding.dependency_site.device,
            [string]$plan.stage_probe_binding.dependency_site.inode,
            [string]$plan.bytecode_cache_contract.device,
            [string]$plan.bytecode_cache_contract.inode,
            [string]$plan.stage_probe_binding.target_inventory.file_count,
            [string]$plan.stage_probe_binding.target_inventory.total_bytes,
            [string]$plan.stage_probe_binding.target_inventory.sha256,
            [string]$plan.stage_probe_binding.module_inventory.sha256,
            [string]$plan.stage_probe_binding.origin_policy_sha256
        )
        $childArgumentVectors = [System.Collections.Generic.List[object]]::new()
        $childArgumentVectors.Add($doctorArgumentVector)
        $childArgumentVectors.Add($pytestArgumentVector)
        $childArgumentVectors.Add($stageProbeArgumentVector)
        foreach ($argumentVectorObject in $childArgumentVectors) {
            [string[]]$argumentVector = $argumentVectorObject
            for (
                $argumentIndex = 0;
                $argumentIndex -lt $argumentVector.Count;
                $argumentIndex++
            ) {
                $argumentValue = $argumentVector[$argumentIndex]
                if ($argumentValue.IndexOf([char]0) -ge 0) {
                    throw "Trusted-synthetic gate child argument contains a null character."
                }
                $isFrozenCodeBootstrap = (
                    $argumentIndex -gt 0 -and
                    $argumentVector[$argumentIndex - 1] -ceq "-c"
                )
                if (-not $isFrozenCodeBootstrap) {
                    Assert-Phase3dNoProtectedReference `
                        -Value $argumentValue `
                        -AuthorizedRoot $AuthorizedRoot `
                        -Label "Gate child argument"
                }
            }
        }
        if ((Get-Phase3dMonotonicSeconds) -ge $workDeadline) {
            throw "Trusted-synthetic gate work deadline expired before claim consumption."
        }
        $resultClaimConsumption = New-Phase3dGateClaimConsumption `
            -Path $selectedGatePaths.Consumption `
            -Stage $selectedGatePaths.Stage `
            -Ordinal ([long]$selectedGatePaths.Ordinal) `
            -ClaimNonce ([string]$claim.claim_nonce) `
            -ParentPid ([long]$claim.parent_pid) `
            -PlanSha256 $resultPlanSha256 `
            -ClaimSha256 $resultClaimSha256
        Assert-Phase3dEmptyDirectory `
            -Path $selectedGatePaths.Cache `
            -Label "Trusted-synthetic gate bytecode cache before child creation"
        foreach ($launchName in $phase3dGateLaunchEnvironmentNames) {
            [Environment]::SetEnvironmentVariable(
                $launchName, $null, [EnvironmentVariableTarget]::Process
            )
        }
        $postRemovalEnvironment = Get-Phase3dBaseEnvironmentContract
        if ($postRemovalEnvironment.Sha256 -cne $baseEnvironment.Sha256) {
            throw "Trusted-synthetic gate environment changed before child creation."
        }

        $resultRuntimeIdentitySha256 = [string]$plan.runtime_identity.sha256
        $resultDependencyIdentitySha256 = [string]$plan.dependency_identity.sha256
        $resultSourceIdentitySha256 = [string]$plan.source_identity.sha256
        $resultGitIdentitySha256 = [string]$plan.git_identity.sha256

        $resultStageProbeStatus = "FAILED_NONTERMINAL"
        $stageProbeResult = Invoke-Phase3dTrustedSyntheticChild `
            -ArgumentVector $stageProbeArgumentVector `
            -WorkingDirectory $selectedGatePaths.Target `
            -BaseEnvironment $baseEnvironment.Values `
            -MonotonicDeadline $workDeadline
        $stageProbeOutput = $stageProbeResult.StandardOutput
        if (
            $stageProbeResult.ExitCode -ne 0 -or
            $stageProbeResult.StandardOutputBytes -le 1 -or
            $stageProbeResult.StandardOutputBytes -gt 32768 -or
            $stageProbeResult.StandardErrorBytes -ne 0 -or
            -not $stageProbeOutput.EndsWith("`n", [System.StringComparison]::Ordinal) -or
            $stageProbeOutput.EndsWith("`r`n", [System.StringComparison]::Ordinal) -or
            $stageProbeOutput.Substring(0, $stageProbeOutput.Length - 1).IndexOf("`n") -ge 0 -or
            $stageProbeOutput.IndexOf("`r") -ge 0
        ) {
            throw "Trusted-synthetic gate stage-probe command failed."
        }
        $stageProbePayload = $stageProbeOutput.Substring(0, $stageProbeOutput.Length - 1)
        $stageProbePayloadBytes = $strictUtf8.GetBytes($stageProbePayload)
        if ($stageProbePayloadBytes.Length + 1 -ne $stageProbeResult.StandardOutputBytes) {
            throw "Trusted-synthetic gate stage-probe byte count is invalid."
        }
        $stageProbe = ConvertFrom-Phase3dStrictJsonBytes `
            -Bytes $stageProbePayloadBytes `
            -Label "Trusted-synthetic gate stage-probe result"
        Assert-Phase3dExactProperties `
            -Object $stageProbe `
            -ExpectedNames @(
                "schema_version", "status", "target_root", "target_device", "target_inode",
                "working_directory_device", "working_directory_inode",
                "runtime_tree_file_count", "runtime_tree_total_bytes", "runtime_tree_sha256",
                "module_inventory_sha256", "origin_policy_sha256", "bytecode_cache_status"
            ) `
            -Label "Trusted-synthetic gate stage-probe result" `
            -RequireOrder
        if (
            [string]$stageProbe.schema_version -cne
                "mrie.phase3d_trusted_synthetic_stage_probe_result.v1" -or
            [string]$stageProbe.status -cne "VERIFIED_NONTERMINAL" -or
            [string]$stageProbe.target_root -cne $selectedGatePaths.Target -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.target_device) -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.target_inode) -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.working_directory_device) -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.working_directory_inode) -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.runtime_tree_file_count) -or
            -not (Test-Phase3dJsonInteger -Value $stageProbe.runtime_tree_total_bytes) -or
            [long]$stageProbe.target_device -ne
                [long]$plan.stage_probe_binding.target_identity.device -or
            [long]$stageProbe.target_inode -ne
                [long]$plan.stage_probe_binding.target_identity.inode -or
            [long]$stageProbe.working_directory_device -ne
                [long]$plan.stage_probe_binding.working_directory.device -or
            [long]$stageProbe.working_directory_inode -ne
                [long]$plan.stage_probe_binding.working_directory.inode -or
            [long]$stageProbe.runtime_tree_file_count -ne
                [long]$plan.stage_probe_binding.target_inventory.file_count -or
            [long]$stageProbe.runtime_tree_total_bytes -ne
                [long]$plan.stage_probe_binding.target_inventory.total_bytes -or
            [string]$stageProbe.runtime_tree_sha256 -cne
                [string]$plan.stage_probe_binding.target_inventory.sha256 -or
            [string]$stageProbe.module_inventory_sha256 -cne
                [string]$plan.stage_probe_binding.module_inventory.sha256 -or
            [string]$stageProbe.origin_policy_sha256 -cne $phase3dGateOriginPolicySha256 -or
            [string]$stageProbe.bytecode_cache_status -cne "EMPTY_UNCHANGED"
        ) {
            throw "Trusted-synthetic gate stage-probe result is invalid."
        }
        Assert-Phase3dEmptyDirectory `
            -Path $selectedGatePaths.Cache `
            -Label "Trusted-synthetic gate bytecode cache after stage probe"
        if ((Get-Phase3dMonotonicSeconds) -gt $workDeadline) {
            throw "Trusted-synthetic gate work deadline expired before verification."
        }
        $resultStageProbeResultSha256 = Get-Phase3dSha256HexFromBytes `
            -Bytes $stageProbePayloadBytes
        $resultStageProbeStatus = "VERIFIED_NONTERMINAL"

        $resultDoctorStatus = "FAILED_NONTERMINAL"
        $doctorResult = Invoke-Phase3dTrustedSyntheticChild `
            -ArgumentVector $doctorArgumentVector `
            -WorkingDirectory $AuthorizedRoot `
            -BaseEnvironment $baseEnvironment.Values `
            -MonotonicDeadline ([double]$claim.monotonic_deadline)
        if (
            $doctorResult.ExitCode -ne 0 -or
            $doctorResult.StandardOutputBytes -gt 32768 -or
            $doctorResult.StandardErrorBytes -ne 0
        ) {
            throw "Trusted-synthetic gate Doctor command failed."
        }
        $doctorOutputBytes = $strictUtf8.GetBytes($doctorResult.StandardOutput)
        $doctor = ConvertFrom-Phase3dStrictJsonBytes `
            -Bytes $doctorOutputBytes `
            -Label "Trusted-synthetic gate Doctor result"
        Assert-TrustedSyntheticDoctorStaticContract `
            -Doctor $doctor `
            -Surface "Trusted-synthetic gate" `
            -ExpectedAccessMode "OFFLINE_NO_PROTECTED_DATA" `
            -ExpectedRuntimeEvidenceEligibility "ELIGIBLE_FOR_TRUSTED_SYNTHETIC_RUNTIME_EVIDENCE"
        if (
            [string]$doctor.git_executable_binding -cne "EXPLICIT_ABSOLUTE_PATH" -or
            [string]$doctor.overall_status -cne "PASS" -or
            [long]$doctor.counts.FAIL -ne 0L -or
            [string]$doctor.current_checkpoint -cne
                "PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION" -or
            [string]$doctor.tool_version -cne "0.1.0a0"
        ) {
            throw "Trusted-synthetic gate Doctor result is invalid."
        }
        Assert-Phase3dEmptyDirectory `
            -Path $selectedGatePaths.Cache `
            -Label "Trusted-synthetic gate bytecode cache after Doctor"
        $resultDoctorStatus = "VERIFIED_NONTERMINAL"

        $resultTestStatus = "FAILED_NONTERMINAL"
        $pytestResult = Invoke-Phase3dTrustedSyntheticChild `
            -ArgumentVector $pytestArgumentVector `
            -WorkingDirectory $AuthorizedRoot `
            -BaseEnvironment $baseEnvironment.Values `
            -MonotonicDeadline ([double]$claim.monotonic_deadline) `
            -PytestIsolation
        $pytestSummary = $pytestResult.StandardOutput.Replace("`r`n", "`n").TrimEnd(
            [char[]]"`n"
        )
        if (
            $pytestResult.ExitCode -ne 0 -or
            $pytestResult.StandardOutputBytes -gt 32768 -or
            $pytestResult.StandardErrorBytes -ne 0 -or
            $pytestSummary.IndexOf("`r") -ge 0 -or
            $pytestSummary -match '(?i)\b\d+ (skipped|xfailed|xpassed|deselected)\b' -or
            $pytestSummary -cnotmatch '\A\.\.[ ]+\[100%\]\n2 passed in [0-9]+(?:\.[0-9]+)?s(?: \([0-9]+:[0-5][0-9]:[0-5][0-9]\))?\z'
        ) {
            throw "Trusted-synthetic gate focused pytest command failed."
        }
        Assert-Phase3dEmptyDirectory `
            -Path $selectedGatePaths.Cache `
            -Label "Trusted-synthetic gate bytecode cache after pytest"
        $resultTestStatus = "VERIFIED_NONTERMINAL"
        if ((Get-Phase3dMonotonicSeconds) -gt $workDeadline) {
            throw "Trusted-synthetic gate work deadline expired before final verification."
        }

        Write-Phase3dTrustedSyntheticGateResult `
            -Status "GATE_VERIFIED_NONTERMINAL" `
            -Stage $resultStage `
            -PlanSha256 $resultPlanSha256 `
            -ClaimSha256 $resultClaimSha256 `
            -CommandSha256 $resultCommandSha256 `
            -DoctorStatus $resultDoctorStatus `
            -TestStatus $resultTestStatus `
            -RuntimeIdentitySha256 $resultRuntimeIdentitySha256 `
            -DependencyIdentitySha256 $resultDependencyIdentitySha256 `
            -SourceIdentitySha256 $resultSourceIdentitySha256 `
            -GitIdentitySha256 $resultGitIdentitySha256 `
            -StageProbeStatus $resultStageProbeStatus `
            -StageProbeBindingSha256 $resultStageProbeBindingSha256 `
            -StageRuntimeTreeSha256 $resultStageRuntimeTreeSha256 `
            -StageProbeResultSha256 $resultStageProbeResultSha256 `
            -ClaimConsumption $resultClaimConsumption
    }
    catch {
        if ((Get-Phase3dMonotonicSeconds) -le $evidenceDeadline) {
            Write-Phase3dTrustedSyntheticGateResult `
                -Status "GATE_FAILED_NONTERMINAL" `
                -Stage $resultStage `
                -PlanSha256 $resultPlanSha256 `
                -ClaimSha256 $resultClaimSha256 `
                -CommandSha256 $resultCommandSha256 `
                -DoctorStatus $resultDoctorStatus `
                -TestStatus $resultTestStatus `
                -RuntimeIdentitySha256 $resultRuntimeIdentitySha256 `
                -DependencyIdentitySha256 $resultDependencyIdentitySha256 `
                -SourceIdentitySha256 $resultSourceIdentitySha256 `
                -GitIdentitySha256 $resultGitIdentitySha256 `
                -StageProbeStatus $resultStageProbeStatus `
                -StageProbeBindingSha256 $resultStageProbeBindingSha256 `
                -StageRuntimeTreeSha256 $resultStageRuntimeTreeSha256 `
                -StageProbeResultSha256 $resultStageProbeResultSha256 `
                -ClaimConsumption $resultClaimConsumption
        }
        throw "Trusted-synthetic runtime gate failed closed."
    }
    finally {
        if ($null -ne $currentDirectoryLease) {
            $currentDirectoryLease.Handle.Dispose()
            $currentDirectoryLease = $null
        }
        if ($null -ne $launchSecretBytes) {
            [Array]::Clear($launchSecretBytes, 0, $launchSecretBytes.Length)
        }
        foreach ($launchName in $phase3dGateLaunchEnvironmentNames) {
            [Environment]::SetEnvironmentVariable(
                $launchName, $null, [EnvironmentVariableTarget]::Process
            )
        }
    }
}

function Invoke-IrS1CapturedProcess {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$Arguments,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$WorkingDirectory
    )

    foreach ($value in @($FilePath, $Arguments, $WorkingDirectory)) {
        if ($value.IndexOf([char]0) -ge 0) {
            throw "Captured process input contains a null character."
        }
    }

    $utf8NoBom = New-Object System.Text.UTF8Encoding($false, $true)
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $FilePath
    $startInfo.Arguments = $Arguments
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = $utf8NoBom
    $startInfo.StandardErrorEncoding = $utf8NoBom

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    try {
        if (-not $process.Start()) {
            throw "Captured process did not start."
        }
        $standardOutputTask = $process.StandardOutput.ReadToEndAsync()
        $standardErrorTask = $process.StandardError.ReadToEndAsync()
        $process.StandardInput.Close()
        $process.WaitForExit()
        return [pscustomobject]@{
            ExitCode = [int]$process.ExitCode
            StandardOutput = [string]$standardOutputTask.GetAwaiter().GetResult()
            StandardError = [string]$standardErrorTask.GetAwaiter().GetResult()
        }
    }
    finally {
        $process.Dispose()
    }
}

function Invoke-IrS1FocusedPytestGate {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$WorkingDirectory,

        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string[]]$FocusedArguments,

        [Parameter(Mandatory = $true)]
        [ValidateRange(1, 10000)]
        [int]$ExpectedPassCount
    )

    foreach ($argument in $FocusedArguments) {
        if (
            $argument.IndexOf([char]0) -ge 0 -or
            $argument.IndexOf("`r") -ge 0 -or
            $argument.IndexOf("`n") -ge 0
        ) {
            throw "IR-S1 focused pytest argument is not response-file safe."
        }
    }
    $focusedArgumentsPath = Join-Path $WorkingDirectory (
        ".mrie-ir-s1-focused-" + [guid]::NewGuid().ToString("N") + ".args"
    )
    if ($focusedArgumentsPath.IndexOf('"') -ge 0) {
        throw "IR-S1 focused pytest response-file path contains a quote."
    }
    $focusedArgumentsCreated = $false
    try {
        $argumentStream = New-Object System.IO.FileStream(
            $focusedArgumentsPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
        $focusedArgumentsCreated = $true
        try {
            $argumentWriter = New-Object System.IO.StreamWriter(
                $argumentStream,
                (New-Object System.Text.UTF8Encoding($false, $true))
            )
            try {
                foreach ($argument in $FocusedArguments) {
                    $argumentWriter.WriteLine($argument)
                }
            }
            finally {
                $argumentWriter.Dispose()
            }
        }
        finally {
            $argumentStream.Dispose()
        }
        $focusedProcess = Invoke-IrS1CapturedProcess `
            -FilePath $FilePath `
            -Arguments ('-I -X utf8 -m pytest "@' + $focusedArgumentsPath + '"') `
            -WorkingDirectory $WorkingDirectory
    }
    finally {
        if (
            $focusedArgumentsCreated -and
            (Test-Path -LiteralPath $focusedArgumentsPath -PathType Leaf)
        ) {
            Remove-Item -LiteralPath $focusedArgumentsPath -Force
        }
    }

    $focusedExitCode = [int]$focusedProcess.ExitCode
    $focusedStandardOutput = [string]$focusedProcess.StandardOutput
    $focusedStandardError = [string]$focusedProcess.StandardError
    if ($focusedStandardOutput.Length -ne 0) {
        Write-Host -NoNewline $focusedStandardOutput
    }
    if ($focusedStandardError.Length -ne 0) {
        Write-Host -NoNewline $focusedStandardError
    }
    if ($focusedExitCode -ne 0) {
        throw "IR-S1 synthetic rehearsal or adversarial pre-gate failed with exit code $focusedExitCode."
    }

    $focusedSummary = (
        $focusedStandardOutput + "`n" + $focusedStandardError
    ).Replace("`r`n", "`n").TrimEnd([char[]]"`r`n")
    if ($focusedSummary -match "(?i)\b\d+ (skipped|xfailed|xpassed|deselected)\b") {
        throw "IR-S1 focused lifecycle proof may not skip, xfail, or deselect any test."
    }
    if ($focusedSummary -cnotmatch "(?m)^$ExpectedPassCount passed in [0-9]+(?:\.[0-9]+)?s(?: \([0-9]+:[0-5][0-9]:[0-5][0-9]\))?$") {
        throw "IR-S1 focused lifecycle proof did not pass its exact frozen test inventory."
    }
}

$irS1FocusedTests = @(
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_executes_mutual_exclusion_before_verification",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_powershell_inventory_transports_space_path_via_stdin",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_transports_quoted_multiline_python_via_stdin",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_mode_is_propagated_through_security_gate",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_initializes_strict_utf8_before_canonical_use",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_security_preserves_distinct_unicode_keys_and_all_serializers_use_exclusive_escapes",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate24_focused_gate_failure_path_is_behaviorally_bound",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_harness_transport_is_windows_safe",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_security_contract_is_behaviorally_bound",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_candidate23_exact_contracts_are_frozen",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_python_harness_has_exact_non_skippable_inventory",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_runs_focused_proof_before_complete_gate",
    "tests/test_ir_s1_synthetic_gate.py::test_candidate_74_governance_corrections_are_durable",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_preserves_security_and_current_checkpoint_checks",
    "tests/test_ir_s1_synthetic_gate.py::test_ir_s1_gate_contains_no_real_boundary_or_network_command",
    "tests/test_ir_s1_boundary_adversarial.py::test_canonical_json_v1_and_candidate23_exact_registries_are_frozen",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[success]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[mutate_then_throw]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[rule_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[filter_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[service_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[profile_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[command_timeout]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[hung_ordinary_command]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_cadence_collision]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[fast_schedule_capacity_boundary]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[completion_handoff_deadline_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_revalidation_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[delayed_permit_consumption]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[deadline_permit_binding_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[batch_flush_deadline_crossing]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[next_deadline_transition_pause]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[posttermination_observation_failure]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[stale_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[replayed_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[stale_state]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[child_before_start]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[cleanup_while_active]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[fingerprint_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[skipped_revalidation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[duplicate_revalidation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[final_boundary_expiry]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_rule_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_filter_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_service_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[continuous_profile_drift]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[monitor_overrun]",
    "tests/test_ir_s1_boundary_adversarial.py::test_exact_entry_paths_contain_every_rehearsal_scenario[policy_shape_tamper]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[authorization_file_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[identity_manifest_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[consumed_record_mismatch]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[mutable_backend_replacement]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[unexpected_evidence_artifact]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[command_descriptor_mutation]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[child_identity_replay]",
    "tests/test_ir_s1_boundary_adversarial.py::test_invariant_specific_broker_failures_are_bounded[job_reconciliation_nonconvergence]",
    "tests/test_ir_s1_boundary_adversarial.py::test_capacity_cap_plus_one_is_rejected_before_state_or_authority",
    "tests/test_ir_s1_boundary_adversarial.py::test_inventory_seal_failure_is_nonterminal_and_leaves_no_postseal_evidence",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_before_barrier]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_after_barrier]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death_after_lease]",
    "tests/test_ir_s1_boundary_adversarial.py::test_parent_death_terminates_job_then_cleans_exact_fake_state[parent_death]",
    "tests/test_ir_s1_boundary_adversarial.py::test_terminal_is_semantically_deterministic_for_equivalent_rehearsals",
    "tests/test_ir_s1_boundary_adversarial.py::test_create_once_state_and_broker_request_replay_fail_closed",
    "tests/test_ir_s1_boundary_adversarial.py::test_broker_rejects_non_derived_and_reparse_request_paths",
    "tests/test_ir_s1_boundary_adversarial.py::test_entry_surface_is_rehearsal_only_and_contains_no_forbidden_operation",
    "tests/test_ir_s1_boundary_adversarial.py::test_command_deadline_policy_has_no_optional_or_scenario_only_path",
    "tests/test_ir_s1_boundary_adversarial.py::test_unknown_mode_scenario_and_extra_argument_are_rejected_before_state"
)
$irS1ExpectedPassCount = 69
if (
    $irS1FocusedTests.Count -ne $irS1ExpectedPassCount -or
    @($irS1FocusedTests | Sort-Object -Unique).Count -ne $irS1ExpectedPassCount
) {
    throw "The frozen IR-S1 focused test inventory is invalid."
}
if ($IrI1OfflineVerification -and $IrS1OfflineVerification) {
    throw "IR-I1 and IR-S1 offline verification modes are mutually exclusive."
}
if ($IrI1OfflineVerification -or $IrS1OfflineVerification) {
    $doctorBoundaryArgs = @("--offline-no-protected-data")
    $pytestBoundaryArgs = @("-m", "not live_raw")
    $expectedDoctorAccessMode = "OFFLINE_NO_PROTECTED_DATA"
}

if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch. Expected '$expectedRoot'; resolved '$projectRoot'."
}

if ($phase3dTrustedSyntheticRuntimeGateSelected) {
    try {
        Invoke-Phase3dTrustedSyntheticRuntimeGate -AuthorizedRoot $projectRoot
    }
    catch {
        [Console]::Error.WriteLine("Trusted-synthetic runtime gate failed closed.")
        exit 1
    }
    return
}

if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw "MRIE virtual environment not found at '$venvPython'."
}

if (-not (Test-Path -LiteralPath $venvRuff -PathType Leaf)) {
    throw "MRIE Ruff executable not found at '$venvRuff'."
}

if (-not (Test-Path -LiteralPath $venvMrie -PathType Leaf)) {
    throw "MRIE console executable not found at '$venvMrie'."
}

$env:PYTHONUTF8 = "1"
Push-Location -LiteralPath $projectRoot
try {
    if ($IrS1OfflineVerification) {
        & $securityScript -RequireClean -IrS1OfflineVerification
        if ($LASTEXITCODE -ne 0) {
            throw "IR-S1 pre-rehearsal clean-state or security check failed."
        }
    }

    & $venvPython -I -m pip check
    if ($LASTEXITCODE -ne 0) { throw "pip check failed." }

    if ($IrS1OfflineVerification) {
        $irS1PytestEnvironment = @(
            "PYTEST_ADDOPTS",
            "PYTEST_PLUGINS",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD"
        )
        $irS1PriorEnvironment = @{}
        foreach ($environmentName in $irS1PytestEnvironment) {
            $irS1PriorEnvironment[$environmentName] = [Environment]::GetEnvironmentVariable(
                $environmentName,
                [EnvironmentVariableTarget]::Process
            )
        }
        try {
            [Environment]::SetEnvironmentVariable(
                "PYTEST_ADDOPTS", $null, [EnvironmentVariableTarget]::Process
            )
            [Environment]::SetEnvironmentVariable(
                "PYTEST_PLUGINS", $null, [EnvironmentVariableTarget]::Process
            )
            [Environment]::SetEnvironmentVariable(
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD", "1", [EnvironmentVariableTarget]::Process
            )
            $irS1FocusedArguments = @(
                "-q",
                "-r",
                "a",
                "--color=no",
                "--noconftest",
                "-p",
                "no:cacheprovider",
                "-W",
                "error"
            ) + $irS1FocusedTests + @("-m", "not live_raw")
            Invoke-IrS1FocusedPytestGate `
                -FilePath $venvPython `
                -WorkingDirectory $projectRoot `
                -FocusedArguments $irS1FocusedArguments `
                -ExpectedPassCount $irS1ExpectedPassCount
        }
        finally {
            foreach ($environmentName in $irS1PytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName,
                    $irS1PriorEnvironment[$environmentName],
                    [EnvironmentVariableTarget]::Process
                )
            }
        }
        & $securityScript -RequireClean -IrS1OfflineVerification
        if ($LASTEXITCODE -ne 0) {
            throw "IR-S1 post-rehearsal clean-state or security check failed."
        }
    }

    if ($IrS1OfflineVerification) {
        $irS1FullPytestEnvironment = @(
            "COVERAGE_FILE",
            "COVERAGE_PROCESS_START",
            "COVERAGE_RCFILE",
            "PYTEST_ADDOPTS",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
            "PYTEST_PLUGINS"
        )
        $irS1FullPytestPriorEnvironment = @{}
        foreach ($environmentName in $irS1FullPytestEnvironment) {
            $irS1FullPytestPriorEnvironment[$environmentName] = [Environment]::GetEnvironmentVariable(
                $environmentName,
                [EnvironmentVariableTarget]::Process
            )
        }
        try {
            foreach ($environmentName in $irS1FullPytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName, $null, [EnvironmentVariableTarget]::Process
                )
            }
            & $venvPython -I -m pytest @pytestBoundaryArgs --cov=mrie --cov-branch `
                --cov-report=term-missing --cov-report="json:$coverageJson" --cov-fail-under=90
            $fullPytestExitCode = $LASTEXITCODE
        }
        finally {
            foreach ($environmentName in $irS1FullPytestEnvironment) {
                [Environment]::SetEnvironmentVariable(
                    $environmentName,
                    $irS1FullPytestPriorEnvironment[$environmentName],
                    [EnvironmentVariableTarget]::Process
                )
            }
        }
    }
    else {
        & $venvPython -m pytest @pytestBoundaryArgs --cov=mrie --cov-branch `
            --cov-report=term-missing --cov-report="json:$coverageJson" --cov-fail-under=90
        $fullPytestExitCode = $LASTEXITCODE
    }
    if ($fullPytestExitCode -ne 0) { throw "pytest or the coverage gate failed." }

    $coverage = Get-Content -LiteralPath $coverageJson -Raw | ConvertFrom-Json
    $statementCoverage = 100.0 * $coverage.totals.covered_lines / `
        $coverage.totals.num_statements
    $branchCoverage = 100.0 * $coverage.totals.covered_branches / `
        $coverage.totals.num_branches
    if ($statementCoverage -lt 90.0) { throw "Statement coverage is below 90%." }
    if ($branchCoverage -lt 90.0) { throw "Branch coverage is below 90%." }
    Write-Host ("Statement coverage: {0:N2}%" -f $statementCoverage)
    Write-Host ("Branch coverage: {0:N2}%" -f $branchCoverage)

    & $venvRuff check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff check failed." }

    & $venvRuff format --check .
    if ($LASTEXITCODE -ne 0) { throw "Ruff format check failed." }

    & $venvPython -m mypy src tests
    if ($LASTEXITCODE -ne 0) { throw "mypy failed." }

    & $venvPython -m mrie version
    if ($LASTEXITCODE -ne 0) { throw "Module version command failed." }

    & $venvPython -m mrie --help
    if ($LASTEXITCODE -ne 0) { throw "Module help command failed." }

    & $venvPython -m mrie doctor @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Module doctor command failed." }

    $moduleWarehouseJson = & $venvPython -m mrie warehouse status --json
    if ($LASTEXITCODE -ne 0) { throw "Module warehouse status command failed." }
    $moduleWarehouse = $moduleWarehouseJson | ConvertFrom-Json
    if (-not $moduleWarehouse.is_current) { throw "Module warehouse status is not current." }
    if ($moduleWarehouse.current_version -ne 1 -or $moduleWarehouse.latest_version -ne 1) {
        throw "Module warehouse status reported the wrong migration version."
    }

    $moduleDoctorJson = & $venvPython -m mrie doctor --json @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Module doctor JSON command failed." }
    $moduleDoctor = $moduleDoctorJson | ConvertFrom-Json
    if ($moduleDoctor.counts.FAIL -ne 0) { throw "Module doctor JSON reported a failed check." }
    $expectedCheckpoint = "PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"
    if ($moduleDoctor.current_checkpoint -cne $expectedCheckpoint) {
        throw "Module doctor JSON reported the wrong checkpoint."
    }
    if ($moduleDoctor.tool_version -cne "0.1.0a0") {
        throw "Module doctor JSON reported the wrong tool version."
    }
    Assert-TrustedSyntheticDoctorStaticContract `
        -Doctor $moduleDoctor `
        -Surface "Module" `
        -ExpectedAccessMode $expectedDoctorAccessMode `
        -ExpectedRuntimeEvidenceEligibility $expectedDoctorRuntimeEvidenceEligibility
    if ($moduleDoctor.checks.identifier -notcontains "root.runtime_reparse") {
        throw "Module doctor JSON omitted the runtime-reparse check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "root.scan") {
        throw "Module doctor JSON omitted the fail-closed scan check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "files.governed_safe") {
        throw "Module doctor JSON omitted the governed-safe-file check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "warehouse.migrations") {
        throw "Module doctor JSON omitted the warehouse-migration check."
    }
    if ($moduleDoctor.checks.identifier -notcontains "data.scope") {
        throw "Module doctor JSON omitted the data-scope check."
    }

    & $venvMrie version
    if ($LASTEXITCODE -ne 0) { throw "Console version command failed." }

    & $venvMrie --help
    if ($LASTEXITCODE -ne 0) { throw "Console help command failed." }

    & $venvMrie doctor @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Console doctor command failed." }

    $consoleWarehouseJson = & $venvMrie warehouse status --json
    if ($LASTEXITCODE -ne 0) { throw "Console warehouse status command failed." }
    $consoleWarehouse = $consoleWarehouseJson | ConvertFrom-Json
    if (-not $consoleWarehouse.is_current) { throw "Console warehouse status is not current." }
    if ($consoleWarehouse.current_version -ne 1 -or $consoleWarehouse.latest_version -ne 1) {
        throw "Console warehouse status reported the wrong migration version."
    }

    $consoleDoctorJson = & $venvMrie doctor --json @doctorBoundaryArgs
    if ($LASTEXITCODE -ne 0) { throw "Console doctor JSON command failed." }
    $consoleDoctor = $consoleDoctorJson | ConvertFrom-Json
    if ($consoleDoctor.counts.FAIL -ne 0) { throw "Console doctor JSON reported a failed check." }
    if ($consoleDoctor.current_checkpoint -cne $expectedCheckpoint) {
        throw "Console doctor JSON reported the wrong checkpoint."
    }
    if ($consoleDoctor.tool_version -cne "0.1.0a0") {
        throw "Console doctor JSON reported the wrong tool version."
    }
    Assert-TrustedSyntheticDoctorStaticContract `
        -Doctor $consoleDoctor `
        -Surface "Console" `
        -ExpectedAccessMode $expectedDoctorAccessMode `
        -ExpectedRuntimeEvidenceEligibility $expectedDoctorRuntimeEvidenceEligibility
    if ($consoleDoctor.checks.identifier -notcontains "root.runtime_reparse") {
        throw "Console doctor JSON omitted the runtime-reparse check."
    }
    if ($consoleDoctor.checks.identifier -notcontains "files.governed_safe") {
        throw "Console doctor JSON omitted the governed-safe-file check."
    }
    if ($consoleDoctor.checks.identifier -notcontains "warehouse.migrations") {
        throw "Console doctor JSON omitted the warehouse-migration check."
    }

    $allowReproductionBackup = $env:MRIE_PHASE1D_REPRODUCTION -eq "1"
    if ($IrS1OfflineVerification) {
        & $securityScript -RequireClean `
            -AllowReproductionBackup:$allowReproductionBackup `
            -IrS1OfflineVerification
    }
    else {
        & $securityScript -AllowReproductionBackup:$allowReproductionBackup `
            -IrI1OfflineVerification:$IrI1OfflineVerification
    }
    if ($LASTEXITCODE -ne 0) { throw "Security and secret checks failed." }

    Write-TrustedSyntheticStaticContract
}
finally {
    if (Test-Path -LiteralPath $coverageJson) {
        Remove-Item -LiteralPath $coverageJson -Force
    }
    Pop-Location
}
