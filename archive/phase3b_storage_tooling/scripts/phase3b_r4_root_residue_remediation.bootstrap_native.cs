using System;
using System.ComponentModel;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Mrie.Phase3BR4R.Bootstrap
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

    public static class Native
    {
        private const uint ExpectedDesiredAccess = 0x00020081;
        private const uint ParentShareMode = 0x00000007;
        private const uint LeafShareMode = 0x00000001;
        private const uint FileAttributeReparsePoint = 0x00000400;
        private const uint FileFlagBackupSemantics = 0x02000000;
        private const uint FileFlagOpenReparsePoint = 0x00200000;
        private const uint FileOpenReparsePoint = 0x00200000;
        private const uint FileDirectoryFile = 0x00000001;
        private const uint FileNonDirectoryFile = 0x00000040;
        private const uint FileSynchronousIoNonalert = 0x00000020;
        private const uint FileOpened = 1;
        private const uint OpenExisting = 3;
        private const uint Synchronize = 0x00100000;
        private const uint FileTypeDisk = 0x00000001;
        private const int MaximumExactReadBytes = 2097152;

        private enum FileInfoByHandleClass
        {
            FileBasicInfo = 0,
            FileStandardInfo = 1,
            FileAttributeTagInfo = 9,
            FileIdInfo = 18
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FileBasicInfo
        {
            public long CreationTime;
            public long LastAccessTime;
            public long LastWriteTime;
            public long ChangeTime;
            public uint FileAttributes;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FileStandardInfo
        {
            public long AllocationSize;
            public long EndOfFile;
            public uint NumberOfLinks;

            [MarshalAs(UnmanagedType.U1)]
            public bool DeletePending;

            [MarshalAs(UnmanagedType.U1)]
            public bool Directory;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FileAttributeTagInfo
        {
            public uint FileAttributes;
            public uint ReparseTag;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FileId128
        {
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)]
            public byte[] Identifier;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct FileIdInfo
        {
            public ulong VolumeSerialNumber;
            public FileId128 FileId;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct UnicodeString
        {
            public ushort Length;
            public ushort MaximumLength;
            public IntPtr Buffer;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct ObjectAttributes
        {
            public uint Length;
            public IntPtr RootDirectory;
            public IntPtr ObjectName;
            public uint Attributes;
            public IntPtr SecurityDescriptor;
            public IntPtr SecurityQualityOfService;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct IoStatusBlock
        {
            public IntPtr Status;
            public UIntPtr Information;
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
            FileInfoByHandleClass fileInformationClass,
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

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern uint GetFileType(SafeFileHandle handle);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool CloseHandle(IntPtr handle);

        [DllImport("ntdll.dll")]
        private static extern uint RtlNtStatusToDosError(int status);

        [DllImport("ntdll.dll")]
        private static extern int NtCreateFile(
            out SafeFileHandle fileHandle,
            uint desiredAccess,
            ref ObjectAttributes objectAttributes,
            out IoStatusBlock ioStatusBlock,
            IntPtr allocationSize,
            uint fileAttributes,
            uint shareAccess,
            uint createDisposition,
            uint createOptions,
            IntPtr eaBuffer,
            uint eaLength
        );

        public static SafeFileHandle OpenNoFollow(
            string path,
            uint desiredAccess,
            uint shareMode
        )
        {
            if (String.IsNullOrEmpty(path))
            {
                throw new ArgumentException("An absolute path is required.", "path");
            }
            if (!Path.IsPathRooted(path) || Path.GetFullPath(path) != path)
            {
                throw new ArgumentException("The path must be absolute and normalized.", "path");
            }
            AssertAccessContract(desiredAccess, shareMode, true);
            SafeFileHandle handle = CreateFileW(
                path,
                desiredAccess,
                shareMode,
                IntPtr.Zero,
                OpenExisting,
                FileFlagBackupSemantics | FileFlagOpenReparsePoint,
                IntPtr.Zero
            );
            if (handle == null || handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                if (handle != null)
                {
                    handle.Dispose();
                }
                throw new Win32Exception(error, "The absolute no-follow open failed.");
            }
            return handle;
        }

        public static SafeFileHandle OpenRelativeNoFollow(
            SafeFileHandle parent,
            string name,
            uint desiredAccess,
            uint shareMode,
            bool directory
        )
        {
            AssertOpenHandle(parent, "parent");
            ValidateRelativeName(name);
            AssertAccessContract(desiredAccess, shareMode, directory);

            IntPtr nameBuffer = IntPtr.Zero;
            IntPtr unicodeBuffer = IntPtr.Zero;
            bool parentReferenceAdded = false;
            SafeFileHandle result = null;
            try
            {
                parent.DangerousAddRef(ref parentReferenceAdded);
                nameBuffer = Marshal.StringToHGlobalUni(name);
                UnicodeString unicodeName = new UnicodeString
                {
                    Length = checked((ushort)(name.Length * 2)),
                    MaximumLength = checked((ushort)(name.Length * 2)),
                    Buffer = nameBuffer
                };
                unicodeBuffer = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(UnicodeString)));
                Marshal.StructureToPtr(unicodeName, unicodeBuffer, false);
                ObjectAttributes attributes = new ObjectAttributes
                {
                    Length = (uint)Marshal.SizeOf(typeof(ObjectAttributes)),
                    RootDirectory = parent.DangerousGetHandle(),
                    ObjectName = unicodeBuffer,
                    Attributes = 0x00000040,
                    SecurityDescriptor = IntPtr.Zero,
                    SecurityQualityOfService = IntPtr.Zero
                };
                IoStatusBlock ioStatus;
                uint options = FileOpenReparsePoint
                    | FileSynchronousIoNonalert
                    | (directory ? FileDirectoryFile : FileNonDirectoryFile);
                int status = NtCreateFile(
                    out result,
                    desiredAccess | Synchronize,
                    ref attributes,
                    out ioStatus,
                    IntPtr.Zero,
                    0x00000080,
                    shareMode,
                    1,
                    options,
                    IntPtr.Zero,
                    0
                );
                if (status < 0)
                {
                    int error = unchecked((int)RtlNtStatusToDosError(status));
                    if (result != null)
                    {
                        result.Dispose();
                    }
                    throw new Win32Exception(error, "The retained-parent no-follow open failed.");
                }
                if (result == null || result.IsInvalid)
                {
                    if (result != null)
                    {
                        result.Dispose();
                    }
                    throw new InvalidOperationException("NtCreateFile returned an invalid handle.");
                }
                if (ioStatus.Information != new UIntPtr(FileOpened))
                {
                    result.Dispose();
                    throw new InvalidOperationException("NtCreateFile did not report FILE_OPENED.");
                }
                return result;
            }
            finally
            {
                if (unicodeBuffer != IntPtr.Zero)
                {
                    Marshal.FreeHGlobal(unicodeBuffer);
                }
                if (nameBuffer != IntPtr.Zero)
                {
                    Marshal.FreeHGlobal(nameBuffer);
                }
                if (parentReferenceAdded)
                {
                    parent.DangerousRelease();
                }
            }
        }

        public static FileEvidence InspectFile(SafeFileHandle handle)
        {
            AssertOpenHandle(handle, "handle");
            FileBasicInfo basic = QueryStruct<FileBasicInfo>(
                handle,
                FileInfoByHandleClass.FileBasicInfo
            );
            FileStandardInfo standard = QueryStruct<FileStandardInfo>(
                handle,
                FileInfoByHandleClass.FileStandardInfo
            );
            FileAttributeTagInfo tag = QueryStruct<FileAttributeTagInfo>(
                handle,
                FileInfoByHandleClass.FileAttributeTagInfo
            );
            FileIdInfo id = QueryStruct<FileIdInfo>(
                handle,
                FileInfoByHandleClass.FileIdInfo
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

        public static byte[] ReadExactBytes(SafeFileHandle handle, int maximumBytes)
        {
            AssertOpenHandle(handle, "handle");
            if (maximumBytes < 1 || maximumBytes > MaximumExactReadBytes)
            {
                throw new ArgumentOutOfRangeException(
                    "maximumBytes",
                    "The exact-read bound must be between 1 and 2097152 bytes."
                );
            }
            if (GetFileType(handle) != FileTypeDisk)
            {
                throw new InvalidOperationException("The exact-read handle is not a disk file.");
            }

            FileAttributeTagInfo tag = QueryStruct<FileAttributeTagInfo>(
                handle,
                FileInfoByHandleClass.FileAttributeTagInfo
            );
            if (
                tag.ReparseTag != 0
                || (tag.FileAttributes & FileAttributeReparsePoint) != 0
            )
            {
                throw new InvalidOperationException("The exact-read source is a reparse point.");
            }
            FileStandardInfo before = QueryStruct<FileStandardInfo>(
                handle,
                FileInfoByHandleClass.FileStandardInfo
            );
            if (before.Directory || before.DeletePending)
            {
                throw new InvalidOperationException("The exact-read source is not a stable file.");
            }
            if (before.EndOfFile < 0 || before.EndOfFile > maximumBytes)
            {
                throw new InvalidOperationException("The exact-read source exceeds its bound.");
            }

            int expectedLength = checked((int)before.EndOfFile);
            byte[] bytes = new byte[expectedLength];
            bool referenceAdded = false;
            try
            {
                handle.DangerousAddRef(ref referenceAdded);
                using (
                    SafeFileHandle borrowed = new SafeFileHandle(
                        handle.DangerousGetHandle(),
                        false
                    )
                )
                using (FileStream stream = new FileStream(borrowed, FileAccess.Read, 4096, false))
                {
                    if (!stream.CanRead || !stream.CanSeek)
                    {
                        throw new InvalidOperationException("The exact-read handle is not seekable.");
                    }
                    stream.Position = 0;
                    int offset = 0;
                    while (offset < expectedLength)
                    {
                        int count = stream.Read(bytes, offset, expectedLength - offset);
                        if (count <= 0)
                        {
                            throw new EndOfStreamException("The exact-read source ended early.");
                        }
                        offset += count;
                    }
                    if (stream.ReadByte() != -1)
                    {
                        throw new InvalidOperationException("The exact-read source grew.");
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

            FileStandardInfo after = QueryStruct<FileStandardInfo>(
                handle,
                FileInfoByHandleClass.FileStandardInfo
            );
            if (
                after.Directory
                || after.DeletePending
                || after.EndOfFile != before.EndOfFile
                || after.AllocationSize != before.AllocationSize
                || after.NumberOfLinks != before.NumberOfLinks
            )
            {
                throw new InvalidOperationException("The exact-read source metadata changed.");
            }
            return bytes;
        }

        public static void CloseChecked(SafeFileHandle handle)
        {
            AssertOpenHandle(handle, "handle");
            bool referenceAdded = false;
            int error = 0;
            bool closed = false;
            try
            {
                handle.DangerousAddRef(ref referenceAdded);
                closed = CloseHandle(handle.DangerousGetHandle());
                if (!closed)
                {
                    error = Marshal.GetLastWin32Error();
                }
                else
                {
                    handle.SetHandleAsInvalid();
                }
            }
            finally
            {
                if (referenceAdded)
                {
                    handle.DangerousRelease();
                }
                handle.Dispose();
            }
            if (!closed)
            {
                throw new Win32Exception(error, "CloseHandle failed.");
            }
        }

        public static void AssertNativeBehaviorContract()
        {
            if (IntPtr.Size != 8)
            {
                throw new InvalidOperationException("The bootstrap-native contract requires x64.");
            }
            AssertAbiSize<FileBasicInfo>(40);
            AssertAbiOffset<FileBasicInfo>("CreationTime", 0);
            AssertAbiOffset<FileBasicInfo>("LastAccessTime", 8);
            AssertAbiOffset<FileBasicInfo>("LastWriteTime", 16);
            AssertAbiOffset<FileBasicInfo>("ChangeTime", 24);
            AssertAbiOffset<FileBasicInfo>("FileAttributes", 32);
            AssertAbiSize<FileStandardInfo>(24);
            AssertAbiOffset<FileStandardInfo>("AllocationSize", 0);
            AssertAbiOffset<FileStandardInfo>("EndOfFile", 8);
            AssertAbiOffset<FileStandardInfo>("NumberOfLinks", 16);
            AssertAbiOffset<FileStandardInfo>("DeletePending", 20);
            AssertAbiOffset<FileStandardInfo>("Directory", 21);
            AssertAbiSize<FileAttributeTagInfo>(8);
            AssertAbiOffset<FileAttributeTagInfo>("FileAttributes", 0);
            AssertAbiOffset<FileAttributeTagInfo>("ReparseTag", 4);
            AssertAbiSize<FileId128>(16);
            AssertAbiOffset<FileId128>("Identifier", 0);
            AssertAbiSize<FileIdInfo>(24);
            AssertAbiOffset<FileIdInfo>("VolumeSerialNumber", 0);
            AssertAbiOffset<FileIdInfo>("FileId", 8);
            AssertAbiSize<UnicodeString>(16);
            AssertAbiOffset<UnicodeString>("Length", 0);
            AssertAbiOffset<UnicodeString>("MaximumLength", 2);
            AssertAbiOffset<UnicodeString>("Buffer", 8);
            AssertAbiSize<ObjectAttributes>(48);
            AssertAbiOffset<ObjectAttributes>("Length", 0);
            AssertAbiOffset<ObjectAttributes>("RootDirectory", 8);
            AssertAbiOffset<ObjectAttributes>("ObjectName", 16);
            AssertAbiOffset<ObjectAttributes>("Attributes", 24);
            AssertAbiOffset<ObjectAttributes>("SecurityDescriptor", 32);
            AssertAbiOffset<ObjectAttributes>("SecurityQualityOfService", 40);
            AssertAbiSize<IoStatusBlock>(16);
            AssertAbiOffset<IoStatusBlock>("Status", 0);
            AssertAbiOffset<IoStatusBlock>("Information", 8);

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
                "InspectFile",
                typeof(FileEvidence),
                typeof(SafeFileHandle)
            );
            AssertPublicStaticMethod(
                "ReadExactBytes",
                typeof(byte[]),
                typeof(SafeFileHandle),
                typeof(int)
            );
            AssertPublicStaticMethod(
                "CloseChecked",
                typeof(void),
                typeof(SafeFileHandle)
            );

            ValidateRelativeName("launcher.ps1");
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
                    throw new InvalidOperationException("The child-name contract drifted.");
                }
            }
        }

        private static void AssertAccessContract(
            uint desiredAccess,
            uint shareMode,
            bool directory
        )
        {
            uint expectedShareMode = directory ? ParentShareMode : LeafShareMode;
            if (desiredAccess != ExpectedDesiredAccess || shareMode != expectedShareMode)
            {
                throw new ArgumentException("The frozen access/share contract drifted.");
            }
        }

        private static void AssertOpenHandle(SafeFileHandle handle, string parameterName)
        {
            if (handle == null || handle.IsInvalid || handle.IsClosed)
            {
                throw new ArgumentException("The handle is unavailable.", parameterName);
            }
        }

        private static void ValidateRelativeName(string name)
        {
            if (
                String.IsNullOrEmpty(name)
                || name == "."
                || name == ".."
                || name.Length > 255
                || name.IndexOf('\0') >= 0
                || name.IndexOf('\\') >= 0
                || name.IndexOf('/') >= 0
                || name.IndexOf(':') >= 0
                || name.EndsWith(".", StringComparison.Ordinal)
                || name.EndsWith(" ", StringComparison.Ordinal)
            )
            {
                throw new ArgumentException(
                    "A retained-parent operation requires one child name.",
                    "name"
                );
            }
        }

        private static T QueryStruct<T>(
            SafeFileHandle handle,
            FileInfoByHandleClass informationClass
        ) where T : struct
        {
            int size = Marshal.SizeOf(typeof(T));
            IntPtr buffer = Marshal.AllocHGlobal(size);
            try
            {
                if (
                    !GetFileInformationByHandleEx(
                        handle,
                        informationClass,
                        buffer,
                        (uint)size
                    )
                )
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

        private static string ToHex(byte[] bytes)
        {
            if (bytes == null || bytes.Length != 16)
            {
                throw new InvalidOperationException("The file ID width drifted.");
            }
            return BitConverter.ToString(bytes).Replace("-", "");
        }

        private static void AssertAbiSize<T>(int expected) where T : struct
        {
            int observed = Marshal.SizeOf(typeof(T));
            if (observed != expected)
            {
                throw new InvalidOperationException(
                    String.Format(
                        "ABI size drift for {0}: expected {1}, observed {2}.",
                        typeof(T).Name,
                        expected,
                        observed
                    )
                );
            }
        }

        private static void AssertAbiOffset<T>(string field, int expected) where T : struct
        {
            int observed = Marshal.OffsetOf(typeof(T), field).ToInt32();
            if (observed != expected)
            {
                throw new InvalidOperationException(
                    String.Format(
                        "ABI offset drift for {0}.{1}: expected {2}, observed {3}.",
                        typeof(T).Name,
                        field,
                        expected,
                        observed
                    )
                );
            }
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
                    String.Format("The bootstrap-native export {0} drifted.", name)
                );
            }
        }
    }
}
