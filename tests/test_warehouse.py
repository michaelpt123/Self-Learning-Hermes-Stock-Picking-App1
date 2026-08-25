"""Checkpoint 1C warehouse migration, schema, and transaction tests."""

from __future__ import annotations

import os
import stat
from dataclasses import replace
from pathlib import Path
from typing import cast

import duckdb
import pytest

import mrie.warehouse as warehouse_module
from mrie.errors import MigrationError, MigrationStateError, TransactionError, WarehouseError
from mrie.warehouse import (
    MIGRATIONS,
    AppliedMigration,
    Migration,
    _validate_duckdb_location,
    _validate_history,
    _validate_inspection_identity,
    apply_migrations,
    migrate_database,
    open_warehouse,
    read_database_status,
    rollback_database,
    rollback_latest,
    transaction,
)
from tests.support import create_governed_root, skip_windows_symlink_privilege_error


@pytest.fixture
def warehouse_paths(tmp_path: Path) -> tuple[Path, Path]:
    """Return an isolated governed root and its intended DuckDB path."""
    root = create_governed_root(tmp_path / "project")
    database = root / "data/warehouse/mrie.duckdb"
    database.parent.mkdir(parents=True)
    return root, database


def test_foundation_migration_creates_point_in_time_schema(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    assert migrate_database(database, root) == (1,)

    status = read_database_status(database, root)
    assert status.database_path == database
    assert status.current_version == status.latest_version == 1
    assert status.applied_versions == (1,)
    assert status.pending_versions == ()
    assert status.is_current is True

    with open_warehouse(database, root, read_only=True, must_exist=True) as connection:
        tables = {
            (str(row[0]), str(row[1]))
            for row in connection.execute(
                """
                SELECT table_schema, table_name
                FROM information_schema.tables
                WHERE table_schema IN ('mrie_meta', 'mrie_core')
                """
            ).fetchall()
        }
        observation_columns = {
            str(row[0])
            for row in connection.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'mrie_core' AND table_name = 'observations'
                """
            ).fetchall()
        }
        external_access = connection.execute(
            "SELECT current_setting('enable_external_access')"
        ).fetchone()

    assert tables == {
        ("mrie_core", "instrument_versions"),
        ("mrie_core", "observations"),
        ("mrie_core", "run_manifests"),
        ("mrie_core", "source_manifests"),
        ("mrie_meta", "schema_migrations"),
    }
    assert {
        "event_time",
        "availability_time",
        "retrieval_time",
        "effective_time",
        "revision_id",
        "vintage",
        "processing_time",
        "source_manifest_id",
        "transformation_version",
        "run_id",
        "quality_flags",
        "immutable_partition_path",
        "immutable_partition_sha256",
    } <= observation_columns
    assert external_access == (False,)


def test_external_access_lockdown_blocks_reads_attaches_extensions_and_exports(
    warehouse_paths: tuple[Path, Path], tmp_path: Path
) -> None:
    root, database = warehouse_paths
    external_csv = tmp_path / "external.csv"
    external_csv.write_text("value\n1\n", encoding="utf-8")
    external_database = tmp_path / "external.duckdb"
    duckdb.connect(str(external_database)).close()
    blocked_parquet = root / "data/raw/blocked.parquet"
    blocked_parquet.parent.mkdir(parents=True)
    migrate_database(database, root)
    attached_path = str(external_database).replace("'", "''")
    export_path = str(blocked_parquet).replace("'", "''")

    with open_warehouse(database, root, read_only=False, must_exist=True) as connection:
        blocked_operations: tuple[tuple[str, tuple[str, ...] | None], ...] = (
            ("SELECT * FROM read_csv_auto(?)", (str(external_csv),)),
            (f"ATTACH '{attached_path}' AS external_probe", None),
            ("INSTALL httpfs", None),
            ("LOAD httpfs", None),
            (f"COPY (SELECT 1 AS value) TO '{export_path}' (FORMAT PARQUET)", None),
        )
        for statement, parameters in blocked_operations:
            with pytest.raises(duckdb.PermissionException):
                if parameters is None:
                    connection.execute(statement)
                else:
                    connection.execute(statement, parameters)
        with pytest.raises(duckdb.InvalidInputException):
            connection.execute("SET enable_external_access = true")

    assert blocked_parquet.exists() is False


def test_migration_is_idempotent(warehouse_paths: tuple[Path, Path]) -> None:
    root, database = warehouse_paths
    assert migrate_database(database, root) == (1,)
    before = read_database_status(database, root)
    assert migrate_database(database, root) == ()
    after = read_database_status(database, root)
    assert after == before


def test_rollback_and_reapply_are_versioned(warehouse_paths: tuple[Path, Path]) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)

    assert rollback_database(database, root) == 1
    with open_warehouse(database, root, read_only=True, must_exist=True) as connection:
        history_count = connection.execute(
            "SELECT count(*) FROM mrie_meta.schema_migrations"
        ).fetchone()
        core_tables = connection.execute(
            """
            SELECT count(*) FROM information_schema.tables
            WHERE table_schema = 'mrie_core'
            """
        ).fetchone()
    assert history_count == (0,)
    assert core_tables == (0,)

    assert migrate_database(database, root) == (1,)
    assert read_database_status(database, root).is_current is True


def test_failed_migration_rolls_back_schema_and_history(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    broken = (
        Migration(
            1,
            "synthetic_failure",
            "CREATE TABLE should_not_persist(value INTEGER); SELECT * FROM missing_table;",
            "DROP TABLE should_not_persist;",
        ),
    )
    with open_warehouse(database, root, read_only=False, must_exist=False) as connection:
        with pytest.raises(MigrationError, match="failed and was rolled back"):
            apply_migrations(connection, broken)
        history_count = connection.execute(
            "SELECT count(*) FROM mrie_meta.schema_migrations"
        ).fetchone()
        with pytest.raises(MigrationStateError, match="no applied migration"):
            rollback_latest(connection, broken)
        table_count = connection.execute(
            """
            SELECT count(*) FROM information_schema.tables
            WHERE table_name = 'should_not_persist'
            """
        ).fetchone()
    assert history_count == (0,)
    assert table_count == (0,)


def test_transaction_commits_or_rolls_back_as_one_unit(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    with open_warehouse(database, root, read_only=False, must_exist=False) as connection:
        connection.execute("CREATE TABLE transaction_probe(value INTEGER)")
        with (
            pytest.raises(RuntimeError, match="synthetic failure"),
            transaction(connection),
        ):
            connection.execute("INSERT INTO transaction_probe VALUES (1)")
            raise RuntimeError("synthetic failure")
        assert connection.execute("SELECT count(*) FROM transaction_probe").fetchone() == (0,)

        with transaction(connection):
            connection.execute("INSERT INTO transaction_probe VALUES (2)")
        assert connection.execute("SELECT value FROM transaction_probe").fetchone() == (2,)


def test_migration_checksum_drift_fails_closed(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)
    with open_warehouse(database, root, read_only=False, must_exist=True) as connection:
        connection.execute(
            "UPDATE mrie_meta.schema_migrations SET checksum_sha256 = ? WHERE version = 1",
            ("0" * 64,),
        )
    with pytest.raises(MigrationStateError, match="checksum drift"):
        read_database_status(database, root)


@pytest.mark.parametrize(
    "catalog",
    [
        (Migration(2, "wrong_start", "SELECT 1", "SELECT 1"),),
        (Migration(1, "", "SELECT 1", "SELECT 1"),),
        (Migration(1, "empty_down", "SELECT 1", ""),),
        (
            Migration(1, "duplicate", "SELECT 1", "SELECT 1"),
            Migration(1, "duplicate", "SELECT 1", "SELECT 1"),
        ),
        (Migration(1, "empty_sql", "", "SELECT 1"),),
    ],
)
def test_invalid_migration_catalog_is_rejected_before_database_mutation(
    warehouse_paths: tuple[Path, Path],
    catalog: tuple[Migration, ...],
) -> None:
    root, database = warehouse_paths
    with (
        open_warehouse(database, root, read_only=False, must_exist=False) as connection,
        pytest.raises(MigrationStateError),
    ):
        apply_migrations(connection, catalog)
    assert database.is_file()
    with duckdb.connect(str(database), read_only=True) as connection:
        metadata_tables = connection.execute(
            """
            SELECT count(*) FROM information_schema.tables
            WHERE table_schema = 'mrie_meta'
            """
        ).fetchone()
    assert metadata_tables == (0,)


def test_schema_enforces_lineage_flow_taxonomy_and_chronology(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)
    with open_warehouse(database, root, read_only=False, must_exist=True) as connection:
        connection.execute(
            """
            INSERT INTO mrie_core.run_manifests VALUES (
                'run-1', NULL, '2026-08-25T12:00:00Z', NULL, '2026-08-25T12:00:00Z',
                'commit', 'config', ?, 1, 'test', 'STARTED', '{}',
                '2026-08-25T12:00:00Z'
            )
            """,
            ("A" * 64,),
        )
        connection.execute(
            """
            INSERT INTO mrie_core.source_manifests VALUES (
                'source-1', 'synthetic', 'v1', '2026-08-25T12:01:00Z', NULL, NULL,
                ?, 1, '1', NULL, 'run-1', '2026-08-25T12:01:00Z'
            )
            """,
            ("B" * 64,),
        )
        connection.execute(
            """
            INSERT INTO mrie_core.instrument_versions VALUES (
                'instrument-version-1', 'instrument-1', 'TEST', 'Synthetic', 'ETF',
                '2026-08-25T00:00:00Z', NULL, '2026-08-25T12:01:00Z', 'revision-1',
                'source-1', 'run-1', '2026-08-25T12:02:00Z'
            )
            """
        )
        connection.execute(
            """
            INSERT INTO mrie_core.observations VALUES (
                'observation-1', 'instrument-version-1', 'close', 'DEMAND_PROXY',
                100.0, NULL, 'USD', '2026-08-25T10:00:00Z', '2026-08-25T10:01:00Z',
                '2026-08-25T10:02:00Z', NULL, 'revision-1', 'v1',
                '2026-08-25T10:03:00Z', 'source-1', 'transform-v1', 'run-1', '[]',
                NULL, NULL, '2026-08-25T10:03:00Z'
            )
            """
        )
        with pytest.raises(duckdb.ConstraintException):
            connection.execute(
                """
                INSERT INTO mrie_core.observations VALUES (
                    'observation-2', 'instrument-version-1', 'close', 'INSTITUTIONAL_FLOW',
                    101.0, NULL, 'USD', '2026-08-25T10:00:00Z',
                    '2026-08-25T10:03:00Z', '2026-08-25T10:02:00Z', NULL,
                    'revision-2', 'v1', '2026-08-25T10:04:00Z', 'source-1',
                    'transform-v1', 'run-1', '[]', NULL, NULL,
                    '2026-08-25T10:04:00Z'
                )
                """
            )


def test_missing_status_read_does_not_create_database(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    with pytest.raises(WarehouseError, match="does not exist"):
        read_database_status(database, root)
    assert database.exists() is False


def test_warehouse_path_cannot_escape_project_root(
    warehouse_paths: tuple[Path, Path], tmp_path: Path
) -> None:
    root, _ = warehouse_paths
    outside = tmp_path / "outside.duckdb"
    with pytest.raises(WarehouseError, match="outside the governed project boundary"):
        migrate_database(outside, root)
    assert outside.exists() is False


def test_warehouse_rejects_hard_linked_database(
    warehouse_paths: tuple[Path, Path],
) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)
    linked = database.with_name("linked.duckdb")
    os.link(database, linked)
    with pytest.raises(WarehouseError, match="unique regular file"):
        read_database_status(linked, root)


def test_warehouse_rejects_symbolic_link_database(
    warehouse_paths: tuple[Path, Path], tmp_path: Path
) -> None:
    root, database = warehouse_paths
    outside = tmp_path / "external.duckdb"
    duckdb.connect(str(outside)).close()
    try:
        database.symlink_to(outside)
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="file")
    with pytest.raises(WarehouseError, match="outside the governed project boundary"):
        read_database_status(database, root)


def test_warehouse_rejects_ancestor_identity_change_during_open(
    warehouse_paths: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)
    original_inspect = warehouse_module._inspect_warehouse_path
    inspection_count = 0

    def changed_inspection(
        path: Path, inspected_root: Path, *, must_exist: bool
    ) -> warehouse_module._WarehouseInspection:
        nonlocal inspection_count
        inspection = original_inspect(path, inspected_root, must_exist=must_exist)
        inspection_count += 1
        if inspection_count == 2:
            identities = list(inspection.parent_identities)
            device, inode, kind = identities[-1]
            identities[-1] = (device, inode + 1, kind)
            return replace(inspection, parent_identities=tuple(identities))
        return inspection

    monkeypatch.setattr(warehouse_module, "_inspect_warehouse_path", changed_inspection)
    with (
        pytest.raises(WarehouseError, match="ancestor identity changed"),
        open_warehouse(database, root, read_only=True, must_exist=True),
    ):
        pytest.fail("unsafe warehouse connection was yielded")


def test_warehouse_close_failure_is_typed_and_does_not_mask_primary_error(
    warehouse_paths: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, database = warehouse_paths
    migrate_database(database, root)

    class CloseFailureConnection:
        def execute(self, _query: str) -> CloseFailureConnection:
            return self

        def fetchall(self) -> list[tuple[int, str, str]]:
            return [(1, "mrie", str(database))]

        def close(self) -> None:
            raise duckdb.IOException("synthetic close failure")

    monkeypatch.setattr(duckdb, "connect", lambda *args, **kwargs: CloseFailureConnection())
    with (
        pytest.raises(WarehouseError, match="could not be closed safely"),
        open_warehouse(database, root, read_only=True, must_exist=True),
    ):
        pass

    with (
        pytest.raises(RuntimeError, match="primary failure"),
        open_warehouse(database, root, read_only=True, must_exist=True),
    ):
        raise RuntimeError("primary failure")


def test_identity_validation_rejects_path_and_file_replacement() -> None:
    expected = warehouse_module._WarehouseInspection(
        Path("C:/project/data/warehouse/mrie.duckdb"),
        ((1, 2, stat.S_IFDIR),),
        (1, 3, stat.S_IFREG),
    )
    with pytest.raises(WarehouseError, match="path changed"):
        _validate_inspection_identity(
            expected,
            replace(expected, database_path=Path("C:/project/data/warehouse/other.duckdb")),
        )
    with pytest.raises(WarehouseError, match="file identity changed"):
        _validate_inspection_identity(
            expected,
            replace(expected, file_identity=(1, 4, stat.S_IFREG)),
        )


def test_duckdb_location_validation_rejects_bad_catalog_layout_and_path() -> None:
    database = Path("C:/project/data/warehouse/mrie.duckdb")

    class CatalogConnection:
        def __init__(self, rows: list[tuple[object, ...]]) -> None:
            self.rows = rows

        def execute(self, _query: str) -> CatalogConnection:
            return self

        def fetchall(self) -> list[tuple[object, ...]]:
            return self.rows

    malformed = cast(duckdb.DuckDBPyConnection, CatalogConnection([]))
    external = cast(
        duckdb.DuckDBPyConnection,
        CatalogConnection([(1, "mrie", "C:/outside/mrie.duckdb")]),
    )
    with pytest.raises(WarehouseError, match="catalog layout"):
        _validate_duckdb_location(malformed, database)
    with pytest.raises(WarehouseError, match="outside the governed warehouse path"):
        _validate_duckdb_location(external, database)


@pytest.mark.parametrize(
    ("failed_command", "expected"),
    [
        ("BEGIN", "could not begin"),
        ("ROLLBACK", "rollback failed"),
        ("COMMIT", "commit failed"),
    ],
)
def test_transaction_control_failures_are_typed(
    failed_command: str,
    expected: str,
) -> None:
    class TransactionFailureConnection:
        def execute(self, query: str) -> TransactionFailureConnection:
            if query.startswith(failed_command):
                raise duckdb.IOException(f"synthetic {failed_command} failure")
            return self

    connection = cast(duckdb.DuckDBPyConnection, TransactionFailureConnection())
    with (
        pytest.raises(TransactionError, match=expected),
        transaction(connection),
    ):
        if failed_command == "ROLLBACK":
            raise RuntimeError("trigger rollback")


def test_migration_history_rejects_unknown_and_nonprefix_records() -> None:
    valid = AppliedMigration(1, MIGRATIONS[0].name, MIGRATIONS[0].checksum_sha256)
    unknown = AppliedMigration(2, "unknown", "A" * 64)
    renamed = replace(valid, name="renamed")
    with pytest.raises(MigrationStateError, match="unknown migration"):
        _validate_history((valid, unknown), MIGRATIONS)
    with pytest.raises(MigrationStateError, match="not a catalog prefix"):
        _validate_history((renamed,), MIGRATIONS)


def test_governed_migration_catalog_identity_is_stable() -> None:
    assert [(migration.version, migration.name) for migration in MIGRATIONS] == [
        (1, "foundational_point_in_time_schema")
    ]
    assert len(MIGRATIONS[0].checksum_sha256) == 64
