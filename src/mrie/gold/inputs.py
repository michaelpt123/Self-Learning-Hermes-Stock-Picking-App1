"""Verified silver inputs for the Phase 4 baseline (silver only; never raw, private, or network)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from mrie.errors import GovernedFileError, MrieError, PathContainmentError
from mrie.gold.policy import Phase4Policy
from mrie.paths import resolve_project_path, safe_read_bytes
from mrie.silver.manifests import (
    ADMISSION_LABELS,
    MANIFEST_DIRECTORY_NAME,
    SNAPSHOT_MANIFEST_NAME,
    SilverSnapshotManifest,
    load_silver_snapshot_manifest,
)
from mrie.silver.normalize import read_observation_table
from mrie.silver.publish import verify_silver_snapshot


class GoldInputError(MrieError):
    """Raised when silver inputs cannot support the frozen policy."""


@dataclass(frozen=True, slots=True)
class GoldInputs:
    """Session-aligned adjusted closes and volumes for every policy instrument."""

    silver_snapshot_id: str
    silver_manifest: SilverSnapshotManifest
    silver_manifest_sha256: str
    session_dates: tuple[date, ...]
    prices: dict[str, tuple[float, ...]]
    volumes: dict[str, tuple[float, ...]]
    max_availability_time: datetime


def _rows_for(root: Path, manifest: SilverSnapshotManifest) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for partition in manifest.partitions:
        try:
            path = resolve_project_path(partition.path, root, require_exists=True)
            payload = safe_read_bytes(path, root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise GoldInputError(f"Silver partition {partition.path} could not be read.") from exc
        table = read_observation_table(payload)
        rows.extend(table.to_pylist())
    return rows


def load_gold_inputs(
    root: Path,
    silver_path: Path,
    silver_snapshot_id: str,
    policy: Phase4Policy,
) -> GoldInputs:
    """Verify the silver snapshot against its manifest and the policy, then pivot its fields."""
    verification = verify_silver_snapshot(root, silver_path, silver_snapshot_id)
    if verification.status != "PASS":
        raise GoldInputError(
            f"Silver snapshot {silver_snapshot_id} failed verification: "
            + "; ".join(verification.findings)
        )
    directory = resolve_project_path(silver_path, root) / silver_snapshot_id
    manifest, manifest_sha256 = load_silver_snapshot_manifest(
        directory / MANIFEST_DIRECTORY_NAME / SNAPSHOT_MANIFEST_NAME, root
    )
    if manifest.parent_snapshot_id != policy.inputs.raw_snapshot_id:
        raise GoldInputError("The silver snapshot's parent is not the policy's raw snapshot.")
    if manifest.parent_snapshot_manifest_sha256 != policy.inputs.raw_snapshot_manifest_sha256:
        raise GoldInputError("The silver snapshot's parent manifest hash differs from the policy.")
    if manifest.transformation_version != policy.inputs.silver_transformation_version:
        raise GoldInputError("The silver transformation version differs from the policy.")
    if manifest.admission_labels != policy.inputs.admission_labels:
        raise GoldInputError("The silver admission labels differ from the policy.")

    prices: dict[str, dict[date, float]] = {}
    volumes: dict[str, dict[date, float]] = {}
    session_dates: set[date] = set()
    for row in _rows_for(root, manifest):
        field_name = row["field_name"]
        symbol = str(row["symbol"])
        session_date = row["session_date"]
        if type(session_date) is not date:
            raise GoldInputError("Silver session dates must be exact dates.")
        flags = row["quality_flags"]
        if not isinstance(flags, list) or [str(flag) for flag in flags] != list(ADMISSION_LABELS):
            raise GoldInputError(f"A silver record for {symbol} lacks the admission labels.")
        value = row["numeric_value"]
        if type(value) is not float:
            raise GoldInputError(f"A silver record for {symbol} has a non-numeric value.")
        if field_name == policy.inputs.price_field:
            if row["price_basis"] != policy.inputs.price_basis:
                raise GoldInputError(f"A silver price record for {symbol} has the wrong basis.")
            target = prices.setdefault(symbol, {})
        elif field_name == policy.inputs.volume_field:
            target = volumes.setdefault(symbol, {})
        else:
            continue
        if session_date in target:
            raise GoldInputError(f"Duplicate silver {field_name} for {symbol} on {session_date}.")
        target[session_date] = value
        session_dates.add(session_date)

    ordered_dates = tuple(sorted(session_dates))
    if not ordered_dates:
        raise GoldInputError("The silver snapshot contains no policy input fields.")
    if len(ordered_dates) != policy.calendar.session_count:
        raise GoldInputError(
            f"The silver snapshot has {len(ordered_dates)} sessions; the policy fixes "
            f"{policy.calendar.session_count}."
        )
    if (
        ordered_dates[0].isoformat() != policy.calendar.first_session
        or ordered_dates[-1].isoformat() != policy.calendar.last_session
    ):
        raise GoldInputError("The silver session window differs from the policy calendar.")
    price_series: dict[str, tuple[float, ...]] = {}
    volume_series: dict[str, tuple[float, ...]] = {}
    for symbol in policy.all_symbols:
        symbol_prices = prices.get(symbol)
        symbol_volumes = volumes.get(symbol)
        if symbol_prices is None or symbol_volumes is None:
            raise GoldInputError(f"Instrument {symbol} is missing from the silver snapshot.")
        if set(symbol_prices) != session_dates or set(symbol_volumes) != session_dates:
            raise GoldInputError(f"Instrument {symbol} is not aligned with every session.")
        price_series[symbol] = tuple(symbol_prices[day] for day in ordered_dates)
        volume_series[symbol] = tuple(symbol_volumes[day] for day in ordered_dates)
    max_availability = max(
        partition.max_availability_time for partition in manifest.partitions
    ).astimezone(UTC)
    return GoldInputs(
        silver_snapshot_id=silver_snapshot_id,
        silver_manifest=manifest,
        silver_manifest_sha256=manifest_sha256,
        session_dates=ordered_dates,
        prices=price_series,
        volumes=volume_series,
        max_availability_time=max_availability,
    )
