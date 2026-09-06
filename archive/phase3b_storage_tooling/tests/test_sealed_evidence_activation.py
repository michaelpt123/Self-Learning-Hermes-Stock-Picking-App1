"""Pure tests for protected create-once activation coordination."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

import pytest

from mrie.sealed_evidence.activation import (
    ActivationCatalogOutcome,
    ActivationCatalogResult,
    ActivationFailurePoint,
    publish_activation,
    validate_activation_chain,
)
from mrie.sealed_evidence.contracts import (
    ActivationAttestation,
    ActivationBinding,
    AuthorityBinding,
    GenerationLineage,
    MountedVolumeBinding,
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

_A = "A" * 64
_B = "B" * 64
_C = "C" * 64
_D = "D" * 64


def _attestation(
    *,
    activated_at_offset: int = 1,
    generation_id: str = "synthetic-generation-1",
    generation_sequence: int = 1,
    parent_generation_id: str | None = None,
    predecessor_activation_id: str | None = None,
) -> ActivationAttestation:
    sealed_at = datetime(2026, 9, 1, 12, 0, tzinfo=UTC)
    verified_at = sealed_at + timedelta(seconds=1)
    image_identity = WindowsFileIdentity(volume_serial="HOSTVOL", file_id="IMAGEFILE")
    image = SealedImageIdentity(
        relative_path=f"images/sha256/AA/{_A}.vhdx",
        file_identity=image_identity,
        byte_count=4096,
        sha256=_A,
        host_link_count=1,
    )
    virtual_disk = VirtualDiskIdentity(
        disk_id="DISK1",
        backing_image_file_identity=image_identity,
        backing_image_sha256=_A,
        dependency_ids=("BASE",),
    )
    partition = PartitionIdentity(
        disk_id="DISK1",
        partition_number=1,
        partition_guid="PARTITION1",
        gpt_type_guid="BASICDATA",
        offset_bytes=1_048_576,
        size_bytes=3_145_728,
    )
    volume = VolumeIdentity(
        partition_guid="PARTITION1",
        volume_guid="\\\\?\\Volume{SYNTHETIC}\\",
        filesystem_serial="NTFS1",
        label="MRIE_SYNTHETIC",
    )
    mount_path = (
        "C:\\Projects\\Market Rotation Intelligence Engine\\data\\quarantine\\"
        "sealed-storage-synthetic\\run-1\\mount"
    )
    mounted = MountedVolumeBinding(
        image=image,
        virtual_disk=virtual_disk,
        partition=partition,
        volume=volume,
        registered_mount_path=mount_path,
        access_paths=tuple(sorted((mount_path, volume.volume_guid))),
        verified_at=verified_at,
    )
    inventory = SealedInventory(
        entries=(
            SealedFileEntry(
                relative_path="alpha.json",
                file_identity=WindowsFileIdentity(
                    volume_serial="NTFS1",
                    file_id="FILE1",
                ),
                byte_count=17,
                sha256=_B,
            ),
        )
    )
    authority = AuthorityBinding(
        builder_principal="SYNTHETIC-SID",
        sealer_principal="SYNTHETIC-SID",
        custodian_principal="SYNTHETIC-SID",
        reader_principal="SYNTHETIC-SID",
        catalog_owner_principal="SYNTHETIC-SID",
        catalog_dacl_sha256=_D,
        role_separation="SYNTHETIC_SAME_ACCOUNT_ROLE_EMULATION",
    )
    generation = SealedGenerationManifest(
        generation_id=generation_id,
        lineage=GenerationLineage(
            generation_id=generation_id,
            generation_sequence=generation_sequence,
            parent_generation_id=parent_generation_id,
            predecessor_activation_id=predecessor_activation_id,
        ),
        image=image,
        mounted_volume=mounted,
        inventory=inventory,
        inventory_sha256=contract_sha256(inventory),
        code_sha256=_C,
        configuration_sha256=_D,
        authority=authority,
        sealed_at=sealed_at,
    )
    binding = ActivationBinding(
        generation=generation,
        authority=authority,
        generation_manifest_sha256=contract_sha256(generation),
        image_sha256=generation.image.sha256,
        inventory_sha256=generation.inventory_sha256,
        storage_binding_sha256=contract_sha256(generation.mounted_volume),
        code_sha256=generation.code_sha256,
        configuration_sha256=generation.configuration_sha256,
        read_only_verified_at=verified_at,
        activated_at=verified_at + timedelta(seconds=activated_at_offset),
        activation_sequence=generation_sequence,
    )
    return ActivationAttestation.create(binding)


class _MemoryProtectedWriter:
    def __init__(self) -> None:
        self.payloads: dict[str, bytes] = {}
        self.calls = 0

    def create_once(
        self,
        *,
        catalog_key: str,
        payload: bytes,
        content_sha256: str,
    ) -> ActivationCatalogResult:
        self.calls += 1
        existing = self.payloads.get(catalog_key)
        if existing is None:
            self.payloads[catalog_key] = payload
            return ActivationCatalogResult(
                outcome=ActivationCatalogOutcome.CREATED,
                catalog_key=catalog_key,
                requested_sha256=content_sha256,
                observed_sha256=content_sha256,
            )
        observed = hashlib.sha256(existing).hexdigest().upper()
        outcome = (
            ActivationCatalogOutcome.EXACT_ALREADY_PRESENT
            if existing == payload
            else ActivationCatalogOutcome.CONFLICT
        )
        return ActivationCatalogResult(
            outcome=outcome,
            catalog_key=catalog_key,
            requested_sha256=content_sha256,
            observed_sha256=observed,
        )


class _UnknownWriter:
    def create_once(
        self,
        *,
        catalog_key: str,
        payload: bytes,
        content_sha256: str,
    ) -> ActivationCatalogResult:
        del payload
        return ActivationCatalogResult(
            outcome=ActivationCatalogOutcome.LINEARIZATION_UNKNOWN,
            catalog_key=catalog_key,
            requested_sha256=content_sha256,
            observed_sha256=None,
        )


class _SyntheticCrash(RuntimeError):
    pass


class _CrashAfterCreate:
    def hit(self, point: ActivationFailurePoint) -> None:
        if point is ActivationFailurePoint.AFTER_CREATE_ONCE:
            raise _SyntheticCrash("injected after create-once")


def test_publish_activation_creates_then_returns_exact_idempotent_result() -> None:
    attestation = _attestation()
    writer = _MemoryProtectedWriter()

    created = publish_activation(
        generation_catalog_key=attestation.binding.generation.generation_id,
        attestation=attestation,
        writer=writer,
    )
    repeated = publish_activation(
        generation_catalog_key=attestation.binding.generation.generation_id,
        attestation=attestation,
        writer=writer,
    )

    assert created.outcome is ActivationCatalogOutcome.CREATED
    assert created.linearized is True
    assert created.idempotent is False
    assert repeated.outcome is ActivationCatalogOutcome.EXACT_ALREADY_PRESENT
    assert repeated.linearized is True
    assert repeated.idempotent is True
    assert writer.payloads[attestation.binding.generation.generation_id] == (
        canonical_contract_bytes(attestation)
    )


def test_post_create_crash_recovers_as_exact_existing_without_second_object() -> None:
    attestation = _attestation()
    writer = _MemoryProtectedWriter()

    with pytest.raises(_SyntheticCrash, match="after create-once"):
        publish_activation(
            generation_catalog_key=attestation.binding.generation.generation_id,
            attestation=attestation,
            writer=writer,
            failure_injector=_CrashAfterCreate(),
        )

    recovered = publish_activation(
        generation_catalog_key=attestation.binding.generation.generation_id,
        attestation=attestation,
        writer=writer,
    )
    assert recovered.outcome is ActivationCatalogOutcome.EXACT_ALREADY_PRESENT
    assert recovered.idempotent is True
    assert len(writer.payloads) == 1


def test_same_generation_different_binding_is_conflict_and_never_overwrites() -> None:
    first = _attestation(activated_at_offset=1)
    conflicting = _attestation(activated_at_offset=2)
    writer = _MemoryProtectedWriter()
    key = first.binding.generation.generation_id

    publish_activation(generation_catalog_key=key, attestation=first, writer=writer)
    original = writer.payloads[key]
    decision = publish_activation(
        generation_catalog_key=key,
        attestation=conflicting,
        writer=writer,
    )

    assert decision.outcome is ActivationCatalogOutcome.CONFLICT
    assert decision.linearized is False
    assert writer.payloads[key] == original


def test_linearization_unknown_never_becomes_active_by_inference() -> None:
    attestation = _attestation()
    decision = publish_activation(
        generation_catalog_key=attestation.binding.generation.generation_id,
        attestation=attestation,
        writer=_UnknownWriter(),
    )
    assert decision.outcome is ActivationCatalogOutcome.LINEARIZATION_UNKNOWN
    assert decision.linearized is False
    assert decision.idempotent is False


def test_catalog_key_must_bind_generation_before_writer_is_called() -> None:
    writer = _MemoryProtectedWriter()
    with pytest.raises(ValueError, match="does not bind"):
        publish_activation(
            generation_catalog_key="different-generation",
            attestation=_attestation(),
            writer=writer,
        )
    assert writer.calls == 0


def test_successful_writer_outcome_requires_exact_observed_digest() -> None:
    attestation = _attestation()

    class _ForgedWriter:
        def create_once(
            self,
            *,
            catalog_key: str,
            payload: bytes,
            content_sha256: str,
        ) -> ActivationCatalogResult:
            del payload
            return ActivationCatalogResult(
                outcome=ActivationCatalogOutcome.CREATED,
                catalog_key=catalog_key,
                requested_sha256=content_sha256,
                observed_sha256=_D,
            )

    with pytest.raises(ValueError, match="lacks exact observed bytes"):
        publish_activation(
            generation_catalog_key=attestation.binding.generation.generation_id,
            attestation=attestation,
            writer=_ForgedWriter(),
        )


def test_activation_chain_is_canonical_contiguous_and_returns_current_head() -> None:
    genesis = _attestation()
    successor = _attestation(
        generation_id="synthetic-generation-2",
        generation_sequence=2,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=genesis.activation_id,
        activated_at_offset=2,
    )

    chain = validate_activation_chain((successor, genesis))

    assert chain.attestations == (genesis, successor)
    assert chain.head is successor


def test_activation_chain_rejects_gap_duplicate_ordinal_and_fork() -> None:
    genesis = _attestation()
    third = _attestation(
        generation_id="synthetic-generation-3",
        generation_sequence=3,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=genesis.activation_id,
        activated_at_offset=3,
    )
    with pytest.raises(ValueError, match="contiguous"):
        validate_activation_chain((genesis, third))

    second_a = _attestation(
        generation_id="synthetic-generation-2a",
        generation_sequence=2,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=genesis.activation_id,
        activated_at_offset=2,
    )
    second_b = _attestation(
        generation_id="synthetic-generation-2b",
        generation_sequence=2,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=genesis.activation_id,
        activated_at_offset=3,
    )
    with pytest.raises(ValueError, match="unique and contiguous"):
        validate_activation_chain((genesis, second_a, second_b))


def test_activation_chain_rejects_wrong_predecessor_and_empty_chain() -> None:
    genesis = _attestation()
    wrong_predecessor = _attestation(
        generation_id="synthetic-generation-2",
        generation_sequence=2,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=f"activation-{'E' * 64}",
        activated_at_offset=2,
    )
    with pytest.raises(ValueError, match="predecessor activation"):
        validate_activation_chain((genesis, wrong_predecessor))
    with pytest.raises(ValueError, match="exactly one genesis"):
        validate_activation_chain(())


def test_activation_chain_rejects_inverse_activation_time() -> None:
    genesis = _attestation(activated_at_offset=3)
    successor = _attestation(
        generation_id="synthetic-generation-2",
        generation_sequence=2,
        parent_generation_id=genesis.binding.generation.generation_id,
        predecessor_activation_id=genesis.activation_id,
        activated_at_offset=2,
    )

    with pytest.raises(ValueError, match="monotonic nondecreasing"):
        validate_activation_chain((successor, genesis))
