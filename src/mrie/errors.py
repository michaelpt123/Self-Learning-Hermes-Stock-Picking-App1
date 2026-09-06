"""Narrow exception hierarchy for the MRIE engineering foundation."""


class MrieError(Exception):
    """Base class for expected MRIE failures."""


class ProjectRootError(MrieError):
    """Raised when the governed project root cannot be established safely."""


class PathContainmentError(MrieError):
    """Raised when a path is outside the governed project root."""


class ReparsePointError(PathContainmentError):
    """Raised when a symlink, junction, or other reparse point is encountered."""


class GovernedFileError(PathContainmentError):
    """Raised when a governed project file cannot be read safely."""


class GovernedHandleReleaseError(GovernedFileError):
    """Raised only when retained native handles fail to release cleanly."""


class SettingsError(MrieError):
    """Raised when governed configuration cannot be loaded or validated."""


class LoggingConfigurationError(MrieError):
    """Raised when project-local logging cannot be configured safely."""


class DoctorError(MrieError):
    """Raised when the diagnostic runner cannot produce a report."""


class WarehouseError(MrieError):
    """Raised when the governed DuckDB warehouse cannot be used safely."""


class MigrationError(WarehouseError):
    """Raised when a versioned warehouse migration cannot complete atomically."""


class MigrationStateError(MigrationError):
    """Raised when recorded migration history does not match the governed catalog."""


class TransactionError(WarehouseError):
    """Raised when a warehouse transaction cannot begin, commit, or roll back."""


class SourceError(MrieError):
    """Base class for governed source-adapter failures."""


class SourceConfigurationError(SourceError):
    """Raised when source configuration or mapping is invalid."""


class SourceAccessNotAuthorizedError(SourceError):
    """Raised when a caller attempts live source access outside its checkpoint."""


class SourceRequestError(SourceError):
    """Raised when a bounded provider request fails safely."""


class SourceRetryExhaustedError(SourceRequestError):
    """Raised after retryable provider failures exhaust the bounded policy."""


class SourceResponseError(SourceError):
    """Raised when a source response cannot be accepted."""


class SourcePartialResponseError(SourceResponseError):
    """Raised when a partial response cannot be published as complete."""


class SourceSchemaError(SourceResponseError):
    """Raised when a source-aligned payload violates its versioned schema."""


class SourcePaginationError(SourceResponseError):
    """Raised when pagination is incomplete, repeated, or nondeterministic."""


class ImmutableWriteError(SourceError):
    """Raised when immutable project-local source content cannot be stored safely."""


class SilverError(MrieError):
    """Base class for governed silver-normalization failures."""


class SilverEvidenceError(SilverError):
    """Raised when admitted raw evidence cannot be loaded, verified, or aligned."""


class SilverPublicationError(SilverError):
    """Raised when a silver snapshot cannot be published create-once."""
