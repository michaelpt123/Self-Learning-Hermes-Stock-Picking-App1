"""Raw-evidence verification tests (ADR 0011 Decision 6, stage 1)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import cast

import pytest
from typer.testing import CliRunner

import mrie.sources.verification as verification_module
from mrie.cli import app
from mrie.doctor import _raw_inventory_check, collect_checks
from mrie.errors import GovernedFileError, ImmutableWriteError
from mrie.paths import (
    AUTHORIZED_ROOT,
    GovernedDirectoryEntry,
)
from mrie.paths import (
    safe_read_bytes as governed_read_bytes,
)
from mrie.paths import (
    safe_write_new_bytes as governed_write_new_bytes,
)
from mrie.settings import Settings
from mrie.settings import load_settings as load_project_settings
from mrie.sources.verification import (
    ADMITTED_RAW_BASELINE_ID,
    ADMITTED_RAW_INVENTORY,
    ADMITTED_RAW_SNAPSHOT_ID,
    AGGREGATE_RULE,
    ActiveRawInventoryIndex,
    RawInventoryActivationGeneration,
    RawInventoryEntry,
    RawInventoryFileIdentity,
    RawInventoryManifestReference,
    RawInventoryReport,
    RawUnionInventoryManifest,
    RawVintageInventoryManifest,
    RecordedRawInventory,
    aggregate_digest,
    build_raw_union_inventory,
    build_raw_vintage_inventory,
    canonical_active_raw_inventory_bytes,
    canonical_raw_inventory_activation_bytes,
    canonical_raw_inventory_manifest_bytes,
    inventory_raw_tree,
    load_versioned_raw_inventory,
    publish_versioned_raw_inventory,
    raw_inventory_file_identities,
    raw_inventory_manifest_sha256,
    render_verification,
    verify_current_raw_inventory,
    verify_raw_inventory,
    verify_versioned_raw_inventory,
)
from tests.support import create_governed_root, skip_windows_symlink_privilege_error

RUNNER = CliRunner()
REAL_RAW = AUTHORIZED_ROOT / "data" / "raw" / "yahoo"
SYNTHETIC_SNAPSHOT_ID = "synthetic-snapshot-v1"
SYNTHETIC_INVENTORY_PATH = Path("data/manifests/raw-inventory")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def _snapshot_path(raw: Path, snapshot_id: str, *, child: bool = False) -> Path:
    digest = _sha256(snapshot_id.encode("utf-8"))
    kind = "child-snapshots" if child else "snapshots"
    return raw / "manifests" / kind / "identity-sha256" / digest[:2] / f"{digest}.json"


def _snapshot_bytes(snapshot_id: str, *, child: bool = False) -> bytes:
    return json.dumps(
        {
            "publication_status": "COMPLETE",
            "schema_version": (
                "mrie.snapshot_manifest.v2" if child else "mrie.snapshot_manifest.v1"
            ),
            "snapshot_id": snapshot_id,
        },
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _expected_for(root: Path, raw: Path, snapshot_file: Path, marker: Path) -> RecordedRawInventory:
    files = sorted(p for p in raw.rglob("*") if p.is_file())
    lines: list[str] = []
    total = 0
    for file in sorted(files, key=lambda p: p.relative_to(root).as_posix()):
        data = file.read_bytes()
        total += len(data)
        lines.append(f"{_sha256(data)}  {len(data)}  {file.relative_to(root).as_posix()}\n")
    return RecordedRawInventory(
        file_count=len(files),
        byte_total=total,
        aggregate_sha256=_sha256("".join(lines).encode("utf-8")),
        snapshot_manifest_sha256=_sha256(snapshot_file.read_bytes()),
        attempt_marker_name=marker.name,
        attempt_marker_sha256=_sha256(marker.read_bytes()),
    )


@pytest.fixture
def raw_root(tmp_path: Path) -> tuple[Path, Path, RecordedRawInventory]:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    raw = root / "data" / "raw" / "yahoo"
    (raw / "responses" / "sha256" / "0A").mkdir(parents=True)
    (raw / "responses" / "sha256" / "0A" / "0AFEED.json").write_bytes(b'{"chart": 1}\n')
    (raw / "responses" / "sha256" / "B2").mkdir(parents=True)
    (raw / "responses" / "sha256" / "B2" / "B2C0.json").write_bytes(b'{"chart": 2}\n')
    snapshot_file = _snapshot_path(raw, SYNTHETIC_SNAPSHOT_ID)
    snapshot_file.parent.mkdir(parents=True)
    snapshot_file.write_bytes(_snapshot_bytes(SYNTHETIC_SNAPSHOT_ID))
    (raw / "manifests" / "runs" / "identity-sha256" / "22").mkdir(parents=True)
    (raw / "manifests" / "runs" / "identity-sha256" / "22" / "22CD.json").write_bytes(
        b'{"run": 1}\n'
    )
    marker = raw / "checkpoint3b-initial-backfill-attempt.json"
    marker.write_bytes(b'{"consumed": true}\n')
    return root, raw, _expected_for(root, raw, snapshot_file, marker)


def _mark_live_test_root(root: Path) -> None:
    (root / "AGENTS.md").write_text("# Test marker\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    (root / "docs/ARCHITECTURE_BLUEPRINT.md").write_text(
        "# Test blueprint\n",
        encoding="utf-8",
    )


def _publish_synthetic_baseline(
    root: Path,
    raw: Path,
) -> tuple[RawVintageInventoryManifest, RawUnionInventoryManifest]:
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    baseline = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v1",
        vintages=(baseline,),
    )
    published = publish_versioned_raw_inventory(
        root,
        SYNTHETIC_INVENTORY_PATH,
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline,),
        union=union,
    )
    assert published.activation_generation == 1
    return baseline, union


def _write_synthetic_child_vintage(
    root: Path,
    raw: Path,
    ordinal: int,
) -> RawVintageInventoryManifest:
    snapshot_id = f"synthetic-child-snapshot-v{ordinal}"
    snapshot_path = _snapshot_path(raw, snapshot_id, child=True)
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_bytes(_snapshot_bytes(snapshot_id, child=True))
    payload_path = raw / "responses" / f"synthetic-child-v{ordinal}.json"
    payload_path.parent.mkdir(parents=True, exist_ok=True)
    payload_path.write_bytes(
        json.dumps({"chart": ordinal}, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    entries = tuple(
        RawInventoryFileIdentity(
            relative_path=path.relative_to(root).as_posix(),
            byte_count=len(path.read_bytes()),
            sha256=_sha256(path.read_bytes()),
        )
        for path in sorted((snapshot_path, payload_path), key=lambda item: item.as_posix())
    )
    return build_raw_vintage_inventory(
        inventory_id=f"synthetic-child-inventory-v{ordinal}",
        snapshot_id=snapshot_id,
        snapshot_manifest_sha256=_sha256(snapshot_path.read_bytes()),
        entries=entries,
    )


def _publish_synthetic_union(
    root: Path,
    raw: Path,
    vintages: tuple[RawVintageInventoryManifest, ...],
    ordinal: int,
) -> tuple[RawUnionInventoryManifest, verification_module.PublishedRawInventorySet]:
    union = build_raw_union_inventory(
        union_inventory_id=f"synthetic-union-v{ordinal}",
        vintages=vintages,
    )
    published = publish_versioned_raw_inventory(
        root,
        SYNTHETIC_INVENTORY_PATH,
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=vintages,
        union=union,
    )
    return union, published


def test_admitted_inventory_constants_match_the_governance_record() -> None:
    assert ADMITTED_RAW_INVENTORY.file_count == 62
    assert ADMITTED_RAW_INVENTORY.byte_total == 918_622
    assert ADMITTED_RAW_INVENTORY.aggregate_sha256 == (
        "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B"
    )
    assert ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256.startswith("4CD1702F")
    assert ADMITTED_RAW_INVENTORY.attempt_marker_sha256.startswith("A5F2CF62")
    assert AGGREGATE_RULE == "path-sorted-upper"
    assert ADMITTED_RAW_BASELINE_ID.startswith("raw-inventory-snapshot-c3b-")
    assert ADMITTED_RAW_SNAPSHOT_ID.startswith("snapshot-c3b-")


def test_versioned_inventory_accepts_manifested_child_and_rejects_extra_or_tamper(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _legacy_expected = raw_root
    baseline_entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    baseline = build_raw_vintage_inventory(
        inventory_id=ADMITTED_RAW_BASELINE_ID,
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=next(
            entry.sha256
            for entry in baseline_entries
            if "/manifests/snapshots/" in f"/{entry.relative_path}"
        ),
        entries=raw_inventory_file_identities(baseline_entries),
    )

    child_payload = raw / "responses" / "sha256" / "C3" / "C3D0.json"
    child_payload.parent.mkdir(parents=True)
    child_payload.write_bytes(b'{"chart": 3}\n')
    child_snapshot_id = "snapshot-child-v1"
    child_snapshot = _snapshot_path(raw, child_snapshot_id, child=True)
    child_snapshot.parent.mkdir(parents=True)
    child_snapshot.write_bytes(_snapshot_bytes(child_snapshot_id, child=True))
    child_entries = tuple(
        RawInventoryFileIdentity(
            path.relative_to(root).as_posix(),
            len(path.read_bytes()),
            _sha256(path.read_bytes()),
        )
        for path in sorted((child_snapshot, child_payload), key=lambda item: item.as_posix())
    )
    child = build_raw_vintage_inventory(
        inventory_id="raw-inventory-child-v1",
        snapshot_id=child_snapshot_id,
        snapshot_manifest_sha256=_sha256(child_snapshot.read_bytes()),
        entries=child_entries,
    )
    union = build_raw_union_inventory(
        union_inventory_id="raw-inventory-union-v2",
        vintages=(child, baseline),
    )

    report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(baseline, child),
        union=union,
    )
    assert report.status == "PASS"
    assert report.file_count == baseline.file_count + child.file_count
    assert report.findings == ()
    report_payload = json.loads(report.to_json())
    assert report_payload["union_inventory_id"] == "raw-inventory-union-v2"
    assert report_payload["status"] == "PASS"
    rendered = render_verification(report)
    assert "MRIE evidence verify: PASS" in rendered
    assert "Active union inventory: raw-inventory-union-v2" in rendered
    assert "recorded" not in rendered
    assert json.loads(canonical_raw_inventory_manifest_bytes(union))["schema_version"] == (
        "mrie.raw_union_inventory.v1"
    )
    assert len(raw_inventory_manifest_sha256(union)) == 64

    unmanifested = raw / "unmanifested.json"
    unmanifested.write_bytes(b"{}\n")
    extra_report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(baseline, child),
        union=union,
    )
    assert extra_report.status == "FAIL"
    assert any("Unmanifested raw file refused" in finding for finding in extra_report.findings)
    unmanifested.unlink()

    child_payload.write_bytes(b'{"chart": 9}\n')
    tamper_report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(baseline, child),
        union=union,
    )
    assert tamper_report.status == "FAIL"
    assert any("file identity changed" in finding for finding in tamper_report.findings)


def test_versioned_inventory_models_refuse_conflicts_forgery_and_bad_references(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    entries, _findings = inventory_raw_tree(root, raw)
    identities = raw_inventory_file_identities(entries)
    baseline = build_raw_vintage_inventory(
        inventory_id="baseline-v1",
        snapshot_id="snapshot-baseline-v1",
        snapshot_manifest_sha256="A" * 64,
        entries=identities,
    )
    conflict = build_raw_vintage_inventory(
        inventory_id="child-v1",
        snapshot_id="snapshot-child-v1",
        snapshot_manifest_sha256="B" * 64,
        entries=(
            RawInventoryFileIdentity(
                identities[0].relative_path,
                identities[0].byte_count + 1,
                "C" * 64,
            ),
        ),
    )
    with pytest.raises(ValueError, match="disagree"):
        build_raw_union_inventory(
            union_inventory_id="union-v1",
            vintages=(baseline, conflict),
        )
    with pytest.raises(ValueError, match="uppercase"):
        RawInventoryFileIdentity("data/raw/yahoo/x.json", 1, "a" * 64)
    with pytest.raises(ValueError, match="canonical"):
        RawInventoryFileIdentity("data/raw/../private/x.json", 1, "A" * 64)

    union = build_raw_union_inventory(union_inventory_id="union-v1", vintages=(baseline,))
    forged_reference = RawUnionInventoryManifest(
        union_inventory_id=union.union_inventory_id,
        vintage_manifests=(
            union.vintage_manifests[0].__class__(
                inventory_id=baseline.inventory_id,
                manifest_sha256="D" * 64,
            ),
        ),
        entries=union.entries,
        file_count=union.file_count,
        byte_total=union.byte_total,
        aggregate_sha256=union.aggregate_sha256,
    )
    report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(baseline,),
        union=forged_reference,
    )
    assert report.status == "FAIL"
    assert any("references do not reconcile" in finding for finding in report.findings)
    assert any("snapshot manifest path" in finding for finding in report.findings)

    forged = RawVintageInventoryManifest(
        inventory_id=baseline.inventory_id,
        snapshot_id=baseline.snapshot_id,
        snapshot_manifest_sha256=baseline.snapshot_manifest_sha256,
        entries=baseline.entries,
        file_count=baseline.file_count,
        byte_total=baseline.byte_total,
        aggregate_sha256=baseline.aggregate_sha256,
    )
    object.__setattr__(forged, "byte_total", forged.byte_total + 1)
    with pytest.raises(ValueError, match="byte total"):
        canonical_raw_inventory_manifest_bytes(forged)


@pytest.mark.parametrize("mismatch", ["snapshot_id", "snapshot_hash"])
def test_versioned_inventory_binds_exact_snapshot_identity_path_content_and_hash(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    mismatch: str,
) -> None:
    root, raw, _expected = raw_root
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    vintage = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id=(
            "different-snapshot-v1" if mismatch == "snapshot_id" else SYNTHETIC_SNAPSHOT_ID
        ),
        snapshot_manifest_sha256=(
            "A" * 64 if mismatch == "snapshot_hash" else snapshot_entry.sha256
        ),
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id=f"synthetic-union-{mismatch}",
        vintages=(vintage,),
    )
    report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(vintage,),
        union=union,
    )
    assert report.status == "FAIL"
    if mismatch == "snapshot_id":
        assert any("snapshot manifest path" in finding for finding in report.findings)
    else:
        assert any("snapshot manifest hash" in finding for finding in report.findings)


def test_versioned_inventory_publishes_content_then_active_index_and_loads_for_doctor(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, legacy_expected = raw_root
    # Before an active versioned index exists, the exact legacy behavior controls.
    legacy_report = verify_current_raw_inventory(
        root,
        raw,
        legacy_expected=legacy_expected,
    )
    assert isinstance(legacy_report, RawInventoryReport)
    assert legacy_report.status == "PASS"
    assert load_versioned_raw_inventory(root, Path("data/manifests/raw-inventory")) is None

    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    vintage = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id="synthetic-snapshot-v1",
        snapshot_manifest_sha256=next(
            entry.sha256
            for entry in entries
            if "/manifests/snapshots/" in f"/{entry.relative_path}"
        ),
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v1",
        vintages=(vintage,),
    )
    published = publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(vintage,),
        union=union,
    )
    assert published.active_index_path.name == "active.json"
    assert published.active_index_path.is_file()
    assert published.union_manifest_path.is_file()
    assert all(path.is_file() for path in published.vintage_manifest_paths)
    loaded = load_versioned_raw_inventory(root, Path("data/manifests/raw-inventory"))
    assert loaded == ((vintage,), union)
    report = verify_current_raw_inventory(root, raw, legacy_expected=legacy_expected)
    assert report.status == "PASS"

    # Exact re-publication is idempotent; a new generation must add a vintage.
    repeated = publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(vintage,),
        union=union,
    )
    assert repeated == published
    changed = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v2",
        vintages=(vintage,),
    )
    with pytest.raises(ValueError, match="strictly extend"):
        publish_versioned_raw_inventory(
            root,
            Path("data/manifests/raw-inventory"),
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(vintage,),
            union=changed,
        )


def test_persistent_versioned_inventory_rejects_raw_location_and_manifest_tamper(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    entries, _findings = inventory_raw_tree(root, raw)
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    vintage = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v1",
        vintages=(vintage,),
    )
    with pytest.raises(ValueError, match="exact governed manifest destination"):
        publish_versioned_raw_inventory(
            root,
            Path("data/raw/yahoo/inventory-manifests"),
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(vintage,),
            union=union,
        )
    published = publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(vintage,),
        union=union,
    )
    published.union_manifest_path.write_bytes(b"{}")
    with pytest.raises(Exception, match=r"hash|changed|verification|reconcile"):
        load_versioned_raw_inventory(root, Path("data/manifests/raw-inventory"))


def test_activation_reverifies_actual_tree_immediately_before_active_pointer(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, _expected = raw_root
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    vintage = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v1",
        vintages=(vintage,),
    )
    real_publish = verification_module._publish_exact_bytes
    injected = False

    def publish_then_inject(path: Path, payload: bytes, governed_root: Path) -> None:
        nonlocal injected
        real_publish(path, payload, governed_root)
        if not injected and "unions" in path.parts:
            injected = True
            (raw / "foreign-before-active.json").write_bytes(b"{}\n")

    monkeypatch.setattr(verification_module, "_publish_exact_bytes", publish_then_inject)
    with pytest.raises(ValueError, match="activation verification"):
        publish_versioned_raw_inventory(
            root,
            Path("data/manifests/raw-inventory"),
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(vintage,),
            union=union,
        )

    assert injected is True
    assert not (root / "data/manifests/raw-inventory/active.json").exists()


def test_synthetic_versioned_inventory_rejects_hard_link_for_read_and_activation(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    tmp_path: Path,
) -> None:
    root, raw, _expected = raw_root
    baseline, union = _publish_synthetic_baseline(root, raw)
    target = raw / "responses" / "sha256" / "0A" / "0AFEED.json"
    os.link(target, tmp_path / "synthetic-alias.json")

    report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(baseline,),
        union=union,
    )
    assert report.status == "FAIL"
    assert report.warnings == ()
    assert any("Non-admitted raw evidence" in finding for finding in report.findings)
    assert verify_current_raw_inventory(root, raw).status == "FAIL"

    with pytest.raises(
        (ValueError, GovernedFileError),
        match=r"activation verification|unique regular file",
    ):
        publish_versioned_raw_inventory(
            root,
            SYNTHETIC_INVENTORY_PATH,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline,),
            union=union,
        )


def test_exact_admitted_baseline_retains_narrow_link_count_warning_compatibility(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, expected = raw_root
    _mark_live_test_root(root)
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    baseline = build_raw_vintage_inventory(
        inventory_id="test-admitted-baseline",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=expected.snapshot_manifest_sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="test-admitted-union",
        vintages=(baseline,),
    )
    monkeypatch.setattr(
        verification_module,
        "ADMITTED_RAW_BASELINE_ID",
        baseline.inventory_id,
    )
    monkeypatch.setattr(
        verification_module,
        "ADMITTED_RAW_SNAPSHOT_ID",
        baseline.snapshot_id,
    )
    monkeypatch.setattr(verification_module, "ADMITTED_RAW_INVENTORY", expected)
    os.link(
        raw / "responses" / "sha256" / "0A" / "0AFEED.json",
        tmp_path / "admitted-alias.json",
    )
    raw_report = verify_raw_inventory(root, raw, expected)
    assert raw_report.status == "WARN"

    publish_versioned_raw_inventory(
        root,
        SYNTHETIC_INVENTORY_PATH,
        raw_path=raw,
        activation_mode="ADMITTED_LIVE",
        admitted_baseline_report=raw_report,
        vintages=(baseline,),
        union=union,
    )
    report = verify_current_raw_inventory(root, raw)
    assert report.status == "WARN"
    assert report.findings == ()
    assert report.warnings == ("Link count 2 for data/raw/yahoo/responses/sha256/0A/0AFEED.json",)


def test_synthetic_activation_cannot_be_reinterpreted_as_live(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    _publish_synthetic_baseline(root, raw)
    _mark_live_test_root(root)

    with pytest.raises(ValueError, match="mode does not match"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_synthetic_activation_requires_the_exact_disposable_root_identity(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    _mark_live_test_root(root)
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    baseline = build_raw_vintage_inventory(
        inventory_id="synthetic-mode-confusion-baseline",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-mode-confusion-union",
        vintages=(baseline,),
    )

    with pytest.raises(ValueError, match="isolated root"):
        publish_versioned_raw_inventory(
            root,
            SYNTHETIC_INVENTORY_PATH,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline,),
            union=union,
        )


def test_live_activation_rejects_caller_self_attested_synthetic_baseline_before_write(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, expected = raw_root
    _mark_live_test_root(root)
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    vintage = build_raw_vintage_inventory(
        inventory_id="caller-self-attested-v1",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="untrusted-live-union-v1",
        vintages=(vintage,),
    )
    raw_report = verify_raw_inventory(root, raw, expected)

    with pytest.raises(ValueError, match="exact baseline proof"):
        publish_versioned_raw_inventory(
            root,
            Path("data/manifests/raw-inventory"),
            raw_path=raw,
            activation_mode="ADMITTED_LIVE",
            admitted_baseline_report=raw_report,
            vintages=(vintage,),
            union=union,
        )

    assert not (root / "data/manifests/raw-inventory").exists()


def test_activation_chain_reaches_third_vintage_and_same_tip_is_idempotent(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    baseline, union_one = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    generation_one_bytes = active_path.read_bytes()

    child_two = _write_synthetic_child_vintage(root, raw, 2)
    union_two, publication_two = _publish_synthetic_union(
        root,
        raw,
        (baseline, child_two),
        2,
    )
    assert publication_two.activation_generation == 2
    assert publication_two.active_index_path.name == "000002.json"
    generation_two_bytes = publication_two.active_index_path.read_bytes()
    generation_two = json.loads(generation_two_bytes)
    assert generation_two["schema_version"] == "mrie.raw_inventory_activation.v3"
    assert generation_two["activation_mode"] == "SYNTHETIC_REHEARSAL"
    assert generation_two["previous_activation_sha256"] == _sha256(generation_one_bytes)

    child_three = _write_synthetic_child_vintage(root, raw, 3)
    union_three, publication_three = _publish_synthetic_union(
        root,
        raw,
        (child_three, baseline, child_two),
        3,
    )
    assert publication_three.activation_generation == 3
    assert publication_three.active_index_path.name == "000003.json"
    generation_three = json.loads(publication_three.active_index_path.read_bytes())
    assert generation_three["previous_activation_sha256"] == _sha256(generation_two_bytes)
    assert active_path.read_bytes() == generation_one_bytes

    loaded = load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)
    assert loaded == ((baseline, child_two, child_three), union_three)
    assert set(union_one.vintage_manifests) < set(union_two.vintage_manifests)
    assert set(union_two.vintage_manifests) < set(union_three.vintage_manifests)

    repeated = publish_versioned_raw_inventory(
        root,
        SYNTHETIC_INVENTORY_PATH,
        raw_path=raw,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(baseline, child_two, child_three),
        union=union_three,
    )
    assert repeated == publication_three
    activation_names = sorted(
        path.name for path in (root / SYNTHETIC_INVENTORY_PATH / "activations").iterdir()
    )
    assert activation_names == ["000002.json", "000003.json"]


def test_active_index_remains_an_immutable_generation_one_anchor(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    baseline, union = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    active_bytes = active_path.read_bytes()
    active_document = json.loads(active_bytes)
    assert active_document["schema_version"] == "mrie.active_raw_inventory.v2"
    assert active_document["activation_mode"] == "SYNTHETIC_REHEARSAL"

    # An empty append-only directory can remain after a pre-activation crash.
    (root / SYNTHETIC_INVENTORY_PATH / "activations").mkdir()
    assert load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH) == ((baseline,), union)
    assert active_path.read_bytes() == active_bytes


def test_crash_before_next_activation_leaves_old_generation_active_and_orphans_inert(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, _expected = raw_root
    baseline, union_one = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    active_bytes = active_path.read_bytes()
    child = _write_synthetic_child_vintage(root, raw, 2)
    union_two = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v2",
        vintages=(baseline, child),
    )
    real_publish = verification_module._publish_exact_bytes

    def crash_before_activation(path: Path, payload: bytes, governed_root: Path) -> None:
        if path.name == "000002.json" and path.parent.name == "activations":
            path.parent.mkdir(parents=True, exist_ok=True)
            raise RuntimeError("synthetic crash before activation")
        real_publish(path, payload, governed_root)

    monkeypatch.setattr(verification_module, "_publish_exact_bytes", crash_before_activation)
    with pytest.raises(RuntimeError, match="synthetic crash"):
        publish_versioned_raw_inventory(
            root,
            SYNTHETIC_INVENTORY_PATH,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline, child),
            union=union_two,
        )

    assert active_path.read_bytes() == active_bytes
    assert list((root / SYNTHETIC_INVENTORY_PATH / "activations").iterdir()) == []
    assert load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH) == (
        (baseline,),
        union_one,
    )
    union_digest = raw_inventory_manifest_sha256(union_two)
    assert (
        root / SYNTHETIC_INVENTORY_PATH / "unions" / union_digest[:2] / f"{union_digest}.json"
    ).is_file()


def test_later_activation_reverifies_the_new_union_before_publish_last(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, _expected = raw_root
    baseline, union_one = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    active_bytes = active_path.read_bytes()
    child = _write_synthetic_child_vintage(root, raw, 2)
    union_two = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v2",
        vintages=(baseline, child),
    )
    real_publish = verification_module._publish_exact_bytes
    injected = False

    def publish_then_inject(path: Path, payload: bytes, governed_root: Path) -> None:
        nonlocal injected
        real_publish(path, payload, governed_root)
        if not injected and "unions" in path.parts:
            injected = True
            (raw / "unmanifested-before-generation-two.json").write_bytes(b"{}\n")

    monkeypatch.setattr(verification_module, "_publish_exact_bytes", publish_then_inject)
    with pytest.raises(ValueError, match="activation verification"):
        publish_versioned_raw_inventory(
            root,
            SYNTHETIC_INVENTORY_PATH,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline, child),
            union=union_two,
        )

    assert injected is True
    assert active_path.read_bytes() == active_bytes
    assert not (root / SYNTHETIC_INVENTORY_PATH / "activations" / "000002.json").exists()
    assert load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH) == (
        (baseline,),
        union_one,
    )


def test_activation_loader_refuses_a_generation_gap(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    _baseline, union = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    activation = RawInventoryActivationGeneration(
        generation=3,
        previous_activation_sha256=_sha256(active_path.read_bytes()),
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    activation_path = root / SYNTHETIC_INVENTORY_PATH / "activations" / "000003.json"
    activation_path.parent.mkdir()
    activation_path.write_bytes(canonical_raw_inventory_activation_bytes(activation))

    with pytest.raises(ValueError, match="gap"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_activation_loader_refuses_an_activation_orphan_without_v1_anchor(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    _baseline, union = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    activation = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256=_sha256(active_path.read_bytes()),
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    activation_path = root / SYNTHETIC_INVENTORY_PATH / "activations" / "000002.json"
    activation_path.parent.mkdir()
    activation_path.write_bytes(canonical_raw_inventory_activation_bytes(activation))
    active_path.unlink()

    with pytest.raises(ValueError, match=r"orphaned from active\.json"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_activation_loader_refuses_a_branch_from_a_non_tip_generation(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    baseline, _union_one = _publish_synthetic_baseline(root, raw)
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    child_two = _write_synthetic_child_vintage(root, raw, 2)
    _union_two, _publication_two = _publish_synthetic_union(
        root,
        raw,
        (baseline, child_two),
        2,
    )
    child_three = _write_synthetic_child_vintage(root, raw, 3)
    union_three = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v3",
        vintages=(baseline, child_two, child_three),
    )
    branch = RawInventoryActivationGeneration(
        generation=3,
        previous_activation_sha256=_sha256(active_path.read_bytes()),
        union_inventory_id=union_three.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union_three),
        vintage_manifests=union_three.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    (root / SYNTHETIC_INVENTORY_PATH / "activations" / "000003.json").write_bytes(
        canonical_raw_inventory_activation_bytes(branch)
    )

    with pytest.raises(ValueError, match=r"branch|mismatch"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_activation_loader_refuses_tampered_prior_hash_link(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    baseline, _union_one = _publish_synthetic_baseline(root, raw)
    child = _write_synthetic_child_vintage(root, raw, 2)
    union_two, publication_two = _publish_synthetic_union(root, raw, (baseline, child), 2)
    tampered = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256="F" * 64,
        union_inventory_id=union_two.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union_two),
        vintage_manifests=union_two.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    publication_two.active_index_path.write_bytes(
        canonical_raw_inventory_activation_bytes(tampered)
    )

    with pytest.raises(ValueError, match="hash link"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


@pytest.mark.parametrize(
    ("mutation", "message"),
    (("removal", "removes"), ("rebind", "rebinds")),
)
def test_activation_loader_refuses_vintage_removal_or_rebinding(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    mutation: str,
    message: str,
) -> None:
    root, raw, _expected = raw_root
    baseline, _union = _publish_synthetic_baseline(root, raw)
    baseline_reference = RawInventoryManifestReference(
        inventory_id=baseline.inventory_id,
        manifest_sha256=raw_inventory_manifest_sha256(baseline),
    )
    child_reference = RawInventoryManifestReference(
        inventory_id="zz-synthetic-child",
        manifest_sha256="E" * 64,
    )
    references = (
        (child_reference,)
        if mutation == "removal"
        else (
            RawInventoryManifestReference(
                inventory_id=baseline_reference.inventory_id,
                manifest_sha256="F" * 64,
            ),
            child_reference,
        )
    )
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    activation = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256=_sha256(active_path.read_bytes()),
        union_inventory_id="invalid-mutated-union",
        union_manifest_sha256="D" * 64,
        vintage_manifests=references,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    activation_path = root / SYNTHETIC_INVENTORY_PATH / "activations" / "000002.json"
    activation_path.parent.mkdir()
    activation_path.write_bytes(canonical_raw_inventory_activation_bytes(activation))

    with pytest.raises(ValueError, match=message):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_activation_loader_refuses_extra_activation_entry(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    _publish_synthetic_baseline(root, raw)
    activation_directory = root / SYNTHETIC_INVENTORY_PATH / "activations"
    activation_directory.mkdir()
    (activation_directory / "000002-copy.json").write_bytes(b"{}")

    with pytest.raises(ValueError, match="extra"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_activation_publication_collision_fails_closed(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, _expected = raw_root
    baseline, _union_one = _publish_synthetic_baseline(root, raw)
    child = _write_synthetic_child_vintage(root, raw, 2)
    union_two = build_raw_union_inventory(
        union_inventory_id="synthetic-union-v2",
        vintages=(baseline, child),
    )
    active_path = root / SYNTHETIC_INVENTORY_PATH / "active.json"
    conflicting = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256=_sha256(active_path.read_bytes()),
        union_inventory_id="concurrent-conflicting-union",
        union_manifest_sha256="F" * 64,
        vintage_manifests=union_two.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    conflicting_bytes = canonical_raw_inventory_activation_bytes(conflicting)
    real_publish = verification_module._publish_exact_bytes
    injected = False

    def collide(path: Path, payload: bytes, governed_root: Path) -> None:
        nonlocal injected
        if not injected and path.name == "000002.json":
            injected = True
            real_publish(path, conflicting_bytes, governed_root)
        real_publish(path, payload, governed_root)

    monkeypatch.setattr(verification_module, "_publish_exact_bytes", collide)
    with pytest.raises(ValueError, match="collision"):
        publish_versioned_raw_inventory(
            root,
            SYNTHETIC_INVENTORY_PATH,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline, child),
            union=union_two,
        )
    assert injected is True
    with pytest.raises(GovernedFileError, match=r"Required|Unsafe governed file"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)


def test_aggregate_digest_uses_ordinal_path_order_and_upper_hex() -> None:
    entries = (
        RawInventoryEntry("data/raw/yahoo/b.json", 2, "B" * 64, 1),
        RawInventoryEntry("data/raw/yahoo/a.json", 1, "A" * 64, 1),
    )
    text = f"{'A' * 64}  1  data/raw/yahoo/a.json\n{'B' * 64}  2  data/raw/yahoo/b.json\n"
    assert aggregate_digest(entries) == _sha256(text.encode("utf-8"))


def test_synthetic_inventory_reconciles(raw_root: tuple[Path, Path, RecordedRawInventory]) -> None:
    root, raw, expected = raw_root
    report = verify_raw_inventory(root, Path("data/raw/yahoo"), expected)
    assert report.status == "PASS"
    assert report.file_count == 5
    assert report.aggregate_sha256 == expected.aggregate_sha256
    assert report.findings == ()
    assert report.warnings == ()
    assert [entry.relative_path for entry in report.entries] == sorted(
        entry.relative_path for entry in report.entries
    )
    payload = json.loads(report.to_json())
    assert set(payload) == {
        "root",
        "raw_path",
        "status",
        "aggregate_rule",
        "file_count",
        "byte_total",
        "aggregate_sha256",
        "expected",
        "findings",
        "warnings",
        "entries",
    }
    rendered = render_verification(report)
    assert "MRIE evidence verify: PASS" in rendered
    assert expected.aggregate_sha256 in rendered
    assert verify_raw_inventory(root, raw, expected).status == "PASS"


def test_content_drift_is_a_failure(raw_root: tuple[Path, Path, RecordedRawInventory]) -> None:
    root, raw, expected = raw_root
    (raw / "responses" / "sha256" / "0A" / "0AFEED.json").write_bytes(b'{"chart": 9}\n')
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "FAIL"
    assert any("Aggregate digest" in finding for finding in report.findings)
    assert not any("File count" in finding for finding in report.findings)


def test_extra_and_missing_files_are_failures(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, expected = raw_root
    (raw / "extra.json").write_bytes(b"{}\n")
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "FAIL"
    assert any("File count is 6" in finding for finding in report.findings)
    (raw / "extra.json").unlink()
    (raw / "responses" / "sha256" / "B2" / "B2C0.json").unlink()
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "FAIL"
    assert any("File count is 4" in finding for finding in report.findings)
    assert any("Byte total" in finding for finding in report.findings)


def test_missing_snapshot_manifest_and_marker_are_failures(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, expected = raw_root
    wrong_snapshot = RecordedRawInventory(
        expected.file_count,
        expected.byte_total,
        expected.aggregate_sha256,
        "0" * 64,
        expected.attempt_marker_name,
        expected.attempt_marker_sha256,
    )
    report = verify_raw_inventory(root, raw, wrong_snapshot)
    assert report.status == "FAIL"
    assert any("snapshot manifest" in finding for finding in report.findings)
    wrong_marker = RecordedRawInventory(
        expected.file_count,
        expected.byte_total,
        expected.aggregate_sha256,
        expected.snapshot_manifest_sha256,
        "absent-marker.json",
        expected.attempt_marker_sha256,
    )
    report = verify_raw_inventory(root, raw, wrong_marker)
    assert any("marker absent-marker.json is missing" in finding for finding in report.findings)
    wrong_marker_hash = RecordedRawInventory(
        expected.file_count,
        expected.byte_total,
        expected.aggregate_sha256,
        expected.snapshot_manifest_sha256,
        expected.attempt_marker_name,
        "1" * 64,
    )
    report = verify_raw_inventory(root, raw, wrong_marker_hash)
    assert any("marker hash" in finding for finding in report.findings)


def test_hard_link_alias_outside_the_tree_is_a_warning_only(
    raw_root: tuple[Path, Path, RecordedRawInventory], tmp_path: Path
) -> None:
    root, raw, expected = raw_root
    os.link(raw / "responses" / "sha256" / "0A" / "0AFEED.json", tmp_path / "alias.json")
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "WARN"
    assert report.findings == ()
    assert report.warnings == ("Link count 2 for data/raw/yahoo/responses/sha256/0A/0AFEED.json",)
    assert "[WARN] Link count 2" in render_verification(report)


def test_reparse_entry_is_refused(
    raw_root: tuple[Path, Path, RecordedRawInventory], tmp_path: Path
) -> None:
    root, raw, expected = raw_root
    outside = tmp_path / "outside.json"
    outside.write_bytes(b"{}\n")
    try:
        os.symlink(outside, raw / "linked.json")
    except OSError as exc:
        skip_windows_symlink_privilege_error(exc, kind="file")
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "FAIL"
    assert any("Reparse entry refused" in finding for finding in report.findings)


def test_absent_raw_path_reports_absent(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    report = verify_raw_inventory(root, Path("data/raw/yahoo"))
    assert report.status == "ABSENT"
    assert report.file_count == 0
    assert report.aggregate_sha256 is None
    assert inventory_raw_tree(root, Path("data/raw/yahoo")) == ((), ())


def test_raw_path_escape_is_rejected(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(Exception, match=r"not permitted|escapes"):
        verify_raw_inventory(root, Path("../outside"))


@pytest.mark.live_raw
def test_admitted_raw_evidence_reconciles_on_this_machine() -> None:
    if not REAL_RAW.is_dir():
        pytest.skip("admitted raw evidence is not present")
    report = verify_raw_inventory(AUTHORIZED_ROOT, Path("data/raw/yahoo"))
    assert report.status in {"PASS", "WARN"}, report.findings
    assert report.file_count == 62
    assert report.byte_total == 918_622
    assert report.aggregate_sha256 == ADMITTED_RAW_INVENTORY.aggregate_sha256


def test_cli_evidence_verify_json_on_synthetic_root(
    raw_root: tuple[Path, Path, RecordedRawInventory], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, _raw, expected = raw_root
    settings = load_project_settings(root=root, environment={}, expected_root=None)

    def synthetic_loader(*, explicit: dict[str, object] | None = None) -> Settings:
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    monkeypatch.setattr(
        "mrie.cli.verify_current_raw_inventory", lambda r, p: verify_raw_inventory(r, p, expected)
    )
    result = RUNNER.invoke(app, ["evidence", "verify", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["status"] == "PASS"
    assert payload["file_count"] == 5
    human = RUNNER.invoke(app, ["evidence", "verify"])
    assert human.exit_code == 0
    assert "MRIE evidence verify: PASS" in human.stdout


def test_cli_evidence_verify_renders_versioned_human_and_json_output(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, raw, _expected = raw_root
    settings = load_project_settings(root=root, environment={}, expected_root=None)
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    vintage = build_raw_vintage_inventory(
        inventory_id="synthetic-baseline-v1",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="synthetic-union-cli-v1",
        vintages=(vintage,),
    )
    report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(vintage,),
        union=union,
    )
    assert report.status == "PASS"

    def synthetic_loader(*, explicit: dict[str, object] | None = None) -> Settings:
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    monkeypatch.setattr("mrie.cli.verify_current_raw_inventory", lambda _r, _p: report)
    machine = RUNNER.invoke(app, ["evidence", "verify", "--json"])
    assert machine.exit_code == 0, machine.output
    payload = json.loads(machine.stdout)
    assert payload["union_inventory_id"] == "synthetic-union-cli-v1"
    assert payload["status"] == "PASS"
    human = RUNNER.invoke(app, ["evidence", "verify"])
    assert human.exit_code == 0, human.output
    assert "Active union inventory: synthetic-union-cli-v1" in human.stdout
    assert "MRIE evidence verify: PASS" in human.stdout


def test_cli_evidence_verify_absent_and_error_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_project_settings(root=root, environment={}, expected_root=None)

    def synthetic_loader(*, explicit: dict[str, object] | None = None) -> Settings:
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    absent = RUNNER.invoke(app, ["evidence", "verify"])
    assert absent.exit_code == 1
    assert "ABSENT" in absent.stdout

    def failing_loader(*, explicit: dict[str, object] | None = None) -> Settings:
        from mrie.errors import MrieError

        raise MrieError("injected settings failure")

    monkeypatch.setattr("mrie.cli.load_settings", failing_loader)
    failed = RUNNER.invoke(app, ["evidence", "verify", "--json"])
    assert failed.exit_code == 2
    assert "injected settings failure" in failed.stderr


def test_current_inventory_wraps_invalid_activation_chain(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    raw = root / "data" / "raw" / "yahoo"

    def reject_invalid_chain(_root: Path, _manifest_path: Path) -> None:
        raise ValueError("forged activation chain")

    monkeypatch.setattr(
        "mrie.sources.verification.load_versioned_raw_inventory",
        reject_invalid_chain,
    )

    with pytest.raises(
        ImmutableWriteError,
        match="active versioned raw-inventory chain is invalid",
    ):
        verify_current_raw_inventory(root, raw)


def test_doctor_raw_inventory_check_on_synthetic_roots(
    raw_root: tuple[Path, Path, RecordedRawInventory], tmp_path: Path
) -> None:
    root, _raw, expected = raw_root
    checks = {check.identifier: check for check in collect_checks(root)}
    raw_check = checks["raw.inventory"]
    # The synthetic tree does not match the admitted inventory, so the doctor reports a failure
    # even though the synthetic root's configuration cannot validate against the authorized root.
    assert raw_check.status.value == "FAIL"
    assert "does not reconcile" in raw_check.explanation
    assert checks["config.valid"].status.value == "FAIL"
    empty_root = create_governed_root(tmp_path / "empty")
    empty_checks = {check.identifier: check for check in collect_checks(empty_root)}
    assert empty_checks["raw.inventory"].status.value == "INFO"
    assert expected.file_count != ADMITTED_RAW_INVENTORY.file_count


@pytest.mark.live_raw
def test_doctor_raw_inventory_check_on_admitted_root() -> None:
    if not REAL_RAW.is_dir():
        pytest.skip("admitted raw evidence is not present")
    real_checks = {check.identifier: check for check in collect_checks(AUTHORIZED_ROOT)}
    assert real_checks["raw.inventory"].status.value in {"PASS", "WARN"}


@pytest.mark.skipif(os.name != "nt", reason="Windows-only directory-junction test")
def test_windows_junction_inside_raw_tree_is_refused(
    raw_root: tuple[Path, Path, RecordedRawInventory], tmp_path: Path
) -> None:
    root, raw, expected = raw_root
    external_target = tmp_path / "synthetic-external-target"
    external_target.mkdir()
    (external_target / "outside.json").write_bytes(b"must remain uninspected")
    junction = raw / "responses" / "junction"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(junction), str(external_target)],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.fail(
            "Windows junction creation failed: "
            f"stdout={completed.stdout.strip()!r}; stderr={completed.stderr.strip()!r}"
        )
    report = verify_raw_inventory(root, raw, expected)
    assert report.status == "FAIL"
    assert any("Reparse entry refused" in finding for finding in report.findings)
    assert not any("outside.json" in entry.relative_path for entry in report.entries)
    assert report.file_count == expected.file_count


def test_doctor_raw_inventory_maps_every_verification_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = create_governed_root(tmp_path / "project")

    def report_with(status: str, warnings: tuple[str, ...] = ()) -> RawInventoryReport:
        return RawInventoryReport(
            str(root),
            str(root / "data" / "raw" / "yahoo"),
            status,
            AGGREGATE_RULE,
            62,
            918_622,
            ADMITTED_RAW_INVENTORY.aggregate_sha256,
            ADMITTED_RAW_INVENTORY,
            (),
            warnings,
            (),
        )

    monkeypatch.setattr(
        "mrie.doctor.verify_current_raw_inventory", lambda r, p: report_with("PASS")
    )
    assert _raw_inventory_check(root, None).status.value == "PASS"
    monkeypatch.setattr(
        "mrie.doctor.verify_current_raw_inventory",
        lambda r, p: report_with("WARN", ("Link count 2 for data/raw/yahoo/x.json",)),
    )
    warn = _raw_inventory_check(root, None)
    assert warn.status.value == "WARN"
    assert "1 entry(ies)" in warn.explanation

    def raise_os_error(r: Path, p: Path) -> RawInventoryReport:
        raise PermissionError("injected")

    monkeypatch.setattr("mrie.doctor.verify_current_raw_inventory", raise_os_error)
    failed = _raw_inventory_check(root, None)
    assert failed.status.value == "FAIL"
    assert "PermissionError" in failed.explanation


def test_inventory_models_and_builders_reject_malformed_immutable_identity() -> None:
    """Manifest construction fails before malformed raw evidence can be serialized."""
    valid_entry = RawInventoryFileIdentity("data/raw/yahoo/one.json", 3, "A" * 64)
    other_entry = RawInventoryFileIdentity("data/raw/yahoo/two.json", 4, "B" * 64)
    aggregate = verification_module._identity_aggregate((valid_entry,))

    with pytest.raises(ValueError, match="byte count"):
        RawInventoryFileIdentity("data/raw/yahoo/one.json", -1, "A" * 64)
    with pytest.raises(ValueError, match="vintage inventory identity"):
        RawVintageInventoryManifest(
            inventory_id="bad identity!",
            snapshot_id="snapshot-valid",
            snapshot_manifest_sha256="C" * 64,
            entries=(valid_entry,),
            file_count=1,
            byte_total=3,
            aggregate_sha256=aggregate,
        )
    with pytest.raises(ValueError, match="snapshot manifest SHA-256"):
        RawVintageInventoryManifest(
            inventory_id="inventory-valid",
            snapshot_id="snapshot-valid",
            snapshot_manifest_sha256="c" * 64,
            entries=(valid_entry,),
            file_count=1,
            byte_total=3,
            aggregate_sha256=aggregate,
        )

    manifest_fields: dict[str, object] = {
        "inventory_id": "inventory-valid",
        "snapshot_id": "snapshot-valid",
        "snapshot_manifest_sha256": "C" * 64,
        "entries": (valid_entry,),
        "file_count": 1,
        "byte_total": 3,
        "aggregate_sha256": aggregate,
    }
    malformed_entries = (
        ({"entries": ()}, "nonempty tuple"),
        ({"entries": (object(),)}, "entry type"),
        (
            {
                "entries": (other_entry, valid_entry),
                "file_count": 2,
                "byte_total": 7,
                "aggregate_sha256": verification_module._identity_aggregate(
                    (other_entry, valid_entry)
                ),
            },
            "path-sorted and unique",
        ),
        ({"file_count": 2}, "file count"),
        ({"byte_total": 4}, "byte total"),
        ({"aggregate_sha256": "D" * 64}, "aggregate SHA-256 does not reconcile"),
    )
    for updates, expected in malformed_entries:
        fields = {**manifest_fields, **updates}
        with pytest.raises(ValueError, match=expected):
            RawVintageInventoryManifest(**fields)  # type: ignore[arg-type]

    baseline = RawVintageInventoryManifest(**manifest_fields)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="at least one vintage"):
        build_raw_union_inventory(union_inventory_id="union-empty", vintages=())
    with pytest.raises(ValueError, match="manifest type"):
        build_raw_union_inventory(
            union_inventory_id="union-foreign",
            vintages=(object(),),  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="identities are duplicated"):
        build_raw_union_inventory(
            union_inventory_id="union-duplicate",
            vintages=(baseline, baseline),
        )
    changed_entry = RawInventoryFileIdentity(valid_entry.relative_path, 4, "D" * 64)
    conflicting = build_raw_vintage_inventory(
        inventory_id="inventory-conflicting",
        snapshot_id="snapshot-conflicting",
        snapshot_manifest_sha256="E" * 64,
        entries=(changed_entry,),
    )
    with pytest.raises(ValueError, match="disagree about one immutable raw path"):
        build_raw_union_inventory(
            union_inventory_id="union-conflicting",
            vintages=(baseline, conflicting),
        )

    with pytest.raises(ValueError, match="manifest type"):
        canonical_raw_inventory_manifest_bytes(object())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="index type"):
        canonical_active_raw_inventory_bytes(object())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="activation type"):
        canonical_raw_inventory_activation_bytes(object())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="manifest kind"):
        verification_module._manifest_file_path(Path("base"), "unknown", "A" * 64)
    with pytest.raises(ValueError, match="baseline vintage type"):
        verification_module.validate_admitted_live_baseline(
            object(),  # type: ignore[arg-type]
            object(),  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="baseline report type"):
        verification_module.validate_admitted_live_baseline(
            baseline,
            object(),  # type: ignore[arg-type]
        )


def test_canonical_inventory_loaders_reject_structural_and_encoding_tamper(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    """All four immutable inventory document types are parsed with closed schemas."""
    root, raw, _expected = raw_root
    baseline, union = _publish_synthetic_baseline(root, raw)
    index = ActiveRawInventoryIndex(
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    activation = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256="F" * 64,
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    canonical_cases = (
        (verification_module._load_vintage, canonical_raw_inventory_manifest_bytes(baseline)),
        (verification_module._load_union, canonical_raw_inventory_manifest_bytes(union)),
        (verification_module._load_active_index, canonical_active_raw_inventory_bytes(index)),
        (
            verification_module._load_activation_generation,
            canonical_raw_inventory_activation_bytes(activation),
        ),
    )
    for loader, canonical_payload in canonical_cases:
        assert loader(canonical_payload) is not None
        with pytest.raises(ValueError, match="JSON object"):
            loader(b"[]")
        with pytest.raises(ValueError, match="not canonical"):
            loader(json.dumps(json.loads(canonical_payload), indent=2).encode("utf-8"))

    vintage_document = json.loads(canonical_raw_inventory_manifest_bytes(baseline))
    union_document = json.loads(canonical_raw_inventory_manifest_bytes(union))
    active_document = json.loads(canonical_active_raw_inventory_bytes(index))
    activation_document = json.loads(canonical_raw_inventory_activation_bytes(activation))

    def payload(document: dict[str, object]) -> bytes:
        return json.dumps(
            document,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")

    malformed = (
        (
            verification_module._load_vintage,
            {**vintage_document, "unexpected": True},
            "fields are invalid",
        ),
        (
            verification_module._load_vintage,
            {**vintage_document, "entries": {}},
            "entries are invalid",
        ),
        (
            verification_module._load_vintage,
            {**vintage_document, "entries": [{"unexpected": True}]},
            "entry fields are invalid",
        ),
        (
            verification_module._load_vintage,
            {
                **vintage_document,
                "entries": [{**vintage_document["entries"][0], "relative_path": 1}],
            },
            "relative_path is invalid",
        ),
        (
            verification_module._load_vintage,
            {**vintage_document, "file_count": "1"},
            "file_count is invalid",
        ),
        (
            verification_module._load_union,
            {**union_document, "unexpected": True},
            "fields are invalid",
        ),
        (
            verification_module._load_union,
            {**union_document, "vintage_manifests": {}},
            "vintage references are invalid",
        ),
        (
            verification_module._load_union,
            {**union_document, "vintage_manifests": [{"unexpected": True}]},
            "reference fields are invalid",
        ),
        (
            verification_module._load_union,
            {**union_document, "union_inventory_id": 1},
            "union_inventory_id is invalid",
        ),
        (
            verification_module._load_active_index,
            {**active_document, "unexpected": True},
            "fields are invalid",
        ),
        (
            verification_module._load_active_index,
            {**active_document, "activation_mode": "LIVE"},
            "mode is invalid",
        ),
        (
            verification_module._load_active_index,
            {**active_document, "vintage_manifests": []},
            "requires vintage references",
        ),
        (
            verification_module._load_active_index,
            {
                **active_document,
                "vintage_manifests": active_document["vintage_manifests"] * 2,
            },
            "sorted and unique",
        ),
        (
            verification_module._load_activation_generation,
            {**activation_document, "unexpected": True},
            "fields are invalid",
        ),
        (
            verification_module._load_activation_generation,
            {**activation_document, "generation": "2"},
            "generation is invalid",
        ),
        (
            verification_module._load_activation_generation,
            {**activation_document, "generation": 1},
            "generation is invalid",
        ),
        (
            verification_module._load_activation_generation,
            {**activation_document, "activation_mode": "LIVE"},
            "mode is invalid",
        ),
        (
            verification_module._load_activation_generation,
            {**activation_document, "vintage_manifests": []},
            "requires vintage references",
        ),
        (
            verification_module._load_activation_generation,
            {
                **activation_document,
                "vintage_manifests": activation_document["vintage_manifests"] * 2,
            },
            "sorted and unique",
        ),
    )
    for loader, document, expected in malformed:
        with pytest.raises(ValueError, match=expected):
            loader(payload(document))


def test_exact_byte_publication_detects_create_race_and_postwrite_drift(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project", synthetic_rehearsal=True)
    immutable_payload = b'{"immutable":true}'
    collision_path = root / "data/manifests/raw-inventory/vintages/AA/collision.json"
    original_write = governed_write_new_bytes

    def collide(path: Path, _payload: bytes, _root: Path) -> Path:
        path.write_bytes(b"foreign")
        raise FileExistsError(path)

    monkeypatch.setattr(verification_module, "safe_write_new_bytes", collide)
    with pytest.raises(ValueError, match="identity collision"):
        verification_module._publish_exact_bytes(collision_path, immutable_payload, root)

    monkeypatch.setattr(verification_module, "safe_write_new_bytes", original_write)
    drift_path = root / "data/manifests/raw-inventory/vintages/AA/drift.json"
    original_read = governed_read_bytes
    read_count = 0

    def drifting_read(path: Path, governed_root: Path, *, required: bool = True) -> bytes | None:
        nonlocal read_count
        if path == drift_path:
            read_count += 1
            if read_count == 1:
                return None
            return b"changed-after-write"
        if required:
            return original_read(path, governed_root)
        return original_read(path, governed_root, required=False)

    monkeypatch.setattr(verification_module, "safe_read_bytes", drifting_read)
    with pytest.raises(ValueError, match="could not be reverified"):
        verification_module._publish_exact_bytes(drift_path, immutable_payload, root)


def test_snapshot_manifest_binding_reports_absence_path_decode_and_semantic_tamper(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    identities = raw_inventory_file_identities(entries)
    snapshot_identity = next(
        entry for entry in identities if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    baseline = build_raw_vintage_inventory(
        inventory_id="snapshot-binding-baseline",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_identity.sha256,
        entries=identities,
    )
    raw_relative = raw.relative_to(root).as_posix()

    without_snapshot = build_raw_vintage_inventory(
        inventory_id="snapshot-binding-absent",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_identity.sha256,
        entries=tuple(entry for entry in identities if entry != snapshot_identity),
    )
    assert (
        "exactly one snapshot manifest"
        in verification_module._snapshot_manifest_findings(root, raw_relative, without_snapshot)[0]
    )

    wrong_path_entry = RawInventoryFileIdentity(
        "data/raw/yahoo/manifests/snapshots/identity-sha256/AA/WRONG.json",
        snapshot_identity.byte_count,
        snapshot_identity.sha256,
    )
    wrong_path = build_raw_vintage_inventory(
        inventory_id="snapshot-binding-wrong-path",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_identity.sha256,
        entries=(wrong_path_entry,),
    )
    assert (
        "path does not bind"
        in verification_module._snapshot_manifest_findings(root, raw_relative, wrong_path)[0]
    )

    snapshot_path = root / Path(snapshot_identity.relative_path)
    snapshot_path.write_bytes(b"not-json")
    decode_findings = verification_module._snapshot_manifest_findings(root, raw_relative, baseline)
    assert any("cannot be read and decoded" in finding for finding in decode_findings)

    semantic_payload = json.dumps(
        {
            "publication_status": "STARTED",
            "schema_version": "mrie.snapshot_manifest.v999",
            "snapshot_id": "foreign-snapshot",
        },
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    snapshot_path.write_bytes(semantic_payload)
    semantic_identity = RawInventoryFileIdentity(
        snapshot_identity.relative_path,
        len(semantic_payload),
        _sha256(semantic_payload),
    )
    semantic_vintage = build_raw_vintage_inventory(
        inventory_id="snapshot-binding-semantic-tamper",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=semantic_identity.sha256,
        entries=(semantic_identity,),
    )
    semantic_findings = verification_module._snapshot_manifest_findings(
        root, raw_relative, semantic_vintage
    )
    assert any("different snapshot identity" in finding for finding in semantic_findings)
    assert any("schema is invalid" in finding for finding in semantic_findings)
    assert any("not COMPLETE" in finding for finding in semantic_findings)


def test_versioned_inventory_loader_requires_exact_governed_destination(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project", synthetic_rehearsal=True)
    with pytest.raises(ValueError, match="exact governed manifest destination"):
        load_versioned_raw_inventory(root, Path("data/manifests/not-raw-inventory"))


def test_union_reference_and_synthetic_activation_guards_fail_before_publication(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    tmp_path: Path,
) -> None:
    root, raw, _expected = raw_root
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    baseline = build_raw_vintage_inventory(
        inventory_id="activation-guard-baseline",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="activation-guard-union",
        vintages=(baseline,),
    )
    reference = union.vintage_manifests[0]
    aggregate = verification_module._identity_aggregate(union.entries)
    with pytest.raises(ValueError, match="at least one vintage"):
        RawUnionInventoryManifest(
            union_inventory_id="union-empty-references",
            vintage_manifests=(),
            entries=union.entries,
            file_count=union.file_count,
            byte_total=union.byte_total,
            aggregate_sha256=aggregate,
        )
    with pytest.raises(ValueError, match="sorted and unique"):
        RawUnionInventoryManifest(
            union_inventory_id="union-duplicate-references",
            vintage_manifests=(reference, reference),
            entries=union.entries,
            file_count=union.file_count,
            byte_total=union.byte_total,
            aggregate_sha256=aggregate,
        )

    manifest_path = Path("data/manifests/raw-inventory")
    with pytest.raises(ValueError, match="exact governed Yahoo raw destination"):
        publish_versioned_raw_inventory(
            root,
            manifest_path,
            raw_path=Path("data/raw/not-yahoo"),
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline,),
            union=union,
        )
    with pytest.raises(ValueError, match="cannot accept a live baseline proof"):
        publish_versioned_raw_inventory(
            root,
            manifest_path,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline,),
            union=union,
            admitted_baseline_report=cast(RawInventoryReport, object()),
        )

    child = _write_synthetic_child_vintage(root, raw, 2)
    both_union = build_raw_union_inventory(
        union_inventory_id="activation-guard-two-vintages",
        vintages=(baseline, child),
    )
    with pytest.raises(ValueError, match="anchor one isolated baseline first"):
        publish_versioned_raw_inventory(
            root,
            manifest_path,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline, child),
            union=both_union,
        )
    child_only_union = build_raw_union_inventory(
        union_inventory_id=union.union_inventory_id,
        vintages=(child,),
    )
    with pytest.raises(ValueError, match="does not reconcile to supplied vintages"):
        publish_versioned_raw_inventory(
            root,
            manifest_path,
            raw_path=raw,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(baseline,),
            union=child_only_union,
        )

    incomplete_root = create_governed_root(
        tmp_path / "incomplete-synthetic-root",
        synthetic_rehearsal=True,
    )
    (incomplete_root / "AGENTS.md").write_bytes(b"wrong marker")
    with pytest.raises(ValueError, match="incomplete synthetic isolation identity"):
        verification_module._required_activation_mode(incomplete_root)


def test_inventory_target_loader_rejects_hash_identity_and_union_rebinding(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    baseline, union = _publish_synthetic_baseline(root, raw)
    base = root / SYNTHETIC_INVENTORY_PATH
    union_digest = raw_inventory_manifest_sha256(union)
    baseline_digest = raw_inventory_manifest_sha256(baseline)

    with pytest.raises(ValueError, match="active union identity does not reconcile"):
        verification_module._load_inventory_target(
            root,
            base,
            union_inventory_id="foreign-union-id",
            union_manifest_sha256=union_digest,
            vintage_manifests=union.vintage_manifests,
        )

    fake_vintage_digest = "0" * 64
    fake_vintage_path = verification_module._manifest_file_path(
        base,
        "vintages",
        fake_vintage_digest,
    )
    fake_vintage_path.parent.mkdir(parents=True, exist_ok=True)
    fake_vintage_path.write_bytes(canonical_raw_inventory_manifest_bytes(baseline))
    hash_mismatch_reference = RawInventoryManifestReference(
        inventory_id=baseline.inventory_id,
        manifest_sha256=fake_vintage_digest,
    )
    hash_mismatch_union = RawUnionInventoryManifest(
        union_inventory_id="union-vintage-hash-mismatch",
        vintage_manifests=(hash_mismatch_reference,),
        entries=union.entries,
        file_count=union.file_count,
        byte_total=union.byte_total,
        aggregate_sha256=union.aggregate_sha256,
    )
    hash_mismatch_payload = canonical_raw_inventory_manifest_bytes(hash_mismatch_union)
    hash_mismatch_union_digest = _sha256(hash_mismatch_payload)
    hash_mismatch_union_path = verification_module._manifest_file_path(
        base,
        "unions",
        hash_mismatch_union_digest,
    )
    hash_mismatch_union_path.parent.mkdir(parents=True, exist_ok=True)
    hash_mismatch_union_path.write_bytes(hash_mismatch_payload)
    with pytest.raises(ValueError, match="vintage manifest hash does not reconcile"):
        verification_module._load_inventory_target(
            root,
            base,
            union_inventory_id=hash_mismatch_union.union_inventory_id,
            union_manifest_sha256=hash_mismatch_union_digest,
            vintage_manifests=hash_mismatch_union.vintage_manifests,
        )

    wrong_id_reference = RawInventoryManifestReference(
        inventory_id="foreign-vintage-id",
        manifest_sha256=baseline_digest,
    )
    wrong_id_union = RawUnionInventoryManifest(
        union_inventory_id="union-vintage-id-mismatch",
        vintage_manifests=(wrong_id_reference,),
        entries=union.entries,
        file_count=union.file_count,
        byte_total=union.byte_total,
        aggregate_sha256=union.aggregate_sha256,
    )
    wrong_id_payload = canonical_raw_inventory_manifest_bytes(wrong_id_union)
    wrong_id_digest = _sha256(wrong_id_payload)
    wrong_id_path = verification_module._manifest_file_path(base, "unions", wrong_id_digest)
    wrong_id_path.parent.mkdir(parents=True, exist_ok=True)
    wrong_id_path.write_bytes(wrong_id_payload)
    with pytest.raises(ValueError, match="vintage identity does not reconcile"):
        verification_module._load_inventory_target(
            root,
            base,
            union_inventory_id=wrong_id_union.union_inventory_id,
            union_manifest_sha256=wrong_id_digest,
            vintage_manifests=wrong_id_union.vintage_manifests,
        )

    unrelated_entry = RawInventoryFileIdentity(
        "data/raw/yahoo/unrelated.json",
        1,
        "F" * 64,
    )
    disconnected_union = RawUnionInventoryManifest(
        union_inventory_id="union-disconnected-from-vintage",
        vintage_manifests=union.vintage_manifests,
        entries=(unrelated_entry,),
        file_count=1,
        byte_total=1,
        aggregate_sha256=verification_module._identity_aggregate((unrelated_entry,)),
    )
    disconnected_payload = canonical_raw_inventory_manifest_bytes(disconnected_union)
    disconnected_digest = _sha256(disconnected_payload)
    disconnected_path = verification_module._manifest_file_path(base, "unions", disconnected_digest)
    disconnected_path.parent.mkdir(parents=True, exist_ok=True)
    disconnected_path.write_bytes(disconnected_payload)
    with pytest.raises(ValueError, match="does not reconcile to its vintages"):
        verification_module._load_inventory_target(
            root,
            base,
            union_inventory_id=disconnected_union.union_inventory_id,
            union_manifest_sha256=disconnected_digest,
            vintage_manifests=disconnected_union.vintage_manifests,
        )


def test_activation_namespace_and_chain_reject_ambiguous_generation_and_mode(
    raw_root: tuple[Path, Path, RecordedRawInventory],
    tmp_path: Path,
) -> None:
    root, raw, _expected = raw_root
    _baseline, union = _publish_synthetic_baseline(root, raw)
    base = root / SYNTHETIC_INVENTORY_PATH
    activation_directory = base / "activations"
    activation_directory.mkdir()
    directory_entry = GovernedDirectoryEntry(
        name=activation_directory.name,
        path=activation_directory,
        stat_result=os.lstat(activation_directory),
    )
    with pytest.raises(ValueError, match="namespace is ambiguous"):
        verification_module._activation_record_payloads(
            root,
            base,
            (directory_entry, directory_entry),
        )

    ordinary_file = base / "ordinary-file"
    ordinary_file.write_bytes(b"ordinary")
    not_directory = GovernedDirectoryEntry(
        name=activation_directory.name,
        path=activation_directory,
        stat_result=os.lstat(ordinary_file),
    )
    with pytest.raises(ValueError, match="not a real directory"):
        verification_module._activation_record_payloads(root, base, (not_directory,))

    forbidden_generation = activation_directory / "000001.json"
    forbidden_generation.write_bytes(b"{}")
    with pytest.raises(ValueError, match=r"cannot replace active\.json"):
        verification_module._activation_record_payloads(root, base, (directory_entry,))
    forbidden_generation.unlink()

    active_payload = governed_read_bytes(base / "active.json", root)
    active_sha256 = _sha256(active_payload)
    generation_path = activation_directory / "000002.json"
    wrong_generation = RawInventoryActivationGeneration(
        generation=3,
        previous_activation_sha256=active_sha256,
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="SYNTHETIC_REHEARSAL",
    )
    generation_path.write_bytes(canonical_raw_inventory_activation_bytes(wrong_generation))
    with pytest.raises(ValueError, match="filename and generation disagree"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)
    generation_path.unlink()

    wrong_mode = RawInventoryActivationGeneration(
        generation=2,
        previous_activation_sha256=active_sha256,
        union_inventory_id=union.union_inventory_id,
        union_manifest_sha256=raw_inventory_manifest_sha256(union),
        vintage_manifests=union.vintage_manifests,
        activation_mode="ADMITTED_LIVE",
    )
    generation_path.write_bytes(canonical_raw_inventory_activation_bytes(wrong_mode))
    with pytest.raises(ValueError, match="changes activation mode"):
        load_versioned_raw_inventory(root, SYNTHETIC_INVENTORY_PATH)

    file_root = create_governed_root(tmp_path / "file-root", synthetic_rehearsal=True)
    file_base = file_root / SYNTHETIC_INVENTORY_PATH
    file_base.parent.mkdir(parents=True, exist_ok=True)
    file_base.write_bytes(b"not a directory")
    with pytest.raises(ValueError, match="namespace is not a real directory"):
        verification_module._load_raw_inventory_activation(file_root, file_base)


def test_versioned_verifier_reports_invalid_types_duplicates_and_missing_union_files(
    raw_root: tuple[Path, Path, RecordedRawInventory],
) -> None:
    root, raw, _expected = raw_root
    entries, findings = inventory_raw_tree(root, raw)
    assert findings == ()
    snapshot_entry = next(
        entry for entry in entries if "/manifests/snapshots/" in f"/{entry.relative_path}"
    )
    baseline = build_raw_vintage_inventory(
        inventory_id="verification-invalid-baseline",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=raw_inventory_file_identities(entries),
    )
    union = build_raw_union_inventory(
        union_inventory_id="verification-invalid-union",
        vintages=(baseline,),
    )

    invalid_cases = (
        ((baseline,), object(), "union inventory manifest type"),
        ((), union, "requires at least one vintage"),
        ((object(),), union, "vintage inventory manifest type"),
        ((baseline, baseline), union, "identities are duplicated"),
    )
    for vintages, supplied_union, expected in invalid_cases:
        report = verify_versioned_raw_inventory(
            root,
            raw,
            vintages=vintages,  # type: ignore[arg-type]
            union=supplied_union,  # type: ignore[arg-type]
        )
        assert report.status == "FAIL"
        assert any(expected in finding for finding in report.findings)

    missing_entry = RawInventoryFileIdentity(
        "data/raw/yahoo/missing.json",
        1,
        "F" * 64,
    )
    missing_vintage = build_raw_vintage_inventory(
        inventory_id="verification-missing-vintage",
        snapshot_id=SYNTHETIC_SNAPSHOT_ID,
        snapshot_manifest_sha256=snapshot_entry.sha256,
        entries=(*baseline.entries, missing_entry),
    )
    missing_union = build_raw_union_inventory(
        union_inventory_id="verification-missing-union",
        vintages=(missing_vintage,),
    )
    missing_report = verify_versioned_raw_inventory(
        root,
        raw,
        vintages=(missing_vintage,),
        union=missing_union,
    )
    assert any("file is missing" in finding for finding in missing_report.findings)
    assert any(
        "Union-manifested raw file is missing" in finding for finding in missing_report.findings
    )
