"""Strict synthetic-only contracts for ADR 0010 sealed evidence generations."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from datetime import datetime, timedelta
from enum import StrEnum
from pathlib import PurePosixPath, PureWindowsPath
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from pydantic_core import PydanticSerializationError

_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-F0-9]{64}$")
_IDENTIFIER_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:{}-]*$")
_ACTIVATION_ID_PATTERN: Final[re.Pattern[str]] = re.compile(r"^activation-[A-F0-9]{64}$")
_MODEL_CONFIG: Final[ConfigDict] = ConfigDict(
    extra="forbid",
    frozen=True,
    revalidate_instances="always",
    strict=True,
)


class GenerationLifecycle(StrEnum):
    """Lifecycle axis for one sealed generation."""

    ABSENT = "ABSENT"
    BUILDING = "BUILDING"
    QUIESCED = "QUIESCED"
    SEALED_UNPUBLISHED = "SEALED_UNPUBLISHED"
    VERIFIED_READ_ONLY = "VERIFIED_READ_ONLY"
    PUBLISHING = "PUBLISHING"
    ACTIVE = "ACTIVE"
    QUARANTINED = "QUARANTINED"


class CrashState(StrEnum):
    """Crash/recovery axis for one sealed generation."""

    NONE = "NONE"
    PRE_L_ABORT = "PRE_L_ABORT"
    LINEARIZATION_UNKNOWN = "LINEARIZATION_UNKNOWN"
    POST_L_REVALIDATION_REQUIRED = "POST_L_REVALIDATION_REQUIRED"
    RECOVERED_ACTIVE = "RECOVERED_ACTIVE"
    RECOVERY_CONFLICT = "RECOVERY_CONFLICT"


class RuntimeResidue(StrEnum):
    """Canonical runtime-residue flags; ``NONE`` is exclusive."""

    NONE = "NONE"
    ATTACHED_IMAGE = "ATTACHED_IMAGE"
    MOUNT_PATH = "MOUNT_PATH"
    LIVE_CHILD = "LIVE_CHILD"
    IDENTITY_UNVERIFIED = "IDENTITY_UNVERIFIED"


class ArtifactRetention(StrEnum):
    """Passive artifact-retention axis."""

    REMOVED = "REMOVED"
    PASSIVE_PRESERVED = "PASSIVE_PRESERVED"
    QUARANTINED = "QUARANTINED"


class Eligibility(StrEnum):
    """Evidence-eligibility axis."""

    INELIGIBLE = "INELIGIBLE"
    REVALIDATION_REQUIRED = "REVALIDATION_REQUIRED"
    ACTIVE_VERIFIED = "ACTIVE_VERIFIED"
    DATA_INSUFFICIENT = "DATA_INSUFFICIENT"


class AuthorityRole(StrEnum):
    """Distinct authorities required by the ADR 0010 design."""

    BUILDER = "BUILDER"
    SEALER = "SEALER"
    CUSTODIAN = "CUSTODIAN"
    READER = "READER"


class CatalogAccessCapability(StrEnum):
    """Exhaustive normalized capabilities used by the stable ACL evaluator.

    ``CREATE`` covers child creation, ``WRITE`` covers content, append, attribute,
    extended-attribute, and metadata mutation, ``DELETE`` covers object and child
    deletion, and the two security-control values cover native DACL/owner writes.
    The versioned evaluator must map every native granted access bit into this
    vocabulary before the observation can be used for production resolution.
    """

    READ = "READ"
    CREATE = "CREATE"
    WRITE = "WRITE"
    DELETE = "DELETE"
    CHANGE_DACL = "CHANGE_DACL"
    CHANGE_OWNER = "CHANGE_OWNER"


_CATALOG_ACCESS_ORDER: Final[dict[CatalogAccessCapability, int]] = {
    capability: index for index, capability in enumerate(CatalogAccessCapability)
}


def _require_identifier(value: str, *, label: str) -> str:
    if len(value) > 255 or _IDENTIFIER_PATTERN.fullmatch(value) is None:
        raise ValueError(f"{label} is invalid")
    return value


def _require_sha256(value: str) -> str:
    if _SHA256_PATTERN.fullmatch(value) is None:
        raise ValueError("SHA-256 identity must contain 64 uppercase hexadecimal characters")
    return value


def _require_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("sealed-evidence timestamps must be timezone-aware")
    if value.utcoffset() != timedelta(0):
        raise ValueError("sealed-evidence timestamps must use UTC")
    return value


def _require_relative_path(value: str) -> str:
    path = PurePosixPath(value)
    if (
        not value
        or "\\" in value
        or path.is_absolute()
        or str(path) != value
        or any(part in {"", ".", ".."} for part in path.parts)
        or any(":" in part for part in path.parts)
    ):
        raise ValueError("sealed-evidence relative path is not canonical")
    return value


def _require_windows_path(value: str) -> str:
    path = PureWindowsPath(value)
    is_volume_guid_path = value.startswith("\\\\?\\Volume{") and value.endswith("}\\")
    is_unapproved_unc_path = value.startswith("\\\\") and not is_volume_guid_path
    if (
        not value
        or not path.is_absolute()
        or any(part == ".." for part in path.parts)
        or "*" in value
        or "\x00" in value
        or ("?" in value and not is_volume_guid_path)
        or is_unapproved_unc_path
    ):
        raise ValueError("mounted-volume path is not an absolute unambiguous Windows path")
    return value


def _canonical_bytes_unchecked(contract: BaseModel) -> bytes:
    payload = contract.model_dump(mode="json", by_alias=True, warnings="error")
    return json.dumps(
        payload,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _contract_sha256_unchecked(contract: BaseModel) -> str:
    return hashlib.sha256(_canonical_bytes_unchecked(contract)).hexdigest().upper()


def canonical_residue(values: Iterable[RuntimeResidue]) -> tuple[RuntimeResidue, ...]:
    """Return the one canonical tuple for a set of runtime-residue flags."""

    frozen = tuple(values)
    if any(not isinstance(value, RuntimeResidue) for value in frozen):
        raise TypeError("runtime residue must contain only RuntimeResidue values")
    unique = set(frozen)
    if not unique or unique == {RuntimeResidue.NONE}:
        return (RuntimeResidue.NONE,)
    if RuntimeResidue.NONE in unique:
        raise ValueError("NONE cannot be combined with live runtime residue")
    order = {
        RuntimeResidue.ATTACHED_IMAGE: 0,
        RuntimeResidue.MOUNT_PATH: 1,
        RuntimeResidue.LIVE_CHILD: 2,
        RuntimeResidue.IDENTITY_UNVERIFIED: 3,
    }
    return tuple(sorted(unique, key=order.__getitem__))


class AuthorityBinding(BaseModel):
    """Authenticated principals and protected activation-catalog security."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.authority_binding.v1"] = "mrie.authority_binding.v1"
    builder_principal: str
    sealer_principal: str
    custodian_principal: str
    reader_principal: str
    catalog_owner_principal: str
    catalog_dacl_sha256: str
    role_separation: Literal[
        "DISTINCT_AUTHENTICATED",
        "SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION",
        "NOT_PROVEN",
    ]

    @field_validator(
        "builder_principal",
        "sealer_principal",
        "custodian_principal",
        "reader_principal",
        "catalog_owner_principal",
    )
    @classmethod
    def validate_principal(cls, value: str) -> str:
        return _require_identifier(value, label="authenticated principal identity")

    _validate_catalog_dacl_sha256 = field_validator("catalog_dacl_sha256")(_require_sha256)

    @model_validator(mode="after")
    def validate_role_separation(self) -> AuthorityBinding:
        principals = (
            self.builder_principal,
            self.sealer_principal,
            self.custodian_principal,
            self.reader_principal,
        )
        unique_principals = set(principals)
        if self.role_separation == "DISTINCT_AUTHENTICATED" and len(unique_principals) != 4:
            raise ValueError("DISTINCT_AUTHENTICATED requires four unique authenticated principals")
        if (
            self.role_separation == "SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION"
            and len(unique_principals) != 1
        ):
            raise ValueError(
                "synthetic same-account role emulation requires one authenticated principal"
            )
        return self


class WindowsFileIdentity(BaseModel):
    """Stable Windows file identity: volume serial plus file identifier."""

    model_config = _MODEL_CONFIG

    volume_serial: str
    file_id: str

    @field_validator("volume_serial", "file_id")
    @classmethod
    def validate_identity_part(cls, value: str) -> str:
        return _require_identifier(value, label="Windows file identity")


class CatalogPrincipalEffectiveAccess(BaseModel):
    """Exact normalized effective access for one authenticated principal."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.catalog_principal_effective_access.v1"] = (
        "mrie.catalog_principal_effective_access.v1"
    )
    principal: str
    capabilities: tuple[CatalogAccessCapability, ...]

    @field_validator("principal")
    @classmethod
    def validate_principal(cls, value: str) -> str:
        return _require_identifier(value, label="catalog access principal identity")

    @field_validator("capabilities")
    @classmethod
    def validate_capabilities(
        cls,
        value: tuple[CatalogAccessCapability, ...],
    ) -> tuple[CatalogAccessCapability, ...]:
        canonical = tuple(sorted(set(value), key=_CATALOG_ACCESS_ORDER.__getitem__))
        if value != canonical:
            raise ValueError("catalog effective capabilities must be unique and canonical")
        return value


class ObservedCatalogSecurityBinding(BaseModel):
    """Retained native identity plus normalized whole-DACL security evaluation.

    The two ``all_dacl_*`` tuples enumerate every resolved capable DACL trustee,
    including groups and broad principals, rather than only the four MRIE roles.
    Any trustee that cannot be resolved contributes to ``unresolved_ace_count``.
    """

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.observed_catalog_security_binding.v2"] = (
        "mrie.observed_catalog_security_binding.v2"
    )
    catalog_owner_principal: str
    catalog_dacl_sha256: str
    catalog_directory_identity: WindowsFileIdentity
    catalog_root_identity: WindowsFileIdentity
    dacl_protected: bool
    inherited_ace_count: int = Field(ge=0)
    unresolved_ace_count: int = Field(ge=0)
    effective_access: tuple[CatalogPrincipalEffectiveAccess, ...]
    all_dacl_mutation_capable_principals: tuple[str, ...]
    all_dacl_security_control_capable_principals: tuple[str, ...]
    access_evaluation_method: Literal["WINDOWS_AUTHZ_ACCESS_CHECK"] = "WINDOWS_AUTHZ_ACCESS_CHECK"
    access_evaluation_version: Literal["mrie.windows_authz_access_check.v1"] = (
        "mrie.windows_authz_access_check.v1"
    )

    @field_validator("catalog_owner_principal")
    @classmethod
    def validate_catalog_owner(cls, value: str) -> str:
        return _require_identifier(value, label="catalog owner principal identity")

    _validate_catalog_dacl_sha256 = field_validator("catalog_dacl_sha256")(_require_sha256)

    @field_validator(
        "all_dacl_mutation_capable_principals",
        "all_dacl_security_control_capable_principals",
    )
    @classmethod
    def validate_complete_principal_set(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if value != tuple(sorted(set(value))):
            raise ValueError("whole-DACL capable principal sets must be unique and sorted")
        for principal in value:
            _require_identifier(principal, label="whole-DACL capable principal identity")
        return value

    @model_validator(mode="after")
    def validate_catalog_identity_graph(self) -> ObservedCatalogSecurityBinding:
        if (
            self.catalog_directory_identity.volume_serial
            != self.catalog_root_identity.volume_serial
        ):
            raise ValueError("catalog directory and root must share one filesystem identity")
        effective_principals = tuple(access.principal for access in self.effective_access)
        if effective_principals != tuple(sorted(set(effective_principals))):
            raise ValueError("catalog effective-access principals must be unique and sorted")
        return self


class SealedImageIdentity(BaseModel):
    """Content and filesystem identity of one fixed outer VHDX."""

    model_config = _MODEL_CONFIG

    relative_path: str
    file_identity: WindowsFileIdentity
    byte_count: int = Field(gt=0)
    sha256: str
    host_link_count: int = Field(ge=1)
    image_format: Literal["VHDX"] = "VHDX"
    allocation_type: Literal["FIXED"] = "FIXED"

    _validate_relative_path = field_validator("relative_path")(_require_relative_path)
    _validate_sha256 = field_validator("sha256")(_require_sha256)

    @model_validator(mode="after")
    def validate_content_address(self) -> SealedImageIdentity:
        expected_name = f"{self.sha256}.vhdx"
        if PurePosixPath(self.relative_path).name != expected_name:
            raise ValueError("sealed image filename must be its uppercase SHA-256 content address")
        return self


class VirtualDiskIdentity(BaseModel):
    """Verified attached virtual-disk identity and its storage dependencies."""

    model_config = _MODEL_CONFIG

    disk_id: str
    storage_type: Literal["VHDX"] = "VHDX"
    backing_image_file_identity: WindowsFileIdentity
    backing_image_sha256: str
    dependency_ids: tuple[str, ...]
    read_only: Literal[True] = True
    provider_subtype: Literal[2] = 2
    backing_store_read_only: Literal[True] = True
    has_parent: Literal[False] = False
    is_vhd_set: Literal[False] = False
    persistent_attachment: Literal[False] = False

    _validate_sha256 = field_validator("backing_image_sha256")(_require_sha256)

    @field_validator("disk_id")
    @classmethod
    def validate_disk_id(cls, value: str) -> str:
        return _require_identifier(value, label="virtual disk identity")

    @field_validator("dependency_ids")
    @classmethod
    def validate_dependency_ids(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if not value or tuple(sorted(set(value))) != value:
            raise ValueError("storage dependency identities must be nonempty, unique, and sorted")
        for item in value:
            _require_identifier(item, label="storage dependency identity")
        return value


class PartitionIdentity(BaseModel):
    """Exact GPT partition identity within a verified virtual disk."""

    model_config = _MODEL_CONFIG

    disk_id: str
    partition_number: int = Field(ge=1)
    partition_guid: str
    gpt_type_guid: str
    offset_bytes: int = Field(ge=0)
    size_bytes: int = Field(gt=0)

    @field_validator("disk_id", "partition_guid", "gpt_type_guid")
    @classmethod
    def validate_partition_id(cls, value: str) -> str:
        return _require_identifier(value, label="partition identity")


class VolumeIdentity(BaseModel):
    """Exact NTFS volume identity bound to a GPT partition."""

    model_config = _MODEL_CONFIG

    partition_guid: str
    volume_guid: str
    filesystem_serial: str
    filesystem_type: Literal["NTFS"] = "NTFS"
    label: str = Field(min_length=1, max_length=32)

    @field_validator("partition_guid", "filesystem_serial")
    @classmethod
    def validate_volume_id(cls, value: str) -> str:
        return _require_identifier(value, label="volume identity")

    @field_validator("volume_guid")
    @classmethod
    def validate_volume_guid(cls, value: str) -> str:
        if len(value) > 255 or not value.startswith("\\\\?\\Volume{") or not value.endswith("}\\"):
            raise ValueError("volume GUID path is invalid")
        return value


class MountedVolumeBinding(BaseModel):
    """Read-only, no-drive-letter mount binding for one sealed image."""

    model_config = _MODEL_CONFIG

    image: SealedImageIdentity
    virtual_disk: VirtualDiskIdentity
    partition: PartitionIdentity
    volume: VolumeIdentity
    registered_mount_path: str
    access_paths: tuple[str, ...]
    read_only: Literal[True] = True
    no_drive_letter: Literal[True] = True
    verified_at: datetime

    _validate_mount_path = field_validator("registered_mount_path")(_require_windows_path)
    _validate_verified_at = field_validator("verified_at")(_require_utc)

    @field_validator("access_paths")
    @classmethod
    def validate_access_paths(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if not value or tuple(sorted(set(value))) != value:
            raise ValueError("volume access paths must be nonempty, unique, and sorted")
        for item in value:
            _require_windows_path(item)
        return value

    @model_validator(mode="after")
    def validate_storage_chain(self) -> MountedVolumeBinding:
        expected_access_paths = tuple(sorted((self.registered_mount_path, self.volume.volume_guid)))
        if self.access_paths != expected_access_paths:
            raise ValueError(
                "volume access paths must be exactly the registered mount and volume GUID"
            )
        if self.virtual_disk.backing_image_file_identity != self.image.file_identity:
            raise ValueError("virtual disk does not bind the sealed image filesystem identity")
        if self.virtual_disk.backing_image_sha256 != self.image.sha256:
            raise ValueError("virtual disk does not bind the sealed image content identity")
        if self.partition.disk_id != self.virtual_disk.disk_id:
            raise ValueError("partition does not bind the verified virtual disk")
        if self.volume.partition_guid != self.partition.partition_guid:
            raise ValueError("volume does not bind the verified partition")
        return self


class SealedFileEntry(BaseModel):
    """One authoritative inner regular file in the sealed evidence graph."""

    model_config = _MODEL_CONFIG

    relative_path: str
    file_identity: WindowsFileIdentity
    byte_count: int = Field(ge=0)
    sha256: str
    link_count: Literal[1] = 1
    stream_names: tuple[str, ...] = ()

    _validate_relative_path = field_validator("relative_path")(_require_relative_path)
    _validate_sha256 = field_validator("sha256")(_require_sha256)

    @field_validator("stream_names")
    @classmethod
    def validate_stream_names(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if value:
            raise ValueError("authoritative sealed files forbid named data streams")
        return value


class SealedInventory(BaseModel):
    """Complete, canonically ordered inner evidence-file inventory."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.sealed_inventory.v1"] = "mrie.sealed_inventory.v1"
    root_label: Literal["evidence"] = "evidence"
    entries: tuple[SealedFileEntry, ...]

    @model_validator(mode="after")
    def validate_inventory(self) -> SealedInventory:
        if not self.entries:
            raise ValueError("sealed inventory must contain at least one regular file")
        paths = tuple(entry.relative_path for entry in self.entries)
        if paths != tuple(sorted(paths)) or len(paths) != len(set(paths)):
            raise ValueError("sealed inventory paths must be unique and sorted")
        identities = tuple(
            (entry.file_identity.volume_serial, entry.file_identity.file_id)
            for entry in self.entries
        )
        if len(identities) != len(set(identities)):
            raise ValueError("sealed inventory cannot contain a repeated inner file identity")
        return self


class GenerationLineage(BaseModel):
    """Append-only generation lineage; corrections always create a successor."""

    model_config = _MODEL_CONFIG

    generation_id: str
    generation_sequence: int = Field(ge=1)
    parent_generation_id: str | None = None
    predecessor_activation_id: str | None = None

    @field_validator("generation_id", "parent_generation_id")
    @classmethod
    def validate_generation_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _require_identifier(value, label="generation identity")

    @field_validator("predecessor_activation_id")
    @classmethod
    def validate_predecessor_activation_id(cls, value: str | None) -> str | None:
        if value is not None and _ACTIVATION_ID_PATTERN.fullmatch(value) is None:
            raise ValueError("predecessor activation identity is invalid")
        return value

    @model_validator(mode="after")
    def validate_lineage(self) -> GenerationLineage:
        roots_absent = self.parent_generation_id is None and self.predecessor_activation_id is None
        if self.generation_sequence == 1 and not roots_absent:
            raise ValueError("first sealed generation cannot name a predecessor")
        if self.generation_sequence > 1 and (
            self.parent_generation_id is None or self.predecessor_activation_id is None
        ):
            raise ValueError("successor sealed generation requires complete predecessor lineage")
        if self.parent_generation_id == self.generation_id:
            raise ValueError("sealed generation cannot be its own parent")
        return self


class SealedGenerationManifest(BaseModel):
    """Complete synthetic sealed-generation graph before activation event L."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.sealed_generation.v1"] = "mrie.sealed_generation.v1"
    evidence_class: Literal["SYNTHETIC_TEST"] = "SYNTHETIC_TEST"
    historical_raw_access: Literal[False] = False
    network_access: Literal[False] = False
    checkpoint_candidate: Literal[False] = False
    generation_id: str
    lineage: GenerationLineage
    authority: AuthorityBinding
    image: SealedImageIdentity
    mounted_volume: MountedVolumeBinding
    inventory: SealedInventory
    inventory_sha256: str
    code_sha256: str
    configuration_sha256: str
    sealed_at: datetime
    sealed_by: AuthorityRole = AuthorityRole.SEALER

    @field_validator("generation_id")
    @classmethod
    def validate_generation_id(cls, value: str) -> str:
        return _require_identifier(value, label="generation identity")

    _validate_inventory_sha256 = field_validator("inventory_sha256")(_require_sha256)
    _validate_code_sha256 = field_validator("code_sha256")(_require_sha256)
    _validate_configuration_sha256 = field_validator("configuration_sha256")(_require_sha256)
    _validate_sealed_at = field_validator("sealed_at")(_require_utc)

    @model_validator(mode="after")
    def validate_generation_graph(self) -> SealedGenerationManifest:
        if self.lineage.generation_id != self.generation_id:
            raise ValueError("generation lineage identity does not match its manifest")
        if self.image != self.mounted_volume.image:
            raise ValueError("generation image identity does not match its mounted binding")
        if self.inventory_sha256 != _contract_sha256_unchecked(self.inventory):
            raise ValueError("generation inventory digest does not match its complete graph")
        filesystem_serial = self.mounted_volume.volume.filesystem_serial
        if any(
            entry.file_identity.volume_serial != filesystem_serial
            for entry in self.inventory.entries
        ):
            raise ValueError("inner file identity does not bind the mounted NTFS filesystem serial")
        if self.sealed_by is not AuthorityRole.SEALER:
            raise ValueError("sealed generation must identify the Sealer authority")
        if self.sealed_at > self.mounted_volume.verified_at:
            raise ValueError("read-only verification cannot precede sealing")
        return self


class ActivationBinding(BaseModel):
    """All identities protected by the create-once activation event L."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.activation_binding.v1"] = "mrie.activation_binding.v1"
    evidence_class: Literal["SYNTHETIC_TEST"] = "SYNTHETIC_TEST"
    historical_raw_access: Literal[False] = False
    network_access: Literal[False] = False
    checkpoint_candidate: Literal[False] = False
    generation: SealedGenerationManifest
    authority: AuthorityBinding
    generation_manifest_sha256: str
    image_sha256: str
    inventory_sha256: str
    storage_binding_sha256: str
    code_sha256: str
    configuration_sha256: str
    read_only_verified_at: datetime
    activated_at: datetime
    activation_sequence: int = Field(ge=1)
    activated_by: AuthorityRole = AuthorityRole.CUSTODIAN

    _validate_generation_manifest_sha256 = field_validator("generation_manifest_sha256")(
        _require_sha256
    )
    _validate_image_sha256 = field_validator("image_sha256")(_require_sha256)
    _validate_inventory_sha256 = field_validator("inventory_sha256")(_require_sha256)
    _validate_storage_binding_sha256 = field_validator("storage_binding_sha256")(_require_sha256)
    _validate_code_sha256 = field_validator("code_sha256")(_require_sha256)
    _validate_configuration_sha256 = field_validator("configuration_sha256")(_require_sha256)
    _validate_read_only_verified_at = field_validator("read_only_verified_at")(_require_utc)
    _validate_activated_at = field_validator("activated_at")(_require_utc)

    @model_validator(mode="after")
    def validate_activation_binding(self) -> ActivationBinding:
        generation = self.generation
        if self.authority != generation.authority:
            raise ValueError("activation authority binding does not match its generation")
        expected = {
            "generation manifest": _contract_sha256_unchecked(generation),
            "image": generation.image.sha256,
            "inventory": generation.inventory_sha256,
            "storage binding": _contract_sha256_unchecked(generation.mounted_volume),
            "code": generation.code_sha256,
            "configuration": generation.configuration_sha256,
        }
        observed = {
            "generation manifest": self.generation_manifest_sha256,
            "image": self.image_sha256,
            "inventory": self.inventory_sha256,
            "storage binding": self.storage_binding_sha256,
            "code": self.code_sha256,
            "configuration": self.configuration_sha256,
        }
        for label, digest in expected.items():
            if observed[label] != digest:
                raise ValueError(f"activation {label} digest does not match its bound object")
        if self.read_only_verified_at != generation.mounted_volume.verified_at:
            raise ValueError("activation does not bind the exact read-only verification event")
        if self.activated_at < self.read_only_verified_at:
            raise ValueError("activation event L precedes read-only verification")
        if self.activation_sequence != generation.lineage.generation_sequence:
            raise ValueError("activation sequence does not match append-only generation lineage")
        if self.activated_by is not AuthorityRole.CUSTODIAN:
            raise ValueError("activation event L must identify the Custodian authority")
        return self


class ActivationAttestation(BaseModel):
    """Create-once synthetic activation attestation; its ID is binding-derived."""

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.activation_attestation.v1"] = "mrie.activation_attestation.v1"
    evidence_class: Literal["SYNTHETIC_TEST"] = "SYNTHETIC_TEST"
    historical_raw_access: Literal[False] = False
    network_access: Literal[False] = False
    checkpoint_candidate: Literal[False] = False
    activation_id: str
    binding: ActivationBinding
    create_once: Literal[True] = True

    @classmethod
    def create(cls, binding: ActivationBinding) -> ActivationAttestation:
        """Create an attestation whose identity is derived from its complete binding."""

        return cls(
            activation_id=f"activation-{_contract_sha256_unchecked(binding)}",
            binding=binding,
        )

    @model_validator(mode="after")
    def validate_activation_identity(self) -> ActivationAttestation:
        expected = f"activation-{_contract_sha256_unchecked(self.binding)}"
        if self.activation_id != expected:
            raise ValueError("activation identity does not match the complete activation binding")
        return self


class GenerationStateRecord(BaseModel):
    """Operator-visible record of all five independent ADR 0010 state axes.

    ``PASSIVE_PRESERVED`` is the sole retention state compatible with
    ``ACTIVE_VERIFIED``: an active sealed image must still exist, while
    quarantine is not eligible evidence.
    """

    model_config = _MODEL_CONFIG

    schema_version: Literal["mrie.sealed_generation_state.v1"] = "mrie.sealed_generation_state.v1"
    evidence_class: Literal["SYNTHETIC_TEST"] = "SYNTHETIC_TEST"
    historical_raw_access: Literal[False] = False
    network_access: Literal[False] = False
    checkpoint_candidate: Literal[False] = False
    generation_id: str
    observed_at: datetime
    lifecycle: GenerationLifecycle
    crash_state: CrashState
    runtime_residue: tuple[RuntimeResidue, ...] = (RuntimeResidue.NONE,)
    artifact_retention: ArtifactRetention
    eligibility: Eligibility
    activation_id: str | None = None
    activation_attestation_sha256: str | None = None
    detail: str | None = Field(default=None, min_length=1, max_length=2_048)

    @field_validator("generation_id")
    @classmethod
    def validate_generation_id(cls, value: str) -> str:
        return _require_identifier(value, label="generation identity")

    _validate_observed_at = field_validator("observed_at")(_require_utc)

    @field_validator("activation_id")
    @classmethod
    def validate_activation_id(cls, value: str | None) -> str | None:
        if value is not None and _ACTIVATION_ID_PATTERN.fullmatch(value) is None:
            raise ValueError("activation identity is invalid")
        return value

    @field_validator("activation_attestation_sha256")
    @classmethod
    def validate_activation_sha256(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _require_sha256(value)

    @model_validator(mode="after")
    def validate_state_axes(self) -> GenerationStateRecord:
        if self.runtime_residue != canonical_residue(self.runtime_residue):
            raise ValueError("runtime residue is not in canonical form")
        has_residue = self.runtime_residue != (RuntimeResidue.NONE,)
        has_activation_id = self.activation_id is not None
        has_activation_digest = self.activation_attestation_sha256 is not None
        if has_activation_id != has_activation_digest:
            raise ValueError("activation identity and attestation digest must be present together")
        if self.lifecycle is GenerationLifecycle.ACTIVE and not has_activation_id:
            raise ValueError("ACTIVE lifecycle requires protected activation L")
        if self.eligibility is Eligibility.ACTIVE_VERIFIED:
            if self.lifecycle is not GenerationLifecycle.ACTIVE:
                raise ValueError("ACTIVE_VERIFIED eligibility requires ACTIVE lifecycle")
            if has_residue:
                raise ValueError("ACTIVE_VERIFIED eligibility forbids live runtime residue")
            if not has_activation_id:
                raise ValueError("ACTIVE_VERIFIED eligibility requires protected activation L")
            if self.artifact_retention is not ArtifactRetention.PASSIVE_PRESERVED:
                raise ValueError("ACTIVE_VERIFIED eligibility requires PASSIVE_PRESERVED retention")
            if self.crash_state not in {CrashState.NONE, CrashState.RECOVERED_ACTIVE}:
                raise ValueError("ACTIVE_VERIFIED eligibility conflicts with crash state")
        if has_residue and self.eligibility is Eligibility.ACTIVE_VERIFIED:
            raise ValueError("live runtime residue must fail closed")
        if self.lifecycle is GenerationLifecycle.ABSENT:
            if self.artifact_retention is not ArtifactRetention.REMOVED:
                raise ValueError("ABSENT lifecycle requires REMOVED artifact retention")
            if has_activation_id:
                raise ValueError("ABSENT lifecycle forbids protected activation evidence")
            if has_residue:
                raise ValueError("ABSENT lifecycle forbids live runtime residue")
        if self.lifecycle is GenerationLifecycle.QUARANTINED and (
            self.artifact_retention is not ArtifactRetention.QUARANTINED
            or self.eligibility is Eligibility.ACTIVE_VERIFIED
        ):
            raise ValueError("QUARANTINED lifecycle must remain quarantined and inactive")
        if self.crash_state is CrashState.RECOVERY_CONFLICT and (
            self.lifecycle is not GenerationLifecycle.QUARANTINED
            or self.artifact_retention is not ArtifactRetention.QUARANTINED
        ):
            raise ValueError("RECOVERY_CONFLICT must be operator-visible quarantine")
        if self.crash_state is CrashState.PRE_L_ABORT and has_activation_id:
            raise ValueError("PRE_L_ABORT cannot claim protected activation L")
        if self.crash_state is CrashState.POST_L_REVALIDATION_REQUIRED and (
            not has_activation_id or self.eligibility is not Eligibility.REVALIDATION_REQUIRED
        ):
            raise ValueError("post-L crash requires activation identity and revalidation")
        if self.crash_state is CrashState.RECOVERED_ACTIVE and (
            self.lifecycle is not GenerationLifecycle.ACTIVE
            or self.eligibility is not Eligibility.ACTIVE_VERIFIED
        ):
            raise ValueError("RECOVERED_ACTIVE requires revalidated active eligibility")
        return self


type ContractModel = (
    AuthorityBinding
    | WindowsFileIdentity
    | CatalogPrincipalEffectiveAccess
    | ObservedCatalogSecurityBinding
    | SealedImageIdentity
    | VirtualDiskIdentity
    | PartitionIdentity
    | VolumeIdentity
    | MountedVolumeBinding
    | SealedFileEntry
    | SealedInventory
    | GenerationLineage
    | SealedGenerationManifest
    | ActivationBinding
    | ActivationAttestation
    | GenerationStateRecord
)

_CONTRACT_TYPES: Final[tuple[type[BaseModel], ...]] = (
    AuthorityBinding,
    WindowsFileIdentity,
    CatalogPrincipalEffectiveAccess,
    ObservedCatalogSecurityBinding,
    SealedImageIdentity,
    VirtualDiskIdentity,
    PartitionIdentity,
    VolumeIdentity,
    MountedVolumeBinding,
    SealedFileEntry,
    SealedInventory,
    GenerationLineage,
    SealedGenerationManifest,
    ActivationBinding,
    ActivationAttestation,
    GenerationStateRecord,
)


def canonical_contract_bytes(contract: ContractModel) -> bytes:
    """Return deterministic UTF-8 JSON after revalidating an approved contract."""

    contract_type = type(contract)
    if contract_type not in _CONTRACT_TYPES:
        raise TypeError("object is not an approved sealed-evidence contract")
    try:
        payload = contract.model_dump(mode="python", warnings="error")
        validated = contract_type.model_validate(payload)
        return _canonical_bytes_unchecked(validated)
    except (PydanticSerializationError, TypeError, ValueError):
        raise ValueError("sealed-evidence contract failed canonical validation") from None


def contract_sha256(contract: ContractModel) -> str:
    """Return the uppercase SHA-256 digest of canonical contract bytes."""

    return hashlib.sha256(canonical_contract_bytes(contract)).hexdigest().upper()
