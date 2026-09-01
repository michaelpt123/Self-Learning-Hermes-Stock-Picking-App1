"""Dedicated, handle-bound resolver for one attested sealed-volume mount.

This module is intentionally separate from :mod:`mrie.paths`.  The generic path
layer must continue to reject every reparse point; this resolver recognizes one
exact, attested Windows volume mount and no other reparse.  All host interaction
is injected so the security contract can be exercised with synthetic observers
without mounting or reading historical evidence.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from contextlib import AbstractContextManager, suppress
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from types import TracebackType
from typing import Final, Literal, Protocol, Self

from mrie.errors import MrieError
from mrie.sealed_evidence.activation import ActivationChain, validate_activation_chain
from mrie.sealed_evidence.contracts import (
    ActivationAttestation,
    AuthorityBinding,
    CatalogAccessCapability,
    CrashState,
    Eligibility,
    GenerationLifecycle,
    GenerationStateRecord,
    MountedVolumeBinding,
    ObservedCatalogSecurityBinding,
    PartitionIdentity,
    SealedFileEntry,
    SealedImageIdentity,
    VirtualDiskIdentity,
    VolumeIdentity,
    WindowsFileIdentity,
    canonical_contract_bytes,
    contract_sha256,
)

_READ_CHUNK_BYTES: Final[int] = 1024 * 1024
_WINDOWS_RESERVED_BASENAMES: Final[frozenset[str]] = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{number}" for number in range(1, 10)),
        *(f"LPT{number}" for number in range(1, 10)),
    }
)


class SealedVolumeResolutionError(MrieError):
    """Raised when an attested sealed-volume object cannot be proven exactly."""


class SealedHandleReleaseError(SealedVolumeResolutionError):
    """Raised when a retained sealed-volume handle cannot be released safely."""


class RetainedActivationCatalog(Protocol):
    """Protected catalog files, ACL/owner, directories, and current-state handles."""

    def read_attestations(self) -> tuple[ActivationAttestation, ...]:
        """Read the exact append-only attestation inventory through retained handles."""

    def read_state(self) -> GenerationStateRecord:
        """Read the exact current operator-visible state through its retained handle."""

    def content_sha256(self) -> str:
        """Return the digest of the canonical chain plus state read from those handles."""

    def security_binding_sha256(self) -> str:
        """Return the digest of the typed retained catalog security binding."""

    def read_security_binding(self) -> ObservedCatalogSecurityBinding:
        """Read retained owner, DACL, catalog-directory, and root identities."""

    def instance_id(self) -> str:
        """Return the retained catalog namespace instance identity."""

    def close(self) -> None:
        """Release every retained catalog and state handle idempotently."""


class ProtectedActivationCatalog(Protocol):
    """Platform trust boundary that opens the protected catalog without mutation."""

    def open_retained(self) -> RetainedActivationCatalog:
        """Retain the protected catalog identity, files, directories, owner, and DACL."""


@dataclass(frozen=True, slots=True)
class _VerifiedCatalogHead:
    chain: ActivationChain
    state: GenerationStateRecord
    content_sha256: str
    security_binding: ObservedCatalogSecurityBinding
    security_binding_sha256: str
    instance_id: str

    @property
    def attestation(self) -> ActivationAttestation:
        return self.chain.head


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789ABCDEF" for character in value)
    )


def _catalog_content_sha256(
    chain: ActivationChain,
    state: GenerationStateRecord,
) -> str:
    digest = hashlib.sha256()
    for attestation in chain.attestations:
        payload = canonical_contract_bytes(attestation)
        digest.update(len(payload).to_bytes(8, "big"))
        digest.update(payload)
    state_payload = canonical_contract_bytes(state)
    digest.update(len(state_payload).to_bytes(8, "big"))
    digest.update(state_payload)
    return digest.hexdigest().upper()


def _validate_retained_catalog(
    catalog: RetainedActivationCatalog,
    *,
    baseline: _VerifiedCatalogHead | None,
) -> _VerifiedCatalogHead:
    attestations = catalog.read_attestations()
    if type(attestations) is not tuple:
        raise SealedVolumeResolutionError("Protected catalog inventory is not an exact tuple.")
    chain = validate_activation_chain(attestations)
    state = catalog.read_state()
    if type(state) is not GenerationStateRecord:
        raise SealedVolumeResolutionError("Protected catalog state is not the exact contract.")
    head = chain.head
    authority = head.binding.authority
    if (
        state.lifecycle is not GenerationLifecycle.ACTIVE
        or state.eligibility is not Eligibility.ACTIVE_VERIFIED
        or state.crash_state not in {CrashState.NONE, CrashState.RECOVERED_ACTIVE}
        or state.generation_id != head.binding.generation.generation_id
        or state.activation_id != head.activation_id
        or state.activation_attestation_sha256 != contract_sha256(head)
    ):
        raise SealedVolumeResolutionError(
            "Protected catalog head does not have one exact ACTIVE_VERIFIED state proof."
        )
    if authority.role_separation != "DISTINCT_AUTHENTICATED":
        raise SealedVolumeResolutionError(
            "ACTIVE_VERIFIED resolution requires DISTINCT_AUTHENTICATED authority."
        )
    content_sha256 = catalog.content_sha256()
    expected_content_sha256 = _catalog_content_sha256(chain, state)
    security_binding = catalog.read_security_binding()
    if type(security_binding) is not ObservedCatalogSecurityBinding:
        raise SealedVolumeResolutionError(
            "Protected catalog security binding is not the exact typed observation."
        )
    security_sha256 = catalog.security_binding_sha256()
    expected_security_sha256 = contract_sha256(security_binding)
    instance_id = catalog.instance_id()
    if not _is_sha256(content_sha256) or not hmac.compare_digest(
        content_sha256, expected_content_sha256
    ):
        raise SealedVolumeResolutionError("Protected catalog content digest does not reconcile.")
    if not _is_sha256(security_sha256) or not hmac.compare_digest(
        security_sha256, expected_security_sha256
    ):
        raise SealedVolumeResolutionError(
            "Protected catalog security-binding digest does not reconcile."
        )
    if (
        security_binding.catalog_owner_principal != authority.catalog_owner_principal
        or not hmac.compare_digest(
            security_binding.catalog_dacl_sha256,
            authority.catalog_dacl_sha256,
        )
    ):
        raise SealedVolumeResolutionError(
            "Protected catalog owner or DACL does not match activation-head authority."
        )
    _validate_production_catalog_security(security_binding, authority)
    if type(instance_id) is not str or not instance_id:
        raise SealedVolumeResolutionError("Protected catalog security identity is unavailable.")
    verified = _VerifiedCatalogHead(
        chain=chain,
        state=state,
        content_sha256=content_sha256,
        security_binding=security_binding,
        security_binding_sha256=security_sha256,
        instance_id=instance_id,
    )
    if baseline is not None and verified != baseline:
        raise SealedVolumeResolutionError("Protected catalog changed while evidence was retained.")
    return verified


_CATALOG_MUTATION_CAPABILITIES: Final[frozenset[CatalogAccessCapability]] = frozenset(
    {
        CatalogAccessCapability.CREATE,
        CatalogAccessCapability.WRITE,
        CatalogAccessCapability.DELETE,
    }
)
_CATALOG_SECURITY_CONTROL_CAPABILITIES: Final[frozenset[CatalogAccessCapability]] = frozenset(
    {
        CatalogAccessCapability.CHANGE_DACL,
        CatalogAccessCapability.CHANGE_OWNER,
    }
)


def _validate_production_catalog_security(
    observed: ObservedCatalogSecurityBinding,
    authority: AuthorityBinding,
) -> None:
    """Require a complete, least-privilege production ACL evaluation."""

    custodian = authority.custodian_principal
    if authority.catalog_owner_principal != custodian:
        raise SealedVolumeResolutionError(
            "Production catalog owner must be the authenticated Custodian."
        )
    if not observed.dacl_protected:
        raise SealedVolumeResolutionError("Production catalog DACL is not protected.")
    if observed.inherited_ace_count != 0:
        raise SealedVolumeResolutionError("Production catalog DACL contains inherited ACEs.")
    if observed.unresolved_ace_count != 0:
        raise SealedVolumeResolutionError("Production catalog DACL contains unresolved ACEs.")
    if (
        observed.access_evaluation_method != "WINDOWS_AUTHZ_ACCESS_CHECK"
        or observed.access_evaluation_version != "mrie.windows_authz_access_check.v1"
    ):
        raise SealedVolumeResolutionError(
            "Production catalog ACL evaluation method or version is not approved."
        )

    effective = {
        access.principal: frozenset(access.capabilities) for access in observed.effective_access
    }
    expected_principals = {
        authority.builder_principal,
        authority.sealer_principal,
        custodian,
        authority.reader_principal,
    }
    if set(effective) != expected_principals:
        raise SealedVolumeResolutionError(
            "Catalog ACL lacks exact effective access for all four authority principals."
        )

    custodian_required = (
        {CatalogAccessCapability.READ}
        | _CATALOG_MUTATION_CAPABILITIES
        | _CATALOG_SECURITY_CONTROL_CAPABILITIES
    )
    if effective[custodian] != custodian_required:
        raise SealedVolumeResolutionError(
            "Catalog Custodian lacks exact content and security-control access."
        )
    reader_access = effective[authority.reader_principal]
    if CatalogAccessCapability.READ not in reader_access:
        raise SealedVolumeResolutionError("Catalog Reader lacks required read access.")

    for role, principal in (
        ("Builder", authority.builder_principal),
        ("Sealer", authority.sealer_principal),
        ("Reader", authority.reader_principal),
    ):
        forbidden = effective[principal] & (
            _CATALOG_MUTATION_CAPABILITIES | _CATALOG_SECURITY_CONTROL_CAPABILITIES
        )
        if forbidden:
            raise SealedVolumeResolutionError(
                f"Catalog {role} has forbidden mutation or security-control access."
            )

    expected_capable_principals = (custodian,)
    if observed.all_dacl_mutation_capable_principals != expected_capable_principals:
        raise SealedVolumeResolutionError(
            "Whole-DACL mutation-capable principal set is not Custodian-only."
        )
    if observed.all_dacl_security_control_capable_principals != (expected_capable_principals):
        raise SealedVolumeResolutionError(
            "Whole-DACL security-control-capable principal set is not Custodian-only."
        )


@dataclass(frozen=True, slots=True)
class MountedVolumeObservation:
    """Security-relevant facts observed for the currently registered mount.

    Identity contract objects carry the complete image/disk/partition/volume
    graph.  Runtime booleans are deliberately separate because a strict attested
    contract cannot represent an unsafe (for example writable) observation.
    """

    image: SealedImageIdentity
    virtual_disk: VirtualDiskIdentity
    partition: PartitionIdentity
    volume: VolumeIdentity
    registered_mount_path: str
    access_paths: tuple[str, ...]
    read_only: bool
    virtual_disk_read_only: bool
    no_drive_letter: bool
    drive_letters: tuple[str, ...]
    is_volume_mount: bool
    path_reparse_points: tuple[str, ...]
    mount_instance_id: str


@dataclass(frozen=True, slots=True)
class RelativeComponentObservation:
    """One mount-relative component retained without following a reparse."""

    relative_path: str
    volume: VolumeIdentity
    mount_instance_id: str
    is_directory: bool
    is_regular_file: bool
    is_reparse_point: bool


@dataclass(frozen=True, slots=True)
class RetainedFileObservation:
    """Metadata obtained from the retained final file handle."""

    relative_path: str
    file_identity: WindowsFileIdentity
    volume: VolumeIdentity
    mount_instance_id: str
    byte_count: int
    link_count: int
    stream_names: tuple[str, ...]
    is_regular_file: bool
    is_reparse_point: bool


class RetainedSealedFileHandle(Protocol):
    """The complete backing-store, attachment, mount, and file guard chain.

    A production implementation must retain handles or equivalent non-path
    guards for the backing image, virtual-disk attachment, mount parent, mounted
    volume root, every mount-relative ancestor, and final file.  It must open
    components without following reparses and retain the entire chain until
    :meth:`close` returns.  Reads are offset-bound to the retained final handle,
    never reopened by pathname.
    """

    def read_at(self, offset: int, byte_count: int) -> bytes:
        """Read at most ``byte_count`` bytes from the retained file identity."""

    def close(self) -> None:
        """Release the file, ancestor, and volume-root handles idempotently."""


class SealedVolumeInspector(Protocol):
    """Injectable host boundary used by the dedicated resolver."""

    def observe_mount(self, registered_mount_path: str) -> MountedVolumeObservation:
        """Observe the exact mount and all access paths without mutating host state."""

    def open_retained_file(
        self,
        registered_mount_path: str,
        relative_path: str,
    ) -> RetainedSealedFileHandle:
        """Open and retain the volume root, all parents, and the final file."""

    def observe_retained_mount(
        self,
        handle: RetainedSealedFileHandle,
    ) -> MountedVolumeObservation:
        """Observe backing image, attachment, and mount through retained guards."""

    def observe_components(
        self,
        handle: RetainedSealedFileHandle,
    ) -> tuple[RelativeComponentObservation, ...]:
        """Return observations made through the retained component handles."""

    def observe_file(self, handle: RetainedSealedFileHandle) -> RetainedFileObservation:
        """Observe the final retained file handle without reopening its pathname."""


def _canonical_host_path(value: str | Path) -> str:
    return os.path.normcase(os.path.abspath(value))


def _is_within(path: str | Path, root: str | Path) -> bool:
    try:
        return os.path.commonpath((_canonical_host_path(path), _canonical_host_path(root))) == (
            _canonical_host_path(root)
        )
    except ValueError:
        return False


def _same_host_path(left: str | Path, right: str | Path) -> bool:
    return _canonical_host_path(left) == _canonical_host_path(right)


def _require_relative_file_path(value: str) -> str:
    """Reject traversal, ADS syntax, aliases, and Windows name normalization traps."""
    path = PurePosixPath(value)
    windows_path = PureWindowsPath(value)
    if (
        not value
        or "\\" in value
        or path.is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
        or str(path) != value
        or any(part in {"", ".", ".."} for part in path.parts)
        or any(":" in part for part in path.parts)
        or any(character in value for character in ("\x00", "*", "?"))
    ):
        raise SealedVolumeResolutionError("Sealed-file path is not canonical and relative.")
    for part in path.parts:
        if part.endswith((" ", ".")):
            raise SealedVolumeResolutionError(
                "Sealed-file path has an ambiguous Windows component."
            )
        basename = part.split(".", 1)[0].upper()
        if basename in _WINDOWS_RESERVED_BASENAMES:
            raise SealedVolumeResolutionError("Sealed-file path uses a reserved Windows name.")
    return value


def _expected_component_paths(relative_path: str) -> tuple[str, ...]:
    parts = PurePosixPath(relative_path).parts
    return tuple(PurePosixPath(*parts[:index]).as_posix() for index in range(1, len(parts) + 1))


def _same_mount_identity(
    observed: MountedVolumeObservation,
    expected: MountedVolumeBinding,
) -> bool:
    return (
        observed.image == expected.image
        and observed.virtual_disk == expected.virtual_disk
        and observed.partition == expected.partition
        and observed.volume == expected.volume
    )


def _validate_attested_mount_registration(
    expected: MountedVolumeBinding,
    registered_mount_path: str,
) -> None:
    if not _same_host_path(expected.registered_mount_path, registered_mount_path):
        raise SealedVolumeResolutionError(
            "Activation does not bind the resolver's registered mount path."
        )
    expected_access_paths = tuple(
        sorted((expected.registered_mount_path, expected.volume.volume_guid))
    )
    if expected.access_paths != expected_access_paths:
        raise SealedVolumeResolutionError(
            "Activation does not bind exactly one registered mount plus its volume GUID."
        )


def _validate_mount_observation(
    observed: MountedVolumeObservation,
    expected: MountedVolumeBinding,
    registered_mount_path: str,
    *,
    baseline_instance_id: str | None,
) -> str:
    if not observed.mount_instance_id or observed.mount_instance_id.strip() != (
        observed.mount_instance_id
    ):
        raise SealedVolumeResolutionError("Mounted-volume instance identity is unavailable.")
    if baseline_instance_id is not None and observed.mount_instance_id != baseline_instance_id:
        raise SealedVolumeResolutionError("Registered mount changed identity while retained.")
    if not _same_host_path(observed.registered_mount_path, registered_mount_path):
        raise SealedVolumeResolutionError("Observed mount path is not the registered mount.")
    if not _same_mount_identity(observed, expected):
        raise SealedVolumeResolutionError("Mounted image or storage identity drifted.")
    if len(observed.access_paths) != 2:
        raise SealedVolumeResolutionError(
            "Mounted volume has an unregistered or ambiguous access path."
        )
    observed_mount_paths = tuple(
        path for path in observed.access_paths if _same_host_path(path, registered_mount_path)
    )
    observed_volume_guids = tuple(
        path
        for path in observed.access_paths
        if path.casefold() == expected.volume.volume_guid.casefold()
    )
    if len(observed_mount_paths) != 1 or len(observed_volume_guids) != 1:
        raise SealedVolumeResolutionError(
            "Mounted volume has an unregistered or ambiguous access path."
        )
    if observed.drive_letters:
        raise SealedVolumeResolutionError("Mounted volume unexpectedly has a drive letter.")
    if not observed.no_drive_letter:
        raise SealedVolumeResolutionError("No-drive-letter state cannot be proven.")
    if not observed.read_only or not observed.virtual_disk_read_only:
        raise SealedVolumeResolutionError("Mounted volume or virtual disk is writable.")
    if not observed.is_volume_mount:
        raise SealedVolumeResolutionError("Registered path is not the verified volume mount.")
    if len(observed.path_reparse_points) != 1 or not _same_host_path(
        observed.path_reparse_points[0], registered_mount_path
    ):
        raise SealedVolumeResolutionError(
            "A reparse exists outside the one registered volume mount."
        )
    return observed.mount_instance_id


def _validate_components(
    observed: tuple[RelativeComponentObservation, ...],
    expected_file: SealedFileEntry,
    expected_mount: MountedVolumeBinding,
    mount_instance_id: str,
) -> None:
    expected_paths = _expected_component_paths(expected_file.relative_path)
    if tuple(component.relative_path for component in observed) != expected_paths:
        raise SealedVolumeResolutionError("Retained component chain is incomplete or ambiguous.")
    final_index = len(observed) - 1
    for index, component in enumerate(observed):
        if component.volume != expected_mount.volume:
            raise SealedVolumeResolutionError("Retained component escaped the attested volume.")
        if component.mount_instance_id != mount_instance_id:
            raise SealedVolumeResolutionError(
                "Retained component belongs to another mount instance."
            )
        if component.is_reparse_point:
            raise SealedVolumeResolutionError("Nested reparse points are forbidden.")
        if index == final_index:
            if not component.is_regular_file or component.is_directory:
                raise SealedVolumeResolutionError("Retained target is not one regular file.")
        elif not component.is_directory or component.is_regular_file:
            raise SealedVolumeResolutionError("Retained parent component is not a directory.")


def _validate_file_observation(
    observed: RetainedFileObservation,
    expected_file: SealedFileEntry,
    expected_mount: MountedVolumeBinding,
    mount_instance_id: str,
) -> None:
    if observed.relative_path != expected_file.relative_path:
        raise SealedVolumeResolutionError("Retained file path does not match the inventory.")
    if observed.mount_instance_id != mount_instance_id:
        raise SealedVolumeResolutionError("Retained file belongs to another mount instance.")
    if observed.volume != expected_mount.volume:
        raise SealedVolumeResolutionError("Retained file escaped the attested volume.")
    if observed.file_identity != expected_file.file_identity:
        raise SealedVolumeResolutionError("Retained file identity does not match the inventory.")
    if not observed.is_regular_file or observed.is_reparse_point:
        raise SealedVolumeResolutionError("Retained target is not a non-reparse regular file.")
    if observed.link_count != 1 or observed.link_count != expected_file.link_count:
        raise SealedVolumeResolutionError("Authoritative inner file must have exactly one link.")
    if observed.byte_count != expected_file.byte_count:
        raise SealedVolumeResolutionError("Retained file size does not match the inventory.")
    if observed.stream_names != expected_file.stream_names:
        raise SealedVolumeResolutionError("Retained file stream inventory does not match.")


def _read_retained(
    handle: RetainedSealedFileHandle,
    expected_file: SealedFileEntry,
    *,
    capture: bool,
) -> bytes | None:
    digest = hashlib.sha256()
    captured = bytearray() if capture else None
    offset = 0
    while offset < expected_file.byte_count:
        requested = min(_READ_CHUNK_BYTES, expected_file.byte_count - offset)
        chunk = handle.read_at(offset, requested)
        if type(chunk) is not bytes or not chunk or len(chunk) > requested:
            raise SealedVolumeResolutionError("Retained file could not be read exactly.")
        digest.update(chunk)
        if captured is not None:
            captured.extend(chunk)
        offset += len(chunk)
    terminal = handle.read_at(offset, 1)
    if type(terminal) is not bytes or terminal:
        raise SealedVolumeResolutionError("Retained file size changed while being verified.")
    if not hmac.compare_digest(digest.hexdigest().upper(), expected_file.sha256):
        raise SealedVolumeResolutionError("Retained file digest does not match the inventory.")
    return None if captured is None else bytes(captured)


def _release_after_failure(
    handle: RetainedSealedFileHandle,
    primary: BaseException,
) -> None:
    try:
        handle.close()
    except BaseException as release_error:
        if not isinstance(release_error, Exception) and isinstance(primary, Exception):
            release_error.add_note(
                f"An earlier sealed-volume verification also failed ({type(primary).__name__})."
            )
            raise release_error from None
        primary.add_note(
            "The retained sealed-volume handle also failed to release "
            f"({type(release_error).__name__})."
        )


@dataclass(slots=True)
class VerifiedSealedFile(AbstractContextManager["VerifiedSealedFile"]):
    """One attested sealed file retained against namespace and mount swaps.

    The public surface intentionally exposes only attested identities and bytes.
    It never returns the host mount path or a naked :class:`~pathlib.Path`.
    """

    activation_id: str
    generation_id: str
    relative_path: str
    file_identity: WindowsFileIdentity
    byte_count: int
    sha256: str
    _catalog: RetainedActivationCatalog
    _expected_catalog: _VerifiedCatalogHead
    _inspector: SealedVolumeInspector
    _handle: RetainedSealedFileHandle
    _expected_mount: MountedVolumeBinding
    _expected_file: SealedFileEntry
    _registered_mount_path: str
    _mount_instance_id: str
    _file_released: bool = False
    _catalog_released: bool = False

    @property
    def released(self) -> bool:
        """Return whether the complete retained handle chain was released."""
        return self._file_released and self._catalog_released

    def _require_live(self) -> None:
        if self.released:
            raise SealedVolumeResolutionError("Verified sealed-file handle was already released.")

    def _validate_current(self, *, capture: bool) -> bytes | None:
        self._require_live()
        if self._file_released or self._catalog_released:
            raise SealedVolumeResolutionError("Verified sealed-file guard is only partly retained.")
        _validate_retained_catalog(self._catalog, baseline=self._expected_catalog)
        before = self._inspector.observe_retained_mount(self._handle)
        _validate_mount_observation(
            before,
            self._expected_mount,
            self._registered_mount_path,
            baseline_instance_id=self._mount_instance_id,
        )
        _validate_components(
            self._inspector.observe_components(self._handle),
            self._expected_file,
            self._expected_mount,
            self._mount_instance_id,
        )
        _validate_file_observation(
            self._inspector.observe_file(self._handle),
            self._expected_file,
            self._expected_mount,
            self._mount_instance_id,
        )
        payload = _read_retained(self._handle, self._expected_file, capture=capture)
        _validate_file_observation(
            self._inspector.observe_file(self._handle),
            self._expected_file,
            self._expected_mount,
            self._mount_instance_id,
        )
        after = self._inspector.observe_retained_mount(self._handle)
        _validate_mount_observation(
            after,
            self._expected_mount,
            self._registered_mount_path,
            baseline_instance_id=self._mount_instance_id,
        )
        _validate_retained_catalog(self._catalog, baseline=self._expected_catalog)
        return payload

    def read_bytes(self) -> bytes:
        """Return bytes only after complete same-handle and mount revalidation."""
        payload = self._validate_current(capture=True)
        if payload is None:  # pragma: no cover - capture=True is an internal invariant
            raise SealedVolumeResolutionError("Verified payload was not retained.")
        return payload

    def close(self) -> None:
        """Fully revalidate immediately before releasing every retained handle."""
        if self.released:
            return
        if self._file_released:
            try:
                self._catalog.close()
            except BaseException as exc:
                raise SealedHandleReleaseError(
                    "Retained activation-catalog handles could not be released."
                ) from exc
            self._catalog_released = True
            return
        validation_error: BaseException | None = None
        try:
            self._validate_current(capture=False)
        except BaseException as exc:
            validation_error = exc

        release_error: BaseException | None = None
        try:
            self._handle.close()
        except BaseException as exc:
            release_error = exc
        else:
            self._file_released = True

        if release_error is not None:
            normalized: BaseException
            if isinstance(release_error, Exception):
                normalized = SealedHandleReleaseError(
                    "Retained sealed-volume handle chain could not be released."
                )
                normalized.__cause__ = release_error
            else:
                normalized = release_error
            if validation_error is not None:
                normalized.add_note(
                    "Pre-release sealed-volume revalidation also failed "
                    f"({type(validation_error).__name__})."
                )
            raise normalized
        catalog_release_error: BaseException | None = None
        try:
            self._catalog.close()
        except BaseException as exc:
            catalog_release_error = exc
        else:
            self._catalog_released = True
        if catalog_release_error is not None:
            normalized_catalog = SealedHandleReleaseError(
                "Retained activation-catalog handles could not be released."
            )
            normalized_catalog.__cause__ = catalog_release_error
            if validation_error is not None:
                normalized_catalog.add_note(
                    "Pre-release sealed-volume/catalog revalidation also failed "
                    f"({type(validation_error).__name__})."
                )
            raise normalized_catalog
        if validation_error is not None:
            raise validation_error

    def __enter__(self) -> Self:
        self._require_live()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> Literal[False]:
        try:
            self.close()
        except BaseException as release_error:
            if exc_value is None:
                raise
            if not isinstance(release_error, Exception) and isinstance(exc_value, Exception):
                release_error.add_note(
                    f"The guarded body also failed ({type(exc_value).__name__})."
                )
                raise release_error from None
            exc_value.add_note(
                f"Sealed-volume release also failed ({type(release_error).__name__})."
            )
        return False

    def __del__(self) -> None:
        with suppress(BaseException):
            self.close()


class SealedVolumeResolver:
    """Resolve inventory members through one exact registered sealed mount."""

    def __init__(
        self,
        *,
        project_root: Path,
        registered_mount_path: Path,
        inspector: SealedVolumeInspector,
        catalog: ProtectedActivationCatalog,
    ) -> None:
        root = Path(os.path.abspath(project_root))
        mount = Path(os.path.abspath(registered_mount_path))
        raw_mount = PureWindowsPath(str(registered_mount_path))
        if raw_mount.anchor.startswith("\\\\") or ".." in raw_mount.parts:
            raise SealedVolumeResolutionError("Registered mount path is ambiguous.")
        if not _is_within(mount, root) or _same_host_path(mount, root):
            raise SealedVolumeResolutionError(
                "Registered sealed mount must be a strict project-root descendant."
            )
        self._project_root = root
        self._registered_mount_path = str(mount)
        self._inspector = inspector
        self._catalog = catalog

    def open_verified(
        self,
        relative_path: str,
    ) -> VerifiedSealedFile:
        """Open one current ACTIVE_VERIFIED catalog member and retain all handles."""
        catalog = self._catalog.open_retained()
        try:
            expected_catalog = _validate_retained_catalog(catalog, baseline=None)
            attestation = expected_catalog.attestation
            canonical_contract_bytes(attestation)
            normalized_relative = _require_relative_file_path(relative_path)
            generation = attestation.binding.generation
            expected_mount = generation.mounted_volume
            _validate_attested_mount_registration(
                expected_mount,
                self._registered_mount_path,
            )
            matches = tuple(
                entry
                for entry in generation.inventory.entries
                if entry.relative_path == normalized_relative
            )
            if len(matches) != 1:
                raise SealedVolumeResolutionError(
                    "Sealed-file path is not one exact attestation-bound inventory member."
                )
            expected_file = matches[0]

            first_mount = self._inspector.observe_mount(self._registered_mount_path)
            mount_instance_id = _validate_mount_observation(
                first_mount,
                expected_mount,
                self._registered_mount_path,
                baseline_instance_id=None,
            )
            handle = self._inspector.open_retained_file(
                self._registered_mount_path,
                normalized_relative,
            )
        except BaseException as exc:
            try:
                catalog.close()
            except BaseException as release_error:
                exc.add_note(
                    "Protected catalog handles also failed to release "
                    f"({type(release_error).__name__})."
                )
            raise
        try:
            _validate_retained_catalog(catalog, baseline=expected_catalog)
            _validate_mount_observation(
                self._inspector.observe_retained_mount(handle),
                expected_mount,
                self._registered_mount_path,
                baseline_instance_id=mount_instance_id,
            )
            _validate_components(
                self._inspector.observe_components(handle),
                expected_file,
                expected_mount,
                mount_instance_id,
            )
            _validate_file_observation(
                self._inspector.observe_file(handle),
                expected_file,
                expected_mount,
                mount_instance_id,
            )
            _read_retained(handle, expected_file, capture=False)
            _validate_file_observation(
                self._inspector.observe_file(handle),
                expected_file,
                expected_mount,
                mount_instance_id,
            )
            _validate_mount_observation(
                self._inspector.observe_retained_mount(handle),
                expected_mount,
                self._registered_mount_path,
                baseline_instance_id=mount_instance_id,
            )
            _validate_retained_catalog(catalog, baseline=expected_catalog)
        except BaseException as exc:
            _release_after_failure(handle, exc)
            try:
                catalog.close()
            except BaseException as release_error:
                exc.add_note(
                    "Protected catalog handles also failed to release "
                    f"({type(release_error).__name__})."
                )
            raise

        return VerifiedSealedFile(
            activation_id=attestation.activation_id,
            generation_id=generation.generation_id,
            relative_path=expected_file.relative_path,
            file_identity=expected_file.file_identity,
            byte_count=expected_file.byte_count,
            sha256=expected_file.sha256,
            _catalog=catalog,
            _expected_catalog=expected_catalog,
            _inspector=self._inspector,
            _handle=handle,
            _expected_mount=expected_mount,
            _expected_file=expected_file,
            _registered_mount_path=self._registered_mount_path,
            _mount_instance_id=mount_instance_id,
        )
