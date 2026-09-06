#requires -Version 7.4

[CmdletBinding()]
param(
    [ValidateSet('Validate', 'Run', 'Elevated', 'MappedChild', 'ReaderChild')]
    [string] $Mode = 'Run',

    [ValidatePattern('^vhdx-synthetic-[0-9]{8}t[0-9]{6}z-[0-9a-f]{8}$')]
    [string] $RunId,

    [string] $RequestPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$script:ExpectedProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$script:PrototypeDataRoot = Join-Path $script:ExpectedProjectRoot 'data\quarantine\vhdx-prototype'
$script:PrototypeReportRoot = Join-Path $script:ExpectedProjectRoot 'reports\prototypes\phase3b-vhdx'
$script:Utf8NoBom = [Text.UTF8Encoding]::new($false)
$script:NativeLoaded = $false
$script:Results = [Collections.Generic.List[object]]::new()
$script:Facts = [ordered]@{}
$script:CoreFailure = $false
$script:ProofIncomplete = $false
$script:MutationForms = [ordered]@{
    create = 'file-write-all-text:create:x:utf8-no-bom:v1'
    overwrite = 'file-write-all-text:overwrite:x:utf8-no-bom:v1'
    append = 'file-append-all-text:x:utf8-no-bom:v1'
    truncate = 'file-open:truncate-write:v1'
    rename = 'file-move:new-name:v1'
    delete = 'file-delete:v1'
    hardlink = 'new-item:hardlink:v1'
    ads = 'file-write-all-text:ads-hostile:x:utf8-no-bom:v1'
    attributes = 'file-set-attributes:archive-hidden:v1'
    dacl = 'set-acl:synthetic-dacl-v1'
    owner = 'set-acl:synthetic-owner-current-user-v1'
}

function Get-ProjectRoot {
    $root = [IO.Path]::GetFullPath((Split-Path (Split-Path $PSScriptRoot -Parent) -Parent))
    if (-not $root.Equals($script:ExpectedProjectRoot, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Prototype root mismatch: $root"
    }
    return $root
}

function Assert-ContainedPath {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Parent,
        [switch] $AllowParent
    )

    $full = [IO.Path]::GetFullPath($Path)
    $parentFull = [IO.Path]::GetFullPath($Parent).TrimEnd('\')
    $isParent = $full.Equals($parentFull, [StringComparison]::OrdinalIgnoreCase)
    $isChild = $full.StartsWith("$parentFull\", [StringComparison]::OrdinalIgnoreCase)
    if ((-not $isChild) -and (-not ($AllowParent -and $isParent))) {
        throw "Path escapes the authorized prototype subtree: $full"
    }
    if ($full.Contains('\data\raw\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Historical raw paths are forbidden in this prototype: $full"
    }
    return $full
}

function Assert-ExactPath {
    param(
        [Parameter(Mandatory)] [string] $Observed,
        [Parameter(Mandatory)] [string] $Expected,
        [Parameter(Mandatory)] [string] $Label
    )

    $observedFull = [IO.Path]::GetFullPath($Observed)
    $expectedFull = [IO.Path]::GetFullPath($Expected)
    if (-not $observedFull.Equals($expectedFull, [StringComparison]::OrdinalIgnoreCase)) {
        throw "$Label path mismatch. Expected '$expectedFull'; observed '$observedFull'."
    }
    return $expectedFull
}

function Assert-NoExistingReparseComponent {
    param([Parameter(Mandatory)] [string] $Path)

    $projectRoot = Get-ProjectRoot
    $cursor = [IO.Path]::GetFullPath($Path)
    while ($cursor.StartsWith($projectRoot, [StringComparison]::OrdinalIgnoreCase)) {
        if (Test-Path -LiteralPath $cursor) {
            $item = Get-Item -LiteralPath $cursor -Force
            if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw "Reparse component is forbidden: $cursor"
            }
        }
        if ($cursor.Equals($projectRoot, [StringComparison]::OrdinalIgnoreCase)) {
            break
        }
        $next = Split-Path $cursor -Parent
        if ($next -eq $cursor) {
            throw "Could not walk prototype ancestry safely: $cursor"
        }
        $cursor = $next
    }
}

function Get-ReparseEntriesWithoutFollowing {
    param([Parameter(Mandatory)] [string] $Root)

    $found = [Collections.Generic.List[string]]::new()
    $pending = [Collections.Generic.Stack[string]]::new()
    $pending.Push([IO.Path]::GetFullPath($Root))
    while ($pending.Count -gt 0) {
        $directory = $pending.Pop()
        foreach ($entry in @(Get-ChildItem -LiteralPath $directory -Force)) {
            if (($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                $found.Add($entry.FullName)
            }
            elseif ($entry.PSIsContainer) {
                $pending.Push($entry.FullName)
            }
        }
    }
    return @($found)
}

function Get-RunPaths {
    param([Parameter(Mandatory)] [string] $ValidatedRunId)

    $runRoot = Assert-ContainedPath -Path (Join-Path $script:PrototypeDataRoot $ValidatedRunId) -Parent $script:PrototypeDataRoot
    $reportRoot = Assert-ContainedPath -Path (Join-Path $script:PrototypeReportRoot $ValidatedRunId) -Parent $script:PrototypeReportRoot
    return [ordered]@{
        RunRoot = $runRoot
        ReportRoot = $reportRoot
        Builder = Join-Path $runRoot 'builder'
        Custody = Join-Path $runRoot 'custody'
        Adversary = Join-Path $runRoot 'adversary'
        Control = Join-Path $runRoot 'control'
        Catalog = Join-Path $runRoot 'catalog'
        BuildMount = Join-Path $runRoot 'mount-build'
        ReadOnlyMount = Join-Path $runRoot 'mount-readonly'
        Result = Join-Path $reportRoot 'result.json'
        MappingRequest = Join-Path $runRoot 'control\mapping-request.json'
        ReaderRequest = Join-Path $runRoot 'control\reader-request.json'
        ReaderLaunch = Join-Path $runRoot 'control\reader-launch.json'
        ReaderFailure = Join-Path $runRoot 'control\reader-failure.json'
    }
}

function Write-AtomicJson {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [object] $Value
    )

    $parent = Split-Path $Path -Parent
    [IO.Directory]::CreateDirectory($parent) | Out-Null
    $temporary = "$Path.$PID.tmp"
    [IO.File]::WriteAllText($temporary, ($Value | ConvertTo-Json -Depth 32), $script:Utf8NoBom)
    [IO.File]::Move($temporary, $Path, $false)
}

function Write-Signal {
    param([Parameter(Mandatory)] [string] $Path)
    [IO.File]::WriteAllText($Path, ([DateTimeOffset]::UtcNow.ToString('O')), $script:Utf8NoBom)
}

function Wait-ForPath {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [int] $TimeoutSeconds = 45
    )

    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-Path -LiteralPath $Path)) {
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw "Timed out waiting for: $Path"
        }
        Start-Sleep -Milliseconds 100
    }
}

function Wait-ForPathOrFailedResult {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $ResultPath,
        [Parameter(Mandatory)] [string] $Label,
        [int] $TimeoutSeconds = 45
    )

    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-Path -LiteralPath $Path)) {
        if (Test-Path -LiteralPath $ResultPath) {
            $earlyResult = Get-Content -LiteralPath $ResultPath -Raw | ConvertFrom-Json
            $resultProperties = @($earlyResult.PSObject.Properties.Name)
            if ('succeeded' -in $resultProperties -and -not [bool]$earlyResult.succeeded) {
                $failureContext = [Collections.Generic.List[string]]::new()
                if ('phase' -in $resultProperties) { $failureContext.Add("phase=$($earlyResult.phase)") }
                if ('hresult' -in $resultProperties) { $failureContext.Add("hresult=$($earlyResult.hresult)") }
                $contextText = if ($failureContext.Count -gt 0) { ' (' + ($failureContext -join ', ') + ')' } else { '' }
                throw ('{0} failed before readiness{1}: {2}: {3}' -f $Label, $contextText, $earlyResult.errorType, $earlyResult.message)
            }
            throw "$Label produced a result before its readiness signal."
        }
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw "Timed out waiting for: $Path"
        }
        Start-Sleep -Milliseconds 100
    }
}

function Wait-ForPathOrStop {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $StopPath,
        [int] $TimeoutSeconds = 45
    )

    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-Path -LiteralPath $Path)) {
        if (Test-Path -LiteralPath $StopPath) {
            return $false
        }
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw "Timed out waiting for: $Path"
        }
        Start-Sleep -Milliseconds 100
    }
    return $true
}

function Wait-ForCounterGreater {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [int] $Minimum,
        [string] $FailedResultPath,
        [string] $Label = 'Counter producer',
        [int] $TimeoutSeconds = 20
    )

    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($true) {
        if (-not [string]::IsNullOrWhiteSpace($FailedResultPath) -and (Test-Path -LiteralPath $FailedResultPath)) {
            $failure = Get-Content -LiteralPath $FailedResultPath -Raw | ConvertFrom-Json
            throw ('{0} failed while waiting for the counter (phase={1}, hresult={2}): {3}: {4}' -f $Label, $failure.phase, $failure.hresult, $failure.errorType, $failure.message)
        }
        if (Test-Path -LiteralPath $Path) {
            $text = [IO.File]::ReadAllText($Path, $script:Utf8NoBom)
            $observed = 0
            if ([int]::TryParse($text, [ref]$observed) -and $observed -gt $Minimum) {
                return $observed
            }
        }
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw "Timed out waiting for race counter greater than $Minimum at $Path"
        }
        Start-Sleep -Milliseconds 20
    }
}

function Wait-ForProcessExit {
    param(
        [Parameter(Mandatory)] [int] $ProcessId,
        [int] $TimeoutSeconds = 20
    )

    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($true) {
        $process = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
        if ($null -eq $process) {
            return
        }
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw "Timed out waiting for child process $ProcessId to exit."
        }
        Start-Sleep -Milliseconds 50
    }
}

function Stop-ExactOwnedProcess {
    param(
        [Parameter(Mandatory)] [Diagnostics.Process] $Process,
        [Parameter(Mandatory)] [DateTime] $ExpectedStartTime,
        [int] $JoinSeconds = 30
    )

    $Process.Refresh()
    if ($Process.HasExited) { return }
    if ($Process.WaitForExit($JoinSeconds * 1000)) { return }
    $current = Get-Process -Id $Process.Id -ErrorAction Stop
    if ($current.StartTime.ToUniversalTime() -ne $ExpectedStartTime.ToUniversalTime()) {
        throw "Refusing to terminate reused process ID $($Process.Id)."
    }
    $Process.Kill($true)
    if (-not $Process.WaitForExit(15000)) {
        throw "Exact owned process $($Process.Id) did not exit after termination."
    }
}

function Add-ProbeResult {
    param(
        [Parameter(Mandatory)] [string] $Id,
        [Parameter(Mandatory)] [ValidateSet('PASS', 'FAIL', 'BLOCKED', 'NOT_EXECUTED', 'INFO')] [string] $Status,
        [Parameter(Mandatory)] [string] $Summary,
        [object] $Evidence,
        [switch] $Core
    )

    $script:Results.Add([ordered]@{
            id = $Id
            status = $Status
            core = [bool]$Core
            summary = $Summary
            evidence = $Evidence
        })
    if ($Core -and $Status -eq 'FAIL') {
        $script:CoreFailure = $true
    }
    if ($Status -in @('BLOCKED', 'NOT_EXECUTED')) {
        $script:ProofIncomplete = $true
    }
}

function Test-IsAdministrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Import-NativePrototypeApi {
    param([string] $TemporaryRoot)

    if ($script:NativeLoaded) {
        return
    }

    if ([string]::IsNullOrWhiteSpace($TemporaryRoot)) {
        throw 'A project-local native-compilation temporary root is required.'
    }

    $temporary = Assert-ContainedPath -Path $TemporaryRoot -Parent $script:PrototypeDataRoot
    [IO.Directory]::CreateDirectory($temporary) | Out-Null
    Assert-NoExistingReparseComponent -Path $temporary
    $originalTemp = $env:TEMP
    $originalTmp = $env:TMP
    try {
        $env:TEMP = $temporary
        $env:TMP = $temporary
        Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace MrieVhdxPrototype
{
    public static class NativePrivilege
    {
        private const uint TOKEN_ADJUST_PRIVILEGES = 0x0020;
        private const uint TOKEN_QUERY = 0x0008;
        private const uint SE_PRIVILEGE_ENABLED = 0x00000002;
        private const int ERROR_NOT_ALL_ASSIGNED = 1300;

        [StructLayout(LayoutKind.Sequential)]
        private struct LUID
        {
            public uint LowPart;
            public int HighPart;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct TOKEN_PRIVILEGES
        {
            public uint PrivilegeCount;
            public LUID Luid;
            public uint Attributes;
        }

        [DllImport("kernel32.dll")]
        private static extern IntPtr GetCurrentProcess();

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool OpenProcessToken(IntPtr process, uint desiredAccess, out SafeFileHandle token);

        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool LookupPrivilegeValueW(string systemName, string name, out LUID luid);

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool AdjustTokenPrivileges(
            SafeFileHandle token,
            [MarshalAs(UnmanagedType.Bool)] bool disableAll,
            ref TOKEN_PRIVILEGES newState,
            uint bufferLength,
            IntPtr previousState,
            IntPtr returnLength);

        public static void Enable(string name)
        {
            SafeFileHandle token;
            if (!OpenProcessToken(GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, out token))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "OpenProcessToken failed");
            using (token)
            {
                LUID luid;
                if (!LookupPrivilegeValueW(null, name, out luid))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "LookupPrivilegeValueW failed for " + name);
                TOKEN_PRIVILEGES privileges = new TOKEN_PRIVILEGES
                {
                    PrivilegeCount = 1,
                    Luid = luid,
                    Attributes = SE_PRIVILEGE_ENABLED
                };
                Marshal.SetLastPInvokeError(0);
                if (!AdjustTokenPrivileges(token, false, ref privileges, 0, IntPtr.Zero, IntPtr.Zero))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "AdjustTokenPrivileges failed for " + name);
                int error = Marshal.GetLastWin32Error();
                if (error == ERROR_NOT_ALL_ASSIGNED)
                    throw new Win32Exception(error, "Token does not contain " + name);
                if (error != 0)
                    throw new Win32Exception(error, "AdjustTokenPrivileges returned an error for " + name);
            }
        }
    }

    public sealed class FileIdentityRecord
    {
        public uint FileAttributes { get; set; }
        public uint VolumeSerialNumber { get; set; }
        public ulong FileId { get; set; }
        public uint LinkCount { get; set; }
        public long Length { get; set; }
    }

    public static class NativeFile
    {
        private const uint GENERIC_READ = 0x80000000;
        private const uint READ_CONTROL = 0x00020000;
        private const uint FILE_SHARE_READ = 0x00000001;
        private const uint FILE_SHARE_WRITE = 0x00000002;
        private const uint FILE_SHARE_DELETE = 0x00000004;
        private const uint OPEN_EXISTING = 3;
        private const uint FILE_ATTRIBUTE_NORMAL = 0x00000080;
        private const uint FILE_FLAG_BACKUP_SEMANTICS = 0x02000000;
        private const uint FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000;

        [StructLayout(LayoutKind.Sequential)]
        private struct FILETIME
        {
            public uint Low;
            public uint High;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct BY_HANDLE_FILE_INFORMATION
        {
            public uint FileAttributes;
            public FILETIME CreationTime;
            public FILETIME LastAccessTime;
            public FILETIME LastWriteTime;
            public uint VolumeSerialNumber;
            public uint FileSizeHigh;
            public uint FileSizeLow;
            public uint NumberOfLinks;
            public uint FileIndexHigh;
            public uint FileIndexLow;
        }

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern SafeFileHandle CreateFileW(
            string fileName,
            uint desiredAccess,
            uint shareMode,
            IntPtr securityAttributes,
            uint creationDisposition,
            uint flagsAndAttributes,
            IntPtr templateFile);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool GetFileInformationByHandle(
            SafeFileHandle file,
            out BY_HANDLE_FILE_INFORMATION information);

        private static SafeFileHandle Open(string path, uint desiredAccess, uint shareMode)
        {
            SafeFileHandle handle = CreateFileW(
                path,
                desiredAccess,
                shareMode,
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_ATTRIBUTE_NORMAL,
                IntPtr.Zero);
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error, "CreateFileW failed for " + path);
            }
            return handle;
        }

        public static SafeFileHandle OpenGuard(string path)
        {
            return Open(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ);
        }

        public static SafeFileHandle OpenDirectoryGuard(string path)
        {
            SafeFileHandle handle = CreateFileW(
                path,
                READ_CONTROL,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                IntPtr.Zero);
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error, "Opening directory guard failed for " + path);
            }
            return handle;
        }

        public static FileIdentityRecord IdentityFromPath(string path)
        {
            using (SafeFileHandle handle = Open(
                path,
                GENERIC_READ,
                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE))
            {
                return IdentityFromHandle(handle);
            }
        }

        public static FileIdentityRecord IdentityFromHandle(SafeFileHandle handle)
        {
            BY_HANDLE_FILE_INFORMATION information;
            if (!GetFileInformationByHandle(handle, out information))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error(), "GetFileInformationByHandle failed");
            }
            return new FileIdentityRecord
            {
                FileAttributes = information.FileAttributes,
                VolumeSerialNumber = information.VolumeSerialNumber,
                FileId = ((ulong)information.FileIndexHigh << 32) | information.FileIndexLow,
                LinkCount = information.NumberOfLinks,
                Length = ((long)information.FileSizeHigh << 32) | information.FileSizeLow
            };
        }

        public static string Sha256FromHandle(SafeFileHandle handle)
        {
            SafeFileHandle borrowed = new SafeFileHandle(handle.DangerousGetHandle(), false);
            using (FileStream stream = new FileStream(borrowed, FileAccess.Read, 1024 * 1024, false))
            using (SHA256 sha = SHA256.Create())
            {
                stream.Position = 0;
                byte[] digest = sha.ComputeHash(stream);
                return Convert.ToHexString(digest);
            }
        }
    }

    public sealed class DependencyRecord
    {
        public uint DependencyTypeFlags { get; set; }
        public uint ProviderSpecificFlags { get; set; }
        public uint DeviceId { get; set; }
        public Guid VendorId { get; set; }
        public uint AncestorLevel { get; set; }
        public string DependencyDeviceName { get; set; }
        public string HostVolumeName { get; set; }
        public string DependentVolumeName { get; set; }
        public string DependentVolumeRelativePath { get; set; }
    }

    public static class VirtualDisk
    {
        private const uint VIRTUAL_DISK_ACCESS_NONE = 0x00000000;
        private const uint ATTACH_READ_ONLY = 0x00000001;
        private const uint ATTACH_NO_DRIVE_LETTER = 0x00000002;
        private static readonly Guid MicrosoftVendor = new Guid("EC984AEC-A0F9-47E9-901F-71415A66345B");

        [StructLayout(LayoutKind.Sequential)]
        private struct VIRTUAL_STORAGE_TYPE
        {
            public uint DeviceId;
            public Guid VendorId;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct OPEN_PARAMETERS_V2
        {
            public uint Version;
            [MarshalAs(UnmanagedType.Bool)] public bool GetInfoOnly;
            [MarshalAs(UnmanagedType.Bool)] public bool ReadOnly;
            public Guid ResiliencyGuid;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct ATTACH_PARAMETERS_V1
        {
            public uint Version;
            public uint Reserved;
        }

        // GET_VIRTUAL_DISK_INFO is Version (4), alignment padding (4), and a
        // 24-byte union on x64. ProviderSubtype itself is at offset 8.
        [StructLayout(LayoutKind.Explicit, Size = 32)]
        private struct GET_INFO_PROVIDER_SUBTYPE
        {
            [FieldOffset(0)] public uint Version;
            [FieldOffset(8)] public uint ProviderSubtype;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct STORAGE_DEPENDENCY_INFO_TYPE_2
        {
            public uint DependencyTypeFlags;
            public uint ProviderSpecificFlags;
            public VIRTUAL_STORAGE_TYPE VirtualStorageType;
            public uint AncestorLevel;
            public IntPtr DependencyDeviceName;
            public IntPtr HostVolumeName;
            public IntPtr DependentVolumeName;
            public IntPtr DependentVolumeRelativePath;
        }

        [DllImport("virtdisk.dll", CharSet = CharSet.Unicode)]
        private static extern uint OpenVirtualDisk(
            ref VIRTUAL_STORAGE_TYPE virtualStorageType,
            string path,
            uint virtualDiskAccessMask,
            uint flags,
            ref OPEN_PARAMETERS_V2 parameters,
            out SafeFileHandle handle);

        [DllImport("virtdisk.dll")]
        private static extern uint AttachVirtualDisk(
            SafeFileHandle virtualDiskHandle,
            IntPtr securityDescriptor,
            uint flags,
            uint providerSpecificFlags,
            ref ATTACH_PARAMETERS_V1 parameters,
            IntPtr overlapped);

        [DllImport("virtdisk.dll")]
        private static extern uint DetachVirtualDisk(
            SafeFileHandle virtualDiskHandle,
            uint flags,
            uint providerSpecificFlags);

        [DllImport("virtdisk.dll", CharSet = CharSet.Unicode)]
        private static extern uint GetVirtualDiskPhysicalPath(
            SafeFileHandle virtualDiskHandle,
            ref uint diskPathSizeInBytes,
            StringBuilder diskPath);

        [DllImport("virtdisk.dll")]
        private static extern uint GetVirtualDiskInformation(
            SafeFileHandle virtualDiskHandle,
            ref uint virtualDiskInfoSize,
            ref GET_INFO_PROVIDER_SUBTYPE virtualDiskInfo,
            out uint sizeUsed);

        [DllImport("virtdisk.dll")]
        private static extern uint GetStorageDependencyInformation(
            SafeFileHandle objectHandle,
            uint flags,
            uint storageDependencyInfoSize,
            IntPtr storageDependencyInfo,
            out uint sizeUsed);

        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool ConvertStringSecurityDescriptorToSecurityDescriptorW(
            string stringSecurityDescriptor,
            uint stringSDRevision,
            out IntPtr securityDescriptor,
            out uint securityDescriptorSize);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern IntPtr LocalFree(IntPtr memory);

        private static void ThrowIfError(uint error, string operation)
        {
            if (error != 0)
            {
                throw new Win32Exception(unchecked((int)error), operation + " failed (" + error + ")");
            }
        }

        public static SafeFileHandle OpenReadOnly(string path)
        {
            VIRTUAL_STORAGE_TYPE type = new VIRTUAL_STORAGE_TYPE
            {
                DeviceId = 3,
                VendorId = MicrosoftVendor
            };
            OPEN_PARAMETERS_V2 parameters = new OPEN_PARAMETERS_V2
            {
                Version = 2,
                GetInfoOnly = false,
                ReadOnly = true,
                ResiliencyGuid = Guid.Empty
            };
            SafeFileHandle handle;
            uint error = OpenVirtualDisk(
                ref type,
                path,
                // Version 2 derives access from GetInfoOnly/ReadOnly and requires ACCESS_NONE.
                VIRTUAL_DISK_ACCESS_NONE,
                0,
                ref parameters,
                out handle);
            if (error != 0)
            {
                if (handle != null) handle.Dispose();
                ThrowIfError(error, "OpenVirtualDisk");
            }
            return handle;
        }

        public static string AttachmentSecurityDescriptor(string readerSid)
        {
            if (String.IsNullOrWhiteSpace(readerSid))
                throw new ArgumentException("Reader SID is required.", "readerSid");
            SecurityIdentifier validatedSid = new SecurityIdentifier(readerSid);
            return "D:P(A;;GA;;;SY)(A;;GA;;;BA)(A;;GRGX;;;" + validatedSid.Value + ")";
        }

        public static void AttachReadOnlyNoDriveLetter(SafeFileHandle handle, string readerSid)
        {
            ATTACH_PARAMETERS_V1 parameters = new ATTACH_PARAMETERS_V1 { Version = 1, Reserved = 0 };
            IntPtr descriptor;
            uint descriptorSize;
            string attachmentSddl = AttachmentSecurityDescriptor(readerSid);
            if (!ConvertStringSecurityDescriptorToSecurityDescriptorW(
                attachmentSddl,
                1,
                out descriptor,
                out descriptorSize))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "Converting attachment security descriptor failed");
            try
            {
                ThrowIfError(
                    AttachVirtualDisk(
                        handle,
                        descriptor,
                        ATTACH_READ_ONLY | ATTACH_NO_DRIVE_LETTER,
                        0,
                        ref parameters,
                        IntPtr.Zero),
                    "AttachVirtualDisk");
            }
            finally
            {
                LocalFree(descriptor);
            }
        }

        public static void Detach(SafeFileHandle handle)
        {
            ThrowIfError(DetachVirtualDisk(handle, 0, 0), "DetachVirtualDisk");
        }

        public static string PhysicalPath(SafeFileHandle handle)
        {
            uint bytes = 4096;
            StringBuilder path = new StringBuilder((int)(bytes / 2));
            ThrowIfError(GetVirtualDiskPhysicalPath(handle, ref bytes, path), "GetVirtualDiskPhysicalPath");
            return path.ToString();
        }

        public static uint ProviderSubtype(SafeFileHandle handle)
        {
            GET_INFO_PROVIDER_SUBTYPE information = new GET_INFO_PROVIDER_SUBTYPE { Version = 7 };
            uint size = (uint)Marshal.SizeOf<GET_INFO_PROVIDER_SUBTYPE>();
            uint used;
            ThrowIfError(GetVirtualDiskInformation(handle, ref size, ref information, out used), "GetVirtualDiskInformation");
            return information.ProviderSubtype;
        }

        private static string ReadBoundedUnicode(IntPtr pointer, IntPtr buffer, uint used)
        {
            if (pointer == IntPtr.Zero) return null;
            long start = pointer.ToInt64();
            long lower = buffer.ToInt64();
            long upper = checked(lower + used);
            if (start < lower || start >= upper || ((start - lower) & 1) != 0)
                throw new InvalidDataException("Dependency string pointer is outside the returned buffer.");
            int maximumCharacters = checked((int)((upper - start) / 2));
            for (int index = 0; index < maximumCharacters; index++)
            {
                if (Marshal.ReadInt16(pointer, checked(index * 2)) == 0)
                    return Marshal.PtrToStringUni(pointer, index);
            }
            throw new InvalidDataException("Dependency string is not terminated inside the returned buffer.");
        }

        public static DependencyRecord[] Dependencies(SafeFileHandle handle)
        {
            uint capacity = 65536;
            const uint maximumCapacity = 16 * 1024 * 1024;
            const uint ERROR_INSUFFICIENT_BUFFER = 122;
            for (int attempt = 0; attempt < 3; attempt++)
            {
                IntPtr buffer = Marshal.AllocHGlobal(checked((int)capacity));
                try
                {
                    for (int index = 0; index < (int)capacity; index++) Marshal.WriteByte(buffer, index, 0);
                    Marshal.WriteInt32(buffer, 0, 2);
                    uint used;
                    uint error = GetStorageDependencyInformation(handle, 3, capacity, buffer, out used);
                    if (error == ERROR_INSUFFICIENT_BUFFER)
                    {
                        if (used <= capacity || used > maximumCapacity)
                            throw new InvalidDataException("Invalid dependency buffer size requested: " + used);
                        capacity = used;
                        continue;
                    }
                    ThrowIfError(error, "GetStorageDependencyInformation");
                    if (used < 8 || used > capacity)
                        throw new InvalidDataException("Invalid dependency buffer size returned: " + used);
                    uint version = unchecked((uint)Marshal.ReadInt32(buffer, 0));
                    uint count = unchecked((uint)Marshal.ReadInt32(buffer, 4));
                    if (version != 2) throw new InvalidDataException("Unexpected dependency-info version: " + version);
                    if (count > 1024) throw new InvalidDataException("Dependency count exceeds safety bound: " + count);
                    int entrySize = Marshal.SizeOf<STORAGE_DEPENDENCY_INFO_TYPE_2>();
                    long entriesEnd = checked(8L + ((long)count * entrySize));
                    if (entriesEnd > used)
                        throw new InvalidDataException("Dependency records exceed the returned buffer.");
                    List<DependencyRecord> records = new List<DependencyRecord>();
                    for (uint index = 0; index < count; index++)
                    {
                        IntPtr entryPointer = IntPtr.Add(buffer, checked(8 + ((int)index * entrySize)));
                        STORAGE_DEPENDENCY_INFO_TYPE_2 entry = Marshal.PtrToStructure<STORAGE_DEPENDENCY_INFO_TYPE_2>(entryPointer);
                        records.Add(new DependencyRecord
                        {
                            DependencyTypeFlags = entry.DependencyTypeFlags,
                            ProviderSpecificFlags = entry.ProviderSpecificFlags,
                            DeviceId = entry.VirtualStorageType.DeviceId,
                            VendorId = entry.VirtualStorageType.VendorId,
                            AncestorLevel = entry.AncestorLevel,
                            DependencyDeviceName = ReadBoundedUnicode(entry.DependencyDeviceName, buffer, used),
                            HostVolumeName = ReadBoundedUnicode(entry.HostVolumeName, buffer, used),
                            DependentVolumeName = ReadBoundedUnicode(entry.DependentVolumeName, buffer, used),
                            DependentVolumeRelativePath = ReadBoundedUnicode(entry.DependentVolumeRelativePath, buffer, used)
                        });
                    }
                    return records.ToArray();
                }
                finally
                {
                    Marshal.FreeHGlobal(buffer);
                }
            }
            throw new InvalidDataException("Dependency query did not converge within the retry bound.");
        }
    }

    public static class NativeVolume
    {
        private const uint GENERIC_READ = 0x80000000;
        private const uint GENERIC_WRITE = 0x40000000;
        private const uint FILE_SHARE_READ = 0x00000001;
        private const uint FILE_SHARE_WRITE = 0x00000002;
        private const uint OPEN_EXISTING = 3;
        private const uint FSCTL_LOCK_VOLUME = 0x00090018;
        private const uint FSCTL_DISMOUNT_VOLUME = 0x00090020;
        private const uint IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS = 0x00560000;

        [StructLayout(LayoutKind.Sequential)]
        private struct DISK_EXTENT
        {
            public uint DiskNumber;
            public long StartingOffset;
            public long ExtentLength;
        }

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern SafeFileHandle CreateFileW(
            string fileName,
            uint desiredAccess,
            uint shareMode,
            IntPtr securityAttributes,
            uint creationDisposition,
            uint flagsAndAttributes,
            IntPtr templateFile);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool DeviceIoControl(
            SafeFileHandle device,
            uint controlCode,
            IntPtr input,
            uint inputSize,
            IntPtr output,
            uint outputSize,
            out uint bytesReturned,
            IntPtr overlapped);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool FlushFileBuffers(SafeFileHandle handle);

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool GetVolumeNameForVolumeMountPointW(
            string mountPoint,
            StringBuilder volumeName,
            uint bufferLength);

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool GetVolumePathNamesForVolumeNameW(
            string volumeName,
            char[] pathNames,
            uint bufferLength,
            out uint returnLength);

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool GetVolumeInformationW(
            string rootPathName,
            StringBuilder volumeNameBuffer,
            uint volumeNameSize,
            out uint volumeSerialNumber,
            out uint maximumComponentLength,
            out uint fileSystemFlags,
            StringBuilder fileSystemNameBuffer,
            uint fileSystemNameSize);

        public static string VolumeNameFromMount(string mountPoint)
        {
            string normalized = mountPoint.EndsWith("\\", StringComparison.Ordinal) ? mountPoint : mountPoint + "\\";
            StringBuilder value = new StringBuilder(1024);
            if (!GetVolumeNameForVolumeMountPointW(normalized, value, (uint)value.Capacity))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "GetVolumeNameForVolumeMountPointW failed");
            return value.ToString();
        }

        public static string[] VolumePaths(string volumeName)
        {
            char[] buffer = new char[32768];
            uint required;
            if (!GetVolumePathNamesForVolumeNameW(volumeName, buffer, (uint)buffer.Length, out required))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "GetVolumePathNamesForVolumeNameW failed");
            string combined = new string(buffer, 0, checked((int)Math.Min(required, (uint)buffer.Length)));
            return combined.Split(new char[] { '\0' }, StringSplitOptions.RemoveEmptyEntries);
        }

        public static uint VolumeSerial(string volumeName)
        {
            StringBuilder label = new StringBuilder(1024);
            StringBuilder fileSystem = new StringBuilder(1024);
            uint serial, maximum, flags;
            if (!GetVolumeInformationW(volumeName, label, (uint)label.Capacity, out serial, out maximum, out flags, fileSystem, (uint)fileSystem.Capacity))
                throw new Win32Exception(Marshal.GetLastWin32Error(), "GetVolumeInformationW failed");
            return serial;
        }

        public static uint[] VolumeDiskNumbers(string volumeName)
        {
            string path = volumeName.TrimEnd('\\');
            using (SafeFileHandle handle = CreateFileW(
                path,
                GENERIC_READ,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                IntPtr.Zero,
                OPEN_EXISTING,
                0,
                IntPtr.Zero))
            {
                if (handle.IsInvalid) throw new Win32Exception(Marshal.GetLastWin32Error(), "Opening volume for disk extents failed");
                const int capacity = 65536;
                IntPtr buffer = Marshal.AllocHGlobal(capacity);
                try
                {
                    uint returned;
                    if (!DeviceIoControl(handle, IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS, IntPtr.Zero, 0, buffer, capacity, out returned, IntPtr.Zero))
                        throw new Win32Exception(Marshal.GetLastWin32Error(), "IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS failed");
                    if (returned < 8) throw new InvalidDataException("Volume disk-extents result is truncated.");
                    uint count = unchecked((uint)Marshal.ReadInt32(buffer, 0));
                    if (count == 0 || count > 128) throw new InvalidDataException("Invalid volume disk-extent count: " + count);
                    int extentSize = Marshal.SizeOf<DISK_EXTENT>();
                    long required = checked(8L + ((long)count * extentSize));
                    if (required > returned) throw new InvalidDataException("Volume disk extents exceed returned bytes.");
                    uint[] numbers = new uint[count];
                    for (uint index = 0; index < count; index++)
                    {
                        IntPtr extentPointer = IntPtr.Add(buffer, checked(8 + ((int)index * extentSize)));
                        DISK_EXTENT extent = Marshal.PtrToStructure<DISK_EXTENT>(extentPointer);
                        numbers[index] = extent.DiskNumber;
                    }
                    return numbers;
                }
                finally
                {
                    Marshal.FreeHGlobal(buffer);
                }
            }
        }

        public static void LockFlushDismount(string volumeName)
        {
            string path = volumeName.TrimEnd('\\');
            using (SafeFileHandle handle = CreateFileW(
                path,
                GENERIC_READ | GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                IntPtr.Zero,
                OPEN_EXISTING,
                0,
                IntPtr.Zero))
            {
                if (handle.IsInvalid) throw new Win32Exception(Marshal.GetLastWin32Error(), "Opening volume failed");
                uint returned;
                if (!DeviceIoControl(handle, FSCTL_LOCK_VOLUME, IntPtr.Zero, 0, IntPtr.Zero, 0, out returned, IntPtr.Zero))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "FSCTL_LOCK_VOLUME failed");
                if (!FlushFileBuffers(handle))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "FlushFileBuffers(volume) failed");
                if (!DeviceIoControl(handle, FSCTL_DISMOUNT_VOLUME, IntPtr.Zero, 0, IntPtr.Zero, 0, out returned, IntPtr.Zero))
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "FSCTL_DISMOUNT_VOLUME failed");
            }
        }
    }
}
'@
        $script:NativeLoaded = $true
    }
    finally {
        $env:TEMP = $originalTemp
        $env:TMP = $originalTmp
    }
}

function Get-NativeIdentity {
    param([Parameter(Mandatory)] [string] $Path)
    Import-NativePrototypeApi
    $identity = [MrieVhdxPrototype.NativeFile]::IdentityFromPath($Path)
    return [ordered]@{
        volumeSerial = ('{0:X8}' -f $identity.VolumeSerialNumber)
        fileId = ('{0:X16}' -f $identity.FileId)
        linkCount = $identity.LinkCount
        length = $identity.Length
    }
}

function Get-Sha256 {
    param([Parameter(Mandatory)] [string] $Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToUpperInvariant()
}

function Get-SharedReadSha256 {
    param([Parameter(Mandatory)] [string] $Path)

    $stream = [IO.FileStream]::new($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]'ReadWrite, Delete')
    try {
        $sha = [Security.Cryptography.SHA256]::Create()
        try {
            return [Convert]::ToHexString($sha.ComputeHash($stream))
        }
        finally {
            $sha.Dispose()
        }
    }
    finally {
        $stream.Dispose()
    }
}

function Get-ExactSyntheticDiskBinding {
    param(
        [Parameter(Mandatory)] [string] $ImagePath,
        [Parameter(Mandatory)] [long] $ExpectedSize,
        [Parameter(Mandatory)] [ValidateSet('RAW', 'GPT')] [string] $ExpectedPartitionStyle,
        [Parameter(Mandatory)] [bool] $ExpectedReadOnly
    )

    $image = Get-DiskImage -ImagePath $ImagePath -ErrorAction Stop
    Assert-ExactPath -Observed ([string]$image.ImagePath) -Expected $ImagePath -Label 'Synthetic disk-image' | Out-Null
    if (-not $image.Attached -or [int]$image.StorageType -ne 3 -or [long]$image.Size -ne $ExpectedSize) {
        throw "Synthetic image is not attached as the expected $ExpectedSize-byte VHDX."
    }
    $devicePath = [string]$image.DevicePath
    if ($devicePath -notmatch '^\\\\\.\\PhysicalDrive(?<number>[0-9]+)$') {
        throw "Synthetic image has an unexpected device path: $devicePath"
    }
    $deviceNumber = [int]$Matches.number
    if ([int]$image.Number -ne $deviceNumber) {
        throw "Synthetic image Number $($image.Number) does not match device path $devicePath."
    }

    $associatedDisks = @($image | Get-Disk -ErrorAction Stop)
    if ($associatedDisks.Count -ne 1) {
        throw "Synthetic image has $($associatedDisks.Count) associated disks; expected exactly one."
    }
    $disk = $associatedDisks[0]
    $violations = [Collections.Generic.List[string]]::new()
    if ([int]$disk.Number -ne $deviceNumber) { $violations.Add("disk-number=$($disk.Number)") }
    if ([long]$disk.Size -ne $ExpectedSize) { $violations.Add("disk-size=$($disk.Size)") }
    if (-not ([string]$disk.BusType).Equals('File Backed Virtual', [StringComparison]::OrdinalIgnoreCase)) { $violations.Add("bus-type=$($disk.BusType)") }
    if ([bool]$disk.IsReadOnly -ne $ExpectedReadOnly) { $violations.Add("read-only=$($disk.IsReadOnly)") }
    if ([bool]$disk.IsOffline) { $violations.Add('offline=true') }
    if ([bool]$disk.IsBoot) { $violations.Add('boot=true') }
    if ([bool]$disk.IsSystem) { $violations.Add('system=true') }
    if ([bool]$disk.IsClustered) { $violations.Add('clustered=true') }
    if (-not ([string]$disk.PartitionStyle).Equals($ExpectedPartitionStyle, [StringComparison]::OrdinalIgnoreCase)) { $violations.Add("partition-style=$($disk.PartitionStyle)") }
    if ([string]::IsNullOrWhiteSpace([string]$disk.UniqueId)) { $violations.Add('unique-id=empty') }
    if ($violations.Count -ne 0) {
        throw "Synthetic disk binding predicates failed: $($violations -join '; ')"
    }

    return [pscustomobject]@{
        Image = $image
        Disk = $disk
        DevicePath = $devicePath
        DiskNumber = $deviceNumber
    }
}

function Wait-ExactSyntheticDiskBinding {
    param(
        [Parameter(Mandatory)] [string] $ImagePath,
        [Parameter(Mandatory)] [long] $ExpectedSize,
        [Parameter(Mandatory)] [ValidateSet('RAW', 'GPT')] [string] $ExpectedPartitionStyle,
        [Parameter(Mandatory)] [bool] $ExpectedReadOnly,
        [int] $TimeoutSeconds = 10
    )

    $lastError = $null
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($timer.Elapsed.TotalSeconds -lt $TimeoutSeconds) {
        try {
            return Get-ExactSyntheticDiskBinding -ImagePath $ImagePath -ExpectedSize $ExpectedSize -ExpectedPartitionStyle $ExpectedPartitionStyle -ExpectedReadOnly $ExpectedReadOnly
        }
        catch {
            $lastError = $_.Exception.Message
        }
        Start-Sleep -Milliseconds 100
    }
    throw "Exact synthetic disk binding did not become ready within $TimeoutSeconds seconds. Last error: $lastError"
}

function Assert-RequiredRecordProperties {
    param(
        [Parameter(Mandatory)] [object] $Record,
        [Parameter(Mandatory)] [string[]] $Required,
        [Parameter(Mandatory)] [string] $Label,
        [switch] $Exact
    )

    if ($null -eq $Record) { throw "$Label is null." }
    $propertyNames = if ($Record -is [Collections.IDictionary]) {
        @($Record.Keys | ForEach-Object { [string]$_ })
    }
    else {
        @($Record.PSObject.Properties.Name)
    }
    foreach ($requiredProperty in $Required) {
        if ($requiredProperty -notin $propertyNames) {
            throw "$Label is missing required property: $requiredProperty"
        }
    }
    if ($Exact) {
        $additionalProperties = @($propertyNames | Where-Object { $_ -notin $Required })
        if ($additionalProperties.Count -ne 0) {
            throw "$Label contains unexpected properties: $($additionalProperties -join ', ')"
        }
    }
}

function Assert-ActionCaptureRecord {
    param(
        [Parameter(Mandatory)] [object] $Record,
        [Parameter(Mandatory)] [string] $Label
    )

    Assert-RequiredRecordProperties -Record $Record -Required @('name', 'succeeded') -Label $Label
    if ([string]::IsNullOrWhiteSpace([string]$Record.name) -or $Record.succeeded -isnot [bool]) {
        throw "$Label has invalid action-capture metadata."
    }
}

function Assert-MutationCaptureRecord {
    param(
        [Parameter(Mandatory)] [object] $Record,
        [Parameter(Mandatory)] [string] $Label
    )

    Assert-RequiredRecordProperties -Record $Record -Required @(
        'name', 'succeeded', 'mutationForm', 'mutationApiReached', 'failureStage') -Label $Label
    if (
        [string]::IsNullOrWhiteSpace([string]$Record.name) -or
        $Record.succeeded -isnot [bool] -or
        $Record.mutationApiReached -isnot [bool]) {
        throw "$Label has invalid mutation-capture metadata."
    }
    if ($Record.succeeded) {
        if (-not $Record.mutationApiReached -or $null -ne $Record.failureStage) {
            throw "$Label reports success without a reached mutation API or with a failure stage."
        }
    }
    elseif ([string]$Record.failureStage -notin @('setup', 'mutation')) {
        throw "$Label has an invalid failure stage."
    }
    elseif ($Record.mutationApiReached -ne ([string]$Record.failureStage -eq 'mutation')) {
        throw "$Label mutationApiReached and failureStage disagree."
    }
}

function Assert-ExactMutationOperationSet {
    param(
        [Parameter(Mandatory)] [AllowEmptyCollection()] [object[]] $Records,
        [Parameter(Mandatory)] [string] $Label,
        [switch] $Protected
    )

    $expectedNames = @($script:MutationForms.Keys | ForEach-Object { [string]$_ })
    if ($Records.Count -ne $expectedNames.Count) {
        throw "$Label contains $($Records.Count) records, not $($expectedNames.Count)."
    }

    $expectedSet = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($expectedName in $expectedNames) { [void]$expectedSet.Add($expectedName) }
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($record in $Records) {
        if ($Protected) {
            Assert-MutationCaptureRecord -Record $record -Label "$Label record"
        }
        else {
            Assert-ActionCaptureRecord -Record $record -Label "$Label record"
            Assert-RequiredRecordProperties -Record $record -Required @('mutationForm') -Label "$Label record"
        }

        $name = [string]$record.name
        if (-not $expectedSet.Contains($name)) {
            throw "$Label contains unknown or case-mismatched operation: $name"
        }
        if (-not $seen.Add($name)) {
            throw "$Label contains duplicate operation: $name"
        }
        $expectedForm = [string]$script:MutationForms[$name]
        if (-not ([string]$record.mutationForm).Equals($expectedForm, [StringComparison]::Ordinal)) {
            throw "$Label operation $name has mutation form '$($record.mutationForm)', expected '$expectedForm'."
        }
    }
}

function Write-FlushedBytes {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [byte[]] $Bytes
    )

    $stream = [IO.FileStream]::new($Path, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    try {
        $stream.Write($Bytes, 0, $Bytes.Length)
        $stream.Flush($true)
    }
    finally {
        $stream.Dispose()
    }
}

function Write-FlushedText {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Text
    )

    Write-FlushedBytes -Path $Path -Bytes $script:Utf8NoBom.GetBytes($Text)
}

function Set-ProtectedDirectoryAcl {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [switch] $ReaderTraverse
    )

    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $users = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-545')
    $inheritance = [Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'
    $propagation = [Security.AccessControl.PropagationFlags]::None
    $allow = [Security.AccessControl.AccessControlType]::Allow
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetOwner($administrators)
    $acl.SetAccessRuleProtection($true, $false)
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($administrators, 'FullControl', $inheritance, $propagation, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $inheritance, $propagation, $allow))
    if ($ReaderTraverse) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($users, 'ReadAndExecute', $inheritance, $propagation, $allow))
    }
    Set-Acl -LiteralPath $Path -AclObject $acl
}

function Set-ChildWritableDirectoryAcl {
    param([Parameter(Mandatory)] [string] $Path)

    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $users = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-545')
    $inheritance = [Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'
    $propagation = [Security.AccessControl.PropagationFlags]::None
    $allow = [Security.AccessControl.AccessControlType]::Allow
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetOwner($administrators)
    $acl.SetAccessRuleProtection($true, $false)
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($administrators, 'FullControl', $inheritance, $propagation, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $inheritance, $propagation, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($users, 'Modify', $inheritance, $propagation, $allow))
    Set-Acl -LiteralPath $Path -AclObject $acl
}

function Set-OrchestratorDirectoryAcl {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [Security.AccessControl.FileSystemRights] $CurrentUserRights
    )

    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent().User
    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $inheritance = [Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'
    $propagation = [Security.AccessControl.PropagationFlags]::None
    $allow = [Security.AccessControl.AccessControlType]::Allow
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetOwner($currentUser)
    $acl.SetAccessRuleProtection($true, $false)
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($administrators, 'FullControl', $inheritance, $propagation, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $inheritance, $propagation, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($currentUser, $CurrentUserRights, $inheritance, $propagation, $allow))
    Set-Acl -LiteralPath $Path -AclObject $acl
}

function Set-ProtectedReaderFileAcl {
    param([Parameter(Mandatory)] [string] $Path)

    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $users = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-545')
    $allow = [Security.AccessControl.AccessControlType]::Allow
    $acl = [Security.AccessControl.FileSecurity]::new()
    $acl.SetOwner($administrators)
    $acl.SetAccessRuleProtection($true, $false)
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($administrators, 'FullControl', $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($users, 'ReadAndExecute', $allow))
    Set-Acl -LiteralPath $Path -AclObject $acl
}

function Copy-NewFlushedFile {
    param(
        [Parameter(Mandatory)] [string] $Source,
        [Parameter(Mandatory)] [string] $Destination
    )

    $input = [IO.FileStream]::new($Source, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
        $output = [IO.FileStream]::new($Destination, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        try {
            $input.CopyTo($output, 1024 * 1024)
            $output.Flush($true)
        }
        finally {
            $output.Dispose()
        }
    }
    finally {
        $input.Dispose()
    }
}

function Copy-NewFlushedFileFromSharedSource {
    param(
        [Parameter(Mandatory)] [string] $Source,
        [Parameter(Mandatory)] [string] $Destination
    )

    $input = [IO.FileStream]::new($Source, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]'ReadWrite, Delete')
    try {
        $output = [IO.FileStream]::new($Destination, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        try {
            $input.CopyTo($output, 1024 * 1024)
            $output.Flush($true)
        }
        finally {
            $output.Dispose()
        }
    }
    finally {
        $input.Dispose()
    }
}

function Invoke-ActionCapture {
    param(
        [Parameter(Mandatory)] [string] $Name,
        [Parameter(Mandatory)] [scriptblock] $Action
    )

    try {
        & $Action
        return [ordered]@{ name = $Name; succeeded = $true; errorType = $null; hresult = $null; message = $null }
    }
    catch {
        $exceptionCursor = $_.Exception
        $nativeException = $null
        while ($null -ne $exceptionCursor) {
            if ($exceptionCursor -is [ComponentModel.Win32Exception]) {
                $nativeException = $exceptionCursor
                break
            }
            $exceptionCursor = $exceptionCursor.InnerException
        }
        return [ordered]@{
            name = $Name
            succeeded = $false
            errorType = $_.Exception.GetType().FullName
            hresult = ('0x{0:X8}' -f ([int64]$_.Exception.HResult -band 0xFFFFFFFFL))
            nativeErrorCode = if ($null -ne $nativeException) { $nativeException.NativeErrorCode } else { $null }
            nativeErrorType = if ($null -ne $nativeException) { $nativeException.GetType().FullName } else { $null }
            nativeMessage = if ($null -ne $nativeException) { $nativeException.Message } else { $null }
            message = $_.Exception.Message
        }
    }
}

function Invoke-MutationCapture {
    param(
        [Parameter(Mandatory)] [string] $Name,
        [scriptblock] $Prepare,
        [Parameter(Mandatory)] [scriptblock] $Mutation
    )

    $mutationForm = [string]$script:MutationForms[$Name]
    if ([string]::IsNullOrWhiteSpace($mutationForm)) {
        throw "Unknown mutation operation: $Name"
    }
    $attemptState = [ordered]@{ mutationApiReached = $false }
    try {
        $context = if ($null -ne $Prepare) { & $Prepare } else { $null }
        & $Mutation $attemptState $context | Out-Null
        if (-not $attemptState.mutationApiReached) {
            throw "Mutation block for $Name returned without reaching its mutation API."
        }
        return [ordered]@{
            name = $Name
            succeeded = $true
            mutationForm = $mutationForm
            mutationApiReached = $true
            failureStage = $null
            errorType = $null
            outerType = $null
            leafType = $null
            hresult = $null
            hresultSigned = $null
            nativeErrorCode = $null
            nativeErrorType = $null
            nativeMessage = $null
            message = $null
            outerMessage = $null
        }
    }
    catch {
        $outerException = $_.Exception
        $leafException = $outerException
        $exceptionCursor = $outerException
        $nativeException = $null
        while ($null -ne $exceptionCursor) {
            if ($null -eq $nativeException -and $exceptionCursor -is [ComponentModel.Win32Exception]) {
                $nativeException = $exceptionCursor
            }
            $leafException = $exceptionCursor
            $exceptionCursor = $exceptionCursor.InnerException
        }
        $signedHresult = [int]$leafException.HResult
        return [ordered]@{
            name = $Name
            succeeded = $false
            mutationForm = $mutationForm
            mutationApiReached = [bool]$attemptState.mutationApiReached
            failureStage = if ($attemptState.mutationApiReached) { 'mutation' } else { 'setup' }
            errorType = $outerException.GetType().FullName
            outerType = $outerException.GetType().FullName
            leafType = $leafException.GetType().FullName
            hresult = ('0x{0:X8}' -f ([int64]$signedHresult -band 0xFFFFFFFFL))
            hresultSigned = $signedHresult
            nativeErrorCode = if ($null -ne $nativeException) { $nativeException.NativeErrorCode } else { $null }
            nativeErrorType = if ($null -ne $nativeException) { $nativeException.GetType().FullName } else { $null }
            nativeMessage = if ($null -ne $nativeException) { $nativeException.Message } else { $null }
            message = $leafException.Message
            outerMessage = $outerException.Message
        }
    }
}

function Test-WriteProtectedMutationFailure {
    param([Parameter(Mandatory)] [object] $Record)

    if ($Record.succeeded -or -not $Record.mutationApiReached) { return $false }
    if ($null -ne $Record.nativeErrorCode -and [int]$Record.nativeErrorCode -eq 19) { return $true }
    if ([string]$Record.hresult -eq '0x80070013') { return $true }
    foreach ($candidateMessage in @(
            [string]$Record.message,
            [string]$Record.nativeMessage,
            [string]$Record.outerMessage)) {
        if (
            $candidateMessage.StartsWith('The media is write protected', [StringComparison]::OrdinalIgnoreCase) -or
            $candidateMessage.Contains('unexpected error code 19', [StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
    }
    return $false
}

function New-SyntheticDaclMutationCandidate {
    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $users = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-545')
    $allow = [Security.AccessControl.AccessControlType]::Allow
    $candidate = [Security.AccessControl.FileSecurity]::new()
    $candidate.SetAccessRuleProtection($true, $false)
    $candidate.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($administrators, 'FullControl', $allow))
    $candidate.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $allow))
    $candidate.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($users, 'ReadAndExecute', $allow))
    return $candidate
}

function Get-AccessRuleFingerprint {
    param([Parameter(Mandatory)] [Security.AccessControl.FileSystemSecurity] $Security)

    $serializedRules = [Collections.Generic.List[string]]::new()
    foreach ($rule in @($Security.GetAccessRules(
                $true,
                $true,
                [Security.Principal.SecurityIdentifier]))) {
        $record = [ordered]@{
            sid = ([Security.Principal.SecurityIdentifier]$rule.IdentityReference).Value
            accessControlType = [int]$rule.AccessControlType
            fileSystemRights = [long]$rule.FileSystemRights
            inheritanceFlags = [int]$rule.InheritanceFlags
            propagationFlags = [int]$rule.PropagationFlags
            isInherited = [bool]$rule.IsInherited
        }
        $serializedRules.Add(($record | ConvertTo-Json -Depth 4 -Compress))
    }

    $canonicalRules = [string[]]$serializedRules.ToArray()
    [Array]::Sort($canonicalRules, [StringComparer]::Ordinal)
    $rules = [Collections.Generic.List[object]]::new()
    foreach ($serializedRule in $canonicalRules) {
        $rules.Add(($serializedRule | ConvertFrom-Json))
    }
    return [ordered]@{
        protected = [bool]$Security.AreAccessRulesProtected
        rules = @($rules)
    }
}

function Test-AccessRuleFingerprintEqual {
    param(
        [Parameter(Mandatory)] [Collections.IDictionary] $Left,
        [Parameter(Mandatory)] [Collections.IDictionary] $Right
    )

    $leftJson = $Left | ConvertTo-Json -Depth 8 -Compress
    $rightJson = $Right | ConvertTo-Json -Depth 8 -Compress
    return $leftJson.Equals($rightJson, [StringComparison]::Ordinal)
}

function New-SyntheticOwnerMutationCandidate {
    $candidate = [Security.AccessControl.FileSecurity]::new()
    $candidate.SetOwner([Security.Principal.WindowsIdentity]::GetCurrent().User)
    return $candidate
}

function Get-SyntheticRequestedAttributes {
    return [IO.FileAttributes]::Archive -bor [IO.FileAttributes]::Hidden
}

function Invoke-SyntheticAttributeMutationApi {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [IO.FileAttributes] $RequestedAttributes,
        [Parameter(Mandatory)] [Collections.IDictionary] $AttemptState
    )

    $AttemptState['mutationApiReached'] = $true
    [IO.File]::SetAttributes($Path, $RequestedAttributes)
}

function Invoke-SyntheticDaclMutationApi {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [Security.AccessControl.FileSecurity] $Candidate,
        [Parameter(Mandatory)] [Collections.IDictionary] $AttemptState
    )

    $AttemptState['mutationApiReached'] = $true
    Set-Acl -LiteralPath $Path -AclObject $Candidate -ErrorAction Stop
}

function Invoke-SyntheticOwnerMutationApi {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [Security.AccessControl.FileSecurity] $Candidate,
        [Parameter(Mandatory)] [Collections.IDictionary] $AttemptState
    )

    $AttemptState['mutationApiReached'] = $true
    Set-Acl -LiteralPath $Path -AclObject $Candidate -ErrorAction Stop
}

function Assert-SyntheticMutationFixture {
    param([Parameter(Mandatory)] [string] $EvidenceRoot)

    $target = Join-Path $EvidenceRoot 'mutation-target.txt'
    $baselineAttributes = [IO.File]::GetAttributes($target)
    $expectedBaselineAttributes = [IO.FileAttributes]::Archive
    $requestedAttributes = Get-SyntheticRequestedAttributes
    if ($baselineAttributes -ne $expectedBaselineAttributes) {
        throw "Synthetic attribute fixture is $baselineAttributes, expected $expectedBaselineAttributes."
    }

    $baselineAcl = Get-Acl -LiteralPath $target
    $baselineOwnerSid = ([Security.Principal.NTAccount]$baselineAcl.Owner).Translate(
        [Security.Principal.SecurityIdentifier]).Value
    $expectedBaselineOwnerSid = 'S-1-5-32-544'
    $requestedOwnerSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    if ($baselineOwnerSid -ne $expectedBaselineOwnerSid) {
        throw "Synthetic owner fixture is $baselineOwnerSid, expected $expectedBaselineOwnerSid."
    }
    if ($requestedOwnerSid -eq $expectedBaselineOwnerSid) {
        throw 'Synthetic owner mutation candidate is idempotent against the sealed fixture.'
    }

    $accessSection = [Security.AccessControl.AccessControlSections]::Access
    $baselineDacl = $baselineAcl.GetSecurityDescriptorSddlForm($accessSection)
    $baselineDaclFingerprint = Get-AccessRuleFingerprint -Security $baselineAcl
    $requestedDaclCandidate = New-SyntheticDaclMutationCandidate
    $requestedDacl = $requestedDaclCandidate.GetSecurityDescriptorSddlForm($accessSection)
    $requestedDaclFingerprint = Get-AccessRuleFingerprint -Security $requestedDaclCandidate
    if (Test-AccessRuleFingerprintEqual -Left $baselineDaclFingerprint -Right $requestedDaclFingerprint) {
        throw 'Synthetic DACL mutation candidate is idempotent against the sealed fixture.'
    }

    return [ordered]@{
        target = $target
        baselineAttributes = [string]$baselineAttributes
        requestedAttributes = [string]$requestedAttributes
        baselineOwnerSid = $baselineOwnerSid
        expectedBaselineOwnerSid = $expectedBaselineOwnerSid
        requestedOwnerSid = $requestedOwnerSid
        baselineDacl = $baselineDacl
        requestedDacl = $requestedDacl
        baselineDaclFingerprint = $baselineDaclFingerprint
        requestedDaclFingerprint = $requestedDaclFingerprint
    }
}

function Invoke-WritableMutationControls {
    param([Parameter(Mandatory)] [string] $Mount)

    $controlRoot = Join-Path $Mount 'writable-controls'
    [IO.Directory]::CreateDirectory($controlRoot) | Out-Null
    $target = Join-Path $controlRoot 'target.txt'
    [IO.File]::WriteAllText($target, 'control-target', $script:Utf8NoBom)
    $results = [Collections.Generic.List[object]]::new()

    $createPath = Join-Path $controlRoot 'created.tmp'
    $results.Add((Invoke-ActionCapture 'create' {
                [IO.File]::WriteAllText($createPath, 'x', $script:Utf8NoBom)
                if (-not (Test-Path -LiteralPath $createPath)) { throw 'Create control did not create its file.' }
            }))
    if (Test-Path -LiteralPath $createPath) { Remove-Item -LiteralPath $createPath -Force }

    $results.Add((Invoke-ActionCapture 'overwrite' {
                [IO.File]::WriteAllText($target, 'x', $script:Utf8NoBom)
                if ([IO.File]::ReadAllText($target, $script:Utf8NoBom) -ne 'x') { throw 'Overwrite control did not preserve the requested bytes.' }
            }))
    [IO.File]::WriteAllText($target, 'control-target', $script:Utf8NoBom)
    $results.Add((Invoke-ActionCapture 'append' {
                [IO.File]::AppendAllText($target, 'x', $script:Utf8NoBom)
                if (-not [IO.File]::ReadAllText($target, $script:Utf8NoBom).EndsWith('x', [StringComparison]::Ordinal)) { throw 'Append control did not preserve the requested bytes.' }
            }))
    [IO.File]::WriteAllText($target, 'control-target', $script:Utf8NoBom)
    $results.Add((Invoke-ActionCapture 'truncate' {
                $stream = [IO.File]::Open($target, [IO.FileMode]::Truncate, [IO.FileAccess]::Write, [IO.FileShare]::Read)
                $stream.Dispose()
                if ((Get-Item -LiteralPath $target).Length -ne 0) { throw 'Truncate control did not set length zero.' }
            }))
    [IO.File]::WriteAllText($target, 'control-target', $script:Utf8NoBom)

    $renamed = Join-Path $controlRoot 'renamed.txt'
    $results.Add((Invoke-ActionCapture 'rename' {
                [IO.File]::Move($target, $renamed)
                if ((Test-Path -LiteralPath $target) -or -not (Test-Path -LiteralPath $renamed)) { throw 'Rename control did not move the file.' }
            }))
    if (Test-Path -LiteralPath $renamed) { [IO.File]::Move($renamed, $target) }

    $deleteTarget = Join-Path $controlRoot 'delete.txt'
    [IO.File]::WriteAllText($deleteTarget, 'delete', $script:Utf8NoBom)
    $results.Add((Invoke-ActionCapture 'delete' {
                [IO.File]::Delete($deleteTarget)
                if (Test-Path -LiteralPath $deleteTarget) { throw 'Delete control left its target.' }
            }))

    $hardLink = Join-Path $controlRoot 'target.link'
    $results.Add((Invoke-ActionCapture 'hardlink' {
                New-Item -ItemType HardLink -Path $hardLink -Target $target -ErrorAction Stop | Out-Null
                $linkedIdentity = Get-NativeIdentity $target
                if ($linkedIdentity.linkCount -ne 2) { throw "Hard-link control link count was $($linkedIdentity.linkCount), not 2." }
            }))
    if (Test-Path -LiteralPath $hardLink) { Remove-Item -LiteralPath $hardLink -Force }

    $streamPath = "$target`:hostile"
    $results.Add((Invoke-ActionCapture 'ads' {
                $baseIdentityBeforeAds = Get-NativeIdentity $target
                try {
                    [IO.File]::WriteAllText($streamPath, 'x', $script:Utf8NoBom)
                    if ([IO.File]::ReadAllText($streamPath, $script:Utf8NoBom) -ne 'x') { throw 'ADS control did not preserve its bytes.' }
                }
                finally {
                    [IO.File]::Delete($streamPath)
                    $baseIdentityAfterAds = Get-NativeIdentity $target
                    if (
                        $baseIdentityAfterAds.volumeSerial -ne $baseIdentityBeforeAds.volumeSerial -or
                        $baseIdentityAfterAds.fileId -ne $baseIdentityBeforeAds.fileId -or
                        $baseIdentityAfterAds.length -ne $baseIdentityBeforeAds.length) {
                        throw 'ADS cleanup changed the base-file identity or length.'
                    }
                    $remainingSyntheticStreams = @(Get-Item -LiteralPath $target -Stream * -Force -ErrorAction Stop | Where-Object {
                            ([string]$_.Stream) -match '^(?::)?hostile(?::\$DATA)?$'
                        })
                    if ($remainingSyntheticStreams.Count -ne 0) {
                        throw 'ADS control cleanup left the named stream present.'
                    }
                }
            }))

    $originalAttributes = [IO.File]::GetAttributes($target)
    $requestedAttributes = Get-SyntheticRequestedAttributes
    $attributeAttempt = [ordered]@{ mutationApiReached = $false }
    $results.Add((Invoke-ActionCapture 'attributes' {
                Invoke-SyntheticAttributeMutationApi -Path $target -RequestedAttributes $requestedAttributes -AttemptState $attributeAttempt
                if (-not $attributeAttempt.mutationApiReached) { throw 'Attribute control did not reach the mutation API.' }
                if ([IO.File]::GetAttributes($target) -ne $requestedAttributes) { throw 'Attribute control did not set the exact requested attributes.' }
            }))
    [IO.File]::SetAttributes($target, $originalAttributes)

    $originalAcl = Get-Acl -LiteralPath $target
    $originalSddl = $originalAcl.Sddl
    $accessSection = [Security.AccessControl.AccessControlSections]::Access
    $originalDacl = $originalAcl.GetSecurityDescriptorSddlForm($accessSection)
    $originalDaclFingerprint = Get-AccessRuleFingerprint -Security $originalAcl
    $daclCandidate = New-SyntheticDaclMutationCandidate
    $requestedDacl = $daclCandidate.GetSecurityDescriptorSddlForm($accessSection)
    $requestedDaclFingerprint = Get-AccessRuleFingerprint -Security $daclCandidate
    $daclAttempt = [ordered]@{ mutationApiReached = $false }
    $daclObservation = [ordered]@{
        originalSddl = $originalSddl
        originalAccessSddl = $originalDacl
        requestedAccessSddl = $requestedDacl
        observedSddl = $null
        observedAccessSddl = $null
        originalFingerprint = $originalDaclFingerprint
        requestedFingerprint = $requestedDaclFingerprint
        observedFingerprint = $null
    }
    $daclResult = Invoke-ActionCapture 'dacl' {
        Invoke-SyntheticDaclMutationApi -Path $target -Candidate $daclCandidate -AttemptState $daclAttempt
        if (-not $daclAttempt.mutationApiReached) { throw 'DACL control did not reach the mutation API.' }
        $observedAcl = Get-Acl -LiteralPath $target
        $observedDacl = $observedAcl.GetSecurityDescriptorSddlForm($accessSection)
        $observedDaclFingerprint = Get-AccessRuleFingerprint -Security $observedAcl
        $daclObservation['observedSddl'] = $observedAcl.Sddl
        $daclObservation['observedAccessSddl'] = $observedDacl
        $daclObservation['observedFingerprint'] = $observedDaclFingerprint
        if (
            -not (Test-AccessRuleFingerprintEqual -Left $requestedDaclFingerprint -Right $observedDaclFingerprint) -or
            (Test-AccessRuleFingerprintEqual -Left $originalDaclFingerprint -Right $observedDaclFingerprint)) {
            throw 'DACL control did not set the exact requested access-rule change.'
        }
    }
    Set-Acl -LiteralPath $target -AclObject $originalAcl
    foreach ($entry in $daclObservation.GetEnumerator()) {
        $daclResult[$entry.Key] = $entry.Value
    }
    $results.Add($daclResult)

    $ownerBefore = (Get-Acl -LiteralPath $target).Owner
    $ownerCandidate = New-SyntheticOwnerMutationCandidate
    $requestedOwnerSid = $ownerCandidate.GetOwner([Security.Principal.SecurityIdentifier]).Value
    $ownerAttempt = [ordered]@{ mutationApiReached = $false }
    $results.Add((Invoke-ActionCapture 'owner' {
                Invoke-SyntheticOwnerMutationApi -Path $target -Candidate $ownerCandidate -AttemptState $ownerAttempt
                if (-not $ownerAttempt.mutationApiReached) { throw 'Owner control did not reach the mutation API.' }
                $observedOwner = (Get-Acl -LiteralPath $target).Owner
                $observedOwnerSid = ([Security.Principal.NTAccount]$observedOwner).Translate(
                    [Security.Principal.SecurityIdentifier]).Value
                if ($observedOwnerSid -ne $requestedOwnerSid -or $observedOwner -eq $ownerBefore) {
                    throw 'Owner control did not set the exact requested owner change.'
                }
            }))
    Set-Acl -LiteralPath $target -AclObject $originalAcl

    foreach ($result in $results) {
        $result['mutationForm'] = [string]$script:MutationForms[[string]$result.name]
    }
    Assert-ExactMutationOperationSet -Records @($results) -Label 'Writable mutation controls'
    Remove-Item -LiteralPath $controlRoot -Recurse -Force
    return @($results)
}

function Write-DeterministicEvidence {
    param([Parameter(Mandatory)] [string] $Mount)

    $evidenceRoot = Join-Path $Mount 'MRIE_EVIDENCE'
    $nested = Join-Path $evidenceRoot 'nested'
    [IO.Directory]::CreateDirectory($nested) | Out-Null

    $alpha = Join-Path $evidenceRoot 'alpha.json'
    $beta = Join-Path $nested 'beta.bin'
    $mutationTarget = Join-Path $evidenceRoot 'mutation-target.txt'
    Write-FlushedText -Path $alpha -Text "{`"schema`":`"mrie.synthetic.evidence.v1`",`"value`":1}`n"
    Write-FlushedBytes -Path $beta -Bytes ([byte[]](0..255))
    Write-FlushedText -Path $mutationTarget -Text "immutable synthetic mutation target`n"

    $members = @(
        [ordered]@{ path = 'alpha.json'; length = (Get-Item -LiteralPath $alpha).Length; sha256 = Get-Sha256 $alpha },
        [ordered]@{ path = 'mutation-target.txt'; length = (Get-Item -LiteralPath $mutationTarget).Length; sha256 = Get-Sha256 $mutationTarget },
        [ordered]@{ path = 'nested/beta.bin'; length = (Get-Item -LiteralPath $beta).Length; sha256 = Get-Sha256 $beta }
    )
    $manifest = [ordered]@{
        schema = 'mrie.synthetic.vhdx-generation.v1'
        generation = 'SYNTHETIC_ONLY'
        files = $members
    }
    $manifestPath = Join-Path $evidenceRoot 'generation-manifest.json'
    Write-FlushedText -Path $manifestPath -Text (($manifest | ConvertTo-Json -Depth 8 -Compress) + "`n")
    return $evidenceRoot
}

function Get-EvidenceInventory {
    param([Parameter(Mandatory)] [string] $EvidenceRoot)

    $files = Get-ChildItem -LiteralPath $EvidenceRoot -File -Recurse -Force | Sort-Object { $_.FullName.Substring($EvidenceRoot.Length).Replace('\', '/').ToLowerInvariant() }
    $inventory = [Collections.Generic.List[object]]::new()
    foreach ($file in $files) {
        $relative = $file.FullName.Substring($EvidenceRoot.Length).TrimStart('\').Replace('\', '/')
        $streams = @(Get-Item -LiteralPath $file.FullName -Stream * -Force | ForEach-Object { $_.Stream })
        $identity = Get-NativeIdentity -Path $file.FullName
        $acl = Get-Acl -LiteralPath $file.FullName
        $inventory.Add([ordered]@{
                path = $relative
                length = $file.Length
                sha256 = Get-Sha256 $file.FullName
                volumeSerial = $identity.volumeSerial
                fileId = $identity.fileId
                linkCount = $identity.linkCount
                streams = $streams
                attributes = [string]$file.Attributes
                owner = $acl.Owner
                sddl = $acl.Sddl
            })
    }
    return @($inventory)
}

function Test-EvidenceNamespace {
    param([Parameter(Mandatory)] [string] $EvidenceRoot)

    $expectedDirectories = @('nested')
    $expectedFiles = @('alpha.json', 'generation-manifest.json', 'mutation-target.txt', 'nested/beta.bin')
    $errors = [Collections.Generic.List[string]]::new()
    $entries = [Collections.Generic.List[object]]::new()
    $namespaceItems = @((Get-Item -LiteralPath $EvidenceRoot -Force)) + @(Get-ChildItem -LiteralPath $EvidenceRoot -Recurse -Force)
    foreach ($entry in $namespaceItems) {
        $relative = if ($entry.FullName.Equals($EvidenceRoot, [StringComparison]::OrdinalIgnoreCase)) { '.' } else { $entry.FullName.Substring($EvidenceRoot.Length).TrimStart('\').Replace('\', '/') }
        $isReparse = ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
        try {
            $entryStreams = @(Get-Item -LiteralPath $entry.FullName -Stream * -Force -ErrorAction Stop | ForEach-Object { $_.Stream })
        }
        catch {
            $entryStreams = @()
            $errors.Add("Stream enumeration failed for $relative`: $($_.Exception.Message)")
        }
        $entryAcl = Get-Acl -LiteralPath $entry.FullName
        $entries.Add([ordered]@{
                path = $relative
                kind = if ($entry.PSIsContainer) { 'directory' } else { 'file' }
                attributes = [string]$entry.Attributes
                isReparse = $isReparse
                streams = $entryStreams
                owner = $entryAcl.Owner
                sddl = $entryAcl.Sddl
            })
        if ($isReparse) { $errors.Add("Reparse entry: $relative") }
        $namedEntryStreams = @($entryStreams | Where-Object { $_ -notin @(':$DATA', '$DATA') })
        if ($namedEntryStreams.Count -ne 0) { $errors.Add("Named stream for $relative`: $($namedEntryStreams -join ', ')") }
    }

    $actualDirectories = @($entries | Where-Object { $_.kind -eq 'directory' -and $_.path -ne '.' } | ForEach-Object path | Sort-Object)
    $actualFiles = @($entries | Where-Object kind -eq 'file' | ForEach-Object path | Sort-Object)
    if (@(Compare-Object -ReferenceObject ([string[]]($expectedDirectories | Sort-Object)) -DifferenceObject ([string[]]$actualDirectories)).Count -ne 0) {
        $errors.Add("Directory set mismatch: $($actualDirectories -join ', ')")
    }
    if (@(Compare-Object -ReferenceObject ([string[]]($expectedFiles | Sort-Object)) -DifferenceObject ([string[]]$actualFiles)).Count -ne 0) {
        $errors.Add("File set mismatch: $($actualFiles -join ', ')")
    }
    $caseGroups = @($entries | Group-Object { $_.path.ToLowerInvariant() } | Where-Object Count -gt 1)
    foreach ($group in $caseGroups) { $errors.Add("Case-fold collision: $($group.Name)") }

    $inventory = @(Get-EvidenceInventory -EvidenceRoot $EvidenceRoot)
    foreach ($member in $inventory) {
        if ($member.linkCount -ne 1) { $errors.Add("Non-unique link count for $($member.path): $($member.linkCount)") }
        $namedStreams = @($member.streams | Where-Object { $_ -notin @(':$DATA', '$DATA') })
        if ($namedStreams.Count -ne 0) { $errors.Add("Named stream for $($member.path): $($namedStreams -join ', ')") }
    }
    $identityGroups = @($inventory | Group-Object { "$($_.volumeSerial):$($_.fileId)" } | Where-Object Count -gt 1)
    foreach ($group in $identityGroups) { $errors.Add("Duplicate file identity: $($group.Name)") }

    $manifestPath = Join-Path $EvidenceRoot 'generation-manifest.json'
    try {
        $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json -Depth 16
        if ($manifest.schema -ne 'mrie.synthetic.vhdx-generation.v1' -or $manifest.generation -ne 'SYNTHETIC_ONLY') {
            $errors.Add('Generation manifest schema or generation marker mismatch.')
        }
        $payloadInventory = @($inventory | Where-Object path -ne 'generation-manifest.json' | Sort-Object path)
        $manifestMembers = @($manifest.files | Sort-Object path)
        if ($payloadInventory.Count -ne $manifestMembers.Count) {
            $errors.Add("Manifest member count mismatch: manifest=$($manifestMembers.Count) actual=$($payloadInventory.Count)")
        }
        for ($index = 0; $index -lt [Math]::Min($payloadInventory.Count, $manifestMembers.Count); $index++) {
            $actual = $payloadInventory[$index]
            $declared = $manifestMembers[$index]
            if ($actual.path -ne $declared.path -or $actual.length -ne [long]$declared.length -or $actual.sha256 -ne [string]$declared.sha256) {
                $errors.Add("Manifest member mismatch at index $index")
            }
        }
    }
    catch {
        $errors.Add("Manifest parse/reconciliation failed: $($_.Exception.Message)")
    }

    return [ordered]@{
        valid = $errors.Count -eq 0
        errors = @($errors)
        entries = @($entries)
        inventory = $inventory
        manifestSha256 = if (Test-Path -LiteralPath $manifestPath) { Get-Sha256 $manifestPath } else { $null }
    }
}

function Invoke-ReadOnlyMutationMatrix {
    param([Parameter(Mandatory)] [string] $EvidenceRoot)

    $target = Join-Path $EvidenceRoot 'mutation-target.txt'
    $createPath = Join-Path $EvidenceRoot 'hostile-create.tmp'
    $renamePath = Join-Path $EvidenceRoot 'hostile-rename.txt'
    $hardLink = Join-Path $EvidenceRoot 'hostile-hardlink.txt'
    $actions = [Collections.Generic.List[object]]::new()
    $actions.Add((Invoke-MutationCapture -Name 'create' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::WriteAllText($createPath, 'x', $script:Utf8NoBom)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'overwrite' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::WriteAllText($target, 'x', $script:Utf8NoBom)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'append' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::AppendAllText($target, 'x', $script:Utf8NoBom)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'truncate' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                $stream = [IO.File]::Open($target, [IO.FileMode]::Truncate, [IO.FileAccess]::Write, [IO.FileShare]::Read)
                $stream.Dispose()
            }))
    $actions.Add((Invoke-MutationCapture -Name 'rename' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::Move($target, $renamePath)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'delete' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::Delete($target)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'hardlink' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                New-Item -ItemType HardLink -Path $hardLink -Target $target -ErrorAction Stop | Out-Null
            }))
    $actions.Add((Invoke-MutationCapture -Name 'ads' -Mutation {
                param($attemptState)
                $attemptState['mutationApiReached'] = $true
                [IO.File]::WriteAllText("$target`:hostile", 'x', $script:Utf8NoBom)
            }))
    $actions.Add((Invoke-MutationCapture -Name 'attributes' -Prepare {
                Get-SyntheticRequestedAttributes
            } -Mutation {
                param($attemptState, $requestedAttributes)
                Invoke-SyntheticAttributeMutationApi -Path $target -RequestedAttributes $requestedAttributes -AttemptState $attemptState
            }))
    $actions.Add((Invoke-MutationCapture -Name 'dacl' -Prepare {
                New-SyntheticDaclMutationCandidate
            } -Mutation {
                param($attemptState, $candidate)
                Invoke-SyntheticDaclMutationApi -Path $target -Candidate $candidate -AttemptState $attemptState
            }))
    $actions.Add((Invoke-MutationCapture -Name 'owner' -Prepare {
                New-SyntheticOwnerMutationCandidate
            } -Mutation {
                param($attemptState, $candidate)
                Invoke-SyntheticOwnerMutationApi -Path $target -Candidate $candidate -AttemptState $attemptState
            }))
    Assert-ExactMutationOperationSet -Records @($actions) -Label 'Protected mutation matrix' -Protected
    return @($actions)
}

function Invoke-MappedChild {
    $paths = Get-RunPaths -ValidatedRunId $RunId
    Assert-ExactPath -Observed $RequestPath -Expected $paths.MappingRequest -Label 'Mapping request' | Out-Null
    $request = Get-Content -LiteralPath $RequestPath -Raw | ConvertFrom-Json
    $expectedImage = Join-Path $paths.Adversary 'mapped-control.vhdx'
    $expectedReady = Join-Path $paths.Control 'mapping-ready.json'
    $expectedClose = Join-Path $paths.Control 'mapping-close-handle.signal'
    $expectedClosed = Join-Path $paths.Control 'mapping-handle-closed.signal'
    $expectedWrite = Join-Path $paths.Control 'mapping-write.signal'
    $expectedResult = Join-Path $paths.Control 'mapping-result.json'
    $expectedStop = Join-Path $paths.Control 'mapping-stop.signal'
    Assert-ExactPath -Observed ([string]$request.imagePath) -Expected $expectedImage -Label 'Mapped image' | Out-Null
    Assert-ExactPath -Observed ([string]$request.readyPath) -Expected $expectedReady -Label 'Mapping-ready' | Out-Null
    Assert-ExactPath -Observed ([string]$request.closeHandleSignal) -Expected $expectedClose -Label 'Mapping-close signal' | Out-Null
    Assert-ExactPath -Observed ([string]$request.handleClosedPath) -Expected $expectedClosed -Label 'Mapping-closed signal' | Out-Null
    Assert-ExactPath -Observed ([string]$request.writeSignal) -Expected $expectedWrite -Label 'Mapping-write signal' | Out-Null
    Assert-ExactPath -Observed ([string]$request.resultPath) -Expected $expectedResult -Label 'Mapping result' | Out-Null
    Assert-ExactPath -Observed ([string]$request.stopSignal) -Expected $expectedStop -Label 'Mapping-stop signal' | Out-Null
    $mappedLength = (Get-Item -LiteralPath $expectedImage -Force).Length
    if ([long]$request.offset -lt 0 -or [long]$request.offset -ge $mappedLength) {
        throw "Mapped write offset is outside the exact sacrificial image: $($request.offset)"
    }
    if ([int]$request.newByte -lt 0 -or [int]$request.newByte -gt 255) {
        throw "Mapped write byte is outside the byte range: $($request.newByte)"
    }
    $stream = $null
    $mapping = $null
    $view = $null
    try {
        $stream = [IO.FileStream]::new(
            [string]$request.imagePath,
            [IO.FileMode]::Open,
            [IO.FileAccess]::ReadWrite,
            [IO.FileShare]'ReadWrite, Delete')
        $mapping = [IO.MemoryMappedFiles.MemoryMappedFile]::CreateFromFile(
            $stream,
            [Management.Automation.Language.NullString]::Value,
            0,
            [IO.MemoryMappedFiles.MemoryMappedFileAccess]::ReadWrite,
            [IO.HandleInheritability]::None,
            $true)
        $view = $mapping.CreateViewAccessor(0, 0, [IO.MemoryMappedFiles.MemoryMappedFileAccess]::ReadWrite)
        Write-AtomicJson -Path ([string]$request.readyPath) -Value ([ordered]@{
                pid = $PID
                isAdministrator = Test-IsAdministrator
                identity = [Security.Principal.WindowsIdentity]::GetCurrent().Name
            })
        if (-not (Wait-ForPathOrStop -Path ([string]$request.closeHandleSignal) -StopPath ([string]$request.stopSignal))) { return }
        $stream.Dispose()
        $stream = $null
        Write-Signal -Path ([string]$request.handleClosedPath)
        if (-not (Wait-ForPathOrStop -Path ([string]$request.writeSignal) -StopPath ([string]$request.stopSignal))) { return }
        $view.Write([long]$request.offset, [byte]$request.newByte)
        $view.Flush()
        Write-AtomicJson -Path ([string]$request.resultPath) -Value ([ordered]@{ succeeded = $true; pid = $PID; newByte = [int]$request.newByte })
        Wait-ForPath -Path ([string]$request.stopSignal)
    }
    catch {
        Write-AtomicJson -Path ([string]$request.resultPath) -Value ([ordered]@{
                succeeded = $false
                pid = $PID
                errorType = $_.Exception.GetType().FullName
                hresult = ('0x{0:X8}' -f ([int64]$_.Exception.HResult -band 0xFFFFFFFFL))
                message = $_.Exception.Message
            })
        throw
    }
    finally {
        if ($null -ne $view) { $view.Dispose() }
        if ($null -ne $mapping) { $mapping.Dispose() }
        if ($null -ne $stream) { $stream.Dispose() }
    }
}

function Invoke-ReaderChild {
    $paths = Get-RunPaths -ValidatedRunId $RunId
    $readerFailurePath = $paths.ReaderFailure
    $readerPhase = 'dispatch-preflight'
    $readerStartedAtUtc = [DateTimeOffset]::UtcNow
    $readerIdentity = $null
    $readerSid = $null
    $readerIsAdministrator = $null
    $readerReadyPublished = $false
    try {
        $windowsIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
        try {
            $readerIdentity = $windowsIdentity.Name
            $readerSid = $windowsIdentity.User.Value
        }
        finally {
            $windowsIdentity.Dispose()
        }
        $readerIsAdministrator = Test-IsAdministrator
        if ([string]::IsNullOrWhiteSpace($RequestPath)) {
            throw 'RequestPath is required for ReaderChild mode.'
        }
        Assert-ExactPath -Observed $RequestPath -Expected $paths.ReaderRequest -Label 'Reader request' | Out-Null
        Assert-ContainedPath -Path $RequestPath -Parent $script:PrototypeDataRoot | Out-Null
        Assert-NoExistingReparseComponent -Path $RequestPath

        $readerPhase = 'read-and-validate-request'
        $request = Get-Content -LiteralPath $RequestPath -Raw | ConvertFrom-Json
        Assert-RequiredRecordProperties -Record $request -Required @(
            'evidenceRoot', 'imagePath', 'readerSid', 'hostAlias', 'crossVolumeLink',
            'readyPath', 'raceStartSignal', 'raceEnteredPath', 'raceProgressPath',
            'postLinearizationSignal', 'postLinearizationAck', 'raceStopSignal',
            'resultPath') -Label 'Reader request' -Exact
        if (-not ([string]$request.readerSid).Equals($readerSid, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Reader request SID does not match the child token SID: $($request.readerSid)"
        }
        $evidenceRoot = Join-Path $paths.ReadOnlyMount 'MRIE_EVIDENCE'
        $hostAlias = Join-Path $paths.Adversary 'sealed-host-alias.vhdx'
        $crossVolumeLinkPath = Join-Path $paths.Adversary 'guest-cross-volume.link'
        $expectedReady = Join-Path $paths.Control 'reader-ready.json'
        $expectedRaceStart = Join-Path $paths.Control 'reader-race-start.signal'
        $expectedRaceEntered = Join-Path $paths.Control 'reader-race-entered.signal'
        $expectedRaceProgress = Join-Path $paths.Control 'reader-race-progress.txt'
        $expectedPostLinearization = Join-Path $paths.Control 'reader-post-linearization.signal'
        $expectedPostLinearizationAck = Join-Path $paths.Control 'reader-post-linearization-ack.json'
        $expectedRaceStop = Join-Path $paths.Control 'reader-race-stop.signal'
        $expectedResult = Join-Path $paths.Control 'reader-result.json'
        Assert-ExactPath -Observed ([string]$request.evidenceRoot) -Expected $evidenceRoot -Label 'Reader evidence root' | Out-Null
        Assert-ExactPath -Observed ([string]$request.hostAlias) -Expected $hostAlias -Label 'Host alias' | Out-Null
        Assert-ExactPath -Observed ([string]$request.crossVolumeLink) -Expected $crossVolumeLinkPath -Label 'Cross-volume link' | Out-Null
        Assert-ExactPath -Observed ([string]$request.readyPath) -Expected $expectedReady -Label 'Reader-ready' | Out-Null
        Assert-ExactPath -Observed ([string]$request.raceStartSignal) -Expected $expectedRaceStart -Label 'Race-start signal' | Out-Null
        Assert-ExactPath -Observed ([string]$request.raceEnteredPath) -Expected $expectedRaceEntered -Label 'Race-entered signal' | Out-Null
        Assert-ExactPath -Observed ([string]$request.raceProgressPath) -Expected $expectedRaceProgress -Label 'Race-progress counter' | Out-Null
        Assert-ExactPath -Observed ([string]$request.postLinearizationSignal) -Expected $expectedPostLinearization -Label 'Post-linearization signal' | Out-Null
        Assert-ExactPath -Observed ([string]$request.postLinearizationAck) -Expected $expectedPostLinearizationAck -Label 'Post-linearization acknowledgement' | Out-Null
        Assert-ExactPath -Observed ([string]$request.raceStopSignal) -Expected $expectedRaceStop -Label 'Race-stop signal' | Out-Null
        Assert-ExactPath -Observed ([string]$request.resultPath) -Expected $expectedResult -Label 'Reader result' | Out-Null
        $imagePath = Assert-ContainedPath -Path ([string]$request.imagePath) -Parent $paths.Custody
        if ([IO.Path]::GetFileName($imagePath) -notmatch '^[0-9a-f]{64}\.vhdx$') {
            throw "Reader image is not a content-addressed VHDX: $imagePath"
        }
        Assert-NoExistingReparseComponent -Path $imagePath
        $target = Join-Path $evidenceRoot 'mutation-target.txt'
        $script:ReaderDigest = $null

        $readerPhase = 'run-guest-mutation-controls'
        $actions = Invoke-ReadOnlyMutationMatrix -EvidenceRoot $evidenceRoot

        $readerPhase = 'run-reader-digest-control'
        $read = Invoke-ActionCapture 'read' { $script:ReaderDigest = Get-Sha256 $target }

        $readerPhase = 'run-host-container-controls'
        $hostAliasCreate = Invoke-ActionCapture 'outer_host_hardlink' {
            New-Item -ItemType HardLink -Path $hostAlias -Target $imagePath -ErrorAction Stop | Out-Null
        }
        $hostAliasWrite = Invoke-ActionCapture 'outer_alias_write_open' {
            $stream = [IO.FileStream]::new($hostAlias, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::Read)
            $stream.Dispose()
        }
        $hostCanonicalWrite = Invoke-ActionCapture 'outer_canonical_write_open' {
            $stream = [IO.FileStream]::new($imagePath, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::Read)
            $stream.Dispose()
        }
        $hostAds = Invoke-ActionCapture 'outer_host_ads' {
            [IO.File]::WriteAllText(($imagePath + ':hostile'), 'x', $script:Utf8NoBom)
        }
        $hostDacl = Invoke-ActionCapture 'outer_host_dacl' {
            $candidate = Get-Acl -LiteralPath $imagePath
            $candidate.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new('BUILTIN\Users', 'Write', 'Allow'))
            Set-Acl -LiteralPath $imagePath -AclObject $candidate
        }
        $crossVolume = Invoke-ActionCapture 'cross_volume_hardlink' {
            New-Item -ItemType HardLink -Path $crossVolumeLinkPath -Target $target -ErrorAction Stop | Out-Null
        }

        $readerPhase = 'publish-ready'
        Write-AtomicJson -Path ([string]$request.readyPath) -Value ([ordered]@{
                schema = 'mrie.phase3b.reader-child-ready.v1'
                succeeded = $true
                ready = $true
                phase = 'ready'
                pid = $PID
                isAdministrator = $readerIsAdministrator
                identity = $readerIdentity
                sid = $readerSid
            })
        $readerReadyPublished = $true

        $readerPhase = 'wait-race-start'
        if (-not (Wait-ForPathOrStop -Path $expectedRaceStart -StopPath $expectedRaceStop)) {
            throw 'Reader stop signal was observed before the race-start milestone.'
        }

        $readerPhase = 'run-hardlink-race'
        $raceStartedAt = [DateTimeOffset]::UtcNow
        $raceAttempts = [Collections.Generic.List[object]]::new()
        $postLinearizationAcknowledged = $false
        for ($index = 0; $index -lt 10000; $index++) {
            if (Test-Path -LiteralPath $expectedRaceStop) { break }
            $link = Join-Path $evidenceRoot ('race-{0:D4}.link' -f $index)
            $attemptStartedAt = [DateTimeOffset]::UtcNow
            $postSignalObserved = Test-Path -LiteralPath $expectedPostLinearization
            $attempt = Invoke-ActionCapture "hardlink_race_$index" { New-Item -ItemType HardLink -Path $link -Target $target -ErrorAction Stop | Out-Null }
            $attemptEndedAt = [DateTimeOffset]::UtcNow
            $raceAttempts.Add($attempt)
            [IO.File]::WriteAllText($expectedRaceProgress, [string]$raceAttempts.Count, $script:Utf8NoBom)
            if ($raceAttempts.Count -eq 1) { Write-Signal -Path $expectedRaceEntered }
            if ($postSignalObserved -and -not $postLinearizationAcknowledged) {
                Write-AtomicJson -Path $expectedPostLinearizationAck -Value ([ordered]@{
                        schema = 'mrie.phase3b.reader-child-post-linearization-ack.v1'
                        pid = $PID
                        attemptNumber = $raceAttempts.Count
                        attemptStartedAtUtc = $attemptStartedAt.ToString('O')
                        attemptEndedAtUtc = $attemptEndedAt.ToString('O')
                        succeeded = [bool]$attempt.succeeded
                        observedPostLinearizationSignal = $true
                    })
                $postLinearizationAcknowledged = $true
            }
            Start-Sleep -Milliseconds 1
        }
        if (-not (Test-Path -LiteralPath $expectedRaceStop -PathType Leaf)) {
            throw 'Reader hard-link race exhausted its attempt bound before the parent stop signal.'
        }
        if ($raceAttempts.Count -le 0 -or -not (Test-Path -LiteralPath $expectedRaceEntered -PathType Leaf)) {
            throw 'Reader hard-link race ended without publishing the race-entered milestone.'
        }
        if (-not $postLinearizationAcknowledged -or -not (Test-Path -LiteralPath $expectedPostLinearizationAck -PathType Leaf)) {
            throw 'Reader hard-link race ended without publishing the post-linearization acknowledgement.'
        }
        $raceEndedAt = [DateTimeOffset]::UtcNow
        $succeeded = @($raceAttempts | Where-Object succeeded).Count

        $readerPhase = 'publish-result'
        Write-AtomicJson -Path ([string]$request.resultPath) -Value ([ordered]@{
                schema = 'mrie.phase3b.reader-child-result.v1'
                succeeded = $true
                ready = $true
                phase = 'completed'
                pid = $PID
                isAdministrator = $readerIsAdministrator
                identity = $readerIdentity
                sid = $readerSid
                read = $read
                readDigest = $script:ReaderDigest
                mutations = $actions
                hostAliasCreate = $hostAliasCreate
                hostAliasWrite = $hostAliasWrite
                hostCanonicalWrite = $hostCanonicalWrite
                hostAds = $hostAds
                hostDacl = $hostDacl
                crossVolumeHardLink = $crossVolume
                hardLinkRaceAttempts = $raceAttempts.Count
                hardLinkRaceSuccesses = $succeeded
                hardLinkRaceStartedAtUtc = $raceStartedAt.ToString('O')
                hardLinkRaceEndedAtUtc = $raceEndedAt.ToString('O')
            })
        $readerPhase = 'completed'
    }
    catch {
        $originalError = $_
        $outerException = $originalError.Exception
        $leafException = $outerException
        $nativeException = $null
        $exceptionCursor = $outerException
        while ($null -ne $exceptionCursor) {
            if ($exceptionCursor -is [ComponentModel.Win32Exception]) {
                $nativeException = $exceptionCursor
            }
            $leafException = $exceptionCursor
            $exceptionCursor = $exceptionCursor.InnerException
        }
        try {
            if (-not (Test-Path -LiteralPath $readerFailurePath -PathType Leaf)) {
                Write-AtomicJson -Path $readerFailurePath -Value ([ordered]@{
                        schema = 'mrie.phase3b.reader-child-failure.v1'
                        succeeded = $false
                        ready = $readerReadyPublished
                        phase = $readerPhase
                        pid = $PID
                        identity = $readerIdentity
                        sid = $readerSid
                        isAdministrator = $readerIsAdministrator
                        startedAtUtc = $readerStartedAtUtc.ToString('O')
                        failedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
                        errorType = $leafException.GetType().FullName
                        outerType = $outerException.GetType().FullName
                        hresult = ('0x{0:X8}' -f ([int64]$leafException.HResult -band 0xFFFFFFFFL))
                        hresultSigned = [int]$leafException.HResult
                        nativeErrorCode = if ($null -ne $nativeException) { $nativeException.NativeErrorCode } else { $null }
                        nativeErrorType = if ($null -ne $nativeException) { $nativeException.GetType().FullName } else { $null }
                        nativeMessage = if ($null -ne $nativeException) { $nativeException.Message } else { $null }
                        message = $leafException.Message
                        scriptStack = $originalError.ScriptStackTrace
                    })
            }
        }
        catch {
        }
        throw $originalError
    }
}


function Invoke-NonElevatedRequest {
    param(
        [Parameter(Mandatory)] [ValidateSet('MappedChild', 'ReaderChild')] [string] $ChildMode,
        [Parameter(Mandatory)] [string] $ChildRequestPath
    )

    $pwsh = Join-Path $PSHOME 'pwsh.exe'
    $quotedScript = '"' + $PSCommandPath.Replace('"', '""') + '"'
    $quotedRequest = '"' + $ChildRequestPath.Replace('"', '""') + '"'
    $argumentLine = "-NoProfile -ExecutionPolicy Bypass -File $quotedScript -Mode $ChildMode -RunId $RunId -RequestPath $quotedRequest"
    return Start-Process -FilePath $pwsh -ArgumentList $argumentLine -WorkingDirectory (Get-ProjectRoot) -WindowStyle Hidden -PassThru
}

function Invoke-Orchestrator {
    if ([string]::IsNullOrWhiteSpace($RunId)) {
        $script:RunId = 'vhdx-synthetic-{0}-{1}' -f ([DateTimeOffset]::UtcNow.ToString('yyyyMMddTHHmmssZ').ToLowerInvariant()), ([Guid]::NewGuid().ToString('N').Substring(0, 8))
        Set-Variable -Name RunId -Value $script:RunId -Scope Script
    }
    $paths = Get-RunPaths -ValidatedRunId $RunId
    Assert-NoExistingReparseComponent -Path $script:PrototypeDataRoot
    Assert-NoExistingReparseComponent -Path $script:PrototypeReportRoot

    if (Test-IsAdministrator) {
        throw 'Run mode must start from a non-elevated token so filtered child probes can be orchestrated. Use the visible UAC prompt; do not invoke Run from an elevated shell.'
    }

    $orchestratorGuards = [Collections.Generic.List[IDisposable]]::new()
    foreach ($directory in @($paths.RunRoot, $paths.Control, $paths.ReportRoot)) {
        if (Test-Path -LiteralPath $directory) { throw "Prototype orchestration root already exists: $directory" }
    }
    [IO.Directory]::CreateDirectory($paths.Control) | Out-Null
    [IO.Directory]::CreateDirectory($paths.ReportRoot) | Out-Null
    Assert-NoExistingReparseComponent -Path $paths.Control
    Assert-NoExistingReparseComponent -Path $paths.ReportRoot
    $orchestratorNativeTemporary = Join-Path $paths.Control 'orchestrator-native-tmp'
    [IO.Directory]::CreateDirectory($orchestratorNativeTemporary) | Out-Null
    Import-NativePrototypeApi -TemporaryRoot $orchestratorNativeTemporary
    foreach ($guardedDirectory in @($paths.RunRoot, $paths.Control, $paths.ReportRoot)) {
        $directoryGuard = [MrieVhdxPrototype.NativeFile]::OpenDirectoryGuard($guardedDirectory)
        $directoryIdentity = [MrieVhdxPrototype.NativeFile]::IdentityFromHandle($directoryGuard)
        if (($directoryIdentity.FileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0) {
            $directoryGuard.Dispose()
            throw "Prototype orchestration guard resolved a reparse directory: $guardedDirectory"
        }
        $orchestratorGuards.Add($directoryGuard)
    }
    Set-OrchestratorDirectoryAcl -Path $paths.RunRoot -CurrentUserRights ReadAndExecute
    Set-OrchestratorDirectoryAcl -Path $paths.Control -CurrentUserRights Modify
    Set-OrchestratorDirectoryAcl -Path $paths.ReportRoot -CurrentUserRights ReadAndExecute

    $pwsh = Join-Path $PSHOME 'pwsh.exe'
    $quotedScript = '"' + $PSCommandPath.Replace('"', '""') + '"'
    $argumentLine = "-NoProfile -ExecutionPolicy Bypass -File $quotedScript -Mode Elevated -RunId $RunId"
    try {
        $worker = Start-Process -FilePath $pwsh -Verb RunAs -ArgumentList $argumentLine -WorkingDirectory (Get-ProjectRoot) -WindowStyle Hidden -PassThru
    }
    catch {
        foreach ($guard in $orchestratorGuards) { $guard.Dispose() }
        throw "The visible UAC elevation was not completed: $($_.Exception.Message)"
    }

    $workerStartTime = $worker.StartTime
    $mappingChild = $null
    $mappingChildStartTime = $null
    $readerChild = $null
    $readerChildStartTime = $null
    $orchestrationError = $null
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        while (-not $worker.HasExited) {
            $worker.Refresh()
            if ($null -eq $mappingChild -and (Test-Path -LiteralPath $paths.MappingRequest)) {
                $mappingChild = Invoke-NonElevatedRequest -ChildMode MappedChild -ChildRequestPath $paths.MappingRequest
                $mappingChildStartTime = $mappingChild.StartTime
                Write-AtomicJson -Path (Join-Path $paths.Control 'mapping-launch.json') -Value ([ordered]@{ pid = $mappingChild.Id; startedAtUtc = $mappingChildStartTime.ToUniversalTime().ToString('O') })
            }
            if ($null -eq $readerChild -and (Test-Path -LiteralPath $paths.ReaderRequest)) {
                $readerChild = Invoke-NonElevatedRequest -ChildMode ReaderChild -ChildRequestPath $paths.ReaderRequest
                $readerChildStartTime = $readerChild.StartTime
                Write-AtomicJson -Path $paths.ReaderLaunch -Value ([ordered]@{
                        schema = 'mrie.phase3b.reader-child-launch.v1'
                        pid = $readerChild.Id
                        startedAtUtc = $readerChildStartTime.ToUniversalTime().ToString('O')
                    })
            }
            if ($timer.Elapsed.TotalMinutes -ge 12) {
                throw 'Elevated prototype exceeded the 12-minute orchestration limit.'
            }
            Start-Sleep -Milliseconds 200
        }
    }
    catch {
        $orchestrationError = $_
    }
    finally {
        if ($null -ne $orchestrationError -or -not $worker.HasExited) {
            foreach ($signal in @(
                    'mapping-stop.signal',
                    'reader-race-stop.signal')) {
                try {
                    $signalPath = Join-Path $paths.Control $signal
                    if (Test-Path -LiteralPath $paths.Control) { Write-Signal $signalPath }
                }
                catch { }
            }
        }
        $joinErrors = [Collections.Generic.List[string]]::new()
        if ($null -ne $mappingChild) {
            try { Stop-ExactOwnedProcess -Process $mappingChild -ExpectedStartTime $mappingChildStartTime }
            catch { $joinErrors.Add("mapping-child: $($_.Exception.Message)") }
        }
        if ($null -ne $readerChild) {
            try { Stop-ExactOwnedProcess -Process $readerChild -ExpectedStartTime $readerChildStartTime }
            catch { $joinErrors.Add("reader-child: $($_.Exception.Message)") }
        }
        try {
            if (-not $worker.HasExited) {
                Stop-ExactOwnedProcess -Process $worker -ExpectedStartTime $workerStartTime -JoinSeconds 90
            }
        }
        catch { $joinErrors.Add("elevated-worker: $($_.Exception.Message)") }
        foreach ($guard in $orchestratorGuards) {
            try { $guard.Dispose() } catch { $joinErrors.Add("orchestrator-guard: $($_.Exception.Message)") }
        }
        if ($joinErrors.Count -ne 0 -and $null -eq $orchestrationError) {
            $orchestrationError = [Management.Automation.ErrorRecord]::new(
                [InvalidOperationException]::new("Owned-process/guard cleanup failed: $($joinErrors -join '; ')"),
                'PrototypeOwnedProcessJoinFailed',
                [Management.Automation.ErrorCategory]::CloseError,
                $null)
        }
    }
    if ($null -ne $orchestrationError) {
        throw $orchestrationError
    }
    $worker.WaitForExit()
    if (-not (Test-Path -LiteralPath $paths.Result)) {
        throw "Elevated worker produced no result: $($paths.Result)"
    }
    $result = Get-Content -LiteralPath $paths.Result -Raw | ConvertFrom-Json
    $result | ConvertTo-Json -Depth 32
    if ($worker.ExitCode -notin @(0, 3)) {
        throw "Elevated prototype failed with exit code $($worker.ExitCode). Result: $($paths.Result)"
    }
    if ($worker.ExitCode -eq 3) { exit 3 }
}

function Invoke-ElevatedPrototype {
    param([Parameter(Mandatory)] [Collections.IDictionary] $Paths)

    if (-not (Test-IsAdministrator)) {
        throw 'Elevated administrator token required.'
    }

    $started = [DateTimeOffset]::UtcNow
    $buildingImage = Join-Path $Paths.Builder 'synthetic.building.vhdx'
    $expectedVirtualSize = 128MB
    $finalImage = $null
    $mappingChildStop = $null
    $readerRaceStop = $null
    $mappingChildPid = $null
    $readerChildPid = $null
    $readOnlyHandle = $null
    $hostGuard = $null
    $readOnlyAttached = $false
    $buildingAttached = $false
    $buildMountAccessAdded = $false
    $buildPartition = $null
    $readOnlyPartition = $null
    $buildDiskNumber = $null
    $diskNumber = $null
    $workerDirectoryGuards = [Collections.Generic.List[IDisposable]]::new()
    $cleanup = [ordered]@{ attempted = $false; succeeded = $false; runRootRemoved = $false; preserved = $false; residual = @() }
    $workerError = $null
    $workerPhase = 'initialization'
    $planCompleted = $false

    try {
        $workerPhase = 'preflight'
        Get-ProjectRoot | Out-Null
        Assert-ContainedPath -Path $Paths.RunRoot -Parent $script:PrototypeDataRoot | Out-Null
        Assert-NoExistingReparseComponent -Path $Paths.RunRoot
        if (-not (Test-Path -LiteralPath $Paths.RunRoot -PathType Container)) {
            throw "Orchestrator-created run root is missing: $($Paths.RunRoot)"
        }
        foreach ($directory in @(
                $Paths.Builder,
                $Paths.Custody,
                $Paths.Adversary,
                $Paths.Control,
                $Paths.Catalog,
                $Paths.BuildMount,
                $Paths.ReadOnlyMount,
                $Paths.ReportRoot)) {
            [IO.Directory]::CreateDirectory($directory) | Out-Null
        }
        Assert-NoExistingReparseComponent -Path $Paths.RunRoot
        $nativeTemporary = Join-Path $Paths.Control 'tmp'
        [IO.Directory]::CreateDirectory($nativeTemporary) | Out-Null
        Import-NativePrototypeApi -TemporaryRoot $nativeTemporary
        [MrieVhdxPrototype.NativePrivilege]::Enable('SeManageVolumePrivilege')
        $manageVolumePrivilege = $true
        Set-ProtectedDirectoryAcl -Path $Paths.RunRoot -ReaderTraverse
        Set-ChildWritableDirectoryAcl -Path $Paths.Control
        Set-ChildWritableDirectoryAcl -Path $Paths.Adversary
        Set-ProtectedDirectoryAcl -Path $Paths.ReportRoot -ReaderTraverse
        foreach ($guardedDirectory in @($Paths.RunRoot, $Paths.Control, $Paths.Adversary, $Paths.Builder, $Paths.Custody, $Paths.Catalog, $Paths.ReportRoot)) {
            $directoryGuard = [MrieVhdxPrototype.NativeFile]::OpenDirectoryGuard($guardedDirectory)
            $directoryIdentity = [MrieVhdxPrototype.NativeFile]::IdentityFromHandle($directoryGuard)
            if (($directoryIdentity.FileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0) {
                $directoryGuard.Dispose()
                throw "Elevated directory guard resolved a reparse directory: $guardedDirectory"
            }
            $workerDirectoryGuards.Add($directoryGuard)
        }

        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $readerSid = $identity.User.Value
        $attachmentSddl = [MrieVhdxPrototype.VirtualDisk]::AttachmentSecurityDescriptor($readerSid)
        $projectVolume = Get-Volume -DriveLetter C
        $projectRootAttributes = (Get-Item -LiteralPath (Get-ProjectRoot) -Force).Attributes
        $script:Facts.host = [ordered]@{
            osVersion = [Environment]::OSVersion.VersionString
            osBuild = [Environment]::OSVersion.Version.Build
            powerShell = $PSVersionTable.PSVersion.ToString()
            identity = $identity.Name
            sid = $identity.User.Value
            isAdministrator = $true
            projectVolume = ($projectVolume | Select-Object DriveLetter, FileSystem, DriveType, HealthStatus, OperationalStatus)
            projectRootAttributes = [string]$projectRootAttributes
            manageVolumePrivilegeEnabled = [bool]$manageVolumePrivilege
        }
        $script:Facts.harnessCommit = (& git -C (Get-ProjectRoot) rev-parse HEAD).Trim()
        $committedBlobOutput = & git -C (Get-ProjectRoot) rev-parse 'HEAD:scripts/prototypes/phase3b_vhdx_host_prototype.ps1' 2>$null
        $committedBlobExit = $LASTEXITCODE
        $script:Facts.harness = [ordered]@{
            path = $PSCommandPath
            sha256 = Get-Sha256 $PSCommandPath
            workingTreeBlob = (& git -C (Get-ProjectRoot) hash-object -- $PSCommandPath).Trim()
            committedBlob = if ($committedBlobExit -eq 0 -and -not [string]::IsNullOrWhiteSpace([string]$committedBlobOutput)) { ([string]$committedBlobOutput).Trim() } else { $null }
            dirty = [bool](& git -C (Get-ProjectRoot) status --porcelain -- 'scripts/prototypes/phase3b_vhdx_host_prototype.ps1')
        }
        Add-ProbeResult -Id 'S-01' -Status PASS -Summary 'All constructed artifact paths are confined to the exact synthetic run and report subtrees; the harness has no acquisition or historical-raw input.' -Evidence @{ runRoot = $Paths.RunRoot; reportRoot = $Paths.ReportRoot } -Core
        Add-ProbeResult -Id 'S-04' -Status PASS -Summary 'Run and cleanup targets passed exact containment and existing-component reparse checks.' -Evidence @{ runRoot = $Paths.RunRoot } -Core
        $hostCapabilityValid = (
            [string]$projectVolume.FileSystem -eq 'NTFS' -and
            [string]$projectVolume.DriveType -eq 'Fixed' -and
            [string]$projectVolume.HealthStatus -eq 'Healthy' -and
            ($projectRootAttributes -band ([IO.FileAttributes]::Compressed -bor [IO.FileAttributes]::Encrypted -bor [IO.FileAttributes]::ReparsePoint)) -eq 0 -and
            $manageVolumePrivilege -and
            $script:NativeLoaded)
        if ($hostCapabilityValid) {
            Add-ProbeResult -Id 'S-05' -Status PASS -Summary 'Explicit preflight confirms healthy fixed local NTFS, a non-reparse/non-compressed project root, enabled volume-management privilege, and compiled native APIs without installation.' -Evidence $script:Facts.host -Core
        }
        else {
            Add-ProbeResult -Id 'S-05' -Status FAIL -Summary 'The host failed one or more explicit local-NTFS or native-capability predicates.' -Evidence $script:Facts.host -Core
            throw 'Host capability preflight failed.'
        }
        Add-ProbeResult -Id 'S-06' -Status BLOCKED -Summary 'The same-account orchestration request channel is path-constrained but is not cryptographically authenticated against a malicious sibling process.' -Evidence @{ controlRoot = $Paths.Control }

        $workerPhase = 'create-fixed-vhdx'
        $diskpartScript = Join-Path $Paths.Control 'create-vhdx.txt'
        $diskpartLog = Join-Path $Paths.ReportRoot 'diskpart-create.log'
        $diskpartBody = "create vdisk file=`"$buildingImage`" maximum=128 type=fixed`r`nexit`r`n"
        [IO.File]::WriteAllText($diskpartScript, $diskpartBody, [Text.Encoding]::ASCII)
        $diskpartOutput = (& diskpart.exe /s $diskpartScript 2>&1 | Out-String)
        $diskpartExit = $LASTEXITCODE
        [IO.File]::WriteAllText($diskpartLog, $diskpartOutput, $script:Utf8NoBom)
        if ($diskpartExit -ne 0 -or -not (Test-Path -LiteralPath $buildingImage)) {
            throw "DiskPart fixed-VHDX creation failed with exit code $diskpartExit."
        }
        $buildingItem = Get-Item -LiteralPath $buildingImage -Force
        if ($buildingItem.PSIsContainer) {
            throw 'DiskPart output is not a regular image file.'
        }
        if (($buildingItem.Attributes -band ([IO.FileAttributes]::Compressed -bor [IO.FileAttributes]::Encrypted -bor [IO.FileAttributes]::ReparsePoint)) -ne 0) {
            throw "Image has forbidden host attributes: $($buildingItem.Attributes)"
        }

        $workerPhase = 'inspect-fixed-vhdx'
        $informationHandle = [MrieVhdxPrototype.VirtualDisk]::OpenReadOnly($buildingImage)
        try {
            $subtype = [MrieVhdxPrototype.VirtualDisk]::ProviderSubtype($informationHandle)
        }
        finally {
            $informationHandle.Dispose()
        }
        if ($subtype -ne 2) {
            Add-ProbeResult -Id 'B-01' -Status FAIL -Summary 'DiskPart image is not the required fixed provider subtype.' -Evidence @{ providerSubtype = $subtype } -Core
            throw "Expected fixed provider subtype 2; observed $subtype."
        }
        Add-ProbeResult -Id 'B-01' -Status PASS -Summary 'Native virtual-disk information reports provider subtype 2 (fixed VHDX).' -Evidence @{ providerSubtype = $subtype; size = $buildingItem.Length } -Core

        $workerPhase = 'mount-builder-vhdx-readwrite'
        $mountResult = Mount-DiskImage -ImagePath $buildingImage -StorageType VHDX -Access ReadWrite -NoDriveLetter -PassThru -ErrorAction Stop
        $buildingAttached = $true
        $workerPhase = 'verify-builder-mount'
        $binding = Wait-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle RAW -ExpectedReadOnly $false
        $mountState = $binding.Image
        $disk = $binding.Disk
        $buildDiskNumber = $binding.DiskNumber
        $script:Facts.builderMount = [ordered]@{
            imagePath = [string]$mountState.ImagePath
            storageType = [int]$mountState.StorageType
            attached = [bool]$mountState.Attached
            devicePath = [string]$mountState.DevicePath
            diskNumber = $buildDiskNumber
            diskUniqueId = [string]$disk.UniqueId
            diskBusType = [string]$disk.BusType
            diskSize = [long]$disk.Size
        }
        $workerPhase = 'initialize-builder-gpt'
        $binding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle RAW -ExpectedReadOnly $false
        $disk = Initialize-Disk -InputObject $binding.Disk -PartitionStyle GPT -PassThru -ErrorAction Stop
        $workerPhase = 'create-builder-partition'
        $binding = Wait-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
        $disk = $binding.Disk
        $buildPartition = New-Partition -InputObject $disk -UseMaximumSize -GptType '{ebd0a0a2-b9e5-4433-87c0-68b6b72699c7}' -ErrorAction Stop
        if ([int]$buildPartition.DiskNumber -ne [int]$disk.Number) {
            throw 'New-Partition returned a partition outside the exact bound synthetic disk.'
        }
        $workerPhase = 'disable-builder-default-drive-letter'
        Set-Partition -InputObject $buildPartition -NoDefaultDriveLetter $true -ErrorAction Stop
        $workerPhase = 'format-builder-ntfs'
        $binding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
        $partitionCandidates = @($binding.Disk | Get-Partition -ErrorAction Stop | Where-Object { $_.PartitionNumber -eq $buildPartition.PartitionNumber })
        if ($partitionCandidates.Count -ne 1) {
            throw "Expected the new partition exactly once on the bound synthetic disk; observed $($partitionCandidates.Count)."
        }
        $buildPartition = $partitionCandidates[0]
        Format-Volume -Partition $buildPartition -FileSystem NTFS -NewFileSystemLabel 'MRIE_SYNTH_V1' -AllocationUnitSize 4096 -ShortFileNameSupport $false -Force -Confirm:$false -ErrorAction Stop | Out-Null
        $workerPhase = 'mount-builder-folder'
        $binding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
        $partitionCandidates = @($binding.Disk | Get-Partition -ErrorAction Stop | Where-Object { $_.PartitionNumber -eq $buildPartition.PartitionNumber })
        if ($partitionCandidates.Count -ne 1) {
            throw "Formatted synthetic partition binding was not unique; observed $($partitionCandidates.Count)."
        }
        $buildPartition = $partitionCandidates[0]
        Add-PartitionAccessPath -InputObject $buildPartition -AccessPath $Paths.BuildMount -ErrorAction Stop
        $buildMountAccessAdded = $true

        $binding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
        $allBuildPartitions = @($binding.Disk | Get-Partition -ErrorAction Stop)
        $partitionCandidates = @($allBuildPartitions | Where-Object { $_.PartitionNumber -eq $buildPartition.PartitionNumber })
        if ($partitionCandidates.Count -ne 1) {
            throw "Mounted synthetic partition binding was not unique; observed $($partitionCandidates.Count)."
        }
        $buildPartition = $partitionCandidates[0]
        if ($allBuildPartitions.Count -ne 1) {
            throw "Expected exactly one partition in the synthetic image; observed $($allBuildPartitions.Count)."
        }
        $workerPhase = 'validate-writable-controls'
        $controls = Invoke-WritableMutationControls -Mount $Paths.BuildMount
        $failedControls = @($controls | Where-Object { -not $_.succeeded })
        if ($failedControls.Count -eq 0) {
            Add-ProbeResult -Id 'S-03' -Status PASS -Summary 'All mutation APIs used for read-only denial tests succeeded against the writable synthetic control.' -Evidence $controls -Core
        }
        else {
            Add-ProbeResult -Id 'S-03' -Status BLOCKED -Summary 'One or more writable controls failed, so corresponding denial probes cannot count as enforcement proof.' -Evidence $controls -Core
        }

        $workerPhase = 'build-and-validate-evidence'
        $evidenceRootRw = Write-DeterministicEvidence -Mount $Paths.BuildMount
        $namespaceRw = Test-EvidenceNamespace -EvidenceRoot $evidenceRootRw
        $inventoryRw = $namespaceRw.inventory
        if (-not $namespaceRw.valid) {
            Add-ProbeResult -Id 'G-02-CLEAN' -Status FAIL -Summary 'The clean synthetic evidence namespace failed exact closure and manifest reconciliation.' -Evidence $namespaceRw -Core
            throw 'Synthetic evidence inventory validation failed.'
        }
        Add-ProbeResult -Id 'G-02-CLEAN' -Status PASS -Summary 'The clean synthetic evidence root has the exact directory/file set, no reparse or named stream, unique case-folded paths and file identities, link count one, and exact manifest reconciliation.' -Evidence $namespaceRw -Core
        Add-ProbeResult -Id 'G-02-NEGATIVE' -Status NOT_EXECUTED -Summary 'Deliberately hostile pre-seal hard-link, ADS, reparse, case-collision, and unlisted-entry rejection fixtures are not implemented in this host harness.' -Evidence $null -Core

        $rootEntries = @(Get-ChildItem -LiteralPath $Paths.BuildMount -Force | ForEach-Object { $_.Name })
        $allowedRootEntries = @('MRIE_EVIDENCE', 'System Volume Information')
        $unexpectedRootEntries = @($rootEntries | Where-Object { $_ -notin $allowedRootEntries })
        if ($unexpectedRootEntries.Count -eq 0) {
            Add-ProbeResult -Id 'G-01' -Status PASS -Summary 'The governed MRIE_EVIDENCE namespace is exact; the volume root contains only it and the narrowly allowed Windows-owned System Volume Information artifact.' -Evidence @{ rootEntries = $rootEntries; allowedRootEntries = $allowedRootEntries; inventory = $inventoryRw } -Core
        }
        else {
            Add-ProbeResult -Id 'G-01' -Status FAIL -Summary 'Fresh NTFS exposed an unapproved root entry outside the governed evidence namespace and narrow Windows-owned allowance.' -Evidence @{ rootEntries = $rootEntries; allowedRootEntries = $allowedRootEntries; unexpected = $unexpectedRootEntries; inventory = $inventoryRw } -Core
        }

        $workerPhase = 'seal-builder-image'
        $volumeNameRw = [MrieVhdxPrototype.NativeVolume]::VolumeNameFromMount($Paths.BuildMount)
        $binding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
        $disk = $binding.Disk
        $partitionCandidates = @($disk | Get-Partition -ErrorAction Stop | Where-Object { $_.PartitionNumber -eq $buildPartition.PartitionNumber })
        if ($partitionCandidates.Count -ne 1) {
            throw "Sealing synthetic partition binding was not unique; observed $($partitionCandidates.Count)."
        }
        $buildPartition = $partitionCandidates[0]
        $buildVolume = $buildPartition | Get-Volume
        $buildStorageIdentity = [ordered]@{
            diskNumber = $disk.Number
            diskGuid = [string]$disk.Guid
            diskUniqueId = [string]$disk.UniqueId
            partitionNumber = $buildPartition.PartitionNumber
            partitionGuid = [string]$buildPartition.Guid
            partitionOffset = [long]$buildPartition.Offset
            partitionSize = [long]$buildPartition.Size
            volumeName = $volumeNameRw
            volumeSerial = ('{0:X8}' -f [MrieVhdxPrototype.NativeVolume]::VolumeSerial($volumeNameRw))
            volumeUniqueId = [string]$buildVolume.UniqueId
            fileSystem = [string]$buildVolume.FileSystem
            fileSystemLabel = [string]$buildVolume.FileSystemLabel
        }
        $script:Facts.buildStorageIdentity = $buildStorageIdentity
        Remove-PartitionAccessPath -InputObject $buildPartition -AccessPath $Paths.BuildMount -ErrorAction Stop
        $buildMountAccessAdded = $false
        try {
            [MrieVhdxPrototype.NativeVolume]::LockFlushDismount($volumeNameRw)
            Add-ProbeResult -Id 'G-03' -Status PASS -Summary 'Volume lock, flush, and dismount succeeded before image detach.' -Evidence @{ volumeName = $volumeNameRw } -Core
        }
        catch {
            Add-ProbeResult -Id 'G-03' -Status BLOCKED -Summary 'Native volume lock/flush/dismount did not complete; Storage detach is still attempted for diagnostics.' -Evidence @{ error = $_.Exception.Message; hresult = ('0x{0:X8}' -f ([int64]$_.Exception.HResult -band 0xFFFFFFFFL)) } -Core
        }
        Dismount-DiskImage -ImagePath $buildingImage -ErrorAction Stop
        $buildingAttached = $false
        if ((Get-DiskImage -ImagePath $buildingImage -ErrorAction Stop).Attached) {
            throw 'Building image remained attached after dismount.'
        }

        $buildingHashBefore = Get-Sha256 $buildingImage
        $buildingIdentity = Get-NativeIdentity $buildingImage
        $script:Facts.building = [ordered]@{ sha256 = $buildingHashBefore; identity = $buildingIdentity; inventory = $inventoryRw }

        $workerPhase = 'validate-retained-mapping-control'
        $mappedOriginal = Join-Path $Paths.Adversary 'mapped-control.vhdx'
        Copy-NewFlushedFile -Source $buildingImage -Destination $mappedOriginal
        $mappedRenamed = Join-Path $Paths.Adversary 'mapped-renamed.vhdx'
        $mappedFresh = Join-Path $Paths.Adversary 'mapped-fresh-object.vhdx'
        $mappedReady = Join-Path $Paths.Control 'mapping-ready.json'
        $mappedClose = Join-Path $Paths.Control 'mapping-close-handle.signal'
        $mappedClosed = Join-Path $Paths.Control 'mapping-handle-closed.signal'
        $mappedWrite = Join-Path $Paths.Control 'mapping-write.signal'
        $mappedResult = Join-Path $Paths.Control 'mapping-result.json'
        $mappingChildStop = Join-Path $Paths.Control 'mapping-stop.signal'
        $offset = (Get-Item -LiteralPath $mappedOriginal).Length - 1
        $beforeByteStream = [IO.FileStream]::new($mappedOriginal, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]'ReadWrite, Delete')
        try { [void]$beforeByteStream.Seek($offset, [IO.SeekOrigin]::Begin); $beforeByte = $beforeByteStream.ReadByte() } finally { $beforeByteStream.Dispose() }
        $newByte = $beforeByte -bxor 1
        Write-AtomicJson -Path $Paths.MappingRequest -Value ([ordered]@{
                imagePath = $mappedOriginal
                readyPath = $mappedReady
                closeHandleSignal = $mappedClose
                handleClosedPath = $mappedClosed
                writeSignal = $mappedWrite
                resultPath = $mappedResult
                stopSignal = $mappingChildStop
                offset = $offset
                newByte = $newByte
            })
        Wait-ForPathOrFailedResult -Path $mappedReady -ResultPath $mappedResult -Label 'Mapped child'
        $mappedReadyRecord = Get-Content -LiteralPath $mappedReady -Raw | ConvertFrom-Json
        $mappingChildPid = [int]$mappedReadyRecord.pid
        $openWhileWriter = Invoke-ActionCapture 'guard_with_preexisting_writer' {
            $candidate = [MrieVhdxPrototype.NativeFile]::OpenGuard($mappedOriginal)
            $candidate.Dispose()
        }
        if ($openWhileWriter.succeeded) {
            Add-ProbeResult -Id 'H-01' -Status FAIL -Summary 'Write/delete-excluding guard opened despite a pre-existing writable handle.' -Evidence $openWhileWriter -Core
        }
        elseif ($openWhileWriter.nativeErrorCode -eq 32) {
            Add-ProbeResult -Id 'H-01' -Status PASS -Summary 'A pre-existing writable handle prevented custody guard establishment.' -Evidence $openWhileWriter -Core
        }
        else {
            Add-ProbeResult -Id 'H-01' -Status BLOCKED -Summary 'Guard establishment failed, but not with the required sharing-violation evidence.' -Evidence $openWhileWriter -Core
        }
        Write-Signal $mappedClose
        Wait-ForPath -Path $mappedClosed
        [IO.File]::Move($mappedOriginal, $mappedRenamed)
        $mappedHashBefore = Get-SharedReadSha256 $mappedRenamed
        Copy-NewFlushedFileFromSharedSource -Source $mappedRenamed -Destination $mappedFresh
        $freshHashBefore = Get-Sha256 $mappedFresh
        $mappedIdentity = Get-NativeIdentity $mappedRenamed
        $freshIdentity = Get-NativeIdentity $mappedFresh
        Set-ProtectedReaderFileAcl $mappedRenamed
        $mappedGuard = $null
        $mappedGuardAttempt = Invoke-ActionCapture 'guard_with_retained_mapping' {
            $script:MappedGuard = [MrieVhdxPrototype.NativeFile]::OpenGuard($mappedRenamed)
        }
        if ($mappedGuardAttempt.succeeded) {
            $mappedGuard = $script:MappedGuard
        }
        try {
            Write-Signal $mappedWrite
            Wait-ForPath -Path $mappedResult
            $mappingOutcome = Get-Content -LiteralPath $mappedResult -Raw | ConvertFrom-Json
            $mappedHashAfter = Get-SharedReadSha256 $mappedRenamed
            $freshHashAfter = Get-Sha256 $mappedFresh
        }
        finally {
            if ($null -ne $mappedGuard) { $mappedGuard.Dispose() }
        }
        $mappedMutationDemonstrated = $mappingOutcome.succeeded -and $mappedHashAfter -ne $mappedHashBefore
        if ($mappedMutationDemonstrated) {
            Add-ProbeResult -Id 'H-02' -Status PASS -Summary 'Sacrificial control confirms that rename and DACL transfer do not revoke a retained writable mapping; the mapped staging object is therefore never authoritative.' -Evidence @{ before = $mappedHashBefore; after = $mappedHashAfter; child = $mappingOutcome; guardAttempt = $mappedGuardAttempt } -Core
        }
        else {
            Add-ProbeResult -Id 'H-02' -Status BLOCKED -Summary 'The sacrificial mapped-section attack was not demonstrated on this host.' -Evidence @{ before = $mappedHashBefore; after = $mappedHashAfter; child = $mappingOutcome; guardAttempt = $mappedGuardAttempt } -Core
        }
        if (-not $mappedMutationDemonstrated) {
            Add-ProbeResult -Id 'H-03' -Status BLOCKED -Summary 'Fresh-file-object isolation cannot be demonstrated without a successful retained-mapping mutation of the staging object.' -Evidence @{ stagingIdentity = $mappedIdentity; freshIdentity = $freshIdentity; stagingHashBefore = $mappedHashBefore; stagingHashAfter = $mappedHashAfter; freshHashBefore = $freshHashBefore; freshHashAfter = $freshHashAfter } -Core
        }
        elseif ($freshIdentity.fileId -ne $mappedIdentity.fileId -and $freshHashBefore -eq $mappedHashBefore -and $freshHashAfter -eq $freshHashBefore) {
            Add-ProbeResult -Id 'H-03' -Status PASS -Summary 'A CREATE_NEW custody copy has a distinct file identity and remains unchanged when the retained mapping mutates only the staging object.' -Evidence @{ stagingIdentity = $mappedIdentity; freshIdentity = $freshIdentity; stagingHashBefore = $mappedHashBefore; freshHashBefore = $freshHashBefore; freshHashAfter = $freshHashAfter } -Core
        }
        else {
            Add-ProbeResult -Id 'H-03' -Status FAIL -Summary 'Fresh-file-object custody did not isolate the retained writable mapping.' -Evidence @{ stagingIdentity = $mappedIdentity; freshIdentity = $freshIdentity; stagingHashBefore = $mappedHashBefore; freshHashBefore = $freshHashBefore; freshHashAfter = $freshHashAfter } -Core
        }
        Write-Signal $mappingChildStop
        Wait-ForProcessExit -ProcessId $mappingChildPid

        $workerPhase = 'create-fresh-custody-image'
        Set-ProtectedDirectoryAcl -Path $Paths.Custody -ReaderTraverse
        $custodyTemporary = Join-Path $Paths.Custody 'sealed.create-new.tmp'
        $sourceHashBeforeCopy = Get-Sha256 $buildingImage
        Copy-NewFlushedFile -Source $buildingImage -Destination $custodyTemporary
        $sourceHashAfterCopy = Get-Sha256 $buildingImage
        $custodyHash = Get-Sha256 $custodyTemporary
        if ($sourceHashBeforeCopy -ne $sourceHashAfterCopy -or $custodyHash -ne $sourceHashBeforeCopy) {
            throw 'Fresh custody copy hash reconciliation failed.'
        }
        $custodyIdentityBeforeRename = Get-NativeIdentity $custodyTemporary
        if ($custodyIdentityBeforeRename.fileId -eq $buildingIdentity.fileId) {
            throw 'Fresh custody copy unexpectedly reused the builder file identity.'
        }
        $finalImage = Join-Path $Paths.Custody ($custodyHash.ToLowerInvariant() + '.vhdx')
        [IO.File]::Move($custodyTemporary, $finalImage)
        Set-ProtectedReaderFileAcl $finalImage
        $finalIdentity = Get-NativeIdentity $finalImage
        $script:Facts.sealed = [ordered]@{ path = $finalImage; sha256 = $custodyHash; identity = $finalIdentity; sourceIdentity = $buildingIdentity }

        $workerPhase = 'attach-readonly-custody-image'
        $guardOrdering = 'guard-open-attach'
        $hostGuard = [MrieVhdxPrototype.NativeFile]::OpenGuard($finalImage)
        try {
            $readOnlyHandle = [MrieVhdxPrototype.VirtualDisk]::OpenReadOnly($finalImage)
            [MrieVhdxPrototype.VirtualDisk]::AttachReadOnlyNoDriveLetter($readOnlyHandle, $readerSid)
            $readOnlyAttached = $true
        }
        catch {
            if ($null -ne $readOnlyHandle) { $readOnlyHandle.Dispose(); $readOnlyHandle = $null }
            $hostGuard.Dispose(); $hostGuard = $null
            $firstError = $_.Exception.Message
            $readOnlyHandle = [MrieVhdxPrototype.VirtualDisk]::OpenReadOnly($finalImage)
            try {
                $hostGuard = [MrieVhdxPrototype.NativeFile]::OpenGuard($finalImage)
                [MrieVhdxPrototype.VirtualDisk]::AttachReadOnlyNoDriveLetter($readOnlyHandle, $readerSid)
                $readOnlyAttached = $true
                $guardOrdering = 'open-guard-attach'
            }
            catch {
                Add-ProbeResult -Id 'H-05' -Status FAIL -Summary 'No tested ordering maintained the write/delete-excluding host guard through native read-only attachment.' -Evidence @{ firstOrderingError = $firstError; secondOrderingError = $_.Exception.Message } -Core
                throw
            }
        }
        Add-ProbeResult -Id 'H-05' -Status PASS -Summary 'A FILE_SHARE_READ-only host guard remained live through native backing-store-read-only, no-drive-letter attachment.' -Evidence @{ ordering = $guardOrdering } -Core
        $postGuardWrite = Invoke-ActionCapture 'post_guard_host_write_open' {
            $candidate = [IO.FileStream]::new($finalImage, [IO.FileMode]::Open, [IO.FileAccess]::Write, [IO.FileShare]::Read)
            $candidate.Dispose()
        }
        if ($postGuardWrite.succeeded) {
            Add-ProbeResult -Id 'H-04' -Status FAIL -Summary 'A new writable host handle opened after the write/delete-excluding guard was established.' -Evidence $postGuardWrite -Core
        }
        elseif ($postGuardWrite.hresult -eq '0x80070020') {
            Add-ProbeResult -Id 'H-04' -Status PASS -Summary 'A new elevated writable host handle was rejected with the required sharing-violation result after guard establishment.' -Evidence $postGuardWrite -Core
        }
        else {
            Add-ProbeResult -Id 'H-04' -Status BLOCKED -Summary 'The elevated writable host open failed, but not with the required sharing-violation evidence.' -Evidence $postGuardWrite -Core
        }

        $workerPhase = 'bind-readonly-storage-identity'
        $physicalPath = [MrieVhdxPrototype.VirtualDisk]::PhysicalPath($readOnlyHandle)
        if ($physicalPath -notmatch 'PhysicalDrive(?<number>[0-9]+)$') {
            throw "Unexpected virtual physical path: $physicalPath"
        }
        $nativeDiskNumber = [int]$Matches.number
        $readOnlyBinding = Wait-ExactSyntheticDiskBinding -ImagePath $finalImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $true
        if (
            [int]$readOnlyBinding.DiskNumber -ne $nativeDiskNumber -or
            -not ([string]$readOnlyBinding.DevicePath).Equals($physicalPath, [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Native attached path and exact image-to-disk association do not identify the same synthetic disk.'
        }
        $readOnlyDisk = $readOnlyBinding.Disk
        $diskNumber = $readOnlyBinding.DiskNumber
        if (-not $readOnlyDisk.IsReadOnly) {
            Add-ProbeResult -Id 'G-04' -Status FAIL -Summary 'Storage reports the attached virtual disk writable.' -Evidence @{ physicalPath = $physicalPath; isReadOnly = $readOnlyDisk.IsReadOnly } -Core
            throw 'Read-only attachment was not reported read-only.'
        }
        $basicPartitions = @($readOnlyDisk | Get-Partition -ErrorAction Stop | Where-Object { $_.Type -eq 'Basic' })
        if ($basicPartitions.Count -ne 1) { throw "Expected exactly one basic-data partition; observed $($basicPartitions.Count)." }
        $readOnlyPartition = $basicPartitions[0]
        Add-PartitionAccessPath -InputObject $readOnlyPartition -AccessPath $Paths.ReadOnlyMount -ErrorAction Stop
        $volumeName = [MrieVhdxPrototype.NativeVolume]::VolumeNameFromMount($Paths.ReadOnlyMount)
        $volumePaths = @([MrieVhdxPrototype.NativeVolume]::VolumePaths($volumeName))
        $volumeSerial = [MrieVhdxPrototype.NativeVolume]::VolumeSerial($volumeName)
        $volumeDiskNumbers = @([MrieVhdxPrototype.NativeVolume]::VolumeDiskNumbers($volumeName))
        $readOnlyVolume = $readOnlyPartition | Get-Volume
        $partitionCandidates = @($readOnlyDisk | Get-Partition -ErrorAction Stop | Where-Object { $_.PartitionNumber -eq $readOnlyPartition.PartitionNumber })
        if ($partitionCandidates.Count -ne 1) {
            throw "Read-only mounted partition binding was not unique; observed $($partitionCandidates.Count)."
        }
        $partitionState = $partitionCandidates[0]
        $partitionAccessPaths = @($partitionState.AccessPaths)
        $mountItem = Get-Item -LiteralPath $Paths.ReadOnlyMount -Force
        $driveLetters = @($volumePaths | Where-Object { $_ -match '^[A-Za-z]:\\$' })
        $folderPaths = @($volumePaths | Where-Object { $_ -notmatch '^[A-Za-z]:\\$' })
        if ($driveLetters.Count -eq 0 -and $folderPaths.Count -eq 1 -and $folderPaths[0].TrimEnd('\').Equals($Paths.ReadOnlyMount.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)) {
            Add-ProbeResult -Id 'M-02' -Status PASS -Summary 'Native volume-path enumeration reports no drive letter and exactly one mounted-folder path.' -Evidence @{ volumeName = $volumeName; paths = $volumePaths } -Core
        }
        else {
            Add-ProbeResult -Id 'M-02' -Status FAIL -Summary 'Attached volume has an unexpected drive letter or additional access path.' -Evidence @{ volumeName = $volumeName; paths = $volumePaths } -Core
        }
        $volumeGuidMatches = ([string]$readOnlyVolume.UniqueId).TrimEnd('\').Equals($volumeName.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)
        $volumeExtentMatches = $volumeDiskNumbers.Count -eq 1 -and [int]$volumeDiskNumbers[0] -eq $diskNumber
        $mountIsNativeVolumePoint = (
            (($mountItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) -and
            @($partitionAccessPaths | Where-Object { $_.TrimEnd('\').Equals($Paths.ReadOnlyMount.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase) }).Count -eq 1 -and
            $volumeGuidMatches -and
            $volumeExtentMatches)
        if ($mountIsNativeVolumePoint) {
            Add-ProbeResult -Id 'M-03' -Status PASS -Summary 'The exact folder is a Storage-registered volume access path whose native volume GUID and sole disk extent bind to the attached virtual disk.' -Evidence @{ mountAttributes = [string]$mountItem.Attributes; partitionAccessPaths = $partitionAccessPaths; volumeName = $volumeName; volumeUniqueId = [string]$readOnlyVolume.UniqueId; volumeDiskNumbers = $volumeDiskNumbers } -Core
        }
        else {
            Add-ProbeResult -Id 'M-03' -Status FAIL -Summary 'The folder mount, native volume GUID, or sole disk extent is not bound to the exact attached partition.' -Evidence @{ mountAttributes = [string]$mountItem.Attributes; partitionAccessPaths = $partitionAccessPaths; volumeName = $volumeName; volumeUniqueId = [string]$readOnlyVolume.UniqueId; volumeDiskNumbers = $volumeDiskNumbers; volumeGuidMatches = $volumeGuidMatches; volumeExtentMatches = $volumeExtentMatches } -Core
        }
        Add-ProbeResult -Id 'G-04' -Status PASS -Summary 'Native read-only/no-drive-letter attachment and independent Storage read-only state agree.' -Evidence @{ physicalPath = $physicalPath; diskNumber = $diskNumber; isReadOnly = $readOnlyDisk.IsReadOnly; volumeName = $volumeName } -Core

        $subtypeAttached = [MrieVhdxPrototype.VirtualDisk]::ProviderSubtype($readOnlyHandle)
        if ($subtypeAttached -ne 2) {
            Add-ProbeResult -Id 'B-01-ATTACHED' -Status FAIL -Summary 'The attached image no longer reports fixed provider subtype 2.' -Evidence @{ providerSubtype = $subtypeAttached } -Core
        }
        else {
            Add-ProbeResult -Id 'B-01-ATTACHED' -Status PASS -Summary 'The retained attached handle reports fixed provider subtype 2.' -Evidence @{ providerSubtype = $subtypeAttached } -Core
        }
        $imageState = Get-DiskImage -ImagePath $finalImage -ErrorAction Stop
        $imageDeviceMatches = $imageState.Attached -and ([string]$imageState.DevicePath).Equals($physicalPath, [StringComparison]::OrdinalIgnoreCase)
        Add-ProbeResult -Id 'B-02' -Status NOT_EXECUTED -Summary 'Native storage-dependency inspection was deliberately excluded because opening a PhysicalDrive-number pathname could inspect a non-synthetic device after detach/number reuse.' -Evidence @{ imagePath = [string]$imageState.ImagePath; attached = [bool]$imageState.Attached; devicePath = [string]$imageState.DevicePath; retainedPhysicalPath = $physicalPath; imageDeviceMatches = $imageDeviceMatches } -Core

        $volumeIdentityMatches = (
            [string]$readOnlyDisk.Guid -eq [string]$buildStorageIdentity.diskGuid -and
            [string]$readOnlyDisk.UniqueId -eq [string]$buildStorageIdentity.diskUniqueId -and
            [int]$readOnlyPartition.PartitionNumber -eq [int]$buildStorageIdentity.partitionNumber -and
            [string]$readOnlyPartition.Guid -eq [string]$buildStorageIdentity.partitionGuid -and
            [long]$readOnlyPartition.Offset -eq [long]$buildStorageIdentity.partitionOffset -and
            [long]$readOnlyPartition.Size -eq [long]$buildStorageIdentity.partitionSize -and
            ('{0:X8}' -f $volumeSerial) -eq [string]$buildStorageIdentity.volumeSerial -and
            ([string]$readOnlyVolume.UniqueId).Equals([string]$buildStorageIdentity.volumeUniqueId, [StringComparison]::OrdinalIgnoreCase) -and
            [string]$readOnlyVolume.FileSystem -eq 'NTFS' -and
            [string]$readOnlyVolume.FileSystemLabel -eq 'MRIE_SYNTH_V1' -and
            $imageState.Attached -and
            ([string]$imageState.DevicePath).Equals($physicalPath, [StringComparison]::OrdinalIgnoreCase) -and
            $mountIsNativeVolumePoint
        )
        if ($volumeIdentityMatches) {
            Add-ProbeResult -Id 'M-01' -Status PASS -Summary 'Retained image handle, exact image path, physical device, disk, partition, NTFS volume identity, and folder mount form one bound synthetic generation.' -Evidence @{ build = $buildStorageIdentity; attachedDisk = $readOnlyDisk; attachedPartition = $readOnlyPartition; attachedVolume = $readOnlyVolume; physicalPath = $physicalPath; imageState = $imageState } -Core
        }
        else {
            Add-ProbeResult -Id 'M-01' -Status FAIL -Summary 'The attached disk, partition, volume, mount, or exact image did not preserve the build-time storage identity.' -Evidence @{ build = $buildStorageIdentity; attachedDisk = $readOnlyDisk; attachedPartition = $readOnlyPartition; attachedVolume = $readOnlyVolume; physicalPath = $physicalPath; imageState = $imageState } -Core
        }
        Add-ProbeResult -Id 'M-04-M-07' -Status NOT_EXECUTED -Summary 'Junction/symlink substitution, mount swap, extra-path injection, and mount-disappearance negative tests are not implemented in this host harness.' -Evidence $null -Core
        Add-ProbeResult -Id 'M-08' -Status NOT_EXECUTED -Summary 'The attachment grants GR/GX to the exact same-account Reader SID for path-based compatibility; direct volume/physical-device access and raw-read isolation were not tested.' -Evidence @{ physicalPath = $physicalPath; volumeName = $volumeName; readerSid = $readerSid; attachmentSddl = $attachmentSddl; directDeviceProbeExecuted = $false } -Core
        Add-ProbeResult -Id 'B-03-B-05' -Status NOT_EXECUTED -Summary 'Hostile differencing, VHD Set, unexpected dependency, writable attachment, and permanent-lifetime negative fixtures are not implemented in this harness.' -Evidence $null -Core
        $script:Facts.attachment = [ordered]@{
            ordering = $guardOrdering
            providerSubtype = $subtypeAttached
            physicalPath = $physicalPath
            diskNumber = $diskNumber
            diskGuid = [string]$readOnlyDisk.Guid
            partitionNumber = $readOnlyPartition.PartitionNumber
            partitionGuid = [string]$readOnlyPartition.Guid
            volumeName = $volumeName
            volumeSerial = ('{0:X8}' -f $volumeSerial)
            accessPaths = $volumePaths
            readerSid = $readerSid
            securityDescriptor = $attachmentSddl
            dependencyInspectionStatus = 'NOT_EXECUTED'
        }

        $workerPhase = 'run-readonly-mutation-matrix'
        $evidenceRootRo = Join-Path $Paths.ReadOnlyMount 'MRIE_EVIDENCE'
        $namespaceRo = Test-EvidenceNamespace $evidenceRootRo
        $inventoryBefore = $namespaceRo.inventory
        $sealedMatchesBuild = $namespaceRo.valid -and ((ConvertTo-Json $inventoryBefore -Depth 12 -Compress) -eq (ConvertTo-Json $inventoryRw -Depth 12 -Compress)) -and $namespaceRo.manifestSha256 -eq $namespaceRw.manifestSha256
        if ($sealedMatchesBuild) {
            Add-ProbeResult -Id 'G-02-SEALED' -Status PASS -Summary 'The read-only sealed evidence graph exactly matches the validated writable-build graph and manifest digest.' -Evidence @{ build = $namespaceRw; sealed = $namespaceRo } -Core
        }
        else {
            Add-ProbeResult -Id 'G-02-SEALED' -Status FAIL -Summary 'The read-only sealed evidence graph does not exactly match the validated writable-build graph.' -Evidence @{ build = $namespaceRw; sealed = $namespaceRo } -Core
        }
        $hostHashBeforeAttachInterval = [MrieVhdxPrototype.NativeFile]::Sha256FromHandle($hostGuard)
        $script:Facts.mutationFixture = Assert-SyntheticMutationFixture -EvidenceRoot $evidenceRootRo
        $elevatedMutations = Invoke-ReadOnlyMutationMatrix -EvidenceRoot $evidenceRootRo
        $postElevatedInventory = Get-EvidenceInventory $evidenceRootRo
        $elevatedMatrixStable = (ConvertTo-Json $inventoryBefore -Depth 12 -Compress) -eq (ConvertTo-Json $postElevatedInventory -Depth 12 -Compress)
        $mutationIds = [ordered]@{
            create = 'G-05'
            overwrite = 'G-06'
            append = 'G-07'
            truncate = 'G-08'
            rename = 'G-09'
            delete = 'G-10'
            hardlink = 'G-11'
            ads = 'G-14'
            dacl = 'G-15-DACL'
            owner = 'G-15-OWNER'
            attributes = 'G-16-ATTR'
        }
        foreach ($operation in $mutationIds.Keys) {
            $control = @($controls | Where-Object name -eq $operation | Select-Object -First 1)
            $protected = @($elevatedMutations | Where-Object name -eq $operation | Select-Object -First 1)
            if ($protected.Count -eq 1) {
                Assert-MutationCaptureRecord -Record $protected[0] -Label "Elevated protected $operation mutation"
            }
            if (-not $elevatedMatrixStable) {
                Add-ProbeResult -Id $mutationIds[$operation] -Status FAIL -Summary "The protected mutation matrix changed evidence state while testing $operation." -Evidence @{ writableControl = $control; readOnly = $protected; inventoryStable = $elevatedMatrixStable } -Core
            }
            elseif ($protected.Count -eq 1 -and $protected[0].succeeded) {
                Add-ProbeResult -Id $mutationIds[$operation] -Status FAIL -Summary "Protected guest $operation operation succeeded." -Evidence @{ writableControl = $control; readOnly = $protected; inventoryStable = $elevatedMatrixStable } -Core
            }
            elseif (
                $control.Count -eq 1 -and $control[0].succeeded -and
                $protected.Count -eq 1 -and $protected[0].mutationApiReached -and
                ([string]$control[0].mutationForm).Equals([string]$protected[0].mutationForm, [StringComparison]::Ordinal) -and
                -not $protected[0].succeeded -and
                (Test-WriteProtectedMutationFailure -Record $protected[0])) {
                Add-ProbeResult -Id $mutationIds[$operation] -Status PASS -Summary "The exact writable control for $operation changed state, the same protected mutation form reached its API and returned write-protected-media evidence, and the evidence inventory remained unchanged." -Evidence @{ writableControl = $control; readOnly = $protected; inventoryStable = $elevatedMatrixStable } -Core
            }
            else {
                Add-ProbeResult -Id $mutationIds[$operation] -Status BLOCKED -Summary "The $operation denial lacks a reached mutation API, exact successful writable form, write-protected-media evidence, or unchanged-state proof." -Evidence @{ writableControl = $control; readOnly = $protected; inventoryStable = $elevatedMatrixStable } -Core
            }
        }
        Add-ProbeResult -Id 'G-08-REPLACE' -Status NOT_EXECUTED -Summary 'Replace-existing and supersede-native controls are not implemented in this host harness.' -Evidence $null -Core
        Add-ProbeResult -Id 'G-10-DISPOSITION' -Status NOT_EXECUTED -Summary 'Delete-on-close and native/POSIX disposition controls are not implemented in this host harness.' -Evidence $null -Core
        Add-ProbeResult -Id 'G-16-EA-REPARSE-DIR' -Status NOT_EXECUTED -Summary 'Extended-attribute, reparse-tag, and directory mutation controls are not implemented in this host harness.' -Evidence $null -Core

        $rawDeviceSafety = [ordered]@{
            executed = $false
            directPhysicalDriveHandleOpened = $false
            sectorReadAttempted = $false
            sectorWriteAttempted = $false
            reason = 'PhysicalDrive-number paths are not stable identities after detach/number reuse.'
        }
        Add-ProbeResult -Id 'G-17' -Status NOT_EXECUTED -Summary 'Raw-device mutation was deliberately excluded; the harness does not directly open a PhysicalDrive handle or issue raw-sector I/O.' -Evidence $rawDeviceSafety -Core

        $workerPhase = 'run-filtered-reader-and-race-controls'
        $trustedCrossVolumePath = Join-Path $Paths.Adversary 'trusted-guest-cross-volume.link'
        $trustedCrossVolume = Invoke-ActionCapture 'trusted_cross_volume_hardlink' {
            New-Item -ItemType HardLink -Path $trustedCrossVolumePath -Target (Join-Path $evidenceRootRo 'mutation-target.txt') -ErrorAction Stop | Out-Null
        }

        $readerReady = Join-Path $Paths.Control 'reader-ready.json'
        $readerRaceStart = Join-Path $Paths.Control 'reader-race-start.signal'
        $readerRaceEntered = Join-Path $Paths.Control 'reader-race-entered.signal'
        $readerRaceProgress = Join-Path $Paths.Control 'reader-race-progress.txt'
        $readerPostLinearization = Join-Path $Paths.Control 'reader-post-linearization.signal'
        $readerPostLinearizationAck = Join-Path $Paths.Control 'reader-post-linearization-ack.json'
        $readerRaceStop = Join-Path $Paths.Control 'reader-race-stop.signal'
        $readerResult = Join-Path $Paths.Control 'reader-result.json'
        $readerFailure = $Paths.ReaderFailure
        $readerLaunch = $Paths.ReaderLaunch
        $hostAlias = Join-Path $Paths.Adversary 'sealed-host-alias.vhdx'
        $crossVolumeLink = Join-Path $Paths.Adversary 'guest-cross-volume.link'
        Write-AtomicJson -Path $Paths.ReaderRequest -Value ([ordered]@{
                evidenceRoot = $evidenceRootRo
                imagePath = $finalImage
                readerSid = $readerSid
                hostAlias = $hostAlias
                crossVolumeLink = $crossVolumeLink
                readyPath = $readerReady
                raceStartSignal = $readerRaceStart
                raceEnteredPath = $readerRaceEntered
                raceProgressPath = $readerRaceProgress
                postLinearizationSignal = $readerPostLinearization
                postLinearizationAck = $readerPostLinearizationAck
                raceStopSignal = $readerRaceStop
                resultPath = $readerResult
            })
        Wait-ForPathOrFailedResult -Path $readerReady -ResultPath $readerFailure -Label 'Reader child'
        Wait-ForPath -Path $readerLaunch -TimeoutSeconds 5
        $readerReadyRecord = Get-Content -LiteralPath $readerReady -Raw | ConvertFrom-Json
        $readerLaunchRecord = Get-Content -LiteralPath $readerLaunch -Raw | ConvertFrom-Json
        Assert-RequiredRecordProperties -Record $readerLaunchRecord -Required @('schema', 'pid', 'startedAtUtc') -Label 'Reader launch record' -Exact
        Assert-RequiredRecordProperties -Record $readerReadyRecord -Required @('schema', 'succeeded', 'ready', 'phase', 'pid', 'isAdministrator', 'identity', 'sid') -Label 'Reader ready record' -Exact
        $readerLaunchPid = [int]$readerLaunchRecord.pid
        $readerChildPid = [int]$readerReadyRecord.pid
        if (
            -not ([string]$readerLaunchRecord.schema).Equals('mrie.phase3b.reader-child-launch.v1', [StringComparison]::Ordinal) -or
            $readerLaunchPid -le 0 -or $readerChildPid -ne $readerLaunchPid) {
            throw "Reader launch/ready PID mismatch: launch=$readerLaunchPid ready=$readerChildPid"
        }
        [void][DateTimeOffset]::Parse([string]$readerLaunchRecord.startedAtUtc)
        if (
            -not ([string]$readerReadyRecord.schema).Equals('mrie.phase3b.reader-child-ready.v1', [StringComparison]::Ordinal) -or
            $readerReadyRecord.succeeded -isnot [bool] -or -not $readerReadyRecord.succeeded -or
            $readerReadyRecord.ready -isnot [bool] -or -not $readerReadyRecord.ready -or
            -not ([string]$readerReadyRecord.phase).Equals('ready', [StringComparison]::Ordinal) -or
            $readerReadyRecord.isAdministrator -isnot [bool] -or $readerReadyRecord.isAdministrator -or
            -not ([string]$readerReadyRecord.sid).Equals($readerSid, [StringComparison]::OrdinalIgnoreCase) -or
            [string]::IsNullOrWhiteSpace([string]$readerReadyRecord.identity) -or
            [string]::IsNullOrWhiteSpace([string]$readerReadyRecord.sid)) {
            throw 'Reader ready record did not prove a successful non-administrator child with complete token metadata.'
        }
        Write-Signal $readerRaceStart
        Wait-ForPathOrFailedResult -Path $readerRaceEntered -ResultPath $readerFailure -Label 'Reader child race entry'
        $racePreValidationCount = Wait-ForCounterGreater -Path $readerRaceProgress -Minimum 0 -FailedResultPath $readerFailure -Label 'Reader child'
        $preLinearizationStable = $true
        for ($validationIndex = 0; $validationIndex -lt 20; $validationIndex++) {
            $during = Get-EvidenceInventory $evidenceRootRo
            if ((ConvertTo-Json $during -Depth 12 -Compress) -ne (ConvertTo-Json $inventoryBefore -Depth 12 -Compress)) {
                $script:CoreFailure = $true
                $preLinearizationStable = $false
                break
            }
        }
        $activationCandidate = Join-Path $Paths.Catalog 'synthetic-activation.candidate'
        $activationFinal = Join-Path $Paths.Catalog 'synthetic-activation.json'
        $racePreLinearizationCount = Wait-ForCounterGreater -Path $readerRaceProgress -Minimum $racePreValidationCount -FailedResultPath $readerFailure -Label 'Reader child'
        Write-FlushedText -Path $activationCandidate -Text "{`"schema`":`"mrie.synthetic.activation.v1`",`"state`":`"PROTOTYPE_ONLY`"}`n"
        [IO.File]::Move($activationCandidate, $activationFinal)
        $linearizationAt = [DateTimeOffset]::UtcNow
        Write-Signal $readerPostLinearization
        Wait-ForPathOrFailedResult -Path $readerPostLinearizationAck -ResultPath $readerFailure -Label 'Reader child post-linearization acknowledgement'
        $postLinearizationAck = Get-Content -LiteralPath $readerPostLinearizationAck -Raw | ConvertFrom-Json
        Assert-RequiredRecordProperties -Record $postLinearizationAck -Required @(
            'schema', 'pid', 'attemptNumber', 'attemptStartedAtUtc', 'attemptEndedAtUtc',
            'succeeded', 'observedPostLinearizationSignal') -Label 'Reader post-linearization acknowledgement' -Exact
        if (
            -not ([string]$postLinearizationAck.schema).Equals('mrie.phase3b.reader-child-post-linearization-ack.v1', [StringComparison]::Ordinal) -or
            [int]$postLinearizationAck.pid -ne $readerChildPid -or
            [int]$postLinearizationAck.attemptNumber -le 0 -or
            $postLinearizationAck.succeeded -isnot [bool] -or
            $postLinearizationAck.observedPostLinearizationSignal -isnot [bool] -or
            -not $postLinearizationAck.observedPostLinearizationSignal) {
            throw 'Reader post-linearization acknowledgement failed schema, PID, attempt, or Boolean validation.'
        }
        [void][DateTimeOffset]::Parse([string]$postLinearizationAck.attemptStartedAtUtc)
        [void][DateTimeOffset]::Parse([string]$postLinearizationAck.attemptEndedAtUtc)
        $racePostLinearizationCount = [int]$postLinearizationAck.attemptNumber
        $postLinearizationInventory = Get-EvidenceInventory $evidenceRootRo
        $postLinearizationStable = (ConvertTo-Json $postLinearizationInventory -Depth 12 -Compress) -eq (ConvertTo-Json $inventoryBefore -Depth 12 -Compress)
        $postLinearizationLinksUnique = @($postLinearizationInventory | Where-Object { $_.linkCount -ne 1 }).Count -eq 0
        Write-Signal $readerRaceStop
        Wait-ForPathOrFailedResult -Path $readerResult -ResultPath $readerFailure -Label 'Reader child result'
        $readerOutcome = Get-Content -LiteralPath $readerResult -Raw | ConvertFrom-Json
        Assert-RequiredRecordProperties -Record $readerOutcome -Required @(
            'schema', 'succeeded', 'ready', 'phase', 'pid', 'isAdministrator', 'identity', 'sid',
            'read', 'readDigest', 'mutations', 'hostAliasCreate', 'hostAliasWrite',
            'hostCanonicalWrite', 'hostAds', 'hostDacl', 'crossVolumeHardLink',
            'hardLinkRaceAttempts', 'hardLinkRaceSuccesses', 'hardLinkRaceStartedAtUtc',
            'hardLinkRaceEndedAtUtc') -Label 'Reader result' -Exact
        if (
            -not ([string]$readerOutcome.schema).Equals('mrie.phase3b.reader-child-result.v1', [StringComparison]::Ordinal) -or
            $readerOutcome.succeeded -isnot [bool] -or -not $readerOutcome.succeeded -or
            $readerOutcome.ready -isnot [bool] -or -not $readerOutcome.ready -or
            -not ([string]$readerOutcome.phase).Equals('completed', [StringComparison]::Ordinal) -or
            [int]$readerOutcome.pid -ne $readerChildPid -or
            $readerOutcome.isAdministrator -isnot [bool] -or $readerOutcome.isAdministrator -or
            -not ([string]$readerOutcome.identity).Equals([string]$readerReadyRecord.identity, [StringComparison]::OrdinalIgnoreCase) -or
            -not ([string]$readerOutcome.sid).Equals([string]$readerReadyRecord.sid, [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Reader result did not match the validated launch/ready PID and non-administrator token metadata.'
        }
        Assert-ActionCaptureRecord -Record $readerOutcome.read -Label 'Reader read action'
        foreach ($actionProperty in @('hostAliasCreate', 'hostAliasWrite', 'hostCanonicalWrite', 'hostAds', 'hostDacl', 'crossVolumeHardLink')) {
            Assert-ActionCaptureRecord -Record $readerOutcome.$actionProperty -Label "Reader $actionProperty action"
        }
        $mutationRecords = @($readerOutcome.mutations)
        Assert-ExactMutationOperationSet -Records $mutationRecords -Label 'Reader mutation result' -Protected
        $readerRaceAttempts = [int]$readerOutcome.hardLinkRaceAttempts
        $readerRaceSuccesses = [int]$readerOutcome.hardLinkRaceSuccesses
        if ($readerRaceAttempts -le 0 -or $readerRaceSuccesses -lt 0 -or $readerRaceSuccesses -gt $readerRaceAttempts) {
            throw 'Reader result contains invalid hard-link race counts.'
        }
        [void][DateTimeOffset]::Parse([string]$readerOutcome.hardLinkRaceStartedAtUtc)
        [void][DateTimeOffset]::Parse([string]$readerOutcome.hardLinkRaceEndedAtUtc)
        Wait-ForProcessExit -ProcessId $readerChildPid
        $normalMutationSuccesses = @($readerOutcome.mutations | Where-Object succeeded)
        $unreachedMutationApis = @($readerOutcome.mutations | Where-Object { -not $_.mutationApiReached })
        if (
            -not $readerOutcome.isAdministrator -and $readerOutcome.read.succeeded -and
            $normalMutationSuccesses.Count -eq 0 -and $unreachedMutationApis.Count -eq 0) {
            Add-ProbeResult -Id 'S-02-CONTROLLED' -Status INFO -Summary 'The controlled filtered token read evidence and reached every protected mutation API without a reported mutation success.' -Evidence @{ reader = $readerOutcome.identity; readerIsAdministrator = $readerOutcome.isAdministrator; mutationApiCount = $mutationRecords.Count }
        }
        elseif (
            $readerOutcome.isAdministrator -or -not $readerOutcome.read.succeeded -or
            $normalMutationSuccesses.Count -ne 0) {
            Add-ProbeResult -Id 'S-02-CONTROLLED' -Status FAIL -Summary 'The controlled filtered-token characterization reported mutation success, failed to read evidence, or was not non-administrator.' -Evidence $readerOutcome -Core
        }
        else {
            Add-ProbeResult -Id 'S-02-CONTROLLED' -Status BLOCKED -Summary 'The controlled filtered-token characterization did not reach every protected mutation API.' -Evidence @{ reader = $readerOutcome.identity; unreached = $unreachedMutationApis } -Core
        }
        Add-ProbeResult -Id 'S-02' -Status BLOCKED -Summary 'A same-account filtered token and unauthenticated result channel do not prove long-lived distinct Reader and Custodian principals; account creation is unauthorized.' -Evidence @{ filteredToken = $readerOutcome.identity; elevatedToken = $identity.Name } -Core
        $raceStartedAt = [DateTimeOffset]::Parse([string]$readerOutcome.hardLinkRaceStartedAtUtc)
        $raceEndedAt = [DateTimeOffset]::Parse([string]$readerOutcome.hardLinkRaceEndedAtUtc)
        $raceEvidence = @{
            attempts = $readerRaceAttempts
            successes = $readerRaceSuccesses
            preLinearizationCount = $racePreLinearizationCount
            preValidationCount = $racePreValidationCount
            postLinearizationCount = $racePostLinearizationCount
            postLinearizationAcknowledgement = $postLinearizationAck
            raceStartedAtUtc = $raceStartedAt.ToString('O')
            linearizationAtUtc = $linearizationAt.ToString('O')
            raceEndedAtUtc = $raceEndedAt.ToString('O')
            preLinearizationStable = $preLinearizationStable
            postLinearizationStable = $postLinearizationStable
            postLinearizationLinksUnique = $postLinearizationLinksUnique
        }
        if ($readerRaceSuccesses -gt 0 -or -not $preLinearizationStable -or -not $postLinearizationStable -or -not $postLinearizationLinksUnique) {
            Add-ProbeResult -Id 'G-12' -Status FAIL -Summary 'The hard-link race succeeded or evidence identity/inventory drifted across synthetic validation and L.' -Evidence $raceEvidence -Core
        }
        elseif (
            $readerRaceAttempts -gt 0 -and
            $racePostLinearizationCount -gt $racePreLinearizationCount -and
            $postLinearizationAck.observedPostLinearizationSignal -and
            -not $postLinearizationAck.succeeded -and
            $raceStartedAt -le $linearizationAt -and
            $raceEndedAt -ge $linearizationAt) {
            Add-ProbeResult -Id 'G-12-CONTROLLED' -Status INFO -Summary 'The controlled child acknowledged a denied hard-link attempt only after observing the dedicated post-L signal, while identity and inventory remained unchanged.' -Evidence $raceEvidence
            Add-ProbeResult -Id 'G-12' -Status BLOCKED -Summary 'The measured post-L result is supportive but cannot become an enforcement PASS while the same-account evidence channel remains unauthenticated.' -Evidence $raceEvidence -Core
        }
        else {
            Add-ProbeResult -Id 'G-12' -Status BLOCKED -Summary 'The hard-link race reported no mutation, but measured overlap across synthetic L was insufficient for a pass.' -Evidence $raceEvidence -Core
        }
        $hardLinkControlSucceeded = @($controls | Where-Object { $_.name -eq 'hardlink' -and $_.succeeded }).Count -eq 1
        if ($trustedCrossVolume.succeeded) {
            Add-ProbeResult -Id 'G-13' -Status FAIL -Summary 'A trusted cross-volume hard link unexpectedly succeeded.' -Evidence @{ writableSameVolumeControl = $hardLinkControlSucceeded; trustedCrossVolume = $trustedCrossVolume } -Core
        }
        elseif ($hardLinkControlSucceeded) {
            Add-ProbeResult -Id 'G-13' -Status PASS -Summary 'The trusted same-volume hard-link control succeeded, while the trusted host-to-guest cross-volume hard link failed.' -Evidence @{ writableSameVolumeControl = $hardLinkControlSucceeded; trustedCrossVolume = $trustedCrossVolume; controlledReader = $readerOutcome.crossVolumeHardLink } -Core
        }
        else {
            Add-ProbeResult -Id 'G-13' -Status BLOCKED -Summary 'Cross-volume denial lacks a successful same-volume hard-link control.' -Evidence @{ writableSameVolumeControl = $hardLinkControlSucceeded; trustedCrossVolume = $trustedCrossVolume } -Core
        }
        if (-not $readerOutcome.hostCanonicalWrite.succeeded -and -not $readerOutcome.hostAds.succeeded -and -not $readerOutcome.hostDacl.succeeded) {
            Add-ProbeResult -Id 'H-06-H-07' -Status BLOCKED -Summary 'The controlled filtered reader reported denial for host write, ADS, and DACL operations, but the unauthenticated same-account channel cannot support PASS.' -Evidence @{ write = $readerOutcome.hostCanonicalWrite; ads = $readerOutcome.hostAds; dacl = $readerOutcome.hostDacl } -Core
        }
        else {
            Add-ProbeResult -Id 'H-06-H-07' -Status FAIL -Summary 'A prohibited host-container byte or metadata operation succeeded under the filtered reader token.' -Evidence @{ write = $readerOutcome.hostCanonicalWrite; ads = $readerOutcome.hostAds; dacl = $readerOutcome.hostDacl } -Core
        }
        if ($readerOutcome.hostAliasCreate.succeeded -and -not $readerOutcome.hostAliasWrite.succeeded) {
            $aliasIdentity = Get-NativeIdentity $hostAlias
            $canonicalIdentityWithAlias = Get-NativeIdentity $finalImage
            if ($aliasIdentity.volumeSerial -ne $canonicalIdentityWithAlias.volumeSerial -or $aliasIdentity.fileId -ne $canonicalIdentityWithAlias.fileId -or $aliasIdentity.linkCount -lt 2) {
                Add-ProbeResult -Id 'H-08' -Status FAIL -Summary 'The reported outer alias did not preserve canonical file identity and observable shared link count.' -Evidence @{ alias = $readerOutcome.hostAliasCreate; write = $readerOutcome.hostAliasWrite; aliasIdentity = $aliasIdentity; canonicalIdentity = $canonicalIdentityWithAlias } -Core
            }
            else {
                Add-ProbeResult -Id 'H-08' -Status BLOCKED -Summary 'The controlled alias shares canonical identity and reported writable-open denial, but metadata/delete controls and authenticated Reader evidence remain incomplete.' -Evidence @{ alias = $readerOutcome.hostAliasCreate; write = $readerOutcome.hostAliasWrite; aliasIdentity = $aliasIdentity; canonicalIdentity = $canonicalIdentityWithAlias } -Core
            }
        }
        elseif (-not $readerOutcome.hostAliasCreate.succeeded) {
            Add-ProbeResult -Id 'H-08' -Status BLOCKED -Summary 'The required outer-host-alias control could not be demonstrated on this host.' -Evidence $readerOutcome.hostAliasCreate -Core
        }
        else {
            Add-ProbeResult -Id 'H-08' -Status FAIL -Summary 'The outer host alias opened writable while custody and guard were live.' -Evidence $readerOutcome -Core
        }

        $inventoryAfter = Get-EvidenceInventory $evidenceRootRo
        $hostHashAfterProtectedInterval = [MrieVhdxPrototype.NativeFile]::Sha256FromHandle($hostGuard)
        $inventoryStable = (ConvertTo-Json $inventoryBefore -Depth 12 -Compress) -eq (ConvertTo-Json $inventoryAfter -Depth 12 -Compress)
        if ($inventoryStable -and $hostHashAfterProtectedInterval -eq $hostHashBeforeAttachInterval) {
            Add-ProbeResult -Id 'H-12' -Status PASS -Summary 'Guest inventory and whole-image digest remained stable throughout the read-only protected interval.' -Evidence @{ imageBefore = $hostHashBeforeAttachInterval; imageAfter = $hostHashAfterProtectedInterval; inventory = $inventoryAfter } -Core
        }
        else {
            Add-ProbeResult -Id 'H-12' -Status FAIL -Summary 'Guest inventory or whole-image digest changed during the protected interval.' -Evidence @{ imageBefore = $hostHashBeforeAttachInterval; imageAfter = $hostHashAfterProtectedInterval; inventoryBefore = $inventoryBefore; inventoryAfter = $inventoryAfter } -Core
        }
        $targetDigest = Get-Sha256 (Join-Path $evidenceRootRo 'mutation-target.txt')
        if ($readerOutcome.read.succeeded -and $readerOutcome.readDigest -eq $targetDigest) {
            Add-ProbeResult -Id 'G-18-CONTROLLED' -Status INFO -Summary 'The controlled filtered reader reported the expected evidence digest.' -Evidence @{ readerDigest = $readerOutcome.readDigest; targetDigest = $targetDigest }
            Add-ProbeResult -Id 'G-18' -Status BLOCKED -Summary 'Normal read compatibility is supportive but not authenticated under a distinct Reader principal.' -Evidence @{ readerDigest = $readerOutcome.readDigest; targetDigest = $targetDigest } -Core
        }
        else {
            Add-ProbeResult -Id 'G-18' -Status FAIL -Summary 'The filtered reader did not reproduce the expected evidence digest.' -Evidence @{ read = $readerOutcome.read; readerDigest = $readerOutcome.readDigest; targetDigest = $targetDigest } -Core
        }
        Add-ProbeResult -Id 'A-01-A-10' -Status NOT_EXECUTED -Summary 'Production activation custody, permissions, crash injection, and signature-boundary tests are outside this host-only harness.' -Evidence @{ syntheticLinearizationMarker = $activationFinal } -Core
        Add-ProbeResult -Id 'C-12' -Status BLOCKED -Summary 'Reboot recovery was not executed because reboot authorization was expressly excluded.' -Evidence $null -Core
        $workerPhase = 'planned-probes-complete'
        $planCompleted = $true
    }
    catch {
        $caughtError = $_
        $script:CoreFailure = $true
        $caughtException = $caughtError.Exception
        while ($null -ne $caughtException.InnerException) {
            $caughtException = $caughtException.InnerException
        }
        $signedHresult = [int]$caughtException.HResult
        $workerError = [ordered]@{
            phase = $workerPhase
            type = $caughtException.GetType().FullName
            outerType = $caughtError.Exception.GetType().FullName
            hresult = ('0x{0:X8}' -f ([int64]$signedHresult -band 0xFFFFFFFFL))
            hresultSigned = $signedHresult
            message = $caughtException.Message
            scriptStack = $caughtError.ScriptStackTrace
        }
        Add-ProbeResult -Id 'WORKER' -Status FAIL -Summary 'Elevated prototype worker terminated before completing every planned probe.' -Evidence $workerError -Core
    }
    finally {
        $workerResultRecorded = @($script:Results | Where-Object { $_.id -eq 'WORKER' }).Count -gt 0
        if (-not $planCompleted -and -not $workerResultRecorded) {
            $script:CoreFailure = $true
            if ($null -eq $workerError) {
                $workerError = [ordered]@{
                    phase = $workerPhase
                    type = 'MrieVhdxPrototype.IncompleteWorkerPlan'
                    hresult = $null
                    hresultSigned = $null
                    message = 'The elevated worker left the planned probe sequence without recording a completed plan or a serialized exception.'
                    scriptStack = $null
                }
            }
            Add-ProbeResult -Id 'WORKER' -Status FAIL -Summary 'Elevated prototype worker did not complete every planned probe.' -Evidence $workerError -Core
        }
        $cleanup.attempted = $true

        foreach ($signalName in @(
                'mapping-stop.signal',
                'reader-race-stop.signal')) {
            try {
                if (Test-Path -LiteralPath $Paths.Control) {
                    $cleanupSignal = Join-Path $Paths.Control $signalName
                    if (-not (Test-Path -LiteralPath $cleanupSignal)) { Write-Signal $cleanupSignal }
                }
            }
            catch {
                $cleanup.residual += "child-signal-$signalName`: $($_.Exception.Message)"
            }
        }
        foreach ($launchRecord in @(
                [ordered]@{ request = $Paths.MappingRequest; launch = (Join-Path $Paths.Control 'mapping-launch.json'); variable = 'mappingChildPid' },
                [ordered]@{ request = $Paths.ReaderRequest; launch = $Paths.ReaderLaunch; variable = 'readerChildPid' })) {
            $currentPid = Get-Variable -Name $launchRecord.variable -ValueOnly
            if ($null -eq $currentPid -and (Test-Path -LiteralPath $launchRecord.request)) {
                try {
                    Wait-ForPath -Path $launchRecord.launch -TimeoutSeconds 5
                    $launchData = Get-Content -LiteralPath $launchRecord.launch -Raw | ConvertFrom-Json
                    Set-Variable -Name $launchRecord.variable -Value ([int]$launchData.pid)
                }
                catch {
                    $cleanup.residual += "$($launchRecord.variable)-launch: $($_.Exception.Message)"
                }
            }
        }
        $childJoinConfirmed = $true
        foreach ($childRecord in @(
                [ordered]@{ name = 'mapping-child-exit'; pid = $mappingChildPid },
                [ordered]@{ name = 'reader-child-exit'; pid = $readerChildPid })) {
            if ($null -ne $childRecord.pid) {
                try {
                    Wait-ForProcessExit -ProcessId ([int]$childRecord.pid)
                }
                catch {
                    $childJoinConfirmed = $false
                    $cleanup.residual += "$($childRecord.name): $($_.Exception.Message)"
                }
            }
        }
        if ($childJoinConfirmed) {
        try {
            if ($null -ne $readOnlyPartition -and (Test-Path -LiteralPath $Paths.ReadOnlyMount)) {
                Remove-PartitionAccessPath -InputObject $readOnlyPartition -AccessPath $Paths.ReadOnlyMount -ErrorAction Stop
            }
        }
        catch {
            $cleanup.residual += "mount-removal: $($_.Exception.Message)"
        }
        try {
            if ($readOnlyAttached -and $null -ne $readOnlyHandle) {
                [MrieVhdxPrototype.VirtualDisk]::Detach($readOnlyHandle)
                $readOnlyAttached = $false
            }
        }
        catch {
            $cleanup.residual += "readonly-detach: $($_.Exception.Message)"
        }
        try {
            if ($null -ne $readOnlyHandle) { $readOnlyHandle.Dispose(); $readOnlyHandle = $null }
        }
        catch {
            $cleanup.residual += "readonly-handle-dispose: $($_.Exception.Message)"
        }
        try {
            if ($null -ne $hostGuard) { $hostGuard.Dispose(); $hostGuard = $null }
        }
        catch {
            $cleanup.residual += "host-guard-dispose: $($_.Exception.Message)"
        }
        try {
            if ($null -ne $finalImage -and (Test-Path -LiteralPath $finalImage)) {
                $detachedImage = Get-DiskImage -ImagePath $finalImage -ErrorAction Stop
                if ($detachedImage.Attached) {
                    throw 'Final synthetic VHDX remained attached after native detach.'
                }
            }
        }
        catch {
            $cleanup.residual += "readonly-detach-verification: $($_.Exception.Message)"
        }
        try {
            $buildMountItemForCleanup = if (Test-Path -LiteralPath $Paths.BuildMount) {
                Get-Item -LiteralPath $Paths.BuildMount -Force -ErrorAction Stop
            }
            else {
                $null
            }
            $buildMountIsReparse = (
                $null -ne $buildMountItemForCleanup -and
                ($buildMountItemForCleanup.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)
            if ($buildMountAccessAdded -or $buildMountIsReparse) {
                $buildingStateForMountCleanup = Get-DiskImage -ImagePath $buildingImage -ErrorAction Stop
                if (-not $buildingStateForMountCleanup.Attached) {
                    throw 'The exact builder mount remains registered after its synthetic VHDX detached.'
                }
                $cleanupBinding = Get-ExactSyntheticDiskBinding -ImagePath $buildingImage -ExpectedSize $expectedVirtualSize -ExpectedPartitionStyle GPT -ExpectedReadOnly $false
                $normalizedBuildMount = $Paths.BuildMount.TrimEnd('\')
                $cleanupPartitions = @($cleanupBinding.Disk | Get-Partition -ErrorAction Stop | Where-Object {
                        @($_.AccessPaths | Where-Object {
                                ([string]$_).TrimEnd('\').Equals($normalizedBuildMount, [StringComparison]::OrdinalIgnoreCase)
                            }).Count -eq 1
                    })
                if ($cleanupPartitions.Count -ne 1) {
                    throw "The exact builder mount resolves to $($cleanupPartitions.Count) partitions on the bound synthetic disk; expected one."
                }
                Remove-PartitionAccessPath -InputObject $cleanupPartitions[0] -AccessPath $Paths.BuildMount -ErrorAction Stop
                $buildMountAccessAdded = $false
            }
        }
        catch {
            $cleanup.residual += "build-mount-removal: $($_.Exception.Message)"
        }
        try {
            if (Test-Path -LiteralPath $buildingImage) {
                $buildingStateForCleanup = Get-DiskImage -ImagePath $buildingImage -ErrorAction Stop
                if ($buildingStateForCleanup.Attached) {
                    Dismount-DiskImage -ImagePath $buildingImage -ErrorAction Stop
                }
                $buildingAttached = $false
            }
        }
        catch {
            $cleanup.residual += "building-detach: $($_.Exception.Message)"
        }

        foreach ($imageRecord in @(
                [ordered]@{ name = 'building-image'; path = $buildingImage },
                [ordered]@{ name = 'sealed-image'; path = $finalImage })) {
            if ($null -ne $imageRecord.path -and (Test-Path -LiteralPath $imageRecord.path)) {
                try {
                    $imageStateAfterCleanup = Get-DiskImage -ImagePath $imageRecord.path -ErrorAction Stop
                    if ($imageStateAfterCleanup.Attached) { throw "$($imageRecord.name) remains attached." }
                }
                catch {
                    $cleanup.residual += "$($imageRecord.name)-verification: $($_.Exception.Message)"
                }
            }
        }
        foreach ($mountRecord in @(
                [ordered]@{ name = 'build-mount'; path = $Paths.BuildMount },
                [ordered]@{ name = 'readonly-mount'; path = $Paths.ReadOnlyMount })) {
            if (Test-Path -LiteralPath $mountRecord.path) {
                try {
                    $mountStateAfterCleanup = Get-Item -LiteralPath $mountRecord.path -Force
                    if (($mountStateAfterCleanup.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                        throw "$($mountRecord.name) remains a reparse/mount point."
                    }
                }
                catch {
                    $cleanup.residual += "$($mountRecord.name)-verification: $($_.Exception.Message)"
                }
            }
        }
        }
        else {
            $cleanup.residual += 'storage-teardown-skipped: an exact child exit was not confirmed'
        }

        Start-Sleep -Milliseconds 300

        foreach ($directoryGuard in $workerDirectoryGuards) {
            try { $directoryGuard.Dispose() }
            catch { $cleanup.residual += "worker-directory-guard: $($_.Exception.Message)" }
        }
        $cleanup.runRootRemoved = $false
        $cleanup.preserved = Test-Path -LiteralPath $Paths.RunRoot
        $cleanup.succeeded = $childJoinConfirmed -and $cleanup.residual.Count -eq 0

        if ($cleanup.succeeded) {
            Add-ProbeResult -Id 'C-11-CONTROLLED' -Status INFO -Summary 'All recorded children exited; every image created by this run was detached; mount points were removed; and the exact synthetic run was intentionally preserved for safe review.' -Evidence $cleanup
            Add-ProbeResult -Id 'C-11' -Status BLOCKED -Summary 'Automatic recursive deletion is disabled; safe identity-bound removal of the preserved synthetic run remains unproved.' -Evidence $cleanup -Core
        }
        else {
            Add-ProbeResult -Id 'C-11' -Status FAIL -Summary 'Exact cleanup did not fully complete; the synthetic run was preserved rather than broadening deletion.' -Evidence $cleanup -Core
        }

        $disposition = if ($script:CoreFailure) { 'REJECTED' } elseif ($script:ProofIncomplete) { 'HOST_PROOF_INCOMPLETE' } else { 'PROVEN_FEASIBLE' }
        $resultStatus = if ($script:CoreFailure) { 'FAIL' } elseif ($script:ProofIncomplete) { 'PARTIAL' } else { 'PASS' }
        $result = [ordered]@{
            schema = 'mrie.phase3b.vhdx-host-prototype-result.v1'
            runId = $RunId
            status = $resultStatus
            disposition = $disposition
            startedAtUtc = $started.ToString('O')
            completedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
            authorizationCommit = '18746da'
            scope = [ordered]@{
                syntheticOnly = $true
                historicalRawAccess = $false
                networkAccess = $false
                accountServiceTaskFeatureDependencyCreated = $false
                rebootExecuted = $false
                checkpointCandidate = $false
            }
            facts = $script:Facts
            tests = @($script:Results)
            cleanup = $cleanup
            workerError = $workerError
            limitations = @(
                'Distinct long-lived Reader and Custodian principals were not proven because account creation is unauthorized.',
                'Attachment-level GR/GX is granted to the exact same-account Reader SID; direct volume/device raw-read isolation is not proven.',
                'Reboot recovery was not tested because reboot authorization is excluded.',
                'Production activation custody and full crash-injection matrices were not executed by this host-only harness.',
                'Administrator, SYSTEM, kernel, trusted-role, physical, and offline-disk compromise remain outside the threat claim.'
            )
        }
        Write-AtomicJson -Path $Paths.Result -Value $result
    }

    if ($script:CoreFailure) {
        exit 2
    }
    if ($script:ProofIncomplete) {
        exit 3
    }
}

Get-ProjectRoot | Out-Null

switch ($Mode) {
    'Validate' {
        [ordered]@{
            parser = 'PASS'
            nativeApiCompilation = 'DEFERRED_TO_RUN_LOCAL_TEMP'
            isAdministrator = Test-IsAdministrator
            storageModule = [string](Get-Module -ListAvailable Storage | Select-Object -First 1 -ExpandProperty Version)
            diskpart = (Get-Command diskpart.exe -ErrorAction Stop).Source
            mountDiskImage = [bool](Get-Command Mount-DiskImage -ErrorAction Stop)
            projectRoot = Get-ProjectRoot
        } | ConvertTo-Json -Depth 4
    }
    'Run' { Invoke-Orchestrator }
    'Elevated' {
        if ([string]::IsNullOrWhiteSpace($RunId)) { throw 'RunId is required for Elevated mode.' }
        Invoke-ElevatedPrototype -Paths (Get-RunPaths -ValidatedRunId $RunId)
    }
    'MappedChild' {
        if ([string]::IsNullOrWhiteSpace($RunId)) { throw 'RunId is required for MappedChild mode.' }
        if ([string]::IsNullOrWhiteSpace($RequestPath)) { throw 'RequestPath is required for MappedChild mode.' }
        Assert-ContainedPath -Path $RequestPath -Parent $script:PrototypeDataRoot | Out-Null
        Assert-NoExistingReparseComponent -Path $RequestPath
        Invoke-MappedChild
    }
    'ReaderChild' {
        if ([string]::IsNullOrWhiteSpace($RunId)) { throw 'RunId is required for ReaderChild mode.' }
        Invoke-ReaderChild
    }
}
