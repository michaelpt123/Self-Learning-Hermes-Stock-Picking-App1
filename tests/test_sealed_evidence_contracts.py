"""Focused synthetic-only tests for the ADR 0010 sealed-evidence contracts."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

from mrie.sealed_evidence.contracts import (
    ActivationAttestation,
    ActivationBinding,
    ArtifactRetention,
    AuthorityBinding,
    AuthorityRole,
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
    RuntimeResidue,
    SealedFileEntry,
    SealedGenerationManifest,
    SealedImageIdentity,
    SealedInventory,
    VirtualDiskIdentity,
    VolumeIdentity,
    WindowsFileIdentity,
    canonical_contract_bytes,
    canonical_residue,
    contract_sha256,
)

SHA_A = "A" * 64
SHA_B = "B" * 64
SHA_C = "C" * 64
SHA_D = "D" * 64
SEALED_AT = datetime(2026, 9, 1, 12, 0, tzinfo=UTC)
VERIFIED_AT = SEALED_AT + timedelta(minutes=1)
ACTIVATED_AT = VERIFIED_AT + timedelta(minutes=1)
MOUNT_PATH = (
    r"C:\Projects\Market Rotation Intelligence Engine\data\quarantine"
    r"\sealed-storage-synthetic\run-001\mount"
)
VOLUME_PATH = "\\\\?\\Volume{VOL-001}\\"


def _file_identity(
    file_id: str = "FILE-001",
    *,
    volume_serial: str = "0A0B-0C0D",
) -> WindowsFileIdentity:
    return WindowsFileIdentity(volume_serial=volume_serial, file_id=file_id)


def _authority() -> AuthorityBinding:
    principal = "S-1-5-21-1000"
    return AuthorityBinding(
        builder_principal=principal,
        sealer_principal=principal,
        custodian_principal=principal,
        reader_principal=principal,
        catalog_owner_principal=principal,
        catalog_dacl_sha256=SHA_D,
        role_separation="SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION",
    )


def _image() -> SealedImageIdentity:
    return SealedImageIdentity(
        relative_path=f"images/{SHA_A}.vhdx",
        file_identity=_file_identity("IMAGE-001", volume_serial="HOST-VOL-001"),
        byte_count=8_388_608,
        sha256=SHA_A,
        host_link_count=1,
    )


def _mount(image: SealedImageIdentity | None = None) -> MountedVolumeBinding:
    sealed_image = image or _image()
    access_paths = tuple(sorted((MOUNT_PATH, VOLUME_PATH)))
    return MountedVolumeBinding(
        image=sealed_image,
        virtual_disk=VirtualDiskIdentity(
            disk_id="DISK-001",
            backing_image_file_identity=sealed_image.file_identity,
            backing_image_sha256=sealed_image.sha256,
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
            volume_guid=VOLUME_PATH,
            filesystem_serial="0A0B-0C0D",
            label="MRIE_SYNTH",
        ),
        registered_mount_path=MOUNT_PATH,
        access_paths=access_paths,
        verified_at=VERIFIED_AT,
    )


def _inventory() -> SealedInventory:
    return SealedInventory(
        entries=(
            SealedFileEntry(
                relative_path="manifests/generation.json",
                file_identity=_file_identity("FILE-001"),
                byte_count=211,
                sha256=SHA_B,
            ),
            SealedFileEntry(
                relative_path="payloads/synthetic.bin",
                file_identity=_file_identity("FILE-002"),
                byte_count=17,
                sha256=SHA_C,
            ),
        )
    )


def _generation() -> SealedGenerationManifest:
    inventory = _inventory()
    image = _image()
    return SealedGenerationManifest(
        generation_id="generation-001",
        lineage=GenerationLineage(
            generation_id="generation-001",
            generation_sequence=1,
        ),
        authority=_authority(),
        image=image,
        mounted_volume=_mount(image),
        inventory=inventory,
        inventory_sha256=contract_sha256(inventory),
        code_sha256=SHA_C,
        configuration_sha256=SHA_D,
        sealed_at=SEALED_AT,
    )


def _binding() -> ActivationBinding:
    generation = _generation()
    return ActivationBinding(
        generation=generation,
        authority=generation.authority,
        generation_manifest_sha256=contract_sha256(generation),
        image_sha256=generation.image.sha256,
        inventory_sha256=generation.inventory_sha256,
        storage_binding_sha256=contract_sha256(generation.mounted_volume),
        code_sha256=generation.code_sha256,
        configuration_sha256=generation.configuration_sha256,
        read_only_verified_at=generation.mounted_volume.verified_at,
        activated_at=ACTIVATED_AT,
        activation_sequence=1,
    )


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


def test_enums_implement_the_exact_five_axes_and_authority_roles() -> None:
    assert tuple(item.value for item in GenerationLifecycle) == (
        "ABSENT",
        "BUILDING",
        "QUIESCED",
        "SEALED_UNPUBLISHED",
        "VERIFIED_READ_ONLY",
        "PUBLISHING",
        "ACTIVE",
        "QUARANTINED",
    )
    assert tuple(item.value for item in CrashState) == (
        "NONE",
        "PRE_L_ABORT",
        "LINEARIZATION_UNKNOWN",
        "POST_L_REVALIDATION_REQUIRED",
        "RECOVERED_ACTIVE",
        "RECOVERY_CONFLICT",
    )
    assert tuple(item.value for item in RuntimeResidue) == (
        "NONE",
        "ATTACHED_IMAGE",
        "MOUNT_PATH",
        "LIVE_CHILD",
        "IDENTITY_UNVERIFIED",
    )
    assert tuple(item.value for item in ArtifactRetention) == (
        "REMOVED",
        "PASSIVE_PRESERVED",
        "QUARANTINED",
    )
    assert tuple(item.value for item in Eligibility) == (
        "INELIGIBLE",
        "REVALIDATION_REQUIRED",
        "ACTIVE_VERIFIED",
        "DATA_INSUFFICIENT",
    )
    assert tuple(item.value for item in AuthorityRole) == (
        "BUILDER",
        "SEALER",
        "CUSTODIAN",
        "READER",
    )


def test_complete_graph_is_synthetic_only_canonical_and_frozen() -> None:
    binding = _binding()
    attestation = ActivationAttestation.create(binding)
    state = _active_state(attestation)

    assert attestation.activation_id == f"activation-{contract_sha256(binding)}"
    assert attestation.binding.generation.inventory.entries[0].link_count == 1
    assert state.runtime_residue == (RuntimeResidue.NONE,)
    for contract in (binding.generation, binding, attestation, state):
        assert contract.evidence_class == "SYNTHETIC_TEST"
        assert contract.historical_raw_access is False
        assert contract.network_access is False
        assert contract.checkpoint_candidate is False

    canonical = canonical_contract_bytes(attestation)
    assert canonical.endswith(b"}") and not canonical.endswith(b"\n")
    assert contract_sha256(attestation) == hashlib.sha256(canonical).hexdigest().upper()
    assert json.loads(canonical)["activation_id"] == attestation.activation_id
    with pytest.raises(ValidationError, match="frozen"):
        attestation.activation_id = f"activation-{SHA_D}"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("evidence_class", "LIVE"),
        ("historical_raw_access", True),
        ("network_access", True),
        ("checkpoint_candidate", True),
    ],
)
def test_generation_rejects_every_expansion_beyond_synthetic_gate(
    field: str,
    value: object,
) -> None:
    payload = _generation().model_dump(mode="python")
    payload[field] = value
    with pytest.raises(ValidationError):
        SealedGenerationManifest.model_validate(payload)

    with pytest.raises(ValidationError, match="Extra inputs"):
        SealedGenerationManifest.model_validate({**payload, field: False, "candidate": True})


def test_identity_and_storage_chain_are_exactly_cross_bound() -> None:
    mount = _mount()
    assert mount.virtual_disk.backing_image_file_identity == mount.image.file_identity
    assert mount.partition.disk_id == mount.virtual_disk.disk_id
    assert mount.volume.partition_guid == mount.partition.partition_guid
    assert mount.registered_mount_path in mount.access_paths

    bad_disk = mount.virtual_disk.model_copy(update={"backing_image_sha256": SHA_B})
    with pytest.raises(ValidationError, match="content identity"):
        MountedVolumeBinding.model_validate(
            {**mount.model_dump(mode="python"), "virtual_disk": bad_disk}
        )
    with pytest.raises(ValidationError, match="exactly"):
        MountedVolumeBinding.model_validate(
            {**mount.model_dump(mode="python"), "access_paths": (VOLUME_PATH,)}
        )
    with pytest.raises(ValidationError, match="exactly"):
        MountedVolumeBinding.model_validate(
            {
                **mount.model_dump(mode="python"),
                "access_paths": tuple(sorted((*mount.access_paths, "X:\\"))),
            }
        )
    with pytest.raises(ValidationError, match="unambiguous Windows path"):
        MountedVolumeBinding.model_validate(
            {
                **mount.model_dump(mode="python"),
                "registered_mount_path": r"\\server\share\mount",
            }
        )
    with pytest.raises(ValidationError):
        MountedVolumeBinding.model_validate({**mount.model_dump(mode="python"), "read_only": False})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("provider_subtype", 3),
        ("backing_store_read_only", False),
        ("has_parent", True),
        ("is_vhd_set", True),
        ("persistent_attachment", True),
    ],
)
def test_virtual_disk_rejects_unapproved_provider_or_dependency_modes(
    field: str,
    value: object,
) -> None:
    payload = _mount().virtual_disk.model_dump(mode="python")
    payload[field] = value
    with pytest.raises(ValidationError):
        VirtualDiskIdentity.model_validate(payload)


def test_authority_binding_distinguishes_authenticated_and_emulated_roles() -> None:
    emulated = _authority()
    assert emulated.role_separation == "SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION"
    assert (
        len(
            {
                emulated.builder_principal,
                emulated.sealer_principal,
                emulated.custodian_principal,
                emulated.reader_principal,
            }
        )
        == 1
    )

    with pytest.raises(ValidationError, match="requires one authenticated principal"):
        AuthorityBinding.model_validate(
            {
                **emulated.model_dump(mode="python"),
                "reader_principal": "S-1-5-21-1001",
            }
        )
    with pytest.raises(ValidationError, match="requires four unique"):
        AuthorityBinding.model_validate(
            {
                **emulated.model_dump(mode="python"),
                "role_separation": "DISTINCT_AUTHENTICATED",
            }
        )

    distinct = AuthorityBinding(
        builder_principal="S-1-5-21-1001",
        sealer_principal="S-1-5-21-1002",
        custodian_principal="S-1-5-21-1003",
        reader_principal="S-1-5-21-1004",
        catalog_owner_principal="S-1-5-21-1003",
        catalog_dacl_sha256=SHA_D,
        role_separation="DISTINCT_AUTHENTICATED",
    )
    assert (
        len(
            {
                distinct.builder_principal,
                distinct.sealer_principal,
                distinct.custodian_principal,
                distinct.reader_principal,
            }
        )
        == 4
    )


def test_observed_catalog_security_binding_is_typed_canonical_and_one_filesystem() -> None:
    custodian_capabilities = tuple(CatalogAccessCapability)
    binding = ObservedCatalogSecurityBinding(
        catalog_owner_principal="S-1-5-21-1003",
        catalog_dacl_sha256=SHA_D,
        catalog_directory_identity=_file_identity(
            "CATALOG-DIRECTORY-001",
            volume_serial="CATALOG-VOL-001",
        ),
        catalog_root_identity=_file_identity(
            "CATALOG-ROOT-001",
            volume_serial="CATALOG-VOL-001",
        ),
        dacl_protected=True,
        inherited_ace_count=0,
        unresolved_ace_count=0,
        effective_access=(
            CatalogPrincipalEffectiveAccess(
                principal="S-1-5-21-1001",
                capabilities=(CatalogAccessCapability.READ,),
            ),
            CatalogPrincipalEffectiveAccess(
                principal="S-1-5-21-1002",
                capabilities=(CatalogAccessCapability.READ,),
            ),
            CatalogPrincipalEffectiveAccess(
                principal="S-1-5-21-1003",
                capabilities=custodian_capabilities,
            ),
            CatalogPrincipalEffectiveAccess(
                principal="S-1-5-21-1004",
                capabilities=(CatalogAccessCapability.READ,),
            ),
        ),
        all_dacl_mutation_capable_principals=("S-1-5-21-1003",),
        all_dacl_security_control_capable_principals=("S-1-5-21-1003",),
    )

    assert binding.schema_version == "mrie.observed_catalog_security_binding.v2"
    assert binding.access_evaluation_method == "WINDOWS_AUTHZ_ACCESS_CHECK"
    assert binding.access_evaluation_version == "mrie.windows_authz_access_check.v1"
    assert contract_sha256(binding) != contract_sha256(
        binding.model_copy(update={"dacl_protected": False})
    )
    assert (
        contract_sha256(binding)
        == hashlib.sha256(canonical_contract_bytes(binding)).hexdigest().upper()
    )
    with pytest.raises(ValidationError, match="share one filesystem"):
        ObservedCatalogSecurityBinding.model_validate(
            {
                **binding.model_dump(mode="python"),
                "catalog_root_identity": _file_identity(
                    "CATALOG-ROOT-OTHER",
                    volume_serial="OTHER-CATALOG-VOL",
                ),
            }
        )

    with pytest.raises(ValidationError, match="unique and canonical"):
        CatalogPrincipalEffectiveAccess(
            principal="S-1-5-21-1004",
            capabilities=(
                CatalogAccessCapability.WRITE,
                CatalogAccessCapability.READ,
            ),
        )


def test_inventory_requires_unique_sorted_single_link_regular_files() -> None:
    inventory = _inventory()
    with pytest.raises(ValidationError):
        SealedFileEntry.model_validate(
            {**inventory.entries[0].model_dump(mode="python"), "link_count": 2}
        )
    with pytest.raises(ValidationError, match="forbid named data streams"):
        SealedFileEntry.model_validate(
            {
                **inventory.entries[0].model_dump(mode="python"),
                "stream_names": ("audit",),
            }
        )
    with pytest.raises(ValidationError, match="unique and sorted"):
        SealedInventory(entries=tuple(reversed(inventory.entries)))

    alias = inventory.entries[1].model_copy(
        update={
            "file_identity": inventory.entries[0].file_identity,
        }
    )
    with pytest.raises(ValidationError, match="repeated inner file identity"):
        SealedInventory(entries=(inventory.entries[0], alias))

    with pytest.raises(ValidationError, match="content address"):
        SealedImageIdentity.model_validate(
            {**_image().model_dump(mode="python"), "relative_path": "images/not-a-digest.vhdx"}
        )


def test_generation_and_activation_reject_every_digest_or_authority_drift() -> None:
    generation = _generation()
    with pytest.raises(ValidationError, match="inventory digest"):
        SealedGenerationManifest.model_validate(
            {**generation.model_dump(mode="python"), "inventory_sha256": SHA_A}
        )
    with pytest.raises(ValidationError, match="Sealer"):
        SealedGenerationManifest.model_validate(
            {**generation.model_dump(mode="python"), "sealed_by": AuthorityRole.BUILDER}
        )
    divergent_entry = generation.inventory.entries[0].model_copy(
        update={
            "file_identity": _file_identity(
                "FILE-001",
                volume_serial="OTHER-VOLUME",
            )
        }
    )
    divergent_inventory = SealedInventory(
        entries=(divergent_entry, *generation.inventory.entries[1:])
    )
    with pytest.raises(ValidationError, match="mounted NTFS filesystem serial"):
        SealedGenerationManifest.model_validate(
            {
                **generation.model_dump(mode="python"),
                "inventory": divergent_inventory,
                "inventory_sha256": contract_sha256(divergent_inventory),
            }
        )

    binding = _binding()
    with pytest.raises(ValidationError, match="image digest"):
        ActivationBinding.model_validate(
            {**binding.model_dump(mode="python"), "image_sha256": SHA_B}
        )
    with pytest.raises(ValidationError, match="Custodian"):
        ActivationBinding.model_validate(
            {**binding.model_dump(mode="python"), "activated_by": AuthorityRole.SEALER}
        )
    other_authority = AuthorityBinding(
        builder_principal="S-1-5-21-2000",
        sealer_principal="S-1-5-21-2000",
        custodian_principal="S-1-5-21-2000",
        reader_principal="S-1-5-21-2000",
        catalog_owner_principal="S-1-5-21-2000",
        catalog_dacl_sha256=SHA_D,
        role_separation="SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION",
    )
    with pytest.raises(ValidationError, match="authority binding"):
        ActivationBinding.model_validate(
            {**binding.model_dump(mode="python"), "authority": other_authority}
        )
    with pytest.raises(ValidationError, match="activation identity"):
        ActivationAttestation(activation_id=f"activation-{SHA_D}", binding=binding)


def test_lineage_is_append_only_and_complete() -> None:
    with pytest.raises(ValidationError, match="cannot name a predecessor"):
        GenerationLineage(
            generation_id="generation-001",
            generation_sequence=1,
            parent_generation_id="generation-000",
            predecessor_activation_id=f"activation-{SHA_A}",
        )
    with pytest.raises(ValidationError, match="complete predecessor"):
        GenerationLineage(generation_id="generation-002", generation_sequence=2)

    successor = GenerationLineage(
        generation_id="generation-002",
        generation_sequence=2,
        parent_generation_id="generation-001",
        predecessor_activation_id=f"activation-{SHA_A}",
    )
    assert successor.parent_generation_id == "generation-001"


def test_runtime_residue_has_one_canonical_representation() -> None:
    assert canonical_residue(()) == (RuntimeResidue.NONE,)
    assert canonical_residue((RuntimeResidue.NONE,)) == (RuntimeResidue.NONE,)
    assert canonical_residue(
        (
            RuntimeResidue.IDENTITY_UNVERIFIED,
            RuntimeResidue.ATTACHED_IMAGE,
            RuntimeResidue.ATTACHED_IMAGE,
        )
    ) == (RuntimeResidue.ATTACHED_IMAGE, RuntimeResidue.IDENTITY_UNVERIFIED)
    with pytest.raises(ValueError, match="cannot be combined"):
        canonical_residue((RuntimeResidue.NONE, RuntimeResidue.MOUNT_PATH))
    with pytest.raises(TypeError, match="RuntimeResidue"):
        canonical_residue(("MOUNT_PATH",))  # type: ignore[arg-type]


def test_state_axes_fail_closed_for_residue_crashes_and_quarantine() -> None:
    attestation = ActivationAttestation.create(_binding())
    state = _active_state(attestation)
    payload = state.model_dump(mode="python")

    with pytest.raises(ValidationError, match="canonical form"):
        GenerationStateRecord.model_validate(
            {
                **payload,
                "runtime_residue": (
                    RuntimeResidue.IDENTITY_UNVERIFIED,
                    RuntimeResidue.ATTACHED_IMAGE,
                ),
            }
        )
    with pytest.raises(ValidationError, match="forbids live runtime residue"):
        GenerationStateRecord.model_validate(
            {**payload, "runtime_residue": (RuntimeResidue.ATTACHED_IMAGE,)}
        )
    with pytest.raises(ValidationError, match="conflicts with crash state"):
        GenerationStateRecord.model_validate(
            {**payload, "crash_state": CrashState.RECOVERY_CONFLICT}
        )

    conflict = GenerationStateRecord(
        generation_id="generation-001",
        observed_at=ACTIVATED_AT,
        lifecycle=GenerationLifecycle.QUARANTINED,
        crash_state=CrashState.RECOVERY_CONFLICT,
        runtime_residue=(RuntimeResidue.IDENTITY_UNVERIFIED,),
        artifact_retention=ArtifactRetention.QUARANTINED,
        eligibility=Eligibility.DATA_INSUFFICIENT,
        detail="NOT_PROVEN: storage identity conflict requires operator disposition",
    )
    assert conflict.eligibility is Eligibility.DATA_INSUFFICIENT
    assert conflict.artifact_retention is ArtifactRetention.QUARANTINED


def test_active_absent_and_verified_retention_states_require_exact_evidence() -> None:
    attestation = ActivationAttestation.create(_binding())
    active = _active_state(attestation)
    active_payload = active.model_dump(mode="python")

    with pytest.raises(ValidationError, match="ACTIVE lifecycle requires"):
        GenerationStateRecord.model_validate(
            {
                **active_payload,
                "eligibility": Eligibility.INELIGIBLE,
                "activation_id": None,
                "activation_attestation_sha256": None,
            }
        )
    for retention in (ArtifactRetention.REMOVED, ArtifactRetention.QUARANTINED):
        with pytest.raises(ValidationError, match="PASSIVE_PRESERVED retention"):
            GenerationStateRecord.model_validate(
                {**active_payload, "artifact_retention": retention}
            )

    absent_base = {
        "generation_id": "generation-001",
        "observed_at": ACTIVATED_AT,
        "lifecycle": GenerationLifecycle.ABSENT,
        "crash_state": CrashState.NONE,
        "artifact_retention": ArtifactRetention.REMOVED,
        "eligibility": Eligibility.INELIGIBLE,
    }
    with pytest.raises(ValidationError, match="forbids protected activation"):
        GenerationStateRecord.model_validate(
            {
                **absent_base,
                "activation_id": attestation.activation_id,
                "activation_attestation_sha256": contract_sha256(attestation),
            }
        )
    with pytest.raises(ValidationError, match="forbids live runtime residue"):
        GenerationStateRecord.model_validate(
            {
                **absent_base,
                "runtime_residue": (RuntimeResidue.ATTACHED_IMAGE,),
            }
        )


def test_post_l_and_recovered_active_states_require_exact_activation_evidence() -> None:
    attestation = ActivationAttestation.create(_binding())
    digest = contract_sha256(attestation)
    post_l = GenerationStateRecord(
        generation_id="generation-001",
        observed_at=ACTIVATED_AT,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.POST_L_REVALIDATION_REQUIRED,
        runtime_residue=(RuntimeResidue.IDENTITY_UNVERIFIED,),
        artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
        eligibility=Eligibility.REVALIDATION_REQUIRED,
        activation_id=attestation.activation_id,
        activation_attestation_sha256=digest,
    )
    recovered = GenerationStateRecord(
        generation_id="generation-001",
        observed_at=ACTIVATED_AT,
        lifecycle=GenerationLifecycle.ACTIVE,
        crash_state=CrashState.RECOVERED_ACTIVE,
        artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
        eligibility=Eligibility.ACTIVE_VERIFIED,
        activation_id=attestation.activation_id,
        activation_attestation_sha256=digest,
    )
    assert post_l.eligibility is Eligibility.REVALIDATION_REQUIRED
    assert recovered.runtime_residue == (RuntimeResidue.NONE,)

    with pytest.raises(ValidationError, match="requires protected activation L"):
        GenerationStateRecord(
            generation_id="generation-001",
            observed_at=ACTIVATED_AT,
            lifecycle=GenerationLifecycle.ACTIVE,
            crash_state=CrashState.POST_L_REVALIDATION_REQUIRED,
            artifact_retention=ArtifactRetention.PASSIVE_PRESERVED,
            eligibility=Eligibility.REVALIDATION_REQUIRED,
        )


def test_canonical_helpers_revalidate_forged_models_and_reject_other_models() -> None:
    forged = SealedInventory.model_construct(entries=())
    with pytest.raises(ValueError, match="canonical validation"):
        canonical_contract_bytes(forged)

    class ExtendedIdentity(WindowsFileIdentity):
        unexpected: str

    with pytest.raises(TypeError, match="approved"):
        canonical_contract_bytes(
            ExtendedIdentity(
                volume_serial="VOL-001",
                file_id="FILE-001",
                unexpected="subclasses are not approved contract types",
            )
        )

    class OtherModel(BaseModel):
        model_config = ConfigDict(frozen=True)
        value: str

    with pytest.raises(TypeError, match="approved"):
        canonical_contract_bytes(OtherModel(value="synthetic"))  # type: ignore[arg-type]


def test_strict_models_reject_coercion_and_non_utc_timestamps() -> None:
    with pytest.raises(ValidationError):
        WindowsFileIdentity.model_validate({"volume_serial": 123, "file_id": "FILE-001"})
    with pytest.raises(ValidationError, match="must use UTC"):
        GenerationStateRecord(
            generation_id="generation-001",
            observed_at=datetime.fromisoformat("2026-09-01T12:00:00-04:00"),
            lifecycle=GenerationLifecycle.ABSENT,
            crash_state=CrashState.NONE,
            artifact_retention=ArtifactRetention.REMOVED,
            eligibility=Eligibility.INELIGIBLE,
        )
