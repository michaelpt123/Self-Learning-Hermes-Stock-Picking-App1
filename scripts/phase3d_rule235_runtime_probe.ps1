# Frozen Rule 235 public-local-CPython candidate probe.
#
# This script grants no authority.  It is eligible to run only after the exact
# Rule 235 action has been accepted and the action-bound consumption record has
# been published create-once, flushed, closed, reopened, and verified by the
# caller.  The probe never starts a process and never contacts the network.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ActionId,

    [Parameter(Mandatory = $true)]
    [string]$ConsumptionSha256
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$AuthorizedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$AuthorityDirectory = "C:\Projects\Market Rotation Intelligence Engine\reports\phase3d-reproduction-authorities"
$PublicMode = "AUTHORIZED_REHEARSAL_THEN_REPRODUCTION"
$ConsumptionSchema = "mrie.phase3d.silver_reproduction_successor.launch_consumption.v1"
$ConsumptionPoint = "BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT"
$ResultSchema = "mrie.phase3d.rule235_runtime_probe.result.v1"
$MaximumConsumptionBytes = 100000
$MaximumCandidateBytes = 100000000
$MaximumResultBytes = 262144
$Utf8 = [System.Text.UTF8Encoding]::new($false, $true)
$Invariant = [System.Globalization.CultureInfo]::InvariantCulture

if (-not [System.Text.RegularExpressions.Regex]::IsMatch(
        $ActionId,
        "\A[0-9a-f]{32}\z",
        [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
    )) {
    throw [System.ArgumentException]::new("ActionId is not exact.")
}
if (-not [System.Text.RegularExpressions.Regex]::IsMatch(
        $ConsumptionSha256,
        "\A[0-9A-F]{64}\z",
        [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
    )) {
    throw [System.ArgumentException]::new("ConsumptionSha256 is not exact.")
}

$ConsumptionPath = [System.IO.Path]::Combine(
    $AuthorityDirectory,
    $ActionId + ".consumed.json"
)
$ResultPath = [System.IO.Path]::Combine(
    $AuthorityDirectory,
    $ActionId + ".runtime-probe.json"
)

$CandidateDefinitions = [object[]]@(
    [ordered]@{
        ordinal = 1
        path = "C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe"
        ancestors = [string[]]@(
            "C:\",
            "C:\Users",
            "C:\Users\Michael",
            "C:\Users\Michael\AppData",
            "C:\Users\Michael\AppData\Local",
            "C:\Users\Michael\AppData\Local\Programs",
            "C:\Users\Michael\AppData\Local\Programs\Python",
            "C:\Users\Michael\AppData\Local\Programs\Python\Python312"
        )
    },
    [ordered]@{
        ordinal = 2
        path = "C:\Program Files\Python312\python.exe"
        ancestors = [string[]]@(
            "C:\",
            "C:\Program Files",
            "C:\Program Files\Python312"
        )
    },
    [ordered]@{
        ordinal = 3
        path = "C:\Program Files\Python 3.12\python.exe"
        ancestors = [string[]]@(
            "C:\",
            "C:\Program Files",
            "C:\Program Files\Python 3.12"
        )
    },
    [ordered]@{
        ordinal = 4
        path = "C:\Python312\python.exe"
        ancestors = [string[]]@(
            "C:\",
            "C:\Python312"
        )
    }
)

function Get-DeepestException {
    param([Parameter(Mandatory = $true)][System.Exception]$Exception)

    $current = $Exception
    while ($null -ne $current.InnerException) {
        $current = $current.InnerException
    }
    return $current
}

function Get-ExactPathObservation {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)

    try {
        $attributes = [System.IO.File]::GetAttributes($LiteralPath)
        return [ordered]@{
            state = "PRESENT"
            attributes = $attributes
            exception_type = $null
        }
    }
    catch {
        $exception = Get-DeepestException -Exception $_.Exception
        if (
            $exception -is [System.IO.FileNotFoundException] -or
            $exception -is [System.IO.DirectoryNotFoundException]
        ) {
            return [ordered]@{
                state = "ABSENT"
                attributes = $null
                exception_type = $exception.GetType().FullName
            }
        }
        return [ordered]@{
            state = "UNPROVED"
            attributes = $null
            exception_type = $exception.GetType().FullName
        }
    }
}

function Test-DirectoryAttributes {
    param([Parameter(Mandatory = $true)][System.IO.FileAttributes]$Attributes)

    $isDirectory = (($Attributes -band [System.IO.FileAttributes]::Directory) -ne 0)
    $isReparse = (($Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
    return ($isDirectory -and -not $isReparse)
}

function Test-RegularFileAttributes {
    param([Parameter(Mandatory = $true)][System.IO.FileAttributes]$Attributes)

    $isDirectory = (($Attributes -band [System.IO.FileAttributes]::Directory) -ne 0)
    $isReparse = (($Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
    $isDevice = (($Attributes -band [System.IO.FileAttributes]::Device) -ne 0)
    return (-not $isDirectory -and -not $isReparse -and -not $isDevice)
}

function Get-Sha256Hex {
    param([Parameter(Mandatory = $true)][byte[]]$Bytes)

    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        $digest = $hasher.ComputeHash($Bytes)
        return [System.BitConverter]::ToString($digest).Replace("-", "")
    }
    finally {
        $hasher.Dispose()
    }
}

function Read-BoundedExactFile {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][int64]$MaximumBytes
    )

    $stream = $null
    $memory = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $LiteralPath,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            65536,
            [System.IO.FileOptions]::SequentialScan
        )
        if ($stream.Length -lt 1 -or $stream.Length -gt $MaximumBytes) {
            throw [System.IO.InvalidDataException]::new("Bounded file length is invalid.")
        }
        $memory = [System.IO.MemoryStream]::new()
        $buffer = [byte[]]::new(65536)
        $total = [int64]0
        while ($true) {
            $read = $stream.Read($buffer, 0, $buffer.Length)
            if ($read -eq 0) {
                break
            }
            if ($total + $read -gt $MaximumBytes) {
                throw [System.IO.InvalidDataException]::new("Bounded file exceeded its limit.")
            }
            $memory.Write($buffer, 0, $read)
            $total += $read
        }
        if ($stream.Length -ne $total) {
            throw [System.IO.InvalidDataException]::new("Bounded file length changed while read.")
        }
        $payload = $memory.ToArray()
        return [ordered]@{
            payload = $payload
            bytes = $total
            sha256 = Get-Sha256Hex -Bytes $payload
        }
    }
    finally {
        if ($null -ne $memory) {
            $memory.Dispose()
        }
        if ($null -ne $stream) {
            $stream.Dispose()
        }
    }
}

function Open-AndMeasureCandidate {
    param([Parameter(Mandatory = $true)][string]$LiteralPath)

    $stream = $null
    $hasher = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $LiteralPath,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read,
            65536,
            [System.IO.FileOptions]::SequentialScan
        )
        $initialLength = $stream.Length
        if ($initialLength -lt 1 -or $initialLength -gt $MaximumCandidateBytes) {
            throw [System.ArgumentOutOfRangeException]::new(
                "candidateLength",
                "Candidate length is outside the exact bound."
            )
        }

        $hasher = [System.Security.Cryptography.SHA256]::Create()
        $buffer = [byte[]]::new(65536)
        $total = [int64]0
        while ($true) {
            $read = $stream.Read($buffer, 0, $buffer.Length)
            if ($read -eq 0) {
                break
            }
            if ($total + $read -gt $MaximumCandidateBytes) {
                throw [System.IO.InvalidDataException]::new("Candidate exceeded the exact bound.")
            }
            [void]$hasher.TransformBlock($buffer, 0, $read, $buffer, 0)
            $total += $read
        }
        [void]$hasher.TransformFinalBlock([byte[]]::new(0), 0, 0)
        if ($total -ne $initialLength -or $stream.Length -ne $total) {
            throw [System.IO.InvalidDataException]::new("Candidate length changed while measured.")
        }

        $digest = [System.BitConverter]::ToString($hasher.Hash).Replace("-", "")
        $result = [ordered]@{
            handle = $stream
            bytes = $total
            sha256 = $digest
        }
        $stream = $null
        return $result
    }
    finally {
        if ($null -ne $hasher) {
            $hasher.Dispose()
        }
        if ($null -ne $stream) {
            $stream.Dispose()
        }
    }
}

function ConvertTo-CanonicalJsonString {
    param([Parameter(Mandatory = $true)][string]$Value)

    $builder = [System.Text.StringBuilder]::new()
    [void]$builder.Append('"')
    foreach ($character in $Value.ToCharArray()) {
        $code = [int]$character
        if ($code -eq 8) {
            [void]$builder.Append("\b")
            continue
        }
        if ($code -eq 9) {
            [void]$builder.Append("\t")
            continue
        }
        if ($code -eq 10) {
            [void]$builder.Append("\n")
            continue
        }
        if ($code -eq 12) {
            [void]$builder.Append("\f")
            continue
        }
        if ($code -eq 13) {
            [void]$builder.Append("\r")
            continue
        }
        if ($code -eq 34) {
            [void]$builder.Append('\"')
            continue
        }
        if ($code -eq 92) {
            [void]$builder.Append("\\")
            continue
        }
        if ($code -lt 32) {
            [void]$builder.Append("\u")
            [void]$builder.Append($code.ToString("x4", $Invariant))
        }
        else {
            [void]$builder.Append($character)
        }
    }
    [void]$builder.Append('"')
    return $builder.ToString()
}

function ConvertTo-CanonicalJson {
    param([AllowNull()][object]$Value)

    if ($null -eq $Value) {
        return "null"
    }
    if ($Value -is [string]) {
        return ConvertTo-CanonicalJsonString -Value $Value
    }
    if ($Value -is [bool]) {
        if ($Value) {
            return "true"
        }
        return "false"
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
        return ([System.Convert]::ToString($Value, $Invariant))
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $keys = [System.Collections.Generic.List[string]]::new()
        foreach ($key in $Value.Keys) {
            if ($key -isnot [string]) {
                throw [System.IO.InvalidDataException]::new("Canonical object key is not a string.")
            }
            $keys.Add($key)
        }
        $keys.Sort([System.StringComparer]::Ordinal)
        $builder = [System.Text.StringBuilder]::new()
        [void]$builder.Append("{")
        $first = $true
        foreach ($key in $keys) {
            if (-not $first) {
                [void]$builder.Append(",")
            }
            $first = $false
            [void]$builder.Append((ConvertTo-CanonicalJsonString -Value $key))
            [void]$builder.Append(":")
            [void]$builder.Append((ConvertTo-CanonicalJson -Value $Value[$key]))
        }
        [void]$builder.Append("}")
        return $builder.ToString()
    }
    if ($Value -is [System.Collections.IEnumerable]) {
        $builder = [System.Text.StringBuilder]::new()
        [void]$builder.Append("[")
        $first = $true
        foreach ($item in $Value) {
            if (-not $first) {
                [void]$builder.Append(",")
            }
            $first = $false
            [void]$builder.Append((ConvertTo-CanonicalJson -Value $item))
        }
        [void]$builder.Append("]")
        return $builder.ToString()
    }
    throw [System.IO.InvalidDataException]::new("Unsupported canonical JSON value type.")
}

function Test-ByteEquality {
    param(
        [Parameter(Mandatory = $true)][byte[]]$Left,
        [Parameter(Mandatory = $true)][byte[]]$Right
    )

    if ($Left.Length -ne $Right.Length) {
        return $false
    }
    $difference = 0
    for ($index = 0; $index -lt $Left.Length; $index++) {
        $difference = $difference -bor ($Left[$index] -bxor $Right[$index])
    }
    return ($difference -eq 0)
}

function Publish-CreateOnceResult {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][byte[]]$Payload
    )

    if ($Payload.Length -lt 1 -or $Payload.Length -gt $MaximumResultBytes) {
        throw [System.IO.InvalidDataException]::new("Result payload is outside the exact bound.")
    }
    $prior = Get-ExactPathObservation -LiteralPath $LiteralPath
    if ($prior["state"] -ne "ABSENT") {
        throw [System.IO.IOException]::new("Result path is not exactly absent.")
    }

    $stream = $null
    try {
        $stream = [System.IO.FileStream]::new(
            $LiteralPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::Read,
            65536,
            [System.IO.FileOptions]::WriteThrough
        )
        $stream.Write($Payload, 0, $Payload.Length)
        $stream.Flush($true)
    }
    finally {
        if ($null -ne $stream) {
            $stream.Dispose()
        }
    }

    $attributes = Get-ExactPathObservation -LiteralPath $LiteralPath
    if (
        $attributes["state"] -ne "PRESENT" -or
        -not (Test-RegularFileAttributes -Attributes $attributes["attributes"])
    ) {
        throw [System.IO.InvalidDataException]::new("Published result is not a regular non-reparse file.")
    }
    $readback = Read-BoundedExactFile -LiteralPath $LiteralPath -MaximumBytes $MaximumResultBytes
    if (
        $readback["bytes"] -ne $Payload.Length -or
        -not (Test-ByteEquality -Left $Payload -Right $readback["payload"])
    ) {
        throw [System.IO.InvalidDataException]::new("Published result readback differs.")
    }
}

# The in-root authority directory is checked only by exact literal name.  No
# parent or sibling enumeration occurs.
foreach ($directory in [string[]]@(
        $AuthorizedRoot,
        [System.IO.Path]::Combine($AuthorizedRoot, "reports"),
        $AuthorityDirectory
    )) {
    $observation = Get-ExactPathObservation -LiteralPath $directory
    if (
        $observation["state"] -ne "PRESENT" -or
        -not (Test-DirectoryAttributes -Attributes $observation["attributes"])
    ) {
        throw [System.IO.InvalidDataException]::new("Authority directory chain is not exact.")
    }
}

$consumptionObservation = Get-ExactPathObservation -LiteralPath $ConsumptionPath
if (
    $consumptionObservation["state"] -ne "PRESENT" -or
    -not (Test-RegularFileAttributes -Attributes $consumptionObservation["attributes"])
) {
    throw [System.IO.InvalidDataException]::new("Consumption record is not an exact regular file.")
}
$consumption = Read-BoundedExactFile `
    -LiteralPath $ConsumptionPath `
    -MaximumBytes $MaximumConsumptionBytes
if ($consumption["sha256"] -cne $ConsumptionSha256) {
    throw [System.IO.InvalidDataException]::new("Consumption record hash differs.")
}
$consumptionBytes = [byte[]]$consumption["payload"]
if (
    $consumptionBytes.Length -ge 3 -and
    $consumptionBytes[0] -eq 0xEF -and
    $consumptionBytes[1] -eq 0xBB -and
    $consumptionBytes[2] -eq 0xBF
) {
    throw [System.IO.InvalidDataException]::new("Consumption record has a UTF-8 BOM.")
}
$consumptionText = $Utf8.GetString($consumptionBytes)
if ($consumptionText.IndexOf("`r", [System.StringComparison]::Ordinal) -ge 0) {
    throw [System.IO.InvalidDataException]::new("Consumption record contains CR.")
}
$escapedActionId = [System.Text.RegularExpressions.Regex]::Escape($ActionId)
$escapedConsumptionPoint = [System.Text.RegularExpressions.Regex]::Escape($ConsumptionPoint)
$escapedPublicMode = [System.Text.RegularExpressions.Regex]::Escape($PublicMode)
$escapedConsumptionSchema = [System.Text.RegularExpressions.Regex]::Escape($ConsumptionSchema)
$consumptionPattern = (
    '\A\{"action_id":"' + $escapedActionId +
    '","automatic_retry":false,"consumed_at_utc":"(?<consumed>[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,7})?Z)","consumption_point":"' +
    $escapedConsumptionPoint + '","mode":"' + $escapedPublicMode +
    '","schema":"' + $escapedConsumptionSchema + '"\}\n\z'
)
$consumptionMatch = [System.Text.RegularExpressions.Regex]::Match(
    $consumptionText,
    $consumptionPattern,
    [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
)
if (-not $consumptionMatch.Success) {
    throw [System.IO.InvalidDataException]::new("Consumption record schema or canonical bytes differ.")
}
$parsedConsumedAt = [System.DateTimeOffset]::MinValue
$dateStyles = (
    [System.Globalization.DateTimeStyles]::AssumeUniversal -bor
    [System.Globalization.DateTimeStyles]::AdjustToUniversal
)
if (-not [System.DateTimeOffset]::TryParse(
        $consumptionMatch.Groups["consumed"].Value,
        $Invariant,
        $dateStyles,
        [ref]$parsedConsumedAt
    )) {
    throw [System.IO.InvalidDataException]::new("Consumption timestamp is invalid.")
}
$consumptionWindowNowUtc = [System.DateTimeOffset]::UtcNow
$consumptionWindowFloorUtc = $consumptionWindowNowUtc.Subtract(
    [System.TimeSpan]::FromHours(12)
)
if (
    $parsedConsumedAt -gt $consumptionWindowNowUtc -or
    $parsedConsumedAt -lt $consumptionWindowFloorUtc
) {
    throw [System.IO.InvalidDataException]::new("Consumption timestamp is outside the exact Rule 235 window.")
}

# This exact early absence gate occurs after consumption validation and before
# any candidate or candidate-ancestor contact.  CreateNew remains the final
# race-safe publication gate.
$earlyResultObservation = Get-ExactPathObservation -LiteralPath $ResultPath
if ($earlyResultObservation["state"] -ne "ABSENT") {
    throw [System.IO.IOException]::new("Result path is not exactly absent before candidate contact.")
}

$candidatePaths = [string[]]@(
    $CandidateDefinitions[0]["path"],
    $CandidateDefinitions[1]["path"],
    $CandidateDefinitions[2]["path"],
    $CandidateDefinitions[3]["path"]
)
$candidateListBytes = $Utf8.GetBytes(([string]::Join("`n", $candidatePaths) + "`n"))
$candidateListSha256 = Get-Sha256Hex -Bytes $candidateListBytes

$outcomes = [object[]]@(
    [ordered]@{ ordinal = 1; path = $candidatePaths[0]; outcome = "NOT_PROBED"; reason_code = $null; observation_path = $null },
    [ordered]@{ ordinal = 2; path = $candidatePaths[1]; outcome = "NOT_PROBED"; reason_code = $null; observation_path = $null },
    [ordered]@{ ordinal = 3; path = $candidatePaths[2]; outcome = "NOT_PROBED"; reason_code = $null; observation_path = $null },
    [ordered]@{ ordinal = 4; path = $candidatePaths[3]; outcome = "NOT_PROBED"; reason_code = $null; observation_path = $null }
)

$startedAtUtc = [System.DateTimeOffset]::UtcNow.ToString(
    "yyyy-MM-dd'T'HH:mm:ss.fffffff'Z'",
    $Invariant
)
$selectedHandle = $null
$selectedRuntime = $null
$status = "NO_ELIGIBLE_RUNTIME_CANDIDATE"
$stage = "COMPLETE"
$reasonCode = "ALL_CANDIDATES_EXACTLY_ABSENT"
$exitCode = 3
$stopped = $false

try {
    :CandidateLoop for ($candidateIndex = 0; $candidateIndex -lt $CandidateDefinitions.Length; $candidateIndex++) {
        $definition = $CandidateDefinitions[$candidateIndex]
        $outcome = $outcomes[$candidateIndex]

        foreach ($ancestor in $definition["ancestors"]) {
            $ancestorObservation = Get-ExactPathObservation -LiteralPath $ancestor
            if ($ancestorObservation["state"] -eq "ABSENT") {
                $outcome["outcome"] = "ABSENT"
                $outcome["reason_code"] = "EXACT_ANCESTOR_ABSENT"
                $outcome["observation_path"] = $ancestor
                continue CandidateLoop
            }
            if ($ancestorObservation["state"] -eq "UNPROVED") {
                $outcome["outcome"] = "UNPROVED_ERROR"
                $outcome["reason_code"] = "ANCESTOR_OBSERVATION_UNPROVED"
                $outcome["observation_path"] = $ancestor
                $status = "REFUSED"
                $stage = "CANDIDATE_PROBE"
                $reasonCode = "ANCESTOR_OBSERVATION_UNPROVED"
                $exitCode = 2
                $stopped = $true
                break CandidateLoop
            }
            if (-not (Test-DirectoryAttributes -Attributes $ancestorObservation["attributes"])) {
                $outcome["outcome"] = "PRESENT_INELIGIBLE"
                $outcome["reason_code"] = "ANCESTOR_NOT_REGULAR_NON_REPARSE_DIRECTORY"
                $outcome["observation_path"] = $ancestor
                $status = "REFUSED"
                $stage = "CANDIDATE_PROBE"
                $reasonCode = "PRESENT_INELIGIBLE_ANCESTOR"
                $exitCode = 2
                $stopped = $true
                break CandidateLoop
            }
        }

        $candidatePath = [string]$definition["path"]
        $candidateObservation = Get-ExactPathObservation -LiteralPath $candidatePath
        if ($candidateObservation["state"] -eq "ABSENT") {
            $outcome["outcome"] = "ABSENT"
            $outcome["reason_code"] = "EXACT_CANDIDATE_ABSENT"
            $outcome["observation_path"] = $candidatePath
            continue CandidateLoop
        }
        if ($candidateObservation["state"] -eq "UNPROVED") {
            $outcome["outcome"] = "UNPROVED_ERROR"
            $outcome["reason_code"] = "CANDIDATE_OBSERVATION_UNPROVED"
            $outcome["observation_path"] = $candidatePath
            $status = "REFUSED"
            $stage = "CANDIDATE_PROBE"
            $reasonCode = "CANDIDATE_OBSERVATION_UNPROVED"
            $exitCode = 2
            $stopped = $true
            break CandidateLoop
        }
        if (-not (Test-RegularFileAttributes -Attributes $candidateObservation["attributes"])) {
            $outcome["outcome"] = "PRESENT_INELIGIBLE"
            $outcome["reason_code"] = "CANDIDATE_NOT_REGULAR_NON_REPARSE_FILE"
            $outcome["observation_path"] = $candidatePath
            $status = "REFUSED"
            $stage = "CANDIDATE_PROBE"
            $reasonCode = "PRESENT_INELIGIBLE_CANDIDATE"
            $exitCode = 2
            $stopped = $true
            break CandidateLoop
        }

        try {
            $measurement = Open-AndMeasureCandidate -LiteralPath $candidatePath
            $selectedHandle = $measurement["handle"]
            if ($selectedHandle.Name -cne $candidatePath) {
                throw [System.IO.InvalidDataException]::new("Candidate handle path differs.")
            }
            foreach ($ancestor in $definition["ancestors"]) {
                $postOpenAncestor = Get-ExactPathObservation -LiteralPath $ancestor
                if (
                    $postOpenAncestor["state"] -ne "PRESENT" -or
                    -not (Test-DirectoryAttributes -Attributes $postOpenAncestor["attributes"])
                ) {
                    throw [System.IO.InvalidDataException]::new("Candidate ancestor changed after open.")
                }
            }
            $postOpenObservation = Get-ExactPathObservation -LiteralPath $candidatePath
            if (
                $postOpenObservation["state"] -ne "PRESENT" -or
                -not (Test-RegularFileAttributes -Attributes $postOpenObservation["attributes"])
            ) {
                throw [System.IO.InvalidDataException]::new("Candidate path changed after open.")
            }
            $selectedRuntime = [ordered]@{
                ordinal = [int]$definition["ordinal"]
                path = $candidatePath
                bytes = [int64]$measurement["bytes"]
                sha256 = [string]$measurement["sha256"]
            }
            $outcome["outcome"] = "SELECTED"
            $outcome["reason_code"] = $null
            $outcome["observation_path"] = $candidatePath
            $status = "RUNTIME_CANDIDATE_SELECTED"
            $stage = "COMPLETE"
            $reasonCode = $null
            $exitCode = 0
            $stopped = $true
            break CandidateLoop
        }
        catch {
            if ($null -ne $selectedHandle) {
                $selectedHandle.Dispose()
                $selectedHandle = $null
            }
            $measurementException = Get-DeepestException -Exception $_.Exception
            if ($measurementException -is [System.ArgumentOutOfRangeException]) {
                $outcome["outcome"] = "PRESENT_INELIGIBLE"
                $outcome["reason_code"] = "CANDIDATE_LENGTH_OUTSIDE_BOUND"
                $reasonCode = "PRESENT_INELIGIBLE_CANDIDATE_LENGTH"
            }
            else {
                $outcome["outcome"] = "UNPROVED_ERROR"
                $outcome["reason_code"] = "CANDIDATE_OPEN_OR_MEASUREMENT_UNPROVED"
                $reasonCode = "CANDIDATE_OPEN_OR_MEASUREMENT_UNPROVED"
            }
            $outcome["observation_path"] = $candidatePath
            $status = "REFUSED"
            $stage = "CANDIDATE_PROBE"
            $exitCode = 2
            $stopped = $true
            break CandidateLoop
        }
    }

    if ($stopped) {
        $notProbedOutcome = "NOT_PROBED_AFTER_REFUSAL"
        if ($status -eq "RUNTIME_CANDIDATE_SELECTED") {
            $notProbedOutcome = "NOT_PROBED_AFTER_SELECTION"
        }
        foreach ($candidateOutcome in $outcomes) {
            if ($candidateOutcome["outcome"] -eq "NOT_PROBED") {
                $candidateOutcome["outcome"] = $notProbedOutcome
                $candidateOutcome["reason_code"] = "ORDERED_PROBE_TERMINATED"
            }
        }
    }

    $completedAtUtc = [System.DateTimeOffset]::UtcNow.ToString(
        "yyyy-MM-dd'T'HH:mm:ss.fffffff'Z'",
        $Invariant
    )
    $result = [ordered]@{
        schema = $ResultSchema
        action_id = $ActionId
        mode = $PublicMode
        status = $status
        stage = $stage
        reason_code = $reasonCode
        authority_disposition = "CONSUMED"
        attempt = 1
        consumption = [ordered]@{
            path = "reports/phase3d-reproduction-authorities/" + $ActionId + ".consumed.json"
            utf8_bytes = [int64]$consumption["bytes"]
            sha256 = [string]$consumption["sha256"]
        }
        consumed_at_utc = $consumptionMatch.Groups["consumed"].Value
        consumption_point = $ConsumptionPoint
        candidate_selection = "ORDERED_FIRST_ELIGIBLE__EXACT_ABSENCE_ADVANCES_ONLY"
        candidate_list_sha256 = $candidateListSha256
        candidate_outcomes = $outcomes
        selected_runtime = $selectedRuntime
        maximum_candidate_bytes = $MaximumCandidateBytes
        selected_handle = "READ_ONLY__FILESHARE_READ__NO_WRITE_OR_DELETE_SHARE__RETAINED_THROUGH_RESULT_READBACK_THEN_CLOSED"
        filesystem_assurance = "REDUCED_ASSURANCE__LITERAL_PATH_AND_ATTRIBUTES_PLUS_RETAINED_HANDLE_BYTES_ONLY"
        path_assurance = "EXACT_LITERAL_ANCESTORS__NO_ENUMERATION__NO_FINAL_HANDLE_PATH_OR_FILE_ID"
        identity_assurance = "SHA256_AND_BYTE_COUNT__NOT_SIGNATURE_AUTHENTICATION"
        toctou_assurance = "PREOPEN_PATH_TO_OBJECT_RACE_NOT_ELIMINATED__POSTOPEN_WRITE_AND_DELETE_SHARE_DENIED"
        same_account_concurrent_mutation_protection = "INCOMPLETE"
        runtime_authentication = "NOT_PERFORMED"
        runtime_launch = "NOT_PERFORMED"
        child_process_creation = "PROHIBITED_AND_NOT_PERFORMED"
        network_contact = "PROHIBITED_AND_NOT_PERFORMED"
        path_enumeration = "PROHIBITED_AND_NOT_PERFORMED"
        registry_wmi_com_contact = "PROHIBITED_AND_NOT_PERFORMED"
        external_utility_or_module = "PROHIBITED_AND_NOT_USED"
        fallback = "PROHIBITED_AFTER_ANY_PRESENT_OR_UNPROVED_CANDIDATE"
        automatic_retry = $false
        cleanup_disposition = "NO_AUTOMATIC_DELETION__RETAIN_ALL_MATERIAL"
        result_path = "reports/phase3d-reproduction-authorities/" + $ActionId + ".runtime-probe.json"
        started_at_utc = $startedAtUtc
        completed_at_utc = $completedAtUtc
    }
    $resultText = (ConvertTo-CanonicalJson -Value $result) + "`n"
    $resultBytes = $Utf8.GetBytes($resultText)
    Publish-CreateOnceResult -LiteralPath $ResultPath -Payload $resultBytes
}
finally {
    if ($null -ne $selectedHandle) {
        $selectedHandle.Dispose()
    }
}

exit $exitCode
