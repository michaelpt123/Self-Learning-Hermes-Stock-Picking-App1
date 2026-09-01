"""Pure synthetic tests for the dedicated ADR 0010 mounted-volume resolver."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal

import pytest

from mrie.sealed_evidence.contracts import (
    ActivationAttestation,
    ActivationBinding,
    ArtifactRetention,
    AuthorityBinding,
    CatalogAccessCapability,
    CatalogPrincipalEffectiveAccess,
    CrashState,
    Eligibility,
    GenerationLifecycle,
    GenerationLineage,
    GenerationStateRecord,
    MountedVolumeBinding,
    ObservedCatalogSecurityBinding,
    PartitionIdentity,
    SealedFileEntry,
    SealedGenerationManifest,
    SealedImageIdentity,
    SealedInventory,
    VirtualDiskIdentity,
    VolumeIdentity,
    WindowsFileIdentity,
    canonical_contract_bytes,
    contract_sha256,
)
from mrie.sealed_evidence.resolver import (
    MountedVolumeObservation,
    RelativeComponentObservation,
    RetainedFileObservation,
    RetainedSealedFileHandle,
    SealedHandleReleaseError,
    SealedVolumeResolutionError,
    SealedVolumeResolver,
    VerifiedSealedFile,
)

PROJECT_ROOT = Path(r"C:\Projects\Market Rotation Intelligence Engine")
MOUNT_PATH = str(PROJECT_ROOT / "data/quarantine/sealed-storage-synthetic/run-resolver-fake/mount")
OTHER_MOUNT_PATH = str(
    PROJECT_ROOT / "data/quarantine/sealed-storage-synthetic/run-resolver-other/mount"
)
VOLUME_GUID = "\\\\?\\Volume{RESOLVER-001}\\"
FILE_PATH = "payloads/synthetic.bin"
PAYLOAD = b"synthetic-evidence\n"
FILE_SHA256 = hashlib.sha256(PAYLOAD).hexdigest().upper()
IMAGE_SHA256 = "A" * 64
CODE_SHA256 = "C" * 64
CONFIGURATION_SHA256 = "D" * 64
SEALED_AT = datetime(2026, 9, 1, 12, 0, tzinfo=UTC)
VERIFIED_AT = SEALED_AT + timedelta(minutes=1)
ACTIVATED_AT = VERIFIED_AT + timedelta(minutes=1)

type _RoleSeparation = Literal[
    "DISTINCT_AUTHENTICATED",
    "SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION",
    "NOT_PROVEN",
]


def _file_identity(file_id: str) -> WindowsFileIdentity:
    return WindowsFileIdentity(volume_serial="0A0B-0C0D", file_id=file_id)


def _image() -> SealedImageIdentity:
    return SealedImageIdentity(
        relative_path=f"images/{IMAGE_SHA256}.vhdx",
        file_identity=WindowsFileIdentity(
            volume_serial="HOST-VOL-001",
            file_id="IMAGE-FILE-001",
        ),
        byte_count=8_388_608,
        sha256=IMAGE_SHA256,
        host_link_count=1,
    )


def _mount(
    image: SealedImageIdentity,
    *,
    access_paths: tuple[str, ...] = tuple(sorted((MOUNT_PATH, VOLUME_GUID))),
) -> MountedVolumeBinding:
    return MountedVolumeBinding(
        image=image,
        virtual_disk=VirtualDiskIdentity(
            disk_id="DISK-001",
            backing_image_file_identity=image.file_identity,
            backing_image_sha256=image.sha256,
            dependency_ids=("DEPENDENCY-001",),
        ),
        partition=PartitionIdentity(
            disk_id="DISK-001",
            partition_number=1,
            partition_guid="PARTITION-001",
            gpt_type_guid="EBD0A0A2-B9E5-4433-87C0-68B6B72699C7",
            offset_bytes=1_048_576,
            size_bytes=7_340_032,
        ),
        volume=VolumeIdentity(
            partition_guid="PARTITION-001",
            volume_guid=VOLUME_GUID,
            filesystem_serial="0A0B-0C0D",
            label="MRIE_SYNTH",
        ),
        registered_mount_path=MOUNT_PATH,
        access_paths=access_paths,
        verified_at=VERIFIED_AT,
    )


def _attestation(
    *,
    access_paths: tuple[str, ...] = tuple(sorted((MOUNT_PATH, VOLUME_GUID))),
    stream_names: tuple[str, ...] = (),
    role_separation: _RoleSeparation = "DISTINCT_AUTHENTICATED",
    catalog_owner_principal: str | None = None,
) -> ActivationAttestation:
    image = _image()
    mount = _mount(image, access_paths=access_paths)
    inventory = SealedInventory(
        entries=(
            SealedFileEntry(
                relative_path=FILE_PATH,
                file_identity=_file_identity("INNER-FILE-001"),
                byte_count=len(PAYLOAD),
                sha256=FILE_SHA256,
                stream_names=stream_names,
            ),
        )
    )
    if role_separation == "DISTINCT_AUTHENTICATED":
        principals = (
            "SYNTHETIC-BUILDER-SID",
            "SYNTHETIC-SEALER-SID",
            "SYNTHETIC-CUSTODIAN-SID",
            "SYNTHETIC-READER-SID",
        )
    else:
        principals = ("SYNTHETIC-SID",) * 4
    authority = AuthorityBinding(
        builder_principal=principals[0],
        sealer_principal=principals[1],
        custodian_principal=principals[2],
        reader_principal=principals[3],
        catalog_owner_principal=catalog_owner_principal or principals[2],
        catalog_dacl_sha256=CONFIGURATION_SHA256,
        role_separation=role_separation,
    )
    generation = SealedGenerationManifest(
        generation_id="generation-resolver-001",
        lineage=GenerationLineage(
            generation_id="generation-resolver-001",
            generation_sequence=1,
        ),
        image=image,
        mounted_volume=mount,
        inventory=inventory,
        inventory_sha256=contract_sha256(inventory),
        code_sha256=CODE_SHA256,
        configuration_sha256=CONFIGURATION_SHA256,
        authority=authority,
        sealed_at=SEALED_AT,
    )
    binding = ActivationBinding(
        generation=generation,
        authority=authority,
        generation_manifest_sha256=contract_sha256(generation),
        image_sha256=image.sha256,
        inventory_sha256=generation.inventory_sha256,
        storage_binding_sha256=contract_sha256(mount),
        code_sha256=generation.code_sha256,
        configuration_sha256=generation.configuration_sha256,
        read_only_verified_at=mount.verified_at,
        activated_at=ACTIVATED_AT,
        activation_sequence=1,
    )
    return ActivationAttestation.create(binding)


@dataclass(slots=True)
class _FakeRetainedHandle:
    payload: bytes
    closed: bool = False
    close_calls: int = 0
    close_error: BaseException | None = None

    def read_at(self, offset: int, byte_count: int) -> bytes:
        if self.closed:
            raise OSError("synthetic read after close")
        return self.payload[offset : offset + byte_count]

    def close(self) -> None:
        self.close_calls += 1
        if self.close_error is not None:
            raise self.close_error
        self.closed = True


@dataclass(slots=True)
class _FakeInspector:
    attestation: ActivationAttestation
    handle: _FakeRetainedHandle = field(default_factory=lambda: _FakeRetainedHandle(PAYLOAD))
    mount_override: MountedVolumeObservation | None = None
    component_override: tuple[RelativeComponentObservation, ...] | None = None
    file_override: RetainedFileObservation | None = None
    retained_mount_override: MountedVolumeObservation | None = None
    retained_mount_sequence: list[MountedVolumeObservation] = field(default_factory=list)
    file_sequence: list[RetainedFileObservation] = field(default_factory=list)
    open_calls: list[tuple[str, str]] = field(default_factory=list)
    observe_mount_calls: int = 0
    observe_retained_mount_calls: int = 0

    @property
    def expected_mount(self) -> MountedVolumeBinding:
        return self.attestation.binding.generation.mounted_volume

    @property
    def expected_file(self) -> SealedFileEntry:
        return self.attestation.binding.generation.inventory.entries[0]

    def default_mount(self, *, instance: str = "mount-instance-001") -> MountedVolumeObservation:
        expected = self.expected_mount
        return MountedVolumeObservation(
            image=expected.image,
            virtual_disk=expected.virtual_disk,
            partition=expected.partition,
            volume=expected.volume,
            registered_mount_path=MOUNT_PATH,
            access_paths=tuple(sorted((MOUNT_PATH, VOLUME_GUID))),
            read_only=True,
            virtual_disk_read_only=True,
            no_drive_letter=True,
            drive_letters=(),
            is_volume_mount=True,
            path_reparse_points=(MOUNT_PATH,),
            mount_instance_id=instance,
        )

    def default_components(self) -> tuple[RelativeComponentObservation, ...]:
        volume = self.expected_mount.volume
        return (
            RelativeComponentObservation(
                relative_path="payloads",
                volume=volume,
                mount_instance_id="mount-instance-001",
                is_directory=True,
                is_regular_file=False,
                is_reparse_point=False,
            ),
            RelativeComponentObservation(
                relative_path=FILE_PATH,
                volume=volume,
                mount_instance_id="mount-instance-001",
                is_directory=False,
                is_regular_file=True,
                is_reparse_point=False,
            ),
        )

    def default_file(self) -> RetainedFileObservation:
        expected = self.expected_file
        return RetainedFileObservation(
            relative_path=expected.relative_path,
            file_identity=expected.file_identity,
            volume=self.expected_mount.volume,
            mount_instance_id="mount-instance-001",
            byte_count=expected.byte_count,
            link_count=expected.link_count,
            stream_names=expected.stream_names,
            is_regular_file=True,
            is_reparse_point=False,
        )

    def observe_mount(self, registered_mount_path: str) -> MountedVolumeObservation:
        assert registered_mount_path == MOUNT_PATH
        self.observe_mount_calls += 1
        return self.mount_override or self.default_mount()

    def open_retained_file(
        self,
        registered_mount_path: str,
        relative_path: str,
    ) -> RetainedSealedFileHandle:
        self.open_calls.append((registered_mount_path, relative_path))
        return self.handle

    def observe_retained_mount(
        self,
        handle: RetainedSealedFileHandle,
    ) -> MountedVolumeObservation:
        assert handle is self.handle
        self.observe_retained_mount_calls += 1
        if self.retained_mount_sequence:
            return self.retained_mount_sequence.pop(0)
        return self.retained_mount_override or self.default_mount()

    def observe_components(
        self,
        handle: RetainedSealedFileHandle,
    ) -> tuple[RelativeComponentObservation, ...]:
        assert handle is self.handle
        return self.component_override or self.default_components()

    def observe_file(self, handle: RetainedSealedFileHandle) -> RetainedFileObservation:
        assert handle is self.handle
        if self.file_sequence:
            return self.file_sequence.pop(0)
        return self.file_override or self.default_file()


def _active_state(attestation: ActivationAttestation) -> GenerationStateRecord:
    return GenerationStateRecord(
        generation_id=attestation.binding.generation.generation_id,
        observed_at=ACTIVATED_AT,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.NONE,
        artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
        eligibility=Eligibility.ACTIVE_VERIFIED,
        activation_id=attestation.activation_id,
        activation_attestation_sha256=contract_sha256(attestation),
    )


def _catalog_digest(
    attestations: tuple[ActivationAttestation, ...],
    state: GenerationStateRecord,
) -> str:
    digest = hashlib.sha256()
    for attestation in attestations:
        payload = canonical_contract_bytes(attestation)
        digest.update(len(payload).to_bytes(8, "big"))
        digest.update(payload)
    state_payload = canonical_contract_bytes(state)
    digest.update(len(state_payload).to_bytes(8, "big"))
    digest.update(state_payload)
    return digest.hexdigest().upper()


@dataclass(slots=True)
class _FakeRetainedCatalog:
    attestation: ActivationAttestation
    state: GenerationStateRecord
    content_override: str | None = None
    security_binding_override: ObservedCatalogSecurityBinding | None = None
    security_sha256: str | None = None
    catalog_instance_id: str = "catalog-instance-001"
    closed: bool = False
    _last_security_binding: ObservedCatalogSecurityBinding | None = None

    def expected_security_binding(self) -> ObservedCatalogSecurityBinding:
        authority = self.attestation.binding.authority
        effective_access = tuple(
            sorted(
                (
                    CatalogPrincipalEffectiveAccess(
                        principal=authority.builder_principal,
                        capabilities=(CatalogAccessCapability.READ,),
                    ),
                    CatalogPrincipalEffectiveAccess(
                        principal=authority.sealer_principal,
                        capabilities=(CatalogAccessCapability.READ,),
                    ),
                    CatalogPrincipalEffectiveAccess(
                        principal=authority.custodian_principal,
                        capabilities=tuple(CatalogAccessCapability),
                    ),
                    CatalogPrincipalEffectiveAccess(
                        principal=authority.reader_principal,
                        capabilities=(CatalogAccessCapability.READ,),
                    ),
                ),
                key=lambda access: access.principal,
            )
        )
        return ObservedCatalogSecurityBinding(
            catalog_owner_principal=authority.catalog_owner_principal,
            catalog_dacl_sha256=authority.catalog_dacl_sha256,
            catalog_directory_identity=WindowsFileIdentity(
                volume_serial="CATALOG-VOLUME-001",
                file_id="CATALOG-DIRECTORY-001",
            ),
            catalog_root_identity=WindowsFileIdentity(
                volume_serial="CATALOG-VOLUME-001",
                file_id="CATALOG-ROOT-001",
            ),
            dacl_protected=True,
            inherited_ace_count=0,
            unresolved_ace_count=0,
            effective_access=effective_access,
            all_dacl_mutation_capable_principals=(authority.custodian_principal,),
            all_dacl_security_control_capable_principals=(authority.custodian_principal,),
        )

    def read_attestations(self) -> tuple[ActivationAttestation, ...]:
        return (self.attestation,)

    def read_state(self) -> GenerationStateRecord:
        return self.state

    def content_sha256(self) -> str:
        return self.content_override or _catalog_digest((self.attestation,), self.state)

    def read_security_binding(self) -> ObservedCatalogSecurityBinding:
        binding = self.security_binding_override or self.expected_security_binding()
        self._last_security_binding = binding
        return binding

    def security_binding_sha256(self) -> str:
        binding = self._last_security_binding or self.expected_security_binding()
        return self.security_sha256 or contract_sha256(binding)

    def instance_id(self) -> str:
        return self.catalog_instance_id

    def close(self) -> None:
        self.closed = True


@dataclass(slots=True)
class _FakeProtectedCatalog:
    retained: _FakeRetainedCatalog

    def open_retained(self) -> _FakeRetainedCatalog:
        return self.retained


def _replace_effective_access(
    binding: ObservedCatalogSecurityBinding,
    principal: str,
    capabilities: tuple[CatalogAccessCapability, ...],
) -> ObservedCatalogSecurityBinding:
    return binding.model_copy(
        update={
            "effective_access": tuple(
                access.model_copy(update={"capabilities": capabilities})
                if access.principal == principal
                else access
                for access in binding.effective_access
            )
        }
    )


def _resolver(
    inspector: _FakeInspector,
    catalog: _FakeRetainedCatalog | None = None,
) -> SealedVolumeResolver:
    retained = catalog or _FakeRetainedCatalog(
        inspector.attestation,
        _active_state(inspector.attestation),
    )
    return SealedVolumeResolver(
        project_root=PROJECT_ROOT,
        registered_mount_path=Path(MOUNT_PATH),
        inspector=inspector,
        catalog=_FakeProtectedCatalog(retained),
    )


def _open_verified(
    resolver: SealedVolumeResolver,
    attestation: ActivationAttestation,
    relative_path: str,
) -> VerifiedSealedFile:
    del attestation
    return resolver.open_verified(relative_path)


def _handle_is_closed(inspector: _FakeInspector) -> bool:
    """Read mutable fake state without retaining a mypy attribute narrowing."""
    return inspector.handle.closed


def test_success_is_handle_bound_and_never_returns_a_naked_path() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)

    verified = _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert not hasattr(verified, "path")
    assert verified.relative_path == FILE_PATH
    assert verified.activation_id == attestation.activation_id
    assert verified.read_bytes() == PAYLOAD
    assert not _handle_is_closed(inspector)
    verified.close()
    verified.close()
    assert verified.released is True
    assert _handle_is_closed(inspector)
    assert inspector.handle.close_calls == 1
    assert inspector.observe_mount_calls == 1
    assert inspector.observe_retained_mount_calls == 6
    with pytest.raises(SealedVolumeResolutionError, match="already released"):
        verified.read_bytes()


def test_unrevalidated_or_unbound_catalog_cannot_enter_resolver() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    post_l = GenerationStateRecord(
        generation_id=attestation.binding.generation.generation_id,
        observed_at=ACTIVATED_AT,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.POST_L_REVALIDATION_REQUIRED,
        artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
        eligibility=Eligibility.REVALIDATION_REQUIRED,
        activation_id=attestation.activation_id,
        activation_attestation_sha256=contract_sha256(attestation),
    )
    unrevalidated = _FakeRetainedCatalog(attestation, post_l)
    with pytest.raises(SealedVolumeResolutionError, match="ACTIVE_VERIFIED"):
        _resolver(inspector, unrevalidated).open_verified(FILE_PATH)
    assert unrevalidated.closed is True
    assert inspector.open_calls == []

    forged_digest = _FakeRetainedCatalog(
        attestation,
        _active_state(attestation),
        content_override="E" * 64,
    )
    with pytest.raises(SealedVolumeResolutionError, match="content digest"):
        _resolver(inspector, forged_digest).open_verified(FILE_PATH)
    assert forged_digest.closed is True
    assert inspector.open_calls == []


@pytest.mark.parametrize(
    "role_separation",
    ["SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION", "NOT_PROVEN"],
)
def test_active_verified_resolution_requires_distinct_authenticated_authority(
    role_separation: _RoleSeparation,
) -> None:
    attestation = _attestation(role_separation=role_separation)
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))

    with pytest.raises(SealedVolumeResolutionError, match="DISTINCT_AUTHENTICATED"):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


@pytest.mark.parametrize(
    ("security_change", "message"),
    [
        ({"catalog_owner_principal": "SYNTHETIC-OTHER-SID"}, "owner or DACL"),
        ({"catalog_dacl_sha256": "E" * 64}, "owner or DACL"),
    ],
)
def test_catalog_security_must_match_activation_head_authority(
    security_change: dict[str, object],
    message: str,
) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    catalog.security_binding_override = catalog.expected_security_binding().model_copy(
        update=security_change
    )

    with pytest.raises(SealedVolumeResolutionError, match=message):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_catalog_security_digest_must_reconcile_with_typed_observation() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(
        attestation,
        _active_state(attestation),
        security_sha256="E" * 64,
    )

    with pytest.raises(SealedVolumeResolutionError, match="security-binding digest"):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_production_catalog_acl_policy_allows_verified_read() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))

    verified = _open_verified(_resolver(inspector, catalog), attestation, FILE_PATH)

    assert verified.read_bytes() == PAYLOAD
    verified.close()


def test_production_catalog_owner_must_be_custodian() -> None:
    attestation = _attestation(catalog_owner_principal="SYNTHETIC-BUILDER-SID")
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))

    with pytest.raises(SealedVolumeResolutionError, match=r"owner must be.*Custodian"):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


@pytest.mark.parametrize(
    ("security_change", "message"),
    [
        ({"dacl_protected": False}, "not protected"),
        ({"inherited_ace_count": 1}, "inherited ACEs"),
        ({"unresolved_ace_count": 1}, "unresolved ACEs"),
    ],
)
def test_catalog_rejects_unprotected_inherited_or_unresolved_acl(
    security_change: dict[str, object],
    message: str,
) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    catalog.security_binding_override = catalog.expected_security_binding().model_copy(
        update=security_change
    )

    with pytest.raises(SealedVolumeResolutionError, match=message):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_catalog_rejects_reader_write_access() -> None:
    attestation = _attestation()
    authority = attestation.binding.authority
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    changed = _replace_effective_access(
        catalog.expected_security_binding(),
        authority.reader_principal,
        (CatalogAccessCapability.READ, CatalogAccessCapability.WRITE),
    )
    catalog.security_binding_override = changed.model_copy(
        update={
            "all_dacl_mutation_capable_principals": tuple(
                sorted((authority.custodian_principal, authority.reader_principal))
            )
        }
    )

    with pytest.raises(SealedVolumeResolutionError, match="Reader has forbidden mutation"):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_catalog_rejects_broad_everyone_write_grant() -> None:
    attestation = _attestation()
    authority = attestation.binding.authority
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    catalog.security_binding_override = catalog.expected_security_binding().model_copy(
        update={
            "all_dacl_mutation_capable_principals": tuple(
                sorted(("S-1-1-0", authority.custodian_principal))
            )
        }
    )

    with pytest.raises(
        SealedVolumeResolutionError,
        match=r"mutation-capable.*Custodian-only",
    ):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_catalog_rejects_sealer_security_control() -> None:
    attestation = _attestation()
    authority = attestation.binding.authority
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    changed = _replace_effective_access(
        catalog.expected_security_binding(),
        authority.sealer_principal,
        (CatalogAccessCapability.READ, CatalogAccessCapability.CHANGE_DACL),
    )
    catalog.security_binding_override = changed.model_copy(
        update={
            "all_dacl_security_control_capable_principals": tuple(
                sorted((authority.custodian_principal, authority.sealer_principal))
            )
        }
    )

    with pytest.raises(SealedVolumeResolutionError, match="Sealer has forbidden"):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


@pytest.mark.parametrize("missing_kind", ["principal", "reader_read"])
def test_catalog_rejects_missing_role_access(missing_kind: str) -> None:
    attestation = _attestation()
    authority = attestation.binding.authority
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    expected = catalog.expected_security_binding()
    if missing_kind == "principal":
        catalog.security_binding_override = expected.model_copy(
            update={
                "effective_access": tuple(
                    access
                    for access in expected.effective_access
                    if access.principal != authority.builder_principal
                )
            }
        )
        message = "all four authority principals"
    else:
        catalog.security_binding_override = _replace_effective_access(
            expected,
            authority.reader_principal,
            (),
        )
        message = "Reader lacks required read"

    with pytest.raises(SealedVolumeResolutionError, match=message):
        _resolver(inspector, catalog).open_verified(FILE_PATH)

    assert catalog.closed is True
    assert inspector.open_calls == []


def test_catalog_acl_evaluation_remains_digest_bound_while_retained() -> None:
    attestation = _attestation()
    authority = attestation.binding.authority
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    verified = _open_verified(_resolver(inspector, catalog), attestation, FILE_PATH)
    catalog.security_binding_override = _replace_effective_access(
        catalog.expected_security_binding(),
        authority.builder_principal,
        (),
    )

    with pytest.raises(SealedVolumeResolutionError, match="changed while evidence was retained"):
        verified.read_bytes()

    catalog.security_binding_override = None
    verified.close()


def test_catalog_directory_and_root_identity_remain_stable_while_retained() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    catalog = _FakeRetainedCatalog(attestation, _active_state(attestation))
    verified = _open_verified(_resolver(inspector, catalog), attestation, FILE_PATH)
    catalog.security_binding_override = catalog.expected_security_binding().model_copy(
        update={
            "catalog_directory_identity": WindowsFileIdentity(
                volume_serial="CATALOG-VOLUME-001",
                file_id="CATALOG-DIRECTORY-REPLACED",
            )
        }
    )

    with pytest.raises(SealedVolumeResolutionError, match="changed while evidence was retained"):
        verified.read_bytes()

    catalog.security_binding_override = None
    verified.close()


@pytest.mark.parametrize("changed_axis", ["instance", "content"])
def test_catalog_instance_and_content_remain_stable_while_retained(
    changed_axis: str,
) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    original_state = _active_state(attestation)
    catalog = _FakeRetainedCatalog(attestation, original_state)
    verified = _open_verified(_resolver(inspector, catalog), attestation, FILE_PATH)
    if changed_axis == "instance":
        catalog.catalog_instance_id = "catalog-instance-replaced"
    else:
        catalog.state = GenerationStateRecord.model_validate(
            {
                **original_state.model_dump(mode="python"),
                "observed_at": ACTIVATED_AT + timedelta(seconds=1),
            }
        )

    with pytest.raises(SealedVolumeResolutionError, match="changed while evidence was retained"):
        verified.read_bytes()

    catalog.catalog_instance_id = "catalog-instance-001"
    catalog.state = original_state
    verified.close()


@pytest.mark.parametrize(
    "relative_path",
    [
        "../synthetic.bin",
        r"payloads\synthetic.bin",
        "/payloads/synthetic.bin",
        "payloads//synthetic.bin",
        "payloads/./synthetic.bin",
        "payloads/synthetic.bin:secret",
        "payloads/CON.txt",
        "payloads/trailing. ",
        "payloads/*.bin",
    ],
)
def test_unsafe_relative_paths_fail_before_host_open(relative_path: str) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)

    with pytest.raises(SealedVolumeResolutionError):
        _open_verified(_resolver(inspector), attestation, relative_path)

    assert inspector.open_calls == []


def test_unbound_inventory_path_fails_before_host_open() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)

    with pytest.raises(SealedVolumeResolutionError, match="attestation-bound"):
        _open_verified(_resolver(inspector), attestation, "payloads/not-present.bin")

    assert inspector.open_calls == []


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"access_paths": tuple(sorted((MOUNT_PATH, OTHER_MOUNT_PATH, VOLUME_GUID)))},
            "access path",
        ),
        ({"read_only": False}, "writable"),
        ({"virtual_disk_read_only": False}, "writable"),
        ({"no_drive_letter": False}, "No-drive-letter"),
        ({"drive_letters": ("X:\\",)}, "drive letter"),
        ({"is_volume_mount": False}, "not the verified volume mount"),
        (
            {"path_reparse_points": (str(PROJECT_ROOT / "data"), MOUNT_PATH)},
            "reparse exists outside",
        ),
        ({"registered_mount_path": OTHER_MOUNT_PATH}, "not the registered mount"),
    ],
)
def test_runtime_mount_safety_conditions_fail_closed(
    changes: dict[str, object],
    message: str,
) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    inspector.mount_override = replace(
        inspector.default_mount(),
        **changes,  # type: ignore[arg-type]
    )

    with pytest.raises(SealedVolumeResolutionError, match=message):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert inspector.open_calls == []


def test_storage_identity_drift_fails_before_host_open() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    drifted_volume = inspector.expected_mount.volume.model_copy(
        update={"filesystem_serial": "FFFF-FFFF"}
    )
    inspector.mount_override = replace(inspector.default_mount(), volume=drifted_volume)

    with pytest.raises(SealedVolumeResolutionError, match="storage identity drifted"):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert inspector.open_calls == []


def test_mount_swap_after_open_releases_retained_chain() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    inspector.retained_mount_sequence = [
        inspector.default_mount(instance="mount-instance-swapped"),
    ]

    with pytest.raises(SealedVolumeResolutionError, match="changed identity"):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert _handle_is_closed(inspector)


def test_nested_reparse_releases_retained_chain() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    components = inspector.default_components()
    inspector.component_override = (
        replace(components[0], is_reparse_point=True),
        components[1],
    )

    with pytest.raises(SealedVolumeResolutionError, match="Nested reparse"):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert _handle_is_closed(inspector)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"link_count": 2}, "exactly one link"),
        ({"byte_count": len(PAYLOAD) + 1}, "size does not match"),
        ({"stream_names": ("secret",)}, "stream inventory"),
        ({"is_regular_file": False}, "not a non-reparse regular file"),
        ({"is_reparse_point": True}, "not a non-reparse regular file"),
        (
            {"file_identity": WindowsFileIdentity(volume_serial="0A0B-0C0D", file_id="OTHER")},
            "identity does not match",
        ),
    ],
)
def test_retained_file_metadata_must_match_exactly(
    changes: dict[str, object],
    message: str,
) -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    inspector.file_override = replace(
        inspector.default_file(),
        **changes,  # type: ignore[arg-type]
    )

    with pytest.raises(SealedVolumeResolutionError, match=message):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert _handle_is_closed(inspector)


def test_content_hash_mismatch_releases_retained_chain() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(
        attestation,
        handle=_FakeRetainedHandle(b"X" * len(PAYLOAD)),
    )

    with pytest.raises(SealedVolumeResolutionError, match="digest"):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert _handle_is_closed(inspector)


def test_file_identity_change_during_hash_releases_retained_chain() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    expected = inspector.default_file()
    drifted = replace(
        expected,
        file_identity=WindowsFileIdentity(
            volume_serial="0A0B-0C0D",
            file_id="REPLACED",
        ),
    )
    inspector.file_sequence = [expected, drifted]

    with pytest.raises(SealedVolumeResolutionError, match="identity does not match"):
        _open_verified(_resolver(inspector), attestation, FILE_PATH)

    assert _handle_is_closed(inspector)


def test_mount_swap_during_read_fails_without_implicitly_releasing() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    stable = inspector.default_mount()
    swapped = inspector.default_mount(instance="mount-instance-swapped")
    inspector.retained_mount_sequence = [stable, stable, stable, swapped]
    verified = _open_verified(_resolver(inspector), attestation, FILE_PATH)

    with pytest.raises(SealedVolumeResolutionError, match="changed identity"):
        verified.read_bytes()

    assert not _handle_is_closed(inspector)
    assert inspector.observe_mount_calls == 1
    verified.close()
    assert _handle_is_closed(inspector)


def test_pre_release_revalidation_detects_mount_swap_and_still_closes() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    stable = inspector.default_mount()
    swapped = inspector.default_mount(instance="mount-instance-swapped")
    inspector.retained_mount_sequence = [stable, stable, stable, swapped]
    verified = _open_verified(_resolver(inspector), attestation, FILE_PATH)

    with pytest.raises(SealedVolumeResolutionError, match="changed identity"):
        verified.close()

    assert verified.released is True
    assert _handle_is_closed(inspector)


def test_pre_release_revalidation_detects_content_change_and_still_closes() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    verified = _open_verified(_resolver(inspector), attestation, FILE_PATH)
    inspector.handle.payload = b"Y" * len(PAYLOAD)

    with pytest.raises(SealedVolumeResolutionError, match="digest"):
        verified.close()

    assert verified.released is True
    assert _handle_is_closed(inspector)


def test_release_failure_is_normalized_and_retryable() -> None:
    attestation = _attestation()
    inspector = _FakeInspector(attestation)
    verified = _open_verified(_resolver(inspector), attestation, FILE_PATH)
    inspector.handle.close_error = OSError("synthetic close denial")

    with pytest.raises(SealedHandleReleaseError, match="could not be released"):
        verified.close()

    assert verified.released is False
    inspector.handle.close_error = None
    verified.close()
    assert verified.released is True
