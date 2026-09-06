using System;
using System.Collections;
using System.Collections.Generic;
using System.ComponentModel;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Reflection;
using Microsoft.Win32.SafeHandles;

[assembly: AssemblyTitle("MRIE Phase 3B R4 Native Audit Bridge")]
[assembly: AssemblyDescription("Read-only native bridge for the MRIE Phase 3B R4 readiness audit")]
[assembly: AssemblyCompany("MRIE")]
[assembly: AssemblyProduct("MRIE Phase 3B R4 Readiness Audit")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

namespace Mrie.Phase3BR4Audit
{
    public sealed class NativeStatusException : Exception
    {
        public int Status { get; private set; }
        public NativeStatusException(int status) : base("MRIE_NATIVE_STATUS")
        {
            Status = status;
        }
    }

    public sealed class FileObservation
    {
        public string FinalGuidPath { get; set; }
        public string FinalDosPath { get; set; }
        public string FinalNtPath { get; set; }
        public string VolumeSerial64 { get; set; }
        public string FileId128 { get; set; }
        public string FileId64 { get; set; }
        public uint Attributes { get; set; }
        public uint ReparseTag { get; set; }
        public long AllocationSize { get; set; }
        public long EndOfFile { get; set; }
        public uint NumberOfLinks { get; set; }
        public bool DeletePending { get; set; }
        public bool Directory { get; set; }
        public string VolumeLabel { get; set; }
        public uint VolumeSerial32 { get; set; }
        public uint MaximumComponentLength { get; set; }
        public uint FileSystemFlags { get; set; }
        public string FileSystemName { get; set; }
    }

    public sealed class DirectoryEntryObservation
    {
        public string Name { get; set; }
        public string Kind { get; set; }
        public uint Attributes { get; set; }
        public long LengthBytes { get; set; }
        public long AllocationSize { get; set; }
        public bool HasLength { get; set; }
        public bool ReparsePoint { get; set; }
        public uint ReparseTag { get; set; }
        public string FileId64 { get; set; }
    }

    public sealed class PrivilegeObservation
    {
        public string Name { get; set; }
        public bool Present { get; set; }
        public bool Enabled { get; set; }
    }

    public sealed class GroupObservation
    {
        public string Sid { get; set; }
        public uint Attributes { get; set; }
    }

    public sealed class TokenCapture
    {
        public IntPtr ProcessToken { get; set; }
        public IntPtr ImpersonationToken { get; set; }
        public string UserSid { get; set; }
        public bool Elevated { get; set; }
        public int ElevationType { get; set; }
        public bool EffectiveAdministrator { get; set; }
        public string IntegritySid { get; set; }
        public int IntegrityRid { get; set; }
        public int MandatoryPolicy { get; set; }
        public int GroupCount { get; set; }
        public string[] GroupRecords { get; set; }
        public GroupObservation[] RelevantGroups { get; set; }
        public int PrivilegeCount { get; set; }
        public string[] PrivilegeRecords { get; set; }
        public PrivilegeObservation[] RelevantPrivileges { get; set; }
        public string AuthenticationId { get; set; }
    }

    public sealed class AliasNamespaceObservation
    {
        public int WNetStatus { get; set; }
        public string RemoteName { get; set; }
        public string[] DosDeviceTargets { get; set; }
        public bool DosDeviceLooksLikeSubst { get; set; }
    }

    public sealed class AliasMountObservation
    {
        public string MountedVolumeName { get; set; }
        public string[] VolumePathNames { get; set; }
        public uint CanonicalDriveType { get; set; }
        public uint MDriveType { get; set; }
    }

    public sealed class RestartManagerProcessObservation
    {
        public int ProcessId { get; set; }
        public string ApplicationName { get; set; }
        public string ServiceShortName { get; set; }
        public int ApplicationType { get; set; }
        public uint ApplicationStatus { get; set; }
        public uint TerminalSessionId { get; set; }
        public bool Restartable { get; set; }
    }

    public sealed class RestartManagerObservation
    {
        public RestartManagerProcessObservation[] Processes { get; set; }
        public uint RebootReasons { get; set; }
    }

    public static class StrictFlatJson
    {
        private sealed class Parser
        {
            private readonly string text;
            private int cursor;

            internal Parser(string value)
            {
                text = value;
                cursor = 0;
            }

            internal Dictionary<string, object> ParseObject()
            {
                SkipWhitespace();
                Expect('{');
                Dictionary<string, object> output = new Dictionary<string, object>(StringComparer.Ordinal);
                SkipWhitespace();
                if (Take('}'))
                {
                    SkipWhitespace();
                    if (cursor != text.Length) throw new FormatException("TRAILING_DATA");
                    return output;
                }
                while (true)
                {
                    SkipWhitespace();
                    string key = ParseString();
                    if (output.ContainsKey(key)) throw new FormatException("DUPLICATE_KEY");
                    SkipWhitespace();
                    Expect(':');
                    SkipWhitespace();
                    output.Add(key, ParseScalar());
                    SkipWhitespace();
                    if (Take('}')) break;
                    Expect(',');
                }
                SkipWhitespace();
                if (cursor != text.Length) throw new FormatException("TRAILING_DATA");
                return output;
            }

            private object ParseScalar()
            {
                if (cursor >= text.Length) throw new FormatException("VALUE_MISSING");
                if (text[cursor] == '"') return ParseString();
                if (Match("true")) return true;
                if (Match("false")) return false;
                if (Match("null")) return null;
                int start = cursor;
                if (text[cursor] == '-') cursor++;
                if (cursor >= text.Length || text[cursor] < '0' || text[cursor] > '9')
                    throw new FormatException("NUMBER_INVALID");
                if (text[cursor] == '0') cursor++;
                else while (cursor < text.Length && text[cursor] >= '0' && text[cursor] <= '9') cursor++;
                if (cursor < text.Length && (text[cursor] == '.' || text[cursor] == 'e' || text[cursor] == 'E'))
                    throw new FormatException("NON_INTEGER_NUMBER");
                long value;
                if (!Int64.TryParse(text.Substring(start, cursor - start), NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out value))
                    throw new FormatException("INTEGER_RANGE");
                return value;
            }

            private string ParseString()
            {
                Expect('"');
                StringBuilder output = new StringBuilder();
                while (cursor < text.Length)
                {
                    char value = text[cursor++];
                    if (value == '"') return output.ToString();
                    if (value < 0x20) throw new FormatException("STRING_CONTROL");
                    if (value != '\\')
                    {
                        if (Char.IsSurrogate(value)) throw new FormatException("UNESCAPED_SURROGATE");
                        output.Append(value);
                        continue;
                    }
                    if (cursor >= text.Length) throw new FormatException("ESCAPE_TRUNCATED");
                    char escaped = text[cursor++];
                    switch (escaped)
                    {
                        case '"': output.Append('"'); break;
                        case '\\': output.Append('\\'); break;
                        case '/': output.Append('/'); break;
                        case 'b': output.Append('\b'); break;
                        case 'f': output.Append('\f'); break;
                        case 'n': output.Append('\n'); break;
                        case 'r': output.Append('\r'); break;
                        case 't': output.Append('\t'); break;
                        case 'u':
                            char first = ParseUnicodeEscape();
                            if (Char.IsHighSurrogate(first))
                            {
                                if (cursor + 1 >= text.Length || text[cursor] != '\\' || text[cursor + 1] != 'u')
                                    throw new FormatException("SURROGATE_PAIR_MISSING");
                                cursor += 2;
                                char second = ParseUnicodeEscape();
                                if (!Char.IsLowSurrogate(second)) throw new FormatException("SURROGATE_PAIR_INVALID");
                                output.Append(first);
                                output.Append(second);
                            }
                            else
                            {
                                if (Char.IsLowSurrogate(first)) throw new FormatException("LOW_SURROGATE_ORPHAN");
                                output.Append(first);
                            }
                            break;
                        default: throw new FormatException("ESCAPE_INVALID");
                    }
                }
                throw new FormatException("STRING_UNTERMINATED");
            }

            private char ParseUnicodeEscape()
            {
                if (cursor + 4 > text.Length) throw new FormatException("UNICODE_ESCAPE_TRUNCATED");
                int value = 0;
                for (int index = 0; index < 4; index++)
                {
                    char digit = text[cursor++];
                    int part = digit >= '0' && digit <= '9' ? digit - '0' :
                        (digit >= 'a' && digit <= 'f' ? digit - 'a' + 10 :
                            (digit >= 'A' && digit <= 'F' ? digit - 'A' + 10 : -1));
                    if (part < 0) throw new FormatException("UNICODE_ESCAPE_INVALID");
                    value = (value << 4) | part;
                }
                return (char)value;
            }

            private bool Match(string value)
            {
                if (cursor + value.Length > text.Length) return false;
                if (String.CompareOrdinal(text, cursor, value, 0, value.Length) != 0) return false;
                cursor += value.Length;
                return true;
            }

            private void SkipWhitespace()
            {
                while (cursor < text.Length && (text[cursor] == ' ' || text[cursor] == '\t' || text[cursor] == '\r' || text[cursor] == '\n')) cursor++;
            }

            private bool Take(char expected)
            {
                if (cursor < text.Length && text[cursor] == expected) { cursor++; return true; }
                return false;
            }

            private void Expect(char expected)
            {
                if (!Take(expected)) throw new FormatException("TOKEN_INVALID");
            }
        }

        public static Dictionary<string, object> Parse(string value)
        {
            if (value == null) throw new ArgumentNullException("value");
            return new Parser(value).ParseObject();
        }
    }

    public static class Native
    {
        private const string Kernel32 = @"C:\Windows\System32\kernel32.dll";
        private const string Advapi32 = @"C:\Windows\System32\advapi32.dll";
        private const string Ntdll = @"C:\Windows\System32\ntdll.dll";
        private const string Mpr = @"C:\Windows\System32\mpr.dll";
        private const string RestartManager = @"C:\Windows\System32\rstrtmgr.dll";

        private const uint OPEN_EXISTING = 3;
        private const uint FILE_FLAG_BACKUP_SEMANTICS = 0x02000000;
        private const uint FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000;
        private const uint FILE_DIRECTORY_FILE = 0x00000001;
        private const uint FILE_NON_DIRECTORY_FILE = 0x00000040;
        private const uint FILE_SYNCHRONOUS_IO_NONALERT = 0x00000020;
        private const uint FILE_OPEN_REPARSE_POINT = 0x00200000;
        private const uint OBJ_CASE_INSENSITIVE = 0x00000040;
        private const uint FILE_OPEN = 1;
        private const uint SYNCHRONIZE = 0x00100000;
        private const uint FILE_TYPE_DISK = 0x00000001;
        private const uint TOKEN_QUERY = 0x0008;
        private const uint TOKEN_DUPLICATE = 0x0002;
        private const uint SE_GROUP_ENABLED = 0x00000004;
        private const uint SE_GROUP_USE_FOR_DENY_ONLY = 0x00000010;
        private const uint SE_PRIVILEGE_ENABLED = 0x00000002;
        private const int ERROR_INSUFFICIENT_BUFFER = 122;
        private const int ERROR_NO_MORE_FILES = 18;
        private const int ERROR_MORE_DATA = 234;
        private const int ERROR_NOT_CONNECTED = 2250;
        private const int STATUS_NO_MORE_FILES = unchecked((int)0x80000006);
        private const int DIRECTORY_QUERY_BUFFER_SIZE = 4096;
        private const int DIRECTORY_RECORD_FILE_NAME_OFFSET = 104;
        private const int MAX_DIRECTORY_ENTRY_COUNT = 1024;
        private const int MAX_EXACT_HANDLE_READ_BYTES = 65536;
        private const uint OWNER_SECURITY_INFORMATION = 0x00000001;
        private const uint GROUP_SECURITY_INFORMATION = 0x00000002;
        private const uint DACL_SECURITY_INFORMATION = 0x00000004;

        private static readonly string[] RelevantPrivilegeNames = new string[]
        {
            "SeBackupPrivilege", "SeRestorePrivilege", "SeTakeOwnershipPrivilege",
            "SeSecurityPrivilege", "SeDebugPrivilege", "SeManageVolumePrivilege"
        };

        private enum FILE_INFO_BY_HANDLE_CLASS
        {
            FileStandardInfo = 1,
            FileAttributeTagInfo = 9,
            FileIdInfo = 18
        }

        private enum NT_FILE_INFORMATION_CLASS
        {
            FileIdBothDirectoryInformation = 37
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

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ID_128
        {
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)] public byte[] Identifier;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ID_INFO
        {
            public ulong VolumeSerialNumber;
            public FILE_ID_128 FileId;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_ATTRIBUTE_TAG_INFO
        {
            public uint FileAttributes;
            public uint ReparseTag;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FILE_STANDARD_INFO
        {
            public long AllocationSize;
            public long EndOfFile;
            public uint NumberOfLinks;
            public byte DeletePending;
            public byte Directory;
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
            public IntPtr StatusOrPointer;
            public UIntPtr Information;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct GENERIC_MAPPING
        {
            public uint GenericRead;
            public uint GenericWrite;
            public uint GenericExecute;
            public uint GenericAll;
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
            Unknown = 0, MainWindow = 1, OtherWindow = 2, Service = 3,
            Explorer = 4, Console = 5, Critical = 1000
        }

        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        private struct RM_PROCESS_INFO
        {
            public RM_UNIQUE_PROCESS Process;
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 256)] public string AppName;
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)] public string ServiceShortName;
            public RM_APP_TYPE ApplicationType;
            public uint AppStatus;
            public uint TerminalServicesSessionId;
            public int Restartable;
        }

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern IntPtr CreateFileW(string path, uint access, uint share, IntPtr security,
            uint disposition, uint flags, IntPtr templateFile);

        [DllImport(Kernel32, SetLastError = true, ExactSpelling = true)]
        private static extern bool CloseHandle(IntPtr handle);

        [DllImport(Kernel32, SetLastError = true, ExactSpelling = true)]
        private static extern uint GetFileType(IntPtr handle);

        [DllImport(Kernel32, SetLastError = true, ExactSpelling = true)]
        private static extern bool GetFileInformationByHandleEx(IntPtr handle, FILE_INFO_BY_HANDLE_CLASS cls,
            IntPtr output, uint outputLength);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern uint GetFinalPathNameByHandleW(IntPtr handle, StringBuilder path, uint length, uint flags);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern bool GetVolumeInformationByHandleW(IntPtr handle, StringBuilder volumeName,
            uint volumeNameSize, out uint serial, out uint maximumComponentLength, out uint fileSystemFlags,
            StringBuilder fileSystemName, uint fileSystemNameSize);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern uint QueryDosDeviceW(string deviceName, char[] targetPath, uint max);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern bool GetVolumeNameForVolumeMountPointW(string mountPoint, StringBuilder volumeName, uint length);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern bool GetVolumePathNamesForVolumeNameW(string volumeName, char[] paths,
            uint length, out uint requiredLength);

        [DllImport(Kernel32, CharSet = CharSet.Unicode, ExactSpelling = true)]
        private static extern uint GetDriveTypeW(string rootPath);

        [DllImport(Kernel32, ExactSpelling = true)]
        private static extern IntPtr GetCurrentProcess();

        [DllImport(Kernel32, SetLastError = true, ExactSpelling = true)]
        private static extern IntPtr LocalFree(IntPtr memory);

        [DllImport(Advapi32, SetLastError = true, ExactSpelling = true)]
        private static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);

        [DllImport(Advapi32, SetLastError = true, ExactSpelling = true)]
        private static extern bool DuplicateToken(IntPtr existing, int level, out IntPtr duplicate);

        [DllImport(Advapi32, SetLastError = true, ExactSpelling = true)]
        private static extern bool GetTokenInformation(IntPtr token, TOKEN_INFORMATION_CLASS cls,
            IntPtr output, uint outputLength, out uint returnedLength);

        [DllImport(Advapi32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern bool ConvertSidToStringSidW(IntPtr sid, out IntPtr output);

        [DllImport(Advapi32, CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
        private static extern bool LookupPrivilegeNameW(string system, ref LUID luid, StringBuilder name, ref uint length);

        [DllImport(Advapi32, SetLastError = true, ExactSpelling = true)]
        private static extern bool AccessCheck(IntPtr descriptor, IntPtr clientToken, uint desired,
            ref GENERIC_MAPPING mapping, IntPtr privilegeSet, ref uint privilegeLength,
            out uint granted, [MarshalAs(UnmanagedType.Bool)] out bool status);

        [DllImport(Advapi32, ExactSpelling = true)]
        private static extern void MapGenericMask(ref uint access, ref GENERIC_MAPPING mapping);

        [DllImport(Advapi32, SetLastError = true, ExactSpelling = true)]
        private static extern uint GetSecurityInfo(IntPtr handle, int objectType, uint securityInformation,
            out IntPtr owner, out IntPtr group, out IntPtr dacl, out IntPtr sacl, out IntPtr descriptor);

        [DllImport(Advapi32, ExactSpelling = true)]
        private static extern uint GetSecurityDescriptorLength(IntPtr descriptor);

        [DllImport(Ntdll, ExactSpelling = true)]
        private static extern int NtCreateFile(out IntPtr handle, uint access, ref OBJECT_ATTRIBUTES attributes,
            out IO_STATUS_BLOCK ioStatus, IntPtr allocationSize, uint fileAttributes, uint shareAccess,
            uint createDisposition, uint createOptions, IntPtr eaBuffer, uint eaLength);

        [DllImport(Ntdll, ExactSpelling = true)]
        private static extern int NtQueryDirectoryFile(
            IntPtr fileHandle,
            IntPtr eventHandle,
            IntPtr apcRoutine,
            IntPtr apcContext,
            out IO_STATUS_BLOCK ioStatusBlock,
            IntPtr fileInformation,
            uint length,
            NT_FILE_INFORMATION_CLASS fileInformationClass,
            [MarshalAs(UnmanagedType.U1)] bool returnSingleEntry,
            IntPtr fileName,
            [MarshalAs(UnmanagedType.U1)] bool restartScan);

        [DllImport(Mpr, CharSet = CharSet.Unicode, ExactSpelling = true)]
        private static extern int WNetGetConnectionW(string localName, StringBuilder remoteName, ref uint length);

        [DllImport(RestartManager, CharSet = CharSet.Unicode, ExactSpelling = true)]
        private static extern int RmStartSession(out uint handle, uint flags, StringBuilder key);

        [DllImport(RestartManager, CharSet = CharSet.Unicode, ExactSpelling = true)]
        private static extern int RmRegisterResources(uint handle, uint fileCount, string[] files,
            uint appCount, RM_UNIQUE_PROCESS[] apps, uint serviceCount, string[] services);

        [DllImport(RestartManager, ExactSpelling = true)]
        private static extern int RmGetList(uint handle, out uint needed, ref uint count,
            [In, Out] RM_PROCESS_INFO[] processes, ref uint rebootReasons);

        [DllImport(RestartManager, ExactSpelling = true)]
        private static extern int RmEndSession(uint handle);

        public static Dictionary<string, object> AssertAbi()
        {
            AssertSize(typeof(FILE_ID_INFO), 24);
            AssertOffset(typeof(FILE_ID_INFO), "FileId", 8);
            AssertSize(typeof(FILE_ATTRIBUTE_TAG_INFO), 8);
            AssertSize(typeof(FILE_STANDARD_INFO), 24);
            AssertOffset(typeof(FILE_STANDARD_INFO), "AllocationSize", 0);
            AssertOffset(typeof(FILE_STANDARD_INFO), "EndOfFile", 8);
            AssertOffset(typeof(FILE_STANDARD_INFO), "NumberOfLinks", 16);
            AssertOffset(typeof(FILE_STANDARD_INFO), "DeletePending", 20);
            AssertOffset(typeof(FILE_STANDARD_INFO), "Directory", 21);
            AssertSize(typeof(UNICODE_STRING), 16);
            AssertOffset(typeof(UNICODE_STRING), "Buffer", 8);
            AssertSize(typeof(OBJECT_ATTRIBUTES), 48);
            AssertOffset(typeof(OBJECT_ATTRIBUTES), "RootDirectory", 8);
            AssertOffset(typeof(OBJECT_ATTRIBUTES), "ObjectName", 16);
            AssertOffset(typeof(OBJECT_ATTRIBUTES), "Attributes", 24);
            AssertSize(typeof(IO_STATUS_BLOCK), 16);
            AssertOffset(typeof(IO_STATUS_BLOCK), "Information", 8);
            AssertSize(typeof(SID_AND_ATTRIBUTES), 16);
            AssertOffset(typeof(SID_AND_ATTRIBUTES), "Attributes", 8);
            AssertSize(typeof(TOKEN_STATISTICS), 56);
            AssertOffset(typeof(TOKEN_STATISTICS), "AuthenticationId", 8);
            AssertOffset(typeof(TOKEN_STATISTICS), "ModifiedId", 48);
            MethodInfo directoryQuery = typeof(Native).GetMethod(
                "NtQueryDirectoryFile",
                BindingFlags.NonPublic | BindingFlags.Static);
            if (
                directoryQuery == null ||
                directoryQuery.ReturnType != typeof(int) ||
                directoryQuery.GetParameters().Length != 11)
                throw new TypeLoadException("NT_QUERY_DIRECTORY_SIGNATURE");
            ParameterInfo[] directoryParameters = directoryQuery.GetParameters();
            if (
                directoryParameters[0].ParameterType != typeof(IntPtr) ||
                directoryParameters[4].ParameterType != typeof(IO_STATUS_BLOCK).MakeByRefType() ||
                directoryParameters[7].ParameterType != typeof(NT_FILE_INFORMATION_CLASS) ||
                directoryParameters[8].ParameterType != typeof(bool) ||
                directoryParameters[10].ParameterType != typeof(bool))
                throw new TypeLoadException("NT_QUERY_DIRECTORY_PARAMETER_TYPES");
            AssertU1Parameter(directoryQuery, 8);
            AssertU1Parameter(directoryQuery, 10);
            DllImportAttribute directoryImport =
                (DllImportAttribute)Attribute.GetCustomAttribute(
                    directoryQuery,
                    typeof(DllImportAttribute));
            if (
                directoryImport == null ||
                !String.Equals(directoryImport.Value, Ntdll, StringComparison.Ordinal) ||
                !directoryImport.ExactSpelling)
                throw new TypeLoadException("NT_QUERY_DIRECTORY_DLL_ORIGIN");
            Dictionary<string, object> record = new Dictionary<string, object>(StringComparer.Ordinal);
            record["pointerBits"] = IntPtr.Size * 8;
            record["fileStandardInfoSize"] = Marshal.SizeOf(typeof(FILE_STANDARD_INFO));
            record["fileStandardDeletePendingOffset"] = (int)Marshal.OffsetOf(typeof(FILE_STANDARD_INFO), "DeletePending");
            record["fileStandardDirectoryOffset"] = (int)Marshal.OffsetOf(typeof(FILE_STANDARD_INFO), "Directory");
            record["fileIdBothFileNameOffset"] = DIRECTORY_RECORD_FILE_NAME_OFFSET;
            record["directoryInformationClass"] = (int)NT_FILE_INFORMATION_CLASS.FileIdBothDirectoryInformation;
            record["directoryQueryBufferBytes"] = DIRECTORY_QUERY_BUFFER_SIZE;
            record["directoryEntryLimit"] = MAX_DIRECTORY_ENTRY_COUNT;
            record["directoryNoMoreFilesStatus"] =
                unchecked((uint)STATUS_NO_MORE_FILES).ToString("X8", CultureInfo.InvariantCulture);
            record["directoryBooleanMarshal"] = "U1";
            record["nativeLibraries"] = new string[] { Kernel32, Advapi32, Ntdll, Mpr, RestartManager };
            return record;
        }

        private static void AssertSize(Type type, int expected)
        {
            if (Marshal.SizeOf(type) != expected) throw new TypeLoadException("ABI_SIZE");
        }

        private static void AssertOffset(Type type, string field, int expected)
        {
            if ((int)Marshal.OffsetOf(type, field) != expected) throw new TypeLoadException("ABI_OFFSET");
        }

        private static void AssertU1Parameter(MethodInfo method, int index)
        {
            object[] attributes = method.GetParameters()[index].GetCustomAttributes(
                typeof(MarshalAsAttribute),
                false);
            if (
                attributes.Length != 1 ||
                ((MarshalAsAttribute)attributes[0]).Value != UnmanagedType.U1)
                throw new TypeLoadException("NT_QUERY_DIRECTORY_BOOLEAN_MARSHAL");
        }

        public static IntPtr OpenDirect(string path, bool directory, uint access, uint shareAccess)
        {
            uint flags = FILE_FLAG_OPEN_REPARSE_POINT | (directory ? FILE_FLAG_BACKUP_SEMANTICS : 0);
            IntPtr handle = CreateFileW(path, access, shareAccess,
                IntPtr.Zero, OPEN_EXISTING, flags, IntPtr.Zero);
            if (handle == new IntPtr(-1)) throw new Win32Exception(Marshal.GetLastWin32Error());
            return handle;
        }

        public static IntPtr OpenRelative(
            IntPtr parent,
            string component,
            bool directory,
            uint access,
            uint shareAccess)
        {
            if (String.IsNullOrEmpty(component) || component == "." || component == ".." ||
                component.IndexOfAny(new char[] { '\\', '/', ':' }) >= 0)
                throw new ArgumentException("RELATIVE_COMPONENT");
            IntPtr nameBuffer = IntPtr.Zero;
            IntPtr nameStruct = IntPtr.Zero;
            try
            {
                nameBuffer = Marshal.StringToHGlobalUni(component);
                UNICODE_STRING name = new UNICODE_STRING
                {
                    Length = checked((ushort)(component.Length * 2)),
                    MaximumLength = checked((ushort)((component.Length + 1) * 2)),
                    Buffer = nameBuffer
                };
                nameStruct = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(UNICODE_STRING)));
                Marshal.StructureToPtr(name, nameStruct, false);
                OBJECT_ATTRIBUTES attributes = new OBJECT_ATTRIBUTES
                {
                    Length = (uint)Marshal.SizeOf(typeof(OBJECT_ATTRIBUTES)),
                    RootDirectory = parent,
                    ObjectName = nameStruct,
                    Attributes = OBJ_CASE_INSENSITIVE,
                    SecurityDescriptor = IntPtr.Zero,
                    SecurityQualityOfService = IntPtr.Zero
                };
                IO_STATUS_BLOCK io;
                IntPtr handle;
                uint options = FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT |
                    (directory ? FILE_DIRECTORY_FILE : FILE_NON_DIRECTORY_FILE);
                access |= SYNCHRONIZE;
                int status = NtCreateFile(out handle, access, ref attributes, out io, IntPtr.Zero, 0,
                    shareAccess, FILE_OPEN, options, IntPtr.Zero, 0);
                if (status != 0 || handle == IntPtr.Zero) throw new NativeStatusException(status);
                return handle;
            }
            finally
            {
                if (nameStruct != IntPtr.Zero) Marshal.FreeHGlobal(nameStruct);
                if (nameBuffer != IntPtr.Zero) Marshal.FreeHGlobal(nameBuffer);
            }
        }

        public static bool CloseChecked(IntPtr handle, out int error)
        {
            if (handle == IntPtr.Zero || handle == new IntPtr(-1)) { error = 6; return false; }
            bool closed = CloseHandle(handle);
            error = closed ? 0 : Marshal.GetLastWin32Error();
            return closed;
        }

        private static T QueryStruct<T>(IntPtr handle, FILE_INFO_BY_HANDLE_CLASS cls) where T : struct
        {
            int size = Marshal.SizeOf(typeof(T));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                for (int index = 0; index < size; index++) Marshal.WriteByte(buffer, index, 0);
                if (!GetFileInformationByHandleEx(handle, cls, buffer, (uint)size))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                return (T)Marshal.PtrToStructure(buffer, typeof(T));
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }

        private static string FinalPath(IntPtr handle, uint flags)
        {
            uint required = GetFinalPathNameByHandleW(handle, null, 0, flags);
            if (required == 0) throw new Win32Exception(Marshal.GetLastWin32Error());
            StringBuilder output = new StringBuilder(checked((int)required + 1));
            uint written = GetFinalPathNameByHandleW(handle, output, (uint)output.Capacity, flags);
            if (written == 0 || written >= output.Capacity) throw new Win32Exception(Marshal.GetLastWin32Error());
            return output.ToString();
        }

        public static FileObservation InspectFile(IntPtr handle)
        {
            FILE_ID_INFO id = QueryStruct<FILE_ID_INFO>(handle, FILE_INFO_BY_HANDLE_CLASS.FileIdInfo);
            FILE_ATTRIBUTE_TAG_INFO tag = QueryStruct<FILE_ATTRIBUTE_TAG_INFO>(handle, FILE_INFO_BY_HANDLE_CLASS.FileAttributeTagInfo);
            FILE_STANDARD_INFO standard = QueryStruct<FILE_STANDARD_INFO>(handle, FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo);
            StringBuilder label = new StringBuilder(256);
            StringBuilder filesystem = new StringBuilder(64);
            uint serial, maximumComponent, filesystemFlags;
            if (!GetVolumeInformationByHandleW(handle, label, (uint)label.Capacity, out serial,
                out maximumComponent, out filesystemFlags, filesystem, (uint)filesystem.Capacity))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            byte[] identifier = id.FileId.Identifier;
            ulong low = BitConverter.ToUInt64(identifier, 0);
            return new FileObservation
            {
                FinalGuidPath = FinalPath(handle, 0x1),
                FinalDosPath = FinalPath(handle, 0x0),
                FinalNtPath = FinalPath(handle, 0x2),
                VolumeSerial64 = id.VolumeSerialNumber.ToString("X16", CultureInfo.InvariantCulture),
                FileId128 = ToHex(identifier),
                FileId64 = low.ToString("X16", CultureInfo.InvariantCulture),
                Attributes = tag.FileAttributes,
                ReparseTag = tag.ReparseTag,
                AllocationSize = standard.AllocationSize,
                EndOfFile = standard.EndOfFile,
                NumberOfLinks = standard.NumberOfLinks,
                DeletePending = standard.DeletePending != 0,
                Directory = standard.Directory != 0,
                VolumeLabel = label.ToString(),
                VolumeSerial32 = serial,
                MaximumComponentLength = maximumComponent,
                FileSystemFlags = filesystemFlags,
                FileSystemName = filesystem.ToString()
            };
        }

        public static string ClassifyDirectoryQueryStatus(int status)
        {
            if (status == 0) return "SUCCESS";
            if (status == STATUS_NO_MORE_FILES) return "NO_MORE_FILES";
            return "ERROR";
        }

        private static DirectoryEntryObservation ParseSingleDirectoryRecord(
            IntPtr buffer,
            ulong returnedBytes)
        {
            if (
                buffer == IntPtr.Zero ||
                returnedBytes < DIRECTORY_RECORD_FILE_NAME_OFFSET ||
                returnedBytes > DIRECTORY_QUERY_BUFFER_SIZE)
                throw new InvalidDataException("DIRECTORY_RECORD_LENGTH_BOUNDS");
            if (Marshal.ReadInt32(buffer, 0) != 0)
                throw new InvalidDataException("DIRECTORY_SINGLE_ENTRY_CHAINED");

            long endOfFile = Marshal.ReadInt64(buffer, 40);
            long allocationSize = Marshal.ReadInt64(buffer, 48);
            uint attributes = unchecked((uint)Marshal.ReadInt32(buffer, 56));
            int nameLength = Marshal.ReadInt32(buffer, 60);
            uint eaSize = unchecked((uint)Marshal.ReadInt32(buffer, 64));
            if (
                nameLength < 0 ||
                (nameLength & 1) != 0 ||
                nameLength > 510 ||
                (ulong)(DIRECTORY_RECORD_FILE_NAME_OFFSET + nameLength) > returnedBytes)
                throw new InvalidDataException("DIRECTORY_NAME_BOUNDS");
            string name = Marshal.PtrToStringUni(
                new IntPtr(buffer.ToInt64() + DIRECTORY_RECORD_FILE_NAME_OFFSET),
                nameLength / 2);
            if (String.IsNullOrEmpty(name) || name.IndexOf('\0') >= 0)
                throw new InvalidDataException("DIRECTORY_NAME_INVALID");

            ulong fileId = unchecked((ulong)Marshal.ReadInt64(buffer, 96));
            bool directory = (attributes & 0x10) != 0;
            bool reparsePoint = (attributes & 0x400) != 0;
            return new DirectoryEntryObservation
            {
                Name = name,
                Kind = directory ? "DIRECTORY" : "FILE",
                Attributes = attributes,
                LengthBytes = endOfFile,
                AllocationSize = allocationSize,
                HasLength = !directory,
                ReparsePoint = reparsePoint,
                ReparseTag = reparsePoint ? eaSize : 0,
                FileId64 = fileId.ToString("X16", CultureInfo.InvariantCulture)
            };
        }

        public static DirectoryEntryObservation ParseDirectoryRecordForTest(
            byte[] recordBytes,
            int returnedBytes)
        {
            if (recordBytes == null) throw new ArgumentNullException("recordBytes");
            if (
                recordBytes.Length > DIRECTORY_QUERY_BUFFER_SIZE ||
                returnedBytes < 0 ||
                returnedBytes > recordBytes.Length)
                throw new ArgumentOutOfRangeException("returnedBytes");
            IntPtr buffer = Marshal.AllocHGlobal(DIRECTORY_QUERY_BUFFER_SIZE);
            try
            {
                for (int index = 0; index < DIRECTORY_QUERY_BUFFER_SIZE; index++)
                    Marshal.WriteByte(buffer, index, 0);
                Marshal.Copy(recordBytes, 0, buffer, recordBytes.Length);
                return ParseSingleDirectoryRecord(buffer, (ulong)returnedBytes);
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }

        public static DirectoryEntryObservation[] EnumerateDirectory(IntPtr handle)
        {
            if (handle == IntPtr.Zero || handle == new IntPtr(-1))
                throw new ArgumentException("DIRECTORY_HANDLE_INVALID", "handle");
            IntPtr buffer = Marshal.AllocHGlobal(DIRECTORY_QUERY_BUFFER_SIZE);
            try
            {
                Dictionary<string, DirectoryEntryObservation> entries =
                    new Dictionary<string, DirectoryEntryObservation>(StringComparer.OrdinalIgnoreCase);
                bool restart = true;
                int queryCount = 0;
                while (true)
                {
                    queryCount++;
                    if (queryCount > MAX_DIRECTORY_ENTRY_COUNT + 3)
                        throw new InvalidDataException("DIRECTORY_QUERY_COUNT");
                    IO_STATUS_BLOCK io;
                    int status = NtQueryDirectoryFile(
                        handle,
                        IntPtr.Zero,
                        IntPtr.Zero,
                        IntPtr.Zero,
                        out io,
                        buffer,
                        (uint)DIRECTORY_QUERY_BUFFER_SIZE,
                        NT_FILE_INFORMATION_CLASS.FileIdBothDirectoryInformation,
                        true,
                        IntPtr.Zero,
                        restart);
                    restart = false;
                    string statusClass = ClassifyDirectoryQueryStatus(status);
                    if (statusClass == "NO_MORE_FILES") break;
                    if (statusClass != "SUCCESS") throw new NativeStatusException(status);

                    DirectoryEntryObservation entry =
                        ParseSingleDirectoryRecord(buffer, io.Information.ToUInt64());
                    if (entry.Name == "." || entry.Name == "..") continue;
                    if (entries.ContainsKey(entry.Name))
                        throw new InvalidDataException("DIRECTORY_NAME_DUPLICATE");
                    if (entries.Count >= MAX_DIRECTORY_ENTRY_COUNT)
                        throw new InvalidDataException("DIRECTORY_ENTRY_COUNT");
                    entries.Add(entry.Name, entry);
                }
                List<DirectoryEntryObservation> output =
                    new List<DirectoryEntryObservation>(entries.Values);
                output.Sort(delegate(DirectoryEntryObservation left, DirectoryEntryObservation right)
                { return StringComparer.OrdinalIgnoreCase.Compare(left.Name, right.Name); });
                return output.ToArray();
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }

        public static byte[] ReadExactBytes(IntPtr handle, int maximumBytes)
        {
            if (handle == IntPtr.Zero || handle == new IntPtr(-1))
                throw new ArgumentException("EXACT_READ_HANDLE_INVALID", "handle");
            if (maximumBytes < 1 || maximumBytes > MAX_EXACT_HANDLE_READ_BYTES)
                throw new ArgumentOutOfRangeException("maximumBytes");
            if (GetFileType(handle) != FILE_TYPE_DISK)
                throw new InvalidDataException("EXACT_READ_NOT_DISK_FILE");

            FILE_STANDARD_INFO before =
                QueryStruct<FILE_STANDARD_INFO>(handle, FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo);
            if (before.Directory != 0 || before.DeletePending != 0)
                throw new InvalidDataException("EXACT_READ_FILE_STATE_INVALID");
            if (before.EndOfFile < 0 || before.EndOfFile > maximumBytes)
                throw new InvalidDataException("EXACT_READ_LENGTH_BOUNDS");

            int expectedLength = checked((int)before.EndOfFile);
            byte[] output = new byte[expectedLength];
            using (SafeFileHandle borrowed = new SafeFileHandle(handle, false))
            using (FileStream stream = new FileStream(
                borrowed,
                FileAccess.Read,
                4096,
                false))
            {
                if (!stream.CanRead || !stream.CanSeek)
                    throw new InvalidDataException("EXACT_READ_HANDLE_NOT_SEEKABLE");
                stream.Position = 0;
                int offset = 0;
                while (offset < expectedLength)
                {
                    int count = stream.Read(output, offset, expectedLength - offset);
                    if (count <= 0) throw new EndOfStreamException("EXACT_READ_SHORT");
                    offset += count;
                }
                if (stream.ReadByte() != -1)
                    throw new InvalidDataException("EXACT_READ_GREW");
            }

            FILE_STANDARD_INFO after =
                QueryStruct<FILE_STANDARD_INFO>(handle, FILE_INFO_BY_HANDLE_CLASS.FileStandardInfo);
            if (
                after.Directory != 0 ||
                after.DeletePending != 0 ||
                after.EndOfFile != before.EndOfFile ||
                after.AllocationSize != before.AllocationSize)
                throw new InvalidDataException("EXACT_READ_METADATA_CHANGED");
            return output;
        }

        public static byte[] GetSecurityDescriptor(IntPtr handle, uint information)
        {
            IntPtr owner, group, dacl, sacl, descriptor;
            uint error = GetSecurityInfo(handle, 1, information, out owner, out group, out dacl, out sacl, out descriptor);
            if (error != 0) throw new Win32Exception((int)error);
            try
            {
                uint length = GetSecurityDescriptorLength(descriptor);
                if (length < 20 || length > 1048576) throw new InvalidDataException("SECURITY_LENGTH");
                byte[] output = new byte[length];
                Marshal.Copy(descriptor, output, 0, (int)length);
                return output;
            }
            finally { LocalFree(descriptor); }
        }

        public static bool CheckAccess(IntPtr impersonationToken, byte[] descriptorBytes, uint desired)
        {
            RawSecurityDescriptor raw = new RawSecurityDescriptor(descriptorBytes, 0);
            if (raw.Owner == null) throw new InvalidDataException("ACCESSCHECK_OWNER");
            if (raw.Group == null) raw.Group = raw.Owner;
            byte[] compatible = new byte[raw.BinaryLength];
            raw.GetBinaryForm(compatible, 0);
            GCHandle descriptor = GCHandle.Alloc(compatible, GCHandleType.Pinned);
            IntPtr privileges = Marshal.AllocHGlobal(4096);
            try
            {
                GENERIC_MAPPING mapping = new GENERIC_MAPPING
                {
                    GenericRead = 0x00120089,
                    GenericWrite = 0x00120116,
                    GenericExecute = 0x001200A0,
                    GenericAll = 0x001F01FF
                };
                uint mapped = desired;
                MapGenericMask(ref mapped, ref mapping);
                uint privilegeLength = 4096;
                uint granted;
                bool status;
                if (!AccessCheck(descriptor.AddrOfPinnedObject(), impersonationToken, mapped, ref mapping,
                    privileges, ref privilegeLength, out granted, out status))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                return status && (granted & mapped) == mapped;
            }
            finally
            {
                Marshal.FreeHGlobal(privileges);
                descriptor.Free();
            }
        }

        public static TokenCapture CaptureToken()
        {
            IntPtr processToken = IntPtr.Zero;
            IntPtr duplicateToken = IntPtr.Zero;
            bool success = false;
            try
            {
                if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY | TOKEN_DUPLICATE, out processToken))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                string userSid = GetTokenSid(processToken, TOKEN_INFORMATION_CLASS.TokenUser);
                Dictionary<string, uint> groups = GetTokenGroups(processToken);
                Dictionary<string, uint> privileges = GetTokenPrivileges(processToken);
                int elevation = GetTokenInt(processToken, TOKEN_INFORMATION_CLASS.TokenElevation);
                int elevationType = GetTokenInt(processToken, TOKEN_INFORMATION_CLASS.TokenElevationType);
                string integritySid = GetTokenSid(processToken, TOKEN_INFORMATION_CLASS.TokenIntegrityLevel);
                string[] integrityParts = integritySid.Split('-');
                int integrityRid = Int32.Parse(integrityParts[integrityParts.Length - 1], CultureInfo.InvariantCulture);
                int mandatoryPolicy = GetTokenInt(processToken, TOKEN_INFORMATION_CLASS.TokenMandatoryPolicy);
                TOKEN_STATISTICS statistics = GetTokenStatistics(processToken);
                if (!DuplicateToken(processToken, 2, out duplicateToken))
                    throw new Win32Exception(Marshal.GetLastWin32Error());

                List<string> groupRecords = new List<string>();
                List<GroupObservation> relevantGroups = new List<GroupObservation>();
                uint adminAttributes;
                bool adminPresent = groups.TryGetValue("S-1-5-32-544", out adminAttributes);
                foreach (KeyValuePair<string, uint> item in groups)
                {
                    groupRecords.Add(item.Key + "|" + item.Value.ToString("X8", CultureInfo.InvariantCulture));
                    if (item.Key == "S-1-5-18" || item.Key == "S-1-5-32-544" || item.Key == userSid ||
                        item.Key == "S-1-1-0" || item.Key == "S-1-2-0" || item.Key == "S-1-2-1" ||
                        item.Key == "S-1-5-3" || item.Key == "S-1-5-4" || item.Key == "S-1-5-11" ||
                        item.Key == "S-1-5-15" || item.Key == "S-1-5-32-545" || item.Key == "S-1-5-113")
                        relevantGroups.Add(new GroupObservation { Sid = item.Key, Attributes = item.Value });
                }
                groupRecords.Sort(StringComparer.Ordinal);
                relevantGroups.Sort(delegate(GroupObservation left, GroupObservation right)
                { return StringComparer.Ordinal.Compare(left.Sid, right.Sid); });

                List<string> privilegeRecords = new List<string>();
                foreach (KeyValuePair<string, uint> item in privileges)
                    privilegeRecords.Add(item.Key + "|" + item.Value.ToString("X8", CultureInfo.InvariantCulture));
                privilegeRecords.Sort(StringComparer.Ordinal);
                List<PrivilegeObservation> relevant = new List<PrivilegeObservation>();
                foreach (string name in RelevantPrivilegeNames)
                {
                    uint attributes;
                    bool present = privileges.TryGetValue(name, out attributes);
                    relevant.Add(new PrivilegeObservation
                    {
                        Name = name,
                        Present = present,
                        Enabled = present && (attributes & SE_PRIVILEGE_ENABLED) != 0
                    });
                }

                success = true;
                return new TokenCapture
                {
                    ProcessToken = processToken,
                    ImpersonationToken = duplicateToken,
                    UserSid = userSid,
                    Elevated = elevation != 0,
                    ElevationType = elevationType,
                    EffectiveAdministrator = adminPresent &&
                        (adminAttributes & SE_GROUP_ENABLED) != 0 &&
                        (adminAttributes & SE_GROUP_USE_FOR_DENY_ONLY) == 0,
                    IntegritySid = integritySid,
                    IntegrityRid = integrityRid,
                    MandatoryPolicy = mandatoryPolicy,
                    GroupCount = groups.Count,
                    GroupRecords = groupRecords.ToArray(),
                    RelevantGroups = relevantGroups.ToArray(),
                    PrivilegeCount = privileges.Count,
                    PrivilegeRecords = privilegeRecords.ToArray(),
                    RelevantPrivileges = relevant.ToArray(),
                    AuthenticationId = String.Format(CultureInfo.InvariantCulture, "{0:X8}:{1:X8}",
                        statistics.AuthenticationId.HighPart, statistics.AuthenticationId.LowPart)
                };
            }
            finally
            {
                if (!success)
                {
                    if (duplicateToken != IntPtr.Zero) CloseHandle(duplicateToken);
                    if (processToken != IntPtr.Zero) CloseHandle(processToken);
                }
            }
        }

        private static string GetTokenSid(IntPtr token, TOKEN_INFORMATION_CLASS cls)
        {
            uint required;
            GetTokenInformation(token, cls, IntPtr.Zero, 0, out required);
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != ERROR_INSUFFICIENT_BUFFER)
                throw new Win32Exception(firstError);
            IntPtr buffer = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(token, cls, buffer, required, out required))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                SID_AND_ATTRIBUTES value = (SID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                    buffer, typeof(SID_AND_ATTRIBUTES));
                return SidToString(value.Sid);
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }

        private static int GetTokenInt(IntPtr token, TOKEN_INFORMATION_CLASS cls)
        {
            uint returned;
            IntPtr value = Marshal.AllocHGlobal(4);
            try
            {
                if (!GetTokenInformation(token, cls, value, 4, out returned) || returned != 4)
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                return Marshal.ReadInt32(value);
            }
            finally { Marshal.FreeHGlobal(value); }
        }

        private static Dictionary<string, uint> GetTokenGroups(IntPtr token)
        {
            uint required;
            GetTokenInformation(token, TOKEN_INFORMATION_CLASS.TokenGroups, IntPtr.Zero, 0, out required);
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != ERROR_INSUFFICIENT_BUFFER)
                throw new Win32Exception(firstError);
            IntPtr start = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(token, TOKEN_INFORMATION_CLASS.TokenGroups,
                    start, required, out required))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                uint count = unchecked((uint)Marshal.ReadInt32(start));
                int offset = (int)Marshal.OffsetOf(typeof(TOKEN_GROUPS_ONE), "Groups");
                int stride = Marshal.SizeOf(typeof(SID_AND_ATTRIBUTES));
                Dictionary<string, uint> output = new Dictionary<string, uint>(StringComparer.OrdinalIgnoreCase);
                for (uint index = 0; index < count; index++)
                {
                    SID_AND_ATTRIBUTES item = (SID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                        new IntPtr(start.ToInt64() + offset + index * stride), typeof(SID_AND_ATTRIBUTES));
                    string sid = SidToString(item.Sid);
                    if (output.ContainsKey(sid)) throw new InvalidDataException("DUPLICATE_TOKEN_GROUP");
                    output.Add(sid, item.Attributes);
                }
                return output;
            }
            finally { Marshal.FreeHGlobal(start); }
        }

        private static Dictionary<string, uint> GetTokenPrivileges(IntPtr token)
        {
            uint required;
            GetTokenInformation(token, TOKEN_INFORMATION_CLASS.TokenPrivileges, IntPtr.Zero, 0, out required);
            int firstError = Marshal.GetLastWin32Error();
            if (required == 0 || firstError != ERROR_INSUFFICIENT_BUFFER)
                throw new Win32Exception(firstError);
            IntPtr start = Marshal.AllocHGlobal((int)required);
            try
            {
                if (!GetTokenInformation(token, TOKEN_INFORMATION_CLASS.TokenPrivileges,
                    start, required, out required))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                uint count = unchecked((uint)Marshal.ReadInt32(start));
                int offset = (int)Marshal.OffsetOf(typeof(TOKEN_PRIVILEGES_ONE), "Privileges");
                int stride = Marshal.SizeOf(typeof(LUID_AND_ATTRIBUTES));
                Dictionary<string, uint> output = new Dictionary<string, uint>(StringComparer.Ordinal);
                for (uint index = 0; index < count; index++)
                {
                    LUID_AND_ATTRIBUTES item = (LUID_AND_ATTRIBUTES)Marshal.PtrToStructure(
                        new IntPtr(start.ToInt64() + offset + index * stride), typeof(LUID_AND_ATTRIBUTES));
                    uint length = 0;
                    LookupPrivilegeNameW(null, ref item.Luid, null, ref length);
                    StringBuilder name = new StringBuilder((int)length + 1);
                    if (!LookupPrivilegeNameW(null, ref item.Luid, name, ref length))
                        throw new Win32Exception(Marshal.GetLastWin32Error());
                    if (output.ContainsKey(name.ToString())) throw new InvalidDataException("DUPLICATE_PRIVILEGE");
                    output.Add(name.ToString(), item.Attributes);
                }
                return output;
            }
            finally { Marshal.FreeHGlobal(start); }
        }

        private static TOKEN_STATISTICS GetTokenStatistics(IntPtr token)
        {
            int size = Marshal.SizeOf(typeof(TOKEN_STATISTICS));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                uint returned;
                if (!GetTokenInformation(token, TOKEN_INFORMATION_CLASS.TokenStatistics,
                    buffer, (uint)size, out returned) || returned != size)
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                return (TOKEN_STATISTICS)Marshal.PtrToStructure(buffer, typeof(TOKEN_STATISTICS));
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }

        private static string SidToString(IntPtr sid)
        {
            IntPtr output;
            if (!ConvertSidToStringSidW(sid, out output)) throw new Win32Exception(Marshal.GetLastWin32Error());
            try { return Marshal.PtrToStringUni(output); }
            finally { LocalFree(output); }
        }

        public static AliasNamespaceObservation ProbeAliasNamespace()
        {
            uint length = 512;
            StringBuilder remote = new StringBuilder((int)length);
            int status = WNetGetConnectionW("M:", remote, ref length);
            string remoteName = status == 0 ? remote.ToString() : null;
            char[] target = new char[32768];
            uint written = QueryDosDeviceW("M:", target, (uint)target.Length);
            if (written == 0) throw new Win32Exception(Marshal.GetLastWin32Error());
            List<string> targets = ParseMultiString(target, (int)written);
            bool subst = false;
            foreach (string item in targets) if (item.StartsWith("\\??\\", StringComparison.OrdinalIgnoreCase)) subst = true;
            targets.Sort(StringComparer.OrdinalIgnoreCase);
            return new AliasNamespaceObservation
            {
                WNetStatus = status,
                RemoteName = remoteName,
                DosDeviceTargets = targets.ToArray(),
                DosDeviceLooksLikeSubst = subst
            };
        }

        public static AliasMountObservation CaptureAliasMount(string volumeGuid)
        {
            StringBuilder mounted = new StringBuilder(96);
            if (!GetVolumeNameForVolumeMountPointW("M:\\", mounted, (uint)mounted.Capacity))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            uint required;
            GetVolumePathNamesForVolumeNameW(volumeGuid, null, 0, out required);
            int error = Marshal.GetLastWin32Error();
            if (required == 0 || (error != ERROR_INSUFFICIENT_BUFFER && error != ERROR_MORE_DATA))
                throw new Win32Exception(error);
            char[] paths = new char[required + 1];
            if (!GetVolumePathNamesForVolumeNameW(volumeGuid, paths, (uint)paths.Length, out required))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            List<string> parsed = ParseMultiString(paths, (int)required);
            parsed.Sort(StringComparer.OrdinalIgnoreCase);
            return new AliasMountObservation
            {
                MountedVolumeName = mounted.ToString(),
                VolumePathNames = parsed.ToArray(),
                CanonicalDriveType = GetDriveTypeW(volumeGuid),
                MDriveType = GetDriveTypeW("M:\\")
            };
        }

        private static List<string> ParseMultiString(char[] value, int length)
        {
            List<string> output = new List<string>();
            int start = 0;
            int limit = Math.Min(length, value.Length);
            for (int index = 0; index < limit; index++)
            {
                if (value[index] == '\0')
                {
                    if (index > start) output.Add(new string(value, start, index - start));
                    start = index + 1;
                }
            }
            return output;
        }

        public static RestartManagerObservation CaptureRestartManager(string markerPath)
        {
            uint session;
            StringBuilder key = new StringBuilder(33);
            int status = RmStartSession(out session, 0, key);
            if (status != 0) throw new Win32Exception(status);
            int endStatus = 0;
            Exception queryFailure = null;
            RestartManagerObservation result = null;
            try
            {
                status = RmRegisterResources(session, 1, new string[] { markerPath }, 0, null, 0, null);
                if (status != 0) throw new Win32Exception(status);
                uint needed;
                uint count = 0;
                uint reasons = 0;
                status = RmGetList(session, out needed, ref count, null, ref reasons);
                if (status == 0 && needed == 0)
                {
                    result = new RestartManagerObservation
                    {
                        Processes = new RestartManagerProcessObservation[0],
                        RebootReasons = reasons
                    };
                }
                else
                {
                    if (status != ERROR_MORE_DATA || needed == 0) throw new Win32Exception(status);
                    RM_PROCESS_INFO[] records = new RM_PROCESS_INFO[needed];
                    count = needed;
                    status = RmGetList(session, out needed, ref count, records, ref reasons);
                    if (status != 0) throw new Win32Exception(status);
                    List<RestartManagerProcessObservation> output = new List<RestartManagerProcessObservation>();
                    for (int index = 0; index < count; index++)
                        output.Add(new RestartManagerProcessObservation
                        {
                            ProcessId = records[index].Process.ProcessId,
                            ApplicationName = records[index].AppName,
                            ServiceShortName = records[index].ServiceShortName,
                            ApplicationType = (int)records[index].ApplicationType,
                            ApplicationStatus = records[index].AppStatus,
                            TerminalSessionId = records[index].TerminalServicesSessionId,
                            Restartable = records[index].Restartable != 0
                        });
                    output.Sort(delegate(RestartManagerProcessObservation left, RestartManagerProcessObservation right)
                    {
                        int compared = left.ProcessId.CompareTo(right.ProcessId);
                        return compared != 0 ? compared : StringComparer.OrdinalIgnoreCase.Compare(left.ApplicationName, right.ApplicationName);
                    });
                    result = new RestartManagerObservation { Processes = output.ToArray(), RebootReasons = reasons };
                }
            }
            catch (Exception exception) { queryFailure = exception; }
            finally
            {
                endStatus = RmEndSession(session);
            }
            if (endStatus != 0 && queryFailure != null)
                throw new AggregateException("RESTART_MANAGER_QUERY_AND_CLOSE_FAILED",
                    new Win32Exception(endStatus), queryFailure);
            if (endStatus != 0) throw new Win32Exception(endStatus);
            if (queryFailure != null) throw queryFailure;
            if (result == null) throw new InvalidDataException("RESTART_MANAGER_RESULT_MISSING");
            return result;
        }

        private static string ToHex(byte[] bytes)
        {
            StringBuilder output = new StringBuilder(bytes.Length * 2);
            foreach (byte value in bytes) output.Append(value.ToString("X2", CultureInfo.InvariantCulture));
            return output.ToString();
        }
    }
}
