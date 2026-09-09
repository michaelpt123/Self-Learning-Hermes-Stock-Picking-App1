[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$PythonExecutable,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$PythonExecutableSha256,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$LauncherPath,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$LauncherSha256,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$ProcessArguments,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$WorkingDirectory,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$ProfileSha256,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[A-F0-9]{64}$')]
    [string]$DiagnosticToken
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$diagnosticStage = 'CONTROLLER_ENTRY'
$diagnosticState = [ordered]@{
    Directory = $null
    Slot = $null
    ChildExitCode = $null
    ChildStarted = $false
    ChildReconciled = $false
    LauncherReservationsBefore = @($false, $false, $false)
    LauncherTerminalsBefore = @($false, $false, $false)
    TerminalReason = 'CONTROLLER_FAILURE'
}

function Test-IRR1DirectDirectory {
    param([Parameter(Mandatory = $true)][string]$Path)

    try {
        $boundary = [System.IO.Path]::GetFullPath($WorkingDirectory)
        $candidate = [System.IO.Path]::GetFullPath($Path)
        $boundaryPrefix = $boundary.TrimEnd(
            [System.IO.Path]::DirectorySeparatorChar
        ) + [System.IO.Path]::DirectorySeparatorChar
        if (
            $candidate -ine $boundary -and
            -not $candidate.StartsWith(
                $boundaryPrefix,
                [System.StringComparison]::OrdinalIgnoreCase
            )
        ) {
            return $false
        }
        while ($true) {
            if (-not [System.IO.Directory]::Exists($candidate)) {
                return $false
            }
            $attributes = [System.IO.File]::GetAttributes($candidate)
            if (
                ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::Directory) -eq 0
            ) {
                return $false
            }
            if ($candidate -ieq $boundary) {
                return $true
            }
            $candidate = [System.IO.Path]::GetDirectoryName($candidate)
        }
    }
    catch {
        return $false
    }
}

function Get-IRR1FilePresence {
    param([Parameter(Mandatory = $true)][string]$Path)

    try {
        [void][System.IO.File]::GetAttributes($Path)
        return $true
    }
    catch [System.IO.FileNotFoundException] {
        return $false
    }
    catch [System.IO.DirectoryNotFoundException] {
        return $false
    }
}

function ConvertTo-IRR1DiagnosticBytes {
    param(
        [Parameter(Mandatory = $true)][string]$DiagnosticEvent,
        [Parameter(Mandatory = $true)][string]$DiagnosticStatus,
        [Parameter(Mandatory = $true)][string]$Reason
    )

    $allowedEvents = @('RESERVED', 'CHILD_STARTED', 'STDIN_CLOSED', 'TERMINAL')
    $allowedStatuses = @('STARTED', 'PASS', 'FAIL')
    $allowedReasons = @(
        'NONE',
        'CONTROLLER_FAILURE',
        'CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL',
        'CHILD_FAILED_WITHOUT_LAUNCHER_TERMINAL',
        'CHILD_FAILED_SEE_LAUNCHER_TERMINAL',
        'CHILD_FAILURE_JOURNAL_UNKNOWN'
    )
    $allowedStages = @(
        'CONTROLLER_ENTRY',
        'JOURNAL_BASELINE',
        'PYTHON_OPEN',
        'PYTHON_HASH',
        'LAUNCHER_READ',
        'LAUNCHER_HASH',
        'PROCESS_PROFILE',
        'PROCESS_START',
        'POST_START_PYTHON_HASH',
        'STDIN_TRANSFER',
        'STDIN_CLOSED',
        'CHILD_WAIT',
        'CHILD_EXIT'
    )
    if (
        $DiagnosticEvent -cnotin $allowedEvents -or
        $DiagnosticStatus -cnotin $allowedStatuses -or
        $Reason -cnotin $allowedReasons -or
        $diagnosticStage -cnotin $allowedStages
    ) {
        throw 'IR-R1 diagnostic enum is invalid'
    }

    $record = [ordered]@{
        schema_version = 'mrie.ir_r1_diagnostic.v2'
        writer = 'CONTROLLER'
        diagnostic_token = $DiagnosticToken
        slot = $diagnosticState.Slot
        event = $DiagnosticEvent
        stage = $diagnosticStage
        status = $DiagnosticStatus
        reason = $Reason
        failure_detail = 'NONE'
        child_exit_code = $diagnosticState.ChildExitCode
        contact_evidence = 'ATTEMPT_LEDGER_ONLY'
    }
    $recordBytes = [System.Text.UTF8Encoding]::new($false).GetBytes(
        ($record | ConvertTo-Json -Compress)
    )
    if ($recordBytes.Length -gt 2048) {
        throw 'IR-R1 diagnostic record exceeds its byte bound'
    }
    return $recordBytes
}

function Write-IRR1CreateNewRecord {
    param(
        [Parameter(Mandatory = $true)][string]$RecordPath,
        [Parameter(Mandatory = $true)][byte[]]$RecordBytes
    )

    $recordDirectory = [System.IO.Path]::GetDirectoryName($RecordPath)
    if (-not (Test-IRR1DirectDirectory -Path $recordDirectory)) {
        throw 'IR-R1 diagnostic record parent is unavailable'
    }
    $recordStream = $null
    try {
        $recordStream = [System.IO.File]::Open(
            $RecordPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::Read
        )
        $recordStream.Write($RecordBytes, 0, $RecordBytes.Length)
        $recordStream.Flush($true)
    }
    finally {
        if ($null -ne $recordStream) {
            $recordStream.Dispose()
        }
        if (-not (Test-IRR1DirectDirectory -Path $recordDirectory)) {
            throw 'IR-R1 diagnostic record parent changed'
        }
    }
}

function Initialize-IRR1DiagnosticSlot {
    $resolvedWorkingDirectory = [System.IO.Path]::GetFullPath($WorkingDirectory)
    if (-not (Test-IRR1DirectDirectory -Path $resolvedWorkingDirectory)) {
        throw 'IR-R1 diagnostic root is unavailable'
    }
    $reportsDirectory = [System.IO.Path]::Combine($resolvedWorkingDirectory, 'reports')
    if (-not (Test-IRR1DirectDirectory -Path $reportsDirectory)) {
        throw 'IR-R1 diagnostic reports directory is unavailable'
    }
    $diagnosticRoot = [System.IO.Path]::Combine(
        $reportsDirectory,
        'ir-r1-runtime-diagnostics'
    )
    if (-not [System.IO.Directory]::Exists($diagnosticRoot)) {
        [System.IO.Directory]::CreateDirectory($diagnosticRoot) | Out-Null
    }
    if (-not (Test-IRR1DirectDirectory -Path $diagnosticRoot)) {
        throw 'IR-R1 diagnostic namespace is unavailable'
    }
    $diagnosticState.Directory = [System.IO.Path]::Combine(
        $diagnosticRoot,
        $DiagnosticToken
    )
    if (-not [System.IO.Directory]::Exists($diagnosticState.Directory)) {
        [System.IO.Directory]::CreateDirectory($diagnosticState.Directory) | Out-Null
    }
    if (-not (Test-IRR1DirectDirectory -Path $diagnosticState.Directory)) {
        throw 'IR-R1 diagnostic run namespace is unavailable'
    }

    foreach ($slot in 1..3) {
        $diagnosticState.Slot = $slot
        $reservationPath = [System.IO.Path]::Combine(
            $diagnosticState.Directory,
            ('controller-{0:D2}-reserved.json' -f $slot)
        )
        $reservationBytes = ConvertTo-IRR1DiagnosticBytes `
            -DiagnosticEvent 'RESERVED' `
            -DiagnosticStatus 'STARTED' `
            -Reason 'NONE'
        try {
            Write-IRR1CreateNewRecord `
                -RecordPath $reservationPath `
                -RecordBytes $reservationBytes
            return
        }
        catch [System.IO.IOException] {
            $diagnosticState.Slot = $null
        }
    }
    throw 'IR-R1 diagnostic slots are exhausted'
}

function Write-IRR1ControllerMarker {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('child-started', 'stdin-closed', 'terminal')]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [ValidateSet('CHILD_STARTED', 'STDIN_CLOSED', 'TERMINAL')]
        [string]$DiagnosticEvent,
        [Parameter(Mandatory = $true)]
        [ValidateSet('STARTED', 'PASS', 'FAIL')]
        [string]$DiagnosticStatus,
        [Parameter(Mandatory = $true)]
        [ValidateSet(
            'NONE',
            'CONTROLLER_FAILURE',
            'CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL',
            'CHILD_FAILED_WITHOUT_LAUNCHER_TERMINAL',
            'CHILD_FAILED_SEE_LAUNCHER_TERMINAL',
            'CHILD_FAILURE_JOURNAL_UNKNOWN'
        )]
        [string]$Reason
    )

    if ($null -eq $diagnosticState.Directory -or $null -eq $diagnosticState.Slot) {
        throw 'IR-R1 diagnostic slot was not reserved'
    }
    $recordPath = [System.IO.Path]::Combine(
        $diagnosticState.Directory,
        ('controller-{0:D2}-{1}.json' -f $diagnosticState.Slot, $Name)
    )
    $recordBytes = ConvertTo-IRR1DiagnosticBytes `
        -DiagnosticEvent $DiagnosticEvent `
        -DiagnosticStatus $DiagnosticStatus `
        -Reason $Reason
    Write-IRR1CreateNewRecord -RecordPath $recordPath -RecordBytes $recordBytes
}

function Write-IRR1BestEffortControllerMarker {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('child-started', 'stdin-closed', 'terminal')]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [ValidateSet('CHILD_STARTED', 'STDIN_CLOSED', 'TERMINAL')]
        [string]$DiagnosticEvent,
        [Parameter(Mandatory = $true)]
        [ValidateSet('STARTED', 'PASS', 'FAIL')]
        [string]$DiagnosticStatus,
        [Parameter(Mandatory = $true)]
        [ValidateSet(
            'NONE',
            'CONTROLLER_FAILURE',
            'CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL',
            'CHILD_FAILED_WITHOUT_LAUNCHER_TERMINAL',
            'CHILD_FAILED_SEE_LAUNCHER_TERMINAL',
            'CHILD_FAILURE_JOURNAL_UNKNOWN'
        )]
        [string]$Reason
    )

    try {
        Write-IRR1ControllerMarker `
            -Name $Name `
            -DiagnosticEvent $DiagnosticEvent `
            -DiagnosticStatus $DiagnosticStatus `
            -Reason $Reason
    }
    catch {
    }
}

function Stop-IRR1StartedChild {
    if (
        $null -eq $childProcess -or
        -not $diagnosticState.ChildStarted -or
        $diagnosticState.ChildReconciled
    ) {
        return
    }
    try {
        $childProcess.StandardInput.Close()
    }
    catch {
    }
    try {
        if (-not $childProcess.HasExited) {
            $childProcess.Kill()
        }
    }
    catch {
    }
    $childProcess.WaitForExit()
    $diagnosticState.ChildExitCode = $childProcess.ExitCode
    $diagnosticState.ChildReconciled = $true
}

function Save-IRR1LauncherJournalBaseline {
    if (-not (Test-IRR1DirectDirectory -Path $diagnosticState.Directory)) {
        throw 'IR-R1 diagnostic run namespace changed'
    }
    foreach ($slot in 1..3) {
        $diagnosticState.LauncherReservationsBefore[$slot - 1] = Get-IRR1FilePresence -Path (
            [System.IO.Path]::Combine(
                $diagnosticState.Directory,
                ('launcher-{0:D2}-reserved.json' -f $slot)
            )
        )
        $diagnosticState.LauncherTerminalsBefore[$slot - 1] = Get-IRR1FilePresence -Path (
            [System.IO.Path]::Combine(
                $diagnosticState.Directory,
                ('launcher-{0:D2}-terminal.json' -f $slot)
            )
        )
    }
}

function Get-IRR1ChildFailureReason {
    try {
        if (-not (Test-IRR1DirectDirectory -Path $diagnosticState.Directory)) {
            throw 'IR-R1 diagnostic run namespace changed'
        }
        $newReservation = $false
        $newTerminal = $false
        foreach ($slot in 1..3) {
            $reservationAfter = Get-IRR1FilePresence -Path (
                [System.IO.Path]::Combine(
                    $diagnosticState.Directory,
                    ('launcher-{0:D2}-reserved.json' -f $slot)
                )
            )
            if (
                -not $diagnosticState.LauncherReservationsBefore[$slot - 1] -and
                $reservationAfter
            ) {
                $newReservation = $true
                $terminalAfter = Get-IRR1FilePresence -Path (
                    [System.IO.Path]::Combine(
                        $diagnosticState.Directory,
                        ('launcher-{0:D2}-terminal.json' -f $slot)
                    )
                )
                if (
                    -not $diagnosticState.LauncherTerminalsBefore[$slot - 1] -and
                    $terminalAfter
                ) {
                    $newTerminal = $true
                }
            }
        }
        if ($newTerminal) {
            return 'CHILD_FAILED_SEE_LAUNCHER_TERMINAL'
        }
        if ($newReservation) {
            return 'CHILD_FAILED_WITHOUT_LAUNCHER_TERMINAL'
        }
        return 'CHILD_FAILED_BEFORE_LAUNCHER_JOURNAL'
    }
    catch {
        return 'CHILD_FAILURE_JOURNAL_UNKNOWN'
    }
}

$pythonStream = $null
$childProcess = $null
try {
    Initialize-IRR1DiagnosticSlot
    $diagnosticStage = 'JOURNAL_BASELINE'
    Save-IRR1LauncherJournalBaseline
    $diagnosticStage = 'PYTHON_OPEN'
    $pythonStream = [System.IO.File]::Open(
        $PythonExecutable,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $diagnosticStage = 'PYTHON_HASH'
    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    try {
        $observedPythonSha256 = (
            [System.BitConverter]::ToString($sha256.ComputeHash($pythonStream))
        ).Replace('-', '')
    }
    finally {
        $sha256.Dispose()
    }
    if ($observedPythonSha256 -cne $PythonExecutableSha256) {
        throw 'IR-R1 python hash'
    }
    $pythonStream.Position = 0

    $diagnosticStage = 'LAUNCHER_READ'
    $launcherBytes = [System.IO.File]::ReadAllBytes($LauncherPath)
    $diagnosticStage = 'LAUNCHER_HASH'
    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    try {
        $observedLauncherSha256 = (
            [System.BitConverter]::ToString($sha256.ComputeHash($launcherBytes))
        ).Replace('-', '')
    }
    finally {
        $sha256.Dispose()
    }
    if ($observedLauncherSha256 -cne $LauncherSha256) {
        throw 'IR-R1 launcher hash'
    }

    $diagnosticStage = 'PROCESS_PROFILE'
    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $PythonExecutable
    $startInfo.Arguments = $ProcessArguments
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $false
    $startInfo.LoadUserProfile = $false
    $startInfo.RedirectStandardInput = $true
    $childEnvironment = $startInfo.EnvironmentVariables
    $childEnvironment.Clear()
    $windowsRoot = [System.IO.Directory]::GetParent(
        [System.Environment]::SystemDirectory
    ).FullName
    $childEnvironment['SystemRoot'] = $windowsRoot
    $childEnvironment['WINDIR'] = $windowsRoot
    $childEnvironment['MRIE_IR_R1_BOOTSTRAP_PROFILE_SHA256'] = $ProfileSha256

    $childProcess = [System.Diagnostics.Process]::new()
    $childProcess.StartInfo = $startInfo
    $diagnosticStage = 'PROCESS_START'
    if (-not $childProcess.Start()) {
        throw 'IR-R1 start'
    }
    $diagnosticState.ChildStarted = $true
    Write-IRR1BestEffortControllerMarker `
        -Name 'child-started' `
        -DiagnosticEvent 'CHILD_STARTED' `
        -DiagnosticStatus 'STARTED' `
        -Reason 'NONE'

    $diagnosticStage = 'POST_START_PYTHON_HASH'
    $pythonStream.Position = 0
    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    try {
        $postStartPythonSha256 = (
            [System.BitConverter]::ToString($sha256.ComputeHash($pythonStream))
        ).Replace('-', '')
    }
    finally {
        $sha256.Dispose()
    }
    if ($postStartPythonSha256 -cne $PythonExecutableSha256) {
        throw 'IR-R1 python drift'
    }

    $diagnosticStage = 'STDIN_TRANSFER'
    $childProcess.StandardInput.BaseStream.Write(
        $launcherBytes,
        0,
        $launcherBytes.Length
    )
    $childProcess.StandardInput.BaseStream.Flush()
    $childProcess.StandardInput.Close()
    $diagnosticStage = 'STDIN_CLOSED'
    Write-IRR1BestEffortControllerMarker `
        -Name 'stdin-closed' `
        -DiagnosticEvent 'STDIN_CLOSED' `
        -DiagnosticStatus 'STARTED' `
        -Reason 'NONE'

    $diagnosticStage = 'CHILD_WAIT'
    $childProcess.WaitForExit()
    $diagnosticState.ChildReconciled = $true
    $diagnosticStage = 'CHILD_EXIT'
    $diagnosticState.ChildExitCode = $childProcess.ExitCode
    if ($diagnosticState.ChildExitCode -ne 0) {
        $diagnosticState.TerminalReason = Get-IRR1ChildFailureReason
        throw "IR-R1 launcher exited $($diagnosticState.ChildExitCode)"
    }
    Write-IRR1BestEffortControllerMarker `
        -Name 'terminal' `
        -DiagnosticEvent 'TERMINAL' `
        -DiagnosticStatus 'PASS' `
        -Reason 'NONE'
}
catch {
    Stop-IRR1StartedChild
    if ($null -ne $diagnosticState.Slot) {
        Write-IRR1BestEffortControllerMarker `
            -Name 'terminal' `
            -DiagnosticEvent 'TERMINAL' `
            -DiagnosticStatus 'FAIL' `
            -Reason $diagnosticState.TerminalReason
    }
    throw
}
finally {
    Stop-IRR1StartedChild
    if ($null -ne $childProcess) {
        try {
            $childProcess.StandardInput.Close()
        }
        catch {
        }
        $childProcess.Dispose()
    }
    if ($null -ne $pythonStream) {
        $pythonStream.Dispose()
    }
}
