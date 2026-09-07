"""Adversarial tests for the pre-import revision source-only boundary."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest

import mrie.revision.run as revision_run_module
from mrie.revision.run import RevisionRunError
from mrie.revision.scope import (
    REVISION_RAW_EVIDENCE_ROOT,
    REVISION_SILVER_EVIDENCE_ROOT,
)
from scripts import revision_run as launcher

_TEST_BOOTSTRAP = (
    "import hashlib,sys;"
    "from pathlib import Path;"
    "p=sys.argv.pop(1);r=Path(sys.argv.pop(1));h=sys.argv.pop(1);"
    "b=sys.stdin.buffer.read();"
    "assert hashlib.sha256(b).hexdigest().upper()==h;"
    "g={'__name__':'_revision_launcher_test','__file__':p,'__package__':None,"
    "'__cached__':None,'__launcher_byte_count__':len(b)};"
    "exec(compile(b,p,'exec',dont_inherit=True),g,g);"
    "g['_prepare_synthetic_source_only_imports'](root=r,launcher_sha256=h);"
    "import mrie.revision.probe as probe;"
    "print(probe.VALUE)"
)


def _revision_arguments() -> tuple[str, ...]:
    return (
        "--prior-raw-snapshot-id",
        "raw-prior",
        "--prior-raw-manifest-sha256",
        "A" * 64,
        "--prior-silver-snapshot-id",
        "silver-prior",
        "--prior-silver-manifest-sha256",
        "B" * 64,
        "--later-raw-snapshot-id",
        "raw-later",
        "--later-raw-manifest-sha256",
        "C" * 64,
        "--later-silver-snapshot-id",
        "silver-later",
        "--later-silver-manifest-sha256",
        "D" * 64,
    )


def _source_only_project(tmp_path: Path) -> tuple[Path, bytes, str]:
    root = tmp_path / "project"
    sources = {
        "src/mrie/__init__.py": b'"""Synthetic MRIE package."""\n',
        "src/mrie/revision/__init__.py": b'"""Synthetic revision package."""\n',
        "src/mrie/revision/probe.py": b"VALUE = 'VERIFIED_MEMORY_SOURCE'\n",
    }
    for relative, payload in sources.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    launcher_payload = Path(launcher.__file__).read_bytes()
    digest = hashlib.sha256(launcher_payload).hexdigest().upper()
    launcher_path = root / launcher.LAUNCHER_RELATIVE_PATH
    launcher_path.parent.mkdir(parents=True, exist_ok=True)
    launcher_path.write_bytes(launcher_payload)
    authority_path = root / launcher.SYNTHETIC_AUTHORITY_RELATIVE_PATH
    authority_path.parent.mkdir(parents=True, exist_ok=True)
    authority_path.write_bytes(
        launcher.canonical_synthetic_launcher_authority_bytes(
            root=root,
            launcher_sha256=digest,
        )
    )
    (root / ".venv/Lib/site-packages").mkdir(parents=True)
    (root / ".gitignore").write_text(
        ".venv/\n*.pyc\n*.pyd\n__pycache__/\nsrc/sitecustomize.py\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "init", "--quiet"], cwd=root, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "core.autocrlf", "false"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    subprocess.run(["git", "add", "--all"], cwd=root, check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=MRIE Test",
            "-c",
            "user.email=mrie-test@example.invalid",
            "commit",
            "--quiet",
            "-m",
            "synthetic source-only root",
        ],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return root, launcher_payload, digest


def _run_source_only_probe(
    root: Path,
    launcher_payload: bytes,
    digest: str,
    *,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-B",
            "-P",
            "-c",
            _TEST_BOOTSTRAP,
            str(root / launcher.LAUNCHER_RELATIVE_PATH),
            str(root),
            digest,
        ],
        input=launcher_payload,
        capture_output=True,
        env=environment,
        check=False,
        timeout=30,
    )


def test_exact_command_hashes_before_start_and_streams_launcher_over_stdin() -> None:
    command = launcher.exact_launcher_command(
        launcher_sha256="A" * 64,
        prior_raw_snapshot_id="raw-prior",
        prior_raw_manifest_sha256="B" * 64,
        prior_silver_snapshot_id="silver-prior",
        prior_silver_manifest_sha256="C" * 64,
        later_raw_snapshot_id="raw-later",
        later_raw_manifest_sha256="D" * 64,
        later_silver_snapshot_id="silver-later",
        later_silver_manifest_sha256="E" * 64,
    )

    assert "-I -S -B -P" in command
    assert "$bytes=[IO.File]::ReadAllBytes($launcher)" in command
    assert "$psi.RedirectStandardInput=$true" in command
    assert "$process.StandardInput.BaseStream.Write($bytes,0,$bytes.Length)" in command
    assert "ToBase64String" not in command
    assert "scripts\\revision_run.py" in command
    assert "--created-at" not in command


def test_launcher_parser_accepts_only_lineage_and_rejects_legacy_creation_time() -> None:
    launcher_sha256 = "A" * 64
    revision_arguments, parsed_launcher_sha256 = launcher._parse_exact_arguments(
        (*_revision_arguments(), "--launcher-sha256", launcher_sha256)
    )

    assert revision_arguments == _revision_arguments()
    assert parsed_launcher_sha256 == launcher_sha256
    with pytest.raises(SystemExit, match="fixed revision command shape"):
        launcher._parse_exact_arguments(
            (
                *_revision_arguments(),
                "--created-at",
                "2026-09-07T12:00:00+00:00",
                "--launcher-sha256",
                launcher_sha256,
            )
        )


@pytest.mark.parametrize(
    "arguments",
    (
        (*_revision_arguments(), "--raw-path", "data/private"),
        (*_revision_arguments(), "--created-at", "2026-09-07T12:00:00+00:00"),
        (
            "--prior-lineage",
            "data/private/prior.json",
            "--later-lineage",
            "data/private/later.json",
            "--created-at",
            "2026-09-07T12:00:00+00:00",
        ),
        (
            *_revision_arguments()[:1],
            "data/private/secret.json",
            *_revision_arguments()[2:],
        ),
    ),
)
def test_fixed_revision_command_rejects_caller_paths_before_runtime_access(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    arguments: tuple[str, ...],
) -> None:
    runtime_reached = False

    def forbidden_runtime(_root: Path) -> str:
        nonlocal runtime_reached
        runtime_reached = True
        raise AssertionError("invalid caller path reached runtime access")

    monkeypatch.setattr(
        revision_run_module,
        "require_revision_source_only_runtime",
        forbidden_runtime,
    )

    with pytest.raises(RevisionRunError, match=r"fixed command shape|lineage"):
        revision_run_module.run_cli(
            arguments,
            root=tmp_path,
            launcher_sha256="A" * 64,
            source_inventory_sha256="B" * 64,
        )
    assert runtime_reached is False
    assert Path("data/raw/yahoo") == REVISION_RAW_EVIDENCE_ROOT
    assert Path("data/silver") == REVISION_SILVER_EVIDENCE_ROOT


def test_outer_hash_gate_never_executes_modified_launcher(tmp_path: Path) -> None:
    launcher_path = tmp_path / "revision_run.py"
    marker = tmp_path / "modified-launcher-executed"
    reviewed = b"raise AssertionError('reviewed placeholder')\n"
    launcher_path.write_bytes(reviewed)
    reviewed_sha256 = hashlib.sha256(reviewed).hexdigest().upper()
    launcher_path.write_text(
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).write_text('executed', encoding='utf-8')\n",
        encoding="utf-8",
    )
    command = launcher.verified_launcher_bootstrap_command(
        python_executable=Path(sys.executable),
        launcher_path=launcher_path,
        launcher_sha256=reviewed_sha256,
        prior_raw_snapshot_id="raw-prior",
        prior_raw_manifest_sha256="A" * 64,
        prior_silver_snapshot_id="silver-prior",
        prior_silver_manifest_sha256="B" * 64,
        later_raw_snapshot_id="raw-later",
        later_raw_manifest_sha256="C" * 64,
        later_silver_snapshot_id="silver-later",
        later_silver_manifest_sha256="D" * 64,
    )

    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )

    assert completed.returncode != 0
    assert not marker.exists()


def test_real_isolated_subprocess_executes_only_verified_memory_source(
    tmp_path: Path,
) -> None:
    root, payload, digest = _source_only_project(tmp_path)

    completed = _run_source_only_probe(root, payload, digest)

    assert completed.returncode == 0, completed.stderr.decode(errors="replace")
    assert completed.stdout.strip() == b"VERIFIED_MEMORY_SOURCE"
    assert not tuple((root / "src").rglob("*.pyc"))


def test_sitecustomize_that_wins_normal_startup_cannot_execute_before_gate(
    tmp_path: Path,
) -> None:
    root, payload, digest = _source_only_project(tmp_path)
    marker = tmp_path / "sitecustomize-executed"
    sitecustomize = root / "src/sitecustomize.py"
    sitecustomize.write_text(
        "import os\n"
        "from pathlib import Path\n"
        "Path(os.environ['MRIE_REVISION_SENTINEL']).write_text('executed', "
        "encoding='utf-8')\n",
        encoding="utf-8",
    )
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(root / "src")
    environment["MRIE_REVISION_SENTINEL"] = str(marker)

    control = subprocess.run(
        [sys.executable, "-B", "-c", "pass"],
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=30,
    )
    assert control.returncode == 0
    assert marker.read_text(encoding="utf-8") == "executed"
    marker.unlink()

    completed = _run_source_only_probe(
        root,
        payload,
        digest,
        environment=environment,
    )

    assert completed.returncode != 0
    assert b"adjacent Python source" in completed.stderr
    assert not marker.exists()


@pytest.mark.parametrize(
    ("relative_path", "message"),
    (
        ("src/mrie/revision/shadow.cp312-win_amd64.pyd", "extension-module"),
        ("src/mrie/revision/shadow.pyc", "bytecode shadow"),
        ("src/mrie/revision/__pycache__", "bytecode cache"),
    ),
)
def test_preimport_inventory_rejects_ignored_shadow_artifacts(
    tmp_path: Path,
    relative_path: str,
    message: str,
) -> None:
    root, _payload, _digest = _source_only_project(tmp_path)
    shadow = root / relative_path
    if shadow.name == "__pycache__":
        shadow.mkdir()
    else:
        shadow.parent.mkdir(parents=True, exist_ok=True)
        shadow.write_bytes(b"ignored-executable-shadow")

    with pytest.raises(SystemExit, match=message):
        launcher.reject_importable_source_shadows(
            root,
            (
                "src/mrie/__init__.py",
                "src/mrie/revision/__init__.py",
                "src/mrie/revision/probe.py",
            ),
        )


def test_finder_attests_exact_source_and_rejects_unapproved_module(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    sources = {
        "src/mrie/__init__.py": b"",
        "src/mrie/revision/__init__.py": b"",
        "src/mrie/revision/probe.py": b"VALUE = 1\n",
    }
    finder = launcher.ExactMrieSourceFinder(
        root,
        sources,
        launcher_sha256="A" * 64,
    )

    spec = finder.find_spec("mrie.revision.probe")

    assert spec is not None
    attestation = cast(Any, spec.loader).mrie_source_only_attestation
    assert attestation[0] == launcher.SOURCE_ONLY_SCHEMA_VERSION
    assert attestation[1] == str(launcher.LAUNCHER_RELATIVE_PATH)
    assert attestation[2] == "A" * 64
    assert attestation[4] == "src/mrie/revision/probe.py"
    assert attestation[5] == hashlib.sha256(sources[attestation[4]]).hexdigest().upper()
    with pytest.raises(ModuleNotFoundError, match="outside the verified"):
        finder.find_spec("mrie.revision.unapproved")
