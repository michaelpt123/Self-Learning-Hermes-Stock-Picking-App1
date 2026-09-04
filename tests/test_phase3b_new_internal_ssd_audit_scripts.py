"""Static safety tests for the new-internal-SSD governance audit scripts."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDENTITY_BINDER = ROOT / "scripts/phase3b_new_internal_ssd_identity_binding.ps1"


def _powershell_ast(script_path: Path) -> dict[str, object]:
    environment = os.environ.copy()
    environment["MRIE_TEST_SCRIPT_PATH"] = str(script_path)
    scanner = r"""
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    $env:MRIE_TEST_SCRIPT_PATH,
    [ref]$tokens,
    [ref]$errors
)
$commands = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.CommandAst] },
        $true
    ) | ForEach-Object { $_.GetCommandName() }
)
$functions = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] },
        $true
    ) | ForEach-Object { $_.Name }
)
$methods = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.InvokeMemberExpressionAst] },
        $true
    ) | ForEach-Object { $_.Member.Value }
)
$methodSignatures = @(
    $ast.FindAll(
        { param($node) $node -is [System.Management.Automation.Language.InvokeMemberExpressionAst] },
        $true
    ) | ForEach-Object { $_.Expression.Extent.Text + "::" + $_.Member.Value }
)
[ordered]@{
    errors = @($errors | ForEach-Object { $_.Message })
    commands = @($commands)
    functions = @($functions)
    methods = @($methods)
    method_signatures = @($methodSignatures)
} | ConvertTo-Json -Depth 4 -Compress
"""
    completed = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", scanner],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def _powershell_behavior(scenario: str) -> dict[str, object]:
    environment = os.environ.copy()
    environment["MRIE_TEST_SCRIPT_PATH"] = str(IDENTITY_BINDER)
    environment["MRIE_TEST_SCENARIO"] = scenario
    harness = r"""
. $env:MRIE_TEST_SCRIPT_PATH -DefineOnly

$disk = [pscustomobject]@{
    Number = [uint32]1
    FriendlyName = "Samsung SSD 990 PRO 1TB"
    BusType = "NVMe"
    PartitionStyle = "RAW"
    NumberOfPartitions = [uint32]0
    IsBoot = $false
    IsSystem = $false
    HealthStatus = "Healthy"
    OperationalStatus = @("Online")
    Size = [uint64]1000204886016
    SerialNumber = "S7TEST123456789"
    UniqueId = "EUI.002538B111TEST001"
    UniqueIdFormat = "FCPH Name"
    Path = "\\?\scsi#disk&ven_nvme&prod_samsung_test#1"
    Location = "Bus Number 3, Target Id 0, LUN 0"
}
$physical = [pscustomobject]@{
    DeviceId = "1"
    FriendlyName = "Samsung SSD 990 PRO 1TB"
    SerialNumber = " S7TEST123456789 "
    UniqueId = "S7TEST123456789"
    UniqueIdFormat = "Vendor Specific"
    ObjectId = "{1}\\TESTHOST\root/Microsoft/Windows/Storage/Providers_v2\SPACES_PhysicalDisk.ObjectId=TEST"
    Size = [uint64]1000204886016
    FirmwareVersion = "8B2QJXD7"
    BusType = "NVMe"
    MediaType = "SSD"
    HealthStatus = "Healthy"
    OperationalStatus = @("OK")
    PhysicalLocation = "PCI Slot 1"
}
$win32 = [pscustomobject]@{
    Index = [uint32]1
    PNPDeviceID = "SCSI\DISK&VEN_NVME&PROD_SAMSUNG_TEST\1"
    SerialNumber = "S7TEST123456789"
    DeviceID = "\\.\PHYSICALDRIVE1"
    Size = [uint64]1000204886016
    FirmwareRevision = "8B2QJXD7"
    Status = "OK"
    Model = "Samsung SSD 990 PRO 1TB"
    InterfaceType = "SCSI"
    MediaType = "Fixed hard disk media"
}
$pnp = [pscustomobject]@{
    InstanceId = "SCSI\DISK&VEN_NVME&PROD_SAMSUNG_TEST\1"
    Class = "DiskDrive"
    Status = "OK"
    FriendlyName = "Samsung SSD 990 PRO 1TB"
    Problem = "CM_PROB_NONE"
}
$location = [pscustomobject]@{
    Data = @("PCIROOT(0)#PCI(0100)#PCI(0000)", "pciroot(0)#pci(0100)#pci(0000)")
}

try {
    switch ($env:MRIE_TEST_SCENARIO) {
        "happy" {
            $snapshot = Convert-ProviderIdentitySnapshot -Disk $disk -PhysicalDisk $physical -Win32Disk $win32 -PnpDevice $pnp -LocationProperty $location -ExpectedDiskNumber 1
            [ordered]@{
                status = "PASS"
                reason = $null
                fingerprint = $snapshot.identity_tuple_sha256
                serial = $snapshot.identity_tuple.serial_normalized
                locations = @($snapshot.identity_tuple.pnp_location_paths)
            } | ConvertTo-Json -Depth 6 -Compress
        }
        "missing_boot_role" {
            $disk.IsBoot = $null
            [void](Convert-ProviderIdentitySnapshot -Disk $disk -PhysicalDisk $physical -Win32Disk $win32 -PnpDevice $pnp -LocationProperty $location -ExpectedDiskNumber 1)
        }
        "provider_mapping_mismatch" {
            $physical.DeviceId = "2"
            [void](Convert-ProviderIdentitySnapshot -Disk $disk -PhysicalDisk $physical -Win32Disk $win32 -PnpDevice $pnp -LocationProperty $location -ExpectedDiskNumber 1)
        }
        "missing_serial" {
            $physical.SerialNumber = $null
            [void](Convert-ProviderIdentitySnapshot -Disk $disk -PhysicalDisk $physical -Win32Disk $win32 -PnpDevice $pnp -LocationProperty $location -ExpectedDiskNumber 1)
        }
        "barrier_drift" {
            Assert-IdentityBarrierStable -First ([pscustomobject]@{ identity_tuple_sha256 = "A" * 64 }) -Second ([pscustomobject]@{ identity_tuple_sha256 = "B" * 64 })
        }
        "elevated_token" {
            Assert-NonElevatedToken -Observation ([pscustomobject]@{
                administrator_effective = $true
                system_effective = $false
                high_integrity_observed = $true
                approved_non_elevated_integrity = $false
            })
        }
        "ordered_non_elevated_token" {
            Assert-NonElevatedToken -Observation ([ordered]@{
                administrator_effective = $false
                system_effective = $false
                high_integrity_observed = $false
                approved_non_elevated_integrity = $true
            })
            [ordered]@{ status = "PASS"; reason = $null } | ConvertTo-Json -Compress
        }
        "zero_cardinality" {
            [void](Get-RequiredSingleton -Items @() -ReasonCode "ZERO_ITEMS" -Message "zero")
        }
        "multiple_cardinality" {
            [void](Get-RequiredSingleton -Items @(1, 2) -ReasonCode "MULTIPLE_ITEMS" -Message "multiple")
        }
        default {
            throw "Unknown synthetic scenario"
        }
    }
}
catch {
    [ordered]@{
        status = "BLOCKED"
        reason = $_.Exception.Data["MRIE_REASON_CODE"]
        message = $_.Exception.Message
    } | ConvertTo-Json -Depth 4 -Compress
}
"""
    completed = subprocess.run(
        ["powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", harness],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=30,
    )
    return json.loads(completed.stdout)


def test_identity_binder_parses_and_uses_only_frozen_read_only_commands() -> None:
    parsed = _powershell_ast(IDENTITY_BINDER)
    assert parsed["errors"] == []
    assert all(command for command in parsed["commands"])
    commands = {str(command).casefold() for command in parsed["commands"]}
    functions = {str(function).casefold() for function in parsed["functions"] if function}
    commands -= functions
    assert commands <= {
        "c:\\windows\\system32\\whoami.exe",
        "cimcmdlets\\get-ciminstance",
        "foreach-object",
        "microsoft.powershell.utility\\convertto-json",
        "pnpdevice\\get-pnpdevice",
        "pnpdevice\\get-pnpdeviceproperty",
        "select-object",
        "storage\\get-disk",
        "storage\\get-physicaldisk",
        "where-object",
    }
    assert all(method for method in parsed["methods"])
    methods = {str(method).casefold() for method in parsed["methods"]}
    assert methods <= {
        "add",
        "contains",
        "computehash",
        "create",
        "dispose",
        "getbytes",
        "getcurrent",
        "gettype",
        "isinrole",
        "matches",
        "new",
        "replace",
        "sort",
        "toarray",
        "tostring",
        "toupperinvariant",
        "trim",
        "tryparse",
        "writeline",
    }
    assert all(signature for signature in parsed["method_signatures"])
    signatures = {str(signature) for signature in parsed["method_signatures"]}
    assert signatures <= {
        "([BitConverter]::ToString($digest))::Replace",
        "([string]$Value)::Trim",
        "([string]$Value).Trim()::Trim",
        "[Array]::Sort",
        "[BitConverter]::ToString",
        "[Console]::Out::WriteLine",
        "[DateTime]::UtcNow::ToString",
        "[InvalidOperationException]::new",
        "[Security.Principal.WindowsIdentity]::GetCurrent",
        "[Security.Principal.WindowsPrincipal]::new",
        "[System.Collections.Generic.HashSet[string]]::new",
        "[System.Collections.Generic.List[string]]::new",
        "[System.Security.Cryptography.SHA256]::Create",
        "[System.Text.Encoding]::UTF8::GetBytes",
        "[System.Text.RegularExpressions.Regex]::Matches",
        "[System.Text.RegularExpressions.Regex]::Replace",
        "[UInt64]::TryParse",
        "$_.Exception::GetType",
        "$expectedFriendlyName::ToUpperInvariant",
        "$InputObject::Contains",
        "$integritySids::Add",
        "$principal::IsInRole",
        "$reasonCodes::Add",
        "$sha::ComputeHash",
        "$sha::Dispose",
        "$text::ToUpperInvariant",
        "$unique::Add",
        "$values::Add",
        "$values::ToArray",
    }


def test_identity_binder_contains_no_mutation_elevation_network_or_content_surface() -> None:
    source = IDENTITY_BINDER.read_text(encoding="utf-8")
    folded = source.casefold()
    forbidden = {
        "initialize-disk",
        "clear-disk",
        "set-disk",
        "update-disk",
        "new-partition",
        "remove-partition",
        "resize-partition",
        "set-partition",
        "format-volume",
        "set-volume",
        "repair-volume",
        "optimize-volume",
        "add-partitionaccesspath",
        "remove-partitionaccesspath",
        "new-storagepool",
        "set-storagepool",
        "new-virtualdisk",
        "enable-bitlocker",
        "disable-bitlocker",
        "manage-bde",
        "diskpart",
        "mountvol",
        "start-process",
        "invoke-command",
        "invoke-webrequest",
        "invoke-restmethod",
        "system.net.",
        "system.io.file]::write",
        "system.io.directory]::create",
        "get-childitem",
        "get-content",
        "[system.io.file]::open",
    }
    assert not {item for item in forbidden if item in folded}


def test_identity_binder_freezes_selector_barriers_and_nonmutation_assertions() -> None:
    source = IDENTITY_BINDER.read_text(encoding="utf-8")
    assert '"Samsung SSD 990 PRO 1TB"' in source
    assert '"8B2QJXD7"' in source
    assert '"READY_FOR_R1B_FREEZE"' in source
    assert '"IDENTITY_BARRIER_DRIFT"' in source
    assert "first_identity_barrier" in source
    assert "second_identity_barrier" in source
    assert "substantive_r2_queries_issued = $false" in source
    assert "host_mutation_commands_issued = 0" in source
    assert "raw_sector_or_content_read = $false" in source


def test_identity_binder_synthetic_happy_path_preserves_complete_values() -> None:
    result = _powershell_behavior("happy")
    assert result["status"] == "PASS"
    assert len(str(result["fingerprint"])) == 64
    assert result["serial"] == "S7TEST123456789"
    assert result["locations"] == ["PCIROOT(0)#PCI(0100)#PCI(0000)"]


def test_identity_binder_synthetic_missing_role_fails_closed() -> None:
    result = _powershell_behavior("missing_boot_role")
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "BOOT_ROLE_MISSING"


def test_identity_binder_synthetic_provider_mapping_fails_closed() -> None:
    result = _powershell_behavior("provider_mapping_mismatch")
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "PROVIDER_DEVICE_MAPPING_MISMATCH"


def test_identity_binder_synthetic_missing_serial_fails_closed() -> None:
    result = _powershell_behavior("missing_serial")
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "SERIAL_PROVIDER_VALUE_MISSING"


def test_identity_binder_synthetic_barrier_drift_fails_closed() -> None:
    result = _powershell_behavior("barrier_drift")
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "IDENTITY_BARRIER_DRIFT"


def test_identity_binder_synthetic_elevated_token_fails_closed() -> None:
    result = _powershell_behavior("elevated_token")
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "ELEVATED_TOKEN_PROHIBITED"


def test_identity_binder_accepts_ordered_dictionary_non_elevated_token() -> None:
    result = _powershell_behavior("ordered_non_elevated_token")
    assert result == {"status": "PASS", "reason": None}


def test_identity_binder_synthetic_provider_cardinality_fails_closed() -> None:
    zero = _powershell_behavior("zero_cardinality")
    multiple = _powershell_behavior("multiple_cardinality")
    assert zero["status"] == "BLOCKED"
    assert zero["reason"] == "ZERO_ITEMS"
    assert multiple["status"] == "BLOCKED"
    assert multiple["reason"] == "MULTIPLE_ITEMS"
