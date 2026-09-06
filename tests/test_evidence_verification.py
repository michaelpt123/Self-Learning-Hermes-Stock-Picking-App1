"""Raw-evidence verification tests (ADR 0011 Decision 6, stage 1)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from mrie.cli import app
from mrie.doctor import _raw_inventory_check, collect_checks
from mrie.paths import AUTHORIZED_ROOT
from mrie.settings import Settings
from mrie.settings import load_settings as load_project_settings
from mrie.sources.verification import (
    ADMITTED_RAW_INVENTORY,
    AGGREGATE_RULE,
    RawInventoryEntry,
    RawInventoryReport,
    RecordedRawInventory,
    aggregate_digest,
    inventory_raw_tree,
    render_verification,
    verify_raw_inventory,
)
from tests.support import create_governed_root, skip_windows_symlink_privilege_error

RUNNER = CliRunner()
REAL_RAW = AUTHORIZED_ROOT / "data" / "raw" / "yahoo"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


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
    root = create_governed_root(tmp_path / "project")
    raw = root / "data" / "raw" / "yahoo"
    (raw / "responses" / "sha256" / "0A").mkdir(parents=True)
    (raw / "responses" / "sha256" / "0A" / "0AFEED.json").write_bytes(b'{"chart": 1}\n')
    (raw / "responses" / "sha256" / "B2").mkdir(parents=True)
    (raw / "responses" / "sha256" / "B2" / "B2C0.json").write_bytes(b'{"chart": 2}\n')
    snapshots = raw / "manifests" / "snapshots" / "identity-sha256" / "11"
    snapshots.mkdir(parents=True)
    snapshot_file = snapshots / "11AB.json"
    snapshot_file.write_bytes(b'{"snapshot": true}\n')
    (raw / "manifests" / "runs" / "identity-sha256" / "22").mkdir(parents=True)
    (raw / "manifests" / "runs" / "identity-sha256" / "22" / "22CD.json").write_bytes(
        b'{"run": 1}\n'
    )
    marker = raw / "checkpoint3b-initial-backfill-attempt.json"
    marker.write_bytes(b'{"consumed": true}\n')
    return root, raw, _expected_for(root, raw, snapshot_file, marker)


def test_admitted_inventory_constants_match_the_governance_record() -> None:
    assert ADMITTED_RAW_INVENTORY.file_count == 62
    assert ADMITTED_RAW_INVENTORY.byte_total == 918_622
    assert ADMITTED_RAW_INVENTORY.aggregate_sha256 == (
        "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B"
    )
    assert ADMITTED_RAW_INVENTORY.snapshot_manifest_sha256.startswith("4CD1702F")
    assert ADMITTED_RAW_INVENTORY.attempt_marker_sha256.startswith("A5F2CF62")
    assert AGGREGATE_RULE == "path-sorted-upper"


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


@pytest.mark.skipif(not REAL_RAW.is_dir(), reason="admitted raw evidence is not present")
def test_admitted_raw_evidence_reconciles_on_this_machine() -> None:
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
        "mrie.cli.verify_raw_inventory", lambda r, p: verify_raw_inventory(r, p, expected)
    )
    result = RUNNER.invoke(app, ["evidence", "verify", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["status"] == "PASS"
    assert payload["file_count"] == 5
    human = RUNNER.invoke(app, ["evidence", "verify"])
    assert human.exit_code == 0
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


def test_doctor_raw_inventory_check_on_synthetic_and_real_roots(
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
    if REAL_RAW.is_dir():
        real_checks = {check.identifier: check for check in collect_checks(AUTHORIZED_ROOT)}
        assert real_checks["raw.inventory"].status.value in {"PASS", "WARN"}
        assert expected.file_count != ADMITTED_RAW_INVENTORY.file_count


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

    monkeypatch.setattr("mrie.doctor.verify_raw_inventory", lambda r, p: report_with("PASS"))
    assert _raw_inventory_check(root, None).status.value == "PASS"
    monkeypatch.setattr(
        "mrie.doctor.verify_raw_inventory",
        lambda r, p: report_with("WARN", ("Link count 2 for data/raw/yahoo/x.json",)),
    )
    warn = _raw_inventory_check(root, None)
    assert warn.status.value == "WARN"
    assert "1 entry(ies)" in warn.explanation

    def raise_os_error(r: Path, p: Path) -> RawInventoryReport:
        raise PermissionError("injected")

    monkeypatch.setattr("mrie.doctor.verify_raw_inventory", raise_os_error)
    failed = _raw_inventory_check(root, None)
    assert failed.status.value == "FAIL"
    assert "PermissionError" in failed.explanation
