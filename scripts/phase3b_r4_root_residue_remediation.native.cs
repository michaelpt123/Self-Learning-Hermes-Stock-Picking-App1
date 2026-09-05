using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Mrie.Phase3BR4R
{
    public sealed class FileEvidence
    {
        public string FinalPath { get; set; }
        public ulong VolumeSerialNumber { get; set; }
        public string FileIdHex { get; set; }
        public long AllocationSize { get; set; }
        public long Length { get; set; }
        public uint LinkCount { get; set; }
        public bool DeletePending { get; set; }
        public bool IsDirectory { get; set; }
        public uint Attributes { get; set; }
        public uint ReparseTag { get; set; }
        public long CreationTime { get; set; }
        public long LastAccessTime { get; set; }
        public long LastWriteTime { get; set; }
        public long ChangeTime { get; set; }
    }

    public sealed class DirectoryEntryEvidence
    {
        public string Name { get; set; }
        public string FileIdHex { get; set; }
        public long Length { get; set; }
        public long AllocationSize { get; set; }
        public uint Attributes { get; set; }
        public uint ReparseTag { get; set; }
        public bool IsDirectory { get; set; }
    }

    public sealed class AceEvidence
    {
        public string Sid { get; set; }
        public int Mask { get; set; }
        public int AceFlags { get; set; }
        public string AceType { get; set; }
        public bool Inherited { get; set; }
    }

    public sealed class SecurityEvidence
    {
        public string OwnerSid { get; set; }
        public string GroupSid { get; set; }
        public int Control { get; set; }
        public string DaclHex { get; set; }
        public string Sddl { get; set; }
        public string ObservableHashSha256 { get; set; }
        public AceEvidence[] Aces { get; set; }
    }

    public sealed class PrivilegeEvidence
    {
        public string Name { get; set; }
        public bool Present { get; set; }
        public bool Enabled { get; set; }
        public bool EnabledByDefault { get; set; }
        public bool Removed { get; set; }
    }

    public sealed class TokenEvidence
    {
        public int ProcessId { get; set; }
        public long ProcessCreationTime { get; set; }
        public string ImageBasename { get; set; }
        public string ImagePathSha256 { get; set; }
        public string UserSid { get; set; }
        public bool Elevated { get; set; }
        public string ElevationType { get; set; }
        public string IntegritySid { get; set; }
        public int IntegrityRid { get; set; }
        public int MandatoryPolicy { get; set; }
        public bool AdministratorsPresent { get; set; }
        public bool AdministratorsEnabled { get; set; }
        public bool AdministratorsDenyOnly { get; set; }
        public string LogonLuid { get; set; }
        public PrivilegeEvidence[] RelevantPrivileges { get; set; }
    }

    public sealed class RestartManagerEvidence
    {
        public int ProcessId { get; set; }
        public long ProcessCreationTime { get; set; }
    }

    public sealed class MutationHandleMatchEvidence
    {
        public string HandleValueHex { get; set; }
        public uint ObjectTypeIndex { get; set; }
        public uint GrantedAccess { get; set; }
        public uint MutationAccess { get; set; }
        public string ProtectedObject { get; set; }
        public ulong VolumeSerialNumber { get; set; }
        public string FileIdHex { get; set; }
    }

    public sealed class HandleInspectionFailureEvidence
    {
        public string HandleValueHex { get; set; }
        public uint ObjectTypeIndex { get; set; }
        public uint GrantedAccess { get; set; }
        public uint MutationAccess { get; set; }
        public string Stage { get; set; }
        public int NativeErrorCode { get; set; }
    }

    public sealed class ProcessHandleSnapshotEvidence
    {
        public int ProcessId { get; set; }
        public long ProcessCreationTime { get; set; }
        public uint FileObjectTypeIndex { get; set; }
        public ulong SnapshotHandleCount { get; set; }
        public uint MutationAccessMask { get; set; }
        public ulong MutationAccessCandidateCount { get; set; }
        public ulong DuplicatedCandidateCount { get; set; }
        public ulong NonDiskCandidateCount { get; set; }
        public MutationHandleMatchEvidence[] MatchingHandles { get; set; }
        public HandleInspectionFailureEvidence[] Failures { get; set; }
    }

    public static class Native
    {
        private const uint FILE_FLAG_BACKUP_SEMANTICS = 0x02000000;
        private const uint FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000;
        private const uint SYNCHRONIZE = 0x00100000;
        private const uint FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020;
        private const uint OPEN_EXISTING = 3;
        private const uint OWNER_SECURITY_INFORMATION = 0x00000001;
        private const uint GROUP_SECURITY_INFORMATION = 0x00000002;
        private const uint DACL_SECURITY_INFORMATION = 0x00000004;
        private const uint PROTECTED_DACL_SECURITY_INFORMATION = 0x80000000;
        private const uint UNPROTECTED_DACL_SECURITY_INFORMATION = 0x20000000;
        private const uint TOKEN_QUERY = 0x0008;
        private const uint TOKEN_DUPLICATE = 0x0002;
        private const uint PROCESS_DUP_HANDLE = 0x0040;
        private const uint PROCESS_QUERY_INFORMATION = 0x0400;
        private const uint PROCESS_QUERY_LIMITED_INFORMATION = 0x1000;
        private const uint DUPLICATE_SAME_ACCESS = 0x00000002;
        private const uint FILE_TYPE_DISK = 0x00000001;
        private const uint MUTATION_CAPABLE_FILE_ACCESS = 0x530D0156;
        private const int PROCESS_HANDLE_INFORMATION = 51;
        private const int STATUS_INFO_LENGTH_MISMATCH = unchecked((int)0xC0000004);
        private const int STATUS_BUFFER_TOO_SMALL = unchecked((int)0xC0000023);
        private const int STATUS_NO_MORE_FILES = unchecked((int)0x80000006);
        private const int MAX_PROCESS_HANDLE_SNAPSHOT_BYTES = 16777216;
        private const int MAX_EXACT_HANDLE_READ_BYTES = 16777216;
        private const uint SE_GROUP_ENABLED = 0x00000004;
        private const uint SE_GROUP_USE_FOR_DENY_ONLY = 0x00000010;
        private const uint SE_PRIVILEGE_ENABLED_BY_DEFAULT = 0x00000001;
        private const uint SE_PRIVILEGE_ENABLED = 0x00000002;
        private const uint SE_PRIVILEGE_REMOVED = 0x00000004;
        private const uint ERROR_FILE_NOT_FOUND = 2;
        private const uint ERROR_PATH_NOT_FOUND = 3;
        private const uint ERROR_NO_MORE_FILES = 18;
        private const int ERROR_MORE_DATA = 234;
        private const uint ERROR_INSUFFICIENT_BUFFER = 122;

        private static readonly string[] RelevantPrivilegeNames = new string[]
        {
            "SeBackupPrivilege",
            "SeRestorePrivilege",
            "SeTakeOwnershipPrivilege",
            "SeSecurityPrivilege",
            "SeDebugPrivilege",
            "SeManageVolumePrivilege"
        };

        private enum FILE_INFO_BY_HANDLE_CLASS
        {
            FileBasicInfo = 0,
            FileStandardInfo = 1,
            FileDispositionInfo = 4,
            FileAttributeTagInfo = 9,
            FileIdBothDirectoryInfo = 10,
            FileIdBothDirectoryRestartInfo = 11,
            FileIdInfo = 18
        }

        private enum TOKEN_INFORMATION_CLASS
        {
            TokenUser = 1,
            TokenGroups = 2,
            TokenPrivileges = 3,
            TokenStatistics = 10,
            TokenElevationType = 18,
            TokenElevation = 20,
            TokenIntegrityLevel = 25,
            TokenMandatoryPolicy = 27
        }

        private enum NT_FILE_INFORMATION_CLASS
        {
            FileIdBothDirectoryInformation = 37
        }

        private enum SE_OBJECT_TYPE
        {
            SE_FILE_OBJECT = 1
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_BASIC_INFO
        {
            public long CreationTime;
            public long LastAccessTime;
            public long LastWriteTime;
            public long ChangeTime;
            public uint FileAttributes;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_STANDARD_INFO
        {
            public long AllocationSize;
            public long EndOfFile;
            public uint NumberOfLinks;
            [MarshalAs(UnmanagedType.U1)] public bool DeletePending;
            [MarshalAs(UnmanagedType.U1)] public bool Directory;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ATTRIBUTE_TAG_INFO
        {
            public uint FileAttributes;
            public uint ReparseTag;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ID_128
        {
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)]
            public byte[] Identifier;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ID_INFO
        {
            public ulong VolumeSerialNumber;
            public FILE_ID_128 FileId;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_DISPOSITION_INFO
        {
            [MarshalAs(UnmanagedType.U1)] public bool DeleteFile;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct UNICODE_STRING
        {
            public ushort Length;
            public ushort MaximumLength;
            public IntPtr Buffer;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct OBJECT_ATTRIBUTES
        {
            public uint Length;
            public IntPtr RootDirectory;
            public IntPtr ObjectName;
            public uint Attributes;
            public IntPtr SecurityDescriptor;
            public IntPtr SecurityQualityOfService;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct IO_STATUS_BLOCK
        {
            public IntPtr Status;
            public UIntPtr Information;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct SID_AND_ATTRIBUTES
        {
            public IntPtr Sid;
            public uint Attributes;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct TOKEN_GROUPS_ONE
        {
            public uint GroupCount;
            public SID_AND_ATTRIBUTES Groups;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct LUID
        {
            public uint LowPart;
            public int HighPart;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct LUID_AND_ATTRIBUTES
        {
            public LUID Luid;
            public uint Attributes;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct TOKEN_PRIVILEGES_ONE
        {
            public uint PrivilegeCount;
            public LUID_AND_ATTRIBUTES Privileges;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct TOKEN_STATISTICS
        {
            public LUID TokenId;
            public LUID AuthenticationId;
            public long ExpirationTime;
            public int TokenType;
            public int ImpersonationLevel;
            public uint DynamicCharged;
            public uint DynamicAvailable;
            public uint GroupCount;
            public uint PrivilegeCount;
            public LUID ModifiedId;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER
        {
            public UIntPtr NumberOfHandles;
            public UIntPtr Reserved;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct PROCESS_HANDLE_TABLE_ENTRY_INFO
        {
            public IntPtr HandleValue;
            public UIntPtr HandleCount;
            public UIntPtr PointerCount;
            public uint GrantedAccess;
            public uint ObjectTypeIndex;
            public uint HandleAttributes;
            public uint Reserved;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILETIME
        {
            public uint Low;
            public uint High;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct RM_UNIQUE_PROCESS
        {
            public int ProcessId;
            public FILETIME ProcessStartTime;
        }

        private enum RM_APP_TYPE
        {
            Unknown = 0,
            MainWindow = 1,
            OtherWindow = 2,
            Service = 3,
            Explorer = 4,
            Console = 5,
            Critical = 1000
        }

        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        private struct RM_PROCESS_INFO
        {
            public RM_UNIQUE_PROCESS Process;
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 256)]
            public string AppName;
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
            public string ServiceShortName;
            public RM_APP_TYPE ApplicationType;
            public uint AppStatus;
            public uint TerminalServicesSessionId;
            [MarshalAs(UnmanagedType.Bool)] public bool Restartable;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct GENERIC_MAPPING
        {
            public uint GenericRead;
            public uint GenericWrite;
            public uint GenericExecute;
            public uint GenericAll;
        }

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


        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool GetFileInformationByHandleEx(
            SafeFileHandle handle,
            FILE_INFO_BY_HANDLE_CLASS fileInformationClass,
            IntPtr fileInformation,
            uint bufferSize
        );

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern uint GetFinalPathNameByHandleW(
            SafeFileHandle handle,
            StringBuilder path,
            uint pathLength,
            uint flags
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool GetKernelObjectSecurity(
            SafeFileHandle handle,
            uint securityInformation,
            byte[] securityDescriptor,
            uint securityDescriptorLength,
            out uint requiredLength
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool SetKernelObjectSecurity(
            SafeFileHandle handle,
            uint securityInformation,
            byte[] securityDescriptor
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern uint SetSecurityInfo(
            SafeFileHandle handle,
            SE_OBJECT_TYPE objectType,
            uint securityInformation,
            IntPtr owner,
            IntPtr group,
            IntPtr dacl,
            IntPtr sacl
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool SetFileInformationByHandle(
            SafeFileHandle handle,
            FILE_INFO_BY_HANDLE_CLASS fileInformationClass,
            IntPtr fileInformation,
            uint bufferSize
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern IntPtr OpenProcess(
            uint desiredAccess,
            bool inheritHandle,
            uint processId
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool CloseHandle(IntPtr handle);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool DuplicateHandle(
            IntPtr sourceProcessHandle,
            IntPtr sourceHandle,
            IntPtr targetProcessHandle,
            out SafeFileHandle targetHandle,
            uint desiredAccess,
            bool inheritHandle,
            uint options
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern uint GetFileType(SafeFileHandle handle);

        [DllImport("kernel32.dll")]
        private static extern void SetLastError(uint errorCode);

        [DllImport("ntdll.dll")]
        private static extern int NtQueryInformationProcess(
            IntPtr processHandle,
            int processInformationClass,
            IntPtr processInformation,
            uint processInformationLength,
            out uint returnLength
        );

        [DllImport("ntdll.dll")]
        private static extern uint RtlNtStatusToDosError(int status);

        [DllImport("ntdll.dll")]
        private static extern int NtCreateFile(
            out SafeFileHandle fileHandle,
            uint desiredAccess,
            ref OBJECT_ATTRIBUTES objectAttributes,
            out IO_STATUS_BLOCK ioStatusBlock,
            IntPtr allocationSize,
            uint fileAttributes,
            uint shareAccess,
            uint createDisposition,
            uint createOptions,
            IntPtr eaBuffer,
            uint eaLength
        );

        [DllImport("ntdll.dll")]
        private static extern int NtQueryDirectoryFile(
            SafeFileHandle fileHandle,
            IntPtr eventHandle,
            IntPtr apcRoutine,
            IntPtr apcContext,
            out IO_STATUS_BLOCK ioStatusBlock,
            IntPtr fileInformation,
            uint length,
            NT_FILE_INFORMATION_CLASS fileInformationClass,
            [MarshalAs(UnmanagedType.U1)] bool returnSingleEntry,
            IntPtr fileName,
            [MarshalAs(UnmanagedType.U1)] bool restartScan
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool OpenProcessToken(
            IntPtr processHandle,
            uint desiredAccess,
            out IntPtr tokenHandle
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool DuplicateToken(
            IntPtr existingToken,
            int impersonationLevel,
            out IntPtr duplicateToken
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool AccessCheck(
            IntPtr securityDescriptor,
            IntPtr clientToken,
            uint desiredAccess,
            ref GENERIC_MAPPING genericMapping,
            IntPtr privilegeSet,
            ref uint privilegeSetLength,
            out uint grantedAccess,
            [MarshalAs(UnmanagedType.Bool)] out bool accessStatus
        );

        [DllImport("advapi32.dll")]
        private static extern void MapGenericMask(
            ref uint accessMask,
            ref GENERIC_MAPPING genericMapping
        );

        [DllImport("advapi32.dll", SetLastError = true)]
        private static extern bool GetTokenInformation(
            IntPtr tokenHandle,
            TOKEN_INFORMATION_CLASS tokenInformationClass,
            IntPtr tokenInformation,
            uint tokenInformationLength,
            out uint returnLength
        );

        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool ConvertSidToStringSidW(IntPtr sid, out IntPtr stringSid);

        [DllImport("advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool LookupPrivilegeNameW(
            string systemName,
            ref LUID luid,
            StringBuilder name,
            ref uint nameLength
        );

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        private static extern bool QueryFullProcessImageNameW(
            IntPtr processHandle,
            uint flags,
            StringBuilder imageName,
            ref uint size
        );

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool GetProcessTimes(
            IntPtr processHandle,
            out FILETIME creation,
            out FILETIME exit,
            out FILETIME kernel,
            out FILETIME user
        );

        [DllImport("rstrtmgr.dll", CharSet = CharSet.Unicode)]
        private static extern int RmStartSession(
            out uint sessionHandle,
            uint sessionFlags,
            StringBuilder sessionKey
        );

        [DllImport("rstrtmgr.dll", CharSet = CharSet.Unicode)]
        private static extern int RmRegisterResources(
            uint sessionHandle,
            uint fileCount,
            string[] fileNames,
            uint applicationCount,
            RM_UNIQUE_PROCESS[] applications,
            uint serviceCount,
            string[] serviceNames
        );

        [DllImport("rstrtmgr.dll")]
        private static extern int RmGetList(
            uint sessionHandle,
            out uint processInfoNeeded,
            ref uint processInfoCount,
            [In, Out] RM_PROCESS_INFO[] processInfo,
            ref uint rebootReasons
        );

        [DllImport("rstrtmgr.dll")]
        private static extern int RmEndSession(uint sessionHandle);

        [DllImport("kernel32.dll")]
        private static extern IntPtr GetCurrentProcess();

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern IntPtr LocalFree(IntPtr memory);

        public static SafeFileHandle OpenNoFollow(
            string path,
            uint desiredAccess,
            uint shareMode
        )
        {
            SafeFileHandle handle = CreateFileW(
                path,
                desiredAccess,
                shareMode,
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                IntPtr.Zero
            );
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error, "CreateFileW no-follow open failed.");
            }
            return handle;
        }

        private static void AssertAbiSize<T>(int expected) where T : struct
        {
            int actual = Marshal.SizeOf(typeof(T));
            if (actual != expected)
            {
                throw new InvalidOperationException(
                    String.Format(
                        "Native ABI size mismatch for {0}: expected {1}, observed {2}.",
                        typeof(T).Name,
                        expected,
                        actual
                    )
                );
            }
        }

        private static void AssertAbiOffset<T>(string field, int expected)
            where T : struct
        {
            int actual = Marshal.OffsetOf(typeof(T), field).ToInt32();
            if (actual != expected)
            {
                throw new InvalidOperationException(
                    String.Format(
                        "Native ABI offset mismatch for {0}.{1}: expected {2}, observed {3}.",
                        typeof(T).Name,
                        field,
                        expected,
                        actual
                    )
                );
            }
        }

        private static void AssertU1Parameter(MethodInfo method, int parameterIndex)
        {
            if (method == null)
            {
                throw new InvalidOperationException("The native BOOLEAN import is absent.");
            }
            ParameterInfo[] parameters = method.GetParameters();
            if (parameterIndex < 0 || parameterIndex >= parameters.Length)
            {
                throw new InvalidOperationException("The native BOOLEAN parameter index drifted.");
            }
            object[] attributes = parameters[parameterIndex].GetCustomAttributes(
                typeof(MarshalAsAttribute),
                false
            );
            if (
                attributes.Length != 1
                || ((MarshalAsAttribute)attributes[0]).Value != UnmanagedType.U1
            )
            {
                throw new InvalidOperationException(
                    "A native BOOLEAN parameter is not explicitly marshaled as U1."
                );
            }
        }

        public static void AssertNativeAbi()
        {
            if (IntPtr.Size != 8)
            {
                throw new InvalidOperationException("The native ABI contract requires x64.");
            }
            AssertAbiSize<FILE_BASIC_INFO>(40);
            AssertAbiOffset<FILE_BASIC_INFO>("CreationTime", 0);
            AssertAbiOffset<FILE_BASIC_INFO>("LastAccessTime", 8);
            AssertAbiOffset<FILE_BASIC_INFO>("LastWriteTime", 16);
            AssertAbiOffset<FILE_BASIC_INFO>("ChangeTime", 24);
            AssertAbiOffset<FILE_BASIC_INFO>("FileAttributes", 32);
            AssertAbiSize<FILE_STANDARD_INFO>(24);
            AssertAbiOffset<FILE_STANDARD_INFO>("AllocationSize", 0);
            AssertAbiOffset<FILE_STANDARD_INFO>("EndOfFile", 8);
            AssertAbiOffset<FILE_STANDARD_INFO>("NumberOfLinks", 16);
            AssertAbiOffset<FILE_STANDARD_INFO>("DeletePending", 20);
            AssertAbiOffset<FILE_STANDARD_INFO>("Directory", 21);
            AssertAbiSize<FILE_ATTRIBUTE_TAG_INFO>(8);
            AssertAbiOffset<FILE_ATTRIBUTE_TAG_INFO>("FileAttributes", 0);
            AssertAbiOffset<FILE_ATTRIBUTE_TAG_INFO>("ReparseTag", 4);
            AssertAbiSize<FILE_ID_128>(16);
            AssertAbiOffset<FILE_ID_128>("Identifier", 0);
            AssertAbiSize<FILE_ID_INFO>(24);
            AssertAbiOffset<FILE_ID_INFO>("VolumeSerialNumber", 0);
            AssertAbiOffset<FILE_ID_INFO>("FileId", 8);
            AssertAbiSize<FILE_DISPOSITION_INFO>(1);
            AssertAbiOffset<FILE_DISPOSITION_INFO>("DeleteFile", 0);
            AssertAbiSize<UNICODE_STRING>(16);
            AssertAbiOffset<UNICODE_STRING>("Length", 0);
            AssertAbiOffset<UNICODE_STRING>("MaximumLength", 2);
            AssertAbiOffset<UNICODE_STRING>("Buffer", 8);
            AssertAbiSize<OBJECT_ATTRIBUTES>(48);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("Length", 0);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("RootDirectory", 8);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("ObjectName", 16);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("Attributes", 24);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("SecurityDescriptor", 32);
            AssertAbiOffset<OBJECT_ATTRIBUTES>("SecurityQualityOfService", 40);
            AssertAbiSize<IO_STATUS_BLOCK>(16);
            AssertAbiOffset<IO_STATUS_BLOCK>("Status", 0);
            AssertAbiOffset<IO_STATUS_BLOCK>("Information", 8);
            AssertAbiSize<SID_AND_ATTRIBUTES>(16);
            AssertAbiOffset<SID_AND_ATTRIBUTES>("Sid", 0);
            AssertAbiOffset<SID_AND_ATTRIBUTES>("Attributes", 8);
            AssertAbiSize<TOKEN_GROUPS_ONE>(24);
            AssertAbiOffset<TOKEN_GROUPS_ONE>("GroupCount", 0);
            AssertAbiOffset<TOKEN_GROUPS_ONE>("Groups", 8);
            AssertAbiSize<LUID>(8);
            AssertAbiOffset<LUID>("LowPart", 0);
            AssertAbiOffset<LUID>("HighPart", 4);
            AssertAbiSize<LUID_AND_ATTRIBUTES>(12);
            AssertAbiOffset<LUID_AND_ATTRIBUTES>("Luid", 0);
            AssertAbiOffset<LUID_AND_ATTRIBUTES>("Attributes", 8);
            AssertAbiSize<TOKEN_PRIVILEGES_ONE>(16);
            AssertAbiOffset<TOKEN_PRIVILEGES_ONE>("PrivilegeCount", 0);
            AssertAbiOffset<TOKEN_PRIVILEGES_ONE>("Privileges", 4);
            AssertAbiSize<TOKEN_STATISTICS>(56);
            AssertAbiOffset<TOKEN_STATISTICS>("TokenId", 0);
            AssertAbiOffset<TOKEN_STATISTICS>("AuthenticationId", 8);
            AssertAbiOffset<TOKEN_STATISTICS>("ExpirationTime", 16);
            AssertAbiOffset<TOKEN_STATISTICS>("TokenType", 24);
            AssertAbiOffset<TOKEN_STATISTICS>("ImpersonationLevel", 28);
            AssertAbiOffset<TOKEN_STATISTICS>("DynamicCharged", 32);
            AssertAbiOffset<TOKEN_STATISTICS>("DynamicAvailable", 36);
            AssertAbiOffset<TOKEN_STATISTICS>("GroupCount", 40);
            AssertAbiOffset<TOKEN_STATISTICS>("PrivilegeCount", 44);
            AssertAbiOffset<TOKEN_STATISTICS>("ModifiedId", 48);
            AssertAbiSize<PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER>(16);
            AssertAbiOffset<PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER>("NumberOfHandles", 0);
            AssertAbiOffset<PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER>("Reserved", 8);
            AssertAbiSize<PROCESS_HANDLE_TABLE_ENTRY_INFO>(40);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("HandleValue", 0);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("HandleCount", 8);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("PointerCount", 16);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("GrantedAccess", 24);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("ObjectTypeIndex", 28);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("HandleAttributes", 32);
            AssertAbiOffset<PROCESS_HANDLE_TABLE_ENTRY_INFO>("Reserved", 36);
            AssertAbiSize<FILETIME>(8);
            AssertAbiOffset<FILETIME>("Low", 0);
            AssertAbiOffset<FILETIME>("High", 4);
            AssertAbiSize<RM_UNIQUE_PROCESS>(12);
            AssertAbiOffset<RM_UNIQUE_PROCESS>("ProcessId", 0);
            AssertAbiOffset<RM_UNIQUE_PROCESS>("ProcessStartTime", 4);
            AssertAbiSize<RM_PROCESS_INFO>(668);
            AssertAbiOffset<RM_PROCESS_INFO>("Process", 0);
            AssertAbiOffset<RM_PROCESS_INFO>("AppName", 12);
            AssertAbiOffset<RM_PROCESS_INFO>("ServiceShortName", 524);
            AssertAbiOffset<RM_PROCESS_INFO>("ApplicationType", 652);
            AssertAbiOffset<RM_PROCESS_INFO>("AppStatus", 656);
            AssertAbiOffset<RM_PROCESS_INFO>("TerminalServicesSessionId", 660);
            AssertAbiOffset<RM_PROCESS_INFO>("Restartable", 664);
            AssertAbiSize<GENERIC_MAPPING>(16);
            AssertAbiOffset<GENERIC_MAPPING>("GenericRead", 0);
            AssertAbiOffset<GENERIC_MAPPING>("GenericWrite", 4);
            AssertAbiOffset<GENERIC_MAPPING>("GenericExecute", 8);
            AssertAbiOffset<GENERIC_MAPPING>("GenericAll", 12);
            MethodInfo directoryQuery = typeof(Native).GetMethod(
                "NtQueryDirectoryFile",
                BindingFlags.NonPublic | BindingFlags.Static
            );
            if (directoryQuery == null || directoryQuery.GetParameters().Length != 11)
            {
                throw new InvalidOperationException(
                    "The NtQueryDirectoryFile import signature drifted."
                );
            }
            AssertU1Parameter(directoryQuery, 8);
            AssertU1Parameter(directoryQuery, 10);
        }

        private static void AssertPublicStaticMethod(
            string name,
            Type returnType,
            params Type[] parameterTypes
        )
        {
            MethodInfo method = typeof(Native).GetMethod(
                name,
                BindingFlags.Public | BindingFlags.Static,
                null,
                parameterTypes,
                null
            );
            if (method == null || method.ReturnType != returnType)
            {
                throw new InvalidOperationException(
                    String.Format("The frozen native export contract is absent for {0}.", name)
                );
            }
        }

        public static void AssertNativeBehaviorContract()
        {
            AssertNativeAbi();
            AssertPublicStaticMethod(
                "OpenNoFollow",
                typeof(SafeFileHandle),
                typeof(string),
                typeof(uint),
                typeof(uint)
            );
            AssertPublicStaticMethod(
                "OpenRelativeNoFollow",
                typeof(SafeFileHandle),
                typeof(SafeFileHandle),
                typeof(string),
                typeof(uint),
                typeof(uint),
                typeof(bool)
            );
            AssertPublicStaticMethod(
                "CreateRelativeNoFollow",
                typeof(SafeFileHandle),
                typeof(SafeFileHandle),
                typeof(string),
                typeof(uint),
                typeof(uint),
                typeof(bool)
            );
            AssertPublicStaticMethod(
                "TryOpenRelativeErrorCode",
                typeof(int),
                typeof(SafeFileHandle),
                typeof(string),
                typeof(uint),
                typeof(uint),
                typeof(bool)
            );
            AssertPublicStaticMethod(
                "ReadExactBytes",
                typeof(byte[]),
                typeof(SafeFileHandle),
                typeof(int)
            );
            AssertPublicStaticMethod(
                "InspectFile",
                typeof(FileEvidence),
                typeof(SafeFileHandle)
            );
            AssertPublicStaticMethod(
                "EnumerateDirectory",
                typeof(DirectoryEntryEvidence[]),
                typeof(SafeFileHandle)
            );

            ValidateRelativeName("controller.ps1");
            string[] rejectedNames = new string[]
            {
                "",
                ".",
                "..",
                "child\\leaf",
                "child/leaf",
                "C:leaf",
                "trailing.",
                "trailing ",
                "embedded\0null"
            };
            foreach (string rejectedName in rejectedNames)
            {
                bool rejected = false;
                try
                {
                    ValidateRelativeName(rejectedName);
                }
                catch (ArgumentException)
                {
                    rejected = true;
                }
                if (!rejected)
                {
                    throw new InvalidOperationException(
                        "The frozen retained-parent child-name rejection contract drifted."
                    );
                }
            }
        }

        private static void ValidateRelativeName(string name)
        {
            if (
                String.IsNullOrEmpty(name) ||
                name == "." ||
                name == ".." ||
                name.Length > 255 ||
                name.IndexOf('\0') >= 0 ||
                name.IndexOf('\\') >= 0 ||
                name.IndexOf('/') >= 0 ||
                name.IndexOf(':') >= 0 ||
                name.EndsWith(".", StringComparison.Ordinal) ||
                name.EndsWith(" ", StringComparison.Ordinal)
            )
            {
                throw new ArgumentException(
                    "A retained-parent operation requires one unambiguous child name.",
                    "name"
                );
            }
        }

        private static SafeFileHandle NtOpenOrCreateRelativeNoFollow(
            SafeFileHandle parent,
            string name,
            uint desiredAccess,
            uint shareMode,
            bool directory,
            uint disposition,
            UIntPtr expectedInformation
        )
        {
            if (parent == null || parent.IsInvalid || parent.IsClosed)
            {
                throw new ArgumentException("The retained parent handle is unavailable.", "parent");
            }
            ValidateRelativeName(name);
            IntPtr nameBuffer = IntPtr.Zero;
            IntPtr unicodeBuffer = IntPtr.Zero;
            bool parentRef = false;
            SafeFileHandle result = null;
            try
            {
                parent.DangerousAddRef(ref parentRef);
                nameBuffer = Marshal.StringToHGlobalUni(name);
                UNICODE_STRING unicodeName = new UNICODE_STRING
                {
                    Length = checked((ushort)(name.Length * 2)),
                    MaximumLength = checked((ushort)(name.Length * 2)),
                    Buffer = nameBuffer
                };
                unicodeBuffer = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(UNICODE_STRING)));
                Marshal.StructureToPtr(unicodeName, unicodeBuffer, false);
                OBJECT_ATTRIBUTES attributes = new OBJECT_ATTRIBUTES
                {
                    Length = (uint)Marshal.SizeOf(typeof(OBJECT_ATTRIBUTES)),
                    RootDirectory = parent.DangerousGetHandle(),
                    ObjectName = unicodeBuffer,
                    Attributes = 0x00000040,
                    SecurityDescriptor = IntPtr.Zero,
                    SecurityQualityOfService = IntPtr.Zero
                };
                IO_STATUS_BLOCK io;
                uint options = 0x00200000 | FILE_SYNCHRONOUS_IO_NONALERT |
                    (directory ? 0x00000001u : 0x00000040u);
                int status = NtCreateFile(
                    out result,
                    desiredAccess | SYNCHRONIZE,
                    ref attributes,
                    out io,
                    IntPtr.Zero,
                    0x00000080,
                    shareMode,
                    disposition,
                    options,
                    IntPtr.Zero,
                    0
                );
                if (status < 0)
                {
                    int error = unchecked((int)RtlNtStatusToDosError(status));
                    if (result != null) result.Dispose();
                    throw new Win32Exception(error, "NtCreateFile retained-parent operation failed.");
                }
                if (result == null || result.IsInvalid)
                {
                    if (result != null) result.Dispose();
                    throw new InvalidOperationException("NtCreateFile returned an invalid handle after success.");
                }
                if (io.Information != expectedInformation)
                {
                    result.Dispose();
                    throw new InvalidOperationException("NtCreateFile returned an unexpected create/open disposition.");
                }
                return result;
            }
            finally
            {
                if (unicodeBuffer != IntPtr.Zero) Marshal.FreeHGlobal(unicodeBuffer);
                if (nameBuffer != IntPtr.Zero) Marshal.FreeHGlobal(nameBuffer);
                if (parentRef) parent.DangerousRelease();
            }
        }

        public static SafeFileHandle OpenRelativeNoFollow(
            SafeFileHandle parent,
            string name,
            uint desiredAccess,
            uint shareMode,
            bool directory
        )
        {
            return NtOpenOrCreateRelativeNoFollow(
                parent,
                name,
                desiredAccess,
                shareMode,
                directory,
                1,
                new UIntPtr(1)
            );
        }

        public static SafeFileHandle CreateRelativeNoFollow(
            SafeFileHandle parent,
            string name,
            uint desiredAccess,
            uint shareMode,
            bool directory
        )
        {
            return NtOpenOrCreateRelativeNoFollow(
                parent,
                name,
                desiredAccess,
                shareMode,
                directory,
                2,
                new UIntPtr(2)
            );
        }

        public static int TryOpenRelativeErrorCode(
            SafeFileHandle parent,
            string name,
            uint desiredAccess,
            uint shareMode,
            bool directory
        )
        {
            SafeFileHandle handle = null;
            try
            {
                handle = OpenRelativeNoFollow(
                    parent,
                    name,
                    desiredAccess,
                    shareMode,
                    directory
                );
                return 0;
            }
            catch (Win32Exception error)
            {
                return error.NativeErrorCode;
            }
            finally
            {
                if (handle != null) handle.Dispose();
            }
        }

        public static bool ExistsNoFollow(string path)
        {
            SafeFileHandle handle = CreateFileW(
                path,
                0x00000080,
                0x00000007,
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                IntPtr.Zero
            );
            if (!handle.IsInvalid)
            {
                handle.Dispose();
                return true;
            }
            int error = Marshal.GetLastWin32Error();
            handle.Dispose();
            if (error == ERROR_FILE_NOT_FOUND || error == ERROR_PATH_NOT_FOUND)
            {
                return false;
            }
            throw new Win32Exception(error, "No-follow existence check failed.");
        }

        public static int TryOpenErrorCode(
            string path,
            uint desiredAccess,
            uint shareMode
        )
        {
            SafeFileHandle handle = CreateFileW(
                path,
                desiredAccess,
                shareMode,
                IntPtr.Zero,
                OPEN_EXISTING,
                FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT,
                IntPtr.Zero
            );
            if (!handle.IsInvalid)
            {
                handle.Dispose();
                return 0;
            }
            int error = Marshal.GetLastWin32Error();
            handle.Dispose();
            return error;
        }


        private static T QueryStruct<T>(
            SafeFileHandle handle,
            FILE_INFO_BY_HANDLE_CLASS informationClass
        ) where T : struct
        {
            int size = Marshal.SizeOf(typeof(T));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                if (!GetFileInformationByHandleEx(
                    handle,
                    informationClass,
                    buffer,
                    (uint)size
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                return (T)Marshal.PtrToStructure(buffer, typeof(T));
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        public static byte[] ReadExactBytes(
            SafeFileHandle handle,
            int maximumBytes
        )
        {
            if (handle == null)
            {
                throw new ArgumentNullException("handle");
            }
            if (handle.IsClosed || handle.IsInvalid)
            {
                throw new ArgumentException("The source handle is closed or invalid.", "handle");
            }
            if (maximumBytes < 1 || maximumBytes > MAX_EXACT_HANDLE_READ_BYTES)
            {
                throw new ArgumentOutOfRangeException(
                    "maximumBytes",
                    "The exact-read bound must be between 1 and 16777216 bytes."
                );
            }

            uint fileType = GetFileType(handle);
            if (fileType != FILE_TYPE_DISK)
            {
                throw new InvalidOperationException("The exact-read handle is not a disk file handle.");
            }

            FILE_STANDARD_INFO before = QueryStruct<FILE_STANDARD_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo
            );
            if (before.Directory)
            {
                throw new InvalidOperationException("The exact-read handle identifies a directory.");
            }
            if (before.DeletePending)
            {
                throw new InvalidOperationException("The exact-read handle is delete-pending.");
            }
            if (before.EndOfFile < 0 || before.EndOfFile > maximumBytes)
            {
                throw new InvalidOperationException("The exact-read file length exceeds its frozen bound.");
            }

            int expectedLength = checked((int)before.EndOfFile);
            byte[] result = new byte[expectedLength];
            bool referenceAdded = false;
            try
            {
                handle.DangerousAddRef(ref referenceAdded);
                using (SafeFileHandle borrowed = new SafeFileHandle(
                    handle.DangerousGetHandle(),
                    false
                ))
                using (FileStream stream = new FileStream(
                    borrowed,
                    FileAccess.Read,
                    4096,
                    false
                ))
                {
                    if (!stream.CanRead || !stream.CanSeek)
                    {
                        throw new InvalidOperationException(
                            "The exact-read handle is not a seekable readable disk file."
                        );
                    }
                    stream.Position = 0;
                    int offset = 0;
                    while (offset < expectedLength)
                    {
                        int count = stream.Read(result, offset, expectedLength - offset);
                        if (count <= 0)
                        {
                            throw new EndOfStreamException(
                                "The exact-read source reached EOF before its bound length."
                            );
                        }
                        offset += count;
                    }
                    if (stream.ReadByte() != -1)
                    {
                        throw new InvalidOperationException(
                            "The exact-read source grew beyond its bound length during the read."
                        );
                    }
                }
            }
            finally
            {
                if (referenceAdded)
                {
                    handle.DangerousRelease();
                }
            }

            FILE_STANDARD_INFO after = QueryStruct<FILE_STANDARD_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo
            );
            if (
                after.Directory
                || after.DeletePending
                || after.EndOfFile != before.EndOfFile
                || after.AllocationSize != before.AllocationSize
            )
            {
                throw new InvalidOperationException(
                    "The exact-read source metadata changed during the bounded read."
                );
            }
            return result;
        }

        public static FileEvidence InspectFile(SafeFileHandle handle)
        {
            FILE_BASIC_INFO basic = QueryStruct<FILE_BASIC_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileBasicInfo
            );
            FILE_STANDARD_INFO standard = QueryStruct<FILE_STANDARD_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo
            );
            FILE_ATTRIBUTE_TAG_INFO tag = QueryStruct<FILE_ATTRIBUTE_TAG_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileAttributeTagInfo
            );
            FILE_ID_INFO id = QueryStruct<FILE_ID_INFO>(
                handle,
                FILE_INFO_BY_HANDLE_CLASS.FileIdInfo
            );
            StringBuilder path = new StringBuilder(1024);
            uint length = GetFinalPathNameByHandleW(handle, path, (uint)path.Capacity, 0x1);
            if (length == 0)
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            if (length >= path.Capacity)
            {
                throw new InvalidOperationException("The final GUID path exceeded the fixed buffer.");
            }
            return new FileEvidence
            {
                FinalPath = path.ToString(),
                VolumeSerialNumber = id.VolumeSerialNumber,
                FileIdHex = ToHex(id.FileId.Identifier),
                AllocationSize = standard.AllocationSize,
                Length = standard.EndOfFile,
                LinkCount = standard.NumberOfLinks,
                DeletePending = standard.DeletePending,
                IsDirectory = standard.Directory,
                Attributes = tag.FileAttributes,
                ReparseTag = tag.ReparseTag,
                CreationTime = basic.CreationTime,
                LastAccessTime = basic.LastAccessTime,
                LastWriteTime = basic.LastWriteTime,
                ChangeTime = basic.ChangeTime
            };
        }

        public static DirectoryEntryEvidence[] EnumerateDirectory(
            SafeFileHandle handle
        )
        {
            if (handle == null || handle.IsInvalid || handle.IsClosed)
            {
                throw new ArgumentException(
                    "The directory-enumeration handle is unavailable.",
                    "handle"
                );
            }
            const int bufferSize = 4096;
            const int fileNameOffset = 104;
            IntPtr buffer = Marshal.AllocHGlobal(bufferSize);
            List<DirectoryEntryEvidence> results =
                new List<DirectoryEntryEvidence>();
            bool restart = true;
            try
            {
                while (true)
                {
                    IO_STATUS_BLOCK io;
                    int status = NtQueryDirectoryFile(
                        handle,
                        IntPtr.Zero,
                        IntPtr.Zero,
                        IntPtr.Zero,
                        out io,
                        buffer,
                        (uint)bufferSize,
                        NT_FILE_INFORMATION_CLASS.FileIdBothDirectoryInformation,
                        true,
                        IntPtr.Zero,
                        restart
                    );
                    restart = false;
                    if (status == STATUS_NO_MORE_FILES)
                    {
                        break;
                    }
                    if (status != 0)
                    {
                        throw new Win32Exception(
                            unchecked((int)RtlNtStatusToDosError(status)),
                            String.Format(
                                "Bounded native non-recursive directory enumeration failed with NTSTATUS 0x{0:X8}.",
                                unchecked((uint)status)
                            )
                        );
                    }
                    ulong returnedBytes = io.Information.ToUInt64();
                    if (
                        returnedBytes < fileNameOffset
                        || returnedBytes > bufferSize
                    )
                    {
                        throw new InvalidOperationException(
                            "The bounded native directory record length was invalid."
                        );
                    }
                    int nextOffset = Marshal.ReadInt32(buffer, 0);
                    if (nextOffset != 0)
                    {
                        throw new InvalidOperationException(
                            "A single-entry directory query returned a chained record."
                        );
                    }
                    long length = Marshal.ReadInt64(buffer, 40);
                    long allocationSize = Marshal.ReadInt64(buffer, 48);
                    uint attributes = unchecked((uint)Marshal.ReadInt32(buffer, 56));
                    int nameLength = Marshal.ReadInt32(buffer, 60);
                    uint eaSize = unchecked((uint)Marshal.ReadInt32(buffer, 64));
                    long fileId = Marshal.ReadInt64(buffer, 96);
                    if (
                        nameLength < 0
                        || (nameLength & 1) != 0
                        || (ulong)(fileNameOffset + nameLength) > returnedBytes
                    )
                    {
                        throw new InvalidOperationException(
                            "The bounded native directory name length was invalid."
                        );
                    }
                    string name = Marshal.PtrToStringUni(
                        new IntPtr(buffer.ToInt64() + fileNameOffset),
                        nameLength / 2
                    );
                    if (name != "." && name != "..")
                    {
                        byte[] fullFileId = new byte[16];
                        byte[] lowFileId = BitConverter.GetBytes(fileId);
                        Buffer.BlockCopy(lowFileId, 0, fullFileId, 0, lowFileId.Length);
                        results.Add(new DirectoryEntryEvidence
                        {
                            Name = name,
                            FileIdHex = ToHex(fullFileId),
                            Length = length,
                            AllocationSize = allocationSize,
                            Attributes = attributes,
                            ReparseTag = (attributes & 0x00000400) != 0 ? eaSize : 0,
                            IsDirectory = (attributes & 0x00000010) != 0
                        });
                    }
                }
                return results.ToArray();
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static byte[] GetObservableSecurityDescriptor(SafeFileHandle handle)
        {
            uint required;
            GetKernelObjectSecurity(
                handle,
                OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                    DACL_SECURITY_INFORMATION,
                null,
                0,
                out required
            );
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError, "Security descriptor sizing failed.");
            }
            byte[] binary = new byte[required];
            if (!GetKernelObjectSecurity(
                handle,
                OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                    DACL_SECURITY_INFORMATION,
                binary,
                (uint)binary.Length,
                out required
            ))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            return binary;
        }

        public static SecurityEvidence InspectSecurity(SafeFileHandle handle)
        {
            byte[] binary = GetObservableSecurityDescriptor(handle);
            RawSecurityDescriptor descriptor = new RawSecurityDescriptor(binary, 0);
            byte[] dacl = new byte[descriptor.DiscretionaryAcl.BinaryLength];
            descriptor.DiscretionaryAcl.GetBinaryForm(dacl, 0);
            List<AceEvidence> aces = new List<AceEvidence>();
            foreach (GenericAce genericAce in descriptor.DiscretionaryAcl)
            {
                KnownAce known = genericAce as KnownAce;
                aces.Add(new AceEvidence
                {
                    Sid = known == null || known.SecurityIdentifier == null ?
                        null : known.SecurityIdentifier.Value,
                    Mask = known == null ? 0 : known.AccessMask,
                    AceFlags = (int)genericAce.AceFlags,
                    AceType = genericAce.AceType.ToString(),
                    Inherited = (genericAce.AceFlags & AceFlags.Inherited) != 0
                });
            }
            string owner = descriptor.Owner == null ? null : descriptor.Owner.Value;
            string group = descriptor.Group == null ? null : descriptor.Group.Value;
            int control = (int)descriptor.ControlFlags;
            string daclHex = ToHex(dacl);
            string observable = String.Join("\n", new string[]
            {
                owner ?? "",
                group ?? "",
                control.ToString(System.Globalization.CultureInfo.InvariantCulture),
                daclHex
            });
            return new SecurityEvidence
            {
                OwnerSid = owner,
                GroupSid = group,
                Control = control,
                DaclHex = daclHex,
                Sddl = descriptor.GetSddlForm(
                    AccessControlSections.Owner |
                    AccessControlSections.Group |
                    AccessControlSections.Access
                ),
                ObservableHashSha256 = HashUtf8(observable),
                Aces = aces.ToArray()
            };
        }

        public static SecurityEvidence ExpectedRootSecurity(string custodianSid)
        {
            RawSecurityDescriptor descriptor = BuildRootDescriptor(custodianSid);
            byte[] binary = new byte[descriptor.BinaryLength];
            descriptor.GetBinaryForm(binary, 0);
            RawSecurityDescriptor roundTrip = new RawSecurityDescriptor(binary, 0);
            byte[] dacl = new byte[roundTrip.DiscretionaryAcl.BinaryLength];
            roundTrip.DiscretionaryAcl.GetBinaryForm(dacl, 0);
            List<AceEvidence> aces = new List<AceEvidence>();
            foreach (GenericAce genericAce in roundTrip.DiscretionaryAcl)
            {
                KnownAce known = genericAce as KnownAce;
                aces.Add(new AceEvidence
                {
                    Sid = known == null ? null : known.SecurityIdentifier.Value,
                    Mask = known == null ? 0 : known.AccessMask,
                    AceFlags = (int)genericAce.AceFlags,
                    AceType = genericAce.AceType.ToString(),
                    Inherited = (genericAce.AceFlags & AceFlags.Inherited) != 0
                });
            }
            return new SecurityEvidence
            {
                OwnerSid = null,
                GroupSid = null,
                Control = (int)roundTrip.ControlFlags,
                DaclHex = ToHex(dacl),
                Sddl = roundTrip.GetSddlForm(AccessControlSections.Access),
                ObservableHashSha256 = HashUtf8(ToHex(dacl)),
                Aces = aces.ToArray()
            };
        }

        private static RawSecurityDescriptor BuildRootDescriptor(string custodianSid)
        {
            string sddl = String.Format(
                "D:P(A;;0x001F01FF;;;SY)(A;;0x001F01FF;;;BA)(A;;0x001200A9;;;{0})",
                custodianSid
            );
            return new RawSecurityDescriptor(sddl);
        }

        private static RawSecurityDescriptor BuildFixtureDescriptor(
            string custodianSid,
            uint custodianMask,
            bool protectedDacl
        )
        {
            string sddl = String.Format(
                System.Globalization.CultureInfo.InvariantCulture,
                "D:{0}(A;OICI;0x001F01FF;;;SY)(A;OICI;0x001F01FF;;;BA)" +
                    "(A;OICI;0x{1:X8};;;{2})",
                protectedDacl ? "P" : "",
                custodianMask,
                custodianSid
            );
            return new RawSecurityDescriptor(sddl);
        }

        public static void SetRootPreventionDacl(
            SafeFileHandle handle,
            string custodianSid
        )
        {
            RawSecurityDescriptor descriptor = BuildRootDescriptor(custodianSid);
            byte[] binary = new byte[descriptor.BinaryLength];
            descriptor.GetBinaryForm(binary, 0);
            if (!SetKernelObjectSecurity(
                handle,
                DACL_SECURITY_INFORMATION | PROTECTED_DACL_SECURITY_INFORMATION,
                binary
            ))
            {
                throw new Win32Exception(
                    Marshal.GetLastWin32Error(),
                    "SetKernelObjectSecurity DACL-only operation failed."
                );
            }
        }

        public static void SetFixtureDacl(
            SafeFileHandle handle,
            string custodianSid,
            uint custodianMask,
            bool protectedDacl
        )
        {
            RawSecurityDescriptor descriptor = BuildFixtureDescriptor(
                custodianSid,
                custodianMask,
                protectedDacl
            );
            byte[] binary = new byte[descriptor.BinaryLength];
            descriptor.GetBinaryForm(binary, 0);
            uint protection = protectedDacl ?
                PROTECTED_DACL_SECURITY_INFORMATION :
                UNPROTECTED_DACL_SECURITY_INFORMATION;
            if (!SetKernelObjectSecurity(
                handle,
                DACL_SECURITY_INFORMATION | protection,
                binary
            ))
            {
                throw new Win32Exception(
                    Marshal.GetLastWin32Error(),
                    "Fixture handle-bound DACL-only operation failed."
                );
            }
        }

        public static void SetFixturePropagatingDacl(
            SafeFileHandle handle,
            string custodianSid,
            uint custodianMask
        )
        {
            RawSecurityDescriptor descriptor = BuildFixtureDescriptor(
                custodianSid,
                custodianMask,
                false
            );
            byte[] binaryDacl = new byte[descriptor.DiscretionaryAcl.BinaryLength];
            descriptor.DiscretionaryAcl.GetBinaryForm(binaryDacl, 0);
            IntPtr dacl = Marshal.AllocHGlobal(binaryDacl.Length);
            try
            {
                Marshal.Copy(binaryDacl, 0, dacl, binaryDacl.Length);
                uint error = SetSecurityInfo(
                    handle,
                    SE_OBJECT_TYPE.SE_FILE_OBJECT,
                    DACL_SECURITY_INFORMATION | UNPROTECTED_DACL_SECURITY_INFORMATION,
                    IntPtr.Zero,
                    IntPtr.Zero,
                    dacl,
                    IntPtr.Zero
                );
                if (error != 0)
                {
                    throw new Win32Exception(
                        unchecked((int)error),
                        "Fixture handle-bound propagating DACL-only operation failed."
                    );
                }
            }
            finally
            {
                Marshal.FreeHGlobal(dacl);
            }
        }

        public static void SetDeleteDisposition(SafeFileHandle handle)
        {
            FILE_DISPOSITION_INFO disposition = new FILE_DISPOSITION_INFO
            {
                DeleteFile = true
            };
            int size = Marshal.SizeOf(typeof(FILE_DISPOSITION_INFO));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                Marshal.StructureToPtr(disposition, buffer, false);
                if (!SetFileInformationByHandle(
                    handle,
                    FILE_INFO_BY_HANDLE_CLASS.FileDispositionInfo,
                    buffer,
                    (uint)size
                ))
                {
                    throw new Win32Exception(
                        Marshal.GetLastWin32Error(),
                        "FileDispositionInfo deletion failed."
                    );
                }
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        public static bool HasCurrentAccess(SafeFileHandle handle, uint desiredAccess)
        {
            byte[] descriptor = GetObservableSecurityDescriptor(handle);
            GCHandle pinned = GCHandle.Alloc(descriptor, GCHandleType.Pinned);
            IntPtr processToken = IntPtr.Zero;
            IntPtr impersonationToken = IntPtr.Zero;
            IntPtr privilegeSet = IntPtr.Zero;
            try
            {
                if (!OpenProcessToken(
                    GetCurrentProcess(),
                    TOKEN_QUERY | TOKEN_DUPLICATE,
                    out processToken
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                if (!DuplicateToken(processToken, 2, out impersonationToken))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                GENERIC_MAPPING mapping = new GENERIC_MAPPING
                {
                    GenericRead = 0x00120089,
                    GenericWrite = 0x00120116,
                    GenericExecute = 0x001200A0,
                    GenericAll = 0x001F01FF
                };
                uint mapped = desiredAccess;
                MapGenericMask(ref mapped, ref mapping);
                uint privilegeSetLength = 4096;
                privilegeSet = Marshal.AllocHGlobal((int)privilegeSetLength);
                uint granted;
                bool status;
                if (!AccessCheck(
                    pinned.AddrOfPinnedObject(),
                    impersonationToken,
                    mapped,
                    ref mapping,
                    privilegeSet,
                    ref privilegeSetLength,
                    out granted,
                    out status
                ))
                {
                    int error = Marshal.GetLastWin32Error();
                    if (error == ERROR_INSUFFICIENT_BUFFER)
                    {
                        throw new InvalidOperationException(
                            "The fixed AccessCheck privilege buffer was insufficient."
                        );
                    }
                    throw new Win32Exception(error);
                }
                return status && (granted & mapped) == mapped;
            }
            finally
            {
                if (privilegeSet != IntPtr.Zero) Marshal.FreeHGlobal(privilegeSet);
                if (impersonationToken != IntPtr.Zero) CloseHandle(impersonationToken);
                if (processToken != IntPtr.Zero) CloseHandle(processToken);
                if (pinned.IsAllocated) pinned.Free();
            }
        }

        private static byte[] GetTokenBuffer(
            IntPtr token,
            TOKEN_INFORMATION_CLASS informationClass
        )
        {
            uint required;
            GetTokenInformation(token, informationClass, IntPtr.Zero, 0, out required);
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError, "Token information sizing failed.");
            }
            IntPtr buffer = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(
                    token,
                    informationClass,
                    buffer,
                    required,
                    out required
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                byte[] result = new byte[required];
                Marshal.Copy(buffer, result, 0, (int)required);
                return result;
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static string SidToString(IntPtr sid)
        {
            IntPtr text;
            if (!ConvertSidToStringSidW(sid, out text))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            try
            {
                return Marshal.PtrToStringUni(text);
            }
            finally
            {
                LocalFree(text);
            }
        }

        private static string GetTokenSid(IntPtr token, TOKEN_INFORMATION_CLASS cls)
        {
            uint required;
            GetTokenInformation(token, cls, IntPtr.Zero, 0, out required);
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError);
            }
            IntPtr buffer = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(token, cls, buffer, required, out required))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                SID_AND_ATTRIBUTES value = (SID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                    buffer,
                    typeof(SID_AND_ATTRIBUTES)
                );
                return SidToString(value.Sid);
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static int GetTokenInt(IntPtr token, TOKEN_INFORMATION_CLASS cls)
        {
            uint required;
            IntPtr buffer = Marshal.AllocHGlobal(4);
            try
            {
                if (!GetTokenInformation(token, cls, buffer, 4, out required))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                return Marshal.ReadInt32(buffer);
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static Dictionary<string, uint> GetTokenGroups(IntPtr token)
        {
            uint required;
            GetTokenInformation(
                token,
                TOKEN_INFORMATION_CLASS.TokenGroups,
                IntPtr.Zero,
                0,
                out required
            );
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError);
            }
            IntPtr buffer = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenGroups,
                    buffer,
                    required,
                    out required
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                uint count = (uint)Marshal.ReadInt32(buffer);
                int offset = (int)Marshal.OffsetOf(
                    typeof(TOKEN_GROUPS_ONE),
                    "Groups"
                );
                int stride = Marshal.SizeOf(typeof(SID_AND_ATTRIBUTES));
                Dictionary<string, uint> groups = new Dictionary<string, uint>(
                    StringComparer.OrdinalIgnoreCase
                );
                for (uint index = 0; index < count; index++)
                {
                    IntPtr pointer = new IntPtr(buffer.ToInt64() + offset + index * stride);
                    SID_AND_ATTRIBUTES item = (SID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                        pointer,
                        typeof(SID_AND_ATTRIBUTES)
                    );
                    groups[SidToString(item.Sid)] = item.Attributes;
                }
                return groups;
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static Dictionary<string, uint> GetTokenPrivileges(IntPtr token)
        {
            uint required;
            GetTokenInformation(
                token,
                TOKEN_INFORMATION_CLASS.TokenPrivileges,
                IntPtr.Zero,
                0,
                out required
            );
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != 122)
            {
                throw new Win32Exception(firstError);
            }
            IntPtr buffer = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenPrivileges,
                    buffer,
                    required,
                    out required
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                uint count = (uint)Marshal.ReadInt32(buffer);
                int offset = (int)Marshal.OffsetOf(
                    typeof(TOKEN_PRIVILEGES_ONE),
                    "Privileges"
                );
                int stride = Marshal.SizeOf(typeof(LUID_AND_ATTRIBUTES));
                Dictionary<string, uint> privileges = new Dictionary<string, uint>(
                    StringComparer.Ordinal
                );
                for (uint index = 0; index < count; index++)
                {
                    IntPtr pointer = new IntPtr(buffer.ToInt64() + offset + index * stride);
                    LUID_AND_ATTRIBUTES item = (LUID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                        pointer,
                        typeof(LUID_AND_ATTRIBUTES)
                    );
                    uint nameLength = 0;
                    LookupPrivilegeNameW(null, ref item.Luid, null, ref nameLength);
                    StringBuilder name = new StringBuilder((int)nameLength + 1);
                    if (!LookupPrivilegeNameW(null, ref item.Luid, name, ref nameLength))
                    {
                        throw new Win32Exception(Marshal.GetLastWin32Error());
                    }
                    privileges[name.ToString()] = item.Attributes;
                }
                return privileges;
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static TOKEN_STATISTICS GetTokenStatistics(IntPtr token)
        {
            uint required;
            int size = Marshal.SizeOf(typeof(TOKEN_STATISTICS));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                if (!GetTokenInformation(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenStatistics,
                    buffer,
                    (uint)size,
                    out required
                ))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                return (TOKEN_STATISTICS)Marshal.PtrToStructure(
                    buffer,
                    typeof(TOKEN_STATISTICS)
                );
            }
            finally
            {
                Marshal.FreeHGlobal(buffer);
            }
        }

        private static TokenEvidence InspectToken(
            IntPtr process,
            int processId,
            bool includeImage
        )
        {
            IntPtr token;
            if (!OpenProcessToken(process, TOKEN_QUERY, out token))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error());
            }
            try
            {
                string imageName = null;
                string imageHash = null;
                string imageBasename = null;
                long creationTicks = 0;
                if (includeImage)
                {
                    StringBuilder image = new StringBuilder(32768);
                    uint imageLength = (uint)image.Capacity;
                    if (!QueryFullProcessImageNameW(process, 0, image, ref imageLength))
                    {
                        throw new Win32Exception(Marshal.GetLastWin32Error());
                    }
                    imageName = image.ToString();
                    imageHash = HashUtf8(imageName);
                    imageBasename = Path.GetFileName(imageName);
                    FILETIME creation;
                    FILETIME exit;
                    FILETIME kernel;
                    FILETIME user;
                    if (!GetProcessTimes(process, out creation, out exit, out kernel, out user))
                    {
                        throw new Win32Exception(Marshal.GetLastWin32Error());
                    }
                    creationTicks = ((long)creation.High << 32) | creation.Low;
                }

                string userSid = GetTokenSid(token, TOKEN_INFORMATION_CLASS.TokenUser);
                int elevation = GetTokenInt(token, TOKEN_INFORMATION_CLASS.TokenElevation);
                int elevationType = GetTokenInt(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenElevationType
                );
                string integritySid = GetTokenSid(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenIntegrityLevel
                );
                string[] integrityParts = integritySid.Split('-');
                int integrityRid = Int32.Parse(
                    integrityParts[integrityParts.Length - 1],
                    System.Globalization.CultureInfo.InvariantCulture
                );
                int mandatoryPolicy = GetTokenInt(
                    token,
                    TOKEN_INFORMATION_CLASS.TokenMandatoryPolicy
                );
                Dictionary<string, uint> groups = GetTokenGroups(token);
                uint adminAttributes;
                bool adminPresent = groups.TryGetValue("S-1-5-32-544", out adminAttributes);
                Dictionary<string, uint> privileges = GetTokenPrivileges(token);
                List<PrivilegeEvidence> relevant = new List<PrivilegeEvidence>();
                foreach (string name in RelevantPrivilegeNames)
                {
                    uint attributes;
                    bool present = privileges.TryGetValue(name, out attributes);
                    relevant.Add(new PrivilegeEvidence
                    {
                        Name = name,
                        Present = present,
                        Enabled = present && (attributes & SE_PRIVILEGE_ENABLED) != 0,
                        EnabledByDefault = present &&
                            (attributes & SE_PRIVILEGE_ENABLED_BY_DEFAULT) != 0,
                        Removed = present && (attributes & SE_PRIVILEGE_REMOVED) != 0
                    });
                }
                TOKEN_STATISTICS statistics = GetTokenStatistics(token);
                return new TokenEvidence
                {
                    ProcessId = processId,
                    ProcessCreationTime = creationTicks,
                    ImageBasename = imageBasename,
                    ImagePathSha256 = imageHash,
                    UserSid = userSid,
                    Elevated = elevation != 0,
                    ElevationType = elevationType == 1 ? "Default" :
                        (elevationType == 2 ? "Full" :
                            (elevationType == 3 ? "Limited" : "Unknown")),
                    IntegritySid = integritySid,
                    IntegrityRid = integrityRid,
                    MandatoryPolicy = mandatoryPolicy,
                    AdministratorsPresent = adminPresent,
                    AdministratorsEnabled = adminPresent &&
                        (adminAttributes & SE_GROUP_ENABLED) != 0 &&
                        (adminAttributes & SE_GROUP_USE_FOR_DENY_ONLY) == 0,
                    AdministratorsDenyOnly = adminPresent &&
                        (adminAttributes & SE_GROUP_USE_FOR_DENY_ONLY) != 0,
                    LogonLuid = String.Format(
                        "{0:X8}:{1:X8}",
                        statistics.AuthenticationId.HighPart,
                        statistics.AuthenticationId.LowPart
                    ),
                    RelevantPrivileges = relevant.ToArray()
                };
            }
            finally
            {
                CloseHandle(token);
            }
        }

        public static TokenEvidence InspectCurrentToken()
        {
            return InspectToken(GetCurrentProcess(), Process.GetCurrentProcess().Id, true);
        }

        public static TokenEvidence InspectProcessToken(int processId)
        {
            IntPtr process = OpenProcess(
                PROCESS_QUERY_LIMITED_INFORMATION,
                false,
                (uint)processId
            );
            if (process == IntPtr.Zero)
            {
                throw new Win32Exception(
                    Marshal.GetLastWin32Error(),
                    "The selected process could not be opened for limited metadata."
                );
            }
            try
            {
                return InspectToken(process, processId, true);
            }
            finally
            {
                CloseHandle(process);
            }
        }

        private static string HandleValueToHex(IntPtr handleValue)
        {
            if (IntPtr.Size == 8)
            {
                return unchecked((ulong)handleValue.ToInt64()).ToString("X16");
            }
            return unchecked((uint)handleValue.ToInt32()).ToString("X8");
        }

        private static PROCESS_HANDLE_TABLE_ENTRY_INFO[] QueryProcessHandleEntries(
            IntPtr process
        )
        {
            IntPtr snapshot = IntPtr.Zero;
            try
            {
                int bufferSize = 65536;
                uint returnedLength = 0;
                while (true)
                {
                    if (snapshot != IntPtr.Zero)
                    {
                        Marshal.FreeHGlobal(snapshot);
                        snapshot = IntPtr.Zero;
                    }
                    snapshot = Marshal.AllocHGlobal(bufferSize);
                    int status = NtQueryInformationProcess(
                        process,
                        PROCESS_HANDLE_INFORMATION,
                        snapshot,
                        (uint)bufferSize,
                        out returnedLength
                    );
                    if (status == 0)
                    {
                        break;
                    }
                    if (
                        status != STATUS_INFO_LENGTH_MISMATCH &&
                        status != STATUS_BUFFER_TOO_SMALL
                    )
                    {
                        throw new Win32Exception(
                            (int)RtlNtStatusToDosError(status),
                            "The bounded selected-process handle snapshot failed."
                        );
                    }
                    long requested = Math.Max(
                        (long)bufferSize * 2,
                        (long)returnedLength + 4096
                    );
                    if (requested > MAX_PROCESS_HANDLE_SNAPSHOT_BYTES)
                    {
                        throw new InvalidOperationException(
                            "The selected-process handle snapshot exceeded its fixed byte bound."
                        );
                    }
                    bufferSize = (int)requested;
                }

                int headerSize = Marshal.SizeOf(
                    typeof(PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)
                );
                int entrySize = Marshal.SizeOf(
                    typeof(PROCESS_HANDLE_TABLE_ENTRY_INFO)
                );
                PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER header =
                    (PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)Marshal.PtrToStructure(
                        snapshot,
                        typeof(PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)
                    );
                ulong handleCount = header.NumberOfHandles.ToUInt64();
                ulong requiredBytes = (ulong)headerSize +
                    handleCount * (ulong)entrySize;
                if (
                    requiredBytes > (ulong)bufferSize ||
                    handleCount > (ulong)Int32.MaxValue
                )
                {
                    throw new InvalidOperationException(
                        "The selected-process handle snapshot record count was invalid."
                    );
                }
                PROCESS_HANDLE_TABLE_ENTRY_INFO[] entries =
                    new PROCESS_HANDLE_TABLE_ENTRY_INFO[(int)handleCount];
                for (int index = 0; index < entries.Length; index++)
                {
                    long entryOffset = headerSize + (long)index * entrySize;
                    entries[index] =
                        (PROCESS_HANDLE_TABLE_ENTRY_INFO)Marshal.PtrToStructure(
                            new IntPtr(snapshot.ToInt64() + entryOffset),
                            typeof(PROCESS_HANDLE_TABLE_ENTRY_INFO)
                        );
                }
                return entries;
            }
            finally
            {
                if (snapshot != IntPtr.Zero)
                {
                    Marshal.FreeHGlobal(snapshot);
                }
            }
        }

        public static uint GetCurrentProcessFileObjectTypeIndex(
            SafeFileHandle firstKnownFile,
            SafeFileHandle secondKnownFile
        )
        {
            if (
                firstKnownFile == null || firstKnownFile.IsInvalid ||
                secondKnownFile == null || secondKnownFile.IsInvalid
            )
            {
                throw new ArgumentException("Known File handles are invalid.");
            }
            SetLastError(0);
            uint firstType = GetFileType(firstKnownFile);
            int firstError = Marshal.GetLastWin32Error();
            SetLastError(0);
            uint secondType = GetFileType(secondKnownFile);
            int secondError = Marshal.GetLastWin32Error();
            if (
                firstType != FILE_TYPE_DISK || firstError != 0 ||
                secondType != FILE_TYPE_DISK || secondError != 0
            )
            {
                throw new InvalidOperationException(
                    "The known fixture handles are not exact disk File objects."
                );
            }
            IntPtr firstValue = firstKnownFile.DangerousGetHandle();
            IntPtr secondValue = secondKnownFile.DangerousGetHandle();
            PROCESS_HANDLE_TABLE_ENTRY_INFO[] entries =
                QueryProcessHandleEntries(GetCurrentProcess());
            int firstMatches = 0;
            int secondMatches = 0;
            uint firstIndex = 0;
            uint secondIndex = 0;
            foreach (PROCESS_HANDLE_TABLE_ENTRY_INFO entry in entries)
            {
                if (entry.HandleValue == firstValue)
                {
                    firstMatches++;
                    firstIndex = entry.ObjectTypeIndex;
                }
                if (entry.HandleValue == secondValue)
                {
                    secondMatches++;
                    secondIndex = entry.ObjectTypeIndex;
                }
            }
            if (
                firstMatches != 1 || secondMatches != 1 ||
                firstIndex == 0 || firstIndex != secondIndex
            )
            {
                throw new InvalidOperationException(
                    "The known fixture handles did not bind one global File object-type index."
                );
            }
            return firstIndex;
        }

        public static ProcessHandleSnapshotEvidence InspectProcessMutationHandles(
            int processId,
            long expectedProcessCreationTime,
            uint fileObjectTypeIndex,
            FileEvidence[] protectedObjects,
            string[] protectedObjectLabels
        )
        {
            if (
                protectedObjects == null ||
                protectedObjectLabels == null ||
                fileObjectTypeIndex == 0 ||
                protectedObjects.Length == 0 ||
                protectedObjects.Length != protectedObjectLabels.Length
            )
            {
                throw new ArgumentException("Protected handle identities are incomplete.");
            }
            IntPtr process = OpenProcess(
                PROCESS_QUERY_INFORMATION | PROCESS_QUERY_LIMITED_INFORMATION |
                    PROCESS_DUP_HANDLE,
                false,
                (uint)processId
            );
            if (process == IntPtr.Zero)
            {
                throw new Win32Exception(
                    Marshal.GetLastWin32Error(),
                    "The selected process could not be opened for its bounded handle snapshot."
                );
            }

            IntPtr snapshot = IntPtr.Zero;
            try
            {
                FILETIME creation;
                FILETIME exit;
                FILETIME kernel;
                FILETIME user;
                if (!GetProcessTimes(process, out creation, out exit, out kernel, out user))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                }
                long creationTicks = ((long)creation.High << 32) | creation.Low;
                if (creationTicks != expectedProcessCreationTime)
                {
                    throw new InvalidOperationException(
                        "The selected PID was reused before its handle snapshot."
                    );
                }

                int bufferSize = 65536;
                uint returnedLength = 0;
                while (true)
                {
                    if (snapshot != IntPtr.Zero)
                    {
                        Marshal.FreeHGlobal(snapshot);
                        snapshot = IntPtr.Zero;
                    }
                    snapshot = Marshal.AllocHGlobal(bufferSize);
                    int status = NtQueryInformationProcess(
                        process,
                        PROCESS_HANDLE_INFORMATION,
                        snapshot,
                        (uint)bufferSize,
                        out returnedLength
                    );
                    if (status == 0)
                    {
                        break;
                    }
                    if (
                        status != STATUS_INFO_LENGTH_MISMATCH &&
                        status != STATUS_BUFFER_TOO_SMALL
                    )
                    {
                        throw new Win32Exception(
                            (int)RtlNtStatusToDosError(status),
                            "The bounded selected-process handle snapshot failed."
                        );
                    }
                    long requested = Math.Max(
                        (long)bufferSize * 2,
                        (long)returnedLength + 4096
                    );
                    if (requested > MAX_PROCESS_HANDLE_SNAPSHOT_BYTES)
                    {
                        throw new InvalidOperationException(
                            "The selected-process handle snapshot exceeded its fixed byte bound."
                        );
                    }
                    bufferSize = (int)requested;
                }

                int headerSize = Marshal.SizeOf(
                    typeof(PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)
                );
                int entrySize = Marshal.SizeOf(
                    typeof(PROCESS_HANDLE_TABLE_ENTRY_INFO)
                );
                PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER header =
                    (PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)Marshal.PtrToStructure(
                        snapshot,
                        typeof(PROCESS_HANDLE_SNAPSHOT_INFORMATION_HEADER)
                    );
                ulong handleCount = header.NumberOfHandles.ToUInt64();
                ulong requiredBytes = (ulong)headerSize +
                    handleCount * (ulong)entrySize;
                if (requiredBytes > (ulong)bufferSize)
                {
                    throw new InvalidOperationException(
                        "The selected-process handle snapshot record count was invalid."
                    );
                }

                ulong mutationCandidateCount = 0;
                ulong duplicatedCandidateCount = 0;
                ulong nonDiskCandidateCount = 0;
                List<MutationHandleMatchEvidence> matches =
                    new List<MutationHandleMatchEvidence>();
                List<HandleInspectionFailureEvidence> failures =
                    new List<HandleInspectionFailureEvidence>();

                for (ulong index = 0; index < handleCount; index++)
                {
                    long entryOffset = headerSize + (long)(index * (ulong)entrySize);
                    IntPtr entryPointer = new IntPtr(snapshot.ToInt64() + entryOffset);
                    PROCESS_HANDLE_TABLE_ENTRY_INFO entry =
                        (PROCESS_HANDLE_TABLE_ENTRY_INFO)Marshal.PtrToStructure(
                            entryPointer,
                            typeof(PROCESS_HANDLE_TABLE_ENTRY_INFO)
                        );
                    if (entry.ObjectTypeIndex != fileObjectTypeIndex)
                    {
                        continue;
                    }
                    uint mutationAccess = entry.GrantedAccess &
                        MUTATION_CAPABLE_FILE_ACCESS;
                    if (mutationAccess == 0)
                    {
                        continue;
                    }
                    mutationCandidateCount++;
                    SafeFileHandle duplicate = null;
                    if (!DuplicateHandle(
                        process,
                        entry.HandleValue,
                        GetCurrentProcess(),
                        out duplicate,
                        0,
                        false,
                        DUPLICATE_SAME_ACCESS
                    ))
                    {
                        failures.Add(new HandleInspectionFailureEvidence
                        {
                            HandleValueHex = HandleValueToHex(entry.HandleValue),
                            ObjectTypeIndex = entry.ObjectTypeIndex,
                            GrantedAccess = entry.GrantedAccess,
                            MutationAccess = mutationAccess,
                            Stage = "DUPLICATE_HANDLE",
                            NativeErrorCode = Marshal.GetLastWin32Error()
                        });
                        continue;
                    }
                    using (duplicate)
                    {
                        if (duplicate.IsInvalid)
                        {
                            failures.Add(new HandleInspectionFailureEvidence
                            {
                                HandleValueHex = HandleValueToHex(entry.HandleValue),
                                ObjectTypeIndex = entry.ObjectTypeIndex,
                                GrantedAccess = entry.GrantedAccess,
                                MutationAccess = mutationAccess,
                                Stage = "DUPLICATE_INVALID",
                                NativeErrorCode = 6
                            });
                            continue;
                        }
                        duplicatedCandidateCount++;
                        SetLastError(0);
                        uint fileType = GetFileType(duplicate);
                        int fileTypeError = Marshal.GetLastWin32Error();
                        if (fileType == 0 && fileTypeError != 0)
                        {
                            failures.Add(new HandleInspectionFailureEvidence
                            {
                                HandleValueHex = HandleValueToHex(entry.HandleValue),
                                ObjectTypeIndex = entry.ObjectTypeIndex,
                                GrantedAccess = entry.GrantedAccess,
                                MutationAccess = mutationAccess,
                                Stage = "GET_FILE_TYPE",
                                NativeErrorCode = fileTypeError
                            });
                            continue;
                        }
                        if (fileType != FILE_TYPE_DISK)
                        {
                            nonDiskCandidateCount++;
                            continue;
                        }
                        try
                        {
                            FILE_ID_INFO id = QueryStruct<FILE_ID_INFO>(
                                duplicate,
                                FILE_INFO_BY_HANDLE_CLASS.FileIdInfo
                            );
                            string fileIdHex = ToHex(id.FileId.Identifier);
                            for (int protectedIndex = 0;
                                protectedIndex < protectedObjects.Length;
                                protectedIndex++)
                            {
                                FileEvidence expected = protectedObjects[protectedIndex];
                                if (
                                    expected != null &&
                                    id.VolumeSerialNumber == expected.VolumeSerialNumber &&
                                    fileIdHex == expected.FileIdHex
                                )
                                {
                                    matches.Add(new MutationHandleMatchEvidence
                                    {
                                        HandleValueHex = HandleValueToHex(entry.HandleValue),
                                        ObjectTypeIndex = entry.ObjectTypeIndex,
                                        GrantedAccess = entry.GrantedAccess,
                                        MutationAccess = mutationAccess,
                                        ProtectedObject = protectedObjectLabels[protectedIndex],
                                        VolumeSerialNumber = id.VolumeSerialNumber,
                                        FileIdHex = fileIdHex
                                    });
                                    break;
                                }
                            }
                        }
                        catch (Win32Exception error)
                        {
                            failures.Add(new HandleInspectionFailureEvidence
                            {
                                HandleValueHex = HandleValueToHex(entry.HandleValue),
                                ObjectTypeIndex = entry.ObjectTypeIndex,
                                GrantedAccess = entry.GrantedAccess,
                                MutationAccess = mutationAccess,
                                Stage = "FILE_IDENTITY_QUERY",
                                NativeErrorCode = error.NativeErrorCode
                            });
                        }
                        catch
                        {
                            failures.Add(new HandleInspectionFailureEvidence
                            {
                                HandleValueHex = HandleValueToHex(entry.HandleValue),
                                ObjectTypeIndex = entry.ObjectTypeIndex,
                                GrantedAccess = entry.GrantedAccess,
                                MutationAccess = mutationAccess,
                                Stage = "FILE_IDENTITY_QUERY",
                                NativeErrorCode = -1
                            });
                        }
                    }
                }

                return new ProcessHandleSnapshotEvidence
                {
                    ProcessId = processId,
                    ProcessCreationTime = creationTicks,
                    FileObjectTypeIndex = fileObjectTypeIndex,
                    SnapshotHandleCount = handleCount,
                    MutationAccessMask = MUTATION_CAPABLE_FILE_ACCESS,
                    MutationAccessCandidateCount = mutationCandidateCount,
                    DuplicatedCandidateCount = duplicatedCandidateCount,
                    NonDiskCandidateCount = nonDiskCandidateCount,
                    MatchingHandles = matches.ToArray(),
                    Failures = failures.ToArray()
                };
            }
            finally
            {
                if (snapshot != IntPtr.Zero)
                {
                    Marshal.FreeHGlobal(snapshot);
                }
                CloseHandle(process);
            }
        }

        public static RestartManagerEvidence[] GetRestartManagerProcesses(
            string[] paths
        )
        {
            uint session;
            StringBuilder key = new StringBuilder(64);
            int result = RmStartSession(out session, 0, key);
            if (result != 0)
            {
                throw new Win32Exception(result, "Restart Manager session start failed.");
            }
            try
            {
                result = RmRegisterResources(
                    session,
                    (uint)paths.Length,
                    paths,
                    0,
                    null,
                    0,
                    null
                );
                if (result != 0)
                {
                    throw new Win32Exception(
                        result,
                        "Restart Manager resource registration failed."
                    );
                }
                uint needed;
                uint count = 0;
                uint rebootReasons = 0;
                result = RmGetList(session, out needed, ref count, null, ref rebootReasons);
                if (result == 0 && needed == 0)
                {
                    return new RestartManagerEvidence[0];
                }
                if (result != ERROR_MORE_DATA || needed == 0)
                {
                    throw new Win32Exception(result, "Restart Manager sizing failed.");
                }
                RM_PROCESS_INFO[] records = new RM_PROCESS_INFO[needed];
                count = needed;
                result = RmGetList(
                    session,
                    out needed,
                    ref count,
                    records,
                    ref rebootReasons
                );
                if (result != 0)
                {
                    throw new Win32Exception(result, "Restart Manager query failed.");
                }
                List<RestartManagerEvidence> evidence =
                    new List<RestartManagerEvidence>();
                for (int index = 0; index < count; index++)
                {
                    FILETIME creation = records[index].Process.ProcessStartTime;
                    evidence.Add(new RestartManagerEvidence
                    {
                        ProcessId = records[index].Process.ProcessId,
                        ProcessCreationTime = ((long)creation.High << 32) | creation.Low
                    });
                }
                return evidence.ToArray();
            }
            finally
            {
                RmEndSession(session);
            }
        }

        public static string HashUtf8(string value)
        {
            using (SHA256 sha = SHA256.Create())
            {
                return ToHex(sha.ComputeHash(Encoding.UTF8.GetBytes(value)));
            }
        }

        private static string ToHex(byte[] bytes)
        {
            StringBuilder builder = new StringBuilder(bytes.Length * 2);
            foreach (byte value in bytes)
            {
                builder.Append(value.ToString("X2"));
            }
            return builder.ToString();
        }
    }
}
