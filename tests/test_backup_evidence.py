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


def _rehearse_args(root: Path, run_id: str, expected: tuple[str, int, int]) -> list[str]:
    aggregate, count, total = expected
    return [
        "-Mode",
        "Rehearse",
        "-Destination",
        str(root / "reports" / "backup_rehearsal" / "dest"),
        "-ProjectRoot",
        str(root),
        "-RunId",
        run_id,
        "-ExpectedRawAggregate",
        aggregate,
        "-ExpectedRawFileCount",
        str(count),
        "-ExpectedRawBytes",
        str(total),
    ]


def _result(root: Path, run_id: str) -> dict[str, object]:
    payload = json.loads(
        (root / "reports" / f"backup_{run_id}_result.json").read_text(encoding="utf-8")
    )
    assert isinstance(payload, dict)
    return payload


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
    (root / "data" / "private").mkdir(parents=True)
    (root / "data" / "private" / "ledger.jsonl").write_bytes(b'{"private": true}\n')
    (root / ".gitignore").write_text("data/\nreports/\n", encoding="utf-8")
    subprocess.run(["git", "init", "--quiet", "-b", "main", str(root)], check=True)
    _git(root, "config", "user.email", "synthetic@example.invalid")
    _git(root, "config", "user.name", "synthetic")
    _git(root, "add", "AGENTS.md", "pyproject.toml", "docs/ARCHITECTURE_BLUEPRINT.md", ".gitignore")
    _git(root, "commit", "--quiet", "-m", "synthetic baseline")
    return root


def test_script_static_boundaries() -> None:
    text = SCRIPT.read_text(encoding="utf-8")
    for required in (
        "M:\\Market Rotation Intelligence Engine",
        "MRIE_SECURE",
        "{73d9852e-d279-4337-8375-6da66d762103}",
        "{95efed31-6b17-4f6c-b270-d16290a97db1}",
        "A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18",
        "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B",
        "Run mode requires the exact authorized root",
        "Run mode destination must be exactly",
        "Run directory already exists and will not be reused",
        "Run mode excludes data\\private under the authorization record.",
        "Run mode generates its own run id; do not supply -RunId.",
        "Run mode refuses an elevated token.",
        "Result file already exists and will not be overwritten",
        "expected Healthy",
    ):
        assert required in text, required
    # Never enumerate the M: volume root, never delete, move, rename, or re-permission on the destination.
    for forbidden in (
        "Get-ChildItem -LiteralPath 'M:",
        "Get-ChildItem M:",
        "Get-ChildItem -LiteralPath $destinationRoot",
        "Move-Item",
        "Rename-Item",
        "Set-Acl",
        "Set-ItemProperty",
        "icacls",
        "attrib ",
        "takeown",
        "[System.IO.File]::Delete",
        "[System.IO.Directory]::Delete",
        "[System.IO.File]::Move",
        "Remove-Item -LiteralPath $runDir",
        "Remove-Item -LiteralPath $destinationRoot",
    ):
        assert forbidden not in text, forbidden
    assert text.count("Remove-Item") == 1  # only the in-root scratch clone
    for line in text.splitlines():
        if "Copy-Item" in line:
            assert "-Force" not in line, line
    # Destination and token refusals precede any Storage-module call.
    assert text.index("Run mode destination must be exactly") < text.index("Import-Module Storage")
    assert text.index("Run mode refuses an elevated token.") < text.index("Import-Module Storage")
    assert text.index("Run mode excludes data\\private") < text.index("Import-Module Storage")


def test_rehearsal_copies_verifies_and_recovers(synthetic_root: Path) -> None:
    expected = _aggregate(synthetic_root, "data/raw/yahoo")
    completed = _run(_rehearse_args(synthetic_root, "rehearsal-1", expected), cwd=synthetic_root)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    result = _result(synthetic_root, "rehearsal-1")
    assert result["status"] == "COMPLETED"
    assert result["mode"] == "Rehearse"
    assert result["write_started"] is True
    inventory = result["raw_inventory"]
    assert isinstance(inventory, dict)
    assert inventory["aggregate_sha256"] == expected[0]
    assert inventory["aggregate_rule"] == "path-sorted-upper"
    assert inventory["copied_aggregate_sha256"] == expected[0]
    recovery = result["recovery_test"]
    assert isinstance(recovery, dict)
    assert recovery["passed"] is True
    assert recovery["scratch_removed"] is True
    host = result["host"]
    assert isinstance(host, dict)
    assert host["ps_version"] and host["git"].startswith("git version")
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    run_dir = destination / "backups" / "rehearsal-1"
    copied = run_dir / "data" / "raw" / "yahoo" / "responses" / "sha256" / "ab" / "ABCDEF.json"
    assert (
        copied.read_bytes()
        == (synthetic_root / "data/raw/yahoo/responses/sha256/ab/ABCDEF.json").read_bytes()
    )
    assert (run_dir / "data" / "warehouse" / "mrie.duckdb").exists()
    assert (run_dir / "reports" / "review" / "bundle.zip").exists()
    assert not (run_dir / "data" / "private").exists()
    replica = json.loads((run_dir / "BACKUP_REPLICA.json").read_text(encoding="utf-8"))
    assert replica["not_authoritative"] is True
    assert replica["not_sealed_replica"] is True
    assert replica["source_head"] == _git(synthetic_root, "rev-parse", "HEAD")
    assert (run_dir / "repo" / f"mrie-{replica['source_head'][:7]}.bundle").exists()
    assert not (synthetic_root / "reports" / "backup_rehearsal" / "restore-rehearsal-1").exists()
    assert "data/private" not in json.dumps(replica)


def test_rehearsal_refuses_reused_run_directory(synthetic_root: Path) -> None:
    expected = _aggregate(synthetic_root, "data/raw/yahoo")
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    (destination / "backups" / "reused").mkdir(parents=True)
    completed = _run(_rehearse_args(synthetic_root, "reused", expected), cwd=synthetic_root)
    assert completed.returncode == 1
    result = _result(synthetic_root, "reused")
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert "will not be reused" in str(result["error"])
    assert not any((destination / "backups" / "reused").iterdir())


def test_rehearsal_stops_on_raw_inventory_mismatch(synthetic_root: Path) -> None:
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    completed = _run(
        _rehearse_args(synthetic_root, "mismatch", ("0" * 64, 2, 0)), cwd=synthetic_root
    )
    assert completed.returncode == 1
    result = _result(synthetic_root, "mismatch")
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert result["write_started"] is False
    assert not (destination / "backups").exists()


def test_existing_result_file_is_refused_and_left_unchanged(synthetic_root: Path) -> None:
    expected = _aggregate(synthetic_root, "data/raw/yahoo")
    existing = synthetic_root / "reports" / "backup_existing_result.json"
    existing.write_bytes(b'{"prior": "run"}\n')
    completed = _run(_rehearse_args(synthetic_root, "existing", expected), cwd=synthetic_root)
    assert completed.returncode == 1
    assert existing.read_bytes() == b'{"prior": "run"}\n'
    assert "will not be overwritten" in completed.stdout
    destination = synthetic_root / "reports" / "backup_rehearsal" / "dest"
    assert not (destination / "backups").exists()


def test_failure_after_write_leaves_partial_run_in_place(synthetic_root: Path) -> None:
    expected = _aggregate(synthetic_root, "data/raw/yahoo")
    # A pre-existing scratch restore directory makes the recovery step fail after the copy and bundle.
    (synthetic_root / "reports" / "backup_rehearsal" / "restore-partial").mkdir(parents=True)
    completed = _run(_rehearse_args(synthetic_root, "partial", expected), cwd=synthetic_root)
    assert completed.returncode == 1
    result = _result(synthetic_root, "partial")
    assert result["status"] == "PARTIAL_WRITE_STOPPED"
    assert result["write_started"] is True
    assert "Scratch restore directory already exists" in str(result["error"])
    run_dir = synthetic_root / "reports" / "backup_rehearsal" / "dest" / "backups" / "partial"
    assert (run_dir / "data" / "raw" / "yahoo" / "marker.json").exists()
    assert any((run_dir / "repo").glob("mrie-*.bundle"))
    assert not (run_dir / "BACKUP_REPLICA.json").exists()


def test_run_mode_refuses_private_scope(synthetic_root: Path) -> None:
    completed = _run(
        [
            "-Mode",
            "Run",
            "-Destination",
            "M:\\Market Rotation Intelligence Engine",
            "-ProjectRoot",
            str(synthetic_root),
            "-IncludePrivate",
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    assert "Run mode excludes data\\private" in completed.stdout
    results = list((synthetic_root / "reports").glob("backup_evidence-backup-*_result.json"))
    assert len(results) == 1
    result = json.loads(results[0].read_text(encoding="utf-8"))
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert result["destination_identity"] is None


def test_run_mode_refuses_supplied_run_id(synthetic_root: Path) -> None:
    completed = _run(
        [
            "-Mode",
            "Run",
            "-Destination",
            "M:\\Market Rotation Intelligence Engine",
            "-ProjectRoot",
            str(synthetic_root),
            "-RunId",
            "supplied",
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    result = _result(synthetic_root, "supplied")
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert "generates its own run id" in str(result["error"])
    assert result["destination_identity"] is None


def test_run_mode_refuses_non_authorized_root(synthetic_root: Path) -> None:
    completed = _run(
        [
            "-Mode",
            "Run",
            "-Destination",
            "M:\\Market Rotation Intelligence Engine",
            "-ProjectRoot",
            str(synthetic_root),
        ],
        cwd=synthetic_root,
    )
    assert completed.returncode == 1
    results = list((synthetic_root / "reports").glob("backup_evidence-backup-*_result.json"))
    assert len(results) == 1
    result = json.loads(results[0].read_text(encoding="utf-8"))
    assert result["status"] == "STOPPED_BEFORE_WRITE"
    assert "exact authorized root" in result["error"]
    assert result["destination_identity"] is None
