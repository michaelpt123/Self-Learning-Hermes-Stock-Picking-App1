# Copyright (c) MRIE contributors.
#
# Dormant Rule 103 publication executor.  Dot-sourcing this file defines one
# function and performs no work.  Execution remains separately governed.

function Invoke-MrieHelperPublication {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string] $SourceEnvelopePath,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary] $Plan,

        [Parameter(Mandatory = $true)]
        [string] $AttemptRoot,

        [Parameter(Mandatory = $true)]
        [string] $WorkRoot,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [string] $DisposableRoot,

        [Parameter(Mandatory = $true)]
        [string] $EvidenceRoot,

        [Parameter(Mandatory = $true)]
        [long] $MonotonicDeadlineTicks
    )

    Set-StrictMode -Version Latest

    function Assert-MriePublicationDeadline {
        if ([System.Diagnostics.Stopwatch]::GetTimestamp() -ge $MonotonicDeadlineTicks) {
            throw 'MRIE_HELPER_PUBLICATION_DEADLINE_EXCEEDED'
        }
    }

    function Close-MrieDisposable {
        param(
            [Parameter(Mandatory = $true)] [System.IDisposable] $Disposable,
            [switch] $PreservePrimary
        )

        $firstFailure = $null
        try {
            Assert-MriePublicationDeadline
        }
        catch {
            $firstFailure = $_.Exception
        }
        try {
            $Disposable.Dispose()
        }
        catch {
            if ($null -eq $firstFailure) {
                $firstFailure = $_.Exception
            }
        }
        try {
            Assert-MriePublicationDeadline
        }
        catch {
            if ($null -eq $firstFailure) {
                $firstFailure = $_.Exception
            }
        }
        if (-not $PreservePrimary -and $null -ne $firstFailure) {
            throw $firstFailure
        }
    }

    function Join-MriePath {
        param([Parameter(Mandatory = $true)] [string[]] $Parts)

        Assert-MriePublicationDeadline
        $joined = [System.IO.Path]::Combine($Parts)
        Assert-MriePublicationDeadline
        return $joined
    }

    function Get-MrieParentPath {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $parent = [System.IO.Path]::GetDirectoryName($Path)
        Assert-MriePublicationDeadline
        return $parent
    }

    function Test-MrieFileExists {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $exists = [System.IO.File]::Exists($Path)
        Assert-MriePublicationDeadline
        return $exists
    }

    function Test-MrieDirectoryExists {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $exists = [System.IO.Directory]::Exists($Path)
        Assert-MriePublicationDeadline
        return $exists
    }

    function Get-MrieFileAttributes {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $attributes = [System.IO.File]::GetAttributes($Path)
        Assert-MriePublicationDeadline
        return $attributes
    }

    function Open-MrieFileStream {
        param(
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [System.IO.FileMode] $Mode,
            [Parameter(Mandatory = $true)] [System.IO.FileAccess] $Access,
            [Parameter(Mandatory = $true)] [System.IO.FileShare] $Share,
            [Parameter(Mandatory = $true)] [System.IO.FileOptions] $Options
        )

        $opened = $null
        try {
            Assert-MriePublicationDeadline
            $opened = [System.IO.FileStream]::new(
                $Path,
                $Mode,
                $Access,
                $Share,
                65536,
                $Options
            )
            Assert-MriePublicationDeadline
            return $opened
        }
        catch {
            if ($null -ne $opened) {
                Close-MrieDisposable -Disposable $opened -PreservePrimary
            }
            throw
        }
    }

    function Get-MrieStreamLength {
        param([Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream)

        Assert-MriePublicationDeadline
        $length = $Stream.Length
        Assert-MriePublicationDeadline
        return [long] $length
    }

    function Set-MrieStreamPosition {
        param(
            [Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream,
            [Parameter(Mandatory = $true)] [long] $Position
        )

        Assert-MriePublicationDeadline
        $Stream.Position = $Position
        Assert-MriePublicationDeadline
    }

    function Read-MrieStreamChunk {
        param(
            [Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream,
            [Parameter(Mandatory = $true)] [byte[]] $Buffer,
            [Parameter(Mandatory = $true)] [int] $Offset,
            [Parameter(Mandatory = $true)] [int] $Count
        )

        Assert-MriePublicationDeadline
        $read = $Stream.Read($Buffer, $Offset, $Count)
        Assert-MriePublicationDeadline
        return [int] $read
    }

    function Read-MrieStreamByte {
        param([Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream)

        Assert-MriePublicationDeadline
        $value = $Stream.ReadByte()
        Assert-MriePublicationDeadline
        return [int] $value
    }

    function Write-MrieStreamBytes {
        param(
            [Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream,
            [Parameter(Mandatory = $true)] [byte[]] $Bytes
        )

        Assert-MriePublicationDeadline
        $Stream.Write($Bytes, 0, $Bytes.Length)
        Assert-MriePublicationDeadline
    }

    function Flush-MrieStreamDurably {
        param([Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream)

        Assert-MriePublicationDeadline
        $Stream.Flush($true)
        Assert-MriePublicationDeadline
    }

    function Move-MrieFileNoReplace {
        param(
            [Parameter(Mandatory = $true)] [string] $Source,
            [Parameter(Mandatory = $true)] [string] $Destination
        )

        Assert-MriePublicationDeadline
        [System.IO.File]::Move($Source, $Destination)
        Assert-MriePublicationDeadline
    }

    function ConvertTo-MrieUtf8Bytes {
        param([Parameter(Mandatory = $true)] [string] $Value)

        Assert-MriePublicationDeadline
        $bytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes($Value)
        Assert-MriePublicationDeadline
        return ,$bytes
    }

    function ConvertFrom-MrieUtf8Bytes {
        param([Parameter(Mandatory = $true)] [byte[]] $Bytes)

        Assert-MriePublicationDeadline
        $value = [System.Text.UTF8Encoding]::new($false, $true).GetString($Bytes)
        Assert-MriePublicationDeadline
        return $value
    }

    function ConvertTo-MrieAsciiBytes {
        param([Parameter(Mandatory = $true)] [string] $Value)

        Assert-MriePublicationDeadline
        $bytes = [System.Text.Encoding]::ASCII.GetBytes($Value)
        Assert-MriePublicationDeadline
        return ,$bytes
    }

    function ConvertFrom-MrieAsciiBytes {
        param(
            [Parameter(Mandatory = $true)] [byte[]] $Bytes,
            [Parameter(Mandatory = $true)] [int] $Offset,
            [Parameter(Mandatory = $true)] [int] $Count
        )

        Assert-MriePublicationDeadline
        $value = [System.Text.Encoding]::ASCII.GetString($Bytes, $Offset, $Count)
        Assert-MriePublicationDeadline
        return $value
    }

    function ConvertFrom-MrieBase64 {
        param([Parameter(Mandatory = $true)] [string] $Value)

        Assert-MriePublicationDeadline
        $bytes = [System.Convert]::FromBase64String($Value)
        Assert-MriePublicationDeadline
        return ,$bytes
    }

    function ConvertTo-MrieBase64 {
        param([Parameter(Mandatory = $true)] [byte[]] $Bytes)

        Assert-MriePublicationDeadline
        $value = [System.Convert]::ToBase64String($Bytes)
        Assert-MriePublicationDeadline
        return $value
    }

    function Invoke-MrieRegexEscape {
        param([Parameter(Mandatory = $true)] [string] $Value)

        Assert-MriePublicationDeadline
        $escaped = [regex]::Escape($Value)
        Assert-MriePublicationDeadline
        return $escaped
    }

    function Invoke-MrieRegexMatch {
        param(
            [Parameter(Mandatory = $true)] [string] $Value,
            [Parameter(Mandatory = $true)] [string] $Pattern
        )

        Assert-MriePublicationDeadline
        $match = [regex]::Match(
            $Value,
            $Pattern,
            [System.Text.RegularExpressions.RegexOptions]::CultureInvariant
        )
        Assert-MriePublicationDeadline
        return $match
    }

    function ConvertTo-MrieListArray {
        param([Parameter(Mandatory = $true)] [object] $List)

        Assert-MriePublicationDeadline
        $array = $List.ToArray()
        Assert-MriePublicationDeadline
        return ,$array
    }

    function Join-MrieStringList {
        param([Parameter(Mandatory = $true)] [object] $List)

        $array = ConvertTo-MrieListArray -List $List
        Assert-MriePublicationDeadline
        $joined = [string]::Join(',', $array)
        Assert-MriePublicationDeadline
        return $joined
    }

    function Get-MriePlanValue {
        param(
            [Parameter(Mandatory = $true)] [string] $Name,
            [Parameter(Mandatory = $false)] [AllowNull()] $ExpectedType
        )

        Assert-MriePublicationDeadline
        $containsName = $Plan.Contains($Name)
        Assert-MriePublicationDeadline
        if (-not $containsName) {
            throw "MRIE_HELPER_PUBLICATION_PLAN_MEMBER_MISSING:$Name"
        }
        $value = $Plan[$Name]
        if ($null -ne $ExpectedType -and $null -ne $value -and -not $ExpectedType.IsInstanceOfType($value)) {
            throw "MRIE_HELPER_PUBLICATION_PLAN_MEMBER_TYPE_INVALID:$Name"
        }
        Assert-MriePublicationDeadline
        return $value
    }

    function Get-MrieFullPath {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $isRooted = [System.IO.Path]::IsPathRooted($Path)
        Assert-MriePublicationDeadline
        if ([string]::IsNullOrWhiteSpace($Path) -or -not $isRooted) {
            throw 'MRIE_HELPER_PUBLICATION_ABSOLUTE_PATH_REQUIRED'
        }
        Assert-MriePublicationDeadline
        $full = [System.IO.Path]::GetFullPath($Path)
        Assert-MriePublicationDeadline
        if (-not [string]::Equals($full, $Path, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw 'MRIE_HELPER_PUBLICATION_NONCANONICAL_PATH'
        }
        return $full
    }

    function Resolve-MrieFullPath {
        param([Parameter(Mandatory = $true)] [string] $Path)

        Assert-MriePublicationDeadline
        $full = [System.IO.Path]::GetFullPath($Path)
        Assert-MriePublicationDeadline
        return $full
    }

    function Test-MriePathUnderRoot {
        param(
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [string] $Root
        )

        Assert-MriePublicationDeadline
        $rootWithSeparator = $Root.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
        $underRoot = $Path.StartsWith($rootWithSeparator, [System.StringComparison]::OrdinalIgnoreCase)
        Assert-MriePublicationDeadline
        return $underRoot
    }

    function Assert-MrieNoReparseAncestors {
        param(
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [string] $Root,
            [Parameter(Mandatory = $true)] [bool] $LeafMustExist,
            [Parameter(Mandatory = $true)] [bool] $LeafMustBeDirectory
        )

        Assert-MriePublicationDeadline
        if (-not (Test-MriePathUnderRoot -Path $Path -Root $Root) -and
            -not [string]::Equals($Path, $Root, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw 'MRIE_HELPER_PUBLICATION_PATH_OUTSIDE_ROOT'
        }

        $rootAttributes = Get-MrieFileAttributes -Path $Root
        if (($rootAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            ($rootAttributes -band [System.IO.FileAttributes]::Directory) -eq 0) {
            throw 'MRIE_HELPER_PUBLICATION_PROJECT_ROOT_UNSAFE'
        }

        Assert-MriePublicationDeadline
        $relative = $Path.Substring($Root.TrimEnd([System.IO.Path]::DirectorySeparatorChar).Length).TrimStart([System.IO.Path]::DirectorySeparatorChar)
        $parts = $relative.Split([System.IO.Path]::DirectorySeparatorChar)
        Assert-MriePublicationDeadline
        $current = $Root
        for ($index = 0; $index -lt $parts.Length; $index += 1) {
            if ([string]::IsNullOrEmpty($parts[$index])) {
                throw 'MRIE_HELPER_PUBLICATION_EMPTY_PATH_COMPONENT'
            }
            $current = Join-MriePath -Parts @($current, $parts[$index])
            $isLeaf = $index -eq ($parts.Length - 1)
            $exists = (Test-MrieFileExists -Path $current) -or
                (Test-MrieDirectoryExists -Path $current)
            if (-not $exists) {
                if ($isLeaf -and -not $LeafMustExist) {
                    continue
                }
                throw 'MRIE_HELPER_PUBLICATION_PATH_COMPONENT_MISSING'
            }
            $attributes = Get-MrieFileAttributes -Path $current
            if (($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw 'MRIE_HELPER_PUBLICATION_REPARSE_PATH_REFUSED'
            }
            if (-not $isLeaf -and ($attributes -band [System.IO.FileAttributes]::Directory) -eq 0) {
                throw 'MRIE_HELPER_PUBLICATION_PARENT_NOT_DIRECTORY'
            }
            if ($isLeaf) {
                $isDirectory = ($attributes -band [System.IO.FileAttributes]::Directory) -ne 0
                if ($LeafMustBeDirectory -ne $isDirectory) {
                    throw 'MRIE_HELPER_PUBLICATION_LEAF_KIND_MISMATCH'
                }
            }
        }
        Assert-MriePublicationDeadline
    }

    function Get-MrieSha256HexFromBytes {
        param([Parameter(Mandatory = $true)] [byte[]] $Bytes)

        $sha = $null
        $shaPrimaryFailure = $false
        try {
            Assert-MriePublicationDeadline
            $sha = [System.Security.Cryptography.SHA256]::Create()
            Assert-MriePublicationDeadline
            $digest = $sha.ComputeHash($Bytes)
            Assert-MriePublicationDeadline
            $hex = ([System.BitConverter]::ToString($digest)).Replace('-', '')
            Assert-MriePublicationDeadline
            return $hex
        }
        catch {
            $shaPrimaryFailure = $true
            throw
        }
        finally {
            if ($null -ne $sha) {
                Close-MrieDisposable -Disposable $sha -PreservePrimary:$shaPrimaryFailure
            }
        }
    }

    function Read-MrieBoundedStreamBytes {
        param(
            [Parameter(Mandatory = $true)] [System.IO.FileStream] $Stream,
            [Parameter(Mandatory = $true)] [long] $MaximumBytes
        )

        $streamLength = Get-MrieStreamLength -Stream $Stream
        if ($streamLength -le 0 -or $streamLength -gt $MaximumBytes) {
            throw 'MRIE_HELPER_PUBLICATION_STREAM_SIZE_REFUSED'
        }
        if ($streamLength -gt [int]::MaxValue) {
            throw 'MRIE_HELPER_PUBLICATION_STREAM_TOO_LARGE_FOR_MEMORY'
        }
        Assert-MriePublicationDeadline
        $bytes = [byte[]]::new([int] $streamLength)
        Assert-MriePublicationDeadline
        Set-MrieStreamPosition -Stream $Stream -Position 0L
        $offset = 0
        while ($offset -lt $bytes.Length) {
            $count = Read-MrieStreamChunk `
                -Stream $Stream `
                -Buffer $bytes `
                -Offset $offset `
                -Count ([Math]::Min(65536, $bytes.Length - $offset))
            if ($count -le 0) {
                throw 'MRIE_HELPER_PUBLICATION_STREAM_TRUNCATED'
            }
            $offset += $count
        }
        if ((Read-MrieStreamByte -Stream $Stream) -ne -1) {
            throw 'MRIE_HELPER_PUBLICATION_STREAM_EXCESS_DATA'
        }
        Set-MrieStreamPosition -Stream $Stream -Position 0L
        Assert-MriePublicationDeadline
        return ,$bytes
    }

    function Open-MrieRetainedReadLease {
        param(
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [string] $Root,
            [Parameter(Mandatory = $true)] [long] $ExpectedByteCount,
            [Parameter(Mandatory = $true)] [string] $ExpectedSha256,
            [Parameter(Mandatory = $true)] [long] $MaximumBytes
        )

        if ($ExpectedByteCount -le 0 -or $ExpectedByteCount -gt $MaximumBytes -or
            $ExpectedSha256 -cnotmatch '^[0-9A-F]{64}$') {
            throw 'MRIE_HELPER_PUBLICATION_BOUND_IDENTITY_INVALID'
        }
        Assert-MrieNoReparseAncestors -Path $Path -Root $Root -LeafMustExist $true -LeafMustBeDirectory $false
        $stream = Open-MrieFileStream `
            -Path $Path `
            -Mode ([System.IO.FileMode]::Open) `
            -Access ([System.IO.FileAccess]::Read) `
            -Share ([System.IO.FileShare]::Read) `
            -Options ([System.IO.FileOptions]::SequentialScan)
        try {
            Assert-MrieNoReparseAncestors -Path $Path -Root $Root -LeafMustExist $true -LeafMustBeDirectory $false
            $openedPath = Get-MrieFullPath -Path $stream.Name
            if (-not [string]::Equals($openedPath, $Path, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw 'MRIE_HELPER_PUBLICATION_RETAINED_HANDLE_PATH_MISMATCH'
            }
            $bytes = Read-MrieBoundedStreamBytes -Stream $stream -MaximumBytes $MaximumBytes
            if ($bytes.LongLength -ne $ExpectedByteCount -or
                -not [string]::Equals((Get-MrieSha256HexFromBytes -Bytes $bytes), $ExpectedSha256, [System.StringComparison]::Ordinal)) {
                throw 'MRIE_HELPER_PUBLICATION_BOUND_IDENTITY_MISMATCH'
            }
            return [ordered]@{ stream = $stream; bytes = $bytes }
        }
        catch {
            Close-MrieDisposable -Disposable $stream -PreservePrimary
            throw
        }
    }

    function Assert-MrieRetainedReadLeaseIdentity {
        param(
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $Lease,
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [string] $Root,
            [Parameter(Mandatory = $true)] [long] $ExpectedByteCount,
            [Parameter(Mandatory = $true)] [string] $Label
        )

        Assert-MriePublicationDeadline
        if (-not $Lease.Contains('stream') -or
            $Lease.stream -isnot [System.IO.FileStream]) {
            throw "MRIE_HELPER_PUBLICATION_RETAINED_LEASE_STREAM_REFUSED:$Label"
        }
        $stream = [System.IO.FileStream] $Lease.stream
        Assert-MrieNoReparseAncestors `
            -Path $Path `
            -Root $Root `
            -LeafMustExist $true `
            -LeafMustBeDirectory $false
        $openedPath = Get-MrieFullPath -Path $stream.Name
        $attributes = Get-MrieFileAttributes -Path $Path
        $streamLength = Get-MrieStreamLength -Stream $stream
        if (-not [string]::Equals(
                $openedPath,
                $Path,
                [System.StringComparison]::OrdinalIgnoreCase
            ) -or
            ($attributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
            ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            $streamLength -ne $ExpectedByteCount) {
            throw "MRIE_HELPER_PUBLICATION_RETAINED_LEASE_IDENTITY_REFUSED:$Label"
        }
        Assert-MriePublicationDeadline
    }

    function ConvertFrom-MrieCanonicalEnvelope {
        param([Parameter(Mandatory = $true)] [byte[]] $EnvelopeBytes)

        Assert-MriePublicationDeadline
        if ($EnvelopeBytes.LongLength -le 0 -or $EnvelopeBytes.LongLength -gt 1048576) {
            throw 'MRIE_HELPER_PUBLICATION_ENVELOPE_SIZE_REFUSED'
        }
        if ($EnvelopeBytes.Length -ge 3 -and $EnvelopeBytes[0] -eq 0xEF -and
            $EnvelopeBytes[1] -eq 0xBB -and $EnvelopeBytes[2] -eq 0xBF) {
            throw 'MRIE_HELPER_PUBLICATION_ENVELOPE_BOM_REFUSED'
        }
        if ($EnvelopeBytes[$EnvelopeBytes.Length - 1] -ne 0x0A -or
            ($EnvelopeBytes.Length -ge 2 -and $EnvelopeBytes[$EnvelopeBytes.Length - 2] -eq 0x0D)) {
            throw 'MRIE_HELPER_PUBLICATION_ENVELOPE_EXACT_LF_REQUIRED'
        }

        try {
            $text = ConvertFrom-MrieUtf8Bytes -Bytes $EnvelopeBytes
        }
        catch {
            throw 'MRIE_HELPER_PUBLICATION_ENVELOPE_UTF8_REFUSED'
        }

        $schema = 'mrie.phase3d.native_metadata_helper_project_source.v1'
        $names = @(
            'phase3d_cpython_native_metadata_helper.cs',
            'phase3d_cpython_native_metadata_helper.dll',
            'phase3d_cpython_native_metadata_helper_build_provenance.json'
        )
        $pattern = '\A\{"schema":"' + (Invoke-MrieRegexEscape -Value $schema) + '","records":\['
        for ($index = 0; $index -lt $names.Length; $index += 1) {
            if ($index -gt 0) {
                $pattern += ','
            }
            $pattern += '\{"name":"' + (Invoke-MrieRegexEscape -Value $names[$index]) +
                '","byte_count":(0|[1-9][0-9]*),"sha256":"([0-9A-F]{64})",' +
                '"base64":"([A-Za-z0-9+/]*={0,2})"\}'
        }
        $pattern += '\]\}\n\z'
        $match = Invoke-MrieRegexMatch -Value $text -Pattern $pattern
        if (-not $match.Success -or $match.Length -ne $text.Length -or $match.Groups.Count -ne 10) {
            throw 'MRIE_HELPER_PUBLICATION_ENVELOPE_NOT_CANONICAL'
        }

        $maximums = @(131072L, 262144L, 131072L)
        $records = [System.Collections.Generic.List[object]]::new()
        $aggregate = 0L
        for ($index = 0; $index -lt 3; $index += 1) {
            Assert-MriePublicationDeadline
            $groupOffset = 1 + ($index * 3)
            $countText = $match.Groups[$groupOffset].Value
            $declaredCount = 0L
            Assert-MriePublicationDeadline
            $parsedCount = [long]::TryParse(
                    $countText,
                    [System.Globalization.NumberStyles]::None,
                    [System.Globalization.CultureInfo]::InvariantCulture,
                    [ref] $declaredCount
                )
            Assert-MriePublicationDeadline
            if (-not $parsedCount) {
                throw 'MRIE_HELPER_PUBLICATION_BYTE_COUNT_INVALID'
            }
            if ($declaredCount -le 0 -or $declaredCount -gt $maximums[$index]) {
                throw 'MRIE_HELPER_PUBLICATION_PAYLOAD_SIZE_REFUSED'
            }
            $declaredHash = $match.Groups[$groupOffset + 1].Value
            $base64 = $match.Groups[$groupOffset + 2].Value
            try {
                $decoded = ConvertFrom-MrieBase64 -Value $base64
            }
            catch {
                throw 'MRIE_HELPER_PUBLICATION_BASE64_REFUSED'
            }
            $canonicalBase64 = ConvertTo-MrieBase64 -Bytes $decoded
            if (-not [string]::Equals($canonicalBase64, $base64, [System.StringComparison]::Ordinal) -or
                $decoded.LongLength -ne $declaredCount -or
                -not [string]::Equals((Get-MrieSha256HexFromBytes -Bytes $decoded), $declaredHash, [System.StringComparison]::Ordinal)) {
                throw 'MRIE_HELPER_PUBLICATION_PAYLOAD_IDENTITY_MISMATCH'
            }
            $aggregate += $decoded.LongLength
            if ($aggregate -gt 524288L) {
                throw 'MRIE_HELPER_PUBLICATION_AGGREGATE_SIZE_REFUSED'
            }
            $records.Add([ordered]@{
                    name       = $names[$index]
                    byte_count = $decoded.LongLength
                    sha256     = $declaredHash
                    bytes      = $decoded
                })
            Assert-MriePublicationDeadline
        }
        Assert-MriePublicationDeadline
        $recordArray = ConvertTo-MrieListArray -List $records
        return $recordArray
    }

    function ConvertTo-MrieJsonString {
        param([Parameter(Mandatory = $true)] [AllowEmptyString()] [string] $Value)

        Assert-MriePublicationDeadline
        $builder = [System.Text.StringBuilder]::new()
        Assert-MriePublicationDeadline
        [void] $builder.Append('"')
        $characterIndex = 0
        Assert-MriePublicationDeadline
        $characters = $Value.ToCharArray()
        Assert-MriePublicationDeadline
        foreach ($character in $characters) {
            if (($characterIndex % 4096) -eq 0) {
                Assert-MriePublicationDeadline
            }
            $characterIndex += 1
            $number = [int] $character
            if ($number -eq 8) { [void] $builder.Append('\b') }
            elseif ($number -eq 9) { [void] $builder.Append('\t') }
            elseif ($number -eq 10) { [void] $builder.Append('\n') }
            elseif ($number -eq 12) { [void] $builder.Append('\f') }
            elseif ($number -eq 13) { [void] $builder.Append('\r') }
            elseif ($number -eq 34) { [void] $builder.Append('\"') }
            elseif ($number -eq 92) { [void] $builder.Append('\\') }
            elseif ($number -ge 0xD800 -and $number -le 0xDFFF) {
                throw 'MRIE_HELPER_PUBLICATION_JSON_SURROGATE_REFUSED'
            }
            elseif ($number -lt 0x20 -or $number -gt 0x7E) {
                [void] $builder.Append(('\u{0:x4}' -f $number))
            }
            else {
                [void] $builder.Append($character)
            }
        }
        [void] $builder.Append('"')
        Assert-MriePublicationDeadline
        $jsonString = $builder.ToString()
        Assert-MriePublicationDeadline
        return $jsonString
    }

    function ConvertTo-MrieJsonInteger {
        param([Parameter(Mandatory = $true)] [long] $Value)

        Assert-MriePublicationDeadline
        if ($Value -lt 0) {
            throw 'MRIE_HELPER_PUBLICATION_NEGATIVE_JSON_INTEGER_REFUSED'
        }
        Assert-MriePublicationDeadline
        $text = $Value.ToString([System.Globalization.CultureInfo]::InvariantCulture)
        Assert-MriePublicationDeadline
        return $text
    }

    function Test-MrieByteEquality {
        param(
            [Parameter(Mandatory = $true)] [byte[]] $Left,
            [Parameter(Mandatory = $true)] [byte[]] $Right
        )

        Assert-MriePublicationDeadline
        if ($Left.Length -ne $Right.Length) {
            Assert-MriePublicationDeadline
            return $false
        }
        for ($index = 0; $index -lt $Left.Length; $index += 1) {
            if (($index % 65536) -eq 0) {
                Assert-MriePublicationDeadline
            }
            if ($Left[$index] -ne $Right[$index]) {
                Assert-MriePublicationDeadline
                return $false
            }
        }
        Assert-MriePublicationDeadline
        return $true
    }

    function ConvertTo-MrieCanonicalJson {
        param(
            [Parameter(Mandatory = $false)] [AllowNull()] $Value,
            [int] $Depth = 0
        )

        Assert-MriePublicationDeadline
        if ($Depth -gt 32) {
            throw 'MRIE_HELPER_PUBLICATION_JSON_DEPTH_REFUSED'
        }
        if ($null -eq $Value) {
            Assert-MriePublicationDeadline
            return 'null'
        }
        if ($Value -is [string]) {
            $encodedString = ConvertTo-MrieJsonString -Value $Value
            Assert-MriePublicationDeadline
            return $encodedString
        }
        if ($Value -is [bool]) {
            if ($Value) {
                Assert-MriePublicationDeadline
                return 'true'
            }
            Assert-MriePublicationDeadline
            return 'false'
        }
        if (
            $Value -is [byte] -or $Value -is [sbyte] -or
            $Value -is [int16] -or $Value -is [uint16] -or
            $Value -is [int32] -or $Value -is [uint32] -or
            $Value -is [int64] -or $Value -is [uint64]
        ) {
            [decimal] $integer = $Value
            if ($integer -lt -9007199254740991L -or $integer -gt 9007199254740991L) {
                throw 'MRIE_HELPER_PUBLICATION_JSON_INTEGER_RANGE_REFUSED'
            }
            Assert-MriePublicationDeadline
            $encodedInteger = $integer.ToString('0', [System.Globalization.CultureInfo]::InvariantCulture)
            Assert-MriePublicationDeadline
            return $encodedInteger
        }
        if ($Value -is [System.Collections.IDictionary]) {
            $keys = [System.Collections.Generic.List[string]]::new()
            foreach ($key in $Value.Keys) {
                Assert-MriePublicationDeadline
                if ($key -isnot [string]) {
                    throw 'MRIE_HELPER_PUBLICATION_JSON_KEY_TYPE_REFUSED'
                }
                $keys.Add([string] $key)
                Assert-MriePublicationDeadline
            }
            Assert-MriePublicationDeadline
            $keys.Sort([System.StringComparer]::Ordinal)
            Assert-MriePublicationDeadline
            $members = [System.Collections.Generic.List[string]]::new()
            foreach ($key in $keys) {
                Assert-MriePublicationDeadline
                $members.Add(
                    (ConvertTo-MrieJsonString -Value $key) + ':' +
                    (ConvertTo-MrieCanonicalJson -Value $Value[$key] -Depth ($Depth + 1))
                )
                Assert-MriePublicationDeadline
            }
            $encodedObject = '{' + (Join-MrieStringList -List $members) + '}'
            Assert-MriePublicationDeadline
            return $encodedObject
        }
        if ($Value -is [System.Collections.IEnumerable]) {
            $items = [System.Collections.Generic.List[string]]::new()
            foreach ($item in $Value) {
                Assert-MriePublicationDeadline
                $items.Add((ConvertTo-MrieCanonicalJson -Value $item -Depth ($Depth + 1)))
                Assert-MriePublicationDeadline
            }
            $encodedArray = '[' + (Join-MrieStringList -List $items) + ']'
            Assert-MriePublicationDeadline
            return $encodedArray
        }
        throw 'MRIE_HELPER_PUBLICATION_JSON_VALUE_TYPE_REFUSED'
    }

    function ConvertFrom-MrieCanonicalRecord {
        param(
            [Parameter(Mandatory = $true)] [byte[]] $Bytes,
            [Parameter(Mandatory = $true)] [long] $MaximumBytes,
            [Parameter(Mandatory = $true)] [string] $Label
        )

        Assert-MriePublicationDeadline
        if ($Bytes.Length -lt 2 -or $Bytes.LongLength -gt $MaximumBytes -or
            $Bytes[$Bytes.Length - 1] -ne 0x0A) {
            throw "MRIE_HELPER_PUBLICATION_CANONICAL_RECORD_BOUND_REFUSED:$Label"
        }
        for ($byteIndex = 0; $byteIndex -lt $Bytes.Length - 1; $byteIndex += 1) {
            if (($byteIndex % 65536) -eq 0) {
                Assert-MriePublicationDeadline
            }
            if ($Bytes[$byteIndex] -lt 0x20 -or $Bytes[$byteIndex] -gt 0x7E) {
                throw "MRIE_HELPER_PUBLICATION_CANONICAL_RECORD_ASCII_REFUSED:$Label"
            }
        }

        $jsonBytes = $Bytes
        $jsonIndex = [int[]] @(0)
        $jsonEnd = $Bytes.Length - 1
        $jsonNodes = [long[]] @(0L)

        function Read-MrieCanonicalJsonString {
            if ($jsonIndex[0] -ge $jsonEnd -or $jsonBytes[$jsonIndex[0]] -ne 0x22) {
                throw "MRIE_HELPER_PUBLICATION_JSON_STRING_EXPECTED:$Label"
            }
            $jsonIndex[0] += 1
            $stringBuilder = [System.Text.StringBuilder]::new()
            Assert-MriePublicationDeadline
            while ($jsonIndex[0] -lt $jsonEnd) {
                if (($jsonIndex[0] % 65536) -eq 0) {
                    Assert-MriePublicationDeadline
                }
                $byte = $jsonBytes[$jsonIndex[0]]
                $jsonIndex[0] += 1
                if ($byte -eq 0x22) {
                    Assert-MriePublicationDeadline
                    $stringValue = $stringBuilder.ToString()
                    Assert-MriePublicationDeadline
                    return $stringValue
                }
                if ($byte -eq 0x5C) {
                    if ($jsonIndex[0] -ge $jsonEnd) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_ESCAPE_TRUNCATED:$Label"
                    }
                    $escape = [char] $jsonBytes[$jsonIndex[0]]
                    $jsonIndex[0] += 1
                    if ($escape -ceq '"') { [void] $stringBuilder.Append('"') }
                    elseif ($escape -ceq '\') { [void] $stringBuilder.Append('\') }
                    elseif ($escape -ceq 'b') { [void] $stringBuilder.Append([char] 8) }
                    elseif ($escape -ceq 'f') { [void] $stringBuilder.Append([char] 12) }
                    elseif ($escape -ceq 'n') { [void] $stringBuilder.Append([char] 10) }
                    elseif ($escape -ceq 'r') { [void] $stringBuilder.Append([char] 13) }
                    elseif ($escape -ceq 't') { [void] $stringBuilder.Append([char] 9) }
                    elseif ($escape -ceq 'u') {
                        if ($jsonIndex[0] + 4 -gt $jsonEnd) {
                            throw "MRIE_HELPER_PUBLICATION_JSON_UNICODE_TRUNCATED:$Label"
                        }
                        $hex = ConvertFrom-MrieAsciiBytes `
                            -Bytes $jsonBytes `
                            -Offset $jsonIndex[0] `
                            -Count 4
                        if ($hex -cnotmatch '^[0-9a-f]{4}$') {
                            throw "MRIE_HELPER_PUBLICATION_JSON_UNICODE_NONCANONICAL:$Label"
                        }
                        Assert-MriePublicationDeadline
                        $code = [Convert]::ToInt32($hex, 16)
                        Assert-MriePublicationDeadline
                        if (($code -ge 0xD800 -and $code -le 0xDFFF) -or
                            ($code -ge 0x20 -and $code -le 0x7E)) {
                            throw "MRIE_HELPER_PUBLICATION_JSON_UNICODE_VALUE_REFUSED:$Label"
                        }
                        [void] $stringBuilder.Append([char] $code)
                        $jsonIndex[0] += 4
                    }
                    else {
                        throw "MRIE_HELPER_PUBLICATION_JSON_ESCAPE_REFUSED:$Label"
                    }
                    continue
                }
                if ($byte -lt 0x20 -or $byte -gt 0x7E) {
                    throw "MRIE_HELPER_PUBLICATION_JSON_STRING_BYTE_REFUSED:$Label"
                }
                [void] $stringBuilder.Append([char] $byte)
            }
            throw "MRIE_HELPER_PUBLICATION_JSON_STRING_TRUNCATED:$Label"
        }

        function Read-MrieCanonicalJsonValue {
            param([int] $Depth)

            $jsonNodes[0] += 1L
            if ($jsonNodes[0] -gt 131072L -or $Depth -gt 32 -or
                $jsonIndex[0] -ge $jsonEnd) {
                throw "MRIE_HELPER_PUBLICATION_JSON_VALUE_BOUND_REFUSED:$Label"
            }
            $byte = $jsonBytes[$jsonIndex[0]]
            if ($byte -eq 0x22) {
                return Read-MrieCanonicalJsonString
            }
            if ($byte -eq 0x7B) {
                $jsonIndex[0] += 1
                $object = [ordered] @{}
                $previous = $null
                if ($jsonIndex[0] -lt $jsonEnd -and $jsonBytes[$jsonIndex[0]] -eq 0x7D) {
                    $jsonIndex[0] += 1
                    return $object
                }
                while ($true) {
                    $key = Read-MrieCanonicalJsonString
                    if ($null -ne $previous -and
                        [System.StringComparer]::Ordinal.Compare($previous, $key) -ge 0) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_MEMBER_ORDER_REFUSED:$Label"
                    }
                    if ($jsonIndex[0] -ge $jsonEnd -or $jsonBytes[$jsonIndex[0]] -ne 0x3A) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_COLON_EXPECTED:$Label"
                    }
                    $jsonIndex[0] += 1
                    Assert-MriePublicationDeadline
                    $object.Add($key, (Read-MrieCanonicalJsonValue -Depth ($Depth + 1)))
                    Assert-MriePublicationDeadline
                    $previous = $key
                    if ($jsonIndex[0] -ge $jsonEnd) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_OBJECT_TRUNCATED:$Label"
                    }
                    $separator = $jsonBytes[$jsonIndex[0]]
                    $jsonIndex[0] += 1
                    if ($separator -eq 0x7D) { return $object }
                    if ($separator -ne 0x2C) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_OBJECT_SEPARATOR_REFUSED:$Label"
                    }
                }
            }
            if ($byte -eq 0x5B) {
                $jsonIndex[0] += 1
                $array = [System.Collections.ArrayList]::new()
                if ($jsonIndex[0] -lt $jsonEnd -and $jsonBytes[$jsonIndex[0]] -eq 0x5D) {
                    $jsonIndex[0] += 1
                    $emptyArray = ConvertTo-MrieListArray -List $array
                    return ,$emptyArray
                }
                while ($true) {
                    Assert-MriePublicationDeadline
                    [void] $array.Add((Read-MrieCanonicalJsonValue -Depth ($Depth + 1)))
                    Assert-MriePublicationDeadline
                    if ($jsonIndex[0] -ge $jsonEnd) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_ARRAY_TRUNCATED:$Label"
                    }
                    $separator = $jsonBytes[$jsonIndex[0]]
                    $jsonIndex[0] += 1
                    if ($separator -eq 0x5D) {
                        $completedArray = ConvertTo-MrieListArray -List $array
                        return ,$completedArray
                    }
                    if ($separator -ne 0x2C) {
                        throw "MRIE_HELPER_PUBLICATION_JSON_ARRAY_SEPARATOR_REFUSED:$Label"
                    }
                }
            }
            foreach ($literal in @(
                    [ordered] @{ text = 'false'; value = $false },
                    [ordered] @{ text = 'null'; value = $null },
                    [ordered] @{ text = 'true'; value = $true }
                )) {
                $literalBytes = ConvertTo-MrieAsciiBytes -Value ([string] $literal.text)
                if ($jsonIndex[0] + $literalBytes.Length -le $jsonEnd) {
                    $matches = $true
                    for ($offset = 0; $offset -lt $literalBytes.Length; $offset += 1) {
                        if ($jsonBytes[$jsonIndex[0] + $offset] -ne $literalBytes[$offset]) {
                            $matches = $false
                            break
                        }
                    }
                    if ($matches) {
                        $jsonIndex[0] += $literalBytes.Length
                        return $literal.value
                    }
                }
            }
            $start = $jsonIndex[0]
            if ($jsonBytes[$jsonIndex[0]] -eq 0x2D) {
                $jsonIndex[0] += 1
            }
            if ($jsonIndex[0] -ge $jsonEnd) {
                throw "MRIE_HELPER_PUBLICATION_JSON_INTEGER_TRUNCATED:$Label"
            }
            if ($jsonBytes[$jsonIndex[0]] -eq 0x30) {
                $jsonIndex[0] += 1
                if ($start + 1 -ne $jsonIndex[0]) {
                    throw "MRIE_HELPER_PUBLICATION_JSON_NEGATIVE_ZERO_REFUSED:$Label"
                }
            }
            elseif ($jsonBytes[$jsonIndex[0]] -ge 0x31 -and
                $jsonBytes[$jsonIndex[0]] -le 0x39) {
                while ($jsonIndex[0] -lt $jsonEnd -and
                    $jsonBytes[$jsonIndex[0]] -ge 0x30 -and
                    $jsonBytes[$jsonIndex[0]] -le 0x39) {
                    $jsonIndex[0] += 1
                }
            }
            else {
                throw "MRIE_HELPER_PUBLICATION_JSON_INTEGER_EXPECTED:$Label"
            }
            $token = ConvertFrom-MrieAsciiBytes `
                -Bytes $jsonBytes `
                -Offset $start `
                -Count ($jsonIndex[0] - $start)
            [long] $integer = 0L
            Assert-MriePublicationDeadline
            $integerParsed = [long]::TryParse(
                    $token,
                    [System.Globalization.NumberStyles]::AllowLeadingSign,
                    [System.Globalization.CultureInfo]::InvariantCulture,
                    [ref] $integer
                )
            Assert-MriePublicationDeadline
            if (-not $integerParsed -or $integer -lt -9007199254740991L -or
                $integer -gt 9007199254740991L) {
                throw "MRIE_HELPER_PUBLICATION_JSON_INTEGER_RANGE_REFUSED:$Label"
            }
            return $integer
        }

        Assert-MriePublicationDeadline
        $value = Read-MrieCanonicalJsonValue -Depth 0
        Assert-MriePublicationDeadline
        if ($jsonIndex[0] -ne $jsonEnd) {
            throw "MRIE_HELPER_PUBLICATION_JSON_EXCESS_DATA_REFUSED:$Label"
        }
        Assert-MriePublicationDeadline
        $canonicalText = (ConvertTo-MrieCanonicalJson -Value $value) + [char] 10
        Assert-MriePublicationDeadline
        $canonicalBytes = ConvertTo-MrieUtf8Bytes -Value $canonicalText
        if (-not (Test-MrieByteEquality -Left $Bytes -Right $canonicalBytes)) {
            throw "MRIE_HELPER_PUBLICATION_JSON_REENCODE_MISMATCH:$Label"
        }
        Assert-MriePublicationDeadline
        return $value
    }

    function Assert-MrieExactObjectKeys {
        param(
            [Parameter(Mandatory = $true)] $Value,
            [Parameter(Mandatory = $true)] [string[]] $Expected,
            [Parameter(Mandatory = $true)] [string] $Label
        )

        Assert-MriePublicationDeadline
        if ($Value -isnot [System.Collections.IDictionary]) {
            throw "MRIE_HELPER_PUBLICATION_OBJECT_REQUIRED:$Label"
        }
        Assert-MriePublicationDeadline
        $actual = @($Value.Keys | ForEach-Object { [string] $_ })
        Assert-MriePublicationDeadline
        if ($actual.Count -ne $Expected.Count) {
            throw "MRIE_HELPER_PUBLICATION_OBJECT_SHAPE_REFUSED:$Label"
        }
        for ($index = 0; $index -lt $Expected.Count; $index += 1) {
            Assert-MriePublicationDeadline
            if ($actual[$index] -cne $Expected[$index]) {
                throw "MRIE_HELPER_PUBLICATION_OBJECT_ORDER_REFUSED:$Label"
            }
            Assert-MriePublicationDeadline
        }
        Assert-MriePublicationDeadline
    }

    function Assert-MrieExactPayloadIdentityArray {
        param(
            [Parameter(Mandatory = $true)] $Value,
            [Parameter(Mandatory = $true)] [object[]] $Expected,
            [Parameter(Mandatory = $true)] [string] $Label
        )

        Assert-MriePublicationDeadline
        if ($Value -isnot [System.Array] -or $Value.Count -ne 3) {
            throw "MRIE_HELPER_PUBLICATION_PAYLOAD_ARRAY_REFUSED:$Label"
        }
        for ($index = 0; $index -lt 3; $index += 1) {
            Assert-MriePublicationDeadline
            $identity = $Value[$index]
            Assert-MrieExactObjectKeys -Value $identity -Expected @(
                'byte_count', 'name', 'sha256'
            ) -Label "$Label[$index]"
            if ($identity.byte_count -isnot [long] -or
                [long] $identity.byte_count -ne [long] $Expected[$index].byte_count -or
                [string] $identity.name -cne [string] $Expected[$index].name -or
                [string] $identity.sha256 -cne [string] $Expected[$index].sha256) {
                throw "MRIE_HELPER_PUBLICATION_PAYLOAD_IDENTITY_MISMATCH:$Label[$index]"
            }
            Assert-MriePublicationDeadline
        }
        Assert-MriePublicationDeadline
    }

    function Test-MrieExactSha256 {
        param([AllowNull()] $Value)

        Assert-MriePublicationDeadline
        $matches = $Value -is [string] -and [string] $Value -cmatch '^[0-9A-F]{64}$'
        Assert-MriePublicationDeadline
        return $matches
    }

    function Assert-MriePublishedIdentity {
        param(
            [Parameter(Mandatory = $true)] $Value,
            [Parameter(Mandatory = $true)] [string] $Label,
            [Parameter(Mandatory = $true)] [string] $ExpectedStatus
        )

        Assert-MriePublicationDeadline
        Assert-MrieExactObjectKeys -Value $Value -Expected @(
            'bytes', 'path', 'sha256', 'status'
        ) -Label $Label
        if ($Value.bytes -isnot [long] -or [long] $Value.bytes -le 0L -or
            $Value.path -isnot [string] -or [string]::IsNullOrEmpty([string] $Value.path) -or
            -not (Test-MrieExactSha256 -Value $Value.sha256) -or
            $Value.status -cne $ExpectedStatus) {
            throw "MRIE_HELPER_PUBLICATION_PUBLISHED_IDENTITY_REFUSED:$Label"
        }
        Assert-MriePublicationDeadline
        return $Value
    }

    function Assert-MrieAcceptedVerificationRecord {
        param(
            [Parameter(Mandatory = $true)] $Record,
            [Parameter(Mandatory = $true)] [object[]] $PayloadIdentities,
            [Parameter(Mandatory = $true)] [string] $SourcePath,
            [Parameter(Mandatory = $true)] [long] $SourceByteCount,
            [Parameter(Mandatory = $true)] [string] $SourceSha256
        )

        Assert-MriePublicationDeadline
        Assert-MrieExactObjectKeys -Value $Record -Expected @(
            'action_id', 'assurance_disclosures', 'attempt_count', 'contract_sha256',
            'expected_refusal', 'mode', 'payload_identities', 'rule98_summary', 'schema',
            'source_envelope_byte_count', 'source_envelope_path', 'source_envelope_sha256',
            'status'
        ) -Label 'accepted verification result'
        if ($Record.schema -cne 'mrie.phase3d.native_metadata_helper_raw_verification_result.v1' -or
            $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
            $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
            $Record.expected_refusal -ne $false -or
            $Record.action_id -isnot [string] -or [string] $Record.action_id -cnotmatch '^[0-9a-f]{32}$' -or
            $Record.attempt_count -isnot [long] -or [long] $Record.attempt_count -lt 1L -or
            [long] $Record.attempt_count -gt 999999L -or
            -not (Test-MrieExactSha256 -Value $Record.contract_sha256) -or
            $Record.source_envelope_path -cne $SourcePath -or
            $Record.source_envelope_byte_count -isnot [long] -or
            [long] $Record.source_envelope_byte_count -ne $SourceByteCount -or
            $Record.source_envelope_sha256 -cne $SourceSha256 -or
            $Record.assurance_disclosures -isnot [System.Collections.IDictionary] -or
            $Record.rule98_summary -isnot [System.Collections.IDictionary]) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_VERIFICATION_BINDING_REFUSED'
        }
        Assert-MrieExactPayloadIdentityArray `
            -Value $Record.payload_identities `
            -Expected $PayloadIdentities `
            -Label 'accepted verification payload_identities'
        Assert-MriePublicationDeadline
    }

    function Assert-MrieAcceptedEntryTerminalRecord {
        param(
            [Parameter(Mandatory = $true)] $Record,
            [Parameter(Mandatory = $true)] $VerificationRecord,
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $VerificationIdentity,
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $EntryIdentity,
            [Parameter(Mandatory = $true)] [object[]] $PayloadIdentities
        )

        Assert-MriePublicationDeadline
        Assert-MrieExactObjectKeys -Value $Record -Expected @(
            'action_id', 'attempt_count', 'candidate_disposition', 'completed_at_utc',
            'disclosures', 'elapsed_milliseconds', 'entry_clock_acceptance',
            'entry_clock_marker', 'entrypoint_sha256', 'executor_result',
            'executor_source_identities', 'mode', 'plan_sha256', 'schema_version',
            'status', 'terminal_commit', 'transport_source_sha256', 'work_deadline_seconds'
        ) -Label 'accepted entry terminal'
        if ($Record.schema_version -cne 'mrie.phase3d.native_metadata_helper_source_entry_terminal.v1' -or
            $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
            $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
            $Record.action_id -cne [string] $VerificationRecord.action_id -or
            $Record.attempt_count -isnot [long] -or
            [long] $Record.attempt_count -ne [long] $VerificationRecord.attempt_count -or
            $Record.candidate_disposition -cne 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED' -or
            $Record.completed_at_utc -isnot [string] -or [string]::IsNullOrEmpty([string] $Record.completed_at_utc) -or
            $Record.disclosures -isnot [System.Collections.IDictionary] -or
            $Record.elapsed_milliseconds -isnot [long] -or [long] $Record.elapsed_milliseconds -lt 0L -or
            [long] $Record.elapsed_milliseconds -gt 2100000L -or
            $Record.work_deadline_seconds -isnot [long] -or [long] $Record.work_deadline_seconds -ne 1800L -or
            -not (Test-MrieExactSha256 -Value $Record.entrypoint_sha256) -or
            -not (Test-MrieExactSha256 -Value $Record.plan_sha256) -or
            -not (Test-MrieExactSha256 -Value $Record.transport_source_sha256)) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_TERMINAL_BINDING_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.executor_result -Expected @(
            'expected_refusal', 'payload_identities', 'result_byte_count', 'result_path',
            'result_sha256', 'status'
        ) -Label 'accepted entry executor_result'
        if ($Record.executor_result.expected_refusal -ne $false -or
            $Record.executor_result.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
            $Record.executor_result.result_byte_count -isnot [long] -or
            [long] $Record.executor_result.result_byte_count -ne [long] $VerificationIdentity.byte_count -or
            $Record.executor_result.result_path -cne [string] $VerificationIdentity.path -or
            $Record.executor_result.result_sha256 -cne [string] $VerificationIdentity.sha256) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_EXECUTOR_RESULT_REFUSED'
        }
        Assert-MrieExactPayloadIdentityArray `
            -Value $Record.executor_result.payload_identities `
            -Expected $PayloadIdentities `
            -Label 'accepted entry executor payload_identities'

        if ($Record.executor_source_identities -isnot [System.Array] -or
            $Record.executor_source_identities.Count -ne 1) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_EXECUTOR_SOURCES_REFUSED'
        }
        $executorSource = $Record.executor_source_identities[0]
        Assert-MrieExactObjectKeys -Value $executorSource -Expected @(
            'byte_count', 'path', 'role', 'sha256'
        ) -Label 'accepted entry verifier source'
        if ($executorSource.byte_count -isnot [long] -or [long] $executorSource.byte_count -le 0L -or
            $executorSource.path -isnot [string] -or [string]::IsNullOrEmpty([string] $executorSource.path) -or
            $executorSource.role -cne 'raw verifier' -or
            -not (Test-MrieExactSha256 -Value $executorSource.sha256)) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_EXECUTOR_SOURCE_REFUSED'
        }

        $entryClockMarker = Assert-MriePublishedIdentity `
            -Value $Record.entry_clock_marker `
            -Label 'accepted entry clock marker' `
            -ExpectedStatus 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMICALLY_PUBLISHED'
        $entryClockAcceptance = Assert-MriePublishedIdentity `
            -Value $Record.entry_clock_acceptance `
            -Label 'accepted entry clock acceptance' `
            -ExpectedStatus 'ENTRY_CLOCK_ACCEPTANCE_EXACTLY_VALIDATED'

        Assert-MrieExactObjectKeys -Value $Record.terminal_commit -Expected @(
            'commit_semantics', 'final_path', 'pending_path',
            'synchronous_operation_preemption', 'terminal_commit_is_final_linearization'
        ) -Label 'accepted entry terminal commit'
        if ($Record.terminal_commit.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
            $Record.terminal_commit.final_path -cne [string] $EntryIdentity.path -or
            $Record.terminal_commit.pending_path -cne ([string] $EntryIdentity.path + '.pending') -or
            $Record.terminal_commit.synchronous_operation_preemption -ne $false -or
            $Record.terminal_commit.terminal_commit_is_final_linearization -ne $false) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_COMMIT_REFUSED'
        }
        Assert-MriePublicationDeadline
        return [ordered]@{
            acceptance = $entryClockAcceptance
            marker     = $entryClockMarker
        }
    }

    function Assert-MrieAcceptedTransportTerminalRecord {
        param(
            [Parameter(Mandatory = $true)] $Record,
            [Parameter(Mandatory = $true)] $EntryRecord,
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $EntryIdentity,
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $TransportIdentity,
            [Parameter(Mandatory = $true)] [System.Collections.IDictionary] $EntryClocks
        )

        Assert-MriePublicationDeadline
        Assert-MrieExactObjectKeys -Value $Record -Expected @(
            'action_id', 'assurance', 'attempt_count', 'candidate_disposition', 'capture',
            'completed_at_utc', 'deadlines', 'disclosures', 'entry_clock_acceptance',
            'entry_clock_consumption_exact', 'entry_clock_error', 'entry_clock_marker',
            'entry_terminal_error', 'entry_terminal_identity', 'entrypoint_final_read_error',
            'entrypoint_sha256_after', 'entrypoint_sha256_before', 'host', 'mode',
            'plan_final_read_error', 'plan_sha256_after', 'plan_sha256_before', 'schema_version',
            'status', 'transport_source_final_read_error', 'transport_source_sha256_after',
            'transport_source_sha256_before', 'transport_terminal_commit'
        ) -Label 'accepted transport terminal'
        if ($Record.schema_version -cne 'mrie.phase3d.native_metadata_helper_source_transport_terminal.v1' -or
            $Record.status -cne 'SOURCE_ENVELOPE_HELPER_INPUT_CANDIDATE' -or
            $Record.mode -cne 'RAW_STATIC_VERIFICATION' -or
            $Record.action_id -cne [string] $EntryRecord.action_id -or
            $Record.attempt_count -isnot [long] -or
            [long] $Record.attempt_count -ne [long] $EntryRecord.attempt_count -or
            $Record.candidate_disposition -cne 'NATIVE_METADATA_HELPER_SOURCE_TOOLCHAIN_CANDIDATE / REDUCED_ASSURANCE / SELF_REPORTED_BOOTSTRAP_EVIDENCE / NOT_INDEPENDENT_ATTESTATION / NOT_ACCEPTED' -or
            $Record.completed_at_utc -isnot [string] -or [string]::IsNullOrEmpty([string] $Record.completed_at_utc) -or
            $Record.entry_clock_error -ne $null -or
            $Record.entry_terminal_error -ne $null -or
            $Record.entrypoint_final_read_error -ne $null -or
            $Record.plan_final_read_error -ne $null -or
            $Record.transport_source_final_read_error -ne $null -or
            $Record.entry_clock_consumption_exact -ne $true -or
            $Record.entrypoint_sha256_before -cne [string] $EntryRecord.entrypoint_sha256 -or
            $Record.entrypoint_sha256_after -cne [string] $EntryRecord.entrypoint_sha256 -or
            $Record.plan_sha256_before -cne [string] $EntryRecord.plan_sha256 -or
            $Record.plan_sha256_after -cne [string] $EntryRecord.plan_sha256 -or
            $Record.transport_source_sha256_before -cne [string] $EntryRecord.transport_source_sha256 -or
            $Record.transport_source_sha256_after -cne [string] $EntryRecord.transport_source_sha256 -or
            $Record.assurance -isnot [System.Collections.IDictionary] -or
            $Record.disclosures -isnot [System.Collections.IDictionary]) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_BINDING_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.entry_terminal_identity -Expected @(
            'byte_count', 'path', 'sha256'
        ) -Label 'accepted transport entry terminal identity'
        if ($Record.entry_terminal_identity.byte_count -isnot [long] -or
            [long] $Record.entry_terminal_identity.byte_count -ne [long] $EntryIdentity.byte_count -or
            $Record.entry_terminal_identity.path -cne [string] $EntryIdentity.path -or
            $Record.entry_terminal_identity.sha256 -cne [string] $EntryIdentity.sha256) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_ENTRY_IDENTITY_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.host -Expected @(
            'absolute_path', 'exit_code', 'observed_termination', 'signal', 'spawn_error',
            'termination_requested'
        ) -Label 'accepted transport host'
        if ($Record.host.absolute_path -cne 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -or
            $Record.host.exit_code -isnot [long] -or [long] $Record.host.exit_code -ne 0L -or
            $Record.host.observed_termination -ne $true -or
            $Record.host.signal -ne $null -or $Record.host.spawn_error -ne $null -or
            $Record.host.termination_requested -ne $false) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_HOST_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.capture -Expected @(
            'capture_error', 'stderr_byte_count', 'stderr_final_read_error', 'stderr_overflow',
            'stderr_sha256', 'stdout_byte_count', 'stdout_final_read_error', 'stdout_overflow',
            'stdout_sha256'
        ) -Label 'accepted transport capture'
        if ($Record.capture.capture_error -ne $null -or
            $Record.capture.stderr_final_read_error -ne $null -or
            $Record.capture.stdout_final_read_error -ne $null -or
            $Record.capture.stderr_overflow -ne $false -or
            $Record.capture.stdout_overflow -ne $false -or
            $Record.capture.stderr_byte_count -isnot [long] -or
            [long] $Record.capture.stderr_byte_count -lt 0L -or
            [long] $Record.capture.stderr_byte_count -gt 1048576L -or
            $Record.capture.stdout_byte_count -isnot [long] -or
            [long] $Record.capture.stdout_byte_count -lt 0L -or
            [long] $Record.capture.stdout_byte_count -gt 1048576L -or
            -not (Test-MrieExactSha256 -Value $Record.capture.stderr_sha256) -or
            -not (Test-MrieExactSha256 -Value $Record.capture.stdout_sha256)) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_CAPTURE_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.deadlines -Expected @(
            'entry_clock_acceptance_seconds', 'entry_clock_marker_seconds',
            'finalization_reserve_seconds', 'outer_hard_expired_at_terminal',
            'outer_hard_seconds', 'prespawn_seconds', 'termination_observation_seconds',
            'work_seconds'
        ) -Label 'accepted transport deadlines'
        if ($Record.deadlines.entry_clock_acceptance_seconds -isnot [long] -or
            [long] $Record.deadlines.entry_clock_acceptance_seconds -ne 30L -or
            $Record.deadlines.entry_clock_marker_seconds -isnot [long] -or
            [long] $Record.deadlines.entry_clock_marker_seconds -ne 30L -or
            $Record.deadlines.finalization_reserve_seconds -isnot [long] -or
            [long] $Record.deadlines.finalization_reserve_seconds -ne 300L -or
            $Record.deadlines.outer_hard_expired_at_terminal -ne $false -or
            $Record.deadlines.outer_hard_seconds -isnot [long] -or
            [long] $Record.deadlines.outer_hard_seconds -ne 2400L -or
            $Record.deadlines.prespawn_seconds -isnot [long] -or
            [long] $Record.deadlines.prespawn_seconds -ne 300L -or
            $Record.deadlines.termination_observation_seconds -isnot [long] -or
            [long] $Record.deadlines.termination_observation_seconds -ne 30L -or
            $Record.deadlines.work_seconds -isnot [long] -or
            [long] $Record.deadlines.work_seconds -ne 1800L) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_DEADLINES_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.entry_clock_marker -Expected @(
            'bytes', 'path', 'sha256'
        ) -Label 'accepted transport entry clock marker'
        Assert-MrieExactObjectKeys -Value $Record.entry_clock_acceptance -Expected @(
            'byte_count', 'path', 'sha256'
        ) -Label 'accepted transport entry clock acceptance'
        if ($Record.entry_clock_marker.bytes -isnot [long] -or
            [long] $Record.entry_clock_marker.bytes -ne [long] $EntryClocks.marker.bytes -or
            $Record.entry_clock_marker.path -cne [string] $EntryClocks.marker.path -or
            $Record.entry_clock_marker.sha256 -cne [string] $EntryClocks.marker.sha256 -or
            $Record.entry_clock_acceptance.byte_count -isnot [long] -or
            [long] $Record.entry_clock_acceptance.byte_count -ne [long] $EntryClocks.acceptance.bytes -or
            $Record.entry_clock_acceptance.path -cne [string] $EntryClocks.acceptance.path -or
            $Record.entry_clock_acceptance.sha256 -cne [string] $EntryClocks.acceptance.sha256) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_CLOCK_BINDING_REFUSED'
        }

        Assert-MrieExactObjectKeys -Value $Record.transport_terminal_commit -Expected @(
            'commit_semantics', 'final_path', 'pending_path',
            'synchronous_operation_preemption', 'terminal_commit_is_final_linearization'
        ) -Label 'accepted transport terminal commit'
        if ($Record.transport_terminal_commit.commit_semantics -cne 'STAGED_FLUSHED_EXACT_READBACK_THEN_ATOMIC_FINAL_PUBLICATION' -or
            $Record.transport_terminal_commit.final_path -cne [string] $TransportIdentity.path -or
            $Record.transport_terminal_commit.pending_path -cne ([string] $TransportIdentity.path + '.pending') -or
            $Record.transport_terminal_commit.synchronous_operation_preemption -ne $false -or
            $Record.transport_terminal_commit.terminal_commit_is_final_linearization -ne $true) {
            throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_TRANSPORT_COMMIT_REFUSED'
        }
        Assert-MriePublicationDeadline
    }

    function New-MrieCreateOnceOutput {
        param(
            [Parameter(Mandatory = $true)] [string] $Path,
            [Parameter(Mandatory = $true)] [byte[]] $Bytes,
            [Parameter(Mandatory = $true)] [string] $Root
        )

        Assert-MriePublicationDeadline
        $parentPath = Get-MrieParentPath -Path $Path
        Assert-MrieNoReparseAncestors -Path $parentPath -Root $Root -LeafMustExist $true -LeafMustBeDirectory $true
        if ((Test-MrieFileExists -Path $Path) -or (Test-MrieDirectoryExists -Path $Path)) {
            throw 'MRIE_HELPER_PUBLICATION_DESTINATION_ALREADY_EXISTS'
        }
        $stream = Open-MrieFileStream `
            -Path $Path `
            -Mode ([System.IO.FileMode]::CreateNew) `
            -Access ([System.IO.FileAccess]::ReadWrite) `
            -Share ([System.IO.FileShare]::None) `
            -Options ([System.IO.FileOptions]::WriteThrough)
        try {
            Assert-MrieNoReparseAncestors -Path $Path -Root $Root -LeafMustExist $true -LeafMustBeDirectory $false
            $openedPath = Get-MrieFullPath -Path $stream.Name
            if (-not [string]::Equals($openedPath, $Path, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw 'MRIE_HELPER_PUBLICATION_CREATED_HANDLE_PATH_MISMATCH'
            }
            $attributes = Get-MrieFileAttributes -Path $Path
            if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw 'MRIE_HELPER_PUBLICATION_CREATED_LEAF_UNSAFE'
            }
            Write-MrieStreamBytes -Stream $stream -Bytes $Bytes
            Flush-MrieStreamDurably -Stream $stream
            $readback = Read-MrieBoundedStreamBytes -Stream $stream -MaximumBytes ([long] $Bytes.Length)
            if ($readback.LongLength -ne $Bytes.LongLength -or
                -not [string]::Equals((Get-MrieSha256HexFromBytes -Bytes $readback), (Get-MrieSha256HexFromBytes -Bytes $Bytes), [System.StringComparison]::Ordinal)) {
                throw 'MRIE_HELPER_PUBLICATION_SAME_HANDLE_READBACK_MISMATCH'
            }
            # Drift detection only under the governed absent-concurrent-mutation
            # assumption.  This does not claim atomic OPEN_REPARSE_POINT safety.
            Assert-MrieNoReparseAncestors -Path $Path -Root $Root -LeafMustExist $true -LeafMustBeDirectory $false
            $postWriteAttributes = Get-MrieFileAttributes -Path $Path
            $postWriteOpenedPath = Get-MrieFullPath -Path $stream.Name
            $postWriteLength = Get-MrieStreamLength -Stream $stream
            if (-not [string]::Equals($postWriteOpenedPath, $Path, [System.StringComparison]::OrdinalIgnoreCase) -or
                $postWriteLength -ne $Bytes.LongLength -or
                ($postWriteAttributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($postWriteAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw 'MRIE_HELPER_PUBLICATION_POST_WRITE_PATH_OR_IDENTITY_REPROOF_FAILED'
            }
            Assert-MriePublicationDeadline
            return [ordered]@{
                stream     = $stream
                path       = $Path
                byte_count = $readback.LongLength
                sha256     = Get-MrieSha256HexFromBytes -Bytes $readback
            }
        }
        catch {
            Close-MrieDisposable -Disposable $stream -PreservePrimary
            throw
        }
    }

    function Publish-MrieTerminalManifest {
        param(
            [Parameter(Mandatory = $true)] [string] $FinalPath,
            [Parameter(Mandatory = $true)] [string] $PendingPath,
            [Parameter(Mandatory = $true)] [byte[]] $Bytes,
            [Parameter(Mandatory = $true)] [string] $Root
        )

        Assert-MriePublicationDeadline
        $pendingPath = Get-MrieFullPath -Path $PendingPath
        $expectedPendingPath = Get-MrieFullPath -Path ($FinalPath + '.pending')
        if (-not [string]::Equals(
                $pendingPath,
                $expectedPendingPath,
                [System.StringComparison]::Ordinal
            )) {
            throw 'MRIE_HELPER_PUBLICATION_TERMINAL_PENDING_PATH_MISMATCH'
        }
        $parentPath = Get-MrieParentPath -Path $FinalPath
        Assert-MrieNoReparseAncestors `
            -Path $parentPath `
            -Root $Root `
            -LeafMustExist $true `
            -LeafMustBeDirectory $true
        foreach ($candidatePath in @($pendingPath, $FinalPath)) {
            if ((Test-MrieFileExists -Path $candidatePath) -or
                (Test-MrieDirectoryExists -Path $candidatePath)) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_PATH_ALREADY_EXISTS'
            }
        }

        $expectedHash = Get-MrieSha256HexFromBytes -Bytes $Bytes
        $pendingStream = Open-MrieFileStream `
            -Path $pendingPath `
            -Mode ([System.IO.FileMode]::CreateNew) `
            -Access ([System.IO.FileAccess]::ReadWrite) `
            -Share ([System.IO.FileShare]::None) `
            -Options ([System.IO.FileOptions]::WriteThrough)
        $pendingPrimaryFailure = $false
        try {
            Assert-MrieNoReparseAncestors `
                -Path $pendingPath `
                -Root $Root `
                -LeafMustExist $true `
                -LeafMustBeDirectory $false
            $pendingOpenedPath = Get-MrieFullPath -Path $pendingStream.Name
            $pendingAttributes = Get-MrieFileAttributes -Path $pendingPath
            if (-not [string]::Equals(
                    $pendingOpenedPath,
                    $pendingPath,
                    [System.StringComparison]::OrdinalIgnoreCase
                ) -or
                ($pendingAttributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($pendingAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_PENDING_PATH_REFUSED'
            }

            Write-MrieStreamBytes -Stream $pendingStream -Bytes $Bytes
            Flush-MrieStreamDurably -Stream $pendingStream
            $pendingReadback = Read-MrieBoundedStreamBytes `
                -Stream $pendingStream `
                -MaximumBytes ([long] $Bytes.Length)
            if ($pendingReadback.LongLength -ne $Bytes.LongLength -or
                -not [string]::Equals(
                    (Get-MrieSha256HexFromBytes -Bytes $pendingReadback),
                    $expectedHash,
                    [System.StringComparison]::Ordinal
                ) -or
                -not (Test-MrieByteEquality -Left $pendingReadback -Right $Bytes)) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_PENDING_READBACK_MISMATCH'
            }
            Assert-MrieNoReparseAncestors `
                -Path $pendingPath `
                -Root $Root `
                -LeafMustExist $true `
                -LeafMustBeDirectory $false
            $pendingLength = Get-MrieStreamLength -Stream $pendingStream
            if ($pendingLength -ne $Bytes.LongLength -or
                (Test-MrieFileExists -Path $FinalPath) -or
                (Test-MrieDirectoryExists -Path $FinalPath)) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_PRE_MOVE_REPROOF_FAILED'
            }
        }
        catch {
            $pendingPrimaryFailure = $true
            throw
        }
        finally {
            Close-MrieDisposable -Disposable $pendingStream -PreservePrimary:$pendingPrimaryFailure
        }

        # File.Move(source, destination) is the accepted same-volume atomic
        # no-replace publication primitive.  It never overwrites a final.
        Move-MrieFileNoReplace -Source $pendingPath -Destination $FinalPath

        Assert-MrieNoReparseAncestors `
            -Path $FinalPath `
            -Root $Root `
            -LeafMustExist $true `
            -LeafMustBeDirectory $false
        if ((Test-MrieFileExists -Path $pendingPath) -or
            (Test-MrieDirectoryExists -Path $pendingPath) -or
            -not (Test-MrieFileExists -Path $FinalPath) -or
            (Test-MrieDirectoryExists -Path $FinalPath)) {
            throw 'MRIE_HELPER_PUBLICATION_TERMINAL_MOVE_STATE_REFUSED'
        }

        $finalStream = Open-MrieFileStream `
            -Path $FinalPath `
            -Mode ([System.IO.FileMode]::Open) `
            -Access ([System.IO.FileAccess]::Read) `
            -Share ([System.IO.FileShare]::Read) `
            -Options ([System.IO.FileOptions]::SequentialScan)
        try {
            $finalOpenedPath = Get-MrieFullPath -Path $finalStream.Name
            $finalAttributes = Get-MrieFileAttributes -Path $FinalPath
            $finalReadback = Read-MrieBoundedStreamBytes `
                -Stream $finalStream `
                -MaximumBytes ([long] $Bytes.Length)
            if (-not [string]::Equals(
                    $finalOpenedPath,
                    $FinalPath,
                    [System.StringComparison]::OrdinalIgnoreCase
                ) -or
                ($finalAttributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($finalAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                $finalReadback.LongLength -ne $Bytes.LongLength -or
                -not [string]::Equals(
                    (Get-MrieSha256HexFromBytes -Bytes $finalReadback),
                    $expectedHash,
                    [System.StringComparison]::Ordinal
                ) -or
                -not (Test-MrieByteEquality -Left $finalReadback -Right $Bytes)) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_READBACK_MISMATCH'
            }

            # Final proof is repeated after the exact same-handle readback.
            Assert-MrieNoReparseAncestors `
                -Path $FinalPath `
                -Root $Root `
                -LeafMustExist $true `
                -LeafMustBeDirectory $false
            if ((Test-MrieFileExists -Path $pendingPath) -or
                (Test-MrieDirectoryExists -Path $pendingPath) -or
                -not (Test-MrieFileExists -Path $FinalPath) -or
                (Test-MrieDirectoryExists -Path $FinalPath)) {
                throw 'MRIE_HELPER_PUBLICATION_TERMINAL_FINAL_STATE_UNPROVED'
            }
            Assert-MriePublicationDeadline
            return [ordered]@{
                stream     = $finalStream
                path       = $FinalPath
                byte_count = $finalReadback.LongLength
                sha256     = $expectedHash
            }
        }
        catch {
            Close-MrieDisposable -Disposable $finalStream -PreservePrimary
            throw
        }
    }

    Assert-MriePublicationDeadline
    $projectRootParent = Join-MriePath -Parts @($PSScriptRoot, '..')
    $projectRoot = Get-MrieFullPath -Path (Resolve-MrieFullPath -Path $projectRootParent)
    $sourcePath = Get-MrieFullPath -Path $SourceEnvelopePath
    $attemptPath = Get-MrieFullPath -Path $AttemptRoot
    $workPath = Get-MrieFullPath -Path $WorkRoot
    $evidencePath = Get-MrieFullPath -Path $EvidenceRoot
    Assert-MrieNoReparseAncestors -Path $attemptPath -Root $projectRoot -LeafMustExist $true -LeafMustBeDirectory $true
    Assert-MrieNoReparseAncestors -Path $workPath -Root $projectRoot -LeafMustExist $true -LeafMustBeDirectory $true
    Assert-MrieNoReparseAncestors -Path $evidencePath -Root $projectRoot -LeafMustExist $true -LeafMustBeDirectory $true
    if (-not (Test-MriePathUnderRoot -Path $workPath -Root $attemptPath) -or
        -not (Test-MriePathUnderRoot -Path $evidencePath -Root $attemptPath)) {
        throw 'MRIE_HELPER_PUBLICATION_ACTION_NAMESPACE_MISMATCH'
    }

    $expectedPlanKeys = @(
        'schema_version',
        'action_id',
        'attempt_count',
        'mode',
        'source_envelope_path',
        'source_envelope_byte_count',
        'source_envelope_sha256',
        'accepted_verification_result_path',
        'accepted_verification_result_byte_count',
        'accepted_verification_result_sha256',
        'accepted_entry_terminal_path',
        'accepted_entry_terminal_byte_count',
        'accepted_entry_terminal_sha256',
        'accepted_transport_terminal_path',
        'accepted_transport_terminal_byte_count',
        'accepted_transport_terminal_sha256',
        'accepted_helper_input_evidence_path',
        'accepted_helper_input_evidence_byte_count',
        'accepted_helper_input_evidence_sha256',
        'accepted_helper_input_status',
        'source_payload_byte_count',
        'source_payload_sha256',
        'binary_payload_byte_count',
        'binary_payload_sha256',
        'provenance_payload_byte_count',
        'provenance_payload_sha256',
        'output_source_path',
        'output_source_byte_count',
        'output_source_sha256',
        'output_provenance_path',
        'output_provenance_byte_count',
        'output_provenance_sha256',
        'output_binary_path',
        'output_binary_byte_count',
        'output_binary_sha256',
        'result_path',
        'result_pending_path',
        'expected_outcome',
        'bounds'
    )
    Assert-MriePublicationDeadline
    $actualPlanKeys = @($Plan.Keys)
    Assert-MriePublicationDeadline
    if ($actualPlanKeys.Count -ne $expectedPlanKeys.Count) {
        throw 'MRIE_HELPER_PUBLICATION_PLAN_SHAPE_REFUSED'
    }
    for ($index = 0; $index -lt $expectedPlanKeys.Count; $index += 1) {
        Assert-MriePublicationDeadline
        if (-not [string]::Equals([string] $actualPlanKeys[$index], $expectedPlanKeys[$index], [System.StringComparison]::Ordinal)) {
            throw 'MRIE_HELPER_PUBLICATION_PLAN_ORDER_REFUSED'
        }
        Assert-MriePublicationDeadline
    }

    $schema = [string] (Get-MriePlanValue -Name 'schema_version' -ExpectedType ([string]))
    $mode = [string] (Get-MriePlanValue -Name 'mode' -ExpectedType ([string]))
    $actionId = [string] (Get-MriePlanValue -Name 'action_id' -ExpectedType ([string]))
    $attemptCount = Get-MriePlanValue -Name 'attempt_count' -ExpectedType ([long])
    if ($schema -cne 'mrie.phase3d.native_metadata_helper_source_publication_plan.v1' -or
        [string]::IsNullOrWhiteSpace($actionId) -or $attemptCount -le 0 -or
        ($mode -cne 'INERT_TOOLCHAIN_REHEARSAL' -and $mode -cne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION')) {
        throw 'MRIE_HELPER_PUBLICATION_PLAN_HEADER_REFUSED'
    }

    $bounds = Get-MriePlanValue -Name 'bounds' -ExpectedType ([System.Collections.IDictionary])
    $expectedBounds = [ordered]@{
        csharp_payload_bytes           = 131072L
        dll_payload_bytes              = 262144L
        envelope_bytes                 = 1048576L
        aggregate_decoded_payload_bytes = 524288L
        provenance_payload_bytes       = 131072L
        result_or_terminal_bytes       = 4194304L
    }
    Assert-MriePublicationDeadline
    $actualBoundKeys = @($bounds.Keys)
    Assert-MriePublicationDeadline
    $expectedBoundKeys = @($expectedBounds.Keys)
    Assert-MriePublicationDeadline
    if ($actualBoundKeys.Count -ne $expectedBoundKeys.Count) {
        throw 'MRIE_HELPER_PUBLICATION_BOUNDS_SHAPE_REFUSED'
    }
    for ($index = 0; $index -lt $expectedBoundKeys.Count; $index += 1) {
        Assert-MriePublicationDeadline
        $boundName = $expectedBoundKeys[$index]
        if (-not [string]::Equals([string] $actualBoundKeys[$index], $boundName, [System.StringComparison]::Ordinal) -or
            $bounds[$boundName] -isnot [long] -or $bounds[$boundName] -ne $expectedBounds[$boundName]) {
            throw 'MRIE_HELPER_PUBLICATION_BOUND_REFUSED'
        }
        Assert-MriePublicationDeadline
    }

    $plannedSourcePath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'source_envelope_path' -ExpectedType ([string])))
    $sourceByteCount = Get-MriePlanValue -Name 'source_envelope_byte_count' -ExpectedType ([long])
    $sourceSha256 = [string] (Get-MriePlanValue -Name 'source_envelope_sha256' -ExpectedType ([string]))
    if (-not [string]::Equals($sourcePath, $plannedSourcePath, [System.StringComparison]::Ordinal)) {
        throw 'MRIE_HELPER_PUBLICATION_SOURCE_PATH_MISMATCH'
    }
    $plannedResultPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'result_path' -ExpectedType ([string])))
    $plannedResultPendingPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'result_pending_path' -ExpectedType ([string])))
    $expectedResultPath = Get-MrieFullPath -Path (Join-MriePath -Parts @(
            $evidencePath,
            'publication-manifest.json'
        ))
    $expectedResultPendingPath = Get-MrieFullPath -Path ($expectedResultPath + '.pending')
    if (-not [string]::Equals($plannedResultPath, $expectedResultPath, [System.StringComparison]::Ordinal)) {
        throw 'MRIE_HELPER_PUBLICATION_RESULT_PATH_MISMATCH'
    }
    if (-not [string]::Equals(
            $plannedResultPendingPath,
            $expectedResultPendingPath,
            [System.StringComparison]::Ordinal
        ) -or
        -not [string]::Equals(
            $plannedResultPendingPath,
            ($plannedResultPath + '.pending'),
            [System.StringComparison]::Ordinal
        )) {
        throw 'MRIE_HELPER_PUBLICATION_RESULT_PENDING_PATH_MISMATCH'
    }
    $expectedOutcome = [string] (Get-MriePlanValue -Name 'expected_outcome' -ExpectedType ([string]))

    $canonicalPaths = @(
        (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'scripts',
                    'phase3d_cpython_native_metadata_helper.cs'
                ))),
        (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'docs',
                    'manifests',
                    'phase3d_cpython_native_metadata_helper_build_provenance.json'
                ))),
        (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'scripts',
                    'phase3d_cpython_native_metadata_helper.dll'
                )))
    )
    $plannedOutputPaths = @(
        (Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'output_source_path' -ExpectedType ([string])))),
        (Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'output_provenance_path' -ExpectedType ([string])))),
        (Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'output_binary_path' -ExpectedType ([string]))))
    )
    $plannedPayloadIdentities = @(
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'source_payload_byte_count' -ExpectedType ([long])
            name       = 'phase3d_cpython_native_metadata_helper.cs'
            sha256     = [string] (Get-MriePlanValue -Name 'source_payload_sha256' -ExpectedType ([string]))
        },
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'binary_payload_byte_count' -ExpectedType ([long])
            name       = 'phase3d_cpython_native_metadata_helper.dll'
            sha256     = [string] (Get-MriePlanValue -Name 'binary_payload_sha256' -ExpectedType ([string]))
        },
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'provenance_payload_byte_count' -ExpectedType ([long])
            name       = 'phase3d_cpython_native_metadata_helper_build_provenance.json'
            sha256     = [string] (Get-MriePlanValue -Name 'provenance_payload_sha256' -ExpectedType ([string]))
        }
    )
    $plannedOutputIdentities = @(
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'output_source_byte_count' -ExpectedType ([long])
            sha256     = [string] (Get-MriePlanValue -Name 'output_source_sha256' -ExpectedType ([string]))
        },
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'output_provenance_byte_count' -ExpectedType ([long])
            sha256     = [string] (Get-MriePlanValue -Name 'output_provenance_sha256' -ExpectedType ([string]))
        },
        [ordered]@{
            byte_count = Get-MriePlanValue -Name 'output_binary_byte_count' -ExpectedType ([long])
            sha256     = [string] (Get-MriePlanValue -Name 'output_binary_sha256' -ExpectedType ([string]))
        }
    )
    foreach ($identity in @($plannedPayloadIdentities + $plannedOutputIdentities)) {
        Assert-MriePublicationDeadline
        if ($identity.byte_count -isnot [long] -or [long] $identity.byte_count -le 0L -or
            -not (Test-MrieExactSha256 -Value $identity.sha256)) {
            throw 'MRIE_HELPER_PUBLICATION_PLAN_PAYLOAD_OR_OUTPUT_IDENTITY_REFUSED'
        }
        Assert-MriePublicationDeadline
    }
    foreach ($plannedOutputPath in $plannedOutputPaths) {
        Assert-MriePublicationDeadline
        if ([string]::Equals($plannedOutputPath, $sourcePath, [System.StringComparison]::OrdinalIgnoreCase) -or
            [string]::Equals($plannedOutputPath, $plannedResultPath, [System.StringComparison]::OrdinalIgnoreCase) -or
            [string]::Equals($plannedOutputPath, $plannedResultPendingPath, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw 'MRIE_HELPER_PUBLICATION_PATH_ROLE_COLLISION'
        }
        Assert-MriePublicationDeadline
    }
    $verificationLease = $null
    $entryTerminalLease = $null
    $transportTerminalLease = $null
    $helperInputLease = $null
    $sourceLease = $null
    $verificationPath = ''
    $verificationByteCount = 0L
    $verificationSha256 = '0000000000000000000000000000000000000000000000000000000000000000'
    $entryTerminalPath = ''
    $entryTerminalByteCount = 0L
    $entryTerminalSha256 = '0000000000000000000000000000000000000000000000000000000000000000'
    $transportTerminalPath = ''
    $transportTerminalByteCount = 0L
    $transportTerminalSha256 = '0000000000000000000000000000000000000000000000000000000000000000'
    $helperInputPath = ''
    $helperInputByteCount = 0L
    $helperInputSha256 = '0000000000000000000000000000000000000000000000000000000000000000'
    $helperInputStatus = 'NOT_APPLICABLE__INERT_FIXTURE'
    $retainedOutputs = [System.Collections.Generic.List[object]]::new()
    $retainedEvidenceReproofs = @()
    $publisherPrimaryFailure = $false
    try {
        if ($mode -ceq 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
            if ($null -ne $DisposableRoot -and -not [string]::IsNullOrEmpty($DisposableRoot)) {
                throw 'MRIE_HELPER_PUBLICATION_DISPOSABLE_ROOT_FORBIDDEN'
            }
            $expectedCanonicalSource = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'docs',
                    'manifests',
                    'phase3d_cpython_native_metadata_helper_project_source.v1.json'
                ))
            if (-not [string]::Equals($sourcePath, $expectedCanonicalSource, [System.StringComparison]::Ordinal)) {
                throw 'MRIE_HELPER_PUBLICATION_CANONICAL_SOURCE_MISMATCH'
            }
            for ($index = 0; $index -lt 3; $index += 1) {
                Assert-MriePublicationDeadline
                if (-not [string]::Equals($plannedOutputPaths[$index], $canonicalPaths[$index], [System.StringComparison]::Ordinal)) {
                    throw 'MRIE_HELPER_PUBLICATION_CANONICAL_DESTINATION_MISMATCH'
                }
                Assert-MriePublicationDeadline
            }

            $helperInputStatus = [string] (Get-MriePlanValue -Name 'accepted_helper_input_status' -ExpectedType ([string]))
            if ($helperInputStatus -cne 'ACCEPTED_NATIVE_METADATA_HELPER_INPUT_CANDIDATE' -or
                $expectedOutcome -cne 'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE') {
                throw 'MRIE_HELPER_PUBLICATION_ACCEPTANCE_EVIDENCE_STATUS_REFUSED'
            }
            $verificationPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'accepted_verification_result_path' -ExpectedType ([string])))
            $verificationByteCount = Get-MriePlanValue -Name 'accepted_verification_result_byte_count' -ExpectedType ([long])
            $verificationSha256 = [string] (Get-MriePlanValue -Name 'accepted_verification_result_sha256' -ExpectedType ([string]))
            $entryTerminalPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'accepted_entry_terminal_path' -ExpectedType ([string])))
            $entryTerminalByteCount = Get-MriePlanValue -Name 'accepted_entry_terminal_byte_count' -ExpectedType ([long])
            $entryTerminalSha256 = [string] (Get-MriePlanValue -Name 'accepted_entry_terminal_sha256' -ExpectedType ([string]))
            $transportTerminalPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'accepted_transport_terminal_path' -ExpectedType ([string])))
            $transportTerminalByteCount = Get-MriePlanValue -Name 'accepted_transport_terminal_byte_count' -ExpectedType ([long])
            $transportTerminalSha256 = [string] (Get-MriePlanValue -Name 'accepted_transport_terminal_sha256' -ExpectedType ([string]))
            $helperInputPath = Get-MrieFullPath -Path ([string] (Get-MriePlanValue -Name 'accepted_helper_input_evidence_path' -ExpectedType ([string])))
            $helperInputByteCount = Get-MriePlanValue -Name 'accepted_helper_input_evidence_byte_count' -ExpectedType ([long])
            $helperInputSha256 = [string] (Get-MriePlanValue -Name 'accepted_helper_input_evidence_sha256' -ExpectedType ([string]))

            $boundEvidencePaths = @(
                $verificationPath,
                $entryTerminalPath,
                $transportTerminalPath,
                $helperInputPath
            )
            for ($leftIndex = 0; $leftIndex -lt $boundEvidencePaths.Count; $leftIndex += 1) {
                Assert-MriePublicationDeadline
                for ($rightIndex = $leftIndex + 1; $rightIndex -lt $boundEvidencePaths.Count; $rightIndex += 1) {
                    Assert-MriePublicationDeadline
                    if ([string]::Equals(
                            $boundEvidencePaths[$leftIndex],
                            $boundEvidencePaths[$rightIndex],
                            [System.StringComparison]::OrdinalIgnoreCase
                        )) {
                        throw 'MRIE_HELPER_PUBLICATION_DISTINCT_ACCEPTANCE_EVIDENCE_REQUIRED'
                    }
                    Assert-MriePublicationDeadline
                }
                Assert-MriePublicationDeadline
            }
            foreach ($boundEvidencePath in $boundEvidencePaths) {
                Assert-MriePublicationDeadline
                if ([string]::Equals($boundEvidencePath, $sourcePath, [System.StringComparison]::OrdinalIgnoreCase) -or
                    [string]::Equals($boundEvidencePath, $plannedResultPath, [System.StringComparison]::OrdinalIgnoreCase) -or
                    [string]::Equals($boundEvidencePath, $plannedResultPendingPath, [System.StringComparison]::OrdinalIgnoreCase)) {
                    throw 'MRIE_HELPER_PUBLICATION_EVIDENCE_PATH_ROLE_COLLISION'
                }
                foreach ($plannedOutputPath in $plannedOutputPaths) {
                    Assert-MriePublicationDeadline
                    if ([string]::Equals($boundEvidencePath, $plannedOutputPath, [System.StringComparison]::OrdinalIgnoreCase)) {
                        throw 'MRIE_HELPER_PUBLICATION_EVIDENCE_PATH_ROLE_COLLISION'
                    }
                    Assert-MriePublicationDeadline
                }
                Assert-MriePublicationDeadline
            }

            $verificationLease = Open-MrieRetainedReadLease `
                -Path $verificationPath `
                -Root $projectRoot `
                -ExpectedByteCount $verificationByteCount `
                -ExpectedSha256 $verificationSha256 `
                -MaximumBytes 4194304
            $entryTerminalLease = Open-MrieRetainedReadLease `
                -Path $entryTerminalPath `
                -Root $projectRoot `
                -ExpectedByteCount $entryTerminalByteCount `
                -ExpectedSha256 $entryTerminalSha256 `
                -MaximumBytes 4194304
            $transportTerminalLease = Open-MrieRetainedReadLease `
                -Path $transportTerminalPath `
                -Root $projectRoot `
                -ExpectedByteCount $transportTerminalByteCount `
                -ExpectedSha256 $transportTerminalSha256 `
                -MaximumBytes 4194304
            $helperInputLease = Open-MrieRetainedReadLease `
                -Path $helperInputPath `
                -Root $projectRoot `
                -ExpectedByteCount $helperInputByteCount `
                -ExpectedSha256 $helperInputSha256 `
                -MaximumBytes 4194304
        }
        else {
            if ([string]::IsNullOrEmpty($DisposableRoot)) {
                throw 'MRIE_HELPER_PUBLICATION_DISPOSABLE_ROOT_REQUIRED'
            }
            $expectedInertSource = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'tests',
                    'fixtures',
                    'phase3d_cpython_native_metadata_helper_inert_envelope.v1.json'
                ))
            if (-not [string]::Equals($sourcePath, $expectedInertSource, [System.StringComparison]::Ordinal)) {
                throw 'MRIE_HELPER_PUBLICATION_INERT_SOURCE_MISMATCH'
            }
            $disposablePath = Get-MrieFullPath -Path $DisposableRoot
            Assert-MrieNoReparseAncestors -Path $disposablePath -Root $projectRoot -LeafMustExist $true -LeafMustBeDirectory $true
            if (-not (Test-MriePathUnderRoot -Path $disposablePath -Root $attemptPath)) {
                throw 'MRIE_HELPER_PUBLICATION_DISPOSABLE_NAMESPACE_MISMATCH'
            }
            $expectedDisposablePaths = @(
                (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                            $disposablePath,
                            'phase3d_cpython_native_metadata_helper.cs'
                        ))),
                (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                            $disposablePath,
                            'phase3d_cpython_native_metadata_helper_build_provenance.json'
                        ))),
                (Get-MrieFullPath -Path (Join-MriePath -Parts @(
                            $disposablePath,
                            'phase3d_cpython_native_metadata_helper.dll'
                        )))
            )
            for ($index = 0; $index -lt 3; $index += 1) {
                Assert-MriePublicationDeadline
                if (-not [string]::Equals($plannedOutputPaths[$index], $expectedDisposablePaths[$index], [System.StringComparison]::Ordinal) -or
                    [string]::Equals($plannedOutputPaths[$index], $canonicalPaths[$index], [System.StringComparison]::OrdinalIgnoreCase)) {
                    throw 'MRIE_HELPER_PUBLICATION_INERT_DESTINATION_MISMATCH'
                }
                Assert-MriePublicationDeadline
            }
            $zeroHash = '0000000000000000000000000000000000000000000000000000000000000000'
            if ([string] (Get-MriePlanValue -Name 'accepted_verification_result_path' -ExpectedType ([string])) -cne '' -or
                (Get-MriePlanValue -Name 'accepted_verification_result_byte_count' -ExpectedType ([long])) -ne 0L -or
                [string] (Get-MriePlanValue -Name 'accepted_verification_result_sha256' -ExpectedType ([string])) -cne $zeroHash -or
                [string] (Get-MriePlanValue -Name 'accepted_entry_terminal_path' -ExpectedType ([string])) -cne '' -or
                (Get-MriePlanValue -Name 'accepted_entry_terminal_byte_count' -ExpectedType ([long])) -ne 0L -or
                [string] (Get-MriePlanValue -Name 'accepted_entry_terminal_sha256' -ExpectedType ([string])) -cne $zeroHash -or
                [string] (Get-MriePlanValue -Name 'accepted_transport_terminal_path' -ExpectedType ([string])) -cne '' -or
                (Get-MriePlanValue -Name 'accepted_transport_terminal_byte_count' -ExpectedType ([long])) -ne 0L -or
                [string] (Get-MriePlanValue -Name 'accepted_transport_terminal_sha256' -ExpectedType ([string])) -cne $zeroHash -or
                [string] (Get-MriePlanValue -Name 'accepted_helper_input_evidence_path' -ExpectedType ([string])) -cne '' -or
                (Get-MriePlanValue -Name 'accepted_helper_input_evidence_byte_count' -ExpectedType ([long])) -ne 0L -or
                [string] (Get-MriePlanValue -Name 'accepted_helper_input_evidence_sha256' -ExpectedType ([string])) -cne $zeroHash -or
                [string] (Get-MriePlanValue -Name 'accepted_helper_input_status' -ExpectedType ([string])) -cne 'NOT_APPLICABLE__INERT_FIXTURE' -or
                $expectedOutcome -cne 'EXPECTED_NON_PE_REFUSAL_WITH_DISPOSABLE_PUBLICATION_MECHANICS') {
                throw 'MRIE_HELPER_PUBLICATION_INERT_EVIDENCE_BINDING_REFUSED'
            }
        }

        foreach ($destinationPath in @(
                $plannedOutputPaths + $plannedResultPath + $plannedResultPendingPath
            )) {
            Assert-MriePublicationDeadline
            Assert-MrieNoReparseAncestors `
                -Path (Get-MrieParentPath -Path $destinationPath) `
                -Root $projectRoot `
                -LeafMustExist $true `
                -LeafMustBeDirectory $true
            if ((Test-MrieFileExists -Path $destinationPath) -or
                (Test-MrieDirectoryExists -Path $destinationPath)) {
                throw 'MRIE_HELPER_PUBLICATION_PREFLIGHT_DESTINATION_ALREADY_EXISTS'
            }
            Assert-MriePublicationDeadline
        }

        $sourceLease = Open-MrieRetainedReadLease `
            -Path $sourcePath `
            -Root $projectRoot `
            -ExpectedByteCount $sourceByteCount `
            -ExpectedSha256 $sourceSha256 `
            -MaximumBytes 1048576
        Assert-MriePublicationDeadline
        $records = ConvertFrom-MrieCanonicalEnvelope -EnvelopeBytes $sourceLease.bytes
        Assert-MriePublicationDeadline
        $expectedPayloadIdentities = @(
            [ordered]@{
                byte_count = [long] $records[0].byte_count
                name       = [string] $records[0].name
                sha256     = [string] $records[0].sha256
            },
            [ordered]@{
                byte_count = [long] $records[1].byte_count
                name       = [string] $records[1].name
                sha256     = [string] $records[1].sha256
            },
            [ordered]@{
                byte_count = [long] $records[2].byte_count
                name       = [string] $records[2].name
                sha256     = [string] $records[2].sha256
            }
        )
        Assert-MrieExactPayloadIdentityArray `
            -Value $plannedPayloadIdentities `
            -Expected $expectedPayloadIdentities `
            -Label 'plan payload identities'
        $payloadsForOutputs = @(
            $expectedPayloadIdentities[0],
            $expectedPayloadIdentities[2],
            $expectedPayloadIdentities[1]
        )
        for ($outputIndex = 0; $outputIndex -lt 3; $outputIndex += 1) {
            Assert-MriePublicationDeadline
            if (([long] $plannedOutputIdentities[$outputIndex].byte_count) -ne
                ([long] $payloadsForOutputs[$outputIndex].byte_count) -or
                ([string] $plannedOutputIdentities[$outputIndex].sha256) -cne
                ([string] $payloadsForOutputs[$outputIndex].sha256)) {
                throw 'MRIE_HELPER_PUBLICATION_OUTPUT_IDENTITY_NOT_BYTE_IDENTICAL'
            }
            Assert-MriePublicationDeadline
        }

        if ($mode -ceq 'CANONICAL_BYTE_IDENTICAL_PUBLICATION') {
            Assert-MriePublicationDeadline
            $verificationRecord = ConvertFrom-MrieCanonicalRecord `
                -Bytes $verificationLease.bytes `
                -MaximumBytes 4194304 `
                -Label 'accepted verification result'
            Assert-MriePublicationDeadline
            Assert-MrieAcceptedVerificationRecord `
                -Record $verificationRecord `
                -PayloadIdentities $expectedPayloadIdentities `
                -SourcePath $sourcePath `
                -SourceByteCount $sourceByteCount `
                -SourceSha256 $sourceSha256

            $rawAttemptName = 'attempt-{0:D6}' -f [long] $verificationRecord.attempt_count
            $rawEvidenceRoot = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'reports',
                    'phase3d-native-metadata-helper-source',
                    'actions',
                    'raw-static-verification',
                    [string] $verificationRecord.action_id,
                    $rawAttemptName,
                    'evidence'
                ))
            $expectedAcceptedEvidencePaths = @(
                (Get-MrieFullPath -Path (Join-MriePath -Parts @($rawEvidenceRoot, 'raw-verification-result.json'))),
                (Get-MrieFullPath -Path (Join-MriePath -Parts @($rawEvidenceRoot, 'entry-terminal.json'))),
                (Get-MrieFullPath -Path (Join-MriePath -Parts @($rawEvidenceRoot, 'transport-terminal.json')))
            )
            for ($evidenceIndex = 0; $evidenceIndex -lt 3; $evidenceIndex += 1) {
                Assert-MriePublicationDeadline
                if (-not [string]::Equals(
                        $boundEvidencePaths[$evidenceIndex],
                        $expectedAcceptedEvidencePaths[$evidenceIndex],
                        [System.StringComparison]::Ordinal
                    )) {
                    throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_EVIDENCE_PATH_PROJECTION_REFUSED'
                }
                Assert-MriePublicationDeadline
            }

            $verificationIdentity = [ordered]@{
                byte_count = [long] $verificationByteCount
                path       = $verificationPath
                sha256     = $verificationSha256
            }
            $entryTerminalIdentity = [ordered]@{
                byte_count = [long] $entryTerminalByteCount
                path       = $entryTerminalPath
                sha256     = $entryTerminalSha256
            }
            $transportTerminalIdentity = [ordered]@{
                byte_count = [long] $transportTerminalByteCount
                path       = $transportTerminalPath
                sha256     = $transportTerminalSha256
            }
            Assert-MriePublicationDeadline
            $entryTerminalRecord = ConvertFrom-MrieCanonicalRecord `
                -Bytes $entryTerminalLease.bytes `
                -MaximumBytes 4194304 `
                -Label 'accepted entry terminal'
            Assert-MriePublicationDeadline
            $entryClocks = Assert-MrieAcceptedEntryTerminalRecord `
                -Record $entryTerminalRecord `
                -VerificationRecord $verificationRecord `
                -VerificationIdentity $verificationIdentity `
                -EntryIdentity $entryTerminalIdentity `
                -PayloadIdentities $expectedPayloadIdentities
            $expectedRawVerifierPath = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $projectRoot,
                    'scripts',
                    'phase3d_cpython_native_metadata_helper_raw_verifier.ps1'
                ))
            $expectedClockMarkerPath = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $rawEvidenceRoot,
                    'entry-clock-started.json'
                ))
            $expectedClockAcceptancePath = Get-MrieFullPath -Path (Join-MriePath -Parts @(
                    $rawEvidenceRoot,
                    'entry-clock-accepted.json'
                ))
            if ($entryTerminalRecord.executor_source_identities[0].path -cne $expectedRawVerifierPath -or
                $entryClocks.marker.path -cne $expectedClockMarkerPath -or
                $entryClocks.acceptance.path -cne $expectedClockAcceptancePath) {
                throw 'MRIE_HELPER_PUBLICATION_ACCEPTED_ENTRY_PATH_PROJECTION_REFUSED'
            }
            Assert-MriePublicationDeadline
            $transportTerminalRecord = ConvertFrom-MrieCanonicalRecord `
                -Bytes $transportTerminalLease.bytes `
                -MaximumBytes 4194304 `
                -Label 'accepted transport terminal'
            Assert-MriePublicationDeadline
            Assert-MrieAcceptedTransportTerminalRecord `
                -Record $transportTerminalRecord `
                -EntryRecord $entryTerminalRecord `
                -EntryIdentity $entryTerminalIdentity `
                -TransportIdentity $transportTerminalIdentity `
                -EntryClocks $entryClocks

            Assert-MriePublicationDeadline
            $helperInputRecord = ConvertFrom-MrieCanonicalRecord `
                -Bytes $helperInputLease.bytes `
                -MaximumBytes 4194304 `
                -Label 'accepted helper input evidence'
            Assert-MriePublicationDeadline
            if ($helperInputRecord -isnot [System.Collections.IDictionary]) {
                throw 'MRIE_HELPER_PUBLICATION_HELPER_INPUT_ACCEPTANCE_OBJECT_REQUIRED'
            }
            $retainedEvidenceReproofs = @(
                [ordered]@{
                    byte_count = $verificationByteCount
                    label      = 'accepted verification result'
                    lease      = $verificationLease
                    path       = $verificationPath
                    sha256     = $verificationSha256
                },
                [ordered]@{
                    byte_count = $entryTerminalByteCount
                    label      = 'accepted entry terminal'
                    lease      = $entryTerminalLease
                    path       = $entryTerminalPath
                    sha256     = $entryTerminalSha256
                },
                [ordered]@{
                    byte_count = $transportTerminalByteCount
                    label      = 'accepted transport terminal'
                    lease      = $transportTerminalLease
                    path       = $transportTerminalPath
                    sha256     = $transportTerminalSha256
                },
                [ordered]@{
                    byte_count = $helperInputByteCount
                    label      = 'accepted helper input evidence'
                    lease      = $helperInputLease
                    path       = $helperInputPath
                    sha256     = $helperInputSha256
                }
            )
        }

        # Re-prove every retained input path and direct handle binding immediately
        # before the first create.  The retained FileShare.Read handles preserve
        # the already-proved bytes while these live path checks reject drift.
        Assert-MrieRetainedReadLeaseIdentity `
            -Lease $sourceLease `
            -Path $sourcePath `
            -Root $projectRoot `
            -ExpectedByteCount $sourceByteCount `
            -Label 'source envelope'
        foreach ($evidenceReproof in $retainedEvidenceReproofs) {
            Assert-MriePublicationDeadline
            Assert-MrieRetainedReadLeaseIdentity `
                -Lease $evidenceReproof.lease `
                -Path ([string] $evidenceReproof.path) `
                -Root $projectRoot `
                -ExpectedByteCount ([long] $evidenceReproof.byte_count) `
                -Label ([string] $evidenceReproof.label)
            Assert-MriePublicationDeadline
        }

        # Safety order is source, provenance, then executable-form bytes last.
        $payloadIndexes = @(0, 2, 1)
        for ($outputIndex = 0; $outputIndex -lt 3; $outputIndex += 1) {
            Assert-MriePublicationDeadline
            $record = $records[$payloadIndexes[$outputIndex]]
            $created = $null
            $createdStream = $null
            $createdTransferred = $false
            try {
                $created = New-MrieCreateOnceOutput -Path $plannedOutputPaths[$outputIndex] -Bytes $record.bytes -Root $projectRoot
                $createdStream = $created.stream
                $retainedOutputs.Add([ordered]@{
                        stream     = $createdStream
                        name       = $record.name
                        path       = $created.path
                        byte_count = $created.byte_count
                        sha256     = $created.sha256
                    })
                $createdTransferred = $true
                Assert-MriePublicationDeadline
            }
            catch {
                if (-not $createdTransferred -and $null -ne $createdStream) {
                    Close-MrieDisposable -Disposable $createdStream -PreservePrimary
                }
                throw
            }
        }

        # Re-read and re-prove every retained input immediately before the
        # terminal manifest.  No partial output is removed or overwritten.
        Assert-MrieRetainedReadLeaseIdentity `
            -Lease $sourceLease `
            -Path $sourcePath `
            -Root $projectRoot `
            -ExpectedByteCount $sourceByteCount `
            -Label 'source envelope'
        $sourceReadback = Read-MrieBoundedStreamBytes -Stream $sourceLease.stream -MaximumBytes 1048576
        if ($sourceReadback.LongLength -ne $sourceByteCount -or
            -not [string]::Equals((Get-MrieSha256HexFromBytes -Bytes $sourceReadback), $sourceSha256, [System.StringComparison]::Ordinal)) {
            throw 'MRIE_HELPER_PUBLICATION_FINAL_SOURCE_REPROOF_FAILED'
        }
        Assert-MriePublicationDeadline
        $finalSourceRecords = ConvertFrom-MrieCanonicalEnvelope -EnvelopeBytes $sourceReadback
        Assert-MriePublicationDeadline
        $finalPayloadIdentities = @(
            [ordered]@{
                byte_count = [long] $finalSourceRecords[0].byte_count
                name       = [string] $finalSourceRecords[0].name
                sha256     = [string] $finalSourceRecords[0].sha256
            },
            [ordered]@{
                byte_count = [long] $finalSourceRecords[1].byte_count
                name       = [string] $finalSourceRecords[1].name
                sha256     = [string] $finalSourceRecords[1].sha256
            },
            [ordered]@{
                byte_count = [long] $finalSourceRecords[2].byte_count
                name       = [string] $finalSourceRecords[2].name
                sha256     = [string] $finalSourceRecords[2].sha256
            }
        )
        Assert-MrieExactPayloadIdentityArray `
            -Value $finalPayloadIdentities `
            -Expected $expectedPayloadIdentities `
            -Label 'final source payload identities'
        if ($retainedEvidenceReproofs.Count -gt 0) {
            foreach ($evidenceReproof in $retainedEvidenceReproofs) {
                Assert-MriePublicationDeadline
                Assert-MrieRetainedReadLeaseIdentity `
                    -Lease $evidenceReproof.lease `
                    -Path ([string] $evidenceReproof.path) `
                    -Root $projectRoot `
                    -ExpectedByteCount ([long] $evidenceReproof.byte_count) `
                    -Label ([string] $evidenceReproof.label)
                $evidenceReadback = Read-MrieBoundedStreamBytes `
                    -Stream $evidenceReproof.lease.stream `
                    -MaximumBytes 4194304
                if ($evidenceReadback.LongLength -ne [long] $evidenceReproof.byte_count -or
                    -not [string]::Equals(
                        (Get-MrieSha256HexFromBytes -Bytes $evidenceReadback),
                        [string] $evidenceReproof.sha256,
                        [System.StringComparison]::Ordinal
                    )) {
                    throw 'MRIE_HELPER_PUBLICATION_FINAL_EVIDENCE_REPROOF_FAILED'
                }
                Assert-MriePublicationDeadline
                [void] (ConvertFrom-MrieCanonicalRecord `
                        -Bytes $evidenceReadback `
                        -MaximumBytes 4194304 `
                        -Label ([string] $evidenceReproof.label))
                Assert-MriePublicationDeadline
            }
        }

        # Final same-handle identity plus path/reparse reproof.  This is bounded
        # drift detection, not atomic no-follow or concurrent-mutation sealing.
        for ($outputIndex = 0; $outputIndex -lt $retainedOutputs.Count; $outputIndex += 1) {
            Assert-MriePublicationDeadline
            $output = $retainedOutputs[$outputIndex]
            Assert-MrieNoReparseAncestors `
                -Path $output.path `
                -Root $projectRoot `
                -LeafMustExist $true `
                -LeafMustBeDirectory $false
            $outputAttributes = Get-MrieFileAttributes -Path $output.path
            $outputReadback = Read-MrieBoundedStreamBytes -Stream $output.stream -MaximumBytes 262144
            $outputOpenedPath = Get-MrieFullPath -Path $output.stream.Name
            if (-not [string]::Equals(
                    $outputOpenedPath,
                    [string] $output.path,
                    [System.StringComparison]::OrdinalIgnoreCase
                ) -or
                ($outputAttributes -band [System.IO.FileAttributes]::Directory) -ne 0 -or
                ($outputAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                $outputReadback.LongLength -ne [long] $plannedOutputIdentities[$outputIndex].byte_count -or
                -not [string]::Equals(
                    (Get-MrieSha256HexFromBytes -Bytes $outputReadback),
                    [string] $plannedOutputIdentities[$outputIndex].sha256,
                    [System.StringComparison]::Ordinal
                )) {
                throw 'MRIE_HELPER_PUBLICATION_PRE_MANIFEST_OUTPUT_REPROOF_FAILED'
            }
            Assert-MriePublicationDeadline
        }

        $publications = [System.Collections.Generic.List[object]]::new()
        $outputJson = [System.Collections.Generic.List[string]]::new()
        foreach ($output in $retainedOutputs) {
            Assert-MriePublicationDeadline
            $publications.Add([ordered]@{
                    byte_count = $output.byte_count
                    name       = $output.name
                    path       = $output.path
                    sha256     = $output.sha256
                })
            Assert-MriePublicationDeadline
            $outputJson.Add(
                '{"byte_count":' + (ConvertTo-MrieJsonInteger -Value $output.byte_count) +
                ',"name":' + (ConvertTo-MrieJsonString -Value $output.name) +
                ',"path":' + (ConvertTo-MrieJsonString -Value $output.path) +
                ',"sha256":' + (ConvertTo-MrieJsonString -Value $output.sha256) + '}'
            )
            Assert-MriePublicationDeadline
        }
        $payloadJson = [System.Collections.Generic.List[string]]::new()
        foreach ($payloadIdentity in $expectedPayloadIdentities) {
            Assert-MriePublicationDeadline
            $payloadJson.Add(
                '{"byte_count":' + (ConvertTo-MrieJsonInteger -Value $payloadIdentity.byte_count) +
                ',"name":' + (ConvertTo-MrieJsonString -Value $payloadIdentity.name) +
                ',"sha256":' + (ConvertTo-MrieJsonString -Value $payloadIdentity.sha256) + '}'
            )
            Assert-MriePublicationDeadline
        }

        $joinedOutputJson = Join-MrieStringList -List $outputJson
        $joinedPayloadJson = Join-MrieStringList -List $payloadJson

        $status = if ($mode -ceq 'INERT_TOOLCHAIN_REHEARSAL') {
            'INERT_PUBLICATION_PROVED'
        }
        else {
            'CANONICAL_BYTE_IDENTICAL_PUBLICATION_COMPLETE'
        }
        Assert-MriePublicationDeadline
        $manifestText = '{"accepted_entry_terminal":{"byte_count":' +
            (ConvertTo-MrieJsonInteger -Value $entryTerminalByteCount) +
            ',"path":' + (ConvertTo-MrieJsonString -Value $entryTerminalPath) +
            ',"sha256":' + (ConvertTo-MrieJsonString -Value $entryTerminalSha256) + '}' +
            ',"accepted_helper_input_evidence":{"byte_count":' +
            (ConvertTo-MrieJsonInteger -Value $helperInputByteCount) +
            ',"path":' + (ConvertTo-MrieJsonString -Value $helperInputPath) +
            ',"sha256":' + (ConvertTo-MrieJsonString -Value $helperInputSha256) +
            ',"status":' + (ConvertTo-MrieJsonString -Value $helperInputStatus) + '}' +
            ',"accepted_transport_terminal":{"byte_count":' +
            (ConvertTo-MrieJsonInteger -Value $transportTerminalByteCount) +
            ',"path":' + (ConvertTo-MrieJsonString -Value $transportTerminalPath) +
            ',"sha256":' + (ConvertTo-MrieJsonString -Value $transportTerminalSha256) + '}' +
            ',"accepted_verification_result":{"byte_count":' +
            (ConvertTo-MrieJsonInteger -Value $verificationByteCount) +
            ',"path":' + (ConvertTo-MrieJsonString -Value $verificationPath) +
            ',"sha256":' + (ConvertTo-MrieJsonString -Value $verificationSha256) + '}' +
            ',"action_id":' + (ConvertTo-MrieJsonString -Value $actionId) +
            ',"attempt_count":' + (ConvertTo-MrieJsonInteger -Value $attemptCount) +
            ',"byte_identical":true' +
            ',"compile_load_reflect_invoke":false' +
            ',"expected_outcome":' + (ConvertTo-MrieJsonString -Value $expectedOutcome) +
            ',"mode":' + (ConvertTo-MrieJsonString -Value $mode) +
            ',"outputs":[' + $joinedOutputJson + ']' +
            ',"payload_identities":[' + $joinedPayloadJson + ']' +
            ',"schema_version":"mrie.phase3d.native_metadata_helper_publication_manifest.v1"' +
            ',"source_envelope":{"byte_count":' + (ConvertTo-MrieJsonInteger -Value $sourceByteCount) +
            ',"path":' + (ConvertTo-MrieJsonString -Value $sourcePath) +
            ',"sha256":' + (ConvertTo-MrieJsonString -Value $sourceSha256) + '}' +
            ',"status":' + (ConvertTo-MrieJsonString -Value $status) + '}' + "`n"
        Assert-MriePublicationDeadline
        $manifestBytes = ConvertTo-MrieUtf8Bytes -Value $manifestText
        if ($manifestBytes.LongLength -le 0 -or $manifestBytes.LongLength -gt $expectedBounds['result_or_terminal_bytes']) {
            throw 'MRIE_HELPER_PUBLICATION_MANIFEST_SIZE_REFUSED'
        }
        $manifest = Publish-MrieTerminalManifest `
            -FinalPath $plannedResultPath `
            -PendingPath $plannedResultPendingPath `
            -Bytes $manifestBytes `
            -Root $projectRoot
        $manifestPrimaryFailure = $false
        try {
            Assert-MriePublicationDeadline
            $publicationOutputArray = ConvertTo-MrieListArray -List $publications
            return [ordered]@{
                expected_refusal    = $false
                publication_outputs = $publicationOutputArray
                result_byte_count   = $manifest.byte_count
                result_path         = $manifest.path
                result_sha256       = $manifest.sha256
                status              = $status
            }
        }
        catch {
            $manifestPrimaryFailure = $true
            throw
        }
        finally {
            Close-MrieDisposable `
                -Disposable $manifest.stream `
                -PreservePrimary:$manifestPrimaryFailure
        }
    }
    catch {
        $publisherPrimaryFailure = $true
        throw
    }
    finally {
        $cleanupFailure = $null
        foreach ($output in $retainedOutputs) {
            if ($null -ne $output.stream) {
                try {
                    Close-MrieDisposable `
                        -Disposable $output.stream `
                        -PreservePrimary:$publisherPrimaryFailure
                }
                catch {
                    if ($null -eq $cleanupFailure) {
                        $cleanupFailure = $_.Exception
                    }
                }
            }
        }
        if ($null -ne $sourceLease) {
            try {
                Close-MrieDisposable `
                    -Disposable $sourceLease.stream `
                    -PreservePrimary:$publisherPrimaryFailure
            }
            catch {
                if ($null -eq $cleanupFailure) {
                    $cleanupFailure = $_.Exception
                }
            }
        }
        if ($null -ne $helperInputLease) {
            try {
                Close-MrieDisposable `
                    -Disposable $helperInputLease.stream `
                    -PreservePrimary:$publisherPrimaryFailure
            }
            catch {
                if ($null -eq $cleanupFailure) {
                    $cleanupFailure = $_.Exception
                }
            }
        }
        if ($null -ne $transportTerminalLease) {
            try {
                Close-MrieDisposable `
                    -Disposable $transportTerminalLease.stream `
                    -PreservePrimary:$publisherPrimaryFailure
            }
            catch {
                if ($null -eq $cleanupFailure) {
                    $cleanupFailure = $_.Exception
                }
            }
        }
        if ($null -ne $entryTerminalLease) {
            try {
                Close-MrieDisposable `
                    -Disposable $entryTerminalLease.stream `
                    -PreservePrimary:$publisherPrimaryFailure
            }
            catch {
                if ($null -eq $cleanupFailure) {
                    $cleanupFailure = $_.Exception
                }
            }
        }
        if ($null -ne $verificationLease) {
            try {
                Close-MrieDisposable `
                    -Disposable $verificationLease.stream `
                    -PreservePrimary:$publisherPrimaryFailure
            }
            catch {
                if ($null -eq $cleanupFailure) {
                    $cleanupFailure = $_.Exception
                }
            }
        }
        if (-not $publisherPrimaryFailure -and $null -ne $cleanupFailure) {
            throw $cleanupFailure
        }
    }
}
