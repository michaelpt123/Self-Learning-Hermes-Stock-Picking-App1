"""Synthetic contract tests for the Stage A protected-namespace readiness audit."""

from __future__ import annotations

import argparse
import ast
import inspect
import json
import struct
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import pytest

from scripts.prototypes import (
    phase3b_protected_namespace_readiness_audit as audit,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/prototypes/phase3b_protected_namespace_readiness_audit.py"


def _sid(value: str) -> bytes:
    parts = value.split("-")
    assert parts[:2] == ["S", "1"]
    authority = int(parts[2])
    subauthorities = [int(item) for item in parts[3:]]
    return (
        bytes((1, len(subauthorities)))
        + authority.to_bytes(6, "big")
        + b"".join(item.to_bytes(4, "little") for item in subauthorities)
    )


def _standard_ace(
    ace_type: int,
    mask: int,
    sid: str,
    *,
    flags: int = 0,
    trailing: bytes = b"",
) -> bytes:
    body = struct.pack("<L", mask) + _sid(sid) + trailing
    return struct.pack("<BBH", ace_type, flags, len(body) + 4) + body


def _unsupported_ace(*, ace_type: int = 0x05, flags: int = 0) -> bytes:
    body = b"\x00" * 8
    return struct.pack("<BBH", ace_type, flags, len(body) + 4) + body


def _descriptor(
    aces: tuple[bytes, ...] = (),
    *,
    owner: str | None = "S-1-5-18",
    control: int | None = None,
    dacl_present: bool = True,
    null_dacl: bool = False,
    acl_tail: bytes = b"",
) -> bytes:
    effective_control = audit.SE_SELF_RELATIVE
    if dacl_present:
        effective_control |= audit.SE_DACL_PRESENT
    if control is not None:
        effective_control |= control

    owner_bytes = _sid(owner) if owner is not None else b""
    owner_offset = 20 if owner_bytes else 0
    if null_dacl or not dacl_present:
        dacl_offset = 0
        acl = b""
    else:
        dacl_offset = 20 + len(owner_bytes)
        ace_bytes = b"".join(aces)
        acl_size = 8 + len(ace_bytes) + len(acl_tail)
        acl = struct.pack("<BBHHH", 2, 0, acl_size, len(aces), 0) + ace_bytes + acl_tail

    header = struct.pack(
        "<BBHLLLL",
        1,
        0,
        effective_control,
        owner_offset,
        0,
        0,
        dacl_offset,
    )
    return header + owner_bytes + acl


def _safe_observations() -> tuple[audit.DirectoryObservation, ...]:
    observations: list[audit.DirectoryObservation] = []
    for index, (label, requested_path) in enumerate(audit.EXACT_PATHS, start=1):
        observations.append(
            audit.DirectoryObservation(
                label=label,
                requested_path=requested_path,
                final_path=audit._expected_final_path(requested_path),
                file_id_128=f"{index:032X}",
                volume_serial_64="0000000000001234",
                volume_serial_32="00001234",
                volume_identity_sha256="A" * 64,
                filesystem_name="NTFS",
                filesystem_flags="0x00000001",
                drive_type=audit.DRIVE_FIXED,
                file_attributes=f"0x{audit.FILE_ATTRIBUTE_DIRECTORY:08X}",
                reparse_tag="0x00000000",
                owner_reference="SID_SHA256:" + ("B" * 64),
                owner_matches_planned_reader_shape=False,
                dacl_present=True,
                null_dacl=False,
                dacl_protected=True,
                dacl_canonical=True,
                dacl_ace_count=1,
                inherited_ace_count=0,
                omitted_ace_count=0,
                security_descriptor_sha256="C" * 64,
                dacl_sha256="D" * 64,
                relevant_aces=(),
                planned_reader_broad_grants=(),
                controller_allowed={"ADD_SUBDIRECTORY_OR_APPEND_DATA": label == "mrie_root"},
                ambiguities=(),
                first_binding_sha256="E" * 64,
                retained_binding_sha256="E" * 64,
                reopened_binding_sha256="E" * 64,
                binding_stable=True,
            )
        )
    return tuple(observations)


def test_scope_constants_and_broad_principal_allowlist_are_exact() -> None:
    assert Path(r"C:\Projects\Market Rotation Intelligence Engine") == audit.EXPECTED_PROJECT_ROOT
    assert audit.EXACT_PATHS == (
        ("host_volume_root", "C:\\"),
        ("project_parent", r"C:\Projects"),
        ("mrie_root", r"C:\Projects\Market Rotation Intelligence Engine"),
    )
    assert audit.RELATIVE_COMPONENTS == ("Projects", "Market Rotation Intelligence Engine")
    assert (
        frozenset(
            {
                "S-1-1-0",
                "S-1-2-0",
                "S-1-2-1",
                "S-1-5-3",
                "S-1-5-4",
                "S-1-5-11",
                "S-1-5-15",
                "S-1-5-32-545",
                "S-1-5-113",
            }
        )
        == audit.PLANNED_READER_SIDS
    )
    assert audit.DANGEROUS_RIGHTS == {
        "ADD_FILE_OR_WRITE_DATA": audit.FILE_ADD_FILE,
        "ADD_SUBDIRECTORY_OR_APPEND_DATA": audit.FILE_ADD_SUBDIRECTORY,
        "WRITE_EA": audit.FILE_WRITE_EA,
        "DELETE_CHILD": audit.FILE_DELETE_CHILD,
        "WRITE_ATTRIBUTES": audit.FILE_WRITE_ATTRIBUTES,
        "DELETE": audit.DELETE,
        "WRITE_DAC": audit.WRITE_DAC,
        "WRITE_OWNER": audit.WRITE_OWNER,
    }


def test_handle_policy_is_minimal_metadata_only_shared_and_no_follow() -> None:
    assert audit.OPEN_ACCESS == audit.FILE_READ_ATTRIBUTES | audit.READ_CONTROL
    assert audit.OPEN_SHARE == (
        audit.FILE_SHARE_READ | audit.FILE_SHARE_WRITE | audit.FILE_SHARE_DELETE
    )
    assert audit.ROOT_OPEN_FLAGS == (
        audit.FILE_FLAG_BACKUP_SEMANTICS | audit.FILE_FLAG_OPEN_REPARSE_POINT
    )
    assert audit.RELATIVE_OPEN_OPTIONS == (
        audit.FILE_DIRECTORY_FILE | audit.FILE_OPEN_REPARSE_POINT
    )
    assert (
        audit.OPEN_ACCESS
        & (
            audit.FILE_ADD_FILE
            | audit.FILE_ADD_SUBDIRECTORY
            | audit.FILE_WRITE_EA
            | audit.FILE_DELETE_CHILD
            | audit.FILE_WRITE_ATTRIBUTES
            | audit.DELETE
            | audit.WRITE_DAC
            | audit.WRITE_OWNER
            | audit.GENERIC_WRITE
            | audit.GENERIC_ALL
        )
        == 0
    )


@pytest.mark.parametrize(
    ("generic", "expected"),
    [
        (audit.GENERIC_READ, audit.FILE_GENERIC_READ),
        (audit.GENERIC_WRITE, audit.FILE_GENERIC_WRITE),
        (audit.GENERIC_EXECUTE, audit.FILE_GENERIC_EXECUTE),
        (audit.GENERIC_ALL, audit.FILE_ALL_ACCESS),
        (
            audit.GENERIC_READ | audit.GENERIC_WRITE | audit.DELETE,
            audit.FILE_GENERIC_READ | audit.FILE_GENERIC_WRITE | audit.DELETE,
        ),
    ],
)
def test_generic_mapping_replaces_every_generic_bit(generic: int, expected: int) -> None:
    mapped = audit._map_generic_mask(generic)
    assert mapped == expected
    assert (
        mapped
        & (audit.GENERIC_READ | audit.GENERIC_WRITE | audit.GENERIC_EXECUTE | audit.GENERIC_ALL)
        == 0
    )


def test_broad_grant_screen_is_conservative_and_deny_does_not_cancel_allow() -> None:
    users = "S-1-5-32-545"
    aces = (
        audit.AceRecord(0, audit.ACCESS_DENIED_ACE_TYPE, 0, audit.FILE_ALL_ACCESS, users),
        audit.AceRecord(1, audit.ACCESS_ALLOWED_ACE_TYPE, 0, audit.GENERIC_ALL, users),
    )
    grants = audit._broad_grants(aces, null_dacl=False)
    assert "GENERIC_ALL" in grants
    assert "ADD_FILE_OR_WRITE_DATA" in grants
    assert "ADD_SUBDIRECTORY_OR_APPEND_DATA" in grants
    assert "WRITE_DAC" in grants
    assert "WRITE_OWNER" in grants


def test_broad_grant_screen_ignores_nonbroad_and_inherit_only_allows() -> None:
    aces = (
        audit.AceRecord(
            0,
            audit.ACCESS_ALLOWED_ACE_TYPE,
            0,
            audit.FILE_ALL_ACCESS,
            "S-1-5-21-1-2-3-1001",
        ),
        audit.AceRecord(
            1,
            audit.ACCESS_ALLOWED_ACE_TYPE,
            audit.INHERIT_ONLY_ACE,
            audit.FILE_ALL_ACCESS,
            "S-1-1-0",
        ),
        audit.AceRecord(
            2,
            audit.ACCESS_ALLOWED_ACE_TYPE,
            0,
            audit.FILE_ALL_ACCESS,
            "S-1-3-0",  # CREATOR OWNER is not the planned Reader token.
        ),
    )
    assert audit._broad_grants(aces, null_dacl=False) == ()
    null_grants = audit._broad_grants((), null_dacl=True)
    assert set(null_grants) == {*audit.DANGEROUS_RIGHTS, "GENERIC_ALL", "GENERIC_WRITE"}


def test_descriptor_parser_handles_absent_and_null_dacls_fail_closed() -> None:
    absent = audit._parse_security_descriptor(_descriptor(dacl_present=False))
    assert absent.dacl_present is False
    assert absent.null_dacl is True
    assert absent.aces == ()
    assert absent.dacl_sha256 is None

    null = audit._parse_security_descriptor(_descriptor(null_dacl=True))
    assert null.dacl_present is True
    assert null.null_dacl is True
    assert audit._broad_grants(null.aces, null_dacl=null.null_dacl)


def test_descriptor_parser_tracks_inheritance_protection_and_canonical_order() -> None:
    users = "S-1-5-32-545"
    aces = (
        _standard_ace(audit.ACCESS_DENIED_ACE_TYPE, audit.DELETE, users),
        _standard_ace(audit.ACCESS_ALLOWED_ACE_TYPE, audit.FILE_GENERIC_READ, users),
        _standard_ace(
            audit.ACCESS_DENIED_ACE_TYPE,
            audit.DELETE,
            users,
            flags=audit.INHERITED_ACE,
        ),
        _standard_ace(
            audit.ACCESS_ALLOWED_ACE_TYPE,
            audit.FILE_GENERIC_READ,
            users,
            flags=audit.INHERITED_ACE,
        ),
    )
    parsed = audit._parse_security_descriptor(_descriptor(aces, control=audit.SE_DACL_PROTECTED))
    assert parsed.dacl_protected is True
    assert parsed.canonical is True
    assert parsed.ace_count == 4
    assert parsed.inherited_ace_count == 2
    assert parsed.omitted_ace_count == 0
    assert parsed.ambiguities == ()
    assert [ace.inherited for ace in parsed.aces] == [False, False, True, True]


def test_descriptor_parser_marks_noncanonical_order_ambiguous() -> None:
    users = "S-1-5-32-545"
    parsed = audit._parse_security_descriptor(
        _descriptor(
            (
                _standard_ace(audit.ACCESS_ALLOWED_ACE_TYPE, audit.FILE_GENERIC_READ, users),
                _standard_ace(audit.ACCESS_DENIED_ACE_TYPE, audit.DELETE, users),
            )
        )
    )
    assert parsed.canonical is False
    assert parsed.ambiguities == ("DACL_ORDER_NOT_PROVEN_CANONICAL",)


def test_descriptor_parser_omits_unsupported_ace_and_records_ambiguity() -> None:
    parsed = audit._parse_security_descriptor(
        _descriptor((_unsupported_ace(flags=audit.INHERITED_ACE),))
    )
    assert parsed.ace_count == 1
    assert parsed.inherited_ace_count == 1
    assert parsed.omitted_ace_count == 1
    assert parsed.aces == ()
    assert parsed.canonical is False
    assert parsed.ambiguities == (
        "ACE_0_TYPE_0x05_UNSUPPORTED",
        "DACL_ORDER_NOT_PROVEN_CANONICAL",
    )


@pytest.mark.parametrize("ace_type", [0x05, 0x09, 0x0B])
def test_descriptor_parser_treats_object_and_callback_aces_as_unknown(
    ace_type: int,
) -> None:
    parsed = audit._parse_security_descriptor(_descriptor((_unsupported_ace(ace_type=ace_type),)))
    assert parsed.omitted_ace_count == 1
    assert f"ACE_0_TYPE_0x{ace_type:02X}_UNSUPPORTED" in parsed.ambiguities


def test_descriptor_parser_requires_an_owner_sid() -> None:
    parsed = audit._parse_security_descriptor(_descriptor(owner=None))
    assert parsed.owner_sid is None
    assert "OWNER_SID_ABSENT" in parsed.ambiguities


def test_accesscheck_descriptor_adds_only_an_in_memory_owner_sid_surrogate() -> None:
    original = _descriptor(
        (_standard_ace(audit.ACCESS_ALLOWED_ACE_TYPE, audit.FILE_GENERIC_READ, "S-1-5-32-545"),)
    )
    original_copy = bytes(original)
    compatible = audit._accesscheck_compatible_descriptor(original)

    assert original == original_copy
    assert compatible != original
    _, _, _, owner_offset, group_offset, _, dacl_offset = struct.unpack_from(
        "<BBHLLLL", compatible, 0
    )
    owner_sid, owner_length = audit._sid_from_bytes(compatible, owner_offset, len(compatible))
    group_sid, group_length = audit._sid_from_bytes(compatible, group_offset, len(compatible))
    assert group_offset == len(original)
    assert group_sid == owner_sid
    assert group_length == owner_length
    assert (
        compatible[group_offset : group_offset + group_length]
        == compatible[owner_offset : owner_offset + owner_length]
    )
    assert dacl_offset == struct.unpack_from("<L", original, 16)[0]
    assert audit._parse_security_descriptor(compatible) == audit._parse_security_descriptor(
        original
    )


def test_accesscheck_descriptor_preserves_an_existing_valid_group() -> None:
    original = _descriptor()
    owner_offset = struct.unpack_from("<L", original, 4)[0]
    _, owner_length = audit._sid_from_bytes(original, owner_offset, len(original))
    with_group = bytearray(original)
    group_offset = len(with_group)
    with_group.extend(original[owner_offset : owner_offset + owner_length])
    struct.pack_into("<L", with_group, 8, group_offset)
    value = bytes(with_group)

    assert audit._accesscheck_compatible_descriptor(value) is value


@pytest.mark.parametrize(
    ("value", "reason_code"),
    [
        (b"\x00" * 19, "ACCESSCHECK_DESCRIPTOR_HEADER_TRUNCATED"),
        (_descriptor(owner=None), "ACCESSCHECK_DESCRIPTOR_OWNER_ABSENT"),
    ],
)
def test_accesscheck_descriptor_rejects_missing_required_structure(
    value: bytes, reason_code: str
) -> None:
    with pytest.raises(audit.AuditError) as raised:
        audit._accesscheck_compatible_descriptor(value)
    assert raised.value.reason_code == reason_code


def test_accesscheck_descriptor_rejects_non_self_relative_input() -> None:
    value = bytearray(_descriptor())
    control = struct.unpack_from("<H", value, 2)[0] & ~audit.SE_SELF_RELATIVE
    struct.pack_into("<H", value, 2, control)
    with pytest.raises(audit.AuditError) as raised:
        audit._accesscheck_compatible_descriptor(bytes(value))
    assert raised.value.reason_code == "ACCESSCHECK_DESCRIPTOR_NOT_SELF_RELATIVE"


@pytest.mark.parametrize(
    ("value", "reason_code"),
    [
        (b"\x00" * 19, "SECURITY_DESCRIPTOR_HEADER_TRUNCATED"),
        (
            struct.pack(
                "<BBHLLLL",
                1,
                0,
                audit.SE_SELF_RELATIVE | audit.SE_DACL_PRESENT,
                0,
                0,
                0,
                40,
            ),
            "DACL_HEADER_OUT_OF_BOUNDS",
        ),
        (
            struct.pack(
                "<BBHLLLLBBHHH",
                1,
                0,
                audit.SE_SELF_RELATIVE | audit.SE_DACL_PRESENT,
                0,
                0,
                0,
                20,
                2,
                0,
                7,
                0,
                0,
            ),
            "DACL_LENGTH_INVALID",
        ),
    ],
)
def test_descriptor_parser_rejects_malformed_bounds(value: bytes, reason_code: str) -> None:
    with pytest.raises(audit.AuditError) as raised:
        audit._parse_security_descriptor(value)
    assert raised.value.reason_code == reason_code


def test_descriptor_parser_records_non_self_relative_and_trailing_ace_bytes() -> None:
    users = "S-1-5-32-545"
    value = _descriptor(
        (
            _standard_ace(
                audit.ACCESS_ALLOWED_ACE_TYPE, audit.FILE_GENERIC_READ, users, trailing=b"X"
            ),
        )
    )
    mutable = bytearray(value)
    control = struct.unpack_from("<H", mutable, 2)[0] & ~audit.SE_SELF_RELATIVE
    struct.pack_into("<H", mutable, 2, control)
    parsed = audit._parse_security_descriptor(bytes(mutable))
    assert parsed.ambiguities == (
        "ACE_0_TRAILING_BYTES",
        "SECURITY_DESCRIPTOR_NOT_SELF_RELATIVE",
    )


def test_disposition_ready_requires_complete_stable_safe_chain() -> None:
    disposition, checks, reasons = audit._decide(_safe_observations())
    assert disposition == "READY_FOR_ROLE_BOOTSTRAP"
    assert reasons == ()
    assert {item["status"] for item in checks} == {"PASS"}
    parent_check = next(item for item in checks if item["id"] == "PROSPECTIVE-PARENT-01")
    assert "OWNER+DACL-only AccessCheck permits" in parent_check["summary"]
    assert "actual creation are not evaluated" in parent_check["summary"]


def test_disposition_execution_error_precedes_observed_conditions() -> None:
    unsafe = tuple(
        replace(item, null_dacl=True, binding_stable=False) for item in _safe_observations()
    )
    disposition, checks, reasons = audit._decide(
        unsafe,
        execution_error={"reasonCode": "TOKEN_QUERY_FAILED"},
    )
    assert disposition == "DATA_INSUFFICIENT"
    assert checks == [
        {
            "id": "METADATA-01",
            "status": "UNKNOWN",
            "summary": "An exact handle-bound metadata or token query did not complete.",
        }
    ]
    assert reasons == ("TOKEN_QUERY_FAILED",)


@pytest.mark.parametrize("uncertainty", ["ambiguity", "unstable"])
def test_disposition_uncertainty_without_known_blocker_is_data_insufficient(
    uncertainty: str,
) -> None:
    observations = list(_safe_observations())
    if uncertainty == "ambiguity":
        observations[0] = replace(observations[0], ambiguities=("ACE_0_TYPE_0x05_UNSUPPORTED",))
    else:
        observations[0] = replace(observations[0], binding_stable=False)
    disposition, _, reasons = audit._decide(tuple(observations))
    assert disposition == "DATA_INSUFFICIENT"
    assert reasons in (
        ("ACL_SEMANTICS_NOT_FULLY_EVALUABLE",),
        ("BINDING_NOT_STABLE",),
    )


def test_disposition_known_blocker_precedes_acl_and_binding_uncertainty() -> None:
    observations = list(_safe_observations())
    observations[0] = replace(
        observations[0],
        planned_reader_broad_grants=("WRITE_DAC",),
        ambiguities=("ACE_0_TYPE_0x05_UNSUPPORTED",),
        binding_stable=False,
    )
    disposition, _, reasons = audit._decide(tuple(observations))
    assert disposition == "NOT_READY"
    assert reasons == (
        "ACL_SEMANTICS_NOT_FULLY_EVALUABLE",
        "BINDING_NOT_STABLE",
        "BROAD_PRINCIPAL_DANGEROUS_ALLOW",
    )


@pytest.mark.parametrize(
    "change",
    [
        {"null_dacl": True},
        {"owner_matches_planned_reader_shape": True},
        {"filesystem_name": "ReFS"},
        {"drive_type": 4},
        {
            "file_attributes": f"0x{audit.FILE_ATTRIBUTE_DIRECTORY | audit.FILE_ATTRIBUTE_REPARSE_POINT:08X}",
            "reparse_tag": "0xA0000003",
        },
    ],
)
def test_disposition_observed_policy_blockers_are_not_ready(
    change: dict[str, Any],
) -> None:
    observations = list(_safe_observations())
    observations[0] = replace(observations[0], **change)
    disposition, _, _ = audit._decide(tuple(observations))
    assert disposition == "NOT_READY"


def test_relevant_ace_and_owner_output_redacts_unrelated_raw_sids() -> None:
    broad_sid = "S-1-5-32-545"
    unrelated_sid = "S-1-5-21-111-222-333-1001"
    controller_sid = "S-1-5-21-111-222-333-1002"
    parsed = audit._parse_security_descriptor(
        _descriptor(
            (
                _standard_ace(
                    audit.ACCESS_ALLOWED_ACE_TYPE, audit.FILE_GENERIC_READ, unrelated_sid
                ),
                _standard_ace(audit.ACCESS_ALLOWED_ACE_TYPE, audit.GENERIC_WRITE, broad_sid),
            ),
            owner=unrelated_sid,
        )
    )
    relevant = audit._relevant_aces(parsed)
    assert [record["sid"] for record in relevant] == [broad_sid]
    unrelated_reference = audit._sid_reference(unrelated_sid, controller_sid)
    controller_reference = audit._sid_reference(controller_sid, controller_sid)
    assert unrelated_reference is not None and unrelated_reference.startswith("SID_SHA256:")
    assert controller_reference is not None and controller_reference.startswith("CONTROLLER_USER:")
    assert unrelated_sid not in unrelated_reference
    assert controller_sid not in controller_reference


def test_observation_record_and_canonical_json_are_deterministic_and_redacted() -> None:
    observation = _safe_observations()[0]
    record = audit._observation_record(observation)
    assert "ownerSid" not in record
    assert record["ownerReference"] == observation.owner_reference
    assert record["dacl"]["relevantAces"] == []  # type: ignore[index]

    first = audit._canonical_json_bytes({"z": 1, "a": {"b": 2}})
    second = audit._canonical_json_bytes({"a": {"b": 2}, "z": 1})
    assert first == second == b'{"a":{"b":2},"z":1}\n'
    assert json.loads(first) == {"a": {"b": 2}, "z": 1}
    with pytest.raises(ValueError):
        audit._canonical_json_bytes({"invalid": float("nan")})


def test_source_has_no_forbidden_enumeration_mutation_network_or_elevation_api() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source)

    imported_roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_roots.update(alias.name.split(".", maxsplit=1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imported_roots.add(node.module.split(".", maxsplit=1)[0])
    assert imported_roots.isdisjoint(
        {"ftplib", "http", "httpx", "requests", "socket", "subprocess", "urllib", "yfinance"}
    )

    called_attributes = {
        node.func.attr.casefold()
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }
    assert called_attributes.isdisjoint(
        {
            "glob",
            "iglob",
            "iterdir",
            "listdir",
            "rglob",
            "scandir",
            "walk",
        }
    )

    forbidden_native_apis = {
        "AdjustTokenPrivileges",
        "AttachVirtualDisk",
        "CreateDirectoryW",
        "CreateProcessAsUserW",
        "CreateSymbolicLinkW",
        "CreateVirtualDisk",
        "DeleteFileW",
        "DetachVirtualDisk",
        "DeviceIoControl",
        "FindFirstFileW",
        "FindNextFileW",
        "MoveFileExW",
        "LookupAccountSidW",
        "NetLocalGroupAddMembers",
        "NetUserAdd",
        "RemoveDirectoryW",
        "ReplaceFileW",
        "SetEntriesInAclW",
        "SetFileSecurityW",
        "SetNamedSecurityInfoW",
        "SetSecurityInfo",
        "ShellExecuteExW",
        "ShellExecuteW",
    }
    for api in forbidden_native_apis:
        assert api not in source
    assert '"runas"' not in source.casefold()
    assert "data/raw/yahoo" not in source.replace("\\", "/").casefold()
    assert "checkpoint3b-initial-backfill-attempt" not in source.casefold()
    assert "SACL_SECURITY_INFORMATION" not in source


def test_relative_open_rejects_every_nonfrozen_component_before_native_call() -> None:
    class NeverNative:
        def __getattr__(self, name: str) -> object:
            raise AssertionError(f"native API unexpectedly requested: {name}")

    for component in (
        ".",
        "..",
        "Projects\\child",
        "Projects/child",
        r"C:\Projects",
        r"\\server\share",
        "${ENV}",
        "Market Rotation Intelligence Engine:stream",
    ):
        with pytest.raises(audit.AuditError) as raised:
            audit._open_relative_directory(NeverNative(), 1, component)  # type: ignore[arg-type]
        assert raised.value.reason_code == "RELATIVE_COMPONENT_NOT_AUTHORIZED"


def test_relative_open_uses_exact_minimal_native_policy() -> None:
    captured: dict[str, object] = {}

    class FakeNative:
        def nt_create_file(self, *args: object) -> int:
            handle_pointer = args[0]
            object_attributes_pointer = args[2]
            handle_pointer._obj.value = 4242  # type: ignore[attr-defined]
            attributes = object_attributes_pointer._obj  # type: ignore[attr-defined]
            captured.update(
                {
                    "access": args[1],
                    "root": attributes.root_directory,
                    "component": attributes.object_name.contents.buffer,
                    "share": args[6],
                    "disposition": args[7],
                    "options": args[8],
                }
            )
            return 0

    handle = audit._open_relative_directory(FakeNative(), 1234, "Projects")  # type: ignore[arg-type]
    assert handle == 4242
    assert captured == {
        "access": audit.OPEN_ACCESS,
        "root": 1234,
        "component": "Projects",
        "share": audit.OPEN_SHARE,
        "disposition": audit.FILE_OPEN,
        "options": audit.RELATIVE_OPEN_OPTIONS,
    }


def test_reparse_ancestor_stops_before_relative_descendant(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened_components: list[str] = []
    closed: list[int] = []

    class FakeNative:
        @staticmethod
        def get_drive_type(path: str) -> int:
            assert path == "C:\\"
            return audit.DRIVE_FIXED

        @staticmethod
        def close(handle: int) -> None:
            closed.append(handle)

    root = replace(
        _safe_observations()[0],
        file_attributes=f"0x{audit.FILE_ATTRIBUTE_DIRECTORY | audit.FILE_ATTRIBUTE_REPARSE_POINT:08X}",
        reparse_tag="0xA0000003",
    )
    controller = audit.ControllerContext(
        observation=audit.ControllerTokenObservation(
            "A" * 64, 0, "B" * 64, False, "MEDIUM_OR_LOWER"
        ),
        user_sid="S-1-5-21-1-2-3-1001",
        token_sids=frozenset(),
        impersonation_token=7,
    )
    monkeypatch.setattr(audit, "_open_root", lambda native: 11)

    def open_relative(native: object, parent: int, component: str) -> int:
        opened_components.append(component)
        return 12

    monkeypatch.setattr(
        audit,
        "_open_relative_directory",
        open_relative,
    )
    monkeypatch.setattr(audit, "_capture_directory", lambda *args, **kwargs: root)

    handles, observations, stop = audit._open_capture_prefix(
        cast(audit.NativeBindings, FakeNative()),
        controller,
        limit=3,
    )
    assert handles == [11]
    assert observations == [root]
    assert stop == "KNOWN_UNSAFE_ANCESTOR_BLOCKED_DESCENT"
    assert opened_components == []
    audit._close_handles(cast(audit.NativeBindings, FakeNative()), handles)
    assert closed == [11]


def test_source_hash_mismatch_blocks_before_native_construction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(audit, "_sha256_file", lambda path: "B" * 64)
    monkeypatch.setattr(
        audit,
        "NativeBindings",
        lambda: pytest.fail("NativeBindings must not be constructed after a freeze mismatch"),
    )
    args = argparse.Namespace(
        audit_id="namespace-readiness-20260902t000000z-deadbeef",
        expected_source_sha256="A" * 64,
        expected_test_sha256="A" * 64,
        expected_proposal_sha256="A" * 64,
        expected_authorization_sha256="A" * 64,
        execution_commit="a" * 40,
    )
    with pytest.raises(audit.AuditError) as raised:
        audit._run(args)
    assert raised.value.reason_code == "RUN_SOURCE_SHA256_MISMATCH"


def test_authorization_hash_mismatch_blocks_before_native_construction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(audit, "_sha256_file", lambda path: "A" * 64)
    monkeypatch.setattr(audit, "AUTHORIZATION_PATH", SOURCE)
    monkeypatch.setattr(
        audit,
        "NativeBindings",
        lambda: pytest.fail("NativeBindings must not be constructed after a freeze mismatch"),
    )
    args = argparse.Namespace(
        audit_id="namespace-readiness-20260902t000000z-deadbeef",
        expected_source_sha256="A" * 64,
        expected_test_sha256="A" * 64,
        expected_proposal_sha256="A" * 64,
        expected_authorization_sha256="A" * 64,
        execution_commit="a" * 40,
    )
    with pytest.raises(audit.AuditError) as raised:
        audit._run(args)
    assert raised.value.reason_code == "RUN_AUTHORIZATION_SHA256_MISMATCH"


def _frozen_run_args(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> argparse.Namespace:
    audit_id = "namespace-readiness-20260902t000000z-deadbeef"
    source_sha256 = "A" * 64
    test_sha256 = "B" * 64
    proposal_sha256 = "C" * 64
    execution_commit = "d" * 40
    authorization_bytes = (
        f"**Audit ID:** `{audit_id}`\n"
        f"**Implementation freeze commit:** `{execution_commit}`\n"
        f"**Audit source SHA-256:** `{source_sha256}`\n"
        f"**Focused test SHA-256:** `{test_sha256}`\n"
        f"**Proposal SHA-256:** `{proposal_sha256}`\n"
    ).encode()
    authorization_path = tmp_path / "authorization.md"
    authorization_path.write_bytes(authorization_bytes)
    monkeypatch.setattr(audit, "AUTHORIZATION_PATH", authorization_path)

    frozen_hashes = {
        Path(audit.__file__): source_sha256,
        audit.TEST_PATH: test_sha256,
        audit.PROPOSAL_PATH: proposal_sha256,
        audit.EXECUTION_FREEZE_PATH: "E" * 64,
    }
    monkeypatch.setattr(audit, "_sha256_file", lambda path: frozen_hashes[path])
    return argparse.Namespace(
        audit_id=audit_id,
        expected_source_sha256=source_sha256,
        expected_test_sha256=test_sha256,
        expected_proposal_sha256=proposal_sha256,
        expected_authorization_sha256=audit._sha256_bytes(authorization_bytes),
        execution_commit=execution_commit,
    )


def test_post_preflight_metadata_failure_returns_canonical_data_insufficient(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    args = _frozen_run_args(tmp_path, monkeypatch)
    closed: list[int] = []

    class FakeNative:
        @staticmethod
        def close(handle: int) -> None:
            closed.append(handle)

    controller = audit.ControllerContext(
        observation=audit.ControllerTokenObservation(
            "A" * 64, 1, "B" * 64, False, "MEDIUM_OR_LOWER"
        ),
        user_sid="S-1-5-21-1-2-3-1001",
        token_sids=frozenset(),
        impersonation_token=7,
    )
    monkeypatch.setattr(audit, "NativeBindings", FakeNative)
    monkeypatch.setattr(audit, "_open_controller_context", lambda native: controller)

    def fail_inspection(
        native: object, context: audit.ControllerContext
    ) -> tuple[tuple[audit.DirectoryObservation, ...], str | None]:
        raise audit.AuditError("FILE_ID_INFO_QUERY_FAILED", winerror=5)

    monkeypatch.setattr(audit, "_inspect_chain", fail_inspection)

    envelope = audit._run(args)
    body = cast(dict[str, Any], envelope["body"])
    assert envelope["schema"] == "mrie.protected-namespace-readiness-result.v1"
    assert body["disposition"] == "DATA_INSUFFICIENT"
    assert body["executionError"] == {
        "reasonCode": "FILE_ID_INFO_QUERY_FAILED",
        "winError": 5,
    }
    assert body["observations"] == []
    assert body["outputChannel"] == "STDOUT_ONLY"
    assert "FILE_ID_INFO_QUERY_FAILED" in body["reasonCodes"]
    assert closed == [7]
    assert envelope["bodySha256"] == audit._sha256_bytes(audit._canonical_json_bytes(body))


def test_elevated_context_refusal_is_not_packaged_as_an_authorized_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    args = _frozen_run_args(tmp_path, monkeypatch)

    class FakeNative:
        pass

    monkeypatch.setattr(audit, "NativeBindings", FakeNative)

    def refuse(native: object) -> audit.ControllerContext:
        raise audit.AuditError("ELEVATED_OR_HIGH_INTEGRITY_TOKEN_REFUSED")

    monkeypatch.setattr(audit, "_open_controller_context", refuse)
    with pytest.raises(audit.AuditError) as raised:
        audit._run(args)
    assert raised.value.reason_code == "ELEVATED_OR_HIGH_INTEGRITY_TOKEN_REFUSED"


def test_token_elevation_uses_one_fixed_size_query_without_a_probe() -> None:
    calls: list[tuple[int, int, bool]] = []

    class FakeNative:
        @staticmethod
        def get_token_information(
            token: int,
            information_class: int,
            output: object,
            output_length: int,
            returned: object,
        ) -> bool:
            calls.append((information_class, output_length, output is not None))
            audit.ctypes.cast(output, audit.ctypes.POINTER(audit.wintypes.DWORD)).contents.value = 1
            audit.ctypes.cast(
                returned, audit.ctypes.POINTER(audit.wintypes.DWORD)
            ).contents.value = audit.ctypes.sizeof(audit.wintypes.DWORD())
            return True

        @staticmethod
        def last_error(reason_code: str) -> audit.AuditError:
            return audit.AuditError(reason_code)

    assert audit._token_elevation_value(cast(audit.NativeBindings, FakeNative()), 123) is True
    assert calls == [
        (
            audit.TOKEN_ELEVATION_CLASS,
            audit.ctypes.sizeof(audit.wintypes.DWORD()),
            True,
        )
    ]


def test_real_controller_context_preserves_elevated_refusal_through_close_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_buffer = audit.ctypes.create_string_buffer(audit.ctypes.sizeof(audit.TokenUser))
    token_user = audit.ctypes.cast(user_buffer, audit.ctypes.POINTER(audit.TokenUser)).contents
    token_user.user.sid = 1

    groups_buffer = audit.ctypes.create_string_buffer(audit.ctypes.sizeof(audit.wintypes.DWORD))
    audit.ctypes.cast(groups_buffer, audit.ctypes.POINTER(audit.wintypes.DWORD)).contents.value = 0

    integrity_buffer = audit.ctypes.create_string_buffer(
        audit.ctypes.sizeof(audit.TokenMandatoryLabel)
    )
    mandatory_label = audit.ctypes.cast(
        integrity_buffer, audit.ctypes.POINTER(audit.TokenMandatoryLabel)
    ).contents
    mandatory_label.label.sid = 2

    buffers = {
        audit.TOKEN_USER_CLASS: user_buffer,
        audit.TOKEN_GROUPS_CLASS: groups_buffer,
        audit.TOKEN_INTEGRITY_LEVEL_CLASS: integrity_buffer,
    }
    monkeypatch.setattr(
        audit,
        "_token_information_bytes",
        lambda native, token, information_class: buffers[information_class],
    )
    monkeypatch.setattr(audit, "_token_elevation_value", lambda native, token: True)
    monkeypatch.setattr(
        audit,
        "_sid_pointer_to_string",
        lambda native, pointer: "S-1-5-21-1-2-3-1001" if pointer == 1 else "S-1-16-8192",
    )

    close_calls: list[int | None] = []

    class FakeNative:
        @staticmethod
        def get_current_process() -> int:
            return -1

        @staticmethod
        def open_process_token(process: int, access: int, output: object) -> bool:
            audit.ctypes.cast(
                output, audit.ctypes.POINTER(audit.wintypes.HANDLE)
            ).contents.value = 123
            return True

        @staticmethod
        def close(handle: int | None) -> None:
            close_calls.append(handle)
            if handle == 123:
                raise audit.AuditError("HANDLE_CLOSE_FAILED", winerror=6)

        @staticmethod
        def last_error(reason_code: str) -> audit.AuditError:
            return audit.AuditError(reason_code)

    with pytest.raises(audit.AuditError) as raised:
        audit._open_controller_context(cast(audit.NativeBindings, FakeNative()))
    assert raised.value.reason_code == "ELEVATED_OR_HIGH_INTEGRITY_TOKEN_REFUSED"
    assert close_calls == [123, None]


def test_run_emits_envelope_without_any_filesystem_output_primitive() -> None:
    source = inspect.getsource(audit._run)
    assert source.index("_open_controller_context") < source.index("_inspect_chain")
    forbidden_output_fragments = (
        ".mkdir(",
        ".open(",
        ".write_bytes(",
        ".write_text(",
        "os.fsync",
        "os.lstat",
        "resultPath",
    )
    assert all(fragment not in source for fragment in forbidden_output_fragments)
    assert '"outputChannel": "STDOUT_ONLY"' in source
    assert "return envelope" in source
    assert '"uacElevationRequested": False' in source
    assert '"uacElevation": False' not in source


def test_host_security_query_remains_owner_and_dacl_only() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    assert "GROUP_SECURITY_INFORMATION" not in source
    query_source = inspect.getsource(audit._get_security_descriptor)
    assert "OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION" in query_source
    assert "IN_MEMORY_ACCESSCHECK_PRIMARY_GROUP_SURROGATE" in inspect.getsource(audit._run)


def test_validation_and_self_test_contracts_remain_pure_in_memory() -> None:
    validation = audit._validation_result()
    assert validation["status"] == "PASS"
    assert validation["exactPaths"] == [path for _, path in audit.EXACT_PATHS]
    assert validation["externalAncestorInspection"] is False
    assert validation["mutationCapableHandleRequested"] is False
    assert validation["historicalRawAccess"] is False
    assert validation["networkAccess"] is False
    assert validation["uacElevationRequested"] is False

    self_test = audit._self_test_result()
    assert self_test["status"] == "PASS"
    cases = self_test["cases"]
    assert isinstance(cases, dict)
    assert all(cases.values())
    assert self_test["externalAncestorInspection"] is False
    assert self_test["historicalRawAccess"] is False
    assert self_test["networkAccess"] is False
    assert self_test["uacElevationRequested"] is False
