"""Content-addressed immutable storage for source-aligned bytes."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from mrie.errors import GovernedFileError, ImmutableWriteError, PathContainmentError
from mrie.paths import (
    ensure_governed_directory,
    governed_lexical_path,
    inspect_existing_components,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)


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

    def write(self, payload: bytes, *, suffix: str = ".json") -> StoredPayload:
        """Create or verify one content-addressed payload without overwriting."""
        if suffix not in {".json", ".bin"}:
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
            verified = safe_read_bytes(target, self._root)
            if verified != payload:
                raise ImmutableWriteError("Immutable payload verification failed.")
            return StoredPayload(target, digest, len(payload), True)
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot publish immutable project-local payload.") from exc
