#requires -Version 7.4

<#!
.SYNOPSIS
    Bounded synthetic-only ADR 0010 VHDX activation/recovery harness.

.DESCRIPTION
    This is a non-production proof harness. It may operate only on a disposable
    run below the exact sealed-storage synthetic roots. It never reads historical
    evidence, performs network access, creates identities/services/tasks, reboots,
    or creates a Checkpoint 3B candidate. Mode Run is intentionally fail-closed
    because the current Reader-controlled pathname ancestors cannot safely bind
    elevated DiskPart and VHD/mount pathname consumers.
#>

[CmdletBinding()]
param(
    [ValidateSet('Validate', 'SelfTest', 'Run', 'Elevated')]
    [string] $Mode = 'Validate',

    [ValidatePattern('^sealed-synthetic-[0-9]{8}t[0-9]{6}z-[0-9a-f]{8}$')]
    [string] $RunId,

    [string] $RequestBase64,

    [ValidatePattern('^[A-F0-9]{64}$')]
    [string] $RequestSha256,

    [int64] $RequestByteCount = -1,

    [string] $VerifiedSourcePath,

    [ValidatePattern('^[A-F0-9]{64}$')]
    [string] $VerifiedSourceSha256,

    [int64] $VerifiedSourceByteCount = -1,

    [ValidatePattern('^mrie-sealed-result-[0-9a-f]{64}$')]
    [string] $ResultPipeName
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$script:ExpectedProjectRoot = 'C:\Projects\Market Rotation Intelligence Engine'
$script:DataRoot = Join-Path $script:ExpectedProjectRoot 'data\quarantine\sealed-storage-synthetic'
$script:ReportRoot = Join-Path $script:ExpectedProjectRoot 'reports\prototypes\phase3b-sealed-storage'
$script:Utf8NoBom = [Text.UTF8Encoding]::new($false)
$script:StrictUtf8NoBom = [Text.UTF8Encoding]::new($false, $true)
$script:SystemDirectory = [IO.Path]::GetFullPath([Environment]::SystemDirectory)
$script:ResidueOrder = @('ATTACHED_IMAGE', 'MOUNT_PATH', 'LIVE_CHILD', 'IDENTITY_UNVERIFIED')
$script:MutationVerbs = @('mount', 'dismount', 'attach', 'detach', 'delete', 'remove', 'repair', 'promote')
$script:HarnessSourcePath = if (-not [string]::IsNullOrWhiteSpace($VerifiedSourcePath)) {
    [IO.Path]::GetFullPath($VerifiedSourcePath)
}
elseif (-not [string]::IsNullOrWhiteSpace($PSCommandPath)) {
    [IO.Path]::GetFullPath($PSCommandPath)
}
else {
    throw 'The harness source path is unavailable.'
}

function Get-ProjectRoot {
    $root = [IO.Path]::GetFullPath(
        (Split-Path (Split-Path (Split-Path $script:HarnessSourcePath -Parent) -Parent) -Parent)
    )
    if (-not $root.Equals($script:ExpectedProjectRoot, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Harness root mismatch: $root"
    }
    return $root
}

function Get-SystemExecutablePath {
    param(
        [Parameter(Mandatory)]
        [ValidateSet('diskpart.exe', 'fsutil.exe', 'icacls.exe')]
        [string] $Name
    )

    $path = [IO.Path]::GetFullPath((Join-Path $script:SystemDirectory $Name))
    if (-not [IO.File]::Exists($path)) { throw "Required Windows executable is absent: $Name" }
    return $path
}

function Get-TrustedPowerShellExecutable {
    $processPath = [IO.Path]::GetFullPath((Get-Process -Id $PID -ErrorAction Stop).Path)
    $expectedPath = [IO.Path]::GetFullPath((Join-Path $PSHOME 'pwsh.exe'))
    if (-not $processPath.Equals($expectedPath, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Current PowerShell process path does not match its runtime home.'
    }
    $trustedRoots = @(
        [Environment]::GetFolderPath([Environment+SpecialFolder]::ProgramFiles),
        [Environment]::GetFolderPath([Environment+SpecialFolder]::ProgramFilesX86)
    ) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
    if (@($trustedRoots | Where-Object {
                $root = [IO.Path]::GetFullPath($_).TrimEnd('\')
                $processPath.StartsWith("$root\", [StringComparison]::OrdinalIgnoreCase)
            }).Count -eq 0) {
        throw 'PowerShell UAC host is not installed under an OS-protected Program Files root.'
    }
    $item = Get-Item -LiteralPath $processPath -Force
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw 'PowerShell UAC host is an unexpected reparse-point file.'
    }
    $signature = Get-AuthenticodeSignature -LiteralPath $processPath
    if (
        $signature.Status -ne [Management.Automation.SignatureStatus]::Valid -or
        $null -eq $signature.SignerCertificate -or
        -not $signature.SignerCertificate.Subject.Contains(
            'Microsoft Corporation',
            [StringComparison]::OrdinalIgnoreCase
        )
    ) { throw 'PowerShell UAC host lacks the required valid Microsoft signature.' }
    return [ordered]@{
        path = $processPath
        sha256 = Get-FileSha256 -Path $processPath
        signatureStatus = [string]$signature.Status
        signerThumbprint = [string]$signature.SignerCertificate.Thumbprint
        signerSubject = [string]$signature.SignerCertificate.Subject
        version = [string]$PSVersionTable.PSVersion
    }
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
        throw "Path escapes its authorized synthetic subtree: $full"
    }
    if (
        $full.Contains('\data\raw\', [StringComparison]::OrdinalIgnoreCase) -or
        $full.Contains('consumed', [StringComparison]::OrdinalIgnoreCase)
    ) {
        throw "Historical raw and consumed-marker paths are forbidden: $full"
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
        throw "$Label path mismatch."
    }
    return $expectedFull
}

function Assert-NoExistingReparseComponent {
    param([Parameter(Mandatory)] [string] $Path)

    $root = (Get-ProjectRoot).TrimEnd('\')
    $target = [IO.Path]::GetFullPath($Path).TrimEnd('\')
    if (
        -not $target.Equals($root, [StringComparison]::OrdinalIgnoreCase) -and
        -not $target.StartsWith("$root\", [StringComparison]::OrdinalIgnoreCase)
    ) {
        throw "Reparse validation target escapes the project root: $target"
    }

    # Validate existing components from the trusted project root downward.  A
    # deepest-first walk could resolve through an ancestor junction before it
    # noticed that the ancestor was a reparse point.
    $cursor = $root
    $relative = [IO.Path]::GetRelativePath($root, $target)
    $components = if ($relative -eq '.') { @() } else { @($relative.Split('\')) }
    foreach ($component in @('.') + $components) {
        if ($component -ne '.') { $cursor = Join-Path $cursor $component }
        if ([IO.File]::Exists($cursor) -or [IO.Directory]::Exists($cursor)) {
            $item = Get-Item -LiteralPath $cursor -Force
            if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw "Unexpected reparse component: $cursor"
            }
        }
    }
}

function Get-RunPaths {
    param([Parameter(Mandatory)] [string] $ValidatedRunId)

    $runRoot = Assert-ContainedPath -Path (Join-Path $script:DataRoot $ValidatedRunId) -Parent $script:DataRoot
    $reportRoot = Assert-ContainedPath -Path (Join-Path $script:ReportRoot $ValidatedRunId) -Parent $script:ReportRoot
    return [ordered]@{
        RunRoot = $runRoot
        ReportRoot = $reportRoot
        Builder = Join-Path $runRoot 'builder'
        Custody = Join-Path $runRoot 'custody'
        Catalog = Join-Path $runRoot 'catalog'
        Control = Join-Path $runRoot 'control'
        BuildMount = Join-Path $runRoot 'mount-build'
        ReadOnlyMount = Join-Path $runRoot 'mount-readonly'
        FinalResult = Join-Path $reportRoot 'result.json'
    }
}

function ConvertTo-CanonicalJsonBytes {
    param([Parameter(Mandatory)] [object] $Value)

    $json = $Value | ConvertTo-Json -Depth 64 -Compress
    return $script:Utf8NoBom.GetBytes($json)
}

function Get-BytesSha256 {
    param([Parameter(Mandatory)] [byte[]] $Bytes)

    return [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($Bytes))
}

function Initialize-NativeHandleIdentityType {
    if ($null -ne ('Mrie.SealedEvidence.NativeFileIdentity' -as [type])) { return }

    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Mrie.SealedEvidence
{
    public static class NativeFileIdentity
    {
        [StructLayout(LayoutKind.Sequential)]
        private struct NativeFileTime
        {
            public uint Low;
            public uint High;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct ByHandleFileInformation
        {
            public uint FileAttributes;
            public NativeFileTime CreationTime;
            public NativeFileTime LastAccessTime;
            public NativeFileTime LastWriteTime;
            public uint VolumeSerialNumber;
            public uint FileSizeHigh;
            public uint FileSizeLow;
            public uint NumberOfLinks;
            public uint FileIndexHigh;
            public uint FileIndexLow;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct NativeUnicodeString
        {
            public ushort Length;
            public ushort MaximumLength;
            public IntPtr Buffer;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct NativeObjectAttributes
        {
            public int Length;
            public IntPtr RootDirectory;
            public IntPtr ObjectName;
            public uint Attributes;
            public IntPtr SecurityDescriptor;
            public IntPtr SecurityQualityOfService;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct NativeIoStatusBlock
        {
            public IntPtr Status;
            public UIntPtr Information;
        }

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool GetFileInformationByHandle(
            SafeFileHandle handle,
            out ByHandleFileInformation information
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool GetNamedPipeClientProcessId(
            SafePipeHandle pipe,
            out uint clientProcessId
        );

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern SafeFileHandle CreateFileW(
            string fileName,
            uint desiredAccess,
            uint shareMode,
            IntPtr securityAttributes,
            uint creationDisposition,
            uint flagsAndAttributes,
            IntPtr templateFile
        );

        [DllImport("ntdll.dll")]
        private static extern int NtCreateFile(
            out SafeFileHandle fileHandle,
            uint desiredAccess,
            ref NativeObjectAttributes objectAttributes,
            out NativeIoStatusBlock ioStatusBlock,
            IntPtr allocationSize,
            uint fileAttributes,
            uint shareAccess,
            uint createDisposition,
            uint createOptions,
            IntPtr eaBuffer,
            uint eaLength
        );

        [DllImport("ntdll.dll")]
        private static extern uint RtlNtStatusToDosError(int status);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool DeviceIoControl(
            SafeFileHandle device,
            uint controlCode,
            IntPtr inputBuffer,
            uint inputBufferSize,
            byte[] outputBuffer,
            uint outputBufferSize,
            out uint bytesReturned,
            IntPtr overlapped
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool SetKernelObjectSecurity(
            SafeFileHandle handle,
            uint securityInformation,
            byte[] securityDescriptor
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool GetKernelObjectSecurity(
            SafeFileHandle handle,
            uint securityInformation,
            byte[] securityDescriptor,
            uint securityDescriptorLength,
            out uint requiredLength
        );

        public static string Describe(SafeFileHandle handle)
        {
            ByHandleFileInformation information;
            if (!GetFileInformationByHandle(handle, out information))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            return String.Format(
                "{0:X8}:{1:X8}{2:X8}|{3}|{4}|{5}",
                information.VolumeSerialNumber,
                information.FileIndexHigh,
                information.FileIndexLow,
                information.NumberOfLinks,
                information.FileAttributes,
                ((ulong)information.FileSizeHigh << 32) | information.FileSizeLow
            );
        }

        public static uint PipeClientProcessId(SafePipeHandle pipe)
        {
            uint clientProcessId;
            if (!GetNamedPipeClientProcessId(pipe, out clientProcessId))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            return clientProcessId;
        }

        public static SafeFileHandle OpenDirectory(
            string path,
            bool allowWriteSharing,
            bool allowChildCreation
        )
        {
            const uint FILE_READ_ATTRIBUTES = 0x00000080;
            const uint FILE_ADD_SUBDIRECTORY = 0x00000004;
            const uint FILE_TRAVERSE = 0x00000020;
            const uint FILE_SHARE_READ = 0x00000001;
            const uint FILE_SHARE_WRITE = 0x00000002;
            const uint OPEN_EXISTING = 3;
            const uint FILE_FLAG_BACKUP_SEMANTICS = 0x02000000;
            const uint FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000;

            SafeFileHandle handle = CreateFileW(
                path,
                FILE_READ_ATTRIBUTES | (allowChildCreation ?
                    FILE_ADD_SUBDIRECTORY | FILE_TRAVERSE : 0),
                FILE_SHARE_READ | (allowWriteSharing ? FILE_SHARE_WRITE : 0),
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                IntPtr.Zero
            );
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error);
            }
            return handle;
        }

        public static SafeFileHandle CreateProtectedFile(string path)
        {
            const uint GENERIC_READ = 0x80000000;
            const uint GENERIC_WRITE = 0x40000000;
            const uint WRITE_DAC = 0x00040000;
            const uint WRITE_OWNER = 0x00080000;
            const uint CREATE_NEW = 1;
            const uint FILE_ATTRIBUTE_NORMAL = 0x00000080;
            const uint FILE_FLAG_WRITE_THROUGH = 0x80000000;
            SafeFileHandle handle = CreateFileW(
                path,
                GENERIC_READ | GENERIC_WRITE | WRITE_DAC | WRITE_OWNER,
                0,
                IntPtr.Zero,
                CREATE_NEW,
                FILE_ATTRIBUTE_NORMAL | FILE_FLAG_WRITE_THROUGH,
                IntPtr.Zero
            );
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error);
            }
            return handle;
        }

        public static SafeFileHandle CreateProtectedDirectoryRelative(
            SafeFileHandle parent,
            string leafName,
            string readerSid
        )
        {
            if (
                String.IsNullOrWhiteSpace(leafName) ||
                leafName == "." || leafName == ".." ||
                leafName.IndexOf('\\') >= 0 || leafName.IndexOf('/') >= 0
            )
            {
                throw new ArgumentException("Protected directory leaf name is invalid.", nameof(leafName));
            }
            string sddl = String.Format(
                "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FRFX;;;{0})",
                readerSid
            );
            RawSecurityDescriptor descriptor = new RawSecurityDescriptor(sddl);
            byte[] binary = new byte[descriptor.BinaryLength];
            descriptor.GetBinaryForm(binary, 0);
            GCHandle pinned = GCHandle.Alloc(binary, GCHandleType.Pinned);
            IntPtr nameBuffer = IntPtr.Zero;
            IntPtr unicodeBuffer = IntPtr.Zero;
            bool parentReference = false;
            try
            {
                byte[] nameBytes = Encoding.Unicode.GetBytes(leafName);
                if (nameBytes.Length == 0 || nameBytes.Length > ushort.MaxValue - 2)
                {
                    throw new ArgumentException("Protected directory leaf name length is invalid.", nameof(leafName));
                }
                nameBuffer = Marshal.StringToHGlobalUni(leafName);
                NativeUnicodeString unicodeName = new NativeUnicodeString
                {
                    Length = checked((ushort)nameBytes.Length),
                    MaximumLength = checked((ushort)(nameBytes.Length + 2)),
                    Buffer = nameBuffer
                };
                unicodeBuffer = Marshal.AllocHGlobal(Marshal.SizeOf<NativeUnicodeString>());
                Marshal.StructureToPtr(unicodeName, unicodeBuffer, false);
                parent.DangerousAddRef(ref parentReference);
                NativeObjectAttributes attributes = new NativeObjectAttributes
                {
                    Length = Marshal.SizeOf<NativeObjectAttributes>(),
                    RootDirectory = parent.DangerousGetHandle(),
                    ObjectName = unicodeBuffer,
                    Attributes = 0x00000040,
                    SecurityDescriptor = pinned.AddrOfPinnedObject(),
                    SecurityQualityOfService = IntPtr.Zero
                };
                const uint FILE_READ_ATTRIBUTES = 0x00000080;
                const uint READ_CONTROL = 0x00020000;
                const uint SYNCHRONIZE = 0x00100000;
                const uint FILE_ATTRIBUTE_DIRECTORY = 0x00000010;
                const uint FILE_SHARE_READ = 0x00000001;
                const uint FILE_CREATE = 2;
                const uint FILE_DIRECTORY_FILE = 0x00000001;
                const uint FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020;
                const uint FILE_OPEN_REPARSE_POINT = 0x00200000;
                SafeFileHandle created;
                NativeIoStatusBlock ioStatus;
                int status = NtCreateFile(
                    out created,
                    FILE_READ_ATTRIBUTES | READ_CONTROL | SYNCHRONIZE,
                    ref attributes,
                    out ioStatus,
                    IntPtr.Zero,
                    FILE_ATTRIBUTE_DIRECTORY,
                    FILE_SHARE_READ,
                    FILE_CREATE,
                    FILE_DIRECTORY_FILE | FILE_SYNCHRONOUS_IO_NONALERT |
                        FILE_OPEN_REPARSE_POINT,
                    IntPtr.Zero,
                    0
                );
                if (status < 0)
                {
                    if (created != null) { created.Dispose(); }
                    throw new Win32Exception((int)RtlNtStatusToDosError(status));
                }
                if (created == null || created.IsInvalid)
                {
                    if (created != null) { created.Dispose(); }
                    throw new InvalidOperationException("Native protected directory creation returned no handle.");
                }
                return created;
            }
            finally
            {
                if (parentReference) { parent.DangerousRelease(); }
                if (unicodeBuffer != IntPtr.Zero) { Marshal.FreeHGlobal(unicodeBuffer); }
                if (nameBuffer != IntPtr.Zero) { Marshal.FreeHGlobal(nameBuffer); }
                pinned.Free();
            }
        }

        public static void SetProtectedFileSecurity(SafeFileHandle handle, string readerSid)
        {
            const uint OWNER_SECURITY_INFORMATION = 0x00000001;
            const uint DACL_SECURITY_INFORMATION = 0x00000004;
            const uint PROTECTED_DACL_SECURITY_INFORMATION = 0x80000000;
            string sddl = String.Format(
                "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;{0})",
                readerSid
            );
            RawSecurityDescriptor descriptor = new RawSecurityDescriptor(sddl);
            byte[] binary = new byte[descriptor.BinaryLength];
            descriptor.GetBinaryForm(binary, 0);
            if (!SetKernelObjectSecurity(
                handle,
                OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION |
                    PROTECTED_DACL_SECURITY_INFORMATION,
                binary
            ))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
        }

        public static string ValidateProtectedDirectorySecurity(
            SafeFileHandle handle,
            string readerSid
        )
        {
            const uint OWNER_SECURITY_INFORMATION = 0x00000001;
            const uint DACL_SECURITY_INFORMATION = 0x00000004;
            uint required;
            GetKernelObjectSecurity(
                handle,
                OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                null,
                0,
                out required
            );
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError);
            }
            byte[] binary = new byte[required];
            if (!GetKernelObjectSecurity(
                handle,
                OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                binary,
                (uint)binary.Length,
                out required
            ))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            RawSecurityDescriptor descriptor = new RawSecurityDescriptor(binary, 0);
            SecurityIdentifier administrators = new SecurityIdentifier(
                WellKnownSidType.BuiltinAdministratorsSid,
                null
            );
            SecurityIdentifier system = new SecurityIdentifier(
                WellKnownSidType.LocalSystemSid,
                null
            );
            SecurityIdentifier reader = new SecurityIdentifier(readerSid);
            if (
                descriptor.Owner == null || !descriptor.Owner.Equals(administrators) ||
                (descriptor.ControlFlags & ControlFlags.DiscretionaryAclProtected) == 0 ||
                descriptor.DiscretionaryAcl == null || descriptor.DiscretionaryAcl.Count != 3
            )
            {
                throw new InvalidOperationException("Protected directory owner or DACL shape is invalid.");
            }
            const int FULL_CONTROL = 0x001F01FF;
            const int READ_EXECUTE_SYNCHRONIZE = 0x001200A9;
            bool sawSystem = false;
            bool sawAdministrators = false;
            bool sawReader = false;
            foreach (GenericAce genericAce in descriptor.DiscretionaryAcl)
            {
                CommonAce ace = genericAce as CommonAce;
                if (
                    ace == null || ace.AceQualifier != AceQualifier.AccessAllowed ||
                    (ace.AceFlags & AceFlags.Inherited) != 0 ||
                    (ace.AceFlags & (AceFlags.ObjectInherit | AceFlags.ContainerInherit)) !=
                        (AceFlags.ObjectInherit | AceFlags.ContainerInherit)
                )
                {
                    throw new InvalidOperationException("Protected directory contains an invalid ACE.");
                }
                if (ace.SecurityIdentifier.Equals(system) && ace.AccessMask == FULL_CONTROL)
                {
                    if (sawSystem) { throw new InvalidOperationException("Duplicate System ACE."); }
                    sawSystem = true;
                }
                else if (
                    ace.SecurityIdentifier.Equals(administrators) &&
                    ace.AccessMask == FULL_CONTROL
                )
                {
                    if (sawAdministrators)
                    {
                        throw new InvalidOperationException("Duplicate Administrators ACE.");
                    }
                    sawAdministrators = true;
                }
                else if (
                    ace.SecurityIdentifier.Equals(reader) &&
                    ace.AccessMask == READ_EXECUTE_SYNCHRONIZE
                )
                {
                    if (sawReader) { throw new InvalidOperationException("Duplicate Reader ACE."); }
                    sawReader = true;
                }
                else
                {
                    throw new InvalidOperationException("Protected directory trustee or access mask is invalid.");
                }
            }
            if (!sawSystem || !sawAdministrators || !sawReader)
            {
                throw new InvalidOperationException("Protected directory required ACE is absent.");
            }
            return descriptor.GetSddlForm(
                AccessControlSections.Owner | AccessControlSections.Group |
                    AccessControlSections.Access
            );
        }

        public static string ReadMountPointSubstituteName(SafeFileHandle handle)
        {
            const uint FSCTL_GET_REPARSE_POINT = 0x000900A8;
            const uint IO_REPARSE_TAG_MOUNT_POINT = 0xA0000003;
            byte[] buffer = new byte[16 * 1024];
            uint bytesReturned;
            if (!DeviceIoControl(
                handle,
                FSCTL_GET_REPARSE_POINT,
                IntPtr.Zero,
                0,
                buffer,
                (uint)buffer.Length,
                out bytesReturned,
                IntPtr.Zero
            ))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            if (bytesReturned < 16 || BitConverter.ToUInt32(buffer, 0) != IO_REPARSE_TAG_MOUNT_POINT)
            {
                throw new InvalidOperationException("Retained directory is not a mount-point reparse object.");
            }
            int offset = 16 + BitConverter.ToUInt16(buffer, 8);
            int length = BitConverter.ToUInt16(buffer, 10);
            if (length <= 0 || (length % 2) != 0 || offset < 16 || offset + length > bytesReturned)
            {
                throw new InvalidOperationException("Mount-point reparse data is malformed.");
            }
            return Encoding.Unicode.GetString(buffer, offset, length);
        }
    }
}
'@
}

function Get-NativeHandleIdentity {
    param([Parameter(Mandatory)] [Microsoft.Win32.SafeHandles.SafeFileHandle] $Handle)

    Initialize-NativeHandleIdentityType
    $parts = [Mrie.SealedEvidence.NativeFileIdentity]::Describe($Handle).Split('|')
    if ($parts.Count -ne 4) { throw 'Native retained-handle identity was malformed.' }
    return [ordered]@{
        fileId = $parts[0]
        linkCount = [uint32]$parts[1]
        fileAttributes = [uint32]$parts[2]
        byteCount = [uint64]$parts[3]
        identityKind = 'BY_HANDLE_FILE_INFORMATION_VOLUME_AND_64_BIT_FILE_INDEX'
    }
}

function Get-OpenHandleIdentity {
    param([Parameter(Mandatory)] [IO.FileStream] $Stream)

    return Get-NativeHandleIdentity -Handle $Stream.SafeFileHandle
}

function Open-ExactFileEvidence {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [string] $ExpectedSha256,
        [Nullable[int64]] $ExpectedByteCount,
        [string] $ExpectedFileId,
        [int64] $MaximumByteCount = 1048576,
        [switch] $ParseJson,
        [switch] $ShareRead
    )

    $fullPath = [IO.Path]::GetFullPath($Path)
    Assert-NoExistingReparseComponent -Path $fullPath
    $stream = [IO.FileStream]::new(
        $fullPath,
        [IO.FileMode]::Open,
        [IO.FileAccess]::Read,
        $(if ($ShareRead) { [IO.FileShare]::Read } else { [IO.FileShare]::None }),
        4096,
        [IO.FileOptions]::SequentialScan
    )
    try {
        $handleIdentity = Get-OpenHandleIdentity -Stream $stream
        if (($handleIdentity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw 'Exact evidence acquisition refused a reparse-point handle.'
        }
        $length = [int64]$stream.Length
        if (
            $length -lt 0 -or $length -gt $MaximumByteCount -or
            $length -gt [int]::MaxValue -or $handleIdentity.byteCount -ne [uint64]$length
        ) {
            throw 'Exact evidence byte length is invalid or changed.'
        }
        $bytes = [byte[]]::new([int]$length)
        $offset = 0
        while ($offset -lt $bytes.Length) {
            $read = $stream.Read($bytes, $offset, $bytes.Length - $offset)
            if ($read -le 0) { throw 'Exact evidence acquisition ended before the retained-handle length.' }
            $offset += $read
        }
        if ($stream.Position -ne $length -or $stream.Length -ne $length) {
            throw 'Exact evidence length changed during retained-handle acquisition.'
        }
        $sha256 = Get-BytesSha256 $bytes
        if (
            -not [string]::IsNullOrWhiteSpace($ExpectedSha256) -and
            -not $sha256.Equals($ExpectedSha256, [StringComparison]::Ordinal)
        ) { throw 'Exact evidence SHA-256 did not match its expected identity.' }
        if ($null -ne $ExpectedByteCount -and $length -ne $ExpectedByteCount.Value) {
            throw 'Exact evidence byte count did not match its expected identity.'
        }
        if (
            -not [string]::IsNullOrWhiteSpace($ExpectedFileId) -and
            -not $handleIdentity.fileId.Equals($ExpectedFileId, [StringComparison]::Ordinal)
        ) { throw 'Exact evidence file identity did not match its expected identity.' }

        $text = $null
        $value = $null
        if ($ParseJson) {
            $text = $script:StrictUtf8NoBom.GetString($bytes)
            if ($text.Length -eq 0 -or $text[0] -eq [char]0xFEFF) {
                throw 'Exact JSON evidence must be nonempty UTF-8 without a BOM.'
            }
            $value = $text | ConvertFrom-Json -Depth 64 -ErrorAction Stop
        }
        return [ordered]@{
            path = $fullPath
            stream = $stream
            bytes = $bytes
            text = $text
            value = $value
            sha256 = $sha256
            byteCount = $length
            fileId = $handleIdentity.fileId
            linkCount = $handleIdentity.linkCount
            fileAttributes = $handleIdentity.fileAttributes
            identityKind = $handleIdentity.identityKind
        }
    }
    catch {
        $stream.Dispose()
        throw
    }
}

function Close-ExactFileEvidence {
    param([Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Evidence)

    if ($null -ne $Evidence.stream) {
        $Evidence.stream.Dispose()
        $Evidence.stream = $null
    }
}

function Get-GuardedDirectoryPaths {
    param([Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Paths)

    $root = Get-ProjectRoot
    $candidates = @(
        $root,
        (Join-Path $root 'data'),
        (Join-Path $root 'data\quarantine'),
        (Join-Path $root 'reports'),
        (Join-Path $root 'reports\prototypes')
    )
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($candidate in $candidates) {
        $full = [IO.Path]::GetFullPath($candidate)
        if (-not $full.Equals($root, [StringComparison]::OrdinalIgnoreCase)) {
            Assert-ContainedPath -Path $full -Parent $root | Out-Null
        }
        if ($seen.Add($full)) { $full }
    }
}

function Open-RetainedDirectoryGuard {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [string] $ExpectedFileId,
        [switch] $AllowWriteSharing,
        [switch] $AllowChildCreation,
        [switch] $RequireMountPointReparse
    )

    $fullPath = [IO.Path]::GetFullPath($Path)
    Initialize-NativeHandleIdentityType
    $handle = [Mrie.SealedEvidence.NativeFileIdentity]::OpenDirectory(
        $fullPath,
        $AllowWriteSharing.IsPresent,
        $AllowChildCreation.IsPresent
    )
    try {
        $identity = Get-NativeHandleIdentity -Handle $handle
        if (($identity.fileAttributes -band [uint32][IO.FileAttributes]::Directory) -eq 0) {
            throw "Retained directory guard opened a non-directory target: $fullPath"
        }
        $isReparse = (
            $identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint
        ) -ne 0
        if ($isReparse -and -not $RequireMountPointReparse) {
            throw "Retained directory guard refused a reparse target: $fullPath"
        }
        if (-not $isReparse -and $RequireMountPointReparse) {
            throw "Retained mount guard required a reparse target: $fullPath"
        }
        if (
            -not [string]::IsNullOrWhiteSpace($ExpectedFileId) -and
            -not $identity.fileId.Equals($ExpectedFileId, [StringComparison]::Ordinal)
        ) { throw "Retained directory identity changed: $fullPath" }
        return [ordered]@{
            path = $fullPath
            handle = $handle
            fileId = $identity.fileId
            linkCount = $identity.linkCount
            fileAttributes = $identity.fileAttributes
            identityKind = $identity.identityKind
            shareMode = if ($AllowWriteSharing) {
                'SHARE_READ_WRITE_IDENTITY_OBSERVATION_ONLY'
            }
            else {
                'SHARE_READ_ONLY_IDENTITY_OBSERVATION_ONLY'
            }
            openMode = 'OPEN_REPARSE_POINT'
            childCreationAccess = $AllowChildCreation.IsPresent
        }
    }
    catch {
        $handle.Dispose()
        throw
    }
}

function Replace-RetainedDirectoryGuard {
    param(
        [Parameter(Mandatory)] [Collections.Generic.List[object]] $Guards,
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $ExpectedFileId,
        [switch] $AllowWriteSharing,
        [switch] $RequireMountPointReparse
    )

    $indexes = @(for ($index = 0; $index -lt $Guards.Count; $index++) {
            if (([string]$Guards[$index].path).Equals(
                    $Path,
                    [StringComparison]::OrdinalIgnoreCase
                )) { $index }
        })
    if ($indexes.Count -ne 1) { throw 'Directory guard replacement target is ambiguous.' }
    $index = [int]$indexes[0]
    $oldGuard = $Guards[$index]
    $oldIdentity = Get-NativeHandleIdentity -Handle $oldGuard.handle
    if ($oldIdentity.fileId -ne $ExpectedFileId) {
        throw 'Directory guard identity changed before share-mode transition.'
    }
    $newGuard = Open-RetainedDirectoryGuard -Path $Path -ExpectedFileId $ExpectedFileId -AllowWriteSharing:$AllowWriteSharing -RequireMountPointReparse:$RequireMountPointReparse
    $oldGuard.handle.Dispose()
    $oldGuard.handle = $null
    $Guards[$index] = $newGuard
    return $newGuard
}

function Close-RetainedDirectoryGuards {
    param([Parameter(Mandatory)] [AllowEmptyCollection()] [object[]] $Guards)

    for ($index = $Guards.Count - 1; $index -ge 0; $index--) {
        $guard = $Guards[$index]
        if ($null -ne $guard -and $null -ne $guard.handle) {
            $guard.handle.Dispose()
            $guard.handle = $null
        }
    }
}

function ConvertTo-CanonicalVolumeTarget {
    param([Parameter(Mandatory)] [string] $Target)

    $normalized = if ($Target.StartsWith('\??\', [StringComparison]::Ordinal)) {
        '\\?\' + $Target.Substring(4)
    }
    else { $Target }
    if (-not $normalized.StartsWith('\\?\Volume{', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Mount-point target is not a volume-GUID path: $Target"
    }
    return $normalized.TrimEnd('\').ToUpperInvariant()
}

function Assert-RetainedMountPointTarget {
    param(
        [Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Guard,
        [Parameter(Mandatory)] [string] $ExpectedVolumeTarget
    )

    Initialize-NativeHandleIdentityType
    $identity = Get-NativeHandleIdentity -Handle $Guard.handle
    if (($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -eq 0) {
        throw 'Expected retained mount directory is not a reparse point.'
    }
    $observed = [Mrie.SealedEvidence.NativeFileIdentity]::ReadMountPointSubstituteName(
        $Guard.handle
    )
    $observedCanonical = ConvertTo-CanonicalVolumeTarget -Target $observed
    $expectedCanonical = ConvertTo-CanonicalVolumeTarget -Target $ExpectedVolumeTarget
    if (-not $observedCanonical.Equals($expectedCanonical, [StringComparison]::Ordinal)) {
        throw 'Retained mount-point reparse target does not match the exact volume identity.'
    }
    return [ordered]@{
        fileId = $identity.fileId
        reparseTag = 'IO_REPARSE_TAG_MOUNT_POINT'
        substituteName = $observed
        canonicalVolumeTarget = $observedCanonical
    }
}

function Get-RetainedDirectoryIdentityObservation {
    param(
        [Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Guard,
        [Parameter(Mandatory)] [string] $ExpectedFileId
    )

    $identity = Get-NativeHandleIdentity -Handle $Guard.handle
    if (
        $identity.fileId -ne $ExpectedFileId -or
        ($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
    ) { throw 'Retained directory object did not match the expected non-reparse identity.' }
    return [ordered]@{
        fileId = $identity.fileId
        retainedObjectReparse = $false
        retainedObjectIdentityMatched = $true
        pathnameBinding = 'NOT_PROVEN'
    }
}

function Publish-FinalResultToController {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [object] $Result,
        [Parameter(Mandatory)] [string] $PipeName
    )

    $resultBytes = ConvertTo-CanonicalJsonBytes $Result
    $resultSha256 = Get-BytesSha256 $resultBytes
    $publishedFileId = $null
    try {
        $created = Write-NewBytes -Path $Path -Bytes $resultBytes
        $publishedFileId = $created.fileId
    }
    catch [IO.IOException] {
        # A create-once replay is acceptable only when one retained handle
        # proves the exact expected bytes and a single hard-link name.
        $existing = Open-ExactFileEvidence -Path $Path -ExpectedSha256 $resultSha256 -ExpectedByteCount $resultBytes.Length -MaximumByteCount 1048576 -ParseJson
        try {
            if (
                $existing.linkCount -ne 1 -or
                -not $existing.bytes.AsSpan().SequenceEqual($resultBytes)
            ) { throw 'Create-once final result conflicts with exact expected bytes.' }
            $publishedFileId = $existing.fileId
        }
        finally {
            Close-ExactFileEvidence -Evidence $existing
        }
    }

    # Hold the exact published file read-only with no write/delete sharing while
    # its bytes and native identity cross the authenticated process channel.
    $evidence = Open-ExactFileEvidence -Path $Path -ExpectedSha256 $resultSha256 -ExpectedByteCount $resultBytes.Length -ExpectedFileId $publishedFileId -MaximumByteCount 1048576 -ParseJson -ShareRead
    $client = $null
    try {
        if ($evidence.linkCount -ne 1) { throw 'Final result must have exactly one hard-link name.' }
        $envelope = [ordered]@{
            schema = 'mrie.sealed-evidence-result-pipe.v1'
            workerTokenAdministrator = Test-IsAdministrator
            finalResultPath = $evidence.path
            finalResultSha256 = $evidence.sha256
            finalResultByteCount = $evidence.byteCount
            finalResultFileId = $evidence.fileId
            identityKind = $evidence.identityKind
            finalResultBase64 = [Convert]::ToBase64String($evidence.bytes)
        }
        $envelopeBytes = ConvertTo-CanonicalJsonBytes $envelope
        $client = [IO.Pipes.NamedPipeClientStream]::new(
            '.',
            $PipeName,
            [IO.Pipes.PipeDirection]::InOut,
            [IO.Pipes.PipeOptions]::Asynchronous
        )
        $client.Connect(55000)
        $writer = [IO.BinaryWriter]::new($client, $script:Utf8NoBom, $true)
        $writer.Write([int]$envelopeBytes.Length)
        $writer.Write($envelopeBytes)
        $writer.Flush()

        $ack = [byte[]]::new(1)
        $ackTask = $client.ReadAsync($ack, 0, 1)
        if (-not $ackTask.Wait(30000) -or $ackTask.Result -ne 1 -or $ack[0] -ne 0xA5) {
            throw 'Controller did not acknowledge the exact retained final result.'
        }
    }
    finally {
        if ($null -ne $client) { $client.Dispose() }
        Close-ExactFileEvidence -Evidence $evidence
    }
}

function Receive-FinalResultFromWorker {
    param(
        [Parameter(Mandatory)] [IO.Pipes.NamedPipeServerStream] $Server,
        [Parameter(Mandatory)] [Diagnostics.Process] $Process,
        [Parameter(Mandatory)] [datetime] $ExpectedStartTime,
        [Parameter(Mandatory)] [string] $ExpectedPath,
        [Parameter(Mandatory)] [string] $ExpectedRunId,
        [ValidateRange(60, 900)] [int] $TimeoutSeconds = 600
    )

    $waitTask = $Server.WaitForConnectionAsync()
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not $waitTask.Wait(250)) {
        if ($Process.HasExited) { throw 'Elevated worker exited before publishing its exact result.' }
        if ($timer.Elapsed.TotalSeconds -ge $TimeoutSeconds) {
            throw 'Timed out waiting for the elevated exact-result channel.'
        }
    }
    $waitTask.GetAwaiter().GetResult()
    Initialize-NativeHandleIdentityType
    $clientPid = [Mrie.SealedEvidence.NativeFileIdentity]::PipeClientProcessId($Server.SafePipeHandle)
    if ($Process.HasExited -or $clientPid -ne [uint32]$Process.Id) {
        throw 'Exact-result pipe client is not the launched elevated worker.'
    }
    $freshProcess = Get-Process -Id $Process.Id -ErrorAction Stop
    if (
        $freshProcess.StartTime.ToUniversalTime() -ne $ExpectedStartTime.ToUniversalTime() -or
        $Process.HasExited
    ) { throw 'Exact-result pipe client process creation identity or liveness changed.' }

    $reader = [IO.BinaryReader]::new($Server, $script:StrictUtf8NoBom, $true)
    $envelopeLength = $reader.ReadInt32()
    if ($envelopeLength -le 0 -or $envelopeLength -gt 2097152) {
        throw 'Exact-result envelope length is invalid.'
    }
    $envelopeBytes = $reader.ReadBytes($envelopeLength)
    if ($envelopeBytes.Length -ne $envelopeLength) {
        throw 'Exact-result envelope ended before its declared length.'
    }
    $envelopeText = $script:StrictUtf8NoBom.GetString($envelopeBytes)
    $envelope = $envelopeText | ConvertFrom-Json -Depth 64 -ErrorAction Stop
    $expectedFullPath = Assert-ExactPath -Observed ([string]$envelope.finalResultPath) -Expected $ExpectedPath -Label 'Pipe-bound final result'
    if (
        $envelope.schema -ne 'mrie.sealed-evidence-result-pipe.v1' -or
        $envelope.workerTokenAdministrator -ne $true -or
        [string]::IsNullOrWhiteSpace([string]$envelope.finalResultSha256) -or
        [string]::IsNullOrWhiteSpace([string]$envelope.finalResultFileId) -or
        [int64]$envelope.finalResultByteCount -lt 1
    ) { throw 'Exact-result envelope schema or identity is invalid.' }
    $resultBytes = [Convert]::FromBase64String([string]$envelope.finalResultBase64)
    if (
        $resultBytes.Length -ne [int64]$envelope.finalResultByteCount -or
        (Get-BytesSha256 $resultBytes) -ne [string]$envelope.finalResultSha256
    ) { throw 'Exact-result envelope bytes do not match their canonical identity.' }

    $fileEvidence = Open-ExactFileEvidence -Path $expectedFullPath -ExpectedSha256 ([string]$envelope.finalResultSha256) -ExpectedByteCount ([int64]$envelope.finalResultByteCount) -ExpectedFileId ([string]$envelope.finalResultFileId) -MaximumByteCount 1048576 -ParseJson -ShareRead
    try {
        if (
            $fileEvidence.linkCount -ne 1 -or
            -not $fileEvidence.bytes.AsSpan().SequenceEqual($resultBytes) -or
            $fileEvidence.value.schema -ne 'mrie.phase3b.sealed-evidence-host-recovery-result.v1' -or
            $fileEvidence.value.runId -ne $ExpectedRunId -or
            $fileEvidence.value.scope.historicalRawAccess -or
            $fileEvidence.value.scope.networkAccess -or
            $fileEvidence.value.scope.checkpointCandidate
        ) { throw 'Pipe-bound final result violates its exact synthetic identity or scope.' }
        $resultText = $fileEvidence.text
        $freshBeforeAck = Get-Process -Id $Process.Id -ErrorAction Stop
        if (
            $Process.HasExited -or
            $freshBeforeAck.StartTime.ToUniversalTime() -ne $ExpectedStartTime.ToUniversalTime()
        ) { throw 'Elevated worker process identity changed before result acknowledgement.' }
        $Server.WriteByte(0xA5)
        $Server.Flush()
        return $resultText
    }
    finally {
        Close-ExactFileEvidence -Evidence $fileEvidence
    }
}

function New-VerifiedElevationBootstrap {
    param(
        [Parameter(Mandatory)] [string] $SourcePath,
        [Parameter(Mandatory)] [string] $ExpectedSourceSha256,
        [Parameter(Mandatory)] [int64] $ExpectedSourceByteCount,
        [Parameter(Mandatory)] [string] $ValidatedRunId,
        [Parameter(Mandatory)] [byte[]] $RequestBytes,
        [Parameter(Mandatory)] [string] $ExpectedRequestSha256,
        [Parameter(Mandatory)] [int64] $ExpectedRequestByteCount,
        [Parameter(Mandatory)] [string] $ValidatedResultPipeName
    )

    $sourcePathBase64 = [Convert]::ToBase64String($script:Utf8NoBom.GetBytes($SourcePath))
    $requestBase64 = [Convert]::ToBase64String($RequestBytes)
    $bootstrap = @"
`$ErrorActionPreference = 'Stop'
`$sourcePath = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('$sourcePathBase64'))
`$requestBytes = [Convert]::FromBase64String('$requestBase64')
if (`$requestBytes.Length -ne $ExpectedRequestByteCount -or `$requestBytes.Length -gt 1048576) { throw 'Verified in-memory request length changed across UAC.' }
`$requestSha256 = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData(`$requestBytes))
if (-not `$requestSha256.Equals('$ExpectedRequestSha256', [StringComparison]::Ordinal)) { throw 'Verified in-memory request SHA-256 changed across UAC.' }
`$sourceStream = [IO.FileStream]::new(`$sourcePath, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::None, 4096, [IO.FileOptions]::SequentialScan)
try {
    if (`$sourceStream.Length -ne $ExpectedSourceByteCount -or `$sourceStream.Length -gt 1048576) { throw 'Verified harness source length changed across UAC.' }
    `$sourceBytes = [byte[]]::new([int]`$sourceStream.Length)
    `$offset = 0
    while (`$offset -lt `$sourceBytes.Length) {
        `$read = `$sourceStream.Read(`$sourceBytes, `$offset, `$sourceBytes.Length - `$offset)
        if (`$read -le 0) { throw 'Verified harness source ended before its retained-handle length.' }
        `$offset += `$read
    }
    if (`$sourceStream.Position -ne `$sourceStream.Length) { throw 'Verified harness source length changed during acquisition.' }
}
finally { `$sourceStream.Dispose() }
`$observedSha256 = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData(`$sourceBytes))
if (-not `$observedSha256.Equals('$ExpectedSourceSha256', [StringComparison]::Ordinal)) { throw 'Verified harness source SHA-256 changed across UAC.' }
`$sourceText = [Text.UTF8Encoding]::new(`$false, `$true).GetString(`$sourceBytes)
`$tokens = `$null
`$parseErrors = `$null
`$ast = [Management.Automation.Language.Parser]::ParseInput(`$sourceText, [ref]`$tokens, [ref]`$parseErrors)
if (`$parseErrors.Count -ne 0) { throw 'Verified in-memory harness source did not parse.' }
`$verifiedHarness = `$ast.GetScriptBlock()
& `$verifiedHarness -Mode Elevated -RunId '$ValidatedRunId' -RequestBase64 '$requestBase64' -RequestSha256 `$requestSha256 -RequestByteCount `$requestBytes.Length -VerifiedSourcePath `$sourcePath -VerifiedSourceSha256 `$observedSha256 -VerifiedSourceByteCount $ExpectedSourceByteCount -ResultPipeName '$ValidatedResultPipeName'
throw 'Verified in-memory harness returned without terminating the elevated worker.'
"@
    return [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($bootstrap))
}

function Get-FileSha256 {
    param([Parameter(Mandatory)] [string] $Path)

    $stream = [IO.File]::Open($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    try {
        return [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream))
    }
    finally {
        $stream.Dispose()
    }
}

function Write-NewBytes {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [byte[]] $Bytes
    )

    $parent = Split-Path $Path -Parent
    if (-not [IO.Directory]::Exists($parent)) { throw "Create-once parent is absent: $parent" }
    $stream = [IO.FileStream]::new(
        $Path,
        [IO.FileMode]::CreateNew,
        [IO.FileAccess]::ReadWrite,
        [IO.FileShare]::None,
        4096,
        [IO.FileOptions]::WriteThrough
    )
    try {
        $stream.Write($Bytes, 0, $Bytes.Length)
        $stream.Flush($true)
        $stream.Position = 0
        $observed = [byte[]]::new($Bytes.Length)
        $offset = 0
        while ($offset -lt $observed.Length) {
            $count = $stream.Read($observed, $offset, $observed.Length - $offset)
            if ($count -le 0) { throw 'Same-handle create-once verification ended early.' }
            $offset += $count
        }
        if (-not $observed.AsSpan().SequenceEqual($Bytes)) {
            throw "Same-handle create-once verification failed."
        }
        $identity = Get-OpenHandleIdentity -Stream $stream
        if (
            $identity.linkCount -ne 1 -or
            $identity.byteCount -ne [uint64]$Bytes.Length -or
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
        ) { throw 'Same-handle create-once identity is not one exact regular file.' }
        return [ordered]@{
            path = [IO.Path]::GetFullPath($Path)
            sha256 = Get-BytesSha256 $observed
            byteCount = [int64]$observed.Length
            fileId = $identity.fileId
            linkCount = $identity.linkCount
            fileAttributes = $identity.fileAttributes
            identityKind = $identity.identityKind
            observation = 'SAME_HANDLE_CREATE_ONCE'
        }
    }
    finally {
        $stream.Dispose()
    }
}

function Write-NewProtectedBytes {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [byte[]] $Bytes
    )

    if (-not (Test-IsAdministrator)) {
        throw 'Protected create-once files require the already-elevated bounded worker.'
    }
    $fullPath = [IO.Path]::GetFullPath($Path)
    $parent = Split-Path $fullPath -Parent
    if (-not [IO.Directory]::Exists($parent)) {
        throw "Protected create-once parent is absent: $parent"
    }
    Initialize-NativeHandleIdentityType
    $handle = [Mrie.SealedEvidence.NativeFileIdentity]::CreateProtectedFile($fullPath)
    $stream = $null
    try {
        [Mrie.SealedEvidence.NativeFileIdentity]::SetProtectedFileSecurity(
            $handle,
            (Get-CurrentSid)
        )
        $stream = [IO.FileStream]::new(
            $handle,
            [IO.FileAccess]::ReadWrite,
            4096,
            $false
        )
        $stream.Write($Bytes, 0, $Bytes.Length)
        $stream.Flush($true)
        $stream.Position = 0
        $observed = [byte[]]::new($Bytes.Length)
        $offset = 0
        while ($offset -lt $observed.Length) {
            $count = $stream.Read($observed, $offset, $observed.Length - $offset)
            if ($count -le 0) { throw 'Protected same-handle verification ended early.' }
            $offset += $count
        }
        if (-not $observed.AsSpan().SequenceEqual($Bytes)) {
            throw 'Protected same-handle create-once bytes did not reconcile.'
        }
        $identity = Get-OpenHandleIdentity -Stream $stream
        if (
            $identity.linkCount -ne 1 -or
            $identity.byteCount -ne [uint64]$Bytes.Length -or
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
        ) { throw 'Protected same-handle identity is not one exact regular file.' }
        return [ordered]@{
            path = $fullPath
            sha256 = Get-BytesSha256 $observed
            byteCount = [int64]$observed.Length
            fileId = $identity.fileId
            linkCount = $identity.linkCount
            fileAttributes = $identity.fileAttributes
            identityKind = $identity.identityKind
            observation = 'SAME_HANDLE_PROTECTED_CREATE_ONCE'
        }
    }
    finally {
        if ($null -ne $stream) { $stream.Dispose() }
        else { $handle.Dispose() }
    }
}

function Write-NewCanonicalJson {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [object] $Value
    )

    $bytes = ConvertTo-CanonicalJsonBytes $Value
    return Write-NewBytes -Path $Path -Bytes $bytes
}

function Publish-Activation {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [byte[]] $CanonicalBytes
    )

    try {
        $created = Write-NewBytes -Path $Path -Bytes $CanonicalBytes
        if ($created.sha256 -ne (Get-BytesSha256 $CanonicalBytes)) {
            throw 'Create-once activation same-handle digest did not reconcile.'
        }
        return 'CREATED'
    }
    catch [IO.IOException] {
        try {
            $existing = [IO.File]::ReadAllBytes($Path)
        }
        catch {
            return 'LINEARIZATION_UNKNOWN'
        }
        if ($existing.AsSpan().SequenceEqual($CanonicalBytes)) { return 'EXACT_ALREADY_PRESENT' }
        return 'CONFLICT'
    }
    catch {
        if ([IO.File]::Exists($Path)) { return 'LINEARIZATION_UNKNOWN' }
        throw
    }
}

function Get-CanonicalResidue {
    param([string[]] $Flags = @('NONE'))

    $values = @($Flags | Select-Object -Unique)
    if ($values.Count -eq 0 -or ($values.Count -eq 1 -and $values[0] -eq 'NONE')) {
        return @('NONE')
    }
    if ('NONE' -in $values) { throw 'NONE cannot coexist with live residue.' }
    $invalid = @($values | Where-Object { $_ -notin $script:ResidueOrder })
    if ($invalid.Count -gt 0) { throw "Unknown residue flag: $($invalid[0])" }
    return @($script:ResidueOrder | Where-Object { $_ -in $values })
}

function New-StateRecord {
    param(
        [Parameter(Mandatory)] [string] $Lifecycle,
        [Parameter(Mandatory)] [string] $CrashState,
        [string[]] $Residue = @('NONE'),
        [Parameter(Mandatory)] [string] $Retention,
        [Parameter(Mandatory)] [string] $Eligibility,
        [Parameter(Mandatory)] [bool] $ActivationVerified,
        [Parameter(Mandatory)] [bool] $IdentityReconciled
    )

    $canonicalResidue = @(Get-CanonicalResidue $Residue)
    if ($Eligibility -eq 'ACTIVE_VERIFIED') {
        if (
            $Lifecycle -ne 'ACTIVE' -or
            $CrashState -notin @('NONE', 'RECOVERED_ACTIVE') -or
            $canonicalResidue.Count -ne 1 -or $canonicalResidue[0] -ne 'NONE' -or
            -not $ActivationVerified -or -not $IdentityReconciled -or
            $Retention -in @('REMOVED', 'QUARANTINED')
        ) {
            throw 'ACTIVE_VERIFIED state violates the ADR 0010 cross-axis invariant.'
        }
    }
    if (
        $CrashState -in @('LINEARIZATION_UNKNOWN', 'POST_L_REVALIDATION_REQUIRED') -and
        $Eligibility -eq 'ACTIVE_VERIFIED'
    ) {
        throw 'Ambiguous or unrevalidated publication cannot be active verified.'
    }
    return [ordered]@{
        lifecycle = $Lifecycle
        crashState = $CrashState
        runtimeResidue = $canonicalResidue
        artifactRetention = $Retention
        eligibility = $Eligibility
        activationVerified = $ActivationVerified
        identityReconciled = $IdentityReconciled
    }
}

function Get-RecoveryDecision {
    param(
        [Parameter(Mandatory)] [ValidateSet('VERIFIED_ABSENT', 'VERIFIED_IDENTICAL', 'UNAVAILABLE', 'CONFLICT')] [string] $ActivationObservation,
        [Parameter(Mandatory)] [bool] $CompleteRevalidation,
        [string[]] $Residue = @('NONE')
    )

    $canonicalResidue = @(Get-CanonicalResidue $Residue)
    $hasResidue = -not ($canonicalResidue.Count -eq 1 -and $canonicalResidue[0] -eq 'NONE')
    switch ($ActivationObservation) {
        'VERIFIED_ABSENT' {
            return New-StateRecord -Lifecycle 'SEALED_UNPUBLISHED' -CrashState 'PRE_L_ABORT' -Residue $canonicalResidue -Retention 'PASSIVE_PRESERVED' -Eligibility 'INELIGIBLE' -ActivationVerified:$false -IdentityReconciled:(-not $hasResidue)
        }
        'UNAVAILABLE' {
            return New-StateRecord -Lifecycle 'PUBLISHING' -CrashState 'LINEARIZATION_UNKNOWN' -Residue $canonicalResidue -Retention 'QUARANTINED' -Eligibility 'DATA_INSUFFICIENT' -ActivationVerified:$false -IdentityReconciled:$false
        }
        'CONFLICT' {
            return New-StateRecord -Lifecycle 'QUARANTINED' -CrashState 'RECOVERY_CONFLICT' -Residue $canonicalResidue -Retention 'QUARANTINED' -Eligibility 'DATA_INSUFFICIENT' -ActivationVerified:$false -IdentityReconciled:$false
        }
        'VERIFIED_IDENTICAL' {
            if ($CompleteRevalidation -and -not $hasResidue) {
                return New-StateRecord -Lifecycle 'ACTIVE' -CrashState 'RECOVERED_ACTIVE' -Residue @('NONE') -Retention 'PASSIVE_PRESERVED' -Eligibility 'ACTIVE_VERIFIED' -ActivationVerified:$true -IdentityReconciled:$true
            }
            return New-StateRecord -Lifecycle 'ACTIVE' -CrashState 'POST_L_REVALIDATION_REQUIRED' -Residue $canonicalResidue -Retention 'PASSIVE_PRESERVED' -Eligibility 'REVALIDATION_REQUIRED' -ActivationVerified:$true -IdentityReconciled:(-not $hasResidue)
        }
    }
}

function Get-ActivationObservation {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [byte[]] $ExpectedBytes
    )

    # This classifier is deliberately non-mutating. It never mounts, attaches,
    # detaches, deletes, repairs, promotes, or falls back to another path.
    if (-not [IO.File]::Exists($Path)) { return 'VERIFIED_ABSENT' }
    try {
        $observed = [IO.File]::ReadAllBytes($Path)
    }
    catch {
        return 'UNAVAILABLE'
    }
    if ($observed.AsSpan().SequenceEqual($ExpectedBytes)) { return 'VERIFIED_IDENTICAL' }
    try {
        $parsed = $script:Utf8NoBom.GetString($observed) | ConvertFrom-Json -ErrorAction Stop
        if ($parsed.schema -ne 'mrie.evidence_activation.v1') { return 'UNAVAILABLE' }
    }
    catch {
        return 'UNAVAILABLE'
    }
    return 'CONFLICT'
}

function Get-CurrentSid {
    return [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
}

function Test-IsAdministrator {
    $principal = [Security.Principal.WindowsPrincipal]::new(
        [Security.Principal.WindowsIdentity]::GetCurrent()
    )
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Invoke-Icacls {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string[]] $Arguments
    )

    $output = & (Get-SystemExecutablePath -Name 'icacls.exe') $Path @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "icacls failed for the exact synthetic target '$Path': $($output -join ' ')"
    }
    return @($output)
}

function ConvertTo-SidValue {
    param([Parameter(Mandatory)] [string] $Principal)

    if ($Principal.StartsWith('S-1-', [StringComparison]::OrdinalIgnoreCase)) {
        return ([Security.Principal.SecurityIdentifier]::new($Principal)).Value
    }
    return ([Security.Principal.NTAccount]::new($Principal)).Translate(
        [Security.Principal.SecurityIdentifier]
    ).Value
}

function Protect-SyntheticCustody {
    param([Parameter(Mandatory)] [string] $Path)

    if (-not (Test-IsAdministrator)) {
        throw 'Synthetic ACL protection requires the already-elevated bounded worker.'
    }
    $sid = Get-CurrentSid
    $systemSid = 'S-1-5-18'
    $administratorSid = 'S-1-5-32-544'
    $isDirectory = [IO.Directory]::Exists($Path)
    Invoke-Icacls -Path $Path -Arguments @('/setowner', "*$administratorSid") | Out-Null
    $systemGrant = if ($isDirectory) { "*$systemSid`:(OI)(CI)(F)" } else { "*$systemSid`:(F)" }
    $administratorGrant = if ($isDirectory) {
        "*$administratorSid`:(OI)(CI)(F)"
    }
    else { "*$administratorSid`:(F)" }
    $readerGrant = if ($isDirectory) { "*$sid`:(OI)(CI)(RX)" } else { "*$sid`:(R)" }
    Invoke-Icacls -Path $Path -Arguments @(
        '/inheritance:r',
        '/grant:r',
        $systemGrant,
        $administratorGrant,
        $readerGrant
    ) | Out-Null
    $aclText = (& (Get-SystemExecutablePath -Name 'icacls.exe') $Path 2>&1) -join "`n"
    if ($LASTEXITCODE -ne 0) { throw "Could not re-read custody ACL." }
    $acl = Get-Acl -LiteralPath $Path
    $ownerSid = ConvertTo-SidValue -Principal ([string]$acl.Owner)
    if ($ownerSid -ne $administratorSid -or -not $acl.AreAccessRulesProtected) {
        throw 'Synthetic ACL owner or protected-DACL state did not reconcile.'
    }
    $allowedTrustees = [Collections.Generic.HashSet[string]]::new(
        [StringComparer]::OrdinalIgnoreCase
    )
    foreach ($allowed in @($systemSid, $administratorSid, $sid)) {
        $allowedTrustees.Add($allowed) | Out-Null
    }
    $rightsByTrustee = @{}
    $readerRights = [Security.AccessControl.FileSystemRights]0
    foreach ($rule in $acl.GetAccessRules(
            $true,
            $true,
            [Security.Principal.SecurityIdentifier]
        )) {
        $ruleSid = [string]$rule.IdentityReference.Value
        if (
            $rule.IsInherited -or
            $rule.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or
            -not $allowedTrustees.Contains($ruleSid)
        ) { throw 'Synthetic ACL contains an inherited, denied, or unexpected trustee rule.' }
        if (-not $rightsByTrustee.ContainsKey($ruleSid)) {
            $rightsByTrustee[$ruleSid] = [Security.AccessControl.FileSystemRights]0
        }
        $rightsByTrustee[$ruleSid] = $rightsByTrustee[$ruleSid] -bor $rule.FileSystemRights
        if ($ruleSid.Equals($sid, [StringComparison]::OrdinalIgnoreCase)) {
            $readerRights = $readerRights -bor $rule.FileSystemRights
        }
    }
    $mutationMask = (
        [Security.AccessControl.FileSystemRights]::WriteData -bor
        [Security.AccessControl.FileSystemRights]::AppendData -bor
        [Security.AccessControl.FileSystemRights]::WriteExtendedAttributes -bor
        [Security.AccessControl.FileSystemRights]::WriteAttributes -bor
        [Security.AccessControl.FileSystemRights]::ChangePermissions -bor
        [Security.AccessControl.FileSystemRights]::TakeOwnership -bor
        [Security.AccessControl.FileSystemRights]::Delete -bor
        [Security.AccessControl.FileSystemRights]::DeleteSubdirectoriesAndFiles
    )
    foreach ($fullControlSid in @($systemSid, $administratorSid)) {
        if (
            -not $rightsByTrustee.ContainsKey($fullControlSid) -or
            ($rightsByTrustee[$fullControlSid] -band [Security.AccessControl.FileSystemRights]::FullControl) -ne [Security.AccessControl.FileSystemRights]::FullControl
        ) { throw 'Synthetic System or Administrators ACL lacks exact full control.' }
    }
    if (
        ($readerRights -band [Security.AccessControl.FileSystemRights]::ReadData) -eq 0 -or
        ($readerRights -band $mutationMask) -ne 0
    ) { throw 'Synthetic Reader ACL is missing read access or retains mutation authority.' }
    return [ordered]@{
        owner = $acl.Owner
        ownerSid = $ownerSid
        daclSha256 = Get-BytesSha256 ($script:Utf8NoBom.GetBytes($aclText))
        daclSddlSha256 = Get-BytesSha256 ($script:Utf8NoBom.GetBytes([string]$acl.Sddl))
        daclProtected = $true
        readerPrincipal = $sid
        readerMutationDenied = $true
        roleSeparation = 'SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION'
    }
}

function New-SyntheticDirectory {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Parent
    )

    Assert-ContainedPath -Path $Path -Parent $Parent | Out-Null
    if ([IO.File]::Exists($Path) -or [IO.Directory]::Exists($Path)) {
        throw "Synthetic create-once directory already exists: $Path"
    }
    [IO.Directory]::CreateDirectory($Path) | Out-Null
    Assert-NoExistingReparseComponent -Path $Path
}

function New-ProtectedSyntheticDirectory {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Parent,
        [Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $ParentGuard
    )

    if (-not (Test-IsAdministrator)) {
        throw 'Protected synthetic directory creation requires the elevated worker.'
    }
    $fullPath = Assert-ContainedPath -Path $Path -Parent $Parent
    $parentFull = [IO.Path]::GetFullPath($Parent).TrimEnd('\')
    if (-not ([IO.Path]::GetDirectoryName($fullPath)).Equals(
            $parentFull,
            [StringComparison]::OrdinalIgnoreCase
        )) { throw 'Protected synthetic directory must be one direct child of its bound parent.' }
    if (-not ([IO.Path]::GetFullPath([string]$ParentGuard.path)).Equals(
            $parentFull,
            [StringComparison]::OrdinalIgnoreCase
        )) { throw 'Protected directory parent path does not match its retained handle.' }
    $parentIdentity = Get-NativeHandleIdentity -Handle $ParentGuard.handle
    if (
        $parentIdentity.fileId -ne [string]$ParentGuard.fileId -or
        ($parentIdentity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
    ) { throw 'Protected directory parent retained identity is invalid.' }
    $leafName = [IO.Path]::GetFileName($fullPath)
    Initialize-NativeHandleIdentityType
    $creationParent = Open-RetainedDirectoryGuard -Path $parentFull -ExpectedFileId $parentIdentity.fileId -AllowWriteSharing -AllowChildCreation
    try {
        $handle = [Mrie.SealedEvidence.NativeFileIdentity]::CreateProtectedDirectoryRelative(
            $creationParent.handle,
            $leafName,
            (Get-CurrentSid)
        )
    }
    finally {
        Close-RetainedDirectoryGuards -Guards @($creationParent)
    }
    try {
        $identity = Get-NativeHandleIdentity -Handle $handle
        if (
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::Directory) -eq 0 -or
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0 -or
            $identity.linkCount -ne 1
        ) { throw 'Native protected creation returned an invalid directory handle.' }
        $sddl = [Mrie.SealedEvidence.NativeFileIdentity]::ValidateProtectedDirectorySecurity(
            $handle,
            (Get-CurrentSid)
        )
        $pathEvidence = Open-RetainedDirectoryGuard -Path $fullPath -ExpectedFileId $identity.fileId
        Close-RetainedDirectoryGuards -Guards @($pathEvidence)
        $guard = [ordered]@{
            path = $fullPath
            handle = $handle
            fileId = $identity.fileId
            linkCount = $identity.linkCount
            fileAttributes = $identity.fileAttributes
            identityKind = $identity.identityKind
            shareMode = 'SHARE_READ_ONLY_IDENTITY_OBSERVATION_ONLY'
            openMode = 'HANDLE_RELATIVE_CREATE_OPEN_REPARSE_POINT'
        }
        return [ordered]@{
            path = $fullPath
            creationMode = 'NTCREATEFILE_PARENT_HANDLE_RELATIVE_ATOMIC_PROTECTED_SD'
            protection = [ordered]@{
                ownerSid = 'S-1-5-32-544'
                daclSddlSha256 = Get-BytesSha256 ($script:Utf8NoBom.GetBytes($sddl))
                daclProtected = $true
                readerPrincipal = Get-CurrentSid
                readerMutationDenied = $true
                validatedBy = 'GET_KERNEL_OBJECT_SECURITY_RETAINED_HANDLE'
                roleSeparation = 'SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION'
            }
            guard = $guard
        }
    }
    catch {
        $handle.Dispose()
        throw
    }
}

function Invoke-DiskPartScript {
    param(
        [Parameter(Mandatory)] [string] $ScriptPath,
        [Parameter(Mandatory)] [string[]] $Lines,
        [Parameter(Mandatory)] [string[]] $RequiredSuccessText
    )

    $bytes = $script:Utf8NoBom.GetBytes(($Lines -join "`r`n") + "`r`n")
    $written = Write-NewProtectedBytes -Path $ScriptPath -Bytes $bytes
    $scriptAcl = Protect-SyntheticCustody -Path $ScriptPath
    $evidence = Open-ExactFileEvidence -Path $ScriptPath -ExpectedSha256 $written.sha256 -ExpectedByteCount $written.byteCount -ExpectedFileId $written.fileId -ShareRead
    try {
        if ($evidence.linkCount -ne 1) {
            throw 'DiskPart command file must retain exactly one hard-link name.'
        }
        $output = & (Get-SystemExecutablePath -Name 'diskpart.exe') /s $evidence.path 2>&1
        $exitCode = $LASTEXITCODE
        $afterIdentity = Get-OpenHandleIdentity -Stream $evidence.stream
        $evidence.stream.Position = 0
        $afterSha256 = [Convert]::ToHexString(
            [Security.Cryptography.SHA256]::HashData($evidence.stream)
        )
        if (
            $afterIdentity.fileId -ne $evidence.fileId -or
            $afterIdentity.linkCount -ne 1 -or
            $afterIdentity.byteCount -ne [uint64]$evidence.byteCount -or
            $afterSha256 -ne $evidence.sha256
        ) { throw 'Retained DiskPart command evidence changed during child execution.' }
        $joined = $output -join "`n"
        if ($exitCode -ne 0) { throw "DiskPart failed: $joined" }
        foreach ($required in $RequiredSuccessText) {
            if (-not $joined.Contains($required, [StringComparison]::OrdinalIgnoreCase)) {
                throw "DiskPart omitted required success evidence '$required': $joined"
            }
        }
        return [ordered]@{
            output = $joined
            commandFile = [ordered]@{
                path = [IO.Path]::GetRelativePath((Get-ProjectRoot), $evidence.path).Replace('\', '/')
                sha256 = $evidence.sha256
                byteCount = $evidence.byteCount
                fileId = $evidence.fileId
                linkCount = $evidence.linkCount
                identityKind = $evidence.identityKind
                retainedThroughExit = $true
                acl = $scriptAcl
            }
        }
    }
    finally {
        Close-ExactFileEvidence -Evidence $evidence
    }
}

function Get-DataPartition {
    param([Parameter(Mandatory)] [string] $ImagePath)

    $image = Get-DiskImage -ImagePath $ImagePath -ErrorAction Stop
    if (-not $image.Attached) { throw "Synthetic image is not attached." }
    $disk = $image | Get-Disk -ErrorAction Stop
    $partitions = @($disk | Get-Partition -ErrorAction Stop | Where-Object { $_.Type -ne 'Reserved' })
    if ($partitions.Count -ne 1) { throw "Synthetic image must expose exactly one data partition." }
    return [ordered]@{ Image = $image; Disk = $disk; Partition = $partitions[0] }
}

function Get-FileIdentityDiagnostic {
    param([Parameter(Mandatory)] [string] $Path)

    $item = Get-Item -LiteralPath $Path -Force
    $output = & (Get-SystemExecutablePath -Name 'fsutil.exe') file queryfileid $Path 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Could not query file identity: $Path" }
    $text = $output -join ' '
    $match = [regex]::Match($text, '0x[0-9a-fA-F]+')
    if (-not $match.Success) { throw "File identity output was not recognized: $text" }
    return [ordered]@{
        fileId = $match.Value.ToUpperInvariant()
        byteCount = if ($item.PSIsContainer) { [int64]0 } else { [int64]$item.Length }
        sha256 = if ($item.PSIsContainer) { $null } else { Get-FileSha256 $Path }
    }
}

function Get-ProtectedHostLeafEvidence {
    param([Parameter(Mandatory)] [string] $Path)

    $item = Get-Item -LiteralPath $Path -Force
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw 'Protected host evidence is not one regular non-reparse file.'
    }
    $links = @(& (Get-SystemExecutablePath -Name 'fsutil.exe') hardlink list $Path 2>&1)
    if ($LASTEXITCODE -ne 0 -or $links.Count -ne 1) {
        throw 'Protected host evidence must have exactly one hard-link name.'
    }
    $streams = @(Get-Item -LiteralPath $Path -Stream * -ErrorAction Stop)
    $named = @($streams | Where-Object { $_.Stream -notin @(':$DATA', '::$DATA') })
    if ($named.Count -ne 0) { throw 'Protected host evidence contains a named stream.' }
    $identity = Get-FileIdentityDiagnostic -Path $Path
    return [ordered]@{
        path = [IO.Path]::GetFullPath($Path)
        sha256 = $identity.sha256
        byteCount = $identity.byteCount
        fileId = $identity.fileId
        identityKind = 'FSUTIL_DIAGNOSTIC'
        linkCount = 1
        noNamedStreams = $true
        reparse = $false
    }
}

function Get-InnerFileRecord {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $MountRoot,
        [Parameter(Mandatory)] [string] $LogicalKind
    )

    $relative = [IO.Path]::GetRelativePath($MountRoot, $Path).Replace('\', '/')
    if (
        [IO.Path]::IsPathRooted($relative) -or $relative.Contains(':') -or
        $relative.Split('/') -contains '..' -or $relative.Split('/') -contains '.'
    ) {
        throw "Inner evidence path is not canonical."
    }
    # The validated mount root is intentionally a volume-mount reparse point,
    # so the generic host-path opener cannot be used here.  The caller proves
    # the exact native volume target and rejects every inner reparse before
    # this same-handle file observation.
    $stream = [IO.FileStream]::new(
        [IO.Path]::GetFullPath($Path),
        [IO.FileMode]::Open,
        [IO.FileAccess]::Read,
        [IO.FileShare]::Read,
        4096,
        [IO.FileOptions]::SequentialScan
    )
    try {
        $identity = Get-OpenHandleIdentity -Stream $stream
        if (
            $identity.linkCount -ne 1 -or
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::Directory) -ne 0 -or
            ($identity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
        ) {
            throw "Inner evidence file must have exactly one hard-link name: $Path"
        }
        $length = [int64]$stream.Length
        if ($length -lt 0 -or $length -gt 16777216 -or $identity.byteCount -ne [uint64]$length) {
            throw 'Inner evidence file length is invalid or changed.'
        }
        $bytes = [byte[]]::new([int]$length)
        $offset = 0
        while ($offset -lt $bytes.Length) {
            $count = $stream.Read($bytes, $offset, $bytes.Length - $offset)
            if ($count -le 0) { throw 'Inner evidence file ended before its retained length.' }
            $offset += $count
        }
        if ($stream.Length -ne $length) { throw 'Inner evidence file changed during observation.' }
        $streams = @(Get-Item -LiteralPath $Path -Stream * -ErrorAction Stop)
        $named = @($streams | Where-Object { $_.Stream -notin @(':$DATA', '::$DATA') })
        if ($named.Count -ne 0) { throw "Inner evidence file contains a named stream: $Path" }
        return [ordered]@{
            relativePath = $relative
            logicalKind = $LogicalKind
            byteCount = $length
            sha256 = Get-BytesSha256 $bytes
            fileId = $identity.fileId
            linkCount = $identity.linkCount
            identityKind = $identity.identityKind
        }
    }
    finally {
        $stream.Dispose()
    }
}

function ConvertTo-InnerWriteRecord {
    param(
        [Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $WriteEvidence,
        [Parameter(Mandatory)] [string] $MountRoot,
        [Parameter(Mandatory)] [string] $LogicalKind
    )

    $relative = [IO.Path]::GetRelativePath($MountRoot, [string]$WriteEvidence.path).Replace('\', '/')
    if (
        [IO.Path]::IsPathRooted($relative) -or $relative.Contains(':') -or
        $relative.Split('/') -contains '..' -or $relative.Split('/') -contains '.' -or
        $WriteEvidence.linkCount -ne 1
    ) { throw 'Same-handle inner write record is not canonical.' }
    return [ordered]@{
        relativePath = $relative
        logicalKind = $LogicalKind
        byteCount = [int64]$WriteEvidence.byteCount
        sha256 = [string]$WriteEvidence.sha256
        fileId = [string]$WriteEvidence.fileId
        linkCount = 1
        identityKind = [string]$WriteEvidence.identityKind
    }
}

function Get-InventoryRootSha256 {
    param([Parameter(Mandatory)] [object[]] $Members)

    $bytes = ConvertTo-CanonicalJsonBytes @($Members)
    return Get-BytesSha256 $bytes
}

function Assert-ExactInnerGraph {
    param(
        [Parameter(Mandatory)] [string] $MountRoot,
        [Parameter(Mandatory)] [object[]] $ExpectedMembers,
        [Parameter(Mandatory)] [string] $GenerationManifestPath,
        [Parameter(Mandatory)] [object] $ExpectedManifest
    )

    $allEntries = @(Get-ChildItem -LiteralPath $MountRoot -Force -Recurse)
    if (@($allEntries | Where-Object { ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 }).Count -ne 0) {
        throw 'Synthetic inner graph contains an unexpected reparse point.'
    }
    $files = @($allEntries | Where-Object { -not $_.PSIsContainer })
    $directories = @($allEntries | Where-Object { $_.PSIsContainer })
    foreach ($directoryPath in @($MountRoot) + @($directories.FullName)) {
        $directoryStreams = @(
            Get-Item -LiteralPath $directoryPath -Stream * -ErrorAction Stop
        )
        $namedDirectoryStreams = @(
            $directoryStreams | Where-Object { $_.Stream -notin @(':$DATA', '::$DATA') }
        )
        if ($namedDirectoryStreams.Count -ne 0) {
            throw "Synthetic inner directory contains a named stream: $directoryPath"
        }
    }
    $expectedFilePaths = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($expected in $ExpectedMembers) {
        if (-not $expectedFilePaths.Add([string]$expected.relativePath)) {
            throw 'Synthetic inner graph contains a duplicate expected member.'
        }
    }
    $manifestRelativePath = [IO.Path]::GetRelativePath($MountRoot, $GenerationManifestPath).Replace('\', '/')
    if ($manifestRelativePath -ne 'generation-manifest.json' -or -not $expectedFilePaths.Add($manifestRelativePath)) {
        throw 'Generation manifest path is not the exact canonical root member.'
    }
    $actualFilePaths = @($files | ForEach-Object {
            [IO.Path]::GetRelativePath($MountRoot, $_.FullName).Replace('\', '/')
        })
    if (
        $actualFilePaths.Count -ne $expectedFilePaths.Count -or
        @($actualFilePaths | Where-Object { -not $expectedFilePaths.Contains($_) }).Count -ne 0
    ) {
        throw 'Synthetic inner graph contains an unlisted or missing file.'
    }

    $expectedDirectories = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($relativePath in $expectedFilePaths) {
        $parts = @($relativePath.Split('/'))
        for ($index = 1; $index -lt $parts.Count; $index++) {
            $expectedDirectories.Add(($parts[0..($index - 1)] -join '/')) | Out-Null
        }
    }
    $actualDirectories = @($directories | ForEach-Object {
            [IO.Path]::GetRelativePath($MountRoot, $_.FullName).Replace('\', '/')
        })
    if (
        $actualDirectories.Count -ne $expectedDirectories.Count -or
        @($actualDirectories | Where-Object { -not $expectedDirectories.Contains($_) }).Count -ne 0
    ) {
        throw 'Synthetic inner graph contains an unexpected or missing directory, including an empty directory.'
    }

    $records = [Collections.Generic.List[object]]::new()
    foreach ($expected in $ExpectedMembers) {
        $path = Join-Path $MountRoot ([string]$expected.relativePath).Replace('/', '\')
        $record = Get-InnerFileRecord -Path $path -MountRoot $MountRoot -LogicalKind ([string]$expected.logicalKind)
        if (
            $record.sha256 -ne $expected.sha256 -or
            $record.byteCount -ne $expected.byteCount -or
            $record.fileId -ne $expected.fileId
        ) { throw "Synthetic inner member drifted: $($expected.relativePath)" }
        $records.Add($record)
    }
    $ordered = @($records | Sort-Object relativePath)
    $manifestRecord = Get-InnerFileRecord -Path $GenerationManifestPath -MountRoot $MountRoot -LogicalKind 'GENERATION_MANIFEST'
    if (
        $manifestRecord.sha256 -ne [string]$ExpectedManifest.sha256 -or
        $manifestRecord.byteCount -ne [int64]$ExpectedManifest.byteCount -or
        $manifestRecord.fileId -ne [string]$ExpectedManifest.fileId
    ) { throw 'Generation manifest identity or content drifted.' }
    return [ordered]@{
        members = $ordered
        generationManifest = $manifestRecord
        inventoryRootSha256 = Get-InventoryRootSha256 $ordered
        fileCount = $ordered.Count + 1
        totalBytes = [int64](($ordered | Measure-Object -Property byteCount -Sum).Sum) + [int64]$manifestRecord.byteCount
        generationManifestSha256 = $manifestRecord.sha256
        directoryCount = $actualDirectories.Count
        unexpectedDirectoryCount = 0
        allFileLinksOne = $true
        noReparses = $true
        noNamedStreams = $true
    }
}

function Remove-ExactLeafFile {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $ExpectedSha256,
        [Parameter(Mandatory)] [int64] $ExpectedByteCount,
        [Parameter(Mandatory)] [string] $ExpectedFileId
    )

    $identity = Get-FileIdentityDiagnostic -Path $Path
    if (
        $identity.sha256 -ne $ExpectedSha256 -or
        $identity.byteCount -ne $ExpectedByteCount -or
        $identity.fileId -ne $ExpectedFileId
    ) { throw "Identity-bound deletion refused drifted target: $Path" }
    [IO.File]::Delete($Path)
    if ([IO.File]::Exists($Path)) { throw "Exact leaf deletion did not complete: $Path" }
}

function Remove-ExactBoundLeafFile {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $ExpectedSha256,
        [Parameter(Mandatory)] [int64] $ExpectedByteCount,
        [Parameter(Mandatory)] [string] $ExpectedFileId
    )

    $evidence = Open-ExactFileEvidence -Path $Path -ExpectedSha256 $ExpectedSha256 -ExpectedByteCount $ExpectedByteCount -ExpectedFileId $ExpectedFileId
    try {
        if ($evidence.linkCount -ne 1) { throw "Identity-bound deletion refused a linked target: $Path" }
    }
    finally {
        Close-ExactFileEvidence -Evidence $evidence
    }
    [IO.File]::Delete($Path)
    if ([IO.File]::Exists($Path)) { throw "Exact bound leaf deletion did not complete: $Path" }
}

function Remove-ExactEmptyDirectory {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Parent,
        [Parameter(Mandatory)] [string] $ExpectedFileId
    )

    Assert-ContainedPath -Path $Path -Parent $Parent | Out-Null
    $item = Get-Item -LiteralPath $Path -Force
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw "Exact directory removal refused a reparse target: $Path"
    }
    $identity = Get-FileIdentityDiagnostic -Path $Path
    if ($identity.fileId -ne $ExpectedFileId) {
        throw "Exact directory removal refused identity drift: $Path"
    }
    if (@([IO.Directory]::EnumerateFileSystemEntries($Path)).Count -ne 0) {
        throw "Exact directory removal refused a nonempty target: $Path"
    }
    [IO.Directory]::Delete($Path, $false)
}

function Get-SyntheticResidueInventory {
    param(
        [Parameter(Mandatory)] [string] $RunRoot,
        [Parameter(Mandatory)] [string] $AuthorizedParent
    )

    $validatedRunRoot = Assert-ContainedPath -Path $RunRoot -Parent $AuthorizedParent
    try {
        Assert-NoExistingReparseComponent -Path $validatedRunRoot
    }
    catch {
        return @([ordered]@{
            relativePath = '.'
            kind = 'DIRECTORY'
            reparse = $null
            fileId = $null
            sha256 = $null
            identityVerified = $false
            identityStatus = 'IDENTITY_UNVERIFIED'
            reason = 'RUN_ROOT_OR_ANCESTOR_REPARSE_OR_IDENTITY_AMBIGUITY'
        })
    }
    if (-not [IO.Directory]::Exists($validatedRunRoot)) { return @() }

    # Failure cleanup must never turn into a broad or path-following read.  The
    # prototype does not implement retained-handle directory enumeration, so a
    # remaining run root is represented as an operator-visible unverified
    # residue and its children are deliberately not listed or hashed.
    return @([ordered]@{
        relativePath = '.'
        kind = 'DIRECTORY'
        reparse = $false
        fileId = $null
        sha256 = $null
        identityVerified = $false
        identityStatus = 'IDENTITY_UNVERIFIED'
        reason = 'PASSIVE_CHILD_ENUMERATION_REQUIRES_RETAINED_HANDLE_PROOF'
    })
}

function Invoke-SelfTest {
    $exact = @(Get-CanonicalResidue @('LIVE_CHILD', 'ATTACHED_IMAGE', 'LIVE_CHILD'))
    if (($exact -join ',') -ne 'ATTACHED_IMAGE,LIVE_CHILD') {
        throw 'Residue canonicalization self-test failed.'
    }
    $none = Get-RecoveryDecision -ActivationObservation VERIFIED_ABSENT -CompleteRevalidation:$false
    $unknown = Get-RecoveryDecision -ActivationObservation UNAVAILABLE -CompleteRevalidation:$false -Residue @('IDENTITY_UNVERIFIED')
    $post = Get-RecoveryDecision -ActivationObservation VERIFIED_IDENTICAL -CompleteRevalidation:$false
    $active1 = Get-RecoveryDecision -ActivationObservation VERIFIED_IDENTICAL -CompleteRevalidation:$true
    $active2 = Get-RecoveryDecision -ActivationObservation VERIFIED_IDENTICAL -CompleteRevalidation:$true
    $conflict = Get-RecoveryDecision -ActivationObservation CONFLICT -CompleteRevalidation:$false
    if (
        $none.crashState -ne 'PRE_L_ABORT' -or
        $unknown.crashState -ne 'LINEARIZATION_UNKNOWN' -or
        $post.crashState -ne 'POST_L_REVALIDATION_REQUIRED' -or
        $active1.eligibility -ne 'ACTIVE_VERIFIED' -or
        $conflict.crashState -ne 'RECOVERY_CONFLICT' -or
        (ConvertTo-Json $active1 -Compress) -ne (ConvertTo-Json $active2 -Compress)
    ) {
        throw 'Recovery state self-test failed.'
    }
    try {
        New-StateRecord -Lifecycle ACTIVE -CrashState NONE -Residue @('ATTACHED_IMAGE') -Retention PASSIVE_PRESERVED -Eligibility ACTIVE_VERIFIED -ActivationVerified:$true -IdentityReconciled:$true | Out-Null
        throw 'Invalid active state self-test did not fail closed.'
    }
    catch {
        if ($_.Exception.Message -eq 'Invalid active state self-test did not fail closed.') { throw }
    }
    return [ordered]@{
        schema = 'mrie.sealed-evidence-host-self-test.v1'
        status = 'PASS'
        syntheticOnly = $true
        historicalRawAccess = $false
        networkAccess = $false
        checkpointCandidate = $false
        startupMutationCount = 0
        idempotentRecovery = $true
        modeRunAuthority = Get-ModeRunAuthorityPreflight
        exactAxes = @('lifecycle', 'crashState', 'runtimeResidue', 'artifactRetention', 'eligibility')
    }
}

function Assert-ControllerAnchorDirectories {
    param([Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Paths)

    foreach ($anchor in @(
        (Join-Path (Get-ProjectRoot) 'data'),
        (Join-Path (Get-ProjectRoot) 'data\quarantine'),
        (Join-Path (Get-ProjectRoot) 'reports'),
        (Join-Path (Get-ProjectRoot) 'reports\prototypes')
    )) {
        if (-not [IO.Directory]::Exists($anchor)) {
            throw "Required project-local synthetic parent is absent: $anchor"
        }
        Assert-NoExistingReparseComponent -Path $anchor
    }
    foreach ($createOncePath in @($Paths.RunRoot, $Paths.ReportRoot)) {
        if ([IO.File]::Exists($createOncePath) -or [IO.Directory]::Exists($createOncePath)) {
            throw "Synthetic create-once run namespace already exists: $createOncePath"
        }
    }
}

function Get-ModeRunAuthorityPreflight {
    return [ordered]@{
        schema = 'mrie.sealed-evidence-host-authority-preflight.v1'
        status = 'BLOCKED'
        modeRunEligible = $false
        hostContainment = 'NOT_PROVEN'
        recoveryProof = 'NOT_PROVEN'
        reason = 'READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS'
        facts = @(
            'Windows directory share flags did not exclude a same-account mutation handle.',
            'Windows directory share flags did not prevent same-account namespace rename.',
            'Atomic protected child creation cannot revoke parent DELETE_CHILD or rename authority.',
            'DiskPart and the VHD/mount stack re-resolve pathnames outside retained object handles.'
        )
        requiredFutureAuthority = @(
            'A protected Custodian-owned namespace root established before Reader access.',
            'Control of every relevant parent ACL and absence of surviving Reader mutation handles.',
            'Proof that every privileged pathname consumer remains within that immutable namespace.'
        )
        historicalRawAccess = $false
        networkAccess = $false
        checkpointCandidate = $false
    }
}

function Invoke-Controller {
    $authorityPreflight = Get-ModeRunAuthorityPreflight
    if (-not $authorityPreflight.modeRunEligible) {
        throw "Mode Run is fail-closed: $($authorityPreflight.reason)."
    }
    if ([string]::IsNullOrWhiteSpace($RunId)) {
        $generated = 'sealed-synthetic-{0}-{1}' -f (
            [DateTimeOffset]::UtcNow.ToString('yyyyMMddTHHmmssZ').ToLowerInvariant()
        ), ([Guid]::NewGuid().ToString('N').Substring(0, 8))
        Set-Variable -Name RunId -Value $generated -Scope Script
    }
    $paths = Get-RunPaths -ValidatedRunId $RunId
    Assert-ControllerAnchorDirectories -Paths $paths
    $controllerDirectoryGuards = [Collections.Generic.List[object]]::new()
    $server = $null
    $process = $null
    try {
    $boundDirectories = [ordered]@{}
    foreach ($directory in @(Get-GuardedDirectoryPaths -Paths $paths)) {
        $guard = Open-RetainedDirectoryGuard -Path $directory
        $relative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $directory).Replace('\', '/')
        $boundDirectories[$relative] = $guard.fileId
        $controllerDirectoryGuards.Add($guard)
    }
    $sourceEvidence = Open-ExactFileEvidence -Path $script:HarnessSourcePath -MaximumByteCount 1048576
    try {
        $sourceIdentity = [ordered]@{
            path = $sourceEvidence.path
            sha256 = $sourceEvidence.sha256
            byteCount = $sourceEvidence.byteCount
            fileId = $sourceEvidence.fileId
        }
    }
    finally {
        Close-ExactFileEvidence -Evidence $sourceEvidence
    }
    $trustedPowerShell = Get-TrustedPowerShellExecutable
    $request = [ordered]@{
        schema = 'mrie.sealed-evidence-host-run-request.v1'
        runId = $RunId
        requestedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
        scriptPath = $sourceIdentity.path
        scriptSha256 = $sourceIdentity.sha256
        scriptByteCount = $sourceIdentity.byteCount
        powerShellHost = $trustedPowerShell
        imageSizeMiB = 128
        boundDirectories = $boundDirectories
        scope = [ordered]@{
            evidenceClass = 'SYNTHETIC_TEST'
            historicalRawAccess = $false
            networkAccess = $false
            checkpointCandidate = $false
            reboot = $false
        }
    }
    $requestBytes = ConvertTo-CanonicalJsonBytes $request
    $requestIdentity = [ordered]@{
        sha256 = Get-BytesSha256 $requestBytes
        byteCount = [int64]$requestBytes.Length
        identityKind = 'IN_MEMORY_CANONICAL_JSON_BOUND_BY_ELEVATION_BOOTSTRAP'
    }

    $pipeName = 'mrie-sealed-result-' + [Convert]::ToHexString(
        [Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
    ).ToLowerInvariant()
    $server = [IO.Pipes.NamedPipeServerStream]::new(
        $pipeName,
        [IO.Pipes.PipeDirection]::InOut,
        1,
        [IO.Pipes.PipeTransmissionMode]::Byte,
        [IO.Pipes.PipeOptions]::Asynchronous,
        65536,
        65536
    )
    try {
        $encodedBootstrap = New-VerifiedElevationBootstrap -SourcePath $sourceIdentity.path -ExpectedSourceSha256 $sourceIdentity.sha256 -ExpectedSourceByteCount $sourceIdentity.byteCount -ValidatedRunId $RunId -RequestBytes $requestBytes -ExpectedRequestSha256 $requestIdentity.sha256 -ExpectedRequestByteCount $requestIdentity.byteCount -ValidatedResultPipeName $pipeName
        $process = Start-Process -FilePath $trustedPowerShell.path -ArgumentList @(
            '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', $encodedBootstrap
        ) -WorkingDirectory (Get-ProjectRoot) -Verb RunAs -WindowStyle Hidden -PassThru
        $expectedWorkerStart = $process.StartTime

        $finalJson = Receive-FinalResultFromWorker -Server $server -Process $process -ExpectedStartTime $expectedWorkerStart -ExpectedPath $paths.FinalResult -ExpectedRunId $RunId
        if (-not $process.WaitForExit(30000)) {
            throw 'Elevated worker did not terminate after exact-result acknowledgement.'
        }
        $exitCode = $process.ExitCode
        if ($exitCode -notin @(2, 3)) {
            throw "Elevated synthetic worker failed with exit code $exitCode."
        }
        $finalStatus = $finalJson | ConvertFrom-Json -Depth 64 -ErrorAction Stop
        if (
            ($exitCode -eq 2 -and $finalStatus.status -ne 'FAIL') -or
            ($exitCode -eq 3 -and $finalStatus.status -ne 'PARTIAL')
        ) { throw 'Worker exit code and authenticated final-result status disagree.' }
        return [ordered]@{ json = $finalJson; exitCode = $exitCode }
    }
    finally {
        $server.Dispose()
        if ($null -ne $process) { $process.Dispose() }
    }
    }
    finally {
        Close-RetainedDirectoryGuards -Guards @($controllerDirectoryGuards)
    }
}

function Invoke-ElevatedWorker {
    param(
        [Parameter(Mandatory)] [Collections.Specialized.OrderedDictionary] $Paths,
        [Parameter(Mandatory)] [byte[]] $ExactRequestBytes,
        [Parameter(Mandatory)] [string] $ExpectedRequestSha256,
        [Parameter(Mandatory)] [int64] $ExpectedRequestByteCount,
        [Parameter(Mandatory)] [string] $ExpectedResultPipeName
    )

    if (-not (Test-IsAdministrator)) { throw 'Elevated mode requires an administrator token.' }
    $authorityPreflight = Get-ModeRunAuthorityPreflight
    if (-not $authorityPreflight.modeRunEligible) {
        throw "Elevated Mode Run is fail-closed: $($authorityPreflight.reason)."
    }
    $started = [DateTimeOffset]::UtcNow
    $checks = [Collections.Generic.List[object]]::new()
    $cleanup = [ordered]@{
        attempted = $false
        artifactDeletionAttempted = $false
        passiveSyntheticArtifactPreservation = 'NOT_PROVEN'
        requestedRunRootPathObserved = $false
        childJoined = $true
        mountRemoved = $false
        imageDetached = $false
        exactFilesRemoved = 0
        exactDirectoriesRemoved = 0
        runRootRemoved = $false
        passiveInventory = @()
        residual = [Collections.Generic.List[string]]::new()
    }
    $failure = $null
    $finalImage = $null
    $buildImage = Join-Path $Paths.Builder 'generation.vhdx'
    $buildMountPath = $Paths.BuildMount.TrimEnd('\') + '\'
    $readMountPath = $Paths.ReadOnlyMount.TrimEnd('\') + '\'
    $knownFiles = [Collections.Generic.List[object]]::new()
    $activationFiles = [Collections.Generic.List[string]]::new()
    $directoryGuards = [Collections.Generic.List[object]]::new()
    $directoryIdentities = @{}
    $imageIdentity = $null
    $buildImageIdentity = $null
    $buildStorageIdentity = $null
    $readStorageIdentity = $null
    $imageDigest = $null
    $generationId = "generation-$RunId"
    $facts = [ordered]@{}

    function Add-WorkerCheck {
        param(
            [Parameter(Mandatory)] [string] $Id,
            [Parameter(Mandatory)] [ValidateSet('PASS', 'FAIL', 'BLOCKED', 'NOT_PROVEN', 'NOT_EXECUTED', 'INFO')] [string] $Status,
            [Parameter(Mandatory)] [string] $Summary,
            [object] $Evidence = $null
        )
        $checks.Add([ordered]@{ id = $Id; status = $Status; summary = $Summary; evidence = $Evidence })
    }

    function Register-KnownFile {
        param([Parameter(Mandatory)] [string] $Path)
        $identity = Get-FileIdentityDiagnostic -Path $Path
        $knownFiles.Add([ordered]@{
            path = $Path
            sha256 = $identity.sha256
            byteCount = $identity.byteCount
            fileId = $identity.fileId
            identityKind = 'FSUTIL_DIAGNOSTIC'
        })
        return $identity
    }

    try {
        if (
            $ExactRequestBytes.Length -ne $ExpectedRequestByteCount -or
            $ExactRequestBytes.Length -gt 1048576 -or
            (Get-BytesSha256 $ExactRequestBytes) -ne $ExpectedRequestSha256
        ) { throw 'Elevated in-memory request identity is invalid.' }
        $requestText = $script:StrictUtf8NoBom.GetString($ExactRequestBytes)
        if ($requestText.Length -eq 0 -or $requestText[0] -eq [char]0xFEFF) {
            throw 'Elevated in-memory request must be nonempty UTF-8 without a BOM.'
        }
        $request = $requestText | ConvertFrom-Json -Depth 64 -ErrorAction Stop
        $canonicalRequestBytes = ConvertTo-CanonicalJsonBytes $request
        if (-not $canonicalRequestBytes.AsSpan().SequenceEqual($ExactRequestBytes)) {
            throw 'Elevated request is not the exact canonical JSON encoding.'
        }
        $requestIdentity = [ordered]@{
            sha256 = $ExpectedRequestSha256
            byteCount = $ExpectedRequestByteCount
            identityKind = 'IN_MEMORY_CANONICAL_JSON_BOUND_BY_ELEVATION_BOOTSTRAP'
        }
        if (
            $request.schema -ne 'mrie.sealed-evidence-host-run-request.v1' -or
            $request.runId -ne $RunId -or
            $request.scope.evidenceClass -ne 'SYNTHETIC_TEST' -or
            $request.scope.historicalRawAccess -or $request.scope.networkAccess -or
            $request.scope.checkpointCandidate -or $request.scope.reboot
        ) { throw 'Elevated request violates the exact synthetic-only scope.' }
        if (
            [string]::IsNullOrWhiteSpace($VerifiedSourceSha256) -or
            -not $VerifiedSourceSha256.Equals([string]$request.scriptSha256, [StringComparison]::Ordinal) -or
            $VerifiedSourceByteCount -ne [int64]$request.scriptByteCount -or
            -not ([IO.Path]::GetFullPath([string]$request.scriptPath)).Equals($script:HarnessSourcePath, [StringComparison]::OrdinalIgnoreCase)
        ) {
            throw 'Verified in-memory harness identity does not match the bound request.'
        }
        $workerPowerShell = Get-TrustedPowerShellExecutable
        if (
            $null -eq $request.PSObject.Properties['powerShellHost'] -or
            $null -eq $request.powerShellHost -or
            -not ([IO.Path]::GetFullPath([string]$request.powerShellHost.path)).Equals(
                [string]$workerPowerShell.path,
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            -not ([string]$request.powerShellHost.sha256).Equals(
                [string]$workerPowerShell.sha256,
                [StringComparison]::Ordinal
            ) -or
            -not ([string]$request.powerShellHost.signatureStatus).Equals(
                [string]$workerPowerShell.signatureStatus,
                [StringComparison]::Ordinal
            ) -or
            -not ([string]$request.powerShellHost.signerThumbprint).Equals(
                [string]$workerPowerShell.signerThumbprint,
                [StringComparison]::Ordinal
            ) -or
            -not ([string]$request.powerShellHost.signerSubject).Equals(
                [string]$workerPowerShell.signerSubject,
                [StringComparison]::Ordinal
            ) -or
            -not ([string]$request.powerShellHost.version).Equals(
                [string]$workerPowerShell.version,
                [StringComparison]::Ordinal
            )
        ) { throw 'Elevated worker PowerShell host does not match the signed host bound by the controller.' }
        $expectedDirectoryKeys = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        $directoryGuardEvidence = [Collections.Generic.List[object]]::new()
        foreach ($directory in @(Get-GuardedDirectoryPaths -Paths $Paths)) {
            $relative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $directory).Replace('\', '/')
            $expectedDirectoryKeys.Add($relative) | Out-Null
            $property = $request.boundDirectories.PSObject.Properties[$relative]
            if ($null -eq $property) { throw "Run request omitted a bound directory: $relative" }
            $guard = Open-RetainedDirectoryGuard -Path $directory -ExpectedFileId ([string]$property.Value)
            $directoryGuards.Add($guard)
            $directoryIdentities[$directory] = $guard.fileId
            $directoryGuardEvidence.Add([ordered]@{
                relativePath = $relative
                fileId = $guard.fileId
                identityKind = $guard.identityKind
                initialShareMode = $guard.shareMode
                runtimeShareMode = $guard.shareMode
                openMode = $guard.openMode
                reparse = $false
                transitionAuthority = 'NONE_REQUIRED'
            })
        }
        $suppliedDirectoryKeys = @($request.boundDirectories.PSObject.Properties.Name)
        if (
            $suppliedDirectoryKeys.Count -ne $expectedDirectoryKeys.Count -or
            @($suppliedDirectoryKeys | Where-Object { -not $expectedDirectoryKeys.Contains($_) }).Count -ne 0
        ) { throw 'Run request contains an unexpected bound directory.' }

        $namespaceProtections = [Collections.Generic.List[object]]::new()
        $creationPlan = @(
            [ordered]@{ path = $script:DataRoot; parent = (Split-Path $script:DataRoot -Parent); purpose = 'SYNTHETIC_DATA_BASE' },
            [ordered]@{ path = $script:ReportRoot; parent = (Split-Path $script:ReportRoot -Parent); purpose = 'SYNTHETIC_REPORT_BASE' },
            [ordered]@{ path = $Paths.RunRoot; parent = $script:DataRoot; purpose = 'SYNTHETIC_RUN_ROOT' },
            [ordered]@{ path = $Paths.ReportRoot; parent = $script:ReportRoot; purpose = 'SYNTHETIC_REPORT_RUN_ROOT' },
            [ordered]@{ path = $Paths.Builder; parent = $Paths.RunRoot; purpose = 'BUILDER' },
            [ordered]@{ path = $Paths.Custody; parent = $Paths.RunRoot; purpose = 'CUSTODY' },
            [ordered]@{ path = $Paths.Catalog; parent = $Paths.RunRoot; purpose = 'CATALOG' },
            [ordered]@{ path = $Paths.Control; parent = $Paths.RunRoot; purpose = 'CONTROL' },
            [ordered]@{ path = $Paths.BuildMount; parent = $Paths.RunRoot; purpose = 'INTENTIONAL_VOLUME_MOUNT_POINT' },
            [ordered]@{ path = $Paths.ReadOnlyMount; parent = $Paths.RunRoot; purpose = 'INTENTIONAL_VOLUME_MOUNT_POINT' }
        )
        foreach ($step in $creationPlan) {
            $parentGuards = @($directoryGuards | Where-Object {
                    ([string]$_.path).Equals([string]$step.parent, [StringComparison]::OrdinalIgnoreCase)
                })
            if ($parentGuards.Count -ne 1) {
                throw "Protected creation lacks one exact retained parent: $($step.parent)"
            }
            $created = New-ProtectedSyntheticDirectory -Path $step.path -Parent $step.parent -ParentGuard $parentGuards[0]
            $guard = $created.guard
            $directoryGuards.Add($guard)
            $directoryIdentities[$step.path] = $guard.fileId
            $relative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $step.path).Replace('\', '/')
            $isMount = $step.path -in @($Paths.BuildMount, $Paths.ReadOnlyMount)
            $directoryGuardEvidence.Add([ordered]@{
                relativePath = $relative
                fileId = $guard.fileId
                identityKind = $guard.identityKind
                creationMode = $created.creationMode
                initialShareMode = $guard.shareMode
                runtimeShareMode = $guard.shareMode
                mountedTraversalShareMode = if ($isMount) { 'PENDING' } else { 'NOT_APPLICABLE' }
                teardownShareMode = if ($isMount) { 'PENDING' } else { 'NOT_APPLICABLE' }
                postMountRemovalShareMode = if ($isMount) { 'PENDING' } else { 'NOT_APPLICABLE' }
                openMode = $guard.openMode
                reparse = $false
                transitionAuthority = 'HANDLE_RELATIVE_ATOMIC_ADMINISTRATORS_OWNED_PROTECTED_DACL'
            })
            $namespaceProtections.Add([ordered]@{
                relativePath = $relative
                purpose = $step.purpose
                creationMode = $created.creationMode
                acl = $created.protection
            })
        }
        foreach ($mountDirectory in @($Paths.BuildMount, $Paths.ReadOnlyMount)) {
            $runtimeGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $mountDirectory -ExpectedFileId ([string]$directoryIdentities[$mountDirectory]) -AllowWriteSharing
            $relative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $mountDirectory).Replace('\', '/')
            $evidence = @($directoryGuardEvidence | Where-Object {
                    ([string]$_.relativePath).Equals($relative, [StringComparison]::Ordinal)
                })
            if ($evidence.Count -ne 1) { throw 'Mount guard evidence transition is ambiguous.' }
            $evidence[0].runtimeShareMode = $runtimeGuard.shareMode
        }
        Add-WorkerCheck -Id 'SCOPE-01' -Status PASS -Summary 'The canonical request declares a synthetic-only, offline, non-reboot, non-candidate run.' -Evidence $request.scope
        Add-WorkerCheck -Id 'HOST-01' -Status PASS -Summary 'The elevated worker reconciled its exact Microsoft-signed PowerShell path, hash, signer, and version with the create-once controller request.' -Evidence $workerPowerShell
        Add-WorkerCheck -Id 'PATH-GUARD-01' -Status NOT_PROVEN -Summary 'Atomic protected child creation and retained object-identity observations were recorded, but Reader-controlled ancestors leave pathname containment for DiskPart and VHD/mount consumers NOT_PROVEN.' -Evidence @{ guards = @($directoryGuardEvidence); protections = @($namespaceProtections) }
        $facts.retainedDirectoryGuardCount = $directoryGuardEvidence.Count
        $facts.retainedDirectoryIdentityKind = 'BY_HANDLE_FILE_INFORMATION_VOLUME_AND_64_BIT_FILE_INDEX'
        $facts.workerPowerShellHost = $workerPowerShell

        $diskPartPath = Join-Path $Paths.Control 'create-fixed-vhdx.diskpart'
        $diskPartEvidence = Invoke-DiskPartScript -ScriptPath $diskPartPath -Lines @(
            "create vdisk file=`"$buildImage`" maximum=128 type=fixed",
            "select vdisk file=`"$buildImage`"",
            'attach vdisk',
            'convert gpt',
            'create partition primary',
            'format fs=ntfs quick label=MRIESEAL unit=4096',
            "assign mount=`"$buildMountPath`"",
            'exit'
        ) -RequiredSuccessText @(
            'successfully created',
            'successfully attached',
            'successfully converted',
            'succeeded in creating',
            'successfully formatted',
            'successfully assigned'
        )
        Register-KnownFile -Path $diskPartPath | Out-Null
        $buildImageIdentity = Get-FileIdentityDiagnostic -Path $buildImage
        $attached = Get-DataPartition -ImagePath $buildImage
        $buildStorageIdentity = [ordered]@{
            diskUniqueId = [string]$attached.Disk.UniqueId
            partitionGuid = [string]$attached.Partition.Guid
            partitionNumber = [int]$attached.Partition.PartitionNumber
        }
        if (-not $attached.Image.Attached -or $attached.Disk.IsOffline) {
            throw 'Writable build image did not attach as one online synthetic disk.'
        }
        $buildVolume = $attached.Partition | Get-Volume -ErrorAction Stop
        if ($null -ne $buildVolume.DriveLetter) {
            throw 'Writable synthetic volume unexpectedly has a drive letter.'
        }
        $buildMountGuards = @($directoryGuards | Where-Object {
                ([string]$_.path).Equals($Paths.BuildMount, [StringComparison]::OrdinalIgnoreCase)
            })
        if ($buildMountGuards.Count -ne 1) { throw 'Build mount lacks one exact retained guard.' }
        $buildTraversalGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.BuildMount -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount]) -RequireMountPointReparse
        $buildMountGuards = @($buildTraversalGuard)
        $buildMountRelative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $Paths.BuildMount).Replace('\', '/')
        $buildGuardEvidence = @($directoryGuardEvidence | Where-Object {
                ([string]$_.relativePath).Equals($buildMountRelative, [StringComparison]::Ordinal)
            })
        if ($buildGuardEvidence.Count -ne 1) { throw 'Build mount guard evidence is ambiguous.' }
        $buildGuardEvidence[0].mountedTraversalShareMode = $buildTraversalGuard.shareMode
        $buildGuardEvidence[0].reparse = $true
        $buildMountBinding = Assert-RetainedMountPointTarget -Guard $buildMountGuards[0] -ExpectedVolumeTarget ([string]$buildVolume.UniqueId)
        $buildVolumeRootProtection = Protect-SyntheticCustody -Path $Paths.BuildMount
        $buildMountBindingAfterProtection = Assert-RetainedMountPointTarget -Guard $buildMountGuards[0] -ExpectedVolumeTarget ([string]$buildVolume.UniqueId)
        Add-WorkerCheck -Id 'BUILD-01' -Status PASS -Summary 'A disposable 128 MiB fixed VHDX with one GPT/NTFS data partition was observed after the protected DiskPart command; privileged pathname containment remains NOT_PROVEN under PATH-GUARD-01.' -Evidence @{
            diskNumber = $attached.Disk.Number
            diskPart = $diskPartEvidence
            mountBinding = $buildMountBinding
            mountBindingAfterProtection = $buildMountBindingAfterProtection
            volumeRootProtection = $buildVolumeRootProtection
        }

        $evidenceRoot = Join-Path $Paths.BuildMount 'evidence'
        [IO.Directory]::CreateDirectory($evidenceRoot) | Out-Null
        $payloadOne = Join-Path $evidenceRoot 'payload-001.bin'
        $payloadTwo = Join-Path $evidenceRoot 'payload-002.json'
        $payloadOneWrite = Write-NewBytes -Path $payloadOne -Bytes $script:Utf8NoBom.GetBytes("MRIE SYNTHETIC SEALED EVIDENCE $RunId`n")
        $payloadTwoWrite = Write-NewBytes -Path $payloadTwo -Bytes (ConvertTo-CanonicalJsonBytes ([ordered]@{
            schema = 'mrie.synthetic-payload.v1'
            runId = $RunId
            values = @(3, 1, 4, 1, 5, 9)
        }))
        $members = @(
            ConvertTo-InnerWriteRecord -WriteEvidence $payloadOneWrite -MountRoot $Paths.BuildMount -LogicalKind 'SYNTHETIC_BINARY'
            ConvertTo-InnerWriteRecord -WriteEvidence $payloadTwoWrite -MountRoot $Paths.BuildMount -LogicalKind 'SYNTHETIC_JSON'
        ) | Sort-Object relativePath
        $inventoryRoot = Get-InventoryRootSha256 $members
        $generationManifestPath = Join-Path $Paths.BuildMount 'generation-manifest.json'
        $generationManifest = [ordered]@{
            schema = 'mrie.evidence_generation.v1'
            generationId = $generationId
            generationKind = 'SYNTHETIC_ONLY'
            state = 'SEALED_READY'
            sealProtocolVersion = 'adr0010.synthetic.v1'
            payloadMembers = @($members)
            inventoryRootSha256 = $inventoryRoot
            payloadFileCount = $members.Count
            payloadTotalBytes = [int64](($members | Measure-Object -Property byteCount -Sum).Sum)
            vhdFormat = 'VHDX'
            vhdType = 'FIXED'
            scriptSha256 = [string]$request.scriptSha256
            historicalRawAccess = $false
            networkAccess = $false
            checkpointCandidate = $false
        }
        $manifestIdentity = Write-NewCanonicalJson -Path $generationManifestPath -Value $generationManifest
        $manifestRecord = ConvertTo-InnerWriteRecord -WriteEvidence $manifestIdentity -MountRoot $Paths.BuildMount -LogicalKind 'GENERATION_MANIFEST'
        $buildGraph = Assert-ExactInnerGraph -MountRoot $Paths.BuildMount -ExpectedMembers $members -GenerationManifestPath $generationManifestPath -ExpectedManifest $manifestRecord
        if ($buildGraph.inventoryRootSha256 -ne $inventoryRoot) {
            throw 'Build inventory root did not reconcile before quiescence.'
        }
        Add-WorkerCheck -Id 'INNER-01' -Status PASS -Summary 'The complete synthetic inner graph is canonical, stream-free, reparse-free, and every authoritative file has exactly one link.' -Evidence $buildGraph

        $buildMountBindingBeforeRemoval = Assert-RetainedMountPointTarget -Guard $buildMountGuards[0] -ExpectedVolumeTarget ([string]$buildVolume.UniqueId)
        $buildTeardownGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.BuildMount -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount]) -AllowWriteSharing -RequireMountPointReparse
        $buildGuardEvidence[0].teardownShareMode = $buildTeardownGuard.shareMode
        Assert-RetainedMountPointTarget -Guard $buildTeardownGuard -ExpectedVolumeTarget ([string]$buildVolume.UniqueId) | Out-Null
        Remove-PartitionAccessPath -DiskNumber $attached.Disk.Number -PartitionNumber $attached.Partition.PartitionNumber -AccessPath $buildMountPath -Confirm:$false -ErrorAction Stop
        $buildPostMountGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.BuildMount -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount])
        $buildMountGuards = @($buildPostMountGuard)
        $buildGuardEvidence[0].postMountRemovalShareMode = $buildPostMountGuard.shareMode
        $buildGuardEvidence[0].reparse = $false
        $buildMountIdentityObservation = Get-RetainedDirectoryIdentityObservation -Guard $buildPostMountGuard -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount])
        Dismount-DiskImage -ImagePath $buildImage -ErrorAction Stop
        if ((Get-DiskImage -ImagePath $buildImage -ErrorAction Stop).Attached) {
            throw 'Writable build image remained attached after quiescence.'
        }
        $imageDigest = Get-FileSha256 $buildImage
        $finalImage = Join-Path $Paths.Custody "$imageDigest.vhdx"
        Protect-SyntheticCustody -Path $Paths.Custody | Out-Null
        [IO.File]::Move($buildImage, $finalImage, $false)
        $custodyAcl = Protect-SyntheticCustody -Path $finalImage
        $imageIdentity = Get-ProtectedHostLeafEvidence -Path $finalImage
        if ($imageIdentity.sha256 -ne $imageDigest) { throw 'Custody transfer changed the image bytes.' }
        Add-WorkerCheck -Id 'SEAL-01' -Status PASS -Summary 'The quiesced image moved once into content-addressed protected synthetic custody after the retained build-mount object matched its expected non-reparse identity; pathname binding remains NOT_PROVEN.' -Evidence @{ image = $imageIdentity; custody = $custodyAcl; buildMountIdentityObservation = $buildMountIdentityObservation }

        Mount-DiskImage -ImagePath $finalImage -Access ReadOnly -NoDriveLetter -ErrorAction Stop | Out-Null
        $readBinding = Get-DataPartition -ImagePath $finalImage
        $readStorageIdentity = [ordered]@{
            diskUniqueId = [string]$readBinding.Disk.UniqueId
            partitionGuid = [string]$readBinding.Partition.Guid
            partitionNumber = [int]$readBinding.Partition.PartitionNumber
        }
        if (-not $readBinding.Disk.IsReadOnly) { throw 'Verification attachment is not disk-read-only.' }
        Add-PartitionAccessPath -DiskNumber $readBinding.Disk.Number -PartitionNumber $readBinding.Partition.PartitionNumber -AccessPath $readMountPath -ErrorAction Stop
        $readBinding = Get-DataPartition -ImagePath $finalImage
        $accessPaths = @($readBinding.Partition.AccessPaths)
        $folderPaths = @($accessPaths | Where-Object {
                -not ([string]$_).StartsWith('\\?\Volume{', [StringComparison]::OrdinalIgnoreCase)
            })
        if (
            $folderPaths.Count -ne 1 -or
            -not ([IO.Path]::GetFullPath($folderPaths[0]).TrimEnd('\').Equals(
                [IO.Path]::GetFullPath($Paths.ReadOnlyMount).TrimEnd('\'),
                [StringComparison]::OrdinalIgnoreCase
            ))
        ) { throw 'Read-only image has an unexpected access-path inventory.' }
        $volume = $readBinding.Partition | Get-Volume -ErrorAction Stop
        if ($null -ne $volume.DriveLetter) { throw 'Read-only evidence volume unexpectedly has a drive letter.' }
        $readMountGuards = @($directoryGuards | Where-Object {
                ([string]$_.path).Equals($Paths.ReadOnlyMount, [StringComparison]::OrdinalIgnoreCase)
            })
        if ($readMountGuards.Count -ne 1) { throw 'Read-only mount lacks one exact retained guard.' }
        $readTraversalGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.ReadOnlyMount -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount]) -RequireMountPointReparse
        $readMountGuards = @($readTraversalGuard)
        $readMountRelative = [IO.Path]::GetRelativePath((Get-ProjectRoot), $Paths.ReadOnlyMount).Replace('\', '/')
        $readGuardEvidence = @($directoryGuardEvidence | Where-Object {
                ([string]$_.relativePath).Equals($readMountRelative, [StringComparison]::Ordinal)
            })
        if ($readGuardEvidence.Count -ne 1) { throw 'Read-only mount guard evidence is ambiguous.' }
        $readGuardEvidence[0].mountedTraversalShareMode = $readTraversalGuard.shareMode
        $readGuardEvidence[0].reparse = $true
        $readMountBinding = Assert-RetainedMountPointTarget -Guard $readMountGuards[0] -ExpectedVolumeTarget ([string]$volume.UniqueId)
        $readVolumeRootAcl = Get-Acl -LiteralPath $Paths.ReadOnlyMount
        $readVolumeRootOwnerSid = ConvertTo-SidValue -Principal ([string]$readVolumeRootAcl.Owner)
        $readVolumeRootSddlSha256 = Get-BytesSha256 ($script:Utf8NoBom.GetBytes([string]$readVolumeRootAcl.Sddl))
        if (
            $readVolumeRootOwnerSid -ne 'S-1-5-32-544' -or
            -not $readVolumeRootAcl.AreAccessRulesProtected -or
            $readVolumeRootSddlSha256 -ne [string]$buildVolumeRootProtection.daclSddlSha256
        ) { throw 'Read-only volume root did not retain its exact protected build ACL.' }
        $readMountBindingAfterAcl = Assert-RetainedMountPointTarget -Guard $readMountGuards[0] -ExpectedVolumeTarget ([string]$volume.UniqueId)
        $readManifestPath = Join-Path $Paths.ReadOnlyMount 'generation-manifest.json'
        $verifiedGraph = Assert-ExactInnerGraph -MountRoot $Paths.ReadOnlyMount -ExpectedMembers $members -GenerationManifestPath $readManifestPath -ExpectedManifest $manifestRecord
        if ($verifiedGraph.inventoryRootSha256 -ne $inventoryRoot) {
            throw 'Read-only mounted graph does not match its sealed manifest.'
        }
        $storageFacts = [ordered]@{
            imagePath = [IO.Path]::GetRelativePath((Get-ProjectRoot), $finalImage).Replace('\', '/')
            imageSha256 = $imageDigest
            imageByteCount = $imageIdentity.byteCount
            hostFileId = $imageIdentity.fileId
            hostFileIdStrength = 'FSUTIL_DIAGNOSTIC_NOT_FILE_ID_INFO_128'
            diskNumber = $readBinding.Disk.Number
            diskUniqueId = [string]$readBinding.Disk.UniqueId
            physicalDevicePath = [string]$readBinding.Disk.Path
            diskReadOnly = [bool]$readBinding.Disk.IsReadOnly
            partitionNumber = $readBinding.Partition.PartitionNumber
            partitionGuid = [string]$readBinding.Partition.Guid
            volumeUniqueId = [string]$volume.UniqueId
            filesystem = [string]$volume.FileSystemType
            noDriveLetter = ($null -eq $volume.DriveLetter)
            registeredMountPath = [IO.Path]::GetRelativePath((Get-ProjectRoot), $Paths.ReadOnlyMount).Replace('\', '/')
            accessPaths = @($accessPaths)
            nativeMountPoint = $readMountBinding
            nativeMountPointAfterAcl = $readMountBindingAfterAcl
            volumeRootOwnerSid = $readVolumeRootOwnerSid
            volumeRootDaclSddlSha256 = $readVolumeRootSddlSha256
            dependencyStatus = 'NOT_PROVEN'
        }
        $storageDigest = Get-BytesSha256 (ConvertTo-CanonicalJsonBytes $storageFacts)
        $imageHashBeforeActivation = Get-FileSha256 $finalImage
        if ($imageHashBeforeActivation -ne $imageDigest) { throw 'Image drifted during read-only attachment.' }
        Add-WorkerCheck -Id 'VERIFY-01' -Status PASS -Summary 'Fresh read-only/no-drive-letter attachment, the requested sole folder mount, and the complete inner graph reconciled before L; pathname containment remains NOT_PROVEN under PATH-GUARD-01.' -Evidence @{ storage = $storageFacts; graph = $verifiedGraph }
        Add-WorkerCheck -Id 'DEPENDENCY-01' -Status NOT_PROVEN -Summary 'The host exposes no callable dependency-information command and this v2 run did not install or enable one.' -Evidence @{ dependencyStatus = 'NOT_PROVEN' }

        $missingProofMatrix = @(
            [ordered]@{ proofId = 'AUTHORITY-SEPARATION'; status = 'NOT_PROVEN'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'DIRECT-DEVICE-DENIAL'; status = 'NOT_PROVEN'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'STORAGE-DEPENDENCY-AND-VHDSET-EXCLUSION'; status = 'NOT_PROVEN'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'NATIVE-FILE-ID-INFO-128-CONTINUITY'; status = 'NOT_PROVEN'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'CANONICAL-ACTIVATION-CRASH-RECOVERY'; status = 'NOT_PROVEN'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'FULL-LIFECYCLE-CRASH-MATRIX'; status = 'NOT_EXECUTED'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'CLEANUP-CRASH-MATRIX'; status = 'NOT_EXECUTED'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'REBOOT-POWER-LOSS-DURABLE-STARTUP'; status = 'NOT_EXECUTED'; blocksActiveVerified = $true },
            [ordered]@{ proofId = 'NATIVE-COMPARE-AND-DELETE'; status = 'NOT_PROVEN'; blocksActiveVerified = $false }
        )
        $missingProofMatrixSha256 = Get-BytesSha256 (ConvertTo-CanonicalJsonBytes $missingProofMatrix)
        $verificationRecord = [ordered]@{
            schema = 'mrie.evidence_readonly_verification.v1'
            verificationId = "verification-$RunId"
            generationId = $generationId
            observedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
            image = $imageIdentity
            storage = $storageFacts
            storageBindingSha256 = $storageDigest
            inner = $verifiedGraph
            imageSha256Before = $imageHashBeforeActivation
            allExecutedChecksPassed = $true
            missingProofMatrix = $missingProofMatrix
            missingProofMatrixSha256 = $missingProofMatrixSha256
            authoritySeparation = 'NOT_PROVEN'
            evidenceClass = 'SYNTHETIC_TEST'
        }
        $verificationPath = Join-Path $Paths.ReportRoot 'verification.json'
        $verificationIdentity = Write-NewCanonicalJson -Path $verificationPath -Value $verificationRecord

        $catalogAcl = Protect-SyntheticCustody -Path $Paths.Catalog
        $syntheticPrincipal = Get-CurrentSid
        $binding = [ordered]@{
            schema = 'mrie.evidence_activation_binding.v1'
            generationId = $generationId
            generationManifestSha256 = $manifestIdentity.sha256
            generationManifestFileId = $verifiedGraph.generationManifest.fileId
            generationManifestByteCount = $verifiedGraph.generationManifest.byteCount
            innerInventoryRootSha256 = $inventoryRoot
            innerFileCount = $verifiedGraph.fileCount
            innerTotalBytes = $verifiedGraph.totalBytes
            sealedImage = $imageIdentity
            storageBindingSha256 = $storageDigest
            verificationRecordSha256 = $verificationIdentity.sha256
            missingProofMatrixSha256 = $missingProofMatrixSha256
            codeIdentitySha256 = [string]$request.scriptSha256
            configurationSha256 = $requestIdentity.sha256
            authority = [ordered]@{
                builderPrincipal = $syntheticPrincipal
                sealerPrincipal = $syntheticPrincipal
                custodianPrincipal = $syntheticPrincipal
                readerPrincipal = $syntheticPrincipal
                catalogOwnerPrincipal = $catalogAcl.owner
                catalogDaclSha256 = $catalogAcl.daclSha256
                roleSeparation = 'SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION'
            }
            evidenceClass = 'SYNTHETIC_TEST'
            historicalRawAccess = $false
            networkAccess = $false
            checkpointCandidate = $false
        }
        $bindingBytes = ConvertTo-CanonicalJsonBytes $binding
        $activationId = 'activation-' + (Get-BytesSha256 $bindingBytes)
        $activation = [ordered]@{
            schema = 'mrie.evidence_activation.v1'
            activationId = $activationId
            publicationId = "synthetic-publication-$RunId"
            preparedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
            binding = $binding
            limitations = @(
                'SYNTHETIC_ONLY',
                'SAME_ACCOUNT_ROLE_EMULATION',
                'DEPENDENCY_CHAIN_NOT_PROVEN',
                'DIRECT_DEVICE_DENIAL_NOT_PROVEN',
                'NO_REBOOT_TEST'
            )
        }
        $activationBytes = ConvertTo-CanonicalJsonBytes $activation
        $generationCatalogKey = Get-BytesSha256 ($script:Utf8NoBom.GetBytes($generationId))
        $activationPath = Join-Path $Paths.Catalog "generation-$generationCatalogKey.json"
        $preL = Get-RecoveryDecision -ActivationObservation (Get-ActivationObservation -Path $activationPath -ExpectedBytes $activationBytes) -CompleteRevalidation:$false
        if ($preL.crashState -ne 'PRE_L_ABORT') { throw 'Early activation classification did not fail closed.' }
        $publish = Publish-Activation -Path $activationPath -CanonicalBytes $activationBytes
        $repeat = Publish-Activation -Path $activationPath -CanonicalBytes $activationBytes
        $conflictBytes = ConvertTo-CanonicalJsonBytes ([ordered]@{ schema = 'mrie.evidence_activation.v1'; activationId = $activationId; conflict = $true })
        $conflict = Publish-Activation -Path $activationPath -CanonicalBytes $conflictBytes
        if ($publish -ne 'CREATED' -or $repeat -ne 'EXACT_ALREADY_PRESENT' -or $conflict -ne 'CONFLICT') {
            throw 'Create-once activation outcomes did not reconcile.'
        }
        $activationAcl = Get-Acl -LiteralPath $activationPath
        $activationAclSha256 = Get-BytesSha256 ($script:Utf8NoBom.GetBytes([string]$activationAcl.Sddl))
        $activationFiles.Add($activationPath)
        $postL = Get-RecoveryDecision -ActivationObservation VERIFIED_IDENTICAL -CompleteRevalidation:$false -Residue @('ATTACHED_IMAGE', 'MOUNT_PATH')
        if ($postL.eligibility -eq 'ACTIVE_VERIFIED') { throw 'Live residue did not block active eligibility.' }
        Add-WorkerCheck -Id 'ACTIVATION-01' -Status PASS -Summary 'The synthetic create-once record bound the image, storage, inner graph, code/configuration, authority limitation, and scope; exact replay was idempotent and conflict was refused.' -Evidence @{ created = $publish; exactReplay = $repeat; conflict = $conflict; preL = $preL; postL = $postL; catalogAcl = $catalogAcl; activationOwner = $activationAcl.Owner; activationDaclSha256 = $activationAclSha256 }
        Add-WorkerCheck -Id 'ACTIVATION-PROTECTION-01' -Status NOT_PROVEN -Summary 'Same-account ownership cannot prove that the Reader is unable to change catalog or activation ACL/owner state; production protected L remains unproved.'

        Add-WorkerCheck -Id 'CRASH-FILE-INTERRUPTION-01' -Status NOT_EXECUTED -Summary 'Child-process interruption was deliberately not executed because the prior path-signal/PID design was not an authenticated crash boundary.'
        Add-WorkerCheck -Id 'CRASH-01' -Status NOT_PROVEN -Summary 'No activation crash-recovery proof is claimed; an authenticated retained-process-handle crash harness remains future work.' -Evidence @{ canonicalActivationChainValidated = $false; scenariosExecuted = 0 }

        $mountBeforePostActivationGraph = Assert-RetainedMountPointTarget -Guard $readMountGuards[0] -ExpectedVolumeTarget ([string]$volume.UniqueId)
        $graphAfterL = Assert-ExactInnerGraph -MountRoot $Paths.ReadOnlyMount -ExpectedMembers $members -GenerationManifestPath $readManifestPath -ExpectedManifest $manifestRecord
        $mountAfterPostActivationGraph = Assert-RetainedMountPointTarget -Guard $readMountGuards[0] -ExpectedVolumeTarget ([string]$volume.UniqueId)
        if ($graphAfterL.inventoryRootSha256 -ne $inventoryRoot -or (Get-FileSha256 $finalImage) -ne $imageDigest) {
            throw 'Image or inner graph drifted across activation verification.'
        }
        $readMountBindingBeforeRemoval = Assert-RetainedMountPointTarget -Guard $readMountGuards[0] -ExpectedVolumeTarget ([string]$volume.UniqueId)
        $readTeardownGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.ReadOnlyMount -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount]) -AllowWriteSharing -RequireMountPointReparse
        $readGuardEvidence[0].teardownShareMode = $readTeardownGuard.shareMode
        Assert-RetainedMountPointTarget -Guard $readTeardownGuard -ExpectedVolumeTarget ([string]$volume.UniqueId) | Out-Null
        Remove-PartitionAccessPath -DiskNumber $readBinding.Disk.Number -PartitionNumber $readBinding.Partition.PartitionNumber -AccessPath $readMountPath -Confirm:$false -ErrorAction Stop
        $cleanup.mountRemoved = $true
        $readPostMountGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.ReadOnlyMount -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount])
        $readMountGuards = @($readPostMountGuard)
        $readGuardEvidence[0].postMountRemovalShareMode = $readPostMountGuard.shareMode
        $readGuardEvidence[0].reparse = $false
        $readMountIdentityObservation = Get-RetainedDirectoryIdentityObservation -Guard $readPostMountGuard -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount])
        Dismount-DiskImage -ImagePath $finalImage -ErrorAction Stop
        $cleanup.imageDetached = -not (Get-DiskImage -ImagePath $finalImage -ErrorAction Stop).Attached
        if (-not $cleanup.imageDetached -or (Get-FileSha256 $finalImage) -ne $imageDigest) {
            throw 'Read-only image did not detach without byte drift.'
        }
        $activeOne = Get-RecoveryDecision -ActivationObservation (Get-ActivationObservation -Path $activationPath -ExpectedBytes $activationBytes) -CompleteRevalidation:$false
        $activeTwo = Get-RecoveryDecision -ActivationObservation (Get-ActivationObservation -Path $activationPath -ExpectedBytes $activationBytes) -CompleteRevalidation:$false
        if (
            $activeOne.eligibility -ne 'REVALIDATION_REQUIRED' -or
            (ConvertTo-Json $activeOne -Depth 16 -Compress) -ne (ConvertTo-Json $activeTwo -Depth 16 -Compress)
        ) { throw 'Incomplete no-residue recovery did not remain idempotently fail closed.' }
        Add-WorkerCheck -Id 'RECOVERY-01' -Status PASS -Summary 'Post-L recovery classification replayed idempotently; retained mount-point object and target observations matched around revalidation, without proving pathname containment, then one requested mount removal and image detachment completed while mandatory unproved facts kept the generation at REVALIDATION_REQUIRED.' -Evidence @{
            recoveryState = $activeOne
            mountBeforeGraph = $mountBeforePostActivationGraph
            mountAfterGraph = $mountAfterPostActivationGraph
            readMountIdentityObservation = $readMountIdentityObservation
        }
        Add-WorkerCheck -Id 'RECOVERY-COMPLETE-01' -Status NOT_PROVEN -Summary 'Complete recovery cannot become ACTIVE_VERIFIED until dependency, authenticated authority, direct-device, native FILE_ID, and remaining crash proofs all reconcile.'

        Add-WorkerCheck -Id 'ROLE-01' -Status NOT_PROVEN -Summary 'Distinct authenticated Builder, Sealer, Custodian, and Reader principals are not proved because identity creation is unauthorized.' -Evidence @{ emulation = 'SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION' }
        Add-WorkerCheck -Id 'DEVICE-01' -Status NOT_PROVEN -Summary 'A real least-privilege Reader direct-volume/device denial is not proved in this same-account gate.'
        Add-WorkerCheck -Id 'FILE-ID-01' -Status NOT_PROVEN -Summary 'The v2 harness records fsutil file-ID diagnostics but does not yet prove native 128-bit FILE_ID_INFO continuity.'
        Add-WorkerCheck -Id 'CRASH-LIFECYCLE-01' -Status NOT_EXECUTED -Summary 'Process crashes at the remaining build, quiesce, seal, attach, mount, teardown, and state-record transitions are not yet executed.'
        Add-WorkerCheck -Id 'CRASH-CLEANUP-01' -Status NOT_EXECUTED -Summary 'Process crashes after each explicit cleanup mutation are not yet executed.'
        Add-WorkerCheck -Id 'REBOOT-01' -Status NOT_EXECUTED -Summary 'Reboot and power-loss recovery are explicitly outside this authorization.'

        $cleanup.attempted = $true
        $cleanup.passiveSyntheticArtifactPreservation = 'NOT_PROVEN'
        $cleanup.runRootRemoved = $false
        Add-WorkerCheck -Id 'TEARDOWN-01' -Status PASS -Summary 'The requested synthetic mount access path was removed and the observed image was detached without byte drift; pathname containment remains NOT_PROVEN.' -Evidence @{ mountRemoved = $cleanup.mountRemoved; imageDetached = $cleanup.imageDetached }
        Add-WorkerCheck -Id 'CLEANUP-01' -Status NOT_EXECUTED -Summary 'Leaf and directory deletion was deliberately not executed; retained run-root object identity may be observed, but requested-path binding plus artifact preservation and integrity remain NOT_PROVEN.' -Evidence $cleanup
        Add-WorkerCheck -Id 'CLEANUP-RACE-01' -Status NOT_PROVEN -Summary 'Native retained-handle compare-and-delete semantics are not implemented, so the prototype makes no identity-bound cleanup claim.'
        $facts.generationId = $generationId
        $facts.activationId = $activationId
        $facts.imageSha256 = $imageDigest
        $facts.inventoryRootSha256 = $inventoryRoot
        $facts.storageBindingSha256 = $storageDigest
    }
    catch {
        $failure = [ordered]@{
            type = $_.Exception.GetType().FullName
            message = $_.Exception.Message
            scriptStack = $_.ScriptStackTrace
        }
        Add-WorkerCheck -Id 'WORKER' -Status FAIL -Summary 'The bounded synthetic host worker failed closed.' -Evidence $failure
    }
    finally {
        try {
        $cleanup.attempted = $true
        if ($null -ne $finalImage -and [IO.File]::Exists($finalImage)) {
            try {
                $currentFinalIdentity = Get-FileIdentityDiagnostic -Path $finalImage
                if (
                    $null -eq $imageIdentity -or
                    $currentFinalIdentity.fileId -ne $imageIdentity.fileId -or
                    $currentFinalIdentity.sha256 -ne $imageIdentity.sha256
                ) { throw 'Exact final-image identity is unavailable or drifted; teardown refused.' }
                $image = Get-DiskImage -ImagePath $finalImage -ErrorAction Stop
                if ($image.Attached) {
                    $binding = Get-DataPartition -ImagePath $finalImage
                    if (
                        $null -eq $readStorageIdentity -or
                        [string]$binding.Disk.UniqueId -ne [string]$readStorageIdentity.diskUniqueId -or
                        [string]$binding.Partition.Guid -ne [string]$readStorageIdentity.partitionGuid -or
                        [int]$binding.Partition.PartitionNumber -ne [int]$readStorageIdentity.partitionNumber
                    ) { throw 'Final-image storage identity drifted; teardown refused.' }
                    $pathsNow = @($binding.Partition.AccessPaths)
                    if ($readMountPath -in $pathsNow) {
                        $cleanupVolume = $binding.Partition | Get-Volume -ErrorAction Stop
                        $cleanupReadGuards = @($directoryGuards | Where-Object {
                                ([string]$_.path).Equals($Paths.ReadOnlyMount, [StringComparison]::OrdinalIgnoreCase)
                            })
                        if ($cleanupReadGuards.Count -ne 1) {
                            throw 'Read-only cleanup lacks one exact retained mount guard.'
                        }
                        Assert-RetainedMountPointTarget -Guard $cleanupReadGuards[0] -ExpectedVolumeTarget ([string]$cleanupVolume.UniqueId) | Out-Null
                        $cleanupReadWriteGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.ReadOnlyMount -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount]) -AllowWriteSharing -RequireMountPointReparse
                        Assert-RetainedMountPointTarget -Guard $cleanupReadWriteGuard -ExpectedVolumeTarget ([string]$cleanupVolume.UniqueId) | Out-Null
                        Remove-PartitionAccessPath -DiskNumber $binding.Disk.Number -PartitionNumber $binding.Partition.PartitionNumber -AccessPath $readMountPath -Confirm:$false -ErrorAction Stop
                        $cleanupReadPostMountGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.ReadOnlyMount -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount])
                        Get-RetainedDirectoryIdentityObservation -Guard $cleanupReadPostMountGuard -ExpectedFileId ([string]$directoryIdentities[$Paths.ReadOnlyMount]) | Out-Null
                        $cleanup.mountRemoved = $true
                    }
                    Dismount-DiskImage -ImagePath $finalImage -ErrorAction Stop
                    $cleanup.imageDetached = $true
                }
            }
            catch {
                $cleanup.residual.Add("exact-final-image-teardown: $($_.Exception.Message)")
            }
        }
        elseif ([IO.File]::Exists($buildImage)) {
            try {
                $currentBuildIdentity = Get-FileIdentityDiagnostic -Path $buildImage
                if (
                    $null -eq $buildImageIdentity -or
                    $currentBuildIdentity.fileId -ne $buildImageIdentity.fileId -or
                    $currentBuildIdentity.sha256 -ne $buildImageIdentity.sha256
                ) { throw 'Exact build-image identity is unavailable or drifted; teardown refused.' }
                $image = Get-DiskImage -ImagePath $buildImage -ErrorAction Stop
                if ($image.Attached) {
                    $binding = Get-DataPartition -ImagePath $buildImage
                    if (
                        $null -eq $buildStorageIdentity -or
                        [string]$binding.Disk.UniqueId -ne [string]$buildStorageIdentity.diskUniqueId -or
                        [string]$binding.Partition.Guid -ne [string]$buildStorageIdentity.partitionGuid -or
                        [int]$binding.Partition.PartitionNumber -ne [int]$buildStorageIdentity.partitionNumber
                    ) { throw 'Build-image storage identity drifted; teardown refused.' }
                    if ($buildMountPath -in @($binding.Partition.AccessPaths)) {
                        $cleanupVolume = $binding.Partition | Get-Volume -ErrorAction Stop
                        $cleanupBuildGuards = @($directoryGuards | Where-Object {
                                ([string]$_.path).Equals($Paths.BuildMount, [StringComparison]::OrdinalIgnoreCase)
                            })
                        if ($cleanupBuildGuards.Count -ne 1) {
                            throw 'Build cleanup lacks one exact retained mount guard.'
                        }
                        Assert-RetainedMountPointTarget -Guard $cleanupBuildGuards[0] -ExpectedVolumeTarget ([string]$cleanupVolume.UniqueId) | Out-Null
                        $cleanupBuildWriteGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.BuildMount -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount]) -AllowWriteSharing -RequireMountPointReparse
                        Assert-RetainedMountPointTarget -Guard $cleanupBuildWriteGuard -ExpectedVolumeTarget ([string]$cleanupVolume.UniqueId) | Out-Null
                        Remove-PartitionAccessPath -DiskNumber $binding.Disk.Number -PartitionNumber $binding.Partition.PartitionNumber -AccessPath $buildMountPath -Confirm:$false -ErrorAction Stop
                        $cleanupBuildPostMountGuard = Replace-RetainedDirectoryGuard -Guards $directoryGuards -Path $Paths.BuildMount -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount])
                        Get-RetainedDirectoryIdentityObservation -Guard $cleanupBuildPostMountGuard -ExpectedFileId ([string]$directoryIdentities[$Paths.BuildMount]) | Out-Null
                        $cleanup.mountRemoved = $true
                    }
                    Dismount-DiskImage -ImagePath $buildImage -ErrorAction Stop
                    $cleanup.imageDetached = $true
                }
            }
            catch {
                $cleanup.residual.Add("exact-build-image-teardown: $($_.Exception.Message)")
            }
        }
        if ($directoryIdentities.ContainsKey($Paths.RunRoot)) {
            $runRootGuards = @($directoryGuards | Where-Object {
                    ([string]$_.path).Equals($Paths.RunRoot, [StringComparison]::OrdinalIgnoreCase)
                })
            if ($runRootGuards.Count -ne 1) {
                throw 'Run-root cleanup evidence lacks one retained object handle.'
            }
            $retainedRunRootIdentity = Get-NativeHandleIdentity -Handle $runRootGuards[0].handle
            $retainedRunRootIdentityMatched = (
                $retainedRunRootIdentity.fileId -eq [string]$directoryIdentities[$Paths.RunRoot] -and
                ($retainedRunRootIdentity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -eq 0
            )
            $cleanup.requestedRunRootPathObserved = [IO.Directory]::Exists($Paths.RunRoot)
            $cleanup.passiveInventory = @([ordered]@{
                requestedRelativePath = '.'
                kind = 'DIRECTORY'
                retainedObjectReparse = (($retainedRunRootIdentity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0)
                retainedObjectFileId = $retainedRunRootIdentity.fileId
                sha256 = $null
                retainedObjectIdentityMatched = $retainedRunRootIdentityMatched
                pathnameBinding = 'NOT_PROVEN'
                requestedPathExistsObservation = $cleanup.requestedRunRootPathObserved
                artifactPreservation = 'NOT_PROVEN'
                reason = 'AUTHORIZED_PASSIVE_SYNTHETIC_PRESERVATION_NOT_PROVEN'
            })
            if (-not $retainedRunRootIdentityMatched) {
                $cleanup.residual.Add('retained-run-root-object-identity-mismatch')
            }
            if (-not $cleanup.requestedRunRootPathObserved) {
                $cleanup.residual.Add('requested-synthetic-run-root-path-not-observed')
            }
        }
        else {
            try {
                $cleanup.passiveInventory = @(Get-SyntheticResidueInventory -RunRoot $Paths.RunRoot -AuthorizedParent $script:DataRoot)
                if (@($cleanup.passiveInventory | Where-Object { -not $_.identityVerified }).Count -gt 0) {
                    $cleanup.residual.Add('passive-residue-identity-unverified')
                }
            }
            catch {
                $cleanup.residual.Add("passive-residue-inventory: $($_.Exception.Message)")
            }
        }
        $coreFailed = $null -ne $failure -or $cleanup.residual.Count -gt 0
        $result = [ordered]@{
            schema = 'mrie.phase3b.sealed-evidence-host-recovery-result.v1'
            runId = $RunId
            status = if ($coreFailed) { 'FAIL' } else { 'PARTIAL' }
            disposition = if ($coreFailed) { 'FAILED_CLOSED' } else { 'NON_REBOOT_SYNTHETIC_HOST_RECOVERY_PARTIAL' }
            startedAtUtc = $started.ToString('O')
            completedAtUtc = [DateTimeOffset]::UtcNow.ToString('O')
            scope = [ordered]@{
                evidenceClass = 'SYNTHETIC_TEST'
                historicalRawAccess = $false
                networkAccess = $false
                accountServiceTaskFeatureDependencyCreated = $false
                rebootExecuted = $false
                checkpointCandidate = $false
                historicalActivation = $false
            }
            facts = $facts
            checks = @($checks)
            cleanup = $cleanup
            failure = $failure
            limitations = @(
                'Distinct authenticated authority principals are not proved.',
                'Direct volume/device denial for a real Reader is not proved.',
                'Storage dependency and VHD Set exclusion are not fully proved.',
                'Reboot, power-loss, and durable service-start recovery are not tested.',
                'The retained run-root object may be observed, but pathname binding plus artifact preservation and integrity are not proved because native identity-bound cleanup is unavailable.',
                'This result is synthetic proof only and is not a Checkpoint 3B candidate.'
            )
        }
        if (-not $directoryIdentities.ContainsKey($Paths.ReportRoot)) {
            throw 'Bound report-root identity is unavailable; result publication refused.'
        }
        $reportGuards = @($directoryGuards | Where-Object {
                ([string]$_.path).Equals($Paths.ReportRoot, [StringComparison]::OrdinalIgnoreCase)
            })
        if ($reportGuards.Count -ne 1) {
            throw 'The elevated worker lacks one exact retained report-root guard.'
        }
        $retainedReportIdentity = Get-NativeHandleIdentity -Handle $reportGuards[0].handle
        if (
            $retainedReportIdentity.fileId -ne [string]$directoryIdentities[$Paths.ReportRoot] -or
            ($retainedReportIdentity.fileAttributes -band [uint32][IO.FileAttributes]::ReparsePoint) -ne 0
        ) {
            throw 'Report-root identity changed; result publication refused.'
        }
        Publish-FinalResultToController -Path $Paths.FinalResult -Result $result -PipeName $ExpectedResultPipeName
        }
        finally {
            Close-RetainedDirectoryGuards -Guards @($directoryGuards)
        }
    }
    if ($null -ne $failure -or $cleanup.residual.Count -gt 0) { return 2 }
    return 3
}

Get-ProjectRoot | Out-Null

switch ($Mode) {
    'Validate' {
        $capabilities = [ordered]@{}
        foreach ($name in @(
            'Get-DiskImage', 'Mount-DiskImage', 'Dismount-DiskImage',
            'Add-PartitionAccessPath', 'Remove-PartitionAccessPath'
        )) {
            $capabilities[$name] = $null -ne (Get-Command $name -ErrorAction SilentlyContinue)
        }
        $capabilities['diskpart.exe'] = [IO.File]::Exists((Get-SystemExecutablePath -Name 'diskpart.exe'))
        $trustedPowerShell = Get-TrustedPowerShellExecutable
        $authorityPreflight = Get-ModeRunAuthorityPreflight
        $validationDirectoryGuard = Open-RetainedDirectoryGuard -Path (Get-ProjectRoot)
        try {
            $nativeDirectoryGuard = [ordered]@{
                status = 'PASS'
                identityKind = $validationDirectoryGuard.identityKind
                shareMode = $validationDirectoryGuard.shareMode
                openMode = $validationDirectoryGuard.openMode
                reparse = $false
            }
        }
        finally {
            Close-RetainedDirectoryGuards -Guards @($validationDirectoryGuard)
        }
        [ordered]@{
            schema = 'mrie.sealed-evidence-host-validation.v1'
            status = 'PASS'
            mode = 'NON_MUTATING_VALIDATE'
            projectRoot = Get-ProjectRoot
            dataRoot = $script:DataRoot
            reportRoot = $script:ReportRoot
            syntheticOnly = $true
            historicalRawAccess = $false
            networkAccess = $false
            checkpointCandidate = $false
            reboot = $false
            currentTokenAdministrator = Test-IsAdministrator
            capabilities = $capabilities
            trustedPowerShellHost = $trustedPowerShell
            modeRunAuthority = $authorityPreflight
            nativeDirectoryGuard = $nativeDirectoryGuard
        } | ConvertTo-Json -Depth 16 -Compress
        exit 0
    }
    'SelfTest' {
        Invoke-SelfTest | ConvertTo-Json -Depth 16 -Compress
        exit 0
    }
    'Run' {
        $controllerOutcome = Invoke-Controller
        Write-Output ([string]$controllerOutcome.json)
        exit ([int]$controllerOutcome.exitCode)
    }
    'Elevated' {
        if (
            [string]::IsNullOrWhiteSpace($RunId) -or
            [string]::IsNullOrWhiteSpace($RequestBase64) -or
            [string]::IsNullOrWhiteSpace($RequestSha256) -or
            $RequestByteCount -lt 0 -or
            [string]::IsNullOrWhiteSpace($VerifiedSourceSha256) -or
            $VerifiedSourceByteCount -lt 0 -or
            [string]::IsNullOrWhiteSpace($ResultPipeName)
        ) {
            throw 'Elevated mode requires exact source, request, and result-channel identities.'
        }
        $paths = Get-RunPaths -ValidatedRunId $RunId
        try { $exactRequestBytes = [Convert]::FromBase64String($RequestBase64) }
        catch { throw 'Elevated request Base64 is invalid.' }
        if (
            $exactRequestBytes.Length -ne $RequestByteCount -or
            $exactRequestBytes.Length -gt 1048576 -or
            (Get-BytesSha256 $exactRequestBytes) -ne $RequestSha256
        ) { throw 'Elevated request Base64 does not match its exact identity.' }
        $workerExitCode = Invoke-ElevatedWorker -Paths $paths -ExactRequestBytes $exactRequestBytes -ExpectedRequestSha256 $RequestSha256 -ExpectedRequestByteCount $RequestByteCount -ExpectedResultPipeName $ResultPipeName
        exit $workerExitCode
    }
}
