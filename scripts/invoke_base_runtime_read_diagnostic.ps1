[CmdletBinding()]
param(
    [string]$Mode,
    [string]$TargetPath,
    [string]$InputRoot
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)

function New-DiagnosticErrorRecord {
    param([System.Exception]$Exception)

    $message = [string]$Exception.Message
    $exceptionText = [string]$Exception.ToString()
    $hasInnerException = ($null -ne $Exception.InnerException)
    $record = [ordered]@{
        exceptionType = $Exception.GetType().FullName
        hResult = $Exception.HResult
        message = $message
        messageUtf8Base64 = [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes($message)
        )
        exceptionTextUtf8Base64 = [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes($exceptionText)
        )
        hasInnerException = $hasInnerException
    }
    if ($hasInnerException) {
        $innerException = $Exception.InnerException
        $innerMessage = [string]$innerException.Message
        $innerExceptionText = [string]$innerException.ToString()
        $record['innerExceptionType'] = $innerException.GetType().FullName
        $record['innerHResult'] = $innerException.HResult
        $record['innerMessage'] = $innerMessage
        $record['innerMessageUtf8Base64'] = [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes($innerMessage)
        )
        $record['innerExceptionTextUtf8Base64'] = [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes($innerExceptionText)
        )
    }
    return $record
}

function Add-PathGuardReasons {
    param(
        [string]$Name,
        [string]$Value,
        [System.Collections.Generic.List[string]]$Reasons
    )

    if ([string]::IsNullOrWhiteSpace($Value)) {
        [void]$Reasons.Add("${Name}_MISSING")
        return
    }
    if ($Value -notmatch '^[A-Za-z]:\\') {
        [void]$Reasons.Add("${Name}_NOT_CONVENTIONAL_DOS_ABSOLUTE")
    }
    if ($Value.Length -eq 3) {
        [void]$Reasons.Add("${Name}_DRIVE_ROOT_REJECTED")
    }
    if ($Value.Contains('/')) {
        [void]$Reasons.Add("${Name}_FORWARD_SLASH_REJECTED")
    }
    if ($Value.IndexOfAny([char[]]'*?') -ge 0) {
        [void]$Reasons.Add("${Name}_WILDCARD_REJECTED")
    }
    if ($Value.IndexOf(':', 2) -ge 0) {
        [void]$Reasons.Add("${Name}_ALTERNATE_DATA_STREAM_REJECTED")
    }
    if ($Value.IndexOfAny([System.IO.Path]::GetInvalidPathChars()) -ge 0) {
        [void]$Reasons.Add("${Name}_INVALID_CHARACTER_REJECTED")
    }

    try {
        $normalized = [System.IO.Path]::GetFullPath($Value)
        if (-not [string]::Equals(
                $Value,
                $normalized,
                [System.StringComparison]::OrdinalIgnoreCase
            )) {
            [void]$Reasons.Add("${Name}_NONCANONICAL_PATH_REJECTED")
        }
    }
    catch {
        [void]$Reasons.Add("${Name}_NORMALIZATION_FAILED")
    }

    if ($Value.Length -gt 3) {
        $components = $Value.Substring(3).Split([char]'\')
        foreach ($component in $components) {
            if (
                [string]::IsNullOrEmpty($component) -or
                $component -eq '.' -or
                $component -eq '..' -or
                $component -ne $component.Trim() -or
                $component.EndsWith('.')
            ) {
                [void]$Reasons.Add("${Name}_UNSAFE_COMPONENT_REJECTED")
                break
            }
            if (
                $component -match
                '^(?i:CON|PRN|AUX|NUL|CLOCK\$|CONIN\$|CONOUT\$|COM(?:[1-9]|[\u00B9\u00B2\u00B3])|LPT(?:[1-9]|[\u00B9\u00B2\u00B3]))(?:\..*)?$'
            ) {
                [void]$Reasons.Add("${Name}_RESERVED_DEVICE_COMPONENT_REJECTED")
                break
            }
        }
    }
}

$beforeGuardUtc = [DateTimeOffset]::UtcNow.ToString('o')
$result = [ordered]@{
    schema = 'mrie.base_runtime_read_diagnostic.v1'
    mode = $Mode
    targetPath = $TargetPath
    inputRoot = $InputRoot
    guardAccepted = $false
    metadataQueryAttempted = $false
    contentReadAttempted = $false
    beforeGuardUtc = $beforeGuardUtc
}
$guardReasons = [System.Collections.Generic.List[string]]::new()

if (($Mode -cne 'REHEARSAL') -and ($Mode -cne 'AUTHORIZED_QUERY')) {
    [void]$guardReasons.Add('MODE_REJECTED')
}

Add-PathGuardReasons -Name 'INPUT_ROOT' -Value $InputRoot -Reasons $guardReasons
Add-PathGuardReasons -Name 'TARGET_PATH' -Value $TargetPath -Reasons $guardReasons

if ($Mode -ceq 'REHEARSAL') {
    $expectedRehearsalRoot = [System.IO.Path]::GetFullPath(
        [System.IO.Path]::Combine(
            $PSScriptRoot,
            '..',
            'reports',
            'rehearsals',
            'base-runtime-read-diagnostic'
        )
    )
    $result['expectedRehearsalRoot'] = $expectedRehearsalRoot
    if (-not [string]::Equals(
            $InputRoot,
            $expectedRehearsalRoot,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        [void]$guardReasons.Add('REHEARSAL_ROOT_MISMATCH')
    }
}
elseif ($Mode -ceq 'AUTHORIZED_QUERY') {
    $authorizedInputRoot =
        'C:\Users\Michael\AppData\Local\Programs\Python\Python312'
    $authorizedTargetPath =
        'C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe'
    $result['authorizedInputRoot'] = $authorizedInputRoot
    $result['authorizedTargetPath'] = $authorizedTargetPath
    if (-not [string]::Equals(
            $InputRoot,
            $authorizedInputRoot,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        [void]$guardReasons.Add('AUTHORIZED_INPUT_ROOT_MISMATCH')
    }
    if (-not [string]::Equals(
            $TargetPath,
            $authorizedTargetPath,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        [void]$guardReasons.Add('AUTHORIZED_TARGET_PATH_MISMATCH')
    }
}

if (
    -not [string]::IsNullOrWhiteSpace($InputRoot) -and
    -not [string]::IsNullOrWhiteSpace($TargetPath)
) {
    try {
        $targetParent = [System.IO.Path]::GetDirectoryName($TargetPath)
        if (-not [string]::Equals(
                $targetParent,
                $InputRoot,
                [System.StringComparison]::OrdinalIgnoreCase
            )) {
            [void]$guardReasons.Add('TARGET_NOT_DIRECT_CHILD_OF_INPUT_ROOT')
        }
    }
    catch {
        [void]$guardReasons.Add('TARGET_PARENT_EVALUATION_FAILED')
    }
}

if ($guardReasons.Count -gt 0) {
    $result['classification'] = 'INPUT_GUARD_REJECTED'
    $result['guardReasons'] = @($guardReasons)
}
else {
    $result['guardAccepted'] = $true
    $result['beforeMetadataUtc'] = [DateTimeOffset]::UtcNow.ToString('o')
    try {
        $result['metadataQueryAttempted'] = $true
        $attributes = [System.IO.File]::GetAttributes($TargetPath)
        $isDirectory = (
            ($attributes -band [System.IO.FileAttributes]::Directory) -ne 0
        )
        $isReparsePoint = (
            ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0
        )
        $isDevice = (
            ($attributes -band [System.IO.FileAttributes]::Device) -ne 0
        )
        $result['metadata'] = [ordered]@{
            attributesValue = [int64]$attributes
            attributesText = $attributes.ToString()
            isDirectory = $isDirectory
            isReparsePoint = $isReparsePoint
            isDevice = $isDevice
        }

        if ($isReparsePoint) {
            $result['classification'] = 'TARGET_REPARSE_POINT'
        }
        elseif ($isDirectory -or $isDevice) {
            $result['classification'] = 'TARGET_NOT_DIRECT_REGULAR_FILE'
        }
        else {
            $result['contentReadAttempted'] = $true
            $result['beforeContentReadUtc'] = [DateTimeOffset]::UtcNow.ToString('o')
            $bytes = $null
            try {
                $bytes = [System.IO.File]::ReadAllBytes($TargetPath)
            }
            catch {
                $result['classification'] = 'CONTENT_READ_FAILED'
                $result['error'] = New-DiagnosticErrorRecord -Exception $_.Exception
            }

            if ($null -ne $bytes) {
                try {
                    $sha256 = [System.Security.Cryptography.SHA256]::Create()
                    try {
                        $digest = $sha256.ComputeHash($bytes)
                    }
                    finally {
                        $sha256.Dispose()
                    }
                    $result['classification'] = 'TARGET_DIRECT_REGULAR_FILE_READ'
                    $result['contentBytes'] = [int64]$bytes.LongLength
                    $result['contentSha256'] = (
                        [BitConverter]::ToString($digest)
                    ).Replace('-', '')
                }
                catch {
                    $result['classification'] = 'CONTENT_HASH_FAILED'
                    $result['contentBytes'] = [int64]$bytes.LongLength
                    $result['error'] = New-DiagnosticErrorRecord -Exception $_.Exception
                }
            }
        }
    }
    catch {
        $exception = $_.Exception
        $classificationException = $exception
        if ($null -ne $exception.InnerException) {
            $classificationException = $exception.InnerException
        }
        if (
            ($classificationException -is [System.IO.FileNotFoundException]) -or
            ($classificationException -is [System.IO.DirectoryNotFoundException])
        ) {
            $result['classification'] = 'TARGET_ABSENT'
        }
        else {
            $result['classification'] = 'METADATA_QUERY_FAILED'
        }
        $result['error'] = New-DiagnosticErrorRecord -Exception $exception
    }
}

$result['terminalUtc'] = [DateTimeOffset]::UtcNow.ToString('o')
if ($Mode -ceq 'REHEARSAL') {
    $result['authorityDisposition'] = 'NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED'
}
else {
    $result['authorityDisposition'] = 'CALLER_GOVERNED_TIER_1_DISPOSITION_REQUIRED'
}
$json = $result | ConvertTo-Json -Depth 8 -Compress
[Console]::Out.Write($json)
