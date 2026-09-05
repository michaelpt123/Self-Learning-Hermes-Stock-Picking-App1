[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Bounds', 'Enumerate', 'ShareBarrier')]
    [string]$Mode,

    [Parameter(Mandatory)]
    [string]$NativeDllPath,

    [string]$FixturePath,

    [string]$ExpectedNames
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

[byte[]]$assemblyBytes = [IO.File]::ReadAllBytes($NativeDllPath)
$assembly = [Reflection.Assembly]::Load($assemblyBytes)
$type = $assembly.GetType('Mrie.Phase3BR4Audit.Native', $true, $false)
$open = $type.GetMethod('OpenDirect')
$close = $type.GetMethod('CloseChecked')

function Close-Required {
    param([IntPtr]$Handle)
    [object[]]$arguments = @($Handle, 0)
    if (-not [bool]$close.Invoke($null, $arguments)) {
        throw ('CLOSE_FAILED:' + [string]$arguments[1])
    }
}

if ($Mode -ceq 'Bounds') {
    $classify = $type.GetMethod('ClassifyDirectoryQueryStatus')
    $parse = $type.GetMethod('ParseDirectoryRecordForTest')
    if (
        [string]$classify.Invoke($null, [object[]]@(0)) -cne 'SUCCESS' -or
        [string]$classify.Invoke($null, [object[]]@(-2147483642)) -cne 'NO_MORE_FILES' -or
        [string]$classify.Invoke($null, [object[]]@(-1073741820)) -cne 'ERROR'
    ) { throw 'STATUS_CLASSIFICATION_FAILED' }

    function Set-I32 {
        param([byte[]]$Bytes, [int]$Offset, [int]$Value)
        [BitConverter]::GetBytes($Value).CopyTo($Bytes, $Offset)
    }
    function Set-I64 {
        param([byte[]]$Bytes, [int]$Offset, [Int64]$Value)
        [BitConverter]::GetBytes($Value).CopyTo($Bytes, $Offset)
    }
    function Assert-Rejected {
        param([byte[]]$Bytes, [int]$ReturnedBytes)
        $accepted = $true
        try { [void]$parse.Invoke($null, [object[]]@($Bytes, $ReturnedBytes)) }
        catch { $accepted = $false }
        if ($accepted) { throw 'MALFORMED_DIRECTORY_RECORD_ACCEPTED' }
    }

    [byte[]]$valid = [byte[]]::new(106)
    Set-I64 $valid 40 13
    Set-I64 $valid 48 16
    Set-I32 $valid 56 128
    Set-I32 $valid 60 2
    Set-I64 $valid 96 42
    [Text.Encoding]::Unicode.GetBytes('x').CopyTo($valid, 104)
    $entry = $parse.Invoke($null, [object[]]@($valid, 106))
    if (
        [string]$entry.Name -cne 'x' -or
        [Int64]$entry.LengthBytes -ne 13 -or
        [Int64]$entry.AllocationSize -ne 16 -or
        [UInt32]$entry.ReparseTag -ne 0 -or
        [string]$entry.FileId64 -cne '000000000000002A'
    ) { throw 'VALID_DIRECTORY_RECORD_REJECTED' }

    Assert-Rejected $valid 103
    [byte[]]$chained = $valid.Clone()
    Set-I32 $chained 0 8
    Assert-Rejected $chained 106
    [byte[]]$odd = $valid.Clone()
    Set-I32 $odd 60 1
    Assert-Rejected $odd 106
    [byte[]]$tooLong = [byte[]]::new(616)
    Set-I32 $tooLong 60 512
    Assert-Rejected $tooLong 616
    [byte[]]$pastReturned = $valid.Clone()
    Set-I32 $pastReturned 60 4
    Assert-Rejected $pastReturned 106
    [byte[]]$emptyName = $valid.Clone()
    Set-I32 $emptyName 60 0
    Assert-Rejected $emptyName 104
}
elseif ($Mode -ceq 'Enumerate') {
    $assertAbi = $type.GetMethod('AssertAbi')
    $enumerate = $type.GetMethod('EnumerateDirectory')
    [void]$assertAbi.Invoke($null, @())
    $handle = [IntPtr]::Zero
    try {
        $handle = [IntPtr]$open.Invoke(
            $null,
            [object[]]@($FixturePath, $true, [UInt32]0x00020081, [UInt32]1)
        )
        for ($iteration = 0; $iteration -lt 10; $iteration++) {
            $entries = @($enumerate.Invoke($null, [object[]]@($handle)))
            $names = [string]::Join(',', @($entries | ForEach-Object { $_.Name }))
            if ($names -cne $ExpectedNames) {
                throw ('ENUMERATION_DRIFT:' + $names)
            }
        }
    }
    finally {
        if ($handle -ne [IntPtr]::Zero) { Close-Required $handle }
    }
}
else {
    $read = $type.GetMethod('ReadExactBytes')
    $inspect = $type.GetMethod('InspectFile')
    function Assert-ConflictingOpenDenied {
        param([UInt32]$DesiredAccess)
        $unexpected = [IntPtr]::Zero
        $denied = $false
        try {
            $unexpected = [IntPtr]$open.Invoke(
                $null,
                [object[]]@($FixturePath, $false, $DesiredAccess, [UInt32]7)
            )
        }
        catch { $denied = $true }
        if ($unexpected -ne [IntPtr]::Zero) {
            Close-Required $unexpected
            throw 'CONFLICTING_OPEN_SUCCEEDED'
        }
        if (-not $denied) { throw 'CONFLICTING_OPEN_WAS_NOT_REJECTED' }
    }

    $first = [IntPtr]::Zero
    $second = [IntPtr]::Zero
    try {
        [UInt32]$readAccess = 0x00120081
        [UInt32]$shareRead = 1
        $first = [IntPtr]$open.Invoke(
            $null,
            [object[]]@($FixturePath, $false, $readAccess, $shareRead)
        )
        $before = $inspect.Invoke($null, [object[]]@($first))
        [byte[]]$readOne = $read.Invoke($null, [object[]]@($first, 65536))
        Assert-ConflictingOpenDenied ([UInt32]2)
        Assert-ConflictingOpenDenied ([UInt32]0x00010000)

        $second = [IntPtr]$open.Invoke(
            $null,
            [object[]]@($FixturePath, $false, $readAccess, $shareRead)
        )
        [byte[]]$readTwo = $read.Invoke($null, [object[]]@($second, 65536))
        Assert-ConflictingOpenDenied ([UInt32]2)
        Assert-ConflictingOpenDenied ([UInt32]0x00010000)
        [byte[]]$readThree = $read.Invoke($null, [object[]]@($first, 65536))
        $firstFinal = $inspect.Invoke($null, [object[]]@($first))
        $secondFinal = $inspect.Invoke($null, [object[]]@($second))

        $one = [Convert]::ToBase64String($readOne)
        if (
            $one -cne [Convert]::ToBase64String($readTwo) -or
            $one -cne [Convert]::ToBase64String($readThree) -or
            [string]$before.FileId128 -cne [string]$firstFinal.FileId128 -or
            [string]$before.FileId128 -cne [string]$secondFinal.FileId128 -or
            [string]$before.VolumeSerial64 -cne [string]$firstFinal.VolumeSerial64 -or
            [string]$before.VolumeSerial64 -cne [string]$secondFinal.VolumeSerial64 -or
            [string]$before.FinalGuidPath -cne [string]$firstFinal.FinalGuidPath -or
            [string]$before.FinalGuidPath -cne [string]$secondFinal.FinalGuidPath
        ) { throw 'THREE_READ_IDENTITY_STABILITY_FAILED' }
    }
    finally {
        if ($second -ne [IntPtr]::Zero) { Close-Required $second }
        if ($first -ne [IntPtr]::Zero) { Close-Required $first }
    }
}

[Console]::Out.WriteLine('PASS')
