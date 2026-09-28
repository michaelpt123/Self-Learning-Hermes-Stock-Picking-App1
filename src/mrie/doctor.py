"""Read-only MRIE engineering-foundation diagnostics."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path, PureWindowsPath
from typing import Final

from mrie import __version__
from mrie.errors import (
    DoctorError,
    GovernedFileError,
    MrieError,
    PathContainmentError,
    ProjectRootError,
)
from mrie.gold.manifests import GOLD_MANIFEST_NAME, load_gold_manifest
from mrie.paths import (
    AUTHORIZED_ROOT,
    GOVERNED_MARKERS,
    GovernedDirectoryEntry,
    hold_governed_directory_inventory,
    inspect_existing_components,
    is_path_within,
    is_reparse_stat,
    resolve_project_path,
    resolve_project_path_lexically,
    safe_read_bytes,
    safe_read_text,
    validate_project_root,
)
from mrie.settings import Settings, load_settings
from mrie.silver.manifests import (
    MANIFEST_DIRECTORY_NAME,
    SNAPSHOT_MANIFEST_NAME,
    load_silver_snapshot_manifest,
)
from mrie.sources.adapter import installed_yfinance_version
from mrie.sources.mapping import YFinanceMapping, load_yfinance_mapping
from mrie.sources.verification import verify_current_raw_inventory
from mrie.warehouse import WarehouseStatus, read_database_status

CURRENT_CHECKPOINT: Final[str] = (
    "IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof"
)
CURRENT_PHASE_SUBSTRING: Final[str] = (
    "**Active checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`"
)
CURRENT_CANDIDATE_STATUS: Final[str] = (
    "IR-S1 Replacement Full Candidate 41 — OFFLINE / GOVERNED_LIFECYCLE / "
    "CURRENT_PHASE_CONTROLLED / NO_TIER_1_AUTHORITY"
)
CURRENT_CANDIDATE_CONTROL_ANCHOR: Final[str] = (
    "**Current correction candidate:** Candidate 41 is governed exclusively by the sole "
    "lifecycle marker below. Candidate 40 is rejected, unexecuted, not accepted, and must "
    "never be executed. No Tier 1 authority exists."
)
CURRENT_CANDIDATE_ACTIVE_TOKEN: Final[str] = "CANDIDATE_41_GOVERNED_LIFECYCLE"
CURRENT_CANDIDATE_ACTIVE_ANCHOR: Final[str] = (
    "**Active checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic "
    "Proof` — `ACTIVE / CANDIDATE_41_GOVERNED_LIFECYCLE`. Historical candidate "
    "dispositions are preserved in the checkpoint record below. Candidate 41's current "
    "review, acceptance, and authorization state is carried only by the sole lifecycle line "
    "below. This checkpoint creates no live-egress, real-firewall, elevation, host-security, "
    "or Tier 1 authority."
)
CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR: Final[str] = (
    "**Candidate 41 bounded offline correction authorization:** On September 28, 2026, after "
    "the continuity handoff stated Candidate 40's exact review rejection and the narrowly "
    'bounded correction direction, the user stated exactly: "ok let\'s continue". In that '
    "direct context this authorizes only the Tier 3 Candidate 40 rejection record, replacement "
    "of the two stale dynamic `Latest` labels with fixed Candidate-40-relative historical "
    "facts, complete-document accepted/authorized semantic assertions, focused regression "
    "updates, repinning, static/parse-only verification, Candidate 41 exact freeze, governance "
    "recording, and evidence commit. It creates no acceptance, execution, or Tier 1 authority; "
    "the sole lifecycle line above governs current state."
)
CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR: Final[str] = (
    "**Latest offline freeze:** Candidate 41's exact nine-file identity table, ordered compact "
    "manifest, whole-document template digest, fixed Candidate-40-relative historical facts, "
    "complete-document semantic assertions, and focused regression fingerprints are preserved "
    "in [`manifests/ir_s1_replacement_full_candidate_41_static_freeze.md`](manifests/ir_s1_"
    "replacement_full_candidate_41_static_freeze.md). Its production doctor binds the complete "
    "canonical phase-document bytes after replacing only the sole exact lifecycle line with "
    "one fixed placeholder, rejects the obsolete dynamic `Latest reviewed candidate` and "
    "`Latest static-review outcome` labels, and verifies the exact current-candidate semantic "
    "line inventory for each lifecycle state. To avoid a circular identity dependency, this "
    "self-bound phase document intentionally does not duplicate Candidate 41's candidate-"
    "manifest digest; the exact manifest bytes and SHA-256 remain frozen in the linked record. "
    "Current review, acceptance, and authorization state is governed exclusively by the sole "
    "lifecycle line above. Candidate 36's retired disposition and Candidates 37 through 40's "
    "rejected "
    "dispositions remain preserved."
)
CURRENT_CANDIDATE_40_ACCEPTED_BASELINE_ANCHOR: Final[str] = (
    "**Candidate 40 historical accepted-review baseline:** At Candidate 40's freeze-preparation "
    "milestone, the most recent approved-and-accepted candidate was Candidate 36: `INDEPENDENTLY_"
    "APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_"
    "AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY`. Its fresh independent GPT-5.6 Sol / Ultra "
    "read-only exact-byte review used three independent tracks plus root reconciliation and "
    "approved exact commit `f887cd02ee78cdc5483de515d36010fd3661629d`, parent "
    "`4b3d386c190f92a5172a4eeb5df1c8b12dd1b61d`, tree "
    "`b2401ab7ebba6f25a9041ba1d0346e059f0868b6`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `376A449074469864495B8DB5A385DA25C8AFF329147BD8EE9A378986FA0A8C48`. "
    "Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_36_acceptance.md`]"
    "(manifests/ir_s1_replacement_full_candidate_36_acceptance.md). The later exact runtime "
    "attempt failed during initial security and now controls Candidate 36's retired status."
)
CURRENT_CANDIDATE_40_PREDECESSOR_REVIEW_ANCHOR: Final[str] = (
    "**Candidate 40 predecessor static-review outcome:** Before Candidate 40 was prepared, "
    "Candidate 39 received `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3` from a fresh independent "
    "GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus "
    "root reconciliation of exact commit `6333a80024e1619378215258c2cc99aba9b3300b`, parent "
    "`cf49590a1e94694fdec07948730a177ad970845f`, tree "
    "`84e0f8a3d78b83943e1ed0a7ef00fbb764b54d5b`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `E0D187B39E083541575BCD60AE4442573611E482829D8BCB9A19BFE2BA123D72`. "
    "Its exact-case and literal-`Candidate 39` inventory admitted equivalent contradictory "
    "authority text that used aliases, case changes, Unicode spacing, or pronouns. Exact "
    "evidence is in [`manifests/ir_s1_replacement_full_candidate_39_rejection.md`]"
    "(manifests/ir_s1_replacement_full_candidate_39_rejection.md). Candidate 39 is rejected, "
    "unexecuted, not accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_40_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 40 independent review outcome:** Candidate 40 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "review of exact commit `c3149a636dd2b6655eb6eba52b628e7c323bce6c`, parent "
    "`6333a80024e1619378215258c2cc99aba9b3300b`, tree "
    "`d6e34db935afeb2905f682513707eda924ed1140`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `E0DD71F2E947F0DB2266248DA5FCE34C8A190ED174FDED6109A708886655EA7B`. "
    "Its normalized whole-document digest froze two dynamic labels that necessarily became "
    "stale after review, so an accepted or authorized lifecycle-only transition could pass "
    "while the canonical authority document was internally inconsistent. Exact evidence is "
    "in [`manifests/ir_s1_replacement_full_candidate_40_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_40_rejection.md). Candidate 40 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS: Final[tuple[str, ...]] = (
    "**Latest reviewed candidate:**",
    "**Latest static-review outcome:**",
)
CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER: Final[str] = (
    "**Candidate 41 lifecycle:** `<GOVERNED_CANDIDATE_41_LIFECYCLE_PLACEHOLDER>`."
)
CURRENT_PHASE_TEMPLATE_BYTES: Final[int] = 172_166
CURRENT_PHASE_TEMPLATE_SHA256: Final[str] = (
    "8EDBFCDA7D39B6F788012F22451CA8F17B47E46E99E395E176C5164B4D8CB9EC"
)
CURRENT_CANDIDATE_PHASE_ANCHORS: Final[tuple[str, ...]] = (
    "Candidate 9 also must not be rerun.",
    "Candidate 10 is retired and must not be rerun.",
    "Candidate 11 is rejected and must never be executed.",
    "Candidate 12 is rejected and must never be executed.",
    "Candidate 13 is rejected and must never be executed.",
    "Candidate 14 is retired and must not be rerun.",
    "Candidate 15 is rejected and must never be executed.",
    "Candidate 16 is not runtime approved, is retired, and must not be rerun.",
    "Candidate 17 is rejected and must never be executed.",
    "Candidate 18 is rejected and must never be executed.",
    "Candidate 19 is rejected and must never be executed.",
    "Candidate 20 is rejected and must never be executed.",
    "Candidate 21 is retired from execution and must not be rerun.",
    "Candidate 22 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 23 is rejected and must never be executed.",
    "Candidate 24 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 24 is not runtime approved, is retired, and must not be rerun.",
    "Candidate 25 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 25 is not runtime approved, is retired, and must not be rerun.",
    "Candidate 26 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 26 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 27 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 27 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 28 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 28 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 29 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 29 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 30 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 30 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 31 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 31 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 32 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 32 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 33 is not runtime approved, is retired, and must not be rerun.",
    "Candidate 34 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 34 is not runtime approved, is retired, and must not be rerun.",
    "Candidate 35 is frozen for fresh independent exact-byte static review only and remains unexecuted, not accepted, and not executable.",
    "Candidate 35 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 36 is retired and must not be rerun.",
    "Candidate 37 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 38 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 39 is rejected, unexecuted, not accepted, and must never be executed.",
    "Candidate 40 is rejected, unexecuted, not accepted, and must never be executed.",
)
CURRENT_CANDIDATE_LIFECYCLE_ANCHORS: Final[tuple[tuple[str, str], ...]] = (
    (
        "PENDING_FRESH_INDEPENDENT_REVIEW",
        "**Candidate 41 lifecycle:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / "
        "NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`.",
    ),
    (
        "INDEPENDENTLY_APPROVED_AND_ACCEPTED",
        "**Candidate 41 lifecycle:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / "
        "UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY`.",
    ),
    (
        "SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION",
        "**Candidate 41 lifecycle:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / "
        "SEPARATELY_AUTHORIZED / ONE_EXACT_BOUNDED_OFFLINE_EXECUTION / UNEXECUTED / "
        "EXECUTABLE_ONCE / NO_TIER_1_AUTHORITY`.",
    ),
)
DEFAULT_SILVER_PATH: Final[Path] = Path("data/silver")
DEFAULT_GOLD_PATH: Final[Path] = Path("data/gold")
DATA_SUFFIXES: Final[set[str]] = {".duckdb", ".parquet", ".arrow", ".feather"}
SKIPPED_DIRECTORIES: Final[set[str]] = {
    ".git",
    ".venv",
    ".venv.phase1d-previous",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".hypothesis",
}
GOVERNED_DOCTOR_FILES: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "pyproject.toml",
    "docs/ARCHITECTURE_BLUEPRINT.md",
    "requirements.lock",
    "docs/manifests/phase3b_dependency_lock.md",
    "docs/CURRENT_PHASE.md",
    "config/base.yaml",
    "config/sources/yfinance.v1.yaml",
    ".env.example",
)


class DoctorAccessMode(StrEnum):
    """Explicit filesystem-access boundary for doctor diagnostics."""

    FULL = "FULL"
    OFFLINE_NO_PROTECTED_DATA = "OFFLINE_NO_PROTECTED_DATA"


class CheckStatus(StrEnum):
    """Stable doctor-check statuses."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"
    INFO = "INFO"


@dataclass(frozen=True, slots=True)
class DoctorCheck:
    """One stable diagnostic result."""

    identifier: str
    status: CheckStatus
    explanation: str


@dataclass(frozen=True, slots=True)
class ProjectScan:
    """Evidence from a recursive scan that never follows reparse entries."""

    artifacts: tuple[Path, ...]
    reparse_entries: tuple[Path, ...]
    errors: tuple[str, ...]


def _project_scan_from_entries(
    entries: tuple[GovernedDirectoryEntry, ...],
) -> ProjectScan:
    """Classify one already-retained project-tree inventory."""
    artifacts: list[Path] = []
    reparse_entries: list[Path] = []
    for entry in entries:
        if is_reparse_stat(entry.stat_result):
            reparse_entries.append(entry.path)
            continue
        if not stat.S_ISREG(entry.stat_result.st_mode):
            continue
        suffix = entry.path.suffix.casefold()
        if suffix in DATA_SUFFIXES or entry.name.casefold().endswith((".duckdb.wal", ".wal")):
            artifacts.append(entry.path)
    return ProjectScan(tuple(sorted(artifacts)), tuple(sorted(reparse_entries)), ())


def _merge_project_scans(*scans: ProjectScan) -> ProjectScan:
    """Merge independent scan evidence without discarding any failure signal."""
    return ProjectScan(
        tuple(sorted({path for scan in scans for path in scan.artifacts})),
        tuple(sorted({path for scan in scans for path in scan.reparse_entries})),
        tuple(sorted({error for scan in scans for error in scan.errors})),
    )


@dataclass(frozen=True, slots=True)
class DoctorReport:
    """Complete diagnostic report."""

    tool_version: str
    current_checkpoint: str
    overall_status: str
    counts: dict[str, int]
    checks: tuple[DoctorCheck, ...]

    @property
    def exit_code(self) -> int:
        """Return one only when at least one check failed."""
        return 1 if self.counts[CheckStatus.FAIL] else 0

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible report fields."""
        return {
            "tool_version": self.tool_version,
            "current_checkpoint": self.current_checkpoint,
            "overall_status": self.overall_status,
            "counts": self.counts,
            "checks": [asdict(check) for check in self.checks],
        }

    def to_json(self) -> str:
        """Serialize the report deterministically."""
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=False)


def _result(identifier: str, condition: bool, passed: str, failed: str) -> DoctorCheck:
    return DoctorCheck(
        identifier,
        CheckStatus.PASS if condition else CheckStatus.FAIL,
        passed if condition else failed,
    )


def _current_candidate_semantics_are_consistent(
    current_phase_text: str,
    lifecycle_anchor: str,
) -> bool:
    """Require the complete Candidate 41 document to express one coherent current state."""
    lines = current_phase_text.splitlines()
    required_non_lifecycle_lines = (
        CURRENT_CANDIDATE_CONTROL_ANCHOR,
        CURRENT_CANDIDATE_ACTIVE_ANCHOR,
        CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
        CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
        CURRENT_CANDIDATE_40_ACCEPTED_BASELINE_ANCHOR,
        CURRENT_CANDIDATE_40_PREDECESSOR_REVIEW_ANCHOR,
        CURRENT_CANDIDATE_40_REJECTION_ANCHOR,
    )
    if any(lines.count(anchor) != 1 for anchor in required_non_lifecycle_lines):
        return False
    if any(label in current_phase_text for label in CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS):
        return False
    candidate_41_line = re.compile(r"candidate(?:[\t ]|\u00a0)+41", re.IGNORECASE)
    actual_candidate_lines = [line for line in lines if candidate_41_line.search(line)]
    expected_candidate_lines = [
        CURRENT_CANDIDATE_CONTROL_ANCHOR,
        CURRENT_CANDIDATE_ACTIVE_ANCHOR,
        lifecycle_anchor,
        CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
        CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
    ]
    return Counter(actual_candidate_lines) == Counter(expected_candidate_lines)


def _current_candidate_lifecycle_state(current_phase_text: str) -> str | None:
    """Return the Candidate 41 state only for exact bytes and coherent whole-document facts."""
    matched = [
        (state, anchor)
        for state, anchor in CURRENT_CANDIDATE_LIFECYCLE_ANCHORS
        if current_phase_text.count(anchor) == 1
    ]
    if len(matched) != 1:
        return None
    state, lifecycle_anchor = matched[0]
    normalized_phase = current_phase_text.replace(
        lifecycle_anchor,
        CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER,
        1,
    )
    normalized_bytes = normalized_phase.encode("utf-8")
    if len(normalized_bytes) != CURRENT_PHASE_TEMPLATE_BYTES:
        return None
    if hashlib.sha256(normalized_bytes).hexdigest().upper() != CURRENT_PHASE_TEMPLATE_SHA256:
        return None
    if not _current_candidate_semantics_are_consistent(current_phase_text, lifecycle_anchor):
        return None
    return state


def _git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", *arguments],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except OSError as exc:
        raise DoctorError("Git could not be invoked for a read-only doctor check.") from exc


def _git_output(root: Path, *arguments: str) -> tuple[bool, str]:
    completed = _git(root, *arguments)
    return completed.returncode == 0, completed.stdout.strip()


def _is_root_reparse(root: Path) -> bool:
    return is_reparse_stat(os.lstat(root))


DEFAULT_RAW_PATH: Final[Path] = Path("data/raw/yahoo")
"""Governed raw path used by ``raw.inventory`` when configuration does not validate."""


def _raw_inventory_check(root: Path, settings: Settings | None) -> DoctorCheck:
    """Reconcile the admitted raw inventory by re-hashing; absence is informational."""
    identifier = "raw.inventory"
    raw_path = DEFAULT_RAW_PATH if settings is None else settings.source.raw_path
    try:
        report = verify_current_raw_inventory(root, raw_path)
    except (MrieError, OSError) as exc:
        return DoctorCheck(
            identifier,
            CheckStatus.FAIL,
            f"Raw inventory could not be evaluated safely ({type(exc).__name__}).",
        )
    if report.status == "ABSENT":
        return DoctorCheck(identifier, CheckStatus.INFO, "No raw evidence inventory is present.")
    if report.status == "PASS":
        return DoctorCheck(
            identifier,
            CheckStatus.PASS,
            f"Raw inventory reconciles: {report.file_count} files, {report.byte_total} bytes, "
            f"aggregate {report.aggregate_sha256}.",
        )
    if report.status == "WARN":
        return DoctorCheck(
            identifier,
            CheckStatus.WARN,
            f"Raw inventory reconciles but {len(report.warnings)} entry(ies) have a link count "
            "other than one.",
        )
    return DoctorCheck(
        identifier,
        CheckStatus.FAIL,
        f"Raw inventory does not reconcile: {report.findings[0]}",
    )


def _manifest_lock_hash(root: Path) -> str:
    manifest = root / "docs/manifests/phase3b_dependency_lock.md"
    match = re.search(
        r"Lockfile SHA-256:\*\*\s*`([A-Fa-f0-9]{64})`",
        safe_read_text(manifest, root),
    )
    if match is None:
        raise GovernedFileError(
            "Checkpoint 3B dependency manifest contains no valid lockfile SHA-256."
        )
    return match.group(1).upper()


def _governed_file_failures(root: Path) -> tuple[str, ...]:
    """Return governed inputs that cannot cross the centralized safe-read boundary."""
    failures: list[str] = []
    for relative in GOVERNED_DOCTOR_FILES:
        try:
            safe_read_bytes(root / relative, root)
        except GovernedFileError:
            failures.append(relative)
    try:
        safe_read_bytes(root / ".env", root, required=False)
    except GovernedFileError:
        failures.append(".env")
    return tuple(failures)


def scan_project_tree(
    root: Path,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> ProjectScan:
    """Scan project files without descending through links, reparses, or unsafe paths."""
    if not isinstance(access_mode, DoctorAccessMode):
        raise DoctorError("Doctor access mode is invalid.")
    errors: list[str] = []
    try:
        root_stat = os.lstat(root)
    except OSError as exc:
        return ProjectScan((), (), (f"Cannot inspect scan root ({type(exc).__name__}).",))
    if is_reparse_stat(root_stat):
        return ProjectScan((), (root,), ())
    if not stat.S_ISDIR(root_stat.st_mode):
        return ProjectScan((), (), ("Scan root is not a directory.",))

    try:
        protected_exclusions = (
            ("data/raw", "data/private")
            if access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA
            else ()
        )
        with hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_root_directory_names=SKIPPED_DIRECTORIES,
            skip_relative_directory_paths=protected_exclusions,
        ) as entries:
            scan = _project_scan_from_entries(entries)
    except (GovernedFileError, OSError) as exc:
        errors.append(f"Cannot scan {root} ({type(exc).__name__}).")
        return ProjectScan((), (), tuple(sorted(errors)))
    return scan


def _manifested_paths(root: Path, manifest_path: Path) -> tuple[tuple[str, str], ...]:
    """Return (project-relative path, sha256) pairs listed by a silver or gold manifest."""
    if manifest_path.name == GOLD_MANIFEST_NAME:
        gold, _ = load_gold_manifest(manifest_path, root)
        return tuple((artifact.path, artifact.sha256) for artifact in gold.artifacts)
    silver, _ = load_silver_snapshot_manifest(manifest_path, root)
    return tuple((partition.path, partition.sha256) for partition in silver.partitions)


def _authorized_manifested_artifacts(
    root: Path, layers: tuple[tuple[Path, str], ...]
) -> frozenset[str]:
    """Return manifested silver/gold artifacts whose bytes re-hash to their recorded identity."""
    authorized: set[str] = set()
    for layer_root, manifest_name in layers:
        try:
            if is_reparse_stat(os.lstat(layer_root)) or not layer_root.is_dir():
                continue
            candidates = sorted(os.scandir(layer_root), key=lambda entry: entry.name)
        except OSError:
            continue
        for entry in candidates:
            try:
                if is_reparse_stat(entry.stat(follow_symlinks=False)) or not entry.is_dir(
                    follow_symlinks=False
                ):
                    continue
                manifest_path = Path(entry.path) / MANIFEST_DIRECTORY_NAME / manifest_name
                for relative, sha256 in _manifested_paths(root, manifest_path):
                    artifact_path = resolve_project_path(relative, root, require_exists=True)
                    digest = hashlib.sha256(safe_read_bytes(artifact_path, root)).hexdigest()
                    if digest.upper() == sha256:
                        authorized.add(os.path.normcase(os.path.abspath(artifact_path)))
            except (MrieError, OSError):
                continue
    return frozenset(authorized)


def _build_project_scope_checks(
    project_scan: ProjectScan,
    warehouse: WarehouseStatus | None,
    warehouse_failure: str,
    intended_database: Path,
    authorized_artifacts: frozenset[str] = frozenset(),
    *,
    complete_data_scope: bool = True,
) -> tuple[DoctorCheck, ...]:
    """Build project-scan and data-scope checks from retained immutable evidence."""
    unexpected_artifacts = tuple(
        artifact
        for artifact in project_scan.artifacts
        if os.path.normcase(os.path.abspath(artifact))
        != os.path.normcase(os.path.abspath(intended_database))
        and os.path.normcase(os.path.abspath(artifact)) not in authorized_artifacts
    )
    data_scope_valid = (
        warehouse is not None
        and not unexpected_artifacts
        and not project_scan.errors
        and not project_scan.reparse_entries
    )
    if unexpected_artifacts:
        data_scope_failure = f"Found {len(unexpected_artifacts)} unauthorized data artifact(s)."
    elif project_scan.errors:
        data_scope_failure = "Data scope cannot be verified because the project scan failed."
    elif project_scan.reparse_entries:
        data_scope_failure = "Data scope cannot be verified across a runtime reparse entry."
    else:
        data_scope_failure = "The governed warehouse is unavailable or invalid."
    data_scope_check = (
        _result(
            "data.scope",
            data_scope_valid,
            "Only the governed DuckDB warehouse and manifested silver or gold artifacts exist; "
            "no unmanifested columnar or WAL artifact exists.",
            data_scope_failure,
        )
        if complete_data_scope
        else DoctorCheck(
            "data.scope",
            CheckStatus.INFO,
            "Protected data subtrees were deliberately not inspected in offline code-only mode; "
            "full data-scope verification was not performed.",
        )
    )
    return (
        _result(
            "root.runtime_reparse",
            not project_scan.reparse_entries,
            "No runtime reparse entry exists in the scanned project tree.",
            f"Found {len(project_scan.reparse_entries)} runtime reparse entry or entries.",
        ),
        _result(
            "root.scan",
            not project_scan.errors,
            "Project scan completed without an inspection error.",
            f"Project scan failed closed with {len(project_scan.errors)} error or errors.",
        ),
        _result(
            "warehouse.file",
            warehouse is not None,
            "The governed project-local DuckDB warehouse is a unique regular file.",
            f"The governed warehouse could not be opened safely: {warehouse_failure}",
        ),
        _result(
            "warehouse.migrations",
            warehouse is not None and warehouse.is_current,
            "Warehouse migration history is checksum-valid and current.",
            "Warehouse migration history is unavailable, invalid, or not current.",
        ),
        data_scope_check,
    )


def _collect_project_scope_checks(
    root: Path,
    intended_database: Path,
    initial_scan: ProjectScan,
    silver_root: Path = DEFAULT_SILVER_PATH,
    gold_root: Path = DEFAULT_GOLD_PATH,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> tuple[DoctorCheck, ...]:
    """Retain project-tree provenance through warehouse and data-scope evaluation."""
    try:
        protected_exclusions = (
            ("data/raw", "data/private")
            if access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA
            else ()
        )
        with hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_root_directory_names=SKIPPED_DIRECTORIES,
            skip_relative_directory_paths=protected_exclusions,
        ) as entries:
            project_scan = _merge_project_scans(
                initial_scan,
                _project_scan_from_entries(entries),
            )
            try:
                warehouse = read_database_status(intended_database, root)
            except MrieError as exc:
                warehouse = None
                warehouse_failure = str(exc)
            else:
                warehouse_failure = ""
            checks = _build_project_scope_checks(
                project_scan,
                warehouse,
                warehouse_failure,
                intended_database,
                _authorized_manifested_artifacts(
                    root,
                    (
                        (root / silver_root, SNAPSHOT_MANIFEST_NAME),
                        (root / gold_root, GOLD_MANIFEST_NAME),
                    ),
                ),
                complete_data_scope=access_mode is DoctorAccessMode.FULL,
            )
    except (GovernedFileError, OSError) as exc:
        failed_scan = _merge_project_scans(
            initial_scan,
            ProjectScan(
                (),
                (),
                (f"Cannot retain project scan provenance ({type(exc).__name__}).",),
            ),
        )
        return _build_project_scope_checks(
            failed_scan,
            None,
            "project scan provenance could not be retained",
            intended_database,
            complete_data_scope=access_mode is DoctorAccessMode.FULL,
        )
    return checks


def _scan_import_tree_for_reparse(
    start: Path, root: Path
) -> tuple[tuple[Path, ...], tuple[str, ...]]:
    """Inspect one handle-bound import-tree inventory without following reparses."""
    reparse_entries: list[Path] = []
    errors: list[str] = []
    try:
        with hold_governed_directory_inventory(start, root, recursive=True) as entries:
            reparse_entries.extend(
                entry.path for entry in entries if is_reparse_stat(entry.stat_result)
            )
    except (GovernedFileError, OSError) as exc:
        errors.append(f"Cannot scan import path {start} ({type(exc).__name__}).")
    return tuple(sorted(reparse_entries)), tuple(sorted(errors))


def _assess_python_environment(root: Path) -> tuple[bool, bool, str | None]:
    """Bind import-path safety and package metadata to one retained venv snapshot."""
    expected_venv = root / ".venv"
    python_inside = os.path.commonpath(
        (
            os.path.normcase(os.path.abspath(sys.executable)),
            os.path.normcase(os.path.abspath(expected_venv)),
        )
    ) == os.path.normcase(os.path.abspath(expected_venv))
    if not python_inside:
        return False, False, None

    try:
        inspect_existing_components(Path(sys.executable), root)
        for raw_path in sys.path:
            candidate = Path(os.path.abspath(raw_path or root))
            if is_path_within(candidate, root):
                inspect_existing_components(candidate, root)

        client_version: str | None = None
        with hold_governed_directory_inventory(
            expected_venv,
            root,
            recursive=True,
        ) as entries:
            if any(is_reparse_stat(entry.stat_result) for entry in entries):
                return True, False, None
            try:
                client_version = installed_yfinance_version(root)
            except (
                MrieError,
                OSError,
                UnicodeError,
                ValueError,
                AttributeError,
                TypeError,
            ):
                client_version = None
    except (GovernedFileError, PathContainmentError, OSError):
        return True, False, None
    return True, True, client_version


def _ignored(root: Path, probe: str) -> bool:
    completed = _git(root, "check-ignore", "--quiet", "--no-index", "--", probe)
    return completed.returncode == 0


def _contains_obvious_secret(root: Path) -> bool:
    secret_value = re.compile(
        r"(?i)(-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsk-[a-z0-9]{16,}|"
        r"(?:password|secret|token|api_?key|credential|authorization)\s*[:=]\s*[^\s#]+)"
    )
    return any(
        secret_value.search(safe_read_text(root / relative, root)) is not None
        for relative in (".env.example", "config/base.yaml")
    )


def _configuration_has_external_path(root: Path) -> bool:
    path_pattern = re.compile(r"(?i)(?:[A-Z]:\\[^\r\n'\"#]+|\\\\[^\r\n'\"#]+)")
    for relative in ("config/base.yaml", ".env.example"):
        text = safe_read_text(root / relative, root)
        for match in path_pattern.findall(text):
            value = match.strip()
            if PureWindowsPath(value).anchor.startswith("\\\\"):
                return True
            if not is_path_within(Path(value), root):
                return True
    return False


def collect_checks(
    root: Path = AUTHORIZED_ROOT,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> tuple[DoctorCheck, ...]:
    """Collect the governed read-only checks in their stable order."""
    if not isinstance(access_mode, DoctorAccessMode):
        raise DoctorError("Doctor access mode is invalid.")
    checks: list[DoctorCheck] = []
    try:
        root_stat = os.lstat(root)
        root_safe = not is_reparse_stat(root_stat) and stat.S_ISDIR(root_stat.st_mode)
        resolved_root = root.resolve(strict=True) if root_safe else root
    except OSError:
        root_safe = False
        resolved_root = root
    exact_root = root_safe and os.path.normcase(os.path.abspath(resolved_root)) == os.path.normcase(
        os.path.abspath(AUTHORIZED_ROOT)
    )
    checks.append(
        _result("root.exact", exact_root, "Root is the authorized MRIE root.", "Root mismatch.")
    )

    try:
        validate_project_root(root, markers=GOVERNED_MARKERS)
    except ProjectRootError as exc:
        markers_safe = False
        marker_explanation = str(exc)
    else:
        markers_safe = True
        marker_explanation = "All governed root markers are real in-root files."
    checks.append(
        _result(
            "root.markers",
            markers_safe,
            marker_explanation,
            marker_explanation,
        )
    )
    governed_failures = _governed_file_failures(root)
    governed_failure_text = ", ".join(governed_failures)
    checks.append(
        _result(
            "files.governed_safe",
            not governed_failures,
            "Every governed runtime and doctor input passed safe-read inspection.",
            f"Governed safe-read inspection failed for: {governed_failure_text}",
        )
    )
    checks.append(
        _result(
            "root.reparse",
            not _is_root_reparse(root),
            "Root is not a reparse point.",
            "Root is a symlink, junction, or reparse point.",
        )
    )

    python_inside, python_paths_safe, client_version = _assess_python_environment(root)
    checks.append(
        _result(
            "python.executable",
            python_inside and python_paths_safe,
            "Active Python and project-local import paths are in-root without reparses.",
            "Active Python is outside the MRIE .venv or uses an unsafe project-local path.",
        )
    )
    checks.append(
        _result(
            "python.version",
            sys.version_info[:2] == (3, 12),
            f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is approved.",
            "Python is not version 3.12.x.",
        )
    )

    git_root_ok, git_root = _git_output(root, "rev-parse", "--show-toplevel")
    checks.append(
        _result(
            "git.root",
            git_root_ok
            and os.path.normcase(git_root.replace("/", "\\")) == os.path.normcase(str(root)),
            "Git root is exactly the MRIE root.",
            "Git root does not match the MRIE root.",
        )
    )
    branch_ok, branch = _git_output(root, "branch", "--show-current")
    checks.append(
        _result(
            "git.branch",
            branch_ok and branch == "main",
            "Branch is main.",
            f"Branch is {branch!r}.",
        )
    )
    remote_ok, remotes = _git_output(root, "remote")
    checks.append(
        _result(
            "git.remote", remote_ok and not remotes, "No Git remote exists.", "A Git remote exists."
        )
    )

    stage_ok, staged = _git_output(root, "ls-files", "--stage")
    no_gitlink = stage_ok and not any(line.startswith("160000 ") for line in staged.splitlines())
    no_gitlink = no_gitlink and not (root / ".gitmodules").exists()
    checks.append(
        _result(
            "git.gitlink",
            no_gitlink,
            "No gitlink or submodule exists.",
            "A gitlink or submodule exists.",
        )
    )

    worktree_ok, worktrees = _git_output(root, "worktree", "list", "--porcelain")
    worktree_paths = [line[9:] for line in worktrees.splitlines() if line.startswith("worktree ")]
    one_worktree = (
        worktree_ok
        and len(worktree_paths) == 1
        and os.path.normcase(worktree_paths[0].replace("/", "\\")) == os.path.normcase(str(root))
    )
    checks.append(
        _result(
            "git.worktree",
            one_worktree,
            "One MRIE-root worktree exists.",
            "Worktree layout is not governed.",
        )
    )

    status_ok, status = _git_output(root, "status", "--porcelain=v1")
    status_message = (
        "Working tree is clean." if not status else "Working tree has development changes."
    )
    checks.append(
        DoctorCheck(
            "git.status",
            CheckStatus.INFO if status_ok else CheckStatus.FAIL,
            status_message if status_ok else "Git status could not be read.",
        )
    )

    checks.append(
        _result(
            "file.pyproject",
            "pyproject.toml" not in governed_failures,
            "pyproject.toml exists.",
            "pyproject.toml is missing or unsafe.",
        )
    )
    lock_path = root / "requirements.lock"
    checks.append(
        _result(
            "file.lock",
            "requirements.lock" not in governed_failures,
            "requirements.lock exists.",
            "requirements.lock is missing or unsafe.",
        )
    )
    try:
        recorded_hash = _manifest_lock_hash(root)
        actual_hash = hashlib.sha256(safe_read_bytes(lock_path, root)).hexdigest().upper()
    except GovernedFileError:
        recorded_hash = None
        actual_hash = None
    checks.append(
        _result(
            "lock.sha256",
            recorded_hash is not None and actual_hash is not None and recorded_hash == actual_hash,
            "Lock hash matches the Checkpoint 3B dependency record.",
            "Lock hash does not match the Checkpoint 3B dependency record.",
        )
    )

    try:
        settings = load_settings(
            root=root,
            inspect_source_storage=access_mode is DoctorAccessMode.FULL,
        )
    except MrieError as exc:
        settings = None
        checks.append(DoctorCheck("config.valid", CheckStatus.FAIL, str(exc)))
    else:
        checks.append(
            DoctorCheck("config.valid", CheckStatus.PASS, "Configuration loads and validates.")
        )

    checks.append(
        _result(
            "source.network_default_off",
            settings is not None and settings.source.network_enabled is False,
            "Committed source configuration remains network-disabled by default.",
            "Committed source configuration does not fail closed on network access.",
        )
    )

    source_mapping: YFinanceMapping | None
    try:
        source_mapping = load_yfinance_mapping(root)
    except MrieError:
        source_mapping = None
        checks.append(
            DoctorCheck(
                "source.mapping",
                CheckStatus.FAIL,
                "The governed yfinance source mapping is missing, unsafe, or invalid.",
            )
        )
    else:
        checks.append(
            DoctorCheck(
                "source.mapping",
                CheckStatus.PASS,
                "The governed yfinance source mapping is valid.",
            )
        )

    client_compatible = source_mapping is not None and client_version is not None
    checks.append(
        _result(
            "source.client_version",
            client_compatible,
            f"Installed yfinance {client_version} is compatible with the governed mapping.",
            "Installed yfinance is missing or incompatible with the governed mapping.",
        )
    )

    configured_paths: list[tuple[Path, bool]] = (
        []
        if settings is None
        else [
            *(
                (
                    path,
                    access_mode is DoctorAccessMode.FULL or name != "raw",
                )
                for name, path in settings.paths.model_dump().items()
            ),
            (settings.logging.jsonl_path, True),
            (settings.source.raw_path, access_mode is DoctorAccessMode.FULL),
            (settings.source.cache_path, access_mode is DoctorAccessMode.FULL),
        ]
    )
    paths_inside = settings is not None
    paths_reparse_safe = settings is not None
    for configured_path, inspect_components in configured_paths:
        try:
            if inspect_components:
                resolve_project_path(configured_path, root)
                inspect_existing_components(configured_path, root)
            else:
                resolve_project_path_lexically(configured_path, root)
        except MrieError:
            paths_inside = False
            paths_reparse_safe = False
    checks.append(
        _result(
            "config.paths",
            paths_inside,
            "All configured paths are inside MRIE.",
            "A configured path escapes MRIE.",
        )
    )
    if paths_reparse_safe and access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA:
        checks.append(
            DoctorCheck(
                "config.reparse",
                CheckStatus.INFO,
                "Protected source-storage leaves were deliberately not inspected; other "
                "configured paths contain no observed reparse escape.",
            )
        )
    else:
        checks.append(
            _result(
                "config.reparse",
                paths_reparse_safe,
                "Governed paths contain no reparse escape.",
                "A governed path contains a reparse escape.",
            )
        )
    intended_database = root / "data/warehouse/mrie.duckdb"
    configured_database = None if settings is None else settings.paths.database
    database_configured_exactly = configured_database is not None and os.path.normcase(
        os.path.abspath(configured_database)
    ) == os.path.normcase(os.path.abspath(intended_database))
    checks.append(
        _result(
            "config.database",
            database_configured_exactly,
            "Configured database is exactly the governed warehouse path.",
            "Configured database is not the governed warehouse path.",
        )
    )

    checks.append(
        _result(
            "ignore.env",
            _ignored(root, ".env"),
            ".env is ignored by Git.",
            ".env is not ignored by Git.",
        )
    )
    checks.append(
        _result(
            "ignore.venv",
            _ignored(root, ".venv/probe"),
            ".venv is ignored by Git.",
            ".venv is not ignored by Git.",
        )
    )
    artifact_ignores = all(
        _ignored(root, probe)
        for probe in (
            "data/warehouse/probe.duckdb",
            "data/warehouse/probe.duckdb.wal",
            "data/raw/probe.parquet",
            "data/raw/probe.arrow",
            "data/raw/probe.feather",
            "data/raw/yahoo/probe.json",
            "data/cache/yfinance/probe.sqlite",
        )
    )
    checks.append(
        _result(
            "ignore.data",
            artifact_ignores,
            "Database, acquired-data, and client-cache artifacts are ignored.",
            "A governed data artifact is not ignored.",
        )
    )

    checks.extend(
        _collect_project_scope_checks(
            root,
            intended_database,
            scan_project_tree(root, access_mode=access_mode),
            DEFAULT_SILVER_PATH if settings is None else settings.paths.silver,
            DEFAULT_GOLD_PATH if settings is None else settings.paths.gold,
            access_mode=access_mode,
        )
    )
    if access_mode is DoctorAccessMode.FULL:
        checks.append(_raw_inventory_check(root, settings))
    else:
        checks.append(
            DoctorCheck(
                "raw.inventory",
                CheckStatus.INFO,
                "Raw inventory was deliberately not opened in offline code-only mode.",
            )
        )
    required_directories = (
        "config",
        "data",
        "docs",
        "logs",
        "models",
        "reports",
        "scripts",
        "src",
        "tasks",
        "tests",
    )
    missing_directories = [name for name in required_directories if not (root / name).is_dir()]
    checks.append(
        _result(
            "directories.required",
            not missing_directories,
            "Required directories exist.",
            f"Missing directories: {', '.join(missing_directories)}",
        )
    )
    try:
        examples_safe = not _contains_obvious_secret(root)
        examples_failure = "An obvious secret value appears in approved configuration."
    except GovernedFileError:
        examples_safe = False
        examples_failure = "Approved configuration examples could not be read safely."
    checks.append(
        _result(
            "secrets.examples",
            examples_safe,
            "Examples contain no obvious secret value.",
            examples_failure,
        )
    )

    try:
        current_phase_text = safe_read_text(root / "docs/CURRENT_PHASE.md", root)
        candidate_lifecycle_state = _current_candidate_lifecycle_state(current_phase_text)
        phase_current = (
            CURRENT_PHASE_SUBSTRING in current_phase_text
            and all(anchor in current_phase_text for anchor in CURRENT_CANDIDATE_PHASE_ANCHORS)
            and candidate_lifecycle_state is not None
        )
        phase_failure = (
            "CURRENT_PHASE.md does not preserve the active checkpoint, Candidate 9 and "
            "Candidates 10, 14, 16, and 21 retired, Candidates 11 through 13, 15, and "
            "17 through 20 and 22 through 23 rejected execution boundaries, Candidate 24 "
            "retired, Candidate 25 retired, Candidates 26 through 32 rejected, Candidate 33 "
            "retired, Candidate 34 retired, Candidate 35 rejected, Candidate 36 retired, "
            "Candidates 37 through 40 rejected, and the exact Candidate 41 whole-document "
            "lifecycle-normalized template with fixed Candidate-40-relative history, coherent "
            "pending-review, accepted, or separately authorized semantics, and no obsolete "
            "dynamic review labels."
        )
    except GovernedFileError:
        phase_current = False
        candidate_lifecycle_state = None
        phase_failure = "CURRENT_PHASE.md could not be read safely."
    checks.append(
        _result(
            "phase.current",
            phase_current,
            (
                f"CURRENT_PHASE.md identifies {CURRENT_PHASE_SUBSTRING}; "
                f"candidate status: {CURRENT_CANDIDATE_STATUS}; "
                f"lifecycle state: {candidate_lifecycle_state}."
            ),
            phase_failure,
        )
    )
    remote_recheck_ok, remote_recheck = _git_output(root, "remote")
    checks.append(
        _result(
            "git.remote_confirmed",
            remote_recheck_ok and not remote_recheck,
            "No MRIE Git remote exists.",
            "An MRIE Git remote exists.",
        )
    )
    try:
        runtime_paths_safe = not _configuration_has_external_path(root)
        runtime_paths_failure = "Approved configuration contains a prohibited runtime path."
    except GovernedFileError:
        runtime_paths_safe = False
        runtime_paths_failure = "Approved configuration could not be read safely."
    checks.append(
        _result(
            "config.runtime_paths",
            runtime_paths_safe,
            "Approved configuration contains no prohibited runtime path.",
            runtime_paths_failure,
        )
    )
    return tuple(checks)


def build_report(checks: tuple[DoctorCheck, ...]) -> DoctorReport:
    """Summarize checks without changing their evidence."""
    counted = Counter(check.status.value for check in checks)
    counts = {status.value: counted[status.value] for status in CheckStatus}
    overall = "FAIL" if counts[CheckStatus.FAIL] else "PASS"
    return DoctorReport(__version__, CURRENT_CHECKPOINT, overall, counts, checks)


def run_doctor(
    root: Path = AUTHORIZED_ROOT,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> DoctorReport:
    """Run the read-only diagnostics and return a report."""
    return build_report(collect_checks(root, access_mode=access_mode))


def render_human(report: DoctorReport) -> str:
    """Render concise human-readable diagnostics."""
    lines = [
        f"MRIE doctor {report.tool_version}",
        f"Current checkpoint: {report.current_checkpoint}",
        "",
    ]
    lines.extend(
        f"[{check.status.value}] {check.identifier}: {check.explanation}" for check in report.checks
    )
    counts = " ".join(f"{name}={count}" for name, count in report.counts.items())
    lines.extend(("", f"Counts: {counts}", f"Overall: {report.overall_status}"))
    return "\n".join(lines)
