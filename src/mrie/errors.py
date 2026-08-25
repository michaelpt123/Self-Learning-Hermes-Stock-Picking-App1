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
