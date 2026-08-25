"""Governed DuckDB warehouse migrations for Checkpoint 1C."""

from __future__ import annotations

import os
import stat
from collections.abc import Iterator, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from typing import Final

import duckdb

from mrie.errors import (
    MigrationError,
    MigrationStateError,
    PathContainmentError,
    TransactionError,
    WarehouseError,
)
from mrie.paths import is_reparse_stat, resolve_project_path

_DUCKDB_CONFIG: Final[dict[str, str | bool | int | float | list[str]]] = {
    "enable_external_access": "false",
    "autoinstall_known_extensions": "false",
    "autoload_known_extensions": "false",
}

_FOUNDATION_UP = """
CREATE SCHEMA mrie_core;

CREATE TABLE mrie_core.run_manifests (
    run_id VARCHAR PRIMARY KEY,
    experiment_id VARCHAR,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    data_cutoff_at TIMESTAMPTZ,
    code_identity VARCHAR NOT NULL,
    configuration_fingerprint VARCHAR NOT NULL,
    dependency_lock_sha256 VARCHAR NOT NULL CHECK (length(dependency_lock_sha256) = 64),
    schema_version INTEGER NOT NULL CHECK (schema_version > 0),
    command_identity VARCHAR NOT NULL,
    status VARCHAR NOT NULL CHECK (status IN ('STARTED', 'COMPLETE', 'FAILED', 'INVALID')),
    validation_summary VARCHAR NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL,
    CHECK (completed_at IS NULL OR completed_at >= started_at)
);

CREATE TABLE mrie_core.source_manifests (
    source_manifest_id VARCHAR PRIMARY KEY,
    source_name VARCHAR NOT NULL,
    source_version VARCHAR,
    retrieval_time TIMESTAMPTZ NOT NULL,
    coverage_start TIMESTAMPTZ,
    coverage_end TIMESTAMPTZ,
    content_sha256 VARCHAR NOT NULL CHECK (length(content_sha256) = 64),
    record_count BIGINT CHECK (record_count IS NULL OR record_count >= 0),
    schema_version VARCHAR NOT NULL,
    licensing_notes VARCHAR,
    run_id VARCHAR NOT NULL REFERENCES mrie_core.run_manifests(run_id),
    created_at TIMESTAMPTZ NOT NULL,
    CHECK (coverage_end IS NULL OR coverage_start IS NULL OR coverage_end >= coverage_start)
);

CREATE TABLE mrie_core.instrument_versions (
    instrument_version_id VARCHAR PRIMARY KEY,
    instrument_id VARCHAR NOT NULL,
    canonical_symbol VARCHAR NOT NULL,
    instrument_name VARCHAR,
    asset_class VARCHAR NOT NULL,
    valid_from TIMESTAMPTZ NOT NULL,
    valid_to TIMESTAMPTZ,
    availability_time TIMESTAMPTZ NOT NULL,
    revision_id VARCHAR NOT NULL,
    source_manifest_id VARCHAR NOT NULL REFERENCES mrie_core.source_manifests(source_manifest_id),
    created_run_id VARCHAR NOT NULL REFERENCES mrie_core.run_manifests(run_id),
    created_at TIMESTAMPTZ NOT NULL,
    UNIQUE (instrument_id, revision_id),
    CHECK (valid_to IS NULL OR valid_to > valid_from),
    CHECK (created_at >= availability_time)
);

CREATE TABLE mrie_core.observations (
    observation_id VARCHAR PRIMARY KEY,
    instrument_version_id VARCHAR NOT NULL
        REFERENCES mrie_core.instrument_versions(instrument_version_id),
    field_name VARCHAR NOT NULL,
    evidence_category VARCHAR NOT NULL
        CHECK (evidence_category IN ('OBSERVED_FLOW', 'ESTIMATED_FLOW', 'DEMAND_PROXY')),
    numeric_value DOUBLE,
    text_value VARCHAR,
    unit VARCHAR NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    availability_time TIMESTAMPTZ NOT NULL,
    retrieval_time TIMESTAMPTZ NOT NULL,
    effective_time TIMESTAMPTZ,
    revision_id VARCHAR NOT NULL,
    vintage VARCHAR,
    processing_time TIMESTAMPTZ NOT NULL,
    source_manifest_id VARCHAR NOT NULL REFERENCES mrie_core.source_manifests(source_manifest_id),
    transformation_version VARCHAR NOT NULL,
    run_id VARCHAR NOT NULL REFERENCES mrie_core.run_manifests(run_id),
    quality_flags VARCHAR NOT NULL DEFAULT '[]',
    immutable_partition_path VARCHAR,
    immutable_partition_sha256 VARCHAR,
    created_at TIMESTAMPTZ NOT NULL,
    UNIQUE (source_manifest_id, instrument_version_id, field_name, event_time, revision_id),
    CHECK ((numeric_value IS NOT NULL) <> (text_value IS NOT NULL)),
    CHECK (availability_time >= event_time),
    CHECK (retrieval_time >= availability_time),
    CHECK (processing_time >= retrieval_time),
    CHECK (created_at >= processing_time),
    CHECK (immutable_partition_sha256 IS NULL OR length(immutable_partition_sha256) = 64)
);
""".strip()

_FOUNDATION_DOWN = """
DROP TABLE mrie_core.observations;
DROP TABLE mrie_core.instrument_versions;
DROP TABLE mrie_core.source_manifests;
DROP TABLE mrie_core.run_manifests;
DROP SCHEMA mrie_core;
""".strip()

_MIGRATION_TABLE_SQL: Final[str] = """
CREATE SCHEMA IF NOT EXISTS mrie_meta;
CREATE TABLE IF NOT EXISTS mrie_meta.schema_migrations (
    version INTEGER PRIMARY KEY CHECK (version > 0),
    name VARCHAR NOT NULL UNIQUE,
    checksum_sha256 VARCHAR NOT NULL CHECK (length(checksum_sha256) = 64),
    applied_at TIMESTAMPTZ NOT NULL,
    execution_ms DOUBLE NOT NULL CHECK (execution_ms >= 0)
);
""".strip()


@dataclass(frozen=True, slots=True)
class Migration:
    """One immutable forward and reverse schema change."""

    version: int
    name: str
    up_sql: str
    down_sql: str

    @property
    def checksum_sha256(self) -> str:
        """Return the exact forward-SQL identity stored in migration history."""
        return sha256(self.up_sql.encode("utf-8")).hexdigest().upper()


@dataclass(frozen=True, slots=True)
class AppliedMigration:
    """One migration-history record read from DuckDB."""

    version: int
    name: str
    checksum_sha256: str


@dataclass(frozen=True, slots=True)
class WarehouseStatus:
    """Stable read-only warehouse migration status."""

    database_path: Path
    current_version: int
    latest_version: int
    applied_versions: tuple[int, ...]
    pending_versions: tuple[int, ...]

    @property
    def is_current(self) -> bool:
        """Return whether every governed migration is applied."""
        return not self.pending_versions and self.current_version == self.latest_version


@dataclass(frozen=True, slots=True)
class _WarehouseInspection:
    """Filesystem identity captured before DuckDB follows the database path."""

    database_path: Path
    parent_identities: tuple[tuple[int, int, int], ...]
    file_identity: tuple[int, int, int] | None


MIGRATIONS: Final[tuple[Migration, ...]] = (
    Migration(1, "foundational_point_in_time_schema", _FOUNDATION_UP, _FOUNDATION_DOWN),
)


def _validate_catalog(migrations: Sequence[Migration]) -> None:
    versions = [migration.version for migration in migrations]
    if versions != list(range(1, len(migrations) + 1)):
        raise MigrationStateError(
            "Migration versions must be unique, ordered, and contiguous from 1."
        )
    names = [migration.name for migration in migrations]
    if any(not name for name in names) or len(names) != len(set(names)):
        raise MigrationStateError("Migration names must be non-empty and unique.")
    if any(
        not migration.up_sql.strip() or not migration.down_sql.strip() for migration in migrations
    ):
        raise MigrationStateError("Every migration requires forward and rollback SQL.")


def _filesystem_identity(value: os.stat_result) -> tuple[int, int, int]:
    return (value.st_dev, value.st_ino, stat.S_IFMT(value.st_mode))


def _inspect_warehouse_path(path: Path, root: Path, *, must_exist: bool) -> _WarehouseInspection:
    """Capture the governed database and ancestor identities without following links."""
    try:
        resolved = resolve_project_path(path, root)
        resolve_project_path(resolved.parent, root, require_exists=True)
    except PathContainmentError as exc:
        raise WarehouseError("Warehouse path is outside the governed project boundary.") from exc

    lexical_root = Path(os.path.abspath(root))
    try:
        relative_parent = resolved.parent.relative_to(lexical_root)
    except ValueError as exc:
        raise WarehouseError("Warehouse path is outside the governed project boundary.") from exc

    current = lexical_root
    parent_identities: list[tuple[int, int, int]] = []
    try:
        for part in (".", *relative_parent.parts):
            if part != ".":
                current /= part
            component_stat = os.lstat(current)
            if is_reparse_stat(component_stat) or not stat.S_ISDIR(component_stat.st_mode):
                raise WarehouseError("Governed warehouse ancestor is not a real directory.")
            parent_identities.append(_filesystem_identity(component_stat))

        path_stat = os.lstat(resolved)
    except FileNotFoundError:
        if must_exist:
            raise WarehouseError("Governed warehouse database does not exist.") from None
        return _WarehouseInspection(resolved, tuple(parent_identities), None)
    except WarehouseError:
        raise
    except OSError as exc:
        raise WarehouseError("Governed warehouse database cannot be inspected.") from exc
    if is_reparse_stat(path_stat) or not stat.S_ISREG(path_stat.st_mode) or path_stat.st_nlink != 1:
        raise WarehouseError("Governed warehouse database is not a unique regular file.")
    return _WarehouseInspection(
        resolved,
        tuple(parent_identities),
        _filesystem_identity(path_stat),
    )


def validate_warehouse_path(path: Path, root: Path, *, must_exist: bool) -> Path:
    """Return a governed warehouse path without permitting a link or root escape."""
    return _inspect_warehouse_path(path, root, must_exist=must_exist).database_path


def _validate_inspection_identity(
    expected: _WarehouseInspection,
    observed: _WarehouseInspection,
) -> None:
    if expected.database_path != observed.database_path:
        raise WarehouseError("Governed warehouse path changed while being opened.")
    if expected.parent_identities != observed.parent_identities:
        raise WarehouseError("Governed warehouse ancestor identity changed while being opened.")
    if expected.file_identity is not None and expected.file_identity != observed.file_identity:
        raise WarehouseError("Governed warehouse file identity changed while being opened.")


def _validate_duckdb_location(
    connection: duckdb.DuckDBPyConnection,
    database_path: Path,
) -> None:
    rows = connection.execute("PRAGMA database_list").fetchall()
    if len(rows) != 1 or len(rows[0]) < 3:
        raise WarehouseError("DuckDB opened an unexpected database catalog layout.")
    opened_path = Path(str(rows[0][2]))
    if os.path.normcase(os.path.abspath(opened_path)) != os.path.normcase(
        os.path.abspath(database_path)
    ):
        raise WarehouseError("DuckDB opened a database outside the governed warehouse path.")


@contextmanager
def open_warehouse(
    path: Path,
    root: Path,
    *,
    read_only: bool,
    must_exist: bool,
) -> Iterator[duckdb.DuckDBPyConnection]:
    """Open only the governed DuckDB file with all external access disabled."""
    initial_inspection = _inspect_warehouse_path(path, root, must_exist=must_exist)
    database_path = initial_inspection.database_path
    connection: duckdb.DuckDBPyConnection | None = None
    primary_failure = False
    try:
        connection = duckdb.connect(
            str(database_path),
            read_only=read_only,
            config=_DUCKDB_CONFIG,
        )
        opened_inspection = _inspect_warehouse_path(database_path, root, must_exist=True)
        _validate_inspection_identity(initial_inspection, opened_inspection)
        _validate_duckdb_location(connection, database_path)
        connection.execute("SET TimeZone = 'UTC'")
        yield connection
        final_inspection = _inspect_warehouse_path(database_path, root, must_exist=True)
        _validate_inspection_identity(opened_inspection, final_inspection)
    except WarehouseError:
        primary_failure = True
        raise
    except duckdb.Error as exc:
        primary_failure = True
        raise WarehouseError("DuckDB warehouse operation failed.") from exc
    except BaseException:
        primary_failure = True
        raise
    finally:
        if connection is not None:
            try:
                connection.close()
            except duckdb.Error as exc:
                if not primary_failure:
                    raise WarehouseError("DuckDB warehouse could not be closed safely.") from exc


@contextmanager
def transaction(connection: duckdb.DuckDBPyConnection) -> Iterator[None]:
    """Commit one unit atomically and roll it back on every failure."""
    try:
        connection.execute("BEGIN TRANSACTION")
    except duckdb.Error as exc:
        raise TransactionError("Warehouse transaction could not begin.") from exc
    try:
        yield
    except BaseException:
        try:
            connection.execute("ROLLBACK")
        except duckdb.Error as rollback_error:
            raise TransactionError("Warehouse transaction rollback failed.") from rollback_error
        raise
    try:
        connection.execute("COMMIT")
    except duckdb.Error as exc:
        with suppress(duckdb.Error):
            connection.execute("ROLLBACK")
        raise TransactionError("Warehouse transaction commit failed.") from exc


def _applied_migrations(connection: duckdb.DuckDBPyConnection) -> tuple[AppliedMigration, ...]:
    try:
        rows = connection.execute(
            """
            SELECT version, name, checksum_sha256
            FROM mrie_meta.schema_migrations
            ORDER BY version
            """
        ).fetchall()
    except duckdb.Error as exc:
        raise MigrationStateError("Warehouse migration history is unavailable.") from exc
    return tuple(AppliedMigration(int(row[0]), str(row[1]), str(row[2])) for row in rows)


def _validate_history(
    applied: Sequence[AppliedMigration],
    migrations: Sequence[Migration],
) -> None:
    if len(applied) > len(migrations):
        raise MigrationStateError("Warehouse contains an unknown migration version.")
    for index, record in enumerate(applied):
        expected = migrations[index]
        if record.version != expected.version or record.name != expected.name:
            raise MigrationStateError("Warehouse migration history is not a catalog prefix.")
        if record.checksum_sha256 != expected.checksum_sha256:
            raise MigrationStateError("Warehouse migration checksum drift was detected.")


def apply_migrations(
    connection: duckdb.DuckDBPyConnection,
    migrations: Sequence[Migration] = MIGRATIONS,
) -> tuple[int, ...]:
    """Apply every pending migration in its own atomic transaction."""
    _validate_catalog(migrations)
    try:
        with transaction(connection):
            connection.execute(_MIGRATION_TABLE_SQL)
    except (duckdb.Error, TransactionError) as exc:
        raise MigrationError("Migration metadata bootstrap failed.") from exc

    applied = _applied_migrations(connection)
    _validate_history(applied, migrations)
    applied_versions: list[int] = []
    for migration in migrations[len(applied) :]:
        started = perf_counter()
        try:
            with transaction(connection):
                connection.execute(migration.up_sql)
                elapsed_ms = (perf_counter() - started) * 1000.0
                connection.execute(
                    """
                    INSERT INTO mrie_meta.schema_migrations
                        (version, name, checksum_sha256, applied_at, execution_ms)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        migration.version,
                        migration.name,
                        migration.checksum_sha256,
                        datetime.now(UTC),
                        elapsed_ms,
                    ),
                )
        except (duckdb.Error, TransactionError) as exc:
            raise MigrationError(
                f"Migration {migration.version} failed and was rolled back."
            ) from exc
        applied_versions.append(migration.version)
    return tuple(applied_versions)


def rollback_latest(
    connection: duckdb.DuckDBPyConnection,
    migrations: Sequence[Migration] = MIGRATIONS,
) -> int:
    """Atomically roll back only the latest applied governed migration."""
    _validate_catalog(migrations)
    applied = _applied_migrations(connection)
    _validate_history(applied, migrations)
    if not applied:
        raise MigrationStateError("Warehouse has no applied migration to roll back.")
    migration = migrations[len(applied) - 1]
    try:
        with transaction(connection):
            connection.execute(migration.down_sql)
            connection.execute(
                "DELETE FROM mrie_meta.schema_migrations WHERE version = ?",
                (migration.version,),
            )
    except (duckdb.Error, TransactionError) as exc:
        raise MigrationError(f"Rollback of migration {migration.version} failed.") from exc
    return migration.version


def warehouse_status(
    connection: duckdb.DuckDBPyConnection,
    database_path: Path,
    migrations: Sequence[Migration] = MIGRATIONS,
) -> WarehouseStatus:
    """Return read-only, checksum-validated migration status."""
    _validate_catalog(migrations)
    applied = _applied_migrations(connection)
    _validate_history(applied, migrations)
    applied_versions = tuple(record.version for record in applied)
    pending_versions = tuple(migration.version for migration in migrations[len(applied) :])
    return WarehouseStatus(
        database_path=database_path,
        current_version=applied_versions[-1] if applied_versions else 0,
        latest_version=migrations[-1].version if migrations else 0,
        applied_versions=applied_versions,
        pending_versions=pending_versions,
    )


def migrate_database(path: Path, root: Path) -> tuple[int, ...]:
    """Create or advance the governed project-local warehouse."""
    with open_warehouse(path, root, read_only=False, must_exist=False) as connection:
        return apply_migrations(connection)


def read_database_status(path: Path, root: Path) -> WarehouseStatus:
    """Read migration status without creating or mutating the database."""
    database_path = validate_warehouse_path(path, root, must_exist=True)
    with open_warehouse(database_path, root, read_only=True, must_exist=True) as connection:
        return warehouse_status(connection, database_path)


def rollback_database(path: Path, root: Path) -> int:
    """Roll back the latest migration; intended for governed tests and recovery workflows."""
    with open_warehouse(path, root, read_only=False, must_exist=True) as connection:
        return rollback_latest(connection)
