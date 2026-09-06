"""Tests for scripts/backup_evidence.ps1 (Tier 1 backup tool, rehearsed only in-root)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "backup_evidence.ps1"

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows PowerShell tool")


def _powershell() -> str:
    for candidate in ("powershell.exe", "pwsh.exe", "pwsh"):
        found = shutil.which(candidate)
        if found:
            return found
    pytest.skip("No PowerShell host available")


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k not in {"FORCE_COLOR", "COLORTERM"}}
    return subprocess.run(
        [
            _powershell(),
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(SCRIPT),
            *args,
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
        timeout=600,
    )


def _git(root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    )
    return completed.stdout.strip()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def _aggregate(root: Path, tree: str) -> tuple[str, int, int]:
    base = root / tree
    entries: list[tuple[str, int, str]] = []
    for file in sorted(p for p in base.rglob("*") if p.is_file()):
        relative = file.relative_to(root).as_posix()
        entries.append((relative, file.stat().st_size, _sha256(file)))
    # Recorded convention: lines "FILE_SHA256  BYTE_COUNT  PATH\n" in ordinal path order, upper hex.
    entries.sort(key=lambda item: item[0])
    lines = [f"{sha}  {size}  {relative}\n" for relative, size, sha in entries]
    return (
        hashlib.sha256("".join(lines).encode("utf-8")).hexdigest().upper(),
        len(entries),
        sum(size for _, size, _ in entries),
    )


@pytest.fixture
def synthetic_root(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / "docs").mkdir(parents=True)
    (root / "AGENTS.md").write_text("# synthetic\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='synthetic'\n", encoding="utf-8")
    (root / "docs" / "ARCHITECTURE_BLUEPRINT.md").write_text("# blueprint\n", encoding="utf-8")
    raw = root / "data" / "raw" / "yahoo" / "responses" / "sha256" / "ab"
    raw.mkdir(parents=True)
    (raw / "ABCDEF.json").write_bytes(b'{"chart": {"result": []}}\n')
    (root / "data" / "raw" / "yahoo" / "marker.json").write_bytes(b'{"consumed": true}\n')
    (root / "data" / "warehouse").mkdir(parents=True)
    (root / "data" / "warehouse" / "mrie.duckdb").write_bytes(b"DUCK" * 64)
    (root / "reports" / "review").mkdir(parents=True)
    (root / "reports" / "review" / "bundle.zip").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
    (root / ".gitignore").write_text("data/\nreports/\n", encoding="utf-8")
    subprocess.run(["git", "init", "--quiet", "-b", "main", str(root)], check=True)
    _git(root, "config", "user.email", "synthetic@example.invalid")
    _git(root, "config", "user.name", "synthetic")
    _git(root, "add", "AGENTS.md", "pyproject.toml", "docs/ARCHITECTURE_BLUEPRINT.md", ".gitignore")
    _git(root, "commit", "--quiet", "-m", "synthetic baseline")
    return root


def test_script_static_boundaries() -> None:
    text = SCRIPT.read_text(encoding="utf-8")
    assert "M:\\Market Rotation Intelligence Engine" in text
    assert "MRIE_SECURE" in text
    assert "{73d9852e-d279-4337-8375-6da66d762103}" in text
    assert "{95efed31-6b17-4f6c-b270-d16290a97db1}" in text
    assert "A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18" in text
    assert "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B" in text
    # Never enumerate the M: volume root and never delete on the destination.
    assert "Get-ChildItem -LiteralPath 'M:" not in text
    assert "Get-ChildItem M:" not in text
    assert "Remove-Item -LiteralPath $runDir" not in text
    assert "Remove-Item -LiteralPath $destinationRoot" not in text
    assert text.count("Remove-Item") == 1  # only the in-root scratch clone
    assert "Run mode requires the exact authorized root" in text
    assert "Run mode destination must be exactly" in text
    assert "Run directory already exists and will not be reused" in text


def test_rehearsal_copies_verifies_and_recovers(synthetic_root: Path) -> None:
    aggregate, count, total = _aggregate(synthetic_root, "data/raw/yahoo")
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    completed = _run(
        [
            "-Mode",
            "Rehearse",
            "-Destination",
            str(destination),
            "-ProjectRoot",
            str(synthetic_root),
            "-RunId",
            "rehearsal-1",
            "-ExpectedRawAggregate",
            aggregate,
            "-ExpectedRawFileCount",
            str(count),
            "-ExpectedRawBytes",
            str(total),
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    result = json.loads(
        (synthetic_root / "reports" / "backup_rehearsal-1_result.json").read_text(encoding="utf-8")
    )
    assert result["status"] == "COMPLETED"
    assert result["mode"] == "Rehearse"
    assert result["write_started"] is True
    assert result["raw_inventory"]["aggregate_sha256"] == aggregate
    assert result["raw_inventory"]["aggregate_rule"] == "path-sorted-upper"
    assert result["raw_inventory"]["copied_aggregate_sha256"] == aggregate
    assert result["recovery_test"]["passed"] is True
    assert result["recovery_test"]["scratch_removed"] is True
    run_dir = destination / "backups" / "rehearsal-1"
    copied = run_dir / "data" / "raw" / "yahoo" / "responses" / "sha256" / "ab" / "ABCDEF.json"
    assert (
        copied.read_bytes()
        == (synthetic_root / "data/raw/yahoo/responses/sha256/ab/ABCDEF.json").read_bytes()
    )
    assert (run_dir / "data" / "warehouse" / "mrie.duckdb").exists()
    assert (run_dir / "reports" / "review" / "bundle.zip").exists()
    replica = json.loads((run_dir / "BACKUP_REPLICA.json").read_text(encoding="utf-8"))
    assert replica["not_authoritative"] is True
    assert replica["not_sealed_replica"] is True
    assert replica["source_head"] == _git(synthetic_root, "rev-parse", "HEAD")
    assert (run_dir / "repo" / f"mrie-{replica['source_head'][:7]}.bundle").exists()
    assert not (synthetic_root / "reports" / "backup_rehearsal" / "restore-rehearsal-1").exists()
    assert "data/private" not in json.dumps(replica)


def test_rehearsal_refuses_reused_run_directory(synthetic_root: Path) -> None:
    aggregate, count, total = _aggregate(synthetic_root, "data/raw/yahoo")
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    (destination / "backups" / "reused").mkdir(parents=True)
    completed = _run(
        [
            "-Mode",
            "Rehearse",
            "-Destination",
            str(destination),
            "-ProjectRoot",
            str(synthetic_root),
            "-RunId",
            "reused",
            "-ExpectedRawAggregate",
            aggregate,
            "-ExpectedRawFileCount",
            str(count),
            "-ExpectedRawBytes",
            str(total),
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    result = json.loads(
        (synthetic_root / "reports" / "backup_reused_result.json").read_text(encoding="utf-8")
    )
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert "will not be reused" in result["error"]
    assert not any((destination / "backups" / "reused").iterdir())


def test_rehearsal_stops_on_raw_inventory_mismatch(synthetic_root: Path) -> None:
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    completed = _run(
        [
            "-Mode",
            "Rehearse",
            "-Destination",
            str(destination),
            "-ProjectRoot",
            str(synthetic_root),
            "-RunId",
            "mismatch",
            "-ExpectedRawAggregate",
            "0" * 64,
            "-ExpectedRawFileCount",
            "2",
            "-ExpectedRawBytes",
            "0",
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    result = json.loads(
        (synthetic_root / "reports" / "backup_mismatch_result.json").read_text(encoding="utf-8")
    )
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert result["write_started"] is False
    assert not (destination / "backups").exists()


def test_run_mode_refuses_non_authorized_root(synthetic_root: Path) -> None:
    completed = _run(
        [
            "-Mode",
            "Run",
            "-Destination",
            "M:\\Market Rotation Intelligence Engine",
            "-ProjectRoot",
            str(synthetic_root),
            "-RunId",
            "run-refused",
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    result = json.loads(
        (synthetic_root / "reports" / "backup_run-refused_result.json").read_text(encoding="utf-8")
    )
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert "exact authorized root" in result["error"]
    assert result["destination_identity"] is None
