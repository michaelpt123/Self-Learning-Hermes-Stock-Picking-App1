"""Immutable content- and identity-addressed storage for source evidence."""

from __future__ import annotations

import hashlib
import re
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from mrie.errors import GovernedFileError, ImmutableWriteError, PathContainmentError
from mrie.paths import (
    GovernedDirectoryEntry,
    _GovernedCreatedFileTransaction,
    _stage_new_bytes,
    ensure_governed_directory,
    governed_lexical_path,
    hold_governed_directory_inventory,
    inspect_existing_components,
    is_reparse_stat,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)

_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-F0-9]{64}$")
_APPROVED_SUFFIXES: Final[frozenset[str]] = frozenset({".json", ".bin"})


@dataclass(frozen=True, slots=True)
class StoredPayload:
    """Identity of one immutable content-addressed payload."""

    path: Path
    content_sha256: str
    byte_count: int
    created: bool


class ImmutablePayloadStore:
    """Write generated hash paths only, never provider-controlled filenames."""

    def __init__(self, root: Path, base_path: Path) -> None:
        try:
            self._root = validate_project_root(root)
            self._base_path = governed_lexical_path(base_path, self._root)
            inspect_existing_components(self._base_path, self._root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Immutable store path is outside its governed root.") from exc

    @property
    def governed_root(self) -> Path:
        """Return the exact validated project root governing this store."""
        return self._root

    @property
    def base_path(self) -> Path:
        """Return the exact governed namespace root for this store."""
        return self._base_path

    def write(self, payload: bytes, *, suffix: str = ".json") -> StoredPayload:
        """Create or verify one content-addressed payload without overwriting."""
        if type(payload) is not bytes:
            raise ImmutableWriteError("Immutable payload must be exact bytes.")
        if suffix not in _APPROVED_SUFFIXES:
            raise ImmutableWriteError("Immutable payload suffix is not approved.")
        digest = hashlib.sha256(payload).hexdigest().upper()
        try:
            directory = governed_lexical_path(
                self._base_path / "sha256" / digest[:2],
                self._root,
            )
            ensure_governed_directory(directory, self._root)
            inspect_existing_components(directory, self._root)
            target = governed_lexical_path(directory / f"{digest}{suffix}", self._root)
            existing = safe_read_bytes(target, self._root, required=False)
            if existing is not None:
                if existing != payload:
                    raise ImmutableWriteError("Immutable payload identity collision detected.")
                return StoredPayload(target, digest, len(payload), False)
            try:
                safe_write_new_bytes(target, payload, self._root)
            except FileExistsError:
                raced = safe_read_bytes(target, self._root)
                if raced != payload:
                    raise ImmutableWriteError(
                        "Immutable payload changed during publication."
                    ) from None
                return StoredPayload(target, digest, len(payload), False)
            # safe_write_new_bytes verifies size, identity, and content through the
            # original exclusive created-file handle before it commits.
            return StoredPayload(target, digest, len(payload), True)
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot publish immutable project-local payload.") from exc

    def verify(self, stored: StoredPayload) -> StoredPayload:
        """Re-read and verify one previously published content-addressed payload."""
        if (
            type(stored) is not StoredPayload
            or not isinstance(stored.path, Path)
            or type(stored.content_sha256) is not str
            or type(stored.byte_count) is not int
            or type(stored.created) is not bool
        ):
            raise ImmutableWriteError("Immutable payload identity is invalid.")
        try:
            target = governed_lexical_path(stored.path, self._root)
            relative = target.relative_to(self._base_path)
            parts = relative.parts
            suffix = target.suffix
            if (
                len(parts) != 3
                or parts[0] != "sha256"
                or len(parts[1]) != 2
                or suffix not in _APPROVED_SUFFIXES
                or _SHA256_PATTERN.fullmatch(stored.content_sha256) is None
                or parts[1] != stored.content_sha256[:2]
                or target.name != f"{stored.content_sha256}{suffix}"
                or stored.byte_count < 0
            ):
                raise ImmutableWriteError("Immutable payload identity is invalid.")
            payload = safe_read_bytes(target, self._root)
            digest = hashlib.sha256(payload).hexdigest().upper()
            if digest != stored.content_sha256 or len(payload) != stored.byte_count:
                raise ImmutableWriteError("Immutable payload verification failed.")
            return StoredPayload(target, digest, len(payload), False)
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise ImmutableWriteError("Cannot verify immutable project-local payload.") from exc

    def project_relative_path(self, stored: StoredPayload) -> str:
        """Return the verified payload path in canonical project-relative form."""
        verified = self.verify(stored)
        try:
            return verified.path.relative_to(self._root).as_posix()
        except ValueError as exc:
            raise ImmutableWriteError(
                "Immutable payload path is outside its project root."
            ) from exc

    @contextmanager
    def hold_inventory_with_entries(
        self,
    ) -> Iterator[tuple[tuple[StoredPayload, ...], tuple[GovernedDirectoryEntry, ...]]]:
        """Hold the complete payload namespace and expose its bound entries.

        Directory handles deny write and delete sharing for the duration of the
        context.  Callers may therefore publish a final referencing manifest while
        the exact, fully accounted payload inventory remains stable.
        """
        try:
            with hold_governed_directory_inventory(
                self._base_path,
                self._root,
                recursive=True,
                hold_regular_files=True,
            ) as entries:
                inventory = self._verified_inventory(entries)
                yield inventory, entries
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise ImmutableWriteError(
                "Cannot hold the immutable payload namespace safely."
            ) from exc

    @contextmanager
    def hold_inventory(self) -> Iterator[tuple[StoredPayload, ...]]:
        """Hold and verify the complete immutable payload namespace."""
        with self.hold_inventory_with_entries() as (inventory, _entries):
            yield inventory

    def _verified_inventory(
        self,
        entries: tuple[GovernedDirectoryEntry, ...],
    ) -> tuple[StoredPayload, ...]:
        """Reject every entry outside the generated content-addressed layout."""
        saw_hash_root = False
        payloads: list[StoredPayload] = []
        for entry in entries:
            try:
                relative = entry.path.relative_to(self._base_path)
            except ValueError as exc:
                raise ImmutableWriteError(
                    "Immutable payload inventory escaped its namespace."
                ) from exc
            parts = relative.parts
            if is_reparse_stat(entry.stat_result):
                raise ImmutableWriteError("Immutable payload inventory contains a reparse point.")
            if stat.S_ISDIR(entry.stat_result.st_mode):
                if parts == ("sha256",):
                    saw_hash_root = True
                    continue
                if (
                    len(parts) == 2
                    and parts[0] == "sha256"
                    and len(parts[1]) == 2
                    and all(character in "0123456789ABCDEF" for character in parts[1])
                ):
                    continue
                raise ImmutableWriteError(
                    "Immutable payload inventory contains an unapproved directory."
                )
            if not stat.S_ISREG(entry.stat_result.st_mode) or entry.stat_result.st_nlink != 1:
                raise ImmutableWriteError(
                    "Immutable payload inventory contains a non-unique regular file."
                )
            suffix = entry.path.suffix
            digest = entry.path.stem
            if (
                len(parts) != 3
                or parts[0] != "sha256"
                or suffix not in _APPROVED_SUFFIXES
                or _SHA256_PATTERN.fullmatch(digest) is None
                or parts[1] != digest[:2]
                or entry.name != f"{digest}{suffix}"
            ):
                raise ImmutableWriteError(
                    "Immutable payload inventory contains an unapproved file."
                )
            payload = safe_read_bytes(entry.path, self._root)
            verified = self.verify(
                StoredPayload(
                    path=entry.path,
                    content_sha256=digest,
                    byte_count=len(payload),
                    created=False,
                )
            )
            payloads.append(verified)
        if not saw_hash_root or not payloads:
            raise ImmutableWriteError("Immutable payload inventory is incomplete.")
        return tuple(sorted(payloads, key=lambda item: item.path.as_posix()))


class ImmutableIdentityStore:
    """Create one immutable canonical payload for each caller-supplied identity.

    The identity itself never becomes a filename.  Its SHA-256 digest selects the
    generated path, while the file's bytes retain their independent content digest.
    Reusing an identity with different bytes is an immutable collision.
    """

    def __init__(self, root: Path, base_path: Path) -> None:
        try:
            self._root = validate_project_root(root)
            self._base_path = governed_lexical_path(base_path, self._root)
            inspect_existing_components(self._base_path, self._root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError(
                "Immutable identity store path is outside its governed root."
            ) from exc

    @staticmethod
    def _identity_digest(identity: str) -> str:
        if (
            type(identity) is not str
            or not identity
            or len(identity) > 255
            or identity != identity.strip()
        ):
            raise ImmutableWriteError("Immutable publication identity is invalid.")
        return hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()

    def _target(self, identity: str, suffix: str) -> Path:
        if suffix not in _APPROVED_SUFFIXES:
            raise ImmutableWriteError("Immutable identity payload suffix is not approved.")
        digest = self._identity_digest(identity)
        directory = governed_lexical_path(
            self._base_path / "identity-sha256" / digest[:2],
            self._root,
        )
        return governed_lexical_path(directory / f"{digest}{suffix}", self._root)

    def write(
        self,
        identity: str,
        payload: bytes,
        *,
        suffix: str = ".json",
    ) -> StoredPayload:
        """Create or verify the one canonical byte representation of an identity."""
        stored, transaction = self._stage_uncommitted(
            identity,
            payload,
            suffix=suffix,
        )
        if transaction is None:
            return stored
        try:
            transaction.commit()
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise ImmutableWriteError("Cannot publish immutable project-local identity.") from exc
        return stored

    def _stage_uncommitted(
        self,
        identity: str,
        payload: bytes,
        *,
        suffix: str = ".json",
    ) -> tuple[StoredPayload, _GovernedCreatedFileTransaction | None]:
        """Return a verified identity plus its still-exclusive create transaction."""
        if type(payload) is not bytes:
            raise ImmutableWriteError("Immutable identity payload must be exact bytes.")
        try:
            target = self._target(identity, suffix)
            ensure_governed_directory(target.parent, self._root)
            inspect_existing_components(target.parent, self._root)
            target = governed_lexical_path(target, self._root)
            digest = hashlib.sha256(payload).hexdigest().upper()
            existing = safe_read_bytes(target, self._root, required=False)
            if existing is not None:
                if existing != payload:
                    raise ImmutableWriteError("Immutable publication identity collision detected.")
                return StoredPayload(target, digest, len(payload), False), None
            try:
                transaction = _stage_new_bytes(target, payload, self._root)
            except FileExistsError:
                raced = safe_read_bytes(target, self._root)
                if raced != payload:
                    raise ImmutableWriteError(
                        "Immutable identity changed during publication."
                    ) from None
                return StoredPayload(target, digest, len(payload), False), None
            if (
                transaction.path != target
                or transaction.content_sha256 != digest
                or transaction.byte_count != len(payload)
                or transaction.windows_identity is None
            ):
                failure = ImmutableWriteError("Immutable identity transaction verification failed.")
                try:
                    transaction.rollback()
                except BaseException as cleanup_failure:
                    if not isinstance(cleanup_failure, Exception):
                        cleanup_failure.add_note(
                            "The staged immutable identity also failed structural verification."
                        )
                        raise cleanup_failure from None
                    failure.add_note(
                        "The structurally invalid immutable identity also failed rollback."
                    )
                    raise failure from cleanup_failure
                raise failure
            return StoredPayload(target, digest, len(payload), True), transaction
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot stage immutable project-local identity.") from exc

    def verify(self, identity: str, stored: StoredPayload) -> StoredPayload:
        """Re-read an identity-addressed payload and verify path, hash, and size."""
        if (
            type(stored) is not StoredPayload
            or not isinstance(stored.path, Path)
            or type(stored.content_sha256) is not str
            or type(stored.byte_count) is not int
            or type(stored.created) is not bool
            or _SHA256_PATTERN.fullmatch(stored.content_sha256) is None
            or stored.byte_count < 0
        ):
            raise ImmutableWriteError("Immutable identity payload identity is invalid.")
        try:
            suffix = stored.path.suffix
            expected = self._target(identity, suffix)
            target = governed_lexical_path(stored.path, self._root)
            if target != expected:
                raise ImmutableWriteError("Immutable identity payload path is invalid.")
            payload = safe_read_bytes(target, self._root)
            digest = hashlib.sha256(payload).hexdigest().upper()
            if digest != stored.content_sha256 or len(payload) != stored.byte_count:
                raise ImmutableWriteError("Immutable identity payload verification failed.")
            return StoredPayload(target, digest, len(payload), False)
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise ImmutableWriteError("Cannot verify immutable project-local identity.") from exc
