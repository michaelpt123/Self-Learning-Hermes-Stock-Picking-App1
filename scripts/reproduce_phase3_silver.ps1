$rawArguments = @($args)
$Mode = ""
$ReproductionId = ""
$Scenario = "SUCCESS"

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)

function Write-ReducedRehearsalRefusal {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ReasonCode,

        [Parameter(Mandatory = $true)]
        [string]$Reason
    )

    $refusal = [ordered]@{
        schema_version = "mrie.phase3d_silver_reproduction_entry.v3"
        mode = "REHEARSAL"
        scenario = "INVALID_OR_ABSENT"
        reproduction_id = "INVALID_OR_ABSENT"
        assurance_profile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        atomic_filesystem_capacity_enforcement = $false
        outside_root_filesystem_effects = "NOT_VERIFIED"
        network_egress_protection = $false
        native_egress = "NOT_VERIFIED"
        clean_environment_proof = $false
        hermeticity = $false
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
        status = "REFUSED"
        terminal_stage = "ARGUMENTS"
        reason_code = $ReasonCode
        reason = $Reason
        authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
        completed_at = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
    }
    [Console]::Out.WriteLine(($refusal | ConvertTo-Json -Compress -Depth 6))
}

$seenOptions = [System.Collections.Generic.HashSet[string]]::new(
    [System.StringComparer]::Ordinal
)
$argumentError = $null
for ($argumentIndex = 0; $argumentIndex -lt $rawArguments.Count; $argumentIndex += 2) {
    if ($argumentIndex + 1 -ge $rawArguments.Count) {
        $argumentError = "WRAPPER_ARGUMENT_VALUE_MISSING"
        break
    }
    $option = [string]$rawArguments[$argumentIndex]
    $value = [string]$rawArguments[$argumentIndex + 1]
    if ($option -cnotin @("-Mode", "-ReproductionId", "-Scenario")) {
        $argumentError = "WRAPPER_UNEXPECTED_ARGUMENTS"
        break
    }
    if (-not $seenOptions.Add($option)) {
        $argumentError = "WRAPPER_DUPLICATE_ARGUMENT"
        break
    }
    switch -CaseSensitive ($option) {
        "-Mode" { $Mode = $value }
        "-ReproductionId" { $ReproductionId = $value }
        "-Scenario" { $Scenario = $value }
    }
}
$recognizableRehearsal = [string]::Equals(
    $Mode,
    "REHEARSAL",
    [System.StringComparison]::OrdinalIgnoreCase
)
if ($null -ne $argumentError -or -not $seenOptions.Contains("-Mode")) {
    Write-ReducedRehearsalRefusal `
        -ReasonCode $(if ($null -ne $argumentError) { $argumentError } else { "WRAPPER_MODE_MISSING" }) `
        -Reason "The exact public argument contract was not satisfied."
    exit 2
}
if (-not $seenOptions.Contains("-ReproductionId")) {
    Write-ReducedRehearsalRefusal `
        -ReasonCode "WRAPPER_REPRODUCTION_ID_MISSING" `
        -Reason "The exact public argument contract was not satisfied."
    exit 2
}
if ($Mode -cnotin @("REHEARSAL", "AUTHORIZED_REPRODUCTION")) {
    if ($recognizableRehearsal) {
        Write-ReducedRehearsalRefusal `
            -ReasonCode "WRAPPER_MODE_CASE_REJECTED" `
            -Reason "Mode must match the exact case-sensitive REHEARSAL value."
        exit 2
    }
    throw "Mode must match one exact case-sensitive governed value."
}
if ($Scenario -cnotin @("SUCCESS", "INJECT_FAILURE_AFTER_OUTPUT")) {
    if ($recognizableRehearsal) {
        Write-ReducedRehearsalRefusal `
            -ReasonCode "WRAPPER_SCENARIO_REJECTED" `
            -Reason "Scenario must match one exact case-sensitive rehearsal value."
        exit 2
    }
    throw "Scenario must match one exact case-sensitive governed value."
}
if ($ReproductionId -cnotmatch "^[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?$") {
    if ($recognizableRehearsal) {
        Write-ReducedRehearsalRefusal `
            -ReasonCode "WRAPPER_REPRODUCTION_ID_REJECTED" `
            -Reason "ReproductionId must be canonical lowercase ASCII."
        exit 2
    }
    throw "ReproductionId must be canonical lowercase ASCII."
}
if ($Mode -ceq "AUTHORIZED_REPRODUCTION" -and $Scenario -cne "SUCCESS") {
    throw "AUTHORIZED_REPRODUCTION does not permit an injected scenario."
}

$expectedRoot = "C:\Projects\Market Rotation Intelligence Engine"
$expectedBasePythonRoot = "C:\Users\Michael\AppData\Local\Programs\Python\Python312"
$trustedSyntheticAssuranceProfile = "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1"
$exactDataBearingAssuranceProfile = "EXACT_DATA_BEARING_CONTAINMENT_V1"
$trustedSyntheticSuccessStatus = "PASS_SYNTHETIC_NONSECURITY"
$staticIntegrationLifecycle = (
    "TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_CANDIDATE / " +
    "PENDING_FRESH_INDEPENDENT_REVIEW / STATIC_ONLY / " +
    "RULE80_STATIC_INTEGRATION_ACCEPTED / RULE80_INDEPENDENT_REVIEW_APPROVED / " +
    "ELIGIBLE_GATE_STRUCTURALLY_BOUND / GATE_UNEXECUTED / " +
    "RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / EXTERNAL_GIT_CLOSURE_UNSET / " +
    "RULE71_ENTRYPOINT_NOT_EXECUTABLE / RUNTIME_EVIDENCE_NOT_PRODUCED / " +
    "EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY"
)
$coordinatorWholeRunSeconds = 3600
# The coordinator may enter both its ordinary fail-closed finalizer and its
# outer precommit recovery after the shared execution deadline.  Reserve a
# fixed 300-second envelope for command termination/drain, the separately
# bounded 30-second cleanup/validation windows, 10-second terminal-evidence
# windows, exact rollback, and native-handle release.  Outer recovery alone is
# bounded by at least (4 * 30) + 10 = 130 seconds; the larger envelope also
# covers an ordinary finalizer that escapes into that recovery.  Repeated
# interruption remains bounded because the launcher kills the entire Job after
# this grace.
$coordinatorFinalizationGraceSeconds = 300
$coordinatorLaunchWaitSeconds = (
    $coordinatorWholeRunSeconds + $coordinatorFinalizationGraceSeconds
)
$singleLaunchEnvelopeSeconds = $coordinatorLaunchWaitSeconds + 300
$pairedLaunchEnvelopeSeconds = (2 * $coordinatorLaunchWaitSeconds) + 300
$outerJobActiveProcessLimit = 64
$maximumPublicProvenanceArgumentCharacters = 24576
$maximumRawArgumentCharacters = 27000
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
if ($projectRoot -cne $expectedRoot) {
    throw "MRIE root mismatch."
}
if (
    [IntPtr]::Size -ne 8 -or
    [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne
        [System.Runtime.InteropServices.Architecture]::X64
) {
    throw "The governed wrapper requires the frozen Windows x64 native ABI."
}

function Assert-DirectPathChain {
    param(
        [Parameter(Mandatory = $true)]
        [string]$AuthorizedRoot,

        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [bool]$LeafMustBeFile
    )

    $rootAbsolute = [System.IO.Path]::GetFullPath($AuthorizedRoot).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $absolute = [System.IO.Path]::GetFullPath($LiteralPath)
    $rootPrefix = $rootAbsolute + [System.IO.Path]::DirectorySeparatorChar
    if (
        $absolute -cne $rootAbsolute -and
        -not $absolute.StartsWith($rootPrefix, [System.StringComparison]::Ordinal)
    ) {
        throw "A governed path escaped the authorized MRIE root."
    }
    $rootAttributes = [System.IO.File]::GetAttributes($rootAbsolute)
    if (
        ($rootAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($rootAttributes -band [System.IO.FileAttributes]::Device) -ne 0 -or
        ($rootAttributes -band [System.IO.FileAttributes]::Directory) -eq 0
    ) {
        throw "The authorized MRIE root is not a direct directory."
    }
    if ($absolute -ceq $rootAbsolute) {
        if ($LeafMustBeFile) {
            throw "The governed root cannot be used as a file."
        }
        return
    }
    $relative = $absolute.Substring($rootPrefix.Length)
    $parts = $relative.Split(
        [char[]]@([System.IO.Path]::DirectorySeparatorChar),
        [System.StringSplitOptions]::RemoveEmptyEntries
    )
    $cursor = $rootAbsolute
    for ($index = 0; $index -lt $parts.Count; $index += 1) {
        $cursor = [System.IO.Path]::Combine($cursor, $parts[$index])
        if (-not [System.IO.File]::Exists($cursor) -and -not [System.IO.Directory]::Exists($cursor)) {
            throw "A required governed path component is unavailable."
        }
        $attributes = [System.IO.File]::GetAttributes($cursor)
        if (
            ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            ($attributes -band [System.IO.FileAttributes]::Device) -ne 0
        ) {
            throw "A governed path component is a prohibited reparse point or device."
        }
        $isLeaf = $index -eq ($parts.Count - 1)
        $isDirectory = ($attributes -band [System.IO.FileAttributes]::Directory) -ne 0
        if ((-not $isLeaf -and -not $isDirectory) -or ($isLeaf -and $LeafMustBeFile -and $isDirectory)) {
            throw "A governed path component has the wrong file type."
        }
    }
}

function New-MrieNativePathType {
    $assemblyName = [System.Reflection.AssemblyName]::new("MriePhase3DNativePathAssembly")
    $assemblyBuilder = [System.Reflection.Emit.AssemblyBuilder]::DefineDynamicAssembly(
        $assemblyName,
        [System.Reflection.Emit.AssemblyBuilderAccess]::Run
    )
    $moduleBuilder = $assemblyBuilder.DefineDynamicModule("MriePhase3DNativePathModule")
    $typeAttributes = (
        [System.Reflection.TypeAttributes]::Public -bor
        [System.Reflection.TypeAttributes]::Sealed -bor
        [System.Reflection.TypeAttributes]::Abstract
    )
    $typeBuilder = $moduleBuilder.DefineType("MriePhase3DNativePath", $typeAttributes)
    $methodAttributes = (
        [System.Reflection.MethodAttributes]::Public -bor
        [System.Reflection.MethodAttributes]::Static -bor
        [System.Reflection.MethodAttributes]::PinvokeImpl
    )
    $preserveSig = [System.Reflection.MethodImplAttributes]::PreserveSig

    $createFile = $typeBuilder.DefinePInvokeMethod(
        "CreateFileW",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [IntPtr],
        [Type[]]@(
            [string], [uint32], [uint32], [IntPtr], [uint32], [uint32], [IntPtr]
        ),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::Unicode
    )
    $createFile.SetImplementationFlags($createFile.GetMethodImplementationFlags() -bor $preserveSig)

    $getInformation = $typeBuilder.DefinePInvokeMethod(
        "GetFileInformationByHandle",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [bool],
        [Type[]]@([IntPtr], [IntPtr]),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::Unicode
    )
    $getInformation.SetImplementationFlags(
        $getInformation.GetMethodImplementationFlags() -bor $preserveSig
    )

    $getFinalPath = $typeBuilder.DefinePInvokeMethod(
        "GetFinalPathNameByHandleW",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [uint32],
        [Type[]]@([IntPtr], [System.Text.StringBuilder], [uint32], [uint32]),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::Unicode
    )
    $getFinalPath.SetImplementationFlags($getFinalPath.GetMethodImplementationFlags() -bor $preserveSig)

    $closeHandle = $typeBuilder.DefinePInvokeMethod(
        "CloseHandle",
        "kernel32.dll",
        $methodAttributes,
        [System.Reflection.CallingConventions]::Standard,
        [bool],
        [Type[]]@([IntPtr]),
        [System.Runtime.InteropServices.CallingConvention]::Winapi,
        [System.Runtime.InteropServices.CharSet]::Unicode
    )
    $closeHandle.SetImplementationFlags($closeHandle.GetMethodImplementationFlags() -bor $preserveSig)

    $additionalNativeMethods = @(
        [ordered]@{
            Name = "CreateJobObjectW"
            ReturnType = [IntPtr]
            ParameterTypes = [Type[]]@([IntPtr], [string])
        },
        [ordered]@{
            Name = "SetInformationJobObject"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@([IntPtr], [int32], [IntPtr], [uint32])
        },
        [ordered]@{
            Name = "QueryInformationJobObject"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@(
                [IntPtr], [int32], [IntPtr], [uint32], [IntPtr]
            )
        },
        [ordered]@{
            Name = "InitializeProcThreadAttributeList"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@([IntPtr], [uint32], [uint32], [IntPtr])
        },
        [ordered]@{
            Name = "UpdateProcThreadAttribute"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@(
                [IntPtr], [uint32], [UIntPtr], [IntPtr], [UIntPtr], [IntPtr], [IntPtr]
            )
        },
        [ordered]@{
            Name = "DeleteProcThreadAttributeList"
            ReturnType = [void]
            ParameterTypes = [Type[]]@([IntPtr])
        },
        [ordered]@{
            Name = "CreateProcessW"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@(
                [string],
                [System.Text.StringBuilder],
                [IntPtr],
                [IntPtr],
                [bool],
                [uint32],
                [IntPtr],
                [string],
                [IntPtr],
                [IntPtr]
            )
        },
        [ordered]@{
            Name = "ResumeThread"
            ReturnType = [uint32]
            ParameterTypes = [Type[]]@([IntPtr])
        },
        [ordered]@{
            Name = "WaitForSingleObject"
            ReturnType = [uint32]
            ParameterTypes = [Type[]]@([IntPtr], [uint32])
        },
        [ordered]@{
            Name = "GetExitCodeProcess"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@([IntPtr], [IntPtr])
        },
        [ordered]@{
            Name = "TerminateJobObject"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@([IntPtr], [uint32])
        },
        [ordered]@{
            Name = "GetStdHandle"
            ReturnType = [IntPtr]
            ParameterTypes = [Type[]]@([int32])
        },
        [ordered]@{
            Name = "DuplicateHandle"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@(
                [IntPtr], [IntPtr], [IntPtr], [IntPtr], [uint32], [bool], [uint32]
            )
        },
        [ordered]@{
            Name = "MoveFileExW"
            ReturnType = [bool]
            ParameterTypes = [Type[]]@([string], [string], [uint32])
        }
    )
    foreach ($definition in $additionalNativeMethods) {
        $method = $typeBuilder.DefinePInvokeMethod(
            [string]$definition.Name,
            "kernel32.dll",
            $methodAttributes,
            [System.Reflection.CallingConventions]::Standard,
            [Type]$definition.ReturnType,
            [Type[]]$definition.ParameterTypes,
            [System.Runtime.InteropServices.CallingConvention]::Winapi,
            [System.Runtime.InteropServices.CharSet]::Unicode
        )
        $method.SetImplementationFlags($method.GetMethodImplementationFlags() -bor $preserveSig)
    }
    return $typeBuilder.CreateType()
}

function New-MrieTerminalCommitType {
    # Keep the rename/readback/rollback state machine inside one synchronous CLR
    # call.  PowerShell delivers orderly pipeline cancellation around this call,
    # not between its write-through rename and retained final-path verification.
    $source = @'
using System;
using System.ComponentModel;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Win32.SafeHandles;

public sealed class MriePhase3DTerminalCommitState
{
    public bool Committed { get; private set; }
    public string FinalPath { get; private set; }
    public int ByteCount { get; private set; }
    public string Sha256 { get; private set; }
    public string FileIdentity { get; private set; }

    internal void MarkCommitted(
        string finalPath,
        int byteCount,
        string sha256,
        string fileIdentity)
    {
        FinalPath = finalPath;
        ByteCount = byteCount;
        Sha256 = sha256;
        FileIdentity = fileIdentity;
        System.Threading.Thread.MemoryBarrier();
        Committed = true;
    }
}

public static class MriePhase3DTerminalCommit
{
    private const uint GENERIC_READ = 0x80000000;
    private const uint GENERIC_WRITE = 0x40000000;
    private const uint DELETE = 0x00010000;
    private const uint FILE_SHARE_READ = 0x00000001;
    private const uint FILE_SHARE_DELETE = 0x00000004;
    private const uint CREATE_NEW = 1;
    private const uint FILE_ATTRIBUTE_NORMAL = 0x00000080;
    private const uint FILE_FLAG_WRITE_THROUGH = 0x80000000;
    private const uint MOVEFILE_WRITE_THROUGH = 0x00000008;
    private const int FileDispositionInfo = 4;

    [StructLayout(LayoutKind.Sequential)]
    private struct BY_HANDLE_FILE_INFORMATION
    {
        public uint FileAttributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME CreationTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastAccessTime;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWriteTime;
        public uint VolumeSerialNumber;
        public uint FileSizeHigh;
        public uint FileSizeLow;
        public uint NumberOfLinks;
        public uint FileIndexHigh;
        public uint FileIndexLow;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct FILE_DISPOSITION_INFO
    {
        [MarshalAs(UnmanagedType.Bool)]
        public bool DeleteFile;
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

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool MoveFileExW(
        string existingFileName,
        string newFileName,
        uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool GetFileInformationByHandle(
        SafeFileHandle file,
        out BY_HANDLE_FILE_INFORMATION information);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool SetFileInformationByHandle(
        SafeFileHandle file,
        int informationClass,
        ref FILE_DISPOSITION_INFO information,
        uint bufferSize);

    private static string Identity(SafeFileHandle handle)
    {
        BY_HANDLE_FILE_INFORMATION information;
        if (!GetFileInformationByHandle(handle, out information))
        {
            throw new Win32Exception(Marshal.GetLastWin32Error(),
                "A retained terminal identity is unavailable.");
        }
        return String.Format(
            "{0:X8}:{1:X8}:{2:X8}:{3:X8}",
            information.VolumeSerialNumber,
            information.FileIndexHigh,
            information.FileIndexLow,
            information.NumberOfLinks);
    }

    private static byte[] ReadExact(FileStream stream, int length)
    {
        stream.Position = 0;
        byte[] value = new byte[length];
        int offset = 0;
        while (offset < value.Length)
        {
            int count = stream.Read(value, offset, value.Length - offset);
            if (count == 0)
            {
                throw new InvalidDataException("The terminal readback ended early.");
            }
            offset += count;
        }
        if (stream.ReadByte() != -1)
        {
            throw new InvalidDataException("The terminal readback exceeded its exact bound.");
        }
        return value;
    }

    private static bool SameBytes(byte[] left, byte[] right)
    {
        using (SHA256 sha = SHA256.Create())
        {
            byte[] leftHash = sha.ComputeHash(left);
            byte[] rightHash = sha.ComputeHash(right);
            return CryptographicOperations.FixedTimeEquals(leftHash, rightHash);
        }
    }

    private static string Sha256(byte[] value)
    {
        using (SHA256 sha = SHA256.Create())
        {
            return BitConverter.ToString(sha.ComputeHash(value)).Replace("-", "");
        }
    }

    private static void RollBackRetained(FileStream retained)
    {
        retained.SetLength(0);
        retained.Flush(true);
        FILE_DISPOSITION_INFO disposition = new FILE_DISPOSITION_INFO { DeleteFile = true };
        if (!SetFileInformationByHandle(
            retained.SafeFileHandle,
            FileDispositionInfo,
            ref disposition,
            (uint)Marshal.SizeOf<FILE_DISPOSITION_INFO>()))
        {
            throw new Win32Exception(Marshal.GetLastWin32Error(),
                "The exact retained precommit terminal could not be deleted.");
        }
    }

    public static string Publish(
        string finalPath,
        byte[] bytes,
        MriePhase3DTerminalCommitState state)
    {
        if (String.IsNullOrWhiteSpace(finalPath))
        {
            throw new ArgumentException("A final terminal path is required.", nameof(finalPath));
        }
        if (bytes == null || bytes.Length > 32768)
        {
            throw new ArgumentOutOfRangeException(nameof(bytes));
        }
        if (state == null || state.Committed)
        {
            throw new ArgumentException("A fresh terminal commit state is required.", nameof(state));
        }
        string expectedSha256 = Sha256(bytes);
        string pendingPath = finalPath + ".pending";
        if (File.Exists(finalPath) || Directory.Exists(finalPath) ||
            File.Exists(pendingPath) || Directory.Exists(pendingPath))
        {
            throw new IOException("The wrapper terminal publication namespace is not empty.");
        }

        FileStream retained = null;
        FileStream finalReader = null;
        bool committed = false;
        Exception primary = null;
        Exception rollback = null;
        string retainedIdentity = null;
        try
        {
            SafeFileHandle handle = CreateFileW(
                pendingPath,
                GENERIC_READ | GENERIC_WRITE | DELETE,
                FILE_SHARE_READ | FILE_SHARE_DELETE,
                IntPtr.Zero,
                CREATE_NEW,
                FILE_ATTRIBUTE_NORMAL | FILE_FLAG_WRITE_THROUGH,
                IntPtr.Zero);
            if (handle.IsInvalid)
            {
                int error = Marshal.GetLastWin32Error();
                handle.Dispose();
                throw new Win32Exception(error, "The pending terminal could not be created.");
            }
            retained = new FileStream(handle, FileAccess.ReadWrite, 4096, false);
            retainedIdentity = Identity(retained.SafeFileHandle);
            retained.Write(bytes, 0, bytes.Length);
            retained.Flush(true);
            if (!SameBytes(ReadExact(retained, bytes.Length), bytes))
            {
                throw new InvalidDataException("The pending terminal byte identity drifted.");
            }
            if (!MoveFileExW(pendingPath, finalPath, MOVEFILE_WRITE_THROUGH))
            {
                throw new Win32Exception(Marshal.GetLastWin32Error(),
                    "The wrapper terminal no-replace write-through rename failed.");
            }
            if (!String.Equals(retainedIdentity, Identity(retained.SafeFileHandle),
                StringComparison.Ordinal))
            {
                throw new IOException("The retained terminal identity changed at rename.");
            }

            finalReader = new FileStream(
                finalPath,
                FileMode.Open,
                FileAccess.Read,
                FileShare.Read | FileShare.Write | FileShare.Delete);
            string finalIdentityBefore = Identity(finalReader.SafeFileHandle);
            if (!String.Equals(retainedIdentity, finalIdentityBefore, StringComparison.Ordinal))
            {
                throw new IOException("The final path does not name the retained terminal.");
            }
            byte[] finalBytes = ReadExact(finalReader, bytes.Length);
            string finalIdentityAfter = Identity(finalReader.SafeFileHandle);
            if (!String.Equals(finalIdentityBefore, finalIdentityAfter, StringComparison.Ordinal) ||
                !SameBytes(finalBytes, bytes))
            {
                throw new IOException("The committed terminal final-path identity drifted.");
            }
            committed = true;
            state.MarkCommitted(
                finalPath,
                bytes.Length,
                expectedSha256,
                retainedIdentity);
        }
        catch (Exception error)
        {
            primary = error;
        }
        finally
        {
            if (finalReader != null)
            {
                try { finalReader.Dispose(); }
                catch (Exception error)
                {
                    // Once retained and independently opened final-path
                    // readback has committed the exact bytes, the durable
                    // terminal controls.  A later handle-disposal fault must
                    // not reinterpret or overwrite that committed outcome.
                    if (!committed && primary == null) primary = error;
                }
            }
            if (!committed && retained != null)
            {
                try { RollBackRetained(retained); }
                catch (Exception error) { rollback = error; }
            }
            if (retained != null)
            {
                try { retained.Dispose(); }
                catch (Exception error)
                {
                    if (!committed && primary == null) primary = error;
                }
            }
        }
        if (rollback != null)
        {
            throw new AggregateException(
                "The terminal precommit rollback did not converge.",
                primary ?? new InvalidOperationException("Terminal publication failed."),
                rollback);
        }
        if (primary != null)
        {
            throw new InvalidOperationException("Terminal publication failed closed.", primary);
        }
        if (!committed)
        {
            throw new InvalidOperationException("Terminal publication was not committed.");
        }
        return "COMMITTED_AFTER_RETAINED_FINAL_PATH_READBACK";
    }
}
'@
    $types = Add-Type -TypeDefinition $source -Language CSharp -PassThru -ErrorAction Stop
    return $types | Where-Object { $_.FullName -ceq "MriePhase3DTerminalCommit" }
}

function Get-RetainedDirectoryState {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$Handle,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedPath
    )

    $information = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(52)
    try {
        if (-not $nativePathType.GetMethod("GetFileInformationByHandle").Invoke(
            $null,
            [object[]]@($Handle, $information)
        )) {
            throw "A retained directory identity is unavailable."
        }
        $attributes = [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 0)
        if (
            ($attributes -band 0x00000400) -ne 0 -or
            ($attributes -band 0x00000010) -eq 0
        ) {
            throw "A retained path is not a direct directory."
        }
        $identity = "{0:X8}:{1:X8}:{2:X8}" -f @(
            [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 28),
            [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 44),
            [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 48)
        )
        $finalPathBuffer = [System.Text.StringBuilder]::new(32768)
        $finalPathLength = $nativePathType.GetMethod("GetFinalPathNameByHandleW").Invoke(
            $null,
            [object[]]@($Handle, $finalPathBuffer, [uint32]$finalPathBuffer.Capacity, [uint32]0)
        )
        if ($finalPathLength -eq 0 -or $finalPathLength -ge $finalPathBuffer.Capacity) {
            throw "A retained directory final path is unavailable."
        }
        $observedPath = $finalPathBuffer.ToString()
        if ($observedPath.StartsWith("\\?\", [System.StringComparison]::Ordinal)) {
            $observedPath = $observedPath.Substring(4)
        }
        $observedPath = [System.IO.Path]::GetFullPath($observedPath).TrimEnd(
            [System.IO.Path]::DirectorySeparatorChar
        )
        $expectedAbsolute = [System.IO.Path]::GetFullPath($ExpectedPath).TrimEnd(
            [System.IO.Path]::DirectorySeparatorChar
        )
        if (-not $observedPath.Equals($expectedAbsolute, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "A retained directory resolved outside its exact path."
        }
        $pathAttributes = [System.IO.File]::GetAttributes($expectedAbsolute)
        if (
            ($pathAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            ($pathAttributes -band [System.IO.FileAttributes]::Device) -ne 0 -or
            ($pathAttributes -band [System.IO.FileAttributes]::Directory) -eq 0
        ) {
            throw "A retained directory path changed identity."
        }
        return [ordered]@{
            identity = $identity
            path = $expectedAbsolute
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($information)
    }
}

function Get-RetainedFileState {
    param(
        [Parameter(Mandatory = $true)]
        [System.IO.FileStream]$Stream,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedPath
    )

    $handle = $Stream.SafeFileHandle.DangerousGetHandle()
    if ($handle -eq [IntPtr]::Zero -or $handle -eq [IntPtr]::new(-1)) {
        throw "A retained file handle is invalid."
    }
    $information = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(52)
    try {
        if (-not $nativePathType.GetMethod("GetFileInformationByHandle").Invoke(
            $null,
            [object[]]@($handle, $information)
        )) {
            throw "A retained file identity is unavailable."
        }
        $attributes = [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 0)
        $links = [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 40)
        if (
            ($attributes -band 0x00000400) -ne 0 -or
            ($attributes -band 0x00000010) -ne 0 -or
            ($attributes -band 0x00000040) -ne 0 -or
            $links -ne 1
        ) {
            throw "A retained path is not a unique direct regular file."
        }
        $sizeHigh = [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 32)
        $sizeLow = [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 36)
        $unsignedHigh = [uint32]$sizeHigh
        $unsignedLow = [uint32]$sizeLow
        $byteCount = ([uint64]$unsignedHigh -shl 32) -bor [uint64]$unsignedLow
        if ([uint64]$Stream.Length -ne $byteCount) {
            throw "A retained file size changed through its exact handle."
        }
        $finalPathBuffer = [System.Text.StringBuilder]::new(32768)
        $finalPathLength = $nativePathType.GetMethod("GetFinalPathNameByHandleW").Invoke(
            $null,
            [object[]]@($handle, $finalPathBuffer, [uint32]$finalPathBuffer.Capacity, [uint32]0)
        )
        if ($finalPathLength -eq 0 -or $finalPathLength -ge $finalPathBuffer.Capacity) {
            throw "A retained file final path is unavailable."
        }
        $observedPath = $finalPathBuffer.ToString()
        if ($observedPath.StartsWith("\\?\", [System.StringComparison]::Ordinal)) {
            $observedPath = $observedPath.Substring(4)
        }
        $observedPath = [System.IO.Path]::GetFullPath($observedPath)
        $expectedAbsolute = [System.IO.Path]::GetFullPath($ExpectedPath)
        if (-not $observedPath.Equals($expectedAbsolute, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "A retained file resolved outside its exact path."
        }
        $pathAttributes = [System.IO.File]::GetAttributes($expectedAbsolute)
        if (
            ($pathAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            ($pathAttributes -band [System.IO.FileAttributes]::Device) -ne 0 -or
            ($pathAttributes -band [System.IO.FileAttributes]::Directory) -ne 0
        ) {
            throw "A retained file path changed type."
        }
        return [ordered]@{
            identity = "{0:X8}:{1:X8}:{2:X8}:{3:X8}:{4:X8}:{5:X8}:{6:X8}" -f @(
                [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 28),
                [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 44),
                [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 48),
                $sizeHigh,
                $sizeLow,
                [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 24),
                [System.Runtime.InteropServices.Marshal]::ReadInt32($information, 20)
            )
            path = $expectedAbsolute
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($information)
    }
}

function Open-RetainedDirectory {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [System.Collections.Generic.List[object]]$OwnershipList
    )

    $absolute = [System.IO.Path]::GetFullPath($LiteralPath).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $handle = [IntPtr]::Zero
    $lease = $null
    $published = $false
    try {
        $handle = $nativePathType.GetMethod("CreateFileW").Invoke(
            $null,
            [object[]]@(
                $absolute,
                [uint32]0x00000080,
                [uint32]0x00000001,
                [IntPtr]::Zero,
                [uint32]3,
                [uint32]0x02200000,
                [IntPtr]::Zero
            )
        )
        if ($handle -eq [IntPtr]::Zero -or $handle -eq [IntPtr]::new(-1)) {
            throw "A governed directory could not be retained against replacement."
        }
        $state = Get-RetainedDirectoryState -Handle $handle -ExpectedPath $absolute
        $lease = [ordered]@{
            handle = $handle
            identity = $state.identity
            path = $state.path
            released = $false
        }
        # Ownership is published before this function returns.  If orderly
        # cancellation lands between Add() and the following assignment, the
        # finally block closes and marks the already-published lease released;
        # the outer release pass therefore cannot double-close it.
        $null = $OwnershipList.Add($lease)
        $published = $true
        return $lease
    }
    finally {
        if (
            -not $published -and
            $handle -ne [IntPtr]::Zero -and
            $handle -ne [IntPtr]::new(-1)
        ) {
            $closed = $nativePathType.GetMethod("CloseHandle").Invoke(
                $null,
                [object[]]@($handle)
            )
            if ($null -ne $lease) {
                $lease.released = $true
                $lease.handle = [IntPtr]::Zero
            }
            if (-not $closed) {
                throw "A retained directory handle could not be released after publication failed."
            }
        }
    }
}

function Close-RetainedDirectory {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Lease
    )

    if ($Lease.released -eq $true) {
        return
    }
    $state = Get-RetainedDirectoryState -Handle $Lease.handle -ExpectedPath $Lease.path
    if ($state.identity -cne $Lease.identity) {
        throw "A retained directory handle changed identity before release."
    }
    if (-not $nativePathType.GetMethod("CloseHandle").Invoke(
        $null,
        [object[]]@($Lease.handle)
    )) {
        throw "A retained directory handle could not be released."
    }
    $Lease.released = $true
    $Lease.handle = [IntPtr]::Zero
}

function ConvertTo-MrieWindowsCommandLineArgument {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyString()]
        [string]$Value
    )

    $builder = [System.Text.StringBuilder]::new()
    $null = $builder.Append([char]34)
    $backslashes = 0
    foreach ($character in $Value.ToCharArray()) {
        if ([int]$character -eq 92) {
            $backslashes += 1
            continue
        }
        if ([int]$character -eq 34) {
            if ($backslashes -gt 0) {
                $null = $builder.Append([string]::new([char]92, $backslashes * 2))
            }
            $null = $builder.Append([char]92)
            $null = $builder.Append([char]34)
            $backslashes = 0
            continue
        }
        if ($backslashes -gt 0) {
            $null = $builder.Append([string]::new([char]92, $backslashes))
            $backslashes = 0
        }
        $null = $builder.Append($character)
    }
    if ($backslashes -gt 0) {
        $null = $builder.Append([string]::new([char]92, $backslashes * 2))
    }
    $null = $builder.Append([char]34)
    return $builder.ToString()
}

function Copy-MrieInheritableHandle {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$SourceHandle,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$RecoveryState,

        [Parameter(Mandatory = $true)]
        [string]$OwnershipKey
    )

    if ($SourceHandle -eq [IntPtr]::Zero -or $SourceHandle -eq [IntPtr]::new(-1)) {
        throw "A standard stream handle is unavailable."
    }
    $duplicateBuffer = [System.Runtime.InteropServices.Marshal]::AllocHGlobal([IntPtr]::Size)
    $duplicate = [IntPtr]::Zero
    $published = $false
    try {
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr($duplicateBuffer, [IntPtr]::Zero)
        $currentProcess = [IntPtr]::new(-1)
        if (-not $nativePathType.GetMethod("DuplicateHandle").Invoke(
            $null,
            [object[]]@(
                $currentProcess,
                $SourceHandle,
                $currentProcess,
                $duplicateBuffer,
                [uint32]0,
                $true,
                [uint32]2
            )
        )) {
            throw "A standard stream handle could not be duplicated for exact inheritance."
        }
        $duplicate = [System.Runtime.InteropServices.Marshal]::ReadIntPtr($duplicateBuffer)
        if ($duplicate -eq [IntPtr]::Zero -or $duplicate -eq [IntPtr]::new(-1)) {
            throw "A duplicated standard stream handle is invalid."
        }
        # The recovery map becomes the owner before the handle escapes this
        # helper.  A cancellation between publication and return is therefore
        # recoverable by the enclosing finally block.
        $RecoveryState[$OwnershipKey] = $duplicate
        $published = $true
        return $duplicate
    }
    finally {
        if (
            -not $published -and
            $duplicate -ne [IntPtr]::Zero -and
            $duplicate -ne [IntPtr]::new(-1)
        ) {
            $null = $nativePathType.GetMethod("CloseHandle").Invoke(
                $null,
                [object[]]@($duplicate)
            )
            $RecoveryState[$OwnershipKey] = [IntPtr]::Zero
        }
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($duplicateBuffer)
    }
}

function New-MrieCaptureState {
    param(
        [Parameter(Mandatory = $true)]
        [System.IO.Stream]$Stream
    )

    $buffer = [byte[]]::new(65536)
    return [ordered]@{
        stream = $Stream
        buffer = $buffer
        read_task = $Stream.ReadAsync($buffer, 0, $buffer.Length)
        hasher = [System.Security.Cryptography.IncrementalHash]::CreateHash(
            [System.Security.Cryptography.HashAlgorithmName]::SHA256
        )
        total_bytes = [int64]0
        tail = [byte[]]::new(0)
        complete = $false
        limit_exceeded = $false
        overflow_probe_bytes = [int64]0
        capture_fault = $null
        hasher_disposed = $false
    }
}

function Update-MrieCaptureState {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$State
    )

    if (
        $State.complete -or
        $State.limit_exceeded -or
        $null -ne $State.capture_fault -or
        -not $State.read_task.IsCompleted
    ) {
        return
    }
    try {
        $count = [int]$State.read_task.GetAwaiter().GetResult()
    }
    catch {
        # Capture faults are latched instead of escaping this helper.  The
        # normal wait path fails closed immediately, while recovery can still
        # prove the Job empty and release every native resource.
        $State.capture_fault = "READ_TASK_FAILED"
        return
    }
    if ($count -eq 0) {
        $State.complete = $true
        return
    }
    $remaining = [int64]1048576 - [int64]$State.total_bytes
    $acceptedCount = [int][Math]::Min([int64]$count, $remaining)
    if ($acceptedCount -gt 0) {
        $State.hasher.AppendData($State.buffer, 0, $acceptedCount)
    }
    $State.total_bytes = [int64]$State.total_bytes + $acceptedCount
    $combined = [byte[]]::new($State.tail.Length + $acceptedCount)
    if ($State.tail.Length -gt 0) {
        [Array]::Copy($State.tail, 0, $combined, 0, $State.tail.Length)
    }
    if ($acceptedCount -gt 0) {
        [Array]::Copy($State.buffer, 0, $combined, $State.tail.Length, $acceptedCount)
    }
    $tailCount = [Math]::Min(1024, $combined.Length)
    $nextTail = [byte[]]::new($tailCount)
    [Array]::Copy($combined, $combined.Length - $tailCount, $nextTail, 0, $tailCount)
    $State.tail = $nextTail
    if ($count -gt $acceptedCount) {
        $State.limit_exceeded = $true
        $State.overflow_probe_bytes = [int64]($count - $acceptedCount)
        if ($State.overflow_probe_bytes -ne 1) {
            $State.capture_fault = "OVERFLOW_PROBE_INVALID"
            return
        }
        return
    }
    $nextReadCount = [int][Math]::Min(
        [int64]$State.buffer.Length,
        ([int64]1048576 - [int64]$State.total_bytes) + 1
    )
    $State.read_task = $State.stream.ReadAsync($State.buffer, 0, $nextReadCount)
}

function Complete-MrieCaptureEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$State
    )

    if ($null -ne $State.capture_fault) {
        throw "A coordinator standard stream capture operation failed."
    }
    if (-not $State.complete) {
        throw "A coordinator standard stream did not drain to EOF."
    }
    if ($State.limit_exceeded) {
        throw "A coordinator standard stream crossed its fixed one-mebibyte bound."
    }
    $digest = $State.hasher.GetHashAndReset()
    $State.hasher.Dispose()
    $State.hasher_disposed = $true
    return [ordered]@{
        total_bytes = [int64]$State.total_bytes
        sha256 = ([System.BitConverter]::ToString($digest)).Replace("-", "")
        tail_base64 = [Convert]::ToBase64String($State.tail)
        tail_bytes = $State.tail.Length
        exceeded_limit = $false
        overflow_probe_bytes = [int64]0
    }
}

function Close-MrieCaptureState {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [System.Collections.IDictionary]$State
    )

    if ($null -ne $State -and -not $State.hasher_disposed) {
        $State.hasher.Dispose()
        $State.hasher_disposed = $true
    }
}

function Get-MrieJobAccounting {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$Job
    )

    $information = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(48)
    try {
        [System.Runtime.InteropServices.Marshal]::Copy([byte[]]::new(48), 0, $information, 48)
        if (-not $nativePathType.GetMethod("QueryInformationJobObject").Invoke(
            $null,
            [object[]]@($Job, [int32]1, $information, [uint32]48, [IntPtr]::Zero)
        )) {
            throw "Coordinator Job accounting is unavailable."
        }
        return [ordered]@{
            total_processes = [uint32][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $information,
                36
            )
            active_processes = [uint32][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $information,
                40
            )
            terminated_processes = [uint32][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $information,
                44
            )
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($information)
    }
}

function Get-MrieJobLimitEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [IntPtr]$Job
    )

    $byteCount = 144
    $activeProcessOffset = 40
    $information = [System.Runtime.InteropServices.Marshal]::AllocHGlobal($byteCount)
    try {
        [System.Runtime.InteropServices.Marshal]::Copy(
            [byte[]]::new($byteCount),
            0,
            $information,
            $byteCount
        )
        if (-not $nativePathType.GetMethod("QueryInformationJobObject").Invoke(
            $null,
            [object[]]@($Job, [int32]9, $information, [uint32]$byteCount, [IntPtr]::Zero)
        )) {
            throw "Coordinator Job limits could not be queried."
        }
        $limitFlags = [uint32][System.Runtime.InteropServices.Marshal]::ReadInt32(
            $information,
            16
        )
        return [ordered]@{
            limit_flags = $limitFlags
            kill_on_job_close_configured = ($limitFlags -band 0x00002000) -ne 0
            active_process_limit_configured = ($limitFlags -band 0x00000008) -ne 0
            active_process_limit = [uint32][System.Runtime.InteropServices.Marshal]::ReadInt32(
                $information,
                $activeProcessOffset
            )
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($information)
    }
}

function New-MrieUnicodeEnvironmentBlock {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Environment
    )

    $names = [string[]]$Environment.Keys
    if ($names | Where-Object { $_ -cnotmatch '^[\x21-\x7E]+$' }) {
        throw "Environment names must be printable ASCII for cross-runtime canonical ordering."
    }
    [Array]::Sort($names, [System.StringComparer]::OrdinalIgnoreCase)
    $entries = [System.Collections.Generic.List[string]]::new()
    foreach ($name in $names) {
        $value = [string]$Environment[$name]
        if (
            [string]::IsNullOrEmpty($name) -or
            $name.Contains("=") -or
            $name.Contains([char]0) -or
            $value.Contains([char]0)
        ) {
            throw "The explicit coordinator child environment is invalid."
        }
        $null = $entries.Add($name + "=" + $value)
    }
    $text = [string]::Join([char]0, $entries) + [char]0 + [char]0
    return [System.Runtime.InteropServices.Marshal]::StringToHGlobalUni($text)
}

function Assert-MrieMonotonicBudget {
    param(
        [Parameter(Mandatory = $true)]
        [System.Diagnostics.Stopwatch]$Clock,

        [Parameter(Mandatory = $true)]
        [int64]$LimitMilliseconds,

        [Parameter(Mandatory = $true)]
        [string]$Stage
    )

    if ($Clock.ElapsedMilliseconds -ge $LimitMilliseconds) {
        throw "The absolute monotonic coordinator deadline was exhausted at $Stage."
    }
}

function Invoke-MrieContainedCoordinator {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ApplicationPath,

        [Parameter(Mandatory = $true)]
        [object[]]$ArgumentList,

        [Parameter(Mandatory = $true)]
        [string]$WorkingDirectory,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Environment,

        [Parameter(Mandatory = $true)]
        [int]$RemainingMilliseconds,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$RecoveryState
    )

    $invalidHandle = [IntPtr]::new(-1)
    $job = [IntPtr]::Zero
    $jobInformation = [IntPtr]::Zero
    $attributeSizeBuffer = [IntPtr]::Zero
    $attributeList = [IntPtr]::Zero
    $attributeListInitialized = $false
    $jobValue = [IntPtr]::Zero
    $handleList = [IntPtr]::Zero
    $startupInformation = [IntPtr]::Zero
    $processInformation = [IntPtr]::Zero
    $exitCodeBuffer = [IntPtr]::Zero
    $environmentBlock = [IntPtr]::Zero
    $processHandle = [IntPtr]::Zero
    $threadHandle = [IntPtr]::Zero
    $standardInput = [IntPtr]::Zero
    $standardOutput = [IntPtr]::Zero
    $standardError = [IntPtr]::Zero
    $stdinFile = $null
    $stdoutPipe = $null
    $stderrPipe = $null
    $stdoutCapture = $null
    $stderrCapture = $null
    $processResumed = $false
    $processExited = $false
    $timedOut = $false
    $jobCreated = $false
    $jobLimitsConfigured = $false
    $atomicAssignmentConfigured = $false
    $rootMembershipConfirmed = $false
    $suspendedRootMembership = $null
    $finalJobEmpty = $false
    $finalAccounting = $null
    $jobLimitEvidence = $null
    $releaseError = $null
    $orderlyCancellationCandidate = $false
    $returnResult = $null
    $invokeClock = [System.Diagnostics.Stopwatch]::StartNew()
    $null = $RecoveryState.Clear()
    $RecoveryState["schema_version"] = "mrie.phase3d_outer_job_recovery.v1"
    $RecoveryState["started_at_utc"] = [DateTime]::UtcNow.ToString(
        "yyyy-MM-ddTHH:mm:ss.fffffffZ"
    )
    $RecoveryState["completed_at_utc"] = $null
    $RecoveryState["job_created"] = $false
    $RecoveryState["atomic_assignment_configured"] = $false
    $RecoveryState["root_membership_confirmed_while_suspended"] = $false
    $RecoveryState["process_resumed"] = $false
    $RecoveryState["process_exited"] = $false
    $RecoveryState["termination_requested"] = $false
    $RecoveryState["final_empty_confirmed"] = $false
    $RecoveryState["capture_status"] = "NOT_STARTED"
    $RecoveryState["resource_release_status"] = "PENDING"
    try {
        $coordinatorBudgetMilliseconds = $RemainingMilliseconds - (
            $coordinatorFinalizationGraceSeconds * 1000
        )
        if ($coordinatorBudgetMilliseconds -lt 130000) {
            throw "The shared public deadline lacks the fixed recovery and finalization floor."
        }
        $RecoveryState["absolute_launch_budget_milliseconds"] = [int64]$RemainingMilliseconds
        $RecoveryState["coordinator_budget_milliseconds"] = [int64](
            $coordinatorBudgetMilliseconds
        )
        $RecoveryState["finalization_grace_milliseconds"] = [int64](
            $coordinatorFinalizationGraceSeconds * 1000
        )
        $RecoveryState["recovery_floor_milliseconds"] = [int64]130000
        $RecoveryState["deadline_model"] = (
            "ONE_ABSOLUTE_MONOTONIC_CLOCK__SETUP_LAUNCH_WAIT_CAPTURE_RELEASE_FINALIZATION"
        )
        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "JOB_CREATE"
        $job = $nativePathType.GetMethod("CreateJobObjectW").Invoke(
            $null,
            [object[]]@([IntPtr]::Zero, $null)
        )
        if ($job -eq [IntPtr]::Zero -or $job -eq $invalidHandle) {
            throw "The coordinator containment job could not be created."
        }
        $jobCreated = $true
        $RecoveryState["job_created"] = $true
        $jobInformationByteCount = 144
        $jobInformation = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(
            $jobInformationByteCount
        )
        [System.Runtime.InteropServices.Marshal]::Copy(
            [byte[]]::new($jobInformationByteCount),
            0,
            $jobInformation,
            $jobInformationByteCount
        )
        [System.Runtime.InteropServices.Marshal]::WriteInt32($jobInformation, 16, 0x00002008)
        $activeProcessLimitOffset = 40
        [System.Runtime.InteropServices.Marshal]::WriteInt32(
            $jobInformation,
            $activeProcessLimitOffset,
            $outerJobActiveProcessLimit
        )
        if (-not $nativePathType.GetMethod("SetInformationJobObject").Invoke(
            $null,
            [object[]]@($job, [int32]9, $jobInformation, [uint32]$jobInformationByteCount)
        )) {
            throw "Kill-on-close coordinator containment could not be established."
        }
        $jobLimitsConfigured = $true
        $jobLimitEvidence = Get-MrieJobLimitEvidence -Job $job
        if (
            $jobLimitEvidence.kill_on_job_close_configured -ne $true -or
            $jobLimitEvidence.active_process_limit_configured -ne $true -or
            $jobLimitEvidence.active_process_limit -ne $outerJobActiveProcessLimit
        ) {
            throw "Coordinator Job limits did not read back exactly."
        }

        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "STANDARD_STREAM_SETUP"
        $stdinFile = [System.IO.File]::Open(
            "NUL",
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::ReadWrite
        )
        $standardInput = Copy-MrieInheritableHandle `
            -SourceHandle $stdinFile.SafeFileHandle.DangerousGetHandle() `
            -RecoveryState $RecoveryState `
            -OwnershipKey "standard_input_handle"
        $stdoutPipe = [System.IO.Pipes.AnonymousPipeServerStream]::new(
            [System.IO.Pipes.PipeDirection]::In,
            [System.IO.HandleInheritability]::Inheritable
        )
        $stderrPipe = [System.IO.Pipes.AnonymousPipeServerStream]::new(
            [System.IO.Pipes.PipeDirection]::In,
            [System.IO.HandleInheritability]::Inheritable
        )
        $standardOutput = $stdoutPipe.ClientSafePipeHandle.DangerousGetHandle()
        $standardError = $stderrPipe.ClientSafePipeHandle.DangerousGetHandle()

        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "ATTRIBUTE_LIST_SETUP"
        $attributeSizeBuffer = [System.Runtime.InteropServices.Marshal]::AllocHGlobal([IntPtr]::Size)
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $attributeSizeBuffer,
            [IntPtr]::Zero
        )
        $null = $nativePathType.GetMethod("InitializeProcThreadAttributeList").Invoke(
            $null,
            [object[]]@([IntPtr]::Zero, [uint32]2, [uint32]0, $attributeSizeBuffer)
        )
        $attributeByteCount = [System.Runtime.InteropServices.Marshal]::ReadIntPtr(
            $attributeSizeBuffer
        ).ToInt64()
        if ($attributeByteCount -le 0 -or $attributeByteCount -gt 1048576) {
            throw "The exact process attribute-list size is invalid."
        }
        $attributeList = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(
            [IntPtr]::new($attributeByteCount)
        )
        [System.Runtime.InteropServices.Marshal]::Copy(
            [byte[]]::new([int]$attributeByteCount),
            0,
            $attributeList,
            [int]$attributeByteCount
        )
        if (-not $nativePathType.GetMethod("InitializeProcThreadAttributeList").Invoke(
            $null,
            [object[]]@($attributeList, [uint32]2, [uint32]0, $attributeSizeBuffer)
        )) {
            throw "The exact process attribute list could not be initialized."
        }
        $attributeListInitialized = $true

        $jobValue = [System.Runtime.InteropServices.Marshal]::AllocHGlobal([IntPtr]::Size)
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr($jobValue, $job)
        if (-not $nativePathType.GetMethod("UpdateProcThreadAttribute").Invoke(
            $null,
            [object[]]@(
                $attributeList,
                [uint32]0,
                [UIntPtr]([uint64]0x0002000D),
                $jobValue,
                [UIntPtr]([uint64][IntPtr]::Size),
                [IntPtr]::Zero,
                [IntPtr]::Zero
            )
        )) {
            throw "Atomic coordinator job assignment is unavailable."
        }
        $atomicAssignmentConfigured = $true
        $RecoveryState["atomic_assignment_configured"] = $true

        $handleList = [System.Runtime.InteropServices.Marshal]::AllocHGlobal([IntPtr]::Size * 3)
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr($handleList, 0, $standardInput)
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $handleList,
            [IntPtr]::Size,
            $standardOutput
        )
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $handleList,
            [IntPtr]::Size * 2,
            $standardError
        )
        if (-not $nativePathType.GetMethod("UpdateProcThreadAttribute").Invoke(
            $null,
            [object[]]@(
                $attributeList,
                [uint32]0,
                [UIntPtr]([uint64]0x00020002),
                $handleList,
                [UIntPtr]([uint64]([IntPtr]::Size * 3)),
                [IntPtr]::Zero,
                [IntPtr]::Zero
            )
        )) {
            throw "The exact inherited-handle list could not be established."
        }

        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "STARTUP_INFORMATION_SETUP"
        $startupInformationByteCount = 112
        $startupInformation = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(
            $startupInformationByteCount
        )
        [System.Runtime.InteropServices.Marshal]::Copy(
            [byte[]]::new($startupInformationByteCount),
            0,
            $startupInformation,
            $startupInformationByteCount
        )
        [System.Runtime.InteropServices.Marshal]::WriteInt32(
            $startupInformation,
            0,
            $startupInformationByteCount
        )
        $startupFlagsOffset = 60
        $standardInputOffset = 80
        $attributeListOffset = 104
        [System.Runtime.InteropServices.Marshal]::WriteInt32(
            $startupInformation,
            $startupFlagsOffset,
            0x00000100
        )
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInformation,
            $standardInputOffset,
            $standardInput
        )
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInformation,
            $standardInputOffset + [IntPtr]::Size,
            $standardOutput
        )
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInformation,
            $standardInputOffset + ([IntPtr]::Size * 2),
            $standardError
        )
        [System.Runtime.InteropServices.Marshal]::WriteIntPtr(
            $startupInformation,
            $attributeListOffset,
            $attributeList
        )

        $processInformationByteCount = 24
        $processInformation = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(
            $processInformationByteCount
        )
        [System.Runtime.InteropServices.Marshal]::Copy(
            [byte[]]::new($processInformationByteCount),
            0,
            $processInformation,
            $processInformationByteCount
        )
        $exitCodeBuffer = [System.Runtime.InteropServices.Marshal]::AllocHGlobal(4)
        [System.Runtime.InteropServices.Marshal]::WriteInt32($exitCodeBuffer, 0)

        $commandLineParts = [System.Collections.Generic.List[string]]::new()
        $null = $commandLineParts.Add(
            (ConvertTo-MrieWindowsCommandLineArgument -Value $ApplicationPath)
        )
        foreach ($argument in $ArgumentList) {
            $null = $commandLineParts.Add(
                (ConvertTo-MrieWindowsCommandLineArgument -Value ([string]$argument))
            )
        }
        $commandLineText = [string]::Join(" ", $commandLineParts)
        if ($commandLineText.Length -ge 32767) {
            throw "The exact coordinator command line exceeds the Windows bound."
        }
        $commandLine = [System.Text.StringBuilder]::new($commandLineText)
        $creationFlags = [uint32](0x00000004 -bor 0x00080000 -bor 0x00000400)
        $environmentBlock = New-MrieUnicodeEnvironmentBlock -Environment $Environment
        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "CREATE_PROCESS"
        if (-not $nativePathType.GetMethod("CreateProcessW").Invoke(
            $null,
            [object[]]@(
                $ApplicationPath,
                $commandLine,
                [IntPtr]::Zero,
                [IntPtr]::Zero,
                $true,
                $creationFlags,
                $environmentBlock,
                $WorkingDirectory,
                $startupInformation,
                $processInformation
            )
        )) {
            throw "The atomically contained coordinator process could not be created."
        }
        # Read and publish native ownership before any pipe/capture operation.
        # The finally block also recovers these values directly from the native
        # PROCESS_INFORMATION buffer if cancellation lands before this point.
        $processHandle = [System.Runtime.InteropServices.Marshal]::ReadIntPtr(
            $processInformation,
            0
        )
        $threadHandle = [System.Runtime.InteropServices.Marshal]::ReadIntPtr(
            $processInformation,
            [IntPtr]::Size
        )
        if (
            $processHandle -eq [IntPtr]::Zero -or
            $processHandle -eq $invalidHandle -or
            $threadHandle -eq [IntPtr]::Zero -or
            $threadHandle -eq $invalidHandle
        ) {
            throw "The contained coordinator returned invalid process handles."
        }
        $RecoveryState["process_handle"] = $processHandle
        $RecoveryState["thread_handle"] = $threadHandle
        $RecoveryState["process_created"] = $true
        $stdoutPipe.DisposeLocalCopyOfClientHandle()
        $stderrPipe.DisposeLocalCopyOfClientHandle()
        $stdoutCapture = New-MrieCaptureState -Stream $stdoutPipe
        $stderrCapture = New-MrieCaptureState -Stream $stderrPipe
        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "SUSPENDED_MEMBERSHIP_READBACK"
        $suspendedRootMembership = Get-MrieJobAccounting -Job $job
        if (
            $suspendedRootMembership.active_processes -ne 1 -or
            $suspendedRootMembership.total_processes -ne 1 -or
            $suspendedRootMembership.terminated_processes -ne 0
        ) {
            throw "Atomic coordinator Job membership was not exact while suspended."
        }
        $rootMembershipConfirmed = $true
        $RecoveryState["root_membership_confirmed_while_suspended"] = $true
        $RecoveryState["suspended_root_membership"] = $suspendedRootMembership
        # Record the cleanup-grace obligation before the native resume call;
        # an interrupt may arrive after the thread runs but before Invoke returns.
        $processResumed = $true
        $orderlyCancellationCandidate = $true
        $RecoveryState["process_resumed"] = $true
        Assert-MrieMonotonicBudget `
            -Clock $invokeClock `
            -LimitMilliseconds $coordinatorBudgetMilliseconds `
            -Stage "RESUME_PROCESS"
        $resumeResult = $nativePathType.GetMethod("ResumeThread").Invoke(
            $null,
            [object[]]@($threadHandle)
        )
        if ([uint32]$resumeResult -ne [uint32]1) {
            throw "The contained coordinator could not be resumed."
        }
        while ($true) {
            Update-MrieCaptureState -State $stdoutCapture
            Update-MrieCaptureState -State $stderrCapture
            if (
                $null -ne $stdoutCapture.capture_fault -or
                $null -ne $stderrCapture.capture_fault
            ) {
                throw "A coordinator standard stream capture operation failed."
            }
            if ($stdoutCapture.limit_exceeded -or $stderrCapture.limit_exceeded) {
                throw "A coordinator standard stream crossed its fixed one-mebibyte bound."
            }
            $waitResult = [uint32]$nativePathType.GetMethod("WaitForSingleObject").Invoke(
                $null,
                [object[]]@($processHandle, [uint32]100)
            )
            if ($waitResult -eq 0) {
                $processExited = $true
                $RecoveryState["process_exited"] = $true
                break
            }
            if ($waitResult -ne 258) {
                throw "The contained coordinator wait failed closed."
            }
            if ($invokeClock.ElapsedMilliseconds -ge $coordinatorBudgetMilliseconds) {
                $timedOut = $true
                throw "The contained coordinator exceeded the shared public-invocation bound."
            }
        }
        if (-not $nativePathType.GetMethod("GetExitCodeProcess").Invoke(
            $null,
            [object[]]@($processHandle, $exitCodeBuffer)
        )) {
            throw "The contained coordinator exit code is unavailable."
        }
        $exitCode = [System.Runtime.InteropServices.Marshal]::ReadInt32($exitCodeBuffer)
        if ($exitCode -eq 259) {
            throw "The contained coordinator remained active after its process signaled."
        }
        while ($true) {
            Update-MrieCaptureState -State $stdoutCapture
            Update-MrieCaptureState -State $stderrCapture
            if (
                $null -ne $stdoutCapture.capture_fault -or
                $null -ne $stderrCapture.capture_fault
            ) {
                throw "A coordinator standard stream capture operation failed."
            }
            if ($stdoutCapture.limit_exceeded -or $stderrCapture.limit_exceeded) {
                throw "A coordinator standard stream crossed its fixed one-mebibyte bound."
            }
            $finalAccounting = Get-MrieJobAccounting -Job $job
            if (
                $finalAccounting.active_processes -eq 0 -and
                $stdoutCapture.complete -and
                $stderrCapture.complete
            ) {
                $finalJobEmpty = $true
                break
            }
            if ($invokeClock.ElapsedMilliseconds -ge $coordinatorBudgetMilliseconds) {
                $timedOut = $true
                throw "Outer Job final-empty and stream-drain proof exceeded the shared deadline."
            }
            [System.Threading.Thread]::Sleep(10)
        }
        $stdoutEvidence = Complete-MrieCaptureEvidence -State $stdoutCapture
        $stderrEvidence = Complete-MrieCaptureEvidence -State $stderrCapture
        $orderlyCancellationCandidate = $false
        $returnResult = [ordered]@{
            exit_code = $exitCode
            outer_job_evidence = [ordered]@{
                started_at_utc = $RecoveryState.started_at_utc
                completed_at_utc = $null
                elapsed_monotonic_milliseconds = $null
                absolute_launch_budget_milliseconds = [int64]$RemainingMilliseconds
                coordinator_budget_milliseconds = [int64]$coordinatorBudgetMilliseconds
                finalization_grace_milliseconds = [int64](
                    $coordinatorFinalizationGraceSeconds * 1000
                )
                recovery_floor_milliseconds = [int64]130000
                deadline_model = (
                    "ONE_ABSOLUTE_MONOTONIC_CLOCK__SETUP_LAUNCH_WAIT_CAPTURE_RELEASE_FINALIZATION"
                )
                job_created = $jobCreated
                kill_on_close_configured = $jobLimitsConfigured
                queried_limits = $jobLimitEvidence
                atomic_assignment_configured = $atomicAssignmentConfigured
                root_membership_confirmed = $rootMembershipConfirmed
                suspended_root_membership = $suspendedRootMembership
                total_processes = $finalAccounting.total_processes
                terminated_processes = $finalAccounting.terminated_processes
                active_processes_after = $finalAccounting.active_processes
                process_tree_status = "EMPTY"
                final_empty_confirmed = $finalJobEmpty
                cancellation_requested = $false
                termination_requested = $false
                resource_release_status = "PENDING"
            }
            outer_stream_capture = [ordered]@{
                capture_status = "COMPLETE"
                stdin_contract = "CLOSED_NUL_NONINTERACTIVE"
                inherited_handle_count = 3
                inherited_handle_policy = "EXPLICIT_ATTRIBUTE_LIST_ONLY"
                stdout = $stdoutEvidence
                stderr = $stderrEvidence
            }
        }
        $RecoveryState["capture_status"] = "COMPLETE"
        $RecoveryState["stdout"] = $stdoutEvidence
        $RecoveryState["stderr"] = $stderrEvidence
        return $returnResult
    }
    catch {
        # Ordinary invariant/runtime failures pass through catch and terminate
        # immediately.  PowerShell orderly pipeline cancellation bypasses catch,
        # leaving the bounded coordinator finalization grace enabled.
        $orderlyCancellationCandidate = $false
        $RecoveryState["failure_type"] = $_.Exception.GetType().FullName
        throw
    }
    finally {
        $finalizationClock = [System.Diagnostics.Stopwatch]::StartNew()
        $RecoveryState["finalization_started_at_utc"] = [DateTime]::UtcNow.ToString(
            "yyyy-MM-ddTHH:mm:ss.fffffffZ"
        )
        $RecoveryState["finalization_deadline_milliseconds"] = [int64](
            $coordinatorFinalizationGraceSeconds * 1000
        )
        $RecoveryState["synchronous_release_preemption"] = (
            "MONOTONIC_CHECKED_BETWEEN_OPERATIONS__NATIVE_RELEASE_CALL_NOT_PREEMPTED"
        )
        # Recover every native process/standard-input handle from its durable
        # in-memory owner before any cancellation cleanup decision.
        if (
            $processInformation -ne [IntPtr]::Zero -and
            ($processHandle -eq [IntPtr]::Zero -or $processHandle -eq $invalidHandle)
        ) {
            $processHandle = [System.Runtime.InteropServices.Marshal]::ReadIntPtr(
                $processInformation,
                0
            )
        }
        if (
            $processInformation -ne [IntPtr]::Zero -and
            ($threadHandle -eq [IntPtr]::Zero -or $threadHandle -eq $invalidHandle)
        ) {
            $threadHandle = [System.Runtime.InteropServices.Marshal]::ReadIntPtr(
                $processInformation,
                [IntPtr]::Size
            )
        }
        if (
            ($standardInput -eq [IntPtr]::Zero -or $standardInput -eq $invalidHandle) -and
            $RecoveryState.Contains("standard_input_handle")
        ) {
            $standardInput = [IntPtr]$RecoveryState["standard_input_handle"]
        }
        try {
            try {
                # PowerShell guarantees finally on orderly pipeline cancellation
                # even when Ctrl+C does not surface through catch.  Give the
                # coordinator its bounded cleanup/evidence window first.
                if (
                    $processResumed -and
                    -not $processExited -and
                    -not $timedOut -and
                    $orderlyCancellationCandidate
                ) {
                    $RecoveryState["cancellation_requested"] = $true
                    $graceClock = [System.Diagnostics.Stopwatch]::StartNew()
                    while (
                        $graceClock.Elapsed.TotalSeconds -le
                        $coordinatorFinalizationGraceSeconds -and
                        $finalizationClock.Elapsed.TotalSeconds -le
                        $coordinatorFinalizationGraceSeconds -and
                        $invokeClock.ElapsedMilliseconds -le $RemainingMilliseconds
                    ) {
                        Update-MrieCaptureState -State $stdoutCapture
                        Update-MrieCaptureState -State $stderrCapture
                        $graceWait = [uint32]$nativePathType.GetMethod(
                            "WaitForSingleObject"
                        ).Invoke(
                            $null,
                            [object[]]@($processHandle, [uint32]100)
                        )
                        if ($graceWait -eq 0) {
                            $processExited = $true
                            $RecoveryState["process_exited"] = $true
                            break
                        }
                        if ($graceWait -ne 258) {
                            break
                        }
                    }
                }
            }
            catch {
                if ($null -eq $releaseError) {
                    $releaseError = $_.Exception
                }
            }
            finally {
                # Termination and kill-on-close release are nested below the
                # grace path so another interruption cannot bypass containment.
                if (
                    $job -ne [IntPtr]::Zero -and
                    $job -ne $invalidHandle
                ) {
                    try {
                        if (-not $finalJobEmpty) {
                            $RecoveryState["termination_requested"] = $true
                            if (-not $nativePathType.GetMethod("TerminateJobObject").Invoke(
                                $null,
                                [object[]]@($job, [uint32]0xE00A)
                            )) {
                                throw "The coordinator containment job could not be terminated."
                            }
                            $terminationClock = [System.Diagnostics.Stopwatch]::StartNew()
                            while (
                                $terminationClock.Elapsed.TotalSeconds -le
                                $coordinatorFinalizationGraceSeconds -and
                                $finalizationClock.Elapsed.TotalSeconds -le
                                $coordinatorFinalizationGraceSeconds -and
                                $invokeClock.ElapsedMilliseconds -le $RemainingMilliseconds
                            ) {
                                if ($null -ne $stdoutCapture) {
                                    Update-MrieCaptureState -State $stdoutCapture
                                }
                                if ($null -ne $stderrCapture) {
                                    Update-MrieCaptureState -State $stderrCapture
                                }
                                $finalAccounting = Get-MrieJobAccounting -Job $job
                                if ($finalAccounting.active_processes -eq 0) {
                                    $finalJobEmpty = $true
                                    break
                                }
                                [System.Threading.Thread]::Sleep(10)
                            }
                            if (-not $finalJobEmpty) {
                                throw (
                                    "The terminated coordinator Job did not reach a proven empty state " +
                                    "inside the shared deadline."
                                )
                            }
                        }
                    }
                    catch {
                        if ($null -eq $releaseError) {
                            $releaseError = $_.Exception
                        }
                    }
                    finally {
                        if ($null -ne $finalAccounting) {
                            $RecoveryState["final_accounting"] = $finalAccounting
                        }
                        $RecoveryState["final_empty_confirmed"] = $finalJobEmpty
                        if (
                            $finalJobEmpty -and
                            $null -ne $stdoutCapture -and
                            $null -ne $stderrCapture -and
                            -not $stdoutCapture.limit_exceeded -and
                            -not $stderrCapture.limit_exceeded -and
                            $null -eq $stdoutCapture.capture_fault -and
                            $null -eq $stderrCapture.capture_fault
                        ) {
                            $drainClock = [System.Diagnostics.Stopwatch]::StartNew()
                            while (
                                (-not $stdoutCapture.complete -or -not $stderrCapture.complete) -and
                                -not $stdoutCapture.limit_exceeded -and
                                -not $stderrCapture.limit_exceeded -and
                                $null -eq $stdoutCapture.capture_fault -and
                                $null -eq $stderrCapture.capture_fault -and
                                $drainClock.Elapsed.TotalSeconds -le
                                $coordinatorFinalizationGraceSeconds -and
                                $finalizationClock.Elapsed.TotalSeconds -le
                                $coordinatorFinalizationGraceSeconds -and
                                $invokeClock.ElapsedMilliseconds -le $RemainingMilliseconds
                            ) {
                                Update-MrieCaptureState -State $stdoutCapture
                                Update-MrieCaptureState -State $stderrCapture
                                if (-not $stdoutCapture.complete -or -not $stderrCapture.complete) {
                                    [System.Threading.Thread]::Sleep(10)
                                }
                            }
                            if (
                                $stdoutCapture.complete -and
                                $stderrCapture.complete -and
                                -not $stdoutCapture.hasher_disposed -and
                                -not $stderrCapture.hasher_disposed
                            ) {
                                $RecoveryState["stdout"] = Complete-MrieCaptureEvidence `
                                    -State $stdoutCapture
                                $RecoveryState["stderr"] = Complete-MrieCaptureEvidence `
                                    -State $stderrCapture
                                $RecoveryState["capture_status"] = "COMPLETE"
                            }
                        }
                        if (
                            $null -ne $stdoutCapture -and
                            $null -ne $stderrCapture -and
                            ($stdoutCapture.limit_exceeded -or $stderrCapture.limit_exceeded)
                        ) {
                            $RecoveryState["capture_status"] = "OUTPUT_LIMIT"
                            $RecoveryState["stdout_overflow_probe_bytes"] = (
                                $stdoutCapture.overflow_probe_bytes
                            )
                            $RecoveryState["stderr_overflow_probe_bytes"] = (
                                $stderrCapture.overflow_probe_bytes
                            )
                        }
                        if (
                            $null -ne $stdoutCapture -and
                            $null -ne $stderrCapture -and
                            (
                                $null -ne $stdoutCapture.capture_fault -or
                                $null -ne $stderrCapture.capture_fault
                            )
                        ) {
                            $RecoveryState["capture_status"] = "CAPTURE_FAULT"
                            $RecoveryState["stdout_capture_fault"] = (
                                $stdoutCapture.capture_fault
                            )
                            $RecoveryState["stderr_capture_fault"] = (
                                $stderrCapture.capture_fault
                            )
                        }
                        try {
                            if (-not $nativePathType.GetMethod("CloseHandle").Invoke(
                                $null,
                                [object[]]@($job)
                            )) {
                                throw (
                                    "The coordinator containment job handle could not be released."
                                )
                            }
                        }
                        catch {
                            if ($null -eq $releaseError) {
                                $releaseError = $_.Exception
                            }
                        }
                        $job = [IntPtr]::Zero
                    }
                }
            }
        }
        finally {
            foreach ($captureState in @($stderrCapture, $stdoutCapture)) {
                try {
                    Close-MrieCaptureState -State $captureState
                }
                catch {
                    if ($null -eq $releaseError) {
                        $releaseError = $_.Exception
                    }
                }
            }
            foreach ($handle in @(
                $threadHandle,
                $processHandle,
                $standardInput
            )) {
                if ($handle -ne [IntPtr]::Zero -and $handle -ne $invalidHandle) {
                    try {
                        if (-not $nativePathType.GetMethod("CloseHandle").Invoke(
                            $null,
                            [object[]]@($handle)
                        )) {
                            throw "A coordinator process handle could not be released."
                        }
                    }
                    catch {
                        if ($null -eq $releaseError) {
                            $releaseError = $_.Exception
                        }
                    }
                }
            }
            $RecoveryState["thread_handle"] = [IntPtr]::Zero
            $RecoveryState["process_handle"] = [IntPtr]::Zero
            $RecoveryState["standard_input_handle"] = [IntPtr]::Zero
            foreach ($pipe in @($stderrPipe, $stdoutPipe)) {
                if ($null -ne $pipe) {
                    try {
                        $pipe.Dispose()
                    }
                    catch {
                        if ($null -eq $releaseError) {
                            $releaseError = $_.Exception
                        }
                    }
                }
            }
            if ($null -ne $stdinFile) {
                try {
                    $stdinFile.Dispose()
                }
                catch {
                    if ($null -eq $releaseError) {
                        $releaseError = $_.Exception
                    }
                }
            }
            if ($attributeListInitialized) {
                try {
                    $null = $nativePathType.GetMethod("DeleteProcThreadAttributeList").Invoke(
                        $null,
                        [object[]]@($attributeList)
                    )
                }
                catch {
                    if ($null -eq $releaseError) {
                        $releaseError = $_.Exception
                    }
                }
            }
            foreach ($allocation in @(
                $exitCodeBuffer,
                $processInformation,
                $startupInformation,
                $handleList,
                $jobValue,
                $attributeList,
                $attributeSizeBuffer,
                $jobInformation
            )) {
                if ($allocation -ne [IntPtr]::Zero) {
                    try {
                        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($allocation)
                    }
                    catch {
                        if ($null -eq $releaseError) {
                            $releaseError = $_.Exception
                        }
                    }
                }
            }
            if ($environmentBlock -ne [IntPtr]::Zero) {
                try {
                    [System.Runtime.InteropServices.Marshal]::FreeHGlobal($environmentBlock)
                }
                catch {
                    if ($null -eq $releaseError) {
                        $releaseError = $_.Exception
                    }
                }
            }
        }
        if ($null -ne $releaseError) {
            $RecoveryState["resource_release_status"] = "FAILED"
            $RecoveryState["finalization_elapsed_milliseconds"] = [int64](
                $finalizationClock.ElapsedMilliseconds
            )
            $RecoveryState["completed_at_utc"] = [DateTime]::UtcNow.ToString(
                "yyyy-MM-ddTHH:mm:ss.fffffffZ"
            )
            throw "Coordinator process-tree containment could not be released safely."
        }
        $RecoveryState["resource_release_status"] = "COMPLETE"
        $RecoveryState["finalization_elapsed_milliseconds"] = [int64](
            $finalizationClock.ElapsedMilliseconds
        )
        $RecoveryState["completed_at_utc"] = [DateTime]::UtcNow.ToString(
            "yyyy-MM-ddTHH:mm:ss.fffffffZ"
        )
        $RecoveryState["elapsed_monotonic_milliseconds"] = [int64](
            $invokeClock.ElapsedMilliseconds
        )
        $RecoveryState["absolute_deadline_respected"] = (
            $invokeClock.ElapsedMilliseconds -le $RemainingMilliseconds
        )
        if ($null -ne $returnResult) {
            $returnResult.outer_job_evidence.resource_release_status = "COMPLETE"
            $returnResult.outer_job_evidence.completed_at_utc = (
                $RecoveryState.completed_at_utc
            )
            $returnResult.outer_job_evidence.elapsed_monotonic_milliseconds = [int64](
                $invokeClock.ElapsedMilliseconds
            )
            $returnResult.outer_job_evidence.absolute_deadline_respected = (
                $invokeClock.ElapsedMilliseconds -le $RemainingMilliseconds
            )
            $returnResult.outer_job_evidence.finalization_elapsed_milliseconds = [int64](
                $finalizationClock.ElapsedMilliseconds
            )
        }
    }
}

Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $projectRoot -LeafMustBeFile $false

if ($Mode -ceq "AUTHORIZED_REPRODUCTION") {
    $refusal = [ordered]@{
        schema_version = "mrie.phase3d_silver_reproduction_entry.v3"
        lifecycle = $staticIntegrationLifecycle
        checkpoint = "PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"
        mode = "AUTHORIZED_REPRODUCTION"
        scenario = "SUCCESS"
        reproduction_id = $ReproductionId
        assurance_profile = $exactDataBearingAssuranceProfile
        status = "REFUSED"
        terminal_stage = "AUTHORITY"
        reason_code = "AUTHORIZED_REPRODUCTION_DORMANT"
        reason = (
            "Live reproduction is not executable in this preparation candidate; " +
            "a separate authorized, implemented, frozen, and reviewed launcher candidate is required."
        )
        authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
        completed_at = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
    }
    [Console]::Out.WriteLine(($refusal | ConvertTo-Json -Compress -Depth 4))
    exit 2
}

# REHEARSAL binds the reduced profile internally.  There is deliberately no
# caller-controlled assurance-profile parameter and no fallback profile.  The
# accepted Rule 81 inputs needed to cross the process-creation boundary remain
# unset, so this static integration candidate must refuse before native type
# construction, Python resolution, filesystem state change, or child creation.
$rehearsalBlockers = @(
    "RUNTIME_INPUT_UNSET",
    "PROJECT_LOCAL_CPYTHON_BASE_UNSET",
    "PROJECT_LOCAL_DEPENDENCY_SITE_UNSET",
    "POWERSHELL7_IDENTITY_UNSET",
    "POWERSHELL7_UNAVAILABLE",
    "EXTERNAL_GIT_CLOSURE_UNSET",
    "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_SOURCE_IDENTITY_UNSET",
    "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY_UNSET"
)
$rehearsalRefusal = [ordered]@{
    schema_version = "mrie.phase3d_silver_reproduction_entry.v3"
    lifecycle = $staticIntegrationLifecycle
    checkpoint = "PHASE_3D_TRUSTED_SYNTHETIC_NO_PROTECTED_DATA_GATE_STATIC_INTEGRATION"
    mode = "REHEARSAL"
    scenario = $Scenario
    reproduction_id = $ReproductionId
    assurance_profile = $trustedSyntheticAssuranceProfile
    identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
    same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
    same_account_concurrent_mutation_protection = $false
    filesystem_containment = "NOT_PROVIDED"
    filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
    atomic_filesystem_capacity_enforcement = $false
    outside_root_filesystem_effects = "NOT_VERIFIED"
    network_egress_protection = $false
    native_egress = "NOT_VERIFIED"
    clean_environment_proof = $false
    hermeticity = $false
    accepted_data_access = "PROHIBITED"
    process_tree_containment = "UNPROVABLE"
    permitted_success_status = $trustedSyntheticSuccessStatus
    status = "REFUSED"
    terminal_stage = "RUNTIME_PREFLIGHT"
    reason_code = "TRUSTED_SYNTHETIC_RUNTIME_INPUTS_UNSET"
    blockers = $rehearsalBlockers
    runtime_bindings = [ordered]@{
        powershell7_absolute_path = "UNSET"
        powershell7_exact_version = "UNSET"
        powershell7_byte_count = "UNSET"
        powershell7_sha256 = "UNSET"
        powershell7_provenance = "UNSET"
        project_local_cpython_base = "UNSET"
        project_local_dependency_site = "UNSET"
        external_git_runtime_closure = "UNSET"
        trusted_synthetic_gate_script_identity = "UNSET"
        trusted_synthetic_gate_doctor_identity = "UNSET"
        trusted_synthetic_gate_test_identity = "UNSET"
        trusted_synthetic_gate_runtime_identity = "UNSET"
        trusted_synthetic_gate_dependency_identity = "UNSET"
        trusted_synthetic_gate_source_identity = "UNSET"
        trusted_synthetic_gate_git_identity = "UNSET"
    }
    data_bearing_evidence_consumption = "PROHIBITED"
    authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
    completed_at = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
}
[Console]::Out.WriteLine(($rehearsalRefusal | ConvertTo-Json -Compress -Depth 4))
exit 3

$nativePathType = New-MrieNativePathType
$terminalCommitType = New-MrieTerminalCommitType
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"
$coordinatorPath = Join-Path $projectRoot "scripts\phase3_silver_reproduction.py"
foreach ($path in @($pythonPath, $coordinatorPath)) {
    Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $path -LeafMustBeFile $true
}

$coordinatorSha256 = "FBFA3ACA9312E4AF98464989A9E0F011383AE23F3C3CE54AB71AEF7E4A08EE19"
$pythonSha256 = "0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14"
$bootstrap = @'
import hashlib
import os
import stat
import sys

EXPECTED_ROOT = r"C:\Projects\Market Rotation Intelligence Engine"
EXPECTED_SCRIPT = os.path.join(EXPECTED_ROOT, "scripts", "phase3_silver_reproduction.py")
MAXIMUM = 2 * 1024 * 1024


def verified_code():
    try:
        root, script, expected_sha = sys.argv[1:4]
        root = os.path.abspath(root)
        script = os.path.abspath(script)
        if os.path.normcase(root) != os.path.normcase(EXPECTED_ROOT):
            return None
        if os.path.normcase(script) != os.path.normcase(EXPECTED_SCRIPT):
            return None
        cursor = root
        reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        details = os.lstat(cursor)
        if not stat.S_ISDIR(details.st_mode) or getattr(details, "st_file_attributes", 0) & reparse:
            return None
        for component in ("scripts", "phase3_silver_reproduction.py"):
            cursor = os.path.join(cursor, component)
            details = os.lstat(cursor)
            if stat.S_ISLNK(details.st_mode) or getattr(details, "st_file_attributes", 0) & reparse:
                return None
        before = os.lstat(script)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or not 0 <= before.st_size <= MAXIMUM:
            return None
        descriptor = os.open(script, os.O_RDONLY | getattr(os, "O_BINARY", 0))
        try:
            opened = os.fstat(descriptor)
            payload = b""
            while len(payload) <= MAXIMUM:
                block = os.read(descriptor, min(65536, MAXIMUM + 1 - len(payload)))
                if not block:
                    break
                payload += block
            final_open = os.fstat(descriptor)
        finally:
            os.close(descriptor)
        after = os.lstat(script)
        identity = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns)
        if identity(before) != identity(opened) or identity(before) != identity(final_open):
            return None
        if identity(before) != identity(after) or after.st_nlink != 1:
            return None
        if len(payload) != after.st_size or hashlib.sha256(payload).hexdigest().upper() != expected_sha:
            return None
        sys.argv = [script, *sys.argv[4:]]
        return compile(payload, script, "exec", dont_inherit=True)
    except Exception:
        return None


verified = verified_code()
if verified is None:
    raise SystemExit(24)
exec(verified, {"__name__": "__main__", "__file__": EXPECTED_SCRIPT, "__builtins__": __builtins__})
'@

$arguments = $null

$pythonLock = $null
$coordinatorLock = $null
$wrapperLock = $null
$powerShellLock = $null
$publicProvenanceSecret = $null
$childExitCode = $null
$finalPublicTerminalText = $null
$pendingWrapperTerminalPath = $null
$pendingWrapperTerminalObject = $null
$pendingWrapperTerminalBytes = $null
$pendingWrapperTerminalText = $null
$pendingWrapperExitCode = $null
$lastTerminalCommitState = $null
$lastTerminalCommitPath = $null
$lastTerminalCommitText = $null
$lastTerminalCommitExitCode = $null
$wrapperFailureRecord = $null
$wrapperReleaseFailure = $null
$lastRunRoot = $null
$lastWrapperTerminalPath = $null
$lastOuterJobFinalEmpty = $false
$lastLaunchRecovery = $null
$lastLegLaunchArmed = $false
$lastLaunchMode = $null
$lastLaunchScenario = $null
$lastLaunchReproductionId = $null
$lastCoordinatorTerminalReference = $null
$lastTransactionValidation = $null
$lastPreWrapperCensus = $null
$pairedFailurePublicTerminal = $null
$pairedFailureTerminalReference = $null
$pairedFailureCoordinatorTerminal = $null
$pairedFailureCoordinatorReference = $null
$pairedFailureValidation = $null
$pairedFailurePreWrapperCensus = $null
$pairedFailureCommitted = $false
$legEvidence = [System.Collections.Generic.List[object]]::new()
$wrapperBodyCompleted = $false
$terminalCommittedInsideFinally = $false
$directoryLeases = [System.Collections.Generic.List[object]]::new()
function Get-LockedStreamSha256 {
    param(
        [Parameter(Mandatory = $true)]
        [System.IO.FileStream]$Stream
    )

    $Stream.Position = 0
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hashBytes = $hasher.ComputeHash($Stream)
    }
    finally {
        $hasher.Dispose()
        $Stream.Position = 0
    }
    return ([System.BitConverter]::ToString($hashBytes)).Replace("-", "")
}

function ConvertTo-MrieCanonicalValue {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value
    )

    if ($null -eq $Value) {
        return $null
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $ordered = [ordered]@{}
        $names = [string[]]$Value.Keys
        [Array]::Sort($names, [System.StringComparer]::Ordinal)
        foreach ($name in $names) {
            $ordered[$name] = ConvertTo-MrieCanonicalValue -Value $Value[$name]
        }
        return $ordered
    }
    if ($Value -is [System.Collections.IEnumerable] -and $Value -isnot [string]) {
        $items = [System.Collections.Generic.List[object]]::new()
        foreach ($item in $Value) {
            $null = $items.Add((ConvertTo-MrieCanonicalValue -Value $item))
        }
        # A PowerShell function normally enumerates arrays on return.  Emit the
        # object array as one value so empty, singleton, and nested JSON arrays
        # retain their exact cardinality and shape.
        return ,([object[]]$items.ToArray())
    }
    return $Value
}

function Get-CanonicalJsonBytes {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Value,

        [Parameter()]
        [switch]$AsArray
    )

    $canonical = ConvertTo-MrieCanonicalValue -Value $Value
    $json = if ($AsArray) {
        ConvertTo-Json -InputObject $canonical -Compress -Depth 30 -AsArray
    }
    else {
        ConvertTo-Json -InputObject $canonical -Compress -Depth 30
    }
    return [System.Text.UTF8Encoding]::new($false).GetBytes($json)
}

function Get-BytesSha256 {
    param(
        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes
    )

    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($hasher.ComputeHash($Bytes))).Replace("-", "")
    }
    finally {
        $hasher.Dispose()
    }
}

function Test-MrieExactInteger {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value
    )

    return (
        $Value -is [sbyte] -or
        $Value -is [byte] -or
        $Value -is [int16] -or
        $Value -is [uint16] -or
        $Value -is [int32] -or
        $Value -is [uint32] -or
        $Value -is [int64] -or
        $Value -is [uint64]
    )
}

function Test-MrieExactBoolean {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [bool]$Expected
    )

    return ($Value -is [bool] -and [bool]$Value -eq $Expected)
}

function Test-MrieExactString {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [string]$Expected
    )

    return (
        $Value -is [string] -and
        [string]::Equals(
            [string]$Value,
            $Expected,
            [System.StringComparison]::Ordinal
        )
    )
}

function Assert-MrieExactKeys {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Mapping,

        [Parameter(Mandatory = $true)]
        [string[]]$ExpectedKeys,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $observed = [string[]]@($Mapping.Keys | ForEach-Object { [string]$_ })
    $expected = [string[]]@($ExpectedKeys)
    [Array]::Sort($observed, [System.StringComparer]::Ordinal)
    [Array]::Sort($expected, [System.StringComparer]::Ordinal)
    if ($observed.Count -ne $expected.Count) {
        throw "$Context does not have its exact field allowlist."
    }
    for ($index = 0; $index -lt $expected.Count; $index += 1) {
        if ($observed[$index] -cne $expected[$index]) {
            throw "$Context does not have its exact field allowlist."
        }
    }
}

function Assert-MrieReducedAssurance {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Mapping,

        [Parameter(Mandatory = $true)]
        [string]$ProcessTreeContainment,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    if (
        -not (Test-MrieExactString `
            -Value $Mapping.assurance_profile `
            -Expected "TRUSTED_SYNTHETIC_DRIFT_DETECTION_V1") -or
        -not (Test-MrieExactString `
            -Value $Mapping.identity_assurance `
            -Expected "NOT_SEALED__DRIFT_DETECTION_ONLY") -or
        -not (Test-MrieExactString `
            -Value $Mapping.same_account_concurrent_mutation_assumption `
            -Expected "ABSENT_DURING_GOVERNED_RUN") -or
        -not (Test-MrieExactBoolean `
            -Value $Mapping.same_account_concurrent_mutation_protection -Expected $false) -or
        -not (Test-MrieExactString `
            -Value $Mapping.filesystem_containment `
            -Expected "NOT_PROVIDED") -or
        -not (Test-MrieExactString `
            -Value $Mapping.filesystem_access_evidence `
            -Expected "INCOMPLETE__APPLICATION_DECLARED_ONLY") -or
        -not (Test-MrieExactBoolean `
            -Value $Mapping.atomic_filesystem_capacity_enforcement -Expected $false) -or
        -not (Test-MrieExactString `
            -Value $Mapping.outside_root_filesystem_effects `
            -Expected "NOT_VERIFIED") -or
        -not (Test-MrieExactBoolean `
            -Value $Mapping.network_egress_protection -Expected $false) -or
        -not (Test-MrieExactString `
            -Value $Mapping.native_egress `
            -Expected "NOT_VERIFIED") -or
        -not (Test-MrieExactBoolean -Value $Mapping.clean_environment_proof -Expected $false) -or
        -not (Test-MrieExactBoolean -Value $Mapping.hermeticity -Expected $false) -or
        -not (Test-MrieExactString `
            -Value $Mapping.accepted_data_access `
            -Expected "PROHIBITED") -or
        -not (Test-MrieExactString `
            -Value $Mapping.process_tree_containment `
            -Expected $ProcessTreeContainment)
    ) {
        throw "$Context does not preserve the exact reduced-assurance disclosures."
    }
}

function Test-MrieCanonicalEqual {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Left,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Right
    )

    $leftBytes = Get-CanonicalJsonBytes -Value $Left
    $rightBytes = Get-CanonicalJsonBytes -Value $Right
    return (
        $leftBytes.Length -eq $rightBytes.Length -and
        (Get-BytesSha256 -Bytes $leftBytes) -ceq (Get-BytesSha256 -Bytes $rightBytes)
    )
}

function Test-MrieCanonicalRelativePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if (
        [string]::IsNullOrEmpty($Path) -or
        $Path.Contains("\") -or
        $Path.StartsWith("/", [System.StringComparison]::Ordinal) -or
        $Path.Contains(":")
    ) {
        return $false
    }
    foreach ($segment in $Path.Split('/')) {
        if ([string]::IsNullOrEmpty($segment) -or $segment -in @(".", "..")) {
            return $false
        }
    }
    return $true
}

function Assert-MrieExactChildProjection {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ParentProjection,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ChildProjection,

        [Parameter(Mandatory = $true)]
        [string]$ChildRoot,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $parentPresent = $ParentProjection.state -ceq "PRESENT"
    $childPresent = $ChildProjection.state -ceq "PRESENT"
    $parentDirectories = if ($parentPresent) { @($ParentProjection.directories) } else { @() }
    $parentMembers = if ($parentPresent) { @($ParentProjection.members) } else { @() }
    $childDirectories = if ($childPresent) { @($ChildProjection.directories) } else { @() }
    $childMembers = if ($childPresent) { @($ChildProjection.members) } else { @() }
    $childPrefix = $ChildRoot + "/"
    $projectedDirectories = @(
        $parentDirectories | Where-Object {
            ([string]$_).StartsWith($childPrefix, [System.StringComparison]::Ordinal)
        } | ForEach-Object {
            ([string]$_).Substring($childPrefix.Length)
        }
    )
    $projectedMembers = @(
        $parentMembers | Where-Object {
            ([string]$_.path).StartsWith($childPrefix, [System.StringComparison]::Ordinal)
        } | ForEach-Object {
            [ordered]@{
                path = ([string]$_.path).Substring($childPrefix.Length)
                bytes = $_.bytes
                sha256 = $_.sha256
            }
        }
    )
    $childRootDirectoryPresent = $parentDirectories -ccontains $ChildRoot
    $childRootFilePresent = @(
        $parentMembers | Where-Object { [string]$_.path -ceq $ChildRoot }
    ).Count -ne 0
    if ($childPresent) {
        if (
            -not $parentPresent -or
            -not $childRootDirectoryPresent -or
            $childRootFilePresent -or
            -not (Test-MrieCanonicalEqual `
                -Left $projectedDirectories `
                -Right $childDirectories) -or
            -not (Test-MrieCanonicalEqual -Left $projectedMembers -Right $childMembers)
        ) {
            throw "$Context is not an exact present child projection."
        }
        return
    }
    if (
        $childRootDirectoryPresent -or
        $childRootFilePresent -or
        $projectedDirectories.Count -ne 0 -or
        $projectedMembers.Count -ne 0
    ) {
        throw "$Context is not an exact absent child projection."
    }
}

function Get-MrieExpectedEvidenceReservations {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath
    )

    $artifactPrefix = $RunRelativePath.TrimEnd("/") + "/evidence/artifacts/"
    $fixed = @(
        @("transaction-000-genesis.json", 8388608, "TRANSACTION"),
        @("transaction-010-preflight.json", 32768, "TRANSACTION"),
        @("transaction-020-worker-plan.json", 32768, "TRANSACTION"),
        @("transaction-030-worker-complete.json", 32768, "TRANSACTION"),
        @("transaction-040-cleanup.json", 32768, "TRANSACTION"),
        @("transaction-050-terminal-ready.json", 32768, "TRANSACTION"),
        @("transaction-900-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-901-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-902-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-903-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-904-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-905-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-906-fail-closed.json", 32768, "RECOVERY"),
        @("transaction-907-fail-closed.json", 32768, "RECOVERY"),
        @("namespace-admission.json", 8388608, "CENSUS"),
        @("namespace-preterminal.json", 8388608, "CENSUS"),
        @("namespace-cleanup.json", 8388608, "CENSUS"),
        @("namespace-recovery-900.json", 8388608, "CENSUS"),
        @("namespace-recovery-901.json", 8388608, "CENSUS"),
        @("namespace-recovery-902.json", 8388608, "CENSUS"),
        @("namespace-recovery-903.json", 8388608, "CENSUS"),
        @("namespace-recovery-904.json", 8388608, "CENSUS"),
        @("namespace-recovery-905.json", 8388608, "CENSUS"),
        @("namespace-recovery-906.json", 8388608, "CENSUS"),
        @("namespace-recovery-907.json", 8388608, "CENSUS"),
        @("application-capacity.json", 8388608, "CAPACITY"),
        @("coordinator-evidence.json", 8388608, "COORDINATOR"),
        @("worker-plan.json", 32768, "WORKER"),
        @("worker-claim.json", 32768, "WORKER"),
        @("worker-start.json", 32768, "WORKER"),
        @("worker-result.json", 32768, "WORKER"),
        @("dependency-import-inventory.json", 8388608, "INVENTORY"),
        @("candidate-complete.json", 32768, "WORKER"),
        @("build-import-inventory.json", 8388608, "INVENTORY"),
        @("source-runtime.json", 8388608, "INVENTORY"),
        @("paired-failure-proof.json", 8388608, "PAIR")
    )
    $objects = [System.Collections.Generic.List[object]]::new()
    foreach ($row in $fixed) {
        $null = $objects.Add([ordered]@{
            path = $artifactPrefix + [string]$row[0]
            maximum_bytes = [int64]$row[1]
            classification = [string]$row[2]
            publication = "CREATE_ONCE"
        })
    }
    for ($ordinal = 1; $ordinal -le 46; $ordinal += 1) {
        $stem = "command-{0:D2}" -f $ordinal
        foreach ($suffix in @(
            [ordered]@{ name = ""; maximum_bytes = [int64]32768 },
            [ordered]@{ name = "-invocation"; maximum_bytes = [int64]131072 }
        )) {
            $null = $objects.Add([ordered]@{
                path = $artifactPrefix + $stem + [string]$suffix.name + ".json"
                maximum_bytes = [int64]$suffix.maximum_bytes
                classification = "COMMAND"
                publication = "CREATE_ONCE"
            })
        }
    }
    if ($objects.Count -ne 128) {
        throw "The independently reconstructed Rule 80 artifact reservation count drifted."
    }
    foreach ($terminal in @(
        [ordered]@{ name = "coordinator-terminal.json"; classification = "COORDINATOR_TERMINAL" },
        [ordered]@{ name = "terminal.json"; classification = "WRAPPER_TERMINAL" },
        [ordered]@{ name = "terminal.json.pending"; classification = "WRAPPER_PENDING" }
    )) {
        $null = $objects.Add([ordered]@{
            path = $RunRelativePath.TrimEnd("/") + "/" + [string]$terminal.name
            maximum_bytes = [int64]32768
            classification = [string]$terminal.classification
            publication = "CREATE_ONCE"
        })
    }
    if ($objects.Count -ne 131) {
        throw "The independently reconstructed Rule 80 reservation registry drifted."
    }
    return ,([object[]]$objects.ToArray())
}

function Assert-MrieInventoryRow {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Row,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Row `
        -ExpectedKeys @("directory_count", "entry_count", "file_count", "sha256", "total_bytes") `
        -Context $Context
    foreach ($key in @("directory_count", "entry_count", "file_count", "total_bytes")) {
        if (-not (Test-MrieExactInteger -Value $Row[$key]) -or [int64]$Row[$key] -lt 0) {
            throw "$Context has an invalid exact-integer total."
        }
    }
    if (
        [int64]$Row.entry_count -ne ([int64]$Row.file_count + [int64]$Row.directory_count) -or
        [string]$Row.sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "$Context has invalid inventory arithmetic or identity."
    }
}

function Get-MrieStreamingInventoryIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Members
    )

    $memberByPath = [ordered]@{}
    foreach ($candidateMember in $Members) {
        if ($candidateMember -isnot [System.Collections.IDictionary]) {
            throw "A streaming-inventory member is invalid."
        }
        $candidatePath = [string]$candidateMember.path
        if ($memberByPath.Contains($candidatePath)) {
            throw "A streaming-inventory member path is duplicated."
        }
        $memberByPath[$candidatePath] = $candidateMember
    }
    $orderedPaths = [string[]]@($memberByPath.Keys)
    $componentComparer = [System.Collections.Generic.Comparer[string]]::Create(
        [System.Comparison[string]]{
            param([string]$LeftPath, [string]$RightPath)

            $leftParts = $LeftPath.Split('/')
            $rightParts = $RightPath.Split('/')
            $sharedCount = [Math]::Min($leftParts.Count, $rightParts.Count)
            for ($partIndex = 0; $partIndex -lt $sharedCount; $partIndex += 1) {
                $comparison = [string]::CompareOrdinal(
                    $leftParts[$partIndex],
                    $rightParts[$partIndex]
                )
                if ($comparison -ne 0) {
                    return $comparison
                }
            }
            return $leftParts.Count.CompareTo($rightParts.Count)
        }
    )
    [Array]::Sort($orderedPaths, $componentComparer)
    $orderedMembers = @($orderedPaths | ForEach-Object { $memberByPath[$_] })
    $priorPath = $null
    $fileCount = 0
    $directoryCount = 0
    $totalBytes = [int64]0
    $hasher = [System.Security.Cryptography.IncrementalHash]::CreateHash(
        [System.Security.Cryptography.HashAlgorithmName]::SHA256
    )
    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    try {
        $hasher.AppendData($encoding.GetBytes("MRIE_STREAMING_TREE_INVENTORY_V1`0"))
        foreach ($member in $orderedMembers) {
            if ($member -isnot [System.Collections.IDictionary]) {
                throw "A streaming-inventory member is invalid."
            }
            $path = [string]$member.path
            if (
                -not (Test-MrieCanonicalRelativePath -Path $path) -or
                ($null -ne $priorPath -and $componentComparer.Compare($priorPath, $path) -ge 0)
            ) {
                throw "A streaming-inventory member path is not exact and ordered."
            }
            $priorPath = $path
            if ($member.type -ceq "DIRECTORY") {
                Assert-MrieExactKeys `
                    -Mapping $member `
                    -ExpectedKeys @("path", "type") `
                    -Context "Streaming inventory directory"
                $hasher.AppendData($encoding.GetBytes("D`0$path`0"))
                $directoryCount += 1
                continue
            }
            Assert-MrieExactKeys `
                -Mapping $member `
                -ExpectedKeys @("bytes", "path", "sha256", "type") `
                -Context "Streaming inventory file"
            if (
                $member.type -cne "FILE" -or
                -not (Test-MrieExactInteger -Value $member.bytes) -or
                [int64]$member.bytes -lt 0 -or
                [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "A streaming-inventory file identity is invalid."
            }
            $hasher.AppendData($encoding.GetBytes("F`0$path`0$($member.bytes)`0"))
            $digestBytes = [byte[]]::new(32)
            for ($byteIndex = 0; $byteIndex -lt 32; $byteIndex += 1) {
                $digestBytes[$byteIndex] = [Convert]::ToByte(
                    ([string]$member.sha256).Substring($byteIndex * 2, 2),
                    16
                )
            }
            $hasher.AppendData($digestBytes)
            $fileCount += 1
            $totalBytes += [int64]$member.bytes
        }
        $digest = $hasher.GetHashAndReset()
    }
    finally {
        $hasher.Dispose()
    }
    return [ordered]@{
        file_count = $fileCount
        directory_count = $directoryCount
        entry_count = $fileCount + $directoryCount
        total_bytes = $totalBytes
        sha256 = ([System.BitConverter]::ToString($digest)).Replace("-", "")
    }
}

function Assert-MrieReferenceIdentityEqual {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Left,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Right,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    if (
        -not (Test-MrieCanonicalEqual -Left $Left -Right $Right) -or
        $Left.path -cne $Right.path -or
        $Left.bytes -ne $Right.bytes -or
        $Left.sha256 -cne $Right.sha256
    ) {
        throw "$Context exact reference identity drifted."
    }
}

function Read-MrieCanonicalJsonReference {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Reference,

        [Parameter(Mandatory = $true)]
        [string]$AuthorizedRoot,

        [Parameter(Mandatory = $true)]
        [string]$RequiredRelativePrefix,

        [Parameter(Mandatory = $true)]
        [int64]$MaximumBytes,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Reference `
        -ExpectedKeys @("bytes", "path", "sha256") `
        -Context "$Context reference"
    if (
        -not (Test-MrieExactInteger -Value $Reference.bytes) -or
        [int64]$Reference.bytes -lt 0 -or
        [int64]$Reference.bytes -gt $MaximumBytes -or
        [string]$Reference.sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "$Context reference identity is invalid."
    }
    $relative = [string]$Reference.path
    if (
        [string]::IsNullOrEmpty($relative) -or
        $relative.Contains("\") -or
        $relative.StartsWith("/", [System.StringComparison]::Ordinal) -or
        $relative.Contains(":") -or
        -not $relative.StartsWith(
            $RequiredRelativePrefix.TrimEnd("/") + "/",
            [System.StringComparison]::Ordinal
        )
    ) {
        throw "$Context reference path is outside its exact run namespace."
    }
    foreach ($segment in $relative.Split('/')) {
        if ([string]::IsNullOrEmpty($segment) -or $segment -in @(".", "..")) {
            throw "$Context reference path is not canonical."
        }
    }
    $root = [System.IO.Path]::GetFullPath($AuthorizedRoot).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $absolute = [System.IO.Path]::GetFullPath(
        (Join-Path $root $relative.Replace("/", "\"))
    )
    if (-not $absolute.StartsWith($root + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "$Context reference escaped the authorized root."
    }
    Assert-DirectPathChain `
        -AuthorizedRoot $root `
        -LiteralPath $absolute `
        -LeafMustBeFile $true
    $stream = [System.IO.File]::Open(
        $absolute,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    try {
        $before = Get-RetainedFileState -Stream $stream -ExpectedPath $absolute
        if (
            [int64]$stream.Length -ne [int64]$Reference.bytes -or
            [int64]$stream.Length -gt $MaximumBytes
        ) {
            throw "$Context reference byte count drifted."
        }
        $bytes = [byte[]]::new([int]$stream.Length)
        $offset = 0
        while ($offset -lt $bytes.Length) {
            $count = $stream.Read($bytes, $offset, $bytes.Length - $offset)
            if ($count -le 0) {
                throw "$Context reference ended before its exact byte count."
            }
            $offset += $count
        }
        $after = Get-RetainedFileState -Stream $stream -ExpectedPath $absolute
        if ($before.identity -cne $after.identity) {
            throw "$Context reference changed through its retained handle."
        }
    }
    finally {
        $stream.Dispose()
    }
    if ((Get-BytesSha256 -Bytes $bytes) -cne [string]$Reference.sha256) {
        throw "$Context reference hash drifted."
    }
    $text = [System.Text.UTF8Encoding]::new($false, $true).GetString($bytes)
    $document = ConvertFrom-Json -InputObject $text -AsHashtable -Depth 50
    if ($document -isnot [System.Collections.IDictionary]) {
        throw "$Context reference is not a JSON object."
    }
    $canonical = Get-CanonicalJsonBytes -Value $document
    if (
        $canonical.Length -ne $bytes.Length -or
        (Get-BytesSha256 -Bytes $canonical) -cne (Get-BytesSha256 -Bytes $bytes)
    ) {
        throw "$Context reference is not exact canonical JSON."
    }
    return [ordered]@{
        absolute_path = $absolute
        bytes = $bytes
        document = $document
        reference = $Reference
    }
}

function Assert-MrieOuterLaunchEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$LaunchResult,

        [Parameter(Mandatory = $true)]
        [int]$ExpectedExitCode,

        [Parameter(Mandatory = $true)]
        [int64]$ExpectedLaunchBudgetMilliseconds
    )

    Assert-MrieExactKeys `
        -Mapping $LaunchResult `
        -ExpectedKeys @("exit_code", "outer_job_evidence", "outer_stream_capture") `
        -Context "Contained coordinator result"
    if (
        -not (Test-MrieExactInteger -Value $LaunchResult.exit_code) -or
        [int64]$LaunchResult.exit_code -ne $ExpectedExitCode
    ) {
        throw "The contained coordinator returned an unexpected exit code."
    }
    $job = $LaunchResult.outer_job_evidence
    Assert-MrieExactKeys `
        -Mapping $job `
        -ExpectedKeys @(
            "absolute_deadline_respected", "absolute_launch_budget_milliseconds",
            "active_processes_after", "atomic_assignment_configured",
            "cancellation_requested", "completed_at_utc",
            "coordinator_budget_milliseconds", "deadline_model",
            "elapsed_monotonic_milliseconds", "final_empty_confirmed",
            "finalization_elapsed_milliseconds", "finalization_grace_milliseconds",
            "job_created", "kill_on_close_configured", "process_tree_status",
            "queried_limits", "recovery_floor_milliseconds", "resource_release_status",
            "root_membership_confirmed", "started_at_utc", "suspended_root_membership",
            "terminated_processes", "termination_requested", "total_processes"
        ) `
        -Context "Outer Job evidence"
    if (
        -not (Test-MrieExactBoolean -Value $job.job_created -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.kill_on_close_configured -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.atomic_assignment_configured -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.root_membership_confirmed -Expected $true) -or
        -not (Test-MrieExactInteger -Value $job.active_processes_after) -or
        [int64]$job.active_processes_after -ne 0 -or
        $job.process_tree_status -cne "EMPTY" -or
        -not (Test-MrieExactBoolean -Value $job.final_empty_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.cancellation_requested -Expected $false) -or
        -not (Test-MrieExactBoolean -Value $job.termination_requested -Expected $false) -or
        $job.resource_release_status -cne "COMPLETE" -or
        -not (Test-MrieExactBoolean -Value $job.absolute_deadline_respected -Expected $true) -or
        -not (Test-MrieExactInteger -Value $job.absolute_launch_budget_milliseconds) -or
        [int64]$job.absolute_launch_budget_milliseconds -ne $ExpectedLaunchBudgetMilliseconds -or
        -not (Test-MrieExactInteger -Value $job.coordinator_budget_milliseconds) -or
        [int64]$job.coordinator_budget_milliseconds -ne 3600000 -or
        -not (Test-MrieExactInteger -Value $job.finalization_grace_milliseconds) -or
        [int64]$job.finalization_grace_milliseconds -ne 300000 -or
        -not (Test-MrieExactInteger -Value $job.recovery_floor_milliseconds) -or
        [int64]$job.recovery_floor_milliseconds -ne 130000 -or
        $job.deadline_model -cne (
            "ONE_ABSOLUTE_MONOTONIC_CLOCK__SETUP_LAUNCH_WAIT_CAPTURE_RELEASE_FINALIZATION"
        ) -or
        -not (Test-MrieExactInteger -Value $job.elapsed_monotonic_milliseconds) -or
        [int64]$job.elapsed_monotonic_milliseconds -lt 0 -or
        [int64]$job.elapsed_monotonic_milliseconds -gt $ExpectedLaunchBudgetMilliseconds -or
        -not (Test-MrieExactInteger -Value $job.finalization_elapsed_milliseconds) -or
        [int64]$job.finalization_elapsed_milliseconds -lt 0 -or
        [int64]$job.finalization_elapsed_milliseconds -gt 300000
    ) {
        throw "The outer Job evidence does not prove exact contained completion."
    }
    Assert-MrieExactKeys `
        -Mapping $job.queried_limits `
        -ExpectedKeys @(
            "active_process_limit", "active_process_limit_configured",
            "kill_on_job_close_configured", "limit_flags"
        ) `
        -Context "Outer Job limit evidence"
    Assert-MrieExactKeys `
        -Mapping $job.suspended_root_membership `
        -ExpectedKeys @("active_processes", "terminated_processes", "total_processes") `
        -Context "Suspended outer Job membership"
    if (
        -not (Test-MrieExactInteger -Value $job.queried_limits.active_process_limit) -or
        [int64]$job.queried_limits.active_process_limit -ne 64 -or
        -not (Test-MrieExactBoolean `
            -Value $job.queried_limits.active_process_limit_configured -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $job.queried_limits.kill_on_job_close_configured -Expected $true) -or
        -not (Test-MrieExactInteger -Value $job.queried_limits.limit_flags) -or
        ([int64]$job.queried_limits.limit_flags -band 0x00002008) -ne 0x00002008 -or
        -not (Test-MrieExactInteger -Value $job.suspended_root_membership.active_processes) -or
        [int64]$job.suspended_root_membership.active_processes -ne 1 -or
        -not (Test-MrieExactInteger -Value $job.suspended_root_membership.total_processes) -or
        [int64]$job.suspended_root_membership.total_processes -ne 1 -or
        -not (Test-MrieExactInteger -Value $job.suspended_root_membership.terminated_processes) -or
        [int64]$job.suspended_root_membership.terminated_processes -ne 0 -or
        -not (Test-MrieExactInteger -Value $job.total_processes) -or
        [int64]$job.total_processes -lt 1 -or
        -not (Test-MrieExactInteger -Value $job.terminated_processes) -or
        [int64]$job.terminated_processes -ne 0 -or
        [string]::IsNullOrEmpty([string]$job.started_at_utc) -or
        [string]::IsNullOrEmpty([string]$job.completed_at_utc) -or
        -not ([string]$job.started_at_utc).EndsWith(
            "Z",
            [System.StringComparison]::Ordinal
        ) -or
        -not ([string]$job.completed_at_utc).EndsWith(
            "Z",
            [System.StringComparison]::Ordinal
        )
    ) {
        throw "The outer Job admission evidence is not exact."
    }
    $capture = $LaunchResult.outer_stream_capture
    Assert-MrieExactKeys `
        -Mapping $capture `
        -ExpectedKeys @(
            "capture_status", "inherited_handle_count", "inherited_handle_policy",
            "stderr", "stdin_contract", "stdout"
        ) `
        -Context "Outer stream capture evidence"
    if (
        $capture.capture_status -cne "COMPLETE" -or
        $capture.stdin_contract -cne "CLOSED_NUL_NONINTERACTIVE" -or
        -not (Test-MrieExactInteger -Value $capture.inherited_handle_count) -or
        [int64]$capture.inherited_handle_count -ne 3 -or
        $capture.inherited_handle_policy -cne "EXPLICIT_ATTRIBUTE_LIST_ONLY"
    ) {
        throw "The outer stream inheritance or capture contract is invalid."
    }
    foreach ($channel in @($capture.stdout, $capture.stderr)) {
        Assert-MrieExactKeys `
            -Mapping $channel `
            -ExpectedKeys @(
                "exceeded_limit", "overflow_probe_bytes", "sha256", "tail_base64",
                "tail_bytes", "total_bytes"
            ) `
            -Context "Outer stream channel evidence"
        if (
            -not (Test-MrieExactBoolean -Value $channel.exceeded_limit -Expected $false) -or
            -not (Test-MrieExactInteger -Value $channel.overflow_probe_bytes) -or
            [int64]$channel.overflow_probe_bytes -ne 0 -or
            [string]$channel.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            -not (Test-MrieExactInteger -Value $channel.total_bytes) -or
            [int64]$channel.total_bytes -lt 0 -or
            [int64]$channel.total_bytes -gt 1048576 -or
            -not (Test-MrieExactInteger -Value $channel.tail_bytes) -or
            [int64]$channel.tail_bytes -lt 0 -or
            [int64]$channel.tail_bytes -gt 1024 -or
            [int64]$channel.tail_bytes -gt [int64]$channel.total_bytes
        ) {
            throw "An outer stream channel crossed its exact bounded-capture contract."
        }
        try {
            $tail = [Convert]::FromBase64String([string]$channel.tail_base64)
        }
        catch {
            throw "An outer stream tail is not canonical base64."
        }
        if (
            $tail.Length -ne [int]$channel.tail_bytes -or
            [Convert]::ToBase64String($tail) -cne [string]$channel.tail_base64
        ) {
            throw "An outer stream tail byte count drifted."
        }
    }
}

function Assert-MrieCoordinatorProcessTreeEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Evidence
    )

    Assert-MrieExactKeys `
        -Mapping $Evidence `
        -ExpectedKeys @(
            "active_processes_after", "capture_status",
            "inherited_handle_policy_confirmed", "job_contract",
            "job_limits_confirmed", "job_membership_confirmed", "process_tree_empty",
            "process_tree_status", "proved_for_terminal_pass", "termination_reason"
        ) `
        -Context "Coordinator process-tree evidence"
    if (
        -not (Test-MrieExactBoolean -Value $Evidence.process_tree_empty -Expected $true) -or
        -not (Test-MrieExactInteger -Value $Evidence.active_processes_after) -or
        [int64]$Evidence.active_processes_after -ne 0 -or
        $Evidence.process_tree_status -cne "EMPTY" -or
        $Evidence.capture_status -cne "COMPLETE" -or
        $null -ne $Evidence.termination_reason -or
        -not (Test-MrieExactBoolean `
            -Value $Evidence.job_membership_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $Evidence.job_limits_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $Evidence.inherited_handle_policy_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $Evidence.proved_for_terminal_pass -Expected $true)
    ) {
        throw "The coordinator did not prove an empty contained worker process tree."
    }
    $contract = $Evidence.job_contract
    Assert-MrieExactKeys `
        -Mapping $contract `
        -ExpectedKeys @(
            "active_process_limit", "admission", "creation", "kill_on_close", "name",
            "pass_requires", "resume", "worker_query_before_plan"
        ) `
        -Context "Coordinator worker Job contract"
    if (
        -not (Test-MrieExactInteger -Value $contract.active_process_limit) -or
        [int64]$contract.active_process_limit -ne 16 -or
        $contract.admission -cne "PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE" -or
        $contract.creation -cne "CREATE_SUSPENDED" -or
        -not (Test-MrieExactBoolean -Value $contract.kill_on_close -Expected $true) -or
        [string]$contract.name -cnotmatch '^Local\\MRIE_PHASE3D_SYNTHETIC_[0-9a-f]{64}$' -or
        $contract.resume -cne "ONLY_AFTER_ATOMIC_JOB_ASSIGNMENT" -or
        -not (Test-MrieExactBoolean -Value $contract.worker_query_before_plan -Expected $true)
    ) {
        throw "The coordinator worker Job contract is invalid."
    }
    if ($contract.pass_requires -isnot [System.Collections.IList]) {
        throw "The coordinator worker Job pass requirements are not an exact JSON array."
    }
    $requirements = @($contract.pass_requires)
    $expectedRequirements = @(
        "JOB_MEMBERSHIP_CONFIRMED", "LIMITS_CONFIRMED", "PROCESS_TREE_STATUS_EMPTY",
        "ACTIVE_PROCESSES_AFTER_ZERO"
    )
    if ($requirements.Count -ne $expectedRequirements.Count) {
        throw "The coordinator worker Job pass requirements are invalid."
    }
    for ($index = 0; $index -lt $requirements.Count; $index += 1) {
        if ($requirements[$index] -cne $expectedRequirements[$index]) {
            throw "The coordinator worker Job pass requirements are invalid."
        }
    }
}

function Assert-MrieTransactionPrefixBinding {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Prefix,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CompactFinalChain,

        [Parameter(Mandatory = $true)]
        [object[]]$OrderedTransitionReferences,

        [Parameter(Mandatory = $true)]
        [object[]]$ExpandedSnapshotSummaries,

        [Parameter(Mandatory = $true)]
        [object[]]$CompactSnapshotSummaries,

        [Parameter(Mandatory = $true)]
        [string]$ReservationSha256,

        [Parameter(Mandatory = $true)]
        [string]$TransactionId,

        [Parameter(Mandatory = $true)]
        [ValidateSet("EXPANDED", "COMPACT")]
        [string]$ExpectedKind
    )

    $commonKeys = @(
        "genesis", "persistent_snapshots", "reservation_sha256", "schema_version",
        "tip", "transaction_id", "transition_count"
    )
    $expectedKeys = if ($ExpectedKind -ceq "EXPANDED") {
        $commonKeys + @("activation", "persistent_disposition_chain")
    }
    else {
        $commonKeys
    }
    Assert-MrieExactKeys `
        -Mapping $Prefix `
        -ExpectedKeys $expectedKeys `
        -Context "$ExpectedKind retained transaction prefix"
    $expectedSchema = if ($ExpectedKind -ceq "EXPANDED") {
        "mrie.phase3d_evidence_transaction_chain.v1"
    }
    else {
        "mrie.phase3d_evidence_transaction_chain_compact.v1"
    }
    if (
        $Prefix.schema_version -cne $expectedSchema -or
        $Prefix.transaction_id -cne $TransactionId -or
        $Prefix.reservation_sha256 -cne $ReservationSha256 -or
        -not (Test-MrieExactInteger -Value $Prefix.transition_count) -or
        [int64]$Prefix.transition_count -ne 4 -or
        -not (Test-MrieCanonicalEqual -Left $Prefix.genesis -Right $CompactFinalChain.genesis) -or
        -not (Test-MrieCanonicalEqual -Left $Prefix.tip -Right $OrderedTransitionReferences[3])
    ) {
        throw "A retained transaction prefix lost its exact pre-cleanup chain identity."
    }
    if ($Prefix.persistent_snapshots -isnot [System.Collections.IList]) {
        throw "A retained transaction prefix does not contain an exact census array."
    }
    $prefixSnapshots = @($Prefix.persistent_snapshots)
    if ($prefixSnapshots.Count -ne 3) {
        throw "A retained transaction prefix does not contain exactly three pre-cleanup censuses."
    }
    $expectedSnapshots = if ($ExpectedKind -ceq "EXPANDED") {
        @($ExpandedSnapshotSummaries[0..2])
    }
    else {
        @($CompactSnapshotSummaries[0..2])
    }
    if (-not (Test-MrieCanonicalEqual -Left $prefixSnapshots -Right $expectedSnapshots)) {
        throw "A retained transaction prefix is not an exact snapshot prefix of the final chain."
    }
    if ($ExpectedKind -ceq "EXPANDED") {
        $expectedDispositionChain = [ordered]@{}
        foreach ($name in @("scratch", "output")) {
            $expectedDispositionChain[$name] = @(
                $expectedSnapshots | ForEach-Object {
                    [ordered]@{
                        phase = $_.phase
                        disposition = $_["${name}_disposition"]
                    }
                }
            )
        }
        if (
            $Prefix.activation -cne "NOT_APPLICABLE_TRUSTED_SYNTHETIC_REHEARSAL" -or
            -not (Test-MrieCanonicalEqual `
                -Left $Prefix.persistent_disposition_chain `
                -Right $expectedDispositionChain)
        ) {
            throw "The expanded transaction prefix lost its activation or disposition chain."
        }
    }
}

function Assert-MriePersistentSnapshotTimeline {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$SnapshotDocuments,

        [Parameter(Mandatory = $true)]
        [object[]]$SnapshotSummaries,

        [Parameter(Mandatory = $true)]
        [object[]]$TransitionDocuments,

        [Parameter(Mandatory = $true)]
        [object[]]$TransitionReferences,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ApplicationCapacityReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CoordinatorEvidenceReference,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [object]$PairedFailureProof,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath
    )

    if (
        $SnapshotDocuments.Count -ne $SnapshotSummaries.Count -or
        $TransitionDocuments.Count -ne $TransitionReferences.Count
    ) {
        throw "The persistent snapshot timeline has mismatched document/reference counts."
    }
    $knownReferences = [ordered]@{}
    foreach ($reference in @($TransitionReferences) + @(
        $SnapshotSummaries | ForEach-Object { $_.reference }
    ) + @($ApplicationCapacityReference, $CoordinatorEvidenceReference)) {
        if (
            $reference -isnot [System.Collections.IDictionary] -or
            $reference.path -isnot [string] -or
            -not (Test-MrieExactInteger -Value $reference.bytes) -or
            [int64]$reference.bytes -lt 1 -or
            [string]$reference.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            $knownReferences.Contains([string]$reference.path)
        ) {
            throw "The persistent snapshot timeline contains an invalid or duplicate reference."
        }
        $knownReferences[[string]$reference.path] = $reference
    }
    $artifactPrefix = $RunRelativePath + "/evidence/artifacts/"
    $pairedFailureProofPath = $artifactPrefix + "paired-failure-proof.json"
    if ($Scenario -ceq "SUCCESS") {
        if (
            $PairedFailureProof -isnot [System.Collections.IDictionary] -or
            $PairedFailureProof.path -cne $pairedFailureProofPath -or
            -not (Test-MrieExactInteger -Value $PairedFailureProof.bytes) -or
            [int64]$PairedFailureProof.bytes -lt 1 -or
            [string]$PairedFailureProof.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            $knownReferences.Contains($pairedFailureProofPath)
        ) {
            throw "The success snapshot timeline has an invalid paired-failure proof reference."
        }
        $knownReferences[$pairedFailureProofPath] = $PairedFailureProof
    }
    elseif ($PairedFailureProof -cne "NOT_APPLICABLE") {
        throw "The failure snapshot timeline unexpectedly contains paired-failure proof evidence."
    }
    $requiredReservations = @(Get-MrieExpectedEvidenceReservations `
        -RunRelativePath $RunRelativePath)
    $preterminalPublishedPaths = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($reservation in $requiredReservations) {
        $path = [string]$reservation.path
        $leaf = [string]$path.Split('/')[-1]
        if (
            $leaf -in @(
                "transaction-000-genesis.json", "transaction-010-preflight.json",
                "transaction-020-worker-plan.json", "transaction-030-worker-complete.json",
                "namespace-admission.json", "worker-plan.json", "worker-claim.json",
                "worker-start.json", "worker-result.json", "dependency-import-inventory.json",
                "candidate-complete.json", "build-import-inventory.json", "source-runtime.json"
            ) -or
            $leaf -cmatch '^command-(?:0[1-9]|1[0-2])(?:-invocation)?\.json$'
        ) {
            $null = $preterminalPublishedPaths.Add($path)
        }
    }

    $priorRows = $null
    for ($snapshotIndex = 0; $snapshotIndex -lt $SnapshotDocuments.Count; $snapshotIndex += 1) {
        $snapshot = $SnapshotDocuments[$snapshotIndex]
        $phase = [string]$snapshot.phase
        $rows = [ordered]@{}
        foreach ($row in @($snapshot.reserved_objects)) {
            $path = [string]$row.path
            if ($rows.Contains($path)) {
                throw "A persistent snapshot timeline contains a duplicate reservation path."
            }
            $rows[$path] = $row
        }
        if ($null -ne $priorRows) {
            foreach ($path in $priorRows.Keys) {
                $prior = $priorRows[$path]
                $current = $rows[$path]
                if (
                    $prior.state -ceq "PRESENT" -and
                    (
                        $current.state -cne "PRESENT" -or
                        -not (Test-MrieCanonicalEqual -Left $current -Right $prior)
                    )
                ) {
                    throw (
                        "A create-once persistent object disappeared or changed after first " +
                        "publication."
                    )
                }
            }
        }

        $expectedPresentPaths = [System.Collections.Generic.HashSet[string]]::new(
            [System.StringComparer]::Ordinal
        )
        $recoverySequence = $null
        if ($phase.StartsWith("RECOVERY_", [System.StringComparison]::Ordinal)) {
            $sequenceText = $phase.Substring("RECOVERY_".Length)
            $parsedSequence = 0
            if (
                -not [int]::TryParse(
                    $sequenceText,
                    [Globalization.NumberStyles]::None,
                    [Globalization.CultureInfo]::InvariantCulture,
                    [ref]$parsedSequence
                ) -or
                $parsedSequence -lt 900 -or
                $parsedSequence -gt 907 -or
                $parsedSequence -ne (900 + $snapshotIndex - 3)
            ) {
                throw "A recovery persistent snapshot is not in its exact contiguous generation."
            }
            $recoverySequence = $parsedSequence
        }
        elseif ($phase -notin @("ADMISSION", "PRETERMINAL", "CLEANUP")) {
            throw "A persistent snapshot timeline contains an unsupported phase."
        }
        if ($phase -ceq "ADMISSION") {
            $null = $expectedPresentPaths.Add($artifactPrefix + "transaction-000-genesis.json")
        }
        else {
            foreach ($path in $preterminalPublishedPaths) {
                $null = $expectedPresentPaths.Add([string]$path)
            }
        }
        if ($phase -in @("CLEANUP") -or $null -ne $recoverySequence) {
            $null = $expectedPresentPaths.Add($artifactPrefix + "namespace-preterminal.json")
        }
        if ($phase -ceq "CLEANUP" -and $Scenario -ceq "SUCCESS") {
            $null = $expectedPresentPaths.Add($pairedFailureProofPath)
        }
        if ($null -ne $recoverySequence) {
            foreach ($path in @(
                ($artifactPrefix + "transaction-040-cleanup.json"),
                ($artifactPrefix + "namespace-cleanup.json"),
                ([string]$ApplicationCapacityReference.path),
                ([string]$CoordinatorEvidenceReference.path)
            )) {
                $null = $expectedPresentPaths.Add([string]$path)
            }
            for ($sequence = 900; $sequence -lt $recoverySequence; $sequence += 1) {
                $null = $expectedPresentPaths.Add(
                    $artifactPrefix + "transaction-$sequence-fail-closed.json"
                )
                $null = $expectedPresentPaths.Add(
                    $artifactPrefix + "namespace-recovery-$sequence.json"
                )
            }
        }

        foreach ($reservation in $requiredReservations) {
            $path = [string]$reservation.path
            if (-not $rows.Contains($path)) {
                throw "A persistent snapshot timeline omitted a reserved reference."
            }
            $row = $rows[$path]
            if ($expectedPresentPaths.Contains($path)) {
                if (
                    $row.state -cne "PRESENT" -or
                    $row.type -cne "FILE"
                ) {
                    throw "A required create-once reference is absent at its exact cutoff."
                }
                if ($knownReferences.Contains($path)) {
                    $reference = $knownReferences[$path]
                    if (
                        [int64]$row.bytes -ne [int64]$reference.bytes -or
                        [string]$row.sha256 -cne [string]$reference.sha256
                    ) {
                        throw "A published create-once reference changed after publication."
                    }
                }
            }
            elseif ($row.state -cne "ABSENT" -or $row.type -cne "ABSENT") {
                throw "A future create-once reference appeared before its exact publication point."
            }
        }
        $priorRows = $rows
    }
}

function Get-MrieTransactionValidation {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CoordinatorTerminal,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CoordinatorTransactionPrefix,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CapacityTransactionPrefix
    )

    $chain = $CoordinatorTerminal.evidence_transaction
    if ($chain -isnot [System.Collections.IDictionary]) {
        throw "The coordinator terminal omitted its exact evidence transaction."
    }
    Assert-MrieExactKeys `
        -Mapping $chain `
        -ExpectedKeys @(
            "genesis", "persistent_snapshots", "reservation_sha256", "schema_version",
            "tip", "transaction_id", "transition_count"
        ) `
        -Context "Coordinator evidence transaction"
    $transactionId = "trusted-synthetic:$ReproductionId`:1"
    if (
        $chain.schema_version -cne "mrie.phase3d_evidence_transaction_chain_compact.v1" -or
        $chain.transaction_id -cne $transactionId -or
        [string]$chain.reservation_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        -not (Test-MrieExactInteger -Value $chain.transition_count)
    ) {
        throw "The coordinator evidence transaction identity is invalid."
    }
    $expectedReservations = @(Get-MrieExpectedEvidenceReservations `
        -RunRelativePath $RunRelativePath)
    $expectedReservationCanonical = Get-CanonicalJsonBytes `
        -Value $expectedReservations `
        -AsArray
    $expectedReservationSha256 = Get-BytesSha256 -Bytes $expectedReservationCanonical
    if ($chain.reservation_sha256 -cne $expectedReservationSha256) {
        throw "The transaction reservation hash does not match the independent Rule 80 blueprint."
    }
    $genesisRead = Read-MrieCanonicalJsonReference `
        -Reference $chain.genesis `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes 8388608 `
        -Context "Transaction genesis"
    $genesis = $genesisRead.document
    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    Assert-MrieExactKeys `
        -Mapping $genesis `
        -ExpectedKeys (@(
            "activation", "admission_inventory", "detailed_evidence_capacity",
            "namespace_identities", "phase", "predecessor", "quarantine",
            "reproduction_id", "reservation_sha256", "reserved_objects", "rollback",
            "scenario", "schema_version", "sequence", "transaction_id",
            "wrapper_finalization_reservation"
        ) + $reducedKeys) `
        -Context "Transaction genesis document"
    Assert-MrieReducedAssurance `
        -Mapping $genesis `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Transaction genesis document"
    if (
        $genesis.schema_version -cne "mrie.phase3d_evidence_transaction.v1" -or
        $genesis.transaction_id -cne $transactionId -or
        -not (Test-MrieExactInteger -Value $genesis.sequence) -or
        [int64]$genesis.sequence -ne 0 -or
        $genesis.phase -cne "GENESIS" -or
        $null -ne $genesis.predecessor -or
        $genesis.reproduction_id -cne $ReproductionId -or
        $genesis.scenario -cne $Scenario -or
        $genesis.reservation_sha256 -cne $chain.reservation_sha256 -or
        $genesis.activation -cne "NOT_APPLICABLE_TRUSTED_SYNTHETIC_REHEARSAL" -or
        $genesis.rollback -cne "NOT_ATTEMPTED_AT_GENESIS" -or
        $genesis.quarantine -cne "RUN_ROOT_CREATE_ONCE_RETAINED_UNTIL_TERMINAL" -or
        -not (Test-MrieCanonicalEqual `
            -Left $genesis.detailed_evidence_capacity `
            -Right ([ordered]@{
                maximum_final_files = 128
                reserved_final_files = 128
                scope = "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY"
            })) -or
        -not (Test-MrieCanonicalEqual `
            -Left $genesis.wrapper_finalization_reservation `
            -Right ([ordered]@{
                reserved_pending_paths = 1
                scope = "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP"
            }))
    ) {
        throw "The transaction genesis binding is invalid."
    }
    if ($genesis.admission_inventory -isnot [System.Collections.IDictionary]) {
        throw "The transaction genesis admission inventory is invalid."
    }
    Assert-MrieInventoryRow `
        -Row $genesis.admission_inventory `
        -Context "Transaction genesis admission inventory"
    if (
        [int64]$genesis.admission_inventory.file_count -ne 0 -or
        [int64]$genesis.admission_inventory.directory_count -ne 9 -or
        [int64]$genesis.admission_inventory.entry_count -ne 9 -or
        [int64]$genesis.admission_inventory.total_bytes -ne 0 -or
        $genesis.admission_inventory.sha256 -cne
            "A7365840A6106154A0CFF510AE6895C22BFC44FF52075C9467337E02E63BA8DA"
    ) {
        throw "The transaction genesis admission inventory lost its exact frozen fixture shape."
    }
    if ($genesis.namespace_identities -isnot [System.Collections.IDictionary]) {
        throw "The transaction genesis namespace identities are invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $genesis.namespace_identities `
        -ExpectedKeys @("artifacts", "evidence", "output", "run_root", "scratch") `
        -Context "Transaction genesis namespace identities"
    foreach ($namespaceName in @("run_root", "evidence", "artifacts", "scratch", "output")) {
        $identity = $genesis.namespace_identities[$namespaceName]
        if ($identity -isnot [System.Collections.IDictionary]) {
            throw "A transaction genesis namespace identity is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $identity `
            -ExpectedKeys @("device", "inode") `
            -Context "Transaction genesis $namespaceName identity"
        if (
            -not (Test-MrieExactInteger -Value $identity.device) -or
            -not (Test-MrieExactInteger -Value $identity.inode)
        ) {
            throw "A transaction genesis namespace identity is not exact-integer evidence."
        }
    }
    if ($genesis.reserved_objects -isnot [System.Collections.IList]) {
        throw "The transaction reservation registry is not an exact JSON array."
    }
    $reservations = @($genesis.reserved_objects)
    if (
        $reservations.Count -ne 131 -or
        -not (Test-MrieCanonicalEqual -Left $reservations -Right $expectedReservations)
    ) {
        throw "The transaction reservation registry differs from the independent Rule 80 blueprint."
    }
    $registry = [ordered]@{}
    $artifactReservationCount = 0
    $artifactReservationMaximumBytes = [int64]0
    $reservationMaximumBytes = [int64]0
    $artifactPrefix = $RunRelativePath + "/evidence/artifacts/"
    foreach ($reservation in $reservations) {
        if ($reservation -isnot [System.Collections.IDictionary]) {
            throw "A transaction reservation is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $reservation `
            -ExpectedKeys @("classification", "maximum_bytes", "path", "publication") `
            -Context "Transaction reservation"
        $path = [string]$reservation.path
        if (
            $registry.Contains($path) -or
            $reservation.publication -cne "CREATE_ONCE" -or
            -not (Test-MrieExactInteger -Value $reservation.maximum_bytes) -or
            [int64]$reservation.maximum_bytes -lt 1 -or
            -not (
                $path.StartsWith($artifactPrefix, [System.StringComparison]::Ordinal) -or
                $path -ceq ($RunRelativePath + "/coordinator-terminal.json") -or
                $path -ceq ($RunRelativePath + "/terminal.json") -or
                $path -ceq ($RunRelativePath + "/terminal.json.pending")
            )
        ) {
            throw "A transaction reservation escaped or duplicated its exact namespace."
        }
        $registry[$path] = $reservation
        $reservationMaximumBytes += [int64]$reservation.maximum_bytes
        if ($path.StartsWith($artifactPrefix, [System.StringComparison]::Ordinal)) {
            $artifactReservationCount += 1
            $artifactReservationMaximumBytes += [int64]$reservation.maximum_bytes
        }
    }
    $reservationCanonical = Get-CanonicalJsonBytes -Value $reservations -AsArray
    if (
        $reservationCanonical.Length -ne $expectedReservationCanonical.Length -or
        (Get-BytesSha256 -Bytes $reservationCanonical) -cne $chain.reservation_sha256 -or
        (Get-BytesSha256 -Bytes $reservationCanonical) -cne $expectedReservationSha256 -or
        $artifactReservationCount -ne 128
    ) {
        throw "The transaction reservation registry hash does not match genesis."
    }
    foreach ($requiredTerminalReservation in @(
        ($RunRelativePath + "/coordinator-terminal.json"),
        ($RunRelativePath + "/terminal.json"),
        ($RunRelativePath + "/terminal.json.pending")
    )) {
        if (-not $registry.Contains($requiredTerminalReservation)) {
            throw "The transaction omitted a required terminal reservation."
        }
    }

    $transitionDocumentsReverse = [System.Collections.Generic.List[object]]::new()
    $transitionReferencesReverse = [System.Collections.Generic.List[object]]::new()
    $currentReference = $chain.tip
    for ($depth = 0; $depth -lt 16; $depth += 1) {
        if ($currentReference -isnot [System.Collections.IDictionary]) {
            throw "The transaction predecessor chain is malformed."
        }
        $currentPath = [string]$currentReference.path
        if (-not $registry.Contains($currentPath)) {
            throw "A transaction transition is not present in the reservation registry."
        }
        $transitionRead = Read-MrieCanonicalJsonReference `
            -Reference $currentReference `
            -AuthorizedRoot $ProjectRoot `
            -RequiredRelativePrefix $RunRelativePath `
            -MaximumBytes ([int64]$registry[$currentPath].maximum_bytes) `
            -Context "Transaction transition"
        $transition = $transitionRead.document
        $null = $transitionDocumentsReverse.Add($transition)
        $null = $transitionReferencesReverse.Add($currentReference)
        if ($transition.phase -ceq "GENESIS") {
            if (
                $currentReference.path -cne $chain.genesis.path -or
                $currentReference.bytes -ne $chain.genesis.bytes -or
                $currentReference.sha256 -cne $chain.genesis.sha256
            ) {
                throw "The transaction predecessor chain did not terminate at genesis."
            }
            break
        }
        Assert-MrieExactKeys `
            -Mapping $transition `
            -ExpectedKeys (@(
                "details", "phase", "predecessor", "reproduction_id",
                "reservation_sha256", "scenario", "schema_version", "sequence",
                "transaction_id"
            ) + $reducedKeys) `
            -Context "Transaction transition document"
        Assert-MrieReducedAssurance `
            -Mapping $transition `
            -ProcessTreeContainment "UNPROVABLE" `
            -Context "Transaction transition document"
        if (
            $transition.schema_version -cne "mrie.phase3d_evidence_transaction.v1" -or
            $transition.transaction_id -cne $transactionId -or
            $transition.reproduction_id -cne $ReproductionId -or
            $transition.scenario -cne $Scenario -or
            $transition.reservation_sha256 -cne $chain.reservation_sha256 -or
            -not (Test-MrieExactInteger -Value $transition.sequence) -or
            $transition.predecessor -isnot [System.Collections.IDictionary]
        ) {
            throw "A transaction transition binding is invalid."
        }
        $currentReference = $transition.predecessor
    }
    if (
        $transitionDocumentsReverse.Count -ne [int]$chain.transition_count -or
        $transitionDocumentsReverse[$transitionDocumentsReverse.Count - 1].phase -cne "GENESIS"
    ) {
        throw "The transaction transition count or genesis termination is invalid."
    }
    $orderedSequences = @($transitionDocumentsReverse | ForEach-Object { [int]$_.sequence })
    [Array]::Reverse($orderedSequences)
    $expectedSequences = if ($Scenario -ceq "SUCCESS") {
        @(0, 10, 20, 30, 40, 50)
    }
    else {
        $recoveryTransitionCount = $orderedSequences.Count - 5
        if ($recoveryTransitionCount -ne 1) {
            throw "The qualified fail-closed transaction must have exactly one clean recovery generation."
        }
        @(0, 10, 20, 30, 40) + @(0..($recoveryTransitionCount - 1) | ForEach-Object {
            900 + [int]$_
        })
    }
    if ($orderedSequences.Count -ne $expectedSequences.Count) {
        throw "The transaction does not have its exact terminal transition sequence."
    }
    for ($index = 0; $index -lt $expectedSequences.Count; $index += 1) {
        if ($orderedSequences[$index] -ne $expectedSequences[$index]) {
            throw "The transaction transition sequence is not exact."
        }
    }
    $orderedTransitions = [System.Collections.Generic.List[object]]::new()
    $orderedTransitionReferences = [System.Collections.Generic.List[object]]::new()
    for ($index = $transitionDocumentsReverse.Count - 1; $index -ge 0; $index -= 1) {
        $null = $orderedTransitions.Add($transitionDocumentsReverse[$index])
        $null = $orderedTransitionReferences.Add($transitionReferencesReverse[$index])
    }
    for ($index = 1; $index -lt $orderedTransitions.Count; $index += 1) {
        Assert-MrieReferenceIdentityEqual `
            -Left $orderedTransitions[$index].predecessor `
            -Right $orderedTransitionReferences[$index - 1] `
            -Context "Transaction transition predecessor"
    }
    $terminalSequence = [int]$orderedSequences[-1]
    $expectedTransitionContracts = [System.Collections.Generic.List[object]]::new()
    foreach ($contract in @(
        [ordered]@{ sequence = 0; phase = "GENESIS"; name = "transaction-000-genesis.json" },
        [ordered]@{ sequence = 10; phase = "PREFLIGHT_COMPLETE"; name = "transaction-010-preflight.json" },
        [ordered]@{ sequence = 20; phase = "WORKER_PLAN_PUBLISHED"; name = "transaction-020-worker-plan.json" },
        [ordered]@{ sequence = 30; phase = "WORKER_COMPLETE"; name = "transaction-030-worker-complete.json" },
        [ordered]@{ sequence = 40; phase = "CLEANUP_COMPLETE"; name = "transaction-040-cleanup.json" }
    )) {
        $null = $expectedTransitionContracts.Add($contract)
    }
    if ($Scenario -ceq "SUCCESS") {
        $null = $expectedTransitionContracts.Add([ordered]@{
            sequence = 50
            phase = "COORDINATOR_TERMINAL_READY"
            name = "transaction-050-terminal-ready.json"
        })
    }
    else {
        for ($sequence = 900; $sequence -le $terminalSequence; $sequence += 1) {
            $null = $expectedTransitionContracts.Add([ordered]@{
                sequence = $sequence
                phase = "FAIL_CLOSED_TERMINAL_READY"
                name = "transaction-$sequence-fail-closed.json"
            })
        }
    }
    for ($index = 0; $index -lt $expectedTransitionContracts.Count; $index += 1) {
        $contract = $expectedTransitionContracts[$index]
        $transition = $orderedTransitions[$index]
        $reference = $orderedTransitionReferences[$index]
        $expectedPath = $artifactPrefix + [string]$contract.name
        if (
            $transition.sequence -ne $contract.sequence -or
            $transition.phase -cne $contract.phase -or
            $reference.path -cne $expectedPath
        ) {
            throw "A transaction transition phase, sequence, or reserved path drifted."
        }
    }

    if ($chain.persistent_snapshots -isnot [System.Collections.IList]) {
        throw "The governed pair leg does not contain an exact persistent-census array."
    }
    $snapshots = @($chain.persistent_snapshots)
    $expectedSnapshotCount = if ($Scenario -ceq "SUCCESS") {
        3
    }
    else {
        3 + ($terminalSequence - 899)
    }
    if ($snapshots.Count -ne $expectedSnapshotCount) {
        throw "The governed pair leg has an invalid compact persistent-census chain."
    }
    $snapshotDocuments = [System.Collections.Generic.List[object]]::new()
    $expandedSnapshotSummaries = [System.Collections.Generic.List[object]]::new()
    $expectedPhases = @("ADMISSION", "PRETERMINAL", "CLEANUP")
    $expectedSnapshotNames = @(
        "namespace-admission.json", "namespace-preterminal.json", "namespace-cleanup.json"
    )
    if ($Scenario -cne "SUCCESS") {
        for ($sequence = 900; $sequence -le $terminalSequence; $sequence += 1) {
            $expectedPhases += "RECOVERY_$sequence"
            $expectedSnapshotNames += "namespace-recovery-$sequence.json"
        }
    }
    $namespaceBudget = [ordered]@{
        maximum_file_count = 20000
        maximum_directory_count = 20000
        maximum_total_bytes = 536870912
    }
    $expectedConfiguredTotals = [ordered]@{
        whole_run = $namespaceBudget
        scratch = $namespaceBudget
        output = $namespaceBudget
        evidence = [ordered]@{
            maximum_file_count = 128
            maximum_directory_count = 1
            maximum_total_bytes = $artifactReservationMaximumBytes
        }
    }
    $governedPaths = [ordered]@{
        run_root = $RunRelativePath
        fixtures = $RunRelativePath + "/fixtures"
        fixture_project = $RunRelativePath + "/fixtures/project"
        evidence = $RunRelativePath + "/evidence"
        artifacts = $RunRelativePath + "/evidence/artifacts"
        scratch = $RunRelativePath + "/scratch-environment"
        source = $RunRelativePath + "/scratch-environment/source"
        wheelhouse = $RunRelativePath + "/scratch-environment/wheelhouse"
        output = $RunRelativePath + "/fixtures/project/data/silver/reproduced"
    }
    $immutableGovernedBaseline = $null
    for ($index = 0; $index -lt $expectedPhases.Count; $index += 1) {
        $summary = $snapshots[$index]
        if ($summary -isnot [System.Collections.IDictionary]) {
            throw "A persistent namespace census summary is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $summary `
            -ExpectedKeys @(
                "output_disposition", "phase", "post_cutoff_creation_policy_sha256",
                "reference", "reservation_sha256", "scratch_disposition"
            ) `
            -Context "Persistent namespace census summary"
        $expectedPhase = $expectedPhases[$index]
        $expectedSnapshotPath = $artifactPrefix + $expectedSnapshotNames[$index]
        if (
            $summary.phase -cne $expectedPhase -or
            $summary.reservation_sha256 -cne $chain.reservation_sha256 -or
            $summary.reference -isnot [System.Collections.IDictionary] -or
            $summary.reference.path -cne $expectedSnapshotPath -or
            [string]$summary.post_cutoff_creation_policy_sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A persistent namespace census summary lost its exact binding."
        }
        if (-not $registry.Contains($expectedSnapshotPath)) {
            throw "A persistent namespace census is not reserved."
        }
        $snapshotRead = Read-MrieCanonicalJsonReference `
            -Reference $summary.reference `
            -AuthorizedRoot $ProjectRoot `
            -RequiredRelativePrefix $RunRelativePath `
            -MaximumBytes ([int64]$registry[$expectedSnapshotPath].maximum_bytes) `
            -Context "Persistent namespace census"
        $snapshot = $snapshotRead.document
        $null = $snapshotDocuments.Add($snapshot)
        Assert-MrieExactKeys `
            -Mapping $snapshot `
            -ExpectedKeys @(
                "configured_namespace_totals", "configured_object_count", "cutoff",
                "excluded_future_paths", "governed_namespaces", "member_projections",
                "namespace_inventories", "observed_present_file_bytes",
                "observed_present_object_count", "phase", "post_cutoff_creation_policy",
                "reservation_sha256", "reserved_objects", "schema_version",
                "unobserved_path_disclaimer"
            ) `
            -Context "Persistent namespace census document"
        $expectedCutoff = [ordered]@{
            capture_point = "IMMEDIATELY_BEFORE_SNAPSHOT_CREATE_ONCE_PUBLICATION"
            snapshot_path = $expectedSnapshotPath
            snapshot_self_identity_included = $false
        }
        if (
            $snapshot.schema_version -cne "mrie.phase3d_persistent_object_evidence.v1" -or
            $snapshot.phase -cne $expectedPhase -or
            $snapshot.reservation_sha256 -cne $chain.reservation_sha256 -or
            -not (Test-MrieExactInteger -Value $snapshot.configured_object_count) -or
            [int64]$snapshot.configured_object_count -ne 131 -or
            $snapshot.unobserved_path_disclaimer -cne
                "APPLICATION_DECLARED_PATHS_ONLY__OTHER_FILESYSTEM_PATHS_NOT_OBSERVED" -or
            -not (Test-MrieCanonicalEqual -Left $snapshot.cutoff -Right $expectedCutoff) -or
            -not (Test-MrieCanonicalEqual `
                -Left $snapshot.configured_namespace_totals `
                -Right $expectedConfiguredTotals)
        ) {
            throw "A persistent namespace census document does not match its exact summary."
        }

        if (
            $snapshot.reserved_objects -isnot [System.Collections.IList] -or
            $snapshot.excluded_future_paths -isnot [System.Collections.IList]
        ) {
            throw "A persistent namespace census contains a non-array collection."
        }
        $snapshotObjects = @($snapshot.reserved_objects)
        if ($snapshotObjects.Count -ne 131) {
            throw "A persistent namespace census lost reserved objects."
        }
        $observedPresentCount = 0
        $observedPresentBytes = [int64]0
        $absentReservedPaths = [System.Collections.Generic.List[string]]::new()
        for ($objectIndex = 0; $objectIndex -lt $reservations.Count; $objectIndex += 1) {
            $expectedReservation = $reservations[$objectIndex]
            $observedReservation = $snapshotObjects[$objectIndex]
            if ($observedReservation -isnot [System.Collections.IDictionary]) {
                throw "A persistent namespace census reservation is not an object."
            }
            if (
                $observedReservation.path -isnot [string] -or
                $observedReservation.classification -isnot [string] -or
                $observedReservation.publication -isnot [string] -or
                -not (Test-MrieExactInteger -Value $observedReservation.maximum_bytes)
            ) {
                throw "A persistent namespace census reservation lost its exact JSON scalar types."
            }
            foreach ($key in @("path", "maximum_bytes", "classification", "publication")) {
                if ($observedReservation[$key] -cne $expectedReservation[$key]) {
                    throw "A persistent namespace census reservation drifted."
                }
            }
            if ($observedReservation.state -ceq "ABSENT") {
                Assert-MrieExactKeys `
                    -Mapping $observedReservation `
                    -ExpectedKeys @(
                        "classification", "maximum_bytes", "path", "publication", "state", "type"
                    ) `
                    -Context "Absent persistent-object row"
                if ($observedReservation.type -cne "ABSENT") {
                    throw "An absent persistent-object row has an invalid type."
                }
                $null = $absentReservedPaths.Add([string]$observedReservation.path)
                continue
            }
            Assert-MrieExactKeys `
                -Mapping $observedReservation `
                -ExpectedKeys @(
                    "bytes", "classification", "device", "inode", "maximum_bytes", "path",
                    "publication", "sha256", "state", "type"
                ) `
                -Context "Present persistent-object row"
            if (
                $observedReservation.state -cne "PRESENT" -or
                $observedReservation.type -cne "FILE" -or
                -not (Test-MrieExactInteger -Value $observedReservation.bytes) -or
                [int64]$observedReservation.bytes -lt 0 -or
                [int64]$observedReservation.bytes -gt [int64]$expectedReservation.maximum_bytes -or
                [string]$observedReservation.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
                -not (Test-MrieExactInteger -Value $observedReservation.device) -or
                -not (Test-MrieExactInteger -Value $observedReservation.inode)
            ) {
                throw "A present persistent-object row is malformed."
            }
            $observedPresentCount += 1
            $observedPresentBytes += [int64]$observedReservation.bytes
        }
        if (
            -not (Test-MrieExactInteger -Value $snapshot.observed_present_object_count) -or
            -not (Test-MrieExactInteger -Value $snapshot.observed_present_file_bytes) -or
            [int64]$snapshot.observed_present_object_count -ne $observedPresentCount -or
            [int64]$snapshot.observed_present_file_bytes -ne $observedPresentBytes
        ) {
            throw "A persistent namespace census has invalid reserved-object arithmetic."
        }

        $expectedAllowedPaths = [System.Collections.Generic.List[string]]::new()
        if ($expectedPhase -in @("ADMISSION", "PRETERMINAL")) {
            foreach ($path in $absentReservedPaths) {
                $null = $expectedAllowedPaths.Add($path)
            }
            $expectedPolicyName = "RESERVED_CREATE_ONCE_TRANSACTION_CONTINUES"
        }
        else {
            $tailNames = [System.Collections.Generic.HashSet[string]]::new(
                [System.StringComparer]::Ordinal
            )
            foreach ($name in @(
                "transaction-040-cleanup.json", "transaction-050-terminal-ready.json",
                "application-capacity.json", "coordinator-evidence.json",
                "coordinator-terminal.json", "terminal.json", "terminal.json.pending"
            )) {
                $null = $tailNames.Add($name)
            }
            for ($recoveryOrdinal = 900; $recoveryOrdinal -le 907; $recoveryOrdinal += 1) {
                $null = $tailNames.Add("transaction-$recoveryOrdinal-fail-closed.json")
                $null = $tailNames.Add("namespace-recovery-$recoveryOrdinal.json")
            }
            foreach ($path in $absentReservedPaths) {
                $leaf = [string]$path.Split('/')[-1]
                if ($tailNames.Contains($leaf) -or $path -ceq $expectedSnapshotPath) {
                    $null = $expectedAllowedPaths.Add($path)
                }
            }
            $expectedPolicyName = "FIXED_TERMINAL_TAIL_ONLY"
        }
        $expectedAllowedArray = [string[]]$expectedAllowedPaths.ToArray()
        $expectedPolicy = [ordered]@{
            policy = $expectedPolicyName
            allowed_create_once_paths = $expectedAllowedArray
            all_other_absent_reserved_paths = "MUST_REMAIN_ABSENT_AT_TERMINAL_CUTOFF"
        }
        if (
            -not (Test-MrieCanonicalEqual `
                -Left @($snapshot.excluded_future_paths) `
                -Right $expectedAllowedArray) -or
            -not (Test-MrieCanonicalEqual `
                -Left $snapshot.post_cutoff_creation_policy `
                -Right $expectedPolicy) -or
            $summary.post_cutoff_creation_policy_sha256 -cne (Get-BytesSha256 -Bytes (
                Get-CanonicalJsonBytes -Value $snapshot.post_cutoff_creation_policy
            ))
        ) {
            throw "A persistent namespace census post-cutoff policy drifted."
        }

        $namespaceInventories = $snapshot.namespace_inventories
        if ($namespaceInventories -isnot [System.Collections.IDictionary]) {
            throw "A persistent namespace census inventory map is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $namespaceInventories `
            -ExpectedKeys @(
                "artifacts", "evidence", "output", "run_root", "scratch", "source",
                "wheelhouse"
            ) `
            -Context "Persistent namespace inventories"
        foreach ($namespaceName in @(
            "run_root", "evidence", "artifacts", "scratch", "source", "wheelhouse", "output"
        )) {
            $inventory = $namespaceInventories[$namespaceName]
            if ($inventory -isnot [System.Collections.IDictionary]) {
                throw "A persistent namespace inventory row is invalid."
            }
            if (
                $inventory.Count -eq 1 -and
                $inventory.Contains("state") -and
                $inventory.state -ceq "ABSENT"
            ) {
                continue
            }
            Assert-MrieInventoryRow `
                -Row $inventory `
                -Context "Persistent $namespaceName inventory"
            $budgetName = if ($namespaceName -ceq "run_root") {
                "whole_run"
            }
            elseif ($namespaceName -in @("scratch", "source", "wheelhouse")) {
                "scratch"
            }
            elseif ($namespaceName -ceq "output") {
                "output"
            }
            else {
                "evidence"
            }
            $budget = $expectedConfiguredTotals[$budgetName]
            if (
                [int64]$inventory.file_count -gt [int64]$budget.maximum_file_count -or
                [int64]$inventory.directory_count -gt [int64]$budget.maximum_directory_count -or
                [int64]$inventory.total_bytes -gt [int64]$budget.maximum_total_bytes
            ) {
                throw "A persistent namespace inventory exceeds its declared capacity."
            }
        }
        foreach ($immutableInventoryName in @("run_root", "evidence", "artifacts")) {
            if ($namespaceInventories[$immutableInventoryName].Contains("state")) {
                throw "An immutable namespace inventory is unexpectedly absent."
            }
        }
        $expectedObservedTotals = [ordered]@{}
        foreach ($namespaceName in @(
            "run_root", "evidence", "artifacts", "scratch", "source", "wheelhouse", "output"
        )) {
            $inventory = $namespaceInventories[$namespaceName]
            if ($inventory.Count -eq 1 -and $inventory.state -ceq "ABSENT") {
                $expectedObservedTotals[$namespaceName] = [ordered]@{ state = "ABSENT" }
            }
            else {
                $expectedObservedTotals[$namespaceName] = [ordered]@{
                    file_count = $inventory.file_count
                    directory_count = $inventory.directory_count
                    total_bytes = $inventory.total_bytes
                    sha256 = $inventory.sha256
                }
            }
        }
        $null = $expandedSnapshotSummaries.Add([ordered]@{
            phase = $expectedPhase
            reference = $summary.reference
            reservation_sha256 = $chain.reservation_sha256
            cutoff = $snapshot.cutoff
            post_cutoff_creation_policy = $snapshot.post_cutoff_creation_policy
            configured_namespace_totals = $snapshot.configured_namespace_totals
            observed_namespace_totals = $expectedObservedTotals
            scratch_disposition = $summary.scratch_disposition
            output_disposition = $summary.output_disposition
        })

        $governed = $snapshot.governed_namespaces
        if ($governed -isnot [System.Collections.IDictionary]) {
            throw "A persistent namespace governed-path map is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $governed `
            -ExpectedKeys @(
                "artifacts", "evidence", "fixture_project", "fixtures", "output", "run_root",
                "scratch", "source", "wheelhouse"
            ) `
            -Context "Governed persistent namespaces"
        foreach ($namespaceName in $governedPaths.Keys) {
            $row = $governed[$namespaceName]
            if ($row -isnot [System.Collections.IDictionary] -or
                $row.path -cne $governedPaths[$namespaceName]) {
                throw "A governed persistent namespace path drifted."
            }
            if ($row.state -ceq "ABSENT") {
                Assert-MrieExactKeys `
                    -Mapping $row `
                    -ExpectedKeys @("path", "state", "type") `
                    -Context "Absent governed namespace"
                if ($row.type -cne "ABSENT") {
                    throw "An absent governed namespace has an invalid type."
                }
            }
            else {
                Assert-MrieExactKeys `
                    -Mapping $row `
                    -ExpectedKeys @("device", "inode", "path", "state", "type") `
                    -Context "Present governed namespace"
                if (
                    $row.state -cne "PRESENT" -or
                    $row.type -cne "DIRECTORY" -or
                    -not (Test-MrieExactInteger -Value $row.device) -or
                    -not (Test-MrieExactInteger -Value $row.inode)
                ) {
                    throw "A present governed namespace identity is invalid."
                }
                if ($namespaceName -in @("run_root", "evidence", "artifacts", "scratch", "output")) {
                    $genesisIdentity = $genesis.namespace_identities[$namespaceName]
                    if (
                        $row.device -ne $genesisIdentity.device -or
                        $row.inode -ne $genesisIdentity.inode
                    ) {
                        throw "A governed namespace identity drifted from transaction genesis."
                    }
                }
            }
        }
        foreach ($immutableNamespace in @(
            "run_root", "fixtures", "fixture_project", "evidence", "artifacts"
        )) {
            if ($governed[$immutableNamespace].state -cne "PRESENT") {
                throw "An immutable governed namespace is unexpectedly absent."
            }
        }
        $immutableGovernedProjection = [ordered]@{}
        foreach ($immutableNamespace in @(
            "run_root", "fixtures", "fixture_project", "evidence", "artifacts"
        )) {
            $immutableGovernedProjection[$immutableNamespace] = $governed[$immutableNamespace]
        }
        if ($null -eq $immutableGovernedBaseline) {
            $immutableGovernedBaseline = $immutableGovernedProjection
        }
        elseif (-not (Test-MrieCanonicalEqual `
            -Left $immutableGovernedProjection `
            -Right $immutableGovernedBaseline)) {
            throw "An immutable governed namespace identity changed across census phases."
        }
        $expectedScratchDisposition = if ($governed.scratch.state -ceq "PRESENT") {
            "PRESENT"
        }
        else {
            "REMOVED_AND_ABSENT"
        }
        $expectedOutputDisposition = if ($governed.output.state -ceq "PRESENT") {
            "PRESENT"
        }
        else {
            "REMOVED_AND_ABSENT"
        }
        if (
            $summary.scratch_disposition -cne $expectedScratchDisposition -or
            $summary.output_disposition -cne $expectedOutputDisposition
        ) {
            throw "A persistent namespace disposition does not match governed state."
        }

        $memberProjections = $snapshot.member_projections
        if ($memberProjections -isnot [System.Collections.IDictionary]) {
            throw "A persistent member-projection map is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $memberProjections `
            -ExpectedKeys @("fixture_project", "output", "scratch", "source", "wheelhouse") `
            -Context "Persistent member projections"
        $projectionComponentComparer = [System.Collections.Generic.Comparer[string]]::Create(
            [System.Comparison[string]]{
                param([string]$LeftPath, [string]$RightPath)

                $leftParts = $LeftPath.Split('/')
                $rightParts = $RightPath.Split('/')
                $sharedCount = [Math]::Min($leftParts.Count, $rightParts.Count)
                for ($partIndex = 0; $partIndex -lt $sharedCount; $partIndex += 1) {
                    $comparison = [string]::CompareOrdinal(
                        $leftParts[$partIndex],
                        $rightParts[$partIndex]
                    )
                    if ($comparison -ne 0) {
                        return $comparison
                    }
                }
                return $leftParts.Count.CompareTo($rightParts.Count)
            }
        )
        foreach ($projectionName in @(
            "fixture_project", "scratch", "source", "wheelhouse", "output"
        )) {
            $projection = $memberProjections[$projectionName]
            if ($projection -isnot [System.Collections.IDictionary]) {
                throw "A persistent member projection is invalid."
            }
            if ($projection.state -ceq "ABSENT") {
                Assert-MrieExactKeys `
                    -Mapping $projection `
                    -ExpectedKeys @("directories", "members", "state") `
                    -Context "Absent persistent member projection"
                if (
                    $projection.directories -isnot [System.Collections.IList] -or
                    $projection.members -isnot [System.Collections.IList] -or
                    @($projection.directories).Count -ne 0 -or
                    @($projection.members).Count -ne 0
                ) {
                    throw "An absent persistent member projection is not canonically empty."
                }
                continue
            }
            Assert-MrieExactKeys `
                -Mapping $projection `
                -ExpectedKeys @(
                    "complete_projection_sha256", "directories", "directory_count",
                    "directory_identity", "entry_count", "file_count", "members",
                    "projection_sha256", "state", "total_bytes"
                ) `
                -Context "Present persistent member projection"
            if (
                $projection.state -cne "PRESENT" -or
                $projection.directory_identity -isnot [System.Collections.IDictionary] -or
                $projection.directories -isnot [System.Collections.IList] -or
                $projection.members -isnot [System.Collections.IList]
            ) {
                throw "A present persistent member projection is invalid."
            }
            Assert-MrieExactKeys `
                -Mapping $projection.directory_identity `
                -ExpectedKeys @("device", "inode") `
                -Context "Persistent projection directory identity"
            if (
                -not (Test-MrieExactInteger -Value $projection.directory_identity.device) -or
                -not (Test-MrieExactInteger -Value $projection.directory_identity.inode) -or
                -not (Test-MrieExactInteger -Value $projection.file_count) -or
                -not (Test-MrieExactInteger -Value $projection.directory_count) -or
                -not (Test-MrieExactInteger -Value $projection.entry_count) -or
                -not (Test-MrieExactInteger -Value $projection.total_bytes) -or
                [int64]$projection.file_count -lt 0 -or
                [int64]$projection.directory_count -lt 0 -or
                [int64]$projection.entry_count -lt 0 -or
                [int64]$projection.entry_count -gt 20000 -or
                [int64]$projection.total_bytes -lt 0 -or
                [int64]$projection.total_bytes -gt 536870912 -or
                [string]$projection.projection_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
                [string]$projection.complete_projection_sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "A present persistent member projection has invalid aggregates."
            }
            $directories = @($projection.directories)
            $members = @($projection.members)
            $directorySet = [System.Collections.Generic.HashSet[string]]::new(
                [System.StringComparer]::Ordinal
            )
            $allPathSet = [System.Collections.Generic.HashSet[string]]::new(
                [System.StringComparer]::Ordinal
            )
            $caseFoldedPathSet = [System.Collections.Generic.HashSet[string]]::new(
                [System.StringComparer]::OrdinalIgnoreCase
            )
            $priorDirectory = $null
            foreach ($directory in $directories) {
                if (
                    $directory -isnot [string] -or
                    -not (Test-MrieCanonicalRelativePath -Path ([string]$directory)) -or
                    ($null -ne $priorDirectory -and
                        $projectionComponentComparer.Compare(
                            $priorDirectory,
                            [string]$directory
                        ) -ge 0) -or
                    -not $directorySet.Add([string]$directory) -or
                    -not $allPathSet.Add([string]$directory) -or
                    -not $caseFoldedPathSet.Add([string]$directory)
                ) {
                    throw "A persistent directory row is malformed, colliding, or not ordered."
                }
                $priorDirectory = [string]$directory
            }
            $memberBytes = [int64]0
            $priorPath = $null
            foreach ($member in $members) {
                if ($member -isnot [System.Collections.IDictionary]) {
                    throw "A persistent member row is invalid."
                }
                Assert-MrieExactKeys `
                    -Mapping $member `
                    -ExpectedKeys @("bytes", "path", "sha256") `
                    -Context "Persistent member row"
                $memberPath = [string]$member.path
                if (
                    -not (Test-MrieCanonicalRelativePath -Path $memberPath) -or
                    ($null -ne $priorPath -and
                        $projectionComponentComparer.Compare($priorPath, $memberPath) -ge 0) -or
                    -not $allPathSet.Add($memberPath) -or
                    -not $caseFoldedPathSet.Add($memberPath) -or
                    -not (Test-MrieExactInteger -Value $member.bytes) -or
                    [int64]$member.bytes -lt 0 -or
                    [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$'
                ) {
                    throw "A persistent member row is malformed, colliding, or not ordered."
                }
                $priorPath = $memberPath
                $memberBytes += [int64]$member.bytes
            }
            foreach ($projectedPath in $allPathSet) {
                $pathParts = $projectedPath.Split('/')
                for ($partCount = 1; $partCount -lt $pathParts.Count; $partCount += 1) {
                    $ancestor = [string]::Join('/', $pathParts[0..($partCount - 1)])
                    if (-not $directorySet.Contains($ancestor)) {
                        throw "A persistent projection is not ancestor-closed."
                    }
                }
            }
            $memberCanonical = Get-CanonicalJsonBytes -Value $members -AsArray
            $completeProjectionCanonical = Get-CanonicalJsonBytes -Value ([ordered]@{
                directories = [object[]]$directories
                members = [object[]]$members
            })
            if (
                [int64]$projection.file_count -ne $members.Count -or
                [int64]$projection.directory_count -ne $directories.Count -or
                [int64]$projection.entry_count -ne ($members.Count + $directories.Count) -or
                [int64]$projection.total_bytes -ne $memberBytes -or
                $projection.projection_sha256 -cne (Get-BytesSha256 -Bytes $memberCanonical) -or
                $projection.complete_projection_sha256 -cne `
                    (Get-BytesSha256 -Bytes $completeProjectionCanonical)
            ) {
                throw "A persistent member projection has invalid counts, bytes, or hashes."
            }
            $governedIdentity = $governed[$projectionName]
            if (
                $governedIdentity.state -cne "PRESENT" -or
                $projection.directory_identity.device -ne $governedIdentity.device -or
                $projection.directory_identity.inode -ne $governedIdentity.inode
            ) {
                throw "A persistent member projection lost its governed directory identity."
            }
        }
        $fixtureProjection = $memberProjections.fixture_project
        $fixtureGoverned = $governed.fixture_project
        if (
            $fixtureProjection.state -cne "PRESENT" -or
            $fixtureGoverned.state -cne "PRESENT" -or
            $fixtureProjection.directory_identity.device -ne $fixtureGoverned.device -or
            $fixtureProjection.directory_identity.inode -ne $fixtureGoverned.inode
        ) {
            throw "The immutable fixture-project projection is absent or identity-incoherent."
        }
        foreach ($mutableName in @("scratch", "source", "wheelhouse", "output")) {
            $mutableProjection = $memberProjections[$mutableName]
            $mutableGoverned = $governed[$mutableName]
            $mutableInventory = $namespaceInventories[$mutableName]
            $mutableInventoryAbsent = (
                $mutableInventory.Contains("state") -and
                $mutableInventory.state -ceq "ABSENT"
            )
            $mutableAbsent = (
                $mutableGoverned.state -ceq "ABSENT" -or
                $mutableProjection.state -ceq "ABSENT" -or
                $mutableInventoryAbsent
            )
            if ($mutableAbsent) {
                $expectedAbsentGoverned = [ordered]@{
                    path = $governedPaths[$mutableName]
                    state = "ABSENT"
                    type = "ABSENT"
                }
                $expectedAbsentInventory = [ordered]@{ state = "ABSENT" }
                $expectedAbsentProjection = [ordered]@{
                    state = "ABSENT"
                    directories = @()
                    members = @()
                }
                if (
                    -not (Test-MrieCanonicalEqual `
                        -Left $mutableGoverned `
                        -Right $expectedAbsentGoverned) -or
                    -not (Test-MrieCanonicalEqual `
                        -Left $mutableInventory `
                        -Right $expectedAbsentInventory) -or
                    -not (Test-MrieCanonicalEqual `
                        -Left $mutableProjection `
                        -Right $expectedAbsentProjection)
                ) {
                    throw "A mutable namespace absence is inconsistent across census views."
                }
            }
            elseif (
                $mutableGoverned.state -cne "PRESENT" -or
                $mutableProjection.state -cne "PRESENT" -or
                $mutableInventory.Contains("state") -or
                $mutableProjection.file_count -ne $mutableInventory.file_count -or
                $mutableProjection.directory_count -ne $mutableInventory.directory_count -or
                $mutableProjection.entry_count -ne $mutableInventory.entry_count -or
                $mutableProjection.total_bytes -ne $mutableInventory.total_bytes -or
                $mutableProjection.directory_identity.device -ne $mutableGoverned.device -or
                $mutableProjection.directory_identity.inode -ne $mutableGoverned.inode
            ) {
                throw "A mutable namespace projection does not match its inventory."
            }
        }
        Assert-MrieExactChildProjection `
            -ParentProjection $memberProjections.scratch `
            -ChildProjection $memberProjections.source `
            -ChildRoot "source" `
            -Context "Scratch/source member projection"
        Assert-MrieExactChildProjection `
            -ParentProjection $memberProjections.scratch `
            -ChildProjection $memberProjections.wheelhouse `
            -ChildRoot "wheelhouse" `
            -Context "Scratch/wheelhouse member projection"
        Assert-MrieExactChildProjection `
            -ParentProjection $memberProjections.fixture_project `
            -ChildProjection $memberProjections.output `
            -ChildRoot "data/silver/reproduced" `
            -Context "Fixture-project/output member projection"
        if (
            $expectedPhase -ceq "ADMISSION" -and
            (
                $memberProjections.source.state -cne "ABSENT" -or
                $memberProjections.wheelhouse.state -cne "ABSENT"
            )
        ) {
            throw "The admission census unexpectedly contains a build child namespace."
        }
        $fixtureMembers = @($memberProjections.fixture_project.members)
        $outputMembers = @($memberProjections.output.members)
        if ($memberProjections.output.state -ceq "PRESENT") {
            $expectedOutputMembers = @(
                $fixtureMembers | Where-Object {
                    ([string]$_.path).StartsWith(
                        "data/silver/reproduced/",
                        [System.StringComparison]::Ordinal
                    )
                } | ForEach-Object {
                    [ordered]@{
                        path = ([string]$_.path).Substring("data/silver/reproduced/".Length)
                        bytes = $_.bytes
                        sha256 = $_.sha256
                    }
                }
            )
            if (-not (Test-MrieCanonicalEqual `
                -Left $outputMembers `
                -Right $expectedOutputMembers)) {
                throw "The output member projection is not an exact fixture-project subset."
            }
        }

        $artifactInventoryMembers = [System.Collections.Generic.List[object]]::new()
        $evidenceInventoryMembers = [System.Collections.Generic.List[object]]::new()
        $null = $evidenceInventoryMembers.Add(
            [ordered]@{ path = "artifacts"; type = "DIRECTORY" }
        )
        foreach ($reservedRow in $snapshotObjects) {
            if (
                $reservedRow.state -cne "PRESENT" -or
                -not ([string]$reservedRow.path).StartsWith(
                    $artifactPrefix,
                    [System.StringComparison]::Ordinal
                )
            ) {
                continue
            }
            $artifactRelative = ([string]$reservedRow.path).Substring($artifactPrefix.Length)
            if ($artifactRelative.Contains("/")) {
                throw "A Rule 80 artifact reservation unexpectedly contains a subdirectory."
            }
            $artifactMember = [ordered]@{
                path = $artifactRelative
                type = "FILE"
                bytes = $reservedRow.bytes
                sha256 = $reservedRow.sha256
            }
            $null = $artifactInventoryMembers.Add($artifactMember)
            $null = $evidenceInventoryMembers.Add([ordered]@{
                path = "artifacts/" + $artifactRelative
                type = "FILE"
                bytes = $reservedRow.bytes
                sha256 = $reservedRow.sha256
            })
        }
        $computedArtifactsInventory = Get-MrieStreamingInventoryIdentity `
            -Members ([object[]]$artifactInventoryMembers.ToArray())
        $computedEvidenceInventory = Get-MrieStreamingInventoryIdentity `
            -Members ([object[]]$evidenceInventoryMembers.ToArray())
        if (
            -not (Test-MrieCanonicalEqual `
                -Left $computedArtifactsInventory `
                -Right $namespaceInventories.artifacts) -or
            -not (Test-MrieCanonicalEqual `
                -Left $computedEvidenceInventory `
                -Right $namespaceInventories.evidence)
        ) {
            throw "An evidence/artifacts namespace inventory is not independently reproducible."
        }

        $mutableInventoryMembers = [ordered]@{}
        foreach ($mutableName in @("scratch", "source", "wheelhouse", "output")) {
            $projection = $memberProjections[$mutableName]
            if ($projection.state -ceq "ABSENT") {
                $mutableInventoryMembers[$mutableName] = @()
                continue
            }
            $projectionRows = [System.Collections.Generic.List[object]]::new()
            foreach ($directoryPath in @($projection.directories)) {
                $null = $projectionRows.Add([ordered]@{
                    path = [string]$directoryPath
                    type = "DIRECTORY"
                })
            }
            foreach ($member in @($projection.members)) {
                $null = $projectionRows.Add([ordered]@{
                    path = [string]$member.path
                    type = "FILE"
                    bytes = $member.bytes
                    sha256 = $member.sha256
                })
            }
            $projectionRowArray = [object[]]$projectionRows.ToArray()
            $mutableInventoryMembers[$mutableName] = $projectionRowArray
            $computedMutableInventory = Get-MrieStreamingInventoryIdentity `
                -Members $projectionRowArray
            if (-not (Test-MrieCanonicalEqual `
                -Left $computedMutableInventory `
                -Right $namespaceInventories[$mutableName])) {
                throw "A mutable namespace inventory is not independently reproducible."
            }
        }

        $runInventoryRows = [System.Collections.Generic.List[object]]::new()
        $runDirectories = [System.Collections.Generic.HashSet[string]]::new(
            [System.StringComparer]::Ordinal
        )
        foreach ($directoryPath in @(
            "evidence", "evidence/artifacts", "fixtures", "fixtures/project"
        )) {
            $null = $runDirectories.Add($directoryPath)
        }
        if ($governed.scratch.state -ceq "PRESENT") {
            $null = $runDirectories.Add("scratch-environment")
            foreach ($scratchRow in @($mutableInventoryMembers.scratch)) {
                if ($scratchRow.type -ceq "DIRECTORY") {
                    $null = $runDirectories.Add(
                        "scratch-environment/" + [string]$scratchRow.path
                    )
                }
                else {
                    $null = $runInventoryRows.Add([ordered]@{
                        path = "scratch-environment/" + [string]$scratchRow.path
                        type = "FILE"
                        bytes = $scratchRow.bytes
                        sha256 = $scratchRow.sha256
                    })
                }
            }
        }
        foreach ($fixtureDirectory in @($memberProjections.fixture_project.directories)) {
            $null = $runDirectories.Add(
                "fixtures/project/" + [string]$fixtureDirectory
            )
        }
        foreach ($member in @($memberProjections.fixture_project.members)) {
            $null = $runInventoryRows.Add([ordered]@{
                path = "fixtures/project/" + [string]$member.path
                type = "FILE"
                bytes = $member.bytes
                sha256 = $member.sha256
            })
        }
        foreach ($artifactRow in $artifactInventoryMembers) {
            $null = $runInventoryRows.Add([ordered]@{
                path = "evidence/artifacts/" + [string]$artifactRow.path
                type = "FILE"
                bytes = $artifactRow.bytes
                sha256 = $artifactRow.sha256
            })
        }
        foreach ($directoryPath in $runDirectories) {
            $null = $runInventoryRows.Add([ordered]@{
                path = $directoryPath
                type = "DIRECTORY"
            })
        }
        $computedRunInventory = Get-MrieStreamingInventoryIdentity `
            -Members ([object[]]$runInventoryRows.ToArray())
        if (-not (Test-MrieCanonicalEqual `
            -Left $computedRunInventory `
            -Right $namespaceInventories.run_root)) {
            throw "The whole-run namespace inventory is not independently reproducible."
        }
    }

    Assert-MriePersistentSnapshotTimeline `
        -SnapshotDocuments ([object[]]$snapshotDocuments.ToArray()) `
        -SnapshotSummaries $snapshots `
        -TransitionDocuments ([object[]]$orderedTransitions.ToArray()) `
        -TransitionReferences ([object[]]$orderedTransitionReferences.ToArray()) `
        -ApplicationCapacityReference $CoordinatorTerminal.application_capacity_evidence `
        -CoordinatorEvidenceReference $CoordinatorTerminal.coordinator_evidence `
        -Scenario $Scenario `
        -PairedFailureProof $CoordinatorTerminal.paired_failure_proof `
        -RunRelativePath $RunRelativePath

    $preflightDetails = $orderedTransitions[1].details
    if ($preflightDetails -isnot [System.Collections.IDictionary]) {
        throw "The preflight transaction details are invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $preflightDetails `
        -ExpectedKeys @(
            "git_verified", "governance_enforced", "preflight_command_count",
            "static_identities_verified"
        ) `
        -Context "Preflight transaction details"
    if (
        -not (Test-MrieExactBoolean `
            -Value $preflightDetails.governance_enforced -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $preflightDetails.git_verified -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $preflightDetails.static_identities_verified -Expected $true) -or
        -not (Test-MrieExactInteger -Value $preflightDetails.preflight_command_count) -or
        $preflightDetails.preflight_command_count -ne 7
    ) {
        throw "The preflight transaction details do not prove the exact governed preflight."
    }

    $workerPlanDetails = $orderedTransitions[2].details
    if ($workerPlanDetails -isnot [System.Collections.IDictionary]) {
        throw "The worker-plan transaction details are invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $workerPlanDetails `
        -ExpectedKeys @("source_binding", "worker_claim", "worker_plan") `
        -Context "Worker-plan transaction details"
    if ($workerPlanDetails.source_binding -cne "BOUND_OFFLINE_WHEEL") {
        throw "The worker-plan transaction did not retain the exact offline source binding."
    }
    $workerPlanArtifacts = [ordered]@{}
    foreach ($workerReferenceContract in @(
        [ordered]@{
            name = "worker_plan"
            path = $artifactPrefix + "worker-plan.json"
            maximum_bytes = [int64]32768
        },
        [ordered]@{
            name = "worker_claim"
            path = $artifactPrefix + "worker-claim.json"
            maximum_bytes = [int64]32768
        }
    )) {
        $reference = $workerPlanDetails[$workerReferenceContract.name]
        if (
            $reference -isnot [System.Collections.IDictionary] -or
            $reference.path -cne $workerReferenceContract.path
        ) {
            throw "A worker-plan transaction reference drifted from its reservation."
        }
        $workerArtifactRead = Read-MrieCanonicalJsonReference `
            -Reference $reference `
            -AuthorizedRoot $ProjectRoot `
            -RequiredRelativePrefix $RunRelativePath `
            -MaximumBytes $workerReferenceContract.maximum_bytes `
            -Context "Worker-plan transaction artifact"
        $workerPlanArtifacts[$workerReferenceContract.name] = $workerArtifactRead
    }
    Assert-MrieGovernedWorkerPlan `
        -Plan $workerPlanArtifacts.worker_plan.document `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -Scenario $Scenario `
        -ReproductionId $ReproductionId `
        -ReducedKeys $reducedKeys `
        -GenesisReference $chain.genesis `
        -ReservationSha256 $chain.reservation_sha256 `
        -ReservedObjectCount $expectedReservations.Count `
        -CleanupSnapshotDocument $snapshotDocuments[2]

    $preterminalSnapshot = $snapshotDocuments[1]
    $preterminalGoverned = $preterminalSnapshot.governed_namespaces
    $preterminalInventories = $preterminalSnapshot.namespace_inventories
    $preterminalProjections = $preterminalSnapshot.member_projections
    $preterminalBuildInventory = (
        $workerPlanArtifacts.worker_plan.document.reduced_worker_projection.build_import_inventory
    )
    $expectedAbsentSourceGoverned = [ordered]@{
        path = $governedPaths.source
        state = "ABSENT"
        type = "ABSENT"
    }
    $expectedAbsentSourceInventory = [ordered]@{ state = "ABSENT" }
    $expectedAbsentSourceProjection = [ordered]@{
        directories = @()
        members = @()
        state = "ABSENT"
    }
    if (
        -not (Test-MrieCanonicalEqual `
            -Left $preterminalGoverned.source `
            -Right $expectedAbsentSourceGoverned) -or
        -not (Test-MrieCanonicalEqual `
            -Left $preterminalInventories.source `
            -Right $expectedAbsentSourceInventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $preterminalProjections.source `
            -Right $expectedAbsentSourceProjection)
    ) {
        throw "The PRETERMINAL census did not prove the transformed source tree absent."
    }
    $wheelhouseGoverned = $preterminalGoverned.wheelhouse
    $wheelhouseInventory = $preterminalInventories.wheelhouse
    $wheelhouseProjection = $preterminalProjections.wheelhouse
    if (
        $wheelhouseGoverned.state -cne "PRESENT" -or
        $wheelhouseInventory.Contains("state") -or
        $wheelhouseProjection.state -cne "PRESENT" -or
        [int64]$wheelhouseInventory.file_count -ne 2 -or
        [int64]$wheelhouseInventory.directory_count -ne 0 -or
        [int64]$wheelhouseInventory.entry_count -ne 2 -or
        [int64]$wheelhouseInventory.total_bytes -ne `
            [int64]$preterminalBuildInventory.retained_wheelhouse_output.total_bytes -or
        @($wheelhouseProjection.directories).Count -ne 0 -or
        [int64]$wheelhouseProjection.file_count -ne 2 -or
        [int64]$wheelhouseProjection.directory_count -ne 0 -or
        [int64]$wheelhouseProjection.entry_count -ne 2 -or
        [int64]$wheelhouseProjection.total_bytes -ne `
            [int64]$preterminalBuildInventory.retained_wheelhouse_output.total_bytes
    ) {
        throw "The PRETERMINAL wheelhouse census lost its exact retained-output aggregate."
    }
    $wheelhouseMembers = @($wheelhouseProjection.members)
    $inventoryRows = @(
        $wheelhouseMembers | Where-Object { $_.path -ceq "build-import-inventory.json" }
    )
    $wheelRows = @(
        $wheelhouseMembers | Where-Object {
            $wheelPath = [string]$_.path
            $wheelPath -ceq "mrie-0.0.0-py3-none-any.whl"
        }
    )
    if (
        $wheelhouseMembers.Count -ne 2 -or
        $inventoryRows.Count -ne 1 -or
        $wheelRows.Count -ne 1 -or
        -not (Test-MrieCanonicalEqual -Left $inventoryRows[0] -Right ([ordered]@{
            path = "build-import-inventory.json"
            bytes = $preterminalBuildInventory.bytes
            sha256 = $preterminalBuildInventory.sha256
        })) -or
        -not (Test-MrieCanonicalEqual -Left $wheelRows[0] -Right ([ordered]@{
            path = "mrie-0.0.0-py3-none-any.whl"
            bytes = $preterminalBuildInventory.project_wheel.bytes
            sha256 = $preterminalBuildInventory.project_wheel.sha256
        }))
    ) {
        throw "The PRETERMINAL wheelhouse members lost their exact inventory or wheel identity."
    }
    $scratchMembers = @($preterminalProjections.scratch.members)
    $scratchDirectories = @($preterminalProjections.scratch.directories)
    if (
        @($scratchMembers | Where-Object {
            $_.path -ceq "source" -or
                ([string]$_.path).StartsWith("source/", [System.StringComparison]::Ordinal)
        }).Count -ne 0 -or
        @($scratchDirectories | Where-Object {
            $_ -ceq "source" -or
                ([string]$_).StartsWith("source/", [System.StringComparison]::Ordinal)
        }).Count -ne 0
    ) {
        throw "The PRETERMINAL scratch projection retained a transformed source path."
    }
    $scratchWheelhouseMembers = @(
        $scratchMembers | Where-Object {
            ([string]$_.path).StartsWith("wheelhouse/", [System.StringComparison]::Ordinal)
        } | ForEach-Object {
            [ordered]@{
                path = ([string]$_.path).Substring("wheelhouse/".Length)
                bytes = $_.bytes
                sha256 = $_.sha256
            }
        }
    )
    if (-not (Test-MrieCanonicalEqual `
        -Left $scratchWheelhouseMembers `
        -Right $wheelhouseMembers
    )) {
        throw "The PRETERMINAL scratch projection does not contain the exact wheelhouse subset."
    }

    $workerCompleteDetails = $orderedTransitions[3].details
    if ($workerCompleteDetails -isnot [System.Collections.IDictionary]) {
        throw "The worker-complete transaction details are invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $workerCompleteDetails `
        -ExpectedKeys @(
            "application_capacity_evidence_reservation", "candidate_complete",
            "dependency_import_inventory", "worker_reason_code", "worker_result", "worker_status"
        ) `
        -Context "Worker-complete transaction details"
    $expectedWorkerStatus = if ($Scenario -ceq "SUCCESS") {
        "WORKER_OUTPUT_VERIFIED_NONTERMINAL"
    }
    else {
        "FAIL_CLOSED"
    }
    $expectedWorkerReasonCode = if ($Scenario -ceq "SUCCESS") {
        "NOT_APPLICABLE"
    }
    else {
        "INJECTED_FAILURE_AFTER_OUTPUT"
    }
    if (
        $workerCompleteDetails.worker_status -cne $expectedWorkerStatus -or
        $workerCompleteDetails.worker_reason_code -cne $expectedWorkerReasonCode
    ) {
        throw "The worker-complete transition lost its exact scenario-specific result state."
    }
    $capacityReservationPath = $artifactPrefix + "application-capacity.json"
    if (
        -not $registry.Contains($capacityReservationPath) -or
        -not (Test-MrieCanonicalEqual `
            -Left $workerCompleteDetails.application_capacity_evidence_reservation `
            -Right $registry[$capacityReservationPath])
    ) {
        throw "The worker-complete transition lost its exact application-capacity reservation."
    }
    $workerResultReference = $workerCompleteDetails.worker_result
    if (
        $workerResultReference -isnot [System.Collections.IDictionary] -or
        $workerResultReference.path -cne ($artifactPrefix + "worker-result.json")
    ) {
        throw "The worker-result transaction reference drifted."
    }
    $workerResultRead = Read-MrieCanonicalJsonReference `
        -Reference $workerResultReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes 32768 `
        -Context "Worker result transaction artifact"
    $workerCompleteArtifacts = [ordered]@{}
    foreach ($optionalContract in @(
        [ordered]@{
            name = "dependency_import_inventory"
            path = $artifactPrefix + "dependency-import-inventory.json"
            maximum_bytes = [int64]8388608
        },
        [ordered]@{
            name = "candidate_complete"
            path = $artifactPrefix + "candidate-complete.json"
            maximum_bytes = [int64]32768
        }
    )) {
        $optionalReference = $workerCompleteDetails[$optionalContract.name]
        if ($optionalReference -isnot [System.Collections.IDictionary]) {
            throw "A worker-complete optional reference is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $optionalReference `
            -ExpectedKeys @("bytes", "path", "sha256", "state") `
            -Context "Worker-complete retained artifact"
        if (
            $optionalReference.state -cne "PRESENT" -or
            $optionalReference.path -cne $optionalContract.path
        ) {
            throw "A worker-complete retained artifact is not exact and present."
        }
        $directReference = [ordered]@{
            bytes = $optionalReference.bytes
            path = $optionalReference.path
            sha256 = $optionalReference.sha256
        }
        $optionalRead = Read-MrieCanonicalJsonReference `
            -Reference $directReference `
            -AuthorizedRoot $ProjectRoot `
            -RequiredRelativePrefix $RunRelativePath `
            -MaximumBytes $optionalContract.maximum_bytes `
            -Context "Worker-complete retained artifact"
        $workerCompleteArtifacts[$optionalContract.name] = [ordered]@{
            document = $optionalRead.document
            reference = $directReference
        }
    }

    $cleanupDetails = $orderedTransitions[4].details
    if ($cleanupDetails -isnot [System.Collections.IDictionary]) {
        throw "The cleanup transaction details are invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $cleanupDetails `
        -ExpectedKeys @(
            "application_capacity_evidence", "coordinator_evidence", "output_disposition",
            "persistent_snapshot", "post_cutoff_creation_policy", "scratch_disposition"
        ) `
        -Context "Cleanup transaction details"
    Assert-MrieReferenceIdentityEqual `
        -Left $cleanupDetails.persistent_snapshot `
        -Right $snapshots[2].reference `
        -Context "Cleanup transition census"
    if (
        $cleanupDetails.scratch_disposition -cne $snapshots[2].scratch_disposition -or
        $cleanupDetails.output_disposition -cne $snapshots[2].output_disposition -or
        -not (Test-MrieCanonicalEqual `
            -Left $cleanupDetails.application_capacity_evidence `
            -Right $CoordinatorTerminal.application_capacity_evidence) -or
        -not (Test-MrieCanonicalEqual `
            -Left $cleanupDetails.coordinator_evidence `
            -Right $CoordinatorTerminal.coordinator_evidence) -or
        -not (Test-MrieCanonicalEqual `
            -Left $cleanupDetails.post_cutoff_creation_policy `
            -Right $snapshotDocuments[2].post_cutoff_creation_policy)
    ) {
        throw "The cleanup transition does not exactly bind its cleanup census."
    }

    $terminalTransitionDetails = $orderedTransitions[5].details
    if ($terminalTransitionDetails -isnot [System.Collections.IDictionary]) {
        throw "The terminal transaction details are invalid."
    }
    if ($Scenario -ceq "SUCCESS") {
        Assert-MrieExactKeys `
            -Mapping $terminalTransitionDetails `
            -ExpectedKeys @(
                "application_capacity_evidence", "cleanup", "coordinator_evidence",
                "persistent_snapshot_refs", "status"
            ) `
            -Context "Success terminal transaction details"
        $expectedSnapshotReferences = @($snapshots | ForEach-Object { $_.reference })
        if (
            $terminalTransitionDetails.persistent_snapshot_refs -isnot
                [System.Collections.IList] -or
            $terminalTransitionDetails.status -cne
                "COORDINATOR_READY_FOR_WRAPPER_FINALIZATION" -or
            -not (Test-MrieCanonicalEqual `
                -Left $terminalTransitionDetails.cleanup `
                -Right $CoordinatorTerminal.cleanup) -or
            -not (Test-MrieCanonicalEqual `
                -Left @($terminalTransitionDetails.persistent_snapshot_refs) `
                -Right $expectedSnapshotReferences) -or
            -not (Test-MrieCanonicalEqual `
                -Left $terminalTransitionDetails.application_capacity_evidence `
                -Right $CoordinatorTerminal.application_capacity_evidence) -or
            -not (Test-MrieCanonicalEqual `
                -Left $terminalTransitionDetails.coordinator_evidence `
                -Right $CoordinatorTerminal.coordinator_evidence)
        ) {
            throw "The success terminal transition lost its status, cleanup, or census chain."
        }
    }
    else {
        Assert-MrieExactKeys `
            -Mapping $CoordinatorTerminal.primary_failure `
            -ExpectedKeys @("classification", "reason_code", "terminal_stage") `
            -Context "Fail-closed terminal primary failure"
        foreach ($key in @("classification", "reason_code", "terminal_stage")) {
            if (
                $CoordinatorTerminal.primary_failure[$key] -isnot [string] -or
                [string]::IsNullOrEmpty([string]$CoordinatorTerminal.primary_failure[$key]) -or
                ([string]$CoordinatorTerminal.primary_failure[$key]).Length -gt 256
            ) {
                throw "The fail-closed terminal primary failure is not a bounded exact string map."
            }
        }
        $terminalSecondaryFailureCodes = @($CoordinatorTerminal.secondary_failure_codes)
        if (
            $CoordinatorTerminal.secondary_failure_codes -isnot [System.Collections.IList] -or
            $terminalSecondaryFailureCodes.Count -ne 0
        ) {
            throw "The qualified fail-closed terminal must have an empty secondary-failure ledger."
        }
        foreach ($code in $terminalSecondaryFailureCodes) {
            if ($code -isnot [string] -or [string]::IsNullOrEmpty($code) -or $code.Length -gt 256) {
                throw "The fail-closed terminal has an invalid secondary failure code."
            }
        }
        $recoveryGenerationCount = $terminalSequence - 899
        for ($recoveryOffset = 0; $recoveryOffset -lt $recoveryGenerationCount; $recoveryOffset += 1) {
            $recoverySequence = 900 + $recoveryOffset
            $recoveryTransitionIndex = 5 + $recoveryOffset
            $recoverySnapshotIndex = 3 + $recoveryOffset
            $recoveryDetails = $orderedTransitions[$recoveryTransitionIndex].details
            if ($recoveryDetails -isnot [System.Collections.IDictionary]) {
                throw "A fail-closed recovery transition has invalid details."
            }
            Assert-MrieExactKeys `
                -Mapping $recoveryDetails `
                -ExpectedKeys @(
                    "application_capacity_evidence", "cleanup", "coordinator_evidence",
                    "output_disposition", "persistent_snapshot", "post_cutoff_creation_policy",
                    "primary_failure", "scratch_disposition", "secondary_failure_codes", "status"
                ) `
                -Context "Fail-closed recovery $recoverySequence transaction details"
            Assert-MrieReferenceIdentityEqual `
                -Left $recoveryDetails.persistent_snapshot `
                -Right $snapshots[$recoverySnapshotIndex].reference `
                -Context "Fail-closed recovery $recoverySequence census"

            $recoverySecondaryFailureCodes = @($recoveryDetails.secondary_failure_codes)
            if (
                $recoveryDetails.secondary_failure_codes -isnot [System.Collections.IList] -or
                $recoverySecondaryFailureCodes.Count -gt $terminalSecondaryFailureCodes.Count -or
                $recoverySecondaryFailureCodes.Count -gt 32
            ) {
                throw "A fail-closed recovery secondary-failure prefix is invalid."
            }
            for (
                $secondaryIndex = 0;
                $secondaryIndex -lt $recoverySecondaryFailureCodes.Count;
                $secondaryIndex += 1
            ) {
                $code = $recoverySecondaryFailureCodes[$secondaryIndex]
                if (
                    $code -isnot [string] -or
                    [string]::IsNullOrEmpty($code) -or
                    $code.Length -gt 256 -or
                    $code -cne $terminalSecondaryFailureCodes[$secondaryIndex]
                ) {
                    throw "A fail-closed recovery secondary-failure prefix drifted."
                }
            }

            $recoveryCleanup = $recoveryDetails.cleanup
            if ($recoveryCleanup -isnot [System.Collections.IDictionary]) {
                throw "A fail-closed recovery cleanup record is invalid."
            }
            Assert-MrieExactKeys `
                -Mapping $recoveryCleanup `
                -ExpectedKeys @("error_codes", "partial_output", "scratch_environment", "uncertainty") `
                -Context "Fail-closed recovery $recoverySequence cleanup"
            $recoveryCleanupErrorCodes = @($recoveryCleanup.error_codes)
            if (
                $recoveryCleanup.partial_output -cnotin @("REMOVED_AND_ABSENT", "UNCERTAIN") -or
                $recoveryCleanup.scratch_environment -cnotin @(
                    "REMOVED_AND_ABSENT", "UNCERTAIN"
                ) -or
                $recoveryCleanup.uncertainty -isnot [bool] -or
                $recoveryCleanup.error_codes -isnot [System.Collections.IList] -or
                $recoveryCleanupErrorCodes.Count -gt 64
            ) {
                throw "A fail-closed recovery cleanup record is outside its bounded schema."
            }
            foreach ($code in $recoveryCleanupErrorCodes) {
                if ($code -isnot [string] -or [string]::IsNullOrEmpty($code) -or $code.Length -gt 256) {
                    throw "A fail-closed recovery cleanup code is invalid."
                }
            }
            $scratchDisposition = [string]$snapshots[$recoverySnapshotIndex].scratch_disposition
            $outputDisposition = [string]$snapshots[$recoverySnapshotIndex].output_disposition
            $cleanupMustBeUncertain = (
                $scratchDisposition -ceq "PRESENT" -or
                $outputDisposition -ceq "PRESENT" -or
                $recoveryCleanupErrorCodes.Count -gt 0
            )
            if (
                ($scratchDisposition -ceq "REMOVED_AND_ABSENT" -and
                    $recoveryCleanup.scratch_environment -cne "REMOVED_AND_ABSENT") -or
                ($scratchDisposition -ceq "PRESENT" -and
                    $recoveryCleanup.scratch_environment -cne "UNCERTAIN") -or
                ($outputDisposition -ceq "REMOVED_AND_ABSENT" -and
                    $recoveryCleanup.partial_output -cne "REMOVED_AND_ABSENT") -or
                ($outputDisposition -ceq "PRESENT" -and
                    $recoveryCleanup.partial_output -cne "UNCERTAIN") -or
                ($cleanupMustBeUncertain -and -not [bool]$recoveryCleanup.uncertainty) -or
                $recoveryDetails.status -cne "FAIL_CLOSED" -or
                -not (Test-MrieCanonicalEqual `
                    -Left $recoveryDetails.primary_failure `
                    -Right $CoordinatorTerminal.primary_failure) -or
                $recoveryDetails.scratch_disposition -cne $scratchDisposition -or
                $recoveryDetails.output_disposition -cne $outputDisposition -or
                -not (Test-MrieCanonicalEqual `
                    -Left $recoveryDetails.post_cutoff_creation_policy `
                    -Right $snapshotDocuments[$recoverySnapshotIndex].post_cutoff_creation_policy) -or
                -not (Test-MrieCanonicalEqual `
                    -Left $recoveryDetails.application_capacity_evidence `
                    -Right $CoordinatorTerminal.application_capacity_evidence) -or
                -not (Test-MrieCanonicalEqual `
                    -Left $recoveryDetails.coordinator_evidence `
                    -Right $CoordinatorTerminal.coordinator_evidence)
            ) {
                throw "A fail-closed recovery transition lost its exact census or evidence binding."
            }
            if (
                $recoveryOffset -eq ($recoveryGenerationCount - 1) -and
                (
                    -not (Test-MrieCanonicalEqual `
                        -Left $recoverySecondaryFailureCodes `
                        -Right $terminalSecondaryFailureCodes) -or
                    -not (Test-MrieCanonicalEqual `
                        -Left $recoveryCleanup `
                        -Right $CoordinatorTerminal.cleanup)
                )
            ) {
                throw "The final fail-closed recovery generation does not bind the terminal outcome."
            }
        }
    }
    Assert-MrieTransactionPrefixBinding `
        -Prefix $CoordinatorTransactionPrefix `
        -CompactFinalChain $chain `
        -OrderedTransitionReferences ([object[]]$orderedTransitionReferences.ToArray()) `
        -ExpandedSnapshotSummaries ([object[]]$expandedSnapshotSummaries.ToArray()) `
        -CompactSnapshotSummaries $snapshots `
        -ReservationSha256 $chain.reservation_sha256 `
        -TransactionId $transactionId `
        -ExpectedKind "EXPANDED"
    Assert-MrieTransactionPrefixBinding `
        -Prefix $CapacityTransactionPrefix `
        -CompactFinalChain $chain `
        -OrderedTransitionReferences ([object[]]$orderedTransitionReferences.ToArray()) `
        -ExpandedSnapshotSummaries ([object[]]$expandedSnapshotSummaries.ToArray()) `
        -CompactSnapshotSummaries $snapshots `
        -ReservationSha256 $chain.reservation_sha256 `
        -TransactionId $transactionId `
        -ExpectedKind "COMPACT"
    return [ordered]@{
        artifact_reservation_count = $artifactReservationCount
        artifact_reservation_maximum_bytes = $artifactReservationMaximumBytes
        chain = $chain
        cleanup_snapshot = $snapshots[2]
        cleanup_snapshot_document = $snapshotDocuments[2]
        terminal_snapshot = $snapshots[$snapshots.Count - 1]
        terminal_snapshot_document = $snapshotDocuments[$snapshotDocuments.Count - 1]
        expanded_snapshot_summaries = [object[]]$expandedSnapshotSummaries.ToArray()
        ordered_transition_documents = [object[]]$orderedTransitions.ToArray()
        ordered_transition_references = [object[]]$orderedTransitionReferences.ToArray()
        genesis = $chain.genesis
        registry = $registry
        reservation_maximum_bytes = $reservationMaximumBytes
        reservation_sha256 = $chain.reservation_sha256
        tip = $chain.tip
        worker_claim_document = $workerPlanArtifacts.worker_claim.document
        worker_claim_reference = $workerPlanDetails.worker_claim
        worker_result_document = $workerResultRead.document
        worker_result_reference = $workerResultReference
        dependency_import_inventory_document = (
            $workerCompleteArtifacts.dependency_import_inventory.document
        )
        dependency_import_inventory_reference = (
            $workerCompleteArtifacts.dependency_import_inventory.reference
        )
        candidate_complete_document = $workerCompleteArtifacts.candidate_complete.document
        candidate_complete_reference = $workerCompleteArtifacts.candidate_complete.reference
        worker_plan_document = $workerPlanArtifacts.worker_plan.document
        worker_plan_reference = $workerPlanDetails.worker_plan
    }
}

function Assert-MrieApplicationCapacityPolicy {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Policy,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Policy `
        -ExpectedKeys @(
            "atomic_filesystem_capacity_enforcement", "configured_budgets", "enforcement"
        ) `
        -Context $Context
    $budgets = $Policy.configured_budgets
    Assert-MrieExactKeys `
        -Mapping $budgets `
        -ExpectedKeys @(
            "maximum_archive_bytes", "maximum_archive_members", "maximum_cleanup_depth",
            "maximum_directory_count", "maximum_file_count",
            "maximum_inventory_projection_bytes", "maximum_json_evidence_bytes",
            "maximum_namespace_entries", "maximum_stream_bytes_per_channel",
            "maximum_total_bytes", "maximum_worker_claim_bytes",
            "maximum_worker_plan_bytes", "maximum_worker_result_bytes"
        ) `
        -Context "$Context configured budgets"
    $expectedBudgets = [ordered]@{
        maximum_archive_bytes = [int64]536870912
        maximum_archive_members = [int64]20000
        maximum_cleanup_depth = [int64]128
        maximum_directory_count = [int64]20000
        maximum_file_count = [int64]20000
        maximum_inventory_projection_bytes = [int64]8388608
        maximum_json_evidence_bytes = [int64]32768
        maximum_namespace_entries = [int64]100000
        maximum_stream_bytes_per_channel = [int64]16777216
        maximum_total_bytes = [int64]536870912
        maximum_worker_claim_bytes = [int64]32768
        maximum_worker_plan_bytes = [int64]32768
        maximum_worker_result_bytes = [int64]32768
    }
    foreach ($key in $expectedBudgets.Keys) {
        if (
            -not (Test-MrieExactInteger -Value $budgets[$key]) -or
            [int64]$budgets[$key] -ne [int64]$expectedBudgets[$key]
        ) {
            throw "$Context configured budget '$key' drifted."
        }
    }
    if (
        $Policy.enforcement -cne "APPLICATION_PRE_OPERATION_CHECKS" -or
        -not (Test-MrieExactBoolean `
            -Value $Policy.atomic_filesystem_capacity_enforcement -Expected $false)
    ) {
        throw "$Context capacity policy drifted."
    }
}

function Assert-MrieSyntheticFixtureManifest {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Manifest,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Recipe,

        [Parameter(Mandatory = $true)]
        [string]$SchemaVersion,

        [Parameter(Mandatory = $true)]
        [int]$ExpectedFileCount,

        [Parameter(Mandatory = $true)]
        [int]$ExpectedDirectoryCount,

        [Parameter(Mandatory = $true)]
        [int64]$ExpectedTotalBytes,

        [Parameter(Mandatory = $true)]
        [int]$ExpectedCanonicalBytes,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedSha256,

        [Parameter(Mandatory = $true)]
        [bool]$IncludeQualityBinding,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $expectedKeys = @(
        "directory_count", "file_count", "members", "members_canonical_bytes",
        "members_sha256", "prepared_before_worker_execution", "schema_version", "total_bytes"
    )
    if ($IncludeQualityBinding) {
        $expectedKeys += @("quality_decision", "raw_record_count", "snapshot_id")
    }
    Assert-MrieExactKeys -Mapping $Manifest -ExpectedKeys $expectedKeys -Context $Context
    if (
        $Manifest.members -isnot [System.Collections.IList] -or
        $Manifest.schema_version -cne $SchemaVersion -or
        -not (Test-MrieExactBoolean `
            -Value $Manifest.prepared_before_worker_execution -Expected $true) -or
        -not (Test-MrieExactInteger -Value $Manifest.file_count) -or
        [int64]$Manifest.file_count -ne $ExpectedFileCount -or
        -not (Test-MrieExactInteger -Value $Manifest.directory_count) -or
        [int64]$Manifest.directory_count -ne $ExpectedDirectoryCount -or
        -not (Test-MrieExactInteger -Value $Manifest.total_bytes) -or
        [int64]$Manifest.total_bytes -ne $ExpectedTotalBytes -or
        -not (Test-MrieExactInteger -Value $Manifest.members_canonical_bytes) -or
        [int64]$Manifest.members_canonical_bytes -ne $ExpectedCanonicalBytes -or
        $Manifest.members_sha256 -isnot [string] -or
        $Manifest.members_sha256 -cne $ExpectedSha256
    ) {
        throw "$Context lost its exact fixed manifest identity."
    }
    $members = @($Manifest.members)
    if ($members.Count -ne $ExpectedFileCount) {
        throw "$Context has an invalid exact member count."
    }
    $memberTotalBytes = [int64]0
    $priorPath = $null
    foreach ($member in $members) {
        if ($member -isnot [System.Collections.IDictionary]) {
            throw "$Context contains a non-object member."
        }
        Assert-MrieExactKeys `
            -Mapping $member `
            -ExpectedKeys @("bytes", "path", "sha256") `
            -Context "$Context member"
        $path = [string]$member.path
        if (
            $member.path -isnot [string] -or
            -not (Test-MrieCanonicalRelativePath -Path $path) -or
            ($null -ne $priorPath -and [string]::CompareOrdinal($priorPath, $path) -ge 0) -or
            -not (Test-MrieExactInteger -Value $member.bytes) -or
            [int64]$member.bytes -lt 1 -or
            $member.sha256 -isnot [string] -or
            [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "$Context contains a malformed or unordered member."
        }
        $priorPath = $path
        $memberTotalBytes += [int64]$member.bytes
    }
    $memberBytes = Get-CanonicalJsonBytes -Value $members -AsArray
    if (
        $memberTotalBytes -ne $ExpectedTotalBytes -or
        $memberBytes.Length -ne $ExpectedCanonicalBytes -or
        (Get-BytesSha256 -Bytes $memberBytes) -cne $ExpectedSha256
    ) {
        throw "$Context member count, bytes, or hash does not reconcile."
    }
    if ($IncludeQualityBinding) {
        if (
            -not (Test-MrieExactInteger -Value $Manifest.raw_record_count) -or
            [int64]$Manifest.raw_record_count -ne [int64]$Recipe.raw_record_count -or
            $Manifest.snapshot_id -cne $Recipe.snapshot_id -or
            -not (Test-MrieCanonicalEqual `
                -Left $Manifest.quality_decision `
                -Right $Recipe.quality_decision)
        ) {
            throw "$Context lost its exact recipe quality binding."
        }
    }
}

function Assert-MrieSyntheticRuntimeFixtureMemberManifest {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Manifest,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FrozenManifest,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Manifest `
        -ExpectedKeys @(
            "directory_count", "file_count", "members", "members_sha256",
            "prepared_before_first_write", "quality_decision", "raw_record_count",
            "schema_version", "snapshot_id", "total_bytes"
        ) `
        -Context $Context
    if (
        $Manifest.members -isnot [System.Collections.IList] -or
        $Manifest.schema_version -cne "mrie.phase3d_synthetic_fixture_member_manifest.v1" -or
        -not (Test-MrieExactBoolean `
            -Value $Manifest.prepared_before_first_write -Expected $true) -or
        -not (Test-MrieExactInteger -Value $Manifest.file_count) -or
        -not (Test-MrieExactInteger -Value $Manifest.directory_count) -or
        -not (Test-MrieExactInteger -Value $Manifest.total_bytes) -or
        -not (Test-MrieExactInteger -Value $Manifest.raw_record_count) -or
        $Manifest.members_sha256 -isnot [string] -or
        [string]$Manifest.members_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $Manifest.snapshot_id -isnot [string] -or
        $Manifest.quality_decision -isnot [System.Collections.IDictionary]
    ) {
        throw "$Context has an invalid runtime-manifest contract."
    }
    if (
        [int64]$Manifest.file_count -ne [int64]$FrozenManifest.file_count -or
        [int64]$Manifest.directory_count -ne [int64]$FrozenManifest.directory_count -or
        [int64]$Manifest.total_bytes -ne [int64]$FrozenManifest.total_bytes -or
        [int64]$Manifest.raw_record_count -ne [int64]$FrozenManifest.raw_record_count -or
        $Manifest.members_sha256 -cne $FrozenManifest.members_sha256 -or
        $Manifest.snapshot_id -cne $FrozenManifest.snapshot_id -or
        -not (Test-MrieCanonicalEqual `
            -Left $Manifest.members `
            -Right $FrozenManifest.members) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Manifest.quality_decision `
            -Right $FrozenManifest.quality_decision)
    ) {
        throw "$Context drifted from the shared fields in the pre-worker frozen manifest."
    }
    $memberBytes = Get-CanonicalJsonBytes -Value @($Manifest.members) -AsArray
    if (
        $memberBytes.Length -ne [int64]$FrozenManifest.members_canonical_bytes -or
        (Get-BytesSha256 -Bytes $memberBytes) -cne $FrozenManifest.members_sha256
    ) {
        throw "$Context members do not reconcile to the frozen canonical identity."
    }
}

function Assert-MrieSyntheticFixtureBinding {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Binding,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Binding `
        -ExpectedKeys @(
            "canonical_bytes", "canonical_sha256", "complete_fixture_manifest",
            "member_manifest", "recipe", "schema_version"
        ) `
        -Context $Context
    if (
        $Binding.recipe -isnot [System.Collections.IDictionary] -or
        $Binding.complete_fixture_manifest -isnot [System.Collections.IDictionary] -or
        $Binding.member_manifest -isnot [System.Collections.IDictionary] -or
        $Binding.schema_version -cne "mrie.phase3d_synthetic_fixture_binding.v2" -or
        -not (Test-MrieExactInteger -Value $Binding.canonical_bytes) -or
        [int64]$Binding.canonical_bytes -ne 1604 -or
        $Binding.canonical_sha256 -isnot [string] -or
        $Binding.canonical_sha256 -cne
            "C41078FCD634C717400C7390ABC1A94478AFC69672E0AB4161798F0186DDD45C"
    ) {
        throw "$Context lost its exact fixed fixture-binding identity."
    }
    $recipe = $Binding.recipe
    Assert-MrieExactKeys `
        -Mapping $recipe `
        -ExpectedKeys @(
            "bar_timestamps_utc", "events", "manifest_storage", "normalized_record_count",
            "payload_identities", "quality_decision", "quality_manifest_id", "raw_record_count",
            "request_manifest_ids", "run_id", "schema_version", "session_dates", "snapshot_id",
            "source_manifest_ids", "symbols", "transport"
        ) `
        -Context "$Context recipe"
    if (
        $recipe.symbols -isnot [System.Collections.IList] -or
        $recipe.request_manifest_ids -isnot [System.Collections.IList] -or
        $recipe.source_manifest_ids -isnot [System.Collections.IList] -or
        $recipe.session_dates -isnot [System.Collections.IList] -or
        $recipe.bar_timestamps_utc -isnot [System.Collections.IList] -or
        $recipe.payload_identities -isnot [System.Collections.IDictionary] -or
        $recipe.events -isnot [System.Collections.IDictionary] -or
        $recipe.quality_decision -isnot [System.Collections.IDictionary] -or
        $recipe.schema_version -cne "mrie.phase3d_synthetic_fixture_recipe.v1" -or
        $recipe.run_id -cne "c3b-synthetic-20260906" -or
        $recipe.snapshot_id -cne "snapshot-c3b-synthetic-20260906" -or
        -not (Test-MrieExactInteger -Value $recipe.raw_record_count) -or
        [int64]$recipe.raw_record_count -ne 15 -or
        -not (Test-MrieExactInteger -Value $recipe.normalized_record_count) -or
        [int64]$recipe.normalized_record_count -ne 92 -or
        $recipe.transport -cne
            "SYNTHETIC_DOCUMENT_ONLY__NO_PROVIDER_CLIENT__NO_REMOTE_URL" -or
        $recipe.manifest_storage -cne "IDENTITY_SHA256_CREATE_ONCE"
    ) {
        throw "$Context recipe lost its exact synthetic-only contract."
    }
    $recipeBytes = Get-CanonicalJsonBytes -Value $recipe
    if (
        $recipeBytes.Length -ne 1604 -or
        (Get-BytesSha256 -Bytes $recipeBytes) -cne
            "C41078FCD634C717400C7390ABC1A94478AFC69672E0AB4161798F0186DDD45C"
    ) {
        throw "$Context recipe does not reproduce its fixed canonical identity."
    }
    Assert-MrieSyntheticFixtureManifest `
        -Manifest $Binding.complete_fixture_manifest `
        -Recipe $recipe `
        -SchemaVersion "mrie.phase3d_complete_fixture_manifest.v1" `
        -ExpectedFileCount 16 `
        -ExpectedDirectoryCount 29 `
        -ExpectedTotalBytes 10563 `
        -ExpectedCanonicalBytes 3014 `
        -ExpectedSha256 "ED6A95D22BA81DAC283EAD31E9F396166A2112CBA074075A9B081531E86721C4" `
        -IncludeQualityBinding $false `
        -Context "$Context complete manifest"
    Assert-MrieSyntheticFixtureManifest `
        -Manifest $Binding.member_manifest `
        -Recipe $recipe `
        -SchemaVersion "mrie.phase3d_synthetic_fixture_member_manifest.v1" `
        -ExpectedFileCount 11 `
        -ExpectedDirectoryCount 22 `
        -ExpectedTotalBytes 9129 `
        -ExpectedCanonicalBytes 2431 `
        -ExpectedSha256 "3001A6E13DB29192359EEA1EBE2D949196075145B3C314766FC14DF85F1809A4" `
        -IncludeQualityBinding $true `
        -Context "$Context member manifest"
}

function Assert-MrieWorkerInventoryShape {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Inventory,

        [Parameter(Mandatory = $true)]
        [bool]$IncludeDirectoryCounts,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $expectedKeys = if ($IncludeDirectoryCounts) {
        @("directory_count", "entry_count", "file_count", "sha256", "total_bytes")
    }
    else {
        @("file_count", "sha256", "total_bytes")
    }
    Assert-MrieExactKeys -Mapping $Inventory -ExpectedKeys $expectedKeys -Context $Context
    foreach ($contract in @(
        [ordered]@{ name = "file_count"; maximum = [int64]20000 },
        [ordered]@{ name = "total_bytes"; maximum = [int64]536870912 }
    )) {
        if (
            -not (Test-MrieExactInteger -Value $Inventory[$contract.name]) -or
            [int64]$Inventory[$contract.name] -lt 0 -or
            [int64]$Inventory[$contract.name] -gt $contract.maximum
        ) {
            throw "$Context field '$($contract.name)' is invalid."
        }
    }
    if ($IncludeDirectoryCounts) {
        foreach ($contract in @(
            [ordered]@{ name = "directory_count"; maximum = [int64]20000 },
            [ordered]@{ name = "entry_count"; maximum = [int64]100000 }
        )) {
            if (
                -not (Test-MrieExactInteger -Value $Inventory[$contract.name]) -or
                [int64]$Inventory[$contract.name] -lt 0 -or
                [int64]$Inventory[$contract.name] -gt $contract.maximum
            ) {
                throw "$Context field '$($contract.name)' is invalid."
            }
        }
    }
    if (
        $Inventory.sha256 -isnot [string] -or
        [string]$Inventory.sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "$Context hash is invalid."
    }
}

function Assert-MrieDependencyImportInventoryArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Document,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Reference,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Projection,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $projectionKeys = @(
        "dependency_site", "dependency_site_added_to_sys_path", "dependency_site_identity",
        "provider_denylist", "resolved_inventory_sha256", "resolved_module_count",
        "resolved_origin_file_count", "resolved_origin_total_bytes", "status",
        "top_level_allowlist"
    )
    Assert-MrieExactKeys `
        -Mapping $Document `
        -ExpectedKeys ($projectionKeys + @("resolved_modules", "schema_version")) `
        -Context $Context
    $expectedAllowlist = @(
        "annotated_types", "dotenv", "numpy", "pyarrow", "pydantic", "pydantic_core",
        "pydantic_settings", "typing_extensions", "typing_inspection", "yaml"
    )
    $expectedDenylist = @("aiohttp", "curl_cffi", "httpx", "requests", "urllib3", "yfinance")
    $expectedDependencySite = [System.IO.Path]::GetFullPath(
        (Join-Path $ProjectRoot ([string]$Plan.dependency_site).Replace("/", "\"))
    )
    if (
        $Document.resolved_modules -isnot [System.Collections.IList] -or
        $Document.top_level_allowlist -isnot [System.Collections.IList] -or
        $Document.provider_denylist -isnot [System.Collections.IList] -or
        $Document.dependency_site_identity -isnot [System.Collections.IDictionary] -or
        $Document.schema_version -cne "mrie.phase3d_dependency_import_inventory.v1" -or
        $Document.status -cne "EXACT_ALLOWLIST_META_PATH_ONLY" -or
        $Document.dependency_site -cne $expectedDependencySite -or
        -not (Test-MrieExactBoolean `
            -Value $Document.dependency_site_added_to_sys_path -Expected $false) -or
        -not (Test-MrieCanonicalEqual `
            -Left @($Document.top_level_allowlist) -Right $expectedAllowlist) -or
        -not (Test-MrieCanonicalEqual `
            -Left @($Document.provider_denylist) -Right $expectedDenylist)
    ) {
        throw "$Context lost its exact reduced dependency contract."
    }
    Assert-MrieExactKeys `
        -Mapping $Document.dependency_site_identity `
        -ExpectedKeys @("device", "inode") `
        -Context "$Context dependency-site identity"
    foreach ($identityKey in @("device", "inode")) {
        if (
            -not (Test-MrieExactInteger -Value $Document.dependency_site_identity[$identityKey]) -or
            [int64]$Document.dependency_site_identity[$identityKey] -lt 0
        ) {
            throw "$Context dependency-site identity is invalid."
        }
    }

    $resolvedModules = @($Document.resolved_modules)
    $resolvedNames = [System.Collections.Generic.List[string]]::new()
    $observedOriginCount = [int64]0
    $observedOriginBytes = [int64]0
    $priorModule = $null
    foreach ($member in $resolvedModules) {
        if ($member -isnot [System.Collections.IDictionary]) {
            throw "$Context contains a non-object module projection."
        }
        Assert-MrieExactKeys `
            -Mapping $member `
            -ExpectedKeys @("module", "origin_files", "package_directories") `
            -Context "$Context module projection"
        $moduleName = [string]$member.module
        $moduleRoot = $moduleName.Split('.')[0]
        if (
            $member.module -isnot [string] -or
            $moduleName -cnotmatch '^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*$' -or
            $moduleRoot -cnotin $expectedAllowlist -or
            $moduleRoot -cin $expectedDenylist -or
            ($null -ne $priorModule -and [string]::CompareOrdinal($priorModule, $moduleName) -ge 0) -or
            $member.origin_files -isnot [System.Collections.IList] -or
            @($member.origin_files).Count -ne 1 -or
            $member.package_directories -isnot [System.Collections.IList]
        ) {
            throw "$Context contains an invalid or unordered module projection."
        }
        $priorModule = $moduleName
        $null = $resolvedNames.Add($moduleName)
        $priorOriginPath = $null
        foreach ($origin in @($member.origin_files)) {
            if ($origin -isnot [System.Collections.IDictionary]) {
                throw "$Context contains a non-object origin identity."
            }
            Assert-MrieExactKeys `
                -Mapping $origin `
                -ExpectedKeys @("bytes", "path", "sha256") `
                -Context "$Context origin identity"
            if (
                $origin.path -isnot [string] -or
                -not (Test-MrieCanonicalRelativePath -Path ([string]$origin.path)) -or
                ($null -ne $priorOriginPath -and
                    [string]::CompareOrdinal($priorOriginPath, [string]$origin.path) -ge 0) -or
                -not (Test-MrieExactInteger -Value $origin.bytes) -or
                [int64]$origin.bytes -lt 0 -or
                [int64]$origin.bytes -gt 536870912 -or
                $origin.sha256 -isnot [string] -or
                [string]$origin.sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "$Context contains an invalid origin identity."
            }
            $priorOriginPath = [string]$origin.path
            $observedOriginCount += 1
            $observedOriginBytes += [int64]$origin.bytes
        }
        $priorDirectoryPath = $null
        foreach ($directory in @($member.package_directories)) {
            if ($directory -isnot [System.Collections.IDictionary]) {
                throw "$Context contains a non-object package-directory identity."
            }
            Assert-MrieExactKeys `
                -Mapping $directory `
                -ExpectedKeys @("device", "inode", "path") `
                -Context "$Context package-directory identity"
            if (
                $directory.path -isnot [string] -or
                -not (Test-MrieCanonicalRelativePath -Path ([string]$directory.path)) -or
                ($null -ne $priorDirectoryPath -and
                    [string]::CompareOrdinal(
                        $priorDirectoryPath,
                        [string]$directory.path
                    ) -ge 0) -or
                -not (Test-MrieExactInteger -Value $directory.device) -or
                [int64]$directory.device -lt 0 -or
                -not (Test-MrieExactInteger -Value $directory.inode) -or
                [int64]$directory.inode -lt 0
            ) {
                throw "$Context contains an invalid package-directory identity."
            }
            $priorDirectoryPath = [string]$directory.path
        }
    }
    if (
        $resolvedModules.Count -lt 1 -or
        -not $resolvedNames.Contains("pydantic") -or
        $observedOriginCount -lt 1 -or
        $observedOriginBytes -lt 1
    ) {
        throw "$Context contains a vacuous dependency import closure."
    }
    $resolvedCanonical = Get-CanonicalJsonBytes -Value $resolvedModules -AsArray
    foreach ($countKey in @(
        "resolved_module_count", "resolved_origin_file_count", "resolved_origin_total_bytes"
    )) {
        if (
            -not (Test-MrieExactInteger -Value $Document[$countKey]) -or
            [int64]$Document[$countKey] -lt 0
        ) {
            throw "$Context aggregate '$countKey' is invalid."
        }
    }
    if (
        [int64]$Document.resolved_module_count -ne $resolvedModules.Count -or
        [int64]$Document.resolved_origin_file_count -ne $observedOriginCount -or
        [int64]$Document.resolved_origin_total_bytes -ne $observedOriginBytes -or
        $Document.resolved_inventory_sha256 -isnot [string] -or
        $Document.resolved_inventory_sha256 -cne (Get-BytesSha256 -Bytes $resolvedCanonical)
    ) {
        throw "$Context module aggregates do not reconcile."
    }

    if ($null -ne $Projection) {
        if ($Projection -isnot [System.Collections.IDictionary]) {
            throw "$Context result projection is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $Projection `
            -ExpectedKeys ($projectionKeys + @("resolved_inventory")) `
            -Context "$Context result projection"
        if ($Projection.resolved_inventory -isnot [System.Collections.IDictionary]) {
            throw "$Context result inventory reference is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $Projection.resolved_inventory `
            -ExpectedKeys @("bytes", "path", "schema_version", "sha256") `
            -Context "$Context result inventory reference"
        if (
            $Projection.resolved_inventory.schema_version -cne
                "mrie.phase3d_dependency_import_inventory.v1" -or
            -not (Test-MrieCanonicalEqual `
                -Left ([ordered]@{
                    bytes = $Projection.resolved_inventory.bytes
                    path = $Projection.resolved_inventory.path
                    sha256 = $Projection.resolved_inventory.sha256
                }) `
                -Right $Reference)
        ) {
            throw "$Context result inventory reference drifted."
        }
        foreach ($key in $projectionKeys) {
            if (-not (Test-MrieCanonicalEqual -Left $Projection[$key] -Right $Document[$key])) {
                throw "$Context result projection field '$key' drifted."
            }
        }
    }
}

function Assert-MrieCandidateCompleteArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Document,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ClaimReference,

        [Parameter(Mandatory = $false)]
        [AllowEmptyString()]
        [string]$ExpectedSnapshotId = "",

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    Assert-MrieExactKeys `
        -Mapping $Document `
        -ExpectedKeys (@(
            "application_capacity", "plan_nonce", "record_count", "reference_inventory_after",
            "reference_inventory_before", "schema_version", "snapshot_id",
            "synthetic_fixture_binding", "synthetic_fixture_member_manifest", "verification",
            "worker_claim_sha256"
        ) + $reducedKeys) `
        -Context $Context
    Assert-MrieReducedAssurance `
        -Mapping $Document `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context $Context
    if (
        $Document.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
        $Document.synthetic_fixture_member_manifest -isnot [System.Collections.IDictionary] -or
        $Document.reference_inventory_before -isnot [System.Collections.IDictionary] -or
        $Document.reference_inventory_after -isnot [System.Collections.IDictionary] -or
        $Document.verification -isnot [System.Collections.IDictionary] -or
        $Document.schema_version -cne "mrie.phase3d_candidate_complete.v1" -or
        $Document.plan_nonce -cne $Plan.nonce -or
        $Document.worker_claim_sha256 -cne $ClaimReference.sha256 -or
        -not (Test-MrieExactInteger -Value $Document.record_count) -or
        [int64]$Document.record_count -ne 92 -or
        $Document.snapshot_id -isnot [string] -or
        [string]$Document.snapshot_id -cnotmatch
            '^[a-z0-9](?:[a-z0-9-]{0,126}[a-z0-9])?$' -or
        (-not [string]::IsNullOrEmpty($ExpectedSnapshotId) -and
            $Document.snapshot_id -cne $ExpectedSnapshotId) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.application_capacity -Right $Plan.application_capacity) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.synthetic_fixture_binding -Right $Plan.synthetic_fixture_binding)
    ) {
        throw "$Context lost its exact worker-plan or candidate binding."
    }
    Assert-MrieSyntheticFixtureBinding `
        -Binding $Document.synthetic_fixture_binding `
        -Context "$Context synthetic fixture binding"
    Assert-MrieSyntheticRuntimeFixtureMemberManifest `
        -Manifest $Document.synthetic_fixture_member_manifest `
        -FrozenManifest $Plan.synthetic_fixture_binding.member_manifest `
        -Context "$Context synthetic fixture member manifest"

    Assert-MrieExactKeys `
        -Mapping $Document.verification `
        -ExpectedKeys @("findings", "partition_count", "record_count", "snapshot_id", "status") `
        -Context "$Context verification"
    if (
        $Document.verification.findings -isnot [System.Collections.IList] -or
        @($Document.verification.findings).Count -ne 0 -or
        $Document.verification.status -cne "SYNTHETIC_SNAPSHOT_VERIFIED" -or
        -not (Test-MrieExactInteger -Value $Document.verification.partition_count) -or
        [int64]$Document.verification.partition_count -ne 1 -or
        -not (Test-MrieExactInteger -Value $Document.verification.record_count) -or
        [int64]$Document.verification.record_count -ne 92 -or
        $Document.verification.snapshot_id -cne $Document.snapshot_id
    ) {
        throw "$Context verification evidence drifted."
    }
    foreach ($inventoryKey in @("reference_inventory_before", "reference_inventory_after")) {
        $referenceInventory = $Document[$inventoryKey]
        Assert-MrieExactKeys `
            -Mapping $referenceInventory `
            -ExpectedKeys @("accepted", "raw") `
            -Context "$Context $inventoryKey"
        foreach ($kind in @("accepted", "raw")) {
            if ($referenceInventory[$kind] -isnot [System.Collections.IDictionary]) {
                throw "$Context $inventoryKey $kind inventory is not an object."
            }
            Assert-MrieWorkerInventoryShape `
                -Inventory $referenceInventory[$kind] `
                -IncludeDirectoryCounts $false `
                -Context "$Context $inventoryKey $kind inventory"
            if (
                $kind -ceq "raw" -and
                (
                    [int64]$referenceInventory[$kind].file_count -ne 11 -or
                    [int64]$referenceInventory[$kind].total_bytes -ne 9129 -or
                    $referenceInventory[$kind].sha256 -cne
                        "59A635E813DF189F184ECDC34D295588E2CBD4BDC0AA645CE4ECC2BA33732088"
                )
            ) {
                throw "$Context $inventoryKey raw inventory drifted from the frozen fixture."
            }
            if (
                $kind -ceq "accepted" -and
                (
                    [int64]$referenceInventory[$kind].file_count -ne 4 -or
                    [int64]$referenceInventory[$kind].total_bytes -lt 1
                )
            ) {
                throw "$Context $inventoryKey accepted inventory is vacuous or incomplete."
            }
        }
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $Document.reference_inventory_before `
        -Right $Document.reference_inventory_after
    )) {
        throw "$Context reference evidence changed during the worker run."
    }
}

function Assert-MrieRetainedFixtureReferenceBinding {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FixtureProjection,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CandidateDocument,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CompleteFixtureManifest,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    if (
        $FixtureProjection.state -cne "PRESENT" -or
        $FixtureProjection.members -isnot [System.Collections.IList] -or
        $FixtureProjection.directories -isnot [System.Collections.IList] -or
        $CompleteFixtureManifest.members -isnot [System.Collections.IList] -or
        $CandidateDocument.reference_inventory_after -isnot [System.Collections.IDictionary] -or
        $CandidateDocument.reference_inventory_after.accepted -isnot
            [System.Collections.IDictionary]
    ) {
        throw "$Context is missing an exact retained fixture or accepted-reference projection."
    }

    $fixtureMembers = @($FixtureProjection.members)
    $fixtureMemberIndex = [ordered]@{}
    foreach ($member in $fixtureMembers) {
        $path = [string]$member.path
        if ($fixtureMemberIndex.Contains($path)) {
            throw "$Context contains a duplicate retained fixture member."
        }
        $fixtureMemberIndex[$path] = $member
    }

    $frozenPaths = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($frozenMember in @($CompleteFixtureManifest.members)) {
        $frozenPath = [string]$frozenMember.path
        $null = $frozenPaths.Add($frozenPath)
        if (
            -not $fixtureMemberIndex.Contains($frozenPath) -or
            -not (Test-MrieCanonicalEqual `
                -Left $fixtureMemberIndex[$frozenPath] `
                -Right ([ordered]@{
                    path = $frozenPath
                    bytes = $frozenMember.bytes
                    sha256 = $frozenMember.sha256
                }))
        ) {
            throw "$Context lost an exact frozen fixture member."
        }
    }
    if ($frozenPaths.Count -ne [int64]$CompleteFixtureManifest.file_count) {
        throw "$Context frozen fixture manifest contains a duplicate path."
    }

    $acceptedRoot = "data/silver/accepted"
    $acceptedSnapshotRoot = $acceptedRoot + "/" + [string]$CandidateDocument.snapshot_id
    $acceptedPrefix = $acceptedSnapshotRoot + "/"
    $outputRoot = "data/silver/reproduced"
    $outputPrefix = $outputRoot + "/"
    $acceptedMembers = [System.Collections.Generic.List[object]]::new()
    [int64]$acceptedBytes = 0
    foreach ($member in $fixtureMembers) {
        $path = [string]$member.path
        if ($path.StartsWith($acceptedRoot + "/", [System.StringComparison]::Ordinal)) {
            if (-not $path.StartsWith($acceptedPrefix, [System.StringComparison]::Ordinal)) {
                throw "$Context contains an accepted-reference member outside its exact snapshot."
            }
            $relative = $path.Substring($acceptedPrefix.Length)
            if ([string]::IsNullOrEmpty($relative)) {
                throw "$Context contains an invalid accepted-reference member path."
            }
            $null = $acceptedMembers.Add([ordered]@{
                path = $relative
                bytes = $member.bytes
                sha256 = $member.sha256
            })
            $acceptedBytes += [int64]$member.bytes
            continue
        }
        if (
            -not $frozenPaths.Contains($path) -and
            -not $path.StartsWith($outputPrefix, [System.StringComparison]::Ordinal)
        ) {
            throw "$Context contains a retained fixture member outside the frozen namespaces."
        }
    }

    $acceptedCanonical = Get-CanonicalJsonBytes `
        -Value ([object[]]$acceptedMembers.ToArray()) `
        -AsArray
    $acceptedInventory = [ordered]@{
        file_count = $acceptedMembers.Count
        total_bytes = $acceptedBytes
        sha256 = Get-BytesSha256 -Bytes $acceptedCanonical
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $acceptedInventory `
        -Right $CandidateDocument.reference_inventory_after.accepted
    )) {
        throw "$Context retained accepted-reference files do not match the worker marker."
    }

    $expectedAcceptedDirectories = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    $null = $expectedAcceptedDirectories.Add($acceptedRoot)
    foreach ($member in $acceptedMembers) {
        $fullPath = $acceptedPrefix + [string]$member.path
        $parts = @($fullPath -split '/')
        for ($partCount = 3; $partCount -lt $parts.Count; $partCount += 1) {
            $directory = [string]::Join("/", $parts[0..($partCount - 1)])
            $null = $expectedAcceptedDirectories.Add($directory)
        }
    }
    $observedAcceptedDirectories = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($directory in @($FixtureProjection.directories)) {
        $path = [string]$directory
        if (
            $path -ceq $acceptedRoot -or
            $path.StartsWith($acceptedRoot + "/", [System.StringComparison]::Ordinal)
        ) {
            $null = $observedAcceptedDirectories.Add($path)
        }
    }
    if ($observedAcceptedDirectories.Count -ne $expectedAcceptedDirectories.Count) {
        throw "$Context retained accepted-reference directory set drifted."
    }
    foreach ($directory in $expectedAcceptedDirectories) {
        if (-not $observedAcceptedDirectories.Contains($directory)) {
            throw "$Context retained accepted-reference directory set is incomplete."
        }
    }

    $allowedFixtureDirectories = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($frozenPath in $frozenPaths) {
        $parts = @($frozenPath -split '/')
        for ($partCount = 1; $partCount -lt $parts.Count; $partCount += 1) {
            $directory = [string]::Join("/", $parts[0..($partCount - 1)])
            $null = $allowedFixtureDirectories.Add($directory)
        }
    }
    $outputParts = @($outputRoot -split '/')
    for ($partCount = 1; $partCount -le $outputParts.Count; $partCount += 1) {
        $directory = [string]::Join("/", $outputParts[0..($partCount - 1)])
        $null = $allowedFixtureDirectories.Add($directory)
    }
    foreach ($directory in $expectedAcceptedDirectories) {
        $null = $allowedFixtureDirectories.Add($directory)
    }
    foreach ($directory in @($FixtureProjection.directories)) {
        $path = [string]$directory
        if (
            -not $allowedFixtureDirectories.Contains($path) -and
            -not $path.StartsWith($outputPrefix, [System.StringComparison]::Ordinal)
        ) {
            throw "$Context contains a retained fixture directory outside the planned namespaces."
        }
    }
}

function Assert-MrieWorkerResultArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Document,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PlanReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ClaimReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CandidateReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CandidateDocument,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$DependencyReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$DependencyDocument,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Terminal,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ExecutionEvidence,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupOutputCapacityInventory,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    $commonKeys = @(
        "application_capacity", "plan_nonce", "plan_sha256", "result_hmac_sha256",
        "schema_version", "status", "worker_claim_sha256"
    ) + $reducedKeys
    $expectedStatus = if ($Scenario -ceq "SUCCESS") {
        "WORKER_OUTPUT_VERIFIED_NONTERMINAL"
    }
    else {
        "FAIL_CLOSED"
    }
    $expectedKeys = if ($Scenario -ceq "SUCCESS") {
        $commonKeys + @(
            "candidate_marker_sha256", "candidate_output_capacity",
            "candidate_output_inventory", "candidate_snapshot_id", "candidate_verified",
            "dependency_import_projection", "offline_runtime_guard", "raw_snapshot_id",
            "record_count", "reference_inventory_unchanged", "stable_equivalence",
            "synthetic_fixture_binding", "synthetic_fixture_member_manifest"
        )
    }
    else {
        $commonKeys + @("reason", "reason_code", "terminal_stage")
    }
    Assert-MrieExactKeys -Mapping $Document -ExpectedKeys $expectedKeys -Context $Context
    Assert-MrieReducedAssurance `
        -Mapping $Document `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context $Context
    if (
        $Document.schema_version -cne "mrie.phase3d_silver_reproduction_worker_result.v3" -or
        $Document.status -cne $expectedStatus -or
        $Document.plan_nonce -cne $Plan.nonce -or
        $Document.plan_sha256 -cne $PlanReference.sha256 -or
        $Document.worker_claim_sha256 -cne $ClaimReference.sha256 -or
        $Document.result_hmac_sha256 -isnot [string] -or
        [string]$Document.result_hmac_sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "$Context lost its exact plan, claim, status, or authentication binding."
    }

    if ($Scenario -cne "SUCCESS") {
        if (
            $Document.reason_code -cne $Terminal.reason_code -or
            $Document.reason -cne $Terminal.reason -or
            $Document.terminal_stage -cne $Terminal.terminal_stage -or
            $Document.reason_code -cne "INJECTED_FAILURE_AFTER_OUTPUT" -or
            $Document.terminal_stage -cne "WORKER_POST_VERIFY" -or
            -not (Test-MrieCanonicalEqual `
                -Left $Document.application_capacity -Right $Plan.application_capacity)
        ) {
            throw "$Context did not preserve the exact injected failure."
        }
        Assert-MrieDependencyImportInventoryArtifact `
            -Document $DependencyDocument `
            -Reference $DependencyReference `
            -Projection $null `
            -Plan $Plan `
            -ProjectRoot $ProjectRoot `
            -Context "$Context dependency import inventory"
        Assert-MrieCandidateCompleteArtifact `
            -Document $CandidateDocument `
            -Plan $Plan `
            -ClaimReference $ClaimReference `
            -Context "$Context candidate-complete artifact"
        return
    }

    if (
        $Document.application_capacity -isnot [System.Collections.IDictionary] -or
        $Document.candidate_output_inventory -isnot [System.Collections.IDictionary] -or
        $Document.candidate_output_capacity -isnot [System.Collections.IDictionary] -or
        $Document.dependency_import_projection -isnot [System.Collections.IDictionary] -or
        $Document.offline_runtime_guard -isnot [System.Collections.IDictionary] -or
        $Document.stable_equivalence -isnot [System.Collections.IDictionary] -or
        $Document.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
        $Document.synthetic_fixture_member_manifest -isnot [System.Collections.IDictionary] -or
        -not (Test-MrieExactBoolean -Value $Document.candidate_verified -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $Document.reference_inventory_unchanged -Expected $true) -or
        -not (Test-MrieExactInteger -Value $Document.record_count) -or
        [int64]$Document.record_count -ne 92 -or
        $Document.raw_snapshot_id -cne $Plan.raw_snapshot_id -or
        $Document.candidate_snapshot_id -isnot [string] -or
        [string]$Document.candidate_snapshot_id -cnotmatch
            '^[a-z0-9](?:[a-z0-9-]{0,126}[a-z0-9])?$' -or
        $Document.candidate_marker_sha256 -isnot [string] -or
        $Document.candidate_marker_sha256 -cne $CandidateReference.sha256
    ) {
        throw "$Context passing result has an invalid exact outcome binding."
    }
    Assert-MrieWorkerInventoryShape `
        -Inventory $Document.candidate_output_inventory `
        -IncludeDirectoryCounts $false `
        -Context "$Context candidate output inventory"
    Assert-MrieWorkerInventoryShape `
        -Inventory $Document.candidate_output_capacity `
        -IncludeDirectoryCounts $true `
        -Context "$Context candidate capacity inventory"
    if (
        [int64]$Document.candidate_output_inventory.file_count -lt 1 -or
        [int64]$Document.candidate_output_capacity.file_count -ne
            [int64]$Document.candidate_output_inventory.file_count -or
        [int64]$Document.candidate_output_capacity.total_bytes -ne
            [int64]$Document.candidate_output_inventory.total_bytes -or
        [int64]$Document.candidate_output_capacity.entry_count -ne (
            [int64]$Document.candidate_output_capacity.file_count +
            [int64]$Document.candidate_output_capacity.directory_count
        )
    ) {
        throw "$Context candidate inventories do not reconcile."
    }
    Assert-MrieExactKeys `
        -Mapping $Document.application_capacity `
        -ExpectedKeys @(
            "atomic_filesystem_capacity_enforcement", "configured_budgets", "enforcement",
            "observed_final_inventory"
        ) `
        -Context "$Context application capacity"
    if ($Document.application_capacity.observed_final_inventory -isnot [System.Collections.IDictionary]) {
        throw "$Context observed capacity inventory is not an object."
    }
    Assert-MrieExactKeys `
        -Mapping $Document.application_capacity.observed_final_inventory `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "$Context observed capacity inventory"
    $baseCapacity = [ordered]@{
        configured_budgets = $Document.application_capacity.configured_budgets
        enforcement = $Document.application_capacity.enforcement
        atomic_filesystem_capacity_enforcement = (
            $Document.application_capacity.atomic_filesystem_capacity_enforcement
        )
    }
    $expectedObservedCapacity = [ordered]@{
        file_count = $Document.candidate_output_capacity.file_count
        directory_count = $Document.candidate_output_capacity.directory_count
        total_bytes = $Document.candidate_output_capacity.total_bytes
    }
    if (
        -not (Test-MrieCanonicalEqual -Left $baseCapacity -Right $Plan.application_capacity) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.application_capacity.observed_final_inventory `
            -Right $expectedObservedCapacity) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.candidate_output_inventory `
            -Right $ExecutionEvidence.candidate_output_inventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.candidate_output_capacity `
            -Right $CleanupOutputCapacityInventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.offline_runtime_guard `
            -Right $ExecutionEvidence.offline_runtime_guard) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.stable_equivalence `
            -Right $ExecutionEvidence.stable_equivalence) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.synthetic_fixture_binding `
            -Right $ExecutionEvidence.synthetic_fixture_binding) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.synthetic_fixture_binding `
            -Right $Plan.synthetic_fixture_binding) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.synthetic_fixture_member_manifest `
            -Right $ExecutionEvidence.synthetic_fixture_member_manifest)
    ) {
        throw "$Context passing result drifted from expanded coordinator evidence."
    }
    Assert-MrieSyntheticFixtureBinding `
        -Binding $Document.synthetic_fixture_binding `
        -Context "$Context synthetic fixture binding"
    Assert-MrieSyntheticRuntimeFixtureMemberManifest `
        -Manifest $Document.synthetic_fixture_member_manifest `
        -FrozenManifest $Plan.synthetic_fixture_binding.member_manifest `
        -Context "$Context synthetic fixture member manifest"
    Assert-MrieDependencyImportInventoryArtifact `
        -Document $DependencyDocument `
        -Reference $DependencyReference `
        -Projection $Document.dependency_import_projection `
        -Plan $Plan `
        -ProjectRoot $ProjectRoot `
        -Context "$Context dependency import inventory"
    Assert-MrieCandidateCompleteArtifact `
        -Document $CandidateDocument `
        -Plan $Plan `
        -ClaimReference $ClaimReference `
        -ExpectedSnapshotId ([string]$Document.candidate_snapshot_id) `
        -Context "$Context candidate-complete artifact"
    if (-not (Test-MrieCanonicalEqual `
        -Left $CandidateDocument.synthetic_fixture_member_manifest `
        -Right $Document.synthetic_fixture_member_manifest
    )) {
        throw "$Context candidate marker lost its exact runtime fixture manifest."
    }
}

function Read-MrieCleanupSnapshotArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupSnapshotDocument,

        [Parameter(Mandatory = $true)]
        [string]$RelativePath,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedClassification,

        [Parameter(Mandatory = $true)]
        [int64]$MaximumBytes,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $rows = @(
        @($CleanupSnapshotDocument.reserved_objects) | Where-Object {
            $_ -is [System.Collections.IDictionary] -and $_.path -ceq $RelativePath
        }
    )
    if (
        $rows.Count -ne 1 -or
        $rows[0].state -cne "PRESENT" -or
        $rows[0].type -cne "FILE" -or
        $rows[0].classification -cne $ExpectedClassification -or
        $rows[0].publication -cne "CREATE_ONCE" -or
        -not (Test-MrieExactInteger -Value $rows[0].maximum_bytes) -or
        [int64]$rows[0].maximum_bytes -ne $MaximumBytes
    ) {
        throw "$Context is not an exact present cleanup-census artifact."
    }
    $reference = [ordered]@{
        bytes = $rows[0].bytes
        path = $rows[0].path
        sha256 = $rows[0].sha256
    }
    $read = Read-MrieCanonicalJsonReference `
        -Reference $reference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes $MaximumBytes `
        -Context $Context
    Assert-MrieCleanupSnapshotReference `
        -Reference $reference `
        -CleanupSnapshotDocument $CleanupSnapshotDocument `
        -ExpectedClassification $ExpectedClassification `
        -Context $Context
    return [ordered]@{
        document = $read.document
        reference = $reference
    }
}

function Assert-MrieWorkerStartArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Document,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PlanReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ClaimReference,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    Assert-MrieExactKeys `
        -Mapping $Document `
        -ExpectedKeys (@(
            "application_capacity", "launch_secret_sha256", "mode", "monotonic_deadline",
            "nonce", "parent_pid", "plan_sha256", "reproduction_id", "schema_version",
            "synthetic_fixture_binding", "worker_claim_sha256"
        ) + $reducedKeys) `
        -Context $Context
    Assert-MrieReducedAssurance `
        -Mapping $Document `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context $Context
    if (
        $Document.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
        $Document.schema_version -cne "mrie.phase3d_worker_start.v1" -or
        $Document.plan_sha256 -cne $PlanReference.sha256 -or
        $Document.nonce -cne $Plan.nonce -or
        $Document.mode -cne $Plan.mode -or
        $Document.mode -cne "REHEARSAL" -or
        $Document.reproduction_id -cne $Plan.reproduction_id -or
        $Document.launch_secret_sha256 -cne $Plan.launch_secret_sha256 -or
        $Document.worker_claim_sha256 -cne $ClaimReference.sha256 -or
        -not (Test-MrieExactInteger -Value $Document.parent_pid) -or
        [int64]$Document.parent_pid -ne [int64]$Plan.parent_pid -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.monotonic_deadline -Right $Plan.monotonic_deadline) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.application_capacity -Right $Plan.application_capacity) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.synthetic_fixture_binding -Right $Plan.synthetic_fixture_binding)
    ) {
        throw "$Context lost its exact one-use worker-plan and claim binding."
    }
    Assert-MrieApplicationCapacityPolicy `
        -Policy $Document.application_capacity `
        -Context "$Context application capacity"
    Assert-MrieSyntheticFixtureBinding `
        -Binding $Document.synthetic_fixture_binding `
        -Context "$Context synthetic fixture binding"
}

function Assert-MrieTrustedSyntheticRuntimeGateSummary {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Gate,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ReducedWorkerProjection,

        [Parameter(Mandatory = $true)]
        [string]$InstalledSiteSha256,

        [Parameter(Mandatory = $true)]
        [string]$DependencySite,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys -Mapping $Gate -ExpectedKeys @(
        "status", "final_decision", "ordered_stages", "same_command_sha256",
        "selector_inventory", "assurance_profile", "identity_assurance",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection", "filesystem_containment",
        "filesystem_access_evidence", "atomic_filesystem_capacity_enforcement",
        "outside_root_filesystem_effects", "network_egress_protection", "native_egress",
        "clean_environment_proof", "hermeticity", "accepted_data_access",
        "process_tree_containment"
    ) -Context $Context
    Assert-MrieReducedAssurance `
        -Mapping $Gate `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context $Context
    if (
        $Gate.status -cne "TWO_STAGE_GATE_VERIFIED_NONTERMINAL" -or
        $Gate.final_decision -cne "NOT_PRODUCED_BY_GATE" -or
        [string]$Gate.same_command_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $Gate.selector_inventory -isnot [System.Collections.IDictionary]
    ) {
        throw "$Context is not the exact nonterminal two-stage gate summary."
    }
    Assert-MrieExactKeys -Mapping $Gate.selector_inventory -ExpectedKeys @(
        "count", "ordered_values", "sha256"
    ) -Context "$Context selector inventory"
    $selectorValues = @($Gate.selector_inventory.ordered_values)
    $selectorDigest = Get-BytesSha256 -Bytes (
        Get-CanonicalJsonBytes -Value $selectorValues -AsArray
    )
    if (
        -not (Test-MrieExactInteger -Value $Gate.selector_inventory.count) -or
        [int64]$Gate.selector_inventory.count -ne 2 -or
        $selectorValues.Count -ne 2 -or
        [string]$selectorValues[0] -cne (
            "tests/test_ir_s1_synthetic_gate.py::" +
            "test_ir_s1_gate_is_explicit_offline_and_mutually_exclusive"
        ) -or
        [string]$selectorValues[1] -cne (
            "tests/test_ir_s1_synthetic_gate.py::" +
            "test_ir_s1_gate_contains_no_real_boundary_or_network_command"
        ) -or
        [string]$Gate.selector_inventory.sha256 -cne $selectorDigest
    ) {
        throw "$Context lost its exact switch-only selector inventory."
    }
    $stages = @($Gate.ordered_stages)
    if ($stages.Count -ne 2) {
        throw "$Context does not contain exactly two ordered stages."
    }
    $expectedStages = @("DISPOSABLE_SOURCE", "ACTIVATED_RUNTIME")
    $expectedStems = @("disposable-source", "activated-runtime")
    $expectedCommandOrdinals = @(9, 11)
    $runRoot = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        $RunRelativePath.Replace("/", "\")
    ))
    $runtimeGateDirectory = Join-Path $runRoot "scratch-environment\runtime-gate"
    $expectedTargetPaths = @(
        (Join-Path $runRoot "scratch-environment\source\src"),
        (Join-Path $runRoot "scratch-environment\worker-site")
    )
    $expectedDependencySite = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        $DependencySite.Replace("/", "\")
    ))
    $workerMembers = @($ReducedWorkerProjection.members)
    $expectedTargetBytes = [int64]0
    foreach ($workerMember in $workerMembers) {
        if (
            $workerMember -isnot [System.Collections.IDictionary] -or
            -not (Test-MrieExactInteger -Value $workerMember.bytes) -or
            [int64]$workerMember.bytes -lt 1
        ) {
            throw "$Context reduced worker projection cannot bind the two stage targets."
        }
        $expectedTargetBytes += [int64]$workerMember.bytes
    }
    if (
        $workerMembers.Count -ne 19 -or
        $InstalledSiteSha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$ReducedWorkerProjection.inventory_sha256 -cne $InstalledSiteSha256
    ) {
        throw "$Context reduced worker projection lost its exact stage-target identity."
    }
    $expectedModulePaths = @(
        "mrie/__init__.py",
        "mrie/errors.py",
        "mrie/paths.py",
        "mrie/silver/__init__.py",
        "mrie/silver/manifests.py",
        "mrie/silver/normalize.py",
        "mrie/silver/publish.py",
        "mrie/silver/quality.py",
        "mrie/silver/reader.py",
        "mrie/sources/__init__.py",
        "mrie/sources/attempt_ledger.py",
        "mrie/sources/calendar.py",
        "mrie/sources/manifests.py",
        "mrie/sources/models.py",
        "mrie/sources/retry.py",
        "mrie/sources/storage.py",
        "mrie/sources/universe.py",
        "mrie/sources/verification.py",
        "mrie/sources/yahoo_chart.py"
    )
    $expectedModuleRows = [System.Collections.Generic.List[object]]::new()
    foreach ($modulePath in $expectedModulePaths) {
        if ($modulePath.EndsWith("/__init__.py", [StringComparison]::Ordinal)) {
            $moduleName = $modulePath.Substring(
                0, $modulePath.Length - "/__init__.py".Length
            ).Replace("/", ".")
            $originKind = "PACKAGE_INIT"
        }
        else {
            $moduleName = $modulePath.Substring(
                0, $modulePath.Length - ".py".Length
            ).Replace("/", ".")
            $originKind = "SOURCE_MODULE"
        }
        $null = $expectedModuleRows.Add([ordered]@{
            module = $moduleName
            path = $modulePath
            origin_kind = $originKind
        })
    }
    $expectedModuleRowArray = [object[]]$expectedModuleRows.ToArray()
    $expectedModuleInventorySha256 = Get-BytesSha256 -Bytes (
        Get-CanonicalJsonBytes -Value $expectedModuleRowArray -AsArray
    )
    for ($index = 0; $index -lt 2; $index += 1) {
        $stage = $stages[$index]
        if ($stage -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) is not an exact mapping."
        }
        Assert-MrieExactKeys -Mapping $stage -ExpectedKeys @(
            "schema_version", "status", "stage", "ordinal", "plan", "claim",
            "canonical_cwd", "stage_probe_binding", "bytecode_cache_contract",
            "claim_consumption_contract", "command_sha256", "command_evidence_ordinal",
            "identity_bindings", "result", "job_membership", "process_tree_status",
            "capture_status", "assurance_profile", "identity_assurance",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "filesystem_containment",
            "filesystem_access_evidence", "atomic_filesystem_capacity_enforcement",
            "outside_root_filesystem_effects", "network_egress_protection", "native_egress",
            "clean_environment_proof", "hermeticity", "accepted_data_access",
            "process_tree_containment"
        ) -Context "$Context stage $($index + 1)"
        Assert-MrieReducedAssurance `
            -Mapping $stage `
            -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
            -Context "$Context stage $($index + 1)"
        if (
            $stage.schema_version -cne "mrie.phase3d_trusted_synthetic_gate_result.v3" -or
            $stage.status -cne "GATE_VERIFIED_NONTERMINAL" -or
            $stage.stage -cne $expectedStages[$index] -or
            -not (Test-MrieExactInteger -Value $stage.ordinal) -or
            [int64]$stage.ordinal -ne ($index + 1) -or
            $stage.command_sha256 -cne $Gate.same_command_sha256 -or
            -not (Test-MrieExactInteger -Value $stage.command_evidence_ordinal) -or
            [int64]$stage.command_evidence_ordinal -ne $expectedCommandOrdinals[$index] -or
            $stage.job_membership -cne "CONFIRMED" -or
            $stage.process_tree_status -cne "EMPTY" -or
            $stage.capture_status -cne "COMPLETE"
        ) {
            throw "$Context stage $($index + 1) lost its exact nonterminal binding."
        }
        foreach ($referenceName in @("plan", "claim")) {
            $reference = $stage[$referenceName]
            if ($reference -isnot [System.Collections.IDictionary]) {
                throw "$Context stage $($index + 1) $referenceName is not a mapping."
            }
            Assert-MrieExactKeys -Mapping $reference -ExpectedKeys @(
                "path", "bytes", "sha256"
            ) -Context "$Context stage $($index + 1) $referenceName"
            $expectedPath = $RunRelativePath + "/scratch-environment/runtime-gate/" +
                $expectedStems[$index] + "-" + $referenceName + ".json"
            if (
                $reference.path -cne $expectedPath -or
                -not (Test-MrieExactInteger -Value $reference.bytes) -or
                [int64]$reference.bytes -le 0 -or
                [int64]$reference.bytes -gt 32768 -or
                [string]$reference.sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "$Context stage $($index + 1) $referenceName reference drifted."
            }
        }
        $canonicalCwd = $stage.canonical_cwd
        if ($canonicalCwd -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) canonical working directory is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $canonicalCwd -ExpectedKeys @(
            "path", "device", "inode"
        ) -Context "$Context stage $($index + 1) canonical working directory"
        if (
            [string]$canonicalCwd.path -cne $ProjectRoot -or
            -not (Test-MrieExactInteger -Value $canonicalCwd.device) -or
            -not (Test-MrieExactInteger -Value $canonicalCwd.inode) -or
            [int64]$canonicalCwd.device -lt 0 -or
            [int64]$canonicalCwd.inode -lt 0
        ) {
            throw "$Context stage $($index + 1) canonical working-directory identity drifted."
        }

        $stageProbeBinding = $stage.stage_probe_binding
        if ($stageProbeBinding -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) probe binding is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $stageProbeBinding -ExpectedKeys @(
            "kind", "target_root", "target_identity", "target_inventory",
            "working_directory", "dependency_site", "module_inventory",
            "origin_policy_sha256", "bootstrap_identity"
        ) -Context "$Context stage $($index + 1) probe binding"
        if (
            [string]$stageProbeBinding.kind -cne $expectedStages[$index] -or
            [string]$stageProbeBinding.target_root -cne $expectedTargetPaths[$index] -or
            [string]$stageProbeBinding.origin_policy_sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "$Context stage $($index + 1) probe target or policy identity drifted."
        }
        foreach ($pathIdentityName in @("target_identity", "working_directory")) {
            $pathIdentity = $stageProbeBinding[$pathIdentityName]
            if ($pathIdentity -isnot [System.Collections.IDictionary]) {
                throw "$Context stage $($index + 1) $pathIdentityName is not a mapping."
            }
            Assert-MrieExactKeys -Mapping $pathIdentity -ExpectedKeys @(
                "path", "device", "inode"
            ) -Context "$Context stage $($index + 1) $pathIdentityName"
            if (
                [string]$pathIdentity.path -cne $expectedTargetPaths[$index] -or
                -not (Test-MrieExactInteger -Value $pathIdentity.device) -or
                -not (Test-MrieExactInteger -Value $pathIdentity.inode) -or
                [int64]$pathIdentity.device -lt 0 -or
                [int64]$pathIdentity.inode -lt 0
            ) {
                throw "$Context stage $($index + 1) $pathIdentityName drifted."
            }
        }
        if (-not (Test-MrieCanonicalEqual `
            -Left $stageProbeBinding.target_identity `
            -Right $stageProbeBinding.working_directory
        )) {
            throw "$Context stage $($index + 1) probe did not execute from its target root."
        }
        $dependencySiteIdentity = $stageProbeBinding.dependency_site
        if ($dependencySiteIdentity -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) dependency-site identity is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $dependencySiteIdentity -ExpectedKeys @(
            "path", "device", "inode"
        ) -Context "$Context stage $($index + 1) dependency-site identity"
        if (
            [string]$dependencySiteIdentity.path -cne $expectedDependencySite -or
            -not (Test-MrieExactInteger -Value $dependencySiteIdentity.device) -or
            -not (Test-MrieExactInteger -Value $dependencySiteIdentity.inode) -or
            [int64]$dependencySiteIdentity.device -lt 0 -or
            [int64]$dependencySiteIdentity.inode -lt 0
        ) {
            throw "$Context stage $($index + 1) dependency-site identity drifted."
        }
        $targetInventory = $stageProbeBinding.target_inventory
        if ($targetInventory -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) target inventory is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $targetInventory -ExpectedKeys @(
            "file_count", "total_bytes", "sha256"
        ) -Context "$Context stage $($index + 1) target inventory"
        if (
            -not (Test-MrieExactInteger -Value $targetInventory.file_count) -or
            [int64]$targetInventory.file_count -ne $workerMembers.Count -or
            -not (Test-MrieExactInteger -Value $targetInventory.total_bytes) -or
            [int64]$targetInventory.total_bytes -ne $expectedTargetBytes -or
            [string]$targetInventory.sha256 -cne $InstalledSiteSha256
        ) {
            throw "$Context stage $($index + 1) target inventory drifted."
        }
        $moduleInventory = $stageProbeBinding.module_inventory
        if ($moduleInventory -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) module inventory is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $moduleInventory -ExpectedKeys @(
            "count", "ordered_values", "sha256"
        ) -Context "$Context stage $($index + 1) module inventory"
        $moduleRows = @($moduleInventory.ordered_values)
        if (
            -not (Test-MrieExactInteger -Value $moduleInventory.count) -or
            [int64]$moduleInventory.count -ne $expectedModuleRowArray.Count -or
            $moduleRows.Count -ne $expectedModuleRowArray.Count -or
            [string]$moduleInventory.sha256 -cne $expectedModuleInventorySha256
        ) {
            throw "$Context stage $($index + 1) module inventory header drifted."
        }
        for ($moduleIndex = 0; $moduleIndex -lt $moduleRows.Count; $moduleIndex += 1) {
            $moduleRow = $moduleRows[$moduleIndex]
            if ($moduleRow -isnot [System.Collections.IDictionary]) {
                throw "$Context stage $($index + 1) module row is not a mapping."
            }
            Assert-MrieExactKeys -Mapping $moduleRow -ExpectedKeys @(
                "module", "path", "origin_kind"
            ) -Context "$Context stage $($index + 1) module row $($moduleIndex + 1)"
            if (-not (Test-MrieCanonicalEqual `
                -Left $moduleRow `
                -Right $expectedModuleRowArray[$moduleIndex]
            )) {
                throw "$Context stage $($index + 1) module row $($moduleIndex + 1) drifted."
            }
        }
        if ((Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $moduleRows -AsArray
        )) -cne $expectedModuleInventorySha256) {
            throw "$Context stage $($index + 1) module inventory digest did not reconcile."
        }
        $bootstrapIdentity = $stageProbeBinding.bootstrap_identity
        if ($bootstrapIdentity -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) probe bootstrap identity is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $bootstrapIdentity -ExpectedKeys @(
            "bytes", "sha256"
        ) -Context "$Context stage $($index + 1) probe bootstrap identity"
        if (
            -not (Test-MrieExactInteger -Value $bootstrapIdentity.bytes) -or
            [int64]$bootstrapIdentity.bytes -lt 1 -or
            [int64]$bootstrapIdentity.bytes -gt 32768 -or
            [string]$bootstrapIdentity.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "$Context stage $($index + 1) probe bootstrap identity drifted."
        }

        $bytecodeCacheContract = $stage.bytecode_cache_contract
        if ($bytecodeCacheContract -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) bytecode-cache contract is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $bytecodeCacheContract -ExpectedKeys @(
            "path", "device", "inode", "initial_entry_count",
            "required_final_entry_count", "policy"
        ) -Context "$Context stage $($index + 1) bytecode-cache contract"
        $expectedBytecodeCachePath = Join-Path $runtimeGateDirectory (
            $expectedStems[$index] + "-bytecode-cache"
        )
        if (
            [string]$bytecodeCacheContract.path -cne $expectedBytecodeCachePath -or
            -not (Test-MrieExactInteger -Value $bytecodeCacheContract.device) -or
            -not (Test-MrieExactInteger -Value $bytecodeCacheContract.inode) -or
            [int64]$bytecodeCacheContract.device -lt 0 -or
            [int64]$bytecodeCacheContract.inode -lt 0 -or
            -not (Test-MrieExactInteger -Value $bytecodeCacheContract.initial_entry_count) -or
            [int64]$bytecodeCacheContract.initial_entry_count -ne 0 -or
            -not (Test-MrieExactInteger `
                -Value $bytecodeCacheContract.required_final_entry_count) -or
            [int64]$bytecodeCacheContract.required_final_entry_count -ne 0 -or
            [string]$bytecodeCacheContract.policy -cne
                "FRESH_EMPTY_ISOLATED_AND_REMAINS_EMPTY"
        ) {
            throw "$Context stage $($index + 1) bytecode-cache contract drifted."
        }

        $claimConsumptionContract = $stage.claim_consumption_contract
        if ($claimConsumptionContract -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) claim-consumption contract is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $claimConsumptionContract -ExpectedKeys @(
            "path", "schema_version", "status", "creation", "flush", "collision"
        ) -Context "$Context stage $($index + 1) claim-consumption contract"
        $expectedConsumptionPath = Join-Path $runtimeGateDirectory (
            $expectedStems[$index] + "-claim-consumption.json"
        )
        if (
            [string]$claimConsumptionContract.path -cne $expectedConsumptionPath -or
            [string]$claimConsumptionContract.schema_version -cne
                "mrie.phase3d_trusted_synthetic_gate_claim_consumption.v1" -or
            [string]$claimConsumptionContract.status -cne
                "CLAIM_CONSUMPTION_REQUIRED_NONTERMINAL" -or
            [string]$claimConsumptionContract.creation -cne
                "CREATE_NEW_BEFORE_ANY_PYTHON_CHILD" -or
            [string]$claimConsumptionContract.flush -cne
                "FLUSH_TO_DISK_BEFORE_ANY_PYTHON_CHILD" -or
            [string]$claimConsumptionContract.collision -cne
                "REFUSE_BEFORE_ANY_PYTHON_CHILD"
        ) {
            throw "$Context stage $($index + 1) claim-consumption contract drifted."
        }
        $identityBindings = $stage.identity_bindings
        if ($identityBindings -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) identity bindings are not a mapping."
        }
        $identityNames = @(
            "powershell7_identity", "gate_identity", "doctor_identity", "test_identity",
            "runtime_identity", "dependency_identity", "source_identity", "git_identity"
        )
        Assert-MrieExactKeys -Mapping $identityBindings -ExpectedKeys $identityNames `
            -Context "$Context stage $($index + 1) identity bindings"
        $identityProvenance = [ordered]@{
            powershell7_identity = "PROJECT_STANDARD_POWERSHELL7_IDENTITY"
            gate_identity = "TRUSTED_SYNTHETIC_GATE_SCRIPT_IDENTITY"
            doctor_identity = "TRUSTED_SYNTHETIC_GATE_DOCTOR_IDENTITY"
            test_identity = "TRUSTED_SYNTHETIC_GATE_TEST_IDENTITY"
            runtime_identity = "TRUSTED_SYNTHETIC_GATE_RUNTIME_IDENTITY"
            dependency_identity = "TRUSTED_SYNTHETIC_GATE_DEPENDENCY_TREE_IDENTITY"
            source_identity = "TRUSTED_SYNTHETIC_GATE_SOURCE_TREE_IDENTITY"
            git_identity = "TRUSTED_SYNTHETIC_GATE_GIT_IDENTITY"
        }
        $expectedIdentityPaths = [ordered]@{
            gate_identity = (Join-Path $ProjectRoot "scripts\check.ps1")
            doctor_identity = (Join-Path $ProjectRoot "src\mrie\doctor.py")
            test_identity = (Join-Path $ProjectRoot "tests\test_ir_s1_synthetic_gate.py")
            runtime_identity = (Join-Path $ProjectRoot ".venv\Scripts\python.exe")
            dependency_identity = (Join-Path $ProjectRoot ".venv")
            source_identity = (Join-Path $ProjectRoot "src")
            git_identity = "C:\Program Files\Git\cmd\git.exe"
        }
        foreach ($identityName in $identityNames) {
            $identity = $identityBindings[$identityName]
            if ($identity -isnot [System.Collections.IDictionary]) {
                throw "$Context stage $($index + 1) $identityName is not a mapping."
            }
            Assert-MrieExactKeys -Mapping $identity -ExpectedKeys @(
                "path", "bytes", "sha256", "provenance"
            ) -Context "$Context stage $($index + 1) $identityName"
            if (
                -not [IO.Path]::IsPathFullyQualified([string]$identity.path) -or
                -not (Test-MrieExactInteger -Value $identity.bytes) -or
                [int64]$identity.bytes -le 0 -or
                [string]$identity.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
                $identity.provenance -cne $identityProvenance[$identityName]
            ) {
                throw "$Context stage $($index + 1) $identityName is invalid."
            }
            if (
                $identityName -ceq "powershell7_identity" -and
                [IO.Path]::GetFileName([string]$identity.path) -cne "pwsh.exe"
            ) {
                throw "$Context stage $($index + 1) PowerShell identity is not exact pwsh.exe."
            }
            if (
                $identityName -cne "powershell7_identity" -and
                [string]$identity.path -cne [string]$expectedIdentityPaths[$identityName]
            ) {
                throw "$Context stage $($index + 1) $identityName path drifted."
            }
        }
        if (
            [int64]$identityBindings.dependency_identity.bytes -ne 406412876 -or
            $identityBindings.dependency_identity.sha256 -cne
                "3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0"
        ) {
            throw "$Context stage $($index + 1) lost the accepted whole-runtime identity."
        }
        $result = $stage.result
        if ($result -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) result is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $result -ExpectedKeys @(
            "schema_version", "status", "stage", "plan_sha256", "claim_sha256",
            "command_sha256", "doctor_status", "test_status",
            "runtime_identity_sha256", "dependency_identity_sha256",
            "source_identity_sha256", "git_identity_sha256", "stage_probe_status",
            "stage_probe_binding_sha256", "stage_runtime_tree_sha256",
            "stage_probe_result_sha256", "claim_consumption", "network_status",
            "protected_reference_status", "assurance_profile", "identity_assurance",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "filesystem_containment",
            "filesystem_access_evidence", "atomic_filesystem_capacity_enforcement",
            "outside_root_filesystem_effects", "network_egress_protection", "native_egress",
            "clean_environment_proof", "hermeticity", "accepted_data_access",
            "process_tree_containment"
        ) -Context "$Context stage $($index + 1) result"
        Assert-MrieReducedAssurance `
            -Mapping $result `
            -ProcessTreeContainment "UNPROVABLE" `
            -Context "$Context stage $($index + 1) result"
        $claimConsumptionReference = $result.claim_consumption
        if ($claimConsumptionReference -isnot [System.Collections.IDictionary]) {
            throw "$Context stage $($index + 1) claim-consumption reference is not a mapping."
        }
        Assert-MrieExactKeys -Mapping $claimConsumptionReference -ExpectedKeys @(
            "path", "bytes", "sha256"
        ) -Context "$Context stage $($index + 1) claim-consumption reference"
        $orderedModuleRows = [System.Collections.Generic.List[object]]::new()
        foreach ($moduleRow in $moduleRows) {
            $null = $orderedModuleRows.Add([ordered]@{
                module = [string]$moduleRow.module
                path = [string]$moduleRow.path
                origin_kind = [string]$moduleRow.origin_kind
            })
        }
        $orderedStageProbeBinding = [ordered]@{
            kind = [string]$stageProbeBinding.kind
            target_root = [string]$stageProbeBinding.target_root
            target_identity = [ordered]@{
                path = [string]$stageProbeBinding.target_identity.path
                device = [int64]$stageProbeBinding.target_identity.device
                inode = [int64]$stageProbeBinding.target_identity.inode
            }
            target_inventory = [ordered]@{
                file_count = [int64]$stageProbeBinding.target_inventory.file_count
                total_bytes = [int64]$stageProbeBinding.target_inventory.total_bytes
                sha256 = [string]$stageProbeBinding.target_inventory.sha256
            }
            working_directory = [ordered]@{
                path = [string]$stageProbeBinding.working_directory.path
                device = [int64]$stageProbeBinding.working_directory.device
                inode = [int64]$stageProbeBinding.working_directory.inode
            }
            dependency_site = [ordered]@{
                path = [string]$stageProbeBinding.dependency_site.path
                device = [int64]$stageProbeBinding.dependency_site.device
                inode = [int64]$stageProbeBinding.dependency_site.inode
            }
            module_inventory = [ordered]@{
                count = [int64]$stageProbeBinding.module_inventory.count
                ordered_values = [object[]]$orderedModuleRows.ToArray()
                sha256 = [string]$stageProbeBinding.module_inventory.sha256
            }
            origin_policy_sha256 = [string]$stageProbeBinding.origin_policy_sha256
            bootstrap_identity = [ordered]@{
                bytes = [int64]$stageProbeBinding.bootstrap_identity.bytes
                sha256 = [string]$stageProbeBinding.bootstrap_identity.sha256
            }
        }
        $stageProbeBindingJson = ConvertTo-Json `
            -InputObject $orderedStageProbeBinding `
            -Compress `
            -Depth 10
        $stageProbeBindingSha256 = Get-BytesSha256 -Bytes (
            [Text.UTF8Encoding]::new($false).GetBytes($stageProbeBindingJson)
        )
        if (
            $result.schema_version -cne "mrie.phase3d_trusted_synthetic_gate_result.v3" -or
            $result.status -cne "GATE_VERIFIED_NONTERMINAL" -or
            $result.stage -cne $expectedStages[$index] -or
            $result.plan_sha256 -cne $stage.plan.sha256 -or
            $result.claim_sha256 -cne $stage.claim.sha256 -or
            $result.command_sha256 -cne $Gate.same_command_sha256 -or
            $result.doctor_status -cne "VERIFIED_NONTERMINAL" -or
            $result.test_status -cne "VERIFIED_NONTERMINAL" -or
            $result.runtime_identity_sha256 -cne $identityBindings.runtime_identity.sha256 -or
            $result.dependency_identity_sha256 -cne
                $identityBindings.dependency_identity.sha256 -or
            $result.source_identity_sha256 -cne $identityBindings.source_identity.sha256 -or
            $result.git_identity_sha256 -cne $identityBindings.git_identity.sha256 -or
            $result.stage_probe_status -cne "VERIFIED_NONTERMINAL" -or
            $result.stage_probe_binding_sha256 -cne $stageProbeBindingSha256 -or
            $result.stage_runtime_tree_sha256 -cne $InstalledSiteSha256 -or
            [string]$result.stage_probe_result_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$claimConsumptionReference.path -cne $expectedConsumptionPath -or
            -not (Test-MrieExactInteger -Value $claimConsumptionReference.bytes) -or
            [int64]$claimConsumptionReference.bytes -lt 1 -or
            [int64]$claimConsumptionReference.bytes -gt 32768 -or
            [string]$claimConsumptionReference.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$result.runtime_identity_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$result.dependency_identity_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$result.source_identity_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$result.git_identity_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            $result.network_status -cne "PROHIBITED_AND_UNOBSERVED" -or
            $result.protected_reference_status -cne "REFUSED_BEFORE_PROCESS_CREATE"
        ) {
            throw "$Context stage $($index + 1) result is not the exact verified nonterminal result."
        }
    }
    if (
        -not (Test-MrieCanonicalEqual `
            -Left $stages[0].identity_bindings `
            -Right $stages[1].identity_bindings) -or
        -not (Test-MrieCanonicalEqual `
            -Left $stages[0].canonical_cwd `
            -Right $stages[1].canonical_cwd) -or
        -not (Test-MrieCanonicalEqual `
            -Left $stages[0].stage_probe_binding.dependency_site `
            -Right $stages[1].stage_probe_binding.dependency_site) -or
        -not (Test-MrieCanonicalEqual `
            -Left $stages[0].stage_probe_binding.module_inventory `
            -Right $stages[1].stage_probe_binding.module_inventory) -or
        $stages[0].stage_probe_binding.origin_policy_sha256 -cne
            $stages[1].stage_probe_binding.origin_policy_sha256 -or
        -not (Test-MrieCanonicalEqual `
            -Left $stages[0].stage_probe_binding.bootstrap_identity `
            -Right $stages[1].stage_probe_binding.bootstrap_identity) -or
        $stages[0].result.runtime_identity_sha256 -cne
            $stages[1].result.runtime_identity_sha256 -or
        $stages[0].result.dependency_identity_sha256 -cne
            $stages[1].result.dependency_identity_sha256 -or
        $stages[0].result.source_identity_sha256 -cne
            $stages[1].result.source_identity_sha256 -or
        $stages[0].result.git_identity_sha256 -cne
            $stages[1].result.git_identity_sha256
    ) {
        throw "$Context identities differ between the two exact stages."
    }
}


function Assert-MrieSourceRuntimeArtifact {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Document,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ExecutionEvidence,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    Assert-MrieExactKeys `
        -Mapping $Document `
        -ExpectedKeys (@(
            "ambient_git_attributes_and_replace_refs", "dependency_site", "installation",
            "installed_site_sha256", "network", "project_wheel_sha256",
            "reduced_worker_projection", "source_archive_child_ordinal",
            "source_archive_relative_path", "source_commit", "source_projection",
            "source_projection_method", "source_projection_sha256",
            "trusted_synthetic_runtime_gate", "worker_package_root"
        ) + $reducedKeys) `
        -Context $Context
    Assert-MrieReducedAssurance `
        -Mapping $Document `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context $Context
    if ($Document.trusted_synthetic_runtime_gate -isnot [System.Collections.IDictionary]) {
        throw "$Context has no exact trusted-synthetic runtime gate summary."
    }
    Assert-MrieTrustedSyntheticRuntimeGateSummary `
        -Gate $Document.trusted_synthetic_runtime_gate `
        -RunRelativePath $RunRelativePath `
        -ReducedWorkerProjection $Document.reduced_worker_projection `
        -InstalledSiteSha256 ([string]$Document.installed_site_sha256) `
        -DependencySite ([string]$Document.dependency_site) `
        -Context "$Context trusted-synthetic runtime gate"
    if (
        $ExecutionEvidence.git -isnot [System.Collections.IDictionary] -or
        $ExecutionEvidence.git.head -isnot [string] -or
        [string]$ExecutionEvidence.git.head -cnotmatch '^[0-9a-f]{40}$' -or
        $Document.source_projection -isnot [System.Collections.IDictionary] -or
        $Document.reduced_worker_projection -isnot [System.Collections.IDictionary] -or
        $Document.source_commit -cne $ExecutionEvidence.git.head -or
        $Document.source_projection_sha256 -cne $Plan.source_projection_sha256 -or
        $Document.project_wheel_sha256 -cne $Plan.project_wheel_sha256 -or
        $Document.installed_site_sha256 -cne $Plan.installed_site_sha256 -or
        $Document.worker_package_root -cne $Plan.worker_package_root -or
        $Document.dependency_site -cne $Plan.dependency_site -or
        $Document.source_projection_method -cne
            "FULL_GIT_ARCHIVE_PROVENANCE_WITH_REDUCED_SYNTHETIC_BUILD_PROJECTION" -or
        $Document.source_archive_child_ordinal -cne "000" -or
        $Document.source_archive_relative_path -cne (
            $RunRelativePath + "/scratch-environment/children/child-000/work/source.tar"
        ) -or
        $Document.ambient_git_attributes_and_replace_refs -cne "EXCLUDED" -or
        $Document.network -cne "PROHIBITED_NO_INDEX_OR_PACKAGE_INSTALLER" -or
        $Document.installation -cne "STDLIB_VALIDATED_PURELIB_WHEEL_EXTRACTION" -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.source_projection -Right $Plan.source_projection) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Document.reduced_worker_projection -Right $Plan.reduced_worker_projection)
    ) {
        throw "$Context lost its exact Git, source, build, or offline-runtime binding."
    }
}

function Test-MrieBuildOriginCategory {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [string]$Category,

        [Parameter(Mandatory = $true)]
        [string]$DependencySiteRoot,

        [Parameter(Mandatory = $true)]
        [string]$TransformedSourceRoot,

        [Parameter(Mandatory = $true)]
        [string]$TrustedHostRuntimeRoot
    )

    try {
        if (-not [IO.Path]::IsPathRooted($LiteralPath)) {
            return $false
        }
        $absolute = [IO.Path]::GetFullPath($LiteralPath)
        if ($LiteralPath -cne $absolute) {
            return $false
        }
        $dependencyRoot = [IO.Path]::GetFullPath($DependencySiteRoot).TrimEnd("\")
        $sourceRoot = [IO.Path]::GetFullPath($TransformedSourceRoot).TrimEnd("\")
        $runtimeRoot = [IO.Path]::GetFullPath($TrustedHostRuntimeRoot).TrimEnd("\")
        $dependencyPrefix = $dependencyRoot + "\"
        $sourcePrefix = $sourceRoot + "\"
        $runtimePrefix = $runtimeRoot + "\"
        if ($Category -ceq "DEPENDENCY_SITE") {
            return $absolute.StartsWith(
                $dependencyPrefix,
                [System.StringComparison]::OrdinalIgnoreCase
            )
        }
        if ($Category -ceq "TRANSFORMED_PROJECT_SOURCE") {
            return $absolute.StartsWith(
                $sourcePrefix,
                [System.StringComparison]::OrdinalIgnoreCase
            )
        }
        if ($Category -cne "TRUSTED_HOST_RUNTIME" -or -not $absolute.StartsWith(
            $runtimePrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            return $false
        }
        $relative = $absolute.Substring($runtimePrefix.Length)
        $parts = @($relative.Split(
            [char]"\",
            [System.StringSplitOptions]::RemoveEmptyEntries
        ))
        if ($parts.Count -lt 1) {
            return $false
        }
        foreach ($part in $parts) {
            if ($part.Equals("site-packages", [System.StringComparison]::OrdinalIgnoreCase)) {
                return $false
            }
        }
        $suffix = [IO.Path]::GetExtension($absolute).ToLowerInvariant()
        if ($parts[0].Equals("Lib", [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
        if (
            $parts[0].Equals("DLLs", [System.StringComparison]::OrdinalIgnoreCase) -and
            $suffix -in @(".dll", ".pyd")
        ) {
            return $true
        }
        return $parts.Count -eq 1 -and $suffix -in @(".dll", ".exe", ".pyd")
    }
    catch {
        return $false
    }
}

function Get-MrieBuildRuntimeSubclassification {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [string]$TrustedHostRuntimeRoot
    )

    try {
        if (-not [IO.Path]::IsPathRooted($LiteralPath)) {
            return $null
        }
        $absolute = [IO.Path]::GetFullPath($LiteralPath)
        if ($LiteralPath -cne $absolute) {
            return $null
        }
        $runtimeRoot = [IO.Path]::GetFullPath($TrustedHostRuntimeRoot).TrimEnd("\")
        $runtimePrefix = $runtimeRoot + "\"
        if (-not $absolute.StartsWith(
            $runtimePrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
            return $null
        }
        $parts = @($absolute.Substring($runtimePrefix.Length).Split(
            [char]"\",
            [System.StringSplitOptions]::RemoveEmptyEntries
        ))
        if ($parts.Count -lt 1) {
            return $null
        }
        foreach ($part in $parts) {
            if ($part.Equals("site-packages", [System.StringComparison]::OrdinalIgnoreCase)) {
                return $null
            }
        }
        $suffix = [IO.Path]::GetExtension($absolute).ToLowerInvariant()
        if ($parts[0].Equals("Lib", [System.StringComparison]::OrdinalIgnoreCase)) {
            return "CPYTHON_STDLIB"
        }
        if (
            ($parts[0].Equals("DLLs", [System.StringComparison]::OrdinalIgnoreCase) -and
                $suffix -in @(".dll", ".pyd")) -or
            ($parts.Count -eq 1 -and $suffix -in @(".dll", ".exe", ".pyd"))
        ) {
            return "CPYTHON_DLL_OR_NATIVE_RUNTIME"
        }
        return $null
    }
    catch {
        return $null
    }
}

function Assert-MrieGovernedWorkerPlan {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $true)]
        [string[]]$ReducedKeys,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$GenesisReference,

        [Parameter(Mandatory = $true)]
        [string]$ReservationSha256,

        [Parameter(Mandatory = $true)]
        [int]$ReservedObjectCount,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupSnapshotDocument
    )

    $commonKeys = @(
        "accepted_silver", "application_capacity", "application_capacity_committed_before_worker",
        "candidate_complete", "coordinator_sha256", "destination",
        "dependency_import_inventory", "evidence_reservation", "fixture_root",
        "launch_secret_sha256", "mode", "monotonic_deadline", "nonce", "parent_pid",
        "raw_snapshot_id", "reproduction_id", "root", "run_root", "scenario",
        "schema_version", "source_binding", "synthetic_fixture_binding", "worker_package_root",
        "worker_claim", "worker_claim_nonce", "worker_result", "worker_start"
    )
    $governedKeys = @(
        "dependency_site", "installed_site_sha256", "project_wheel_sha256",
        "reduced_worker_projection", "source_projection", "source_projection_sha256"
    )
    Assert-MrieExactKeys `
        -Mapping $Plan `
        -ExpectedKeys ($commonKeys + $governedKeys + $ReducedKeys) `
        -Context "Governed worker plan"
    Assert-MrieReducedAssurance `
        -Mapping $Plan `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Governed worker plan"
    Assert-MrieApplicationCapacityPolicy `
        -Policy $Plan.application_capacity `
        -Context "Governed worker plan"
    Assert-MrieSyntheticFixtureBinding `
        -Binding $Plan.synthetic_fixture_binding `
        -Context "Governed worker-plan synthetic fixture binding"

    $stringKeys = @(
        "accepted_silver", "candidate_complete", "coordinator_sha256", "destination",
        "dependency_import_inventory", "dependency_site", "fixture_root",
        "installed_site_sha256", "launch_secret_sha256", "mode", "nonce", "project_wheel_sha256",
        "raw_snapshot_id", "reproduction_id", "root", "run_root", "scenario", "schema_version",
        "source_binding", "source_projection_sha256", "worker_package_root", "worker_claim",
        "worker_claim_nonce", "worker_result", "worker_start"
    )
    foreach ($key in $stringKeys) {
        if (
            $Plan[$key] -isnot [string] -or
            [string]::IsNullOrEmpty([string]$Plan[$key]) -or
            ([string]$Plan[$key]).Length -gt 32768 -or
            ([string]$Plan[$key]).Contains([char]0)
        ) {
            throw "Governed worker-plan string field '$key' is invalid."
        }
    }
    if (
        $Plan.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
        $Plan.reduced_worker_projection -isnot [System.Collections.IDictionary] -or
        $Plan.source_projection -isnot [System.Collections.IDictionary] -or
        $Plan.schema_version -cne "mrie.phase3d_silver_reproduction_worker_plan.v3" -or
        $Plan.mode -cne "REHEARSAL" -or
        $Plan.scenario -cne $Scenario -or
        $Plan.reproduction_id -cne $ReproductionId -or
        $Plan.root -cne $ProjectRoot -or
        $Plan.run_root -cne $RunRelativePath -or
        $Plan.source_binding -cne "BOUND_OFFLINE_WHEEL" -or
        $Plan.raw_snapshot_id -cne "snapshot-c3b-synthetic-20260906" -or
        $Plan.coordinator_sha256 -cne $coordinatorSha256 -or
        $Plan.dependency_site -cne ".venv/Lib/site-packages" -or
        [string]$Plan.nonce -cnotmatch '^[0-9a-f]{64}$' -or
        [string]$Plan.worker_claim_nonce -cnotmatch '^[0-9a-f]{64}$'
    ) {
        throw "The governed worker plan lost its exact lifecycle or source binding."
    }
    foreach ($key in @(
        "coordinator_sha256", "installed_site_sha256", "launch_secret_sha256",
        "project_wheel_sha256", "source_projection_sha256"
    )) {
        if ([string]$Plan[$key] -cnotmatch '^[0-9A-F]{64}$') {
            throw "Governed worker-plan hash field '$key' is invalid."
        }
    }
    if (
        -not (Test-MrieExactInteger -Value $Plan.parent_pid) -or
        [int64]$Plan.parent_pid -lt 1 -or
        $Plan.monotonic_deadline -isnot [double] -or
        [double]::IsNaN([double]$Plan.monotonic_deadline) -or
        [double]::IsInfinity([double]$Plan.monotonic_deadline) -or
        [double]$Plan.monotonic_deadline -le 0
    ) {
        throw "The governed worker plan has invalid parent or monotonic-deadline evidence."
    }

    $expectedPaths = [ordered]@{
        fixture_root = $RunRelativePath + "/fixtures/project"
        accepted_silver = $RunRelativePath + "/fixtures/project/data/silver/accepted"
        destination = $RunRelativePath + "/fixtures/project/data/silver/reproduced"
        worker_result = $RunRelativePath + "/evidence/artifacts/worker-result.json"
        dependency_import_inventory = (
            $RunRelativePath + "/evidence/artifacts/dependency-import-inventory.json"
        )
        candidate_complete = $RunRelativePath + "/evidence/artifacts/candidate-complete.json"
        worker_start = $RunRelativePath + "/evidence/artifacts/worker-start.json"
        worker_claim = $RunRelativePath + "/evidence/artifacts/worker-claim.json"
        worker_package_root = $RunRelativePath + "/scratch-environment/worker-site"
    }
    foreach ($key in $expectedPaths.Keys) {
        if ($Plan[$key] -cne $expectedPaths[$key]) {
            throw "Governed worker-plan path field '$key' drifted."
        }
    }

    $handoff = $Plan.application_capacity_committed_before_worker
    if ($handoff -isnot [System.Collections.IDictionary]) {
        throw "The governed worker-plan application-capacity handoff is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $handoff `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "Governed worker-plan application-capacity handoff"
    foreach ($contract in @(
        [ordered]@{ name = "directory_count"; maximum = [int64]20000 },
        [ordered]@{ name = "file_count"; maximum = [int64]20000 },
        [ordered]@{ name = "total_bytes"; maximum = [int64]536870912 }
    )) {
        if (
            -not (Test-MrieExactInteger -Value $handoff[$contract.name]) -or
            [int64]$handoff[$contract.name] -lt 0 -or
            [int64]$handoff[$contract.name] -gt $contract.maximum
        ) {
            throw "The governed worker-plan capacity handoff field '$($contract.name)' is invalid."
        }
    }

    $reservation = $Plan.evidence_reservation
    if ($reservation -isnot [System.Collections.IDictionary]) {
        throw "The governed worker-plan evidence reservation is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $reservation `
        -ExpectedKeys @(
            "genesis", "maximum_detailed_evidence_finals", "maximum_governed_commands",
            "reservation_sha256", "reserved_object_count",
            "reserved_wrapper_pending_finalizations"
        ) `
        -Context "Governed worker-plan evidence reservation"
    Assert-MrieExactKeys `
        -Mapping $reservation.genesis `
        -ExpectedKeys @("bytes", "path", "sha256") `
        -Context "Governed worker-plan genesis reference"
    if (
        -not (Test-MrieCanonicalEqual -Left $reservation.genesis -Right $GenesisReference) -or
        $reservation.reservation_sha256 -cne $ReservationSha256 -or
        -not (Test-MrieExactInteger -Value $reservation.reserved_object_count) -or
        [int64]$reservation.reserved_object_count -ne $ReservedObjectCount -or
        -not (Test-MrieExactInteger -Value $reservation.maximum_governed_commands) -or
        [int64]$reservation.maximum_governed_commands -ne 46 -or
        -not (Test-MrieExactInteger -Value $reservation.maximum_detailed_evidence_finals) -or
        [int64]$reservation.maximum_detailed_evidence_finals -ne 128 -or
        -not (Test-MrieExactInteger -Value $reservation.reserved_wrapper_pending_finalizations) -or
        [int64]$reservation.reserved_wrapper_pending_finalizations -ne 1
    ) {
        throw "The governed worker-plan evidence reservation drifted."
    }

    $reducedProjection = $Plan.reduced_worker_projection
    Assert-MrieExactKeys `
        -Mapping $reducedProjection `
        -ExpectedKeys @(
            "build_import_inventory", "complete_import_inventory", "full_wheel_role",
            "inventory_sha256", "member_count", "members", "network_capable_modules_excluded",
            "network_import_count", "remote_url_count", "status"
        ) `
        -Context "Governed worker-plan reduced worker projection"
    $expectedWorkerModulePaths = @(
        "mrie/__init__.py",
        "mrie/errors.py",
        "mrie/paths.py",
        "mrie/silver/__init__.py",
        "mrie/silver/manifests.py",
        "mrie/silver/normalize.py",
        "mrie/silver/publish.py",
        "mrie/silver/quality.py",
        "mrie/silver/reader.py",
        "mrie/sources/__init__.py",
        "mrie/sources/attempt_ledger.py",
        "mrie/sources/calendar.py",
        "mrie/sources/manifests.py",
        "mrie/sources/models.py",
        "mrie/sources/retry.py",
        "mrie/sources/storage.py",
        "mrie/sources/universe.py",
        "mrie/sources/verification.py",
        "mrie/sources/yahoo_chart.py"
    )
    $expectedNetworkExcluded = @(
        "mrie/sources/acquisition.py",
        "mrie/sources/adapter.py",
        "mrie/sources/incremental_acquisition.py",
        "mrie/sources/incremental_run.py",
        "mrie/sources/mapping.py",
        "mrie/sources/security.py",
        "mrie/sources/yfinance_live.py"
    )
    if (
        $reducedProjection.members -isnot [System.Collections.IList] -or
        $reducedProjection.complete_import_inventory -isnot [System.Collections.IList] -or
        $reducedProjection.network_capable_modules_excluded -isnot [System.Collections.IList] -or
        $reducedProjection.status -cne "EXACT_REDUCED_PROFILE_MODULE_ALLOWLIST" -or
        $reducedProjection.full_wheel_role -cne "NON_EXECUTABLE_PROVENANCE_ONLY" -or
        -not (Test-MrieExactInteger -Value $reducedProjection.member_count) -or
        [int64]$reducedProjection.member_count -ne $expectedWorkerModulePaths.Count -or
        -not (Test-MrieExactInteger -Value $reducedProjection.network_import_count) -or
        [int64]$reducedProjection.network_import_count -ne 0 -or
        -not (Test-MrieExactInteger -Value $reducedProjection.remote_url_count) -or
        [int64]$reducedProjection.remote_url_count -ne 0 -or
        -not (Test-MrieCanonicalEqual `
            -Left @($reducedProjection.network_capable_modules_excluded) `
            -Right $expectedNetworkExcluded)
    ) {
        throw "The governed reduced worker projection lost its exact non-network contract."
    }
    $workerMembers = @($reducedProjection.members)
    if ($workerMembers.Count -ne $expectedWorkerModulePaths.Count) {
        throw "The governed reduced worker projection has an invalid member count."
    }
    for ($index = 0; $index -lt $workerMembers.Count; $index += 1) {
        $member = $workerMembers[$index]
        if ($member -isnot [System.Collections.IDictionary]) {
            throw "A governed reduced worker member is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $member `
            -ExpectedKeys @("bytes", "path", "sha256") `
            -Context "Governed reduced worker member"
        if (
            $member.path -isnot [string] -or
            $member.path -cne $expectedWorkerModulePaths[$index] -or
            -not (Test-MrieExactInteger -Value $member.bytes) -or
            [int64]$member.bytes -lt 1 -or
            $member.sha256 -isnot [string] -or
            [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A governed reduced worker member identity drifted."
        }
    }
    $workerMemberBytes = Get-CanonicalJsonBytes -Value $workerMembers -AsArray
    if (
        $reducedProjection.inventory_sha256 -isnot [string] -or
        $reducedProjection.inventory_sha256 -cne (Get-BytesSha256 -Bytes $workerMemberBytes) -or
        $Plan.installed_site_sha256 -cne $reducedProjection.inventory_sha256
    ) {
        throw "The governed reduced worker member inventory or installed-site identity drifted."
    }
    $networkImportPrefixes = @(
        "aiohttp", "curl_cffi", "ftplib", "http", "httpx", "imaplib", "nntplib",
        "poplib", "requests", "smtplib", "socket", "telnetlib", "urllib", "urllib3",
        "webbrowser", "xmlrpc.client", "yfinance"
    )
    $completeImports = @($reducedProjection.complete_import_inventory)
    if ($completeImports.Count -ne $expectedWorkerModulePaths.Count) {
        throw "The governed reduced worker import inventory has an invalid member count."
    }
    for ($index = 0; $index -lt $completeImports.Count; $index += 1) {
        $importRow = $completeImports[$index]
        if ($importRow -isnot [System.Collections.IDictionary]) {
            throw "A governed reduced worker import row is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $importRow `
            -ExpectedKeys @("imports", "path") `
            -Context "Governed reduced worker import row"
        if (
            $importRow.path -isnot [string] -or
            $importRow.path -cne $expectedWorkerModulePaths[$index] -or
            $importRow.imports -isnot [System.Collections.IList]
        ) {
            throw "A governed reduced worker import row drifted from its exact path or array schema."
        }
        $priorImport = $null
        foreach ($importValue in @($importRow.imports)) {
            if (
                $importValue -isnot [string] -or
                [string]::IsNullOrEmpty([string]$importValue) -or
                ([string]$importValue).Length -gt 1024 -or
                ([string]$importValue).Contains([char]0) -or
                ($null -ne $priorImport -and
                    [string]::CompareOrdinal($priorImport, [string]$importValue) -ge 0)
            ) {
                throw "A governed reduced worker import list is invalid or not strictly ordered."
            }
            $normalizedImport = ([string]$importValue).TrimStart('.')
            foreach ($prefix in $networkImportPrefixes) {
                if (
                    $normalizedImport -ceq $prefix -or
                    $normalizedImport.StartsWith($prefix + ".", [StringComparison]::Ordinal)
                ) {
                    throw "A governed reduced worker import list includes a network-capable module."
                }
            }
            $priorImport = [string]$importValue
        }
    }

    $sourceProjection = $Plan.source_projection
    Assert-MrieExactKeys `
        -Mapping $sourceProjection `
        -ExpectedKeys @(
            "executable_inventory", "full_archive_member_count",
            "full_archive_projection_sha256", "full_archive_role", "full_archive_total_bytes",
            "materialized_inventory_sha256", "materialized_member_count",
            "materialized_members", "status"
        ) `
        -Context "Governed worker-plan reduced source projection"
    $expectedSourcePaths = @("pyproject.toml") + @(
        $expectedWorkerModulePaths | ForEach-Object { "src/$_" }
    )
    $sourceTransformContracts = [ordered]@{
        "src/mrie/silver/publish.py" = [ordered]@{
            source_bytes = [int64]10941
            source_sha256 = "87AC0CD1F435B586919A15206EC896EB0926278D9ADE278E2A0EB73647FB637B"
            output_bytes = [int64]10906
            output_sha256 = "F2E05280583144605B225E442623875C4E29F70932DD8B3DC5126445B86998CE"
        }
        "src/mrie/sources/__init__.py" = [ordered]@{
            source_bytes = [int64]741
            source_sha256 = "E744D09A4C46CA4FF969F7B16984991561E1F85E2A15069052D741CE47D1B88E"
            output_bytes = [int64]491
            output_sha256 = "6680CB0225009433029107BF8F1FC6160FACBB8016ABD65B4683B2DC1309804A"
        }
        "src/mrie/sources/attempt_ledger.py" = [ordered]@{
            source_bytes = [int64]61597
            source_sha256 = "7996A204A6D718DE570742ED7B84E4C84D15AF651E2A24CA04A0DF6A274CB619"
            output_bytes = [int64]61569
            output_sha256 = "5274115F11A57A874C4431C8AE186B0D6D678C3E1422E1238D224AA64B2C422C"
        }
        "src/mrie/sources/calendar.py" = [ordered]@{
            source_bytes = [int64]8140
            source_sha256 = "121A60BFFF343FF6A7F212F5DEF7F98D0A626662D184A9D2848855F86E71171E"
            output_bytes = [int64]2140
            output_sha256 = "A950A511FC2BFABEA6BD43E0A4354FAC0528E264691D3B151A29EDE22AA7508A"
        }
        "src/mrie/sources/manifests.py" = [ordered]@{
            source_bytes = [int64]126307
            source_sha256 = "3196CB0D526C60605CE90BD1E1A4BEDE0E326849F17E2B2CE83091B1DF1558A9"
            output_bytes = [int64]124203
            output_sha256 = "C29355910C746589A0F2EBD4297703B45347AE0BCEC66C937F9408DA553F5689"
        }
    }
    if (
        $sourceProjection.materialized_members -isnot [System.Collections.IList] -or
        $sourceProjection.executable_inventory -isnot [System.Collections.IDictionary] -or
        $sourceProjection.status -cne
            "FULL_GIT_ARCHIVE_PROVENANCE_REDUCED_BUILD_PROJECTION" -or
        $sourceProjection.full_archive_role -cne "NON_EXECUTABLE_PROVENANCE_ONLY" -or
        -not (Test-MrieExactInteger -Value $sourceProjection.full_archive_member_count) -or
        [int64]$sourceProjection.full_archive_member_count -lt $expectedSourcePaths.Count -or
        [int64]$sourceProjection.full_archive_member_count -gt 20000 -or
        -not (Test-MrieExactInteger -Value $sourceProjection.full_archive_total_bytes) -or
        [int64]$sourceProjection.full_archive_total_bytes -lt 1 -or
        [int64]$sourceProjection.full_archive_total_bytes -gt 67108864 -or
        $sourceProjection.full_archive_projection_sha256 -isnot [string] -or
        [string]$sourceProjection.full_archive_projection_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        -not (Test-MrieExactInteger -Value $sourceProjection.materialized_member_count) -or
        [int64]$sourceProjection.materialized_member_count -ne $expectedSourcePaths.Count
    ) {
        throw "The governed reduced source projection has an invalid exact contract."
    }
    $sourceMembers = @($sourceProjection.materialized_members)
    if ($sourceMembers.Count -ne $expectedSourcePaths.Count) {
        throw "The governed reduced source projection has an invalid materialized-member count."
    }
    $executableMembers = [System.Collections.Generic.List[object]]::new()
    $executableTotalBytes = [int64]0
    for ($index = 0; $index -lt $sourceMembers.Count; $index += 1) {
        $member = $sourceMembers[$index]
        if ($member -isnot [System.Collections.IDictionary]) {
            throw "A governed reduced source member is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $member `
            -ExpectedKeys @("bytes", "path", "sha256", "source_bytes", "source_sha256") `
            -Context "Governed reduced source member"
        if (
            $member.path -isnot [string] -or
            $member.path -cne $expectedSourcePaths[$index] -or
            -not (Test-MrieExactInteger -Value $member.bytes) -or
            [int64]$member.bytes -lt 1 -or
            $member.sha256 -isnot [string] -or
            [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            -not (Test-MrieExactInteger -Value $member.source_bytes) -or
            [int64]$member.source_bytes -lt 0 -or
            $member.source_sha256 -isnot [string]
        ) {
            throw "A governed reduced source member identity drifted."
        }
        if ($member.path -ceq "pyproject.toml") {
            if (
                [int64]$member.source_bytes -ne 0 -or
                $member.source_sha256 -cne "SYNTHETIC_REDUCED_BUILD_METADATA" -or
                [int64]$member.bytes -ne 275 -or
                $member.sha256 -cne
                    "CC969AFB5439FFFD5164087BCF4595FD90B2B8BE7C3843D226C3FC23F4D08F9C"
            ) {
                throw "The governed synthetic reduced-build metadata identity drifted."
            }
        }
        elseif (
            [int64]$member.source_bytes -lt 1 -or
            [string]$member.source_sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A governed reduced source member has an invalid source identity."
        }
        if ($member.path -cne "pyproject.toml") {
            if ($sourceTransformContracts.Contains([string]$member.path)) {
                $transformContract = $sourceTransformContracts[[string]$member.path]
                if (
                    [int64]$member.source_bytes -ne [int64]$transformContract.source_bytes -or
                    [string]$member.source_sha256 -cne [string]$transformContract.source_sha256 -or
                    [int64]$member.bytes -ne [int64]$transformContract.output_bytes -or
                    [string]$member.sha256 -cne [string]$transformContract.output_sha256
                ) {
                    throw "A governed reduced source transform identity drifted."
                }
            }
            elseif (
                [int64]$member.bytes -ne [int64]$member.source_bytes -or
                [string]$member.sha256 -cne [string]$member.source_sha256
            ) {
                throw "An untransformed governed source member changed from its Git source identity."
            }
        }
        $null = $executableMembers.Add([ordered]@{
            path = $member.path
            bytes = $member.bytes
            sha256 = $member.sha256
        })
        $executableTotalBytes += [int64]$member.bytes
    }
    for ($index = 0; $index -lt $workerMembers.Count; $index += 1) {
        $workerMember = $workerMembers[$index]
        $sourceMember = $sourceMembers[$index + 1]
        if (
            $sourceMember.path -cne ("src/" + [string]$workerMember.path) -or
            [int64]$sourceMember.bytes -ne [int64]$workerMember.bytes -or
            [string]$sourceMember.sha256 -cne [string]$workerMember.sha256
        ) {
            throw "A reduced worker member drifted from its exact materialized source payload."
        }
    }
    $sourceMemberBytes = Get-CanonicalJsonBytes -Value $sourceMembers -AsArray
    if (
        $sourceProjection.materialized_inventory_sha256 -isnot [string] -or
        $sourceProjection.materialized_inventory_sha256 -cne
            (Get-BytesSha256 -Bytes $sourceMemberBytes) -or
        $Plan.source_projection_sha256 -cne $sourceProjection.materialized_inventory_sha256
    ) {
        throw "The governed reduced source member inventory hash drifted."
    }
    $executableInventory = $sourceProjection.executable_inventory
    Assert-MrieExactKeys `
        -Mapping $executableInventory `
        -ExpectedKeys @("file_count", "forbidden_identity_count", "sha256", "status", "total_bytes") `
        -Context "Governed reduced source executable inventory"
    $executableMemberArray = [object[]]$executableMembers.ToArray()
    if (
        $executableInventory.status -cne "NO_PROVIDER_CLIENT_OR_REMOTE_URL" -or
        -not (Test-MrieExactInteger -Value $executableInventory.forbidden_identity_count) -or
        [int64]$executableInventory.forbidden_identity_count -ne 0 -or
        -not (Test-MrieExactInteger -Value $executableInventory.file_count) -or
        [int64]$executableInventory.file_count -ne $executableMemberArray.Count -or
        -not (Test-MrieExactInteger -Value $executableInventory.total_bytes) -or
        [int64]$executableInventory.total_bytes -ne $executableTotalBytes -or
        $executableInventory.sha256 -isnot [string] -or
        $executableInventory.sha256 -cne (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $executableMemberArray -AsArray
        ))
    ) {
        throw "The governed reduced source executable inventory does not reconcile."
    }
    $buildInventory = $reducedProjection.build_import_inventory
    if ($buildInventory -isnot [System.Collections.IDictionary]) {
        throw "The governed worker-plan build-import inventory reference is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory `
        -ExpectedKeys @(
            "audit_import_event_count", "audit_import_name_count", "audit_import_names_sha256",
            "bootstrap_identity", "bytes", "cached_origin_total_bytes", "category_counts",
            "child_output_observed", "executed_code_member_count", "executed_code_total_bytes",
            "loaded_code_total_bytes", "loaded_member_count", "loaded_total_bytes",
            "native_load_member_count", "non_file_module_count", "path", "schema_version",
            "project_wheel", "retained_wheelhouse_output", "sha256",
            "source_tree_disposition", "status", "unresolved_audit_import_name_count"
        ) `
        -Context "Governed worker-plan build-import inventory reference"
    if ($buildInventory.child_output_observed -isnot [System.Collections.IDictionary]) {
        throw "The governed build-import child-output observation is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory.child_output_observed `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "Governed build-import child-output observation"
    if (
        $buildInventory.project_wheel -isnot [System.Collections.IDictionary] -or
        $buildInventory.retained_wheelhouse_output -isnot [System.Collections.IDictionary]
    ) {
        throw "The governed build-import retained wheelhouse evidence is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory.project_wheel `
        -ExpectedKeys @("bytes", "sha256") `
        -Context "Governed build-import project wheel"
    Assert-MrieExactKeys `
        -Mapping $buildInventory.retained_wheelhouse_output `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "Governed build-import retained wheelhouse output"
    $expectedBuildInventoryPath = (
        $RunRelativePath + "/evidence/artifacts/build-import-inventory.json"
    )
    if (
        $buildInventory.path -cne $expectedBuildInventoryPath -or
        -not (Test-MrieExactInteger -Value $buildInventory.bytes) -or
        [int64]$buildInventory.bytes -lt 1 -or
        [int64]$buildInventory.bytes -gt 8388608 -or
        [string]$buildInventory.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $buildInventory.source_tree_disposition -cne "REMOVED_AFTER_WHEEL_EXTRACTION" -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.file_count) -or
        [int64]$buildInventory.child_output_observed.file_count -lt 2 -or
        [int64]$buildInventory.child_output_observed.file_count -gt 64 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.directory_count) -or
        [int64]$buildInventory.child_output_observed.directory_count -lt 0 -or
        [int64]$buildInventory.child_output_observed.directory_count -gt 32 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.total_bytes) -or
        [int64]$buildInventory.child_output_observed.total_bytes -le `
            [int64]$buildInventory.bytes -or
        [int64]$buildInventory.child_output_observed.total_bytes -gt 67108864 -or
        -not (Test-MrieExactInteger -Value $buildInventory.project_wheel.bytes) -or
        [int64]$buildInventory.project_wheel.bytes -lt 1 -or
        [int64]$buildInventory.project_wheel.bytes -gt 67108864 -or
        $buildInventory.project_wheel.sha256 -isnot [string] -or
        [string]$buildInventory.project_wheel.sha256 -cne $Plan.project_wheel_sha256 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.file_count) -or
        [int64]$buildInventory.retained_wheelhouse_output.file_count -ne 2 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.directory_count) -or
        [int64]$buildInventory.retained_wheelhouse_output.directory_count -ne 0 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.total_bytes) -or
        [int64]$buildInventory.retained_wheelhouse_output.total_bytes -ne (
            [int64]$buildInventory.bytes + [int64]$buildInventory.project_wheel.bytes
        ) -or
        [int64]$buildInventory.child_output_observed.total_bytes -lt `
            [int64]$buildInventory.retained_wheelhouse_output.total_bytes
    ) {
        throw "The governed worker-plan build-import inventory reference drifted."
    }
    $buildInventoryReference = [ordered]@{
        bytes = $buildInventory.bytes
        path = $buildInventory.path
        sha256 = $buildInventory.sha256
    }
    $buildInventoryRead = Read-MrieCanonicalJsonReference `
        -Reference $buildInventoryReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes ([int64]8388608) `
        -Context "Governed worker-plan build-import inventory"
    $fullBuildInventory = $buildInventoryRead.document
    Assert-MrieExactKeys `
        -Mapping $fullBuildInventory `
        -ExpectedKeys @(
            "audit_import_event_count", "audit_import_name_count", "audit_import_names",
            "audit_import_names_sha256", "bootstrap_identity", "cached_origin_total_bytes",
            "category_counts", "dependency_site_general_worker_sys_path",
            "executed_code_member_count", "executed_code_members", "executed_code_total_bytes",
            "loaded_code_total_bytes", "loaded_member_count", "loaded_members",
            "loaded_total_bytes", "native_load_member_count", "native_load_members",
            "network_audit_blocked", "non_file_module_count", "non_file_modules",
            "provider_module_count", "schema_version", "status", "transient_import_capture",
            "unresolved_audit_import_names"
        ) `
        -Context "Governed full build-import inventory"
    foreach ($arrayName in @(
        "audit_import_names", "executed_code_members", "loaded_members",
        "native_load_members", "non_file_modules", "unresolved_audit_import_names"
    )) {
        if ($fullBuildInventory[$arrayName] -isnot [System.Collections.IList]) {
            throw "The governed full build-import inventory field '$arrayName' is not an exact JSON array."
        }
    }
    foreach ($key in @(
        "audit_import_event_count", "audit_import_name_count", "audit_import_names_sha256",
        "bootstrap_identity", "cached_origin_total_bytes", "category_counts",
        "executed_code_member_count", "executed_code_total_bytes", "loaded_code_total_bytes",
        "loaded_member_count", "loaded_total_bytes", "native_load_member_count",
        "non_file_module_count", "schema_version", "status"
    )) {
        if (-not (Test-MrieCanonicalEqual -Left $buildInventory[$key] -Right $fullBuildInventory[$key])) {
            throw "The governed build-import summary field '$key' drifted from its full inventory."
        }
    }

    $auditImportNames = @($fullBuildInventory.audit_import_names)
    $unresolvedAuditImportNames = @($fullBuildInventory.unresolved_audit_import_names)
    $loadedMembers = @($fullBuildInventory.loaded_members)
    $executedCodeMembers = @($fullBuildInventory.executed_code_members)
    $nativeLoadMembers = @($fullBuildInventory.native_load_members)
    $nonFileModules = @($fullBuildInventory.non_file_modules)
    $buildDependencySiteRoot = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ([string]$Plan.dependency_site).Replace("/", "\")
    ))
    $buildSourceRoot = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ($RunRelativePath + "/scratch-environment/source").Replace("/", "\")
    ))
    if (
        $fullBuildInventory.schema_version -cne
            "mrie.phase3d_setuptools_build_import_inventory.v6" -or
        $fullBuildInventory.status -cne
            "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED" -or
        $fullBuildInventory.transient_import_capture -cne
            "AUDIT_IMPORT_EXEC_AND_CTYPES_DLOPEN_PLUS_LOADER_CODE_AND_MODULE_SNAPSHOTS" -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.provider_module_count) -or
        [int64]$fullBuildInventory.provider_module_count -ne 0 -or
        -not (Test-MrieExactBoolean `
            -Value $fullBuildInventory.network_audit_blocked -Expected $false) -or
        -not (Test-MrieExactBoolean `
            -Value $fullBuildInventory.dependency_site_general_worker_sys_path -Expected $false) -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.audit_import_event_count) -or
        [int64]$fullBuildInventory.audit_import_event_count -lt 1 -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.audit_import_name_count) -or
        [int64]$fullBuildInventory.audit_import_name_count -lt 1 -or
        [int64]$fullBuildInventory.audit_import_name_count -ne $auditImportNames.Count -or
        [int64]$fullBuildInventory.audit_import_event_count -lt $auditImportNames.Count -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.loaded_member_count) -or
        $loadedMembers.Count -lt 1 -or
        [int64]$fullBuildInventory.loaded_member_count -ne $loadedMembers.Count -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.executed_code_member_count) -or
        $executedCodeMembers.Count -lt 1 -or
        [int64]$fullBuildInventory.executed_code_member_count -ne $executedCodeMembers.Count -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.native_load_member_count) -or
        [int64]$fullBuildInventory.native_load_member_count -ne $nativeLoadMembers.Count -or
        -not (Test-MrieExactInteger -Value $fullBuildInventory.non_file_module_count) -or
        [int64]$fullBuildInventory.non_file_module_count -ne $nonFileModules.Count -or
        $auditImportNames.Count -gt 4096 -or
        $unresolvedAuditImportNames.Count -gt 4096 -or
        $loadedMembers.Count -gt 4096 -or
        $executedCodeMembers.Count -gt 4096 -or
        $nativeLoadMembers.Count -gt 4096 -or
        $nonFileModules.Count -gt 4096
    ) {
        throw "The governed full build-import inventory has invalid security constants or counts."
    }
    Assert-MrieExactKeys `
        -Mapping $fullBuildInventory.bootstrap_identity `
        -ExpectedKeys @("bytes", "origin", "sha256") `
        -Context "Governed full build-import bootstrap identity"
    Assert-MrieExactKeys `
        -Mapping $fullBuildInventory.category_counts `
        -ExpectedKeys @("DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME") `
        -Context "Governed full build-import category counts"
    if (
        -not (Test-MrieExactInteger -Value $fullBuildInventory.bootstrap_identity.bytes) -or
        [int64]$fullBuildInventory.bootstrap_identity.bytes -ne 15796 -or
        $fullBuildInventory.bootstrap_identity.origin -cne "<coordinator--c-bootstrap>" -or
        $fullBuildInventory.bootstrap_identity.sha256 -isnot [string] -or
        $fullBuildInventory.bootstrap_identity.sha256 -cne
            "6E45C781EA5F9B32D6BD825BA635A3C4DBD3FACB959A31231501CD73C81EBCB7"
    ) {
        throw "The governed full build-import bootstrap identity is invalid."
    }

    $providerDenylist = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($providerName in @("aiohttp", "curl_cffi", "httpx", "requests", "urllib3", "yfinance")) {
        $null = $providerDenylist.Add($providerName)
    }
    foreach ($nameSet in @($auditImportNames, $unresolvedAuditImportNames)) {
        $priorName = $null
        foreach ($nameValue in $nameSet) {
            if (
                $nameValue -isnot [string] -or
                [string]::IsNullOrEmpty([string]$nameValue) -or
                ([string]$nameValue).Length -gt 1024 -or
                ([string]$nameValue).Contains([char]0) -or
                $providerDenylist.Contains(([string]$nameValue).Split('.')[0]) -or
                ($null -ne $priorName -and
                    [string]::CompareOrdinal($priorName, [string]$nameValue) -ge 0)
            ) {
                throw "A governed build-import audit-name array is invalid or not strictly ordered."
            }
            $priorName = [string]$nameValue
        }
    }
    $auditNamesBytes = Get-CanonicalJsonBytes -Value $auditImportNames -AsArray
    if (
        $fullBuildInventory.audit_import_names_sha256 -isnot [string] -or
        [string]$fullBuildInventory.audit_import_names_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $fullBuildInventory.audit_import_names_sha256 -cne
            (Get-BytesSha256 -Bytes $auditNamesBytes) -or
        $buildInventory.audit_import_names_sha256 -cne
            $fullBuildInventory.audit_import_names_sha256
    ) {
        throw "The governed build-import audit-name hash does not bind its exact array."
    }

    $resolvedModuleNames = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    $observedNonFileKeys = [System.Collections.Generic.List[string]]::new()
    foreach ($item in $nonFileModules) {
        if ($item -isnot [System.Collections.IDictionary]) {
            throw "A governed non-file build module is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $item `
            -ExpectedKeys @("module", "origin") `
            -Context "Governed non-file build module"
        $moduleName = [string]$item.module
        $origin = [string]$item.origin
        if (
            $item.module -isnot [string] -or
            [string]::IsNullOrEmpty($moduleName) -or
            $moduleName.Length -gt 1024 -or
            $moduleName.Contains([char]0) -or
            $providerDenylist.Contains($moduleName.Split('.')[0]) -or
            $item.origin -isnot [string] -or
            $origin -cnotin @("built-in", "frozen", "coordinator-bootstrap") -or
            ($origin -ceq "coordinator-bootstrap" -and $moduleName -cne "__main__")
        ) {
            throw "A governed non-file build module has an invalid identity."
        }
        $nonFileKey = $moduleName + [char]0 + $origin
        if (
            $observedNonFileKeys.Count -gt 0 -and
            [string]::CompareOrdinal(
                $observedNonFileKeys[$observedNonFileKeys.Count - 1],
                $nonFileKey
            ) -ge 0
        ) {
            throw "The governed non-file build-module array is not strictly ordered."
        }
        $null = $observedNonFileKeys.Add($nonFileKey)
        $null = $resolvedModuleNames.Add($moduleName)
    }

    $observedLoadedBytes = [int64]0
    $observedCachedBytes = [int64]0
    $observedLoadedCodeBytes = [int64]0
    $observedCategoryCounts = [ordered]@{
        DEPENDENCY_SITE = [int64]0
        TRANSFORMED_PROJECT_SOURCE = [int64]0
        TRUSTED_HOST_RUNTIME = [int64]0
    }
    $priorLoadedModule = $null
    $observedLoadedModuleNames = [System.Collections.Generic.List[string]]::new()
    foreach ($item in $loadedMembers) {
        if ($item -isnot [System.Collections.IDictionary]) {
            throw "A governed loaded build module is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $item `
            -ExpectedKeys @(
                "bytes", "cached_origin", "category", "loaded_code_bytes",
                "loaded_code_sha256", "loader_type", "module", "origin", "origin_kind",
                "runtime_subclassification", "sha256"
            ) `
            -Context "Governed loaded build module"
        $moduleName = [string]$item.module
        $category = [string]$item.category
        if (
            $item.module -isnot [string] -or
            [string]::IsNullOrEmpty($moduleName) -or
            $moduleName.Length -gt 1024 -or
            $moduleName.Contains([char]0) -or
            $providerDenylist.Contains($moduleName.Split('.')[0]) -or
            ($null -ne $priorLoadedModule -and
                [string]::CompareOrdinal($priorLoadedModule, $moduleName) -ge 0) -or
            $item.origin -isnot [string] -or
            [string]::IsNullOrEmpty([string]$item.origin) -or
            ([string]$item.origin).Contains([char]0) -or
            -not [IO.Path]::IsPathRooted([string]$item.origin) -or
            $category -cnotin @(
                "DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME"
            ) -or
            -not (Test-MrieExactInteger -Value $item.bytes) -or
            [int64]$item.bytes -lt 1 -or
            $item.sha256 -isnot [string] -or
            [string]$item.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            $item.origin_kind -isnot [string] -or
            [string]::IsNullOrEmpty([string]$item.origin_kind) -or
            ($null -ne $item.loader_type -and (
                $item.loader_type -isnot [string] -or
                [string]::IsNullOrEmpty([string]$item.loader_type) -or
                ([string]$item.loader_type).Contains([char]0)
            ))
        ) {
            throw "A governed loaded build-module identity is malformed or unordered."
        }
        if (-not (Test-MrieBuildOriginCategory `
            -LiteralPath ([string]$item.origin) `
            -Category $category `
            -DependencySiteRoot $buildDependencySiteRoot `
            -TransformedSourceRoot $buildSourceRoot `
            -TrustedHostRuntimeRoot $expectedBasePythonRoot
        )) {
            throw "A governed loaded build-module origin escaped its declared category."
        }
        $originExtension = [IO.Path]::GetExtension([string]$item.origin).ToLowerInvariant()
        $expectedOriginKind = if ([string]::IsNullOrEmpty($originExtension)) {
            "NO_SUFFIX"
        }
        else {
            $originExtension
        }
        if ($item.origin_kind -cne $expectedOriginKind) {
            throw "A governed loaded build module has an invalid origin-kind projection."
        }
        $expectedRuntimeSubclass = if ($category -ceq "TRUSTED_HOST_RUNTIME") {
            Get-MrieBuildRuntimeSubclassification `
                -LiteralPath ([string]$item.origin) `
                -TrustedHostRuntimeRoot $expectedBasePythonRoot
        }
        else {
            $null
        }
        if ($item.runtime_subclassification -cne $expectedRuntimeSubclass) {
            throw "A governed loaded build module has an invalid runtime subclassification."
        }
        if ($null -ne $item.cached_origin) {
            if ($item.cached_origin -isnot [System.Collections.IDictionary]) {
                throw "A governed loaded build module has an invalid cached-origin identity."
            }
            Assert-MrieExactKeys `
                -Mapping $item.cached_origin `
                -ExpectedKeys @("bytes", "origin", "sha256") `
                -Context "Governed loaded build-module cached origin"
            if (
                -not (Test-MrieExactInteger -Value $item.cached_origin.bytes) -or
                [int64]$item.cached_origin.bytes -lt 1 -or
                $item.cached_origin.origin -isnot [string] -or
                [string]::IsNullOrEmpty([string]$item.cached_origin.origin) -or
                ([string]$item.cached_origin.origin).Contains([char]0) -or
                -not [IO.Path]::IsPathRooted([string]$item.cached_origin.origin) -or
                $item.cached_origin.sha256 -isnot [string] -or
                [string]$item.cached_origin.sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "A governed loaded build-module cached origin is malformed."
            }
            if (-not (Test-MrieBuildOriginCategory `
                -LiteralPath ([string]$item.cached_origin.origin) `
                -Category $category `
                -DependencySiteRoot $buildDependencySiteRoot `
                -TransformedSourceRoot $buildSourceRoot `
                -TrustedHostRuntimeRoot $expectedBasePythonRoot
            )) {
                throw "A governed loaded build-module cached origin escaped its declared category."
            }
            $observedCachedBytes += [int64]$item.cached_origin.bytes
        }
        $hasLoadedCode = $null -ne $item.loaded_code_bytes -or $null -ne $item.loaded_code_sha256
        if (
            ([string]$item.origin_kind -cin @(".py", ".pyc") -and
                ($item.loader_type -isnot [string] -or
                    [string]::IsNullOrEmpty([string]$item.loader_type) -or
                    -not $hasLoadedCode)) -or
            ($hasLoadedCode -and (
                -not (Test-MrieExactInteger -Value $item.loaded_code_bytes) -or
                [int64]$item.loaded_code_bytes -lt 1 -or
                $item.loaded_code_sha256 -isnot [string] -or
                [string]$item.loaded_code_sha256 -cnotmatch '^[0-9A-F]{64}$'
            ))
        ) {
            throw "A governed loaded build module has invalid loaded-code evidence."
        }
        if ($hasLoadedCode) {
            $observedLoadedCodeBytes += [int64]$item.loaded_code_bytes
        }
        $observedLoadedBytes += [int64]$item.bytes
        $observedCategoryCounts[$category] += [int64]1
        $priorLoadedModule = $moduleName
        $null = $observedLoadedModuleNames.Add($moduleName)
        $null = $resolvedModuleNames.Add($moduleName)
    }

    $observedExecutedCodeBytes = [int64]0
    $priorExecutedKey = $null
    foreach ($item in $executedCodeMembers) {
        if ($item -isnot [System.Collections.IDictionary]) {
            throw "A governed executed build-code member is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $item `
            -ExpectedKeys @(
                "bytes", "cached_origin", "category", "code_name", "filename",
                "origin_identity", "provenance_kind", "runtime_subclassification", "sha256",
                "source_origin"
            ) `
            -Context "Governed executed build-code member"
        $category = [string]$item.category
        if (
            $item.filename -isnot [string] -or
            [string]::IsNullOrEmpty([string]$item.filename) -or
            ([string]$item.filename).Contains([char]0) -or
            $item.code_name -isnot [string] -or
            [string]::IsNullOrEmpty([string]$item.code_name) -or
            ([string]$item.code_name).Contains([char]0) -or
            $category -cnotin @(
                "DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME",
                "DYNAMIC_NONFILE_CODE"
            ) -or
            -not (Test-MrieExactInteger -Value $item.bytes) -or
            [int64]$item.bytes -lt 1 -or
            [int64]$item.bytes -gt 16777216 -or
            $item.sha256 -isnot [string] -or
            [string]$item.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A governed executed build-code identity is malformed."
        }
        if (
            $category -cne "DYNAMIC_NONFILE_CODE" -and
            -not [IO.Path]::IsPathRooted([string]$item.filename)
        ) {
            throw "A governed executed build-code filename is not absolute."
        }
        if (
            $category -cne "DYNAMIC_NONFILE_CODE" -and
            -not (Test-MrieBuildOriginCategory `
                -LiteralPath ([string]$item.filename) `
                -Category $category `
                -DependencySiteRoot $buildDependencySiteRoot `
                -TransformedSourceRoot $buildSourceRoot `
                -TrustedHostRuntimeRoot $expectedBasePythonRoot
            )
        ) {
            throw "A governed executed build-code filename escaped its declared category."
        }
        $expectedRuntimeSubclass = if ($category -ceq "TRUSTED_HOST_RUNTIME") {
            Get-MrieBuildRuntimeSubclassification `
                -LiteralPath ([string]$item.filename) `
                -TrustedHostRuntimeRoot $expectedBasePythonRoot
        }
        else {
            $null
        }
        if (
            $item.runtime_subclassification -cne $expectedRuntimeSubclass -or
            ($category -ceq "DYNAMIC_NONFILE_CODE" -and (
                $item.filename -cnotin @("<stdin>", "<string>") -or
                $null -ne $item.origin_identity -or
                $null -ne $item.cached_origin -or
                $null -ne $item.source_origin -or
                $item.provenance_kind -cne "FINITE_NONFILE_MARSHALLED_CODE"
            )) -or
            ($category -cne "DYNAMIC_NONFILE_CODE" -and
                $item.provenance_kind -cne "FILE_ORIGIN_BYTES_PLUS_MARSHALLED_CODE")
        ) {
            throw "A governed executed build-code provenance classification drifted."
        }
        foreach ($identityName in @("origin_identity", "cached_origin", "source_origin")) {
            $identity = $item[$identityName]
            if ($null -eq $identity) {
                if ($identityName -ceq "origin_identity" -and $category -cne "DYNAMIC_NONFILE_CODE") {
                    throw "A governed executed build-code member omitted its origin identity."
                }
                continue
            }
            if ($identity -isnot [System.Collections.IDictionary]) {
                throw "A governed executed build-code file identity is not an object."
            }
            Assert-MrieExactKeys `
                -Mapping $identity `
                -ExpectedKeys @("bytes", "origin", "sha256") `
                -Context "Governed executed build-code $identityName"
            if (
                -not (Test-MrieExactInteger -Value $identity.bytes) -or
                [int64]$identity.bytes -lt 1 -or
                [int64]$identity.bytes -gt 16777216 -or
                $identity.origin -isnot [string] -or
                [string]::IsNullOrEmpty([string]$identity.origin) -or
                ([string]$identity.origin).Contains([char]0) -or
                -not [IO.Path]::IsPathRooted([string]$identity.origin) -or
                $identity.sha256 -isnot [string] -or
                [string]$identity.sha256 -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "A governed executed build-code file identity is malformed."
            }
            if (
                $identityName -ceq "origin_identity" -and
                $category -cne "DYNAMIC_NONFILE_CODE" -and
                $identity.origin -cne $item.filename
            ) {
                throw "A governed executed build-code origin identity drifted from its filename."
            }
            if (
                $category -cne "DYNAMIC_NONFILE_CODE" -and
                -not (Test-MrieBuildOriginCategory `
                    -LiteralPath ([string]$identity.origin) `
                    -Category $category `
                    -DependencySiteRoot $buildDependencySiteRoot `
                    -TransformedSourceRoot $buildSourceRoot `
                    -TrustedHostRuntimeRoot $expectedBasePythonRoot
                )
            ) {
                throw "A governed executed build-code identity escaped its declared category."
            }
        }
        $executedKey = [string]$item.filename + [char]0 + [string]$item.sha256
        if (
            $null -ne $priorExecutedKey -and
            [string]::CompareOrdinal($priorExecutedKey, $executedKey) -ge 0
        ) {
            throw "The governed executed build-code array is not strictly ordered."
        }
        $priorExecutedKey = $executedKey
        $observedExecutedCodeBytes += [int64]$item.bytes
    }

    $priorNativeLoadKey = $null
    foreach ($item in $nativeLoadMembers) {
        if ($item -isnot [System.Collections.IDictionary]) {
            throw "A governed native-load member is not an object."
        }
        Assert-MrieExactKeys `
            -Mapping $item `
            -ExpectedKeys @("category", "identity", "ledger_key", "load_argument", "resolution") `
            -Context "Governed native-load member"
        $ledgerKey = [string]$item.ledger_key
        if (
            $item.ledger_key -isnot [string] -or
            [string]::IsNullOrEmpty($ledgerKey) -or
            ($null -ne $priorNativeLoadKey -and
                [string]::CompareOrdinal($priorNativeLoadKey, $ledgerKey) -ge 0)
        ) {
            throw "A governed native-load ledger key is invalid or not strictly ordered."
        }
        if ($item.resolution -ceq "CURRENT_PROCESS_IMAGE") {
            $validNativeLoad = (
                $ledgerKey -ceq "CURRENT_PROCESS_IMAGE" -and
                $item.category -ceq "TRUSTED_HOST_RUNTIME_ASSUMPTION" -and
                $null -eq $item.load_argument -and
                $null -eq $item.identity
            )
        }
        elseif ($item.resolution -ceq "WINDOWS_LOADER_NAME_ONLY__FILE_IDENTITY_NOT_OBSERVED") {
            $validNativeLoad = (
                $ledgerKey -ceq ("NAME_ONLY$([char]0)" + [string]$item.load_argument) -and
                $item.category -ceq "TRUSTED_HOST_RUNTIME_ASSUMPTION" -and
                $item.load_argument -is [string] -and
                -not [string]::IsNullOrEmpty([string]$item.load_argument) -and
                -not ([string]$item.load_argument).Contains([char]0) -and
                -not [IO.Path]::IsPathRooted([string]$item.load_argument) -and
                $null -eq $item.identity
            )
        }
        elseif ($item.resolution -ceq "ABSOLUTE_FILE_IDENTITY") {
            $validNativeLoad = (
                $ledgerKey -ceq ("FILE$([char]0)" + [string]$item.load_argument) -and
                $item.category -cin @(
                    "DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME"
                ) -and
                $item.load_argument -is [string] -and
                -not [string]::IsNullOrEmpty([string]$item.load_argument) -and
                [IO.Path]::IsPathRooted([string]$item.load_argument) -and
                $item.identity -is [System.Collections.IDictionary]
            )
            if ($validNativeLoad) {
                Assert-MrieExactKeys `
                    -Mapping $item.identity `
                    -ExpectedKeys @("bytes", "origin", "sha256") `
                    -Context "Governed native-load file identity"
                $validNativeLoad = (
                    $item.identity.origin -ceq $item.load_argument -and
                    (Test-MrieExactInteger -Value $item.identity.bytes) -and
                    [int64]$item.identity.bytes -gt 0 -and
                    [int64]$item.identity.bytes -le 16777216 -and
                    $item.identity.sha256 -is [string] -and
                    [string]$item.identity.sha256 -cmatch '^[0-9A-F]{64}$'
                )
                if ($validNativeLoad) {
                    $validNativeLoad = Test-MrieBuildOriginCategory `
                        -LiteralPath ([string]$item.load_argument) `
                        -Category ([string]$item.category) `
                        -DependencySiteRoot $buildDependencySiteRoot `
                        -TransformedSourceRoot $buildSourceRoot `
                        -TrustedHostRuntimeRoot $expectedBasePythonRoot
                }
            }
        }
        else {
            $validNativeLoad = $false
        }
        if (-not $validNativeLoad) {
            throw "A governed native-load member has an invalid resolution contract."
        }
        $priorNativeLoadKey = $ledgerKey
    }

    foreach ($key in @(
        "cached_origin_total_bytes", "executed_code_total_bytes", "loaded_code_total_bytes",
        "loaded_total_bytes"
    )) {
        if (
            -not (Test-MrieExactInteger -Value $fullBuildInventory[$key]) -or
            [int64]$fullBuildInventory[$key] -lt 0 -or
            [int64]$fullBuildInventory[$key] -gt 67108864
        ) {
            throw "The governed full build-import byte total '$key' is invalid."
        }
    }
    foreach ($category in $observedCategoryCounts.Keys) {
        if (
            -not (Test-MrieExactInteger -Value $fullBuildInventory.category_counts[$category]) -or
            [int64]$fullBuildInventory.category_counts[$category] -ne
                [int64]$observedCategoryCounts[$category]
        ) {
            throw "The governed build-import category '$category' does not reconcile."
        }
    }
    if (
        -not $observedLoadedModuleNames.Contains("setuptools") -or
        -not $observedLoadedModuleNames.Contains("setuptools.build_meta") -or
        -not $observedNonFileKeys.Contains("__main__$([char]0)coordinator-bootstrap") -or
        $observedLoadedBytes -lt 1 -or
        $observedLoadedCodeBytes -lt 1 -or
        $observedExecutedCodeBytes -lt 1 -or
        [int64]$observedCategoryCounts.DEPENDENCY_SITE -lt 1 -or
        [int64]$observedCategoryCounts.TRUSTED_HOST_RUNTIME -lt 1 -or
        [int64]$fullBuildInventory.loaded_total_bytes -ne $observedLoadedBytes -or
        [int64]$fullBuildInventory.cached_origin_total_bytes -ne $observedCachedBytes -or
        [int64]$fullBuildInventory.loaded_code_total_bytes -ne $observedLoadedCodeBytes -or
        [int64]$fullBuildInventory.executed_code_total_bytes -ne $observedExecutedCodeBytes
    ) {
        throw "The governed full build-import byte arithmetic does not reconcile."
    }
    $expectedUnresolvedNames = [System.Collections.Generic.List[object]]::new()
    foreach ($nameValue in $auditImportNames) {
        if (-not $resolvedModuleNames.Contains([string]$nameValue)) {
            $null = $expectedUnresolvedNames.Add($nameValue)
        }
    }
    if (
        -not (Test-MrieExactInteger -Value $buildInventory.unresolved_audit_import_name_count) -or
        [int64]$buildInventory.unresolved_audit_import_name_count -ne
            $unresolvedAuditImportNames.Count -or
        -not (Test-MrieCanonicalEqual `
            -Left $unresolvedAuditImportNames `
            -Right ([object[]]$expectedUnresolvedNames.ToArray()))
    ) {
        throw "The governed unresolved build-import audit closure does not reconcile."
    }
    Assert-MrieCleanupSnapshotReference `
        -Reference $buildInventoryReference `
        -CleanupSnapshotDocument $CleanupSnapshotDocument `
        -ExpectedClassification "INVENTORY" `
        -Context "Governed worker-plan build-import inventory"
}

function Assert-MrieCommandStreamCapture {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Capture,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $Capture `
        -ExpectedKeys @("exceeded_limit", "sha256", "tail_base64", "tail_bytes", "total_bytes") `
        -Context $Context
    if (
        -not (Test-MrieExactInteger -Value $Capture.total_bytes) -or
        [int64]$Capture.total_bytes -lt 0 -or
        [int64]$Capture.total_bytes -gt 16777216 -or
        -not (Test-MrieExactInteger -Value $Capture.tail_bytes) -or
        [int64]$Capture.tail_bytes -lt 0 -or
        [int64]$Capture.tail_bytes -gt 1024 -or
        [int64]$Capture.tail_bytes -ne [Math]::Min([int64]$Capture.total_bytes, [int64]1024) -or
        [string]$Capture.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $Capture.exceeded_limit -isnot [bool]
    ) {
        throw "$Context has invalid bounded-capture arithmetic."
    }
    try {
        $tailBytes = [Convert]::FromBase64String([string]$Capture.tail_base64)
    }
    catch {
        throw "$Context does not contain canonical Base64 tail evidence."
    }
    if (
        $tailBytes.Length -ne [int64]$Capture.tail_bytes -or
        [Convert]::ToBase64String($tailBytes) -cne [string]$Capture.tail_base64 -or
        ($Capture.exceeded_limit -and [int64]$Capture.total_bytes -ne 16777216) -or
        (
            [int64]$Capture.total_bytes -eq [int64]$Capture.tail_bytes -and
            (Get-BytesSha256 -Bytes $tailBytes) -cne [string]$Capture.sha256
        )
    ) {
        throw "$Context bounded-capture evidence is internally inconsistent."
    }
}

function Get-MrieCommandEvidenceValidation {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Reference,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [int]$Ordinal,

        [Parameter(Mandatory = $true)]
        [int]$CommandCount,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Registry,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupSnapshotDocument
    )

    $commandRelativePath = $RunRelativePath + ("/evidence/artifacts/command-{0:D2}.json" -f $Ordinal)
    $invocationRelativePath = (
        $RunRelativePath + ("/evidence/artifacts/command-{0:D2}-invocation.json" -f $Ordinal)
    )
    if (
        $Reference.path -cne $commandRelativePath -or
        -not $Registry.Contains($commandRelativePath) -or
        -not $Registry.Contains($invocationRelativePath)
    ) {
        throw "Governed command $Ordinal lost its exact contiguous reservation binding."
    }
    Assert-MrieApplicationCapacityPolicy `
        -Policy $Reference.application_capacity `
        -Context "Governed command $Ordinal reference"
    $commandReference = [ordered]@{
        bytes = $Reference.bytes
        path = $Reference.path
        sha256 = $Reference.sha256
    }
    $commandRead = Read-MrieCanonicalJsonReference `
        -Reference $commandReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes ([int64]32768) `
        -Context "Governed command $Ordinal evidence"
    Assert-MrieCleanupSnapshotReference `
        -Reference $commandReference `
        -CleanupSnapshotDocument $CleanupSnapshotDocument `
        -ExpectedClassification "COMMAND" `
        -Context "Governed command $Ordinal evidence"
    $document = $commandRead.document
    $baseKeys = @(
        "active_processes_after", "application_capacity", "cancellation_grace_milliseconds",
        "capture_status", "classification", "completed_at_utc",
        "elapsed_monotonic_milliseconds", "exit_code", "inherited_handle_policy_confirmed",
        "invocation_identity", "job_evidence", "job_limits_confirmed",
        "job_membership_confirmed", "process_tree_empty", "process_tree_status", "started_at_utc",
        "stage_budget_milliseconds", "stderr", "stdout", "terminal_evidence_grace_milliseconds",
        "termination_reason"
    ) + @(
        "accepted_data_access", "assurance_profile", "atomic_filesystem_capacity_enforcement",
        "clean_environment_proof", "filesystem_access_evidence", "filesystem_containment",
        "hermeticity", "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    $expectedKeys = if ($document.Contains("child_output_reservation")) {
        $baseKeys + @("child_output_reservation")
    }
    else {
        $baseKeys
    }
    Assert-MrieExactKeys `
        -Mapping $document `
        -ExpectedKeys $expectedKeys `
        -Context "Governed command $Ordinal document"
    Assert-MrieReducedAssurance `
        -Mapping $document `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context "Governed command $Ordinal document"
    Assert-MrieApplicationCapacityPolicy `
        -Policy $document.application_capacity `
        -Context "Governed command $Ordinal document"
    if (-not (Test-MrieCanonicalEqual `
        -Left $Reference.application_capacity `
        -Right $document.application_capacity
    )) {
        throw "Governed command $Ordinal capacity evidence drifted between reference and document."
    }
    $expectedExitCode = if ($Scenario -ceq "INJECT_FAILURE_AFTER_OUTPUT" -and $Ordinal -eq $CommandCount) {
        23
    }
    else {
        0
    }
    if (
        -not (Test-MrieExactInteger -Value $document.exit_code) -or
        [int64]$document.exit_code -ne $expectedExitCode -or
        $document.classification -cne "EXITED" -or
        $null -ne $document.termination_reason -or
        $document.capture_status -cne "COMPLETE" -or
        $document.process_tree_status -cne "EMPTY" -or
        -not (Test-MrieExactBoolean -Value $document.process_tree_empty -Expected $true) -or
        -not (Test-MrieExactInteger -Value $document.active_processes_after) -or
        [int64]$document.active_processes_after -ne 0 -or
        -not (Test-MrieExactBoolean `
            -Value $document.job_membership_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $document.job_limits_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $document.inherited_handle_policy_confirmed -Expected $true)
    ) {
        throw "Governed command $Ordinal did not preserve its exact successful Job outcome."
    }
    Assert-MrieCommandStreamCapture `
        -Capture $document.stdout `
        -Context "Governed command $Ordinal stdout"
    Assert-MrieCommandStreamCapture `
        -Capture $document.stderr `
        -Context "Governed command $Ordinal stderr"
    if ($document.stdout.exceeded_limit -or $document.stderr.exceeded_limit) {
        throw "Governed command $Ordinal exceeded its bounded output allowance."
    }

    if (
        [string]$document.started_at_utc -cnotmatch
            '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$' -or
        [string]$document.completed_at_utc -cnotmatch
            '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$'
    ) {
        throw "Governed command $Ordinal has invalid UTC timing evidence."
    }
    $startedAt = [DateTimeOffset]::MinValue
    $completedAt = [DateTimeOffset]::MinValue
    $dateStyle = [Globalization.DateTimeStyles]::AssumeUniversal -bor
        [Globalization.DateTimeStyles]::AdjustToUniversal
    if (
        -not [DateTimeOffset]::TryParse(
            [string]$document.started_at_utc,
            [Globalization.CultureInfo]::InvariantCulture,
            $dateStyle,
            [ref]$startedAt
        ) -or
        -not [DateTimeOffset]::TryParse(
            [string]$document.completed_at_utc,
            [Globalization.CultureInfo]::InvariantCulture,
            $dateStyle,
            [ref]$completedAt
        ) -or
        $completedAt -lt $startedAt -or
        -not (Test-MrieExactInteger -Value $document.elapsed_monotonic_milliseconds) -or
        [int64]$document.elapsed_monotonic_milliseconds -lt 0 -or
        -not (Test-MrieExactInteger -Value $document.stage_budget_milliseconds) -or
        [int64]$document.stage_budget_milliseconds -lt 1 -or
        [int64]$document.stage_budget_milliseconds -gt 1800000 -or
        -not (Test-MrieExactInteger -Value $document.cancellation_grace_milliseconds) -or
        [int64]$document.cancellation_grace_milliseconds -ne 30000 -or
        -not (Test-MrieExactInteger -Value $document.terminal_evidence_grace_milliseconds) -or
        [int64]$document.terminal_evidence_grace_milliseconds -ne 10000 -or
        [int64]$document.elapsed_monotonic_milliseconds -gt
            ([int64]$document.stage_budget_milliseconds + 40000)
    ) {
        throw "Governed command $Ordinal timing or grace evidence drifted."
    }

    $job = $document.job_evidence
    Assert-MrieExactKeys `
        -Mapping $job `
        -ExpectedKeys @(
            "accounting", "atomic_assignment_configured", "cancellation_disposition",
            "final_empty_confirmed", "job_created", "queried_exact_limits",
            "root_membership_confirmed", "termination_disposition"
        ) `
        -Context "Governed command $Ordinal Job evidence"
    Assert-MrieExactKeys `
        -Mapping $job.queried_exact_limits `
        -ExpectedKeys @("active_process_limit", "limit_flags") `
        -Context "Governed command $Ordinal queried Job limits"
    $accounting = $job.accounting
    Assert-MrieExactKeys `
        -Mapping $accounting `
        -ExpectedKeys @(
            "active_processes", "total_descendants_created", "total_processes",
            "total_terminated_processes"
        ) `
        -Context "Governed command $Ordinal Job accounting"
    foreach ($key in $accounting.Keys) {
        if (-not (Test-MrieExactInteger -Value $accounting[$key]) -or [int64]$accounting[$key] -lt 0) {
            throw "Governed command $Ordinal Job accounting is invalid."
        }
    }
    if (
        -not (Test-MrieExactBoolean -Value $job.job_created -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $job.atomic_assignment_configured -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.root_membership_confirmed -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $job.final_empty_confirmed -Expected $true) -or
        $job.cancellation_disposition -cne "NOT_REQUESTED" -or
        $job.termination_disposition -cne "NATURAL_EXIT_AND_JOB_EMPTY" -or
        -not (Test-MrieExactInteger -Value $job.queried_exact_limits.limit_flags) -or
        [int64]$job.queried_exact_limits.limit_flags -ne 8200 -or
        -not (Test-MrieExactInteger -Value $job.queried_exact_limits.active_process_limit) -or
        [int64]$job.queried_exact_limits.active_process_limit -ne 16 -or
        [int64]$accounting.active_processes -ne 0 -or
        [int64]$accounting.total_processes -lt 1 -or
        [int64]$accounting.total_descendants_created -ne
            ([int64]$accounting.total_processes - 1) -or
        [int64]$accounting.total_terminated_processes -gt [int64]$accounting.total_processes
    ) {
        throw "Governed command $Ordinal Job evidence is not terminal-safe."
    }

    $invocation = $document.invocation_identity
    Assert-MrieExactKeys `
        -Mapping $invocation `
        -ExpectedKeys @("argv", "environment", "executable", "projection", "working_directory") `
        -Context "Governed command $Ordinal invocation identity"
    Assert-MrieExactKeys `
        -Mapping $invocation.projection `
        -ExpectedKeys @("bytes", "path", "schema_version", "sha256") `
        -Context "Governed command $Ordinal invocation projection reference"
    if (
        $invocation.projection.schema_version -cne
            "mrie.phase3d_command_invocation_projection.v1" -or
        $invocation.projection.path -cne $invocationRelativePath
    ) {
        throw "Governed command $Ordinal invocation projection path drifted."
    }
    $invocationReference = [ordered]@{
        bytes = $invocation.projection.bytes
        path = $invocation.projection.path
        sha256 = $invocation.projection.sha256
    }
    $invocationRead = Read-MrieCanonicalJsonReference `
        -Reference $invocationReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes ([int64]131072) `
        -Context "Governed command $Ordinal invocation projection"
    Assert-MrieCleanupSnapshotReference `
        -Reference $invocationReference `
        -CleanupSnapshotDocument $CleanupSnapshotDocument `
        -ExpectedClassification "COMMAND" `
        -Context "Governed command $Ordinal invocation projection"
    $projection = $invocationRead.document
    Assert-MrieExactKeys `
        -Mapping $projection `
        -ExpectedKeys @("argv", "environment", "schema_version") `
        -Context "Governed command $Ordinal invocation projection"
    if (
        $projection.schema_version -cne "mrie.phase3d_command_invocation_projection.v1" -or
        $projection.argv -isnot [System.Collections.IList] -or
        $projection.environment -isnot [System.Collections.IList]
    ) {
        throw "Governed command $Ordinal invocation projection schema drifted."
    }

    Assert-MrieExactKeys `
        -Mapping $invocation.argv `
        -ExpectedKeys @("argument_count", "canonical_bytes", "sha256") `
        -Context "Governed command $Ordinal argument identity"
    $arguments = @($projection.argv)
    if ($arguments.Count -lt 1) {
        throw "Governed command $Ordinal argument projection is empty."
    }
    foreach ($argument in $arguments) {
        if (
            $argument -isnot [string] -or
            [string]::IsNullOrEmpty([string]$argument) -or
            ([string]$argument).Contains([char]0)
        ) {
            throw "Governed command $Ordinal argument projection is invalid."
        }
    }
    $argumentBytes = Get-CanonicalJsonBytes -Value $arguments -AsArray
    if (
        -not (Test-MrieExactInteger -Value $invocation.argv.argument_count) -or
        [int64]$invocation.argv.argument_count -ne $arguments.Count -or
        -not (Test-MrieExactInteger -Value $invocation.argv.canonical_bytes) -or
        [int64]$invocation.argv.canonical_bytes -ne $argumentBytes.Length -or
        [string]$invocation.argv.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $invocation.argv.sha256 -cne (Get-BytesSha256 -Bytes $argumentBytes)
    ) {
        throw "Governed command $Ordinal argument identity drifted."
    }

    Assert-MrieExactKeys `
        -Mapping $invocation.environment `
        -ExpectedKeys @("canonical_bytes", "entry_count", "sha256") `
        -Context "Governed command $Ordinal environment identity"
    $environmentEntries = @($projection.environment)
    $environmentNames = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::OrdinalIgnoreCase
    )
    $priorEnvironmentName = $null
    foreach ($entry in $environmentEntries) {
        Assert-MrieExactKeys `
            -Mapping $entry `
            -ExpectedKeys @("name", "value_sha256", "value_utf8_bytes") `
            -Context "Governed command $Ordinal environment entry"
        $entryName = [string]$entry.name
        if (
            [string]::IsNullOrEmpty($entryName) -or
            $entryName.Contains("=") -or
            $entryName.Contains([char]0) -or
            -not $environmentNames.Add($entryName) -or
            -not (Test-MrieExactInteger -Value $entry.value_utf8_bytes) -or
            [int64]$entry.value_utf8_bytes -lt 0 -or
            [string]$entry.value_sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "Governed command $Ordinal environment entry is invalid."
        }
        if ($null -ne $priorEnvironmentName) {
            $foldedComparison = [string]::Compare(
                $priorEnvironmentName,
                $entryName,
                [StringComparison]::OrdinalIgnoreCase
            )
            if (
                $foldedComparison -gt 0 -or
                (
                    $foldedComparison -eq 0 -and
                    [string]::CompareOrdinal($priorEnvironmentName, $entryName) -ge 0
                )
            ) {
                throw "Governed command $Ordinal environment projection is not exactly ordered."
            }
        }
        $priorEnvironmentName = $entryName
    }
    $environmentBytes = Get-CanonicalJsonBytes -Value $environmentEntries -AsArray
    if (
        -not (Test-MrieExactInteger -Value $invocation.environment.entry_count) -or
        [int64]$invocation.environment.entry_count -ne $environmentEntries.Count -or
        -not (Test-MrieExactInteger -Value $invocation.environment.canonical_bytes) -or
        [int64]$invocation.environment.canonical_bytes -ne $environmentBytes.Length -or
        [string]$invocation.environment.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $invocation.environment.sha256 -cne (Get-BytesSha256 -Bytes $environmentBytes)
    ) {
        throw "Governed command $Ordinal environment identity drifted."
    }

    $executable = $invocation.executable
    Assert-MrieExactKeys `
        -Mapping $executable `
        -ExpectedKeys @(
            "bytes", "content_sha256", "external_runtime_closure_identity", "file_index",
            "link_count", "path", "volume_serial"
        ) `
        -Context "Governed command $Ordinal executable identity"
    foreach ($key in @("bytes", "file_index", "link_count", "volume_serial")) {
        if (-not (Test-MrieExactInteger -Value $executable[$key]) -or [int64]$executable[$key] -lt 0) {
            throw "Governed command $Ordinal executable identity is invalid."
        }
    }
    if ([int64]$executable.bytes -lt 1 -or [int64]$executable.link_count -lt 1) {
        throw "Governed command $Ordinal executable identity is invalid."
    }
    $executablePath = [IO.Path]::GetFullPath([string]$executable.path)
    $projectRootFull = [IO.Path]::GetFullPath($ProjectRoot).TrimEnd('\')
    $isProjectLocalExecutable = (
        $executablePath.StartsWith(
            $projectRootFull + "\",
            [StringComparison]::OrdinalIgnoreCase
        )
    )
    $isExactGitExecutable = $executablePath.Equals(
        "C:\Program Files\Git\cmd\git.exe",
        [StringComparison]::OrdinalIgnoreCase
    )
    $isExactPowerShellExecutable = $executablePath.Equals(
        $powerShellPath,
        [StringComparison]::OrdinalIgnoreCase
    )
    if (
        (
            -not $isProjectLocalExecutable -and
            -not $isExactGitExecutable -and
            -not $isExactPowerShellExecutable
        ) -or
        (
            ($isProjectLocalExecutable -or $isExactPowerShellExecutable) -and
            (
                [string]$executable.content_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
                $null -ne $executable.external_runtime_closure_identity
            )
        ) -or
        (
            $isExactGitExecutable -and
            (
                $executable.content_sha256 -cne "TRUSTED_HOST_GIT_CLOSURE__CONTENT_NOT_READ" -or
                $executable.external_runtime_closure_identity -isnot [string] -or
                [string]::IsNullOrEmpty([string]$executable.external_runtime_closure_identity)
            )
        )
    ) {
        throw "Governed command $Ordinal executable escaped its exact trusted boundary."
    }
    try {
        $argvZeroPath = [IO.Path]::GetFullPath([string]$arguments[0])
    }
    catch {
        throw "Governed command $Ordinal argv[0] is not an exact executable path."
    }
    if (-not $argvZeroPath.Equals($executablePath, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Governed command $Ordinal argv[0] does not bind its executable identity."
    }
    if (
        ($Ordinal -le 8 -and -not $isExactGitExecutable) -or
        ($Ordinal -in @(9, 11) -and -not $isExactPowerShellExecutable) -or
        ($Ordinal -in @(10, 12) -and -not $isProjectLocalExecutable)
    ) {
        throw "Governed command $Ordinal executable does not match its exact ordinal contract."
    }

    $workingDirectory = $invocation.working_directory
    Assert-MrieExactKeys `
        -Mapping $workingDirectory `
        -ExpectedKeys @("device", "inode", "path") `
        -Context "Governed command $Ordinal working-directory identity"
    $workingDirectoryPath = [IO.Path]::GetFullPath([string]$workingDirectory.path)
    if (
        -not (Test-MrieExactInteger -Value $workingDirectory.device) -or
        [int64]$workingDirectory.device -lt 0 -or
        -not (Test-MrieExactInteger -Value $workingDirectory.inode) -or
        [int64]$workingDirectory.inode -lt 0 -or
        (
            -not $workingDirectoryPath.Equals(
                $projectRootFull,
                [StringComparison]::OrdinalIgnoreCase
            ) -and
            -not $workingDirectoryPath.StartsWith(
                $projectRootFull + "\",
                [StringComparison]::OrdinalIgnoreCase
            )
        )
    ) {
        throw "Governed command $Ordinal working directory escaped the project root."
    }

    $childLabel = $null
    if ($document.Contains("child_output_reservation")) {
        $child = $document.child_output_reservation
        Assert-MrieExactKeys `
            -Mapping $child `
            -ExpectedKeys @(
                "label", "post_exit_observed", "prelaunch_reserved", "reservation_refunded",
                "within_prelaunch_reservation"
            ) `
            -Context "Governed command $Ordinal child-output reservation"
        $childLabel = [string]$child.label
        $expectedChildReservation = if ($childLabel -ceq "git-archive-000") {
            [ordered]@{ file_count = 1; directory_count = 0; total_bytes = 67108864 }
        }
        elseif ($childLabel -ceq "wheel-build-001") {
            [ordered]@{ file_count = 64; directory_count = 32; total_bytes = 67108864 }
        }
        else {
            throw "Governed command $Ordinal has an unauthorized child-output reservation."
        }
        foreach ($side in @("prelaunch_reserved", "post_exit_observed")) {
            $values = $child[$side]
            Assert-MrieExactKeys `
                -Mapping $values `
                -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
                -Context "Governed command $Ordinal child-output $side"
            foreach ($key in $expectedChildReservation.Keys) {
                if (-not (Test-MrieExactInteger -Value $values[$key]) -or [int64]$values[$key] -lt 0) {
                    throw "Governed command $Ordinal child-output $side is invalid."
                }
            }
        }
        foreach ($key in $expectedChildReservation.Keys) {
            if (
                [int64]$child.prelaunch_reserved[$key] -ne
                    [int64]$expectedChildReservation[$key] -or
                [int64]$child.post_exit_observed[$key] -gt
                    [int64]$child.prelaunch_reserved[$key]
            ) {
                throw "Governed command $Ordinal child-output reservation arithmetic drifted."
            }
        }
        if (
            -not (Test-MrieExactBoolean `
                -Value $child.within_prelaunch_reservation -Expected $true) -or
            -not (Test-MrieExactBoolean -Value $child.reservation_refunded -Expected $false)
        ) {
            throw "Governed command $Ordinal child-output reservation disposition drifted."
        }
    }
    $expectedChildLabel = if ($Ordinal -eq 8) {
        "git-archive-000"
    }
    elseif ($Ordinal -eq 10) {
        "wheel-build-001"
    }
    else {
        $null
    }
    if (
        ($null -eq $expectedChildLabel -and $null -ne $childLabel) -or
        ($null -ne $expectedChildLabel -and $childLabel -cne $expectedChildLabel)
    ) {
        throw "Governed command $Ordinal child-output label drifted from its exact ordinal."
    }

    return [ordered]@{
        child_output_label = $childLabel
        document = $document
        executable_identity = $executable
        invocation_projection = $projection
    }
}

function Assert-MrieCleanupSnapshotReference {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Reference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupSnapshotDocument,

        [Parameter(Mandatory = $true)]
        [string]$ExpectedClassification,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $matches = @(
        @($CleanupSnapshotDocument.reserved_objects) | Where-Object {
            $_ -is [System.Collections.IDictionary] -and
            $_.path -ceq [string]$Reference.path
        }
    )
    if (
        $matches.Count -ne 1 -or
        $matches[0].state -cne "PRESENT" -or
        $matches[0].type -cne "FILE" -or
        $matches[0].classification -cne $ExpectedClassification -or
        -not (Test-MrieExactInteger -Value $matches[0].bytes) -or
        -not (Test-MrieExactInteger -Value $Reference.bytes) -or
        [int64]$matches[0].bytes -ne [int64]$Reference.bytes -or
        [string]$matches[0].sha256 -cne [string]$Reference.sha256
    ) {
        throw "$Context is not the exact present cleanup-census reservation."
    }
}

function Get-MrieApplicationCapacityEvidenceValidation {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Reference,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Registry,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CleanupSnapshotReference,

        [Parameter(Mandatory = $true)]
        [string]$ReservationSha256
    )

    $capacityPath = $RunRelativePath + "/evidence/artifacts/application-capacity.json"
    if (
        $Reference.path -cne $capacityPath -or
        -not $Registry.Contains($capacityPath) -or
        $Registry[$capacityPath].classification -cne "CAPACITY" -or
        [int64]$Registry[$capacityPath].maximum_bytes -ne 8388608
    ) {
        throw "The application-capacity evidence reference escaped its exact reservation."
    }
    $read = Read-MrieCanonicalJsonReference `
        -Reference $Reference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes 8388608 `
        -Context "Application-capacity evidence"
    $document = $read.document
    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    Assert-MrieExactKeys `
        -Mapping $document `
        -ExpectedKeys (@(
            "configured_budgets", "cumulative_ledger", "cutoff",
            "detailed_evidence_capacity", "enforcement", "normalized_pre_tail_inventory",
            "observed_run_namespace_cutoff", "phase", "post_cutoff_tail",
            "reproduction_id", "reservation_sha256", "scenario", "schema_version",
            "transaction_prefix", "wrapper_finalization_reservation"
        ) + $reducedKeys) `
        -Context "Application-capacity evidence"
    Assert-MrieReducedAssurance `
        -Mapping $document `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Application-capacity evidence"
    if (
        $document.schema_version -cne "mrie.phase3d_application_capacity_evidence.v1" -or
        $document.phase -cne "CLEANUP_CUTOFF" -or
        $document.reproduction_id -cne $ReproductionId -or
        $document.scenario -cne $Scenario -or
        $document.reservation_sha256 -cne $ReservationSha256 -or
        $document.enforcement -cne "APPLICATION_PRE_OPERATION_CHECKS" -or
        -not (Test-MrieExactBoolean `
            -Value $document.atomic_filesystem_capacity_enforcement -Expected $false) -or
        -not (Test-MrieExactInteger `
            -Value $document.detailed_evidence_capacity.maximum_final_files) -or
        -not (Test-MrieExactInteger `
            -Value $document.detailed_evidence_capacity.reserved_final_files) -or
        -not (Test-MrieCanonicalEqual `
            -Left $document.detailed_evidence_capacity `
            -Right ([ordered]@{
                maximum_final_files = 128
                reserved_final_files = 128
                scope = "RULE80_CREATE_ONCE_ARTIFACT_FINALS_ONLY"
            })) -or
        -not (Test-MrieExactInteger `
            -Value $document.wrapper_finalization_reservation.reserved_pending_paths) -or
        -not (Test-MrieCanonicalEqual `
            -Left $document.wrapper_finalization_reservation `
            -Right ([ordered]@{
                reserved_pending_paths = 1
                scope = "RUN_ROOT_WRAPPER_FINALIZATION_ONLY__NOT_DETAILED_ARTIFACT_CAP"
            })) -or
        -not (Test-MrieExactBoolean `
            -Value $document.cutoff.self_identity_included -Expected $false) -or
        -not (Test-MrieCanonicalEqual `
            -Left $document.cutoff `
            -Right ([ordered]@{
                capture_point = "CLEANUP_CUTOFF_WITH_EXACT_FIXED_TAIL_STATE_CENSUS"
                self_identity_included = $false
                self_path = $capacityPath
            }))
    ) {
        throw "The application-capacity evidence identity or cutoff drifted."
    }
    Assert-MrieApplicationCapacityPolicy `
        -Policy ([ordered]@{
            configured_budgets = $document.configured_budgets
            enforcement = $document.enforcement
            atomic_filesystem_capacity_enforcement = (
                $document.atomic_filesystem_capacity_enforcement
            )
        }) `
        -Context "Application-capacity evidence"
    Assert-MrieInventoryRow `
        -Row $document.observed_run_namespace_cutoff `
        -Context "Application-capacity observed cutoff"
    Assert-MrieInventoryRow `
        -Row $document.normalized_pre_tail_inventory `
        -Context "Application-capacity normalized pre-tail inventory"

    $tailLeafNames = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($name in @(
        "application-capacity.json", "coordinator-evidence.json", "namespace-cleanup.json",
        "transaction-040-cleanup.json", "transaction-050-terminal-ready.json",
        "coordinator-terminal.json", "terminal.json", "terminal.json.pending"
    )) {
        $null = $tailLeafNames.Add($name)
    }
    for ($ordinal = 900; $ordinal -le 907; $ordinal += 1) {
        $null = $tailLeafNames.Add("namespace-recovery-$ordinal.json")
        $null = $tailLeafNames.Add("transaction-$ordinal-fail-closed.json")
    }
    $expectedTailReservations = @(
        Get-MrieExpectedEvidenceReservations -RunRelativePath $RunRelativePath |
            Where-Object { $tailLeafNames.Contains([string]$_.path.Split('/')[-1]) }
    )
    $tail = $document.post_cutoff_tail
    if ($tail -isnot [System.Collections.IDictionary]) {
        throw "The application-capacity post-cutoff tail is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $tail `
        -ExpectedKeys @("policy", "reservations", "states_at_cutoff") `
        -Context "Application-capacity post-cutoff tail"
    if (
        $tail.reservations -isnot [System.Collections.IList] -or
        $tail.states_at_cutoff -isnot [System.Collections.IList] -or
        $tail.policy -cne "EXACT_RESERVED_CREATE_ONCE_FILES_ONLY__NO_NEW_DIRECTORIES" -or
        -not (Test-MrieCanonicalEqual `
            -Left @($tail.reservations) `
            -Right $expectedTailReservations)
    ) {
        throw "The application-capacity post-cutoff tail reservation set drifted."
    }
    $tailStates = @($tail.states_at_cutoff)
    if ($tailStates.Count -ne $expectedTailReservations.Count) {
        throw "The application-capacity post-cutoff tail state count drifted."
    }
    for ($index = 0; $index -lt $tailStates.Count; $index += 1) {
        $state = $tailStates[$index]
        $reservation = $expectedTailReservations[$index]
        if ($state -isnot [System.Collections.IDictionary]) {
            throw "An application-capacity post-cutoff tail state is invalid."
        }
        if (
            $state.path -isnot [string] -or
            $state.classification -isnot [string] -or
            $state.publication -isnot [string] -or
            -not (Test-MrieExactInteger -Value $state.maximum_bytes) -or
            [int64]$state.maximum_bytes -ne [int64]$reservation.maximum_bytes
        ) {
            throw "An application-capacity tail reservation lost its exact JSON scalar types."
        }
        foreach ($key in @("path", "maximum_bytes", "classification", "publication")) {
            if ($state[$key] -cne $reservation[$key]) {
                throw "An application-capacity post-cutoff tail state lost its reservation."
            }
        }
        if ($state.state -ceq "ABSENT") {
            Assert-MrieExactKeys `
                -Mapping $state `
                -ExpectedKeys @(
                    "classification", "maximum_bytes", "path", "publication", "state", "type"
                ) `
                -Context "Absent application-capacity tail state"
            if ($state.type -cne "ABSENT") {
                throw "An absent application-capacity tail state has an invalid type."
            }
            continue
        }
        Assert-MrieExactKeys `
            -Mapping $state `
            -ExpectedKeys @(
                "bytes", "classification", "device", "inode", "maximum_bytes", "path",
                "publication", "sha256", "state", "type"
            ) `
            -Context "Present application-capacity tail state"
        if (
            $state.state -cne "PRESENT" -or
            $state.type -cne "FILE" -or
            -not (Test-MrieExactInteger -Value $state.bytes) -or
            [int64]$state.bytes -lt 0 -or
            [int64]$state.bytes -gt [int64]$reservation.maximum_bytes -or
            -not (Test-MrieExactInteger -Value $state.device) -or
            -not (Test-MrieExactInteger -Value $state.inode) -or
            [string]$state.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A present application-capacity tail state is malformed."
        }
    }
    $cleanupSnapshotPath = $RunRelativePath + "/evidence/artifacts/namespace-cleanup.json"
    foreach ($state in $tailStates) {
        if ([string]$state.path -ceq $cleanupSnapshotPath) {
            if (
                $state.state -cne "PRESENT" -or
                $state.type -cne "FILE" -or
                $CleanupSnapshotReference.path -cne $cleanupSnapshotPath -or
                [int64]$state.bytes -ne [int64]$CleanupSnapshotReference.bytes -or
                [string]$state.sha256 -cne [string]$CleanupSnapshotReference.sha256
            ) {
                throw "The capacity cutoff lost the exact published cleanup-census identity."
            }
        }
        elseif ($state.state -cne "ABSENT" -or $state.type -cne "ABSENT") {
            throw "A post-capacity create-once object appeared before its exact cutoff."
        }
    }

    $ledger = $document.cumulative_ledger
    if ($ledger -isnot [System.Collections.IDictionary]) {
        throw "The application-capacity cumulative ledger is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $ledger `
        -ExpectedKeys @(
            "atomic_filesystem_capacity_enforcement", "child_namespace_reservations",
            "directory_count", "file_count", "parent_handoff_sealed",
            "parent_post_handoff_capacity_remaining", "reservation_scope",
            "reservation_semantics", "reserved_directories", "reserved_files",
            "reserved_path_base", "total_bytes"
        ) `
        -Context "Application-capacity cumulative ledger"
    $expectedRunAbsolute = (
        Join-Path $ProjectRoot ($RunRelativePath.Replace("/", "\"))
    ).Replace("\", "/")
    $expectedRootAbsolute = $ProjectRoot.Replace("\", "/")
    $remaining = $ledger.parent_post_handoff_capacity_remaining
    if ($remaining -isnot [System.Collections.IDictionary]) {
        throw "The application-capacity post-handoff remainder is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $remaining `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "Application-capacity post-handoff remainder"
    if (
        $ledger.reservation_scope -cne $expectedRunAbsolute -or
        $ledger.reserved_path_base -cne $expectedRootAbsolute -or
        $ledger.reservation_semantics -cne "CUMULATIVE_CONSERVATIVE_PRE_WRITE" -or
        -not (Test-MrieExactBoolean -Value $ledger.parent_handoff_sealed -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $ledger.atomic_filesystem_capacity_enforcement -Expected $false)
    ) {
        throw "The application-capacity cumulative ledger boundary drifted."
    }
    foreach ($key in @("file_count", "directory_count", "total_bytes")) {
        if (
            -not (Test-MrieExactInteger -Value $ledger[$key]) -or
            [int64]$ledger[$key] -lt 0 -or
            -not (Test-MrieExactInteger -Value $remaining[$key]) -or
            [int64]$remaining[$key] -lt 0
        ) {
            throw "The application-capacity cumulative ledger has a non-integer scalar."
        }
    }
    if (
        [int64]$remaining.file_count -gt 32 -or
        [int64]$remaining.directory_count -gt 8 -or
        [int64]$remaining.total_bytes -gt 2097152
    ) {
        throw "The application-capacity post-handoff remainder exceeds its exact reservation."
    }
    if (
        $ledger.reserved_files -isnot [System.Collections.IList] -or
        $ledger.reserved_directories -isnot [System.Collections.IList]
    ) {
        throw "The application-capacity cumulative ledger contains a non-array reservation set."
    }
    $fileRows = @($ledger.reserved_files)
    $fileBytes = [int64]0
    $priorPath = $null
    foreach ($row in $fileRows) {
        if ($row -isnot [System.Collections.IDictionary]) {
            throw "An application-capacity reserved-file row is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $row `
            -ExpectedKeys @("bytes", "path") `
            -Context "Application-capacity reserved-file row"
        $path = [string]$row.path
        if (
            -not (Test-MrieCanonicalRelativePath -Path $path) -or
            -not $path.StartsWith($RunRelativePath + "/", [StringComparison]::Ordinal) -or
            ($null -ne $priorPath -and [string]::CompareOrdinal($priorPath, $path) -ge 0) -or
            -not (Test-MrieExactInteger -Value $row.bytes) -or
            [int64]$row.bytes -lt 0
        ) {
            throw "An application-capacity reserved-file row is malformed or unordered."
        }
        $priorPath = $path
        $fileBytes += [int64]$row.bytes
    }
    $directoryRows = @($ledger.reserved_directories)
    $priorPath = $null
    foreach ($pathValue in $directoryRows) {
        $path = [string]$pathValue
        if (
            $pathValue -isnot [string] -or
            -not (Test-MrieCanonicalRelativePath -Path $path) -or
            -not (
                $path -ceq $RunRelativePath -or
                $path.StartsWith($RunRelativePath + "/", [StringComparison]::Ordinal) -or
                $RunRelativePath.StartsWith($path + "/", [StringComparison]::Ordinal)
            ) -or
            ($null -ne $priorPath -and [string]::CompareOrdinal($priorPath, $path) -ge 0)
        ) {
            throw "An application-capacity reserved-directory row is malformed or unordered."
        }
        $priorPath = $path
    }
    $children = $ledger.child_namespace_reservations
    if ($children -isnot [System.Collections.IDictionary]) {
        throw "The application-capacity child reservation ledger is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $children `
        -ExpectedKeys @("git-archive-000", "wheel-build-001") `
        -Context "Application-capacity child reservations"
    $expectedChildren = [ordered]@{
        "git-archive-000" = [ordered]@{
            file_count = 1; directory_count = 0; total_bytes = 67108864
        }
        "wheel-build-001" = [ordered]@{
            file_count = 64; directory_count = 32; total_bytes = 67108864
        }
    }
    foreach ($childLabel in $expectedChildren.Keys) {
        $child = $children[$childLabel]
        if ($child -isnot [System.Collections.IDictionary]) {
            throw "An application-capacity child reservation is not an object."
        }
        foreach ($key in @("file_count", "directory_count", "total_bytes")) {
            if (
                -not (Test-MrieExactInteger -Value $child[$key]) -or
                [int64]$child[$key] -ne [int64]$expectedChildren[$childLabel][$key]
            ) {
                throw "An application-capacity child reservation lost exact integer typing."
            }
        }
    }
    if (-not (Test-MrieCanonicalEqual -Left $children -Right $expectedChildren)) {
        throw "The application-capacity child reservations drifted."
    }
    $expectedFileCount = $fileRows.Count + 65
    $expectedDirectoryCount = $directoryRows.Count + 32
    $expectedTotalBytes = $fileBytes + 134217728
    if (
        [int64]$ledger.file_count -ne $expectedFileCount -or
        [int64]$ledger.directory_count -ne $expectedDirectoryCount -or
        [int64]$ledger.total_bytes -ne $expectedTotalBytes -or
        [int64]$ledger.file_count -gt 20000 -or
        [int64]$ledger.directory_count -gt 20000 -or
        [int64]$ledger.total_bytes -gt 536870912
    ) {
        throw "The application-capacity cumulative ledger arithmetic drifted."
    }
    $expectedWorkerPlanHandoff = [ordered]@{
        directory_count = [int64]$ledger.directory_count + [int64]$remaining.directory_count
        file_count = [int64]$ledger.file_count + [int64]$remaining.file_count
        total_bytes = [int64]$ledger.total_bytes + [int64]$remaining.total_bytes
    }
    if (
        [int64]$expectedWorkerPlanHandoff.directory_count -gt 20000 -or
        [int64]$expectedWorkerPlanHandoff.file_count -gt 20000 -or
        [int64]$expectedWorkerPlanHandoff.total_bytes -gt 536870912
    ) {
        throw "The reconstructed worker-plan capacity handoff exceeds its exact budget."
    }
    return [ordered]@{
        document = $document
        expected_worker_plan_handoff = $expectedWorkerPlanHandoff
        reference = $Reference
        tail_reservations = $expectedTailReservations
        tail_states = $tailStates
    }
}

function Get-MrieAuthorizedPreparationPaths {
    return [string[]]@(
        "README.md",
        "docs/CURRENT_PHASE.md",
        "docs/PHASE_3D_PROJECT_LOCAL_RUNTIME_IMPLEMENTATION_FREEZE.md",
        "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md",
        "docs/PHASE_3D_TRUSTED_SYNTHETIC_REHEARSAL_ASSURANCE_REVISION.md",
        "docs/PROJECT_COMPLETION_PLAN.md",
        "docs/PROJECT_MEMORY.md",
        "docs/ROADMAP.md",
        "docs/manifests/phase3_closure_candidate_rejection.md",
        "docs/timeline/PROJECT_TIMELINE.md",
        "scripts/check.ps1",
        "scripts/phase3_silver_reproduction.py",
        "scripts/reproduce_phase3_silver.ps1",
        "src/mrie/doctor.py",
        "tests/test_cli.py",
        "tests/test_doctor.py",
        "tests/test_ir_s1_synthetic_gate.py",
        "tests/test_phase3_silver_reproduction_entry.py"
    )
}

function Assert-MrieCoordinatorIdentities {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Identities,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot
    )

    Assert-MrieExactKeys `
        -Mapping $Identities `
        -ExpectedKeys @(
            "accepted_silver_manifest_sha256", "accepted_silver_partition_sha256",
            "accepted_silver_record_count", "accepted_silver_snapshot_id", "authorized_root",
            "dependency_lock_sha256", "phase3_specification_sha256",
            "raw_snapshot_id", "raw_snapshot_manifest_sha256"
        ) `
        -Context "Coordinator execution identities"
    if (
        $Identities.authorized_root -cne $ProjectRoot -or
        $Identities.dependency_lock_sha256 -cne
            "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E" -or
        $Identities.phase3_specification_sha256 -cne
            "2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112" -or
        $Identities.raw_snapshot_id -cne
            "snapshot-c3b-20260828-20260831t023624z-8bcd4e003943" -or
        $Identities.raw_snapshot_manifest_sha256 -cne
            "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1" -or
        $Identities.accepted_silver_snapshot_id -cne
            "silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943" -or
        $Identities.accepted_silver_manifest_sha256 -cne
            "0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986" -or
        $Identities.accepted_silver_partition_sha256 -cne
            "C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222" -or
        -not (Test-MrieExactInteger -Value $Identities.accepted_silver_record_count) -or
        [int64]$Identities.accepted_silver_record_count -ne 45729
    ) {
        throw "The coordinator execution identities drifted from the exact accepted constants."
    }
}

function Assert-MrieStaticIdentityVerification {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Verification
    )

    Assert-MrieExactKeys `
        -Mapping $Verification `
        -ExpectedKeys @(
            "accepted_silver_manifest_expected_sha256",
            "accepted_silver_partition_expected_sha256", "accepted_silver_record_count",
            "dependency_lock", "phase3_specification", "raw_snapshot_manifest_expected_sha256"
        ) `
        -Context "Coordinator static identity verification"
    foreach ($name in @("dependency_lock", "phase3_specification")) {
        if ($Verification[$name] -isnot [System.Collections.IDictionary]) {
            throw "The coordinator static identity '$name' is not an exact mapping."
        }
        Assert-MrieExactKeys `
            -Mapping $Verification[$name] `
            -ExpectedKeys @("bytes", "sha256") `
            -Context "Coordinator static identity $name"
    }
    if (
        -not (Test-MrieExactInteger -Value $Verification.dependency_lock.bytes) -or
        [int64]$Verification.dependency_lock.bytes -ne 133394 -or
        $Verification.dependency_lock.sha256 -cne
            "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E" -or
        -not (Test-MrieExactInteger -Value $Verification.phase3_specification.bytes) -or
        [int64]$Verification.phase3_specification.bytes -ne 18560 -or
        $Verification.phase3_specification.sha256 -cne
            "2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112" -or
        $Verification.raw_snapshot_manifest_expected_sha256 -cne
            "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1" -or
        $Verification.accepted_silver_manifest_expected_sha256 -cne
            "0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986" -or
        $Verification.accepted_silver_partition_expected_sha256 -cne
            "C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222" -or
        -not (Test-MrieExactInteger -Value $Verification.accepted_silver_record_count) -or
        [int64]$Verification.accepted_silver_record_count -ne 45729
    ) {
        throw "The coordinator static identity verification drifted."
    }
}

function Assert-MrieExecutionBoundaries {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Boundaries,

        [Parameter(Mandatory = $true)]
        [string]$Scenario
    )

    Assert-MrieExactKeys `
        -Mapping $Boundaries `
        -ExpectedKeys @(
            "accepted_artifact_access", "accepted_artifact_content_access",
            "accepted_artifact_mutation", "accepted_runtime_guard_deadline",
            "canonical_venv_mutation", "cleanup_grace_seconds", "deadline_enforcement",
            "git_metadata_inspection", "gold_or_report_generation", "identity_assurance",
            "live_client_imported", "network_or_source_contact", "runtime_network_guard",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection",
            "terminal_evidence_grace_seconds", "whole_run_deadline_seconds"
        ) `
        -Context "Coordinator execution boundaries"
    if (
        $Boundaries.accepted_artifact_access -cne "NONE" -or
        $Boundaries.accepted_artifact_content_access -cne "NONE" -or
        $Boundaries.git_metadata_inspection -cne "GOVERNED_PROJECT_ROOT_ONLY" -or
        -not (Test-MrieExactBoolean -Value $Boundaries.live_client_imported -Expected $false) -or
        $Boundaries.network_or_source_contact -cne "NONE" -or
        $Boundaries.accepted_artifact_mutation -cne "PROHIBITED" -or
        $Boundaries.canonical_venv_mutation -cne "PROHIBITED" -or
        $Boundaries.gold_or_report_generation -cne "PROHIBITED" -or
        -not (Test-MrieExactInteger -Value $Boundaries.whole_run_deadline_seconds) -or
        [int64]$Boundaries.whole_run_deadline_seconds -ne 3600 -or
        $Boundaries.deadline_enforcement -cne "COOPERATIVE_BETWEEN_BOUNDED_OPERATIONS" -or
        $Boundaries.accepted_runtime_guard_deadline -cne
            "MONOTONIC_CHECKED_BEFORE_AND_AFTER__SYNCHRONOUS_CALL_NOT_PREEMPTED" -or
        -not (Test-MrieExactInteger -Value $Boundaries.cleanup_grace_seconds) -or
        [int64]$Boundaries.cleanup_grace_seconds -ne 30 -or
        -not (Test-MrieExactInteger -Value $Boundaries.terminal_evidence_grace_seconds) -or
        [int64]$Boundaries.terminal_evidence_grace_seconds -ne 10 -or
        $Boundaries.identity_assurance -cne "NOT_SEALED__DRIFT_DETECTION_ONLY" -or
        $Boundaries.same_account_concurrent_mutation_assumption -cne
            "ABSENT_DURING_GOVERNED_RUN" -or
        -not (Test-MrieExactBoolean `
            -Value $Boundaries.same_account_concurrent_mutation_protection -Expected $false) -or
        (
            $Scenario -ceq "SUCCESS" -and
            $Boundaries.runtime_network_guard -isnot [System.Collections.IDictionary]
        ) -or
        (
            $Scenario -cne "SUCCESS" -and
            $Boundaries.runtime_network_guard -cne "PENDING_FAIL_CLOSED"
        )
    ) {
        throw "The coordinator execution boundary contract drifted."
    }
}

function Assert-MrieDependencyRuntimeEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Evidence,

        [Parameter(Mandatory = $true)]
        [string]$Scenario
    )

    Assert-MrieExactKeys `
        -Mapping $Evidence `
        -ExpectedKeys @(
            "byte_total", "catchable_sigint_during_guard", "deadline_enforcement", "file_count",
            "guard_source", "guard_source_sha256", "identity_assurance", "inventory_sha256",
            "post_use_validation", "python_executable_sha256",
            "python_runtime_identity_sha256", "retained_handle_guard",
            "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "schema_version",
            "synchronous_guard_preemption"
        ) `
        -Context "Coordinator dependency runtime evidence"
    $expectedPostUse = if ($Scenario -ceq "SUCCESS") {
        "VALIDATED_AFTER_SUCCESS_PATH"
    }
    else {
        "VALIDATED_AFTER_FAIL_CLOSED_RUN"
    }
    if (
        $Evidence.schema_version -cne "mrie.ir_r1_dependency_runtime.v1" -or
        -not (Test-MrieExactInteger -Value $Evidence.file_count) -or
        [int64]$Evidence.file_count -ne 13809 -or
        -not (Test-MrieExactInteger -Value $Evidence.byte_total) -or
        [int64]$Evidence.byte_total -ne 406412876 -or
        $Evidence.inventory_sha256 -cne
            "3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0" -or
        $Evidence.python_executable_sha256 -cne
            "0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14" -or
        $Evidence.python_runtime_identity_sha256 -cne
            "872B798BB7A5F8658BFD4D0BF2ED882D60C97C520941C8259B4F2E8031299456" -or
        $Evidence.guard_source -cne "scripts/ir_r1_run.py" -or
        $Evidence.guard_source_sha256 -cne
            "F67E62445CC6642B4BB6D75F30832FC26D560D3E71F29CA77AECB35A6C8AA355" -or
        $Evidence.identity_assurance -cne "NOT_SEALED__DRIFT_DETECTION_ONLY" -or
        $Evidence.same_account_concurrent_mutation_assumption -cne
            "ABSENT_DURING_GOVERNED_RUN" -or
        -not (Test-MrieExactBoolean `
            -Value $Evidence.same_account_concurrent_mutation_protection -Expected $false) -or
        $Evidence.deadline_enforcement -cne
            "MONOTONIC_CHECKS_AROUND_SYNCHRONOUS_ACCEPTED_GUARD" -or
        -not (Test-MrieExactBoolean -Value $Evidence.synchronous_guard_preemption -Expected $false) -or
        $Evidence.catchable_sigint_during_guard -cne
            "DEFERRED_UNTIL_OWNERSHIP_TRANSFER_OR_VALIDATION_CLOSE" -or
        $Evidence.retained_handle_guard -cne "RELEASED_AFTER_POST_USE_VALIDATION" -or
        $Evidence.post_use_validation -cne $expectedPostUse
    ) {
        throw "The coordinator dependency runtime evidence drifted."
    }
}

function Assert-MrieAuthorizedUntrackedInventory {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Inventory
    )

    Assert-MrieExactKeys `
        -Mapping $Inventory `
        -ExpectedKeys @("ambient_untracked", "file_count", "members", "sha256", "total_bytes") `
        -Context "Coordinator authorized untracked inventory"
    if (
        $Inventory.members -isnot [System.Collections.IList] -or
        $Inventory.ambient_untracked -cne "NOT_ENUMERATED_AND_EXCLUDED_FROM_EXECUTION"
    ) {
        throw "The coordinator authorized untracked inventory schema drifted."
    }
    $members = @($Inventory.members)
    $expectedPaths = @(
        "docs/PHASE_3D_PROJECT_LOCAL_RUNTIME_IMPLEMENTATION_FREEZE.md",
        "docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md",
        "docs/PHASE_3D_TRUSTED_SYNTHETIC_REHEARSAL_ASSURANCE_REVISION.md",
        "scripts/phase3_silver_reproduction.py",
        "scripts/reproduce_phase3_silver.ps1",
        "tests/test_phase3_silver_reproduction_entry.py"
    )
    $totalBytes = [int64]0
    $observedPaths = [System.Collections.Generic.List[string]]::new()
    foreach ($member in $members) {
        if ($member -isnot [System.Collections.IDictionary]) {
            throw "An authorized untracked inventory member is not an exact mapping."
        }
        Assert-MrieExactKeys `
            -Mapping $member `
            -ExpectedKeys @("bytes", "path", "sha256") `
            -Context "Coordinator authorized untracked inventory member"
        if (
            $member.path -isnot [string] -or
            [string]::IsNullOrEmpty([string]$member.path) -or
            -not (Test-MrieExactInteger -Value $member.bytes) -or
            [int64]$member.bytes -lt 1 -or
            [int64]$member.bytes -gt 2097152 -or
            [string]$member.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "An authorized untracked inventory member is invalid."
        }
        $null = $observedPaths.Add([string]$member.path)
        $totalBytes += [int64]$member.bytes
    }
    $memberBytes = Get-CanonicalJsonBytes -Value $members -AsArray
    if (
        -not (Test-MrieExactInteger -Value $Inventory.file_count) -or
        [int64]$Inventory.file_count -ne $members.Count -or
        -not (Test-MrieExactInteger -Value $Inventory.total_bytes) -or
        [int64]$Inventory.total_bytes -ne $totalBytes -or
        [string]$Inventory.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $Inventory.sha256 -cne (Get-BytesSha256 -Bytes $memberBytes) -or
        -not (Test-MrieCanonicalEqual -Left @($observedPaths) -Right $expectedPaths)
    ) {
        throw "The authorized untracked inventory lost its exact members or aggregate identity."
    }
}

function Assert-MrieGitEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Evidence
    )

    Assert-MrieExactKeys `
        -Mapping $Evidence `
        -ExpectedKeys @(
            "branch", "changed_paths", "head", "status_disposition", "tracked_namespace",
            "tree", "untracked_files"
        ) `
        -Context "Coordinator Git evidence"
    if (
        $Evidence.changed_paths -isnot [System.Collections.IList] -or
        $Evidence.tracked_namespace -isnot [System.Collections.IDictionary] -or
        $Evidence.untracked_files -isnot [System.Collections.IDictionary]
    ) {
        throw "The coordinator Git evidence schema drifted."
    }
    Assert-MrieExactKeys `
        -Mapping $Evidence.tracked_namespace `
        -ExpectedKeys @("authorized_untracked_candidate_paths", "tracked") `
        -Context "Coordinator tracked namespace"
    Assert-MrieExactKeys `
        -Mapping $Evidence.tracked_namespace.tracked `
        -ExpectedKeys @(
            "tracked_aliases", "tracked_byte_total", "tracked_file_count",
            "tracked_namespace_sha256", "untracked_traversal"
        ) `
        -Context "Coordinator tracked-file namespace"
    Assert-MrieExactKeys `
        -Mapping $Evidence.untracked_files `
        -ExpectedKeys @("ambient", "authorized_candidate_paths") `
        -Context "Coordinator untracked-file evidence"
    $tracked = $Evidence.tracked_namespace.tracked
    if (
        $Evidence.branch -cne "main" -or
        $Evidence.head -cne "f67f24d4e8f5feb11f6972d428e8ed30fbf9d349" -or
        $Evidence.tree -cne "8168820e6295a2561d8ad18110b685b365b891c0" -or
        $Evidence.status_disposition -cne "AUTHORIZED_DIRTY_PREPARATION" -or
        -not (Test-MrieCanonicalEqual `
            -Left @($Evidence.changed_paths) -Right (Get-MrieAuthorizedPreparationPaths)) -or
        -not (Test-MrieExactInteger -Value $tracked.tracked_file_count) -or
        [int64]$tracked.tracked_file_count -ne 563 -or
        -not (Test-MrieExactInteger -Value $tracked.tracked_byte_total) -or
        [int64]$tracked.tracked_byte_total -lt 1 -or
        [int64]$tracked.tracked_byte_total -gt 536870912 -or
        [string]$tracked.tracked_namespace_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $tracked.tracked_aliases -cne "ABSENT" -or
        $tracked.untracked_traversal -cne "DISABLED_AND_EXCLUDED_FROM_EXECUTION" -or
        $Evidence.untracked_files.ambient -cne "NOT_ENUMERATED_AND_EXCLUDED_FROM_EXECUTION" -or
        -not (Test-MrieCanonicalEqual `
            -Left $Evidence.untracked_files.authorized_candidate_paths `
            -Right $Evidence.tracked_namespace.authorized_untracked_candidate_paths)
    ) {
        throw "The coordinator Git evidence drifted from the exact dirty-preparation baseline."
    }
    Assert-MrieAuthorizedUntrackedInventory `
        -Inventory $Evidence.tracked_namespace.authorized_untracked_candidate_paths
}

function Assert-MrieGitBoundaryEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Boundary,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$GitEvidence
    )

    Assert-MrieExactKeys `
        -Mapping $Boundary `
        -ExpectedKeys @(
            "config", "identity_assurance", "info_exclude", "prohibited_metadata",
            "repository_metadata_and_objects", "same_account_concurrent_mutation_assumption",
            "same_account_concurrent_mutation_protection", "worktree_namespace_preflight"
        ) `
        -Context "Coordinator Git boundary evidence"
    foreach ($name in @("config", "info_exclude")) {
        if ($Boundary[$name] -isnot [System.Collections.IDictionary]) {
            throw "The coordinator Git boundary '$name' identity is not an exact mapping."
        }
        Assert-MrieExactKeys `
            -Mapping $Boundary[$name] `
            -ExpectedKeys @("bytes", "sha256") `
            -Context "Coordinator Git boundary $name identity"
    }
    Assert-MrieWorkerInventoryShape `
        -Inventory $Boundary.repository_metadata_and_objects `
        -IncludeDirectoryCounts $true `
        -Context "Coordinator Git repository metadata and object inventory"
    if (
        [int64]$Boundary.repository_metadata_and_objects.entry_count -ne
            (
                [int64]$Boundary.repository_metadata_and_objects.file_count +
                [int64]$Boundary.repository_metadata_and_objects.directory_count
            ) -or
        [int64]$Boundary.repository_metadata_and_objects.file_count -lt 1 -or
        [int64]$Boundary.repository_metadata_and_objects.directory_count -lt 1 -or
        [int64]$Boundary.repository_metadata_and_objects.entry_count -lt 1 -or
        [int64]$Boundary.repository_metadata_and_objects.total_bytes -lt 1 -or
        -not (Test-MrieExactInteger -Value $Boundary.config.bytes) -or
        [int64]$Boundary.config.bytes -ne 166 -or
        $Boundary.config.sha256 -cne
            "C46A6B92587BA0498859C4FD8E953417EDFF90F9AE4095398EF1E1D139CE3A61" -or
        -not (Test-MrieExactInteger -Value $Boundary.info_exclude.bytes) -or
        [int64]$Boundary.info_exclude.bytes -ne 240 -or
        $Boundary.info_exclude.sha256 -cne
            "6671FE83B7A07C8932EE89164D1F2793B2318058EB8B98DC5C06EE0A5A3B0EC1" -or
        $Boundary.prohibited_metadata -cne "ABSENT_BEFORE_AND_AFTER" -or
        $Boundary.identity_assurance -cne "NOT_SEALED__DRIFT_DETECTION_ONLY" -or
        $Boundary.same_account_concurrent_mutation_assumption -cne
            "ABSENT_DURING_GOVERNED_RUN" -or
        -not (Test-MrieExactBoolean `
            -Value $Boundary.same_account_concurrent_mutation_protection -Expected $false) -or
        -not (Test-MrieCanonicalEqual `
            -Left $Boundary.worktree_namespace_preflight `
            -Right $GitEvidence.tracked_namespace)
    ) {
        throw "The coordinator Git post-use boundary evidence drifted."
    }
}

function Assert-MrieWorkerClaimExecutionContract {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Claim,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PlanReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ExecutionEvidence,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath
    )

    foreach ($name in @("argument_contract", "handle_contract", "job_contract")) {
        if ($Claim[$name] -isnot [System.Collections.IDictionary]) {
            throw "The worker claim '$name' is not an exact mapping."
        }
    }
    Assert-MrieExactKeys `
        -Mapping $Claim.argument_contract `
        -ExpectedKeys @(
            "entry", "option_order", "worker_claim_path", "worker_claim_sha256_binding",
            "worker_plan_path", "worker_plan_sha256"
        ) `
        -Context "Worker claim argument contract"
    Assert-MrieExactKeys `
        -Mapping $Claim.handle_contract `
        -ExpectedKeys @(
            "inheritance", "inherited_handles", "parent_retained_handles", "protected_data_handles"
        ) `
        -Context "Worker claim handle contract"
    Assert-MrieExactKeys `
        -Mapping $Claim.job_contract `
        -ExpectedKeys @(
            "active_process_limit", "admission", "creation", "kill_on_close", "name",
            "pass_requires", "resume", "worker_query_before_plan"
        ) `
        -Context "Worker claim Job contract"
    foreach ($arrayContract in @(
        [ordered]@{
            value = $Claim.argument_contract.option_order
            expected = @(
                "--worker-claim", "--worker-claim-sha256",
                "--worker-plan", "--worker-plan-sha256"
            )
            label = "argument option order"
        },
        [ordered]@{
            value = $Claim.handle_contract.inherited_handles
            expected = @("STDIN_NUL_READ", "STDOUT_PIPE_WRITE", "STDERR_PIPE_WRITE")
            label = "inherited handle list"
        },
        [ordered]@{
            value = $Claim.handle_contract.parent_retained_handles
            expected = @("GIT_CONFIG", "DEPENDENCY_RUNTIME", "DIRECTORIES")
            label = "parent-retained handle list"
        },
        [ordered]@{
            value = $Claim.job_contract.pass_requires
            expected = @(
                "JOB_MEMBERSHIP_CONFIRMED", "LIMITS_CONFIRMED",
                "PROCESS_TREE_STATUS_EMPTY", "ACTIVE_PROCESSES_AFTER_ZERO"
            )
            label = "Job pass-requirement list"
        }
    )) {
        if (
            $arrayContract.value -isnot [System.Collections.IList] -or
            -not (Test-MrieCanonicalEqual `
                -Left @($arrayContract.value) -Right $arrayContract.expected)
        ) {
            throw "The worker claim $($arrayContract.label) drifted."
        }
    }
    $expectedClaimPath = $RunRelativePath + "/evidence/artifacts/worker-claim.json"
    if (
        $Claim.worker_executable -cne (Join-Path $ProjectRoot ".venv\Scripts\python.exe") -or
        $Claim.worker_executable_sha256 -cne
            "0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14" -or
        $Claim.runtime_identity_sha256 -cne
            "872B798BB7A5F8658BFD4D0BF2ED882D60C97C520941C8259B4F2E8031299456" -or
        $Claim.worker_script -cne (Join-Path $ProjectRoot "scripts\phase3_silver_reproduction.py") -or
        $Claim.worker_script_sha256 -cne
            "FBFA3ACA9312E4AF98464989A9E0F011383AE23F3C3CE54AB71AEF7E4A08EE19" -or
        [string]$Claim.environment_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $Claim.protected_reference_admission -cne (
            "DECLARED_PATHS_ARGUMENTS_ENVIRONMENT_HANDLES_AND_PLAN_" +
            "REJECTED_BEFORE_PROCESS_CREATE"
        ) -or
        $Claim.argument_contract.entry -cne "COORDINATOR_PRIVATE_WORKER" -or
        $Claim.argument_contract.worker_claim_path -cne $expectedClaimPath -or
        $Claim.argument_contract.worker_claim_sha256_binding -cne "EXACT_LAUNCH_ARGUMENT" -or
        $Claim.argument_contract.worker_plan_path -cne [string]$PlanReference.path -or
        $Claim.argument_contract.worker_plan_sha256 -cne [string]$PlanReference.sha256 -or
        $Claim.handle_contract.inheritance -cne "PROC_THREAD_ATTRIBUTE_HANDLE_LIST_ONLY" -or
        $Claim.handle_contract.protected_data_handles -cne "PROHIBITED" -or
        $Claim.job_contract.admission -cne "PROC_THREAD_ATTRIBUTE_JOB_LIST_AT_CREATE" -or
        $Claim.job_contract.creation -cne "CREATE_SUSPENDED" -or
        $Claim.job_contract.resume -cne "ONLY_AFTER_ATOMIC_JOB_ASSIGNMENT" -or
        $Claim.job_contract.name -cne
            ("Local\MRIE_PHASE3D_SYNTHETIC_" + [string]$Claim.claim_nonce) -or
        -not (Test-MrieExactBoolean -Value $Claim.job_contract.worker_query_before_plan -Expected $true) -or
        -not (Test-MrieExactBoolean -Value $Claim.job_contract.kill_on_close -Expected $true) -or
        -not (Test-MrieExactInteger -Value $Claim.job_contract.active_process_limit) -or
        [int64]$Claim.job_contract.active_process_limit -ne 16 -or
        -not (Test-MrieCanonicalEqual `
            -Left $Claim.job_contract -Right $ExecutionEvidence.process_tree_evidence.job_contract) -or
        $ExecutionEvidence.dependency_runtime.python_executable_sha256 -cne
            $Claim.worker_executable_sha256 -or
        $ExecutionEvidence.dependency_runtime.python_runtime_identity_sha256 -cne
            $Claim.runtime_identity_sha256
    ) {
        throw "The worker claim execution contract drifted from its exact runtime and Job bindings."
    }
}

function Get-MrieCompleteCommandCaptureBytes {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Capture,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    if (
        $Capture.exceeded_limit -or
        -not (Test-MrieExactInteger -Value $Capture.total_bytes) -or
        -not (Test-MrieExactInteger -Value $Capture.tail_bytes) -or
        [int64]$Capture.total_bytes -ne [int64]$Capture.tail_bytes
    ) {
        throw "$Context is not a complete bounded capture."
    }
    try {
        $bytes = [Convert]::FromBase64String([string]$Capture.tail_base64)
    }
    catch {
        throw "$Context is not canonical Base64."
    }
    if (
        $bytes.Length -ne [int64]$Capture.total_bytes -or
        (Get-BytesSha256 -Bytes $bytes) -cne [string]$Capture.sha256
    ) {
        throw "$Context complete payload identity drifted."
    }
    return ,$bytes
}

function Get-MrieExactCommandAsciiLine {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Capture,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    [byte[]]$bytes = Get-MrieCompleteCommandCaptureBytes -Capture $Capture -Context $Context
    if (
        $bytes.Length -lt 2 -or
        $bytes[$bytes.Length - 1] -ne 10 -or
        [Array]::IndexOf($bytes, [byte]13) -ge 0 -or
        [Array]::IndexOf($bytes, [byte]10) -ne ($bytes.Length - 1) -or
        ($bytes[0..($bytes.Length - 2)] | Where-Object { $_ -gt 127 }).Count -ne 0
    ) {
        throw "$Context is not one exact LF-terminated ASCII line."
    }
    return [Text.Encoding]::ASCII.GetString($bytes, 0, $bytes.Length - 1)
}

function Assert-MrieExactGovernedCommandLedger {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Records,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$GitEvidence,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Plan,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PlanReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Claim,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ClaimReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$SourceRuntime,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath
    )

    if ($Records.Count -ne 12) {
        throw "The exact governed-command ledger must contain twelve records."
    }
    $runRootAbsolute = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        $RunRelativePath.Replace("/", "\")
    ))
    $archiveTemp = Join-Path $runRootAbsolute "scratch-environment\children\child-000\temp"
    $runtimeTemp = Join-Path $runRootAbsolute "scratch-environment\temp"
    for ($environmentIndex = 0; $environmentIndex -lt $Records.Count; $environmentIndex += 1) {
        $environmentTemp = if ($environmentIndex -lt 7) {
            $ProjectRoot
        }
        elseif ($environmentIndex -eq 7) {
            $archiveTemp
        }
        else {
            $runtimeTemp
        }
        $expectedEnvironment = [ordered]@{
            GCM_INTERACTIVE = "never"
            GIT_ASKPASS = "NUL"
            GIT_ATTR_NOSYSTEM = "1"
            GIT_CONFIG_GLOBAL = "NUL"
            GIT_CONFIG_NOSYSTEM = "1"
            GIT_NO_REPLACE_OBJECTS = "1"
            GIT_OPTIONAL_LOCKS = "0"
            GIT_TERMINAL_PROMPT = "0"
            HOME = $environmentTemp
            LANG = "C"
            LC_ALL = "C"
            NO_COLOR = "1"
            PIP_DISABLE_PIP_VERSION_CHECK = "1"
            PIP_NO_INPUT = "1"
            PYTHONDONTWRITEBYTECODE = "1"
            PYTHONNOUSERSITE = "1"
            PYTHONSAFEPATH = "1"
            SOURCE_DATE_EPOCH = "315532800"
            SSH_ASKPASS = "NUL"
            TEMP = $environmentTemp
            TERM = "dumb"
            TMP = $environmentTemp
            USERPROFILE = $environmentTemp
            XDG_CONFIG_HOME = $environmentTemp
        }
        foreach ($hostEnvironmentName in @("SYSTEMROOT", "WINDIR")) {
            $hostEnvironmentValue = if ($hostEnvironmentName -ceq "SYSTEMROOT") {
                [string]$env:SystemRoot
            }
            else {
                [string]$env:WINDIR
            }
            if (-not [string]::IsNullOrEmpty($hostEnvironmentValue)) {
                $expectedEnvironment[$hostEnvironmentName] = $hostEnvironmentValue
            }
        }
        if ($environmentIndex -in @(8, 9, 10)) {
            $expectedEnvironment.PSModulePath = $runtimeTemp
        }
        if ($environmentIndex -eq 7) {
            $expectedEnvironment.GIT_CONFIG_GLOBAL = Join-Path $archiveTemp "git-global.conf"
        }
        $expectedEnvironmentProjection = @(Get-MrieEnvironmentIdentityProjection `
            -Environment $expectedEnvironment)
        $observedEnvironmentProjection = @(
            $Records[$environmentIndex].invocation_projection.environment
        )
        if ($environmentIndex -notin @(8, 10, 11)) {
            if (-not (Test-MrieCanonicalEqual `
                -Left $observedEnvironmentProjection `
                -Right $expectedEnvironmentProjection
            )) {
                throw "Governed command $($environmentIndex + 1) has an unexpected environment."
            }
            continue
        }
        if ($environmentIndex -in @(8, 10)) {
            $gateStageIndex = if ($environmentIndex -eq 8) { 0 } else { 1 }
            $gateStage = @($SourceRuntime.trusted_synthetic_runtime_gate.ordered_stages)[
                $gateStageIndex
            ]
            $gatePlanAbsolutePath = [IO.Path]::GetFullPath((Join-Path `
                $ProjectRoot `
                ([string]$gateStage.plan.path).Replace("/", "\")
            ))
            $gateClaimAbsolutePath = [IO.Path]::GetFullPath((Join-Path `
                $ProjectRoot `
                ([string]$gateStage.claim.path).Replace("/", "\")
            ))
            $expectedGateEnvironment = [ordered]@{}
            foreach ($entry in $expectedEnvironment.GetEnumerator()) {
                $expectedGateEnvironment[[string]$entry.Key] = [string]$entry.Value
            }
            $expectedGateEnvironment.MRIE_PHASE3D_GATE_PLAN = $gatePlanAbsolutePath
            $expectedGateEnvironment.MRIE_PHASE3D_GATE_PLAN_SHA256 = [string]$gateStage.plan.sha256
            $expectedGateEnvironment.MRIE_PHASE3D_GATE_CLAIM = $gateClaimAbsolutePath
            $expectedGateEnvironment.MRIE_PHASE3D_GATE_CLAIM_SHA256 = [string]$gateStage.claim.sha256
            $expectedGateProjection = @(Get-MrieEnvironmentIdentityProjection `
                -Environment $expectedGateEnvironment)
            $gateSecretRows = @($observedEnvironmentProjection | Where-Object {
                $_.name -ceq "MRIE_PHASE3D_GATE_LAUNCH_SECRET"
            })
            $gateNonSecretRows = @($observedEnvironmentProjection | Where-Object {
                $_.name -cne "MRIE_PHASE3D_GATE_LAUNCH_SECRET"
            })
            if (
                $gateSecretRows.Count -ne 1 -or
                -not (Test-MrieExactInteger -Value $gateSecretRows[0].value_utf8_bytes) -or
                [int64]$gateSecretRows[0].value_utf8_bytes -ne 64 -or
                [string]$gateSecretRows[0].value_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
                -not (Test-MrieCanonicalEqual `
                    -Left $gateNonSecretRows `
                    -Right $expectedGateProjection)
            ) {
                throw "Governed gate command $($environmentIndex + 1) lost its exact five-binding environment."
            }
            continue
        }
        $secretRows = @($observedEnvironmentProjection | Where-Object {
            $_.name -ceq "MRIE_PHASE3D_LAUNCH_SECRET"
        })
        $nonSecretRows = @($observedEnvironmentProjection | Where-Object {
            $_.name -cne "MRIE_PHASE3D_LAUNCH_SECRET"
        })
        if (
            $secretRows.Count -ne 1 -or
            -not (Test-MrieExactInteger -Value $secretRows[0].value_utf8_bytes) -or
            [int64]$secretRows[0].value_utf8_bytes -ne 44 -or
            [string]$secretRows[0].value_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
            -not (Test-MrieCanonicalEqual `
                -Left $nonSecretRows `
                -Right $expectedEnvironmentProjection)
        ) {
            throw "The governed worker command environment lost its exact one-secret contract."
        }
    }
    $gitPrefix = @(
        "C:\Program Files\Git\cmd\git.exe",
        "--no-pager", "--no-optional-locks", "--no-replace-objects", "-C", $ProjectRoot,
        "-c", "core.fsmonitor=false", "-c", "core.hooksPath=NUL",
        "-c", "core.excludesFile=NUL", "-c", "core.attributesFile=NUL",
        "-c", "diff.external=", "-c", "interactive.diffFilter=",
        "-c", "protocol.allow=never"
    )
    for ($index = 0; $index -lt 8; $index += 1) {
        $record = $Records[$index]
        $arguments = @($record.invocation_projection.argv)
        $suffix = if ($index -eq 0) {
            @("rev-parse", "--show-toplevel")
        }
        elseif ($index -eq 1) {
            @("branch", "--show-current")
        }
        elseif ($index -eq 2) {
            @("remote")
        }
        elseif ($index -eq 3) {
            @("rev-parse", "HEAD")
        }
        elseif ($index -eq 4) {
            @("rev-parse", "HEAD^{tree}")
        }
        elseif ($index -eq 5) {
            @("ls-tree", "-r", "--name-only", "-z", "HEAD")
        }
        elseif ($index -eq 6) {
            @(
                "status", "--porcelain=v1", "-z",
                "--untracked-files=no", "--ignore-submodules=all"
            )
        }
        else {
            $sourceArchiveAbsolutePath = [IO.Path]::GetFullPath((Join-Path `
                $ProjectRoot `
                ([string]$SourceRuntime.source_archive_relative_path).Replace("/", "\")
            ))
            @(
                "archive", "--format=tar", "--output=$sourceArchiveAbsolutePath",
                [string]$SourceRuntime.source_commit
            )
        }
        $expectedArguments = @($gitPrefix) + @($suffix)
        if (
            -not (Test-MrieCanonicalEqual -Left $arguments -Right $expectedArguments) -or
            $record.document.invocation_identity.executable.path -cne
                "C:\Program Files\Git\cmd\git.exe" -or
            $record.document.invocation_identity.working_directory.path -cne $ProjectRoot -or
            -not (Test-MrieExactInteger -Value $record.document.stderr.total_bytes) -or
            [int64]$record.document.stderr.total_bytes -ne 0
        ) {
            throw "Governed Git command $($index + 1) drifted from its exact argv or host binding."
        }
    }

    $gitRoot = Get-MrieExactCommandAsciiLine `
        -Capture $Records[0].document.stdout `
        -Context "Governed Git root output"
    if ($gitRoot -cne $ProjectRoot.Replace("\", "/")) {
        throw "The governed Git root output did not bind the exact project root."
    }
    $branch = Get-MrieExactCommandAsciiLine `
        -Capture $Records[1].document.stdout `
        -Context "Governed Git branch output"
    if ($branch -cne [string]$GitEvidence.branch) {
        throw "The governed Git branch output drifted from execution evidence."
    }
    [byte[]]$remoteBytes = Get-MrieCompleteCommandCaptureBytes `
        -Capture $Records[2].document.stdout `
        -Context "Governed Git remote output"
    if ($remoteBytes.Length -ne 0) {
        throw "The governed Git remote output is not exactly empty."
    }
    $head = Get-MrieExactCommandAsciiLine `
        -Capture $Records[3].document.stdout `
        -Context "Governed Git HEAD output"
    $tree = Get-MrieExactCommandAsciiLine `
        -Capture $Records[4].document.stdout `
        -Context "Governed Git tree output"
    if ($head -cne [string]$GitEvidence.head -or $tree -cne [string]$GitEvidence.tree) {
        throw "The governed Git HEAD or tree output drifted from execution evidence."
    }

    $trackedCapture = $Records[5].document.stdout
    try {
        $trackedTail = [Convert]::FromBase64String([string]$trackedCapture.tail_base64)
    }
    catch {
        throw "The governed tracked-path tail is not canonical Base64."
    }
    if (
        -not (Test-MrieExactInteger -Value $trackedCapture.total_bytes) -or
        [int64]$trackedCapture.total_bytes -ne 32579 -or
        -not (Test-MrieExactInteger -Value $trackedCapture.tail_bytes) -or
        [int64]$trackedCapture.tail_bytes -ne 1024 -or
        $trackedCapture.sha256 -cne
            "58874ACC892272E51415D48FD5729CB37E1F22CACCD03543F88B4DC53AEDCBBC" -or
        (Get-BytesSha256 -Bytes $trackedTail) -cne
            "287317EC73E9590FF676E38EF0EDAB7B6D2FD0EA617EB9C01F7D90D64D68BBA8" -or
        -not (Test-MrieExactInteger `
            -Value $GitEvidence.tracked_namespace.tracked.tracked_file_count) -or
        [int64]$GitEvidence.tracked_namespace.tracked.tracked_file_count -ne 563
    ) {
        throw "The governed tracked-path command lost its exact baseline-tree identity."
    }

    [byte[]]$statusBytes = Get-MrieCompleteCommandCaptureBytes `
        -Capture $Records[6].document.stdout `
        -Context "Governed Git status output"
    try {
        $statusText = [Text.UTF8Encoding]::new($false, $true).GetString($statusBytes)
    }
    catch {
        throw "The governed Git status output is not strict UTF-8."
    }
    $statusEntries = $statusText.Split([char]0)
    if ($statusEntries.Count -lt 2 -or $statusEntries[$statusEntries.Count - 1] -cne "") {
        throw "The governed Git status output is not exactly NUL terminated."
    }
    $trackedChangedPaths = [System.Collections.Generic.List[string]]::new()
    for ($statusIndex = 0; $statusIndex -lt ($statusEntries.Count - 1); $statusIndex += 1) {
        $entry = [string]$statusEntries[$statusIndex]
        if ($entry.Length -lt 4 -or $entry.Substring(0, 3) -cne " M ") {
            throw "The governed dirty preparation contains a noncanonical tracked status entry."
        }
        $null = $trackedChangedPaths.Add($entry.Substring(3))
    }
    $expectedTrackedChangedPaths = @(
        "README.md",
        "docs/CURRENT_PHASE.md",
        "docs/PROJECT_COMPLETION_PLAN.md",
        "docs/PROJECT_MEMORY.md",
        "docs/ROADMAP.md",
        "docs/manifests/phase3_closure_candidate_rejection.md",
        "docs/timeline/PROJECT_TIMELINE.md",
        "scripts/check.ps1",
        "src/mrie/doctor.py",
        "tests/test_cli.py",
        "tests/test_doctor.py",
        "tests/test_ir_s1_synthetic_gate.py"
    )
    if (-not (Test-MrieCanonicalEqual `
        -Left @($trackedChangedPaths) `
        -Right $expectedTrackedChangedPaths
    )) {
        throw "The governed Git status output drifted from the exact tracked candidate paths."
    }
    [byte[]]$archiveOutput = Get-MrieCompleteCommandCaptureBytes `
        -Capture $Records[7].document.stdout `
        -Context "Governed Git archive output"
    if ($archiveOutput.Length -ne 0) {
        throw "The governed Git archive command emitted unexpected stdout."
    }

    $gateStages = @($SourceRuntime.trusted_synthetic_runtime_gate.ordered_stages)
    $gateRecordIndices = @(8, 10)
    for ($gateIndex = 0; $gateIndex -lt 2; $gateIndex += 1) {
        $recordIndex = $gateRecordIndices[$gateIndex]
        $record = $Records[$recordIndex]
        $gateStage = $gateStages[$gateIndex]
        $powershellIdentity = $gateStage.identity_bindings.powershell7_identity
        $expectedGateArguments = @(
            [string]$powershellIdentity.path,
            "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
            (Join-Path $ProjectRoot "scripts\check.ps1"),
            "-Phase3dTrustedSyntheticRuntimeGate"
        )
        $gateArgumentBytes = Get-CanonicalJsonBytes `
            -Value $expectedGateArguments `
            -AsArray
        $orderedGateResult = [ordered]@{
            schema_version = [string]$gateStage.result.schema_version
            status = [string]$gateStage.result.status
            stage = [string]$gateStage.result.stage
            plan_sha256 = [string]$gateStage.result.plan_sha256
            claim_sha256 = [string]$gateStage.result.claim_sha256
            command_sha256 = [string]$gateStage.result.command_sha256
            doctor_status = [string]$gateStage.result.doctor_status
            test_status = [string]$gateStage.result.test_status
            runtime_identity_sha256 = [string]$gateStage.result.runtime_identity_sha256
            dependency_identity_sha256 = [string]$gateStage.result.dependency_identity_sha256
            source_identity_sha256 = [string]$gateStage.result.source_identity_sha256
            git_identity_sha256 = [string]$gateStage.result.git_identity_sha256
            stage_probe_status = [string]$gateStage.result.stage_probe_status
            stage_probe_binding_sha256 = [string]$gateStage.result.stage_probe_binding_sha256
            stage_runtime_tree_sha256 = [string]$gateStage.result.stage_runtime_tree_sha256
            stage_probe_result_sha256 = [string]$gateStage.result.stage_probe_result_sha256
            claim_consumption = [ordered]@{
                path = [string]$gateStage.result.claim_consumption.path
                bytes = [int64]$gateStage.result.claim_consumption.bytes
                sha256 = [string]$gateStage.result.claim_consumption.sha256
            }
            network_status = [string]$gateStage.result.network_status
            protected_reference_status = [string]$gateStage.result.protected_reference_status
            assurance_profile = [string]$gateStage.result.assurance_profile
            identity_assurance = [string]$gateStage.result.identity_assurance
            same_account_concurrent_mutation_assumption = (
                [string]$gateStage.result.same_account_concurrent_mutation_assumption
            )
            same_account_concurrent_mutation_protection = (
                [bool]$gateStage.result.same_account_concurrent_mutation_protection
            )
            filesystem_containment = [string]$gateStage.result.filesystem_containment
            filesystem_access_evidence = [string]$gateStage.result.filesystem_access_evidence
            atomic_filesystem_capacity_enforcement = (
                [bool]$gateStage.result.atomic_filesystem_capacity_enforcement
            )
            outside_root_filesystem_effects = (
                [string]$gateStage.result.outside_root_filesystem_effects
            )
            network_egress_protection = [bool]$gateStage.result.network_egress_protection
            native_egress = [string]$gateStage.result.native_egress
            clean_environment_proof = [bool]$gateStage.result.clean_environment_proof
            hermeticity = [bool]$gateStage.result.hermeticity
            accepted_data_access = [string]$gateStage.result.accepted_data_access
            process_tree_containment = [string]$gateStage.result.process_tree_containment
        }
        $gateResultJson = ConvertTo-Json -InputObject $orderedGateResult -Compress -Depth 8
        $gateResultBytes = [Text.UTF8Encoding]::new($false).GetBytes($gateResultJson)
        [byte[]]$expectedGateOutput = [byte[]]::new($gateResultBytes.Length + 1)
        [Array]::Copy($gateResultBytes, 0, $expectedGateOutput, 0, $gateResultBytes.Length)
        $expectedGateOutput[$expectedGateOutput.Length - 1] = 10
        [byte[]]$observedGateOutput = Get-MrieCompleteCommandCaptureBytes `
            -Capture $record.document.stdout `
            -Context "Governed gate command $($recordIndex + 1) output"
        if (
            -not (Test-MrieCanonicalEqual `
                -Left @($record.invocation_projection.argv) `
                -Right $expectedGateArguments) -or
            (Get-BytesSha256 -Bytes $gateArgumentBytes) -cne
                [string]$SourceRuntime.trusted_synthetic_runtime_gate.same_command_sha256 -or
            $record.document.invocation_identity.executable.path -cne
                [string]$powershellIdentity.path -or
            [int64]$record.document.invocation_identity.executable.bytes -ne
                [int64]$powershellIdentity.bytes -or
            $record.document.invocation_identity.executable.content_sha256 -cne
                [string]$powershellIdentity.sha256 -or
            -not (Test-MrieCanonicalEqual `
                -Left $record.document.invocation_identity.working_directory `
                -Right $gateStage.canonical_cwd) -or
            $record.document.stderr.total_bytes -ne 0 -or
            $observedGateOutput.Length -ne $expectedGateOutput.Length -or
            (Get-BytesSha256 -Bytes $observedGateOutput) -cne
                (Get-BytesSha256 -Bytes $expectedGateOutput)
        ) {
            throw "Governed gate command $($recordIndex + 1) drifted from its exact shared vector."
        }
    }

    $pythonExecutable = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
    $sourceDirectory = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ($RunRelativePath + "/scratch-environment/source").Replace("/", "\")
    ))
    $dependencySite = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ([string]$Plan.dependency_site).Replace("/", "\")
    ))
    $wheelhouse = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ($RunRelativePath + "/scratch-environment/wheelhouse").Replace("/", "\")
    ))
    $buildImportInventory = Join-Path $wheelhouse "build-import-inventory.json"
    $buildArguments = @($Records[9].invocation_projection.argv)
    if ($buildArguments.Count -ne 12) {
        throw "The governed wheel-build command does not have its exact argument count."
    }
    $buildBootstrapBytes = [Text.UTF8Encoding]::new($false).GetBytes(
        [string]$buildArguments[6]
    )
    $expectedBuildArguments = @(
        $pythonExecutable, "-I", "-S", "-B", "-P", "-c", [string]$buildArguments[6],
        $dependencySite, $wheelhouse, $buildImportInventory, "15796",
        "6E45C781EA5F9B32D6BD825BA635A3C4DBD3FACB959A31231501CD73C81EBCB7"
    )
    if (
        $buildBootstrapBytes.Length -ne 15796 -or
        (Get-BytesSha256 -Bytes $buildBootstrapBytes) -cne
            "6E45C781EA5F9B32D6BD825BA635A3C4DBD3FACB959A31231501CD73C81EBCB7" -or
        -not (Test-MrieCanonicalEqual -Left $buildArguments -Right $expectedBuildArguments) -or
        $Records[9].document.invocation_identity.executable.path -cne $pythonExecutable -or
        $Records[9].document.invocation_identity.executable.content_sha256 -cne
            [string]$Claim.worker_executable_sha256 -or
        $Records[9].document.invocation_identity.working_directory.path -cne $sourceDirectory
    ) {
        throw "The governed wheel-build command drifted from its exact offline bootstrap vector."
    }
    $archiveObserved = $Records[7].document.child_output_reservation.post_exit_observed
    if (
        [int64]$archiveObserved.file_count -ne 1 -or
        [int64]$archiveObserved.directory_count -ne 0 -or
        [int64]$archiveObserved.total_bytes -lt 1 -or
        [int64]$archiveObserved.total_bytes -gt 67108864
    ) {
        throw "The governed Git archive child did not produce exactly one nonempty bounded file."
    }
    $buildObserved = $Records[9].document.child_output_reservation.post_exit_observed
    if (
        [int64]$buildObserved.file_count -lt 2 -or
        [int64]$buildObserved.total_bytes -le
            [int64]$Plan.reduced_worker_projection.build_import_inventory.bytes -or
        -not (Test-MrieCanonicalEqual `
            -Left $buildObserved `
            -Right $Plan.reduced_worker_projection.build_import_inventory.child_output_observed)
    ) {
        throw "The governed wheel-build child did not produce its wheel plus import inventory."
    }

    $claimAbsolutePath = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ([string]$ClaimReference.path).Replace("/", "\")
    ))
    $planAbsolutePath = [IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ([string]$PlanReference.path).Replace("/", "\")
    ))
    $workerArguments = @($Records[11].invocation_projection.argv)
    if ($workerArguments.Count -ne 14) {
        throw "The governed worker command does not have its exact argument count."
    }
    $workerBootstrapBytes = [Text.UTF8Encoding]::new($false).GetBytes(
        [string]$workerArguments[6]
    )
    $expectedWorkerArguments = @(
        $pythonExecutable, "-I", "-S", "-B", "-P", "-c", [string]$workerArguments[6],
        $ProjectRoot, [string]$Claim.worker_script, [string]$Claim.worker_script_sha256,
        $claimAbsolutePath, [string]$ClaimReference.sha256,
        $planAbsolutePath, [string]$PlanReference.sha256
    )
    if (
        $workerBootstrapBytes.Length -ne 6786 -or
        (Get-BytesSha256 -Bytes $workerBootstrapBytes) -cne
            "5C9136547C4DC4888BE0BE38990188FE43E8BEB572803C0D3F388D093BDDFEFF" -or
        -not (Test-MrieCanonicalEqual -Left $workerArguments -Right $expectedWorkerArguments) -or
        $Records[11].document.invocation_identity.executable.path -cne $pythonExecutable -or
        $Records[11].document.invocation_identity.executable.content_sha256 -cne
            [string]$Claim.worker_executable_sha256 -or
        $Records[11].document.invocation_identity.working_directory.path -cne $ProjectRoot -or
        $Claim.environment_sha256 -cne
            $Records[11].document.invocation_identity.environment.sha256
    ) {
        throw (
            "The governed worker command drifted from its exact authenticated launch or " +
            "environment vector."
        )
    }
}

function Get-MrieCoordinatorTerminalValidation {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Terminal,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$Scenario,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $true)]
        [string]$PublicProvenanceSha256,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ExpectedUnsignedProvenance
    )

    $reducedKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    $compactKeys = @(
        "application_capacity_evidence", "authority_disposition", "cleanup", "completed_at",
        "coordinator_evidence", "evidence_transaction", "expanded_evidence_location", "mode",
        "paired_failure_proof", "primary_failure", "process_tree_summary",
        "public_provenance_location", "reason", "reason_code", "reproduction_id", "scenario",
        "schema_version", "secondary_failure_codes", "started_at", "status", "terminal_index_schema_version",
        "terminal_self_identity", "terminal_size_contract", "terminal_stage", "wrapper_finalization"
    ) + $reducedKeys
    Assert-MrieExactKeys `
        -Mapping $Terminal `
        -ExpectedKeys $compactKeys `
        -Context "Compact coordinator terminal"
    if (
        $Terminal.started_at -isnot [string] -or
        $Terminal.completed_at -isnot [string] -or
        ([string]$Terminal.started_at).Length -gt 32 -or
        ([string]$Terminal.completed_at).Length -gt 32 -or
        [string]$Terminal.started_at -cnotmatch
            '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$' -or
        [string]$Terminal.completed_at -cnotmatch
            '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$'
    ) {
        throw "The compact coordinator terminal has invalid exact UTC timestamp strings."
    }
    $terminalStartedAt = [DateTimeOffset]::MinValue
    $terminalCompletedAt = [DateTimeOffset]::MinValue
    $terminalDateStyle = [Globalization.DateTimeStyles]::AssumeUniversal -bor
        [Globalization.DateTimeStyles]::AdjustToUniversal
    if (
        -not [DateTimeOffset]::TryParse(
            [string]$Terminal.started_at,
            [Globalization.CultureInfo]::InvariantCulture,
            $terminalDateStyle,
            [ref]$terminalStartedAt
        ) -or
        -not [DateTimeOffset]::TryParse(
            [string]$Terminal.completed_at,
            [Globalization.CultureInfo]::InvariantCulture,
            $terminalDateStyle,
            [ref]$terminalCompletedAt
        ) -or
        $terminalCompletedAt -lt $terminalStartedAt
    ) {
        throw "The compact coordinator terminal UTC timestamp ordering is invalid."
    }
    $expectedStatus = if ($Scenario -ceq "SUCCESS") {
        "COORDINATOR_READY_FOR_WRAPPER_FINALIZATION"
    }
    else {
        "FAIL_CLOSED"
    }
    $expectedStage = if ($Scenario -ceq "SUCCESS") {
        "AWAITING_WRAPPER_FINALIZATION"
    }
    else {
        "WORKER_POST_VERIFY"
    }
    if (
        $Terminal.schema_version -cne "mrie.phase3d_silver_reproduction_entry.v3" -or
        $Terminal.terminal_index_schema_version -cne
            "mrie.phase3d_coordinator_terminal_index.v1" -or
        $Terminal.mode -cne "REHEARSAL" -or
        $Terminal.scenario -cne $Scenario -or
        $Terminal.reproduction_id -cne $ReproductionId -or
        $Terminal.status -cne $expectedStatus -or
        $Terminal.terminal_stage -cne $expectedStage -or
        $Terminal.authority_disposition -cne "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED" -or
        $Terminal.expanded_evidence_location -cne "COORDINATOR_EVIDENCE_REFERENCE" -or
        $Terminal.public_provenance_location -cne "COORDINATOR_EVIDENCE_REFERENCE" -or
        $Terminal.terminal_self_identity -cne
            "NOT_INCLUDED__CREATE_ONCE_TERMINAL_CANNOT_CONTAIN_ITS_OWN_HASH" -or
        [string]::IsNullOrWhiteSpace([string]$Terminal.started_at) -or
        [string]::IsNullOrWhiteSpace([string]$Terminal.completed_at)
    ) {
        throw "The compact coordinator terminal does not have its exact governed identity."
    }
    Assert-MrieReducedAssurance `
        -Mapping $Terminal `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context "Compact coordinator terminal"
    Assert-MrieExactKeys `
        -Mapping $Terminal.terminal_size_contract `
        -ExpectedKeys @("expanded_payloads_embedded", "maximum_bytes") `
        -Context "Compact coordinator terminal size contract"
    if (
        -not (Test-MrieExactBoolean `
            -Value $Terminal.terminal_size_contract.expanded_payloads_embedded `
            -Expected $false) -or
        -not (Test-MrieExactInteger -Value $Terminal.terminal_size_contract.maximum_bytes) -or
        [int64]$Terminal.terminal_size_contract.maximum_bytes -ne 32768
    ) {
        throw "The compact coordinator terminal size contract drifted."
    }

    foreach ($referenceContract in @(
        [ordered]@{
            name = "application_capacity_evidence"
            path = $RunRelativePath + "/evidence/artifacts/application-capacity.json"
        },
        [ordered]@{
            name = "coordinator_evidence"
            path = $RunRelativePath + "/evidence/artifacts/coordinator-evidence.json"
        }
    )) {
        $reference = $Terminal[$referenceContract.name]
        if ($reference -isnot [System.Collections.IDictionary]) {
            throw "A compact coordinator evidence reference is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $reference `
            -ExpectedKeys @("bytes", "path", "sha256") `
            -Context "Compact coordinator evidence reference"
        if (
            $reference.path -cne $referenceContract.path -or
            -not (Test-MrieExactInteger -Value $reference.bytes) -or
            [int64]$reference.bytes -lt 1 -or
            [int64]$reference.bytes -gt 8388608 -or
            [string]$reference.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "A compact coordinator evidence reference escaped its exact bound."
        }
    }
    $capacityRead = Read-MrieCanonicalJsonReference `
        -Reference $Terminal.application_capacity_evidence `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes 8388608 `
        -Context "Compact terminal application-capacity evidence"
    $coordinatorEvidenceRead = Read-MrieCanonicalJsonReference `
        -Reference $Terminal.coordinator_evidence `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes 8388608 `
        -Context "Compact terminal coordinator evidence"
    $capacityDocument = $capacityRead.document
    $coordinatorEvidence = $coordinatorEvidenceRead.document
    Assert-MrieExactKeys `
        -Mapping $coordinatorEvidence `
        -ExpectedKeys (@(
            "application_capacity", "commands", "execution_evidence", "git", "mode",
            "public_provenance", "reproduction_id", "reservation_sha256", "root", "scenario",
            "schema_version", "secret_handling", "static_identities", "transaction_prefix"
        ) + $reducedKeys) `
        -Context "Out-of-line coordinator evidence"
    Assert-MrieReducedAssurance `
        -Mapping $coordinatorEvidence `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context "Out-of-line coordinator evidence"
    if (
        $coordinatorEvidence.schema_version -cne "mrie.phase3d_coordinator_evidence.v1" -or
        $coordinatorEvidence.mode -cne "REHEARSAL" -or
        $coordinatorEvidence.scenario -cne $Scenario -or
        $coordinatorEvidence.reproduction_id -cne $ReproductionId -or
        $coordinatorEvidence.root -cne $ProjectRoot -or
        [string]$coordinatorEvidence.reservation_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        -not (Test-MrieCanonicalEqual `
            -Left $coordinatorEvidence.application_capacity `
            -Right $Terminal.application_capacity_evidence)
    ) {
        throw "The out-of-line coordinator evidence identity drifted."
    }
    Assert-MrieExactKeys `
        -Mapping $coordinatorEvidence.secret_handling `
        -ExpectedKeys @(
            "public_provenance_decoded_buffer", "public_provenance_environment_secret",
            "raw_secret_persisted", "worker_launch_decoded_buffers",
            "worker_launch_environment_secret"
        ) `
        -Context "Coordinator secret-handling evidence"
    if (
        $coordinatorEvidence.secret_handling.public_provenance_environment_secret -cne
            "POPPED_BEFORE_VALIDATION" -or
        $coordinatorEvidence.secret_handling.public_provenance_decoded_buffer -cne
            "ZEROED_AFTER_AUTHENTICATION" -or
        $coordinatorEvidence.secret_handling.worker_launch_environment_secret -cne
            "REMOVED_AFTER_PROCESS_CREATE" -or
        $coordinatorEvidence.secret_handling.worker_launch_decoded_buffers -cne
            "ZEROED_AFTER_AUTHENTICATION_OR_FAILURE" -or
        -not (Test-MrieExactBoolean `
            -Value $coordinatorEvidence.secret_handling.raw_secret_persisted -Expected $false)
    ) {
        throw "The coordinator secret-handling evidence drifted."
    }

    $execution = $coordinatorEvidence.execution_evidence
    if ($execution -isnot [System.Collections.IDictionary]) {
        throw "The out-of-line coordinator execution evidence is invalid."
    }
    $commonExecutionKeys = @(
        "boundaries", "dependency_runtime", "git", "git_boundary", "identities",
        "process_tree_evidence", "static_identity_verification", "worker_claim"
    )
    $expectedExecutionKeys = if ($Scenario -ceq "SUCCESS") {
        $commonExecutionKeys + @(
            "candidate_output_inventory", "offline_runtime_guard", "paired_failure_proof",
            "retained_evidence", "stable_equivalence", "synthetic_fixture_binding",
            "synthetic_fixture_member_manifest", "wrapper_finalization"
        )
    }
    else {
        $commonExecutionKeys
    }
    Assert-MrieExactKeys `
        -Mapping $execution `
        -ExpectedKeys $expectedExecutionKeys `
        -Context "Out-of-line coordinator execution evidence"
    if (
        -not (Test-MrieCanonicalEqual -Left $coordinatorEvidence.git -Right $execution.git) -or
        -not (Test-MrieCanonicalEqual `
            -Left $coordinatorEvidence.static_identities `
            -Right $execution.static_identity_verification)
    ) {
        throw "The coordinator top-level Git or static identity projection drifted."
    }
    foreach ($mappingName in @(
        "boundaries", "dependency_runtime", "git", "git_boundary", "identities",
        "static_identity_verification"
    )) {
        if ($execution[$mappingName] -isnot [System.Collections.IDictionary]) {
            throw "Coordinator execution evidence '$mappingName' is not an exact mapping."
        }
    }
    Assert-MrieCoordinatorIdentities `
        -Identities $execution.identities `
        -ProjectRoot $ProjectRoot
    Assert-MrieStaticIdentityVerification `
        -Verification $execution.static_identity_verification
    Assert-MrieExecutionBoundaries `
        -Boundaries $execution.boundaries `
        -Scenario $Scenario
    Assert-MrieDependencyRuntimeEvidence `
        -Evidence $execution.dependency_runtime `
        -Scenario $Scenario
    Assert-MrieGitEvidence -Evidence $execution.git
    Assert-MrieGitBoundaryEvidence `
        -Boundary $execution.git_boundary `
        -GitEvidence $execution.git
    Assert-MrieCoordinatorProcessTreeEvidence -Evidence $execution.process_tree_evidence
    $expectedProcessTreeSummary = [ordered]@{}
    foreach ($name in @(
        "process_tree_empty", "active_processes_after", "process_tree_status", "capture_status",
        "termination_reason", "job_membership_confirmed", "job_limits_confirmed",
        "inherited_handle_policy_confirmed", "proved_for_terminal_pass"
    )) {
        $expectedProcessTreeSummary[$name] = $execution.process_tree_evidence[$name]
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $Terminal.process_tree_summary `
        -Right $expectedProcessTreeSummary
    )) {
        throw "The compact process-tree summary drifted from expanded evidence."
    }

    $provenance = $coordinatorEvidence.public_provenance
    Assert-MrieExactKeys `
        -Mapping $provenance `
        -ExpectedKeys (@(
            "ambient_environment_identity", "argument_contract",
            "child_environment_after_secret_consumption", "child_environment_contract",
            "coordinator_identity", "deadline_utc", "environment_sha256",
            "persistent_namespace_admission", "powershell7_identity",
            "project_python_identity", "provenance_sha256", "public_invocation",
            "status", "wrapper_finalization_reservation", "wrapper_identity",
            "authenticated_unsigned_provenance", "authenticated_unsigned_provenance_sha256"
        ) + $reducedKeys) `
        -Context "Coordinator public provenance"
    Assert-MrieReducedAssurance `
        -Mapping $provenance `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Coordinator public provenance"
    if (
        $provenance.status -cne "VALIDATED_ONE_USE_WRAPPER_PROVENANCE" -or
        $provenance.provenance_sha256 -cne $PublicProvenanceSha256 -or
        [string]$provenance.environment_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $provenance.authenticated_unsigned_provenance -isnot
            [System.Collections.IDictionary] -or
        [string]$provenance.authenticated_unsigned_provenance_sha256 -cnotmatch
            '^[0-9A-F]{64}$' -or
        $provenance.authenticated_unsigned_provenance_sha256 -cne (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $provenance.authenticated_unsigned_provenance
        )) -or
        $provenance.authenticated_unsigned_provenance_sha256 -cne (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $ExpectedUnsignedProvenance
        ))
    ) {
        throw "The coordinator public provenance did not bind the exact wrapper claim."
    }

    Assert-MrieExactKeys `
        -Mapping $Terminal.cleanup `
        -ExpectedKeys @("error_codes", "partial_output", "scratch_environment", "uncertainty") `
        -Context "Coordinator cleanup evidence"
    if (
        $Terminal.cleanup.scratch_environment -cne "REMOVED_AND_ABSENT" -or
        -not (Test-MrieExactBoolean -Value $Terminal.cleanup.uncertainty -Expected $false) -or
        $Terminal.cleanup.error_codes -isnot [System.Collections.IList] -or
        @($Terminal.cleanup.error_codes).Count -ne 0 -or
        ($Scenario -ceq "SUCCESS" -and $Terminal.cleanup.partial_output -cne "NOT_APPLICABLE") -or
        ($Scenario -cne "SUCCESS" -and $Terminal.cleanup.partial_output -cne "REMOVED_AND_ABSENT")
    ) {
        throw "The coordinator cleanup evidence is not terminal-safe."
    }
    if ($Scenario -ceq "SUCCESS") {
        if (
            $Terminal.reason_code -cne "NOT_APPLICABLE" -or
            $Terminal.reason -cne "NOT_APPLICABLE" -or
            $Terminal.primary_failure -cne "NOT_APPLICABLE" -or
            $Terminal.secondary_failure_codes -isnot [System.Collections.IList] -or
            @($Terminal.secondary_failure_codes).Count -ne 0 -or
            -not (Test-MrieCanonicalEqual `
                -Left $Terminal.paired_failure_proof `
                -Right $execution.paired_failure_proof) -or
            -not (Test-MrieCanonicalEqual `
                -Left $Terminal.wrapper_finalization `
                -Right $execution.wrapper_finalization)
        ) {
            throw "The compact success terminal lost its expanded success bindings."
        }
    }
    else {
        if (
            $Terminal.reason_code -cne "INJECTED_FAILURE_AFTER_OUTPUT" -or
            $Terminal.reason -cne (
                "The authorized failure was injected after real candidate verification and " +
                "dependency capture."
            ) -or
            $Terminal.primary_failure -isnot [System.Collections.IDictionary] -or
            $Terminal.primary_failure.reason_code -cne $Terminal.reason_code -or
            $Terminal.primary_failure.terminal_stage -cne $Terminal.terminal_stage -or
            $Terminal.primary_failure.classification -cne "ReproductionError" -or
            $Terminal.paired_failure_proof -cne "NOT_APPLICABLE" -or
            $Terminal.wrapper_finalization -cne "FAIL_CLOSED_BEFORE_WRAPPER_FINALIZATION"
        ) {
            throw "The compact coordinator terminal did not preserve the injected failure."
        }
    }

    $transactionValidation = Get-MrieTransactionValidation `
        -CoordinatorTerminal $Terminal `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -Scenario $Scenario `
        -ReproductionId $ReproductionId `
        -CoordinatorTransactionPrefix $coordinatorEvidence.transaction_prefix `
        -CapacityTransactionPrefix $capacityDocument.transaction_prefix
    $registry = $transactionValidation.registry
    if (
        $coordinatorEvidence.reservation_sha256 -cne $transactionValidation.reservation_sha256 -or
        $capacityDocument.reservation_sha256 -cne $transactionValidation.reservation_sha256
    ) {
        throw "Out-of-line evidence lost the exact transaction reservation identity."
    }
    $capacityValidation = Get-MrieApplicationCapacityEvidenceValidation `
        -Reference $Terminal.application_capacity_evidence `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -Scenario $Scenario `
        -ReproductionId $ReproductionId `
        -Registry $registry `
        -CleanupSnapshotReference $transactionValidation.cleanup_snapshot.reference `
        -ReservationSha256 $transactionValidation.reservation_sha256
    if (-not (Test-MrieCanonicalEqual `
        -Left $transactionValidation.worker_plan_document.application_capacity_committed_before_worker `
        -Right $capacityValidation.expected_worker_plan_handoff
    )) {
        throw "The worker-plan capacity handoff does not reconcile to the final ledger and remainder."
    }
    foreach ($tailContract in @(
        [ordered]@{
            reference = $Terminal.application_capacity_evidence
            classification = "CAPACITY"
        },
        [ordered]@{
            reference = $Terminal.coordinator_evidence
            classification = "COORDINATOR"
        }
    )) {
        $tailPath = [string]$tailContract.reference.path
        $cleanupRows = @(
            @($transactionValidation.cleanup_snapshot_document.reserved_objects) |
                Where-Object { $_.path -ceq $tailPath }
        )
        if (
            $cleanupRows.Count -ne 1 -or
            $cleanupRows[0].state -cne "ABSENT" -or
            $cleanupRows[0].type -cne "ABSENT" -or
            $cleanupRows[0].classification -cne $tailContract.classification -or
            -not (Test-MrieExactInteger -Value $cleanupRows[0].maximum_bytes) -or
            [int64]$cleanupRows[0].maximum_bytes -ne 8388608 -or
            $tailPath -notin @(
                $transactionValidation.cleanup_snapshot_document.post_cutoff_creation_policy.allowed_create_once_paths
            ) -or
            -not $registry.Contains($tailPath) -or
            -not (Test-MrieCanonicalEqual -Left $registry[$tailPath] -Right ([ordered]@{
                path = $tailPath
                maximum_bytes = 8388608
                classification = $tailContract.classification
                publication = "CREATE_ONCE"
            }))
        ) {
            throw "An out-of-line evidence reference lost its exact cleanup-tail reservation."
        }
    }

    $claim = $execution.worker_claim
    Assert-MrieExactKeys `
        -Mapping $claim `
        -ExpectedKeys (@("bytes", "path", "sha256") + $reducedKeys) `
        -Context "Coordinator worker-claim reference"
    Assert-MrieReducedAssurance `
        -Mapping $claim `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Coordinator worker-claim reference"
    $claimReference = [ordered]@{
        bytes = $claim.bytes
        path = $claim.path
        sha256 = $claim.sha256
    }
    $transactionClaimReference = (
        $transactionValidation.ordered_transition_documents[2].details.worker_claim
    )
    Assert-MrieReferenceIdentityEqual `
        -Left $claimReference `
        -Right $transactionClaimReference `
        -Context "Coordinator terminal worker claim versus worker-plan transition"
    Assert-MrieCleanupSnapshotReference `
        -Reference $claimReference `
        -CleanupSnapshotDocument $transactionValidation.cleanup_snapshot_document `
        -ExpectedClassification "WORKER" `
        -Context "Coordinator terminal worker claim"
    if (-not $registry.Contains([string]$claim.path)) {
        throw "The coordinator worker claim is not reserved."
    }
    $claimRead = Read-MrieCanonicalJsonReference `
        -Reference $claimReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $RunRelativePath `
        -MaximumBytes ([int64]$registry[[string]$claim.path].maximum_bytes) `
        -Context "Coordinator worker claim"
    $claimDocument = $claimRead.document
    Assert-MrieExactKeys `
        -Mapping $claimDocument `
        -ExpectedKeys (@(
            "application_capacity", "argument_contract", "claim_hmac_sha256",
            "claim_nonce", "environment_sha256", "evidence_reservations",
            "handle_contract", "job_contract", "launch_secret_sha256", "mode",
            "monotonic_deadline", "ordinal", "parent_pid", "path_bindings", "plan_path",
            "plan_sha256", "protected_reference_admission", "reproduction_id",
            "runtime_bindings", "runtime_identity_sha256", "scenario", "schema_version",
            "synthetic_fixture_binding", "transaction_id", "worker_executable",
            "worker_executable_sha256", "worker_script", "worker_script_sha256",
            "working_directory"
        ) + $reducedKeys) `
        -Context "Coordinator worker claim document"
    Assert-MrieReducedAssurance `
        -Mapping $claimDocument `
        -ProcessTreeContainment "UNPROVABLE" `
        -Context "Coordinator worker claim document"
    Assert-MrieApplicationCapacityPolicy `
        -Policy $claimDocument.application_capacity `
        -Context "Coordinator worker claim document"
    if (
        $claimDocument.schema_version -cne
            "mrie.phase3d_silver_reproduction_worker_claim.v1" -or
        $claimDocument.mode -cne "REHEARSAL" -or
        $claimDocument.scenario -cne $Scenario -or
        $claimDocument.reproduction_id -cne $ReproductionId -or
        $claimDocument.transaction_id -cne "trusted-synthetic:$ReproductionId`:1" -or
        -not (Test-MrieExactInteger -Value $claimDocument.ordinal) -or
        [int64]$claimDocument.ordinal -ne 1 -or
        [string]$claimDocument.claim_nonce -cnotmatch '^[0-9a-f]{64}$' -or
        [string]$claimDocument.plan_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$claimDocument.launch_secret_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$claimDocument.environment_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$claimDocument.claim_hmac_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $claimDocument.working_directory -cne $ProjectRoot -or
        $claimDocument.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
        $claimDocument.runtime_bindings -isnot [System.Collections.IDictionary]
    ) {
        throw "The coordinator worker claim document lost its exact governed binding."
    }
    $workerPlanDocument = $transactionValidation.worker_plan_document
    if (
        $workerPlanDocument -isnot [System.Collections.IDictionary] -or
        -not (Test-MrieCanonicalEqual `
            -Left $claimDocument `
            -Right $transactionValidation.worker_claim_document) -or
        $claimDocument.plan_path -cne $transactionValidation.worker_plan_reference.path -or
        $claimDocument.plan_sha256 -cne $transactionValidation.worker_plan_reference.sha256 -or
        $workerPlanDocument.mode -cne "REHEARSAL" -or
        $workerPlanDocument.scenario -cne $Scenario -or
        $workerPlanDocument.reproduction_id -cne $ReproductionId -or
        $workerPlanDocument.root -cne $ProjectRoot -or
        $workerPlanDocument.run_root -cne $RunRelativePath -or
        $workerPlanDocument.worker_claim_nonce -cne $claimDocument.claim_nonce -or
        $workerPlanDocument.launch_secret_sha256 -cne $claimDocument.launch_secret_sha256 -or
        $workerPlanDocument.coordinator_sha256 -cne $claimDocument.worker_script_sha256 -or
        -not (Test-MrieExactInteger -Value $workerPlanDocument.parent_pid) -or
        -not (Test-MrieExactInteger -Value $claimDocument.parent_pid) -or
        [int64]$workerPlanDocument.parent_pid -ne [int64]$claimDocument.parent_pid -or
        -not (Test-MrieCanonicalEqual `
            -Left $workerPlanDocument.monotonic_deadline `
            -Right $claimDocument.monotonic_deadline) -or
        -not (Test-MrieCanonicalEqual `
            -Left $workerPlanDocument.application_capacity `
            -Right $claimDocument.application_capacity) -or
        -not (Test-MrieCanonicalEqual `
            -Left $workerPlanDocument.synthetic_fixture_binding `
            -Right $claimDocument.synthetic_fixture_binding)
    ) {
        throw "The worker claim is not the exact child of its worker-plan transition."
    }
    if ($Scenario -ceq "SUCCESS") {
        if (
            $execution.synthetic_fixture_binding -isnot [System.Collections.IDictionary] -or
            $execution.synthetic_fixture_member_manifest -isnot
                [System.Collections.IDictionary] -or
            -not (Test-MrieCanonicalEqual `
                -Left $execution.synthetic_fixture_binding `
                -Right $workerPlanDocument.synthetic_fixture_binding)
        ) {
            throw "The successful execution evidence lost its exact synthetic fixture binding."
        }
        Assert-MrieSyntheticRuntimeFixtureMemberManifest `
            -Manifest $execution.synthetic_fixture_member_manifest `
            -FrozenManifest $workerPlanDocument.synthetic_fixture_binding.member_manifest `
            -Context "successful execution synthetic fixture member manifest"
    }
    $expectedRuntimeBindings = [ordered]@{
        source_binding = $workerPlanDocument.source_binding
        source_projection_sha256 = $workerPlanDocument.source_projection_sha256
        project_wheel_sha256 = $workerPlanDocument.project_wheel_sha256
        installed_site_sha256 = $workerPlanDocument.installed_site_sha256
        dependency_site = $workerPlanDocument.dependency_site
        reduced_worker_projection = $workerPlanDocument.reduced_worker_projection
        source_projection = $workerPlanDocument.source_projection
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $claimDocument.runtime_bindings `
        -Right $expectedRuntimeBindings
    )) {
        throw "The worker claim runtime binding drifted from its exact worker plan."
    }
    $expectedPathBindings = [ordered]@{
        authorized_root = $ProjectRoot
        run_root = $workerPlanDocument.run_root
        fixture_root = $workerPlanDocument.fixture_root
        scratch_root = $RunRelativePath + "/scratch-environment"
        destination = $workerPlanDocument.destination
        worker_plan = $transactionValidation.worker_plan_reference.path
        worker_claim = $workerPlanDocument.worker_claim
        worker_start = $workerPlanDocument.worker_start
        worker_result = $workerPlanDocument.worker_result
        dependency_import_inventory = $workerPlanDocument.dependency_import_inventory
        candidate_complete = $workerPlanDocument.candidate_complete
        terminal = $RunRelativePath + "/terminal.json"
        worker_executable = $claimDocument.worker_executable
        worker_script = $claimDocument.worker_script
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $claimDocument.path_bindings `
        -Right $expectedPathBindings
    )) {
        throw "The worker claim path bindings drifted from its exact worker plan."
    }
    $expectedEvidenceReservations = [ordered]@{
        worker_claim = $workerPlanDocument.worker_claim
        worker_plan = $transactionValidation.worker_plan_reference.path
        worker_start = $workerPlanDocument.worker_start
        worker_result = $workerPlanDocument.worker_result
        dependency_import_inventory = $workerPlanDocument.dependency_import_inventory
        candidate_complete = $workerPlanDocument.candidate_complete
        terminal = $RunRelativePath + "/terminal.json"
        registry = $workerPlanDocument.evidence_reservation
    }
    if (-not (Test-MrieCanonicalEqual `
        -Left $claimDocument.evidence_reservations `
        -Right $expectedEvidenceReservations
    )) {
        throw "The worker claim evidence reservations drifted from its exact worker plan."
    }
    Assert-MrieWorkerClaimExecutionContract `
        -Claim $claimDocument `
        -PlanReference $transactionValidation.worker_plan_reference `
        -ExecutionEvidence $execution `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath
    $workerStartArtifact = Read-MrieCleanupSnapshotArtifact `
        -CleanupSnapshotDocument $transactionValidation.cleanup_snapshot_document `
        -RelativePath $workerPlanDocument.worker_start `
        -ExpectedClassification "WORKER" `
        -MaximumBytes 32768 `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -Context "Coordinator worker-start artifact"
    Assert-MrieWorkerStartArtifact `
        -Document $workerStartArtifact.document `
        -Plan $workerPlanDocument `
        -PlanReference $transactionValidation.worker_plan_reference `
        -ClaimReference $claimReference `
        -Context "Coordinator worker-start artifact"
    $sourceRuntimeArtifact = Read-MrieCleanupSnapshotArtifact `
        -CleanupSnapshotDocument $transactionValidation.cleanup_snapshot_document `
        -RelativePath ($RunRelativePath + "/evidence/artifacts/source-runtime.json") `
        -ExpectedClassification "INVENTORY" `
        -MaximumBytes 8388608 `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -Context "Coordinator source-runtime artifact"
    Assert-MrieSourceRuntimeArtifact `
        -Document $sourceRuntimeArtifact.document `
        -Plan $workerPlanDocument `
        -ExecutionEvidence $execution `
        -RunRelativePath $RunRelativePath `
        -Context "Coordinator source-runtime artifact"
    Assert-MrieWorkerResultArtifact `
        -Document $transactionValidation.worker_result_document `
        -Plan $workerPlanDocument `
        -PlanReference $transactionValidation.worker_plan_reference `
        -ClaimReference $claimReference `
        -CandidateReference $transactionValidation.candidate_complete_reference `
        -CandidateDocument $transactionValidation.candidate_complete_document `
        -DependencyReference $transactionValidation.dependency_import_inventory_reference `
        -DependencyDocument $transactionValidation.dependency_import_inventory_document `
        -Scenario $Scenario `
        -Terminal $Terminal `
        -ExecutionEvidence $execution `
        -CleanupOutputCapacityInventory (
            $transactionValidation.cleanup_snapshot_document.namespace_inventories.output
        ) `
        -ProjectRoot $ProjectRoot `
        -Context "Coordinator worker-result artifact"
    Assert-MrieRetainedFixtureReferenceBinding `
        -FixtureProjection (
            $transactionValidation.terminal_snapshot_document.member_projections.fixture_project
        ) `
        -CandidateDocument $transactionValidation.candidate_complete_document `
        -CompleteFixtureManifest (
            $workerPlanDocument.synthetic_fixture_binding.complete_fixture_manifest
        ) `
        -Context "Coordinator retained fixture reference"

    if ($coordinatorEvidence.commands -isnot [System.Collections.IList]) {
        throw "The coordinator terminal command ledger is not an exact JSON array."
    }
    $commands = @($coordinatorEvidence.commands)
    if ($commands.Count -ne 12 -or $commands.Count -gt 46) {
        throw "The coordinator terminal has an invalid governed-command count."
    }
    $childOutputLabels = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    $validatedCommandDocuments = [System.Collections.Generic.List[object]]::new()
    $validatedCommandRecords = [System.Collections.Generic.List[object]]::new()
    $gitRuntimeClosureIdentity = $null
    for ($commandIndex = 0; $commandIndex -lt $commands.Count; $commandIndex += 1) {
        $command = $commands[$commandIndex]
        if ($command -isnot [System.Collections.IDictionary]) {
            throw "A coordinator command reference is invalid."
        }
        Assert-MrieExactKeys `
            -Mapping $command `
            -ExpectedKeys (@("application_capacity", "bytes", "path", "sha256") + $reducedKeys) `
            -Context "Coordinator command reference"
        Assert-MrieReducedAssurance `
            -Mapping $command `
            -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
            -Context "Coordinator command reference"
        $commandValidation = Get-MrieCommandEvidenceValidation `
            -Reference $command `
            -ProjectRoot $ProjectRoot `
            -RunRelativePath $RunRelativePath `
            -Scenario $Scenario `
            -Ordinal ($commandIndex + 1) `
            -CommandCount $commands.Count `
            -Registry $registry `
            -CleanupSnapshotDocument $transactionValidation.cleanup_snapshot_document
        if (-not (Test-MrieCanonicalEqual `
            -Left $claimDocument.application_capacity `
            -Right $command.application_capacity
        )) {
            throw "A governed command capacity policy drifted from the exact worker claim."
        }
        if ($commandIndex -eq 11) {
            $finalWorkerArguments = @($commandValidation.invocation_projection.argv)
            if (
                $finalWorkerArguments.Count -ne 14 -or
                [string]$finalWorkerArguments[11] -cne $claimReference.sha256 -or
                [string]$finalWorkerArguments[13] -cne
                    $transactionValidation.worker_plan_reference.sha256
            ) {
                throw "The final worker command lost its exact worker-claim or worker-plan hash binding."
            }
        }
        $null = $validatedCommandDocuments.Add($commandValidation.document)
        $null = $validatedCommandRecords.Add([ordered]@{
            ordinal = $commandIndex + 1
            reference = $command
            document = $commandValidation.document
            invocation_projection = $commandValidation.invocation_projection
        })
        if ($commandIndex -lt 8) {
            $closureIdentity = [string](
                $commandValidation.executable_identity.external_runtime_closure_identity
            )
            if ([string]::IsNullOrEmpty($closureIdentity)) {
                throw "A governed Git command omitted its frozen external-runtime closure identity."
            }
            if ($null -eq $gitRuntimeClosureIdentity) {
                $gitRuntimeClosureIdentity = $closureIdentity
            }
            elseif ($closureIdentity -cne $gitRuntimeClosureIdentity) {
                throw "Governed Git command closure identities are not exact and identical."
            }
        }
        if ($null -ne $commandValidation.child_output_label) {
            if (-not $childOutputLabels.Add([string]$commandValidation.child_output_label)) {
                throw "A governed child-output reservation label was reused."
            }
        }
    }
    if (
        $childOutputLabels.Count -ne 2 -or
        -not $childOutputLabels.Contains("git-archive-000") -or
        -not $childOutputLabels.Contains("wheel-build-001")
    ) {
        throw "The exact governed child-output reservations are incomplete."
    }
    Assert-MrieExactGovernedCommandLedger `
        -Records ([object[]]$validatedCommandRecords.ToArray()) `
        -GitEvidence $execution.git `
        -Plan $workerPlanDocument `
        -PlanReference $transactionValidation.worker_plan_reference `
        -Claim $claimDocument `
        -ClaimReference $claimReference `
        -SourceRuntime $sourceRuntimeArtifact.document `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath
    $sourceArchiveArguments = @($validatedCommandRecords[7].invocation_projection.argv)
    $sourceArchiveAbsolutePath = [System.IO.Path]::GetFullPath((Join-Path `
        $ProjectRoot `
        ([string]$sourceRuntimeArtifact.document.source_archive_relative_path).Replace("/", "\")
    ))
    $expectedSourceArchiveArguments = @(
        [string]$sourceArchiveArguments[0],
        "--no-pager", "--no-optional-locks", "--no-replace-objects", "-C", $ProjectRoot,
        "-c", "core.fsmonitor=false", "-c", "core.hooksPath=NUL",
        "-c", "core.excludesFile=NUL", "-c", "core.attributesFile=NUL",
        "-c", "diff.external=", "-c", "interactive.diffFilter=",
        "-c", "protocol.allow=never", "archive", "--format=tar",
        "--output=$sourceArchiveAbsolutePath", [string]$sourceRuntimeArtifact.document.source_commit
    )
    if (-not (Test-MrieCanonicalEqual `
        -Left $sourceArchiveArguments `
        -Right $expectedSourceArchiveArguments
    )) {
        throw "The governed source-runtime artifact is not bound to the exact Git archive command."
    }

    if ($Scenario -ceq "SUCCESS") {
        $offlineGuard = $execution.offline_runtime_guard
        if ($offlineGuard -isnot [System.Collections.IDictionary]) {
            throw "The successful execution evidence has no offline runtime guard."
        }
        Assert-MrieExactKeys `
            -Mapping $offlineGuard `
            -ExpectedKeys @(
                "blocked_attempt_detected", "blocked_event_prefixes", "live_provider_modules",
                "network_audit_hook", "status"
            ) `
            -Context "Coordinator offline runtime guard"
        $expectedBlockedPrefixes = @(
            "os.exec", "os.fork", "os.posix_spawn", "os.spawn", "os.startfile", "os.system",
            "socket.", "subprocess.Popen"
        )
        if (
            $offlineGuard.blocked_event_prefixes -isnot [System.Collections.IList] -or
            $offlineGuard.status -cne "ACTIVE_FAIL_CLOSED" -or
            -not (Test-MrieExactBoolean -Value $offlineGuard.network_audit_hook -Expected $true) -or
            $offlineGuard.live_provider_modules -cne "ABSENT" -or
            -not (Test-MrieExactBoolean `
                -Value $offlineGuard.blocked_attempt_detected -Expected $false) -or
            -not (Test-MrieCanonicalEqual `
                -Left @($offlineGuard.blocked_event_prefixes) `
                -Right $expectedBlockedPrefixes)
        ) {
            throw "The successful execution evidence lost its exact offline runtime guard."
        }
        if (
            $execution.boundaries -isnot [System.Collections.IDictionary] -or
            -not (Test-MrieCanonicalEqual `
                -Left $execution.boundaries.runtime_network_guard `
                -Right $offlineGuard)
        ) {
            throw "The successful execution boundary lost its offline runtime-guard binding."
        }
        $retainedEvidence = $execution.retained_evidence
        if ($retainedEvidence -isnot [System.Collections.IDictionary]) {
            throw "The successful execution evidence has no retained-path declaration."
        }
        Assert-MrieExactKeys `
            -Mapping $retainedEvidence `
            -ExpectedKeys @("fixture", "output", "run_root") `
            -Context "Coordinator retained execution evidence"
        if (-not (Test-MrieCanonicalEqual -Left $retainedEvidence -Right ([ordered]@{
            run_root = $RunRelativePath
            fixture = $RunRelativePath + "/fixtures/project"
            output = $RunRelativePath + "/fixtures/project/data/silver/reproduced"
        }))) {
            throw "The successful execution evidence retained-path declaration drifted."
        }

        $stable = $execution.stable_equivalence
        if ($stable -isnot [System.Collections.IDictionary]) {
            throw "The successful execution evidence has no stable-equivalence result."
        }
        Assert-MrieExactKeys `
            -Mapping $stable `
            -ExpectedKeys @(
                "accepted_manifest_sha256", "accepted_partition_sha256",
                "accepted_stable_row_sha256", "coverage_equal", "manifest_volatile_fields",
                "parent_raw_identity_equal", "partition_volatile_fields",
                "physical_hash_difference_reason", "physical_partition_hashes_equal",
                "quality_decisions_equal", "quality_volatile_fields", "record_count",
                "reproduced_manifest_sha256", "reproduced_partition_sha256",
                "reproduced_stable_row_sha256", "result", "row_volatile_fields",
                "run_decisions_equal", "run_volatile_fields", "stable_manifest_equal",
                "stable_manifest_sha256", "stable_rows_equal"
            ) `
            -Context "Coordinator stable-equivalence evidence"
        foreach ($listKey in @(
            "manifest_volatile_fields", "partition_volatile_fields", "quality_volatile_fields",
            "row_volatile_fields", "run_volatile_fields"
        )) {
            if ($stable[$listKey] -isnot [System.Collections.IList]) {
                throw "The stable-equivalence field '$listKey' is not an exact JSON array."
            }
        }
        $expectedVolatileFields = [ordered]@{
            row_volatile_fields = @("created_at", "processing_time", "run_id")
            manifest_volatile_fields = @(
                "code_identity", "configuration_fingerprint", "created_at",
                "quality_manifest_id", "run_id"
            )
            partition_volatile_fields = @("byte_count", "path", "sha256")
            quality_volatile_fields = @("evaluated_at", "quality_manifest_id", "run_id")
            run_volatile_fields = @(
                "completed_at", "code_identity", "configuration_fingerprint", "created_at",
                "run_id", "started_at"
            )
        }
        foreach ($listKey in $expectedVolatileFields.Keys) {
            if (-not (Test-MrieCanonicalEqual `
                -Left @($stable[$listKey]) `
                -Right $expectedVolatileFields[$listKey])) {
                throw "The stable-equivalence volatility policy '$listKey' drifted."
            }
        }
        foreach ($booleanKey in @(
            "coverage_equal", "parent_raw_identity_equal", "quality_decisions_equal",
            "run_decisions_equal", "stable_manifest_equal", "stable_rows_equal"
        )) {
            if (-not (Test-MrieExactBoolean -Value $stable[$booleanKey] -Expected $true)) {
                throw "The stable-equivalence condition '$booleanKey' did not pass exactly."
            }
        }
        foreach ($hashKey in @(
            "accepted_manifest_sha256", "accepted_partition_sha256",
            "accepted_stable_row_sha256", "reproduced_manifest_sha256",
            "reproduced_partition_sha256", "reproduced_stable_row_sha256",
            "stable_manifest_sha256"
        )) {
            if (
                $stable[$hashKey] -isnot [string] -or
                [string]$stable[$hashKey] -cnotmatch '^[0-9A-F]{64}$'
            ) {
                throw "The stable-equivalence hash '$hashKey' is invalid."
            }
        }
        if (
            $stable.result -cne "STABLE_EQUIVALENCE_CONFIRMED" -or
            -not (Test-MrieExactBoolean `
                -Value $stable.physical_partition_hashes_equal -Expected $false) -or
            -not (Test-MrieExactInteger -Value $stable.record_count) -or
            [int64]$stable.record_count -ne 92 -or
            $stable.accepted_stable_row_sha256 -cne
                $stable.reproduced_stable_row_sha256 -or
            $stable.physical_hash_difference_reason -cne
                "truthful run_id, processing_time, and created_at differ"
        ) {
            throw "The successful stable-equivalence result drifted."
        }

        $finalization = $Terminal.wrapper_finalization
        Assert-MrieExactKeys `
            -Mapping $finalization `
            -ExpectedKeys @(
                "accepted_status_owner", "closed_stdin_required",
                "coordinator_terminal_path", "outer_job_final_empty_required",
                "outer_stream_capture_required", "publication", "reserved_file_count",
                "reserved_maximum_bytes", "reserved_total_maximum_bytes", "schema_version",
                "status", "wrapper_pending_terminal_path", "wrapper_terminal_path"
            ) `
            -Context "Coordinator wrapper-finalization reservation"
        if (
            $finalization.schema_version -cne "mrie.phase3d_wrapper_finalization.v1" -or
            $finalization.status -cne "REQUIRED_BEFORE_ACCEPTED_SUCCESS" -or
            $finalization.coordinator_terminal_path -cne
                ($RunRelativePath + "/coordinator-terminal.json") -or
            $finalization.wrapper_terminal_path -cne ($RunRelativePath + "/terminal.json") -or
            $finalization.wrapper_pending_terminal_path -cne
                ($RunRelativePath + "/terminal.json.pending") -or
            -not (Test-MrieExactInteger -Value $finalization.reserved_file_count) -or
            [int64]$finalization.reserved_file_count -ne 2 -or
            -not (Test-MrieExactInteger -Value $finalization.reserved_maximum_bytes) -or
            [int64]$finalization.reserved_maximum_bytes -ne 32768 -or
            -not (Test-MrieExactInteger -Value $finalization.reserved_total_maximum_bytes) -or
            [int64]$finalization.reserved_total_maximum_bytes -ne 65536 -or
            $finalization.publication -cne (
                "CREATE_PENDING_FLUSH_READBACK_NATIVE_NO_REPLACE_WRITE_THROUGH_" +
                "POST_COMMIT_READBACK"
            ) -or
            $finalization.accepted_status_owner -cne "POWERSHELL7_PUBLIC_WRAPPER_ONLY" -or
            -not (Test-MrieExactBoolean `
                -Value $finalization.outer_job_final_empty_required -Expected $true) -or
            -not (Test-MrieExactBoolean `
                -Value $finalization.outer_stream_capture_required -Expected $true) -or
            -not (Test-MrieExactBoolean -Value $finalization.closed_stdin_required -Expected $true)
        ) {
            throw "The coordinator wrapper-finalization reservation drifted."
        }
        Assert-MrieExactKeys `
            -Mapping $execution.candidate_output_inventory `
            -ExpectedKeys @("file_count", "sha256", "total_bytes") `
            -Context "Coordinator candidate output inventory"
        if (
            -not (Test-MrieExactInteger -Value $execution.candidate_output_inventory.file_count) -or
            $execution.candidate_output_inventory.file_count -lt 1 -or
            -not (Test-MrieExactInteger -Value $execution.candidate_output_inventory.total_bytes) -or
            $execution.candidate_output_inventory.total_bytes -lt 1 -or
            [string]$execution.candidate_output_inventory.sha256 -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "The coordinator candidate output inventory is invalid."
        }
        $cleanupOutputProjection = (
            $transactionValidation.cleanup_snapshot_document.member_projections.output
        )
        if (
            $cleanupOutputProjection -isnot [System.Collections.IDictionary] -or
            $cleanupOutputProjection.state -cne "PRESENT"
        ) {
            throw "The successful coordinator terminal has no retained cleanup output projection."
        }
        $validatedCandidateOutputInventory = [ordered]@{
            file_count = $cleanupOutputProjection.file_count
            total_bytes = $cleanupOutputProjection.total_bytes
            sha256 = $cleanupOutputProjection.projection_sha256
        }
        if (-not (Test-MrieCanonicalEqual `
            -Left $execution.candidate_output_inventory `
            -Right $validatedCandidateOutputInventory
        )) {
            throw (
                "The coordinator candidate output inventory is not the exact cleanup output " +
                "member projection."
            )
        }
    }
    else {
        $validatedCandidateOutputInventory = $null
        Assert-MrieExactKeys `
            -Mapping $Terminal.primary_failure `
            -ExpectedKeys @("classification", "reason_code", "terminal_stage") `
            -Context "Coordinator primary failure"
        if (
            $Terminal.reason_code -cne "INJECTED_FAILURE_AFTER_OUTPUT" -or
            $Terminal.reason -cne (
                "The authorized failure was injected after real candidate verification and " +
                "dependency capture."
            ) -or
            $Terminal.primary_failure.reason_code -cne $Terminal.reason_code -or
            $Terminal.primary_failure.terminal_stage -cne $Terminal.terminal_stage -or
            $Terminal.primary_failure.classification -cne "ReproductionError"
        ) {
            throw "The coordinator did not preserve the exact injected primary failure."
        }
    }
    return [ordered]@{
        application_capacity = $capacityValidation
        application_capacity_reference = $Terminal.application_capacity_evidence
        candidate_output_inventory = $validatedCandidateOutputInventory
        claim_document = $claimDocument
        command_documents = [object[]]$validatedCommandDocuments.ToArray()
        command_records = [object[]]$validatedCommandRecords.ToArray()
        coordinator_evidence = $coordinatorEvidence
        coordinator_evidence_reference = $Terminal.coordinator_evidence
        execution_evidence = $execution
        git_runtime_closure_identity = $gitRuntimeClosureIdentity
        public_provenance = $provenance
        source_runtime_document = $sourceRuntimeArtifact.document
        source_runtime_reference = $sourceRuntimeArtifact.reference
        transaction = $transactionValidation
        worker_start_document = $workerStartArtifact.document
        worker_start_reference = $workerStartArtifact.reference
    }
}

function ConvertTo-MriePairNormalizedString {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Value,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $false)]
        [string]$Key = "",

        [Parameter(Mandatory = $false)]
        [string]$ParentKey = ""
    )

    $absoluteRunPath = Join-Path $ProjectRoot ($RunRelativePath.Replace("/", "\"))
    $normalized = $Value.Replace($absoluteRunPath, "<PAIR_RUN_ROOT>")
    $normalized = $normalized.Replace($RunRelativePath, "<PAIR_RUN_ROOT>")
    $normalized = $normalized.Replace(
        $RunRelativePath.Replace("/", "\"),
        "<PAIR_RUN_ROOT>"
    )
    if (
        $Key -cin @("arguments", "argv") -and
        $normalized -ceq $ReproductionId
    ) {
        return "<PAIR_REPRODUCTION_ID>"
    }
    return $normalized
}

function ConvertTo-MriePairNormalizedValue {
    param(
        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [object]$Value,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId,

        [Parameter(Mandatory = $false)]
        [string]$Key = "",

        [Parameter(Mandatory = $false)]
        [string]$ParentKey = ""
    )

    if ($Key -ceq "scenario") {
        return "<PAIR_SCENARIO>"
    }
    if ($Key -ceq "reproduction_id") {
        return "<PAIR_REPRODUCTION_ID>"
    }
    if ($Key -ceq "transaction_id") {
        return "<PAIR_TRANSACTION_ID>"
    }
    if ($Key -cin @(
        "claim_nonce", "claim_hmac_sha256", "deadline_utc", "environment_sha256",
        "launch_secret_sha256", "monotonic_deadline", "nonce", "plan_sha256",
        "provenance_sha256", "reservation_sha256", "secret_sha256",
        "worker_plan_sha256"
    )) {
        return "<PAIR_AUTHENTICATED_PER_RUN_VALUE>"
    }
    if (
        $Key -ceq "parent_pid" -and
        $ParentKey -cin @("worker_claim", "worker_plan")
    ) {
        return "<PAIR_COORDINATOR_PARENT_PID>"
    }
    if ($Key -ceq "worker_claim_nonce" -and $ParentKey -ceq "worker_plan") {
        return "<PAIR_WORKER_CLAIM_NONCE>"
    }
    if ($Key -ceq "name" -and $ParentKey -ceq "job_contract") {
        return "<PAIR_JOB_NAME>"
    }
    if ($Value -is [System.Collections.IDictionary]) {
        $names = [string[]]@($Value.Keys | ForEach-Object { [string]$_ })
        [Array]::Sort($names, [System.StringComparer]::Ordinal)
        $normalized = [ordered]@{}
        foreach ($name in $names) {
            $normalized[$name] = ConvertTo-MriePairNormalizedValue `
                -Value $Value[$name] `
                -ProjectRoot $ProjectRoot `
                -RunRelativePath $RunRelativePath `
                -ReproductionId $ReproductionId `
                -Key $name `
                -ParentKey $Key
        }
        if (
            $normalized.Count -eq 3 -and
            $normalized.Contains("bytes") -and
            $normalized.Contains("path") -and
            $normalized.Contains("sha256") -and
            $Key -ceq "genesis" -and
            $ParentKey -cin @("evidence_reservation", "registry")
        ) {
            $normalized.bytes = "<PAIR_REFERENCE_BYTES>"
            $normalized.sha256 = "<PAIR_REFERENCE_SHA256>"
        }
        return $normalized
    }
    if ($Value -is [System.Collections.IEnumerable] -and $Value -isnot [string]) {
        $normalizedItems = [System.Collections.Generic.List[object]]::new()
        foreach ($item in $Value) {
            $null = $normalizedItems.Add((ConvertTo-MriePairNormalizedValue `
                -Value $item `
                -ProjectRoot $ProjectRoot `
                -RunRelativePath $RunRelativePath `
                -ReproductionId $ReproductionId `
                -Key $Key `
                -ParentKey $ParentKey))
        }
        return ,([object[]]$normalizedItems.ToArray())
    }
    if ($Value -is [string]) {
        return ConvertTo-MriePairNormalizedString `
            -Value $Value `
            -ProjectRoot $ProjectRoot `
            -RunRelativePath $RunRelativePath `
            -ReproductionId $ReproductionId `
            -Key $Key `
            -ParentKey $ParentKey
    }
    return $Value
}

function Set-MriePairNormalizedBuildInventoryHash {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ReducedProjection,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    Assert-MrieExactKeys `
        -Mapping $ReducedProjection `
        -ExpectedKeys @(
            "build_import_inventory", "complete_import_inventory", "full_wheel_role",
            "inventory_sha256", "member_count", "members", "network_capable_modules_excluded",
            "network_import_count", "remote_url_count", "status"
        ) `
        -Context "$Context reduced worker projection"
    $buildInventory = $ReducedProjection.build_import_inventory
    if ($buildInventory -isnot [System.Collections.IDictionary]) {
        throw "$Context build-import inventory reference is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory `
        -ExpectedKeys @(
            "audit_import_event_count", "audit_import_name_count", "audit_import_names_sha256",
            "bootstrap_identity", "bytes", "cached_origin_total_bytes", "category_counts",
            "child_output_observed", "executed_code_member_count", "executed_code_total_bytes",
            "loaded_code_total_bytes", "loaded_member_count", "loaded_total_bytes",
            "native_load_member_count", "non_file_module_count", "path", "schema_version",
            "project_wheel", "retained_wheelhouse_output", "sha256",
            "source_tree_disposition", "status", "unresolved_audit_import_name_count"
        ) `
        -Context "$Context build-import inventory reference"
    Assert-MrieExactKeys `
        -Mapping $buildInventory.bootstrap_identity `
        -ExpectedKeys @("bytes", "origin", "sha256") `
        -Context "$Context build-import bootstrap identity"
    Assert-MrieExactKeys `
        -Mapping $buildInventory.category_counts `
        -ExpectedKeys @("DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME") `
        -Context "$Context build-import category counts"
    if ($buildInventory.child_output_observed -isnot [System.Collections.IDictionary]) {
        throw "$Context build-import child-output observation is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory.child_output_observed `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "$Context build-import child-output observation"
    if (
        $buildInventory.project_wheel -isnot [System.Collections.IDictionary] -or
        $buildInventory.retained_wheelhouse_output -isnot [System.Collections.IDictionary]
    ) {
        throw "$Context build-import retained wheelhouse evidence is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $buildInventory.project_wheel `
        -ExpectedKeys @("bytes", "sha256") `
        -Context "$Context build-import project wheel"
    Assert-MrieExactKeys `
        -Mapping $buildInventory.retained_wheelhouse_output `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "$Context build-import retained wheelhouse output"
    foreach ($key in @(
        "audit_import_event_count", "audit_import_name_count", "bytes",
        "cached_origin_total_bytes", "executed_code_member_count", "executed_code_total_bytes",
        "loaded_code_total_bytes", "loaded_member_count", "loaded_total_bytes",
        "native_load_member_count", "non_file_module_count", "unresolved_audit_import_name_count"
    )) {
        if (
            -not (Test-MrieExactInteger -Value $buildInventory[$key]) -or
            [int64]$buildInventory[$key] -lt 0
        ) {
            throw "$Context build-import inventory field '$key' is invalid."
        }
    }
    foreach ($key in @("DEPENDENCY_SITE", "TRANSFORMED_PROJECT_SOURCE", "TRUSTED_HOST_RUNTIME")) {
        if (
            -not (Test-MrieExactInteger -Value $buildInventory.category_counts[$key]) -or
            [int64]$buildInventory.category_counts[$key] -lt 0
        ) {
            throw "$Context build-import category '$key' is invalid."
        }
    }
    if (
        $buildInventory.schema_version -cne "mrie.phase3d_setuptools_build_import_inventory.v6" -or
        $buildInventory.status -cne
            "BOUNDED_EVENT_LOADER_EXEC_LEDGER__NATIVE_TRANSITIVE_LOADS_TRUSTED" -or
        $buildInventory.path -cne
            "<PAIR_RUN_ROOT>/evidence/artifacts/build-import-inventory.json" -or
        [int64]$buildInventory.bytes -lt 1 -or
        [int64]$buildInventory.bytes -gt 8388608 -or
        [string]$buildInventory.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$buildInventory.audit_import_names_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $buildInventory.source_tree_disposition -cne "REMOVED_AFTER_WHEEL_EXTRACTION" -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.file_count) -or
        [int64]$buildInventory.child_output_observed.file_count -lt 2 -or
        [int64]$buildInventory.child_output_observed.file_count -gt 64 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.directory_count) -or
        [int64]$buildInventory.child_output_observed.directory_count -lt 0 -or
        [int64]$buildInventory.child_output_observed.directory_count -gt 32 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.child_output_observed.total_bytes) -or
        [int64]$buildInventory.child_output_observed.total_bytes -le `
            [int64]$buildInventory.bytes -or
        [int64]$buildInventory.child_output_observed.total_bytes -gt 67108864 -or
        -not (Test-MrieExactInteger -Value $buildInventory.project_wheel.bytes) -or
        [int64]$buildInventory.project_wheel.bytes -lt 1 -or
        [int64]$buildInventory.project_wheel.bytes -gt 67108864 -or
        $buildInventory.project_wheel.sha256 -isnot [string] -or
        [string]$buildInventory.project_wheel.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.file_count) -or
        [int64]$buildInventory.retained_wheelhouse_output.file_count -ne 2 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.directory_count) -or
        [int64]$buildInventory.retained_wheelhouse_output.directory_count -ne 0 -or
        -not (Test-MrieExactInteger `
            -Value $buildInventory.retained_wheelhouse_output.total_bytes) -or
        [int64]$buildInventory.retained_wheelhouse_output.total_bytes -ne (
            [int64]$buildInventory.bytes + [int64]$buildInventory.project_wheel.bytes
        ) -or
        [int64]$buildInventory.child_output_observed.total_bytes -lt `
            [int64]$buildInventory.retained_wheelhouse_output.total_bytes -or
        -not (Test-MrieExactInteger -Value $buildInventory.bootstrap_identity.bytes) -or
        [int64]$buildInventory.bootstrap_identity.bytes -lt 1 -or
        $buildInventory.bootstrap_identity.origin -cne "<coordinator--c-bootstrap>" -or
        [string]$buildInventory.bootstrap_identity.sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "$Context build-import inventory lost its exact derived-reference contract."
    }
    foreach ($key in @(
        "cached_origin_total_bytes", "executed_code_total_bytes", "loaded_code_total_bytes"
    )) {
        if ([int64]$buildInventory[$key] -gt 67108864) {
            throw "$Context build-import run-path-derived total '$key' exceeded its bound."
        }
        $buildInventory[$key] = "<PAIR_BUILD_IMPORT_RUN_PATH_DERIVED_TOTAL_BYTES>"
    }
    $buildInventory.child_output_observed.total_bytes = `
        "<PAIR_BUILD_CHILD_OUTPUT_TOTAL_BYTES>"
    $buildInventory.retained_wheelhouse_output.total_bytes = `
        "<PAIR_RETAINED_WHEELHOUSE_TOTAL_BYTES>"
    $buildInventory.bytes = "<PAIR_BUILD_IMPORT_INVENTORY_BYTES>"
    $buildInventory.sha256 = "<PAIR_BUILD_IMPORT_INVENTORY_SHA256>"
}

function Set-MriePairNormalizedCapacityHandoff {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$WorkerPlan,

        [Parameter(Mandatory = $true)]
        [string]$Context
    )

    $handoff = $WorkerPlan.application_capacity_committed_before_worker
    if ($handoff -isnot [System.Collections.IDictionary]) {
        throw "$Context application-capacity handoff is invalid."
    }
    Assert-MrieExactKeys `
        -Mapping $handoff `
        -ExpectedKeys @("directory_count", "file_count", "total_bytes") `
        -Context "$Context application-capacity handoff"
    foreach ($key in @("directory_count", "file_count", "total_bytes")) {
        $maximum = if ($key -ceq "total_bytes") { [int64]536870912 } else { [int64]20000 }
        if (
            -not (Test-MrieExactInteger -Value $handoff[$key]) -or
            [int64]$handoff[$key] -lt 0 -or
            [int64]$handoff[$key] -gt $maximum
        ) {
            throw "$Context application-capacity handoff field '$key' is invalid."
        }
    }
    $handoff.total_bytes = "<PAIR_PREWORKER_COMMITTED_TOTAL_BYTES>"
}

function Get-MriePairNormalizedCommandProjection {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Record,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$ReproductionId
    )

    if (-not (Test-MrieExactInteger -Value $Record.ordinal)) {
        throw "A pair command record has no exact ordinal."
    }
    $ordinal = [int]$Record.ordinal
    $normalizedReference = ConvertTo-MriePairNormalizedValue `
        -Value $Record.reference `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -ReproductionId $ReproductionId `
        -Key "reference"
    $normalizedReference.bytes = "<PAIR_COMMAND_DOCUMENT_BYTES>"
    $normalizedReference.sha256 = "<PAIR_COMMAND_DOCUMENT_SHA256>"

    $normalizedDocument = ConvertTo-MriePairNormalizedValue `
        -Value $Record.document `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -ReproductionId $ReproductionId `
        -Key "command_document"
    foreach ($timingKey in @(
        "started_at_utc", "completed_at_utc", "elapsed_monotonic_milliseconds",
        "stage_budget_milliseconds"
    )) {
        $normalizedDocument[$timingKey] = "<PAIR_COMMAND_TIMING>"
    }
    if ($ordinal -eq 12) {
        $normalizedDocument.exit_code = "<PAIR_FINAL_WORKER_EXIT_CODE>"
    }
    if ($ordinal -eq 10) {
        $wheelChildReservation = $normalizedDocument.child_output_reservation
        if (
            $wheelChildReservation -isnot [System.Collections.IDictionary] -or
            $wheelChildReservation.label -cne "wheel-build-001" -or
            $wheelChildReservation.post_exit_observed -isnot [System.Collections.IDictionary]
        ) {
            throw "The wheel-build command lost its exact child-output reservation."
        }
        $wheelChildReservation.post_exit_observed.total_bytes = (
            "<PAIR_WHEEL_BUILD_RUN_PATH_DERIVED_TOTAL_BYTES>"
        )
    }
    if ($ordinal -ge 9) {
        foreach ($streamName in @("stdout", "stderr")) {
            $stream = $normalizedDocument[$streamName]
            foreach ($streamKey in @("sha256", "tail_base64", "tail_bytes", "total_bytes")) {
                $stream[$streamKey] = "<PAIR_FINAL_WORKER_STREAM_CONTENT>"
            }
        }
    }
    $compactInvocation = $normalizedDocument.invocation_identity
    $compactInvocation.argv.canonical_bytes = "<PAIR_ARGUMENT_CANONICAL_BYTES>"
    $compactInvocation.argv.sha256 = "<PAIR_ARGUMENT_SHA256>"
    $compactInvocation.environment.canonical_bytes = "<PAIR_ENVIRONMENT_CANONICAL_BYTES>"
    $compactInvocation.environment.sha256 = "<PAIR_ENVIRONMENT_SHA256>"
    $compactInvocation.projection.bytes = "<PAIR_INVOCATION_PROJECTION_BYTES>"
    $compactInvocation.projection.sha256 = "<PAIR_INVOCATION_PROJECTION_SHA256>"
    if (
        ([string]$compactInvocation.executable.path).Contains("<PAIR_RUN_ROOT>")
    ) {
        $compactInvocation.executable.file_index = "<PAIR_EXECUTABLE_FILE_INDEX>"
        $compactInvocation.executable.volume_serial = "<PAIR_EXECUTABLE_VOLUME_SERIAL>"
    }
    if (
        ([string]$compactInvocation.working_directory.path).Contains("<PAIR_RUN_ROOT>")
    ) {
        $compactInvocation.working_directory.device = "<PAIR_DIRECTORY_DEVICE>"
        $compactInvocation.working_directory.inode = "<PAIR_DIRECTORY_INODE>"
    }

    $normalizedProjection = ConvertTo-MriePairNormalizedValue `
        -Value $Record.invocation_projection `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $RunRelativePath `
        -ReproductionId $ReproductionId `
        -Key "invocation_projection"
    if ($ordinal -eq 12) {
        $workerArguments = @($Record.invocation_projection.argv)
        $expectedWorkerClaimPath = Join-Path $ProjectRoot (
            ($RunRelativePath + "/evidence/artifacts/worker-claim.json").Replace("/", "\")
        )
        $expectedWorkerPlanPath = Join-Path $ProjectRoot (
            ($RunRelativePath + "/evidence/artifacts/worker-plan.json").Replace("/", "\")
        )
        $expectedWorkerScriptPath = Join-Path $ProjectRoot "scripts\phase3_silver_reproduction.py"
        $expectedWorkerFlags = @("-I", "-S", "-B", "-P", "-c")
        $workerFlagShapeValid = $true
        if ($workerArguments.Count -eq 14) {
            for ($flagIndex = 0; $flagIndex -lt $expectedWorkerFlags.Count; $flagIndex += 1) {
                if ($workerArguments[$flagIndex + 1] -cne $expectedWorkerFlags[$flagIndex]) {
                    $workerFlagShapeValid = $false
                }
            }
        }
        else {
            $workerFlagShapeValid = $false
        }
        try {
            $workerRootArgument = [IO.Path]::GetFullPath([string]$workerArguments[7])
            $workerScriptArgument = [IO.Path]::GetFullPath([string]$workerArguments[8])
            $workerClaimArgument = [IO.Path]::GetFullPath([string]$workerArguments[10])
            $workerPlanArgument = [IO.Path]::GetFullPath([string]$workerArguments[12])
        }
        catch {
            throw "The final worker argv does not contain exact bound paths."
        }
        if (
            -not $workerFlagShapeValid -or
            -not $workerRootArgument.Equals($ProjectRoot, [StringComparison]::OrdinalIgnoreCase) -or
            -not $workerScriptArgument.Equals(
                $expectedWorkerScriptPath,
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            -not $workerClaimArgument.Equals(
                $expectedWorkerClaimPath,
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            -not $workerPlanArgument.Equals(
                $expectedWorkerPlanPath,
                [StringComparison]::OrdinalIgnoreCase
            ) -or
            [string]$workerArguments[9] -cne $coordinatorSha256 -or
            [string]$workerArguments[11] -cnotmatch '^[0-9A-F]{64}$' -or
            [string]$workerArguments[13] -cnotmatch '^[0-9A-F]{64}$'
        ) {
            throw "The final worker argv escaped its exact claim/plan binding shape."
        }
        $normalizedProjection.argv[11] = "<PAIR_WORKER_CLAIM_SHA256>"
        $normalizedProjection.argv[13] = "<PAIR_WORKER_PLAN_SHA256>"
    }
    $dynamicEnvironmentNames = @(
        "GIT_CONFIG_GLOBAL", "HOME", "MRIE_PHASE3D_GATE_CLAIM",
        "MRIE_PHASE3D_GATE_CLAIM_SHA256", "MRIE_PHASE3D_GATE_LAUNCH_SECRET",
        "MRIE_PHASE3D_GATE_PLAN", "MRIE_PHASE3D_GATE_PLAN_SHA256",
        "MRIE_PHASE3D_LAUNCH_SECRET", "PSModulePath", "TEMP", "TMP", "USERPROFILE",
        "XDG_CONFIG_HOME"
    )
    if ($ordinal -ge 8) {
        foreach ($entry in @($normalizedProjection.environment)) {
            if ([string]$entry.name -cin $dynamicEnvironmentNames) {
                $entry.value_sha256 = "<PAIR_DYNAMIC_ENVIRONMENT_VALUE_SHA256>"
                $entry.value_utf8_bytes = "<PAIR_DYNAMIC_ENVIRONMENT_VALUE_BYTES>"
            }
        }
    }
    return [ordered]@{
        ordinal = $ordinal
        reference = $normalizedReference
        document = $normalizedDocument
        invocation_projection = $normalizedProjection
    }
}

function Get-MrieRetainedFailureRunVerification {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$FailureRunRelativePath,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PreWrapperCommitCensus,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$PublicTerminalReference,

        [Parameter(Mandatory = $true)]
        [System.Diagnostics.Stopwatch]$PublicClock,

        [Parameter(Mandatory = $true)]
        [int64]$PublicDeadlineMilliseconds
    )

    $terminalRelativePath = $FailureRunRelativePath + "/terminal.json"
    if (
        -not (Test-MrieCanonicalRelativePath -Path $FailureRunRelativePath) -or
        $PreWrapperCommitCensus.schema_version -cne
            "mrie.phase3d_pre_wrapper_commit_census.v1" -or
        $PreWrapperCommitCensus.cutoff -cne "PRE_WRAPPER_COMMIT" -or
        -not (Test-MrieExactBoolean `
            -Value $PreWrapperCommitCensus.wrapper_final_absent -Expected $true) -or
        -not (Test-MrieExactBoolean `
            -Value $PreWrapperCommitCensus.wrapper_pending_absent -Expected $true) -or
        $PublicTerminalReference.path -cne $terminalRelativePath -or
        -not (Test-MrieExactInteger -Value $PublicTerminalReference.bytes) -or
        [int64]$PublicTerminalReference.bytes -lt 1 -or
        [int64]$PublicTerminalReference.bytes -gt 8388608 -or
        [string]$PublicTerminalReference.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        [string]$PreWrapperCommitCensus.member_projection_sha256 -cnotmatch '^[0-9A-F]{64}$'
    ) {
        throw "The retained failure run has no exact pre-wrapper/public-terminal basis."
    }
    foreach ($key in @("file_count", "directory_count", "total_bytes")) {
        if (
            -not (Test-MrieExactInteger -Value $PreWrapperCommitCensus[$key]) -or
            [int64]$PreWrapperCommitCensus[$key] -lt 0
        ) {
            throw "The retained failure pre-wrapper census contains an invalid exact total."
        }
    }
    $expectedFileCount = [int64]$PreWrapperCommitCensus.file_count + 1
    $expectedDirectoryCount = [int64]$PreWrapperCommitCensus.directory_count
    $expectedTotalBytes = (
        [int64]$PreWrapperCommitCensus.total_bytes + [int64]$PublicTerminalReference.bytes
    )
    if (
        $expectedFileCount -lt 1 -or
        $expectedFileCount -gt 20000 -or
        $expectedDirectoryCount -lt 0 -or
        $expectedDirectoryCount -gt 20000 -or
        $expectedTotalBytes -lt 1 -or
        $expectedTotalBytes -gt 536870912
    ) {
        throw "The retained failure run exceeds its exact bounded census."
    }

    $runRoot = [System.IO.Path]::GetFullPath(
        (Join-Path $ProjectRoot $FailureRunRelativePath.Replace("/", "\"))
    )
    if (-not [System.IO.Directory]::Exists($runRoot)) {
        throw "The retained failure run root is unavailable."
    }
    Assert-DirectPathChain `
        -AuthorizedRoot $ProjectRoot `
        -LiteralPath $runRoot `
        -LeafMustBeFile $false
    if (
        ([System.IO.File]::GetAttributes($runRoot) -band
            [System.IO.FileAttributes]::Directory) -eq 0
    ) {
        throw "The retained failure run root is not a direct directory."
    }

    $stack = [System.Collections.Generic.Stack[string]]::new()
    $stack.Push($runRoot)
    $projectMembers = [System.Collections.Generic.List[object]]::new()
    $runMembers = [System.Collections.Generic.List[object]]::new()
    $fileCount = 0
    $directoryCount = 0
    $totalBytes = [int64]0
    $stalePassFound = $false
    $stalePattern = [System.Text.UTF8Encoding]::new($false).GetBytes(
        '"status":"PASS_SYNTHETIC_NONSECURITY"'
    )
    while ($stack.Count -gt 0) {
        Assert-MrieMonotonicBudget `
            -Clock $PublicClock `
            -LimitMilliseconds $PublicDeadlineMilliseconds `
            -Stage "PAIRED_FAILURE_RETAINED_RUN_SCAN"
        $directory = $stack.Pop()
        $entries = [string[]][System.IO.Directory]::GetFileSystemEntries($directory)
        [Array]::Sort($entries, [System.StringComparer]::Ordinal)
        $foldedNames = [System.Collections.Generic.HashSet[string]]::new(
            [System.StringComparer]::OrdinalIgnoreCase
        )
        foreach ($entry in $entries) {
            $leafName = [System.IO.Path]::GetFileName($entry)
            if (-not $foldedNames.Add($leafName)) {
                throw "The retained failure run contains an ambiguous member name."
            }
            $attributes = [System.IO.File]::GetAttributes($entry)
            if (
                ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::Device) -ne 0
            ) {
                throw "The retained failure run contains an alias or device."
            }
            $projectRelative = [System.IO.Path]::GetRelativePath(
                $ProjectRoot,
                $entry
            ).Replace("\", "/")
            $runRelative = [System.IO.Path]::GetRelativePath(
                $runRoot,
                $entry
            ).Replace("\", "/")
            if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0) {
                $directoryCount += 1
                if ($directoryCount -gt $expectedDirectoryCount) {
                    throw "The retained failure run exceeded its exact directory count."
                }
                $null = $projectMembers.Add([ordered]@{
                    path = $projectRelative
                    type = "DIRECTORY"
                })
                $null = $runMembers.Add([ordered]@{
                    path = $runRelative
                    type = "DIRECTORY"
                })
                $stack.Push($entry)
                continue
            }

            Assert-DirectPathChain `
                -AuthorizedRoot $ProjectRoot `
                -LiteralPath $entry `
                -LeafMustBeFile $true
            $stream = [System.IO.File]::Open(
                $entry,
                [System.IO.FileMode]::Open,
                [System.IO.FileAccess]::Read,
                [System.IO.FileShare]::Read
            )
            $hasher = [System.Security.Cryptography.IncrementalHash]::CreateHash(
                [System.Security.Cryptography.HashAlgorithmName]::SHA256
            )
            try {
                $beforeState = Get-RetainedFileState -Stream $stream -ExpectedPath $entry
                $length = [int64]$stream.Length
                if ($length -gt 67108864) {
                    throw "A retained failure run file exceeded its exact per-file scan bound."
                }
                $buffer = [byte[]]::new(65536)
                $observedLength = [int64]0
                $matchIndex = 0
                while (($readCount = $stream.Read($buffer, 0, $buffer.Length)) -gt 0) {
                    Assert-MrieMonotonicBudget `
                        -Clock $PublicClock `
                        -LimitMilliseconds $PublicDeadlineMilliseconds `
                        -Stage "PAIRED_FAILURE_RETAINED_RUN_SCAN"
                    $hasher.AppendData($buffer, 0, $readCount)
                    $observedLength += $readCount
                    for ($byteIndex = 0; $byteIndex -lt $readCount; $byteIndex += 1) {
                        $candidateByte = $buffer[$byteIndex]
                        if ($candidateByte -eq $stalePattern[$matchIndex]) {
                            $matchIndex += 1
                            if ($matchIndex -eq $stalePattern.Length) {
                                $stalePassFound = $true
                                $matchIndex = 0
                            }
                        }
                        elseif ($candidateByte -eq $stalePattern[0]) {
                            $matchIndex = 1
                        }
                        else {
                            $matchIndex = 0
                        }
                    }
                }
                if ($observedLength -ne $length) {
                    throw "A retained failure run file ended before exact readback."
                }
                $digest = [BitConverter]::ToString($hasher.GetHashAndReset()).Replace("-", "")
                $afterState = Get-RetainedFileState -Stream $stream -ExpectedPath $entry
                if ($beforeState.identity -cne $afterState.identity) {
                    throw "A retained failure run file changed through its retained handle."
                }
            }
            finally {
                $hasher.Dispose()
                $stream.Dispose()
            }
            $fileCount += 1
            $totalBytes += $length
            if ($fileCount -gt $expectedFileCount -or $totalBytes -gt $expectedTotalBytes) {
                throw "The retained failure run exceeded its exact file or byte census."
            }
            $projectMember = [ordered]@{
                bytes = $length
                path = $projectRelative
                sha256 = $digest
                type = "FILE"
            }
            $runMember = [ordered]@{
                bytes = $length
                path = $runRelative
                sha256 = $digest
                type = "FILE"
            }
            $null = $projectMembers.Add($projectMember)
            $null = $runMembers.Add($runMember)
        }
    }

    $projectMemberArray = [object[]]$projectMembers.ToArray()
    $terminalMembers = @(
        $projectMemberArray | Where-Object {
            $_.type -ceq "FILE" -and $_.path -ceq $terminalRelativePath
        }
    )
    $preWrapperMembers = @(
        $projectMemberArray | Where-Object {
            -not ($_.type -ceq "FILE" -and $_.path -ceq $terminalRelativePath)
        }
    )
    if (
        $fileCount -ne $expectedFileCount -or
        $directoryCount -ne $expectedDirectoryCount -or
        $totalBytes -ne $expectedTotalBytes -or
        $terminalMembers.Count -ne 1 -or
        [int64]$terminalMembers[0].bytes -ne [int64]$PublicTerminalReference.bytes -or
        [string]$terminalMembers[0].sha256 -cne [string]$PublicTerminalReference.sha256 -or
        $preWrapperMembers.Count -ne (
            [int64]$PreWrapperCommitCensus.file_count +
            [int64]$PreWrapperCommitCensus.directory_count
        ) -or
        (Get-BytesSha256 `
            -Bytes (Get-CanonicalJsonBytes -Value $preWrapperMembers -AsArray)) -cne
            [string]$PreWrapperCommitCensus.member_projection_sha256
    ) {
        throw "The retained failure run is not exactly its pre-wrapper census plus terminal.json."
    }
    return [ordered]@{
        inventory = Get-MrieStreamingInventoryIdentity `
            -Members ([object[]]$runMembers.ToArray())
        scanned_bytes = $totalBytes
        stale_pass_found = $stalePassFound
    }
}

function Get-MriePairEquivalenceEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FailureTerminal,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FailureValidation,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$SuccessTerminal,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$SuccessValidation,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FailurePublicTerminalReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$FailurePreWrapperCommitCensus,

        [Parameter(Mandatory = $true)]
        [string]$FailureReproductionId,

        [Parameter(Mandatory = $true)]
        [string]$SuccessReproductionId,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$FailureRunRelativePath,

        [Parameter(Mandatory = $true)]
        [string]$SuccessRunRelativePath,

        [Parameter(Mandatory = $true)]
        [System.Diagnostics.Stopwatch]$PublicClock,

        [Parameter(Mandatory = $true)]
        [int64]$PublicDeadlineMilliseconds
    )

    $failureProvenance = $FailureValidation.public_provenance
    $successProvenance = $SuccessValidation.public_provenance
    $failureExecution = $FailureValidation.execution_evidence
    $successExecution = $SuccessValidation.execution_evidence
    $failureClaim = $FailureValidation.claim_document
    $successClaim = $SuccessValidation.claim_document
    $reducedProofKeys = @(
        "accepted_data_access", "assurance_profile",
        "atomic_filesystem_capacity_enforcement", "clean_environment_proof",
        "filesystem_access_evidence", "filesystem_containment", "hermeticity",
        "identity_assurance", "native_egress", "network_egress_protection",
        "outside_root_filesystem_effects", "process_tree_containment",
        "same_account_concurrent_mutation_assumption",
        "same_account_concurrent_mutation_protection"
    )
    $proofSummary = $SuccessTerminal.paired_failure_proof
    if ($proofSummary -isnot [System.Collections.IDictionary]) {
        throw "The success terminal omitted its paired-failure proof reference."
    }
    Assert-MrieExactKeys `
        -Mapping $proofSummary `
        -ExpectedKeys (@(
            "bytes", "failure_reproduction_id", "failure_run_inventory",
            "failure_terminal_bytes", "failure_terminal_path", "failure_terminal_sha256",
            "path", "relation", "sha256"
        ) + $reducedProofKeys) `
        -Context "Success paired-failure proof reference"
    Assert-MrieReducedAssurance `
        -Mapping $proofSummary `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context "Success paired-failure proof reference"
    $expectedProofPath = $SuccessRunRelativePath + "/evidence/artifacts/paired-failure-proof.json"
    $expectedFailureTerminalPath = $FailureRunRelativePath + "/terminal.json"
    $proofReference = [ordered]@{
        bytes = $proofSummary.bytes
        path = $proofSummary.path
        sha256 = $proofSummary.sha256
    }
    if (
        $proofSummary.path -cne $expectedProofPath -or
        -not (Test-MrieExactInteger -Value $proofSummary.bytes) -or
        [int64]$proofSummary.bytes -lt 1 -or
        [int64]$proofSummary.bytes -gt 8388608 -or
        $proofSummary.sha256 -isnot [string] -or
        [string]$proofSummary.sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $proofSummary.failure_reproduction_id -cne $FailureReproductionId -or
        $proofSummary.failure_terminal_path -cne $expectedFailureTerminalPath -or
        -not (Test-MrieExactInteger -Value $proofSummary.failure_terminal_bytes) -or
        $proofSummary.failure_terminal_sha256 -isnot [string] -or
        [string]$proofSummary.failure_terminal_sha256 -cnotmatch '^[0-9A-F]{64}$' -or
        $proofSummary.relation -cne
            "SHA256_DOMAIN_DERIVED_ONE_FAILURE_BEFORE_ONE_SUCCESS" -or
        -not (Test-MrieCanonicalEqual `
            -Left ([ordered]@{
                path = $proofSummary.failure_terminal_path
                bytes = $proofSummary.failure_terminal_bytes
                sha256 = $proofSummary.failure_terminal_sha256
            }) `
            -Right $FailurePublicTerminalReference)
    ) {
        throw "The success paired-failure proof reference drifted from the durable failure terminal."
    }
    Assert-MrieInventoryRow `
        -Row $proofSummary.failure_run_inventory `
        -Context "Success paired-failure retained-run inventory"
    Assert-MrieCleanupSnapshotReference `
        -Reference $proofReference `
        -CleanupSnapshotDocument $SuccessValidation.transaction.cleanup_snapshot_document `
        -ExpectedClassification "PAIR" `
        -Context "Success paired-failure proof artifact"
    $proofRead = Read-MrieCanonicalJsonReference `
        -Reference $proofReference `
        -AuthorizedRoot $ProjectRoot `
        -RequiredRelativePrefix $SuccessRunRelativePath `
        -MaximumBytes 8388608 `
        -Context "Success paired-failure proof artifact"
    $proofDocument = $proofRead.document
    Assert-MrieExactKeys `
        -Mapping $proofDocument `
        -ExpectedKeys (@(
            "cleanup", "failure_output", "failure_reproduction_id", "failure_run_inventory",
            "failure_run_root", "failure_scratch", "failure_stale_pass_scan",
            "failure_terminal", "process_tree_proof", "relation", "schema_version", "status",
            "success_reproduction_id"
        ) + $reducedProofKeys) `
        -Context "Full paired-failure proof"
    Assert-MrieReducedAssurance `
        -Mapping $proofDocument `
        -ProcessTreeContainment "WINDOWS_JOB_OBJECT_ENFORCED" `
        -Context "Full paired-failure proof"
    Assert-MrieExactKeys `
        -Mapping $proofDocument.failure_terminal `
        -ExpectedKeys @("bytes", "path", "sha256") `
        -Context "Full paired-failure terminal reference"
    Assert-MrieExactKeys `
        -Mapping $proofDocument.failure_stale_pass_scan `
        -ExpectedKeys @("scanned_bytes", "status", "success_label") `
        -Context "Full paired-failure stale-pass scan"
    Assert-MrieInventoryRow `
        -Row $proofDocument.failure_run_inventory `
        -Context "Full paired-failure retained-run inventory"
    $retainedFailureRun = Get-MrieRetainedFailureRunVerification `
        -ProjectRoot $ProjectRoot `
        -FailureRunRelativePath $FailureRunRelativePath `
        -PreWrapperCommitCensus $FailurePreWrapperCommitCensus `
        -PublicTerminalReference $FailurePublicTerminalReference `
        -PublicClock $PublicClock `
        -PublicDeadlineMilliseconds $PublicDeadlineMilliseconds
    if (
        $proofDocument.schema_version -cne "mrie.phase3d_paired_failure_proof.v1" -or
        $proofDocument.status -cne "EXACT_PAIRED_FAILPOINT_VERIFIED" -or
        $proofDocument.relation -cne $proofSummary.relation -or
        $proofDocument.success_reproduction_id -cne $SuccessReproductionId -or
        $proofDocument.failure_reproduction_id -cne $FailureReproductionId -or
        $proofDocument.failure_run_root -cne $FailureRunRelativePath -or
        $proofDocument.failure_output -cne "REMOVED_AND_ABSENT" -or
        $proofDocument.failure_scratch -cne "REMOVED_AND_ABSENT" -or
        -not (Test-MrieCanonicalEqual `
            -Left $proofDocument.failure_terminal `
            -Right $FailurePublicTerminalReference) -or
        -not (Test-MrieCanonicalEqual `
            -Left $proofDocument.failure_run_inventory `
            -Right $proofSummary.failure_run_inventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $proofDocument.failure_run_inventory `
            -Right $retainedFailureRun.inventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $proofDocument.process_tree_proof `
            -Right $FailureValidation.execution_evidence.process_tree_evidence) -or
        -not (Test-MrieCanonicalEqual `
            -Left $proofDocument.cleanup `
            -Right $FailureTerminal.cleanup) -or
        $proofDocument.failure_stale_pass_scan.status -cne "ABSENT" -or
        $proofDocument.failure_stale_pass_scan.success_label -cne
            "PASS_SYNTHETIC_NONSECURITY" -or
        -not (Test-MrieExactInteger `
            -Value $proofDocument.failure_stale_pass_scan.scanned_bytes) -or
        [int64]$proofDocument.failure_stale_pass_scan.scanned_bytes -ne
            [int64]$retainedFailureRun.scanned_bytes -or
        [int64]$proofDocument.failure_stale_pass_scan.scanned_bytes -lt 1 -or
        [int64]$proofDocument.failure_stale_pass_scan.scanned_bytes -gt 536870912 -or
        -not (Test-MrieExactBoolean `
            -Value $retainedFailureRun.stale_pass_found -Expected $false)
    ) {
        throw "The full paired-failure proof does not bind the exact durable failure leg."
    }
    $sameIdentityProjection = @(
        "identities", "git", "static_identity_verification"
    ) | ForEach-Object {
        $name = [string]$_
        (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value $failureExecution[$name])) -ceq
            (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value $successExecution[$name]))
    }
    $failureInvocation = $failureProvenance.public_invocation
    $successInvocation = $successProvenance.public_invocation
    $samePublicRequest = (
        (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $failureInvocation.outer_request
        )) -ceq (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $successInvocation.outer_request
        )) -and
        (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value @(
            $failureInvocation.powershell_host_process_argv,
            $failureInvocation.powershell_raw_command_line_utf8_bytes,
            $failureInvocation.powershell_raw_command_line_sha256,
            $failureInvocation.raw_wrapper_arguments,
            $failureInvocation.resolved_wrapper_script_path,
            $failureInvocation.script_invocation_binding
        ) -AsArray)) -ceq (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value @(
            $successInvocation.powershell_host_process_argv,
            $successInvocation.powershell_raw_command_line_utf8_bytes,
            $successInvocation.powershell_raw_command_line_sha256,
            $successInvocation.raw_wrapper_arguments,
            $successInvocation.resolved_wrapper_script_path,
            $successInvocation.script_invocation_binding
        ) -AsArray))
    )
    $sameProgram = (
        $failureExecution.identities.authorized_root -ceq
            $successExecution.identities.authorized_root -and
        $failureProvenance.wrapper_identity.sha256 -ceq
            $successProvenance.wrapper_identity.sha256 -and
        $failureProvenance.coordinator_identity.sha256 -ceq
            $successProvenance.coordinator_identity.sha256 -and
        $failureProvenance.powershell7_identity.sha256 -ceq
            $successProvenance.powershell7_identity.sha256 -and
        $failureProvenance.project_python_identity.sha256 -ceq
            $successProvenance.project_python_identity.sha256 -and
        $failureClaim.worker_script_sha256 -ceq $successClaim.worker_script_sha256 -and
        $failureClaim.runtime_identity_sha256 -ceq $successClaim.runtime_identity_sha256
    )
    $sameFixture = (
        (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $failureClaim.synthetic_fixture_binding
        )) -ceq (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $successClaim.synthetic_fixture_binding
        ))
    )
    $failureJobContract = [ordered]@{}
    $successJobContract = [ordered]@{}
    foreach ($name in @(
        "active_process_limit", "admission", "creation", "kill_on_close", "pass_requires",
        "resume", "worker_query_before_plan"
    )) {
        $failureJobContract[$name] = $failureClaim.job_contract[$name]
        $successJobContract[$name] = $successClaim.job_contract[$name]
    }
    $sameConfiguration = (
        (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $failureClaim.application_capacity
        )) -ceq (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $successClaim.application_capacity
        )) -and
        (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $failureClaim.handle_contract
        )) -ceq (Get-BytesSha256 -Bytes (
            Get-CanonicalJsonBytes -Value $successClaim.handle_contract
        )) -and
        (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value $failureJobContract)) -ceq
            (Get-BytesSha256 -Bytes (Get-CanonicalJsonBytes -Value $successJobContract)) -and
        $failureClaim.runtime_bindings.source_binding -ceq
            $successClaim.runtime_bindings.source_binding -and
        $failureClaim.runtime_bindings.project_wheel_sha256 -ceq
            $successClaim.runtime_bindings.project_wheel_sha256 -and
        $failureClaim.runtime_bindings.installed_site_sha256 -ceq
            $successClaim.runtime_bindings.installed_site_sha256 -and
        $failureClaim.runtime_bindings.source_projection_sha256 -ceq
            $successClaim.runtime_bindings.source_projection_sha256
    )
    $normalizedFailureClaim = ConvertTo-MriePairNormalizedValue `
        -Value $failureClaim `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $FailureRunRelativePath `
        -ReproductionId $FailureReproductionId `
        -Key "worker_claim"
    $normalizedSuccessClaim = ConvertTo-MriePairNormalizedValue `
        -Value $successClaim `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $SuccessRunRelativePath `
        -ReproductionId $SuccessReproductionId `
        -Key "worker_claim"
    Set-MriePairNormalizedBuildInventoryHash `
        -ReducedProjection $normalizedFailureClaim.runtime_bindings.reduced_worker_projection `
        -Context "Failure worker claim"
    Set-MriePairNormalizedBuildInventoryHash `
        -ReducedProjection $normalizedSuccessClaim.runtime_bindings.reduced_worker_projection `
        -Context "Success worker claim"
    $normalizedFailureClaimSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedFailureClaim)
    $normalizedSuccessClaimSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedSuccessClaim)
    $sameWorkerClaimContract = (
        $normalizedFailureClaimSha256 -ceq $normalizedSuccessClaimSha256
    )
    $failureWorkerPlan = $FailureValidation.transaction.worker_plan_document
    $successWorkerPlan = $SuccessValidation.transaction.worker_plan_document
    if (
        $failureWorkerPlan -isnot [System.Collections.IDictionary] -or
        $successWorkerPlan -isnot [System.Collections.IDictionary]
    ) {
        throw "The public pair omitted a full worker-plan artifact."
    }
    $normalizedFailureWorkerPlan = ConvertTo-MriePairNormalizedValue `
        -Value $failureWorkerPlan `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $FailureRunRelativePath `
        -ReproductionId $FailureReproductionId `
        -Key "worker_plan"
    $normalizedSuccessWorkerPlan = ConvertTo-MriePairNormalizedValue `
        -Value $successWorkerPlan `
        -ProjectRoot $ProjectRoot `
        -RunRelativePath $SuccessRunRelativePath `
        -ReproductionId $SuccessReproductionId `
        -Key "worker_plan"
    Set-MriePairNormalizedBuildInventoryHash `
        -ReducedProjection $normalizedFailureWorkerPlan.reduced_worker_projection `
        -Context "Failure worker plan"
    Set-MriePairNormalizedBuildInventoryHash `
        -ReducedProjection $normalizedSuccessWorkerPlan.reduced_worker_projection `
        -Context "Success worker plan"
    Set-MriePairNormalizedCapacityHandoff `
        -WorkerPlan $normalizedFailureWorkerPlan `
        -Context "Failure worker plan"
    Set-MriePairNormalizedCapacityHandoff `
        -WorkerPlan $normalizedSuccessWorkerPlan `
        -Context "Success worker plan"
    $normalizedFailureWorkerPlanSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedFailureWorkerPlan)
    $normalizedSuccessWorkerPlanSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedSuccessWorkerPlan)
    $sameFullWorkerPlanArtifact = (
        $normalizedFailureWorkerPlanSha256 -ceq $normalizedSuccessWorkerPlanSha256
    )
    $sameWorkerPlanContract = $sameWorkerClaimContract -and $sameFullWorkerPlanArtifact

    $failureCommandRecords = @($FailureValidation.command_records)
    $successCommandRecords = @($SuccessValidation.command_records)
    if (
        $failureCommandRecords.Count -ne 12 -or
        $successCommandRecords.Count -ne 12
    ) {
        throw "The public pair does not contain the exact twelve-command record sequence per leg."
    }
    $normalizedFailureCommands = [System.Collections.Generic.List[object]]::new()
    $normalizedSuccessCommands = [System.Collections.Generic.List[object]]::new()
    for ($commandIndex = 0; $commandIndex -lt 12; $commandIndex += 1) {
        $null = $normalizedFailureCommands.Add((Get-MriePairNormalizedCommandProjection `
            -Record $failureCommandRecords[$commandIndex] `
            -ProjectRoot $ProjectRoot `
            -RunRelativePath $FailureRunRelativePath `
            -ReproductionId $FailureReproductionId))
        $null = $normalizedSuccessCommands.Add((Get-MriePairNormalizedCommandProjection `
            -Record $successCommandRecords[$commandIndex] `
            -ProjectRoot $ProjectRoot `
            -RunRelativePath $SuccessRunRelativePath `
            -ReproductionId $SuccessReproductionId))
    }
    $normalizedFailureCommandArray = [object[]]$normalizedFailureCommands.ToArray()
    $normalizedSuccessCommandArray = [object[]]$normalizedSuccessCommands.ToArray()
    $normalizedFailureCommandsSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedFailureCommandArray -AsArray)
    $normalizedSuccessCommandsSha256 = Get-BytesSha256 `
        -Bytes (Get-CanonicalJsonBytes -Value $normalizedSuccessCommandArray -AsArray)
    $sameActualCommandContract = (
        $normalizedFailureCommandsSha256 -ceq $normalizedSuccessCommandsSha256
    )
    if (
        $FailureTerminal.scenario -cne "INJECT_FAILURE_AFTER_OUTPUT" -or
        $FailureTerminal.reproduction_id -cne $FailureReproductionId -or
        $SuccessTerminal.scenario -cne "SUCCESS" -or
        $SuccessTerminal.reproduction_id -cne $SuccessReproductionId -or
        $sameIdentityProjection -contains $false -or
        -not $samePublicRequest -or
        -not $sameProgram -or
        -not $sameFixture -or
        -not $sameConfiguration -or
        -not $sameWorkerPlanContract -or
        -not $sameActualCommandContract -or
        $FailureValidation.git_runtime_closure_identity -cne
            $SuccessValidation.git_runtime_closure_identity
    ) {
        throw "The public failure-then-success pair is not input-equivalent."
    }
    return [ordered]@{
        schema_version = "mrie.phase3d_wrapper_pair_equivalence.v2"
        relation = "SHA256_DOMAIN_DERIVED_ONE_FAILURE_BEFORE_ONE_SUCCESS"
        failure_reproduction_id = $FailureReproductionId
        success_reproduction_id = $SuccessReproductionId
        same_program = $true
        same_configuration = $true
        same_fixture = $true
        same_outer_request = $true
        same_worker_claim_contract = $true
        same_worker_plan_contract = $true
        same_full_worker_plan_artifact = $true
        same_actual_command_contract = $true
        failure_durable_before_success_leg = $true
        failure_command_count = $failureCommandRecords.Count
        success_command_count = $successCommandRecords.Count
        normalized_failure_claim_sha256 = $normalizedFailureClaimSha256
        normalized_success_claim_sha256 = $normalizedSuccessClaimSha256
        normalized_failure_worker_plan_sha256 = $normalizedFailureWorkerPlanSha256
        normalized_success_worker_plan_sha256 = $normalizedSuccessWorkerPlanSha256
        normalized_failure_commands_sha256 = $normalizedFailureCommandsSha256
        normalized_success_commands_sha256 = $normalizedSuccessCommandsSha256
        allowed_deltas = @(
            "scenario", "reproduction_id", "transaction_id", "run_paths",
            "claim_nonce", "worker_claim_nonce", "plan_nonce", "launch_secret",
            "coordinator_parent_pid", "deadline_utc", "monotonic_deadline",
            "environment_path_hashes", "job_name", "plan_hash", "evidence_reference_hashes",
            "timestamps", "per_leg_timing", "stage_budget_milliseconds",
            "per_run_file_and_directory_identities",
            "build_import_inventory_payload_bytes_and_hash",
            "build_import_inventory_cached_origin_loaded_code_and_executed_code_total_bytes",
            "wheel_build_child_observed_total_bytes",
            "retained_wheelhouse_output_total_bytes",
            "application_capacity_committed_before_worker_total_bytes",
            "wheel_build_and_worker_bounded_stream_content", "final_worker_exit_code",
            "candidate_output_disposition"
        )
    }
}

function Get-MriePreWrapperCommitCensus {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRoot,

        [Parameter(Mandatory = $true)]
        [string]$RunRelativePath,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$TransactionValidation,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CoordinatorTerminalReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$CoordinatorEvidenceReference,

        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$ApplicationCapacityValidation,

        [Parameter(Mandatory = $false)]
        [AllowNull()]
        [System.Collections.IDictionary]$ExpectedCandidateOutputInventory,

        [Parameter(Mandatory = $true)]
        [System.Diagnostics.Stopwatch]$PublicClock,

        [Parameter(Mandatory = $true)]
        [int64]$PublicDeadlineMilliseconds
    )

    $retainedDocument = $TransactionValidation.terminal_snapshot_document
    if (
        $retainedDocument -isnot [System.Collections.IDictionary] -or
        $TransactionValidation.terminal_snapshot -isnot [System.Collections.IDictionary] -or
        $retainedDocument.phase -cne $TransactionValidation.terminal_snapshot.phase
    ) {
        throw "The exact terminal census document is unavailable at wrapper commit."
    }
    $retainedTotals = $retainedDocument.configured_namespace_totals
    $wholeRunBudget = $retainedTotals.whole_run
    foreach ($key in @("maximum_file_count", "maximum_directory_count", "maximum_total_bytes")) {
        if (
            $wholeRunBudget -isnot [System.Collections.IDictionary] -or
            -not (Test-MrieExactInteger -Value $wholeRunBudget[$key]) -or
            [int64]$wholeRunBudget[$key] -lt 0
        ) {
            throw "The coordinator whole-run census budget is invalid."
        }
    }
    $registry = $TransactionValidation.registry
    $artifactPrefix = $RunRelativePath + "/evidence/artifacts/"
    $wrapperFinalRelative = $RunRelativePath + "/terminal.json"
    $wrapperPendingRelative = $RunRelativePath + "/terminal.json.pending"
    $stack = [System.Collections.Generic.Stack[string]]::new()
    $stack.Push([System.IO.Path]::GetFullPath($RunRoot))
    $members = [System.Collections.Generic.List[object]]::new()
    $fileCount = 0
    $directoryCount = 0
    $totalBytes = [int64]0
    $artifactFileCount = 0
    $artifactTotalBytes = [int64]0
    $presentReservedCount = 0
    $presentReservedBytes = [int64]0
    $pendingCount = 0
    while ($stack.Count -gt 0) {
        Assert-MrieMonotonicBudget `
            -Clock $PublicClock `
            -LimitMilliseconds $PublicDeadlineMilliseconds `
            -Stage "PRE_WRAPPER_COMMIT_CENSUS"
        $directory = $stack.Pop()
        $entries = [string[]][System.IO.Directory]::GetFileSystemEntries($directory)
        [Array]::Sort($entries, [System.StringComparer]::Ordinal)
        foreach ($entry in $entries) {
            $attributes = [System.IO.File]::GetAttributes($entry)
            if (
                ($attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
                ($attributes -band [System.IO.FileAttributes]::Device) -ne 0
            ) {
                throw "The pre-wrapper census encountered an alias or device."
            }
            $relative = [System.IO.Path]::GetRelativePath($ProjectRoot, $entry).Replace("\", "/")
            if (($attributes -band [System.IO.FileAttributes]::Directory) -ne 0) {
                $directoryCount += 1
                if ($directoryCount -gt [int64]$wholeRunBudget.maximum_directory_count) {
                    throw "The pre-wrapper census exceeded the directory budget."
                }
                $null = $members.Add([ordered]@{ path = $relative; type = "DIRECTORY" })
                $stack.Push($entry)
                continue
            }
            Assert-DirectPathChain `
                -AuthorizedRoot $ProjectRoot `
                -LiteralPath $entry `
                -LeafMustBeFile $true
            $stream = [System.IO.File]::Open(
                $entry,
                [System.IO.FileMode]::Open,
                [System.IO.FileAccess]::Read,
                [System.IO.FileShare]::Read
            )
            try {
                $state = Get-RetainedFileState -Stream $stream -ExpectedPath $entry
                $length = [int64]$stream.Length
                $digest = Get-LockedStreamSha256 -Stream $stream
                $afterState = Get-RetainedFileState -Stream $stream -ExpectedPath $entry
                if ($state.identity -cne $afterState.identity) {
                    throw "A pre-wrapper census member changed through its retained handle."
                }
            }
            finally {
                $stream.Dispose()
            }
            $fileCount += 1
            $totalBytes += $length
            if (
                $fileCount -gt [int64]$wholeRunBudget.maximum_file_count -or
                $totalBytes -gt [int64]$wholeRunBudget.maximum_total_bytes
            ) {
                throw "The pre-wrapper census exceeded the whole-run capacity budget."
            }
            if ($relative -ceq $wrapperPendingRelative) {
                $pendingCount += 1
            }
            if ($relative.StartsWith($artifactPrefix, [System.StringComparison]::Ordinal)) {
                $artifactFileCount += 1
                $artifactTotalBytes += $length
                if (-not $registry.Contains($relative)) {
                    throw "The pre-wrapper census found an unreserved evidence/artifacts file."
                }
            }
            if ($registry.Contains($relative)) {
                if ($length -gt [int64]$registry[$relative].maximum_bytes) {
                    throw "A reserved persistent object exceeded its per-file byte bound."
                }
                $presentReservedCount += 1
                $presentReservedBytes += $length
            }
            $null = $members.Add([ordered]@{
                bytes = $length
                path = $relative
                sha256 = $digest
                type = "FILE"
            })
        }
    }

    $fixtureProjection = $retainedDocument.member_projections.fixture_project
    if (
        $fixtureProjection -isnot [System.Collections.IDictionary] -or
        $fixtureProjection.state -cne "PRESENT"
    ) {
        throw "The terminal census did not retain an exact fixture-project projection."
    }
    $expectedFiles = [ordered]@{}
    $fixturePrefix = $RunRelativePath + "/fixtures/project/"
    foreach ($fixtureMember in @($fixtureProjection.members)) {
        $fixturePath = $fixturePrefix + [string]$fixtureMember.path
        if ($expectedFiles.Contains($fixturePath)) {
            throw "The terminal fixture projection contains a duplicate path."
        }
        $expectedFiles[$fixturePath] = [ordered]@{
            bytes = [int64]$fixtureMember.bytes
            sha256 = [string]$fixtureMember.sha256
            source = "TERMINAL_CENSUS_FIXTURE_PROJECTION"
        }
    }
    $scratchProjection = $retainedDocument.member_projections.scratch
    if ($scratchProjection -isnot [System.Collections.IDictionary]) {
        throw "The terminal census omitted its scratch projection."
    }
    if ($scratchProjection.state -ceq "PRESENT") {
        $scratchPrefix = $RunRelativePath + "/scratch-environment/"
        foreach ($scratchMember in @($scratchProjection.members)) {
            $scratchPath = $scratchPrefix + [string]$scratchMember.path
            if ($expectedFiles.Contains($scratchPath)) {
                throw "The terminal scratch projection contains a duplicate path."
            }
            $expectedFiles[$scratchPath] = [ordered]@{
                bytes = [int64]$scratchMember.bytes
                sha256 = [string]$scratchMember.sha256
                source = "TERMINAL_CENSUS_SCRATCH_PROJECTION"
            }
        }
    }
    elseif ($scratchProjection.state -cne "ABSENT") {
        throw "The terminal census has an invalid scratch projection state."
    }

    $retainedRows = @($retainedDocument.reserved_objects)
    if ($retainedRows.Count -ne 131) {
        throw "The terminal census reservation projection is incomplete."
    }
    foreach ($retainedRow in $retainedRows) {
        if ($retainedRow.state -cne "PRESENT") {
            continue
        }
        $reservedPath = [string]$retainedRow.path
        if ($expectedFiles.Contains($reservedPath)) {
            throw "A reserved file collided with the fixture namespace."
        }
        $expectedFiles[$reservedPath] = [ordered]@{
            bytes = [int64]$retainedRow.bytes
            sha256 = [string]$retainedRow.sha256
            source = "TERMINAL_CENSUS_RESERVED_OBJECT"
        }
    }

    $tailReferences = [System.Collections.Generic.List[object]]::new()
    foreach ($snapshotSummary in @($TransactionValidation.chain.persistent_snapshots)) {
        $null = $tailReferences.Add($snapshotSummary.reference)
    }
    foreach ($transitionReference in @($TransactionValidation.ordered_transition_references)) {
        $null = $tailReferences.Add($transitionReference)
    }
    $null = $tailReferences.Add($ApplicationCapacityValidation.reference)
    $null = $tailReferences.Add($CoordinatorEvidenceReference)
    $null = $tailReferences.Add($CoordinatorTerminalReference)
    $retainedAllowedTail = @(
        $retainedDocument.post_cutoff_creation_policy.allowed_create_once_paths
    )
    foreach ($tailReference in $tailReferences) {
        if ($tailReference -isnot [System.Collections.IDictionary]) {
            throw "A pre-wrapper terminal-tail reference is invalid."
        }
        $tailPath = [string]$tailReference.path
        if (-not $registry.Contains($tailPath)) {
            throw "A pre-wrapper terminal-tail reference is not independently reserved."
        }
        if ($expectedFiles.Contains($tailPath)) {
            $existingExpected = $expectedFiles[$tailPath]
            if (
                $existingExpected.bytes -ne $tailReference.bytes -or
                $existingExpected.sha256 -cne $tailReference.sha256
            ) {
                throw "A retained pre-wrapper reference conflicts with terminal census bytes."
            }
            continue
        }
        if ($tailPath -notin $retainedAllowedTail) {
            throw "A post-census create-once object escaped the fixed terminal tail."
        }
        $expectedFiles[$tailPath] = [ordered]@{
            bytes = [int64]$tailReference.bytes
            sha256 = [string]$tailReference.sha256
            source = "EXACT_POST_TERMINAL_CENSUS_REFERENCE"
        }
    }

    $expectedDirectories = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($structuralDirectory in @(
        ($RunRelativePath + "/fixtures"),
        ($RunRelativePath + "/fixtures/project"),
        ($RunRelativePath + "/evidence"),
        ($RunRelativePath + "/evidence/artifacts")
    )) {
        $null = $expectedDirectories.Add($structuralDirectory)
    }
    foreach ($fixtureDirectory in @($fixtureProjection.directories)) {
        $null = $expectedDirectories.Add(
            $RunRelativePath + "/fixtures/project/" + [string]$fixtureDirectory
        )
    }
    if ($scratchProjection.state -ceq "PRESENT") {
        $scratchRoot = $RunRelativePath + "/scratch-environment"
        $null = $expectedDirectories.Add($scratchRoot)
        foreach ($scratchDirectory in @($scratchProjection.directories)) {
            $null = $expectedDirectories.Add(
                $scratchRoot + "/" + [string]$scratchDirectory
            )
        }
    }

    $seenExpectedFiles = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    $seenExpectedDirectories = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($member in $members) {
        $path = [string]$member.path
        if ($member.type -ceq "DIRECTORY") {
            if (-not $expectedDirectories.Contains($path)) {
                throw "The pre-wrapper census found an unreserved directory anywhere in the run root."
            }
            $null = $seenExpectedDirectories.Add($path)
            continue
        }
        if (-not $expectedFiles.Contains($path)) {
            throw "The pre-wrapper census found an unreserved file anywhere in the run root."
        }
        $expectedIdentity = $expectedFiles[$path]
        if (
            $member.bytes -ne $expectedIdentity.bytes -or
            $member.sha256 -cne $expectedIdentity.sha256
        ) {
            throw "A pre-wrapper run member drifted from its exact terminal-census or tail identity."
        }
        $null = $seenExpectedFiles.Add($path)
    }
    if (
        $seenExpectedFiles.Count -ne $expectedFiles.Count -or
        $seenExpectedDirectories.Count -ne $expectedDirectories.Count -or
        $fileCount -ne $expectedFiles.Count -or
        $directoryCount -ne $expectedDirectories.Count
    ) {
        throw "The pre-wrapper whole-run namespace is missing or adding an expected object."
    }
    foreach ($expectedPath in $expectedFiles.Keys) {
        if (-not $seenExpectedFiles.Contains([string]$expectedPath)) {
            throw "The pre-wrapper whole-run namespace lost an expected file."
        }
    }
    foreach ($expectedPath in $expectedDirectories) {
        if (-not $seenExpectedDirectories.Contains($expectedPath)) {
            throw "The pre-wrapper whole-run namespace lost an expected directory."
        }
    }
    $expectedPresentReservedCount = 0
    $expectedPresentReservedBytes = [int64]0
    $expectedArtifactFileCount = 0
    $expectedArtifactBytes = [int64]0
    foreach ($expectedPath in $expectedFiles.Keys) {
        if ($registry.Contains([string]$expectedPath)) {
            $expectedPresentReservedCount += 1
            $expectedPresentReservedBytes += [int64]$expectedFiles[$expectedPath].bytes
        }
        if ([string]$expectedPath.StartsWith(
            $artifactPrefix,
            [System.StringComparison]::Ordinal
        )) {
            $expectedArtifactFileCount += 1
            $expectedArtifactBytes += [int64]$expectedFiles[$expectedPath].bytes
        }
    }
    if (
        $artifactFileCount -ne $expectedArtifactFileCount -or
        $artifactTotalBytes -ne $expectedArtifactBytes -or
        $presentReservedCount -ne $expectedPresentReservedCount -or
        $presentReservedBytes -ne $expectedPresentReservedBytes -or
        $artifactFileCount -gt [int]$TransactionValidation.artifact_reservation_count -or
        $artifactTotalBytes -gt [int64]$TransactionValidation.artifact_reservation_maximum_bytes -or
        $presentReservedBytes -gt [int64]$TransactionValidation.reservation_maximum_bytes -or
        $pendingCount -gt 1 -or
        $pendingCount -ne 0 -or
        (Test-MriePathObjectExists -LiteralPath (Join-Path $RunRoot "terminal.json"))
    ) {
        throw "The pre-wrapper persistent namespace is not eligible for terminal commit."
    }
    $coordinatorMember = @(
        $members | Where-Object {
            $_.type -ceq "FILE" -and
            $_.path -ceq [string]$CoordinatorTerminalReference.path
        }
    )
    if (
        $coordinatorMember.Count -ne 1 -or
        $coordinatorMember[0].bytes -ne $CoordinatorTerminalReference.bytes -or
        $coordinatorMember[0].sha256 -cne $CoordinatorTerminalReference.sha256
    ) {
        throw "The pre-wrapper census lost the exact coordinator terminal identity."
    }
    $actualOutputMembers = [System.Collections.Generic.List[object]]::new()
    $outputMemberPrefix = $RunRelativePath + "/fixtures/project/data/silver/reproduced/"
    foreach ($member in $members) {
        if (
            $member.type -cne "FILE" -or
            -not ([string]$member.path).StartsWith(
                $outputMemberPrefix,
                [System.StringComparison]::Ordinal
            )
        ) {
            continue
        }
        $null = $actualOutputMembers.Add([ordered]@{
            path = ([string]$member.path).Substring($outputMemberPrefix.Length)
            bytes = [int64]$member.bytes
            sha256 = [string]$member.sha256
        })
    }
    $actualOutputArray = [object[]]$actualOutputMembers.ToArray()
    [Array]::Sort(
        $actualOutputArray,
        [System.Collections.Generic.Comparer[object]]::Create(
            [System.Comparison[object]]{
                param([object]$LeftMember, [object]$RightMember)
                return [string]::CompareOrdinal(
                    [string]$LeftMember.path,
                    [string]$RightMember.path
                )
            }
        )
    )
    $actualOutputBytes = [int64]0
    foreach ($actualOutputMember in $actualOutputArray) {
        $actualOutputBytes += [int64]$actualOutputMember.bytes
    }
    $actualCandidateOutputInventory = [ordered]@{
        file_count = $actualOutputArray.Count
        total_bytes = $actualOutputBytes
        sha256 = Get-BytesSha256 `
            -Bytes (Get-CanonicalJsonBytes -Value $actualOutputArray -AsArray)
    }
    if ($null -eq $ExpectedCandidateOutputInventory) {
        if ($actualOutputArray.Count -ne 0) {
            throw "A fail-closed pre-wrapper census retained unauthorized candidate output."
        }
    }
    elseif (
        -not (Test-MrieCanonicalEqual `
            -Left $actualCandidateOutputInventory `
            -Right $ExpectedCandidateOutputInventory) -or
        -not (Test-MrieCanonicalEqual `
            -Left $actualOutputArray `
            -Right @($retainedDocument.member_projections.output.members))
    ) {
        throw (
            "The pre-wrapper actual candidate files do not match the exact terminal output " +
            "projection and coordinator inventory."
        )
    }
    $memberArray = [object[]]$members.ToArray()
    $runMemberRows = [System.Collections.Generic.List[object]]::new()
    $runPrefix = $RunRelativePath + "/"
    foreach ($member in $memberArray) {
        if (-not ([string]$member.path).StartsWith(
            $runPrefix,
            [System.StringComparison]::Ordinal
        )) {
            throw "A pre-wrapper census member escaped the exact run-relative prefix."
        }
        $runPath = ([string]$member.path).Substring($runPrefix.Length)
        if ($member.type -ceq "DIRECTORY") {
            $null = $runMemberRows.Add([ordered]@{
                path = $runPath
                type = "DIRECTORY"
            })
        }
        else {
            $null = $runMemberRows.Add([ordered]@{
                path = $runPath
                type = "FILE"
                bytes = $member.bytes
                sha256 = $member.sha256
            })
        }
    }
    $createdAfterCutoff = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    $allTailPaths = [System.Collections.Generic.HashSet[string]]::new(
        [System.StringComparer]::Ordinal
    )
    foreach ($state in @($ApplicationCapacityValidation.tail_states)) {
        $projectRelative = [string]$state.path
        if (-not $projectRelative.StartsWith($runPrefix, [System.StringComparison]::Ordinal)) {
            throw "An application-capacity tail state escaped the exact run root."
        }
        $runPath = $projectRelative.Substring($runPrefix.Length)
        $null = $allTailPaths.Add($runPath)
        if ($state.state -ceq "ABSENT") {
            $null = $createdAfterCutoff.Add($runPath)
        }
        else {
            $capacityMembers = @(
                $members | Where-Object {
                    $_.type -ceq "FILE" -and $_.path -ceq $projectRelative
                }
            )
            if (
                -not $expectedFiles.Contains($projectRelative) -or
                [int64]$expectedFiles[$projectRelative].bytes -ne [int64]$state.bytes -or
                [string]$expectedFiles[$projectRelative].sha256 -cne [string]$state.sha256 -or
                $capacityMembers.Count -ne 1 -or
                [int64]$capacityMembers[0].bytes -ne [int64]$state.bytes -or
                [string]$capacityMembers[0].sha256 -cne [string]$state.sha256
            ) {
                throw "A present application-capacity cutoff state is not the exact retained file."
            }
        }
    }
    $cutoffRows = @(
        $runMemberRows | Where-Object { -not $createdAfterCutoff.Contains([string]$_.path) }
    )
    $normalizedRows = @(
        $runMemberRows | Where-Object { -not $allTailPaths.Contains([string]$_.path) }
    )
    $reconstructedCutoff = Get-MrieStreamingInventoryIdentity -Members $cutoffRows
    $reconstructedNormalized = Get-MrieStreamingInventoryIdentity -Members $normalizedRows
    if (
        -not (Test-MrieCanonicalEqual `
            -Left $reconstructedCutoff `
            -Right $ApplicationCapacityValidation.document.observed_run_namespace_cutoff) -or
        -not (Test-MrieCanonicalEqual `
            -Left $reconstructedNormalized `
            -Right $ApplicationCapacityValidation.document.normalized_pre_tail_inventory)
    ) {
        throw "The pre-wrapper census cannot reconstruct the exact application-capacity cutoff."
    }
    return [ordered]@{
        schema_version = "mrie.phase3d_pre_wrapper_commit_census.v1"
        cutoff = "PRE_WRAPPER_COMMIT"
        file_count = $fileCount
        directory_count = $directoryCount
        total_bytes = $totalBytes
        member_projection_sha256 = Get-BytesSha256 `
            -Bytes (Get-CanonicalJsonBytes -Value $memberArray -AsArray)
        evidence_artifacts = [ordered]@{
            final_file_count = $artifactFileCount
            maximum_file_count = $TransactionValidation.artifact_reservation_count
            total_bytes = $artifactTotalBytes
            reservation_file_count = $TransactionValidation.artifact_reservation_count
            reservation_maximum_bytes = (
                $TransactionValidation.artifact_reservation_maximum_bytes
            )
        }
        reserved_objects = [ordered]@{
            present_count = $presentReservedCount
            present_bytes = $presentReservedBytes
            reservation_sha256 = $TransactionValidation.reservation_sha256
        }
        coordinator_terminal = $CoordinatorTerminalReference
        coordinator_evidence = $CoordinatorEvidenceReference
        application_capacity_evidence = $ApplicationCapacityValidation.reference
        application_capacity_cutoff_inventory = $reconstructedCutoff
        application_capacity_normalized_inventory = $reconstructedNormalized
        candidate_output_inventory = $actualCandidateOutputInventory
        transaction_genesis = $TransactionValidation.genesis
        transaction_tip = $TransactionValidation.tip
        wrapper_final_absent = $true
        wrapper_pending_absent = $true
        terminal_self_identity = (
            "EXTERNAL_FINAL_READBACK_ONLY__NO_SELF_HASH_OR_SIZE_CLAIM"
        )
    }
}

function Get-MrieEnvironmentIdentityProjection {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Environment
    )

    $names = [string[]]$Environment.Keys
    [Array]::Sort($names, [System.StringComparer]::OrdinalIgnoreCase)
    $projection = [System.Collections.Generic.List[object]]::new()
    foreach ($name in $names) {
        $valueBytes = [System.Text.UTF8Encoding]::new($false).GetBytes(
            [string]$Environment[$name]
        )
        $null = $projection.Add([ordered]@{
            name = $name
            value_sha256 = Get-BytesSha256 -Bytes $valueBytes
            value_utf8_bytes = $valueBytes.Length
        })
    }
    return ,([object[]]$projection.ToArray())
}

function Assert-MrieEnvironmentHasNoProtectedPathReference {
    param(
        [Parameter(Mandatory = $true)]
        [System.Collections.IDictionary]$Environment,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot
    )

    $root = [System.IO.Path]::GetFullPath($ProjectRoot).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    )
    $protectedRoots = @(
        ($root + "\data"),
        ($root + "\logs"),
        ($root + "\models"),
        ($root + "\reports")
    )
    foreach ($name in $Environment.Keys) {
        $normalizedValue = ([string]$Environment[$name]).Replace("/", "\")
        $protectedReference = $normalizedValue -match (
            '(^|[;"''=\s\\])(?:\.\\)?(?:data|logs|models|reports)(?:\\|$)'
        )
        $pathSegments = @($normalizedValue.Split(';'))
        foreach ($pathSegment in $pathSegments) {
            $candidate = $pathSegment.Trim(' ', '"', "'")
            if ([string]::IsNullOrEmpty($candidate)) {
                continue
            }
            $rootOffset = $candidate.IndexOf(
                $root,
                [System.StringComparison]::OrdinalIgnoreCase
            )
            if ($rootOffset -gt 0) {
                $candidate = $candidate.Substring($rootOffset)
            }
            try {
                $absoluteCandidate = if ([System.IO.Path]::IsPathRooted($candidate)) {
                    [System.IO.Path]::GetFullPath($candidate)
                }
                elseif ($candidate.Contains("\")) {
                    [System.IO.Path]::GetFullPath((Join-Path $root $candidate))
                }
                else {
                    $null
                }
            }
            catch {
                $absoluteCandidate = $null
            }
            if ($null -ne $absoluteCandidate) {
                foreach ($protectedRoot in $protectedRoots) {
                    if (
                        $absoluteCandidate -ieq $protectedRoot -or
                        $absoluteCandidate.StartsWith(
                            $protectedRoot + "\",
                            [System.StringComparison]::OrdinalIgnoreCase
                        )
                    ) {
                        $protectedReference = $true
                    }
                }
            }
        }
        foreach ($protectedRoot in $protectedRoots) {
            $offset = $normalizedValue.IndexOf(
                $protectedRoot,
                [System.StringComparison]::OrdinalIgnoreCase
            )
            if ($offset -ge 0) {
                $following = $offset + $protectedRoot.Length
                if (
                    $following -eq $normalizedValue.Length -or
                    $normalizedValue[$following] -in @('\', ';', '"', "'")
                ) {
                    $protectedReference = $true
                }
            }
        }
        if ($protectedReference) {
                throw (
                    "An environment value references a protected MRIE path; " +
                    "the value is intentionally not disclosed."
                )
        }
    }
}

function Write-MrieCreateOnceTerminal {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [byte[]]$Bytes,

        [Parameter(Mandatory = $true)]
        [object]$CommitState
    )

    if ($Bytes.Length -gt 32768) {
        throw "The wrapper terminal exceeds its pre-reserved byte bound."
    }
    if ($CommitState.GetType().FullName -cne "MriePhase3DTerminalCommitState") {
        throw "The wrapper terminal publication state has an invalid exact type."
    }
    $publicationReceipt = $terminalCommitType.GetMethod("Publish").Invoke(
        $null,
        [object[]]@($LiteralPath, $Bytes, $CommitState)
    )
    if (
        [string]$publicationReceipt -cne
        "COMMITTED_AFTER_RETAINED_FINAL_PATH_READBACK"
    ) {
        throw "The wrapper terminal helper returned an unrecognized commit receipt."
    }
    if (
        -not (Test-MrieExactBoolean -Value $CommitState.Committed -Expected $true) -or
        $CommitState.FinalPath -cne $LiteralPath -or
        -not (Test-MrieExactInteger -Value $CommitState.ByteCount) -or
        [int64]$CommitState.ByteCount -ne $Bytes.Length -or
        $CommitState.Sha256 -cne (Get-BytesSha256 -Bytes $Bytes) -or
        [string]$CommitState.FileIdentity -cnotmatch '^[0-9A-F]{8}:[0-9A-F]{8}:[0-9A-F]{8}:[0-9A-F]{8}$'
    ) {
        throw "The native terminal commit receipt lost its irrevocable exact-byte identity."
    }
}

function Confirm-MrieCommittedTerminal {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath,

        [Parameter(Mandatory = $true)]
        [byte[]]$ExpectedBytes,

        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot
    )

    if (Test-MriePathObjectExists -LiteralPath ($LiteralPath + ".pending")) {
        throw "A committed wrapper terminal retained its pending publication path."
    }
    Assert-DirectPathChain `
        -AuthorizedRoot $ProjectRoot `
        -LiteralPath $LiteralPath `
        -LeafMustBeFile $true
    $stream = [System.IO.File]::Open(
        $LiteralPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    try {
        $before = Get-RetainedFileState -Stream $stream -ExpectedPath $LiteralPath
        if ($stream.Length -ne $ExpectedBytes.Length) {
            throw "The committed wrapper terminal byte count drifted."
        }
        $observed = [byte[]]::new($ExpectedBytes.Length)
        $offset = 0
        while ($offset -lt $observed.Length) {
            $count = $stream.Read($observed, $offset, $observed.Length - $offset)
            if ($count -le 0) {
                throw "The committed wrapper terminal ended before exact readback."
            }
            $offset += $count
        }
        $after = Get-RetainedFileState -Stream $stream -ExpectedPath $LiteralPath
        if ($before.identity -cne $after.identity) {
            throw "The committed wrapper terminal changed through final readback."
        }
    }
    finally {
        $stream.Dispose()
    }
    if (
        (Get-BytesSha256 -Bytes $observed) -cne
        (Get-BytesSha256 -Bytes $ExpectedBytes)
    ) {
        throw "The committed wrapper terminal does not match its intended exact bytes."
    }
    return [ordered]@{
        path = [System.IO.Path]::GetRelativePath($ProjectRoot, $LiteralPath).Replace("\", "/")
        bytes = $observed.Length
        sha256 = Get-BytesSha256 -Bytes $observed
    }
}
function Test-MriePathObjectExists {
    param(
        [Parameter(Mandatory = $true)]
        [string]$LiteralPath
    )

    try {
        $null = [System.IO.File]::GetAttributes($LiteralPath)
        return $true
    }
    catch [System.IO.FileNotFoundException] {
        return $false
    }
    catch [System.IO.DirectoryNotFoundException] {
        return $false
    }
}

function Get-PairedFailureReproductionId {
    param(
        [Parameter(Mandatory = $true)]
        [string]$SuccessReproductionId
    )

    $domain = [System.Text.UTF8Encoding]::new($false).GetBytes(
        "mrie.phase3d.trusted-synthetic-pair.v1" + [char]0
    )
    $identifier = [System.Text.Encoding]::ASCII.GetBytes($SuccessReproductionId)
    $bound = [byte[]]::new($domain.Length + $identifier.Length)
    [Array]::Copy($domain, 0, $bound, 0, $domain.Length)
    [Array]::Copy($identifier, 0, $bound, $domain.Length, $identifier.Length)
    $digest = (Get-BytesSha256 -Bytes $bound).ToLowerInvariant()
    return "failure-" + $digest.Substring(0, 32)
}

try {
    foreach ($directoryPath in @(
        $projectRoot,
        (Join-Path $projectRoot ".venv"),
        (Join-Path $projectRoot ".venv\Scripts"),
        (Join-Path $projectRoot "scripts")
    )) {
        Assert-DirectPathChain `
            -AuthorizedRoot $expectedRoot `
            -LiteralPath $directoryPath `
            -LeafMustBeFile $false
        $null = Open-RetainedDirectory `
            -LiteralPath $directoryPath `
            -OwnershipList $directoryLeases
    }
    $pythonLock = [System.IO.File]::Open(
        $pythonPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $coordinatorLock = [System.IO.File]::Open(
        $coordinatorPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $wrapperPath = [System.IO.Path]::GetFullPath($PSCommandPath)
    Assert-DirectPathChain `
        -AuthorizedRoot $expectedRoot `
        -LiteralPath $wrapperPath `
        -LeafMustBeFile $true
    $wrapperLock = [System.IO.File]::Open(
        $wrapperPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    if ($PSVersionTable.PSEdition -cne "Core" -or $PSVersionTable.PSVersion.Major -lt 7) {
        throw "The governed launcher requires the separately frozen PowerShell 7 host."
    }
    $powerShellPath = [System.IO.Path]::GetFullPath((Get-Process -Id $PID).Path)
    $powerShellLock = [System.IO.File]::Open(
        $powerShellPath,
        [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read,
        [System.IO.FileShare]::Read
    )
    $pythonState = Get-RetainedFileState -Stream $pythonLock -ExpectedPath $pythonPath
    $coordinatorState = Get-RetainedFileState `
        -Stream $coordinatorLock `
        -ExpectedPath $coordinatorPath
    $wrapperState = Get-RetainedFileState -Stream $wrapperLock -ExpectedPath $wrapperPath
    $powerShellState = Get-RetainedFileState `
        -Stream $powerShellLock `
        -ExpectedPath $powerShellPath
    $publicProcessArguments = @(
        [Environment]::GetCommandLineArgs() | ForEach-Object { [string]$_ }
    )
    $wrapperWorkingDirectory = [System.IO.Path]::GetFullPath((Get-Location).Path)
    if ($wrapperWorkingDirectory -cne $projectRoot) {
        throw "The governed public wrapper must start in the exact MRIE project root."
    }
    $rawPowerShellCommandLineBytes = [System.Text.UTF8Encoding]::new($false).GetBytes(
        [Environment]::CommandLine
    )
    $publicArgumentUtf8Bytes = [System.Text.UTF8Encoding]::new($false).GetByteCount(
        [string]::Join([char]0, $publicProcessArguments)
    )
    if (
        $publicProcessArguments.Count -lt 2 -or
        $publicProcessArguments.Count -gt 32 -or
        $publicArgumentUtf8Bytes -gt 32768
    ) {
        throw "The outer PowerShell process argument vector exceeds its fixed bound."
    }
    Assert-MrieEnvironmentHasNoProtectedPathReference `
        -Environment ([ordered]@{
            PROCESS_ARGV = [string]::Join([char]0, $publicProcessArguments)
            RAW_ARGUMENTS = [string]::Join([char]0, @($rawArguments))
            RAW_COMMAND_LINE = [Environment]::CommandLine
            WORKING_DIRECTORY = $wrapperWorkingDirectory
        }) `
        -ProjectRoot $projectRoot
    Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $pythonPath -LeafMustBeFile $true
    Assert-DirectPathChain -AuthorizedRoot $expectedRoot -LiteralPath $coordinatorPath -LeafMustBeFile $true
    if ((Get-LockedStreamSha256 -Stream $pythonLock) -cne $pythonSha256) {
        throw "The locked project Python executable identity drifted."
    }
    if ((Get-LockedStreamSha256 -Stream $coordinatorLock) -cne $coordinatorSha256) {
        throw "The locked coordinator identity drifted."
    }
    if (
        (Get-RetainedFileState -Stream $pythonLock -ExpectedPath $pythonPath).identity -cne
        $pythonState.identity
    ) {
        throw "The retained project Python executable changed while hashed."
    }
    if (
        (Get-RetainedFileState -Stream $coordinatorLock -ExpectedPath $coordinatorPath).identity -cne
        $coordinatorState.identity
    ) {
        throw "The retained coordinator changed while hashed."
    }
    if (
        (Get-RetainedFileState -Stream $wrapperLock -ExpectedPath $wrapperPath).identity -cne
        $wrapperState.identity
    ) {
        throw "The retained wrapper changed while hashed."
    }
    if (
        (Get-RetainedFileState -Stream $powerShellLock -ExpectedPath $powerShellPath).identity -cne
        $powerShellState.identity
    ) {
        throw "The retained PowerShell 7 executable changed while hashed."
    }
    $launchSpecifications = if ($Mode -ceq "REHEARSAL" -and $Scenario -ceq "SUCCESS") {
        @(
            [ordered]@{
                reproduction_id = Get-PairedFailureReproductionId `
                    -SuccessReproductionId $ReproductionId
                scenario = "INJECT_FAILURE_AFTER_OUTPUT"
                expected_exit_code = 2
            },
            [ordered]@{
                reproduction_id = $ReproductionId
                scenario = "SUCCESS"
                expected_exit_code = 0
            }
        )
    }
    else {
        @(
            [ordered]@{
                reproduction_id = $ReproductionId
                scenario = $Scenario
                expected_exit_code = 2
            }
        )
    }
    $launcherWholeRunSeconds = if ($launchSpecifications.Count -eq 2) {
        $pairedLaunchEnvelopeSeconds
    }
    else {
        $singleLaunchEnvelopeSeconds
    }
    $publicInvocationStartedAtUtc = [DateTime]::UtcNow
    $publicInvocationClock = [System.Diagnostics.Stopwatch]::StartNew()
    $publicInvocationDeadlineUtc = $publicInvocationStartedAtUtc.AddSeconds(
        $launcherWholeRunSeconds
    )
    $ambientEnvironment = [ordered]@{}
    foreach ($entry in Get-ChildItem Env:) {
        if ($entry.Name -cne "MRIE_PHASE3D_PUBLIC_PROVENANCE_SECRET") {
            $ambientEnvironment[[string]$entry.Name] = [string]$entry.Value
        }
    }
    Assert-MrieEnvironmentHasNoProtectedPathReference `
        -Environment $ambientEnvironment `
        -ProjectRoot $projectRoot
    $ambientEnvironmentIdentity = Get-MrieEnvironmentIdentityProjection `
        -Environment $ambientEnvironment
    for (
        $launchIndex = 0;
        $launchIndex -lt $launchSpecifications.Count;
        $launchIndex += 1
    ) {
        # Every fallback field below is current-leg state. Clear it before even
        # computing a candidate namespace so a prior leg can never authorize a
        # write into a collided or otherwise unowned later-leg namespace.
        $lastTerminalCommitState = $null
        $lastTerminalCommitPath = $null
        $lastTerminalCommitText = $null
        $lastTerminalCommitExitCode = $null
        $lastRunRoot = $null
        $lastWrapperTerminalPath = $null
        $lastOuterJobFinalEmpty = $false
        $lastLaunchRecovery = $null
        $lastLegLaunchArmed = $false
        $lastLaunchMode = $null
        $lastLaunchScenario = $null
        $lastLaunchReproductionId = $null
        $lastCoordinatorTerminalReference = $null
        $lastTransactionValidation = $null
        $lastPreWrapperCensus = $null
        $childExitCode = $null
        $finalPublicTerminalText = $null
        $arguments = $null
        $launchResult = $null
        $pendingWrapperTerminalPath = $null
        $pendingWrapperTerminalObject = $null
        $pendingWrapperTerminalBytes = $null
        $pendingWrapperTerminalText = $null
        $pendingWrapperExitCode = $null
        $launchSpecification = $launchSpecifications[$launchIndex]
        $launchReproductionId = [string]$launchSpecification.reproduction_id
        $launchScenario = [string]$launchSpecification.scenario
        $currentLaunchWaitMilliseconds = [int](
            $coordinatorLaunchWaitSeconds * 1000
        )
        $coordinatorSeconds = [int]$coordinatorWholeRunSeconds
        $runRelativePath = (
            "build/phase3d-trusted-synthetic-evidence/" +
            "phase3d-silver-reproduction-entry-candidate-1/rehearsal-" +
            $launchReproductionId
        )
        $runRoot = Join-Path $projectRoot ($runRelativePath.Replace("/", "\"))
        $hostTempPath = Join-Path $runRoot "scratch-environment\host-temp"
        $childEnvironment = [ordered]@{
            "PYTHONDONTWRITEBYTECODE" = "1"
            "PYTHONHASHSEED" = "0"
            "PYTHONNOUSERSITE" = "1"
            "PYTHONSAFEPATH" = "1"
            "SYSTEMROOT" = [string]$env:SystemRoot
            "TEMP" = $hostTempPath
            "TMP" = $hostTempPath
            "WINDIR" = [string]$env:WINDIR
        }
        Assert-MrieEnvironmentHasNoProtectedPathReference `
            -Environment $childEnvironment `
            -ProjectRoot $projectRoot
        $childEnvironmentAfterSecret = Get-MrieEnvironmentIdentityProjection `
            -Environment $childEnvironment
        $environmentSha256 = Get-BytesSha256 `
            -Bytes (Get-CanonicalJsonBytes -Value $childEnvironmentAfterSecret -AsArray)
        $publicProvenanceSecret = [byte[]]::new(32)
        [System.Security.Cryptography.RandomNumberGenerator]::Fill($publicProvenanceSecret)
        $secretSha256 = Get-BytesSha256 -Bytes $publicProvenanceSecret
        $wrapperTerminalPath = Join-Path $runRoot "terminal.json"
        $coordinatorTerminalPath = Join-Path $runRoot "coordinator-terminal.json"
        $sharedAncestorEvidence = @()
        foreach ($sharedAncestorRelativePath in @(
            "build",
            "build/phase3d-trusted-synthetic-evidence",
            "build/phase3d-trusted-synthetic-evidence/" +
                "phase3d-silver-reproduction-entry-candidate-1"
        )) {
            $sharedAncestorPath = Join-Path $projectRoot (
                $sharedAncestorRelativePath.Replace("/", "\")
            )
            if (Test-MriePathObjectExists -LiteralPath $sharedAncestorPath) {
                Assert-DirectPathChain `
                    -AuthorizedRoot $projectRoot `
                    -LiteralPath $sharedAncestorPath `
                    -LeafMustBeFile $false
                $sharedAncestorLease = Open-RetainedDirectory `
                    -LiteralPath $sharedAncestorPath `
                    -OwnershipList $directoryLeases
                $sharedAncestorEvidence += ,[ordered]@{
                    exists = $true
                    identity = [string]$sharedAncestorLease.identity
                    ownership = "REQUIRED_PREEXISTING_RETAINED_INPUT"
                    path = $sharedAncestorRelativePath
                    type = "DIRECTORY"
                }
            }
            else {
                $sharedAncestorEvidence += ,[ordered]@{
                    exists = $false
                    identity = "ABSENT"
                    ownership = "CREATE_ONCE_BY_COORDINATOR"
                    path = $sharedAncestorRelativePath
                    type = "ABSENT"
                }
            }
        }
        $admissionPersistentEvidence = [ordered]@{
            shared_ancestors = $sharedAncestorEvidence
            run_root_absent = -not (Test-MriePathObjectExists -LiteralPath $runRoot)
            coordinator_terminal_absent = -not (
                Test-MriePathObjectExists -LiteralPath $coordinatorTerminalPath
            )
            wrapper_terminal_absent = -not (
                Test-MriePathObjectExists -LiteralPath $wrapperTerminalPath
            )
            wrapper_terminal_pending_absent = -not (
                Test-MriePathObjectExists -LiteralPath ($wrapperTerminalPath + ".pending")
            )
        }
        $launchRelationship = if (
            $Mode -ceq "REHEARSAL" -and
            $Scenario -ceq "SUCCESS" -and
            $launchScenario -ceq "INJECT_FAILURE_AFTER_OUTPUT"
        ) {
            "DETERMINISTIC_PAIRED_FAILURE_LEG"
        }
        elseif (
            $Mode -ceq "REHEARSAL" -and
            $Scenario -ceq "SUCCESS" -and
            $launchScenario -ceq "SUCCESS"
        ) {
            "REQUESTED_SUCCESS_LEG"
        }
        else {
            "REQUESTED_SINGLE_LEG"
        }
        if ($admissionPersistentEvidence.Values -contains $false) {
            throw "A wrapper-owned public evidence namespace already exists."
        }
        $deadlineUtc = [DateTime]::UtcNow.AddSeconds($coordinatorSeconds).ToString(
            "yyyy-MM-ddTHH:mm:ss.fffffffZ"
        )
        $provenanceFields = @{
        ambient_environment_identity = $ambientEnvironmentIdentity
        argument_contract = [ordered]@{
            entry = "COORDINATOR_PUBLIC_REHEARSAL"
            mode = "REHEARSAL"
            option_order = @(
                "--mode",
                "--reproduction-id",
                "--scenario",
                "--public-provenance",
                "--public-provenance-sha256"
            )
            provenance_payload_binding = "EXACT_BASE64_ARGUMENT"
            provenance_sha256_binding = "EXACT_SEPARATE_ARGUMENT"
            maximum_public_provenance_argument_characters = (
                $maximumPublicProvenanceArgumentCharacters
            )
            maximum_raw_argument_characters = $maximumRawArgumentCharacters
            reproduction_id = $launchReproductionId
            scenario = $launchScenario
        }
        assurance_profile = $trustedSyntheticAssuranceProfile
        atomic_filesystem_capacity_enforcement = $false
        accepted_data_access = "PROHIBITED"
        persistent_namespace_admission = $admissionPersistentEvidence
        project_python_identity = [ordered]@{
            bytes = [int64]$pythonLock.Length
            path = $pythonPath
            sha256 = $pythonSha256
        }
        public_invocation = [ordered]@{
            coordinator_launch = [ordered]@{
                mode = "REHEARSAL"
                reproduction_id = $launchReproductionId
                scenario = $launchScenario
                relationship = $launchRelationship
            }
            outer_request = [ordered]@{
                mode = $Mode
                reproduction_id = $ReproductionId
                scenario = $Scenario
            }
            powershell_host_process_argv = $publicProcessArguments
            powershell_raw_command_line_utf8_bytes = $rawPowerShellCommandLineBytes.Length
            powershell_raw_command_line_sha256 = Get-BytesSha256 `
                -Bytes $rawPowerShellCommandLineBytes
            raw_wrapper_arguments = @($rawArguments)
            resolved_wrapper_script_path = $wrapperPath
            script_invocation_binding = (
                "POWERSHELL_SCRIPT_SCOPE_PSCommandPath_PLUS_EXACT_RAW_ARGUMENTS"
            )
            wrapper_working_directory = $wrapperWorkingDirectory
            coordinator_working_directory = $projectRoot
        }
        clean_environment_proof = $false
        child_environment_after_secret_consumption = $childEnvironmentAfterSecret
        child_environment_contract = "EXPLICIT_CLOSED_UNICODE_BLOCK__NO_AMBIENT_INHERITANCE"
        coordinator_identity = [ordered]@{
            bytes = [int64]$coordinatorLock.Length
            path = $coordinatorPath
            sha256 = $coordinatorSha256
        }
        deadline_contract = [ordered]@{
            cleanup_grace_seconds = 30
            coordinator_launch_wait_seconds = 3900
            coordinator_finalization_grace_seconds = 300
            coordinator_whole_run_seconds = 3600
            paired_launch_envelope_seconds = 8100
            single_launch_envelope_seconds = 4200
            terminal_evidence_grace_seconds = 10
            worker_command_seconds = 1800
        }
        deadline_utc = $deadlineUtc
        environment_sha256 = $environmentSha256
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        filesystem_containment = "NOT_PROVIDED"
        hermeticity = $false
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        mode = "REHEARSAL"
        native_egress = "NOT_VERIFIED"
        network_egress_protection = $false
        nonce = ([System.BitConverter]::ToString(
            [System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
        )).Replace("-", "").ToLowerInvariant()
        outside_root_filesystem_effects = "NOT_VERIFIED"
        parent_pid = $PID
        powershell7_identity = [ordered]@{
            bytes = [int64]$powerShellLock.Length
            path = $powerShellPath
            sha256 = Get-LockedStreamSha256 -Stream $powerShellLock
            version = $PSVersionTable.PSVersion.ToString()
        }
        process_tree_containment = "UNPROVABLE"
        reproduction_id = $launchReproductionId
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        scenario = $launchScenario
        schema_version = "mrie.phase3d_silver_reproduction_public_provenance.v1"
        secret_sha256 = $secretSha256
        working_directory = $projectRoot
        wrapper_identity = [ordered]@{
            bytes = [int64]$wrapperLock.Length
            path = $wrapperPath
            sha256 = Get-LockedStreamSha256 -Stream $wrapperLock
        }
        wrapper_finalization_reservation = [ordered]@{
            file_count = 2
            maximum_bytes = 32768
            total_maximum_bytes = 65536
            final_path = $runRelativePath + "/terminal.json"
            pending_path = $runRelativePath + "/terminal.json.pending"
            publication = (
                "CREATE_PENDING_FLUSH_READBACK_NATIVE_NO_REPLACE_WRITE_THROUGH_" +
                "POST_COMMIT_READBACK"
            )
        }
    }
    $orderedUnsigned = [ordered]@{}
    $unsignedNames = [string[]]$provenanceFields.Keys
    [Array]::Sort($unsignedNames, [System.StringComparer]::Ordinal)
    foreach ($name in $unsignedNames) {
        $orderedUnsigned[$name] = $provenanceFields[$name]
    }
    $unsignedBytes = Get-CanonicalJsonBytes -Value $orderedUnsigned
    $provenanceHmac = [System.Security.Cryptography.HMACSHA256]::new(
        $publicProvenanceSecret
    )
    try {
        $claimHmacSha256 = ([System.BitConverter]::ToString(
            $provenanceHmac.ComputeHash($unsignedBytes)
        )).Replace("-", "")
    }
    finally {
        $provenanceHmac.Dispose()
    }
    $provenanceFields["claim_hmac_sha256"] = $claimHmacSha256
    $orderedProvenance = [ordered]@{}
    $provenanceNames = [string[]]$provenanceFields.Keys
    [Array]::Sort($provenanceNames, [System.StringComparer]::Ordinal)
    foreach ($name in $provenanceNames) {
        $orderedProvenance[$name] = $provenanceFields[$name]
    }
    $publicProvenanceBytes = Get-CanonicalJsonBytes -Value $orderedProvenance
    if ($publicProvenanceBytes.Length -gt 32768) {
        throw "The exact public provenance document exceeds its fixed byte bound."
    }
    $publicProvenanceSha256 = Get-BytesSha256 -Bytes $publicProvenanceBytes
    $publicProvenanceBase64 = [Convert]::ToBase64String($publicProvenanceBytes)
    $rawCoordinatorArguments = @(
        "--mode", $Mode,
        "--reproduction-id", $launchReproductionId,
        "--scenario", $launchScenario,
        "--public-provenance", $publicProvenanceBase64,
        "--public-provenance-sha256", $publicProvenanceSha256
    )
    $rawCoordinatorArgumentCharacters = 0
    for ($index = 0; $index -lt $rawCoordinatorArguments.Count; $index += 2) {
        $rawCoordinatorArgumentCharacters += (
            ([string]$rawCoordinatorArguments[$index]).Length +
            ([string]$rawCoordinatorArguments[$index + 1]).Length +
            2
        )
    }
    if (
        $publicProvenanceBase64.Length -gt
        $maximumPublicProvenanceArgumentCharacters -or
        $rawCoordinatorArgumentCharacters -gt $maximumRawArgumentCharacters
    ) {
        throw "The exact public provenance transport exceeds its fixed argument bound."
    }
    $childEnvironment["MRIE_PHASE3D_PUBLIC_PROVENANCE_SECRET"] = [Convert]::ToBase64String(
        $publicProvenanceSecret
    )
    $arguments = @(
        "-I",
        "-S",
        "-B",
        "-P",
        "-c",
        $bootstrap,
        $projectRoot,
        $coordinatorPath,
        $coordinatorSha256,
        $rawCoordinatorArguments
        )
        $launchRecovery = [ordered]@{}
        $remainingMilliseconds = [int64][Math]::Floor(
            ($launcherWholeRunSeconds * 1000) - $publicInvocationClock.ElapsedMilliseconds
        )
        $futureLaunchReserveMilliseconds = [int64](
            ($launchSpecifications.Count - $launchIndex - 1) *
            $coordinatorLaunchWaitSeconds * 1000
        )
        $wrapperCommitRecoveryReserveMilliseconds = [int64]130000
        if (
            $remainingMilliseconds -lt (
                $currentLaunchWaitMilliseconds +
                $futureLaunchReserveMilliseconds +
                $wrapperCommitRecoveryReserveMilliseconds
            )
        ) {
            throw (
                "The one absolute public deadline cannot fund the current coordinator ceiling, " +
                "every future coordinator ceiling, and the fixed wrapper recovery floor."
            )
        }
        $lastRunRoot = $runRoot
        $lastWrapperTerminalPath = $wrapperTerminalPath
        $lastLaunchRecovery = $launchRecovery
        $lastLaunchMode = "REHEARSAL"
        $lastLaunchScenario = $launchScenario
        $lastLaunchReproductionId = $launchReproductionId
        $lastLegLaunchArmed = $true
        try {
            $launchResult = Invoke-MrieContainedCoordinator `
                -ApplicationPath $pythonPath `
                -ArgumentList $arguments `
                -WorkingDirectory $projectRoot `
                -Environment $childEnvironment `
                -RemainingMilliseconds $currentLaunchWaitMilliseconds `
                -RecoveryState $launchRecovery
        }
        finally {
            $null = $childEnvironment.Remove("MRIE_PHASE3D_PUBLIC_PROVENANCE_SECRET")
            if ($null -ne $publicProvenanceSecret) {
                [System.Security.Cryptography.CryptographicOperations]::ZeroMemory(
                    $publicProvenanceSecret
                )
                $publicProvenanceSecret = $null
            }
        }
        $childExitCode = [int]$launchResult.exit_code
        Assert-MrieOuterLaunchEvidence `
            -LaunchResult $launchResult `
            -ExpectedExitCode ([int]$launchSpecification.expected_exit_code) `
            -ExpectedLaunchBudgetMilliseconds $currentLaunchWaitMilliseconds
        $lastOuterJobFinalEmpty = $true
        Assert-DirectPathChain `
            -AuthorizedRoot $expectedRoot `
            -LiteralPath $runRoot `
            -LeafMustBeFile $false
        Assert-DirectPathChain `
            -AuthorizedRoot $expectedRoot `
            -LiteralPath $coordinatorTerminalPath `
            -LeafMustBeFile $true
        $coordinatorTerminalStream = [System.IO.File]::Open(
            $coordinatorTerminalPath,
            [System.IO.FileMode]::Open,
            [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read
        )
        try {
            $coordinatorTerminalState = Get-RetainedFileState `
                -Stream $coordinatorTerminalStream `
                -ExpectedPath $coordinatorTerminalPath
            if ($coordinatorTerminalStream.Length -gt 32768) {
                throw "The coordinator terminal exceeds its bounded identity contract."
            }
            $coordinatorTerminalBytes = [byte[]]::new(
                [int]$coordinatorTerminalStream.Length
            )
            $coordinatorTerminalOffset = 0
            while ($coordinatorTerminalOffset -lt $coordinatorTerminalBytes.Length) {
                $coordinatorTerminalRead = $coordinatorTerminalStream.Read(
                    $coordinatorTerminalBytes,
                    $coordinatorTerminalOffset,
                    $coordinatorTerminalBytes.Length - $coordinatorTerminalOffset
                )
                if ($coordinatorTerminalRead -le 0) {
                    throw "The coordinator terminal ended before exact readback."
                }
                $coordinatorTerminalOffset += $coordinatorTerminalRead
            }
            if (
                (Get-RetainedFileState `
                    -Stream $coordinatorTerminalStream `
                    -ExpectedPath $coordinatorTerminalPath).identity -cne
                $coordinatorTerminalState.identity
            ) {
                throw "The coordinator terminal changed through its retained handle."
            }
        }
        finally {
            $coordinatorTerminalStream.Dispose()
        }
        $coordinatorTerminalText = [System.Text.UTF8Encoding]::new(
            $false,
            $true
        ).GetString($coordinatorTerminalBytes)
        $coordinatorTerminal = ConvertFrom-Json `
            -InputObject $coordinatorTerminalText `
            -AsHashtable `
            -Depth 50
        if (
            (Get-BytesSha256 -Bytes (
                Get-CanonicalJsonBytes -Value $coordinatorTerminal
            )) -cne (Get-BytesSha256 -Bytes $coordinatorTerminalBytes)
        ) {
            throw "The coordinator terminal is not exact canonical JSON."
        }
        $coordinatorTerminalReference = [ordered]@{
            bytes = $coordinatorTerminalBytes.Length
            path = $runRelativePath + "/coordinator-terminal.json"
            sha256 = Get-BytesSha256 -Bytes $coordinatorTerminalBytes
        }
        $coordinatorValidation = Get-MrieCoordinatorTerminalValidation `
            -Terminal $coordinatorTerminal `
            -ProjectRoot $projectRoot `
            -RunRelativePath $runRelativePath `
            -Scenario $launchScenario `
            -ReproductionId $launchReproductionId `
            -PublicProvenanceSha256 $publicProvenanceSha256 `
            -ExpectedUnsignedProvenance $orderedUnsigned
        Assert-MrieMonotonicBudget `
            -Clock $publicInvocationClock `
            -LimitMilliseconds ($launcherWholeRunSeconds * 1000) `
            -Stage "PRE_WRAPPER_COMMIT_CENSUS"
        $preWrapperCensus = Get-MriePreWrapperCommitCensus `
            -ProjectRoot $projectRoot `
            -RunRoot $runRoot `
            -RunRelativePath $runRelativePath `
            -TransactionValidation $coordinatorValidation.transaction `
            -CoordinatorTerminalReference $coordinatorTerminalReference `
            -CoordinatorEvidenceReference $coordinatorValidation.coordinator_evidence_reference `
            -ApplicationCapacityValidation $coordinatorValidation.application_capacity `
            -ExpectedCandidateOutputInventory $coordinatorValidation.candidate_output_inventory `
            -PublicClock $publicInvocationClock `
            -PublicDeadlineMilliseconds ($launcherWholeRunSeconds * 1000)
        $lastCoordinatorTerminalReference = $coordinatorTerminalReference
        $lastTransactionValidation = $coordinatorValidation.transaction
        $lastPreWrapperCensus = $preWrapperCensus
        $null = $legEvidence.Add([ordered]@{
            index = $launchIndex + 1
            count = $launchSpecifications.Count
            scenario = $launchScenario
            reproduction_id = $launchReproductionId
            relationship = $launchRelationship
            outer_job = [ordered]@{
                started_at_utc = $launchResult.outer_job_evidence.started_at_utc
                completed_at_utc = $launchResult.outer_job_evidence.completed_at_utc
                elapsed_monotonic_milliseconds = (
                    $launchResult.outer_job_evidence.elapsed_monotonic_milliseconds
                )
                absolute_launch_budget_milliseconds = (
                    $launchResult.outer_job_evidence.absolute_launch_budget_milliseconds
                )
                coordinator_budget_milliseconds = (
                    $launchResult.outer_job_evidence.coordinator_budget_milliseconds
                )
                finalization_grace_milliseconds = (
                    $launchResult.outer_job_evidence.finalization_grace_milliseconds
                )
                recovery_floor_milliseconds = (
                    $launchResult.outer_job_evidence.recovery_floor_milliseconds
                )
                final_empty_confirmed = (
                    $launchResult.outer_job_evidence.final_empty_confirmed
                )
                resource_release_status = (
                    $launchResult.outer_job_evidence.resource_release_status
                )
            }
            outer_stream_capture = [ordered]@{
                capture_status = $launchResult.outer_stream_capture.capture_status
                stdin_contract = $launchResult.outer_stream_capture.stdin_contract
                inherited_handle_count = (
                    $launchResult.outer_stream_capture.inherited_handle_count
                )
                stdout = [ordered]@{
                    total_bytes = $launchResult.outer_stream_capture.stdout.total_bytes
                    sha256 = $launchResult.outer_stream_capture.stdout.sha256
                }
                stderr = [ordered]@{
                    total_bytes = $launchResult.outer_stream_capture.stderr.total_bytes
                    sha256 = $launchResult.outer_stream_capture.stderr.sha256
                }
            }
            coordinator_terminal = $coordinatorTerminalReference
            pre_wrapper_commit_census = $preWrapperCensus
        })
        $coordinatorFinalization = if ($launchScenario -ceq "SUCCESS") {
            $coordinatorTerminal.wrapper_finalization
        }
        else {
            $null
        }
        $pairEquivalence = $null
        if ($launchScenario -ceq "SUCCESS") {
            if (
                -not $pairedFailureCommitted -or
                $null -eq $pairedFailurePublicTerminal -or
                $null -eq $pairedFailureCoordinatorTerminal -or
                $null -eq $pairedFailureValidation -or
                $null -eq $pairedFailurePreWrapperCensus -or
                $null -eq $pairedFailureTerminalReference
            ) {
                throw "The durable public failure leg was not completed before the success leg."
            }
            $pairEquivalence = Get-MriePairEquivalenceEvidence `
                -FailureTerminal $pairedFailureCoordinatorTerminal `
                -FailureValidation $pairedFailureValidation `
                -SuccessTerminal $coordinatorTerminal `
                -SuccessValidation $coordinatorValidation `
                -FailurePublicTerminalReference $pairedFailureTerminalReference `
                -FailurePreWrapperCommitCensus $pairedFailurePreWrapperCensus `
                -FailureReproductionId ([string]$launchSpecifications[0].reproduction_id) `
                -SuccessReproductionId $ReproductionId `
                -ProjectRoot $projectRoot `
                -FailureRunRelativePath (
                    "build/phase3d-trusted-synthetic-evidence/" +
                    "phase3d-silver-reproduction-entry-candidate-1/rehearsal-" +
                    [string]$launchSpecifications[0].reproduction_id
                ) `
                -SuccessRunRelativePath $runRelativePath `
                -PublicClock $publicInvocationClock `
                -PublicDeadlineMilliseconds ($launcherWholeRunSeconds * 1000)
        }
        else {
            $pairedFailureCoordinatorTerminal = $coordinatorTerminal
            $pairedFailureCoordinatorReference = $coordinatorTerminalReference
            $pairedFailureValidation = $coordinatorValidation
            $pairedFailurePreWrapperCensus = $preWrapperCensus
        }
        $finalTerminal = [ordered]@{
            schema_version = "mrie.phase3d_wrapper_final_terminal.v1"
            mode = "REHEARSAL"
            scenario = $launchScenario
            reproduction_id = $launchReproductionId
            authority_disposition = $coordinatorTerminal.authority_disposition
            cleanup = $coordinatorTerminal.cleanup
            process_tree_evidence = (
                $coordinatorValidation.execution_evidence.process_tree_evidence
            )
            assurance_profile = $coordinatorTerminal.assurance_profile
            identity_assurance = $coordinatorTerminal.identity_assurance
            same_account_concurrent_mutation_assumption = (
                $coordinatorTerminal.same_account_concurrent_mutation_assumption
            )
            same_account_concurrent_mutation_protection = $false
            filesystem_containment = "NOT_PROVIDED"
            filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
            atomic_filesystem_capacity_enforcement = $false
            outside_root_filesystem_effects = "NOT_VERIFIED"
            network_egress_protection = $false
            native_egress = "NOT_VERIFIED"
            clean_environment_proof = $false
            hermeticity = $false
            accepted_data_access = "PROHIBITED"
            process_tree_containment = $coordinatorTerminal.process_tree_containment
            public_provenance_sha256 = $publicProvenanceSha256
            authenticated_unsigned_provenance_sha256 = (
                $coordinatorValidation.public_provenance.authenticated_unsigned_provenance_sha256
            )
            application_capacity = $coordinatorValidation.application_capacity_reference
            evidence_transaction = $coordinatorTerminal.evidence_transaction
            terminal_self_identity = (
                "EXTERNAL_FINAL_READBACK_ONLY__NO_SELF_HASH_OR_SIZE_CLAIM"
            )
        }
        $finalTerminal["status"] = if ($launchScenario -ceq "SUCCESS") {
            $trustedSyntheticSuccessStatus
        }
        else {
            "FAIL_CLOSED"
        }
        $finalTerminal["terminal_stage"] = if ($launchScenario -ceq "SUCCESS") {
            "COMPLETE"
        }
        else {
            [string]$coordinatorTerminal.terminal_stage
        }
        if ($launchScenario -ceq "SUCCESS") {
            $finalTerminal["coordinator_wrapper_finalization"] = $coordinatorFinalization
            $finalTerminal["paired_failure_proof"] = $coordinatorTerminal.paired_failure_proof
            $finalTerminal["synthetic_fixture_binding"] = (
                $coordinatorValidation.execution_evidence.synthetic_fixture_binding
            )
            $finalTerminal["candidate_output_inventory"] = (
                $coordinatorValidation.candidate_output_inventory
            )
            $finalTerminal["pair_equivalence"] = $pairEquivalence
            $finalTerminal["paired_failure_terminal"] = $pairedFailureTerminalReference
            $finalTerminal["paired_failure_coordinator_terminal"] = (
                $pairedFailureCoordinatorReference
            )
        }
        else {
            $finalTerminal["reason_code"] = $coordinatorTerminal.reason_code
            $finalTerminal["reason"] = $coordinatorTerminal.reason
            $finalTerminal["primary_failure"] = $coordinatorTerminal.primary_failure
            $finalTerminal["secondary_failure_codes"] = (
                $coordinatorTerminal.secondary_failure_codes
            )
        }
        $finalTerminal["coordinator_terminal"] = $coordinatorTerminalReference
        $finalTerminal["outer_job_evidence"] = $launchResult.outer_job_evidence
        $finalTerminal["outer_stream_capture"] = $launchResult.outer_stream_capture
        $finalTerminal["public_leg"] = [ordered]@{
            index = $launchIndex + 1
            count = $launchSpecifications.Count
            relationship = $launchRelationship
            launch_budget_milliseconds = $currentLaunchWaitMilliseconds
            coordinator_budget_milliseconds = 3600000
            finalization_grace_milliseconds = 300000
            recovery_floor_milliseconds = 130000
            started_at_utc = $launchResult.outer_job_evidence.started_at_utc
            completed_at_utc = $launchResult.outer_job_evidence.completed_at_utc
            elapsed_monotonic_milliseconds = (
                $launchResult.outer_job_evidence.elapsed_monotonic_milliseconds
            )
        }
        if ($launchScenario -ceq "SUCCESS") {
            $finalTerminal["paired_leg_evidence"] = [object[]]$legEvidence.ToArray()
        }
        $finalTerminal["public_invocation_deadline_utc"] = $publicInvocationDeadlineUtc.ToString(
            "yyyy-MM-ddTHH:mm:ss.fffffffZ"
        )
        $finalTerminal["public_invocation_started_at_utc"] = (
            $publicInvocationStartedAtUtc.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
        )
        $finalTerminal["public_invocation_elapsed_milliseconds"] = [int64](
            $publicInvocationClock.ElapsedMilliseconds
        )
        $finalTerminal["terminal_commit_timing"] = if ($launchScenario -ceq "SUCCESS") {
            (
                "PRECOMMIT_ELAPSED_INCLUDES_GLOBAL_RESOURCE_RELEASE__" +
                "SYNCHRONOUS_COMMIT_CALL_NOT_PREEMPTED"
            )
        }
        else {
            (
                "FAILURE_LEG_COMMITTED_AFTER_OUTER_JOB_EMPTY_AND_CAPTURE_COMPLETE__" +
                "GLOBAL_RETAINED_RESOURCES_RELEASED_LATER"
            )
        }
        $finalTerminal["wrapper_finalization_schema_version"] = (
            "mrie.phase3d_wrapper_final_terminal.v1"
        )
        $finalTerminal["wrapper_finalization_status"] = (
            "COMMITTED_AFTER_OUTER_JOB_EMPTY_AND_CAPTURE_COMPLETE"
        )
        $finalTerminal["persistent_object_evidence"] = [ordered]@{
            admission = $admissionPersistentEvidence
            coordinator_evidence_transaction = $coordinatorTerminal.evidence_transaction
            pre_wrapper_commit = $preWrapperCensus
            wrapper_terminal_reservation = [ordered]@{
                final_path = $runRelativePath + "/terminal.json"
                pending_path = $runRelativePath + "/terminal.json.pending"
                final_absent_before_commit = $preWrapperCensus.wrapper_final_absent
                pending_absent_before_commit = $preWrapperCensus.wrapper_pending_absent
                publication = (
                    "CREATE_PENDING_FLUSH_READBACK_NATIVE_NO_REPLACE_WRITE_THROUGH_" +
                    "POST_COMMIT_READBACK"
                )
            }
            unobserved_path_disclaimer = (
                "APPLICATION_DECLARED_PATHS_ONLY__OTHER_FILESYSTEM_PATHS_NOT_OBSERVED"
            )
        }
        if ($launchScenario -ceq "SUCCESS") {
            $pendingWrapperTerminalPath = $wrapperTerminalPath
            $pendingWrapperTerminalObject = $finalTerminal
            $pendingWrapperExitCode = $childExitCode
        }
        else {
            $finalTerminal["completed_at"] = [DateTime]::UtcNow.ToString(
                "yyyy-MM-ddTHH:mm:ss.fffffffZ"
            )
            $finalTerminalBytes = Get-CanonicalJsonBytes -Value $finalTerminal
            $finalTerminalText = [System.Text.UTF8Encoding]::new(
                $false,
                $true
            ).GetString($finalTerminalBytes)
            $pairedFailureCommitState = [MriePhase3DTerminalCommitState]::new()
            $lastTerminalCommitState = $pairedFailureCommitState
            $lastTerminalCommitPath = $wrapperTerminalPath
            $lastTerminalCommitText = $finalTerminalText
            $lastTerminalCommitExitCode = $childExitCode
            Write-MrieCreateOnceTerminal `
                -LiteralPath $wrapperTerminalPath `
                -Bytes $finalTerminalBytes `
                -CommitState $pairedFailureCommitState
            $pairedFailureTerminalReference = [ordered]@{
                path = [System.IO.Path]::GetRelativePath(
                    $projectRoot,
                    $pairedFailureCommitState.FinalPath
                ).Replace("\", "/")
                bytes = $pairedFailureCommitState.ByteCount
                sha256 = $pairedFailureCommitState.Sha256
            }
            $pairedFailurePublicTerminal = $finalTerminal
            $pairedFailureCommitted = $true
            $finalPublicTerminalText = $finalTerminalText
        }
    }
    if (
        (Get-RetainedFileState -Stream $pythonLock -ExpectedPath $pythonPath).identity -cne
        $pythonState.identity
    ) {
        throw "The retained project Python executable changed during launch."
    }
    if (
        (Get-RetainedFileState -Stream $coordinatorLock -ExpectedPath $coordinatorPath).identity -cne
        $coordinatorState.identity
    ) {
        throw "The retained coordinator changed during launch."
    }
    if (
        (Get-RetainedFileState -Stream $wrapperLock -ExpectedPath $wrapperPath).identity -cne
        $wrapperState.identity
    ) {
        throw "The retained wrapper changed during launch."
    }
    if (
        (Get-RetainedFileState -Stream $powerShellLock -ExpectedPath $powerShellPath).identity -cne
        $powerShellState.identity
    ) {
        throw "The retained PowerShell 7 executable changed during launch."
    }
    $wrapperBodyCompleted = $true
}
catch {
    $wrapperFailureRecord = [ordered]@{
        reason_code = "WRAPPER_FAIL_CLOSED"
        terminal_stage = "WRAPPER_FINALIZATION"
        classification = $_.Exception.GetType().FullName
    }
}
finally {
    Remove-Item -LiteralPath "Env:MRIE_PHASE3D_PUBLIC_PROVENANCE_SECRET" `
        -ErrorAction SilentlyContinue
    if ($null -ne $publicProvenanceSecret) {
        try {
            [System.Security.Cryptography.CryptographicOperations]::ZeroMemory(
                $publicProvenanceSecret
            )
        }
        catch {
            $wrapperReleaseFailure = "SECRET_ZEROIZATION_FAILED"
        }
    }
    foreach ($lockedStream in @(
        $powerShellLock,
        $wrapperLock,
        $coordinatorLock,
        $pythonLock
    )) {
        if ($null -ne $lockedStream) {
            try {
                $lockedStream.Dispose()
            }
            catch {
                if ($null -eq $wrapperReleaseFailure) {
                    $wrapperReleaseFailure = "RETAINED_FILE_RELEASE_FAILED"
                }
            }
        }
    }
    $directoryReleaseError = $null
    for ($index = $directoryLeases.Count - 1; $index -ge 0; $index -= 1) {
        try {
            Close-RetainedDirectory -Lease $directoryLeases[$index]
        }
        catch {
            if ($null -eq $directoryReleaseError) {
                $directoryReleaseError = $_.Exception
            }
        }
    }
    if ($null -ne $directoryReleaseError) {
        $wrapperReleaseFailure = "RETAINED_DIRECTORY_RELEASE_FAILED"
    }
    if (
        $null -ne $lastTerminalCommitState -and
        (Test-MrieExactBoolean `
            -Value $lastTerminalCommitState.Committed -Expected $true) -and
        $null -ne $lastWrapperTerminalPath -and
        $lastTerminalCommitPath -cne $null -and
        $lastTerminalCommitPath -ceq $lastWrapperTerminalPath -and
        $lastTerminalCommitState.FinalPath -ceq $lastWrapperTerminalPath
    ) {
        # Native retained-handle publication is the irrevocable commit point.
        # No later PowerShell cancellation or advisory readback may demote it.
        $finalPublicTerminalText = $lastTerminalCommitText
        $childExitCode = $lastTerminalCommitExitCode
        $terminalCommittedInsideFinally = $true
    }
    try {
        if (
            -not $terminalCommittedInsideFinally -and
            $wrapperBodyCompleted -and
            $null -eq $wrapperFailureRecord -and
            $null -eq $wrapperReleaseFailure -and
            $null -ne $pendingWrapperTerminalObject -and
            $null -ne $pendingWrapperTerminalPath
        ) {
            Assert-MrieMonotonicBudget `
                -Clock $publicInvocationClock `
                -LimitMilliseconds ($launcherWholeRunSeconds * 1000) `
                -Stage "WRAPPER_SUCCESS_TERMINAL_CONSTRUCTION"
            $pendingWrapperTerminalObject["public_invocation_elapsed_milliseconds"] = [int64](
                $publicInvocationClock.ElapsedMilliseconds
            )
            $pendingWrapperTerminalObject["wrapper_resource_release_status"] = "COMPLETE"
            $pendingWrapperTerminalObject["wrapper_precommit_at_utc"] = (
                [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
            )
            $pendingWrapperTerminalObject["completed_at"] = [DateTime]::UtcNow.ToString(
                "yyyy-MM-ddTHH:mm:ss.fffffffZ"
            )
            $pendingWrapperTerminalBytes = Get-CanonicalJsonBytes `
                -Value $pendingWrapperTerminalObject
            $pendingWrapperTerminalText = [System.Text.UTF8Encoding]::new(
                $false,
                $true
            ).GetString($pendingWrapperTerminalBytes)
            $successCommitState = [MriePhase3DTerminalCommitState]::new()
            $lastTerminalCommitState = $successCommitState
            $lastTerminalCommitPath = $pendingWrapperTerminalPath
            $lastTerminalCommitText = $pendingWrapperTerminalText
            $lastTerminalCommitExitCode = $pendingWrapperExitCode
            Write-MrieCreateOnceTerminal `
                -LiteralPath $pendingWrapperTerminalPath `
                -Bytes $pendingWrapperTerminalBytes `
                -CommitState $successCommitState
            $finalPublicTerminalText = $pendingWrapperTerminalText
            $childExitCode = $pendingWrapperExitCode
            $terminalCommittedInsideFinally = $true
        }
        elseif (-not $terminalCommittedInsideFinally) {
            $lastRecoveryProvesSafeCleanup = (
                $null -ne $lastLaunchRecovery -and
                (Test-MrieExactBoolean `
                    -Value $lastLaunchRecovery.final_empty_confirmed -Expected $true) -and
                $lastLaunchRecovery.resource_release_status -ceq "COMPLETE"
            )
            if (
                $lastLegLaunchArmed -and
                ($lastOuterJobFinalEmpty -or $lastRecoveryProvesSafeCleanup) -and
                $null -ne $lastRunRoot -and
                $null -ne $lastWrapperTerminalPath
            ) {
                Assert-DirectPathChain `
                    -AuthorizedRoot $expectedRoot `
                    -LiteralPath $lastRunRoot `
                    -LeafMustBeFile $false
                $failureMode = if ($null -ne $lastLaunchMode) {
                    $lastLaunchMode
                }
                else {
                    "REHEARSAL"
                }
                $failureScenario = if ($null -ne $lastLaunchScenario) {
                    $lastLaunchScenario
                }
                else {
                    $Scenario
                }
                $failureReproductionId = if ($null -ne $lastLaunchReproductionId) {
                    $lastLaunchReproductionId
                }
                else {
                    $ReproductionId
                }
                $expectedFailureRunRoot = Join-Path $projectRoot (
                    "build\phase3d-trusted-synthetic-evidence\" +
                    "phase3d-silver-reproduction-entry-candidate-1\rehearsal-" +
                    $failureReproductionId
                )
                if ($lastRunRoot -cne $expectedFailureRunRoot) {
                    throw "The wrapper failure context does not bind its exact run root."
                }
                $primaryClassification = if ($null -ne $wrapperFailureRecord) {
                    [string]$wrapperFailureRecord.classification
                }
                elseif (-not $wrapperBodyCompleted) {
                    "KeyboardInterruptOrPipelineStop"
                }
                elseif ($null -ne $wrapperReleaseFailure) {
                    "NativeResourceReleaseFailure"
                }
                else {
                    "WrapperFinalizationFailure"
                }
                $failureReasonCode = if ($null -ne $wrapperReleaseFailure) {
                    $wrapperReleaseFailure
                }
                elseif (-not $wrapperBodyCompleted) {
                    "WRAPPER_FINALIZATION_INTERRUPTED"
                }
                else {
                    "WRAPPER_FAIL_CLOSED"
                }
                $durableFailure = [ordered]@{
                    schema_version = "mrie.phase3d_wrapper_final_terminal.v1"
                    mode = $failureMode
                    scenario = $failureScenario
                    reproduction_id = $failureReproductionId
                    assurance_profile = $trustedSyntheticAssuranceProfile
                    identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
                    same_account_concurrent_mutation_assumption = (
                        "ABSENT_DURING_GOVERNED_RUN"
                    )
                    same_account_concurrent_mutation_protection = $false
                    filesystem_containment = "NOT_PROVIDED"
                    filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
                    atomic_filesystem_capacity_enforcement = $false
                    outside_root_filesystem_effects = "NOT_VERIFIED"
                    network_egress_protection = $false
                    native_egress = "NOT_VERIFIED"
                    clean_environment_proof = $false
                    hermeticity = $false
                    accepted_data_access = "PROHIBITED"
                    process_tree_containment = if ($lastOuterJobFinalEmpty) {
                        "WINDOWS_JOB_OBJECT_ENFORCED"
                    }
                    else {
                        "UNPROVABLE"
                    }
                    status = "FAIL_CLOSED"
                    terminal_stage = "WRAPPER_FINALIZATION"
                    reason_code = $failureReasonCode
                    reason = "The wrapper finalization was interrupted or failed and closed safely."
                    primary_failure = [ordered]@{
                        terminal_stage = "WRAPPER_FINALIZATION"
                        reason_code = $failureReasonCode
                        classification = $primaryClassification
                    }
                    secondary_failure_codes = @(
                        if ($null -ne $wrapperReleaseFailure) { $wrapperReleaseFailure }
                    )
                    authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
                    terminal_self_identity = (
                        "EXTERNAL_FINAL_READBACK_ONLY__NO_SELF_HASH_OR_SIZE_CLAIM"
                    )
                    wrapper_resource_release_status = if ($null -eq $wrapperReleaseFailure) {
                        "COMPLETE"
                    }
                    else {
                        "FAILED_OR_INTERRUPTED"
                    }
                    outer_job_recovery = $lastLaunchRecovery
                    coordinator_terminal = $lastCoordinatorTerminalReference
                    evidence_transaction = if ($null -ne $lastTransactionValidation) {
                        $lastTransactionValidation.chain
                    }
                    else {
                        $null
                    }
                    pre_wrapper_commit_census = $lastPreWrapperCensus
                    completed_at = [DateTime]::UtcNow.ToString(
                        "yyyy-MM-ddTHH:mm:ss.fffffffZ"
                    )
                }
                if (
                    -not (Test-MriePathObjectExists -LiteralPath $lastWrapperTerminalPath) -and
                    -not (
                        Test-MriePathObjectExists `
                            -LiteralPath ($lastWrapperTerminalPath + ".pending")
                    )
                ) {
                    $durableFailureBytes = Get-CanonicalJsonBytes -Value $durableFailure
                    $durableFailureText = [System.Text.UTF8Encoding]::new(
                        $false,
                        $true
                    ).GetString($durableFailureBytes)
                    $durableFailureCommitState = [MriePhase3DTerminalCommitState]::new()
                    $lastTerminalCommitState = $durableFailureCommitState
                    $lastTerminalCommitPath = $lastWrapperTerminalPath
                    $lastTerminalCommitText = $durableFailureText
                    $lastTerminalCommitExitCode = 2
                    Write-MrieCreateOnceTerminal `
                        -LiteralPath $lastWrapperTerminalPath `
                        -Bytes $durableFailureBytes `
                        -CommitState $durableFailureCommitState
                    $finalPublicTerminalText = $durableFailureText
                    $childExitCode = 2
                    $terminalCommittedInsideFinally = $true
                }
            }
        }
    }
    catch {
        if (
            $null -ne $lastTerminalCommitState -and
            (Test-MrieExactBoolean `
                -Value $lastTerminalCommitState.Committed -Expected $true) -and
            $null -ne $lastWrapperTerminalPath -and
            $lastTerminalCommitPath -ceq $lastWrapperTerminalPath -and
            $lastTerminalCommitState.FinalPath -ceq $lastWrapperTerminalPath
        ) {
            $finalPublicTerminalText = $lastTerminalCommitText
            $childExitCode = $lastTerminalCommitExitCode
            $terminalCommittedInsideFinally = $true
        }
        elseif ($null -eq $wrapperFailureRecord) {
            $wrapperFailureRecord = [ordered]@{
                reason_code = "WRAPPER_TERMINAL_FINALIZATION_FAILED"
                terminal_stage = "WRAPPER_FINALIZATION"
                classification = $_.Exception.GetType().FullName
            }
        }
    }
}
if (
    $terminalCommittedInsideFinally -or
    (
        $null -ne $lastTerminalCommitState -and
        (Test-MrieExactBoolean `
            -Value $lastTerminalCommitState.Committed -Expected $true) -and
        $null -ne $lastWrapperTerminalPath -and
        $lastTerminalCommitPath -ceq $lastWrapperTerminalPath -and
        $lastTerminalCommitState.FinalPath -ceq $lastWrapperTerminalPath
    )
) {
    # The durable terminal already won inside finalization after all owned
    # resources were released and exact final readback succeeded.
    try {
        [Console]::Out.WriteLine($lastTerminalCommitText)
    }
    catch {
        # Advisory stdout cannot demote or contradict the durable terminal.
    }
    finally {
        exit $lastTerminalCommitExitCode
    }
}
if (
    $null -ne $wrapperFailureRecord -or
    $null -ne $wrapperReleaseFailure -or
    $null -eq $childExitCode
) {
    $failureMode = if ($null -ne $lastLaunchMode) { $lastLaunchMode } else { "REHEARSAL" }
    $failureScenario = if ($null -ne $lastLaunchScenario) {
        $lastLaunchScenario
    }
    else {
        $Scenario
    }
    $failureReproductionId = if ($null -ne $lastLaunchReproductionId) {
        $lastLaunchReproductionId
    }
    else {
        $ReproductionId
    }
    $wrapperFailure = [ordered]@{
        schema_version = "mrie.phase3d_wrapper_final_terminal.v1"
        mode = $failureMode
        scenario = $failureScenario
        reproduction_id = $failureReproductionId
        assurance_profile = $trustedSyntheticAssuranceProfile
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        atomic_filesystem_capacity_enforcement = $false
        outside_root_filesystem_effects = "NOT_VERIFIED"
        network_egress_protection = $false
        native_egress = "NOT_VERIFIED"
        clean_environment_proof = $false
        hermeticity = $false
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
        status = "FAIL_CLOSED"
        terminal_stage = "WRAPPER_FINALIZATION"
        reason_code = if ($null -ne $wrapperReleaseFailure) {
            $wrapperReleaseFailure
        }
        else {
            "WRAPPER_FAIL_CLOSED"
        }
        reason = "The wrapper could not safely commit a final public terminal."
        authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
        completed_at = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
    }
    $lastRecoveryProvesSafeCleanup = (
        $null -ne $lastLaunchRecovery -and
        (Test-MrieExactBoolean `
            -Value $lastLaunchRecovery.final_empty_confirmed -Expected $true) -and
        $lastLaunchRecovery.resource_release_status -ceq "COMPLETE"
    )
    if (
        $lastLegLaunchArmed -and
        ($lastOuterJobFinalEmpty -or $lastRecoveryProvesSafeCleanup) -and
        $null -ne $lastRunRoot -and
        $null -ne $lastWrapperTerminalPath
    ) {
        try {
            Assert-DirectPathChain `
                -AuthorizedRoot $expectedRoot `
                -LiteralPath $lastRunRoot `
                -LeafMustBeFile $false
            if (
                -not (Test-MriePathObjectExists -LiteralPath $lastWrapperTerminalPath) -and
                -not (
                    Test-MriePathObjectExists `
                        -LiteralPath ($lastWrapperTerminalPath + ".pending")
                )
            ) {
                $expectedFailureRunRoot = Join-Path $projectRoot (
                    "build\phase3d-trusted-synthetic-evidence\" +
                    "phase3d-silver-reproduction-entry-candidate-1\rehearsal-" +
                    $failureReproductionId
                )
                if ($lastRunRoot -cne $expectedFailureRunRoot) {
                    throw "The wrapper failure context does not bind its exact run root."
                }
                if ($lastOuterJobFinalEmpty) {
                    $wrapperFailure["process_tree_containment"] = (
                        "WINDOWS_JOB_OBJECT_ENFORCED"
                    )
                }
                if ($null -ne $lastLaunchRecovery) {
                    $wrapperFailure["outer_job_recovery"] = $lastLaunchRecovery
                }
                $wrapperFailureBytes = Get-CanonicalJsonBytes -Value $wrapperFailure
                $wrapperFailureCommitState = [MriePhase3DTerminalCommitState]::new()
                $lastTerminalCommitState = $wrapperFailureCommitState
                $lastTerminalCommitPath = $lastWrapperTerminalPath
                $lastTerminalCommitText = [System.Text.UTF8Encoding]::new(
                    $false,
                    $true
                ).GetString($wrapperFailureBytes)
                $lastTerminalCommitExitCode = 2
                Write-MrieCreateOnceTerminal `
                    -LiteralPath $lastWrapperTerminalPath `
                    -Bytes $wrapperFailureBytes `
                    -CommitState $wrapperFailureCommitState
            }
        }
        catch {
            # The bounded durable failure-terminal attempt is best effort only;
            # it must never weaken the fail-closed exit or overwrite an object.
        }
    }
    if (
        $null -ne $lastTerminalCommitState -and
        (Test-MrieExactBoolean `
            -Value $lastTerminalCommitState.Committed -Expected $true) -and
        $null -ne $lastWrapperTerminalPath -and
        $lastTerminalCommitPath -ceq $lastWrapperTerminalPath -and
        $lastTerminalCommitState.FinalPath -ceq $lastWrapperTerminalPath
    ) {
        try {
            [Console]::Out.WriteLine($lastTerminalCommitText)
        }
        catch {
            # Advisory stdout cannot demote or contradict the durable terminal.
        }
        finally {
            exit $lastTerminalCommitExitCode
        }
    }
    [Console]::Out.WriteLine(($wrapperFailure | ConvertTo-Json -Compress -Depth 8))
    exit 2
}
if ([string]::IsNullOrEmpty($finalPublicTerminalText)) {
    $missingTerminalFailure = [ordered]@{
        schema_version = "mrie.phase3d_wrapper_final_terminal.v1"
        mode = "REHEARSAL"
        scenario = $Scenario
        reproduction_id = $ReproductionId
        assurance_profile = $trustedSyntheticAssuranceProfile
        identity_assurance = "NOT_SEALED__DRIFT_DETECTION_ONLY"
        same_account_concurrent_mutation_assumption = "ABSENT_DURING_GOVERNED_RUN"
        same_account_concurrent_mutation_protection = $false
        filesystem_containment = "NOT_PROVIDED"
        filesystem_access_evidence = "INCOMPLETE__APPLICATION_DECLARED_ONLY"
        atomic_filesystem_capacity_enforcement = $false
        outside_root_filesystem_effects = "NOT_VERIFIED"
        network_egress_protection = $false
        native_egress = "NOT_VERIFIED"
        clean_environment_proof = $false
        hermeticity = $false
        accepted_data_access = "PROHIBITED"
        process_tree_containment = "UNPROVABLE"
        status = "FAIL_CLOSED"
        terminal_stage = "WRAPPER_FINALIZATION"
        reason_code = "WRAPPER_TERMINAL_MISSING"
        reason = "The wrapper-owned final terminal was not committed."
        authority_disposition = "NO_TIER_1_AUTHORITY_GRANTED_OR_CONSUMED"
        completed_at = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffffffZ")
    }
    [Console]::Out.WriteLine(($missingTerminalFailure | ConvertTo-Json -Compress -Depth 8))
    exit 2
}
[Console]::Out.WriteLine($finalPublicTerminalText)
exit $childExitCode
